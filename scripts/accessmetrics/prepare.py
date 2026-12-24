"""What a run reads before routing: inputs, feed, service day, directories."""

import datetime as dt
from pathlib import Path

from accessmetrics.cityread import read_city
from accessmetrics.constants import CORE_FIRST, SOURCE_KINDS
from accessmetrics.gtfsfile import r5_copy, resolve_gtfs, snapshot_date
from accessmetrics.inputs import latest_input
from accessmetrics.models import InputRecord, ServiceDay
from accessmetrics.profile import require_accessibility
from accessmetrics.runmodels import Located, Run
from accessmetrics.service_day import pick_service_day
from config import load_city_for_path

REQUIRED_KINDS = ('population', 'municipality', 'street_network')


def _records(data_dir: Path) -> dict[str, InputRecord]:
    sources = require_accessibility(load_city_for_path(data_dir))
    inputs = data_dir / 'accessibility' / 'inputs'
    # a null source is a city without one, a missing archive is an error
    return {
        kind: latest_input(inputs / kind)
        for kind in SOURCE_KINDS
        if kind in REQUIRED_KINDS or sources.get(kind) is not None
    }


def _gtfs_source(data_dir: Path, gtfs: Path) -> dict:
    """Return where the static feed came from, by the city profile."""
    city = load_city_for_path(data_dir)
    return {
        'url': city['feeds']['static'],
        'licence': city['attribution']['feed_licences']['static'],
        'date': snapshot_date(gtfs),
    }


def _run_name(gtfs: Path, day: ServiceDay, first: dt.time) -> str:
    parts = [snapshot_date(gtfs), day.day.isoformat()]
    # the default window keeps the name it had before there was a choice
    if first != CORE_FIRST:
        parts.append(first.strftime('%H%M'))
    return '_'.join(parts)


def locate(
    data_dir: Path,
    explicit_gtfs: Path | None,
    first: dt.time = CORE_FIRST,
) -> Located:
    """Find the archived inputs, the feed, its service day and the paths."""
    gtfs = resolve_gtfs(data_dir, explicit_gtfs)
    day = pick_service_day(gtfs)
    out_dir = data_dir / 'accessibility' / _run_name(gtfs, day, first)
    work_dir = out_dir.with_name(f'{out_dir.name}.work')
    return Located(
        _records(data_dir),
        gtfs,
        day,
        out_dir,
        work_dir,
        _gtfs_source(data_dir, gtfs),
        first,
    )


def load_run(data_dir: Path, found: Located) -> Run:
    """Read the cells and prepare the feed R5 reads."""
    feed, dropped, stops = r5_copy(found.gtfs, found.work_dir)
    city = read_city(data_dir, found.records)
    return Run(found, city, feed, dropped, stops)
