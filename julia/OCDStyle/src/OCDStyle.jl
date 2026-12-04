"""
    OCDStyle

Ocean and Climate Dynamics lab style for Makie (CairoMakie, GLMakie, WGLMakie).

```julia
using CairoMakie, OCDStyle
set_theme!(ocd_theme(:slides))           # or :paper, :poster, :slides_dark
fig = Figure(size = figsize(:slide_full))
lines!(Axis(fig[1, 1]), x, y; color = COLORS.warm, label = L"-\\mathbf{u}\\cdot\\nabla T")
save("fig.pdf", fig)    # 1 Makie unit = 1 pt, so sizes match the slide template
```

The theme also sets Times-style math for `L"..."` strings (see [`jpo_math_fonts`](@ref)) and
saves PNGs at 300 dpi (`:paper`) or 200 dpi (the rest), like the matplotlib styles. Spines, ticks,
colorbar outlines and legend spacing match the matplotlib styles too.

Colors, cycle and sizes are generated from the style repo's `palette.yml` (see `palette.jl`).
"""
module OCDStyle

using Colors: @colorant_str
using Makie: Theme, RGBf, Vec3f
using MathTeXEngine: MathTeXEngine, FontFamily, set_texfont_family!
using MathTeXEngine.FreeTypeAbstraction: FTFont, glyph_index

export ocd_theme, figsize, jpo_math_fonts, COLORS, COLORS_DARK, CYCLE

include("palette.jl")

const DARK_CYCLE = [COLORS_DARK.cold, COLORS_DARK.warm, COLORS_DARK.teal, COLORS_DARK.gold,
    COLORS_DARK.mix, COLORS_DARK.sky, colorant"#BFC6CE"]

const FONTDIR = joinpath(@__DIR__, "..", "fonts")
fontfile(w) = joinpath(FONTDIR, "SourceSans3-$(w).ttf")
mathfile(w) = joinpath(FONTDIR, "texgyretermes-$(w).otf")

"""
    jpo_math_fonts() -> MathTeXEngine.FontFamily

Times-style math (TeX Gyre Termes) for `L"..."` strings, typeset the way AMS journals such as
JPO do it: italic variables, lowercase Greek and ∂; upright bold vectors (`\\mathbf{u}`); roman
`\\mathrm{...}`; large ∑ and ∫. Plain words outside `\$...\$` in an L-string stay in Source Sans 3,
so they match the rest of the figure. `ocd_theme` applies this; to go back to Makie's default,
call `MathTeXEngine.set_texfont_family!(MathTeXEngine.FontFamily())`.
"""
function jpo_math_fonts()
    m = mathfile("math")
    mf = FTFont(m)
    special = Dict{Char, Tuple{String, Int}}()
    add(c, g) = (i = glyph_index(mf, g); i > 0 && (special[c] = (m, i)))
    for (k, c) in enumerate("αβγδεζηθικλμνξοπρςστυφχψω")
        add(c, Char(0x1D6FC + k - 1))         # math italic Greek
    end
    add('∂', Char(0x1D715)); add('ϕ', Char(0x1D719)); add('ϵ', Char(0x1D716))
    add('∫', "integral.v1"); add('∑', "summation.v1")   # display-size operators
    fonts = Dict(:regular => mathfile("regular"), :italic => mathfile("italic"),
        :bold => mathfile("bold"), :bolditalic => mathfile("bolditalic"),
        :math => m, :sans => fontfile("Regular"))
    return FontFamily(fonts;
        font_mapping = merge(MathTeXEngine._default_font_mapping, Dict(:text => :sans)),
        font_modifiers = merge(MathTeXEngine._default_font_modifiers,
            Dict(:bf => Dict(:italic => :bold, :regular => :bold, :bolditalic => :bold))),
        special_chars = special)
end

"""
    figsize(name) -> (width, height) in Makie units (points)

`name` is a key of `FIGSIZES` (inches), e.g. `:slide_full`, `:agu_single_column`.
"""
figsize(name::Symbol) = round.(Int, 72 .* getfield(FIGSIZES, name))

