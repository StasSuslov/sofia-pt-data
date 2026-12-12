"""Tests for the municipality and urban centre boundaries."""

import json
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')
pytest.importorskip('rasterio')

import numpy as np
import rasterio
from accessmetrics.boundaries import (
    read_municipality,
    read_urban_centre,
    reproject,
)
from accessmetrics.population import transformers
from pyproj import Transformer
from rasterio import transform as raster_transform
from shapely.geometry import box

METRIC_CRS = 'EPSG:32634'
RASTER_CRS = 'EPSG:3035'
NODATA = -3.4e38
TILE_M = 1000
TILES = 10
ORIGIN_X, ORIGIN_Y = 5_200_000, 2_100_000
SOFIA_LON, SOFIA_LAT = 23.32, 42.7
STEP_DEG = 0.01
AREA_TOLERANCE = 0.01
SMALL_CLUSTER = 111
LARGE_CLUSTER = 222
LARGE_TILES = 10


def square_district(shift: float) -> dict:
    """Return a lon/lat square district shifted east by shift degrees."""
    west, south = SOFIA_LON + shift, SOFIA_LAT
    ring = [
        [west, south],
        [west + STEP_DEG, south],
        [west + STEP_DEG, south + STEP_DEG],
        [west, south + STEP_DEG],
        [west, south],
    ]
    return {
        'type': 'Feature',
        'properties': {},
        'geometry': {'type': 'Polygon', 'coordinates': [ring]},
    }


def zip_one(path: Path, member: Path) -> Path:
    """Zip a single file at the top level of the archive."""
    with zipfile.ZipFile(path, 'w') as archive:
        archive.write(member, member.name)
    return path


def test_municipality_is_union_of_districts(tmp_path):
    """Two adjacent districts make one polygon in metres."""
    to_metric = transformers(metric_crs=METRIC_CRS)[0]
    source = tmp_path / 'districts.geojson'
    source.write_text(
        json.dumps(
            {
                'type': 'FeatureCollection',
                'features': [square_district(0), square_district(STEP_DEG)],
            },
        ),
        encoding='utf-8',
    )
    one = reproject(
        box(SOFIA_LON, SOFIA_LAT, SOFIA_LON + STEP_DEG, SOFIA_LAT + STEP_DEG),
        to_metric,
    )

    union = read_municipality(
        zip_one(tmp_path / 'm.zip', source),
        to_metric=to_metric,
    )

    assert union.geom_type == 'Polygon'
    assert union.area == pytest.approx(2 * one.area, rel=AREA_TOLERANCE)


def write_clusters(path: Path) -> Path:
    """Write a 1 km GeoTIFF with clusters of 111 and 222 people."""
    grid = np.full((TILES, TILES), NODATA, dtype='float32')
    grid[1:3, 1:3] = SMALL_CLUSTER
    grid[6:9, 6:9] = LARGE_CLUSTER
    grid[0, 9] = LARGE_CLUSTER  # same cluster, far from the municipality
    with rasterio.open(
        path,
        'w',
        driver='GTiff',
        height=TILES,
        width=TILES,
        count=1,
        dtype='float32',
        crs=RASTER_CRS,
        transform=raster_transform.from_origin(
            ORIGIN_X,
            ORIGIN_Y,
            TILE_M,
            TILE_M,
        ),
        nodata=NODATA,
    ) as target:
        target.write(grid, 1)
    return path


def municipality_over(rows: tuple[int, int], cols: tuple[int, int]):
    """Return a metric polygon covering the raster tiles in rows and cols."""
    square = box(
        ORIGIN_X + cols[0] * TILE_M,
        ORIGIN_Y - rows[1] * TILE_M,
        ORIGIN_X + cols[1] * TILE_M,
        ORIGIN_Y - rows[0] * TILE_M,
    )
    return reproject(
        square,
        Transformer.from_crs(RASTER_CRS, METRIC_CRS, always_xy=True),
    )


def test_urban_centre_is_cluster_with_largest_overlap(tmp_path):  # noqa: WPS118
    """All cells of the best overlapping value come back, in metres."""
    archive = zip_one(tmp_path / 'uc.zip', write_clusters(tmp_path / 'uc.tif'))

    centre = read_urban_centre(
        archive,
        metric_crs=METRIC_CRS,
        municipality=municipality_over((2, 9), (2, 9)),
    )

    assert centre.area == pytest.approx(
        LARGE_TILES * TILE_M * TILE_M,
        rel=AREA_TOLERANCE,
    )


def test_urban_centre_without_overlap_is_refused(tmp_path):
    """A municipality that touches no cluster raises."""
    archive = zip_one(tmp_path / 'uc.zip', write_clusters(tmp_path / 'uc.tif'))

    with pytest.raises(ValueError, match='overlap'):
        read_urban_centre(
            archive,
            metric_crs=METRIC_CRS,
            municipality=municipality_over((3, 5), (3, 5)),
        )
