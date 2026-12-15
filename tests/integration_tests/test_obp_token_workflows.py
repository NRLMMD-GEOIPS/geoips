# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Run every OBP workflow that has a ``test`` section, in-process (#1548).

Replaces one ``geoips test workflow`` subprocess per workflow: GeoIPS and its
plugin registries load once per pytest (or xdist worker) process.
"""

import logging
from datetime import datetime, timezone
from pathlib import Path

import cartopy.feature as cfeature
import pytest

from geoips.commandline.geoips_test import resolve_token_precision, run_workflow_test
from geoips.config import config
from geoips.filenames.base_paths import PATHS
from geoips.interfaces import workflows
from geoips.pydantic_models.v1.tokens import TokenManifestModel, update_golden

TEST_WORKFLOWS = sorted(wf["name"] for wf in workflows.get_plugins() if wf.get("test"))

# Triaged in #1552. strict: a workflow that starts passing must leave this list.
_CHECKER = "#1552: output checker mismatch"
_LIST_INDEX = "#1552: IndexError, list index out of range"
_MWR_MERGE = "#1552: MergeError, conflicting 'latitude'"
_NO_ALG_ARGS = "#1552: algorithm missing 'variables' and 'product_name'"
KNOWN_FAILURES = {
    "abi.static.dmw.imagery.windbarbs": "#1552: IndexError, 1-D array given 3 indices",
    "abi_static_nasa_dust_rgb_imagery_clean": "#1552: ndarray has no 'fill_value'",
    "abi_static_test_visible_logarithmic_imagery_clean": _CHECKER,
    "abi_static_visible_imagery_clean": _CHECKER,
    "ami_static_mst_absdiff_ir_bd_imagery_clean": _NO_ALG_ARGS,
    "dmw_high": "#1552: windbarbs coverage checker needs 'variable_name'",
    "fci_static_visible_imagery_annotated": "#1552: concatenate dimension mismatch",
    "gfs_static_waveheight_imagery_clean": _NO_ALG_ARGS,
    "gfs_static_windspeed_imagery_clean": "#1552: '/' in a DataTree variable name",
    "mwr_tb165_imagery_clean": _MWR_MERGE,
    "mwr_tb180_imagery_clean": _MWR_MERGE,
    "mwr_tb325_15_imagery_clean": _MWR_MERGE,
    "mwr_tb50_imagery_clean": _MWR_MERGE,
    "mwr_tb89_imagery_clean": _MWR_MERGE,
    "output_checker": _CHECKER,
    "seviri_wv_upper_unprojected_image": "#1552: interpolator has no area_def",
    "smap_unsectored_text_winds": "#1552: MergeError, conflicting 'wind_speed_kts'",
    "test_workflow": _CHECKER,
    "viirs_static_visible_imagery_clean": "#1552: 'xarray_obj' not filled",
    "viirsclearnight_night_vis_ir_geoips1_imagery_annotated": _LIST_INDEX,
    "viirsclearnight_night_vis_ir_geoips1_unprojected_image": _LIST_INDEX,
    "viirsday_global_night_vis_ir_cogeotiff_rgba": _LIST_INDEX,
}
assert KNOWN_FAILURES.keys() <= set(TEST_WORKFLOWS), "stale KNOWN_FAILURES entry"

_NATURAL_EARTH_CRS = [
    (feature, feature.crs)
    for feature in vars(cfeature).values()
    if isinstance(feature, cfeature.NaturalEarthFeature)
]


@pytest.fixture(autouse=True)
def patch_plugin_registry():
    """Use the real plugin registry, not the conftest's synthetic plugins."""


@pytest.fixture(autouse=True)
def fresh_natural_earth():
    """Draw maps as a fresh ``geoips run`` process does.

    On a scale's first load, cartopy swaps a Natural Earth feature's ``crs`` for
    its shapefile's, after ``FeatureArtist.draw`` has read it. A process's first
    map projects coastlines from PlateCarree and later maps from WGS 84. Before
    cartopy 0.26.0 (SciTools/cartopy#2653) those differ by a few antialiased
    pixels, so outputs would depend on test order.
    """
    # shortcut: uses cartopy internals (true in 0.25-0.26); drop once cartopy
    # reads feature.crs after loading geometries.
    cfeature._NATURAL_EARTH_GEOM_CACHE.clear()
    for feature, crs in _NATURAL_EARTH_CRS:
        feature._crs = crs


@pytest.fixture
def workflow_log(name, caplog):
    """Also write the test's log, at INFO, to its own file; yield the path."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d.%H%M%S")
    log_dir = Path(PATHS["GEOIPS_OUTDIRS"], "logs", "pytests", "integration")
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / f"{stamp}.{name}.log"
    caplog.set_level(logging.INFO)
    handler = logging.FileHandler(path)
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s %(filename)s:%(lineno)d %(levelname)s: %(message)s"
        )
    )
    logging.getLogger().addHandler(handler)
    yield path
    logging.getLogger().removeHandler(handler)
    handler.close()


@pytest.mark.token
@pytest.mark.full
@pytest.mark.integration
@pytest.mark.parametrize(
    "name",
    [
        (
            pytest.param(
                n, marks=pytest.mark.xfail(reason=KNOWN_FAILURES[n], strict=True)
            )
            if n in KNOWN_FAILURES
            else n
        )
        for n in TEST_WORKFLOWS
    ],
)
def test_obp_workflow(name, fail_on_missing_data, workflow_log, request):
    """Run a workflow's test section in-process; its output checks must pass.

    With ``--update-tokens`` (or ``GEOIPS_UPDATE_TOKENS=1``) every output check
    runs, then the step tokens are written as this architecture's golden.
    """
    # Expanded like `geoips test workflow`; no rebuild, so xdist workers never race.
    workflow = workflows.get_plugin(name, _expand=True, rebuild_registries=False)
    if not workflow["test"]["filenames"]:
        # shortcut: globs matching nothing are dropped at load, so only a fully
        # missing dataset is caught; name the missing pattern once #1453 lands.
        msg = f"No test data for OBP workflow {name!r}: test.fnames matched no files"
        if fail_on_missing_data:
            raise FileNotFoundError(msg)
        pytest.xfail(msg)
    update = request.config.getoption("--update-tokens") or config.test.update_tokens
    result = run_workflow_test(workflow, policy="always" if update else None)
    log = f"\nLog file: {workflow_log}"
    assert not result.failed, f"Output checks failed: {result.failed}{log}"
    if update:
        manifest = TokenManifestModel.from_tree(
            result.tree, workflow=name, precision=resolve_token_precision(workflow)
        )
        path, diff = update_golden(manifest)
        changed = "unchanged" if diff is None else f"{len(diff)} changed"
        logging.getLogger(__name__).warning("Golden %s: %s step tokens", path, changed)
        return
    assert not result.error, result.error + log
