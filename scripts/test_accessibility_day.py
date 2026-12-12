"""Tests for the accessibility service day and departures."""

import datetime as dt
import itertools
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

pytest.importorskip('numpy')

from accessmetrics.service_day import (  # noqa: E402  # after the importorskip guard
    core_departures,
    pick_service_day,
    supplement_departure,
)

# A Tuesday: offset 27 is a Monday, offset 28 the Tuesday after it.
START = dt.date.fromisoformat('2026-12-15')
FEED_INFO = 'feed_start_date,feed_end_date\n20261215,20271215\n'
WINDOW_LAST = 27
WEEKEND = 5
MINUTES = 15
CORE_COUNT = 9
CORE_FIRST_ISO = '2026-12-15T07:00'
CORE_LAST_ISO = '2026-12-15T09:00'


def table(header: str, rows: list) -> str:
    """Return a CSV member: the header, then the rows."""
    return '\n'.join([header, *rows, ''])


def calendar_rows(dates: dict) -> list:
    """Return calendar_dates rows from {offset: [service]}."""
    return [
        f'{svc},{key(day)},1' for day, svcs in dates.items() for svc in svcs
    ]


def trip_rows(trips: dict) -> list:
    """Return trips rows from {trip: service}."""
    return [f'{trip},{svc},R1' for trip, svc in trips.items()]


def stop_rows(stops: dict) -> list:
    """Return stop_times rows from {trip: stop count}."""
    return [
        f'{trip},{num}' for trip, count in stops.items() for num in range(count)
    ]


def write_feed(tmp_path: Path, trips: dict, stops: dict, dates: dict) -> Path:
    """Build a tiny GTFS zip from trips, stop counts and service dates."""
    members = {
        'feed_info.txt': FEED_INFO,
        'calendar_dates.txt': table(
            'service_id,date,exception_type',
            calendar_rows(dates),
        ),
        'trips.txt': table(
            'trip_id,service_id,route_id',
            trip_rows(trips),
        ),
        'stop_times.txt': table('trip_id,stop_sequence', stop_rows(stops)),
    }
    path = tmp_path / 'feed.zip'
    with zipfile.ZipFile(path, 'w') as feed:
        for name, text in members.items():
            feed.writestr(name, text)
    return path


def key(offset: int) -> str:
    """Return the GTFS date string `offset` days after the feed start."""
    return (START + dt.timedelta(days=offset)).strftime('%Y%m%d')


def after(offset: int) -> dt.date:
    """Return the date `offset` days after the feed start."""
    return START + dt.timedelta(days=offset)


def test_service_day_skips_busier_weekend(tmp_path):
    """A busier Sunday loses to a quieter Tuesday."""
    feed = write_feed(
        tmp_path,
        {'t1': 'wk', 't2': 'we', 't3': 'we'},
        {'t1': 2, 't2': 5, 't3': 5},
        {0: ['wk'], WEEKEND: ['we']},
    )
    assert pick_service_day(feed).day == START
    assert pick_service_day(feed).departures == 2


def test_service_day_tie_takes_earliest(tmp_path):
    """Equal totals resolve to the earlier date."""
    dates = {2: ['s'], 1: ['s']}
    feed = write_feed(tmp_path, {'t1': 's'}, {'t1': 3}, dates)
    assert pick_service_day(feed).day == after(1)


def test_service_day_ignores_dates_beyond_window(tmp_path):
    """Offset 28 is outside the window, offset 27 is inside."""
    trips = {'t1': 'small', 't2': 'big', 't3': 'big'}
    stops = {'t1': 1, 't2': 2, 't3': 2}
    outside = write_feed(
        tmp_path,
        trips,
        stops,
        {1: ['small'], WINDOW_LAST + 1: ['big']},
    )
    assert pick_service_day(outside).day == after(1)
    inside = write_feed(
        tmp_path,
        trips,
        stops,
        {1: ['small'], WINDOW_LAST: ['big']},
    )
    assert pick_service_day(inside).day == after(WINDOW_LAST)


def test_departures_count_active_trips(tmp_path):
    """Active trips of 3 and 4 stops count 7; the inactive one adds nothing."""
    feed = write_feed(
        tmp_path,
        {'t1': 'on', 't2': 'on', 't3': 'off'},
        {'t1': 3, 't2': 4, 't3': 9},
        {0: ['on']},
    )
    assert pick_service_day(feed).departures == 7


def test_no_weekday_departures_raises(tmp_path):
    """A weekend-only feed raises; there is no fallback day."""
    dates = {WEEKEND: ['s']}
    feed = write_feed(tmp_path, {'t1': 's'}, {'t1': 2}, dates)
    with pytest.raises(ValueError, match='departures'):
        pick_service_day(feed)


def test_missing_feed_start_date_raises(tmp_path):
    """Without feed_start_date the window has no anchor."""
    path = tmp_path / 'feed.zip'
    with zipfile.ZipFile(path, 'w') as feed:
        feed.writestr('calendar_dates.txt', 'service_id,date,exception_type\n')
    with pytest.raises(ValueError, match='feed_start_date'):
        pick_service_day(path)


def test_core_departures():
    """Nine departures from 07:00 to 09:00, 15 minutes apart."""
    times = core_departures(START)
    steps = {later - earlier for earlier, later in itertools.pairwise(times)}
    assert len(times) == CORE_COUNT
    assert times[0] == dt.datetime.fromisoformat(CORE_FIRST_ISO)
    assert times[-1] == dt.datetime.fromisoformat(CORE_LAST_ISO)
    assert steps == {dt.timedelta(minutes=MINUTES)}


def test_supplement_starts_with_core():
    """The supplement window opens at the first core minute."""
    assert supplement_departure(START) == dt.datetime.fromisoformat(
        CORE_FIRST_ISO,
    )
