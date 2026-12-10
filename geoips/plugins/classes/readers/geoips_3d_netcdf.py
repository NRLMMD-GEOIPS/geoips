# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Read GEO-stitch 3D cloud NetCDF files.

The GEO-stitch product (ShortName: GEO_RING_STITCH_3D_CLOUD_FIELD) blends
cloud retrievals from GOES, Himawari, and Meteosat into a global 3-D cloud field.

GeoIPS-required metadata attributes set on the dataset:

  source_name, platform_name, data_provider, start_datetime, end_datetime

GeoIPS-optional metadata attributes set on the dataset:

    source_file_names
"""  # noqa: E501

from geoips.interfaces.class_based.readers import BaseReaderPlugin

import logging
from datetime import datetime
from geoips.filenames.base_paths import PATHS as gpaths

import numpy as np
import xarray as xr
import os
import zipfile

LOG = logging.getLogger(__name__)


class Geoips3DNetcdfReaderPlugin(BaseReaderPlugin):
    """Geoips3 D Netcdf reader plugin class."""

    interface = "readers"
    family = "standard"
    name = "geoips_3d_netcdf"

    def call(
        self,
        fnames,
        metadata_only=False,
        chans=None,
        area_def=None,
        self_register=False,
        unzip=False,
        unzip_path=None,
    ):
        """Read a GEO-stitch 3D cloud NetCDF file.

        Parameters
        ----------
        fnames : list of str
            Full paths to GEO-stitch NetCDF files to read.
        metadata_only : bool, default False
            If True, return only the METADATA dataset (no data variables loaded).
        chans : list of str or None
            Unused; included for API compatibility.
        area_def : pyresample.AreaDefinition or None
            Unused; included for API compatibility.
        self_register : bool or str, default False
            Unused; included for API compatibility.

        Returns
        -------
        dict of xarray.Dataset
            Keys:
              "GEO_STITCH" – full dataset with cloud variables + lat/lon
              "METADATA"   – attribute-only view of the first dataset
        """
        xarray_objs = {}

        for fname in fnames:
            # NOTE if you pass more than one filename into this reader,
            # It will read in every file that is passed in, but it will
            # just end up using the last one in the list for the final
            # xarray.  If we ever want to read in more than one file for
            # some reason, we should probably re-think this.  Or error
            # if more than one file is passed in?  I don't think we want
            # to worry about this right now, but potentially discuss
            # at a later date.
            LOG.info("Reading GEO-stitch cloud file: %s", fname)

            if unzip and fname[-3:] == "zip":
                # unzip the file to cache dir
                if not unzip_path:
                    unzip_path = gpaths["SCRATCH"]
                with zipfile.ZipFile(fname, "r") as zip_ref:
                    fname = zip_ref.namelist()[0]
                    zip_ref.extractall(unzip_path)
                fname = os.path.join(unzip_path, fname)
                LOG.info("After extracting, reading  %s", fname)
            ds = xr.open_dataset(fname)
            # from geoips.geoips_utils import safe_embed; safe_embed()
            ds_timestamp = ds.attrs.get("Sensor_DateTime_Start_UTC")
            # --- GeoIPS-required metadata attributes ----------------------------
            _DATETIME_FMT = "%Y%m%dT%H%MZ"
            start_dt = self._parse_datetime(ds_timestamp, _DATETIME_FMT)

            ds.attrs["source_name"] = "stitch"
            ds.attrs["platform_name"] = "geo"
            ds.attrs["data_provider"] = "cira"
            ds.attrs["start_datetime"] = start_dt
            ds.attrs["end_datetime"] = start_dt  # instantaneous product

            # Temporarily disable metadata_only, causing all xarray_objs to have lat/lon
            # if metadata_only:
            #     xarray_objs["GEO_STITCH"] = ds[[]]
            #     break

            # --- Add 2-D latitude / longitude for area_def inference -----------
            # The file stores 1-D lat/lon coordinates. Build a surface 2-D grid
            # (altitude index 0) so that GeoIPS can construct a pyresample
            # area_def via self_register.
            try:
                lat_temp = ds["lat"].values  # (y,)
                lon_temp = ds["lon"].values  # (x,)
            # long name format with 2d arrays
            except KeyError:
                lat_temp = ds["latitude"].values  # (y, x)
                lon_temp = ds["longitude"].values  # (x, x)
            if len(lat_temp.shape) == 2:
                lat2d = lat_temp
                lon2d = lon_temp
                lat1d = lat_temp[:, 0]
                lon1d = lon_temp[0, :]
                ds["lat"] = xr.DataArray(
                    lat1d.astype(np.float32),
                    dims=["lat"],
                    attrs={"units": "degrees_north"},
                )
                ds["lon"] = xr.DataArray(
                    lon1d.astype(np.float32),
                    dims=["lon"],
                    attrs={"units": "degrees_east"},
                )
            elif len(lat_temp.shape) == 1:
                lon2d, lat2d = np.meshgrid(lon_temp, lat_temp)  # each (y, x)
            else:
                raise ValueError("lat/lon data has invalid shape")

            ds["latitude"] = xr.DataArray(
                lat2d.astype(np.float32),
                dims=["lat", "lon"],
                attrs={"units": "degrees_north"},
            )
            ds["longitude"] = xr.DataArray(
                lon2d.astype(np.float32),
                dims=["lat", "lon"],
                attrs={"units": "degrees_east"},
            )

            # If we actually end up reading more than one filename
            # via this reader, we will want to append the filenames
            # to the list.  Since we only actually retain the information
            # from the final filename, ensure the only filename in
            # the list matches the filename that was actually read.
            ds.attrs["source_file_names"] = [fname]

            # GeoIPS expects lat/lon/alt coordinates, interpolators and coverage checkers
            # currently fail due to incorrect ordering.
            xarray_objs["GEO_STITCH"] = ds.transpose("lat", "lon", "altitude", ...)

        # We are only reading one dataset anyway, which is why taking the
        # first element of all xarray_objs works here.
        xarray_objs["METADATA"] = list(xarray_objs.values())[0][[]]
        return xarray_objs

    def _parse_datetime(self, dt_str, datetime_format):
        """Parse Sensor_DateTime_Start_UTC string into a datetime object."""
        try:
            return datetime.strptime(dt_str, datetime_format)
        except (ValueError, TypeError):
            LOG.warning(
                "Could not parse datetime '%s'; defaulting to datetime.utcnow()",
                dt_str,
            )
            return datetime.utcnow()


PLUGIN_CLASS = Geoips3DNetcdfReaderPlugin
