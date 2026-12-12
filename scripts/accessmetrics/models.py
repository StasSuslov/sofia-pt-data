"""Types shared by the accessmetrics modules."""

import datetime as dt
from pathlib import Path
from typing import NamedTuple

from accessmetrics.grid import Hex


class InputRecord(NamedTuple):
    """One archived input file and where it came from."""

    path: Path
    sha256: str
    url: str
    licence: str
    fetched: str


class Building(NamedTuple):
    """One census address point with its resident count, in metres."""

    x: float  # noqa: WPS111
    y: float  # noqa: WPS111
    pop: int


class BuildingsRead(NamedTuple):
    """Buildings read from the census file and how many were empty."""

    buildings: list[Building]
    skipped_empty: int


class Cell(NamedTuple):
    """One hexagon with the population-weighted point of its buildings."""

    key: str
    hex: Hex
    x: float  # noqa: WPS111
    y: float  # noqa: WPS111
    lon: float
    lat: float
    pop: int
    in_urban_centre: bool


class ServiceDay(NamedTuple):
    """The weekday the routing runs on and its count of scheduled departures."""

    day: dt.date
    departures: int
