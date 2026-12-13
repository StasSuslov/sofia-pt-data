"""Unsnapped cells per domain: shares, and the stop rule."""

from accessmetrics.constants import UNSNAPPED_POPULATION_LIMIT
from accessmetrics.models import Cell
from accessmetrics.stop import AccessibilityStop

SHARE = 'share'


def domain_cells(cells: list[Cell]) -> dict[str, list[int]]:
    """Return the cell indices of each domain: municipality, urban centre."""
    centre = [index for index, cell in enumerate(cells) if cell.in_urban_centre]
    domains = {'municipality': list(range(len(cells)))}
    if centre:
        domains['urban_centre'] = centre
    return domains


def _share(cells: list[Cell], indices: list[int], unsnapped: set[int]) -> dict:
    lost = sum(cells[index].pop for index in indices if index in unsnapped)
    total = sum(cells[index].pop for index in indices)
    return {
        'count': len([index for index in indices if index in unsnapped]),
        'population': lost,
        SHARE: lost / total if total else None,
    }


def domain_shares(cells: list[Cell], unsnapped: set[int]) -> dict[str, dict]:
    """Return per domain the unsnapped count, population and share."""
    shares = {
        name: _share(cells, indices, unsnapped)
        for name, indices in domain_cells(cells).items()
    }
    for name, found in shares.items():
        if found[SHARE] is None:
            raise AccessibilityStop(f'the {name} has no population')
    return shares


def check_unsnapped(cells: list[Cell], unsnapped: set[int]) -> None:
    """Stop when too large a share of a domain's population has no street."""
    for name, found in domain_shares(cells, unsnapped).items():
        if found[SHARE] > UNSNAPPED_POPULATION_LIMIT:
            shown = format(found[SHARE], '.2%')
            limit = format(UNSNAPPED_POPULATION_LIMIT, '.0%')
            raise AccessibilityStop(
                f'{shown} of the {name} population is on unsnapped cells, '
                f'above {limit}',
            )
