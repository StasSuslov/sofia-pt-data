"""A trip's shape, and every place along it near a position."""

from typing import NamedTuple

from speeds import geometry
from speeds.projection import project_onto_segment

from commercialspeed.grid import build_grid, nearby

MAX_OFFSET_M = 60


class Line(NamedTuple):
    """A shape and the grid over its segments."""

    shape: geometry.Shape
    grid: dict


def build_line(points: list) -> Line:
    """Index a shape given as ordered (lat, lon) points."""
    shape = geometry.build_shape(points)
    return Line(shape, build_grid(zip(shape.xs, shape.ys, strict=True)))


def _vertex(shape: geometry.Shape, index: int) -> tuple:
    return shape.xs[index], shape.ys[index]


def _on_segment(shape: geometry.Shape, index: int, point: tuple) -> tuple:
    """(distance along the shape, offset) of a point's foot on a segment."""
    after = index + 1
    share, offset = project_onto_segment(
        *point,
        *_vertex(shape, index),
        *_vertex(shape, after),
    )
    start_m = shape.cum_dist[index]
    return start_m + share * (shape.cum_dist[after] - start_m), offset


def candidates(line: Line, position: tuple) -> list:
    """(distance along, offset) on every segment within MAX_OFFSET_M."""
    shape = line.shape
    point = geometry.to_plane(shape.ref_lat_deg, shape.ref_lon, *position)
    feet = [
        _on_segment(shape, index, point) for index in nearby(line.grid, point)
    ]
    return [foot for foot in feet if foot[1] <= MAX_OFFSET_M]
