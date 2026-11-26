"""garibaldi_arredi.py — arredi della Piazza Garibaldi (2026-11-25): asset nuovi SM_Garibaldi_* e CSV di posa.

Riferimenti: ref/piazza_garibaldi.md §7 (posizioni OSM [V]), foto ref/foto/piazza_garibaldi/oggetti.png [SV] (targhe, segnaletica
turistica, cestino, bicicletta, panchina legno/ghisa, civici 23/24, intarsio a terra), catture 1-9 [SV]. Niente lampioni (l'utente:
in piazza non ci sono). Niente mercato. Niente alcol/tabacco nelle grafiche.
Materiale unico: M_Garibaldi_Dettagli (atlante delle facciate, tasselli di colore garibaldi_tex.SW) + testo geometrico (garibaldi_facciate.put_text).
Pivot: a terra al centro dell'impronta, fronte verso -Y (gli oggetti a muro: origine sul filo del muro, sporgono verso -Y).

    import garibaldi_arredi as ga; importlib.reload(ga)
    ga.build_all()           # asset LOD0/1/2 + UCX in collezione GARIBALDI_Arredi
    ga.write_csv()           # exports/piazza_garibaldi/garibaldi_arredi.csv
    ga.place_preview()       # istanze di anteprima (collezione GARIBALDI_Anteprima, non esportate)
"""
import csv
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import morin_pav_kit as pk

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
COLL = "GARIBALDI_Arredi"
MAT = "M_Garibaldi_Dettagli"


# ------------------------------------------------------------------ primitive ---------------------------------------------------------
def _uv(B, faces, sw):
    for f in faces:
        f.material_index = B.mi(MAT)
        for k, lp in enumerate(f.loops):
            lp[B.uv].uv = gf.sw_uv(sw, k)


def _new_faces(B, verts):
    fs = set()
    for v in verts:
        fs.update(v.link_faces)
    return fs


def box(B, c, s, sw, rot=None):
    """Box centrato in c, dimensioni s (x, y, z), rotazione opzionale (Matrix 3x3 o 4x4)."""
    M = Matrix.Translation(Vector(c))
    if rot is not None:
        M = M @ rot.to_4x4()
    M = M @ Matrix.Diagonal((s[0], s[1], s[2], 1.0))
    r = bmesh.ops.create_cube(B.bm, size=1.0, matrix=M)
    _uv(B, _new_faces(B, r["verts"]), sw)


def cyl(B, p0, p1, r0, sw, n=8, r1=None, caps=True):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    if L < 1e-6:
        return
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    M = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
    r = bmesh.ops.create_cone(B.bm, cap_ends=caps, cap_tris=False, segments=n, radius1=r0, radius2=(r0 if r1 is None else r1),
                              depth=L, matrix=M)
    _uv(B, _new_faces(B, r["verts"]), sw)


def tube_path(B, pts, r, sw, n=6):
    for a, b in zip(pts[:-1], pts[1:]):
        cyl(B, a, b, r, sw, n=n, caps=False)


def torus(B, c, R, r, sw, axis="X", nM=16, nm=6):
    """Toro (ruota) centrato in c, asse 'X' (ruota che rotola lungo Y) o 'Y'."""
    c = Vector(c)
    rings = []
    for i in range(nM):
        a = 2 * math.pi * i / nM
        ring = []
        for j in range(nm):
            b = 2 * math.pi * j / nm
            rr = R + r * math.cos(b)
            if axis == "X":
                p = c + Vector((r * math.sin(b), rr * math.cos(a), rr * math.sin(a)))
            else:
                p = c + Vector((rr * math.cos(a), r * math.sin(b), rr * math.sin(a)))
            ring.append(B.bm.verts.new(p))
        rings.append(ring)
    fs = []
    for i in range(nM):
        for j in range(nm):
            a, b2 = rings[i], rings[(i + 1) % nM]
            fs.append(B.bm.faces.new((a[j], b2[j], b2[(j + 1) % nm], a[(j + 1) % nm])))
    _uv(B, fs, sw)


def quad(B, pts, sw, want):
    B.face(pts, gf.sw_uvs(sw, len(pts)), MAT, want=want)


def text(B, s, origin, right, up, w, h, sw, lod):
    gf.put_text(B, s, Vector(origin), Vector(right), Vector(up), w, h, sw, lod)


