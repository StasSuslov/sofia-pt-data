"""Guards on the three R5 behaviours the published method relies on.

The routing runs on a synthetic street and timetable whose answers are known
in advance: a 6.5 km street along a parallel, one bus line from stop A to
stop B, two departures from A, and a point 10 km north with no street.
"""

import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')
pytest.importorskip('geopandas')
osmium = pytest.importorskip('osmium')

import numpy as np  # noqa: E402  # after the importorskip guards
from accessmetrics.models import Cell  # noqa: E402  # after the guards
from accessmetrics.routing import R5Router  # noqa: E402  # after the guards

MIN_JDK = 21
LAT = 42.7
LON = 23.3
METRES_PER_DEG_LAT = 111320.0
STREET_M = 6500
NODE_STEP_M = 100
O_M, A_M, B_M, D_M = 0, 200, 5800, 6000
X_NORTH_M = 10000
SERVICE_DAY = dt.date.fromisoformat('2026-12-14')
MEDIAN = 50
TIGHT_MAX_MIN = 30
CACHE_ENV = 'XDG_CACHE_HOME'
STOPS_HEADER = 'stop_id,stop_name,stop_lat,stop_lon\n'

GTFS_FILES = (
    (
        'agency.txt',
        (
            'agency_id,agency_name,agency_url,agency_timezone\n'
            'T,Test,https://example.org,Europe/Sofia\n'
        ),
    ),
    ('routes.txt', 'route_id,agency_id,route_short_name,route_type\nR,T,1,3\n'),
    ('calendar_dates.txt', 'service_id,date,exception_type\nW,20261214,1\n'),
    ('trips.txt', 'route_id,service_id,trip_id\nR,W,T1\nR,W,T2\n'),
    (
        'stop_times.txt',
        (
            'trip_id,arrival_time,departure_time,stop_id,stop_sequence\n'
            'T1,07:10:00,07:10:00,A,1\n'
            'T1,07:15:00,07:15:00,B,2\n'
            'T2,07:40:00,07:40:00,A,1\n'
            'T2,07:45:00,07:45:00,B,2\n'
        ),
    ),
)


def java_major() -> int:
    """Return the major version of the JDK that r5py would start, or 0."""
    home = os.environ.get('JAVA_HOME')
    java = shutil.which('java', path=f'{home}/bin' if home else None)
    if not java:
        return 0
    banner = subprocess.run(
        [java, '-version'],
        capture_output=True,
        text=True,
        check=False,
    ).stderr
    found = re.search(r'version "(\d+)', banner)
    return int(found.group(1)) if found else 0


pytestmark = pytest.mark.skipif(
    java_major() < MIN_JDK,
    reason=f'needs a JDK of at least {MIN_JDK}',
)


def lon_at(metres: float) -> float:
    """Longitude of a point the given distance east of the street start."""
    return LON + metres / (METRES_PER_DEG_LAT * np.cos(np.radians(LAT)))


def write_street(path: Path) -> None:
    """Write the street as nodes every 100 m joined by residential ways."""
    ids = list(range(1, STREET_M // NODE_STEP_M + 2))
    with osmium.SimpleWriter(str(path)) as writer:
        for node_id in ids:
            writer.add_node(
                osmium.osm.mutable.Node(
                    id=node_id,
                    location=(lon_at((node_id - 1) * NODE_STEP_M), LAT),
                ),
            )
        # one way per 100 m: R5 drops a street graph of fewer than 40 vertices
        for first in ids[:-1]:
            writer.add_way(
                osmium.osm.mutable.Way(
                    id=first,
                    nodes=[first, first + 1],
                    tags={'highway': 'residential'},
                ),
            )


def stops_csv() -> str:
    """Return stops.txt with A and B on the street."""
    rows = [STOPS_HEADER]
    for stop, metres in (('A', A_M), ('B', B_M)):
        rows.append(f'{stop},{stop},{LAT},{lon_at(metres)}\n')
    return ''.join(rows)


def write_gtfs(path: Path) -> None:
    """Write the timetable."""
    with zipfile.ZipFile(path, 'w') as feed:
        feed.writestr('stops.txt', stops_csv())
        for name, body in GTFS_FILES:
            feed.writestr(name, body)


def make_cell(key: str, lon: float, lat: float) -> Cell:
    """Build a cell at a place; only lon and lat matter for routing."""
    return Cell(key, (0, 0), 0, 0, lon, lat, 1, in_urban_centre=True)


@pytest.fixture(scope='module')
def router(tmp_path_factory):
    """One router over cells O (0), D (1) and X (2)."""
    work = tmp_path_factory.mktemp('r5')
    os.environ[CACHE_ENV] = str(work / 'cache')
    write_street(work / 'street.osm.pbf')
    write_gtfs(work / 'feed.zip')
    cells = [
        make_cell('O', lon_at(O_M), LAT),
        make_cell('D', lon_at(D_M), LAT),
        make_cell('X', lon_at(O_M), LAT + X_NORTH_M / METRES_PER_DEG_LAT),
    ]
    return R5Router(
        osm_pbf=work / 'street.osm.pbf',
        gtfs_zip=work / 'feed.zip',
        cells=cells,
    )


def minutes_o_to_d(  # noqa: WPS211
    net,
    clock: tuple[int, int],
    *,
    window_min: int = 1,
    max_min: int = 60,
    percentile: int = MEDIAN,
) -> float:
    """Travel time from O to D in minutes for a departure on the service day."""
    matrix = net.travel_times(
        [0],
        departure=dt.datetime.combine(SERVICE_DAY, dt.time(*clock)),
        window=dt.timedelta(minutes=window_min),
        percentiles=[percentile],
        max_time=dt.timedelta(minutes=max_min),
    )
    return float(matrix[percentile][0, 1])


def test_wait_counts_from_departure_minute(router):
    """O to D is 2.5 min walk, wait, 5 min ride and 2.5 min walk."""
    early = minutes_o_to_d(router, (7, 0))
    later = minutes_o_to_d(router, (7, 5))
    assert 16 <= early <= 20  # noqa: WPS432  # expected 17.5
    assert 4 <= early - later <= 6  # noqa: WPS432


def test_beyond_max_time_is_nan(router):
    """The 07:09 walker misses the 07:10 bus and takes the 07:40 one."""
    assert 37 <= minutes_o_to_d(router, (7, 9)) <= 41  # noqa: WPS432
    tight = minutes_o_to_d(router, (7, 9), max_min=TIGHT_MAX_MIN)
    assert np.isnan(tight)


def test_one_minute_window_is_one_departure(router):
    """A one-minute window sees one departure, a ten-minute one sees more."""
    assert 11 <= minutes_o_to_d(router, (7, 5)) <= 14  # noqa: WPS432
    ten_minutes = minutes_o_to_d(router, (7, 5), window_min=10)
    assert ten_minutes > 30  # noqa: WPS432


def test_unsnapped_point_is_reported(router):
    """X is 10 km from any street, O and D lie on it."""
    assert router.unsnapped() == {2}


def test_unsnapped_cells_keep_indices(router):
    """X as an origin gives a NaN row, X as a destination a NaN column."""
    matrix = router.travel_times(
        [2, 0],
        departure=dt.datetime.combine(SERVICE_DAY, dt.time(7, 0)),
        window=dt.timedelta(minutes=1),
        percentiles=[MEDIAN],
        max_time=dt.timedelta(minutes=60),
    )[MEDIAN]
    assert matrix.shape == (2, 3)
    assert np.isnan(matrix[0]).all()
    assert np.isnan(matrix[1, 2])
    assert matrix[1, 1] > 0
