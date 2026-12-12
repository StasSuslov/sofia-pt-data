"""Batches of origin rows: finished ones skipped, then joined to matrices."""

import datetime as dt
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from accessmetrics.batchfiles import batch_paths, pending_batches, write_batch
from accessmetrics.constants import (
    MATRIX_KINDS,
    UNREACHABLE,
    UNSNAPPED_POPULATION_LIMIT,
)
from accessmetrics.models import Cell

if TYPE_CHECKING:  # routing pulls in geopandas, which a plain import must not
    from accessmetrics.routing import Router


class AccessibilityStop(Exception):  # noqa: N818  # a stop is a decision
    """The run must not go on; the message says why."""


def check_unsnapped(cells: list[Cell], unsnapped: set[int]) -> None:
    """Stop when too large a share of the population has no street nearby."""
    lost = sum(cells[index].pop for index in unsnapped)
    share = lost / sum(cell.pop for cell in cells)
    if share > UNSNAPPED_POPULATION_LIMIT:
        shown = format(share, '.2%')
        limit = format(UNSNAPPED_POPULATION_LIMIT, '.0%')
        raise AccessibilityStop(
            f'{shown} of the population is on unsnapped cells, above {limit}',
        )


def _origins(index: int, batch_size: int, n_cells: int) -> list[int]:
    first = index * batch_size
    return list(range(first, min(first + batch_size, n_cells)))


def run_batches(  # noqa: WPS211  # keyword-only call, one value each
    router: 'Router',
    *,
    n_cells: int,
    day: dt.date,
    work_dir: Path,
    batch_size: int,
    on_batch: Callable[[int, int], None] | None = None,
) -> int:
    """Route every batch of origins that is not finished; return the count."""
    (work_dir / 'batches').mkdir(parents=True, exist_ok=True)
    count = -(-n_cells // batch_size)
    pending = pending_batches(work_dir, count)
    for done, index in enumerate(pending, start=1):
        paths = batch_paths(work_dir, index)
        write_batch(router, _origins(index, batch_size, n_cells), day, paths)
        if on_batch:
            on_batch(done, len(pending))
    return count


def assemble(
    work_dir: Path,
    n_batches: int,
    unsnapped: set[int],
) -> dict[str, np.ndarray]:
    """Join the batches into four (n, n) matrices of stored minutes."""
    lost = sorted(unsnapped)
    matrices = {}
    for kind in MATRIX_KINDS:
        matrix = np.concatenate([
            np.load(batch_paths(work_dir, index)[kind])
            for index in range(n_batches)
        ])
        np.fill_diagonal(matrix, 0)
        matrix[lost] = UNREACHABLE
        matrix.T[lost] = UNREACHABLE
        matrices[kind] = matrix
    return matrices
