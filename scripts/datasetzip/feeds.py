"""Alerts and trip-updates archives: verification before anything is packed."""

import datetime as dt
import gzip
import lzma
import re
import tarfile
from collections import deque
from functools import partial
from pathlib import Path

from datasetzip.files import READ_CHUNK_BYTES
from datasetzip.runs import runs_in_window
from datasetzip.window import files_in_window

ALERTS_DIR = 'alerts'
TRIP_UPDATES_DIR = 'tripupdates'
RUNS_NAME = 'runs.ndjson'

ALERTS_RE = re.compile(r'^alerts_(\d{4}-\d{2}-\d{2}T\d{6})Z\.pb\.gz$')
TRIP_UPDATES_RE = re.compile(r'^tu_(\d{4}-\d{2}-\d{2}T\d{2})Z\.tar\.xz$')
HOUR = dt.timedelta(hours=1)


CORRUPT_ERRORS = (OSError, EOFError, lzma.LZMAError, tarfile.TarError)


def _drain(opener, path: Path) -> None:
    # Reading to EOF is what makes gzip check CRC32/ISIZE and lzma check the
    # xz integrity check and footer.
    with opener(path, 'rb') as src:
        deque(iter(partial(src.read, READ_CHUNK_BYTES), b''), maxlen=0)


def _read_tar(path: Path) -> int:
    # tarfile stops at the tar end marker and never reaches the xz footer, so
    # the raw xz stream is drained first; the walk then checks the tar
    # headers and reads every member to EOF.
    _drain(lzma.open, path)
    with tarfile.open(path, 'r:xz') as tar:
        members = list(tar)
        for member in filter(tarfile.TarInfo.isfile, members):
            tar.extractfile(member).read()
    return len(members)


def _verified(reader, path: Path, kind: str):
    try:
        return reader(path)
    except CORRUPT_ERRORS as exc:
        raise ValueError(f'{path}: corrupt {kind}: {exc}') from exc


def _runs(directory: Path, window: tuple[dt.datetime, dt.datetime]):
    runs_path = directory / RUNS_NAME
    return runs_in_window(runs_path, window) if runs_path.is_file() else None


def find_alerts(
    data_dir: Path,
    window: tuple[dt.datetime, dt.datetime],
) -> dict | None:
    """Verify in-window alerts files and slice runs.ndjson; None if no file."""
    directory = Path(data_dir) / ALERTS_DIR
    hits = files_in_window(directory, ALERTS_RE, '%Y-%m-%dT%H%M%S', window)
    if not hits:
        return None
    paths = [hit.path for hit in hits]
    for path in paths:
        _verified(partial(_drain, gzip.open), path, 'gzip')
    return {'paths': paths, 'runs': _runs(directory, window)}


def _hour_gaps(hours: list[dt.datetime]) -> list[str]:
    present = set(hours)
    steps = int((hours[-1] - hours[0]) / HOUR)
    every_hour = [hours[0] + HOUR * step for step in range(steps)]
    return [
        hour.strftime('%Y-%m-%dT%HZ')
        for hour in every_hour
        if hour not in present
    ]


def find_trip_updates(
    data_dir: Path,
    window: tuple[dt.datetime, dt.datetime],
) -> dict | None:
    """Verify in-window hourly archives, count members; None if no file."""
    directory = Path(data_dir) / TRIP_UPDATES_DIR
    hits = files_in_window(
        directory,
        TRIP_UPDATES_RE,
        '%Y-%m-%dT%H',
        window,
    )
    if not hits:
        return None
    paths = [hit.path for hit in hits]
    return {
        'paths': paths,
        'member_count': sum(
            _verified(_read_tar, path, 'tar.xz') for path in paths
        ),
        'missing_hours': _hour_gaps([hit.instant for hit in hits]),
        # Failures only, so it can be absent or have no line in the window.
        'runs': _runs(directory, window),
    }
