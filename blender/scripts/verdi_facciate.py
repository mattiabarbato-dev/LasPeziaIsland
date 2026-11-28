"""verdi_facciate.py — facciate della Piazza Verdi (A-G, I, L-O; tranche 1, 2026-11-28), LOD0/1/2 e UCX.

Riusa il generatore di Piazza Garibaldi (garibaldi_facciate: Builder, Chain, build_house, atlante M_Garibaldi_Dettagli e intonaci) con
due estensioni locali e reversibili: un colore di muro che e' gia' un nome di materiale ("M_...") e un tipo di cornice/rifinitura
"M_..." (box nel materiale indicato, UV mondo). Le quote vengono dall'NC5 (verdi_dati.NC5): gronda reale, piede reale (zoccolo dove il
piede e' sopra la piazza). Stili e tinte dalle foto libere (scheda §4; [S] dove il fronte non e' fotografato).

Ogni fronte e' un asset SM_Verdi_Facciata_<Lettera> con origine (0,0,0) della terna locale (in UEFN si posa tutto nel punto T, yaw 0).

    import verdi_facciate as vf; importlib.reload(vf)
    vf.build_all()            # LOD0/1/2 + UCX nella collezione VERDI_Facciate
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import verdi_dati as vd

COLL = "VERDI_Facciate"

# ---------------------------------------------------------------------------------------------------------------
# estensioni del generatore Garibaldi (idempotenti)
# ---------------------------------------------------------------------------------------------------------------
if not hasattr(gf, "_orig_trim"):
    gf._orig_trim = gf.trim
    gf._orig_wall_mat = gf.wall_mat
if not hasattr(gf, "_orig_pt_mat"):
    gf._orig_pt_mat = gf.pt_mat


def _wall_mat(st):
    c = st["col"]
    return c if c.startswith("M_") else f"M_Garibaldi_Intonaco_{c}"


def _pt_mat(st):
    """tranche 2: st["pt_col"] = materiale del piano terra diverso dai piani alti (L: basamento rosso-salmone)."""
    c = st.get("pt_col")
    if c:
        return c if c.startswith("M_") else f"M_Garibaldi_Intonaco_{c}"
    return gf._orig_pt_mat(st)


gf.pt_mat = _pt_mat


def _trim(B, e, s0, s1, d0, d1, z0, z1, st, faces=("f", "t", "b", "l", "r"), s_off=0.0, kind=None):
    k = kind or (st["trim"] if st else None)
    if k and k.startswith("M_"):
        gf.box_local(B, e, s0, s1, d0, d1, z0, z1, k, faces=faces, s_off=s_off)
    else:
        gf._orig_trim(B, e, s0, s1, d0, d1, z0, z1, st, faces=faces, s_off=s_off, kind=kind)


gf.trim = _trim
gf.wall_mat = _wall_mat

OCRA = "M_Garibaldi_Intonaco_Ocra"
S = gf.S


def _H(letter, extra=0.62):
    """Quota della sommita' del cornicione rispetto al piede della casa: gronda NC5 + cornicione."""
    return vd.gronda_z(letter) - vd.base_dz(letter) + extra


