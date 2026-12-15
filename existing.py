"""Existing conditions: the kitchen level of 3213 Silverthorne Dr, before the remodel.

Plan, window wall at the top. Walls 1-3 are the three non-load-bearing walls in HIE letter CD63876.

    +---[L window]------[R window]---------------------------+   window wall (exterior, Y = 0)
    |                |  soffit + counter (L)  |                |
    |    dining      |3  kitchen (B)          |  breakfast     |
    |    (A)         |   ..... dropped ceiling over B and E ....| (open air down to
    |                                         |                |  the family room)
    |   dining (G)   +-------- wall 2 --------+1--stair wall---+
    |                   (niche, fridge alcove) 1 [stairs up ->]
    |                                          1
    |    parlor (C, D)                             parlor (F) |
    +---------------------------------------------------------+  far wall (exterior)

Room names and the dropped ceiling are Brent's (2026-12-14). Everything else is vaulted.

Frame: origin = floor at the inside corner of the dining-side wall and the window wall.
+X runs along the window wall toward the kitchen, -Y into the room, +Z up. Inches.

Every dimension says where it came from:
  [laser]   Brent, 2026-12-14         [tape]    Brent, 2026-12-14
  [STL]     his SketchUp model, reference/silverthorne-sketchup.stl
  [fit]     derived from laser points  [assumed] nothing measured it
"""

from build123d import *
from pathlib import Path

OUT = Path(__file__).parent

# Room
ROOM_W = 294.0      # dining-side wall -> the parlor's east wall, 24'6"     [STL]
NOOK_X1 = 307.0     # the nook runs further east, to its east wall           [STL]
ROOM_D = 278.875    # window wall -> far wall, 23'2 7/8"                    [laser]
EXT_T = 5.5         # exterior walls                                        [assumed]
INT_T = 5.0         # interior walls                                        [tape: wall 3]

# Vault: two planes meeting mid-room. Fit through (69, 111 27/32) and (104 21/32, 121 15/32);
# Brent: both planes start at the same height and meet at one peak. The STL implies 3:12 from 94".
WALL_H = 93.2       # where the vault meets the window and far walls         [fit]
PITCH = 3.24 / 12   #                                                        [fit]
RIDGE_Y = -ROOM_D / 2
PEAK = WALL_H + PITCH * ROOM_D / 2
CEIL_T = 6.0        # drawn thickness of the ceiling, not the trusses       [assumed]

# Window wall openings: (x0, x1, sill, head)
WIN_L = (27.0, 77.5, 33.0, 84.0)    # x1 [laser + tape: 77-78]; x0, sill, head [STL]
WIN_R = (132.0, 179.0, 44.0, 78.0)  # x0 [laser]; width 47, sill, head [STL]
WIN_N = (241.0, 287.0, 32.0, 77.0)  # the nook: 62" past WIN_R, 46" wide, head 6" below
                                    # the 83" soffit bottom, 45" tall [Brent]
WINDOWS = (WIN_L, WIN_R, WIN_N)
# The nook's stretch of the window wall sits 2' further out [Brent]. Where it steps out: assumed at
# wall 1's line, where the kitchen's dropped ceiling meets the nook's.
RECESS_X0, RECESS_D = 224.0, 24.0

# Wall 3 (kitchen / dining)
WALL3_X = 107.0     # dining face; the kitchen face is 112                   [laser]
WALL3_END = -69.0   # runs from the window wall to here                      [STL; Brent]

# Wall 2 (kitchen / living): a 32"-deep assembly                            [STL]
W2_Y0, W2_Y1 = -99.0, -131.0
W2_SOLID_X1 = 139.0             # full-depth block from wall 3's line to here
NICHE_X1 = 183.0                # a niche open to the kitchen over a 34" counter, X 139..183
NICHE_SILL = 34.0
UPPER = (-113.0, -131.0, 68.0, 94.0)   # upper cabinet at the back of the niche and the alcove: y0, y1, z0, z1
# The living-room face (Y = -131) is a single face in the STL, floor to vault: drawn as an INT_T wall.
FRIDGE = (185.0, 214.0, -103.0, -126.0, 66.0)   # fridge in the alcove; the STL's model pokes 1" past the wall

# Wall 1 (kitchen / entry), at the stairs                                   [STL]
WALL1_X = 219.0
WALL1_Y = (-99.0, -158.0)

# Kitchen counter and soffit: an L along the window wall and down wall 3    [STL]
COUNTER_H = 35.0
COUNTER_D = 25.5
COUNTER_X1 = 216.0
SOFFIT_Z = 83.0     # soffit bottom                                          [laser 6'11"]
SOFFIT_D = 13.0
TOP_T = 1.5         # countertop                                             [assumed]

