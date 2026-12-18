# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for manipulating xarray Datasets and DataArrays."""

# Python Standard Libraries
import logging
from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.sectors.general
import geoips.utils.sectors.xarray_sectoring

LOG = logging.getLogger(__name__)

MIN_POINTS = deprecation.deprecate_instance(
    geoips.utils.sectors.xarray_sectoring.MIN_POINTS,
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.general.get_lat_lon_points instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_lat_lon_points(checklat, checklon, diff, sect_xarray, varname, drop=False):
    """Pull values from xarray Datasets in specified geographic location.

    Return points a given distance around a specified lat/lon location,
    from xarray Datasets.

    Parameters
    ----------
    checklat : float
        latitude of interest
    checklon : float
        longitude of interest
    diff : float
        check +- diff of latitude and longitude
    sect_xarray : Dataset
        xarray dataset containing 'latitude' 'longitude' and varname variables
    varname : str
        variable name of data array to use for returning data values

    Returns
    -------
    float, float, int
        * min value in range
        * max value in range
        * and number of points in range
    """
    return geoips.utils.sectors.general.get_lat_lon_points(
        checklat=checklat,
        checklon=checklon,
        diff=diff,
        sect_xarray=sect_xarray,
        varname=varname,
        drop=drop,
    )


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.general.get_lat_lon_points_numpy instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_lat_lon_points_numpy(
    checklat, checklon, diff, lat_array, lon_array, data_array
):
    """Pull values from numpy arrays in specified geographic location.

    Return points a given distance around a specified lat/lon location,
    from numpy arrays.

    Parameters
    ----------
    checklat : float
        latitude of interest
    checklon : float
        longitude of interest
    diff : float
        check +- diff of latitude and longitude
    lat_array : ndarray
        numpy ndarray of latitude locations - same shape as lon_array and data_array
    lon_array : ndarray
        numpy ndarray of longitude locations - same shape as lat_array and data_array
    data_array : ndarray
        numpy ndarray data values - same shape as lat_array and lon_array

    Returns
    -------
    float, float, int
        * min value in range
        * max value in range
        * and number of points in range
    """
    return geoips.utils.sectors.general.get_lat_lon_points_numpy(
        checklat=checklat,
        checklon=checklon,
        diff=diff,
        lat_array=lat_array,
        lon_array=lon_array,
        data_array=data_array,
    )


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.xarray_sectoring instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def sector_xarray_temporal(
    full_xarray, mindt, maxdt, varnames, verbose=False, drop=False
):
    """Sector an xarray object temporally.  If full_xarray is None, return None.

    Parameters
    ----------
    full_xarray : xarray.Dataset
        xarray object to sector temporally
    mindt : datetime.datetime
        minimum datetime of desired data
    maxdt : datetime.datetime
        maximum datetime of desired data
    varnames : list of str
        list of variable names that should be sectored based on 'time',
        mindt, maxdt

    Returns
    -------
    xarray Dataset, or None
        * if full_xarray is None, return None
        * return full original xarray object if 'time' is not included in
          varnames list
        * else, return sectored xarray object with only the desired times,
          specified by mindt and maxdt
    """
    return geoips.utils.sectors.xarray_sectoring.sector_xarray_temporal(
        full_xarray=full_xarray,
        mindt=mindt,
        maxdt=maxdt,
        varnames=varnames,
        verbose=verbose,
        drop=drop,
    )


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.xarray_sectoring.sector_xarray_spatial instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def sector_xarray_spatial(
    full_xarray,
    area_def,
    varnames,
    lon_pad=3,
    lat_pad=0,
    verbose=False,
    drop=False,
):
    """Sector an xarray object spatially.  If full_xarray is None, return None.

    Parameters
    ----------
    full_xarray : xarray.Dataset
        xarray object to sector spatially
    area_def: pyresample.AreaDefinition
        The requested region to sector spatially from the full_xarray.
        If None, no spatial sectoring required.
    varnames : list of str
        list of variable names that should be sectored based on 'time'
    drop : bool
        Specify whether to remove points with no coverage (rather than masking)

    Returns
    -------
    xarray.Dataset
        * if full_xarray is None, return None,
        * else return resulting xarray Dataset.
    """
    return geoips.utils.sectors.xarray_sectoring.sector_xarray_spatial(
        full_xarray=full_xarray,
        area_def=area_def,
        varnames=varnames,
        lon_pad=lon_pad,
        lat_pad=lat_pad,
        verbose=verbose,
        drop=drop,
    )


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_minmax_latlon_from_area_def(area_def, lon_pad, lat_pad):
    """Retrieve the Min/Max Lat/Lon from the provided area_def.

    Given a PyResample AreaDefinition Object, retrieve the minimum and maximum
    latitude and longitude values that should be used to sector the xarray efficiently.

    If the provided area def encapsulates either of the poles, set the min/max latitude
    value to -90/90 degrees accordingly, and match the other latitude value to what was
    provided in the area_def bounds.

    For longitudes, if the sector doesn't contain a pole, wrap them to ensure they exist
    in the 0-360 range, otherwise set to -180, 180.

    Parameters
    ----------
    area_def: PyResample AreaDefinition()
        - The area_definition that defines the bounds of the data we will be sectoring.
    lon_pad: float
        - The amount (in degrees) of padding to be added to the longitude bounds.
    lat_pad: float
        - The amount (in degrees) of padding to be added to the latitude bounds.

    Returns
    -------
    min_lon, min_lat, max_lon, max_lat: float
        - These degree (float) values will be returned in the order listed above.
    """
    return geoips.utils.sectors.general.get_minmax_latlon_from_area_def(
        area_def=area_def, lon_pad=lon_pad, lat_pad=lat_pad
    )


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.general.point_in_area_def instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def point_in_area_def(area_def, lon, lat):
    """Determine whether or not the provided point (in degrees) is within area_def.

    Parameters
    ----------
    area_def: PyResample AreaDefinition()
        - The area_definition that defines the bounds of the data we will be sectoring.
    lon: float
        - The longitude value in degrees.
    lat: float
        - The latitude value in degrees.

    Returns
    -------
    bool:
        - Whether or not the point is contained in the area definition.
    """
    return geoips.utils.sectors.general.point_in_area_def(
        area_def=area_def, lon=lon, lat=lat
    )


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.xarray_sectoring.sector_xarray_dataset instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def sector_xarray_dataset(
    full_xarray,
    area_def,
    varnames,
    lon_pad=3,
    lat_pad=0,
    verbose=False,
    hours_before_sector_time=18,
    hours_after_sector_time=6,
    drop=False,
    window_start_time=None,
    window_end_time=None,
):
    """Use the xarray to appropriately sector out data by lat/lon and time.

    Parameters
    ----------
    full_xarray: xarray.Dataset
        The full input xarray Dataset
    area_def: pyresample.AreaDefinition
        The requested region to sector spatially from the full_xarray.
        If None, no spatial sectoring required.
    varnames: list of str
        List of variable names within full_xarray to include in the final
        xarray Dataset
    lon_pad: float, default=3
        Amount of padding to include around the longitude dimension
    lat_pad: float, default=0
        Amount of padding to include around the latitude dimension
    verbose: bool, default=False
        If True, include log output, otherwise return silently.
    hours_before_sector_time: float, default=18
        For dynamic sectors, number of hours before sector start time
        to include when sectoring temporally.
    hours_after_sector_time: float, default=6
        For dynamic sectors, number of hours after sector end time
        to include when sectoring temporally.
    drop: bool, default=False
        If True, drop data outside range, temporally and spatially.
        If False, mask outside range.
    window_start_time: datetime.datetime, default=None
        If specified, sector temporally between window_start_time and window_end_time.
        hours_before_sector_time and hours_after_sector_time are ignored if
        window start/end time are set!
    window_end_time: datetime.datetime, default=None
        If specified, sector temporally between window_start_time and window_end_time.
        hours_before_sector_time and hours_after_sector_time are ignored if
        window start/end time are set!

    Returns
    -------
    xarray.Dataset
        sectored dataset containing requested "varnames" sectored spatially and
        temporally as requested.
    """
    return geoips.utils.sectors.xarray_sectoring.sector_xarray_dataset(
        full_xarray=full_xarray,
        area_def=area_def,
        varnames=varnames,
        lon_pad=lon_pad,
        lat_pad=lat_pad,
        verbose=verbose,
        hours_before_sector_time=hours_before_sector_time,
        hours_after_sector_time=hours_after_sector_time,
        drop=drop,
        window_start_time=window_start_time,
        window_end_time=window_end_time,
    )


@deprecated(
    """
    Component: xarray utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.backgrounds.get_vis_ir_bg instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_vis_ir_bg(sect_xarray):
    """Find matching vis/ir background for data in sect_xarray."""
    return geoips.utils.sectors.backgrounds.get_vis_ir_bg(sect_xarray)


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.xarray_sectoring.sector_xarrays instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def sector_xarrays(
    xobjs,
    area_def,
    varlist,
    verbose=False,
    hours_before_sector_time=18,
    hours_after_sector_time=6,
    check_center=True,
    drop=False,
    lon_pad=3,
    lat_pad=0,
    window_start_time=None,
    window_end_time=None,
):
    """Return dict of sectored xarray objects.

    Parameters
    ----------
    xobjs: dict of xarray.Dataset
        The full input xarray Datasets, with dataset names as keys to the dictionary.
    area_def: pyresample.AreaDefinition
        The requested region to sector spatially from the full_xarray.
        If None, no spatial sectoring required.
    varlist: list of str
        List of variable names within xarray Datasets to include in the final
        sectored xarray Datasets
    verbose: bool, default=False
        If True, include log output, otherwise return silently.
    hours_before_sector_time: float, default=18
        For dynamic sectors, number of hours before sector start time
        to include when sectoring temporally.
    hours_after_sector_time: float, default=6
        For dynamic sectors, number of hours after sector end time
        to include when sectoring temporally.
    check_center: bool, default=True
        If True and sector_type is "tc", check that there is coverage in the
        center of the image prior to sectoring. Skip dataset altogether if no
        center coverage.
    drop: bool, default=False
        If True, drop data outside range, temporally and spatially.
        If False, mask outside range.
    lon_pad: float, default=3
        Amount of padding to include around the longitude dimension
    lat_pad: float, default=0
        Amount of padding to include around the latitude dimension
    window_start_time: datetime.datetime, default=None
        If specified, sector temporally between window_start_time and window_end_time.
        hours_before_sector_time and hours_after_sector_time are ignored if
        window start/end time are set!
    window_end_time: datetime.datetime, default=None
        If specified, sector temporally between window_start_time and window_end_time.
        hours_before_sector_time and hours_after_sector_time are ignored if
        window start/end time are set!

    Returns
    -------
    dict of xarray.Dataset
        Dictionary of sectored datasets containing requested "varnames",
        sectored spatially and temporally as requested.
    """
    return geoips.utils.sectors.xarray_sectoring.sector_xarrays(
        xobjs=xobjs,
        area_def=area_def,
        varlist=varlist,
        verbose=verbose,
        hours_before_sector_time=hours_before_sector_time,
        hours_after_sector_time=hours_after_sector_time,
        check_center=check_center,
        drop=drop,
        lon_pad=lon_pad,
        lat_pad=lat_pad,
        window_start_time=window_start_time,
        window_end_time=window_end_time,
    )


@deprecated(
    """
    Component: xarray sector utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.xarray_sectoring.get_sectored_xarrays instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_sectored_xarrays(
    xobjs, area_def, varlist, get_bg_xarrays=False, check_center=True, drop=False
):
    """Get all xarray objects sectored to area_def.

    Return primary dataset, as well as VIS/IR overlay datasets.
    """
    return geoips.utils.sectors.xarray_sectoring.get_sectored_xarrays(
        xobjs=xobjs,
        area_def=area_def,
        varlist=varlist,
        get_bg_xarrays=get_bg_xarrays,
        check_center=check_center,
        drop=drop,
    )


@deprecated(
    """
    Component: Config-Based
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use OBP Join operators instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def combine_preproc_xarrays_with_alg_xarray(
    dict_of_xarrays,
    alg_xarray,
    rgb_var=None,
    covg_plugin=None,
    covg_varname=None,
    area_def=None,
    covg_args=None,
):
    """Combine preprocessed xarrays with an xarray output from an algorithm.

    The dimensions of the preprocessed xarrays must match the algorithm xarray.

    Parameters
    ----------
    dict_of_xarrays : dict
        Dictionary of xarray objects (e.g. output from geoips_netcdf reader).
    alg_xarray : xarray dataset
        xarray dataset returned from algorithm.
    rgb_var : bool
        Specify the product name produced by an algorithm that outputs RGB values.
        If so, there will not be any NaNs to replace and a composite will not be made.
        This function will first set all 0s to NaN during the merge process,
        then replace any remaining NaNs back to 0.

    Returns
    -------
    xarray.Dataset
        Combined xarray dataset of input xarrays datasets
    """
    # Merge xarray objects from newest to oldest
    # Otherwise older swaths will be overlaid on newer
    keys = sorted(dict_of_xarrays)[::-1]
    # Set merged xarray object to alg_xarray, NaNs in this xarray dataset will
    # be replaced with increasingly older pre-processed swaths
    merged = alg_xarray
    if rgb_var:
        from numpy import nan

        merged[rgb_var] = merged[rgb_var].where(merged[rgb_var] != 0, nan)
    for i, key in enumerate(keys):
        if key == "METADATA":
            continue
        preproc = dict_of_xarrays[key]
        if rgb_var:
            preproc[rgb_var] = preproc[rgb_var].where(preproc[rgb_var] != 0, nan)
        # # Replace NaNs in new dataset with composited xarray
        # merged = new_dset.combine_first(merged)
        merged = merged.combine_first(preproc)
        LOG.info("Processed %s", key)
        if covg_plugin is not None:
            curr_covg = 0
            if covg_varname in preproc.keys():
                curr_covg = covg_plugin(preproc, covg_varname, area_def, **covg_args)
            LOG.info(
                "  Current %-7.3f %s %s %s %s %s Vars: %s",
                curr_covg,
                preproc.start_datetime,
                preproc.end_datetime,
                preproc.source_name,
                preproc.platform_name,
                preproc.data_provider,
                list(preproc.data_vars.keys()),
            )
            comp_covg = covg_plugin(merged, covg_varname, area_def, **covg_args)
            LOG.info(
                "Merged %-7.3f    %s %s %s %s %s Vars: %s",
                comp_covg,
                merged.start_datetime,
                merged.end_datetime,
                merged.source_name,
                merged.platform_name,
                merged.data_provider,
                list(merged.data_vars.keys()),
            )
    if rgb_var:
        merged[rgb_var] = merged[rgb_var].fillna(0)
    return merged
