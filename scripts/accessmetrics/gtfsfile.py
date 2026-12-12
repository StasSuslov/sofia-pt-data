"""Which GTFS file a run uses, and the copy R5 reads."""

import zipfile
from pathlib import Path

from speeds.snapshots import SNAPSHOT_NAME_RE, find_static_snapshots

from accessmetrics import constants
from accessmetrics.runner import AccessibilityStop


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


def _copy_without(
    gtfs: Path,
    target: Path,
    names: tuple[str, ...],
) -> list[str]:
    dropped = []
    with zipfile.ZipFile(gtfs) as source, zipfile.ZipFile(target, 'w') as copy:
        for member in source.infolist():
            if member.filename in names:
                dropped.append(member.filename)
            else:
                copy.writestr(member, source.read(member))
    return dropped


def r5_copy(gtfs: Path, work_dir: Path) -> tuple[Path, list[str]]:
    """Return the feed R5 reads and the members left out of it."""
    names = constants.GTFS_DROP_FILES
    if not names:
        return gtfs, []
    work_dir.mkdir(parents=True, exist_ok=True)
    target = work_dir / f'r5_{gtfs.name}'
    return target, _copy_without(gtfs, target, names)
