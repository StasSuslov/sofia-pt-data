"""Cutting the alerts archive's runs.ndjson to the dataset window."""

import datetime as dt
import json
from pathlib import Path


def _run_stamp(runs_path: Path, number: int, line: bytes) -> int:
    where = f'{runs_path}:{number}'
    try:
        stamp = json.loads(line)['ts']
    except (ValueError, KeyError, TypeError) as exc:
        raise ValueError(f'{where}: bad run line') from exc
    is_plain_int = isinstance(stamp, int) and not isinstance(stamp, bool)
    if not is_plain_int:
        raise ValueError(f'{where}: ts is not an integer')
    return stamp


def runs_in_window(
    runs_path: Path,
    window: tuple[dt.datetime, dt.datetime],
) -> bytes:
    """Return the lines of runs_path whose integer ts is in the window.

    Lines are kept byte-identical and in order. Any line that is not JSON
    with an integer ts raises ValueError naming file and line.
    """
    low, high = (bound.timestamp() for bound in window)
    lines = runs_path.read_bytes().splitlines(keepends=True)
    return b''.join(
        line
        for number, line in enumerate(lines, 1)
        if low <= _run_stamp(runs_path, number, line) < high
    )
