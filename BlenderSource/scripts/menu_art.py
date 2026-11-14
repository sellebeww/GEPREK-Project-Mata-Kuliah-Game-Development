"""Seni layar utama: ayam geprek di tampah anyaman, dirender 3D (menggantikan lukisan AI).

Keluaran: renders/menu_geprek.png (1672 x 941, sama dengan geprek_menu_warung.png).
Subjek diletakkan di kanan-bawah karena panel menu menutup sepertiga kiri layar.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common
from common import *
import rooms as R

W, H = 1672, 941
rnd = random.Random(12)


def pmat(name, base, rough=0.5, bump=0.0, noise_scale=40, ramp=None, sss=0.0, emit=None, es=0.0):
    """Material prosedural: warna dasar atau ramp berbasis noise, plus bump halus."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Subsurface Weight"].default_value = sss
    except Exception:
        pass
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = es
    if ramp:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise_scale
        n.inputs["Detail"].default_value = 6
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (*ramp[0], 1)
        cr.color_ramp.elements[1].color = (*ramp[1], 1)
        nt.links.new(n.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*base, 1)
    if bump:
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = noise_scale * 1.6
        n2.inputs["Detail"].default_value = 8
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(n2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def smooth(o):
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))


def blob(name, loc, size, m, subdiv=3, noise=0.0, rot=(0, 0, 0)):
    """Ico-sphere diskalakan + displace noise: dasar bentuk organik (ayam, nasi, sambal)."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.scale = size
    o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    smooth(o)
    if noise:
        t = bpy.data.textures.new(name + "t", "CLOUDS")
        t.noise_scale = 0.35
        t.noise_depth = 3
        d = o.modifiers.new("d", "DISPLACE")
        d.texture = t
        d.strength = noise
        d.mid_level = 0.5
    return o


def build():
    sc = bpy.context.scene
    # ---------- meja kayu
    R.ground("table", -4, 4, -3, 3, pmat("tb", (0, 0, 0), 0.5, bump=0.4, noise_scale=7, ramp=((0.10, 0.05, 0.025), (0.26, 0.13, 0.06))), 1.1)
    for i in range(-6, 7):
        box("plank", (i * 0.34, 0, 0.001), (0.006, 6, 0.004), pmat("pg", (0.03, 0.015, 0.008), 0.9), 0)
    # ---------- tampah anyaman
    weave = bpy.data.materials.new("weave")
    weave.use_nodes = True
    nt = weave.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.65
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 26
    br.inputs["Color1"].default_value = (0.80, 0.58, 0.28, 1)
    br.inputs["Color2"].default_value = (0.62, 0.42, 0.18, 1)
    br.inputs["Mortar"].default_value = (0.28, 0.17, 0.07, 1)
    br.inputs["Mortar Size"].default_value = 0.03
    br.offset = 0.5
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    cyl("tray", (0, 0, 0.018), 0.36, 0.036, weave, 0.01, verts=64)
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 0.04), major_radius=0.355, minor_radius=0.016, major_segments=64, minor_segments=10)
    rim = bpy.context.active_object
    rim.data.materials.append(pmat("rim", (0.55, 0.36, 0.14), 0.6))
    # ---------- daun pisang
    leaf = cyl("leaf", (0, 0, 0.040), 0.32, 0.008, pmat("leaf", (0.07, 0.34, 0.10), 0.35, ramp=((0.04, 0.22, 0.06), (0.14, 0.46, 0.14)), noise_scale=6, bump=0.15), 0.004, verts=64)
    leaf.scale = (1.0, 0.92, 1.0)
    # ---------- nasi
    rice = blob("rice", (0.10, 0.10, 0.075), (0.115, 0.105, 0.085), pmat("rice", (0.95, 0.94, 0.88), 0.55, bump=0.5, noise_scale=90, sss=0.4), 4, 0.004)
    # ---------- ayam krispi (geprek = digeprek pipih, kulit renyah bergerigi)
    crisp = pmat("crisp", (0, 0, 0), 0.38, bump=1.6, noise_scale=70, ramp=((0.28, 0.10, 0.02), (0.80, 0.46, 0.12)))
    crumb = pmat("crumb", (0, 0, 0), 0.45, bump=1.2, noise_scale=90, ramp=((0.45, 0.20, 0.05), (0.90, 0.60, 0.20)))
    def piece(cx, cy, sx, sy, rot, n):
        blob("pbase", (cx, cy, 0.062), (sx, sy, 0.032), crisp, 4, 0.016, (0, 0, rot))
        for i in range(n):
            a = rnd.uniform(0, 6.283); r = math.sqrt(rnd.random()) * 0.72
            x, y = cx + r * sx * math.cos(a + rot), cy + r * sy * math.sin(a + rot)
            k = rnd.uniform(0.18, 0.40)
            blob("pc", (x, y, 0.082 + rnd.uniform(0, 0.012)), (sx * k * 0.34, sy * k * 0.34, 0.011), crumb if rnd.random() < 0.6 else crisp, 3, 0.012, (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 6.28)))
    piece(-0.075, -0.015, 0.20, 0.135, math.radians(-14), 16)
    piece(-0.01, -0.125, 0.15, 0.10, math.radians(18), 11)
    # ---------- sambal: lapisan minyak merah tua + biji/serpihan kecil
    base = pmat("sbase", (0.55, 0.04, 0.02), 0.22, bump=0.5, noise_scale=70)
    blob("sbase", (-0.05, -0.04, 0.105), (0.16, 0.095, 0.026), base, 5, 0.01, (0, 0, math.radians(-10)))
    blob("sbase2", (-0.10, -0.02, 0.118), (0.09, 0.06, 0.02), base, 5, 0.01, (0, 0, math.radians(20)))
    red = pmat("sambal", (0.72, 0.06, 0.03), 0.5, bump=0.6, noise_scale=160)
    dred = pmat("sambal2", (0.40, 0.03, 0.015), 0.2)
    seed = pmat("seed", (0.95, 0.80, 0.35), 0.4)
    for i in range(150):
        a = rnd.uniform(0, 6.283)
        r = math.sqrt(rnd.random()) * 0.17
        x, y = -0.05 + r * math.cos(a), -0.05 + r * math.sin(a) * 0.62
        zc = 0.122 + 0.016 * max(0, 1 - (r / 0.17) ** 2)
        s_ = rnd.uniform(0.004, 0.008)
        pick = rnd.random()
        m = red if pick < 0.55 else (dred if pick < 0.9 else seed)
        blob("s", (x, y, zc), (s_ * rnd.uniform(1.0, 2.2), s_ * rnd.uniform(0.7, 1.3), s_ * 0.6), m, 1, 0.0, (rnd.random(), rnd.random(), rnd.random()))
    for i in range(6):  # irisan cabai
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0.03, 0.15)
        x, y = -0.05 + r * math.cos(a), -0.05 + r * math.sin(a) * 0.62
        col = (0.80, 0.07, 0.04) if i % 3 else (0.30, 0.60, 0.10)
        cyl("ch", (x, y, 0.128), 0.014, 0.008, pmat("chl", col, 0.25), 0.002, rot=(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0), verts=14)
    # ---------- timun & kemangi
    for i, (x, y, tilt) in enumerate(((0.19, -0.02, 0.5), (0.24, 0.07, 0.35), (0.21, 0.17, 0.6))):
        cyl("cu", (x, y, 0.07), 0.052, 0.008, pmat("cu1", (0.10, 0.36, 0.12), 0.35), 0.003, rot=(0.0, tilt, rnd.uniform(0, 3)), verts=32)
        cyl("cu2", (x, y, 0.075), 0.040, 0.008, pmat("cu2", (0.78, 0.90, 0.58), 0.3, sss=0.3), 0.002, rot=(0.0, tilt, 0), verts=32)
    for (x, y, a) in ((0.05, 0.26, 20), (0.12, 0.28, -30), (0.0, 0.25, 60)):
        lf = blob("bs", (x, y, 0.058), (0.05, 0.026, 0.004), pmat("basil", (0.10, 0.45, 0.12), 0.4, ramp=((0.06, 0.30, 0.07), (0.20, 0.55, 0.16)), noise_scale=14), 2, 0.0, (0.15, 0.1, math.radians(a)))
    # ---------- cobek batu + ulekan (belakang kanan)
    stone = pmat("stone", (0.17, 0.17, 0.18), 0.75, bump=0.7, noise_scale=30, ramp=((0.10, 0.10, 0.11), (0.28, 0.27, 0.27)))
    blob("cobek", (0.62, 0.50, 0.115), (0.26, 0.24, 0.12), stone, 4, 0.01)
    blob("cobek_in", (0.62, 0.50, 0.165), (0.205, 0.19, 0.04), pmat("cin", (0.55, 0.05, 0.03), 0.3, bump=0.5, noise_scale=120), 4, 0.006)
    bpy.ops.mesh.primitive_torus_add(location=(0.62, 0.50, 0.19), major_radius=0.215, minor_radius=0.03, major_segments=48, minor_segments=12)
    bpy.context.active_object.data.materials.append(stone)
    bpy.context.active_object.scale = (1.0, 0.93, 1.0)
    peste = cyl("pestle", (0.74, 0.42, 0.25), 0.045, 0.40, stone, 0.01, rot=(math.radians(-24), math.radians(32), 0), verts=24)
    # ---------- keranjang cabai/bawang (kanan)
    cyl("bk", (0.98, 0.05, 0.07), 0.20, 0.14, weave, 0.01, verts=32)
    for i in range(22):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(0, 0.15)
        x, y = 0.98 + r * math.cos(a), 0.05 + r * math.sin(a)
        c = blob("chili", (x, y, 0.16 + rnd.uniform(0, 0.05)), (0.085, 0.014, 0.014), pmat("chi", (0.75, 0.05, 0.03), 0.25), 2, 0.0, (rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, 6.28)))
    for (x, y) in ((0.92, 0.12), (1.05, 0.0), (0.90, -0.04)):
        blob("garlic", (x, y, 0.17), (0.04, 0.04, 0.045), pmat("g", (0.95, 0.92, 0.82), 0.5), 2)
    for (x, y) in ((1.04, 0.11), (0.97, -0.08)):
        blob("shallot", (x, y, 0.18), (0.035, 0.035, 0.05), pmat("sh", (0.60, 0.25, 0.45), 0.45), 2)
    # ---------- kain kotak merah (kanan-bawah)
    cloth = bpy.data.materials.new("cloth")
    cloth.use_nodes = True
    ct = cloth.node_tree
    ck = ct.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 36
    ck.inputs["Color1"].default_value = (0.78, 0.07, 0.10, 1)
    ck.inputs["Color2"].default_value = (0.95, 0.90, 0.82, 1)
    ct.links.new(ck.outputs["Color"], ct.nodes["Principled BSDF"].inputs["Base Color"])
    ct.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    cl = R.quad("cloth", [(0.55, -0.9, 0.012), (1.6, -0.55, 0.012), (1.6, -1.8, 0.012), (0.35, -1.8, 0.012)], cloth, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # ---------- latar: dinding gelap + rak + penanak nasi + lampu bokeh
    R.wall("wall", -5, 5, 1.55, -0.2, 3.0, pmat("wallm", (0.30, 0.15, 0.09), 0.9, ramp=((0.20, 0.09, 0.05), (0.38, 0.20, 0.12)), noise_scale=3), 2)
    box("shelf", (-0.1, 1.38, 0.62), (2.4, 0.34, 0.04), pmat("shl", (0.42, 0.24, 0.11), 0.6, bump=0.3, noise_scale=20), 0.01)
    g = R.Grp.__new__(R.Grp)
    g.e = bpy.data.objects.new("grp", None)
    g.e.location = (-0.45, 1.34, 0.64)
    g.e.scale = (0.40, 0.40, 0.40)
    bpy.context.scene.collection.objects.link(g.e)
    R.rice_cooker(g, 1)
    for i in range(5):
        c = rnd.choice(((0.75, 0.25, 0.15), (0.35, 0.55, 0.25), (0.9, 0.8, 0.5), (0.85, 0.85, 0.8)))
        cyl("jar", (0.35 + i * 0.13, 1.38, 0.74), 0.045, 0.20, pmat("j", c, 0.3), 0.004, verts=14)
    for (x, z, s, c) in ((-1.2, 1.5, 0.05, (1.0, 0.7, 0.3)), (-0.5, 1.7, 0.035, (1.0, 0.75, 0.35)), (0.4, 1.4, 0.06, (1.0, 0.65, 0.25)), (1.1, 1.6, 0.04, (1.0, 0.8, 0.4)), (1.7, 1.3, 0.05, (1.0, 0.7, 0.3))):
        blob("bokeh", (x, 1.45, z), (s, s, s), pmat("bk", c, 0.2, emit=c, es=18.0), 2)


def lights():
    bpy.ops.object.light_add(type="AREA", location=(-0.9, -0.7, 1.15))
    k = bpy.context.active_object
    k.data.energy = 95
    k.data.size = 1.0
    k.data.color = (1.0, 0.80, 0.55)
    k.rotation_euler = (math.radians(58), 0, math.radians(-38))
    bpy.ops.object.light_add(type="POINT", location=(1.0, 1.0, 0.7))
    r = bpy.context.active_object
    r.data.energy = 45
    r.data.color = (1.0, 0.55, 0.25)
    r.data.shadow_soft_size = 0.4
    bpy.ops.object.light_add(type="AREA", location=(0.5, -1.2, 0.5))
    f = bpy.context.active_object
    f.data.energy = 10
    f.data.size = 1.2
    f.data.color = (1.0, 0.9, 0.75)
    f.rotation_euler = (math.radians(80), 0, math.radians(15))
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.20, 0.10, 0.06, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.22


def camera_dof():
    bpy.ops.object.camera_add(location=(0.62, -0.92, 0.60))
    c = bpy.context.active_object
    c.data.lens = 40
    c.data.sensor_width = 36
    c.data.shift_x = -0.17
    c.data.shift_y = -0.02
    tgt = Vector((0.16, 0.05, 0.06))
    c.rotation_euler = (tgt - c.location).to_track_quat("-Z", "Y").to_euler()
    c.data.dof.use_dof = True
    c.data.dof.focus_distance = (tgt - c.location).length
    c.data.dof.aperture_fstop = 2.4
    bpy.context.scene.camera = c


if __name__ == "__main__":
    sc = reset()
    common.SMOOTH = True
    build()
    lights()
    camera_dof()
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = -0.4
    try:
        sc.eevee.use_raytracing = True
        sc.eevee.taa_render_samples = 64
    except Exception as e:
        print("RT", e)
    tmp = os.path.join(OUT, "_menu_raw.png")
    render(tmp, W, H)
    a = load_rgba(tmp)
    a[..., 3] = 1.0
    a = grade(a, 1.18, 1.10)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.32 * (((xx - W * 0.62) / (W * 0.75)) ** 2 + ((yy - H * 0.5) / (H * 0.8)) ** 2)
    a[..., :3] *= np.clip(v, 0.55, 1)[..., None]
    save_rgba(a, os.path.join(OUT, "menu_geprek.png"))
    os.remove(tmp)
    print("MENU", a.shape)
