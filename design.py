"""The remodel, built on existing.py: same frame, same constants unless overridden here.

Changes so far (Brent, 2026-12-14):
  1. Raise the left window's sill so the counter runs under it (same head).
  2. Extend the window-wall counter west, under the left window.
  3. Take out the soffit along the window wall (over the sink at the right window).
  4. Knock down wall 3, with the counter leg and the soffit that ran along it.
  5. Base cabinets along the dining-side wall, meeting the window-wall counter in the corner.
  6. Cooktop + hood shifted right so the duct cover sits entirely under the existing dropped ceiling.
  7. Wall 2 out (with its niche counter, upper cabinet and the fridge alcove), an island in its place,
     between two matching full-height end walls: wall 1 trimmed to the island's depth, and a copy of
     it at the west end on wall 3's old line. Brent: keep the support and keep it symmetrical.
  8. A standard 33" single-bowl undermount sink centered on the right window.
  9. An oven tower on the dining-side wall, past the end of the base run: the Advantium over the wall
     oven, topping out at the outer wall height (where the vault starts) instead of following the slope.
     The appliances sit between a drawer base and a wall cabinet, not inside a tall cabinet.
 10. The fridge beside it, in place of the last 36" of the base run.
 11. Wall cabinets along the window wall (between the windows and the hood) and the dining-side wall,
     plus one over the fridge, all topping out at the outer wall height.
 12. The dishwasher right of the sink, centered under the wall cabinet there.
 13. Full-height cabinets either side of the nook window, filling the 2' step-out flush with the
     rest of the window wall.
 14. A bench seat under the nook window, between those cabinets.
 15. The kitchen's dropped ceiling extended toward the parlor, out to the far edge of the island walls.
 16. Stools along the island's seating side, painted drywall on its back (cheaper than an oak panel;
     Brent, 2026-12-14), a stainless sink bowl, and the fridge's four doors and handles.
 17. A quartz backsplash from the counters up to the wall cabinets, window sills and hood.
 18. Fillers at both inside corners and beside the fridge, so doors and pulls clear what's next to them.
 19. A tall pull-down faucet behind the sink (Rachel's pick: high arc, weighted pull-down sprayer).

Finishes (Rachel's "Kitchen colors" doc, 2026-12-14): white shaker uppers, wood shaker lowers, white
quartz with a little sparkle, solid oak floor finished in place, creamy light-yellow walls, rounded
brushed-nickel pulls, Delft blue accents (her dishes and tiles). The tall cabinets are white (Brent,
2026-12-14).
"""

from build123d import *
from pathlib import Path

import existing as ex
from existing import box, part, export_glb

OUT = Path(__file__).parent

WIN_L = (ex.WIN_L[0], ex.WIN_L[1], 42.0, ex.WIN_L[3])   # sill: 36" counter + a 6" splash [memory, 2026-12-10]
COUNTER_H = 36.0          # new counters at the standard height (the old one is 35")    [assumed]
LEFT_RUN = 96.0           # cabinets down the dining-side wall, from the window wall     [assumed]
# Oven tower: both GE install guides call for a 30"-oven cabinet, ~33" wide. The appliance faces are
# placeholders; take the cutout heights from the paper install guides.             [approximate]
TOWER = (33.0, 24.0)
FACES = [(18.0, 47.0), (50.0, 70.0)]    # wall oven, Advantium: bottom, top of each face  [approximate]
# Wall cabinets: 12" deep, 18" above the counter, up to the outer wall height        [assumed: standard]
UPPER_D, UPPER_Z0 = 12.0, 36.0 + 18.0
MIN_UPPER = 9.0           # skip gaps narrower than the narrowest stock cabinet         [assumed]
# Bosch SHP78CM5N spec sheet: cutout 33 7/8 x 24 x 24; the unit is 33 7/8 x 23 9/16 x 23 3/4.
DW_CUTOUT_W, DW_W, DW_H, DW_D = 24.0, 23.5625, 33.875, 23.75
SINK_BASE_W = 36.0        # the cabinet the 33" sink sits in, centered on it         [assumed: standard]
# Bosch B36CL80ENS spec sheet: cutout 72 x 36 x 25 (incl. 1" airflow); 35 5/8" wide, 24" deep
# without doors, 28 3/4" with them.
FRIDGE_CUTOUT_W, FRIDGE_W, FRIDGE_H, FRIDGE_D, FRIDGE_DOORS, FRIDGE_AIR = 36.0, 35.625, 72.0, 24.0, 4.75, 1.0