# ---------------------------------------------------------------------------------------------------------------
# stili [F foto libere, S dove indicato]
# ---------------------------------------------------------------------------------------------------------------
STYLES = {
    # CORREZIONE della scheda §4 (2026-11-28, blender-artist): in C4 la camera guarda verso SW (az 206) dal lato NW (Y +10): la
    # corsia bus, la canaletta e il marciapiede con i negozi sono a DESTRA, quindi la sinistra e' il lato SE. Il rosso-salmone con
    # cantonali ocra sta su A/C (lato SE, PT + 5, come i 6 ordini di finestre della foto) e il Liberty grigio-bianco alto su F/G (lato NW,
    # G = 30,3 m, PT + 7). La scheda li aveva invertiti (destra/sinistra). [F C4; F1/F2 coerenti se guardano verso NE]
    # A: rosso-salmone, cantonali e fasce giallo ocra, persiane verdi, balconi a balaustrini bianchi [F C4 sinistra]
    "A": S(col="M_Verdi_Intonaco_Salmone", H=_H("A"), PT=5.0, nf=5, bay=3.3, shutter="Verde", frame=OCRA, trim=OCRA,
           balc={1: "balaustra_c", 2: "balaustra_c", 3: "ferro_c"}, pt="rett", pt_base="zoccolo",
           pt_cells=("vetrina", "portoncino", "vetrina"), cantonali=OCRA, cornice="plaster", seed=201),
    # B: corpo basso a un piano fra A e C [S]
    "B": S(col="Grigio", H=_H("B"), PT=4.5, nf=0, fh=1.0, bay=2.8, pt="rett", pt_w=2.2, pt_h=3.0,
           pt_cells=("serranda", "portoncino"), marcapiani=False, seed=202),
    # C: rosso piu' carico con cornici e cantonali ocra, balconi a balaustrini al 1° piano [F C4 sinistra, in primo piano]
    "C": S(col="M_Verdi_Intonaco_Rosso", H=_H("C"), PT=5.0, nf=5, bay=3.3, shutter="Verde", frame=OCRA, trim=OCRA,
           balc={1: "balaustra_c", 2: "ferro_c", 3: "ferro_c", 4: "ferro_c"}, pt="rett", pt_base="zoccolo",
           pt_cells=("vetrina", "vetrina", "portoncino"), cantonali=OCRA, seed=203),
    # D: CORRETTO (tranche 2, U12, U13, U16): intonaco crema-avorio chiaro, finestre con cornici in stucco e timpani al 1° piano,
    #    piano terra a bugnato, persiane marroni, tetto a padiglione in coppi
    "D": S(col="Avorio", H=_H("D"), PT=5.0, nf=5, bay=3.4, shutter="Marrone", frame="stucco", trim="stucco",
           ped={1: "tri", 2: "cap"}, balc={1: "ferro_c", 2: "ferro_c", 3: "ferro_c"}, pt="rett", pt_base="Bugnato_Crema",
           pt_cells=("vetrina", "vetrina", "portoncino", "serranda"), cantonali="stucco", seed=204),
    # E: Liberty bianco-avorio riccamente decorato, balconi su mensole a ogni piano [F U7, U12, U14, C3].
    #    CORRETTO (tranche 2): niente mansarda ne' torrette (erano di G), tetto a padiglione in coppi (U16)
    "E": S(col="Bianco", H=_H("E"), PT=5.0, nf=5, bay=3.3, shutter="Marrone", frame="stucco", trim="stucco",
           ped={1: "curve", 3: "cap"}, balc={1: "balaustra_c", 2: "ferro_c", 3: "ferro_c", 4: "ferro_c"},
           pt="arco", pt_base="Bugnato_Crema", pt_w=2.3, pt_h=4.3,
           pt_cells=("arco_vetrina", "arco_vetrina", "arco_portone"), cantonali="stucco", glass=0.3, open=0.25, seed=205),
    # F: Liberty bianco-grigio molto ornato, balconi in pietra su mensole, piano terra ad archi [F C4 destra, in fondo]
    "F": S(col="Bianco", H=_H("F"), PT=5.0, nf=6, bay=3.2, shutter="Grigia", frame="stucco", trim="pietra",
           ped={1: "curve", 2: "cap", 3: "cap"}, balc={1: "balaustra_c", 2: "ferro", 3: "ferro_c", 4: "ferro_c", 5: "ferro_c"},
           pt="arco", pt_base="Bugnato_Grigio", pt_w=2.2, pt_h=4.2, pt_cells=("arco_vetrina", "arco_portone", "arco_vetrina"),
           cantonali="pietra", glass=0.35, open=0.2, seed=206),
    # G: il piu' alto (30,3 m in gronda), Liberty grigio-bianco con balconi a ogni piano nelle campate centrali, negozi con tende
    #    bianche al piano terra [F C4 destra]. CORRETTO (tranche 2, C1, U13): mansarda in ardesia ad abbaini e due torrette d'angolo
    #    a padiglione (una sull'angolo con Via del Torretto, una all'altro capo del fronte, verso F)
    "G": S(col="Grigio", H=_H("G"), PT=5.0, nf=7, bay=3.2, shutter="Marrone", frame="stucco", trim="pietra",
           ped={1: "tri", 2: "cap", 4: "cap"}, balc={1: "balaustra_c", 2: "ferro_c", 3: "ferro_c", 4: "ferro_c", 5: "ferro_c", 6: "ferro_c"},
           pt="arco", pt_base="Bugnato_Grigio", pt_w=2.2, pt_h=4.2, pt_cells=("arco_vetrina", "arco_vetrina", "arco_portone"),
           cantonali="pietra", glass=0.35, open=0.2, seed=207, mansarda=True, torrette=(("s", 2.9), ("v", 1))),
    # I: Palazzo degli Studi "Umberto I": bugnato liscio su tutta la facciata, finestre alte con timpani e cornici, cornicione a mensole
    #    molto aggettante [F C3, C18, C19]; PT + 3 piani alti [V OSM 4 piani]. CORRETTO (tranche 2, U8, U15): tinta beige-sabbia calda;
    #    ingresso principale al centro del fronte sulla piazza con portale e scalinata di 6 gradini (vedi _portale_I)
    "I": S(col="M_Verdi_BugnatoLiscio_Sabbia", H=_H("I"), PT=6.4, nf=3, bay=4.0, win_w=1.5, win_h=3.0, sill=1.0, shutter="Grigia",
           glass=1.0, open=0.0, frame="pietra", trim="pietra", ped={1: "alt", 2: "cap", 3: "cap"}, balc={}, pt="rett",
           pt_base="zoccolo", pt_w=1.6, pt_h=3.6, pt_cells=("vetrina", "vetrina", "vetrina", "portoncino"), cantonali="pietra",
           cornice="pietra", seed=208, pt_big=((1, 26.1, 2.8, 4.7),), portale=(1, 26.1)),
    # L: testata SW lato NW. CORRETTO (tranche 2, U5, U13): piani alti crema-rosati con balconi a balaustrini, basamento rosso-salmone
    #    ad archi con un GRANDE ARCO sul fronte verso la piazza, vicino all'angolo con Via Chiodo; niente mansarda. La scheda §4 lo
    #    attribuisce a L con un dubbio (risvolto di F?): in U13 l'arco e' sulla casa di testata oltre Via Tommaseo, a destra dell'asse.
    "L": S(col="M_Verdi_Intonaco_CremaRosa", pt_col="M_Verdi_Intonaco_Salmone", H=_H("L"), PT=6.0, nf=5, bay=3.3, shutter="Verde",
           frame="stucco", trim="stucco", balc={1: "balaustra_c", 2: "balaustra_c", 3: "ferro_c", 4: "ferro_c"}, pt="arco",
           pt_base="zoccolo", pt_w=2.0, pt_h=3.8, pt_cells=("arco_vetrina", "arco_vetrina", "arco_portone"), cantonali="stucco",
           seed=209, pt_big=((1, 4.4, 4.2, 5.4),)),
    # M: testata SW lato mare, PT + 7, Liberty giallo-ocra con balconi; CORRETTO (tranche 2, U13, C1): mansarda in ardesia ad abbaini
    "M": S(col="Giallo", H=_H("M"), PT=5.0, nf=7, bay=3.3, shutter="Verde", frame="stucco", trim="stucco",
           balc={1: "ferro_c", 2: "ferro_c", 3: "ferro_c", 5: "ferro_c"}, pt="arco", pt_base="Bugnato_Grigio", pt_w=2.6, pt_h=4.4,
           pt_cells=("arco_vetrina", "arco_portone", "arco_vetrina"), cantonali="stucco", seed=210, mansarda=True),
    # N: Palazzo del Governo (F. Oliva 1928): grigio chiaro, bugnato liscio, portico a grandi archi, attico [F C15-C17]
    "N": S(col="M_Verdi_BugnatoLiscio_Grigio", H=_H("N"), PT=7.6, nf=3, bay=4.1, win_w=1.4, win_h=2.6, shutter="Grigia",
           glass=0.5, open=0.0, frame="pietra", trim="pietra", ped={1: "curve"}, balc={1: "balaustra_c"}, pt="arco",
           pt_base="Bugnato_Grigio", pt_w=3.0, pt_h=6.8, pt_cells=("arco_vetrina", "arco_portone", "arco_vetrina"),
           cantonali="pietra", attic=3.0, cornice="pietra", seed=211),
    # O: testata NE lato collina, rosso-arancio [F C1 sfondo, S]
    "O": S(col="Arancio", H=_H("O"), PT=5.0, nf=5, bay=3.3, shutter="Verde", frame="stucco", trim="stucco",
           balc={1: "ferro_c", 2: "ferro_c", 3: "ferro_c"}, pt="rett", pt_cells=("vetrina", "serranda", "vetrina", "portoncino"),
           cantonali="stucco", seed=212),
}

