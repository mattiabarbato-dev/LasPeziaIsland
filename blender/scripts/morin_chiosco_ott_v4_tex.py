"""morin_chiosco_ott_v4_tex.py — SOLO texture del chiosco ottagonale, v4 (2026-11-24, moderazione Epic regola 1.15.4).

Rigenera l'atlante T_Morin_ChioscoOtt (2048, stesso layout UV di morin_chiosco_ott_v3.REG) togliendo i riferimenti all'alcol:
  - fascia del bancone "FOCACCIA · GELATI · SPRITZ"  -> "FOCACCIA · GELATI · GRANITE"
  - lavagna del menu "SPRITZ 5,00"                   -> "GRANITA 3,00" (le altre righe invariate)
  - insegna (sottotitolo) "BAR · GELATI · FOCACCIA"  -> "CAFFÈ · GELATI · FOCACCIA"
  - regione "scaffale": bottiglie -> vaschette di gelato, pile di coni, barattoli bassi e larghi (stessa palette)
Tutto il resto e' il codice della v3 con gli stessi seed: le altre regioni escono identiche.
Non costruisce mesh, non esporta FBX, non tocca i .blend. La texture _Vetro non si rifa' (pulita).

Esegui in Blender (sys.path con blender/scripts):
    import morin_chiosco_ott_v4_tex as t4; importlib.reload(t4)
    t4.make()                                  # -> blender/textures/blocco2/T_Morin_ChioscoOtt_v4_D/N/ORM.png
    t4.make(out_dir=..., clean=False)          # riproduce la v3 (controllo di determinismo)
"""
import math
import os

import numpy as np

import morin_chiosco_ott_v3 as c3
import morin_texphoto as tp
from morin_chiosco_ott_v3 import (Atlas, L_SIDE, Z0, Z_C, Z_BANCO, Z_V1, Z_PORTA, SIGN_W, SIGN_Z0, SIGN_Z1, NOME,
                                  CREMA, BIANCO, _c, _noise, _mask_text, _poly_mask, _paint, _planks, _painted, _dirt,
                                  _seagull)

TEXDIR = c3.TEXDIR
BASE_V4 = "T_Morin_ChioscoOtt_v4"
SOTTO_V4 = "CAFFÈ  ·  GELATI  ·  FOCACCIA"
FASCIA = {True: "FOCACCIA  ·  GELATI  ·  GRANITE", False: "FOCACCIA  ·  GELATI  ·  SPRITZ"}
MENU = {True: ("FOCACCIA  2,00", "FARINATA  2,50", "PANIGACCI 4,00", "GRANITA   3,00", "CAFFE'    1,20", "GELATO    2,50"),
        False: ("FOCACCIA  2,00", "FARINATA  2,50", "PANIGACCI 4,00", "SPRITZ    5,00", "CAFFE'    1,20", "GELATO    2,50")}
PAL = [(38, 92, 52), (150, 85, 25), (175, 185, 175), (120, 30, 35), (60, 60, 120), (210, 190, 90),
       (230, 230, 225), (200, 60, 40)]                       # palette delle vecchie bottiglie (v3)
GUSTI = [(236, 160, 186), (122, 78, 52), (246, 230, 150), (238, 236, 222), (168, 206, 140), (230, 120, 90)]
BISCOTTO = (214, 170, 96)


