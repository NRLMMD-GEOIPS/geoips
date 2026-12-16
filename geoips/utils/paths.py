# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Filesystem path helpers used across GeoIPS."""

# Python Standard Libraries
from datetime import timedelta
import logging
import os
from pathlib import Path

from geoips.utils.time import minrange

LOG = logging.getLogger(__name__)


def path_exists(path: str | Path) -> bool:
    """Return True if a filesystem path exists.

    Parameters
    ----------
    file_path : str
        File or Directory path to evaluate. This could be a file, directory, or other
         filesystem object.

    Returns
    -------
    bool
        True if `path` exists on the filesystem, otherwise False.
    """
    return Path(path).exists()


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
    if not paths:
        return []
    ordered_paths = []
    unordered_paths = []
    paths = [Path(os.path.expandvars(p)) for p in paths]
    for i, path in enumerate(paths):
        other_paths = paths[:i] + paths[i + 1 :]
        if all([path not in other_path.parents for other_path in other_paths]):
            # path not in other paths, least specific already
            ordered_paths.append(path)
        else:
            # path in other path, needs more sorting
            unordered_paths.append(path)
    return ordered_paths + order_paths_from_least_to_most_specific(unordered_paths)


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
    new_list = []
    # Go through each element in the list
    for val in replace_list:
        try:
            new_list.append(
                replace_geoips_paths(
                    val,
                    curly_braces=curly_braces,
                )
            )
        except TypeError:
            # Otherwise, just put the current element back
            new_list.append(val)
            continue
    return new_list


def replace_geoips_paths_in_dict(replace_dict, curly_braces=False):
    """Replace geoips paths in every path-based element within a dictionary."""
    dump_dict = replace_dict.copy()
    for key in replace_dict:
        # If this is a string, and it contains "/", replace the geoips paths.
        if isinstance(replace_dict[key], str) and "/" in replace_dict[key]:
            dump_dict[key] = replace_geoips_paths(replace_dict[key])
        # If this is a list, go through each element and replace geoips paths if
        # applicable.
        if isinstance(replace_dict[key], list):
            dump_dict[key] = replace_geoips_paths_in_list(
                replace_dict[key], curly_braces
            )
    return dump_dict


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
    # Internal import to only raise deprecation when used
    # TODO: if this function is needed going forward, refactor to new config approach
    from geoips.filenames.base_paths import PATHS as geoips_paths

    # Allow multiple sets of base_path replacements

    # These are the environment variables that are specified in base_paths.py.
    # Eventually we will want to pull these directly from the environment config,
    # for now explicitly list env vars here.

    # Replace all specified output paths to ensure test consistency.  This ensures
    # any test outputs contain only the GEOIPS_OUTDIRS environment variable and
    # no custom environment specific env vars.
    # See geoips/geoips/filenames/base_paths.py for more information on
    # GEOIPS_REPLACE_OUTPUT_PATHS
    # Append $ to each env var
    replace_paths = [
        f"${gpath}" for gpath in geoips_paths["GEOIPS_REPLACE_OUTPUT_PATHS"]
    ]
    # Now replace non-output-path based environment vars.
    # This must match the ordering in the list in tests/utils/check_output_file_list.sh
    replace_paths += [
        "$GEOIPS_OUTDIRS",
        "$GEOIPS_PACKAGES_DIR",
        "$GEOIPS_TESTDATA_DIR",
        "$GEOIPS_DEPENDENCIES_DIR",
        "$GEOIPS_BASEDIR",
    ]

    paths_to_be_replaced = [Path(os.path.expandvars(p)) for p in replace_paths]
    ordered_path_envvar_dict = {
        replace_paths[paths_to_be_replaced.index(replace_path)]: replace_path
        for replace_path in order_paths_from_least_to_most_specific(
            paths_to_be_replaced
        )
    }

    path = Path(os.path.expandvars(path))

    # Replace full paths with environment variables
    for env_var, replace_path in ordered_path_envvar_dict.items():
        if replace_path in path.parents:
            env_var = env_var.replace("$", "")
            return str(path).replace(
                str(replace_path),
                f"${{{env_var}}}" if curly_braces else f"${env_var}",
            )
    return str(path)


