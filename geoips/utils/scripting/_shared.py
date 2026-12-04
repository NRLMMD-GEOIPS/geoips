# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Helpers for OBP-style plugin calls from scripts."""

# accessor-audit: TODO this needs to be reviewed. This (at least as denoted, more may
# be added later) is more or less the pre-workshop geoips.scripting interface, just
# with API locations adjusted during the accessor refactor. Before v2.0.0 this is
# anticipated to be wholly replaced with the updated accessor-based and context-aware
# scripting interface (which will be fully reconciled with CLI-called OBP workflows).

from functools import cache

import xarray as xr

from geoips.utils.time import safe_format_timestamp, utcnow_naive
from geoips.utils.types.datatree_ditto import DataTreeDitto
from geoips.utils.types.datatree_helpers import has_data_vars, to_mutable_dataset
from geoips.utils.types.retention_policies import (
    RetentionPolicy,
    normalize_retention_policy,
)

# ---- START old geoips/scripting.py ---- #
SCRIPT_EXECUTION_MODE = "script"
_RESERVED_ROOT_ATTRS = frozenset(
    ("execution_mode", "retention_policy", "start_time", "end_time")
)


def is_script_tree(tree):
    """Return whether *tree* is an initialized script DataTree."""
    return (
        isinstance(tree, xr.DataTree)
        and tree.attrs.get("execution_mode") == SCRIPT_EXECUTION_MODE
    )


def plugin_kind(plugin):
    """Return the singular plugin kind for script step metadata.

    Uses the plugin's ``interface`` attribute (e.g. ``"filename_formatters"``)
    and returns its singular form (e.g. ``"filename_formatter"``).
    """
    from geoips.utils.types.partial_lexeme import Lexeme

    return str(Lexeme(plugin.interface).singular)


def script_call_data(data, kwargs):
    """Return the data object to pass through plugin preprocessing.

    Script calls keep the accumulated script tree in ``data``; the plugin's
    own call should operate on the current data input (``xarray_obj`` kwarg
    when a conduit injected one, otherwise the tree itself).
    """
    return kwargs.get("xarray_obj", data)


@cache
def _valid_script_plugin_kinds():
    """Return valid registered plugin kinds for script step metadata.

    Interface discovery can be expensive, so this result is cached for the
    lifetime of the Python process. The returned set contains registered
    GeoIPS interface kinds, excluding ``product`` and ``workflow`` for now,
    plus the special ``manual`` kind for user-created script data.
    """
    from geoips import interfaces
    from geoips.utils.types.partial_lexeme import Lexeme

    interface_names = [
        name
        for names in interfaces.list_available_interfaces().values()
        for name in names
    ]
    plugin_kinds = {str(Lexeme(name).singular) for name in interface_names}
    plugin_kinds.difference_update({"product", "workflow"})
    plugin_kinds.add("manual")
    return frozenset(plugin_kinds)


def _validate_script_step_metadata(step_name, plugin_kind, plugin_name):
    """Validate script step metadata before attaching a result."""
    if not isinstance(step_name, str) or not step_name:
        raise ValueError("A step_id or plugin_name is required to attach a result.")
    if not step_name.isidentifier():
        raise ValueError(
            f"Script step id {step_name!r} is invalid. Step ids must be valid "
            "Python identifiers."
        )

    valid_plugin_kinds = _valid_script_plugin_kinds()
    if plugin_kind not in valid_plugin_kinds:
        valid_kinds = ", ".join(sorted(valid_plugin_kinds))
        raise ValueError(
            f"Invalid script plugin kind {plugin_kind!r}. "
            f"Expected one of: {valid_kinds}."
        )

    if plugin_name is not None and not isinstance(plugin_name, str):
        raise ValueError("plugin_name must be a string when provided.")
    if plugin_name == "":
        raise ValueError("plugin_name must be a non-empty string when provided.")
    if plugin_kind != "manual" and not plugin_name:
        raise ValueError("plugin_name must be a non-empty string.")


