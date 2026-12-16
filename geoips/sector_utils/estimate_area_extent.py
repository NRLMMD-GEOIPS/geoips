# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utility for estimating the area extent, used in pyresample area definitions."""

import argparse
import logging
from string import Template
from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.sectors.estimate_area_extent

LOG = logging.getLogger(__name__)

EARTH_RADIUS_METERS = deprecation.deprecate_instance(
    geoips.utils.sectors.estimate_area_extent.EARTH_RADIUS_METERS,
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def generateMinMaxLatLong(lat_0, lon_0, height, width, resolution):
    """Generate minimum and maximum latitude longitude pairs.

    Min/max lat/lon based off the resolution and height/width provided.

    Parameters
    ----------
    lat_0, lon_0 : float
        Pair of latitude and longitude coordinates in degrees

    height, width, resolution : int
        Represents pixel dimensions and resolution of image in meters

    Returns
    -------
    list of floats
        min_lat, max_lat, min_lon, max_lon
    """
    return geoips.utils.sectors.estimate_area_extent.generateMinMaxLatLong(
        lat_0, lon_0, height, width, resolution
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate the distance between two latitude and longitude points.

    Uses the haversine formula.

    Parameters
    ----------
    lat1, lon1, lat2, lon2 : float
        Pair of latitude and longitude coordinates in degrees

    Returns
    -------
    float
        Distance in meters between two coordinates
    """
    return geoips.utils.sectors.estimate_area_extent.haversine_distance(
        lat1, lon1, lat2, lon2
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def convert_west2east(longitude):
    """Convert Longitude from degrees West to degrees East, if applicable.

    Parameters
    ----------
    longitude : float
        Longitude (degrees West or East)

    Returns
    -------
    float
        Longitude in degrees East
    """
    return geoips.utils.sectors.estimate_area_extent.convert_west2east(longitude)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def center_longitude(min_longitude, max_longitude):
    """Determine the center longitude based off longitude in either degW or degE.

    Parameters
    ----------
    min_longitude, max_longitude : float
        Min and Max Longitude (degrees West or East)

    Returns
    -------
    float
        Center longitude in degrees West or East
    """
    return geoips.utils.sectors.estimate_area_extent.center_longitude(
        min_longitude, max_longitude
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def estimate_area_extent(min_lat, min_lon, max_lat, max_lon, resolution):
    """Estimate the area extent for use in the YAML area definition.

    Parameters
    ----------
    min_lat, min_lon, max_lat, max_lon : float
        Min/Max lat/lon values in degrees
    resolution : float
        Resolution in meters

    Returns
    -------
    dict
        Dictionary holding:

        * lower_left_xy - list of projection x/y coordinates of
          lower left corner of lower left pixel
        * upper_right_xy - list of projection x/y coordinates of
          upper right corner of upper right pixel
        * height - number of grid rows
        * width - number of grid columns
        * lat_0 - Center latitude in degrees
        * lon_0 - Center longitude in degrees
    """
    return geoips.utils.sectors.estimate_area_extent.estimate_area_extent(
        min_lat, min_lon, max_lat, max_lon, resolution
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def esitmate_area_from_center(lat_0, lon_0, height, width, resolution):
    """Estimate the area extent for use in the YAML area definition.

    Parameters
    ----------
    lat_0, lon_0 : float
        Center lat/lon values in degrees
    height, width : int
        Pixel dimensions
    resolution : int
        Resolution in meters

    Returns
    -------
    dict
        Dictionary holding:

        * lower_left_xy - list of projection x/y coordinates of
          lower left corner of lower left pixel
        * upper_right_xy - list of projection x/y coordinates of
          upper right corner of upper right pixel
        * height - number of grid rows
        * width - number of grid columns
        * lat_0 - Center latitude in degrees
        * lon_0 - Center longitude in degrees
    """
    geoips.utils.sectors.estimate_area_extent.estimate_area_from_center(
        lat_0, lon_0, height, width, resolution
    )


AREA_DEF_TEMPLATE = deprecation.deprecate_instance(
    geoips.utils.sectors.estimate_area_extent.AREA_DEF_TEMPLATE,
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)

deprecation.deprecate_module(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.estimate_area_extent instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    subparser = parser.add_subparsers(help="sub-parser help")
    parser_c = subparser.add_parser("c", help="center help")
    parser_e = subparser.add_parser("e", help="extent help")
    parser_e.add_argument("--max_lat", type=float, required=True)
    parser_e.add_argument("--max_lon", type=float, required=True)
    parser_e.add_argument("--min_lat", type=float, required=True)
    parser_e.add_argument("--min_lon", type=float, required=True)
    parser_e.add_argument("--resolution", "-r", type=int, required=True)
    parser_c.add_argument("--lat_0", type=float, required=True)
    parser_c.add_argument("--lon_0", type=float, required=True)
    parser_c.add_argument("--height", type=int, required=True)
    parser_c.add_argument("--width", "-w", type=int, required=True)
    parser_c.add_argument("--resolution", "-r", type=int, required=True)

    ARGS = parser.parse_args()
    try:
        estimated_extent = estimate_area_extent(
            ARGS.min_lat, ARGS.min_lon, ARGS.max_lat, ARGS.max_lon, ARGS.resolution
        )
    except argparse.ArgumentError:
        estimated_extent = esitmate_area_from_center(
            ARGS.lat_0, ARGS.lon_0, ARGS.height, ARGS.width, ARGS.resolution
        )
    lat_0 = estimated_extent["lat_0"]
    lon_0 = estimated_extent["lon_0"]
    height, width = estimated_extent["height"], estimated_extent["width"]
    lower_left_xy = estimated_extent["lower_left_xy"]
    upper_right_xy = estimated_extent["upper_right_xy"]

    populated_template = Template(AREA_DEF_TEMPLATE).substitute(
        {
            "EARTH_RADIUS_METERS": EARTH_RADIUS_METERS,
            "lat_0": lat_0,
            "lon_0": lon_0,
            "resolution": ARGS.resolution,
            "height": height,
            "width": width,
            "lower_left_xy": lower_left_xy,
            "upper_right_xy": upper_right_xy,
        }
    )
    LOG.info(populated_template)
