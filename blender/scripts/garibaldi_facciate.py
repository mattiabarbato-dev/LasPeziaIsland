"""garibaldi_facciate.py — facciate della Piazza Garibaldi (A-H + facciate laterali delle vie), LOD0/1/2 e UCX (2026-11-25).

Scheda: ref/piazza_garibaldi.md §2 (fronti), §4 (piani, colori, piano terra), §9 (nomi-parodia, niente alcol/tabacco).
Impronte: ref/piazza_garibaldi/piazza_garibaldi_osm_locale.geojson (© OpenStreetMap contributors, ODbL), terna locale
(origine al centro della fontana, X az 41,3°, Y az 311,3°). Le "catene" sono i lati degli edifici che guardano la piazza e
i tratti di via, in ordine antiorario dell'edificio: normale esterna n = (dy, -dx).

Ogni casa e' un asset SM_Garibaldi_Facciata_<Nome> con origine (0,0,0) della terna locale: in UEFN si posa tutto in (0,0,0)
del punto scelto per la piazza (solo traslazione, yaw 0).

    import garibaldi_facciate as gf; importlib.reload(gf)
    gf.build_all()          # LOD0, LOD1, LOD2 + UCX nella collezione GARIBALDI_Facciate
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import garibaldi_tex as gt

COLL = "GARIBALDI_Facciate"
PI = math.pi

# ---------------------------------------------------------------------------------------------------------------
# catene (vertici OSM semplificati, scheda §2) e case
# ---------------------------------------------------------------------------------------------------------------
CHAINS = {
    "F": [(-46.2, 12.3), (-14.33, 14.04), (-14.88, 26.33), (-15.4, 40.4)],          # Viale (N) -> piazza (O) -> Via Torino (O)
    "G": [(-5.1, 52.3), (-3.89, 27.46), (14.89, 28.66), (20.4, 44.9)],             # Via Torino (E) -> piazza (NO) -> Via Fiume (O)
    "H": [(29.1, 33.0), (21.41, 10.02), (32.6, 6.2), (40.1, 2.5)],                  # Via Fiume (E) -> piazza (N) -> Spallanzani (N)
    "NE": [(29.1, -11.4), (15.22, -6.87), (10.78, -20.61), (8.33, -27.82), (3.36, -42.31), (14.6, -45.8)],  # A, B, C
    "D": [(16.2, -54.0), (0.87, -49.02), (-2.11, -57.9), (-4.6, -65.6)],             # D'Isengard (S) -> testata -> Prione (E)
    "E": [(-17.5, -74.3), (-11.14, -56.11), (-12.9, -15.1), (-46.9, -17.0)],         # Prione (O) -> fronte SO -> Viale (S)
}

# stili: H = quota della sommita' del cornicione; PT = altezza del piano terra; nf piani sopra il PT
_BASE = dict(col="Giallo", H=19.0, PT=5.0, nf=4, bay=3.3, win_w=1.1, win_h=2.1, sill=0.9, shutter="Verde",
             glass=0.15, open=0.25, frame="stucco", ped={}, balc={}, marcapiani=True, trim="stucco",
             pt="rett", pt_base="zoccolo", pt_w=2.3, pt_h=3.4, pt_cells=("vetrina", "vetrina", "portoncino"),
             cantonali=None, lesene=False, attic=None, cornice="plaster", seed=0)


def S(**kw):
    d = dict(_BASE)
    d.update(kw)
    return d


STYLES = {
    # A: bianco, persiane arancio-terracotta, balconi a colonnine al 1°-3° piano centrali, portoni ad arco con lunetta [F]
    # v2 (2026-11-25, foto ref/foto/piazza_garibaldi/oggetti.png [SV], civici 23/24): piano terra in bugnato liscio crema
    "A": S(col="Bianco", H=19.2, shutter="Arancio", frame="stucco", ped={1: "cap"},
           balc={1: "balaustra_c", 2: "balaustra_c", 3: "balaustra_c"}, pt="arco", pt_base="Bugnato_Crema", pt_w=2.0, pt_h=4.2,
           pt_cells=("arco_vetrina", "arco_portone", "arco_vetrina"), cantonali="stucco", seed=1,
           # v3 (2026-11-25, oggetti.png [SV]): archi con cornice in marmo bianco in rilievo, imposte, chiave e mensola fino al
           # fascione; basamento grigio h 0,70; civico 23 = lunetta in ferro battuto + serranda, civico 24 = cancello dorato.
           # pt_special: (lato della catena NE, indice del vano nel lato) -> cella dell'atlante ArchiA
           arch_frame=True, zoccolo_pt=0.70, pt_special={(1, 0): "serranda23", (1, 1): "cancello24"}),
    # B: Liberty avorio, loggia continua al 1° piano, finestre con cimasa, tende verdi [F]
    "B": S(col="Avorio", H=19.5, shutter="Marrone", glass=0.5, open=0.2, ped={1: "curve", 2: "cap", 3: "cap"},
           balc={1: "loggia_balaustra", 3: "ferro_c"}, pt="arco", pt_w=2.0, pt_h=3.9, pt_cells=("arco_vetrina",),
           tendine=True, seed=2),
    # C: rosa-salmone chiaro, cornici bianche, balconi in ferro [F di sbieco, S]
    "C": S(col="Rosa", H=18.6, shutter="Verde", frame="stucco", balc={1: "ferro_c", 2: "ferro_c", 3: "ferro"}, seed=3),
    # D: testata non fotografata [S]
    "D": S(col="Giallo", H=19.0, shutter="Verde", balc={1: "ferro_c", 2: "ferro_c"}, seed=4),
    # E1: ocra-albicocca, persiane verdi, bugnato grigio con archi e lunette a tenda [F]
    "E1": S(col="Ocra", H=19.5, shutter="Verde", frame="plaster", balc={1: "ferro", 2: "ferro_c", 3: "ferro_c"},
            pt="arco", pt_base="Bugnato_Grigio", pt_w=2.3, pt_h=4.0, pt_cells=("arco_vetrina", "arco_portone", "arco_vetrina"),
            cantonali="pietra_scura", lunette=True, seed=5),
    # E2: arancio-salmone con cornici bianche e persiane verdi [F]
    "E2": S(col="Arancio", H=19.0, shutter="Verde", frame="stucco", balc={1: "ferro_c", 2: "ferro_c"}, seed=6),
    # E3: giallo chiaro, angolo sul Viale (Caffe' Romolo) [F]
    "E3": S(col="Giallo", H=18.8, shutter="Verde", frame="stucco", balc={1: "ferro", 2: "ferro_c", 3: "ferro_c"},
            cantonali="stucco", seed=7),
    "E4": S(col="Rosa", H=18.0, shutter="Verde", balc={1: "ferro_c", 2: "ferro_c"}, seed=8),
    # F: grigio-beige, PT+5, bugnato grigio, persiane grigie, balconi in ferro ai piani 1-3 [F]
    "F": S(col="Grigio", H=22.8, nf=5, shutter="Grigia", frame="pietra", trim="pietra", ped={1: "cap"},
           balc={1: "ferro", 2: "ferro_c", 3: "ferro_c"}, pt="rett", pt_base="Bugnato_Grigio", pt_w=2.4, pt_h=3.6,
           pt_cells=("vetrina", "vetrina", "portoncino"), seed=9),
    # G: crema/paglierino, lesene e cornici grigio-pietra, timpani al 1° piano, attico; bugnato in arenaria con 7+ archi [F]
    "G": S(col="Paglierino", H=20.0, PT=5.4, nf=4, fh=3.45, shutter="Grigia", frame="pietra", trim="pietra",
           ped={1: "alt", 2: "cap"}, balc={1: "ferro_c", 2: "ferro_c", 3: "ferro_c"}, pt="arco", pt_base="Bugnato_Arenaria",
           pt_w=2.6, pt_h=4.4, pt_cells=("arco_vetrina", "arco_portone", "arco_vetrina", "arco_vetrina"),
           cantonali="pietra", lesene=True, attic=2.4, cornice="pietra", seed=10),
    # H: ocra-pesca, persiane verdi, balconcini in ferro, cantonale bianco, negozi con tende bianche [F]
    "H": S(col="Pesca", H=19.0, shutter="Verde", balc={1: "ferro_c", 2: "ferro_c", 3: "ferro_c"}, cantonali="stucco",
           pt_cells=("vetrina", "serranda", "vetrina"), seed=11),
    # H2 (Via Fiume, lato E): PT + 5 piani piu' bassi [F]
    "H2": S(col="Giallo", H=19.6, nf=5, shutter="Verde", balc={1: "ferro", 2: "ferro_c", 4: "ferro_c"}, seed=12),
    # case di contorno sulle vie [S]: colori dalla gamma della piazza
    "VialeN1": S(col="Pesca", H=18.5, shutter="Verde", balc={1: "ferro_c", 2: "ferro_c"}, seed=13),
    "VialeN2": S(col="Giallo", H=19.5, shutter="Marrone", balc={1: "ferro", 3: "ferro_c"}, seed=14),
    "TorinoO": S(col="Ocra", H=18.5, shutter="Verde", balc={1: "ferro_c", 2: "ferro_c", 3: "ferro_c"}, seed=15),
    "SpallN": S(col="Avorio", H=17.0, shutter="Grigia", balc={1: "ferro_c"}, seed=16),
    "PrioneO": S(col="Ocra", H=19.0, shutter="Verde", frame="stucco", balc={1: "ferro_c", 2: "ferro_c", 3: "ferro"},
                 cantonali="stucco", seed=17),
}

# case: nome -> (catena, s0, s1, stile)
HOUSES = {
    "VialeN1": ("F", 0.0, 10.5, "VialeN1"),
    "VialeN2": ("F", 10.5, 21.5, "VialeN2"),
    "F_Viale": ("F", 21.5, 31.9, "F"),
    "F_Piazza": ("F", 31.9, 44.2, "F"),
    "TorinoO": ("F", 44.2, 58.3, "TorinoO"),
    "G_Torino": ("G", 0.0, 24.8, "G"),
    "G_Piazza": ("G", 24.8, 43.6, "G"),
    "G_Fiume": ("G", 43.6, 60.8, "G"),
    "FiumeE": ("H", 0.0, 9.9, "H2"),
    "H_Piazza": ("H", 9.9, 24.2, "H"),
    "H_Spallanzani": ("H", 24.2, 36.0, "H"),
    "SpallanzaniN": ("H", 36.0, 44.4, "SpallN"),
    "A_Spallanzani": ("NE", 0.0, 14.6, "A"),
    "A_Piazza": ("NE", 14.6, 29.04, "A"),
    "B": ("NE", 29.04, 36.65, "B"),
    "C_Piazza": ("NE", 36.65, 51.97, "C"),
    "C_Isengard": ("NE", 51.97, 63.7, "C"),
    "D_Isengard": ("D", 0.0, 16.1, "D"),
    "D_Piazza": ("D", 16.1, 33.6, "D"),
    "PrioneO": ("E", 0.0, 19.27, "PrioneO"),
    "E1": ("E", 19.27, 37.3, "E1"),
    "E2": ("E", 37.3, 47.3, "E2"),
    "E3": ("E", 47.3, 70.3, "E3"),
    "E4_Viale": ("E", 70.3, 94.4, "E4"),
}

# insegne e tende (scheda §9: nomi-parodia; niente alcol/tabacco, niente "BAR"). s = ascissa sulla catena.
# kind: tenda (a braccio, testo sulla mantovana), pannello (sul fascione del PT), bandiera (a bandiera, due facce), croce
SIGNS = {
    "E": [dict(s=8.9, w=3.2, kind="tenda", col="tenda_bianca", text="CAFFETTERIA B316", tcol="lett_nera"),
          dict(s=16.4, w=4.4, kind="pannello", col="insegna_nera", text="L'OROLOGIAIO IN RITARDO", tcol="oro"),
          dict(s=30.0, w=5.0, kind="pannello", col="insegna_bordeaux", text="PICCIONE PICCIONE DHABA", tcol="lett_bianca"),
          dict(s=39.2, w=3.6, kind="tenda", col="tenda_bianca", text="RUGGINE CALZATURE", tcol="lett_nera", p=2.2),
          dict(s=44.6, w=4.6, kind="tenda", col="tenda_bianca", text="GELATERIA SGOCCIOLONA", tcol="lett_rossa", p=3.6),
          dict(s=55.0, w=6.4, kind="tenda", col="tenda_bianca", text="CAFFÈ ROMOLO", tcol="lett_verde", p=3.8),
          dict(s=59.4, w=0.9, kind="bandiera", col="insegna_gialla", text="CAFFÈ\nROMOLO", tcol="lett_rossa", z=5.6),
          dict(s=77.0, w=4.2, kind="tenda", col="tenda_crema", text="SALUMERIA MERENDE", tcol="insegna_bordeaux", p=2.0),
          dict(s=87.3, w=4.0, kind="pannello", col="insegna_blu", text="PASSATA IMMOBILIARE", tcol="lett_bianca")],
    # v2 (2026-11-25): il tratto s 15-24 del fronte A e' quello di oggetti.png (civici 23/24, portone e cancello, nessuna tenda):
    # paninoteca e "C'era una Svolta" spostate sul lato di Via Spallanzani
    "NE": [dict(s=9.0, w=3.0, kind="tenda", col="tenda_bianca", text="MAH! PANINOTECA", tcol="lett_nera", p=2.0),
           dict(s=12.6, w=3.4, kind="pannello", col="insegna_bianca", text="C'ERA UNA SVOLTA", tcol="lett_blu"),
           dict(s=25.8, w=3.4, kind="tenda", col="tenda_rossa", text="MOZZABULLONI ORAFI", tcol="lett_bianca", p=1.8),
           dict(s=31.0, w=3.0, kind="tenda", col="tenda_verde", text="", tcol="lett_bianca", p=3.0),
           dict(s=34.8, w=3.0, kind="tenda", col="tenda_verde", text="", tcol="lett_bianca", p=3.0),
           dict(s=45.6, w=4.2, kind="tenda", col="tenda_crema", text="CAFFÈ POSTO RISERVATO", tcol="insegna_bordeaux", p=3.4),
           dict(s=50.0, w=3.2, kind="tenda", col="tenda_bianca", text="GELATERIA GUSTO MATTO", tcol="lett_rossa", p=2.6)],
    "F": [dict(s=26.6, w=4.2, kind="pannello", col="pietra", text="SANITARIA", tcol="lett_verde"),
          dict(s=33.0, w=0.9, kind="croce", z=5.4),
          dict(s=38.6, w=7.0, kind="pannello", col="pietra", text="FARMACIA BARACCHETTI", tcol="lett_verde")],
    "G": [dict(s=29.4, w=5.6, kind="pannello", col="insegna_blu", text="BANCA DEL SALVADANAIO", tcol="lett_bianca")],
    "H": [dict(s=6.8, w=4.6, kind="pannello", col="insegna_bianca", text="IMMOBILIARE GIANMATTONI", tcol="lett_blu"),
          dict(s=13.4, w=3.0, kind="tenda", col="tenda_bianca", text="", tcol="lett_nera", p=2.2),
          dict(s=17.0, w=3.0, kind="tenda", col="tenda_bianca", text="", tcol="lett_nera", p=2.2),
          dict(s=20.6, w=3.0, kind="tenda", col="tenda_bianca", text="", tcol="lett_nera", p=2.2),
          dict(s=26.8, w=3.2, kind="tenda", col="tenda_rossa", text="D'SENIOR SLOW FRIED", tcol="lett_bianca", p=2.0),
          dict(s=30.4, w=3.4, kind="pannello", col="insegna_blu", text="MR. LISCA ARTICOLI DA PESCA", tcol="lett_bianca"),
          dict(s=34.0, w=3.4, kind="pannello", col="insegna_gialla", text="DEPOSITO VALIGIE PESANTI", tcol="lett_nera")],
    "D": [dict(s=28.8, w=4.0, kind="tenda", col="tenda_righe", text="", tcol="lett_nera", p=1.6),
          dict(s=21.0, w=4.0, kind="pannello", col="insegna_nera", text="MODA SBOTTONATA", tcol="lett_bianca")],
}


# ---------------------------------------------------------------------------------------------------------------
# costruttore di mesh con materiali per nome
# ---------------------------------------------------------------------------------------------------------------
class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []

    def mi(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def face(self, pts, uvs, mat, want=None):
        pts = [Vector(p) for p in pts]
        if want is not None:
            nrm = Vector((0, 0, 0))
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                nrm.x += (a.y - b.y) * (a.z + b.z)
                nrm.y += (a.z - b.z) * (a.x + b.x)
                nrm.z += (a.x - b.x) * (a.y + b.y)
            if nrm.length < 1e-9:
                return None
            if nrm.dot(Vector(want)) < 0:
                pts = pts[::-1]
                uvs = uvs[::-1]
        vs = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self.mi(mat)
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv].uv = uv
        return f

    def finish(self, name, coll):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        o = bpy.data.objects.get(name)
        if o is None:
            o = bpy.data.objects.new(name, bpy.data.meshes.new(name))
            coll.objects.link(o)
        me = o.data
        me.materials.clear()
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(bpy.data.materials.get(m))
        for p in me.polygons:
            p.use_smooth = False
        me.update()
        if coll not in o.users_collection:
            coll.objects.link(o)
        o.location = (0, 0, 0)
        o.rotation_euler = (0, 0, 0)
        o.scale = (1, 1, 1)
        return o


def sw_uv(name, k=0):
    u0, v0, u1, v1 = gt.SW[name]
    cu, cv = (u0 + u1) / 2 / 8.0, (v0 + v1) / 2 / 8.0
    o = 0.04 / 8.0
    return [(cu - o, cv - o), (cu + o, cv - o), (cu + o, cv + o), (cu - o, cv + o)][k % 4]


def sw_uvs(name, n):
    return [sw_uv(name, i) for i in range(n)]


def reg_uv(reg, fu, fv, inset=0.01):
    u0, v0, u1, v1 = reg
    return ((u0 + inset + (u1 - u0 - 2 * inset) * fu) / 8.0, (v0 + inset + (v1 - v0 - 2 * inset) * fv) / 8.0)


# ---------------------------------------------------------------------------------------------------------------
# geometria della catena
# ---------------------------------------------------------------------------------------------------------------
class Chain:
    def __init__(self, pts):
        self.p = [Vector((x, y, 0)) for x, y in pts]
        self.cum = [0.0]
        for i in range(len(self.p) - 1):
            self.cum.append(self.cum[-1] + (self.p[i + 1] - self.p[i]).length)

    def edge(self, i):
        a, b = self.p[i], self.p[i + 1]
        t = (b - a).normalized()
        n = Vector((t.y, -t.x, 0))
        return a, t, n, (b - a).length

    def miter(self, i):
        """Vettore di miter al vertice i (spostamento per profondita' 1 lungo le normali)."""
        ns = []
        if i > 0:
            ns.append(self.edge(i - 1)[2])
        if i < len(self.p) - 1:
            ns.append(self.edge(i)[2])
        if len(ns) == 1:
            return ns[0]
        b = (ns[0] + ns[1])
        if b.length < 1e-6:
            return ns[0]
        b.normalize()
        c = max(0.35, b.dot(ns[0]))
        return b / c

    def portions(self, s0, s1):
        """Tratti di lato fra s0 e s1: (i, sa, sb) in ascissa locale del lato i."""
        out = []
        for i in range(len(self.p) - 1):
            a, b = self.cum[i], self.cum[i + 1]
            lo, hi = max(a, s0), min(b, s1)
            if hi - lo > 0.05:
                out.append((i, lo - a, hi - a))
        return out


def P(e, s, d, z):
    a, t, n, L = e
    return a + t * s + n * d + Vector((0, 0, z))


# ---------------------------------------------------------------------------------------------------------------
# testo (curve FONT di Blender convertite in mesh): cache per (testo, size, res)
# ---------------------------------------------------------------------------------------------------------------
_TXT = {}


def text_polys(text, size, res):
    key = (text, round(size, 3), res)
    if key in _TXT:
        return _TXT[key]
    cu = bpy.data.curves.new("TMP_Txt", "FONT")
    cu.body = text
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.space_line = 0.9
    cu.resolution_u = res
    cu.fill_mode = "BOTH"
    try:
        cu.font = bpy.data.fonts.get("Bfont Regular") or cu.font
    except Exception:
        pass
    ob = bpy.data.objects.new("TMP_Txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    polys = [[tuple(v.co) for v in f.verts] for f in bm.faces if f.normal.z > 0.5]
    xs = [p[0] for f in polys for p in f] or [0]
    ys = [p[1] for f in polys for p in f] or [0]
    bm.free()
    bpy.data.meshes.remove(me)
    _TXT[key] = (polys, (min(xs), max(xs), min(ys), max(ys)))
    return _TXT[key]


def put_text(B, text, origin, right, up, max_w, max_h, mat, lod):
    if lod >= 2 or not text:
        return
    lines = text.count("\n") + 1
    size = max_h / (lines * 0.95)
    polys, (x0, x1, y0, y1) = text_polys(text, 1.0, 2 if lod == 0 else 1)
    w, h = (x1 - x0) or 1, (y1 - y0) or 1
    k = min(max_w / w, max_h / h)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    nrm = right.cross(up)
    for f in polys:
        pts = [origin + right * ((p[0] - cx) * k) + up * ((p[1] - cy) * k) for p in f]
        B.face(pts, sw_uvs(mat, len(pts)), "M_Garibaldi_Dettagli", want=nrm)


# ---------------------------------------------------------------------------------------------------------------
# primitive di facciata (coordinate locali del lato: s lungo, d verso l'esterno, z in alto)
# ---------------------------------------------------------------------------------------------------------------
def wall_mat(st):
    return f"M_Garibaldi_Intonaco_{st['col']}"


def pt_mat(st):
    return f"M_Garibaldi_{st['pt_base']}" if st["pt_base"].startswith("Bugnato") else wall_mat(st)


def quad_wall(B, e, s_off, s0, s1, z0, z1, mat, d=0.0, scale=4.0):
    """Quad nel piano della facciata a profondita' d, UV in metri / scale (u continua lungo la catena)."""
    pts = [P(e, s0, d, z0), P(e, s1, d, z0), P(e, s1, d, z1), P(e, s0, d, z1)]
    uvs = [((s_off + s0) / scale, z0 / scale), ((s_off + s1) / scale, z0 / scale),
           ((s_off + s1) / scale, z1 / scale), ((s_off + s0) / scale, z1 / scale)]
    B.face(pts, uvs, mat, want=e[2])


def box_local(B, e, s0, s1, d0, d1, z0, z1, mat, faces=("f", "t", "b", "l", "r"), swatch=None, s_off=0.0):
    """Parallelepipedo allineato al lato. swatch: tassello dell'atlante, altrimenti UV mondo (intonaco)."""
    a, t, n, L = e
    up = Vector((0, 0, 1))
    F = {
        "f": ([(s0, d1, z0), (s1, d1, z0), (s1, d1, z1), (s0, d1, z1)], n),
        "t": ([(s0, d0, z1), (s1, d0, z1), (s1, d1, z1), (s0, d1, z1)], up),
        "b": ([(s0, d0, z0), (s1, d0, z0), (s1, d1, z0), (s0, d1, z0)], -up),
        "l": ([(s0, d0, z0), (s0, d1, z0), (s0, d1, z1), (s0, d0, z1)], -t),
        "r": ([(s1, d0, z0), (s1, d1, z0), (s1, d1, z1), (s1, d0, z1)], t),
        "k": ([(s0, d0, z0), (s1, d0, z0), (s1, d0, z1), (s0, d0, z1)], -n),
    }
    for k in faces:
        loc, want = F[k]
        pts = [P(e, *q) for q in loc]
        if swatch:
            uvs = sw_uvs(swatch, 4)
        else:
            if k in ("t", "b"):
                uvs = [((s_off + q[0]) / 4, q[1] / 4) for q in loc]
            elif k in ("l", "r"):
                uvs = [((s_off + q[0] + q[1]) / 4, q[2] / 4) for q in loc]
            else:
                uvs = [((s_off + q[0]) / 4, q[2] / 4) for q in loc]
        B.face(pts, uvs, mat if not swatch else "M_Garibaldi_Dettagli", want=want)


def trim(B, e, s0, s1, d0, d1, z0, z1, st, faces=("f", "t", "b", "l", "r"), s_off=0.0, kind=None):
    k = kind or st["trim"]
    if k == "plaster":
        box_local(B, e, s0, s1, d0, d1, z0, z1, wall_mat(st), faces=faces, s_off=s_off)
    else:
        box_local(B, e, s0, s1, d0, d1, z0, z1, None, faces=faces, swatch=k)


def arch_pts(cx, w, zs, nseg):
    r = w / 2
    return [(cx + r * math.cos(PI * (1 - k / nseg)), zs + r * math.sin(PI * (1 - k / nseg))) for k in range(nseg + 1)]


def opening(B, e, s_off, kind, x0, x1, z0, z1, depth, cell, lod, st, arch=False, nseg=8, mat="M_Garibaldi_Dettagli",
            asize=8.0, jamb_swatch=None):
    """Vano: spallette (se lod<2) e fondo con la cella dell'atlante. arch: z1 = sommita', imposta a z1 - w/2.
    v3: mat/asize per un atlante diverso (ArchiA, 4,4 m), jamb_swatch per spallette in marmo."""
    def reg_uv(reg, fu, fv, inset=0.01):
        u0, v0, u1, v1 = reg
        return ((u0 + inset + (u1 - u0 - 2 * inset) * fu) / asize, (v0 + inset + (v1 - v0 - 2 * inset) * fv) / asize)
    a, t, n, L = e
    w = x1 - x0
    wm = pt_mat(st) if kind == "pt" else wall_mat(st)
    d = -depth if lod < 2 else 0.012
    if arch:
        zs = z1 - w / 2
        ap = arch_pts((x0 + x1) / 2, w, zs, nseg)
        outline = [(x0, z0), (x1, z0)] + ap[::-1][:-1] + [(x0, zs)][:0]
        # contorno in senso antiorario visto da fuori: basso sx, basso dx, arco da dx a sx
        outline = [(x0, z0), (x1, z0)] + list(reversed(ap))
    else:
        outline = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    # spallette
    if lod < 2:
        m = len(outline)
        for i in range(m):
            p0, p1 = outline[i], outline[(i + 1) % m]
            if abs(p0[0] - p1[0]) < 1e-6 and abs(p0[1] - p1[1]) < 1e-6:
                continue
            q = [P(e, p0[0], 0, p0[1]), P(e, p1[0], 0, p1[1]), P(e, p1[0], d, p1[1]), P(e, p0[0], d, p0[1])]
            # normale verso l'interno del vano
            mid = Vector(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2))
            cen = Vector(((x0 + x1) / 2, (z0 + z1) / 2 if not arch else (z0 + z1 - w / 2) / 2))
            dv = cen - mid
            want = t * dv.x + Vector((0, 0, dv.y))
            uvs = [((s_off + p0[0]) / 4, (p0[1]) / 4), ((s_off + p1[0]) / 4, p1[1] / 4),
                   ((s_off + p1[0] + depth) / 4, (p1[1] + depth) / 4), ((s_off + p0[0] + depth) / 4, (p0[1] + depth) / 4)]
            if jamb_swatch:
                B.face(q, sw_uvs(jamb_swatch, 4), "M_Garibaldi_Dettagli", want=want)
            else:
                B.face(q, uvs, wm, want=want)
    # fondo
    reg = cell
    if arch:
        zs = z1 - w / 2
        h = z1 - z0
        fs = gt.ARCO_SPRING

        def fv(z):
            return fs * (z - z0) / (zs - z0) if z <= zs + 1e-6 else fs + (1 - fs) * (z - zs) / (w / 2)

        rect = [(x0, z0), (x1, z0), (x1, zs), (x0, zs)]
        B.face([P(e, x, d, z) for x, z in rect], [reg_uv(reg, (x - x0) / w, fv(z)) for x, z in rect],
               mat, want=n)
        ap = arch_pts((x0 + x1) / 2, w, zs, nseg)
        B.face([P(e, x, d, z) for x, z in ap], [reg_uv(reg, (x - x0) / w, fv(z)) for x, z in ap],
               mat, want=n)
    else:
        rect = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        B.face([P(e, x, d, z) for x, z in rect], [reg_uv(reg, (x - x0) / w, (z - z0) / (z1 - z0)) for x, z in rect],
               "M_Garibaldi_Dettagli", want=n)


ARCH_FW = 0.17      # v3: larghezza della cornice in marmo degli archi (fronte A)
ARCH_FD = 0.05      # aggetto


def arch_frame(B, e, x0, x1, z0, z1, PT, lod, nseg):
    """v3: cornice in marmo bianco in rilievo attorno a un arco (stipiti, archivolto, imposte), chiave e mensola fino al fascione
    [F oggetti.png]. LOD2: solo le facce frontali."""
    a, t, n, L = e
    fw, fd = ARCH_FW, ARCH_FD
    w = x1 - x0
    r = w / 2
    xc = (x0 + x1) / 2
    zs = z1 - r
    up = Vector((0, 0, 1))
    full = lod < 2
    sw = "marmo"
    # stipiti
    trim(B, e, x0 - fw, x0, 0.0, fd, z0, zs, None, faces=("f", "l", "r") if full else ("f",), kind=sw)
    trim(B, e, x1, x1 + fw, 0.0, fd, z0, zs, None, faces=("f", "l", "r") if full else ("f",), kind=sw)
    # imposte (leggermente piu' sporgenti)
    for (sa_, sb_) in ((x0 - fw - 0.04, x0 + 0.02), (x1 - 0.02, x1 + fw + 0.04)):
        trim(B, e, sa_, sb_, 0.0, fd + 0.025, zs - 0.07, zs + 0.05, None, faces=("f", "t", "b", "l", "r") if full else ("f",), kind=sw)
    # archivolto
    for k in range(nseg):
        a0 = PI * (1 - k / nseg)
        a1 = PI * (1 - (k + 1) / nseg)
        ci = [(xc + r * math.cos(aa), zs + r * math.sin(aa)) for aa in (a0, a1)]
        co = [(xc + (r + fw) * math.cos(aa), zs + (r + fw) * math.sin(aa)) for aa in (a0, a1)]
        B.face([P(e, ci[0][0], fd, ci[0][1]), P(e, ci[1][0], fd, ci[1][1]), P(e, co[1][0], fd, co[1][1]), P(e, co[0][0], fd, co[0][1])],
               sw_uvs(sw, 4), "M_Garibaldi_Dettagli", want=n)
        if full:
            am = (a0 + a1) / 2
            rad = t * math.cos(am) + up * math.sin(am)
            B.face([P(e, co[0][0], 0, co[0][1]), P(e, co[1][0], 0, co[1][1]), P(e, co[1][0], fd, co[1][1]), P(e, co[0][0], fd, co[0][1])],
                   sw_uvs(sw, 4), "M_Garibaldi_Dettagli", want=rad)
            B.face([P(e, ci[0][0], 0, ci[0][1]), P(e, ci[1][0], 0, ci[1][1]), P(e, ci[1][0], fd, ci[1][1]), P(e, ci[0][0], fd, ci[0][1])],
                   sw_uvs(sw, 4), "M_Garibaldi_Dettagli", want=-rad)
    # chiave d'arco e mensola a voluta semplificata fino al fascione
    ztop = PT - 0.05
    trim(B, e, xc - 0.13, xc + 0.13, 0.0, fd + 0.03, z1 - 0.10, z1 + fw + 0.10, None,
         faces=("f", "l", "r", "t") if full else ("f",), kind=sw)
    if ztop - (z1 + fw + 0.10) > 0.12:
        trim(B, e, xc - 0.10, xc + 0.10, 0.0, fd + 0.06, z1 + fw + 0.10, ztop - 0.12, None,
             faces=("f", "l", "r") if full else ("f",), kind=sw)
        trim(B, e, xc - 0.16, xc + 0.16, 0.0, fd + 0.10, ztop - 0.12, ztop, None,
             faces=("f", "l", "r", "b") if full else ("f",), kind=sw)


def band_with_holes(B, e, s_off, sA, sB, zb0, zb1, holes, mat, arch=False, nseg=8):
    """Fascia di muro da zb0 a zb1 con vani [(x0, x1, z0, z1)] tutti alla stessa quota. arch: z1 = sommita' dell'arco."""
    if not holes:
        quad_wall(B, e, s_off, sA, sB, zb0, zb1, mat)
        return
    holes = sorted(holes)
    o0 = holes[0][2]
    o1 = holes[0][3]
    if o0 > zb0 + 1e-4:
        quad_wall(B, e, s_off, sA, sB, zb0, o0, mat)
    zmid = o1
    if arch:
        zmid = o1 - (holes[0][1] - holes[0][0]) / 2
    xs = [sA] + [v for h in holes for v in (h[0], h[1])] + [sB]
    for i in range(0, len(xs), 2):
        if xs[i + 1] - xs[i] > 1e-4:
            quad_wall(B, e, s_off, xs[i], xs[i + 1], o0, zmid if arch else o1, mat)
    if arch:
        # pieni fra gli archi dall'imposta in su e lunette di muro sopra gli archi
        for i in range(0, len(xs), 2):
            if xs[i + 1] - xs[i] > 1e-4:
                quad_wall(B, e, s_off, xs[i], xs[i + 1], zmid, zb1, mat)
        for (x0, x1, z0, z1) in holes:
            zs = z1 - (x1 - x0) / 2
            ap = arch_pts((x0 + x1) / 2, x1 - x0, zs, nseg)
            for k in range(len(ap) - 1):
                (xa, za), (xb, zb) = ap[k], ap[k + 1]
                pts = [P(e, xa, 0, za), P(e, xb, 0, zb), P(e, xb, 0, zb1), P(e, xa, 0, zb1)]
                uvs = [((s_off + xa) / 4, za / 4), ((s_off + xb) / 4, zb / 4), ((s_off + xb) / 4, zb1 / 4), ((s_off + xa) / 4, zb1 / 4)]
                B.face(pts, uvs, mat, want=e[2])
    elif o1 < zb1 - 1e-4:
        quad_wall(B, e, s_off, sA, sB, o1, zb1, mat)


def railing(B, e, x0, x1, d0, d1, z0, kind, lod, sides=True):
    """Ringhiera a scheda (alpha): fronte a d1 e fianchi; h 1,0 m. kind: ferro, balaustra, semplice."""
    a, t, n, L = e
    reg = gt.R_RING[kind]
    h = 1.0 if kind != "balaustra" else 0.95

    def uvr(u, v):
        return ((reg[0] + u % 4.0) / 4.0 if False else (reg[0] + u) / 4.0, (reg[1] + 0.005 + v * 0.99) / 4.0)

    def card(pa, pb, length, want):
        # due facce (two-sided anche senza impostazione del materiale)
        uvs = [uvr(0, 0), uvr(length, 0), uvr(length, 1), uvr(0, 1)]
        q = [pa, pb, pb + Vector((0, 0, h)), pa + Vector((0, 0, h))]
        B.face(q, uvs, "M_Garibaldi_Ringhiere", want=want)
        if lod < 2:
            B.face(q, uvs, "M_Garibaldi_Ringhiere", want=-want)

    L1 = x1 - x0
    # spezzo ogni 4 m (larghezza dell'atlante)
    nchunk = max(1, int(math.ceil(L1 / 3.9)))
    for k in range(nchunk):
        xa = x0 + L1 * k / nchunk
        xb = x0 + L1 * (k + 1) / nchunk
        card(P(e, xa, d1, z0), P(e, xb, d1, z0), xb - xa, n)
    if sides and lod < 2:
        card(P(e, x0, d0, z0), P(e, x0, d1, z0), d1 - d0, -t)
        card(P(e, x1, d1, z0), P(e, x1, d0, z0), d1 - d0, t)


def balcony(B, e, x0, x1, z, depth, kind, lod, st, cont=False):
    """Soletta + ringhiera. z = piano di calpestio."""
    th = 0.16
    mat_sw = "stucco" if st["trim"] == "stucco" else "pietra"
    faces = ("f", "t", "b", "l", "r") if lod < 2 else ("f", "t", "b")
    box_local(B, e, x0, x1, 0.0, depth, z - th, z, None, faces=faces, swatch=mat_sw)
    if lod == 0 and not cont:
        # mensole
        for xm in (x0 + 0.25, x1 - 0.25):
            box_local(B, e, xm - 0.07, xm + 0.07, 0.0, depth * 0.75, z - th - 0.30, z - th, None,
                      faces=("f", "b", "l", "r"), swatch=mat_sw)
    rk = "balaustra" if "balaustra" in kind else "ferro"
    if rk == "balaustra":
        rk_z = z
    else:
        rk_z = z
    railing(B, e, x0 + 0.04, x1 - 0.04, 0.0, depth - 0.04, rk_z, rk, lod)


def awning(B, e, x0, x1, za, p, col, text, tcol, lod, drop=0.42):
    """Tenda da sole a braccio: attacco a quota za, sporgenza p, mantovana 0,28 m con il testo."""
    a, t, n, L = e
    zf = za - p * drop
    up = Vector((0, 0, 1))
    A0, A1 = P(e, x0, 0.02, za), P(e, x1, 0.02, za)
    F0, F1 = P(e, x0, p, zf), P(e, x1, p, zf)
    wantt = (n * drop + up).normalized()
    B.face([A0, A1, F1, F0], sw_uvs(col, 4), "M_Garibaldi_Dettagli", want=wantt)
    B.face([A0, A1, F1, F0], sw_uvs(col, 4), "M_Garibaldi_Dettagli", want=-wantt)
    vh = 0.30
    V0, V1 = F0 - up * vh, F1 - up * vh
    B.face([V0, V1, F1, F0], sw_uvs(col, 4), "M_Garibaldi_Dettagli", want=n)
    if lod < 2:
        B.face([V0, V1, F1, F0], sw_uvs(col, 4), "M_Garibaldi_Dettagli", want=-n)
    if lod == 0:
        for (A, Fp, w) in ((A0, F0, -t), (A1, F1, t)):
            B.face([A, Fp, Fp - up * vh], sw_uvs(col, 3), "M_Garibaldi_Dettagli", want=w)
            B.face([A, Fp, Fp - up * vh], sw_uvs(col, 3), "M_Garibaldi_Dettagli", want=-w)
        # bracci
        for xm in (x0 + 0.1, x1 - 0.1):
            p0 = P(e, xm, 0.02, za - 1.0)
            p1 = P(e, xm, p * 0.95, zf + 0.02)
            dv = (p1 - p0)
            side = t * 0.025
            B.face([p0 - side, p0 + side, p1 + side, p1 - side], sw_uvs("ferro", 4), "M_Garibaldi_Dettagli", want=n.cross(t).cross(dv) if False else -up.cross(t))
    if text:
        mid = (V0 + V1 + F0 + F1) / 4 + n * 0.012
        put_text(B, text, mid, t, up, (x1 - x0) * 0.86, vh * 0.62, tcol, lod)


def lunetta_tenda(B, e, cx, w, zs, lod, k):
    """Tenda semicircolare a spicchi bianchi e rossi dentro la lunetta di un arco (E1)."""
    r = w / 2 - 0.05
    na, nb = (6, 2) if lod == 0 else (4, 1)
    a, t, n, L = e
    up = Vector((0, 0, 1))

    def pt(ai, bi):
        al = PI * ai / na
        be = (PI / 2) * bi / nb * 0.85
        return P(e, cx + r * math.cos(al) * math.cos(be), 0.03 + r * 0.9 * math.sin(be), zs + r * math.sin(al) * math.cos(be))

    for ai in range(na):
        col = "tenda_rossa" if (ai + k) % 2 == 0 else "tenda_bianca"
        for bi in range(nb):
            q = [pt(ai, bi), pt(ai + 1, bi), pt(ai + 1, bi + 1), pt(ai, bi + 1)]
            if bi == nb - 1 and False:
                q = q[:3]
            c = sum(q, Vector()) / 4
            want = (c - P(e, cx, 0, zs))
            B.face(q, sw_uvs(col, 4), "M_Garibaldi_Dettagli", want=want)
        # chiusura verso il muro (sotto)
    if lod < 2:
        base = [pt(0, 0), pt(na, 0)]
        pass


# ---------------------------------------------------------------------------------------------------------------
# casa
# ---------------------------------------------------------------------------------------------------------------
def _rng(seed):
    import random
    return random.Random(seed)


def house_levels(st):
    Hc = st["H"] - 0.62 - (st["attic"] + 0.35 if st["attic"] else 0.0)
    fh = st.get("fh") or (Hc - st["PT"]) / st["nf"]
    return Hc, fh


def build_house(B, chain, s0, s1, st, lod, signs=(), cname="", neighbors=(None, None)):
    """Costruisce la porzione [s0, s1] della catena con lo stile st."""
    R = _rng(st["seed"] * 7919 + int(s0 * 10))
    Hc, fh = house_levels(st)
    PT = st["PT"]
    nseg = 8 if lod == 0 else (5 if lod == 1 else 4)
    ports = chain.portions(s0, s1)
    up = Vector((0, 0, 1))
    for (i, sa, sb) in ports:
        e = chain.edge(i)
        a, t, n, L = e
        s_off = chain.cum[i]
        Lp = sb - sa
        # ---------- layout delle campate ----------
        nb = int(round(Lp / st["bay"]))
        if Lp < 2.4:
            nb = 0
        nb = max(nb, 1) if Lp >= 2.4 else 0
        while nb > 0 and Lp / nb < 2.5:
            nb -= 1
        bw = Lp / nb if nb else 0
        cs = [sa + bw * (k + 0.5) for k in range(nb)]
        # angoli della catena e confini di casa: cantonali
        # ---------- piano terra ----------
        ptw = min(st["pt_w"], bw - 0.7) if nb else 0
        arch = st["pt"] == "arco"
        pth = st["pt_h"]
        holes = []
        if nb:
            for k, c in enumerate(cs):
                holes.append((c - ptw / 2, c + ptw / 2, 0.0, pth))
        # (Piazza Verdi, tranche 2) vani speciali piu' grandi: st["pt_big"] = [(lato, ascissa nel lato, larghezza, altezza)];
        # sostituiscono i vani normali che toccano. Chiave assente = comportamento invariato (Garibaldi).
        big = [b for b in st.get("pt_big", ()) if b[0] == i] if nb else []
        for (_bi, bc, bwid, bh) in big:
            holes = [h for h in holes if h[1] < bc - bwid / 2 - 0.5 or h[0] > bc + bwid / 2 + 0.5]
            holes.append((bc - bwid / 2, bc + bwid / 2, 0.0, bh))
        if big:
            holes.sort()
        ptm = pt_mat(st)
        if lod < 2:
            band_with_holes(B, e, s_off, sa, sb, 0.0, PT, holes, ptm, arch=arch, nseg=nseg)
        else:
            quad_wall(B, e, s_off, sa, sb, 0.0, PT, ptm)
        for k, (x0, x1, z0, z1) in enumerate(holes):
            cellname = st["pt_cells"][(k + int(s_off)) % len(st["pt_cells"])]
            if big and (x1 - x0) > ptw + 0.3:
                cellname = "arco_portone" if arch else "big_portone"
            cell = {"arco_vetrina": gt.R_ARCO_VETRINA, "arco_portone": gt.R_ARCO_PORTONE, "vetrina": gt.R_VETRINA,
                    "serranda": gt.R_SERRANDA, "portoncino": gt.R_PORTONE, "big_portone": gt.R_PORTONE}[cellname]
            if cellname == "portoncino":
                xc = (x0 + x1) / 2
                x0, x1 = xc - 0.65, xc + 0.65
                if lod < 2:
                    # riempio i fianchi del vano ristretto (il buco nel muro e' largo ptw)
                    quad_wall(B, e, s_off, (xc - ptw / 2), x0, 0.0, z1, ptm)
                    quad_wall(B, e, s_off, x1, (xc + ptw / 2), 0.0, z1, ptm)
            special = st.get("pt_special", {}).get((i, k)) if cname == "NE" else None
            if special:
                opening(B, e, s_off, "pt", x0, x1, z0, z1, 0.28, gt.R_ARCHI_A[special], lod, st, arch=arch, nseg=nseg,
                        mat="M_Garibaldi_ArchiA", asize=gt.ARCHI_A_SIZE, jamb_swatch="marmo")
            else:
                opening(B, e, s_off, "pt", x0, x1, z0, z1, 0.28, cell, lod, st, arch=arch, nseg=nseg,
                        jamb_swatch="marmo" if st.get("arch_frame") else None)
            if arch and st.get("arch_frame"):
                arch_frame(B, e, x0, x1, z0, z1, PT, lod, nseg)
            if arch and st.get("lunette") and lod < 2 and cellname == "arco_vetrina":
                lunetta_tenda(B, e, (x0 + x1) / 2, x1 - x0, z1 - (x1 - x0) / 2, lod, k)
            if lod == 0 and not arch and st["pt_base"] == "zoccolo":
                # cornice in pietra attorno alle vetrine
                fw = 0.14
                trim(B, e, x0 - fw, x0, 0.0, 0.05, 0.0, z1 + fw, st, faces=("f", "l", "t"), kind="pietra")
                trim(B, e, x1, x1 + fw, 0.0, 0.05, 0.0, z1 + fw, st, faces=("f", "r", "t"), kind="pietra")
                trim(B, e, x0, x1, 0.0, 0.05, z1, z1 + fw, st, faces=("f", "t", "b"), kind="pietra")
            if lod < 2 and arch and st["pt_base"].startswith("Bugnato") and not st.get("arch_frame"):
                # chiave dell'arco
                xc = (x0 + x1) / 2
                trim(B, e, xc - 0.16, xc + 0.16, 0.0, 0.06, z1 - 0.05, z1 + 0.42, st, faces=("f", "l", "r", "t"), kind="pietra")
        # v3: basamento grigio sotto il bugnato (fronte A), interrotto dai vani e dalle cornici degli archi
        if st.get("zoccolo_pt"):
            fw = ARCH_FW if st.get("arch_frame") else 0.0
            xs = [sa] + [v for h in holes for v in (h[0] - fw, h[1] + fw)] + [sb]
            for k2 in range(0, len(xs), 2):
                if xs[k2 + 1] - xs[k2] > 0.05:
                    trim(B, e, xs[k2], xs[k2 + 1], 0.0, 0.035, 0.0, st["zoccolo_pt"], st,
                         faces=("f", "t") if lod < 2 else ("f",), kind="pietra")
        # zoccolo
        if st["pt_base"] == "zoccolo" and lod < 2:
            xs = [sa] + [v for h in holes for v in (h[0] - (0.14 if lod == 0 and not arch else 0), h[1] + (0.14 if lod == 0 and not arch else 0))] + [sb]
            for k in range(0, len(xs), 2):
                if xs[k + 1] - xs[k] > 0.05:
                    trim(B, e, xs[k], xs[k + 1], 0.0, 0.04, 0.0, 0.55, st, faces=("f", "t"), kind="pietra_scura")
        # fascione del PT (marcapiano principale)
        if lod < 2:
            trim(B, e, sa, sb, 0.0, 0.10, PT - 0.05, PT + 0.30, st, faces=("f", "t", "b"), s_off=s_off,
                 kind=("pietra" if st["trim"] == "pietra" else "plaster"))
        else:
            trim(B, e, sa, sb, 0.0, 0.10, PT - 0.05, PT + 0.30, st, faces=("f",), s_off=s_off,
                 kind=("pietra" if st["trim"] == "pietra" else "plaster"))
        # ---------- piani superiori ----------
        wm = wall_mat(st)
        for f in range(1, st["nf"] + 1):
            zf = PT + (f - 1) * fh
            zt = zf + fh
            bal = st["balc"].get(f)
            wh = min(st["win_h"], fh - 1.15)
            wins = []
            for k, c in enumerate(cs):
                is_bal = bool(bal) and (bal.endswith("_c") and (nb <= 2 or k in (nb // 2, (nb - 1) // 2)) or
                                        not bal.endswith("_c") or bal.startswith("loggia"))
                if bal and bal.endswith("_c") and nb >= 3:
                    is_bal = k == nb // 2 or (nb % 2 == 0 and k == nb // 2 - 1)
                    if bal.startswith("balaustra"):
                        is_bal = True if nb <= 3 else k in (nb // 2 - 1, nb // 2) if nb % 2 == 0 else k == nb // 2
                zsill = zf + (0.18 if is_bal else st["sill"])
                ztop = zf + st["sill"] + wh
                wins.append((c - st["win_w"] / 2, c + st["win_w"] / 2, zsill, ztop, is_bal))
            # muro della fascia: i vani balcone sono piu' alti; costruisco per colonne
            zb0 = zf + (0.30 if f == 1 else 0.0)
            if lod < 2:
                _floor_band(B, e, s_off, sa, sb, zb0, zt, wins, wm)
            else:
                quad_wall(B, e, s_off, sa, sb, zb0, zt, wm)
            for k, (x0, x1, za, zb, is_bal) in enumerate(wins):
                r = R.random()
                if r < st["glass"]:
                    cell = gt.R_WIN["Vetro_Bianco" if st["shutter"] != "Marrone" else "Vetro_Legno"]
                    leaves = False
                elif r < st["glass"] + st["open"]:
                    cell = gt.R_WIN["Vetro_Bianco" if st["shutter"] != "Marrone" else "Vetro_Legno"]
                    leaves = True
                else:
                    cell = gt.R_WIN["Persiana_" + st["shutter"]]
                    leaves = False
                opening(B, e, s_off, "win", x0, x1, za, zb, 0.16, cell, lod, st)
                fw = 0.13
                if st["frame"] and lod == 0:
                    kind = st["frame"]
                    trim(B, e, x0 - fw, x0, 0.0, 0.035, za - (0 if is_bal else 0.0), zb + fw, st, faces=("f", "l"), kind=kind)
                    trim(B, e, x1, x1 + fw, 0.0, 0.035, za, zb + fw, st, faces=("f", "r"), kind=kind)
                    trim(B, e, x0 - fw, x1 + fw, 0.0, 0.035, zb, zb + fw, st, faces=("f", "t", "b"), kind=kind)
                ped = st["ped"].get(f)
                if ped and lod < 2:
                    pk = ped
                    if ped == "alt":
                        pk = "tri" if k % 2 == 0 else "curve"
                    _pediment(B, e, x0 - fw, x1 + fw, zb + fw, pk, st, lod)
                if not is_bal and lod < 2:
                    # davanzale
                    trim(B, e, x0 - 0.12, x1 + 0.12, 0.0, 0.09, za - 0.07, za, st, faces=("f", "t", "b", "l", "r"),
                         kind=("pietra" if st["trim"] == "pietra" else "stucco"))
                if leaves and lod == 0:
                    lw = (x1 - x0) / 2
                    reg = gt.R_WIN["Persiana_" + st["shutter"]]
                    for side in (-1, 1):
                        xa = x0 - fw - lw - 0.02 if side < 0 else x1 + fw + 0.02
                        xb = xa + lw
                        q = [P(e, xa, 0.045, za), P(e, xb, 0.045, za), P(e, xb, 0.045, zb), P(e, xa, 0.045, zb)]
                        uvs = [reg_uv(reg, 0.0, 0), reg_uv(reg, 0.5, 0), reg_uv(reg, 0.5, 1), reg_uv(reg, 0.0, 1)]
                        B.face(q, uvs, "M_Garibaldi_Dettagli", want=n)
                if st.get("tendine") and lod < 2 and f >= 2 and k % 2 == 0:
                    awning(B, e, x0 - 0.1, x1 + 0.1, zb + 0.05, 0.7, "tenda_verde", "", "lett_bianca", 2 if lod else 1, drop=0.9)
                if is_bal and bal and not bal.startswith("loggia") and lod < 3:
                    balcony(B, e, x0 - 0.45, x1 + 0.45, zf + 0.16, 0.85 if f == 1 else 0.75, bal, lod, st)
            if bal and bal.startswith("loggia") and lod < 3:
                balcony(B, e, sa + 0.05, sb - 0.05, zf + 0.16, 1.0, bal, lod, st, cont=True)
            # marcapiano
            if st["marcapiani"] and f > 1 and lod < 2:
                trim(B, e, sa, sb, 0.0, 0.06, zf - 0.04, zf + 0.12, st, faces=("f", "t", "b"), s_off=s_off,
                     kind=("pietra" if st["trim"] == "pietra" else "plaster"))
        # ---------- lesene (G) e cantonali ----------
        if st["lesene"] and lod < 2 and nb > 1:
            for k in range(1, nb):
                xl = sa + bw * k
                trim(B, e, xl - 0.22, xl + 0.22, 0.0, 0.07, PT + 0.30, Hc, st, faces=("f", "l", "r"), kind="pietra")
        if st["cantonali"] and lod < 2:
            gi0 = abs(chain.cum[i] + sa - s0) < 0.01 or sa < 0.01
            gi1 = abs(chain.cum[i] + sb - s1) < 0.01 or sb > L - 0.01
            if sa < 0.01:
                trim(B, e, sa, sa + 0.55, 0.0, 0.06, PT + 0.30, Hc, st, faces=("f", "r"), kind=st["cantonali"])
            if sb > L - 0.01:
                trim(B, e, sb - 0.55, sb, 0.0, 0.06, PT + 0.30, Hc, st, faces=("f", "l"), kind=st["cantonali"])
        # ---------- attico (G) ----------
        if st["attic"]:
            za0 = Hc + 0.62
            za1 = za0 + st["attic"]
            if lod < 2:
                aw = []
                for c in cs:
                    aw.append((c - 0.45, c + 0.45, za0 + 0.55, za0 + 1.6, False))
                _floor_band(B, e, s_off, sa, sb, za0, za1, aw, wm)
                for (x0, x1, za, zb, _) in aw:
                    opening(B, e, s_off, "win", x0, x1, za, zb, 0.12, gt.R_WIN["Persiana_Grigia"], lod, st)
            else:
                quad_wall(B, e, s_off, sa, sb, za0, za1, wm)
        # ---------- insegne ----------
        for sg in (signs if lod < 3 else ()):
            ss = sg["s"] - s_off
            if not (sa - 0.01 <= ss <= sb + 0.01):
                continue
            _sign(B, e, ss, sg, st, lod, holes)
    # ---------- elementi continui con giunti a 45° (cornicione, tetto, falda) ----------
    _cornice(B, chain, s0, s1, st, lod, Hc, roof=not st["attic"])
    if st["attic"]:
        _cornice(B, chain, s0, s1, st, lod, Hc + 0.62 + st["attic"], small=True)


def _floor_band(B, e, s_off, sa, sb, zb0, zb1, wins, mat):
    """Fascia di un piano con finestre di altezza diversa (porte-finestre dei balconi): per colonne."""
    if not wins:
        quad_wall(B, e, s_off, sa, sb, zb0, zb1, mat)
        return
    xs = sorted(wins)
    cur = sa
    for (x0, x1, za, zb, _) in xs:
        if x0 - cur > 1e-4:
            quad_wall(B, e, s_off, cur, x0, zb0, zb1, mat)
        if za - zb0 > 1e-4:
            quad_wall(B, e, s_off, x0, x1, zb0, za, mat)
        if zb1 - zb > 1e-4:
            quad_wall(B, e, s_off, x0, x1, zb, zb1, mat)
        cur = x1
    if sb - cur > 1e-4:
        quad_wall(B, e, s_off, cur, sb, zb0, zb1, mat)


def _pediment(B, e, x0, x1, z, kind, st, lod):
    a, t, n, L = e
    sw = "pietra" if st["trim"] == "pietra" else "stucco"
    if kind == "cap":
        box_local(B, e, x0 - 0.05, x1 + 0.05, 0.0, 0.12, z, z + 0.14, None, faces=("f", "t", "b", "l", "r"), swatch=sw)
        return
    box_local(B, e, x0 - 0.05, x1 + 0.05, 0.0, 0.12, z, z + 0.10, None, faces=("f", "t", "b", "l", "r"), swatch=sw)
    xc, w = (x0 + x1) / 2, (x1 - x0) / 2 + 0.05
    hgt = 0.42
    if kind == "tri":
        prof = [(xc - w, 0.0), (xc, hgt), (xc + w, 0.0)]
    else:
        ns = 6 if lod == 0 else 4
        prof = [(xc - w * math.cos(PI * k / ns), hgt * math.sin(PI * k / ns)) for k in range(ns + 1)]
    zb = z + 0.10
    d = 0.12
    front = [P(e, x, d, zb + y) for x, y in prof]
    B.face(front, sw_uvs(sw, len(front)), "M_Garibaldi_Dettagli", want=n)
    for k in range(len(prof) - 1):
        (xa, ya), (xb, yb) = prof[k], prof[k + 1]
        q = [P(e, xa, 0, zb + ya), P(e, xb, 0, zb + yb), P(e, xb, d, zb + yb), P(e, xa, d, zb + ya)]
        B.face(q, sw_uvs(sw, 4), "M_Garibaldi_Dettagli", want=up_of(e, xa, xb, ya, yb))


def up_of(e, xa, xb, ya, yb):
    a, t, n, L = e
    dx, dy = xb - xa, yb - ya
    return t * (-dy) + Vector((0, 0, dx))


def _sign(B, e, ss, sg, st, lod, holes):
    a, t, n, L = e
    up = Vector((0, 0, 1))
    k = sg["kind"]
    w = sg.get("w", 3.0)
    x0, x1 = max(0.1, ss - w / 2), min(L - 0.1, ss + w / 2)
    if k == "tenda":
        # sopra il vano del PT piu' vicino
        top = st["pt_h"] + (0.15 if st["pt"] == "rett" else 0.05)
        za = min(st["PT"] - 0.25, top + 0.35)
        awning(B, e, x0, x1, za, sg.get("p", 2.4), sg["col"], sg.get("text", ""), sg.get("tcol", "lett_nera"), lod)
    elif k == "pannello":
        z0 = st["pt_h"] + (0.25 if st["pt"] == "rett" else 0.15)
        z1 = min(st["PT"] - 0.12, z0 + 0.62)
        if st["pt"] == "arco":
            z0, z1 = st["PT"] - 0.75, st["PT"] - 0.12
        box_local(B, e, x0, x1, 0.0, 0.06, z0, z1, None, faces=("f", "t", "b", "l", "r") if lod < 2 else ("f",),
                  swatch=sg["col"])
        put_text(B, sg["text"], P(e, (x0 + x1) / 2, 0.072, (z0 + z1) / 2), t, up, (x1 - x0) * 0.9, (z1 - z0) * 0.6,
                 sg["tcol"], lod)
    elif k == "bandiera":
        z0 = sg.get("z", 5.5)
        h = 2.0
        d0, d1 = 0.25, 1.05
        xm = ss
        box_local(B, e, xm - 0.06, xm + 0.06, d0, d1, z0, z0 + h, None, swatch=sg["col"],
                  faces=("f", "t", "b", "l", "r") if lod < 2 else ("l", "r"))
        box_local(B, e, xm - 0.02, xm + 0.02, 0.0, d0, z0 + 0.2, z0 + 0.26, None, swatch="ferro", faces=("t", "b", "l", "r"))
        box_local(B, e, xm - 0.02, xm + 0.02, 0.0, d0, z0 + h - 0.26, z0 + h - 0.2, None, swatch="ferro", faces=("t", "b", "l", "r"))
        for side in (-1, 1):
            o = P(e, xm + side * 0.065, (d0 + d1) / 2, z0 + h / 2)
            right = n * (-side)
            put_text(B, sg["text"], o, right, up, (d1 - d0) * 0.85, h * 0.75, sg["tcol"], lod)
    elif k == "croce":
        z0 = sg.get("z", 5.4)
        d0 = 0.30
        xm = ss
        box_local(B, e, xm - 0.03, xm + 0.03, 0.0, d0, z0 + 0.42, z0 + 0.50, None, swatch="ferro", faces=("t", "b", "l", "r"))
        c = 0.30
        dm = d0 + 0.45
        # croce: due barre (verticale e orizzontale) nel piano perpendicolare alla facciata
        box_local(B, e, xm - 0.07, xm + 0.07, dm - c / 2, dm + c / 2, z0, z0 + 0.9, None, swatch="croce")
        box_local(B, e, xm - 0.07, xm + 0.07, dm - 0.45, dm + 0.45, z0 + 0.3, z0 + 0.6, None, swatch="croce")


def _cornice(B, chain, s0, s1, st, lod, z0, small=False, roof=True):
    """Cornicione + falda del tetto lungo la catena fra s0 e s1, con giunti ai vertici interni (miter)."""
    # polilinea della porzione
    pts = []
    mit = []
    for i in range(len(chain.p)):
        if s0 - 1e-6 <= chain.cum[i] <= s1 + 1e-6:
            pts.append((chain.cum[i], chain.p[i]))
            mit.append(chain.miter(i))
    # estremi intermedi
    def at(s):
        for i in range(len(chain.p) - 1):
            if chain.cum[i] - 1e-6 <= s <= chain.cum[i + 1] + 1e-6:
                a, t, n, L = chain.edge(i)
                return a + t * (s - chain.cum[i]), n
        a, t, n, L = chain.edge(len(chain.p) - 2)
        return chain.p[-1], n
    if not pts or pts[0][0] > s0 + 1e-6:
        p, nn = at(s0)
        pts.insert(0, (s0, p))
        mit.insert(0, nn)
    if pts[-1][0] < s1 - 1e-6:
        p, nn = at(s1)
        pts.append((s1, p))
        mit.append(nn)
    if small:
        prof = [(0.0, 0.0), (0.12, 0.05), (0.22, 0.18), (0.25, 0.30), (0.0, 0.30)]
        roof_back, roof_rise = 3.0, 0.8
    elif lod == 0:
        prof = [(0.0, 0.0), (0.10, 0.0), (0.10, 0.12), (0.22, 0.20), (0.30, 0.30), (0.52, 0.40), (0.62, 0.48), (0.62, 0.62)]
        roof_back, roof_rise = 4.5, 1.4
    elif lod == 1:
        prof = [(0.0, 0.0), (0.12, 0.10), (0.55, 0.40), (0.62, 0.62)]
        roof_back, roof_rise = 4.5, 1.4
    else:
        prof = [(0.0, 0.0), (0.62, 0.30), (0.62, 0.62)]
        roof_back, roof_rise = 4.5, 1.4
    if not roof:
        prof = prof + [(0.0, prof[-1][1])]
    cm = st["cornice"]
    up = Vector((0, 0, 1))
    # facce del profilo
    for j in range(len(pts) - 1):
        (sa, pa), (sb, pb) = pts[j], pts[j + 1]
        ma, mb = mit[j], mit[j + 1]
        t = (pb - pa).normalized()
        n = Vector((t.y, -t.x, 0))
        for k in range(len(prof) - 1):
            (da, za), (db, zb) = prof[k], prof[k + 1]
            q = [pa + ma * da + up * (z0 + za), pb + mb * da + up * (z0 + za), pb + mb * db + up * (z0 + zb), pa + ma * db + up * (z0 + zb)]
            want = n * (zb - za) - up * (db - da)
            if want.length < 1e-6:
                want = n
            if cm == "pietra":
                uvs = sw_uvs("pietra", 4)
                B.face(q, uvs, "M_Garibaldi_Dettagli", want=want)
            else:
                uvs = [(sa / 4, (z0 + za + da) / 4), (sb / 4, (z0 + za + da) / 4), (sb / 4, (z0 + zb + db) / 4), (sa / 4, (z0 + zb + db) / 4)]
                B.face(q, uvs, wall_mat(st), want=want)
        # falda del tetto in coppi (spezzata ogni 3,6 m: l'atlante non si ripete)
        if not roof:
            continue
        dE, zE = prof[-1]
        Lseg = sb - sa
        nch = max(1, int(math.ceil(Lseg / 3.6)))
        for c in range(nch):
            fa, fb = c / nch, (c + 1) / nch
            ea = pa.lerp(pb, fa) + (ma.lerp(mb, fa)) * dE + up * (z0 + zE)
            eb = pa.lerp(pb, fb) + (ma.lerp(mb, fb)) * dE + up * (z0 + zE)
            ia = pa.lerp(pb, fa) - (ma.lerp(mb, fa)) * roof_back + up * (z0 + zE + roof_rise)
            ib = pa.lerp(pb, fb) - (ma.lerp(mb, fb)) * roof_back + up * (z0 + zE + roof_rise)
            wl = Lseg / nch / 3.6
            uvs = [reg_uv(gt.R_TEGOLE, 0, 0), reg_uv(gt.R_TEGOLE, wl, 0), reg_uv(gt.R_TEGOLE, wl, 1), reg_uv(gt.R_TEGOLE, 0, 1)]
            B.face([ea, eb, ib, ia], uvs, "M_Garibaldi_Dettagli", want=up + n * 0.3)
            if not small and lod < 2:
                # gronda in rame
                g0 = ea + n * 0.0 - up * 0.0
                B.face([ea, eb, eb + n * 0.12 + up * 0.10, ea + n * 0.12 + up * 0.10], sw_uvs("rame", 4), "M_Garibaldi_Dettagli", want=n + up)


def _party_walls(B, chain, s0, s1, st, others):
    """Muri di testata dove la casa vicina e' piu' bassa (o assente): fianco dal suo cornicione al mio."""
    Hc, fh = house_levels(st)
    mytop = st["H"] + 1.4
    for (s, other_top, sign_dir) in others:
        if other_top >= mytop - 0.05:
            continue
        for i in range(len(chain.p) - 1):
            if chain.cum[i] - 1e-6 <= s <= chain.cum[i + 1] + 1e-6:
                e = chain.edge(i)
                a, t, n, L = e
                x = s - chain.cum[i]
                z0 = max(0.0, other_top - 1.6)
                q = [P(e, x, 0.62, z0), P(e, x, -4.5, z0), P(e, x, -4.5, mytop), P(e, x, 0.62, st["H"])]
                uvs = [((s + 0.62) / 4, z0 / 4), ((s - 4.5) / 4, z0 / 4), ((s - 4.5) / 4, mytop / 4), ((s + 0.62) / 4, st["H"] / 4)]
                B.face(q, uvs, wall_mat(st), want=t * sign_dir)
                break


# ---------------------------------------------------------------------------------------------------------------
# UCX: un box per lato (dalla facciata 1 m verso l'interno, fino al cornicione)
# ---------------------------------------------------------------------------------------------------------------
def ucx_boxes(chain, s0, s1, st):
    out = []
    for (i, sa, sb) in chain.portions(s0, s1):
        a, t, n, L = chain.edge(i)
        m = Matrix.Identity(4)
        y = -n
        m.col[0] = (t.x, t.y, 0, 0)
        m.col[1] = (y.x, y.y, 0, 0)
        m.col[2] = (0, 0, 1, 0)
        m.col[3] = (a.x, a.y, 0, 1)
        out.append((sa, sb, 0.0, 1.0, 0.0, st["H"] + 1.0, m))
    return out


def _coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def asset_name(h):
    return f"SM_Garibaldi_Facciata_{h}"


def build_one(hname, lod, coll=None):
    import morin_pav_kit as pk
    coll = coll or _coll(COLL)
    cname, s0, s1, sname = HOUSES[hname]
    chain = Chain(CHAINS[cname])
    st = STYLES[sname]
    B = Builder()
    build_house(B, chain, s0, s1, st, lod, signs=SIGNS.get(cname, ()), cname=cname)
    # testate verso le case vicine piu' basse e agli estremi della catena
    others = []
    for hn, (cn, a0, a1, sn) in HOUSES.items():
        if cn != cname or hn == hname:
            continue
        if abs(a1 - s0) < 0.01:
            others.append((s0, STYLES[sn]["H"] + 1.4, -1))
        if abs(a0 - s1) < 0.01:
            others.append((s1, STYLES[sn]["H"] + 1.4, 1))
    if s0 < 0.01:
        others.append((s0, 0.0, -1))
    if abs(s1 - chain.cum[-1]) < 0.01:
        others.append((s1, 0.0, 1))
    _party_walls(B, chain, s0, s1, st, others)
    name = asset_name(hname) + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        for k in range(30):
            u = bpy.data.objects.get(f"UCX_{name}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        pk._ucx(name, ucx_boxes(chain, s0, s1, st), coll)
    return o


def build_all(lods=(0, 1, 2), only=None):
    coll = _coll(COLL)
    res = {}
    for h in HOUSES:
        if only and h not in only:
            continue
        for lod in lods:
            o = build_one(h, lod, coll)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    return res
