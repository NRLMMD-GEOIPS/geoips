# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""General high level utilities for geoips processing.

This module at ``geoips.geoips_utils`` has been deprecated in favor of the relocated
utilities in ``geoips.utils``.
"""

import logging
from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.cmd
import geoips.utils.generic
import geoips.utils.metadata
import geoips.utils.numeric
import geoips.utils.packages
import geoips.utils.paths
import geoips.utils.signatures
import geoips.utils.time

LOG = logging.getLogger(__name__)


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.cmd.print_cmd_output instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def print_cmd_output(
    stdout,
    stderr,
    output_log_fname=None,
    stdout_newline_replace_val=None,
    use_logging=True,
    use_print=False,
    prefix=True,
):
    """Print the command output from subprocess."""
    return geoips.utils.cmd.print_cmd_output(
        stdout=stdout,
        stderr=stderr,
        output_log_fname=output_log_fname,
        stdout_newline_replace_val=stdout_newline_replace_val,
        use_logging=use_logging,
        use_print=use_print,
        prefix=prefix,
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.cmd.call_cmd instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def call_cmd(
    cmd,
    output_log_fname=None,
    stdout_newline_replace_val=None,
    use_logging=True,
    use_print=False,
    pipe=False,
    cwd=None,
):
    """Call command using subprocess.run, and log to specified log file if requested."""
    return geoips.utils.cmd.call_cmd(
        cmd=cmd,
        output_log_fname=output_log_fname,
        stdout_newline_replace_val=stdout_newline_replace_val,
        use_logging=use_logging,
        use_print=use_print,
        pipe=pipe,
        cwd=cwd,
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.cmd.call_cmd_pipe instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def call_cmd_pipe(
    cmd,
    output_log_fname=None,
    stdout_newline_replace_val=None,
    use_logging=True,
    use_print=False,
    cwd=None,
):
    """Call command using Popen, and log to specified log file if requested."""
    return geoips.utils.cmd.call_cmd_pipe(
        cmd=cmd,
        output_log_fname=output_log_fname,
        stdout_newline_replace_val=stdout_newline_replace_val,
        use_logging=use_logging,
        use_print=use_print,
        cwd=cwd,
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def remove_empty_lines(lines, std_type):
    """Remove empty lines from stdout and stderr."""
    return geoips.utils.cmd._remove_empty_lines(lines=lines, std_type=std_type)


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.cmd.log_friendly_subprocess_stdouterr instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def log_friendly_subprocess_stdouterr(subprocess_output, std_type):
    """Make a log friendly string for either stdout or stderr.

    Parameters
    ----------
    subprocess_output : subprocess.run output
        Output of subprocess.run with check_output=True
    std_type : str
        Specify either stdout or stderr

    Returns
    -------
    str
        Log friendly string of stdout/stderr
    """
    return geoips.utils.cmd.log_friendly_subprocess_stdouterr(
        subprocess_output=subprocess_output, std_type=std_type
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.packages.get_interface_module instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_interface_module(namespace):
    """Retrieve the interface module from a given namespace.

    Since this function uses the first portion of a namespace, I.e.
    (geoips.plugin_packages --> geoips), only interfaces implemented in that exact
    package will be recognized in that namespace. This means that if developers or users
    implement new interfaces in the 'geoips.plugin_packages' namespace, they still won't
    be recognized or available for use in GeoIPS.

    To get new interfaces to work, you must implement them in a separate namespace that
    is named the same as the plugin package that implemented them. I.e.
    (splunk.plugin_packages --> splunk). Any other package that falls under that
    namespace can make use of these interfaces, as well as GeoIPS' interfaces.

    Parameters
    ----------
    namespace: str
        - The namespace containg the requested interface module. I.e.
          'geoips.plugin_packages'.
    """
    return geoips.utils.packages.get_interface_module(namespace=namespace)


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use new invocations API instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def remove_unsupported_kwargs(module, requested_kwargs):
    """Remove unsupported keyword arguments."""
    return geoips.utils.signatures._legacy_remove_unsupported_kwargs(
        module=module, requested_kwargs=requested_kwargs
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.packages.find_ascii_palette instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def find_ascii_palette(name):
    """Find ASCII palette named "name".

    Search the plugins/txt/ascii_palettes directory for ASCII palettes to use
    as colormaps.
    """
    return geoips.utils.packages.find_ascii_palette(name=name)


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.packages.find_all_txt_plugins instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def find_all_txt_plugins(subdir=""):
    """Find all txt plugins in registered plugin packages.

    Search the ``plugins`` directory of each registered plugin package for files ending
    in ``.txt``. Return list of files
    """
    return geoips.utils.packages.find_all_txt_plugins(subdir=subdir)


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.packages.load_all_yaml_plugins instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def load_all_yaml_plugins():
    """Find all YAML plugins in registered plugin packages.

    Search the ``plugins`` directory of each registered plugin package for files ending
    in ``.yaml``. Read each plugin file
    """
    return geoips.utils.packages.load_all_yaml_plugins()


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.metadata.copy_standard_metadata instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def copy_standard_metadata(orig_xarray, dest_xarray, extra_attrs=None, force=True):
    """Copy standard metadata from orig_xarray to dest_xarray.

    The values automatically copied within this method should match the required
    and optional metadata specified in the GeoIPS xarray_standards documentation.

    Parameters
    ----------
    orig_xarray : xarray.Dataset
        Original xarray to copy attributes from
    dest_xarray : xarray.Dataset
        Destination xarray to copy attributes to
    extra_attrs : list of str, optional
        Additional attributes to copy, beyond the standard metadata, by default None
    force : bool, optional
        If force is True, overwrite existing attributes, by default True

    Returns
    -------
    xarray.Dataset
        dest_xarray with standard metadata copied in place from orig_xarray.
    """
    return geoips.utils.metadata.copy_standard_metadata(
        orig_xarray=orig_xarray,
        dest_xarray=dest_xarray,
        extra_attrs=extra_attrs,
        force=force,
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.time.output_process_times instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def output_process_times(process_datetimes, num_jobs=None, job_str="GeoIPS 2"):
    """Calculate and print the process times from the process_datetimes dictionary.

    Parameters
    ----------
    process_datetimes : dict
        dictionary formatted as follows:

        * ``process_datetimes['overall_start']`` - overall start datetime of
          the entire script
        * ``process_datetimes['overall_end']`` - overall end datetime of the
          entire script
        * ``process_datetimes[process_name]['start']`` - start time of an
          individual process
        * ``process_datetimes[process_name]['end']`` - end time of an
          individual process
    """
    return geoips.utils.time.output_process_times(
        LOG, process_datetimes, num_jobs=num_jobs, job_str=job_str
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.paths.order_paths_from_least_to_most_specific instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def order_paths_from_least_to_most_specific(paths):
    """
    Orders a list of filesystem paths from least to most specific.

    This function takes a list of filesystem paths and returns a new list of paths
    ordered from the least specific (higher-level directories) to the most specific
    (subdirectories and files). It expands environmental variables in paths.

    Parameters
    ----------
    paths : list of str or pathlib.Path
        A list of filesystem paths to be ordered.

    Returns
    -------
    list of pathlib.Path
        A list of filesystem paths ordered from least to most specific.

    Examples
    --------
    >>> paths = [
    ...     '/home/user/docs/',
    ...     '/home/user/images/',
    ...     '/home/user/',
    ...     '/home/user/images/photo.jpg'
    ...     '/home/user/docs/report.txt',
    ... ]
    >>> order_paths_from_least_to_most_specific(paths)
    [PosixPath('/home/user/'),
     PosixPath('/home/user/docs/'),
     PosixPath('/home/user/images/'),
     PosixPath('/home/user/docs/report.txt'),
     PosixPath('/home/user/images/photo.jpg')]

    """
    return geoips.utils.paths.order_paths_from_least_to_most_specific(paths=paths)


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.paths.replace_geoips_paths_in_list instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def replace_geoips_paths_in_list(replace_list, curly_braces=False):
    """
    Replace GeoIPS paths with geoips settings in elements of a list.

    This function iterates over each element in the provided `replace_list`,
    attempting to replace GeoIPS paths within each element using the
    `replace_geoips_paths` function. If an element raises a `TypeError`
    when cast to a pathlib path, it is skipped.

    Parameters
    ----------
    replace_list : list
        A list of elements to process. Elements can be of any type, but only those that
        are Path-like will be processed.
    curly_braces : bool, optional
        Passed to replace_geoips_paths

    Returns
    -------
    list
        A new list containing the elements with GeoIPS paths replaced where possible.
        Elements that could not be processed are included unchanged.

    Examples
    --------
    >>> replace_geoips_paths_in_list(['/home/geoips/data/project',
    ... 'no_replacement_here'])
    ['$GEOIPS_DATA_DIR/project', 'no_replacement_here']

    See Also
    --------
    replace_geoips_paths : Function used to replace GeoIPS paths in individual elements.
    """
    return geoips.utils.paths.replace_geoips_paths_in_list(
        replace_list=replace_list, curly_braces=curly_braces
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.paths.replace_geoips_paths_in_dict instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def replace_geoips_paths_in_dict(replace_dict, curly_braces=False):
    """Replace geoips paths in every path-based element within a dictionary."""
    return geoips.utils.paths.replace_geoips_paths_in_dict(
        replace_dict=replace_dict, curly_braces=curly_braces
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.paths.replace_geoips_paths instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def replace_geoips_paths(
    path,
    curly_braces=False,
):
    """Replace specified sub-paths in path with related environment variable names.

    This function replaces paths in the provided path with their corresponding
    environment variable names. This is useful for generating output paths
    or metadata that are independent of specific installation directories.

    For example, it can replace:

    - ``'/home/user/geoproc/geoips_packages'`` with ``'$GEOIPS_PACKAGES_DIR'``
    - ``'/home/user/geoproc/geoips_outdirs'`` with ``'$GEOIPS_OUTDIRS'``
    - ``'/home/user/geoproc'`` with ``'$GEOIPS_BASEDIR'``

    Parameters
    ----------
    path : str or pathlib.Path
        The path in which to replace base paths.
    curly_braces : bool, default=False
        If `True`, includes curly braces in the environment variables
        (e.g., ``'${GEOIPS_BASEDIR}'``),
        otherwise excludes them (e.g., ``'$GEOIPS_BASEDIR'``).

    Returns
    -------
    str
        The path with specified base paths replaced with environment variable names.

    Notes
    -----
    The function iterates over the provided `replace_paths` in reverse order
    (from most specific to least specific) and replaces the first matching base
    path in the given `path` with the corresponding environment variable name.

    Examples
    --------
    >>> path = '/home/user/geoproc/geoips_packages/module/file.py'
    >>> replace_geoips_paths(path)
    '$GEOIPS_PACKAGES_DIR/module/file.py'
    """
    return geoips.utils.paths.replace_geoips_paths(path=path, curly_braces=curly_braces)


@deprecated(
    """
    Component: xarray utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    Replacement: Use xarray accessor utilities instead
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_required_geoips_xarray_attrs():
    """Interface deprecated v2.0."""
    required_xarray_attrs = [
        "source_name",
        "platform_name",
        "data_provider",
        "start_datetime",
        "end_datetime",
    ]
    return required_xarray_attrs


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.generic.merge_nested_dicts instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def merge_nested_dicts(dest, src, in_place=True, replace=False):
    """Perform an in-place merge of src into dest.

    Performs an in-place merge of src into dest while preserving any values that already
    exist in dest.
    """
    return geoips.utils.generic.merge_nested_dicts(
        dest=dest, src=src, in_place=in_place, replace=replace
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.packages.expose_geoips_commands instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def expose_geoips_commands(pkg_name=None, _test_log=None, column_width=None):
    """Expose a list of commands that operate in the GeoIPS environment.

    Where, these commands are defined under 'pyproject.toml:[tool.poetry.scripts]',
    or 'pyproject.toml:[project.entry-points.console_scripts]'

    Parameters
    ----------
    pkg_name: str (default = None)
        - The name of the GeoIPS Plugin Package whose command's will be exposed.
        - If None, assume this was called via the commandline and retrieve package_name
          via that manner. Otherwise use the supplied package_name.
    _test_log: logging.Logger (default = None)
        - If provided, use this logger instead. This is added as an optional argument
          so we can check the output of this command for our Unit Tests.
    column_width: int (default = None)
        - If provided, use explicit column width for table.  By default, use
          get_terminal_size().columns // 2
    """
    return geoips.utils.packages.expose_geoips_commands(
        pkg_name=pkg_name, _test_log=_test_log, column_width=column_width
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def _get_pkg_name_and_logger(pkg_name, provided_log):
    return geoips.utils.packages._get_pkg_name_and_logger(
        pkg_name=pkg_name, provided_log=provided_log
    )


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.packages.is_editable instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def is_editable(package_name):
    """Return whether or not 'package_name' has been installed in editable mode.

    Where editable mode is a local package installed via 'pip install -e <path_to_pkg>
    and non-editable mode is a local package installed via 'pip install <pact_to_pkg>.

    If the package under package_name doesn't exist, raise a ValueError reporting that.

    Parameters
    ----------
    package_name: str
        - The name of the pip installed local package. (ie. "geoips", "recenter_tc", ..)

    Returns
    -------
    editable: bool
        - The truth value as to whether or not the package was installed in editable
          mode.
    """
    return geoips.utils.packages.is_editable(package_name=package_name)


@deprecated(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.numeric.get_numpy_seeded_random_generator instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=deprecation.GeoipsDeprecationWarning,
)
def get_numpy_seeded_random_generator():
    """
    Get a NumPy random generator seeded with a fixed value.

    Returns
    -------
    numpy.random.Generator
        A NumPy random generator initialized with a fixed seed value of 42.

    Notes
    -----
    This function returns a seeded random generator using NumPy's `default_rng`
    function with a fixed seed of 42. Using a fixed seed ensures that the
    random numbers generated by this generator will be reproducible across different
    runs. 42 was chosen because it is the answer to the universe and all things;
    that is to say: it's selection is inconsequential and any other number
    could have been chosen.

    Examples
    --------
    >>> predictable_random = get_numpy_seeded_random_generator()
    >>> predictable_random.integers(0, 10, size=5)
    array([6, 3, 7, 4, 6])  # Example output, will be the same every time

    """
    return geoips.utils.numeric.get_numpy_seeded_random_generator()


deprecation.deprecate_module(
    """
    Component: Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
