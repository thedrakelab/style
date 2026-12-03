"""Gallery 7: 3D ocean data on an unstructured (MPAS-like) mesh: a block of ocean, cut out.

MPAS-Ocean is unstructured in the horizontal (polygonal cells) and structured in the vertical (a
stack of layers in every cell, down to the seafloor). This cuts a block out of the subtropical North
Atlantic and draws potential temperature on its top and on the sides of its cell columns, with the
seafloor (bathymetry) where the columns end. Depth is exaggerated, as in 05_globe_relief_3d.py.
Every face is flat-colored by its cell's value, which is what the model holds: nothing is
interpolated, and the block's sides follow cell edges.

    pip install "ocdstyle @ git+https://github.com/thedrakelab/style" pyvista
    python 07_unstructured_block_3d.py
"""
from pathlib import Path

import numpy as np
import pyvista as pv
from matplotlib import font_manager

import ocdstyle
from mpas_like_mesh import mpas_like_mesh

C = ocdstyle.COLORS
OUT = Path(__file__).resolve().parents[1] / "images"
ocdstyle.register_fonts()
FONT = font_manager.findfont("Source Sans 3")

R = 6371.0                 # km
VERTICAL_EXAGGERATION = 150
BLOCK_LON, BLOCK_LAT = (-50, -18), (5, 40)    # the block of ocean to draw [°]
BASE = -6.5                                    # depth of the block's base [km]
# Camera, relative to the middle of the block: compass direction it looks from [° from north],
# angle above the horizon [°] and distance [km]
CAMERA_AZIMUTH, CAMERA_ELEVATION, CAMERA_DISTANCE = 135.0, 25.0, 10500.0

# --- Mesh: horizontal cells (unstructured) and vertical layers (structured) ---------------------
mesh = mpas_like_mesh(level=6)  # ~120-km cells; with real output, read these from the mesh file
lam, phi = mesh["lonCell"], mesh["latCell"]
nLevels = 40
zEdge = -8.0 * (np.arange(nLevels + 1) / nLevels) ** 1.5  # layer interfaces [km], thin near the surface
zMid = 0.5 * (zEdge[:-1] + zEdge[1:])


def elevation(lam, phi):
    """Seafloor and land height [km] (same formulas as 05_globe_relief_3d.py)."""
    continents = (0.6 * np.cos(phi) * np.cos(2 * (lam - 0.5)) + 0.4 * np.sin(2 * phi) * np.sin(lam + 1)
                  + 0.3 * np.cos(3 * lam) * np.cos(phi) ** 2 + 2.0 * np.exp(-(((phi + np.pi / 2) / 0.45) ** 2)))
    land = 0.5 * (1 + np.tanh((continents - 0.35) / 0.06))
    ocean = 1 - land
    ridge_lon = -0.4 + 0.35 * np.sin(2 * phi) + 0.04 * np.sign(np.sin(18 * phi))
    ridge = 2.4 * np.exp(-(1 - np.cos(lam - ridge_lon)) / 0.003) * ocean
    abyssal = 0.25 * np.sin(23 * (lam - ridge_lon)) * np.cos(7 * phi) * ocean * (1 - ridge / 2.4)
    trench = -3.0 * np.exp(-(((continents - 0.27) / 0.025) ** 2)) * (np.sin(lam - 0.3) > 0)
    mountains = 1.8 * np.exp(-(((continents - 0.55) / 0.05) ** 2)) * (1 + 0.4 * np.sin(15 * lam) * np.sin(11 * phi))
    ice = 3.5 * np.sqrt(np.clip(1 - ((phi + np.pi / 2) / np.deg2rad(28)) ** 2, 0, None))
    return -4.8 * ocean + 0.4 * land + ridge + abyssal + trench + mountains * land + ice


# Each cell holds full layers down to the seafloor (MPAS's maxLevelCell); land cells hold none
bottomDepth = np.clip(-elevation(lam, phi), 0, -zEdge[-1])
maxLevelCell = np.searchsorted(-zEdge, bottomDepth, side="right") - 1
maxLevelCell[bottomDepth < 0.05] = 0

# Potential temperature [°C]: the surface temperature of 03_globe_map.py, decaying with depth over
# the thermocline scale of 02_heatmap.py
sst = 29 * np.cos(phi) ** 2 - 1 + 1.2 * np.sin(3 * lam) * np.cos(phi) + 0.6 * np.sin(8 * lam) * np.sin(6 * phi)
H = 0.6 + 0.4 * np.cos(2 * phi) ** 2  # km
theta = 1 + (sst[:, None] - 1) * np.exp(zMid[None, :] / H[:, None])  # (nCells, nLevels)

