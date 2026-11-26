"""garibaldi_vie_aperte.py — v4 dei fondali della Piazza Garibaldi: VIE APERTE in prospettiva (2026-11-26).

Richiesta dell'utente dopo la prova in gioco: le uscite della piazza non devono finire a vicolo cieco. Le 6 vie proseguono
con facciate ai due lati (dettaglio decrescente con la distanza) fino a 50-240 m dallo sbocco, seguendo l'andamento REALE
di OSM (asse della via e filo delle facciate ricavati dalle impronte, © OpenStreetMap contributors, ODbL):
- dati: ref/osm/piazza_garibaldi_vie.osm (API OSM, bbox 9.8115,44.1050,9.8222,44.1122) -> ref/piazza_garibaldi/vie_estese_locale.json
  (strade con nome, impronte degli edifici, filari d'alberi in terna locale della piazza);
- filo delle facciate: raggi perpendicolari all'asse ogni 3 m contro le impronte; dove non c'e' edificio (traversa, slargo)
  la catena rientra con un muro di testata e prosegue piu' indietro (si intravede la traversa, non il vuoto);
- in fondo, solo palazzi lontani: curva della via (Prione, Fiume), collina con case ai piedi (Torino, Viale, Fiume),
  la galleria nel colle (Spallanzani), il palazzo oltre l'incrocio con Via Leonardi e il colle dietro (D'Isengard).

Il tratto GIOCABILE resta quello di prima: fino a a_lock (= vecchia lunghezza + 1 m) le facciate laterali stanno sulle stesse
linee del v1 (barriere e pavimenti invisibili di uefn-builder invariati) e le UCX coprono solo quel tratto.
Asset: SM_Garibaldi_Fondale_<Via> (+ _LOD1, _LOD2), stessi nomi, origine (0,0,0) della terna locale.

    import garibaldi_vie_aperte as gva; importlib.reload(gva); gva.build_all()
"""
import json
import math
import random

import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import garibaldi_fondali as gfo
import garibaldi_tex as gt
import morin_pav_kit as pk

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
DATA = PROJ + "/ref/piazza_garibaldi/vie_estese_locale.json"
COLL = gfo.COLL

# osm: punti dell'asse REALE oltre il tratto giocabile (strade OSM con nome, terna locale)
# a_end: fine delle facciate laterali (dallo sbocco); thr: oltre questa distanza dall'asse il raggio "non trova" facciata
# (traversa/slargo) e la catena rientra a gap; cap: chiusura LONTANA; hill: collina (distanza dallo sbocco, larghezza, altezza)
VIE4 = {
    "Prione": dict(osm=[(-41.2, -163.4), (-47.0, -180.3), (-48.3, -183.9), (-49.8, -189.3), (-57.4, -210.9),
                        (-65.1, -232.6), (-70.8, -249.0), (-73.9, -259.3), (-81.5, -281.6)],
                   a_end=226.0, thr=9.0, gap=16.0, floor="lastre", cap=dict(a=229.0, half=14.0), hill=None,
                   torre=dict(a=252.0, lat=11.0), lum_end=150.0),
    "Fiume": dict(osm=[(46.1, 101.3), (46.5, 105.3), (56.6, 164.1), (52.3, 184.9), (49.1, 199.3), (41.5, 237.5),
                       (34.6, 272.0)],
                  a_end=224.0, thr=11.0, gap=18.0, floor="fiume", cap=dict(a=236.0, half=22.0, steps=True),
                  hill=dict(a=258.0, width=170.0, h=78.0, seed=11), torre=dict(a=250.0, lat=-9.0, nf=12)),
    "Torino": dict(osm=[(-15.7, 145.7), (-15.9, 155.8), (-20.9, 274.7), (-22.6, 334.4)],
                   a_end=238.0, thr=10.0, gap=20.0, floor="asfalto", cap=dict(a=258.0, half=26.0, steps=True),
                   hill=dict(a=272.0, width=190.0, h=86.0, seed=12)),
    "Viale": dict(osm=[(-129.4, -5.1), (-170.0, -7.4), (-203.8, -9.3), (-235.2, -10.7), (-283.5, -12.6), (-376.8, -16.5)],
                  a_end=256.0, thr=27.0, gap=30.0, floor="viale", cap=dict(a=276.0, half=34.0, steps=True),
                  hill=dict(a=284.0, width=200.0, h=96.0, seed=13)),
    "Isengard": dict(osm=[(55.0, -65.0)], a_end=49.0, thr=8.0, gap=12.0, floor="asfalto",
                     cap=dict(a=62.0, half=36.0, steps=False, nf=4, hl0=2),
                     leonardi=dict(u=(0.271, 0.963), a=55.5, len=34.0),
                     hill=dict(a=150.0, width=200.0, h=82.0, seed=14)),
    "Spallanzani": dict(osm=[(99.5, -23.6), (109.1, -27.0)], a_end=90.0, thr=14.0, gap=20.0, floor="asfalto", cap=None,
                        hill=dict(a=99.0, width=150.0, h=58.0, seed=15, portal=True)),
}
STEP = 3.0


