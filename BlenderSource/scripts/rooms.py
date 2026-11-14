"""Latar ruangan penuh (1673 x 940 px) untuk tiga tahap usaha, dirender dari model 3D.

Menggantikan lukisan referensi. Koordinat gameplay di GeprekReferenceDesigns.cs memakai
piksel lukisan lama (Pixel(x, y) = ((x-836.5)/100, (470-y)/100)), jadi semua objek
penting ditaruh di piksel yang sama -> titik interaksi, kursi, dan oklusi tetap cocok.

Pemetaan: 1 unit Blender = 100 px. Kamera ortografik miring EL derajat; titik lantai
di piksel (px,py) -> Blender (x, y_img/sin(EL), 0), tinggi z bergeser ke atas z*cos(EL).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common
from common import *

EL = 52.0
S, C = math.sin(math.radians(EL)), math.cos(math.radians(EL))
W_PX, H_PX = 1673, 940
TEX = os.path.join(OUT)


def P(px, py, z=0.0):
    return ((px - 836.5) / 100.0, ((470.0 - py) / 100.0) / S, z)


# ------------------------------------------------------------------ bahan & dasar
_img_cache = {}


def tex_mat(name, tex, tile=2.0, rough=0.7):
    """Material bertekstur (Closest) dengan UV dari koordinat objek: 1 tile = `tile` unit."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    if tex not in _img_cache:
        _img_cache[tex] = bpy.data.images.load(os.path.join(TEX, tex + ".png"))
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img_cache[tex]
    t.interpolation = "Closest"
    t.extension = "REPEAT"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


def quad(name, corners, m, uvs):
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in corners]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new("UV")
    for lp, (u, v) in zip(f.loops, uvs):
        lp[uv].uv = (u, v)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def ground(name, x0, x1, y0, y1, m, tile=2.0, z=0.0):
    return quad(name, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m,
                [(x0 / tile, y0 / tile), (x1 / tile, y0 / tile), (x1 / tile, y1 / tile), (x0 / tile, y1 / tile)])


def wall(name, x0, x1, y, z0, z1, m, tile=2.0):
    return quad(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m,
                [(x0 / tile, z0 / tile), (x1 / tile, z0 / tile), (x1 / tile, z1 / tile), (x0 / tile, z1 / tile)])


class Grp:
    """Kelompok objek: empty induk dengan posisi/skala/rotasi."""
    def __init__(self, px, py, z=0.0, scale=1.0, rot=0.0):
        self.e = bpy.data.objects.new("grp", None)
        self.e.location = P(px, py, z)
        self.e.scale = (scale, scale, scale)
        self.e.rotation_euler[2] = math.radians(rot)
        bpy.context.scene.collection.objects.link(self.e)

    def add(self, objs):
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
            o.parent = self.e
        return self


def M(c, r=0.6, metal=0.0):
    return mat("m", c, r, metal)


# warna dasar bersama
STEEL = (0.60, 0.62, 0.65)
DSTEEL = (0.30, 0.31, 0.34)
BLACK = (0.05, 0.05, 0.06)
WHITE = (0.88, 0.87, 0.82)
RED = (0.70, 0.10, 0.10)
GREEN = (0.20, 0.50, 0.18)
WOOD = (0.50, 0.30, 0.15)
DWOOD = (0.30, 0.17, 0.08)
BRASS = (0.78, 0.58, 0.20)
STONE = (0.20, 0.20, 0.22)


# ------------------------------------------------------------------ peralatan dapur
def rice_cooker(g, tier):
    body = {1: (0.72, 0.10, 0.10), 2: STEEL, 3: (0.80, 0.78, 0.70)}[tier]
    lid = {1: (0.92, 0.90, 0.84), 2: (0.80, 0.82, 0.85), 3: BRASS}[tier]
    mb, ml = M(body, 0.4, 0.2 if tier > 1 else 0), M(lid, 0.35, 0.3 if tier > 1 else 0)
    g.add([cyl("b", (0, 0, 0.27), 0.40, 0.54, mb, 0.04),
           cyl("band", (0, 0, 0.55), 0.415, 0.05, M(DSTEEL, 0.4, 0.3), 0.01),
           sphere("lid", (0, 0, 0.57), 0.40, ml, (1, 1, 0.55)),
           cyl("knob", (0, 0, 0.80), 0.06, 0.06, M(BLACK), verts=14),
           box("hl", (-0.42, 0, 0.45), (0.06, 0.22, 0.10), M(BLACK), 0.01), box("hr", (0.42, 0, 0.45), (0.06, 0.22, 0.10), M(BLACK), 0.01),
           box("sw", (0.12, -0.40, 0.22), (0.16, 0.03, 0.05), M((0.9, 0.7, 0.2), 0.4)),
           box("pn", (-0.12, -0.40, 0.22), (0.14, 0.03, 0.05), M(BLACK))])


