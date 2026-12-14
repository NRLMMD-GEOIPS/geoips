# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Run every OBP workflow that has a ``test`` section, in-process (#1548).

Replaces one ``geoips test workflow`` subprocess per workflow: GeoIPS and its
plugin registries load once per pytest (or xdist worker) process.
"""

import logging
from datetime import datetime, timezone
from pathlib import Path

import pytest

from geoips.commandline.geoips_test import run_workflow_test
from geoips.filenames.base_paths import PATHS
from geoips.interfaces import workflows

TEST_WORKFLOWS = sorted(wf["name"] for wf in workflows.get_plugins() if wf.get("test"))

# Triaged in #1552. strict: a workflow that starts passing must leave this list.
KNOWN_FAILURES = {}


@pytest.fixture(autouse=True)
def patch_plugin_registry():
    """Use the real plugin registry, not the conftest's synthetic plugins."""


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
def test_obp_workflow(name, fail_on_missing_data, workflow_log):
    """Run a workflow's test section in-process; its output checks must pass."""
    workflow = workflows.get_plugin(name)
    if not workflow["test"]["filenames"]:
        # shortcut: globs matching nothing are dropped at load, so only a fully
        # missing dataset is caught; name the missing pattern once #1453 lands.
        msg = f"No test data for OBP workflow {name!r}: test.fnames matched no files"
        if fail_on_missing_data:
            raise FileNotFoundError(msg)
        pytest.xfail(msg)
    _, failed = run_workflow_test(workflow)
    assert not failed, f"Output checks failed: {failed}\nLog file: {workflow_log}"
