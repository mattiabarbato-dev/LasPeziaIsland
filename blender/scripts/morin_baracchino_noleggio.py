"""morin_baracchino_noleggio.py — baracchino del noleggio veicoli di Gino (2026-11-28 sera) + correzioni _v2 del baracchino di Gianni.

Scheda: ref/baracchino.md §8 (richiesta dell'utente) e §9 (realizzazione). Elemento INVENTATO, stessa famiglia del baracchino di Gianni
(morin_baracchino.py: stessa geometria del casotto, stesse procedure), ma riconoscibile: tinta bianco-VERDE, insegna
"ER NOLEGGIO DE GINO", lavagna "NOLEGGIO IN PILA: MOTOSCAFO 80 · SURF 20 · MOTO DA CROSS 40", a TERRA nella fascia palme (non su un pontone).
Texture procedurali (font di Windows: Segoe Print Bold per l'insegna, Ink Free per il gesso). Nessun marchio.

Posizione (scelta motivata in ref/baracchino.md §9): fascia palme, varco fra le aiuole F1_01 (X 18,6-22,2) e F1_02 (X 26,6-30,2), unico varco
libero fra X 18 e 70 m (gli altri hanno panchine, lampioni, gazebo, rastrelliera). Casotto centrato in (24,4; 92,95), banco verso il mare (-Y).

Correzioni del baracchino di Gianni (nomi nuovi, per importarli senza sovrascrivere gli asset gia' in UEFN):
  SM_Morin_Passerella_v2  stessa mesh; UCX della rampa fino al piano del pontone (Z -0,30 assoluto = -0,30 locale con posa a Z 0)
  SM_Morin_Pontone_v2     stessa mesh; + 2 UCX a gradini (0,35 m) davanti alla scaletta di risalita (lato ovest)

Esegui dentro blender/arte_baracchino.blend:
    import morin_baracchino_noleggio as mn; importlib.reload(mn)
    mn.make_textures(); mn.build_materials(); rep = mn.build_all(); mn.write_csv(); mn.build_context(); mn.export_all()
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import morin_atlas_v2 as av
import morin_baracchino as mb
import morin_imbarco as mi
import morin_pav_kit as pk

PROJ = pk.PROJ
TEXDIR = mb.TEXDIR
KIT = "BAR_Noleggio_Kit"
CTX = "BAR_Contesto"
EXPDIR = "//../exports/baracchino"

NOME_1, NOME_2 = "ER NOLEGGIO", "DE GINO"
LISTINO = [("MOTOSCAFO", "80"), ("SURF", "20"), ("MOTO DA CROSS", "40")]
VERDE = (0.16, 0.47, 0.30)        # verde del noleggio (Gianni: azzurro 0,20/0,45/0,68)

# --- posa (coordinate Blender, m) -------------------------------------------------------------------------------------
Z_SUOLO = 0.15                    # fascia palme (V5_Fascia_00/01, ray cast)
CENTRO = (24.4, 92.95)            # casotto: X 23,0-25,8, Y 92,0-93,9; tetto X 22,85-25,95; banco verso -Y
ROT = 180.0                       # il casotto di mb ha il banco verso +Y: ruotato di 180 gradi

MAT_A, MAT_T = "M_Morin_BaracchinoNoleggio", "M_Morin_BaracchinoNoleggio_Tavole"
MATS = [(MAT_A, "atlas", 0), (MAT_T, "world", mb.TILE_T), (mb.MAT_W, "world", 2.0)]

ATL = av.Atlas("T_Morin_BaracchinoNoleggio", 2048, 128)
CELLS = dict(mb.CELLS)
CELLS["AZZURRO"] = (VERDE, 0.05, 0.58, 0.0)
CELLS["AZZURRO_T"] = ((0.15, 0.46, 0.29), 0.04, 0.85, 0.0)
for _i, _k in enumerate(CELLS):
    ATL.add(_k, _i % 16, _i // 16)
ATL.add("INSEGNA", 0, 2, 10, 3)
ATL.add("LAVAGNA", 10, 2, 3, 4)
ATL.add("AZZURRO_S", 13, 2, 3, 2)     # qui: VERDE scrostato (stesso nome di cella: la geometria di mb non cambia)
ATL.add("BIANCO_SC", 13, 4, 3, 2)
ATL.add("TENDA", 0, 5, 6, 3)
ATL.add("CASSETTA", 6, 5, 3, 1)
ATL.add("LEGNO_PONT", 6, 6, 4, 2)
ATL.add("RETE", 10, 6, 3, 3)
ATL.add("SCAFFALE", 0, 8, 6, 5)
# celle nuove dei prop (riga 1, colonne libere 8-15, e un pannello dipinto)
EXTRA = {"CASCO": ((0.70, 0.07, 0.06), 0.03, 0.22, 0.0), "VISIERA": ((0.05, 0.06, 0.07), 0.02, 0.08, 0.0),
         "IMBOTTITURA": ((0.08, 0.08, 0.08), 0.05, 0.95, 0.0), "SURF": ((0.93, 0.92, 0.86), 0.03, 0.30, 0.0),
         "SURF_VERDE": ((0.12, 0.50, 0.34), 0.03, 0.30, 0.0), "TANICA": ((0.72, 0.12, 0.08), 0.06, 0.55, 0.0),
         "CHIAVE": ((0.70, 0.62, 0.40), 0.10, 0.35, 0.9), "TARGHETTA": ((0.95, 0.80, 0.20), 0.05, 0.60, 0.0)}
for _i, _k in enumerate(EXTRA):
    ATL.add(_k, 8 + _i, 1)
ATL.add("PANNELLO_CHIAVI", 6, 9, 3, 2)   # 0,60 x 0,40 m


# =================================================================================================================
# texture
# =================================================================================================================
def p_insegna(W, H):
    """Tavola dipinta a mano: fondo bianco sporco, cornice verde, lettere verde scuro con ombra rossa, una tavola da surf e un'elica."""
    cv = mb._cv(W, H, 0, 2.4, 0, 0.7, (0.90, 0.88, 0.80), 0.7)
    for k in range(6):
        cv.rect(0, 0.115 * k - 0.004, 2.4, 0.115 * k + 0.004, (0.55, 0.52, 0.46), dh=-0.25)
    for (x0, y0, x1, y1) in ((0, 0, 2.4, 0.05), (0, 0.65, 2.4, 0.7), (0, 0, 0.05, 0.7), (2.35, 0, 2.4, 0.7)):
        cv.rect(x0, y0, x1, y1, VERDE)
    # tavola da surf a sinistra, elica a tre pale a destra (disegni semplici, niente marchi)
    cv.ellipse(0.20, 0.35, 0.045, 0.17, VERDE, rot=0.35)
    cv.line([(0.15, 0.22), (0.25, 0.48)], 0.008, (0.95, 0.95, 0.9))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        cv.ellipse(2.20 + 0.06 * math.cos(a), 0.35 + 0.06 * math.sin(a), 0.07, 0.03, VERDE, rot=a)
    cv.circle(2.20, 0.35, 0.025, (0.40, 0.30, 0.20))
    mb._peel(cv, 162, 0.06, cells=24)
    sh = (0.70, 0.14, 0.10)
    ink = (0.05, 0.28, 0.16)
    cv.text(NOME_1, 0.30, 0.37, 2.10, 0.67, sh, font=mb.F_INSEGNA, base=0.20)
    cv.text(NOME_1, 0.285, 0.385, 2.085, 0.685, ink, font=mb.F_INSEGNA, base=0.20)
    cv.text(NOME_2, 0.55, 0.06, 1.85, 0.36, sh, font=mb.F_INSEGNA, base=0.20)
    cv.text(NOME_2, 0.535, 0.075, 1.835, 0.375, ink, font=mb.F_INSEGNA, base=0.20)
    cv.grime(161, 0.08, 0.10)
    return cv.out(W, H)


