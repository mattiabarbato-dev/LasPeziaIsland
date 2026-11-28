"""morin_baracchino.py — baracchino del pescatore su pontone (negozio a PILA), 2026-11-28.

Scheda: ref/baracchino.md (decisione dell'utente 2026-11-28). Elemento INVENTATO (non esiste nella Morin reale).
Insegna (decisione dell'utente 2026-11-28, dialetto spezzino): "ER BARACCHIN DE GIANNI"; il bottegaio si chiama Gianni.
Texture tutte procedurali (nessuna foto, nessun marchio); testi dipinti nella texture con font di Windows
(Segoe Print Bold per l'insegna, Ink Free per il gesso della lavagna). Legno del piano: materiale gia' esistente
M_Morin_Imbarco_Legno (blender/textures/imbarco, gia' in UEFN come MI).

Esegui dentro blender/arte_baracchino.blend:
    import sys, importlib; sys.path.append(r".../blender/scripts")
    import morin_baracchino as mb; importlib.reload(mb)
    mb.make_textures(); mb.build_materials()
    rep = mb.build_all()       # LOD0/1/2 + UCX (collezione BAR_Kit)
    mb.check_all()
    mb.write_csv()             # exports/baracchino/baracchino_posizioni.csv (coordinate UE)
    mb.build_context()         # istanze posate (BAR_Contesto) + kit esistenti collegati per i render
    mb.export_all()

Convenzioni: X lungo la passeggiata verso NE, Y verso la citta', Z su; UE = (X*100, -Y*100, Z*100), yaw UE = -rotZ.
Quote: camminamento Z 0 (ciglio a Y = yq(X) ~ 80,3), Acqua V2 Z -1,00 (-100 uu), piano del pontone Z -0,30.

Posizione (scelta 2026-11-28, vedi ref/baracchino.md §2 e docs/decisioni.md): pontone centrato in (24,0; 77,0), X 21-27,
Y 75-79; passerella a X 22,5-23,9 dal ciglio (Y 80,31) al pontone, subito a est dei due new jersey in plastica sul ciglio
(DET_NJPlastica_00/01, X 19,8-22,3) e del palo dei cartelli (X 19,0); la cima d'ormeggio va alla bitta 00 (X 26).
A est della linea di vista spawn -> antenne (che al ciglio passa a X 12,5-15,2), lontano dai mezzi a noleggio
(motoscafo 01 a (26; 63), surf 01 a (35; 75,5)), dal pannello del noleggio motoscafi (X 29) e dalle scalette (X 44, 92).
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import morin_pav_kit as pk
import morin_texphoto as tp
import morin_imbarco as mi
import morin_atlas_v2 as av

PROJ = pk.PROJ
TEXDIR = PROJ + "/blender/textures/baracchino"
KIT = "BAR_Kit"
CTX = "BAR_Contesto"
EXPDIR = "//../exports/baracchino"
BL = PROJ + "/blender/"

NOME_1, NOME_2 = "ER BARACCHIN", "DE GIANNI"
F_INSEGNA = "segoeprb.ttf"        # Segoe Print Bold: lettere dipinte a mano
F_GESSO = "Inkfree.ttf"           # Ink Free: scrittura a gesso
LISTINO = [("PISTOLA", "50"), ("FUCILE A POMPA", "100"), ("FUCILE D'ASSALTO", "150"), ("MUNIZIONI LEGGERE", "15"),
           ("CARTUCCE", "15"), ("MUNIZIONI MEDIE", "20")]

# --- posa (coordinate Blender) -------------------------------------------------------------------------------------
Z_DECK = -0.30
Z_W = -1.00
PONT_C = (24.0, 77.0)             # centro del pontone (X 21-27, Y 75-79)
PX, PY = 3.0, 2.0                 # semi-dimensioni del pontone (6 x 4 m)
BAR_OFF = (1.5, -0.9)             # centro del baracchino nel riferimento del pontone
PASS_X = 23.2                     # asse della passerella (X 22,5-23,9: a est dei new jersey del ciglio, X 19,8-22,3)


def yq(x):
    """Ciglio della banchina v2 (exports/banchina_v2: Y = 80,32 a X 19,2, yaw 0,1241)."""
    return 80.2663 - 0.002166 * (x - 44.0)


Y_CIGLIO_LOC = yq(PONT_C[0]) - PONT_C[1]      # ciglio nel riferimento del pontone (~3,31)
BITTA_00 = (26.0, 80.6853, -0.012)            # SM_Banchina_Bitta_v2 Bitta_00 (UE 2600, -8068,53, -1,2)

# --- materiali ------------------------------------------------------------------------------------------------------
MAT_A, MAT_T, MAT_W = "M_Morin_Baracchino", "M_Morin_Baracchino_Tavole", "M_Morin_Imbarco_Legno"
TILE_T = 2.8                       # tavole dipinte: 2,8 x 2,8 m per ripetizione (v = quota assoluta)
MATS = [(MAT_A, "atlas", 0), (MAT_T, "world", TILE_T), (MAT_W, "world", 2.0)]
A_, T_, W_ = range(3)

ATL = av.Atlas("T_Morin_Baracchino", 2048, 128)
CELLS = {
    "BIANCO": ((0.84, 0.84, 0.80), 0.05, 0.62, 0.0), "AZZURRO": ((0.27, 0.52, 0.72), 0.05, 0.58, 0.0),
    "LEGNO_GRIGIO": ((0.47, 0.44, 0.39), 0.10, 0.86, 0.0, "venatura"), "LEGNO_SCURO": ((0.28, 0.21, 0.15), 0.08, 0.80, 0.0, "venatura"),
    "CATRAME": ((0.13, 0.13, 0.13), 0.08, 0.92, 0.0, "ruggine"), "FERRO": ((0.30, 0.19, 0.12), 0.15, 0.85, 0.35, "ruggine"),
    "ZINCATO": ((0.56, 0.57, 0.56), 0.07, 0.48, 0.8), "GALLEGG": ((0.07, 0.07, 0.08), 0.05, 0.55, 0.0),
    "PARABORDO": ((0.09, 0.20, 0.52), 0.04, 0.45, 0.0), "CORDA": ((0.76, 0.70, 0.56), 0.08, 0.92, 0.0, "venatura"),
    "ROSSO": ((0.74, 0.09, 0.07), 0.05, 0.50, 0.0), "BIANCO_S": ((0.92, 0.92, 0.89), 0.03, 0.50, 0.0),
    "SUGHERO": ((0.60, 0.43, 0.27), 0.12, 0.95, 0.0, "ruggine"), "OTTONE": ((0.62, 0.47, 0.22), 0.10, 0.38, 0.9),
    "VETRO": ((0.86, 0.80, 0.62), 0.04, 0.10, 0.0, "vetro"), "INTERNO": ((0.19, 0.15, 0.11), 0.06, 0.85, 0.0, "venatura"),
    "OLIVA": ((0.27, 0.29, 0.17), 0.06, 0.60, 0.3), "CASSA": ((0.60, 0.48, 0.32), 0.10, 0.85, 0.0, "venatura"),
    "GOMMA": ((0.05, 0.05, 0.05), 0.03, 0.90, 0.0), "PALO": ((0.33, 0.28, 0.22), 0.12, 0.90, 0.0, "venatura"),
    "ALGHE": ((0.13, 0.18, 0.11), 0.12, 0.75, 0.0, "ruggine"), "AZZURRO_T": ((0.24, 0.50, 0.74), 0.04, 0.85, 0.0),
    "BIANCO_T": ((0.90, 0.89, 0.84), 0.04, 0.85, 0.0), "RETE_V": ((0.12, 0.30, 0.22), 0.10, 0.90, 0.0, "ruggine"),
}
for _i, _k in enumerate(CELLS):
    ATL.add(_k, _i % 16, _i // 16)
ATL.add("INSEGNA", 0, 2, 10, 3)       # tavola 2,4 x 0,7 m
ATL.add("LAVAGNA", 10, 2, 3, 4)       # 0,85 x 1,15 m
ATL.add("AZZURRO_S", 13, 2, 3, 2)     # azzurro scrostato (cornici, spigoli)
ATL.add("BIANCO_SC", 13, 4, 3, 2)     # bianco scrostato
ATL.add("TENDA", 0, 5, 6, 3)          # telo a righe 2,9 x 1,25 m
ATL.add("CASSETTA", 6, 5, 3, 1)       # fianco a doghe della cassetta da pesce
ATL.add("LEGNO_PONT", 6, 6, 4, 2)     # fasciame del bordo del pontone, consumato
ATL.add("RETE", 10, 6, 3, 3)          # rete da pesca ammucchiata
ATL.add("SCAFFALE", 0, 8, 6, 5)       # parete interna di fondo con merce (2,8 x 2,45)


def _cv(W, H, x0, x1, y0, y1, bg, rough=0.6):
    return av.Canvas(x0, x1, y0, y1, max(W / (x1 - x0), H / (y1 - y0)), bg, rough)


def _peel(cv, seed, amount, wood=(0.44, 0.41, 0.36), bottom_bias=0.0, cells=14):
    """Vernice scrostata: chiazze (rumore a soglia) che scoprono il legno grigio, bordo della scaglia piu' chiaro e in rilievo."""
    n = av.noise(cv.H, cv.W, cells, seed) + 0.55 * av.noise(cv.H, cv.W, cells * 3, seed + 1)
    yy = (cv.Y - cv.y0) / max(cv.y1 - cv.y0, 1e-6)
    t = n - bottom_bias * (1 - yy)
    thr = np.percentile(t, 100 * (1 - amount))
    m = np.clip((t - thr) * 6.0, 0, 1)
    edge = np.clip(1 - np.abs(t - thr) * 30.0, 0, 1) * 0.35
    g = av.fine(cv.H, cv.W, seed + 2, 0.7)
    wood_rgb = np.array(wood, np.float32)[None, None, :] * (1 + 0.10 * g[..., None])
    cv.rgb = cv.rgb * (1 - m[..., None]) + wood_rgb * m[..., None]
    cv.rgb = np.clip(cv.rgb * (1 + edge[..., None] * 0.25), 0, 1)
    cv.h = cv.h - 0.12 * m + 0.05 * edge
    cv.r = cv.r * (1 - m) + 0.88 * m


