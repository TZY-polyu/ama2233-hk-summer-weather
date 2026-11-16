# /// script
# requires-python = ">=3.13"
# dependencies = ["matplotlib>=3.10,<4", "numpy>=2.3", "polars>=1.35"]
# ///
# How to run: uv sync --all-groups; uv run python scripts/figure04_monthly_rainfall.py
"""Rebuild raw metrics in isolation, verify Figure 4 values and export the chart."""

from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Final

import polars as pl
import typer
from polars.testing import assert_frame_equal

from hk_summer_weather.monthly_figures import render_monthly_rainfall
from hk_summer_weather.pipeline import PipelinePaths, run_pipeline

ROOT: Final = Path(__file__).resolve().parents[1]


def main() -> None:
    """Verify committed monthly metrics against the original daily observations."""
    with TemporaryDirectory(prefix="hk-weather-figure04-") as temporary:
        temporary_root = Path(temporary)
        paths = PipelinePaths(
            raw=ROOT / "data/raw",
            processed=temporary_root / "processed",
            metrics=temporary_root / "metrics",
        )
        result = run_pipeline(paths)
        for filename in ("monthly_summer_metrics.csv", "period_monthly_summary.csv"):
            assert_frame_equal(
                pl.read_csv(ROOT / "data/metrics" / filename),
                pl.read_csv(paths.metrics / filename),
                check_dtypes=False,
                abs_tol=1e-8,
            )
        monthly = pl.read_csv(paths.metrics / "period_monthly_summary.csv")
        audit = pl.read_csv(ROOT / "reports/figure04_values.csv")
        assert_frame_equal(
            audit.select(
                "period", "month", "year_count", "average_monthly_total_rainfall_mm"
            ),
            monthly.select(
                "period", "month", "year_count", "average_monthly_total_rainfall_mm"
            ),
            check_dtypes=False,
            abs_tol=1e-8,
        )
        render_monthly_rainfall(monthly, ROOT / "figures")
    typer.echo(f"已核对 {result.valid_years} 个完整夏季；图 4 已导出为 PNG、SVG。")


if __name__ == "__main__":
    main()
