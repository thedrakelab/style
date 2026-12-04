"""Heatmap of 2D data on an unstructured mesh: a latitude-depth section through MPAS-like cells.

The model holds the data in hexagonal cells (unstructured in the horizontal) with ordinary layers
(structured in the vertical). The section runs down a meridian and takes each column from the
cell the meridian passes through, so the columns have the uneven widths of the cells it crosses.
After that the vertical is structured, so the plotting is the same as in heatmap.py.

Your own data: replace the Data section with MPAS output, e.g.
    ds = xr.open_dataset("output.nc").isel(Time=0)
    lonCell, latCell = ds.lonCell.values, ds.latCell.values                      # radians
    zEdge = np.concatenate([[0], -ds.refBottomDepth.values])                      # m
    theta = ds.temperature.values                                                 # (nCells, nVertLevels)

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style"
    python heatmap_unstructured.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import ocdstyle
import synthetic_data

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images" / "python"

SECTION_LON = -30.0  # the meridian of the section [°]

# --- Data (synthetic; replace with your own) --------------------------------------------------------
mesh = synthetic_data.mpas_mesh(level=5)  # ~240-km cells
lonCell, latCell = mesh["lonCell"], mesh["latCell"]
nVertLevels = 50
zEdge = np.linspace(0, -5000, nVertLevels + 1)  # layer interfaces [m], top down
zMid = 0.5 * (zEdge[:-1] + zEdge[1:])
theta = synthetic_data.potential_temperature(np.rad2deg(latCell)[:, None], zMid[None, :])  # (nCells, nVertLevels)


# --- The section: the cells the meridian passes through ----------------------------------------------
def cells_along_meridian(lonCell, latCell, lon, lat):
    """Cells crossed by the meridian `lon` [°] from lat[0] to lat[-1], and the latitudes of their edges.

    A point lies in the cell whose center is nearest, so walk along the meridian and note each change.
    """
    def unit(lon, lat):  # radians
        return np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    points = unit(np.full(lat.size, np.deg2rad(lon)), np.deg2rad(lat))
    cell = np.argmax(points @ unit(lonCell, latCell).T, axis=1)
    change = np.flatnonzero(np.diff(cell)) + 1
    cells = cell[np.concatenate([[0], change])]
    latEdge = np.concatenate([[lat[0]], 0.5 * (lat[change - 1] + lat[change]), [lat[-1]]])
    return cells, latEdge


cells, latEdge = cells_along_meridian(lonCell, latCell, SECTION_LON, np.linspace(-70, 70, 2801))
latMid = 0.5 * (latEdge[:-1] + latEdge[1:])
section = theta[cells].T  # (nVertLevels, cells along the section)

# --- Figure (as in heatmap.py) --------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=ocdstyle.FIGSIZES["agu_double_column"])
pc = ax.pcolormesh(latEdge, zEdge / 1000, section, vmin=0, vmax=26)
cs = ax.contour(latMid, zMid / 1000, section, levels=[2, 4, 8, 12, 16, 20], colors="white", linewidths=0.6)
ax.clabel(cs, fmt="%d", fontsize=7)
fig.colorbar(pc, ax=ax, label=r"Potential temperature $\theta$ [°C]", extend="max")
ax.set(xlabel="Latitude [°N]", ylabel=r"Depth $z$ [km]",
       title=f"Along {abs(SECTION_LON):.0f}°W, through {len(cells)} cells × {nVertLevels} layers")
ax.set_xticks(np.arange(-60, 61, 30))
fig.savefig(OUT / "heatmap_unstructured.png")
