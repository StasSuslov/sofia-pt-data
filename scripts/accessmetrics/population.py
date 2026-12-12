"""Census address points, hexagonal cells and the proximity measure."""

from operator import attrgetter
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely.geometry.base import BaseGeometry

from accessmetrics.cellparts import group_by_hex, make_cell
from accessmetrics.censusrecords import read_records
from accessmetrics.models import Building, BuildingsRead, Cell
from accessmetrics.neighbours import domain_columns, population_within


def transformers(*, metric_crs: str) -> tuple[Transformer, Transformer]:
    """Return lon/lat to metric and metric to lon/lat transformers."""
    to_metric = Transformer.from_crs('EPSG:4326', metric_crs, always_xy=True)
    to_wgs84 = Transformer.from_crs(metric_crs, 'EPSG:4326', always_xy=True)
    return to_metric, to_wgs84


def read_buildings(
    path: Path,
    *,
    count_field: str,
    to_metric: Transformer,
) -> BuildingsRead:
    """Read census points into metres; null and zero counts are skipped."""
    columns, total = read_records(path, count_field)
    metric = to_metric.transform(columns[0], columns[1])
    counts = columns[-1].astype(int).tolist()
    buildings = list(map(Building, *metric, counts))
    return BuildingsRead(buildings, total - len(buildings))


def build_cells(
    buildings: list[Building],
    *,
    municipality: BaseGeometry,
    urban_centre: BaseGeometry | None,
    to_wgs84: Transformer,
) -> list[Cell]:
    """Group the buildings inside the municipality into hexagonal cells."""
    groups = group_by_hex(buildings, municipality)
    cells = [
        make_cell(
            hexagon,
            members,
            urban_centre=urban_centre,
            to_wgs84=to_wgs84,
        )
        for hexagon, members in groups.items()
    ]
    return sorted(cells, key=attrgetter('key'))


def proximity(
    cells: list[Cell],
    buildings: list[Building],
    *,
    radius_m: float,
    domain: BaseGeometry,
) -> np.ndarray:
    """Sum population of in-domain buildings within radius of each hexagon."""
    columns = domain_columns(buildings, domain)
    totals = [population_within(columns, cell.hex, radius_m) for cell in cells]
    return np.array(totals, dtype=np.int64)
