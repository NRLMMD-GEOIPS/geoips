# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Pydantic models used to validate GeoIPS OBP v1 split-operator plugins."""

# Python Standard Libraries
import re
from typing import Any

# Third-Party Libraries
from pydantic import Field, field_validator, model_validator

# GeoIPS imports
from geoips.pydantic_models.v1.bases import FrozenModel, python_identifier


def branch_id_from_name(name: str) -> str:
    """Return the step id used for the branch with this name.

    Each branch becomes a step in the expanded workflow, so its id must be a valid
    Python identifier. Some channel names are not (such as `H183-1`), so every
    character other than a letter, number or underscore is replaced with an underscore.

    Parameters
    ----------
    name : str
        The name of the branch, as written in `split_on`.

    Returns
    -------
    str
        The step id of the branch.

    Raises
    ------
    ValueError
        If the cleaned name is still not a valid Python identifier.
    """
    return python_identifier(re.sub(r"[^a-zA-Z0-9_]", "_", name))


class SplitOperatorArgumentsModel(FrozenModel):
    """Split-Operator step argument definition.

    Pydantic model defining and validating Split Operator step arguments.
    """

    split_on: list[str] | None = Field(
        None,
        min_length=1,
        description="List of intended branches. Must include at least one item,"
        " if given.",
    )
    per_branch_overrides: dict[str, dict[str, Any]] | None = Field(
        default_factory=dict,
        description="The argument overrides intended to be passed to each branch,"
        " keyed on the branch name. Each override is a path and its new value. Use"
        " '<step_id>.<argument>' to set an argument, or '<step_id>' to add or replace"
        " a whole step.",
    )

    @field_validator("split_on")
    @classmethod
    def _validate_branch_ids(cls, value: list[str] | None) -> list[str] | None:
        """Validate that every branch name results in a valid and unique step id.

        Parameters
        ----------
        value : list[str] or None
            The names of the branches.

        Returns
        -------
        list[str] or None
            The unchanged names of the branches.

        Raises
        ------
        ValueError
            If a name cannot be used as a step id, or if two names result in the same
            step id.
        """
        names_by_id = {}
        for name in value or []:
            branch_id = branch_id_from_name(name)
            if branch_id in names_by_id:
                raise ValueError(
                    f"'{names_by_id[branch_id]}' and '{name}' would both create a "
                    f"branch named '{branch_id}'. Branch names must be unique."
                )
            names_by_id[branch_id] = name
        return value

    @field_validator("per_branch_overrides")
    @classmethod
    def _validate_override_paths(
        cls, value: dict[str, dict[str, Any]] | None
    ) -> dict[str, dict[str, Any]] | None:
        """Validate the path of every override.

        This does not check that the steps in a path exist, since the steps inside of
        the split are not available to this model.

        Parameters
        ----------
        value : dict[str, dict[str, Any]] or None
            The overrides of each branch.

        Returns
        -------
        dict[str, dict[str, Any]] or None
            The unchanged overrides of each branch.

        Raises
        ------
        ValueError
            If a path is not made of valid Python identifiers separated by dots, or if
            a path to a whole step is not given a step definition.
        """
        for branch, overrides in (value or {}).items():
            for path, new_value in overrides.items():
                path_parts = path.split(".")
                try:
                    for path_part in path_parts:
                        python_identifier(path_part)
                except ValueError as e:
                    raise ValueError(
                        f"Invalid override path '{path}' for branch '{branch}'. {e}"
                    ) from e

                is_whole_step = len(path_parts) == 1
                if is_whole_step and not (
                    isinstance(new_value, dict) and new_value.get("kind")
                ):
                    raise ValueError(
                        f"Override '{path}' for branch '{branch}' must be a whole "
                        f"step, including its 'kind'. To set a single argument, use "
                        f"'{path}.<argument>'. Steps cannot be removed."
                    )
        return value

    @model_validator(mode="after")
    def _validate_overrides_match_branches(self):
        """Validate that overrides are only given for branches in `split_on`.

        This is skipped when `split_on` is not given, since the names of the branches
        are not known until the workflow runs.

        Returns
        -------
        Self
            The validated model instance.

        Raises
        ------
        ValueError
            If `per_branch_overrides` includes a name that is not in `split_on`.
        """
        if self.split_on is None:
            return self

        unknown_branches = [
            branch
            for branch in self.per_branch_overrides or {}
            if branch not in self.split_on
        ]
        if unknown_branches:
            raise ValueError(
                f"per_branch_overrides includes {unknown_branches}, which are not in "
                f"split_on. Must be one of {self.split_on}."
            )
        return self
