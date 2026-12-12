"""Pointy-top hexagonal grid in a metric projection, origin at (0, 0)."""

import math

from accessmetrics.constants import HEX_FLAT_TO_FLAT_M

Hex = tuple[int, int]

SQRT3 = math.sqrt(3)
SIZE_M = HEX_FLAT_TO_FLAT_M / SQRT3
COL_STEP_M = HEX_FLAT_TO_FLAT_M
ROW_STEP_M = SIZE_M * 3 / 2
VERTICES = 6
VERTEX_STEP_DEG = 60
FIRST_VERTEX_DEG = 30


def hex_center(cell: Hex) -> tuple[float, float]:
    """Return the centre of a cell in metres."""
    col, row = cell
    return COL_STEP_M * (col + row / 2), ROW_STEP_M * row


def cube_round(cube: tuple[float, float, float]) -> Hex:
    """Round fractional cube coordinates to the nearest cell."""
    rounded = [round(axis) for axis in cube]
    gaps = [
        abs(axis - exact) for axis, exact in zip(rounded, cube, strict=True)
    ]
    rounded[gaps.index(max(gaps))] -= sum(rounded)
    return rounded[0], rounded[1]


def hex_of(x: float, y: float) -> Hex:  # noqa: WPS111  # metric x, y
    """Return the cell that contains the point."""
    col = (SQRT3 / 3 * x - y / 3) / SIZE_M
    row = (2 / 3 * y) / SIZE_M
    return cube_round((col, row, -col - row))


def hex_polygon(cell: Hex) -> list[tuple[float, float]]:
    """Return the six vertices of a cell."""
    cx, cy = hex_center(cell)
    ring = []
    for step in range(VERTICES):
        angle = math.radians(FIRST_VERTEX_DEG + VERTEX_STEP_DEG * step)
        ring.append((
            cx + SIZE_M * math.cos(angle),
            cy + SIZE_M * math.sin(angle),
        ))
    return ring


def hex_key(cell: Hex) -> str:
    """Return the cell as ``q_r``."""
    return f'{cell[0]}_{cell[1]}'
