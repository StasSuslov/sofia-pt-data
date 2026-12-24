"""Subcommands of accessibility.py."""

import argparse
import datetime as dt
import sys
from pathlib import Path

from accessmetrics import handlers
from accessmetrics.constants import (
    CORE_FIRST,
    DEFAULT_BATCH_SIZE,
    SOURCE_KINDS,
    STOP_EXIT_CODE,
)
from accessmetrics.inputs import archive_input, download
from accessmetrics.profile import require_accessibility
from accessmetrics.runner import AccessibilityStop
from accessmetrics.sidecar import InputArchiveError
from config import load_city_for_path


def _fetch_inputs(data_dir: Path) -> None:
    sources = require_accessibility(load_city_for_path(data_dir))
    for kind in SOURCE_KINDS:
        source = sources.get(kind)
        if source is None:
            continue
        record = archive_input(
            url=source['url'],
            licence=source['licence'],
            kind_dir=data_dir / 'accessibility' / 'inputs' / kind,
            file_name=source['file_name'],
            day=dt.datetime.now(dt.UTC).date(),
            fetch=download,
        )
        sys.stdout.write(f'{kind}: {record.path} sha256={record.sha256}\n')


def _command(commands, name: str, callback, *, with_feed: bool = False):
    command = commands.add_parser(name)
    command.set_defaults(handler=callback)
    command.add_argument('data_dir', type=Path, help='e.g. data/sofia')
    if with_feed:
        command.add_argument(
            '--gtfs',
            type=Path,
            help='feed to use (default: newest under <data_dir>/static)',
        )
    return command


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    _command(
        commands,
        'fetch-inputs',
        lambda args: _fetch_inputs(args.data_dir),
    )
    run = _command(commands, 'run', handlers.run_command, with_feed=True)
    run.add_argument(
        '--batch-size',
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help='origins per batch (default: %(default)s)',
    )
    run.add_argument(
        '--start',
        type=dt.time.fromisoformat,
        default=CORE_FIRST,
        help='first core departure, e.g. 17:00 (default: %(default)s)',
    )
    _command(commands, 'smoke', handlers.smoke_command, with_feed=True)
    return parser


def main(argv: list[str] | None = None) -> None:
    """Run the subcommand named in `argv` (default: sys.argv)."""
    args = _parser().parse_args(argv)
    try:
        args.handler(args)
    except (AccessibilityStop, InputArchiveError) as stop:
        sys.stderr.write(f'{stop}\n')
        sys.exit(STOP_EXIT_CODE)
