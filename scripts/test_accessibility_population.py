"""Tests for census cells and the proximity measure."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')

import numpy as np
from accessmetrics.grid import hex_center, hex_of, hex_polygon
from accessmetrics.models import Building
from accessmetrics.population import (
    build_cells,
    proximity,
    read_buildings,
    transformers,
)
from shapely.geometry import Point, Polygon, box

METRIC_CRS = 'EPSG:32634'
RADIUS_M = 7500.0
HALF_FLAT_M = 125.0
ORIGIN = 0
LIMIT_M = 10_000_000.0
WORLD = box(-LIMIT_M, -LIMIT_M, LIMIT_M, LIMIT_M)
CENTRE_X, CENTRE_Y = hex_center((0, 0))
OFFSET_M = 20.0
FAR_HEX = (6, 0)
HALF_M = 500.0
SOFIA_LON, SOFIA_LAT = 23.32, 42.7
SCATTER_M = 9000.0
SCATTER_COUNT = 300
SCATTER_POP = 3
JITTER_M = 100.0
JITTER_COUNT = 50
JITTER_POP_MAX = 50
BAD_COUNTS = ('many', -1.0, 2.5, True)
NEAR_POP = 10
BIG_POP = 300
SMALL_POP = 11
TWO_PEOPLE = float(2)
THREE_PEOPLE = float(3)
NO_PEOPLE = 0
UNSORTED_HEXES = ((4, 0), (-3, 2), (0, 0))
MID_M = 3000


def feature(count: object, geometry: dict | None = None) -> dict:
    """Return one census record as the open data portal publishes it."""
    point = geometry or {
        'type': 'MultiPoint',
        'coordinates': [[SOFIA_LON, SOFIA_LAT]],
    }
    return {
        'type': 'Feature',
        'properties': {'nbroi_lica': count},
        'geometry': point,
    }


def write_features(path: Path, features: list[dict]) -> Path:
    """Write a FeatureCollection and return its path."""
    path.write_text(
        json.dumps({'type': 'FeatureCollection', 'features': features}),
        encoding='utf-8',
    )
    return path


def cells_for(buildings, *, urban_centre=None):
    """Build cells inside WORLD with the real projection pair."""
    return build_cells(
        buildings,
        municipality=WORLD,
        urban_centre=urban_centre,
        to_wgs84=transformers(metric_crs=METRIC_CRS)[1],
    )


def one_cell(buildings, **options):
    """Return the only cell the buildings form."""
    cells = cells_for(buildings, **options)
    assert len(cells) == 1
    return cells[0]


def read_file(path: Path):
    """Read a census file with the real projection."""
    return read_buildings(
        path,
        count_field='nbroi_lica',
        to_metric=transformers(metric_crs=METRIC_CRS)[0],
    )


def test_cell_point_is_population_weighted():
    """The cell point sits at three quarters towards the larger building."""
    west = Building(CENTRE_X - OFFSET_M, CENTRE_Y, 100)
    east = Building(CENTRE_X + OFFSET_M, CENTRE_Y, BIG_POP)

    cell = one_cell([west, east])

    assert cell.x == pytest.approx(CENTRE_X + OFFSET_M / 2)
    assert cell.y == pytest.approx(CENTRE_Y)
    # csv writes floats by repr, and numpy's repr is "np.float64(...)"
    assert 'np.' not in repr(cell.x) + repr(cell.y)


def test_cell_population_is_sum():
    """Population of a cell adds up its buildings."""
    near = Building(CENTRE_X, CENTRE_Y, 7)
    other = Building(CENTRE_X + 5, CENTRE_Y + 5, SMALL_POP)

    cell = one_cell([near, other])

    assert cell.pop == near.pop + other.pop
    assert (cell.key, cell.hex) == ('0_0', (0, 0))


def test_buildings_outside_municipality_dropped():
    """A building outside the municipality does not form a cell."""
    inside = Building(CENTRE_X, CENTRE_Y, 5)
    outside = Building(LIMIT_M + OFFSET_M, ORIGIN, 9)

    assert [cell.pop for cell in cells_for([inside, outside])] == [5]


def test_cells_are_sorted_by_key():
    """Cells come back in key order."""
    spots = list(map(hex_center, UNSORTED_HEXES))

    cells = cells_for([Building(*spot, 1) for spot in spots])

    assert [cell.key for cell in cells] == sorted(cell.key for cell in cells)


def jittered(seed: int) -> list[Building]:
    """Return buildings scattered around the centre of the (0, 0) hexagon."""
    rng = np.random.default_rng(seed)
    spots = rng.uniform(-JITTER_M, JITTER_M, (JITTER_COUNT, 2))
    pops = rng.integers(1, JITTER_POP_MAX, JITTER_COUNT).tolist()
    return [
        Building(CENTRE_X + spot[0], CENTRE_Y + spot[1], pop)
        for spot, pop in zip(spots, pops, strict=True)
    ]


def test_weighted_point_lies_in_its_hexagon():
    """A convex cell contains the weighted mean of its buildings."""
    for cell in cells_for(jittered(1)):
        assert hex_of(cell.x, cell.y) == cell.hex


def test_urban_centre_flag_by_weighted_point():
    """The flag follows the weighted point, not the hexagon outline."""
    inside = Building(CENTRE_X, CENTRE_Y, 5)
    outside = Building(*hex_center(FAR_HEX), 5)
    urban = box(CENTRE_X - HALF_M, -HALF_M, CENTRE_X + HALF_M, HALF_M)

    flagged = cells_for([inside, outside], urban_centre=urban)

    assert [cell.in_urban_centre for cell in flagged] == [True, False]
    assert not one_cell([inside]).in_urban_centre


def test_cell_lonlat_round_trips():
    """Longitude and latitude are the weighted point in WGS 84."""
    point = transformers(metric_crs=METRIC_CRS)[0].transform(
        SOFIA_LON,
        SOFIA_LAT,
    )

    cell = one_cell([Building(*point, 3)])

    assert (cell.lon, cell.lat) == pytest.approx((SOFIA_LON, SOFIA_LAT))


def test_buildings_skip_zero_and_empty_population(tmp_path):
    """Null and zero counts are skipped and counted."""
    path = write_features(
        tmp_path / 'p.geojson',
        [
            feature(TWO_PEOPLE),
            feature(None),
            feature(NO_PEOPLE),
            feature(THREE_PEOPLE),
        ],
    )

    read = read_file(path)

    assert [building.pop for building in read.buildings] == [2, 3]
    assert read.skipped_empty == 2
    expected = transformers(metric_crs=METRIC_CRS)[0].transform(
        SOFIA_LON,
        SOFIA_LAT,
    )
    assert read.buildings[0][:2] == pytest.approx(expected)


@pytest.mark.parametrize('bad', BAD_COUNTS)
def test_buildings_refuse_bad_population(tmp_path, bad):
    """A non-numeric, negative or fractional count names its record."""
    path = write_features(tmp_path / 'p.geojson', [feature(1.0), feature(bad)])

    with pytest.raises(ValueError, match='record 1'):
        read_file(path)


def test_buildings_refuse_multi_point_geometry(tmp_path):
    """A record with two points is refused with its position."""
    two = {'type': 'MultiPoint', 'coordinates': [[1.0, 2.0], [3.0, 4.0]]}
    path = write_features(tmp_path / 'p.geojson', [feature(1.0, two)])

    with pytest.raises(ValueError, match='record 0'):
        read_file(path)


def edge_building(distance: float, pop: int = NEAR_POP) -> Building:
    """Return a building due east of the (0, 0) hexagon edge."""
    return Building(CENTRE_X + HALF_FLAT_M + distance, CENTRE_Y, pop)


def reach(buildings, *, domain=WORLD) -> list[int]:
    """Return proximity of the (0, 0) cell to the buildings."""
    cells = cells_for([Building(CENTRE_X, CENTRE_Y, 1)])
    return proximity(
        cells,
        buildings,
        radius_m=RADIUS_M,
        domain=domain,
    ).tolist()


def test_proximity_radius_edge():
    """The radius runs from the polygon edge, not from the centre."""
    assert reach([edge_building(RADIUS_M - 1)]) == [NEAR_POP]
    assert reach([edge_building(RADIUS_M + 1)]) == [0]


def test_proximity_clipped_by_domain():
    """A building inside the radius but outside the domain is ignored."""
    kept = edge_building(1000, 4)
    dropped = edge_building(MID_M, 6)
    domain = box(-LIMIT_M, -LIMIT_M, kept.x + HALF_M, LIMIT_M)

    assert reach([kept, dropped], domain=domain) == [4]


def test_proximity_includes_own_cell():
    """Buildings inside the cell's own polygon count."""
    own = [
        Building(CENTRE_X + OFFSET_M, CENTRE_Y, 8),
        Building(CENTRE_X, CENTRE_Y, 2),
    ]
    cells = cells_for(own)

    totals = proximity(cells, own, radius_m=RADIUS_M, domain=WORLD)

    assert totals.dtype == np.int64
    assert totals[0] >= cells[0].pop


def pop_within(outline: Polygon, spots: np.ndarray) -> int:
    """Population of the spots within the radius of a hexagon outline."""
    distances = [outline.distance(Point(spot)) for spot in spots]
    return SCATTER_POP * sum(gap <= RADIUS_M for gap in distances)


def scattered() -> list[Building]:
    """Return buildings spread over a square 18 km wide."""
    rng = np.random.default_rng(2)
    spots = rng.uniform(-SCATTER_M, SCATTER_M, (SCATTER_COUNT, 2))
    return [Building(*spot, SCATTER_POP) for spot in spots]


def test_proximity_matches_brute_force():
    """The bulk query agrees with a direct distance to every polygon."""
    buildings = scattered()
    cells = cells_for(buildings)
    spots = np.array([(building.x, building.y) for building in buildings])
    outlines = [Polygon(hex_polygon(cell.hex)) for cell in cells]

    totals = proximity(cells, buildings, radius_m=RADIUS_M, domain=WORLD)

    assert totals.tolist() == [pop_within(shape, spots) for shape in outlines]
