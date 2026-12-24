"""Tests for the start of the departure window of a run."""

import datetime as dt
import sys
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parents[1]))

pytest.importorskip('numpy')
pytest.importorskip('shapely')
pytest.importorskip('pyproj')
pytest.importorskip('rasterio')

from accessmetrics import cli, handlers
from synthetic_city import (
    SERVICE_DAY,
    SNAPSHOT,
    TableRouter,
    make_data_dir,
    read_json,
    table_factory,
)

MORNING = f'{SNAPSHOT}_{SERVICE_DAY}'
EVENING = f'{MORNING}_1700'


def spy_on(method: str):
    """Watch a row method of the table router without changing it."""
    return mock.patch.object(
        TableRouter,
        method,
        autospec=True,
        side_effect=getattr(TableRouter, method),
    )


def run_window(data_dir: Path, *extra: str) -> set:
    """Run the command; return every start the router was asked for."""
    with spy_on('core_rows') as core, spy_on('supplement_rows') as supplement:
        cli.main(['run', str(data_dir), *extra])
        assert core.called
        assert supplement.called
        asked = [*core.call_args_list, *supplement.call_args_list]
    return {call.args[2] for call in asked}


@pytest.fixture
def two_runs(tmp_path, monkeypatch):
    """Run the default window, then 17:00; return the outputs and starts."""
    data_dir = make_data_dir(tmp_path)
    monkeypatch.setattr(handlers, 'r5_router', table_factory())
    starts = [run_window(data_dir), run_window(data_dir, '--start', '17:00')]
    return data_dir / 'accessibility', starts


def test_window_reaches_the_router(two_runs):
    """Core and supplement of every batch start at the asked time."""
    _, starts = two_runs
    assert starts == [
        {dt.datetime.fromisoformat(f'{SERVICE_DAY}T{clock}')}
        for clock in ('07:00', '17:00')
    ]


def test_window_has_its_own_output(two_runs):
    """The evening run sits next to the morning one and names its start."""
    out, _ = two_runs
    shown = {
        name: read_json(out / name / 'manifest.json')['params']['CORE_FIRST']
        for name in (MORNING, EVENING)
    }
    assert shown == {MORNING: '07:00:00', EVENING: '17:00:00'}
