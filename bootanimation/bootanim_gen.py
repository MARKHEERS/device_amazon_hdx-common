#!/usr/bin/env python3
"""Mjolnir boot animation for thor (Kindle Fire HDX 7) - original procedural art.

part0 (loops while booting): steel hammer, engraved lines pulse blue.
part1 (plays once at the end): a lightning bolt strikes the head, flash, lines stay lit.
Output: bootanimation.zip (stored, as Android requires) + preview.png contact sheet.
"""
import math, os, random, shutil, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H, SS = 900, 1200, 2            # frame size, supersampling factor
FPS, LOOP, STRIKE = 15, 30, 26
OUT = sys.argv[1] if len(sys.argv) > 1 else "bootanim_out"
BLUE = np.array([70, 150, 255], dtype=np.float32)
cx = W // 2

def S(v):                           # scale a coordinate (or list of points) for supersampling
    if isinstance(v, (list, tuple)):
        return type(v)(S(x) for x in v)
    return v * SS

def poly_mask(points):
    m = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(m).polygon([tuple(S(list(p))) for p in points], fill=255)
    return m

def grad(top, bottom, left=None, right=None):
    """Steel shading: vertical light->dark, optional horizontal 'cylinder' highlight."""
    y = np.linspace(0, 1, H * SS, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, W * SS, dtype=np.float32)[None, :]
    g = top + (bottom - top) * y + 0 * x
    if left is not None:
        c = (x - left) / max(1e-6, (right - left))
        g = g * (0.55 + 0.6 * np.exp(-((c - 0.38) ** 2) / 0.05))
    return np.clip(g, 0, 255)

# ---------------------------------------------------------------- geometry
HEAD = [(cx-270,250),(cx-240,215),(cx+240,215),(cx+270,250),(cx+270,420),(cx+240,455),(cx-240,455),(cx-270,420)]
FACE_L = [(cx-270,250),(cx-240,215),(cx-205,215),(cx-205,455),(cx-240,455),(cx-270,420)]
FACE_R = [(cx+270,250),(cx+240,215),(cx+205,215),(cx+205,455),(cx+240,455),(cx+270,420)]
COLLAR = [(cx-70,455),(cx+70,455),(cx+55,500),(cx-55,500)]
HANDLE = [(cx-36,500),(cx+36,500),(cx+32,930),(cx-32,930)]
POMMEL = [(cx-62,930),(cx+62,930),(cx+74,965),(cx+52,1005),(cx-52,1005),(cx-74,965)]

