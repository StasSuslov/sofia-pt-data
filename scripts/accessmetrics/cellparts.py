"""Pieces of the hexagonal cell build."""

from collections import defaultdict

import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry.base import BaseGeometry

from accessmetrics.censusrecords import COLUMNS
from accessmetrics.grid import Hex, hex_key, hex_of
from accessmetrics.models import Building, Cell


def columns_of(buildings: list[Building]) -> np.ndarray:
    """Return x, y and population of the buildings as three rows."""
    return np.array(buildings, dtype=float).reshape(-1, COLUMNS).T


def group_by_hex(
    buildings: list[Building],
    municipality: BaseGeometry,
) -> dict[Hex, list[Building]]:
    """Group the buildings inside the municipality by hexagon."""
    columns = columns_of(buildings)
    groups = defaultdict(list)
    inside = shapely.contains_xy(municipality, columns[0], columns[1])
    for building, kept in zip(buildings, inside, strict=True):
        if kept:
            groups[hex_of(building.x, building.y)].append(building)
    return groups


def weighted_point(members: list[Building]) -> tuple[float, float]:
    """Return the population-weighted mean of the building points."""
    total = sum(building.pop for building in members)
    return (
        float(sum(building.x * building.pop for building in members) / total),
        float(sum(building.y * building.pop for building in members) / total),
    )


def make_cell(
    hexagon: Hex,
    members: list[Building],
    *,
    urban_centre: BaseGeometry | None,
    to_wgs84: Transformer,
) -> Cell:
    """Build one cell from the buildings that fall into a hexagon."""
    east, north = weighted_point(members)
    lon, lat = to_wgs84.transform(east, north)
    flagged = urban_centre is not None and shapely.contains_xy(
        urban_centre,
        east,
        north,
    )
    return Cell(
        hex_key(hexagon),
        hexagon,
        east,
        north,
        lon,
        lat,
        sum(building.pop for building in members),
        bool(flagged),
    )
