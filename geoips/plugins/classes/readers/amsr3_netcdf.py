# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Read Advanced Microwave Scanning Radiometer (AMSR3) L1b data products."""

# cspell:ignore concated, gosat, jaxa

from geoips.interfaces.class_based.readers import BaseReaderPlugin

# Python Standard Libraries
from glob import glob
import logging
from os.path import basename
from datetime import datetime
import re

# Third-Party Libraries
import pandas as pd
import xarray as xr

# GeoIPS libraries
from geoips.xarray_utils.time import (
    get_min_from_xarray_time,
    get_max_from_xarray_time,
)

LOG = logging.getLogger(__name__)

# varnames values are central freq per chan
varnames = {
    "Tb_Ch06V": (0, "tb0693v"),
    "Tb_Ch06H": (1, "tb0693h"),
    "Tb_Ch07V": (2, "tb0730v"),
    "Tb_Ch07H": (3, "tb0730h"),
    "Tb_Ch10uV": (4, "tb1025v"),
    "Tb_Ch10uH": (5, "tb1025h"),
    "Tb_Ch10V": (6, "tb1065v"),
    "Tb_Ch10H": (7, "tb1065h"),
    "Tb_Ch18V": (8, "tb1870v"),
    "Tb_Ch18H": (9, "tb1870h"),
    "Tb_Ch23V": (10, "tb2380v"),
    "Tb_Ch23H": (11, "tb2380h"),
    "Tb_Ch36V": (12, "tb3642v"),
    "Tb_Ch36H": (13, "tb3642h"),
    "Tb_Ch89AV": (14, "tb8900av"),
    "Tb_Ch89AH": (15, "tb8900ah"),
    "Tb_Ch89BV": (16, "tb8900bv"),
    "Tb_Ch89BH": (17, "tb8900bh"),
    "Tb_Ch165V": (18, "tb1655v"),
    "Tb_Ch183r3V": (19, "tb183r3v"),
    "Tb_Ch183r7V": (20, "tb183r7v"),
}
source_names = ["amsr3"]


