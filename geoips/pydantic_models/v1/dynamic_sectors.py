# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Pydantic models used to validate GeoIPS OBP v1 coverage-checker plugins."""

# Python Standard Libraries
from pathlib import Path
from typing import Any, List

# Third-Party Libraries
from pydantic import Field, field_validator

# GeoIPS imports
from geoips.interfaces import sector_metadata_generators as smg
from geoips.pydantic_models.v1.bases import PermissiveFrozenModel


class DynamicSectorArgumentsModel(PermissiveFrozenModel):
    """Dynamic Sector step argument definition.

    Pydantic model defining and validating Dynamic Sector step arguments.
    """

    sector_metadata_generator: str = Field(
        ...,
        alias="smg",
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

    # The field validators are both 'after' validators so we don't have to do type
    # checking in these functions on top of the other logic.

    @field_validator("trackfiles", mode="after")
    @classmethod
    def validate_sector_trackfiles(cls, v: Any):
        """Validate that v is one or more valid file paths."""
        for path in v:
            if not Path(path).exists():
                raise FileNotFoundError(
                    f"Error: path '{path}' could not be found. Please make sure all "
                    "input file paths exist before continuing."
                )

        return v

    @field_validator("sector_metadata_generator", mode="after")
    @classmethod
    def validate_sector_metadata_generator(cls, v: Any):
        """Validate that v is a registered sector metadata generator plugin."""
        plg_names = [plg.name for plg in smg.get_plugins()]

        if v not in plg_names:
            raise ValueError(
                f"Error: sector_metadata_generator value '{v}' could not be found in "
                "the list of registered plugins of that interface. Please make sure "
                f"that the value for this field is one of the following: {plg_names}"
            )

        return v
