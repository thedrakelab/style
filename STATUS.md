# Status

## Done
- 2026-12-03: first version merged. The logo and closing slide are final; the reasons for the style
  choices are in the hub repo's `decisions/2026-12-03-visual-style.md`.

- 2026-12-03: figure math switched to Times-style (AMS/JPO look): matplotlib `mathtext.fontset: stix`,
  Makie TeX Gyre Termes via MathTeXEngine. The Makie theme now also sets PNG resolution (300 dpi
  paper, 200 dpi otherwise) and `pt_per_unit = 1`. Version 0.2.0.
- 2026-12-03: figure gallery in `examples/gallery/` (Python + Julia, 5 figure types; PyVista and
  GLMakie for 3D). CI renders it in software; the committed PNGs come from Henri's Mac.
- 2026-12-04: gallery restructured as templates: scripts named by figure (`heatmap.py`,
  `heatmap_unstructured.py`, …), each with Data and Figure sections; all synthetic data and meshes
  in one `synthetic_data` module per language; images in `images/python/` and `images/julia/`.
  Every figure has a structured-grid and an MPAS-like unstructured-mesh version.
- 2026-12-04: the four globe examples plot real model data: GFDL-ESM4 (CMIP6 on Google Cloud) for the
  structured ones, E3SM (oQU240 MPAS-Ocean mesh, ne30pg2 topography; E3SM's LCRC data server) for
  the unstructured ones. Download scripts in `examples/gallery/data/`; CI downloads before rendering.
- 2026-12-03: OCDStyle 0.3.0 matches the matplotlib styles more closely (padding 0.1 in, spine and
  tick sizes, colorbar outline, legend spacing, GeoAxis title) and uses 3D lighting fitted to
  PyVista renders (key light 40° up, 10° right; two-sided, like VTK).
  mplstyles: tick width = spine width.
- 2026-12-04: setup docs written for macOS (PowerPoint, fonts) and remote Linux (figures only);
  Windows instructions dropped. The PowerPoint templates now have "Embed fonts in the file" on
  (`embedTrueTypeFonts`, all characters), set in `src/pptx/post.py`.

## Not yet tested
- The Julia/Makie package passes CI but hasn't been used for real figures yet.
- The LuaLaTeX `[fonts]` path of `ocdstyle.sty` (pdfLaTeX and XeLaTeX pass).
- Makie math: ∫ limits sit above/below the sign rather than to the right (MathTeXEngine layout);
  `\mathcal{F}` renders bold, so use the character ℱ directly.
- The templates in real PowerPoint (so far only rendered in LibreOffice), including the
  Save as Template / Browse Themes steps in the README on PowerPoint for Mac, and that a deck made
  from the template keeps the embed-fonts setting.
