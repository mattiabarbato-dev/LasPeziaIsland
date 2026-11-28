"""verdi_suolo.py — suolo della Piazza Verdi per settori (tranche 1, 2026-11-28).

Scheda ref/piazza_verdi.md §2 (sezione), §7 (cavea), §8 (pavimentazione), §13 (perimetro). Terna locale, Z 0 = 2,00 m s.l.m.
Asset (origine 0,0,0 della terna):
  SM_Verdi_Suolo_Ovest    settore O   X -98 ... -40      (+ attraversamento in cubetti a X -40 [V OSM])
  SM_Verdi_Suolo_Centro   settore centrale X -40 ... +35,5: cavea abbassata [S 0,9 m] con gradoni in travertino, rampe in asse,
                          sagrato delle Poste fino a Y 27,8, sbocchi di Via d'Azeglio e Via del Torretto (cubetti [V])
  SM_Verdi_Suolo_Est      settore E   X +35,5 ... +98    (+ attraversamento in lastre a X +35,5 [V]), sbocchi di Via P. Micca e Via dei Colli
  SM_Verdi_Suolo_TestataO Via Tommaseo + Via Chiodo fino al fondale (X -135), marciapiedi +12 cm, zebre [V OSM]
  SM_Verdi_Suolo_TestataE Via XX Settembre + Via Vittorio Veneto fino al fondale (X +140), marciapiedi, zebre [V OSM]
Sezione dei lati lunghi (Y): marciapiede SE -23,4…-15,7 · canaletta in marmo -15,7…-15,3 · corsia bus -15,3…-11,8 · fascia centrale
-11,8…+6,3 (corridoio dei portali in lastre scure Y -5,4…-0,6 con fasce in travertino, campi in graniglia, sedute-cordolo in travertino
h 0,45 sui bordi) · corsia bus 6,3…9,8 · canaletta 9,8…10,2 · marciapiede NW 10,2…20 (27,8 davanti alle Poste). Larghezze [S] da C3, C4.

    import verdi_suolo as vs; importlib.reload(vs); vs.build_all()
"""
import math

import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import morin_pav_kit as pk
import verdi_dati as vd

COLL = "VERDI_Suolo"
TILE = {"M_Verdi_Marciapiede": 4.0, "M_Verdi_Travertino": 2.0, "M_Verdi_Calcestruzzo": 4.0, "M_Verdi_Graniglia": 4.0,
        "M_Verdi_LastreScure": 4.0, "M_Garibaldi_Cubetti": 3.2, "M_Garibaldi_Asfalto": 4.0,
        "M_Verdi_Tattile": 1.0, "M_Morin_Prato": 4.0, "M_Garibaldi_Acqua": 4.0}
CH = 8.0          # lato massimo dei quad (niente triangoli lunghissimi: luce e UV migliori in UE)
Z_MARC = 0.12
CV = vd.CAVEA
CORR = (-5.4, -0.6)     # corridoio dei portali (lastre scure) [S: portali larghi 3,2 m centrati su Y -3]


def rect(B, x0, x1, y0, y1, z, mat, lod=0, ch=CH):
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4:
        return
    t = TILE.get(mat, 4.0)
    nx = max(1, int(math.ceil((x1 - x0) / (ch if lod == 0 else ch * 2))))
    ny = max(1, int(math.ceil((y1 - y0) / (ch if lod == 0 else ch * 2))))
    for i in range(nx):
        for j in range(ny):
            a0, a1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            b0, b1 = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            q = [(a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z)]
            B.face(q, [(p[0] / t, p[1] / t) for p in q], mat, want=(0, 0, 1))


def slope(B, x0, x1, y0, y1, z0, z1, mat):
    """Rampa lungo X da z0 (a x0) a z1 (a x1)."""
    t = TILE.get(mat, 4.0)
    q = [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)]
    L = math.hypot(x1 - x0, z1 - z0)
    uvs = [(0, y0 / t), (L / t, y0 / t), (L / t, y1 / t), (0, y1 / t)]
    B.face(q, uvs, mat, want=(0, 0, 1))


def wall(B, p0, p1, z0, z1, mat, want, zb0=None, zb1=None):
    """Parete verticale fra p0 e p1 (XY); zb0/zb1 = quote del lato basso se inclinato."""
    t = TILE.get(mat, 2.0)
    zb0 = z0 if zb0 is None else zb0
    zb1 = z0 if zb1 is None else zb1
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    q = [(p0[0], p0[1], zb0), (p1[0], p1[1], zb1), (p1[0], p1[1], z1), (p0[0], p0[1], z1)]
    uvs = [(0, zb0 / t), (L / t, zb1 / t), (L / t, z1 / t), (0, z1 / t)]
    B.face(q, uvs, mat, want=want)


