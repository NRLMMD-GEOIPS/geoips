# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Standard GeoIPS NetCDF filename production."""

from geoips.interfaces.class_based.filename_formatters import (
    BaseFilenameFormatterPlugin,
)

# Python Standard Libraries
import logging

from geoips.filenames.base_paths import PATHS as gpaths
from geoips.plugins.classes.filename_formatters.utils.filename_hashing import (
    shorten_path_with_tail_hash,
)
from geoips.plugins.classes.filename_formatters.utils.filenaming import (
    get_extra_dict_field,
)
from os.path import join as pathjoin

LOG = logging.getLogger(__name__)


class GeoipsNetcdfFnameFilenameFormatterPlugin(BaseFilenameFormatterPlugin):
    """Geoips Netcdf Fname Filename formatter plugin class."""

    interface = "filename_formatters"
    family = "data"
    name = "geoips_netcdf_fname"

    def call(
        self,
        area_def,
        xarray_obj,
        product_names,
        coverage=None,
        output_type="nc",
        basedir=None,
        set_subpath=None,
        extra_dict=None,
    ):
        """Filename formatting for standard GeoIPS-style NetCDF outputs.

        This uses the "assemble_geoips_netcdf_fname" function to appropriately
        assemble the filename from a base directory, product name, source
        name, platform nae, sector name, and product time, to allow reuse
        of this basic filename format from multiple filename formatter
        plugins.
        """
        if basedir is None:
            basedir = gpaths["PRECALCULATED_DATA_PATH"]
        if xarray_obj.area_definition:
            area_id = xarray_obj.area_definition.area_id
        else:
            area_id = "x"
        ncdf_fname = self.assemble_geoips_netcdf_fname(
            basedir=basedir,
            product_name="_".join(product_names),
            source_name=xarray_obj.source_name,
            platform_name=xarray_obj.platform_name,
            sector_name=area_id,
            product_datetime=xarray_obj.start_datetime,
            extra_dict=extra_dict,
            output_type=output_type,
            set_subpath=set_subpath,
        )

        return ncdf_fname

    def assemble_geoips_netcdf_fname(
        self,
        basedir,
        product_name,
        source_name=None,
        platform_name=None,
        sector_name=None,
        product_datetime=None,
        set_subpath=None,
        time_format="%H%M%S",
        extra_dict=None,
        output_type="nc",
    ):
        """Produce full output product path from product / sensor specifications.

        netcdf paths are of the format:
            <basedir>/<product_name>/<source_name>/<platform_name>/
              <sector_name>/date{%Y%m%d}
        netcdf filenames are of the format:
            <date{%Y%m%d>.<time{%H%M%S}>.<platform_name>.<product_name>.
              <sector_name>.nc
            <date{%Y%m%d>.<time{%H%M%S}>.<platform_name>.<product_name>.
              <sector_name>.<extra>.nc

        Parameters
        ----------
        basedir : str
            Base directory (additional subdirectories assembled below basedir)
        product_name : str
            Name of product, used in path and filename
        source_name : str
            Name of data source (sensor), used in path and filename
        platform_name : str
            Name of platform (satellite), used in path and filename
        coverage : float
            Image coverage, float between 0.0 and 100.0, used in filename
        product_datetime : datetime
            Datetime object - start time of data used to generate product, used
            in filename
        """
        if set_subpath is not None:
            path = pathjoin(basedir, set_subpath)
        else:
            path = basedir
            if product_name is not None:
                path = pathjoin(path, product_name)
            if source_name is not None:
                path = pathjoin(path, source_name)
            if platform_name is not None:
                path = pathjoin(path, platform_name)
            if sector_name is not None:
                path = pathjoin(path, sector_name)
            if product_datetime is not None:
                path = pathjoin(path, product_datetime.strftime("%Y%m%d"))
        fname = ""
        path_parts = []
        if product_datetime is not None:
            path_parts.extend(
                [
                    product_datetime.strftime("%Y%m%d"),
                    product_datetime.strftime(time_format),
                ]
            )
        if platform_name is not None:
            path_parts.extend([platform_name])
        if product_name is not None:
            path_parts.extend([product_name])
        if sector_name is not None:
            path_parts.extend([sector_name])
        if extra_dict is not None:
            path_parts.extend([get_extra_dict_field(extra_dict)])
        fname = ".".join(path_parts + [output_type])

        filepath = pathjoin(path, fname)
        filepath = shorten_path_with_tail_hash(filepath, extension=f".{output_type}")

        return filepath


PLUGIN_CLASS = GeoipsNetcdfFnameFilenameFormatterPlugin
