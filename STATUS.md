# Status

## Done
- 2026-12-03: first version merged. The logo and closing slide are final; the reasons for the style
  choices are in the hub repo's `decisions/2026-12-03-visual-style.md`.

- 2026-12-03: figure math switched to Times-style (AMS/JPO look): matplotlib `mathtext.fontset: stix`,
  Makie TeX Gyre Termes via MathTeXEngine. The Makie theme now also sets PNG resolution (300 dpi
  paper, 200 dpi otherwise) and `pt_per_unit = 1`. Version 0.2.0.
- 2026-12-03: figure gallery in `examples/gallery/` (Python + Julia, 5 figure types; PyVista and
  GLMakie for 3D). CI renders it in software; the committed PNGs come from Henri's Mac.

## Not yet tested
- The Julia/Makie package passes CI but hasn't been used for real figures yet.
- The LuaLaTeX `[fonts]` path of `ocdstyle.sty` (pdfLaTeX and XeLaTeX pass).
- Makie math: ∫ limits sit above/below the sign rather than to the right (MathTeXEngine layout);
  `\mathcal{F}` renders bold, so use the character ℱ directly.
- The templates in real PowerPoint (so far only rendered in LibreOffice).