def _fix_normals(o):
    """Ricalcola le normali di tutte le isole, poi rimette l'orientamento costruito (want=...) alle isole PIANE (pannelli,
    grafiche, lettere del testo): fix 2026-11-26, il ricalcolo su un quad isolato puo' girarlo a caso (es. pannello blu
    del totem rivolto verso l'interno)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    seen = set()
    planar = []
    for f0 in bm.faces:
        if f0 in seen:
            continue
        isl, stack = [], [f0]
        seen.add(f0)
        while stack:
            f = stack.pop()
            isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen:
                        seen.add(g)
                        stack.append(g)
        n0 = isl[0].normal.copy()
        if all(f.normal.dot(n0) > 0.999 for f in isl):
            planar.extend((f, f.normal.copy()) for f in isl)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    for f, n in planar:
        if f.normal.dot(n) < 0:
            f.normal_flip()
    bm.to_mesh(o.data)
    bm.free()


# ------------------------------------------------------------------ asset -------------------------------------------------------------
def a_panchina(B, lod):
    """Panchina 1,80 m: doghe di legno, fianchi in ghisa nera [F oggetti.png, OSM material=wood]."""
    L = 1.80
    for sx in (-0.78, 0.78):                      # fianchi in ghisa: gamba anteriore, posteriore inclinata, bracciolo, traverso
        box(B, (sx, -0.20, 0.21), (0.05, 0.05, 0.42), "ferro")
        cyl(B, (sx, 0.12, 0.0), (sx, 0.22, 0.82), 0.028, "ferro", n=6)
        box(B, (sx, -0.02, 0.40), (0.05, 0.46, 0.04), "ferro")
        box(B, (sx, -0.04, 0.63), (0.05, 0.44, 0.035), "ferro")
        box(B, (sx, -0.25, 0.53), (0.05, 0.04, 0.20), "ferro")
        box(B, (sx, -0.02, 0.02), (0.06, 0.48, 0.04), "ferro")
    for k in range(4):                            # seduta: 4 doghe
        box(B, (0, -0.22 + k * 0.105, 0.44), (L, 0.085, 0.03), "legno")
    for k in range(3):                            # schienale: 3 doghe inclinate
        z = 0.56 + k * 0.11
        y = 0.145 + (z - 0.56) * 0.12
        box(B, (0, y, z), (L, 0.025, 0.085), "legno", rot=Matrix.Rotation(math.radians(-8), 3, "X"))
    return [(-0.9, 0.9, -0.27, 0.25, 0.0, 0.47), (-0.9, 0.9, 0.08, 0.28, 0.47, 0.85)]


def a_cestino(B, lod):
    """Cestino cilindrico nero con anello in alto e base [F oggetti.png]; targhetta generica (nessun simbolo)."""
    n = {0: 16, 1: 12, 2: 8}[lod]
    cyl(B, (0, 0, 0.0), (0, 0, 0.06), 0.17, "ferro", n=n)
    cyl(B, (0, 0, 0.06), (0, 0, 0.14), 0.12, "ferro", n=n)
    cyl(B, (0, 0, 0.14), (0, 0, 0.80), 0.20, "ferro", n=n, caps=False)
    cyl(B, (0, 0, 0.14), (0, 0, 0.78), 0.185, "ombra", n=n, caps=False)       # parete interna
    cyl(B, (0, 0, 0.14), (0, 0, 0.16), 0.19, "insegna_nera", n=n)
    cyl(B, (0, 0, 0.78), (0, 0, 0.86), 0.215, "ferro", n=n)                   # anello
    cyl(B, (0, 0, 0.84), (0, 0, 0.865), 0.17, "insegna_nera", n=n)            # bocca (scura)
    box(B, (0, -0.205, 0.50), (0.07, 0.008, 0.09), "lamiera")                 # targhetta
    return [(-0.215, 0.215, -0.215, 0.215, 0.0, 0.865)]


# v3 (2026-11-25): segnaletica turistica come PANNELLO UNICO grigio-azzurro a righe (icone + frecce) [F oggetti.png];
# texture propria T_Garibaldi_Segnaletica (1024 px, grafica inventata): pannello 0,62 x 0,80 m in u 0-0,775, disco blu
# info/QR in u 0,775-1 / v 0,775-1. I nomi delle mete sono testo geometrico sopra la texture.
SEG_TEX = 1024
SEG_PW, SEG_PH = 0.62, 0.80
SEG_ROWS = [("Stazione FS", -1, 3), ("Centro", 1, 2), ("Musei", 1, 3), ("Castello S. Giorgio", 1, 1)]
SEG_DISC = (0.775, 0.775, 1.0, 1.0)


def make_segnaletica_tex():
    import numpy as np
    import garibaldi_tex as gt
    import morin_texphoto as tp
    n = SEG_TEX
    m = 0.80                                  # metri rappresentati (lato della texture)
    D = np.ones((n, n, 3), np.float32) * gt._c((150, 168, 172))
    H = np.full((n, n), 0.5, np.float32)
    R = np.full((n, n), 0.45, np.float32)
    M = np.zeros((n, n), np.float32)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    U = (xx + 0.5) / n * m
    V = (n - yy - 0.5) / n * m
    pan = U < SEG_PW
    D[pan] = gt._c((176, 192, 194))      # grigio-azzurro del pannello
    rh = SEG_PH / len(SEG_ROWS)
    for k, (name, side, nic) in enumerate(SEG_ROWS):
        v1 = SEG_PH - k * rh
        v0 = v1 - rh
        vc = (v0 + v1) / 2
        # filetto bianco di separazione
        line = pan & (np.abs(V - v0) < 0.004) & (k < len(SEG_ROWS) - 1)
        D[line] = gt._c((240, 242, 240))
        # freccia nel cerchio rosso (sul lato della direzione)
        cxa = 0.06 if side < 0 else SEG_PW - 0.06
        dc = np.sqrt((U - cxa) ** 2 + (V - vc) ** 2)
        circ = dc < 0.042
        D[circ] = gt._c((196, 40, 40))
        ax = (U - cxa) * side
        arrow = circ & (((np.abs(V - vc) < 0.007) & (ax > -0.026) & (ax < 0.018)) |
                        ((ax > 0.0) & (ax < 0.026) & (np.abs(V - vc) < (0.026 - ax) * 0.9)))
        D[arrow] = gt._c((250, 250, 250))
        # icone blu (pittogrammi bianchi semplificati: treno, museo, castello, info)
        for j in range(nic):
            ux = (0.13 if side < 0 else 0.03) + j * 0.075
            if side > 0:
                ux = SEG_PW - 0.13 - (j + 1) * 0.075
            sq = pan & (U > ux) & (U < ux + 0.062) & (np.abs(V - vc) < 0.031)
            D[sq] = gt._c((30, 70, 150))
            pk_ = (k * 3 + j) % 4
            cx_, cy_ = ux + 0.031, vc
            if pk_ == 0:      # treno: rettangolo arrotondato + finestre
                g = sq & (np.abs(U - cx_) < 0.018) & (np.abs(V - cy_) < 0.020) & ~((np.abs(V - cy_ - 0.006) < 0.006) & (np.abs(U - cx_) < 0.012))
            elif pk_ == 1:    # museo: timpano + colonne
                g = sq & (((np.abs(V - cy_ - 0.016) < 0.010 - np.abs(U - cx_) * 0.4) & (np.abs(U - cx_) < 0.022)) |
                          ((np.abs(V - cy_ + 0.004) < 0.012) & (((U - cx_ + 0.02) / 0.01 % 1.0) < 0.45) & (np.abs(U - cx_) < 0.021)))
            elif pk_ == 2:    # castello: merli
                g = sq & (np.abs(U - cx_) < 0.02) & (V < cy_ + 0.008) & (V > cy_ - 0.02) | \
                    sq & (np.abs(U - cx_) < 0.02) & (V >= cy_ + 0.008) & (V < cy_ + 0.018) & ((((U - cx_ + 0.02) / 0.01) % 1.0) < 0.5)
            else:             # info "i"
                g = sq & (((np.abs(U - cx_) < 0.005) & (V > cy_ - 0.018) & (V < cy_ + 0.006)) | (np.sqrt((U - cx_) ** 2 + (V - cy_ - 0.014) ** 2) < 0.006))
            D[g] = gt._c((248, 248, 248))
    # bordo del pannello
    edge = pan & (V < SEG_PH) & ((U < 0.008) | (U > SEG_PW - 0.008) | (V < 0.008) | (V > SEG_PH - 0.008))
    D[edge] = gt._c((120, 130, 134))
    # disco blu info/QR (grafica inventata)
    du0, dv0, du1, dv1 = [c * m for c in SEG_DISC]
    dcx, dcy, dr = (du0 + du1) / 2, (dv0 + dv1) / 2, (du1 - du0) / 2
    dd = np.sqrt((U - dcx) ** 2 + (V - dcy) ** 2)
    reg = (U >= du0) & (V >= dv0)
    D[reg] = gt._c((40, 80, 170))
    D[reg & (np.abs(dd - dr * 0.92) < dr * 0.035)] = gt._c((245, 245, 245))
    rng = np.random.default_rng(77)
    q0x, q0y, qs = dcx - dr * 0.38, dcy - dr * 0.48, dr * 0.62
    cell = qs / 9
    bits = rng.random((9, 9)) > 0.5
    for a_ in (0, 6):
        for b_ in (0, 6):
            bits[a_:a_ + 3, b_:b_ + 3] = True
    qx = ((U - q0x) / cell).astype(int)
    qy = ((V - q0y) / cell).astype(int)
    inq = reg & (U >= q0x) & (U < q0x + qs) & (V >= q0y) & (V < q0y + qs)
    D[inq] = gt._c((250, 250, 250))
    bm = np.zeros_like(inq)
    bm[inq] = bits[np.clip(qy[inq], 0, 8), np.clip(qx[inq], 0, 8)]
    D[bm] = gt._c((20, 20, 30))
    # "i" bianca sopra il QR
    ic = reg & (((np.abs(U - dcx) < dr * 0.05) & (V > dcy + dr * 0.25) & (V < dcy + dr * 0.55)) |
                (np.sqrt((U - dcx) ** 2 + (V - dcy - dr * 0.68) ** 2) < dr * 0.06))
    D[ic] = gt._c((250, 250, 250))
    R[reg] = 0.35
    T = gt.TEXDIR
    gt._save_jpg_rgb(np.clip(D, 0, 1), f"{T}/T_Garibaldi_Segnaletica_D.jpg")
    tp.save(tp.normal_dx(H, 1.0), f"{T}/T_Garibaldi_Segnaletica_N.png")
    gt._save_jpg_rgb(np.dstack([np.ones_like(H), R, M]), f"{T}/T_Garibaldi_Segnaletica_ORM.jpg")
    pk._pbr_material("M_Garibaldi_Segnaletica", f"{T}/T_Garibaldi_Segnaletica_D.jpg", f"{T}/T_Garibaldi_Segnaletica_N.png",
                     f"{T}/T_Garibaldi_Segnaletica_ORM.jpg")


def _seg_uv(u_m, v_m):
    return (u_m / 0.80, v_m / 0.80)


def a_palo_segnaletica(B, lod):
    """Palo grigio con PANNELLO UNICO di segnaletica turistica pedonale (righe con icone e frecce: Stazione FS, Centro, Musei,
    Castello S. Giorgio) a sinistra del palo e cartello tondo blu info/QR sotto [F oggetti.png]. v3 2026-11-25."""
    n = {0: 10, 1: 8, 2: 6}[lod]
    cyl(B, (0, 0, 0), (0, 0, 3.40), 0.035, "lamiera", n=n)
    cyl(B, (0, 0, 3.40), (0, 0, 3.43), 0.04, "lamiera", n=n)
    # pannello: lato destro accostato al palo, z 2,55-3,35, spessore 3 cm (fronte -Y con la grafica, retro grigio)
    x1 = -0.045
    x0 = x1 - SEG_PW
    z0, z1 = 2.55, 2.55 + SEG_PH
    th = 0.03
    box(B, ((x0 + x1) / 2, 0.0, (z0 + z1) / 2), (SEG_PW, th, SEG_PH), "lamiera")
    yf = -th / 2 - 0.006          # fix 2026-11-26: 6 mm dalla faccia del box (prima 2 mm, z-fighting)
    B.face([(x0, yf, z0), (x1, yf, z0), (x1, yf, z1), (x0, yf, z1)],
           [_seg_uv(0, 0), _seg_uv(SEG_PW, 0), _seg_uv(SEG_PW, SEG_PH), _seg_uv(0, SEG_PH)], "M_Garibaldi_Segnaletica", want=(0, -1, 0))
    # staffe al palo
    for z in (z0 + 0.12, z1 - 0.12):
        box(B, (-0.04, 0, z), (0.05, 0.05, 0.05), "lamiera")
    # nomi delle mete (testo geometrico blu scuro sulla grafica)
    rh = SEG_PH / len(SEG_ROWS)
    for k, (name, side, nic) in enumerate(SEG_ROWS):
        vc = SEG_PH - (k + 0.5) * rh
        if side < 0:
            tx0, tx1 = 0.13 + nic * 0.075 + 0.01, SEG_PW - 0.02
        else:
            tx0, tx1 = 0.02, SEG_PW - 0.13 - nic * 0.075 - 0.01
        text(B, name, (x0 + (tx0 + tx1) / 2, yf - 0.006, z0 + vc), (1, 0, 0), (0, 0, 1), tx1 - tx0, 0.05, "lett_blu", lod)
    # cartello tondo blu Ø 0,36 a 2,05 m, sul fronte del palo (info/QR, grafica inventata)
    nd = {0: 24, 1: 16, 2: 12}[lod]
    cyl(B, (0, -0.04, 2.05), (0, -0.055, 2.05), 0.18, "insegna_blu", n=nd)
    du0, dv0, du1, dv1 = [c * 0.80 for c in SEG_DISC]
    dcx, dcy = (du0 + du1) / 2, (dv0 + dv1) / 2
    dr = (du1 - du0) / 2
    yd = -0.061                   # fix 2026-11-26: 6 mm davanti al disco (prima 1,5 mm)
    for k in range(nd):
        a0, a1 = 2 * math.pi * k / nd, 2 * math.pi * (k + 1) / nd
        pts = [(0, yd, 2.05), (0.178 * math.cos(a0), yd, 2.05 + 0.178 * math.sin(a0)), (0.178 * math.cos(a1), yd, 2.05 + 0.178 * math.sin(a1))]
        uvs = [_seg_uv(dcx + p[0] / 0.178 * dr * 0.98, dcy + (p[2] - 2.05) / 0.178 * dr * 0.98) for p in pts]
        B.face(pts, uvs, "M_Garibaldi_Segnaletica", want=(0, -1, 0))
    return [(x0, 0.0, -0.06, 0.06, z0, z1), (-0.05, 0.05, -0.06, 0.05, 0.0, 3.43)]


def a_targhe(B, lod):
    """Kit a muro del fronte A (civici 23/24) [F oggetti.png]: targa stradale in marmo PIAZZA GARIBALDI, targa QUARTIERE DEL PRIONE,
    lapide (righe illeggibili), numeri civici. Origine sul filo del muro all'altezza del cestino (scheda: (13,3; -11,0)), x lungo
    la facciata verso Via del Prione, le targhe sporgono verso -Y. v2: origine sul pilastro fra i due archi (palo davanti)."""
    def plaque(cx, cz, w, h, s, th=0.03):
        box(B, (cx, -th / 2, cz), (w, th, h), "marmo")
        if s:
            text(B, s, (cx, -th - 0.006, cz), (1, 0, 0), (0, 0, 1), w * 0.86, h * 0.72, "lett_nera", lod)
    # v3: posizioni rifatte sugli archi con cornice (23: s 0,8-2,8; 24: s 4,4-6,4 rispetto al lato; origine a s 3,3)
    plaque(0.35, 3.90, 0.80, 0.40, "PIAZZA\nGARIBALDI")
    plaque(3.95, 4.15, 0.74, 0.34, "QUARTIERE\nDEL PRIONE")
    # lapide: righe incise non leggibili
    box(B, (3.95, -0.02, 3.40), (0.66, 0.04, 0.44), "marmo")
    if lod < 2:
        for k in range(6):
            w = 0.52 if k not in (0, 5) else 0.30
            box(B, (3.95, -0.041, 3.56 - k * 0.062), (w, 0.010, 0.018), "ombra")   # fix 2026-11-26: fronte a 6 mm (prima 2)
    plaque(-0.17, 2.35, 0.15, 0.11, "23", th=0.015)   # sotto il pannello della segnaletica
    plaque(3.45, 2.75, 0.15, 0.11, "24", th=0.015)
    return [(-0.25, 4.35, -0.05, 0.0, 2.28, 4.35)]


def a_bicicletta(B, lod):
    """Bicicletta nera da citta' con borsa posteriore [F oggetti.png]. Lungo X, ruote Ø 0,70."""
    nM, nm = {0: (20, 6), 1: (14, 4), 2: (10, 3)}[lod]
    Rw = 0.33
    for x in (-0.55, 0.55):
        torus(B, (x, 0, Rw + 0.02), Rw, 0.022, "insegna_nera", axis="Y", nM=nM, nm=nm)          # copertone
        if lod < 2:
            torus(B, (x, 0, Rw + 0.02), Rw - 0.03, 0.008, "lamiera", axis="Y", nM=nM, nm=3)     # cerchio
            for k in range(6 if lod == 0 else 4):                                               # raggi (a coppie)
                a = math.pi * k / (6 if lod == 0 else 4)
                c = Vector((x, 0, Rw + 0.02))
                d = Vector((math.cos(a), 0, math.sin(a))) * (Rw - 0.03)
                cyl(B, c - d, c + d, 0.003, "lamiera", n=3, caps=False)
        cyl(B, (x, -0.03, Rw + 0.02), (x, 0.03, Rw + 0.02), 0.03, "lamiera", n=6)               # mozzo
    t = 0.018
    bb = Vector((0.0, 0, 0.33))      # movimento centrale
    st = Vector((-0.16, 0, 0.88))    # piantone sella
    hd = Vector((0.42, 0, 0.92))     # sterzo
    rear, front = Vector((-0.55, 0, 0.35)), Vector((0.55, 0, 0.35))
    for a, b in ((bb, st), (bb, hd + Vector((0, 0, -0.18))), (bb, rear), (st, rear), (hd, front), (st + Vector((0.05, 0, -0.08)), hd + Vector((0, 0, -0.06)))):
        cyl(B, a, b, t, "ferro", n=6, caps=False)
    cyl(B, hd, hd + Vector((-0.05, 0, 0.18)), t, "ferro", n=6)
    cyl(B, hd + Vector((-0.12, -0.28, 0.18)), hd + Vector((-0.12, 0.28, 0.18)), 0.012, "ferro", n=6)       # manubrio
    tube_path(B, [hd + Vector((-0.05, 0, 0.18)), hd + Vector((-0.12, 0, 0.18))], 0.014, "ferro")
    box(B, st + Vector((0, 0, 0.10)), (0.26, 0.15, 0.06), "insegna_nera")                                  # sella
    cyl(B, st, st + Vector((0, 0, 0.07)), 0.012, "lamiera", n=6)
    # portapacchi e borsa
    box(B, (-0.52, 0, 0.72), (0.40, 0.14, 0.015), "ferro")
    box(B, (-0.52, 0.12, 0.59), (0.34, 0.12, 0.24), "insegna_nera")   # fix 2026-11-26: sotto il portapacchi (prima 2,5 mm sopra)
    box(B, (-0.45, 0, 0.35), (0.04, 0.10, 0.20), "ferro") if lod < 2 else None
    # parafanghi
    if lod < 2:
        for x in (-0.55, 0.55):
            pts = [(x + (Rw + 0.05) * math.cos(a), 0, Rw + 0.02 + (Rw + 0.05) * math.sin(a))
                   for a in [math.radians(20 + 140 * k / 6) for k in range(7)]]
            if x > 0:
                pts = [(2 * x - p[0], p[1], p[2]) for p in pts]
            tube_path(B, pts, 0.02, "ferro", n=4)
    # pedali
    cyl(B, bb + Vector((0, -0.09, 0)), bb + Vector((0, 0.09, 0)), 0.05, "ferro", n=8)
    return [(-0.9, 0.9, -0.3, 0.3, 0.0, 1.1)]


