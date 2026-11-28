"""verdi_tex.py — texture e materiali della Piazza Verdi (tranche 1, 2026-11-28).

Texture procedurali numpy (nessun pixel delle foto): tinte e disegni stimati dalle foto libere di ref/foto/piazza_verdi/web/
(C1, C3, C4, C10, C17, C19, F2: CC BY-SA / CC BY, usate SOLO come riferimento di colore e disegno, vedi docs/CREDITS.md).
Tutte PBR: _D (sRGB, JPG), _N (DirectX, PNG), _ORM (AO, Rough, Metal; JPG). Riuso dal kit Garibaldi: M_Garibaldi_Dettagli,
_Ringhiere, _Cubetti, _Asfalto, _Intonaco_* (stesse texture in blender/textures/garibaldi/).

    import verdi_tex as vt; importlib.reload(vt)
    vt.make_all()          # scrive blender/textures/piazza_verdi/*
    vt.build_materials()   # crea/aggiorna i materiali M_Verdi_*

Materiali nuovi (tile in metri: UV = metri / tile)
  M_Verdi_LastreScure      lastre di basaltina grigio-antracite a correre lungo X, 0,30 x 0,6-1,0 m (corridoi, asse)   tile 4
  M_Verdi_Graniglia        graniglia / calcestruzzo lavato chiaro (campi della cavea e dei settori)                     tile 4
  M_Verdi_Travertino       travertino chiaro a vene orizzontali (fasce, cordoli, gradoni, sedute)                      tile 2
  M_Verdi_Calcestruzzo     calcestruzzo rosato-beige a inerte esposto, giunti ogni 4 m (corsie bus)                    tile 4
  M_Verdi_Marciapiede      lastroni di graniglia grigia 0,60 x 0,40 (marciapiedi)                                       tile 4
  M_Verdi_Intonaco_Salmone / _Rosso   intonaci rosso-salmone (fronti F e G), N/ORM dell'intonaco Garibaldi
  M_Verdi_BugnatoLiscio_Grigio / _Bruno   bugnato liscio (Palazzo del Governo N, Palazzo degli Studi I), N/ORM Garibaldi
  M_Verdi_TravertinoConci  paramento in travertino a conci rettangolari irregolari (Poste, torre)                       tile 4
  M_Verdi_Mattoni          mattoni rossi a vista, corsi 7,5 cm (Poste)                                                  tile 2
  M_Verdi_Poste            atlante 8 x 8 m delle Poste: arcata con infisso a fasce, finestre, orologio, finestre della torre
"""
import os

import bpy
import numpy as np

import garibaldi_tex as gt
import morin_texphoto as tp

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
TEXDIR = PROJ + "/blender/textures/piazza_verdi"
GTEX = PROJ + "/blender/textures/garibaldi"
N = 2048

_c = gt._c
_noise = gt._noise


def _save(name, D, H, R, M=None, AO=None, nstr=4.0):
    os.makedirs(TEXDIR, exist_ok=True)
    D = np.clip(D, 0, 1)
    gt._save_jpg_rgb(D, f"{TEXDIR}/{name}_D.jpg")
    tp.save(tp.normal_dx(H, nstr), f"{TEXDIR}/{name}_N.png")
    if AO is None:
        AO = np.clip(1.0 - np.maximum(0, tp.blur(H, 6) - H) * 3.0, 0.4, 1.0)
    M = np.zeros_like(H) if M is None else M
    gt._save_jpg_rgb(np.dstack([AO, np.clip(R, 0.02, 1), M]), f"{TEXDIR}/{name}_ORM.jpg")


def _courses(S, size_m, row_h, lmin, lmax, seed, joint=0.006, rows_dir="y"):
    """Disegno a corsi sfalsati (tileable): ritorna distanza dal giunto (m), id del pezzo. rows_dir='y': corsi orizzontali."""
    ppm = S / size_m
    rows = int(round(size_m / row_h))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    if rows_dir == "x":
        yy, xx = xx, yy
    dist = np.zeros((S, S), np.float32)
    ids = np.zeros((S, S), np.int32)
    rng = np.random.default_rng(seed)
    for r in range(rows):
        y0, y1 = int(r * S / rows), int((r + 1) * S / rows)
        cuts = [0.0]
        while cuts[-1] < size_m - lmin:
            cuts.append(cuts[-1] + rng.uniform(lmin, lmax))
        cuts[-1] = size_m
        off = rng.uniform(0, size_m)
        xm = (xx[y0:y1] / ppm + off) % size_m
        by = yy[y0:y1] - y0
        dy = np.minimum(by, (y1 - y0) - 1 - by) / ppm
        dx = np.full_like(xm, 9.0)
        idb = np.zeros_like(xm, dtype=np.int32)
        for k, c in enumerate(cuts):
            dx = np.minimum(dx, np.minimum(np.abs(xm - c), size_m - np.abs(xm - c)))
            if k < len(cuts) - 1:
                idb[(xm >= c) & (xm < cuts[k + 1])] = r * 40 + k
        if rows_dir == "x":
            dist[:, y0:y1] = np.minimum(dx, dy).T if False else np.minimum(dx, dy)
            ids[:, y0:y1] = idb
        else:
            dist[y0:y1] = np.minimum(dx, dy)
            ids[y0:y1] = idb
    return dist, ids


