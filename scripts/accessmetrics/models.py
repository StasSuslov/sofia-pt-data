"""Types shared by the accessmetrics modules."""

from pathlib import Path
from typing import NamedTuple


class InputRecord(NamedTuple):
    """One archived input file and where it came from."""

    path: Path
    sha256: str
    url: str
    licence: str
    fetched: str
