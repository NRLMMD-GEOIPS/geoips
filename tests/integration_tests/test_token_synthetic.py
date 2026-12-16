# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Synthetic step token tier: plugins on tiny in-memory inputs, no test data (#1550).

Every algorithm, colormapper, interpolator and coverage checker of the geoips
package runs as a one-step order-based workflow on a small synthetic input. Its
step token is compared with ``tests/tokens/synthetic/<kind>/<plugin>/<arch_set>.json``
(the golden manifest format of ``geoips test workflow``), and its output gets a
quick numeric check, which is all that runs on an unknown architecture.
"""

import functools
import inspect
import re
import warnings

import numpy as np
import pytest
import xarray as xr
from pyresample.geometry import AreaDefinition

from geoips import interfaces
from geoips.config import config
from geoips.interfaces.class_based.workflow import Workflow
from geoips.pydantic_models.v1.tokens import (
    TokenManifestModel,
    collect_step_tokens,
    compare_tokens,
    load_golden,
    update_golden,
)
from geoips.pydantic_models.v1.workflows import WorkflowSpecModel
from geoips.utils.types.architecture import detect_arch_set
from geoips.utils.types.tokenization import DEFAULT_TOKEN_PRECISION, token_precision

KINDS = ("algorithm", "colormapper", "interpolator", "coverage_checker")
# The step kind whose output each kind's synthetic input stands in for.
UPSTREAM = {
    "algorithm": "interpolator",
    "interpolator": "reader",
    "coverage_checker": "algorithm",
}
# shortcut: geoips plugins only, since goldens live in the plugin's own repository;
# give load_golden a package to cover other installed plugin packages.
CASES = sorted(
    (kind, plg.name)
    for kind in KINDS
    for plg in getattr(interfaces, kind + "s").get_plugins()
    if type(plg).__module__.partition(".")[0] == "geoips"
)

SHAPE = (4, 5)
AREA = AreaDefinition(
    "synthetic",
    "synthetic 5x5 grid",
    "synthetic",
    {"proj": "eqc", "lat_0": 10.75, "lon_0": 21.0, "units": "m"},
    5,
    5,
    (-100000.0, -80000.0, 100000.0, 80000.0),
)
# Physical range of a variable, by name; anything else gets 0-1.
RANGES = [
    (r"BT$|^tb|^[HV]\d+$", (180.0, 320.0)),
    (r"Ref$", (0.0, 1.2)),
    (r"Rad$", (0.0, 1e-7)),
    (r"zenith", (0.0, 180.0)),
    (r"speed|kts", (0.0, 80.0)),
    (r"dir", (0.0, 360.0)),
    (r"pressure", (100.0, 1013.0)),
]
# Inputs a plugin needs that its product spec does not give: variables, extra
# leading dims (named, length 2), a trailing layer dim, or arguments.
INPUTS = {
    ("algorithm", "absdiff_mst"): {"lead": ("time",)},
    ("algorithm", "model_windbarbs"): {"variables": ["windspeed_kts", "winddir"]},
    ("coverage_checker", "center_radius_rgba"): {"layers": 4},
    ("coverage_checker", "rgba"): {"layers": 4},
    ("interpolator", "interp_grid"): {"args": {"method": "linear"}},
}

pytestmark = [
    pytest.mark.token,
    pytest.mark.synthetic,
    pytest.mark.base,
    pytest.mark.integration,
]


@pytest.fixture(autouse=True)
def patch_plugin_registry():
    """Use the real plugin registry, not the conftest's synthetic plugins."""


@functools.cache
def products():
    """Return geoips products, then geoips product defaults, in a stable order.

    Only geoips's own, like ``CASES``: a plugin package's product would change a
    case's arguments, and so its token, depending on what is installed.
    Cached: loading them validates every product YAML (~3 s).
    """
    return [
        prod
        for iface in (interfaces.products, interfaces.product_defaults)
        for prod in sorted(
            iface.get_plugins(), key=lambda p: (p.get("source_names") or [], p["name"])
        )
        if prod.get("package") == "geoips"
    ]


def product_spec(kind, name):
    """Return the first product, else product default, spec that uses the plugin."""
    for prod in products():
        if ((prod["spec"].get(kind) or {}).get("plugin") or {}).get("name") == name:
            return prod["name"], prod["spec"]
    return None, {}


def values(name, i, shape=SHAPE):
    """Return a deterministic array in *name*'s physical range, with a NaN."""
    lo, hi = next((r for p, r in RANGES if re.search(p, name)), (0.0, 1.0))
    arr = np.roll(np.linspace(lo, hi, np.prod(shape)).reshape(shape), 3 * i)
    arr[(0,) * (arr.ndim - 2) + (1, 2)] = np.nan
    return arr


