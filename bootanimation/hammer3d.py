"""Mjolnir boot animation - real 3D hammer rendered in Blender (run: blender -b -P hammer3d.py).

v6 "dark iron": all-metal war hammer in our own design - block head with riveted straps and
stepped striking faces, recessed panel with raised woven knotwork (maps from knot_maps.py),
stacked collars, diamond-cut metal grip, ringed lower grip, flared pommel with a ring.
Scratched dark gunmetal; blue light leaks from behind the knotwork.
Writes render/loop_NNN.png (30 frames) and render/strike_NNN.png (12 frames).
"""
import bpy, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "render")
os.makedirs(OUT, exist_ok=True)
W, H, LOOP = 900, 1200, 30
QUICK = "--quick" in sys.argv
cx = 450
U = lambda px: (px - 450) / 100.0        # frame pixels -> scene x
V = lambda py: (600 - py) / 100.0        # frame pixels -> scene z (up)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Rig", None); scene.collection.objects.link(rig)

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
    def noise(self, vec, scale, detail=6.0):
        n = self.N.new("ShaderNodeTexNoise"); self.L.new(vec, n.inputs["Vector"])
        n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        return n.outputs["Fac"]
    def remap(self, v, lo, hi):
        n = self.N.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
        self.put(n.inputs["Value"], v); n.inputs["From Min"].default_value = lo; n.inputs["From Max"].default_value = hi
        return n.outputs["Result"]