def _tex_facade(A, key, kind, seed, clean):
    """Copia di c3._tex_facade con i testi parametrici."""
    D, H, R, M, U, Zr = A.region(key, L_SIDE, Z_C - Z0)
    Z = Zr + Z0
    hh, ww = D.shape[:2]
    _painted(D, H, R, U, Z, np.ones_like(U, bool), CREMA, seed)
    low = Z < Z_BANCO
    _planks(D, H, R, U, Z, low & (Z > 0.24), seed + 3)
    kick = Z <= 0.24
    _painted(D, H, R, U, Z, kick, (88, 90, 92), seed + 4, 0.35)
    M[kick] = 0.8
    H[np.abs(Z - 0.24) < 0.006] -= 0.6
    fas = Z > Z_V1
    _painted(D, H, R, U, Z, fas, BIANCO, seed + 5, 0.4)
    H[np.abs(Z - Z_V1) < 0.008] -= 0.7
    if kind == "banco":
        _painted(D, H, R, U, Z, (Z >= Z_BANCO) & (Z <= Z_V1), BIANCO, seed + 6, 0.35)
        m = _mask_text(FASCIA[clean], ww * 0.06, hh * 0.035, ww * 0.88, hh * 0.06, ww, hh, 1.05)
        _paint(D, m, (24, 62, 104))
    else:
        up = (Z >= Z_BANCO) & (Z <= Z_V1)
        for a, b in ((0.10, L_SIDE / 2 - 0.04), (L_SIDE / 2 + 0.04, L_SIDE - 0.10)):
            fr = up & (U > a) & (U < b) & (Z > Z_BANCO + 0.10) & (Z < Z_V1 - 0.10)
            ed = fr & ~((U > a + 0.025) & (U < b - 0.025) & (Z > Z_BANCO + 0.125) & (Z < Z_V1 - 0.125))
            H[ed] += 0.6
            D[ed] *= 1.04
        H[np.abs(Z - Z_BANCO) < 0.008] -= 0.6
        if kind == "poster":
            rng = np.random.default_rng(seed)
            pa = up & (U > 0.20) & (U < 1.0) & (Z > 1.25) & (Z < 2.15)
            _painted(D, H, R, U, Z, pa, (246, 236, 214), seed + 7, 0.3)
            for cx, cz, r, col in ((0.48, 1.86, 0.11, (236, 160, 186)), (0.70, 1.88, 0.11, (122, 78, 52)),
                                   (0.59, 2.00, 0.10, (246, 230, 150))):
                _paint(D, (((U - cx) ** 2 + (Z - cz) ** 2) < r * r).astype(np.float32) * pa, col)
            cone = _poly_mask([[((0.44 - 0) * ww / L_SIDE, (Z_C - 1.80) * hh / (Z_C - Z0)),
                                ((0.74) * ww / L_SIDE, (Z_C - 1.80) * hh / (Z_C - Z0)),
                                ((0.59) * ww / L_SIDE, (Z_C - 1.38) * hh / (Z_C - Z0))]], ww, hh)
            _paint(D, cone, (214, 170, 96))
            m = _mask_text("GELATI", 0.26 * ww / L_SIDE, (Z_C - 1.36) * hh / (Z_C - Z0), 0.68 * ww / L_SIDE,
                           0.08 * hh / (Z_C - Z0), ww, hh)
            _paint(D, m, (200, 40, 60))
            pb = up & (U > 1.26) & (U < 2.06) & (Z > 1.20) & (Z < 2.15)
            _painted(D, H, R, U, Z, pb, (34, 38, 36), seed + 8, 0.7)
            fb = pb & ~((U > 1.29) & (U < 2.03) & (Z > 1.23) & (Z < 2.12))
            _paint(D, fb.astype(np.float32), (140, 100, 60))
            H[fb] += 0.6
            m = _mask_text("MENU", 1.40 * ww / L_SIDE, (Z_C - 2.08) * hh / (Z_C - Z0), 0.52 * ww / L_SIDE,
                           0.09 * hh / (Z_C - Z0), ww, hh)
            _paint(D, m, (236, 232, 220))
            for i, row in enumerate(MENU[clean]):
                m = _mask_text(row, 1.36 * ww / L_SIDE, (Z_C - 1.92 + i * 0.105) * hh / (Z_C - Z0), 0.60 * ww / L_SIDE,
                               0.055 * hh / (Z_C - Z0), ww, hh)
                _paint(D, m * 0.9, (226, 222, 210))
        if kind == "porta":
            dh = 0.40
            door = (np.abs(U - L_SIDE / 2) < dh) & (Z < Z_PORTA)
            _painted(D, H, R, U, Z, door, (96, 112, 104), seed + 9, 0.35)
            M[door] = 0.6
            fr = door & ((np.abs(np.abs(U - L_SIDE / 2) - dh) < 0.03) | (Z > Z_PORTA - 0.03))
            _paint(D, fr.astype(np.float32), (70, 74, 72))
            lou = door & (Z > 0.25) & (Z < 0.62) & (np.abs(U - L_SIDE / 2) < 0.28) & (np.mod(Z, 0.045) < 0.02)
            D[lou] *= 0.55
            H[lou] -= 0.6
            han = (np.abs(U - L_SIDE / 2 - 0.30) < 0.012) & (np.abs(Z - 1.05) < 0.10)
            _paint(D, han.astype(np.float32), (200, 200, 196))
            M[han] = 1.0
            st = door & (np.abs(U - L_SIDE / 2) < 0.16) & (np.abs(Z - 1.55) < 0.05)
            _painted(D, H, R, U, Z, st, (236, 228, 60), seed + 10, 0.3)
            m = _mask_text("PRIVATO", (L_SIDE / 2 - 0.14) * ww / L_SIDE, (Z_C - 1.585) * hh / (Z_C - Z0), 0.28 * ww / L_SIDE,
                           0.05 * hh / (Z_C - Z0), ww, hh)
            _paint(D, m, (20, 20, 20))
            H[np.abs(Z - 0.24) < 0.006] += 0.6
    _dirt(D, Z, Z0, 0.28, 0.12)
    _dirt(D, Z_C + Z0 - Z, Z0, 0.10, 0.05)


