"""verdi_buren.py — opera di Daniel Buren in Piazza Verdi (tranche 2, 2026-11-28): portali, colonne, vasca centrale, posa e CSV.

Decisione dell'utente (2026-11-28): archi/portali di Buren riprodotti FEDELI (docs/CREDITS.md, marca [BUREN]; da ricontrollare prima di
qualsiasi pubblicazione). Misure e sequenze dalla scheda ref/piazza_verdi.md §5.2-5.6 ([F] ±10 %, scala dalla riga di 8,7 cm).

Asset (ognuno con origine propria in (0,0,0), posati con il CSV exports/piazza_verdi/verdi_buren_posizioni.csv):
  SM_Verdi_Buren_Portale       portale 3,27 x 2,85 m, sezione 0,435, luce 2,40 x 2,415, a terra (Z 0 = pavimento), piano del portale
                               = piano locale YZ (larghezza lungo Y, spessore lungo X). Slot materiale (ordine fisso):
                                 0 M_Verdi_Buren_FacciaA   faccia grande rivolta a -X locale
                                 1 M_Verdi_Buren_FacciaB   faccia grande rivolta a +X locale
                                 2 M_Verdi_Buren_Righe     fianchi esterni, sommita', intradosso: 5 righe B/N da 8,7 cm (U 0..1 = spessore)
                                 3 M_Verdi_Buren_Profilo   smusso metallico chiaro di 2 cm sul bordo delle facce grandi (solo LOD0)
                               Varianti = materiali sugli slot 0/1: Specchio, Arancio, Verde, Giallo, Blu, NeroOpaco.
  SM_Verdi_Buren_Colonna       colonna di testa dei filari, bianca, 0,47 x 0,47 x 5,3 m, 5 bande per faccia (2 in lamiera microforata,
                               incassate 15 mm) [F U8, C2]
  SM_Verdi_Buren_ColonnaVasca  colonna della vasca centrale, 0,65 x 0,65 x 7,0 m, bianco-travertino con 2 righe verdi per faccia
                               (incassate 10 mm) [F U6, U13]
  SM_Verdi_Vasca_Centrale      vasca stretta in asse alla cavea 17 x 2,8 m, bordo in travertino h 0,12, acqua piatta (deroga Garibaldi),
                               origine al centro sul pavimento della cavea [F U6, U13, U16; S ±20 %]

    import verdi_buren as vb; importlib.reload(vb)
    vb.build_all()      # LOD0/1/2 + UCX nella collezione VERDI_Buren
    vb.posa()           # istanze di anteprima (POSA_*) nella collezione VERDI_Posa: NON si esportano
    vb.write_csv()
"""
import csv
import math

import bpy
from mathutils import Vector

import garibaldi_facciate as gf
import morin_pav_kit as pk
import verdi_dati as vd
import verdi_tex as vt

COLL = "VERDI_Buren"
COLL_POSA = "VERDI_Posa"
EXPDIR = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite/exports/piazza_verdi"

# portale [F scheda §5.4]
W_EST, H_EST, SEZ = 3.27, 2.85, 0.435
W_LUCE = W_EST - 2 * SEZ             # 2,40
H_LUCE = H_EST - SEZ                 # 2,415
CH = 0.02                            # profilo/smusso sul bordo delle facce grandi
SLOT = ("M_Verdi_Buren_FacciaA", "M_Verdi_Buren_FacciaB", "M_Verdi_Buren_Righe", "M_Verdi_Buren_Profilo")
MAT = {"S": "M_Verdi_Buren_Specchio", "A": "M_Verdi_Buren_Arancio", "V": "M_Verdi_Buren_Verde", "G": "M_Verdi_Buren_Giallo",
       "B": "M_Verdi_Buren_Blu", "N": "M_Verdi_Buren_NeroOpaco"}


def _coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


