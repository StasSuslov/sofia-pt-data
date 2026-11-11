"""Verify everything first, then write the zips, docs and checksums."""

import shutil
from pathlib import Path

from datasetzip.days import date_range, verify_day
from datasetzip.feeds import (
    ALERTS_DIR,
    RUNS_NAME,
    TRIP_UPDATES_DIR,
    find_alerts,
    find_trip_updates,
)
from datasetzip.pack import (
    pack_rt_zip,
    pack_static_zip,
    pack_stored_zip,
    write_sha256sums,
)
from datasetzip.scan import find_skipped_files, find_static_snapshots
from datasetzip.window import utc_window

REPO_ROOT = Path(__file__).resolve().parents[2]

# Uploaded alongside the two zips, per CLAUDE.md section 8: a dataset record
# that points at its methodology only by URL loses the link the day the repo
# moves. Copied from the repo root, checksummed with everything else.
DOC_FILES = ('METHODOLOGY.md', 'README.md')
FEED_DIRS = (ALERTS_DIR, TRIP_UPDATES_DIR)


def _existing_docs() -> list[Path]:
    docs = [REPO_ROOT / name for name in DOC_FILES]
    missing_docs = [doc.name for doc in docs if not doc.exists()]
    if missing_docs:
        names = ', '.join(missing_docs)
        raise ValueError(
            f'missing file(s) the record must ship with: {names}',
        )
    return docs


def _zip_names(data_dir: Path, start_date: str, end_date: str) -> dict:
    # e.g. data/sofia -> "sofia" — CLAUDE.md D2, no city literal here
    prefix = Path(data_dir).name
    span = f'{start_date}_{end_date}'
    return {
        'rt': f'{prefix}-rt_{span}.zip',
        'static': f'{prefix}-gtfs-static_{span}.zip',
        ALERTS_DIR: f'{prefix}-alerts_{span}.zip',
        TRIP_UPDATES_DIR: f'{prefix}-tripupdates_{span}.zip',
    }


def _copy_doc(doc: Path, out_dir: Path) -> Path:
    return Path(shutil.copy2(doc, out_dir / doc.name))


def _write_feed_zips(
    out_dir: Path,
    zip_names: dict,
    verified: dict,
) -> dict:
    written = {}
    alerts = verified[ALERTS_DIR]
    if alerts:
        runs = alerts['runs']
        written['alerts_zip_path'] = out_dir / zip_names[ALERTS_DIR]
        pack_stored_zip(
            alerts['paths'],
            written['alerts_zip_path'],
            None if runs is None else {RUNS_NAME: runs},
        )
    trip_updates = verified[TRIP_UPDATES_DIR]
    if trip_updates:
        written['tripupdates_zip_path'] = out_dir / zip_names[TRIP_UPDATES_DIR]
        pack_stored_zip(trip_updates['paths'], written['tripupdates_zip_path'])
    return written


def _write_artifacts(
    out_dir: Path,
    zip_names: dict,
    verified: dict,
    docs: list[Path],
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    rt_zip_path = out_dir / zip_names['rt']
    static_zip_path = out_dir / zip_names['static']

    pack_rt_zip(verified['days'], rt_zip_path)
    pack_static_zip(verified['snapshots'], static_zip_path)
    feed_zips = _write_feed_zips(out_dir, zip_names, verified)
    doc_paths = [_copy_doc(doc, out_dir) for doc in docs]
    return {
        'rt_zip_path': rt_zip_path,
        'static_zip_path': static_zip_path,
        **feed_zips,
        'doc_paths': doc_paths,
        'sums_path': write_sha256sums(
            out_dir,
            [rt_zip_path, static_zip_path, *feed_zips.values(), *doc_paths],
        ),
    }


def _find_feeds(data_dir: Path, start_date: str, end_date: str) -> dict:
    # The city profile (timezone) is only needed when a feed directory
    # exists, so archives without them package exactly as before.
    if not any((Path(data_dir) / name).is_dir() for name in FEED_DIRS):
        return {ALERTS_DIR: None, TRIP_UPDATES_DIR: None}
    window = utc_window(data_dir, start_date, end_date)
    return {
        ALERTS_DIR: find_alerts(data_dir, window),
        TRIP_UPDATES_DIR: find_trip_updates(data_dir, window),
    }


def run(
    data_dir: Path,
    static_dir: Path,
    start_date: str,
    end_date: str,
    out_dir: Path,
) -> dict:
    """Verify every input for [start_date, end_date], then pack it.

    Verification is complete (every day, every in-range static snapshot,
    every in-window alerts and trip-updates file)
    before a single byte is written to either zip — see the abort rules in
    package_dataset.py's docstring. Raises ValueError on any verification
    failure; nothing is packed in that case.

    Args:
        data_dir: Directory of the day files, e.g. data/sofia.
        static_dir: Directory of static snapshots, e.g. data/sofia/static.
        start_date: First day, YYYY-MM-DD.
        end_date: Last day, YYYY-MM-DD.
        out_dir: Directory to write the artifacts into (created if missing).

    Returns:
        The report data main() prints.

    Raises:
        ValueError: Any verification failure.
    """
    verified_days = [
        verify_day(data_dir, day) for day in date_range(start_date, end_date)
    ]
    snapshots = find_static_snapshots(static_dir, start_date, end_date)
    skipped = find_skipped_files(data_dir, verified_days, start_date, end_date)
    docs = _existing_docs()
    feeds = _find_feeds(data_dir, start_date, end_date)

    return {
        'verified_days': verified_days,
        'snapshots': snapshots,
        'skipped': skipped,
        'alerts': feeds[ALERTS_DIR],
        'tripupdates': feeds[TRIP_UPDATES_DIR],
        **_write_artifacts(
            out_dir,
            _zip_names(data_dir, start_date, end_date),
            {'days': verified_days, 'snapshots': snapshots, **feeds},
            docs,
        ),
    }
