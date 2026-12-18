# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Introspection functions on data arrays.

Contents moved in v2.0.0 to geoips.utils.numeric; this file remains, but deprecated, for
backwards compatibility.
"""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.numeric


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.numeric instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def percent_unmasked(data_array):
    """Determine percent of a numpy.ma.Masked array that is not masked.

    Parameters
    ----------
    data_array : numpy.ma.MaskedArray
        Final processed array from which to determine coverage

    Returns
    -------
    float
        percent of input data array that is not masked.
    """
    return geoips.utils.numeric.percent_unmasked(data_array=data_array)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.numeric instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def percent_not_nan(data_array):
    """Determine percent of a numpy.ndarray that is not NaN values.

    Parameters
    ----------
    data_array : numpy.ndarray
        Final processed array from which to determine coverage, invalid values
        specified by "numpy.nan".

    Returns
    -------
    float
        percent of input data array that is not numpy.nan.
    """
    return geoips.utils.numeric.percent_not_nan(data_array=data_array)


deprecation.deprecate_module(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.numeric instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