"""
    ocd_theme(kind = :slides; jpo_math = true)

Makie `Theme` for `kind` ∈ (:paper, :slides, :slides_dark, :poster). Font sizes are in points:
CairoMakie saves PDF/SVG with `pt_per_unit = 1`, and PNGs at 300 dpi for `:paper` and 200 dpi
otherwise, the same as the matplotlib styles.

With `jpo_math = true` it also switches `L"..."` math to Times-style (see [`jpo_math_fonts`](@ref)).
That setting is global in MathTeXEngine, so `set_theme!()` alone doesn't undo it.
"""
function ocd_theme(kind::Symbol = :slides; jpo_math::Bool = true)
    jpo_math && set_texfont_family!(jpo_math_fonts())
    dark = kind === :slides_dark
    sz = getfield(TYPE, dark ? :slides : kind)
    fg = dark ? colorant"#FFFFFF" : COLORS.ink
    sub = dark ? colorant"#BFC6CE" : COLORS.muted
    bg = dark ? colorant"#000000" : colorant"#FFFFFF"
    lw = kind === :paper ? 1.2 : kind === :poster ? 3.5 : 2.5
    size = figsize(kind === :paper ? :agu_single_column : kind === :poster ? :poster_column : :slide_full)
    # Spines, ticks and spacing follow the matplotlib styles (matplotlib's defaults, in points),
    # so the same figure looks the same from Python and Julia.
    alw = kind === :paper ? 0.8 : 1.2   # axis line width, = axes.linewidth
    em = sz.tick                         # matplotlib sizes legend spacing in units of the font size
    axis = (; xlabelsize = sz.label, ylabelsize = sz.label, titlesize = sz.title,
        xticklabelsize = sz.tick, yticklabelsize = sz.tick, titlefont = :regular,
        xgridvisible = false, ygridvisible = false, topspinevisible = false, rightspinevisible = false,
        bottomspinecolor = sub, leftspinecolor = sub, xtickcolor = sub, ytickcolor = sub,
        spinewidth = alw, xtickwidth = alw, ytickwidth = alw, xticksize = 3.5, yticksize = 3.5,
        xticklabelpad = 3.5, yticklabelpad = 3.5, xlabelpadding = 4, ylabelpadding = 4, titlegap = 6,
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
        GeoAxis = (; titlesize = sz.title, titlefont = :regular, titlecolor = fg, titlegap = 6),
        Legend = (; framevisible = false, labelsize = sz.tick, labelcolor = fg,
            patchsize = (2em, 0.7em), rowgap = 0.5em, colgap = 2em, patchlabelgap = 0.8em,
            padding = 0.4em, margin = ntuple(_ -> 0.5em, 4)),
        # Like savefig.pad_inches (0.1 in). Makie keeps the figure size rather than cropping to
        # the content, so a little padding stands in for bbox_inches = "tight".
        figure_padding = 7,
        # 3D lighting like VTK/ParaView's default light kit: a key light 40° above the camera and
        # 10° to its right, with ambient light standing in for the kit's fill and head lights.
        # Fitted to PyVista renders of the gallery's 3D figures. Back faces are lit too (VTK's
        # two-sided lighting), so the insides of translucent isosurfaces don't render dark.
        ambient = RGBf(0.3, 0.3, 0.3), light_color = RGBf(0.58, 0.58, 0.58),
        light_direction = Vec3f(-0.13, -0.64, -0.75), camera_relative_light = true,
        Mesh = (; backlight = 1.0f0), Surface = (; backlight = 1.0f0),
        CairoMakie = (; px_per_unit = (kind === :paper ? 300 : 200) / 72, pt_per_unit = 1),
        GLMakie = (; px_per_unit = (kind === :paper ? 300 : 200) / 72),
        Colorbar = (; labelsize = sz.label, ticklabelsize = sz.tick, labelcolor = fg,
            ticklabelcolor = fg, tickcolor = sub, tickwidth = alw, ticksize = 3.5, ticklabelpad = 3.5,
            labelpadding = 4, spinewidth = alw, topspinecolor = sub, bottomspinecolor = sub,
            leftspinecolor = sub, rightspinecolor = sub),
    )
end

end # module
