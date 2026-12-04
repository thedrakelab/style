"""Synthetic data for the gallery: stand-ins for loading your own files.

Every gallery script gets its data from here, so the scripts themselves are just "data in,
figure out". To plot your own data, replace the call to this module in a script's "Data" section
with your own loading code (each script's docstring shows an example).

Fields (the same formulas in synthetic_data.jl):
    sst_anomaly_timeseries()          monthly SST anomaly, 1980-2024 [K]
    potential_temperature(lat, z)     a thermocline bowl over cold abyssal water [°C]
    sea_surface_temperature(lon, lat) warm tropics with mesoscale-like wiggles [°C]
    seafloor_height(x, y)             a ridge flank with abyssal hills and a canyon [km]
    tracer(x, y, z)                   a tracer blob spreading over that seafloor
    elevation(lon, lat)               Earth-like land, seafloor and ice heights [km]

Meshes, for the unstructured examples:
    mpas_mesh(level)                  a quasi-uniform hexagonal mesh on the sphere, like MPAS-Ocean's
    planar_mesh(width, height, dx)    an irregular planar mesh, as in a regional or idealized run

Longitudes and latitudes are in degrees, except in mpas_mesh, which follows MPAS (radians,
longitudes from 0 to 2π).
"""
import numpy as np
from matplotlib.tri import Triangulation


# --- Fields -----------------------------------------------------------------------------------------
def sst_anomaly_timeseries():
    """Monthly time t [yr] and SST anomaly [K]: a trend, a seasonal cycle and a slow oscillation."""
    t = np.arange(1980, 2025, 1 / 12)
    return t, 0.02 * (t - 1980) + 0.3 * np.sin(2 * np.pi * t) + 0.12 * np.sin(2 * np.pi * t / 3.7) - 0.4


def potential_temperature(lat, z):
    """Zonal-mean potential temperature [°C] at latitude lat [°N] and height z [m] (negative down)."""
    return 1 + 25 * np.cos(np.deg2rad(lat)) ** 2 * np.exp(z / (600 + 400 * np.cos(np.deg2rad(2 * lat)) ** 2))


def sea_surface_temperature(lon, lat):
    """Sea surface temperature [°C]: an equatorial maximum with mesoscale-like wiggles."""
    lam, phi = np.deg2rad(lon), np.deg2rad(lat)
    return 29 * np.cos(phi) ** 2 - 1 + 1.2 * np.sin(3 * lam) * np.cos(phi) + 0.6 * np.sin(8 * lam) * np.sin(6 * phi)


def seafloor_height(x, y):
    """Seafloor height [km] at x, y [km]: a ridge flank with ridge-parallel abyssal hills and a canyon."""
    flank = -5.0 + 2.6 * (x / 200) ** 2
    hills = (0.08 + 0.22 * x / 200) * (np.sin(2 * np.pi * x / 13 + 1.5 * np.sin(2 * np.pi * y / 47))
                                       + 0.6 * np.sin(2 * np.pi * x / 7.3 + 2 * np.pi * y / 29)
                                       + 0.4 * np.cos(2 * np.pi * x / 31 - 2 * np.pi * y / 19))
    canyon = (0.2 + 1.0 * x / 200) * np.exp(-(((y - 60 - 6 * np.sin(2 * np.pi * x / 90)) / 6) ** 2))
    return flank + hills - canyon


def tracer(x, y, z):
    """Tracer concentration at x, y, z [km], modeled on the Brazil Basin tracer release."""
    xc = 60 + 15 * (z + 4.0)                          # the blob's center shears eastward with height
    yc = 62 + 8 * np.sin(2 * np.pi * (x - 60) / 80)   # and meanders north-south
    blob = np.exp(-(((x - xc) / 16) ** 2) - (((y - yc) / 13) ** 2) - (((z + 4.0) / 0.3) ** 2))
    floor = seafloor_height(x, y)
    canyon_axis = np.exp(-(((y - 60 - 6 * np.sin(2 * np.pi * x / 90)) / 5) ** 2))
    plume = 0.06 * canyon_axis * np.exp(-(((z - floor - 0.3) / 0.25) ** 2)) * np.exp(-(((x - 110) / 45) ** 2))
    return (blob + plume) * 0.5 * (1 + np.tanh((z - floor) / 0.04))  # none inside the seafloor