def p_scrost(col, seed, amount=0.22):
    def fn(W, H):
        cv = _cv(W, H, 0, 1, 0, H / W, col, 0.58)
        cv.grime(seed, 0.06, 0.05)
        _peel(cv, seed + 5, amount, cells=10)
        return cv.out(W, H)
    return fn


def p_insegna(W, H):
    """Tavola dipinta a mano: fondo bianco sporco, cornice azzurra, lettere blu con ombra rossa, un pesce per lato."""
    cv = _cv(W, H, 0, 2.4, 0, 0.7, (0.90, 0.88, 0.80), 0.7)
    for k in range(6):   # tavole orizzontali del pannello
        cv.rect(0, 0.115 * k - 0.004, 2.4, 0.115 * k + 0.004, (0.55, 0.52, 0.46), dh=-0.25)
    cv.rect(0, 0, 2.4, 0.05, (0.20, 0.45, 0.68))
    cv.rect(0, 0.65, 2.4, 0.7, (0.20, 0.45, 0.68))
    cv.rect(0, 0, 0.05, 0.7, (0.20, 0.45, 0.68))
    cv.rect(2.35, 0, 2.4, 0.7, (0.20, 0.45, 0.68))
    for x0, s in ((0.20, 1), (2.20, -1)):    # pesciolini stilizzati
        cv.ellipse(x0, 0.35, 0.10, 0.045, (0.20, 0.45, 0.68))
        cv.poly([(x0 - s * 0.09, 0.35), (x0 - s * 0.16, 0.40), (x0 - s * 0.16, 0.30)], (0.20, 0.45, 0.68))
        cv.circle(x0 + s * 0.055, 0.36, 0.010, (0.95, 0.95, 0.9))
    _peel(cv, 62, 0.06, cells=24)      # scrostature del fondo prima delle lettere (ridipinte): il nome resta leggibile
    sh = (0.70, 0.14, 0.10)
    ink = (0.07, 0.20, 0.45)
    cv.text(NOME_1, 0.30, 0.37, 2.10, 0.67, sh, font=F_INSEGNA, base=0.20)
    cv.text(NOME_1, 0.285, 0.385, 2.085, 0.685, ink, font=F_INSEGNA, base=0.20)
    cv.text(NOME_2, 0.50, 0.06, 1.90, 0.36, sh, font=F_INSEGNA, base=0.20)
    cv.text(NOME_2, 0.485, 0.075, 1.885, 0.375, ink, font=F_INSEGNA, base=0.20)
    cv.grime(61, 0.08, 0.10)
    return cv.out(W, H)


def p_lavagna(W, H):
    """Lavagna d'ardesia con cornice di legno, prezzi in PILA scritti a gesso (aloni di gesso cancellato)."""
    cv = _cv(W, H, 0, 0.85, 0, 1.15, (0.10, 0.12, 0.11), 0.9)
    smear = av.noise(cv.H, cv.W, 8, 71)
    cv.rgb = np.clip(cv.rgb + 0.05 * np.clip(smear, 0, None)[..., None], 0, 1)
    cv.rect(0, 0, 0.85, 0.045, (0.36, 0.26, 0.17), rough=0.8, dh=0.2)
    cv.rect(0, 1.105, 0.85, 1.15, (0.36, 0.26, 0.17), rough=0.8, dh=0.2)
    cv.rect(0, 0, 0.045, 1.15, (0.36, 0.26, 0.17), rough=0.8, dh=0.2)
    cv.rect(0.805, 0, 0.85, 1.15, (0.36, 0.26, 0.17), rough=0.8, dh=0.2)
    chalk = (0.88, 0.88, 0.84)
    cv.text("PREZZI IN PILA", 0.08, 0.96, 0.77, 1.08, chalk, font=F_GESSO, base=0.2)
    cv.line([(0.12, 0.945), (0.73, 0.94)], 0.006, chalk)
    y = 0.80
    for nome, prezzo in LISTINO:
        cv.text(nome, 0.07, y, 0.62, y + 0.105, chalk, align="LEFT", font=F_GESSO, base=0.2)
        cv.text(prezzo, 0.62, y, 0.79, y + 0.105, chalk, align="RIGHT", font=F_GESSO, base=0.2)
        y -= 0.125
    cv.text("Gianni", 0.40, 0.055, 0.78, 0.14, (0.85, 0.80, 0.55), align="RIGHT", font=F_GESSO, base=0.2)
    return cv.out(W, H)


def p_tenda(W, H):
    """Telo a righe bianche e azzurre (0,2 m), lungo la falda; sporco e scolorito verso il bordo esterno."""
    cv = _cv(W, H, 0, 2.9, 0, 1.25, (0.90, 0.89, 0.84), 0.85)
    for k in range(15):
        if k % 2:
            cv.rect(0.2 * k - 0.05, 0, 0.2 * k + 0.15, 1.25, (0.24, 0.50, 0.74))
    f = av.fine(cv.H, cv.W, 81, 0.6)
    weave = 0.5 + 0.5 * np.sin(cv.X * 2 * math.pi * 180) * np.sin(cv.Y * 2 * math.pi * 180)
    cv.rgb = np.clip(cv.rgb * (1 + 0.03 * f + 0.03 * weave)[..., None], 0, 1)
    cv.h = cv.h + 0.04 * weave
    cv.grime(82, 0.10, 0.12)
    fade = np.clip((cv.Y - 0.6) / 0.65, 0, 1) * 0.12
    cv.rgb = np.clip(cv.rgb * (1 - fade[..., None]) + 0.9 * fade[..., None], 0, 1)
    return cv.out(W, H)


def p_scaffale(W, H):
    """Parete di fondo vista attraverso il banco: tavole scure, due mensole con cassette, barattoli, bobine di lenza.
    Nessuna scritta, nessun marchio."""
    cv = _cv(W, H, 0, 2.8, 0, 2.45, (0.20, 0.16, 0.12), 0.85)
    for k in range(20):
        cv.rect(0.14 * k - 0.003, 0, 0.14 * k + 0.003, 2.45, (0.10, 0.08, 0.06), dh=-0.2)
    rng = np.random.default_rng(91)
    for zs in (1.30, 1.75):
        cv.rect(0, zs - 0.03, 2.8, zs + 0.01, (0.32, 0.25, 0.18))
        x = 0.08
        while x < 2.6:
            kind = rng.integers(0, 4)
            w = (0.30, 0.10, 0.16, 0.22)[kind]
            hgt = (0.18, 0.16, 0.12, 0.20)[kind]
            col = [(0.27, 0.29, 0.17), (0.55, 0.62, 0.55), (0.70, 0.55, 0.20), (0.45, 0.35, 0.25)][kind]
            if kind == 1:
                cv.rect(x, zs + 0.01, x + w, zs + 0.01 + hgt, col, rough=0.15)
                cv.rect(x + 0.02, zs + hgt - 0.02, x + w - 0.02, zs + hgt + 0.01, (0.55, 0.45, 0.30))
            elif kind == 2:
                cv.circle(x + w / 2, zs + 0.08, 0.07, col)
                cv.circle(x + w / 2, zs + 0.08, 0.02, (0.15, 0.12, 0.1))
            else:
                cv.rect(x, zs + 0.01, x + w, zs + 0.01 + hgt, col)
                cv.rect(x, zs + hgt - 0.02, x + w, zs + hgt + 0.01, tuple(c * 0.8 for c in col))
            x += w + rng.uniform(0.03, 0.10)
    # retini e canne appesi in basso a destra, ombra verso il basso
    for k in range(5):
        cv.line([(2.2 + 0.08 * k, 0.1), (2.25 + 0.07 * k, 1.2)], 0.025, (0.40, 0.32, 0.22))
    cv.paint(np.clip(1 - (cv.Y / 1.0), 0, 1) * 0.5, (0.05, 0.04, 0.03))
    return cv.out(W, H)


