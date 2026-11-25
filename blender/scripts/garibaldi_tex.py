"""garibaldi_tex.py — texture e materiali della Piazza Garibaldi (Morin Rush, 2026-11-25).

Texture procedurali numpy (nessun pixel delle foto): colori di intonaci, persiane, pietre e pavimenti campionati/stimati
dalle catture in ref/foto/piazza_garibaldi/ (vedi docs/CREDITS.md). Tutte PBR: _D (sRGB), _N (DirectX), _ORM (AO, Rough, Metal).

    import garibaldi_tex as gt; importlib.reload(gt)
    gt.make_all()          # scrive blender/textures/garibaldi/*.png
    gt.build_materials()   # crea/aggiorna i materiali M_Garibaldi_*

Materiali
  M_Garibaldi_Intonaco_<Colore>  intonaco tileable 4 x 4 m (UV in metri / 4): D per colore, N e ORM condivisi
  M_Garibaldi_Bugnato_<Pietra>   bugnato a corsi di 0,5 m, tile 4 x 4 m: Arenaria (G), Grigio (E, F)
  M_Garibaldi_Dettagli           atlante 8 x 8 m (256 px/m): finestre, persiane, aperture del piano terra, tasselli di colore
  M_Garibaldi_Ringhiere          atlante 4 x 4 m con alpha (masked, two-sided): ferro battuto, balaustra, ringhiera, luminarie
  M_Garibaldi_Lastre / _Cubetti / _Asfalto   pavimenti tileable (4 m, 3,2 m, 4 m)
"""
import math
import os

import bpy
import numpy as np

import morin_texphoto as tp

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
TEXDIR = PROJ + "/blender/textures/garibaldi"
N = 2048

# ---------------------------------------------------------------------------------------------------------------
# palette (sRGB 0-255) [F] campionata dalle catture SV e corretta a mano per l'albedo (le foto hanno luce e ombra)
# ---------------------------------------------------------------------------------------------------------------
INTONACI = {
    "Bianco": (226, 222, 211),      # A [decisione utente]
    "Avorio": (229, 214, 184),      # B Liberty
    "Rosa": (226, 186, 164),        # C rosa-salmone chiaro
    "Giallo": (228, 205, 150),      # D [S], E3, H2
    "Ocra": (212, 160, 104),        # E1 ocra-albicocca (199,165,129 al sole)
    "Arancio": (210, 138, 96),      # E2 arancio-salmone (197,146,109)
    "Grigio": (198, 192, 178),      # F grigio-beige
    "Paglierino": (222, 205, 160),  # G crema/giallo paglierino
    "Pesca": (220, 170, 120),       # H ocra-pesca
}
BUGNATI = {"Arenaria": (152, 122, 88), "Grigio": (142, 137, 128)}

# atlante Dettagli: regioni (u0, v0, u1, v1) in metri, v verso l'alto, 8 x 8 m
PPM = 256
WIN_W, WIN_H = 1.2, 2.4
WIN_CELLS = ["Persiana_Verde", "Persiana_Arancio", "Persiana_Grigia", "Persiana_Marrone", "Vetro_Bianco", "Vetro_Legno"]
R_WIN = {n: (i * WIN_W, 5.6, (i + 1) * WIN_W, 8.0) for i, n in enumerate(WIN_CELLS)}
R_ARCO_VETRINA = (0.0, 1.2, 2.4, 5.6)       # arco: imposta a ARCO_SPRING dell'altezza della cella
R_ARCO_PORTONE = (2.4, 1.2, 4.4, 5.6)
R_VETRINA = (4.4, 2.4, 6.8, 5.6)
R_SERRANDA = (6.8, 2.4, 8.0, 5.6)
R_PORTONE = (7.2, 5.6, 8.0, 8.0)            # portoncino rettangolare 0,8 x 2,4 (stirato)
R_TEGOLE = (4.4, 1.2, 8.0, 2.4)             # coppi, 3,6 m x 1,2 m (falda: u lungo la gronda, v verso il colmo)
ARCO_SPRING = 0.70                          # frazione dell'altezza della cella dove parte l'arco
SW_NAMES = [["stucco", "pietra", "pietra_scura", "ombra", "ferro", "legno", "vetro", "tenda_bianca",
             "tenda_rossa", "tenda_verde", "tenda_crema", "insegna_verde", "insegna_bianca", "insegna_blu", "insegna_bordeaux", "oro"],
            ["lett_bianca", "lett_nera", "lett_verde", "lett_rossa", "croce", "lamiera", "rame", "marmo",
             "intonaco_scuro", "vetro_cielo", "tenda_righe", "legno_chiaro", "insegna_nera", "insegna_gialla", "lett_blu", "lampada"]]
SW = {}
for _r, _row in enumerate(SW_NAMES):
    for _i, _n in enumerate(_row):
        SW[_n] = (_i * 0.5, 0.6 - 0.6 * _r, _i * 0.5 + 0.5, 1.2 - 0.6 * _r)
SW_COL = {
    "stucco": (232, 228, 216), "pietra": (176, 171, 160), "pietra_scura": (120, 116, 108), "ombra": (150, 146, 138),
    "ferro": (38, 38, 40), "legno": (96, 62, 38), "vetro": (40, 50, 58), "tenda_bianca": (236, 234, 226),
    "tenda_rossa": (170, 38, 42), "tenda_verde": (40, 105, 70), "tenda_crema": (230, 216, 180),
    "insegna_verde": (30, 110, 60), "insegna_bianca": (240, 238, 232), "insegna_blu": (30, 60, 120),
    "insegna_bordeaux": (110, 28, 40), "oro": (200, 160, 70), "lett_bianca": (248, 248, 244), "lett_nera": (25, 25, 25),
    "lett_verde": (20, 140, 60), "lett_rossa": (190, 30, 35), "croce": (40, 200, 90), "lamiera": (130, 132, 134),
    "rame": (120, 80, 50), "marmo": (228, 226, 220), "intonaco_scuro": (150, 140, 125), "vetro_cielo": (110, 130, 150),
    "tenda_righe": (200, 200, 200), "legno_chiaro": (170, 130, 85), "insegna_nera": (30, 30, 32),
    "insegna_gialla": (230, 190, 60), "lett_blu": (35, 70, 150), "lampada": (255, 236, 190),
}
SW_ROUGH = {"ferro": 0.45, "vetro": 0.08, "vetro_cielo": 0.08, "lamiera": 0.5, "rame": 0.5, "marmo": 0.35, "oro": 0.35,
            "lett_bianca": 0.4, "lett_nera": 0.4, "lett_verde": 0.4, "lett_rossa": 0.4, "lett_blu": 0.4, "croce": 0.3,
            "insegna_verde": 0.5, "insegna_bianca": 0.5, "insegna_blu": 0.5, "insegna_bordeaux": 0.5, "insegna_nera": 0.5,
            "insegna_gialla": 0.5, "lampada": 0.3}
SW_METAL = {"ferro": 0.6, "lamiera": 0.7, "rame": 0.6, "oro": 0.8}
PERSIANE = {"Verde": (62, 96, 74), "Arancio": (196, 112, 64), "Grigia": (132, 132, 126), "Marrone": (108, 78, 52)}

