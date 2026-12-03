"""Gallery 2: a heatmap of 2D data (a latitude-depth section) with labeled contours.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style"
    python 02_heatmap.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import ocdstyle

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"

# Synthetic zonal-mean potential temperature: warm thermocline bowl over cold abyssal water
lat = np.linspace(-70, 70, 141)
z = np.linspace(-5000, 0, 101)
LAT, Z = np.meshgrid(lat, z)
theta = 1 + 25 * np.cos(np.deg2rad(LAT)) ** 2 * np.exp(Z / (600 + 400 * np.cos(np.deg2rad(2 * LAT)) ** 2))

fig, ax = plt.subplots(figsize=ocdstyle.FIGSIZES["agu_double_column"])
pc = ax.pcolormesh(lat, z / 1000, theta, shading="auto", vmin=0, vmax=26)
cs = ax.contour(lat, z / 1000, theta, levels=[2, 4, 8, 12, 16, 20], colors="white", linewidths=0.6)
ax.clabel(cs, fmt="%d", fontsize=7)
fig.colorbar(pc, ax=ax, label=r"Potential temperature $\theta$ [°C]", extend="max")
ax.set(xlabel="Latitude [°N]", ylabel=r"Depth $z$ [km]")
ax.set_xticks(np.arange(-60, 61, 30))
fig.savefig(OUT / "python_02_heatmap.png")
