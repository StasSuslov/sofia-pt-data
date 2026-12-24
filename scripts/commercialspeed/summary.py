"""From runs to the figures the method promises for each mode."""

from collections.abc import Iterable
from statistics import median
from typing import NamedTuple

from commercialspeed.day import Day
from commercialspeed.pooling import Speeds, pooled, scheduled_kmh

SECONDS_PER_HOUR = 3600
# By the timetable, at the second stop: 07:00-08:59, 11:00-12:59, 17:00-18:59.
WINDOWS = ((7, 9), (11, 13), (17, 19))
# At least 17 of 21 days with the same sign, fixed before the run.
MIN_SAME_SIGN_DAYS = 17


class ModeSummary(NamedTuple):
    """Everything the report prints for one mode."""

    total: Speeds
    daily: dict
    windows: dict
    median_trip_gap: float
    scheduled_trips: int
    scheduled_all: float

    @property
    def share(self) -> float:
        """Fully observed trips over scheduled ones."""
        return self.total.trips / self.scheduled_trips

    @property
    def answer(self) -> str:
        """Slower, faster or no difference, by the published rule."""
        gaps = [speeds.gap for speeds in self.daily.values()]
        for sign, word in ((-1, 'slower'), (1, 'faster')):
            days = sum(gap * sign > 0 for gap in gaps)
            agrees = self.median_trip_gap * sign > 0
            if days >= MIN_SAME_SIGN_DAYS and agrees:
                return word
        return 'no difference shown'


def _of_mode(runs: Iterable, mode: str) -> list:
    return [run for run in runs if run.mode == mode]


def _by_window(runs: list) -> dict:
    windows = {}
    for window in WINDOWS:
        first, last = (hour * SECONDS_PER_HOUR for hour in window)
        chosen = [run for run in runs if first <= run.starts_at < last]
        if chosen:
            windows[window] = pooled(chosen)
    return windows


def summarise(days: list[Day], mode: str) -> ModeSummary:
    """Summarise one mode over all days."""
    daily = {day.date: _of_mode(day.observed, mode) for day in days}
    runs = [run for of_day in daily.values() for run in of_day]
    scheduled = [run for day in days for run in _of_mode(day.scheduled, mode)]
    return ModeSummary(
        pooled(runs),
        {date: pooled(of_day) for date, of_day in daily.items()},
        _by_window(runs),
        median(pooled([run]).gap for run in runs),
        len(scheduled),
        scheduled_kmh(scheduled),
    )


def summarise_modes(days: list[Day], mode_names: tuple) -> dict:
    """Map each mode's name to its summary, in the order given."""
    return {name: summarise(days, mode) for mode, name in mode_names}