def p_cassetta(W, H):
    """Fianco della cassetta da pesce: 3 doghe con fessure, maniglia a taglio, legno chiaro macchiato d'acqua."""
    cv = _cv(W, H, 0, 0.62, 0, 0.24, (0.62, 0.50, 0.34), 0.85)
    g = av.fine(cv.H, cv.W, 101, 0.8)
    cv.rgb = np.clip(cv.rgb * (1 + 0.08 * g)[..., None], 0, 1)
    for z in (0.075, 0.155):
        cv.rect(0, z, 0.62, z + 0.01, (0.10, 0.08, 0.06), dh=-0.4)
    cv.ellipse(0.31, 0.19, 0.07, 0.018, (0.08, 0.06, 0.05), dh=-0.4)
    cv.grime(102, 0.14, 0.25)
    return cv.out(W, H)


def p_rete(W, H):
    """Rete da pesca ammucchiata: maglie scure su fondo verde, nodi chiari, fili di sugheri."""
    cv = _cv(W, H, 0, 1, 0, 1, (0.08, 0.20, 0.15), 0.9)
    X, Y = cv.X, cv.Y
    warp = av.noise(cv.H, cv.W, 6, 111) * 0.04
    a = np.abs(np.sin((X + Y + warp) * math.pi * 28))
    b = np.abs(np.sin((X - Y + warp) * math.pi * 28))
    mesh = np.clip(1 - np.minimum(a, b) * 6, 0, 1)
    cv.paint(mesh, (0.20, 0.42, 0.32), dh=0.15)
    knots = np.clip(1 - (a + b) * 3, 0, 1)
    cv.paint(knots, (0.55, 0.62, 0.50), dh=0.1)
    cv.grime(112, 0.15, 0.0)
    return cv.out(W, H)


