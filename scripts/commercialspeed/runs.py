"""One trip over the measured stretch, by the timetable and as observed."""

from typing import NamedTuple

from commercialspeed.feed import Feed, Stretch
from commercialspeed.tables import Trip
from commercialspeed.track import build_track, passage_time

MIN_FIXES = 5


class Run(NamedTuple):
    """One trip over the measured stretch; observed_s is None if unseen."""

    mode: str
    metres: float
    starts_at: int
    scheduled_s: int
    observed_s: float | None = None


def observed_seconds(track: list, stretch: Stretch) -> float | None:
    """Observed time over the stretch, or None if any stop is missing."""
    if len(track) < MIN_FIXES:
        return None
    passages = [passage_time(track, place) for place in stretch.stop_places]
    if None in passages:
        return None
    return passages[-1] - passages[0]


def scheduled_run(feed: Feed, trip: Trip) -> Run | None:
    """The trip by the timetable; None if it has no measured stretch."""
    stretch = feed.stretch(trip)
    if stretch is None:
        return None
    return Run(
        trip.mode,
        stretch.metres,
        stretch.starts_at,
        stretch.scheduled_s,
    )


def observed_run(feed: Feed, trip: Trip, by_vehicle: dict) -> Run | None:
    """The trip as the qualifying vehicle with the most fixes ran it."""
    run = scheduled_run(feed, trip)
    if run is None:
        return None
    line = feed.line(trip)
    tracks = [build_track(line, fixes) for fixes in by_vehicle.values()]
    for track in sorted(tracks, key=len, reverse=True):
        observed_s = observed_seconds(track, feed.stretch(trip))
        if observed_s is not None:
            return run._replace(observed_s=observed_s)
    return None
