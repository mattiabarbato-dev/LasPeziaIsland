"""verdi_anello.py — Piazza Verdi non piu' "sospesa" (2026-11-28 sera, docs/uefn_arte.md §61.E).

Problema: Verdi sta nel punto T = (-50000, 130000, 30000) uu, 300 m sopra il golfo; da dentro, in fondo a Via Chiodo e Via Veneto, e
dall'alto, si vedevano il vuoto e il golfo 300 m sotto. Vincolo: nulla deve vedersi dalla passeggiata (1,2-1,6 km a NO in terna locale,
300 m piu' in basso) -> ogni pezzo e' compatto e ha una distanza di taglio (LDMaxDrawDistance) consigliata nel CSV.

Pezzi (tutti con origine (0,0,0) della terna locale = punto T, yaw 0):
  SM_Verdi_Fondale_Chiodo_Case / _Veneto_Case   = i fondali Chiodo e Veneto SENZA il terreno DEM (facce M_Fondale_Colline tolte)
  SM_Verdi_CittaBassa_NN                         = anello di citta' reale attorno alla piazza fino a R_CITY (400 m): suolo dal DEM
                                                   (raccordato a Z -0,15 vicino alla piazza) + edifici OSM reali estrusi (altezze OSM/DSM,
                                                   come il fondale citta' dell'isola), tessere di 150 m
  SM_Verdi_Colline_NN                            = anello di colline da R_CITY a r_out(theta) <= 800 m: terreno reale fino a 9 km
                                                   "compresso" radialmente attorno all'occhio (angolo d'elevazione dal centro della piazza
                                                   conservato: stesso profilo dell'orizzonte reale), settori di 20 gradi, gonne verso il
                                                   basso sui bordi interno ed esterno
Materiali riusati: M_Fondale_Facciate (colore vertice) e M_Fondale_Colline_<settore> (UV polari dell'isola), gia' in UEFN.
Nessuna collisione per citta' bassa e colline (fondale irraggiungibile: barriere e soffitto di Verdi); i Case tengono gli UCX dei fondali.

    import verdi_anello as va; importlib.reload(va)
    va.build_case(); va.build_masks(); va.build_citta(); va.build_colline(); rep = va.check_cull(); va.write_csv(rep)
"""
import csv
import json
import math

import bpy
import numpy as np

import morin_fondale as mf

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
EXPDIR = PROJ + "/exports/piazza_verdi"
COLL = "VERDI_Anello"
VERDI_PROJ = (416.0, 302.5)          # piazza reale in coordinate di progetto (scheda §1)
T_UE = (-50000.0, 130000.0, 30000.0)
R_CITY = 400.0
TILE = 150.0
CORE = (-134.0, 139.0, -47.0, 43.0)  # suolo giocabile (Suolo_*): niente terreno sotto
EYE = 1.8
Z_NEAR = -0.15                      # suolo dell'anello vicino alla piazza e alle vie
SEA_Z = -1.8                        # mare dipinto (0,2 m s.l.m.)
GRID_RES = 2.0
GRID_HALF = 480.0
D_MAX = 9000.0                      # terreno reale fino a 9 km
D_ROWS = [400, 450, 520, 600, 700, 850, 1000, 1250, 1500, 1800, 2200, 2700, 3300, 4000, 4800, 5700, 6700, 7800, 9000]
COMP_S = 800.0
R_OUT_MAX = 800.0

_M = bpy.app.driver_namespace.setdefault("verdi_anello_maschere", {})   # sopravvive a importlib.reload


def _coll():
    c = bpy.data.collections.get(COLL)
    if c is None:
        c = bpy.data.collections.new(COLL)
        bpy.context.scene.collection.children.link(c)
    return c


def to_ue(x, y, z=0.0):
    return (T_UE[0] + 100.0 * x, T_UE[1] - 100.0 * y, T_UE[2] + 100.0 * z)


def ue_to_local(X, Y, Z):
    return ((X - T_UE[0]) / 100.0, (T_UE[1] - Y) / 100.0, (Z - T_UE[2]) / 100.0)


# ---------------------------------------------------------------------------------------------------------------
# a) fondali Chiodo e Veneto: solo le case (copie dei LOD esistenti senza le facce del terreno DEM)
# ---------------------------------------------------------------------------------------------------------------
def build_case():
    import bmesh
    coll = bpy.data.collections["VERDI_Fondali"]
    rep = {}
    for via in ("Chiodo", "Veneto"):
        for lod in (0, 1, 2):
            src = bpy.data.objects[f"SM_Verdi_Fondale_{via}" + ("" if lod == 0 else f"_LOD{lod}")]
            name = f"SM_Verdi_Fondale_{via}_Case" + ("" if lod == 0 else f"_LOD{lod}")
            me = src.data.copy()
            me.name = name
            bm = bmesh.new()
            bm.from_mesh(me)
            bad = {i for i, m in enumerate(me.materials) if m and m.name.startswith("M_Fondale_Colline")}
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in bad], context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(me)
            bm.free()
            # toglie gli slot inutilizzati
            used = {p.material_index for p in me.polygons}
            keep = [i for i in range(len(me.materials)) if i in used]
            remap = {old: new for new, old in enumerate(keep)}
            mats = [me.materials[i] for i in keep]
            idx = [remap[p.material_index] for p in me.polygons]
            me.materials.clear()
            for m in mats:
                me.materials.append(m)
            me.polygons.foreach_set("material_index", idx)
            me.update()
            o = bpy.data.objects.get(name)
            if o is None:
                o = bpy.data.objects.new(name, me)
                coll.objects.link(o)
            else:
                o.data = me
            o.matrix_world = src.matrix_world.copy()
            o.hide_set(lod > 0)
            o.hide_render = lod > 0
            me.calc_loop_triangles()
            rep[name] = len(me.loop_triangles)
            if lod == 0:
                for k in range(10):
                    u = bpy.data.objects.get(f"UCX_SM_Verdi_Fondale_{via}_{k:02d}")
                    if u is None:
                        continue
                    un = f"UCX_{name}_{k:02d}"
                    nu = bpy.data.objects.get(un)
                    if nu is None:
                        nu = bpy.data.objects.new(un, u.data.copy())
                        for c in u.users_collection:
                            c.objects.link(nu)
                    nu.matrix_world = u.matrix_world.copy()
                    nu.display_type = u.display_type
                    nu.hide_render = True
        # i vecchi pezzi interi restano nel file (non cancellati) ma nascosti
        for lod in (0, 1, 2):
            o = bpy.data.objects[f"SM_Verdi_Fondale_{via}" + ("" if lod == 0 else f"_LOD{lod}")]
            o.hide_set(True)
            o.hide_render = True
    return rep


