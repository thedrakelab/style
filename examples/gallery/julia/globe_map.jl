# A lat/lon field drawn on the globe, seen from a chosen camera position.
#
# An orthographic projection is the view of a sphere from far away, so the camera is set by the
# longitude and latitude it looks down on. The data are GFDL-ESM4's sea surface temperature on its
# 1° x 1° regridded ocean grid.
#
# Your own data: point the Data section at your own file; any lon/lat grid works, e.g.
#     ds = NCDataset("sst.nc"); lon, lat, sst = ds["lon"][:], ds["lat"][:], ds["sst"][:, :]    # sst[lon, lat]
#
#   python ../data/download_gfdl_esm4.py   # once
#   julia --project=. globe_map.jl         # from examples/gallery/julia
using CairoMakie, GeoMakie, NCDatasets, OCDStyle
import GeoInterface as GI, GeometryOps as GO

set_theme!(ocd_theme(:paper))
DATA = joinpath(@__DIR__, "..", "data")
OUT = joinpath(@__DIR__, "..", "images", "julia")

const CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# --- Data: GFDL-ESM4 SST, 2014 mean (from ../data/download_gfdl_esm4.py) -------------------------------
ds = NCDataset(joinpath(DATA, "gfdl_esm4_sst.nc"))
lon, lat = ds["lon"][:], ds["lat"][:]
sst = nomissing(ds["tos"][:, :], NaN)  # °C, size (lon, lat), NaN over land
close(ds)
lon = ifelse.(lon .> 180, lon .- 360, lon)  # 0–360° to -180–180°, so the map has no seam
order = sortperm(lon)
lon, sst = lon[order], sst[order, :]

# --- Land, clipped to the near side ----------------------------------------------------------------------
# The edge of the hemisphere the camera sees, as lon/lat points (valid for CAMERA_LAT > 0, where
# that hemisphere contains the North Pole), nudged 0.1° inward. Land is clipped to it, since
# points on the far side have no place in the projection.
horizon = [(λ, atand(-cosd(CAMERA_LAT) * cosd(λ - CAMERA_LON), sind(CAMERA_LAT)) + 0.1) for λ in -180:0.5:180]
near_side = GI.Polygon([GI.LinearRing([horizon; [(180.0, 90.0), (-180.0, 90.0), horizon[1]]])])
clip(p) = GO.within(p, near_side) ? [GO.tuples(p)] : GO.intersection(near_side, p; target = GI.PolygonTrait())
land = reduce(vcat, clip.(GeoMakie.land()))

# --- Figure ---------------------------------------------------------------------------------------------
fig = Figure()
ga = GeoAxis(fig[1, 1]; width = 185, height = 185, dest = "+proj=ortho +lon_0=$(CAMERA_LON) +lat_0=$(CAMERA_LAT)",
    title = "GFDL-ESM4, 2014 · camera over $(Int(abs(CAMERA_LON)))°W, $(Int(CAMERA_LAT))°N", titlefont = :regular,
    xticks = -180:30:180, yticks = -60:30:60, xticklabelsvisible = false, yticklabelsvisible = false,
    xgridcolor = (COLORS.muted, 0.6), ygridcolor = (COLORS.muted, 0.6), xgridwidth = 0.3, ygridwidth = 0.3)
sf = surface!(ga, lon, lat, sst; shading = NoShading, colormap = Reverse(:RdYlBu), colorrange = (-2, 30))
poly!(ga, land; color = COLORS.bg_soft, strokecolor = COLORS.ink, strokewidth = 0.4)
lines!(ga, horizon; color = COLORS.muted, linewidth = 0.8)
Colorbar(fig[1, 2], sf; label = "SST [°C]", height = Relative(0.8), width = 8, ticks = 0:5:30)
colgap!(fig.layout, 0)
resize_to_layout!(fig)  # crop the figure to its contents, like bbox_inches = "tight"
save(joinpath(OUT, "globe_map.png"), fig)