def netcdf_write_filename(
    basedir,
    product_name,
    source_name,
    platform_name,
    sector_name,
    product_datetime,
    time_format,
):
    """Return netcdf filename according to expected format.

    Notes
    -----
    This was an unimplemented function found in ``find_datafiles_in_range``, originally
    imported from ``geoips.filenames.product_filenames``, a non-existant (as of 1.20.0)
    path. Included here to resolve IDE hinting, but the utility functions which rely on
    it (e.g. ``get_matching_files``) are expected to fail, just as they would have
    previously.
    """
    raise NotImplementedError


def find_datafiles_in_range(
    sector_name,
    platform_name,
    source_name,
    min_time,
    max_time,
    basedir,
    product_name,
    every_min=True,
    verbose=False,
    time_format="%H%M",
    actual_datetime=None,
    single_match=False,
):
    """Find datafiles from a specified set of parameters.

    Parameters
    ----------
    sector_name : str
        Sector of interest
    platform_name : str
        platform of interest
    source_name : str
        Source of interest
    min_time : datetime.datetime
        Minimum time to search
    max_time : datetime.datetime
        Maximum time to search
    basedir : str
        Base directory to search
    product_name : str
        Product of interest
    every_min : bool, optional
        Check every minute, by default True
    verbose : bool, optional
        Print a lot of log output during the search, by default False
    time_format : str, optional
        Format of time information in filenames, by default "%H%M"
    actual_datetime : datetime.datetime, optional
        Actual datetime of the requested data, required if single_match is
        True, by default None
    single_match : bool, optional
        Only return the closest matching file if True, else return all
        matching files, by default False

    Returns
    -------
    list of str
        List of all filenames matching the given parameters
        (list of length 1 if single_match is True, all matching files
        if single_match is false)
    """
    LOG.info(
        "Finding %s %s %s files between %s and %s",
        sector_name,
        platform_name,
        source_name,
        min_time,
        max_time,
    )
    from glob import glob

    fnames = []
    first = True
    min_timediff = 10000000
    if (min_time - max_time) < timedelta(minutes=30) or every_min is True:
        for sdt in minrange(min_time, max_time):
            ncdf_fname = netcdf_write_filename(
                basedir,
                product_name=product_name,
                source_name=source_name,
                platform_name=platform_name,
                sector_name=sector_name,
                product_datetime=sdt,
                time_format=time_format,
            )
            ncdf_fnames = glob(ncdf_fname)
            if first:
                LOG.info("First path: %s", ncdf_fname)
                first = False
            if verbose:
                LOG.info("Checking %s", ncdf_fname)
            if ncdf_fnames:
                if (
                    single_match is True
                    and abs((sdt - actual_datetime).seconds) < min_timediff
                ):
                    min_timediff = (sdt - actual_datetime).seconds
                    LOG.info(
                        "    Adding %s, min_timediff now %s", ncdf_fnames, min_timediff
                    )
                    fnames = ncdf_fnames
                if single_match is not True:
                    LOG.info("    Adding %s", ncdf_fnames)
                    fnames += ncdf_fnames

    return fnames


