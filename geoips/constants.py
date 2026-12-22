# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Scientific, data-processing, and configuration constants used across GeoIPS."""

# used as secondary default value in OBP Pydantic models processing
# OBP uses this to transform the fields as omitted ones so that
# module plugins can populate the arguments with required default values accordingly
PLUGIN_PROVIDED = "plugin_provided"

# String length limits, as used in Pydantic model validations:
#
# General/primary label of a given model, such as the name/entity/behavior field of a
# deprecation message, or description of a plugin
MAX_LENGTH_PRIMARY_LABEL = 72
# GeoIPS component (e.g., "CLI", "Readers", "utils") to which a deprecation message is
# associated
MAX_LENGTH_COMPONENT_NAME = 40
# Replacement field in a deprecation message, intended to be a short, imperative-form
# sentence (but no trailing punctuation, as that is added in the string output method).
MAX_LENGTH_REPLACEMENT_MESSAGE = 90
