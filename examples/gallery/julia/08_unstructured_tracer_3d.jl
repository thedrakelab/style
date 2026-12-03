# Gallery 8: the 3D tracer isosurfaces of example 4, from data on an unstructured mesh.
#
# The same seafloor and tracer, but held at the cell centers of an irregular planar mesh
# (unstructured in x-y) on ordinary layers (structured in z), as in a regional MPAS-Ocean run. The
# seafloor is drawn on the triangles that join neighboring cell centers (MPAS's cellsOnVertex), with
# those triangles outlined. Stacking each triangle over two layers gives a wedge-shaped prism; each
# wedge is split into three tetrahedra and the tracer is contoured on them ("marching
# tetrahedra"), the unstructured counterpart of marching cubes.
#
#   julia --project=. 08_unstructured_tracer_3d.jl    # from examples/gallery/julia
using GLMakie, OCDStyle
using GeometryBasics: TriangleFace
include("mpas_like_mesh.jl")

set_theme!(ocd_theme(:slides))
OUT = joinpath(@__DIR__, "..", "images")

const VERTICAL_EXAGGERATION = 10
const CAMERA = (eye = Vec3f(-95, -150, 60), lookat = Vec3f(100, 60, -40), up = Vec3f(0, 0, 1))  # as in 04_tracer_3d.jl

# --- Mesh: irregular cells in x-y, layers in z ----------------------------------------------------
xCell, yCell, cellsOnVertex = planar_mesh(200, 120, 1.5)  # km; ~12,000 cells
z = range(-5.4, -1.8; length = 91)  # layer interfaces [km]

# --- Synthetic data (same formulas as 04_tracer_3d.jl), at the cell centers -----------------------
"""Seafloor height [km]: a ridge flank with ridge-parallel abyssal hills and a canyon."""
function seafloor_height(x, y)
    flank = -5.0 + 2.6 * (x / 200)^2
    hills = (0.08 + 0.22x / 200) * (sin(2π * x / 13 + 1.5sin(2π * y / 47)) +
                                    0.6sin(2π * x / 7.3 + 2π * y / 29) + 0.4cos(2π * x / 31 - 2π * y / 19))
    canyon = (0.2 + 1.0x / 200) * exp(-((y - 60 - 6sin(2π * x / 90)) / 6)^2)
    return flank + hills - canyon
end

function tracer(x, y, z)
    xc = 60 + 15(z + 4.0)                       # the blob's center shears eastward with height
    yc = 62 + 8sin(2π * (x - 60) / 80)          # and meanders north-south
    blob = exp(-((x - xc) / 16)^2 - ((y - yc) / 13)^2 - ((z + 4.0) / 0.3)^2)
    floor = seafloor_height(x, y)
    axis = exp(-((y - 60 - 6sin(2π * x / 90)) / 5)^2)
    plume = 0.06axis * exp(-((z - floor - 0.3) / 0.25)^2) * exp(-((x - 110) / 45)^2)
    return (blob + plume) * 0.5 * (1 + tanh((z - floor) / 0.04))   # none inside the seafloor
end

bottom = seafloor_height.(xCell, yCell)
logc = [log10(max(tracer(x, y, zk), 1e-12)) for (x, y) in zip(xCell, yCell), zk in z]  # (nCells, nLevels)