def _shelf_v3(D, U, Z):
    """Scaffale originale della v3 (bottiglie): solo per il controllo di determinismo."""
    rng = np.random.default_rng(39)
    for zs in (0.9, 1.3, 1.7):
        sh = np.abs(Z - zs) < 0.015
        _paint(D, sh.astype(np.float32), (200, 196, 188))
        u = 0.05
        while u < 1.62:
            w, h = rng.uniform(0.05, 0.09), rng.uniform(0.18, 0.30)
            col = PAL[rng.integers(0, 8)]
            b = (Z > zs + 0.015) & (Z < zs + h) & (np.abs(U - u - w / 2) < w / 2)
            b &= (Z < zs + h * 0.65) | (np.abs(U - u - w / 2) < w * 0.18)
            D[b] = _c(col) * (0.85 + 0.4 * (np.abs(U[b] - u - w * 0.3) < w * 0.1))[:, None]
            u += w + rng.uniform(0.01, 0.04)


def _shelf_v4(D, U, Z):
    """Scaffale v4: vaschette di gelato, pile di coni, barattoli bassi e larghi. Nessuna sagoma con collo."""
    rng = np.random.default_rng(39)
    for zs in (0.9, 1.3, 1.7):
        sh = np.abs(Z - zs) < 0.015
        _paint(D, sh.astype(np.float32), (200, 196, 188))
        z0 = zs + 0.015
        u = 0.05
        while u < 1.58:
            kind = int(rng.integers(0, 3))
            if kind == 0:                                     # vaschetta di gelato con la cupola del gusto
                w, h = rng.uniform(0.13, 0.18), rng.uniform(0.07, 0.09)
                if u + w > 1.65:
                    break
                cu = u + w / 2
                body = (Z > z0) & (Z < z0 + h) & (np.abs(U - cu) < w / 2 * (0.88 + 0.12 * (Z - z0) / h))
                col = PAL[[2, 6, 5, 4][int(rng.integers(0, 4))]]
                D[body] = _c(col) * (0.88 + 0.25 * (np.abs(U[body] - u - w * 0.3) < w * 0.08))[:, None]
                rim = body & (Z > z0 + h - 0.012)
                D[rim] = _c(col) * 0.75
                g = GUSTI[int(rng.integers(0, len(GUSTI)))]
                dome = ((U - cu) / (w * 0.46)) ** 2 + ((Z - z0 - h) / 0.035) ** 2 < 1.0
                dome &= Z >= z0 + h
                D[dome] = _c(g) * (0.92 + 0.12 * ((Z[dome] - z0 - h) > 0.018))[:, None]
                lab = body & (np.abs(Z - z0 - h * 0.45) < h * 0.16) & (np.abs(U - cu) < w * 0.3)
                D[lab] = _c(g) * 0.9
            elif kind == 1:                                   # pila di coni (punta in basso, bordi a gradini)
                w, h = rng.uniform(0.06, 0.08), rng.uniform(0.18, 0.26)
                if u + w > 1.65:
                    break
                cu = u + w / 2
                t = np.clip((Z - z0) / h, 0, 1)
                halfw = w / 2 * (0.35 + 0.65 * t)
                body = (Z > z0) & (Z < z0 + h) & (np.abs(U - cu) < halfw)
                rid = body & (np.mod(Z - z0, 0.028) < 0.006)
                D[body] = _c(BISCOTTO) * (0.9 + 0.2 * (np.abs(U[body] - cu + w * 0.15) < w * 0.08))[:, None]
                D[rid] = _c(BISCOTTO) * 0.72
                ch = body & ((np.mod((U - cu) * 90 + (Z - z0) * 90, 1.0) < 0.12) |
                             (np.mod((U - cu) * 90 - (Z - z0) * 90, 1.0) < 0.12))
                D[ch] *= 0.88                                  # cialda a quadretti
            else:                                             # barattolo basso e largo con coperchio
                w, h = rng.uniform(0.10, 0.14), rng.uniform(0.08, 0.12)
                if u + w > 1.65:
                    break
                cu = u + w / 2
                body = (Z > z0) & (Z < z0 + h) & (np.abs(U - cu) < w / 2)
                col = PAL[[0, 1, 3, 7, 5][int(rng.integers(0, 5))]]
                D[body] = _c(col) * (0.85 + 0.4 * (np.abs(U[body] - u - w * 0.3) < w * 0.07))[:, None]
                lid = (Z >= z0 + h) & (Z < z0 + h + 0.022) & (np.abs(U - cu) < w / 2 + 0.006)
                D[lid] = _c((226, 222, 210)) * 0.95
                lab = body & (np.abs(Z - z0 - h * 0.5) < h * 0.2) & (np.abs(U - cu) < w * 0.42)
                D[lab] = _c((236, 228, 206))
            u += w + rng.uniform(0.015, 0.045)


