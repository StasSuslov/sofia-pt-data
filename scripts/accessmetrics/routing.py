"""Travel times from the R5 routing engine, through r5py."""

import datetime as dt
from pathlib import Path
from typing import Protocol

import numpy as np

from accessmetrics.constants import (
    MAX_TIME_MIN,
    SUPPLEMENT_PERCENTILES,
    SUPPLEMENT_WINDOW_MIN,
)
from accessmetrics.models import Cell
from accessmetrics.r5engine import (
    MEDIAN,
    densify,
    load_network,
    matrix_frame,
    snap_cells,
)
from accessmetrics.service_day import core_departures, supplement_departure

CORE_WINDOW = dt.timedelta(minutes=1)


class Router(Protocol):
    """Travel times of the core and supplement runs for a batch of origins."""

    def unsnapped(self) -> set[int]:
        """Return indices of cells with no street within the snap radius."""

    def snapped_lonlat(self) -> np.ndarray:
        """Return (n, 2) lon, lat of each cell on its street, NaN if none."""

    def core_rows(self, origins: list[int], day: dt.date) -> np.ndarray:
        """Return float (9, b, n): one one-minute run per core departure."""

    def supplement_rows(
        self,
        origins: list[int],
        day: dt.date,
    ) -> dict[int, np.ndarray]:
        """Return percentile to float (b, n) over the supplement window."""


class R5Router:
    """Router on one street network and one timetable, over fixed cells."""

    def __init__(
        self,
        *,
        osm_pbf: Path,
        gtfs_zip: Path,
        cells: list[Cell],
    ) -> None:
        """Load the network and snap every cell once."""
        self._network = load_network(osm_pbf, gtfs_zip)
        self._points = snap_cells(self._network, cells)
        self._unsnapped = {
            int(index) for index in self._points.index[self._points.is_empty]
        }

    def unsnapped(self) -> set[int]:
        """Return indices of cells with no street within the snap radius."""
        return set(self._unsnapped)

    def snapped_lonlat(self) -> np.ndarray:
        """Return (n, 2) lon, lat of each cell on its street, NaN if none."""
        return np.array([
            (np.nan, np.nan) if point.is_empty else (point.x, point.y)
            for point in self._points.geometry
        ])

    def travel_times(
        self,
        origins: list[int],
        *,
        departure: dt.datetime,
        window: dt.timedelta,
        percentiles: list[int],
        max_time: dt.timedelta,
    ) -> dict[int, np.ndarray]:
        """Return percentile to float (b, n) in minutes, NaN when missing.

        Unsnapped cells are not handed to r5py: their rows and columns stay
        NaN and the other indices keep their place.
        """
        row_of = {
            origin: row
            for row, origin in enumerate(origins)
            if origin not in self._unsnapped
        }
        frame = None
        if row_of:
            usable = self._points[~self._points.is_empty]
            frame = matrix_frame(
                self._network,
                usable[usable.id.isin(row_of)],
                usable,
                departure=departure,
                window=window,
                percentiles=percentiles,
                max_time=max_time,
            )
        return densify(
            frame,
            row_of,
            (len(origins), len(self._points)),
            percentiles,
        )

    def core_rows(self, origins: list[int], day: dt.date) -> np.ndarray:
        """Return float (9, b, n): one one-minute run per core departure."""
        return np.stack(
            [
                self.travel_times(
                    origins,
                    departure=departure,
                    window=CORE_WINDOW,
                    percentiles=[MEDIAN],
                    max_time=dt.timedelta(minutes=MAX_TIME_MIN),
                )[MEDIAN]
                for departure in core_departures(day)
            ],
        )

    def supplement_rows(
        self,
        origins: list[int],
        day: dt.date,
    ) -> dict[int, np.ndarray]:
        """Return percentile to float (b, n) over the supplement window."""
        return self.travel_times(
            origins,
            departure=supplement_departure(day),
            window=dt.timedelta(minutes=SUPPLEMENT_WINDOW_MIN),
            percentiles=list(SUPPLEMENT_PERCENTILES),
            max_time=dt.timedelta(minutes=MAX_TIME_MIN),
        )
