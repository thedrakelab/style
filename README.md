# Ocean and Climate Dynamics — lab style

One place for the lab's look: colors, fonts, logo, PowerPoint talk and poster templates, and
matching figure styles for matplotlib and Makie, LaTeX colors and website CSS. Every file is
generated from [`palette.yml`](palette.yml), so changing a color or font there changes it everywhere.

None of this is a rule. Use it as a starting point, and reach for it when a shared look matters,
such as a collaborative paper or a group talk. Change anything that doesn't suit your figure.

![Ocean and Climate Dynamics logo: gold sky, a band of ice on a gentle swell, blue ocean](logo/png/horizontal.png)

## Quick start

| I want to… | Use |
|---|---|
| Make a talk | Open [`dist/powerpoint/OCD_Talk.potx`](dist/powerpoint/) (PowerPoint opens an untitled copy) |
| Make a poster | [`OCD_Poster_48x36.potx`](dist/powerpoint/) (landscape) or [`OCD_Poster_36x48.potx`](dist/powerpoint/) (portrait) |
| Style Python figures | `pip install git+https://github.com/thedrakelab/style` then `ocdstyle.use("slides")` |
| Style Julia/Makie figures | `Pkg.add(url="https://github.com/thedrakelab/style", subdir="julia/OCDStyle")` then `set_theme!(ocd_theme(:slides))` |
| Use lab colors in LaTeX | copy [`dist/latex/ocdstyle.sty`](dist/latex/) next to your `.tex`, `\usepackage{ocdstyle}`, then `\warm{…}`, `\cold{…}`, `\mixing{…}` |
| See example figures (line, heatmap, globe, 3D) | [`examples/gallery/`](examples/gallery/) |
| Use the logo | [`logo/`](logo/) (SVG) and [`logo/png/`](logo/png/) |
| Use lab colors on a web page | [`dist/css/ocd.css`](dist/css/ocd.css) |

### Install the fonts first

Slides, posters and figures use **Source Sans 3**; the website and letterhead use **Source Serif 4**.
Equations in figures are Times-style, like typeset equations in AMS journals such as JPO: italic
variables, upright bold vectors (`\mathbf{u}`), roman multi-letter subscripts (`\mathrm{sfc}`).
matplotlib uses its built-in STIX math fonts; the Makie package bundles TeX Gyre Termes.
Both are free (SIL Open Font License) and included in [`fonts/`](fonts/).

```bash
./fonts/install.sh          # macOS: ~/Library/Fonts   Linux: ~/.local/share/fonts
```

**On your Mac**, run this once so PowerPoint and Keynote have the fonts (restart them afterwards).

**On remote Linux machines** (clusters, lab workstations over SSH) you usually don't need to install
anything: the Python and Julia packages load the bundled fonts themselves, and figures render without
a display (matplotlib picks its non-interactive backend; CairoMakie needs no display). Run
`install.sh` there only if another program, such as LibreOffice or Inkscape, needs the fonts. For the
3D examples on a headless machine, see [`examples/gallery/`](examples/gallery/README.md#running-the-scripts).

Decks made from the templates already have PowerPoint's **Embed fonts in the file** option
turned on (all characters, so a collaborator can edit the text too). When you save, PowerPoint
copies the fonts from your Mac into the deck, so it looks the same on a conference laptop or a
collaborator's computer. This needs the fonts installed with `install.sh`, and it adds about
1–2 MB to the file. For a deck that didn't start from a template, turn it on in
PowerPoint ▸ Settings ▸ Save. Keynote doesn't embed fonts, so export to PDF when presenting a
Keynote deck elsewhere.

## Colors

**Identity colors** are for the logo, website, title slides and poster headers:

| | | |
|---|---|---|
| ![](dist/swatches/FFD200.svg) UCI gold `#FFD200` (logo sky) | ![](dist/swatches/FFFFFF.svg) white `#FFFFFF` (logo ice band) | ![](dist/swatches/0064A4.svg) UCI blue `#0064A4` (logo ocean) |
| ![](dist/swatches/0B1E33.svg) navy `#0B1E33` (dark backgrounds) | ![](dist/swatches/7FD1E3.svg) light teal `#7FD1E3` (secondary text on navy) | |

UCI gold is too light for text on white. Use it only as a fill or on dark backgrounds.

## PowerPoint templates

Double-click a `.potx` in Finder and PowerPoint opens an untitled copy, so the template itself is
never changed. To have the templates in PowerPoint's own gallery instead, open each one, choose
**File ▸ Save as Template…**, and keep PowerPoint's suggested folder. They then appear under
**File ▸ New from Template… ▸ Personal** (named "My Templates" in some versions). That folder is
`~/Library/Group Containers/UBF8T346G9.Office/User Content/Templates/`, which Finder may show
with `.localized` on the folder names.

To restyle a deck you already have: **Design ▸** the arrow under the theme gallery **▸ Browse
Themes…**, then pick `OCD_Talk.potx`. Check figure slides afterwards, since layouts are matched by
name.

`OCD_Talk.potx` is 16:9 and has these layouts (**Home ▸ New Slide**):

- **Talk Title**, **Talk Title (Dark)**, **Outline**, **Section Divider**, **Backup Divider**
- Figure slides: **Title + Figure**, **Figure + Annotations**, **Text + Figure**, **Two Figures**, **Figure (Dark)**
- **Key Message**, **Equation**, **Paper**, **Summary**, **Acknowledgments**, **Questions**, **Title + Text**, **Title Only**, **Blank**

Figure layouts have an optional bold **takeaway** line and a small **citation** line at the bottom.
Empty placeholders don't show when presenting, so leave them blank if unused. Slide numbers are
built into the layouts. Picture boxes keep your figure's aspect ratio; for an exact fit, make the
figure at the size in `palette.yml` (`ocdstyle.FIGSIZES["slide_full"]` and friends).

Poster templates are 48×36 in (landscape, three columns) and 36×48 in (portrait, two columns),
with type sizes set for reading from about 2 m away.

## Maintaining this repo

See [MAINTAINING.md](MAINTAINING.md). In short: edit `palette.yml` (or a generator in `src/`), run
`python src/build.py`, look at the results, commit both the source and the regenerated files.

## Licenses

Code: MIT ([LICENSE](LICENSE)). Templates and documentation: CC BY 4.0. Fonts: SIL Open Font
License 1.1 ([fonts/](fonts/)). The logo is the lab's own and is not openly licensed; please don't
use it for other groups.
