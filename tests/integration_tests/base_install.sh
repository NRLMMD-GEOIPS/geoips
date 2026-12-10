#!/bin/bash

# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

# This includes system dependency checks and geoips package install. Does NOT include
# requirements.txt install, just directly via pyproject.toml.
make -C $GEOIPS_PACKAGES_DIR/geoips ansible-base ANSIBLE_VERBOSITY=""
make_retval=$?
if [[ "$make_retval" != "0" ]]; then
    echo "Failed base install!"
    exit 1
fi

make -C $GEOIPS_PACKAGES_DIR/geoips ansible-testdata-base ANSIBLE_VERBOSITY=""
make_retval=$?
if [[ "$make_retval" != "0" ]]; then
    echo "Failed base install!"
    exit 1
fi
