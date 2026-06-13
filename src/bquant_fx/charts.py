"""Chart helpers for FX and rates analysis in Bloomberg BQuant.

These functions are intentionally data-source agnostic. They expect prepared
pandas DataFrames, so the same module can be version-controlled locally and
imported inside a BQuant notebook without making Bloomberg API calls here.
"""

from __future__ import annotations

from typing import Iterable

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure


REQUIRED_COLUMNS = ("date", "usdcny", "us_10y", "china_10y")


def plot_usdcny_vs_10y_spread(
    df: pd.DataFrame,
    *,
    yields_in_percentage_points: bool = True,
    title: str = "USDCNY Spot vs US-China 10Y Yield Spread",
    figsize: tuple[float, float] = (10.0, 5.5),
) -> tuple[Figure, Axes, Axes]:
    """Plot USDCNY spot and the US-China 10Y yield spread.

    Parameters
    ----------
    df:
        Input data with columns: ``date``, ``usdcny``, ``us_10y``,
        and ``china_10y``.
    yields_in_percentage_points:
        If True, yields like 4.25 and 2.60 are treated as percentage points,
        so the spread is multiplied by 100 to convert percentage points to bps.
        If False, yields are assumed to already be in decimal form and the
        spread is multiplied by 10,000.
    title:
        Chart title.
    figsize:
        Matplotlib figure size.

    Returns
    -------
    tuple[Figure, Axes, Axes]
        The Matplotlib figure, the left axis for USDCNY, and the right axis for
        the yield spread.
    """

    _validate_columns(df.columns)

    # Work on a copy so callers can safely reuse the original DataFrame.
    data = df.loc[:, REQUIRED_COLUMNS].copy()
    data["date"] = pd.to_datetime(data["date"])
    data = data.sort_values("date")

    # Convert the 10Y yield difference into basis points.
    multiplier = 100 if yields_in_percentage_points else 10_000
    data["spread_bps"] = (data["us_10y"] - data["china_10y"]) * multiplier

    fig, left_ax = plt.subplots(figsize=figsize)
    right_ax = left_ax.twinx()

    # Left axis: USDCNY spot.
    spot_line = left_ax.plot(
        data["date"],
        data["usdcny"],
        color="tab:blue",
        linewidth=2.0,
        label="USDCNY spot",
    )
    left_ax.set_ylabel("USDCNY spot", color="tab:blue")
    left_ax.tick_params(axis="y", labelcolor="tab:blue")

    # Right axis: US-China 10Y yield spread in basis points.
    spread_line = right_ax.plot(
        data["date"],
        data["spread_bps"],
        color="tab:red",
        linewidth=2.0,
        label="US-China 10Y spread (bps)",
    )
    right_ax.set_ylabel("US-China 10Y spread (bps)", color="tab:red")
    right_ax.tick_params(axis="y", labelcolor="tab:red")

    left_ax.set_title(title)
    left_ax.set_xlabel("Date")
    left_ax.grid(True, which="major", axis="both", alpha=0.25)

    # Combine handles from both axes so the legend describes both lines.
    lines = spot_line + spread_line
    labels = [line.get_label() for line in lines]
    left_ax.legend(lines, labels, loc="best")

    fig.autofmt_xdate()
    fig.tight_layout()

    return fig, left_ax, right_ax


def _validate_columns(columns: Iterable[str]) -> None:
    """Raise a helpful error if the input DataFrame is missing required data."""

    missing = [column for column in REQUIRED_COLUMNS if column not in columns]
    if missing:
        missing_text = ", ".join(missing)
        raise ValueError(f"Input DataFrame is missing required columns: {missing_text}")