# ---------------------------------------------------------------------------------------------------------------
# pavimenti
# ---------------------------------------------------------------------------------------------------------------
def make_lastre_scure(S=N):
    """Lastre del corridoio dei portali e dell'asse [F U1, U2, U5, U10; tranche 2: CORRETTA, piu' chiara e a toni variati].
    Pietra grigia fiammata (tipo Luserna) 0,30 m di larghezza, lunga 0,6-1,0 m, a correre lungo U (= X locale). Base ~(125, 125, 128)
    sRGB; lastre grigio-azzurre e grigio medio con il ~18 % beige/rosate; superficie porosa opaca, giunti sottili piu' scuri.
    Toni misurati (solo il colore medio) su U10 e U1 [SV]: nessun pixel delle foto nella texture."""
    dist, ids = _courses(S, 4.0, 0.30, 0.6, 1.0, 101)
    H = np.clip(dist / 0.004, 0, 1)
    r = np.random.default_rng(102)
    tone = r.uniform(-1, 1, 4000).astype(np.float32)[ids % 4000]
    kind = r.random(4000)[ids % 4000]
    blue = np.random.default_rng(103).uniform(-1, 1, 4000).astype(np.float32)[ids % 4000]
    pores = (np.random.default_rng(104).random((S, S)) > 0.985).astype(np.float32)
    pores = tp.blur(pores, 0.7)
    grain = _noise(S, S, 0.8, 105)
    mica = np.clip(_noise(S, S, 0.6, 107), 1.8, None) - 1.8
    lum = 1.0 + tone * 0.12 + grain * 0.045 + _noise(S, S, 14, 106) * 0.04 - pores * 0.35 + mica * 0.25
    base = np.empty((S, S, 3), np.float32)
    base[:] = _c((125, 125, 128))
    base[kind < 0.45] = _c((121, 123, 129))                        # grigio-azzurro
    base[(kind >= 0.45) & (kind < 0.82)] = _c((134, 133, 132))     # grigio medio
    base[(kind >= 0.82) & (kind < 0.92)] = _c((150, 138, 120))     # beige
    base[kind >= 0.92] = _c((150, 128, 118))                       # rosato
    D = base * lum[..., None]
    D[..., 2] *= 1.0 + blue * 0.015
    D[H < 0.5] = _c((92, 92, 92))
    Hn = H * 0.6 + grain * 0.05 - pores * 0.2
    rough = np.clip(0.78 + tone * 0.04 + pores * 0.1, 0, 1)
    AO = np.clip(0.65 + 0.35 * H - pores * 0.2, 0.4, 1)
    _save("T_Verdi_LastreScure", D, Hn, rough, AO=AO, nstr=4.0)


def make_tattile(S=1024):
    """Striscia tattile centrale [F U1, U10, U13]: pietra beige rigata, scanalature lungo U (= X, direzione di marcia) ogni 4 cm,
    giunto ogni 0,5 m. Tile 1 m (UV in metri / 1)."""
    ppm = S / 1.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    v = (yy / ppm) % 0.04
    groove = np.clip(np.minimum(v, 0.04 - v) / 0.008, 0, 1)
    grain = _noise(S, S, 0.8, 171)
    lum = 1.0 + grain * 0.04 + _noise(S, S, 20, 172) * 0.04
    D = _c((188, 172, 146))[None, None, :] * lum[..., None]
    D *= (0.78 + 0.22 * groove)[..., None]
    jx = np.minimum(xx % (S / 2), S / 2 - xx % (S / 2)) / ppm
    jnt = np.clip(jx / 0.003, 0, 1)
    D *= (0.75 + 0.25 * jnt)[..., None]
    H = groove * 0.8 * jnt + grain * 0.03
    rough = np.clip(0.75 + grain * 0.03, 0, 1)
    _save("T_Verdi_Tattile", D, H, rough, nstr=5.0)


# ---------------------------------------------------------------------------------------------------------------
# Daniel Buren (tranche 2): righe B/N 8,7 cm dei fianchi e lamiera microforata delle colonne di testa
# ---------------------------------------------------------------------------------------------------------------
def make_buren_righe(S=1024):
    """Righe verticali di Buren [F U2, U5, U12]: 5 bande B-N-B-N-B da 8,7 cm su U 0..1 (= spessore 0,435 m del portale), V in metri.
    Laccato lucido."""
    u = (np.arange(S, dtype=np.float32) + 0.5) / S
    band = np.floor(u * 5).astype(np.int32)
    white = (band % 2 == 0)
    D = np.empty((S, S, 3), np.float32)
    D[:, :] = np.where(white[None, :, None], _c((236, 236, 232)), _c((18, 18, 20)))
    D *= (1 + _noise(S, S, 40, 181) * 0.012)[..., None]
    edge = np.minimum((u * 5) % 1.0, 1 - (u * 5) % 1.0) / 5 * 0.435
    H = np.tile(np.clip(edge / 0.0015, 0, 1)[None, :], (S, 1)) + _noise(S, S, 60, 182) * 0.02
    rough = np.where(white[None, :], 0.22, 0.28) * np.ones((S, S), np.float32)
    _save("T_Verdi_Buren_Righe", D, H, rough, AO=np.ones((S, S), np.float32), nstr=2.0)