class Amsr3NetcdfReaderPlugin(BaseReaderPlugin):
    """Amsr3 Netcdf reader plugin class."""

    interface = "readers"
    family = "standard"
    name = "amsr3_netcdf"

    def read_amsr3_data(self, full_xarray, chans):
        """Read AMSR3 data.

        Input
        -----
        full_xarray: xarray.Dataset
            - Raw unformatted concated xarray
        chans: list, or None
            - User requested channels

        Returns
        -------
        xarrays: dict of xarray.Dataset
            - formatted xarray dataset per channel key
        """
        full_xarray = full_xarray.reset_coords(full_xarray.coords)
        xarrays = {}

        # iterate over requested channels
        req_vars = varnames.keys()
        if isinstance(chans, list):
            # grab relevant keys
            req_vars = [k for k, i in varnames.items() for rc in chans if i[1] == rc]
            # catch for 89a/b
            if "tb8900h" in chans:
                req_vars.extend(["Tb_Ch89AH", "Tb_Ch89BH"])
            if "tb8900v" in chans:
                req_vars.extend(["Tb_Ch89AV", "Tb_Ch89BV"])

        for varname in req_vars:
            # requested channels or all channels
            geo_key = "P" + re.search(
                r"(\d{2,3}([A,B,u]|r\d{1})|\d{2,3})", varname
            ).group(0)
            # generate string like P165, P89A, or P183r7
            LOG.info("Getting geokey {} from varname {}".format(geo_key, varname))
            new_xarray = xr.Dataset()
            # geo values
            new_xarray["longitude"] = full_xarray["Longitude_" + geo_key]
            new_xarray["latitude"] = full_xarray["Latitude_" + geo_key]
            new_xarray["sun_azimuth"] = full_xarray["SunAzimuth_" + geo_key]
            new_xarray["sun_ele"] = full_xarray["SunElevation_" + geo_key]
            new_xarray["earth_azi"] = full_xarray["EarthAzimuth_" + geo_key]
            new_xarray["earth_inc"] = full_xarray["EarthIncidence_" + geo_key]
            # other values
            new_xarray["land_area_percent"] = full_xarray["LandAreaPercent_" + geo_key]
            new_xarray["qa_flag"] = full_xarray[varname + "_Quality"]
            # setup time array
            sc_utc = full_xarray["ScanTimeUTC"].data
            df = pd.DataFrame(
                {
                    "year": sc_utc[:, 0],
                    "month": sc_utc[:, 1],
                    "day": sc_utc[:, 2],
                    "hour": sc_utc[:, 3],
                    "minute": sc_utc[:, 4],
                    "second": sc_utc[:, 5],
                    "millisecond": sc_utc[:, 6],
                }
            )
            dt_frame = pd.to_datetime(df).to_numpy()
            # commit time,reshape dims
            dim_names = full_xarray[varname].dims
            dim_shapes = full_xarray[varname].shape
            # time is flat, reshape for geoips sectoring conformity
            new_xarray["obs_time"] = (
                ("time", dim_names[1]),
                dt_frame.repeat(dim_shapes[1]).reshape(*dim_shapes),
            )

            # commit the BT (data)
            new_xarray[varnames[varname][1]] = full_xarray[varname]

            xarrays[varname] = new_xarray.rename({"time": "utc_time"})

        # 89 GHz is interleaved as A/B
        # combined
        if "Tb_Ch89AV" in req_vars:
            xarrays["Tb_Ch89V"] = xr.concat(
                [
                    xarrays["Tb_Ch89AV"].rename(
                        {"OBS_P89A": "OBS_P89", "tb8900av": "tb8900v"}
                    ),
                    xarrays["Tb_Ch89BV"].rename(
                        {"OBS_P89B": "OBS_P89", "tb8900bv": "tb8900v"}
                    ),
                ],
                dim="OBS_P89",
            )
            xarrays.pop("Tb_Ch89AV")
            xarrays.pop("Tb_Ch89BV")

        if "Tb_Ch89AH" in req_vars:
            xarrays["Tb_Ch89H"] = xr.concat(
                [
                    xarrays["Tb_Ch89AH"].rename(
                        {"OBS_P89A": "OBS_P89", "tb8900ah": "tb8900h"}
                    ),
                    xarrays["Tb_Ch89BH"].rename(
                        {"OBS_P89B": "OBS_P89", "tb8900bh": "tb8900h"}
                    ),
                ],
                dim="OBS_P89",
            )
            xarrays.pop("Tb_Ch89AH")
            xarrays.pop("Tb_Ch89BH")
        return xarrays

    def call(
        self,
        fnames,
        metadata_only=False,
        chans=None,
        area_def=None,
        self_register=False,
        test_arg="AMSR3 Default Test Arg",
    ):
        """
        Read AMSR3 L1B netcdf data products.

        Parameters
        ----------
        fnames : list
            * List of strings, full paths to files
        metadata_only : bool, default=False
            * Return before actually reading data if True
        chans : list of str, default=None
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
        LOG.debug("AMSR3 reader test_arg: %s", test_arg)

        proc_level_types = set(basename(i).split("_")[2][1:3] for i in fnames)
        if len(proc_level_types) > 1:
            raise TypeError("Multiple L1 data formats given as input files.")

        # brutal for metadata only, workaround?
        full_xarrays = [xr.open_dataset(str(x)) for x in fnames]
        full_xarray = xr.concat(full_xarrays, dim="time")

        # setup metadata
        full_xarray.attrs["data_provider"] = "jaxa"
        full_xarray.attrs["source_file_names"] = list(map(basename, fnames))
        full_xarray.attrs["source_name"] = "amsr3"
        full_xarray.attrs["platform_name"] = "gosat-gw"
        full_xarray.attrs["interpolation_radius_of_influence"] = 10000
        if "creator_name" in full_xarray.attrs and "NOAA" in full_xarray.creator_name:
            full_xarray.attrs["data_provider"] = "star"
        full_xarray.attrs["minimum_coverage"] = 20

        full_xarray.attrs["start_datetime"] = datetime.strptime(
            full_xarray.attrs["time_coverage_start"][0:19], "%Y-%m-%dT%H:%M:%S"
        )
        full_xarray.attrs["end_datetime"] = datetime.strptime(
            full_xarray.attrs["time_coverage_end"][0:19], "%Y-%m-%dT%H:%M:%S"
        )
        LOG.info("metadata_only requested, returning without reading data")
        attrs_xarray = xr.Dataset(attrs=full_xarray.attrs)

        if metadata_only is True:
            return {"METADATA": attrs_xarray}

        # Read data
        final_xarrays = self.read_amsr3_data(full_xarray, chans)

        for dsname, curr_xarray in final_xarrays.items():
            LOG.info("Setting standard metadata")

            curr_xarray.attrs["start_datetime"] = get_min_from_xarray_time(
                curr_xarray, "time"
            )
            curr_xarray.attrs["end_datetime"] = get_max_from_xarray_time(
                curr_xarray, "time"
            )
            curr_xarray.attrs |= full_xarray.attrs
        final_xarrays["METADATA"] = attrs_xarray

        return final_xarrays

    def get_test_files(self, test_data_dir):
        """Generate test files for unit testing reader."""
        filepath = test_data_dir + "/test_data_amsr3/data/*.nc"
        filelist = glob(filepath)
        tmp_xr = self.call(filelist)

        return tmp_xr

    def get_test_parameters(self):
        """Generate a data key for unit testing."""
        return [{"data_key": "Tb_FOV10Ch10H_P89o", "data_var": "tb10h"}]


PLUGIN_CLASS = Amsr3NetcdfReaderPlugin
