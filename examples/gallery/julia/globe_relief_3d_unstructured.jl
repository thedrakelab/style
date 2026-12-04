# Earth's relief with vertical exaggeration, from data on an unstructured mesh.
#
# As in globe_relief_3d.jl, but the elevation is held at the columns of E3SM's ~1° atmosphere grid
# (ne30pg2), which is unstructured: land and ice-sheet heights from E3SM's topography file, and
# seafloor depths from its oQU240 ocean mesh. The surface is drawn on the triangles that join
# neighboring columns (like MPAS's cellsOnVertex), each column raised by its exaggerated elevation.
#
# Your own data: any cell-center field plus the triangles joining the cells works, e.g. on an MPAS mesh
#     ds = NCDataset("mesh.nc"); h = -ds["bottomDepth"][:] ./ 1000                          # km
#     triangles = permutedims(ds["cellsOnVertex"][:, :]); triangles = triangles[all.(>(0), eachrow(triangles)), :]
# (see ../data/download_e3sm.py for how to triangulate cell centers that come without triangles).
#
#   python ../data/download_e3sm.py                  # once
#   julia --project=. globe_relief_3d_unstructured.jl  # from examples/gallery/julia
using GLMakie, NCDatasets, OCDStyle
using GeometryBasics: TriangleFace

set_theme!(ocd_theme(:slides))
DATA = joinpath(@__DIR__, "..", "data")
OUT = joinpath(@__DIR__, "..", "images", "julia")

const R = 6371.0                         # km
const VERTICAL_EXAGGERATION = 40
const CAMERA_LON, CAMERA_LAT = -15.0, -35.0   # the point on Earth the camera looks down on [°]
const CAMERA_DISTANCE = 4.6R                  # from Earth's center [km]

# --- Data: E3SM relief on its ne30pg2 atmosphere columns (from ../data/download_e3sm.py) ---------------
ds = NCDataset(joinpath(DATA, "e3sm_ne30pg2_relief.nc"))
λ, φ = deg2rad.(ds["lon"][:]), deg2rad.(ds["lat"][:])  # radians
h = ds["elevation"][:] ./ 1000                       # km, at each column
cellsOnVertex = permutedims(ds["triangles"][:, :])   # the triangles joining neighboring columns, one per row
close(ds)

# --- Mesh: radius = R + exaggerated elevation, on the triangles joining cell centers ------------------
r = R .+ VERTICAL_EXAGGERATION .* h
points = Point3f.(r .* cos.(φ) .* cos.(λ), r .* cos.(φ) .* sin.(λ), r .* sin.(φ))
triangles = [TriangleFace(t...) for t in eachrow(cellsOnVertex)]

# Ocean in the lab's blues, land in teal to gold, ice in white
VMIN, VMAX = -8.0, 4.0
f0 = -VMIN / (VMAX - VMIN)  # where sea level falls in the colormap
relief = cgrad([COLORS.id_navy, COLORS.id_teal_deep, COLORS.cold, COLORS.id_teal_light,
        COLORS.teal, colorant"#C9A24A", colorant"#E8DCC2", colorant"#FFFFFF"],
    [0.0, 0.35, 0.55, f0 - 0.002, f0, f0 + 0.12, f0 + 0.22, 1.0])

# --- Figure (as in globe_relief_3d.jl) ------------------------------------------------------------------
# The 3D scene fills the figure, as in VTK; the colorbar and title sit on top of it.
fig = Figure(size = (700, 600), backgroundcolor = :white, figure_padding = 0)
ls = LScene(fig[1, 1]; show_axis = false)
sf = mesh!(ls, points, triangles; color = h, colormap = relief, colorrange = (VMIN, VMAX), specular = 0.15)
# The colorbar sits where the Python version's scalar bar is: at 88% of the width, middle half of the height
Colorbar(fig, sf; bbox = BBox(616, 630, 150, 450), ticks = -8:4:4, ticklabelsize = 12)
Label(fig, "Elevation [km]"; bbox = BBox(573, 673, 454, 470), fontsize = 12)  # title on top, as in VTK
thousands(n) = replace(string(n), r"(?<=\d)(?=(\d{3})+$)" => ",")
Label(fig[1, 1], "E3SM relief exaggerated $(VERTICAL_EXAGGERATION)× on $(thousands(length(h))) columns · " *
                 "camera over $(Int(abs(CAMERA_LON)))°W, $(Int(abs(CAMERA_LAT)))°S";
    halign = :left, valign = :top, padding = (4, 0, 0, 4), fontsize = 12, tellwidth = false, tellheight = false)
eye = CAMERA_DISTANCE .* Vec3f(cosd(CAMERA_LAT) * cosd(CAMERA_LON), cosd(CAMERA_LAT) * sind(CAMERA_LON), sind(CAMERA_LAT))
cam = cam3d!(ls.scene; fov = 30, center = false)
update_cam!(ls.scene, cam, eye, Vec3f(0, 0, 0), Vec3f(0, 0, 1))
save(joinpath(OUT, "globe_relief_3d_unstructured.png"), fig; px_per_unit = 2)
