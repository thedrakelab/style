"""A lat/lon field drawn on the globe, seen from a chosen camera position.

An orthographic projection is the view of a sphere from far away, so the camera is set by the
longitude and latitude it looks down on. The data are GFDL-ESM4's sea surface temperature on its
1° x 1° regridded ocean grid.

Your own data: point the Data section at your own file; any lon/lat grid works, e.g.
    ds = xr.open_dataset("sst.nc"); lon, lat, sst = ds.lon, ds.lat, ds.sst    # sst[lat, lon]

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" cartopy xarray netCDF4
    python ../data/download_gfdl_esm4.py   # once
    python globe_map.py                    # the first run downloads Natural Earth coastlines
"""
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import xarray as xr

import ocdstyle

ocdstyle.use("paper")
C = ocdstyle.COLORS
DATA = Path(__file__).resolve().parents[1] / "data"
OUT = Path(__file__).resolve().parents[1] / "images" / "python"

CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# --- Data: GFDL-ESM4 SST, 2014 mean (from ../data/download_gfdl_esm4.py) -------------------------------
ds = xr.open_dataset(DATA / "gfdl_esm4_sst.nc")
lon, lat, sst = ds.lon, ds.lat, ds.tos  # °C, shape (lat, lon), NaN over land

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
ax.set_title(f"GFDL-ESM4, 2014 · camera over {abs(CAMERA_LON):.0f}°W, {CAMERA_LAT:.0f}°N")
fig.savefig(OUT / "globe_map.png")
