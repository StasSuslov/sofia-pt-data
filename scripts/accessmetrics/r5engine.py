"""The calls into r5py, kept apart from the method that uses them."""

import importlib
import sys
import warnings
from pathlib import Path
from types import ModuleType
from unittest import mock

import geopandas
import numpy as np
import pandas as pd

from accessmetrics.constants import MAX_RIDES, WALK_SPEED_KMH
from accessmetrics.models import Cell

WGS84 = 'EPSG:4326'
MEDIAN = 50
SHORT_WINDOW_WARNING = 'The provided departure time window is below 5 minutes'


def _own_argv():
    """Hide our command line: r5py parses sys.argv for -v, -m and -t."""
    return mock.patch.object(sys, 'argv', sys.argv[:1])


def r5py() -> ModuleType:
    """Import r5py, which also starts the JVM."""
    with _own_argv():
        return importlib.import_module('r5py')


def _forget_links(*inputs: Path) -> None:
    """Remove r5py's cached link to each input, found by its bare name."""
    with _own_argv():
        cache = importlib.import_module('r5py.util').Config().CACHE_DIR
    for path in inputs:
        # r5py never refreshes the link, so a same-named file would be ignored
        (cache / path.name).unlink(missing_ok=True)


def load_network(osm_pbf: Path, gtfs_zip: Path):
    """Build the transport network; r5py caches it by the files' content."""
    _forget_links(osm_pbf, gtfs_zip)
    with _own_argv():
        return r5py().TransportNetwork(osm_pbf, [gtfs_zip])


def snap_cells(network, cells: list[Cell]) -> geopandas.GeoDataFrame:
    """Return cell points snapped to the streets, POINT EMPTY if too far."""
    raw = geopandas.GeoSeries.from_xy(
        [cell.lon for cell in cells],
        [cell.lat for cell in cells],
        crs=WGS84,
    )
    with _own_argv():
        snapped = network.snap_to_network(raw)
    return geopandas.GeoDataFrame(
        {'id': np.arange(len(cells))},
        geometry=snapped,
        crs=WGS84,
    )


def matrix_frame(
    network,
    origins: geopandas.GeoDataFrame,
    destinations: geopandas.GeoDataFrame,
    **request,
) -> pd.DataFrame:
    """Run r5py's travel time matrix; request holds the four varying fields."""
    module = r5py()
    walk = module.TransportMode.WALK
    with warnings.catch_warnings(), _own_argv():
        # the one-minute core window is the method, not a mistake
        warnings.filterwarnings(
            'ignore',
            message=SHORT_WINDOW_WARNING,
            category=RuntimeWarning,
        )
        matrix = module.TravelTimeMatrix(
            network,
            origins=origins,
            destinations=destinations,
            departure=request['departure'],
            departure_time_window=request['window'],
            percentiles=request['percentiles'],
            transport_modes=[module.TransportMode.TRANSIT],
            access_modes=[walk],
            egress_modes=[walk],
            max_time=request['max_time'],
            max_time_walking=request['max_time'],
            speed_walking=WALK_SPEED_KMH,
            max_public_transport_rides=MAX_RIDES,
            snap_to_network=True,
        )
    return pd.DataFrame(matrix)


def densify(
    frame: pd.DataFrame | None,
    row_of: dict[int, int],
    shape: tuple[int, int],
    percentiles: list[int],
) -> dict[int, np.ndarray]:
    """Spread long (from_id, to_id) rows into NaN-filled (b, n) arrays."""
    dense = {percentile: np.full(shape, np.nan) for percentile in percentiles}
    if frame is None:
        return dense
    rows = frame.from_id.map(row_of).to_numpy(dtype=int)
    columns = frame.to_id.to_numpy(dtype=int)
    for percentile in percentiles:
        # r5py names the column plainly only for the default single median
        name = (
            'travel_time'
            if percentiles == [MEDIAN]
            else f'travel_time_p{percentile}'
        )
        dense[percentile][rows, columns] = frame[name].to_numpy(float)
    return dense