def p_lavagna(W, H):
    """Lavagna d'ardesia: "NOLEGGIO IN PILA" e i tre prezzi (MOTOSCAFO 80 · SURF 20 · MOTO DA CROSS 40) a gesso, firma di Gino."""
    cv = mb._cv(W, H, 0, 0.85, 0, 1.15, (0.10, 0.12, 0.11), 0.9)
    smear = av.noise(cv.H, cv.W, 8, 171)
    cv.rgb = np.clip(cv.rgb + 0.05 * np.clip(smear, 0, None)[..., None], 0, 1)
    for (x0, y0, x1, y1) in ((0, 0, 0.85, 0.045), (0, 1.105, 0.85, 1.15), (0, 0, 0.045, 1.15), (0.805, 0, 0.85, 1.15)):
        cv.rect(x0, y0, x1, y1, (0.36, 0.26, 0.17), rough=0.8, dh=0.2)
    chalk = (0.88, 0.88, 0.84)
    cv.text("NOLEGGIO", 0.08, 0.97, 0.77, 1.08, chalk, font=mb.F_GESSO, base=0.2)
    cv.text("IN PILA", 0.16, 0.86, 0.69, 0.96, chalk, font=mb.F_GESSO, base=0.2)
    cv.line([(0.12, 0.845), (0.73, 0.84)], 0.006, chalk)
    y = 0.68
    for nome, prezzo in LISTINO:
        cv.text(nome, 0.07, y, 0.60, y + 0.12, chalk, align="LEFT", font=mb.F_GESSO, base=0.2)
        cv.text(prezzo, 0.62, y, 0.79, y + 0.12, chalk, align="RIGHT", font=mb.F_GESSO, base=0.2)
        y -= 0.17
    cv.text("Gino", 0.40, 0.06, 0.78, 0.16, (0.60, 0.85, 0.60), align="RIGHT", font=mb.F_GESSO, base=0.2)
    return cv.out(W, H)


