"""Version 2 BQuant template: FX vs 10Y yield differential dashboard.

This file is intentionally self-contained so it can be copied into a Bloomberg
BQuant notebook without relying on local project imports. It runs locally with
fake sample data and includes TODO sections for BQuant/BQL data retrieval.

How to use in BQuant:
1. Upload or paste this file into a BQuant notebook.
2. Confirm the Bloomberg tickers in the mapping dictionaries below.
3. Replace the TODO block in get_bquant_data() with BQL/Bloomberg data calls.
4. Keep the output DataFrame columns as date, fx, base_10y, quote_10y.

How to add a new pair:
1. Add it to PAIR_DEFINITIONS with base_ccy, quote_ccy, display_name, and
   fx_spot_ticker.
2. Add any missing currency yield ticker to CURRENCY_10Y_YIELD_TICKERS.
3. If the pair is an index like DXY, set is_index=True and provide custom logic
   in calculate_yield_differential_bps().
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable

import numpy as np
import pandas as pd
import plotly.graph_objects as go

try:
    import ipywidgets as widgets
    from IPython.display import clear_output, display

    HAS_WIDGETS = True
except ImportError:
    widgets = None
    clear_output = None
    display = None
    HAS_WIDGETS = False


# Keep fake data as the default so this notebook can run locally without any
# Bloomberg dependency. Set this to True only after implementing get_bquant_data.
USE_BQUANT_DATA = False

TIMEFRAME_TO_YEARS = {
    "1Y": 1,
    "2Y": 2,
    "3Y": 3,
    "5Y": 5,
    "10Y": 10,
}


@dataclass(frozen=True)
class PairDefinition:
    """All static metadata needed for one dashboard selection."""

    base_ccy: str
    quote_ccy: str
    display_name: str
    fx_spot_ticker: str
    is_index: bool = False


# TODO(BQuant/Bloomberg): Confirm each FX spot ticker in BQuant before using
# this in production. The structure is deliberately simple so more pairs can be
# added by appending another PairDefinition.
PAIR_DEFINITIONS = {
    "DXY": PairDefinition("USD", "DXY_PROXY", "DXY Index", "DXY Index", True),
    "EURUSD": PairDefinition("EUR", "USD", "EUR/USD", "EURUSD Curncy"),
    "USDJPY": PairDefinition("USD", "JPY", "USD/JPY", "USDJPY Curncy"),
    "GBPUSD": PairDefinition("GBP", "USD", "GBP/USD", "GBPUSD Curncy"),
    "AUDUSD": PairDefinition("AUD", "USD", "AUD/USD", "AUDUSD Curncy"),
    "NZDUSD": PairDefinition("NZD", "USD", "NZD/USD", "NZDUSD Curncy"),
    "USDCAD": PairDefinition("USD", "CAD", "USD/CAD", "USDCAD Curncy"),
    "USDSEK": PairDefinition("USD", "SEK", "USD/SEK", "USDSEK Curncy"),
    "USDNOK": PairDefinition("USD", "NOK", "USD/NOK", "USDNOK Curncy"),
    "USDCHF": PairDefinition("USD", "CHF", "USD/CHF", "USDCHF Curncy"),
    "USDCNY": PairDefinition("USD", "CNY", "USD/CNY", "USDCNY Curncy"),
    "USDCNH": PairDefinition("USD", "CNH", "USD/CNH", "USDCNH Curncy"),
    "USDHKD": PairDefinition("USD", "HKD", "USD/HKD", "USDHKD Curncy"),
    "USDKRW": PairDefinition("USD", "KRW", "USD/KRW", "USDKRW Curncy"),
    "USDTWD": PairDefinition("USD", "TWD", "USD/TWD", "USDTWD Curncy"),
    "USDSGD": PairDefinition("USD", "SGD", "USD/SGD", "USDSGD Curncy"),
    "USDMYR": PairDefinition("USD", "MYR", "USD/MYR", "USDMYR Curncy"),
    "USDIDR": PairDefinition("USD", "IDR", "USD/IDR", "USDIDR Curncy"),
    "USDINR": PairDefinition("USD", "INR", "USD/INR", "USDINR Curncy"),
    "USDMXN": PairDefinition("USD", "MXN", "USD/MXN", "USDMXN Curncy"),
    "USDBRL": PairDefinition("USD", "BRL", "USD/BRL", "USDBRL Curncy"),
    "USDSAR": PairDefinition("USD", "SAR", "USD/SAR", "USDSAR Curncy"),
    "USDAED": PairDefinition("USD", "AED", "USD/AED", "USDAED Curncy"),
}


FX_SPOT_TICKERS = {
    pair: definition.fx_spot_ticker for pair, definition in PAIR_DEFINITIONS.items()
}

DISPLAY_NAMES = {
    pair: definition.display_name for pair, definition in PAIR_DEFINITIONS.items()
}


# TODO(BQuant/Bloomberg): Confirm these 10Y government yield tickers and replace
# any proxies with your desk's preferred benchmark series.
CURRENCY_10Y_YIELD_TICKERS = {
    "USD": "GT10 Govt",
    "EUR": "GDBR10 Index",  # TODO: confirm EUR proxy, e.g. Germany 10Y.
    "JPY": "GJGB10 Index",  # TODO: confirm Japan 10Y benchmark ticker.
    "GBP": "GUKG10 Index",  # TODO: confirm UK gilt 10Y ticker.
    "AUD": "GACGB10 Index",  # TODO: confirm Australia 10Y ticker.
    "NZD": "GNZGB10 Index",  # TODO: confirm New Zealand 10Y ticker.
    "CAD": "GCAN10YR Index",  # TODO: confirm Canada 10Y ticker.
    "SEK": "GSGB10YR Index",  # TODO: confirm Sweden 10Y ticker.
    "NOK": "GNOR10YR Index",  # TODO: confirm Norway 10Y ticker.
    "CHF": "GSWISS10 Index",  # TODO: confirm Switzerland 10Y ticker.
    "CNY": "GTCNY10Y Govt",  # TODO: confirm onshore China 10Y ticker.
    "CNH": "GTCNY10Y Govt",  # TODO: confirm CNH proxy, often China 10Y.
    "HKD": "GHKGB10 Index",  # TODO: confirm Hong Kong 10Y ticker.
    "KRW": "GVSK10YR Index",  # TODO: confirm Korea 10Y ticker.
    "TWD": "GTWD10YR Index",  # TODO: confirm Taiwan 10Y ticker.
    "SGD": "GSGD10YR Index",  # TODO: confirm Singapore 10Y ticker.
    "MYR": "GMYR10YR Index",  # TODO: confirm Malaysia 10Y ticker.
    "IDR": "GIDN10YR Index",  # TODO: confirm Indonesia 10Y ticker.
    "INR": "GIND10YR Index",  # TODO: confirm India 10Y ticker.
    "MXN": "GMXN10YR Index",  # TODO: confirm Mexico 10Y ticker.
    "BRL": "GBRL10YR Index",  # TODO: confirm Brazil 10Y ticker.
    "SAR": "GSAB10YR Index",  # TODO: confirm Saudi 10Y ticker or proxy.
    "AED": "GUAE10YR Index",  # TODO: confirm UAE 10Y ticker or proxy.
}


BASE_10Y_YIELD_TICKERS = {
    pair: CURRENCY_10Y_YIELD_TICKERS.get(definition.base_ccy)
    for pair, definition in PAIR_DEFINITIONS.items()
}

QUOTE_10Y_YIELD_TICKERS = {
    pair: "DXY_WEIGHTED_DM_PROXY"
    if definition.is_index
    else CURRENCY_10Y_YIELD_TICKERS.get(definition.quote_ccy)
    for pair, definition in PAIR_DEFINITIONS.items()
}


# DXY is an index, not a normal currency pair. The differential below uses US
# 10Y minus a weighted developed-market 10Y proxy. TODO(BQuant/Bloomberg):
# confirm weights, benchmark tickers, and whether the desk prefers a different
# DXY rate basket approximation.
DXY_YIELD_PROXY_WEIGHTS = {
    "EUR": 0.576,
    "JPY": 0.136,
    "GBP": 0.119,
    "CAD": 0.091,
    "SEK": 0.042,
    "CHF": 0.036,
}


def validate_pair_mapping(pair: str) -> PairDefinition:
    """Validate that the selected pair has enough mapping data to chart."""

    if pair not in PAIR_DEFINITIONS:
        available = ", ".join(PAIR_DEFINITIONS)
        raise ValueError(f"Unknown pair '{pair}'. Available selections: {available}")

    definition = PAIR_DEFINITIONS[pair]
    if not definition.fx_spot_ticker:
        raise ValueError(f"Missing FX spot ticker for {pair}.")

    if definition.is_index:
        if "USD" not in CURRENCY_10Y_YIELD_TICKERS:
            raise ValueError("Missing USD 10Y yield ticker for DXY calculation.")
        missing = [
            ccy for ccy in DXY_YIELD_PROXY_WEIGHTS if ccy not in CURRENCY_10Y_YIELD_TICKERS
        ]
        if missing:
            raise ValueError(f"Missing DXY proxy yield tickers for: {', '.join(missing)}")
        return definition

    missing_yields = [
        ccy
        for ccy in (definition.base_ccy, definition.quote_ccy)
        if ccy not in CURRENCY_10Y_YIELD_TICKERS
    ]
    if missing_yields:
        raise ValueError(
            f"Missing 10Y yield ticker mapping for {pair}: {', '.join(missing_yields)}"
        )

    return definition


def get_window_dates(timeframe: str, end_date: date | None = None) -> tuple[date, date]:
    """Convert a timeframe label into start and end dates."""

    if timeframe not in TIMEFRAME_TO_YEARS:
        valid = ", ".join(TIMEFRAME_TO_YEARS)
        raise ValueError(f"Unknown timeframe '{timeframe}'. Use one of: {valid}")

    end_date = end_date or date.today()
    start_date = end_date - timedelta(days=365 * TIMEFRAME_TO_YEARS[timeframe])
    return start_date, end_date


def get_bquant_data(pair: str, start_date: date, end_date: date) -> pd.DataFrame:
    """Return raw FX and 10Y yield data for one selected pair.

    Required output columns:
    - date
    - fx
    - base_10y
    - quote_10y

    For normal pairs, yield differential is base currency 10Y minus quote
    currency 10Y. For example, EURUSD = EUR 10Y - US 10Y, while USDCNH =
    US 10Y - China 10Y.
    """

    definition = validate_pair_mapping(pair)

    if USE_BQUANT_DATA:
        # TODO(BQuant/BQL): Replace this block with actual BQuant data calls.
        # Suggested approach:
        # - Request FX_SPOT_TICKERS[pair] for the FX/index level.
        # - For normal pairs, request BASE_10Y_YIELD_TICKERS[pair] and
        #   QUOTE_10Y_YIELD_TICKERS[pair].
        # - For DXY, request USD 10Y plus each ticker in DXY_YIELD_PROXY_WEIGHTS.
        # - Return a DataFrame with date, fx, base_10y, quote_10y.
        #
        # Example pseudocode only:
        # import bql
        # bq = bql.Service()
        # response = bq.execute(...)
        # data = response_to_dataframe(response)
        #
        # Do not store credentials or private outputs in this notebook.
        raise NotImplementedError(
            "BQuant data retrieval is not implemented yet. "
            "Set USE_BQUANT_DATA=False or fill in get_bquant_data()."
        )

    return make_fake_data(pair, start_date, end_date, definition)


def make_fake_data(
    pair: str,
    start_date: date,
    end_date: date,
    definition: PairDefinition,
) -> pd.DataFrame:
    """Build deterministic fake data so the dashboard runs without Bloomberg."""

    dates = pd.bdate_range(start=start_date, end=end_date)
    if dates.empty:
        raise ValueError("No business dates available for the selected window.")

    rng = np.random.default_rng(_stable_seed(pair))
    n_obs = len(dates)
    fx = _fake_fx_path(pair, rng, n_obs)

    if definition.is_index:
        base_10y = _fake_yield_path("USD", rng, n_obs)
        dxy_proxy = np.zeros(n_obs)
        for ccy, weight in DXY_YIELD_PROXY_WEIGHTS.items():
            dxy_proxy += weight * _fake_yield_path(ccy, rng, n_obs)
        quote_10y = dxy_proxy
    else:
        base_10y = _fake_yield_path(definition.base_ccy, rng, n_obs)
        quote_10y = _fake_yield_path(definition.quote_ccy, rng, n_obs)

    data = pd.DataFrame(
        {
            "date": dates,
            "fx": fx,
            "base_10y": base_10y,
            "quote_10y": quote_10y,
        }
    )

    # Add a few deterministic gaps to test forward-fill and alignment behavior.
    if n_obs > 30:
        data.loc[data.index[10::47], "fx"] = np.nan
        data.loc[data.index[20::61], "base_10y"] = np.nan
        data.loc[data.index[30::67], "quote_10y"] = np.nan

    return data


def prepare_dashboard_data(pair: str, raw_data: pd.DataFrame) -> pd.DataFrame:
    """Clean, align, forward-fill, and calculate the yield differential."""

    required = {"date", "fx", "base_10y", "quote_10y"}
    missing = required.difference(raw_data.columns)
    if missing:
        raise ValueError(f"Data for {pair} is missing columns: {', '.join(sorted(missing))}")

    data = raw_data.loc[:, ["date", "fx", "base_10y", "quote_10y"]].copy()
    data["date"] = pd.to_datetime(data["date"])
    data = data.sort_values("date").drop_duplicates("date")
    data = data.set_index("date").ffill().dropna(how="any").reset_index()

    if data.empty:
        raise ValueError(f"No usable data remains for {pair} after alignment and fill.")

    data["yield_diff_bps"] = calculate_yield_differential_bps(pair, data)
    return data


def calculate_yield_differential_bps(pair: str, data: pd.DataFrame) -> pd.Series:
    """Calculate 10Y yield differential in basis points.

    The input yields are assumed to be percentage-point yields, e.g. 4.25 for
    4.25 percent. Therefore, percentage-point spread is multiplied by 100 to
    convert to basis points.
    """

    validate_pair_mapping(pair)
    return (data["base_10y"] - data["quote_10y"]) * 100


def get_yield_definition_label(pair: str) -> str:
    """Return readable text for the selected pair's yield differential."""

    definition = validate_pair_mapping(pair)
    if definition.is_index:
        proxy = " + ".join(
            f"{weight:.1%} {ccy}" for ccy, weight in DXY_YIELD_PROXY_WEIGHTS.items()
        )
        return f"US 10Y - weighted DM 10Y proxy ({proxy})"

    return f"{definition.base_ccy} 10Y - {definition.quote_ccy} 10Y"


