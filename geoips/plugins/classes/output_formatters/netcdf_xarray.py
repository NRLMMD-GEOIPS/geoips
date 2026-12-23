# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Standard xarray-based NetCDF output format."""

from geoips.interfaces.class_based.output_formatters import NetcdfOutputFormatterPlugin

import logging
from datetime import datetime
import json
import numpy as np
from pprint import pprint
from xarray import Dataset

from geoips.geoips_utils import (
    replace_geoips_paths,
    replace_geoips_paths_in_list,
    replace_geoips_paths_in_dict,
)
from geoips.plugins.classes.output_formatters.utils.output_file_compression import (
    compress_output,
)

LOG = logging.getLogger(__name__)


class NetcdfXarrayOutputFormatterPlugin(NetcdfOutputFormatterPlugin):
    """Netcdf Xarray Output formatter plugin class."""

    interface = "output_formatters"
    family = "xarray_data"
    name = "netcdf_xarray"

    def call(
        self,
        xarray_obj,
        product_names,
        output_fnames,
        clobber=True,
        use_compression=True,
        compression_kwargs=None,
        to_netcdf_kwargs=None,
        exclude_variables=None,
        include_variables=None,
        replace_attrs_with_geoips_env_vars=False,
        output_file_compression_config=None,
    ):
        """Write xarray-based NetCDF outputs to disk.

        * output_file_compression_config dictionary. See utils/output_file_compression
          for details on output file compression specifications.
        """
        final_outputs = []
        for ncdf_fname in output_fnames:
            final_outputs += self.write_xarray_netcdf(
                xarray_obj,
                ncdf_fname,
                clobber=clobber,
                use_compression=use_compression,
                compression_kwargs=compression_kwargs,
                to_netcdf_kwargs=to_netcdf_kwargs,
                exclude_variables=exclude_variables,
                include_variables=include_variables,
            )
        return final_outputs

    def clean_attr_for_netcdf(
        self,
        xobj,
        attr,
        replace_with_geoips_env_vars=False,
    ):
        """Check xarray attributes."""
        # datetime
        if isinstance(xobj.attrs[attr], datetime):
            xobj.attrs[attr] = xobj.attrs[attr].strftime("%c")
        # None cast as string.
        elif xobj.attrs[attr] is None:
            xobj.attrs[attr] = str(xobj.attrs[attr])
        # bools cast as string.
        elif isinstance(xobj.attrs[attr], bool):
            xobj.attrs[attr] = str(xobj.attrs[attr])
        # use json.dumps for dict, list, and tuples.
        elif isinstance(xobj.attrs[attr], (dict)):
            if replace_with_geoips_env_vars:
                xobj.attrs[attr] = replace_geoips_paths_in_dict(xobj.attrs[attr], True)
            xobj.attrs[attr] = json.dumps(
                xobj.attrs[attr], default=self.make_json_friendly
            )
        elif isinstance(xobj.attrs[attr], (list, tuple)):
            if replace_with_geoips_env_vars:
                xobj.attrs[attr] = replace_geoips_paths_in_list(xobj.attrs[attr], True)
            xobj.attrs[attr] = json.dumps(
                xobj.attrs[attr], default=self.make_json_friendly
            )
        # str, bytes, int, float are natively handled
        elif isinstance(xobj.attrs[attr], (str)):
            if replace_with_geoips_env_vars:
                xobj.attrs[attr] = replace_geoips_paths(xobj.attrs[attr])
            xobj.attrs[attr] = xobj.attrs[attr]
        elif isinstance(xobj.attrs[attr], (bytes, int, float)):
            xobj.attrs[attr] = xobj.attrs[attr]
        # other non-native types can just be cast to string.
        # We may want to remove this case, if we want to explicitly handle non-supported
        # types, for easier conversion when reading back in.
        elif not isinstance(xobj.attrs[attr], (str, bytes, int, float)):
            xobj.attrs[attr] = str(xobj.attrs[attr])
        else:
            LOG.warning(
                "SKIPPING attr %s %s, unsupported type %s",
                attr,
                xobj.attrs[attr],
                type(attr),
            )
            xobj.attrs.pop(attr)

    def make_json_friendly(self, value):
        """Return a JSON-serializable version of `value`."""
        # Handle NumPy scalars
        if isinstance(value, np.generic):
            return value.item()  # convert np.int32 -> int, np.float64 -> float, etc.

        # Handle common non-serializable types
        if isinstance(value, (dict, list, tuple)):
            # Recursively make contents JSON-friendly
            return json.loads(json.dumps(value, default=self.make_json_friendly))
        if isinstance(value, datetime):
            return value.isoformat()

        # Simple types that JSON already understands
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value

        # Fallback: string representation
        return str(value)

    def generate_minimal_encoding(self, ds: Dataset, complevel: int = 5) -> dict:
        """Dynamically generate a space-optimized int16 encoding dictionary.

        for all floating-point variables in an xarray.Dataset.
        """
        encoding = {}

        # Range of a signed 16-bit integer (leaving -32768 for _FillValue)
        INT16_MIN = -32767
        INT16_MAX = 32767
        n_intervals = INT16_MAX - INT16_MIN  # 65534

        for var_name, var in ds.data_vars.items():
            # Only process floating-point variables
            if np.issubdtype(var.dtype, np.floating):
                # Calculate min and max safely handling any NaN values
                vmin = float(var.min(skipna=True).values)
                vmax = float(var.max(skipna=True).values)

                # Avoid division by zero if the variable is uniform
                if vmin == vmax:
                    scale_factor = 1.0
                    add_offset = vmin
                else:
                    # Dynamic scale and offset calculation
                    scale_factor = (vmax - vmin) / n_intervals
                    add_offset = (vmax + vmin) / 2.0

                encoding[var_name] = {
                    "dtype": "int16",
                    "scale_factor": scale_factor,
                    "add_offset": add_offset,
                    "_FillValue": -32768,
                    "zlib": True,
                    "complevel": complevel,
                }
            if np.issubdtype(var.dtype, np.integer):
                encoding[var_name] = {
                    "zlib": True,
                    "complevel": complevel,
                }
        for var_name, var in ds.coords.items():
            encoding[var_name] = {
                "zlib": True,
                "complevel": complevel,
            }

        return encoding

    def write_xarray_netcdf(
        self,
        xarray_obj,
        ncdf_fname,
        clobber=False,
        use_compression=True,
        compression_kwargs=None,
        to_netcdf_kwargs=None,
        exclude_variables=None,
        include_variables=None,
        replace_attrs_with_geoips_env_vars=False,
        output_file_compression_config=None,
    ):
        """Write out xarray_obj to netcdf file named ncdf_fname."""
        from geoips.filenames.base_paths import make_dirs
        from os.path import dirname

        make_dirs(dirname(ncdf_fname))

        orig_attrs = xarray_obj.attrs.copy()
        orig_var_attrs = {}

        write_variables = set(xarray_obj.variables.keys())
        if exclude_variables is not None:
            write_variables = write_variables.difference(exclude_variables)
        if include_variables is not None:
            write_variables = write_variables.intersection(include_variables)

        # Specially handled attributes.
        area_def_str = "none"
        # GEOIPS 1 COMPATIBILITY
        if "area_def" in xarray_obj.attrs.keys():
            # Must pop off the actual area_defintion - does not write to xarray properly
            area_def = xarray_obj.attrs.pop("area_def")
            area_def_str = repr(area_def)
            xarray_obj.attrs["area_def_str"] = area_def_str
        # If actual area_definition object, write it out to xarray as str
        elif "area_definition" in xarray_obj.attrs.keys():
            # If area_definition_str was explicitly defined on the area_definition
            # object, use that
            if hasattr(xarray_obj.area_definition, "area_definition_str"):
                # Must pop off the actual area_defintion - does not write to xarray properly
                area_def_str = xarray_obj.area_definition.area_definition_str
                area_def = xarray_obj.attrs.pop("area_definition")
                xarray_obj.attrs["area_definition_str"] = area_def_str
            else:
                # Must pop off the actual area_defintion - does not write to xarray properly
                area_def = xarray_obj.attrs.pop("area_definition")
                area_def_str = repr(area_def)
                xarray_obj.attrs["area_definition_str"] = area_def_str

        # Standard attribute cleaning for proper serialization for xarray.to_netcdf.
        for attr in xarray_obj.attrs.copy().keys():
            self.clean_attr_for_netcdf(
                xarray_obj,
                attr,
                replace_with_geoips_env_vars=replace_attrs_with_geoips_env_vars,
            )
        for varname in xarray_obj.variables.keys():
            orig_var_attrs[varname] = xarray_obj[varname].attrs.copy()
            for attr in xarray_obj[varname].attrs.keys():
                self.clean_attr_for_netcdf(
                    xarray_obj[varname],
                    attr,
                    replace_with_geoips_env_vars=replace_attrs_with_geoips_env_vars,
                )

        # Strings to print to the log statement, not used in any other way.
        # If an attribute is not defined, print 'none'.
        roi_str = "none"
        if "interpolation_radius_of_influence" in xarray_obj.attrs.keys():
            roi_str = xarray_obj.interpolation_radius_of_influence

        sdt_str = "none"
        if "start_datetime" in xarray_obj.attrs.keys():
            sdt_str = xarray_obj.attrs["start_datetime"]

        edt_str = "none"
        if "end_datetime" in xarray_obj.attrs.keys():
            edt_str = xarray_obj.attrs["end_datetime"]

        dp_str = "none"
        if "data_provider" in xarray_obj.attrs.keys():
            dp_str = xarray_obj.attrs["data_provider"]

        LOG.info(
            "Writing xarray obj to file %s, source %s, platform %s, start_dt %s, end_dt %s,"
            " %s %s, %s %s, %s %s",
            ncdf_fname,
            xarray_obj.source_name,
            xarray_obj.platform_name,
            sdt_str,
            edt_str,
            "provider",
            dp_str,
            "roi",
            roi_str,
            "area_def",
            area_def_str,
        )

        from os.path import exists

        if use_compression is True:
            if compression_kwargs is None:
                LOG.info(
                    f"Using default compression_kwargs encoding '{use_compression}'"
                )
                compression_kwargs = {"zlib": True, "complevel": 5}
            else:
                LOG.info("Using argument specified compression_kwargs encoding")
            encoding = {x: compression_kwargs for x in write_variables}
        elif use_compression == "auto_int16":
            LOG.info(f"Automatically generating int16 encoding '{use_compression}'")
            encoding = self.generate_minimal_encoding(
                xarray_obj[write_variables], complevel=7
            )
        else:
            LOG.info(f"No encoding specified '{use_compression}'.")
            encoding = {}
        LOG.info(f"USING ENCODING '{use_compression}':")
        pprint(encoding)
        if to_netcdf_kwargs is None:
            to_netcdf_kwargs = {}
        else:
            LOG.info(f"USING TO_NETCDF_KWARGS: {pprint(to_netcdf_kwargs)}")

        # Only re-write the file if requested.
        if clobber is True or not exists(ncdf_fname):
            LOG.info("WRITING file %s variables %s", ncdf_fname, write_variables)
            xarray_obj[write_variables].to_netcdf(
                ncdf_fname, encoding=encoding, **to_netcdf_kwargs
            )
        else:
            LOG.warning("SKIPPING not outputing file %s, exists", ncdf_fname)

        # Put the original attributes back at both the dataset level and the variable
        # level. We do not want the serializable attributes on the original dataset.
        xarray_obj.attrs = orig_attrs
        for varname in xarray_obj.variables.keys():
            xarray_obj[varname].attrs = orig_var_attrs[varname]

        if output_file_compression_config is not None:
            final_fnames = compress_output(
                ncdf_fname, output_file_compression_config, xarray_obj
            )
        else:
            final_fnames = [ncdf_fname]

        return final_fnames


PLUGIN_CLASS = NetcdfXarrayOutputFormatterPlugin
