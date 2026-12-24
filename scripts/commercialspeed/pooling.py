"""Commercial speed of many runs: total metres over total time."""

from typing import NamedTuple

MS_TO_KMH = 3.6


class Speeds(NamedTuple):
    """Scheduled and observed speed over the same runs, in km/h."""

    trips: int
    scheduled: float
    observed: float

    @property
    def gap(self) -> float:
        """Observed minus scheduled, km/h."""
        return self.observed - self.scheduled


def scheduled_kmh(runs: list) -> float:
    """Pooled speed by the timetable."""
    metres = sum(run.metres for run in runs)
    return metres / sum(run.scheduled_s for run in runs) * MS_TO_KMH


def pooled(runs: list) -> Speeds:
    """Pool runs: long ones weigh more, as in the kilometres driven."""
    metres = sum(run.metres for run in runs)
    observed_s = sum(run.observed_s for run in runs)
    observed = metres / observed_s * MS_TO_KMH
    return Speeds(len(runs), scheduled_kmh(runs), observed)