# insegne (scheda §11: nomi-parodia; niente BAR, alcol, tabacco). s = ascissa sulla catena (m)
SIGNS = {
    "E": [dict(s=31.6, w=6.0, kind="tenda", col="tenda_verde", text="CAFFÈ TONDELLI", tcol="lett_bianca", p=3.0),
          dict(s=36.2, w=0.9, kind="bandiera", col="insegna_bianca", text="CAFFÈ", tcol="lett_rossa", z=5.8),
          dict(s=41.6, w=4.4, kind="tenda", col="tenda_crema", text="GELATERIA ARCHI E CONI", tcol="lett_rossa", p=2.4),
          dict(s=70.2, w=3.0, kind="tenda", col="tenda_rossa", text="PASTICCERIA", tcol="lett_bianca", p=2.2),
          dict(s=74.4, w=4.8, kind="tenda", col="tenda_rossa", text="PASTICCERIA BIGNÈ DI BUREN", tcol="lett_bianca", p=2.2),
          dict(s=82.4, w=3.0, kind="tenda", col="tenda_rossa", text="PASTICCERIA", tcol="lett_bianca", p=2.2)],
    "A": [dict(s=18.6, w=5.6, kind="pannello", col="insegna_verde", text="BANCA DEL SALVADANAIO", tcol="lett_bianca"),
          dict(s=6.0, w=4.2, kind="pannello", col="insegna_bianca", text="ELEGANZA IN PIAZZA", tcol="lett_nera")],
    "F": [dict(s=31.0, w=5.4, kind="pannello", col="insegna_bianca", text="LA FARFALLA DI PIAZZA VERDI", tcol="lett_blu")],
    "C": [dict(s=30.7, w=3.6, kind="tenda", col="tenda_rossa", text="CASALONI PUNTO TIEPIDO", tcol="lett_bianca", p=2.0)],
    "G": [dict(s=4.0, w=3.0, kind="tenda", col="tenda_bianca", text="", tcol="lett_nera", p=2.6),
          dict(s=7.4, w=3.0, kind="tenda", col="tenda_bianca", text="", tcol="lett_nera", p=2.6),
          dict(s=14.4, w=5.0, kind="pannello", col="insegna_blu", text="SCUOLA GUIDA FRIZIONE LIGURE", tcol="lett_bianca"),
          dict(s=21.0, w=3.0, kind="tenda", col="tenda_bianca", text="", tcol="lett_nera", p=2.6)],
    "L": [dict(s=23.0, w=5.0, kind="pannello", col="insegna_bianca", text="ASSICURAZIONI PARTICOLARI", tcol="lett_blu")],
    "O": [dict(s=42.6, w=4.0, kind="tenda", col="tenda_bianca", text="MALIE DA FORNO", tcol="insegna_bordeaux", p=2.2)],
    "N": [dict(s=44.0, w=6.0, kind="pannello", col="pietra", text="PROVINCIA", tcol="lett_nera")],
}


