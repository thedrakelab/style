"""Gallery 6: the heatmap of example 2, from data on an unstructured (MPAS-like) mesh.

The same latitude-depth section of potential temperature, but the model holds it in hexagonal
cells (unstructured in the horizontal) with ordinary layers (structured in the vertical). The
section runs down a meridian and takes each value from the cell the meridian passes through, so
the columns have the uneven widths of the cells it crosses. The vertical stays structured, so
pcolormesh and contour work as in example 2.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style"
    python 06_unstructured_heatmap.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import ocdstyle
from mpas_like_mesh import mpas_like_mesh

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"

SECTION_LON = -30.0  # the meridian of the section [°]

# --- Mesh and data: cells in the horizontal, layers in the vertical -----------------------------
mesh = mpas_like_mesh(level=5)  # ~240-km cells; with real output, read these from the mesh file
latCell = mesh["latCell"]
nVertLevels = 50
zEdge = np.linspace(-5000, 0, nVertLevels + 1)[::-1]  # layer interfaces [m], top down
zMid = 0.5 * (zEdge[:-1] + zEdge[1:])
# Synthetic potential temperature (same formula as 02_heatmap.py), at each cell center and layer
LAT, Z = np.meshgrid(np.rad2deg(latCell), zMid, indexing="ij")
theta = 1 + 25 * np.cos(np.deg2rad(LAT)) ** 2 * np.exp(Z / (600 + 400 * np.cos(np.deg2rad(2 * LAT)) ** 2))

# --- The section: the cells the meridian passes through -------------------------------------------
# A point lies in the cell whose center is nearest, so walk down the meridian and note each change.
lat = np.linspace(-70, 70, 2801)
lon0 = np.deg2rad(SECTION_LON)
p = np.column_stack([np.cos(np.deg2rad(lat)) * np.cos(lon0), np.cos(np.deg2rad(lat)) * np.sin(lon0), np.sin(np.deg2rad(lat))])
centers = np.column_stack([np.cos(latCell) * np.cos(mesh["lonCell"]), np.cos(latCell) * np.sin(mesh["lonCell"]), np.sin(latCell)])
cell = np.argmax(p @ centers.T, axis=1)
new = np.flatnonzero(np.diff(cell)) + 1
cells = cell[np.concatenate([[0], new])]                            # cells along the section, south to north
latEdge = np.concatenate([[lat[0]], 0.5 * (lat[new - 1] + lat[new]), [lat[-1]]])  # where it crosses cell edges
latMid = 0.5 * (latEdge[:-1] + latEdge[1:])
section = theta[cells].T  # (nVertLevels, cells along the section)

# --- Plot (as in 02_heatmap.py) -------------------------------------------------------------------
fig, ax = plt.subplots(figsize=ocdstyle.FIGSIZES["agu_double_column"])
pc = ax.pcolormesh(latEdge, zEdge / 1000, section, vmin=0, vmax=26)
cs = ax.contour(latMid, zMid / 1000, section, levels=[2, 4, 8, 12, 16, 20], colors="white", linewidths=0.6)
ax.clabel(cs, fmt="%d", fontsize=7)
fig.colorbar(pc, ax=ax, label=r"Potential temperature $\theta$ [°C]", extend="max")
ax.set(xlabel="Latitude [°N]", ylabel=r"Depth $z$ [km]",
       title=f"Along {abs(SECTION_LON):.0f}°W, through {len(cells)} cells × {nVertLevels} layers")
ax.set_xticks(np.arange(-60, 61, 30))
fig.savefig(OUT / "python_06_unstructured_heatmap.png")
