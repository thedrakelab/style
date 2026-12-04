"""Synthetic MPAS-like meshes: hexagonal Voronoi cells on the sphere, or cell centers in a plane.

MPAS-Ocean's horizontal mesh is a spherical Voronoi tessellation: mostly hexagons, centered on the
points of a Delaunay triangulation. This builds the quasi-uniform version from a subdivided
icosahedron and returns it under the variable names of an MPAS mesh file, so the gallery scripts
read the same as they would with real output. With a real run you would instead do

    mesh = xarray.open_dataset("mesh.nc")      # or the output file, which holds the same variables

and subtract 1 from the connectivity arrays (MPAS files count from 1, numpy from 0).

    level   cells   spacing
      4      2562    ~480 km
      5     10242    ~240 km
      6     40962    ~120 km
"""
import numpy as np
from matplotlib.tri import Triangulation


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


def mpas_like_mesh(level=5):
    """Return a dict of MPAS mesh variables (radians, 0-based indices).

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
