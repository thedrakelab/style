"""Gallery 7: the globe map of example 3, from data on an unstructured (MPAS-like) mesh.

The same sea surface temperature, seen from the same camera, but held in hexagonal cells. Each
cell is drawn as a polygon of its corners (MPAS's verticesOnCell). Only cells on the near side of
the globe are drawn, with corners past the horizon moved onto it.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" cartopy
    python 07_unstructured_globe_map.py     # the first run downloads Natural Earth coastlines
"""
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

import ocdstyle
from mpas_like_mesh import mpas_like_mesh

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"

CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# --- Mesh and data --------------------------------------------------------------------------------
mesh = mpas_like_mesh(level=5)  # ~240-km cells; with real output, read these from the mesh file
lam, phi = mesh["lonCell"], mesh["latCell"]
# Synthetic sea surface temperature at the cell centers (same formula as 03_globe_map.py)
sst = 29 * np.cos(phi) ** 2 - 1 + 1.2 * np.sin(3 * lam) * np.cos(phi) + 0.6 * np.sin(8 * lam) * np.sin(6 * phi)


def unit(lon, lat):
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)


# --- Cells on the near side, as polygons in the map projection ------------------------------------
camera = unit(np.deg2rad(CAMERA_LON), np.deg2rad(CAMERA_LAT))
near = np.flatnonzero(unit(lam, phi) @ camera > 0)
corners = unit(mesh["lonVertex"], mesh["latVertex"])
height = corners @ camera
hidden = height < 1e-4  # corners past the horizon go onto it (just inside)
corners[hidden] = corners[hidden] - (height[hidden, None] - 1e-4) * camera
corners /= np.linalg.norm(corners, axis=1, keepdims=True)
lonV, latV = np.rad2deg(np.arctan2(corners[:, 1], corners[:, 0])), np.rad2deg(np.arcsin(corners[:, 2]))

proj = ccrs.Orthographic(central_longitude=CAMERA_LON, central_latitude=CAMERA_LAT)
xy = proj.transform_points(ccrs.Geodetic(), lonV, latV)[:, :2]
polygons = [xy[mesh["verticesOnCell"][i, :mesh["nEdgesOnCell"][i]]] for i in near]

# --- Plot (as in 03_globe_map.py) -----------------------------------------------------------------
fig = plt.figure(figsize=(3.74, 3.4))
ax = fig.add_subplot(projection=proj)
pc = PolyCollection(polygons, array=sst[near], cmap="RdYlBu_r", clim=(-2, 30), edgecolors="face",
                    linewidths=0.1, rasterized=True)
ax.add_collection(pc)
ax.add_feature(cfeature.LAND, facecolor=C["bg_soft"], zorder=2)
ax.add_feature(cfeature.COASTLINE, edgecolor=C["ink"], linewidth=0.4, zorder=3)
ax.gridlines(color=C["muted"], linewidth=0.3, alpha=0.6, xlocs=range(-180, 181, 30), ylocs=range(-60, 61, 30))
ax.set_global()
ax.spines["geo"].set_edgecolor(C["muted"])
fig.colorbar(pc, ax=ax, shrink=0.8, pad=0.04, label="SST [°C]")
ax.set_title(f"Camera over {abs(CAMERA_LON):.0f}°W, {CAMERA_LAT:.0f}°N · {mesh['lonCell'].size} cells")
fig.savefig(OUT / "python_07_unstructured_globe_map.png")
