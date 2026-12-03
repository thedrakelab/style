# Maintaining the lab style

Written for whoever looks after this repo next. Everything here is built from
**`palette.yml`** by **`python src/build.py`**. Never hand-edit a generated file; change the
source and rebuild.

## Setup (once)

```bash
conda create -n ocd-style -c conda-forge python=3.12 nodejs=22 pyyaml fonttools cairosvg matplotlib
conda activate ocd-style
pip install colorspacious
npm ci                      # installs pptxgenjs (the PowerPoint generator) into node_modules/
pip install -e .            # the Python package, for the example figures
./fonts/install.sh          # so LibreOffice/PowerPoint previews use the right fonts
```

Build tooling stays in Python, plus the one Node dependency (pptxgenjs). Don't add other languages.

## Everyday changes

| Change | Edit | Then |
|---|---|---|
| A color, font name, type size or figure size | `palette.yml` | `python src/check_colors.py` (for science colors), then build |
| A slide layout or the example slides | `src/pptx/talk.js` | build |
| The poster | `src/pptx/poster.js` | build |
| matplotlib / Makie / LaTeX / CSS output | the matching function in `src/build.py` | build |
| How the Makie theme is applied | `julia/OCDStyle/src/OCDStyle.jl` (hand-written) | CI tests it |
| How the Python package works | `python/ocdstyle/__init__.py` (hand-written) | `pip install -e . && python examples/demo_matplotlib.py` |
| The logo | `src/logo.py` | build |

Build, look, commit:

```bash
python src/build.py
open dist/powerpoint/OCD_Talk.pptx         # check the layouts by eye (without PowerPoint:
                                           #   soffice --headless --convert-to pdf dist/powerpoint/OCD_Talk.pptx)
python examples/demo_matplotlib.py         # check figures in examples/out/
git add -A && git commit                   # commit sources AND regenerated files together
```

Open a pull request rather than pushing to `main`. The `build` workflow rebuilds everything,
checks colors, tests the Python and Julia packages, and fails if the committed generated files
don't match `palette.yml`. Its artifacts include the built templates and example figures.

## What is generated, and from what

```
palette.yml ─┬─ src/logo.py ─────────── logo/*.svg, logo/png/*.png
             ├─ src/pptx/talk.js ──┐
             ├─ src/pptx/poster.js ┴─ src/pptx/post.py ── dist/powerpoint/*.pptx, *.potx
             └─ src/build.py ─────── dist/matplotlib/*.mplstyle   python/ocdstyle/_palette.py
                                     julia/OCDStyle/src/palette.jl  julia/OCDStyle/fonts/
                                     dist/latex/ocdstyle.sty       dist/css/ocd.css
                                     dist/swatches/*.svg
```

`src/pptx/post.py` does what the generator library can't: writes the palette and fonts into the
PowerPoint theme, adds slide numbers to the layouts, and saves the `.potx` copies.

## Things that are easy to get wrong

- **Science colors carry meaning** (see the README's Colors section). Changing what they *mean*
  breaks every existing talk; adjust shades only, and keep `src/check_colors.py` passing
  (color-blind separation and text contrast).
- **UCI gold is never a text color on white.**
- **PowerPoint previews in LibreOffice are approximate.** Before releasing a template change, open
  it in real PowerPoint.
- **Version bumps.** If you change something that alters how existing figures look, bump `version`
  in `pyproject.toml` and `julia/OCDStyle/Project.toml`, and note it in the release.
- **Fonts are copied into `julia/OCDStyle/fonts/`** because Julia packages installed from a
  subdirectory can't see files outside it. The build does this for you.

## Handing over

1. Add the new maintainer as an owner of the `thedrakelab` GitHub organization.
2. Add them to `.github/CODEOWNERS` so they're asked to review changes.
3. Walk through one change together using the table above.