# ---------------------------------------------------------------------------------------------------------------
# maschere della geometria esistente (griglia 2 m): pavimenti (vie, marciapiedi, piazza) e ingombri (facciate, tetti)
# ---------------------------------------------------------------------------------------------------------------
def _cell(x, y):
    n = int(2 * GRID_HALF / GRID_RES)
    i = np.clip(((np.asarray(x) + GRID_HALF) / GRID_RES).astype(np.int64), 0, n - 1)
    j = np.clip(((np.asarray(y) + GRID_HALF) / GRID_RES).astype(np.int64), 0, n - 1)
    return j, i


def existing_objects():
    out = []
    for c in ("VERDI_Suolo", "VERDI_Facciate", "VERDI_Fondali", "VERDI_Poste"):
        for o in bpy.data.collections[c].objects:
            if o.type != "MESH" or not o.name.startswith("SM_") or "_LOD" in o.name:
                continue
            if o.name in ("SM_Verdi_Fondale_Chiodo", "SM_Verdi_Fondale_Veneto"):
                continue
            out.append(o)
    return out


def build_masks():
    n = int(2 * GRID_HALF / GRID_RES)
    floor = np.zeros((n, n), bool)
    occ = np.zeros((n, n), bool)
    zmax = np.full((n, n), -1e9)
    for o in existing_objects():
        me = o.data
        me.calc_loop_triangles()
        mw = o.matrix_world
        V = np.array([tuple(mw @ v.co) for v in me.vertices])
        T = np.array([t.vertices[:] for t in me.loop_triangles])
        if len(T) == 0:
            continue
        P = V[T]                                    # (nt, 3, 3)
        nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        ln = np.linalg.norm(nrm, axis=1) + 1e-12
        isfloor = (np.abs(nrm[:, 2]) / ln > 0.7) & (P[:, :, 2].max(axis=1) < 1.0) & (P[:, :, 2].min(axis=1) > -8.0)
        emax = np.max(np.linalg.norm(P - np.roll(P, 1, axis=1), axis=2), axis=1)
        for k in range(len(P)):
            m = max(1, int(math.ceil(emax[k] / 1.0)))
            if m == 1:
                pts = P[k]
            else:
                a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1))
                sel = (a + b) <= m
                a, b = a[sel] / m, b[sel] / m
                pts = P[k, 0] + np.outer(a, P[k, 1] - P[k, 0]) + np.outer(b, P[k, 2] - P[k, 0])
            jj, ii = _cell(pts[:, 0], pts[:, 1])
            if isfloor[k]:
                floor[jj, ii] = True
            else:
                occ[jj, ii] = True
                np.maximum.at(zmax, (jj, ii), pts[:, 2])
    allm = floor | occ
    # distanza (Chebyshev, celle) dall'ingombro esistente, fino a 200 m
    dist = np.full((n, n), 1e9)
    cur = allm.copy()
    dist[cur] = 0.0
    for s in range(1, int(200 / GRID_RES) + 1):
        p = np.pad(cur, 1)
        nxt = cur.copy()
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                nxt |= p[1 + dj:1 + dj + n, 1 + di:1 + di + n]
        new = nxt & ~cur
        dist[new] = s * GRID_RES
        cur = nxt
    _M.update(floor=floor, occ=occ, zmax=zmax, dist=dist)
    return dict(floor=int(floor.sum()), occ=int(occ.sum()))


# ---------------------------------------------------------------------------------------------------------------
# suolo: DEM reale (quota - 2,00) raccordato a Z_NEAR entro 20-140 m dalla geometria esistente
# ---------------------------------------------------------------------------------------------------------------
def real_z(x, y):
    f = mf.fields()
    px = np.asarray(x) + VERDI_PROJ[0]
    py = np.asarray(y) + VERDI_PROJ[1]
    h = mf.sample_bilinear(f["h"], px, py)
    land = mf.sample_bilinear(f["land"].astype(np.float64), px, py) > 0.5
    return np.where(land, np.maximum(h - 2.0, SEA_Z + 0.4), SEA_Z), land


def ground_z(x, y):
    x = np.asarray(x, np.float64)
    y = np.asarray(y, np.float64)
    zr, land = real_z(x, y)
    jj, ii = _cell(x, y)
    d = _M["dist"][jj, ii]
    t = np.clip((d - 20.0) / 120.0, 0.0, 1.0)
    s = t * t * (3 - 2 * t)
    return Z_NEAR * (1 - s) + zr * s, land


