# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Routines for converting between units.

Renamed in v2.0.0 to geoips.utils.units; this file remains, but deprecated, for
backwards compatibility.
"""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.units


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.units instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def unit_conversion(data_array, input_units=None, output_units=None):
    """Convert array in units 'input_units' to units 'output_units'.

    Parameters
    ----------
    data_array : ndarray
        numpy.ndarray or numpy.MaskedArray of data values to be converted
    input_units : str, optional
        Units of input data array, defaults to None
    output_units : str, optional
        Units of output data array, defaults to None

    Returns
    -------
    MaskedArray
        Return numpy.ma.MaskedArray, with units converted
        from 'input_units' to 'output_units'
    """
    return geoips.utils.units.unit_conversion(
        data_array=data_array, input_units=input_units, output_units=output_units
    )


deprecation.deprecate_module(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.units instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
