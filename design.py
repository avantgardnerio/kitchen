"""The remodel, built on existing.py: same frame, same constants unless overridden here.

Changes so far (Brent, 2026-12-14):
  1. Raise the left window's sill so the counter runs under it (same head).
  2. Extend the window-wall counter west, under the left window.
  3. Take out the soffit along the window wall (over the sink at the right window).
  4. Knock down wall 3, with the counter leg and the soffit that ran along it.
  5. Base cabinets along the dining-side wall, meeting the window-wall counter in the corner.
"""

from build123d import *
from pathlib import Path

import existing as ex
from existing import box, part, export_glb

OUT = Path(__file__).parent

WIN_L = (ex.WIN_L[0], ex.WIN_L[1], 42.0, ex.WIN_L[3])   # sill: 36" counter + a 6" splash [memory, 2026-12-10]
COUNTER_H = 36.0          # new counters at the standard height (the old one is 35")    [assumed]
LEFT_RUN = 96.0           # cabinets down the dining-side wall, from the window wall     [assumed]

window_wall = box(-ex.EXT_T, ex.E, 0, ex.EXT_T, 0, ex.WALL_H)
for x0, x1, sill, head in (WIN_L, ex.WIN_R):
    window_wall -= box(x0, x1, -1, ex.EXT_T + 1, sill, head)
glass = [box(x0, x1, ex.EXT_T / 2 - 0.25, ex.EXT_T / 2 + 0.25, sill, head) for x0, x1, sill, head in (WIN_L, ex.WIN_R)]
counter = [box(0, ex.COUNTER_X1, 0, -ex.COUNTER_D, 0, COUNTER_H),                 # window wall, corner to corner
           box(0, ex.COUNTER_D, -ex.COUNTER_D, -LEFT_RUN, 0, COUNTER_H)]          # down the dining-side wall


def parts(with_ceiling=True):
    p = [
        part("floor", ex.floor, (0.62, 0.48, 0.32)),
        part("exterior walls", [window_wall, ex.far_wall, ex.dining_wall, ex.parlor_east], (0.85, 0.85, 0.82)),
        part("nook and stair walls", [ex.nook_east, ex.stair_wall], (0.85, 0.85, 0.82)),
        part("stairs and landing", ex.steps + [ex.landing], (0.55, 0.42, 0.3)),
        part("glass", glass, (0.55, 0.75, 0.95), 0.4),
        part("wall 1", ex.wall1, (0.95, 0.55, 0.35)),
        part("wall 2", ex.wall2, (0.95, 0.55, 0.35)),
        part("counter", counter, (0.35, 0.35, 0.38)),
        part("fridge", ex.fridge, (0.8, 0.8, 0.85)),
    ]
    if with_ceiling:
        p.append(part("vault", ex.vault, (0.95, 0.95, 0.92), 0.15))
        p.append(part("dropped ceiling", ex.dropped, (0.9, 0.88, 0.8), 0.3))
    return p


if __name__ == "__main__":
    model = Compound(children=parts(), label="design")
    export_step(model, str(OUT / "design.step"), unit=Unit.IN)
    export_glb(model, OUT / "design.glb")
    export_glb(Compound(children=parts(False)), OUT / "design_no_ceiling.glb")
    export_stl(Compound(children=parts()), str(OUT / "design.stl"))
    print(f"counter: {ex.COUNTER_X1}\" along the window wall + {LEFT_RUN - ex.COUNTER_D}\" more down the dining-side wall")
