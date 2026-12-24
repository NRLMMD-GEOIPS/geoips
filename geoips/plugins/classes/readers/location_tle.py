# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Read TLE based lat, lon, and altitude location information for requested platforms.

Read two line element file containing satellite ephemeris information, and return
a dictionary of xarray datasets with each dataset named "PLATFORM_NAME"
based on the requested satellite, containing floats

* latitude
* longitude
* altitude.

GeoIPS-required metadata attributes set on each dataset:
  source_name, platform_name, data_provider, start_datetime, end_datetime
"""

# cspell:ignore celestrak, opass, pyorbital

from geoips.interfaces.class_based.readers import BaseReaderPlugin

import logging
from datetime import timedelta
import re
import xarray as xr
from geoips.sector_utils.overpass_predictor import predict_overpass_area_def
from geoips.interfaces import sectors

LOG = logging.getLogger(__name__)
source_names = ["location"]


class LocationTleReaderPlugin(BaseReaderPlugin):
    """Location TLE reader plugin class."""

    interface = "readers"
    family = "standard"
    name = "location_tle"

    def call(
        self,
        fnames,
        metadata_only=False,
        chans=None,
        area_def=None,
        self_register=False,
        platform_names=None,
        sector_name=None,
        actual_datetime=None,
    ):
        """Read TLE based lat, lon, and altitude location information.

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
        platform_names : list[str] or None, default None
            Requested platform names to read from TLE.  String must match
            platform name in TLE file. Each lat/lon/alt is stored in a separate dataset
            named PLATFORM_NAME
        sector_name : str, default datetime.now()
            Requested sector to use to determine when the satellite is "in view". We will
            return the first time after "start_datetime" that the satellite is above this
            sector.
        start_datetime: str, datetime, default datetime.now()
            Requested start time. Can be datetime object or ISO datetime string
            This specifies the start time for looking for overpasses - the first overpass
            found after this time will be returned.

        Returns
        -------
        dict of xarray.Dataset
            Keys:

              * "PLATFORM_NAME_1" – full dataset lat/lon/alt for 1st requested platform
              * "PLATFORM_NAME_2" – full dataset lat/lon/alt for 2nd requested platform
              * "PLATFORM_NAME_N" – full dataset lat/lon/alt for Nth requested platform
              * "METADATA"   – attribute-only view of the first dataset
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
            # Use pyorbital here instead of json.load..
            # pyorbital doesn't work for goes
            # orb = Orbital(platform_name,fname)
            # orb_lla = orb.get_lonlatalt(start_dt) # instantaneous product
            LOG.info("Platform Names: %s", platform_names)
            LOG.info("Sector Name: %s", sector_name)
            sector_plugin = sectors.get_plugin(sector_name)
            # Specifically return ONLY the single overpass for each satellite that has
            # exact coverage at actual_datetime. Do not pass end_datetime, because we just
            # want the next single overpass with coverage.
            overpasses = predict_overpass_area_def(
                fname,
                sector_plugin.area_definition,
                platform_names,
                start_datetime=actual_datetime - timedelta(minutes=30),
                actual_datetime=actual_datetime,
                end_datetime=None,
            )
            ##############################################################################
            # ### For reference, information included for polar orbiter overpasses.
            # ### If additional information is needed from predict_overpass_area_def, you
            # ### can update the geoips overpass_predictor.py utility. Don't remove or
            # ### rename existing fields, but you can add additional fields.
            ##############################################################################
            # {'check datetime': datetime.datetime(2025, 11, 16, 12, 0),
            #  'sunrise': datetime.datetime(2025, 11, 16, 16, 40, 1, 210150),
            #  'sunset': datetime.datetime(2025, 11, 17, 3, 46, 51, 345053),
            #  'moon phase': 12.445600509643555,
            #  'rise time': datetime.datetime(2025, 11, 16, 13, 9),
            #  'max altitude time': datetime.datetime(2025, 11, 16, 13, 16),
            #  'max altitude': 829411.5,
            #  'set time': datetime.datetime(2025, 11, 16, 13, 22),
            #  'is daytime': False,
            #  'is geostationary': False,
            #  'sublon': -173.37972121251642,
            #  'sublat': 25.940775014857874,
            #  'closest pass approach (km)': 1872.71318708397,
            ##############################################################################
            # ### I just added these explicitly named fields to identify the satellite
            # ### lat/lon/alt/date specifically at the rise/max/set of the overpass,
            # ### and the "observer" lat/lon/alt/date.  I also added the "satellite path"
            # ### list of lat/lon/alt/dates, which are satellite lat/lon/alts calculated
            # ### at a number of specified times between the rise and set time. For now,
            # ### we will just use the max lat/lon/alt/date, and maybe expand / generalize
            # ### later if we have time.
            #  'observer lon': -157.13380337208253,
            #  'observer lat': 20.327511421427328,
            #  'observer date': datetime.datetime(2025, 11, 16, 12, 0),
            #  'observer elev': 0.0,
            #  'satellite date at max': datetime.datetime(2025, 11, 16, 13, 16),
            #  'satellite elev at max': 829411.5,
            #  'satellite sublon at max': -173.37972121251642,
            #  'satellite sublat at max': 25.940775014857874,
            #  'satellite date at rise': datetime.datetime(2025, 11, 16, 13, 9),
            #  'satellite elev at rise': 833570.625,
            #  'satellite sublon at rise': -165.23500749522134,
            #  'satellite sublat at rise': 50.317347917323616,
            #  'satellite date at set': datetime.datetime(2025, 11, 16, 13, 22),
            #  'satellite elev at set': 829391.25,
            #  'satellite sublon at set': -178.4144858761646,
            #  'satellite sublat at set': 4.912894025174465,
            #  'satellite path': [{'satellite date': datetime.datetime(2025, 11, 16, 13, 10, 18),  # noqa: E501
            #    'satellite sublat': 45.81927902808753,
            #    'satellite sublon': -167.13720151869157,
            #    'satellite elev': 832647.0},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 11, 36),
            #    'satellite sublat': 41.303277477185574,
            #    'satellite sublon': -168.80259288363743,
            #    'satellite elev': 831755.0},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 12, 54),
            #    'satellite sublat': 36.77431564233352,
            #    'satellite sublon': -170.29366416058625,
            #    'satellite elev': 830928.5},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 14, 12),
            #    'satellite sublat': 32.23586325962973,
            #    'satellite sublon': -171.6541148998477,
            #    'satellite elev': 830200.3125},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 15, 30),
            #    'satellite sublat': 27.690449206614407,
            #    'satellite sublon': -172.91565083954907,
            #    'satellite elev': 829601.375},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 16, 48),
            #    'satellite sublat': 23.139962030593058,
            #    'satellite sublon': -174.10198639648857,
            #    'satellite elev': 829159.8125},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 18, 6),
            #    'satellite sublat': 18.58587534487911,
            #    'satellite sublon': -175.2314947795336,
            #    'satellite elev': 828900.25},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 19, 24),
            #    'satellite sublat': 14.02936821087804,
            #    'satellite sublon': -176.3188882161563,
            #    'satellite elev': 828842.9375},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 20, 42),
            #    'satellite sublat': 9.471424175830329,
            #    'satellite sublon': -177.37637908459268,
            #    'satellite elev': 829003.3125},
            #   {'satellite date': datetime.datetime(2025, 11, 16, 13, 22),
            #    'satellite sublat': 4.912894025174465,
            #    'satellite sublon': -178.4144858761646,
            #    'satellite elev': 829391.25}]}
            # Get just the single overpass.  predict_overpass_area_def returns a dictionary
            # with top level key the platform name, and second level key the
            # platform_sector_datetime, we know there will only be one, so just take the
            # first.
            min_datetime = None
            max_datetime = None
            for platform_name in overpasses.keys():
                platform_name = re.sub(r" \(.*?\)", "", platform_name)
                opass = next(iter(overpasses[platform_name].values()))

                # For now, just take specifically the satellite location when it is directly
                # overhead. We are probably going to want to use the full "satellite path"
                # at some point, but for now just the one...
                data = {
                    "latitude": opass["satellite sublat at max"],
                    "longitude": opass["satellite sublon at max"],
                    "altitude": opass["satellite elev at max"],
                    "datetime": opass["satellite date at max"],
                }
                # Create an Xarray Dataset
                # We treat lat/lon as coordinates and altitude as the data variable
                ds = xr.Dataset(
                    data_vars={
                        "altitude": (
                            [],
                            data["altitude"],
                        )  # [] indicates a scalar (0D) value
                    },
                    coords={
                        "latitude": data["latitude"],
                        "longitude": data["longitude"],
                    },
                )

                # --- GeoIPS-required metadata attributes ----------------------------
                ds.attrs["source_name"] = "tle"
                ds.attrs["platform_name"] = platform_name
                ds.attrs["data_provider"] = "celestrak"
                # Might want to rethink this.
                if min_datetime is None or min_datetime > data["datetime"]:
                    min_datetime = data["datetime"]
                if max_datetime is None or max_datetime < data["datetime"]:
                    max_datetime = data["datetime"]
                ds.attrs["start_datetime"] = data["datetime"]
                ds.attrs["end_datetime"] = data["datetime"]  # instantaneous product

                if metadata_only:
                    xarray_objs[platform_name] = ds[[]]
                # If we actually end up reading more than one filename
                # via this reader, we will want to append the filenames
                # to the list.  Since we only actually retain the information
                # from the final filename, ensure the only filename in
                # the list matches the filename that was actually read.
                ds.attrs["source_file_names"] = [fname]

                xarray_objs[platform_name] = ds

        # These are all the same except platform_name
        # first element of all xarray_objs works here.
        xarray_objs["METADATA"] = list(xarray_objs.values())[0][[]]
        xarray_objs["METADATA"].attrs["start_datetime"] = min_datetime
        xarray_objs["METADATA"].attrs["end_datetime"] = max_datetime
        xarray_objs["METADATA"].attrs["platform_name"] = "satellite"

        return xarray_objs


PLUGIN_CLASS = LocationTleReaderPlugin
