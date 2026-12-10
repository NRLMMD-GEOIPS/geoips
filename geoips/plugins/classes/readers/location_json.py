# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Read JSON based lat, lon, and altitude location information.

Returns a single dataset named "JSON" containing floats

* latitude
* longitude
* altitude.

GeoIPS-required metadata attributes set on the dataset:
  source_name, platform_name, data_provider, start_datetime, end_datetime
"""

from geoips.interfaces.class_based.readers import BaseReaderPlugin

import logging
from datetime import datetime, timezone
import json

import xarray as xr

LOG = logging.getLogger(__name__)
source_names = ["location"]


class LocationJsonReaderPlugin(BaseReaderPlugin):
    """Location Json reader plugin class."""

    interface = "readers"
    family = "standard"
    name = "location_json"

    def call(
        self,
        fnames,
        metadata_only=False,
        chans=None,
        area_def=None,
        self_register=False,
    ):
        """Read JSON based lat, lon, and altitude location information.

        Parameters
        ----------
        fnames : list of str
            Full paths to files to read.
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
              "JSON" – full dataset lat/lon/alt
              "METADATA"   – attribute-only view of the first dataset
        """
        xarray_objs = {}
        if len(fnames) > 1:
            raise IOError("Currently only one location file supported")

        for fname in fnames:
            # NOTE if you pass more than one filename into this reader,
            # It will read in every file that is passed in, but it will
            # just end up using the last one in the list for the final
            # xarray.  If we ever want to read in more than one file for
            # some reason, we should probably re-think this.  Or error
            # if more than one file is passed in?  I don't think we want
            # to worry about this right now, but potentially discuss
            # with CIRA at a later date.
            LOG.info("Reading location data file: %s", fname)
            with open(fname, mode="r", encoding="utf-8") as fileobj:
                data = json.load(fileobj)
                # Allow either lat/lon information at the top level,
                # or nested under the "location" entry.
                if isinstance(data.get("location"), dict):
                    data = data["location"]

            for test_var in ["longitude", "long", "lon"]:
                if test_var in data:
                    lon_var = test_var
            for test_var in ["latitude", "lat"]:
                if test_var in data:
                    lat_var = test_var
            for test_var in ["altitude", "alt"]:
                if test_var in data:
                    alt_var = test_var

            # Create an Xarray Dataset
            # We treat lat/lon as coordinates and altitude as the data variable
            ds = xr.Dataset(
                data_vars={
                    "altitude": ([], data[alt_var])  # [] indicates a scalar (0D) value
                },
                coords={"latitude": data[lat_var], "longitude": data[lon_var]},
            )

            # --- GeoIPS-required metadata attributes ----------------------------
            start_dt = datetime.now(timezone.utc)
            ds.attrs["source_name"] = "location"
            ds.attrs["platform_name"] = "location"
            ds.attrs["data_provider"] = "cira"
            ds.attrs["start_datetime"] = start_dt
            ds.attrs["end_datetime"] = start_dt  # instantaneous product

            if metadata_only:
                xarray_objs["JSON"] = ds[[]]
                break
            # If we actually end up reading more than one filename
            # via this reader, we will want to append the filenames
            # to the list.  Since we only actually retain the information
            # from the final filename, ensure the only filename in
            # the list matches the filename that was actually read.
            ds.attrs["source_file_names"] = [fname]

            xarray_objs["JSON"] = ds

        # We are only reading one dataset anyway, which is why taking the
        # first element of all xarray_objs works here.
        xarray_objs["METADATA"] = list(xarray_objs.values())[0][[]]

        return xarray_objs


PLUGIN_CLASS = LocationJsonReaderPlugin
