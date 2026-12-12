"""Timing of the routing on the real city, without any accessibility result."""

import json
import os
import resource
import sys
from pathlib import Path

from accessmetrics.constants import CORE_COUNT
from accessmetrics.prepare import load_run, locate
from accessmetrics.probe import Probe, build_router, seconds
from accessmetrics.runmodels import RouterFactory, Run

SECONDS_PER_HOUR = 3600
BYTES_PER_MB = 1024 * 1024
KB_PER_MB = 1024


def _peak_memory_mb() -> float:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # macOS reports bytes, Linux kilobytes
    unit = BYTES_PER_MB if sys.platform == 'darwin' else KB_PER_MB
    return peak / unit


def _share(run: Run, unsnapped: set[int]) -> dict:
    cells = run.city.cells
    lost = sum(cells[index].pop for index in unsnapped)
    return {
        'count': len(unsnapped),
        'population': lost,
        'share': lost / sum(cell.pop for cell in cells),
    }


def _timings(probe: Probe) -> dict[str, float]:
    return {
        'first_run_sec': seconds(probe.core),
        'warm_run_sec': seconds(probe.core),
        'supplement_run_sec': seconds(probe.supplement),
    }


def _estimate_hours(timings: dict[str, float], n_cells: int) -> float:
    """Return (9 warm core runs + one supplement run) per cell over the CPUs."""
    per_origin = (
        CORE_COUNT * timings['warm_run_sec'] + timings['supplement_run_sec']
    )
    work = per_origin * n_cells / (os.cpu_count() or 1)
    return round(work / SECONDS_PER_HOUR, 2)


def _report(run: Run, router, network: float) -> dict:
    timings = _timings(Probe(router, run))
    return {
        'cells': {
            'count': len(run.city.cells),
            'population': sum(cell.pop for cell in run.city.cells),
        },
        'unsnapped': _share(run, router.unsnapped()),
        'dropped_files': run.dropped,
        'cpu_count': os.cpu_count() or 1,
        'network_build_sec': network,
        **timings,
        'estimate_hours': _estimate_hours(timings, len(run.city.cells)),
        'peak_memory_mb': round(_peak_memory_mb(), 1),
    }


def smoke_city(
    data_dir: Path,
    *,
    gtfs: Path | None,
    router_factory: RouterFactory,
) -> dict:
    """Time the network build and one origin; write and return smoke.json."""
    run = load_run(data_dir, locate(data_dir, gtfs))
    report = _report(run, *build_router(run, router_factory))
    target = data_dir / 'accessibility' / 'smoke.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report