# ---------------------------------------------------------------------------------------------------------------
# portale
# ---------------------------------------------------------------------------------------------------------------
def build_portale(lod=0, coll=None):
    coll = coll or _coll(COLL)
    B = gf.Builder()
    for m in SLOT[:3] if lod else SLOT:
        B.mi(m)                       # ordine fisso degli slot
    W, w, H, Hi, h = W_EST / 2, W_LUCE / 2, H_EST, H_LUCE, SEZ / 2
    c = CH if lod == 0 else 0.0
    # contorno (y, z) senza i piedi, con il vertice inset corrispondente sulla faccia grande
    edges = [  # (p, q, normale 2D esterna)
        ((-W, 0), (-W, H), (-1, 0)), ((-W, H), (W, H), (0, 1)), ((W, H), (W, 0), (1, 0)),
        ((w, 0), (w, Hi), (-1, 0)), ((w, Hi), (-w, Hi), (0, -1)), ((-w, Hi), (-w, 0), (1, 0))]
    inset = {(-W, 0): (-W + c, 0), (-W, H): (-W + c, H - c), (W, H): (W - c, H - c), (W, 0): (W - c, 0),
             (w, 0): (w + c, 0), (w, Hi): (w + c, Hi + c), (-w, Hi): (-w - c, Hi + c), (-w, 0): (-w - c, 0)}
    # facce grandi (5 quad senza giunti a T): colonna sx bassa/alta, architrave, colonna dx alta/bassa
    a0, a1, b0, b1 = -W + c, -w - c, w + c, W - c
    z1, z2 = Hi + c, H - c
    quads = [[(a0, 0), (a1, 0), (a1, z1), (a0, z1)], [(a0, z1), (a1, z1), (a1, z2), (a0, z2)], [(a1, z1), (b0, z1), (b0, z2), (a1, z2)],
             [(b0, z1), (b1, z1), (b1, z2), (b0, z2)], [(b0, 0), (b1, 0), (b1, z1), (b0, z1)]]
    if lod == 2:   # LOD2: 3 quad (giunti a T ammessi a distanza)
        quads = [[(a0, 0), (a1, 0), (a1, z2), (a0, z2)], [(a1, z1), (b0, z1), (b0, z2), (a1, z2)], [(b0, 0), (b1, 0), (b1, z2), (b0, z2)]]
    for (xf, mat, nx) in ((-h, SLOT[0], -1), (h, SLOT[1], 1)):
        for q in quads:
            B.face([(xf, y, z) for (y, z) in q], [(y, z) for (y, z) in q], mat, want=(nx, 0, 0))
    # fianchi / sommita' / intradosso a righe: U = (x + h) / 2h (le 5 righe stanno nello spessore), V = metri lungo il bordo
    v = 0.0
    xs0, xs1 = -h + c, h - c
    for (p, q, n2) in edges:
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        pts = [(xs0, p[0], p[1]), (xs0, q[0], q[1]), (xs1, q[0], q[1]), (xs1, p[0], p[1])]
        uvs = [((xs0 + h) / (2 * h), v), ((xs0 + h) / (2 * h), v + L), ((xs1 + h) / (2 * h), v + L), ((xs1 + h) / (2 * h), v)]
        B.face(pts, uvs, SLOT[2], want=(0, n2[0], n2[1]))
        v += L
        if c > 0:
            # smussi a 45° verso le due facce grandi (profilo metallico)
            pi, qi = inset[p], inset[q]
            for (xe, xi, sx) in ((-h + c, -h, -1), (h - c, h, 1)):
                pts = [(xe, p[0], p[1]), (xe, q[0], q[1]), (xi, qi[0], qi[1]), (xi, pi[0], pi[1])]
                B.face(pts, [(0, 0), (L, 0), (L, 0.03), (0, 0.03)], SLOT[3], want=(sx, n2[0], n2[1]))
    name = "SM_Verdi_Buren_Portale" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        _clear_ucx(name)
        pk._ucx(name, [(-h, h, -W, -w, 0.0, Hi), (-h, h, w, W, 0.0, Hi), (-h, h, -W, W, Hi, H)], coll)
    return o


def _clear_ucx(name):
    for k in range(40):
        u = bpy.data.objects.get(f"UCX_{name}_{k:02d}")
        if u is not None:
            bpy.data.objects.remove(u)


