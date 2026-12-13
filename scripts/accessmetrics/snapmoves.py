"""How far R5 moved each cell point to reach a street: a coverage figure."""

import numpy as np
from pyproj import Transformer

from accessmetrics.constants import SNAP_MOVE_REPORT_M
from accessmetrics.runmodels import City
from accessmetrics.unsnapped import domain_cells


def _moved_m(city: City, snapped_lonlat: np.ndarray) -> np.ndarray:
    """Return metres each cell moved, in the metric CRS; NaN if unsnapped."""
    to_metric = Transformer.from_crs(
        'EPSG:4326',
        city.metric_crs,
        always_xy=True,
    )
    east, north = to_metric.transform(*snapped_lonlat.T)
    return np.hypot(
        east - np.array([cell.x for cell in city.cells]),
        north - np.array([cell.y for cell in city.cells]),
    )


def _domain(city: City, moved: np.ndarray, indices: list[int]) -> dict:
    snapped = [index for index in indices if not np.isnan(moved[index])]
    far = [index for index in snapped if moved[index] > SNAP_MOVE_REPORT_M]
    total = sum(city.cells[index].pop for index in indices)
    population = sum(city.cells[index].pop for index in far)
    return {
        'longest_m': round(float(max(moved[snapped], default=0)), 1),
        'threshold_m': SNAP_MOVE_REPORT_M,
        'moved_count': len(far),
        'moved_population': population,
        'moved_share': population / total if total else None,
    }


def snap_moves(city: City, snapped_lonlat: np.ndarray) -> dict[str, dict]:
    """Return per domain the longest move and who lives in far-moved cells.

    `snapped_lonlat` is (n, 2) with NaN rows for cells without a street.
    """
    moved = _moved_m(city, snapped_lonlat)
    return {
        name: _domain(city, moved, indices)
        for name, indices in domain_cells(city.cells).items()
    }
