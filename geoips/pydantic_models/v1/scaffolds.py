# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Workflow plugin models.

Defines pydantic models related to Workflow plugins,
including top-level callable interfaces (eg. Readers, OutputFormatters, etc.).
"""

# Previously, the model names used as type hints were quoted marking them as strings;
# leading to forward references, which allow referring to a class before Python has
# fully parsed it.

# By adding from __future__ import annotations, Python defers evaluation of all type
# annotations until runtime, automatically treating them as strings. This eliminates
# the need to manually quote forward-referenced types (simplified type hinting).
from __future__ import annotations

# Python Standard Libraries
from typing import List

# Third-Party Libraries
from pydantic import Field
from pyresample import AreaDefinition

# GeoIPS imports
from geoips.pydantic_models.v1.bases import FrozenModel, PermissiveFrozenModel  # NOQA


class SplitSpecModel(PermissiveFrozenModel):
    """Model for the specification of a split scaffold step."""

    over: List[AreaDefinition] = Field(
        ...,
        description="A list of area definitions representing the sectors to loop over.",
    )


class JoinSpecModel(PermissiveFrozenModel):
    """Model for the specification of a join scaffold step."""

    pass
