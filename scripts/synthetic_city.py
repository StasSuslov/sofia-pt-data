"""A four-cell city on disk and a router that answers from a table."""

import csv
import datetime as dt
import gzip
import itertools
import json
from collections.abc import Callable
from functools import partial
from pathlib import Path

import numpy as np
from accessmetrics.inputs import archive_input
from synthetic_files import CELLS, write_census
from synthetic_raster import write_gtfs, write_municipality, write_urban_centre

SNAPSHOT = '2026-12-12'
SERVICE_DAY = '2026-12-15'
# true whole minutes between populations; every other pair takes FAR
TRAVEL = (
    (100, 200, 20),
    (100, 300, 35),
    (200, 100, 40),
    (200, 300, 25),
)
FAR = 59
SUPPLEMENT_EXTRA = 10
PERCENTILES = (25, 50, 75)
MEDIAN = 50
RUNS = 9
CELL_COUNT = len(CELLS)


def write_empty(path: Path) -> None:
    """Write a street network no fake router reads."""
    path.write_bytes(b'')


WRITERS = (
    ('population', 'sofiaplan-218.geojson', write_census),
    ('municipality', 'regions_sofia.zip', write_municipality),
    ('street_network', 'bulgaria.osm.pbf', write_empty),
    ('urban_centre', 'gisco-hdens-clst-2011.zip', write_urban_centre),
)


def _fetch(write: Callable, url: str, dest: Path) -> str:
    write(dest)
    return url


def make_data_dir(tmp_path: Path) -> Path:
    """Archive the synthetic inputs and a feed under tmp/sofia."""
    data_dir = tmp_path / 'sofia'
    for kind, name, write in WRITERS:
        archive_input(
            url='https://example.org/x',
            licence='test',
            kind_dir=data_dir / 'accessibility' / 'inputs' / kind,
            file_name=name,
            day=dt.date.fromisoformat(SNAPSHOT),
            fetch=partial(_fetch, write),
        )
    (data_dir / 'static').mkdir()
    write_gtfs(data_dir / 'static' / f'gtfs_{SNAPSHOT}.zip')
    return data_dir


class TableRouter:
    """Answers from the TRAVEL table by population, the same for every run."""

    def __init__(
        self,
        cells: list,
        *,
        unsnapped: set | None = None,
        calls: list | None = None,
        crash_at: int | None = None,
        moves: dict | None = None,
    ) -> None:
        """Build the true minutes matrix over the cells."""
        known = {(src, dst): minutes for src, dst, minutes in TRAVEL}
        pops = [cell.pop for cell in cells]
        self.true_minutes = np.array(
            [[known.get((src, dst), FAR) for dst in pops] for src in pops],
            dtype=float,
        )
        self.lost = set(unsnapped or ())
        self.calls = [] if calls is None else calls
        self.crash_at = crash_at
        # population of a cell to degrees of latitude its snapped point is north
        self.moves = moves or {}
        self.cells = cells

    def unsnapped(self) -> set[int]:
        """Return the cells without a street."""
        return set(self.lost)

    def snapped_lonlat(self) -> np.ndarray:
        """Return each cell on its street: moved north as asked, NaN if lost."""
        found = np.array([[cell.lon, cell.lat] for cell in self.cells])
        north = [self.moves.get(cell.pop, 0) for cell in self.cells]
        found.T[1] += north
        found[sorted(self.lost)] = np.nan
        return found

    def travel_times(self, origins: list[int], **options) -> dict:
        """Return the true minutes as the median, like R5Router."""
        return {MEDIAN: self.true_minutes[origins]}

    def core_rows(self, origins: list[int], start: dt.datetime) -> np.ndarray:
        """Return the true minutes once per core departure."""
        if self.crash_at == len(self.calls):
            raise RuntimeError('simulated crash')
        self.calls.append(list(origins))
        rows = self.true_minutes[origins]
        return np.stack(list(itertools.repeat(rows, RUNS)))

    def supplement_rows(self, origins: list[int], start: dt.datetime) -> dict:
        """Return the true minutes plus a delay for each percentile."""
        later = self.true_minutes[origins] + SUPPLEMENT_EXTRA
        return dict.fromkeys(PERCENTILES, later)


def table_factory(**options) -> Callable:
    """Return a router factory with fixed options."""
    return lambda osm_pbf, gtfs_zip, cells: TableRouter(cells, **options)


def read_cells_csv(path: Path) -> dict[int, dict]:
    """Return the rows of a gzip CSV keyed by population."""
    with gzip.open(path, 'rt', encoding='utf-8', newline='') as source:
        return {int(row['pop']): row for row in csv.DictReader(source)}


def read_json(path: Path) -> dict:
    """Return the JSON document in a file."""
    return json.loads(path.read_text(encoding='utf-8'))
