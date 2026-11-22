#!/usr/bin/env python3
"""Mjolnir boot animation for thor (Kindle Fire HDX 7) - ORIGINAL procedural art, v2.

Brief (Mark): hammer only; reflective 3D metal; no blue at rest; when it pulses, blue light
shines from BEHIND the fine detail work (the carved grooves), like a backlight; a lightning
bolt strikes at the end. Nothing here is traced or copied from any existing artwork.

part0 (loops while booting): backlight breathes behind the engraving.
part1 (plays once at the end): bolt strikes the head, flash, engraving stays lit.
Output: bootanimation.zip (stored) + preview.png contact sheet.
"""
import math, os, random, shutil, sys, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, SS = 900, 1200, 2
FPS, LOOP, STRIKE = 15, 30, 26
OUT = sys.argv[1] if len(sys.argv) > 1 else "bootanim_out"
BLUE = np.array([45, 125, 255], dtype=np.float32)
cx, HY = W // 2, 338                 # centre x, centre y of the head

def S(v):
    if isinstance(v, (list, tuple)):
        return type(v)(S(x) for x in v)
    return v * SS

def mask_of(points):
    m = Image.new("L", (W * SS, H * SS), 0)
    ImageDraw.Draw(m).polygon([tuple(S(list(p))) for p in points], fill=255)
    return np.asarray(m, dtype=np.float32) / 255

