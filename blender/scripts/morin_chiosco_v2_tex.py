"""morin_chiosco_v2_tex.py — SOLO texture del chiosco della passeggiata (v1), versione v2 (2026-11-24, moderazione Epic 1.15.4).

Rigenera l'atlante T_Morin_Chiosco (2048, stesso layout UV di morin_chiosco.RC) con le mensole della vetrina senza bottiglie:
al loro posto barattoli bassi, vaschette e pile di tazze, nella stessa palette. Tutto il resto e' il codice di
morin_chiosco._facade / make_tex_chiosco con gli stessi seed: le altre regioni escono identiche.
Non costruisce mesh, non esporta FBX, non tocca i .blend. L'atlante T_Morin_Dehors non si rifa' (pulito).

Esegui in Blender (sys.path con blender/scripts):
    import morin_chiosco_v2_tex as t2; importlib.reload(t2)
    t2.make()                              # -> blender/textures/chiosco/T_Morin_Chiosco_v2_D/N/ORM.png
    t2.make(out_dir=..., clean=False)      # riproduce l'originale (controllo di determinismo)
"""
import os

import numpy as np

import morin_chiosco as mc
import morin_molo as mm
import morin_texphoto as tp
from morin_chiosco import Atlas, RC, CREMA, BIANCO, CH_H, Z_BANCO, Z_VETRO0, Z_VETRO1, _c, _px

TEXDIR = mc.TEXDIR
BASE_V2 = "T_Morin_Chiosco_v2"
PAL = [(38, 92, 52), (150, 85, 25), (175, 185, 175), (120, 30, 35), (60, 60, 120), (210, 190, 90)]


def _shelves_orig(D, v, U, Z, rng):
    for zs in (1.45, 1.86):
        sh = v & (np.abs(Z - zs) < 0.012)
        D[sh] = _c((176, 170, 160))
        u = 0.2
        while u < 3.76:
            w = rng.uniform(0.045, 0.08)
            hgt = rng.uniform(0.15, 0.26)
            if rng.random() < 0.3 and abs(u - 4 / 3) > 0.1 and abs(u - 8 / 3) > 0.1:
                col = _c(PAL[rng.integers(0, 6)])
                neck = hgt * 0.35
                b = v & (Z > zs + 0.012) & (Z < zs + hgt) & (np.abs(U - u - w / 2) < w / 2)
                b &= (Z < zs + hgt - neck) | (np.abs(U - u - w / 2) < w * 0.18)
                D[b] = col[None, :] * (0.8 + 0.6 * (np.abs(U[b] - u - w * 0.3) < w * 0.12))[:, None]
                lab = b & (np.abs(Z - zs - hgt * 0.35) < hgt * 0.12)
                D[lab] = _c((225, 215, 195)) * rng.uniform(0.8, 1.0)
            u += w + rng.uniform(0.02, 0.06)