def make_buren_microforata(S=1024):
    """Lamiera microforata bianca delle colonne di testa [F U8, C2]: fori 5 mm a quinconce, passo 10 mm. Tile 0,25 m (UV metri / 0,25).
    Dietro i fori il vano interno scuro (di notte luminoso: in UEFN la D puo' fare da maschera emissiva)."""
    ppm = S / 0.25
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / ppm
    p = 0.010
    row = np.floor(yy / (p * 0.866)).astype(np.int32)
    gx = np.where(row % 2 == 0, xx % p - p / 2, (xx + p / 2) % p - p / 2)
    gy = yy % (p * 0.866) - p * 0.433
    r = np.sqrt(gx ** 2 + gy ** 2)
    hole = np.clip((0.0025 - r) / 0.0006 + 0.5, 0, 1)
    D = _c((232, 232, 228))[None, None, :] * (1 - hole[..., None]) + _c((40, 40, 42))[None, None, :] * hole[..., None]
    rough = np.clip(0.35 + hole * 0.5, 0, 1)
    _save("T_Verdi_Buren_Microforata", D, 1 - hole, rough, nstr=3.0)


def make_graniglia(S=N):
    """Graniglia / calcestruzzo lavato chiaro [F C1, C3, C10]: matrice beige-grigio chiaro con inerte bianco e grigio, giunti di
    dilatazione ogni 4 m (bordo del tile) appena visibili."""
    rng = np.random.default_rng(111)
    base = np.ones((S, S, 3), np.float32) * _c((196, 190, 178))
    low = _noise(S, S, 60, 112) * 0.03 + _noise(S, S, 12, 113) * 0.02
    D = base * (1 + low)[..., None]
    H = np.zeros((S, S), np.float32)
    for k, (dens, col, sz) in enumerate(((0.020, (238, 236, 230), 1.3), (0.015, (120, 118, 114), 1.1),
                                          (0.010, (168, 150, 128), 1.0), (0.004, (60, 58, 56), 0.9))):
        m = (rng.random((S, S)) < dens).astype(np.float32)
        m = np.clip(tp.blur(m, sz) * 6, 0, 1)
        D = D * (1 - m[..., None]) + _c(col)[None, None, :] * m[..., None]
        H += m * 0.4
    edge = np.zeros((S, S), np.float32)
    w = 3
    edge[:w, :] = 1
    edge[-w:, :] = 1
    edge[:, :w] = 1
    edge[:, -w:] = 1
    D[edge > 0] *= 0.82
    H -= edge * 0.6
    dirt = np.clip(_noise(S, S, 40, 114), 0, None) * 0.04
    D *= (1 - dirt)[..., None]
    rough = np.clip(0.86 + _noise(S, S, 8, 115) * 0.04, 0, 1)
    _save("T_Verdi_Graniglia", D, H + _noise(S, S, 0.7, 116) * 0.05, rough, nstr=3.0)


def make_travertino(S=N):
    """Travertino chiaro [F C1, C3, C10]: vene orizzontali (lungo U), pori allungati scuri, toni avorio-nocciola. Tile 2 m, con un
    giunto verticale ogni 1 m e uno orizzontale a meta' (blocchi 1,0 x 1,0 / lastre)."""
    ppm = S / 2.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    v = yy / ppm
    band = np.sin(v * 2 * np.pi * 7 + _noise(S, S, 60, 121) * 1.5) * 0.5 + _noise(S, S, 30, 122) * 0.5
    pores = np.random.default_rng(123).random((S, S)) > 0.992
    pores = tp.blur(pores.astype(np.float32), 0.6)
    pores = np.clip(np.roll(pores, 1, 1) + np.roll(pores, 2, 1) + np.roll(pores, 3, 1) + pores, 0, 1)
    lum = 1.0 + band * 0.05 + _noise(S, S, 1.0, 124) * 0.025 - pores * 0.35
    D = _c((222, 216, 202))[None, None, :] * lum[..., None]
    D[..., 2] *= 1.0 - band * 0.02
    jx = np.minimum((xx % (S / 2)), (S / 2) - (xx % (S / 2))) / ppm
    jy = np.minimum((yy % (S / 2)), (S / 2) - (yy % (S / 2))) / ppm
    H = np.clip(np.minimum(jx, jy) / 0.004, 0, 1)
    D *= (0.7 + 0.3 * H)[..., None]
    rough = np.clip(0.62 + pores * 0.25 + _noise(S, S, 6, 125) * 0.05, 0, 1)
    _save("T_Verdi_Travertino", D, H * 0.7 - pores * 0.3 + band * 0.02, rough, nstr=4.0)


