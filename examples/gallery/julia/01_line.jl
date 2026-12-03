# Gallery 1: a line plot of 1D data (a time series), in the lab's Makie style.
#
#   julia --project=. -e 'using Pkg; Pkg.instantiate()'   # once, in examples/gallery/julia
#   julia --project=. 01_line.jl
using CairoMakie, OCDStyle, Statistics

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images")

# Synthetic monthly sea surface temperature anomaly: trend + seasonal cycle + slow oscillation
t = collect(1980:1/12:2025-1/12)
sst = @. 0.02 * (t - 1980) + 0.3 * sin(2π * t) + 0.12 * sin(2π * t / 3.7) - 0.4
n = length(t)
annual = [7 <= i <= n - 6 ? mean(sst[i-6:i+5]) : NaN for i in 1:n]  # centered 12-month mean
β = [ones(n) t] \ sst                                                 # linear trend
trend = round(10β[2]; digits = 1)

fig = Figure(size = figsize(:agu_single_column))
ax = Axis(fig[1, 1]; xlabel = "Year", ylabel = L"SST anomaly $\Delta T$ [K]",
    xticks = 1980:10:2020, yticks = -0.8:0.2:0.8)
hlines!(ax, 0; color = COLORS.line, linewidth = 0.8)
lines!(ax, t, sst; color = COLORS.muted, linewidth = 0.5, label = "monthly")
lines!(ax, t, annual; color = COLORS.warm, label = "12-month mean")
lines!(ax, t, β[1] .+ β[2] .* t; color = COLORS.ink, linewidth = 0.8, linestyle = :dash, label = "linear trend")
text!(ax, 1982, 0.75; text = L"$\mathrm{d}(\Delta T)/\mathrm{d}t \approx %$(trend)$ K decade$^{-1}$", align = (:left, :center))
axislegend(ax; position = :rb, patchsize = (16, 8), rowgap = 0)
xlims!(ax, 1980, 2025)
save(joinpath(OUT, "julia_01_line.png"), fig)
