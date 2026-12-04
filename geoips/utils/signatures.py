# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Function signature utilities for GeoIPS.

TODO: This will be expanded *substantially* with the upcoming Invocations
refactor/Conduits replacement
"""

import inspect
import logging

LOG = logging.getLogger(__name__)


def _legacy_remove_unsupported_kwargs(module, requested_kwargs):
    """Remove unsupported keyword arguments, with logging."""
    module_args = set(inspect.signature(module).parameters.keys())
    unsupported = list(set(requested_kwargs.keys()).difference(module_args))
    if "kwargs" not in module_args:
        for key in unsupported:
            LOG.warning("REMOVING UNSUPPORTED %s key %s", module, key)
            requested_kwargs.pop(key)
    return requested_kwargs
