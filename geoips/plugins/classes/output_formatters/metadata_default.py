# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Default YAML metadata output format."""

# cspell:ignore clat, clon, fdeck

from geoips.interfaces.class_based.output_formatters import BaseOutputFormatterPlugin

import logging

from geoips.geoips_utils import replace_geoips_paths
from geoips.sector_utils.yaml_utils import write_yamldict

LOG = logging.getLogger(__name__)


class MetadataDefaultOutputFormatterPlugin(BaseOutputFormatterPlugin):
    """Metadata Default Output formatter plugin class."""

    # Have the meta`data_default output unchanging - metadata_tc will pick up all the
    # fields in sector_info, so any tests that use metadata_tc will test the latest
    # iteration of the TC-specific outputs, and in general we will want to use
    # metadata_default to avoid unnecessarily changing all outputs.
    default_fields = [
        "adjustment_id",
        "aid_type",
        "archer_fdeck",  # This is from recenter_tc plugins which run ARCHER.
        "bounding_box",
        "clat",
        "clon",
        "deck_line",
        "final_storm_name",
        "interpolated_time",
        "invest_number",
        "parser_name",
        "pressure",
        "product_filename",
        "recenter_type",  # This is from the recenter_tc plugin package
        "sector_type",
        "source_file_names",
        "source_filename",
        "source_sector_file",
        "storm_basin",
        "storm_name",
        "storm_num",
        "storm_start_datetime",
        "storm_year",
        "synoptic_time",
        "vmax",
    ]

    interface = "output_formatters"
    family = "standard_metadata"
    name = "metadata_default"

    def call(
        self,
        area_def,
        xarray_obj,
        metadata_yaml_filename,
        product_filename,
        output_dict=None,
        include_metadata_filename=False,
        include_all_metadata=False,
        extra_dict=None,
    ):
        """Produce metadata yaml file of sector info associated with final_product.

        Parameters
        ----------
        area_def : AreaDefinition
            Pyresample AreaDefintion object
        final_product : str
            Product that is associated with the passed area_def
        include_all_metadata : bool
            If requested, include all metadata, do not remove non-default metadata.
        extra_dict: dict
            Extra fields to always include in the metadata output - these fields are
            NOT removed, since they are explicitly requested.

        Returns
        -------
        str
            Metadata yaml filename, if one was produced.
        """
        # os.path.join does not take a list, so "*" it
        # product_partial_path = product_filename.replace(gpaths['TCWWW'],
        #   'https://www.nrlmry.navy.mil/tcdat')
        product_partial_path = replace_geoips_paths(product_filename)
        # product_partial_path = pathjoin(
        #   *final_product.split('/')[-5:-1]+[basename(final_product)])
        return self.output_metadata_yaml(
            metadata_yaml_filename,
            area_def,
            xarray_obj,
            product_partial_path,
            output_dict,
            include_metadata_filename=include_metadata_filename,
            include_all_metadata=include_all_metadata,
            extra_dict=extra_dict,
        )

    def remove_non_default_metadata(self, sector_info):
        """Remove non default metadata from the sector_info dictionary.

        Ensure we have a consistent set of metadata to include in the metadata default
        output, to reduce unnecessary YAML metadata output comparison changes.
        """
        return_sector_info = {}
        for key in sector_info:
            if key in self.default_fields:
                LOG.info("Retaining key '%s' '%s'", key, sector_info[key])
                return_sector_info[key] = sector_info[key]
            else:
                LOG.info("Removing non default key '%s' '%s'", key, sector_info[key])
        return return_sector_info

    def update_sector_info_with_default_metadata(
        self, area_def, xarray_obj, product_filename=None, metadata_filename=None
    ):
        """Update sector info found in "area_def" with standard metadata output.

        This function is used by metadata_tc output formatter as well for updating the
        sector_info with these additional default metadata fields. We should not filter
        out non-default metadata here, since metadata_tc uses this function.

        Parameters
        ----------
        area_def : AreaDefinition
            Pyresample AreaDefinition of sector information
        xarray_obj : xarray.Dataset
            xarray Dataset object that was used to produce product
        product_filename : str
            Full path to full product filename that this YAML file refers to

        Returns
        -------
        dict
            sector_info dict with standard metadata added
             * bounding box
             * product filename with wildcards
             * basename of original source filenames
        """
        sector_info = area_def.sector_info.copy()

        if hasattr(area_def, "sector_type") and "sector_type" not in sector_info:
            sector_info["sector_type"] = area_def.sector_type

        sector_info["bounding_box"] = {}
        sector_info["bounding_box"]["minlat"] = area_def.area_extent_ll[1]
        sector_info["bounding_box"]["maxlat"] = area_def.area_extent_ll[3]
        sector_info["bounding_box"]["minlon"] = area_def.area_extent_ll[0]
        sector_info["bounding_box"]["maxlon"] = area_def.area_extent_ll[2]
        sector_info["bounding_box"]["pixel_width_m"] = area_def.pixel_size_x
        sector_info["bounding_box"]["pixel_height_m"] = area_def.pixel_size_y
        sector_info["bounding_box"]["image_width"] = area_def.width
        sector_info["bounding_box"]["image_height"] = area_def.height
        sector_info["bounding_box"]["proj4_string"] = area_def.proj_str

        if product_filename:
            sector_info["product_filename"] = replace_geoips_paths(product_filename)
        if metadata_filename:
            sector_info["metadata_filename"] = replace_geoips_paths(metadata_filename)

        if "source_file_names" in xarray_obj.attrs.keys():
            sector_info["source_file_names"] = xarray_obj.source_file_names
        # Backwards compatibility, so the default metadata doesn't change.
        if "source_file_names" in xarray_obj.attrs.keys():
            sector_info["source_file_names"] = xarray_obj.source_file_names

        return sector_info

    def output_metadata_yaml(
        self,
        metadata_fname,
        area_def,
        xarray_obj,
        product_filename=None,
        output_dict=None,
        include_metadata_filename=False,
        include_all_metadata=False,
        extra_dict=None,
    ):
        """Write out yaml file "metadata_fname" of sector info found in "area_def".

        Parameters
        ----------
        metadata_fname : str
            Path to output metadata_fname
        area_def : AreaDefinition
            Pyresample AreaDefinition of sector information
        xarray_obj : xarray.Dataset
            xarray Dataset object that was used to produce product
        productname : str
            Full path to full product filename that this YAML file refers to
        extra_dict: dict
            Extra fields to always include in the metadata output - these fields are
            NOT removed, since they are explicitly requested.

        Returns
        -------
        str
            Path to metadata filename if successfully produced.
        """
        sector_info_kwargs = {}
        if include_metadata_filename:
            sector_info_kwargs["metadata_filename"] = metadata_fname
        if product_filename:
            sector_info_kwargs["product_filename"] = product_filename
        sector_info = self.update_sector_info_with_default_metadata(
            area_def, xarray_obj, **sector_info_kwargs
        )
        # NOTE metadata_tc has it's own version of output_tc_metadata_yaml, so adding
        # this line here does NOT impact metadata_tc.  We CAN NOT remove non-default
        # metadata directly from update_sector_info_with_default_metadata, because
        # metadata_tc uses that one directly. If we specifically request all metadata,
        # do not remove the non-default metadata here.
        if not include_all_metadata:
            sector_info = self.remove_non_default_metadata(sector_info)

        # Add extra_dict AFTER removing non-default metadata, since we are explicitly
        # requesting these fields.
        if extra_dict is not None and "additional_metadata" not in sector_info:
            sector_info["additional_metadata"] = extra_dict
        elif "additional_metadata" in sector_info:
            LOG.warning(
                "SKIPPING additional_metadata already in sector_info, "
                "not including command line extra_dict"
            )

        returns = write_yamldict(
            sector_info, metadata_fname, force=True, replace_geoips_paths=True
        )
        if returns:
            LOG.info("METADATASUCCESS Writing %s", metadata_fname)
        return returns


PLUGIN_CLASS = MetadataDefaultOutputFormatterPlugin
