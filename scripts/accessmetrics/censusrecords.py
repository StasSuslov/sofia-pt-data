"""Parsing of census address point records."""

import json
from pathlib import Path

import numpy as np

COLUMNS = 3


def point_of(feature: dict, index: int) -> tuple[float, float]:
    """Return the lon/lat of a record whose geometry is one point."""
    geometry = feature.get('geometry') or {}
    coordinates = geometry.get('coordinates') or []
    if geometry.get('type') != 'MultiPoint' or len(coordinates) != 1:
        raise ValueError(f'record {index}: geometry is not one point')
    lon, lat = coordinates[0][:2]
    return lon, lat


def count_of(raw: object, index: int) -> int:
    """Return a whole non-negative count; null reads as zero."""
    if raw is None:
        return 0
    numeric = isinstance(raw, int | float) and not isinstance(raw, bool)
    if not numeric or raw < 0 or not float(raw).is_integer():
        raise ValueError(f'record {index}: bad population count {raw!r}')
    return int(raw)


def parse_record(
    feature: dict,
    index: int,
    count_field: str,
) -> tuple[float, float, int]:
    """Return lon, lat and count of one census record."""
    lon, lat = point_of(feature, index)
    return lon, lat, count_of(feature['properties'].get(count_field), index)


def as_columns(rows: list[tuple[float, float, int]]) -> np.ndarray:
    """Return the rows as three float columns, also when there are none."""
    return np.array(rows, dtype=float).reshape(-1, COLUMNS).T


def read_records(path: Path, count_field: str) -> tuple[np.ndarray, int]:
    """Return lon, lat and count columns of non-empty records, and the total."""
    features = json.loads(path.read_text('utf-8'))['features']
    records = [
        parse_record(feature, index, count_field)
        for index, feature in enumerate(features)
    ]
    kept = [row for row in records if row[-1]]
    return as_columns(kept), len(records)