def fryer(g, tier):
    body = M(STEEL, 0.3, 0.3)
    g.add([box("b", (0, 0, 0.30), (0.80, 0.62, 0.60), body, 0.03),
           box("oil", (0, 0.02, 0.61), (0.64, 0.46, 0.03), M((0.80, 0.55, 0.10), 0.2), 0.005),
           box("basket", (0, 0.02, 0.66), (0.60, 0.42, 0.10), M(DSTEEL, 0.4, 0.3), 0.01),
           box("hdl", (0, -0.40, 0.66), (0.10, 0.28, 0.05), M(RED if tier < 3 else BRASS)),
           box("panel", (0, -0.31, 0.38), (0.60, 0.03, 0.18), M(BLACK)),
           cyl("k1", (-0.18, -0.34, 0.38), 0.045, 0.04, M(RED), rot=(math.radians(90), 0, 0)),
           cyl("k2", (0.18, -0.34, 0.38), 0.045, 0.04, M(WHITE), rot=(math.radians(90), 0, 0))])


def cobek(g, tier, stand=False, paste=RED):
    z = 0.52 if stand else 0.0
    if stand:
        g.add([cyl("st", (0, 0, 0.26), 0.30, 0.52, M(WOOD, 0.6), 0.02), cyl("st2", (0, 0, 0.02), 0.38, 0.05, M(DWOOD))])
    g.add([sphere("bowl", (0, 0, z + 0.22), 0.46, M(STONE, 0.7), (1, 0.85, 0.5)),
           sphere("paste", (0, 0.0, z + 0.36), 0.30, M(paste, 0.35), (1, 0.85, 0.3)),
           cyl("pestle", (0.22, -0.08, z + 0.50), 0.055, 0.60, M(DWOOD, 0.5), rot=(math.radians(-25), math.radians(35), 0), verts=12),
           sphere("pe", (0.36, -0.15, z + 0.70), 0.09, M(DWOOD, 0.5))])


def sambal_station(g, tier):
    g.add([box("t", (0, 0, 0.30), (1.10, 0.55, 0.06), M(STEEL, 0.3, 0.3), 0.02),
           box("l1", (-0.50, -0.2, 0.15), (0.05, 0.05, 0.30), M(DSTEEL)), box("l2", (0.50, -0.2, 0.15), (0.05, 0.05, 0.30), M(DSTEEL)),
           box("sh", (0, 0.0, 0.12), (1.0, 0.45, 0.04), M(DSTEEL, 0.4, 0.3)),
           cyl("bw", (-0.30, 0, 0.42), 0.22, 0.14, M(STONE, 0.7)),
           sphere("sa", (-0.30, 0, 0.50), 0.17, M(RED, 0.4), (1, 1, 0.4))])
    for i, c in enumerate(((0.80, 0.15, 0.10), (0.25, 0.55, 0.20), (0.90, 0.75, 0.15), (0.80, 0.20, 0.12))):
        g.add(cyl("jar", (0.05 + i * 0.15, 0.0, 0.43), 0.06, 0.16, M(c, 0.3), verts=14))
        g.add(cyl("jl", (0.05 + i * 0.15, 0.0, 0.52), 0.065, 0.025, M(BLACK), verts=14))


def egg_table(g, tier):
    g.add([box("t", (0, 0, 0.30), (1.0, 0.6, 0.06), M(STEEL, 0.3, 0.3), 0.02)])
    for x in (-0.46, 0.46):
        for y in (-0.24, 0.24):
            g.add(cyl("l", (x, y, 0.15), 0.025, 0.30, M(DSTEEL)))
    g.add([cyl("pl", (0, 0, 0.35), 0.28, 0.03, M(WHITE, 0.3)), sphere("y", (0, 0, 0.40), 0.10, M((0.95, 0.75, 0.10), 0.2), (1, 1, 0.6)),
           box("cl", (0.32, -0.15, 0.40), (0.26, 0.04, 0.50), M((0.15, 0.45, 0.65), 0.9), 0.01)])


def tahu_cabinet(g, tier):
    wd = {1: WOOD, 2: (0.55, 0.40, 0.25), 3: DWOOD}[tier]
    g.add([box("c", (0, 0, 0.45), (0.85, 0.55, 0.90), M(wd, 0.55), 0.03),
           box("d1", (-0.2, -0.28, 0.40), (0.38, 0.02, 0.62), M(tuple(v * 0.8 for v in wd), 0.6), 0.005),
           box("d2", (0.2, -0.28, 0.40), (0.38, 0.02, 0.62), M(tuple(v * 0.8 for v in wd), 0.6), 0.005),
           box("bd", (0, -0.05, 0.92), (0.46, 0.30, 0.04), M(WOOD, 0.5)),
           box("tf", (-0.18, -0.02, 0.97), (0.24, 0.20, 0.07), M((0.88, 0.62, 0.18), 0.6), 0.02),
           box("tp", (0.2, -0.02, 0.97), (0.22, 0.18, 0.06), M((0.65, 0.42, 0.18), 0.6), 0.02)])


def lalapan_basket(g, tier):
    g.add([cyl("bk", (0, 0, 0.26), 0.42, 0.50, M((0.62, 0.42, 0.20), 0.9), 0.02, verts=24)])
    import random
    rnd = random.Random(5)
    for i in range(14):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.30)
        c = rnd.choice(((0.20, 0.55, 0.18), (0.30, 0.65, 0.22), (0.15, 0.45, 0.15), (0.75, 0.15, 0.10)))
        g.add(sphere("v", (r * math.cos(a), r * math.sin(a) * 0.8, 0.58 + rnd.uniform(0, 0.10)), rnd.uniform(0.10, 0.17), M(c, 0.5)))