def dataset(variables, lead=(), layers=None):
    """Return a reader-like Dataset of *variables* on lat/lon inside ``AREA``.

    *lead* names extra leading dims (length 2), *layers* a trailing one.
    """
    lead_shape = (2,) * len(lead)
    grid = (*lead, "y", "x")
    dims = grid + (("layer",) if layers else ())
    shape = lead_shape + SHAPE + ((layers,) if layers else ())
    lat = np.linspace(10.0, 11.5, SHAPE[0])[:, None] * np.ones(lead_shape + SHAPE)
    lon = np.linspace(20.0, 22.0, SHAPE[1])[None, :] * np.ones(lead_shape + SHAPE)
    data = {var: (dims, values(var, i, shape)) for i, var in enumerate(variables)}
    attrs = {
        "source_name": "synthetic",
        "platform_name": "synthetic",
        "interpolation_radius_of_influence": 20000,
    }
    return xr.Dataset(
        data,
        coords={"latitude": (grid, lat), "longitude": (grid, lon)},
        attrs=attrs,
    )


def recipe(kind, name):
    """Return the step arguments and synthetic input Dataset of one plugin."""
    product, spec = product_spec(kind, name)
    extra = INPUTS.get((kind, name), {})
    args = {
        **((spec.get(kind) or {}).get("plugin", {}).get("arguments") or {}),
        **extra.get("args", {}),
    }
    variables = extra.get("variables") or [
        v.split(":")[-1] for v in spec.get("variables") or ["B14BT"]
    ]
    params = inspect.signature(
        type(getattr(interfaces, kind + "s").get_plugin(name)).call
    ).parameters
    if kind == "colormapper":
        # Explicit defaults: OBP hands an argument-less colormapper its empty
        # input as the first positional parameter, e.g. data_range.
        defaults = {k: p.default for k, p in params.items() if p.default is not p.empty}
        return {**defaults, **args}, None
    if kind == "interpolator":
        return {**args, "varlist": variables}, dataset(variables)
    if kind == "coverage_checker":
        args.setdefault("variable_name", "data")
        return args, dataset([args["variable_name"]], layers=extra.get("layers"))
    lead = extra.get("lead", ())
    if "time_key" in params:
        lead = (args.get("time_key", params["time_key"].default),)
    args.update(variables=variables, product_name=product or name)
    return args, dataset(variables, lead)


def run_step(kind, name, args, data):
    """Run one plugin as a one-step workflow on *data*; return the workflow tree."""
    upstream = xr.DataTree()
    if data is not None:
        attrs = {"plugin_kind": UPSTREAM[kind]}
        if kind != "interpolator":
            attrs["area_definition"] = AREA
        upstream["synthetic"] = xr.DataTree(data.assign_attrs(attrs))
    spec = WorkflowSpecModel.model_validate(
        {"steps": {kind: {"kind": kind, "name": name, "arguments": args}}}
    )
    seed = Workflow._seed_branch_tree(upstream, AREA)
    return Workflow(spec, workflow_name=f"synthetic_{name}").call(workflow_tree=seed)


def check_output(kind, node):
    """Assert the step output looks like a real result of its kind."""
    if kind == "colormapper":
        assert node.attrs.get("mpl_colors_info"), "colormapper returned no colors"
    elif kind == "coverage_checker":
        assert 0 <= node.attrs["coverage"] <= 100, node.attrs["coverage"]
    else:
        arrays = [
            np.asarray(v, dtype=float) for v in node.to_dataset().data_vars.values()
        ]
        assert any(np.isfinite(a).any() for a in arrays), "no finite output values"


def test_every_kind_has_cases():
    """A plugin kind with no synthetic cases is a coverage gap, not a pass."""
    assert {kind for kind, _ in CASES} == set(KINDS)


@pytest.mark.parametrize("kind, name", CASES, ids=[f"{k}-{n}" for k, n in CASES])
def test_synthetic_token(kind, name, request):
    """Run a plugin on synthetic input; its step token must match the golden.

    With ``--update-tokens`` (or ``GEOIPS_UPDATE_TOKENS=1``) the token is written
    as this architecture's golden instead.
    """
    workflow = f"synthetic/{kind}/{name}"
    precision = DEFAULT_TOKEN_PRECISION
    with token_precision(precision):
        tree = run_step(kind, name, *recipe(kind, name))
    check_output(kind, tree[kind])
    if request.config.getoption("--update-tokens") or config.test.update_tokens:
        update_golden(
            TokenManifestModel.from_tree(tree, workflow=workflow, precision=precision)
        )
        return
    golden, reason = load_golden(workflow, precision)
    if golden is None:
        if detect_arch_set()[0] is None:
            warnings.warn(f"{workflow}: output checked, token not compared: {reason}")
            return
        pytest.fail(f"{reason.split(';')[0]}; create it with pytest --update-tokens")
    comparison = compare_tokens(golden, collect_step_tokens(tree))
    first = comparison["first_divergence"]
    assert comparison["match"], (
        f"{workflow} token differs from its {golden.arch.set} golden: "
        f"expected {first and first['expected']}, got {first and first['actual']}"
    )
