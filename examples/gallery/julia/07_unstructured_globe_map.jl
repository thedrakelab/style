# Gallery 7: the globe map of example 3, from data on an unstructured (MPAS-like) mesh.
#
# The same sea surface temperature, seen from the same camera, but held in hexagonal cells. Each
# cell is drawn as a polygon of its corners (MPAS's verticesOnCell). Only cells on the near side of
# the globe are drawn, with corners past the horizon moved onto it.
#
#   julia --project=. 07_unstructured_globe_map.jl    # from examples/gallery/julia
using CairoMakie, GeoMakie, OCDStyle
import GeoInterface as GI, GeometryOps as GO, GeometryBasics as GB
include("mpas_like_mesh.jl")

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images")

const CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# --- Mesh and data --------------------------------------------------------------------------------
mesh = mpas_like_mesh(5)  # ~240-km cells; with real output, read these from the mesh file
λ, φ = mesh.lonCell, mesh.latCell
# Synthetic sea surface temperature at the cell centers (same formula as 03_globe_map.jl)
sst = @. 29cos(φ)^2 - 1 + 1.2sin(3λ) * cos(φ) + 0.6sin(8λ) * sin(6φ)

unit(lon, lat) = [cos(lat) * cos(lon), cos(lat) * sin(lon), sin(lat)]

# --- Cells on the near side, as lon/lat polygons ----------------------------------------------------
camera = unit(deg2rad(CAMERA_LON), deg2rad(CAMERA_LAT))
near = findall(i -> dot(unit(λ[i], φ[i]), camera) > 0, eachindex(λ))
corners = map(zip(mesh.lonVertex, mesh.latVertex)) do (lon, lat)
    q = unit(lon, lat)
    h = dot(q, camera)
    q = h < 1e-4 ? q - (h - 1e-4) * camera : q  # corners past the horizon go onto it (just inside)
    q = normalize(q)
    (rad2deg(atan(q[2], q[1])), rad2deg(asin(q[3])))
end
polygons = map(near) do i
    lonc = rad2deg(λ[i])
    pts = map(corners[mesh.verticesOnCell[i, 1:mesh.nEdgesOnCell[i]]]) do (lon, lat)
        Point2f(lonc + mod(lon - lonc + 180, 360) - 180, lat)  # within 180° of the center, so no seam
    end
    GB.Polygon(pts)
end

# Land, clipped to the near side (as in 03_globe_map.jl)
horizon = [(l, atand(-cosd(CAMERA_LAT) * cosd(l - CAMERA_LON), sind(CAMERA_LAT)) + 0.1) for l in -180:0.5:180]
near_side = GI.Polygon([GI.LinearRing([horizon; [(180.0, 90.0), (-180.0, 90.0), horizon[1]]])])
clip(p) = GO.within(p, near_side) ? [GO.tuples(p)] : GO.intersection(near_side, p; target = GI.PolygonTrait())
land = reduce(vcat, clip.(GeoMakie.land()))

# --- Plot (as in 03_globe_map.jl) -----------------------------------------------------------------
fig = Figure()
ga = GeoAxis(fig[1, 1]; width = 185, height = 185, dest = "+proj=ortho +lon_0=$(CAMERA_LON) +lat_0=$(CAMERA_LAT)",
    title = "Camera over $(Int(abs(CAMERA_LON)))°W, $(Int(CAMERA_LAT))°N · $(length(λ)) cells", titlefont = :regular,
    xticks = -180:30:180, yticks = -60:30:60, xticklabelsvisible = false, yticklabelsvisible = false,
    xgridcolor = (COLORS.muted, 0.6), ygridcolor = (COLORS.muted, 0.6), xgridwidth = 0.3, ygridwidth = 0.3)
cmap, crange = cgrad(:RdYlBu; rev = true), (-2, 30)
cells = poly!(ga, polygons; color = sst[near], colormap = cmap, colorrange = crange,
    strokecolor = get(cmap, sst[near], crange), strokewidth = 0.3)  # edges in the fill color hide seams
poly!(ga, land; color = COLORS.bg_soft, strokecolor = COLORS.ink, strokewidth = 0.4)
lines!(ga, horizon; color = COLORS.muted, linewidth = 0.8)
Colorbar(fig[1, 2], cells; label = "SST [°C]", height = Relative(0.8), width = 8, ticks = 0:5:30)
colgap!(fig.layout, 0)
resize_to_layout!(fig)  # crop the figure to its contents, like bbox_inches = "tight"
save(joinpath(OUT, "julia_07_unstructured_globe_map.png"), fig)