def display_case(g, tier):
    wd = {1: WOOD, 2: STEEL, 3: DWOOD}[tier]
    g.add([box("b", (0, 0, 0.25), (1.0, 0.55, 0.50), M(wd, 0.55, 0.5 if tier == 2 else 0), 0.03),
           box("gl", (0, 0, 0.75), (0.94, 0.50, 0.50), mat("glass", (0.7, 0.85, 0.95), 0.05), 0.02),
           box("tp", (0, 0, 1.02), (1.0, 0.55, 0.04), M(wd, 0.55)),
           box("f1", (-0.25, -0.05, 0.60), (0.30, 0.20, 0.12), M((0.85, 0.55, 0.20), 0.6), 0.03),
           box("f2", (0.20, -0.05, 0.60), (0.30, 0.20, 0.12), M((0.80, 0.45, 0.15), 0.6), 0.03)])
    g.e.scale = (g.e.scale[0], g.e.scale[1], g.e.scale[2])


def bin_(g, tier):
    c = (0.12, 0.35, 0.80)
    g.add([cyl("b", (0, 0, 0.36), 0.30, 0.72, M(c, 0.5), 0.03, verts=20),
           cyl("lid", (0, 0, 0.74), 0.32, 0.06, M((0.10, 0.28, 0.65), 0.5), 0.02, verts=20),
           box("sym", (0, -0.31, 0.40), (0.20, 0.02, 0.20), M(WHITE))])


def prep_table(g, tier):
    g.add([box("t", (0, 0, 0.62), (1.30, 0.70, 0.08), M(STEEL, 0.3, 0.3), 0.02),
           box("sh", (0, 0, 0.20), (1.20, 0.60, 0.05), M(DSTEEL, 0.4, 0.3), 0.01),
           box("cb", (-0.15, 0, 0.69), (0.60, 0.40, 0.06), M((0.72, 0.50, 0.26), 0.7), 0.01),
           box("kn", (0.20, 0.02, 0.73), (0.30, 0.06, 0.02), M(STEEL, 0.25, 0.4))])
    for x in (-0.60, 0.60):
        for y in (-0.30, 0.30):
            g.add(cyl("l", (x, y, 0.29), 0.03, 0.58, M(DSTEEL)))


def plate_station(g, tier):
    g.add([box("t", (0, 0, 0.62), (1.50, 0.70, 0.07), M(STEEL, 0.3, 0.3), 0.02),
           box("sh", (0, 0.12, 0.20), (1.40, 0.50, 0.05), M(DSTEEL, 0.4, 0.3), 0.01),
           box("rail", (0, 0.30, 1.0), (1.50, 0.04, 0.04), M(STEEL, 0.3, 0.3)),
           box("rail2", (0, 0.30, 0.85), (1.50, 0.04, 0.04), M(STEEL, 0.3, 0.3))])
    for x in (-0.70, 0.70):
        for y in (-0.30, 0.30):
            g.add(cyl("l", (x, y, 0.29), 0.03, 0.58, M(DSTEEL)))
    for x in (-0.42, 0.40):
        g.add([cyl("pl", (x, 0, 0.67), 0.30, 0.03, M(WHITE, 0.3)),
               sphere("ri", (x - 0.04, 0.02, 0.73), 0.17, M((0.95, 0.94, 0.90), 0.6), (1, 1, 0.55)),
               sphere("ch", (x + 0.10, -0.06, 0.74), 0.13, M((0.80, 0.45, 0.12), 0.6), (1, 0.8, 0.5)),
               sphere("sm", (x + 0.12, -0.08, 0.80), 0.06, M(RED, 0.4), (1, 1, 0.5))])


def sink(g, tier):
    g.add([box("b", (0, 0, 0.45), (1.20, 0.65, 0.90), M(STEEL, 0.3, 0.3), 0.03),
           box("bs", (-0.28, -0.02, 0.91), (0.46, 0.46, 0.03), M(DSTEEL, 0.4, 0.6)),
           box("bs2", (0.28, -0.02, 0.91), (0.46, 0.46, 0.03), M(DSTEEL, 0.4, 0.6)),
           cyl("fa", (0, 0.22, 1.08), 0.03, 0.36, M(STEEL, 0.25, 0.4)),
           box("sp", (0, 0.10, 1.25), (0.05, 0.28, 0.04), M(STEEL, 0.25, 0.4))])
    for x in (-0.62, 0.62):
        for i in range(5):
            g.add(cyl("pl", (x, 0, 0.93 + i * 0.045), 0.26, 0.04, M(WHITE, 0.3)))