def box(B, x0, x1, y0, y1, z0, z1, mat, faces="ftblrk"):
    t = TILE.get(mat, 2.0)
    if "t" in faces:
        rect(B, x0, x1, y0, y1, z1, mat, ch=50)
    if "f" in faces:
        wall(B, (x0, y0), (x1, y0), z0, z1, mat, (0, -1, 0))
    if "k" in faces:
        wall(B, (x1, y1), (x0, y1), z0, z1, mat, (0, 1, 0))
    if "l" in faces:
        wall(B, (x0, y1), (x0, y0), z0, z1, mat, (-1, 0, 0))
    if "r" in faces:
        wall(B, (x1, y0), (x1, y1), z0, z1, mat, (1, 0, 0))


# ---------------------------------------------------------------------------------------------------------------
# fasce dei lati lunghi (comuni ai tre settori)
# ---------------------------------------------------------------------------------------------------------------
def long_bands(B, x0, x1, lod, y_nw=vd.Y_FACC_NW, cross=None):
    """Marciapiedi, canalette, corsie bus. cross = (xa, xb, mat): attraversamento che sostituisce corsie e canalette."""
    segs = [(x0, x1)]
    if cross:
        xa, xb, cm = cross
        segs = [(x0, xa), (xb, x1)]
        for (ya, yb) in ((vd.Y_FACC_SE, -11.8), (6.3, y_nw)):
            rect(B, xa, xb, ya, yb, 0.0, cm, lod)
    for (a, b) in segs:
        rect(B, a, b, vd.Y_FACC_SE, -15.7, 0.0, "M_Verdi_Marciapiede", lod)
        rect(B, a, b, -15.7, -15.3, -0.005, "M_Verdi_Travertino", lod)
        rect(B, a, b, -15.3, -11.8, 0.0, "M_Verdi_Calcestruzzo", lod)
        rect(B, a, b, 6.3, 9.8, 0.0, "M_Verdi_Calcestruzzo", lod)
        rect(B, a, b, 9.8, 10.2, -0.005, "M_Verdi_Travertino", lod)
        rect(B, a, b, 10.2, y_nw, 0.0, "M_Verdi_Marciapiede", lod)


def central_flat(B, x0, x1, lod, benches=True):
    """Fascia centrale dei settori O/E: campi di graniglia, corridoio in lastre scure con fasce di travertino e striscia tattile,
    sedute-cordolo in travertino sui due bordi (h 0,45, larghe 0,6, a tratti di 12 m) [F C3, C4, F1]."""
    ys = [(-11.8, CORR[0] - 0.4, "M_Verdi_Graniglia"), (CORR[0] - 0.4, CORR[0], "M_Verdi_Travertino"),
          (CORR[0], CORR[1], "M_Verdi_LastreScure"), (CORR[1], CORR[1] + 0.4, "M_Verdi_Travertino"),
          (CORR[1] + 0.4, 6.3, "M_Verdi_Graniglia")]
    for (a, b, m) in ys:
        rect(B, x0, x1, a, b, 0.0, m, lod)
    # striscia tattile (in rilievo di 5 mm) [F C5, C6]
    rect(B, x0, x1, -3.2, -2.8, 0.005, "M_Verdi_Tattile", lod)
    # fasce trasversali in travertino ogni 8 m (disegno dei grandi rettangoli) [F C1, C2]
    if lod < 2:
        x = x0 + 4.0
        while x < x1 - 1:
            for (a, b) in ((-11.8, CORR[0] - 0.4), (CORR[1] + 0.4, 6.3)):
                rect(B, x - 0.2, x + 0.2, a, b, 0.004, "M_Verdi_Travertino", lod)
            x += 8.0
    out = []
    if benches:
        for (ya, yb) in ((-11.8, -11.2), (5.7, 6.3)):
            x = x0 + 1.5
            while x < x1 - 3:
                xb = min(x + 12.0, x1 - 1.5)
                box(B, x, xb, ya, yb, 0.0, 0.45, "M_Verdi_Travertino", faces="tfklr")
                out.append((x, xb, ya, yb, 0.0, 0.45))
                x = xb + 2.5
    return out


# ---------------------------------------------------------------------------------------------------------------
# settori
# ---------------------------------------------------------------------------------------------------------------
def ensure_materials():
    """Materiali riusati da altre zone (gia' in UEFN): prato della Morin e acqua di Garibaldi (deroga: acqua come mesh piatta)."""
    import garibaldi_tex as gt
    P = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite/blender/textures"
    if "M_Morin_Prato" not in bpy.data.materials:
        t = P + "/viale/T_Morin_Prato"
        pk._pbr_material("M_Morin_Prato", t + "_D.png", t + "_N.png", t + "_ORM.png")
    if "M_Garibaldi_Acqua" not in bpy.data.materials:
        t = P + "/garibaldi/T_Garibaldi_Acqua"
        m = pk._pbr_material("M_Garibaldi_Acqua", t + "_D.jpg", t + "_N.png", t + "_ORM.jpg")
        b = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
        for k, val in (("Transmission Weight", 0.92), ("IOR", 1.33)):
            if k in b.inputs:
                b.inputs[k].default_value = val
        for l in list(m.node_tree.links):
            if l.to_socket == b.inputs["Roughness"]:
                m.node_tree.links.remove(l)
        b.inputs["Roughness"].default_value = 0.03


