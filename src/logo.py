"""Generate the placeholder lab logo (mark + wordmarks) from palette.yml.

The mark is a circle: UCI-gold sky, a band of ice riding one long, gentle swell,
and UCI-blue ocean below (the cryosphere between atmosphere and ocean). Text is converted to outlines, so
the SVGs render identically without the fonts installed.

Outputs: logo/*.svg and logo/png/*.png
"""
from pathlib import Path
import math
import yaml
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = Path(__file__).resolve().parents[1]
PAL = yaml.safe_load((ROOT / "palette.yml").read_text())
ID, NE = PAL["colors"]["identity"], PAL["colors"]["neutral"]
OUT = ROOT / "logo"


# Mark geometry (100 x 100 box): one long swell; the ice band sits on it
ICE_TOP, ICE_THICKNESS, SWELL_AMP, SWELL_PHASE = 43.0, 11.0, 3.0, -0.3


def swell(y0, n=160):
    return [(-10 + 120 * i / n, y0 + SWELL_AMP * math.sin(2 * math.pi * (-10 + 120 * i / n) / 100 - 0.0 + SWELL_PHASE))
            for i in range(n + 1)]


def poly(pts):
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + " Z"


def mark_group(mono=None):
    """SVG <g> for the 100x100 mark.

    mono=None: color (gold sky, ice band, blue ocean). mono="RRGGBB": one-color version with the
    ice band knocked out (transparent), for single-color printing or embossing.
    """
    top, bot = swell(ICE_TOP), swell(ICE_TOP + ICE_THICKNESS)
    sky = [(-10, -10), (110, -10)] + top[::-1]
    ice = top + bot[::-1]
    sea = bot + [(110, 110), (-10, 110)]
    sky_c, ice_c, sea_c = (mono, None, mono) if mono else (ID["gold"], ID["ice"], ID["blue"])
    out = ['<defs><clipPath id="c"><circle cx="50" cy="50" r="50"/></clipPath></defs>',
           '<g clip-path="url(#c)">',
           f'<path d="{poly(sky)}" fill="#{sky_c}"/>']
    if ice_c:
        out.append(f'<path d="{poly(ice)}" fill="#{ice_c}"/>')
    out += [f'<path d="{poly(sea)}" fill="#{sea_c}"/>', "</g>"]
    return "\n".join(out)


def text_path(text, font_file, size, x, y, fill, tracking=0.0):
    """Outline `text` at baseline (x, y) in SVG units; returns (svg, advance_width)."""
    f = TTFont(font_file)
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    scale = size / f["head"].unitsPerEm
    d, cursor = [], 0.0
    for ch in text:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (scale, 0, 0, -scale, x + cursor, y)))
        d.append(pen.getCommands())
        cursor += hmtx[g][0] * scale + tracking * size
    return f'<path d="{" ".join(d)}" fill="#{fill}"/>', cursor - tracking * size


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" '
            f'width="{w:.1f}" height="{h:.1f}">\n{body}\n</svg>\n')


def main():
    OUT.mkdir(exist_ok=True)
    serif = ROOT / "fonts" / "SourceSerif4-Semibold.ttf"
    files = {}
    files["mark.svg"] = svg(100, 100, mark_group())
    files["mark-white.svg"] = svg(100, 100, mark_group(mono="FFFFFF"))
    files["mark-ink.svg"] = svg(100, 100, mark_group(mono=NE["ink"]))

    name = PAL["name"]
    for suffix, txt in (("", NE["ink"]), ("-white", "FFFFFF")):
        m = mark_group() if suffix == "" else mark_group()  # color mark on both
        # Horizontal: mark + one line of text
        t, w = text_path(name, serif, 46, 124, 66, txt)
        files[f"horizontal{suffix}.svg"] = svg(124 + w + 4, 100, f'<g>{m}</g>\n{t}')
        # Stacked: mark left, two lines
        a, b = "Ocean and", "Climate Dynamics"
        t1, w1 = text_path(a, serif, 40, 122, 44, txt)
        t2, w2 = text_path(b, serif, 40, 122, 88, txt)
        files[f"stacked{suffix}.svg"] = svg(122 + max(w1, w2) + 4, 100, f"<g>{m}</g>\n{t1}\n{t2}")

    for fn, s in files.items():
        (OUT / fn).write_text(s)

    # Favicon: the mark on its own
    (OUT / "favicon.svg").write_text(files["mark.svg"])

    try:
        import cairosvg
        png = OUT / "png"
        png.mkdir(exist_ok=True)
        for fn in files:
            for px in ((512,) if fn.startswith("mark") else (1600,)):
                stem = fn[:-4]
                kw = {"output_width": px}
                cairosvg.svg2png(bytestring=files[fn].encode(), write_to=str(png / f"{stem}.png"), **kw)
    except ImportError:
        print("cairosvg not installed; skipped PNGs")


if __name__ == "__main__":
    main()
