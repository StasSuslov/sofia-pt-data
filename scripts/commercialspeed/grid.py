"""A grid over a line's segments: which of them run near a point.

The grid only saves time. A cell must stay wider than the largest offset
asked for (60 m) plus half a sampling step, or `nearby` starts to miss some.
"""

import math
from collections import defaultdict
from collections.abc import Iterable
from itertools import pairwise, product

CELL_M = 100
SAMPLE_M = 50
NEIGHBOURS = tuple(product((-1, 0, 1), repeat=2))


def _cell(point: Iterable) -> tuple:
    return tuple(int(metres // CELL_M) for metres in point)


def _point_at(share: float, start: tuple, end: tuple) -> list:
    axes = zip(start, end, strict=True)
    return [from_m + (to_m - from_m) * share for from_m, to_m in axes]


def _segment_cells(start: tuple, end: tuple) -> set:
    steps = int(math.dist(start, end) // SAMPLE_M) + 1
    shares = (step / steps for step in range(steps + 1))
    return {_cell(_point_at(share, start, end)) for share in shares}


def build_grid(vertices: Iterable) -> dict:
    """Map each cell to the indexes of the segments running through it."""
    grid = defaultdict(set)
    for index, ends in enumerate(pairwise(vertices)):
        for cell in _segment_cells(*ends):
            grid[cell].add(index)
    return dict(grid)


def nearby(grid: dict, point: tuple) -> set:
    """Segments in the 3 x 3 cells around a point."""
    column, row = _cell(point)
    found = set()
    for east, north in NEIGHBOURS:
        found |= grid.get((column + east, row + north), set())
    return found
