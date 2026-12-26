"""Realistic 3D highlight covers (Blender/Cycles).  python3 render3d.py <scene> <size> <samples> <out.png>
needs: pip install bpy; HDRI folder in $HDRI (Poly Haven, CC0). Fonts: ../../elmira-waqf/fonts"""
import bpy, bmesh, sys, os, math, random
from math import sin, cos, pi, radians as rad
from mathutils import Vector
name, size, samples, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), os.path.abspath(sys.argv[4])
HDRI = os.environ["HDRI"]; HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; col = S.collection
S.render.engine = "CYCLES"; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.device = "CPU"
S.render.resolution_x = S.render.resolution_y = size; S.render.filepath = out; S.render.image_settings.file_format = "PNG"

def world(f, strength=1, rot=0):
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(f"{HDRI}/{f}.hdr"); m = n.new("ShaderNodeMapping"); c = n.new("ShaderNodeTexCoord")
    m.inputs["Rotation"].default_value[2] = rad(rot); l.new(c.outputs["Generated"], m.inputs[0]); l.new(m.outputs[0], e.inputs[0]); l.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
def sky(stops, strength=1, glow=None):
    """clear-sky gradient by elevation (0 = horizon, 1 = zenith) + optional glow (direction, colour, power, amount)"""
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]; tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); r = n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (o, c) in zip(e, stops): q.position = o; q.color = (*c, 1)
    l.new(tc.outputs["Generated"], sp.inputs[0]); l.new(sp.outputs[2], r.inputs[0]); last = r.outputs[0]
    if glow:
        d = n.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = Vector(glow[0]).normalized(); l.new(tc.outputs["Generated"], d.inputs[0]); m = n.new("ShaderNodeMath"); m.operation = "MAXIMUM"; m.inputs[1].default_value = 0; l.new(d.outputs["Value"], m.inputs[0]); q = n.new("ShaderNodeMath"); q.operation = "POWER"; q.inputs[1].default_value = glow[2]; l.new(m.outputs[0], q.inputs[0]); k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = glow[3]; l.new(q.outputs[0], k.inputs[0])
        x = n.new("ShaderNodeMixRGB"); x.blend_type = "ADD"; x.inputs[2].default_value = (*glow[1], 1); l.new(k.outputs[0], x.inputs[0]); l.new(last, x.inputs[1]); last = x.outputs[0]
    l.new(last, bg.inputs[0]); bg.inputs[1].default_value = strength
SUNSET = [(0, (1.0, .36, .09)), (.08, (.95, .42, .16)), (.2, (.50, .38, .36)), (.38, (.10, .24, .46)), (1, (.02, .09, .30))]
SUNSET_TELE = [(0, (1.0, .40, .12)), (.05, (.92, .46, .22)), (.12, (.46, .42, .46)), (.22, (.09, .27, .52)), (1, (.02, .10, .33))]  # for long lenses
def cam(loc, tgt, lens, fstop=None, focus=None):
    c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.lens = lens; c.clip_end = 20000; S.camera = o
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(tgt) - Vector(loc)).length
def light(kind, loc, tgt, e, color, size_=1):
    d = bpy.data.lights.new("l", kind); d.energy = e; d.color = color; o = bpy.data.objects.new("l", d); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if kind == "SUN": d.angle = rad(size_)
    else: d.size = size_
