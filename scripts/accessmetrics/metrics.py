"""Accessibility, proximity and performance from travel time matrices."""

import numpy as np

from accessmetrics.constants import (
    CORE_MEAN_OFFSET_MIN,
    MAX_TIME_MIN,
    PERCENTILE_OFFSET_MIN,
    PROXIMITY_SPEED_KMH,
    UNREACHABLE,
)

METRES_PER_KM = 1000
MINUTES_PER_HOUR = 60


def _stored(minutes: np.ndarray) -> np.ndarray:
    """Return whole minutes as uint8, NaN as UNREACHABLE."""
    known = np.isfinite(minutes)
    if (minutes[known] >= UNREACHABLE).any():
        raise ValueError(f'a travel time reaches the marker {UNREACHABLE}')
    # NaN is replaced before the cast: casting NaN to uint8 warns
    return np.where(known, np.where(known, minutes, 0), UNREACHABLE).astype(
        np.uint8,
    )


def core_minutes(runs: np.ndarray) -> np.ndarray:
    """Return ceil(mean + offset), UNREACHABLE if any run is NaN or too long."""
    # a NaN mean stays NaN without a warning, unlike np.nanmean
    # R5 now and then reports a run past max_time instead of leaving it out
    return _stored(
        np.ceil(
            np.where(runs >= MAX_TIME_MIN, np.nan, runs).mean(axis=0)
            + CORE_MEAN_OFFSET_MIN,
        ),
    )


def percentile_minutes(percentiles: np.ndarray) -> np.ndarray:
    """Return floor(value) + offset as uint8, NaN as UNREACHABLE."""
    return _stored(
        np.floor(np.where(percentiles >= MAX_TIME_MIN, np.nan, percentiles))
        + PERCENTILE_OFFSET_MIN,
    )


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
