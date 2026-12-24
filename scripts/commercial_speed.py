#!/usr/bin/env python3
"""Commercial speed by mode, scheduled and observed.

The method went out before this script ran: METHODOLOGY.md, "Commercial
speed by mode, scheduled and observed". Every number of the report comes out
of one run, figure and stdout together:

    python3 scripts/commercial_speed.py data/sofia \
        reports/figures/<date>-commercial-speed.svg \
        --start 2026-11-02 --end 2026-11-30

A day is one day file, midnight to midnight local time. A trip that starts
after midnight counts on the date it ran, although it belongs to the timetable
of the day before. Where that timetable is another one, as on a Monday, the
"not in service" line counts such trips.
"""

import argparse
import datetime as dt
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # noqa: WPS221  # fixed bootstrap line shared by every script
from commercialspeed.day import measure_day
from commercialspeed.figure import draw
from commercialspeed.report import (
    MODE_NAMES,
    report_daily,
    report_mode,
    report_notes,
)
from commercialspeed.summary import summarise_modes

SATURDAY = 5
# A day holds up to two static feeds and its fixes in memory.
WORKERS = 4


def weekdays(start: dt.date, end: dt.date) -> list:
    """ISO dates from Monday to Friday, both ends included."""
    count = (end - start).days + 1
    dates = [start + dt.timedelta(days=shift) for shift in range(count)]
    return [date.isoformat() for date in dates if date.weekday() < SATURDAY]


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data_dir', type=Path)
    ap.add_argument('out_svg', type=Path)
    ap.add_argument('--start', type=dt.date.fromisoformat, required=True)
    ap.add_argument('--end', type=dt.date.fromisoformat, required=True)
    return ap.parse_args()


def _measure(data_dir: Path, dates: list) -> list:
    with ProcessPoolExecutor(WORKERS) as pool:
        return list(pool.map(partial(measure_day, data_dir), dates))


def _report(summaries: dict, days: list) -> None:
    for name, summary in summaries.items():
        report_mode(name, summary)
    report_daily(summaries)
    notes = Counter()
    for day in days:
        notes.update(day.notes)
    report_notes(notes)


def main() -> int:
    """Measure the days, print the numbers, draw the chart."""
    args = _parse_args()
    dates = weekdays(args.start, args.end)
    days = _measure(args.data_dir, dates)
    summaries = summarise_modes(days, MODE_NAMES)
    _report(summaries, days)
    draw(summaries, dates, args.out_svg)
    return 0


if __name__ == '__main__':
    sys.exit(main())
