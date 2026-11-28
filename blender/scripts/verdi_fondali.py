"""verdi_fondali.py — fondali prospettici delle vie che sboccano in Piazza Verdi (tranche 1, 2026-11-28).

Stesso metodo di garibaldi_fondali (scheda ref/piazza_verdi.md §13): oltre la fine del suolo giocabile (barriera invisibile a cura di
uefn-builder) ogni via continua con facciate generate (garibaldi_facciate.build_house, stili casuali nella gamma della Spezia), piu'
semplici con la distanza, fino a una casa trasversale che chiude la vista. Le facciate laterali partono dove finiscono le catene reali di
verdi_dati.CHAINS (o il Palazzo delle Poste), cosi' non restano buchi. Elementi riconoscibili [F/S]:
  Chiodo   (tranche 2, CORRETTO) niente arco in asse: la via scende libera verso il mare (case di testata ribassate di 6 m) e in fondo
           sale la collina grande (Monte Parodi/Biassa, DEM) [F C1, U13, U14]; il grande arco e' sulla facciata L (verdi_facciate)
  Veneto   la collina boscosa in fondo (sagoma) [F C1, C4]
  Micca    l'obelisco OSM a (35,0; -47,9) [V OSM, forma S]
  Torretto la Scalinata Fillia in salita verso Via XX Settembre [V OSM steps, misure S]

Asset SM_Verdi_Fondale_<Via> (+ _LOD1, _LOD2), origine (0,0,0) della terna locale. UCX: box dietro le facciate laterali.

    import verdi_fondali as vfo; importlib.reload(vfo); vfo.build_all()
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import garibaldi_fondali as gfo
import morin_pav_kit as pk
import verdi_suolo as vs

COLL = "VERDI_Fondali"

# mouth: punto sull'asse dove finisce il suolo giocabile; d: direzione verso l'esterno; L: lunghezza fino alla casa di testata;
# sides: inizio delle facciate laterali (fine delle catene reali) o None; w: luce fra le facciate; floor: asfalto/cubetti/lastre
VIE = {
    "Chiodo": dict(mouth=(-135.0, -2.0), d=(-1, 0), L=62.0, sides=[(-135.0, 8.0), (-135.0, -12.3)], w=20.1, floor="asfalto",
                   carr=12.7, seed=11, extra="discesa"),
    "Veneto": dict(mouth=(140.0, -2.0), d=(1, 0), L=70.0, sides=[(140.0, -12.0), (138.0, 8.1)], w=20.0, floor="asfalto",
                   carr=13.2, seed=12, extra="collina"),
    "TommaseoS": dict(mouth=(-101.25, -40.0), d=(0, -1), L=38.0, sides=[(-95.6, -37.8), (-108.2, -40.0)], w=11.3,
                      floor="asfalto", carr=6.5, seed=13),
    "TommaseoN": dict(mouth=(-101.25, 44.0), d=(0, 1), L=34.0, sides=[(-95.6, 42.0), (-106.9, 33.6)], w=11.3,
                      floor="asfalto", carr=6.5, seed=14),
    "XXSettembreS": dict(mouth=(104.1, -48.0), d=(0, -1), L=40.0, sides=[(94.7, -49.3), (113.5, -40.0)], w=18.8,
                         floor="asfalto", carr=12.0, seed=15),
    "XXSettembreN": dict(mouth=(104.1, 42.0), d=(0, 1), L=36.0, sides=[(94.3, 40.0), (113.2, 33.4)], w=18.8,
                         floor="asfalto", carr=12.0, seed=16),
    "Azeglio": dict(mouth=(-39.55, -38.4), d=(0, -1), L=40.0, sides=[(-45.6, -37.4), (-33.5, -38.0)], w=12.1,
                    floor="asfalto", carr=6.0, seed=17),
    "Micca": dict(mouth=(36.05, -38.4), d=(0, -1), L=34.0, sides=[(30.3, -38.0), (41.75, -38.0)], w=11.3, floor="asfalto",
                  carr=6.0, seed=18, extra="obelisco"),
    "Torretto": dict(mouth=(-37.9, 35.0), d=(0, 1), L=32.0, sides=[(-45.9, 32.0), None], w=15.8, floor="cubetti", seed=19,
                     extra="fillia"),
    "Colli": dict(mouth=(36.0, 35.0), d=(0, 1), L=34.0, sides=[None, (42.05, 35.0)], w=12.1, floor="asfalto", carr=7.0, seed=20),
}


def _v(p):
    return Vector((p[0], p[1], 0))


def _floor(B, v, a0, a1):
    m, d = _v(v["mouth"]), _v(v["d"]).normalized()
    pl = Vector((-d.y, d.x, 0))
    hw = v["w"] / 2 + 1.0
    if v["floor"] == "cubetti":
        gfo._strip(B, m, d, pl, a0, a1, -hw, hw, -0.005, "M_Garibaldi_Cubetti")
        return
    cw = v["carr"] / 2
    gfo._strip(B, m, d, pl, a0, a1, -cw, cw, -0.005, "M_Garibaldi_Asfalto")
    gfo._strip(B, m, d, pl, a0, a1, cw, hw, 0.115, "M_Verdi_Marciapiede")
    gfo._strip(B, m, d, pl, a0, a1, -hw, -cw, 0.115, "M_Verdi_Marciapiede")
    gfo._kerb(B, m, d, pl, a0, a1, cw, -0.005, 1)
    gfo._kerb(B, m, d, pl, a0, a1, -cw, -0.005, -1)


def _arco(B, c, n, t, lod):
    """Grande arco del portico in asse a Via Chiodo [F C4]: foro scuro ad arco 6 x 9 m con ghiera in pietra davanti alla casa di testata."""
    w, h = 6.0, 9.0
    r = w / 2
    zs = h - r
    ns = 12 if lod == 0 else 8
    pts = [(-r, 0.0), (r, 0.0)] + [(r * math.cos(math.pi * k / ns), zs + r * math.sin(math.pi * k / ns)) for k in range(1, ns)]
    up = Vector((0, 0, 1))
    P = lambda x, z, dd: c + t * x + n * dd + up * z
    B.face([P(x, z, 0.06) for x, z in pts], gf.sw_uvs("ombra", len(pts)) if False else [gf.sw_uv("vetro", k) for k in range(len(pts))],
           "M_Garibaldi_Dettagli", want=n)
    # ghiera (bugnato) attorno all'arco
    for k in range(ns):
        a0, a1 = math.pi * k / ns, math.pi * (k + 1) / ns
        q = [P(r * math.cos(a0), zs + r * math.sin(a0), 0.10), P(r * math.cos(a1), zs + r * math.sin(a1), 0.10),
             P((r + 0.7) * math.cos(a1), zs + (r + 0.7) * math.sin(a1), 0.10), P((r + 0.7) * math.cos(a0), zs + (r + 0.7) * math.sin(a0), 0.10)]
        B.face(q, gf.sw_uvs("pietra", 4), "M_Garibaldi_Dettagli", want=n)
    for s in (-1, 1):
        q = [P(s * r, 0, 0.10), P(s * (r + 0.7), 0, 0.10), P(s * (r + 0.7), zs, 0.10), P(s * r, zs, 0.10)]
        B.face(q, gf.sw_uvs("pietra", 4), "M_Garibaldi_Dettagli", want=n)


def _collina(B, base, d, pl, lod):
    """Sagoma della collina boscosa in fondo a Via Vittorio Veneto [F C1, C4]: profilo a 140 m dalla testata, alto ~95 m (S)."""
    ns = 16 if lod == 0 else 8
    half = 260.0
    prof = []
    for k in range(ns + 1):
        f = k / ns
        l = -half + 2 * half * f
        hgt = 95.0 * (1 - (2 * f - 1) ** 2) ** 0.7 + 12 * math.sin(f * 9.0)
        prof.append((l, max(8.0, hgt)))
    up = Vector((0, 0, 1))
    for k in range(ns):
        (la, ha), (lb, hb) = prof[k], prof[k + 1]
        q = [base + pl * la, base + pl * lb, base + pl * lb + up * hb, base + pl * la + up * ha]
        B.face(q, [gf.sw_uv("tenda_verde", i) for i in range(4)], "M_Garibaldi_Dettagli", want=-d)


def _obelisco(B, c, lod):
    """Obelisco di Via P. Micca [V OSM posizione; forma e misure S]: basamento 1,8 m, fusto rastremato 9 m, cuspide."""
    TR = "M_Verdi_Travertino"
    vs.box(B, c.x - 1.0, c.x + 1.0, c.y - 1.0, c.y + 1.0, 0.0, 1.8, TR, faces="tfklr")
    z0, z1 = 1.8, 10.8
    r0, r1 = 0.55, 0.38
    up = Vector((0, 0, 1))
    cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        a, b = cs[i], cs[(i + 1) % 4]
        q = [c + Vector((a[0] * r0, a[1] * r0, z0)), c + Vector((b[0] * r0, b[1] * r0, z0)),
             c + Vector((b[0] * r1, b[1] * r1, z1)), c + Vector((a[0] * r1, a[1] * r1, z1))]
        nrm = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.05))
        B.face(q, [(0, 0), (0.5, 0), (0.5, 4.5), (0, 4.5)], TR, want=nrm)
        B.face([c + Vector((a[0] * r1, a[1] * r1, z1)), c + Vector((b[0] * r1, b[1] * r1, z1)), c + Vector((0, 0, z1 + 0.9))],
               [(0, 0), (0.4, 0), (0.2, 0.4)], TR, want=nrm + up)


def _fillia(B, lod):
    """Scalinata Fillia [V OSM steps 1270911799: da (-39; 30) a (-32; 56)]: rampa di gradini larga 4 m che sale verso NW fino a +6 m [S],
    con muri laterali in mattoni; in cima la casa di testata e' rialzata."""
    TR = "M_Verdi_Travertino"
    x0, x1 = -40.0, -36.0
    y0, y1, ztop = 36.0, 58.0, 6.0
    n = 36 if lod < 2 else 12
    st = (y1 - y0) / n
    up = Vector((0, 0, 1))
    for k in range(n):
        ya = y0 + k * st
        z = (k + 1) * ztop / n
        q = [(x0, ya, z), (x1, ya, z), (x1, ya + st, z), (x0, ya + st, z)]
        B.face(q, [(p[0] / 2, p[1] / 2) for p in q], TR, want=up)
        q = [(x0, ya, z - ztop / n), (x1, ya, z - ztop / n), (x1, ya, z), (x0, ya, z)]
        B.face(q, [(p[0] / 2, p[2] / 2) for p in q], TR, want=(0, -1, 0))
    for xs, wv in ((x0 - 0.4, (-1, 0, 0)), (x1 + 0.4, (1, 0, 0))):
        for xx, ww in ((xs, wv),):
            q = [(xx, y0, 0.0), (xx, y1, 0.0), (xx, y1, ztop + 1.0), (xx, y0, 1.0)]
            B.face(q, [(p[1] / 2, p[2] / 2) for p in q], "M_Verdi_Mattoni", want=ww)
        q = [(min(xs, x0 if xs < x0 else x1), y0, 1.0), (max(xs, x0 if xs < x0 else x1), y0, 1.0),
             (max(xs, x0 if xs < x0 else x1), y1, ztop + 1.0), (min(xs, x0 if xs < x0 else x1), y1, ztop + 1.0)]
        B.face(q, [(p[0] / 2, p[1] / 2) for p in q], TR, want=up)
    # ripiano in cima e terrapieno della collina del Torretto (muro di sostegno in mattoni verso la via)
    q = [(-46.0, y1, ztop), (-30.0, y1, ztop), (-30.0, y1 + 8, ztop), (-46.0, y1 + 8, ztop)]
    B.face(q, [(p[0] / 4, p[1] / 4) for p in q], "M_Verdi_Marciapiede", want=up)
    q = [(-36.0 + 0.4, 36.0, 0.0), (-30.0, 36.0, 0.0), (-30.0, 36.0, ztop), (-36.0 + 0.4, 36.0, ztop)]
    B.face(q, [(p[0] / 2, p[2] / 2) for p in q], "M_Verdi_Mattoni", want=(0, -1, 0))
    q = [(-36.0 + 0.4, 36.0, ztop), (-30.0, 36.0, ztop), (-30.0, y1, ztop), (-36.0 + 0.4, y1, ztop)]
    B.face(q, [(p[0] / 4, p[1] / 4) for p in q], "M_Verdi_Marciapiede", want=up)


