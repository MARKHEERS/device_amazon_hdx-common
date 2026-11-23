#!/usr/bin/env python3
"""Mjolnir boot animation v7: the hammer Mark picked (Meshy community model, CC0) as a 2D plate.

hammer_base.png = the hammer cut out onto black, hammer_glow.png = the recessed panels behind the
knotwork. The loop pulses a blue backlight through those recesses (the silver knotwork stays metal,
silhouetted). Then the lightning strike / light burst from bootanim_post.py.
"""
import os, shutil, sys, zipfile, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bootanim_post as bp

SRC = "/mnt/c/AI/PROJECT/FIRE_HDX/bootanimation"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/builder/bootanim_out"
W, H, FPS, LOOP = bp.W, bp.H, bp.FPS, bp.LOOP
bp.HIT = (453, 196)
bp.DIST = np.hypot(bp.XX - bp.HIT[0], bp.YY - bp.HIT[1])
BLUE = np.array([45, 130, 255], dtype=np.float32)
CYAN = np.array([170, 215, 255], dtype=np.float32)

HAMMER_FRAC = 0.29                 # hammer height as a fraction of the full-screen frame (a bit smaller)
# Crop the hammer out of its source canvas, scale it to HAMMER_FRAC of the frame and centre it, so the
# animation fills the whole 1200x1920 screen (no letterbox border).
_base = Image.open(f"{SRC}/hammer_base.png").convert("RGB")
_glow = Image.open(f"{SRC}/hammer_glow.png").convert("L")
_lum = np.asarray(_base.convert("L"))
_ys, _xs = np.where(_lum > 10)
_x0, _x1, _y0, _y1 = int(_xs.min()), int(_xs.max()), int(_ys.min()), int(_ys.max())
_cb = _base.crop((_x0, _y0, _x1 + 1, _y1 + 1))
_cg = _glow.crop((_x0, _y0, _x1 + 1, _y1 + 1))
_nh = int(H * HAMMER_FRAC)
_nw = max(1, round(_cb.width * (_nh / _cb.height)))
_ox, _oy = (W - _nw) // 2, (H - _nh) // 2

def _place(img, mode):
    cv = Image.new(mode, (W, H), 0)
    cv.paste(img.resize((_nw, _nh), Image.LANCZOS), (_ox, _oy))
    return np.asarray(cv, dtype=np.float32)

B = _place(_cb, "RGB")
G = _place(_cg, "L") / 255
bp.HIT = (W // 2, _oy + int(_nh * 0.02))
bp.DIST = np.hypot(bp.XX - bp.HIT[0], bp.YY - bp.HIT[1])
G3 = G[..., None]
HALO = (bp.blur(G, 5) * 0.50 + bp.blur(G, 22) * 0.55 + bp.blur(G, 60) * 0.30)[..., None]
NEAR = bp.blur(G, 9)[..., None]                    # how close a pixel is to a lit recess
METAL = np.clip(B.mean(axis=2) / 255, 0, 1)[..., None]

def frame(L, lit=0.0):
    """L = backlight level (0..1 loop, >1 overdriven by the strike); lit = strike light on the metal."""
    f = B * (1.0 + 1.1 * lit)
    f = f * (1 - 0.30 * NEAR * min(1.0, L) * (1 - G3))          # knotwork goes to silhouette
    f = f * (1 - 0.80 * G3 * min(1.0, L * 1.6))                 # recess: its own colour gives way...
    f = f + G3 * BLUE * 1.15 * L                                # ...to the backlight
    f = f + (G3 ** 2) * CYAN * 0.40 * L * L
    f = f + HALO * BLUE * 0.85 * L * (1 - 0.45 * METAL)         # air glow, weaker over bright metal
    return f

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(f"{OUT}/part0"); os.makedirs(f"{OUT}/part1")
    sheet = []
    for i in range(LOOP):
        s = 0.5 - 0.5 * math.cos(2 * math.pi * i / LOOP)
        f = frame(0.07 + 0.70 * s ** 1.4)
        bp.save(f, f"{OUT}/part0/{i:03d}.png")
        if i in (0, 15): sheet.append(f)
    bolt, frames = bp.Bolt(7), []
    for k in range(4):                                   # stepped leader creeps down, faint
        frames.append(frame(0.07 + 0.08 * k, 0.03 * k) + bolt.layer((k + 1) / 4.3, 2, 0.42, 0.9))
    # return stroke + re-strikes: (glow, metal light, core px, strength, branch, sky flash, burst radius)
    for L, lit, core, st, br, fl, rad in ((1.25, 0.55, 11, 1.7, 1.0, 1.0, 110), (0.9, 0.15, 5, 0.55, 0.25, 0.15, 90),
                                          (1.2, 0.45, 9, 1.35, 0.5, 0.7, 150), (0.9, 0.12, 4, 0.40, 0.0, 0.10, 120),
                                          (1.15, 0.4, 8, 1.1, 0.15, 0.5, 210)):
        f = frame(L, lit) + bolt.layer(1.0, core, st, br) + bp.sky(fl)
        b = bp.burst(rad, min(1.0, st)); frames.append(f * (1 - b) + bp.WHITE * b)
    base = frame(1.3, 0.5)
    for r in (330, 520, 800, 1200, 1800, 2800):          # the impact light fills the screen
        b = bp.burst(r, 1.0); frames.append(base * (1 - b) + bp.WHITE * b)
    frames += [np.zeros((H, W, 3), np.float32) + bp.WHITE] * 2
    for j in range(1, 7):                                # fade through blue to black
        t = j / 6
        frames.append(np.zeros((H, W, 3), np.float32) + bp.WHITE * (1 - t) ** 1.6 * np.array([1 - 0.5 * t, 1 - 0.3 * t, 1.0], dtype=np.float32))
    for i, f in enumerate(frames):
        bp.save(f, f"{OUT}/part1/{i:03d}.png")
    sheet += [frames[2], frames[4], frames[6], frames[10]]
    with open(f"{OUT}/desc.txt", "w", newline="\n") as fh:
        fh.write(f"{W} {H} {FPS}\np 0 0 part0\nc 1 0 part1\n")
    with zipfile.ZipFile(f"{OUT}/bootanimation.zip", "w", zipfile.ZIP_STORED) as z:
        z.write(f"{OUT}/desc.txt", "desc.txt")
        for part in ("part0", "part1"):
            for name in sorted(os.listdir(f"{OUT}/{part}")):
                z.write(f"{OUT}/{part}/{name}", f"{part}/{name}")
    pv = Image.new("RGB", (W // 2 * 3, H // 2 * 2), 0)
    for n, f in enumerate(sheet):
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS)
        pv.paste(im, ((n % 3) * (W // 2), (n // 3) * (H // 2)))
    pv.save(f"{OUT}/preview.png")
    print("part0", LOOP, "part1", len(frames), "zip", os.path.getsize(f"{OUT}/bootanimation.zip"))

if __name__ == "__main__":
    main()
