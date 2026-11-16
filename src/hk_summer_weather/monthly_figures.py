# Matplotlib's **kwargs lack member annotations; data and call arguments stay typed.
# pyright: reportUnknownMemberType=false
"""Render early-versus-recent monthly temperature and rainfall comparisons."""

from pathlib import Path
from typing import Final

import numpy as np
import polars as pl
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from hk_summer_weather.analysis import float_values
from hk_summer_weather.figure_style import (
    EARLY_COLOR,
    RECENT_COLOR,
    figure_context,
    new_figure,
    save_figure,
)
from hk_summer_weather.metrics import EARLY_PERIOD, RECENT_PERIOD

PERIODS: Final = (
    (EARLY_PERIOD, "1991-2000", EARLY_COLOR),
    (RECENT_PERIOD, "2016-2025", RECENT_COLOR),
)


def new_monthly_figure(title: str, label: str) -> tuple[Figure, Axes]:
    """Apply shared month labels and the equal-year averaging caption."""
    figure, axes = new_figure(
        title,
        "Hong Kong Observatory · June-August · Study period: 1991-2025",
    )
    _ = axes.set_xticks(range(3), ["June (6)", "July (7)", "August (8)"])
    _ = axes.set_ylabel(label, labelpad=12)
    _ = figure.text(
        0.115,
        0.13,
        "Equal-year averages; each period contains 10 complete summers.",
        fontsize=9,
    )
    return figure, axes


def render_monthly_temperature(monthly: pl.DataFrame, output: Path) -> None:
    """Draw figure 3 from across-year mean monthly temperatures."""
    with figure_context():
        figure, axes = new_monthly_figure(
            "Figure 3. Monthly temperature comparison",
            "Average monthly mean temperature (°C)",
        )
        for period, period_label, color in PERIODS:
            data = monthly.filter(pl.col("period") == period).sort("month")
            values = float_values(data, "average_monthly_mean_temp_c")
            label = f"{period_label} (n = {data['year_count'][0]} years)"
            _ = axes.plot(
                range(3), values, marker="o", linewidth=2, color=color, label=label
            )
            for position in range(3):
                value = float(np.mean(values[position : position + 1]))
                _ = axes.annotate(
                    f"{value:.2f}",
                    (position, value),
                    xytext=(0, 10),
                    textcoords="offset points",
                    ha="center",
                    fontsize=9,
                    color=color,
                )
        _ = axes.set_ylim(27.8, 30.2)
        _ = axes.legend(
            loc="lower left",
            bbox_to_anchor=(0, 1.015),
            ncol=2,
            frameon=False,
            fontsize=9,
        )
        _ = figure.text(
            0.115,
            0.09,
            "Monthly means are calculated per year, then averaged across years.",
            fontsize=8,
            color="#51616D",
        )
        save_figure(figure, output, "03_monthly_temperature_comparison")


def render_monthly_rainfall(monthly: pl.DataFrame, output: Path) -> None:
    """Draw figure 4 from across-year mean monthly total rainfall."""
    with figure_context():
        figure, axes = new_monthly_figure(
            "Figure 4. Monthly rainfall comparison",
            "Average monthly total rainfall (mm)",
        )
        for index, (period, period_label, color) in enumerate(PERIODS):
            data = monthly.filter(pl.col("period") == period).sort("month")
            values = float_values(data, "average_monthly_total_rainfall_mm")
            label = f"{period_label} (n = {data['year_count'][0]} years)"
            bars = axes.bar(
                np.arange(3) + (index - 0.5) * 0.34,
                values,
                width=0.34,
                color=color,
                label=label,
                zorder=3,
            )
            _ = axes.bar_label(bars, fmt="%.2f", padding=5, fontsize=9)
        maximum = float_values(monthly, "average_monthly_total_rainfall_mm").max()
        _ = axes.set_ylim(0, float(maximum) * 1.2)
        _ = axes.legend(
            loc="lower left",
            bbox_to_anchor=(0, 1.015),
            ncol=2,
            frameon=False,
            fontsize=9,
        )
        _ = figure.text(
            0.115,
            0.09,
            "Monthly totals are averaged across years, not summed over ten years.",
            fontsize=8,
            color="#51616D",
        )
        save_figure(figure, output, "04_monthly_rainfall_comparison")


def render_monthly_comparisons(monthly: pl.DataFrame, output: Path) -> None:
    """Export both monthly figures using the same input and period colors."""
    render_monthly_temperature(monthly, output)
    render_monthly_rainfall(monthly, output)
