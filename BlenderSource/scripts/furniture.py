"""Perabot ruang makan Ruko dan Restoran (meja, kursi, booth).

Ukuran model dalam meter == unit dunia game. Kursi kiri menghadap kanan, kursi kanan
menghadap kiri, keduanya diputar sedikit ke arah kamera (3/4) seperti sprite aslinya.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import common
from common import *

TEAL = (0.04, 0.34, 0.37)
STEEL = (0.07, 0.07, 0.09)
WOOD = (0.55, 0.33, 0.17)
CREAM = (0.80, 0.70, 0.52)
WALNUT = (0.16, 0.08, 0.045)
BRASS = (0.78, 0.58, 0.20)
LEATHER = (0.50, 0.06, 0.08)
MARBLE = (0.90, 0.89, 0.86)


def spin(objs, deg):
    for o in objs:
        pass


def group_rot(objs, deg, pivot=(0, 0, 0)):
    """Putar objek-objek terhadap sumbu Z di sekitar pivot."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    for o in objs:
        x, y = o.location.x - pivot[0], o.location.y - pivot[1]
        o.location.x = pivot[0] + x * c - y * s
        o.location.y = pivot[1] + x * s + y * c
        o.rotation_euler[2] += a


# ------------------------------------------------------------------ kursi
def chair_ruko():
    teal, steel = mat("teal", TEAL, 0.4), mat("steel", STEEL, 0.3, 0.8)
    o = [box("seat", (0, 0, 0.46), (0.52, 0.50, 0.07), teal, 0.03),
         box("back", (0, 0.23, 0.80), (0.52, 0.05, 0.44), teal, 0.03),
         box("rail", (0, 0.23, 0.55), (0.46, 0.04, 0.05), steel, 0.01)]
    for x in (-0.22, 0.22):
        for y in (-0.21, 0.21):
            o.append(cyl("leg", (x, y, 0.215), 0.022, 0.43, steel))
    return o


def chair_resto():
    cream, wal, br = mat("cream", CREAM, 0.7), mat("wal", WALNUT, 0.35), mat("brass", BRASS, 0.3, 0.9)
    o = [box("seat", (0, 0, 0.47), (0.54, 0.52, 0.12), cream, 0.05),
         box("frame", (0, 0, 0.395), (0.56, 0.54, 0.04), wal, 0.01),
         box("back", (0, 0.245, 0.86), (0.54, 0.09, 0.56), cream, 0.05),
         box("backframe", (0, 0.27, 0.86), (0.58, 0.03, 0.60), wal, 0.01)]
    for x in (-0.23, 0.23):
        for y in (-0.22, 0.22):
            o.append(cyl("leg", (x, y, 0.19), 0.026, 0.38, wal))
            o.append(cyl("cap", (x, y, 0.02), 0.03, 0.03, br))
    return o


def booth_resto():
    red, wal = mat("red", LEATHER, 0.35), mat("wal", WALNUT, 0.35)
    br = mat("brass", BRASS, 0.3, 0.9)
    o = [box("base", (0, 0, 0.18), (0.80, 0.92, 0.36), wal, 0.02),
         box("seat", (-0.02, 0, 0.44), (0.72, 0.88, 0.18), red, 0.06),
         box("back", (0.34, 0, 0.78), (0.14, 0.94, 0.78), red, 0.06)]
    for i in range(3):
        for j in (0.55, 0.88):
            o.append(sphere("btn", (0.265, -0.30 + i * 0.30, 0.56 + (j - 0.55) * 0.9), 0.025, br))
    return o


# ------------------------------------------------------------------ meja
def table_ruko_square():
    wood, steel = mat("wood", WOOD, 0.5), mat("steel", STEEL, 0.3, 0.8)
    o = [box("edge", (0, 0, 0.705), (0.96, 0.82, 0.03), steel, 0.01)]
    for k, c in enumerate((0.52, 0.58, 0.50, 0.60, 0.54)):
        o.append(box("plank", (0, -0.344 + k * 0.172, 0.74), (1.0, 0.168, 0.06),
                     mat("w", (c, c * 0.60, c * 0.31), 0.6), 0.008))
    for x in (-0.42, 0.42):
        for y in (-0.34, 0.34):
            o.append(cyl("leg", (x, y, 0.36), 0.024, 0.72, steel))
    return o


def table_ruko_round():
    wood, steel = mat("wood", (0.50, 0.30, 0.15), 0.5), mat("steel", STEEL, 0.3, 0.8)
    return [cyl("top", (0, 0, 0.74), 0.50, 0.06, wood, 0.02, verts=48),
            cyl("col", (0, 0, 0.36), 0.04, 0.70, steel),
            cyl("base", (0, 0, 0.02), 0.26, 0.04, steel, 0.01, verts=40)]


def table_resto_square():
    mar, br, wal = mat("mar", MARBLE, 0.18), mat("brass", BRASS, 0.3, 0.9), mat("wal", WALNUT, 0.35)
    return [box("top", (0, 0, 0.75), (1.0, 0.86, 0.05), mar, 0.015),
            box("trim", (0, 0, 0.715), (1.02, 0.88, 0.025), br, 0.008),
            cyl("col", (0, 0, 0.36), 0.05, 0.70, br),
            box("foot", (0, 0, 0.03), (0.60, 0.46, 0.06), wal, 0.02)]


def table_resto_round():
    mar, br, wal = mat("mar", MARBLE, 0.18), mat("brass", BRASS, 0.3, 0.9), mat("wal", WALNUT, 0.35)
    return [cyl("top", (0, 0, 0.75), 0.50, 0.05, mar, 0.015, verts=48),
            cyl("trim", (0, 0, 0.715), 0.515, 0.025, br, 0.008, verts=48),
            cyl("col", (0, 0, 0.36), 0.05, 0.70, br),
            cyl("foot", (0, 0, 0.03), 0.28, 0.06, wal, 0.02, verts=40)]


def facing(fn, deg):
    def build():
        group_rot(fn(), deg)
    return build


JOBS = {
    # nama: (px_w, px_h, builder, target_z)
    "chair_ruko_L": (130, 200, facing(chair_ruko, 60), 0.46),
    "chair_ruko_R": (130, 200, facing(chair_ruko, -60), 0.46),
    "chair_resto_L": (130, 220, facing(chair_resto, 60), 0.52),
    "booth_resto_R": (200, 200, facing(booth_resto, -30), 0.42),
    "table_ruko_square": (200, 200, lambda: table_ruko_square(), 0.36),
    "table_ruko_round": (200, 200, lambda: table_ruko_round(), 0.36),
    "table_resto_square": (200, 200, lambda: table_resto_square(), 0.36),
    "table_resto_round": (200, 200, lambda: table_resto_round(), 0.36),
}

if __name__ == "__main__":
    wanted = args() or list(JOBS)
    for k in wanted:
        w, h, b, z = JOBS[k]
        common.SMOOTH = True
        sprite(k, w, h, b, target=(0, 0, z), elevation=42)