# --- Faces of the block ------------------------------------------------------------------------
lonDeg = np.rad2deg(np.where(lam > np.pi, lam - 2 * np.pi, lam))
latDeg = np.rad2deg(phi)
inside = (BLOCK_LON[0] < lonDeg) & (lonDeg < BLOCK_LON[1]) & (BLOCK_LAT[0] < latDeg) & (latDeg < BLOCK_LAT[1])
corner = np.column_stack([np.cos(mesh["latVertex"]) * np.cos(mesh["lonVertex"]),
                          np.cos(mesh["latVertex"]) * np.sin(mesh["lonVertex"]), np.sin(mesh["latVertex"])])
zFace = np.concatenate([zEdge[zEdge > BASE], [BASE]])  # layer interfaces, then the base


def radius(z):
    return R + VERTICAL_EXAGGERATION * z


top, top_value, side, side_value, solid = [], [], [], [], []  # faces, each an array of xyz points
for i in np.flatnonzero(inside):  # the top of each cell: the sea surface (or land)
    face = corner[mesh["verticesOnCell"][i, :mesh["nEdgesOnCell"][i]]] * radius(0)
    if maxLevelCell[i] > 0:
        top.append(face)
        top_value.append(theta[i, 0])
    else:
        solid.append(face)

for (i, j), (v1, v2) in zip(mesh["cellsOnEdge"], mesh["verticesOnEdge"]):  # the block's sides
    if inside[i] == inside[j]:
        continue
    c = i if inside[i] else j  # the cell inside the block
    for k in range(len(zFace) - 1):
        quad = np.array([corner[v1] * radius(zFace[k]), corner[v2] * radius(zFace[k]),
                         corner[v2] * radius(zFace[k + 1]), corner[v1] * radius(zFace[k + 1])])
        if k < maxLevelCell[c]:
            side.append(quad)
            side_value.append(theta[c, k])
        else:
            solid.append(quad)  # below the seafloor


def polydata(faces):
    points = np.concatenate(faces)
    n = np.array([len(f) for f in faces])
    start = np.concatenate([[0], np.cumsum(n)[:-1]])
    cells = np.concatenate([np.concatenate([[m], s + np.arange(m)]) for m, s in zip(n, start)])
    return pv.PolyData(points, cells)


surface = polydata(top)
surface.cell_data["theta"] = np.array(top_value)
sides = polydata(side)
sides.cell_data["theta"] = np.array(side_value)
rock = polydata(solid)

# --- Render -------------------------------------------------------------------------------------
pl = pv.Plotter(off_screen=True, window_size=(1400, 1200))
pl.set_background("white")
style = dict(scalars="theta", cmap="RdYlBu_r", clim=(-2, 30), show_scalar_bar=False, ambient=0.25)
actor = pl.add_mesh(surface, show_edges=True, edge_color="white", edge_opacity=0.5, line_width=0.6, **style)
pl.add_mesh(sides, **style)
pl.add_mesh(rock, color="#D2B262", ambient=0.25)  # below the seafloor, colored as in 04_tracer_3d.py
bar = pl.add_scalar_bar(title="θ [°C]", fmt="%.0f", vertical=True, color=C["ink"], mapper=actor.mapper,
                        title_font_size=24, label_font_size=24,
                        position_x=0.88, position_y=0.25, height=0.5, width=0.035)
bar.SetUseCustomLabels(True)
bar.SetCustomLabels(pv.convert_array(np.arange(0, 31, 10, dtype=float)))
for prop in (bar.GetTitleTextProperty(), bar.GetLabelTextProperty()):
    prop.SetFontFamily(pv._vtk.VTK_FONT_FILE)
    prop.SetFontFile(FONT)
pl.add_text(f"Depth exaggerated {VERTICAL_EXAGGERATION}× · {inside.sum()} cells × up to {nLevels} layers",
            position="upper_left", font_size=12, color=C["ink"], font_file=FONT)

# Local east, north and up at the middle of the block, and the camera position from them
lon0, lat0 = np.deg2rad(np.mean(BLOCK_LON)), np.deg2rad(np.mean(BLOCK_LAT))
up = np.array([np.cos(lat0) * np.cos(lon0), np.cos(lat0) * np.sin(lon0), np.sin(lat0)])
east = np.array([-np.sin(lon0), np.cos(lon0), 0.0])
north = np.cross(up, east)
az, el = np.deg2rad(CAMERA_AZIMUTH), np.deg2rad(CAMERA_ELEVATION)
look_dir = np.cos(el) * (np.sin(az) * east + np.cos(az) * north) + np.sin(el) * up
focus = radius(BASE / 2) * up
pl.camera_position = [tuple(focus + CAMERA_DISTANCE * look_dir), tuple(focus), tuple(up)]
pl.screenshot(OUT / "python_07_unstructured_block_3d.png")
