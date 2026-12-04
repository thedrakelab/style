# Line plot of 1D data: a monthly time series with a running mean and a linear trend.
#
# Your own data: replace the Data section, e.g.
#     ds = NCDataset("sst.nc"); t, sst = ds["year"][:], ds["sst_anomaly"][:]
#
#   julia --project=. -e 'using Pkg; Pkg.instantiate()'   # once, in examples/gallery/julia
#   julia --project=. line.jl
using CairoMakie, OCDStyle, Statistics
include("synthetic_data.jl")

set_theme!(ocd_theme(:paper))
OUT = joinpath(@__DIR__, "..", "images", "julia")

# --- Data (synthetic; replace with your own) --------------------------------------------------------
t, sst = sst_anomaly_timeseries()  # time [yr], SST anomaly [K]

# --- Analysis -------------------------------------------------------------------------------------------
n = length(t)
annual = [7 <= i <= n - 6 ? mean(sst[i-6:i+5]) : NaN for i in 1:n]  # centered 12-month mean
β = [ones(n) t] \ sst                                                 # linear trend
trend = round(10β[2]; digits = 1)

# --- Figure ---------------------------------------------------------------------------------------------
fig = Figure(size = figsize(:agu_single_column))
ax = Axis(fig[1, 1]; xlabel = "Year", ylabel = L"SST anomaly $\Delta T$ [K]",
    xticks = 1980:10:2020, yticks = -0.8:0.2:0.8)
hlines!(ax, 0; color = COLORS.line, linewidth = 0.8)
lines!(ax, t, sst; color = COLORS.muted, linewidth = 0.5, label = "monthly")
lines!(ax, t, annual; color = COLORS.warm, label = "12-month mean")
lines!(ax, t, β[1] .+ β[2] .* t; color = COLORS.ink, linewidth = 0.8, linestyle = :dash, label = "linear trend")
text!(ax, 1982, 0.75; text = L"$\mathrm{d}(\Delta T)/\mathrm{d}t \approx %$(trend)$ K decade$^{-1}$", align = (:left, :center))
axislegend(ax; position = :rb)
xlims!(ax, 1980, 2025)
save(joinpath(OUT, "line.png"), fig)
