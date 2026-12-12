"""Tests for the accessibility metric: inputs archive and command line."""

import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')

import requests  # noqa: E402  # after the importorskip guards
from accessmetrics import cli  # noqa: E402  # after the importorskip guards
from accessmetrics.inputs import (  # noqa: E402  # after the importorskip guards
    InputArchiveError,
    archive_input,
    download,
    latest_input,
)

DAY = dt.date.fromisoformat('2026-12-12')
OLDER = dt.date.fromisoformat('2026-11-01')
NEWER = dt.date.fromisoformat('2026-12-20')
BODY = b'population bytes'
LICENCE = 'CC BY 4.0'
URL = 'https://example.org/data'
SHA256_HEX_LEN = 64
HTTP_NOT_FOUND = 404


def fake_fetch(url: str, dest: Path) -> str:
    """Write BODY and report a redirected final URL."""
    dest.write_bytes(BODY)
    return f'{url}/final'


def refuse_fetch(url: str, dest: Path) -> str:
    """Fail the test if called."""
    raise AssertionError('fetched twice')


def half_written_fetch(url: str, dest: Path) -> str:
    """Leave bytes behind, then fail the way a 404 does."""
    dest.write_bytes(b'<html>')
    raise requests.HTTPError(str(HTTP_NOT_FOUND))


def archive(kind_dir: Path, *, day: dt.date = DAY, fetch=fake_fetch):
    """Archive one input with the shared test values."""
    return archive_input(
        url=URL,
        licence=LICENCE,
        kind_dir=kind_dir,
        file_name='bulgaria.osm.pbf',
        day=day,
        fetch=fetch,
    )


def test_archive_writes_dated_file_and_sidecar(tmp_path):
    """The date goes before the first dot; the sidecar keeps provenance."""
    record = archive(tmp_path)

    assert record.path == tmp_path / 'bulgaria_2026-12-12.osm.pbf'
    assert record.path.read_bytes() == BODY
    sidecar = json.loads(Path(f'{record.path}.json').read_text('utf-8'))
    assert sidecar == {
        'sha256': record.sha256,
        'url': f'{URL}/final',
        'licence': LICENCE,
        'fetched': '2026-12-12',
    }
    assert len(record.sha256) == SHA256_HEX_LEN


def test_archive_is_idempotent_within_day(tmp_path):
    """A second call the same day does not fetch again."""
    first = archive(tmp_path)

    assert archive(tmp_path, fetch=refuse_fetch) == first


def test_archive_leaves_nothing_when_fetch_fails(tmp_path):
    """A fetch that wrote bytes and then raised leaves no file, no .part."""
    with pytest.raises(requests.HTTPError):
        archive(tmp_path, fetch=half_written_fetch)

    assert list(tmp_path.iterdir()) == []


class FakeResponse:
    """The slice of requests.Response that download reads."""

    def __init__(self, content_type: str):
        """Serve BODY with `content_type` from a redirected URL."""
        self.headers = {'Content-Type': content_type}
        self.url = f'{URL}/final'

    def __enter__(self):
        """Act as a context manager, like a streamed response."""
        return self

    def __exit__(self, *exc_info):
        """Close nothing."""
        return False

    def raise_for_status(self):
        """Report a 2xx status."""

    def iter_content(self, chunk_size):
        """Yield the whole body as one chunk."""
        yield BODY


def serve(monkeypatch, content_type: str) -> None:
    """Make requests.get answer with `content_type`."""
    monkeypatch.setattr(
        requests,
        'get',
        lambda *args, **kwargs: FakeResponse(content_type),
    )


def test_download_refuses_html(tmp_path, monkeypatch):
    """A portal serving an error page as 200 is not data."""
    serve(monkeypatch, 'text/html; charset=utf-8')

    with pytest.raises(InputArchiveError, match='text/html'):
        download(URL, tmp_path / 'x.part')


def test_download_returns_final_url(tmp_path, monkeypatch):
    """The returned URL is the one after redirects."""
    serve(monkeypatch, 'application/zip')

    assert download(URL, tmp_path / 'x.part') == f'{URL}/final'
    assert (tmp_path / 'x.part').read_bytes() == BODY


def test_latest_input_picks_newest_date(tmp_path):
    """The newest `fetched` date wins."""
    archive(tmp_path, day=OLDER)
    newest = archive(tmp_path, day=NEWER)
    archive(tmp_path, day=DAY)

    assert latest_input(tmp_path) == newest


def test_latest_input_refuses_sha_mismatch(tmp_path):
    """A file changed after archiving is an error, not a record."""
    record = archive(tmp_path)
    record.path.write_bytes(b'tampered')

    with pytest.raises(InputArchiveError, match='sha256'):
        latest_input(tmp_path)


def test_latest_input_refuses_empty_directory(tmp_path):
    """No archived input is an error naming the directory."""
    with pytest.raises(InputArchiveError, match=str(tmp_path)):
        latest_input(tmp_path)


def test_fetch_inputs_archives_each_source(tmp_path, monkeypatch):
    """Every non-null source lands in its own directory under inputs/."""
    monkeypatch.setattr(cli, 'download', fake_fetch)
    data_dir = tmp_path / 'sofia'

    cli.main(['fetch-inputs', str(data_dir)])

    inputs = data_dir / 'accessibility' / 'inputs'
    assert sorted(path.name for path in inputs.iterdir()) == [
        'municipality',
        'population',
        'street_network',
        'urban_centre',
    ]
    assert latest_input(inputs / 'population').licence == LICENCE


def test_fetch_inputs_skips_null_urban_centre(tmp_path, monkeypatch):
    """urban_centre: null means that source is not fetched."""
    monkeypatch.setattr(cli, 'download', fake_fetch)
    profile = cli.load_city_for_path(tmp_path / 'sofia')
    profile['accessibility']['urban_centre'] = None
    monkeypatch.setattr(cli, 'load_city_for_path', lambda path: profile)

    cli.main(['fetch-inputs', str(tmp_path / 'sofia')])

    inputs = tmp_path / 'sofia' / 'accessibility' / 'inputs'
    assert not (inputs / 'urban_centre').exists()
