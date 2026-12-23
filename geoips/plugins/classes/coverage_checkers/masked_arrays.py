# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Coverage check routine for masked arrays."""

from geoips.interfaces.class_based.coverage_checkers import BaseCoverageCheckerPlugin

# Python Standard Libraries
import logging

# GeoIPS imports
from geoips.data_manipulations.info import percent_unmasked

LOG = logging.getLogger(__name__)


class MaskedArrayCoverageCheckerPlugin(BaseCoverageCheckerPlugin):
    """Masked Array Coverage checker plugin class."""

    interface = "coverage_checkers"
    family = "standard"
    name = "masked_arrays"

    def call(
        self,
        xarray_obj,
        variable_name,
        area_def=None,
    ):
        """Coverage check routine for xarray objects with masked projected arrays.

        Parameters
        ----------
        xarray_obj : xarray.Dataset
            xarray object containing variable "variable_name"
        variable_name : str
            variable name to check percent unmasked

        Returns
        -------
        float
            Percent coverage of variable_name
        """
        # To provide support for native dictionaries of
        # xarrays, if xarray_obj is a dictionary, loop
        # through all datasets until finding the requested
        # variable name.  This should not impact any existing
        # functionality, as no existing algorithms would produce
        # a dictionary of xarrays.
        if isinstance(xarray_obj, dict):
            for dsname in xarray_obj.keys():
                if variable_name in xarray_obj[dsname].variables.keys():
                    LOG.info("USING %s:%s for coverage", dsname, variable_name)
                    return percent_unmasked(
                        xarray_obj[dsname][variable_name].to_masked_array()
                    )

        if variable_name not in xarray_obj:
            raise KeyError(
                f"Variable {variable_name} did not exist. Can not calculate coverage."
            )
        return percent_unmasked(xarray_obj[variable_name].to_masked_array())


PLUGIN_CLASS = MaskedArrayCoverageCheckerPlugin
