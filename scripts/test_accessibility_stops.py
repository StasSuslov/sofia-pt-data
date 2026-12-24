"""Tests for the stop rules, the fingerprint and a resumed run."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')
pytest.importorskip('rasterio')

from accessmetrics import constants
from accessmetrics.manifest import build_fingerprint
from accessmetrics.models import Cell
from accessmetrics.pipeline import run_city
from accessmetrics.prepare import load_run, locate
from accessmetrics.stop import AccessibilityStop
from accessmetrics.unsnapped import check_unsnapped
from synthetic_city import CELL_COUNT, make_data_dir, table_factory

ORIGIN = (0, 0)
HEAVY = 9900
JUST_OVER = 101
JUST_UNDER = 99
CENTRE_POP = 1000
OUTSIDE_POP = 100000
CENTRE_LOST = 50
BATCH = 2
OTHER_OFFSET = 0.25
SAME_FILES = ('cells.csv.gz', 'cells_urban_centre.csv.gz', 'core_minutes.npy')


def cell_of(pop: int, *, centre: bool = False) -> Cell:
    """Return a cell that only carries a population."""
    return Cell(f'k{pop}', ORIGIN, 0, 0, 0, 0, pop, in_urban_centre=centre)


def run_with(data_dir: Path, **options) -> Path:
    """Run the pipeline on the synthetic city with a fake router."""
    return run_city(
        data_dir,
        locate(data_dir, None),
        batch_size=BATCH,
        router_factory=table_factory(**options),
    )


def test_stop_rule_at_one_percent():
    """1.01 percent of the population unsnapped stops, 0.99 passes."""
    with pytest.raises(AccessibilityStop, match='unsnapped'):
        check_unsnapped([cell_of(HEAVY), cell_of(JUST_OVER)], {1})
    check_unsnapped([cell_of(HEAVY), cell_of(JUST_UNDER)], {1})
    check_unsnapped([cell_of(HEAVY), cell_of(JUST_UNDER)], set())


def test_stop_rule_applies_to_the_urban_centre():
    """Only the urban centre is over the limit: the message names it."""
    cells = [
        cell_of(CENTRE_POP, centre=True),
        cell_of(CENTRE_LOST, centre=True),
        cell_of(OUTSIDE_POP),
    ]
    with pytest.raises(AccessibilityStop, match='urban_centre'):
        check_unsnapped(cells, {1})


def test_domain_without_population_stops():
    """A domain with nobody in it is a clear stop, not a division by zero."""
    with pytest.raises(AccessibilityStop, match='no population'):
        check_unsnapped([cell_of(0), cell_of(0)], set())


def test_run_stops_when_every_cell_is_unsnapped(tmp_path):
    """Every cell unsnapped: a stop that names the share, no traceback."""
    with pytest.raises(AccessibilityStop, match='unsnapped'):
        run_with(
            make_data_dir(tmp_path),
            unsnapped=set(range(CELL_COUNT)),
        )


def test_fingerprint_follows_offsets(tmp_path, monkeypatch):
    """A rounding offset change moves the fingerprint."""
    data_dir = make_data_dir(tmp_path)
    run = load_run(data_dir, locate(data_dir, None))
    before = build_fingerprint(run, BATCH)
    monkeypatch.setattr(constants, 'CORE_MEAN_OFFSET_MIN', OTHER_OFFSET)
    assert build_fingerprint(run, BATCH) != before


def test_fingerprint_follows_dropped_files(tmp_path, monkeypatch):
    """A GTFS_DROP_FILES change moves the fingerprint, which has versions."""
    data_dir = make_data_dir(tmp_path)
    run = load_run(data_dir, locate(data_dir, None))
    before = build_fingerprint(run, BATCH)
    monkeypatch.setattr(constants, 'GTFS_DROP_FILES', ('shapes.txt',))
    assert build_fingerprint(run, BATCH) != before
    assert 'versions' in before


def test_interrupted_run_resumes_same(tmp_path):
    """A crash after one batch, then a rerun: same files, missing work only."""
    whole = run_with(make_data_dir(tmp_path / 'whole'))
    data_dir = make_data_dir(tmp_path / 'resumed')
    with pytest.raises(RuntimeError, match='simulated'):
        run_with(data_dir, crash_at=1)
    calls = []
    resumed = run_with(data_dir, calls=calls)
    assert len(calls) == 1
    for name in SAME_FILES:
        assert (resumed / name).read_bytes() == (whole / name).read_bytes()
