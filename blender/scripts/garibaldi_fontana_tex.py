"""garibaldi_fontana_tex.py — texture e materiali della Fontana del Dialogo (2026-11-25).

Texture PBR 2048 px (D sRGB JPG, ORM JPG, N PNG DirectX) in blender/textures/garibaldi/.
Struttura procedurale (venature, lastre, archi di cubetti, atlante) + colore e variazione presi da ritagli delle foto web
della fontana (marca [WEB] in docs/CREDITS.md; autorizzazione dell'utente 2026-11-25). Ritagli usati (pixel, origine in alto a sx):
  W2 `fontana-del-dialogo-piazza (1).jpg`  vela di destra (575,430)-(745,690): marmo, venature e macchie           -> Marmo
  W9 `piazza-garibaldi-la-spezia.jpg`      superficie dell'uovo (585,470)-(680,615)                                  -> Marmo (tinta)
                                           muro a lastre (320,738)-(600,778): tinta, colature                       -> MarmoLastre
                                           cordolo scuro (300,800)-(600,814)                                          -> PietraScura (tinta)
  W6 `piazza-garibaldi-4713.jpg`           cubetti della piattaforma (330,540)-(620,598)                             -> CubettiMarmo (tinte)
                                           anello beige (250,380)-(550,392)                                           -> atlante, TRAV (tinta)
Niente W1 (metadati "All rights reserved" di un portale immobiliare) ne' W3 (filigrana). Nessuna persona ne' insegna nei ritagli.

    import garibaldi_fontana_tex as gft; importlib.reload(gft)
    gft.make_all(); gft.build_materials()
"""
import math
import os

import bpy
import numpy as np

import morin_texphoto as tp

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
TEXDIR = PROJ + "/blender/textures/garibaldi"
FOTO = PROJ + "/ref/foto/piazza_garibaldi"
W2 = FOTO + "/fontana-del-dialogo-piazza (1).jpg"
W6 = FOTO + "/piazza-garibaldi-4713.jpg"
W9 = FOTO + "/piazza-garibaldi-la-spezia.jpg"
S = 2048

_cache = {}


def photo(path):
    if path not in _cache:
        _cache[path] = tp.load(path)[..., :3]
    return _cache[path]


def crop(path, x0, y0, x1, y1):
    return photo(path)[y0:y1, x0:x1].copy()


def _c(rgb):
    return np.asarray(rgb, np.float32) / 255.0


def noise(h, w, sigma, seed):
    r = np.random.default_rng(seed).standard_normal((h, w)).astype(np.float32)
    r = tp.blur(r, sigma)
    r -= r.mean()
    return r / (r.std() + 1e-6)