def corridor(B, x0, x1, lod):
    """Corridoio dei portali: lastre a toni variati con fasce di travertino e striscia tattile beige al centro [F U1, U2, U10]."""
    c0, c1 = vd.Y_CORR
    rect(B, x0, x1, c0 - 0.4, c0, 0.0, "M_Verdi_Travertino", lod)
    rect(B, x0, x1, c0, c1, 0.0, "M_Verdi_LastreScure", lod)
    rect(B, x0, x1, c1, c1 + 0.4, 0.0, "M_Verdi_Travertino", lod)
    rect(B, x0, x1, -3.2, -2.8, 0.005, "M_Verdi_Tattile", lod)


def cyl(B, cx, cy, r, z0, z1, mat, n=12, top=None, rim=0.0):
    """Cilindro verticale (fioriere tonde): fianco, corona larga rim e piano interno (top = materiale del terriccio/prato)."""
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        (xa, ya), (xb, yb) = pts[k], pts[(k + 1) % n]
        q = [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)]
        u0 = 2 * math.pi * r * k / n
        B.face(q, [(u0 / 2, z0 / 2), ((u0 + 2 * math.pi * r / n) / 2, z0 / 2), ((u0 + 2 * math.pi * r / n) / 2, z1 / 2), (u0 / 2, z1 / 2)],
               mat, want=((xa + xb) / 2 - cx, (ya + yb) / 2 - cy, 0))
    if rim > 0:
        ri = r - rim
        inn = [(cx + ri * math.cos(2 * math.pi * k / n), cy + ri * math.sin(2 * math.pi * k / n)) for k in range(n)]
        for k in range(n):
            q = [(pts[k][0], pts[k][1], z1), (pts[(k + 1) % n][0], pts[(k + 1) % n][1], z1),
                 (inn[(k + 1) % n][0], inn[(k + 1) % n][1], z1), (inn[k][0], inn[k][1], z1)]
            B.face(q, [(p[0] / 2, p[1] / 2) for p in q], mat, want=(0, 0, 1))
        q = [(p[0], p[1], z1 - 0.05) for p in inn]
        B.face(q, [(p[0] / 4, p[1] / 4) for p in q], top or mat, want=(0, 0, 1))
    else:
        q = [(p[0], p[1], z1) for p in pts]
        B.face(q, [(p[0] / 2, p[1] / 2) for p in q], top or mat, want=(0, 0, 1))


# ---------------------------------------------------------------------------------------------------------------
# settore O (tranche 2): vasche ai lati del corridoio [F U2, U3, U4, U5, U9; scheda §5.5, §7]
# ---------------------------------------------------------------------------------------------------------------
# fasce Y: (griglia, acqua, muro) per le due vasche; il muro verso le corsie bus e' alto 0,5 m (seduta), l'acqua 0,15 sotto la piazza
VASCHE_O = {"SE": dict(grid=(-6.1, -5.8), water=(-11.2, -6.1), wall=(-11.8, -11.2)),
            "NW": dict(grid=(-0.2, 0.1), water=(0.1, 5.7), wall=(5.7, 6.3))}
Z_ACQUA, Z_FONDO, Z_MURO = -0.15, -0.45, 0.50


def _segs(x0, x1, cuts, w):
    """Tratti di [x0, x1] fuori dalle fasce larghe w centrate in cuts."""
    out, cur = [], x0
    for c in sorted(cuts):
        if c - w / 2 > cur:
            out.append((cur, c - w / 2))
        cur = max(cur, c + w / 2)
    if x1 > cur:
        out.append((cur, x1))
    return out


def fioriere_pos():
    """Centri delle fioriere tonde nelle vasche O (Ø 1,8 m) [F U3, U5, U9: 4-6 per vasca; S]."""
    out = []
    x0, x1 = vd.XO[0] + 1.0, vd.XO[1] - 0.5
    for side, v in VASCHE_O.items():
        yc = sum(v["water"]) / 2
        for (a, b) in _segs(x0, x1, vd.PIATT_O, vd.PIATT_W):
            L = b - a
            n = 2 if L > 11 else 1
            for k in range(n):
                out.append((a + L * (k + 0.5) / n, yc, side))
    return out


def aranci_pos():
    """Aranci amari nei prati del settore E: 10 per lato [F U10, U16: ~9-10 per lato]."""
    out = []
    for yc in (-8.65, 2.95):
        for (a, b) in _segs(vd.XE[0], vd.XE[1] - 2.0, vd.BANDE_E, vd.BANDA_W):
            L = b - a
            n = 2 if L > 7 else 1
            for k in range(n):
                out.append((round(a + L * (k + 0.5) / n, 2), yc))
    return out


