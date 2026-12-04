# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Module for handling optional dependencies throughout GeoIPS."""

from geoips import deprecation
from geoips.utils.packages import import_optional_dependencies  # noqa: F401

deprecation.deprecate_module(
    """
    Component: Utilities
    Replacement: Import from geoips.utils.packages instead
    Reference Issue: https://thielen.science/placeholder#TODO-UTILS-CLEANUP
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__
)
