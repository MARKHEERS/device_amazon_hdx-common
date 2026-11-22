#!/usr/bin/env python3
"""Relief + glow maps for the Mjolnir hammer head (our own knotwork, generated here).

map_relief.png : height. 0 = recessed panel floor, 0.35 = plain surface, 1 = top of raised knot.
map_glow.png   : where the blue backlight shows (the gaps right around the raised bands).
Frame space is 900 x 1200 (same as the animation); maps are 3x that.
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, SS = 900, 1200, 3
OUT = "/mnt/c/AI/PROJECT/FIRE_HDX/bootanimation/"
cx, cy = 450, 340                        # centre of the head panel
PANEL = (cx - 196, 240, cx + 196, 440)    # recessed panel (frame px)

def crossings(pts):
    """Self-intersections of a closed polyline: list of (i, j) segment indices, i < j."""
    out, n = [], len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 3, n):
            if i == 0 and j >= n - 2:
                continue
            c, d = pts[j], pts[(j + 1) % n]
            den = (b[0]-a[0]) * (d[1]-c[1]) - (b[1]-a[1]) * (d[0]-c[0])
            if abs(den) < 1e-9:
                continue
            t = ((c[0]-a[0]) * (d[1]-c[1]) - (c[1]-a[1]) * (d[0]-c[0])) / den
            u = ((c[0]-a[0]) * (b[1]-a[1]) - (c[1]-a[1]) * (b[0]-a[0])) / den
            if 0 <= t < 1 and 0 <= u < 1:
                out.append((i, j))
    return out

def knot(draw, ox, oy, rx, ry, a, b, band, n=720):
    """Interlaced closed band: Lissajous curve x=sin(a t), y=sin(b t + phase), woven over/under."""
    # phases chosen so the curve is a true closed loop (never retraces itself)
    px, py = (math.pi / 2, 0.0) if a > b else (0.0, math.pi / 2)
    pts = [(ox + rx * math.sin(a * t + px), oy + ry * math.sin(b * t + py))
           for t in [k * 2 * math.pi / n for k in range(n)]]
    P = [(x * SS, y * SS) for x, y in pts]
    draw.line(P + [P[0]], fill=255, width=int(band * SS), joint="curve")
    events = []                           # every crossing is met twice along the curve
    for i, j in crossings(pts):
        events += [(i, j), (j, i)]
    events.sort()
    reach = max(3, int(n * band / (2.2 * (rx + ry) * 3)))
    for k, (seg, other) in enumerate(events):
        if k % 2:                         # at odd visits this strand goes OVER: cut the other, redraw this
            seq = [P[(seg + d) % n] for d in range(-reach, reach + 2)]
            draw.line(seq, fill=0, width=int((band + 5) * SS), joint="curve")
            draw.line(seq, fill=255, width=int(band * SS), joint="curve")

def main():
    relief = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(relief)
    # main knot: wide woven band filling the panel
    knot(d, cx, cy, 150, 62, 5, 4, 13)
    # border: small woven blocks around the panel edge
    def block(x, y, w, h):
        knot(d, x, y, w, h, 2, 3, 4.5, n=360)
    for i in range(5):
        x = cx - 150 + i * 75
        block(x, PANEL[1] + 16, 26, 9); block(x, PANEL[3] - 16, 26, 9)
    for i in range(3):
        y = cy - 52 + i * 52
        block(PANEL[0] + 16, y, 9, 19); block(PANEL[2] - 16, y, 9, 19)
    bands = relief.filter(ImageFilter.GaussianBlur(SS * 0.8))
    b = np.asarray(bands, dtype=np.float32) / 255
    rounded = np.asarray(relief.filter(ImageFilter.GaussianBlur(SS * 2.2)), dtype=np.float32) / 255
    top = np.clip(0.55 * b + 0.45 * np.clip(rounded * 1.5, 0, 1), 0, 1)          # domed band profile
    # baseline surface with the recessed panel
    base = Image.new("L", (W * SS, H * SS), int(0.35 * 255))
    ImageDraw.Draw(base).rounded_rectangle([v * SS for v in PANEL], radius=5 * SS, fill=0)
    floor = np.asarray(base.filter(ImageFilter.GaussianBlur(SS * 1.2)), dtype=np.float32) / 255
    height = np.maximum(floor, top * b + floor * (1 - b))
    Image.fromarray((np.clip(height, 0, 1) * 255).astype(np.uint8)).save(OUT + "map_relief.png")
    # glow: the recessed floor right next to the bands (light leaking from behind the knot)
    near = np.asarray(relief.filter(ImageFilter.GaussianBlur(SS * 3.0)), dtype=np.float32) / 255
    panel = (floor < 0.12).astype(np.float32)
    glow = np.clip(near * 2.2, 0, 1) * (1 - np.clip(b * 1.6, 0, 1)) * panel
    rim = Image.new("L", (W * SS, H * SS), 0)                                    # thin line round the panel edge
    ImageDraw.Draw(rim).rounded_rectangle([v * SS for v in (PANEL[0]+3, PANEL[1]+3, PANEL[2]-3, PANEL[3]-3)],
                                          radius=5 * SS, outline=255, width=2 * SS)
    glow = np.clip(glow + np.asarray(rim.filter(ImageFilter.GaussianBlur(SS)), dtype=np.float32) / 255 * 0.8, 0, 1)
    Image.fromarray((glow * 255).astype(np.uint8)).save(OUT + "map_glow.png")
    # small check image
    chk = Image.fromarray((np.clip(height, 0, 1) * 255).astype(np.uint8)).crop((200 * SS, 200 * SS, 700 * SS, 480 * SS)).resize((1000, 560))
    chk.save(OUT + "map_check.png")
    print("maps ok")

if __name__ == "__main__":
    main()
