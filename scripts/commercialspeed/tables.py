"""Trips of a static snapshot, read from its tables."""

import zipfile
from collections import defaultdict
from typing import NamedTuple

from speeds.gtfs_zip import iter_csv_rows

ENCODING = 'utf-8-sig'
TRIP_ID = 'trip_id'
SERVICE_ADDED = '1'
SECONDS_PER_MINUTE = 60


class Trip(NamedTuple):
    """A trip of the timetable."""

    mode: str
    shape_id: str
    runs_today: bool
    stop_ids: tuple
    times: tuple


def seconds_of(clock: str) -> int:
    """Seconds since the service day began; GTFS hours may pass 24."""
    hours, minutes, seconds = map(int, clock.split(':'))
    return (hours * SECONDS_PER_MINUTE + minutes) * SECONDS_PER_MINUTE + seconds


def _calls(feed: zipfile.ZipFile) -> dict:
    """Map trip_id to its (stop ids, arrivals) in stop order."""
    calls = defaultdict(list)
    for row in iter_csv_rows(feed, 'stop_times.txt', ENCODING):
        calls[row[TRIP_ID]].append((
            int(row['stop_sequence']),
            row['stop_id'],
            seconds_of(row['arrival_time']),
        ))
    return {
        trip_id: tuple(zip(*sorted(rows), strict=True))[1:]
        for trip_id, rows in calls.items()
    }


def _services(feed: zipfile.ZipFile, date: str) -> set:
    # shortcut: calendar.txt is refused, Sofia ships only calendar_dates.txt;
    # read it too when a city with weekly calendars is added.
    if 'calendar.txt' in feed.namelist():
        raise ValueError(f'{feed.filename}: calendar.txt is not supported')
    added = (date.replace('-', ''), SERVICE_ADDED)
    return {
        row['service_id']
        for row in iter_csv_rows(feed, 'calendar_dates.txt', ENCODING)
        if (row['date'], row['exception_type']) == added
    }


def read_positions(feed: zipfile.ZipFile) -> dict:
    """Map stop_id to (lat, lon)."""
    positions = {}
    for row in iter_csv_rows(feed, 'stops.txt', ENCODING):
        lat, lon = row['stop_lat'], row['stop_lon']
        positions[row['stop_id']] = (float(lat), float(lon))
    return positions


def read_trips(feed: zipfile.ZipFile, trip_rows: list, date: str) -> dict:
    """Map trip_id to Trip; `date` decides which trips run that day."""
    services = _services(feed, date)
    calls = _calls(feed)
    routes = iter_csv_rows(feed, 'routes.txt', ENCODING)
    modes = {route['route_id']: route['route_type'] for route in routes}
    return {
        row[TRIP_ID]: Trip(
            modes[row['route_id']],
            row['shape_id'],
            row['service_id'] in services,
            *calls[row[TRIP_ID]],
        )
        for row in trip_rows
    }
