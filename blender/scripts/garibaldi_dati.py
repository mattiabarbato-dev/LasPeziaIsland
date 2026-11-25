"""garibaldi_dati.py — dati della Piazza Garibaldi in terna locale (origine al centro della Fontana del Dialogo, assi di progetto).

Fonte: ref/piazza_garibaldi/piazza_garibaldi_osm_locale.geojson (© OpenStreetMap contributors, ODbL) e ref/piazza_garibaldi.md.
Nessuna dipendenza da bpy: si puo' importare anche fuori da Blender.

Contenuto
  load()                 -> dict con 'buildings' {way: [(x,y),...] antiorario, senza ripetere il primo}, 'piazza', 'fontana', 'vie'
  STREETS                sbocchi delle 6 vie: centro dello sbocco, punto del fondale, luce (m) [V OSM, scheda §3 e §11]
  facade_edges(data)     lati di edificio che guardano lo spazio aperto (piazza + tratti di via fino ai fondali)
"""
import json
import math
import os

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
GEOJSON = PROJ + "/ref/piazza_garibaldi/piazza_garibaldi_osm_locale.geojson"

# lettere dei fronti (scheda §2 e §4)
LETTERS = {"205840879": "A", "205836884": "B", "205840650": "C", "205838388": "D",
           "205836878": "E", "205836810": "F", "205842801": "G", "205842374": "H"}

# sbocchi: (centro dello sbocco, fondale, luce fra le facciate) [V] scheda §3 / §11
STREETS = {
    "Prione": dict(mouth=(-6.6, -57.0), back=(-11.8, -72.9), width=9.2),
    "Fiume": dict(mouth=(20.4, 26.2), back=(26.3, 39.8), width=12.1),
    "Torino": dict(mouth=(-9.4, 26.9), back=(-9.9, 44.6), width=10.8),
    "Viale": dict(mouth=(-13.6, -0.5), back=(-44.0, -1.4), width=29.2),
    "Isengard": dict(mouth=(2.1, -45.7), back=(11.0, -48.9), width=7.2),
    "Spallanzani": dict(mouth=(18.3, 1.6), back=(39.9, 3.1), width=17.5),
}


def _ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return pts if a > 0 else pts[::-1]


def _clean(ring):
    pts = [tuple(p[:2]) for p in ring]
    if pts and pts[0] == pts[-1]:
        pts = pts[:-1]
    return pts


def load(path=GEOJSON):
    d = json.load(open(path, encoding="utf-8"))
    out = {"buildings": {}, "piazza": None, "fontana": None, "vie": [], "punti": []}
    for f in d["features"]:
        g, p = f["geometry"], f["properties"]
        k = p.get("kind")
        if g["type"] == "Polygon":
            pts = _ccw(_clean(g["coordinates"][0]))
            if k == "building":
                out["buildings"][p["osm_way"]] = pts
            elif k == "piazza":
                out["piazza"] = pts
            elif k == "fontana":
                out["fontana"] = pts
        elif g["type"] == "LineString":
            out["vie"].append((p.get("name", ""), p.get("highway", ""), p.get("surface", ""), [tuple(c[:2]) for c in g["coordinates"]]))
        elif g["type"] == "Point":
            out["punti"].append((p, tuple(g["coordinates"][:2])))
    return out


def inside(pt, poly):
    x, y = pt
    c = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y):
            xi = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if xi > x:
                c = not c
    return c


def corridor(st, extra_w=4.0, back_extra=0.0, start_back=0.0):
    """Rettangolo (4 punti) del tratto di via dallo sbocco (arretrato di 6 m verso la piazza) al fondale (+ back_extra)."""
    mx, my = st["mouth"]
    bx, by = st["back"]
    dx, dy = bx - mx, by - my
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    hw = st["width"] / 2 + extra_w
    a = (mx - ux * (6 - start_back), my - uy * (6 - start_back))
    if start_back:
        a = (mx + ux * start_back, my + uy * start_back)
    b = (bx + ux * back_extra, by + uy * back_extra)
    return [(a[0] + nx * hw, a[1] + ny * hw), (a[0] - nx * hw, a[1] - ny * hw),
            (b[0] - nx * hw, b[1] - ny * hw), (b[0] + nx * hw, b[1] + ny * hw)]


