# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""GeoIPS datetime helpers."""

import calendar
import logging
from datetime import datetime, timezone, timedelta

import numpy as np
from cftime import num2pydate

LOG = logging.getLogger(__name__)


def get_posix_from_datetime(dt):
    """Return the POSIX timestamp in seconds.

    Parameters
    ----------
    dt : datetime.datetime
        datetime object to convert to posix timestamp

    Returns
    -------
    long
        representing seconds since 1 January 1970 at 00Z (epoch seconds)
    """
    return calendar.timegm(dt.timetuple())


def get_datetime_from_datetime64(dt64):
    """Get a python datetime object from a numpy datetime64 object.

    Parameters
    ----------
    dt64 : numpy.datetime64'
        numpy.datetime64 object

    Returns
    -------
    datetime.datetime
        Python datetime object

    Notes
    -----
    Backwards compatible with numpy versions
    """
    # Scaling issues resolved as of numpy 2.x.
    # numpy < 2 appeared to think ALL datetime64 objects were of
    # units nanoseconds, even if the dtype was seconds, so previously
    # we used a hard coded scale factor of 1e-9 at all times. numpy 2
    # appears to store the datetime64 object based on the specified
    # units, so cash as datetime64[s], then int.
    dt64_seconds = dt64.astype("datetime64[s]").astype(int)
    return datetime.fromtimestamp(dt64_seconds, timezone.utc).replace(tzinfo=None)


def array_to_time(inarr, mask, epoch="seconds since 1990-01-01 00:00:00"):
    """Convert a input array (inarr) with a bool mask (mask) to datetime.

    Notes
    -----
    Uses a nan mask on the array to convert real values.
    """
    dt64_arr = np.full(inarr.shape, np.datetime64("nat"), dtype="datetime64[ns]")
    dt64_arr[~mask] = num2pydate(inarr[~mask], epoch)
    return dt64_arr


def utcnow_naive() -> datetime:
    """Return a timezone-naive version of the current UTC time.

    Notes
    -----
    Intended as a replacement for the prior `datetime.utcnow()`, where timezone-naive
    datetimes are still assumed and/or required.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


def safe_format_timestamp(timestamp, field_name):
    """Return an ISO-formatted timestamp string from a datetime or None."""
    if timestamp is None:
        return None
    if not isinstance(timestamp, datetime):
        raise TypeError(
            f"{field_name} must be a datetime.datetime instance or None. "
            f"Got {type(timestamp).__module__}.{type(timestamp).__name__}."
        )
    return timestamp.isoformat()


def output_process_times(log, process_datetimes, num_jobs=None, job_str="GeoIPS 2"):
    """Calculate and print the process times from the process_datetimes dictionary.

    Parameters
    ----------
    log : logging.Logger
        Logging instance to use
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
    if "overall_end" in process_datetimes and "overall_start" in process_datetimes:
        log.info(
            "Total Time %s: %s Num jobs: %s",
            process_datetimes["overall_end"] - process_datetimes["overall_start"],
            num_jobs,
            job_str,
        )
    for process_name in process_datetimes.keys():
        if process_name in ["overall_start", "overall_end"]:
            continue
        if "end" in process_datetimes[process_name]:
            log.info(
                "    SUCCESS Process Time %s: %-20s: %s",
                job_str,
                process_name,
                process_datetimes[process_name]["end"]
                - process_datetimes[process_name]["start"],
            )
        elif "fail" in process_datetimes[process_name]:
            log.info(
                "    FAILED  Process Time %s: %-20s: %s",
                job_str,
                process_name,
                process_datetimes[process_name]["fail"]
                - process_datetimes[process_name]["start"],
            )
        else:
            log.info("    MISSING Process Time %s: %s", job_str, process_name)


def minrange(start_date, end_date):
    """Check one minute at a time."""
    # log.info('in minrange')
    tr = end_date - start_date
    mins = int((tr.seconds + tr.days * 86400) / 60)
    LOG.info("%s", mins)
    for n in range(mins):
        yield start_date + timedelta(seconds=(n * 60))


def daterange(start_date, end_date):
    """Check one day at a time.

    If end_date - start_date is between 1 and 2, days will be 1,
    and range(1) is 0. So add 2 to days to set range.
    """
    # log.info('in minrange')
    tr = end_date - start_date
    for n in range(tr.days + 2):
        yield start_date + timedelta(n)


def hourrange(start_date, end_date):
    """Check one hour at a time."""
    LOG.info("in hourrange")
    tr = end_date - start_date
    for n in range(tr.days * 24 + tr.seconds / 3600):
        yield start_date + timedelta(seconds=(n * 3600))


def floor_minute(datetime_obj):
    """Remove seconds and microseconds from datetime object.

    Parameters
    ----------
    datetime_obj : datetime.datetime
        datetime

    Returns
    -------
    datetime.datetime
        datetime with no seconds/microseconds
    """
    second = datetime_obj.second
    micro = datetime_obj.microsecond
    return datetime_obj - timedelta(seconds=second, microseconds=micro)