def build_fondale(name, lod=0, coll=None):
    coll = coll or gf._coll(COLL)
    v = VIE[name]
    B = gf.Builder()
    m, d = _v(v["mouth"]), _v(v["d"]).normalized()
    pl = Vector((-d.y, d.x, 0))
    ucx = []
    for si, st0 in enumerate(v["sides"]):
        if st0 is None:
            continue
        pts, flipped, a0 = gfo._side_chain(v, st0, v["L"])
        ch = gf.Chain(pts)
        length = ch.cum[-1]
        hs = gfo._houses(length, random.Random(v["seed"] * 101 + si), "start", si * 50 + v["seed"] * 7)
        for (s0, s1, st) in hs:
            near = (a0 + (length - s1 if flipped else s0))
            hl = (1 if near < 14 else 2) if lod == 0 else (2 if lod == 1 else 3)
            gf.build_house(B, ch, s0, s1, st, hl)
        a, t, n, L = ch.edge(0)
        mm = Matrix.Identity(4)
        y = -n
        mm.col[0] = (t.x, t.y, 0, 0)
        mm.col[1] = (y.x, y.y, 0, 0)
        mm.col[3] = (a.x, a.y, 0, 1)
        ucx.append((0.0, L, 0.0, 1.0, 0.0, 20.0, mm))
    # casa trasversale di testata
    zoff = {"fillia": 6.0, "discesa": -6.0}.get(v.get("extra"), 0.0)
    pa = m + d * v["L"] + pl * (v["w"] / 2 + 3.0)
    pb = m + d * v["L"] - pl * (v["w"] / 2 + 3.0)
    t = (pb - pa).normalized()
    n = Vector((t.y, -t.x, 0))
    if n.dot(-d) < 0:
        pa, pb = pb, pa
    ch = gf.Chain([(pa.x, pa.y), (pb.x, pb.y)])
    B2 = gf.Builder() if zoff else B
    for (s0, s1, st) in gfo._houses(ch.cum[-1], random.Random(v["seed"] * 7 + 3), "start", 90 + v["seed"]):
        gf.build_house(B2, ch, s0, s1, st, 2 if lod < 2 else 3)
    if zoff:
        import bmesh
        bmesh.ops.translate(B2.bm, verts=B2.bm.verts[:], vec=(0, 0, zoff))
        _merge(B, B2)
    a_end = v["L"] + 0.5
    _floor(B, v, -1.0, a_end if v.get("extra") != "fillia" else 2.0)
    ex = v.get("extra")
    if ex == "discesa":
        # tranche 2: _arco() non piu' usato (l'arco non e' in asse a Via Chiodo, U13)
        # v2: terreno reale dal DEM dietro la casa dell'arco (Monte Parodi / Biassa, 8-10 gradi dalla piazza: la "collina" di C1 e C4)
        _terreno_veneto(B, lod, sign=-1.0, rows0=CHI_ROWS)
    elif ex == "collina":
        _collina(B, m + d * (v["L"] + 150.0), d, pl, lod)
    elif ex == "obelisco":
        _obelisco(B, Vector((35.0, -47.9, 0.0)), lod)
    elif ex == "fillia":
        _fillia(B, lod)
        # via del Torretto fino ai piedi della scalinata (cubetti) a lato
        vs.rect(B, -45.9, -40.4, 35.0, 58.0, -0.005, "M_Garibaldi_Cubetti", lod)
    oname = f"SM_Verdi_Fondale_{name}" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(oname, coll)
    fm = {i for i, mm in enumerate(o.data.materials) if mm and mm.name.startswith("M_Fondale_Colline")}
    if fm:
        for pgn in o.data.polygons:
            if pgn.material_index in fm:
                pgn.use_smooth = True
        o.data.update()
    if lod == 0:
        for k in range(30):
            u = bpy.data.objects.get(f"UCX_{oname}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        if ex == "fillia":
            ucx.append((-40.4, -35.6, 36.0, 58.0, -0.5, 1.0))
        pk._ucx(oname, ucx, coll)
        if ex == "fillia":
            pk._ucx_hull(oname, len(ucx), [(-40.0, 36.0, 0.0), (-36.0, 36.0, 0.0), (-40.0, 58.0, 6.0), (-36.0, 58.0, 6.0),
                                           (-40.0, 58.0, 0.0), (-36.0, 58.0, 0.0)], coll)
    return o


def _merge(B, B2):
    """Copia le facce di B2 in B (con materiali e UV)."""
    uv2 = B2.uv
    for f in B2.bm.faces:
        pts = [v.co.copy() for v in f.verts]
        uvs = [tuple(lp[uv2].uv) for lp in f.loops]
        B.face(pts, uvs, B2.mats[f.material_index])
    B2.bm.free()


def build_all(lods=(0, 1, 2), only=None):
    res = {}
    for nm in VIE:
        if only and nm not in only:
            continue
        for lod in lods:
            o = build_veneto(lod) if nm == "Veneto" else build_fondale(nm, lod)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    if not only or "RetroPoste" in only:
        for lod in lods:
            o = build_retro_poste(lod)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    return res


# ---------------------------------------------------------------------------------------------------------------
# seconda linea sopra le Poste (scheda §4: "visibili sopra le Poste"): impronte OSM semplificate, gronde NC5 [V], identificazione
# del Grattacielo Bibbiani [S]. Il suolo dietro le Poste sale (collina del Torretto): basi a Z 0 nascoste dalle Poste.
RETRO = {
    "Bibbiani": dict(pts=[(1.9, 73.3), (10.0, 66.1), (16.2, 72.1), (22.4, 74.7), (22.6, 82.4), (16.0, 87.9)], top=43.03 - 2.0,
                     col="Avorio", nf=11, shutter="Grigia", seed=31),
    "Retro_205838135": dict(pts=[(-0.8, 70.6), (7.0, 63.2), (10.0, 66.1), (1.9, 73.3)], top=34.91 - 2.0, col="Paglierino", nf=8,
                            shutter="Verde", seed=32),
    "Retro_205836698": dict(pts=[(19.4, 56.8), (29.9, 57.1), (30.0, 86.1), (22.6, 82.4), (22.4, 74.7), (19.5, 72.1)],
                            top=34.9 - 2.0, col="Giallo", nf=8, shutter="Verde", seed=33),
}


def _ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


def build_retro_poste(lod=0, coll=None):
    coll = coll or gf._coll(COLL)
    B = gf.Builder()
    ucx = []
    for nm, r in RETRO.items():
        pts = _ccw(r["pts"])
        ch = gf.Chain(pts + [pts[0]])
        PT = 5.0
        H = r["top"] + 0.62
        st = gf.S(col=r["col"], H=H, PT=PT, nf=r["nf"], bay=3.3, shutter=r["shutter"], frame="stucco",
                  balc={f: "ferro_c" for f in range(2, r["nf"], 2)}, pt_cells=("vetrina", "portoncino"), seed=r["seed"])
        if lod < 2:
            gf.build_house(B, ch, 0.0, ch.cum[-1], st, 2 if lod == 0 else 3)
        else:
            # LOD2: solo volume (muri pieni nel colore dell'intonaco e cornicione piatto), senza finestre
            for i in range(len(ch.p) - 1):
                gf.quad_wall(B, ch.edge(i), ch.cum[i], 0.0, ch.edge(i)[3], 0.0, H, gf.wall_mat(st))
        # copertura piana (terrazzo) sopra il cornicione
        q = [(x, y, H) for (x, y) in pts]
        B.face(q, [(x / 4, y / 4) for (x, y) in pts], "M_Verdi_Marciapiede", want=(0, 0, 1))
    oname = "SM_Verdi_Fondale_RetroPoste" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(oname, coll)
    if lod == 0:
        for k in range(10):
            u = bpy.data.objects.get(f"UCX_{oname}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        pk._ucx(oname, [(-1.0, 30.0, 57.5, 88.0, 0.0, 42.0)], coll)
    return o


# ---------------------------------------------------------------------------------------------------------------
# v2 (2026-11-28, ritocco richiesto dall'utente): fondo di Via Vittorio Veneto con il TERRENO REALE dal DEM.
# Copernicus DEM GLO-30 (ref/dem/morin_local_30m.npy, terna di progetto). Piazza Verdi reale = (416,0; 302,5) di progetto (scheda §1):
# locale Verdi = progetto - (416,0; 302,5), Z = quota - 2,00. Dal centro della piazza, lungo +X, la cresta e' a 4,2-4,7 km, 200-350 m
# s.l.m., 2,5-4,5 gradi sopra l'orizzonte (calcolo sul DSM): per vederla come in C1 la via prosegue fino a X 390 (case semplici) e
# chiude con una fila bassa (14 m); il terreno parte da X 420. Colori: texture dipinte del fondale dell'isola (CORINE + case,
# T_Fondale_Colline_N/NE_D) con le stesse UV polari di morin_fondale: in UEFN si riusano i materiali M_Fondale_Colline_N/NE esistenti.
# ---------------------------------------------------------------------------------------------------------------
VERDI_PROJ = (416.0, 302.5)
VEN_EXT = 390.0                 # X locale della fila di chiusura
VEN_ROWS = [420, 600, 850, 1200, 1700, 2300, 2900, 3300, 3600, 3850, 4050, 4250, 4450, 4700, 5000, 5400, 5900]
VEN_HALF_DEG = 20.0
CHI_ROWS = [230, 400, 650, 1000, 1400, 1800, 2200, 2500, 2800, 3050, 3300, 3550, 3800, 4100, 4500, 5000, 5800]


def _fondale_material(sector):
    import morin_fondale as mf
    name = f"M_Fondale_Colline_{mf.SECTOR_NAMES[sector]}"
    m = bpy.data.materials.get(name)
    if m is None:
        img = bpy.data.images.load(f"{mf.TEXDIR}/T_Fondale_Colline_{mf.SECTOR_NAMES[sector]}_D.png", check_existing=True)
        m = mf._material(name, img)
    return name


def _terreno_veneto(B, lod, sign=1.0, rows0=None):
    import numpy as np
    import morin_fondale as mf
    h = np.load(mf.DEM + "/morin_local_30m.npy").astype(np.float64)
    R = rows0 or VEN_ROWS
    rows = R if lod == 0 else (R[::2] + [R[-1]] if lod == 1 else [R[0]] + R[2::4] + [R[-1]])
    rows = sorted(set(rows))
    ncol = 21 if lod == 0 else (13 if lod == 1 else 9)
    angs = [math.radians(-VEN_HALF_DEG + 2 * VEN_HALF_DEG * k / (ncol - 1)) for k in range(ncol)]
    G = []
    for d in rows:
        row = []
        for a in angs:
            x, y = sign * d * math.cos(a), d * math.sin(a)
            px, py = x + VERDI_PROJ[0], y + VERDI_PROJ[1]
            z = float(mf.sample_bilinear(h, px, py)) - 2.0
            row.append((x, y, max(z, -1.0), px, py))
        G.append(row)
    sx, sy = mf.P["spawn"]
    for i in range(len(rows) - 1):
        for j in range(ncol - 1):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]
            cx = sum(p[3] for p in q) / 4
            cy = sum(p[4] for p in q) / 4
            az = float(mf.xy_to_az(np.array([cx - sx]), np.array([cy - sy]))[0])
            sec = int(((az - mf.P["sector_offset"]) % 360.0) // (360.0 / mf.P["n_sectors"]))
            u, v = mf.uv_polar(np.array([p[3] for p in q]), np.array([p[4] for p in q]), sec)
            B.face([(p[0], p[1], p[2]) for p in q], list(zip(u.tolist(), v.tolist())), _fondale_material(sec),
                   want=(-sign, 0, 0.5))


def build_veneto(lod=0, coll=None):
    coll = coll or gf._coll(COLL)
    v = VIE["Veneto"]
    B = gf.Builder()
    m, d = _v(v["mouth"]), _v(v["d"]).normalized()
    pl = Vector((-d.y, d.x, 0))
    L_end = VEN_EXT - v["mouth"][0]          # 250 m dallo sbocco
    ucx = []
    for si, st0 in enumerate(v["sides"]):
        pts, flipped, a0 = gfo._side_chain(v, st0, L_end)
        ch = gf.Chain(pts)
        length = ch.cum[-1]
        rng = random.Random(v["seed"] * 101 + si)
        s = 0.0
        k = 0
        while s < length - 0.5:
            near = a0 + (length - s if flipped else s)
            far = (length - s) if flipped else s
            Lh = rng.uniform(9.0, 15.0) if far < 70 else rng.uniform(30.0, 45.0)
            if length - (s + Lh) < 5.0:
                Lh = length - s
            st = gfo._style(rng, si * 50 + v["seed"] * 7 + k)
            if far < 70:
                hl = (1 if far < 14 else 2) if lod == 0 else (2 if lod == 1 else 3)
            else:
                st["bay"] = 6.0
                hl = 3
            if far >= 70 and lod == 2:
                for (i, sa, sb) in ch.portions(s, s + Lh):
                    gf.quad_wall(B, ch.edge(i), ch.cum[i], sa, sb, 0.0, st["H"], gf.wall_mat(st))
            else:
                gf.build_house(B, ch, s, s + Lh, st, hl)
            s += Lh
            k += 1
        a, t, n, L = ch.edge(0)
        mm = Matrix.Identity(4)
        y = -n
        mm.col[0] = (t.x, t.y, 0, 0)
        mm.col[1] = (y.x, y.y, 0, 0)
        mm.col[3] = (a.x, a.y, 0, 1)
        ucx.append((0.0, min(L, 70.0), 0.0, 1.0, 0.0, 20.0, mm))
    # fila di chiusura bassa (4 piani, 14 m): la collina reale resta visibile sopra (scheda C1)
    pa = m + d * L_end + pl * (v["w"] / 2 + 3.0)
    pb = m + d * L_end - pl * (v["w"] / 2 + 3.0)
    t = (pb - pa).normalized()
    if Vector((t.y, -t.x, 0)).dot(-d) < 0:
        pa, pb = pb, pa
    ch = gf.Chain([(pa.x, pa.y), (pb.x, pb.y)])
    st = gfo._style(random.Random(77), 3)
    st.update(H=14.6, nf=3, PT=4.4, bay=4.0)
    gf.build_house(B, ch, 0.0, ch.cum[-1], st, 2 if lod < 2 else 3)
    _floor(B, v, -1.0, L_end + 0.5)
    _terreno_veneto(B, lod)
    oname = "SM_Verdi_Fondale_Veneto" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(oname, coll)
    fm = {i for i, mm in enumerate(o.data.materials) if mm and mm.name.startswith("M_Fondale_Colline")}
    for pgn in o.data.polygons:
        if pgn.material_index in fm:
            pgn.use_smooth = True
    o.data.update()
    if lod == 0:
        for k in range(30):
            u = bpy.data.objects.get(f"UCX_{oname}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        pk._ucx(oname, ucx, coll)
    return o