# ---------------------------------------------------------------------------------------------------------------
# colonne
# ---------------------------------------------------------------------------------------------------------------
def _colonna(B, a, H, bands, lod, z0=0.0):
    """Colonna quadrata di lato a, alta H, centrata in (0,0). bands: [(larghezza, materiale, incasso, tile_uv)] da sinistra a destra
    per ogni faccia (guardando la faccia da fuori). Incassi con pareti laterali solo al LOD0."""
    s = a / 2
    faces = [((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1))]   # (normale, direzione "destra")
    for k, (n, r) in enumerate(faces):
        n, r = Vector((n[0], n[1], 0)), Vector((r[0], r[1], 0))
        u = -s
        for (bw, mat, rec, tile) in bands:
            d = rec if lod == 0 else 0.0
            p0 = n * (s - d) + r * u
            p1 = n * (s - d) + r * (u + bw)
            q = [p0 + Vector((0, 0, z0)), p1 + Vector((0, 0, z0)), p1 + Vector((0, 0, z0 + H)), p0 + Vector((0, 0, z0 + H))]
            uo = k * a + u + s
            B.face(q, [(uo / tile, z0 / tile), ((uo + bw) / tile, z0 / tile), ((uo + bw) / tile, (z0 + H) / tile), (uo / tile, (z0 + H) / tile)],
                   mat, want=n)
            if d > 0:
                for (uu, side) in ((u, r), (u + bw, -r)):
                    e0 = n * s + r * uu
                    e1 = n * (s - d) + r * uu
                    B.face([e0 + Vector((0, 0, z0)), e1 + Vector((0, 0, z0)), e1 + Vector((0, 0, z0 + H)), e0 + Vector((0, 0, z0 + H))],
                           [(0, 0), (d, 0), (d, H), (0, H)], mat, want=side)
            u += bw
    top = [(-s, -s, z0 + H), (s, -s, z0 + H), (s, s, z0 + H), (-s, s, z0 + H)]
    B.face(top, [(p[0], p[1]) for p in top], bands[0][1], want=(0, 0, 1))


def build_colonna(lod=0, coll=None):
    """Colonna di testa [F U8, C2]: lato 0,47, h 5,3; faccia = bianco | microforata | bianco | microforata | bianco (bande uguali)."""
    coll = coll or _coll(COLL)
    B = gf.Builder()
    a, H = 0.47, 5.3
    bw = a / 5
    Wb, Mf = "M_Verdi_Buren_Bianco", "M_Verdi_Buren_Microforata"
    if lod < 2:
        bands = [(bw, Wb, 0.0, 1.0), (bw, Mf, 0.015, 0.25), (bw, Wb, 0.0, 1.0), (bw, Mf, 0.015, 0.25), (bw, Wb, 0.0, 1.0)]
    else:
        bands = [(a, Wb, 0.0, 1.0)]
    _colonna(B, a, H, bands, lod)
    name = "SM_Verdi_Buren_Colonna" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        _clear_ucx(name)
        pk._ucx(name, [(-a / 2, a / 2, -a / 2, a / 2, 0.0, H)], coll)
    return o


def build_colonna_vasca(lod=0, coll=None):
    """Colonna della vasca centrale [F U6, U13]: lato 0,65, h 7,0; bianco-travertino con 2 righe verdi per faccia [S larghezze]."""
    coll = coll or _coll(COLL)
    B = gf.Builder()
    a, H = 0.65, 7.0
    T, Vv = "M_Verdi_Travertino", "M_Verdi_Buren_VetroVerde"
    if lod < 2:
        bands = [(0.13, T, 0.0, 2.0), (0.065, Vv, 0.01, 1.0), (0.26, T, 0.0, 2.0), (0.065, Vv, 0.01, 1.0), (0.13, T, 0.0, 2.0)]
    else:
        bands = [(a, T, 0.0, 2.0)]
    _colonna(B, a, H, bands, lod)
    name = "SM_Verdi_Buren_ColonnaVasca" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        _clear_ucx(name)
        pk._ucx(name, [(-a / 2, a / 2, -a / 2, a / 2, 0.0, H)], coll)
    return o