def make_calcestruzzo(S=N):
    """Corsie bus [V OSM concrete; F C3, C4]: calcestruzzo rosato-beige a inerte esposto, giunto trasversale ogni 4 m (bordo tile)."""
    rng = np.random.default_rng(131)
    D = np.ones((S, S, 3), np.float32) * _c((176, 158, 146))
    D *= (1 + _noise(S, S, 50, 132) * 0.04 + _noise(S, S, 8, 133) * 0.02)[..., None]
    H = np.zeros((S, S), np.float32)
    for (dens, col, sz) in ((0.03, (205, 190, 178), 1.2), (0.02, (130, 112, 104), 1.0), (0.01, (226, 222, 214), 0.9)):
        m = np.clip(tp.blur((rng.random((S, S)) < dens).astype(np.float32), sz) * 6, 0, 1)
        D = D * (1 - m[..., None]) + _c(col)[None, None, :] * m[..., None]
        H += m * 0.5
    j = np.zeros((S, S), np.float32)
    j[:, :4] = 1
    j[:, -4:] = 1
    D[j > 0] *= 0.7
    H -= j
    tyre = np.clip(np.sin((np.arange(S) / S) * np.pi * 2) * 0, 0, 1)
    stain = np.clip(_noise(S, S, 25, 134), 0, None) * 0.035
    D *= (1 - stain)[..., None]
    rough = np.clip(0.85 + _noise(S, S, 10, 135) * 0.04, 0, 1)
    _save("T_Verdi_Calcestruzzo", D, H, rough, nstr=3.0)


def make_marciapiede(S=N):
    """Marciapiedi [F C3, C4]: lastroni di graniglia grigia 0,60 (lungo U) x 0,40 m, giunti sottili, toni leggermente diversi."""
    dist, ids = _courses(S, 4.0, 0.40, 0.6, 0.6001, 141)
    H = np.clip(dist / 0.003, 0, 1)
    tone = np.random.default_rng(142).uniform(-1, 1, 4000).astype(np.float32)[ids % 4000]
    rng = np.random.default_rng(143)
    D = np.ones((S, S, 3), np.float32) * _c((168, 166, 160))
    D *= (1 + tone * 0.05 + _noise(S, S, 20, 144) * 0.03)[..., None]
    for (dens, col) in ((0.03, (220, 218, 212)), (0.02, (96, 94, 92))):
        m = np.clip(tp.blur((rng.random((S, S)) < dens).astype(np.float32), 0.9) * 6, 0, 1)
        D = D * (1 - m[..., None]) + _c(col)[None, None, :] * m[..., None]
    D *= (0.65 + 0.35 * H)[..., None]
    rough = np.clip(0.80 + _noise(S, S, 8, 145) * 0.04, 0, 1)
    _save("T_Verdi_Marciapiede", D, H * 0.7, rough, nstr=3.0)


# ---------------------------------------------------------------------------------------------------------------
# intonaci e bugnati (D nuovi, N/ORM condivisi con Garibaldi)
# ---------------------------------------------------------------------------------------------------------------
INTONACI = {
    "Salmone": (186, 94, 72),    # A rosso-salmone [F C4 sinistra, F2]
    "Rosso": (174, 82, 64),      # C rosso piu carico [F C4 sinistra]
    "CremaRosa": (232, 206, 184),  # L piani alti crema-rosati [F U5, U13] (tranche 2)
}
BUGNATI_LISCI = {
    "Grigio": (198, 196, 190),   # N Palazzo del Governo, pietra grigio chiaro [F C17]
    "Bruno": (150, 140, 122),    # I Palazzo degli Studi, grigio-bruno [F C3, C19] (tranche 1, non piu' usato)
    "Sabbia": (198, 178, 142),   # I Palazzo degli Studi, CORRETTO: beige-sabbia calda [F U8, U15; tinta misurata, nessun pixel]
}


def make_intonaci(S=N):
    low = _noise(S, S, 120, 1) * 0.035 + _noise(S, S, 30, 2) * 0.025
    grain = _noise(S, S, 0.9, 3) * 0.03
    for name, col in INTONACI.items():
        lumv = 1.0 + low * 0.6 + grain - np.clip(_noise(S, S, 2, 12), 0, None) * 0.015
        D = _c(col)[None, None, :] * lumv[..., None]
        D[..., 0] *= 1.0 + _noise(S, S, 60, 13) * 0.012
        gt._save_jpg_rgb(np.clip(D, 0, 1), f"{TEXDIR}/T_Verdi_Intonaco_{name}_D.jpg")


def make_bugnati_lisci(S=N):
    """Stesso disegno di T_Garibaldi_BugnatoLiscio (corsi 0,40 m, giunti orizzontali marcati) per riusarne N e ORM: ricavo la
    luminanza dalla D crema di Garibaldi e la ritingo."""
    src = tp.load(f"{GTEX}/T_Garibaldi_Bugnato_Crema_D.jpg")[..., :3]
    lum = src.mean(axis=2) / (np.asarray((234, 216, 186), np.float32).mean() / 255.0)
    for name, col in BUGNATI_LISCI.items():
        D = _c(col)[None, None, :] * lum[..., None]
        D *= (1 + _noise(D.shape[0], D.shape[1], 50, 160 + len(name)) * 0.04)[..., None]
        gt._save_jpg_rgb(np.clip(D, 0, 1), f"{TEXDIR}/T_Verdi_BugnatoLiscio_{name}_D.jpg")


