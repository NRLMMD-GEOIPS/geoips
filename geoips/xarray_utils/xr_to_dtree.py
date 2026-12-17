# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Takes in a dictionary of xarrays and converts to xarray datatree."""

from typing_extensions import deprecated

import logging
import xarray as xr

from geoips import deprecation, utils  # noqa: F401

LOG = logging.getLogger(__name__)


@deprecated(
    """
    Component: xarray utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use xarray.DataTree.geoips.from_dict_with_metadata instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def xarray_to_datatree(xarray_dict):
    """Convert a flat (non nested) dictionary of xarrays to DataTree format."""
    return xr.DataTree.geoips.from_dict_with_metadata(xarray_dict)
