"""District boundary, urban centre raster and feed of a four-cell city."""

import json
import zipfile
from pathlib import Path
from types import MappingProxyType

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio import transform as raster_transform
from synthetic_files import METRIC_CRS, centre, feature, geojson, lon_lat

RASTER_CRS = 'EPSG:3035'
WRITE = 'w'
HALF_M = 3000
SQUARE = (
    (-HALF_M, -HALF_M),
    (HALF_M, -HALF_M),
    (HALF_M, HALF_M),
    (-HALF_M, HALF_M),
    (-HALF_M, -HALF_M),
)
TILE_M = 1000
TILES = 4
NODATA = -3.4e38
CLUSTER = 111
FEED = MappingProxyType({
    'feed_info.txt': 'feed_start_date,feed_end_date\n20261215,20271215\n',
    'calendar_dates.txt': 'service_id,date,exception_type\nS,20261215,1\n',
    'trips.txt': 'trip_id,service_id,route_id\nT,S,R\n',
    'stop_times.txt': 'trip_id,stop_sequence\nT,0\nT,1\n',
})


def _origin():
    to_raster = Transformer.from_crs(METRIC_CRS, RASTER_CRS, always_xy=True)
    east, north = to_raster.transform(*centre())
    half = TILES // 2 * TILE_M
    return raster_transform.from_origin(
        east - half,
        north + half,
        TILE_M,
        TILE_M,
    )


def _write_clusters(tif: Path) -> None:
    grid = np.full((TILES, TILES), NODATA, dtype='float32')
    grid[1:3, 1:3] = CLUSTER
    with rasterio.open(
        tif,
        WRITE,
        driver='GTiff',
        height=TILES,
        width=TILES,
        count=1,
        dtype='float32',
        crs=RASTER_CRS,
        nodata=NODATA,
        transform=_origin(),
    ) as target:
        target.write(grid, 1)


def write_urban_centre(path: Path) -> None:
    """Write a zip with a raster of one cluster, the central 2 km square."""
    tif = path.with_suffix('.tif')
    _write_clusters(tif)
    with zipfile.ZipFile(path, WRITE) as archive:
        archive.write(tif, 'clusters.tif')


def write_gtfs(path: Path) -> None:
    """Write a feed with one departure on a Tuesday."""
    with zipfile.ZipFile(path, WRITE) as feed:
        for name, text in FEED.items():
            feed.writestr(name, text)


def _ring() -> list[list[float]]:
    east, north = centre()
    return [lon_lat(east + dx, north + dy) for dx, dy in SQUARE]


def write_municipality(path: Path) -> None:
    """Write a zip with one square district around the centre."""
    polygon = geojson('Polygon', coordinates=[_ring()])
    collection = geojson('FeatureCollection', features=[feature(polygon)])
    with zipfile.ZipFile(path, WRITE) as archive:
        archive.writestr('districts.geojson', json.dumps(collection))
