# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Pydantic models used to validate GeoIPS OBP v1 reader plugins."""

# Previously, the model names used as type hints were quoted marking them as strings;
# leading to forward references, which allow referring to a class before Python has
# fully parsed it.

# By adding from __future__ import annotations, Python defers evaluation of all type
# annotations until runtime, automatically treating them as strings. This eliminates
# the need to manually quote forward-referenced types (simplified type hinting).
from __future__ import annotations

# Python Standard Libraries
import logging
from pathlib import Path
from typing import Any, List
from typing_extensions import deprecated

# Third-Party Libraries
from pydantic import Field, field_validator, model_validator
from pyresample.geometry import AreaDefinition

# GeoIPS imports
from geoips.pydantic_models.v1.bases import (
    _generate_filenames_from_value,
    PermissiveFrozenModel,
)

LOG = logging.getLogger(__name__)


class ReaderArgumentsModel(PermissiveFrozenModel):
    """Reader step argument definition.

    Pydantic model defining and validating Reader step arguments.
    """

    area_def: AreaDefinition | None = Field(
        None, description="The domain over which to read data."
    )
    variables: List[str] = Field(None, description="List of variables to read")
    chans: List[str] = Field(
        None,
        description="List of variables to read",
        deprecated=deprecated("""
            Entity/Behavior: "`chans` argument in Readers"
            Component: Readers
            Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/953
            Deprecated In: 1.19.0
            Removal In: 2.2.0
            Replacement: "Use `variables` instead"
        """),
    )
    metadata_only: bool = Field(False, description="Read metadata only.")
    self_register: str = Field(None, description="Enable self-registration.")
    filenames: List[Path] = Field(
        None, description="full path to the file(s) for static dataset inputs."
    )
    sectored_read: bool = Field(False)
    self_register_source: str = Field(
        None, description="Source dataset to use for self-registration"
    )
    self_register_dataset: str = Field(
        None, description="Dataset within the source to use for self-registration"
    )
    resampled_read: bool = Field(
        False,
        description="Specify whether a resampled read is required, needed for "
        "datatypes that will be read within 'get_alg_xarray'",
    )

    @field_validator("area_def", mode="before")
    @classmethod
    def _validate_and_normalize_areadefinition(
        cls, value: Any
    ) -> AreaDefinition | None:
        """
        Validate and normalize the input for 'area_def'.

        This method handles the input for area_def as follows:
        - 'dict': Converted to an 'AreaDefinition' object using 'create_area_def'
        - 'AreaDefinition': return 'AreaDefintion'
        - 'None' = return 'None'
        -  Other types = Raise a 'ValueError'

        Parameters
        ----------
        value: Any
            Input values for 'area_def'

        Returns
        -------
        AreaDefintion | None
            A valid 'AreaDefintion' instance or 'None'.

        Raises
        ------
        ValueError
            If the input type is other than 'AreaDefinition', 'Dict', and 'None'.
        """
        if isinstance(value, dict):
            from pyresample import create_area_def

            return create_area_def(**value)
        if value is None:
            return None
        if isinstance(value, AreaDefinition):
            return value
        raise ValueError("Input should be a valid AreaDefinition")

    @field_validator("filenames", mode="before")
    @classmethod
    def _validate_and_normalize_fnames(cls, value: Any) -> List[Path] | None:
        """
        Validate and normalize the input for 'fnames'.

        This method handles the input for fnames as follows:
        - asserts that fnames is one or more valid, existing filepaths
        - converts them to pathlib.Path objects

        Parameters
        ----------
        value: Any[PathLike]
            Input values for 'fnames'. Should be either a list of one or more strings /
            valid instances of pathlib.Path objects. Strings may contain wildcard
            characters that can be used with glob to generate a list of file paths.

        Returns
        -------
        list[PosixPath]
            A valid list of pathlib.Path objects.

        Raises
        ------
        ValueError
            If the input type is other than a list of pathlib.Path objects.
        """
        fnames = _generate_filenames_from_value(value)
        return fnames

    @model_validator(mode="before")
    @classmethod
    def _handle_deprecated_chans_alias(cls, values):
        """
        Check for the deprecated 'chans' field and alias to replacement.

        This method detects if ``chans`` is present in the input values and assigns it
        to the aliased ``variables``; such a manual aliasing is required to leverage
        Pydantic's approach to deprecation, instead of marking it as an alias of
        ``variables`` in the model directly.

        Parameters
        ----------
        values : dict
            Input values to the model.

        Returns
        -------
        dict
            The updated input values.

        Notes
        -----
        This is a workaround for Pydantic's approach to deprecated fields, and is only
        required so long as the deprecated "chans" field is present. When that field is
        removed, this validator should be removed as well.
        """
        if "chans" in values:
            values["variables"] = values["chans"]
        return values
