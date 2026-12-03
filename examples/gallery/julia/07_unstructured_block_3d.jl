# Gallery 7: 3D ocean data on an unstructured (MPAS-like) mesh: a block of ocean, cut out.
#
# MPAS-Ocean is unstructured in the horizontal (polygonal cells) and structured in the vertical (a
# stack of layers in every cell, down to the seafloor). This cuts a block out of the subtropical North
# Atlantic and draws potential temperature on its top and on the sides of its cell columns, with the
# seafloor (bathymetry) where the columns end. Depth is exaggerated, as in 05_globe_relief_3d.jl.
# Every face is flat-colored by its cell's value, which is what the model holds: nothing is
# interpolated, and the block's sides follow cell edges.
#
#   julia --project=. 07_unstructured_block_3d.jl    # from examples/gallery/julia
using GLMakie, OCDStyle
using LinearAlgebra
using GeometryBasics: GLTriangleFace
include("mpas_like_mesh.jl")

set_theme!(ocd_theme(:slides))
OUT = joinpath(@__DIR__, "..", "images")

const R = 6371.0                  # km
const VERTICAL_EXAGGERATION = 150
const BLOCK_LON, BLOCK_LAT = (-50, -18), (5, 40)   # the block of ocean to draw [°]
const BASE = -6.5                                  # depth of the block's base [km]
# Camera, relative to the middle of the block: compass direction it looks from [° from north],
# angle above the horizon [°] and distance [km]
const CAMERA_AZIMUTH, CAMERA_ELEVATION, CAMERA_DISTANCE = 135.0, 25.0, 10500.0

# --- Mesh: horizontal cells (unstructured) and vertical layers (structured) ---------------------
mesh = mpas_like_mesh(6)  # ~120-km cells; with real output, read these from the mesh file
λ, φ = mesh.lonCell, mesh.latCell
nLevels = 40
zEdge = @. -8.0 * ((0:nLevels) / nLevels)^1.5  # layer interfaces [km], thin near the surface
zMid = (zEdge[1:end-1] .+ zEdge[2:end]) ./ 2

# Seafloor and land height [km] (same formulas as 05_globe_relief_3d.jl)
function elevation(λ, φ)
    continents = 0.6cos(φ) * cos(2(λ - 0.5)) + 0.4sin(2φ) * sin(λ + 1) + 0.3cos(3λ) * cos(φ)^2 +
                 2.0exp(-((φ + π / 2) / 0.45)^2)
    land = 0.5 * (1 + tanh((continents - 0.35) / 0.06))
    ocean = 1 - land
    ridge_lon = -0.4 + 0.35sin(2φ) + 0.04sign(sin(18φ))
    ridge = 2.4exp(-(1 - cos(λ - ridge_lon)) / 0.003) * ocean
    abyssal = 0.25sin(23(λ - ridge_lon)) * cos(7φ) * ocean * (1 - ridge / 2.4)
    trench = -3.0exp(-((continents - 0.27) / 0.025)^2) * (sin(λ - 0.3) > 0)
    mountains = 1.8exp(-((continents - 0.55) / 0.05)^2) * (1 + 0.4sin(15λ) * sin(11φ))
    ice = 3.5sqrt(max(1 - ((φ + π / 2) / deg2rad(28))^2, 0))
    return -4.8ocean + 0.4land + ridge + abyssal + trench + mountains * land + ice
end

# Each cell holds full layers down to the seafloor (MPAS's maxLevelCell); land cells hold none
bottomDepth = clamp.(-elevation.(λ, φ), 0, -zEdge[end])
maxLevelCell = [d < 0.05 ? 0 : count(z -> -z <= d, zEdge) - 1 for d in bottomDepth]