# --- Isosurfaces by marching tetrahedra -----------------------------------------------------------
"""
Triangles where `values` (nCells × nLevels) crosses `level`, on the wedges formed by the triangles
`tris` over each pair of levels. Points shared by neighboring triangles are merged, so the surface
shades smoothly.
"""
function wedge_isosurface(values, x, y, zs, tris, level)
    nC = length(x)
    pos(c, k) = Point3f(x[c], y[c], zs[k])
    vid = Dict{NTuple{4, Int}, Int}()
    vertices, faces = Point3f[], TriangleFace{Int}[]
    function cut((c1, k1), (c2, k2))  # the point where the surface crosses the edge between two nodes
        key = (c1, k1) < (c2, k2) ? (c1, k1, c2, k2) : (c2, k2, c1, k1)
        get!(vid, key) do
            t = (level - values[c1, k1]) / (values[c2, k2] - values[c1, k1])
            push!(vertices, pos(c1, k1) + t * (pos(c2, k2) - pos(c1, k1)))
            length(vertices)
        end
    end
    for row in eachrow(tris), k in 1:length(zs)-1
        a, b, c = sort(row)  # the same split on both sides of every shared face
        for tet in (((a, k), (b, k), (c, k), (a, k + 1)), ((b, k), (c, k), (a, k + 1), (b, k + 1)),
            ((c, k), (a, k + 1), (b, k + 1), (c, k + 1)))
            inside = map(n -> values[n...] > level, tet)
            n = count(inside)
            (n == 0 || n == 4) && continue
            ins, outs = [tet[i] for i in 1:4 if inside[i]], [tet[i] for i in 1:4 if !inside[i]]
            # Wind every triangle the same way (normal from the high side to the low side), so the
            # normals Makie averages at shared points don't cancel and the shading stays smooth
            outward = sum(pos(n...) for n in outs) / length(outs) - sum(pos(n...) for n in ins) / length(ins)
            function face(i, j, k)
                normal = cross(vertices[j] - vertices[i], vertices[k] - vertices[i])
                push!(faces, dot(normal, outward) > 0 ? TriangleFace(i, j, k) : TriangleFace(i, k, j))
            end
            if n == 1 || n == 3
                p, q = n == 1 ? (ins[1], outs) : (outs[1], ins)
                face(cut(p, q[1]), cut(p, q[2]), cut(p, q[3]))
            else
                v = (cut(ins[1], outs[1]), cut(ins[1], outs[2]), cut(ins[2], outs[2]), cut(ins[2], outs[1]))
                face(v[1], v[2], v[3]); face(v[1], v[3], v[4])
            end
        end
    end
    return vertices, faces
end

levels = [-3, -2, -1]  # log-spaced, as in the BBTRE animation
isosurfaces = [wedge_isosurface(logc, xCell, yCell, VERTICAL_EXAGGERATION .* z, cellsOnVertex, l) for l in levels]

# --- Render (as in 04_tracer_3d.jl) ---------------------------------------------------------------
# The 3D scene fills the figure, as in VTK; the colorbar and title sit on top of it.
tracer_cmap = cgrad([colorant"#DCD3EA", COLORS.mix])
fig = Figure(size = (800, 450), backgroundcolor = :white, figure_padding = 0)
ls = LScene(fig[1, 1]; show_axis = false)
floor_points = Point3f.(xCell, yCell, VERTICAL_EXAGGERATION .* bottom)
mesh!(ls, floor_points, [TriangleFace(t...) for t in eachrow(cellsOnVertex)]; color = colorant"#D2B262",
    specular = 0.25, shininess = 20f0)
# The mesh: each triangle side once, lifted a hair so it isn't hidden in the seafloor
sides = unique(minmax(t[i], t[mod1(i + 1, 3)]) for t in eachrow(cellsOnVertex) for i in 1:3)
linesegments!(ls, [floor_points[i] + Point3f(0, 0, 0.02) for s in sides for i in s];
    color = (colorant"#8C7535", 0.5), linewidth = 1)  # ~2 px, like VTK's line_width = 0.5
for (level, (vertices, faces)) in zip(levels, isosurfaces)
    mesh!(ls, vertices, faces; color = get(tracer_cmap, (level + 3) / 2), alpha = 0.45, transparency = true)
end
# The colorbar sits where the Python version's scalar bar is: at 88% of the width, middle half of the height
Colorbar(fig; bbox = BBox(704, 718, 112, 338), colormap = tracer_cmap, limits = (-3, -1), ticks = -3:-1,
    ticklabelsize = 12)
Label(fig, "log₁₀ tracer"; bbox = BBox(661, 761, 342, 358), fontsize = 12)  # title on top, as in VTK
thousands(n) = replace(string(n), r"(?<=\d)(?=(\d{3})+$)" => ",")
Label(fig[1, 1], "Seafloor and tracer isosurfaces on $(thousands(length(xCell))) cells × $(length(z)) levels " *
                 "(vertical exaggeration $(VERTICAL_EXAGGERATION)×)";
    halign = :left, valign = :top, padding = (4, 0, 0, 4), fontsize = 12, tellwidth = false, tellheight = false)
cam = cam3d!(ls.scene; fov = 30, center = false)
update_cam!(ls.scene, cam, CAMERA.eye, CAMERA.lookat, CAMERA.up)
save(joinpath(OUT, "julia_08_unstructured_tracer_3d.png"), fig; px_per_unit = 2)