# ---------------------------------------------------------------------------------------------------------------
# aggiunte: mansarda in ardesia con abbaini, torrette d'angolo con tetto a padiglione, zoccolo
# ---------------------------------------------------------------------------------------------------------------
def _mansarda(B, chain, st, lod, h=3.2, back=1.6):
    """Falda ripida in ardesia (tassello pietra_scura) sopra il cornicione, con abbaini ogni 2 campate (LOD0/1)."""
    z0 = st["H"]
    up = Vector((0, 0, 1))
    for i in range(len(chain.p) - 1):
        e = chain.edge(i)
        a, t, n, L = e
        ma, mb = chain.miter(i), chain.miter(i + 1)
        pa, pb = chain.p[i], chain.p[i + 1]
        q = [pa - ma * 0.3 + up * z0, pb - mb * 0.3 + up * z0, pb - mb * (0.3 + back) + up * (z0 + h),
             pa - ma * (0.3 + back) + up * (z0 + h)]
        B.face(q, gf.sw_uvs("pietra_scura", 4), "M_Garibaldi_Dettagli", want=n + up * 0.4)
        # copertura piana dietro (chiude la vista dall'alto della mansarda)
        q2 = [q[3], q[2], pb - mb * (0.3 + back + 5.0) + up * (z0 + h), pa - ma * (0.3 + back + 5.0) + up * (z0 + h)]
        B.face(q2, gf.sw_uvs("lamiera", 4), "M_Garibaldi_Dettagli", want=up)
        if lod >= 2 or L < 6:
            continue
        nb = max(1, int(L / (st["bay"] * 2)))
        for k in range(nb):
            sc = L * (k + 0.5) / nb
            if sc < 2.0 or sc > L - 2.0:
                continue
            w, hh, dd = 1.3, 2.0, 1.1
            x0, x1 = sc - w / 2, sc + w / 2
            zb = z0 + 0.35
            # fronte dell'abbaino (finestra dell'atlante) e fianchi/tettuccio in ardesia
            reg = gf.gt.R_WIN["Vetro_Legno"]
            fq = [gf.P(e, x0, -0.2, zb), gf.P(e, x1, -0.2, zb), gf.P(e, x1, -0.2, zb + hh), gf.P(e, x0, -0.2, zb + hh)]
            B.face(fq, [gf.reg_uv(reg, 0, 0), gf.reg_uv(reg, 1, 0), gf.reg_uv(reg, 1, 1), gf.reg_uv(reg, 0, 1)],
                   "M_Garibaldi_Dettagli", want=n)
            gf.box_local(B, e, x0 - 0.15, x1 + 0.15, -0.2 - dd, -0.05, zb + hh, zb + hh + 0.25, None,
                         faces=("f", "t", "l", "r"), swatch="stucco")
            for xs, side in ((x0, -t), (x1, t)):
                sq = [gf.P(e, xs, -0.2, zb), gf.P(e, xs, -0.2 - dd, zb + 0.6), gf.P(e, xs, -0.2 - dd, zb + hh), gf.P(e, xs, -0.2, zb + hh)]
                B.face(sq, gf.sw_uvs("pietra_scura", 4), "M_Garibaldi_Dettagli", want=side)


