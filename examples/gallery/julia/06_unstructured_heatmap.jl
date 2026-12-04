# Gallery 6: the heatmap of example 2, from data on an unstructured (MPAS-like) mesh.
#
# The same latitude-depth section of potential temperature, but the model holds it in hexagonal
# cells (unstructured in the horizontal) with ordinary layers (structured in the vertical). The
# section runs down a meridian and takes each value from the cell the meridian passes through, so
# the columns have the uneven widths of the cells it crosses. The vertical stays structured, so
# heatmap and contour work as in example 2.
#
#   julia --project=. 06_unstructured_heatmap.jl    # from examples/gallery/julia
using CairoMakie, OCDStyle
include("mpas_like_mesh.jl")

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images")

const SECTION_LON = -30.0  # the meridian of the section [°]

# --- Mesh and data: cells in the horizontal, layers in the vertical -----------------------------
mesh = mpas_like_mesh(5)  # ~240-km cells; with real output, read these from the mesh file
nVertLevels = 50
zEdge = range(-5000, 0; length = nVertLevels + 1)  # layer interfaces [m]
zMid = (zEdge[1:end-1] .+ zEdge[2:end]) ./ 2
# Synthetic potential temperature (same formula as 02_heatmap.jl), at each cell center and layer
θ = [1 + 25cos(φ)^2 * exp(z / (600 + 400cos(2φ)^2)) for φ in mesh.latCell, z in zMid]

# --- The section: the cells the meridian passes through -------------------------------------------
# A point lies in the cell whose center is nearest, so walk down the meridian and note each change.
lat = range(-70, 70; length = 2801)
centers = [(cos(φ) * cos(λ), cos(φ) * sin(λ), sin(φ)) for (λ, φ) in zip(mesh.lonCell, mesh.latCell)]
cell = map(lat) do φ
    p = (cosd(φ) * cosd(SECTION_LON), cosd(φ) * sind(SECTION_LON), sind(φ))
    argmax(i -> sum(centers[i] .* p), eachindex(centers))
end
new = findall(diff(cell) .!= 0) .+ 1
cells = cell[[1; new]]                                              # cells along the section, south to north
latEdge = [lat[1]; (lat[new .- 1] .+ lat[new]) ./ 2; lat[end]]      # where it crosses cell edges
latMid = (latEdge[1:end-1] .+ latEdge[2:end]) ./ 2
section = θ[cells, :]  # (cells along the section, nVertLevels)

# --- Plot (as in 02_heatmap.jl) -------------------------------------------------------------------
fig = Figure(size = figsize(:agu_double_column))
ax = Axis(fig[1, 1]; xlabel = "Latitude [°N]", ylabel = L"Depth $z$ [km]", xticks = -60:30:60, yticks = -5:0,
    title = "Along $(Int(abs(SECTION_LON)))°W, through $(length(cells)) cells × $(nVertLevels) layers",
    titlefont = :regular)
hm = heatmap!(ax, latEdge, zEdge ./ 1000, section; colormap = :cividis, colorrange = (0, 26),
    highclip = cgrad(:cividis)[end])
contour!(ax, latMid, zMid ./ 1000, section; levels = [2, 4, 8, 12, 16, 20], color = :white, linewidth = 0.6,
    labels = true, labelsize = 7, labelcolor = :white)
Colorbar(fig[1, 2], hm; label = L"Potential temperature $\theta$ [°C]", ticks = 0:5:25)
save(joinpath(OUT, "julia_06_unstructured_heatmap.png"), fig)