# ---------------------------------------------------------------------------------------------------------------
# Poste: travertino a conci, mattoni, atlante
# ---------------------------------------------------------------------------------------------------------------
def make_travertino_conci(S=N):
    """Paramento delle Poste [F C10]: conci rettangolari in travertino, corsi di altezza variabile (0,35-0,70 m) a fasce, conci
    lunghi 0,6-1,4 m, giunti sottili, toni dal miele all'avorio con macchie di dilavamento verticali."""
    ppm = S / 4.0
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    rng = np.random.default_rng(171)
    hs = []
    while sum(hs) < 4.0 - 0.35:
        hs.append(rng.choice([0.35, 0.45, 0.55, 0.70]))
    hs[-1] += 4.0 - sum(hs)
    dist = np.full((S, S), 9.0, np.float32)
    ids = np.zeros((S, S), np.int32)
    y = 0.0
    for r, h in enumerate(hs):
        y0, y1 = int(y * ppm), int((y + h) * ppm)
        cuts = [0.0]
        while cuts[-1] < 4.0 - 0.6:
            cuts.append(cuts[-1] + rng.uniform(0.6, 1.4))
        cuts[-1] = 4.0
        off = rng.uniform(0, 4)
        xm = (xx[y0:y1] / ppm + off) % 4.0
        by = yy[y0:y1] - y0
        dy = np.minimum(by, (y1 - y0) - 1 - by) / ppm
        dx = np.full_like(xm, 9.0)
        idb = np.zeros_like(xm, dtype=np.int32)
        for k, c in enumerate(cuts):
            dx = np.minimum(dx, np.minimum(np.abs(xm - c), 4.0 - np.abs(xm - c)))
            if k < len(cuts) - 1:
                idb[(xm >= c) & (xm < cuts[k + 1])] = r * 40 + k
        dist[y0:y1] = np.minimum(dx, dy)
        ids[y0:y1] = idb
        y += h
    H = np.clip(dist / 0.005, 0, 1)
    # v2 (ritocco dell'utente sul confronto con C10): travertino caldo color miele, conci di tinte diverse (miele, rosato, crema,
    # grigio, ocra scura), vene orizzontali, pori, colature nere verticali sotto i giunti e macchie di licheni [F C10 ritaglio]
    pal = np.array([(198, 164, 124), (204, 166, 134), (208, 182, 144), (190, 168, 138), (186, 152, 112), (196, 160, 120)],
                   np.float32) / 255.0
    pick = np.random.default_rng(170).integers(0, len(pal), 4000)[ids % 4000]
    tone = np.random.default_rng(172).uniform(-1, 1, 4000).astype(np.float32)[ids % 4000]
    band = np.sin(yy / ppm * 2 * np.pi * 11 + _noise(S, S, 30, 174) * 3) * 0.5 + _noise(S, S, 4, 179) * 0.5
    pores = tp.blur((np.random.default_rng(175).random((S, S)) > 0.990).astype(np.float32), 0.7)
    pores = np.clip(pores + np.roll(pores, 2, 1) + np.roll(pores, 4, 1), 0, 1)
    D = pal[pick] * (1.0 + tone * 0.07 + band * 0.05 + _noise(S, S, 1.0, 177) * 0.03 - pores * 0.35)[..., None]
    # colature: strisce verticali scure (larghe 2-7 cm) che partono dai giunti orizzontali e si sfrangiano verso il basso
    rs = np.random.default_rng(176)
    streak = np.zeros((S, S), np.float32)
    for _ in range(44):
        x = rs.uniform(0, 4.0)
        wdt = rs.uniform(0.02, 0.07)
        y_top = rs.uniform(0, 4.0)
        ln = rs.uniform(0.4, 2.2)
        k = rs.uniform(0.45, 0.95)
        dx = np.abs(((xx / ppm - x + 2.0) % 4.0) - 2.0)
        yv = (S - 1 - yy) / ppm                     # v verso l'alto
        below = ((y_top - yv) % 4.0)
        prof = np.clip(1.0 - below / ln, 0, 1) * (below < ln)
        streak = np.maximum(streak, k * prof * np.clip(1.0 - dx / wdt, 0, 1) * (0.7 + 0.3 * _noise(S, S, 3, 300 + _)))
    streak = np.clip(tp.blur(streak, 1.2), 0, 1)
    blot = np.clip(_noise(S, S, 45, 180) - 1.2, 0, None) * 0.10 + np.clip(_noise(S, S, 12, 181) - 1.8, 0, None) * 0.08
    D = D * (1.0 - streak[..., None] * 0.65) * (1.0 - blot[..., None])
    D = D * (1 - streak[..., None] * 0.15) + _c((60, 58, 52))[None, None, :] * streak[..., None] * 0.15
    D *= (0.70 + 0.30 * H)[..., None]
    rough = np.clip(0.74 + pores * 0.2 + streak * 0.1 + _noise(S, S, 6, 178) * 0.04, 0, 1)
    _save("T_Verdi_TravertinoConci", D, H * 0.8 - pores * 0.3 + band * 0.03, rough, nstr=4.0)