def p_tenda(W, H):
    cv = mb._cv(W, H, 0, 2.9, 0, 1.25, (0.90, 0.89, 0.84), 0.85)
    for k in range(15):
        if k % 2:
            cv.rect(0.2 * k - 0.05, 0, 0.2 * k + 0.15, 1.25, (0.15, 0.46, 0.29))
    f = av.fine(cv.H, cv.W, 181, 0.6)
    weave = 0.5 + 0.5 * np.sin(cv.X * 2 * math.pi * 180) * np.sin(cv.Y * 2 * math.pi * 180)
    cv.rgb = np.clip(cv.rgb * (1 + 0.03 * f + 0.03 * weave)[..., None], 0, 1)
    cv.h = cv.h + 0.04 * weave
    cv.grime(182, 0.10, 0.12)
    fade = np.clip((cv.Y - 0.6) / 0.65, 0, 1) * 0.12
    cv.rgb = np.clip(cv.rgb * (1 - fade[..., None]) + 0.9 * fade[..., None], 0, 1)
    return cv.out(W, H)


def p_scaffale(W, H):
    """Parete di fondo: tavole scure, mensole con caschi, taniche e mute arrotolate; pannello di ganci. Nessuna scritta."""
    cv = mb._cv(W, H, 0, 2.8, 0, 2.45, (0.20, 0.16, 0.12), 0.85)
    for k in range(20):
        cv.rect(0.14 * k - 0.003, 0, 0.14 * k + 0.003, 2.45, (0.10, 0.08, 0.06), dh=-0.2)
    rng = np.random.default_rng(191)
    for zs in (1.30, 1.75):
        cv.rect(0, zs - 0.03, 2.8, zs + 0.01, (0.32, 0.25, 0.18))
        x = 0.08
        while x < 2.6:
            kind = int(rng.integers(0, 3))
            if kind == 0:      # casco
                col = [(0.70, 0.07, 0.06), (0.90, 0.90, 0.88), (0.10, 0.10, 0.11), (0.15, 0.46, 0.29)][int(rng.integers(0, 4))]
                cv.ellipse(x + 0.13, zs + 0.13, 0.13, 0.12, col, rough=0.25)
                cv.rect(x + 0.04, zs + 0.08, x + 0.20, zs + 0.15, (0.05, 0.06, 0.07), rough=0.1)
                w = 0.28
            elif kind == 1:    # tanica
                cv.rect(x, zs + 0.01, x + 0.16, zs + 0.24, (0.72, 0.12, 0.08))
                cv.rect(x + 0.04, zs + 0.24, x + 0.08, zs + 0.28, (0.15, 0.12, 0.10))
                w = 0.18
            else:              # muta arrotolata
                cv.circle(x + 0.10, zs + 0.10, 0.09, (0.08, 0.08, 0.09))
                cv.circle(x + 0.10, zs + 0.10, 0.03, (0.15, 0.46, 0.29))
                w = 0.22
            x += w + rng.uniform(0.04, 0.12)
    for k in range(4):   # pinne e remi appoggiati in basso
        cv.line([(2.15 + 0.12 * k, 0.1), (2.22 + 0.11 * k, 1.15)], 0.035, (0.25, 0.38, 0.30))
    cv.paint(np.clip(1 - (cv.Y / 1.0), 0, 1) * 0.5, (0.05, 0.04, 0.03))
    return cv.out(W, H)


