"""Choice of the timetable day and the departure times routed on it."""

import datetime as dt
import zipfile
from collections import Counter
from pathlib import Path

from speeds.feedmeta import load_feed_info
from speeds.gtfs_zip import iter_csv_rows
from speeds.timetable import CSV_ENCODING, load_schedule_calendar

from accessmetrics.constants import (
    CANDIDATE_WINDOW_DAYS,
    CORE_COUNT,
    CORE_FIRST,
    CORE_STEP_MIN,
)
from accessmetrics.models import ServiceDay
from accessmetrics.stop import AccessibilityStop

FEED_DATE_FORMAT = '%Y%m%d'
ADDED = '1'  # exception_type: service added
LAST_WEEKDAY = 4  # Friday, with Monday as 0


def _service_departures(gtfs_zip: Path) -> Counter:
    """Count stop_times rows per service id in one streaming pass."""
    per_service = Counter()
    with zipfile.ZipFile(gtfs_zip) as feed:
        trip_service = {
            row['trip_id']: row['service_id']
            for row in iter_csv_rows(feed, 'trips.txt', CSV_ENCODING)
        }
        for row in iter_csv_rows(feed, 'stop_times.txt', CSV_ENCODING):
            per_service[trip_service[row['trip_id']]] += 1
    return per_service


def _feed_start(gtfs_zip: Path) -> dt.date:
    start_text = (load_feed_info(gtfs_zip).get('feed_start_date') or '').strip()
    if not start_text:
        raise ValueError(f'{gtfs_zip.name} has no feed_start_date')
    # a calendar date, no zone
    return dt.datetime.strptime(start_text, FEED_DATE_FORMAT).date()  # noqa: DTZ007


def _require_added_only(gtfs_zip: Path) -> None:
    """Refuse a feed whose calendar the shared loader would misread.

    It reads exception_type 1 of calendar_dates.txt only, which is the whole
    calendar just when calendar.txt is empty and nothing removes a service.
    """
    with zipfile.ZipFile(gtfs_zip) as feed:
        if 'calendar.txt' in feed.namelist() and any(
            iter_csv_rows(feed, 'calendar.txt', CSV_ENCODING),
        ):
            raise AccessibilityStop(
                f'{gtfs_zip.name} has weekly rules in calendar.txt, '
                'which this method does not read',
            )
        found = {
            row['exception_type']
            for row in iter_csv_rows(feed, 'calendar_dates.txt', CSV_ENCODING)
        }
    if found - {ADDED}:
        raise AccessibilityStop(
            f'{gtfs_zip.name} has calendar_dates.txt exception_type '
            f'{sorted(found - {ADDED})}, which this method does not read',
        )


def _weekday_totals(gtfs_zip: Path, start: dt.date) -> list[ServiceDay]:
    _require_added_only(gtfs_zip)
    services_by_date = load_schedule_calendar(gtfs_zip)[0]
    per_service = _service_departures(gtfs_zip)
    window = [
        start + dt.timedelta(days=offset)
        for offset in range(CANDIDATE_WINDOW_DAYS)
    ]
    return [
        ServiceDay(
            day,
            sum(
                per_service[service]
                for service in services_by_date.get(
                    day.strftime(FEED_DATE_FORMAT),
                    (),
                )
            ),
        )
        for day in window
        if day.weekday() <= LAST_WEEKDAY
    ]


def pick_service_day(gtfs_zip: Path) -> ServiceDay:
    """Return the busiest weekday in the first 28 days from feed_start_date."""
    start = _feed_start(gtfs_zip)
    totals = _weekday_totals(gtfs_zip, start)
    # max() keeps the first of equal totals, so a tie takes the earliest day
    best = max(totals, key=lambda candidate: candidate.departures)
    if best.departures == 0:
        raise ValueError(
            f'{gtfs_zip.name} has no weekday departures from {start}',
        )
    return best


def core_departures(day: dt.date) -> list[dt.datetime]:
    """Return the nine core departures of the day as naive local times."""
    first = dt.datetime.combine(day, CORE_FIRST)
    return [
        first + dt.timedelta(minutes=CORE_STEP_MIN * step)
        for step in range(CORE_COUNT)
    ]


def supplement_departure(day: dt.date) -> dt.datetime:
    """Return the start of the supplement window, the first core minute."""
    return dt.datetime.combine(day, CORE_FIRST)