def build_figure(pair: str, timeframe: str) -> go.Figure:
    """Create the Plotly chart for one pair and timeframe."""

    start_date, end_date = get_window_dates(timeframe)
    raw_data = get_bquant_data(pair, start_date, end_date)
    data = prepare_dashboard_data(pair, raw_data)
    definition = validate_pair_mapping(pair)
    yield_label = get_yield_definition_label(pair)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=data["date"],
            y=data["fx"],
            name=f"{definition.display_name} spot/index",
            mode="lines",
            line={"color": "#1f77b4", "width": 2},
            yaxis="y",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=data["date"],
            y=data["yield_diff_bps"],
            name=f"{yield_label}, bps",
            mode="lines",
            line={"color": "#d62728", "width": 2},
            yaxis="y2",
        )
    )

    fig.update_layout(
        title={
            "text": (
                f"{definition.display_name}: FX vs 10Y Yield Differential"
                f"<br><sup>{yield_label}</sup>"
            ),
            "x": 0.01,
            "xanchor": "left",
        },
        xaxis={"title": "Date"},
        yaxis={"title": "FX spot or index level", "showgrid": True},
        yaxis2={
            "title": "10Y yield differential (bps)",
            "overlaying": "y",
            "side": "right",
            "showgrid": False,
        },
        legend={"orientation": "h", "y": -0.18},
        hovermode="x unified",
        template="plotly_white",
        height=620,
        margin={"l": 70, "r": 80, "t": 90, "b": 90},
    )
    return fig


