"""Gallery 4: 3D surfaces in Cartesian space: bathymetry and nested tracer isosurfaces.

Modeled on the lab's Brazil Basin tracer-release animation: a tracer blob spreads over rough
ridge-flank topography and up a canyon. PyVista (VTK, the engine behind ParaView) does the 3D
rendering; set the camera with CAMERA below.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" pyvista
    python 04_tracer_3d.py
"""
from pathlib import Path

import numpy as np
import pyvista as pv
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

import ocdstyle

C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"
ocdstyle.register_fonts()
FONT = font_manager.findfont("Source Sans 3")

VERTICAL_EXAGGERATION = 10
# Camera: where it sits, where it looks, and which way is up, in (x [km], y [km], z [km]) after
# vertical exaggeration. Copy `plotter.camera_position` from an interactive window to get these.
CAMERA = [(-95.0, -150.0, 60.0), (100.0, 60.0, -40.0), (0.0, 0.0, 1.0)]

# --- Synthetic data -----------------------------------------------------------------------
x = np.linspace(0, 200, 401)  # km, eastward up the ridge flank
y = np.linspace(0, 120, 241)  # km
X, Y = np.meshgrid(x, y, indexing="ij")


def seafloor_height(x, y):
    """Seafloor height [km]: a ridge flank with ridge-parallel abyssal hills and a canyon."""
    flank = -5.0 + 2.6 * (x / 200) ** 2
    hills = (0.08 + 0.22 * x / 200) * (np.sin(2 * np.pi * x / 13 + 1.5 * np.sin(2 * np.pi * y / 47))
                                       + 0.6 * np.sin(2 * np.pi * x / 7.3 + 2 * np.pi * y / 29)
                                       + 0.4 * np.cos(2 * np.pi * x / 31 - 2 * np.pi * y / 19))
    canyon = (0.2 + 1.0 * x / 200) * np.exp(-(((y - 60 - 6 * np.sin(2 * np.pi * x / 90)) / 6) ** 2))
    return flank + hills - canyon


zb = seafloor_height(X, Y)

z = np.linspace(-5.4, -1.8, 91)
Xg, Yg, Zg = np.meshgrid(x[::2], y[::2], z, indexing="ij")
xc = 60 + 15 * (Zg + 4.0)  # the blob's center shears eastward with height
yc = 62 + 8 * np.sin(2 * np.pi * (Xg - 60) / 80)  # and meanders north-south
tracer = np.exp(-(((Xg - xc) / 16) ** 2) - (((Yg - yc) / 13) ** 2) - (((Zg + 4.0) / 0.3) ** 2))
floor = seafloor_height(Xg, Yg)
canyon_axis = np.exp(-(((Yg - 60 - 6 * np.sin(2 * np.pi * Xg / 90)) / 5) ** 2))
plume = 0.06 * canyon_axis * np.exp(-(((Zg - floor - 0.3) / 0.25) ** 2)) * np.exp(-(((Xg - 110) / 45) ** 2))
tracer = (tracer + plume) * 0.5 * (1 + np.tanh((Zg - floor) / 0.04))  # none inside the seafloor

# --- Meshes -------------------------------------------------------------------------------
seafloor = pv.StructuredGrid(X, Y, zb * VERTICAL_EXAGGERATION)
seafloor["depth"] = -zb.ravel(order="F")
grid = pv.ImageData(dimensions=tracer.shape, spacing=(x[2] - x[0], y[2] - y[0], (z[1] - z[0]) * VERTICAL_EXAGGERATION),
                    origin=(x[0], y[0], z[0] * VERTICAL_EXAGGERATION))
grid["log10 tracer"] = np.log10(np.maximum(tracer, 1e-12)).ravel(order="F")
levels = [-3, -2, -1]  # log-spaced, as in the BBTRE animation
iso = grid.contour(levels, scalars="log10 tracer")

tracer_cmap = LinearSegmentedColormap.from_list("tracer", ["#DCD3EA", C["mix"]])

# --- Render -------------------------------------------------------------------------------
pl = pv.Plotter(off_screen=True, window_size=(1600, 900))
pl.set_background("white")
pl.add_mesh(seafloor, color="#D2B262", smooth_shading=True, specular=0.25, specular_power=20)
pl.add_mesh(iso, scalars="log10 tracer", cmap=tracer_cmap, clim=(-3, -1), opacity=0.45,
            smooth_shading=True, show_scalar_bar=False)
bar = pl.add_scalar_bar(title="log₁₀ tracer", fmt="%.0f", vertical=True, title_font_size=24, label_font_size=24,
                        position_x=0.88, position_y=0.25, height=0.5, width=0.04, color=C["ink"])
bar.SetUseCustomLabels(True)  # exact tick values (no "-0")
bar.SetCustomLabels(pv.convert_array(np.array([-3, -2, -1], dtype=float)))
for prop in (bar.GetTitleTextProperty(), bar.GetLabelTextProperty()):
    prop.SetFontFamily(pv._vtk.VTK_FONT_FILE)
    prop.SetFontFile(FONT)
pl.add_text(f"Seafloor and tracer isosurfaces (vertical exaggeration {VERTICAL_EXAGGERATION}×)",
            position="upper_left", font_size=12, color=C["ink"], font_file=FONT)
pl.camera_position = CAMERA
pl.screenshot(OUT / "python_04_tracer_3d.png")
