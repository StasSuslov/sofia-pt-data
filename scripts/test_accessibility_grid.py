"""Tests for the hexagonal grid."""

import cmath
import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')


from accessmetrics.constants import (
    HEX_FLAT_TO_FLAT_M,  # after the importorskip guards
)
from accessmetrics.grid import (  # after the importorskip guards
    hex_center,
    hex_key,
    hex_of,
    hex_polygon,
)
from shapely.geometry import Polygon  # after the importorskip guards

CELLS = ((0, 0), (3, -2), (-5, 7))
INRADIUS = HEX_FLAT_TO_FLAT_M / 2
INSIDE_M = INRADIUS - 1.0
OUTSIDE_M = INRADIUS + 1.0
SIDES = 6
SIDE_ANGLE_DEG = 60
AREA_TOLERANCE = 0.1


@pytest.mark.parametrize('cell', CELLS)
def test_hex_center_maps_to_itself(cell):
    """A cell centre belongs to its own cell."""
    assert hex_of(*hex_center(cell)) == cell


def point_at(distance: float, side: int) -> tuple[float, float]:
    """Return the point at a distance from the centre of (3, -2)."""
    cx, cy = hex_center((3, -2))
    offset = cmath.rect(distance, math.radians(SIDE_ANGLE_DEG * side))
    return cx + offset.real, cy + offset.imag


def test_hex_inradius_boundary():
    """Along each side normal the edge sits at half the flat-to-flat width."""
    for side in range(SIDES):
        assert hex_of(*point_at(INSIDE_M, side)) == (3, -2)
        assert hex_of(*point_at(OUTSIDE_M, side)) != (3, -2)


def test_hex_polygon_area():
    """Six vertices enclose sqrt(3)/2 times the flat-to-flat width squared."""
    ring = hex_polygon((3, -2))

    assert len(ring) == SIDES
    assert Polygon(ring).area == pytest.approx(
        math.sqrt(3) / 2 * HEX_FLAT_TO_FLAT_M**2,
        abs=AREA_TOLERANCE,
    )


def test_hex_key_negative():
    """The key joins q and r with an underscore."""
    assert hex_key((-3, 5)) == '-3_5'
