# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit test module for interpolator interface preprocessing."""

import pytest
import xarray as xr

from geoips.interfaces import interpolators

dt_no_sector = xr.DataTree.from_dict(
    {
        "/": xr.Dataset(coords={"time": [1, 2, 3]}),
        "/ocean": xr.Dataset(
            {
                "temperature": ("time", [4, 5, 6]),
                "salinity": ("time", [7, 8, 9]),
            },
            attrs={"plugin_kind": "reader"},
        ),
        "/atmosphere": xr.Dataset(
            {
                "temperature": ("time", [2, 3, 4]),
                "humidity": ("time", [3, 4, 5]),
            }
        ),
    }
)

dt_with_sector = xr.DataTree.from_dict(
    {
        "/": xr.Dataset(coords={"time": [1, 2, 3]}),
        "/ocean": xr.Dataset(
            {
                "temperature": ("time", [4, 5, 6]),
                "salinity": ("time", [7, 8, 9]),
            },
            attrs={"plugin_kind": "reader"},
        ),
        "/atmosphere": xr.Dataset(
            {
                "temperature": ("time", [2, 3, 4]),
                "humidity": ("time", [3, 4, 5]),
            },
            attrs={"plugin_kind": "sector"},
        ),
    }
)

interp_plg = interpolators.get_plugin("interp_nearest")


def test_pre_call_interpolator_accepts_explicit_area_def():
    """Interpolator pre-call accepts an explicitly supplied area definition."""
    data, kwargs = interp_plg._pre_call(
        dt_no_sector, _obp_initiated=True, area_def="area"
    )

    assert data is dt_no_sector
    assert kwargs["area_def"] == "area"
    assert kwargs["input_xarray"].attrs["plugin_kind"] == "reader"
    assert isinstance(kwargs["output_xarray"], xr.Dataset)
    assert kwargs["varlist"] == ["temperature", "salinity", "time"]


def test_pre_call_interpolator_no_area_def():
    """Interpolator pre-call requires a resolved area definition."""
    with pytest.raises(RuntimeError, match="area definition.*sector"):
        interp_plg._pre_call(dt_with_sector, _obp_initiated=True)


def test_pre_call_interpolator_prepares_legacy_call_kwargs():
    """Interpolator pre-call prepares legacy call kwargs without calling call()."""
    data, kwargs = interp_plg._pre_call(
        dt_with_sector, _obp_initiated=True, area_def="area"
    )

    assert data is dt_with_sector
    assert kwargs["area_def"] == "area"
    assert kwargs["input_xarray"].attrs["plugin_kind"] == "reader"
    assert isinstance(kwargs["output_xarray"], xr.Dataset)
    assert kwargs["varlist"] == ["temperature", "salinity", "time"]


def test_pre_call_interpolator_default_varlist_skips_latitude_longitude():
    """Target lat/lon come from the area_def, so they are not interpolated."""
    tree = xr.DataTree.from_dict(
        {
            "/reader": xr.Dataset(
                {"B14BT": ("x", [1.0])},
                coords={"latitude": ("x", [0.0]), "longitude": ("x", [0.0])},
                attrs={"plugin_kind": "reader"},
            )
        }
    )
    _, kwargs = interp_plg._pre_call(tree, _obp_initiated=True, area_def="area")
    assert kwargs["varlist"] == ["B14BT"]
