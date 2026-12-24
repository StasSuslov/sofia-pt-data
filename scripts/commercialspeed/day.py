"""One day file: the trips the archive follows, and the timetable's trips."""

from collections import Counter, defaultdict
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from speeds import snapshots
from speeds.dayread import iter_records

from commercialspeed.feed import Feed
from commercialspeed.runs import observed_run, scheduled_run
from config import resolve_day_file

# route_type in routes.txt. The metro (1) has no vehicle positions.
MODES = ('0', '11', '3')


class Day(NamedTuple):
    """What one day contributes."""

    date: str
    scheduled: list
    observed: list
    notes: Counter


def _read_fixes(day_path: Path) -> dict:
    """Map trip_id to vehicle_id to {vehicle_ts: (lat, lon)}."""
    fixes = defaultdict(lambda: defaultdict(dict))
    for rec in iter_records(day_path):
        position = (rec.get('lat'), rec.get('lon'))
        timestamp = rec.get('vehicle_ts')
        if timestamp is not None and None not in position:
            by_vehicle = fixes[rec.get('trip_id')]
            by_vehicle[rec.get('vehicle_id')][timestamp] = position
    fixes.pop(None, None)
    return fixes


def _feeds(data_dir: Path, date: str, trip_ids: set) -> list:
    """The day's snapshot, and the next one if trips are missing from it."""
    archive = snapshots.find_static_snapshots(data_dir / 'static')
    path = snapshots.pick_snapshot_for_day(archive, date)[1]
    feeds = [Feed(path, date)]
    following = snapshots.next_snapshot_after(archive, path)
    if following and not trip_ids <= feeds[0].trips.keys():
        feeds.append(Feed(following, date))
    return feeds


def _scheduled(feed: Feed, notes: Counter) -> list:
    runs = []
    for trip in feed.trips.values():
        if not trip.runs_today or trip.mode not in MODES:
            continue
        run = scheduled_run(feed, trip)
        if run is None:
            notes['scheduled, no stretch', trip.mode] += 1
        else:
            runs.append(run)
    return runs


def _matched(feeds: list, fixes: dict, notes: Counter) -> Iterator[tuple]:
    """Yield (feed, trip, fixes by vehicle) for trips of the three modes."""
    for trip_id, by_vehicle in fixes.items():
        feed = next((one for one in feeds if trip_id in one.trips), None)
        if feed is None:
            notes['trip in neither snapshot', ''] += 1
        elif feed.trips[trip_id].mode in MODES:
            yield feed, feed.trips[trip_id], by_vehicle


def _observed(feeds: list, fixes: dict, notes: Counter) -> list:
    runs = []
    for feed, trip, by_vehicle in _matched(feeds, fixes, notes):
        run = observed_run(feed, trip, by_vehicle)
        if run is not None:
            runs.append(run)
            notes['observed, next snapshot', trip.mode] += feed is not feeds[0]
            notes['observed, not in service', trip.mode] += not trip.runs_today
    return runs


def measure_day(data_dir: Path, date: str) -> Day:
    """Measure one local calendar day, that is one day file."""
    fixes = _read_fixes(resolve_day_file(data_dir, date, '.jsonl'))
    feeds = _feeds(data_dir, date, set(fixes))
    notes = Counter()
    scheduled = _scheduled(feeds[0], notes)
    return Day(date, scheduled, _observed(feeds, fixes, notes), notes)