def _torretta(B, c, size, z0, hblock, hroof, st, lod):
    """Torretta d'angolo: un piano in piu' (muro come la facciata, finestre) e tetto a padiglione in ardesia con lucernario [F C1, C3]."""
    s = size / 2
    corners = [Vector((c.x - s, c.y - s, 0)), Vector((c.x + s, c.y - s, 0)), Vector((c.x + s, c.y + s, 0)), Vector((c.x - s, c.y + s, 0))]
    ch = gf.Chain([(p.x, p.y) for p in corners + [corners[0]]])
    up = Vector((0, 0, 1))
    wm = _wall_mat(st)
    for i in range(4):
        e = ch.edge(i)
        a, t, n, L = e
        gf.quad_wall(B, e, 0.0, 0.0, L, z0, z0 + hblock, wm)
        if lod < 2:
            reg = gf.gt.R_WIN["Vetro_Legno"]
            x0, x1 = L / 2 - 0.55, L / 2 + 0.55
            za, zb = z0 + 0.6, z0 + hblock - 0.5
            B.face([gf.P(e, x0, 0.02, za), gf.P(e, x1, 0.02, za), gf.P(e, x1, 0.02, zb), gf.P(e, x0, 0.02, zb)],
                   [gf.reg_uv(reg, 0, 0), gf.reg_uv(reg, 1, 0), gf.reg_uv(reg, 1, 1), gf.reg_uv(reg, 0, 1)], "M_Garibaldi_Dettagli", want=n)
            gf.box_local(B, e, -0.15, L + 0.15, 0.0, 0.25, z0 + hblock - 0.25, z0 + hblock, None, faces=("f", "b", "t"), swatch="stucco")
    apex = Vector((c.x, c.y, z0 + hblock + hroof))
    for i in range(4):
        p0 = corners[i] + (corners[i] - Vector((c.x, c.y, 0))).normalized() * 0.35 + up * (z0 + hblock)
        p1 = corners[(i + 1) % 4] + (corners[(i + 1) % 4] - Vector((c.x, c.y, 0))).normalized() * 0.35 + up * (z0 + hblock)
        mid = (p0 + p1) / 2
        B.face([p0, p1, apex], gf.sw_uvs("pietra_scura", 3), "M_Garibaldi_Dettagli",
               want=(mid - Vector((c.x, c.y, mid.z))).normalized() + up)
    if lod == 0:
        # pinnacolo / lucernario in lamiera
        gf.box_local(B, (apex, Vector((1, 0, 0)), Vector((0, -1, 0)), 1.0), -0.12, 0.12, -0.12, 0.12, 0.0, 0.9, None,
                     faces=("f", "k", "l", "r", "t"), swatch="lamiera")