def build_hammer():
    img = np.zeros((H * SS, W * SS), dtype=np.float32)
    def put(points, shade):
        m = np.asarray(poly_mask(points), dtype=np.float32) / 255
        img[:] = img * (1 - m) + shade * m
    put(HEAD, grad(205, 95))
    put(FACE_L, grad(150, 60)); put(FACE_R, grad(120, 45))
    put(COLLAR, grad(170, 80, (cx-70)/W, (cx+70)/W))
    put(HANDLE, grad(120, 70, (cx-36)/W, (cx+36)/W))
    put(POMMEL, grad(190, 85, (cx-74)/W, (cx+74)/W))
    im = Image.fromarray(img.astype(np.uint8))
    d = ImageDraw.Draw(im)
    # bevel highlights / shadows give the head its 3D edge
    d.line(S([(cx-205,222),(cx+205,222)]), fill=245, width=S(3))
    d.line(S([(cx-205,448),(cx+205,448)]), fill=35, width=S(4))
    d.line(S([(cx-205,222),(cx-205,448)]), fill=215, width=S(2))
    d.line(S([(cx+205,222),(cx+205,448)]), fill=40, width=S(3))
    for y in range(540, 900, 30):       # grip wraps on the handle
        d.line(S([(cx-35,y),(cx+35,y+14)]), fill=38, width=S(5))
        d.line(S([(cx-35,y+6),(cx+35,y+20)]), fill=150, width=S(1))
    im = im.filter(ImageFilter.GaussianBlur(SS * 0.6))
    # fine brushed-metal noise
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 5, (H * SS // 2, 1)).repeat(W * SS, axis=1).repeat(2, axis=0)
    arr = np.asarray(im, dtype=np.float32)
    mask = arr > 0
    arr = np.clip(arr + noise * mask, 0, 255)
    return Image.fromarray(arr.astype(np.uint8)).resize((W, H), Image.LANCZOS)

def build_engraving():
    """White-on-black line art that will glow: border, braid, centre knot, handle spiral."""
    im = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(im)
    w = S(4)
    d.line(S([(cx-190,238),(cx+190,238),(cx+190,432),(cx-190,432),(cx-190,238)]), fill=255, width=w)
    for phase in (0, math.pi):          # two interlaced strands on each side of the knot
        for side in (-1, 1):
            pts = []
            for i in range(0, 61):
                t = i / 60
                x = cx + side * (70 + t * 108)
                y = 335 + 62 * math.sin(t * 2 * math.pi * 1.5 + phase) * (1 - 0.25 * t)
                pts.append((x * SS, y * SS))
            d.line(pts, fill=255, width=w, joint="curve")
    # centre knot: three interlocked arcs (a generic triple knot) inside a ring
    R = 52
    d.ellipse(S([cx-R-10, 335-R-10, cx+R+10, 335+R+10]), outline=255, width=w)
    for k in range(3):
        a = -math.pi/2 + k * 2 * math.pi / 3
        ox, oy = cx + 20 * math.cos(a), 335 + 20 * math.sin(a)
        box = S([ox-30, oy-30, ox+30, oy+30])
        d.arc(box, start=math.degrees(a)-150, end=math.degrees(a)+150, fill=255, width=w)
    for sx in (-1, 1):                  # small corner marks
        for sy in (-1, 1):
            x0, y0 = cx + sx * 175, 335 + sy * 82
            d.line(S([(x0, y0), (x0 - sx*22, y0), (x0 - sx*22, y0 - sy*22)]), fill=255, width=S(3))
    for y in range(555, 900, 60):       # spiral on the handle
        d.line(S([(cx-30,y),(cx+30,y+26)]), fill=255, width=S(3))
    d.line(S([(cx-48,968),(cx+48,968)]), fill=255, width=w)
    d.line(S([(cx-60,470),(cx+60,470)]), fill=255, width=S(3))
    return im.resize((W, H), Image.LANCZOS)

def glow_layers(lines):
    core = np.asarray(lines, dtype=np.float32) / 255
    soft = np.asarray(lines.filter(ImageFilter.GaussianBlur(5)), dtype=np.float32) / 255
    wide = np.asarray(lines.filter(ImageFilter.GaussianBlur(18)), dtype=np.float32) / 255
    return core, soft, wide

def compose(hammer, layers, level, flash=0.0, extra=None):
    """level 0..1.6 = how hard the engraving glows; flash = white-blue wash; extra = bolt layer."""
    core, soft, wide = layers
    steel = np.asarray(hammer, dtype=np.float32)
    rgb = np.stack([steel * 0.86, steel * 0.92, steel * 1.0], axis=-1)   # cool steel tint
    rgb *= (1 - 0.55 * core)[..., None]                                  # dark groove when unlit
    rgb *= 0.55 + 0.45 * min(1.0, level + flash)                         # metal brightens with light
    g = core * 1.0 * level + soft * 0.7 * level + wide * 0.32 * level
    rgb += g[..., None] * BLUE
    rgb += (core * max(0.0, level - 0.8) * 1.2)[..., None] * 255       # white-hot centre of lines
    if extra is not None:
        rgb += extra
    if flash > 0:
        rgb += flash * np.array([150, 190, 255], dtype=np.float32)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")

def bolt_layer(progress, seed, strength):
    """Jagged bolt from the top edge down to the hammer head; progress 0..1 = how far it has reached."""
    rnd = random.Random(seed)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    pts, y, x = [(cx + 60, -10)], -10, cx + 60
    while y < 215:
        y += rnd.randint(22, 44)
        x += rnd.randint(-48, 48) + (cx - x) * 0.18
        pts.append((x, min(y, 215)))
    n = max(2, int(len(pts) * progress))
    d.line(pts[:n], fill=255, width=7, joint="curve")
    for i in range(2, n - 1, 3):        # side branches
        bx, by = pts[i]
        b = [(bx, by)]
        for _ in range(rnd.randint(2, 4)):
            bx += rnd.choice((-1, 1)) * rnd.randint(18, 46); by += rnd.randint(14, 34)
            b.append((bx, by))
        d.line(b, fill=200, width=3)
    core = np.asarray(im, dtype=np.float32) / 255
    soft = np.asarray(im.filter(ImageFilter.GaussianBlur(6)), dtype=np.float32) / 255
    wide = np.asarray(im.filter(ImageFilter.GaussianBlur(26)), dtype=np.float32) / 255
    lay = (core[..., None] * 255 + soft[..., None] * BLUE * 1.3 + wide[..., None] * BLUE * 0.9)
    return lay * strength

def add_wordmark(img, alpha):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        if os.path.exists(path):
            font = ImageFont.truetype(path, 44)
            break
    else:
        return img
    text = "M J Ö L N I R"
    layer = Image.new("RGB", img.size, 0)
    d = ImageDraw.Draw(layer)
    w = d.textlength(text, font=font)
    c = int(255 * alpha)
    d.text(((W - w) / 2, 1085), text, font=font, fill=(int(c * 0.45), int(c * 0.7), c))
    return ImageChops.add(img, layer)

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(f"{OUT}/part0"); os.makedirs(f"{OUT}/part1")
    hammer, lines = build_hammer(), build_engraving()
    layers = glow_layers(lines)
    frames = []
    for i in range(LOOP):               # breathing pulse, seamless loop
        t = i / LOOP
        level = 0.16 + 0.84 * (0.5 - 0.5 * math.cos(2 * math.pi * t)) ** 1.3
        f = add_wordmark(compose(hammer, layers, level), 0.35 + 0.4 * level)
        f.save(f"{OUT}/part0/{i:03d}.png", optimize=True); frames.append(f)
    for i in range(STRIKE):             # the strike
        if i < 5:                       # bolt races down
            level, flash, extra = 0.2 + 0.1 * i, 0.03 * i, bolt_layer((i + 1) / 5, 11, 1.0)
        elif i < 9:                     # impact: flicker + flash
            k = i - 5
            level, flash = 1.3, (0.5, 0.18, 0.4, 0.1)[k]
            extra = bolt_layer(1.0, 11 + k, (1.0, 0.5, 0.9, 0.3)[k])
        else:                           # afterglow settles to fully lit
            k = (i - 9) / (STRIKE - 10)
            level, flash, extra = 1.3 - 0.3 * k, 0.08 * (1 - k), None
        f = add_wordmark(compose(hammer, layers, level, flash, extra), min(1.0, 0.6 + level * 0.3))
        f.save(f"{OUT}/part1/{i:03d}.png", optimize=True); frames.append(f)
    with open(f"{OUT}/desc.txt", "w", newline="\n") as fh:
        fh.write(f"{W} {H} {FPS}\n")
        fh.write("p 0 0 part0\n")       # loop until boot finishes (interruptible)
        fh.write("c 1 15 part1\n")      # then play the strike once, fully, and hold 1 s
    with zipfile.ZipFile(f"{OUT}/bootanimation.zip", "w", zipfile.ZIP_STORED) as z:
        z.write(f"{OUT}/desc.txt", "desc.txt")
        for part in ("part0", "part1"):
            for name in sorted(os.listdir(f"{OUT}/{part}")):
                z.write(f"{OUT}/{part}/{name}", f"{part}/{name}")
    picks = [frames[0], frames[8], frames[15], frames[LOOP + 3], frames[LOOP + 5], frames[LOOP + 7], frames[LOOP + 14], frames[-1]]
    sheet = Image.new("RGB", (W // 3 * 4, H // 3 * 2), 0)
    for n, f in enumerate(picks):
        sheet.paste(f.resize((W // 3, H // 3), Image.LANCZOS), ((n % 4) * (W // 3), (n // 4) * (H // 3)))
    sheet.save(f"{OUT}/preview.png")
    print("frames", len(frames), "zip bytes", os.path.getsize(f"{OUT}/bootanimation.zip"))

if __name__ == "__main__":
    main()
