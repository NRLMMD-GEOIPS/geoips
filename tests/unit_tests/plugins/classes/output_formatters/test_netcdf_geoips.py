# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Unit tests for the netcdf_geoips output formatter."""

import numpy as np
import xarray as xr

from geoips.plugins.classes.output_formatters.netcdf_geoips import PLUGIN_CLASS


def test_writes_with_to_netcdf_kwargs(tmp_path):
    """The 1.20 writer kwargs reach a writer that accepts them."""
    ds = xr.Dataset(
        {
            "Infrared": (("y", "x"), np.ones((2, 2))),
            "other": (("y", "x"), np.zeros((2, 2))),
        },
        attrs={"source_name": "abi", "platform_name": "goes-16", "meta": {"k": 1}},
    )
    out = str(tmp_path / "out.nc")
    result = PLUGIN_CLASS().call(
        ds,
        product_names=["Infrared"],
        output_fnames=[out],
        to_netcdf_kwargs={"format": "NETCDF4"},
    )
    assert result == [out]
    with xr.open_dataset(out) as written:
        assert list(written.data_vars) == ["Infrared"]


def test_writes_coords_as_data_variables(tmp_path):
    """OBP lat/lon coords are written as data variables, like SSP output."""
    ds = xr.Dataset(
        {"Infrared": (("y", "x"), np.ones((2, 2)))},
        coords={
            "latitude": (("y", "x"), np.zeros((2, 2))),
            "longitude": (("y", "x"), np.zeros((2, 2))),
        },
        attrs={"source_name": "abi", "platform_name": "goes-16"},
    )
    out = str(tmp_path / "out.nc")
    PLUGIN_CLASS().call(ds, product_names=["Infrared"], output_fnames=[out])
    with xr.open_dataset(out) as written:
        assert set(written.data_vars) == {"Infrared", "latitude", "longitude"}
        assert not written.coords
