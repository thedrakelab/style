"""A field on an unstructured (MPAS) mesh drawn on the globe, from a chosen camera position.

Each cell is drawn as a polygon of its corners (MPAS's verticesOnCell). Only cells on the near
side of the globe are drawn, with corners past the horizon moved onto it. The data are sea surface
temperature on E3SM's low-resolution oQU240 MPAS-Ocean mesh.

Your own data: point the Data section at your own MPAS-Ocean output, e.g.
    ds = xr.open_dataset("output.nc").isel(Time=0)
    sst = ds.temperature.isel(nVertLevels=0).values
    (the mesh variables are in the output file, or in the mesh file named in its attributes)

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" cartopy xarray netCDF4
    python ../data/download_e3sm.py       # once
    python globe_map_unstructured.py      # the first run downloads Natural Earth coastlines
"""
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import numpy as np
import xarray as xr
from matplotlib.collections import PolyCollection

import ocdstyle

ocdstyle.use("paper")
C = ocdstyle.COLORS
DATA = Path(__file__).resolve().parents[1] / "data"
OUT = Path(__file__).resolve().parents[1] / "images" / "python"

CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# --- Data: E3SM's oQU240 ocean mesh and its SST (from ../data/download_e3sm.py) ----------------------
ds = xr.open_dataset(DATA / "e3sm_oQU240_ocean.nc")
mesh = {v: ds[v].values for v in ("lonCell", "latCell", "lonVertex", "latVertex", "nEdgesOnCell", "verticesOnCell")}
mesh["verticesOnCell"] = mesh["verticesOnCell"] - 1  # MPAS counts from 1, Python from 0
sst = ds.sst.values  # °C, one value per cell


# --- Cells on the near side, as polygons in the map projection ------------------------------------------
def near_side_cells(mesh, proj, lon0, lat0):
    """Indices of the cells facing a camera over (lon0, lat0) [°], and their corners in `proj` coordinates."""
    def unit(lon, lat):  # radians
        return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)
    camera = unit(np.deg2rad(lon0), np.deg2rad(lat0))
    near = np.flatnonzero(unit(mesh["lonCell"], mesh["latCell"]) @ camera > 0)
    corners = unit(mesh["lonVertex"], mesh["latVertex"])
    height = corners @ camera
    hidden = height < 1e-4  # corners past the horizon go onto it (just inside)
    corners[hidden] -= (height[hidden, None] - 1e-4) * camera
    corners /= np.linalg.norm(corners, axis=1, keepdims=True)
    lon, lat = np.rad2deg(np.arctan2(corners[:, 1], corners[:, 0])), np.rad2deg(np.arcsin(corners[:, 2]))
    xy = proj.transform_points(ccrs.Geodetic(), lon, lat)[:, :2]
    return near, [xy[mesh["verticesOnCell"][i, :mesh["nEdgesOnCell"][i]]] for i in near]


proj = ccrs.Orthographic(central_longitude=CAMERA_LON, central_latitude=CAMERA_LAT)
near, polygons = near_side_cells(mesh, proj, CAMERA_LON, CAMERA_LAT)

# --- Figure (as in globe_map.py) ------------------------------------------------------------------------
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
ax.set_title(f"E3SM oQU240 · camera over {abs(CAMERA_LON):.0f}°W, {CAMERA_LAT:.0f}°N · {sst.size:,} cells")
fig.savefig(OUT / "globe_map_unstructured.png")
