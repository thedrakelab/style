"""Post-process a pptxgenjs deck into a finished template.

- writes the lab palette and fonts into the theme (pptxgenjs can't)
- adds a slide-number field to every layout except those in NO_NUMBER, as a plain
  text box, so it shows on every slide, including slides added later in PowerPoint
- renames pptxgenjs's DEFAULT layout
- turns on "Embed fonts in the file" (all characters, so collaborators can edit), which
  decks made from the template inherit
- writes both <name>.pptx and <name>.potx
"""
import re
import sys
import zipfile
from pathlib import Path

NO_NUMBER = {"Talk Title", "Talk Title (Dark)", "Questions", "Poster", "DEFAULT"}
SLIDE_W_EMU = None  # read from presentation.xml


def theme_xml(xml, pal, theme_name):
    c = pal["colors"]
    ide, ne, sc = c["identity"], c["neutral"], c["science"]
    scheme = {
        "dk1": ne["ink"], "lt1": ne["white"], "dk2": ne["muted"], "lt2": ne["bg_soft"],
        "accent1": sc["warm"], "accent2": sc["cold"], "accent3": sc["mix"], "accent4": sc["gold"],
        "accent5": sc["sky"], "accent6": ide["navy"], "hlink": ide["blue"], "folHlink": sc["mix"],
    }
    for k, v in scheme.items():
        xml = re.sub(rf"<a:{k}>.*?</a:{k}>", f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>', xml, flags=re.S)
    xml = re.sub(r'<a:clrScheme name="[^"]*"', f'<a:clrScheme name="{theme_name}"', xml)
    xml = re.sub(r'<a:fontScheme name="[^"]*"', f'<a:fontScheme name="{theme_name}"', xml)
    font = pal["fonts"]["sans"]
    for part in ("majorFont", "minorFont"):
        xml = re.sub(rf'(<a:{part}><a:latin typeface=")[^"]*(")', rf"\g<1>{font}\g<2>", xml)
    xml = re.sub(r'<a:theme ([^>]*)name="[^"]*"', rf'<a:theme \1name="{theme_name}"', xml, count=1)
    return xml


def number_box(sid, color, cx, cy):
    w, h = 685800, 329184  # 0.75 x 0.36 in
    x, y = cx - 457200 - w, cy - 182880 - h
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Slide Number"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            '<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="b"/><a:lstStyle/><a:p><a:pPr algn="r"/>'
            f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum"><a:rPr lang="en-US" sz="1300">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:rPr><a:t>‹#›</a:t></a:fld></a:p></p:txBody></p:sp>')


def embed_fonts(pres):
    """Set PowerPoint's "Embed fonts in the file" option, embedding all characters."""
    pres = re.sub(r'\s(embedTrueTypeFonts|saveSubsetFonts)="[^"]*"', "", pres)
    return pres.replace("<p:presentation ", '<p:presentation embedTrueTypeFonts="1" ', 1)


def process(src, out_stem, pal, theme_name):
    zin = zipfile.ZipFile(src)
    entries = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    pres = dict(entries)["ppt/presentation.xml"].decode()
    cx, cy = map(int, re.search(r'<p:sldSz cx="(\d+)" cy="(\d+)"', pres).groups())
    muted = pal["colors"]["neutral"]["muted"]
    for potx in (False, True):
        out = Path(f"{out_stem}.{'potx' if potx else 'pptx'}")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for fn, d in entries:
                if re.match(r"ppt/theme/theme\d+\.xml$", fn):
                    d = theme_xml(d.decode(), pal, theme_name).encode()
                elif re.match(r"ppt/slideLayouts/slideLayout\d+\.xml$", fn):
                    x = d.decode()
                    name = re.search(r'<p:cSld name="([^"]*)"', x).group(1)
                    if name == "DEFAULT":
                        x = x.replace('<p:cSld name="DEFAULT"', '<p:cSld name="Default"')
                    if name not in NO_NUMBER:
                        dark = "Dark" in name
                        sid = max([int(i) for i in re.findall(r'<p:cNvPr id="(\d+)"', x)] or [1]) + 1
                        x = x.replace("</p:spTree>", number_box(sid, "A6A6A6" if dark else muted, cx, cy) + "</p:spTree>", 1)
                    d = x.encode()
                elif fn == "ppt/presentation.xml":
                    d = embed_fonts(d.decode()).encode()
                elif potx and fn == "[Content_Types].xml":
                    d = d.replace(b"presentationml.presentation.main+xml", b"presentationml.template.main+xml")
                z.writestr(fn, d)
        print("wrote", out)


if __name__ == "__main__":
    import json
    src, out_stem, pal_file = sys.argv[1:4]
    pal = json.loads(Path(pal_file).read_text())
    process(src, out_stem, pal, pal["name"])