def a_lanterna(B, lod):
    """Lanterna a muro in ferro su braccio (fronti E e H) [F foto verso Prione, scheda §7]. Origine sul muro, sporge verso -Y."""
    n = {0: 6, 1: 6, 2: 4}[lod]
    box(B, (0, -0.01, 0.0), (0.12, 0.02, 0.22), "ferro")                       # piastra
    tube_path(B, [(0, -0.02, 0.05), (0, -0.25, 0.08), (0, -0.42, 0.04), (0, -0.48, -0.06)], 0.014, "ferro")
    tube_path(B, [(0, -0.02, -0.08), (0, -0.20, 0.0), (0, -0.30, 0.07)], 0.01, "ferro") if lod < 2 else None
    c = Vector((0, -0.48, -0.30))
    cyl(B, c + Vector((0, 0, -0.18)), c + Vector((0, 0, 0.14)), 0.12, "lampada", n=n, r1=0.15)            # vetro
    cyl(B, c + Vector((0, 0, 0.14)), c + Vector((0, 0, 0.20)), 0.17, "ferro", n=n, r1=0.04)               # cappello
    cyl(B, c + Vector((0, 0, 0.20)), c + Vector((0, 0, 0.24)), 0.03, "ferro", n=n)
    cyl(B, c + Vector((0, 0, -0.22)), c + Vector((0, 0, -0.18)), 0.10, "ferro", n=n, r1=0.12)             # fondo
    if lod < 2:
        for k in range(n):                                                                                  # montanti
            a = 2 * math.pi * (k + 0.5) / n
            cyl(B, c + Vector((0.125 * math.cos(a), 0.125 * math.sin(a), -0.18)),
                c + Vector((0.155 * math.cos(a), 0.155 * math.sin(a), 0.14)), 0.008, "ferro", n=3, caps=False)
    return [(-0.17, 0.17, -0.65, 0.0, -0.53, 0.12)]