def smooth(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

YY = np.linspace(0, H, H * SS, dtype=np.float32)[:, None] + np.zeros((1, W * SS), np.float32)
XX = np.linspace(0, W, W * SS, dtype=np.float32)[None, :] + np.zeros((H * SS, 1), np.float32)

def chrome_flat(y0, y1, dark=1.0):
    """Polished flat plate: bright sky band, dark horizon, lighter ground + a diagonal glint."""
    t = (YY - y0) / (y1 - y0)
    l = 228 - 150 * smooth(0.30, 0.46, t) + 78 * smooth(0.50, 1.0, t)
    l += 34 * np.exp(-(((XX - cx) * 0.55 - (YY - y0) + 40) ** 2) / 1800.0)
    return l * dark

def chrome_round(x0, x1, base=150.0):
    """Polished cylinder: two specular streaks and dark edges."""
    c = (XX - x0) / (x1 - x0)
    return base * (0.30 + 1.05 * np.exp(-((c - 0.33) ** 2) / 0.012) + 0.42 * np.exp(-((c - 0.80) ** 2) / 0.006))

# ---------------------------------------------------------------- geometry (our own design)
# Traditional Norse hammer-pendant silhouette: arched crest on top, wide flared head,
# short neck, tapered handle, three-lobed pommel. (A historical form, drawn from scratch.)
HALF = 292                                           # half width of the head
def y_top(x):                                        # arched crest, highest in the middle
    return 266 - 72 * math.exp(-((x - cx) / 150.0) ** 2)
def y_bot(x):                                        # underside dips slightly toward the neck
    return 438 + 18 * math.exp(-((x - cx) / 115.0) ** 2)
def span(x0, x1, f, n=48):
    return [(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
def band(x0, x1):                                    # closed outline of the head between x0..x1
    return span(x0, x1, y_top) + span(x1, x0, y_bot)
HEAD   = band(cx - HALF + 14, cx + HALF - 14) 
HEAD   = [(cx-HALF, y_top(cx-HALF)+16)] + HEAD[:49] + [(cx+HALF, y_top(cx+HALF)+16), (cx+HALF, y_bot(cx+HALF)-14)] + HEAD[49:] + [(cx-HALF, y_bot(cx-HALF)-14)]
CAP_L  = [(cx-HALF, y_top(cx-HALF)+16)] + band(cx-HALF+14, cx-226) + [(cx-HALF, y_bot(cx-HALF)-14)]
CAP_R  = [(cx+HALF, y_top(cx+HALF)+16)] + band(cx+HALF-14, cx+226) + [(cx+HALF, y_bot(cx+HALF)-14)]
COLLAR = [(cx-84,450),(cx+84,450),(cx+46,522),(cx-46,522)]
HANDLE = [(cx-30,522),(cx+30,522),(cx+36,924),(cx-36,924)]
RINGS  = [540, 690, 840, 908]                       # metal bands on the handle (y of top edge)
PC     = (cx, 972)                                   # pommel centre
POMMEL = [(PC[0] + 58 * (1 + 0.24 * math.cos(3 * a - math.pi / 2)) * math.cos(a) * 1.12,
           PC[1] + 58 * (1 + 0.24 * math.cos(3 * a - math.pi / 2)) * math.sin(a) * 0.86)
          for a in [i * 2 * math.pi / 72 for i in range(72)]]
PARTS  = [HEAD, COLLAR, HANDLE, POMMEL]

def build_metal():
    img = np.zeros((H * SS, W * SS), dtype=np.float32)
    def put(points, shade):
        m = mask_of(points)
        img[:] = img * (1 - m) + shade * m
    put(HEAD, chrome_flat(194, 458))
    put(CAP_L, chrome_flat(194, 458, 0.72) * (0.75 + 0.5 * smooth(cx-HALF, cx-226, XX)))
    put(CAP_R, chrome_flat(194, 458, 0.50) * (1.15 - 0.5 * smooth(cx+226, cx+HALF, XX)))
    put(COLLAR, chrome_round(cx-84, cx+84, 165) * (1.1 - 0.35 * smooth(450, 522, YY)))
    put(HANDLE, chrome_round(cx-36, cx+36, 70))     # dark leather-wrapped core
    for y in RINGS:
        put([(cx-40,y),(cx+40,y),(cx+40,y+18),(cx-40,y+18)], chrome_round(cx-40, cx+40, 175))
    put(POMMEL, chrome_round(cx-66, cx+66, 165) * (1.2 - 0.5 * smooth(925, 1025, YY)))
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # crisp bevel edges that follow the curved head (light on top/left, shadow on bottom/right)
    edge = lambda pts: [(x * SS, y * SS) for x, y in pts]
    d.line(edge([(x, y + 6) for x, y in span(cx-226, cx+226, y_top)]), fill=255, width=S(3), joint="curve")
    d.line(edge([(x, y - 6) for x, y in span(cx-226, cx+226, y_bot)]), fill=30, width=S(4), joint="curve")
    d.line(S([(cx-226, y_top(cx-226)+6), (cx-226, y_bot(cx-226)-6)]), fill=225, width=S(2))
    d.line(S([(cx+226, y_top(cx+226)+6), (cx+226, y_bot(cx+226)-6)]), fill=30, width=S(3))
    d.line(S([(cx-HALF+3, y_top(cx-HALF)+20), (cx-HALF+3, y_bot(cx-HALF)-18)]), fill=200, width=S(2))
    for a, b in zip(RINGS[:-1], RINGS[1:]):          # crossed leather wrap between the bands
        y = a + 24
        while y < b - 12:
            d.line(S([(cx-32,y),(cx+32,y+16)]), fill=28, width=S(4))
            d.line(S([(cx-32,y+5),(cx+32,y+21)]), fill=118, width=S(1))
            y += 22
    for y in RINGS:
        d.line(S([(cx-39,y+1),(cx+39,y+1)]), fill=240, width=S(1))
        d.line(S([(cx-39,y+17),(cx+39,y+17)]), fill=25, width=S(2))
    im = im.filter(ImageFilter.GaussianBlur(SS * 0.5))
    rng = np.random.default_rng(7)                   # faint brushed grain
    noise = rng.normal(0, 3.2, (H * SS // 2, 1)).repeat(W * SS, axis=1).repeat(2, axis=0)
    arr = np.asarray(im, dtype=np.float32)
    arr = np.clip(arr + noise * (arr > 0), 0, 255)
    return Image.fromarray(arr.astype(np.uint8)).resize((W, H), Image.LANCZOS)

def build_engraving(full=False):
    """Fine carved detail (white = groove). All motifs are generic geometric ornament."""
    im = Image.new("L", (W * SS, H * SS), 0)
    d = ImageDraw.Draw(im)
    w2, w3 = S(2), S(3)
    def curve(points, width=w2):
        d.line([(x * SS, y * SS) for x, y in points], fill=255, width=width, joint="curve")
    # double frame that follows the arched top and curved underside
    for inset in (0, 9):
        x0, x1 = cx-206+inset, cx+206-inset
        top = [(x, y + 18 + inset) for x, y in span(x0, x1, y_top)]
        bot = [(x, y - 18 - inset) for x, y in span(x1, x0, y_bot)]
        curve(top + bot + [top[0]], w3 if inset == 0 else w2)
    # chain bands along the top and bottom of the panel
    for f, off in ((y_top, 40), (y_bot, -40)):
        for x in range(cx-180, cx+181, 20):
            if off > 0 and abs(x - cx) < 46:
                continue                             # leave room for the crest ornament
            y = f(x) + off
            d.ellipse(S([x-14, y-7, x+14, y+7]), outline=255, width=w2)
    # centre: knotwork that grows into a tree-goddess figure (our own drawing): a robed
    # figure whose raised arms become branches and whose hem becomes roots.
    def bez(p0, p1, p2, n=18):
        return [((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0],
                 (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]) for t in [i/n for i in range(n+1)]]
    def curl(ox, oy, r, turns, sx, sy, start=0.0):
        return [(ox + sx * (r * (1 - t)) * math.cos(start + t * turns * 2*math.pi),
                 oy + sy * (r * (1 - t)) * math.sin(start + t * turns * 2*math.pi))
                for t in [i/40 for i in range(40)]]
    def both(points, width=w2):                       # draw mirrored left/right about the centre
        for sx in (-1, 1):
            curve([(cx + sx*x, HY + y) for x, y in points], width)
    d.ellipse(S([cx-9, HY-51, cx+9, HY-33]), outline=255, width=w3)                 # head
    both(bez((5,-33), (17,-30), (15,-18)) + bez((15,-18), (7,-6), (11,6))[1:]       # shoulder, waist
         + bez((11,6), (20,26), (31,50))[1:], w3)                                    # robe to the hem
    curve([(cx-31, HY+50)] + [(cx + x, HY + 50 + 5*math.cos(x/31*math.pi/2)) for x in range(-30, 31, 6)] + [(cx+31, HY+50)])
    curve([(cx, HY-10), (cx, HY+52)])                                                # centre fold
    both(bez((4,-2), (9,22), (17,50)))                                               # robe folds
    # arms rise and split into three branches, each ending in a curl
    both(bez((15,-22), (30,-30), (40,-50)), w3)
    both(bez((40,-50), (52,-66), (64,-70)) + curl(64, -80, 10, 1.4, 1, 1, math.pi/2))
    both(bez((40,-50), (34,-70), (26,-84)) + curl(18, -86, 9, 1.3, -1, 1, 0))
    both(bez((40,-50), (60,-46), (76,-40)) + curl(80, -30, 10, 1.3, 1, -1, -math.pi/2))
    both(bez((0,-51), (4,-66), (10,-74)) + curl(10, -84, 9, 1.2, 1, 1, math.pi/2))  # crown branches
    # leaves: small almond shapes along the branches
    for lx, ly in ((50,-58), (33,-64), (58,-44), (70,-58)):
        both(bez((lx, ly), (lx+7, ly-9), (lx+12, ly-2)) + bez((lx+12, ly-2), (lx+5, ly+3), (lx, ly))[1:])
    # roots spread from the hem and curl outwards
    both(bez((31,50), (48,64), (66,58)) + curl(72, 50, 9, 1.3, 1, -1, -math.pi/2), w3)
    both(bez((20,53), (30,70), (48,70)) + curl(56, 66, 7, 1.2, 1, -1, -math.pi/2))
    # knotwork links: interlaced figure-eights between the figure and the side scrolls
    for sx in (-1, 1):
        curve([(cx + sx*(98 + 11*math.sin(2*t)), HY + 34*math.sin(t)) for t in [i*2*math.pi/60 for i in range(61)]])
        curve([(cx + sx*(98 + 6*math.sin(2*t)), HY + 18*math.sin(t)) for t in [i*2*math.pi/40 for i in range(41)]])
    # mirrored spiral scrolls with tendrils in the side panels
    for side in (-1, 1):
        for sy in (-1, 1):
            ox, oy = cx + side*132, HY + sy*36
            pts = []
            for i in range(0, 141):
                t = i / 140
                ang = t * 2.6 * 2*math.pi
                r = 3 + 31 * t
                pts.append((ox + side * r * math.cos(ang), oy + sy * r * math.sin(ang)))
            curve(pts)
            tail = [(ox + side*(34 + 30*t), oy + sy*(2 + 26*math.sin(t*math.pi) - 30*t)) for t in [i/20 for i in range(21)]]
            curve(tail)

        # small diamonds between the scrolls
        mx = cx + side*176
        curve([(mx, HY-16), (mx+9, HY), (mx, HY+16), (mx-9, HY), (mx, HY-16)])

    # corner fans
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0 = cx + sx*197
            y0 = y_top(x0) + 27 if sy < 0 else y_bot(x0) - 27
            for r in (14, 23, 32):
                start = {(-1,-1): 0, (1,-1): 90, (1,1): 180, (-1,1): 270}[(sx, sy)]
                d.arc(S([x0-r, y0-r, x0+r, y0+r]), start, start+90, fill=255, width=w2)
    # collar zig-zag, ring grooves, pommel lines
    zz = [(cx-54 + i*9.0, 478 if i % 2 == 0 else 492) for i in range(13)]
    curve(zz)
    for y in RINGS:
        curve([(cx-36, y+9), (cx+36, y+9)])
    d.ellipse(S([PC[0]-24, PC[1]-24, PC[0]+24, PC[1]+24]), outline=255, width=w3)
    d.ellipse(S([PC[0]-9, PC[1]-9, PC[0]+9, PC[1]+9]), outline=255, width=w2)

    if full:
        return im
    return im.resize((W, H), Image.LANCZOS)

def prepare(metal, lines):
    steel = np.asarray(metal, dtype=np.float32)
    g = np.asarray(lines, dtype=np.float32) / 255
    h = np.asarray(lines.filter(ImageFilter.GaussianBlur(1.6)), dtype=np.float32) / 255
    emboss = (np.roll(h, 2, 0) + np.roll(h, 2, 1) - np.roll(h, -2, 0) - np.roll(h, -2, 1))
    carved = np.clip(steel + emboss * 95 * (steel > 0), 0, 255) * (1 - 0.82 * g)   # dark cut grooves
    spill = np.asarray(lines.filter(ImageFilter.GaussianBlur(4)), dtype=np.float32) / 255
    halo = np.asarray(lines.filter(ImageFilter.GaussianBlur(14)), dtype=np.float32) / 255
    body = (steel > 6).astype(np.float32)
    return carved, g, spill * body, halo * body

def compose(prep, level, flash=0.0, extra=None):
    """level = backlight strength behind the grooves (0 = plain metal, no blue anywhere)."""
    carved, g, spill, halo = prep
    rgb = np.stack([carved * 0.97, carved * 0.99, carved * 1.0], axis=-1)       # neutral steel
    rgb *= 1.0 + 0.25 * flash
    light = g * 1.25 * level + spill * 0.50 * level + halo * 0.16 * level
    rgb += light[..., None] * BLUE
    rgb += (g * max(0.0, level - 0.95) * 1.0)[..., None] * 255                    # white-hot core
    if extra is not None:
        rgb += extra
    if flash > 0:
        rgb += flash * np.array([120, 165, 255], dtype=np.float32) * 0.35
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")

def bolt_layer(progress, seed, strength):
    rnd = random.Random(seed)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    pts, y, x = [(cx + 70, -10)], -10, cx + 70
    while y < 194:
        y += rnd.randint(20, 40)
        x += rnd.randint(-50, 50) + (cx - x) * 0.2
        pts.append((x, min(y, 194)))
    n = max(2, int(len(pts) * progress))
    d.line(pts[:n], fill=255, width=7, joint="curve")
    for i in range(2, n - 1, 3):
        bx, by = pts[i]
        b = [(bx, by)]
        for _ in range(rnd.randint(2, 4)):
            bx += rnd.choice((-1, 1)) * rnd.randint(18, 46); by += rnd.randint(14, 34)
            b.append((bx, by))
        d.line(b, fill=200, width=3)
    core = np.asarray(im, dtype=np.float32) / 255
    soft = np.asarray(im.filter(ImageFilter.GaussianBlur(6)), dtype=np.float32) / 255
    wide = np.asarray(im.filter(ImageFilter.GaussianBlur(26)), dtype=np.float32) / 255
    return (core[..., None] * 255 + soft[..., None] * BLUE * 1.3 + wide[..., None] * BLUE * 0.9) * strength

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(f"{OUT}/part0"); os.makedirs(f"{OUT}/part1")
    prep = prepare(build_metal(), build_engraving())
    frames = []
    for i in range(LOOP):               # backlight breathes; fully dark (plain metal) at the low point
        t = i / LOOP
        level = max(0.0, (0.5 - 0.5 * math.cos(2 * math.pi * t)) ** 1.6 * 1.05 - 0.03)
        f = compose(prep, level)
        f.save(f"{OUT}/part0/{i:03d}.png", optimize=True); frames.append(f)
    for i in range(STRIKE):
        if i < 5:
            level, flash, extra = 0.08 * i, 0.02 * i, bolt_layer((i + 1) / 5, 11, 1.0)
        elif i < 9:
            k = i - 5
            level, flash = 1.25, (0.5, 0.18, 0.4, 0.1)[k]
            extra = bolt_layer(1.0, 11 + k, (1.0, 0.5, 0.9, 0.3)[k])
        else:
            k = (i - 9) / (STRIKE - 10)
            level, flash, extra = 1.25 - 0.25 * k, 0.08 * (1 - k), None
        f = compose(prep, level, flash, extra)
        f.save(f"{OUT}/part1/{i:03d}.png", optimize=True); frames.append(f)
    with open(f"{OUT}/desc.txt", "w", newline="\n") as fh:
        fh.write(f"{W} {H} {FPS}\n")
        fh.write("p 0 0 part0\n")
        fh.write("c 1 15 part1\n")
    with zipfile.ZipFile(f"{OUT}/bootanimation.zip", "w", zipfile.ZIP_STORED) as z:
        z.write(f"{OUT}/desc.txt", "desc.txt")
        for part in ("part0", "part1"):
            for name in sorted(os.listdir(f"{OUT}/{part}")):
                z.write(f"{OUT}/{part}/{name}", f"{part}/{name}")
    picks = [frames[0], frames[9], frames[15], frames[LOOP + 3], frames[LOOP + 5], frames[-1]]
    sheet = Image.new("RGB", (W // 2 * 3, H // 2 * 2), 0)
    for n, f in enumerate(picks):
        sheet.paste(f.resize((W // 2, H // 2), Image.LANCZOS), ((n % 3) * (W // 2), (n // 3) * (H // 2)))
    sheet.save(f"{OUT}/preview.png")
    frames[0].crop((130, 170, 770, 520)).save(f"{OUT}/detail_rest.png")
    frames[15].crop((130, 170, 770, 520)).save(f"{OUT}/detail_lit.png")
    print("frames", len(frames), "zip bytes", os.path.getsize(f"{OUT}/bootanimation.zip"))

if __name__ == "__main__":
    main()
