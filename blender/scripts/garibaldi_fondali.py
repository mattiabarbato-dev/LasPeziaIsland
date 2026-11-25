"""garibaldi_fondali.py — fondali prospettici delle 6 vie della Piazza Garibaldi (2026-11-25).

Scheda ref/piazza_garibaldi.md §11: oltre il punto del fondale (barriera invisibile di uefn-builder) le vie continuano come
"facciate a bassa profondita'": case generate con lo stesso generatore delle facciate (garibaldi_facciate.build_house), piu'
semplici con la distanza, fino a una casa trasversale che chiude la vista. Le facciate laterali partono dove finiscono quelle
reali delle catene OSM, cosi' non restano buchi fra la piazza e la barriera.
Via del Prione piu' curata: lastre, luminarie a festone fra le facciate (anche nel tratto giocabile), torre sullo sfondo [F foto 9].

Asset: SM_Garibaldi_Fondale_<Via> (+ _LOD1, _LOD2), origine (0,0,0) della terna locale. UCX: box dietro le facciate laterali
(utili dove la facciata del fondale e' davanti alla barriera) e sotto il suolo della via.

    import garibaldi_fondali as gfo; importlib.reload(gfo); gfo.build_all()
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import garibaldi_tex as gt
import morin_pav_kit as pk

COLL = "GARIBALDI_Fondali"

# via: inizio (sbocco), direzione, lunghezza della via generata, lati (punto d'inizio della facciata laterale), larghezza,
#      pavimento ('lastre' o 'asfalto' con marciapiedi), seed
VIE = {
    "Prione": dict(mouth=(-6.6, -57.0), d=(-0.31, -0.95), L=92.0, sides=[(-17.5, -74.3), (-4.6, -65.6)], w=9.2,
                   floor="lastre", seed=1, cut=(-11.8, -72.9)),
    "Fiume": dict(mouth=(20.4, 26.2), d=(0.345, 0.939), L=62.0, sides=[(20.4, 44.9), (29.1, 33.0)], w=12.1,
                  floor="lastre", seed=2, cut=(26.3, 39.8)),
    "Torino": dict(mouth=(-9.4, 26.9), d=(-0.06, 0.998), L=62.0, sides=[(-15.4, 40.4), (-5.1, 52.3)], w=10.8,
                   floor="asfalto", seed=3, cut=(-9.9, 44.6)),
    "Viale": dict(mouth=(-13.6, -0.5), d=(-0.998, -0.055), L=66.0, sides=[(-46.2, 12.3), (-46.9, -17.0)], w=29.2,
                  floor="viale", seed=4, cut=(-44.0, -1.4)),
    "Isengard": dict(mouth=(2.1, -45.7), d=(0.94, -0.34), L=34.0, sides=[(14.6, -45.8), (16.2, -54.0)], w=7.6,
                     floor="asfalto", seed=5, cut=(11.0, -48.9)),
    "Spallanzani": dict(mouth=(18.3, -1.5), d=(0.95, -0.31), L=58.0, sides=[(40.1, 2.5), (29.1, -11.4)], w=17.5,
                        floor="asfalto", seed=6, cut=(38.3, -5.0)),
}

COLS = ["Giallo", "Ocra", "Arancio", "Rosa", "Pesca", "Avorio", "Bianco", "Grigio", "Paglierino"]
SHUT = ["Verde", "Verde", "Verde", "Marrone", "Grigia", "Arancio"]


def _v(p):
    return Vector((p[0], p[1], 0))


def _style(rng, k):
    nf = rng.choice([4, 4, 5, 5, 6])
    H = 5.0 + nf * rng.uniform(3.05, 3.4) + 0.62
    balc = {}
    for f in range(1, nf + 1):
        r = rng.random()
        if r < 0.35:
            balc[f] = "ferro_c"
        elif r < 0.5:
            balc[f] = "ferro"
    return gf.S(col=rng.choice(COLS), H=H, nf=nf, shutter=rng.choice(SHUT), bay=rng.uniform(3.0, 3.6),
                frame=rng.choice(["stucco", None, "stucco", "plaster"]), balc=balc, glass=0.2, open=0.15,
                pt_cells=rng.choice([("vetrina", "serranda", "portoncino"), ("vetrina", "vetrina", "portoncino"),
                                     ("serranda", "vetrina")]),
                cantonali=None, seed=1000 + k, marcapiani=rng.random() < 0.6)


def _side_chain(v, start, L_end):
    """Catena di una facciata laterale: da start lungo la direzione della via fino all'ascissa L_end (dallo sbocco)."""
    m, d = _v(v["mouth"]), _v(v["d"]).normalized()
    s0 = _v(start)
    a0 = (s0 - m).dot(d)
    p1 = s0 + d * (L_end - a0)
    pts = [s0, p1]
    # la normale della catena (dy, -dx) deve guardare l'asse della via
    t = (p1 - s0).normalized()
    n = Vector((t.y, -t.x, 0))
    axis_pt = m + d * a0
    if n.dot(axis_pt - s0) < 0:
        return [(p1.x, p1.y), (s0.x, s0.y)], True, a0
    return [(s0.x, s0.y), (p1.x, p1.y)], False, a0