# Sink and dishwasher: the remodel keeps both where they are (Brent, 2026-12-15), so design.py
# builds them with these too, at its own counter height.
SINK = (33.0, 19.0, 9.0, 4.0)   # bowl width, front-to-back, depth, setback from the wall   [assumed: standard]
# The setback leaves 2 1/2" of counter in front of the bowl and 3 1/4" of deck behind it for the
# faucet and air switch (Brent, 2026-12-15: 3" made the faucet too tight).
SINK_X = (WIN_R[0] + WIN_R[1]) / 2
SINK_T = 0.0625           # bowl wall                                                  [assumed]
# Bosch SHP78CM5N spec sheet: cutout 33 7/8 x 24 x 24; the unit is 33 7/8 x 23 9/16 x 23 3/4.
DW_CUTOUT_W, DW_W, DW_H, DW_D = 24.0, 23.5625, 33.875, 23.75
DW_X0 = (WIN_R[1] + COUNTER_X1) / 2 - DW_CUTOUT_W / 2   # centered between the sink window and the counter's end

# Stairs east of wall 1                                                     [STL]
STAIR_Y = (-116.0, -152.0)
STAIR_X0, STAIR_RUN, STAIR_RISE, STAIR_N = 258.0, 9.0, 8.0, 7
STAIR_WALL_Z = WALL_H  # the wall between the nook and the stairs rises from the dropped ceiling
                     # [Brent; the STL hangs it down to 57"]

# Dropped ceiling: flat over the kitchen (B: wall 3 to wall 1's line, back to wall 2's living-room
# face, over the niche and its cabinets) and the nook (E: on to its east wall, back to the stair
# wall), the same height in both [Brent]. Its height = where the vault meets the window wall [assumed].
DROPS = [(107.0, 224.0, 0.0, W2_Y1 + INT_T), (224.0, 307.0, 0.0, -116.0)]

K = WALL3_X + INT_T  # the kitchen face of wall 3, where the soffit turns


def ceiling(y):
    return WALL_H + PITCH * min(-y, ROOM_D + y)


def prism_yz(x0, x1, pts):
    """Extrude a (Y, Z) polygon from X = x0 to x1."""
    # dir: extrude follows the face normal, which flips with the polygon's winding
    return extrude(Plane.YZ.offset(x0) * Polygon(*pts, align=None), amount=x1 - x0, dir=(1, 0, 0))


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def to_ceiling(x0, x1, y0, y1, z0=0.0):
    """A wall from z0 (default the floor) up to the underside of the vault."""
    ys = sorted((y0, y1))
    pts = [(ys[0], z0), (ys[1], z0), (ys[1], ceiling(ys[1]))]
    if ys[0] < RIDGE_Y < ys[1]:
        pts.append((RIDGE_Y, PEAK))
    pts.append((ys[0], ceiling(ys[0])))
    return prism_yz(x0, x1, pts)


# Envelope
E = NOOK_X1 + INT_T   # east edge of everything
floor = [box(-EXT_T, ROOM_W + EXT_T, EXT_T, -ROOM_D - EXT_T, -1.5, 0),
         box(ROOM_W + EXT_T, E, EXT_T, STAIR_Y[1], -1.5, 0)]


def wall_y(x):
    """Inside face of the window wall at X = x."""
    return RECESS_D if x >= RECESS_X0 else 0.0


def make_window_wall(windows):
    """The window wall with its 2' step out at the nook, the windows cut through; and their glass."""
    wall = (box(-EXT_T, RECESS_X0, 0, EXT_T, 0, WALL_H)
            + box(RECESS_X0 - EXT_T, RECESS_X0, EXT_T, RECESS_D + EXT_T, 0, WALL_H)     # the return
            + box(RECESS_X0, E, RECESS_D, RECESS_D + EXT_T, 0, WALL_H))
    panes = []
    for x0, x1, sill, head in windows:
        y = wall_y(x0)
        wall -= box(x0, x1, y - 1, y + EXT_T + 1, sill, head)
        panes.append(box(x0, x1, y + EXT_T / 2 - 0.25, y + EXT_T / 2 + 0.25, sill, head))
    return wall, panes


window_wall, glass = make_window_wall(WINDOWS)
floor.append(box(RECESS_X0, E, EXT_T, RECESS_D, -1.5, 0))
far_wall = box(-EXT_T, ROOM_W + EXT_T, -ROOM_D, -ROOM_D - EXT_T, 0, WALL_H)  # openings unknown
dining_wall = to_ceiling(-EXT_T, 0, 0, -ROOM_D)                             # nothing on it [Brent]
parlor_east = to_ceiling(ROOM_W, ROOM_W + EXT_T, STAIR_Y[1], -ROOM_D)        # openings unknown [assumed]
nook_east = to_ceiling(NOOK_X1, E, 0, STAIR_Y[0]) + box(NOOK_X1, E, 0, RECESS_D, 0, WALL_H)  # open air beyond
stair_wall = to_ceiling(WALL1_X + INT_T, NOOK_X1, STAIR_Y[0], STAIR_Y[0] - INT_T, z0=STAIR_WALL_Z)
steps = [box(STAIR_X0 + i * STAIR_RUN, STAIR_X0 + (i + 1) * STAIR_RUN, *STAIR_Y, 0, (i + 1) * STAIR_RISE)
         for i in range(STAIR_N)]