def p_pannello_chiavi(W, H):
    """Pannello di legno con 8 ganci, chiavi d'ottone e targhette gialle numerate (1-8)."""
    cv = mb._cv(W, H, 0, 0.60, 0, 0.40, (0.36, 0.26, 0.17), 0.85)
    g = av.fine(cv.H, cv.W, 201, 0.8)
    cv.rgb = np.clip(cv.rgb * (1 + 0.08 * g)[..., None], 0, 1)
    for (x0, y0, x1, y1) in ((0, 0, 0.6, 0.025), (0, 0.375, 0.6, 0.4), (0, 0, 0.025, 0.4), (0.575, 0, 0.6, 0.4)):
        cv.rect(x0, y0, x1, y1, VERDE)
    for k in range(8):
        cx = 0.075 + (k % 4) * 0.15
        cy = 0.345 - (k // 4) * 0.17
        cv.circle(cx, cy, 0.008, (0.55, 0.55, 0.55), dh=0.3)
        cv.line([(cx, cy), (cx, cy - 0.04)], 0.004, (0.70, 0.62, 0.40))
        cv.rect(cx - 0.012, cy - 0.085, cx + 0.012, cy - 0.04, (0.70, 0.62, 0.40), dh=0.2)
        cv.rect(cx - 0.035, cy - 0.135, cx + 0.035, cy - 0.085, (0.95, 0.80, 0.20))
        cv.text(str(k + 1), cx - 0.03, cy - 0.133, cx + 0.03, cy - 0.087, (0.10, 0.10, 0.10), font=mb.F_GESSO, base=0.2)
    cv.grime(202, 0.08, 0.1)
    return cv.out(W, H)


def make_tex_tavole(size=2048, seed=231):
    """Come mb.make_tex_tavole ma con zoccolo, filetto e fascia alta VERDI."""
    cv = av.Canvas(0, 2.8, 0, 2.8, size / 2.8, (0.86, 0.86, 0.82), 0.6)
    X = cv.X
    vz = (0.15, 0.46, 0.29)
    cv.rect(0, 0, 2.8, 0.80, vz)
    cv.rect(0, 0.84, 2.8, 0.88, vz)
    cv.rect(0, 2.48, 2.8, 2.8, vz)
    rng = np.random.default_rng(seed)
    for i in range(20):
        x0 = 0.14 * i
        t = 1 + rng.uniform(-0.04, 0.04)
        m = ((X >= x0) & (X < x0 + 0.14)).astype(np.float32)
        cv.rgb = cv.rgb * (1 + (t - 1) * m)[..., None]
    groove = (np.abs(((X + 0.07) % 0.14) - 0.07) > 0.066).astype(np.float32)
    cv.rgb = cv.rgb * (1 - 0.55 * groove)[..., None]
    cv.h = cv.h - 0.35 * groove
    g = mb.tp.resize(mb.tp.blur(rng.standard_normal((size // 8, size)).astype(np.float32), 0.8)[..., None], size, size)[..., 0]
    g /= g.std() + 1e-6
    cv.rgb = np.clip(cv.rgb * (1 + 0.02 * g)[..., None], 0, 1)
    cv.h = cv.h + 0.02 * g
    cv.grime(seed + 1, 0.07, 0.14)
    mb._peel(cv, seed + 2, 0.10, bottom_bias=0.6, cells=34)
    return av.save_set("T_Morin_BaracchinoNoleggio_Tavole", np.clip(cv.rgb, 0, 1), cv.h, cv.r, np.zeros_like(cv.r), TEXDIR, 5.0)


def make_textures():
    painters = {k: av.color_cell(v, 600 + i) for i, (k, v) in enumerate(CELLS.items())}
    painters.update({k: av.color_cell(v, 700 + i) for i, (k, v) in enumerate(EXTRA.items())})
    painters.update({"INSEGNA": p_insegna, "LAVAGNA": p_lavagna, "TENDA": p_tenda, "SCAFFALE": p_scaffale,
                     "CASSETTA": mb.p_cassetta, "RETE": mb.p_rete, "AZZURRO_S": mb.p_scrost(VERDE, 241, 0.22),
                     "BIANCO_SC": mb.p_scrost((0.86, 0.86, 0.82), 242, 0.18), "LEGNO_PONT": mb.p_legno_pont,
                     "PANNELLO_CHIAVI": p_pannello_chiavi})
    return {"atlas": ATL.bake(painters, TEXDIR, 4.0), "tavole": make_tex_tavole()}


def build_materials():
    t = f"{TEXDIR}/"
    for m, n in ((MAT_A, "T_Morin_BaracchinoNoleggio"), (MAT_T, "T_Morin_BaracchinoNoleggio_Tavole")):
        pk._pbr_material(m, t + n + "_D.png", t + n + "_N.png", t + n + "_ORM.png")
    mb.build_materials()


class _uso_atlante:
    """Durante il blocco with, le funzioni di mb (G(), codici di cella) usano l'atlante e i materiali del noleggio."""

    def __enter__(self):
        self.old = (mb.ATL, mb.MATS)
        mb.ATL, mb.MATS = ATL, MATS
        return self

    def __exit__(self, *a):
        mb.ATL, mb.MATS = self.old


def G():
    return av.G2(ATL, MATS)


def _sfx(lod):
    return "" if lod == 0 else f"_LOD{lod}"


# =================================================================================================================
# asset
# =================================================================================================================
def build_casotto(coll, lod=0, name="SM_Morin_BaracchinoNoleggio"):
    with _uso_atlante():
        return mb.build_baracchino(coll, lod, name)


def ucx_casotto(coll, name="SM_Morin_BaracchinoNoleggio"):
    return mb.ucx_baracchino(coll, name)


CASCO_PROF = [(0.0, 0.0), (0.135, 0.0), (0.150, 0.05), (0.150, 0.13), (0.140, 0.19), (0.115, 0.24), (0.075, 0.275), (0.0, 0.29)]


def build_casco(coll, lod=0, name="SM_Morin_Casco"):
    """Casco da moto integrale rosso lucido con visiera scura; origine alla base (appoggiato sul banco o appeso)."""
    g = G()
    n = (16, 10, 6)[lod]
    M = Matrix.Diagonal((1.0, 1.15, 1.0, 1.0))
    g.lathe(CASCO_PROF, n, "CASCO", mat=M, cap_top=True)
    # bordo inferiore (imbottitura) e visiera: fascia sul davanti (+Y), da 0,08 a 0,17 m
    if lod < 2:
        pts_a, pts_b = [], []
        for k in range(7):
            a = math.radians(-55 + 110 * k / 6)
            r = 0.153
            pts_a.append(Vector((r * math.sin(a), 1.15 * r * math.cos(a), 0.08)))
            pts_b.append(Vector((0.145 * math.sin(a), 1.15 * 0.145 * math.cos(a), 0.175)))
        for k in range(6):
            g.quad([pts_a[k], pts_a[k + 1], pts_b[k + 1], pts_b[k]], "VISIERA", out=(pts_a[k] + pts_a[k + 1]) * 0.5)
    g.box(-0.13, 0.13, -0.15, 0.15, 0.0, 0.004, "IMBOTTITURA", faces=("bot",))
    return g.finish(name + _sfx(lod), coll, smooth=40.0)


def build_tavola_surf(coll, lod=0, name="SM_Morin_TavolaSurf"):
    """Tavola da surf 2,10 x 0,54 x 0,07 m, bianca con striscia verde (stringer), deriva; distesa nel piano XY, punta verso +X,
    origine al centro del fondo. Si appoggia inclinata (rotazione in posa)."""
    g = G()
    L, Wd, T = 2.10, 0.54, 0.07
    ns = (14, 9, 6)[lod]
    xs = np.linspace(-L / 2, L / 2, ns + 1)

    def halfw(x):
        t = (x + L / 2) / L
        return Wd / 2 * max(0.05, math.sin(math.pi * min(t * 1.1, 1.0)) ** 0.6) * (1.0 if t < 0.85 else (1 - t) / 0.15 * 0.9 + 0.1)

    def thick(x):
        t = (x + L / 2) / L
        return T * (0.55 + 0.45 * math.sin(math.pi * t))

    top, bot = [], []
    for x in xs:
        w = halfw(x)
        top.append((Vector((x, -w, 0.0)), Vector((x, -w * 0.35, thick(x))), Vector((x, w * 0.35, thick(x))), Vector((x, w, 0.0))))
    for i in range(ns):
        a, b = top[i], top[i + 1]
        g.quad([a[0], b[0], b[1], a[1]], "SURF", out=(0, -1, 0.6))
        g.quad([a[1], b[1], b[2], a[2]], "SURF_VERDE" if lod < 2 else "SURF", out=(0, 0, 1))
        g.quad([a[2], b[2], b[3], a[3]], "SURF", out=(0, 1, 0.6))
        g.quad([a[0], a[3], b[3], b[0]], "SURF", out=(0, 0, -1))
    # deriva sotto la coda
    g.new_faces(lambda bm: [bm.faces.new([bm.verts.new(p) for p in pts]) for pts in (
        [(-0.95, 0.0, 0.0), (-0.75, 0.0, 0.0), (-0.92, 0.0, -0.12)], [(-0.95, 0.0, 0.0), (-0.92, 0.0, -0.12), (-0.75, 0.0, 0.0)])],
        "VISIERA")
    return g.finish(name + _sfx(lod), coll, smooth=35.0)


def build_tanica(coll, lod=0, name="SM_Morin_Tanica"):
    """Tanica da 20 l rossa (0,35 x 0,17 x 0,46 m) con maniglie e tappo; origine alla base."""
    g = G()
    lx, ly, lz = 0.175, 0.085, 0.40
    g.box(-lx, lx, -ly, ly, 0.0, lz, "TANICA", faces=("xn", "xp", "yn", "yp", "bot"))
    g.box(-lx, lx, -ly, ly, lz, lz + 0.001, "TANICA", faces=("top",))
    if lod < 2:
        for s in (-1, 1):   # nervature a X sui fianchi
            g.box(-lx + 0.03, lx - 0.03, s * ly - 0.006 * (s < 0), s * ly + 0.006 * (s > 0), 0.05, lz - 0.05, "TANICA",
                  faces=("yn" if s < 0 else "yp",))
    for x in (-0.11, -0.04, 0.03):    # tre maniglie
        g.box(x, x + 0.03, -0.02, 0.02, lz, lz + 0.06, "TANICA", faces=("xn", "xp", "yn", "yp", "top"))
    g.box(0.09, 0.15, -0.03, 0.03, lz, lz + 0.05, "IMBOTTITURA", faces=("xn", "xp", "yn", "yp", "top"))
    return g.finish(name + _sfx(lod), coll)


def build_pannello_chiavi(coll, lod=0, name="SM_Morin_PannelloChiavi"):
    """Pannello 0,60 x 0,40 m con chiavi; origine al centro del retro, faccia verso -Y (si appende a una parete)."""
    g = G()
    w, h, d = 0.30, 0.20, 0.025
    g.box(-w, w, -d, 0.0, -h, h, "LEGNO_SCURO", faces=("xn", "xp", "top", "bot"))
    g.quad([(-w, -d, -h), (w, -d, -h), (w, -d, h), (-w, -d, h)], "PANNELLO_CHIAVI", out=(0, -1, 0))
    if lod < 2:
        for k in range(8):
            cx = -w + 0.075 + (k % 4) * 0.15
            cz = -h + 0.345 - (k // 4) * 0.17
            g.box(cx - 0.012, cx + 0.012, -d - 0.012, -d, cz - 0.085, cz - 0.04, "CHIAVE", faces=("yn", "xn", "xp", "bot"))
            g.box(cx - 0.035, cx + 0.035, -d - 0.006, -d, cz - 0.135, cz - 0.085, "TARGHETTA", faces=("yn",))
    return g.finish(name + _sfx(lod), coll)


def build_cima(coll, lod=0, name="SM_Morin_CimaRotolo"):
    """Rotolo di cima d'ormeggio (tre spire) a terra; origine alla base."""
    g = G()
    nmaj, nmin = (16, 10, 8)[lod], (6, 4, 3)[lod]
    for k, (R, z) in enumerate(((0.22, 0.03), (0.20, 0.085), (0.17, 0.135))):
        g.torus(Matrix.Translation((0.0, 0.0, z)), R, 0.03, nmaj, nmin, "CORDA")
    return g.finish(name + _sfx(lod), coll, smooth=50.0)


ASSETS = ["SM_Morin_BaracchinoNoleggio", "SM_Morin_Casco", "SM_Morin_TavolaSurf", "SM_Morin_Tanica", "SM_Morin_PannelloChiavi",
          "SM_Morin_CimaRotolo"]
BUILDERS = {"SM_Morin_BaracchinoNoleggio": build_casotto, "SM_Morin_Casco": build_casco, "SM_Morin_TavolaSurf": build_tavola_surf,
            "SM_Morin_Tanica": build_tanica, "SM_Morin_PannelloChiavi": build_pannello_chiavi, "SM_Morin_CimaRotolo": build_cima}
UCX = {"SM_Morin_BaracchinoNoleggio": ucx_casotto,
       "SM_Morin_Casco": lambda coll, name="SM_Morin_Casco": pk._ucx(name, [(-0.15, 0.15, -0.17, 0.17, 0.0, 0.29)], coll),
       "SM_Morin_TavolaSurf": lambda coll, name="SM_Morin_TavolaSurf": pk._ucx(name, [(-1.05, 1.05, -0.27, 0.27, 0.0, 0.07)], coll),
       "SM_Morin_Tanica": lambda coll, name="SM_Morin_Tanica": pk._ucx(name, [(-0.175, 0.175, -0.085, 0.085, 0.0, 0.46)], coll),
       "SM_Morin_PannelloChiavi": lambda coll, name="SM_Morin_PannelloChiavi":
       pk._ucx(name, [(-0.30, 0.30, -0.04, 0.0, -0.20, 0.20)], coll),
       "SM_Morin_CimaRotolo": lambda coll, name="SM_Morin_CimaRotolo": pk._ucx(name, [(-0.25, 0.25, -0.25, 0.25, 0.0, 0.17)], coll)}


# --- correzioni _v2 del baracchino di Gianni ----------------------------------------------------------------------
def ucx_passerella_v2(coll, name="SM_Morin_Passerella_v2"):
    """Come mb.ucx_passerella, ma la rampa scende fino al piano del pontone: ultimo punto 0,25 m oltre l'appoggio a Z -0,30
    (prima finiva a -0,26 = -25,9 cm sopra il piano a -30)."""
    w = mb.PW / 2
    top = [(mb.P_LAND, 0.02), (0.0, mb.z_pass(0.0)), (mb.P_END, mb.z_pass(mb.P_END)), (mb.P_END - 0.25, mb.Z_DECK)]
    pk._ucx_hull(name, 0, [Vector((s * w, y, z + dz)) for y, z in top for s in (-1, 1) for dz in (0.0, -0.08)], coll)
    for i, s in enumerate((-1, 1)):
        pk._ucx_hull(name, 1 + i, [Vector((s * w + dx, y, mb.z_pass(y) + dz)) for y in (0.0, mb.P_END) for dx in (-0.08, 0.0)
                                   for dz in (0.0, 1.05)], coll)
    return 3


def ucx_pontone_v2(coll, name="SM_Morin_Pontone_v2"):
    """UCX del pontone + 2 gradini davanti alla scaletta (lato ovest, Y locale 0,90-1,50): piano a -0,35 (X -3,46..-3,06) e
    a -0,70 = pelo dell'Acqua V2 (X -3,86..-3,46). Alzate 0,35 m (CLAUDE.md §3: <= 40 cm)."""
    n = mb.ucx_pontone(coll, name)
    pk._ucx(name, [(-mb.PX - 0.46, -mb.PX - 0.06, 0.90, 1.50, -1.30, -0.35),
                   (-mb.PX - 0.86, -mb.PX - 0.46, 0.90, 1.50, -1.30, -0.70)], coll, start=n)
    return n + 2


V2 = {"SM_Morin_Passerella_v2": ("SM_Morin_Passerella", ucx_passerella_v2),
      "SM_Morin_Pontone_v2": ("SM_Morin_Pontone", ucx_pontone_v2)}


def build_v2(coll):
    rep = {}
    for nm, (src, fn) in V2.items():
        for o in [o for o in coll.objects if o.name.startswith(f"UCX_{nm}_")]:
            bpy.data.objects.remove(o)
        for lod in range(3):
            s = bpy.data.objects[src + _sfx(lod)]
            on = nm + _sfx(lod)
            o = bpy.data.objects.get(on)
            if o is None:
                o = bpy.data.objects.new(on, s.data.copy())
                coll.objects.link(o)
            else:
                o.data = s.data.copy()
            o.data.name = on
            o.matrix_world = Matrix.Identity(4)
        fn(coll, nm)
        rep[nm] = [pk.tri_count(bpy.data.objects[nm + _sfx(l)]) for l in range(3)]
    return rep


def build_all(lod_target=(1.0, 0.5, 0.15)):
    coll = pk._coll(KIT)
    rep = {}
    for nm in ASSETS:
        for o in [o for o in coll.objects if o.name.startswith(f"UCX_{nm}_") or o.name in (f"{nm}_LOD1", f"{nm}_LOD2")]:
            bpy.data.objects.remove(o)
        o0 = BUILDERS[nm](coll, 0)
        t0 = pk.tri_count(o0)
        objs = [o0]
        for lod in (1, 2):
            o = BUILDERS[nm](coll, lod)
            t = pk.tri_count(o)
            want = t0 * lod_target[lod]
            if t > want * 1.15:
                ratio = max(0.05, want / t)
                o = mi._decimate(o, ratio, o.name, coll)
                while av.bbox_dev(o0, o) > 0.019:
                    o = BUILDERS[nm](coll, lod)
                    ratio *= 1.3
                    if ratio >= 0.95:
                        break
                    o = mi._decimate(o, ratio, o.name, coll)
            objs.append(o)
        UCX[nm](coll)
        lo, hi = av.vbox(o0)
        rep[nm] = [pk.tri_count(o) for o in objs] + [tuple(round(d, 2) for d in (hi - lo))]
    rep.update({k: v + ["(mesh di Gianni, UCX nuovi)"] for k, v in build_v2(coll).items()})
    for o in coll.objects:
        hide = o.name.startswith("UCX") or "_LOD" in o.name
        o.hide_render = hide
        o.hide_viewport = hide
    return rep


# =================================================================================================================
# posa, Personaggio, CSV
# =================================================================================================================
def _w(lx, ly, lz=0.0):
    """Locale del casotto (banco verso +Y) -> mondo (casotto ruotato di ROT, a terra)."""
    a = math.radians(ROT)
    x = CENTRO[0] + lx * math.cos(a) - ly * math.sin(a)
    y = CENTRO[1] + lx * math.sin(a) + ly * math.cos(a)
    return x, y, Z_SUOLO + lz


def layout():
    """(asset, nome, X, Y, Z, rotX, rotY, rotZ) in coordinate Blender."""
    bx, by = mb.BX, mb.BY
    rows = [("SM_Morin_BaracchinoNoleggio", "Noleggio_Casotto", *_w(0, 0), 0.0, 0.0, ROT)]
    # casco sul banco (ribalta, z 1,00) a sinistra di chi guarda il banco, visiera verso il camminamento
    rows.append(("SM_Morin_Casco", "Noleggio_Casco_00", *_w(-0.95, by + 0.22, 1.0), 0.0, 0.0, ROT + 15.0))
    # secondo casco appeso sotto il gancio del fianco locale -X (= lato est nel mondo), visiera verso fuori
    rows.append(("SM_Morin_Casco", "Noleggio_Casco_01", *_w(-bx - 0.17, -0.20, 1.45), 0.0, 0.0, ROT + 90.0))
    # pannello delle chiavi sul fianco locale +X (= lato ovest, verso lo spawn), faccia verso fuori
    rows.append(("SM_Morin_PannelloChiavi", "Noleggio_PannelloChiavi_00", *_w(bx, 0.15, 1.55), 0.0, 0.0, ROT + 90.0))
    # tavola da surf appoggiata allo stesso fianco: capovolta (rotX 180) e inclinata (rotY -108): punta in alto contro la parete,
    # coperta con la striscia verde verso fuori, coda a terra
    sx, sy, sz = _w(bx + 0.34, -0.40, 0.0)
    rows.append(("SM_Morin_TavolaSurf", "Noleggio_TavolaSurf_00", sx, sy, sz + 1.02, 180.0, -108.0, ROT))
    # salvagente (asset di Gianni, riuso) sul fianco locale -X, sotto il casco appeso, faccia verso fuori
    rows.append(("SM_Morin_Salvagente", "Noleggio_Salvagente_00", *_w(-bx - 0.06, 0.45, 1.05), 0.0, 0.0, ROT - 90.0))
    # tanica e rotolo di cima a terra sul fianco est
    rows.append(("SM_Morin_Tanica", "Noleggio_Tanica_00", *_w(-bx - 0.32, 0.45, 0.0), 0.0, 0.0, ROT + 8.0))
    rows.append(("SM_Morin_CimaRotolo", "Noleggio_Cima_00", *_w(-bx - 0.40, -0.50, 0.0), 0.0, 0.0, 0.0))
    return rows


def personaggio():
    """Gino dietro il banco (rivolto al camminamento, -Y) e punto d'interazione davanti al banco."""
    xc = (mb.OPEN[0] + mb.OPEN[1]) / 2
    npc = (*_w(xc, -0.05), -90.0)                         # rotZ Blender -90: guarda verso -Y
    use = (*_w(xc, mb.BY + 0.45 + 0.75), 90.0)            # 0,75 m davanti alla ribalta, rivolto al banco
    return npc, use


def ue_rotator(rx, ry, rz):
    """Euler XYZ di Blender (gradi) -> FRotator UE (pitch, yaw, roll) con il cambio d'asse Y -> -Y (docs/scala.md).
    Matrice UE = S R S, S = diag(1,-1,1); decomposizione di FRotationMatrix (asse X' = (cP cY, cP sY, sP))."""
    from mathutils import Euler
    R = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), "XYZ").to_matrix()
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, R[2][0]))))
    yaw = math.degrees(math.atan2(-R[1][0], R[0][0]))
    roll = math.degrees(math.atan2(R[2][1], R[2][2]))
    return pitch, yaw, roll


