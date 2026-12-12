"""Metrics of one domain (municipality or urban centre) from the matrices."""

import numpy as np

from accessmetrics.constants import MATRIX_KINDS, THRESHOLDS_MIN
from accessmetrics.metrics import accessible_population, city_summary
from accessmetrics.runmodels import DomainTable


def _column(numbers: np.ndarray, keep: np.ndarray) -> list:
    return [
        number.item() if kept else None
        for number, kept in zip(numbers, keep, strict=True)
    ]


def _key(kind: str, threshold: int) -> str:
    return f'a{threshold}' if kind == 'core' else f'a{threshold}_{kind}'


def _accessibility(matrices, pop, members) -> dict[str, np.ndarray]:
    """Return a{T} on the core matrix and a{T}_p{P} on the supplement ones."""
    return {
        _key(kind, threshold): accessible_population(
            matrices[kind],
            pop,
            threshold_min=threshold,
            destinations=members,
        )
        for kind in MATRIX_KINDS
        for threshold in THRESHOLDS_MIN
    }


def _summary(acc, prox, pop, origins) -> dict:
    summary = {}
    for kind in MATRIX_KINDS:
        summary[kind] = {}
        for threshold in THRESHOLDS_MIN:
            found = city_summary(
                acc[_key(kind, threshold)],
                prox[threshold],
                pop,
                origins=origins,
            )
            reading = {'accessibility': found['accessibility']}
            summary[kind][str(threshold)] = found if kind == 'core' else reading
    return summary


def _proximity_columns(acc, prox, index, usable) -> dict[str, list]:
    found = {}
    for threshold in THRESHOLDS_MIN:
        near = prox[threshold][index]
        ratio = np.divide(
            100 * acc[_key('core', threshold)][index],
            near,
            out=np.full(len(near), np.nan),
            where=near > 0,
        )
        found[f'p{threshold}'] = near.tolist()
        found[f'perf{threshold}'] = _column(ratio, usable & (near > 0))
    return found


def _columns(acc, prox, index, usable) -> dict[str, list]:
    columns = {'snapped': usable.astype(int).tolist()}
    columns.update(
        {name: _column(found[index], usable) for name, found in acc.items()},
    )
    columns.update(_proximity_columns(acc, prox, index, usable))
    return columns


def domain_table(
    matrices: dict[str, np.ndarray],
    *,
    pop: np.ndarray,
    snapped: np.ndarray,
    members: np.ndarray,
    prox: dict[int, np.ndarray],
) -> tuple[DomainTable, dict]:
    """Return the table of the domain's cells and the weighted summary.

    `members` marks the domain's cells, which are also its destinations;
    `prox` holds, per threshold, the proximity of every cell.
    """
    acc = _accessibility(matrices, pop, members)
    index = np.flatnonzero(members)
    table = DomainTable(index, _columns(acc, prox, index, snapped[index]))
    return table, _summary(acc, prox, pop, snapped & members)
