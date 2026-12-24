"""Tests for what a run discloses: snap moves, provenance, fingerprint."""

import subprocess
import sys
from pathlib import Path
from types import MappingProxyType
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')
pytest.importorskip('rasterio')

from accessmetrics import cli, jvm, manifest, prepare
from accessmetrics.pipeline import run_city
from accessmetrics.smoke import smoke_city
from synthetic_city import SNAPSHOT, make_data_dir, read_json, table_factory

BATCH = 2
FIRST, THIRD = 100, 300
# latitude degrees: about 222 m and about 55 m
MOVED = MappingProxyType({FIRST: 0.002, THIRD: 0.0005})
LONGEST_M = 222.2
TOTAL_POP = 1000
CENTRE_POP = 300
SHA1_LEN = 40
MUNICIPALITY, CENTRE = 'municipality', 'urban_centre'


@pytest.fixture
def data_dir(tmp_path):
    """Return the synthetic city on disk."""
    return make_data_dir(tmp_path)


@pytest.fixture
def written(data_dir, monkeypatch):
    """Run the pipeline, no JVM in sight, with two moved cells."""
    monkeypatch.setattr(jvm, '_jpype', lambda: None)
    out_dir = run_city(
        data_dir,
        prepare.locate(data_dir, None),
        batch_size=BATCH,
        router_factory=table_factory(moves=MOVED),
    )
    return read_json(out_dir / 'manifest.json')


def test_snap_moves_longest_and_far_population(written):
    """Only the 222 m cell is over 100 m; the 55 m one is not counted."""
    found = written['snap_moves'][MUNICIPALITY]
    assert found['longest_m'] == pytest.approx(LONGEST_M, abs=1)
    assert (found['threshold_m'], found['moved_count']) == (100, 1)
    assert found['moved_population'] == FIRST


def test_snap_moves_share_per_domain(written):
    """The share is of the domain's own population."""
    moves = written['snap_moves']
    assert set(moves) == {MUNICIPALITY, CENTRE}
    assert moves[MUNICIPALITY]['moved_share'] == FIRST / TOTAL_POP
    assert moves[CENTRE]['moved_share'] == FIRST / CENTRE_POP


def test_snap_moves_ignore_unsnapped_cells(data_dir):
    """A cell with no street has no distance, so it cannot be the longest."""
    report = smoke_city(
        data_dir,
        gtfs=None,
        router_factory=table_factory(moves={FIRST: 0.01}, unsnapped={0, 1}),
    )
    assert report['snap_moves'][MUNICIPALITY]['longest_m'] < 1200  # noqa: WPS432


def test_smoke_reports_snap_moves(data_dir):
    """smoke.json carries the same figures, per domain."""
    report = smoke_city(
        data_dir,
        gtfs=None,
        router_factory=table_factory(moves=MOVED),
    )
    assert report['snap_moves'][CENTRE]['moved_count'] == 1


def test_manifest_gtfs_provenance(written):
    """The feed entry names its URL, licence and snapshot date."""
    gtfs = written['gtfs']
    profile = cli.load_city_for_path(Path('sofia'))
    assert gtfs['url'] == profile['feeds']['static']
    assert gtfs['licence'] == profile['attribution']['feed_licences']['static']
    assert gtfs['date'] == SNAPSHOT


def test_manifest_unsnapped_per_domain(written):
    """Count, population and share for the municipality and the centre."""
    unsnapped = written['cells']['unsnapped']
    assert set(unsnapped) == {MUNICIPALITY, CENTRE}
    assert unsnapped[CENTRE] == {'count': 0, 'population': 0, 'share': 0}


def test_manifest_code_state_and_limits(written):
    """Commit and modified flag are recorded; without a JVM no limits."""
    assert set(written['code']) == {'commit', 'modified'}
    assert len(written['code']['commit']) == SHA1_LEN
    assert written['engine_limits_m'] is None


def test_code_state_without_git():
    """No git: both fields say unknown."""
    with mock.patch.object(subprocess, 'run', side_effect=FileNotFoundError):
        found = manifest.code_state()
    assert found == {'commit': 'unknown', 'modified': 'unknown'}


CHANGES = ({'lat': 42.0}, {'lon': 23.0}, {'pop': 7})


def fingerprint(run, **change) -> dict:
    """Return the fingerprint with the first cell changed as asked."""
    first, *rest = run.city.cells
    cells = [first._replace(**change), *rest]
    changed = run._replace(city=run.city._replace(cells=cells))
    return manifest.build_fingerprint(changed, BATCH)


@pytest.mark.parametrize('change', CHANGES)
def test_fingerprint_follows_cell_values(data_dir, change):
    """Same keys with another point or count is another fingerprint."""
    run = prepare.load_run(data_dir, prepare.locate(data_dir, None))
    before, after = fingerprint(run), fingerprint(run, **change)
    assert before['cells_sha256'] != after['cells_sha256']


def test_fingerprint_holds_code_state(data_dir):
    """The commit and the modified flag are part of what a batch came from."""
    run = prepare.load_run(data_dir, prepare.locate(data_dir, None))
    assert (
        manifest.build_fingerprint(run, BATCH)['code'] == manifest.code_state()
    )
