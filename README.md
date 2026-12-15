# kitchen

The kitchen level of 3213 Silverthorne Dr, modeled in code so the remodel can be designed against
measured reality.

**[Walk through it in the browser](https://avantgardnerio.github.io/kitchen/web/)** (three.js; `web/`). Locally:
`python3 -m http.server` here, then open `/web/`. Looks are keyed by part color, so a
new part color needs an entry in `LOOKS` in `web/viewer.js`.

Finishes follow Rachel's "Kitchen colors" doc: white shaker uppers, oak shaker lowers, white quartz counters and backsplash,
oak strip floor, cream walls, brushed-nickel pulls. Textures in `web/tex/` are CC0:
[WoodFloor051](https://ambientcg.com/view?id=WoodFloor051) and [Metal009](https://ambientcg.com/view?id=Metal009)
from ambientCG, [oak_veneer_01](https://polyhaven.com/a/oak_veneer_01) and
[beige_wall_001](https://polyhaven.com/a/beige_wall_001) from Poly Haven. The quartz and the shaker doors
are drawn in code.

| | Plan, ceiling off | From over the parlor | From the parlor |
|---|---|---|---|
| **existing** | ![](images/existing_plan.png) | ![](images/existing_iso.png) | ![](images/existing_window_wall.png) |
| **design** | ![](images/design_plan.png) | ![](images/design_iso.png) | ![](images/design_window_wall.png) |

**Status:** existing conditions done; `design.py` has the first changes (left window raised, counter
extended under it, window-wall soffit out, wall 3 gone). Walls 1–3 (orange) are the three non-load-bearing walls in
HIE letter CD63876. The new design comes next.

Rooms (Brent's names): **dining** west of wall 3 and wall 2; **kitchen** between them, plus the
breakfast **nook** east of wall 1; **parlor** south of wall 2. The kitchen and the nook share a flat
dropped ceiling at 93.2"; the dining room and parlor are under the vault. The stairs are drawn
from the STL; east of the nook is open air down to the family room. The dining-side wall has no
openings; any in the parlor and far walls aren't modeled.

## Where the numbers come from

Every dimension in `existing.py` is a named constant tagged with its source:

- **[laser] / [tape]**: Brent, 2026-12-14. These override the STL where they disagree.
- **[STL]**: Brent's SketchUp model, `reference/silverthorne-sketchup.stl`. This is the baseline.
- **[fit]**: derived from laser points. The vault is two planes at 3.24:12 that meet the walls at
  93.2", fitted through two clean points on the window side. The 137" "peak" reading was discarded.
- **[assumed]**: nothing measured it. These include the exterior wall thickness, and the far and
  dining walls, whose openings aren't modeled.

`images/compare.png` overlays sections of this model (black) on the SketchUp STL (red). The windows
and wall 3 are meant to differ from the STL, because the laser readings replaced its numbers there.

## Frame

The origin is the floor at the inside corner of the dining-side wall and the window wall. +X runs
along the window wall toward the kitchen, −Y goes into the room, +Z is up. Units are inches. To
move the SketchUp STL into this frame, add (467, 25, 79).

## Files

| File | What |
|---|---|
| `existing.py` | The model ([build123d](https://github.com/gumyr/build123d)). Running it writes `existing.step`, `existing.glb`, `existing_no_ceiling.glb` and `existing.stl` (inches). |
| `design.py` | The remodel, built on `existing.py`'s constants and shapes. Writes `design.*` the same way. |
| `render.py` | Regenerates `images/` with [f3d](https://f3d.app). |
| `compare.py` | Overlays sections on the SketchUp STL → `images/compare.png`. |
| `reference/` | Brent's SketchUp export ("Download → STL" from SketchUp Go), as received. |

```
/workspace/open-oswst/.venv/bin/python existing.py   # build123d 0.10.0 lives in that venv
/workspace/open-oswst/.venv/bin/python design.py
python3 render.py
python3 -I compare.py
```
