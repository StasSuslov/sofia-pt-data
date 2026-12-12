"""Dated, hashed archive of the files the metric is computed from."""

import datetime as dt
from collections.abc import Callable
from pathlib import Path

import requests

from accessmetrics.constants import (
    DOWNLOAD_CHUNK_BYTES,
    DOWNLOAD_TIMEOUT_SEC,
)
from accessmetrics.models import InputRecord
from accessmetrics.sidecar import (
    InputArchiveError,
    dated_path,
    read_record,
    write_sidecar,
)


def download(url: str, dest: Path) -> str:
    """Stream `url` into `dest` and return the URL after redirects.

    Refuses a non-2xx status and an HTML body: a portal that answers an
    error page with 200 would otherwise be archived as data.
    """
    with requests.get(url, stream=True, timeout=DOWNLOAD_TIMEOUT_SEC) as reply:
        reply.raise_for_status()
        content_type = reply.headers.get('Content-Type', '')
        if content_type.startswith('text/html'):
            raise InputArchiveError(f'{url} answered {content_type}')
        with dest.open('wb') as target_file:
            for chunk in reply.iter_content(DOWNLOAD_CHUNK_BYTES):
                target_file.write(chunk)
        return reply.url


def _fetch_to_part(
    fetch: Callable[[str, Path], str],
    url: str,
    target: Path,
) -> str:
    part = target.with_name(f'{target.name}.part')
    try:
        final_url = fetch(url, part)
    except Exception:
        part.unlink(missing_ok=True)
        raise
    Path(part).replace(target)
    return final_url


def archive_input(  # noqa: WPS211  # keyword-only call, one value each
    *,
    url: str,
    licence: str,
    kind_dir: Path,
    file_name: str,
    day: dt.date,
    fetch: Callable[[str, Path], str],
) -> InputRecord:
    """Fetch `url` into `kind_dir` as <name>_<day>.<ext> unless done today.

    The file appears under its final name only after `fetch` finished, so a
    failed download leaves nothing behind.
    """
    kind_dir.mkdir(parents=True, exist_ok=True)
    target = dated_path(kind_dir, file_name, day)
    sidecar = target.with_name(f'{target.name}.json')
    if sidecar.exists() and target.exists():
        return read_record(sidecar)
    final_url = _fetch_to_part(fetch, url, target)
    return write_sidecar(
        sidecar,
        target,
        url=final_url,
        licence=licence,
        fetched=day.isoformat(),
    )


def latest_input(kind_dir: Path) -> InputRecord:
    """Return the newest archived input in `kind_dir`, hash verified."""
    sidecars = sorted(kind_dir.glob('*.json'))
    if not sidecars:
        raise InputArchiveError(f'no archived input in {kind_dir}')
    records = [read_record(sidecar) for sidecar in sidecars]
    return max(records, key=lambda record: record.fetched)
