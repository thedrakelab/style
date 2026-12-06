# Fonts

| Font | Use | License |
|---|---|---|
| Source Sans 3 | slides, posters, figures | [SIL OFL 1.1](OFL-SourceSans3.md) |
| Source Serif 4 | website headings, letterhead | [SIL OFL 1.1](OFL-SourceSerif4.md) |
| TeX Gyre Termes (+ Math) | equations in Makie figures (Times-style, as in AMS journals) | [GUST Font License](GUST-FONT-LICENSE.txt) |

Both are by Adobe ([source-sans](https://github.com/adobe-fonts/source-sans),
[source-serif](https://github.com/adobe-fonts/source-serif)). Only the weights the lab uses are
included: Regular, Italic, Semibold, Semibold Italic, Bold, Bold Italic. TeX Gyre Termes is by GUST
(the Polish TeX Users Group); it's only used inside the Makie package, so `install.sh` skips it.
matplotlib figures use matplotlib's built-in STIX fonts for math, which are also Times-style.

Install with `./install.sh`: it copies the fonts to `~/Library/Fonts` on macOS and
`~/.local/share/fonts` on Linux (then refreshes the font cache with `fc-cache`). On remote Linux
machines that only make figures you can skip it, because the Python and Julia packages load the
fonts themselves.