def save_jpg(a, path, quality=92):
    a = np.clip(np.asarray(a, np.float32), 0, 1)
    if a.ndim == 2:
        a = np.dstack([a, a, a])
    h, w = a.shape[:2]
    im = bpy.data.images.new("_tmp_jpg", w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([a[::-1], np.ones((h, w, 1), np.float32)]).astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = "JPEG"
    im.save(quality=quality)
    bpy.data.images.remove(im)


def save_set(name, D, H, R, M=None, AO=None, nstr=4.0):
    os.makedirs(TEXDIR, exist_ok=True)
    save_jpg(D, f"{TEXDIR}/{name}_D.jpg")
    tp.save(tp.normal_dx(H, nstr), f"{TEXDIR}/{name}_N.png")
    if AO is None:
        AO = np.clip(1.0 - np.maximum(0, tp.blur(H, 6) - H) * 3.0, 0.4, 1.0)
    M = np.zeros_like(H) if M is None else M
    save_jpg(np.dstack([AO, np.clip(R, 0.02, 1), M]), f"{TEXDIR}/{name}_ORM.jpg")


def photo_detail(path, box, W, H, sigma_lo=12.0):
    """Dettaglio fotografico tileable: ritaglio, delight, splat-synth fino a W x H, normalizzato attorno a 1 (luminanza)."""
    c = crop(path, *box)
    c = tp.delight(c, sigma=max(4.0, min(c.shape[:2]) / 4))
    src = tp.resize(c, c.shape[1] * 3, c.shape[0] * 3)
    patch = int(min(src.shape[:2]) * 0.8)
    syn = tp.splat_synth(src, max(W, H), patch, n=int((max(W, H) / patch) ** 2 * 6) + 8, seed=7)
    syn = tp.resize(syn, W, H)
    L = tp.lum(syn)
    return L / (tp.blur(L, sigma_lo) + 1e-3), syn


# ---------------------------------------------------------------------------------------------------------------------------------
# Marmo di Carrara satinato, tile 2 x 2 m
# ---------------------------------------------------------------------------------------------------------------------------------
def make_marmo(n=S, name="T_Garibaldi_Marmo", tgt_rgb=(224, 221, 213), rough=0.38):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    u, v = xx / n, yy / n
    base = (photo(W2)[430:690, 575:745].reshape(-1, 3).mean(0) * 0.5 + photo(W9)[470:615, 585:680].reshape(-1, 3).mean(0) * 0.5)
    # albedo del marmo: bordo-sedile bianco-grigio caldo satinato [F W6, W9]; scultura avorio-beige (v3, make_marmo_scultura)
    tgt = _c(tgt_rgb)
    tint = base / (base.mean() + 1e-6)
    col = np.clip(tgt * (0.85 + 0.15 * tint), 0, 1)
    veins = np.zeros((n, n), np.float32)
    for k, (kx, ky, amp, sharp, wt, seed) in enumerate(((1, 2, 2.6, 30, 0.55, 1), (2, -1, 2.0, 45, 0.35, 2), (3, 1, 3.0, 60, 0.25, 3),
                                                       (1, -3, 2.4, 80, 0.18, 4))):
        warp = noise(n, n, 90, 10 + seed) * amp + noise(n, n, 25, 20 + seed) * amp * 0.25
        ph = 2 * math.pi * (kx * u + ky * v) + warp
        line = np.exp(-(np.sin(ph) * sharp) ** 2)
        # le venature si interrompono e cambiano intensita'
        gate = np.clip(noise(n, n, 140, 30 + seed) * 0.8 + 0.3, 0, 1)
        veins = np.maximum(veins, line * gate * wt)
    veins = tp.blur(veins, 0.8)
    cloud = noise(n, n, 160, 41) * 0.025 + noise(n, n, 40, 42) * 0.015 + noise(n, n, 6, 43) * 0.008
    det, _ = photo_detail(W2, (575, 430, 745, 690), n, n, 10.0)
    det = np.clip(det, 0.85, 1.15)
    L = (1.0 + cloud) * (1.0 - veins * 0.32) * (1.0 + (det - 1.0) * 0.35)
    D = col[None, None, :] * L[..., None]
    D[..., 0] *= 1.0 - veins * 0.03          # venature grigio-azzurre
    H = 0.5 + cloud * 0.5 - veins * 0.05
    R = np.clip(rough + noise(n, n, 60, 44) * 0.03 + veins * 0.06, 0, 1)   # levigato opaco/satinato
    AO = np.ones((n, n), np.float32)
    save_set(name, D, H, R, AO=AO, nstr=1.0)


def make_marmo_scultura(n=S):
    """v3: la scultura e' avorio-beige caldo [F W6, W8, W10], non bianco freddo; materiale a parte M_Garibaldi_MarmoScultura."""
    make_marmo(n, "T_Garibaldi_MarmoScultura", (226, 210, 182), 0.34)


# ---------------------------------------------------------------------------------------------------------------------------------
# Muro a lastre verticali 0,25 x 0,48: tile 4 m x 0,5 m (2048 x 256), 16 lastre, patina, colature, biofilm al piede
# ---------------------------------------------------------------------------------------------------------------------------------
def make_lastre(w=S, h=256):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    um = xx / w * 4.0                 # metri lungo il muro
    vm = (h - 1 - yy) / h * 0.5       # metri dal piede (v verso l'alto)
    slab = np.floor(um / 0.25).astype(int)
    fu = um / 0.25 - slab
    rng = np.random.default_rng(5)
    tone = rng.uniform(-1, 1, 16).astype(np.float32)[slab % 16]
    beige = (rng.uniform(0, 1, 16) > 0.8).astype(np.float32)[slab % 16]
    wall = photo(W9)[738:778, 320:600].reshape(-1, 3).mean(0)
    base = _c((224, 223, 217)) * (0.94 + 0.06 * wall / (wall.mean() + 1e-6))   # v3: bianco-grigio chiaro [F W6, W9]
    n1 = noise(h, w, 20, 51)
    L = 1.0 + tone * 0.045 + n1 * 0.02 + noise(h, w, 3, 52) * 0.01
    D = base[None, None, :] * L[..., None]
    D = D * (1 - beige[..., None] * 0.08) + beige[..., None] * _c((214, 200, 170)) * 0.08
    # colature scure verticali dal bordo (in alto), patina grigia
    streak_x = noise(1, w, 3, 53)[0]
    streak = np.clip(streak_x * 0.9 - 0.6, 0, 1)[None, :] * np.clip((vm - 0.05) / 0.45, 0, 1) ** 0.6
    streak = tp.blur(streak.astype(np.float32), 1.2)
    D *= (1 - streak[..., None] * 0.22)
    grey = np.clip(0.5 - vm / 0.5 + noise(h, w, 30, 54) * 0.15, 0, 1) * 0.12
    D *= (1 - grey[..., None])
    # v3: patina grigio-bruna al piede (2-4 cm), leggera: nelle foto il muro e' chiaro fino al gradino [F W6, W9]
    foot = np.clip((0.035 + noise(h, w, 15, 55)[:, :] * 0.012 - vm) / 0.03, 0, 1)
    bio = _c((120, 116, 104))
    D = D * (1 - foot[..., None] * 0.45) + bio * foot[..., None] * 0.45
    # giunti verticali sottili e giunto orizzontale in alto (sotto il toro)
    dj = np.minimum(fu, 1 - fu) * 0.25
    joint = np.clip(1 - dj / 0.0025, 0, 1)
    D *= (1 - joint[..., None] * 0.45)
    H = 0.6 - joint * 0.5 + n1 * 0.03
    R = np.clip(0.55 + foot * 0.2 - streak * 0.1 + n1 * 0.03, 0, 1)
    AO = np.clip(1 - joint * 0.5, 0, 1)
    save_set("T_Garibaldi_MarmoLastre", D, H, R, AO=AO, nstr=3.0)


# ---------------------------------------------------------------------------------------------------------------------------------
# Cubetti di marmo bianco e grigio ad archi piccoli (corda 0,65 m, cubetti ~9 cm): tile 2 x 2 m
# ---------------------------------------------------------------------------------------------------------------------------------
def make_cubetti_marmo(n=S):
    L = 2.0
    ppm = n / L
    W = 2.0 / 3.0                 # corda dell'arco: 3 archi per tile
    Rr = W * 0.72
    s = 0.09
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    u = xx / ppm
    v = (n - 1 - yy) / ppm
    found = np.zeros((n, n), bool)
    rr = np.zeros((n, n), np.float32)
    th = np.zeros((n, n), np.float32)
    cid = np.zeros((n, n), np.int32)
    j0 = np.floor(v / (W / 2)).astype(np.int32)
    nrow = int(round(L / (W / 2)))
    ncol = int(round(L / W))
    for k in range(0, 4):
        j = j0 - k
        cy = j * (W / 2)
        par = np.mod(j, 2)
        for di in (-1, 0, 1):
            i = np.floor((u - par * W / 2) / W).astype(np.int32) + di
            cx = i * W + par * W / 2
            dx, dy = u - cx, v - cy
            d = np.sqrt(dx * dx + dy * dy)
            take = (~found) & (d < Rr) & (dy >= 0)
            rr = np.where(take, d, rr)
            th = np.where(take, np.arctan2(dy, dx), th)
            cid = np.where(take, (np.mod(j, nrow) * 7 + np.mod(i, ncol) * 3), cid)
            found |= take
    ring = np.floor(rr / s)
    fr = rr / s - ring
    arc = th * (ring + 0.5)
    jit = np.random.default_rng(61).uniform(0, 1, 5000).astype(np.float32)
    jj = jit[(ring.astype(int) * 37 + cid * 11) % 5000]
    stone = np.floor(arc + jj)
    fa = arc + jj - stone
    dj = np.minimum(np.minimum(fr, 1 - fr), np.minimum(fa, 1 - fa)) * s
    Hh = np.clip(dj / 0.008, 0, 1) ** 0.7
    sid = ((ring.astype(np.int64) * 131 + stone.astype(np.int64) * 17 + cid * 7) % 997).astype(int)
    rng = np.random.default_rng(62)
    kind = rng.uniform(0, 1, 997).astype(np.float32)[sid]
    tone = rng.uniform(-1, 1, 997).astype(np.float32)[sid]
    # tinte dalle foto (W6): bianco, grigio chiaro, qualche grigio medio
    ph = photo(W6)[540:598, 330:620].reshape(-1, 3)
    pm = ph.mean(0)
    white = _c((222, 221, 215)) * (0.92 + 0.08 * pm / (pm.mean() + 1e-6))
    lgrey = _c((182, 182, 178))
    mgrey = _c((140, 140, 138))
    col = np.where(kind[..., None] < 0.55, white, np.where(kind[..., None] < 0.88, lgrey, mgrey))
    grout = _c((88, 86, 80))
    lum = 1.0 + tone * 0.06 + noise(n, n, 0.8, 63) * 0.04
    D = col * lum[..., None]
    D = D * Hh[..., None] + grout * (1 - Hh[..., None])
    # sporco e muschio in qualche fuga
    moss = np.clip(noise(n, n, 40, 64) - 1.3, 0, 1) * (1 - Hh)
    D = D * (1 - moss[..., None]) + _c((70, 80, 50)) * moss[..., None]
    dome = np.sin(np.clip(fr, 0, 1) * np.pi) * np.sin(np.clip(fa, 0, 1) * np.pi)
    Hn = Hh * 0.6 + dome * 0.3 + noise(n, n, 1.5, 65) * 0.03
    R = np.clip(0.55 + tone * 0.05 + (1 - Hh) * 0.3, 0, 1)
    AO = np.clip(0.5 + 0.5 * Hh, 0.4, 1)
    save_set("T_Garibaldi_CubettiMarmo", D, Hn, R, AO=AO, nstr=5.0)


# ---------------------------------------------------------------------------------------------------------------------------------
# Pietra scura del cordolo (luserna scura / basalto), tile 1 m
# ---------------------------------------------------------------------------------------------------------------------------------
def make_pietra_scura(n=S):
    pm = photo(W9)[800:814, 300:600].reshape(-1, 3).mean(0)
    base = np.clip(_c((96, 95, 94)) * (0.85 + 0.15 * pm / (pm.mean() + 1e-6)), 0, 1)
    g1 = noise(n, n, 1.2, 71)
    g2 = noise(n, n, 6, 72)
    g3 = noise(n, n, 60, 73)
    L = 1.0 + g1 * 0.07 + g2 * 0.05 + g3 * 0.06
    D = base * L[..., None]
    mica = np.clip(g1 - 2.2, 0, 1)
    D += mica[..., None] * 0.12
    H = 0.5 + g1 * 0.08 + g2 * 0.1
    R = np.clip(0.62 - mica * 0.2 + g3 * 0.04, 0, 1)
    save_set("T_Garibaldi_PietraScura", D, H, R, nstr=2.0)


# ---------------------------------------------------------------------------------------------------------------------------------
# Atlante dettagli (regioni come garibaldi_fontana.AT)
# ---------------------------------------------------------------------------------------------------------------------------------
def make_dettagli(n=S):
    import garibaldi_fontana as gfo
    D = np.zeros((n, n, 3), np.float32)
    H = np.full((n, n), 0.5, np.float32)
    R = np.full((n, n), 0.6, np.float32)
    M = np.zeros((n, n), np.float32)
    AO = np.ones((n, n), np.float32)

    def reg(name):
        u0, v0, u1, v1 = gfo.AT[name]
        y0, y1 = int(round((1 - v1) * n)), int(round((1 - v0) * n))
        x0, x1 = int(round(u0 * n)), int(round(u1 * n))
        return slice(y0, y1), slice(x0, x1), y1 - y0, x1 - x0

    # FONDO: intonaco/marmo chiaro della vasca con chiazze
    ys, xs, h, w = reg("FONDO")
    f = 1.0 + noise(h, w, 40, 81) * 0.05 + noise(h, w, 4, 82) * 0.02
    blot = np.clip(noise(h, w, 25, 83) - 0.9, 0, 1) * 0.35
    D[ys, xs] = _c((200, 202, 196)) * f[..., None] * (1 - blot[..., None]) + _c((120, 130, 110)) * blot[..., None]
    R[ys, xs] = 0.7
    # PANNELLO: bronzo brunito-ruggine con cornice, senza scritte
    ys, xs, h, w = reg("PANNELLO")
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fr = np.minimum(np.minimum(xx, w - 1 - xx) / w * 1.35, np.minimum(yy, h - 1 - yy) / h * 0.48)
    rim = (fr < 0.025).astype(np.float32)
    rust = np.clip(noise(h, w, 8, 84) * 0.6 + 0.2, 0, 1)
    streak = np.clip(noise(1, w, 2, 85)[0] - 0.8, 0, 1)[None, :] * (yy / h)
    col = _c((96, 62, 40)) * (1 - rust[..., None] * 0.3) + _c((140, 82, 42)) * rust[..., None] * 0.3
    col *= (1 - streak[..., None] * 0.3)
    D[ys, xs] = col * (1 - rim[..., None] * 0.25)
    H[ys, xs] = 0.5 + rim * 0.2 + noise(h, w, 2, 86) * 0.03
    R[ys, xs] = 0.55
    M[ys, xs] = 0.5
    # GRIGLIA: ghisa con 12 fessure trasversali (u = 0,8 m, v = 0,2 m)
    ys, xs, h, w = reg("GRIGLIA")
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    um, vm = xx / w * 0.8, (h - 1 - yy) / h * 0.2
    inside = (um > 0.03) & (um < 0.77) & (vm > 0.03) & (vm < 0.17)
    slot = inside & (np.mod(um - 0.03, 0.0617) > 0.022)
    col = np.where(slot[..., None], _c((14, 14, 14)), _c((52, 50, 48)) * (1 + noise(h, w, 3, 87)[..., None] * 0.08))
    D[ys, xs] = col
    H[ys, xs] = np.where(slot, 0.1, 0.6)
    AO[ys, xs] = np.where(slot, 0.2, 1.0)
    R[ys, xs] = 0.6
    M[ys, xs] = np.where(slot, 0.0, 0.6)
    # FARETTO: anello inox (r 0,125-0,09) + vetro verdastro; il riquadro e' 0,26 m
    ys, xs, h, w = reg("FARETTO")
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - w / 2) / w * 0.26, (yy - h / 2) / h * 0.26)
    ring = (r >= 0.09) & (r <= 0.125)
    glass = r < 0.09
    col = np.where(ring[..., None], _c((165, 165, 162)), np.where(glass[..., None], _c((70, 98, 84)), _c((160, 160, 155))))
    hl = np.clip(1 - np.hypot((xx - w * 0.42) / w, (yy - h * 0.42) / h) / 0.08, 0, 1) * glass
    D[ys, xs] = col + hl[..., None] * 0.25
    H[ys, xs] = np.where(ring, 0.65, np.where(glass, 0.45, 0.5))
    R[ys, xs] = np.where(ring, 0.3, np.where(glass, 0.06, 0.6))
    M[ys, xs] = np.where(ring, 1.0, 0.0)
    # ACCIAIO (telaio dei chiusini): spazzolato
    ys, xs, h, w = reg("ACCIAIO")
    D[ys, xs] = _c((140, 140, 136)) * (1 + noise(h, w, 1, 88)[..., None] * 0.04)
    R[ys, xs] = 0.45
    M[ys, xs] = 0.9
    # UGELLO
    ys, xs, h, w = reg("UGELLO")
    D[ys, xs] = _c((34, 34, 34))
    R[ys, xs] = 0.4
    M[ys, xs] = 0.6
    # BOCCHETTA: grigliato scuro 4 x 8
    ys, xs, h, w = reg("BOCCHETTA")
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hole = (np.mod(xx / w * 8, 1) > 0.3) & (np.mod(yy / h * 4, 1) > 0.3)
    D[ys, xs] = np.where(hole[..., None], _c((20, 22, 20)), _c((90, 92, 88)))
    H[ys, xs] = np.where(hole, 0.2, 0.6)
    M[ys, xs] = np.where(hole, 0.0, 0.7)
    # VETRO
    ys, xs, h, w = reg("VETRO")
    D[ys, xs] = _c((70, 98, 84))
    R[ys, xs] = 0.06
    # TRAV: anello beige caldo a bauletto (travertino), striscia su tutta la circonferenza
    ys, xs, h, w = reg("TRAV")
    pm = photo(W6)[380:392, 250:550].reshape(-1, 3).mean(0)
    base = np.clip(_c((206, 182, 142)) * (0.85 + 0.15 * pm / (pm.mean() + 1e-6)), 0, 1)
    t = 1 + noise(h, w, 2, 89) * 0.05 + noise(h, w, 12, 90) * 0.04
    pores = np.clip(noise(h, w, 0.7, 91) - 2.0, 0, 1)
    wet = np.clip((np.arange(h)[:, None] / h - 0.65) / 0.35, 0, 1) * 0.25    # parte bassa bagnata, piu' scura
    D[ys, xs] = base * t[..., None] * (1 - pores[..., None] * 0.3) * (1 - wet[..., None])
    H[ys, xs] = 0.5 - pores * 0.2
    R[ys, xs] = 0.5 - wet * 0.8
    # FILA: una fila di cubetti di marmo (u lungo la circonferenza ~30-39 m, v = 0,10 m)
    ys, xs, h, w = reg("FILA")
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nst = 380
    k = np.floor(xx / w * nst).astype(int)
    fu = xx / w * nst - k
    fv = yy / h
    rng = np.random.default_rng(92)
    kind = rng.uniform(0, 1, nst)[k % nst]
    tone = rng.uniform(-1, 1, nst)[k % nst].astype(np.float32)
    col = np.where(kind[..., None] < 0.6, _c((222, 221, 215)), _c((182, 182, 178))) * (1 + tone[..., None] * 0.05)
    edge = np.clip(np.minimum(np.minimum(fu, 1 - fu) * 6.0, np.minimum(fv, 1 - fv) * 0.6) / 0.06, 0, 1)
    D[ys, xs] = col * edge[..., None] + _c((88, 86, 80)) * (1 - edge[..., None])
    H[ys, xs] = 0.3 + edge * 0.4
    AO[ys, xs] = 0.5 + 0.5 * edge
    R[ys, xs] = 0.55
    save_set("T_Garibaldi_FontanaDettagli", D, H, R, M=M, AO=AO, nstr=3.0)


