# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""matplotlib utilities."""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.images.matplotlib


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def percent_unmasked_rgba(rgba):
    """
    Convert to percent.

    Return percentage of array that is NOT fully transparent / masked
    (ie, non-zero values in the 4th dimension)

    Parameters
    ----------
    rgba : numpy.ndarray
        4 dimensional array where the 4th dimension is the alpha transparency array:
        1 is fully opaque, 0 is fully transparent

    Returns
    -------
    coverage : float
        Coverage in percentage, between 0 and 100.
    """
    return geoips.utils.images.matplotlib.percent_unmasked_rgba(rgba=rgba)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def rgba_from_arrays(red, grn, blu, alp=None):
    """
    Return rgba from red, green, blue, and alpha arrays.

    Parameters
    ----------
    red : numpy.ndarray
        red gun values
    grn : numpy.ndarray
        green gun values
    blu : numpy.ndarray
        blue gun values
    alp : numpy.ndarray, optional
        alpha values 1 is fully opaque, 0 is fully transparent
        If none, calculate alpha from red, grn, blu guns

    Returns
    -------
    rgba : numpy.ndarray
        4 layer dimensional numpy.ndarray
    """
    return geoips.utils.images.matplotlib.rgba_from_arrays(
        red=red, grn=grn, blu=blu, alp=alp
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def alpha_from_masked_arrays(arrays):
    """
    Convert from arrays to alpha.

    Return an alpha transparency array based on the masks from a list of
    masked arrays. 0=transparent, 1=opaque

    Parameters
    ----------
    arrays : numpy.ndarray
        list of numpy masked arrays, must all be the same shape

    Returns
    -------
    alp : numpy.ndarray
        the alpha transparency layer in matplotlib, values between
        0 and 1, where 0 is fully transparent and 1 is fully opaque
    """
    return geoips.utils.images.matplotlib.alpha_from_masked_arrays(arrays=arrays)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def plot_overlays(
    mapobj,
    curr_ax,
    area_def,
    feature_annotator=None,
    gridline_annotator=None,
    features_zorder=None,
    gridlines_zorder=None,
):
    """
    Plot specified coastlines and gridlines on the matplotlib axes.

    Parameters
    ----------
    mapobj : map object
        Basemap or CRS object for boundary and gridline plotting.
    ax : matplotlib.axes._axes.Axes
        matplotlib Axes object for boundary and gridline plotting.
    area_def : AreaDefinition
        pyresample AreaDefinition object specifying the area covered by
        the current plot
    feature_annotator : YamlPlugin
        A feature annotator plugin instance.
    gridline_annotator : YamlPlugin
       A gridlines annotator plugin instance.
    """
    return geoips.utils.images.matplotlib.plot_overlays(
        mapobj=mapobj,
        curr_ax=curr_ax,
        area_def=area_def,
        feature_annotator=feature_annotator,
        gridline_annotator=gridline_annotator,
        features_zorder=features_zorder,
        gridlines_zorder=gridlines_zorder,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def save_image(
    fig,
    out_fname,
    is_final=True,
    image_datetime=None,
    remove_duplicate_minrange=None,
    savefig_kwargs=None,
):
    """
    Save the image specified by the matplotlib figure "fig" to the filename out_fname.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        Figure object that needs to be written to a file.
    out_fname : str
        full path to the output filename
    is_final : bool, default=True
        Final imagery must set_axis_on for all axes. Non-final imagery
        must be transparent with set_axis_off for all axes, and no pad
        inches.

    Notes
    -----
    No return values (image is written to disk and IMAGESUCCESS is
    written to log file)
    """
    return geoips.utils.images.matplotlib.save_image(
        fig=fig,
        out_fname=out_fname,
        is_final=is_final,
        image_datetime=image_datetime,
        remove_duplicate_minrange=remove_duplicate_minrange,
        savefig_kwargs=savefig_kwargs,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def remove_duplicates(fname, min_range):
    """Not implemented."""
    pass


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_title_string_from_objects(
    area_def,
    xarray_obj,
    product_name_title,
    product_datatype_title=None,
    bg_xarray=None,
    bg_product_name_title=None,
    bg_datatype_title=None,
    title_copyright=None,
    title_formatter=None,
):
    """
    Get the title from object information.

    Parameters
    ----------
    area_def : AreaDefinition
        pyresample AreaDefinition object specifying the area covered by
        the current plot
    xarray_obj : xarray.Dataset
        data used to produce product
    product_name_title : str
        name to display for the title
    product_datatype_title : str, optional
        the data type
    bg_xarray : xarray, optional
        data used for background
    bg_product_name_title : str, optional
        background product title
    bg_datatype_title : str, optional
        background data type
    title_copyright : str, optional
        string for copyright
    title_formatter : str, optional
        format for title

    Returns
    -------
    title_string : str
        the title to use for matplotlib
    """
    return geoips.utils.images.matplotlib.get_title_string_from_objects(
        area_def=area_def,
        xarray_obj=xarray_obj,
        product_name_title=product_name_title,
        product_datatype_title=product_datatype_title,
        bg_xarray=bg_xarray,
        bg_product_name_title=bg_product_name_title,
        bg_datatype_title=bg_datatype_title,
        title_copyright=title_copyright,
        title_formatter=title_formatter,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def hist_cmap(data, fig, mpl_colors_info):
    """Append a colorbar and matching histogram to the figure.

    Parameters
    ----------
    data : numpy.ndarray)
        Numpy array of data to plot
    fig : matplotlib.figure.Figure
        Figure object to attach the colorbar - the colorbar will create its own ax
    mpl_colors_info : dict
        Specifies matplotlib Colors parameters for use in both plotting and colorbar

    Returns
    -------
    None
    """
    return geoips.utils.images.matplotlib.hist_cmap(
        data=data, fig=fig, mpl_colors_info=mpl_colors_info
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def plot_image(main_ax, data, mapobj, mpl_colors_info, zorder=None, bkgrnd_clr=None):
    """
    Plot the "data" array and map in the matplotlib "main_ax".

    Parameters
    ----------
    main_ax : Axes
        matplotlib Axes object for plotting data and overlays
    data : numpy.ndarray)
        Numpy array of data to plot
    mapobj : Map Object
        Basemap or Cartopy CRS instance
    mpl_colors_info : dict
        Specifies matplotlib Colors parameters for use in both plotting and colorbar
    bkgrnd_clr: string (default = None)
        - The background color to apply to the image. If None, the image background will
          be white.

    See Also
    --------
    geoips.utils.images.matplotlib.create_colorbar
        for field descriptions for mpl_colors_info
    """
    return geoips.utils.images.matplotlib.plot_image(
        main_ax=main_ax,
        data=data,
        mapobj=mapobj,
        mpl_colors_info=mpl_colors_info,
        zorder=zorder,
        bkgrnd_clr=bkgrnd_clr,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def create_figure_and_main_ax_and_mapobj(
    x_size,
    y_size,
    area_def,
    frame_clr=None,
    font_size=None,
    existing_mapobj=None,
    noborder=False,
    gridlines=False,
    gridline_labels=[],
):
    """
    Create a figure of x pixels horizontally and y pixels vertically.

    Use information from matplotlib.rcParams.

    Parameters
    ----------
    x_size : int
        number pixels horizontally
        xsize = (float(x_size)/dpi)/(right_margin - left_margin)
    y_size : int
        number pixels vertically
        ysize = (float(y_size)/dpi)/(top_margin - bottom_margin)
    area_def : AreaDefinition
        pyresample AreaDefinition object - used for
        initializing map object (basemap or cartopy)
    frame_clr: string (default = None)
        - The color to apply to the frame of the image (where title, label, colorbar...)
          is set. If None, the frame background color will be white.
    font_size : int
        matplotlib font size
    existing_mapobj : CRS or basemap, optional
        If specified, do not regenerate mapobj. If None, create
        CRS or basemap object from specified area_def.
    noborder : bool, default=False
        If true, use [0, 0, 1, 1] for axes (allowing for image exact
        shape of sector).
    gridlines : bool, default=False
        If true, add latitude longitude gridlines to the axes.
    gridline_labels : list[constants], default=[]
        A list of constants (strings) that refer to which gridline labels to turn
        on.

    Returns
    -------
    fig : matplotlib.figure.Figure
        matplotlib Figure object to subsequently use for plotting
        imagery / colorbars / etc
    main_ax : matplotlib.axes._axes.Axes
        matplotlib Axes object corresponding to the single main plotting area.
    mapobj : mapobject
        cartopy crs or Basemap object for plotting
    """
    return geoips.utils.images.matplotlib.create_figure_and_main_ax_and_mapobj(
        x_size=x_size,
        y_size=y_size,
        area_def=area_def,
        frame_clr=frame_clr,
        font_size=font_size,
        existing_mapobj=existing_mapobj,
        noborder=noborder,
        gridlines=gridlines,
        gridline_labels=gridline_labels,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_fonts(figure_y_size, font_size=None):
    """
    Set the fonts in the matplotlib.rcParams dictionary, using matplotlib.rc.

    Parameters
    ----------
    figure_y_size : int
        Font size set relative to number of pixels in the y direction
    """
    return geoips.utils.images.matplotlib.set_fonts(
        figure_y_size=figure_y_size, font_size=font_size
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def set_title(ax, title_string, figure_y_size, xpos=None, ypos=None, fontsize=None):
    """
    Set the title on figure axis "ax" to string "title_string".

    Parameters
    ----------
    ax : Axes
        matplotlib.axes._axes.Axes object to add the title
    title_string : str
        string specifying title to attach to axis "ax"
    figure_y_size : int
        vertical size of the image, used to proportionally set the title size
    xpos : float, optional
        x position of the title
    ypos : float, optional
        y position of the title
    fontsize : int, optional
        matplotlib font size
    """
    return geoips.utils.images.matplotlib.set_title(
        ax=ax,
        title_string=title_string,
        figure_y_size=figure_y_size,
        xpos=xpos,
        ypos=ypos,
        fontsize=fontsize,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def create_colorbar(fig, mpl_colors_info):
    """
    Routine to create a single colorbar.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        Figure object to attach the colorbar - the colorbar will create its own ax
    mpl_colors_info : dict
        Dictionary of matplotlib Color information, required fields in Notes below.

    Returns
    -------
    cbar : matplotlib.colorbar.Colorbar
        This will have all the pertinent information for ensuring plot and
        colorbar use the same parameters

    Notes
    -----
    Required mpl_colors_info fields::

        mpl_colors_info['cmap'] (Colormap):
            matplotlib.colors.Colormap object (LinearSegmentedColormap, etc)
            this is used to plot the image and to generated the colorbar
        mpl_colors_info['norm'] (Normalize):
            matplotlib.colors.Normalize object (BoundaryNorm, Normalize, etc)
            again, this should be used to plot the data also
        mpl_colors_info['cbar_ticks'] (list):
            list of floats - values requiring tick marks on the colorbar
        mpl_colors_info['cbar_tick_labels'] (list)
            list of values to use to label tick marks, if other than
            found in cbar_ticks
        mpl_colors_info['boundaries'] (list):
            if cmap_norm is BoundaryNorm, list of boundaries for discrete colors
        mpl_colors_info['cbar_spacing'] (string):
            DEFAULT 'proportional', 'uniform' or 'proportional'
        mpl_colors_info['cbar_label'] (string):
            string label for colorbar
        mpl_colors_info['colorbar']: (bool)
            True if a colorbar should be included in the image, False if no cbar


    Colorbar set as::

        cbar_ax = fig.add_axes([<cbar_start_pos>, <cbar_bottom_pos>,
                                <cbar_width>, <cbar_height>])
        cbar = fig.colorbar(mappable=matplotlib.cm.ScalarMappable(norm=cmap_norm,
                                                                  cmap=mpl_cmap),
                            cax=cbar_ax,
                            norm=cmap_norm,
                            boundaries=cmap_boundaries,
                            spacing=cbar_spacing,
                            **cbar_kwargs)
        cbar.set_ticks(cbar_ticks, labels=cbar_tick_labels, **set_ticks_kwargs)
        if cbar_label:
            cbar.set_label(cbar_label, **set_label_kwargs)
    """
    return geoips.utils.images.matplotlib.create_colorbar(
        fig=fig, mpl_colors_info=mpl_colors_info
    )


deprecation.deprecate_module(
    """
    Component: image_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.images.matplotlib instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
