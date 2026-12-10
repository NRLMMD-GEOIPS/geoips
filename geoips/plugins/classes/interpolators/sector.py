# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Geoips plugin for driving data sectoring."""

from geoips.interfaces.class_based.interpolators import BaseInterpolatorPlugin

import logging

from geoips.xarray_utils.data import sector_xarray_spatial

LOG = logging.getLogger(__name__)


class SectorInterpolatorPlugin(BaseInterpolatorPlugin):
    """Sector interpolator plugin class."""

    interface = "interpolators"
    family = "2d"
    name = "sector"

    def call(
        self, area_def, input_xarray, output_xarray, varlist, array_num=None, **kwargs
    ):
        """Sector data GeoIPS plugin."""
        LOG.info("Sectoring dataset")
        varlist += ["latitude", "longitude"]
        output_xarray = sector_xarray_spatial(
            input_xarray, area_def, varlist, lon_pad=0, lat_pad=0, drop=True
        )

        output_xarray.attrs["registered_dataset"] = False
        output_xarray.attrs["sectored_dataset"] = True
        output_xarray.attrs["area_definition"] = area_def
        return output_xarray


PLUGIN_CLASS = SectorInterpolatorPlugin
