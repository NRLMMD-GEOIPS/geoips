# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for merging granules into a single data array.

These utilities can apply to potentially different data sources -
spanning a variety of sensors and platforms into a single final
dataset.

Contents moved in v2.0.0 to geoips.utils.time and geoips.utils.paths as appropriate;
this file remains, but deprecated, for backwards compatibility.
"""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.time
import geoips.utils.paths


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.time instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def minrange(start_date, end_date):
    """Check one minute at a time."""
    return geoips.utils.time.minrange(start_date=start_date, end_date=end_date)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.time instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def daterange(start_date, end_date):
    """Check one day at a time.

    If end_date - start_date is between 1 and 2, days will be 1,
    and range(1) is 0. So add 2 to days to set range.
    """
    return geoips.utils.time.daterange(start_date=start_date, end_date=end_date)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.time instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def hourrange(start_date, end_date):
    """Check one hour at a time."""
    return geoips.utils.time.hourrange(start_date=start_date, end_date=end_date)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.paths instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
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
    return geoips.utils.paths.find_datafiles_in_range(
        sector_name=sector_name,
        platform_name=platform_name,
        source_name=source_name,
        min_time=min_time,
        max_time=max_time,
        basedir=basedir,
        product_name=product_name,
        every_min=every_min,
        verbose=verbose,
        time_format=time_format,
        actual_datetime=actual_datetime,
        single_match=single_match,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.paths instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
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
    return geoips.utils.paths.get_matching_files(
        primary_sector_name=primary_sector_name,
        subsector_names=subsector_names,
        platforms=platforms,
        sources=sources,
        max_time_diffs=max_time_diffs,
        basedir=basedir,
        merge_datetime=merge_datetime,
        product_name=product_name,
        time_format=time_format,
        buffer_mins=buffer_mins,
        verbose=verbose,
        single_match=single_match,
    )


deprecation.deprecate_module(
    """
    Component: data_manipulations Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
