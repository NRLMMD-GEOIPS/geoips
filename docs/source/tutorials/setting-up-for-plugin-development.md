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

(plugin-development-setup)=

# Setting up for Plugin Development

1. To develop a new GeoIPS plugin, first {ref}`install GeoIPS<installation>` and ensure
   that you have your environment enabled and all environment variables set as described in
   the installation instructions.

2. Then, choose a name for your package. By contention the package name should:

   * be all lower case
   * start with a letter
   * contain only letters, numbers, and underscores

   From here on, anywhere `@package@` is used should be replaced with your chosen package
   name.

3. Clone the `template_basic_plugin` repository, rename it, and remove the link to github.

   ```
   cd $GEOIPS_PACKAGES_DIR
   git clone --no-tags --single-branch https://github.com/NRLMMD-GEOIPS/template_basic_plugin.git

   # Replace @package@ with your package name, removing the @s
   mv template_basic_plugin @package@
   cd $MY_PKG_NAME
   git remote remove origin template_basic_plugin.git
   ```

4. Update readme.md

   The `readme.md` file describes your plugin package and should be updated to match your
   package. To do this, edit `README.md` to:

   * Replace all instances of `@package@` with your package name.
   * Search for all remaining `@` within the file and follow the included instructions to
     update the readme appropriately.
   * Remove all lines containing `@`.

5. Update pyproject.toml

   Installing a Python package requires metadata that describes the package and how to
   install it (such as package name, description, license, dependencies, and other
   configuration and build details). GeoIPS uses `pyproject.toml` to define this
   information. Additionally, we make GeoIPS aware of plugin packages using
   `entry-points`.

   To update `pyproject.toml` for your package, edit the file to:

   * Update `@package@` to your package name.
   * Update `my_package` to your package name.
   * Add any python package depenencies to the `tool.poetry.dependencies` section.

6. Add and commit your changes.

   ```
   git add README.md pyproject.toml
   git commit -m "Updated name of template plugin package to mine"
   ```

7. Install your package using the changes you just made.

   Note: Any time you edit `pyproject.toml`, you must reinstall your package. Without
   doing this, GeoIPS will not be aware of your new changes, since it will be in the
   previous install state, which doesn't include any new updates to this file.

   ```
   pip install -e $MY_PKG_DIR
   ```

   The `-e` portion of the command above means 'editable', so we can edit the package
   after it is installed and changes will be reflected in the installed package. Again,
   the only time you must reinstall is when you edit `pyproject.toml`, which
   generally only occurs when you create new class based plugins, and must add them as
   entry-points to `pyproject.toml`. This is further discussed in the
   {ref}`Algorithms Section<add-an-algorithm>`.
