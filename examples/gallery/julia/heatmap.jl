# Heatmap of 2D data: a latitude-depth section with labeled contours.
#
# Your own data: replace the Data section, e.g.
#     ds = NCDataset("section.nc"); lat, z, θ = ds["lat"][:], ds["z"][:], ds["theta"][:, :]    # θ[lat, z]
#
#   julia --project=. heatmap.jl      # from examples/gallery/julia
using CairoMakie, OCDStyle
include("synthetic_data.jl")

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images", "julia")

# --- Data (synthetic; replace with your own) --------------------------------------------------------
lat = range(-70, 70; length = 141)  # °N
z = range(-5000, 0; length = 101)   # m
θ = potential_temperature.(lat, z')  # °C, size (lat, z)

# --- Figure ---------------------------------------------------------------------------------------------
fig = Figure(size = figsize(:agu_double_column))
ax = Axis(fig[1, 1]; xlabel = "Latitude [°N]", ylabel = L"Depth $z$ [km]", xticks = -60:30:60, yticks = -5:0)
hm = heatmap!(ax, lat, z ./ 1000, θ; colormap = :cividis, colorrange = (0, 26), highclip = cgrad(:cividis)[end])
contour!(ax, lat, z ./ 1000, θ; levels = [2, 4, 8, 12, 16, 20], color = :white, linewidth = 0.6,
    labels = true, labelsize = 7, labelcolor = :white)
Colorbar(fig[1, 2], hm; label = L"Potential temperature $\theta$ [°C]", ticks = 0:5:25)
save(joinpath(OUT, "heatmap.png"), fig)
