"""
    OCDStyle

Ocean and Climate Dynamics lab style for Makie (CairoMakie, GLMakie, WGLMakie).

```julia
using CairoMakie, OCDStyle
set_theme!(ocd_theme(:slides))           # or :paper, :poster, :slides_dark
fig = Figure(size = figsize(:slide_full))
lines!(Axis(fig[1, 1]), x, y; color = COLORS.warm)
save("fig.pdf", fig; pt_per_unit = 1)    # 1 Makie unit = 1 pt, so sizes match the slide template
```

Colors, cycle and sizes are generated from the style repo's `palette.yml` (see `palette.jl`).
"""
module OCDStyle

using Colors: @colorant_str
using Makie: Theme

export ocd_theme, figsize, COLORS, COLORS_DARK, CYCLE

include("palette.jl")

const DARK_CYCLE = [COLORS_DARK.cold, COLORS_DARK.warm, COLORS_DARK.teal, COLORS_DARK.gold,
    COLORS_DARK.mix, COLORS_DARK.sky, colorant"#BFC6CE"]

const FONTDIR = joinpath(@__DIR__, "..", "fonts")
fontfile(w) = joinpath(FONTDIR, "SourceSans3-$(w).ttf")

"""
    figsize(name) -> (width, height) in Makie units (points)

`name` is a key of `FIGSIZES` (inches), e.g. `:slide_full`, `:agu_single_column`.
"""
figsize(name::Symbol) = round.(Int, 72 .* getfield(FIGSIZES, name))

"""
    ocd_theme(kind = :slides)

Makie `Theme` for `kind` ∈ (:paper, :slides, :slides_dark, :poster). Font sizes are in points
when the figure is saved with `pt_per_unit = 1`.
"""
function ocd_theme(kind::Symbol = :slides)
    dark = kind === :slides_dark
    sz = getfield(TYPE, dark ? :slides : kind)
    fg = dark ? colorant"#FFFFFF" : COLORS.ink
    sub = dark ? colorant"#BFC6CE" : COLORS.muted
    bg = dark ? colorant"#000000" : colorant"#FFFFFF"
    lw = kind === :paper ? 1.2 : kind === :poster ? 3.5 : 2.5
    size = figsize(kind === :paper ? :agu_single_column : kind === :poster ? :poster_column : :slide_full)
    axis = (; xlabelsize = sz.label, ylabelsize = sz.label, titlesize = sz.title,
        xticklabelsize = sz.tick, yticklabelsize = sz.tick, titlefont = :regular,
        xgridvisible = false, ygridvisible = false, topspinevisible = false, rightspinevisible = false,
        bottomspinecolor = sub, leftspinecolor = sub, xtickcolor = sub, ytickcolor = sub,
        xlabelcolor = fg, ylabelcolor = fg, xticklabelcolor = fg, yticklabelcolor = fg, titlecolor = fg,
        backgroundcolor = bg)
    return Theme(;
        fonts = (; regular = fontfile("Regular"), bold = fontfile("Bold"),
            italic = fontfile("It"), bold_italic = fontfile("BoldIt")),
        fontsize = sz.tick,
        size = size,
        textcolor = fg,
        backgroundcolor = bg,
        palette = (; color = dark ? DARK_CYCLE : CYCLE),
        linewidth = lw,
        Axis = axis,
        Lines = (; linewidth = lw),
        Legend = (; framevisible = false, labelsize = sz.tick, labelcolor = fg),
        Colorbar = (; labelsize = sz.label, ticklabelsize = sz.tick, labelcolor = fg,
            ticklabelcolor = fg, tickcolor = sub, spinewidth = 0),
    )
end

end # module