def cashier(g, tier):
    wd = {1: WOOD, 2: (0.55, 0.40, 0.25), 3: DWOOD}[tier]
    g.add([box("c", (0, 0, 0.45), (1.50, 0.70, 0.90), M(wd, 0.55), 0.03),
           box("tp", (0, 0, 0.92), (1.56, 0.74, 0.05), M(tuple(v * 1.15 for v in wd), 0.5), 0.01),
           box("rg", (0.1, 0.0, 1.05), (0.50, 0.38, 0.22), M(BLACK, 0.4), 0.02),
           box("sc", (0.1, -0.15, 1.22), (0.36, 0.04, 0.22), M((0.35, 0.65, 0.55), 0.3), 0.01),
           box("bm", (-0.50, 0, 0.98), (0.26, 0.20, 0.07), M((0.90, 0.65, 0.20), 0.6), 0.02),
           box("tb", (0.55, 0.05, 1.0), (0.18, 0.04, 0.22), M((0.20, 0.55, 0.65), 0.5))])


def chicken_fridge(g, tier):
    g.add([box("b", (0, 0, 0.62), (0.85, 0.62, 1.24), M((0.78, 0.80, 0.82), 0.3, 0.4), 0.04),
           box("gl", (0, -0.32, 0.65), (0.64, 0.02, 0.92), mat("glass", (0.55, 0.75, 0.90), 0.05), 0.01),
           box("c1", (0, -0.28, 0.35), (0.50, 0.04, 0.22), M((0.95, 0.70, 0.60), 0.5), 0.02),
           box("c2", (0, -0.28, 0.66), (0.50, 0.04, 0.22), M((0.90, 0.60, 0.50), 0.5), 0.02),
           box("hd", (0.34, -0.33, 0.65), (0.04, 0.04, 0.50), M(DSTEEL, 0.3, 0.3))])


KITCHEN_ROW = [  # (px, fungsi, kwargs) sama dengan placements pada installer
    (150, rice_cooker, {}), (290, fryer, {}), (423, fryer, {}), (575, cobek, {}),
    (744, sambal_station, {}), (886, cobek, {"stand": True, "paste": (0.25, 0.55, 0.15)}),
    (1025, egg_table, {}), (1172, tahu_cabinet, {}), (1324, lalapan_basket, {}), (1474, display_case, {}),
]
LABELS = ["NASI", "GORENG", "GORENG 2", "GEPREK", "SAMBAL", "S. IJO", "TELUR", "TAHU", "LALAPAN", "KEJU"]


# ------------------------------------------------------------------ perabot ruang makan
import furniture as F


def stool_red():
    r = M((0.78, 0.10, 0.10), 0.35)
    o = [cyl("seat", (0, 0, 0.50), 0.27, 0.07, r, 0.025, verts=24), cyl("ring", (0, 0, 0.24), 0.23, 0.03, r, 0.01, verts=24)]
    for a in (45, 135, 225, 315):
        x, y = 0.19 * math.cos(math.radians(a)), 0.19 * math.sin(math.radians(a))
        o.append(cyl("leg", (x, y, 0.25), 0.03, 0.50, r, 0.005, rot=(math.radians(8) * -math.sin(math.radians(a)), math.radians(8) * math.cos(math.radians(a)), 0), verts=10))
    return o


def table_warung(round_=False):
    wd = M((0.48, 0.28, 0.13), 0.6)
    o = []
    if round_:
        o.append(cyl("top", (0, 0, 0.74), 0.50, 0.06, wd, 0.02, verts=40))
        o.append(cyl("col", (0, 0, 0.36), 0.07, 0.70, wd))
        o.append(cyl("ft", (0, 0, 0.03), 0.26, 0.06, wd, 0.02, verts=28))
    else:
        o.append(box("top", (0, 0, 0.74), (1.0, 0.86, 0.06), wd, 0.02))
        for x in (-0.44, 0.44):
            for y in (-0.36, 0.36):
                o.append(box("leg", (x, y, 0.36), (0.07, 0.07, 0.72), wd, 0.01))
    return o


def tissue_set():
    return [cyl("sa", (0, 0, 0.82), 0.04, 0.10, M((0.80, 0.12, 0.10), 0.4), verts=12),
            cyl("kc", (0.10, 0, 0.82), 0.04, 0.10, M((0.85, 0.65, 0.12), 0.4), verts=12),
            box("ts", (-0.12, 0, 0.80), (0.12, 0.08, 0.07), M((0.95, 0.95, 0.9), 0.8), 0.01)]


def number_plate(n):
    o = [box("pl", (0, 0, 0.775), (0.20, 0.14, 0.02), M((0.08, 0.06, 0.05), 0.5), 0.004)]
    t = text(str(n), (0, 0, 0.79), 0.15, (1.0, 0.96, 0.86), flat=True, emit=2.0)
    return o + [t]


# ------------------------------------------------------------------ dekor
def text(body, loc, size, color, flat=False, emit=0.9):
    bpy.ops.object.text_add(location=loc, rotation=(0, 0, 0) if flat else (math.radians(90), 0, 0))
    t = bpy.context.active_object
    t.data.body = body
    t.data.size = size
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.extrude = 0.004
    t.data.offset = max(0.008, size * 0.11)   # tebalkan huruf agar tidak <1 px
    t.data.materials.append(mat("tx", color, 0.5, emit=color if emit else None, emit_strength=emit))
    return t


