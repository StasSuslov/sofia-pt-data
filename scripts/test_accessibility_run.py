"""Tests for the batch run: batches, resume, assemble, fingerprint, stop."""

import datetime as dt
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')

import numpy as np
from accessmetrics import constants
from accessmetrics.fingerprint import check_fingerprint
from accessmetrics.gtfsfile import r5_copy
from accessmetrics.runner import AccessibilityStop, assemble, run_batches
from synthetic_city import read_json

DAY = dt.date.fromisoformat('2026-12-15')
CELLS = 5
BATCH = 2
BATCHES = 3
RUNS = 9
SENTINEL = 7
SENTINEL_ROWS = np.full((BATCH, CELLS), SENTINEL, dtype=np.uint8)
UINT8 = np.dtype(np.uint8)
TRIP_MINUTES = 10.0
STORED_MINUTES = 11
KINDS = ('core', 'p25', 'p50', 'p75')
SHAPES = 'shapes.txt'
LOST = 1


class CountingRouter:
    """Answers TRIP_MINUTES for every pair and remembers each batch asked."""

    def __init__(self) -> None:
        """Start with no batches asked."""
        self.asked = []

    def core_rows(self, origins, day):
        """Return RUNS runs of TRIP_MINUTES."""
        self.asked.append(list(origins))
        return np.full((RUNS, len(origins), CELLS), TRIP_MINUTES)

    def supplement_rows(self, origins, day):
        """Return TRIP_MINUTES for each percentile."""
        rows = np.full((len(origins), CELLS), TRIP_MINUTES)
        return {25: rows, 50: rows, 75: rows}


def batch_files(work_dir: Path, index: int) -> list[Path]:
    """Return the four files of one batch."""
    names = [f'{kind}_0000{index}.npy' for kind in KINDS]
    return [work_dir / 'batches' / name for name in names]


def route(router, work_dir: Path) -> int:
    """Route the five cells in batches of two."""
    return run_batches(
        router,
        n_cells=CELLS,
        day=DAY,
        work_dir=work_dir,
        batch_size=BATCH,
    )


def snapped_diagonal(matrix: np.ndarray) -> np.ndarray:
    """Return the diagonal without the unsnapped cell."""
    return np.delete(np.diag(matrix), LOST)


def join(work_dir: Path, lost: set[int]) -> dict:
    """Assemble the batches of the five-cell run."""
    return assemble(
        work_dir,
        BATCHES,
        lost,
        n_cells=CELLS,
        batch_size=BATCH,
    )


def test_run_batches_resumes_after_crash(tmp_path):
    """A finished batch is skipped, a .part is rewritten."""
    done = batch_files(tmp_path, 0)
    done[0].parent.mkdir(parents=True)
    for path in done:
        np.save(path, SENTINEL_ROWS)
    stale = done[0].with_name('core_00001.npy.part')
    stale.write_bytes(b'half a file')
    router = CountingRouter()

    count = route(router, tmp_path)

    assert count == BATCHES
    assert router.asked == [[2, 3], [4]]
    assert not stale.exists()
    assert np.load(done[0]).max() == SENTINEL
    assert np.load(batch_files(tmp_path, 1)[0]).max() == STORED_MINUTES


def test_batch_with_three_files_is_redone(tmp_path):
    """Only a batch with all four files counts as finished."""
    router = CountingRouter()
    route(router, tmp_path)
    batch_files(tmp_path, 1)[3].unlink()
    router.asked.clear()

    route(router, tmp_path)

    assert router.asked == [[2, 3]]
    assert all(path.exists() for path in batch_files(tmp_path, 1))


@pytest.fixture
def matrices(tmp_path):
    """Assemble the batches of a run in which cell 1 has no street."""
    route(CountingRouter(), tmp_path)
    return join(tmp_path, {LOST})


def test_assemble_keys_and_shape(matrices):
    """Four uint8 matrices, one row and column per cell."""
    assert set(matrices) == set(KINDS)
    assert {found.dtype for found in matrices.values()} == {UINT8}
    assert {matrix.shape for matrix in matrices.values()} == {(CELLS, CELLS)}