def initialize_script_tree(name, retention_policy, **attrs):
    """Initialize a root DataTree for OBP-style scripted plugin calls.

    The returned tree is intended to be passed as the ``data`` argument to
    direct plugin calls. Plugins infer script-mode OBP behavior from the
    tree's ``execution_mode`` metadata and attach results back onto this
    script tree using ``step_id``.

    Parameters
    ----------
    name : str
        Name for the root script DataTree.
    retention_policy : RetentionPolicy or str
        Retention policy to apply after scripted plugin calls. May be supplied
        as a ``RetentionPolicy`` value or its string value. May be overridden
        on individual steps.
    attrs : dict
        Additional root-level metadata to store on the script DataTree.

    Returns
    -------
    xarray.DataTree
        Root DataTree with standard script execution metadata.

    Raises
    ------
    ValueError
        If *retention_policy* is not recognized, or if *attrs* attempts to
        override reserved script metadata fields.

    Examples
    --------
    >>> from geoips.scripting import RetentionPolicy, initialize_script_tree
    >>> tree = initialize_script_tree(
    ...     "abi_infrared_test",
    ...     retention_policy=RetentionPolicy.metadata_only,
    ... )
    >>> tree = reader_plugin(
    ...     data=tree,
    ...     filenames=fnames,
    ...     step_id="read_data",
    ... )

    Notes
    -----
    TODO: This function is anticipated to be replaced by a context-enabling class in
    the upcoming accessor/scripting/invocation refactor.
    """
    retention_policy = normalize_retention_policy(retention_policy)

    reserved_attrs = _RESERVED_ROOT_ATTRS.intersection(attrs)
    if reserved_attrs:
        reserved_names = ", ".join(sorted(reserved_attrs))
        raise ValueError(
            "Script DataTree metadata fields are reserved and may not be "
            f"overridden: {reserved_names}."
        )

    tree = xr.DataTree(name=name)
    tree.attrs.update(
        {
            "execution_mode": SCRIPT_EXECUTION_MODE,
            "retention_policy": retention_policy.value,
            "start_time": utcnow_naive().isoformat(),
            "end_time": None,
            **attrs,
        }
    )
    return tree


def _normalize_script_step_result(step_data, step_name):
    """Normalize a plugin result to a DataTree-compatible script node."""
    if isinstance(step_data, DataTreeDitto):
        return step_data
    if isinstance(step_data, xr.DataTree):
        return DataTreeDitto.from_datatree(step_data)
    try:
        return DataTreeDitto(step_data)
    except TypeError as exc:
        step_data_type = type(step_data)
        raise TypeError(
            f"Cannot attach result for script step {step_name!r}: step_data "
            "must be an xarray DataTree, DataTreeDitto, xarray Dataset, "
            "xarray DataArray, or another type convertible by DataTreeDitto. "
            f"Got {step_data_type.__module__}.{step_data_type.__name__}. "
            "To attach a scalar or other simple value, wrap it in a Dataset, "
            "DataArray, or supported dict, for example {'value': 0}. "
            f"Original conversion error: {exc}"
        ) from exc


def _require_script_tree(tree):
    """Raise if *tree* is not an initialized script DataTree."""
    if not isinstance(tree, xr.DataTree):
        raise TypeError(
            "Script DataTree helpers require an xarray.DataTree created by "
            f"initialize_script_tree(). Got {type(tree).__module__}."
            f"{type(tree).__name__}."
        )
    if tree.attrs.get("execution_mode") != SCRIPT_EXECUTION_MODE:
        raise ValueError(
            "Script DataTree helpers may only operate on a DataTree created "
            "by initialize_script_tree()."
        )
    required_attrs = _RESERVED_ROOT_ATTRS - {"execution_mode"}
    missing_attrs = [attr for attr in required_attrs if attr not in tree.attrs]
    if missing_attrs:
        missing_attr_names = ", ".join(missing_attrs)
        raise ValueError(
            "Script DataTree is missing required metadata. Use "
            "initialize_script_tree() to create script trees. Missing attrs: "
            f"{missing_attr_names}."
        )