def build_ovest(lod):
    ensure_materials()
    B = gf.Builder()
    x0, x1 = vd.XO
    TR, W = "M_Verdi_Travertino", "M_Garibaldi_Acqua"
    long_bands(B, x0, x1 + 4.0, lod, cross=(-42.0, -38.0, "M_Garibaldi_Cubetti"))
    rect(B, x1, x1 + 2.0, -11.8, 6.3, 0.0, "M_Garibaldi_Cubetti", lod)
    corridor(B, x0, x1, lod)
    ucx = [(x0, x1 + 2.0, vd.Y_FACC_SE, -11.8, -1.0, 0.0), (x0, x1 + 2.0, 6.3, vd.Y_FACC_NW, -1.0, 0.0),
           (x1, x1 + 2.0, -11.8, 6.3, -1.0, 0.0), (x0, x1, -6.1, 0.1, -1.0, 0.0)]
    # testata verso Via Tommaseo: fascia piena davanti alle vasche (X -98 ... -97)
    xa, xb = x0 + 1.0, x1 - 0.5
    for side, v in VASCHE_O.items():
        g0, g1 = v["grid"]
        w0, w1 = v["water"]
        m0, m1 = v["wall"]
        out = 1 if side == "NW" else -1
        rect(B, x0, xa, w0 if side == "SE" else g0, m0 if side == "NW" else g1, 0.0, TR, lod)    # testate piene
        rect(B, xb, x1, w0 if side == "SE" else g0, m0 if side == "NW" else g1, 0.0, TR, lod)
        rect(B, x0, x1, g0, g1, -0.02, TR, lod)          # fascia della griglia di sfioro, 2 cm sotto (la griglia in ghisa: prop futuro)
        # muro con coronamento-seduta (fronte verso la corsia bus, faccia interna fino al fondo)
        box(B, x0, x1, m0, m1, 0.0, Z_MURO, TR, faces="tlr" + ("f" if side == "SE" else "k"))
        ucx.append((x0, x1, m0, m1, -1.0, Z_MURO))
        yin = m1 if side == "SE" else m0
        for (a, b) in _segs(xa, xb, vd.PIATT_O, vd.PIATT_W):
            # acqua, fondo, pareti interne
            rect(B, a, b, w0, w1, Z_ACQUA, W, lod)
            rect(B, a, b, w0, w1, Z_FONDO, "M_Verdi_Calcestruzzo", lod)
            ygr = g0 if side == "SE" else g1
            wall(B, (a, ygr), (b, ygr), Z_FONDO, -0.02, TR, (0, out, 0))       # parete sotto la griglia, verso l'acqua
            wall(B, (a, yin), (b, yin), Z_FONDO, Z_MURO, TR, (0, -out, 0))     # faccia interna del muro
            wall(B, (a, w0), (a, w1), Z_FONDO, 0.0, TR, (1, 0, 0))
            wall(B, (b, w1), (b, w0), Z_FONDO, 0.0, TR, (-1, 0, 0))
            ucx.append((a, b, w0, w1, -1.0, Z_ACQUA - 0.15))
            # cascatelle a lama dal coronamento [F U3]: lame d'acqua larghe 1,4 m ogni ~4 m
            if lod < 2:
                xc = a + 2.0
                while xc < b - 1.0:
                    ylip = yin - out * 0.06
                    yfoot = yin - out * 0.30
                    q = [(xc - 0.7, ylip, Z_MURO - 0.04), (xc + 0.7, ylip, Z_MURO - 0.04), (xc + 0.7, yfoot, Z_ACQUA + 0.005),
                         (xc - 0.7, yfoot, Z_ACQUA + 0.005)]
                    B.face(q, [(0, 0), (1, 0), (1, 1), (0, 1)], W, want=(0, -out, 0.3))
                    xc += 4.0
        # piattaforme trasversali in lastre [F U4, U9]
        for xc in vd.PIATT_O:
            p0, p1 = xc - vd.PIATT_W / 2, xc + vd.PIATT_W / 2
            rect(B, p0, p1, w0, w1, 0.0, "M_Verdi_LastreScure", lod)
            ucx.append((p0, p1, w0, w1, -1.0, 0.0))
        ucx.append((x0, xa, min(w0, g0), max(w1, g1), -1.0, 0.0))
        ucx.append((xb, x1, min(w0, g0), max(w1, g1), -1.0, 0.0))
    # fioriere tonde in travertino nell'acqua, con prato [F U3, U5]
    for (fx, fy, side) in fioriere_pos():
        cyl(B, fx, fy, 0.9, Z_FONDO, 0.25, TR, n=12 if lod == 0 else 8, top="M_Morin_Prato", rim=0.12 if lod < 2 else 0.0)
        ucx.append((fx - 0.75, fx + 0.75, fy - 0.75, fy + 0.75, -1.0, 0.25))
    return B, ucx


