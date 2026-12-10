# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Overpass predictor, based on Two Line Element files."""

# Standard libraries
from datetime import timedelta
import math
from numpy import linspace

# Installed libraries
import ephem
from pyresample import spherical_geometry

from logging import getLogger

LOG = getLogger()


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
    # For every TLE and satellite name, split the string by " (", and remove
    # the right parenthesis (if present). This allows us to check two satellite names
    # if provided in the TLE file. For example, take OCEANSAT-3, which has the following
    # name in the file downloaded from celestrak: "EOS-6 (OCEANSAT-3)". Splitting the
    # names allows us to check if "EOS-6" OR "OCEANSAT-3" are in the
    #  satellite_names_list.
    split_tle_name = tle_name.lower().replace(")", "").split(" (")
    for sat in satellite_names_list:
        split_sat_name = sat.lower().replace(")", "").split(" (")
        if any([x in split_tle_name for x in split_sat_name]):
            satellite_in_list = True
            break
    else:
        satellite_in_list = False
    return satellite_in_list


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
    with open(tlefile, "r") as tfile:
        tle_content = tfile.readlines()
    satellite_tles = {}
    for i, line in enumerate(tle_content):
        if line[0] in ["1", "2"]:
            continue
        satellite = line.strip()
        if check_tle_name_to_passed_names(satellite, satellite_list):
            line1 = tle_content[i + 1].strip()
            line2 = tle_content[i + 2].strip()
            clean_name = satellite.split(" (")[0]
            satellite_tles[clean_name] = {"line1": line1, "line2": line2}
    return satellite_tles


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
    second = datetime_obj.second
    micro = datetime_obj.microsecond
    return datetime_obj - timedelta(seconds=second, microseconds=micro)


