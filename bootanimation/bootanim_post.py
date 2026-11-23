#!/usr/bin/env python3
"""Turns the Blender hammer renders into the final Mjolnir bootanimation.zip.

2D work added here: soft bloom round the backlit knotwork, and a lightning strike modelled on
how real lightning behaves - a faint branching stepped leader works its way down, then the
return stroke lights the whole channel at once, flickers through a few re-strikes while the
side branches die away, and the impact bursts into light that fills the screen and fades to
black (hand-over to "Tablet is starting"). Original art throughout.
"""
import math, os, random, shutil, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = "/mnt/c/AI/PROJECT/FIRE_HDX/bootanimation/render"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/builder/bootanim_out"
W, H, FPS, LOOP = 1200, 1920, 15, 30
HIT = (455, 134)                       # where the bolt meets the top of the head (pixels)
BLUE = np.array([60, 140, 255], dtype=np.float32)
HALO = np.array([120, 150, 255], dtype=np.float32)     # violet-blue air glow round the channel
WHITE = np.array([238, 244, 255], dtype=np.float32)

def load(name):
    return np.asarray(Image.open(os.path.join(SRC, name)).convert("RGB"), dtype=np.float32)

def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255

def bloom(a, gain=0.45):
    m = np.clip((a[..., 2] - 120) / 135, 0, 1) * np.clip((a[..., 2] - a[..., 0]) / 70, 0, 1)
    return a + (blur(m, 6) + blur(m, 24))[..., None] * BLUE * gain

def fractal(p0, p1, disp, depth, rnd):
    if depth == 0:
        return [p0, p1]
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy) or 1
    off = rnd.gauss(0, disp * 0.5)
    mid = (mx - dy / n * off, my + dx / n * off)
    return fractal(p0, mid, disp * 0.52, depth - 1, rnd)[:-1] + fractal(mid, p1, disp * 0.52, depth - 1, rnd)

class Bolt:
    """One lightning channel with its side branches, drawn at any stage of the strike."""
    def __init__(self, seed):
        rnd = random.Random(seed)
        self.main = fractal((HIT[0] + 130, -40), HIT, 170, 8, rnd)   # from the very top of the screen
        self.branches = []
        n = len(self.main)
        for i in range(12, n - 20, rnd.randint(14, 22)):
            x, y = self.main[i]
            side = rnd.choice((-1, 1))
            ang = math.radians(90 + side * rnd.uniform(20, 65))
            ln = rnd.uniform(90, 300) * (1 - 0.5 * i / n)
            end = (x + math.cos(ang) * ln, y + math.sin(ang) * ln)
            b = fractal((x, y), end, ln * 0.3, 6, rnd)
            twigs = []
            for j in range(8, len(b) - 4, rnd.randint(9, 16)):
                tx, ty = b[j]; tl = rnd.uniform(25, 90); ta = math.radians(90 + rnd.uniform(-75, 75))
                twigs.append(fractal((tx, ty), (tx + math.cos(ta) * tl, ty + math.sin(ta) * tl), tl * 0.3, 4, rnd))
            self.branches.append((i, b, twigs))

    def layer(self, progress, core, strength, branch=1.0):
        """progress 0..1 down the channel; core = channel width px; branch = side-branch brightness."""
        n = max(2, int(len(self.main) * progress))
        hot = Image.new("L", (W, H), 0); dim = Image.new("L", (W, H), 0)
        dh, dd = ImageDraw.Draw(hot), ImageDraw.Draw(dim)
        dh.line(self.main[:n], fill=255, width=core, joint="curve")
        if branch > 0:
            for i, b, twigs in self.branches:
                if i >= n: continue
                k = max(2, int(len(b) * min(1.0, (n - i) / 60.0)))
                dd.line(b[:k], fill=int(255 * branch), width=max(1, core // 3), joint="curve")
                # branches thin out toward their tips
                dd.line(b[:max(2, k // 2)], fill=int(255 * branch), width=max(1, core // 2), joint="curve")
                if k == len(b):
                    for t in twigs: dd.line(t, fill=int(170 * branch), width=1)
        c = np.asarray(hot, dtype=np.float32) / 255 + np.asarray(dim, dtype=np.float32) / 255 * 0.8
        lay = (blur(c, 0.8)[..., None] * WHITE * 1.3 + blur(c, 4)[..., None] * HALO * 1.4
               + blur(c, 16)[..., None] * HALO * 0.9 + blur(c, 70)[..., None] * BLUE * 1.1)
        return lay * strength

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
DIST = np.hypot(XX - HIT[0], YY - HIT[1])

def burst(radius, power):
    a = np.clip(1.0 - DIST / radius, 0, 1) ** 0.55 * power
    rays = 0.5 + 0.5 * np.cos(np.arctan2(YY - HIT[1], XX - HIT[0]) * 14)
    return np.clip(a * (0.86 + 0.14 * rays), 0, 1)[..., None]

def sky(amount):
    """Whole-frame flash of the air lit by the stroke (brighter toward the top)."""
    return (amount * (1.0 - 0.6 * YY / H))[..., None] * np.array([70, 95, 160], dtype=np.float32)

def save(arr, path):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(path, optimize=True)

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(f"{OUT}/part0"); os.makedirs(f"{OUT}/part1")
    sheet = []
    for i in range(LOOP):
        f = bloom(load("loop_%03d.png" % i)); save(f, f"{OUT}/part0/{i:03d}.png")
        if i in (0, 15): sheet.append(f)
    bolt, frames = Bolt(7), []
    for k in range(4):                                   # stepped leader creeps down, faint
        frames.append(bloom(load("strike_%03d.png" % k)) + bolt.layer((k + 1) / 4.3, 2, 0.42, 0.9))
    # return stroke + re-strikes: (render frame, core px, strength, branch, sky flash, burst radius)
    for src, core, st, br, fl, rad in ((5, 11, 1.7, 1.0, 1.0, 110), (6, 5, 0.55, 0.25, 0.15, 90), (7, 9, 1.35, 0.5, 0.7, 150),
                                       (8, 4, 0.40, 0.0, 0.10, 120), (9, 8, 1.1, 0.15, 0.5, 210)):
        f = bloom(load("strike_%03d.png" % src), 0.6) + bolt.layer(1.0, core, st, br) + sky(fl)
        b = burst(rad, min(1.0, st)); frames.append(f * (1 - b) + WHITE * b)
    base = bloom(load("strike_011.png"), 0.7)
    for r in (330, 520, 800, 1200, 1800, 2800):          # the impact light fills the screen
        b = burst(r, 1.0); frames.append(base * (1 - b) + WHITE * b)
    frames += [np.zeros((H, W, 3), np.float32) + WHITE] * 2
    for j in range(1, 7):                                # fade through blue to black
        t = j / 6
        frames.append(np.zeros((H, W, 3), np.float32) + WHITE * (1 - t) ** 1.6 * np.array([1 - 0.5 * t, 1 - 0.3 * t, 1.0], dtype=np.float32))
    for i, f in enumerate(frames):
        save(f, f"{OUT}/part1/{i:03d}.png")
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
