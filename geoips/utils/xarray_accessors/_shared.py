# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Shared utilities for GeoIPS's xarray accessors, including reused base classs."""

from datetime import datetime
import functools
from typing import Final, Literal

import numpy as np
import xarray as xr

from geoips.utils.time import get_datetime_from_datetime64
from geoips.utils.types.converter_registry import converter_registry
from geoips.utils.types.datatree_ditto import DataTreeDitto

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

    accessor_type: type[xr.DataTree] | type[xr.Dataset] | type[xr.DataArray] | None = (
        None
    )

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


class ConverterMixin:
    """Mixin for type conversion helpers for DataTree and Dataset only."""

    def __init__(self, *args, **kwargs):
        """Register instance method like conversion attributes."""
        super().__init__(*args, **kwargs)
        self.convert_to = AccessorConverter(self, "to")

    def __init_subclass__(cls, *args, **kwargs):
        """Register class method like conversion attributes."""
        super().__init_subclass__(*args, **kwargs)
        cls.convert_from = AccessorConverter(cls, "from")


class AccessorConverter:
    """Uni-directional wrapper of converter_registry for accessor use."""

    # Mapping attr names on this object to type listings in the registry
    type_lookups: dict[str, type] = {
        "ndarray": np.ndarray,
        "masked_array": np.ma.MaskedArray,
        "dataarray": xr.DataArray,
    }

    def __init__(
        self,
        accessor: GeoipsAccessor | type[GeoipsAccessor],
        direction: Literal["to", "from"],
        cast_to_dataset: bool = False,
    ):
        self._accessor = accessor
        self._direction = direction
        self._cast_to_dataset = cast_to_dataset

    def __getitem__(self, key: type):
        """Fetch converter callable for indexing-style lookup."""
        this_type = (
            xr.Dataset if self._cast_to_dataset else self._accessor.accessor_type
        )
        if self._direction == "to":
            this_converter = converter_registry.get_converter(this_type, key)

            @functools.wraps(this_converter)
            def converter(*args, **kwargs):
                data = self._accessor._data
                if self._cast_to_dataset and isinstance(data, xr.DataTree):
                    data = data.geoips.as_mutable_dataset
                return this_converter(data, *args, **kwargs)

        else:
            this_converter = converter_registry.get_converter(key, this_type)
            if issubclass(this_type, xr.Dataset) and issubclass(
                self._accessor.accessor_type, xr.DataTree
            ):

                @functools.wraps(this_converter)
                def converter(*args, **kwargs):
                    dataset = this_converter(*args, **kwargs)
                    return DataTreeDitto(dataset)

            else:
                converter = this_converter
        return converter

    def __getattr__(self, name):
        """Return result of converter on attr-style lookup."""
        return self[self.type_lookups[name]]()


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
