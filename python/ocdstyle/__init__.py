"""Ocean and Climate Dynamics lab style for matplotlib.

    import ocdstyle
    ocdstyle.use("slides")       # or "paper", "poster", "slides-dark"
    fig, ax = plt.subplots(figsize=ocdstyle.FIGSIZES["slide_full"])
    ax.plot(x, y, color=ocdstyle.COLORS["warm"])   # COLORS_DARK on "slides-dark"

Colors, cycle and sizes are generated from palette.yml (see _palette.py).
"""
from __future__ import annotations

from pathlib import Path

from ._palette import COLORS, COLORS_DARK, CYCLE, FIGSIZES, NAME, SANS, SERIF

__all__ = ["use", "register_fonts", "style_path", "COLORS", "COLORS_DARK", "CYCLE", "FIGSIZES", "KINDS"]
KINDS = ("paper", "slides", "slides-dark", "poster")

_HERE = Path(__file__).resolve().parent


def _find(sub: str) -> Path:
    """Locate bundled data: inside the installed package, or in the repo checkout."""
    for base in (_HERE, _HERE.parents[1]):
        p = base / sub
        if p.exists():
            return p
    raise FileNotFoundError(f"ocdstyle could not find {sub!r}; reinstall the package")


def register_fonts() -> None:
    """Make the bundled Source Sans 3 / Source Serif 4 fonts available to matplotlib."""
    from matplotlib import font_manager

    for ttf in sorted(_find("fonts").glob("*.ttf")):
        font_manager.fontManager.addfont(str(ttf))


def style_path(kind: str = "slides") -> Path:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}, not {kind!r}")
    for sub in ("styles", "dist/matplotlib"):
        try:
            return _find(sub) / f"ocd-{kind}.mplstyle"
        except FileNotFoundError:
            continue
    raise FileNotFoundError("ocdstyle could not find its .mplstyle files")


def use(kind: str = "slides") -> None:
    """Register the lab fonts and apply the lab style for `kind`."""
    import matplotlib.pyplot as plt

    register_fonts()
    plt.style.use(style_path(kind))