def _sector_of(px, py):
    sx, sy = mf.P["spawn"]
    az = float(mf.xy_to_az(np.array([px - sx]), np.array([py - sy]))[0])
    return int(((az - mf.P["sector_offset"]) % 360.0) // (360.0 / mf.P["n_sectors"]))


def _mat_colline(sec):
    name = f"M_Fondale_Colline_{mf.SECTOR_NAMES[sec]}"
    m = bpy.data.materials.get(name)
    if m is None:
        img = bpy.data.images.load(f"{mf.TEXDIR}/T_Fondale_Colline_{mf.SECTOR_NAMES[sec]}_D.png", check_existing=True)
        m = mf._material(name, img)
    return m


def _mat_facciate():
    m = bpy.data.materials.get("M_Fondale_Facciate")
    if m is None:
        img = bpy.data.images.load(f"{mf.TEXDIR}/T_Fondale_Facciata_D.png", check_existing=True)
        m = mf._material("M_Fondale_Facciate", img, use_vcol=True, rough=0.9)
    return m


class Mesh:
    """Accumulatore di triangoli con UV, colore vertice (sRGB 0-1) e materiale per faccia."""

    def __init__(self):
        self.V, self.F, self.UV, self.C, self.M = [], [], [], [], []
        self.mats = []

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def tri(self, pts, uvs, mat, col=(1.0, 1.0, 1.0)):
        k = len(self.V)
        self.V += [tuple(p) for p in pts]
        self.UV += [tuple(u) for u in uvs]
        self.C += [tuple(col)] * 3
        self.F.append((k, k + 1, k + 2))
        self.M.append(self.mi(mat))

    def quad(self, pts, uvs, mat, col=(1.0, 1.0, 1.0)):
        self.tri([pts[0], pts[1], pts[2]], [uvs[0], uvs[1], uvs[2]], mat, col)
        self.tri([pts[0], pts[2], pts[3]], [uvs[0], uvs[2], uvs[3]], mat, col)

    def add_geom(self, verts, faces, uvs, cols, mat):
        k = len(self.V)
        self.V += [tuple(v) for v in verts]
        self.UV += [tuple(u) for u in uvs]
        self.C += [tuple(c) for c in cols]
        mi = self.mi(mat)
        for f in faces:
            self.F.append((f[0] + k, f[1] + k, f[2] + k))
            self.M.append(mi)

    def finish(self, name, coll, hidden=False):
        me = bpy.data.meshes.new(name)
        V = np.asarray(self.V, np.float64)
        F = np.asarray(self.F, np.int64)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        me.loops.add(F.size)
        me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
        me.polygons.add(len(F))
        me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 3).astype(np.int32))
        me.update()
        uvl = me.uv_layers.new(name="UVMap")
        uvl.data.foreach_set("uv", np.asarray(self.UV, np.float32)[F.ravel()].ravel())
        ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        cc = np.ones((F.size, 4), np.float32)
        cc[:, :3] = np.asarray(self.C, np.float32)[F.ravel()]
        ca.data.foreach_set("color_srgb", cc.ravel())
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.asarray(self.M, np.int32))
        me.validate()
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
        bm.to_mesh(me)
        bm.free()
        me.update()
        o = bpy.data.objects.get(name)
        if o is None:
            o = bpy.data.objects.new(name, me)
            coll.objects.link(o)
        else:
            old = o.data
            o.data = me
            if old.users == 0:
                bpy.data.meshes.remove(old)
        me.name = name
        o.location = (0, 0, 0)
        o.rotation_euler = (0, 0, 0)
        o.scale = (1, 1, 1)
        o.hide_set(hidden)
        o.hide_render = hidden
        return o


# ---------------------------------------------------------------------------------------------------------------
# b) citta' bassa
# ---------------------------------------------------------------------------------------------------------------
def osm_buildings():
    """Edifici OSM reali entro R_CITY dal centro della piazza (altezze come il fondale citta': OSM o DSM), in terna locale."""
    P = mf.P
    old = (P["city_r"], P["excl_rect"])
    P["city_r"] = (0.0, 5000.0)
    P["excl_rect"] = (1e6, 1e6 + 1, 1e6, 1e6 + 1)
    try:
        blds = mf.city_buildings(mf.DEM + "/edifici_osm_footprint_1600m.json")
    finally:
        P["city_r"], P["excl_rect"] = old
    out = []
    for b in blds:
        cx, cy = b["c"][0] - VERDI_PROJ[0], b["c"][1] - VERDI_PROJ[1]
        if math.hypot(cx, cy) > R_CITY - 8.0:
            continue
        pts = [(x - VERDI_PROJ[0], y - VERDI_PROJ[1]) for (x, y) in b["pts"]]
        out.append(dict(id=b["id"], pts=pts, h=b["h"], c=(cx, cy)))
    return out


