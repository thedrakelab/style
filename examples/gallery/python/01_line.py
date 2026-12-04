"""Gallery 1: a line plot of 1D data (a time series), in the lab's matplotlib style.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style"
    python 01_line.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import ocdstyle

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"

# Synthetic monthly sea surface temperature anomaly: trend + seasonal cycle + slow oscillation
t = np.arange(1980, 2025, 1 / 12)
sst = 0.02 * (t - 1980) + 0.3 * np.sin(2 * np.pi * t) + 0.12 * np.sin(2 * np.pi * t / 3.7) - 0.4
annual = np.convolve(sst, np.ones(12) / 12, mode="same")
annual[:6] = annual[-6:] = np.nan  # drop the edges, where the window is incomplete
fit = np.polyfit(t, sst, 1)

fig, ax = plt.subplots(figsize=ocdstyle.FIGSIZES["agu_single_column"])
ax.plot(t, sst, color=C["muted"], lw=0.5, label="monthly")
ax.plot(t, annual, color=C["warm"], label="12-month mean")
ax.plot(t, np.polyval(fit, t), color=C["ink"], lw=0.8, ls="--", label="linear trend")
ax.axhline(0, color=C["line"], lw=0.8, zorder=0)
ax.text(1982, 0.75, rf"$\mathrm{{d}}(\Delta T)/\mathrm{{d}}t \approx {10 * fit[0]:.1f}$ K decade$^{{-1}}$",
        color=C["ink"])
ax.set(xlabel="Year", ylabel=r"SST anomaly $\Delta T$ [K]", xlim=(1980, 2025))
ax.legend(loc="lower right")
fig.savefig(OUT / "python_01_line.png")
