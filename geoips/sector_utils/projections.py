# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Projection information for setting up pyresample area definitions."""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.sectors.projections

projections_avail = deprecation.deprecate_instance(
    geoips.utils.sectors.projections.projectsion_avail,
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.projections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_projection(name):
    """Get a dictionary of projection names containing the specified keys.

    Dictionary keys:
        * name:       the basemap projection short name
        * p4name:     the Proj4 projection name
        * longname:   a long name describing the projection
        * type:       an integer indicating how the projection must be set up

    The type field tells the program which arguments will be useful to a given
    projection

    * Can use corner lats and lons or center lats and lons with width and height
    * Ignores corner lats and lons and width/height arguments.  Uses center lat/lon
    * Can use corner lats and lons or corner coordinates in the local projection
      space, but ignores all other location parameters.
    """
    return geoips.utils.sectors.projections.get_projection(name=name)


deprecation.deprecate_module(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.projections instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