def iron(name, relief=False, knurl=False, tone=1.0):
    """Scratched dark gunmetal with worn edges. relief = head panel maps, knurl = diamond-cut grip."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    try: mat.displacement_method = "BOTH"
    except Exception: pass
    g = G(mat.node_tree); N, L = g.N, g.L
    bsdf, outn = N["Principled BSDF"], N["Material Output"]
    tc = N.new("ShaderNodeTexCoord"); tc.object = rig
    P = tc.outputs["Object"]
    big, mottle, fine = g.noise(P, 1.3, 8), g.noise(P, 7.0, 8), g.noise(P, 70.0, 4)
    def scratches(sx, sy, sz, scale, lo):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, sy, sz)
        mp.inputs["Rotation"].default_value = (0.3, 0.5, 0.4); L.new(P, mp.inputs["Vector"])
        return g.remap(g.noise(mp.outputs[0], scale, 2), lo, lo + 0.05)
    scr = g.m("MAXIMUM", scratches(2, 2, 120, 5.0, 0.66), scratches(140, 2, 3, 4.0, 0.68))
    geo = N.new("ShaderNodeNewGeometry")
    edge = g.remap(geo.outputs["Pointiness"], 0.52, 0.62)
    cavity = g.m("SUBTRACT", 1.0, g.remap(geo.outputs["Pointiness"], 0.38, 0.49))
    dark, mid, worn = (0.012 * tone, 0.013 * tone, 0.015 * tone), (0.060 * tone, 0.064 * tone, 0.071 * tone), (0.42, 0.44, 0.47)
    col = g.mix(g.remap(mottle, 0.25, 0.8), dark, mid)
    col = g.mix(g.m("MULTIPLY", g.remap(big, 0.6, 0.78), 0.5), col, (0.030, 0.022, 0.016))   # faint oxide blotches
    col = g.mix(g.m("MULTIPLY", cavity, 0.7), col, (0.004, 0.004, 0.005))                    # grime in recesses
    col = g.mix(g.m("MULTIPLY", edge, 0.8), col, worn)                                       # worn bright edges
    col = g.mix(g.m("MULTIPLY", scr, 0.5), col, worn)                                        # scratches
    rough = g.m("ADD", 0.34, g.m("MULTIPLY", fine, 0.22))
    rough = g.m("SUBTRACT", rough, g.m("MULTIPLY", g.m("MAXIMUM", edge, scr), 0.16), clamp=True)
    h = g.m("MULTIPLY", g.m("SUBTRACT", big, 0.5), 0.022)                                    # gentle forged unevenness
    bh = g.m("ADD", g.m("MULTIPLY", fine, 0.6), g.m("MULTIPLY", scr, -1.0))
    power = N.new("ShaderNodeValue"); power.name = "GLOW"; power.outputs[0].default_value = 0.0
    if relief:
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(P, sep.inputs[0])
        uv = N.new("ShaderNodeCombineXYZ")
        L.new(g.m("MULTIPLY_ADD", sep.outputs["X"], 1 / 9.0, 0.5), uv.inputs[0]); L.new(g.m("MULTIPLY_ADD", sep.outputs["Z"], 1 / 12.0, 0.5), uv.inputs[1])
        nrm = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], nrm.inputs[0])
        front = g.m("LESS_THAN", nrm.outputs["Y"], -0.6)
        def tex(file):
            t = N.new("ShaderNodeTexImage"); t.image = img(file); t.extension = "CLIP"; L.new(uv.outputs[0], t.inputs["Vector"]); return t.outputs["Color"]
        hmap = g.m("MULTIPLY_ADD", g.m("SUBTRACT", tex("map_relief.png"), 0.35), front, 0.35)   # 0.35 away from the front face
        glow = g.m("MULTIPLY", tex("map_glow.png"), front)
        h = g.m("ADD", h, g.m("MULTIPLY", g.m("SUBTRACT", hmap, 0.35), 0.13))
        bh = g.m("ADD", bh, g.m("MULTIPLY", hmap, 3.0))
        col = g.mix(g.remap(hmap, 0.28, 0.05), col, (0.004, 0.004, 0.005))                   # dark panel floor
        col = g.mix(g.m("MULTIPLY", g.remap(hmap, 0.80, 0.98), 0.35), col, worn)             # rubbed tops of the knot
        bsdf.inputs["Emission Color"].default_value = (0.0, 0.085, 1.0, 1)
        L.new(g.m("MULTIPLY", glow, power.outputs[0]), bsdf.inputs["Emission Strength"])
    if knurl:
        sep = N.new("ShaderNodeSeparateXYZ"); L.new(P, sep.inputs[0])
        ang = g.m("ARCTAN2", sep.outputs["Y"], sep.outputs["X"])
        a = g.m("ABSOLUTE", g.m("SINE", g.m("ADD", g.m("MULTIPLY", ang, 4.0), g.m("MULTIPLY", sep.outputs["Z"], 7.5))))
        b = g.m("ABSOLUTE", g.m("SINE", g.m("SUBTRACT", g.m("MULTIPLY", ang, 4.0), g.m("MULTIPLY", sep.outputs["Z"], 7.5))))
        cut = g.m("SUBTRACT", 1.0, g.remap(g.m("MINIMUM", a, b), 0.0, 0.22))                   # 1 in the grooves
        pillow = g.remap(g.m("MINIMUM", a, b), 0.0, 0.9)                                      # domed diamonds
        h = g.m("ADD", h, g.m("SUBTRACT", g.m("MULTIPLY", pillow, 0.022), g.m("MULTIPLY", cut, 0.03)))
        col = g.mix(g.m("MULTIPLY", cut, 0.9), col, (0.003, 0.003, 0.004))
    L.new(col, bsdf.inputs["Base Color"]); bsdf.inputs["Metallic"].default_value = 1.0
    L.new(rough, bsdf.inputs["Roughness"])
    disp = N.new("ShaderNodeDisplacement"); disp.inputs["Midlevel"].default_value = 0.0; disp.inputs["Scale"].default_value = 1.0
    L.new(h, disp.inputs["Height"]); L.new(disp.outputs[0], outn.inputs["Displacement"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4; bump.inputs["Distance"].default_value = 0.015
    L.new(bh, bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

HEADM, PLAIN, GRIP = iron("HeadIron", relief=True), iron("Iron", tone=1.15), iron("Grip", knurl=True)

# ------------------------------------------------------------------ geometry
def finish(ob, mat, voxel):
    for c in list(ob.users_collection): c.objects.unlink(ob)
    scene.collection.objects.link(ob); ob.parent = rig; ob.data.materials.append(mat)
    if voxel:
        r = ob.modifiers.new("dense", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
    else:
        for p in ob.data.polygons: p.use_smooth = True
    return ob

def box(x0, x1, y0, y1, depth, mat, bevel=0.035, voxel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((U(x0) + U(x1)) / 2, 0, (V(y0) + V(y1)) / 2))
    ob = bpy.context.active_object; ob.scale = (abs(U(x1) - U(x0)), depth, abs(V(y0) - V(y1)))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = ob.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 3
    return finish(ob, mat, voxel)

def tube(r_top, r_bot, y_top, y_bot, mat, voxel=0.018, bevel=0.02):
    bpy.ops.mesh.primitive_cone_add(vertices=72, radius1=r_bot, radius2=r_top, depth=V(y_top) - V(y_bot), location=(0, 0, (V(y_top) + V(y_bot)) / 2))
    ob = bpy.context.active_object
    b = ob.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    return finish(ob, mat, voxel)

def ball(x, y, z, r, mat, flat=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r, location=(x, y, z))
    ob = bpy.context.active_object; ob.scale = flat
    return finish(ob, mat, 0)

box(cx-205, cx+205, 232, 448, 2.30, HEADM, 0.04)                 # centre block with the knotwork panel
for s in (-1, 1):
    box(cx+s*205, cx+s*250, 220, 460, 2.56, PLAIN, 0.03)          # riveted strap
    box(cx+s*250, cx+s*276, 229, 451, 2.36, PLAIN, 0.03)          # step
    box(cx+s*276, cx+s*302, 243, 437, 2.06, PLAIN, 0.10)          # striking face
    for y in (258, 340, 422):
        for side in (-1, 1):
            ball(U(cx + s*227.5), side * 1.28, V(y), 0.085, PLAIN, (1, 0.6, 1))
    for xx in (cx + s*215, cx + s*240):                           # rivets under the strap ends
        ball(U(xx), 0.0, V(460), 0.06, PLAIN, (1, 1, 0.6))
ball(0, 0, V(232), 0.46, PLAIN, (1.25, 1.0, 0.36))                # boss on top
tube(0.52, 0.52, 448, 470, PLAIN)                                 # neck
tube(0.34, 0.34, 468, 522, PLAIN)
tube(0.47, 0.47, 520, 540, PLAIN); tube(0.40, 0.40, 538, 558, PLAIN); tube(0.47, 0.47, 556, 576, PLAIN)   # collars
tube(0.30, 0.31, 574, 772, GRIP, voxel=0.014)                     # diamond-cut grip
y = 770
while y < 926:                                                    # stacked rings on the lower grip
    tube(0.345, 0.345, y, y + 13, PLAIN, bevel=0.03); tube(0.305, 0.305, y + 12, y + 20, PLAIN)
    y += 19
tube(0.31, 0.56, 924, 984, PLAIN); tube(0.61, 0.61, 982, 996, PLAIN, bevel=0.03)   # flared pommel
tube(0.16, 0.10, 995, 1004, PLAIN)
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.028, location=(0, 0, V(1014)), rotation=(math.radians(90), 0, 0))
finish(bpy.context.active_object, PLAIN, 0)

# ------------------------------------------------------------------ light, world, camera
def light(name, kind, loc, energy, color=(1, 1, 1), size=4.0):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; scene.collection.objects.link(o)
    c = o.constraints.new("TRACK_TO"); c.target = rig; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    return d
light("Key", "AREA", (-6, -9, 7), 3800, (1.0, 0.95, 0.90), 5)
light("Fill", "AREA", (7, -10, -2), 500, (0.70, 0.80, 1.0), 10)
light("RimR", "AREA", (6.5, 6, 5), 6500, (0.42, 0.60, 1.0), 4)
light("RimL", "AREA", (-7.5, 7, -1), 3600, (0.45, 0.62, 1.0), 5)
light("Top", "AREA", (0, 0.5, 9), 2600, (0.85, 0.92, 1.0), 4)
FLASH = light("Flash", "POINT", (0.6, -3.0, 6.4), 0.0, (0.6, 0.78, 1.0))

world = bpy.data.worlds.new("World"); scene.world = world; world.use_nodes = True
wg = G(world.node_tree); bg = wg.N["Background"]
tcw = wg.N.new("ShaderNodeTexCoord"); sepw = wg.N.new("ShaderNodeSeparateXYZ"); wg.L.new(tcw.outputs["Generated"], sepw.inputs[0])
cr = wg.N.new("ShaderNodeValToRGB")
e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.004, 0.005, 0.008, 1); e[1].position = 1.0; e[1].color = (0.42, 0.46, 0.55, 1)
for pos, val in ((0.40, 0.008), (0.50, 0.16), (0.57, 0.02), (0.80, 0.22)):
    el = cr.color_ramp.elements.new(pos); el.color = (val, val * 1.04, val * 1.18, 1)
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

def shot(name, glow, sway, flash=0.0):
    HEADM.node_tree.nodes["GLOW"].outputs[0].default_value = glow; FLASH.energy = flash
    rig.rotation_euler = (math.radians(-5 + 2.0 * math.sin(sway * 2)), math.radians(3.0), math.radians(20) * math.sin(sway))
    scene.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)

if QUICK:
    shot("test_rest.png", 0.0, 0.9); shot("test_lit.png", 9.0, -0.6)
else:
    for i in range(LOOP):
        t = i / LOOP
        level = max(0.0, (0.5 - 0.5 * math.cos(2 * math.pi * t)) ** 1.6 * 1.05 - 0.03)
        shot("loop_%03d.png" % i, 10.0 * level, 2 * math.pi * t)
    STRIKE = [(0.0, 0), (0.5, 0), (1.1, 0), (2.0, 0), (3.2, 600), (18.0, 16000), (15.0, 5000), (18.0, 12000),
              (15.0, 3000), (14.0, 900), (13.0, 250), (13.0, 0)]
    for k, (glow, flash) in enumerate(STRIKE):
        shot("strike_%03d.png" % k, glow, 0.0, flash)
print("HAMMER3D_DONE")
