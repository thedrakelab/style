"""3D bathymetry and tracer isosurfaces from data on an unstructured mesh.

As in tracer_3d.py, but the data are held at the cell centers of an irregular planar mesh
(unstructured in x-y) on ordinary levels (structured in z), as in a regional MPAS-Ocean run. The
seafloor is drawn on the triangles that join neighboring cell centers (MPAS's cellsOnVertex), with
those triangles outlined. Each triangle stacked over two levels is a wedge-shaped prism, and VTK
contours the tracer on the resulting unstructured grid of wedges.

Your own data: replace the Data section with cell-center coordinates, the triangles joining them
(0-based), the seafloor height at each cell, and the tracer at each cell and level.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" pyvista
    python tracer_3d_unstructured.py
"""
from pathlib import Path

import numpy as np
import pyvista as pv
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

import ocdstyle
import synthetic_data

C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images" / "python"
ocdstyle.register_fonts()
FONT = font_manager.findfont("Source Sans 3")

VERTICAL_EXAGGERATION = 10
CAMERA = [(-95.0, -150.0, 60.0), (100.0, 60.0, -40.0), (0.0, 0.0, 1.0)]  # as in tracer_3d.py

# --- Data (synthetic; replace with your own) --------------------------------------------------------
xCell, yCell, cellsOnVertex = synthetic_data.planar_mesh(200, 120, spacing=1.5)  # km; ~12,000 cells
z = np.linspace(-5.4, -1.8, 91)  # levels [km]
bottom = synthetic_data.seafloor_height(xCell, yCell)                              # (nCells,)
tracer = synthetic_data.tracer(xCell[:, None], yCell[:, None], z[None, :])       # (nCells, nLevels)

# --- Meshes ---------------------------------------------------------------------------------------------
triangles = np.column_stack([np.full(len(cellsOnVertex), 3), cellsOnVertex]).ravel()
seafloor = pv.PolyData(np.column_stack([xCell, yCell, bottom * VERTICAL_EXAGGERATION]), triangles)

# Points are (cell, level), numbered cell-fastest; each triangle and pair of levels makes a wedge
nCells, nLevels = len(xCell), len(z)
points = np.column_stack([np.tile(xCell, nLevels), np.tile(yCell, nLevels),
                          np.repeat(z * VERTICAL_EXAGGERATION, nCells)])
k = np.arange(nLevels - 1)[:, None, None] * nCells
wedges = np.concatenate([cellsOnVertex[None] + k, cellsOnVertex[None] + k + nCells], axis=2).reshape(-1, 6)
grid = pv.UnstructuredGrid({pv.CellType.WEDGE: wedges}, points)
grid["log10 tracer"] = np.log10(np.maximum(tracer, 1e-12)).T.ravel()
levels = [-3, -2, -1]  # log-spaced, as in the BBTRE animation
iso = grid.contour(levels, scalars="log10 tracer")

# --- Figure (as in tracer_3d.py) ------------------------------------------------------------------------
tracer_cmap = LinearSegmentedColormap.from_list("tracer", ["#DCD3EA", C["mix"]])
pl = pv.Plotter(off_screen=True, window_size=(1600, 900))
pl.set_background("white")
pl.add_mesh(seafloor, color="#D2B262", smooth_shading=True, specular=0.25, specular_power=20,
            show_edges=True, edge_color="#8C7535", edge_opacity=0.5, line_width=0.5)
pl.add_mesh(iso, scalars="log10 tracer", cmap=tracer_cmap, clim=(-3, -1), opacity=0.45,
            smooth_shading=True, show_scalar_bar=False)
bar = pl.add_scalar_bar(title="log₁₀ tracer", fmt="%.0f", vertical=True, title_font_size=24, label_font_size=24,
                        position_x=0.88, position_y=0.25, height=0.5, width=0.04, color=C["ink"])
bar.SetUseCustomLabels(True)  # exact tick values (no "-0")
bar.SetCustomLabels(pv.convert_array(np.array(levels, dtype=float)))
for prop in (bar.GetTitleTextProperty(), bar.GetLabelTextProperty()):  # lab font
    prop.SetFontFamily(pv._vtk.VTK_FONT_FILE)
    prop.SetFontFile(FONT)
pl.add_text(f"Seafloor and tracer isosurfaces on {nCells:,} cells × {nLevels} levels "
            f"(vertical exaggeration {VERTICAL_EXAGGERATION}×)",
            position="upper_left", font_size=12, color=C["ink"], font_file=FONT)
pl.camera_position = CAMERA
pl.screenshot(OUT / "tracer_3d_unstructured.png")
