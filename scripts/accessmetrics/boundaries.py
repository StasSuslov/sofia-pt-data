"""Municipality and urban centre boundaries in the metric projection."""

import json
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import shapes
from shapely import transform as shapely_transform
from shapely import unary_union
from shapely.geometry import shape
from shapely.geometry.base import BaseGeometry


def reproject(geometry: BaseGeometry, transformer: Transformer) -> BaseGeometry:
    """Return the geometry with its coordinates passed through a transformer."""
    return shapely_transform(
        geometry,
        lambda coords: np.column_stack(transformer.transform(*coords.T)),
    )


def top_level_member(path: Path, suffixes: tuple[str, ...]) -> str:
    """Return the first archive member at the top level with a suffix."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
    return next(
        name
        for name in names
        if name.lower().endswith(suffixes) and '/' not in name
    )


def read_municipality(path: Path, *, to_metric: Transformer) -> BaseGeometry:
    """Return the union of the district polygons, in the metric CRS."""
    member = top_level_member(path, ('.geojson', '.json'))
    with zipfile.ZipFile(path) as archive:
        collection = json.loads(archive.read(member))
    districts = [
        shape(district['geometry']) for district in collection['features']
    ]
    return reproject(unary_union(districts), to_metric)


def read_raster_shapes(path: Path) -> tuple[list, str]:
    """Return outlines of equal-valued raster regions and the raster CRS."""
    member = top_level_member(path, ('.tif', '.tiff'))
    with rasterio.open(f'/vsizip/{path}/{member}') as raster:
        band = raster.read(1)
        found = shapes(band, mask=band > 0, transform=raster.transform)
        return list(found), raster.crs.to_string()


def group_clusters(found: list) -> dict[float, BaseGeometry]:
    """Union the outlines that carry the same cluster value."""
    grouped = defaultdict(list)
    for outline, cluster in found:
        grouped[cluster].append(shape(outline))
    return {label: unary_union(parts) for label, parts in grouped.items()}


def best_cluster(
    clusters: dict[float, BaseGeometry],
    municipality: BaseGeometry,
) -> BaseGeometry:
    """Return the cluster that overlaps the municipality the most."""
    overlaps = {
        cluster: outline.intersection(municipality).area
        for cluster, outline in clusters.items()
    }
    best = max(overlaps, key=overlaps.get, default=None)
    if not overlaps.get(best):
        raise ValueError(
            'no urban centre cluster has overlap with the municipality',
        )
    return clusters[best]


def read_urban_centre(
    path: Path,
    *,
    metric_crs: str,
    municipality: BaseGeometry,
) -> BaseGeometry:
    """Return all cells of the cluster that overlaps the municipality most."""
    found, crs = read_raster_shapes(path)
    to_raster = Transformer.from_crs(metric_crs, crs, always_xy=True)
    to_metric = Transformer.from_crs(crs, metric_crs, always_xy=True)
    best = best_cluster(
        group_clusters(found),
        reproject(municipality, to_raster),
    )
    return reproject(best, to_metric)
