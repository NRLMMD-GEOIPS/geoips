# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Test xarray DataArray, Dataset, and DataTree accessors."""

from datetime import datetime
from typing import Any

import pytest
import pandas as pd
import xarray as xr
import numpy as np

from geoips.utils.numeric import get_numpy_seeded_random_generator
import geoips.utils.xarray_accessors  # noqa: F401

rng = get_numpy_seeded_random_generator()


def create_mock_datatree(
    attrs: dict[str, Any],
    include_data: str | bool = True,
    child_attrs: dict[str, Any] | None = None,
    data_attrs: dict[str, Any] | None = None,
) -> xr.DataTree:
    """Create a mock DataTree given parameters.

    Parameters
    ----------
    attrs: dict
        Dictionary of attributes to attach to top level of datatree
    include_data: str or bool
        Include data on a child node given by the string value of this parameter (if
        str) or on the top level itself (if True), or omit data (if False)
    child_attrs: dict, optional
        Dictionary of attributes to include on child node, if exists,
    data_attrs: dict, optional
        Dictionary of attributes to include on data variable, if exists
    """
    if include_data:
        data = xr.DataArray(
            data=rng.random((5, 3, 3)),
            coords={
                "time": (
                    "t",
                    pd.date_range("2020-01-01T00:00", "2020-01-02T00:00", 5),
                ),
                "latitude": (("y", "x"), 40.0 + 0.1 * np.arange(9).reshape((3, 3))),
                "longitude": (("y", "x"), -105.0 + 0.1 * np.arange(9).reshape((3, 3))),
            },
            dims=("t", "y", "x"),
            name="data",
        )
        if data_attrs is not None:
            data.attrs = data_attrs
    dt = xr.DataTree()
    dt.attrs = attrs
    if isinstance(include_data, str):
        dt[include_data] = xr.DataTree(data.to_dataset())
        if child_attrs is not None:
            dt[include_data].attrs = child_attrs
    elif include_data is True:
        dt["data"] = data
    return dt


@pytest.fixture
def workflow_tree():
    """Create test xarray DataTree following expected workflow tree definition."""
    return create_mock_datatree(
        {"workflow_name": "test", "geoips_version": "2.0.0", "api_version": "v1"},
        include_data="reader",
        child_attrs={"filenames": ["sample.nc"]},
    )


@pytest.fixture
def script_tree():
    """Create test xarray DataTree following expected script tree definition."""
    return create_mock_datatree(
        {"execution_mode": "script", "retention_policy": "metadata_only"},
        include_data=False,
    )


@pytest.fixture
def step_tree():
    """Create test xarray DataTree following expected step tree definition."""
    return create_mock_datatree(
        {"step_id": "reader", "plugin_name": "netcdf", "plugin_version": "v1"},
        include_data=True,
        data_attrs={
            "units": "K",
            "long_name": "Absolute difference of temperature from reference",
        },
    )


@pytest.fixture
def sample_dataset(step_tree):
    """Create sample dataset from previous mock datatree."""
    return step_tree.to_dataset()


@pytest.fixture
def sample_dataarray(sample_dataset):
    """Create sample dataarray from previous mock dataset."""
    return sample_dataset["data"]


def test_dataarray_as_array(sample_dataarray):
    """Test da.geoips.as_array property."""
    array = sample_dataarray.geoips.as_array
    assert isinstance(array, np.ndarray)
    assert array.dtype == sample_dataarray.dtype
    assert array.shape == sample_dataarray.shape


def test_dataarray_datetime_mixin(sample_dataarray):
    """Test get_minimum_time and get_maximum_time."""
    min_time = sample_dataarray.geoips.get_minimum_time()
    max_time = sample_dataarray.geoips.get_maximum_time()
    assert min_time == datetime(2020, 1, 1, 0, 0, tzinfo=None)
    assert max_time == datetime(2020, 1, 2, 0, 0, tzinfo=None)


def test_dataset_fix_improper_datetimes(sample_dataset):
    """Test ds.geoips.fix_improper_datetimes."""
    ds_bad_time = sample_dataset.copy()
    ds_bad_time = ds_bad_time.assign_coords(
        {
            "time": xr.Variable(
                dims=("t",),
                data=np.linspace(-12, 12, 5) * 3600,
                attrs={"units": "seconds since 2020-01-01T12:00"},
            )
        }
    )
    ds = ds_bad_time.geoips.fix_improper_datetimes()
    min_time = ds.geoips.get_minimum_time()
    max_time = ds.geoips.get_maximum_time()
    assert min_time == datetime(2020, 1, 1, 12, 0, tzinfo=None)
    assert max_time == datetime(2020, 1, 2, 0, 0, tzinfo=None)


def test_dataset_normalize_standard_coords(sample_dataset):
    """Test ds.geoips.normalize_standard_coords, for already compliant ds."""
    xr.testing.assert_equal(
        sample_dataset, sample_dataset.geoips.normalize_standard_coords()
    )


def test_datatree_for_workflow_tree(workflow_tree):
    """Test the is_VARIETY_tree properties for workflow tree."""
    assert workflow_tree.geoips.is_workflow_tree
    assert not workflow_tree.geoips.is_script_tree
    assert not workflow_tree.geoips.is_step_tree


def test_datatree_for_script_tree(script_tree):
    """Test the is_VARIETY_tree properties for script tree."""
    assert not script_tree.geoips.is_workflow_tree
    assert script_tree.geoips.is_script_tree
    assert not script_tree.geoips.is_step_tree


def test_datatree_for_step_tree(step_tree):
    """Test the is_VARIETY_tree properties for step tree."""
    assert not step_tree.geoips.is_workflow_tree
    assert not step_tree.geoips.is_script_tree
    assert step_tree.geoips.is_step_tree