def p_legno_pont(W, H):
    cv = _cv(W, H, 0, 2.0, 0, 1.0, (0.42, 0.39, 0.34), 0.88)
    g = tp.resize(tp.blur(np.random.default_rng(121).standard_normal((H, W // 8)).astype(np.float32), 0.8)[..., None],
                  W, H)[..., 0]
    g /= g.std() + 1e-6
    cv.rgb = np.clip(cv.rgb * (1 + 0.08 * g)[..., None], 0, 1)
    cv.h = cv.h + 0.04 * g
    for z in (0.33, 0.66):
        cv.rect(0, z - 0.006, 2.0, z + 0.006, (0.12, 0.10, 0.08), dh=-0.4)
    salt = np.clip(av.noise(cv.H, cv.W, 10, 122), 0, None) * np.clip(1 - cv.Y / 0.5, 0, 1)
    cv.paint(salt * 0.5, (0.78, 0.78, 0.74))
    cv.grime(123, 0.12, 0.2)
    return cv.out(W, H)


# ---- tavole dipinte (materiale ripetibile, v = quota assoluta) -----------------------------------------------------
def make_tex_tavole(size=2048, seed=131):
    """Perlinato verticale (doghe da 14 cm) bianco con zoccolo azzurro (0-0,80 m), filetto azzurro e fascia alta azzurra
    (2,48-2,80 m). Vernice scrostata, piu' consumata in basso, colature di salsedine. 2,8 x 2,8 m per ripetizione."""
    cv = av.Canvas(0, 2.8, 0, 2.8, size / 2.8, (0.86, 0.86, 0.82), 0.6)
    X, Y = cv.X, cv.Y
    az = (0.25, 0.51, 0.72)
    cv.rect(0, 0, 2.8, 0.80, az)
    cv.rect(0, 0.84, 2.8, 0.88, az)
    cv.rect(0, 2.48, 2.8, 2.8, az)
    rng = np.random.default_rng(seed)
    k = 0
    for i in range(20):    # tinta leggermente diversa per doga
        x0 = 0.14 * i
        t = 1 + rng.uniform(-0.04, 0.04)
        m = ((X >= x0) & (X < x0 + 0.14)).astype(np.float32)
        cv.rgb = cv.rgb * (1 + (t - 1) * m)[..., None]
        k += 1
    groove = (np.abs(((X + 0.07) % 0.14) - 0.07) > 0.066).astype(np.float32)
    cv.rgb = cv.rgb * (1 - 0.55 * groove)[..., None]
    cv.h = cv.h - 0.35 * groove
    g = tp.resize(tp.blur(rng.standard_normal((size // 8, size)).astype(np.float32), 0.8)[..., None], size, size)[..., 0]
    g /= g.std() + 1e-6
    cv.rgb = np.clip(cv.rgb * (1 + 0.02 * g)[..., None], 0, 1)
    cv.h = cv.h + 0.02 * g
    cv.grime(seed + 1, 0.07, 0.14)
    _peel(cv, seed + 2, 0.13, bottom_bias=0.6, cells=34)
    # tileable in orizzontale: raccordo morbido degli ultimi 5 cm sulla prima doga
    return av.save_set("T_Morin_Baracchino_Tavole", np.clip(cv.rgb, 0, 1), cv.h, cv.r, np.zeros_like(cv.r), TEXDIR, 5.0)


def make_textures():
    painters = {k: av.color_cell(v, 500 + i) for i, (k, v) in enumerate(CELLS.items())}
    painters.update({"INSEGNA": p_insegna, "LAVAGNA": p_lavagna, "TENDA": p_tenda, "SCAFFALE": p_scaffale,
                     "CASSETTA": p_cassetta, "RETE": p_rete, "AZZURRO_S": p_scrost((0.25, 0.51, 0.72), 141, 0.25),
                     "BIANCO_SC": p_scrost((0.86, 0.86, 0.82), 142, 0.18), "LEGNO_PONT": p_legno_pont})
    return {"atlas": ATL.bake(painters, TEXDIR, 4.0), "tavole": make_tex_tavole()}


def build_materials():
    t = f"{TEXDIR}/"
    for m, n in ((MAT_A, "T_Morin_Baracchino"), (MAT_T, "T_Morin_Baracchino_Tavole")):
        pk._pbr_material(m, t + n + "_D.png", t + n + "_N.png", t + n + "_ORM.png")
    if bpy.data.materials.get(MAT_W) is None:     # stesso materiale (e MI in UEFN) dei pontili dell'imbarco
        d = PROJ + "/blender/textures/imbarco/T_Morin_Imbarco_Legno"
        pk._pbr_material(MAT_W, d + "_D.png", d + "_N.png", d + "_ORM.png")


def G():
    return av.G2(ATL, MATS)


def _sfx(lod):
    return "" if lod == 0 else f"_LOD{lod}"


def _rope(g, a, b, sag, r, sides, n=6, cell="CORDA"):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, n + 1)]
    g.tube(pts, r, sides, cell, cap=False)


# =================================================================================================================
# pontone (origine al centro del piano, Z 0 = calpestio; si posa a Z -0,30)
# =================================================================================================================
def build_pontone(coll, lod=0, name="SM_Morin_Pontone"):
    g = G()
    px, py = PX, PY
    s6 = (8, 6, 4)[lod]
    # piano in doghe (legno dei pontili, UV mondo) e travi di bordo consumate
    g.quad([(-px + 0.12, -py + 0.12, 0), (px - 0.12, -py + 0.12, 0), (px - 0.12, py - 0.12, 0), (-px + 0.12, py - 0.12, 0)],
           None, W_, out=(0, 0, 1))
    g.box(-px, px, -py, py, -0.22, 0.0, "LEGNO_PONT", faces=("xn", "xp", "yn", "yp"))
    for (x0, x1, y0, y1) in ((-px, px, py - 0.12, py), (-px, px, -py, -py + 0.12), (-px, -px + 0.12, -py + 0.12, py - 0.12),
                             (px - 0.12, px, -py + 0.12, py - 0.12)):
        g.box(x0, x1, y0, y1, -0.22, 0.0, "LEGNO_GRIGIO", faces=("top",))
    g.box(-px - 0.06, px + 0.06, -py - 0.06, py + 0.06, -0.20, -0.08, "GOMMA", faces=("xn", "xp", "yn", "yp", "top", "bot"))
    # galleggianti (cassoni in polietilene nero) sotto il piano, visibili per ~0,5 m sopra l'acqua (Z_W locale -0,70)
    for cx in ((-2.0, 0.0, 2.0) if lod < 2 else (0.0,)):
        for cy in ((-1.0, 1.0) if lod < 2 else (0.0,)):
            hx, hy = (0.92, 0.88) if lod < 2 else (2.95, 1.9)
            g.box(cx - hx, cx + hx, cy - hy, cy + hy, -0.95, -0.22, "GALLEGG", faces=("xn", "xp", "yn", "yp", "bot"))
    # puntoni d'acciaio contro il paramento (distanziatori) con tampone di gomma
    for x in (-2.0, 2.0):
        g.tube([(x, py, -0.12), (x, Y_CIGLIO_LOC - 0.08, -0.12)], 0.05, s6, "FERRO")
        g.box(x - 0.15, x + 0.15, Y_CIGLIO_LOC - 0.10, Y_CIGLIO_LOC - 0.02, -0.30, 0.06, "GOMMA")
    # pali d'ormeggio sul lato mare, con collare al pontone
    for x in (-2.4, 2.4):
        g.tube([(x, -py - 0.35, -2.6), (x, -py - 0.35, -0.72)], 0.16, s6, "ALGHE", cap=False)
        g.tube([(x, -py - 0.35, -0.72), (x, -py - 0.35, 1.45)], 0.15, s6, "PALO")
        g.box(x - 0.05, x + 0.05, -py - 0.18, -py + 0.02, -0.16, -0.06, "FERRO")
        if lod < 2:
            g.torus(Matrix.Translation((x, -py - 0.35, -0.11)), 0.20, 0.03, s6, 4, "FERRO")
    # parabordi azzurri sul lato mare e alle testate
    fend = [(-1.2, -py - 0.13, 0), (1.2, -py - 0.13, 0), (px + 0.13, -0.8, 1), (-px - 0.13, -0.8, 1)]
    for x, y, ax in (fend if lod < 2 else fend[:2]):
        g.tube([(x, y, -0.18), (x, y, -0.72)], 0.12, s6, "PARABORDO")
        if lod < 2:
            g.tube([(x, y, -0.18), (x * 0.98 if ax else x, y * 0.97 if not ax else y, 0.06)], 0.012, 3, "CORDA", cap=False)
    # bitte a croce (galloccie) agli angoli
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (px - 0.30), sy * (py - 0.25)
            g.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0.0, 0.08, "ZINCATO", faces=("xn", "xp", "yn", "yp"))
            g.box(x - 0.16, x + 0.16, y - 0.035, y + 0.035, 0.08, 0.12, "ZINCATO", faces=("xn", "xp", "yn", "yp", "top"))
    # scaletta per risalire dall'acqua (testata ovest, verso la striscia libera davanti al banco)
    sy0, sy1 = 0.95, 1.45
    xs = -px - 0.08
    for y in (sy0, sy1):
        g.tube([(xs, y, -1.30), (xs, y, 0.0), (xs + 0.12, y, 0.80), (xs + 0.40, y, 0.80), (xs + 0.40, y, 0.0)],
               0.025, (6, 4, 3)[lod], "ZINCATO")
    for z in ((-1.15, -0.85, -0.55, -0.25) if lod < 2 else (-0.85, -0.25)):
        g.tube([(xs, sy0, z), (xs, sy1, z)], 0.02, (6, 4, 3)[lod], "ZINCATO", cap=False)
    # cime d'ormeggio: alla bitta 00 della banchina e all'anello sul ciglio; ai pali sul lato mare
    bx, by, bz = BITTA_00[0] - PONT_C[0], BITTA_00[1] - PONT_C[1], BITTA_00[2] - Z_DECK
    rs, rn = (5 if lod == 0 else 3), (8 if lod == 0 else 4)
    _rope(g, (px - 0.30, py - 0.25, 0.10), (bx - 0.10, by - 0.05, bz + 0.30), 0.35, 0.018, rs, rn)
    ring = (-2.5, Y_CIGLIO_LOC - 0.02, -0.15)          # anello d'ormeggio sul paramento (sotto i new jersey del ciglio)
    _rope(g, (-px + 0.30, py - 0.25, 0.10), ring, 0.25, 0.018, rs, rn)
    if lod < 2:
        g.torus(Matrix.Translation(ring) @ Matrix.Rotation(math.radians(90), 4, "X"), 0.07, 0.015, 8, 4, "FERRO")
        for x in (-1, 1):
            _rope(g, (x * (px - 0.30), -py + 0.25, 0.10), (x * 2.4, -py - 0.35 + 0.12 * 0, 0.95), 0.12, 0.018, rs, 4)
    return g.finish(name + _sfx(lod), coll)


def ucx_pontone(coll, name="SM_Morin_Pontone"):
    pk._ucx(name, [(-PX - 0.06, PX + 0.06, -PY - 0.06, PY + 0.06, -0.95, 0.0),
                   (-2.55, -2.25, -PY - 0.50, -PY - 0.20, -2.6, 1.45), (2.25, 2.55, -PY - 0.50, -PY - 0.20, -2.6, 1.45)], coll)
    return 3


# =================================================================================================================
# baracchino (origine al centro del pavimento, fronte del banco verso +Y)
# =================================================================================================================
BX, BY = 1.40, 0.95
ZF, ZB = 2.70, 2.45                       # gronda anteriore e posteriore (falda verso il mare)
OPEN = (-1.30, 0.40, 1.00, 2.20)          # vano del banco: x0, x1, z0, z1
TENDA = (1.20, 2.55, 2.20)                # sbalzo, quota all'attacco, quota al bordo
LAV = (0.48, 1.33, 0.85, 2.00)            # lavagna: x0, x1, z0, z1


def _zt(y):
    return ZB + (y + BY) / (2 * BY) * (ZF - ZB)


def build_baracchino(coll, lod=0, name="SM_Morin_Baracchino"):
    g = G()
    bx, by = BX, BY
    ox0, ox1, oz0, oz1 = OPEN
    e = 0.06
    # pareti esterne (perlinato dipinto, UV mondo con v = quota)
    g.quad([(bx, -by, 0), (-bx, -by, 0), (-bx, -by, ZB), (bx, -by, ZB)], None, T_, out=(0, -1, 0))
    for s in (-1, 1):
        g.quad([(s * bx, -by, 0), (s * bx, by, 0), (s * bx, by, ZF), (s * bx, -by, ZB)], None, T_, out=(s, 0, 0))
    for (x0, x1, z0, z1) in ((-bx, bx, 0, oz0), (-bx, bx, oz1, ZF), (-bx, ox0, oz0, oz1), (ox1, bx, oz0, oz1)):
        g.quad([(x0, by, z0), (x1, by, z0), (x1, by, z1), (x0, by, z1)], None, T_, out=(0, 1, 0))
    # spessore del vano e interno visibile dal banco
    yi = by - e
    g.quad([(ox0, yi, oz0), (ox0, by, oz0), (ox0, by, oz1), (ox0, yi, oz1)], "INTERNO", out=(1, 0, 0))
    g.quad([(ox1, yi, oz0), (ox1, by, oz0), (ox1, by, oz1), (ox1, yi, oz1)], "INTERNO", out=(-1, 0, 0))
    g.quad([(ox0, yi, oz1), (ox1, yi, oz1), (ox1, by, oz1), (ox0, by, oz1)], "INTERNO", out=(0, 0, -1))
    xi = bx - e
    g.quad([(-xi, -by + e, 0), (xi, -by + e, 0), (xi, -by + e, _zt(-by + e)), (-xi, -by + e, _zt(-by + e))], "SCAFFALE",
           out=(0, 1, 0))
    for s in (-1, 1):
        g.quad([(s * xi, -by + e, 0), (s * xi, yi, 0), (s * xi, yi, _zt(yi)), (s * xi, -by + e, _zt(-by + e))], "INTERNO",
               out=(-s, 0, 0))
    g.quad([(-xi, -by + e, _zt(-by + e)), (xi, -by + e, _zt(-by + e)), (xi, yi, _zt(yi)), (-xi, yi, _zt(yi))], "INTERNO",
           out=(0, 0, -1))
    g.quad([(-xi, yi, oz0), (xi, yi, oz0), (xi, yi, oz1), (-xi, yi, oz1)], "INTERNO", out=(0, -1, 0))
    g.quad([(-xi, -by + e, 0.005), (xi, -by + e, 0.005), (xi, yi, 0.005), (-xi, yi, 0.005)], "INTERNO", out=(0, 0, 1))
    # mensole interne con un po' di merce in rilievo (il resto e' dipinto)
    if lod < 2:
        for zs in (1.30, 1.75):
            g.box(-xi, xi, -by + e, -by + e + 0.28, zs - 0.03, zs, "LEGNO_SCURO", faces=("top", "bot", "yp"))
        for x, w, h, zs, c in ((-1.0, 0.30, 0.19, 1.30, "OLIVA"), (-0.62, 0.30, 0.19, 1.30, "OLIVA"), (0.2, 0.4, 0.22, 1.30, "CASSA"),
                               (-0.9, 0.35, 0.2, 1.75, "CASSA"), (0.5, 0.3, 0.19, 1.75, "OLIVA")):
            g.box(x, x + w, -by + e + 0.02, -by + e + 0.22, zs, zs + h, c, faces=("top", "xn", "xp", "yp"))
        g.box(-xi, xi, yi - 0.40, yi, 0.95, 1.0, "LEGNO_SCURO", faces=("top", "bot", "yn"))     # piano interno del banco
    # ribalta del banco (tavola incernierata sul davanzale, tenuta da due catenelle)
    g.box(ox0 - 0.05, ox1 + 0.05, by, by + 0.45, 0.95, 1.0, "LEGNO_GRIGIO", faces=("top", "bot"))
    g.box(ox0 - 0.05, ox1 + 0.05, by, by + 0.45, 0.95, 1.0, "AZZURRO_S", faces=("xn", "xp", "yp"))
    for x in (ox0 + 0.05, ox1 - 0.05):
        if lod < 2:
            g.tube([(x, by + 0.42, 1.0), (x, by + 0.01, oz1 - 0.05)], 0.008, 3, "FERRO", cap=False)
        g.tube([(x, by + 0.30, 0.95), (x, by + 0.01, 0.60)], 0.025, (4, 4, 3)[lod], "LEGNO_GRIGIO")   # saetta di sostegno
    # cornici e spigoli azzurri scrostati
    t = 0.07
    for s in (-1, 1):
        for sy in (-1, 1):
            g.box(s * bx - t / 2, s * bx + t / 2, sy * by - t / 2, sy * by + t / 2, 0, _zt(sy * by), "AZZURRO_S",
                  faces=("xn", "xp", "yn", "yp"))
    if lod < 2:
        for (x0, x1, z0, z1) in ((ox0 - t, ox0, oz0, oz1 + t), (ox1, ox1 + t, oz0, oz1 + t), (ox0 - t, ox1 + t, oz1, oz1 + t)):
            g.box(x0, x1, by, by + 0.025, z0, z1, "AZZURRO_S", faces=("xn", "xp", "yp", "bot", "top"))
    # tetto a una falda (catrame), gronda e sottogronda
    rx, ry = bx + 0.15, by + 0.20
    zr = lambda y: _zt(y) + 0.03 + 0.0
    pts_top = [(-rx, -ry, zr(-ry) + 0.05), (rx, -ry, zr(-ry) + 0.05), (rx, ry, zr(ry) + 0.05), (-rx, ry, zr(ry) + 0.05)]
    g.quad(pts_top, "CATRAME", out=(0, 0, 1))
    g.quad([(-rx, -ry, zr(-ry)), (-rx, ry, zr(ry)), (rx, ry, zr(ry)), (rx, -ry, zr(-ry))], "LEGNO_SCURO", out=(0, 0, -1))
    g.quad([(-rx, ry, zr(ry) - 0.08), (rx, ry, zr(ry) - 0.08), (rx, ry, zr(ry) + 0.05), (-rx, ry, zr(ry) + 0.05)], "AZZURRO_S",
           out=(0, 1, 0))
    g.quad([(rx, -ry, zr(-ry)), (-rx, -ry, zr(-ry)), (-rx, -ry, zr(-ry) + 0.05), (rx, -ry, zr(-ry) + 0.05)], "AZZURRO_S",
           out=(0, -1, 0))
    for s in (-1, 1):
        g.quad([(s * rx, -ry, zr(-ry)), (s * rx, ry, zr(ry)), (s * rx, ry, zr(ry) + 0.05), (s * rx, -ry, zr(-ry) + 0.05)],
               "AZZURRO_S", out=(s, 0, 0))
    # tendone a righe sopra il banco (doppia faccia) con mantovana a punte e due bracci di ferro
    ov, za, zb = TENDA
    tx = bx + 0.05
    y1 = by + ov
    top = [(-tx, by + 0.01, za), (tx, by + 0.01, za), (tx, y1, zb), (-tx, y1, zb)]
    g.quad(top, "TENDA", out=(0, 0.3, 1))
    g.quad([(x, y, z - 0.012) for x, y, z in top], "TENDA", out=(0, -0.3, -1))
    nseg = 15 if lod < 2 else 3
    w = 2 * tx / nseg
    for k in range(nseg):
        x0, x1 = -tx + k * w, -tx + (k + 1) * w
        cell = ("BIANCO_T", "AZZURRO_T")[k % 2] if lod < 2 else "BIANCO_T"
        drop, tip = 0.15, 0.07
        for sgn in (1, -1):
            yy = y1 + 0.004 * sgn
            pts = [(x0, yy, zb), (x1, yy, zb), (x1, yy, zb - drop), ((x0 + x1) / 2, yy, zb - drop - tip), (x0, yy, zb - drop)]
            if sgn < 0:
                pts = pts[::-1]
            g.new_faces(lambda bm, pts=pts: bm.faces.new([bm.verts.new(p) for p in pts]), cell)
    if lod < 2:
        for s in (-1, 1):   # mantovane laterali
            for sgn in (1, -1):
                xx = s * (tx + 0.004 * sgn)
                pts = [(xx, by + 0.01, za), (xx, y1, zb), (xx, y1, zb - 0.15), (xx, by + 0.01, za - 0.15)]
                g.quad(pts, "BIANCO_T", out=(s * sgn, 0, 0))
        for s in (-1, 1):
            g.tube([(s * (tx - 0.05), by, 1.95), (s * (tx - 0.05), y1 - 0.02, zb - 0.02)], 0.015, 4, "FERRO")
    # insegna dipinta sopra la gronda, su due ritti
    ix = 1.20
    iz0, iz1 = ZF + 0.10, ZF + 0.80
    iy = by + 0.06
    g.quad([(-ix, iy, iz0), (ix, iy, iz0), (ix, iy, iz1), (-ix, iy, iz1)], "INSEGNA", out=(0, 1, 0))
    g.quad([(ix, iy - 0.04, iz0), (-ix, iy - 0.04, iz0), (-ix, iy - 0.04, iz1), (ix, iy - 0.04, iz1)], "LEGNO_GRIGIO",
           out=(0, -1, 0))
    g.box(-ix, ix, iy - 0.04, iy, iz1, iz1 + 0.001, "AZZURRO_S", faces=("top",))
    for s in (-1, 1):
        g.quad([(s * ix, iy - 0.04, iz0), (s * ix, iy, iz0), (s * ix, iy, iz1), (s * ix, iy - 0.04, iz1)], "AZZURRO_S",
               out=(s, 0, 0))
        g.box(s * 0.9 - 0.04, s * 0.9 + 0.04, iy - 0.12, iy - 0.04, _zt(iy - 0.12), iz1 - 0.05, "LEGNO_GRIGIO",
              faces=("xn", "xp", "yn"))
    g.box(-ix, ix, iy - 0.04, iy, iz0 - 0.001, iz0, "AZZURRO_S", faces=("bot",))
    # lavagna dei prezzi a destra del banco
    lx0, lx1, lz0, lz1 = LAV
    g.box(lx0, lx1, by, by + 0.03, lz0, lz1, "LEGNO_SCURO", faces=("xn", "xp", "top", "bot"))
    g.quad([(lx0, by + 0.03, lz0), (lx1, by + 0.03, lz0), (lx1, by + 0.03, lz1), (lx0, by + 0.03, lz1)], "LAVAGNA", out=(0, 1, 0))
    # gancio del salvagente sul fianco ovest e cassetta del gas? no: solo un gancio
    g.box(-bx - 0.06, -bx, -0.25, -0.15, 1.78, 1.84, "FERRO", faces=("xn", "top", "bot", "yn", "yp"))
    return g.finish(name + _sfx(lod), coll)


def ucx_baracchino(coll, name="SM_Morin_Baracchino"):
    bx, by = BX, BY
    ox0, ox1, oz0, oz1 = OPEN
    e = 0.06
    boxes = [(-bx - 0.04, bx + 0.04, -by - 0.04, -by + e, 0.0, ZB + 0.08),             # parete di fondo
             (-bx - 0.04, -bx + e, -by, by + 0.04, 0.0, ZF + 0.08),                    # fianco ovest
             (bx - e, bx + 0.04, -by, by + 0.04, 0.0, ZF + 0.08),                      # fianco est
             (ox0 - 0.05, ox1 + 0.05, by - e, by + 0.45, 0.0, 1.0),                    # parete sotto il banco + ribalta
             (-bx, ox0, by - e, by + 0.04, 0.0, ZF), (ox1, bx, by - e, by + 0.04, 0.0, ZF),   # spalle del vano
             (ox0, ox1, by - e, by + 0.04, oz1, ZF)]                                   # architrave
    pk._ucx(name, boxes, coll)
    rx, ry = bx + 0.15, by + 0.20
    pts = [Vector((x, y, _zt(y) + dz)) for x in (-rx, rx) for y in (-ry, ry) for dz in (0.0, 0.10)]
    pk._ucx_hull(name, len(boxes), pts, coll)                                           # tetto (falda)
    pk._ucx(name, [(-1.20, 1.20, by + 0.02, by + 0.06, ZF + 0.10, ZF + 0.80)], coll, start=len(boxes) + 1)   # insegna
    return len(boxes) + 2


# =================================================================================================================
# passerella (origine sul ciglio al centro della larghezza, Z 0 = camminamento; scende verso -Y fino al pontone)
# =================================================================================================================
PW = 1.40
P_LAND = 0.30            # piastra sul ciglio
P_END = -2.0             # appoggio sul pontone (Y locale)
Z_END = Z_DECK + 0.04    # calpestio all'appoggio


def z_pass(y):
    t = (min(max(y, P_END), 0.0)) / P_END
    return 0.02 + (Z_END - 0.02) * t


def build_passerella(coll, lod=0, name="SM_Morin_Passerella"):
    g = G()
    w = PW / 2
    # piastra d'acciaio sul ciglio (2 cm) e calpestio in doghe
    g.box(-w, w, 0.0, P_LAND, 0.0, 0.02, "ZINCATO", faces=("top", "yp", "xn", "xp"))
    z0, z1 = z_pass(0.0), z_pass(P_END)
    wi = w - 0.08
    g.quad([(-wi, 0.0, z0), (wi, 0.0, z0), (wi, P_END, z1), (-wi, P_END, z1)], None, W_, out=(0, 0, 1))
    g.quad([(-w, 0.0, z0 - 0.06), (w, 0.0, z0 - 0.06), (w, P_END, z1 - 0.06), (-w, P_END, z1 - 0.06)], "LEGNO_SCURO",
           out=(0, 0, -1))
    g.quad([(-w, P_END, z1 - 0.06), (w, P_END, z1 - 0.06), (w, P_END, z1), (-w, P_END, z1)], "ZINCATO", out=(0, -1, 0))
    # listelli antiscivolo
    if lod < 2:
        for k in range(1, 7):
            y = P_END * k / 7
            z = z_pass(y)
            g.box(-wi, wi, y - 0.02, y + 0.02, z, z + 0.015, "LEGNO_GRIGIO", faces=("top", "yn", "yp"))
    sides = (6, 4, 3)[lod]
    for s in (-1, 1):
        xa, xb = s * wi, s * w
        # longherone laterale (fascia di legno)
        g.quad([(xb, 0.0, z0 + 0.08), (xb, P_END, z1 + 0.08), (xb, P_END, z1 - 0.06), (xb, 0.0, z0 - 0.06)], "LEGNO_GRIGIO",
               out=(s, 0, 0))
        g.quad([(xa, 0.0, z0 + 0.08), (xa, P_END, z1 + 0.08), (xa, P_END, z1), (xa, 0.0, z0)], "LEGNO_GRIGIO", out=(-s, 0, 0))
        g.quad([(xa, 0.0, z0 + 0.08), (xb, 0.0, z0 + 0.08), (xb, P_END, z1 + 0.08), (xa, P_END, z1 + 0.08)], "LEGNO_GRIGIO",
               out=(0, 0, 1))
        # corrimano: montanti e due correnti in tubo zincato
        xr = s * (w - 0.04)
        ys = (-0.06, -0.97, -1.94) if lod < 2 else (-0.06, -1.94)
        for y in ys:
            g.tube([(xr, y, z_pass(y) + 0.08), (xr, y, z_pass(y) + 1.0)], 0.022, sides, "ZINCATO", cap=lod < 2)
        for hz in ((1.0, 0.55) if lod < 2 else (1.0,)):
            g.tube([(xr, -0.06, z_pass(-0.06) + hz), (xr, -1.94, z_pass(-1.94) + hz)], 0.024, sides, "ZINCATO")
    return g.finish(name + _sfx(lod), coll)


def ucx_passerella(coll, name="SM_Morin_Passerella"):
    w = PW / 2
    top = [(P_LAND, 0.02), (0.0, z_pass(0.0)), (P_END, z_pass(P_END))]
    pk._ucx_hull(name, 0, [Vector((s * w, y, z + dz)) for y, z in top for s in (-1, 1) for dz in (0.0, -0.08)], coll)
    for i, s in enumerate((-1, 1)):
        pk._ucx_hull(name, 1 + i, [Vector((s * w + dx, y, z_pass(y) + dz)) for y in (0.0, P_END) for dx in (-0.08, 0.0)
                                   for dz in (0.0, 1.05)], coll)
    return 3


# =================================================================================================================
# prop (origine alla base, centrati)
# =================================================================================================================
CW, CD, CH = 0.62, 0.42, 0.24      # cassetta da pesce


def _cassetta(g, lod):
    w, d, h = CW / 2, CD / 2, CH
    th = 0.018
    for s in (-1, 1):
        g.quad([(-w, s * d, 0), (w, s * d, 0), (w, s * d, h), (-w, s * d, h)], "CASSETTA", out=(0, s, 0))
        g.quad([(s * w, -d, 0), (s * w, d, 0), (s * w, d, h), (s * w, -d, h)], "CASSETTA", out=(s, 0, 0))
        g.quad([(-w + th, s * (d - th), 0.02), (w - th, s * (d - th), 0.02), (w - th, s * (d - th), h),
                (-w + th, s * (d - th), h)], "CASSA", out=(0, -s, 0))
        g.quad([(s * (w - th), -d + th, 0.02), (s * (w - th), d - th, 0.02), (s * (w - th), d - th, h),
                (s * (w - th), -d + th, h)], "CASSA", out=(-s, 0, 0))
    for (x0, x1, y0, y1) in ((-w, w, d - th, d), (-w, w, -d, -d + th), (-w, -w + th, -d + th, d - th), (w - th, w, -d + th, d - th)):
        g.quad([(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], "CASSA", out=(0, 0, 1))
    g.quad([(-w + th, -d + th, 0.02), (w - th, -d + th, 0.02), (w - th, d - th, 0.02), (-w + th, d - th, 0.02)], "LEGNO_SCURO",
           out=(0, 0, 1))
    g.quad([(-w, -d, 0), (-w, d, 0), (w, d, 0), (w, -d, 0)], "LEGNO_SCURO", out=(0, 0, -1))


def _ammo(g, x, y, lod, rz=0.0):
    """Cassetta portamunizioni anonima (verde oliva, nessuna scritta): corpo, coperchio con nervatura, maniglia."""
    M = Matrix.Translation((x, y, 0.02)) @ Matrix.Rotation(rz, 4, "Z")
    lx, ly, lz = 0.13, 0.075, 0.18
    g.box(-lx, lx, -ly, ly, 0.0, lz, "OLIVA", faces=("top", "xn", "xp", "yn", "yp"), mat=M)
    g.box(-lx - 0.008, lx + 0.008, -ly - 0.008, ly + 0.008, lz - 0.03, lz - 0.01, "OLIVA", faces=("top", "xn", "xp", "yn", "yp"),
          mat=M)
    if lod == 0:
        g.tube([M @ Vector((-0.05, 0, lz)), M @ Vector((-0.05, 0, lz + 0.025)), M @ Vector((0.05, 0, lz + 0.025)),
                M @ Vector((0.05, 0, lz))], 0.007, 3, "GOMMA", cap=False)
        g.box(lx, lx + 0.012, -0.03, 0.03, lz - 0.08, lz - 0.02, "ZINCATO", faces=("xp", "top", "yn", "yp"), mat=M)


def build_cassetta_munizioni(coll, lod=0, name="SM_Morin_CassettaPesce_Munizioni"):
    g = G()
    _cassetta(g, lod)
    _ammo(g, -0.14, 0.0, lod, 0.05)
    _ammo(g, 0.15, 0.02, lod, -0.04)
    return g.finish(name + _sfx(lod), coll)


def build_cassa_armi(coll, lod=0, name="SM_Morin_CassaArmi"):
    """Cassa lunga di legno, coperchio a tre tavole, maniglie di corda, fasce di ferro. Nessuna scritta o marchio."""
    g = G()
    lx, ly, lz = 0.55, 0.22, 0.30
    g.box(-lx, lx, -ly, ly, 0.0, lz, "CASSA", faces=("xn", "xp", "yn", "yp", "bot"))
    for k in range(3):
        y0 = -ly + k * (2 * ly / 3)
        g.box(-lx - 0.01, lx + 0.01, y0 + 0.004, y0 + 2 * ly / 3 - 0.004, lz, lz + 0.025, "LEGNO_GRIGIO",
              faces=("top", "xn", "xp", "yn", "yp"))
    for x in (-0.40, 0.40):
        g.box(x - 0.025, x + 0.025, -ly - 0.008, ly + 0.008, -0.001, lz + 0.03, "FERRO", faces=("yn", "yp", "top"))
    if True:     # maniglie anche in LOD2 (definiscono la bbox)
        for s in (-1, 1):
            xs = s * (lx + 0.02)
            g.tube([(xs, -0.08, 0.20), (xs + s * 0.06, -0.06, 0.15), (xs + s * 0.06, 0.06, 0.15), (xs, 0.08, 0.20)],
                   0.012, (5, 3, 3)[lod], "CORDA", cap=False)
    return g.finish(name + _sfx(lod), coll)


def build_rete(coll, lod=0, name="SM_Morin_ReteSugheri"):
    """Mucchio di rete con la lima dei sugheri sopra e un rotolo di cima."""
    g = G()
    rng = np.random.default_rng(151)
    sub = (3, 2, 1)[lod]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in bm.verts:
        c = v.co
        n = 1 + 0.10 * math.sin(3.1 * c.x + 1.7 * c.y) + 0.07 * math.sin(5.3 * c.y - 2.2 * c.z)
        v.co = Vector((c.x * 0.62 * n, c.y * 0.44 * n, max(c.z, -0.2) * 0.30 * n + 0.06))
    for v in bm.verts:
        if v.co.z < 0:
            v.co.z = 0.0
    me = bpy.data.meshes.new("_tmp_rete")
    bm.to_mesh(me)
    bm.free()
    g.new_faces(lambda b: b.from_mesh(me), "RETE")
    bpy.data.meshes.remove(me)
    # sugheri lungo una linea che serpeggia sul mucchio
    nk = (10, 6, 0)[lod]
    for k in range(nk):
        t = k / max(nk - 1, 1)
        x = -0.45 + 0.9 * t
        y = 0.18 * math.sin(t * 5.0)
        z = 0.30 * math.sqrt(max(1 - (x / 0.62) ** 2 - (y / 0.44) ** 2, 0.05)) + 0.06
        M = Matrix.Translation((x, y, z + 0.02)) @ Matrix.Rotation(rng.uniform(0, 3), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
        g.lathe([(0.045, -0.035), (0.05, 0.0), (0.045, 0.035), (0.0, 0.035)], (6, 5, 4)[lod], "SUGHERO",
                mat=M @ Matrix.Translation((0, 0, 0)))
    # rotolo di cima appoggiato accanto
    if True:     # rotolo anche in LOD2 (bbox)
        g.torus(Matrix.Translation((0.55, -0.30, 0.04)), 0.16, 0.04, (12, 8, 6)[lod], (5, 4, 3)[lod], "CORDA")
        g.torus(Matrix.Translation((0.55, -0.30, 0.11)), 0.15, 0.04, (12, 8, 6)[lod], (5, 4, 3)[lod], "CORDA")
    return g.finish(name + _sfx(lod), coll, smooth=50.0)


LANT_PROF = [(0.075, 0.0), (0.075, 0.03), (0.06, 0.04), (0.06, 0.05), (0.085, 0.07), (0.09, 0.14), (0.085, 0.20),
             (0.05, 0.23), (0.06, 0.25), (0.06, 0.27), (0.03, 0.30), (0.0, 0.31)]


def build_lanterna(coll, lod=0, name="SM_Morin_Lanterna"):
    """Lanterna a petrolio (tipo "uragano"): serbatoio e cappello di ottone brunito, globo di vetro, gabbia e manico."""
    g = G()
    n = (12, 8, 6)[lod]
    base = LANT_PROF[:4]
    glob = LANT_PROF[3:8]
    cap = LANT_PROF[7:]
    g.lathe(base, n, "OTTONE", cap_top=False)
    g.lathe(glob, n, "VETRO", cap_top=False)
    g.lathe(cap, n, "OTTONE", cap_top=True)
    if lod < 2:
        for k in range(4):
            a = k * math.pi / 2 + math.pi / 4
            g.tube([(0.095 * math.cos(a), 0.095 * math.sin(a), 0.045), (0.098 * math.cos(a), 0.098 * math.sin(a), 0.21)],
                   0.004, 3, "OTTONE", cap=False)
    g.tube([(-0.09, 0, 0.24)] + [(0.09 * math.cos(t), 0, 0.24 + 0.10 * math.sin(t)) for t in np.linspace(math.pi, 0, 7)][1:],
           0.005, 3, "FERRO", cap=False)
    return g.finish(name + _sfx(lod), coll)


def build_salvagente(coll, lod=0, name="SM_Morin_Salvagente"):
    """Salvagente anulare rosso con quattro fasce bianche e cima di presa; origine al centro del retro (si appende alla
    parete: retro sul piano Y = 0, faccia verso -Y)."""
    g = G()
    R, r = 0.30, 0.065
    nmaj, nmin = (24, 16, 8)[lod], (8, 6, 4)[lod]
    M = Matrix.Translation((0, -r - 0.005, 0.0)) @ Matrix.Rotation(math.radians(90), 4, "X")
    out = g.torus(M, R, r, nmaj, nmin, "ROSSO")
    # fasce bianche: facce i cui centri cadono in 4 settori di 20 gradi
    code_b = ATL.code("BIANCO_S")
    cen = M @ Vector((0, 0, 0))
    for f in out:
        c = f.calc_center_median() - cen
        ang = math.degrees(math.atan2(c.z, c.x)) % 90.0
        if 35.0 < ang < 55.0:
            f[g.tag] = code_b
    if lod < 2:   # cima di presa a quattro festoni
        pts = []
        for k in range(33):
            a = 2 * math.pi * k / 32
            rr = R + r + 0.01 + 0.04 * (0.5 - 0.5 * math.cos(4 * a))
            pts.append(Vector((rr * math.cos(a), -r - 0.005, rr * math.sin(a))))
        g.tube(pts, 0.008, 3, "CORDA", cap=False)
    return g.finish(name + _sfx(lod), coll)


# =================================================================================================================
# build, verifiche, CSV, contesto, export
# =================================================================================================================
ASSETS = ["SM_Morin_Pontone", "SM_Morin_Baracchino", "SM_Morin_Passerella", "SM_Morin_CassettaPesce_Munizioni",
          "SM_Morin_CassaArmi", "SM_Morin_ReteSugheri", "SM_Morin_Lanterna", "SM_Morin_Salvagente"]
BUILDERS = {"SM_Morin_Pontone": build_pontone, "SM_Morin_Baracchino": build_baracchino, "SM_Morin_Passerella": build_passerella,
            "SM_Morin_CassettaPesce_Munizioni": build_cassetta_munizioni, "SM_Morin_CassaArmi": build_cassa_armi,
            "SM_Morin_ReteSugheri": build_rete, "SM_Morin_Lanterna": build_lanterna, "SM_Morin_Salvagente": build_salvagente}
UCX = {"SM_Morin_Pontone": ucx_pontone, "SM_Morin_Baracchino": ucx_baracchino, "SM_Morin_Passerella": ucx_passerella,
       "SM_Morin_CassettaPesce_Munizioni": lambda coll, name="SM_Morin_CassettaPesce_Munizioni":
       pk._ucx(name, [(-CW / 2, CW / 2, -CD / 2, CD / 2, 0.0, CH)], coll),
       "SM_Morin_CassaArmi": lambda coll, name="SM_Morin_CassaArmi": pk._ucx(name, [(-0.57, 0.57, -0.23, 0.23, 0.0, 0.33)], coll),
       "SM_Morin_ReteSugheri": lambda coll, name="SM_Morin_ReteSugheri":
       pk._ucx(name, [(-0.62, 0.62, -0.44, 0.44, 0.0, 0.32)], coll),
       "SM_Morin_Lanterna": lambda coll, name="SM_Morin_Lanterna": pk._ucx(name, [(-0.09, 0.09, -0.09, 0.09, 0.0, 0.34)], coll),
       "SM_Morin_Salvagente": lambda coll, name="SM_Morin_Salvagente":
       pk._ucx(name, [(-0.37, 0.37, -0.15, 0.0, -0.37, 0.37)], coll)}
BUDGET = {"SM_Morin_Pontone": None, "SM_Morin_Baracchino": None, "SM_Morin_Passerella": None}   # somma <= 10k
BUDGET_PROP = 4000


def build_all(lod_target=(1.0, 0.5, 0.15), only=None):
    coll = pk._coll(KIT)
    rep = {}
    for nm in ASSETS:
        if only and nm not in only:
            continue
        for o in [o for o in coll.objects if o.name.startswith(f"UCX_{nm}_") or o.name in (f"{nm}_LOD1", f"{nm}_LOD2")]:
            bpy.data.objects.remove(o)        # oggetti generati da questo script: i LOD si ricostruiscono da capo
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
    for o in coll.objects:
        hide = o.name.startswith("UCX") or "_LOD" in o.name
        o.hide_render = hide
        o.hide_viewport = hide
    return rep


def check_all():
    res = {}
    for nm in ASSETS:
        o0 = bpy.data.objects[nm]
        devs = [round(av.bbox_dev(o0, bpy.data.objects[f"{nm}_LOD{l}"]) * 100, 2) for l in (1, 2)]
        nucx = len([o for o in bpy.data.objects if o.name.startswith(f"UCX_{nm}_")])
        lo, hi = av.vbox(o0)
        res[nm] = dict(tri=[pk.tri_count(bpy.data.objects[nm + _sfx(l)]) for l in range(3)], bbox_dev_pct=devs, ucx=nucx,
                       bbox=(tuple(round(v, 2) for v in lo), tuple(round(v, 2) for v in hi)))
    kit = sum(res[n]["tri"][0] for n in ("SM_Morin_Pontone", "SM_Morin_Baracchino", "SM_Morin_Passerella"))
    res["_kit_LOD0"] = kit
    return res


def layout():
    """(asset, nome, X, Y, Z, rotZ) in coordinate Blender."""
    cx, cy = PONT_C
    bx, by = cx + BAR_OFF[0], cy + BAR_OFF[1]
    zd = Z_DECK
    rows = [("SM_Morin_Pontone", "Baracchino_Pontone", cx, cy, zd, 0.0),
            ("SM_Morin_Baracchino", "Baracchino_Casotto", bx, by, zd, 0.0),
            ("SM_Morin_Passerella", "Baracchino_Passerella", PASS_X, yq(PASS_X), 0.0, 0.0),
            # merce e attrezzi sul lato mare a ovest del casotto (la striscia davanti al banco resta libera)
            ("SM_Morin_CassaArmi", "Baracchino_CassaArmi_00", cx - 0.95, cy - 0.72, zd, 0.0),
            ("SM_Morin_CassettaPesce_Munizioni", "Baracchino_Cassetta_00", cx - 0.62, cy - 1.40, zd, 0.0),
            ("SM_Morin_CassettaPesce_Munizioni", "Baracchino_Cassetta_01", cx - 0.62, cy - 1.40, zd + CH, 6.0),
            ("SM_Morin_CassettaPesce_Munizioni", "Baracchino_Cassetta_02", cx - 1.28, cy - 1.40, zd, -3.0),
            ("SM_Morin_ReteSugheri", "Baracchino_Rete_00", cx - 2.20, cy - 1.20, zd, 12.0),
            ("SM_Morin_Lanterna", "Baracchino_Lanterna_00", bx + 0.28, by + BY + 0.30, zd + 1.0, 20.0),
            ("SM_Morin_Salvagente", "Baracchino_Salvagente_00", bx - BX - 0.06, by - 0.20, zd + 1.42, -90.0)]
    return rows


def personaggio():
    """Posa consigliata del Personaggio (dietro il banco, rivolto alla passerella/striscia libera) e del punto
    d'interazione (davanti al banco). Coordinate Blender + rotZ."""
    bx, by = PONT_C[0] + BAR_OFF[0], PONT_C[1] + BAR_OFF[1]
    xc = bx + (OPEN[0] + OPEN[1]) / 2
    npc = (xc, by - 0.05, Z_DECK, 90.0)
    use = (xc, by + BY + 0.45 + 0.60, Z_DECK, -90.0)
    return npc, use


def _ue(v):
    return f"{v:.1f}"


def write_csv(path="exports/baracchino/baracchino_posizioni.csv"):
    os.makedirs(f"{PROJ}/exports/baracchino", exist_ok=True)
    lines = ["asset,nome,x,y,z,yaw,scala,gruppo"]
    for a, n, x, y, z, rz in layout():
        yaw = -rz if rz else 0.0
        lines.append(f"{a},{n},{_ue(x * 100)},{_ue(-y * 100)},{_ue(z * 100)},{yaw:.2f},1.000,baracchino")
    npc, use = personaggio()
    for lab, (x, y, z, rz) in (("PERSONAGGIO_Gianni", npc), ("PUNTO_INTERAZIONE", use)):
        lines.append(f"(device),{lab},{_ue(x * 100)},{_ue(-y * 100)},{_ue(z * 100)},{-rz:.2f},1.000,riferimento")
    with open(f"{PROJ}/{path}", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return lines


# --- contesto per i render (kit esistenti collegati in sola lettura, posati dai CSV del progetto) ----------------------
# banchina v2 dal CSV; dal .blend dell'inizio passeggiata gli oggetti gia' posati (V5_ palme/fasce/aiuole/panchine,
# V3_Camm camminamento, DET_ arredi e Sirena, pavimentazione e edifici del molo d'accesso); ponte dall'origine comune.
CTX_BANCHINA = ("arte_banchina_v2", "exports/banchina_v2/banchina_posizioni_v2.csv")
CTX_POSED = {"arte_dettagli_radice": ("V5_", "V3_Camm", "DET_", "SM_Molo_Pav_", "SM_Pav_AngoloMolo", "SM_Molo_Edificio_A",
                                      "SM_Molo_Edificio_C_v2", "SM_Blockout_PassPav_"),
             "arte_ponte": ("SM_Ponte_Impalcato", "SM_Ponte_Parapetti", "SM_Ponte_Antenne", "SM_Ponte_Stralli")}


def _read_csv(rel):
    import csv
    with open(f"{PROJ}/{rel}", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def build_context(xmax=90.0, xmin=-40.0):
    coll = pk._coll(CTX)
    for o in list(coll.objects):
        if o.library is None:
            bpy.data.objects.remove(o)
        else:
            coll.objects.unlink(o)
    for a, n, x, y, z, rz in layout():
        o = bpy.data.objects.new(f"BCX_{n}", bpy.data.objects[a].data)
        coll.objects.link(o)
        o.location = (x, y, z)
        o.rotation_euler = (0, 0, math.radians(rz))
    meshes = {}
    f, csvp = CTX_BANCHINA
    rows = [r for r in _read_csv(csvp) if xmin * 100 <= float(r["x"]) <= xmax * 100]
    with bpy.data.libraries.load(BL + f + ".blend", link=True) as (src, dst):
        dst.objects = [n for n in sorted({r["asset"] for r in rows}) if n in src.objects]
    for o in dst.objects:
        if o is not None:
            meshes[o.name] = o.data
    for i, r in enumerate(rows):
        me = meshes.get(r["asset"])
        if me is None:
            continue
        o = bpy.data.objects.new(f"BCX_ban_{i:03d}", me)
        coll.objects.link(o)
        o.location = (float(r["x"]) / 100, -float(r["y"]) / 100, float(r["z"]) / 100)
        o.rotation_euler = (0, 0, math.radians(-float(r["yaw"])))
    n_l = 0
    for f, prefs in CTX_POSED.items():
        with bpy.data.libraries.load(BL + f + ".blend", link=True) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith(prefs) and "_LOD" not in n and not n.startswith("UCX")]
        for o in dst.objects:
            if o is None or o.type != "MESH":
                continue
            ctr = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
            if f != "arte_ponte" and not (xmin <= ctr.x <= xmax):
                continue
            if o.name not in coll.objects:
                coll.objects.link(o)
                n_l += 1
    print("contesto:", len(coll.objects), "banchina:", sorted(meshes), "posati collegati:", n_l)
    return coll


def export_all(overwrite=False, only=None):
    import importlib
    import morin_export
    importlib.reload(morin_export)
    os.makedirs(f"{PROJ}/exports/baracchino", exist_ok=True)
    coll = bpy.data.collections[KIT]
    hidden = {o.name: (o.hide_viewport, o.hide_get()) for o in coll.objects}
    for o in coll.objects:
        o.hide_viewport = False
        o.hide_set(False)
    bpy.context.view_layer.update()
    reps = []
    try:
        for nm in ASSETS:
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
