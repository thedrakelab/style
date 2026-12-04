# Heatmap of 2D data on an unstructured mesh: a latitude-depth section through MPAS-like cells.
#
# The model holds the data in hexagonal cells (unstructured in the horizontal) with ordinary layers
# (structured in the vertical). The section runs down a meridian and takes each column from the
# cell the meridian passes through, so the columns have the uneven widths of the cells it crosses.
# After that the vertical is structured, so the plotting is the same as in heatmap.jl.
#
# Your own data: replace the Data section with MPAS output, e.g.
#     ds = NCDataset("output.nc"); lonCell, latCell = ds["lonCell"][:], ds["latCell"][:]   # radians
#     zEdge = [0; -ds["refBottomDepth"][:]]                                                 # m
#     θ = ds["temperature"][:, :, 1]'                                                       # (nCells, nVertLevels)
#
#   julia --project=. heatmap_unstructured.jl    # from examples/gallery/julia
using CairoMakie, OCDStyle
include("synthetic_data.jl")

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images", "julia")

const SECTION_LON = -30.0  # the meridian of the section [°]

# --- Data (synthetic; replace with your own) --------------------------------------------------------
mesh = mpas_mesh(5)  # ~240-km cells
lonCell, latCell = mesh.lonCell, mesh.latCell
nVertLevels = 50
zEdge = range(0, -5000; length = nVertLevels + 1)  # layer interfaces [m], top down
zMid = (zEdge[1:end-1] .+ zEdge[2:end]) ./ 2
θ = potential_temperature.(rad2deg.(latCell), zMid')  # °C, (nCells, nVertLevels)

# --- The section: the cells the meridian passes through ----------------------------------------------
"""
Cells crossed by the meridian `lon` [°] from lat[1] to lat[end], and the latitudes of their edges.

A point lies in the cell whose center is nearest, so walk along the meridian and note each change.
"""
function cells_along_meridian(lonCell, latCell, lon, lat)
    unit(λ, φ) = (cos(φ) * cos(λ), cos(φ) * sin(λ), sin(φ))  # radians
    centers = unit.(lonCell, latCell)
    cell = map(lat) do φ
        p = unit(deg2rad(lon), deg2rad(φ))
        argmax(i -> sum(centers[i] .* p), eachindex(centers))
    end
    change = findall(diff(cell) .!= 0) .+ 1
    cells = cell[[1; change]]
    latEdge = [lat[1]; (lat[change .- 1] .+ lat[change]) ./ 2; lat[end]]
    return cells, latEdge
end

cells, latEdge = cells_along_meridian(lonCell, latCell, SECTION_LON, range(-70, 70; length = 2801))
latMid = (latEdge[1:end-1] .+ latEdge[2:end]) ./ 2
section = θ[cells, :]  # (cells along the section, nVertLevels)

# --- Figure (as in heatmap.jl) --------------------------------------------------------------------------
fig = Figure(size = figsize(:agu_double_column))
ax = Axis(fig[1, 1]; xlabel = "Latitude [°N]", ylabel = L"Depth $z$ [km]", xticks = -60:30:60, yticks = -5:0,
    title = "Along $(Int(abs(SECTION_LON)))°W, through $(length(cells)) cells × $(nVertLevels) layers",
    titlefont = :regular)
hm = heatmap!(ax, latEdge, zEdge ./ 1000, section; colormap = :cividis, colorrange = (0, 26),
    highclip = cgrad(:cividis)[end])
contour!(ax, latMid, zMid ./ 1000, section; levels = [2, 4, 8, 12, 16, 20], color = :white, linewidth = 0.6,
    labels = true, labelsize = 7, labelcolor = :white)
Colorbar(fig[1, 2], hm; label = L"Potential temperature $\theta$ [°C]", ticks = 0:5:25)
save(joinpath(OUT, "heatmap_unstructured.png"), fig)
