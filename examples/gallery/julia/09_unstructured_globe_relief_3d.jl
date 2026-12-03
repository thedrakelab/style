# Gallery 9: the exaggerated relief of example 5, from data on an unstructured (MPAS-like) mesh.
#
# The same relief, from the same camera, but held at the cell centers of a quasi-uniform hexagonal
# mesh (MPAS's bottomDepth is one such field). The surface is drawn on the triangles that join
# neighboring cell centers (cellsOnVertex), with each center raised by its exaggerated elevation.
#
#   julia --project=. 09_unstructured_globe_relief_3d.jl    # from examples/gallery/julia
using GLMakie, OCDStyle
using GeometryBasics: TriangleFace
include("mpas_like_mesh.jl")

set_theme!(ocd_theme(:slides))
OUT = joinpath(@__DIR__, "..", "images")

const R = 6371.0                         # km
const VERTICAL_EXAGGERATION = 40
const CAMERA_LON, CAMERA_LAT = -15.0, -35.0   # the point on Earth the camera looks down on [°]
const CAMERA_DISTANCE = 4.6R                  # from Earth's center [km]

# --- Mesh and synthetic relief [km] (same formulas as 05_globe_relief_3d.jl) ---------------------
function elevation(λ, φ)
    continents = 0.6cos(φ) * cos(2(λ - 0.5)) + 0.4sin(2φ) * sin(λ + 1) + 0.3cos(3λ) * cos(φ)^2 +
                 2.0exp(-((φ + π / 2) / 0.45)^2)
    land = 0.5 * (1 + tanh((continents - 0.35) / 0.06))
    ocean = 1 - land
    ridge_lon = -0.4 + 0.35sin(2φ) + 0.04sign(sin(18φ))   # offset by fracture zones
    ridge = 2.4exp(-(1 - cos(λ - ridge_lon)) / 0.003) * ocean
    abyssal = 0.25sin(23(λ - ridge_lon)) * cos(7φ) * ocean * (1 - ridge / 2.4)
    trench = -3.0exp(-((continents - 0.27) / 0.025)^2) * (sin(λ - 0.3) > 0)
    mountains = 1.8exp(-((continents - 0.55) / 0.05)^2) * (1 + 0.4sin(15λ) * sin(11φ))
    ice = 3.5sqrt(max(1 - ((φ + π / 2) / deg2rad(28))^2, 0))
    return -4.8ocean + 0.4land + ridge + abyssal + trench + mountains * land + ice
end

mesh = mpas_like_mesh(7)  # ~60-km cells; with real output, read these from the mesh file
λ = ifelse.(mesh.lonCell .> π, mesh.lonCell .- 2π, mesh.lonCell)  # MPAS longitudes run 0 to 2π; the formulas use -π to π
φ = mesh.latCell
h = elevation.(λ, φ)
r = R .+ VERTICAL_EXAGGERATION .* h
points = Point3f.(r .* cos.(φ) .* cos.(λ), r .* cos.(φ) .* sin.(λ), r .* sin.(φ))
triangles = [TriangleFace(t...) for t in eachrow(mesh.cellsOnVertex)]

# Ocean in the lab's blues, land in teal to gold, ice in white
VMIN, VMAX = -8.0, 4.0
f0 = -VMIN / (VMAX - VMIN)  # where sea level falls in the colormap
relief = cgrad([COLORS.id_navy, COLORS.id_teal_deep, COLORS.cold, COLORS.id_teal_light,
        COLORS.teal, colorant"#C9A24A", colorant"#E8DCC2", colorant"#FFFFFF"],
    [0.0, 0.35, 0.55, f0 - 0.002, f0, f0 + 0.12, f0 + 0.22, 1.0])

# --- Render ---------------------------------------------------------------------------------
# The 3D scene fills the figure, as in VTK; the colorbar and title sit on top of it.
fig = Figure(size = (700, 600), backgroundcolor = :white, figure_padding = 0)
ls = LScene(fig[1, 1]; show_axis = false)
sf = mesh!(ls, points, triangles; color = h, colormap = relief, colorrange = (VMIN, VMAX), specular = 0.15)
# The colorbar sits where the Python version's scalar bar is: at 88% of the width, middle half of the height
Colorbar(fig, sf; bbox = BBox(616, 630, 150, 450), ticks = -8:4:4, ticklabelsize = 12)
Label(fig, "Elevation [km]"; bbox = BBox(573, 673, 454, 470), fontsize = 12)  # title on top, as in VTK
thousands(n) = replace(string(n), r"(?<=\d)(?=(\d{3})+$)" => ",")
Label(fig[1, 1], "Relief exaggerated $(VERTICAL_EXAGGERATION)× on $(thousands(length(λ))) cells · camera over $(Int(abs(CAMERA_LON)))°W, " *
                 "$(Int(abs(CAMERA_LAT)))°S";
    halign = :left, valign = :top, padding = (4, 0, 0, 4), fontsize = 12, tellwidth = false, tellheight = false)
eye = CAMERA_DISTANCE .* Vec3f(cosd(CAMERA_LAT) * cosd(CAMERA_LON), cosd(CAMERA_LAT) * sind(CAMERA_LON), sind(CAMERA_LAT))
cam = cam3d!(ls.scene; fov = 30, center = false)
update_cam!(ls.scene, cam, eye, Vec3f(0, 0, 0), Vec3f(0, 0, 1))
save(joinpath(OUT, "julia_09_unstructured_globe_relief_3d.png"), fig; px_per_unit = 2)