def make_mattoni(S=N):
    """Mattoni rossi a vista delle Poste [F C10]: 25 x 7,5 cm (corsi 0,075 + giunto 1 cm), posa a correre, tile 2 m."""
    ppm = S / 2.0
    dist, ids = _courses(S, 2.0, 2.0 / round(2.0 / 0.085), 0.26, 0.2601, 181)
    H = np.clip(dist / 0.006, 0, 1)
    tone = np.random.default_rng(182).uniform(-1, 1, 6000).astype(np.float32)[ids % 6000]
    burn = np.random.default_rng(183).random(6000)[ids % 6000] > 0.9
    D = _c((142, 80, 60))[None, None, :] * (1 + tone * 0.14 + _noise(S, S, 1.0, 184) * 0.04 + _noise(S, S, 40, 186) * 0.05)[..., None]   # v2: piu bruno [F C10]
    D[burn] *= 0.7
    mortar = H < 0.5
    D[mortar] = _c((150, 140, 124))
    rough = np.where(mortar, 0.95, 0.82).astype(np.float32)
    _save("T_Verdi_Mattoni", D, H * 0.9 + _noise(S, S, 0.8, 185) * 0.03, rough, nstr=5.0)


# atlante Poste 8 x 8 m (256 px/m): regioni (u0, v0, u1, v1) in metri, v verso l'alto
P_ARCATA = (0.0, 0.0, 2.0, 7.2)          # arcata del piano terra: infisso a fasce orizzontali, porta vetrata in basso
P_FIN = (2.0, 5.6, 3.4, 8.0)             # finestra rettangolare 1,4 x 2,4 (piani alti)
P_FIN_TORRE = (3.4, 5.6, 4.4, 8.0)       # finestra ad arco della torre 1,0 x 2,4
P_OROLOGIO = (4.4, 4.8, 7.6, 8.0)        # quadrante 3,2 x 3,2
P_FERITOIA = (7.6, 2.0, 8.0, 8.0)        # feritoia vetrata verticale 0,4 x 6,0
P_POSTAMAT = (2.0, 2.4, 3.2, 5.0)        # bancomat giallo "PostaPiccione" (grafica inventata, nessun logo)
P_PORTA = (3.4, 2.4, 4.4, 5.4)           # porta laterale in ferro
P_SWATCH = {"travertino": (2.0, 0.0, 2.6, 0.6), "ferro": (2.6, 0.0, 3.2, 0.6), "bianco": (3.2, 0.0, 3.8, 0.6),
            "pennone": (3.8, 0.0, 4.4, 0.6), "coppi": (4.4, 0.0, 8.0, 2.0), "giallo": (4.4, 2.0, 5.0, 2.6),
            "rosso": (5.0, 2.0, 5.6, 2.6), "vetro": (5.6, 2.0, 6.2, 2.6), "verde": (6.2, 2.0, 6.8, 2.6)}
P_SPRING = 0.70                          # frazione d altezza dell arcata dove parte l arco (= garibaldi_tex.ARCO_SPRING)