def plaque(px_x, Yb, z, body, w, flat=False):
    h = 0.21
    w = max(w, 0.12 * len(body) + 0.22)
    o = [box("pl", (px_x, Yb, z), (w, 0.02 if not flat else h, h if not flat else 0.02), M((0.09, 0.06, 0.04), 0.5), 0.005)]
    o.append(text(body, (px_x, Yb - 0.016 if not flat else Yb, z if not flat else z + 0.014), 0.13, (1.0, 0.96, 0.86), flat, emit=2.0))
    return o


def plant(g, big=True):
    g.add([cyl("pot", (0, 0, 0.16), 0.24, 0.32, M((0.72, 0.52, 0.40), 0.8), 0.02, verts=20),
           cyl("soil", (0, 0, 0.31), 0.21, 0.03, M((0.15, 0.09, 0.05), 0.9), verts=20)])
    import random
    r = random.Random(int(abs(g.e.location.x * 10)) + 3)
    for i in range(14):
        a = i * 360 / 14 + r.uniform(-12, 12)
        tilt = r.uniform(35, 62)
        L = r.uniform(0.38, 0.58)
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        col = (0.10 + r.uniform(0, 0.06), 0.36 + r.uniform(0, 0.20), 0.14 + r.uniform(0, 0.05))
        g.add(sphere("lf", (x * 0.20, y * 0.20, 0.34 + L * 0.5 * math.cos(math.radians(tilt))), 0.10, M(col, 0.5), (1, 1, 1)))
        leaf = sphere("lf2", (x * 0.20 + x * L * 0.35, y * 0.20 + y * L * 0.35, 0.34 + L * 0.5 * math.cos(math.radians(tilt))), 0.10, M(col, 0.5), (1, 1, 1))
        leaf.scale = (0.5 + L * 0.9, 0.18, 0.06)
        leaf.rotation_euler = (0, math.radians(-tilt) * 0.7, math.radians(a))
        g.add(leaf)


def dispenser(g):
    g.add([box("b", (0, 0, 0.45), (0.46, 0.40, 0.90), M((0.90, 0.90, 0.88), 0.4), 0.03),
           cyl("bt", (0, 0, 1.10), 0.20, 0.40, mat("water", (0.30, 0.55, 0.95), 0.1), 0.02),
           box("tp", (0, -0.2, 0.55), (0.30, 0.02, 0.10), M((0.15, 0.2, 0.8), 0.4)),
           box("tp2", (0, -0.2, 0.40), (0.30, 0.02, 0.10), M((0.8, 0.15, 0.1), 0.4))])


def green_bin(g):
    g.add([cyl("b", (0, 0, 0.32), 0.26, 0.64, M((0.10, 0.45, 0.25), 0.5), 0.03, verts=20),
           cyl("l", (0, 0, 0.66), 0.28, 0.05, M((0.08, 0.38, 0.20), 0.5), 0.02, verts=20)])


def dish_rack(g):
    g.add([box("b", (0, 0, 0.12), (0.80, 0.44, 0.04), M(DSTEEL, 0.4, 0.3)), box("t", (0, 0, 0.42), (0.80, 0.44, 0.04), M(DSTEEL, 0.4, 0.3))])
    for i in range(7):
        g.add(cyl("pl", (-0.30 + i * 0.10, 0, 0.30), 0.18, 0.025, M(WHITE, 0.3), rot=(0, math.radians(90), 0), verts=18))


def mat_floor(g, w=0.9, h=0.5):
    g.add([box("m", (0, 0, 0.01), (w, h, 0.02), M((0.55, 0.12, 0.10), 0.9), 0.005),
           box("b", (0, 0, 0.022), (w * 0.8, h * 0.6, 0.01), M((0.80, 0.55, 0.20), 0.9), 0.002)])


def hood(g):
    hm = M((0.34, 0.36, 0.40), 0.4, 0.15)
    g.add([box("h", (0, 0, 0), (1.5, 0.80, 0.30), hm, 0.02), box("ch", (0, 0.2, 0.55), (0.40, 0.40, 0.90), hm, 0.02),
           box("lt", (0, -0.1, -0.16), (1.3, 0.55, 0.02), M((0.12, 0.12, 0.13), 0.6), 0.005)])


def shelf(g, w=1.0):
    g.add([box("b", (0, 0, 0), (w, 0.30, 0.04), M(DWOOD, 0.6), 0.01)])
    cols = [(0.80, 0.15, 0.10), (0.25, 0.55, 0.20), (0.90, 0.75, 0.15), (0.85, 0.85, 0.80), (0.55, 0.30, 0.15)]
    for i in range(5):
        g.add(cyl("j", (-w / 2 + 0.15 + i * (w - 0.3) / 4, 0, 0.14), 0.07, 0.22, M(cols[i], 0.3), verts=14))
    g.add(sphere("pl", (-w / 2 + 0.12, 0, 0.28), 0.12, M((0.15, 0.5, 0.18), 0.5), (1, 1, 1.1)))