def _zoccolo(B, chain, dz, lod):
    """Zoccolo in pietra dal suolo della piazza (-0,3) al piede della casa (dz > 0, lato NW)."""
    for i in range(len(chain.p) - 1):
        e = chain.edge(i)
        a, t, n, L = e
        gf.box_local(B, e, 0.0, L, 0.0, 0.08, -0.3, dz + 0.02, None, faces=("f", "t") if lod < 2 else ("f",), swatch="pietra")


def _poste_gap_wall(B, lod):
    return


# ---------------------------------------------------------------------------------------------------------------
# costruzione
# ---------------------------------------------------------------------------------------------------------------
def asset_name(letter):
    return f"SM_Verdi_Facciata_{letter}"


def build_one(letter, lod, coll=None):
    import morin_pav_kit as pk
    coll = coll or gf._coll(COLL)
    chain = gf.Chain(vd.CHAINS[letter])
    st = STYLES[letter]
    B = gf.Builder()
    hl = lod if lod < 2 else 2
    gf.build_house(B, chain, 0.0, chain.cum[-1], st, hl, signs=SIGNS.get(letter, ()), cname=letter)
    # muri di testata agli estremi: dove il vicino e' piu' basso (o non c'e') chiudo il fianco
    nb0, nb1 = vd.NEIGHBORS.get(letter, (None, None))
    top0 = STYLES[nb0]["H"] + vd.base_dz(nb0) - vd.base_dz(letter) + 1.4 if nb0 else 0.0
    top1 = STYLES[nb1]["H"] + vd.base_dz(nb1) - vd.base_dz(letter) + 1.4 if nb1 else 0.0
    gf._party_walls(B, chain, 0.0, chain.cum[-1], st, [(0.0, top0, -1), (chain.cum[-1], top1, 1)])
    if st.get("mansarda"):
        _mansarda(B, chain, st, lod)
    if st.get("torrette"):
        # torrette d'angolo arretrate di 2,6 m: ("v", k) = sul vertice k della catena, ("s", s) = all'ascissa s (inizio/fine di un fronte)
        specs = st["torrette"] if isinstance(st["torrette"], (tuple, list)) else (("v", 1), ("v", 2))
        for kind, val in specs:
            if kind == "v":
                c = chain.p[val] - chain.miter(val) * 2.6
            else:
                i = max(j for j in range(len(chain.p) - 1) if chain.cum[j] <= val + 1e-6)
                c = gf.P(chain.edge(i), val - chain.cum[i], -2.6, 0.0)
            _torretta(B, Vector((c.x, c.y, 0.0)), 5.0, st["H"], 3.4, 3.6, st, lod)
    if st.get("portale"):
        _portale(B, chain, st, lod)
    dz = vd.base_dz(letter)
    if dz > 1e-3:
        bmesh.ops.translate(B.bm, verts=B.bm.verts[:], vec=(0, 0, dz))
    if dz > 1e-3 or lod == 0:
        _zoccolo(B, chain, dz, lod)
    if st.get("portale"):
        _scalinata(B, chain, st, dz, lod)
    name = asset_name(letter) + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        for k in range(30):
            u = bpy.data.objects.get(f"UCX_{name}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        boxes = []
        for b in gf.ucx_boxes(chain, 0.0, chain.cum[-1], st):
            boxes.append((b[0], b[1], b[2], b[3], -0.3, b[5] + dz, b[6]))
        pk._ucx(name, boxes, coll)
        if st.get("portale"):
            # scalinata: un convesso a cuneo (si sale camminando, niente gradini che incastrano)
            ei, sc = st["portale"]
            e = chain.edge(ei)
            w2, dep = SCAL_W / 2, SCAL_N * SCAL_D
            pts = [gf.P(e, sc + sx, dd, zz) for sx in (-w2, w2) for (dd, zz) in ((0.0, dz), (dep, 0.0), (0.0, -0.3), (dep, -0.3))]
            pk._ucx_hull(name, len(boxes), [tuple(p) for p in pts], coll)
    return o


# Palazzo degli Studi (I): ingresso principale sulla piazza [F U8, U15]
SCAL_N, SCAL_D, SCAL_W = 6, 0.34, 9.0     # 6 gradini [F U8: 5-6], pedata 0,34 [S], larghezza 9 m [S]


def _portale(B, chain, st, lod):
    """Portale in pietra attorno al vano grande (pt_big): due paraste bugnate, trabeazione e cimasa [F U15]."""
    ei, sc = st["portale"]
    e = chain.edge(ei)
    w = st["pt_big"][0][2]
    h = st["pt_big"][0][3]
    x0, x1 = sc - w / 2, sc + w / 2
    pw = 0.75
    faces = ("f", "l", "r", "t") if lod < 2 else ("f",)
    for (a, b) in ((x0 - pw, x0), (x1, x1 + pw)):
        gf.box_local(B, e, a, b, 0.0, 0.22, 0.0, h + 0.3, None, faces=faces, swatch="pietra")
        if lod == 0:
            for k in range(1, 6):        # bugne delle paraste
                zk = k * (h + 0.3) / 6
                gf.box_local(B, e, a + 0.04, b - 0.04, 0.22, 0.26, zk - 0.05, zk + 0.05, None, faces=("f", "t", "b"), swatch="pietra_scura")
    gf.box_local(B, e, x0 - pw - 0.2, x1 + pw + 0.2, 0.0, 0.32, h + 0.3, h + 0.95, None, faces=("f", "l", "r", "t", "b") if lod < 2 else ("f",),
                 swatch="pietra")
    gf.box_local(B, e, x0 - pw - 0.35, x1 + pw + 0.35, 0.0, 0.42, h + 0.95, h + 1.15, None,
                 faces=("f", "l", "r", "t", "b") if lod < 2 else ("f",), swatch="pietra")


def _scalinata(B, chain, st, dz, lod):
    """Scalinata d'ingresso dalla piazza (Z 0) al piano del palazzo (Z dz = piede NC5 0,91): SCAL_N gradini in travertino."""
    ei, sc = st["portale"]
    e = chain.edge(ei)
    w2 = SCAL_W / 2
    rise = dz / SCAL_N
    for k in range(SCAL_N):
        z1 = rise * (k + 1)
        d1 = (SCAL_N - k) * SCAL_D
        faces = ("f", "t", "l", "r") if lod < 2 else ("f", "t")
        gf.box_local(B, e, sc - w2, sc + w2, 0.0, d1, z1 - rise, z1, "M_Verdi_Travertino", faces=faces)


def build_all(lods=(0, 1, 2), only=None):
    coll = gf._coll(COLL)
    res = {}
    for letter in STYLES:
        if only and letter not in only:
            continue
        for lod in lods:
            o = build_one(letter, lod, coll)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    return res
