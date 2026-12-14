# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Geoips style NetCDF output format."""

# 1.19 wrote through netcdf_xarray; the base class copy lacks its kwargs (#1521)
from geoips.plugins.classes.output_formatters.netcdf_xarray import (
    NetcdfXarrayOutputFormatterPlugin,
)

import logging

LOG = logging.getLogger(__name__)


class NetcdfGeoipOutputFormatterPlugin(NetcdfXarrayOutputFormatterPlugin):
    """Netcdf Geoip Output formatter plugin class."""

    interface = "output_formatters"
    family = "xarray_data"
    name = "netcdf_geoips"

    def call(
        self,
        xarray_obj,
        product_names,
        output_fnames,
        clobber=True,
        use_compression=True,
        compression_kwargs=None,
        to_netcdf_kwargs=None,
        replace_attrs_with_geoips_env_vars=False,
        output_file_compression_config=None,
    ):
        """Write GeoIPS style NetCDF to disk."""
        import xarray

        prod_xarray = xarray.Dataset()

        from geoips.geoips_utils import copy_standard_metadata

        copy_standard_metadata(xarray_obj, prod_xarray)
        for product_name in product_names:
            prod_xarray[product_name] = xarray_obj[product_name]
        # OBP carries lat/lon as coords; write them as data variables like SSP does.
        prod_xarray = prod_xarray.reset_coords()

        final_outputs = []
        for ncdf_fname in output_fnames:
            final_outputs += self.write_xarray_netcdf(
                prod_xarray,
                ncdf_fname,
                clobber=clobber,
                use_compression=use_compression,
                compression_kwargs=compression_kwargs,
                to_netcdf_kwargs=to_netcdf_kwargs,
                replace_attrs_with_geoips_env_vars=replace_attrs_with_geoips_env_vars,
            )
        return final_outputs


PLUGIN_CLASS = NetcdfGeoipOutputFormatterPlugin