def _shelves_v2(D, v, U, Z, rng):
    """Mensole con barattoli bassi e larghi, vaschette e pile di tazze: nessuna sagoma con collo."""
    for zs in (1.45, 1.86):
        sh = v & (np.abs(Z - zs) < 0.012)
        D[sh] = _c((176, 170, 160))
        z0 = zs + 0.012
        u = 0.2
        while u < 3.70:
            kind = int(rng.integers(0, 3))
            w = (rng.uniform(0.09, 0.13), rng.uniform(0.12, 0.16), rng.uniform(0.07, 0.09))[kind]
            put = rng.random() < 0.35 and abs(u + w / 2 - 4 / 3) > 0.1 + w / 2 and abs(u + w / 2 - 8 / 3) > 0.1 + w / 2 \
                and u + w < 3.76
            if put:
                cu = u + w / 2
                col = _c(PAL[rng.integers(0, 6)])
                if kind == 0:                         # barattolo basso con coperchio chiaro ed etichetta
                    h = rng.uniform(0.08, 0.11)
                    b = v & (Z > z0) & (Z < z0 + h) & (np.abs(U - cu) < w / 2)
                    D[b] = col[None, :] * (0.8 + 0.6 * (np.abs(U[b] - u - w * 0.3) < w * 0.08))[:, None]
                    lid = v & (Z >= z0 + h) & (Z < z0 + h + 0.02) & (np.abs(U - cu) < w / 2 + 0.005)
                    D[lid] = _c((205, 200, 190))
                    lab = b & (np.abs(Z - z0 - h * 0.5) < h * 0.2) & (np.abs(U - cu) < w * 0.42)
                    D[lab] = _c((225, 215, 195)) * rng.uniform(0.8, 1.0)
                elif kind == 1:                       # vaschetta larga e bassa
                    h = rng.uniform(0.06, 0.08)
                    b = v & (Z > z0) & (Z < z0 + h) & (np.abs(U - cu) < w / 2 * (0.86 + 0.14 * (Z - z0) / h))
                    D[b] = col[None, :] * (0.85 + 0.4 * (np.abs(U[b] - u - w * 0.3) < w * 0.07))[:, None]
                    rim = b & (Z > z0 + h - 0.01)
                    D[rim] = col * 0.7
                else:                                 # pila di 3-4 tazze bianche
                    n = int(rng.integers(3, 5))
                    for i in range(n):
                        za = z0 + i * 0.045
                        b = v & (Z > za) & (Z < za + 0.05) & (np.abs(U - cu) < w / 2 * (0.75 + 0.25 * (Z - za) / 0.05))
                        D[b] = _c((232, 228, 220)) * (0.85 + 0.2 * (np.abs(U[b] - u - w * 0.3) < w * 0.08))[:, None]
                        rim = b & (Z > za + 0.042)
                        D[rim] = _c((176, 170, 160))
            u += w + rng.uniform(0.03, 0.08)


