"""Provenance of a run: parameters, tool versions, inputs, cells."""

import hashlib
import os
import subprocess  # noqa: S404  # fixed argument list, no shell
import sys
from importlib.metadata import version
from pathlib import Path

from accessmetrics import constants
from accessmetrics.models import Cell, InputRecord
from accessmetrics.runmodels import Run
from accessmetrics.sidecar import file_sha256

SCHEMA_VERSION = 1
PARAMETER_NAMES = (
    'THRESHOLDS_MIN',
    'PROXIMITY_SPEED_KMH',
    'CORE_FIRST',
    'CORE_STEP_MIN',
    'CORE_COUNT',
    'SUPPLEMENT_WINDOW_MIN',
    'SUPPLEMENT_PERCENTILES',
    'WALK_SPEED_KMH',
    'MAX_TIME_MIN',
    'MAX_RIDES',
    'HEX_FLAT_TO_FLAT_M',
    'UNSNAPPED_POPULATION_LIMIT',
    'UNREACHABLE',
    'CANDIDATE_WINDOW_DAYS',
    'CORE_MEAN_OFFSET_MIN',
    'PERCENTILE_OFFSET_MIN',
    'GTFS_DROP_FILES',
    'GTFS_DROP_LOCATION_TYPES',
)


def method_params() -> dict:
    """Return every method constant by name, in JSON types."""
    found = {name: getattr(constants, name) for name in PARAMETER_NAMES}
    return {
        name: entry.isoformat() if hasattr(entry, 'isoformat') else entry
        for name, entry in found.items()
    }


def _java_version() -> str:
    home = os.environ.get('JAVA_HOME')
    command = str(Path(home) / 'bin' / 'java') if home else 'java'
    try:
        shown = subprocess.run(  # noqa: S603  # fixed command
            [command, '-version'],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return 'unknown'
    return (shown.stderr or shown.stdout).splitlines()[0]


def versions() -> dict:
    """Return the tool versions that decide a travel time."""
    classpath = sys.modules.get('r5py.util.classpath')
    return {
        'r5py': version('r5py'),
        'r5_jar': getattr(classpath, 'R5_JAR_URL', None),
        'java': _java_version(),
    }


def _input_entry(record: InputRecord) -> dict:
    return {
        'path': str(record.path),
        'sha256': record.sha256,
        'url': record.url,
        'licence': record.licence,
        'fetched': record.fetched,
    }


def _cells_entry(cells: list[Cell], unsnapped: set[int], skipped: int) -> dict:
    return {
        'count': len(cells),
        'population': sum(cell.pop for cell in cells),
        'skipped_empty': skipped,
        'unsnapped': {
            'count': len(unsnapped),
            'population': sum(cells[index].pop for index in unsnapped),
        },
    }


def build_fingerprint(run: Run, batch_size: int) -> dict:
    """Return what the batches of this run are computed from."""
    keys = '\n'.join(cell.key for cell in run.city.cells)
    return {
        'inputs': {kind: rec.sha256 for kind, rec in run.found.records.items()},
        'gtfs_sha256': file_sha256(run.found.gtfs),
        'service_day': run.found.day.day.isoformat(),
        'params': method_params(),
        'n_cells': len(run.city.cells),
        'cells_sha256': hashlib.sha256(keys.encode()).hexdigest(),
        'batch_size': batch_size,
        'versions': versions(),
    }


def build_manifest(run: Run, unsnapped: set[int], timing: dict) -> dict:
    """Return the manifest of a finished run."""
    found = run.found
    return {
        'schema_version': SCHEMA_VERSION,
        'inputs': {
            kind: _input_entry(rec) for kind, rec in found.records.items()
        },
        'gtfs': {
            'path': str(found.gtfs),
            'sha256': file_sha256(found.gtfs),
            'service_day': found.day.day.isoformat(),
            'departures': found.day.departures,
            'dropped_files': run.dropped,
            'dropped_stops': run.dropped_stops,
        },
        'params': method_params(),
        'versions': versions(),
        'cells': _cells_entry(
            run.city.cells,
            unsnapped,
            run.city.skipped_empty,
        ),
        'timing': timing,
    }