def show_dashboard(default_pair: str = "USDCNH", default_timeframe: str = "3Y"):
    """Display the interactive dashboard in BQuant/Jupyter."""

    validate_pair_mapping(default_pair)
    if default_timeframe not in TIMEFRAME_TO_YEARS:
        raise ValueError(f"Unknown default timeframe: {default_timeframe}")

    pair_options = [(DISPLAY_NAMES[pair], pair) for pair in PAIR_DEFINITIONS]

    if not HAS_WIDGETS:
        print("ipywidgets is not installed. Showing a static default chart instead.")
        fig = build_figure(default_pair, default_timeframe)
        fig.show()
        return fig

    pair_dropdown = widgets.Dropdown(
        options=pair_options,
        value=default_pair,
        description="Pair",
        layout=widgets.Layout(width="320px"),
    )
    timeframe_dropdown = widgets.Dropdown(
        options=list(TIMEFRAME_TO_YEARS),
        value=default_timeframe,
        description="Window",
        layout=widgets.Layout(width="180px"),
    )
    output = widgets.Output()

    def refresh_chart(*_):
        with output:
            clear_output(wait=True)
            try:
                fig = build_figure(pair_dropdown.value, timeframe_dropdown.value)
                fig.show()
            except Exception as exc:
                print(f"Could not build dashboard: {exc}")

    pair_dropdown.observe(refresh_chart, names="value")
    timeframe_dropdown.observe(refresh_chart, names="value")

    controls = widgets.HBox([pair_dropdown, timeframe_dropdown])
    dashboard = widgets.VBox([controls, output])
    display(dashboard)
    refresh_chart()
    return dashboard