def _poly_samples(pts, step=2.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    gx, gy = np.meshgrid(np.arange(min(xs), max(xs) + step, step), np.arange(min(ys), max(ys) + step, step))
    gx, gy = gx.ravel(), gy.ravel()
    inside = np.zeros(gx.shape, bool)
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        c = ((y1 > gy) != (y2 > gy)) & (gx < (x2 - x1) * (gy - y1) / ((y2 - y1) + 1e-12) + x1)
        inside ^= c
    sx = np.concatenate([gx[inside], np.array(xs)])
    sy = np.concatenate([gy[inside], np.array(ys)])
    return sx, sy


def _inset(pts, d):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    rmin = 1e9
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        L = math.hypot(x2 - x1, y2 - y1) + 1e-9
        rmin = min(rmin, abs((x2 - x1) * (y1 - cy) - (x1 - cx) * (y2 - y1)) / L)
    f = max(0.4, 1.0 - d / max(rmin, 1e-3))
    return [(cx + (x - cx) * f, cy + (y - cy) * f) for (x, y) in pts]


def select_buildings():
    blds = osm_buildings()
    rng = np.random.default_rng(20261128)
    keep, stats = [], dict(tot=len(blds), core=0, floor=0, coperti=0, ritagliati=0)
    for b in blds:
        cx, cy = b["c"]
        if CORE[0] - 2 < cx < CORE[1] + 2 and CORE[2] - 2 < cy < CORE[3] + 2:
            stats["core"] += 1
            continue
        sx, sy = _poly_samples(b["pts"])
        jj, ii = _cell(sx, sy)
        oc = _M["occ"][jj, ii]
        if oc.mean() > 0.5:
            stats["coperti"] += 1
            continue
        # se tocca un pavimento esistente (vie dei fondali, marciapiedi) o una facciata, la pianta si restringe (fino a 12 m)
        pts = b["pts"]
        cut = 0.0
        while True:
            qx, qy = _poly_samples(pts)
            qj, qi = _cell(qx, qy)
            if _M["floor"][qj, qi].mean() <= 0.005 and (cut > 0 or not _M["occ"][qj, qi].any()):
                break
            cut += 2.5
            if cut > 12.0:
                pts = None
                break
            pts = _inset(b["pts"], cut)
        if pts is None or abs(mf._area(pts)) < 40.0:
            stats["floor"] += 1
            continue
        zg, _ = ground_z(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]))
        zc, _ = ground_z(np.array([cx]), np.array([cy]))
        base = float(zg.min()) - 1.0
        top = float(zc[0]) + b["h"]
        if oc.any():
            top = min(top, float(_M["zmax"][jj, ii][oc].max()) - 0.8)
        if cut > 0:
            stats["ritagliati"] += 1
        if top < base + 3.0:
            continue
        keep.append(dict(b, pts=pts, base=base, top=top, area=abs(mf._area(pts)),
                         tint=mf.FACADE_TINTS[int(rng.integers(len(mf.FACADE_TINTS)))],
                         roof=mf.ROOF_TINTS[int(rng.integers(len(mf.ROOF_TINTS)))]))
    return keep, stats


def tile_of(x, y):
    i = int(math.floor((x + 3 * TILE) / TILE))
    j = int(math.floor((y + 3 * TILE) / TILE))
    return min(max(i, 0), 5), min(max(j, 0), 5)


def tile_name(i, j):
    return f"SM_Verdi_CittaBassa_{'ABCDEF'[i]}{j + 1}"


def _ground_quads():
    """Griglia polare del suolo (identica in tutti i LOD: niente fessure fra tessere di LOD diverso)."""
    rows = list(np.arange(20.0, R_CITY + 0.1, 8.0))
    if rows[-1] < R_CITY:
        rows.append(R_CITY)
    na = 180
    angs = [2 * math.pi * k / na for k in range(na + 1)]
    out = []
    G = {}
    for r in rows:
        xs = np.array([r * math.cos(a) for a in angs])
        ys = np.array([r * math.sin(a) for a in angs])
        z, land = ground_z(xs, ys)
        G[r] = (xs, ys, z)
    for a in range(len(rows) - 1):
        r0, r1 = rows[a], rows[a + 1]
        for k in range(na):
            q = [(G[r0][0][k], G[r0][1][k], G[r0][2][k]), (G[r0][0][k + 1], G[r0][1][k + 1], G[r0][2][k + 1]),
                 (G[r1][0][k + 1], G[r1][1][k + 1], G[r1][2][k + 1]), (G[r1][0][k], G[r1][1][k], G[r1][2][k])]
            if all(CORE[0] + 1 < p[0] < CORE[1] - 1 and CORE[2] + 1 < p[1] < CORE[3] - 1 for p in q):
                continue
            out.append(q[::-1])          # antiorario visto dall'alto: normale verso +Z
    return out


VERDE_JSON = PROJ + "/ref/piazza_verdi/osm_verde_anello.json"   # OSM (ODbL): parchi, giardini, prati, filari (Overpass 2026-11-28)


def _pip(px, py, poly):
    px = np.asarray(px, np.float64)
    py = np.asarray(py, np.float64)
    inside = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        c = ((y1 > py) != (y2 > py)) & (px < (x2 - x1) * (py - y1) / ((y2 - y1) + 1e-12) + x1)
        inside ^= c
    return inside