def chalkboard(g, w=1.0, h=0.75):
    g.add([box("f", (0, 0, 0), (w, 0.04, h), M(DWOOD, 0.6), 0.01), box("b", (0, -0.025, 0), (w - 0.1, 0.02, h - 0.1), M((0.07, 0.12, 0.10), 0.9), 0.003)])
    g.add(text("MENU", (0, -0.045, h * 0.28), 0.12, (0.95, 0.92, 0.85)))
    for i, t in enumerate(("- Nasi", "- Ayam", "- Sayur", "- Minum")):
        g.add(text(t, (-w * 0.2, -0.045, h * 0.10 - i * 0.13), 0.085, (0.9, 0.88, 0.8)))


def poster(g, w=0.6, h=0.8, col=(0.95, 0.85, 0.75), body="MAKAN ENAK\nHARGA SEHAT"):
    g.add([box("p", (0, 0, 0), (w, 0.02, h), M(col, 0.9), 0.005), box("fr", (0, 0.005, 0), (w + 0.05, 0.01, h + 0.05), M(DWOOD, 0.7), 0.005)])
    g.add(text(body, (0, -0.02, 0.1), 0.085, (0.4, 0.25, 0.15)))


def fan(g):
    g.add([cyl("c", (0, 0, 0), 0.08, 0.06, M(DSTEEL), rot=(math.radians(90), 0, 0), verts=14),
           cyl("ring", (0, 0.02, 0), 0.30, 0.04, M((0.15, 0.40, 0.75), 0.4), rot=(math.radians(90), 0, 0), verts=28)])
    for a in (0, 90, 180, 270):
        g.add(box("bl", (0.14 * math.cos(math.radians(a)), -0.02, 0.14 * math.sin(math.radians(a))), (0.16, 0.02, 0.07), M((0.2, 0.5, 0.85), 0.4), 0.005, rot=(0, math.radians(a), 0)))


def pendant(g, col=(1.0, 0.78, 0.40), shade=(0.15, 0.40, 0.42)):
    g.add([cyl("cord", (0, 0, 0.6), 0.01, 1.2, M(BLACK), verts=6),
           sphere("sh", (0, 0, 0), 0.26, M(shade, 0.4), (1, 1, 0.55)),
           sphere("bulb", (0, 0, -0.05), 0.09, mat("bulb", col, 0.2, emit=col, emit_strength=6.0))])


def chandelier(g):
    br = M(BRASS, 0.3, 0.9)
    g.add([cyl("rod", (0, 0, 0.7), 0.012, 1.4, br, verts=6), cyl("hub", (0, 0, 0.0), 0.08, 0.10, br, verts=12),
           cyl("ring", (0, 0, -0.05), 0.46, 0.03, br, rot=(0, 0, 0), verts=36)])
    for i in range(6):
        a = math.radians(i * 60)
        g.add(sphere("b", (0.46 * math.cos(a), 0.46 * math.sin(a), 0.03), 0.055, mat("bulb", (1, 0.85, 0.55), 0.2, emit=(1, 0.85, 0.55), emit_strength=2.5)))
        g.add(cyl("c", (0.46 * math.cos(a), 0.46 * math.sin(a), -0.05), 0.02, 0.10, br, verts=8))


def window_left(g, h=4.0):
    g.add([box("fr", (0, 0, h / 2), (0.12, 0.10, h), M((0.10, 0.18, 0.20), 0.5), 0.01),
           box("gl", (0.2, 0, h / 2), (0.30, 0.04, h - 0.3), mat("glass", (0.75, 0.9, 1.0), 0.05, emit=(0.75, 0.9, 1.0), emit_strength=0.6), 0.005)])


def neon(g, body, col=(1.0, 0.35, 0.30)):
    g.add(text(body, (0, 0, 0), 0.42, col, emit=5.0))


def curtain(g, col=(0.55, 0.08, 0.10)):
    for i in range(5):
        g.add(box("c", (i * 0.12, 0, 0), (0.10, 0.06, 2.2), M(tuple(v * (0.85 + 0.15 * (i % 2)) for v in col), 0.85), 0.02))


# ------------------------------------------------------------------ konfigurasi per tahap
TIER = {
    1: dict(name="warung", floor="floor_warung_plank", kfloor="floor_warung_kitchen", wall="wall_warung_plaster",
            back="floor_warung_kitchen", ctop="floor_warung_plank", cfront=(0.36, 0.20, 0.09),
            centers=[200, 476, 763, 1031, 1310], left=[130, 402, 690, 958, 1240], right=[267, 543, 818, 1090, 1370]),
    2: dict(name="ruko", floor="floor_ruko_tegel", kfloor="floor_ruko_kitchen", wall="wall_ruko_brick",
            back="floor_ruko_kitchen", ctop="floor_warung_plank", cfront=(0.05, 0.30, 0.33),
            centers=[156, 455, 753, 1050, 1336], left=[78, 377, 655, 955, 1237], right=[254, 540, 810, 1084, 1403]),
    3: dict(name="restaurant", floor="floor_resto_parquet", kfloor="floor_resto_kitchen", wall="wall_resto_panel",
            back="wall_resto_panel", ctop=None, cfront=(0.14, 0.07, 0.04),
            centers=[176, 466, 773, 1064, 1338], left=[110, 388, 700, 984, 1258], right=[251, 526, 837, 1122, 1411]),
}

