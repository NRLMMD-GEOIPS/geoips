# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Read Advanced Microwave Scanning Radiometer (AMSR3) L1R data products."""

# cspell:ignore FOVXX, MTIFs, dtstrs, gosat, hiqf, satazm, xars, xlatedvarname

from geoips.interfaces.class_based.readers import BaseReaderPlugin

# Python Standard Libraries
from glob import glob
import logging
from os.path import basename
import re

# Third-Party Libraries
import numpy
import pandas
import xarray

LOG = logging.getLogger(__name__)

varnames = {
    "Tb_FOV06Ch06H_P89o": "tb6h",
    "Tb_FOV06Ch06V_P89o": "tb6v",
    "Tb_FOV06Ch07H_P89o": "tb7h",
    "Tb_FOV06Ch07V_P89o": "tb7v",
    "Tb_FOV10Ch10H_P89o": "tb10h",
    "Tb_FOV10Ch10V_P89o": "tb10v",
    "Tb_FOV10Ch10uH_P89o": "tb10uh",
    "Tb_FOV10Ch10uV_P89o": "tb10uv",
    "Tb_FOV23Ch18H_P89o": "tb18h",
    "Tb_FOV23Ch18V_P89o": "tb18v",
    "Tb_FOV23Ch23H_P89o": "tb23h",
    "Tb_FOV23Ch23V_P89o": "tb23v",
    "Tb_FOV36Ch36H_P89o": "tb36h",
    "Tb_FOV36Ch36V_P89o": "tb36v",
    # COM1 - Odds are good these are in the L1H file and
    # may have some different formatting. Will update
    # when L1H standards are available
    # "Brightness_Temperature_89_GHz_AH": "tb89hA",
    # "Brightness_Temperature_89_GHz_AV": "tb89vA",
    # "Brightness_Temperature_89_GHz_BH": "tb89hB",
    # "Brightness_Temperature_89_GHz_BV": "tb89hB",
}
land_num = {"06": 0, "07": 1, "10": 2, "18": 3, "23": 4, "36": 5, "89A": 0, "89B": 1}
land_var = {
    "06": "LandAreaPercent_FOV06_P89o",
    "07": "LandAreaPercent_FOV06_P89o",
    "10": "LandAreaPercent_FOV10_P89o",
    "18": "LandAreaPercent_FOV23_P89o",
    "23": "LandAreaPercent_FOV23_P89o",
    "36": "LandAreaPercent_FOV36_P89o",
    # See COM1
    # "89A": "Land_Ocean_Flag_89",
    # "89B": "Land_Ocean_Flag_89",
}
chan_nums = {
    "Tb_FOV06Ch06H_P89o": 1,
    "Tb_FOV06Ch06V_P89o": 2,
    "Tb_FOV06Ch07H_P89o": 3,
    "Tb_FOV06Ch07V_P89o": 4,
    "Tb_FOV10Ch10H_P89o": 5,
    "Tb_FOV10Ch10V_P89o": 6,
    "Tb_FOV10Ch10uH_P89o": 7,
    "Tb_FOV10Ch10uV_P89o": 8,
    "Tb_FOV23Ch18H_P89o": 9,
    "Tb_FOV23Ch18V_P89o": 10,
    "Tb_FOV23Ch23H_P89o": 11,
    "Tb_FOV23Ch23V_P89o": 12,
    "Tb_FOV36Ch36H_P89o": 13,
    "Tb_FOV36Ch36V_P89o": 14,
    # See COM1
    #    "Brightness_Temperature_89_GHz_AV": 15,
    #    "Brightness_Temperature_89_GHz_AH": 16,
    #    "Brightness_Temperature_89_GHz_BV": 17,
    #    "Brightness_Temperature_89_GHz_BH": 18,
}
source_names = ["amsr3"]


