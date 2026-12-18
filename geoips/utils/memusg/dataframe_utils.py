# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Various utils for processing statistics.

Renamed in v2.0.0 to geoips.utils.memusg.dataframes; this file remains, but deprecated,
for backwards compatibility.
"""

from typing_extensions import deprecated

# Geoips libraries
from geoips import deprecation
from geoips.utils.memusg import dataframes


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: memusg Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.memusg.dataframes instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def print_stats(dframe, suite_name=" "):
    """Print stats to stdout.

    Parameters
    ----------
    dframe : pandas.core.frame.DataFrame
        DataFrame of statistics
    suite_name : str, optional
        Source name of stats, by default " "
    """
    return dataframes.print_stats(dframe=dframe, suite_name=suite_name)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: memusg Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.memusg.dataframes instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def create_checkpoint_dataframe(json_data, procflow_usg):
    """Create a checkpoint dataframe that incorporates stats from overall usage stats.

    Parameters
    ----------
    json_data : list
        List of json data entries
    procflow_usg : dict
        Dict of panda dataframes where each key is a different source

    Returns
    -------
    dict
        dict of panda dataframes where each key is a different source
    """
    return dataframes.create_checkpoint_dataframe(
        json_data=json_data, procflow_usg=procflow_usg
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: memusg Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.memusg.dataframes instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def sort_resource_dframe(dframe):
    """Sort resource usage statistics by sector type.

    Parameters
    ----------
    dframe : pandas.core.frame.DataFrame
        Stats

    Returns
    -------
    dict
        Dictionary of dataframes where each key is a different sector type
    """
    dataframes.sort_resource_dframe(dframe=dframe)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: memusg Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.memusg.dataframes instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def sort_resource_stats(resource_stats_dict, sort_platform=False):
    """Sort resource usage for each source by different sector types.

    Parameters
    ----------
    resource_stats_dict : dict
        Dictionary of dataframes for each source
    sort_platform : bool, optional
        Separate dataframes by platform in addition to source, by default False

    Returns
    -------
    dict
        dictionary of dataframes
    """
    return dataframes.sort_resource_stats(
        resource_stats_dict=resource_stats_dict, sort_platform=sort_platform
    )


deprecation.deprecate_module(
    """
    Component: memusg Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.memusg.dataframes instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
