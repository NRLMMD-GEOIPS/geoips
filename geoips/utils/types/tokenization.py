# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Deterministic tokenization helpers for DataTree provenance.

:func:`compute_token` wraps ``dask.base.tokenize`` with
``ensure_deterministic=True``. For the duration of that call only, GeoIPS
normalizers registered on dask's ``normalize_token`` dispatch make tokens
reproducible across processes, output roots and CPU architectures:

* Floats are quantized to ``precision`` significant digits relative to the
  largest finite magnitude of each array (the scale is a power of two, so it
  only moves when the maximum crosses one). NaN, +/-inf and -0.0 are
  canonicalized; values underneath a mask are ignored.
* xarray objects hash variables, coordinates and children in sorted order and
  skip runtime provenance attrs (``TOKEN_EXCLUDED_ATTRS``). Lazy (dask or
  backend) arrays are loaded and hashed by value.
* A DataTree child that already carries an ``output_token`` is represented by
  that token, so container (split/join/workflow) tokens do not depend on the
  retention policy.
* Absolute paths under ``GEOIPS_OUTDIRS``, ``GEOIPS_TESTDATA_DIR`` or
  ``GEOIPS_PACKAGES_DIR`` are made relative to that root.
* ``AreaDefinition``, ``SwathDefinition``, matplotlib colormaps and norms and
  timezone-aware datetimes have explicit tokenizers.
* Any other object raises ``TokenizationError`` unless it defines
  ``__dask_tokenize__``.

