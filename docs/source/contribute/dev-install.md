<!--
# !#######################################################################
#
# THIS SOURCE CODE IS PROPERTY OF THE GOVERNMENT OF THE UNITED STATES OF
# AMERICA. BY USING, MODIFYING, OR DISSEMINATING THIS SOURCE CODE, YOU ACCEPT
# THE TERMS AND CONDITIONS IN THE NRL OPEN LICENSE AGREEMENT. USE, MODIFICATION,
# AND DISSEMINATION ARE PERMITTED ONLY IN ACCORDANCE WITH THE TERMS AND
# CONDITIONS OF THE NRL OPEN LICENSE AGREEMENT. NO OTHER RIGHTS OR LICENSES
# ARE GRANTED. UNAUTHORIZED USE, SALE, CONVEYANCE, DISPOSITION, OR MODIFICATION
# OF THIS SOURCE CODE MAY RESULT IN CIVIL PENALTIES AND/OR CRIMINAL PENALTIES
# UNDER 18 U.S.C. § 641.
#
# !########################################################################
-->

(developer-installation)=

# Developer Installation

This guide is for developers who need the full GeoIPS development environment
with source code access, testing capabilities, and all plugins.

Following this source-based installation guide may help users who are
having difficulty with the pip installation due to dependency, architecture,
or OS issues.

**For the fully supported user installation with all dependencies managed
automatically, use the** {ref}`GeoIPS Installation Guide<installation>`.

## Prerequisites

Operating System:

- Linux (RedHat and Debian flavors officially supported)
- MacOS (Not officially supported)
- Windows with WSL2 (Not officially supported)

Python version 3.11 or higher. We recommend using [Mamba][mamba], [Miniconda][miniconda], or
[Anaconda][anaconda] to manage your python environment, but any Python 3.11+
installation should work. Please see the {ref}`system requirements
<system-requirements>` for more information.

Required system dependencies:

* git >= 2.19.1
* libopenblas-dev
* make
* g++ and gcc
* gfortran
* wget

## Environment Variables

Set these environment variables before installation:

```{code-block} bash

    export GEOIPS_REPO_URL=https://github.com/NRLMMD-GEOIPS
    export GEOIPS_PACKAGES_DIR=<installation_location>
    export GEOIPS_TESTDATA_DIR=<desired_test_data_location>
    export GEOIPS_OUTDIRS=<desired_output_file_location>
```

:::{tip}
These environment variables can be persisted either by adding them to your
shell environment (e.g. `.bashrc`) or by adding them to your conda
environment using `conda env config vars set
GEOIPS_OUTDIRS=$HOME/geoips_output`.
:::

## Installation Steps

```{code-block} bash

    # Clone the repository
    git clone $GEOIPS_REPO_URL/geoips.git $GEOIPS_PACKAGES_DIR/geoips

    # Install in editable mode
    pip install -e $GEOIPS_PACKAGES_DIR/geoips[doc,lint,test,debug]

    # Install additional plugins and test data
    $GEOIPS_PACKAGES_DIR/geoips/tests/integration_tests/base_install.sh

    # Run tests to verify installation
    $GEOIPS_PACKAGES_DIR/geoips/tests/integration_tests/base_test.sh
```

## Plugin Installation Levels

Choose your installation level based on development needs:

* **Base**: Core plugins only (base_install.sh)
* **Full**: Extended plugin suite (base_install.sh + full_install.sh)
* **System**: Complete plugin suite (base_install.sh + full_install.sh + system_install.sh)

# Docker Plugin Development Environment

For containerized plugin development:

```{code-block} bash

    # Pull the development image
    docker pull geoips/geoips:doclinttest-latest

    # Or build from source for specific stages
    docker build --target dev -t geoips:dev .
    docker build --target test_full -t geoips:test_full .
    docker build --target test_system -t geoips:test_system .
```

Available Docker stages:

* **build**: Base development environment
* **test_base**: Minimal testing environment
* **test_full**: Full testing environment with all plugins
* **test_system**: Complete testing environment
* **dev**: Full development environment with linting and debugging tools

# Test Data Requirements

Developers need test data repositories in $GEOIPS_TESTDATA_DIR for tests to
pass. This is automatically handled by the installation scripts but requires
significant disk space and download time.

**Important**: Test data is only required for development. Users installing via pip do not need test data.

[geoips_github]: https://github.com/NRLMMD-GEOIPS/geoips
[mamba]: https://mamba.readthedocs.io/en/latest/
[miniconda]: https://docs.conda.io/en/latest/miniconda.html
[anaconda]: https://www.anaconda.com/products/distribution
