# Demo of the lab Makie theme. Writes examples/out/makie_<kind>.png.
#
#   julia --project=@ocd -e 'using Pkg; Pkg.develop(path="julia/OCDStyle"); Pkg.add("CairoMakie")'
#   julia --project=@ocd examples/demo_makie.jl
using CairoMakie, OCDStyle

out = joinpath(@__DIR__, "out")
mkpath(out)
t = range(0, 10; length = 200)

for kind in (:paper, :slides, :slides_dark, :poster)
    set_theme!(ocd_theme(kind))
    colors = kind === :slides_dark ? COLORS_DARK : COLORS
    fig = Figure()
    a = Axis(fig[1, 1]; xlabel = "Time t [yr]", ylabel = "ΔT [K]", title = "Default color cycle")
    for i in 0:4
        lines!(a, t, sin.(t .+ i) .+ 0.4i; label = "run $i")
    end
    axislegend(a; position = :lt, nbanks = 2)
    b = Axis(fig[1, 2]; xlabel = "Time t [yr]", title = "Science colors")
    for (name, y) in ((:warm, 1), (:cold, 0), (:mix, -1))
        lines!(b, t, y .+ 0.3 .* cos.(t); color = getfield(colors, name), label = String(name))
    end
    axislegend(b; position = :rt)
    save(joinpath(out, "makie_$(kind).png"), fig; px_per_unit = 2)
    println("wrote ", joinpath(out, "makie_$(kind).png"))
end
set_theme!()
