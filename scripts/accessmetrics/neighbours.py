"""Population search for the proximity measure."""

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from accessmetrics.cellparts import columns_of
from accessmetrics.grid import SIZE_M, Hex, hex_center, hex_polygon
from accessmetrics.models import Building


def domain_columns(
    buildings: list[Building],
    domain: BaseGeometry,
) -> np.ndarray:
    """Return x, y and population rows of the buildings inside the domain."""
    columns = columns_of(buildings)
    inside = shapely.contains_xy(domain, columns[0], columns[1])
    return np.compress(inside, columns, axis=1)


def centre_gap(columns: np.ndarray, hexagon: Hex) -> np.ndarray:
    """Return the distance from each building to the hexagon centre."""
    east, north = hex_center(hexagon)
    return np.hypot(columns[0] - east, columns[1] - north)


def band_hits(
    columns: np.ndarray,
    hexagon: Hex,
    band: np.ndarray,
    radius_m: float,
) -> np.ndarray:
    """Return the band indices whose exact distance to the polygon fits."""
    east, north, _ = columns
    points = shapely.points(east[band], north[band])
    polygon = shapely.polygons(hex_polygon(hexagon))
    gaps = shapely.distance(polygon, points)
    return band[gaps <= radius_m]


def population_within(
    columns: np.ndarray,
    hexagon: Hex,
    radius_m: float,
) -> int:
    """Sum population within radius_m of the hexagon polygon.

    The centre lies inside the polygon, so a building within radius_m of the
    centre is within radius_m of the polygon. Only buildings in the ring one
    circumradius wider need an exact distance to the polygon.
    """
    gap = centre_gap(columns, hexagon)
    inside = gap <= radius_m
    band = np.flatnonzero(~inside & (gap <= radius_m + SIZE_M))
    inside[band_hits(columns, hexagon, band, radius_m)] = True
    return int(columns[2][inside].sum())
