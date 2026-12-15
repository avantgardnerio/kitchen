"""Render images/ with f3d (apt install f3d). Run existing.py first."""

import subprocess
from pathlib import Path

OUT = Path(__file__).parent
M = 0.0254


def gl(x, y, z):
    """Model inches (Z up) -> glTF metres (Y up, model +Y is glTF -Z)."""
    return f"{x * M:.3f},{z * M:.3f},{-y * M:.3f}"


def camera(pos, focal, up="0,1,0", angle=30):
    return [f"--camera-position={gl(*pos)}", f"--camera-focal-point={gl(*focal)}",
            f"--camera-view-up={up}", f"--camera-view-angle={angle}"]


views = [
    ("iso", "existing_no_ceiling.glb", camera((620, -600, 480), (150, -130, 20))),     # from over the parlor
    ("window_wall", "existing.glb", camera((40, -95, 62), (130, 0, 75), angle=75)),   # standing in the dining room (G)
    ("plan", "existing_no_ceiling.glb", camera((165, -140, 1300), (165, -140, 0), up="0,0,-1", angle=17)),
]

(OUT / "images").mkdir(exist_ok=True)
for name, src, cam in views:
    subprocess.run([
        "f3d", str(OUT / src), "--resolution=1400,1000", "--background-color=1,1,1",
        "--translucency-support", "-a", "--light-intensity=1.6", *cam,
        f"--output={OUT / 'images' / f'{name}.png'}",
    ], check=True, stderr=subprocess.DEVNULL)
    print(OUT / "images" / f"{name}.png")
