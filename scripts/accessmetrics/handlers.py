"""The run and smoke subcommands; they import the heavy modules on use."""

import argparse
import json
import sys
from pathlib import Path


def r5_router(osm_pbf: Path, gtfs_zip: Path, cells: list):
    """Build the R5 router; r5py needs the JDK, so it is imported here."""
    from accessmetrics.routing import R5Router  # noqa: PLC0415

    return R5Router(osm_pbf=osm_pbf, gtfs_zip=gtfs_zip, cells=cells)


def run_command(args: argparse.Namespace) -> None:
    """Run the whole method and name the output directory."""
    from accessmetrics.pipeline import run_city  # noqa: PLC0415
    from accessmetrics.prepare import locate  # noqa: PLC0415

    out_dir = run_city(
        args.data_dir,
        locate(args.data_dir, args.gtfs, args.start),
        batch_size=args.batch_size,
        router_factory=r5_router,
    )
    sys.stdout.write(f'written: {out_dir}\n')


def smoke_command(args: argparse.Namespace) -> None:
    """Time one origin and print what smoke.json holds."""
    from accessmetrics.smoke import smoke_city  # noqa: PLC0415

    report = smoke_city(args.data_dir, gtfs=args.gtfs, router_factory=r5_router)
    sys.stdout.write(f'{json.dumps(report, indent=2)}\n')
