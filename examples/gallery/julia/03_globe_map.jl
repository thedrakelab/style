# Gallery 3: a lat/lon field drawn on the globe, seen from a chosen camera position.
#
# An orthographic projection is the view of a sphere from far away, so the camera is set by the
# longitude and latitude it looks down on.
#
#   julia --project=. 03_globe_map.jl    # from examples/gallery/julia
using CairoMakie, GeoMakie, OCDStyle

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images")

const CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# Synthetic sea surface temperature with an equatorial maximum and mesoscale-like wiggles
lon = range(-180, 180; length = 361)
lat = range(-90, 90; length = 181)
sst = [29cosd(φ)^2 - 1 + 1.2sind(3λ) * cosd(φ) + 0.6sind(8λ) * sind(6φ) for λ in lon, φ in lat]

fig = Figure(size = (269, 245))
ga = GeoAxis(fig[1, 1]; dest = "+proj=ortho +lon_0=$(CAMERA_LON) +lat_0=$(CAMERA_LAT)",
    title = "Camera over $(Int(abs(CAMERA_LON)))°W, $(Int(CAMERA_LAT))°N",
    xticklabelsvisible = false, yticklabelsvisible = false,
    xgridcolor = (COLORS.muted, 0.6), ygridcolor = (COLORS.muted, 0.6), xgridwidth = 0.3, ygridwidth = 0.3)
sf = surface!(ga, lon, lat, sst; shading = NoShading, colormap = Reverse(:RdYlBu), colorrange = (-2, 30))
poly!(ga, GeoMakie.land(); color = COLORS.bg_soft, strokecolor = COLORS.ink, strokewidth = 0.4)
Colorbar(fig[1, 2], sf; label = "SST [°C]", height = Relative(0.8))
save(joinpath(OUT, "julia_03_globe_map.png"), fig)
