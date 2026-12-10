# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

#!/bin/bash

geoips run single_source $GEOIPS_TESTDATA_DIR/test_data_amsr3/data/AMSR3_JAXA/STD/00B/L1/TBB/2025/10/GGWAM3_202510281059D039_S1BTBBGAZ00B25335.nc \
	--reader_name amsr3_netcdf \
	--product_name 37pct \
	--filename_formatter geoips_fname \
	--output_formatter imagery_clean \
	--sector_list global \
	--logging_level info \
          --compare_path "$GEOIPS_PACKAGES_DIR/geoips/tests/outputs/amsr2.global.<product>.imagery_clean" \
	--minimum_coverage 0
ss_retval=$?

exit $((ss_retval))