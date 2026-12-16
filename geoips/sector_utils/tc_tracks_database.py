# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""Utilities for creating a database of tropical cyclone tracks."""

from typing_extensions import deprecated

from geoips import deprecation
import geoips.utils.sectors.tc_tracks_database

TC_DECKS_DB = deprecation.deprecate_instance(
    geoips.utils.sectors.tc_tracks_database.TC_DECKS_DB,
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)
TC_DECKS_DIR = deprecation.deprecate_instance(
    geoips.utils.sectors.tc_tracks_database.TC_DECKS_DIR,
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def open_tc_db(dbname=TC_DECKS_DB):
    """Open the TC Decks Database, create it if it doesn't exist."""
    # Make sure the directory exists.  If the db doesn't exist,
    # the sqlite3.connect command will create it - which will
    # fail if the directory doesn't exist.
    return geoips.utils.sectors.tc_tracks_database.open_tc_db(dbname=dbname)


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def check_db(filenames=None, process=False):
    """Check TC database for passed filenames.

    filenames is a list of filenames and directories. if a list element is a
    string directory name, it expands to list of files in dir.
    """
    return geoips.utils.sectors.tc_tracks_database.check_db(
        filenames=filenames, process=process
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def update_fields(tc_trackfilename, cc, conn, process=False):
    """Update fields in TC track database with passed tc_trackfilename."""
    return geoips.utils.sectors.tc_tracks_database.update_fields(
        tc_trackfilename=tc_trackfilename,
        cc=cc,
        conn=conn,
        process=process,
    )


@deprecation.deprecate_callable()
@deprecated(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Import from geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    category=None,
)
def get_all_storms_from_db(
    start_datetime,
    end_datetime,
    tc_spec_template=None,
    trackfile_parser=None,
    include_track_files=False,
):
    """Get all entries from all storms within a specific range of time from the TC DB.

    Parameters
    ----------
    start_datetime : datetime.datetime
        Start time of desired range
    end_datetime : datetime.datetime
        End time of desired range

    Returns
    -------
    list of pyresample Area Definitions
        List of pyresample Area Definitions, each storm location that falls
        within the desired time range.

    Examples
    --------
    >>> startdt = datetime.strptime('20200216', '%Y%m%d')
    >>> enddt = datetime.strptime('20200217', '%Y%m%d')
    >>> get_storm_from_db(startdt, enddt)
    """
    return geoips.utils.sectors.tc_tracks_database.get_all_storms_from_db(
        start_datetime=start_datetime,
        end_datetime=end_datetime,
        tc_spec_template=tc_spec_template,
        trackfile_parser=trackfile_parser,
        include_track_files=include_track_files,
    )


deprecation.deprecate_module(
    """
    Component: sector_utils Utilities
    Reference Issue: https://github.com/NRLMMD-GEOIPS/geoips/issues/1561
    Replacement: Use geoips.utils.sectors.tc_tracks_database instead
    Deprecated In: 2.0.0
    Removal In: 2.2.0
    """,
    __name__,
)