def make(out_dir=TEXDIR, base=BASE_V4, clean=True):
    A = Atlas()
    _tex_facade(A, "fac_banco", "banco", 21, clean)
    _tex_facade(A, "fac_pann", "pann", 22, clean)
    _tex_facade(A, "fac_poster", "poster", 23, clean)
    _tex_facade(A, "fac_porta", "porta", 24, clean)
    D, H, R, M, U, Z = A.region("insegna", SIGN_W, SIGN_Z1 - SIGN_Z0)
    hh, ww = D.shape[:2]
    _painted(D, H, R, U, Z, np.ones_like(U, bool), (246, 246, 242), 31, 0.3)
    bd = ~((U > 0.04) & (U < SIGN_W - 0.04) & (Z > 0.04) & (Z < SIGN_Z1 - SIGN_Z0 - 0.04))
    _paint(D, bd.astype(np.float32), (22, 70, 130))
    H[bd] += 0.5
    _paint(D, _mask_text(NOME, ww * 0.20, hh * 0.14, ww * 0.76, hh * 0.44, ww, hh, 1.02), (22, 70, 130))
    _paint(D, _mask_text(SOTTO_V4 if clean else c3.SOTTO, ww * 0.26, hh * 0.66, ww * 0.64, hh * 0.18, ww, hh, 1.1),
           (200, 60, 40))
    g = _poly_mask([_seagull(ww * 0.105, hh * 0.52, hh * 0.32)], ww, hh)
    _paint(D, g, (40, 44, 52))
    fo = _poly_mask([[(ww * 0.112, hh * 0.56), (ww * 0.15, hh * 0.60), (ww * 0.13, hh * 0.68), (ww * 0.10, hh * 0.64)]], ww, hh)
    _paint(D, fo, (226, 176, 80))
    for key, txt in (("mant_nome", True), ("mant", False)):
        D, H, R, M, U, Z = A.region(key, 3.0, 0.30)
        hh, ww = D.shape[:2]
        _painted(D, H, R, U, Z, np.ones_like(U, bool), BIANCO, 32, 0.8)
        D *= (1 + 0.03 * np.sin(U * 2 * math.pi / 0.006))[..., None] * 1.0
        hem = (Z < 0.035) | (Z > 0.265)
        _paint(D, hem.astype(np.float32), (22, 70, 130))
        H[hem] += 0.3
        if txt:
            _paint(D, _mask_text(NOME, ww * 0.12, hh * 0.25, ww * 0.76, hh * 0.5, ww, hh, 1.05), (22, 70, 130))
        R[:] = 0.85
    D, H, R, M, U, Z = A.region("tetto", 2.0, 2.0)
    hh, ww = D.shape[:2]
    _painted(D, H, R, U, Z, np.ones_like(U, bool), (232, 232, 228), 33, 0.45)
    rib = np.abs(np.mod(U, 0.25) - 0.125) > 0.105
    H[rib] += 1.0
    D[rib] *= 1.03
    D *= (1 - 0.06 * np.clip(_noise(hh, ww, 40, 34), 0, None))[..., None]
    M[:] = 0.3
    A.fill("bianco", BIANCO, 0.35, metal=0.5, seed=35, var=0.01)
    A.fill("intradosso", (226, 224, 218), 0.6, seed=36, var=0.015)
    D, H, R, M, U, Z = A.region("intradosso", 1.0, 1.0)
    H[np.mod(U, 0.10) < 0.004] -= 0.6
    D[np.mod(U, 0.10) < 0.004] *= 0.85
    D, H, R, M, U, Z = A.region("legno_banco", 2.4, 0.6)
    _planks(D, H, R, Z, U, np.ones_like(U, bool), 37, w=0.15, col=(160, 104, 62))
    R[:] = 0.3
    D, H, R, M, U, Z = A.region("scaffale", 1.7, 2.1)
    _painted(D, H, R, U, Z, np.ones_like(U, bool), (70, 52, 40), 38, 0.6)
    (_shelf_v4 if clean else _shelf_v3)(D, U, Z)
    low = Z < 0.85
    _painted(D, H, R, U, Z, low, (210, 206, 198), 40, 0.4)
    H[low & (np.abs(np.mod(U, 0.567) - 0.28) < 0.004)] -= 0.5
    D, H, R, M, U, Z = A.region("frigo", 1.0, 1.8)
    _painted(D, H, R, U, Z, np.ones_like(U, bool), (230, 230, 228), 41, 0.3)
    gl = (U > 0.06) & (U < 0.94) & (Z > 0.25) & (Z < 1.72)
    _painted(D, H, R, U, Z, gl, (60, 76, 88), 42, 0.08)
    rng = np.random.default_rng(43)
    for zs in (0.35, 0.72, 1.09, 1.42):
        for k in range(10):
            uu = 0.10 + k * 0.08
            b = gl & (np.abs(U - uu) < 0.028) & (Z > zs) & (Z < zs + 0.22)
            D[b] = _c([(200, 40, 40), (240, 180, 40), (60, 140, 70), (230, 230, 230), (60, 90, 170)][rng.integers(0, 5)])
    _paint(D, _mask_text("BIBITE FRESCHE", 1.0 * 0.12 / 1.0 * D.shape[1], D.shape[0] * 0.03, D.shape[1] * 0.76,
                         D.shape[0] * 0.05, D.shape[1], D.shape[0]), (200, 40, 40))
    A.fill("pavimento", (178, 172, 160), 0.6, seed=44, var=0.04)
    D, H, R, M, U, Z = A.region("pavimento", 1.2, 1.2)
    j = (np.mod(U, 0.30) < 0.006) | (np.mod(Z, 0.30) < 0.006)
    D[j] *= 0.6
    H[j] -= 0.6
    A.fill("acciaio", (176, 178, 180), 0.28, metal=0.95, seed=45, var=0.02, sigma=1.0)
    D, H, R, M, U, Z = A.region("macchina", 1.0, 1.0)
    _painted(D, H, R, U, Z, np.ones_like(U, bool), (60, 60, 64), 46, 0.3)
    M[:] = 0.7
    for cx in (0.28, 0.72):
        b = (np.abs(U - cx) < 0.12) & (Z > 0.25) & (Z < 0.55)
        _painted(D, H, R, U, Z, b, (190, 192, 196), 47, 0.2)
        M[b] = 1.0
    _painted(D, H, R, U, Z, Z > 0.82, (160, 30, 30), 48, 0.3)
    A.fill("scuro", (56, 58, 60), 0.5, metal=0.4, seed=49, var=0.02)
    A.fill("interno", (214, 208, 196), 0.7, seed=50, var=0.02)
    A.fill("zoccolo", (120, 118, 112), 0.85, seed=51, var=0.06, sigma=1.5)
    D, H, R, M, U, Z = A.region("cassetti", 2.0, 0.85)
    _painted(D, H, R, U, Z, np.ones_like(U, bool), (200, 202, 204), 52, 0.3)
    M[:] = 0.85
    j = (np.abs(np.mod(U, 0.5) - 0.25) > 0.245) | (np.abs(Z - 0.42) < 0.004)
    H[j] -= 0.7
    D[j] *= 0.6
    hd = (np.abs(np.mod(U, 0.5) - 0.25) < 0.08) & ((np.abs(Z - 0.36) < 0.008) | (np.abs(Z - 0.78) < 0.008))
    D[hd] *= 0.7
    # salvataggio (come Atlas.save, ma nella cartella richiesta; nstr 2,5 come la v3)
    nrm = tp.normal_dx(A.H, 2.5)
    ao = np.clip(1.0 - 5.0 * np.maximum(tp.blur(A.H, 5.0) - A.H, 0), 0.4, 1.0)
    os.makedirs(out_dir, exist_ok=True)
    out = [f"{out_dir}/{base}_{k}.png" for k in ("D", "N", "ORM")]
    for p in out:
        if clean and os.path.normcase(os.path.dirname(p)) == os.path.normcase(TEXDIR) and "_v3_" in p:
            raise RuntimeError("non sovrascrivo la v3")
    tp.save(np.clip(A.D, 0, 1), out[0])
    tp.save(nrm, out[1])
    tp.save(np.dstack([ao, np.clip(A.R, 0.04, 1), A.M]), out[2])
    return out
