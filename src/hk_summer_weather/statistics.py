"""Estimate annual OLS trends with Newey-West uncertainty."""

from dataclasses import dataclass
from math import sqrt
from statistics import NormalDist
from typing import Final, override

import numpy as np
from numpy.typing import NDArray

Z_975: Final = NormalDist().inv_cdf(0.975)
MINIMUM_OBSERVATIONS: Final = 4
VARIATION_TOLERANCE: Final = 1e-12


@dataclass(frozen=True, slots=True)
class InvalidSeriesError(Exception):
    """Identify a series that cannot support the requested calculation."""

    detail: str

    @override
    def __str__(self) -> str:
        """Return the series diagnostic."""
        return self.detail


@dataclass(frozen=True, slots=True)
class Trend:
    """Hold OLS coefficients and an asymptotic 95% HAC interval."""

    intercept_at_mean_year: float
    mean_year: float
    slope_per_year: float
    standard_error: float
    ci_low: float
    ci_high: float
    n: int
    lag: int


@dataclass(frozen=True, slots=True)
class Correlations:
    """Hold Pearson correlations before and after linear year adjustment."""

    raw_r: float
    detrended_r: float


def fit_trend(
    years: NDArray[np.float64], values: NDArray[np.float64], lag: int = 3
) -> Trend:
    """Fit equally spaced annual data using Bartlett HAC and n/(n-2).

    Intervals use the asymptotic normal critical value, not an exact small-sample
    t distribution. A fixed lag of three years is the primary specification.
    """
    n = years.size
    year_steps: NDArray[np.float64] = years[1:] - years[:-1]
    if (
        years.ndim != 1
        or values.shape != years.shape
        or n < MINIMUM_OBSERVATIONS
        or not np.isfinite(years).all()
        or not np.isfinite(values).all()
        or not np.array_equal(year_steps, np.ones(year_steps.size, dtype=np.float64))
        or not 0 <= lag < n
    ):
        raise InvalidSeriesError(
            detail="HAC requires >=4 finite consecutive years and 0 <= lag < n"
        )
    center = float(years.mean())
    centered: NDArray[np.float64] = years - center
    sxx = float(np.sum(centered**2))
    mean = float(np.mean(values))
    slope = float(np.sum(centered * (values - mean))) / sxx
    residual: NDArray[np.float64] = values - mean - slope * centered
    scores: NDArray[np.float64] = centered * residual
    meat = float(np.sum(scores**2))
    for offset in range(1, lag + 1):
        cross = float(np.sum(scores[offset:] * scores[:-offset]))
        meat += 2 * (1 - offset / (lag + 1)) * cross
    se = sqrt(max((n / (n - 2)) * meat / sxx**2, 0))
    return Trend(
        intercept_at_mean_year=mean,
        mean_year=center,
        slope_per_year=slope,
        standard_error=se,
        ci_low=slope - Z_975 * se,
        ci_high=slope + Z_975 * se,
        n=n,
        lag=lag,
    )


def paired_correlations(
    years: NDArray[np.float64],
    rainfall: NDArray[np.float64],
    temperature: NDArray[np.float64],
) -> Correlations:
    """Correlate paired observations and their separate OLS year residuals.

    Irregular years are allowed for leave-one-year-out diagnostics. No HAC
    interval or significance test is attached to these descriptive correlations.
    """
    if (
        years.ndim != 1
        or rainfall.shape != years.shape
        or temperature.shape != years.shape
        or years.size < MINIMUM_OBSERVATIONS
        or not all(np.isfinite(a).all() for a in (years, rainfall, temperature))
        or np.unique(years).size != years.size
    ):
        raise InvalidSeriesError(detail="correlations require finite paired years")
    centered: NDArray[np.float64] = years - float(np.mean(years))
    sxx = float(np.sum(centered**2))
    residuals: list[NDArray[np.float64]] = []
    for series in (rainfall, temperature):
        values: NDArray[np.float64] = series - float(np.mean(series))
        residuals.append(values - float(np.sum(centered * values)) / sxx * centered)
    return Correlations(
        raw_r=pearson_r(rainfall, temperature),
        detrended_r=pearson_r(residuals[0], residuals[1]),
    )


def pearson_r(left: NDArray[np.float64], right: NDArray[np.float64]) -> float:
    """Compute Pearson's r, rejecting effectively constant observations."""
    x: NDArray[np.float64] = left - float(np.mean(left))
    y: NDArray[np.float64] = right - float(np.mean(right))
    scale = sqrt(float(np.sum(x**2)) * float(np.sum(y**2)))
    if scale < VARIATION_TOLERANCE:
        raise InvalidSeriesError(detail="correlation is undefined for constant series")
    return float(np.sum(x * y)) / scale