def calculate_overpass(
    tle,
    observer_lat,
    observer_lon,
    start_datetime,
    satellite_name,
    actual_datetime=None,
    number_points_in_satellite_path=10,
):
    """Calculate next overpass for a satellite at an observer location and time.

    Additionally, if a number of points are specified, for polar orbiters, calculate
    the satellite sublon, sublat, elevation at equally spaced times between the
    satellite rise and set times relative to the observer.

    Parameters
    ----------
    tle : ephem.EarthSatellite
        tle for satellite
    observer_lat : float
        observer latitude
    observer_lon : float
        observer longitude
    start_datetime: datetime.datetime
        start time to begin checking for next overpass (overpasses will all be found
        on or after this time)
    satellite_name : str
        name of satellite
    actual_datetime : datetime.datetime, default None
        If specified, the actual time of the event.  This can be used to filter out
        overpasses that do not have coverage at a specific time over a sector.
    number_points_in_satellite_path : int, default 10
        If defined, calculate satellite lat/lon/alt at specified number of points
        between rise and set. ONLY used for polar orbiters (since geostationary
        don't move).

    Returns
    -------
    dict
        next overpass information
    """
    # Here we are assuming a location at sea level, though we could pass observer_elev
    # in as well.
    observer = ephem.Observer()
    observer.lon = str(observer_lon)
    observer.lat = str(observer_lat)
    observer.date = start_datetime.strftime("%Y/%m/%d %H:%M:%S")
    observer.elevation = 0.0
    moon = ephem.Moon()
    sun = ephem.Sun()
    moon.compute(observer)
    sun.compute(observer)
    if not sun.rise_time:
        LOG.info(
            "%s:Something went wrong when calculating sun rise time for %s!",
            satellite_name,
            start_datetime,
        )
        return None
    if not sun.set_time:
        LOG.info(
            "%s:Something went wrong when calculating sun set time for %s!",
            satellite_name,
            start_datetime,
        )
        return None
    sunrise = sun.rise_time.datetime()
    sunset = sun.set_time.datetime()
    if sunset <= sunrise:
        sunset += timedelta(days=1)
    opass_info = {
        "check datetime": start_datetime,
        "sunrise": sunrise,
        "sunset": sunset,
        "moon phase": moon.phase,
    }
    try:
        # This is where the magic happens. Ephem is finding the next overpass of the
        # satellite specified by the tle relative to the observer.  This is how we
        # find the appropriate time where the satellite actually has coverage.
        opass = observer.next_pass(tle)
        is_geostationary = False
        max_alt_time = floor_minute(opass[2].datetime())
        opass_info["rise time"] = floor_minute(opass[0].datetime())
        opass_info["set time"] = floor_minute(opass[4].datetime())
        if actual_datetime and (
            actual_datetime < opass_info["rise time"]
            or actual_datetime > opass_info["set time"]
        ):
            LOG.info("No coverage at time %s skipping", actual_datetime)
            LOG.info(
                "Overpass rise and set: %s to %s",
                opass_info["rise time"],
                opass_info["set time"],
            )
            return None
        else:
            LOG.info("Coverage at time %s!", actual_datetime)
        opass_info["max altitude time"] = max_alt_time
        opass_info["max altitude"] = opass[3]
        opass_info["is daytime"] = (max_alt_time >= sunrise) & (max_alt_time < sunset)
        opass_info["is geostationary"] = False
    except ValueError as resp:
        # This is the error pyephem returns if you attempt to calculate the next
        # overpass for geostationary:
        # ValueError: that satellite appears to be circumpolar and so will never cross
        # the horizon
        if "circumpolar" in str(resp):
            is_geostationary = True
            # Do we know for sure it is above the horizon?
            is_above_horizon = True
        else:
            # LOG.info(resp)
            return None
        geodate = start_datetime
        if actual_datetime:
            geodate = actual_datetime
        opass_info["rise time"] = geodate
        opass_info["max altitude time"] = geodate
        opass_info["set time"] = geodate
        opass_info["is geostationary"] = is_geostationary
        opass_info["above horizon"] = is_above_horizon
        opass_info["is daytime"] = (start_datetime >= sunrise) & (
            start_datetime < sunset
        )
    except AttributeError as resp:
        LOG.info(
            "%s: Something when wrong with calculating the next overpass for %s "
            "(AttributeError)",
            satellite_name,
            start_datetime,
        )
        LOG.debug(resp)
        return None
    except TypeError as resp:
        LOG.info(
            "%s: Something when wrong with calculating the next overpass for %s "
            "(TypeError)",
            satellite_name,
            start_datetime,
        )
        LOG.debug(resp)
        return None
    if is_geostationary:
        # If we are geostationary, just determine the satellite location relative to
        # the observer.
        tle.compute(observer)
    else:
        # If we are polar orbiter, then we must compute the satellite location at a
        # specific time, since we are moving.  Here we are arbitrarily choosing the
        # max altitude time to calculate what we call sublon and sublat.
        tle.compute(opass_info["max altitude time"])
    # Original fields, pertaining to max alt
    opass_info["sublon"] = math.degrees(tle.sublong)
    opass_info["sublat"] = math.degrees(tle.sublat)
    opass_info["max altitude"] = tle.elevation
    ptsatdeg = spherical_geometry.Coordinate(
        lon=opass_info["sublon"], lat=opass_info["sublat"]
    )
    ptsecdeg = spherical_geometry.Coordinate(
        lon=math.degrees(observer.lon), lat=math.degrees(observer.lat)
    )
    earth_radius_km = 6730.0
    cpa_km = ptsatdeg.distance(ptsecdeg) * earth_radius_km
    opass_info["closest pass approach (km)"] = cpa_km

    # Explicit / expanded fields. Do not change or remove any of the above fields
    # for backwards compatibility.
    opass_info["observer lon"] = math.degrees(observer.lon)
    opass_info["observer lat"] = math.degrees(observer.lat)
    opass_info["observer date"] = start_datetime
    opass_info["observer elev"] = observer.elevation
    opass_info["satellite date at max"] = opass_info["max altitude time"]
    opass_info["satellite elev at max"] = tle.elevation
    opass_info["satellite sublon at max"] = math.degrees(tle.sublong)
    opass_info["satellite sublat at max"] = math.degrees(tle.sublat)
    if not is_geostationary:
        tle.compute(opass_info["rise time"])
        # We are just grabbing the satellite lat/lon/alt at 3 times when it is in view
        # of the "observer" (which is effectively the center of the sector for the
        # sector based overpasses, or one of the grid of observers for large sectors).
        # Ephem is based proximity to a single observer, so we always determine
        # sector coverage by selecting points within the sector to determine proximity
        # to the satellite overpass.  Ephem calculates the rise time, time at max
        # alt, and set time.
        opass_info["satellite date at rise"] = opass_info["rise time"]
        opass_info["satellite elev at rise"] = tle.elevation
        opass_info["satellite sublon at rise"] = math.degrees(tle.sublong)
        opass_info["satellite sublat at rise"] = math.degrees(tle.sublat)
        tle.compute(opass_info["set time"])
        opass_info["satellite date at set"] = opass_info["set time"]
        opass_info["satellite elev at set"] = tle.elevation
        opass_info["satellite sublon at set"] = math.degrees(tle.sublong)
        opass_info["satellite sublat at set"] = math.degrees(tle.sublat)
        # For polar orbiters, if we requested a specific number of points along the
        # satellites path, calculate them here and store in the "satellite path"
        # key.
        if number_points_in_satellite_path:
            start = opass_info["satellite date at rise"]
            end = opass_info["satellite date at set"]
            total_time = end - start
            spacing = total_time / number_points_in_satellite_path
            curr_time = start
            opass_info["satellite path"] = []
            for ii in range(number_points_in_satellite_path):
                curr_time += spacing
                tle.compute(curr_time)
                curr_info = {
                    "satellite date": curr_time,
                    "satellite sublat": math.degrees(tle.sublat),
                    "satellite sublon": math.degrees(tle.sublong),
                    "satellite elev": tle.elevation,
                }
                opass_info["satellite path"] += [curr_info]

    return opass_info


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
    if ur_lon < ll_lon:
        # Check if sector crosses dateline.
        # Convert lons to 0 - 360 just to make things easier.
        ur_lon = 360 + ur_lon
    # Find how wide and tall the sector is
    lon_delta = abs((ur_lon - spacing) - (ll_lon - spacing))
    lat_delta = abs((ur_lat - spacing) - (ll_lat - spacing))
    # Determine how many observers we'd expect for this sector.
    n_lat_points = round(round(lat_delta) / spacing)
    n_lon_points = round(round(lon_delta) / spacing)
    # Create list of latitude observer points.
    # Only try to create multiple observers if the expected
    # number of observers is greater than one.
    if n_lat_points > 1:
        check_lats = linspace(ll_lat + spacing / 2, ur_lat - spacing / 2, n_lat_points)
    else:
        check_lats = [(ur_lat + ll_lat) / 2]
    # Create list of longitude observer points.
    # Only try to create multiple observers if the expected
    # number of observers is greater than one.
    if n_lon_points > 1:
        check_lons = linspace(ll_lon + spacing / 2, ur_lon - spacing / 2, n_lon_points)
        # Convert back to -180 - 180
        check_lons[check_lons > 180] -= 360
    else:
        center_lon = (ur_lon + ll_lon) / 2
        if center_lon > 180:
            # Convert lons back to -180 - 180
            center_lon -= 360
        check_lons = [center_lon]
    check_points = []
    for clat in check_lats:
        for clon in check_lons:
            check_points.append([clat, clon])
    return check_points


