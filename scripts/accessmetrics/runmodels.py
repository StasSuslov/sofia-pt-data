"""Types that carry a run from reading the inputs to routing."""

import datetime as dt
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import numpy as np
from shapely.geometry.base import BaseGeometry

from accessmetrics.models import Building, Cell, InputRecord, ServiceDay


class Located(NamedTuple):
    """The inputs, the feed and the directories of one run."""

    records: dict[str, InputRecord]
    gtfs: Path
    day: ServiceDay
    out_dir: Path
    work_dir: Path
    gtfs_source: dict
    first: dt.time

    @property
    def start(self) -> dt.datetime:
        """First core departure as a naive local time."""
        return dt.datetime.combine(self.day.day, self.first)


class City(NamedTuple):
    """Cells with the geometry and buildings the metrics are read over."""

    cells: list[Cell]
    buildings: list[Building]
    municipality: BaseGeometry
    urban_centre: BaseGeometry | None
    skipped_empty: int
    metric_crs: str


class Run(NamedTuple):
    """Everything a run or a smoke test starts from."""

    found: Located
    city: City
    feed: Path
    dropped: list[str]
    dropped_stops: int


class DomainTable(NamedTuple):
    """Cells of a domain and their metric columns, None where empty."""

    index: np.ndarray
    columns: dict[str, list]


RouterFactory = Callable[[Path, Path, list[Cell]], object]