# atlante Ringhiere (4 x 4 m, 1024 px): righe da 1 m
R_RING = {"ferro": (0, 3, 4, 4), "balaustra": (0, 2, 4, 3), "semplice": (0, 1, 4, 2), "luminarie": (0, 0, 4, 1)}


# ---------------------------------------------------------------------------------------------------------------
# utilita'
# ---------------------------------------------------------------------------------------------------------------
def _c(rgb):
    return np.asarray(rgb, np.float32) / 255.0


def _noise(h, w, sigma, seed):
    r = np.random.default_rng(seed).standard_normal((h, w)).astype(np.float32)
    r = tp.blur(r, sigma)
    r -= r.mean()
    return r / (r.std() + 1e-6)


def _save_set(name, D, H, R, M=None, AO=None, nstr=4.0, alpha=None):
    os.makedirs(TEXDIR, exist_ok=True)
    h, w = H.shape
    D = np.clip(D, 0, 1)
    if alpha is not None:
        tp.save(np.dstack([D, alpha]), f"{TEXDIR}/{name}_D.png")
    else:
        tp.save(D, f"{TEXDIR}/{name}_D.png")
    tp.save(tp.normal_dx(H, nstr), f"{TEXDIR}/{name}_N.png")
    if AO is None:
        AO = np.clip(1.0 - np.maximum(0, tp.blur(H, 6) - H) * 3.0, 0.4, 1.0)
    M = np.zeros_like(H) if M is None else M
    tp.save(np.dstack([AO, np.clip(R, 0.02, 1), M]), f"{TEXDIR}/{name}_ORM.png")


