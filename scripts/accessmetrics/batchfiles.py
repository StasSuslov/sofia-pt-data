"""Files of one batch of origin rows, written atomically."""

import datetime as dt
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from accessmetrics.constants import MATRIX_KINDS, SUPPLEMENT_PERCENTILES
from accessmetrics.metrics import core_minutes, percentile_minutes

INDEX_DIGITS = 5

if TYPE_CHECKING:  # routing pulls in geopandas, which a plain import must not
    from accessmetrics.routing import Router


def batch_paths(work_dir: Path, index: int) -> dict[str, Path]:
    """Return the four files of batch `index`."""
    number = str(index).zfill(INDEX_DIGITS)
    tail = f'_{number}.npy'
    return {
        kind: work_dir / 'batches' / f'{kind}{tail}' for kind in MATRIX_KINDS
    }


def _save_atomic(path: Path, rows: np.ndarray) -> None:
    part = path.with_name(f'{path.name}.part')
    with part.open('wb') as target:
        np.save(target, rows)
    part.replace(path)


def write_batch(
    router: 'Router',
    origins: list[int],
    start: dt.datetime,
    paths: dict[str, Path],
) -> None:
    """Route the origins and write the four files of their batch."""
    supplement = router.supplement_rows(origins, start)
    for percent in SUPPLEMENT_PERCENTILES:
        _save_atomic(
            paths[f'p{percent}'],
            percentile_minutes(supplement[percent]),
        )
    _save_atomic(paths['core'], core_minutes(router.core_rows(origins, start)))


def pending_batches(work_dir: Path, count: int) -> list[int]:
    """Return the batches that lack one of their four files."""
    return [
        index
        for index in range(count)
        if not all(
            path.exists() for path in batch_paths(work_dir, index).values()
        )
    ]
