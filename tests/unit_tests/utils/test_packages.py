# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit Tests for package handling utilities in GeoIPS."""

import logging
import pytest
from geoips.utils import packages

opt_importer = packages.import_optional_dependencies
importer_path = packages.__file__

LOG = logging.getLogger(__name__)

# err_str = f"Failed to import {err.name} at {filename}:{lineno}. "
# err_str += "If you need it, install it."


@pytest.mark.parametrize("loglevel", ["info", "debug", "warning", "error"])
def test_import_failure_using_log(loglevel, caplog):
    """Ensure that the test fails and that the log output is correct."""
    caplog.set_level(getattr(logging, loglevel.upper()))
    with opt_importer(loglevel=loglevel):
        """Attempt to import a package and print to LOG.info if the import fails."""
        import non_existent_package  # noqa

    err_str = f"Failed to import non_existent_package at {importer_path}:24. "
    err_str += "If you need it, install it."

    assert err_str in caplog.text


@pytest.mark.parametrize("loglevel", ["info", "debug", "warning", "error"])
def test_import_success_using_log(loglevel, caplog):
    """Ensure that the test succeeds and that the log output is empty."""
    caplog.set_level(getattr(logging, loglevel.upper()))
    with opt_importer(loglevel=loglevel):
        """Attempt to import a package and print to LOG.info if the import fails."""
        import numpy  # noqa

    assert caplog.text == ""
