# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""User-facing API for scripting with GeoIPS plugins.

Notes
-----
This will be refactored significantly with the upcoming full OBP implementation,
particularly the invocation refactor, which will aim to reconcile scripting with usual
OBP workflows.
"""

from geoips.utils import xarray_accessors  # noqa: F401
from geoips.utils.types.retention_policies import RETENTION_POLICIES, RetentionPolicy
from geoips.utils.scripting import (
    create_script_tree,
    get_default_script_tree,
    set_default_script_tree,
)

__all__ = [
    "RETENTION_POLICIES",
    "RetentionPolicy",
    "create_script_tree",
    "get_default_script_tree",
    "set_default_script_tree",
]
