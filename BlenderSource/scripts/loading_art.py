"""Ilustrasi layar muat: fasad warung geprek saat senja (3D), 1672 x 941.

Keluaran: renders/loading_geprek.png. Bagian atas dibiarkan lapang untuk logo, bagian bawah
gelap/lapang untuk tips dan bilah progres.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common
from common import *
import rooms as R
from menu_art import pmat, blob

W, H = 1672, 941
rnd = random.Random(31)


def place(objs, x, y, z=0.0, scale=1.0, rot=0.0):
    e = bpy.data.objects.new("grp", None)
    e.location = (x, y, z)
    e.scale = (scale,) * 3
    e.rotation_euler[2] = math.radians(rot)
    bpy.context.scene.collection.objects.link(e)
    for o in objs:
        o.parent = e
    return e


def emissive(name, col, strength):
    return pmat(name, col, 0.4, emit=col, es=strength)


def build():
    # ---------- langit senja (bidang gradasi vertikal, bercahaya sendiri)
    sky = bpy.data.materials.new("sky")
    sky.use_nodes = True
    nt = sky.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    em.inputs["Strength"].default_value = 1.0
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.95, 0.50, 0.18, 1)
    e1 = cr.elements.new(0.35)
    e1.color = (0.80, 0.30, 0.25, 1)
    cr.elements[2].position = 1.0
    cr.elements[2].color = (0.12, 0.10, 0.28, 1)
    R.quad("sky", [(-60, 40, -2), (60, 40, -2), (60, 40, 40), (-60, 40, 40)], sky, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # ---------- jalan & trotoar
    R.ground("road", -40, 40, -30, 2.6, pmat("road", (0.09, 0.08, 0.09), 0.9, bump=0.3, noise_scale=30, ramp=((0.06, 0.055, 0.06), (0.14, 0.12, 0.12))), 3)
    R.ground("walk", -40, 40, 0.0, 2.6, pmat("walk", (0.5, 0.45, 0.4), 0.85, bump=0.4, noise_scale=12, ramp=((0.30, 0.26, 0.22), (0.50, 0.44, 0.36))), 3, z=0.12)
    for i in range(-14, 15):
        box("kerb", (i * 1.0, 0.0, 0.07), (0.02, 0.02, 0.2), pmat("kb", (0.15, 0.12, 0.1), 0.9), 0)
    # ---------- bangunan
    plaster = pmat("plaster", (0.80, 0.62, 0.42), 0.9, bump=0.25, noise_scale=8, ramp=((0.62, 0.45, 0.30), (0.88, 0.70, 0.48)))
    box("bld", (0, 3.4, 1.9), (8.4, 1.6, 3.8), plaster, 0.01)
    box("base", (0, 2.58, 0.55), (8.4, 0.06, 1.0), pmat("bs", (0.20, 0.40, 0.32), 0.7), 0.01)
    box("roof", (0, 3.0, 3.85), (8.9, 2.4, 0.18), pmat("roof", (0.30, 0.17, 0.10), 0.8), 0.01)
    # bukaan jendela saji besar dengan interior hangat
    box("hole", (0.0, 2.62, 1.55), (4.0, 0.2, 1.6), pmat("in", (0.10, 0.05, 0.03), 0.9), 0.0)
    box("glow", (0.0, 2.70, 1.5), (3.8, 0.02, 1.4), emissive("glow", (1.0, 0.62, 0.25), 3.2), 0.0)
    for x in (-1.6, 0.0, 1.6):
        box("shelf", (x, 2.60, 2.0), (1.1, 0.12, 0.05), pmat("sh", (0.35, 0.2, 0.1), 0.6), 0.0)
    box("counter", (0.0, 2.35, 0.98), (4.4, 0.7, 0.14), pmat("ctr", (0.42, 0.25, 0.12), 0.55, bump=0.3, noise_scale=20), 0.01)
    box("counterf", (0.0, 2.02, 0.5), (4.4, 0.06, 0.95), pmat("ctf", (0.28, 0.16, 0.08), 0.7), 0.01)
    # kanopi belang merah-krem
    for i in range(10):
        c = (0.74, 0.10, 0.10) if i % 2 == 0 else (0.96, 0.90, 0.78)
        box("aw", (-2.25 + i * 0.5 + 0.25 - 0.0, 1.95, 2.55), (0.5, 0.9, 0.03), pmat("awc", c, 0.8), 0.0, rot=(math.radians(-24), 0, 0))
    box("awf", (0, 1.50, 2.22), (5.0, 0.03, 0.18), pmat("awf", (0.74, 0.10, 0.10), 0.8), 0.0)
    # papan nama kayu bercahaya hangat
    box("sign", (0, 2.5, 3.28), (4.6, 0.12, 0.7), pmat("sg", (0.36, 0.20, 0.09), 0.5, bump=0.4, noise_scale=18), 0.02)
    t = R.text("WARUNG GEPREK", (0, 2.4, 3.30), 0.40, (1.0, 0.82, 0.38), emit=2.2)
    t.data.offset = 0.012
    R.text("Ibu", (1.7, 2.4, 3.05), 0.22, (1.0, 0.82, 0.38), emit=1.8)
    # pintu & papan menu
    box("door", (-3.3, 2.58, 1.1), (1.1, 0.1, 2.2), pmat("dr", (0.12, 0.42, 0.40), 0.5), 0.02)
    box("dw", (-3.3, 2.51, 1.5), (0.7, 0.02, 0.7), emissive("dwi", (1.0, 0.65, 0.3), 1.5), 0.0)
    box("menu", (3.25, 2.5, 1.5), (1.0, 0.08, 1.3), pmat("mn", (0.06, 0.10, 0.09), 0.9), 0.02)
    R.text("MENU", (3.25, 2.44, 1.95), 0.17, (0.95, 0.92, 0.85), emit=1.2)
    for i, ln in enumerate(("Geprek Original", "Geprek Keju", "Es Teh Manis")):
        R.text(ln, (3.25, 2.44, 1.62 - i * 0.2), 0.11, (0.95, 0.90, 0.80), emit=1.0)
    # lampu untai bohlam
    for i in range(14):
        x = -4.0 + i * 0.62
        z = 3.5 - 0.1 * math.sin(i * 0.6) - 0.35
        sphere("bulb", (x, 1.9, z), 0.07, pmat("bl", (1, 0.8, 0.4), 0.2, emit=(1, 0.8, 0.4), es=9.0))
    # meja & bangku di trotoar
    for k, (x, rot) in enumerate(((-1.8, 0), (1.8, 0))):
        place(R.table_warung(k == 1), x, 0.9, 0.12, 1.15, rot)
        place(R.stool_red(), x - 0.75, 0.75, 0.12, 1.0)
        place(R.stool_red(), x + 0.75, 0.75, 0.12, 1.0)
    # tanaman
    for (x, y, s) in ((-4.4, 1.2, 1.3), (4.4, 1.3, 1.4), (-3.3, 1.7, 0.9)):
        g = R.Grp.__new__(R.Grp)
        g.e = bpy.data.objects.new("grp", None)
        g.e.location = (x, y, 0.12)
        g.e.scale = (s, s, s)
        bpy.context.scene.collection.objects.link(g.e)
        R.plant(g)
    # gerobak/spanduk kecil: dispenser gas hijau & drum biru di samping (detail)
    place([cyl("tank", (0, 0, 0.3), 0.18, 0.6, pmat("tk", (0.08, 0.5, 0.3), 0.4), 0.02)], -4.0, 2.2, 0.12)


def lights():
    # matahari rendah dari kiri-belakang kamera (jam emas)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(72), 0, math.radians(-50)))
    s = bpy.context.active_object
    s.data.energy = 2.2
    s.data.color = (1.0, 0.62, 0.32)
    s.data.angle = math.radians(4)
    bpy.ops.object.light_add(type="POINT", location=(0, 1.8, 1.6))
    p = bpy.context.active_object
    p.data.energy = 600
    p.data.color = (1.0, 0.66, 0.32)
    p.data.shadow_soft_size = 0.8
    bpy.ops.object.light_add(type="POINT", location=(0, 1.8, 3.3))
    q = bpy.context.active_object
    q.data.energy = 300
    q.data.color = (1.0, 0.75, 0.40)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.35, 0.20, 0.25, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35


if __name__ == "__main__":
    sc = reset()
    common.SMOOTH = True
    build()
    lights()
    bpy.ops.object.camera_add(location=(0.0, -7.8, 1.5))
    c = bpy.context.active_object
    menu = "menu" in args()
    c.data.lens = 30
    if menu:   # bangunan bergeser ke kanan: kartu menu menutupi sepertiga kiri layar
        c.data.shift_x = -0.20
        c.data.lens = 34
    tgt = Vector((0.0, 2.5, 1.9))
    c.rotation_euler = (tgt - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = -0.2
    try:
        sc.eevee.use_raytracing = True
        sc.eevee.taa_render_samples = 64
    except Exception as e:
        print("RT", e)
    tmp = os.path.join(OUT, "_loading_raw.png")
    render(tmp, W, H)
    a = load_rgba(tmp)
    a[..., 3] = 1.0
    a = grade(a, 1.15, 1.08)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.30 * (((xx - W * 0.5) / (W * 0.7)) ** 2 + ((yy - H * 0.5) / (H * 0.75)) ** 2)
    a[..., :3] *= np.clip(v, 0.5, 1)[..., None]
    save_rgba(a, os.path.join(OUT, "menu_facade.png" if menu else "loading_geprek.png"))
    os.remove(tmp)
    print("LOADING", a.shape)
