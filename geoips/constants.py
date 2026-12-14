# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Scientific, data-processing, and configuration constants used across GeoIPS."""

# used as secondary default value in OBP Pydantic models processing
# OBP uses this to transform the fields as omitted ones so that
# module plugins can populate the arguments with required default values accordingly
PLUGIN_PROVIDED = "plugin_provided"

# String length limits, as used in Pydantic model validations
MAX_LENGTH_PRIMARY_LABEL = 72
MAX_LENGTH_COMPONENT_NAME = 40
MAX_LENGTH_REPLACEMENT_MESSAGE = 90