# Cooktop (Monogram ZHU36RSTSS spec sheet) and hood (Zephyr ZSI-E36DS guide p.12), shifted right
# from the windows' midpoint (X = 104.75) until the duct cover clears the flat ceiling's edge.
COOKTOP = (36.0, 20.375, 2.5)          # width, depth, setback from the wall
HOOD_W, HOOD_D, HOOD_H = 35.875, 21.9375, 12.375
COVER_W, COVER_D = 10.5625, 8.5625
HOOD_ABOVE = 28.0         # cooktop to hood bottom: the guide allows 24-34, and the standard cover
                          # needs >= 28.5" from hood bottom to ceiling (p.12)          [assumed]
# Island where wall 2 was: cabinets on the kitchen side, seating overhang toward the parlor.
ISLAND_X = (ex.K, ex.WALL1_X)  # between the end walls                                    [assumed]
ISLAND_Y0 = ex.W2_Y0           # kitchen-side face where wall 2's was
ISLAND_CAB_D = 24.0            # base cabinets                                            [assumed]
ISLAND_TOP_D = 36.0            # top, including a 12" seating overhang                     [assumed]
TOP_T = 1.5

# Finish colors, sampled from Rachel's photos; web/viewer.js keys its textures on them.     [approximate]
WOOD = (0.66, 0.50, 0.34)       # lower cabinets
WHITE = (0.97, 0.97, 0.97)      # wall and tall cabinets
TRIM = (0.96, 0.96, 0.95)       # painted panels in the cabinets' white, with no doors
WOOD_PANEL = (0.66, 0.50, 0.36) # plain panels in the lower cabinets' wood, with no doors
KICK = (0.11, 0.09, 0.08)       # toe kick, the same black web/viewer.js paints under base doors
KICK_H = 4.0                    # and the same height                                  [assumed: standard]
STEEL = (0.78, 0.78, 0.82)      # the dishwasher's color, reused for the sink
NICKEL = (0.75, 0.76, 0.78)     # the hood's color, reused for handles and stool frames
SEAT = (0.55, 0.45, 0.35)       # the bench's color
QUARTZ = (0.93, 0.93, 0.91)
CREAM = (0.96, 0.91, 0.72)      # walls

SINK = (33.0, 19.0, 9.0, 4.0)   # bowl width, front-to-back, depth, setback from the wall   [assumed: standard]
# The setback leaves 2 1/2" of counter in front of the bowl and 3 1/4" of deck behind it for the
# faucet and air switch (Brent, 2026-12-15: 3" made the faucet too tight).
SINK_X = (ex.WIN_R[0] + ex.WIN_R[1]) / 2

REVEAL = 0.25             # cover to the edge of the flat ceiling                       [assumed]
COOK_X = ex.DROPS[0][0] + REVEAL + COVER_W / 2

window_wall, glass = ex.make_window_wall((WIN_L, ex.WIN_R, ex.WIN_N))
counter = [box(0, ex.COUNTER_X1, 0, -ex.COUNTER_D, 0, COUNTER_H),                 # window wall, corner to corner
           box(0, ex.COUNTER_D, -ex.COUNTER_D, -(LEFT_RUN - FRIDGE_CUTOUT_W), 0, COUNTER_H)]  # dining-side wall
sink_w, sink_d, sink_depth, sink_back = SINK
tower_y = -LEFT_RUN
# The appliances stack in the open between a drawer base below and a wall cabinet above, rather
# than behind a tall cabinet's face (Brent, 2026-12-15); white trim fills the width between.
tower = [box(0, TOWER[1], tower_y, tower_y - TOWER[0], 0, FACES[0][0]),
         box(0, TOWER[1], tower_y, tower_y - TOWER[0], FACES[-1][1], ex.WALL_H)]
