"""A lat/lon field drawn on the globe, seen from a chosen camera position.

An orthographic projection is the view of a sphere from far away, so the camera is set by the
longitude and latitude it looks down on.

Your own data: replace the Data section, e.g.
    ds = xr.open_dataset("sst.nc"); lon, lat, sst = ds.lon, ds.lat, ds.sst    # sst[lat, lon]

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" cartopy
    python globe_map.py      # the first run downloads Natural Earth coastlines
"""
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import numpy as np

import ocdstyle
import synthetic_data

ocdstyle.use("paper")
C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images" / "python"

CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# --- Data (synthetic; replace with your own) --------------------------------------------------------
lon = np.linspace(-180, 180, 361)
lat = np.linspace(-90, 90, 181)
sst = synthetic_data.sea_surface_temperature(*np.meshgrid(lon, lat))  # °C, shape (lat, lon)

# --- Figure ---------------------------------------------------------------------------------------------
proj = ccrs.Orthographic(central_longitude=CAMERA_LON, central_latitude=CAMERA_LAT)
fig = plt.figure(figsize=(3.74, 3.4))
ax = fig.add_subplot(projection=proj)
pc = ax.pcolormesh(lon, lat, sst, transform=ccrs.PlateCarree(), cmap="RdYlBu_r", vmin=-2, vmax=30,
                   rasterized=True)
ax.add_feature(cfeature.LAND, facecolor=C["bg_soft"], zorder=2)
ax.add_feature(cfeature.COASTLINE, edgecolor=C["ink"], linewidth=0.4, zorder=3)
ax.gridlines(color=C["muted"], linewidth=0.3, alpha=0.6, xlocs=range(-180, 181, 30), ylocs=range(-60, 61, 30))
ax.set_global()
ax.spines["geo"].set_edgecolor(C["muted"])
fig.colorbar(pc, ax=ax, shrink=0.8, pad=0.04, label="SST [°C]")
ax.set_title(f"Camera over {abs(CAMERA_LON):.0f}°W, {CAMERA_LAT:.0f}°N")
fig.savefig(OUT / "globe_map.png")
