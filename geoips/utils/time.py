# # # This source code is subject to the license referenced at
# # # https://github.com/NRLMMD-GEOIPS.

"""GeoIPS datetime helpers."""

import calendar
from datetime import datetime, timezone

import numpy as np
from cftime import num2pydate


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
