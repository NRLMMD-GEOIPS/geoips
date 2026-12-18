# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Apply min/max values, normalize, and invert data arrays.

Renamed in v2.0.0 to geoips.utils.corrections; this file remains, but deprecated, for
backwards compatibility.
"""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.corrections


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def mask_day(data_array, sunzen_array, max_zenith=90):
    """Mask where solar zenith angle less than the maxinum specified value.

    Mask all pixels within the data array where the solar zenith angle is less
    than the maxinum specified value.

    Parameters
    ----------
    data_array : numpy.ndarray or numpy.ma.MaskedArray
        data values to be masked
    sunzen_array : numpy.ndarray
        numpy.ndarray or numpy.ma.MaskedArray of solar zenith angles,
        of the same shape as the data array
    max_zenith : float, optional
        Mask all locations in data_array where sunzen_array is less
        than max_zenith, by default 90

    Returns
    -------
    numpy.ma.MaskedArray
        Data array with all locations corresponding to a
        solar zenith angle less than max_zenith masked.
    """
    return geoips.utils.corrections.mask_day(
        data_array=data_array, sunzen_array=sunzen_array, max_zenith=max_zenith
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def mask_night(data_array, sunzen_array, min_zenith=90):
    """Mask where solar zenith angle greater than the minimum specified value.

    Mask all pixels within the data array where the solar zenith angle is
    greater than the mininum specified value.

    Parameters
    ----------
    data_array : numpy.ndarray or numpy.ma.MaskedArray
        data values to be masked.
    sunzen_array : numpy.ndarray or numpy.ma.MaskedArray
        array of solar zenith angles, same shape as the data array.
    min_zenith : float, optional
        Mask all locations in data_array where sunzen_array is greater than
        min_zenith, by default 90.

    Returns
    -------
    numpy.ma.MaskedArray
        Data array with all locations corresponding to a
        solar zenith angle greater than min_zenith masked.
    """
    return geoips.utils.corrections.mask_night(
        data_array=data_array, sunzen_array=sunzen_array, min_zenith=min_zenith
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_gamma(data_array, gamma):
    """Apply gamma correction to all values in the data array.

    Gamma correction applied as: data_array ** (1.0 / float(gamma))

    Parameters
    ----------
    data_array : numpy.ndarray or numpy.ma.MaskedArray
        data array to which gamma will be applied
    gamma : float
        gamma correction value

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        if data_array was MaskedArray with gamma correction applied
        data_array ** (1.0 / float(gamma))
    """
    return geoips.utils.corrections.apply_gamma(data_array=data_array, gamma=gamma)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_solar_zenith_correction(data_array, sunzen_array):
    """Apply solar zenith angle correction to all values in data_array.

    Solar zenith correction applied as: data / cos(sunzen)

    Parameters
    ----------
    data_array : numpy.ndarray or numpy.ma.MaskedArray
        data values to be masked
    sunzen_array : numpy.ndarray or numpy.ma.MaskedArray
        solar zenith angles of the same shape as the data array.

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray if original
        data_array was MaskedArray with each value in the
        data_array divided by cos(sunzen).
    """
    return geoips.utils.corrections.apply_solar_zenith_correction(
        data_array=data_array, sunzen_array=sunzen_array
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_scale_factor(data_array, scale_factor):
    """Apply scale factor to all values in data_array.

    Scale factor applied as: data_array * scale_factor

    Parameters
    ----------
    data_array : numpy.ndarray or numpy.ma.MaskedArray
        data values to be scaled
    scale_factor : float
        requested scale factor

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        Input data array with scale factor applied
        data_array * scale_factor
    """
    return geoips.utils.corrections.apply_scale_factor(
        data_array=data_array, scale_factor=scale_factor
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_offset(data_array, offset):
    """Apply offset to all values in data_array.

    Offset applied as: data_array + offset

    Parameters
    ----------
    data_array : numpy.ndarray or numpy.ma.MaskedArray
        data values to which offset will be applied.
    scale_factor : float
        requested offset.

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        Input data array with offset applied
        data_array + offset
    """
    return geoips.utils.corrections.apply_offset(data_array=data_array, offset=offset)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_minimum_value(data, min_val, outbounds):
    """Apply minimum values to an array of data.

    Parameters
    ----------
    data : numpy.ndarray or numpy.ma.MaskedArray
        data values to which the minimum value will be applied.
    min_val : float
        The minimum bound to be applied to the input data as a scalar.
    outbounds : str
        Method to use when applying bounds as a string. Valid values are:
          retain: keep all pixels as is
          mask: mask all pixels that are out of range.
          crop: set all out of range values to min_val.

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        Input data array with values below 'min_val'
        retained, cropped, or masked appropriately.
    """
    return geoips.utils.corrections.apply_minimum_value(
        data=data, min_val=min_val, outbounds=outbounds
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_maximum_value(data, max_val, outbounds):
    """Apply maximum value to an array of data.

    Parameters
    ----------
    data : numpy.ndarray or numpy.ma.MaskedArray
        data values to which the maximum value will be applied.
    max_val : float
        The maximum bound to be applied to the input data as a scalar.
    outbounds : str
        Method to use when applying bounds as a string. Valid values are:
          retain: keep all pixels as is
          mask: mask all pixels that are out of range.
          crop: set all out of range values to max_val.

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        Input data array with values above 'max_val'
        retained, cropped, or masked appropriately.
    """
    return geoips.utils.corrections.apply_maximum_value(
        data=data, max_val=max_val, outbounds=outbounds
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_data_range(
    data,
    min_val=None,
    max_val=None,
    min_outbounds="crop",
    max_outbounds="crop",
    norm=True,
    inverse=False,
):
    """
    Apply minimum and maximum values to an array of data.

    Normalize, invert, and handle out of bounds data as requested.

    Parameters
    ----------
    data : numpy.ndarray or numpy.ma.MaskedArray
        data values to which the data range will be applied.
    min_val : float, default None
        * The minimum bound to be applied to the input data as a scalar,
        * If None, use data.min().
    max_val : float, default=None
        * The maximum bound to be applied to the input data as a scalar.
        * If None, use data.max().
    min_outbounds : str, default='crop'
        Method to use when applying bounds as a string. Valid values are:

        * retain: keep all pixels as is
        * mask: mask all pixels that are out of range.
        * crop: set all out of range values to min_val
    max_outbounds : str, default='crop'
        Method to use when applying bounds as a string. Valid values are:

        * retain: keep all pixels as is
        * mask: mask all pixels that are out of range.
        * crop: set all out of range values to max_val
    norm : bool, default=True
        Boolean flag indicating whether to normalize (True) or not (False).

        * If True, returned data will be in the range from 0 to 1.
        * If False, returned data will be in the range min_val to max_val.
    inverse : bool, default=False
        Boolean flag indicating whether to invert data (True) or not (False).

        * If True, returned data will be inverted
        * If False, returned data will not be inverted

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        Input data array with values above 'max_val' or below 'min_val'
        retained, cropped, or masked.
    """
    return geoips.utils.corrections.apply_data_range(
        data=data,
        min_val=min_val,
        max_val=max_val,
        min_outbounds=min_outbounds,
        max_outbounds=max_outbounds,
        norm=norm,
        inverse=inverse,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def invert_data_range(data, min_val=None, max_val=None):
    """
    Invert data range to an array of data.

    Parameters
    ----------
    data : numpy.ndarray or numpy.ma.MaskedArray
        data values to which the data range will be applied.
    min_val : float, optional
        The minimum bound to be applied to the input data as a scalar,
        by default None, which results in data.min().
    max_val : float, optional
        The maximum bound to be applied to the input data as a scalar.
        by default None, which results in data.max().

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        Input data array with values inverted.
    """
    return geoips.utils.corrections.invert_data_range(
        data=data, min_val=min_val, max_val=max_val
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def normalize(data, min_val=None, max_val=None, min_bounds="crop", max_bounds="crop"):
    """
    Normalize data array with min_val and max_val to range 0 to 1.

    Default to cropping outside requested data range.

    Parameters
    ----------
    data : numpy.ndarray or numpy.ma.MaskedArray
        data values to which the data range will be applied.
    min_val : float, default=None
        * The minimum bound to be applied to the input data as a scalar,
        * If None, use data.min().
    max_val : float, default=None
        * The maximum bound to be applied to the input data as a scalar.
        * If None, use data.max().
    min_outbounds : str, default='crop'
        Method to use when applying bounds as a string. Valid values are:

        * retain: keep all pixels as is
        * mask: mask all pixels that are out of range.
        * crop: set all out of range values to min_val
    max_outbounds : str, default='crop'
        Method to use when applying bounds as a string. Valid values are:

        * retain: keep all pixels as is
        * mask: mask all pixels that are out of range.
        * crop: set all out of range values to max_val

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray
        Input data array normalized between 0 and 1, with values above
        'max_val' or below 'min_val' retained, cropped, or masked.
    """
    # Determine if mask is currently hardened
    return geoips.utils.corrections.normalize(
        data=data,
        min_val=min_val,
        max_val=max_val,
        min_bounds=min_bounds,
        max_bounds=max_bounds,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def apply_satellite_zenith_cutoff(data_array, satzen_array, satzen_angle_cutoff):
    """Apply satellite zenith angle cutoff to data_array.

    Mask values in data_array where satzen_array values exceed the cutoff threshold.

    Parameters
    ----------
    data_array : numpy.ndarray or numpy.ma.MaskedArray
        data values to be masked
    satzen_array : numpy.ndarray or numpy.ma.MaskedArray
        satellite zenith angles of the same shape as the data array.
    satzen_angle_cutoff : float
        Cutoff threshold for satellite zenith angle

    Returns
    -------
    numpy.ndarray
        Return numpy.ndarray or numpy.ma.MaskedArray if original
        data_array was MaskedArray with each value in the
        data_array divided by cos(sunzen).
    """
    return geoips.utils.corrections.apply_satellite_zenith_cutoff(
        data_array=data_array,
        satzen_array=satzen_array,
        satzen_angle_cutoff=satzen_angle_cutoff,
    )


deprecation.deprecate_module(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.corrections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
