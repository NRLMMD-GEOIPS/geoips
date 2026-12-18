# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for normalizing GeoIPS xarray coordinate conventions."""

from __future__ import annotations

from typing_extensions import deprecated

import xarray as xr

from geoips import deprecation
from geoips.utils.xarray_accessors._shared import _GEOIPS_COORD_NAMES

GEOIPS_COORD_NAMES = deprecation.deprecate_instance(
    _GEOIPS_COORD_NAMES,
    """
    Component: xarray utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Validate coordinates through accessor methods instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)


@deprecation.deprecate_callable()
@deprecated("""
    Component: xarray utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use dataset.geoips.normalize_standard_coords() instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """)
def normalize_geoips_dataset_coords(dataset):
    """Return *dataset* with standard GeoIPS coordinate variables set as coords.

    GeoIPS readers and legacy plugins commonly expose geolocation variables as
    regular xarray data variables. For OBP routing and type conversion, latitude
    and longitude should remain available through normal xarray access patterns
    while not being mistaken for science/product data variables.

    Parameters
    ----------
    dataset : Any
        Object to normalize. Non-Dataset objects are returned unchanged.

    Returns
    -------
    Any
        The normalized xarray Dataset, or the original object if it is not a
        Dataset or has no standard GeoIPS coordinate variables in ``data_vars``.
    """
    if not isinstance(dataset, xr.Dataset):
        return dataset
    return dataset.geoips.normalize_standard_coords()
