"""Tests for the guards: urban centre, calendar, profile slips."""

import shutil
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')
pytest.importorskip('rasterio')

from accessmetrics import cityread, cli, prepare
from accessmetrics.pipeline import run_city
from accessmetrics.runner import AccessibilityStop
from accessmetrics.smoke import smoke_city
from shapely.geometry import box
from synthetic_city import SNAPSHOT, make_data_dir, read_json, table_factory

BATCH = 2
STOP_CODE = 3
OUTSIDE = box(0, 0, 1, 1)


@pytest.fixture
def data_dir(tmp_path):
    """Return the synthetic city on disk."""
    return make_data_dir(tmp_path)


def rewrite_member(path: Path, name: str, text: str) -> None:
    """Replace one member of a zip, or add it."""
    with zipfile.ZipFile(path) as source:
        kept = {
            member: source.read(member)
            for member in source.namelist()
            if member != name
        }
    with zipfile.ZipFile(path, 'w') as target:
        for member, body in kept.items():
            target.writestr(member, body)
        target.writestr(name, text)


def run_with(data_dir: Path) -> Path:
    """Run the pipeline on the synthetic city with a fake router."""
    return run_city(
        data_dir,
        prepare.locate(data_dir, None),
        batch_size=BATCH,
        router_factory=table_factory(),
    )


@pytest.fixture
def no_urban_centre(data_dir, monkeypatch):
    """Make the profile say null and drop the archived source."""
    profile = cli.load_city_for_path(data_dir)
    profile['accessibility']['urban_centre'] = None
    monkeypatch.setattr(cityread, 'load_city_for_path', lambda path: profile)
    monkeypatch.setattr(prepare, 'load_city_for_path', lambda path: profile)
    shutil.rmtree(data_dir / 'accessibility' / 'inputs' / 'urban_centre')


@pytest.mark.usefixtures('no_urban_centre')
def test_run_without_urban_centre(data_dir):
    """A profile that says null runs on the municipality alone."""
    written = run_with(data_dir)
    assert not (written / 'cells_urban_centre.csv.gz').exists()
    assert 'urban_centre' not in read_json(written / 'manifest.json')['inputs']


@pytest.mark.usefixtures('no_urban_centre')
def test_smoke_without_urban_centre(data_dir):
    """Smoke reports the municipality only."""
    report = smoke_city(data_dir, gtfs=None, router_factory=table_factory())
    assert set(report['unsnapped']) == {'municipality'}


def test_urban_centre_without_cells_stops(data_dir, monkeypatch):
    """A polygon that holds no cell is an error, not a silent drop."""
    monkeypatch.setattr(
        cityread,
        'read_urban_centre',
        lambda *args, **options: OUTSIDE,
    )
    with pytest.raises(AccessibilityStop, match='urban centre'):
        run_with(data_dir)


@pytest.mark.parametrize(
    ('member', 'text'),
    [
        ('calendar.txt', 'service_id,monday\nS,1\n'),
        (
            'calendar_dates.txt',
            'service_id,date,exception_type\nS,20261215,2\n',
        ),
    ],
)
def test_unread_calendar_exits_with_one_line(data_dir, capsys, member, text):
    """Weekly rules or removals would be ignored: exit 3, one line."""
    feed = data_dir / 'static' / f'gtfs_{SNAPSHOT}.zip'
    rewrite_member(feed, member, text)
    with pytest.raises(SystemExit) as stopped:
        cli.main(['run', str(data_dir)])
    assert stopped.value.code == STOP_CODE
    assert capsys.readouterr().err.count('\n') == 1


def test_empty_calendar_is_read(data_dir):
    """A calendar.txt with a header only changes nothing."""
    feed = data_dir / 'static' / f'gtfs_{SNAPSHOT}.zip'
    rewrite_member(feed, 'calendar.txt', 'service_id,monday\n')
    assert prepare.locate(data_dir, None).day.departures
