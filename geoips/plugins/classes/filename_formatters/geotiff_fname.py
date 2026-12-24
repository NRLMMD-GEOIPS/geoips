# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Standard GeoIPS GEOTIFF filename formatter."""

from geoips.interfaces.class_based.filename_formatters import (
    BaseFilenameFormatterPlugin,
)

# Python Standard Libraries
import logging

from geoips.plugins.modules.procflows.single_source import remove_unsupported_kwargs
from geoips.filenames.base_paths import PATHS as gpaths

LOG = logging.getLogger(__name__)


class GeotiffFnameFilenameFormatterPlugin(BaseFilenameFormatterPlugin):
    """Geotiff Fname Filename formatter plugin class."""

    interface = "filename_formatters"
    family = "standard"
    name = "geotiff_fname"

    def call(
        self,
        area_def,
        xarray_obj,
        product_name,
        coverage=None,
        output_type="tif",
        output_type_dir=None,
        product_dir=None,
        product_subdir=None,
        source_dir=None,
        basedir=gpaths["GEOTIFF_IMAGERY_PATH"],
        output_dict=None,
        set_subpath=None,
    ):
        """GEOTIFF filename formatter.

        This uses the standard "geoips_fname" formatter, but with a default
        output type of "tif".
        """
        from geoips.interfaces import filename_formatters
        from geoips.sector_utils.utils import is_sector_type

        if is_sector_type(area_def, "tc"):
            fname_fmt_plugin = filename_formatters.get_plugin("tc_fname")
            basedir = gpaths["TCWWW"]
        else:
            fname_fmt_plugin = filename_formatters.get_plugin("geoips_fname")

        fname_kwargs = {
            "coverage": coverage,
            "output_type": output_type,
            "output_type_dir": output_type_dir,
            "product_dir": product_dir,
            "product_subdir": product_subdir,
            "source_dir": source_dir,
            "basedir": basedir,
            "output_dict": output_dict,
            "set_subpath": set_subpath,
        }
        fname_kwargs = remove_unsupported_kwargs(fname_fmt_plugin, fname_kwargs)

        geotiff_fname = fname_fmt_plugin(
            area_def,
            xarray_obj,
            product_name,
            **fname_kwargs,
        )

        return geotiff_fname


PLUGIN_CLASS = GeotiffFnameFilenameFormatterPlugin
