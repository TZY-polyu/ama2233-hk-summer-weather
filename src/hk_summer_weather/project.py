"""Rebuild the complete course project from the checked-in raw observations."""

from pathlib import Path

import polars as pl

from hk_summer_weather.analysis import analyze_weather
from hk_summer_weather.figures import render_annual_trends, render_temperature_rainfall
from hk_summer_weather.metrics import PeriodSummaries
from hk_summer_weather.monthly_figures import render_monthly_comparisons
from hk_summer_weather.pipeline import PipelinePaths, PipelineResult, run_pipeline
from hk_summer_weather.results import write_results


def run_project(project_dir: Path, output_dir: Path) -> PipelineResult:
    """Generate data tables, five figures, statistical results and explanation."""
    paths = PipelinePaths(
        raw=project_dir / "data/raw",
        processed=output_dir / "data/processed",
        metrics=output_dir / "data/metrics",
    )
    result = run_pipeline(paths)
    annual = pl.read_csv(paths.metrics / "annual_summer_metrics.csv")
    daily = pl.read_csv(paths.processed / "daily_summer_weather_1991_2025.csv")
    periods = PeriodSummaries(
        annual=pl.read_csv(paths.metrics / "period_annual_summary.csv"),
        monthly=pl.read_csv(paths.metrics / "period_monthly_summary.csv"),
    )
    tables = analyze_weather(annual, daily, periods)
    write_results(tables, output_dir / "reports")
    render_annual_trends(annual, output_dir / "figures")
    render_monthly_comparisons(periods.monthly, output_dir / "figures")
    render_temperature_rainfall(annual, output_dir / "figures")
    return result