# ---------------------------------------------------------------------------------------------------------------
# settore E (tranche 2): prati con fasce pavimentate trasversali e aranci [F U7, U8, U10, U16]
# ---------------------------------------------------------------------------------------------------------------
def build_est(lod):
    ensure_materials()
    B = gf.Builder()
    x0, x1 = 35.5, 98.0
    TR, PR = "M_Verdi_Travertino", "M_Morin_Prato"
    long_bands(B, x0 - 2.0, x1, lod, cross=(33.5, 37.5, "M_Verdi_LastreScure"))
    rect(B, x0, x0 + 2.0, -11.8, 6.3, 0.0, "M_Verdi_LastreScure", lod)
    xa, xb = vd.XE
    corridor(B, xa, xb, lod)
    ucx = [(x0 - 2.0, x1, vd.Y_FACC_SE, vd.Y_FACC_NW, -1.0, 0.0)]
    # testata verso Via XX Settembre: fascia in lastre X 96 ... 98
    xl = xb - 2.0
    for (y0, y1, k0, k1) in ((-11.5, -5.8, -11.8, -11.5), (-0.2, 6.0, 6.0, 6.3)):
        rect(B, xl, xb, y0, y1, 0.0, "M_Verdi_LastreScure", lod)
        # cordolo in travertino verso la corsia bus (h 0,12) [F U10, U15]
        box(B, xa, xb, k0, k1, 0.0, 0.12, TR, faces="tfk")
        ucx.append((xa, xb, k0, k1, -1.0, 0.12))
        for (a, b) in _segs(xa, xl, vd.BANDE_E, vd.BANDA_W):
            rect(B, a, b, y0, y1, 0.03, PR, lod)
            # bordo del prato (3 cm) verso le lastre
            if lod < 2:
                wall(B, (a, y1), (a, y0), 0.0, 0.03, TR, (-1, 0, 0))
                wall(B, (b, y0), (b, y1), 0.0, 0.03, TR, (1, 0, 0))
        for xc in vd.BANDE_E:
            rect(B, xc - vd.BANDA_W / 2, xc + vd.BANDA_W / 2, y0, y1, 0.0, "M_Verdi_LastreScure", lod)
    # sbocchi: Via P. Micca (asfalto pedonale [V OSM]) e Via dei Colli (lastre [V OSM])
    mx0, mx1, _, dep = vd.SBOCCHI["Micca"]
    rect(B, mx0, mx1, vd.Y_FACC_SE - dep, vd.Y_FACC_SE, 0.0, "M_Garibaldi_Asfalto", lod)
    cx0, cx1, _, dep = vd.SBOCCHI["Colli"]
    rect(B, cx0, cx1, vd.Y_FACC_NW, vd.Y_FACC_NW + dep, 0.0, "M_Verdi_Marciapiede", lod)
    ucx += [(mx0, mx1, vd.Y_FACC_SE - dep, vd.Y_FACC_SE, -1.0, 0.0),
            (cx0, cx1, vd.Y_FACC_NW, vd.Y_FACC_NW + dep, -1.0, 0.0)]
    return B, ucx


