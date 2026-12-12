"""Accessibility, proximity and performance from travel time matrices."""

import numpy as np

from accessmetrics.constants import PROXIMITY_SPEED_KMH, UNREACHABLE

METRES_PER_KM = 1000
MINUTES_PER_HOUR = 60


def _stored(minutes: np.ndarray) -> np.ndarray:
    """Round up to whole minutes as uint8, NaN as UNREACHABLE."""
    known = np.isfinite(minutes)
    # NaN is replaced before the cast: casting NaN to uint8 warns
    return np.where(
        known,
        np.ceil(np.where(known, minutes, 0)),
        UNREACHABLE,
    ).astype(
        np.uint8,
    )


def core_minutes(runs: np.ndarray) -> np.ndarray:
    """Return ceil of the core mean, UNREACHABLE if any run is NaN."""
    # a NaN mean stays NaN without a warning, unlike np.nanmean
    return _stored(runs.mean(axis=0))


def percentile_minutes(percentiles: np.ndarray) -> np.ndarray:
    """Return supplement percentile minutes as uint8, NaN as UNREACHABLE."""
    return _stored(percentiles)


def proximity_radius_m(threshold_min: int) -> float:
    """Return the distance covered at the proximity speed in the threshold."""
    return float(
        PROXIMITY_SPEED_KMH * METRES_PER_KM * threshold_min / MINUTES_PER_HOUR,
    )


def accessible_population(
    matrix: np.ndarray,
    pop: np.ndarray,
    *,
    threshold_min: int,
    destinations: np.ndarray,
) -> np.ndarray:
    """Return per origin the population of destinations within the threshold."""
    within = (matrix <= threshold_min) & destinations
    return within.astype(np.int64) @ pop.astype(np.int64)


def performance(acc: np.ndarray, prox: np.ndarray) -> np.ndarray:
    """Return accessibility as a percentage of proximity, not clipped."""
    return 100 * acc.astype(np.float64) / prox


def city_summary(
    acc: np.ndarray,
    prox: np.ndarray,
    pop: np.ndarray,
    *,
    origins: np.ndarray,
) -> dict:
    """Return population-weighted means over the origin cells, both readings."""
    weight = pop[origins].astype(np.float64)
    counted = weight.sum()
    if counted == 0:
        raise ValueError('no population in the origin cells')
    mean_acc = (acc[origins] * weight).sum() / counted
    mean_prox = (prox[origins] * weight).sum() / counted
    ratios = performance(acc[origins], prox[origins])
    return {
        'accessibility': float(mean_acc),
        'proximity': float(mean_prox),
        'performance_mean_of_ratios': float((ratios * weight).sum() / counted),
        'performance_ratio_of_means': float(100 * mean_acc / mean_prox),
        'population_counted': int(counted),
    }
