"""Lantai & dinding yang bisa di-tile untuk Ruko dan Restoran.

Setiap tekstur = 256 px = 2 unit dunia (128 px per unit, sama dengan PPU game).
Geometri dibuat periodik 3x3 lalu hanya periode tengah yang dirender dari atas,
jadi tepi bertemu sempurna dan bayangan celah antar-ubin ikut tertangkap.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common
from common import *

P = 2.0          # satu periode tekstur, dalam unit dunia
PX = 256


def tile_scene(name, build, sun_rot=(30, 0, -35), levels=22, ss=3, ycopy=True, vuniform=False, mottle=0.0, grain=0.0):
    common.SMOOTH = False
    reset()
    bpy.ops.object.light_add(type="SUN", rotation=tuple(math.radians(v) for v in sun_rot))
    s = bpy.context.active_object
    s.data.energy = 1.9
    s.data.angle = math.radians(14)
    s.data.color = (1.0, 0.96, 0.88)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.95, 0.93, 0.92, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.38
    build(0, 0)
    base = list(bpy.context.scene.collection.objects)
    base = [o for o in base if o.type == "MESH"]
    for ox in (-P, 0, P):
        for oy in ((-P, 0, P) if ycopy else (0,)):
            if ox == 0 and oy == 0:
                continue
            for o in base:  # salinan berbagi mesh -> murah
                c = o.copy()
                c.location = (o.location.x + ox, o.location.y + oy, o.location.z)
                bpy.context.scene.collection.objects.link(c)
    top_camera(P)
    tmp = os.path.join(OUT, f"_{name}_raw.png")
    render(tmp, PX * ss, PX * ss)
    a = box_down(load_rgba(tmp), ss)
    a[..., 3] = 1.0
    if vuniform:  # panel vertikal: semua baris sama -> tidak ada garis sambungan
        a[..., :3] = a[..., :3].mean(0, keepdims=True)
    if mottle:  # bercak halus periodik (frekuensi bulat -> tetap menyambung)
        r = np.random.RandomState(4)
        yy, xx = np.mgrid[0:PX, 0:PX] / PX * 2 * np.pi
        m = np.zeros((PX, PX))
        for _ in range(7):
            fx, fy = r.randint(1, 3), r.randint(1, 3)
            m += np.sin(fx * xx + fy * yy + r.uniform(0, 6.28)) * r.uniform(0.4, 1)
        a[..., :3] *= (1 + mottle * m / 4)[..., None]
    if grain:  # serat kayu: garis tipis memanjang searah x, periodik
        r = np.random.RandomState(8)
        xs = np.arange(PX) / PX * 2 * np.pi
        gr = np.zeros((PX, PX))
        for row in range(PX):
            for _ in range(3):
                gr[row] += np.sin(r.randint(1, 9) * xs + r.uniform(0, 6.28)) * r.uniform(0.3, 1)
        gr = gr / 3 + r.uniform(-1, 1, (PX, 1)) * 0.5
        a[..., :3] *= (1 + grain * gr)[..., None]
    rgb = a[..., :3]
    g = rgb.mean(-1, keepdims=True)
    rgb = np.clip(g + (rgb - g) * 1.25, 0, 1)          # saturasi
    a[..., :3] = np.clip((rgb - 0.5) * 1.15 + 0.5, 0, 1)  # kontras
    q = np.round(a[..., :3] * (levels - 1)) / (levels - 1)
    a[..., :3] = q
    save_rgba(a, os.path.join(OUT, f"{name}.png"))
    os.remove(tmp)
    print("TILE", name)


def jitter(c, amt, rnd):
    k = 1 + rnd.uniform(-amt, amt)
    return tuple(max(0, min(1, v * k)) for v in c)


# --- 1. Ruko ruang makan: tegel semen bermotif (ubin 0.5 m) ----------------
def ruko_tegel(ox, oy):
    rnd = random.Random(7)
    cream = (0.84, 0.78, 0.64)
    teal = (0.12, 0.36, 0.37)
    terra = (0.66, 0.34, 0.22)
    grout = mat("grout", (0.36, 0.30, 0.24), 0.9)
    n = 4
    t = P / n
    for i in range(n):
        for j in range(n):
            cx, cy = ox - P / 2 + t * (i + .5), oy - P / 2 + t * (j + .5)
            alt = (i + j) % 2
            base = mat("b", jitter(cream, 0.05, rnd), 0.55)
            box("tile", (cx, cy, 0.0), (t - 0.012, t - 0.012, 0.03), base, 0.004)
            motif = mat("m", teal if alt == 0 else terra, 0.5)
            box("dia", (cx, cy, 0.017), (t * 0.34, t * 0.34, 0.006), motif, 0.001, rot=(0, 0, math.radians(45)))
            dot = mat("d", terra if alt == 0 else teal, 0.5)
            for dx in (-1, 1):
                for dy in (-1, 1):
                    box("c", (cx + dx * t * 0.40, cy + dy * t * 0.40, 0.017), (t * 0.12, t * 0.12, 0.006), dot, 0.001,
                        rot=(0, 0, math.radians(45)))
    box("g", (ox, oy, -0.02), (P + 0.1, P + 0.1, 0.02), grout, 0)


# --- 2. Ruko dapur: keramik kotak kecil pucat -------------------------------
def ruko_kitchen(ox, oy):
    rnd = random.Random(3)
    n = 8
    t = P / n
    grout = mat("grout", (0.55, 0.58, 0.56), 0.9)
    for i in range(n):
        for j in range(n):
            c = (0.80, 0.86, 0.83) if (i + j) % 2 == 0 else (0.69, 0.78, 0.76)
            m = mat("t", jitter(c, 0.03, rnd), 0.28)
            box("t", (ox - P / 2 + t * (i + .5), oy - P / 2 + t * (j + .5), 0), (t - 0.01, t - 0.01, 0.03), m, 0.004)
    box("g", (ox, oy, -0.02), (P + 0.1, P + 0.1, 0.02), grout, 0)


# --- 3. Restoran ruang makan: parket kayu walnut pola anyaman ---------------
def resto_parquet(ox, oy):
    rnd = random.Random(11)
    blocks = 4
    b = P / blocks
    planks = 4
    w = b / planks
    base = (0.19, 0.09, 0.05)
    for i in range(blocks):
        for j in range(blocks):
            horiz = (i + j) % 2 == 0
            for k in range(planks):
                m = mat("p", jitter(base, 0.16, rnd), 0.38)
                off = -b / 2 + w * (k + .5)
                cx, cy = ox - P / 2 + b * (i + .5), oy - P / 2 + b * (j + .5)
                if horiz:
                    box("p", (cx, cy + off, 0), (b - 0.008, w - 0.008, 0.03), m, 0.003)
                else:
                    box("p", (cx + off, cy, 0), (w - 0.008, b - 0.008, 0.03), m, 0.003)
    box("g", (ox, oy, -0.02), (P + 0.1, P + 0.1, 0.02), mat("g", (0.06, 0.03, 0.02), 1), 0)


# --- 4. Restoran dapur: papan catur hitam-krem mengilap ---------------------
def resto_kitchen(ox, oy):
    n = 8
    t = P / n
    for i in range(n):
        for j in range(n):
            c = (0.74, 0.68, 0.54) if (i + j) % 2 == 0 else (0.02, 0.02, 0.03)
            m = mat("t", c, 0.18)
            box("t", (ox - P / 2 + t * (i + .5), oy - P / 2 + t * (j + .5), 0), (t - 0.006, t - 0.006, 0.03), m, 0.003)
    box("g", (ox, oy, -0.02), (P + 0.1, P + 0.1, 0.02), mat("g", (0.3, 0.28, 0.25), 1), 0)


# --- 5. Dinding Ruko: bata putih disapu kapur --------------------------------
def ruko_wall(ox, oy):
    rnd = random.Random(5)
    bl, bh = 0.25, P / 24
    rows = 24
    cols = 8
    grout = mat("g", (0.50, 0.46, 0.42), 1)
    for r in range(rows):
        shift = (bl / 2) if r % 2 else 0
        for c in range(cols + 1):
            x = ox - P / 2 + c * bl + shift
            col = jitter((0.90, 0.87, 0.80), 0.07, rnd)
            m = mat("b", col, 0.8)
            y = oy - P / 2 + bh * (r + .5)
            box("b", (x, y, 0), (bl - 0.012, bh - 0.010, 0.03), m, 0.004)
    box("g", (ox, oy, -0.02), (P + 0.6, P + 0.1, 0.02), grout, 0)


# --- 6. Dinding Restoran: panel kayu vertikal hijau tua, garis kuningan -----
def resto_wall(ox, oy):
    rnd = random.Random(9)
    n = 8
    w = P / n
    for i in range(n):
        col = jitter((0.04, 0.13, 0.09), 0.10, rnd)
        m = mat("s", col, 0.5)
        box("s", (ox - P / 2 + w * (i + .5), oy, 0), (w - 0.03, P * 3, 0.03), m, 0.006)
        brass = mat("br", (0.82, 0.63, 0.22), 0.3, 0.9)
        box("br", (ox - P / 2 + w * i, oy, 0.016), (0.012, P * 3, 0.008), brass, 0.001)
    box("g", (ox, oy, -0.02), (P + 0.6, P * 3, 0.02), mat("g", (0.03, 0.06, 0.05), 1), 0)


# --- 7. Warung: papan kayu jati muda, disusun selang-seling ------------------
def warung_plank(ox, oy):
    rnd = random.Random(21)
    rows = 12
    h = P / rows
    layouts = [[(0.0, 1.3), (1.3, 2.0)], [(0.0, 0.7), (0.7, 2.0)], [(0.0, 1.0), (1.0, 2.0)]]
    for r in range(rows):
        for a0, a1 in layouts[(r * 5) % 3]:
            m = mat("p", jitter((0.52, 0.32, 0.17), 0.07, rnd), 0.55)
            cx = ox - P / 2 + (a0 + a1) / 2
            box("p", (cx, oy - P / 2 + h * (r + .5), 0), (a1 - a0 - 0.008, h - 0.006, 0.03), m, 0.002)
    box("g", (ox, oy, -0.02), (P + 0.1, P + 0.1, 0.02), mat("g", (0.16, 0.08, 0.04), 1), 0)


# --- 8. Warung dapur: ubin putih kusam 0.25 ----------------------------------
def warung_kitchen(ox, oy):
    rnd = random.Random(2)
    n = 8
    t = P / n
    for i in range(n):
        for j in range(n):
            m = mat("t", jitter((0.86, 0.84, 0.78), 0.035, rnd), 0.5)
            box("t", (ox - P / 2 + t * (i + .5), oy - P / 2 + t * (j + .5), 0), (t - 0.012, t - 0.012, 0.025), m, 0.003)
    box("g", (ox, oy, -0.02), (P + 0.1, P + 0.1, 0.02), mat("g", (0.55, 0.52, 0.46), 1), 0)


# --- 9. Warung dinding: plester krem bercak -----------------------------------
def warung_wall(ox, oy):
    box("w", (ox, oy, 0), (P + 0.05, P + 0.05, 0.02), mat("w", (0.80, 0.70, 0.52), 0.9), 0)


JOBS = {
    "floor_warung_plank": warung_plank,
    "floor_warung_kitchen": warung_kitchen,
    "wall_warung_plaster": warung_wall,
    "floor_ruko_tegel": ruko_tegel,
    "floor_ruko_kitchen": ruko_kitchen,
    "floor_resto_parquet": resto_parquet,
    "floor_resto_kitchen": resto_kitchen,
    "wall_ruko_brick": ruko_wall,
    "wall_resto_panel": resto_wall,
}

if __name__ == "__main__":
    wanted = args() or list(JOBS)
    for k in wanted:
        tile_scene(k, JOBS[k], ycopy=(k != "wall_resto_panel"), vuniform=(k == "wall_resto_panel"),
                   mottle=0.0,
                   grain=0.045 if k == "floor_warung_plank" else 0.0)