# East of the nook is open air down to the family room, half a story below [Brent]: nothing drawn there.
vault = prism_yz(-EXT_T, E, [(EXT_T, WALL_H), (RIDGE_Y, PEAK), (-ROOM_D - EXT_T, WALL_H),
                                  (-ROOM_D - EXT_T, WALL_H + CEIL_T), (RIDGE_Y, PEAK + CEIL_T),
                                  (EXT_T, WALL_H + CEIL_T)])


def make_dropped(drops):
    """The flat ceiling over each (x0, x1, y0, y1), filled up to the vault, plus over the step-out."""
    d = Part() + [box(x0, x1, y0, y1, WALL_H, PEAK + CEIL_T) for x0, x1, y0, y1 in drops]
    d &= prism_yz(-EXT_T, E, [(EXT_T, WALL_H), (RIDGE_Y, PEAK), (-ROOM_D - EXT_T, WALL_H)])
    return d + box(RECESS_X0, NOOK_X1, 0, RECESS_D, WALL_H, WALL_H + CEIL_T)   # flat over the step-out [assumed]


dropped = make_dropped(DROPS)

# The three walls coming out
wall3 = to_ceiling(WALL3_X, K, 0, WALL3_END)
wall2 = [
    to_ceiling(WALL3_X, W2_SOLID_X1, W2_Y0, W2_Y1),
    to_ceiling(W2_SOLID_X1, WALL1_X, W2_Y1 + INT_T, W2_Y1),
]
wall1 = to_ceiling(WALL1_X, WALL1_X + INT_T, *WALL1_Y)

def make_sink(counter_h):
    """The bowl under a counter at counter_h, and the hole it needs in that counter."""
    w, d, depth, back = SINK
    cut = box(SINK_X - w / 2, SINK_X + w / 2, -back, -back - d, counter_h - depth, counter_h + 1)
    bowl = (box(SINK_X - w / 2, SINK_X + w / 2, -back, -back - d, counter_h - depth, counter_h)
            - box(SINK_X - w / 2 + SINK_T, SINK_X + w / 2 - SINK_T, -back - SINK_T, -back - d + SINK_T,
                  counter_h - depth + SINK_T, counter_h + 1))
    return cut, bowl


def make_dishwasher(counter_h):
    """Its cutout under the top, the unit, and the dark parts of its face: the 800 Series pocket
    handle near the top and a toe kick.                                    [approximate: photos]"""
    cut = box(DW_X0, DW_X0 + DW_CUTOUT_W, 0, -COUNTER_D, 0, counter_h - TOP_T)
    mid, front = DW_X0 + DW_CUTOUT_W / 2, -COUNTER_D
    unit = box(mid - DW_W / 2, mid + DW_W / 2, front + DW_D, front, 0, DW_H)
    dark = [box(mid - 6.0, mid + 6.0, front, front - 0.05, DW_H - 3.5, DW_H - 2.0),
            box(mid - DW_W / 2, mid + DW_W / 2, front, front - 0.05, 0, 4.0)]
    return cut, unit, dark


# Kitchen fit-out: the L of base cabinets under a countertop, with the sink and dishwasher in it
counter = [box(K, COUNTER_X1, 0, -COUNTER_D, 0, COUNTER_H),
           box(K, K + COUNTER_D, -COUNTER_D, WALL3_END, 0, COUNTER_H)]
sink_cut, sink = make_sink(COUNTER_H)
dw_cut, dishwasher, dw_dark = make_dishwasher(COUNTER_H)
counter[0] -= sink_cut
counter[0] -= dw_cut
below = box(-50, 400, 50, -400, -1, COUNTER_H - TOP_T)
bases = [c & below for c in counter]
tops = [c - below for c in counter]
# Wall 2's niche beside the fridge: base cabinets under a counter, and a wall cabinet across the back
# of the niche and over the fridge. Both stop at the living-room wall.
w2_back = W2_Y1 + INT_T
bases.append(box(W2_SOLID_X1, NICHE_X1, W2_Y0, w2_back, 0, NICHE_SILL - TOP_T))
tops.append(box(W2_SOLID_X1, NICHE_X1, W2_Y0, w2_back, NICHE_SILL - TOP_T, NICHE_SILL))
uppers = [box(W2_SOLID_X1, WALL1_X, UPPER[0], w2_back, UPPER[2], UPPER[3])]
# Wall cabinets along the L, hung under the soffit (Brent, 2026-12-15): either side of the sink
# window on the window wall, and down wall 3.                                   [assumed: 12" x 30"]
L_UPPER_D, L_UPPER_H = 12.0, 30.0
l_z0 = SOFFIT_Z - L_UPPER_H
uppers += [box(K, WIN_R[0], 0, -L_UPPER_D, l_z0, SOFFIT_Z),
           box(WIN_R[1], COUNTER_X1, 0, -L_UPPER_D, l_z0, SOFFIT_Z),
           box(K, K + L_UPPER_D, -L_UPPER_D, WALL3_END, l_z0, SOFFIT_Z)]
