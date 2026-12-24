"""Tests for the outputs: domains, files, manifest and the run pipeline."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')
pytest.importorskip('rasterio')

import numpy as np
from accessmetrics import cli
from accessmetrics.domains import domain_table
from accessmetrics.output import CELL_HEADER
from accessmetrics.pipeline import run_city
from accessmetrics.prepare import locate
from accessmetrics.runner import AccessibilityStop
from accessmetrics.smoke import smoke_city
from synthetic_city import (
    CELL_COUNT,
    SERVICE_DAY,
    SNAPSHOT,
    TRAVEL,
    make_data_dir,
    read_cells_csv,
    read_json,
    table_factory,
)

HEADER = (
    'key,lon,lat,x,y,pop,in_urban_centre,snapped,a30,a45,p30,p45,perf30,'
    'perf45,a30_p25,a30_p50,a30_p75,a45_p25,a45_p50,a45_p75'
)
OUT_NAME = f'{SNAPSHOT}_{SERVICE_DAY}'
BATCH = 2
SHA256_LEN = 64
STOP_CODE = 3
FIRST, SECOND = 100, 200
FIELDS = ('a30', 'a45', 'p30', 'p45')
# accessibility and proximity within 30 and 45 minutes, worked out by hand
MUNICIPALITY_FIRST = (300, 600, 1000, 1000)
MUNICIPALITY_SECOND = (500, 600, 1000, 1000)
CENTRE_FIRST = (300, 300, 300, 300)
CENTRE_SECOND = (200, 300, 300, 300)
CENTRE_POP = 300
CENTRE_ACC_FIRST, CENTRE_ACC_SECOND = 300, 200
CENTRE_MEAN = (
    FIRST * CENTRE_ACC_FIRST + SECOND * CENTRE_ACC_SECOND
) / CENTRE_POP
PERF30_FIRST, PERF45_FIRST = 30.0, 60.0
TO_SECOND = TRAVEL[0][2] + 1
TO_FIRST = TRAVEL[2][2] + 1
TINY = 50
UNSNAPPED_MATRIX = np.array(
    [[0, 5, 255], [5, 0, 255], [255, 255, 255]],
    dtype=np.uint8,
)


def figures(row: dict) -> tuple:
    """Return the whole-number columns of a CSV row."""
    return tuple(int(row[name]) for name in FIELDS)


@pytest.fixture(scope='module')
def finished(tmp_path_factory):
    """Run the whole pipeline once on the synthetic city."""
    data_dir = make_data_dir(tmp_path_factory.mktemp('city'))
    written = run_city(
        data_dir,
        locate(data_dir, None),
        batch_size=BATCH,
        router_factory=table_factory(),
    )
    return data_dir, written


@pytest.fixture(scope='module')
def out_dir(finished):
    """Return the output directory of the finished run."""
    return finished[1]


def test_cells_csv_header_exact():
    """The column order of the published file."""
    assert ','.join(CELL_HEADER) == HEADER


def test_run_municipality_hand_values(out_dir):
    """Accessibility and proximity of cells A and B over the municipality."""
    rows = read_cells_csv(out_dir / 'cells.csv.gz')
    assert figures(rows[FIRST]) == MUNICIPALITY_FIRST
    assert figures(rows[SECOND]) == MUNICIPALITY_SECOND


def test_run_performance_and_percentiles(out_dir):
    """Performance is a percentage; the percentile columns use their matrix."""
    first = read_cells_csv(out_dir / 'cells.csv.gz')[FIRST]
    assert float(first['perf30']) == pytest.approx(PERF30_FIRST)
    assert float(first['perf45']) == pytest.approx(PERF45_FIRST)
    assert (first['a30_p25'], first['a45_p25']) == ('100', '300')


def test_run_urban_centre_hand_values(out_dir):
    """The urban centre file holds A and B with a domain of their own."""
    rows = read_cells_csv(out_dir / 'cells_urban_centre.csv.gz')
    assert sorted(rows) == [FIRST, SECOND]
    assert figures(rows[FIRST]) == CENTRE_FIRST
    assert figures(rows[SECOND]) == CENTRE_SECOND
    assert float(rows[FIRST]['perf30']) == pytest.approx(100.0)
    assert float(rows[SECOND]['perf30']) == pytest.approx(
        100 * SECOND / CENTRE_POP,
    )


def test_asymmetric_matrix_is_not_transposed(out_dir):
    """core_minutes.npy keeps the row as the origin."""
    order = list(read_cells_csv(out_dir / 'cells.csv.gz'))
    core = np.load(out_dir / 'core_minutes.npy')
    first, second = order.index(FIRST), order.index(SECOND)
    assert core[first, second] == TO_SECOND
    assert core[second, first] == TO_FIRST
    assert core[first, first] == 0


def test_summary_per_domain(out_dir):
    """Weighted means on the core matrix and accessibility for percentiles."""
    summary = read_json(out_dir / 'summary.json')
    centre = summary['urban_centre']['core']['30']
    assert centre['accessibility'] == pytest.approx(CENTRE_MEAN)
    assert centre['population_counted'] == CENTRE_POP
    assert set(summary['municipality']) == {'core', 'p25', 'p50', 'p75'}
    assert set(summary['municipality']['p25']['45']) == {'accessibility'}


def test_manifest_has_every_input_sha256(out_dir):
    """Every archived input is recorded with its hash and provenance."""
    inputs = read_json(out_dir / 'manifest.json')['inputs']
    assert len(inputs) == len((
        'population',
        'municipality',
        'street_network',
        'urban_centre',
    ))
    entries = inputs.values()
    assert {len(entry['sha256']) for entry in entries} == {SHA256_LEN}
    assert all(entry['url'] and entry['licence'] for entry in entries)


def test_manifest_feed_cells_and_parameters(out_dir):
    """Feed, parameters, cells and timing are recorded."""
    manifest = read_json(out_dir / 'manifest.json')
    gtfs, cells = manifest['gtfs'], manifest['cells']
    assert manifest['schema_version'] == 1
    assert (gtfs['service_day'], gtfs['dropped_files']) == (SERVICE_DAY, [])
    assert (gtfs['dropped_stops'], cells['count']) == (0, CELL_COUNT)
    assert cells['unsnapped']['municipality']['count'] == 0
    assert {'params', 'versions', 'timing'} <= set(manifest)


def test_output_appears_only_complete(finished):
    """No temporary sibling is left and a second run refuses to overwrite."""
    data_dir, written = finished
    assert written.name == OUT_NAME
    assert not list(written.parent.glob('*.tmp'))
    with pytest.raises(AccessibilityStop, match='already exists'):
        run_city(
            data_dir,
            locate(data_dir, None),
            batch_size=BATCH,
            router_factory=table_factory(),
        )


def test_run_writes_nothing_when_stopped(tmp_path):
    """Too many unsnapped people: no output directory."""
    data_dir = make_data_dir(tmp_path)
    with pytest.raises(AccessibilityStop):
        run_city(
            data_dir,
            locate(data_dir, None),
            batch_size=BATCH,
            router_factory=table_factory(unsnapped={0}),
        )
    assert not (data_dir / 'accessibility' / OUT_NAME).exists()


def test_unsnapped_cells_kept_in_proximity_only():
    """An unsnapped cell keeps its proximity, has no accessibility or weight."""
    near = np.array([350, 350, 350])
    table, summary = domain_table(
        dict.fromkeys(('core', 'p25', 'p50', 'p75'), UNSNAPPED_MATRIX),
        pop=np.array([FIRST, SECOND, TINY]),
        snapped=np.array([True, True, False]),
        members=np.ones(3, dtype=bool),
        prox={30: near, 45: near},
    )
    assert table.columns['a30'] == [CENTRE_POP, CENTRE_POP, None]
    assert table.columns['p30'] == [350, 350, 350]
    assert table.columns['perf30'][2] is None
    assert summary['core']['30']['population_counted'] == CENTRE_POP


def test_cli_stop_gives_stop_exit_code(tmp_path, capsys):
    """No archived inputs: one line on stderr, exit code 3."""
    with pytest.raises(SystemExit) as stopped:
        cli.main(['run', str(tmp_path / 'sofia')])
    assert stopped.value.code == STOP_CODE
    assert capsys.readouterr().err.count('\n') == 1


def test_smoke_reports_timings_and_no_results(tmp_path):
    """smoke.json has sizes and times, and no travel time or population sum."""
    data_dir = make_data_dir(tmp_path)
    report = smoke_city(data_dir, gtfs=None, router_factory=table_factory())
    timings = {'network_build_sec', 'first_run_sec', 'warm_run_sec'}
    assert read_json(data_dir / 'accessibility' / 'smoke.json') == report
    shares = report['unsnapped']
    assert set(shares) == {'municipality', 'urban_centre'}
    assert {found['share'] for found in shares.values()} == {0}
    assert timings | {'supplement_run_sec', 'estimate_hours'} <= set(report)
    assert not {'travel_time', 'reachable', 'accessibility'} & set(report)


def test_smoke_stops_when_every_cell_is_unsnapped(tmp_path):
    """No origin to time: a clear stop, not a max() error."""
    data_dir = make_data_dir(tmp_path)
    everyone = set(range(CELL_COUNT))
    with pytest.raises(AccessibilityStop, match='unsnapped'):
        smoke_city(
            data_dir,
            gtfs=None,
            router_factory=table_factory(unsnapped=everyone),
        )
