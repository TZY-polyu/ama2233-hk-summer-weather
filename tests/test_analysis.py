import subprocess
import sys
from math import sqrt
from pathlib import Path

import numpy as np
import polars as pl
import pytest
from polars.testing import assert_frame_equal

from hk_summer_weather.statistics import (
    InvalidSeriesError,
    fit_trend,
    paired_correlations,
)


def test_trend_uses_bartlett_hac_and_finite_sample_correction() -> None:
    # Given: residuals orthogonal to the intercept and year.
    years = np.arange(1991, 1996, dtype=np.float64)
    values = 50 + 2 * (years - 1993) + np.array([1, -2, 2, -2, 1])

    # When
    result = fit_trend(years, values, lag=1)

    # Then: hand-calculated sandwich slope variance is 2/15.
    assert result.slope_per_year == pytest.approx(2)
    assert result.standard_error == pytest.approx(sqrt(2 / 15))
    assert result.ci_low == pytest.approx(2 - 1.959963984540054 * sqrt(2 / 15))
    assert result.ci_high == pytest.approx(2 + 1.959963984540054 * sqrt(2 / 15))
    assert result.n == 5


@pytest.mark.parametrize(
    ("years", "values"),
    [
        ([1991, 1992, 1994, 1995], [1, 2, 3, 4]),
        ([1994, 1993, 1992, 1991], [1, 2, 3, 4]),
        ([1991, 1992, 1993, 1994], [1, 2, float("nan"), 4]),
        ([1991, 1992, 1993, 1994], [1, 2, 3]),
    ],
)
def test_trend_rejects_series_that_cannot_support_annual_hac(
    years: list[float], values: list[float]
) -> None:
    # Given
    year_array = np.array(years, dtype=np.float64)
    value_array = np.array(values, dtype=np.float64)

    # When / Then
    with pytest.raises(InvalidSeriesError):
        _ = fit_trend(year_array, value_array, lag=1)


def test_detrending_removes_a_shared_year_trend() -> None:
    # Given: strongly positive raw correlation hides opposite residuals.
    years = np.arange(1991, 1996, dtype=np.float64)
    residual = np.array([1, -2, 2, -2, 1], dtype=np.float64)
    rain = 100 + 8 * (years - 1993) + residual
    temperature = 28 + 3 * (years - 1993) - residual

    # When
    result = paired_correlations(years, rain, temperature)

    # Then
    assert result.raw_r > 0.8
    assert result.detrended_r == pytest.approx(-1)


def test_full_project_rebuilds_results_and_five_figures(tmp_path: Path) -> None:
    # Given
    project = Path(__file__).parents[1]

    # When
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "hk_summer_weather.cli",
            "complete",
            "--project-dir",
            str(project),
            "--output-dir",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    # Then
    assert result.returncode == 0, result.stderr
    assert pl.read_csv(tmp_path / "reports/trend_results.csv").height == 4
    assert pl.read_csv(tmp_path / "reports/monthly_period_differences.csv").height == 6
    assert pl.read_csv(tmp_path / "reports/leave_one_year_out.csv").height == 35
    assert len(list((tmp_path / "figures").glob("*.png"))) == 5
    assert len(list((tmp_path / "figures").glob("*.svg"))) == 5
    assert (tmp_path / "reports/结果说明.md").is_file()
    assert_frame_equal(
        pl.read_csv(tmp_path / "reports/figure04_values.csv"),
        pl.read_csv(project / "reports/figure04_values.csv"),
        check_dtypes=False,
        abs_tol=1e-8,
    )