def elevation(lon, lat):
    """Height of land, seafloor and ice [km]: continents, a mid-ocean ridge, trenches, an ice dome."""
    lam, phi = np.deg2rad(lon), np.deg2rad(lat)
    continents = (0.6 * np.cos(phi) * np.cos(2 * (lam - 0.5)) + 0.4 * np.sin(2 * phi) * np.sin(lam + 1)
                  + 0.3 * np.cos(3 * lam) * np.cos(phi) ** 2 + 2.0 * np.exp(-(((phi + np.pi / 2) / 0.45) ** 2)))
    land = 0.5 * (1 + np.tanh((continents - 0.35) / 0.06))  # 0 = ocean, 1 = land
    ocean = 1 - land
    # A mid-ocean ridge that meanders and is offset by fracture zones every 10° of latitude
    ridge_lon = -0.4 + 0.35 * np.sin(2 * phi) + 0.04 * np.sign(np.sin(18 * phi))
    ridge = 2.4 * np.exp(-(1 - np.cos(lam - ridge_lon)) / 0.003) * ocean
    abyssal = 0.25 * np.sin(23 * (lam - ridge_lon)) * np.cos(7 * phi) * ocean * (1 - ridge / 2.4)
    trench = -3.0 * np.exp(-(((continents - 0.27) / 0.025) ** 2)) * (np.sin(lam - 0.3) > 0)  # active margins
    mountains = 1.8 * np.exp(-(((continents - 0.55) / 0.05) ** 2)) * (1 + 0.4 * np.sin(15 * lam) * np.sin(11 * phi))
    ice = 3.5 * np.sqrt(np.clip(1 - ((phi + np.pi / 2) / np.deg2rad(28)) ** 2, 0, None))  # polar ice dome
    return -4.8 * ocean + 0.4 * land + ridge + abyssal + trench + mountains * land + ice


# --- Meshes -----------------------------------------------------------------------------------------
# MPAS-Ocean's horizontal mesh is a spherical Voronoi tessellation: mostly hexagons, centered on the
# points of a Delaunay triangulation. mpas_mesh builds the quasi-uniform version from a subdivided
# icosahedron and returns it under the variable names of an MPAS mesh file, so the scripts read the
# same as with real output, where you would instead do
#
#     mesh = xarray.open_dataset("mesh.nc")    # or an output file, which holds the same variables
#
# and subtract 1 from the connectivity arrays (MPAS files count from 1, numpy from 0).
#
#     level   cells    spacing
#       5      10242   ~240 km
#       6      40962   ~120 km
#       7     163842    ~60 km