def a_totem(B, lod):
    """Totem pubblicitario 1,0 x 2,2 m davanti al palazzo H [F foto 1, 5]: grafica inventata (evento civico, niente marchi)."""
    box(B, (0, 0, 0.04), (1.05, 0.40, 0.08), "lamiera")
    box(B, (0, 0, 1.15), (1.0, 0.30, 2.14), "insegna_nera")
    box(B, (0, 0, 2.25), (1.04, 0.34, 0.08), "lamiera")
    # fix 2026-11-26 (z-fighting in UEFN): strati a 6 mm l'uno dall'altro sopra la faccia del box (0,15): blu 0,156,
    # giallo 0,162, testo 0,168 (prima blu e giallo complanari a 0,151 e testo a ~0,1525)
    for sg, want, r in ((-1, (0, -1, 0), (1, 0, 0)), (1, (0, 1, 0), (-1, 0, 0))):
        def pane(z0, z1, sw, inset=0.05, yy=sg * 0.156):
            x0, x1 = -0.5 + inset, 0.5 - inset
            if r[0] < 0:
                x0, x1 = x1, x0
            quad(B, [(x0, yy, z0), (x1, yy, z0), (x1, yy, z1), (x0, yy, z1)], sw, want)
        pane(0.25, 2.10, "insegna_blu")
        pane(0.30, 0.75, "insegna_gialla", 0.09, yy=sg * 0.162)
        y2 = sg * 0.168
        text(B, "LA SPEZIA", (0, y2, 1.85), r, (0, 0, 1), 0.78, 0.16, "lett_bianca", lod)
        text(B, "ESTATE\nIN PIAZZA", (0, y2, 1.38), r, (0, 0, 1), 0.78, 0.48, "lett_bianca", lod)
        text(B, "CONCERTI\nAL TRAMONTO", (0, y2, 0.53), r, (0, 0, 1), 0.70, 0.30, "lett_blu", lod)
    return [(-0.53, 0.53, -0.2, 0.2, 0.0, 2.29)]