def _normalize_output_products(output_products):
    """Return output products as a list of paths/products."""
    if output_products is None:
        return []
    if isinstance(output_products, str):
        return [output_products]
    return list(output_products)


def get_output_products(tree, step_id=None):
    """Return products written by scripted output formatter steps.

    Parameters
    ----------
    tree : xarray.DataTree
        Root script DataTree created by ``initialize_script_tree``.
    step_id : str, optional
        Specific output formatter step to inspect. If omitted, products from
        all steps with ``attrs["output_products"]`` are returned in tree order.

    Returns
    -------
    list
        Output products recorded by output formatter steps.

    Raises
    ------
    ValueError
        If *tree* is not an initialized script tree, *step_id* is unknown, or
        no output products are available.

    Examples
    --------
    >>> from geoips.scripting import get_output_products
    >>> output_products = get_output_products(tree)
    >>> output_products
    ["/path/to/output.png"]

    Notes
    -----
    TODO: This function is anticipated to be replaced in the accessor refactor.
    """
    _require_script_tree(tree)

    if step_id is not None:
        if step_id not in tree.children:
            raise ValueError(f"Script DataTree does not contain step {step_id!r}.")
        output_products = _normalize_output_products(
            tree[step_id].attrs.get("output_products")
        )
        if not output_products:
            raise ValueError(
                f"Script step {step_id!r} does not contain output products."
            )
        return output_products

    output_products = [
        product
        for child in tree.children.values()
        for product in _normalize_output_products(child.attrs.get("output_products"))
    ]

    if not output_products:
        raise ValueError(
            "No output products are available. Run an output formatter step "
            "before calling get_output_products()."
        )
    return output_products


def _attrs_only_node(node):
    """Return a DataTree node containing only attrs from *node*."""
    return xr.DataTree(dataset=xr.Dataset(attrs=dict(node.attrs)))


def _older_step_ids(tree, current_step_id):
    """Return top-level step ids older than *current_step_id*."""
    step_ids = list(tree.children)
    return step_ids[: step_ids.index(current_step_id)]


def _iter_steps_newest_first(tree, up_to=None):
    """Yield top-level step ids newest-first, optionally capped at *up_to*.

    When *up_to* is given, only steps up to and including *up_to* are yielded
    (in newest-first order). Otherwise all steps are yielded newest-first.
    """
    step_ids = list(tree.children)
    if up_to is not None:
        step_ids = step_ids[: step_ids.index(up_to) + 1]
    yield from reversed(step_ids)


def _reduce_step_to_attrs_only(tree, step_id):
    """Reduce a top-level script step node to attrs-only metadata."""
    tree[step_id] = _attrs_only_node(tree[step_id])


def _remove_step(tree, step_id):
    """Remove a top-level script step node."""
    del tree[step_id]


_XARRAY_DATA_PLUGIN_KINDS = frozenset(("algorithm", "interpolator", "manual", "reader"))


def _is_xarray_data_step(node):
    """Return whether *node* should provide xarray input to later plugins."""
    return node.attrs.get("plugin_kind") in _XARRAY_DATA_PLUGIN_KINDS and has_data_vars(
        node
    )


def _latest_xarray_data_step_id(tree, current_step_id):
    """Return the newest xarray-data step at or before *current_step_id*."""
    for step_id in _iter_steps_newest_first(tree, up_to=current_step_id):
        if _is_xarray_data_step(tree[step_id]):
            return step_id
    return None


def _metadata_only_preserved_step_ids(tree, current_step_id):
    """Return step ids that must remain intact for metadata_only retention."""
    preserved = {current_step_id}
    latest_data_step_id = _latest_xarray_data_step_id(tree, current_step_id)
    if latest_data_step_id is not None:
        preserved.add(latest_data_step_id)
    return preserved


