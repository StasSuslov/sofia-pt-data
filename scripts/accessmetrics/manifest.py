"""Provenance of a run: parameters, tool versions, inputs, cells."""

import datetime as dt
import hashlib

from accessmetrics import constants, jvm
from accessmetrics.models import Cell, InputRecord
from accessmetrics.runmodels import Run
from accessmetrics.sidecar import file_sha256
from accessmetrics.snapmoves import snap_moves
from accessmetrics.toolversions import code_state, versions
from accessmetrics.unsnapped import domain_shares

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


def method_params(first: dt.time) -> dict:
    """Return every method constant by name, with the start of this run."""
    found = {name: getattr(constants, name) for name in PARAMETER_NAMES}
    found['CORE_FIRST'] = first
    return {
        name: entry.isoformat() if hasattr(entry, 'isoformat') else entry
        for name, entry in found.items()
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
        'unsnapped': domain_shares(cells, unsnapped),
    }


def build_fingerprint(run: Run, batch_size: int) -> dict:
    """Return what the batches of this run are computed from."""
    shown = '\n'.join(
        f'{cell.key},{cell.lon!r},{cell.lat!r},{cell.pop}'
        for cell in run.city.cells
    )
    return {
        'inputs': {kind: rec.sha256 for kind, rec in run.found.records.items()},
        'gtfs_sha256': file_sha256(run.found.gtfs),
        'service_day': run.found.day.day.isoformat(),
        'params': method_params(run.found.first),
        'n_cells': len(run.city.cells),
        'cells_sha256': hashlib.sha256(shown.encode()).hexdigest(),
        'batch_size': batch_size,
        'versions': versions(),
        'code': code_state(),
    }


def build_manifest(run: Run, unsnapped: set[int], measured: dict) -> dict:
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
            **found.gtfs_source,
            'service_day': found.day.day.isoformat(),
            'departures': found.day.departures,
            'dropped_files': run.dropped,
            'dropped_stops': run.dropped_stops,
        },
        'params': method_params(found.first),
        'versions': versions(),
        'code': code_state(),
        'engine_limits_m': jvm.engine_limits_m(),
        'cells': _cells_entry(
            run.city.cells,
            unsnapped,
            run.city.skipped_empty,
        ),
        'snap_moves': snap_moves(run.city, measured['snapped_lonlat']),
        'timing': measured['timing'],
    }
