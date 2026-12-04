# A field on an unstructured (MPAS) mesh drawn on the globe, from a chosen camera position.
#
# Each cell is drawn as a polygon of its corners (MPAS's verticesOnCell). Only cells on the near
# side of the globe are drawn, with corners past the horizon moved onto it. The data are sea surface
# temperature on E3SM's low-resolution oQU240 MPAS-Ocean mesh.
#
# Your own data: point the Data section at your own MPAS-Ocean output, e.g.
#     ds = NCDataset("output.nc"); sst = ds["temperature"][1, :, 1]
#     (the mesh variables are in the output file, or in the mesh file named in its attributes)
#
#   python ../data/download_e3sm.py          # once
#   julia --project=. globe_map_unstructured.jl    # from examples/gallery/julia
using CairoMakie, GeoMakie, NCDatasets, OCDStyle
using LinearAlgebra: dot, normalize
import GeoInterface as GI, GeometryOps as GO, GeometryBasics as GB

set_theme!(ocd_theme(:paper))
DATA = joinpath(@__DIR__, "..", "data")
OUT = joinpath(@__DIR__, "..", "images", "julia")

const CAMERA_LON, CAMERA_LAT = -30.0, 20.0  # the point on Earth directly below the camera

# --- Data: E3SM's oQU240 ocean mesh and its SST (from ../data/download_e3sm.py) ----------------------
ds = NCDataset(joinpath(DATA, "e3sm_oQU240_ocean.nc"))
mesh = (; lonCell = ds["lonCell"][:], latCell = ds["latCell"][:], lonVertex = ds["lonVertex"][:],
    latVertex = ds["latVertex"][:], nEdgesOnCell = ds["nEdgesOnCell"][:],
    verticesOnCell = permutedims(ds["verticesOnCell"][:, :]))  # one row per cell; MPAS counts from 1, like Julia
sst = ds["sst"][:]  # °C, one value per cell
close(ds)

# --- Cells on the near side, as lon/lat polygons ----------------------------------------------------------
"Indices of the cells facing a camera over (lon0, lat0) [°], and their corners as lon/lat polygons."
function near_side_cells(mesh, lon0, lat0)
    unit(λ, φ) = [cos(φ) * cos(λ), cos(φ) * sin(λ), sin(φ)]  # radians
    camera = unit(deg2rad(lon0), deg2rad(lat0))
    near = findall(i -> dot(unit(mesh.lonCell[i], mesh.latCell[i]), camera) > 0, eachindex(mesh.lonCell))
    corners = map(mesh.lonVertex, mesh.latVertex) do λ, φ
        q = unit(λ, φ)
        h = dot(q, camera)
        q = normalize(h < 1e-4 ? q - (h - 1e-4) * camera : q)  # corners past the horizon go onto it (just inside)
        (rad2deg(atan(q[2], q[1])), rad2deg(asin(q[3])))
    end
    polygons = map(near) do i
        lonc = rad2deg(mesh.lonCell[i])
        GB.Polygon(map(corners[mesh.verticesOnCell[i, 1:mesh.nEdgesOnCell[i]]]) do (lon, lat)
            Point2f(lonc + mod(lon - lonc + 180, 360) - 180, lat)  # within 180° of the center, so no seam
        end)
    end
    return near, polygons
end

near, polygons = near_side_cells(mesh, CAMERA_LON, CAMERA_LAT)

# Land, clipped to the near side (as in globe_map.jl)
horizon = [(l, atand(-cosd(CAMERA_LAT) * cosd(l - CAMERA_LON), sind(CAMERA_LAT)) + 0.1) for l in -180:0.5:180]
near_side = GI.Polygon([GI.LinearRing([horizon; [(180.0, 90.0), (-180.0, 90.0), horizon[1]]])])
clip(p) = GO.within(p, near_side) ? [GO.tuples(p)] : GO.intersection(near_side, p; target = GI.PolygonTrait())
land = reduce(vcat, clip.(GeoMakie.land()))

thousands(n) = replace(string(n), r"(?<=\d)(?=(\d{3})+$)" => ",")

# --- Figure (as in globe_map.jl) ------------------------------------------------------------------------
fig = Figure()
ga = GeoAxis(fig[1, 1]; width = 185, height = 185, dest = "+proj=ortho +lon_0=$(CAMERA_LON) +lat_0=$(CAMERA_LAT)",
    title = "E3SM oQU240 · camera over $(Int(abs(CAMERA_LON)))°W, $(Int(CAMERA_LAT))°N · $(thousands(length(sst))) cells", titlefont = :regular, titlealign = :left,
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
save(joinpath(OUT, "globe_map_unstructured.png"), fig)