def a_fittone(B, lod):
    """Dissuasore in ghisa nera con fascia bianca (sbocco di Viale Garibaldi) [F foto 3; posizioni S]."""
    n = {0: 12, 1: 8, 2: 6}[lod]
    cyl(B, (0, 0, 0), (0, 0, 0.06), 0.09, "ferro", n=n)
    cyl(B, (0, 0, 0.06), (0, 0, 0.82), 0.065, "ferro", n=n, r1=0.055, caps=False)
    cyl(B, (0, 0, 0.70), (0, 0, 0.75), 0.06, "lett_bianca", n=n, caps=False)
    cyl(B, (0, 0, 0.82), (0, 0, 0.90), 0.07, "ferro", n=n, r1=0.03)
    return [(-0.09, 0.09, -0.09, 0.09, 0.0, 0.9)]


def _veicolo_ruote(B, xs, R, w, lod):
    n = {0: 14, 1: 10, 2: 8}[lod]
    for x in xs:
        cyl(B, (x, -w / 2, R), (x, w / 2, R), R, "insegna_nera", n=n)
        cyl(B, (x, -w / 2 - 0.008, R), (x, w / 2 + 0.008, R), R * 0.55, "lamiera", n=n)   # fix 2026-11-26: 8 mm (prima 3)


def a_scooter(B, lod, col="insegna_bianca"):
    """Scooter a ruote alte, ~1,85 m [F foto 3]: colori generici, nessun logo, nessuna targa."""
    _veicolo_ruote(B, (-0.65, 0.68), 0.27, 0.11, lod)
    box(B, (-0.33, 0, 0.55), (0.80, 0.34, 0.36), col)                      # carrozzeria posteriore
    box(B, (-0.30, 0, 0.78), (0.70, 0.30, 0.10), "insegna_nera")          # sella
    box(B, (0.08, 0, 0.32), (0.55, 0.30, 0.10), col)                       # pedana
    box(B, (0.42, 0, 0.72), (0.10, 0.40, 0.70), col, rot=Matrix.Rotation(math.radians(-14), 3, "Y"))   # scudo
    cyl(B, (0.52, 0, 0.45), (0.62, 0, 1.08), 0.03, "lamiera", n=6)                                       # piantone
    cyl(B, (0.60, -0.36, 1.10), (0.60, 0.36, 1.10), 0.014, "ferro", n=6)                                  # manubrio
    box(B, (0.62, 0, 1.08), (0.14, 0.22, 0.10), col)                                                      # cupolino
    box(B, (0.68, 0, 0.36), (0.30, 0.15, 0.04), col)                                                      # parafango (fix 2026-11-26: 0,15 per staccarlo dal mozzo)
    box(B, (-0.62, 0, 0.94), (0.20, 0.24, 0.12), "insegna_nera")                                         # bauletto
    if lod < 2:
        cyl(B, (-0.4, 0.17, 0.30), (-0.9, 0.17, 0.35), 0.035, "lamiera", n=6)                            # marmitta
        for s in (-1, 1):
            cyl(B, (0.58, s * 0.24, 1.12), (0.56, s * 0.28, 1.30), 0.008, "ferro", n=4)                   # specchi
            box(B, (0.56, s * 0.28, 1.32), (0.03, 0.10, 0.06), "ferro")
    return [(-0.95, 0.95, -0.38, 0.38, 0.0, 1.32)]