def verde():
    """Poligoni dei parchi/prati e polilinee dei filari in terna locale."""
    if "verde" in _M:
        return _M["verde"]
    data = json.load(open(VERDE_JSON, encoding="utf-8"))
    parks, rows, trees = [], [], []
    for e in data["elements"]:
        t = e.get("tags", {})
        geoms = []
        if e["type"] == "way" and "geometry" in e:
            geoms.append(e["geometry"])
        elif e["type"] == "relation":
            geoms += [m["geometry"] for m in e.get("members", []) if m.get("role") == "outer" and "geometry" in m]
        elif e["type"] == "node":
            x, y = mf.ll_to_xy(e["lat"], e["lon"])
            trees.append((x - VERDI_PROJ[0], y - VERDI_PROJ[1]))
            continue
        for g in geoms:
            pts = [mf.ll_to_xy(p["lat"], p["lon"]) for p in g]
            pts = [(x - VERDI_PROJ[0], y - VERDI_PROJ[1]) for (x, y) in pts]
            if t.get("natural") == "tree_row":
                rows.append(pts)
            elif t.get("leisure") in ("park", "garden", "dog_park") or t.get("landuse") in ("grass", "recreation_ground"):
                if len(pts) > 3:
                    parks.append(pts[:-1] if pts[0] == pts[-1] else pts)
    _M["verde"] = (parks, rows, trees)
    return _M["verde"]


def in_park(x, y):
    parks, _, _ = verde()
    x = np.atleast_1d(np.asarray(x, np.float64))
    y = np.atleast_1d(np.asarray(y, np.float64))
    m = np.zeros(x.shape, bool)
    for p in parks:
        xs = [q[0] for q in p]
        ys = [q[1] for q in p]
        sel = (x >= min(xs)) & (x <= max(xs)) & (y >= min(ys)) & (y <= max(ys))
        if sel.any():
            m[sel] |= _pip(x[sel], y[sel], p)
    return m