def _houses(length, rng, near_first, k0):
    """Case lungo una catena di lunghezza `length`: lista (s0, s1, stile)."""
    out = []
    s = 0.0
    k = k0
    while s < length - 0.5:
        L = rng.uniform(9.0, 15.0)
        if length - (s + L) < 5.0:
            L = length - s
        out.append((s, s + L, _style(rng, k)))
        s += L
        k += 1
    if near_first == "end":
        pass
    return out


def build_fondale(name, lod=0, coll=None):
    coll = coll or gf._coll(COLL)
    v = VIE[name]
    rng = random.Random(v["seed"] * 31 + 7)
    B = gf.Builder()
    m, d = _v(v["mouth"]), _v(v["d"]).normalized()
    pl = Vector((-d.y, d.x, 0))
    cut_a = (_v(v["cut"]) - m).dot(d)
    side_ends = []
    ucx = []
    for si, st0 in enumerate(v["sides"]):
        pts, flipped, a0 = _side_chain(v, st0, v["L"])
        ch = gf.Chain(pts)
        length = ch.cum[-1]
        hs = _houses(length, random.Random(v["seed"] * 101 + si), "start", si * 50)
        for (s0, s1, st) in hs:
            # distanza dallo sbocco della parte piu' vicina della casa
            near = (a0 + (length - s1 if flipped else s0))
            if lod == 0:
                hl = 1 if near < cut_a + 12 else 2
            elif lod == 1:
                hl = 2
            else:
                hl = 3
            gf.build_house(B, ch, s0, s1, st, hl)
        # testate verso l'esterno agli estremi (la casa piu' lontana chiude con un fianco)
        e = ch.edge(0)
        side_ends.append(pts)
        a, t, n, L = e
        mm = Matrix.Identity(4)
        y = -n
        mm.col[0] = (t.x, t.y, 0, 0)
        mm.col[1] = (y.x, y.y, 0, 0)
        mm.col[3] = (a.x, a.y, 0, 1)
        ucx.append((0.0, L, 0.0, 1.0, 0.0, 20.0, mm))
    # casa trasversale che chiude la vista: da un lato all'altro, rivolta verso la piazza
    pa = m + d * v["L"] + pl * (v["w"] / 2 + 3.0)
    pb = m + d * v["L"] - pl * (v["w"] / 2 + 3.0)
    t = (pb - pa).normalized()
    n = Vector((t.y, -t.x, 0))
    if n.dot(-d) < 0:
        pa, pb = pb, pa
    ch = gf.Chain([(pa.x, pa.y), (pb.x, pb.y)])
    rr = random.Random(v["seed"] * 7 + 3)
    hs = _houses(ch.cum[-1], rr, "start", 90)
    for (s0, s1, st) in hs:
        gf.build_house(B, ch, s0, s1, st, 2 if lod < 2 else 3)
    # pavimento della via dal fondale (1 m prima, 5 mm sotto il suolo della piazza) alla casa di testata
    a_start = cut_a - 1.0
    a_end = v["L"] + 0.5
    hw = v["w"] / 2 + 3.0
    z = -0.005
    if v["floor"] == "lastre":
        _strip(B, m, d, pl, a_start, a_end, -hw, hw, z, "M_Garibaldi_Lastre")
    elif v["floor"] == "asfalto":
        cw = v["w"] / 2 - 2.6
        _strip(B, m, d, pl, a_start, a_end, -cw, cw, z, "M_Garibaldi_Asfalto")
        _strip(B, m, d, pl, a_start, a_end, cw, hw, z + 0.12, "M_Garibaldi_Lastre")
        _strip(B, m, d, pl, a_start, a_end, -hw, -cw, z + 0.12, "M_Garibaldi_Lastre")
        _kerb(B, m, d, pl, a_start, a_end, cw, z, 1)
        _kerb(B, m, d, pl, a_start, a_end, -cw, z, -1)
    else:   # viale: due carreggiate ai lati, isola centrale con lastre
        for (l0, l1, mat, zz) in ((-hw, -9.0, "M_Garibaldi_Lastre", 0.12), (-9.0, -3.0, "M_Garibaldi_Asfalto", 0.0),
                                  (-3.0, 7.0, "M_Garibaldi_Lastre", 0.12), (7.0, 12.5, "M_Garibaldi_Asfalto", 0.0),
                                  (12.5, hw + 2, "M_Garibaldi_Lastre", 0.12)):
            _strip(B, m, d, pl, a_start, a_end, l0, l1, z + zz, mat)
        for (lk, sg) in ((-9.0, -1), (-3.0, 1), (7.0, -1), (12.5, 1)):
            _kerb(B, m, d, pl, a_start, a_end, lk, z, sg)
    # luminarie a festone (solo Prione): dallo sbocco alla testata, ogni 5 m
    if name == "Prione" and lod < 2:
        a = 1.5
        k = 0
        while a < v["L"] - 2:
            _festone(B, m, d, pl, a, v["w"] / 2 - 0.1, 6.6 + 0.3 * math.sin(k), 0.7, lod)
            a += 5.0
            k += 1
    if name == "Prione":
        _torre(B, m + d * 118.0 + pl * 9.0, d, pl, lod)
    oname = f"SM_Garibaldi_Fondale_{name}" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(oname, coll)
    if lod == 0:
        for k in range(30):
            u = bpy.data.objects.get(f"UCX_{oname}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        pk._ucx(oname, ucx, coll)
    return o


def _strip(B, m, d, pl, a0, a1, l0, l1, z, mat):
    n = max(1, int((a1 - a0) / 8))
    for k in range(n):
        aa = a0 + (a1 - a0) * k / n
        ab = a0 + (a1 - a0) * (k + 1) / n
        q = [m + d * aa + pl * l0, m + d * ab + pl * l0, m + d * ab + pl * l1, m + d * aa + pl * l1]
        q = [Vector((p.x, p.y, z)) for p in q]
        B.face(q, [(p.x / 4, p.y / 4) for p in q], mat, want=(0, 0, 1))


def _kerb(B, m, d, pl, a0, a1, l, z, sg):
    p0 = m + d * a0 + pl * l
    p1 = m + d * a1 + pl * l
    q = [Vector((p0.x, p0.y, z)), Vector((p1.x, p1.y, z)), Vector((p1.x, p1.y, z + 0.12)), Vector((p0.x, p0.y, z + 0.12))]
    B.face(q, gf.sw_uvs("pietra", 4), "M_Garibaldi_Dettagli", want=-pl * sg)


def _festone(B, m, d, pl, a, half, z, sag, lod):
    """Filo con lampadine a catenaria fra le due facciate (scheda a due facce, riga 'luminarie' dell'atlante Ringhiere)."""
    reg = gt.R_RING["luminarie"]
    nseg = 10 if lod == 0 else 6
    h = 0.09
    up = Vector((0, 0, 1))
    pts = []
    for k in range(nseg + 1):
        f = k / nseg
        l = -half + 2 * half * f
        zz = z - sag * (1 - (2 * f - 1) ** 2)
        p = m + d * a + pl * l
        pts.append(Vector((p.x, p.y, zz)))
    Ltot = 2 * half
    for k in range(nseg):
        p0, p1 = pts[k], pts[k + 1]
        u0 = (Ltot * k / nseg) % 4.0
        u1 = u0 + Ltot / nseg
        if u1 > 4.0:
            u0, u1 = 0.0, Ltot / nseg
        q = [p0 - up * h / 2, p1 - up * h / 2, p1 + up * h / 2, p0 + up * h / 2]
        uvs = [((reg[0] + u0) / 4, (reg[1] + 0.455) / 4), ((reg[0] + u1) / 4, (reg[1] + 0.455) / 4),
               ((reg[0] + u1) / 4, (reg[1] + 0.545) / 4), ((reg[0] + u0) / 4, (reg[1] + 0.545) / 4)]
        B.face(q, uvs, "M_Garibaldi_Ringhiere", want=d)
        B.face(q, uvs, "M_Garibaldi_Ringhiere", want=-d)


def _torre(B, c, d, pl, lod):
    """Torre residenziale sullo sfondo del Prione [F foto 9]: 15 piani, bianco-grigio, logge orizzontali [S misure]."""
    W, D_, nf, fh = 16.0, 12.0, 15, 3.0
    H = 4.0 + nf * fh
    st = gf.S(col="Bianco", H=H + 0.62, PT=4.0, nf=nf, fh=fh, bay=3.2, shutter="Grigia", frame=None, balc={},
              glass=0.4, open=0.0, marcapiani=False, pt_cells=("vetrina",), seed=77)
    # pianta rettangolare: catena chiusa sui 3 lati visibili dalla via (verso la piazza e i fianchi)
    a = c - d * (D_ / 2) - pl * (W / 2)
    b = c - d * (D_ / 2) + pl * (W / 2)
    a2 = a + d * D_
    b2 = b + d * D_
    ch = gf.Chain([(a2.x, a2.y), (a.x, a.y), (b.x, b.y), (b2.x, b2.y)])
    # orientamento: la normale del lato a->b deve guardare verso la piazza (-d)
    e = ch.edge(1)
    if e[2].dot(-d) < 0:
        ch = gf.Chain([(b2.x, b2.y), (b.x, b.y), (a.x, a.y), (a2.x, a2.y)])
    gf.build_house(B, ch, 0.0, ch.cum[-1], st, 3)
    # fasce orizzontali delle logge (balconi continui ogni piano, come nella foto)
    if lod < 2:
        for f in range(1, nf + 1):
            z = 4.0 + (f - 1) * fh
            for i in range(len(ch.p) - 1):
                e = ch.edge(i)
                gf.box_local(B, e, 0.0, e[3], 0.0, 0.9, z - 0.12, z + 0.05, None, faces=("f", "t", "b"), swatch="stucco")
                gf.box_local(B, e, 0.0, e[3], 0.86, 0.9, z + 0.05, z + 1.0, None, faces=("f",), swatch="vetro_cielo")


def build_all(lods=(0, 1, 2)):
    res = {}
    for nm in VIE:
        for lod in lods:
            o = build_fondale(nm, lod)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    return res