# ---------------------------------------------------------------------------------------------------------------
# vasca centrale
# ---------------------------------------------------------------------------------------------------------------
def build_vasca(lod=0, coll=None):
    """Origine al centro della vasca sul pavimento della cavea. Bordo in travertino largo rim, alto z_rim; acqua a z_acqua; fondo in
    calcestruzzo appena sopra il pavimento (nasconde le lastre della cavea sotto l'acqua traslucida)."""
    import verdi_suolo as vs
    vs.ensure_materials()
    coll = coll or _coll(COLL)
    B = gf.Builder()
    V = vd.VASCA_C
    L2, W2, r, zr, zw = V["L"] / 2, V["W"] / 2, V["rim"], V["z_rim"], V["z_acqua"]
    T = "M_Verdi_Travertino"
    oi = [(-L2, -W2), (L2, -W2), (L2, W2), (-L2, W2)]
    ii = [(-L2 + r, -W2 + r), (L2 - r, -W2 + r), (L2 - r, W2 - r), (-L2 + r, W2 - r)]
    for k in range(4):
        a, b = oi[k], oi[(k + 1) % 4]
        c, d = ii[k], ii[(k + 1) % 4]
        B.face([(a[0], a[1], zr), (b[0], b[1], zr), (d[0], d[1], zr), (c[0], c[1], zr)],
               [(a[0] / 2, a[1] / 2), (b[0] / 2, b[1] / 2), (d[0] / 2, d[1] / 2), (c[0] / 2, c[1] / 2)], T, want=(0, 0, 1))
        mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
        Lk = math.hypot(b[0] - a[0], b[1] - a[1])
        B.face([(a[0], a[1], 0.0), (b[0], b[1], 0.0), (b[0], b[1], zr), (a[0], a[1], zr)], [(0, 0), (Lk / 2, 0), (Lk / 2, zr / 2), (0, zr / 2)],
               T, want=mid)
        if lod < 2:
            Lc = math.hypot(d[0] - c[0], d[1] - c[1])
            B.face([(c[0], c[1], 0.005), (d[0], d[1], 0.005), (d[0], d[1], zr), (c[0], c[1], zr)],
                   [(0, 0), (Lc / 2, 0), (Lc / 2, zr / 2), (0, zr / 2)], T, want=-mid)
    q = [(p[0], p[1], zw) for p in ii]
    B.face(q, [(p[0] / 4, p[1] / 4) for p in q], "M_Garibaldi_Acqua", want=(0, 0, 1))
    if lod < 2:
        q = [(p[0], p[1], 0.005) for p in ii]
        B.face(q, [(p[0] / 4, p[1] / 4) for p in q], "M_Verdi_Calcestruzzo", want=(0, 0, 1))
    name = "SM_Verdi_Vasca_Centrale" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        _clear_ucx(name)
        pk._ucx(name, [(-L2, L2, -W2, -W2 + r, -0.2, zr), (-L2, L2, W2 - r, W2, -0.2, zr),
                       (-L2, -L2 + r, -W2 + r, W2 - r, -0.2, zr), (L2 - r, L2, -W2 + r, W2 - r, -0.2, zr)], coll)
    return o


ASSETS = {"SM_Verdi_Buren_Portale": build_portale, "SM_Verdi_Buren_Colonna": build_colonna,
          "SM_Verdi_Buren_ColonnaVasca": build_colonna_vasca, "SM_Verdi_Vasca_Centrale": build_vasca}


def build_all(lods=(0, 1, 2)):
    vt.buren_materials()
    coll = _coll(COLL)
    res = {}
    for nm, fn in ASSETS.items():
        for lod in lods:
            o = fn(lod, coll)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    # gli asset stanno nell'origine (export mode="asset"): nascosti in vista e in render, si vedono le istanze POSA_*
    for o in coll.objects:
        o.hide_render = True
        o.hide_set(True)
    return res


