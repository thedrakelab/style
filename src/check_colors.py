"""Check the science colors for color-vision-deficiency separation and text contrast.

Usage: python src/check_colors.py   (needs: pip install colorspacious pyyaml)
Fails (exit 1) if warm/cold/mix fall below the thresholds.
"""
import itertools, sys
from pathlib import Path
import numpy as np
import yaml
from colorspacious import cspace_convert, deltaE

MIN_DELTA_E = 15.0   # CAM02-UCS distance between core colors, any vision type
MIN_CONTRAST = 4.5   # WCAG contrast of core colors against white

pal = yaml.safe_load((Path(__file__).parents[1] / "palette.yml").read_text())
sci = pal["colors"]["science"]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255

def lum(c):
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

vision = {"normal": None, **{t: {"name": "sRGB1+CVD", "cvd_type": t + "anomaly", "severity": 100}
                              for t in ("deuter", "prot", "trit")}}
ok = True
core = ["warm", "cold", "mix"]
for name, cvd in vision.items():
    sim = {k: rgb(sci[k]) if cvd is None else np.clip(cspace_convert(rgb(sci[k]), cvd, "sRGB1"), 0, 1) for k in core}
    for a, b in itertools.combinations(core, 2):
        d = deltaE(sim[a], sim[b], input_space="sRGB1")
        flag = "" if d >= MIN_DELTA_E else "  <-- too close"
        ok &= d >= MIN_DELTA_E
        print(f"{name:>8}  {a:>4} vs {b:<4} dE = {d:5.1f}{flag}")
for k in core:
    c = 1.05 / (lum(rgb(sci[k])) + 0.05)
    ok &= c >= MIN_CONTRAST
    print(f"contrast on white  {k:<4} {c:4.1f}:1" + ("" if c >= MIN_CONTRAST else "  <-- too low"))
sys.exit(0 if ok else 1)