housing = box(0, TOWER[1], tower_y, tower_y - TOWER[0], FACES[0][0], FACES[-1][1])
# Each face: a stainless door with a black-glass control strip along the top, a black-glass window
# and a bar handle across it.                                                         [approximate: photos]
CONTROL_H, WINDOW_INSET, HANDLE_DROP = 3.5, 4.0, 6.0
HANDLE_OUT, HANDLE_T = 1.25, 0.75       # bar handles here and on the fridge: standoff, thickness
ty0, ty1 = tower_y - 1.5, tower_y - TOWER[0] + 1.5
fx = TOWER[1] + 0.5
faces, face_glass, face_handles = [], [], []
for z0, z1 in FACES:
    faces.append(box(TOWER[1], fx, ty0, ty1, z0, z1))
    face_glass += [box(fx, fx + 0.05, ty0 - 0.5, ty1 + 0.5, z1 - CONTROL_H, z1 - 0.5),
                   box(fx, fx + 0.05, ty0 - WINDOW_INSET, ty1 + WINDOW_INSET, z0 + 3.0, z1 - CONTROL_H - HANDLE_DROP - 2.0)]
    face_handles.append(box(fx + 0.05, fx + 0.05 + HANDLE_OUT, ty0 - 3.0, ty1 + 3.0,
                            z1 - CONTROL_H - HANDLE_DROP, z1 - CONTROL_H - HANDLE_DROP + HANDLE_T))
fridge_y = -(LEFT_RUN - FRIDGE_CUTOUT_W / 2)       # centered in its cutout, against the oven tower
dw_x0 = (ex.WIN_R[1] + ex.COUNTER_X1) / 2 - DW_CUTOUT_W / 2   # under the wall cabinet right of the sink window
assert dw_x0 >= SINK_X + SINK_BASE_W / 2, "dishwasher would hit the sink base"
counter[0] -= box(dw_x0, dw_x0 + DW_CUTOUT_W, 0, -ex.COUNTER_D, 0, COUNTER_H - TOP_T)
dw_mid = dw_x0 + DW_CUTOUT_W / 2
dishwasher = box(dw_mid - DW_W / 2, dw_mid + DW_W / 2, -ex.COUNTER_D + DW_D, -ex.COUNTER_D, 0, DW_H)
# Its face: the 800 Series pocket handle near the top and a dark toe kick.            [approximate: photos]
dw_front = -ex.COUNTER_D
dw_dark = [box(dw_mid - 6.0, dw_mid + 6.0, dw_front, dw_front - 0.05, DW_H - 3.5, DW_H - 2.0),
           box(dw_mid - DW_W / 2, dw_mid + DW_W / 2, dw_front, dw_front - 0.05, 0, 4.0)]
hood_x = (COOK_X - HOOD_W / 2, COOK_X + HOOD_W / 2)
taken = sorted([WIN_L[:2], ex.WIN_R[:2], hood_x])     # window-wall stretches with no room for uppers
spans, x = [], 0.0
for a, b in taken + [(ex.COUNTER_X1, ex.COUNTER_X1)]:
    if a - x >= MIN_UPPER:
        spans.append((x, a))
    x = max(x, b)
uppers = [box(a, b, 0, -UPPER_D, UPPER_Z0, ex.WALL_H) for a, b in spans]
uppers.append(box(0, UPPER_D, -UPPER_D, -(LEFT_RUN - FRIDGE_CUTOUT_W), UPPER_Z0, ex.WALL_H))  # dining-side wall
nook_talls = [box(ex.RECESS_X0, ex.WIN_N[0], ex.RECESS_D, 0, 0, ex.WALL_H),
              box(ex.WIN_N[1], ex.NOOK_X1, ex.RECESS_D, 0, 0, ex.WALL_H)]