def _icosahedron():
    t = (1 + 5 ** 0.5) / 2
    xyz = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
                    (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], dtype=float)
    tri = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2),
           (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5),
           (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    return list(xyz / np.linalg.norm(xyz, axis=1, keepdims=True)), tri


def _subdivide(xyz, tri):
    """Split each triangle into four, putting the new points on the sphere."""
    midpoint = {}

    def mid(a, b):
        key = (min(a, b), max(a, b))
        if key not in midpoint:
            p = xyz[a] + xyz[b]
            xyz.append(p / np.linalg.norm(p))
            midpoint[key] = len(xyz) - 1
        return midpoint[key]

    new = []
    for a, b, c in tri:
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        new += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    return xyz, new


def _lonlat(xyz):
    lon = np.mod(np.arctan2(xyz[:, 1], xyz[:, 0]), 2 * np.pi)  # MPAS longitudes run 0 to 2π
    lat = np.arcsin(np.clip(xyz[:, 2], -1, 1))
    return lon, lat


def mpas_mesh(level=5):
    """A dict of MPAS mesh variables (radians, 0-based indices).

    lonCell, latCell              cell centers
    lonVertex, latVertex          cell corners (Voronoi vertices)
    nEdgesOnCell, verticesOnCell  each cell's corners, counterclockwise, padded with -1
    cellsOnVertex                 the three cells around each corner: the Delaunay triangles
    cellsOnEdge, verticesOnEdge   the two cells either side of each edge, and the edge's two ends
    """
    xyz, tri = _icosahedron()
    for _ in range(level):
        xyz, tri = _subdivide(xyz, tri)
    cell = np.array(xyz)
    cellsOnVertex = np.array(tri)

    # Corners are the circumcenters of the triangles (on the sphere: the normal to the triangle's plane)
    a, b, c = (cell[cellsOnVertex[:, k]] for k in range(3))
    corner = np.cross(b - a, c - a)
    corner /= np.linalg.norm(corner, axis=1, keepdims=True)
    corner *= np.sign(np.sum(corner * (a + b + c), axis=1))[:, None]  # the outward one

    # Each cell's corners, sorted counterclockwise seen from outside
    nCells = len(cell)
    around = [[] for _ in range(nCells)]
    for v, t in enumerate(cellsOnVertex):
        for i in t:
            around[i].append(v)
    nEdgesOnCell = np.array([len(v) for v in around])
    verticesOnCell = np.full((nCells, nEdgesOnCell.max()), -1)
    for i, vs in enumerate(around):
        p = cell[i]
        e1 = np.cross([0.0, 0.0, 1.0] if abs(p[2]) < 0.9 else [1.0, 0.0, 0.0], p)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(p, e1)
        q = corner[vs]
        order = np.argsort(np.arctan2(q @ e2, q @ e1))
        verticesOnCell[i, :len(vs)] = np.array(vs)[order]

    # Edges: each triangle side joins two cell centers; the triangles on either side give its two ends
    sides = {}
    for v, t in enumerate(cellsOnVertex):
        for k in range(3):
            i, j = t[k], t[(k + 1) % 3]
            sides.setdefault((min(i, j), max(i, j)), []).append(v)
    cellsOnEdge = np.array(list(sides.keys()))
    verticesOnEdge = np.array(list(sides.values()))

    lonCell, latCell = _lonlat(cell)
    lonVertex, latVertex = _lonlat(corner)
    return dict(lonCell=lonCell, latCell=latCell, lonVertex=lonVertex, latVertex=latVertex,
                nEdgesOnCell=nEdgesOnCell, verticesOnCell=verticesOnCell, cellsOnVertex=cellsOnVertex,
                cellsOnEdge=cellsOnEdge, verticesOnEdge=verticesOnEdge)


def planar_mesh(width, height, spacing):
    """Cell centers of an MPAS-like planar mesh on [0, width] x [0, height], and its triangles.

    The centers are a hexagonal lattice, nudged by a fixed pseudo-random amount so the mesh is
    irregular (the same in the Python and Julia versions), plus points along the boundary. Returns
    xCell, yCell and cellsOnVertex: the Delaunay triangles joining neighboring centers (0-based).
    """
    dy = spacing * np.sqrt(3) / 2
    j, i = np.mgrid[1:int(height / dy), 1:int(width / spacing)]
    x = (i + 0.5 * (j % 2)) * spacing + 0.25 * spacing * np.sin(12.9898 * i + 78.233 * j)
    y = j * dy + 0.25 * spacing * np.sin(39.346 * i + 11.135 * j)
    keep = (x > 0.5 * spacing) & (x < width - 0.5 * spacing) & (y > 0.5 * spacing) & (y < height - 0.5 * spacing)
    nx, ny = round(width / spacing), round(height / spacing)
    bx = np.concatenate([np.linspace(0, width, nx + 1), np.linspace(0, width, nx + 1),
                         np.zeros(ny - 1), np.full(ny - 1, width)])
    by = np.concatenate([np.zeros(nx + 1), np.full(nx + 1, height),
                         np.linspace(0, height, ny + 1)[1:-1], np.linspace(0, height, ny + 1)[1:-1]])
    xCell = np.concatenate([x[keep], bx])
    yCell = np.concatenate([y[keep], by])
    return xCell, yCell, Triangulation(xCell, yCell).triangles