def test_assemble_diagonal_zero(matrices):
    """The diagonal of snapped cells is 0 in all four matrices."""
    kept = [snapped_diagonal(found) for found in matrices.values()]
    assert not np.concatenate(kept).any()


def test_assemble_unsnapped_unreachable(matrices):
    """Rows and columns of an unsnapped cell are the unreachable marker."""
    rows = [matrix[LOST] for matrix in matrices.values()]
    columns = [matrix.T[LOST] for matrix in matrices.values()]
    assert (np.concatenate(rows + columns) == constants.UNREACHABLE).all()
    assert matrices['p25'][0, 2] == STORED_MINUTES


def write_gtfs(path: Path) -> None:
    """Write a zip with two members."""
    with zipfile.ZipFile(path, 'w') as feed:
        feed.writestr('stops.txt', 'stop_id\n1\n')
        feed.writestr(SHAPES, 'shape_id\n1\n')


def test_gtfs_drop_files_work_on_a_copy(tmp_path, monkeypatch):
    """The named members leave the copy only; the original is untouched."""
    original = tmp_path / 'gtfs.zip'
    write_gtfs(original)
    monkeypatch.setattr(constants, 'GTFS_DROP_FILES', (SHAPES,))

    copy, dropped = r5_copy(original, tmp_path / 'work')

    assert dropped == [SHAPES]
    assert zipfile.ZipFile(copy).namelist() == ['stops.txt']
    assert zipfile.ZipFile(original).namelist() == ['stops.txt', SHAPES]


def test_gtfs_without_drop_files_is_used_as_is(tmp_path):
    """No names, no copy."""
    original = tmp_path / 'gtfs.zip'
    write_gtfs(original)

    assert r5_copy(original, tmp_path / 'work') == (original, [])


def test_fingerprint_mismatch_names_the_field(tmp_path):
    """A changed field refuses the run and leaves the batches alone."""
    work = tmp_path / 'work'
    check_fingerprint(work, {'batch_size': BATCH, 'n_cells': CELLS})
    check_fingerprint(work, {'batch_size': BATCH, 'n_cells': CELLS})
    (work / 'marker.npy').write_bytes(b'kept')

    with pytest.raises(AccessibilityStop, match='batch_size'):
        check_fingerprint(work, {'batch_size': BATCH + 1, 'n_cells': CELLS})

    assert (work / 'marker.npy').read_bytes() == b'kept'
    assert read_json(work / 'fingerprint.json')['n_cells'] == CELLS


def test_assemble_refuses_wrong_shape(tmp_path):
    """The file with the wrong rows is named in the message."""
    route(CountingRouter(), tmp_path)
    bad = batch_files(tmp_path, 1)[0]
    rows = np.zeros((BATCH + 1, CELLS), dtype=UINT8)
    np.save(bad, rows)
    with pytest.raises(AccessibilityStop, match=bad.name):
        join(tmp_path, set())


def test_assemble_refuses_bad_files(tmp_path):
    """A float batch and a truncated file both stop the run."""
    route(CountingRouter(), tmp_path)
    floaty = batch_files(tmp_path, 0)[1]
    np.save(floaty, np.zeros((BATCH, CELLS)))
    with pytest.raises(AccessibilityStop, match=floaty.name):
        join(tmp_path, set())
    floaty.write_bytes(b'not a batch')
    with pytest.raises(AccessibilityStop, match='cannot be read'):
        join(tmp_path, set())


def test_fingerprint_unreadable_is_a_stop(tmp_path):
    """A damaged file stops with a message; no .part is left behind."""
    work = tmp_path / 'work'
    check_fingerprint(work, {'n_cells': CELLS})
    assert not list(work.glob('*.part'))
    (work / 'fingerprint.json').write_text('{broken', encoding='utf-8')
    with pytest.raises(AccessibilityStop, match='cannot be read'):
        check_fingerprint(work, {'n_cells': CELLS})
