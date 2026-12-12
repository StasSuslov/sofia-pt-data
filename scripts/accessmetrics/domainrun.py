"""The metrics of every domain of a city, from the assembled matrices."""

import numpy as np
from shapely.geometry.base import BaseGeometry

from accessmetrics.constants import THRESHOLDS_MIN
from accessmetrics.domains import domain_table
from accessmetrics.metrics import proximity_radius_m
from accessmetrics.population import proximity
from accessmetrics.runmodels import City, DomainTable


def _proximities(
    city: City,
    members: np.ndarray,
    domain: BaseGeometry,
) -> dict[int, np.ndarray]:
    """Return per threshold the proximity of every cell, 0 outside members."""
    inside = [
        cell for cell, kept in zip(city.cells, members, strict=True) if kept
    ]
    found = {}
    for threshold in THRESHOLDS_MIN:
        found[threshold] = np.zeros(len(city.cells), dtype=np.int64)
        found[threshold][members] = proximity(
            inside,
            city.buildings,
            radius_m=proximity_radius_m(threshold),
            domain=domain,
        )
    return found


def _domains(city: City) -> dict[str, tuple[np.ndarray, BaseGeometry]]:
    everyone = np.ones(len(city.cells), dtype=bool)
    domains = {'municipality': (everyone, city.municipality)}
    centre = np.array([cell.in_urban_centre for cell in city.cells])
    if city.urban_centre is not None and centre.any():
        domains['urban_centre'] = (centre, city.urban_centre)
    return domains


def _per_domain(
    city: City,
    matrices: dict[str, np.ndarray],
    unsnapped: set[int],
) -> dict[str, tuple[DomainTable, dict]]:
    snapped = np.ones(len(city.cells), dtype=bool)
    snapped[sorted(unsnapped)] = False
    pop = np.array([cell.pop for cell in city.cells])
    return {
        name: domain_table(
            matrices,
            pop=pop,
            snapped=snapped,
            members=members,
            prox=_proximities(city, members, shape),
        )
        for name, (members, shape) in _domains(city).items()
    }


def city_tables(
    city: City,
    matrices: dict[str, np.ndarray],
    unsnapped: set[int],
) -> tuple[dict[str, DomainTable], dict]:
    """Return the table and the summary of each domain the city has."""
    found = _per_domain(city, matrices, unsnapped)
    return (
        {name: table for name, (table, _) in found.items()},
        {name: summary for name, (_, summary) in found.items()},
    )
