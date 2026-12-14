# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for hashing filenames, to avoid exceeding system length limits."""

import logging
import os
import hashlib
from geoips.filenames.base_paths import PATHS as gpaths

LOG = logging.getLogger(__name__)

# interface = None indicates to the GeoIPS interfaces that this is not a valid
# plugin, and this module will not be added to the GeoIPS plugin registry.
# This allows including python modules within the geoips/plugins directory
# that provide helper or utility functions to the geoips plugins, but are
# not full GeoIPS plugins on their own.
interface = None


def shorten_path_with_tail_hash(
    filepath: str,
    reserved_extension_length: int = 40,
    hash_len: int = 8,
    separator: str = ".",
    extension: str = ".nc",
) -> str:
    """Truncate filename if exceeds system filename length limit.

    Checks if a filepath's filename exceeds the system maximum length.
    If it does, truncate the filename, append a unique SHA-256 hash
    of the discarded portion, and preserve the original file extension.

    Note we are only hashing the base filename, not including the extension.

    Args
    ----
    filepath : str
        * The full input path (absolute or relative).
    hash_len : int
        * Length of the hash to replace the too-long portion of the filename.
    separator : str
        * Delimiter to use between the filename and the hash.
    extension : str
        * Full extension to remove for hashing, include leading '.'

    Returns
    -------
    str
        * The original path if within limits, or a safely shortened path.
    """
    directory, filename = os.path.split(filepath)

    # Actual system maximum filename length. Don't use current output directory, because
    # it may not exist.
    max_len = os.pathconf(gpaths["GEOIPS_OUTDIRS"], "PC_NAME_MAX")

    # Use consistent reserved_extension length so we can ensure identical base
    # filenames with differing extensions. But, if the length of the actual
    # extension is greater than the default reserved extension length, do not go
    # over total allowed length.
    if len(extension) > reserved_extension_length:
        reserved_extension_length = len(extension)

    # Ensure we do not go over the total allowed length.
    max_len = max_len - reserved_extension_length

    # Remove full extension, just just the final file system extension.
    base_filename = filename.replace(f"{extension}", "")

    # If the base_filename is already safe, return the path unchanged
    if len(base_filename) <= max_len:
        return filepath

    # We will use an 8-character hash plus a separator dot (e.g., '.a1b2c3d4')
    # Hash length = 8 characters
    reserve_len = len(separator) + hash_len

    # Calculate exactly where we must truncate the base name
    truncate_index = max_len - reserve_len

    if truncate_index <= 0:
        raise ValueError(
            f"The max_len ({max_len}) is too small to fit the extension"
            f"({extension}) and the safety hash of length {len(hash_len)}."
        )

    # Split the name into the safe head and the overflowing tail
    head_part = base_filename[:truncate_index]
    tail_part = base_filename[truncate_index:]

    # Generate a unique hash of the discarded tail
    tail_hash = hashlib.sha256(tail_part.encode("utf-8")).hexdigest()[:hash_len]

    # Assemble the shortened filename
    short_filename = f"{head_part}{separator}{tail_hash}{extension}"

    LOG.info(
        f"Total filename length {len(short_filename)}, "
        f"extension length {len(extension)}"
    )

    # Re-join with the original directory
    return os.path.join(directory, short_filename)
