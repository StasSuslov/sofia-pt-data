"""Census points and district boundaries of a four-cell city."""

import json
from itertools import starmap
from pathlib import Path

from accessmetrics.population import transformers

METRIC_CRS = 'EPSG:32634'
SOFIA_LON, SOFIA_LAT = 23.32, 42.7
# population of a one-building cell, and its metres east and north of the centre
CELLS = (
    (100, -300, 0),
    (200, 300, 0),
    (300, 0, 1500),
    (400, 0, -1500),
)


def centre() -> tuple[float, float]:
    """Return the centre of the city in metres."""
    to_metric, _ = transformers(metric_crs=METRIC_CRS)
    return to_metric.transform(SOFIA_LON, SOFIA_LAT)


def lon_lat(east: float, north: float) -> list[float]:
    """Return metres as lon and lat."""
    _, to_wgs84 = transformers(metric_crs=METRIC_CRS)
    return list(to_wgs84.transform(east, north))


def geojson(kind: str, **members) -> dict:
    """Return a GeoJSON object of a kind."""
    return {'type': kind, **members}


def feature(geometry: dict, **properties) -> dict:
    """Return a GeoJSON feature."""
    return geojson('Feature', properties=properties, geometry=geometry)


def _building(pop: int, dx: float, dy: float) -> dict:
    east, north = centre()
    point = geojson(
        'MultiPoint',
        coordinates=[lon_lat(east + dx, north + dy)],
    )
    return feature(point, nbroi_lica=pop)


def write_census(path: Path) -> None:
    """Write one building per cell."""
    features = list(starmap(_building, CELLS))
    collection = geojson('FeatureCollection', features=features)
    path.write_text(json.dumps(collection), encoding='utf-8')