BENCH_H = 18.0            # seat height                                               [assumed: standard]
bench = box(ex.WIN_N[0], ex.WIN_N[1], ex.RECESS_D, 0, 0, BENCH_H)
# Its face, from the spec sheet p.2: French doors over the top 33 1/2", two freezer drawers below.
FRIDGE_FRENCH = 33.5
FRIDGE_MID_DRAWER = 13.0  # the middle drawer's height                              [approximate: photo]
FRIDGE_GAP = 0.25
fx0, fx1 = FRIDGE_AIR + FRIDGE_D, FRIDGE_AIR + FRIDGE_D + FRIDGE_DOORS
fy0, fy1 = fridge_y + FRIDGE_W / 2, fridge_y - FRIDGE_W / 2
fz_french, fz_mid = FRIDGE_H - FRIDGE_FRENCH, FRIDGE_H - FRIDGE_FRENCH - FRIDGE_MID_DRAWER
g = FRIDGE_GAP / 2
fridge = [box(FRIDGE_AIR, fx0, fy0, fy1, 0, FRIDGE_H),
          box(fx0, fx1, fy0, fridge_y + g, fz_french + g, FRIDGE_H),             # French doors
          box(fx0, fx1, fridge_y - g, fy1, fz_french + g, FRIDGE_H),
          box(fx0, fx1, fy0, fy1, fz_mid + g, fz_french - g),                    # drawers
          box(fx0, fx1, fy0, fy1, 0, fz_mid - g)]
handles = [box(fx1, fx1 + HANDLE_OUT, fridge_y + 1.5 + HANDLE_T, fridge_y + 1.5, fz_french + 6, FRIDGE_H - 6),
           box(fx1, fx1 + HANDLE_OUT, fridge_y - 1.5, fridge_y - 1.5 - HANDLE_T, fz_french + 6, FRIDGE_H - 6),
           box(fx1, fx1 + HANDLE_OUT, fy0 - 4, fy1 + 4, fz_french - 2.5, fz_french - 2.5 + HANDLE_T),
           box(fx1, fx1 + HANDLE_OUT, fy0 - 4, fy1 + 4, fz_mid - 2.5, fz_mid - 2.5 + HANDLE_T)]
uppers.append(box(0, TOWER[1], -(LEFT_RUN - FRIDGE_CUTOUT_W), -LEFT_RUN, FRIDGE_H + 1, ex.WALL_H))  # over the fridge
counter[0] -= box(SINK_X - sink_w / 2, SINK_X + sink_w / 2, -sink_back, -sink_back - sink_d,
                  COUNTER_H - sink_depth, COUNTER_H + 1)
SINK_T = 0.0625           # bowl wall                                                  [assumed]
sink = (box(SINK_X - sink_w / 2, SINK_X + sink_w / 2, -sink_back, -sink_back - sink_d, COUNTER_H - sink_depth, COUNTER_H)
        - box(SINK_X - sink_w / 2 + SINK_T, SINK_X + sink_w / 2 - SINK_T, -sink_back - SINK_T, -sink_back - sink_d + SINK_T,
              COUNTER_H - sink_depth + SINK_T, COUNTER_H + 1))

END_Y = (ISLAND_Y0, ISLAND_Y0 - ISLAND_TOP_D)
end_walls = [ex.to_ceiling(ex.WALL1_X, ex.WALL1_X + ex.INT_T, *END_Y),     # wall 1, trimmed
             ex.to_ceiling(ex.WALL3_X, ex.K, *END_Y)]                     # its twin on wall 3's line
