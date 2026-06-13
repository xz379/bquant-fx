"""BQuant notebook template for the local China FX monitor.

Copy this file into a BQuant notebook cell or upload the project files and add
the local src path to sys.path. The code runs locally with synthetic data until
the TODO data calls in fx_data.py are replaced.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt


# For local development, point Python at ../src. In BQuant, adjust this path to
# wherever the uploaded project files live in the notebook environment.
PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
SRC_PATH = PROJECT_ROOT / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from config import MonitorSettings
from fx_monitor import format_snapshot, run_fx_monitor


# TODO(BQuant/BQL): After replacing load_fx_monitor_data() in fx_data.py, use
# BQuant notebook parameters here for lookback dates, tickers, and scenarios.
settings = MonitorSettings(lookback_days=180)

data, snapshot, figures = run_fx_monitor(settings)
summary = format_snapshot(snapshot)

print(summary.to_string(index=False))

# In BQuant notebooks, figures display naturally as the last expression in a
# cell. This loop makes the script version explicit.
for fig, _, _ in figures.values():
    plt.show()
