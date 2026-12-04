"""A 3D surface in spherical coordinates: Earth's relief with vertical exaggeration.

Seafloor depth and ice-sheet height are a few km on a 6371-km sphere, so the radial direction is
exaggerated to make mid-ocean ridges, trenches and ice sheets visible. The data are GFDL-ESM4's
ocean depth and land surface height on a 1° x 1° grid. PyVista does the 3D rendering; set the
camera by the longitude and latitude it looks down on and its distance.

Your own data: point the Data section at your own file; any lon/lat grid works, e.g. ETOPO:
    ds = xr.open_dataset("etopo.nc"); h = ds.z / 1000    # km, shape (lat, lon)

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" pyvista xarray netCDF4
    python ../data/download_gfdl_esm4.py   # once
    python globe_relief_3d.py
"""
from pathlib import Path

import numpy as np
import pyvista as pv
import xarray as xr
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

import ocdstyle

C = ocdstyle.COLORS
DATA = Path(__file__).resolve().parents[1] / "data"
OUT = Path(__file__).resolve().parents[1] / "images" / "python"
ocdstyle.register_fonts()
FONT = font_manager.findfont("Source Sans 3")

R = 6371.0                 # km
VERTICAL_EXAGGERATION = 40
CAMERA_LON, CAMERA_LAT = -15.0, -35.0   # the point on Earth the camera looks down on [°]
CAMERA_DISTANCE = 4.6 * R              # from Earth's center [km]

# --- Data: GFDL-ESM4 ocean depth and land height (from ../data/download_gfdl_esm4.py) -------------------
ds = xr.open_dataset(DATA / "gfdl_esm4_relief.nc")
h = xr.where(ds.deptho > 0, -ds.deptho, ds.orog) / 1000  # km: the seafloor in the ocean, the surface on land
lon, lat, h = ds.lon.values, ds.lat.values, h.values.T    # h now has shape (lon, lat)

# --- Mesh: radius = R + exaggerated elevation -----------------------------------------------------------
# Close the surface: repeat the first longitude after the last, and add the poles (each the mean of
# the nearest row), so there is no seam or hole
lon = np.concatenate([lon, lon[:1] + 360])
h = np.concatenate([h, h[:1]])
lat = np.concatenate([[-90], lat, [90]])
h = np.column_stack([np.full(len(lon), h[:, 0].mean()), h, np.full(len(lon), h[:, -1].mean())])
LON, LAT = np.meshgrid(lon, lat, indexing="ij")
r = R + VERTICAL_EXAGGERATION * h
lam, phi = np.deg2rad(LON), np.deg2rad(LAT)
globe = pv.StructuredGrid(r * np.cos(phi) * np.cos(lam), r * np.cos(phi) * np.sin(lam), r * np.sin(phi))
globe["elevation"] = h.ravel(order="F")

# Ocean in the lab's blues, land in teal to gold, ice in white
VMIN, VMAX = -8.0, 4.0
f0 = -VMIN / (VMAX - VMIN)  # where sea level falls in the colormap
relief = LinearSegmentedColormap.from_list("relief", [
    (0.00, C["id_navy"]), (0.35, C["id_teal_deep"]), (0.55, C["cold"]), (f0 - 0.002, C["id_teal_light"]),
    (f0, C["teal"]), (f0 + 0.12, "#C9A24A"), (f0 + 0.22, "#E8DCC2"), (1.00, "#FFFFFF")])

# --- Figure ---------------------------------------------------------------------------------------------
pl = pv.Plotter(off_screen=True, window_size=(1400, 1200))
pl.set_background("white")
pl.add_mesh(globe, scalars="elevation", cmap=relief, clim=(VMIN, VMAX), smooth_shading=True,
            specular=0.15, show_scalar_bar=False)
bar = pl.add_scalar_bar(title="Elevation [km]", fmt="%.0f", vertical=True, color=C["ink"],
                        title_font_size=24, label_font_size=24,
                        position_x=0.88, position_y=0.25, height=0.5, width=0.035)
bar.SetUseCustomLabels(True)  # exact tick values (no "-0")
bar.SetCustomLabels(pv.convert_array(np.array([-8, -4, 0, 4], dtype=float)))
for prop in (bar.GetTitleTextProperty(), bar.GetLabelTextProperty()):  # lab font
    prop.SetFontFamily(pv._vtk.VTK_FONT_FILE)
    prop.SetFontFile(FONT)
pl.add_text(f"GFDL-ESM4 relief exaggerated {VERTICAL_EXAGGERATION}× · camera over {abs(CAMERA_LON):.0f}°W, "
            f"{abs(CAMERA_LAT):.0f}°S", position="upper_left", font_size=12, color=C["ink"], font_file=FONT)
lam0, phi0 = np.deg2rad(CAMERA_LON), np.deg2rad(CAMERA_LAT)
eye = CAMERA_DISTANCE * np.array([np.cos(phi0) * np.cos(lam0), np.cos(phi0) * np.sin(lam0), np.sin(phi0)])
pl.camera_position = [tuple(eye), (0, 0, 0), (0, 0, 1)]
pl.screenshot(OUT / "globe_relief_3d.png")