def get_current_data(tree):
    """Return the dataset from the most recent data-containing script step.

    Parameters
    ----------
    tree : xarray.DataTree
        Root script DataTree created by ``initialize_script_tree``.

    Returns
    -------
    xarray.Dataset
        Dataset from the most recent top-level reader, interpolator, algorithm,
        or manual step containing data variables, including data stored in child
        nodes such as reader outputs. The returned object is a mutable,
        coord-normalized dataset copy intended for inspection, modification,
        and reinsertion with ``add_data_step``.

    Raises
    ------
    ValueError
        If *tree* is not an initialized script DataTree or no data-containing
        step is available.
    """
    _require_script_tree(tree)

    for step_id in _iter_steps_newest_first(tree):
        node = tree[step_id]
        if _is_xarray_data_step(node):
            return to_mutable_dataset(node)

    raise ValueError(
        "No data-containing script steps are available. Attach a plugin result "
        "or manual data step before calling get_current_data()."
    )


def add_data_step(tree, data, *, step_id, retention_policy=None):
    """Attach user-created or user-modified data as a manual script step.

    Parameters
    ----------
    tree : xarray.DataTree
        Root script DataTree created by ``initialize_script_tree``.
    data : xarray.DataTree, DataTreeDitto, xarray.Dataset, xarray.DataArray, or
        convertible object
        Data to attach as the new manual step.
    step_id : str
        Step id for the inserted data.
    retention_policy : RetentionPolicy or str, optional
        Retention policy override for the inserted data step.

    Returns
    -------
    xarray.DataTree
        The same root script DataTree, updated in place and returned for
        convenient chaining.
    """
    return attach_plugin_result(
        tree,
        data,
        step_id=step_id,
        plugin_kind="manual",
        retention_policy=retention_policy,
    )


def apply_script_retention(tree, current_step_id, retention_policy=None):
    """Apply a retention policy to an initialized script DataTree.

    Parameters
    ----------
    tree : xarray.DataTree
        Root script DataTree created by ``initialize_script_tree``.
    current_step_id : str
        Step id for the current result. This step remains intact for all
        retention policies.
    retention_policy : RetentionPolicy or str, optional
        Retention policy to apply. Defaults to the root script DataTree policy.

    Returns
    -------
    xarray.DataTree
        The same root script DataTree, updated in place and returned for
        convenient chaining.

    Raises
    ------
    ValueError
        If *tree* is not an initialized script DataTree, if *current_step_id*
        does not exist, or if the retention policy is invalid.
    """
    _require_script_tree(tree)

    if current_step_id not in tree.children:
        raise ValueError(
            f"Cannot apply script retention for unknown step {current_step_id!r}."
        )

    if retention_policy is None:
        retention_policy = tree.attrs.get("retention_policy")
    retention_policy = normalize_retention_policy(retention_policy)

    if retention_policy is RetentionPolicy.keep_all:
        return tree

    older_step_ids = _older_step_ids(tree, current_step_id)

    if retention_policy is RetentionPolicy.metadata_only:
        preserved_step_ids = _metadata_only_preserved_step_ids(tree, current_step_id)
        for step_id in older_step_ids:
            if step_id not in preserved_step_ids:
                _reduce_step_to_attrs_only(tree, step_id)
        return tree

    if retention_policy is RetentionPolicy.current_only:
        for step_id in older_step_ids:
            _remove_step(tree, step_id)
        return tree

    raise ValueError(f"Unhandled retention policy {retention_policy!r}.")


