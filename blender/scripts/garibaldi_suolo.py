"""garibaldi_suolo.py — suolo della Piazza Garibaldi: lastre, disco di cubetti, asfalto, marciapiedi, strisce (2026-11-25).

Scheda ref/piazza_garibaldi.md §6 (pavimentazione), §11 (perimetro). Terna locale (origine centro fontana).
  - lastre di pietra grigia ovunque fino alle linee dei fondali (piano z = 0)
  - disco di cubetti a coda di pavone r = 11 m [V OSM sett r 10 m + S]: la fontana si posera' sopra (ora piano semplice)
  - asfalto (+1 cm) su Via Torino, sui due rami di Viale Garibaldi e su Via Spallanzani; marciapiedi rialzati 12 cm con cordolo
  - strisce pedonali sul ramo nord di Viale Garibaldi [F foto 3]
UCX: un box sotto tutto il suolo (top z = 0) + un box per ogni marciapiede rialzato.

    import garibaldi_suolo as gs; importlib.reload(gs); gs.build_suolo(lod)
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import morin_pav_kit as pk

R_CUBETTI = 11.0
BBOX = (-50.0, 45.0, -82.0, 56.0)

# assi delle vie per il taglio del suolo e i fondali: (punto del fondale, direzione verso l'esterno, semilarghezza del taglio)
# Spallanzani: la scheda §11 da' il fondale in (39,9; 3,1) sull'allineamento sbocco-fondale (az ~37°), ma la via reale corre
# a az ~58° (facciate H e A): uso la direzione delle facciate e un fondale centrato in (38,3; -5,0) [S, deroga annotata].
CUTS = {
    "Prione": ((-11.8, -72.9), (-0.31, -0.95), 18.0),
    "Fiume": ((26.3, 39.8), (0.345, 0.939), 16.0),
    "Torino": ((-9.9, 44.6), (-0.06, 0.998), 16.0),
    "Viale": ((-44.0, -1.4), (-0.998, -0.055), 30.0),
    "Isengard": ((11.0, -48.9), (0.94, -0.34), 14.0),
    "Spallanzani": ((38.3, -5.0), (0.95, -0.31), 20.0),
}


def _n(v):
    l = math.hypot(*v)
    return (v[0] / l, v[1] / l)


def along_rect(p0, d, a0, a1, l0, l1):
    """Quad lungo la via: p0 origine, d direzione, a = ascissa lungo d, l = scostamento laterale (a sinistra di d)."""
    d = _n(d)
    pl = (-d[1], d[0])
    return [(p0[0] + d[0] * a + pl[0] * l, p0[1] + d[1] * a + pl[1] * l) for a, l in ((a0, l0), (a1, l0), (a1, l1), (a0, l1))]


# asfalto e marciapiedi: (origine, direzione, a0, a1, l0, l1)
ASFALTO = {
    "Torino": ((-9.4, 26.9), (-0.06, 0.998), 5.0, 17.8, -3.1, 3.1),
    "VialeN": ((-21.0, 6.8), (-0.998, -0.055), 0.0, 23.3, -3.2, 3.2),
    "VialeS": ((-29.0, -10.2), (-0.998, -0.055), 0.0, 15.3, -2.6, 2.6),
    "Spallanzani": ((22.0, -1.8), (0.95, -0.31), 0.0, 17.0, -5.6, 5.6),
}
MARCIAPIEDI = {
    # Via Torino: lato F (ovest) e lato G (est)
    "Torino_O": ((-9.4, 26.9), (-0.06, 0.998), 5.0, 17.8, 3.1, 6.4),
    "Torino_E": ((-9.4, 26.9), (-0.06, 0.998), 5.0, 17.8, -6.0, -3.1),
    # Viale: marciapiede nord (sotto F), isola centrale fra i rami, marciapiede sud (sotto E)
    "Viale_N": ((-21.0, 6.8), (-0.998, -0.055), 0.0, 23.3, -6.8, -3.2),
    "Viale_Isola": ((-24.0, -1.8), (-0.998, -0.055), 3.0, 20.3, -5.4, 5.4),
    "Viale_S": ((-29.0, -10.2), (-0.998, -0.055), 0.0, 15.3, 2.6, 7.2),
    # Spallanzani
    "Spallanzani_N": ((22.0, -1.8), (0.95, -0.31), 0.0, 17.0, 5.6, 10.5),
    "Spallanzani_S": ((22.0, -1.8), (0.95, -0.31), 2.0, 17.0, -10.5, -5.6),
}
Z_MARC = 0.12


def _clip_backdrops(bm):
    for name, (b, d, hw) in CUTS.items():
        d = _n(d)
        co = Vector((b[0], b[1], 0))
        no = Vector((d[0], d[1], 0))
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-4, plane_co=co, plane_no=no)
        kill = []
        pl = Vector((-d[1], d[0], 0))
        for f in bm.faces:
            c = f.calc_center_median()
            if (c - co).dot(no) > 0.01 and abs((c - co).dot(pl)) < hw:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context="FACES")


def build_suolo(lod=0, coll=None):
    coll = coll or gf._coll("GARIBALDI_Suolo")
    B = gf.Builder()
    bm = B.bm
    x0, x1, y0, y1 = BBOX
    nseg = 64 if lod == 0 else (40 if lod == 1 else 24)
    # lastre: rettangolo con foro circolare (scanfill con buco)
    vr = [bm.verts.new((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    es = [bm.edges.new((vr[i], vr[(i + 1) % 4])) for i in range(4)]
    vc = [bm.verts.new((R_CUBETTI * math.cos(2 * math.pi * k / nseg), R_CUBETTI * math.sin(2 * math.pi * k / nseg), 0))
          for k in range(nseg)]
    ec = [bm.edges.new((vc[k], vc[(k + 1) % nseg])) for k in range(nseg)]
    res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=es + ec)
    faces = [f for f in res["geom"] if isinstance(f, bmesh.types.BMFace)]
    for f in list(faces):
        c = f.calc_center_median()
        if c.length < R_CUBETTI - 0.01:
            bm.faces.remove(f)
    lmi = B.mi("M_Garibaldi_Lastre")
    for f in bm.faces:
        f.material_index = lmi
    # disco di cubetti (ventaglio dal centro)
    cmi = B.mi("M_Garibaldi_Cubetti")
    ctr = bm.verts.new((0, 0, 0))
    for k in range(nseg):
        f = bm.faces.new((ctr, vc[k], vc[(k + 1) % nseg]))
        f.material_index = cmi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    # suddivisione grossolana (evita triangoli lunghissimi: meglio per luce e UV in UE) e taglio ai fondali
    for xc in range(int(x0) + 8, int(x1), 8):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4,
                               plane_co=(xc, 0, 0), plane_no=(1, 0, 0))
    for yc in range(int(y0) + 8, int(y1), 8):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4,
                               plane_co=(0, yc, 0), plane_no=(0, 1, 0))
    _clip_backdrops(bm)
    # UV mondo: lastre tile 4 m, cubetti tile 3,2 m
    for f in bm.faces:
        tile = 3.2 if f.material_index == cmi else 4.0
        for lp in f.loops:
            c = lp.vert.co
            lp[B.uv].uv = (c.x / tile, c.y / tile)
    # asfalto
    for name, (p0, d, a0, a1, l0, l1) in ASFALTO.items():
        q = along_rect(p0, d, a0, a1, l0, l1)
        B.face([(x, y, 0.01) for x, y in q], [(x / 4, y / 4) for x, y in q], "M_Garibaldi_Asfalto", want=(0, 0, 1))
    # marciapiedi rialzati con cordolo in pietra
    for name, (p0, d, a0, a1, l0, l1) in MARCIAPIEDI.items():
        q = along_rect(p0, d, a0, a1, l0, l1)
        B.face([(x, y, Z_MARC) for x, y in q], [(x / 4, y / 4) for x, y in q], "M_Garibaldi_Lastre", want=(0, 0, 1))
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            cx = sum(p[0] for p in q) / 4
            cy = sum(p[1] for p in q) / 4
            w = (mid[0] - cx, mid[1] - cy, 0)
            B.face([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], Z_MARC), (a[0], a[1], Z_MARC)],
                   gf.sw_uvs("pietra", 4), "M_Garibaldi_Dettagli", want=w)
    # strisce pedonali sul ramo nord di Viale Garibaldi [F foto 3] e all'imbocco di Via Torino
    for (p0, d, a_c, l0, l1) in (((-21.0, 6.8), (-0.998, -0.055), 4.0, -3.2, 3.2),
                                 ((-9.4, 26.9), (-0.06, 0.998), 7.5, -3.1, 3.1)):
        dd = _n(d)
        k = 0
        l = l0 + 0.3
        while l + 0.5 <= l1 - 0.2:
            q = along_rect(p0, d, a_c - 1.25, a_c + 1.25, l, l + 0.5)
            B.face([(x, y, 0.016) for x, y in q], gf.sw_uvs("lett_bianca", 4), "M_Garibaldi_Dettagli", want=(0, 0, 1))
            l += 1.0
    name = "SM_Garibaldi_Suolo" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        for k in range(30):
            u = bpy.data.objects.get(f"UCX_{name}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        boxes = [(x0, x1, y0, y1, -1.0, 0.0)]
        for nm, (p0, d, a0, a1, l0, l1) in MARCIAPIEDI.items():
            dd = _n(d)
            m = Matrix.Identity(4)
            m.col[0] = (dd[0], dd[1], 0, 0)
            m.col[1] = (-dd[1], dd[0], 0, 0)
            m.col[3] = (p0[0], p0[1], 0, 1)
            boxes.append((a0, a1, l0, l1, -0.2, Z_MARC, m))
        pk._ucx(name, boxes, coll)
    return o
