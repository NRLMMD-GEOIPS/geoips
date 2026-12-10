# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Parser for dynamic iceberg csv files."""

# cspell:ignore pydatetime

from geoips.interfaces.class_based.sector_metadata_generators import (
    BaseSectorMetadataGeneratorPlugin,
)

import logging

import pandas as pd

LOG = logging.getLogger(__name__)


class IcebergParserSectorMetadataGeneratorPlugin(BaseSectorMetadataGeneratorPlugin):
    """Iceberg Parser Sector Metadata generator plugin class."""

    interface = "sector_metadata_generators"
    family = "iceberg"
    name = "iceberg_parser"

    def call(self, trackfile_name):
        """Parse a sample iceberg csv file.

        Parameters
        ----------
        trackfile_name: str, or path
            * Path to trackfile csv file with the format:
        """
        csv_parser = pd.read_csv(trackfile_name)

        all_fields = []

        for i in csv_parser.iterrows():
            tmp_fields = i[1]
            fields = {}

            fields["clat"] = tmp_fields["Latitude"]
            fields["clon"] = tmp_fields["Longitude"]
            fields["time"] = pd.to_datetime(tmp_fields["Last Update"]).to_pydatetime()
            fields["storm_id"] = tmp_fields["Iceberg"] + "_ICEBERG"
            all_fields.append(fields)

        iceberg_name = tmp_fields["Iceberg"]
        if "iceberg" not in iceberg_name.lower():
            iceberg_name = iceberg_name.upper() + "_ICEBERG"

        return all_fields, iceberg_name, fields["time"].strftime("%Y"), "BEST"


PLUGIN_CLASS = IcebergParserSectorMetadataGeneratorPlugin