# ---------------------------------------------------------------------------------------------------------------
# intonaco (tile 4 x 4 m): N e ORM condivisi, D per colore
# ---------------------------------------------------------------------------------------------------------------
def make_intonaco(S=N):
    low = _noise(S, S, 120, 1) * 0.035 + _noise(S, S, 30, 2) * 0.025
    grain = _noise(S, S, 0.9, 3) * 0.03
    hgt = _noise(S, S, 3.0, 4) * 0.30 + _noise(S, S, 1.0, 5) * 0.15 + _noise(S, S, 40, 6) * 0.4
    # piccole cavillature e rappezzi
    rng = np.random.default_rng(7)
    patch = np.zeros((S, S), np.float32)
    for _ in range(26):
        cx, cy, r = rng.integers(0, S), rng.integers(0, S), rng.integers(30, 140)
        yy, xx = np.ogrid[:S, :S]
        dx = (xx - cx + S // 2) % S - S // 2
        dy = (yy - cy + S // 2) % S - S // 2
        patch += np.exp(-(dx * dx + dy * dy) / (2.0 * r * r)) * rng.uniform(-1, 1)
    patch = tp.blur(patch, 2)
    rough = np.clip(0.86 + _noise(S, S, 8, 8) * 0.05, 0, 1)
    AO = np.clip(0.92 + low * 0.8 - np.abs(_noise(S, S, 1.2, 9)) * 0.04, 0.6, 1)
    tp.save(tp.normal_dx(hgt * 0.6 + patch * 0.05, 3.0), f"{TEXDIR}/T_Garibaldi_Intonaco_N.png")
    tp.save(np.dstack([AO, rough, np.zeros_like(rough)]), f"{TEXDIR}/T_Garibaldi_Intonaco_ORM.png")
    # sporco/dilavamento leggero (periodico): macchie piu' scure verso il basso del tile, venature verticali
    streak = tp.blur(np.random.default_rng(11).standard_normal((1, S)).astype(np.float32).repeat(S, 0), 1.0)
    streak = tp.blur(streak, 3)
    streak = (streak - streak.mean()) / (streak.std() + 1e-6)
    vert = tp.blur(_noise(S, S, 2, 12) * 0.3 + streak * 0.7, 0.5)
    for name, col in INTONACI.items():
        base = _c(col)
        lumv = 1.0 + low * 0.55 + grain + patch * 0.02 - np.clip(vert, 0, None) * 0.025
        D = base[None, None, :] * lumv[..., None]
        # leggera variazione di tinta (piu' calda/fredda)
        D[..., 0] *= 1.0 + _noise(S, S, 60, 13) * 0.012
        D[..., 2] *= 1.0 - _noise(S, S, 60, 13) * 0.015
        tp.save(np.clip(D, 0, 1), f"{TEXDIR}/T_Garibaldi_Intonaco_{name}_D.png")


# ---------------------------------------------------------------------------------------------------------------
# bugnato (tile 4 x 4 m, corsi di 0,5 m, conci 0,8-1,6 m, giunti a V profondi)
# ---------------------------------------------------------------------------------------------------------------
def make_bugnato(S=N):
    ppm = S / 4.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rows = 8
    rh = S / rows
    H = np.zeros((S, S), np.float32)
    ids = np.zeros((S, S), np.int32)
    rng = np.random.default_rng(21)
    for r in range(rows):
        y0 = int(r * rh)
        y1 = int((r + 1) * rh)
        # lunghezze dei conci che chiudono il periodo di 4 m
        cuts = [0.0]
        while cuts[-1] < 4.0 - 0.9:
            cuts.append(cuts[-1] + rng.uniform(0.8, 1.5))
        cuts[-1] = 4.0
        off = rng.uniform(0, 4.0)
        band_y = yy[y0:y1] - y0
        dist_y = np.minimum(band_y, (y1 - y0) - 1 - band_y) / ppm
        x_m = (xx[y0:y1] / ppm + off) % 4.0
        dist_x = np.full_like(x_m, 9.0)
        idb = np.zeros_like(x_m, dtype=np.int32)
        for k, c in enumerate(cuts):
            dist_x = np.minimum(dist_x, np.minimum(np.abs(x_m - c), 4.0 - np.abs(x_m - c)))
            if k < len(cuts) - 1:
                idb[(x_m >= c) & (x_m < cuts[k + 1])] = r * 20 + k
        d = np.minimum(dist_x, dist_y)
        # giunto a V largo 4 cm per lato, faccia del concio leggermente bombata
        h = np.clip(d / 0.045, 0, 1) ** 0.8
        H[y0:y1] = h
        ids[y0:y1] = idb
    face = _noise(S, S, 2.0, 22) * 0.06 + _noise(S, S, 0.8, 23) * 0.05
    H2 = H + face * (H > 0.9)
    tone = np.random.default_rng(24).uniform(-1, 1, 400).astype(np.float32)
    t = tone[ids % 400]
    rough = np.clip(0.82 + _noise(S, S, 4, 25) * 0.06, 0, 1)
    AO = np.clip(0.45 + 0.55 * H, 0.35, 1.0)
    tp.save(tp.normal_dx(H2 * 0.9, 6.0), f"{TEXDIR}/T_Garibaldi_Bugnato_N.png")
    tp.save(np.dstack([AO, rough, np.zeros_like(rough)]), f"{TEXDIR}/T_Garibaldi_Bugnato_ORM.png")
    for name, col in BUGNATI.items():
        lumv = 1.0 + t * 0.06 + _noise(S, S, 12, 26) * 0.05 + _noise(S, S, 1.0, 27) * 0.06
        lumv = lumv * (0.70 + 0.30 * H)
        D = _c(col)[None, None, :] * lumv[..., None]
        # macchie scure alla base (risalita di umidita'): solo sull'ultimo corso, periodico in X
        tp.save(np.clip(D, 0, 1), f"{TEXDIR}/T_Garibaldi_Bugnato_{name}_D.png")


# ---------------------------------------------------------------------------------------------------------------
# pavimenti
# ---------------------------------------------------------------------------------------------------------------
def make_lastre(S=N):
    """Lastre di pietra grigia (luserna/beola) a correre: corsi da 0,5 m, lunghezze 0,8-1,2 m. Tile 4 x 4 m."""
    ppm = S / 4.0
    rng = np.random.default_rng(31)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    H = np.zeros((S, S), np.float32)
    T = np.zeros((S, S), np.float32)
    rows = 8
    for r in range(rows):
        y0, y1 = int(r * S / rows), int((r + 1) * S / rows)
        cuts = [0.0]
        while cuts[-1] < 4.0 - 0.85:
            cuts.append(cuts[-1] + rng.uniform(0.8, 1.2))
        cuts[-1] = 4.0
        off = rng.uniform(0, 4)
        xm = (xx[y0:y1] / ppm + off) % 4.0
        by = yy[y0:y1] - y0
        dy = np.minimum(by, (y1 - y0) - 1 - by) / ppm
        dx = np.full_like(xm, 9.0)
        tt = np.zeros_like(xm)
        for k, c in enumerate(cuts):
            dx = np.minimum(dx, np.minimum(np.abs(xm - c), 4.0 - np.abs(xm - c)))
            if k < len(cuts) - 1:
                tt[(xm >= c) & (xm < cuts[k + 1])] = rng.uniform(-1, 1)
        d = np.minimum(dx, dy)
        H[y0:y1] = np.clip(d / 0.006, 0, 1)
        T[y0:y1] = tt
    grain = _noise(S, S, 0.7, 32)
    mica = (np.random.default_rng(33).random((S, S)) > 0.997).astype(np.float32)
    vein = np.sin(xx / ppm * 9 + _noise(S, S, 25, 34) * 3) * 0.5 + 0.5
    lum = 1.0 + T * 0.07 + grain * 0.05 + _noise(S, S, 18, 35) * 0.04 + vein * 0.03 + mica * 0.15
    dirt = np.clip(_noise(S, S, 50, 36), 0, None) * 0.05
    col = _c((132, 130, 124))
    D = col[None, None, :] * (lum - dirt)[..., None] * (0.55 + 0.45 * H)[..., None]
    D[..., 2] *= 1.0 + T * 0.02
    Hn = H * 0.8 + grain * 0.03 + _noise(S, S, 6, 37) * 0.05
    rough = np.clip(0.72 + _noise(S, S, 10, 38) * 0.06 + (1 - H) * 0.2 - mica * 0.3, 0, 1)
    AO = np.clip(0.55 + 0.45 * H, 0.4, 1)
    tp.save(np.clip(D, 0, 1), f"{TEXDIR}/T_Garibaldi_Lastre_D.png")
    tp.save(tp.normal_dx(Hn, 5.0), f"{TEXDIR}/T_Garibaldi_Lastre_N.png")
    tp.save(np.dstack([AO, rough, np.zeros_like(rough)]), f"{TEXDIR}/T_Garibaldi_Lastre_ORM.png")


def make_cubetti(S=N):
    """Cubetti di porfido/pietra ~10 cm posati a coda di pavone (archi). Tile 3,2 x 3,2 m: 2 archi da 1,6 m per riga."""
    L = 3.2
    ppm = S / L
    W = 1.6                    # corda dell'arco
    R = W * 0.72
    s = 0.10                   # passo dei cubetti
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    u = xx / ppm
    v = (S - 1 - yy) / ppm     # v verso l'alto
    found = np.zeros((S, S), bool)
    rr = np.zeros((S, S), np.float32)
    th = np.zeros((S, S), np.float32)
    cid = np.zeros((S, S), np.int32)
    j0 = np.floor(v / (W / 2)).astype(np.int32)
    nrow = int(round(L / (W / 2)))
    ncol = int(round(L / W))
    # scaglie a semicerchio verso l'alto, centri su righe sfalsate (passo W/2 in v, W in u);
    # vince la scaglia con il centro piu' alto che contiene il punto (le file superiori coprono le inferiori)
    for k in range(0, 4):
        j = j0 - k
        cy = j * (W / 2)
        par = np.mod(j, 2)
        for di in (-1, 0, 1):
            i = np.floor((u - par * W / 2) / W).astype(np.int32) + di
            cx = i * W + par * W / 2
            dx = u - cx
            dy = v - cy
            d = np.sqrt(dx * dx + dy * dy)
            take = (~found) & (d < R) & (dy >= 0)
            rr = np.where(take, d, rr)
            th = np.where(take, np.arctan2(dy, dx), th)
            cid = np.where(take, (np.mod(j, nrow) * 7 + np.mod(i, ncol) * 3), cid)
            found |= take
    ring = np.floor(rr / s)
    fr = rr / s - ring
    arc = th * (ring + 0.5) * s / s
    jitter = np.random.default_rng(41).uniform(0, 1, 5000).astype(np.float32)
    stone = np.floor(arc + jitter[(ring.astype(int) * 37 + cid * 11) % 5000])
    fa = arc + jitter[(ring.astype(int) * 37 + cid * 11) % 5000] - stone
    dj = np.minimum(np.minimum(fr, 1 - fr), np.minimum(fa, 1 - fa)) * s
    Hh = np.clip(dj / 0.012, 0, 1) ** 0.7
    sid = ((ring.astype(np.int64) * 131 + stone.astype(np.int64) * 17 + cid * 7) % 997).astype(int)
    tone = np.random.default_rng(42).uniform(-1, 1, 997).astype(np.float32)[sid]
    warm = np.random.default_rng(43).uniform(-1, 1, 997).astype(np.float32)[sid]
    base = _c((126, 120, 112))
    lum = (1.0 + tone * 0.10 + _noise(S, S, 0.8, 44) * 0.05) * (0.5 + 0.5 * Hh)
    D = base[None, None, :] * lum[..., None]
    D[..., 0] *= 1.0 + warm * 0.04
    D[..., 2] *= 1.0 - warm * 0.04
    dome = np.sin(np.clip(fr, 0, 1) * np.pi) * np.sin(np.clip(fa, 0, 1) * np.pi)
    Hn = Hh * 0.6 + dome * 0.35 + _noise(S, S, 1.5, 45) * 0.04
    rough = np.clip(0.70 + tone * 0.05 + (1 - Hh) * 0.2, 0, 1)
    AO = np.clip(0.45 + 0.55 * Hh, 0.35, 1)
    tp.save(np.clip(D, 0, 1), f"{TEXDIR}/T_Garibaldi_Cubetti_D.png")
    tp.save(tp.normal_dx(Hn, 6.0), f"{TEXDIR}/T_Garibaldi_Cubetti_N.png")
    tp.save(np.dstack([AO, rough, np.zeros_like(rough)]), f"{TEXDIR}/T_Garibaldi_Cubetti_ORM.png")


def make_asfalto(S=N):
    g = _noise(S, S, 0.6, 51) * 0.08 + _noise(S, S, 2.0, 52) * 0.05
    agg = (np.random.default_rng(53).random((S, S)) > 0.985).astype(np.float32)
    agg = tp.blur(agg, 0.8) * 2
    patch = _noise(S, S, 80, 54) * 0.05 + _noise(S, S, 20, 55) * 0.03
    D = _c((78, 80, 82))[None, None, :] * (1 + g + agg * 0.25 + patch)[..., None]
    H = g * 0.5 + agg * 0.4
    rough = np.clip(0.86 - agg * 0.1 + _noise(S, S, 30, 56) * 0.04, 0, 1)
    tp.save(np.clip(D, 0, 1), f"{TEXDIR}/T_Garibaldi_Asfalto_D.png")
    tp.save(tp.normal_dx(H, 3.0), f"{TEXDIR}/T_Garibaldi_Asfalto_N.png")
    tp.save(np.dstack([np.clip(0.85 + g, 0.5, 1), rough, np.zeros_like(rough)]), f"{TEXDIR}/T_Garibaldi_Asfalto_ORM.png")


# ---------------------------------------------------------------------------------------------------------------
# atlante Dettagli 8 x 8 m
# ---------------------------------------------------------------------------------------------------------------
class Atl:
    def __init__(self, n=N, size_m=8.0, bg=(150, 146, 138)):
        self.n, self.m = n, size_m
        self.ppm = n / size_m
        self.D = np.ones((n, n, 3), np.float32) * _c(bg)
        self.H = np.zeros((n, n), np.float32)
        self.R = np.full((n, n), 0.8, np.float32)
        self.M = np.zeros((n, n), np.float32)
        self.A = np.ones((n, n), np.float32)

    def sl(self, u0, v0, u1, v1):
        p = self.ppm
        return (slice(int(round((self.m - v1) * p)), int(round((self.m - v0) * p))),
                slice(int(round(u0 * p)), int(round(u1 * p))))

    def grid(self, reg):
        """U, V in metri locali alla regione (0 = angolo in basso a sinistra), forma della fetta."""
        s = self.sl(*reg)
        hh = s[0].stop - s[0].start
        ww = s[1].stop - s[1].start
        U = (np.arange(ww) + 0.5) / self.ppm
        V = (hh - np.arange(hh) - 0.5) / self.ppm
        U, V = np.meshgrid(U, V)
        return s, U, V

    def paint(self, reg, mask, col=None, h=None, r=None, m=None, mul=None, a=None):
        s = self.sl(*reg)
        if col is not None:
            c = np.asarray(col, np.float32)
            if c.ndim == 1:
                self.D[s][mask] = c
            else:
                self.D[s][mask] = c[mask]
        if mul is not None:
            self.D[s][mask] *= mul[mask][..., None] if np.ndim(mul) == 2 else mul
        if h is not None:
            self.H[s][mask] = h[mask] if np.ndim(h) == 2 else h
        if r is not None:
            self.R[s][mask] = r[mask] if np.ndim(r) == 2 else r
        if m is not None:
            self.M[s][mask] = m
        if a is not None:
            self.A[s][mask] = a


def _rect(U, V, u0, v0, u1, v1):
    return (U >= u0) & (U < u1) & (V >= v0) & (V < v1)


def _persiana(A, reg, col, seed):
    s, U, V = A.grid(reg)
    w, h = reg[2] - reg[0], reg[3] - reg[1]
    rng = np.random.default_rng(seed)
    c = _c(col)
    frame = 0.06
    # fondo: telaio in pietra/stucco del vano (sottile, si vede solo ai bordi)
    A.paint(reg, np.ones_like(U, bool), col=_c((70, 66, 60)), h=0.0, r=0.8)
    inner = _rect(U, V, frame, frame, w - frame, h - frame)
    # stecche orizzontali (passo 5 cm) con ombreggiatura
    ph = ((V - frame) / 0.05) % 1.0
    shade = 0.78 + 0.32 * np.clip(ph, 0, 1) ** 0.7
    wear = 1.0 + _noise(U.shape[0], U.shape[1], 6, seed) * 0.05
    col_a = c[None, None, :] * (shade * wear)[..., None]
    A.D[s][inner] = col_a[inner]
    A.H[s][inner] = (ph * 0.6)[inner]
    A.R[s][inner] = 0.6
    # montanti delle ante e traversi
    mid = np.abs(U - w / 2) < 0.025
    stile = (np.abs(U - frame - 0.03) < 0.03) | (np.abs(U - (w - frame - 0.03)) < 0.03) | (np.abs(U - w / 2 + 0.05) < 0.03) | (np.abs(U - w / 2 - 0.05) < 0.03)
    rail = (np.abs(V - frame - 0.04) < 0.04) | (np.abs(V - (h - frame - 0.04)) < 0.04) | (np.abs(V - h * 0.45) < 0.035)
    m2 = inner & (stile | rail)
    A.D[s][m2] = (c * 0.92)[None, :]
    A.H[s][m2] = 0.8
    A.D[s][inner & mid] = (c * 0.45)[None, :]
    A.H[s][inner & mid] = 0.0
    # sbucciature di vernice
    peel = (_noise(U.shape[0], U.shape[1], 3, seed + 1) > 2.2) & inner
    A.D[s][peel] = _c((150, 140, 120))[None, :]


def _vetro(A, reg, frame_col, seed, curtain=True):
    s, U, V = A.grid(reg)
    w, h = reg[2] - reg[0], reg[3] - reg[1]
    rng = np.random.default_rng(seed)
    fc = _c(frame_col)
    A.paint(reg, np.ones_like(U, bool), col=_c((70, 66, 60)), h=0.0, r=0.8)
    fr = 0.08
    inner = _rect(U, V, 0.05, 0.05, w - 0.05, h - 0.05)
    A.D[s][inner] = fc
    A.H[s][inner] = 0.7
    A.R[s][inner] = 0.5
    panes = []
    tz = h * 0.72
    for (u0, u1) in ((0.05 + fr, w / 2 - 0.03), (w / 2 + 0.03, w - 0.05 - fr)):
        panes.append((u0, 0.05 + fr, u1, tz - 0.03))
        panes.append((u0, tz + 0.03, u1, h - 0.05 - fr))
    for (u0, v0, u1, v1) in panes:
        m = _rect(U, V, u0, v0, u1, v1)
        # interno scuro con riflesso del cielo (gradiente diagonale) e tenda chiara in alto
        refl = np.clip(0.25 + 0.35 * ((U - u0) / (u1 - u0) * 0.4 + (V - v0) / (v1 - v0) * 0.6), 0, 1)
        g = _c((34, 40, 48))[None, None, :] * (1 - refl[..., None]) + _c((140, 160, 180))[None, None, :] * refl[..., None] * 0.6
        if curtain:
            cur = (V > v0 + (v1 - v0) * rng.uniform(0.35, 0.7)) & m
            fold = 0.93 + 0.07 * np.sin(U * 40 + rng.uniform(0, 6))
            g = np.where(cur[..., None], _c((205, 200, 186))[None, None, :] * fold[..., None] * 0.55, g)
        A.D[s][m] = g[m]
        A.H[s][m] = 0.2
        A.R[s][m] = 0.08


def _raggiera(U, V, cx, cy, r0, r1, n, w):
    d = np.sqrt((U - cx) ** 2 + (V - cy) ** 2)
    ang = np.arctan2(V - cy, U - cx)
    ray = (np.abs(((ang / np.pi * n) % 1.0) - 0.5) > 0.5 - w) & (d < r1) & (d > r0) & (V > cy)
    ring = (np.abs(d - r0) < 0.03) & (V > cy)
    return ray | ring


def _arco(A, reg, kind, seed):
    """Apertura ad arco a tutto sesto: imposta a ARCO_SPRING dell'altezza. kind: 'vetrina' o 'portone'."""
    s, U, V = A.grid(reg)
    w, h = reg[2] - reg[0], reg[3] - reg[1]
    zs = h * ARCO_SPRING
    # coordinate normalizzate dell'arco come nella mesh: sotto l'imposta lineare, sopra un semicerchio "stirato"
    A.paint(reg, np.ones_like(U, bool), col=_c((55, 50, 44)), h=0.0, r=0.8)
    cx = w / 2
    ry = h - zs
    ell = ((U - cx) / (w / 2)) ** 2 + ((V - zs) / ry) ** 2
    inside = (V < zs) | (ell < 1.0)
    fr = 0.10
    ell_in = ((U - cx) / (w / 2 - fr)) ** 2 + ((V - zs) / (ry - fr)) ** 2
    inner = ((V < zs) & (U > fr) & (U < w - fr) & (V > 0.0)) | ((V >= zs) & (ell_in < 1.0))
    if kind == "vetrina":
        fc = _c((48, 62, 52))           # telaio in ferro verde scuro
        A.D[s][inside] = fc
        A.H[s][inside] = 0.6
        A.R[s][inside] = 0.45
        A.M[s][inside] = 0.3
        glass = inner & ~((np.abs(V - zs) < 0.06) | (np.abs(U - cx) < 0.03) & (V < zs) & (V > 0.6))
        glass &= ~(V < 0.55)            # zoccolo pieno
        refl = np.clip(0.2 + 0.5 * (V / h), 0, 1)
        g = _c((30, 34, 38))[None, None, :] * (1 - refl[..., None]) + _c((120, 140, 160))[None, None, :] * refl[..., None] * 0.5
        # merce in vetrina: macchie di colore sfocate
        blobs = tp.blur(np.random.default_rng(seed).random(U.shape + (3,)).astype(np.float32), 10)
        blobs = (blobs - blobs.mean()) * 3 + 0.35
        lowpart = (V < zs * 0.8)[..., None]
        g = np.where(lowpart, g * 0.6 + np.clip(blobs, 0, 1) * 0.25, g)
        A.D[s][glass] = g[glass]
        A.R[s][glass] = 0.08
        A.M[s][glass] = 0.0
        A.H[s][glass] = 0.2
        rays = _raggiera(U, V, cx, zs, 0.25, max(w / 2, ry), 9, 0.06) & inner
        A.D[s][rays] = fc
        A.H[s][rays] = 0.6
    else:
        wood = _c((92, 58, 34))
        A.D[s][inside] = _c((70, 44, 28))
        A.H[s][inside] = 0.5
        door = inner & (V < zs - 0.08)
        grain = 1.0 + _noise(U.shape[0], U.shape[1], 1.5, seed) * 0.06 + np.sin(V * 40 + _noise(U.shape[0], U.shape[1], 20, seed + 1) * 2) * 0.04
        A.D[s][door] = (wood[None, None, :] * grain[..., None])[door]
        A.R[s][door] = 0.6
        # pannelli bugnati della porta
        for (u0, u1) in ((fr + 0.1, cx - 0.08), (cx + 0.08, w - fr - 0.1)):
            for (v0, v1) in ((0.2, zs * 0.45), (zs * 0.5, zs - 0.25)):
                pm = _rect(U, V, u0, v0, u1, v1) & door
                edge = pm & ~_rect(U, V, u0 + 0.06, v0 + 0.06, u1 - 0.06, v1 - 0.06)
                A.H[s][pm] = 0.8
                A.D[s][edge] *= 0.8
        A.D[s][inner & (np.abs(U - cx) < 0.02) & (V < zs)] = _c((40, 26, 16))
        lun = inner & (V >= zs)
        A.D[s][lun] = _c((36, 40, 44))
        A.R[s][lun] = 0.1
        rays = _raggiera(U, V, cx, zs, 0.2, max(w / 2, ry), 11, 0.07) & inner & (V >= zs)
        A.D[s][rays] = _c((40, 40, 38))
        A.H[s][rays] = 0.6
        A.D[s][inner & (np.abs(V - zs) < 0.06)] = _c((60, 40, 26))


def _vetrina(A, reg, seed):
    s, U, V = A.grid(reg)
    w, h = reg[2] - reg[0], reg[3] - reg[1]
    A.paint(reg, np.ones_like(U, bool), col=_c((52, 54, 56)), h=0.5, r=0.4, m=0.5)
    fr = 0.07
    # sopraluce (fascia per l'insegna interna) e porta a destra
    top = h * 0.80
    glass_l = _rect(U, V, fr, 0.45, w * 0.58, top - 0.04)
    door = _rect(U, V, w * 0.58 + 0.05, fr, w - fr, top - 0.04)
    trans = _rect(U, V, fr, top + 0.03, w - fr, h - fr)
    refl = np.clip(0.15 + 0.6 * (V / h) - 0.2 * (U / w), 0, 1)
    g = _c((28, 32, 36))[None, None, :] * (1 - refl[..., None]) + _c((130, 150, 168))[None, None, :] * refl[..., None] * 0.55
    blobs = tp.blur(np.random.default_rng(seed).random(U.shape + (3,)).astype(np.float32), 12)
    blobs = np.clip((blobs - blobs.mean()) * 3 + 0.4, 0, 1)
    shelf = ((V * 3.0) % 1.0 < 0.08)[..., None] * 0.3
    g2 = np.where((V < top * 0.85)[..., None], g * 0.55 + blobs * 0.3 + shelf * 0.2, g)
    for m in (glass_l, door, trans):
        A.D[s][m] = g2[m]
        A.R[s][m] = 0.06
        A.M[s][m] = 0.0
        A.H[s][m] = 0.2
    A.D[s][_rect(U, V, fr, fr, w * 0.58, 0.45)] = _c((60, 62, 64))
    A.D[s][door & (np.abs(U - (w * 0.79)) < 0.015)] = _c((180, 180, 180))   # maniglione


def _serranda(A, reg, seed):
    s, U, V = A.grid(reg)
    ph = (V / 0.08) % 1.0
    lum = 0.80 + 0.25 * np.sin(ph * np.pi) + _noise(U.shape[0], U.shape[1], 8, seed) * 0.04
    col = _c((150, 152, 150))[None, None, :] * lum[..., None]
    allm = np.ones_like(U, bool)
    A.paint(reg, allm, col=col, h=np.sin(ph * np.pi) * 0.5, r=0.55, m=0.6)
    dirt = (V < 0.4)
    A.D[s][dirt] *= 0.85
    box = V > (reg[3] - reg[1]) - 0.25
    A.D[s][box] = _c((120, 122, 120))


def _portoncino(A, reg, seed):
    s, U, V = A.grid(reg)
    w, h = reg[2] - reg[0], reg[3] - reg[1]
    grain = 1.0 + _noise(U.shape[0], U.shape[1], 1.5, seed) * 0.06
    A.paint(reg, np.ones_like(U, bool), col=_c((80, 52, 32))[None, None, :] * grain[..., None], h=0.5, r=0.6)
    for (v0, v1) in ((0.15, 0.9), (1.0, 1.65), (1.75, h - 0.15)):
        pm = _rect(U, V, 0.08, v0, w - 0.08, v1)
        A.H[s][pm] = 0.8
        A.D[s][pm & ~_rect(U, V, 0.13, v0 + 0.05, w - 0.13, v1 - 0.05)] *= 0.8


def _tegole(A, reg, seed):
    s, U, V = A.grid(reg)
    # coppi: file lungo v (verso il colmo), passo 0,22 m in u; sovrapposizioni ogni 0,4 m in v
    fu = (U / 0.22) % 1.0
    fv = (V / 0.40) % 1.0
    row = np.floor(U / 0.22).astype(int)
    hgt = np.sin(fu * np.pi) * (0.6 + 0.4 * fv)
    tone = np.random.default_rng(seed).uniform(-1, 1, 400).astype(np.float32)[(row * 7 + np.floor(V / 0.4).astype(int) * 3) % 400]
    col = _c((168, 92, 62))[None, None, :] * (0.7 + 0.35 * hgt + tone * 0.08)[..., None]
    lich = (_noise(U.shape[0], U.shape[1], 6, seed + 1) > 1.4)
    col = np.where(lich[..., None], col * 0.75 + _c((80, 80, 60)) * 0.25, col)
    A.paint(reg, np.ones_like(U, bool), col=col, h=hgt, r=0.75)


def make_dettagli():
    A = Atl()
    for i, n in enumerate(WIN_CELLS):
        if n.startswith("Persiana"):
            _persiana(A, R_WIN[n], PERSIANE[n.split("_")[1]], 100 + i)
        elif n == "Vetro_Bianco":
            _vetro(A, R_WIN[n], (232, 228, 218), 110)
        else:
            _vetro(A, R_WIN[n], (110, 74, 46), 111)
    _arco(A, R_ARCO_VETRINA, "vetrina", 120)
    _arco(A, R_ARCO_PORTONE, "portone", 121)
    _vetrina(A, R_VETRINA, 122)
    _serranda(A, R_SERRANDA, 123)
    _portoncino(A, R_PORTONE, 124)
    _tegole(A, R_TEGOLE, 125)
    for name, reg in SW.items():
        s, U, V = A.grid(reg)
        c = _c(SW_COL[name])
        lumv = 1.0 + _noise(U.shape[0], U.shape[1], 6, hash(name) % 1000) * 0.03
        col = c[None, None, :] * lumv[..., None]
        if name == "tenda_righe":
            col = np.where(((U / 0.12) % 2 < 1)[..., None], _c((236, 234, 226))[None, None, :], _c((40, 90, 60))[None, None, :])
        if name.startswith("tenda"):
            col = col * (0.93 + 0.07 * np.sin(V * 50))[..., None]
        A.paint(reg, np.ones_like(U, bool), col=col, h=0.3, r=SW_ROUGH.get(name, 0.8), m=SW_METAL.get(name, 0.0))
    _save_set("T_Garibaldi_Dettagli", A.D, A.H, A.R, A.M, nstr=5.0)


def make_ringhiere(n=1024):
    A = Atl(n=n, size_m=4.0, bg=(40, 40, 42))
    A.A[:] = 0.0
    # ferro battuto: corrimano, zoccolo, bacchette ogni 0,12 m, volute a S fra le bacchette
    reg = R_RING["ferro"]
    s, U, V = A.grid(reg)
    bars = (np.abs(((U / 0.12) % 1.0) - 0.5) * 0.12 < 0.008) & (V > 0.05) & (V < 0.92)
    rails = (np.abs(V - 0.95) < 0.025) | (np.abs(V - 0.06) < 0.015) | (np.abs(V - 0.80) < 0.010)
    cu = ((U / 0.48) % 1.0) * 0.48 - 0.24
    cv = V - 0.45
    d1 = np.sqrt((cu - 0.0) ** 2 + (cv - 0.12) ** 2)
    d2 = np.sqrt((cu - 0.0) ** 2 + (cv + 0.12) ** 2)
    scroll = ((np.abs(d1 - 0.10) < 0.008) & (cu > -0.02)) | ((np.abs(d2 - 0.10) < 0.008) & (cu < 0.02))
    m = bars | rails | scroll
    A.paint(reg, m, col=_c((34, 34, 36)), h=0.8, r=0.45, m=0.6, a=1.0)
    # balaustra a colonnine in pietra bianca: colonnine a vaso ogni 0,20 m, corrimano 0,14, zoccolo 0,10
    reg = R_RING["balaustra"]
    s, U, V = A.grid(reg)
    lu = ((U / 0.20) % 1.0) * 0.20 - 0.10
    prof = 0.030 + 0.030 * np.sin(np.clip((V - 0.12) / 0.70, 0, 1) * np.pi) ** 2 + 0.012 * (np.abs(V - 0.58) < 0.03)
    bal = (np.abs(lu) < prof) & (V > 0.10) & (V < 0.84)
    rail = (V >= 0.84) | (V <= 0.10)
    m = bal | rail
    shade = 0.75 + 0.25 * np.cos(np.clip(lu / np.maximum(prof, 1e-3), -1, 1) * np.pi / 2)
    col = _c((226, 222, 212))[None, None, :] * np.where(rail, 1.0, shade)[..., None]
    col = col * (1.0 + _noise(U.shape[0], U.shape[1], 3, 201) * 0.04)[..., None]
    A.paint(reg, m, col=col, h=np.where(rail, 0.9, shade), r=0.75, m=0.0, a=1.0)
    A.D[s][(np.abs(V - 0.84) < 0.012)] = _c((150, 146, 138))
    # ringhiera semplice (bacchette verticali)
    reg = R_RING["semplice"]
    s, U, V = A.grid(reg)
    m = ((np.abs(((U / 0.11) % 1.0) - 0.5) * 0.11 < 0.007) & (V < 0.95)) | (np.abs(V - 0.96) < 0.025) | (np.abs(V - 0.08) < 0.012)
    A.paint(reg, m, col=_c((36, 38, 40)), h=0.8, r=0.45, m=0.6, a=1.0)
    # luminarie: filo con lampadine calde ogni 0,25 m (banda centrale)
    reg = R_RING["luminarie"]
    s, U, V = A.grid(reg)
    wire = np.abs(V - 0.5) < 0.008
    bu = ((U / 0.25) % 1.0) * 0.25 - 0.125
    bulb = (bu ** 2 + ((V - 0.5) * 0.8) ** 2) < 0.028 ** 2
    A.paint(reg, wire, col=_c((30, 30, 30)), h=0.5, r=0.5, a=1.0)
    A.paint(reg, bulb, col=_c((255, 240, 200)), h=0.9, r=0.2, a=1.0)
    _save_set("T_Garibaldi_Ringhiere", A.D, A.H, A.R, A.M, nstr=4.0, alpha=A.A)



# ---------------------------------------------------------------------------------------------------------------
# v3 (2026-11-25) fronte A, civici 23/24 [F oggetti.png, SV]: bugnato LISCIO crema (corsi 0,40 m, giunti orizzontali marcati,
# giunti verticali sottili, faccia liscia) con N/ORM propri; atlante ArchiA (arco 23: lunetta in ferro battuto a raggiera +
# serranda grigia; arco 24: cancello in ferro dorato a sbarre verticali + vetro scuro). Tinte campionate da oggetti.png e
# riportate ad albedo (la cattura e' in pieno sole).
# ---------------------------------------------------------------------------------------------------------------
R_ARCHI_A = {"serranda23": (0.0, 0.0, 2.2, 4.4), "cancello24": (2.2, 0.0, 4.4, 4.4)}   # atlante 4,4 x 4,4 m
ARCHI_A_SIZE = 4.4


def make_bugnato_liscio(S=N):
    ppm = S / 4.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rows = 10                                   # corsi da 0,40 m
    rh = S / rows
    H = np.ones((S, S), np.float32)
    ids = np.zeros((S, S), np.int32)
    rng = np.random.default_rng(31)
    for r in range(rows):
        y0, y1 = int(r * rh), int((r + 1) * rh)
        cuts = [0.0]
        while cuts[-1] < 4.0 - 1.1:
            cuts.append(cuts[-1] + rng.uniform(1.1, 1.7))
        cuts[-1] = 4.0
        off = rng.uniform(0, 4.0)
        band_y = yy[y0:y1] - y0
        # giunto orizzontale: canale di 3 cm in alto al corso (ombra netta sotto il concio superiore)
        dy_top = band_y / ppm
        dy_bot = ((y1 - y0) - 1 - band_y) / ppm
        hj = np.clip(np.minimum(dy_top / 0.032, dy_bot / 0.008), 0, 1) ** 1.5
        x_m = (xx[y0:y1] / ppm + off) % 4.0
        dist_x = np.full_like(x_m, 9.0)
        idb = np.zeros_like(x_m, dtype=np.int32)
        for k, c in enumerate(cuts):
            dist_x = np.minimum(dist_x, np.minimum(np.abs(x_m - c), 4.0 - np.abs(x_m - c)))
            if k < len(cuts) - 1:
                idb[(x_m >= c) & (x_m < cuts[k + 1])] = r * 20 + k
        vj = np.clip(dist_x / 0.009, 0, 1)      # giunto verticale sottile
        H[y0:y1] = np.minimum(hj, 0.25 + 0.75 * vj)
        ids[y0:y1] = idb
    face = _noise(S, S, 3.0, 32) * 0.015 + _noise(S, S, 40, 33) * 0.02
    H2 = H + face
    tone = np.random.default_rng(34).uniform(-1, 1, 400).astype(np.float32)[ids % 400]
    rough = np.clip(0.78 + _noise(S, S, 6, 35) * 0.04, 0, 1)
    AO = np.clip(0.30 + 0.70 * H, 0.3, 1.0)
    lumv = (1.0 + tone * 0.025 + _noise(S, S, 30, 36) * 0.03 + _noise(S, S, 1.2, 37) * 0.015) * (0.42 + 0.58 * H)
    D = _c((234, 216, 186))[None, None, :] * lumv[..., None]
    tp.save(tp.normal_dx(H2 * 0.9, 5.0), f"{TEXDIR}/T_Garibaldi_BugnatoLiscio_N.png")
    _save_jpg_rgb(np.dstack([AO, rough, np.zeros_like(rough)]), f"{TEXDIR}/T_Garibaldi_BugnatoLiscio_ORM.jpg")
    _save_jpg_rgb(np.clip(D, 0, 1), f"{TEXDIR}/T_Garibaldi_Bugnato_Crema_D.jpg")


def _save_jpg_rgb(a, path, quality=92):
    a = np.clip(np.asarray(a, np.float32), 0, 1)
    h, w = a.shape[:2]
    im = bpy.data.images.new("_tmp_jpg", w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.dstack([a[::-1], np.ones((h, w, 1), np.float32)]).astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = "JPEG"
    im.save(quality=quality)
    bpy.data.images.remove(im)


def make_archi_a(n=N):
    A = Atl(n=n, size_m=ARCHI_A_SIZE, bg=(60, 58, 54))
    for key, reg in R_ARCHI_A.items():
        s, U, V = A.grid(reg)
        w, h = reg[2] - reg[0], reg[3] - reg[1]
        zs = h * ARCO_SPRING
        cx, ry = w / 2, h - zs
        ell = ((U - cx) / (w / 2)) ** 2 + ((V - zs) / ry) ** 2
        allm = np.ones_like(U, bool)
        lun = (V >= zs + 0.05)
        below = V < zs - 0.05
        traverso = np.abs(V - zs) <= 0.05
        if key == "serranda23":
            # serranda grigio chiaro a doghe da 8 cm, cassonetto sotto il traverso, sporco al piede
            ph = (V / 0.08) % 1.0
            lum = 0.86 + 0.16 * np.sin(ph * np.pi) + _noise(U.shape[0], U.shape[1], 8, 401) * 0.025
            col = _c((196, 196, 192))[None, None, :] * lum[..., None]
            A.paint(reg, allm, col=col, h=np.sin(ph * np.pi) * 0.5, r=0.5, m=0.55)
            A.D[s][below & (V < 0.35)] *= 0.86
            guide = below & ((U < 0.07) | (U > w - 0.07))
            A.D[s][guide] = _c((150, 150, 146))
            A.H[s][guide] = 0.9
            # foglio bianco affisso (senza testo)
            A.D[s][_rect(U, V, 0.40, 1.55, 0.72, 1.98)] = _c((236, 236, 232))
            A.R[s][_rect(U, V, 0.40, 1.55, 0.72, 1.98)] = 0.8
            A.M[s][_rect(U, V, 0.40, 1.55, 0.72, 1.98)] = 0.0
            # lunetta: vetro scuro dietro una grata in ferro battuto chiaro a raggiera con volute
            A.D[s][lun] = _c((44, 44, 46))
            A.R[s][lun] = 0.15
            A.M[s][lun] = 0.0
            A.H[s][lun] = 0.1
            iron = _raggiera(U, V, cx, zs, 0.22, max(w / 2, ry), 13, 0.09)
            d = np.sqrt(((U - cx) / (w / 2)) ** 2 + ((V - zs) / ry) ** 2)
            ring = (np.abs(d - 0.62) < 0.035) | (np.abs(d - 0.94) < 0.035)
            ang = np.arctan2((V - zs) / ry, (U - cx) / (w / 2))
            scroll = (np.abs(d - (0.78 + 0.10 * np.sin(ang * 13 * 2))) < 0.03)
            hub = (np.sqrt((U - cx) ** 2 + (V - zs) ** 2) < 0.22) & (V >= zs)
            hubring = np.abs(np.sqrt((U - cx) ** 2 + (V - zs) ** 2) - 0.16) < 0.03
            iron = (iron | ring | scroll | hubring) & lun & (d < 1.0)
            A.D[s][iron] = _c((205, 203, 196))
            A.H[s][iron] = 0.8
            A.R[s][iron] = 0.45
            A.M[s][iron] = 0.3
            A.D[s][hub & ~hubring & lun] = _c((60, 60, 60))
            A.D[s][traverso] = _c((205, 203, 196))
            A.H[s][traverso] = 0.9
        else:
            # vetro scuro (androne) con riflesso tenue
            refl = np.clip(0.15 + 0.35 * (V / h), 0, 1)
            g = _c((26, 26, 28))[None, None, :] * (1 - refl[..., None]) + _c((110, 120, 130))[None, None, :] * refl[..., None] * 0.35
            A.paint(reg, allm, col=g, h=0.1, r=0.1, m=0.0)
            brass = _c((160, 128, 74))
            fr = 0.07
            frame = ((U < fr) | (U > w - fr) | (V < 0.06) | traverso) & below | traverso
            # sbarre verticali ogni 0,13 m (Ø ~2,2 cm), traversi a 0,45 m, 1,55 m e sotto il traverso
            bars = (np.abs(((U - fr) / 0.13) % 1.0 - 0.5) * 0.13 > 0.065 - 0.011) & below
            rails = (np.abs(V - 0.45) < 0.03) | (np.abs(V - 1.55) < 0.035) | (np.abs(V - (zs - 0.12)) < 0.03)
            mid = np.abs(U - cx) < 0.03
            gate = (frame | bars | (rails & below) | (mid & below))
            # lunetta: vetro scuro con telaio dorato a 3 raggi
            lray = _raggiera(U, V, cx, zs, 0.0, max(w / 2, ry), 4, 0.03) & lun & (ell < 1.0)
            d = np.sqrt(((U - cx) / (w / 2)) ** 2 + ((V - zs) / ry) ** 2)
            lrim = lun & (np.abs(d - 0.95) < 0.04)
            m = gate | lray | lrim
            lumb = 0.94 + 0.06 * _noise(U.shape[0], U.shape[1], 6, 402) + 0.05 * np.sin(U * 60)
            A.D[s][m] = (brass[None, None, :] * lumb[..., None])[m]
            A.H[s][m] = 0.9
            A.R[s][m] = 0.42
            A.M[s][m] = 0.7
            # serratura / maniglia
            A.D[s][_rect(U, V, cx + 0.05, 1.0, cx + 0.12, 1.15)] = _c((120, 96, 52))
    # D/ORM direttamente in JPG (come gli altri set dopo to_jpg), N in PNG
    _save_jpg_rgb(np.clip(A.D, 0, 1), f"{TEXDIR}/T_Garibaldi_ArchiA_D.jpg")
    tp.save(tp.normal_dx(A.H, 4.0), f"{TEXDIR}/T_Garibaldi_ArchiA_N.png")
    AO = np.clip(1.0 - np.maximum(0, tp.blur(A.H, 6) - A.H) * 3.0, 0.4, 1.0)
    _save_jpg_rgb(np.dstack([AO, np.clip(A.R, 0.02, 1), A.M]), f"{TEXDIR}/T_Garibaldi_ArchiA_ORM.jpg")


def make_all():
    os.makedirs(TEXDIR, exist_ok=True)
    make_intonaco()
    make_bugnato()
    make_lastre()
    make_cubetti()
    make_asfalto()
    make_dettagli()
    make_ringhiere()
    make_bugnato_liscio()
    make_archi_a()


# ---------------------------------------------------------------------------------------------------------------
# materiali
# ---------------------------------------------------------------------------------------------------------------
def build_materials():
    import morin_pav_kit as pk
    T = TEXDIR
    mats = {}
    for name in INTONACI:
        mats[f"M_Garibaldi_Intonaco_{name}"] = pk._pbr_material(
            f"M_Garibaldi_Intonaco_{name}", tex(f"T_Garibaldi_Intonaco_{name}_D"),
            f"{T}/T_Garibaldi_Intonaco_N.png", tex(f"T_Garibaldi_Intonaco_ORM"))
    for name in BUGNATI:
        mats[f"M_Garibaldi_Bugnato_{name}"] = pk._pbr_material(
            f"M_Garibaldi_Bugnato_{name}", tex(f"T_Garibaldi_Bugnato_{name}_D"),
            f"{T}/T_Garibaldi_Bugnato_N.png", tex(f"T_Garibaldi_Bugnato_ORM"))
    for name in ("Lastre", "Cubetti", "Asfalto", "Dettagli"):
        mats[f"M_Garibaldi_{name}"] = pk._pbr_material(
            f"M_Garibaldi_{name}", tex(f"T_Garibaldi_{name}_D"), f"{T}/T_Garibaldi_{name}_N.png", tex(f"T_Garibaldi_{name}_ORM"))
    # v3: bugnato liscio crema del fronte A (N/ORM propri) e atlante degli archi 23/24
    mats["M_Garibaldi_Bugnato_Crema"] = pk._pbr_material(
        "M_Garibaldi_Bugnato_Crema", tex("T_Garibaldi_Bugnato_Crema_D"), f"{T}/T_Garibaldi_BugnatoLiscio_N.png",
        tex("T_Garibaldi_BugnatoLiscio_ORM"))
    mats["M_Garibaldi_ArchiA"] = pk._pbr_material(
        "M_Garibaldi_ArchiA", tex("T_Garibaldi_ArchiA_D"), f"{T}/T_Garibaldi_ArchiA_N.png", tex("T_Garibaldi_ArchiA_ORM"))
    mats["M_Garibaldi_Ringhiere"] = pk._pbr_material(
        "M_Garibaldi_Ringhiere", tex(f"T_Garibaldi_Ringhiere_D"), f"{T}/T_Garibaldi_Ringhiere_N.png",
        tex(f"T_Garibaldi_Ringhiere_ORM"), alpha=True)
    for m in mats.values():
        img = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and "_D" in n.image.name), None)
    return mats


# ---------------------------------------------------------------------------------------------------------------
# D e ORM in JPG (CLAUDE.md §4 ammette PNG o JPG): gli FBX con Embed Textures pesano un terzo. N resta PNG; Ringhiere_D PNG (alpha).
# ---------------------------------------------------------------------------------------------------------------
def to_jpg(quality=92):
    import glob
    sc = bpy.context.scene
    ims = sc.render.image_settings
    old = (ims.file_format, ims.quality, ims.color_mode)
    out = []
    try:
        ims.file_format = "JPEG"
        ims.quality = quality
        ims.color_mode = "RGB"
        for p in sorted(glob.glob(f"{TEXDIR}/*.png")):
            b = os.path.basename(p)
            if b.endswith("_N.png") or b == "T_Garibaldi_Ringhiere_D.png":
                continue
            src = bpy.data.images.load(p)
            src.colorspace_settings.name = "Non-Color"
            w, h = src.size
            px = np.empty(w * h * 4, np.float32)
            src.pixels.foreach_get(px)
            bpy.data.images.remove(src)
            im = bpy.data.images.new("_tmp_jpg", w, h, alpha=False)
            im.colorspace_settings.name = "Non-Color"
            im.pixels.foreach_set(px)
            jp = p[:-4] + ".jpg"
            im.filepath_raw = jp
            im.file_format = "JPEG"
            im.save(quality=quality)
            bpy.data.images.remove(im)
            out.append(jp)
    finally:
        ims.file_format, ims.quality, ims.color_mode = old
    return out


def tex(name):
    """Percorso della texture: JPG se esiste, altrimenti PNG."""
    j = f"{TEXDIR}/{name}.jpg"
    return j if os.path.exists(j) else f"{TEXDIR}/{name}.png"