def tree_points(blds):
    """Alberi: filari OSM (passo 8 m) + parchi (griglia 10 m con scarto casuale), fuori da edifici, vie e piazza."""
    parks, rows, trees = verde()
    rng = np.random.default_rng(7)
    pts = list(trees)
    for r in rows:
        for a, b in zip(r[:-1], r[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            for k in range(int(L // 8.0) + 1):
                t = k * 8.0 / max(L, 1e-6)
                pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    gx, gy = np.meshgrid(np.arange(-R_CITY, R_CITY, 10.0), np.arange(-R_CITY, R_CITY, 10.0))
    gx = gx.ravel() + rng.uniform(-3.5, 3.5, gx.size)
    gy = gy.ravel() + rng.uniform(-3.5, 3.5, gy.size)
    sel = in_park(gx, gy) & (rng.uniform(0, 1, gx.size) < 0.75)
    pts += list(zip(gx[sel].tolist(), gy[sel].tolist()))
    P = np.array(pts) if pts else np.zeros((0, 2))
    if len(P) == 0:
        return P
    ok = np.hypot(P[:, 0], P[:, 1]) < R_CITY - 6.0
    ok &= ~((P[:, 0] > CORE[0] - 4) & (P[:, 0] < CORE[1] + 4) & (P[:, 1] > CORE[2] - 4) & (P[:, 1] < CORE[3] + 4))
    jj, ii = _cell(P[:, 0], P[:, 1])
    near = np.zeros(len(P), bool)
    for dj in (-2, -1, 0, 1, 2):
        for di in (-2, -1, 0, 1, 2):
            j2 = np.clip(jj + dj, 0, _M["floor"].shape[0] - 1)
            i2 = np.clip(ii + di, 0, _M["floor"].shape[1] - 1)
            near |= _M["floor"][j2, i2] | _M["occ"][j2, i2]
    ok &= ~near
    _, land = real_z(P[:, 0], P[:, 1])
    ok &= land
    for b in blds:
        ok &= ~_pip(P[:, 0], P[:, 1], b["pts"])
    return P[ok]


TREE_TINTS = [(0.30, 0.42, 0.22), (0.26, 0.38, 0.20), (0.34, 0.44, 0.24), (0.24, 0.34, 0.19)]


def _tree(M, x, y, z0, rng, mat, lod):
    h = rng.uniform(7.0, 12.0)
    rc = rng.uniform(2.6, 4.2)
    n = 6 if lod < 2 else 4
    a0 = rng.uniform(0, math.pi)
    ring = [(x + rc * math.cos(a0 + 2 * math.pi * k / n), y + rc * math.sin(a0 + 2 * math.pi * k / n), z0 + h * 0.55) for k in range(n)]
    top = (x, y, z0 + h)
    bot = (x, y, z0 + 1.2)
    col = TREE_TINTS[int(rng.integers(len(TREE_TINTS)))]
    uv = (2.0 / 1024, 2.0 / 1024)
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        M.tri([a, b, top], [uv] * 3, mat, col)
        M.tri([b, a, bot], [uv] * 3, mat, tuple(c * 0.7 for c in col))


def build_citta(lods=(0, 1, 2)):
    coll = _coll()
    for o in [o for o in coll.objects if o.name.startswith("SM_Verdi_CittaBassa_")]:   # pezzi generati da questo script
        me = o.data
        bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    blds, stats = select_buildings()
    quads = _ground_quads()
    trees = tree_points(blds)
    stats["alberi"] = len(trees)
    mfac = _mat_facciate()
    masf = bpy.data.materials["M_Garibaldi_Asfalto"]
    mprato = bpy.data.materials["M_Morin_Prato"]
    tiles = {}
    for q in quads:
        cx = sum(p[0] for p in q) / 4
        cy = sum(p[1] for p in q) / 4
        tiles.setdefault(tile_of(cx, cy), dict(q=[], b=[], t=[]))["q"].append(q)
    for b in blds:
        tiles.setdefault(tile_of(*b["c"]), dict(q=[], b=[], t=[]))["b"].append(b)
    for p in trees:
        tiles.setdefault(tile_of(*p), dict(q=[], b=[], t=[]))["t"].append(p)
    # tessere quasi vuote (solo un lembo di suolo sul bordo): unite alla vicina verso il centro (meno attori, sfera sempre piccola)
    for key in sorted(tiles):
        t = tiles[key]
        if len(t["q"]) * 2 + len(t["b"]) * 30 + len(t["t"]) * 12 >= 400:
            continue
        i, j = key
        cands = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + di, j + dj) in tiles]
        cands = [c for c in cands if math.hypot(c[0] - 2.5, c[1] - 2.5) < math.hypot(i - 2.5, j - 2.5)] or cands
        if not cands:
            continue
        dst = max(cands, key=lambda c: len(tiles[c]["q"]))
        for k in ("q", "b", "t"):
            tiles[dst][k] += t[k]
        del tiles[key]
    # materiale del suolo per quadrilatero: mare (dipinto, M_Fondale_Colline), parco (prato), altrimenti asfalto
    allq = [q for t in tiles.values() for q in t["q"]]
    cxs = np.array([sum(p[0] for p in q) / 4 for q in allq])
    cys = np.array([sum(p[1] for p in q) / 4 for q in allq])
    _, landq = real_z(cxs, cys)
    parkq = in_park(cxs, cys)
    kind = {id(q): ("mare" if not landq[k] else ("prato" if parkq[k] else "asfalto")) for k, q in enumerate(allq)}
    stats["suolo"] = {k: int(sum(1 for v in kind.values() if v == k)) for k in ("mare", "prato", "asfalto")}
    rep = {}
    for (i, j), t in sorted(tiles.items()):
        base = tile_name(i, j)
        for lod in lods:
            M = Mesh()
            for q in t["q"]:
                kd = kind[id(q)]
                if kd == "mare":
                    px = [p[0] + VERDI_PROJ[0] for p in q]
                    py = [p[1] + VERDI_PROJ[1] for p in q]
                    sec = _sector_of(sum(px) / 4, sum(py) / 4)
                    u, v = mf.uv_polar(np.array(px), np.array(py), sec)
                    M.quad(q, list(zip(u.tolist(), v.tolist())), _mat_colline(sec))
                else:
                    sc = 6.0 if kd == "asfalto" else 4.0
                    M.quad(q, [(p[0] / sc, p[1] / sc) for p in q], masf if kd == "asfalto" else mprato)
            rng = np.random.default_rng(1000 + 10 * i + j)
            for k, (x, y) in enumerate(t["t"]):
                if lod == 1 and k % 2:
                    rng.uniform(); continue
                if lod == 2 and k % 4:
                    rng.uniform(); continue
                z0 = float(ground_z(np.array([x]), np.array([y]))[0][0])
                _tree(M, x, y, z0, rng, mfac, lod)
            for b in t["b"]:
                if lod == 2 and b["area"] < 80 and b["top"] - b["base"] < 12:
                    continue
                pts = b["pts"]
                if lod > 0 and len(pts) > 4:
                    p2 = mf._simplify_ring(pts, 3.0 if lod == 1 else 6.0)
                    pts = p2 if len(p2) >= 3 else pts
                v_, f_, uv_, c_ = mf._building_geom(dict(pts=pts, base=b["base"], top=b["top"]), b["tint"], b["roof"])
                M.add_geom(v_, f_, uv_, c_, mfac)
            name = base + ("" if lod == 0 else f"_LOD{lod}")
            o = M.finish(name, coll, hidden=lod > 0)
            rep[name] = dict(tris=len(o.data.polygons), edifici=len(t["b"]), quads=len(t["q"]), alberi=len(t["t"]))
    return rep, stats


# ---------------------------------------------------------------------------------------------------------------
# c) colline compresse
# ---------------------------------------------------------------------------------------------------------------
MORIN_THETA = 55.0                  # direzione media della zona Morin vista da T (theta 38-72 gradi, verificata in morin_points)
MORIN_HALF = 25.0
SKIRT = 40.0


def sectors():
    """Settori (a0, ampiezza) in gradi: 10 gradi entro +-70 dalla direzione della passeggiata (raggio d'ingombro piccolo), 20 altrove."""
    tm = MORIN_THETA
    out = [(tm - 70.0 + 10.0 * k, 10.0) for k in range(14)]
    b = tm + 70.0
    while b + 20.0 <= tm - 70.0 + 360.0 + 1e-6:
        out.append((b, 20.0))
        b += 20.0
    out = [(((a0 + 180.0) % 360.0) - 180.0, w) for a0, w in out]
    return sorted(out)


def r_out(theta, r_min):
    """Raggio esterno: R_OUT_MAX ovunque, r_min nella direzione della passeggiata (theta_m), raccordo coseno di +-75 gradi."""
    tm = MORIN_THETA
    d = abs((math.degrees(theta) - tm + 180.0) % 360.0 - 180.0)
    d = max(0.0, d - MORIN_HALF)          # plateau: tutta la zona Morin (theta 38-72 gradi) + margine
    w = 0.5 * (1 + math.cos(math.pi * min(d, 60.0) / 60.0)) if d < 60.0 else 0.0
    return R_OUT_MAX - (R_OUT_MAX - r_min) * w


def _d_to_r(d, ro):
    L = math.log(1 + (D_MAX - R_CITY) / COMP_S)
    return R_CITY + (ro - R_CITY) * math.log(1 + (d - R_CITY) / COMP_S) / L


def build_colline(r_min=520.0, lods=(0, 1, 2), step_deg=(1.0, 2.0, 5.0)):
    global MORIN_THETA
    coll = _coll()
    if MORIN_THETA is None:
        MORIN_THETA = morin_theta()
    for o in [o for o in coll.objects if o.name.startswith("SM_Verdi_Colline_")]:   # pezzi generati da questo script
        me = o.data
        bpy.data.objects.remove(o)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    rep = {}
    for s, (a0, sw) in enumerate(sectors()):
        name0 = f"SM_Verdi_Colline_{s + 1:02d}"
        for lod in lods:
            st = step_deg[lod]
            nc = int(round(sw / st))
            angs = [math.radians(a0 + sw * k / nc) for k in range(nc + 1)]
            G = []
            for d in D_ROWS:
                row = []
                for a in angs:
                    ro = r_out(a, r_min)
                    r = _d_to_r(d, ro)
                    x, y = r * math.cos(a), r * math.sin(a)
                    px, py = VERDI_PROJ[0] + d * math.cos(a), VERDI_PROJ[1] + d * math.sin(a)
                    if d == D_ROWS[0]:
                        z = float(ground_z(np.array([x]), np.array([y]))[0][0])
                    else:
                        zr, land = real_z(np.array([px - VERDI_PROJ[0]]), np.array([py - VERDI_PROJ[1]]))
                        z = EYE + (float(zr[0]) - EYE) * r / d
                    row.append((x, y, z, px, py))
                G.append(row)
            # gonne: interna (sotto il suolo della citta') ed esterna (verso il basso)
            inner = [(p[0] * (R_CITY - 1.0) / R_CITY, p[1] * (R_CITY - 1.0) / R_CITY, p[2] - 6.0, p[3], p[4]) for p in G[0]]
            outer = []
            for p in G[-1]:
                rr = math.hypot(p[0], p[1])
                outer.append((p[0] * (rr + 3.0) / rr, p[1] * (rr + 3.0) / rr, min(p[2], 0.0) - SKIRT, p[3], p[4]))
            G = [inner] + G + [outer]
            M = Mesh()
            for a in range(len(G) - 1):
                for k in range(nc):
                    q = [G[a][k], G[a][k + 1], G[a + 1][k + 1], G[a + 1][k]]
                    sec = _sector_of(sum(p[3] for p in q) / 4, sum(p[4] for p in q) / 4)
                    u, v = mf.uv_polar(np.array([p[3] for p in q]), np.array([p[4] for p in q]), sec)
                    M.quad([(p[0], p[1], p[2]) for p in q], list(zip(u.tolist(), v.tolist())), _mat_colline(sec))
            name = name0 + ("" if lod == 0 else f"_LOD{lod}")
            o = M.finish(name, coll, hidden=lod > 0)
            for pg in o.data.polygons:
                pg.use_smooth = True
            # normali verso l'alto/centro
            o.data.update()
            rep[name] = dict(tris=len(o.data.polygons), a0=a0, a1=a0 + sw)
    _fix_normals([o for o in coll.objects if o.name.startswith("SM_Verdi_Colline_")])
    return rep


def _fix_normals(objs):
    for o in objs:
        me = o.data
        flip = []
        for p in me.polygons:
            c = p.center
            want = np.array([-c.x, -c.y, 0.0])
            want = want / (np.linalg.norm(want) + 1e-9) * 0.3 + np.array([0, 0, 1.0])
            if np.dot(np.array(p.normal), want) < 0:
                flip.append(p.index)
        if flip:
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in flip])
            bm.to_mesh(me)
            bm.free()
            me.update()


