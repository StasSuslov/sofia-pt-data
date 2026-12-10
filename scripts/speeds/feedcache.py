"""Per-run cache of static feeds and schedule calendars, bounded in size."""

import sys
import time
from collections import defaultdict
from pathlib import Path

from speeds.feed import load_static
from speeds.feedmeta import load_feed_info
from speeds.timetable import load_schedule_calendar

# A day needs its own feed and the next one. The archive has about a snapshot
# per day, so keeping more costs gigabytes and is almost never hit again.
FEEDS_KEPT = 2


class FeedCache:
    """The most recently used static feeds and the last calendar.

    Days are walked in date order, so what an earlier day used is rarely
    wanted again; an evicted feed is simply loaded once more. Every loaded
    feed keeps its feed_info for the report. shapes_by_key is
    content-addressed (build_shape_key), so merging several feeds' shapes
    into one dict is safe and self-deduplicating -- two feeds sharing 98.3%
    of their geometry (the observed 2026-08-27/2026-08-31 case) cost barely
    more to hold in memory than one.
    """

    def __init__(self) -> None:
        """Start with nothing loaded."""
        # path -> (trip_map, shapes_by_key, feed_info), least recent first
        self.feeds = {}
        # path -> feed_info of every feed loaded, in first-load order
        self.feed_infos = {}
        # path -> (services_by_date, trip_services), the last one only
        self.calendars = {}
        self.shape_ids_by_key = defaultdict(set)

    def load_feed(self, path: Path) -> tuple:
        """Return (trip_map, shapes_by_key, feed_info)."""
        if path not in self.feeds:
            self._fetch(path)
        # Reinsert so that the dict's first key is the least recently used.
        feed = self.feeds.pop(path)
        self.feeds[path] = feed
        return feed

    def load_calendar(self, path: Path) -> tuple:
        """Return the feed's calendar tables."""
        # calendar_dates.txt is half a million rows. Consecutive days can
        # share a snapshot, so the last one is worth keeping and no more.
        if path not in self.calendars:
            self.calendars.clear()
            self.calendars[path] = load_schedule_calendar(path)
        return self.calendars[path]

    def _fetch(self, path: Path) -> None:
        sys.stdout.write(f'Loading static feed {path} ...\n')
        started = time.time()
        # Before loading, so the peak holds FEEDS_KEPT feeds, not one more.
        self._evict()
        trip_map, shapes_by_key, shape_ids_by_key = load_static(path)
        self.feeds[path] = (
            trip_map,
            shapes_by_key,
            self.feed_infos.setdefault(path, load_feed_info(path)),
        )
        elapsed = time.time() - started
        sys.stdout.write(
            f'  {len(trip_map):,} trips, {len(shapes_by_key):,} shapes '
            f'({elapsed:.1f}s)\n',
        )
        self._merge_ids(shape_ids_by_key)

    def _evict(self) -> None:
        while len(self.feeds) >= FEEDS_KEPT:
            self.feeds.pop(next(iter(self.feeds)))

    def _merge_ids(self, shape_ids_by_key: dict) -> None:
        for key, shape_ids in shape_ids_by_key.items():
            self.shape_ids_by_key[key].update(shape_ids)
