"""Data helpers for the FX monitoring dashboard.

Local development uses synthetic sample data only. In Bloomberg BQuant, replace
the marked TODO sections with BQL or other Bloomberg data calls that return the
same column names.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from config import DEFAULT_LOOKBACK_DAYS, FORWARD_TENORS, VOL_TENORS


def load_fx_monitor_data(lookback_days: int = DEFAULT_LOOKBACK_DAYS) -> pd.DataFrame:
    """Return dashboard-ready FX monitoring data.

    This function is the main data entry point for notebooks. Locally it returns
    sample data; inside BQuant, keep the output schema and replace the internals
    with BQL/Bloomberg calls.
    """

    # TODO(BQuant/BQL): Replace this sample generator with BQL requests for:
    # USDCNH spot, USD/CNY fixing, CFETS basket, CNH forwards, implied yields,
    # vols, US/China yields, China equities, HIBOR, and related indicators.
    return make_sample_fx_monitor_data(lookback_days=lookback_days)


def make_sample_fx_monitor_data(
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
    *,
    seed: int = 7,
) -> pd.DataFrame:
    """Create deterministic synthetic data for local chart and workflow testing."""

    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=lookback_days)
    n_obs = len(dates)

    usdcnh = _random_walk(rng, start=7.18, n_obs=n_obs, daily_vol=0.018)
    usdcny_fixing = usdcnh - 0.025 + rng.normal(0.0, 0.01, n_obs)
    cfets_basket = _random_walk(rng, start=99.2, n_obs=n_obs, daily_vol=0.10)

    china_10y = _random_walk(rng, start=2.25, n_obs=n_obs, daily_vol=0.015)
    us_10y = _random_walk(rng, start=4.25, n_obs=n_obs, daily_vol=0.025)
    cnh_hibor_1m = _random_walk(rng, start=3.10, n_obs=n_obs, daily_vol=0.04)
    cnh_hibor_3m = _random_walk(rng, start=3.00, n_obs=n_obs, daily_vol=0.035)

    data = pd.DataFrame(
        {
            "date": dates,
            "usdcnh": usdcnh,
            "usdcny_fixing": usdcny_fixing,
            "cfets_basket": cfets_basket,
            "usdcnh_1m_forward": usdcnh + 0.010 + rng.normal(0.0, 0.003, n_obs),
            "usdcnh_3m_forward": usdcnh + 0.030 + rng.normal(0.0, 0.004, n_obs),
            "usdcnh_6m_forward": usdcnh + 0.060 + rng.normal(0.0, 0.006, n_obs),
            "implied_yield_1m": cnh_hibor_1m + rng.normal(0.0, 0.05, n_obs),
            "implied_yield_3m": cnh_hibor_3m + rng.normal(0.0, 0.05, n_obs),
            "usdcnh_1m_vol": _random_walk(rng, start=4.9, n_obs=n_obs, daily_vol=0.04),
            "usdcnh_3m_vol": _random_walk(rng, start=5.2, n_obs=n_obs, daily_vol=0.035),
            "china_10y": china_10y,
            "us_10y": us_10y,
            "cnh_hibor_1m": cnh_hibor_1m,
            "cnh_hibor_3m": cnh_hibor_3m,
            "csi300": _random_walk(rng, start=3650.0, n_obs=n_obs, daily_vol=22.0),
            "hsi": _random_walk(rng, start=18400.0, n_obs=n_obs, daily_vol=140.0),
        }
    )

    data["us_china_10y_spread_bps"] = calculate_yield_spread_bps(
        data["us_10y"],
        data["china_10y"],
        yields_in_percentage_points=True,
    )
    data["fixing_gap"] = data["usdcnh"] - data["usdcny_fixing"]

    for tenor in FORWARD_TENORS:
        data[f"forward_points_{tenor}"] = (
            data[f"usdcnh_{tenor}_forward"] - data["usdcnh"]
        ) * 10_000

    for tenor in VOL_TENORS:
        data[f"vol_zscore_{tenor}"] = _rolling_zscore(data[f"usdcnh_{tenor}_vol"])

    return data


def calculate_yield_spread_bps(
    us_yield: pd.Series,
    china_yield: pd.Series,
    *,
    yields_in_percentage_points: bool = True,
) -> pd.Series:
    """Calculate US minus China yield spread in basis points."""

    multiplier = 100 if yields_in_percentage_points else 10_000
    return (us_yield - china_yield) * multiplier


def latest_snapshot(data: pd.DataFrame) -> pd.Series:
    """Return the latest row for compact dashboard summary widgets."""

    if data.empty:
        raise ValueError("Cannot build a snapshot from an empty DataFrame.")

    return data.sort_values("date").iloc[-1]


def _random_walk(
    rng: np.random.Generator,
    *,
    start: float,
    n_obs: int,
    daily_vol: float,
) -> np.ndarray:
    """Build a simple sample-data path around a starting level."""

    shocks = rng.normal(0.0, daily_vol, n_obs)
    return start + np.cumsum(shocks)


def _rolling_zscore(series: pd.Series, window: int = 60) -> pd.Series:
    """Compute a rolling z-score for sample volatility monitoring."""

    mean = series.rolling(window, min_periods=10).mean()
    std = series.rolling(window, min_periods=10).std()
    return (series - mean) / std
