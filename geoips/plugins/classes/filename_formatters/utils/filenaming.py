# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for generating filenames."""

# interface = None indicates to the GeoIPS interfaces that this is not a valid
# plugin, and this module will not be added to the GeoIPS plugin registry.
# This allows including python modules within the geoips/plugins directory
# that provide helper or utility functions to the geoips plugins, but are
# not full GeoIPS plugins on their own.
interface = None


def get_extra_dict_field(extra_dict) -> str:
    """Get extra dict field."""
    if extra_dict is not None:
        for key, val in extra_dict.items():
            import json
            import re

            s = json.dumps(val, sort_keys=False)
            field = f"{key}-{s}"
            field = re.sub(r'[,{}<>:"/\\|?*\x00-\x1f]', "", field)
            field = field.replace(" ", "_")
    return field