def make_poste_atlante(n=N):
    A = gt.Atl(n=n, size_m=8.0, bg=(60, 58, 56))
    # arcata: telaio in ferro scuro, fasce orizzontali (lamelle) nella parte alta, porta vetrata a due ante in basso
    s, U, V = A.grid(P_ARCATA)
    w, h = 2.0, 7.2
    zs = h * P_SPRING
    ell = ((U - w / 2) / (w / 2)) ** 2 + ((V - zs) / (h - zs)) ** 2
    inside = (V < zs) | (ell < 1)
    A.paint(P_ARCATA, np.ones_like(U, bool), col=_c((40, 40, 42)), h=0.0, r=0.6)
    fr = 0.08
    door_top = 2.7
    glass = inside & (U > fr) & (U < w - fr) & (V > 0.05)
    refl = np.clip(0.15 + 0.5 * (V / h), 0, 1)
    g = _c((26, 30, 34))[None, None, :] * (1 - refl[..., None]) + _c((110, 128, 146))[None, None, :] * refl[..., None] * 0.5
    A.D[s][glass] = g[glass]
    A.R[s][glass] = 0.08
    lam = glass & (V > door_top + 0.1) & (((V - door_top) / 0.22) % 1.0 < 0.55)
    A.D[s][lam] = _c((48, 50, 52))
    A.R[s][lam] = 0.5
    A.M[s][lam] = 0.5
    A.H[s][lam] = 0.6
    bars = inside & ((np.abs(V - door_top) < 0.06) | (np.abs(U - w / 2) < 0.03) | (np.abs(V - zs) < 0.05))
    A.D[s][bars] = _c((34, 34, 36))
    A.H[s][bars] = 0.8
    A.M[s][bars] = 0.6
    # cartelli verdi e bianchi incollati alle porte (orari, senza testo) [F C10]
    A.D[s][_rect(U, V, 0.25, 1.3, 0.55, 1.7)] = _c((70, 150, 90))
    A.D[s][_rect(U, V, 1.4, 1.2, 1.7, 1.6)] = _c((230, 230, 224))
    # finestra rettangolare dei piani alti: telaio scuro, 2 ante + sopraluce, tenda chiara
    gt._vetro(A, P_FIN, (60, 60, 60), 301, curtain=True)
    # finestra ad arco della torre
    s, U, V = A.grid(P_FIN_TORRE)
    w, h = 1.0, 2.4
    zs = h - w / 2
    ell = ((U - w / 2) / (w / 2)) ** 2 + ((V - zs) / (w / 2)) ** 2
    ins = (V < zs) | (ell < 1)
    A.paint(P_FIN_TORRE, np.ones_like(U, bool), col=_c((206, 186, 152)), h=0.5, r=0.7)
    A.paint(P_FIN_TORRE, ins, col=_c((24, 26, 30)), h=0.0, r=0.2)
    # orologio: disco chiaro (travertino) con 12 tacche nere a bastoncino e lancette, nessun numero [F C10]
    s, U, V = A.grid(P_OROLOGIO)
    cx = cy = 1.6
    rr = np.sqrt((U - cx) ** 2 + (V - cy) ** 2)
    ang = np.arctan2(V - cy, U - cx)
    A.paint(P_OROLOGIO, np.ones_like(U, bool), col=_c((206, 186, 152)), h=0.5, r=0.7)
    a12 = (np.abs(((ang / (2 * np.pi) * 12) % 1.0) - 0.5) > 0.5 - 0.022) & (rr > 1.05) & (rr < 1.5)
    A.paint(P_OROLOGIO, a12, col=_c((20, 20, 20)), h=0.8, r=0.4, m=0.5)
    hub = rr < 0.08
    # lancette: ore verso le 2 (az 30 gradi dalla verticale), minuti verso le 10 [F C10: 1:50 circa]
    def hand(theta_deg, L, wdt):
        th = np.radians(90 - theta_deg)
        dx, dy = np.cos(th), np.sin(th)
        t = (U - cx) * dx + (V - cy) * dy
        d = np.abs(-(U - cx) * dy + (V - cy) * dx)
        return (t > -0.1) & (t < L) & (d < wdt)
    hands = hand(55, 0.8, 0.05) | hand(300, 1.25, 0.035) | hub
    A.paint(P_OROLOGIO, hands, col=_c((20, 20, 20)), h=0.9, r=0.4, m=0.5)
    # feritoia vetrata
    s, U, V = A.grid(P_FERITOIA)
    A.paint(P_FERITOIA, np.ones_like(U, bool), col=_c((30, 32, 36)), h=0.0, r=0.15)
    A.paint(P_FERITOIA, (((V / 0.5) % 1.0) < 0.04) | (np.abs(U - 0.2) < 0.015), col=_c((40, 40, 40)), h=0.6, r=0.5, m=0.5)
    # bancomat giallo generico (nessun marchio)
    s, U, V = A.grid(P_POSTAMAT)
    A.paint(P_POSTAMAT, np.ones_like(U, bool), col=_c((236, 196, 40)), h=0.5, r=0.5)
    A.paint(P_POSTAMAT, _rect(U, V, 0.25, 1.35, 0.95, 1.85), col=_c((30, 50, 70)), h=0.2, r=0.1)
    A.paint(P_POSTAMAT, _rect(U, V, 0.3, 1.0, 0.9, 1.25), col=_c((90, 90, 90)), h=0.7, r=0.4, m=0.6)
    A.paint(P_POSTAMAT, _rect(U, V, 0.1, 2.15, 1.1, 2.5), col=_c((24, 60, 140)), h=0.5, r=0.4)
    # porta laterale
    s, U, V = A.grid(P_PORTA)
    A.paint(P_PORTA, np.ones_like(U, bool), col=_c((44, 46, 46)), h=0.5, r=0.5, m=0.5)
    A.paint(P_PORTA, ((U / 0.1) % 1.0 < 0.1), col=_c((32, 32, 34)), h=0.8)
    # tasselli
    cols = {"travertino": (206, 186, 152), "ferro": (40, 40, 42), "bianco": (232, 230, 224), "pennone": (190, 192, 194),
            "giallo": (236, 196, 40), "rosso": (190, 30, 30), "vetro": (30, 34, 40), "verde": (52, 92, 62)}
    for k, c in cols.items():
        reg = P_SWATCH[k]
        s, U, V = A.grid(reg)
        A.paint(reg, np.ones_like(U, bool), col=_c(c), h=0.3, r=0.3 if k in ("pennone", "vetro") else 0.7,
                m=0.8 if k in ("pennone", "ferro") else 0.0)
    gt._tegole(A, P_SWATCH["coppi"], 191)
    _save("T_Verdi_Poste", A.D, A.H, A.R, A.M, nstr=5.0)


def _rect(U, V, u0, v0, u1, v1):
    return (U >= u0) & (U < u1) & (V >= v0) & (V < v1)