# ---------------------------------------------------------------------------------------------------------------
# posa (scheda §5.3, §5.5, §5.6, §7)
# ---------------------------------------------------------------------------------------------------------------
def placements():
    """[(id, asset, x, y, z, yaw_locale, slot0, slot1, nota)] — slot0 = faccia A (-X locale), slot1 = faccia B (+X locale)."""
    out = []
    zc = vd.CAVEA["z"] + 0.005
    for k, x in enumerate(vd.BUREN_E_X):
        fi, fe = vd.SEQ_E[k]
        # filare E: la faccia interna guarda la cavea (SW = -X) = faccia A
        out.append((f"E{k + 1:02d}", "SM_Verdi_Buren_Portale", x, vd.Y_ASSE, 0.0, 0.0, MAT[fi], MAT[fe],
                    f"filare E n.{k + 1}: interna {fi} / esterna {fe}"))
    for k, x in enumerate(vd.BUREN_O_X):
        fi, fe = vd.SEQ_O[k]
        # filare O: la faccia interna guarda la cavea (NE = +X) = faccia B
        out.append((f"O{k + 1:02d}", "SM_Verdi_Buren_Portale", x, vd.Y_ASSE, 0.0, 0.0, MAT[fe], MAT[fi],
                    f"filare O n.{k + 1}: interna {fi} / esterna {fe}" + (" [S per simmetria]" if fi != "S" or k >= 8 else "")))
    for j, (x, y) in enumerate(vd.BUREN_NERI):
        out.append((f"N{j + 1:02d}", "SM_Verdi_Buren_Portale", x, y, 0.0, 90.0, MAT["N"], MAT["N"],
                    "nero a righe all'attraversamento, ruotato di 90° (si passa lungo Y)"))
    for j, (x, y) in enumerate(vd.COLONNE_TESTA):
        out.append((f"CT{j + 1}", "SM_Verdi_Buren_Colonna", x, y, 0.0, 0.0, "", "", "colonna di testa microforata"))
    for j, (x, y) in enumerate(vd.COLONNE_VASCA):
        out.append((f"CV{j + 1}", "SM_Verdi_Buren_ColonnaVasca", x, y, zc, 0.0, "", "", "colonna a righe verdi nella vasca centrale"))
    V = vd.VASCA_C
    out.append(("VC", "SM_Verdi_Vasca_Centrale", V["xc"], V["yc"], vd.CAVEA["z"], 0.0, "", "", "vasca centrale della cavea [S ±20 %]"))
    # aranci amari nei prati del settore E (verdi_verde), varianti alternate e yaw vario [F U10, U16; posizioni S]
    import verdi_suolo as vs
    for j, (x, y) in enumerate(vs.aranci_pos()):
        out.append((f"AR{j + 1:02d}", "SM_Verdi_AranciaA" if j % 2 == 0 else "SM_Verdi_AranciaB", x, y, 0.03, float((j * 137) % 360),
                    "", "", "arancio amaro nel prato del settore E"))
    return out


def posa():
    """Istanze di anteprima (mesh condivisa, materiali per oggetto) per i render: collezione VERDI_Posa, nomi POSA_*."""
    cp = _coll(COLL_POSA)
    for o in list(cp.objects):
        bpy.data.objects.remove(o)
    for (pid, asset, x, y, z, yaw, s0, s1, _n) in placements():
        src = bpy.data.objects[asset]
        o = bpy.data.objects.new(f"POSA_{pid}", src.data)
        cp.objects.link(o)
        o.location = (x, y, z)
        o.rotation_euler = (0, 0, math.radians(yaw))
        if asset == "SM_Verdi_Buren_Portale":
            for i, m in enumerate(SLOT):
                o.material_slots[i].link = "OBJECT"
                o.material_slots[i].material = bpy.data.materials[{0: s0, 1: s1}.get(i, m)]
    return len(cp.objects)


def write_csv(path=None):
    path = path or f"{EXPDIR}/verdi_buren_posizioni.csv"
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "asset", "x_m", "y_m", "z_m", "yaw_deg", "scala", "ue_rel_x", "ue_rel_y", "ue_rel_z", "ue_yaw",
                    "ue_x", "ue_y", "ue_z", "slot0_FacciaA", "slot1_FacciaB", "slot2_Righe", "slot3_Profilo", "lod1", "lod2", "nota"])
        for (pid, asset, x, y, z, yaw, s0, s1, n) in placements():
            ax, ay, az = vd.to_ue(x, y, z)
            port = asset == "SM_Verdi_Buren_Portale"
            w.writerow([pid, asset, round(x, 3), round(y, 3), round(z, 3), yaw, 1.0,
                        round(100 * x, 1), round(-100 * y, 1), round(100 * z, 1), -yaw if yaw else 0.0,
                        round(ax, 1), round(ay, 1), round(az, 1),
                        s0, s1, "M_Verdi_Buren_Righe" if port else "", "M_Verdi_Buren_Profilo" if port else "",
                        f"{asset}_LOD1.fbx", f"{asset}_LOD2.fbx", n])
    return path