# ---------------------------------------------------------------------------------------------------------------
# dati OSM
# ---------------------------------------------------------------------------------------------------------------
_EDGES = None


def edges():
    global _EDGES
    if _EDGES is None:
        D = json.load(open(DATA))
        _EDGES = []
        for b in D["bld"]:
            p = b[3]
            for i in range(len(p) - 1):
                _EDGES.append((p[i], p[i + 1]))
    return _EDGES


def ray(o, d, maxd=40.0):
    best = None
    for a, b in edges():
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-9:
            continue
        t = ((a[0] - o[0]) * ey - (a[1] - o[1]) * ex) / den
        u = ((a[0] - o[0]) * d[1] - (a[1] - o[1]) * d[0]) / den
        if 0 <= u <= 1 and 0 < t < maxd and (best is None or t < best):
            best = t
    return best


# ---------------------------------------------------------------------------------------------------------------
# asse della via: tratto v1 rettilineo fino a a_lock, poi i punti OSM
# ---------------------------------------------------------------------------------------------------------------
class Axis:
    def __init__(self, pts):
        self.p = [Vector((x, y, 0)) for x, y in pts]
        self.cum = [0.0]
        for i in range(len(self.p) - 1):
            self.cum.append(self.cum[-1] + (self.p[i + 1] - self.p[i]).length)

    def frame(self, a):
        """punto, tangente, sinistra (pl) all'ascissa a (estrapola oltre gli estremi)."""
        i = 0
        while i < len(self.p) - 2 and a > self.cum[i + 1]:
            i += 1
        t = (self.p[i + 1] - self.p[i]).normalized()
        p = self.p[i] + t * (a - self.cum[i])
        return p, t, Vector((-t.y, t.x, 0))

    def pt(self, a, lat):
        p, t, l = self.frame(a)
        return p + l * lat


def make_axis(name):
    v, w = gfo.VIE[name], VIE4[name]
    m, d = gfo._v(v["mouth"]), gfo._v(v["d"]).normalized()
    a_lock = v["L"] + 1.0
    pts = [(m.x, m.y), ((m + d * a_lock).x, (m + d * a_lock).y)]
    for q in w["osm"]:
        if (gfo._v(q) - m).dot(d) > a_lock + 3.0:
            pts.append(q)
    ax = Axis(pts)
    # prolungo l'ultimo tratto se l'OSM finisce prima delle chiusure
    need = max(w["a_end"], (w["cap"] or {}).get("a", 0), (w["hill"] or {}).get("a", 0)) + 40.0
    if ax.cum[-1] < need:
        p, t, l = ax.frame(ax.cum[-1])
        q = p + t * (need - ax.cum[-1])
        ax = Axis(pts + [(q.x, q.y)])
    return ax, a_lock


def side_lat(name, si):
    """offset laterale (verso pl) della facciata v1 del lato si."""
    v = gfo.VIE[name]
    m, d = gfo._v(v["mouth"]), gfo._v(v["d"]).normalized()
    pl = Vector((-d.y, d.x, 0))
    s = gfo._v(v["sides"][si])
    return (s - m).dot(pl), (s - m).dot(d)