def get_matching_files(
    primary_sector_name,
    subsector_names,
    platforms,
    sources,
    max_time_diffs,
    basedir,
    merge_datetime,
    product_name,
    time_format="%H%M",
    buffer_mins=30,
    verbose=False,
    single_match=False,
):
    """Given the current set of parameters, find all matching files.

    Given the current primary sector, and associated subsectors, platforms,
    and sources, find all matching files.

    Parameters
    ----------
    primary_sector_name : str
        The final sector that all data will be stitched into.
        ie 'GlobalGlobal'
    subsector_names : list of str
        List of all subsectors that will be merged into the final sector.
        (potentially including the full primary_sector_name.)
        ie ['GlobalGlobal', 'GlobalAntarctic', 'GlobalArctic']
    platforms : list of str
        List of all desired platforms.
        platforms, sources, and max_time_diffs correspond to one another
        and should be the same length and in the same order.
    sources : list of str
        List of all desired sources.
        platforms, sources, and max_time_diffs correspond to one another
        and should be the same length and in the same order.
    max_time_diffs : list of int
        Minutes. List of allowed time diffs for given platform/source. Matches
        max_time_diff before the requested merge_datetime argument.
        platforms, sources, and max_time_diffs correspond to one another
        and should be the same length and in the same order.
    basedir : str
        Base directory in which to look for the matching files.
    merge_datetime : datetime
        Attempt matching max_time_diff prior to merge_datetime
    product_name : str
        product_name string found in matching files
    time_format : str, optional
        Requested time format for filenames (strptime format string),
        by default '%H%M'
    verbose : bool, optional
        Print a lot of log output during the search, by default False
    single_match : bool, optional
        Only return the closest matching file if True, else return all
        matching files, by default False

    Returns
    -------
    list of str
        List of all filenames matching the given parameters
        (list of length 1 if single_match is True, all matching files
        if single_match is false)
    """
    from datetime import timedelta

    # MLS1 prev_files should be a dictionary with primary sector names as keys
    # - otherwise it will not work.
    prev_files = []
    actual_datetime = None
    if single_match is True:
        actual_datetime = merge_datetime

    # Go through the list of platforms / sources / allowed time diffs to find
    # the appropriate files for each data type
    for platform, source, time_diff in zip(platforms, sources, max_time_diffs):
        # Go through the list of all subsectors needed to merge into the primary
        # sector listed above
        for currsectname in subsector_names:
            # Get the sector name from the current subsector.
            LOG.info("Checking %s %s %s %s", currsectname, platform, source, time_diff)
            curr_verbose = verbose
            # if platform == 'npp':
            #     curr_verbose=False

            # Use the time/source/platform/sector name to find the desired
            # matching files.
            # MLS1 This should be prev_files[primary_sector_name]
            prev_files += find_datafiles_in_range(
                currsectname,
                platform,
                source,
                merge_datetime - timedelta(minutes=time_diff),
                merge_datetime + timedelta(minutes=buffer_mins),
                basedir=basedir,
                product_name=product_name,
                every_min=True,
                verbose=curr_verbose,
                time_format=time_format,
                actual_datetime=actual_datetime,
                single_match=single_match,
            )
    return prev_files


def remove_duplicates(fnames, remove_files=False):
    """Remove duplicate files from all filenames included in dict fnames.

    Parameters
    ----------
    fnames : dict
        Dictionary with individual filenames as keys, and a field named
        "filename_formatter" which indicates the filename format used to
        generate the given filename.
    remove_files : bool, optional
        Specify whether to remove files (True), or just list what would have
        been removed, default to False

    Returns
    -------
    removed_files : list
        List of files that were removed.
    saved_files : list
        List of files that were not removed.
    """
    removed_files = []
    saved_files = []
    from geoips.interfaces import filename_formatters
    from importlib import import_module

    for fname in fnames:
        if "filename_formatter" not in fnames[fname]:
            LOG.info("SKIPPING %s, no filename_formatter defined", fname)
            saved_files += [fname]
            continue
        filename_formatter = fnames[fname]["filename_formatter"]
        fname_fmt_plugin = filename_formatters.get_plugin(
            fnames[fname]["filename_formatter"]
        )
        if hasattr(
            import_module(fname_fmt_plugin.__module__),
            f"{filename_formatter}_remove_duplicates",
        ):
            fnamer_remove_dups = getattr(
                import_module(fname_fmt_plugin.__module__),
                f"{filename_formatter}_remove_duplicates",
            )
            curr_removed_files, curr_saved_files = fnamer_remove_dups(
                fname, remove_files=remove_files
            )
            removed_files += curr_removed_files
            saved_files += curr_saved_files
        else:
            LOG.warning(
                "SKIPPING DUPLICATE REMOVAL no "
                f"{filename_formatter}_remove_duplicates defined"
            )

    return removed_files, saved_files
