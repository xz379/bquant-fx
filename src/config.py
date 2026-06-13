"""Configuration for the local BQuant FX monitoring project.

Keep this file free of Bloomberg API imports. The constants here are safe to
copy into BQuant notebooks and can be used by local sample-data workflows.
"""

from __future__ import annotations

from dataclasses import dataclass


DEFAULT_LOOKBACK_DAYS = 180
DEFAULT_BASE_CURRENCY = "USD"
DEFAULT_CN_CURRENCY = "CNH"


FX_TICKERS = {
    "usdcnh_spot": "USDCNH Curncy",
    "usdcny_spot": "USDCNY Curncy",
    "usdcny_fixing": "USDCNYFIX Index",
    "cfets_basket": "CFETS RMB Index",
    "usdcnh_1m_forward": "USDCNH1M Curncy",
    "usdcnh_3m_forward": "USDCNH3M Curncy",
    "usdcnh_6m_forward": "USDCNH6M Curncy",
    "usdcnh_1m_vol": "USDCNHV1M Curncy",
    "usdcnh_3m_vol": "USDCNHV3M Curncy",
}


CHINA_INDICATOR_TICKERS = {
    "china_10y": "GTCNY10Y Govt",
    "us_10y": "GT10 Govt",
    "csi300": "SHSZ300 Index",
    "hsi": "HSI Index",
    "cnh_hibor_1m": "CNHI1M Index",
    "cnh_hibor_3m": "CNHI3M Index",
}


FORWARD_TENORS = ("1m", "3m", "6m")
VOL_TENORS = ("1m", "3m")


@dataclass(frozen=True)
class MonitorSettings:
    """Small settings object for notebook and script entry points."""

    lookback_days: int = DEFAULT_LOOKBACK_DAYS
    base_currency: str = DEFAULT_BASE_CURRENCY
    cn_currency: str = DEFAULT_CN_CURRENCY
    title: str = "China FX Monitor"
