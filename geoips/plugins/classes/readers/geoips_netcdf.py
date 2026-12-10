# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Read pre-processed GeoIPS-formatted NetCDF data."""

from geoips.interfaces.class_based.readers import BaseReaderPlugin

# Python Standard Libraries
from datetime import datetime
from os.path import basename
from geoips.filenames.base_paths import PATHS as gpaths
import logging

# Third-Party Libraries
import xarray
import os
import zipfile

LOG = logging.getLogger(__name__)


class GeoipsNetcdfReaderPlugin(BaseReaderPlugin):
    """Geoips Netcdf reader plugin class."""

    interface = "readers"
    family = "standard"
    name = "geoips_netcdf"

    source_names = ["any"]

    def call(
        self,
        fnames,
        metadata_only=False,
        chans=None,
        area_def=None,
        self_register=False,
        append=False,
        unzip=False,
        unzip_path=None,
    ):
        """Read preprocessed geoips netcdf output.

        Parameters
        ----------
        fnames : list
            * List of strings, full paths to files
        metadata_only : bool, default=False
            * NOT YET IMPLEMENTED
            * Return before actually reading data if True
        chans : list of str, default=None
            * NOT YET IMPLEMENTED
            * List of desired channels (skip unneeded variables as needed).
            * Include all channels if None.
        area_def : pyresample.AreaDefinition, default=None
            * NOT YET IMPLEMENTED
            * Specify region to read
            * Read all data if None.
        self_register : str or bool, default=False
            * NOT YET IMPLEMENTED
            * register all data to the specified dataset id (as specified in the
              return dictionary keys).
            * Read multiple resolutions of data if False.

        Returns
        -------
        dict of xarray.Datasets
            * dictionary of xarray.Dataset objects with required Variables and
              Attributes.
            * Dictionary keys can be any descriptive dataset ids.

        See Also
        --------
        :ref:`xarray_standards`
            Additional information regarding required attributes and variables
            for GeoIPS-formatted xarray Datasets.
        """
        LOG.info("Reading files %s", fnames)

        xarray_objs = {}
        for fname in fnames:
            if unzip and fname[-3:] == "zip":
                if not unzip_path:
                    unzip_path = gpaths["SCRATCH"]
                with zipfile.ZipFile(fname, "r") as zip_ref:
                    fname = zip_ref.namelist()[0]
                    zip_ref.extractall(unzip_path)
                fname = os.path.join(unzip_path, fname)
                LOG.info("After extracting, reading  %s", fname)
            xarray_objs = self.read_xarray_netcdf(fname, xarray_objs, append=append)

        xarray_objs["METADATA"] = list(xarray_objs.values())[0][[]]

        return xarray_objs

    # This is a static method as geoips.xarray_utils.data:get_vis_ir_bg references this
    # fu
    @staticmethod
    def read_xarray_netcdf(ncdf_fname, xarray_objs, append=False):
        """Read NetCDF file written out using the xarray python package."""
        try:
            xarray_obj = xarray.open_dataset(ncdf_fname)
        except IOError:
            raise IOError
        for attr in xarray_obj.attrs.keys():
            if "datetime" in attr:
                xarray_obj.attrs[attr] = datetime.strptime(xarray_obj.attrs[attr], "%c")
            if attr == "None":
                xarray_obj.attrs[attr] = None
            if attr == "True":
                xarray_obj.attrs[attr] = True
            if attr == "False":
                xarray_obj.attrs[attr] = False
        if not append:
            LOG.info("Not appending.")
            xarray_objs[basename(ncdf_fname)] = xarray_obj
        elif not xarray_objs:
            LOG.info("First of appended datasets.")
            xarray_objs[basename(ncdf_fname)] = xarray_obj
        else:
            LOG.info("Subsequent appended datasets.")
            appended = False
            for keyname, xobj in xarray_objs.items():
                # If they are the same shape, append variables.
                if xobj.dims == xarray_obj.dims:
                    for varname in xarray_obj.variables.keys():
                        xobj[varname] = xarray_obj[varname]
                        appended = True
            # If it didn't match any, add it as its own dataset.
            if not appended:
                xarray_objs[basename(ncdf_fname)] = xarray_obj

        return xarray_objs


PLUGIN_CLASS = GeoipsNetcdfReaderPlugin
