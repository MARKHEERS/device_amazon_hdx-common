#!/usr/bin/env python3
"""Turns the Blender hammer renders into the final Mjolnir bootanimation.zip.

Adds, in 2D: bloom around the lit grooves, a fractal lightning bolt that comes down and
hits the head, an impact burst that grows to fill the screen, then a fade to black
(hand-over to "Tablet is starting"). Original art throughout.
"""
import math, os, random, shutil, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = "/mnt/c/AI/PROJECT/FIRE_HDX/bootanimation/render"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/builder/bootanim_out"
W, H, FPS, LOOP = 900, 1200, 15, 30
HIT = (455, 134)                       # where the bolt meets the top of the head (pixels)
BLUE = np.array([60, 140, 255], dtype=np.float32)

def load(name):
    return np.asarray(Image.open(os.path.join(SRC, name)).convert("RGB"), dtype=np.float32)

def bloom(a, gain=0.9):
    """Soft glow around saturated blue (the backlit grooves)."""
    m = np.clip((a[..., 2] - 120) / 135, 0, 1) * np.clip((a[..., 2] - a[..., 0]) / 70, 0, 1)
    im = Image.fromarray((m * 255).astype(np.uint8))
    g = (np.asarray(im.filter(ImageFilter.GaussianBlur(7)), dtype=np.float32)
         + np.asarray(im.filter(ImageFilter.GaussianBlur(22)), dtype=np.float32)) / 255
    return a + g[..., None] * BLUE * gain

def fractal(p0, p1, disp, depth, rnd):
    if depth == 0:
        return [p0, p1]
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy) or 1
    off = rnd.uniform(-disp, disp)
    mid = (mx - dy / n * off, my + dx / n * off)
    a = fractal(p0, mid, disp / 2, depth - 1, rnd)
    return a[:-1] + fractal(mid, p1, disp / 2, depth - 1, rnd)

def bolt(progress, seed, strength, jitter=0):
    """Main channel from above the screen to HIT, with forks. Returns an RGB float layer."""
    rnd = random.Random(seed)
    main = fractal((HIT[0] + 150, -40), HIT, 110, 6, rnd)
    jr = random.Random(seed * 31 + jitter)
    main = [(x + jr.uniform(-2.5, 2.5) * (jitter > 0), y) for x, y in main]
    n = max(2, int(len(main) * progress))
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    d.line(main[:n], fill=255, width=6, joint="curve")
    for i in range(6, n - 4, 9):                       # forks peel off downward
        x, y = main[i]
        ang = math.radians(rnd.choice((-1, 1)) * rnd.uniform(25, 60) + 90)
        ln = rnd.uniform(70, 190)
        end = (x + math.cos(ang) * ln, y + math.sin(ang) * ln * 0.8)
        d.line(fractal((x, y), end, ln * 0.22, 4, rnd), fill=190, width=3, joint="curve")
        if rnd.random() < 0.5:
            sub = (end[0] + rnd.uniform(-60, 60), end[1] + rnd.uniform(30, 90))
            d.line(fractal(end, sub, 14, 3, rnd), fill=130, width=2, joint="curve")
    core = np.asarray(im, dtype=np.float32) / 255
    soft = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), dtype=np.float32) / 255
    wide = np.asarray(im.filter(ImageFilter.GaussianBlur(28)), dtype=np.float32) / 255
    sky = np.asarray(im.filter(ImageFilter.GaussianBlur(90)), dtype=np.float32) / 255
    lay = core[..., None] * 255 + soft[..., None] * BLUE * 1.5 + wide[..., None] * BLUE * 1.1 + sky[..., None] * BLUE * 0.9
    return lay * strength

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
DIST = np.hypot(XX - HIT[0], YY - HIT[1])

def burst(radius, power):
    """Radial light from the impact point; power 1 = fully white inside the radius."""
    a = np.clip(1.0 - DIST / radius, 0, 1) ** 0.55 * power
    rays = 0.5 + 0.5 * np.cos(np.arctan2(YY - HIT[1], XX - HIT[0]) * 14)       # faint star rays
    a = np.clip(a * (0.86 + 0.14 * rays), 0, 1)
    return a[..., None]

def save(arr, path):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(path, optimize=True)

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(f"{OUT}/part0"); os.makedirs(f"{OUT}/part1")
    sheet = []
    for i in range(LOOP):
        f = bloom(load("loop_%03d.png" % i)); save(f, f"{OUT}/part0/{i:03d}.png")
        if i in (0, 15): sheet.append(f)
    white = np.array([235, 244, 255], dtype=np.float32)
    frames = []
    for k in range(5):                                 # bolt races down
        frames.append(bloom(load("strike_%03d.png" % k)) + bolt((k + 1) / 5, 5, 1.0))
    for k, (st, r) in enumerate(((1.0, 90), (0.55, 130), (0.95, 170), (0.4, 210))):   # impact flicker
        f = bloom(load("strike_%03d.png" % (5 + k)), 1.2) + bolt(1.0, 5, st, k + 1)
        b = burst(r, 0.95); frames.append(f * (1 - b) + white * b)
    base = bloom(load("strike_011.png"), 1.2)
    for j, r in enumerate((300, 460, 700, 1050, 1600, 2600)):                     # burst fills the screen
        b = burst(r, 1.0); frames.append(base * (1 - b) + white * b)
    frames += [np.zeros((H, W, 3), np.float32) + white] * 2                       # hold white
    for j in range(1, 7):                                                         # fade through blue to black
        t = j / 6
        frames.append((white * (1 - t) ** 1.6) * np.array([1 - 0.5 * t, 1 - 0.3 * t, 1.0], dtype=np.float32) + np.zeros((H, W, 3), np.float32))
    for i, f in enumerate(frames):
        save(f, f"{OUT}/part1/{i:03d}.png")
    sheet += [frames[3], frames[5], frames[10], frames[12]]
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
