# Matplotlib's **kwargs lack member annotations; data and call arguments stay typed.
# pyright: reportUnknownMemberType=false
"""Share the typography, period colors, and export settings of five figures."""

from contextlib import AbstractContextManager
from io import StringIO
from pathlib import Path
from typing import Final

import matplotlib as mpl
from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

EARLY_COLOR: Final = "#246C8A"
RECENT_COLOR: Final = "#C05A37"
STYLE: Final = mpl.RcParams(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "text.color": "#243746",
        "axes.labelcolor": "#243746",
        "xtick.color": "#51616D",
        "ytick.color": "#51616D",
        "svg.fonttype": "path",
        "svg.hashsalt": "hk-summer-weather",
    }
)


def new_figure(title: str, subtitle: str) -> tuple[Figure, Axes]:
    """Create a headless figure with consistent margins and source caption."""
    figure = Figure(figsize=(8.6, 6.4), facecolor="white")
    _ = FigureCanvasAgg(figure)
    axes = figure.add_axes((0.115, 0.235, 0.84, 0.56))
    axes.spines[["top", "right"]].set_visible(False)
    for spine in ("left", "bottom"):
        axes.spines[spine].set_color("#B8C3CA")
    axes.tick_params(length=3, color="#B8C3CA")
    axes.grid(axis="y", color="#E5EAED", linewidth=0.7)
    axes.set_axisbelow(True)
    _ = figure.text(0.115, 0.94, title, fontsize=16, weight="bold")
    _ = figure.text(0.115, 0.89, subtitle, fontsize=9.5, color="#51616D")
    _ = figure.text(
        0.115,
        0.055,
        "Source: Hong Kong Observatory daily data. Trace rainfall treated as 0 mm.",
        fontsize=8,
        color="#51616D",
    )
    return figure, axes


def save_figure(figure: Figure, output: Path, stem: str) -> None:
    """Export a 300 dpi PNG and a reproducible, font-independent SVG."""
    output.mkdir(parents=True, exist_ok=True)
    figure.savefig(output / f"{stem}.png", dpi=300, facecolor="white")
    with StringIO() as buffer:
        figure.savefig(
            buffer,
            format="svg",
            facecolor="white",
            metadata={"Date": None},
        )
        svg = "\n".join(line.rstrip() for line in buffer.getvalue().splitlines())
    _ = (output / f"{stem}.svg").write_text(svg + "\n", encoding="utf-8")


def figure_context() -> AbstractContextManager[None]:
    """Apply the common style only while a project figure is being rendered."""
    return mpl.rc_context(STYLE)