class Amsr3L1RNetcdfReaderPlugin(BaseReaderPlugin):
    """Amsr3 L1 R Netcdf reader plugin class."""

    interface = "readers"
    family = "standard"
    name = "amsr3_l1r_netcdf"

    def read_amsr3_mbt(self, full_xarray, varname, time_array=None):
        """
        Reformat amsr3 xarray object appropriately.

        * variables: latitude, longitude, time,
          brightness temperature variables
        * attributes: source_name, platform_name, data_provider,
          interpolation_radius_of_influence
        """
        LOG.info("Reading AMSR data %s", varname)
        sub_xarray = xarray.Dataset()
        sub_xarray.attrs = full_xarray.attrs.copy()
        # Set attributes appropriately

        # Set lat/lons appropriately
        # COM2 - WILL WE NEED LOGIC FOR L1H?
        sub_xarray["latitude"] = full_xarray["Latitude_P89o"]
        sub_xarray["longitude"] = full_xarray["Longitude_P89o"]
        sub_xarray[varnames[varname]] = full_xarray[varname]
        sub_xarray[varnames[varname]].attrs["channel_number"] = chan_nums[varname]
        sub_xarray.set_coords(["latitude", "longitude"])

        # L1R format guidelines
        # https://www.eorc.jaxa.jp/AMSR/resources
        # /pdf_amsr3/FTZ-250042NC_AMSR3_Level1R_Product_Format_Manual.pdf
        # https://www.eorc.jaxa.jp/AMSR/resources/index_en.html#format
        # L1H: N/A as of 19-DEC-2025

        # MTIFs need to be "prettier" for PMW products, so 2km resolution for all channels
        # sub_xarray.attrs['sample_distance_km'] = 3.0
        sub_xarray.attrs["sample_distance_km"] = 2.0
        sub_xarray.attrs["interpolation_radius_of_influence"] = 10000

        # COM2
        for dim in sub_xarray.sizes.keys():
            if "low_rez" in dim:
                # MTIFs need to be "prettier" for PMW products, so 2km resolution for all
                # channels. sub_xarray.attrs['sample_distance_km'] = 7.0
                sub_xarray.attrs["sample_distance_km"] = 2.0
                sub_xarray.attrs["interpolation_radius_of_influence"] = 20000

        # Create mapping for FOVXX
        # See COM2
        chanstr = re.search(r"Ch(.*?)(H|V)", varname).group(1)

        # See dictionaries above for appropriate land mask array locations for each variable
        full_xarray["LandMask"] = xarray.DataArray(
            # See COM2
            full_xarray[land_var[chanstr]].to_masked_array()[:, :],
            coords=full_xarray[varname].coords,
        )

        if time_array is None:

            # Set time appropriately
            dtstrs = []
            LOG.info(
                "Reading scan_times, for dims %s", sub_xarray[varnames[varname]].dims
            )
            for scan_time in full_xarray["ScanTimeUTC"]:
                dtstrs += [
                    "{0:04.0f}{1:02.0f}{2:02.0f}T{3:02.0f}{4:02.0f}{5:02.0f}".format(
                        *tuple([xx for xx in scan_time.values])
                    )
                ]
            # Have to set it on the actual xarray so it becomes a xarray format time series
            # (otherwise if you set it directly to ts, it is a pandas format time series,
            # and expand_dims doesn't exist).
            curr_time_array = pandas.to_datetime(
                dtstrs, format="%Y%m%dT%H%M%S", errors="coerce"
            ).tolist()
            LOG.info("    Setting list of times")
            tss = [
                curr_time_array
                for ii in range(0, sub_xarray[varnames[varname]].shape[1])
            ]
            LOG.info("    Setting time DataArray")

            sub_xarray["time"] = xarray.DataArray(
                data=numpy.array(tss).transpose(),
                coords=full_xarray[varname].coords,
                name="time",
            )
            sub_xarray = sub_xarray.set_coords(["time"])
        else:
            LOG.info(
                "Using existing scan_times for dims %s",
                sub_xarray[varnames[varname]].dims,
            )
            sub_xarray["time"] = time_array
        from geoips.xarray_utils.time import (
            get_min_from_xarray_time,
            get_max_from_xarray_time,
        )

        sub_xarray.attrs["start_datetime"] = get_min_from_xarray_time(
            sub_xarray, "time"
        )
        sub_xarray.attrs["end_datetime"] = get_max_from_xarray_time(sub_xarray, "time")
        return sub_xarray

    def read_amsr3_data(self, full_xarray, chans):
        """Read non-amsr3_OCEAN data."""
        full_xarray = full_xarray.reset_coords(full_xarray.coords)

        sunzen = 90 - full_xarray.SunElevation_P89o
        satzen = full_xarray.EarthIncidence_P89o
        satazm = full_xarray.EarthAzimuth_P89o
        # See COM2
        # sunglint_flag = full_xarray.Sun_Glint_Flag
        # sensor_scan_angle = full_xarray.Scan_Angle
        xarrays = {}
        # Every single channel has a different set of Lat/Lons!
        for varname in full_xarray.variables:
            try:  # Translate into varname
                xlatedvarname = varnames[varname]
            except KeyError:  # Unused variable
                xlatedvarname = "NULL"
                LOG.debug("Variable %s is not in varnames dictionary", varname)
            if chans is not None and xlatedvarname not in chans:
                LOG.info("SKIPPING: Variable %s not requested in %s", varname, chans)
                continue
            if "Tb" in varname and "Quality" not in varname:
                usetime = None
                for xra in list(xarrays.values()):
                    if xra.time.dims == full_xarray[varname].dims:
                        usetime = xra.time
                new_xarray = self.read_amsr3_mbt(full_xarray, varname, usetime)
                # if sunzen.dims == tuple(new_xarray.dims):
                new_xarray["satellite_azimuth_angle"] = satazm
                new_xarray["satellite_zenith_angle"] = satzen
                new_xarray["solar_zenith_angle"] = sunzen
                new_xarray["QualityFlag"] = full_xarray[varname + "_Quality"]
                # new_xarray["SunGlintFlag"] = sunglint_flag
                # new_xarray["sensor_scan_angle"] = sensor_scan_angle
                # elif hiqf.dims == tuple(new_xarray.dims):
                #    new_xarray["QualityFlag"] = hiqf
                xarrays[varname] = new_xarray
            else:
                LOG.info("SKIPPING variable %s", varname)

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
        Read AMSR3 netcdf data products.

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
        ingested = []
        for fname in fnames:
            # full_xarray = xarray.open_dataset(str(fname))
            full_xarrays = [xarray.open_dataset(str(x)) for x in fnames]
            full_xarray = xarray.concat(full_xarrays, dim="time")
            full_xarray.attrs["data_provider"] = "unknown"
            full_xarray.attrs["source_file_names"] = [basename(fname)]
            full_xarray.attrs["source_name"] = "amsr3"
            full_xarray.attrs["platform_name"] = "gosat-gw"
            full_xarray.attrs["interpolation_radius_of_influence"] = 10000
            if (
                "creator_name" in full_xarray.attrs
                and "NOAA" in full_xarray.creator_name
            ):
                full_xarray.attrs["data_provider"] = "star"
            full_xarray.attrs["minimum_coverage"] = 20
            LOG.info("Read data from %s", fname)
            if metadata_only is True:
                from datetime import datetime

                full_xarray.attrs["start_datetime"] = datetime.strptime(
                    full_xarray.attrs["time_coverage_start"][0:19], "%Y-%m-%dT%H:%M:%S"
                )
                full_xarray.attrs["end_datetime"] = datetime.strptime(
                    full_xarray.attrs["time_coverage_end"][0:19], "%Y-%m-%dT%H:%M:%S"
                )
                LOG.info("metadata_only requested, returning without readind data")
                return {"METADATA": full_xarray}

            # Read data
            xarrays = self.read_amsr3_data(full_xarray, chans)

            ingested.append(xarrays)

        # Merge all datasets together:
        final_xarrays = {}
        for xr_key in xarrays.keys():
            xars = [xar[xr_key] for xar in ingested]
            final_xarrays[xr_key] = xarray.concat(xars, dim="time")

        for dsname, curr_xarray in final_xarrays.items():
            LOG.info("Setting standard metadata")
            from geoips.xarray_utils.time import (
                get_min_from_xarray_time,
                get_max_from_xarray_time,
            )

            curr_xarray.attrs["start_datetime"] = get_min_from_xarray_time(
                curr_xarray, "time"
            )
            curr_xarray.attrs["end_datetime"] = get_max_from_xarray_time(
                curr_xarray, "time"
            )
        final_xarrays["METADATA"] = list(final_xarrays.values())[0][[]]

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


PLUGIN_CLASS = Amsr3L1RNetcdfReaderPlugin
