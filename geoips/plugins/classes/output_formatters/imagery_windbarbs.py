# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Matplotlib-based windbarb annotated image output."""

# cspell:ignore bkgrnd

from geoips.interfaces.class_based.output_formatters import (
    WindbarbOutputFormatterPlugin,
)

import logging

from geoips.image_utils.mpl_utils import (
    create_figure_and_main_ax_and_mapobj,
    save_image,
)
from geoips.image_utils.colormap_utils import set_matplotlib_colors_standard
from geoips.image_utils.mpl_utils import plot_image, plot_overlays, create_colorbar
from geoips.image_utils.mpl_utils import get_title_string_from_objects, set_title

LOG = logging.getLogger(__name__)


class ImageryWindbarbOutputFormatterPlugin(WindbarbOutputFormatterPlugin):
    """Imagery Windbarb Output formatter plugin class."""

    interface = "output_formatters"
    family = "image_overlay"
    name = "imagery_windbarbs"

    # 1.20.0 reviewers.  All the windbarb plotting code was moved to
    # base plugin. Did we make any changes to it?
    def call(
        self,
        area_def,
        xarray_obj,
        product_name,
        output_fnames,
        clean_fname=None,
        product_name_title=None,
        mpl_colors_info=None,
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
    ):
        """Plot annotated windbarbs on matplotlib figure."""
        LOG.info("Starting imagery_windbarbs")

        if product_name_title is None:
            product_name_title = product_name

        success_outputs = []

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

        # Plot windbarbs

        formatted_data_dict = self.format_windbarb_data(xarray_obj, product_name)

        if clean_fname is not None:
            success_outputs += self.output_clean_windbarbs(
                area_def,
                [clean_fname],
                mpl_colors_info,
                xarray_obj.start_datetime,
                formatted_data_dict,
            )

        if output_fnames is not None:
            LOG.info("Starting output_fnames")

            # Create matplotlib figure and main axis, where the main image will be
            # plotted
            fig, main_ax, mapobj = create_figure_and_main_ax_and_mapobj(
                area_def.width,
                area_def.height,
                area_def,
                existing_mapobj=None,
                noborder=False,
                frame_clr=frame_clr,
            )

            if bg_data is not None:
                if not bg_mpl_colors_info:
                    bg_mpl_colors_info = set_matplotlib_colors_standard(
                        data_range=[bg_data.min(), bg_data.max()],
                        cmap_name="Greys",
                        cbar_label=None,
                        create_colorbar=False,
                    )
                # Plot the background data on a map
                plot_image(
                    main_ax,
                    bg_data,
                    mapobj,
                    mpl_colors_info=bg_mpl_colors_info,
                    bkgrnd_clr=bkgrnd_clr,
                )

            self.plot_barbs(main_ax, mapobj, mpl_colors_info, formatted_data_dict)

            if preformatted_title_str and isinstance(preformatted_title_str, str):
                # call() was passed a fully-formatted title string so we use it!
                title_string = preformatted_title_str
            else:
                # Set the title for final image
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

            if mpl_colors_info["colorbar"] is True:
                # Create the colorbar to match the mpl_colors
                create_colorbar(fig, mpl_colors_info)

            # Plot gridlines and feature overlays
            plot_overlays(
                mapobj,
                main_ax,
                area_def,
                feature_annotator=feature_annotator,
                gridline_annotator=gridline_annotator,
            )

            for annotated_fname in output_fnames:
                # Save the final image
                success_outputs += save_image(
                    fig,
                    annotated_fname,
                    is_final=True,
                    image_datetime=xarray_obj.start_datetime,
                )

        return success_outputs


PLUGIN_CLASS = ImageryWindbarbOutputFormatterPlugin
