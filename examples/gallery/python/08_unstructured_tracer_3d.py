"""Gallery 8: the 3D tracer isosurfaces of example 4, from data on an unstructured mesh.

The same seafloor and tracer, but held at the cell centers of an irregular planar mesh
(unstructured in x-y) on ordinary layers (structured in z), as in a regional MPAS-Ocean run. The
seafloor is drawn on the triangles that join neighboring cell centers (MPAS's cellsOnVertex), with
those triangles outlined. Stacking each triangle over two layers gives a wedge-shaped prism; VTK
contours the tracer on the resulting unstructured grid of wedges.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" pyvista
    python 08_unstructured_tracer_3d.py
"""
from pathlib import Path

import numpy as np
import pyvista as pv
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

import ocdstyle
from mpas_like_mesh import planar_mesh

C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"
ocdstyle.register_fonts()
FONT = font_manager.findfont("Source Sans 3")

VERTICAL_EXAGGERATION = 10
CAMERA = [(-95.0, -150.0, 60.0), (100.0, 60.0, -40.0), (0.0, 0.0, 1.0)]  # as in 04_tracer_3d.py

# --- Mesh: irregular cells in x-y, layers in z ----------------------------------------------------
xCell, yCell, cellsOnVertex = planar_mesh(200, 120, spacing=1.5)  # km; ~12,000 cells
z = np.linspace(-5.4, -1.8, 91)  # layer interfaces [km]


# --- Synthetic data (same formulas as 04_tracer_3d.py), at the cell centers -----------------------
def seafloor_height(x, y):
    """Seafloor height [km]: a ridge flank with ridge-parallel abyssal hills and a canyon."""
    flank = -5.0 + 2.6 * (x / 200) ** 2
    hills = (0.08 + 0.22 * x / 200) * (np.sin(2 * np.pi * x / 13 + 1.5 * np.sin(2 * np.pi * y / 47))
                                       + 0.6 * np.sin(2 * np.pi * x / 7.3 + 2 * np.pi * y / 29)
                                       + 0.4 * np.cos(2 * np.pi * x / 31 - 2 * np.pi * y / 19))
    canyon = (0.2 + 1.0 * x / 200) * np.exp(-(((y - 60 - 6 * np.sin(2 * np.pi * x / 90)) / 6) ** 2))
    return flank + hills - canyon


def tracer(x, y, z):
    xc = 60 + 15 * (z + 4.0)  # the blob's center shears eastward with height
    yc = 62 + 8 * np.sin(2 * np.pi * (x - 60) / 80)  # and meanders north-south
    blob = np.exp(-(((x - xc) / 16) ** 2) - (((y - yc) / 13) ** 2) - (((z + 4.0) / 0.3) ** 2))
    floor = seafloor_height(x, y)
    axis = np.exp(-(((y - 60 - 6 * np.sin(2 * np.pi * x / 90)) / 5) ** 2))
    plume = 0.06 * axis * np.exp(-(((z - floor - 0.3) / 0.25) ** 2)) * np.exp(-(((x - 110) / 45) ** 2))
    return (blob + plume) * 0.5 * (1 + np.tanh((z - floor) / 0.04))  # none inside the seafloor


bottom = seafloor_height(xCell, yCell)
logc = np.log10(np.maximum(tracer(xCell[:, None], yCell[:, None], z[None, :]), 1e-12))  # (nCells, nLevels)

# --- Meshes ---------------------------------------------------------------------------------------
triangles = np.column_stack([np.full(len(cellsOnVertex), 3), cellsOnVertex]).ravel()
seafloor = pv.PolyData(np.column_stack([xCell, yCell, bottom * VERTICAL_EXAGGERATION]), triangles)

# Points are (cell, level), numbered cell-fastest; each triangle and pair of levels makes a wedge
nCells, nLevels = len(xCell), len(z)
points = np.column_stack([np.tile(xCell, nLevels), np.tile(yCell, nLevels),
                          np.repeat(z * VERTICAL_EXAGGERATION, nCells)])
k = np.arange(nLevels - 1)[:, None, None] * nCells
wedges = np.concatenate([cellsOnVertex[None] + k, cellsOnVertex[None] + k + nCells], axis=2).reshape(-1, 6)
grid = pv.UnstructuredGrid({pv.CellType.WEDGE: wedges}, points)
grid["log10 tracer"] = logc.T.ravel()
levels = [-3, -2, -1]  # log-spaced, as in the BBTRE animation
iso = grid.contour(levels, scalars="log10 tracer")

tracer_cmap = LinearSegmentedColormap.from_list("tracer", ["#DCD3EA", C["mix"]])

# --- Render (as in 04_tracer_3d.py) ---------------------------------------------------------------
pl = pv.Plotter(off_screen=True, window_size=(1600, 900))
pl.set_background("white")
pl.add_mesh(seafloor, color="#D2B262", smooth_shading=True, specular=0.25, specular_power=20,
            show_edges=True, edge_color="#8C7535", edge_opacity=0.5, line_width=0.5)
pl.add_mesh(iso, scalars="log10 tracer", cmap=tracer_cmap, clim=(-3, -1), opacity=0.45,
            smooth_shading=True, show_scalar_bar=False)
bar = pl.add_scalar_bar(title="log₁₀ tracer", fmt="%.0f", vertical=True, title_font_size=24, label_font_size=24,
                        position_x=0.88, position_y=0.25, height=0.5, width=0.04, color=C["ink"])
bar.SetUseCustomLabels(True)  # exact tick values (no "-0")
bar.SetCustomLabels(pv.convert_array(np.array([-3, -2, -1], dtype=float)))
for prop in (bar.GetTitleTextProperty(), bar.GetLabelTextProperty()):
    prop.SetFontFamily(pv._vtk.VTK_FONT_FILE)
    prop.SetFontFile(FONT)
pl.add_text(f"Seafloor and tracer isosurfaces on {nCells:,} cells × {nLevels} levels "
            f"(vertical exaggeration {VERTICAL_EXAGGERATION}×)",
            position="upper_left", font_size=12, color=C["ink"], font_file=FONT)
pl.camera_position = CAMERA
pl.screenshot(OUT / "python_08_unstructured_tracer_3d.png")