COUNTER_FRONT_PY = 345       # lantai di bawah muka meja dapur
COUNTER_DEPTH = 0.95
COUNTER_H = 0.95
ISLAND_PY = (345, 490)       # lantai dapur (ubin) di antara meja dapur dan ruang makan


def build_room(tier):
    T = TIER[tier]
    reset()
    _img_cache.clear()   # reset() membuang semua gambar yang pernah dimuat
    common.SMOOTH = True
    sc = bpy.context.scene
    # cahaya: matahari hangat dari kiri-atas (jendela kiri), bayangan jatuh ke kanan-bawah
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(46), math.radians(0), math.radians(-38)))
    sun = bpy.context.active_object
    sun.data.energy = {1: 2.1, 2: 2.0, 3: 1.5}[tier]
    sun.data.color = {1: (1.0, 0.88, 0.68), 2: (1.0, 0.94, 0.84), 3: (1.0, 0.82, 0.60)}[tier]
    sun.data.angle = math.radians(10)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.95, 0.90, 0.85, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = {1: 0.30, 2: 0.32, 3: 0.34}[tier]

    X0, X1 = -9.5, 9.5
    Yf = ((470.0 - COUNTER_FRONT_PY) / 100.0) / S            # muka meja dapur (Y blender)
    Yw = Yf + COUNTER_DEPTH + 0.12                           # dinding belakang
    Yi = ((470.0 - ISLAND_PY[1]) / 100.0) / S                # batas lantai dapur / ruang makan
    Ybot = -8.0

    ft = 1.3 if tier == 2 else 2.0
    ground("dining", X0, X1, Ybot, Yi, tex_mat("fd", T["floor"], ft, 0.55), ft)
    ground("kitchen", X0, X1, Yi, Yf, tex_mat("fk", T["kfloor"], 2.0, 0.35), 2.0)
    box_ = box("threshold", (0, Yi, 0.015), (X1 - X0, 0.10, 0.03), M(DWOOD if tier != 3 else BRASS, 0.4, 0.5 if tier == 3 else 0), 0.005)

    # dinding belakang: backsplash ubin + dinding atas
    wall("backsplash", X0, X1, Yw, COUNTER_H, 2.15, tex_mat("bs", T["back"], 2.0, 0.4), 2.0)
    wall("wallup", X0, X1, Yw, 2.15, 5.0, tex_mat("wu", T["wall"], 2.0, 0.8), 2.0)
    box("rail", (0, Yw - 0.02, 2.15), (X1 - X0, 0.06, 0.07), M(DWOOD if tier != 3 else BRASS, 0.5, 0.6 if tier == 3 else 0), 0.01)

    # meja dapur (counter)
    top = (tex_mat("ct", T["ctop"], 2.0, 0.5) if T["ctop"] else M((0.88, 0.86, 0.82), 0.12))
    box("counter_front", (0, Yf + COUNTER_DEPTH / 2, COUNTER_H / 2 - 0.03), (X1 - X0, COUNTER_DEPTH, COUNTER_H - 0.06), M(T["cfront"], 0.55), 0.01)
    ground("counter_top", X0, X1, Yf, Yf + COUNTER_DEPTH + 0.02, top, 2.0, z=COUNTER_H)
    if tier == 3:
        box("trim", (0, Yf - 0.01, COUNTER_H - 0.03), (X1 - X0, 0.03, 0.05), M(BRASS, 0.3, 0.9), 0.005)
    box("toe", (0, Yf + 0.02, 0.05), (X1 - X0, 0.06, 0.10), M((0.05, 0.03, 0.02), 0.8), 0.005)

    # peralatan di atas meja dapur
    for (px, fn, kw), name in zip(KITCHEN_ROW, LABELS):
        g = Grp.__new__(Grp)
        g.e = bpy.data.objects.new("grp", None)
        g.e.location = ((px - 836.5) / 100.0, Yf + COUNTER_DEPTH * 0.52, COUNTER_H)
        g.e.scale = (1.0, 1.0, 1.0)
        bpy.context.scene.collection.objects.link(g.e)
        fn(g, tier, **kw)
        for o in plaque((px - 836.5) / 100.0, Yf - 0.02, 0.30, name, 0.62 if len(name) < 7 else 0.82):
            pass

    # pulau tengah: tempat sampah, prep, meja saji, cuci piring, kasir, lemari ayam
    island = [(170, bin_, "SAMPAH", 0.60), (461, prep_table, "PREP", 0.50), (757, plate_station, "MEJA SAJI", 0.80),
              (1021, sink, "CUCI PIRING", 1.0), (1330, cashier, "KASIR", 0.60), (1538, chicken_fridge, "AYAM", 0.50)]
    for px, fn, name, pw in island:
        g = Grp(px, 438)
        fn(g, tier)
        if name == "AYAM":   # game memasang label AYAM sendiri (installer), jangan dobel
            continue
        for o in plaque((px - 836.5) / 100.0, ((470.0 - 477) / 100.0) / S, 0.02, name, pw + 0.15, flat=True):
            pass

    # dinding atas: dekor (dipakai ulang antar tahap dengan gaya berbeda)
    zw = Yw - 0.07
    def on_wall(fn, px, z, **kw):
        g = Grp.__new__(Grp)
        g.e = bpy.data.objects.new("grp", None)
        g.e.location = ((px - 836.5) / 100.0, zw, z)
        bpy.context.scene.collection.objects.link(g.e)
        fn(g, **kw)
        return g
    on_wall(hood, 420, 3.0); on_wall(hood, 600, 3.0)
    on_wall(shelf, 175, 2.9)
    on_wall(shelf, 1010, 2.9)
    on_wall(poster, 280, 3.5, body="MAKAN ENAK\nHARGA SEHAT") if tier == 1 else None
    on_wall(chalkboard, 1465, 3.5)
    on_wall(fan, 1290, 3.7) if tier < 3 else None
    if tier == 1:
        g = on_wall(lambda g: (g.add(box("s", (0, 0, 0), (1.2, 0.04, 0.5), M(DWOOD, 0.6), 0.01)), g.add(text("LEVEL PEDAS", (0, -0.03, 0.04), 0.10, (0.95, 0.85, 0.65)))), 812, 3.55)
    if tier == 2:
        on_wall(neon, 812, 3.55, body="GEPREK!")
        for px in (250, 560, 1100, 1420):
            Gp = Grp.__new__(Grp); Gp.e = bpy.data.objects.new("grp", None)
            Gp.e.location = P(px, 345, 3.2); bpy.context.scene.collection.objects.link(Gp.e); pendant(Gp)
    if tier == 3:
        on_wall(lambda g: g.add(text("GEPREK", (0, -0.03, 0), 0.34, (0.88, 0.68, 0.25), emit=0.6)), 812, 3.55)
        for px in (300, 1080, 1420):
            Gc = Grp.__new__(Grp); Gc.e = bpy.data.objects.new("grp", None)
            Gc.e.location = P(px, 345, 3.3)
            Gc.e.scale = (0.6, 0.6, 0.6); bpy.context.scene.collection.objects.link(Gc.e); chandelier(Gc)

    # ruang makan
    for i in range(5):
        cx = T["centers"][i]
        tg = Grp(cx, 738, scale=1.10)
        is_round = (i % 2 == 1)
        if tier == 1:
            tg.add(table_warung(is_round))
        elif tier == 2:
            tg.add(F.table_ruko_round() if is_round else F.table_ruko_square())
        else:
            tg.add(F.table_resto_round() if is_round else F.table_resto_square())
        tg.add(tissue_set())
        tg.add(number_plate(i + 1))
        for side, xs in ((0, T["left"][i]), (1, T["right"][i])):
            sg = Grp(xs, 752, scale=(1.10 if tier == 1 else (0.95 if (tier == 3 and side == 1) else 1.2)), rot=(60 if side == 0 else -60))
            if tier == 1:
                sg.e.rotation_euler[2] = 0
                sg.add(stool_red())
            elif tier == 2:
                sg.add(F.chair_ruko())
            else:
                sg.add(F.chair_resto() if side == 0 else F.booth_resto())
                if side == 1:
                    sg.e.rotation_euler[2] = math.radians(-12)

    # dekor lantai
    for px, py, s in ((45, 880, 1.1), (1630, 545, 0.95), (1455, 905, 1.0), (30, 700, 0.9)):
        plant(Grp(px, py, scale=s))
    dispenser(Grp(1560, 745, scale=1.1))
    green_bin(Grp(1520, 840, scale=1.1))
    dish_rack(Grp(1350, 860, scale=1.1))
    mat_floor(Grp(60, 570, scale=1.4))
    if tier == 3:
        for px in (330, 1100):
            curtain(Grp.__new__(Grp)) if False else None

    # kamera
    cam = camera(W_PX / 100.0, target=(0, 0, 0), elevation=EL)
    return T


