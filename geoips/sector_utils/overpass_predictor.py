# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Overpass predictor, based on Two Line Element files."""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.time
import geoips.utils.sectors.overpass_predictor


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def check_tle_name_to_passed_names(tle_name, satellite_names_list):
    """Check if the satellite name in the TLE files is in the satellite names list.

    Satellite names in the TLE files may be longer than the names passed to the
    overpass predictor For example, a user might request 'GCOM-W1', and the name
    in the TLE file is 'GCOM-W1 (SHIZUKU)'.

    Parameters
    ----------
    tle_name : str
        satellite name read from the TLE file
    satellite_names_list : list of str
        list of user specified satellites to read from TLE file

    Returns
    -------
    bool
        True if tle_name is in the passed satellite names list
    """
    return geoips.utils.sectors.overpass_predictor.check_tle_name_to_passed_names(
        tle_name=tle_name, satellite_names_list=satellite_names_list
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def read_satellite_tle(tlefile, satellite_list):
    """Open and extract satellite infromation from TLE file.

    Parameters
    ----------
    tlefile : str
        file path of TLE
    satellite_list : list of str
        list of satellites to read from TLE

    Returns
    -------
    dict
        satellite TLE data
    """
    return geoips.utils.sectors.overpass_predictor.read_satellite_tle(
        tlefile=tlefile, satellite_list=satellite_list
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.time instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def floor_minute(datetime_obj):
    """Remove seconds and microseconds from datetime object.

    Parameters
    ----------
    datetime_obj : datetime.datetime
        datetime

    Returns
    -------
    datetime.datetime
        datetime with no seconds/microseconds
    """
    return geoips.utils.time.floor_minute(datetime_obj=datetime_obj)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def calculate_overpass(tle, observer_lat, observer_lon, date, satellite_name):
    """Calculate next overpass for a satellite at an observer location and time.

    Parameters
    ----------
    tle : ephem.EarthSatellite
        tle for satellite
    observer_lat : float
        observer latitude
    observer_lon : float
        observer longitude
    date : datetime.datetime
        start time for next overpass
    satellite_name : str
        name of satellite

    Returns
    -------
    dict
        next overpass information
    """
    return geoips.utils.sectors.overpass_predictor.calculate_overpass(
        tle=tle,
        observer_lat=observer_lat,
        observer_lon=observer_lon,
        date=date,
        satellite_name=satellite_name,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def create_sector_observers(ll_lon, ll_lat, ur_lon, ur_lat, spacing=50):
    """Create multiple prediction points for large sectors.

    Parameters
    ----------
    ll_lon : float
        Lower left longitude of sector.
    ll_lat : float
        Lower left latitude of sector.
    ur_lon : float
        Upper right longtitude of sector.
    ur_lat : float
        Upper right latitude of sector.
    spacing : int, optional
        Spacing between latitude/longitude observer points (degrees), by default 50

    Returns
    -------
    list
        List of observer points for sector.
    """
    return geoips.utils.sectors.overpass_predictor.create_sector_observers(
        ll_lon=ll_lon, ll_lat=ll_lat, ur_lon=ur_lon, ur_lat=ur_lat, spacing=spacing
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def predict_satellite_overpass(
    tlefile,
    satellite_name,
    satellite_tle,
    area_def,
    start_datetime,
    observer_spacing=50,
):
    """Estimate next satellite overpass information with ephem.

    Parameters
    ----------
    tlefile : str
        file path of TLE
    satellite_name : str
        name of satellite
    satellite_tle : dict
        dictionary holding satellite tle line1 and line2 data
    area_def : pyresample AreaDefinition
        area definition
    start_datetime :datetime.datetime
        start time to find the next available overpass
    observer_spacing : float
        Spacing (degrees) between observer points in sector. If domain exceeds the
        specified spacing, multiple observer are automatically added across the sector.

    Returns
    -------
    dict
        dictionary holding next overpass information
    """
    return geoips.utils.sectors.overpass_predictor.predict_satellite_overpass(
        tlefile=tlefile,
        satellite_name=satellite_name,
        satellite_tle=satellite_tle,
        area_def=area_def,
        start_datetime=start_datetime,
        observer_spacing=observer_spacing,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def predict_overpass_area_def(
    tlefile, area_definition, satellite_list, start_datetime, observer_spacing=50
):
    """Predict satellite overpass for an area_definition.

    Parameters
    ----------
    tlefile : str
        file path of TLE
    area_definition : pyresample AreaDefinition
        pyresample area definition
    satellite_list : list
        list of satellites to predict the overpass times
    start_datetime : datetime.datetime
        start time to find the next available overpass
    observer_spacing : float
        Spacing (degrees) between observer points in sector. If domain exceeds the
        specified spacing, multiple observer are automatically added across the sector.

    Returns
    -------
    dict
        dictionary holding next satellite overpass estimates
        (sorted by satellite -> overpass info)
    """
    return geoips.utils.sectors.overpass_predictor.predict_overpass_area_def(
        tlefile=tlefile,
        area_definition=area_definition,
        satellite_list=satellite_list,
        start_datetime=start_datetime,
        observer_spacing=observer_spacing,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def predict_overpass_yaml(
    tlefile,
    sectorfile,
    sector_list,
    satellite_list,
    start_datetime,
    observer_spacing=50,
):
    """Predict satellite overpass for sectors from a given yaml sector file.

    Parameters
    ----------
    tlefile : str
        file path of TLE
    sectorfile  : str
        file path of sectorfile
    sector_list : list
        list of sectors held within the sectorfile
    satellite_list : list
        list of satellites to predict the overpass times
    start_datetime : datetime.datetime
        start time to find the next available overpass
    observer_spacing : float
        Spacing (degrees) between observer points in sector. If domain exceeds the
        specified spacing, multiple observer are automatically added across the sector.

    Returns
    -------
    dict
        dictionary holding next satellite overpass estimates for sectors
        (sorted by sector -> satellite -> overpass info)
    """
    return geoips.utils.sectors.overpass_predictor.predict_overpass_yaml(
        tlefile=tlefile,
        sectorfile=sectorfile,
        sector_list=sector_list,
        satellite_list=satellite_list,
        start_datetime=start_datetime,
        observer_spacing=observer_spacing,
    )


deprecation.deprecate_module(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.overpass_predictor instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