def _fix_normals_city():
    """Suolo della citta': normali verso l'alto (gli edifici escono gia' orientati da _building_geom)."""
    pass


# ---------------------------------------------------------------------------------------------------------------
# verifica delle distanze di taglio
# ---------------------------------------------------------------------------------------------------------------
def morin_points():
    """Punti della zona Morin in UE (uu): spawn, fine passeggiata, faro + griglia della zona giocabile e del Molo Italia."""
    pts = {"spawn": (1700, -9700, 200), "fine_passeggiata": (56300, -10600, 200), "faro": (67860, 32710, 732)}
    k = 0
    for X in range(-1000, 57001, 2000):
        for Y in range(-15000, 20001, 2500):
            for Z in (0, 1500):
                pts[f"griglia UE ({X}; {Y}; {Z})"] = (X, Y, Z)
                k += 1
    for t in np.linspace(0, 1, 15):
        pts[f"molo1_{t:.2f}"] = (57000, -8000 + t * 28400, 300)
        pts[f"molo2_{t:.2f}"] = (57000 + t * 10860, 20400 + t * 12310, 300)
    pts["ponte_antenna"] = (0, 6000, 3500)
    pts["garibaldi_T"] = (27500, -150000, 30000)
    return {k: ue_to_local(*v) for k, v in pts.items()}


def morin_theta():
    P = np.array(list(morin_points().values()))
    P = P[np.hypot(P[:, 0], P[:, 1]) < 2000]
    d = np.hypot(P[:, 0], P[:, 1])
    i = np.argmin(d)
    return math.degrees(math.atan2(P[i, 1], P[i, 0]))


def piazza_points():
    pts = []
    for x in np.arange(-140, 141, 10):
        for y in np.arange(-50, 46, 8):
            for z in (1.8, 32.0):
                pts.append((x, y, z))
    return np.array(pts)


def _bounds(o):
    V = np.array([tuple(v.co) for v in o.data.vertices])
    lo, hi = V.min(axis=0), V.max(axis=0)
    c = (lo + hi) / 2
    R = float(np.max(np.linalg.norm(V - c, axis=1)))
    return c, R, lo, hi