# Potential temperature [°C]: the surface temperature of 03_globe_map.jl, decaying with depth over
# the thermocline scale of 02_heatmap.jl
sst = @. 29cos(φ)^2 - 1 + 1.2sin(3λ) * cos(φ) + 0.6sin(8λ) * sin(6φ)
H = @. 0.6 + 0.4cos(2φ)^2  # km
θ = @. 1 + (sst - 1) * exp(zMid' / H)  # (nCells, nLevels)

# --- Faces of the block ------------------------------------------------------------------------
lonDeg = rad2deg.(ifelse.(λ .> π, λ .- 2π, λ))
latDeg = rad2deg.(φ)
inside = @. (BLOCK_LON[1] < lonDeg < BLOCK_LON[2]) & (BLOCK_LAT[1] < latDeg < BLOCK_LAT[2])
corner = [Vec3d(cos(b) * cos(a), cos(b) * sin(a), sin(b)) for (a, b) in zip(mesh.lonVertex, mesh.latVertex)]
zFace = [filter(>(BASE), zEdge); BASE]  # layer interfaces, then the base
radius(z) = R + VERTICAL_EXAGGERATION * z

# Faces are lists of points; each gets one value
top, top_value, side, side_value, solid = Vector{Point3f}[], Float32[], Vector{Point3f}[], Float32[], Vector{Point3f}[]
for i in findall(inside)  # the top of each cell: the sea surface (or land)
    face = Point3f.(corner[mesh.verticesOnCell[i, 1:mesh.nEdgesOnCell[i]]] .* radius(0))
    if maxLevelCell[i] > 0
        push!(top, face); push!(top_value, θ[i, 1])
    else
        push!(solid, face)
    end
end
for e in axes(mesh.cellsOnEdge, 1)  # the block's sides
    i, j = mesh.cellsOnEdge[e, :]
    inside[i] == inside[j] && continue
    c = inside[i] ? i : j  # the cell inside the block
    v1, v2 = corner[mesh.verticesOnEdge[e, 1]], corner[mesh.verticesOnEdge[e, 2]]
    for k in 1:length(zFace)-1
        quad = Point3f.([v1 * radius(zFace[k]), v2 * radius(zFace[k]), v2 * radius(zFace[k+1]), v1 * radius(zFace[k+1])])
        if k <= maxLevelCell[c]
            push!(side, quad); push!(side_value, θ[c, k])
        else
            push!(solid, quad)  # below the seafloor
        end
    end
end

# Flat-shaded polygons: each face gets its own copy of its corners, fanned into triangles
function polygons(faces, values = nothing)
    points, triangles, colors = Point3f[], GLTriangleFace[], Float32[]
    for (n, face) in enumerate(faces)
        start = length(points)
        append!(points, face)
        values === nothing || append!(colors, fill(values[n], length(face)))
        append!(triangles, [GLTriangleFace(start + 1, start + k, start + k + 1) for k in 2:length(face)-1])
    end
    return points, triangles, colors
end

# --- Render ---------------------------------------------------------------------------------------
# The 3D scene fills the figure, as in VTK; the colorbar and title sit on top of it.
fig = Figure(size = (700, 600), backgroundcolor = :white, figure_padding = 0)
ls = LScene(fig[1, 1]; show_axis = false)
style = (; colormap = Reverse(:RdYlBu), colorrange = (-2, 30))
pts, tris, cols = polygons(top, top_value)
surf = mesh!(ls, pts, tris; color = cols, style...)
pts, tris, cols = polygons(side, side_value)
mesh!(ls, pts, tris; color = cols, style...)
pts, tris, _ = polygons(solid)
mesh!(ls, pts, tris; color = colorant"#D2B262")  # below the seafloor, colored as in 04_tracer_3d.jl
# Cell edges on the top, lifted a hair so they aren't hidden in the surface
edges = [p * 1.0002f0 for face in top for (a, b) in zip(face, circshift(face, -1)) for p in (a, b)]
linesegments!(ls, edges; color = (:white, 0.5), linewidth = 0.6)

Colorbar(fig, surf; bbox = BBox(616, 630, 150, 450), ticks = 0:10:30, ticklabelsize = 12)
Label(fig, "θ [°C]"; bbox = BBox(573, 673, 454, 470), fontsize = 12)  # title on top, as in VTK
Label(fig[1, 1], "Depth exaggerated $(VERTICAL_EXAGGERATION)× · $(count(inside)) cells × up to $(nLevels) layers";
    halign = :left, valign = :top, padding = (4, 0, 0, 4), fontsize = 12, tellwidth = false, tellheight = false)

# Local east, north and up at the middle of the block, and the camera position from them
lon0, lat0 = deg2rad(sum(BLOCK_LON) / 2), deg2rad(sum(BLOCK_LAT) / 2)
up = Vec3d(cos(lat0) * cos(lon0), cos(lat0) * sin(lon0), sin(lat0))
east = Vec3d(-sin(lon0), cos(lon0), 0)
north = cross(up, east)
az, el = deg2rad(CAMERA_AZIMUTH), deg2rad(CAMERA_ELEVATION)
look_dir = cos(el) * (sin(az) * east + cos(az) * north) + sin(el) * up
focus = radius(BASE / 2) * up
cam = cam3d!(ls.scene; fov = 30, center = false)
update_cam!(ls.scene, cam, Vec3f(focus + CAMERA_DISTANCE * look_dir), Vec3f(focus), Vec3f(up))
save(joinpath(OUT, "julia_07_unstructured_block_3d.png"), fig; px_per_unit = 2)
