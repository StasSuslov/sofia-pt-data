"""Where a vehicle is along its trip's shape, and when it passes each stop.

The limits are the published ones: METHODOLOGY.md, "Accessibility with
observed running times", paragraph "Passage times".
"""

from itertools import pairwise
from operator import itemgetter

from commercialspeed.line import Line, candidates

MAX_SLIP_BACK_M = 30
MAX_JUMP_AHEAD_M = 2500
STOP_SEARCH_M = 200
MAX_FIX_GAP_S = 180


def _place_stop(line: Line, position: tuple, previous: float) -> float | None:
    """The closest point within 200 m of the first one near the stop."""
    ahead = [foot for foot in candidates(line, position) if foot[0] >= previous]
    if not ahead:
        return None
    limit = min(ahead)[0] + STOP_SEARCH_M
    within = [foot for foot in ahead if foot[0] <= limit]
    return min(within, key=itemgetter(1))[0]


def place_stops(line: Line, positions: list) -> tuple | None:
    """Distance along the shape of each stop; None if one has no place."""
    placed = []
    for position in positions:
        place = _place_stop(line, position, placed[-1] if placed else 0)
        if place is None:
            return None
        placed.append(place)
    return tuple(placed)


def _advance(line: Line, position: tuple, last: float | None) -> float | None:
    """The vehicle's new distance, or None when the fix is dropped."""
    along = [foot[0] for foot in candidates(line, position)]
    if last is None:
        return min(along, default=None)
    lowest = last - MAX_SLIP_BACK_M
    ahead = [metres for metres in along if metres >= lowest]
    if not ahead:
        return None
    nearest = min(ahead, key=lambda metres: abs(metres - last))
    return None if nearest - last > MAX_JUMP_AHEAD_M else max(nearest, last)


def build_track(line: Line, fixes: dict) -> list:
    """Accepted (vehicle_ts, distance along) of {vehicle_ts: (lat, lon)}."""
    track = []
    last = None
    for timestamp, position in sorted(fixes.items()):
        metres = _advance(line, position, last)
        if metres is not None:
            last = metres
            track.append((timestamp, metres))
    return track


def _between(before: tuple, after: tuple, target_m: float) -> float | None:
    before_s, before_m = before
    after_s, after_m = after
    gap_s = after_s - before_s
    if gap_s > MAX_FIX_GAP_S:
        return None
    return before_s + gap_s * (target_m - before_m) / (after_m - before_m)


def passage_time(track: list, target_m: float) -> float | None:
    """When the track reaches target_m; None if the fixes do not show it."""
    for before, after in pairwise(track):
        if before[1] < target_m <= after[1]:
            return _between(before, after, target_m)
    return None
