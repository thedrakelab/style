"""Heatmap of 2D data: a latitude-depth section with labeled contours.

Your own data: replace the Data section, e.g.
    ds = xr.open_dataset("section.nc"); lat, z, theta = ds.lat, ds.z, ds.theta    # theta[z, lat]

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style"
    python heatmap.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import ocdstyle
import synthetic_data

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images" / "python"

# --- Data (synthetic; replace with your own) --------------------------------------------------------
lat = np.linspace(-70, 70, 141)  # °N
z = np.linspace(-5000, 0, 101)   # m
LAT, Z = np.meshgrid(lat, z)
theta = synthetic_data.potential_temperature(LAT, Z)  # °C, shape (z, lat)

# --- Figure ---------------------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=ocdstyle.FIGSIZES["agu_double_column"])
pc = ax.pcolormesh(lat, z / 1000, theta, shading="auto", vmin=0, vmax=26)
cs = ax.contour(lat, z / 1000, theta, levels=[2, 4, 8, 12, 16, 20], colors="white", linewidths=0.6)
ax.clabel(cs, fmt="%d", fontsize=7)
fig.colorbar(pc, ax=ax, label=r"Potential temperature $\theta$ [°C]", extend="max")
ax.set(xlabel="Latitude [°N]", ylabel=r"Depth $z$ [km]")
ax.set_xticks(np.arange(-60, 61, 30))
fig.savefig(OUT / "heatmap.png")
