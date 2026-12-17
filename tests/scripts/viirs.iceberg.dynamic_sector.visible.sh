# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

geoips run single_source \
    $GEOIPS_TESTDATA_DIR/test_data_viirs/data/n20_sdr_20251226/*.h5 \
    --reader_name viirs_sdr_hdf5 \
    --product_name Visible \
    --filename_formatter geoips_fname \
    --output_formatter imagery_clean \
    --trackfile_parser iceberg_parser \
    --trackfiles $GEOIPS_PACKAGES_DIR/geoips/tests/sectors/iceberg/AntarcticIcebergs_202512_202601.csv \
    --tc_spec_template iceberg_dyn \
    --compare_path "$GEOIPS_PACKAGES_DIR/geoips/tests/outputs/viirs.iceberg_dynamic.<product>.imagery_clean"


retval=$?

exit $retval

