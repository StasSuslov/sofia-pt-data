"""Commercial speed on a synthetic straight line with a known answer."""

import datetime as dt
import gzip
import json
import zipfile

import pytest
from commercial_speed import weekdays
from commercialspeed.day import measure_day
from commercialspeed.line import build_line
from commercialspeed.runs import Run
from commercialspeed.summary import summarise
from commercialspeed.track import build_track, passage_time

DATE = '2026-11-04'
LAT = 42.7
# Stops every 0.01 degrees of longitude, about 817 m apart at this latitude.
LONS = (23.3, 23.31, 23.32, 23.33, 23.34)
STEP_S = 45
LINK_S = 180  # observed: four fixes per link
STEPS = 16  # over four links
STEP_LON = 0.0025  # a quarter of a link
SCHEDULED_KMH = 24.5  # 817 m in 120 s
WEEKDAYS = 21
SCHEDULED_LINK_S = 120
SCHEDULED_KMH_OVER_OBSERVED = LINK_S / SCHEDULED_LINK_S


def _csv(header: str, rows: list) -> str:
    lines = [','.join(map(str, row)) for row in rows]
    return '\n'.join((header, *lines))


def _calls(trip_id: str) -> list:
    clocks = ('08:00:00', '08:02:00', '08:04:00', '08:06:00', '08:08:00')
    return [
        (trip_id, clock, f's{index}', index)
        for index, clock in enumerate(clocks)
    ]


def _trip_tables(trip_ids: tuple) -> dict:
    trips = [(trip_id, 'r', 'wk', 'sh') for trip_id in trip_ids]
    calls = [row for trip_id in trip_ids for row in _calls(trip_id)]
    return {
        'trips.txt': _csv('trip_id,route_id,service_id,shape_id', trips),
        'stop_times.txt': _csv(
            'trip_id,arrival_time,stop_id,stop_sequence',
            calls,
        ),
        'routes.txt': _csv('route_id,route_type', [('r', 0)]),
        'calendar_dates.txt': _csv(
            'service_id,date,exception_type',
            [('wk', '20261104', 1)],
        ),
    }


def _place_tables() -> dict:
    stops = [(f's{index}', LAT, lon) for index, lon in enumerate(LONS)]
    points = [('sh', index, LAT, lon) for index, lon in enumerate(LONS)]
    header = 'shape_id,shape_pt_sequence,shape_pt_lat,shape_pt_lon'
    return {
        'stops.txt': _csv('stop_id,stop_lat,stop_lon', stops),
        'shapes.txt': _csv(header, points),
    }


def _write_feed(path, trip_ids: tuple) -> None:
    members = _trip_tables(trip_ids) | _place_tables()
    with zipfile.ZipFile(path, 'w') as feed:
        for name, text in members.items():
            feed.writestr(name, text)


def _fixes(skip: tuple = ()) -> dict:
    """One fix every 45 s from the first stop to the last, minus `skip`."""
    return {
        step * STEP_S: (LAT, LONS[0] + step * STEP_LON)
        for step in range(STEPS + 1)
        if step not in skip
    }


def _record(trip_id: str, timestamp: int, position: tuple) -> str:
    return json.dumps({
        'trip_id': trip_id,
        'vehicle_id': 'v',
        'vehicle_ts': timestamp,
        'lat': position[0],
        'lon': position[1],
    })


def _write_day(data_dir, fixes_by_trip: dict) -> None:
    records = [
        _record(trip_id, *fix)
        for trip_id, fixes in fixes_by_trip.items()
        for fix in fixes.items()
    ]
    with gzip.open(data_dir / f'{DATE}.jsonl.gz', 'wt') as day_file:
        day_file.write('\n'.join(records))


@pytest.fixture
def day(tmp_path):
    """Three scheduled trips and a renumbered one, 'late', from next feed."""
    static = tmp_path / 'static'
    static.mkdir()
    _write_feed(static / f'gtfs_{DATE}.zip', ('seen', 'gappy', 'unseen'))
    _write_feed(static / 'gtfs_2026-11-05.zip', ('late',))
    # Fixes 5 to 9 missing leaves 270 s without a position.
    gappy = _fixes((5, 6, 7, 8, 9))
    _write_day(tmp_path, {'seen': _fixes(), 'gappy': gappy, 'late': _fixes()})
    return measure_day(tmp_path, DATE)


def test_only_fully_observed_trips_count(day):
    """A trip with a hole drops out; the next snapshot resolves 'late'."""
    assert len(day.scheduled) == 3
    assert len(day.observed) == 2
    assert day.notes['observed, next snapshot', '0'] == 1


def test_speeds_cover_second_to_next_to_last_stop(day):
    """Two links of 817 m: 120 s each by the timetable, 180 s observed."""
    total = summarise([day], '0').total
    assert total.scheduled == pytest.approx(SCHEDULED_KMH, abs=0.1)
    ratio = total.scheduled / total.observed
    assert ratio == pytest.approx(SCHEDULED_KMH_OVER_OBSERVED)


def test_track_drops_impossible_fixes():
    """60 m off the shape, 30 m back and 2,500 m ahead are the limits."""
    line = build_line([(LAT, lon) for lon in LONS])
    accepted = build_track(
        line,
        {
            1: (LAT, 23.301),
            2: (42.701, 23.303),  # 111 m off
            3: (LAT, 23.3),  # 82 m back
            4: (LAT, 23.335),  # 2,780 m ahead
            5: (LAT, 23.305),
        },
    )
    assert [timestamp for timestamp, _ in accepted] == [1, 5]


@pytest.mark.parametrize(('gap_s', 'passage'), [(180, 90), (181, None)])
def test_passage_needs_close_fixes(gap_s, passage):
    """The time is linear between two fixes, and unknown across a gap."""
    assert passage_time([(0, 0), (gap_s, 2)], 1) == passage


@pytest.mark.parametrize(
    ('slow_days', 'answer'),
    [(17, 'slower'), (16, 'no difference shown')],
)
def test_answer_needs_seventeen_days(day, slow_days, answer):
    """The published rule: the same sign on at least 17 of 21 days."""
    run = Run('0', metres=1000, starts_at=0, scheduled_s=2)
    days = [
        day._replace(
            date=str(index),
            observed=[run._replace(observed_s=3 if index < slow_days else 1)],
        )
        for index in range(WEEKDAYS)
    ]
    assert summarise(days, '0').answer == answer


def test_weekdays_of_november():
    """2 to 30 November 2026 holds 21 weekdays."""
    first = dt.date.fromisoformat('2026-11-02')
    last = dt.date.fromisoformat('2026-11-30')
    assert len(weekdays(first, last)) == WEEKDAYS
