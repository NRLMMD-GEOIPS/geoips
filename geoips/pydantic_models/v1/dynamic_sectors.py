# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Pydantic models used to validate GeoIPS OBP v1 coverage-checker plugins."""

# Python Standard Libraries
from pathlib import Path
from typing import List

# Third-Party Libraries
from pydantic import Field

# GeoIPS imports
from geoips.pydantic_models.v1.bases import PermissiveFrozenModel


class DynamicSectorArgumentsModel(PermissiveFrozenModel):
    """Dynamic Sector step argument definition.

    Pydantic model defining and validating Dynamic Sector step arguments.
    """

    smg: str = Field(
        ...,
        alias="sector_metadata_generator",
        description=(
            "The name of the Sector Metadata Generator (SMG) plugin to use for parsing"
            "trackfile used for the dynamic sector."
        ),
    )
    trackfiles: List[Path] | List[str] = Field(
        ...,
        description=(
            "A list of pathlib.Path objects or strings representing on disk locations"
            "in which trackfiles for dynamic sectors can be found."
        ),
    )
    closest_available: bool = Field(
        False,
        description=(
            "If True, grab the area definition that is associated with the lowest time "
            "difference between start and end datetime. If False, only grab the area "
            "definitions that are active during start to end datetime. Only applies if "
            "both start and end datetime are set."
        ),
    )