def mat(name, c, rough=.5, metal=0, noise=None, bump=None, emis=None, coat=0):
    """noise=(scale, second colour); bump=(scale, strength, distance)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    tc = n.new("ShaderNodeTexCoord")
    def nz(s, d=8):
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = s; t.inputs["Detail"].default_value = d; l.new(tc.outputs["Object"], t.inputs["Vector"]); return t
    if noise:
        r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (*noise[1], 1); r.color_ramp.elements[1].color = (*c, 1); l.new(nz(noise[0]).outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"])
    if bump:
        u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump[1]; u.inputs["Distance"].default_value = bump[2]; l.new(nz(bump[0]).outputs[0], u.inputs["Height"]); l.new(u.outputs[0], b.inputs["Normal"])
    if emis: b.inputs["Emission Color"].default_value = (*emis[0], 1); b.inputs["Emission Strength"].default_value = emis[1]
    return m
def mesh(v, f, m, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new("m"); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new("o", me); col.objects.link(o); o.location = loc
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update(); return o
def bevel(o, w, seg=3):
    b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; return o
def box(x0, x1, y0, y1, z0, z1, m, bv=0):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    o = mesh(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m); return bevel(o, bv) if bv else o
def lathe(prof, m, loc=(0, 0, 0), n=96, smooth=True, rib=None):
    v, f = [], []
    for r, z in prof:
        for i in range(n):
            a = 2 * pi * i / n; k = r * (1 + (rib[1] * abs(cos(a * rib[0] / 2)) ** 6 if rib else 0)); v.append((k * cos(a), k * sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return mesh(v, f, m, smooth, loc)
def spline(cu, pts):
    s = cu.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = True
    for p, q in zip(s.points, pts): p.co = (*q, 0, 1)
def arcade(m, w, h, n, depth, loc, rot=0, aw=.62, top=.8, dark=None):
    cu = bpy.data.curves.new("a", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2; spline(cu, [(0, 0), (w * n, 0), (w * n, h), (0, h)])
    for i in range(n):
        c, r = w * (i + .5), w * aw / 2; zt = h * top - r * 1.25; pts = [(c - r, .01), (c + r, .01)]
        pts += [(c + r * cos(a), zt + 1.25 * r * sin(a) ** .9) for a in [pi * k / 24 for k in range(1, 12)]] + [(c, zt + 1.3 * r)] + [(c + r * cos(a), zt + 1.25 * r * sin(a) ** .9) for a in [pi * k / 24 for k in range(13, 24)]]; spline(cu, pts)
    cu.materials.append(m); o = bpy.data.objects.new("a", cu); col.objects.link(o); o.rotation_euler = (pi / 2, 0, rot); o.location = loc; return o
def crescent(m, x, y, z, r, rot=0):
    pts = [(r * cos(a), r * sin(a)) for a in [rad(120) + rad(300) * k / 40 for k in range(41)]]; pts += [(.76 * r * cos(a), .16 * r + .8 * r * sin(a)) for a in [rad(60) - rad(300) * k / 40 for k in range(41)]]
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = r * .08; spline(cu, pts); cu.materials.append(m); o = bpy.data.objects.new("c", cu); col.objects.link(o); o.rotation_euler = (pi / 2, 0, rot); o.location = (x, y, z)
def finial(m, x, y, z, s):
    prof = [(.1, 0), (.12, .3), (.45, .7), (.5, 1), (.3, 1.4), (.1, 1.6), (.1, 1.9), (.32, 2.2), (.32, 2.5), (.1, 2.8), (.07, 3.6), (0, 3.7)]; lathe([(a * s, b * s) for a, b in prof], m, (x, y, z), 32); crescent(m, x, y, z + 4.45 * s, .85 * s)
gold = lambda: mat("gold", (.95, .58, .16), .24, 1, bump=(6, .15, .02))

def sport():
    world("gym_01", .30, 200); steel = mat("steel", (.86, .87, .9), .17, 1); rub = mat("rub", (.018, .019, .022), .42, bump=(60, .25, .002)); red = mat("red", (.85, .05, .015), .3, coat=.6)
    fl = mat("floor", (.022, .022, .025), .3, noise=(9, (.01, .01, .012)), bump=(90, .3, .002)); mesh([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], fl)
    P = bpy.data.objects.new("p", None); col.objects.link(P); parts = [lathe([(.0, -1.05), (.115, -1.05), (.135, -.7), (.15, -.3), (.15, .3), (.135, .7), (.115, 1.05), (0, 1.05)], steel)]
    v = []; k = parts[0].data.materials[0].node_tree; w = k.nodes.new("ShaderNodeTexWave"); w2 = k.nodes.new("ShaderNodeTexWave")
    for s in (-1, 1):
        for z0, R, t in ((.62, .74, .3), (.95, .62, .26), (1.24, .48, .22)):
            pr = [(0, 0), (R - .16, 0), (R - .13, .03), (R - .04, .0), (R, .05), (R, t - .05), (R - .04, t), (R - .13, t - .03), (R - .16, t - .03), (0, t - .03)]
            o = lathe([(r, s * (z0 + z)) for r, z in pr], rub, n=128); parts.append(bevel(o, .012)); parts.append(lathe([(R - .105, s * (z0 + t - .034)), (R - .1, s * (z0 + t - .012)), (R - .085, s * (z0 + t - .012)), (R - .08, s * (z0 + t - .034))], red, n=128))
        parts.append(bevel(lathe([(0, s * 1.4), (.2, s * 1.4), (.2, s * 1.56), (.15, s * 1.6), (0, s * 1.6)], steel), .01))
    for i in range(46):  # knurl rings
        z = -.52 + i * 1.04 / 45; parts.append(lathe([(.146, z - .008), (.158, z), (.146, z + .008)], steel, n=48))
    for o in parts: o.parent = P
    P.rotation_euler = (0, pi / 2, rad(-32)); P.rotation_mode = "XYZ"; P.location = (0, 0, .74)
    light("AREA", (-3.8, 3.4, 4.4), (0, 0, .7), 330, (1, .25, .05), 1.4); light("AREA", (3.6, 1.8, 2.6), (0, 0, .7), 420, (1, .5, .14), 1.6); light("AREA", (.5, -4, 4.5), (0, 0, .6), 170, (1, .93, .85), 2.5)
    cam((0, -7.6, 1.75), (0, 0, .82), 60, .9)

def saudi():
    sky(SUNSET, .75, ((-.35, 1, .10), (1, .5, .14), 30, 1.2)); sand = mat("sand", (.74, .34, .11), .9, noise=(.05, (.62, .26, .08)))
    n, l = sand.node_tree.nodes, sand.node_tree.links; tc = n.new("ShaderNodeTexCoord"); wv = n.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = .75; wv.inputs["Distortion"].default_value = 7; wv.inputs["Detail"].default_value = 3; wv.inputs["Detail Scale"].default_value = .5; wv.bands_direction = "Y"
    u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .55; u.inputs["Distance"].default_value = .12; l.new(tc.outputs["Object"], wv.inputs["Vector"]); l.new(wv.outputs[0], u.inputs["Height"]); l.new(u.outputs[0], n["Principled BSDF"].inputs["Normal"])
    def H(x, y):
        z = 0
        for cy, A, ph, wl in ((14, 3.2, .4, 46), (42, 7, 2.1, 70), (88, 13, 4.4, 120), (160, 21, 1.2, 190)):
            c = cy + 7 * sin(x / wl * 2 * pi + ph) + 3 * sin(x / wl * 4.3 * pi + ph * 2); d = y - c; a = A * (.8 + .3 * sin(x / wl * 3 + ph)); z = max(z, a * (math.exp(-((d / (A * 2.6)) ** 2)) if d < 0 else max(0, 1 - d / (A * 1.7))))
        return z + .12 * sin(x * .3 + y * .22)
    nx, ny = 560, 560; v = [(x, y, H(x, y)) for y in [-12 + 240 * (j / ny) ** 1.6 for j in range(ny + 1)] for x in [-120 + 240 * i / nx for i in range(nx + 1)]]
    mesh(v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], sand, True)
    tr = mat("trunk", (.23, .13, .07), .95, noise=(3, (.1, .055, .03)), bump=(9, .9, .08)); lf = mat("leaf", (.14, .28, .05), .45, noise=(2, (.075, .17, .03)))
    def palm(x, y, h, s, lean):
        z0 = H(x, y) - .4; prof = []; N = int(h / .16)
        for i in range(N): z = i * h / N; r = s * (.3 - .1 * i / N + (.12 if i < 4 else 0)); prof += [(r * .88, z), (r * 1.12, z + h / N * .8)]
        o = lathe(prof, tr, (x, y, z0), 20)
        for q in o.data.vertices: q.co.x += lean * (q.co.z / h) ** 2
        cx, cz = x + lean, z0 + h; vs, fs = [], []
        for k in range(64):
            az = random.uniform(0, 2 * pi); el = rad(random.choice([75, 55, 35, 15, -10, -35]) + random.uniform(-9, 9)); L = s * random.uniform(3.0, 3.7); p = Vector((cx, y, cz)); d = Vector((cos(az) * cos(el), sin(az) * cos(el), sin(el))); side = Vector((-sin(az), cos(az), 0)); M = 46
            for j in range(M):
                t = j / M; p = p + d * (L / M); d = (d + Vector((0, 0, -.043))).normalized(); up = side.cross(d); ll = s * .78 * sin(pi * min(1, .12 + t * .9)) ** .7
                for sg in (-1, 1):
                    q = (side * sg * .8 + d * .62 + up * (.28 + random.uniform(-.12, .12))).normalized() * ll; b = d * s * .028; e = len(vs); vs += [tuple(p - b), tuple(p + b), tuple(p + q * .6 + b * .8), tuple(p + q + Vector((0, 0, -.1 * ll))), tuple(p + q * .6 - b * .8)]; fs.append((e, e + 1, e + 2, e + 3, e + 4))
                e = len(vs); w = s * .03 * (1 - t); vs += [tuple(p - side * w), tuple(p + side * w), tuple(p + side * w + d * L / M), tuple(p - side * w + d * L / M)]; fs.append((e, e + 1, e + 2, e + 3))
        mesh(vs, fs, lf)
        dt = mat("dates", (.55, .2, .03), .4)
        for k in range(7):
            a = k * 2 * pi / 7
            for _ in range(38): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=s * .055, location=(cx + s * (.55 * cos(a) + random.gauss(0, .1)), y + s * (.55 * sin(a) + random.gauss(0, .1)), cz - s * random.uniform(.25, .95))); bpy.context.object.data.materials.append(dt)
    palm(-1.6, 13, 7.6, 1.15, .7); palm(3.1, 17, 5.6, .95, -.5)
    light("SUN", (60, 42, 20), (0, 14, 2), 5.2, (1, .5, .2), 1.0); cam((0, -9, 3.4), (.3, 14, 6.0), 36)

def mekka():
    sky(SUNSET_TELE, .66, ((.6, 1, .16), (1, .5, .16), 14, .9)); W, D, Ht = 11.7, 10.4, 13.1
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    F = os.path.join(HERE, "../../elmira-waqf/fonts/Amiri-700.ttf"); phrase = "لا إله إلا الله محمد رسول الله"
    def cloth(path, w, seed):  # colour + mask of gold embroidery; real words only
        px = 170; I = Image.new("L", (int(w * px), int(Ht * px)), 0); J = Image.new("L", I.size, 0); d, j = ImageDraw.Draw(I), ImageDraw.Draw(J); top = 3.0; bh = .95
        d.rectangle((0, top * px, I.width, (top + bh) * px), outline=255, width=16); d.rectangle((0, (top + .1) * px, I.width, (top + bh - .1) * px), outline=200, width=5)
        n = 3; cw = I.width / n; fs = int(.62 * px); ft = ImageFont.truetype(F, fs)
        while d.textlength(phrase, font=ft, direction="rtl", language="ar") > cw - 110: fs -= 2; ft = ImageFont.truetype(F, fs)  # the whole phrase must fit its panel
        for i in range(n):
            x0, x1 = i * cw + 14, (i + 1) * cw - 14; d.rounded_rectangle((x0, (top + .15) * px, x1, (top + bh - .15) * px), 50, outline=255, width=7); d.text(((x0 + x1) / 2, (top + bh / 2) * px), phrase, font=ft, fill=255, anchor="mm", direction="rtl", language="ar")
        f2 = ImageFont.truetype(F, int(.42 * px))
        for i in range(n):
            x = (i + .5) * cw; y = (top + bh + .75) * px; d.rounded_rectangle((x - 175, y - 72, x + 175, y + 72), 60, outline=255, width=7); d.text((x, y), "يا الله", font=f2, fill=255, anchor="mm", direction="rtl", language="ar")
        f3 = ImageFont.truetype(F, 58)
        for r in range(int(Ht * px / 120) + 1):
            for c in range(int(I.width / 210) + 2): j.text((c * 210 + (r % 2) * 105, r * 120), "الله", font=f3, fill=255, anchor="mm", direction="rtl", language="ar")
        I.save(path + "_g.png"); J.save(path + "_j.png")
    def kis(tag, w):
        path = os.path.join(os.environ.get("TMPDIR", "/tmp"), "kiswa_" + tag); cloth(path, w, 1); m = mat("k" + tag, (.012, .011, .012), .62); n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
        def im(p): t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p); t.image.colorspace_settings.name = "Non-Color"; return t
        g, j = im(path + "_g.png"), im(path + "_j.png")
        mx = n.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = (.012, .011, .012, 1); mx.inputs[2].default_value = (.95, .56, .15, 1); l.new(g.outputs[0], mx.inputs[0]); l.new(mx.outputs[0], b.inputs["Base Color"]); l.new(g.outputs[0], b.inputs["Metallic"])
        r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = .68; r.inputs["To Max"].default_value = .4; ad = n.new("ShaderNodeMath"); ad.operation = "MAXIMUM"; l.new(g.outputs[0], ad.inputs[0]); l.new(j.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Roughness"])
        u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = .6; u.inputs["Distance"].default_value = .03; l.new(ad.outputs[0], u.inputs["Height"]); l.new(u.outputs[0], b.inputs["Normal"]); return m
    def wall(p0, p1, m, nrm):  # cloth with soft vertical folds
        nu, nv = 260, 120; v = []; uv = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                a, z = i / nu, j / nv; e = min(1, 12 * min(a, 1 - a)); d = e * (1 - .75 * z) * (.028 * sin(a * 58 + 1.3 * sin(z * 4)) + .012 * sin(a * 131 + z * 3)); v.append((p0[0] + (p1[0] - p0[0]) * a + nrm[0] * d, p0[1] + (p1[1] - p0[1]) * a + nrm[1] * d, .55 + z * (Ht - .55))); uv.append((a, (.55 + z * (Ht - .55)) / Ht))
        o = mesh(v, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], m, True); L = o.data.uv_layers.new()
        for q in o.data.loops: L.data[q.index].uv = uv[q.vertex_index]
    # corner of the Black Stone at the origin: door wall runs to the right (+x), the other wall to the back-left (+y)
    wall((0, 0), (W, 0), kis("r", W), (0, -1)); wall((0, D), (0, 0), kis("l", D), (-1, 0)); blk = mat("roof", (.05, .05, .05), .8); box(.2, W - .2, .2, D - .2, .3, Ht - .05, blk); wm = mat("wm", (.86, .83, .78), .25, noise=(1.2, (.72, .68, .62)))
    box(-.12, W + .12, -.12, .12, Ht - .1, Ht + .12, blk, .04); box(-.12, .12, -.12, D + .1, Ht - .1, Ht + .12, blk, .04); box(-.45, W + .45, -.45, D + .45, 0, .32, wm, .06); box(-.25, W + .25, -.25, D + .25, .3, .6, wm, .1)
    G = gold(); box(2.0, 4.1, -.22, 0, 2.1, 5.35, G, .05); box(2.2, 3.03, -.3, 0, 2.3, 5.1, G, .04); box(3.07, 3.9, -.3, 0, 2.3, 5.1, G, .04)
    for x in (2.61, 3.49):
        for z in (2.75, 3.4, 4.05, 4.7): box(x - .28, x + .28, -.35, 0, z - .22, z + .22, G, .04)
    sv = mat("silver", (.85, .85, .87), .2, 1); bpy.ops.mesh.primitive_torus_add(major_radius=.3, minor_radius=.11, location=(-.12, -.12, 1.45), rotation=(pi / 2, 0, -pi / 4)); bpy.context.object.data.materials.append(sv)
    fm = mat("floor", (.9, .87, .82), .16, noise=(.35, (.8, .765, .71))); n, l = fm.node_tree.nodes, fm.node_tree.links; br = n.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1; br.inputs["Brick Width"].default_value = 1.2; br.inputs["Row Height"].default_value = 1.2; br.offset = 0; br.inputs["Mortar Size"].default_value = .012; br.inputs["Color1"].default_value = (.9, .87, .82, 1); br.inputs["Color2"].default_value = (.82, .79, .74, 1); br.inputs["Mortar"].default_value = (.5, .47, .43, 1); tc = n.new("ShaderNodeTexCoord"); l.new(tc.outputs["Object"], br.inputs["Vector"]); l.new(br.outputs[0], n["Principled BSDF"].inputs["Base Color"])
    mesh([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [(0, 1, 2, 3)], fm)
    st = mat("st", (.83, .74, .62), .6, noise=(.4, (.74, .64, .52))); dk = mat("dk", (.2, .13, .08), .8); dirv = Vector((1, 1, 0)).normalized(); sd = Vector((1, -1, 0)).normalized(); rot = -pi / 4
    for tier, (dist, z, h) in enumerate(((62, 0, 11), (66, 11, 10))):
        o = Vector((5.8, 5.2, 0)) + dirv * dist - sd * 100; arcade(st, 5, h, 40, 1.4, (o.x, o.y, z), rot); q = o + dirv * 5; arcade(dk, 100, h, 2, .2, (q.x, q.y, z), rot, .01, .3)
    light("SUN", (-14, -50, 26), (0, 0, 0), 3.1, (1, .62, .32), .8); c = Vector((4.2, 3.6, 0)); cam((c.x - 23, c.y - 31, 11.5), (4.3, 3.8, 6.3), 47)

def medina():
    sky(SUNSET_TELE, .75, ((.35, 1, .05), (1, .5, .16), 16, .9))
    gr = mat("green", (.006, .105, .038), .42, noise=(.55, (.012, .16, .062)), bump=(4, .2, .04), coat=.08); st = mat("stone", (.78, .66, .5), .75, noise=(.8, (.66, .53, .38)), bump=(7, .3, .05)); wh = mat("white", (.86, .8, .7), .6, noise=(.6, (.77, .7, .59)), bump=(8, .2, .03)); dk = mat("dk", (.045, .035, .025), .5); G = gold()
    # dome
    R = 7.2; pr = [(R * 1.0, 0), (R * 1.015, .8)] + [(R * 1.02 * cos(a) ** .92, .8 + 8.6 * sin(a)) for a in [pi / 2 * k / 48 for k in range(1, 48)]] + [(.05, 9.42)]; lathe(pr, gr, (0, 0, 5), 256, rib=(48, .005)); finial(G, 0, 0, 14.3, 1.05)
    lathe([(R + .15, -3), (R + .15, .1), (R + .3, .25), (R + .3, 4.2), (R + .55, 4.4), (R + .55, 4.75), (R + .2, 4.95), (R + .1, 5.05)], gr, (0, 0, 0), 128, False)
    for i in range(24):
        a = 2 * pi * (i + .5) / 24; o = arcade(dk, .01, .01, 1, .01, (0, 0, -50)); w, h = .46, 2.3; pts = [(-w, 0), (w, 0)] + [(w * cos(t), h + 1.1 * w * sin(t)) for t in [pi * k / 14 for k in range(1, 14)]] + [(-w, h)]
        for m_, sc, dp in ((wh, 1.35, .10), (dk, 1, .16)):
            cu = bpy.data.curves.new("w", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = dp; spline(cu, [(x * sc, (y - 1.2) * (1.12 if sc > 1 else 1) + 1.2) for x, y in pts]); cu.materials.append(m_); q = bpy.data.objects.new("w", cu); col.objects.link(q); rr = R + .3; q.location = (rr * sin(a), -rr * cos(a), .95); q.rotation_euler = (pi / 2, 0, a)
    # minaret
    mx, my = 11.2, 5
    def balcony(z, r, k=1.0):
        for j in range(5): lathe([(r + .22 * j * k, 0), (r + .22 * (j + 1) * k, .28), (r + .22 * (j + 1) * k, .36)], wh, (mx, my, z + j * .34), 32 if j % 2 else 16, False)
        rr = r + 1.12 * k; lathe([(0, 0), (rr + .12, 0), (rr + .12, .22), (rr, .22), (rr, 1.05), (rr + .1, 1.05), (rr + .1, 1.2), (rr - .15, 1.2), (rr - .15, .2), (0, .2)], wh, (mx, my, z + 1.7), 16, False); return z + 1.9
    def slots(z, r, h, n=8, w=.3):
        for i in range(n):
            a = 2 * pi * (i + .5) / n; pts = [(-w, 0), (w, 0)] + [(w * cos(t), h + 1.3 * w * sin(t)) for t in [pi * k / 12 for k in range(1, 12)]] + [(-w, h)]
            for m_, sc, dp in ((wh, 1.45, .07), (dk, 1, .12)):
                cu = bpy.data.curves.new("w", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = dp; spline(cu, [(x * sc, y * (1.1 if sc > 1 else 1) - (.12 if sc > 1 else 0)) for x, y in pts]); cu.materials.append(m_); q = bpy.data.objects.new("w", cu); col.objects.link(q); q.location = (mx + r * sin(a), my - r * cos(a), z); q.rotation_euler = (pi / 2, 0, a)
    ap = lambda r: r * cos(pi / 8)
    o8 = lambda r, z0, z1, m=st: lathe([(r, z0), (r, z1)], m, (mx, my, 0), 8, False)
    box(mx - 2.1, mx + 2.1, my - 2.1, my + 2.1, -10, 3.4, st, .05); z = balcony(3.0, 2.2); o8(1.95, z, z + 5.2); slots(z + 1.3, ap(1.95), 2.4); 
    for q in (z + .9, z + 4.7): lathe([(2.0, 0), (2.08, .1), (2.08, .28), (2.0, .38)], wh, (mx, my, q), 8, False)
    z = balcony(z + 5.0, 1.75, .85); lathe([(1.4, 0), (1.4, 4.2)], st, (mx, my, z), 48); slots(z + 1, 1.4, 1.9, 6, .26); z = balcony(z + 4.0, 1.2, .62)
    for i in range(8): a = 2 * pi * i / 8; lathe([(.14, 0), (.12, 2.1)], wh, (mx + .85 * cos(a), my + .85 * sin(a), z), 16)
    lathe([(.35, 0), (.35, 2.2)], dk, (mx, my, z), 16); lathe([(0, 0), (1.15, 0), (1.2, .2), (1.0, .35)], wh, (mx, my, z + 2.05), 32); lathe([(1.0, 0), (1.1, .5), (1.02, 1.1), (.72, 1.8), (.34, 2.5), (.1, 3.0)], wh, (mx, my, z + 2.35), 48); finial(G, mx, my, z + 5.2, .5)
    # roof parapet and facade below
    box(-60, 60, -9.5, 60, -14, -2.2, wh); box(-60, 60, -9.9, -9.3, -2.2, -1.7, wh, .08); arcade(wh, 3.2, 7.5, 36, .8, (-57.6, -9.7, -10.2), 0, .7, .88)
    for i in range(110): x = -55 + i; box(x - .3, x + .3, -9.75, -9.45, -1.75, -.95, wh, .12)
    light("SUN", (-40, -46, 26), (0, 0, 0), 4.2, (1, .6, .3), .8); cam((-3, -66, 6), (4.0, 0, 8.6), 57)

def moskva():
    sky([(0, (1.0, .30, .16)), (.07, (.85, .26, .28)), (.2, (.32, .16, .42)), (.42, (.07, .09, .34)), (1, (.015, .03, .16))], .55, ((-.3, 1, .02), (1, .4, .15), 10, .8))
    def glass(tint, lit, sx=2.2, sz=3.6, warm=(1, .66, .32)):
        m = mat("g", tint, .09, .85); n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["UV"], sp.inputs[0])
        def M(op, a, b_=None):
            q = n.new("ShaderNodeMath"); q.operation = op
            for i, k in enumerate((a, b_)):
                if k is None: continue
                if isinstance(k, (int, float)): q.inputs[i].default_value = k
                else: l.new(k, q.inputs[i])
            return q.outputs[0]
        u, v = M("DIVIDE", sp.outputs[0], sx), M("DIVIDE", sp.outputs[1], sz); cb = n.new("ShaderNodeCombineXYZ"); l.new(M("FLOOR", u), cb.inputs[0]); l.new(M("FLOOR", v), cb.inputs[1]); wn = n.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "2D"; l.new(cb.outputs[0], wn.inputs["Vector"])
        win = M("MULTIPLY", M("GREATER_THAN", M("FRACT", u), .1), M("GREATER_THAN", M("FRACT", v), .24)); on = M("MULTIPLY", win, M("GREATER_THAN", wn.outputs[0], 1 - lit)); b.inputs["Emission Color"].default_value = (*warm, 1); l.new(M("MULTIPLY", on, M("MULTIPLY", wn.outputs[0], 1.5)), b.inputs["Emission Strength"]); r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = .4; r.inputs["To Max"].default_value = .07; l.new(win, r.inputs[0]); l.new(r.outputs[0], b.inputs["Roughness"]); return m
    def tower(fn, h, m, x, y, n=None, rows=80, cap=True):
        v, f, uv = [], [], []; base = fn(0); n = len(base); per = [0]
        for i in range(n): a, b = base[i], base[(i + 1) % n]; per.append(per[-1] + math.dist(a, b))
        for j in range(rows + 1):
            p = fn(j / rows); hh = [h * j / rows * (q[2] if len(q) > 2 else 1) for q in p]; v += [(q[0], q[1], k) for q, k in zip(p, hh)]
        for j in range(rows):
            for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); uv += [(per[i], v[j * n + i][2]), (per[i + 1], v[j * n + (i + 1) % n][2]), (per[i + 1], v[(j + 1) * n + (i + 1) % n][2]), (per[i], v[(j + 1) * n + i][2])]
        k = len(f); f.append(tuple(rows * n + i for i in range(n))); o = mesh(v, f, m, False, (x, y, 0)); L = o.data.uv_layers.new()
        for i, q in enumerate(uv): L.data[i].uv = q
    def tri(w, rot, slope=0):  # curved triangle, Federation-like
        def fn(t):
            k = 1 - .22 * t ** 2; P = []
            for s in range(3):
                a0 = rot + s * 2 * pi / 3
                for q in range(12): a = a0 + (q / 12) * 2 * pi / 3; r = w * k * (.80 + .2 * abs(cos(1.5 * (a - rot))) ** 3); P.append((r * cos(a), r * sin(a), 1 + slope * cos(a)))
            return P
        return fn
    def rect(w, d, rot=0, twist=0, taper=0, step=None):
        def fn(t):
            k = 1 - taper * t
            if step: k *= 1 - .14 * sum(t > q for q in step)
            a = rot + twist * t; return [(x * k * cos(a) - y * k * sin(a), x * k * sin(a) + y * k * cos(a)) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
        return fn
    blue, cop, ice, wht = glass((.10, .22, .42), .11), glass((.85, .36, .10), .08), glass((.35, .6, .8), .09), glass((.55, .6, .68), .12)
    tower(tri(35, rad(-90), .03), 374, blue, 18, 40); tower(tri(29, rad(90), .05), 243, blue, -38, 62); tower(rect(46, 42, rad(24), 0, .12, (.62, .78, .9)), 339, cop, -66, 10); tower(rect(38, 38, rad(10), rad(140), .12), 255, ice, 84, -10); tower(rect(44, 34, rad(-22), 0, .06, (.85,)), 354, wht, 72, 80); tower(rect(40, 32, rad(-12)), 245, ice, -112, 60); tower(rect(38, 30, rad(18)), 268, wht, 126, 70)
    tower(rect(300, 40), 26, wht, 0, -30, rows=8); steel = mat("s", (.6, .6, .65), .3, 1); lathe([(1.6, 0), (.4, 46)], steel, (18, 40, 370), 12)
    for i in range(46): x = -640 + i * 28; tower(rect(24, 24, random.uniform(-.3, .3)), random.uniform(28, 95), random.choice([wht, blue, ice]), x, random.uniform(170, 420), rows=6)
    wa = mat("water", (.012, .02, .045), .05, bump=(.06, .35, 2.2)); wa.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .9; mesh([(-4000, -3000, 0), (4000, -3000, 0), (4000, -70, 0), (-4000, -70, 0)], [(0, 1, 2, 3)], wa); emb = mat("emb", (.2, .18, .17), .8); box(-3000, 3000, -72, -62, -2, 7, emb); mesh([(-9000, -62, 5), (9000, -62, 5), (9000, 9000, 5), (-9000, 9000, 5)], [(0, 1, 2, 3)], emb)
    lm = mat("lamp", (1, .6, .25), .5, emis=((1, .55, .2), 30))
    for i in range(70): bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=1.1, location=(-420 + i * 12, -66, 12)); bpy.context.object.data.materials.append(lm)
    light("SUN", (-500, -260, 90), (0, 0, 100), 1.6, (1, .42, .25), 2); cam((-20, -760, 22), (6, 0, 158), 52)

globals()[name]()
try: S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("view:", e)
S.view_settings.exposure = float(os.environ.get("EXP", 0)); bpy.ops.render.render(write_still=True); print("done", name, S.view_settings.view_transform)
