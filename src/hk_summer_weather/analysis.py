"""Build trend, period, correlation, and sensitivity result tables."""

from dataclasses import asdict, dataclass
from typing import Final

import numpy as np
import polars as pl
from numpy.typing import NDArray

from hk_summer_weather.metrics import EARLY_PERIOD, RECENT_PERIOD, PeriodSummaries
from hk_summer_weather.statistics import fit_trend, paired_correlations
from hk_summer_weather.temperature_rainfall import prepare_temperature_rainfall

ANNUAL_METRICS: Final = (
    "summer_mean_temp_c",
    "summer_total_rainfall_mm",
    "hot_days_ge_33c",
    "rainy_days_ge_0_1mm",
)
MONTHLY_METRICS: Final = ("monthly_mean_temp_c", "monthly_total_rainfall_mm")
PRIMARY_LAG: Final = 3


def float_values(frame: pl.DataFrame, column: str) -> NDArray[np.float64]:
    """Expose a numeric table column with an explicit NumPy float64 dtype."""
    values: NDArray[np.float64] = frame[column].to_numpy().astype(np.float64)
    return values


@dataclass(frozen=True, slots=True)
class AnalysisTables:
    """Collect machine-readable fourth-step results."""

    trends: pl.DataFrame
    lag_sensitivity: pl.DataFrame
    annual_differences: pl.DataFrame
    monthly_differences: pl.DataFrame
    correlations: pl.DataFrame
    leave_one_out: pl.DataFrame
    trace_sensitivity: pl.DataFrame
    figure04_values: pl.DataFrame


def period_differences(summary: pl.DataFrame, metrics: tuple[str, ...]) -> pl.DataFrame:
    """Report recent minus early means, retaining both sample sizes."""
    keys = ["month"] if "month" in summary.columns else []
    frames: list[pl.DataFrame] = []
    for metric in metrics:
        column = f"average_{metric}"
        early = summary.filter(pl.col("period") == EARLY_PERIOD).select(
            *keys,
            pl.col("year_count").alias("early_n"),
            pl.col(column).alias("early_mean"),
        )
        recent = summary.filter(pl.col("period") == RECENT_PERIOD).select(
            *keys,
            pl.col("year_count").alias("recent_n"),
            pl.col(column).alias("recent_mean"),
        )
        joined = (
            early.join(recent, on=keys) if keys else early.join(recent, how="cross")
        )
        frames.append(
            joined.with_columns(
                pl.lit(metric).alias("metric"),
                (pl.col("recent_mean") - pl.col("early_mean")).alias("difference"),
            )
        )
    return pl.concat(frames)


def rainfall_audit(
    daily: pl.DataFrame,
    annual: pl.DataFrame,
    monthly: pl.DataFrame,
) -> pl.DataFrame:
    """Rebuild the six Figure 4 values and conservative trace-error bounds."""
    complete_daily = daily.join(annual.select("year"), on="year", how="inner")
    frames: list[pl.DataFrame] = []
    for period, start, end in (
        (EARLY_PERIOD, 1991, 2000),
        (RECENT_PERIOD, 2016, 2025),
    ):
        years = annual.filter(pl.col("year").is_between(start, end))
        valid_years = ";".join(
            str(year)
            for year in range(start, end + 1)
            if years.filter(pl.col("year") == year).height
        )
        traces = complete_daily.filter(pl.col("year").is_between(start, end))
        bounds = traces.group_by("month").agg(
            (pl.col("rainfall_trace").sum() * 0.05 / years.height).alias(
                "trace_upper_bound_mm"
            ),
        )
        frames.append(
            monthly.filter(pl.col("period") == period)
            .join(bounds, on="month", validate="1:1")
            .with_columns(pl.lit(valid_years).alias("valid_years"))
            .select(
                "period",
                "month",
                "year_count",
                "valid_years",
                "average_monthly_total_rainfall_mm",
                "trace_upper_bound_mm",
            )
        )
    return pl.concat(frames).sort("period", "month")


def analyze_weather(
    annual: pl.DataFrame,
    daily: pl.DataFrame,
    periods: PeriodSummaries,
) -> AnalysisTables:
    """Analyze the same complete summers used by the primary figures."""
    annual = annual.sort("year")
    points = prepare_temperature_rainfall(annual)
    years = points.years.astype(np.float64)
    trends = pl.DataFrame(
        [
            {
                "metric": metric,
                "lag": lag,
                **asdict(
                    fit_trend(years, annual[metric].to_numpy().astype(np.float64), lag)
                ),
            }
            for lag in (1, 3, 5)
            for metric in ANNUAL_METRICS
        ]
    ).with_columns(
        (pl.col("slope_per_year") * 10).alias("change_per_decade"),
        (pl.col("ci_low") * 10).alias("ci_low_per_decade"),
        (pl.col("ci_high") * 10).alias("ci_high_per_decade"),
    )
    correlations = paired_correlations(
        years, points.rainfall_mm, points.mean_temperature_c
    )
    leave_one_out = pl.DataFrame(
        [
            {
                "omitted_year": year,
                "n": int(years.size - 1),
                **asdict(
                    paired_correlations(
                        years[years != year],
                        points.rainfall_mm[years != year],
                        points.mean_temperature_c[years != year],
                    )
                ),
            }
            for year in range(int(points.years.min()), int(points.years.max()) + 1)
        ]
    )
    trace_days = (
        daily.join(annual.select("year"), on="year", how="inner")
        .group_by("year")
        .agg(pl.col("rainfall_trace").sum().alias("trace_days"))
        .sort("year")["trace_days"]
        .to_numpy()
        .astype(np.float64)
    )
    scenarios: list[dict[str, float]] = []
    for amount in (0.0, 0.025, 0.05):
        rainfall = points.rainfall_mm + amount * trace_days
        scenarios.append(
            {
                "trace_mm_assumed": amount,
                "maximum_added_summer_rainfall_mm": float((amount * trace_days).max()),
                "mean_added_summer_rainfall_mm": float((amount * trace_days).mean()),
                "rainfall_change_per_decade": fit_trend(years, rainfall).slope_per_year
                * 10,
                **asdict(
                    paired_correlations(years, rainfall, points.mean_temperature_c)
                ),
            }
        )
    return AnalysisTables(
        trends=trends.filter(pl.col("lag") == PRIMARY_LAG),
        lag_sensitivity=trends,
        annual_differences=period_differences(periods.annual, ANNUAL_METRICS),
        monthly_differences=period_differences(periods.monthly, MONTHLY_METRICS),
        correlations=pl.DataFrame([{"n": years.size, **asdict(correlations)}]),
        leave_one_out=leave_one_out,
        trace_sensitivity=pl.DataFrame(scenarios),
        figure04_values=rainfall_audit(daily, annual, periods.monthly),
    )
