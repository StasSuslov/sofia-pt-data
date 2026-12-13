"""Tests for the accessibility metric functions."""

import sys
import warnings
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

np = pytest.importorskip('numpy')

from accessmetrics.constants import (  # noqa: E402  # after the importorskip guard
    MAX_TIME_MIN,
    THRESHOLDS_MIN,
    UNREACHABLE,
)
from accessmetrics.metrics import (  # noqa: E402  # after the importorskip guard
    accessible_population,
    city_summary,
    core_minutes,
    percentile_minutes,
    performance,
    proximity_radius_m,
)

RUNS = 9
BASE = 30.0
HALF_MINUTE = 0.5
RAISED = 31.0
RAISED_RUNS = 3
SEED = 20261212
SETS = 1000
MAX_MINUTES = 60
SHORT, LONG = THRESHOLDS_MIN
SKIP_SECOND = np.array([True, False, True, True])
CLIPPED = 150.0
MEAN_ACC = 250.0
MEAN_PROX = 475.0
SECOND_RATIO_OF_MEANS = 100 * MEAN_ACC / MEAN_PROX
DESTINATIONS = 20
MAX_POP = 50
RADIUS_SHORT = 7500.0
RADIUS_LONG = 11250.0
PROX = np.array([100.0, 600.0])
POP = np.array([100, 300])
FIRST_RATIO_MEAN = 50.0
SECOND_RATIO_MEAN = 62.5


def fill(head: float, count: int) -> np.ndarray:
    """Return nine runs of 30 minutes whose first `count` runs are `head`."""
    first = np.arange(RUNS).reshape(RUNS, 1, 1) < count
    return np.where(first, head, BASE)


def test_core_minutes_ceil_of_mean_plus_half():
    """R5 cuts seconds: a mean of 30.0 stores 31, 29.0 stores 30."""
    below = fill(BASE - 1, RUNS)
    exact = fill(BASE, 0)
    assert core_minutes(below)[0, 0] == SHORT
    assert core_minutes(exact)[0, 0] == SHORT + 1
    assert core_minutes(exact).dtype == np.uint8


def test_core_minutes_any_nan_is_unreachable():
    """One NaN among nine runs makes the pair unreachable, without warnings."""
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        assert core_minutes(fill(np.nan, 1))[0, 0] == UNREACHABLE
        assert core_minutes(fill(np.nan, RUNS))[0, 0] == UNREACHABLE


def test_stored_minutes_preserve_reachability():
    """Stored <= T exactly when the mean plus half a minute is <= T."""
    runs = np.random.default_rng(SEED).integers(
        0,
        MAX_MINUTES + 1,
        (RUNS, SETS, 1),
    )
    stored = core_minutes(runs.astype(float))
    for threshold in THRESHOLDS_MIN:
        in_time = (runs < MAX_TIME_MIN).all(axis=0)
        reach = (runs.mean(axis=0) + HALF_MINUTE <= threshold) & in_time
        assert (reach == (stored <= threshold)).all()


def test_stored_percentile_preserves_reachability():
    """Stored <= T exactly when floor(t) < T."""
    whole = np.arange(MAX_MINUTES + 1.0).reshape(1, -1)
    stored = percentile_minutes(whole)
    for threshold in THRESHOLDS_MIN:
        assert ((whole < threshold) == (stored <= threshold)).all()


def test_run_at_the_time_limit_is_unreachable():
    """One run at the 60 minute limit or past it makes the pair unreachable.

    R5 now and then reports such a run instead of leaving it out.
    """
    runs = fill(BASE, 0)
    runs[0] = MAX_TIME_MIN
    assert core_minutes(runs)[0, 0] == UNREACHABLE
    runs[0] = MAX_TIME_MIN - 1
    assert core_minutes(runs)[0, 0] != UNREACHABLE
    stored = percentile_minutes(
        np.array([[MAX_TIME_MIN - 1.0, MAX_TIME_MIN + 1.0]]),
    )
    assert stored.tolist() == [[MAX_TIME_MIN, UNREACHABLE]]


def test_percentile_minutes_nan_is_unreachable():
    """NaN becomes the unreachable marker; values keep their minutes."""
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        stored = percentile_minutes(np.array([[12.0, np.nan]]))
    assert stored.dtype == np.uint8
    assert stored.tolist() == [[13, UNREACHABLE]]


def test_radius():
    """15 km/h for 30 and 45 minutes."""
    assert proximity_radius_m(SHORT) == RADIUS_SHORT
    assert proximity_radius_m(LONG) == RADIUS_LONG


def test_accessible_population_mask_threshold():
    """Only destinations inside the mask and within the threshold count."""
    matrix = np.array([[0, 20, 40, UNREACHABLE]], dtype=np.uint8)
    pop = np.array([1, 10, 100, 1000])
    near = accessible_population(
        matrix,
        pop,
        threshold_min=SHORT,
        destinations=np.ones(len(pop), dtype=bool),
    )
    far = accessible_population(
        matrix,
        pop,
        threshold_min=LONG,
        destinations=SKIP_SECOND,
    )
    assert near.tolist() == [11]
    assert far.tolist() == [101]
    assert near.dtype == np.int64


def test_a45_not_below_a30():
    """A longer threshold never reaches fewer people."""
    rng = np.random.default_rng(SEED)
    matrix = rng.integers(0, MAX_MINUTES + 1, (SETS, DESTINATIONS))
    pop = rng.integers(0, MAX_POP, DESTINATIONS)
    args = {'destinations': np.ones(DESTINATIONS, dtype=bool)}
    reached = [
        accessible_population(matrix, pop, threshold_min=minutes, **args)
        for minutes in THRESHOLDS_MIN
    ]
    assert (reached[1] >= reached[0]).all()


def test_performance_not_clipped():
    """A ratio above 100 stays as computed."""
    clipped = performance(np.array([CLIPPED]), np.array([100.0]))
    assert clipped[0] == pytest.approx(CLIPPED)


def test_city_summary_two_readings():
    """The mean of ratios and the ratio of means differ when ratios differ."""
    origins = np.array([True, True])
    equal = city_summary(np.array([50.0, 300.0]), PROX, POP, origins=origins)
    unequal = city_summary(np.array([100.0, 300.0]), PROX, POP, origins=origins)
    assert equal['performance_mean_of_ratios'] == pytest.approx(
        FIRST_RATIO_MEAN,
    )
    assert equal['performance_ratio_of_means'] == pytest.approx(
        FIRST_RATIO_MEAN,
    )
    assert unequal['performance_mean_of_ratios'] == pytest.approx(
        SECOND_RATIO_MEAN,
    )
    assert unequal['performance_ratio_of_means'] == pytest.approx(
        SECOND_RATIO_OF_MEANS,
    )
    assert unequal['population_counted'] == POP.sum()


def test_city_summary_weights_only_origins():
    """Cells outside the origin mask do not enter the means."""
    summary = city_summary(
        np.array([100.0, 300.0]),
        PROX,
        POP,
        origins=np.array([True, False]),
    )
    assert summary['accessibility'] == pytest.approx(100.0)
    assert summary['proximity'] == pytest.approx(100.0)
    assert summary['population_counted'] == POP[0]


def test_city_summary_empty_mask_raises():
    """No origin cell is an error, not NaN."""
    with pytest.raises(ValueError, match='origin'):
        city_summary(
            np.array([1.0, 2.0]),
            PROX,
            POP,
            origins=np.array([False, False]),
        )
