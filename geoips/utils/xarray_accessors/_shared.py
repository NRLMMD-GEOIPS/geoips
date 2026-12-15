# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Shared utilities for GeoIPS's xarray accessors, including reused base classs."""

from datetime import datetime
import functools
from typing import Final

import numpy as np
import xarray as xr

from geoips.utils.time import get_datetime_from_datetime64

_GEOIPS_COORD_NAMES: Final = {
    "latitude",
    "longitude",
    "satellite_zenith_angle",
    "satellite_azimuth_angle",
    "solar_zenith_angle",
    "solar_azimuth_angle",
}


class GeoipsAccessor:
    """Base class for GeoIPS xarray accessors."""

    def __init__(self, xarray_obj):
        """Create accessor."""
        self._data = xarray_obj
        self.validate = BooleanValidator(self)


class DatetimeMixin:
    """Mixin for geoips datetime helpers for Dataset and DataArray only."""

    @staticmethod
    def _scalar_time_reduction(data: xr.DataArray, method: str) -> datetime:
        """Get a particular representative time value."""
        reduced = getattr(data, method)().to_dict()["data"]
        # (Pre-existing comment from 2022, TBD current relevance)
        # Hack to get around bug in most recent version of numpy
        if reduced is None:
            goodinds = np.ma.where(data.to_masked_array())
            reduced = get_datetime_from_datetime64(
                getattr(data.to_masked_array()[goodinds], method)()
            )
        return reduced

    def get_minimum_time(self, time_coord: str = "time") -> datetime:
        """Get the minimum time as a datetime object from xarray object.

        Parameters
        ----------
        time_coord : str
            Timestamp variable name from which to extract the minimum time

        Returns
        -------
        datetime.datetime
            Python datetime.datetime object representing minimum time of the
            Dataset or DataArray
        """
        # If requested varname is not even in the xarray object, just
        # return None rather than failing.
        if time_coord not in getattr(
            self._data, "variables", {}
        ) and time_coord not in getattr(self._data, "coords", {}):
            return None
        return DatetimeMixin._scalar_time_reduction(self._data[time_coord], "min")

    def get_maximum_time(self, time_coord: str = "time") -> datetime:
        """Get the maximum time as a datetime object from xarray object.

        Parameters
        ----------
        time_coord : str
            Timestamp variable name from which to extract the maximum time

        Returns
        -------
        datetime.datetime
            Python datetime.datetime object representing maximum time of the
            Dataset or DataArray
        """
        # If requested varname is not even in the xarray object, just
        # return None rather than failing.
        if time_coord not in getattr(
            self._data, "variables", {}
        ) and time_coord not in getattr(self._data, "coords", {}):
            return None
        return DatetimeMixin._scalar_time_reduction(self._data[time_coord], "max")


class BooleanValidator:
    """Turn bool attributes into Pydantic-style validation checks."""

    def __init__(self, accessor: GeoipsAccessor) -> None:
        self._accessor = accessor

    def __getattr__(self, name: str) -> xr.DataTree | xr.Dataset | xr.DataArray:
        """Wrap accessor attrs to raise error on False-like results."""
        bool_result = getattr(self._accessor, name, None)
        if bool_result is None:
            raise AttributeError(f"Attribute {name} not found on accessor.")
        if callable(bool_result):
            # Workaround for methods rather than properties
            @functools.wraps(bool_result)
            def wrapper(*args, **kwargs):
                if bool_result(*args, **kwargs):
                    return self._accessor._data
                else:
                    raise ValueError(f"{name}() did not return True.")

            return wrapper
        elif bool_result:
            return self._accessor._data
        else:
            raise ValueError(f"{name} is not True.")
