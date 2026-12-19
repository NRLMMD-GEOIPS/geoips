# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""The Order-Based Procflow (OBP) conduit binding registry.

``OBP_CONDUITS`` maps an upstream node's plugin *kind* to the
keyword-argument name and extractor a downstream plugin expects.  This
previously lived inside ``class_based_plugin`` (as ``_OBP_CONDUITS``) and was
reached back into by ``YamlPluginCallable``; it now has one home, so new plugin
kinds are wired in exactly one place.

This registry holds the **bespoke, per-kind call-signature bindings** for
legacy plugins — i.e. the specific keyword-argument name each legacy plugin
family expects and how to pull that value out of an upstream DataTree node.
It is the companion to ``geoips.utils.types.family_conversions``, which
handles *type* conversions; this module handles *argument wiring*. Together
they let the DataTree-based OBP drive legacy plugins.

Like ``family_conversions``, these bindings are a backwards-compatibility
layer: DataTree-native plugins (``data_tree = True``) consume the DataTree
directly and need no conduit entry, so this registry is expected to shrink as
plugins are migrated. (Originally adapted from @srikanth-kumar's work.)
"""

from __future__ import annotations

import xarray as xr

from geoips.utils.types.datatree_ditto import DataTreeDitto
from geoips.xarray_utils.coords import normalize_geoips_dataset_coords


def _extract_annotator_spec(child):
    spec = child.ds.attrs.get("spec") if child.ds is not None else None
    return {"spec": spec} if spec is not None else None


def _extract_attr(child, attr_name):
    return child.ds.attrs.get(attr_name) if child.ds is not None else None


def _data_child_datasets(child):
    """Return the non-empty child datasets of *child*, in tree order."""
    datasets = []
    for name, sub in dict(child.children).items():
        if name == "METADATA":
            continue
        dataset = sub.to_dataset()
        if dataset.variables:
            datasets.append(dataset)
    return datasets


def _flatten_datatree_for_legacy_plugin(ds, child, variables=None):
    """Flatten a multi-child DataTree into a single Dataset for legacy plugins.

    Reader plugins produce DataTrees with child nodes per dataset key
    (``/wind_speed``, …).  The root Dataset has no data variables — only
    attrs.  Legacy plugins expect a single flat Dataset, so children are
    merged here into one.  When multiple children cannot be merged (for
    example repeated variable names with different values), pick the child
    containing the requested *variables*, or the first child as metadata
    fallback.

    Parameters
    ----------
    ds : xr.Dataset or None
        Root Dataset of the child node (may be empty).
    child : xr.DataTree
        The upstream child node with sub-datasets as its own children.
    variables : list[str] or None
        Variables requested by the downstream step, if known.

    Returns
    -------
    xr.Dataset
        Flattened Dataset, or *ds* unchanged if no children need merging.
    """
    if ds is not None and not ds.data_vars and child.children:
        datasets = _data_child_datasets(child)
        if not datasets:
            merged = xr.Dataset()
        elif len(datasets) == 1:
            merged = datasets[0]
        else:
            selected = []
            if isinstance(variables, dict):
                variables = [v for vals in variables.values() for v in vals]
            if isinstance(variables, list):
                selected_vars = [
                    v for v in variables if v not in ("latitude", "longitude")
                ]
                if selected_vars:
                    selected = [
                        d
                        for d in datasets
                        if any(v in d.variables for v in selected_vars)
                    ]
            pool = selected or datasets
            try:
                merged = xr.merge(pool)
            except ValueError:
                merged = pool[0]
        if ds is not None:
            merged.attrs = {**dict(merged.attrs), **dict(ds.attrs)}
        return normalize_geoips_dataset_coords(merged)
    return normalize_geoips_dataset_coords(ds)


def _extract_ds(child, variables=None):
    """Extract the Dataset payload from a DataTree child.

    DataTreeDitto and plain DataTree nodes are unwrapped to their
    ``.ds`` attribute.  Reader-style multi-child DataTrees (root has
    attrs only, children hold the actual datasets) are flattened into a
    single Dataset via ``_flatten_datatree_for_legacy_plugin`` so
    legacy downstream plugins see a flat structure.

    Parameters
    ----------
    child : DataTreeDitto or xr.DataTree or Any
        Upstream child node or raw value.
    variables : list[str] or None
        Variables requested by the downstream step, used to pick among
        multiple reader child datasets when they cannot be merged.

    Returns
    -------
    xr.Dataset or Any
        Extracted/flattened Dataset, or *child* unchanged.
    """
    if isinstance(child, DataTreeDitto):
        ds = child.ds
    elif isinstance(child, xr.DataTree):
        ds = child.ds
    else:
        return child

    return _flatten_datatree_for_legacy_plugin(ds, child, variables)


def _extract_datatree_dict(child):
    """Return a reader node's children as a legacy ``{key: Dataset}`` dict."""
    if isinstance(child, DataTreeDitto):
        root_ds = child.ds
    elif isinstance(child, xr.DataTree):
        root_ds = child.ds
    else:
        return None
    if not child.children:
        return None
    result = {}
    for name, sub in dict(child.children).items():
        dataset = sub.to_dataset()
        if dataset.variables or name != "METADATA":
            result[name] = normalize_geoips_dataset_coords(dataset)
    attrs = dict(root_ds.attrs) if root_ds is not None else {}
    result["METADATA"] = xr.Dataset(attrs=attrs)
    return result


def iter_reader_datasets(child):
    """Yield ``(name, Dataset)`` for each non-empty child of a reader node.

    Child attrs inherit the reader root attrs (metadata takes precedence).
    """
    if isinstance(child, DataTreeDitto):
        root_ds = child.ds
    elif isinstance(child, xr.DataTree):
        root_ds = child.ds
    else:
        return []
    root_attrs = dict(root_ds.attrs) if root_ds is not None else {}
    result = []
    for name, sub in dict(child.children).items():
        if name == "METADATA":
            continue
        dataset = sub.to_dataset()
        if not dataset.variables:
            continue
        attrs = {**dict(dataset.attrs), **root_attrs}
        result.append(
            (
                name,
                normalize_geoips_dataset_coords(dataset.assign_attrs(attrs)),
            )
        )
    return result


def _extract_product_name(child):
    return str(child.name) if child.name else None


def _extract_attrs_dict(child):
    return dict(child.ds.attrs) if child.ds is not None else {}


#: Maps an upstream node's plugin *kind* to the downstream kwarg name it feeds
#: and the extractor that pulls the value out of the node.  Add a new plugin
#: kind's wiring here (single location).
OBP_CONDUITS: dict[str, dict] = {
    "algorithm": {"kwarg": "xarray_obj", "extract": _extract_ds},
    "colormapper": {
        "kwarg": "mpl_colors_info",
        "extract": lambda c: _extract_attr(c, "mpl_colors_info"),
    },
    "coverage_checker": {
        "kwarg": "coverage",
        "extract": lambda c: _extract_attr(c, "coverage"),
    },
    "feature_annotator": {
        "kwarg": "feature_annotator",
        "extract": _extract_annotator_spec,
    },
    "filename_formatter": {
        "kwarg": "output_filenames",
        "extract": lambda c: _extract_attr(c, "output_filenames"),
    },
    "gridline_annotator": {
        "kwarg": "gridline_annotator",
        "extract": _extract_annotator_spec,
    },
    "interpolator": {"kwarg": "xarray_obj", "extract": _extract_ds},
    "manual": {"kwarg": "xarray_obj", "extract": _extract_ds},
    "product": {"kwarg": "product_name", "extract": _extract_product_name},
    "output_formatter": {
        "kwarg": "output_products",
        "extract": lambda c: _extract_attr(c, "output_products"),
    },
    "product_default": {
        "kwarg": "product_default_info",
        "extract": _extract_attrs_dict,
    },
    "reader": {"kwarg": "xarray_obj", "extract": _extract_ds},
    "sector": {
        "kwarg": "area_def",
        "extract": lambda c: _extract_attr(c, "area_definition"),
    },
}


def kwarg_name_for_kind(kind: str) -> str:
    """Return the downstream kwarg name an upstream *kind* feeds.

    Falls back to *kind* itself when the kind has no registered conduit.
    """
    conduit = OBP_CONDUITS.get(kind)
    return conduit["kwarg"] if conduit is not None else kind
