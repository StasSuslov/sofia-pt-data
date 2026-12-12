"""One origin timed on a router: the cheapest look at the cost of a run."""

import datetime as dt
import time
from collections.abc import Callable

from accessmetrics.constants import MAX_TIME_MIN
from accessmetrics.runmodels import RouterFactory, Run
from accessmetrics.service_day import core_departures
from accessmetrics.stop import AccessibilityStop

MEDIAN = 50
CORE_WINDOW = dt.timedelta(minutes=1)
DIGITS = 3


def seconds(action: Callable[[], object]) -> float:
    """Return the time `action` takes, in seconds."""
    started = time.monotonic()
    action()
    return round(time.monotonic() - started, DIGITS)


class Probe:
    """The most populated snapped cell as the only origin."""

    def __init__(self, router, run: Run) -> None:
        """Pick the origin and remember what a run needs."""
        cells = run.city.cells
        lost = router.unsnapped()
        self._router = router
        self._day = run.found.day.day
        if len(lost) >= len(cells):
            raise AccessibilityStop('every cell is unsnapped')
        self._origin = max(
            (index for index in range(len(cells)) if index not in lost),
            key=lambda index: cells[index].pop,
        )

    def core(self) -> object:
        """Run the first core departure, a one-minute window."""
        return self._router.travel_times(
            [self._origin],
            departure=core_departures(self._day)[0],
            window=CORE_WINDOW,
            percentiles=[MEDIAN],
            max_time=dt.timedelta(minutes=MAX_TIME_MIN),
        )

    def supplement(self) -> object:
        """Run the whole supplement window."""
        return self._router.supplement_rows([self._origin], self._day)


def build_router(run: Run, router_factory: RouterFactory) -> tuple:
    """Return the router for the run and the seconds its network took."""
    started = time.monotonic()
    street_network = run.found.records['street_network'].path
    router = router_factory(street_network, run.feed, run.city.cells)
    return router, round(time.monotonic() - started, DIGITS)
