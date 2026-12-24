"""The numbers on stdout."""

from collections import Counter

from dailyprofile.textout import comma, percent, say, signed

from commercialspeed.pooling import Speeds
from commercialspeed.summary import ModeSummary

MODE_NAMES = (('0', 'Trams'), ('11', 'Trolleybuses'), ('3', 'Buses'))


def _speeds(name: str, speeds: Speeds) -> None:
    share = format(speeds.gap / speeds.scheduled, '+.1%')
    say(f'  {name}: scheduled {speeds.scheduled:.2f}')
    say(f'    observed {speeds.observed:.2f}')
    say(f'    gap {signed(speeds.gap)} km/h, {share}')
    say(f'    trips {comma(speeds.trips)}')


def _daily_range(daily: dict) -> None:
    gaps = {date: speeds.gap for date, speeds in daily.items()}
    for pick in (min, max):
        date = pick(gaps, key=gaps.get)
        say(f'  {pick.__name__} daily gap {signed(gaps[date])} on {date}')
    signs = Counter(gap < 0 for gap in gaps.values())
    say(f'  observed below scheduled on {signs[True]} of {len(gaps)} days')


def report_mode(name: str, summary: ModeSummary) -> None:
    """Print one mode's figures."""
    say(f'\n{name}: {summary.answer}')
    _speeds('all day', summary.total)
    for (first, end), speeds in summary.windows.items():
        _speeds(f'{first}:00 to {end}:00', speeds)
    _daily_range(summary.daily)
    say(f'  median trip gap {signed(summary.median_trip_gap)} km/h')
    say(f'  scheduled trips {comma(summary.scheduled_trips)}')
    say(f'  fully observed {percent(summary.share)} of them')
    say(f'  scheduled speed of all of them {summary.scheduled_all:.2f} km/h')


def report_daily(summaries: dict) -> None:
    """Print the gap of every day, one column per mode."""
    names = ', '.join(summaries)
    say(f'\nDaily gap, km/h: {names}')
    columns = [summary.daily for summary in summaries.values()]
    for date in columns[0]:
        gaps = [signed(column[date].gap) for column in columns]
        say('  '.join(('', date, *gaps)))


def report_notes(notes: Counter) -> None:
    """Print what was left out or resolved another way."""
    names = dict(MODE_NAMES)
    say('\nTrips, all days:')
    for (what, mode), count in sorted(notes.items()):
        name = names.get(mode, 'any')
        say(f'  {what}, {name}: {comma(count)}')
