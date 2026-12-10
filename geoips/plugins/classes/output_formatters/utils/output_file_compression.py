# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for compressing output files."""

import logging
import os
from geoips.interfaces import filename_formatters

LOG = logging.getLogger(__name__)
interface = None


def compress_output(file_path, output_file_compression_config, xarray_obj):
    """
    * output_file_compression_config dictionary. If None, no output file compression.

      * 'type' one of ['zip'].
      * 'remove_original_output_file' if True, remove original output file.
    """
    if output_file_compression_config is None:
        return file_path
    allowed_output_file_types = ["zip"]

    output_file_type = output_file_compression_config.get("type")
    if output_file_type not in allowed_output_file_types:
        raise TypeError(
            f"Output_file_type '{output_file_type}' not in "
            f"allowed_output_file_types '{allowed_output_file_types}'."
            f"Please use supported output file type."
        )
    fnm_fmtr = output_file_compression_config.get("filename_formatter")
    fnm_fmtr_kwargs = output_file_compression_config.get(
        "filename_formatter_kwargs", {}
    )

    output_file_path = None
    if "zip" == output_file_type:
        LOG.info(f"Compressing with '{output_file_type}': {file_path}")
        import zipfile

        if not fnm_fmtr:
            output_file_path = f"{file_path}.zip"
        else:
            fnm_plg = filename_formatters.get_plugin(fnm_fmtr)
            output_file_path = fnm_plg(
                xarray_obj.area_definition,
                xarray_obj,
                [xarray_obj.product_name],
                **fnm_fmtr_kwargs,
            )
        with zipfile.ZipFile(
            output_file_path, "w", compression=zipfile.ZIP_DEFLATED
        ) as zipf:
            LOG.interactive(f"WRITING file {output_file_path}")
            zipf.write(file_path, arcname=os.path.basename(file_path))
    if not output_file_path:
        raise IOError(f"FAILED to produce {output_file_path}")
    # Need to support removing original file.
    return [output_file_path, file_path]
