"""Demo of the lab matplotlib styles. Writes examples/out/mpl_<kind>.png.

    pip install git+https://github.com/thedrakelab/style   (or: pip install -e . in this repo)
    python examples/demo_matplotlib.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import ocdstyle

out = Path(__file__).parent / "out"
out.mkdir(exist_ok=True)
t = np.linspace(0, 10, 200)

for kind in ocdstyle.KINDS:
    ocdstyle.use(kind)
    colors = ocdstyle.COLORS_DARK if kind == "slides-dark" else ocdstyle.COLORS
    size = ocdstyle.FIGSIZES["agu_double_column" if kind == "paper" else "slide_full"]
    fig, (a, b) = plt.subplots(1, 2, figsize=size)
    for i in range(5):
        a.plot(t, np.sin(t + i) + 0.4 * i, label=f"run {i}")
    a.set(xlabel=r"Time $t$ [yr]", ylabel=r"$\Delta T$ [K]", title="Default color cycle")
    a.legend(ncol=2, loc="upper left")
    for name, y in (("warm", 1), ("cold", 0), ("mix", -1)):
        b.plot(t, y + 0.3 * np.cos(t), color=colors[name], label=name)
    b.set(xlabel=r"Time $t$ [yr]", title="Science colors")
    b.legend(loc="upper right")
    fig.savefig(out / f"mpl_{kind}.png")
    plt.close(fig)
    print("wrote", out / f"mpl_{kind}.png")
