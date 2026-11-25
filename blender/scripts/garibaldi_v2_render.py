"""garibaldi_v2_render.py — render di controllo della Piazza Garibaldi v2 (fontana + arredi), con confronto accanto alle foto.

    import garibaldi_v2_render as gr; importlib.reload(gr); gr.render_all()            # v2
    gr.render_all(ver="v3", only=("fontana_9m", "fronte_A", "arrivo"))                 # v3 (2026-11-25)
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import garibaldi_arredi as ga
import morin_texphoto as tp

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
QA = PROJ + "/docs/qa"
FOTO = PROJ + "/ref/foto/piazza_garibaldi"


def _views(ver="v2"):
    P0, D, N = ga.front((15.22, -6.87), (10.78, -20.61))
    sA = 6.3 if ver == "v2" else 3.9     # v3: inquadratura come oggetti.png (23 a sinistra, palo al centro, 24 a destra)
    a_cam = P0 + D * sA + N * 6.0
    a_tgt = P0 + D * sA
    return [
        ("arrivo", (-2.0, -31.0, 1.75), (0.0, 0.0, 2.2), 26, "piazza_garibaldi_8.png"),
        ("fontana_9m", (1.0, -9.0, 1.65), (0.0, 0.0, 1.5), 22, "piazza-garibaldi-4713.jpg"),
        ("scultura", (-0.8, 6.6, 1.75), (0.0, 0.0, 1.85), 30, "the-modern-abstract-fountain.jpg"),
        ("bordo_uovo", (-8.0, -2.0, 1.6), (0.0, 0.0, 1.3), 30, "piazza-garibaldi-la-spezia.jpg"),
        ("dehors_E", (-1.5, -16.0, 1.7), (-11.5, -24.0, 1.6), 28, "piazza_garibaldi_verso_via_prione.png"),
        ("fronte_A", (a_cam.x, a_cam.y, 1.6), (a_tgt.x, a_tgt.y, 2.2), 24, "oggetti.png"),
    ]


def _aim(cam, loc, tgt, lens):
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens


def _side_by_side(render_png, photo, out_png):
    a = tp.load(render_png)[..., :3]
    b = tp.load(photo)[..., :3]
    h = a.shape[0]
    w = int(b.shape[1] * h / b.shape[0])
    b = tp.resize(b, w, h)
    m = np.concatenate([a, np.ones((h, 12, 3), np.float32), b], 1)
    tp.save(m, out_png)


def render_all(samples=48, res=(1280, 720), only=None, ver="v2"):
    sc = bpy.context.scene
    cam = bpy.data.objects.get("CAM_QA") or bpy.data.objects.new("CAM_QA", bpy.data.cameras.new("CAM_QA"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    for o in bpy.data.objects:
        if o.name.startswith("UCX_") or "_LOD" in o.name or o.name.startswith("REF_"):
            o.hide_render = True
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res[0], res[1], 100
    sc.render.image_settings.file_format = "PNG"
    old_cam = sc.camera
    out = []
    try:
        for name, loc, tgt, lens, ref in _views(ver):
            if only and name not in only:
                continue
            _aim(cam, loc, tgt, lens)
            sc.camera = cam
            fp = f"{QA}/blender_garibaldi_{ver}_{name}.png"
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            out.append(fp)
            if ref:
                cf = f"{QA}/blender_garibaldi_{ver}_{name}_confronto.png"
                _side_by_side(fp, f"{FOTO}/{ref}", cf)
                out.append(cf)
    finally:
        sc.camera = old_cam
    return out
