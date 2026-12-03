"""Gallery 6: 2D data on an unstructured (MPAS-like) mesh, drawn as cells and as contours.

Ocean models like MPAS-Ocean store each value at the center of a polygonal cell. Panel (a) draws
the cells themselves, which is the honest picture of what the model holds. Panel (b) contours the
same values on the triangles that join neighboring cell centers (MPAS's `cellsOnVertex`), which
is smoother and lets you label isolines.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style"
    python 06_unstructured_map.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.colors import BoundaryNorm, Normalize
from matplotlib.tri import Triangulation

import ocdstyle
from mpas_like_mesh import mpas_like_mesh

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"

LON_RANGE, LAT_RANGE = (-80, 0), (0, 60)  # the region to plot [°]

# --- Mesh and data ------------------------------------------------------------------------------
mesh = mpas_like_mesh(level=5)  # ~240-km cells; with real output, read these from the mesh file
lonCell = np.rad2deg(mesh["lonCell"])
lonCell = np.where(lonCell >= 180, lonCell - 360, lonCell)  # MPAS longitudes run 0-360°
latCell = np.rad2deg(mesh["latCell"])
lonVertex, latVertex = np.rad2deg(mesh["lonVertex"]), np.rad2deg(mesh["latVertex"])

# Synthetic sea surface temperature at the cell centers (same formula as 03_globe_map.py)
lam, phi = np.deg2rad(lonCell), np.deg2rad(latCell)
sst = 29 * np.cos(phi) ** 2 - 1 + 1.2 * np.sin(3 * lam) * np.cos(phi) + 0.6 * np.sin(8 * lam) * np.sin(6 * phi)

# Keep the cells near the region (a margin so edge cells aren't cut off)
pad = 5
near = ((lonCell > LON_RANGE[0] - pad) & (lonCell < LON_RANGE[1] + pad)
        & (latCell > LAT_RANGE[0] - pad) & (latCell < LAT_RANGE[1] + pad))
cells = np.flatnonzero(near)

# Each cell as a polygon of its corners. Corner longitudes are taken within 180° of the cell
# center, so cells that straddle the 0/360° seam don't stretch across the map.
polygons = []
for i in cells:
    v = mesh["verticesOnCell"][i, :mesh["nEdgesOnCell"][i]]
    lon = lonCell[i] + (lonVertex[v] - lonCell[i] + 180) % 360 - 180
    polygons.append(np.column_stack([lon, latVertex[v]]))

# Triangles whose three cell centers are all near the region
tri = mesh["cellsOnVertex"]
tri = tri[near[tri].all(axis=1)]
triangulation = Triangulation(lonCell, latCell, tri)

# --- Plot ---------------------------------------------------------------------------------------
levels = np.arange(-2, 31, 2)
fig, axs = plt.subplots(1, 2, figsize=(7.48, 3.3), sharey=True, layout="constrained")
cmap = plt.get_cmap("RdYlBu_r")

pc = PolyCollection(polygons, array=sst[cells], cmap=cmap, norm=Normalize(-2, 30),
                    edgecolors=(1, 1, 1, 0.5), linewidths=0.2)
axs[0].add_collection(pc)
axs[0].set_title("(a) Cells, as the model stores them", loc="left")

cf = axs[1].tricontourf(triangulation, sst, levels=levels, cmap=cmap, norm=BoundaryNorm(levels, cmap.N))
cs = axs[1].tricontour(triangulation, sst, levels=levels[::2], colors=C["ink"], linewidths=0.4)
labels = axs[1].clabel(cs, fmt="%d", fontsize=7)
for t in labels:  # drop labels that the axes edges would cut off
    x, y = t.get_position()
    if not (LON_RANGE[0] + 4 < x < LON_RANGE[1] - 4 and LAT_RANGE[0] + 3 < y < LAT_RANGE[1] - 3):
        t.remove()
axs[1].set_title("(b) Contoured on the cell-center triangles", loc="left")

for ax in axs:
    ax.set(xlim=LON_RANGE, ylim=LAT_RANGE, xlabel="Longitude [°E]", xticks=range(-80, 1, 20))
    ax.set_aspect(1 / np.cos(np.deg2rad(np.mean(LAT_RANGE))))  # true shape at the middle latitude
axs[0].set_ylabel("Latitude [°N]")
fig.colorbar(pc, ax=axs, label="SST [°C]", shrink=0.9, ticks=range(0, 31, 5))
fig.savefig(OUT / "python_06_unstructured_map.png")
