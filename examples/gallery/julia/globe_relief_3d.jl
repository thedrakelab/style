# A 3D surface in spherical coordinates: Earth's relief with vertical exaggeration.
#
# Seafloor depth and ice-sheet height are a few km on a 6371-km sphere, so the radial direction is
# exaggerated to make mid-ocean ridges, trenches and ice sheets visible. The data are GFDL-ESM4's
# ocean depth and land surface height on a 1° x 1° grid. GLMakie does the 3D rendering; set the
# camera by the longitude and latitude it looks down on and its distance.
#
# Your own data: point the Data section at your own file; any lon/lat grid works, e.g. ETOPO:
#     ds = NCDataset("etopo.nc"); lon, lat, h = ds["lon"][:], ds["lat"][:], ds["z"][:, :] ./ 1000    # km
#
#   python ../data/download_gfdl_esm4.py   # once
#   julia --project=. globe_relief_3d.jl   # from examples/gallery/julia
using GLMakie, NCDatasets, OCDStyle
using Statistics: mean

set_theme!(ocd_theme(:slides))
DATA = joinpath(@__DIR__, "..", "data")
OUT = joinpath(@__DIR__, "..", "images", "julia")

const R = 6371.0                         # km
const VERTICAL_EXAGGERATION = 40
const CAMERA_LON, CAMERA_LAT = -15.0, -35.0   # the point on Earth the camera looks down on [°]
const CAMERA_DISTANCE = 4.6R                  # from Earth's center [km]

# --- Data: GFDL-ESM4 ocean depth and land height (from ../data/download_gfdl_esm4.py) -------------------
ds = NCDataset(joinpath(DATA, "gfdl_esm4_relief.nc"))
lon, lat = ds["lon"][:], ds["lat"][:]
deptho, orog = nomissing(ds["deptho"][:, :], 0.0), nomissing(ds["orog"][:, :], 0.0)  # m, size (lon, lat)
close(ds)
h = ifelse.(deptho .> 0, -deptho, orog) ./ 1000  # km: the seafloor in the ocean, the surface on land

# --- Surface: radius = R + exaggerated elevation ---------------------------------------------------------
# Close the surface: repeat the first longitude after the last, and add the poles (each the mean of
# the nearest row), so there is no seam or hole
lon = [lon; lon[1] + 360]
h = [h; h[1:1, :]]
lat = [-90; lat; 90]
h = [fill(mean(h[:, 1]), length(lon)) h fill(mean(h[:, end]), length(lon))]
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
Label(fig[1, 1], "GFDL-ESM4 relief exaggerated $(VERTICAL_EXAGGERATION)× · camera over $(Int(abs(CAMERA_LON)))°W, " *
                 "$(Int(abs(CAMERA_LAT)))°S";
    halign = :left, valign = :top, padding = (4, 0, 0, 4), fontsize = 12, tellwidth = false, tellheight = false)
eye = CAMERA_DISTANCE .* Vec3f(cosd(CAMERA_LAT) * cosd(CAMERA_LON), cosd(CAMERA_LAT) * sind(CAMERA_LON), sind(CAMERA_LAT))
cam = cam3d!(ls.scene; fov = 30, center = false)
update_cam!(ls.scene, cam, eye, Vec3f(0, 0, 0), Vec3f(0, 0, 1))
save(joinpath(OUT, "globe_relief_3d.png"), fig; px_per_unit = 2)
