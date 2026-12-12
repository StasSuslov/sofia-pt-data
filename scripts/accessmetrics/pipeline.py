"""The run: inputs, cells, routing in batches, metrics, outputs."""

import shutil
from pathlib import Path

from accessmetrics.domainrun import city_tables
from accessmetrics.fingerprint import check_fingerprint
from accessmetrics.manifest import build_fingerprint, build_manifest
from accessmetrics.output import write_outputs
from accessmetrics.prepare import load_run, locate
from accessmetrics.probe import build_router
from accessmetrics.progress import Progress
from accessmetrics.runmodels import RouterFactory, Run
from accessmetrics.runner import (
    AccessibilityStop,
    assemble,
    check_unsnapped,
    run_batches,
)


def _timing(network: float, progress: Progress) -> dict:
    return {'network_build_sec': network, 'batches_sec': progress.elapsed()}


def _route(
    run: Run,
    *,
    batch_size: int,
    router_factory: RouterFactory,
) -> tuple[dict, set[int], dict]:
    """Build the router, route every batch and join them."""
    router, network = build_router(run, router_factory)
    unsnapped = router.unsnapped()
    check_unsnapped(run.city.cells, unsnapped)
    progress = Progress()
    matrices = assemble(
        run.found.work_dir,
        run_batches(
            router,
            n_cells=len(run.city.cells),
            day=run.found.day.day,
            work_dir=run.found.work_dir,
            batch_size=batch_size,
            on_batch=progress,
        ),
        unsnapped,
    )
    return matrices, unsnapped, _timing(network, progress)


def _outputs(
    run: Run,
    *,
    batch_size: int,
    router_factory: RouterFactory,
) -> dict:
    matrices, unsnapped, timing = _route(
        run,
        batch_size=batch_size,
        router_factory=router_factory,
    )
    tables, summary = city_tables(run.city, matrices, unsnapped)
    return {
        'cells': run.city.cells,
        'metrics_rows': tables,
        'matrices': matrices,
        'summary': summary,
        'manifest': build_manifest(run, unsnapped, timing),
    }


def _publish(out_dir: Path, **outputs) -> None:
    """Write beside the final name and rename, so it appears complete."""
    staging = out_dir.with_name(f'{out_dir.name}.tmp')
    shutil.rmtree(staging, ignore_errors=True)
    write_outputs(staging, **outputs)
    staging.rename(out_dir)


def run_city(
    data_dir: Path,
    *,
    gtfs: Path | None,
    batch_size: int,
    router_factory: RouterFactory,
) -> Path:
    """Run the whole method and return the finished output directory."""
    found = locate(data_dir, gtfs)
    if found.out_dir.exists():
        raise AccessibilityStop(
            f'{found.out_dir} already exists, not overwritten',
        )
    run = load_run(data_dir, found)
    check_fingerprint(found.work_dir, build_fingerprint(run, batch_size))
    _publish(
        found.out_dir,
        **_outputs(
            run,
            batch_size=batch_size,
            router_factory=router_factory,
        ),
    )
    return found.out_dir
