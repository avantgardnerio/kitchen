"""Overlay sections of existing.stl (black) on Brent's SketchUp STL (red) -> images/compare.png.

The reference is in SketchUp's frame; REF_SHIFT moves it into ours. Run existing.py first.
"""

import struct
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).parent
REF_SHIFT = np.array([467.0, 25.0, 79.0])   # SketchUp -> ours: the dining wall, window wall and floor at 0


def load(path):
    data = Path(path).read_bytes()
    if data[:5] == b"solid" and b"facet" in data[:300]:
        v = [list(map(float, l.split()[1:])) for l in data.decode().splitlines() if l.strip().startswith("vertex")]
        return np.array(v).reshape(-1, 3, 3)
    n, = struct.unpack("<I", data[80:84])
    dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(data[84:84 + 50 * n], dtype=dt)["v"].astype(float)


def section(tris, axis, value):
    """Segments where the plane (coordinate `axis` == value) cuts the triangles, in the other two coords."""
    keep = [i for i in range(3) if i != axis]
    d = tris[:, :, axis] - value
    out = []
    for t, dd in zip(tris, d):
        pts = [t[i] + (t[(i + 1) % 3] - t[i]) * (dd[i] / (dd[i] - dd[(i + 1) % 3]))
               for i in range(3) if (dd[i] < 0) != (dd[(i + 1) % 3] < 0)]
        if len(pts) == 2:
            out.append(np.array(pts)[:, keep])
    return out


ours = load(OUT / "existing.stl")
ref = load(OUT / "reference" / "silverthorne-sketchup.stl") + REF_SHIFT
c = ref.mean(1)
ref = ref[(c[:, 0] > -10) & (c[:, 0] < 230) & (c[:, 1] < 10) & (c[:, 1] > -290) & (c[:, 2] > -2)]

cuts = [("plan at 60\"", 2, 60, (-10, 230), (-290, 10)),
        ("plan at 88\" (soffit)", 2, 88, (-10, 230), (-290, 10)),
        ("section at X = 180 (looking toward the dining room)", 0, 180, (-290, 10), (-5, 140))]
fig, axes = plt.subplots(1, 3, figsize=(24, 9), dpi=90)
for ax, (title, axis, value, xl, yl) in zip(axes, cuts):
    for segs, color, lw in ((section(ref, axis, value), "tab:red", 4), (section(ours, axis, value), "k", 1.2)):
        for s in segs:
            ax.plot(s[:, 0], s[:, 1], color=color, lw=lw, alpha=0.6 if color != "k" else 1)
    ax.set_title(title); ax.set_aspect("equal"); ax.set_xlim(*xl); ax.set_ylim(*yl); ax.grid(lw=0.3)
axes[0].plot([], [], "tab:red", lw=4, alpha=0.6, label="SketchUp STL"); axes[0].plot([], [], "k", label="existing.py")
axes[0].legend(loc="lower right")
(OUT / "images").mkdir(exist_ok=True)
fig.savefig(OUT / "images" / "compare.png", bbox_inches="tight")
print(OUT / "images" / "compare.png")
