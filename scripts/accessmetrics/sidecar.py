"""Sidecar files of the inputs archive: hash, provenance, naming."""

import datetime as dt
import hashlib
import json
from pathlib import Path

from accessmetrics.constants import DOWNLOAD_CHUNK_BYTES
from accessmetrics.models import InputRecord


class InputArchiveError(RuntimeError):
    """A download or an archived file cannot be trusted."""


def file_sha256(path: Path) -> str:
    """Hash a file in chunks: one input is 180 MB."""
    digest = hashlib.sha256()
    with path.open('rb') as source_file:
        while chunk := source_file.read(DOWNLOAD_CHUNK_BYTES):
            digest.update(chunk)
    return digest.hexdigest()


def read_record(sidecar: Path) -> InputRecord:
    """Read a sidecar and check its file still has the recorded hash."""
    meta = json.loads(sidecar.read_text(encoding='utf-8'))
    path = sidecar.with_suffix('')
    if file_sha256(path) != meta['sha256']:
        raise InputArchiveError(f'{path} does not match its sha256')
    return InputRecord(path=path, **meta)


def dated_path(kind_dir: Path, file_name: str, day: dt.date) -> Path:
    """Put `day` before the first dot of `file_name`."""
    stem, dot, ext = file_name.partition('.')
    return kind_dir / f'{stem}_{day.isoformat()}{dot}{ext}'


def write_sidecar(sidecar: Path, target: Path, **fields: str) -> InputRecord:
    """Hash `target`, write its sidecar and return the record."""
    meta = {'sha256': file_sha256(target), **fields}
    sidecar.write_text(json.dumps(meta, indent=2), encoding='utf-8')
    return InputRecord(path=target, **meta)