def outline_on(sc, thickness=1.7):
    """Garis tepi tipis cokelat tua (silhouette + crease) supaya selaras dengan sprite karakter."""
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = thickness
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.mode = "EDITOR"
    ls = fs.linesets.new("outline")
    ls.select_by_edge_types = True
    ls.select_by_visibility = True
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_by_visibility = True
    st = bpy.data.linestyles.new("brown")
    st.color = OUTLINE
    st.thickness = thickness
    ls.linestyle = st


def render_room(tier, ss=2, levels=30):
    T = build_room(tier)
    sc = bpy.context.scene
    sc.render.film_transparent = False
    try:
        sc.eevee.use_raytracing = True
        sc.eevee.ray_tracing_options.resolution_scale = "4"
    except Exception as e:
        print("RT", e)
    outline_on(sc)
    tmp = os.path.join(OUT, f"_room_{T['name']}_raw.png")
    render(tmp, W_PX * ss, H_PX * ss)
    a = box_down(load_rgba(tmp), ss)
    a[..., 3] = 1.0
    a = grade(a, 1.22, 1.14)
    a[..., :3] = np.round(a[..., :3] * (levels - 1)) / (levels - 1)
    save_rgba(a, os.path.join(OUT, f"room_{T['name']}.png"))
    os.remove(tmp)
    print("ROOM", T["name"], a.shape)


if __name__ == "__main__":
    for t in (args() or ["1", "2", "3"]):
        render_room(int(t))
