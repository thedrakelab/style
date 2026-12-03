"""Gallery 9: the exaggerated relief of example 5, from data on an unstructured (MPAS-like) mesh.

The same relief, from the same camera, but held at the cell centers of a quasi-uniform hexagonal
mesh (MPAS's bottomDepth is one such field). The surface is drawn on the triangles that join
neighboring cell centers (cellsOnVertex), with each center raised by its exaggerated elevation.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" pyvista
    python 09_unstructured_globe_relief_3d.py
"""
from pathlib import Path

import numpy as np
import pyvista as pv
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

import ocdstyle
from mpas_like_mesh import mpas_like_mesh

C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"
ocdstyle.register_fonts()
FONT = font_manager.findfont("Source Sans 3")

R = 6371.0                 # km
VERTICAL_EXAGGERATION = 40
CAMERA_LON, CAMERA_LAT = -15.0, -35.0   # the point on Earth the camera looks down on [°]
CAMERA_DISTANCE = 4.6 * R              # from Earth's center [km]

# --- Mesh and synthetic relief [km] (same formulas as 05_globe_relief_3d.py) ----------------------
mesh = mpas_like_mesh(level=7)  # ~60-km cells; with real output, read these from the mesh file
LAM, PHI = mesh["lonCell"], mesh["latCell"]
LAM = np.where(LAM > np.pi, LAM - 2 * np.pi, LAM)  # MPAS longitudes run 0 to 2π; the formulas use -π to π

continents = (0.6 * np.cos(PHI) * np.cos(2 * (LAM - 0.5)) + 0.4 * np.sin(2 * PHI) * np.sin(LAM + 1)
              + 0.3 * np.cos(3 * LAM) * np.cos(PHI) ** 2 + 2.0 * np.exp(-(((PHI + np.pi / 2) / 0.45) ** 2)))
land = 0.5 * (1 + np.tanh((continents - 0.35) / 0.06))            # 0 = ocean, 1 = land
ocean = 1 - land
# A mid-ocean ridge that meanders and is offset by fracture zones every 10° of latitude
ridge_lon = -0.4 + 0.35 * np.sin(2 * PHI) + 0.04 * np.sign(np.sin(18 * PHI))
ridge = 2.4 * np.exp(-(1 - np.cos(LAM - ridge_lon)) / 0.003) * ocean
abyssal = 0.25 * np.sin(23 * (LAM - ridge_lon)) * np.cos(7 * PHI) * ocean * (1 - ridge / 2.4)
trench = -3.0 * np.exp(-(((continents - 0.27) / 0.025) ** 2)) * (np.sin(LAM - 0.3) > 0)  # active margins
mountains = 1.8 * np.exp(-(((continents - 0.55) / 0.05) ** 2)) * (1 + 0.4 * np.sin(15 * LAM) * np.sin(11 * PHI))
ice = 3.5 * np.sqrt(np.clip(1 - ((PHI + np.pi / 2) / np.deg2rad(28)) ** 2, 0, None))  # polar ice dome
elevation = -4.8 * ocean + 0.4 * land + ridge + abyssal + trench + mountains * land + ice

# --- Surface: radius = R + exaggerated elevation, on the triangles joining cell centers ------------
r = R + VERTICAL_EXAGGERATION * elevation
points = np.column_stack([r * np.cos(PHI) * np.cos(LAM), r * np.cos(PHI) * np.sin(LAM), r * np.sin(PHI)])
triangles = mesh["cellsOnVertex"]
globe = pv.PolyData(points, np.column_stack([np.full(len(triangles), 3), triangles]).ravel())
globe["elevation"] = elevation

# Ocean in the lab's blues, land in teal to gold, ice in white
VMIN, VMAX = -8.0, 4.0
f0 = -VMIN / (VMAX - VMIN)  # where sea level falls in the colormap
relief = LinearSegmentedColormap.from_list("relief", [
    (0.00, C["id_navy"]), (0.35, C["id_teal_deep"]), (0.55, C["cold"]), (f0 - 0.002, C["id_teal_light"]),
    (f0, C["teal"]), (f0 + 0.12, "#C9A24A"), (f0 + 0.22, "#E8DCC2"), (1.00, "#FFFFFF")])

# --- Render ---------------------------------------------------------------------------------
pl = pv.Plotter(off_screen=True, window_size=(1400, 1200))
pl.set_background("white")
pl.add_mesh(globe, scalars="elevation", cmap=relief, clim=(VMIN, VMAX), smooth_shading=True,
            specular=0.15, show_scalar_bar=False)
bar = pl.add_scalar_bar(title="Elevation [km]", fmt="%.0f", vertical=True, color=C["ink"],
                        title_font_size=24, label_font_size=24,
                        position_x=0.88, position_y=0.25, height=0.5, width=0.035)
bar.SetUseCustomLabels(True)  # exact tick values (no "-0")
bar.SetCustomLabels(pv.convert_array(np.array([-8, -4, 0, 4], dtype=float)))
for prop in (bar.GetTitleTextProperty(), bar.GetLabelTextProperty()):
    prop.SetFontFamily(pv._vtk.VTK_FONT_FILE)
    prop.SetFontFile(FONT)
pl.add_text(f"Relief exaggerated {VERTICAL_EXAGGERATION}× on {LAM.size:,} cells · camera over {abs(CAMERA_LON):.0f}°W, "
            f"{abs(CAMERA_LAT):.0f}°S", position="upper_left", font_size=12, color=C["ink"], font_file=FONT)

lam0, phi0 = np.deg2rad(CAMERA_LON), np.deg2rad(CAMERA_LAT)
eye = CAMERA_DISTANCE * np.array([np.cos(phi0) * np.cos(lam0), np.cos(phi0) * np.sin(lam0), np.sin(phi0)])
pl.camera_position = [tuple(eye), (0, 0, 0), (0, 0, 1)]
pl.screenshot(OUT / "python_09_unstructured_globe_relief_3d.png")
