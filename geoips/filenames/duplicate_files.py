# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Module to handle removing duplicate files, based on filename formats.

If an individual filename format has a method named
``"<filename_formatter>_remove_duplicates"``
defined, use that method to remove duplicates for the given current filename.

Contents moved in v2.0.0 to geoips.utils.paths as; this file remains, but deprecated,
for backwards compatibility.
"""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.paths


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.paths instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def remove_duplicates(fnames, remove_files=False):
    """Remove duplicate files from all filenames included in dict fnames.

    Parameters
    ----------
    fnames : dict
        Dictionary with individual filenames as keys, and a field named
        "filename_formatter" which indicates the filename format used to
        generate the given filename.
    remove_files : bool, optional
        Specify whether to remove files (True), or just list what would have
        been removed, default to False

    Returns
    -------
    removed_files : list
        List of files that were removed.
    saved_files : list
        List of files that were not removed.
    """
    return geoips.utils.paths.remove_duplicates(
        fnames=fnames, remove_files=remove_files
    )


deprecation.deprecate_module(
    """
    Component: filenames Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.paths instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
