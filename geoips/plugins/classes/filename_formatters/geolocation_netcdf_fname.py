# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Standard Geolocation NetCDF filename production."""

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


class GeolocationNetcdfFnameFilenameFormatterPlugin(BaseFilenameFormatterPlugin):
    """Geolocation Netcdf Fname Filename formatter plugin class."""

    interface = "filename_formatters"
    family = "data"
    name = "geolocation_netcdf_fname"

    def call(
        self,
        area_def,
        xarray_obj,
        product_names,
        coverage=None,
        output_type="nc",
        basedir=None,
        include_variables=None,
        exclude_variables=None,
        extra_dict=None,
        set_subpath=None,
    ):
        """Filename formatting for standard geolocation-only NetCDF outputs.

        Assumes files will be static for a given sector, not time based.

        netcdf paths are of the format:
            <basedir>/<set_subpath>/<sector_name>.<variables>.nc
            if set_subpath not defined:
            <basedir>/geolocation/<sector_name>.<variables>.nc
        """
        if basedir is None:
            basedir = gpaths["PRECALCULATED_DATA_PATH"]
        if xarray_obj.area_definition:
            area_id = xarray_obj.area_definition.area_id
        else:
            area_id = "x"

        if set_subpath is not None:
            path = pathjoin(basedir, set_subpath)
        else:
            path = pathjoin(basedir, "geolocation")
        fname = ""
        path_parts = []
        path_parts.extend([area_id])

        write_variables = set(xarray_obj.variables.keys())
        if exclude_variables is not None:
            write_variables = write_variables.difference(exclude_variables)
        if include_variables is not None:
            write_variables = write_variables.intersection(include_variables)

        path_parts.extend(["-".join(sorted(write_variables))])

        fname = ".".join(path_parts + [output_type])

        if extra_dict is not None:
            path_parts.extend([get_extra_dict_field(extra_dict)])
        filepath = pathjoin(path, fname)
        filepath = shorten_path_with_tail_hash(filepath, extension=f".{output_type}")

        return filepath


PLUGIN_CLASS = GeolocationNetcdfFnameFilenameFormatterPlugin
