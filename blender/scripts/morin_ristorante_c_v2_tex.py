"""morin_ristorante_c_v2_tex.py — SOLO atlante T_Molo_RistoranteC, versione v2 (2026-11-24, moderazione Epic 1.15.4).

Rigenera l'atlante 2048 (8 x 8 m, stesso layout UV di morin_ristorante_c) con le mensole dietro il bancone senza bottiglie:
al loro posto piatti in piedi, vasetti bassi e pile di ciotole, nella stessa palette. Tutto il resto e' il codice di
morin_ristorante_c.make_textures / _bar con gli stessi seed: le altre regioni escono identiche.
Non rifa' T_Molo_TendaRighe (pulita), non costruisce mesh, non esporta FBX, non tocca i .blend.

Esegui in Blender (sys.path con blender/scripts):
    import morin_ristorante_c_v2_tex as t2; importlib.reload(t2)
    t2.make()                              # -> blender/textures/molo/T_Molo_RistoranteC_v2_D/N/ORM.png
    t2.make(out_dir=..., clean=False)      # riproduce l'originale (controllo di determinismo)
"""
import os

import numpy as np

import morin_ristorante_c as rc
import morin_texphoto as tp
from morin_ristorante_c import (_Atl, PPM, COL, SW, SW_ROUGH, R_PLASTER, R_GRID, R_GLASS, R_DOOR, R_BAR, R_BOARD,
                                _c, _noise, _plaster_tile, _glass, _board)

TEXDIR = rc.TEXDIR
BASE_V2 = "T_Molo_RistoranteC_v2"
PAL = [(40, 90, 50), (120, 60, 30), (200, 190, 170), (60, 40, 30), (150, 30, 40)]   # palette delle vecchie bottiglie


def _shape(A, u0, v0, u1, v1, fn, col, r=0.2, h=0.3, shade=None):
    """Dipinge nel riquadro (metri dell'atlante) i pixel dove fn(U, V) e' vero; U, V in metri assoluti."""
    s = A.sl(u0, v0, u1, v1)
    hh, ww = A.D[s].shape[:2]
    if hh <= 0 or ww <= 0:
        return
    U = u0 + (np.arange(ww) + 0.5) / PPM
    V = v1 - (np.arange(hh) + 0.5) / PPM
    U, V = np.meshgrid(U, V)
    m = fn(U, V)
    D, R, H = A.D[s], A.R[s], A.H[s]
    c = _c(col)[None, :] * (1.0 if shade is None else shade(U, V)[m][:, None])
    D[m] = c
    R[m] = r
    H[m] = h


