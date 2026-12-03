# Synthetic MPAS-like meshes: hexagonal Voronoi cells on the sphere, or cell centers in a plane.
#
# MPAS-Ocean's horizontal mesh is a spherical Voronoi tessellation: mostly hexagons, centered on the
# points of a Delaunay triangulation. This builds the quasi-uniform version from a subdivided
# icosahedron and returns it under the variable names of an MPAS mesh file, so the gallery scripts
# read the same as they would with real output. With a real run you would instead read the same
# variables from the mesh (or output) file, e.g. with NCDatasets.jl:
#
#     ds = NCDataset("mesh.nc"); lonCell = ds["lonCell"][:]; verticesOnCell = ds["verticesOnCell"][:, :]'
#
# (MPAS files count from 1, like Julia, and store verticesOnCell as maxEdges × nCells.)
#
#     level   cells   spacing
#       4      2562    ~480 km
#       5     10242    ~240 km
#       6     40962    ~120 km
using LinearAlgebra
using DelaunayTriangulation: triangulate, each_solid_triangle

function _icosahedron()
    t = (1 + sqrt(5)) / 2
    xyz = [normalize([x, y, z]) for (x, y, z) in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t),
        (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
    tri = [(1, 12, 6), (1, 6, 2), (1, 2, 8), (1, 8, 11), (1, 11, 12), (2, 6, 10), (6, 12, 5), (12, 11, 3),
        (11, 8, 7), (8, 2, 9), (4, 10, 5), (4, 5, 3), (4, 3, 7), (4, 7, 9), (4, 9, 10), (5, 10, 6),
        (3, 5, 12), (7, 3, 11), (9, 7, 8), (10, 9, 2)]
    return xyz, tri
end

"Split each triangle into four, putting the new points on the sphere."
function _subdivide(xyz, tri)
    midpoint = Dict{Tuple{Int, Int}, Int}()
    function mid(a, b)
        get!(midpoint, minmax(a, b)) do
            push!(xyz, normalize(xyz[a] + xyz[b]))
            length(xyz)
        end
    end
    new = NTuple{3, Int}[]
    for (a, b, c) in tri
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        push!(new, (a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca))
    end
    return xyz, new
end

_lon(p) = mod(atan(p[2], p[1]), 2π)  # MPAS longitudes run 0 to 2π
_lat(p) = asin(clamp(p[3], -1, 1))

"""
    mpas_like_mesh(level = 5)

A NamedTuple of MPAS mesh variables (radians, 1-based indices):

- `lonCell`, `latCell`: cell centers
- `lonVertex`, `latVertex`: cell corners (Voronoi vertices)
- `nEdgesOnCell`, `verticesOnCell`: each cell's corners, counterclockwise, padded with 0
- `cellsOnVertex`: the three cells around each corner, i.e. the Delaunay triangles
- `cellsOnEdge`, `verticesOnEdge`: the two cells either side of each edge, and the edge's two ends

Connectivity arrays have one row per cell, corner or edge.
"""
function mpas_like_mesh(level = 5)
    xyz, tri = _icosahedron()
    for _ in 1:level
        xyz, tri = _subdivide(xyz, tri)
    end
    cellsOnVertex = [t[k] for t in tri, k in 1:3]

    # Corners are the circumcenters of the triangles (on the sphere: the normal to the triangle's plane)
    corner = map(tri) do (a, b, c)
        n = normalize(cross(xyz[b] - xyz[a], xyz[c] - xyz[a]))
        dot(n, xyz[a] + xyz[b] + xyz[c]) > 0 ? n : -n  # the outward one
    end

    # Each cell's corners, sorted counterclockwise seen from outside
    around = [Int[] for _ in xyz]
    for (v, t) in enumerate(tri), i in t
        push!(around[i], v)
    end
    nEdgesOnCell = length.(around)
    verticesOnCell = zeros(Int, length(xyz), maximum(nEdgesOnCell))
    for (i, vs) in enumerate(around)
        p = xyz[i]
        e1 = normalize(cross(abs(p[3]) < 0.9 ? [0.0, 0.0, 1.0] : [1.0, 0.0, 0.0], p))
        e2 = cross(p, e1)
        order = sortperm([atan(dot(corner[v], e2), dot(corner[v], e1)) for v in vs])
        verticesOnCell[i, 1:length(vs)] = vs[order]
    end

    # Edges: each triangle side joins two cell centers; the triangles on either side give its two ends
    sides = Dict{Tuple{Int, Int}, Vector{Int}}()
    for (v, t) in enumerate(tri), k in 1:3
        push!(get!(sides, minmax(t[k], t[mod1(k + 1, 3)]), Int[]), v)
    end
    edges = collect(sides)
    cellsOnEdge = [e.first[k] for e in edges, k in 1:2]
    verticesOnEdge = [e.second[k] for e in edges, k in 1:2]

    return (; lonCell = _lon.(xyz), latCell = _lat.(xyz), lonVertex = _lon.(corner), latVertex = _lat.(corner),
        nEdgesOnCell, verticesOnCell, cellsOnVertex, cellsOnEdge, verticesOnEdge)
end

"""
    planar_mesh(width, height, spacing)

Cell centers of an MPAS-like planar mesh on [0, width] × [0, height], and its triangles.

The centers are a hexagonal lattice, nudged by a fixed pseudo-random amount so the mesh is
irregular (the same in the Python and Julia versions), plus points along the boundary. Returns
`xCell`, `yCell` and `cellsOnVertex`: the Delaunay triangles joining neighboring centers.
"""
function planar_mesh(width, height, spacing)
    dy = spacing * sqrt(3) / 2
    xCell, yCell = Float64[], Float64[]
    for j in 1:floor(Int, height / dy)-1, i in 1:floor(Int, width / spacing)-1
        x = (i + 0.5 * (j % 2)) * spacing + 0.25spacing * sin(12.9898i + 78.233j)
        y = j * dy + 0.25spacing * sin(39.346i + 11.135j)
        if 0.5spacing < x < width - 0.5spacing && 0.5spacing < y < height - 0.5spacing
            push!(xCell, x); push!(yCell, y)
        end
    end
    nx, ny = round(Int, width / spacing), round(Int, height / spacing)
    xs, ys = range(0, width; length = nx + 1), range(0, height; length = ny + 1)[2:end-1]
    append!(xCell, xs, xs, zeros(ny - 1), fill(width, ny - 1))
    append!(yCell, zeros(nx + 1), fill(height, nx + 1), ys, ys)
    tri = triangulate(collect(zip(xCell, yCell)))
    cellsOnVertex = [t[k] for t in collect(each_solid_triangle(tri)), k in 1:3]
    return xCell, yCell, cellsOnVertex
end
