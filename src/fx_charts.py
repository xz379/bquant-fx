"""Matplotlib charts for the China FX monitoring dashboard."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure


def plot_spot_fixing_cfets(data: pd.DataFrame) -> tuple[Figure, Axes, Axes]:
    """Plot USD/CNH, USD/CNY fixing, and the CFETS basket."""

    data = _prepare_time_series(data)
    fig, left_ax = plt.subplots(figsize=(11, 5.5))
    right_ax = left_ax.twinx()

    left_ax.plot(data["date"], data["usdcnh"], label="USD/CNH", color="tab:blue")
    left_ax.plot(
        data["date"],
        data["usdcny_fixing"],
        label="USD/CNY fixing",
        color="tab:cyan",
        linestyle="--",
    )
    right_ax.plot(
        data["date"],
        data["cfets_basket"],
        label="CFETS basket",
        color="tab:green",
    )

    left_ax.set_title("USD/CNH, USD/CNY Fixing, and CFETS Basket")
    left_ax.set_ylabel("FX level")
    right_ax.set_ylabel("CFETS index")
    _finish_dual_axis_chart(fig, left_ax, right_ax)
    return fig, left_ax, right_ax


def plot_forwards_and_implied_yields(data: pd.DataFrame) -> tuple[Figure, Axes, Axes]:
    """Plot CNH forward points and implied CNH yields."""

    data = _prepare_time_series(data)
    fig, left_ax = plt.subplots(figsize=(11, 5.5))
    right_ax = left_ax.twinx()

    left_ax.plot(
        data["date"],
        data["forward_points_1m"],
        label="1M forward points",
        color="tab:blue",
    )
    left_ax.plot(
        data["date"],
        data["forward_points_3m"],
        label="3M forward points",
        color="tab:purple",
    )
    left_ax.plot(
        data["date"],
        data["forward_points_6m"],
        label="6M forward points",
        color="tab:brown",
    )
    right_ax.plot(
        data["date"],
        data["implied_yield_1m"],
        label="1M implied yield",
        color="tab:red",
        linestyle="--",
    )
    right_ax.plot(
        data["date"],
        data["implied_yield_3m"],
        label="3M implied yield",
        color="tab:orange",
        linestyle="--",
    )

    left_ax.set_title("USD/CNH Forwards and Implied Yields")
    left_ax.set_ylabel("Forward points")
    right_ax.set_ylabel("Implied yield (%)")
    _finish_dual_axis_chart(fig, left_ax, right_ax)
    return fig, left_ax, right_ax


def plot_volatility_monitor(data: pd.DataFrame) -> tuple[Figure, Axes, Axes]:
    """Plot USD/CNH implied vols and rolling z-scores."""

    data = _prepare_time_series(data)
    fig, left_ax = plt.subplots(figsize=(11, 5.5))
    right_ax = left_ax.twinx()

    left_ax.plot(
        data["date"],
        data["usdcnh_1m_vol"],
        label="1M implied vol",
        color="tab:blue",
    )
    left_ax.plot(
        data["date"],
        data["usdcnh_3m_vol"],
        label="3M implied vol",
        color="tab:purple",
    )
    right_ax.plot(
        data["date"],
        data["vol_zscore_1m"],
        label="1M vol z-score",
        color="tab:red",
        linestyle="--",
    )
    right_ax.axhline(0, color="gray", linewidth=0.8, alpha=0.6)

    left_ax.set_title("USD/CNH Volatility Monitor")
    left_ax.set_ylabel("Implied vol (%)")
    right_ax.set_ylabel("Rolling z-score")
    _finish_dual_axis_chart(fig, left_ax, right_ax)
    return fig, left_ax, right_ax


def plot_china_market_indicators(data: pd.DataFrame) -> tuple[Figure, Axes, Axes]:
    """Plot US-China 10Y spread against China-related equity indicators."""

    data = _prepare_time_series(data)
    fig, left_ax = plt.subplots(figsize=(11, 5.5))
    right_ax = left_ax.twinx()

    left_ax.plot(
        data["date"],
        data["us_china_10y_spread_bps"],
        label="US-China 10Y spread",
        color="tab:red",
    )
    right_ax.plot(
        data["date"],
        data["csi300"],
        label="CSI 300",
        color="tab:blue",
    )
    right_ax.plot(
        data["date"],
        data["hsi"],
        label="Hang Seng",
        color="tab:green",
        alpha=0.7,
    )

    left_ax.set_title("China Market Indicators")
    left_ax.set_ylabel("Yield spread (bps)")
    right_ax.set_ylabel("Equity index level")
    _finish_dual_axis_chart(fig, left_ax, right_ax)
    return fig, left_ax, right_ax


def build_dashboard_figures(data: pd.DataFrame) -> dict[str, tuple[Figure, Axes, Axes]]:
    """Build all standard dashboard figures from a prepared DataFrame."""

    return {
        "spot_fixing_cfets": plot_spot_fixing_cfets(data),
        "forwards_implied_yields": plot_forwards_and_implied_yields(data),
        "volatility": plot_volatility_monitor(data),
        "china_indicators": plot_china_market_indicators(data),
    }


def _prepare_time_series(data: pd.DataFrame) -> pd.DataFrame:
    """Return a date-sorted copy with datetime-compatible dates."""

    prepared = data.copy()
    prepared["date"] = pd.to_datetime(prepared["date"])
    return prepared.sort_values("date")


def _finish_dual_axis_chart(fig: Figure, left_ax: Axes, right_ax: Axes) -> None:
    """Apply common chart polish and combine legends across twin axes."""

    left_ax.set_xlabel("Date")
    left_ax.grid(True, which="major", axis="both", alpha=0.25)

    left_handles, left_labels = left_ax.get_legend_handles_labels()
    right_handles, right_labels = right_ax.get_legend_handles_labels()
    left_ax.legend(
        left_handles + right_handles,
        left_labels + right_labels,
        loc="best",
        frameon=True,
    )

    fig.autofmt_xdate()
    fig.tight_layout()