def _bar(A, u0, v0, u1, v1, clean=True):
    rng = np.random.default_rng(17)
    A.rect(u0, v0, u1, v1, col=(196, 186, 168), h=0.0, r=0.8)
    A.rect(u0, v0, u1, v0 + 1.05, col=COL["cuscino_blu"], h=0.2, r=0.6)
    A.rect(u0, v0 + 1.05, u1, v0 + 1.12, col=COL["teak"], h=0.4, r=0.5)
    for k in range(int((u1 - u0) / 0.25)):
        uu = u0 + 0.125 + k * 0.25
        A.rect(uu, v0 + 0.05, uu + 0.01, v0 + 1.0, mul=0.8)
    for sh in (1.5, 1.8, 2.08):
        A.rect(u0 + 0.2, v0 + sh, u1 - 0.2, v0 + sh + 0.03, col=COL["teak"], h=0.5)
        uu = u0 + 0.25
        if not clean:                                     # originale: bottiglie (solo per il controllo)
            while uu < u1 - 0.3:
                w = rng.uniform(0.05, 0.08)
                hh = rng.uniform(0.16, 0.24)
                col = PAL[int(rng.integers(5))]
                A.rect(uu, v0 + sh + 0.03, uu + w, v0 + sh + 0.03 + hh, col=col, r=0.2, h=0.3)
                uu += w + rng.uniform(0.02, 0.06)
            continue
        zb = v0 + sh + 0.03                               # piano della mensola
        top = 0.24                                        # spazio utile sotto la mensola superiore (come le bottiglie)
        while uu < u1 - 0.3:
            kind = int(rng.integers(0, 3))
            if kind == 0:                                 # piatto in piedi (disco con bordo), appoggiato alla parete
                d = rng.uniform(0.15, 0.21)
                if uu + d > u1 - 0.22:
                    break
                cu, cv, rr = uu + d / 2, zb + d / 2, d / 2
                col = PAL[[2, 2, 1, 0][int(rng.integers(4))]]
                _shape(A, uu, zb, uu + d, zb + d, lambda U, V: (U - cu) ** 2 + (V - cv) ** 2 < rr * rr, col, r=0.25, h=0.3,
                       shade=lambda U, V: 0.92 + 0.12 * (np.hypot(U - cu, V - cv) > rr * 0.72))
                _shape(A, uu, zb, uu + d, zb + d, lambda U, V: (U - cu) ** 2 + (V - cv) ** 2 < (rr * 0.45) ** 2,
                       (228, 222, 206), r=0.25, h=0.25)
                w = d
            elif kind == 1:                               # vasetto basso e largo con coperchio
                w, hv = rng.uniform(0.08, 0.11), rng.uniform(0.07, 0.10)
                if uu + w > u1 - 0.22:
                    break
                col = PAL[[0, 4, 1, 3][int(rng.integers(4))]]
                A.rect(uu, zb, uu + w, zb + hv, col=col, r=0.2, h=0.3)
                A.rect(uu - 0.004, zb + hv, uu + w + 0.004, zb + hv + 0.018, col=(200, 190, 170), r=0.3, h=0.35)
                A.rect(uu + 0.01, zb + hv * 0.3, uu + w - 0.01, zb + hv * 0.7, col=(214, 206, 188), r=0.3, h=0.3)
            else:                                         # pila di ciotole (svasate)
                w = rng.uniform(0.11, 0.14)
                if uu + w > u1 - 0.22:
                    break
                n = int(rng.integers(3, 5))
                bcol = ((236, 233, 226), PAL[1], (236, 233, 226))[int(rng.integers(3))]   # ciotole bianche o in terracotta
                cu = uu + w / 2
                for i in range(n):
                    za = zb + i * 0.04
                    _shape(A, uu, za, uu + w, za + 0.045,
                           lambda U, V, za=za: np.abs(U - cu) < w / 2 * (0.6 + 0.4 * np.clip((V - za) / 0.045, 0, 1)),
                           bcol, r=0.25, h=0.3, shade=lambda U, V, za=za: 0.72 + 0.28 * ((V - za) < 0.036))
            uu += w + rng.uniform(0.03, 0.07)
    A.rect(u0, v1 - 0.08, u1, v1, col=COL["antracite"], h=0.3)


