"""One static snapshot as this measurement needs it."""

import zipfile
from pathlib import Path
from typing import NamedTuple

from speeds.gtfs_zip import read_static_tables

from commercialspeed.line import Line, build_line
from commercialspeed.tables import Trip, read_positions, read_trips
from commercialspeed.track import place_stops

MIN_STOPS = 4


class Stretch(NamedTuple):
    """Second to next-to-last stop: places on the shape and timetable."""

    stop_places: tuple
    starts_at: int
    scheduled_s: int

    @property
    def metres(self) -> float:
        """Length of the stretch."""
        return self.stop_places[-1] - self.stop_places[0]


class Feed:
    """The trips of one snapshot, with stops placed on shapes on demand."""

    def __init__(self, path: Path, date: str) -> None:
        """Read the snapshot; `date` decides which trips run that day."""
        trip_rows, shape_points = read_static_tables(path)
        with zipfile.ZipFile(path) as feed:
            self._positions = read_positions(feed)
            self.trips = read_trips(feed, trip_rows, date)
        self._points = shape_points
        self._lines = {}
        self._places = {}

    def line(self, trip: Trip) -> Line:
        """The indexed shape of a trip."""
        shape_id = trip.shape_id
        if shape_id not in self._lines:
            self._lines[shape_id] = build_line(self._points[shape_id])
        return self._lines[shape_id]

    def stretch(self, trip: Trip) -> Stretch | None:
        """The measured stretch, or None if the trip has none."""
        if len(trip.stop_ids) < MIN_STOPS:
            return None
        places = self._stop_places(trip)
        if places is None:
            return None
        inner = trip.times[1:-1]
        scheduled_s = inner[-1] - inner[0]
        return Stretch(places[1:-1], inner[0], scheduled_s)

    def _stop_places(self, trip: Trip) -> tuple | None:
        key = (trip.shape_id, trip.stop_ids)
        if key not in self._places:
            positions = [self._positions[stop_id] for stop_id in trip.stop_ids]
            self._places[key] = place_stops(self.line(trip), positions)
        return self._places[key]
