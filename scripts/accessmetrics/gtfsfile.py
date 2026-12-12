"""Which GTFS file a run uses, and the copy R5 reads."""

import zipfile
from collections.abc import Iterable, Iterator
from pathlib import Path

from speeds.snapshots import SNAPSHOT_NAME_RE, find_static_snapshots

from accessmetrics import constants
from accessmetrics.stop import AccessibilityStop
from accessmetrics.stopsfilter import drop_stops

STOPS_MEMBER = 'stops.txt'


def resolve_gtfs(data_dir: Path, explicit: Path | None) -> Path:
    """Return --gtfs, or the newest snapshot under <data_dir>/static."""
    if explicit is not None:
        return explicit
    static = data_dir / 'static'
    found = find_static_snapshots(static) if static.is_dir() else []
    if not found:
        raise AccessibilityStop(f'no gtfs_<date>.zip snapshot in {static}')
    return found[-1][1]


def snapshot_date(gtfs: Path) -> str:
    """Return the date in the snapshot file name."""
    match = SNAPSHOT_NAME_RE.match(gtfs.name)
    if match is None:
        raise AccessibilityStop(f'{gtfs.name} is not named gtfs_<date>.zip')
    return match.group(1)


def _body(
    source: zipfile.ZipFile,
    member: zipfile.ZipInfo,
) -> tuple[bytes, int]:
    body = source.read(member)
    if member.filename == STOPS_MEMBER:
        return drop_stops(body, constants.GTFS_DROP_LOCATION_TYPES)
    return body, 0


def _rewritten(
    gtfs: Path,
    names: tuple[str, ...],
) -> Iterator[tuple[zipfile.ZipInfo, bytes, int]]:
    """Yield each kept member with its new body and the stops it lost."""
    with zipfile.ZipFile(gtfs) as source:
        for member in source.infolist():
            if member.filename not in names:
                yield (member, *_body(source, member))


def _present(gtfs: Path, names: tuple[str, ...]) -> list[str]:
    with zipfile.ZipFile(gtfs) as source:
        return [name for name in source.namelist() if name in names]


def _write(part: Path, entries: Iterable[tuple]) -> int:
    """Write the entries under their own headers; return the stops lost."""
    stops = 0
    with zipfile.ZipFile(part, 'w') as copy:
        for member, body, lost in entries:
            copy.writestr(member, body)
            stops += lost
    return stops


def r5_copy(gtfs: Path, work_dir: Path) -> tuple[Path, list[str], int]:
    """Return the feed R5 reads, the members and the stops left out of it."""
    names = constants.GTFS_DROP_FILES
    if not names and not constants.GTFS_DROP_LOCATION_TYPES:
        return gtfs, [], 0
    work_dir.mkdir(parents=True, exist_ok=True)
    target = work_dir / f'r5_{gtfs.name}'
    part = target.with_name(f'{target.name}.part')
    stops = _write(part, _rewritten(gtfs, names))
    part.replace(target)
    return target, _present(gtfs, names), stops
