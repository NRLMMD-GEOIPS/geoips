#!/bin/bash

# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

make -C $GEOIPS_PACKAGES_DIR/geoips ansible-full ANSIBLE_VERBOSITY=""
make_retval=$?
if [[ "$make_retval" != "0" ]]; then
    echo "Failed full install!"
    exit 1
fi

make -C $GEOIPS_PACKAGES_DIR/geoips ansible-testdata-full ANSIBLE_VERBOSITY=""
make_retval=$?
if [[ "$make_retval" != "0" ]]; then
    echo "Failed full install!"
    exit 1
fi
