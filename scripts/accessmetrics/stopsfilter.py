"""Drop stops.txt rows by location type without touching the other bytes."""

import csv
import io
from collections.abc import Iterator

ENCODING = 'utf-8'
ERRORS = 'surrogateescape'  # bytes that are not UTF-8 survive the round trip
QUOTE = '"'
BOM = '﻿'


def _records(text: str) -> Iterator[str]:
    """Yield raw CSV records, line ends kept; quoted breaks stay inside."""
    pending = ''
    for line in text.splitlines(keepends=True):
        pending += line
        # an escaped quote is doubled, so a closed record has an even count
        if pending.count(QUOTE) % 2 == 0:
            yield pending
            pending = ''
    if pending:
        yield pending


def _fields(record: str) -> list[str]:
    return next(csv.reader(io.StringIO(record, newline='')), [])


def _is_dropped(record: str, column: int, types: tuple[str, ...]) -> bool:
    fields = _fields(record)
    return len(fields) > column and fields[column].strip() in types


def _column(records: list[str]) -> int:
    """Return the index of the location_type column, or -1 without one."""
    if not records:
        return -1
    header = records[0].lstrip(BOM)
    names = [name.strip() for name in _fields(header)]
    if 'location_type' not in names:
        return -1
    return names.index('location_type')


def drop_stops(raw: bytes, types: tuple[str, ...]) -> tuple[bytes, int]:
    """Return stops.txt without the rows of these location types, and a count.

    Kept records are copied as they were read. A file with no location_type
    column comes back unchanged. A stray quote inside an unquoted field would
    merge two records, which valid CSV does not contain.
    """
    records = list(_records(raw.decode(ENCODING, ERRORS)))
    column = _column(records)
    if column < 0:
        return raw, 0
    kept = [
        record
        for record in records[1:]
        if not _is_dropped(record, column, types)
    ]
    lost = len(records) - 1 - len(kept)
    text = ''.join([records[0], *kept])
    return text.encode(ENCODING, ERRORS), lost
