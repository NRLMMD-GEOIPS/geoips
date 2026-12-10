# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Return datetime of next overpass of satellite over a given area."""

# Standard
import argparse
from datetime import datetime
import yaml

# Installed
import re

# GeoIPS2
from geoips.sector_utils.overpass_predictor import (
    read_satellite_tle,
    predict_satellite_overpass,
)
from geoips.interfaces import sectors
from geoips.commandline.log_setup import setup_logging
import ephem

LOG = setup_logging(logging_level="INFO")


# arguments: tle_filename, datetime, satellite_name, sector_name
def main():
    """Return datetime of next overpass of satellite over a given area."""
    # Initialize the parser
    parser = argparse.ArgumentParser(
        description="Utility to return datetime of next overpass over a requested sector"  # noqa: E501
    )

    parser.add_argument("tle_fn", type=str, help="TLE File")
    parser.add_argument(
        "satellite_name", type=str, help="Satellite Name (as defined in TLE file)"
    )
    parser.add_argument(
        "sector_name",
        type=str,
        help="Sector Name (as defined in registered_plugins.json",
    )
    parser.add_argument(
        "--dt",
        type=str,
        default="now",
        help="Datetime ($yyyy$mm$dd or $yyyy$mm$ddT$HH$MM)",
    )
    parser.add_argument(
        "-e",
        "--end_dt",
        type=str,
        default=None,
        help="End datetime (YYYYMMDD or YYYYMMDDHHMM format)",
    )

    parser.add_argument(
        "-o",
        "--obs_dt",
        type=str,
        default=None,
        help="Observation datetime (YYYYMMDD or YYYYMMDDHHMM format)",
    )

    # Parse command-line data
    args = parser.parse_args()
    tle_fn = args.tle_fn
    dtstr = args.dt
    if dtstr == "now":
        dt = datetime.now()
    else:
        dt = datetime.fromisoformat(args.dt)

    end_dt = None
    if args.end_dt is not None:
        end_dt = datetime.fromisoformat(args.end_dt)

    obs_dt = None
    if args.obs_dt is not None:
        obs_dt = datetime.fromisoformat(args.obs_dt)

    satellite_name = args.satellite_name
    # remove parenthesis from some satellite names like NOAA 20 (JPSS-1)
    satellite_name_clean = re.sub(r" \(.*?\)", "", satellite_name)
    sector_name = args.sector_name

    # Collect data from TLE (maybe not necessary)
    sat_tle = read_satellite_tle(tle_fn, [satellite_name])[satellite_name_clean]
    sat_ephem = ephem.readtle(tle_fn, sat_tle["line1"], sat_tle["line2"])
    sat_ephem.compute(dt)

    # get sector area definition
    sector_plugin = sectors.get_plugin(sector_name)
    sector_def = sector_plugin.area_definition
    # plug it into overpass predictor
    overpass = predict_satellite_overpass(
        tle_fn,
        satellite_name,
        sat_tle,
        sector_def,
        start_datetime=dt,
        actual_datetime=obs_dt,
        end_datetime=end_dt,
    )
    if len(overpass) == 0:
        LOG.warning("No overpasses found for dates.")
        return None
    elif len(overpass.keys()) > 1:
        overpass_time = [overpass[k]["satellite path"] for k in overpass.keys()]
    else:
        overpass_values = list(overpass.values())[0]  # assumes one
        overpass_time = overpass_values["satellite path"]

    print(yaml.dump(overpass_time, default_flow_style=False))

    return


if __name__ == "__main__":
    """Return datetime of next overpass of satellite over a given area."""
    result = main()
