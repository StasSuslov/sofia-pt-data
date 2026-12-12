"""The output directory: cell tables, matrices, summary and manifest."""

import csv
import gzip
import io
import json
import shutil
from collections.abc import Iterator
from pathlib import Path
from types import MappingProxyType

import numpy as np

from accessmetrics.constants import SUPPLEMENT_PERCENTILES, THRESHOLDS_MIN
from accessmetrics.models import Cell
from accessmetrics.runmodels import DomainTable

CELL_FIELDS = ('key', 'lon', 'lat', 'x', 'y', 'pop', 'in_urban_centre')
METRIC_FIELDS = (
    'snapped',
    *(f'a{minutes}' for minutes in THRESHOLDS_MIN),
    *(f'p{minutes}' for minutes in THRESHOLDS_MIN),
    *(f'perf{minutes}' for minutes in THRESHOLDS_MIN),
    *(
        f'a{minutes}_p{percent}'
        for minutes in THRESHOLDS_MIN
        for percent in SUPPLEMENT_PERCENTILES
    ),
)
CELL_HEADER = CELL_FIELDS + METRIC_FIELDS
TABLE_FILES = MappingProxyType({
    'municipality': 'cells.csv.gz',
    'urban_centre': 'cells_urban_centre.csv.gz',
})
FLOAT_DIGITS = 6


def _text(field) -> str:
    if field is None:
        return ''
    if isinstance(field, float):
        return repr(round(field, FLOAT_DIGITS))
    return str(field)


def _rows(cells: list[Cell], table: DomainTable) -> Iterator[list[str]]:
    for row, index in enumerate(table.index):
        cell = cells[index]
        known = (
            cell.key,
            cell.lon,
            cell.lat,
            cell.x,
            cell.y,
            cell.pop,
            int(cell.in_urban_centre),
        )
        metrics = (table.columns[name][row] for name in METRIC_FIELDS)
        yield [_text(field) for field in (*known, *metrics)]


def _write_table(path: Path, rows: Iterator[list[str]]) -> None:
    # mtime 0 keeps the bytes the same for the same table
    with gzip.GzipFile(path, 'wb', mtime=0) as raw:
        text = io.TextIOWrapper(raw, encoding='utf-8', newline='')
        writer = csv.writer(text, lineterminator='\n')
        writer.writerow(CELL_HEADER)
        writer.writerows(rows)
        text.flush()
        text.detach()


def _write_json(path: Path, document: dict) -> None:
    path.write_text(json.dumps(document, indent=2), encoding='utf-8')


def write_outputs(  # noqa: WPS211  # keyword-only call, one value each
    out_dir: Path,
    *,
    cells: list[Cell],
    metrics_rows: dict[str, DomainTable],
    matrices: dict[str, np.ndarray],
    summary: dict,
    manifest: dict,
) -> None:
    """Write every output file into `out_dir`, which is created."""
    out_dir.mkdir(parents=True)
    for domain, table in metrics_rows.items():
        _write_table(out_dir / TABLE_FILES[domain], _rows(cells, table))
    for kind, matrix in matrices.items():
        np.save(out_dir / f'{kind}_minutes.npy', matrix)
    _write_json(out_dir / 'summary.json', summary)
    _write_json(out_dir / 'manifest.json', manifest)


def publish(out_dir: Path, **outputs) -> None:
    """Write beside the final name and rename, so it appears complete."""
    staging = out_dir.with_name(f'{out_dir.name}.tmp')
    shutil.rmtree(staging, ignore_errors=True)
    write_outputs(staging, **outputs)
    staging.rename(out_dir)
