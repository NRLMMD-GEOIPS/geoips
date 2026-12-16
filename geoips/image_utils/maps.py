# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""matplotlib geographic map (basemap or cartopy) utilities.

Renamed in v2.0.0 to geoips.utils.images.maps; this file remains, but deprecated, for
backwards compatibility.
"""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.images.maps

GLOBAL_SECTOR_LAT_EXTENT_DEG = deprecation.deprecate_instance(
    geoips.utils.images.maps.GLOBAL_SECTOR_LAT_EXTENT_DEG,
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def ellps2axis(ellps_name):
    """
    Get semi-major and semi-minor axis from ellipsis definition.

    Parameters
    ----------
    ellps_name : str
        Standard name of ellipsis

    Returns
    -------
    avar : float
        semi-major axis
    bvar : float
        semi-minor axis
    """
    return geoips.utils.images.maps.ellps2axis(ellps_name=ellps_name)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def is_crs(mapobj):
    """
    Determine if the map object we are using is a cartopy crs instance.

    Parameters
    ----------
    mapobj : map object
        Basemap or cartopy._PROJ4Projection object

    Returns
    -------
    crs : bool
        True if it is a CRS object, False otherwise.
    """
    return geoips.utils.images.maps.is_crs(mapobj=mapobj)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def parallels(area_def, grid_size):
    """
    Calculate the parallels (latitude) that fall within the input sector.

    Parameters
    ----------
    area_def : AreaDefinition
        pyresample AreaDefinition
    grid_size : float
        grid spacing in degrees

    Returns
    -------
    lat_ticks : list
        latitude locations for gridlines
    """
    return geoips.utils.images.maps.parallels(area_def=area_def, grid_size=grid_size)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def meridians(area_def, grid_size):
    """
    Calculate the meridians (longitude) that are within the input sector.

    Parameters
    ----------
    area_def : AreaDefinition
        pyresample AreaDefinition
    grid_size : float
        grid spacing in degrees

    Returns
    -------
    meridians_to_draw : list
        longitude locations for gridlines
    """
    return geoips.utils.images.maps.meridians(area_def=area_def, grid_size=grid_size)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def check_gridline_annotator(gridline_annotator):
    """
    Check gridlines_info dictionary for that all required fields.

    Parameters
    ----------
    gridline_annotator : YamlPlugin
        A gridline annotator plugin instance.

    Raises
    ------
    ValueError
        If required field is missing
    """
    return geoips.utils.images.maps.check_gridline_annotator(
        gridline_annotator=gridline_annotator
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_gridlines_info_dict(gridlines_info, area_def):
    """
    Set plotting gridlines.

    Set the final values for gridlines plotting params, pulling from
    argument and defaults.

    Parameters
    ----------
    gridlines_info : dict
        Dictionary of parameters for plotting gridlines. The following
        fields are available.  If a field is not included in the
        dictionary, the field is added to the return dictionary and the
        default is used.
    area_def : AreaDefinition
        pyresample AreaDefinition

    Returns
    -------
    use_gridlines_info : dict
        gridlines_info dictionary, with fields as specified above.

    Notes
    -----
    Defaults specified as::

        gridlines_info['grid_lat_spacing']      default auto calculated 5 lat grid lines
        gridlines_info['grid_lon_spacing']      default auto calculated 5 lon grid lines
        gridlines_info['grid_lat_xoffset']      default None (0.01 * image height)
        gridlines_info['grid_lon_xoffset']      default None (0.01 * image width)
        gridlines_info['grid_lat_yoffset']      default None (0.01 * image height)
        gridlines_info['grid_lon_yoffset']      default None (0.01 * image width)
        gridlines_info['grid_lat_fontsize']     default None (plot fontsize)
        gridlines_info['grid_lon_fontsize']     default None (plot fontsize)
        gridlines_info['left_label']            default True
        gridlines_info['right_label']           default False
        gridlines_info['top_label']             default True
        gridlines_info['bottom_label']          default False
        gridlines_info['grid_lat_linewidth']    default 1
        gridlines_info['grid_lon_linewidth']    default 1
        gridlines_info['grid_lat_color']        default 'black'
        gridlines_info['grid_lon_color']        default 'black'
        gridlines_info['grid_lat_dashes']       default [4, 2]
        gridlines_info['grid_lon_dashes']       default [4, 2]
    """
    return geoips.utils.images.maps.set_gridlines_info_dict(
        gridlines_info=gridlines_info, area_def=area_def
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def compute_lat_auto_spacing(area_def):
    """Compute automatic spacing for latitude lines based on area definition."""
    return geoips.utils.images.maps.compute_lat_auto_spacing(area_def=area_def)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def compute_lon_extent(area_def):
    """Return the longitude extent (deg) of an area, handling wrap-around.

    ``wrap_longitudes`` maps both edges into [-180, 180], which can invert or
    collapse the min/max ordering. Add 360 to ``maxlon`` to recover a positive
    extent for dateline-crossing sectors and for global sectors (where a
    full-globe area_def wraps both edges to the same point).
    """
    return geoips.utils.images.maps.compute_lon_extent(area_def=area_def)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def compute_lon_auto_spacing(area_def):
    """Compute automatic spacing for longitude lines based on area definition."""
    return geoips.utils.images.maps.compute_lon_auto_spacing(area_def=area_def)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def check_feature_annotator(feature_annotator):
    """Check that the provided feature_annotator plugin has all required fields.

    Parameters
    ----------
    feature_annotator : YamlPlugin
        A feature annotator plugin.

    Raises
    ------
    ValueError
        if any field is missing

    See Also
    --------
    geoips.utils.images.maps.get_feature_annotator
        For complete list of fields, and appropriate defaults
    """
    return geoips.utils.images.maps.check_feature_annotator(
        feature_annotator=feature_annotator
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def draw_features(mapobj, curr_ax, feature_annotator, zorder=None):
    """Draw cartopy features.

    Draw features on specified cartopy map instance, based
    on specs found in the feature_annotator plugin.

    Parameters
    ----------
    mapobj : map object
        CRS object for plotting map features
    curr_ax : matplotlib.axes._axes.Axes
        matplotlib Axes object for plotting map features
    feature_annotator : dict
        Dictionary of parameters for plotting map features
    zorder : int, optional
        The matplotlib zorder

    See Also
    --------
    geoips.utils.images.maps.check_feature_annotator
          for required dictionary entries and defaults.
    """
    return geoips.utils.images.maps.draw_features(
        mapobj=mapobj,
        curr_ax=curr_ax,
        feature_annotator=feature_annotator,
        zorder=zorder,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def draw_gridlines(mapobj, area_def, curr_ax, gridline_annotator, zorder=None):
    """Draw gridlines on map object.

    Draw gridlines on a cartopy map object, as specified by a
    gridline_annotator plugin instance

    Parameters
    ----------
    mapobj : map object
        CRS object for plotting gridlines
    area_def : AreaDefinition
        pyresample AreaDefinition object
    curr_ax : matplotlib.axes._axes.Axes
        matplotlib Axes object for plotting gridlines
    gridline_annotator : YamlPlugin
        A gridline_annotator plugin instance
    zorder : int, optional
        The matplotlib zorder value

    See Also
    --------
    geoips.utils.images.maps.get_gridlines_info_dict
        For complete list of fields, and appropriate default
    """
    return geoips.utils.images.maps.draw_gridlines(
        mapobj=mapobj,
        area_def=area_def,
        curr_ax=curr_ax,
        gridline_annotator=gridline_annotator,
        zorder=zorder,
    )


deprecation.deprecate_module(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.images.maps instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