def _facade(A, r, seed, back=False, clean=True):
    """Copia di morin_chiosco._facade con le mensole parametriche."""
    y0, y1, x0, x1 = A.fill(r, CREMA, 0.75, seed=seed, var=0.025)
    hh, ww = y1 - y0, x1 - x0
    ux = (np.arange(ww) + 0.5) / ww * 4.0
    z = (hh - 1 - np.arange(hh) + 0.5) / hh * CH_H
    U, Z = np.meshgrid(ux, z)
    D = A.D[y0:y1, x0:x1]
    H = A.H[y0:y1, x0:x1]
    R = A.R[y0:y1, x0:x1]
    rng = np.random.default_rng(seed)
    D *= (1 - 0.22 * np.exp(-Z / 0.18))[..., None]
    D *= (1 - 0.10 * np.exp(-(CH_H - Z) / 0.08))[..., None]
    zoc = Z < 0.12
    D[zoc] = _c((150, 141, 126)) * (1 + 0.05 * mm._noise(hh, ww, 2, seed + 3)[zoc])[:, None]
    H[zoc] += 0.4
    pw = 4.0 / ww * 1.5
    seam = ((np.abs(U - np.round(U)) < pw) & (Z < Z_BANCO)) | (np.abs(Z - 0.12) < 0.006) | (np.abs(Z - Z_VETRO1) < 0.006)
    D[seam] *= 0.72
    H[seam] -= 0.6
    if back:
        door = (np.abs(U - 2.0) < 0.5) & (Z < 2.1)
        D[door] = _c((128, 134, 128))
        R[door] = 0.45
        fr = door & ((np.abs(np.abs(U - 2.0) - 0.5) < 0.02) | (np.abs(Z - 2.1) < 0.02))
        D[fr] = _c((90, 92, 90))
        slat = door & (Z > 0.15) & (Z < 0.5) & (np.mod(Z, 0.04) < 0.018) & (np.abs(U - 2.0) < 0.38)
        D[slat] *= 0.6
        H[slat] -= 0.5
        han = (np.abs(U - 2.38) < 0.012) & (np.abs(Z - 1.05) < 0.1)
        D[han] = _c((190, 190, 190))
        win = (np.abs(U - 3.3) < 0.3) & (np.abs(Z - 1.7) < 0.3)
        D[win] = _c((150, 160, 165)) * (1 + 0.03 * mm._noise(hh, ww, 6, seed)[win])[:, None]
        R[win] = 0.15
        wfr = win & ((np.abs(np.abs(U - 3.3) - 0.3) < 0.025) | (np.abs(np.abs(Z - 1.7) - 0.3) < 0.025))
        D[wfr] = _c((205, 200, 190))
        H[win & ~wfr] -= 0.5
        return
    v = (Z > Z_VETRO0) & (Z < Z_VETRO1) & (U > 0.16) & (U < 3.84)
    zz = (Z - Z_VETRO0) / (Z_VETRO1 - Z_VETRO0)
    inside = _c((52, 40, 33))[None, None, :] * (0.7 + 0.8 * zz)[..., None]
    D[v] = inside[v]
    R[v] = 0.06
    H[v] -= 0.3
    (_shelves_v2 if clean else _shelves_orig)(D, v, U, Z, rng)
    mb = v & (Z > 2.12) & (Z < 2.25)
    D[mb] = _c((226, 186, 220))
    txt = mb & (np.abs(np.mod(Z - 2.12, 0.04) - 0.02) < 0.005) & (np.mod(U * 7.3 + np.floor(Z * 25) * 0.37, 1.0) < 0.7)
    D[txt] = _c((120, 70, 110))
    refl = 0.5 + 0.5 * np.sin((U + Z * 0.9) * 2.4)
    D[v] = D[v] * 0.85 + _c((150, 165, 180))[None, :] * (0.18 * refl[v])[:, None]
    fr = (Z > Z_VETRO0 - 0.01) & (Z < Z_VETRO1) & ~((Z > Z_VETRO0 + 0.03) & (Z < Z_VETRO1 - 0.03) & (U > 0.19) & (U < 3.81))
    D[fr] = _c((205, 200, 190))
    R[fr] = 0.4


def make(out_dir=TEXDIR, base=BASE_V2, clean=True):
    A = Atlas()
    _facade(A, RC["front"], 11, clean=clean)
    _facade(A, RC["back"], 12, back=True, clean=clean)
    A.fill(RC["white"], BIANCO, 0.55, seed=13, var=0.015)
    y0, y1, x0, x1 = _px(RC["white"])
    A.D[y0:y1, x0:x1] *= (1 + 0.02 * mm._noise(1, x1 - x0, 1.5, 5))[..., None]
    A.fill(RC["steel"], (168, 170, 172), 0.32, metal=0.9, seed=14, var=0.02, sigma=1.0)
    A.fill(RC["counter"], (208, 205, 198), 0.35, seed=15, var=0.05, sigma=1.0)
    A.fill(RC["sign"], (246, 246, 243), 0.3, seed=16, var=0.01)
    A.fill(RC["crema"], CREMA, 0.75, seed=17, var=0.025)
    A.fill(RC["dark"], (60, 62, 65), 0.5, metal=0.6, seed=18, var=0.02)
    # salvataggio (come Atlas.save, nstr 2,0, nella cartella richiesta)
    A.H = A.H.astype(np.float32)
    nrm, ao = mm._normal_ao(A.H, 2.0)
    os.makedirs(out_dir, exist_ok=True)
    out = [f"{out_dir}/{base}_{k}.png" for k in ("D", "N", "ORM")]
    if clean and base == "T_Morin_Chiosco" and os.path.normcase(out_dir) == os.path.normcase(TEXDIR):
        raise RuntimeError("non sovrascrivo l'originale")
    tp.save(np.clip(A.D, 0, 1), out[0])
    tp.save(nrm, out[1])
    tp.save(mm._orm(ao, np.clip(A.R, 0.04, 1), A.M), out[2])
    return out