def attach_plugin_result(
    tree,
    step_data,
    *,
    step_id=None,
    plugin_kind,
    plugin_name=None,
    start_time=None,
    end_time=None,
    retention_policy=None,
):
    """Attach a scripted plugin result to an initialized script DataTree.

    This internal helper records one plugin result under the supplied
    ``step_id``. If ``step_id`` is omitted, the plugin name is used. Duplicate
    step names are rejected so scripts do not accidentally clobber earlier
    results.

    Parameters
    ----------
    tree : xarray.DataTree
        Root script DataTree created by ``initialize_script_tree``.
    step_data : xarray.DataTree, DataTreeDitto, xarray.Dataset, xarray.DataArray, or
        convertible object
        Result returned by a plugin call. Values must either already be
        DataTree-compatible or be convertible by ``DataTreeDitto``. Scalars and
        other simple values should be wrapped in a ``Dataset``, ``DataArray``,
        or supported container such as a ``dict`` before attaching.
    step_id : str, optional
        Name to use for the attached result node. Defaults to *plugin_name*.
    plugin_kind : str
        Registered plugin kind that produced *step_data*, or ``"manual"`` for
        user-created script data. Values are validated against the cached GeoIPS
        interface list plus ``"manual"``.
    plugin_name : str, optional
        Plugin name that produced *step_data*. Required for registered plugin
        kinds. For ``plugin_kind="manual"``, omitted plugin names are recorded
        as ``"manual"``.
    start_time : datetime.datetime, optional
        Step start datetime. Defaults to the current UTC time for
        registered plugin kinds. For ``plugin_kind="manual"``, omitted times
        are recorded as ``None``.
    end_time : datetime.datetime, optional
        Step end datetime. Defaults to the current UTC time for
        registered plugin kinds. For ``plugin_kind="manual"``, omitted times
        are recorded as ``None``.
    retention_policy : RetentionPolicy or str, optional
        Retention policy used for this step. Defaults to the policy stored on
        the root script DataTree.

    Returns
    -------
    xarray.DataTree
        The same root script DataTree, updated in place and returned for
        convenient chaining.

    Raises
    ------
    ValueError
        If *tree* is not an initialized script DataTree, if no step name can be
        determined, if the step name already exists, or if the retention policy
        is invalid.
    TypeError
        If *step_data* cannot be converted to a script DataTree node.
    """
    _require_script_tree(tree)

    step_name = step_id or plugin_name
    if plugin_kind == "manual" and plugin_name is None:
        plugin_name = "manual"
        step_name = step_name or plugin_name
    _validate_script_step_metadata(step_name, plugin_kind, plugin_name)
    if step_name in tree.children:
        raise ValueError(
            f"Script DataTree already contains step {step_name!r}. "
            "Provide a unique step_id to avoid clobbering existing results."
        )

    if retention_policy is None:
        retention_policy = tree.attrs.get("retention_policy")
    retention_policy = normalize_retention_policy(retention_policy)

    if plugin_kind == "manual":
        step_start_time = start_time
        step_end_time = end_time
    else:
        step_start_time = start_time or utcnow_naive()
        step_end_time = end_time or utcnow_naive()
    step_start_time = safe_format_timestamp(step_start_time, "start_time")
    step_end_time = safe_format_timestamp(step_end_time, "end_time")

    node = _normalize_script_step_result(step_data, step_name)
    tree[step_name] = node

    attached = tree[step_name]
    attached.attrs.update(
        {
            "step_id": step_name,
            "plugin_kind": plugin_kind,
            "plugin_name": plugin_name,
            "start_time": step_start_time,
            "end_time": step_end_time,
            "retention_policy": retention_policy.value,
        }
    )
    apply_script_retention(tree, step_name, retention_policy=retention_policy)
    return tree


def attach_script_result(
    script_tree,
    result,
    *,
    plugin,
    step_id=None,
    step_start_time=None,
    retention_policy=None,
):
    """Attach a scripted plugin result and return the updated script tree.

    Thin convenience wrapper around ``attach_plugin_result`` that derives
    ``plugin_kind`` from *plugin*'s interface and ``plugin_name`` from
    ``plugin.name``, and defaults the end time to the current UTC time.
    Used by ``BaseClassPlugin._invoke`` so the two script-mode attach sites do
    not duplicate the metadata-derivation logic.
    """
    return attach_plugin_result(
        script_tree,
        result,
        step_id=step_id,
        plugin_kind=plugin_kind(plugin),
        plugin_name=plugin.name,
        start_time=step_start_time,
        end_time=utcnow_naive(),
        retention_policy=retention_policy,
    )


# ---- END old geoips/scripting.py ---- #
