# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

#!/bin/bash

##################################################################################
##################################################################################
#### Notes on ansible install setup
##################################################################################
##################################################################################

# YAML file with all plugins for complete install.
# * geoips/tests/ansible/inventory/local.yml
# YAML file with appropriate branches for all repos to make tests pass
#      (including any external dependency required versions, like pluginify).
# * geoips/.github/ci-dependencies.yaml
# YAML file with repos that should be disabled in the current build.
# * .github/ci-disabled-repos.yaml

##################################################################################
##################################################################################
#### Settings used by ansible for installation
##################################################################################
##################################################################################

##################################################################################
# Install the private plugin repos and download the private test datasets.
export GEOIPS_USE_PRIVATE_PLUGINS=true

##################################################################################
# Test datasets to clone from $GEOIPS_REPO_URL/<name>.git with
# `geoips config install-github`; the rest download from the CIRA NextCloud (io2).
# In general pull everything from one or the other - only special cases here, e.g.
# repos that are not available on NextCloud, etc. This is basically to help identify
# missing repositories or items that need to be updated / addressed, and any entries
# her should be short term.
# export TEST_DATA_GITHUB_DATASETS="test_data_amsr2
# test_data_abi test_data_ami test_data_gfs test_data_gpm"

##################################################################################
# true: clone EVERY test dataset with `geoips config install-github` and ignore
# TEST_DATA_GITHUB_DATASETS.
export GEOIPS_TESTDATA_ALL_FROM_GITHUB=false

##################################################################################
# The CI dependency overrides of the checked-out geoips branch, as in CI: the
# branch's entry in .github/ci-dependencies.yaml sets REPO_BRANCHES (the ref to
# clone each plugin repo at) and PIP_OVERRIDES (installed below), and
# .github/ci-disabled-repos.yaml sets DISABLED_REPOS.
geoips_dir="$GEOIPS_PACKAGES_DIR/geoips"
geoips_branch="$(git -C "$geoips_dir" branch --show-current)"
ci_overrides="$(python "$geoips_dir/tests/ansible/scripts/ci-overrides-env.py" \
    "$geoips_dir" "$geoips_branch")"
if [[ "$?" != "0" ]]; then
    echo "Failed to read the CI overrides of geoips branch '$geoips_branch'"
    exit 1
fi
eval "$ci_overrides"

##################################################################################
##################################################################################
#### Ansible install
##################################################################################
##################################################################################

#######################################################################################
# Complete package list in tests/ansible/inventory/local.yml
# Everything in local.yml included for site install.
make -C $GEOIPS_PACKAGES_DIR/geoips ansible-testdata-site ANSIBLE_VERBOSITY=""
make_retval=$?
if [[ "$make_retval" != "0" ]]; then
    echo "Failed site install!"
    exit 1
fi
make -C $GEOIPS_PACKAGES_DIR/geoips ansible-site ANSIBLE_VERBOSITY=""
make_retval=$?
if [[ "$make_retval" != "0" ]]; then
    echo "Failed site install!"
    exit 1
fi

##################################################################################
##################################################################################
#### Follow on steps that do not currently work within standard ansible install.
##################################################################################
##################################################################################

##################################################################################
### This script ensures we exit non-zero if any of the steps fail.
check="$GEOIPS_PACKAGES_DIR/geoips/setup/check_system_requirements.sh"

##################################################################################
### In the event individual repositories are failing to build directly with ansible,
### add them to this list for manual installation to ensure all repositories are tested.
# test_exit="exit_on_missing"
# install_script="$0"
# # These failed to build with ansible
# . $check source_repo rayleigh $test_exit $install_script

##################################################################################
### Unsure how to do this with ansible, but I think it is important we in some way
### standardize the clavrx install and setup so we can ensure compatibility with geoips_clavrx.
# This is a basic simple clavrx set up that will allow pre-processing data with clavrx, then
# post-processing with geoips_clavrx, and ensuring consistency.
. $check run_command "python $GEOIPS_PACKAGES_DIR/geoips_clavrx/geoips_clavrx/clavrx/install_clavrx.py --pseg --pass_if_exists"
# Need to check clavrx ancillary data location, this is timing out.
# . $check run_command "python $GEOIPS_PACKAGES_DIR/geoips_clavrx/geoips_clavrx/clavrx/get_ancildata_static.py --pass_if_exists"

##################################################################################
# The python overrides from .github/ci-dependencies.yaml. Installed last, so no
# later pip install replaces them, and before the registries are built.
if [[ -n "$PIP_OVERRIDES" ]]; then
    pip_overrides_file="$(mktemp)"
    printf '%s\n' "$PIP_OVERRIDES" > "$pip_overrides_file"
    python -m pip install -r "$pip_overrides_file"
    pip_retval=$?
    rm -f "$pip_overrides_file"
    if [[ "$pip_retval" != "0" ]]; then
        echo "Failed to install the python overrides:"
        printf '%s\n' "$PIP_OVERRIDES"
        exit 1
    fi
fi

##################################################################################
### Must re-create registries after additional steps.  If there are not extra steps,
### this will be covered by the ansible install.
geoips config create-registries