def _fake_fx_path(pair: str, rng: np.random.Generator, n_obs: int) -> np.ndarray:
    """Create a pair-specific sample FX path."""

    start_levels = {
        "DXY": 104.0,
        "EURUSD": 1.08,
        "USDJPY": 155.0,
        "GBPUSD": 1.27,
        "AUDUSD": 0.66,
        "NZDUSD": 0.61,
        "USDCAD": 1.36,
        "USDSEK": 10.5,
        "USDNOK": 10.7,
        "USDCHF": 0.90,
        "USDCNY": 7.24,
        "USDCNH": 7.26,
        "USDHKD": 7.82,
        "USDKRW": 1360.0,
        "USDTWD": 32.3,
        "USDSGD": 1.35,
        "USDMYR": 4.70,
        "USDIDR": 16200.0,
        "USDINR": 83.4,
        "USDMXN": 18.2,
        "USDBRL": 5.25,
        "USDSAR": 3.75,
        "USDAED": 3.67,
    }
    start = start_levels.get(pair, 1.0)
    daily_vol = max(abs(start) * 0.0025, 0.0005)
    shocks = rng.normal(0.0, daily_vol, n_obs)
    return start + np.cumsum(shocks)


def _fake_yield_path(ccy: str, rng: np.random.Generator, n_obs: int) -> np.ndarray:
    """Create a currency-specific sample 10Y yield path in percentage points."""

    start_yields = {
        "USD": 4.25,
        "EUR": 2.45,
        "JPY": 0.95,
        "GBP": 4.05,
        "AUD": 4.30,
        "NZD": 4.65,
        "CAD": 3.45,
        "SEK": 2.30,
        "NOK": 3.70,
        "CHF": 0.85,
        "CNY": 2.25,
        "CNH": 2.25,
        "HKD": 3.65,
        "KRW": 3.35,
        "TWD": 1.45,
        "SGD": 3.05,
        "MYR": 3.85,
        "IDR": 6.85,
        "INR": 7.05,
        "MXN": 9.30,
        "BRL": 11.40,
        "SAR": 4.85,
        "AED": 4.65,
    }
    start = start_yields.get(ccy, 3.0)
    shocks = rng.normal(0.0, 0.018, n_obs)
    return np.maximum(start + np.cumsum(shocks), 0.0)


def _stable_seed(text: str) -> int:
    """Generate a deterministic seed without depending on Python hash randomization."""

    return sum((idx + 1) * ord(char) for idx, char in enumerate(text)) % 2**32


def _print_mapping_summary(pairs: Iterable[str]) -> None:
    """Small local helper for checking selected ticker mappings."""

    rows = []
    for pair in pairs:
        definition = validate_pair_mapping(pair)
        rows.append(
            {
                "pair": pair,
                "display": definition.display_name,
                "fx_ticker": FX_SPOT_TICKERS[pair],
                "base_10y": BASE_10Y_YIELD_TICKERS.get(pair),
                "quote_10y": "DXY weighted proxy"
                if definition.is_index
                else QUOTE_10Y_YIELD_TICKERS.get(pair),
            }
        )
    print(pd.DataFrame(rows).to_string(index=False))


# In BQuant/Jupyter, this displays the dropdowns and one Plotly chart. When run
# as a plain Python script, it will still build the default chart using fake data.
dashboard = show_dashboard(default_pair="USDCNH", default_timeframe="3Y")
