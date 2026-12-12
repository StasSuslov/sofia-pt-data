"""Subcommands of accessibility.py."""

import argparse
import datetime as dt
import sys
from pathlib import Path

from accessmetrics.constants import SOURCE_KINDS
from accessmetrics.inputs import archive_input, download
from accessmetrics.profile import require_accessibility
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


def main(argv: list[str] | None = None) -> None:
    """Run the subcommand named in `argv` (default: sys.argv)."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    fetch = commands.add_parser(
        'fetch-inputs',
        help='archive the city inputs under <data_dir>/accessibility/inputs',
    )
    fetch.add_argument('data_dir', type=Path, help='e.g. data/sofia')
    args = parser.parse_args(argv)
    _fetch_inputs(args.data_dir)
