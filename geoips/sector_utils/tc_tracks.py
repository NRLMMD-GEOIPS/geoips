# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Modules to access TC tracks, based on locations found in the deck files."""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.sectors.tc_tracks


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def create_tc_sector_info_dict(
    clat,
    clon,
    synoptic_time,
    storm_year,
    storm_basin,
    storm_num,
    aid_type=None,
    storm_name=None,
    final_storm_name=None,
    deck_line=None,
    source_sector_file=None,
    pressure=None,
    vmax=None,
):
    """Create storm info dictionary from items.

    Parameters
    ----------
    clat : float
        center latitude of storm
    clon : float
        center longitude of storm
    synoptic_time : datetime.datetime
        time of storm location
    storm_year : int
        4 digit year of storm
    storm_basin : str
        2 digit basin identifier
    storm_num : int
        2 digit storm number
    aid_type : str, default=None
        type of TC aid (BEST, MBAM, etc)
    storm_name : str, default=None
        Common name of storm
    final_storm_name : str, default=None
        Final name found throughout entire track file (ie, if reprocessing,
        will ensure early storm locations are identified with final storm name)
    deck_line : str, default=None
        source deck line for storm information
    pressure : float, default=None
        minimum pressure
    vmax : float, default=None
        maximum wind speed

    Returns
    -------
    fields : dict
        Dictionary of sector information, as passed into function.
    """
    return geoips.utils.sectors.tc_tracks.create_tc_sector_info_dict(
        clat=clat,
        clon=clon,
        synoptic_time=synoptic_time,
        storm_year=storm_year,
        storm_basin=storm_basin,
        storm_num=storm_num,
        aid_type=aid_type,
        storm_name=storm_name,
        final_storm_name=final_storm_name,
        deck_line=deck_line,
        source_sector_file=source_sector_file,
        pressure=pressure,
        vmax=vmax,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_tc_area_id(fields, tcyear):
    """Get TC area_id from fields, to be used as pyresample AreaDefinition area_id.

    Will be of form:

    * NUMBERED bbNNYYYY-YYYYMMDDHH (ie, io012016-2016082206)
    * INVEST   bbNNYYYYYYYYMMDDHH-YYYYMMDDHH
      (ie, io9120162016082006-2016082206)

    Numbered storms do NOT include the storm start datetime, while invests do. Both
    include the current storm position time.

    Note we use `-` as a delimiter since by convention we reserve `.` and `_`
    throughout GeoIPS for filename delimiters.
    """
    return geoips.utils.sectors.tc_tracks.get_tc_area_id(fields=fields, tcyear=tcyear)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_tc_long_description(area_id, fields):
    """Return long_description of TC sector.

    This is commonly used as the long name/description on the
    pyresample AreaDefinition.
    """
    return geoips.utils.sectors.tc_tracks.get_tc_long_description(
        area_id=area_id, fields=fields
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_volc_area_def(fields, storm_name, sector_spec_template):
    """Set volcano area definitions from fields."""
    return geoips.utils.sectors.tc_tracks.set_volc_area_def(
        fields=fields, storm_name=storm_name, sector_spec_template=sector_spec_template
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_tc_area_def(
    fields,
    tcyear=None,
    finalstormname=None,
    source_sector_file=None,
    clat=None,
    clon=None,
    tc_spec_template="tc_web",
    aid_type=None,
):
    """Set the TC area definition, using specified arguments.

    Parameters
    ----------
    fields : dict
        Dictionary of TC sector_info fields (clat, clon, storm name, etc)
        Valid fields can be found in geoips.utils.sectors.general.SECTOR_INFO_ATTRS
    tcyear : int, default=None
        Passed tcyear - since current year may not match tcyear for SHEM storms
    finalstormname : str, default=None
        finalstormname allows reprocessed storms to go in final storm directory
    source_sector_file : str, default=None
        attach source_sector_file to area_definition if known
    clat : float, default=None
        specify clat/clon separately from that found in 'fields'
    clon : float, default=None
        specify clat/clon separately from that found in 'fields'
    tc_spec_template: str, default="tc_web"
        Path to template YAML file to use when setting up area definition.
    aid_type : str, default=None
        type of TC aid (BEST, MBAM, etc)

    Returns
    -------
    pyresample.AreaDefinition
        pyresample AreaDefinition object with specified parameters.
    """
    return geoips.utils.sectors.tc_tracks.set_tc_area_def(
        fields=fields,
        tcyear=tcyear,
        finalstormname=finalstormname,
        source_sector_file=source_sector_file,
        clat=clat,
        clon=clon,
        tc_spec_template=tc_spec_template,
        aid_type=aid_type,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def trackfile_to_area_defs(
    trackfile_name, trackfile_parser="bdeck_parser", tc_spec_template=None
):
    """Get TC area definitions for the specified text trackfile.

    Limit to optionally specified trackfile_sectorlist

    Parameters
    ----------
    trackfile : str
        Full path to trackfile, convert each line into a separate area_def
    trackfile_parser : str
        Parser to use from plugins.classes.sector_metadata_generators on trackfiles

    Returns
    -------
    list
        List of pyresample AreaDefinition objects
    """
    return geoips.utils.sectors.tc_tracks.trackfile_to_area_defs(
        trackfile_name=trackfile_name,
        trackfile_parser=trackfile_parser,
        tc_spec_template=tc_spec_template,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def interpolate_storm_location(interp_dt, longitudes, latitudes, synoptic_times):
    """Interpolate the storm location at a specific time.

    Based on a list of known locations and times
    """
    return geoips.utils.sectors.tc_tracks.interpolate_storm_location(
        interp_dt=interp_dt,
        longitudes=longitudes,
        latitudes=latitudes,
        synoptic_times=synoptic_times,
    )


deprecation.deprecate_module(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.tc_tracks instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
