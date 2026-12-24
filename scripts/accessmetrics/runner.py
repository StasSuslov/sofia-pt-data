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
)
from accessmetrics.stop import AccessibilityStop

if TYPE_CHECKING:  # routing pulls in geopandas, which a plain import must not
    from accessmetrics.routing import Router


def _origins(index: int, batch_size: int, n_cells: int) -> list[int]:
    first = index * batch_size
    return list(range(first, min(first + batch_size, n_cells)))


def run_batches(  # noqa: WPS211  # keyword-only call, one value each
    router: 'Router',
    *,
    n_cells: int,
    start: dt.datetime,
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
        write_batch(router, _origins(index, batch_size, n_cells), start, paths)
        if on_batch:
            on_batch(done, len(pending))
    return count


def _load_batch(path: Path, rows: int, n_cells: int) -> np.ndarray:
    try:
        loaded = np.load(path)
    except (OSError, ValueError, EOFError) as unreadable:
        raise AccessibilityStop(f'{path} cannot be read') from unreadable
    if loaded.dtype != np.uint8 or loaded.shape != (rows, n_cells):
        expected = (rows, n_cells)
        raise AccessibilityStop(
            f'{path} holds {loaded.dtype} {loaded.shape}, '
            f'expected uint8 {expected}',
        )
    return loaded


def assemble(
    work_dir: Path,
    n_batches: int,
    unsnapped: set[int],
    *,
    n_cells: int,
    batch_size: int,
) -> dict[str, np.ndarray]:
    """Join the batches into four (n, n) matrices of stored minutes."""
    lost = sorted(unsnapped)
    matrices = {}
    for kind in MATRIX_KINDS:
        matrix = np.concatenate([
            _load_batch(
                batch_paths(work_dir, index)[kind],
                len(_origins(index, batch_size, n_cells)),
                n_cells,
            )
            for index in range(n_batches)
        ])
        np.fill_diagonal(matrix, 0)
        matrix[lost] = UNREACHABLE
        matrix.T[lost] = UNREACHABLE
        matrices[kind] = matrix
    return matrices
