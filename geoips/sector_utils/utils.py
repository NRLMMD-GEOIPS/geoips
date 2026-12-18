# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for working with dynamic sector specifications."""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.sectors.general

SECTOR_INFO_ATTRS = deprecation.deprecate_instance(
    geoips.utils.sectors.general.SECTOR_INFO_ATTRS,
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_text_area_def(xarray_obj, area_def):
    """Set the area definition for text files.

    This uses raw sectored data, not interpolated.

    Parameters
    ----------
    xarray_obj : xarray.Dataset
        xarray dataset
    area_def : pyresample.AreaDefinition
        original area definition

    Returns
    -------
    pyresample.AreaDefinition
        pyresample AreaDefinition pertaining to the region for generating text file
    """
    return geoips.utils.sectors.general.set_text_area_def(
        xarray_obj=xarray_obj, area_def=area_def
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def check_center_coverage(
    xarray_obj,
    area_def,
    varlist,
    covg_varname=None,
    covg_varlist=None,
    width_degrees=8,
    height_degrees=8,
    verbose=False,
    hours_before_sector_time=18,
    hours_after_sector_time=6,
):
    """Check if there is any data covering the center of the sector.

    Do not provide any longitude padding for coverage check sectoring -
    we want to see if there is any data within the exact center box,
    not within +- 3 degrees of the center box.
    """
    return geoips.utils.sectors.general.check_center_coverage(
        xarray_obj=xarray_obj,
        area_def=area_def,
        varlist=varlist,
        covg_varname=covg_varname,
        covg_varlist=covg_varlist,
        width_degrees=width_degrees,
        height_degrees=height_degrees,
        verbose=verbose,
        hours_before_sector_time=hours_before_sector_time,
        hours_after_sector_time=hours_after_sector_time,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def copy_sector_info(src_area_def, dest_area_def):
    """Copy sector info from src_area_def to dest_area_def."""
    return geoips.utils.sectors.general.copy_sector_info(
        src_area_def=src_area_def, dest_area_def=dest_area_def
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_tc_coverage_check_area_def(area_def, width_degrees=8, height_degrees=8):
    """Set the area definition for checking coverage for TC overpasses.

    Take a small box around the center of the storm to evaluate coverage,
    rather than the entire image.

    Parameters
    ----------
    area_def : pyresample.AreaDefinition
        original area definition

    Returns
    -------
    pyresample.AreaDefinition
        pyresample AreaDefinition pertaining to the region for plotting
    """
    return geoips.utils.sectors.general.set_tc_coverage_check_area_def(
        area_def=area_def,
        width_degrees=width_degrees,
        height_degrees=height_degrees,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_max_lat(lats):
    """Get maximum latitude from array of latitudes.

    Parameters
    ----------
    lats : numpy.ndarray
        numpy MaskedArray of latitudes

    Returns
    -------
    float
        Maximum latitude, between -90 and 90
    """
    return geoips.utils.sectors.general.get_max_lat(lats)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_min_lat(lats):
    """Get minimum latitude from array of latitudes.

    Parameters
    ----------
    lats : numpy.ndarray
        numpy MaskedArray of latitudes

    Returns
    -------
    float
        Minimum latitude, between -90 and 90
    """
    return geoips.utils.sectors.general.get_min_lat(lats)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_min_lon(lons):
    """Get minimum longitude from array of longitudes, handling date line.

    Parameters
    ----------
    lons : numpy.ndarray
        numpy MaskedArray of longitudes

    Returns
    -------
    float
        Minimum longitude, between -180 and 180
    """
    return geoips.utils.sectors.general.get_min_lon(lons)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_max_lon(lons):
    """Get maximum longitude from array of longitudes, handling date line.

    Parameters
    ----------
    lons : numpy.ndarray
        numpy MaskedArray of longitudes

    Returns
    -------
    float
        Maximum longitude, between -180 and 180
    """
    return geoips.utils.sectors.general.get_max_lon(lons)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_lat_center(lats):
    """Return the center longitude point from lats array."""
    return geoips.utils.sectors.general.get_lat_center(lats)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_lon_center(lons):
    """Return the center longitude point from lons array."""
    return geoips.utils.sectors.general.get_lon_center(lons)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_trackfile_area_defs(
    trackfiles,
    trackfile_parser,
    trackfile_sectorlist=None,
    tc_spec_template=None,
    aid_type=None,
    start_datetime=None,
    end_datetime=None,
):
    """Get all TC area definitions for the current xarray object, and requested sectors.

    Parameters
    ----------
    trackfiles : list
        List of trackfiles to convert into area_defs
    trackfile_parser : str
        Parser to use from plugins.classes.sector_metadata_generators on trackfiles
    trackfile_sectorlist list of str, default=None
        * list of sector names to process, of format: tc2020io01amphan.
        * If None, or 'all' contained in list, process all matching TC sectors.
    aid_type : str, default=None
        If specified, string to look for in "aid_type" TC deck file field for
        inclusion

    Returns
    -------
    list of pyresample.AreaDefinition
        List of pyresample AreaDefinition objects
    """
    return geoips.utils.sectors.general.get_trackfile_area_defs(
        trackfiles=trackfiles,
        trackfile_parser=trackfile_parser,
        trackfile_sectorlist=trackfile_sectorlist,
        tc_spec_template=tc_spec_template,
        aid_type=aid_type,
        start_datetime=start_datetime,
        end_datetime=end_datetime,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_static_area_defs_for_xarray(xarray_obj, sectorlist):
    """Get all STATIC area definitions for the current xarray object.

    Filter based on requested sectors.

    Parameters
    ----------
    xarray_obj : xarray.Dataset
        xarray Dataset to which we are assigning area_defs
    sectorlist : list of str
        list of sector names

    Returns
    -------
    list of pyresample.AreaDefinition
        List of pyresample AreaDefinition objects
    """
    return geoips.utils.sectors.general.get_static_area_defs_for_xarray(
        xarray_obj=xarray_obj, sectorlist=sectorlist
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_tc_area_defs_for_xarray(
    xarray_obj,
    tcdb_sector_list=None,
    tc_spec_template=None,
    trackfile_parser=None,
    hours_before_sector_time=18,
    hours_after_sector_time=6,
    aid_type=None,
):
    """Get all TC area definitions for the current xarray object, and requested sectors.

    Parameters
    ----------
    xarray_obj : xarray.Dataset
        xarray Dataset to which we are assigning area_defs
    tcdb_sector_list : list of str, default=None
        * list of sector names to process, of format: tc2020io01amphan.
        * If None, or 'all' contained in list, process all matching TC sectors.
    actual_datetime : datetime.datetime, default=None
        Optional datetime to match for dynamic sectors
    var_for_coverage : str
        Default None, optional variable to sector to check exact time
    hours_before_sector_time : float, default=18
        hours to look before sector time
    hours_after_sector_time : float, default=6
        hours to look after sector time
    aid_type : str, default=None
        string to look for in "aid_type" TC deck file field for inclusion

    Returns
    -------
    list of pyresample AreaDefinition
        List of pyresample AreaDefinition objects required for passed xarray
    """
    return geoips.utils.sectors.general.get_tc_area_defs_for_xarray(
        xarray_obj=xarray_obj,
        tcdb_sector_list=tcdb_sector_list,
        tc_spec_template=tc_spec_template,
        trackfile_parser=trackfile_parser,
        hours_before_sector_time=hours_before_sector_time,
        hours_after_sector_time=hours_after_sector_time,
        aid_type=aid_type,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def is_requested_aid_type(area_def, allowed_aid_types=None):
    """Return True if passed area_def is of requested aid_type."""
    return geoips.utils.sectors.general.is_requested_aid_type(
        area_def=area_def, allowed_aid_types=allowed_aid_types
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def storm_locations_match(area_def, other_area_def):
    """Return True if passed pyresample AreaDefinitions are the same location.

    Match if center lat, center lon, storm year, storm basin, and synoptic time
    all match.
    """
    return geoips.utils.sectors.general.storm_locations_match(
        area_def=area_def, other_area_def=other_area_def
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def remove_duplicate_storm_positions_and_unsupported_aid_types(
    area_defs, allowed_aid_types=None
):
    """Remove duplicate storm positions from passed list of area_defs.

    Uses "is_requested_aid_type" and "storm_locations_match" utilities.
    """
    return geoips.utils.sectors.general.remove_duplicate_storm_positions_and_unsupported_aid_types(
        area_defs=area_defs,
        allowed_aid_types=allowed_aid_types,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def filter_area_defs_actual_time(area_defs, actual_datetime):
    """Filter list of area_defs to only include the passed actual_datetime."""
    return geoips.utils.sectors.general.filter_area_defs_actual_time(
        area_defs=area_defs,
        actual_datetime=actual_datetime,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_sectors_from_yamls(sector_list):
    """Get AreaDefinition objects with custom "sector_info" dictionary.

    Based on YAML area definition contained in "sectorfnames" files.

    Parameters
    ----------
    sector_list : list of str
        list of strings of desired sector names to retrieve from YAML files

    Returns
    -------
    list
        List of pyresample AreaDefinition objects, with arbitrary additional YAML
        entries added as attributes to each area def (this is to allow specifying
        "sector_info" metadata dictionary within the YAML file)
    """
    return geoips.utils.sectors.general.get_sectors_from_yamls(sector_list=sector_list)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def create_areadefinition_from_yaml(yamlfile, sector):
    """Take a YAML with misc metadata and create a pyresample areadefinition.

    Misc. metadata will be parsed from the YAML file and manually added to the
    areadefinition

    Parameters
    ----------
    yamlfile : str
        full path to YAML area definition file
    sector : str
        name of sector

    Returns
    -------
    pyresample.AreaDefinition
        pyresample AreaDefinition based on YAML specification.
    """
    return geoips.utils.sectors.general.create_areadefinition_from_yaml(
        yamlfile=yamlfile, sector=sector
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def is_sector_type(area_def, sector_type_str):
    """Determine if the type of area_def sector is as specified in passed sector_type.

    Parameters
    ----------
    area_def : pyresample.AreaDefinition
        pyresample AreaDefinition object specifying region of interest
    sector_type_str : str
        * String specifying the type of sector, must match 'sector_type'
          attribute on AreaDefinition object
        * currently one of 'tc', 'pyrocb', 'volcano', 'atmosriver' 'static'

    Returns
    -------
    bool
        True if area_def.sector_type == 'sector_type', False otherwise
    """
    return geoips.utils.sectors.general.is_sector_type(
        area_def=area_def, sector_type_str=sector_type_str
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def is_dynamic_sector(area_def):
    """Determine if the AreaDefinition object is a dynamic region of interest.

    Parameters
    ----------
    area_def : pyresample.AreaDefinition
        pyresample AreaDefinition object specifying region of interest

    Returns
    -------
    bool
        * True if area_def.sector_start_datetime exists and is not None,
        * False otherwise
    """
    return geoips.utils.sectors.general.is_dynamic_sector(area_def=area_def)


deprecation.deprecate_module(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.general instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
