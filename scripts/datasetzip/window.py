"""The UTC window of a local-day range and the feed files inside it.

Alerts and trip-updates archives are named by UTC instant while the dataset
range is in local days, so the range is turned into a UTC window through the
city profile's timezone (never a literal zone here, CLAUDE.md D2).
"""

import datetime as dt
import re
from pathlib import Path
from typing import NamedTuple
from zoneinfo import ZoneInfo

from config import load_city_for_path


class Hit(NamedTuple):
    """One archive file inside the window and its UTC instant."""

    instant: dt.datetime
    path: Path


def utc_window(
    data_dir: Path,
    start_date: str,
    end_date: str,
) -> tuple[dt.datetime, dt.datetime]:
    """Return [start, end) in UTC for the local days start_date..end_date.

    Raises:
        ValueError: A boundary is not a whole UTC hour, so a trip-update hour
            file could straddle two local days.
    """
    zone = ZoneInfo(load_city_for_path(data_dir)['timezone'])
    first = dt.datetime.fromisoformat(start_date).replace(tzinfo=zone)
    after = dt.datetime.fromisoformat(end_date).replace(tzinfo=zone)
    window = (
        first.astimezone(dt.UTC),
        (after + dt.timedelta(days=1)).astimezone(dt.UTC),
    )
    for bound in window:
        if bound.minute or bound.second:
            raise ValueError(
                f'window boundary {bound.isoformat()} is not a whole UTC '
                'hour, trip-update hours cannot be assigned to one local day',
            )
    return window


def files_in_window(
    directory: Path,
    pattern: re.Pattern,
    ts_format: str,
    window: tuple[dt.datetime, dt.datetime],
) -> list[Hit]:
    """List regular files in directory whose name instant is in the window.

    Names that do not match pattern are ignored, as is everything below
    directory (incoming/). The name's first group is parsed with ts_format
    as UTC. A missing directory yields no hits.
    """
    if not directory.is_dir():
        return []
    hits = []
    for path in sorted(directory.iterdir()):
        match = pattern.match(path.name)
        if match and path.is_file():
            stamp = dt.datetime.strptime(match.group(1), ts_format)  # noqa: DTZ007  tz attached on the next line
            instant = stamp.replace(tzinfo=dt.UTC)
            if window[0] <= instant < window[1]:
                hits.append(Hit(instant, path))
    return hits
