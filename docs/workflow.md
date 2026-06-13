# BQuant FX Monitoring Workflow

This project is designed for local development on a Mac, then copy/upload into
Bloomberg BQuant for data-call debugging.

## Project Layout

- `src/config.py`: ticker names, monitor settings, and static configuration.
- `src/fx_data.py`: data loading, sample data, and calculated fields.
- `src/fx_charts.py`: pandas plus matplotlib chart functions.
- `src/fx_monitor.py`: orchestration functions for notebooks or scripts.
- `notebooks/01_fx_monitor_template.py`: paste-friendly BQuant notebook starter.

## Local Development

Run the monitor locally with synthetic data only:

```bash
PYTHONPATH=src python3 src/fx_monitor.py
```

The local workflow does not require Bloomberg APIs. The generated series are
sample data for testing chart wiring, function signatures, and notebook flow.

## BQuant Integration

1. Upload or paste the `src` files into your BQuant project.
2. Open `notebooks/01_fx_monitor_template.py`.
3. Adjust `SRC_PATH` if BQuant stores the source files in a different folder.
4. Replace the TODO block in `src/fx_data.py::load_fx_monitor_data` with BQL or
   Bloomberg data calls.
5. Keep the returned DataFrame schema stable so the chart functions continue to
   work without edits.

## Expected Data Columns

The dashboard expects a DataFrame with at least these columns:

- `date`
- `usdcnh`
- `usdcny_fixing`
- `cfets_basket`
- `usdcnh_1m_forward`
- `usdcnh_3m_forward`
- `usdcnh_6m_forward`
- `implied_yield_1m`
- `implied_yield_3m`
- `usdcnh_1m_vol`
- `usdcnh_3m_vol`
- `china_10y`
- `us_10y`
- `cnh_hibor_1m`
- `cnh_hibor_3m`
- `csi300`
- `hsi`

Calculated fields such as `us_china_10y_spread_bps`, `fixing_gap`,
`forward_points_1m`, and volatility z-scores can be produced locally or inside
BQuant, as long as they are present before charting.

## BQuant TODO Areas

- Insert BQL calls for spot, fixing, CFETS basket, forwards, implied yields,
  vols, rates, equities, and CNH funding indicators in `fx_data.py`.
- Add notebook widgets or scenario selectors in `01_fx_monitor_template.py`.
- Add alert rules in `fx_monitor.py` after the core dashboard is stable.

## Version 2: FX vs 10Y Yield Differential Dashboard

`notebooks/01_fx_monitor_template.py` is now a self-contained BQuant/Jupyter
template for an interactive Plotly dashboard. It does not import local `src`
modules, includes fake sample data by default, and centralizes ticker mappings
inside the notebook so it can be copied directly into BQuant.

The dashboard compares one selected FX pair or DXY against a 10Y government
bond yield differential. For normal pairs, the differential is base currency
10Y yield minus quote currency 10Y yield, converted to basis points. For DXY,
the differential is US 10Y minus a weighted developed-market 10Y proxy; this is
an approximation and should be confirmed before production use.

Before using live data, confirm the Bloomberg tickers in the mapping
dictionaries and replace the TODO block in `get_bquant_data()` with BQL or
Bloomberg data retrieval that returns `date`, `fx`, `base_10y`, and `quote_10y`.
