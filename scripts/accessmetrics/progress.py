"""Progress of the batches, one line each."""

import sys
import time


class Progress:
    """One line per finished batch: elapsed time and an estimate of the rest."""

    def __init__(self) -> None:
        """Start the clock."""
        self._started = time.monotonic()

    def __call__(self, done: int, total: int) -> None:
        """Report that `done` of `total` batches are written."""
        elapsed = self.elapsed()
        left = elapsed / done * (total - done)
        sys.stdout.write(
            f'batch {done}/{total} done, {elapsed:.0f} s elapsed, '
            f'about {left:.0f} s left\n',
        )

    def elapsed(self) -> float:
        """Return the seconds since the start."""
        return round(time.monotonic() - self._started, 1)