def a_moto(B, lod):
    """Moto naked rosso scuro [F foto 3], nessun logo ne' targa."""
    _veicolo_ruote(B, (-0.72, 0.72), 0.31, 0.16, lod)
    box(B, (0.05, 0, 0.62), (0.75, 0.30, 0.34), "insegna_bordeaux")        # serbatoio/telaio
    box(B, (-0.10, 0, 0.42), (0.45, 0.26, 0.30), "ombra")                   # motore
    box(B, (-0.45, 0, 0.82), (0.60, 0.26, 0.08), "insegna_nera")           # sella
    box(B, (-0.80, 0, 0.84), (0.35, 0.18, 0.08), "insegna_bordeaux")       # codino
    cyl(B, (0.55, 0, 0.62), (0.72, 0, 0.31), 0.03, "lamiera", n=6)        # forcella
    cyl(B, (0.45, -0.38, 1.02), (0.45, 0.38, 1.02), 0.014, "ferro", n=6)
    cyl(B, (0.50, 0, 0.75), (0.45, 0, 1.02), 0.03, "lamiera", n=6)
    cyl(B, (0.62, 0, 0.85), (0.66, 0, 0.85), 0.09, "lampada", n=10)        # faro
    cyl(B, (-0.72, 0, 0.31), (-0.15, 0, 0.42), 0.03, "lamiera", n=6)       # forcellone
    if lod < 2:
        cyl(B, (-0.15, 0.17, 0.30), (-0.85, 0.17, 0.48), 0.045, "lamiera", n=8)
    return [(-1.05, 1.05, -0.4, 0.4, 0.0, 1.1)]


def a_monopattino(B, lod, col="insegna_verde"):
    """Monopattino in sharing (colore generico, nessun logo) [F foto 3]."""
    _veicolo_ruote(B, (-0.45, 0.45), 0.11, 0.05, lod)
    box(B, (0, 0, 0.17), (0.80, 0.17, 0.05), col)
    box(B, (0, 0, 0.198), (0.70, 0.13, 0.006), "insegna_nera")
    cyl(B, (0.45, 0, 0.12), (0.40, 0, 1.12), 0.024, col, n=8)
    cyl(B, (0.40, -0.24, 1.12), (0.40, 0.24, 1.12), 0.015, "insegna_nera", n=6)
    box(B, (0.43, 0, 0.92), (0.06, 0.09, 0.12), "insegna_nera")
    box(B, (-0.45, 0, 0.26), (0.18, 0.06, 0.03), col)
    cyl(B, (-0.10, 0.06, 0.15), (-0.30, 0.20, 0.02), 0.008, "lamiera", n=4)                               # cavalletto
    return [(-0.6, 0.6, -0.25, 0.25, 0.0, 1.15)]


def a_rastrelliera(B, lod):
    """Rastrelliera a 5 archetti in acciaio zincato (OSM bicycle_parking) [V posizione, S modello]."""
    n = {0: 8, 1: 6, 2: 4}[lod]
    for k in range(5):
        x = -1.0 + k * 0.5
        pts = [(x, -0.30, 0.0)] + [(x, -0.30 + 0.30 * (1 - math.cos(a)), 0.55 + 0.30 * math.sin(a))
                                   for a in [math.pi * i / n for i in range(n + 1)]] + [(x, 0.30, 0.0)]
        pts[1] = (x, -0.30, 0.55)
        pts[-2] = (x, 0.30, 0.55)
        tube_path(B, pts, 0.024, "lamiera", n=6)
    cyl(B, (-1.1, 0, 0.30), (1.1, 0, 0.30), 0.02, "lamiera", n=6)
    return [(-1.05, 1.05, -0.33, 0.33, 0.0, 0.87)]


def a_cassetta_postale(B, lod):
    """Cassetta postale rossa a colonnina (OSM post_box), nessun logo [S modello]."""
    box(B, (0, 0, 0.45), (0.10, 0.10, 0.9), "ferro")
    box(B, (0, 0, 1.12), (0.40, 0.32, 0.46), "tenda_rossa")
    n = {0: 12, 1: 8, 2: 6}[lod]
    cyl(B, (-0.20, 0, 1.35), (0.20, 0, 1.35), 0.16, "tenda_rossa", n=n)
    box(B, (0, -0.162, 1.24), (0.24, 0.006, 0.03), "insegna_nera")                    # buca
    box(B, (0, -0.162, 1.02), (0.18, 0.006, 0.12), "lett_bianca")                     # targhetta orari (senza marchio)
    return [(-0.21, 0.21, -0.17, 0.17, 0.0, 1.52)]


def a_intarsio(B, lod):
    """Disco in pietra chiara a terra con rombo/stella scura, Ø 2,6 [F oggetti.png in basso a destra: non e' la piattaforma
    della fontana (che dista ~10 m dal fronte A); dimensione e posizione S]."""
    n = {0: 48, 1: 32, 2: 20}[lod]
    R = 1.3
    z = 0.006                     # fix 2026-11-26: strati a 6 mm (prima 3 mm sul suolo, 1-1,5 mm fra loro)
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        quad(B, [(0, 0, z), (R * math.cos(a0), R * math.sin(a0), z), (R * math.cos(a1), R * math.sin(a1), z)], "marmo", (0, 0, 1))
    for ang, L, wd in ((0, 1.15, 0.30), (math.pi / 2, 1.15, 0.30), (math.pi / 4, 0.70, 0.18), (3 * math.pi / 4, 0.70, 0.18)):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(L * ca, L * sa), (-wd * sa, wd * ca), (-L * ca, -L * sa), (wd * sa, -wd * ca)]
        quad(B, [(p[0], p[1], z + 0.006 + 0.006 * (ang > 0.1)) for p in pts], "pietra_scura" if L > 1 else "ombra", (0, 0, 1))
    return [(-1.3, 1.3, -1.3, 1.3, -0.05, 0.003)]


ASSETS = {
    "SM_Garibaldi_Panchina": a_panchina,
    "SM_Garibaldi_Cestino": a_cestino,
    "SM_Garibaldi_PaloSegnaletica": a_palo_segnaletica,
    "SM_Garibaldi_Targhe_A": a_targhe,
    "SM_Garibaldi_Bicicletta": a_bicicletta,
    "SM_Garibaldi_Lanterna": a_lanterna,
    "SM_Garibaldi_Totem": a_totem,
    "SM_Garibaldi_Fittone": a_fittone,
    "SM_Garibaldi_Scooter": a_scooter,
    "SM_Garibaldi_Moto": a_moto,
    "SM_Garibaldi_Monopattino": a_monopattino,
    "SM_Garibaldi_Rastrelliera": a_rastrelliera,
    "SM_Garibaldi_CassettaPostale": a_cassetta_postale,
    "SM_Garibaldi_Intarsio": a_intarsio,
}


