"""Report sections for the alerts and trip-updates zips."""


def _feed_lines(title: str, feed: dict) -> list[str]:
    paths = feed['paths']
    first, last = paths[0].name, paths[-1].name
    runs = feed['runs']
    runs_count = 'absent' if runs is None else runs.count(b'\n')
    return [
        f'\n{title}:',
        f'  files packed: {len(paths)}',
        f'  first: {first}',
        f'  last: {last}',
        f'  runs.ndjson lines: {runs_count}',
    ]


def _trip_updates_extra(feed: dict) -> list[str]:
    gaps = ', '.join(feed['missing_hours']) or 'none'
    return [
        f'  members: {feed["member_count"]:,}',
        f'  missing UTC hours: {gaps}',
    ]


def feed_lines(packed: dict) -> list[str]:
    """Return the alerts and trip-updates sections, empty when not packed."""
    lines = []
    if packed['alerts']:
        lines.extend(_feed_lines('Alerts packed', packed['alerts']))
    trip_updates = packed['tripupdates']
    if trip_updates:
        lines.extend(_feed_lines('Trip updates packed', trip_updates))
        lines.extend(_trip_updates_extra(trip_updates))
    return lines