def check_cull(names=None):
    """Per ogni pezzo: dmax = distanza massima (dai punti della piazza al centro della sfera d'ingombro), dmin = minima distanza
    (punti Morin) al centro meno il raggio. Distanza di taglio consigliata = dmax arrotondata per eccesso a 50 m (il pezzo si disegna
    da ogni punto della piazza sia che UE misuri dal centro sia dal bordo della sfera); ok se <= dmin - 50 m."""
    Mp = np.array(list(morin_points().values()))
    names_m = list(morin_points().keys())
    Pp = piazza_points()
    rep = {}
    objs = names or [o.name for o in bpy.data.objects if o.type == "MESH" and "_LOD" not in o.name and (
        o.name.startswith("SM_Verdi_CittaBassa_") or o.name.startswith("SM_Verdi_Colline_") or o.name.endswith("_Case"))]
    for nm in sorted(objs):
        o = bpy.data.objects[nm]
        c, R, lo, hi = _bounds(o)
        dmax = float(np.max(np.linalg.norm(Pp - c, axis=1)))
        dm = np.linalg.norm(Mp - c, axis=1) - R
        i = int(np.argmin(dm))
        cull = math.ceil(dmax / 50.0) * 50.0
        rep[nm] = dict(c=c.round(1).tolist(), R=round(R, 1), dmax=round(dmax, 1), dmin=round(float(dm[i]), 1),
                       dmin_pt=names_m[i], cull=cull, ok=bool(cull <= dm[i] - 50.0),
                       margine=round(float(dm[i]) - cull, 1),
                       named={k: round(float(np.linalg.norm(np.array(morin_points()[k]) - c) - R), 1)
                              for k in ("spawn", "fine_passeggiata", "faro")},
                       size=(hi - lo).round(1).tolist())
    return rep


def tri_count(name):
    o = bpy.data.objects.get(name)
    if o is None:
        return None
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def write_csv(rep, path=None):
    path = path or f"{EXPDIR}/verdi_anello_posizioni.csv"
    ax, ay, az = to_ue(0.0, 0.0, 0.0)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["asset", "nome", "ue_x", "ue_y", "ue_z", "ue_yaw", "scala", "LDMaxDrawDistance_uu", "tri_lod0", "tri_lod1",
                    "tri_lod2", "centro_sfera_ue", "raggio_sfera_m", "dist_max_piazza_m", "dist_min_morin_m(meno raggio)",
                    "punto_morin_piu_vicino", "margine_m", "collisione", "nota"])
        for nm, r in sorted(rep.items()):
            cu = to_ue(*r["c"])
            if nm.endswith("_Case"):
                coll, note = "UCX (dai fondali)", "sostituisce il fondale intero (togliere 'Nascosto nel gioco' solo a questo)"
            else:
                coll, note = "nessuna (NoCollision)", "fondale irraggiungibile"
            w.writerow([nm, nm.replace("SM_", ""), ax, ay, az, 0.0, 1.0, int(r["cull"] * 100), tri_count(nm),
                        tri_count(nm + "_LOD1"), tri_count(nm + "_LOD2"),
                        f"({cu[0]:.0f}; {cu[1]:.0f}; {cu[2]:.0f})", r["R"], r["dmax"], r["dmin"], r["dmin_pt"], r["margine"],
                        coll, note])
    return path


# ---------------------------------------------------------------------------------------------------------------
# export (preset CLAUDE.md §4 via morin_export, come verdi_export: LOD0 con Embed Textures; LOD1/2 con rotazione cotta)
# ---------------------------------------------------------------------------------------------------------------
def asset_names():
    out = ["SM_Verdi_Fondale_Chiodo_Case", "SM_Verdi_Fondale_Veneto_Case"]
    out += sorted(o.name for o in bpy.data.objects if o.type == "MESH" and "_LOD" not in o.name and (
        o.name.startswith("SM_Verdi_CittaBassa_") or o.name.startswith("SM_Verdi_Colline_")))
    return out


def export_all(overwrite=False, names=None):
    import importlib
    import morin_export
    importlib.reload(morin_export)
    names = names or asset_names()
    vis = {o.name: (o.hide_viewport, o.hide_get()) for o in bpy.context.scene.objects}
    for o in bpy.context.scene.objects:
        o.hide_viewport = False
        o.hide_set(False)
    bpy.context.view_layer.update()
    preset = dict(morin_export.FBX_PRESET)
    reps = []
    try:
        for nm in names:
            for lod in (0, 1, 2):
                on = nm if lod == 0 else f"{nm}_LOD{lod}"
                if lod:
                    morin_export.FBX_PRESET["embed_textures"] = False
                    morin_export.FBX_PRESET["path_mode"] = "STRIP"
                else:
                    morin_export.FBX_PRESET.update(preset)
                r = morin_export.export_fbx([bpy.data.objects[on]], f"{EXPDIR}/{on}.fbx", mode="asset", overwrite=overwrite,
                                            include_ucx=(lod == 0 and nm.endswith("_Case")), bake_rotation=(lod > 0),
                                            verbose=False)
                reps.append(r)
    finally:
        morin_export.FBX_PRESET.clear()
        morin_export.FBX_PRESET.update(preset)
        for n, (hv, hg) in vis.items():
            o = bpy.data.objects.get(n)
            if o is not None:
                o.hide_viewport = hv
                o.hide_set(hg)
    return reps