Outside :func:`compute_token` the registered normalizers defer to dask's own,
so dask graph names (``da.from_array`` and friends) are unaffected. Tokens are
prefixed with ``"dask:"``; they depend on the dask version, which the token
manifest must record.
"""

from __future__ import annotations

import contextlib
import contextvars
import datetime as dt
import hashlib
import logging
import math
import os
import pathlib
import types
import warnings
from typing import Any, NamedTuple

import matplotlib.colors as mcolors
import numpy as np
import xarray as xr
from dask.base import tokenize as dask_tokenize
from dask.tokenize import TokenizationError, normalize_token
from PIL import Image
from pyresample.geometry import AreaDefinition, SwathDefinition

from geoips.config import config

LOG = logging.getLogger(__name__)

_TOKEN_PREFIX = "dask:"
_UNTOKENIZABLE_PREFIX = "untokenizable:"

DEFAULT_TOKEN_PRECISION = 6
"""Significant digits kept when hashing floats."""

TOKEN_EXCLUDED_ATTRS = frozenset(
    {
        "start_time",
        "end_time",
        "output_token",
        "arguments_hash",
        "gc_status",
        "depends_on",
        "plugin_name",
        "plugin_kind",
        "step_id",
        "workflow_name",
        "retention_policy",
        "execution_mode",
        "geoips_version",
        "api_version",
    }
)
"""Runtime/provenance attrs that never contribute to a content token."""

_PATH_ROOT_KEYS = ("GEOIPS_OUTDIRS", "GEOIPS_TESTDATA_DIR", "GEOIPS_PACKAGES_DIR")
_AREA_EXTRA_ATTRS = (
    "sector_info",
    "sector_type",
    "sector_start_datetime",
    "sector_end_datetime",
)
_NORM_ATTRS = (
    "vmin",
    "vmax",
    "clip",
    "boundaries",
    "Ncmap",
    "extend",
    "vcenter",
    "halfrange",
    "linthresh",
    "linscale",
    "base",
)
_IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".gif", ".tif", ".tiff"})
_NETCDF_SUFFIXES = frozenset({".nc", ".nc4", ".netcdf"})


class _Context(NamedTuple):
    precision: int | None
    roots: tuple[tuple[str, str], ...]


_CONTEXT: contextvars.ContextVar[_Context | None] = contextvars.ContextVar(
    "geoips_token_context", default=None
)
_STEP_PRECISION: contextvars.ContextVar[int | None] = contextvars.ContextVar(
    "geoips_step_token_precision", default=DEFAULT_TOKEN_PRECISION
)


class OutputFile:
    """Marker whose token is the decoded content of the file at ``path``.

    Images hash their pixels (via PIL), netCDF files hash their Dataset, and
    anything else hashes its bytes with output roots made relative.
    """

    __slots__ = ("path",)

    def __init__(self, path: str | os.PathLike):
        self.path = os.fspath(path)


def _path_roots() -> tuple[tuple[str, str], ...]:
    """Return ``(root + os.sep, "$KEY/")`` pairs, longest root first."""
    roots = set()
    for key in _PATH_ROOT_KEYS:
        value = os.environ.get(key) or config.get(key)
        if value:
            for form in (os.path.abspath(value), os.path.realpath(value)):
                roots.add((form.rstrip(os.sep) + os.sep, f"${key}/"))
    return tuple(sorted(roots, key=lambda root: -len(root[0])))


def _register(*classes):
    """Register ``fn(obj, ctx)`` for *classes*, active only inside compute_token."""

    def decorator(fn):
        for cls in classes:
            # dispatch() also runs dask's lazy registration (e.g. numpy) first
            default = normalize_token.dispatch(cls)

            def gated(obj, _fn=fn, _default=default):
                ctx = _CONTEXT.get()
                return _default(obj) if ctx is None else _fn(obj, ctx)

            # register() leaves subclass lookups cached from ``default`` in place
            lookup = normalize_token._lookup
            for key in [
                key
                for key, impl in lookup.items()
                if impl is default and key is not cls and issubclass(key, cls)
            ]:
                del lookup[key]
            normalize_token.register(cls, gated)
        return fn

    return decorator


def _sha256(arr: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(arr).reshape(-1).view("u1")).hexdigest()


def _float_payload(values, precision: int | None) -> tuple:
    """Return ``(exponent, digest)`` for floats at *precision* significant digits."""
    x = np.asarray(values, dtype=np.float64)
    finite = np.isfinite(x)
    clean = np.where(finite, x, 0.0)
    if precision is None:
        exponent = None
        quantized = (clean + 0.0).astype("<f8")  # adding 0.0 turns -0.0 into 0.0
    else:
        peak = float(np.max(np.abs(clean), initial=0.0))
        exponent = int(np.frexp(peak)[1])  # peak < 2**exponent
        bits = math.ceil(precision * math.log2(10))
        quantized = np.rint(np.ldexp(clean, bits - exponent)).astype("<i8")
    digest = _sha256(quantized)
    if not finite.all():
        special = np.select([np.isnan(x), x > 0], [1, 2], 3).astype("u1")
        special[finite] = 0
        digest = (digest, _sha256(special))
    return exponent, digest


def _array_token(arr, ctx: _Context) -> tuple:
    arr = np.asanyarray(arr)
    if isinstance(arr, np.ma.MaskedArray):
        mask = np.ma.getmaskarray(arr)
        # the value underneath a mask is arbitrary and differs by machine
        data = np.where(mask, np.zeros((), arr.dtype), np.ma.getdata(arr))
        return ("masked", _sha256(mask), _array_token(data, ctx))
    kind = arr.dtype.kind
    head = (f"{kind}{arr.dtype.itemsize}", arr.shape)
    if kind == "f":
        return head + _float_payload(arr, ctx.precision)
    if kind in "iub":
        return head + (_sha256(arr.astype(arr.dtype.newbyteorder("<"))),)
    if kind in "mM":
        return head + (np.datetime_data(arr.dtype)[0], _sha256(arr.astype("<i8")))
    if kind in "OUS":
        # no itemsize: it is the longest raw string, e.g. an absolute path
        items = tuple(normalize_token(item) for item in arr.ravel().tolist())
        return (kind, arr.shape) + items
    raise TokenizationError(f"Cannot deterministically tokenize {arr.dtype} arrays")


def _attrs_token(attrs, ctx: _Context) -> tuple:
    return _dict_token(
        {k: v for k, v in attrs.items() if k not in TOKEN_EXCLUDED_ATTRS}, ctx
    )


@_register(object)
def _object_token(obj, ctx):
    method = getattr(obj, "__dask_tokenize__", None)
    if method is not None and not isinstance(obj, type):
        return method()
    raise TokenizationError(
        f"No deterministic GeoIPS tokenizer for "
        f"{type(obj).__module__}.{type(obj).__qualname__}"
    )


@_register(str)
def _str_token(text, ctx):
    for root, label in ctx.roots:
        if text.startswith(root):
            return label + text[len(root) :]
    return text


@_register(pathlib.PurePath)
def _path_token(path, ctx):
    return _str_token(str(path), ctx)


@_register(float)
def _float_token(value, ctx):
    return ("f",) + _float_payload(value, ctx.precision)


@_register(dict, types.MappingProxyType)
def _dict_token(mapping, ctx):
    items = [(normalize_token(k), normalize_token(v)) for k, v in mapping.items()]
    return ("dict", tuple(sorted(items, key=lambda kv: repr(kv[0]))))


@_register(list, tuple)
def _sequence_token(seq, ctx):
    return ("seq", tuple(normalize_token(item) for item in seq))


@_register(set, frozenset)
def _set_token(items, ctx):
    return ("set", tuple(sorted((normalize_token(i) for i in items), key=repr)))


@_register(dt.datetime)
def _datetime_token(value, ctx):
    if value.tzinfo is not None:
        value = value.astimezone(dt.timezone.utc).replace(tzinfo=None)
    return ("datetime", value.isoformat())


@_register(np.ndarray, np.ma.MaskedArray)
def _ndarray_token(arr, ctx):
    return _array_token(arr, ctx)


@_register(np.generic)
def _numpy_scalar_token(value, ctx):
    if value.dtype.kind in "mM":
        return _array_token(np.asarray(value), ctx)
    return normalize_token(value.item())


def _values(var: xr.Variable) -> np.ndarray:
    """Load ``var`` in place, so later steps reuse it, with GeoIPS normalizers off."""
    # Computing a dask array tokenizes its graph, which must use dask's defaults
    reset = _CONTEXT.set(None)
    try:
        return var.load().values
    finally:
        _CONTEXT.reset(reset)


@_register(xr.Variable)
def _variable_token(var, ctx):
    return (
        "Variable",
        normalize_token(var.dims),
        _array_token(_values(var), ctx),
        _attrs_token(var.attrs, ctx),
    )


@_register(xr.DataArray)
def _data_array_token(arr, ctx):
    return (
        "DataArray",
        normalize_token(arr.name),
        _variable_token(arr.variable, ctx),
        normalize_token(dict(arr.coords.variables)),
    )


@_register(xr.Dataset)
def _dataset_token(ds, ctx):
    return (
        "Dataset",
        normalize_token(dict(ds.data_vars.variables)),
        normalize_token(dict(ds.coords.variables)),
        _attrs_token(ds.attrs, ctx),
    )


@_register(xr.DataTree)
def _datatree_token(tree, ctx):
    # The node's own name is cosmetic (plugins name it, the workflow renames it);
    # an already tokenized child stands in for its content (spec §7.4). Output
    # checkers verify a run rather than produce data, and the token fast path
    # skips them, so they would make every container token differ.
    children = {}
    for name, child in tree.children.items():
        if child.attrs.get("plugin_kind") == "output_checker":
            continue
        token = child.attrs.get("output_token")
        children[name] = token if isinstance(token, str) and token else child
    return (
        "DataTree",
        _dataset_token(tree.to_dataset(inherit=False), ctx),
        normalize_token(children),
    )


@_register(AreaDefinition)
def _area_definition_token(area, ctx):
    # PROJ parameters rather than WKT, whose text changes with the PROJ version
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        proj = area.crs.to_dict()
    proj = {k: v for k, v in proj.items() if k not in ("type", "no_defs")}
    extras = {name: getattr(area, name, None) for name in _AREA_EXTRA_ATTRS}
    return (
        "AreaDefinition",
        area.area_id,
        area.width,
        area.height,
        normalize_token(proj),
        _array_token(np.asarray(area.area_extent, dtype=np.float64), ctx),
        normalize_token(extras),
    )


@_register(SwathDefinition)
def _swath_definition_token(swath, ctx):
    return ("SwathDefinition", normalize_token(swath.lons), normalize_token(swath.lats))


@_register(mcolors.Colormap)
def _colormap_token(cmap, ctx):
    # The full lookup table, then the under, over and bad colors, as RGBA bytes
    probe = np.r_[np.linspace(0.0, 1.0, cmap.N), -np.inf, np.inf, np.nan]
    return ("Colormap", _array_token(cmap(probe, bytes=True), ctx))


@_register(mcolors.Normalize)
def _norm_token(norm, ctx):
    fields = {name: getattr(norm, name) for name in _NORM_ATTRS if hasattr(norm, name)}
    return (type(norm).__qualname__, normalize_token(fields))


@_register(OutputFile)
def _output_file_token(output_file, ctx):
    path = output_file.path
    suffix = os.path.splitext(path)[1].lower()
    if suffix in _IMAGE_SUFFIXES:
        with Image.open(path) as img:
            if img.mode == "P":
                img = img.convert("RGBA")
            content = ("image", img.mode, _array_token(np.asarray(img), ctx))
    elif suffix in _NETCDF_SUFFIXES:
        with xr.open_dataset(path) as ds:
            content = ("netcdf", _dataset_token(ds, ctx))
    else:
        with open(path, "rb") as fobj:
            raw = fobj.read()
        try:
            text = raw.decode()
        except UnicodeDecodeError:
            content = ("bytes", hashlib.sha256(raw).hexdigest())
        else:
            for root, label in ctx.roots:
                text = text.replace(root, label)
            content = ("text", hashlib.sha256(text.encode()).hexdigest())
    return ("file", _str_token(path, ctx), content)


def _check_precision(precision: int | None) -> None:
    if precision is not None and not 1 <= precision <= 15:
        raise ValueError(f"precision must be 1-15 or None, got {precision!r}")


@contextlib.contextmanager
def token_precision(precision: int | None):
    """Set the float precision of step output tokens computed in this block.

    Parameters
    ----------
    precision : int or None
        Significant digits (1-15), or ``None`` to hash floats bit for bit.
    """
    _check_precision(precision)
    reset = _STEP_PRECISION.set(precision)
    try:
        yield
    finally:
        _STEP_PRECISION.reset(reset)


def compute_token(*objs: Any, precision: int | None = DEFAULT_TOKEN_PRECISION) -> str:
    r"""Compute a deterministic token over the given objects.

    Parameters
    ----------
    \*objs : Any
        Objects to include in the token. The call is positional so that
        callers cannot accidentally pass the same objects in a different
        order and get the same token.
    precision : int or None, optional
        Significant digits (1-15) kept when hashing floats, relative to each
        array's largest magnitude. ``None`` hashes floats bit for bit.

    Returns
    -------
    str
        A ``"dask:<hex>"`` token string.

    Raises
    ------
    dask.tokenize.TokenizationError
        If an object has no deterministic tokenizer.

    Examples
    --------
    >>> compute_token("hello", 42)
    'dask:...'
    >>> compute_token("hello", 42) == compute_token("hello", 42)
    True
    """
    _check_precision(precision)
    reset = _CONTEXT.set(_Context(precision, _path_roots()))
    try:
        # One tuple argument, so every element goes through normalize_token
        # (dask skips dispatch for top-level floats, strings and paths).
        return _TOKEN_PREFIX + dask_tokenize(objs, ensure_deterministic=True)
    finally:
        _CONTEXT.reset(reset)


def compute_arguments_hash(arguments: dict[str, Any]) -> str:
    """Tokenize a step's arguments dictionary.

    Keys are hashed in sorted order, so semantically identical argument dicts
    produce identical tokens even when supplied via different code paths.

    Parameters
    ----------
    arguments : dict
        The step's ``arguments`` dictionary from the workflow spec.

    Returns
    -------
    str
        A ``"dask:"``-prefixed token string, or ``"untokenizable:<exc>"``.
    """
    try:
        return compute_token(arguments)
    except Exception as exc:
        LOG.warning("Could not tokenize arguments: %s", exc)
        return f"{_UNTOKENIZABLE_PREFIX}{type(exc).__name__}"


def compute_step_output_token(
    step_output: Any,
    plugin_name: str,
    plugin_kind: str,
    arguments: dict[str, Any],
    upstream_tokens: dict[str, str] | None = None,
) -> str:
    """Compute a step's ``output_token`` for provenance attrs.

    The token MUST change when any of *plugin identity*, *arguments*,
    *upstream tokens* or the output content change. It MUST NOT change for
    runtime provenance (timestamps, versions), the output root, or float
    noise below the :func:`token_precision` in effect (default
    ``DEFAULT_TOKEN_PRECISION``). Output formatter steps also
    hash the decoded content of every file in ``attrs["output_products"]``.

    Parameters
    ----------
    step_output : Any
        The return value of a step's ``call()`` method (a Dataset, DataTree,
        numpy array, dict, etc.).
    plugin_name : str
        Plugin name (e.g. ``"abi_netcdf"``).
    plugin_kind : str
        Plugin kind (e.g. ``"reader"``).
    arguments : dict
        The step's ``arguments`` dictionary.
    upstream_tokens : dict[str, str] or None
        Mapping of upstream step-id -> output_token, or ``None`` for
        reader steps with no dependencies.

    Returns
    -------
    str
        A ``"dask:"``-prefixed token, or ``"untokenizable:<exc>"`` if
        tokenization raises an exception.
    """
    try:
        output_files = ()
        if plugin_kind == "output_formatter":
            products = getattr(step_output, "attrs", {}).get("output_products")
            output_files = tuple(OutputFile(path) for path in products or ())
        return compute_token(
            plugin_name,
            plugin_kind,
            compute_arguments_hash(arguments),
            tuple(sorted((upstream_tokens or {}).items())),
            step_output,
            output_files,
            precision=_STEP_PRECISION.get(),
        )
    except Exception as exc:
        LOG.warning(
            "Could not tokenize output from %s/%s: %s",
            plugin_kind,
            plugin_name,
            exc,
        )
        return f"{_UNTOKENIZABLE_PREFIX}{type(exc).__name__}"