def predict_satellite_overpass(
    tlefile,
    satellite_name,
    satellite_tle,
    area_def,
    start_datetime,
    actual_datetime=None,
    end_datetime=None,
    observer_spacing=50,
    number_points_in_satellite_path=10,
    strict=True,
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
    start_datetime : datetime.datetime
        start time to find the next available overpass
    actual_datetime : datetime.datetime, default None
        If specified, the time of the event.  This can be used to filter out
        overpasses that do not have coverage at a specific time over a sector.
        Used in conjuction with strict and end_datetime this will find all
        overpasses between a start and end datetime, then get the overpass with
        coverage over actual_datetime. If strict is false, and end_datetime is
        still specified, the closest overpass with be returned.
    end_datetime : datetime.datetime
        end time to find all available overpass. A full list of dicts with multiple
        overpasses for each satellite is returned when both start_datetime and
        end_datetime are defined. If end_datetime is not defined, only a single
        overpass for each satellite is returned.
    observer_spacing : float, default 50
        Spacing (degrees) between observer points in sector. If domain exceeds the
        specified spacing, multiple observer are automatically added across the sector.
    number_points_in_satellite_path : int, default 10
        Number of points to return in the satellite path between rise and set time of
        the overpass.
    strict : bool, default True
        Used with end_datetime and actual_datetime arguments, returns only overpass
        if it occurs within the acutal_datetime.

    Returns
    -------
    dict
        dictionary holding next overpass information
    """
    tle = ephem.readtle(tlefile, satellite_tle["line1"], satellite_tle["line2"])
    ll_lon, ll_lat, ur_lon, ur_lat = area_def.area_extent_ll
    observers = create_sector_observers(
        ll_lon, ll_lat, ur_lon, ur_lat, spacing=observer_spacing
    )
    total_observers = len(observers)
    overpasses = {}
    if hasattr(area_def, "sector_info") and "storm_id" in area_def.sector_info:
        adef_name = area_def.sector_info["storm_id"]
    else:
        adef_name = area_def.area_id
    LOG.info(
        "Running %s overpass predictor for %s. Total observers: %s",
        satellite_name,
        adef_name,
        total_observers,
    )
    for i, observer in enumerate(observers):
        observer_lat, observer_lon = observer
        opass_info = calculate_overpass(
            tle,
            observer_lat,
            observer_lon,
            start_datetime,
            satellite_name,
            actual_datetime=actual_datetime,
            number_points_in_satellite_path=number_points_in_satellite_path,
        )
        if isinstance(opass_info, type(None)):
            # Either something went wrong in the predictor, or found a
            # geostationary satellite that does not overpass the sector, ever!
            continue
        opass_key = "_".join(
            [
                satellite_name,
                adef_name,
                opass_info["max altitude time"].strftime("%Y%m%dT%H%MZ"),
            ]
        )
        if opass_key not in overpasses:
            overpasses[opass_key] = opass_info

    if end_datetime is not None:
        # iterate through overpasses till we reach end datetime
        if len(overpasses) == 0:
            nxt_datetime = start_datetime
            LOG.info("No inital overpass was found, iterating till end datetime.")
        else:
            nxt_datetime = list(overpasses.values())[0]["satellite path"][-1][
                "satellite date"
            ]

        while end_datetime > nxt_datetime:
            LOG.info("Iterating for next overpass at {}".format(nxt_datetime))
            for i, observer in enumerate(observers):
                observer_lat, observer_lon = observer
                opass_info = calculate_overpass(
                    tle,
                    observer_lat,
                    observer_lon,
                    nxt_datetime,
                    satellite_name,
                    number_points_in_satellite_path=number_points_in_satellite_path,
                )
                if isinstance(opass_info, type(None)):
                    # Either something went wrong in the predictor, or found a
                    # geostationary satellite that does not overpass the sector, ever!
                    continue
                opass_key = "_".join(
                    [
                        satellite_name,
                        adef_name,
                        opass_info["max altitude time"].strftime("%Y%m%dT%H%MZ"),
                    ]
                )
                if opass_key not in overpasses.keys():
                    overpasses[opass_key] = opass_info
                else:
                    overpasses[opass_key]["satellite path"].extend(
                        opass_info["satellite path"]
                    )
                if (actual_datetime is not None) and strict:
                    # check if acutal datetime is in the overpass, if so return it
                    if (
                        actual_datetime > opass_info["rise time"]
                        and actual_datetime < opass_info["set time"]
                    ):
                        return {opass_key: opass_info}

            # update the time
            nxt_datetime = list(overpasses.values())[-1]["satellite path"][-1][
                "satellite date"
            ]
        if (actual_datetime is not None) and (not strict):
            # just return the closest overpass
            best_key = min(
                overpasses,
                key=lambda x: abs(overpasses[x]["max altitude time"] - actual_datetime),
            )
            LOG.info(
                "Found closest overpass {} for actual datetime at {}".format(
                    best_key, actual_datetime
                )
            )
            return {best_key: overpasses[best_key]}

        elif (actual_datetime is not None) and strict:
            # probably didn't get the closest time
            LOG.warning("No overpass found in acutal_datetime with with strict as True")
            return {}
    return overpasses


def predict_overpass_area_def(
    tlefile,
    area_definition,
    satellite_list,
    start_datetime,
    actual_datetime=None,
    end_datetime=None,
    observer_spacing=50,
    number_points_in_satellite_path=10,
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
        start time after which to find the next available overpasses
    actual_datetime : datetime.datetime, default None
        If specified, the actual time of the event.  This can be used to filter out
        overpasses that do not have coverage at a specific time over a sector.
    end_datetime : datetime.datetime
        end time to find all available overpass. A full list of dicts with multiple
        overpasses for each satellite is returned when both start_datetime and
        end_datetime are defined. If end_datetime is not defined, only a single
        overpass for each satellite is returned.
    observer_spacing : float
        Spacing (degrees) between observer points in sector. If domain exceeds the
        specified spacing, multiple observer are automatically added across the sector.
    number_points_in_satellite_path: int
        Number of points to return in the satellite path between rise and set time of
        the overpass.

    Returns
    -------
    dict
        dictionary holding next satellite overpass estimates
        (sorted by satellite -> overpass info)
    """
    if not isinstance(satellite_list, list):
        raise TypeError("satellite_list must be type list")
    area_def_overpasses = {}
    satellite_tle_dict = read_satellite_tle(tlefile, satellite_list)
    for satellite, sat_tle in satellite_tle_dict.items():
        next_overpass = predict_satellite_overpass(
            tlefile,
            satellite,
            sat_tle,
            area_definition,
            start_datetime,
            actual_datetime=actual_datetime,
            end_datetime=end_datetime,
            observer_spacing=observer_spacing,
            number_points_in_satellite_path=number_points_in_satellite_path,
        )
        if next_overpass:
            area_def_overpasses[satellite] = next_overpass
    return area_def_overpasses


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
    from geoips.sector_utils.utils import create_areadefinition_from_yaml

    if not isinstance(satellite_list, list):
        raise TypeError("satellite_list must be type list")
    sector_overpasses = {}
    for yaml_sector in sector_list:
        sector_area_def = create_areadefinition_from_yaml(sectorfile, yaml_sector)
        overpasses = predict_overpass_area_def(
            tlefile,
            sector_area_def,
            satellite_list,
            start_datetime,
            observer_spacing=observer_spacing,
        )
        sector_overpasses[yaml_sector] = overpasses
    return sector_overpasses