# ---------------------------------------------------------------------------------------------------------------
# catene laterali: (a, lat) -> punti, con rientri dove non ci sono facciate
# ---------------------------------------------------------------------------------------------------------------
def side_profile(name, ax, a_lock, sgn, lat0):
    """Lista di (a, |offset|) dal lock alla fine: segue il filo reale delle facciate; i rientri valgono `gap`."""
    w = VIE4[name]
    samples = []
    a = a_lock + 6.0
    while a <= w["a_end"] + 1e-6:
        p, t, l = ax.frame(a)
        h = ray((p.x, p.y), (l.x * sgn, l.y * sgn))
        if h is None or h > w["thr"]:
            samples.append((a, None))
        else:
            samples.append((a, h))
        a += STEP
    # runs
    runs = []
    for a, h in samples:
        kind = "g" if h is None else "f"
        if runs and runs[-1][0] == kind:
            runs[-1][1].append((a, h))
        else:
            runs.append([kind, [(a, h)]])
    # buchi brevi (< 6 m) -> facciata; facciate brevi (< 6 m) fra due buchi -> buco
    changed = True
    while changed:
        changed = False
        for i, (k, lst) in enumerate(runs):
            span = len(lst) * STEP
            if span < 6.0 and 0 < i < len(runs) - 1:
                nk = "f" if k == "g" else "g"
                runs[i][0] = nk
                if nk == "f":
                    hs = [h for _, h in runs[i - 1][1] if h] + [h for _, h in runs[i + 1][1] if h]
                    hv = sorted(hs)[len(hs) // 2] if hs else abs(lat0)
                    runs[i][1] = [(a, hv) for a, _ in lst]
                changed = True
        # fondo i run adiacenti dello stesso tipo
        merged = []
        for r in runs:
            if merged and merged[-1][0] == r[0]:
                merged[-1][1].extend(r[1])
            else:
                merged.append(r)
        runs = merged
    out = [(a_lock, abs(lat0))]
    prev = abs(lat0)
    for k, lst in runs:
        a0 = lst[0][0] - STEP / 2
        a1 = lst[-1][0] + STEP / 2
        if k == "g":
            off = w["gap"]
            out.append((max(a0, out[-1][0] + 0.5), prev))
            out.append((max(a0, out[-1][0]) + 0.01, off))
            out.append((a1, off))
            prev = off
        else:
            hs = [h for _, h in lst]
            # mediana mobile su 3 e semplificazione: un vertice ogni volta che l'offset cambia > 0,6 m
            sm = []
            for i in range(len(hs)):
                win = sorted(hs[max(0, i - 1):i + 2])
                sm.append(win[len(win) // 2])
            if prev != sm[0] and abs(prev - sm[0]) > 2.5:
                out.append((max(a0, out[-1][0] + 0.5), prev))
                out.append((max(a0, out[-1][0]) + 0.01, sm[0]))
            else:
                out.append((max(a0, out[-1][0] + 0.5), sm[0]))
            last = sm[0]
            for (a, _), h in zip(lst, sm):
                if abs(h - last) > 0.6:
                    out.append((a, h))
                    last = h
            out.append((a1, sm[-1]))
            prev = sm[-1]
    if out[-1][0] < w["a_end"]:
        out.append((w["a_end"], prev))
    # pulizia: ascisse crescenti
    clean = [out[0]]
    for a, o in out[1:]:
        if a <= clean[-1][0] - 1e-6:
            continue
        if abs(a - clean[-1][0]) < 1e-3 and abs(o - clean[-1][1]) < 1e-3:
            continue
        clean.append((a, o))
    return clean


def side_chain_pts(name, ax, a_lock, si):
    """Punti (x, y) e ascisse della catena del lato si: v1 fino al lock, poi il profilo reale. Ordine: normale verso l'asse."""
    lat0, a_start = side_lat(name, si)
    sgn = 1 if lat0 > 0 else -1
    prof = side_profile(name, ax, a_lock, sgn, lat0)
    v = gfo.VIE[name]
    m, d = gfo._v(v["mouth"]), gfo._v(v["d"]).normalized()
    pl = Vector((-d.y, d.x, 0))
    s0 = m + d * a_start + pl * lat0
    pts = [(s0, a_start)]
    for a, o in prof:
        if a <= a_lock + 1e-6:
            q = m + d * a + pl * lat0
        else:
            q = ax.pt(a, sgn * o)
        if (q - pts[-1][0]).length < 0.3:
            continue
        pts.append((q, a))
    # orientamento: catena verso +a: la normale (t.y, -t.x) guarda a destra; per il lato sinistro (sgn>0) va bene
    if sgn < 0:
        pts = pts[::-1]
    return [(p.x, p.y) for p, _ in pts], [a for _, a in pts], sgn, lat0, a_start


# ---------------------------------------------------------------------------------------------------------------
# case
# ---------------------------------------------------------------------------------------------------------------
def build_house_z(B, ch, s0, s1, st, hl, z=0.0):
    n0 = len(B.bm.verts)
    if hl >= 4:
        _plain_house(B, ch, s0, s1, st)
    else:
        gf.build_house(B, ch, s0, s1, st, hl)
    if abs(z) > 1e-6:
        B.bm.verts.ensure_lookup_table()
        for k in range(n0, len(B.bm.verts)):
            B.bm.verts[k].co.z += z


def _plain_house(B, ch, s0, s1, st):
    """LOD2 lontano: muro unico + fascia scura del piano terra + falda (niente finestre)."""
    Hc, fh = gf.house_levels(st)
    for (i, sa, sb) in ch.portions(s0, s1):
        e = ch.edge(i)
        s_off = ch.cum[i]
        gf.quad_wall(B, e, s_off, sa, sb, 0.0, st["PT"], gf.pt_mat(st))
        gf.quad_wall(B, e, s_off, sa, sb, st["PT"], Hc + 0.62, gf.wall_mat(st))


def chain_houses(B, ch, avals, seed, lod, a_lock, cut_a, k0=0, z_of=None, force_hl=None):
    """Case lungo la catena; dettaglio dalla distanza dallo sbocco (ascisse avals dei vertici)."""
    rng = random.Random(seed)
    length = ch.cum[-1]

    def a_at(s):
        for i in range(len(ch.cum) - 1):
            if ch.cum[i] - 1e-6 <= s <= ch.cum[i + 1] + 1e-6:
                f = 0 if ch.cum[i + 1] - ch.cum[i] < 1e-6 else (s - ch.cum[i]) / (ch.cum[i + 1] - ch.cum[i])
                return avals[i] + (avals[i + 1] - avals[i]) * f
        return avals[-1]

    s = 0.0
    k = k0
    while s < length - 0.5:
        L = rng.uniform(9.0, 15.0)
        if length - (s + L) < 5.0:
            L = length - s
        st = gfo._style(rng, k)
        near = min(a_at(s), a_at(s + L))
        if force_hl is not None:
            hl = force_hl
        elif lod == 0:
            hl = 1 if near < cut_a + 12 else (2 if near < a_lock + 25 else 3)
        elif lod == 1:
            hl = 2 if near < cut_a + 12 else (3 if near < a_lock + 25 else 4)
        else:
            hl = 4
        z = z_of(a_at(s + L / 2)) if z_of else 0.0
        build_house_z(B, ch, s, s + L, st, hl, z)
        s += L
        k += 1


def oriented_chain(pts, face):
    """Catena con la normale (t.y, -t.x) rivolta verso `face`."""
    a, b = Vector((*pts[0], 0)), Vector((*pts[1], 0))
    t = (b - a).normalized()
    n = Vector((t.y, -t.x, 0))
    if n.dot(face) < 0:
        pts = pts[::-1]
    return gf.Chain(pts)


# ---------------------------------------------------------------------------------------------------------------
# suolo
# ---------------------------------------------------------------------------------------------------------------
def ribbon(B, ax, a0, a1, l0, l1, z, mat, want=(0, 0, 1)):
    """Striscia lungo l'asse fra le ascisse a0-a1 e gli offset laterali l0-l1 (giunti ai vertici dell'asse)."""
    cuts = [a0] + [c for c in ax.cum if a0 < c < a1] + [a1]
    for aa, ab in zip(cuts[:-1], cuts[1:]):
        q = [ax.pt(aa, l0), ax.pt(ab, l0), ax.pt(ab, l1), ax.pt(aa, l1)]
        q = [Vector((p.x, p.y, z)) for p in q]
        B.face(q, [(p.x / 4, p.y / 4) for p in q], mat, want=want)


def kerb(B, ax, a0, a1, l, z, sg):
    cuts = [a0] + [c for c in ax.cum if a0 < c < a1] + [a1]
    for aa, ab in zip(cuts[:-1], cuts[1:]):
        p0, p1 = ax.pt(aa, l), ax.pt(ab, l)
        _, _, pl = ax.frame((aa + ab) / 2)
        q = [Vector((p0.x, p0.y, z)), Vector((p1.x, p1.y, z)), Vector((p1.x, p1.y, z + 0.12)), Vector((p0.x, p0.y, z + 0.12))]
        B.face(q, gf.sw_uvs("pietra", 4), "M_Garibaldi_Dettagli", want=-pl * sg)


def lanes(kind, hw):
    """(l0, l1, quota, materiale) da sinistra (pl) a destra; hw = semilarghezza totale del suolo."""
    if kind == "lastre":
        return [(-hw, hw, 0.0, "M_Garibaldi_Lastre")]
    if kind in ("asfalto", "fiume"):
        return [(-hw, -3.4, 0.12, "M_Garibaldi_Lastre"), (-3.4, 3.4, 0.0, "M_Garibaldi_Asfalto"),
                (3.4, hw, 0.12, "M_Garibaldi_Lastre")]
    # viale (pl = sud): marciapiede N, carreggiata N, filare, carreggiata centrale, filare, controviale, marciapiede S
    return [(-hw, -12.5, 0.12, "M_Garibaldi_Lastre"), (-12.5, -7.5, 0.0, "M_Garibaldi_Asfalto"),
            (-7.5, -3.5, 0.12, "M_Garibaldi_Lastre"), (-3.5, 3.5, 0.0, "M_Garibaldi_Asfalto"),
            (3.5, 7.5, 0.12, "M_Garibaldi_Lastre"), (7.5, 11.5, 0.0, "M_Garibaldi_Asfalto"),
            (11.5, hw, 0.12, "M_Garibaldi_Lastre")]


def ground(B, name, ax, a_lock, a_far):
    """Suolo: tratto v1 identico (dal fondale v1 al lock), poi la via reale fino a a_far."""
    v = gfo.VIE[name]
    m, d = gfo._v(v["mouth"]), gfo._v(v["d"]).normalized()
    pl = Vector((-d.y, d.x, 0))
    cut_a = (gfo._v(v["cut"]) - m).dot(d)
    a_start = cut_a - 1.0
    z = -0.005
    hw1 = v["w"] / 2 + 3.0
    # --- tratto giocabile: come il v1 (stesse quote: le barriere-pavimento di UEFN sono a Z 0) ---
    a_end1 = a_lock
    if v["floor"] == "lastre":
        gfo._strip(B, m, d, pl, a_start, a_end1, -hw1, hw1, z, "M_Garibaldi_Lastre")
    elif v["floor"] == "asfalto":
        cw = v["w"] / 2 - 2.6
        gfo._strip(B, m, d, pl, a_start, a_end1, -cw, cw, z, "M_Garibaldi_Asfalto")
        gfo._strip(B, m, d, pl, a_start, a_end1, cw, hw1, z + 0.12, "M_Garibaldi_Lastre")
        gfo._strip(B, m, d, pl, a_start, a_end1, -hw1, -cw, z + 0.12, "M_Garibaldi_Lastre")
        gfo._kerb(B, m, d, pl, a_start, a_end1, cw, z, 1)
        gfo._kerb(B, m, d, pl, a_start, a_end1, -cw, z, -1)
    else:
        for (l0, l1, mat, zz) in ((-hw1, -9.0, "M_Garibaldi_Lastre", 0.12), (-9.0, -3.0, "M_Garibaldi_Asfalto", 0.0),
                                  (-3.0, 7.0, "M_Garibaldi_Lastre", 0.12), (7.0, 12.5, "M_Garibaldi_Asfalto", 0.0),
                                  (12.5, hw1 + 2, "M_Garibaldi_Lastre", 0.12)):
            gfo._strip(B, m, d, pl, a_start, a_end1, l0, l1, z + zz, mat)
        for (lk, sg) in ((-9.0, -1), (-3.0, 1), (7.0, -1), (12.5, 1)):
            gfo._kerb(B, m, d, pl, a_start, a_end1, lk, z, sg)
    # --- oltre: la via reale, larga abbastanza da coprire i rientri ---
    w = VIE4[name]
    hw = w["gap"] + 3.0
    kind = VIE4[name]["floor"]
    if kind == "fiume":
        # pedonale (lastre) fino a Via Pisacane, poi carrabile
        segs = [(a_lock, 84.0, "lastre"), (84.0, a_far, "asfalto")]
    else:
        segs = [(a_lock, a_far, kind)]
    for (sa, sb, kk) in segs:
        ls = lanes(kk, hw)
        for (l0, l1, zz, mat) in ls:
            ribbon(B, ax, sa, sb, l0, l1, z + zz, mat)
        for (l0, l1, zz, mat), (m0, m1, z2, mat2) in zip(ls[:-1], ls[1:]):
            if zz != z2:
                kerb(B, ax, sa, sb, l1, z, 1 if z2 > zz else -1)
        # gradino di raccordo trasversale (quote diverse fra v1 e via reale): faccia verticale che chiude il bordo
    return a_start


# ---------------------------------------------------------------------------------------------------------------
# chiusure lontane: fila di case, collina, galleria, torre
# ---------------------------------------------------------------------------------------------------------------
def cap_row(B, ax, cap, seed, lod, a_lock, cut_a):
    """Fila di case trasversale LONTANA (dove la via gira o sale): rivolta verso la piazza, eventualmente a gradoni."""
    p, t, l = ax.frame(cap["a"])
    pa, pb = p + l * cap["half"], p - l * cap["half"]
    ch = oriented_chain([(pa.x, pa.y), (pb.x, pb.y)], -t)
    rng = random.Random(seed)
    s = 0.0
    k = 0
    while s < ch.cum[-1] - 0.5:
        L = rng.uniform(10.0, 16.0)
        if ch.cum[-1] - (s + L) < 5.0:
            L = ch.cum[-1] - s
        st = gfo._style(rng, 200 + k)
        if cap.get("nf"):
            st["nf"] = cap["nf"]
            st["H"] = 5.0 + cap["nf"] * 3.2 + 0.62
        z = (rng.uniform(1.5, 7.0) if cap.get("steps") else 0.0)
        hl = cap.get("hl0", 3) if lod == 0 else (3 if lod == 1 else 4)
        # case a gradoni (la via sale): sotto ogni casa un muro di contenimento in pietra dal suolo alla sua quota
        build_house_z(B, ch, s, s + L, st, hl, z)
        if z > 0.05:
            gf.quad_wall(B, ch.edge(0), 0.0, s, s + L, -0.5, z, "M_Garibaldi_Bugnato_Grigio")
        s += L
        k += 1


def collina(B, ax, hill, lod):
    """Collina in fondo alla via: nastro curvo a 3 file (piede, mezza costa, crinale), rivolto verso la piazza.
    Materiale M_Garibaldi_Collina = T_Fondale_Colline_N_D (riuso, zona boscosa in alto a sinistra dell'atlante)."""
    rng = random.Random(hill["seed"])
    p, t, l = ax.frame(hill["a"])
    N = 24 if lod == 0 else (12 if lod == 1 else 8)
    W = hill["width"]
    H = hill["h"]
    rows = [(0.0, -0.5), (25.0, 0.45), (55.0, 1.0)]     # (arretramento, frazione dell'altezza)
    tops = [0.84 + 0.10 * math.sin(k * 0.33 + hill["seed"]) + 0.05 * math.sin(k * 1.27 + 2.0) + rng.uniform(-0.03, 0.03)
            for k in range(N + 1)]
    grid = []
    for r, (back, fz) in enumerate(rows):
        row = []
        for k in range(N + 1):
            f = k / N
            x = -W / 2 + W * f
            curve = (x / (W / 2)) ** 2 * 18.0       # i fianchi vengono avanti: la collina abbraccia la via
            behind_wall = hill.get("portal") and r == 0 and abs(x) <= 36.0
            if behind_wall:
                curve = 0.0
            q = p + l * x + t * (back + (0.6 if behind_wall else 0.0) - curve * (0.4 if r == 0 else 1.0))
            if behind_wall:
                zz = 11.3                           # il pendio parte dalla cima del muro della galleria
            elif r == 0:
                zz = -0.5
            elif r == 1:
                zz = H * fz * (0.85 + 0.3 * rng.random())
            else:
                zz = H * tops[k] * (1.0 - 0.35 * (2 * f - 1) ** 2)
            row.append(Vector((q.x, q.y, zz)))
        grid.append(row)
    for r in range(len(rows) - 1):
        for k in range(N):
            q = [grid[r][k], grid[r][k + 1], grid[r + 1][k + 1], grid[r + 1][k]]
            uvs = [(0.03 + 0.42 * (k / N), 0.55 + 0.2 * r), (0.03 + 0.42 * ((k + 1) / N), 0.55 + 0.2 * r),
                   (0.03 + 0.42 * ((k + 1) / N), 0.75 + 0.2 * r), (0.03 + 0.42 * (k / N), 0.75 + 0.2 * r)]
            B.face(q, uvs, "M_Garibaldi_Collina", want=-t + Vector((0, 0, 0.3)))
    return p, t, l


def galleria(B, ax, hill, lod):
    """Spallanzani: muro di contenimento in pietra con il portale della galleria al piede del colle [V OSM: Galleria
    Lazzaro Spallanzani e scalinata; misure S]."""
    p, t, l = ax.frame(hill["a"] - 0.5)
    e_pts = [(p + l * 34.0), (p - l * 34.0)]
    ch = oriented_chain([(e_pts[0].x, e_pts[0].y), (e_pts[1].x, e_pts[1].y)], -t)
    e = ch.edge(0)
    Lw = ch.cum[-1]
    xc = Lw / 2
    wp, zs = 8.0, 3.6                      # luce del portale e imposta dell'arco
    nseg = 10 if lod == 0 else 6
    arch = gf.arch_pts(xc, wp, zs, nseg)
    # muro con il foro ad arco: bande attorno
    Hm = 11.0
    gf.quad_wall(B, e, 0.0, 0.0, xc - wp / 2, -0.5, Hm, "M_Garibaldi_Bugnato_Grigio")
    gf.quad_wall(B, e, 0.0, xc + wp / 2, Lw, -0.5, Hm, "M_Garibaldi_Bugnato_Grigio")
    # sopra l'arco: ventaglio di quad fra l'arco e il bordo superiore
    for k in range(nseg):
        (x0, z0), (x1, z1) = arch[k], arch[k + 1]
        q = [gf.P(e, x0, 0, z0), gf.P(e, x1, 0, z1), gf.P(e, x1, 0, Hm), gf.P(e, x0, 0, Hm)]
        B.face(q, [(x0 / 4, z0 / 4), (x1 / 4, z1 / 4), (x1 / 4, Hm / 4), (x0 / 4, Hm / 4)], "M_Garibaldi_Bugnato_Grigio", want=e[2])
    # interno buio della galleria (fondo a 6 m) + spalle
    dk = gf.sw_uvs("insegna_nera", 4)
    poly = [gf.P(e, xc - wp / 2, -6.0, -0.5), gf.P(e, xc + wp / 2, -6.0, -0.5)] + \
           [gf.P(e, x, -6.0, z) for (x, z) in reversed(arch)]
    B.face(poly, gf.sw_uvs("insegna_nera", len(poly)), "M_Garibaldi_Dettagli", want=e[2])
    for xs in (xc - wp / 2, xc + wp / 2):
        q = [gf.P(e, xs, 0, -0.5), gf.P(e, xs, -6.0, -0.5), gf.P(e, xs, -6.0, zs), gf.P(e, xs, 0, zs)]
        B.face(q, dk, "M_Garibaldi_Dettagli", want=e[1] * (1 if xs < xc else -1))
    for k in range(nseg):
        (x0, z0), (x1, z1) = arch[k], arch[k + 1]
        q = [gf.P(e, x0, 0, z0), gf.P(e, x1, 0, z1), gf.P(e, x1, -6.0, z1), gf.P(e, x0, -6.0, z0)]
        B.face(q, dk, "M_Garibaldi_Dettagli", want=Vector((0, 0, -1)))
    # ghiera in pietra chiara attorno all'arco e coronamento del muro
    for k in range(nseg):
        (x0, z0), (x1, z1) = arch[k], arch[k + 1]
        r0 = Vector((x0 - xc, z0 - zs)).normalized() * 0.55
        r1 = Vector((x1 - xc, z1 - zs)).normalized() * 0.55
        q = [gf.P(e, x0, 0.05, z0), gf.P(e, x1, 0.05, z1), gf.P(e, x1 + r1.x, 0.05, z1 + r1.y), gf.P(e, x0 + r0.x, 0.05, z0 + r0.y)]
        B.face(q, gf.sw_uvs("pietra", 4), "M_Garibaldi_Dettagli", want=e[2])
    gf.box_local(B, e, 0.0, Lw, 0.0, 0.5, Hm, Hm + 0.35, None, faces=("f", "t"), swatch="pietra")
    # pendio sopra il muro: dalla cima del muro alla collina (prima fila della collina parte da qui)
    return Hm


def torre(B, ax, tw, lod):
    """Palazzo alto lontano (Prione: torre della foto 9; Fiume: edificio alto della foto 6), come gfo._torre ma con nf."""
    p, t, l = ax.frame(tw["a"])
    c = p + l * tw["lat"]
    d, pl = t, l
    W, D_, nf, fh = 16.0, 12.0, tw.get("nf", 15), 3.0
    H = 4.0 + nf * fh
    st = gf.S(col="Bianco" if nf > 13 else "Avorio", H=H + 0.62, PT=4.0, nf=nf, fh=fh, bay=3.2, shutter="Grigia",
              frame=None, balc={}, glass=0.4, open=0.0, marcapiani=False, pt_cells=("vetrina",), seed=77 + nf)
    a = c - d * (D_ / 2) - pl * (W / 2)
    b = c - d * (D_ / 2) + pl * (W / 2)
    a2, b2 = a + d * D_, b + d * D_
    ch = gf.Chain([(a2.x, a2.y), (a.x, a.y), (b.x, b.y), (b2.x, b2.y)])
    if ch.edge(1)[2].dot(-d) < 0:
        ch = gf.Chain([(b2.x, b2.y), (b.x, b.y), (a.x, a.y), (a2.x, a2.y)])
    gf.build_house(B, ch, 0.0, ch.cum[-1], st, 3)
    if lod < 2:
        for f in range(1, nf + 1):
            z = 4.0 + (f - 1) * fh
            for i in range(len(ch.p) - 1):
                e = ch.edge(i)
                gf.box_local(B, e, 0.0, e[3], 0.0, 0.9, z - 0.12, z + 0.05, None, faces=("f", "t", "b"), swatch="stucco")
                if lod == 0:
                    gf.box_local(B, e, 0.0, e[3], 0.86, 0.9, z + 0.05, z + 1.0, None, faces=("f",), swatch="vetro_cielo")


def festoni(B, ax, profL, profR, a0, a1, lod):
    """Luminarie a festone fra le facciate (Prione), ogni 5 m, larghezza dal filo reale."""
    def off(prof, a):
        o = prof[0][1]
        for (aa, oo) in prof:
            if aa <= a:
                o = oo
        return o
    reg = gt.R_RING["luminarie"]
    a = a0
    k = 0
    while a < a1:
        oL, oR = off(profL, a), off(profR, a)
        if oL < 8 and oR < 8:
            p, t, l = ax.frame(a)
            _festone_asym(B, p, t, l, -oR + 0.1, oL - 0.1, 6.6 + 0.3 * math.sin(k), 0.7, lod, reg)
        a += 5.0
        k += 1


def _festone_asym(B, p, d, pl, lo, hi, z, sag, lod, reg):
    nseg = 10 if lod == 0 else 6
    h = 0.09
    up = Vector((0, 0, 1))
    pts = []
    for k in range(nseg + 1):
        f = k / nseg
        q = p + pl * (lo + (hi - lo) * f)
        pts.append(Vector((q.x, q.y, z - sag * (1 - (2 * f - 1) ** 2))))
    Ltot = hi - lo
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


# ---------------------------------------------------------------------------------------------------------------
# materiale della collina (riuso della texture del fondale dell'isola)
# ---------------------------------------------------------------------------------------------------------------
def collina_material():
    name = "M_Garibaldi_Collina"
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    img = bpy.data.images.load(PROJ + "/blender/textures/fondale/T_Fondale_Colline_N_D.png", check_existing=True)
    td = nt.nodes.new("ShaderNodeTexImage")
    td.image = img
    nt.links.new(td.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    return mat


# ---------------------------------------------------------------------------------------------------------------
def build_fondale(name, lod=0, coll=None):
    coll = coll or gf._coll(COLL)
    collina_material()
    v, w = gfo.VIE[name], VIE4[name]
    ax, a_lock = make_axis(name)
    m, d = gfo._v(v["mouth"]), gfo._v(v["d"]).normalized()
    cut_a = (gfo._v(v["cut"]) - m).dot(d)
    B = gf.Builder()
    ucx = []
    profs = {}
    for si in range(len(v["sides"])):
        pts, avals, sgn, lat0, a_start = side_chain_pts(name, ax, a_lock, si)
        ch = gf.Chain(pts)
        chain_houses(B, ch, avals, v["seed"] * 101 + si, lod, a_lock, cut_a, k0=si * 50)
        profs[sgn] = side_profile(name, ax, a_lock, sgn, lat0)
        # UCX: solo il tratto giocabile (linea v1 dallo start al lock)
        pts1, flipped, a0 = gfo._side_chain(v, v["sides"][si], a_lock)
        e = gf.Chain(pts1).edge(0)
        a, t, n, L = e
        mm = Matrix.Identity(4)
        y = -n
        mm.col[0] = (t.x, t.y, 0, 0)
        mm.col[1] = (y.x, y.y, 0, 0)
        mm.col[3] = (a.x, a.y, 0, 1)
        ucx.append((0.0, L, 0.0, 1.0, 0.0, 20.0, mm))
    a_far = max(w["a_end"], (w["cap"] or {}).get("a", 0)) + 8.0
    if w["hill"]:
        a_far = max(a_far, w["hill"]["a"] + 2.0)
    ground(B, name, ax, a_lock, a_far)
    if w.get("leonardi"):
        _leonardi(B, ax, w, lod, profs)
    if w["cap"]:
        cap_row(B, ax, w["cap"], v["seed"] * 13 + 5, lod, a_lock, cut_a)
    if w["hill"]:
        if w["hill"].get("portal"):
            galleria(B, ax, w["hill"], lod)
        collina(B, ax, w["hill"], lod)
    if w.get("torre"):
        torre(B, ax, w["torre"], lod)
    if name == "Prione" and lod < 2:
        festoni(B, ax, profs[1], profs[-1], 1.5, w["lum_end"], lod)
    oname = f"SM_Garibaldi_Fondale_{name}" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(oname, coll)
    # collina con normali smussate (le facce piatte, viste di sbieco, sembravano schegge)
    ci = [i for i, mm in enumerate(o.data.materials) if mm and mm.name == "M_Garibaldi_Collina"]
    if ci:
        for pgn in o.data.polygons:
            if pgn.material_index == ci[0]:
                pgn.use_smooth = True
        o.data.update()
    if lod == 0:
        for k in range(30):
            u = bpy.data.objects.get(f"UCX_{oname}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        pk._ucx(oname, ucx, coll)
    return o


def _leonardi(B, ax, w, lod, profs):
    """D'Isengard: le due testate su Via Leonardi (la traversa prosegue a destra e a sinistra)."""
    le = w["leonardi"]
    u = Vector((le["u"][0], le["u"][1], 0)).normalized()
    p, t, l = ax.frame(le["a"])
    for sgn, prof in ((1, profs.get(1)), (-1, profs.get(-1))):
        off = prof[-1][1] if prof else 5.0
        c = ax.pt(w["a_end"], sgn * off)
        dirv = u if u.dot(l * sgn) > 0 else -u
        q = c + dirv * le["len"]
        ch = oriented_chain([(c.x, c.y), (q.x, q.y)], t)
        chain_houses(B, ch, [w["a_end"], w["a_end"]], 77 + sgn, lod, 0.0, 0.0, k0=300 + sgn * 10,
                     force_hl=(3 if lod < 2 else 4))
    # suolo della traversa
    ribbon_pts = [ax.pt(w["a_end"], 0)]
    c0 = p - u * (le["len"] + 6)
    c1 = p + u * (le["len"] + 6)
    half = 6.5
    tt = (c1 - c0).normalized()
    nn = Vector((-tt.y, tt.x, 0))
    q = [c0 - nn * half, c1 - nn * half, c1 + nn * half, c0 + nn * half]
    q = [Vector((x.x, x.y, -0.005)) for x in q]
    B.face(q, [(x.x / 4, x.y / 4) for x in q], "M_Garibaldi_Asfalto", want=(0, 0, 1))


def build_all(lods=(0, 1, 2), names=None):
    res = {}
    for nm in (names or VIE4):
        for lod in lods:
            o = build_fondale(nm, lod)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    return res


# ---------------------------------------------------------------------------------------------------------------
# alberi del Viale oltre il tratto giocabile (istanze: riuso SM_Albero_LatifogliaA/B, scala 0,7 come garibaldi_arredi.csv)
# ---------------------------------------------------------------------------------------------------------------
def viale_trees(x_min=-285.0, x_max=-82.0, step=9.0):
    """Filari OSM (natural=tree_row) del Viale fra x_max e x_min, un albero ogni `step` m."""
    D = json.load(open(DATA))
    rng = random.Random(41)
    out = []
    k = 0
    for wid, pts in D["tree"]:
        P = [Vector((x, y, 0)) for x, y in pts]
        if not all(x_min - 5 < p.x < 5 and abs(p.y) < 30 for p in P):
            continue
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            L = (b - a).length
            s = 0.0
            while s <= L:
                q = a + (b - a) * (s / L)
                if x_min <= q.x <= x_max:
                    out.append(("SM_Albero_Latifoglia" + ("A" if k % 2 == 0 else "B"), f"Albero_VialeV4_{k:02d}",
                                round(q.x, 2), round(q.y, 2), 0.115, float(rng.randrange(0, 360)), 0.7,
                                f"tree_row OSM {wid}"))
                    k += 1
                s += step
    return out


def write_csv(path=None):
    import csv
    path = path or PROJ + "/exports/piazza_garibaldi/garibaldi_vie_aperte.csv"
    rows = viale_trees()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["asset", "nome", "x_m", "y_m", "z_m", "yaw_deg", "scala", "ue_x", "ue_y", "ue_z", "ue_yaw", "nota"])
        for (asset, nome, x, y, z, yaw, sc, nota) in rows:
            w.writerow([asset, nome, x, y, z, yaw, sc, round(100 * x, 1), round(-100 * y, 1), round(100 * z, 1),
                        -yaw, nota + " [V posizione filare, S passo 9 m]"])
    return path, len(rows)


def render_v4(cam, fname, samples=48, res=(1600, 900)):
    """Render di controllo in docs/qa/ (Cycles, UCX e LOD nascosti, anteprime degli alberi del CSV visibili)."""
    sc = bpy.context.scene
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
    sc.camera = bpy.data.objects[cam]
    sc.render.filepath = PROJ + "/docs/qa/" + fname
    bpy.ops.render.render(write_still=True)
    return sc.render.filepath