def write_csv(path="exports/baracchino/baracchino_noleggio_posizioni.csv"):
    os.makedirs(f"{PROJ}/exports/baracchino", exist_ok=True)
    lines = ["asset,nome,x,y,z,yaw,pitch,roll,scala,gruppo"]
    for a, n, x, y, z, rx, ry, rz in layout():
        pitch, yaw, roll = ue_rotator(rx, ry, rz)
        lines.append(f"{a},{n},{x * 100:.1f},{-y * 100:.1f},{z * 100:.1f},{yaw:.2f},{pitch:.2f},{roll:.2f},1.000,noleggio")
    # correzioni _v2 di Gianni: stessa posa degli asset v1 (CSV baracchino_posizioni.csv), passerella a Z 0
    for a, n, x, y, z, rz in mb.layout():
        if a in ("SM_Morin_Pontone", "SM_Morin_Passerella"):
            lines.append(f"{a}_v2,{n}_v2,{x * 100:.1f},{-y * 100:.1f},{z * 100:.1f},{-rz if rz else 0.0:.2f},0.00,0.00,1.000,"
                         f"sostituisce_{n}")
    npc, use = personaggio()
    for lab, (x, y, z, rz) in (("PERSONAGGIO_Gino", npc), ("PUNTO_INTERAZIONE_Gino", use)):
        lines.append(f"(device),{lab},{x * 100:.1f},{-y * 100:.1f},{z * 100:.1f},{-rz:.2f},0.00,0.00,1.000,riferimento")
    with open(f"{PROJ}/{path}", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return lines


def build_context():
    """Istanze posate del noleggio in BAR_Contesto (per i render), accanto a quelle di Gianni gia' presenti."""
    coll = pk._coll(CTX)
    for o in [o for o in coll.objects if o.name.startswith("NCX_") and o.library is None]:
        bpy.data.objects.remove(o)
    for a, n, x, y, z, rx, ry, rz in layout():
        o = bpy.data.objects.new(f"NCX_{n}", bpy.data.objects[a].data)
        coll.objects.link(o)
        o.location = (x, y, z)
        o.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    return coll


def check_vista():
    """Linea di vista spawn -> antenne: raggi dalle 3 pedane (occhi a 1,7 m) ai punti delle antenne (Z 5-30 m) contro gli UCX/bbox del
    casotto posato. Ritorna (raggi, colpiti)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ant = bpy.data.objects["SM_Ponte_Antenne"]
    bb = [ant.matrix_world @ Vector(v) for v in ant.bound_box]
    lo = Vector([min(p[i] for p in bb) for i in range(3)])
    hi = Vector([max(p[i] for p in bb) for i in range(3)])
    tgts = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, (lo.y + hi.y) / 2, hi.y) for z in (5.0, 15.0, 30.0)]
    eyes = [Vector((x, y, Z_SUOLO + 1.7)) for x in (13.5, 15.0, 16.5) for y in (95.0, 97.0, 99.0)]
    objs = [o for o in bpy.data.collections[CTX].objects if o.name.startswith("NCX_")]
    hits, n = 0, 0
    for e in eyes:
        for t in tgts:
            n += 1
            d = t - e
            for o in objs:
                mw_inv = o.matrix_world.inverted()
                ok, loc, nr, idx = o.ray_cast(mw_inv @ e, (mw_inv.to_3x3() @ d).normalized(), distance=d.length)
                if ok:
                    hits += 1
                    break
    return n, hits


def export_all(overwrite=False, only=None):
    import importlib
    import morin_export
    importlib.reload(morin_export)
    coll = bpy.data.collections[KIT]
    hidden = {o.name: (o.hide_viewport, o.hide_get()) for o in coll.objects}
    for o in coll.objects:
        o.hide_viewport = False
        o.hide_set(False)
    bpy.context.view_layer.update()
    reps = []
    try:
        for nm in ASSETS + list(V2):
            if only and nm not in only:
                continue
            for lod in range(3):
                on = nm + _sfx(lod)
                reps.append(morin_export.export_fbx([bpy.data.objects[on]], f"{EXPDIR}/{on}.fbx", mode="asset",
                                                    overwrite=overwrite, include_ucx=(lod == 0), bake_rotation=(lod > 0),
                                                    verbose=False))
    finally:
        for n, (hv, hg) in hidden.items():
            o = bpy.data.objects.get(n)
            if o is not None:
                o.hide_viewport = hv
                o.hide_set(hg)
    return reps
