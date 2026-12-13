"""Reading the boundaries and census points into cells."""

from pathlib import Path

from shapely.geometry.base import BaseGeometry

from accessmetrics.boundaries import read_municipality, read_urban_centre
from accessmetrics.models import Building, Cell, InputRecord
from accessmetrics.population import build_cells, read_buildings, transformers
from accessmetrics.runmodels import City
from accessmetrics.stop import AccessibilityStop
from config import load_city_for_path


def _boundaries(
    metric_crs: str,
    records: dict[str, InputRecord],
) -> tuple[BaseGeometry, BaseGeometry | None]:
    to_metric, _ = transformers(metric_crs=metric_crs)
    municipality = read_municipality(
        records['municipality'].path,
        to_metric=to_metric,
    )
    centre = records.get('urban_centre')
    if centre is None:
        return municipality, None
    return municipality, read_urban_centre(
        centre.path,
        metric_crs=metric_crs,
        municipality=municipality,
    )


def _cells(
    buildings: list[Building],
    metric_crs: str,
    municipality: BaseGeometry,
    urban_centre: BaseGeometry | None,
) -> list[Cell]:
    _, to_wgs84 = transformers(metric_crs=metric_crs)
    cells = build_cells(
        buildings,
        municipality=municipality,
        urban_centre=urban_centre,
        to_wgs84=to_wgs84,
    )
    if urban_centre is not None and not any(
        cell.in_urban_centre for cell in cells
    ):
        raise AccessibilityStop('the urban centre polygon contains no cells')
    return cells


def read_city(data_dir: Path, records: dict[str, InputRecord]) -> City:
    """Read the boundaries and census points and build the cells."""
    profile = load_city_for_path(data_dir)['accessibility']
    crs = profile['metric_crs']
    municipality, urban_centre = _boundaries(crs, records)
    census = read_buildings(
        records['population'].path,
        count_field=profile['population']['count_field'],
        to_metric=transformers(metric_crs=crs)[0],
    )
    return City(
        _cells(census.buildings, crs, municipality, urban_centre),
        census.buildings,
        municipality,
        urban_centre,
        census.skipped_empty,
        crs,
    )
