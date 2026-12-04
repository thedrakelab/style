# Synthetic data for the gallery: stand-ins for loading your own files.
#
# Every gallery script gets its data from here, so the scripts themselves are just "data in,
# figure out". To plot your own data, replace the calls to these functions in a script's "Data"
# section with your own loading code (each script's header shows an example).
#
# Fields (the same formulas as synthetic_data.py; scalar functions, so broadcast them with `.`):
#     sst_anomaly_timeseries()          monthly SST anomaly, 1980-2024 [K]
#     potential_temperature(lat, z)     a thermocline bowl over cold abyssal water [°C]
#     sea_surface_temperature(lon, lat) warm tropics with mesoscale-like wiggles [°C]
#     seafloor_height(x, y)             a ridge flank with abyssal hills and a canyon [km]
#     tracer(x, y, z)                   a tracer blob spreading over that seafloor
#     elevation(lon, lat)               Earth-like land, seafloor and ice heights [km]
#
# Meshes, for the unstructured examples:
#     mpas_mesh(level)                  a quasi-uniform hexagonal mesh on the sphere, like MPAS-Ocean's
#     planar_mesh(width, height, dx)    an irregular planar mesh, as in a regional or idealized run
#
# Longitudes and latitudes are in degrees, except in mpas_mesh, which follows MPAS (radians,
# longitudes from 0 to 2π).
using LinearAlgebra
using DelaunayTriangulation: triangulate, each_solid_triangle

# --- Fields -----------------------------------------------------------------------------------------
"Monthly time t [yr] and SST anomaly [K]: a trend, a seasonal cycle and a slow oscillation."
function sst_anomaly_timeseries()
    t = collect(1980:1/12:2025-1/12)
    return t, @. 0.02 * (t - 1980) + 0.3 * sin(2π * t) + 0.12 * sin(2π * t / 3.7) - 0.4
end

"Zonal-mean potential temperature [°C] at latitude `lat` [°N] and height `z` [m] (negative down)."
potential_temperature(lat, z) = 1 + 25cosd(lat)^2 * exp(z / (600 + 400cosd(2lat)^2))

"Sea surface temperature [°C]: an equatorial maximum with mesoscale-like wiggles."
sea_surface_temperature(lon, lat) = 29cosd(lat)^2 - 1 + 1.2sind(3lon) * cosd(lat) + 0.6sind(8lon) * sind(6lat)

"Seafloor height [km] at x, y [km]: a ridge flank with ridge-parallel abyssal hills and a canyon."
function seafloor_height(x, y)
    flank = -5.0 + 2.6 * (x / 200)^2
    hills = (0.08 + 0.22x / 200) * (sin(2π * x / 13 + 1.5sin(2π * y / 47)) +
                                    0.6sin(2π * x / 7.3 + 2π * y / 29) + 0.4cos(2π * x / 31 - 2π * y / 19))
    canyon = (0.2 + 1.0x / 200) * exp(-((y - 60 - 6sin(2π * x / 90)) / 6)^2)
    return flank + hills - canyon
end

"Tracer concentration at x, y, z [km], modeled on the Brazil Basin tracer release."
function tracer(x, y, z)
    xc = 60 + 15(z + 4.0)                       # the blob's center shears eastward with height
    yc = 62 + 8sin(2π * (x - 60) / 80)          # and meanders north-south
    blob = exp(-((x - xc) / 16)^2 - ((y - yc) / 13)^2 - ((z + 4.0) / 0.3)^2)
    floor = seafloor_height(x, y)
    canyon_axis = exp(-((y - 60 - 6sin(2π * x / 90)) / 5)^2)
    plume = 0.06canyon_axis * exp(-((z - floor - 0.3) / 0.25)^2) * exp(-((x - 110) / 45)^2)
    return (blob + plume) * 0.5 * (1 + tanh((z - floor) / 0.04))   # none inside the seafloor
end

"Height of land, seafloor and ice [km]: continents, a mid-ocean ridge, trenches, an ice dome."
function elevation(lon, lat)
    λ, φ = deg2rad(lon), deg2rad(lat)
    continents = 0.6cos(φ) * cos(2(λ - 0.5)) + 0.4sin(2φ) * sin(λ + 1) + 0.3cos(3λ) * cos(φ)^2 +
                 2.0exp(-((φ + π / 2) / 0.45)^2)
    land = 0.5 * (1 + tanh((continents - 0.35) / 0.06))  # 0 = ocean, 1 = land
    ocean = 1 - land
    ridge_lon = -0.4 + 0.35sin(2φ) + 0.04sign(sin(18φ))  # a meandering ridge, offset by fracture zones
    ridge = 2.4exp(-(1 - cos(λ - ridge_lon)) / 0.003) * ocean
    abyssal = 0.25sin(23(λ - ridge_lon)) * cos(7φ) * ocean * (1 - ridge / 2.4)
    trench = -3.0exp(-((continents - 0.27) / 0.025)^2) * (sin(λ - 0.3) > 0)  # active margins
    mountains = 1.8exp(-((continents - 0.55) / 0.05)^2) * (1 + 0.4sin(15λ) * sin(11φ))
    ice = 3.5sqrt(max(1 - ((φ + π / 2) / deg2rad(28))^2, 0))  # polar ice dome
    return -4.8ocean + 0.4land + ridge + abyssal + trench + mountains * land + ice
end

# --- Meshes -----------------------------------------------------------------------------------------
# MPAS-Ocean's horizontal mesh is a spherical Voronoi tessellation: mostly hexagons, centered on the
# points of a Delaunay triangulation. mpas_mesh builds the quasi-uniform version from a subdivided
# icosahedron and returns it under the variable names of an MPAS mesh file, so the scripts read the
# same as with real output, where you would instead read the variables from the file, e.g.
#
#     ds = NCDataset("mesh.nc"); lonCell = ds["lonCell"][:]; verticesOnCell = ds["verticesOnCell"][:, :]'
#
# (MPAS files count from 1, like Julia, and store verticesOnCell as maxEdges × nCells.)
#
#     level   cells    spacing
#       5      10242   ~240 km
#       6      40962   ~120 km
#       7     163842    ~60 km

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
    mpas_mesh(level = 5)

A NamedTuple of MPAS mesh variables (radians, 1-based indices):

- `lonCell`, `latCell`: cell centers
- `lonVertex`, `latVertex`: cell corners (Voronoi vertices)
- `nEdgesOnCell`, `verticesOnCell`: each cell's corners, counterclockwise, padded with 0
- `cellsOnVertex`: the three cells around each corner, i.e. the Delaunay triangles
- `cellsOnEdge`, `verticesOnEdge`: the two cells either side of each edge, and the edge's two ends

Connectivity arrays have one row per cell, corner or edge.
"""
function mpas_mesh(level = 5)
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