def make_all():
    os.makedirs(TEXDIR, exist_ok=True)
    make_lastre_scure()
    make_tattile()
    make_buren_righe()
    make_buren_microforata()
    make_graniglia()
    make_travertino()
    make_calcestruzzo()
    make_marciapiede()
    make_intonaci()
    make_bugnati_lisci()
    make_travertino_conci()
    make_mattoni()
    make_poste_atlante()
    make_coppi()


def build_materials():
    import morin_pav_kit as pk
    T = TEXDIR
    mats = {}
    for name in ("LastreScure", "Tattile", "Buren_Righe", "Buren_Microforata", "Graniglia", "Travertino", "Calcestruzzo", "Marciapiede", "TravertinoConci", "Mattoni", "Poste", "Coppi"):
        mats[f"M_Verdi_{name}"] = pk._pbr_material(f"M_Verdi_{name}", f"{T}/T_Verdi_{name}_D.jpg", f"{T}/T_Verdi_{name}_N.png",
                                                   f"{T}/T_Verdi_{name}_ORM.jpg")
    for name in INTONACI:
        mats[f"M_Verdi_Intonaco_{name}"] = pk._pbr_material(
            f"M_Verdi_Intonaco_{name}", f"{T}/T_Verdi_Intonaco_{name}_D.jpg", f"{GTEX}/T_Garibaldi_Intonaco_N.png",
            gt.tex("T_Garibaldi_Intonaco_ORM"))
    for name in BUGNATI_LISCI:
        mats[f"M_Verdi_BugnatoLiscio_{name}"] = pk._pbr_material(
            f"M_Verdi_BugnatoLiscio_{name}", f"{T}/T_Verdi_BugnatoLiscio_{name}_D.jpg", f"{GTEX}/T_Garibaldi_BugnatoLiscio_N.png",
            gt.tex("T_Garibaldi_BugnatoLiscio_ORM"))
    mats.update(buren_materials())
    return mats


# tinte dei portali [S, scheda §5.6: blu/giallo campionati in U2, arancio/verde da C5 e U1, da tarare in UEFN]
BUREN_TINTE = {
    "Arancio": ((225, 70, 35), 0.22, 0.0),
    "Verde": ((40, 165, 50), 0.22, 0.0),
    "Giallo": ((245, 205, 30), 0.22, 0.0),
    "Blu": ((30, 140, 215), 0.22, 0.0),
    "NeroOpaco": ((14, 14, 15), 0.75, 0.0),
    "Specchio": ((235, 236, 238), 0.03, 1.0),     # acciaio a specchio: in UEFN il riflesso lo danno Lumen/SSR
    "Profilo": ((200, 202, 204), 0.30, 1.0),      # profilo metallico chiaro di ~2 cm sul bordo delle facce
    "Bianco": ((238, 238, 234), 0.30, 0.0),       # colonne di testa: laccato bianco
    "VetroVerde": ((22, 120, 70), 0.12, 0.0),     # righe verdi delle colonne della vasca (ceramica o vetro [S])
}


def _const_material(name, rgb, rough, metal):
    """Materiale a tinta piena (nessuna texture). In UEFN: istanza di un materiale base con Base Color / Roughness / Metallic."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    out = next(nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    lin = [((c / 255.0 + 0.055) / 1.055) ** 2.4 if c / 255.0 > 0.04045 else c / 255.0 / 12.92 for c in rgb]
    b.inputs["Base Color"].default_value = (*lin, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    mat.diffuse_color = (*lin, 1.0)
    mat["verdi_srgb"] = list(rgb)
    mat["verdi_roughness"] = rough
    mat["verdi_metallic"] = metal
    return mat


def buren_materials():
    mats = {}
    for k, (rgb, r, m) in BUREN_TINTE.items():
        mats[f"M_Verdi_Buren_{k}"] = _const_material(f"M_Verdi_Buren_{k}", rgb, r, m)
    # nero opaco: riflesso speculare ridotto (con il 4 % standard il cielo lo schiarisce fino al grigio; in U7/U12 e' nero pieno)
    nero = mats["M_Verdi_Buren_NeroOpaco"]
    next(nd for nd in nero.node_tree.nodes if nd.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0.1
    nero["verdi_specular"] = 0.1
    # slot segnaposto delle due facce grandi: materiali distinti (con lo stesso materiale l'FBX fonderebbe gli slot); di default specchio
    for k in ("FacciaA", "FacciaB"):
        mats[f"M_Verdi_Buren_{k}"] = _const_material(f"M_Verdi_Buren_{k}", BUREN_TINTE["Specchio"][0], 0.03, 1.0)
    return mats


def make_coppi(n=1024):
    """Coppi del tetto delle Poste [F C10]: stesso disegno dei coppi dell'atlante Garibaldi, su un tile di 4 x 4 m (M_Verdi_Coppi)."""
    A = gt.Atl(n=n, size_m=4.0, bg=(160, 90, 60))
    gt._tegole(A, (0.0, 0.0, 4.0, 4.0), 192)
    _save("T_Verdi_Coppi", A.D, A.H, A.R, A.M, nstr=4.0)
