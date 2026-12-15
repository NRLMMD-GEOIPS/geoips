"""Unit test module for dynamic sector plugins.

Tests their base plugin class, interface, and their pydantic arguments model used
inside workflow plugins.
"""

import pytest

from geoips.interfaces.yaml_based.dynamic_sectors import (
    dynamic_sectors,
    DynamicSectorPluginBase,
)
from geoips.pydantic_models.v1.dynamic_sectors import DynamicSectorArgumentsModel

#############################################
# START Test Dynamic Sector Arguments Model #
#############################################

good_arguments_model = {
    "sector_metadata_generator": "bdeck_parser",
    "trackfiles": [__file__],
    "closest_available": False,
}

# Not testing closest available as it can be omitted, and if supplied, pydantic does
# type checking.
bad_trackfiles = {
    "sector_metadata_generator": "bdeck_parser",
    "trackfiles": dynamic_sectors,
    "closest_available": False,
}

bad_smg = {
    "sector_metadata_generator": "hoopla",
    "trackfiles": [__file__],
    "closest_available": False,
}


def gen_id_args_model(args):
    return "-".join([str(val) for val in list(args.values())])


@pytest.mark.parametrize(
    "arguments", [args for args in [bad_trackfiles, bad_smg]], ids=gen_id_args_model
)
def test_bad_arguments(arguments):
    """Assert that the input arguments model fails."""
    with pytest.raises((ValueError, FileNotFoundError)):
        DynamicSectorArgumentsModel(**arguments)


@pytest.mark.parametrize("arguments", [good_arguments_model], ids=gen_id_args_model)
def test_good_arguments(arguments):
    assert DynamicSectorArgumentsModel(**arguments)


###########################################
# END Test Dynamic Sector Arguments Model #
###########################################

######################################
# START Test DynamicSectorPluginBase #
######################################