def street_dir(name):
    st = STREETS[name]
    mx, my = st["mouth"]
    bx, by = st["back"]
    L = math.hypot(bx - mx, by - my)
    return (bx - mx) / L, (by - my) / L


def offset_poly(poly, d):
    """Offset grossolano (spostamento dei vertici lungo la bisettrice) per allargare la piazza di d metri."""
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        e0 = (p1[0] - p0[0], p1[1] - p0[1])
        e1 = (p2[0] - p1[0], p2[1] - p1[1])
        l0, l1 = math.hypot(*e0) or 1, math.hypot(*e1) or 1
        n0 = (e0[1] / l0, -e0[0] / l0)          # normale esterna per poligono antiorario
        n1 = (e1[1] / l1, -e1[0] / l1)
        bx, by = n0[0] + n1[0], n0[1] + n1[1]
        bl = math.hypot(bx, by) or 1
        k = d / max(0.3, (bx * n0[0] + by * n0[1]) / bl)
        out.append((p1[0] + bx / bl * k, p1[1] + by / bl * k))
    return out


def open_regions(data, piazza_grow=3.0):
    regs = [offset_poly(data["piazza"], piazza_grow)]
    for st in STREETS.values():
        regs.append(corridor(st))
    return regs


def _dp(pts, tol):
    """Douglas-Peucker su polilinea aperta."""
    if len(pts) < 3:
        return list(pts)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0) or 1e-9
    dmax, imax = -1, 0
    for i in range(1, len(pts) - 1):
        x, y = pts[i]
        d = abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / L
        if d > dmax:
            dmax, imax = d, i
    if dmax <= tol:
        return [pts[0], pts[-1]]
    a = _dp(pts[:imax + 1], tol)
    b = _dp(pts[imax:], tol)
    return a[:-1] + b


def chains(data, edges=None, tol=0.30):
    """Catene di lati consecutivi dello stesso edificio (semplificate con Douglas-Peucker).
    Ritorna [(way, [punti...])] con i punti in ordine antiorario dell'edificio (la facciata ha l'esterno a destra
    percorrendo... cioe' normale esterna = (dy, -dx))."""
    edges = edges if edges is not None else facade_edges(data)
    by = {}
    for way, i, p0, p1, n in edges:
        by.setdefault(way, []).append(i)
    out = []
    for way, idx in by.items():
        pts = data["buildings"][way]
        n = len(pts)
        s = set(idx)
        starts = [i for i in idx if (i - 1) % n not in s]
        if not starts:               # tutto l'anello (non succede qui)
            starts = [idx[0]]
        for st in starts:
            seq = [st]
            while (seq[-1] + 1) % n in s and len(seq) < n:
                seq.append((seq[-1] + 1) % n)
            poly = [pts[i] for i in seq] + [pts[(seq[-1] + 1) % n]]
            out.append((way, _dp(poly, tol)))
    return out


def facade_edges(data, regions=None, probe=1.2, min_len=0.6):
    """Lati (way, i, p0, p1, normale esterna) il cui punto medio spostato di `probe` verso l'esterno cade nello spazio aperto
    e non dentro un altro edificio."""
    regions = regions or open_regions(data)
    B = data["buildings"]
    res = []
    for way, pts in B.items():
        n = len(pts)
        for i in range(n):
            p0, p1 = pts[i], pts[(i + 1) % n]
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            if L < min_len:
                continue
            nx, ny = dy / L, -dx / L
            hits = 0
            for t in (0.2, 0.5, 0.8):
                q = (p0[0] + dx * t + nx * probe, p0[1] + dy * t + ny * probe)
                if any(inside(q, r) for r in regions) and not any(inside(q, B[w]) for w in B if w != way):
                    hits += 1
            if hits >= 2:
                res.append((way, i, p0, p1, (nx, ny)))
    return res