def build_centro(lod):
    """Cavea [S]: pavimento a Z -0,90 (X -32…28, Y -10,2…4,7), un gradone intermedio a -0,45 largo 0,80 su tutti i lati, coronamento
    in travertino a Z 0; rampe in asse (corridoio Y -5,4…-0,6) da X -40 e da X +35,5 fino al pavimento (pendenza ~11 %)."""
    B = gf.Builder()
    xa, xb = -40.0, 35.5
    long_bands(B, xa + 2.0, xb - 2.0, lod, y_nw=vd.Y_FACC_NW)   # i 2 m di testa sono gli attraversamenti dei settori O ed E
    F0, F1, G0, G1 = CV["x0"], CV["x1"], CV["y0"], CV["y1"]
    d, zf, zs = CV["step_d"], CV["z"], -CV["step_h"]
    T0, T1, U0, U1 = F0 - d, F1 + d, G0 - d, G1 + d          # bordo esterno del gradone
    c0, c1 = CORR
    TR = "M_Verdi_Travertino"
    # coronamento a Z 0 attorno alla cavea
    rect(B, xa, xb, -11.8, U0, 0.0, TR, lod)
    rect(B, xa, xb, U1, 6.3, 0.0, TR, lod)
    for (p, q) in ((xa, T0), (T1, xb)):
        rect(B, p, q, U0, c0 - 0.4, 0.0, "M_Verdi_Graniglia", lod)
        rect(B, p, q, c1 + 0.4, U1, 0.0, "M_Verdi_Graniglia", lod)
        rect(B, p, q, c0 - 0.4, c0, 0.0, TR, lod)
        rect(B, p, q, c1, c1 + 0.4, 0.0, TR, lod)
    # gradone intermedio (anello a -0,45, interrotto dalle rampe)
    rect(B, T0, T1, U0, G0, zs, TR, lod)
    rect(B, T0, T1, G1, U1, zs, TR, lod)
    for (p, q) in ((T0, F0), (F1, T1)):
        rect(B, p, q, G0, c0, zs, TR, lod)
        rect(B, p, q, c1, G1, zs, TR, lod)
    # pavimento della cavea: graniglia, fasce in travertino, lastre scure in asse
    for (a, b, m) in ((G0, c0 - 0.4, "M_Verdi_Graniglia"), (c0 - 0.4, c0, TR), (c0, c1, "M_Verdi_LastreScure"),
                      (c1, c1 + 0.4, TR), (c1 + 0.4, G1, "M_Verdi_Graniglia")):
        rect(B, F0, F1, a, b, zf, m, lod)
    rect(B, F0, F1, -3.2, -2.8, zf + 0.005, "M_Verdi_Tattile", lod)
    if lod < 2:
        x = F0 + 6.0
        while x < F1 - 1:
            for (a, b) in ((G0, c0 - 0.4), (c1 + 0.4, G1)):
                rect(B, x - 0.2, x + 0.2, a, b, zf + 0.004, TR, lod)
            x += 12.0
    # alzate (rivolte verso il centro della cavea), interrotte dal corridoio delle rampe
    def ring_walls(x0, x1, y0, y1, z0, z1):
        wall(B, (x0, y0), (x1, y0), z0, z1, TR, (0, 1, 0))
        wall(B, (x1, y1), (x0, y1), z0, z1, TR, (0, -1, 0))
        for (x, wv) in ((x0, (1, 0, 0)), (x1, (-1, 0, 0))):
            wall(B, (x, y0), (x, c0), z0, z1, TR, wv)
            wall(B, (x, c1), (x, y1), z0, z1, TR, wv)
    ring_walls(T0, T1, U0, U1, zs, 0.0)
    ring_walls(F0, F1, G0, G1, zf, zs)
    # rampe in lastre scure e loro fianchi in travertino
    LS = "M_Verdi_LastreScure"

    def rz(x, xr0, xr1, za, zb):
        return za + (zb - za) * (x - xr0) / (xr1 - xr0)
    for (r0, r1, za, zb) in ((xa, F0, 0.0, zf), (F1, xb, zf, 0.0)):
        slope(B, r0, r1, c0, c1, za, zb, LS)
        for (y, wv) in ((c0, (0, 1, 0)), (c1, (0, -1, 0))):
            # tratto a fianco del coronamento (Z 0) e del gradone (Z -0,45)
            if za == 0.0:
                segs = [(r0, T0, 0.0), (T0, F0, zs)]
            else:
                segs = [(F1, T1, zs), (T1, r1, 0.0)]
            for (s0, s1, top) in segs:
                b0 = rz(s0, r0, r1, za, zb)
                b1 = rz(s1, r0, r1, za, zb)
                if top - max(b0, b1) < -1e-4:
                    continue
                q = [(s0, y, b0), (s1, y, b1), (s1, y, top), (s0, y, top)]
                if abs(top - b0) < 1e-4:
                    q = [(s0, y, b0), (s1, y, b1), (s1, y, top)]
                elif abs(top - b1) < 1e-4:
                    q = [(s0, y, b0), (s1, y, b1), (s0, y, top)]
                B.face(q, [(p[0] / 2, p[2] / 2) for p in q], TR, want=wv)
    # sagrato delle Poste (Y 20…27,8, X -30…29,9) e sbocchi di Via d'Azeglio (asfalto [V]) e Via del Torretto (cubetti [V])
    rect(B, -30.0, 29.9, vd.Y_FACC_NW, vd.Y_POSTE, 0.0, "M_Verdi_Marciapiede", lod)
    # fasce a terra lungo i fianchi delle Poste: davanti all'ala E (sotto la scalinata angolare) e lungo il fianco O (Via del Torretto)
    rect(B, 17.8, 29.9, vd.Y_POSTE, 33.3, 0.0, "M_Verdi_Marciapiede", lod)
    rect(B, -30.0, -27.5, vd.Y_POSTE, 39.1, 0.0, "M_Garibaldi_Cubetti", lod)
    ax0, ax1, _, dep = vd.SBOCCHI["Azeglio"]
    rect(B, ax0, ax1, vd.Y_FACC_SE - dep, vd.Y_FACC_SE, 0.0, "M_Garibaldi_Asfalto", lod)
    tx0, tx1, _, dep = vd.SBOCCHI["Torretto"]
    rect(B, tx0, tx1, vd.Y_FACC_NW, vd.Y_FACC_NW + dep, 0.0, "M_Garibaldi_Cubetti", lod)
    # UCX: fasce a Z 0, coronamenti e blocchi di testa, gradoni, pavimento, rampe (convessi)
    ucx = [(xa, xb, vd.Y_FACC_SE, U0, -1.0, 0.0), (xa, xb, U1, vd.Y_FACC_NW, -1.0, 0.0),
           (xa, T0, U0, c0, -1.0, 0.0), (xa, T0, c1, U1, -1.0, 0.0), (T1, xb, U0, c0, -1.0, 0.0), (T1, xb, c1, U1, -1.0, 0.0),
           (T0, T1, U0, G0, -1.5, zs), (T0, T1, G1, U1, -1.5, zs), (T0, F0, G0, c0, -1.5, zs), (T0, F0, c1, G1, -1.5, zs),
           (F1, T1, G0, c0, -1.5, zs), (F1, T1, c1, G1, -1.5, zs), (F0, F1, G0, G1, -2.0, zf),
           (-30.0, 29.9, vd.Y_FACC_NW, vd.Y_POSTE, -1.0, 0.0),
           (17.8, 29.9, vd.Y_POSTE, 33.3, -1.0, 0.0), (-30.0, -27.5, vd.Y_POSTE, 39.1, -1.0, 0.0),
           (ax0, ax1, vd.Y_FACC_SE - dep, vd.Y_FACC_SE, -1.0, 0.0), (tx0, tx1, vd.Y_FACC_NW, vd.Y_FACC_NW + dep, -1.0, 0.0)]
    hulls = []
    for (r0, r1, za, zb) in ((xa, F0, 0.0, zf), (F1, xb, zf, 0.0)):
        pts = [(r0, c0, za), (r1, c0, zb), (r1, c1, zb), (r0, c1, za)]
        hulls.append(pts + [(p[0], p[1], -2.0) for p in pts])
    return B, (ucx, hulls)


