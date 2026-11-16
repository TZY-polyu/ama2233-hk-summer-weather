"""Command-line interface for the weather data pipeline."""

from pathlib import Path
from typing import Annotated, Final

import typer

from hk_summer_weather.pipeline import (
    MissingSourceFileError,
    PipelinePaths,
    run_pipeline,
)
from hk_summer_weather.project import run_project

app = typer.Typer(no_args_is_help=True)
DEFAULT_RAW_DIR: Final = Path("data/raw")
DEFAULT_PROCESSED_DIR: Final = Path("data/processed")
DEFAULT_METRICS_DIR: Final = Path("data/metrics")
DEFAULT_PROJECT_DIR: Final = Path()


@app.callback()
def root() -> None:
    """Prepare Hong Kong summer weather project data."""


@app.command()
def build(
    raw_dir: Annotated[Path, typer.Option()] = DEFAULT_RAW_DIR,
    processed_dir: Annotated[Path, typer.Option()] = DEFAULT_PROCESSED_DIR,
    metrics_dir: Annotated[Path, typer.Option()] = DEFAULT_METRICS_DIR,
) -> None:
    """Generate cleaned daily data and annual and monthly metrics."""
    try:
        result = run_pipeline(
            PipelinePaths(raw=raw_dir, processed=processed_dir, metrics=metrics_dir)
        )
    except MissingSourceFileError as error:
        message = str(error)
        raise typer.BadParameter(message, param_hint="--raw-dir") from error
    summary_fields = [
        f"daily_rows={result.daily_rows}",
        f"valid_years={result.valid_years}",
        f"annual_rows={result.annual_rows}",
        f"monthly_rows={result.monthly_rows}",
    ]
    typer.echo(" ".join(summary_fields))


@app.command()
def complete(
    project_dir: Annotated[Path, typer.Option()] = DEFAULT_PROJECT_DIR,
    output_dir: Annotated[Path, typer.Option()] = DEFAULT_PROJECT_DIR,
) -> None:
    """Rebuild all data, five figures and the course-project results."""
    try:
        result = run_project(project_dir, output_dir)
    except MissingSourceFileError as error:
        raise typer.BadParameter(str(error), param_hint="--project-dir") from error
    typer.echo(f"已完成 {result.valid_years} 个夏季：五张图和结果说明。")


def main() -> None:
    """Run the command-line application."""
    app()


if __name__ == "__main__":
    main()
