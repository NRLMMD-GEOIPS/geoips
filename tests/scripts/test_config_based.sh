# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

#!/bin/bash

output_config=$1
if [[ ! -f $output_config ]]; then
    echo "MISSING YAML CONFIG '$output_config'"
    exit 1
fi

geoips run config_based \
             --output_config $1
config_retval=$?

# Produce an overall return value, sum of all 3
exit $((config_retval))