def _kerb(B, p0, p1, want):
    wall(B, p0, p1, 0.0, Z_MARC, "M_Verdi_Travertino", want)


def _zebra(B, xc, yc, along_x, span0, span1, lod):
    """Strisce pedonali: barre bianche 0,5 m ogni 1 m, lunghe 2,5 m, attraversando da span0 a span1 [V OSM crossing]."""
    if lod >= 2:
        pass
    k = span0 + 0.3
    while k + 0.5 <= span1 - 0.2:
        if along_x:      # la strada corre lungo Y, l'attraversamento lungo X: barre parallele a Y
            q = [(k, yc - 1.25, 0.012), (k + 0.5, yc - 1.25, 0.012), (k + 0.5, yc + 1.25, 0.012), (k, yc + 1.25, 0.012)]
        else:
            q = [(xc - 1.25, k, 0.012), (xc + 1.25, k, 0.012), (xc + 1.25, k + 0.5, 0.012), (xc - 1.25, k + 0.5, 0.012)]
        B.face(q, gf.sw_uvs("lett_bianca", 4), "M_Garibaldi_Dettagli", want=(0, 0, 1))
        k += 1.0


def build_testata_o(lod):
    """Via Tommaseo (X -106,9…-95,6; carreggiata -104,5…-98) e Via Chiodo (Y -12,2…8,1; carreggiata -8,4…+4,3) [luci V OSM,
    carreggiate S]. Marciapiedi +12 cm davanti alle case; la piazza arriva fino al bordo della carreggiata di Tommaseo (X -98)."""
    B = gf.Builder()
    A = "M_Garibaldi_Asfalto"
    M = "M_Verdi_Marciapiede"
    ucx = []
    yS, yN = -40.0, 44.0
    rect(B, -104.5, -98.0, yS, yN, 0.0, A, lod)                          # Tommaseo
    rect(B, -135.0, -104.5, -8.4, 4.3, 0.0, A, lod)                       # Chiodo
    # marciapiedi rialzati
    side = [(-106.9, -104.5, yS, -12.2), (-106.9, -104.5, 8.1, yN),       # lato L/M di Tommaseo
            (-98.0, -95.6, yS, vd.Y_FACC_SE), (-98.0, -95.6, vd.Y_FACC_NW, yN),   # lato A/F
            (-135.0, -104.5, -12.3, -8.4), (-135.0, -104.5, 4.3, 8.1)]    # Chiodo
    for (x0, x1, y0, y1) in side:
        rect(B, x0, x1, y0, y1, Z_MARC, M, lod)
        ucx.append((x0, x1, y0, y1, -1.0, Z_MARC))
    # piazza fra Tommaseo e i settori (X -98…-95,6 davanti a Via Chiodo) gia' nel settore O; cordoli
    for (p0, p1, w) in (((-104.5, yS), (-104.5, -12.2), (1, 0, 0)), ((-104.5, 8.1), (-104.5, yN), (1, 0, 0)),
                        ((-98.0, yS), (-98.0, vd.Y_FACC_SE), (-1, 0, 0)), ((-98.0, vd.Y_FACC_NW), (-98.0, yN), (-1, 0, 0)),
                        ((-135.0, -8.4), (-104.5, -8.4), (0, 1, 0)), ((-135.0, 4.3), (-104.5, 4.3), (0, -1, 0)),
                        ((-104.5, -12.2), (-104.5, -8.4), (1, 0, 0)), ((-104.5, 4.3), (-104.5, 8.1), (1, 0, 0)),
                        ((-98.0, vd.Y_FACC_SE), (-95.6, vd.Y_FACC_SE), (0, 1, 0)), ((-98.0, vd.Y_FACC_NW), (-95.6, vd.Y_FACC_NW), (0, -1, 0))):
        _kerb(B, p0, p1, w)
    # incrocio Tommaseo/Chiodo: carreggiata gia' coperta; zebre [V OSM] (-108,5; -5,3) su Chiodo e (-100,7; -15,6) su Tommaseo
    k = -8.4 + 0.3
    while k + 0.5 <= 4.3 - 0.2:
        q = [(-109.75, k, 0.012), (-107.25, k, 0.012), (-107.25, k + 0.5, 0.012), (-109.75, k + 0.5, 0.012)]
        B.face(q, gf.sw_uvs("lett_bianca", 4), "M_Garibaldi_Dettagli", want=(0, 0, 1))
        k += 1.0
    k = -104.5 + 0.3
    while k + 0.5 <= -98.0 - 0.2:
        q = [(k, -16.85, 0.012), (k + 0.5, -16.85, 0.012), (k + 0.5, -14.35, 0.012), (k, -14.35, 0.012)]
        B.face(q, gf.sw_uvs("lett_bianca", 4), "M_Garibaldi_Dettagli", want=(0, 0, 1))
        k += 1.0
    ucx.insert(0, (-135.0, -98.0, yS, yN, -1.0, 0.0))
    return B, ucx