def make(out_dir=TEXDIR, base=BASE_V2, clean=True):
    """Copia di morin_ristorante_c.make_textures (senza la tenda) con _bar parametrico."""
    A = _Atl()
    p = PPM
    S = 4 * p
    var, hgt = _plaster_tile(S, 71)
    base_ = _c(COL["intonaco"])[None, None] * (1 + var)[..., None]
    z = (np.arange(S, dtype=np.float32)[::-1] + 0.5) / p
    zz = np.broadcast_to(z[:, None], (S, S))
    zt = 0.32 + 0.006 * _noise(1, S, 6, 9)[0][None, :]
    zoc = zz < zt
    zc = _c(COL["zoccolo"])[None, None] * (1 + 0.6 * var)[..., None]
    base_ = np.where(zoc[..., None], zc, base_)
    spl = np.clip((0.75 - zz) / 0.45, 0, 1) * (zz >= zt) * np.clip(0.5 + 0.5 * _noise(S, S, 5, 12), 0, 1) * 0.18
    col1d = np.clip(_noise(1, S, 2.5, 13)[0] - 0.6, 0, None)
    drip = np.clip((zz - 2.7) / 0.9, 0, 1) ** 2 * col1d[None, :] * 0.22 * np.clip(0.6 + 0.4 * _noise(S, S, 20, 14), 0, 1)
    dirt = _c((150, 140, 124))[None, None]
    k = (spl + drip)[..., None]
    base_ = base_ * (1 - k) + dirt * k
    s = A.sl(*R_PLASTER)
    A.D[s] = np.clip(base_, 0, 1)
    A.H[s] = hgt
    A.R[s] = np.clip(0.88 + 0.03 * _noise(S, S, 4, 15) - 0.1 * zoc, 0.6, 0.95)
    u0, v0, u1, v1 = R_GRID
    _glass(A, u0, v0, u1, v1, seed=3, frame=_c(COL["bianco_vern"]), fw=0.065, cols=3, rows=4, mull=0.03, interior="tenda")
    u0, v0, u1, v1 = R_GLASS
    _glass(A, u0, v0, u1, v1, seed=5, frame=_c(COL["antracite"]), fw=0.06, cols=2, rows=1, mull=0.05, interior="sala",
           kick=0.30, transom=2.08, metal=True)
    u0, v0, u1, v1 = R_DOOR
    A.rect(u0, v0, u1, v1, col=(226, 226, 222), h=0.0, r=0.5)
    for k_ in range(10):
        vv = v0 + 0.15 + k_ * 0.2
        A.rect(u0 + 0.05, vv, u1 - 0.05, vv + 0.012, mul=0.82, h=-0.4)
    A.rect(u0, v0, u0 + 0.04, v1, col=COL["antracite"], h=0.5, r=0.5, m=0.6)
    A.rect(u1 - 0.04, v0, u1, v1, col=COL["antracite"], h=0.5, r=0.5, m=0.6)
    A.rect(u0, v1 - 0.04, u1, v1, col=COL["antracite"], h=0.5, r=0.5, m=0.6)
    A.rect(u1 - 0.17, v0 + 1.0, u1 - 0.08, v0 + 1.04, col=COL["alluminio"], h=1.5, r=0.3, m=0.9)
    _bar(A, *R_BAR, clean=clean)
    _board(A, *R_BOARD)
    rng = np.random.default_rng(31)
    for name, (a, b, c, d) in SW.items():
        col = COL.get(name, (200, 200, 200))
        s = A.sl(a, b, c, d)
        h_, w_ = A.D[s].shape[:2]
        n1 = _noise(h_, w_, 6, int(rng.integers(1e6))) * 0.04 + _noise(h_, w_, 1, int(rng.integers(1e6))) * 0.025
        A.D[s] = np.clip(_c(col)[None, None] * (1 + n1)[..., None], 0, 1)
        r_, m_ = SW_ROUGH.get(name, (0.85, 0.0))
        A.R[s] = r_ + 0.05 * n1 / 0.05
        A.M[s] = m_
        A.H[s] = n1 * 3
    for name in ("teak", "legno_chiaro", "cornice_lav", "tronco_palma"):
        s = A.sl(*SW[name])
        h_, w_ = A.D[s].shape[:2]
        rr = np.random.default_rng(len(name)).standard_normal((h_, 1)).astype(np.float32)
        rr = np.repeat(tp.blur(np.repeat(rr, 8, 1), 1.2)[:, :1], w_, 1)
        rr += 0.3 * _noise(h_, w_, 3, len(name) + 1)
        A.D[s] *= (1 + 0.10 * np.clip(rr, -2.5, 2.5))[..., None]
        A.H[s] = rr * 0.4
    s = A.sl(*SW["griglia_ac"])
    h_, w_ = A.D[s].shape[:2]
    yy, xx = np.mgrid[0:h_, 0:w_]
    rr = np.hypot(yy - h_ / 2, xx - w_ / 2) / (h_ / 2)
    ring = (np.sin(rr * 40) > 0.3) & (rr < 0.9)
    A.D[s] = np.where(ring[..., None], _c((70, 72, 74)), _c((200, 202, 200)))
    A.H[s] = np.where(ring, -0.8, 0.0)
    A.M[s] = 0.3
    s = A.sl(*SW["fibra_palma"])
    h_, w_ = A.D[s].shape[:2]
    yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
    f = np.sin((xx + yy) * 0.35) * np.sin((xx - yy) * 0.35)
    A.D[s] *= (1 + 0.18 * f + 0.1 * _noise(h_, w_, 1.5, 77))[..., None]
    A.H[s] = f
    D = np.clip(A.D, 0, 1)
    N = tp.normal_dx(tp.blur(A.H, 0.8), 1.2)
    ao = np.clip(1 - 0.4 * np.maximum(tp.blur(A.H, 6) - A.H, 0), 0.5, 1)
    ORM = np.dstack([ao, np.clip(A.R, 0.04, 1), np.clip(A.M, 0, 1)])
    os.makedirs(out_dir, exist_ok=True)
    if clean and base == "T_Molo_RistoranteC" and os.path.normcase(out_dir) == os.path.normcase(TEXDIR):
        raise RuntimeError("non sovrascrivo l'originale")
    out = []
    for k_, a in (("D", D), ("N", N), ("ORM", ORM)):
        pth = f"{out_dir}/{base}_{k_}.png"
        tp.save(a, pth)
        out.append(pth)
    return out