# Right of the niche, in wall 2's solid block: a white closet, one big cabinet behind a coat-closet
# door, with the wall carrying on above it (Brent, 2026-12-15).
CLOSET_H = 80.0           # a standard door                                            [assumed]
closet = box(WALL3_X, W2_SOLID_X1, W2_Y0, w2_back, 0, CLOSET_H)
wall2[0] -= closet
soffit = [box(K, COUNTER_X1, 0, -SOFFIT_D, SOFFIT_Z, WALL_H),
          box(K, K + SOFFIT_D, -SOFFIT_D, WALL3_END, SOFFIT_Z, WALL_H)]
fridge = box(FRIDGE[0], FRIDGE[1], FRIDGE[2], FRIDGE[3], 0, FRIDGE[4])


def part(label, shapes, color, alpha=1.0):
    c = Compound(list(shapes) if isinstance(shapes, list) else [shapes])
    c.label, c.color = label, Color(*color, alpha)
    return c


def parts(with_ceiling=True):
    """Fresh each time: Compound(children=...) re-parents its children, so they can't be shared."""
    p = [
        part("floor", floor, (0.62, 0.48, 0.32)),
        part("exterior walls", [window_wall, far_wall, dining_wall, parlor_east], (0.85, 0.85, 0.82)),
        part("nook and stair walls", [nook_east, stair_wall], (0.85, 0.85, 0.82)),
        part("stairs", steps, (0.55, 0.42, 0.3)),
        part("glass", glass, (0.55, 0.75, 0.95), 0.4),
        part("wall 1", wall1, (0.95, 0.55, 0.35)),
        part("wall 2", wall2, (0.95, 0.55, 0.35)),
        part("wall 3", wall3, (0.95, 0.55, 0.35)),
        part("base cabinets", bases, (0.66, 0.50, 0.34)),     # design.py's WOOD: shaker doors in the viewer
        part("wall cabinets", uppers, (0.66, 0.50, 0.34)),
        part("closet", closet, (0.97, 0.97, 0.96)),          # one tall door with a knob in the viewer
        part("countertop", tops, (0.35, 0.35, 0.38)),
        part("sink", sink, (0.78, 0.78, 0.82)),
        part("dishwasher", dishwasher, (0.78, 0.78, 0.82)),
        part("dishwasher handle and kick", dw_dark, (0.1, 0.1, 0.12)),
        part("soffit", soffit, (0.75, 0.72, 0.65)),
        part("fridge", fridge, (0.8, 0.8, 0.85)),
    ]
    if with_ceiling:
        p.append(part("vault", vault, (0.95, 0.95, 0.92), 0.15))
        p.append(part("dropped ceiling", dropped, (0.9, 0.88, 0.8), 0.3))
    return p


def export_glb(compound, path):
    """glTF defaults metallicFactor to 1, which renders everything dark: make the materials matte."""
    import json, struct
    export_gltf(compound, str(path), unit=Unit.IN, binary=True)
    data = Path(path).read_bytes()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    for m in doc.get("materials", []):
        m.setdefault("pbrMetallicRoughness", {}).update(metallicFactor=0.0, roughnessFactor=0.9)
    js = json.dumps(doc).encode()
    js += b" " * (-len(js) % 4)
    rest = data[20 + n:]
    Path(path).write_bytes(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + len(rest))
                           + struct.pack("<I", len(js)) + b"JSON" + js + rest)


if __name__ == "__main__":
    model = Compound(children=parts(), label="existing")
    export_step(model, str(OUT / "existing.step"), unit=Unit.IN)
    export_glb(model, OUT / "existing.glb")
    export_glb(Compound(children=parts(False)), OUT / "existing_no_ceiling.glb")
    export_stl(Compound(children=parts()), str(OUT / "existing.stl"))   # inches, like the reference
    print(f"vault: {WALL_H}\" at the walls, {PITCH * 12:.2f}:12, peak {PEAK:.1f}\" at Y = {RIDGE_Y:.1f}")
    gap = WIN_R[0] - WIN_L[1]
    print(f"between the windows: {gap}\" (midpoint X = {(WIN_L[1] + WIN_R[0]) / 2}); soffit turns at X = {K}")