def build_testata_e(lod):
    """Via XX Settembre (X 94,7…113,5; carreggiata 98…110, doppio senso) e Via Vittorio Veneto (Y -11,9…8,1; carreggiata -8,5…4,7)."""
    B = gf.Builder()
    A = "M_Garibaldi_Asfalto"
    M = "M_Verdi_Marciapiede"
    ucx = []
    yS, yN = -48.0, 42.0
    rect(B, 98.0, 110.0, yS, yN, 0.0, A, lod)
    rect(B, 110.0, 140.0, -8.5, 4.7, 0.0, A, lod)
    side = [(94.7, 98.0, yS, vd.Y_FACC_SE), (94.7, 98.0, vd.Y_FACC_NW, yN),
            (110.0, 113.5, yS, -11.9), (110.0, 113.5, 8.1, yN),
            (110.0, 140.0, -11.9, -8.5), (110.0, 140.0, 4.7, 8.1)]
    for (x0, x1, y0, y1) in side:
        rect(B, x0, x1, y0, y1, Z_MARC, M, lod)
        ucx.append((x0, x1, y0, y1, -1.0, Z_MARC))
    for (p0, p1, w) in (((98.0, yS), (98.0, vd.Y_FACC_SE), (1, 0, 0)), ((98.0, vd.Y_FACC_NW), (98.0, yN), (1, 0, 0)),
                        ((110.0, yS), (110.0, -11.9), (-1, 0, 0)), ((110.0, 8.1), (110.0, yN), (-1, 0, 0)),
                        ((110.0, -8.5), (140.0, -8.5), (0, 1, 0)), ((110.0, 4.7), (140.0, 4.7), (0, -1, 0)),
                        ((110.0, -11.9), (110.0, -8.5), (-1, 0, 0)), ((110.0, 4.7), (110.0, 8.1), (-1, 0, 0)),
                        ((94.7, vd.Y_FACC_SE), (98.0, vd.Y_FACC_SE), (0, 1, 0)), ((94.7, vd.Y_FACC_NW), (98.0, vd.Y_FACC_NW), (0, -1, 0))):
        _kerb(B, p0, p1, w)
    # piazza fra il settore E (X 98) e la carreggiata: gia' nel settore E. Zebre [V OSM] (103,5; -21,7) e (103,5; 14,6)
    for yc in (-21.7, 14.6):
        k = 98.0 + 0.3
        while k + 0.5 <= 110.0 - 0.2:
            q = [(k, yc - 1.25, 0.012), (k + 0.5, yc - 1.25, 0.012), (k + 0.5, yc + 1.25, 0.012), (k, yc + 1.25, 0.012)]
            B.face(q, gf.sw_uvs("lett_bianca", 4), "M_Garibaldi_Dettagli", want=(0, 0, 1))
            k += 1.0
    ucx.insert(0, (94.7, 140.0, yS, yN, -1.0, 0.0))
    return B, ucx


BUILDERS = {"Ovest": build_ovest, "Centro": build_centro, "Est": build_est, "TestataO": build_testata_o, "TestataE": build_testata_e}


def build_one(name, lod, coll=None):
    coll = coll or gf._coll(COLL)
    B, ucx = BUILDERS[name](lod)
    oname = f"SM_Verdi_Suolo_{name}" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(oname, coll)
    if lod == 0:
        for k in range(60):
            u = bpy.data.objects.get(f"UCX_{oname}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        hulls = []
        if isinstance(ucx, tuple):
            ucx, hulls = ucx
        pk._ucx(oname, ucx, coll)
        for i, pts in enumerate(hulls):
            pk._ucx_hull(oname, len(ucx) + i, pts, coll)
    return o


def build_all(lods=(0, 1, 2)):
    res = {}
    for nm in BUILDERS:
        for lod in lods:
            o = build_one(nm, lod)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    return res
