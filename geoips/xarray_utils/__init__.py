# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Geoips xarray utils init file."""

from geoips import deprecation

deprecation.deprecate_module(
    """
    Component: xarray utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use the corresponding utilities in geoips.utils instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
