# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Matplot-lib based annotated image output."""

# cspell:ignore bkgrnd, rdrplg, xycoords

from geoips.interfaces.class_based.output_formatters import BaseOutputFormatterPlugin

import logging

from jsonschema.exceptions import ValidationError
import yaml
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox

from geoips.errors import PluginError
from geoips.interfaces import products, readers
from geoips.geoips_utils import remove_unsupported_kwargs
import cartopy.crs as crs

LOG = logging.getLogger(__name__)


class ImageryAnnotatedOutputFormatterPlugin(BaseOutputFormatterPlugin):
    """Imagery Annotated Output formatter plugin class."""

    interface = "output_formatters"
    family = "image_overlay"
    name = "imagery_annotated"

    def add_corner_labels(self, label_config, ax, default_padding=0.01):
        """Add corner labels to image.

        label_config specified in output_formatter_kwargs, including information for
        top/bottom left/right inside/outside corner labeling.
        """
        # Define the coordinates and alignments for each corner
        padding = {}
        for location in ["top_left", "top_right", "bottom_left", "bottom_right"]:
            for orientation in ["inside", "outside"]:
                corner = f"{location}_{orientation}"
                if corner in label_config and label_config[corner].get("padding"):
                    padding[corner] = label_config[corner].get("padding")
                else:
                    padding[corner] = default_padding

        corner_specs = {
            # Use these formulas to force the coordinates INSIDE the 0.0 to 1.0 box
            "top_left_inside": {
                "x": padding["top_left_inside"],
                "y": 1.0 - padding["top_left_inside"],
                "ha": "left",
                "va": "top",
            },
            "top_right_inside": {
                "x": 1.0 - padding["top_right_inside"],
                "y": 1.0 - padding["top_right_inside"],
                "ha": "right",
                "va": "top",
            },
            "bottom_left_inside": {
                "x": padding["bottom_left_inside"],
                "y": padding["bottom_left_inside"],
                "ha": "left",
                "va": "bottom",
            },
            "bottom_right_inside": {
                "x": 1.0 - padding["bottom_right_inside"],
                "y": padding["bottom_right_inside"],
                "ha": "right",
                "va": "bottom",
            },
            # Use these formulas to force the coordinates OUTSIDE the 0.0 to 1.0 box
            "top_left_outside": {
                "x": 0.0,
                "y": 1.0 + padding["top_left_outside"],
                "ha": "left",
                "va": "bottom",
            },
            "top_right_outside": {
                "x": 1.0,
                "y": 1.0 + padding["top_right_outside"],
                "ha": "right",
                "va": "bottom",
            },
            "bottom_left_outside": {
                "x": 0.0,
                "y": 0.0 - padding["bottom_left_outside"],
                "ha": "left",
                "va": "top",
            },
            "bottom_right_outside": {
                "x": 1.0,
                "y": 0.0 - padding["bottom_right_outside"],
                "ha": "right",
                "va": "top",
            },
        }

        for corner, info in label_config.items():
            if not info or corner not in corner_specs:
                continue
            if "label" not in label_config[corner]:
                continue

            spec = corner_specs[corner]
            label = label_config[corner]["label"]
            text_kwargs = label_config[corner].get("text_kwargs")
            if not text_kwargs:
                text_kwargs = {}
            LOG.info(f"Adding {corner} label {label} {text_kwargs}")

            # Apply the text to the axes
            ax.text(
                spec["x"],
                spec["y"],
                info["label"],
                transform=ax.transAxes,
                ha=spec["ha"],
                va=spec["va"],
                **text_kwargs,
            )
        ax.figure.tight_layout()

    def plot_point_location(
        self, point_location_config, main_ax, start_datetime, area_def
    ):
        """Plot point location."""
        location_reader_config = point_location_config.get("location_reader")
        fname = location_reader_config.get("filename")
        plugin_name = location_reader_config.get("geoips_reader_plugin_name")
        args = location_reader_config.get("geoips_reader_args")
        # Optional argument to all location parsers, in case they need the actual
        # datetime we are interested in. This is important for any location files
        # that may contain multiple times, to ensure we use the location with the
        # closest time. If a location parser does not support the actual_datetime
        # argument, it will be stripped out and not passed into the location
        # parser.
        args["actual_datetime"] = start_datetime

        marker_scatter_config = point_location_config.get("marker_scatter")
        marker_image_config = point_location_config.get("marker_image")
        if marker_scatter_config:
            scatter_kwargs = marker_scatter_config.get("scatter_kwargs")

        rdrplg = readers.get_plugin(plugin_name)

        # Remove any kwargs that are not supported by the reader.
        args = remove_unsupported_kwargs(rdrplg, args)
        xobj = rdrplg([fname], **args)
        for dsname in xobj.keys():
            if dsname == "METADATA":
                continue
            longitude = xobj[dsname].longitude
            latitude = xobj[dsname].latitude

            # Only plot the image marker if it was requested.
            if marker_image_config:
                image_marker_fname = marker_image_config.get("image_path")
                image_marker_zoom = marker_image_config.get("image_zoom", 1.0)
                image_marker_zorder = marker_image_config.get("image_zorder", 1)
                image_marker_obj = plt.imread(image_marker_fname)
                im = OffsetImage(image_marker_obj, zoom=image_marker_zoom)

                # --- COORDINATE TRANSFORMATION ---
                # 1. Define the source coordinate system (where our lon/lat comes from).
                source_crs = crs.PlateCarree()

                # 2. Manually transform the (lon, lat) point into the map's native
                #    projection coordinates. The result is a simple (x, y) tuple.
                x_transformed, y_transformed = main_ax.projection.transform_point(
                    longitude, latitude, src_crs=source_crs
                )

                # 3. Create the AnnotationBbox using the *transformed* coordinates.
                #    'xycoords' is now 'data' because the coordinates are in the
                #    native system of the axes.
                ab = AnnotationBbox(
                    im,
                    (x_transformed, y_transformed),
                    xycoords="data",
                    frameon=False,
                    pad=0,
                )
                ab.zorder = image_marker_zorder

                [minlon, minlat, maxlon, maxlat] = area_def.area_extent_ll
                if (
                    minlon < longitude
                    and maxlon > longitude
                    and minlat < latitude
                    and maxlat > latitude
                ):
                    LOG.info(
                        "Adding annotation box, %s %s %s",
                        latitude.data,
                        longitude.data,
                        area_def.area_extent_ll,
                    )
                    main_ax.add_artist(ab)
                else:
                    LOG.info(
                        "AnnotationBox out of range, not plotting %s %s %s",
                        latitude.data,
                        longitude.data,
                        area_def.area_extent_ll,
                    )

            # Only plot the scatter marker if it was requested.
            if marker_scatter_config:
                main_ax.scatter(
                    x=longitude,
                    y=latitude,
                    transform=crs.PlateCarree(),
                    **scatter_kwargs,
                )

        return

    def call(
        self,
        area_def,
        xarray_obj,
        product_name,
        output_fnames,
        clean_fname=None,
        product_name_title=None,
        mpl_colors_info=None,
        hist_colorbar=False,
        feature_annotator=None,
        gridline_annotator=None,
        product_datatype_title=None,
        bg_data=None,
        bg_mpl_colors_info=None,
        bg_xarray=None,
        bg_product_name_title=None,
        bg_datatype_title=None,
        remove_duplicate_minrange=None,
        title_copyright=None,
        title_formatter=None,
        preformatted_title_str=None,
        output_dict=None,
        var_name=None,
        x_size=None,
        y_size=None,
        output_formatter_config=None,
    ):
        """Plot annotated imagery."""
        if product_name_title is None:
            product_name_title = product_name

        if x_size is None:
            x_size = area_def.width
            y_size = area_def.height

        success_outputs = []
        if var_name:
            plot_data = xarray_obj[var_name].to_masked_array()
        else:
            plot_data = xarray_obj[product_name].to_masked_array()
        from geoips.image_utils.mpl_utils import create_figure_and_main_ax_and_mapobj
        from geoips.image_utils.colormap_utils import set_matplotlib_colors_standard
        from geoips.image_utils.mpl_utils import (
            plot_image,
            save_image,
            plot_overlays,
            create_colorbar,
            hist_cmap,
        )
        from geoips.image_utils.mpl_utils import (
            get_title_string_from_objects,
            set_title,
        )

        bkgrnd_clr = None
        frame_clr = None
        # If a feature_annotator plugin was supplied, attempt to get the image
        # background color. Otherwise, just keep it as None.
        if feature_annotator:
            bkgrnd_clr = feature_annotator.get("spec", {}).get("background")
        # If a gridline_annotator plugin was supplied, attempt to get the frame
        # background color. Otherwise, just keep it as None.
        if gridline_annotator:
            frame_clr = gridline_annotator.get("spec", {}).get("background")

        if not mpl_colors_info:
            # Create the matplotlib color info dict - the fields in this dictionary
            # (cmap, norm, features, etc) will be used in plot_image to ensure the image
            # matches the colorbar.
            mpl_colors_info = set_matplotlib_colors_standard(
                data_range=[plot_data.min(), plot_data.max()],
                cmap_name=None,
                cbar_label=None,
            )
        mapobj = None
        if clean_fname:
            # Create matplotlib figure and main axis, where the main image will be
            # plotted
            fig, main_ax, mapobj = create_figure_and_main_ax_and_mapobj(
                x_size,
                y_size,
                area_def,
                noborder=True,
                frame_clr=frame_clr,
            )

            # Plot the actual data on a map
            plot_image(
                main_ax,
                plot_data,
                mapobj,
                mpl_colors_info=mpl_colors_info,
                bkgrnd_clr=bkgrnd_clr,
            )

            # Plot additional stuff on clean imagery.
            if output_formatter_config is not None:
                cfg = yaml.safe_load(open(output_formatter_config))
                if "point_locations" in cfg:
                    for point_location_config in cfg["point_locations"]:
                        self.plot_point_location(
                            point_location_config,
                            main_ax,
                            xarray_obj.start_datetime,
                            area_def,
                        )
                if "corner_labels" in cfg:
                    self.add_corner_labels(
                        cfg["corner_labels"],
                        main_ax,
                    )

            LOG.info("Saving the clean image %s", clean_fname)
            # Save the clean image with no gridlines or coastlines
            success_outputs += save_image(
                fig,
                clean_fname,
                is_final=False,
                image_datetime=xarray_obj.start_datetime,
                remove_duplicate_minrange=remove_duplicate_minrange,
            )

        # Create matplotlib figure and main axis, where the main image will be plotted
        fig, main_ax, mapobj = create_figure_and_main_ax_and_mapobj(
            x_size,
            y_size,
            area_def,
            existing_mapobj=mapobj,
            noborder=False,
            frame_clr=frame_clr,
        )

        # Plot the actual data on a map
        plot_image(
            main_ax,
            plot_data,
            mapobj,
            mpl_colors_info=mpl_colors_info,
            bkgrnd_clr=bkgrnd_clr,
        )

        if bg_data is not None and (
            hasattr(plot_data, "mask") or len(plot_data.shape) == 3
        ):
            if not bg_mpl_colors_info:
                bg_mpl_colors_info = set_matplotlib_colors_standard(
                    data_range=[plot_data.min(), plot_data.max()],
                    cmap_name=None,
                    cbar_label=None,
                    create_colorbar=False,
                )
            import numpy

            # Plot the background data on a map. Support either RGBA arrays or masked
            # arrays
            if len(plot_data.shape) == 3 and plot_data.shape[2] == 4:
                plot_image(
                    main_ax,
                    numpy.ma.masked_where(plot_data[:, :, 3], bg_data),
                    mapobj,
                    mpl_colors_info=bg_mpl_colors_info,
                    bkgrnd_clr=bkgrnd_clr,
                )
            else:
                plot_image(
                    main_ax,
                    numpy.ma.masked_where(~plot_data.mask, bg_data),
                    mapobj,
                    mpl_colors_info=bg_mpl_colors_info,
                    bkgrnd_clr=bkgrnd_clr,
                )

        if preformatted_title_str and isinstance(preformatted_title_str, str):
            # call() was passed a fully-formatted title string so we use it!
            title_string = preformatted_title_str
        else:
            # Construct the title for final image
            title_string = get_title_string_from_objects(
                area_def,
                xarray_obj,
                product_name_title,
                product_datatype_title=product_datatype_title,
                bg_xarray=bg_xarray,
                bg_product_name_title=bg_product_name_title,
                bg_datatype_title=bg_datatype_title,
                title_copyright=title_copyright,
                title_formatter=title_formatter,
            )
        set_title(main_ax, title_string, area_def.height)

        if hist_colorbar:
            # create both a colorbar and histogram
            hist_cmap(plot_data, fig, mpl_colors_info)
            mpl_colors_info["colorbar"] = False

        if mpl_colors_info["colorbar"] is True:
            # Create the colorbar to match the mpl_colors
            create_colorbar(fig, mpl_colors_info)
        # specific keywords are changed to modify the fix
        # Plot gridlines and feature overlays
        plot_overlays(
            mapobj,
            main_ax,
            area_def,
            feature_annotator=feature_annotator,
            gridline_annotator=gridline_annotator,
        )

        prod_plugin = None
        try:
            prod_plugin = products.get_plugin(
                xarray_obj.source_name,
                product_name,
                output_dict.get("product_spec_override") if output_dict else None,
            )
        except (PluginError, ValidationError):
            LOG.warning(
                "SKIPPING products.get_plugin: Invalid product specification %s / %s",
                product_name,
                xarray_obj.source_name,
            )

        # Plot additional stuff on clean imagery.
        if output_formatter_config is not None:
            cfg = yaml.safe_load(open(output_formatter_config))
            if "point_locations" in cfg:
                for point_location_config in cfg["point_locations"]:
                    self.plot_point_location(
                        point_location_config,
                        main_ax,
                        xarray_obj.start_datetime,
                        area_def,
                    )
                if "corner_labels" in cfg:
                    self.add_corner_labels(
                        cfg["corner_labels"],
                        main_ax,
                    )
        if prod_plugin and "coverage_checker" in prod_plugin:
            from geoips.dev.product import get_covg_from_product
            from importlib import import_module
            from geoips.dev.product import get_covg_args_from_product

            covg_func = get_covg_from_product(prod_plugin)
            covg_args = get_covg_args_from_product(prod_plugin)
            plot_covg_func = getattr(
                import_module(covg_func.__module__), "plot_coverage"
            )
            plot_covg_func(main_ax, area_def, covg_args)

        if output_fnames is not None:
            for annotated_fname in output_fnames:
                # Save the final image
                success_outputs += save_image(
                    fig,
                    annotated_fname,
                    is_final=True,
                    image_datetime=xarray_obj.start_datetime,
                    remove_duplicate_minrange=remove_duplicate_minrange,
                )

        return success_outputs


PLUGIN_CLASS = ImageryAnnotatedOutputFormatterPlugin
