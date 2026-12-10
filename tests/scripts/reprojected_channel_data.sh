# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

#!/bin/bash

# Default values - if you do not have this exact test case available, call with available data files / sectors.

# This exact test case required for valid comparisons - remove "compare_path" argument if running a different
# set of arguments.
if [[ "$1" == "all_variables" ]]; then
    outputfmt="netcdf_xarray"
    sector=test_goes16_eqc_3km_terminator_20200918T1950Z 
    dataset=$GEOIPS_TESTDATA_DIR/test_data_abi/data/goes16_20200918_1950/*
    reader=abi_netcdf
    product=reprojected_channel_data_all_variables
    netcdf_format=NETCDF4
    dtype="float32"
    compare_path="$GEOIPS_TESTDATA_DIR/test_data_tiny/data/$sector"
elif [[ "$1" == "two_variables" ]]; then
    outputfmt="netcdf_xarray"
    sector=test_goes16_eqc_3km_terminator_20200918T1950Z 
    dataset=$GEOIPS_TESTDATA_DIR/test_data_tiny/data/$sector/*.nc
    reader=geoips_netcdf
    product=reprojected_channel_data_two_variables
    netcdf_format=NETCDF4_CLASSIC
    dtype="float32"
    compare_path="$GEOIPS_PACKAGES_DIR/geoips/tests/outputs/${product}_$sector"
elif [[ "$1" == "two_variables_two_files" ]]; then
    outputfmt="netcdf_xarray"
    sector=test_goes16_eqc_3km_terminator_20200918T1950Z 
    dataset="$GEOIPS_TESTDATA_DIR/test_data_tiny/data/${sector}_channel_data/*.nc $GEOIPS_TESTDATA_DIR/test_data_tiny/data/${sector}_geolocation/*.nc"
    reader=geoips_netcdf
    reader_kwargs="--reader_kwargs {'append':True}"
    product=reprojected_channel_data_two_variables
    netcdf_format=NETCDF4_CLASSIC
    dtype="float32"
    compare_path="$GEOIPS_PACKAGES_DIR/geoips/tests/outputs/${product}_$sector"
else
    echo "Call with"
    echo "  $0 all_variables"
    echo "  $0 two_variables"
    echo "  $0 two_variables_two_files"
    exit 1
fi



outputargs="'to_netcdf_kwargs': {'format': '$netcdf_format'}, 'compression_kwargs': {'dtype': '$dtype', 'complevel': 9, 'zlib': True}, 'use_compression': True, 'clobber': True"

# Use same fnameargs for filename_formatter and metadata_filename_formatter, with the exception of the output_type.
fnameargs="'extra_dict': {'output_formatter': '$outputfmt', $outputargs}"

# Additional args for metadata filename
mdfnameargs="'output_type': 'nc.yaml'"

# Args for output formatter, include arguments used for output formatter.
ofargs="'include_metadata_filename': True, 'include_all_metadata': True, 'extra_dict': {'output_formatter_args': {$outputargs}}"

geoips run single_source $dataset \
             --reader_name $reader \
             $reader_kwargs \
             --product_name $product \
             --filename_formatter geoips_netcdf_fname \
             --filename_formatter_kwargs "{$fnameargs}" \
             --output_formatter $outputfmt \
             --output_formatter_kwargs "{$outputargs}" \
             --metadata_output_formatter metadata_default \
             --metadata_output_formatter_kwargs "{$ofargs}" \
             --metadata_filename_formatter geoips_netcdf_fname \
             --metadata_filename_formatter_kwargs "{$mdfnameargs, $fnameargs}" \
             --sector_list $sector \
             --compare_path "$compare_path"
ss_retval=$?

exit $((ss_retval))
