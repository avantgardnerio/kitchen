"""The remodel, built on existing.py: same frame, same constants unless overridden here.

Changes so far (Brent, 2026-12-14):
  1. Raise the left window's sill so the counter runs under it (same head).
  2. Extend the window-wall counter west, under the left window.
  3. Take out the soffit along the window wall (over the sink at the right window).
  4. Knock down wall 3, with the counter leg and the soffit that ran along it.
  5. Base cabinets along the dining-side wall, meeting the window-wall counter in the corner.
  6. Cooktop + hood centered between the windows; the dropped ceiling extended west so the hood's
     duct cover sits entirely under it.
"""

from build123d import *
from pathlib import Path

import existing as ex
from existing import box, part, export_glb

OUT = Path(__file__).parent

WIN_L = (ex.WIN_L[0], ex.WIN_L[1], 42.0, ex.WIN_L[3])   # sill: 36" counter + a 6" splash [memory, 2026-12-10]
COUNTER_H = 36.0          # new counters at the standard height (the old one is 35")    [assumed]
LEFT_RUN = 96.0           # cabinets down the dining-side wall, from the window wall     [assumed]

# Cooktop (Monogram ZHU36RSTSS spec sheet) and hood (Zephyr ZSI-E36DS guide p.12), centered between
# the windows: X = 104.75.
COOK_X = (WIN_L[1] + ex.WIN_R[0]) / 2
COOKTOP = (36.0, 20.375, 2.5)          # width, depth, setback from the wall
HOOD_W, HOOD_D, HOOD_H = 35.875, 21.9375, 12.375
COVER_W, COVER_D = 10.5625, 8.5625
HOOD_ABOVE = 30.0         # cooktop to hood bottom; the guide allows 24-34                 [assumed]
# The flat ceiling now starts this far west (it was at wall 3's dining face, X = 107), so the cover
# (X 99.5..110) sits under it with a ~2" margin. Framing ~10" more of drop is easy with wall 3 gone.
DROP_X0 = COOK_X - COVER_W / 2 - 2.5

window_wall = box(-ex.EXT_T, ex.E, 0, ex.EXT_T, 0, ex.WALL_H)
for x0, x1, sill, head in (WIN_L, ex.WIN_R):
    window_wall -= box(x0, x1, -1, ex.EXT_T + 1, sill, head)
glass = [box(x0, x1, ex.EXT_T / 2 - 0.25, ex.EXT_T / 2 + 0.25, sill, head) for x0, x1, sill, head in (WIN_L, ex.WIN_R)]
counter = [box(0, ex.COUNTER_X1, 0, -ex.COUNTER_D, 0, COUNTER_H),                 # window wall, corner to corner
           box(0, ex.COUNTER_D, -ex.COUNTER_D, -LEFT_RUN, 0, COUNTER_H)]          # down the dining-side wall

cooktop = box(COOK_X - COOKTOP[0] / 2, COOK_X + COOKTOP[0] / 2, -COOKTOP[2], -COOKTOP[2] - COOKTOP[1],
              COUNTER_H, COUNTER_H + 0.5)
hood_z = COUNTER_H + HOOD_ABOVE
canopy = loft([Plane.XY.offset(hood_z) * Pos(COOK_X, -HOOD_D / 2) * Rectangle(HOOD_W, HOOD_D),
               Plane.XY.offset(hood_z + HOOD_H) * Pos(COOK_X, -COVER_D / 2) * Rectangle(COVER_W, COVER_D)])
cover = box(COOK_X - COVER_W / 2, COOK_X + COVER_W / 2, 0, -COVER_D, hood_z + HOOD_H, ex.WALL_H)
drops = [(DROP_X0, ex.DROPS[0][1]) + ex.DROPS[0][2:]] + ex.DROPS[1:]
dropped = Part() + [box(x0, x1, y0, y1, ex.WALL_H, ex.PEAK + ex.CEIL_T) for x0, x1, y0, y1 in drops]
dropped &= ex.prism_yz(-ex.EXT_T, ex.E, [(ex.EXT_T, ex.WALL_H), (ex.RIDGE_Y, ex.PEAK), (-ex.ROOM_D - ex.EXT_T, ex.WALL_H)])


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
        part("cooktop", cooktop, (0.1, 0.1, 0.12)),
        part("hood", [canopy, cover], (0.75, 0.76, 0.78)),
    ]
    if with_ceiling:
        p.append(part("vault", ex.vault, (0.95, 0.95, 0.92), 0.15))
        p.append(part("dropped ceiling", dropped, (0.9, 0.88, 0.8), 0.3))
    return p


if __name__ == "__main__":
    model = Compound(children=parts(), label="design")
    export_step(model, str(OUT / "design.step"), unit=Unit.IN)
    export_glb(model, OUT / "design.glb")
    export_glb(Compound(children=parts(False)), OUT / "design_no_ceiling.glb")
    export_stl(Compound(children=parts()), str(OUT / "design.stl"))
    print(f"hood: centered at X = {COOK_X}, cover X {COOK_X - COVER_W / 2:.2f}..{COOK_X + COVER_W / 2:.2f}, "
          f"flat ceiling now starts at X = {DROP_X0:.2f}; hood body clears the windows by "
          f"{COOK_X - HOOD_W / 2 - WIN_L[1]:.1f}\" / {ex.WIN_R[0] - COOK_X - HOOD_W / 2:.1f}\"; "
          f"cover {ex.WALL_H - hood_z - HOOD_H:.1f}\" tall")
    print(f"counter: {ex.COUNTER_X1}\" along the window wall + {LEFT_RUN - ex.COUNTER_D}\" more down the dining-side wall")
