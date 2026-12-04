# Gallery 2: a heatmap of 2D data (a latitude-depth section) with labeled contours.
#
#   julia --project=. 02_heatmap.jl      # from examples/gallery/julia
using CairoMakie, OCDStyle

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images")

# Synthetic zonal-mean potential temperature: warm thermocline bowl over cold abyssal water
lat = range(-70, 70; length = 141)
z = range(-5000, 0; length = 101)
θ = [1 + 25cosd(φ)^2 * exp(zz / (600 + 400cosd(2φ)^2)) for φ in lat, zz in z]

fig = Figure(size = figsize(:agu_double_column))
ax = Axis(fig[1, 1]; xlabel = "Latitude [°N]", ylabel = L"Depth $z$ [km]", xticks = -60:30:60, yticks = -5:0)
hm = heatmap!(ax, lat, z ./ 1000, θ; colormap = :cividis, colorrange = (0, 26), highclip = cgrad(:cividis)[end])
contour!(ax, lat, z ./ 1000, θ; levels = [2, 4, 8, 12, 16, 20], color = :white, linewidth = 0.6,
    labels = true, labelsize = 7, labelcolor = :white)
Colorbar(fig[1, 2], hm; label = L"Potential temperature $\theta$ [°C]", ticks = 0:5:25)
save(joinpath(OUT, "julia_02_heatmap.png"), fig)
