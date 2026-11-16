# Matplotlib's **kwargs lack member annotations; data and call arguments stay typed.
# pyright: reportUnknownMemberType=false
"""Render the two annual trends and the paired temperature-rainfall scatter."""

from pathlib import Path

import numpy as np
import polars as pl

from hk_summer_weather.figure_style import (
    EARLY_COLOR,
    RECENT_COLOR,
    figure_context,
    new_figure,
    save_figure,
)
from hk_summer_weather.statistics import fit_trend, paired_correlations
from hk_summer_weather.temperature_rainfall import prepare_temperature_rainfall


def render_annual_trends(annual: pl.DataFrame, output: Path) -> None:
    """Draw figures 1 and 2 with matching OLS/HAC result captions."""
    annual = annual.sort("year")
    years = annual["year"].to_numpy().astype(np.float64)
    specifications = (
        (
            "summer_mean_temp_c",
            "01_summer_temperature_trend",
            "Figure 1. Summer mean temperature",
            "Summer mean temperature (°C)",
        ),
        (
            "summer_total_rainfall_mm",
            "02_summer_rainfall_trend",
            "Figure 2. Summer total rainfall",
            "Summer total rainfall (mm)",
        ),
    )
    with figure_context():
        for metric, stem, title, label in specifications:
            values = annual[metric].to_numpy().astype(np.float64)
            fit = fit_trend(years, values)
            figure, axes = new_figure(
                title,
                f"Hong Kong Observatory · June-August, 1991-2025 · n = {fit.n} summers",
            )
            _ = axes.plot(
                years,
                values,
                color=EARLY_COLOR,
                marker="o",
                markersize=4,
                linewidth=1.4,
                label="Observed summer",
                zorder=3,
            )
            _ = axes.plot(
                years,
                fit.intercept_at_mean_year
                + fit.slope_per_year * (years - fit.mean_year),
                color=RECENT_COLOR,
                linewidth=2,
                label="Linear trend (OLS)",
            )
            _ = axes.set_xlabel("Year", labelpad=10)
            _ = axes.set_ylabel(label, labelpad=10)
            _ = axes.legend(
                frameon=False,
                fontsize=9,
                loc="lower left",
                bbox_to_anchor=(0, 1.015),
                ncol=2,
            )
            change_text = f"Change per decade: {fit.slope_per_year * 10:+.3f}; "
            interval_text = (
                f"95% HAC interval [{fit.ci_low * 10:+.3f}, {fit.ci_high * 10:+.3f}]"
            )
            _ = figure.text(
                0.115,
                0.13,
                change_text + interval_text,
                fontsize=9,
                color="#243746",
            )
            _ = figure.text(
                0.115,
                0.09,
                "Newey-West: 3 annual lags, Bartlett weights; normal approximation.",
                fontsize=8,
                color="#51616D",
            )
            save_figure(figure, output, stem)


def render_temperature_rainfall(annual: pl.DataFrame, output: Path) -> None:
    """Draw figure 5 with one point per complete paired summer."""
    points = prepare_temperature_rainfall(annual)
    correlations = paired_correlations(
        points.years.astype(np.float64),
        points.rainfall_mm,
        points.mean_temperature_c,
    )
    with figure_context():
        figure, axes = new_figure(
            "Figure 5. Summer temperature and rainfall",
            f"Hong Kong Observatory · June-August, 1991-2025 · n = {points.years.size}",
        )
        _ = axes.scatter(
            points.rainfall_mm,
            points.mean_temperature_c,
            s=54,
            color=EARLY_COLOR,
            edgecolors="white",
            linewidths=0.7,
            alpha=0.9,
            label="One summer",
            zorder=3,
        )
        _ = axes.plot(
            points.fitted_rainfall_mm,
            points.fitted_temperature_c,
            color=RECENT_COLOR,
            linewidth=2,
            label="Linear fit (OLS)",
        )
        _ = axes.set_xlabel("Summer total rainfall (mm)", labelpad=12)
        _ = axes.set_ylabel("Summer mean temperature (°C)", labelpad=12)
        _ = axes.legend(loc="upper right", frameon=False, fontsize=9)
        _ = axes.margins(x=0.08, y=0.12)
        raw_text = f"Pearson r = {correlations.raw_r:.3f}; "
        adjusted_text = (
            f"after linear year adjustment: r = {correlations.detrended_r:.3f}."
        )
        _ = figure.text(
            0.115,
            0.13,
            raw_text + adjusted_text,
            fontsize=9,
        )
        _ = figure.text(
            0.115,
            0.09,
            "Unadjusted fitted line. Correlation does not establish causation.",
            fontsize=8,
            color="#51616D",
        )
        save_figure(figure, output, "05_temperature_rainfall_scatter")
