# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Filesystem path helpers used across GeoIPS.

Renamed in v2.0.0 to geoips.utils.paths; this file remains, but deprecated, for
backwards compatibility.
"""

from pathlib import Path
from typing_extensions import deprecated

from geoips.utils.paths import path_exists as _path_exists
from geoips import deprecation


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.paths.path_exists instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def path_exists(path: str | Path) -> bool:
    """Return True if a filesystem path exists.

    Parameters
    ----------
    file_path : str
        File or Directory path to evaluate. This could be a file, directory, or other
         filesystem object.

    Returns
    -------
    bool
        True if `path` exists on the filesystem, otherwise False.
    """
    return _path_exists(path)


deprecation.deprecate_module(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use the geoips.utils.paths instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
