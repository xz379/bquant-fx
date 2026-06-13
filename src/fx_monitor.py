"""Orchestration layer for the China FX monitoring dashboard."""

from __future__ import annotations

import pandas as pd

from config import MonitorSettings
from fx_charts import build_dashboard_figures
from fx_data import latest_snapshot, load_fx_monitor_data


def run_fx_monitor(
    settings: MonitorSettings | None = None,
) -> tuple[pd.DataFrame, pd.Series, dict]:
    """Load data, calculate dashboard figures, and return notebook-friendly objects."""

    settings = settings or MonitorSettings()

    # TODO(BQuant/BQL): If using BQuant widgets or notebook parameters, map them
    # into MonitorSettings here before loading data.
    data = load_fx_monitor_data(lookback_days=settings.lookback_days)
    snapshot = latest_snapshot(data)
    figures = build_dashboard_figures(data)

    return data, snapshot, figures


def format_snapshot(snapshot: pd.Series) -> pd.DataFrame:
    """Convert the latest values into a compact summary table."""

    rows = [
        ("USD/CNH", snapshot["usdcnh"]),
        ("USD/CNY fixing", snapshot["usdcny_fixing"]),
        ("CFETS basket", snapshot["cfets_basket"]),
        ("US-China 10Y spread, bps", snapshot["us_china_10y_spread_bps"]),
        ("1M forward points", snapshot["forward_points_1m"]),
        ("3M forward points", snapshot["forward_points_3m"]),
        ("1M implied yield, %", snapshot["implied_yield_1m"]),
        ("1M implied vol, %", snapshot["usdcnh_1m_vol"]),
    ]

    return pd.DataFrame(rows, columns=["metric", "value"])


def main() -> None:
    """Run the local sample monitor and show charts."""

    data, snapshot, figures = run_fx_monitor()
    print(format_snapshot(snapshot).to_string(index=False))

    # In notebooks, simply displaying the returned figures is usually cleaner.
    for fig, _, _ in figures.values():
        fig.show()


if __name__ == "__main__":
    main()
