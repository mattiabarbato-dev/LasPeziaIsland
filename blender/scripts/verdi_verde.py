"""verdi_verde.py — verde dei filari di Piazza Verdi (tranche 2, 2026-11-28): aranci amari del settore E.

SM_Verdi_AranciaA / B (2 varianti): arancio amaro potato a palla [F U10, U16; scheda §9: h ~3-3,5 m, frutti], tronco ~1,3 m fino alla
biforcazione, chioma ~3 m di diametro. Stesso metodo degli alberi del molo (morin_molo: tronco e rami a sezione rastremata, chioma a card
masked two-sided con normali verso l'esterno). Materiali: corteccia riusata (M_Albero_Platano_Corteccia, gia' in UEFN) e chioma nuova
M_Verdi_Arancio_Chioma: D ricavata dalla chioma latifoglia del progetto (verde piu' scuro e lucido degli agrumi + frutti arancio stampati (~24 per atlante)
sulle foglie), N e ORM della latifoglia rimpicciolite allo stesso modo. Posizioni: verdi_suolo.aranci_pos() (10 per lato), CSV verdi_buren_posizioni.csv.

    import verdi_verde as vv; importlib.reload(vv)
    vv.make_tex(); vv.build_all()
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import morin_molo as mm
import morin_pav_kit as pk
import morin_texphoto as tp

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
MOLO = PROJ + "/blender/textures/molo"
TEXDIR = PROJ + "/blender/textures/piazza_verdi"
COLL = "VERDI_Buren"

ARANCI = {
    # nome: (seme, raggi chioma (x, y, z), quota centro chioma, altezza della biforcazione, n rami)
    "SM_Verdi_AranciaA": (41, (1.30, 1.25, 1.10), 2.10, 1.20, 3),
    "SM_Verdi_AranciaB": (57, (1.15, 1.20, 1.00), 1.95, 1.05, 3),
}


def _shrink(src):
    """Foglie degli agrumi piu' piccole: ogni quadrante (un ciuffo dell'atlante) ridotto a un terzo e ripetuto 3 x 3 nel quadrante."""
    Hs, Ws = src.shape[:2]
    q = np.empty_like(src)
    for (y0, x0) in ((0, 0), (0, Ws // 2), (Hs // 2, 0), (Hs // 2, Ws // 2)):
        quad = src[y0:y0 + Hs // 2, x0:x0 + Ws // 2]
        small = tp.resize(quad, Ws // 6, Hs // 6)
        q[y0:y0 + Hs // 2, x0:x0 + Ws // 2] = tp.resize(np.tile(small, (3, 3, 1)), Ws // 2, Hs // 2)
    return q


def make_tex():
    """T_Verdi_Arancio_Chioma_D (PNG con alpha): chioma latifoglia ritinta verde scuro agrumi + ~24 frutti Ø ~6-7 cm sulle foglie."""
    src = _shrink(tp.load(MOLO + "/T_Albero_Latifoglia_Chioma_D.png"))
    # N e ORM con lo stesso rimpicciolimento (altrimenti la normal map ridisegna le foglie grandi)
    tp.save(_shrink(tp.load(MOLO + "/T_Albero_Latifoglia_Chioma_N.png")), TEXDIR + "/T_Verdi_Arancio_Chioma_N.png")
    tp.save(_shrink(tp.load(MOLO + "/T_Albero_Latifoglia_Chioma_ORM.png")), TEXDIR + "/T_Verdi_Arancio_Chioma_ORM.png")
    rgb, a = src[..., :3], src[..., 3]
    lum = rgb.mean(axis=2, keepdims=True)
    tgt = np.asarray((46, 78, 38), np.float32) / 255.0
    D = np.clip(tgt[None, None, :] * (lum / max(1e-3, float(lum[a > 0.5].mean()))) ** 0.9, 0, 1)
    H, W = a.shape
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = 0
    tries = 0
    out = D.copy()
    alpha = a.copy()
    while n < 24 and tries < 20000:
        tries += 1
        cx, cy = rng.uniform(8, W - 8), rng.uniform(8, H - 8)
        if a[int(cy), int(cx)] < 0.6:
            continue
        r = rng.uniform(20.0, 26.0) * W / 2048     # frutto Ø ~6-7 cm su una card da ~1,1 m (quadrante di 1024 px)
        x0, x1, y0, y1 = int(cx - r - 2), int(cx + r + 3), int(cy - r - 2), int(cy + r + 3)
        d = np.sqrt((xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2) / r
        m = np.clip((1.0 - d) * 4, 0, 1)
        shade = np.clip(1.15 - 0.55 * ((xx[y0:y1, x0:x1] - cx + r * 0.35) ** 2 + (yy[y0:y1, x0:x1] - cy + r * 0.35) ** 2) ** 0.5 / r, 0.55, 1.1)
        col = np.asarray((232, 112, 12), np.float32) / 255.0
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m[..., None]) + (col[None, None, :] * shade[..., None]) * m[..., None]
        alpha[y0:y1, x0:x1] = np.maximum(alpha[y0:y1, x0:x1], m)
        n += 1
    tp.save(np.dstack([out, alpha]), TEXDIR + "/T_Verdi_Arancio_Chioma_D.png")
    return n


def build_materials():
    if "M_Albero_Platano_Corteccia" not in bpy.data.materials:
        t = MOLO + "/T_Albero_Platano_Corteccia"
        pk._pbr_material("M_Albero_Platano_Corteccia", t + "_D.png", t + "_N.png", t + "_ORM.png")
    pk._pbr_material("M_Verdi_Arancio_Chioma", TEXDIR + "/T_Verdi_Arancio_Chioma_D.png", TEXDIR + "/T_Verdi_Arancio_Chioma_N.png",
                     TEXDIR + "/T_Verdi_Arancio_Chioma_ORM.png", alpha=True)


def build_arancio(name, lod=0, coll=None):
    coll = coll or bpy.data.collections[COLL]
    seed, cr, cz, hfork, nlimb = ARANCI[name]
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    sides = (8, 6, 4)[lod]
    trunk = mm._curve((0, 0, 0), Vector((0.04, 0.02, 1)), hfork + 0.25, 0.05, 3, rng)
    mm._branch(bm, trunk, 0.085, 0.065, sides, 0)
    centers = []
    top = trunk[-2]
    for i in range(nlimb):
        ang = 2 * math.pi * i / nlimb + rng.uniform(-0.4, 0.4)
        d = Vector((math.cos(ang) * 0.6, math.sin(ang) * 0.6, 1.0))
        limb = mm._curve(top, d, rng.uniform(0.9, 1.2), 0.12, 3, rng)
        if lod < 2:
            mm._branch(bm, limb, 0.05, 0.02, max(sides - 2, 4), 0)
        centers.append((tuple(limb[-1]), 0.75))
    # chioma potata a palla: ciuffi sulla superficie dell'ellissoide (piu' regolare della latifoglia)
    for i in range(34):
        d = Vector(rng.normal(0, 1, 3)).normalized()
        if d.z < -0.7:
            d.z = -0.7
        f, rr = (rng.uniform(0.55, 0.9), rng.uniform(0.6, 0.85)) if i < 26 else (rng.uniform(0.95, 1.05), rng.uniform(0.4, 0.6))
        centers.append(((d.x * cr[0] * f, d.y * cr[1] * f, cz + d.z * cr[2] * f), rr))
    ncard = (900, 420, 130)[lod]
    size = ((0.9, 1.3), (1.1, 1.5), (1.4, 1.9))[lod]
    cards = mm._cards(bm, centers, rng, ncard, size, (0, 0, cz), cr)
    sfx = "" if lod == 0 else f"_LOD{lod}"
    o = mm._finish_tree(name + sfx, bm, cards, ["M_Albero_Platano_Corteccia", "M_Verdi_Arancio_Chioma"], coll)
    if lod == 0:
        for k in range(10):
            u = bpy.data.objects.get(f"UCX_{name}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        pk._ucx(name, [(-0.12, 0.12, -0.12, 0.12, 0.0, hfork)], coll)
    return o


def build_all():
    build_materials()
    coll = bpy.data.collections[COLL]
    res = {}
    for nm in ARANCI:
        for lod in range(3):
            o = build_arancio(nm, lod, coll)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
            o.hide_render = True
            o.hide_set(True)
    return res
