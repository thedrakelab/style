# A 3D surface in spherical coordinates: Earth-like relief with vertical exaggeration.
#
# Seafloor depth and ice-sheet height are a few km on a 6371-km sphere, so the radial direction is
# exaggerated to make mid-ocean ridges, trenches and the ice dome visible. GLMakie does the 3D
# rendering; set the camera by the longitude and latitude it looks down on and its distance.
#
# Your own data: replace the Data section, e.g. ETOPO bathymetry and BedMachine ice-surface
# elevation interpolated to a lon/lat grid:
#     ds = NCDataset("etopo.nc"); lon, lat, h = ds["lon"][:], ds["lat"][:], ds["z"][:, :] ./ 1000    # km
#
#   julia --project=. globe_relief_3d.jl    # from examples/gallery/julia
using GLMakie, OCDStyle
include("synthetic_data.jl")

set_theme!(ocd_theme(:slides))
OUT = joinpath(@__DIR__, "..", "images", "julia")

const R = 6371.0                         # km
const VERTICAL_EXAGGERATION = 40
const CAMERA_LON, CAMERA_LAT = -15.0, -35.0   # the point on Earth the camera looks down on [°]
const CAMERA_DISTANCE = 4.6R                  # from Earth's center [km]

# --- Data (synthetic; replace with your own) --------------------------------------------------------
lon = range(-180, 180; length = 721)
lat = range(-90, 90; length = 361)
h = elevation.(lon, lat')  # km, size (lon, lat)

# --- Surface: radius = R + exaggerated elevation ---------------------------------------------------------
r = R .+ VERTICAL_EXAGGERATION .* h
X = [r[i, j] * cosd(lat[j]) * cosd(lon[i]) for i in eachindex(lon), j in eachindex(lat)]
Y = [r[i, j] * cosd(lat[j]) * sind(lon[i]) for i in eachindex(lon), j in eachindex(lat)]
Z = [r[i, j] * sind(lat[j]) for i in eachindex(lon), j in eachindex(lat)]

# Ocean in the lab's blues, land in teal to gold, ice in white
VMIN, VMAX = -8.0, 4.0
f0 = -VMIN / (VMAX - VMIN)  # where sea level falls in the colormap
relief = cgrad([COLORS.id_navy, COLORS.id_teal_deep, COLORS.cold, COLORS.id_teal_light,
        COLORS.teal, colorant"#C9A24A", colorant"#E8DCC2", colorant"#FFFFFF"],
    [0.0, 0.35, 0.55, f0 - 0.002, f0, f0 + 0.12, f0 + 0.22, 1.0])

# --- Figure ---------------------------------------------------------------------------------
# The 3D scene fills the figure, as in VTK; the colorbar and title sit on top of it.
fig = Figure(size = (700, 600), backgroundcolor = :white, figure_padding = 0)
ls = LScene(fig[1, 1]; show_axis = false)
sf = surface!(ls, X, Y, Z; color = h, colormap = relief, colorrange = (VMIN, VMAX), specular = 0.15)
# The colorbar sits where the Python version's scalar bar is: at 88% of the width, middle half of the height
Colorbar(fig, sf; bbox = BBox(616, 630, 150, 450), ticks = -8:4:4, ticklabelsize = 12)
Label(fig, "Elevation [km]"; bbox = BBox(573, 673, 454, 470), fontsize = 12)  # title on top, as in VTK
Label(fig[1, 1], "Relief exaggerated $(VERTICAL_EXAGGERATION)× · camera over $(Int(abs(CAMERA_LON)))°W, " *
                 "$(Int(abs(CAMERA_LAT)))°S";
    halign = :left, valign = :top, padding = (4, 0, 0, 4), fontsize = 12, tellwidth = false, tellheight = false)
eye = CAMERA_DISTANCE .* Vec3f(cosd(CAMERA_LAT) * cosd(CAMERA_LON), cosd(CAMERA_LAT) * sind(CAMERA_LON), sind(CAMERA_LAT))
cam = cam3d!(ls.scene; fov = 30, center = false)
update_cam!(ls.scene, cam, eye, Vec3f(0, 0, 0), Vec3f(0, 0, 1))
save(joinpath(OUT, "globe_relief_3d.png"), fig; px_per_unit = 2)