# ---------------------------------------------------------------------------------------------------------------------------------
# Acqua: normal di piccole increspature, tile 2 m; D turchese pallido [F W2, W6, W9]
# ---------------------------------------------------------------------------------------------------------------------------------
def make_acqua(n=1024):
    h = noise(n, n, 18, 101) * 0.6 + noise(n, n, 6, 102) * 0.3 + noise(n, n, 2.5, 103) * 0.1
    tp.save(tp.normal_dx(h, 0.6), f"{TEXDIR}/T_Garibaldi_Acqua_N.png")
    D = np.ones((n, n, 3), np.float32) * _c((150, 205, 196))
    save_jpg(D * (1 + noise(n, n, 60, 104)[..., None] * 0.03), f"{TEXDIR}/T_Garibaldi_Acqua_D.jpg")
    save_jpg(np.dstack([np.ones((n, n)), np.full((n, n), 0.04), np.zeros((n, n))]), f"{TEXDIR}/T_Garibaldi_Acqua_ORM.jpg")


def make_all():
    make_marmo()
    make_marmo_scultura()
    make_lastre()
    make_cubetti_marmo()
    make_pietra_scura()
    make_dettagli()
    make_acqua()


def build_materials():
    import morin_pav_kit as pk
    T = TEXDIR
    mats = {}
    for name in ("Marmo", "MarmoScultura", "MarmoLastre", "CubettiMarmo", "PietraScura", "FontanaDettagli"):
        mats[name] = pk._pbr_material(f"M_Garibaldi_{name}", f"{T}/T_Garibaldi_{name}_D.jpg", f"{T}/T_Garibaldi_{name}_N.png",
                                      f"{T}/T_Garibaldi_{name}_ORM.jpg")
    # acqua: translucida (in Cycles trasmissione; in UEFN va composto un materiale Translucent con la stessa N)
    m = pk._pbr_material("M_Garibaldi_Acqua", f"{T}/T_Garibaldi_Acqua_D.jpg", f"{T}/T_Garibaldi_Acqua_N.png", f"{T}/T_Garibaldi_Acqua_ORM.jpg")
    b = next(nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    for k, val in (("Transmission Weight", 0.92), ("IOR", 1.33)):
        if k in b.inputs:
            b.inputs[k].default_value = val
    # niente roughness dalla ORM per l'acqua: liscia
    for l in list(m.node_tree.links):
        if l.to_socket == b.inputs["Roughness"]:
            m.node_tree.links.remove(l)
    b.inputs["Roughness"].default_value = 0.03
    mats["Acqua"] = m
    s = bpy.data.materials.get("M_Garibaldi_Schiuma") or bpy.data.materials.new("M_Garibaldi_Schiuma")
    s.use_nodes = True
    sb = next(nd for nd in s.node_tree.nodes if nd.type == "BSDF_PRINCIPLED")
    sb.inputs["Base Color"].default_value = (0.92, 0.95, 0.95, 1)
    sb.inputs["Roughness"].default_value = 0.5
    if "Transmission Weight" in sb.inputs:
        sb.inputs["Transmission Weight"].default_value = 0.3
    mats["Schiuma"] = s
    return mats