drops = [ex.DROPS[0][:3] + (END_Y[1],)] + ex.DROPS[1:]
dropped = ex.make_dropped(drops)
PANEL_T = 0.75
island_base = box(*ISLAND_X, ISLAND_Y0, ISLAND_Y0 - ISLAND_CAB_D + PANEL_T, 0, COUNTER_H - TOP_T)
island_back = box(*ISLAND_X, ISLAND_Y0 - ISLAND_CAB_D + PANEL_T, ISLAND_Y0 - ISLAND_CAB_D, 0, COUNTER_H - TOP_T)
# Counter stools on the seating side: ~26" per seat, seats 25" up for the 36" counter.   [assumed: standard]
STOOL_PITCH, STOOL_R, SEAT_Z, SEAT_T = 26.0, 7.5, 25.0, 2.0
n_stools = int((ISLAND_X[1] - ISLAND_X[0]) // STOOL_PITCH)
stool_y = ISLAND_Y0 - ISLAND_TOP_D - 4.0          # tucked half under the overhang      [assumed]
seats, frames = [], []
for i in range(n_stools):
    x = ISLAND_X[0] + (ISLAND_X[1] - ISLAND_X[0]) * (i + 0.5) / n_stools
    up = (Align.CENTER, Align.CENTER, Align.MIN)
    seats.append(Pos(x, stool_y, SEAT_Z) * Cylinder(STOOL_R, SEAT_T, align=up))
    frames += [Pos(x, stool_y, 0) * Cylinder(8.0, 1.0, align=up),               # base
               Pos(x, stool_y, 1.0) * Cylinder(1.0, SEAT_Z - 1.0, align=up),     # post
               Pos(x, stool_y, 9.0) * Torus(6.5, 0.4)]                           # footring
island_top = box(*ISLAND_X, ISLAND_Y0, ISLAND_Y0 - ISLAND_TOP_D, COUNTER_H - TOP_T, COUNTER_H)
# The perimeter counters are solid blocks: split each into its cabinets and its top.
below = box(-50, 400, 50, -400, -1, COUNTER_H - TOP_T)
bases = [c & below for c in counter]
tops = [c - below for c in counter]
# Fillers (Brent, 2026-12-15): a plain strip where a run meets another run's face at an inside
# corner, and where it meets the fridge, which stands proud of both runs. Without one, a door
# hinged on that side swings its face and pull into the neighbor.               [assumed: 3", standard]
FILLER = 3.0
FRIDGE_Y = -(LEFT_RUN - FRIDGE_CUTOUT_W)       # the dining-side runs end here
def carve(cabs, regions):
    fill = []
    for r in regions:
        for i, c in enumerate(cabs):
            f = c & r
            if f.volume > 1e-6:
                fill.append(f)
                cabs[i] = c - r
    return fill
base_fillers = carve(bases, [
    box(ex.COUNTER_D, ex.COUNTER_D + FILLER, 0, -ex.COUNTER_D, -1, COUNTER_H),        # window wall, at the corner
    box(0, ex.COUNTER_D, -ex.COUNTER_D, -ex.COUNTER_D - FILLER, -1, COUNTER_H),       # dining side, at the corner
    box(0, ex.COUNTER_D, FRIDGE_Y + FILLER, FRIDGE_Y, -1, COUNTER_H)])               # dining side, at the fridge
kick_zone = box(-50, 400, 50, -400, -1, KICK_H)
filler_kicks = [f & kick_zone for f in base_fillers]                    # so the kick runs unbroken
base_fillers = [f - kick_zone for f in base_fillers]
upper_fillers = carve(uppers, [
    box(UPPER_D, UPPER_D + FILLER, 0, -UPPER_D, UPPER_Z0 - 1, ex.WALL_H + 1),
    box(0, UPPER_D, -UPPER_D, -UPPER_D - FILLER, UPPER_Z0 - 1, ex.WALL_H + 1),
    box(0, UPPER_D, FRIDGE_Y + FILLER, FRIDGE_Y, UPPER_Z0 - 1, ex.WALL_H + 1)])
cooktop = box(COOK_X - COOKTOP[0] / 2, COOK_X + COOKTOP[0] / 2, -COOKTOP[2], -COOKTOP[2] - COOKTOP[1],
              COUNTER_H, COUNTER_H + 0.5)
# Its five elements, scaled off the owner's manual's power-sharing drawing (p.8, 36" model; the
# outline there is 28 px/in both ways): center from the left and rear edges, and the inner ring's
# diameter. The two left ones sync for a griddle.                            [approximate: drawing]
ELEMENTS = [(6.4, 5.4, 7.2), (6.4, 14.0, 7.2),      # left rear, left front
            (18.0, 7.4, 10.9),                      # center
            (29.5, 5.4, 6.2), (29.3, 14.0, 9.1)]    # right rear, right front
RING_W = 0.2
ring_x0, ring_y0 = COOK_X - COOKTOP[0] / 2, -COOKTOP[2]
up = (Align.CENTER, Align.CENTER, Align.MIN)
rings = [Pos(ring_x0 + dx, ring_y0 - dy, COUNTER_H + 0.5) * (Cylinder(d / 2, 0.02, align=up)
                                                           - Cylinder(d / 2 - RING_W, 0.02, align=up))
         for dx, dy, d in ELEMENTS]
hood_z = COUNTER_H + HOOD_ABOVE
canopy = loft([Plane.XY.offset(hood_z) * Pos(COOK_X, -HOOD_D / 2) * Rectangle(HOOD_W, HOOD_D),
               Plane.XY.offset(hood_z + HOOD_H) * Pos(COOK_X, -COVER_D / 2) * Rectangle(COVER_W, COVER_D)])
cover = box(COOK_X - COVER_W / 2, COOK_X + COVER_W / 2, 0, -COVER_D, hood_z + HOOD_H, ex.WALL_H)
# Quartz backsplash (Brent, 2026-12-15): a slab on the wall from the counter up to whatever is above
# it: a wall cabinet, a window sill or the hood. A gap too narrow for a cabinet takes the higher of
# its neighbors, so the hood's panel runs over to the window (Brent).             [assumed: 3/4" slab]
SPLASH_T = 0.75
over = sorted([(a, b, UPPER_Z0) for a, b in spans]
              + [(*WIN_L[:2], WIN_L[2]), (*ex.WIN_R[:2], ex.WIN_R[2]), (*hood_x, hood_z)])
runs = []
for (a, b, z), nxt in zip(over, over[1:] + [(ex.COUNTER_X1, ex.COUNTER_X1, UPPER_Z0)]):
    runs.append((a, b, z))
    if nxt[0] > b:
        runs.append((b, nxt[0], max(z, nxt[2])))
splash = [box(a, min(b, ex.COUNTER_X1), 0, -SPLASH_T, COUNTER_H, z) for a, b, z in runs if a < ex.COUNTER_X1]
splash.append(box(0, SPLASH_T, -SPLASH_T, -(LEFT_RUN - FRIDGE_CUTOUT_W), COUNTER_H, UPPER_Z0))  # dining-side wall
# Faucet: a post, a gooseneck arching over the bowl, the pull-down sprayer head hanging from its end
# and a lever on the right. The counterweight hangs under the sink, out of sight. The disposal's air
# switch sits on its left (Brent, 2026-12-15).                                      [approximate: typical]
FAUCET_ARC_Z = 12.0       # counter to where the post turns into the arc
FAUCET_REACH = 9.0        # post to the sprayer's center: the arc's diameter
FAUCET_R, SPOUT_R, HEAD_R, HEAD_L = 1.1, 0.7, 0.85, 3.5
AIR_SWITCH_R, AIR_SWITCH_H = 0.65, 0.375           # a low-profile button (Brent)
AIR_SWITCH_DX = sink_w / 4                          # left of the faucet, halfway to the bowl's edge (Brent)
faucet_y = -(SPLASH_T + sink_back) / 2              # centered on the deck behind the bowl
arc_z, arc_r = COUNTER_H + FAUCET_ARC_Z, FAUCET_REACH / 2
up = (Align.CENTER, Align.CENTER, Align.MIN)
faucet = [Pos(SINK_X, faucet_y, COUNTER_H) * Cylinder(FAUCET_R, 1.5, align=up),             # base
          Pos(SINK_X, faucet_y, COUNTER_H) * Cylinder(SPOUT_R, FAUCET_ARC_Z, align=up),     # post
          (Pos(SINK_X, faucet_y - arc_r, arc_z) * Rot(0, 90, 0) * Torus(arc_r, SPOUT_R))
          & box(SINK_X - 2, SINK_X + 2, 1, faucet_y - FAUCET_REACH - 2, arc_z, arc_z + arc_r + 2),  # gooseneck
          Pos(SINK_X, faucet_y - FAUCET_REACH, arc_z - HEAD_L) * Cylinder(HEAD_R, HEAD_L, align=up),  # sprayer
          box(SINK_X + SPOUT_R - 0.1, SINK_X + 3.5, faucet_y + 0.3, faucet_y - 0.3, COUNTER_H + 5, COUNTER_H + 5.6),  # lever
          Pos(SINK_X - AIR_SWITCH_DX, faucet_y, COUNTER_H) * Cylinder(AIR_SWITCH_R, AIR_SWITCH_H, align=up)]  # air switch


def parts(with_ceiling=True):
    p = [
        part("floor", ex.floor, (0.62, 0.48, 0.32)),
        part("exterior walls", [window_wall, ex.far_wall, ex.dining_wall, ex.parlor_east], CREAM),
        part("nook and stair walls", [ex.nook_east, ex.stair_wall], CREAM),
        part("stairs", ex.steps, (0.55, 0.42, 0.3)),
        part("glass", glass, (0.55, 0.75, 0.95), 0.4),
        part("island end walls", end_walls, (0.95, 0.55, 0.35)),
        part("base cabinets", bases + [island_base], WOOD),
        part("island back drywall", island_back, CREAM),
        part("sink", sink, STEEL),
        part("faucet", faucet, NICKEL),
        part("fridge handles", handles, NICKEL),
        part("stool seats", seats, SEAT),
        part("stool frames", frames, NICKEL),
        part("countertops", tops + [island_top], QUARTZ),
        part("backsplash", splash, QUARTZ),
        part("fridge", fridge, (0.8, 0.8, 0.85)),
        part("dishwasher", dishwasher, (0.78, 0.78, 0.82)),
        part("dishwasher handle and kick", dw_dark, (0.1, 0.1, 0.12)),
        part("nook tall cabinets", nook_talls, WHITE),
        part("bench", bench, (0.55, 0.45, 0.35)),
        part("wall cabinets", uppers, WHITE),
        part("base fillers", base_fillers, WOOD_PANEL),
        part("filler toe kicks", filler_kicks, KICK),
        part("wall fillers", upper_fillers, TRIM),
        part("oven tower cabinets", tower, WHITE),
        part("oven and Advantium trim", housing, TRIM),
        part("oven and Advantium doors", faces, (0.8, 0.8, 0.85)),
        part("oven and Advantium glass", face_glass, (0.1, 0.1, 0.12)),
        part("oven and Advantium handles", face_handles, NICKEL),
        part("cooktop", cooktop, (0.1, 0.1, 0.12)),
        part("cooktop rings", rings, (0.55, 0.55, 0.57)),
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
          f"flat ceiling starts at X = {ex.DROPS[0][0]}; hood body clears the windows by "
          f"{COOK_X - HOOD_W / 2 - WIN_L[1]:.1f}\" / {ex.WIN_R[0] - COOK_X - HOOD_W / 2:.1f}\"; "
          f"cover {ex.WALL_H - hood_z - HOOD_H:.1f}\" tall")
    print(f"sink: centered at X = {SINK_X}, bowl X {SINK_X - SINK[0] / 2}..{SINK_X + SINK[0] / 2}; "
          f"counter between the cooktop and the sink: {SINK_X - SINK[0] / 2 - COOK_X - COOKTOP[0] / 2:.1f}\"")
    print("wall cabinets on the window wall: " + ", ".join(f"X {a:.1f}..{b:.1f} ({b - a:.1f}\")" for a, b in spans))
    print(f"dishwasher: X {dw_x0}..{dw_x0 + DW_CUTOUT_W}; {dw_x0 - SINK_X - SINK_BASE_W / 2}\" from the sink base, "
          f"{ex.COUNTER_X1 - dw_x0 - DW_CUTOUT_W}\" to the end of the counter")
    print("nook tall cabinets: " + ", ".join(f"{w:.0f}\" wide" for w in
          (ex.WIN_N[0] - ex.RECESS_X0, ex.NOOK_X1 - ex.WIN_N[1])) + f", {ex.RECESS_D:.0f}\" deep")
    print(f"island: {ISLAND_X[1] - ISLAND_X[0]}\" x {ISLAND_TOP_D}\" top, {ISLAND_CAB_D}\" cabinets; "
          f"aisle to the window-wall counter: {-ISLAND_Y0 - ex.COUNTER_D}\"")
    print(f"counter: {ex.COUNTER_X1}\" along the window wall + {LEFT_RUN - ex.COUNTER_D}\" more down the dining-side wall")
