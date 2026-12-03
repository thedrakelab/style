# Gallery 6: 2D data on an unstructured (MPAS-like) mesh, drawn as cells and as contours.
#
# Ocean models like MPAS-Ocean store each value at the center of a polygonal cell. Panel (a) draws
# the cells themselves, which is the honest picture of what the model holds. Panel (b) contours the
# same values on the triangles that join neighboring cell centers (MPAS's `cellsOnVertex`), which
# is smoother. (Makie's tricontourf has no line-and-label counterpart, so unlike the Python
# version there are no labeled isolines.)
#
#   julia --project=. 06_unstructured_map.jl    # from examples/gallery/julia
using CairoMakie, OCDStyle
import GeometryBasics as GB
include("mpas_like_mesh.jl")

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images")

const LON_RANGE, LAT_RANGE = (-80, 0), (0, 60)  # the region to plot [°]

# --- Mesh and data ------------------------------------------------------------------------------
mesh = mpas_like_mesh(5)  # ~240-km cells; with real output, read these from the mesh file
lonCell = rad2deg.(mesh.lonCell)
lonCell = ifelse.(lonCell .>= 180, lonCell .- 360, lonCell)  # MPAS longitudes run 0-360°
latCell = rad2deg.(mesh.latCell)
lonVertex, latVertex = rad2deg.(mesh.lonVertex), rad2deg.(mesh.latVertex)

# Synthetic sea surface temperature at the cell centers (same formula as 03_globe_map.jl)
sst = @. 29cosd(latCell)^2 - 1 + 1.2sind(3lonCell) * cosd(latCell) + 0.6sind(8lonCell) * sind(6latCell)

# Keep the cells near the region (a margin so edge cells aren't cut off)
pad = 5
near = @. (LON_RANGE[1] - pad < lonCell < LON_RANGE[2] + pad) & (LAT_RANGE[1] - pad < latCell < LAT_RANGE[2] + pad)
cells = findall(near)

# Each cell as a polygon of its corners. Corner longitudes are taken within 180° of the cell
# center, so cells that straddle the 0/360° seam don't stretch across the map.
polygons = map(cells) do i
    v = mesh.verticesOnCell[i, 1:mesh.nEdgesOnCell[i]]
    lon = @. lonCell[i] + mod(lonVertex[v] - lonCell[i] + 180, 360) - 180
    GB.Polygon(Point2f.(lon, latVertex[v]))
end

# Triangles whose three cell centers are all near the region
tri = mesh.cellsOnVertex[vec(all(near[mesh.cellsOnVertex]; dims = 2)), :]

# --- Plot ---------------------------------------------------------------------------------------
levels = -2:2:30
cmap = Reverse(:RdYlBu)
aspect = (LON_RANGE[2] - LON_RANGE[1]) * cosd(sum(LAT_RANGE) / 2) / (LAT_RANGE[2] - LAT_RANGE[1])  # true shape at the middle latitude
fig = Figure(size = (7.48, 3.3) .* 72)
axs = [Axis(fig[1, k]; aspect, xlabel = "Longitude [°E]", xticks = -80:20:0, yticks = 0:10:60,
    titlealign = :left, titlefont = :regular) for k in 1:2]
axs[1].ylabel = "Latitude [°N]"
axs[1].title = "(a) Cells, as the model stores them"
axs[2].title = "(b) Contoured on the cell-center triangles"
hideydecorations!(axs[2]; ticks = false)

p = poly!(axs[1], polygons; color = sst[cells], colormap = cmap, colorrange = (-2, 30),
    strokecolor = (:white, 0.5), strokewidth = 0.2)
tricontourf!(axs[2], lonCell, latCell, sst; triangulation = permutedims(tri), levels, colormap = cmap)
for ax in axs
    limits!(ax, LON_RANGE..., LAT_RANGE...)
end
Colorbar(fig[1, 3], p; label = "SST [°C]", ticks = 0:5:30, height = Relative(0.9))
resize_to_layout!(fig)  # crop the figure to its contents, like bbox_inches = "tight"
save(joinpath(OUT, "julia_06_unstructured_map.png"), fig)
