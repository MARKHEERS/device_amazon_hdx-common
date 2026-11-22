"""Mjolnir boot animation - real 3D hammer rendered in Blender (run: blender -b -P hammer3d.py).

v5 "forged": our own design, aimed at a gritty AAA-game look - dark hammered iron with pitting,
worn bright edges, rust in the recesses, deep carved knotwork + tree-goddess panel, aged bronze
bands, wrapped leather grip, low-key warm/cool lighting. Blue light comes from inside the carving.
Writes render/loop_NNN.png (30 frames) and render/strike_NNN.png (12 frames).
"""
import bpy, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "render")
os.makedirs(OUT, exist_ok=True)
W, H, LOOP = 900, 1200, 30
QUICK = "--quick" in sys.argv
cx = 450

def y_top(x): return 266 - 72 * math.exp(-((x - cx) / 150.0) ** 2)
def y_bot(x): return 438 + 18 * math.exp(-((x - cx) / 115.0) ** 2)
def span(x0, x1, f, n=64): return [(x0 + (x1 - x0) * i / n, f(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]
HALF = 292
HEAD = ([(cx-HALF, y_top(cx-HALF)+16)] + span(cx-HALF+14, cx+HALF-14, y_top)
        + [(cx+HALF, y_top(cx+HALF)+16), (cx+HALF, y_bot(cx+HALF)-14)]
        + span(cx+HALF-14, cx-HALF+14, y_bot) + [(cx-HALF, y_bot(cx-HALF)-14)])
PC = (cx, 972)
POMMEL = [(PC[0] + 58 * (1 + 0.24 * math.cos(3*a - math.pi/2)) * math.cos(a) * 1.12,
           PC[1] + 58 * (1 + 0.24 * math.cos(3*a - math.pi/2)) * math.sin(a) * 0.86)
          for a in [i * 2 * math.pi / 96 for i in range(96)]]
RINGS = [540, 690, 840, 908]
U = lambda px: (px - 450) / 100.0
V = lambda py: (600 - py) / 100.0

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Rig", None); scene.collection.objects.link(rig)

# ------------------------------------------------------------------ node helpers
def img(name):
    im = bpy.data.images.load(os.path.join(HERE, name)); im.colorspace_settings.name = "Non-Color"; return im

class G:
    """Tiny wrapper so node graphs read like expressions."""
    def __init__(self, tree): self.N, self.L = tree.nodes, tree.links
    def put(self, sock, v):
        if isinstance(v, (int, float)): sock.default_value = v
        else: self.L.new(v, sock)
    def m(self, op, a, b=0.0, c=0.0, clamp=False):
        n = self.N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for s, v in zip(n.inputs, (a, b, c)): self.put(s, v)
        return n.outputs[0]
    def mix(self, fac, c1, c2):
        n = self.N.new("ShaderNodeMixRGB")
        self.put(n.inputs["Fac"], fac)
        for s, v in ((n.inputs["Color1"], c1), (n.inputs["Color2"], c2)):
            if isinstance(v, tuple): s.default_value = (*v, 1)
            else: self.L.new(v, s)
        return n.outputs[0]
    def noise(self, vec, scale, detail=6.0, rough=0.55):
        n = self.N.new("ShaderNodeTexNoise"); self.L.new(vec, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        return n.outputs["Fac"]
    def remap(self, v, lo, hi):          # smooth 0..1 between lo and hi
        n = self.N.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
        self.put(n.inputs["Value"], v); n.inputs["From Min"].default_value = lo; n.inputs["From Max"].default_value = hi
        return n.outputs["Result"]

def forged(name, dark, mid, worn, rust_amt=1.0, carve=0.085, carved=True):
    """Hammered, pitted, worn metal. dark/mid/worn = recess, body and polished-edge colours."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    try: mat.displacement_method = "BOTH"
    except Exception:
        try: mat.cycles.displacement_method = "BOTH"
        except Exception: pass
    g = G(mat.node_tree); N, L = g.N, g.L
    bsdf, outn = N["Principled BSDF"], N["Material Output"]
    tc = N.new("ShaderNodeTexCoord"); tc.object = rig
    P = tc.outputs["Object"]
    big, mottle, fine = g.noise(P, 1.6, 8), g.noise(P, 6.0, 8), g.noise(P, 55.0, 4)
    stretch = N.new("ShaderNodeMapping"); stretch.inputs["Scale"].default_value = (3.0, 3.0, 90.0); L.new(P, stretch.inputs["Vector"])
    scratch = g.remap(g.noise(stretch.outputs[0], 6.0, 3), 0.62, 0.72)
    geo = N.new("ShaderNodeNewGeometry")
    edge = g.remap(geo.outputs["Pointiness"], 0.515, 0.60)                 # convex edges -> worn bright
    cavity = g.m("SUBTRACT", 1.0, g.remap(geo.outputs["Pointiness"], 0.40, 0.49))
    rust = g.m("MULTIPLY", g.remap(big, 0.56, 0.72), rust_amt)
    rust = g.m("MAXIMUM", rust, g.m("MULTIPLY", cavity, 0.8 * rust_amt))
    # carving maps (front face only)
    groove = soft = 0.0
    if carved:
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(P, sep.inputs[0])
        uv = N.new("ShaderNodeCombineXYZ")
        L.new(g.m("MULTIPLY_ADD", sep.outputs["X"], 1 / 9.0, 0.5), uv.inputs[0]); L.new(g.m("MULTIPLY_ADD", sep.outputs["Z"], 1 / 12.0, 0.5), uv.inputs[1])
        nrm = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], nrm.inputs[0])
        front = g.m("LESS_THAN", nrm.outputs["Y"], -0.55)
        def tex(file):
            t = N.new("ShaderNodeTexImage"); t.image = img(file); t.extension = "CLIP"; L.new(uv.outputs[0], t.inputs["Vector"])
            return g.m("MULTIPLY", t.outputs["Color"], front)
        groove, soft = tex("map_lines.png"), tex("map_height.png")
    # colour
    col = g.mix(g.remap(mottle, 0.30, 0.75), dark, mid)
    col = g.mix(g.m("MULTIPLY", rust, 0.85), col, (0.070, 0.034, 0.018))  # rust / grime
    col = g.mix(g.m("MULTIPLY", edge, 0.85), col, worn)                   # worn edges
    col = g.mix(g.m("MULTIPLY", scratch, 0.35), col, worn)                # fine bright scratches
    if carved: col = g.mix(groove, col, (0.006, 0.006, 0.008))
    L.new(col, bsdf.inputs["Base Color"])
    L.new(g.m("SUBTRACT", 1.0, g.m("MULTIPLY", rust, 0.75), clamp=True), bsdf.inputs["Metallic"])
    rough = g.m("ADD", 0.30, g.m("MULTIPLY", fine, 0.28))
    rough = g.m("ADD", rough, g.m("MULTIPLY", rust, 0.30))
    rough = g.m("SUBTRACT", rough, g.m("MULTIPLY", edge, 0.20), clamp=True)
    L.new(rough, bsdf.inputs["Roughness"])
    # shape: hammered dents + pits + carved grooves (real displacement) and fine bump
    h = g.m("MULTIPLY", g.m("SUBTRACT", big, 0.5), 0.07)
    h = g.m("ADD", h, g.m("MULTIPLY", g.m("SUBTRACT", mottle, 0.5), 0.022))
    if carved: h = g.m("SUBTRACT", h, g.m("MULTIPLY", soft, carve))
    disp = N.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.0; disp.inputs["Scale"].default_value = 1.0
    L.new(h, disp.inputs["Height"]); L.new(disp.outputs[0], outn.inputs["Displacement"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.02
    bh = g.m("ADD", fine, g.m("MULTIPLY", scratch, -0.6))
    if carved: bh = g.m("SUBTRACT", bh, g.m("MULTIPLY", soft, 2.5))
    L.new(bh, bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # light from inside the carving
    power = N.new("ShaderNodeValue"); power.name = "GLOW"; power.outputs[0].default_value = 0.0
    if carved:
        bsdf.inputs["Emission Color"].default_value = (0.0, 0.085, 1.0, 1)
        L.new(g.m("MULTIPLY", groove, power.outputs[0]), bsdf.inputs["Emission Strength"])
    return mat

IRON = forged("Iron", (0.022, 0.023, 0.026), (0.115, 0.12, 0.13), (0.60, 0.62, 0.66), rust_amt=0.38)
BRONZE = forged("Bronze", (0.040, 0.026, 0.012), (0.33, 0.20, 0.075), (0.80, 0.58, 0.28), rust_amt=0.35, carve=0.03)

LEATHER = bpy.data.materials.new("Leather"); LEATHER.use_nodes = True
try: LEATHER.displacement_method = "BOTH"
except Exception: pass
lg = G(LEATHER.node_tree); _b = lg.N["Principled BSDF"]
_tc = lg.N.new("ShaderNodeTexCoord"); _tc.object = rig
_wave = lg.N.new("ShaderNodeTexWave"); _wave.bands_direction = "DIAGONAL"; _wave.inputs["Scale"].default_value = 2.6
_wave.inputs["Distortion"].default_value = 1.2; _wave.inputs["Detail"].default_value = 3
lg.L.new(_tc.outputs["Object"], _wave.inputs["Vector"])
_grain = lg.noise(_tc.outputs["Object"], 45.0, 6); _blot = lg.noise(_tc.outputs["Object"], 4.0, 5)
strap = lg.remap(_wave.outputs["Fac"], 0.08, 0.30)                        # 0 in the seams between straps
lcol = lg.mix(lg.remap(_blot, 0.3, 0.75), (0.030, 0.016, 0.008), (0.095, 0.050, 0.024))
lcol = lg.mix(lg.m("SUBTRACT", 1.0, strap), lcol, (0.004, 0.003, 0.002))
lg.L.new(lcol, _b.inputs["Base Color"])
lg.L.new(lg.m("ADD", 0.52, lg.m("MULTIPLY", _grain, 0.3)), _b.inputs["Roughness"])
_d = lg.N.new("ShaderNodeDisplacement"); _d.inputs["Midlevel"].default_value = 0.0; _d.inputs["Scale"].default_value = 1.0
lg.L.new(lg.m("ADD", lg.m("MULTIPLY", strap, 0.035), lg.m("MULTIPLY", _grain, 0.006)), _d.inputs["Height"])
lg.L.new(_d.outputs[0], lg.N["Material Output"].inputs["Displacement"])

# ------------------------------------------------------------------ geometry
def finish(ob, mat, voxel):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    scene.collection.objects.link(ob); ob.parent = rig; ob.data.materials.append(mat)
    r = ob.modifiers.new("dense", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
    return ob

def slab(name, outline, depth, bevel, mat, voxel=0.022):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(U(x), 0.0, V(y)) for x, y in outline], [], [list(range(len(outline)))]); me.update()
    ob = bpy.data.objects.new(name, me)
    s = ob.modifiers.new("solid", "SOLIDIFY"); s.thickness = depth; s.offset = 0.0
    b = ob.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = math.radians(40)
    return finish(ob, mat, voxel)

def tube(name, r_top, r_bot, z_top, z_bot, mat, flat=1.0, voxel=0.02):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r_bot, radius2=r_top, depth=z_top - z_bot, location=(0, 0, (z_top + z_bot) / 2))
    ob = bpy.context.active_object; ob.name = name; ob.scale[1] = flat
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = ob.modifiers.new("bevel", "BEVEL"); b.width = 0.03; b.segments = 2; b.limit_method = "ANGLE"
    return finish(ob, mat, voxel)

slab("Head", HEAD, 2.5, 0.17, IRON)
tube("Collar", 0.86, 0.50, V(448), V(524), IRON, 0.95)
tube("Handle", 0.31, 0.37, V(522), V(926), LEATHER)
for y in RINGS:
    tube("Ring", 0.445, 0.445, V(y - 2), V(y + 20), BRONZE)
slab("Pommel", POMMEL, 1.15, 0.2, IRON)

# ------------------------------------------------------------------ light, world, camera
def light(name, kind, loc, energy, color=(1, 1, 1), size=4.0):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; scene.collection.objects.link(o)
    c = o.constraints.new("TRACK_TO"); c.target = rig; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return d
light("Key", "AREA", (-7, -8, 7), 2300, (1.0, 0.83, 0.66), 4)          # warm, from upper left
light("Fill", "AREA", (7, -9, -3), 260, (0.55, 0.70, 1.0), 9)
light("RimR", "AREA", (6.5, 6, 5), 5200, (0.36, 0.56, 1.0), 4)          # cold rims from behind
light("RimL", "AREA", (-7.5, 7, -1), 3000, (0.40, 0.60, 1.0), 5)
light("Top", "AREA", (0, 1.5, 9), 1300, (0.8, 0.88, 1.0), 3)
FLASH = light("Flash", "POINT", (0.6, -3.0, 6.4), 0.0, (0.6, 0.78, 1.0))

world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
wg = G(world.node_tree); bg = wg.N["Background"]
tcw = wg.N.new("ShaderNodeTexCoord"); sepw = wg.N.new("ShaderNodeSeparateXYZ"); wg.L.new(tcw.outputs["Generated"], sepw.inputs[0])
cr = wg.N.new("ShaderNodeValToRGB")
e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.004, 0.005, 0.008, 1); e[1].position = 1.0; e[1].color = (0.22, 0.26, 0.34, 1)
for pos, val in ((0.42, 0.006), (0.50, 0.07), (0.56, 0.012)):
    el = cr.color_ramp.elements.new(pos); el.color = (val, val * 1.05, val * 1.25, 1)
wg.L.new(wg.m("MULTIPLY_ADD", sepw.outputs["Z"], 0.5, 0.5), cr.inputs["Fac"])
lp = wg.N.new("ShaderNodeLightPath")
wg.L.new(wg.mix(lp.outputs["Is Camera Ray"], cr.outputs["Color"], (0.0, 0.0, 0.0)), bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0

cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 70; cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 24
cam = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
dist = 5.25 / math.tan(math.atan(12 / 70.0))
cam.location = (0, -dist, -0.05); cam.rotation_euler = (math.radians(90), 0, 0)

# ------------------------------------------------------------------ render setup
scene.render.engine = "CYCLES"
scene.cycles.samples = 40 if QUICK else 96
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices: d.use = True
                scene.cycles.device = "GPU"; print("GPU:", kind); break
        except Exception as ex: print("no", kind, ex)
except Exception as ex: print("CPU render:", ex)
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGB"
try:
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
except Exception as ex:
    print("view transform:", ex)

def set_glow(v):
    for m in (IRON, BRONZE):
        m.node_tree.nodes["GLOW"].outputs[0].default_value = v

def shot(name, glow, sway, flash=0.0):
    set_glow(glow); FLASH.energy = flash
    rig.rotation_euler = (math.radians(-4 + 2.0 * math.sin(sway * 2)), math.radians(3.5), math.radians(13) * math.sin(sway))
    scene.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)

if QUICK:
    shot("test_rest.png", 0.0, 0.6); shot("test_lit.png", 7.0, -0.6)
else:
    for i in range(LOOP):
        t = i / LOOP
        level = max(0.0, (0.5 - 0.5 * math.cos(2 * math.pi * t)) ** 1.6 * 1.05 - 0.03)
        shot("loop_%03d.png" % i, 8.0 * level, 2 * math.pi * t)
    STRIKE = [(0.0, 0), (0.4, 0), (0.9, 0), (1.6, 0), (2.6, 600), (14.0, 16000), (12.0, 5000), (14.0, 12000),
              (12.0, 3000), (11.0, 900), (10.0, 250), (10.0, 0)]
    for k, (glow, flash) in enumerate(STRIKE):
        shot("strike_%03d.png" % k, glow, 0.0, flash)
print("HAMMER3D_DONE")
