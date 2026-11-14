"""Helper bersama untuk semua skrip Blender GEPREK!

Alur: model 3D bergaya -> kamera ortografik miring (sama dengan sudut sprite game)
-> render transparan -> turunkan ke ukuran sprite -> kuantisasi warna + outline
gelap supaya menyatu dengan sprite pixel-art yang sudah ada.

Jalankan lewat:  blender --background --factory-startup --python <skrip>.py
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "renders")
SMOOTH = True
OUTLINE = (0.17, 0.10, 0.07)  # cokelat tua, sama dengan outline sprite aslinya


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    try:
        sc.eevee.taa_render_samples = 32
    except Exception:
        pass
    return sc


def mat(name, color, rough=0.6, metal=0.0, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


def _finish(o, m, bevel, smooth=None):
    if m is not None:
        o.data.materials.append(m)
    if bevel:
        mod = o.modifiers.new("bev", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    o.data.polygons.foreach_set("use_smooth", [SMOOTH if smooth is None else smooth] * len(o.data.polygons))
    return o


def _new(name, bm, loc, rot):
    import bmesh  # noqa: F401  (dipakai pemanggil)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


def box(name, loc, size, m=None, bevel=0.01, rot=(0, 0, 0)):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return _finish(_new(name, bm, loc, rot), m, bevel, smooth=False)


def cyl(name, loc, r, h, m=None, bevel=0.005, rot=(0, 0, 0), verts=32):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=h)
    return _finish(_new(name, bm, loc, rot), m, bevel, smooth=False)


def sphere(name, loc, r, m=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=16)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, m, 0)


def lights(strength=1.7, ambient=0.42, tint=(1.0, 0.95, 0.86)):
    # matahari dari kiri-atas-depan; bayangan jatuh ke kanan-belakang seperti sprite aslinya
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(48), math.radians(8), math.radians(-35)))
    s = bpy.context.active_object
    s.data.energy = strength
    s.data.color = tint
    s.data.angle = math.radians(18)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.92, 0.9, 0.95, 1)
    bg.inputs["Strength"].default_value = ambient


def camera(ortho_scale, target=(0, 0, 0.4), elevation=50.0, dist=20.0):
    el = math.radians(elevation)
    pos = Vector(target) + Vector((0, -math.cos(el), math.sin(el))) * dist
    bpy.ops.object.camera_add(location=pos)
    c = bpy.context.active_object
    c.data.type = "ORTHO"
    c.data.ortho_scale = ortho_scale
    d = Vector(target) - pos
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = c
    return c


def top_camera(ortho_scale, target=(0, 0, 0)):
    bpy.ops.object.camera_add(location=(target[0], target[1], 20), rotation=(0, 0, 0))
    c = bpy.context.active_object
    c.data.type = "ORTHO"
    c.data.ortho_scale = ortho_scale
    bpy.context.scene.camera = c
    return c


def render(path, px_w, px_h):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = px_w, px_h
    sc.render.resolution_percentage = 100
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def load_rgba(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]  # baris atas dulu
    bpy.data.images.remove(img)
    return a


def save_rgba(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("out", w, h, alpha=True)
    img.pixels = arr[::-1].astype(np.float32).ravel().tolist()
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def box_down(a, f):
    h, w = a.shape[:2]
    a = a[: h // f * f, : w // f * f]
    # rata-rata berbobot alpha supaya tepi tidak berhalo
    al = a[..., 3:4]
    prem = a[..., :3] * al
    prem = prem.reshape(h // f, f, w // f, f, 3).mean((1, 3))
    al2 = al.reshape(h // f, f, w // f, f, 1).mean((1, 3))
    rgb = np.where(al2 > 1e-4, prem / np.maximum(al2, 1e-4), 0)
    return np.concatenate([rgb, al2], -1)


def pixelize(a, levels=14, outline=True, alpha_cut=0.5):
    """Kuantisasi warna + alpha keras + outline 1px, supaya selaras dengan sprite pixel-art."""
    a = a.copy()
    solid = a[..., 3] >= alpha_cut
    q = np.round(a[..., :3] * (levels - 1)) / (levels - 1)
    a[..., :3] = np.where(solid[..., None], q, 0)
    a[..., 3] = solid.astype(np.float32)
    if outline:
        m = solid
        p = np.pad(m, 1)
        grow = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        edge = grow & ~m
        a[edge, :3] = OUTLINE
        a[edge, 3] = 1.0
    return a


def grade(a, sat=1.18, contrast=1.08):
    rgb = a[..., :3]
    g = rgb.mean(-1, keepdims=True)
    rgb = np.clip(g + (rgb - g) * sat, 0, 1)
    a[..., :3] = np.clip((rgb - 0.5) * contrast + 0.5, 0, 1)
    return a


def crop_alpha(a, pad=1):
    ys, xs = np.where(a[..., 3] > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    a = a[y0:y1, x0:x1]
    return np.pad(a, ((pad, pad), (pad, pad), (0, 0)))


def sprite(name, px_w, px_h, build, target=(0, 0, 0.4), elevation=45.0, ss=4, levels=16, outline=True):
    """Bangun objek, render pada ss-kali resolusi, turunkan ke px, crop rapat, simpan renders/<name>.png.

    Skala dunia tetap: 128 px = 1 unit (sama dengan PPU game), jadi ukuran model dalam meter
    langsung menentukan ukuran sprite di game.
    """
    reset()
    lights()
    build()
    camera(max(px_w, px_h) / 128.0, target, elevation)
    tmp = os.path.join(OUT, f"_{name}_raw.png")
    render(tmp, px_w * ss, px_h * ss)
    a = box_down(load_rgba(tmp), ss)
    a = grade(a)
    a = pixelize(a, levels, outline)
    a = crop_alpha(a, 0)
    save_rgba(a, os.path.join(OUT, f"{name}.png"))
    save_rgba(np.repeat(np.repeat(a, 4, 0), 4, 1), os.path.join(OUT, "_preview", f"{name}_x4.png"))
    os.remove(tmp)
    print("SPRITE", name, a.shape[1], "x", a.shape[0])


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