def _tris(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def _decimate(o, target):
    m = o.modifiers.new("dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = max(0.05, min(1.0, target / max(1, _tris(o))))
    try:
        m.delimit = {"UV"}
    except TypeError:
        pass
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    old = o.data
    o.data = me
    me.name = old.name
    bpy.data.meshes.remove(old)


# LOD1 non decimati (fix 2026-11-26): la decimazione rompeva le scritte e il cappello del totem; il LOD1 resta quello
# costruito (testo a risoluzione ridotta), ~80 % del LOD0.
NO_DECIMATE_LOD1 = {"SM_Garibaldi_Totem"}


def build_one(name, coll=None):
    coll = coll or gf._coll(COLL)
    out = {}
    t0 = None
    for lod in (0, 1, 2):
        B = gf.Builder()
        boxes = ASSETS[name](B, lod)
        on = name if lod == 0 else f"{name}_LOD{lod}"
        o = B.finish(on, coll)
        _fix_normals(o)
        t = _tris(o)
        if lod == 0:
            t0 = t
            for k in range(10):
                u = bpy.data.objects.get(f"UCX_{name}_{k:02d}")
                if u is not None:
                    bpy.data.objects.remove(u)
            pk._ucx(name, boxes, coll)
        else:
            target = t0 * (0.5 if lod == 1 else 0.15)
            if t > target * 1.2 and t > 60 and not (lod == 1 and name in NO_DECIMATE_LOD1):
                _decimate(o, target)
        out[on] = _tris(o)
    return out


def build_all():
    res = {}
    for n in ASSETS:
        res.update(build_one(n))
    return res


# ------------------------------------------------------------------ posa (terna locale della piazza) ---------------------------------
def yaw_front(n):
    """Yaw (gradi, attorno a Z) che porta il fronte locale -Y dell'asset sulla direzione n."""
    return math.degrees(math.atan2(n.x, -n.y))


def on_front(P0, D, N, t, off):
    p = P0 + D * t + N * off
    return p.x, p.y


def front(p0, p1):
    P0, P1 = Vector(p0), Vector(p1)
    D = (P1 - P0).normalized()
    N = Vector((-D.y, D.x))
    mid = (P0 + P1) / 2
    if N.dot(-mid) < 0:
        N = -N
    return P0, D, N


def placements():
    rows = []

    def add(asset, nome, x, y, z=0.0, yaw=0.0, scala=1.0, nota=""):
        rows.append(dict(asset=asset, nome=nome, x=round(x, 3), y=round(y, 3), z=round(z, 3), yaw=round(yaw, 2), scala=scala, nota=nota))

    # --- fronte A (foto oggetti.png): kit targhe, cestino, palo segnaletica, bici, panchina, intarsio
    P0, D, N = front((15.22, -6.87), (10.78, -20.61))
    yA = yaw_front(N)
    x, y = on_front(P0, D, N, 3.3, 0.0)
    add("SM_Garibaldi_Targhe_A", "Targhe_A", x, y, 0.0, yA, nota="kit a muro, civici 23/24 [F oggetti.png]")
    x, y = on_front(P0, D, N, 3.15, 0.55)     # v3: fra l'arco del 23 e il palo
    add("SM_Garibaldi_Cestino", "Cestino_00", x, y, 0.0, yA, nota="OSM (12,0;-10,6) spostato a 0,55 m dal muro come in foto")
    x, y = on_front(P0, D, N, 3.75, 0.55)     # v3: palo al centro del pilastro, pannello verso il 23
    add("SM_Garibaldi_PaloSegnaletica", "PaloSegnaletica_00", x, y, 0.0, yA, nota="[F oggetti.png]")
    x, y = on_front(P0, D, N, 4.55, 0.75)
    add("SM_Garibaldi_Bicicletta", "Bicicletta_00", x, y, 0.0, yA, nota="appoggiata al palo, parallela al muro")
    x, y = on_front(P0, D, N, 8.55, 1.98)
    add("SM_Garibaldi_Panchina", "Panchina_00", x, y, 0.0, yA, nota="OSM (10,7;-14,4) bench wood")
    x, y = on_front(P0, D, N, 9.6, 4.2)
    add("SM_Garibaldi_Intarsio", "Intarsio_00", x, y, 0.0, yA, nota="[F oggetti.png] posizione e Ø S")
    # --- cestini OSM restanti
    add("SM_Garibaldi_Cestino", "Cestino_01", -11.03, 4.16, 0.0, 90.0, nota="OSM")
    add("SM_Garibaldi_Cestino", "Cestino_02", -6.59, 23.05, 0.0, 180.0, nota="OSM")
    # --- rastrelliera, cassetta postale (OSM)
    add("SM_Garibaldi_Rastrelliera", "Rastrelliera_00", 17.0, -3.99, 0.0, yaw_front(Vector((-0.31, -0.95))) + 90.0, nota="OSM")
    add("SM_Garibaldi_CassettaPostale", "CassettaPostale_00", -15.44, -2.29, 0.0, yaw_front(Vector((1, 0))), nota="OSM")
    # --- totem davanti al palazzo H (foto 1, 5)
    add("SM_Garibaldi_Totem", "Totem_00", 18.6, 13.4, 0.0, yaw_front(Vector((-18.6, -13.4)).normalized()), nota="[F foto 1,5; posizione S]")
    # --- lanterne a muro: fronte E (verso la piazza, +X) e fronte H
    P0e, De, Ne = front((-11.14, -56.11), (-12.89, -15.18))
    for k, t in enumerate((6.0, 13.0, 20.0, 27.0, 34.0)):
        x, y = on_front(P0e, De, Ne, t, 0.0)
        add("SM_Garibaldi_Lanterna", f"Lanterna_E{k}", x, y, 3.6, yaw_front(Ne), nota="[F foto verso Prione; passo S]")
    P0h, Dh, Nh = front((25.97, 23.62), (21.41, 10.02))
    for k, t in enumerate((3.5, 8.0, 12.5)):
        x, y = on_front(P0h, Dh, Nh, t, 0.0)
        add("SM_Garibaldi_Lanterna", f"Lanterna_H{k}", x, y, 3.6, yaw_front(Nh), nota="[S]")
    # --- dehors (asset esistenti): fronte E (Caffe' Romolo ~(-13,1;-19,8), Gelateria ~(-12,8;-28,3)), B, C, Via Fiume
    dehors = []
    for t, tag in ((36.5, "E_Romolo"), (28.0, "E_Gelateria"), (19.5, "E_Dhaba")):
        dehors.append((P0e, De, Ne, t, tag, "SM_Molo_TavoloNero", "SM_Molo_SediaNera"))
    P0b, Db, Nb = front((10.78, -20.61), (8.33, -27.82))
    dehors.append((P0b, Db, Nb, 3.8, "B", "SM_Morin_Tavolino", "SM_Morin_Sedia"))
    P0c, Dc, Nc = front((8.33, -27.82), (3.36, -42.31))
    dehors.append((P0c, Dc, Nc, 7.5, "C_Riservato", "SM_Molo_TavoloNero", "SM_Molo_SediaNera"))
    dehors.append((P0c, Dc, Nc, 12.0, "C_GustoMatto", "SM_Morin_Tavolino", "SM_Morin_Sedia"))
    # v2: sotto le tende a braccio delle facciate (sporgenza 2-3,8 m) i tavolini stanno a 2,0 m dal muro, senza ombrellone;
    # sui fronti B e C (foto 2) c'e' in piu' un ombrellone 3 x 3 oltre la tenda, a 4,8 m.
    for P0x, Dx, Nx, t, tag, tav, sed in dehors:
        yw = yaw_front(Nx)
        rows_off = [2.0] if tag.startswith("E_") else [2.0, 4.8]
        if not tag.startswith("E_"):
            x, y = on_front(P0x, Dx, Nx, t, 4.8)
            add("SM_Molo_Ombrellone3x3", f"Ombrellone_{tag}", x, y, 0.0, yw, nota="dehors [F foto 2]")
        for r_i, off in enumerate(rows_off):
            for j, dt in enumerate((-0.85, 0.85)):
                tx, ty = on_front(P0x, Dx, Nx, t + dt, off)
                add(tav, f"Tavolo_{tag}_{r_i}{j}", tx, ty, 0.0, yw)
                for s, (doff, dy) in enumerate(((-0.55, 0.0), (0.55, 180.0))):
                    sx, sy = on_front(P0x, Dx, Nx, t + dt, off + doff)
                    add(sed, f"Sedia_{tag}_{r_i}{j}{s}", sx, sy, 0.0, yw + dy + (0.0 if sed.startswith("SM_Molo") else 90.0))
        for j, dt in enumerate((-1.9, 1.9)):
            fx, fy = on_front(P0x, Dx, Nx, t + dt, 2.0)
            add(("SM_Morin_Fioriera", "SM_Morin_FiorieraB", "SM_Morin_FiorieraC")[(j + len(tag)) % 3], f"Fioriera_{tag}_{j}", fx, fy, 0.0, yw)
        mx, my = on_front(P0x, Dx, Nx, t - 2.2, 1.2)
        if tag in ("E_Romolo", "C_GustoMatto"):
            add("SM_Molo_CavallettoMenu", f"Cavalletto_{tag}", mx, my, 0.0, yw, nota="lavagna senza alcolici")
    # Via Fiume: dehors con ombrelloni sul lato E (foto 6) [S]
    for k, (x, y) in enumerate(((24.2, 31.0), (25.4, 34.4))):
        add("SM_Molo_Ombrellone3x3", f"Ombrellone_Fiume_{k}", x, y, 0.0, 20.0, nota="[F foto 6; S]")
        add("SM_Morin_Tavolino", f"Tavolo_Fiume_{k}", x, y, 0.0, 0.0)
        add("SM_Morin_Sedia", f"Sedia_Fiume_{k}0", x - 0.55, y, 0.0, 90.0)
        add("SM_Morin_Sedia", f"Sedia_Fiume_{k}1", x + 0.55, y, 0.0, -90.0)
    # --- Viale Garibaldi: alberi (tree_row OSM prolungati verso la piazza [S]), moto e scooter (parcheggio moto OSM (-20;-1,6)),
    #     monopattini sul marciapiede nord, fittoni allo sbocco
    for k, x in enumerate((-27.0, -35.0, -43.0)):
        add(("SM_Albero_LatifogliaA", "SM_Albero_LatifogliaB")[k % 2], f"Albero_VialeN_{k}", x, -6.6 + 0.04 * (x + 27), 0.0, 37.0 * k,
            scala=0.7, nota="tree_row OSM prolungata [S]")
    for k, x in enumerate((-31.0, -39.0)):
        add(("SM_Albero_LatifogliaB", "SM_Albero_LatifogliaA")[k % 2], f"Albero_VialeS_{k}", x, -14.6, 0.0, 70.0 + 41.0 * k,
            scala=0.7, nota="tree_row OSM prolungata [S]")
    veic = ["SM_Garibaldi_Scooter", "SM_Garibaldi_Moto", "SM_Garibaldi_Scooter", "SM_Garibaldi_Scooter", "SM_Garibaldi_Moto",
            "SM_Garibaldi_Scooter"]
    for k, a in enumerate(veic):
        x = -17.6 - k * 1.0
        add(a, f"{a.split('_')[-1]}_{k}", x, -1.6 - 0.055 * (x + 17.6), 0.0, 90.0 + (8 if k % 2 else -6), nota="parcheggio moto OSM way 1422500092")
    for k in range(4):
        add("SM_Garibaldi_Monopattino", f"Monopattino_{k}", -18.5 - k * 0.6, 11.6, 0.0, 87.0 + (k % 2) * 6, nota="[F foto 3; S]")
    for k, y in enumerate((-9.5, -7.8, -6.1, 3.0, 4.7, 6.4)):
        add("SM_Garibaldi_Fittone", f"Fittone_{k}", -15.0, y, 0.0, 0.0, nota="[F foto 3; posizioni S]")
    return rows


def write_csv(path=None):
    path = path or PROJ + "/exports/piazza_garibaldi/garibaldi_arredi.csv"
    rows = placements()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["asset", "nome", "x_m", "y_m", "z_m", "yaw_deg", "scala", "ue_x", "ue_y", "ue_z", "ue_yaw", "nota"])
        for r in rows:
            w.writerow([r["asset"], r["nome"], r["x"], r["y"], r["z"], r["yaw"], r["scala"],
                        round(r["x"] * 100, 1), round(-r["y"] * 100, 1), round(r["z"] * 100, 1), round(-r["yaw"], 2), r["nota"]])
    return path, len(rows)


def place_preview():
    """Istanze di anteprima (dati mesh condivisi) nella collezione GARIBALDI_Anteprima: solo per i render, non si esportano."""
    c = gf._coll("GARIBALDI_Anteprima")
    for o in list(c.objects):
        bpy.data.objects.remove(o)
    miss = set()
    for r in placements():
        src = bpy.data.objects.get(r["asset"])
        if src is None:
            miss.add(r["asset"])
            continue
        o = bpy.data.objects.new("PV_" + r["nome"], src.data)
        c.objects.link(o)
        o.location = (r["x"], r["y"], r["z"])
        o.rotation_euler = (0, 0, math.radians(r["yaw"]))
        o.scale = (r["scala"],) * 3
    return sorted(miss)
