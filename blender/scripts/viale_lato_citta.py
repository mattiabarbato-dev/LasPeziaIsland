"""viale_lato_citta.py — lato citta' di Viale Italia davanti alle strisce d'andata (v1, 2026-11-26).

Scheda: ref/viale_lato_citta_pin.md (geo-scout 2026-11-26). Foto: ref/foto/vista/pin*.png, incrocio_*_verso_giardini.png,
viale armando diaz.png, giostre*, giardini* (catture Street View dell'utente: deroga [SV] di CLAUDE.md §5; dai ritagli si
prendono solo colori e dettaglio fine, niente UI, persone, targhe, scritte o loghi reali).

Contenuto (priorita' P1 della scheda §6.1):
  SM_Viale_Padiglione          "LA PUNTINA" (Pin): impronta OSM 2013, fronte a Y 151,0 [S], gronda 5,0 [S], tetto a padiglione
  SM_Viale_PadiglioneAnnesso   "TERRAZZA OLIVONA": corpo basso a tetto piano con cassonetto-insegna sul tetto
  SM_Viale_RecinzioneOgive_Mod4m, SM_Viale_SiepeFotinia_Mod4m, SM_Viale_SiepeVerde_Mod4m, SM_Viale_SiepeBassa_Mod4m
  SM_Viale_Magnolia            Magnolia grandiflora ~8,5 m, card masked two-sided
  SM_Viale_FasciaCitta_Mod19m  aiuola + ciclabile (tratteggio) + marciapiede fino alla recinzione (Y 138,75-147,5)
  SM_Viale_Diaz_Imbocco        Viale Armando Diaz da Y 138,75 a Via Chiodo (Y ~300), sosta, cerchio dipinto, freccia
  SM_Viale_Parco_Dehors        piano del dehors e vialetto in ghiaietto dentro la recinzione (davanti al Pin)
  SM_Viale_SemaforoSbraccio, SM_Viale_PaloVarcoZTL, SM_Viale_Centralina_A/_B, SM_Viale_PannelloParco, SM_Viale_PaloCartelliZTL

Coordinate: progetto (m), X lungo la passeggiata verso NE, Y verso la citta', Z in alto. UE = (100 X, -100 Y, 100 Z),
yaw UE = -yaw Blender (docs/scala.md).

Esegui in blender/viale_lato_citta.blend:
    import sys, importlib; sys.path.append(r".../blender/scripts")
    import viale_lato_citta as vl; importlib.reload(vl)
    vl.setup_file()          # SOLO la prima volta: file nuovo + contesto collegato da arte_incrocio.blend (+ riusi)
    vl.make_textures(); vl.build_materials(); vl.build_all()
    rows = vl.layout(); vl.write_csv(rows); vl.build_context(rows)
    vl.export_all(); vl.cameras(); vl.renders()
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import morin_pav_kit as pk
import morin_texphoto as tp
import morin_molo as mm
import morin_atlas_v2 as av

PROJ = pk.PROJ
BLEND = PROJ + "/blender/viale_lato_citta.blend"
TEXDIR = PROJ + "/blender/textures/viale_lato_citta"
FOTO = PROJ + "/ref/foto/vista"
EXPDIR = PROJ + "/exports/viale_lato_citta"
KIT = "VLC_Kit"
CTX = "VLC_Contesto"

# =================================================================================================================
# dati [V] OSM / [F] foto / [S] stima
# =================================================================================================================
PIN_X0, PIN_X1 = 24.85, 50.16            # [V] impronta 2013
PIN_Y0 = 151.0                           # [S] fronte arretrato di ~0,9 m rispetto all'import (dehors in pin3)
PIN_Y1 = 162.87                          # [V]
PIN_RX0, PIN_RX1, PIN_RY1 = 32.74, 44.0, 176.3   # corpo posteriore [V]
PIN_ORIG = ((PIN_X0 + PIN_X1) / 2, PIN_Y0, 0.15)  # centro del fronte a terra (quota marciapiede)
H_GRONDA = 5.0                           # [S] D1 (persone e auto in pin, pin2, pin3)
Z_ZOC, Z_V1, Z_TRAVE, Z_V2, Z_FASCIA = 0.30, 2.65, 3.00, 4.55, 5.0   # [S] da pin2/pin: due ordini (sotto ~2,35, sopra ~1,55), fascia 0,45
PASSO = 2.3                              # [F] 11 campate sul fronte (25,3 m)
PIL_W, PIL_D = 0.5, 0.15                 # pilastri in rilievo
ROOF_PITCH = 15.0                        # [F] forma · [S] pendenza
ROOF_OV = 0.40
ANN = dict(x0=50.16, x1=58.2, y0=150.5, y1=158.5, h=4.0)   # annesso [S] (pin, pin3, pin4)
ANN_ORIG = ((ANN["x0"] + ANN["x1"]) / 2, ANN["y0"], 0.15)

Y_CORD = 138.75                          # cordolo lato citta' del modello (morin_viale.BANDE)
Y_CICL = (140.15, 142.65)                # [V] OSM width 2.5
Y_RECINZ = 147.5                         # [V] way 913139320 (147,48 a X 17,6 -> 146,74 a X 168)
Z_FASCIA_S = 0.16                        # 1 cm sopra la banda esistente (Z 0,15) del modulo viale/incrocio
RECINZ_FRONTE = [(17.63, 147.48), (61.72, 147.27), (167.94, 146.74)]       # [V]
RECINZ_DIAZ = [(17.63, 147.48), (17.78, 153.31), (18.75, 191.86)]          # [V]
CANCELLO_DIAZ = (17.78, 153.31)          # [V] node 9806153983
CANCELLO_CARRAIO = (61.72, 147.27)       # [V] node 9806153984

DIAZ_X = (5.2, 13.8)                     # cordoli [F] incrocio + viale armando diaz.png, asse OSM X 9,5 [V]
DIAZ_MW = (0.6, 5.2)                     # marciapiede ovest sotto i platani [S]
DIAZ_ME = (13.8, 17.55)                  # marciapiede est fino alla recinzione del parco [V recinzione · S resto]
DIAZ_Y1 = 292.0                          # fine di Diaz su Via Chiodo [V OSM (12,3; 298) asse]
CHIODO_Y = (292.0, 303.0)                # Via Chiodo [S] larghezza

# =================================================================================================================
# utilita'
# =================================================================================================================
def local_mat(name):
    """Materiale LOCALE (non quello collegato dal contesto con lo stesso nome)."""
    return next((m for m in bpy.data.materials if m.name == name and m.library is None), None)


def _img_local(path, noncolor):
    name = os.path.basename(path)
    im = next((i for i in bpy.data.images if i.name == name and i.library is None), None)
    if im is None:
        im = bpy.data.images.load(path)
        im.name = name
    else:
        im.filepath = path
        im.reload()
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    return im


def pbr(name, base, alpha=False, emit=None):
    """Materiale PBR locale (D sRGB, N DirectX, ORM) come pk._pbr_material, ma senza toccare i materiali collegati."""
    mat = local_mat(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        if mat.name != name:     # esiste un omonimo collegato: il locale prende il nome esatto
            mat.name = name
    mat.use_nodes = True
    nt = mat.node_tree
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    out = next(nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    td = nt.nodes.new("ShaderNodeTexImage"); td.image = _img_local(base + "_D.png", False)
    nt.links.new(td.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(td.outputs["Alpha"], b.inputs["Alpha"])
        for attr, val in (("surface_render_method", "DITHERED"), ("blend_method", "CLIP")):
            try:
                setattr(mat, attr, val)
            except (AttributeError, TypeError):
                pass
        mat.use_backface_culling = False
    to = nt.nodes.new("ShaderNodeTexImage"); to.image = _img_local(base + "_ORM.png", True)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(to.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[1], b.inputs["Roughness"])
    nt.links.new(sep.outputs[2], b.inputs["Metallic"])
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = _img_local(base + "_N.png", True)
    sepn = nt.nodes.new("ShaderNodeSeparateColor")
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    comb = nt.nodes.new("ShaderNodeCombineColor")
    nm_ = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], sepn.inputs[0])
    nt.links.new(sepn.outputs[0], comb.inputs[0])
    nt.links.new(sepn.outputs[1], inv.inputs[1])
    nt.links.new(inv.outputs[0], comb.inputs[1])
    nt.links.new(sepn.outputs[2], comb.inputs[2])
    nt.links.new(comb.outputs[0], nm_.inputs["Color"])
    nt.links.new(nm_.outputs[0], b.inputs["Normal"])
    return mat


def ue_row(asset, nome, x, y, z, yaw=0.0, scala=1.0, nota=""):
    return dict(asset=asset, nome=nome, x=x, y=y, z=z, yaw=yaw, scala=scala, nota=nota)


# =================================================================================================================
# 0. file nuovo e contesto
# =================================================================================================================
CTX_SRC = PROJ + "/blender/arte_incrocio.blend"
CTX_COLLS = ("INCR_Contesto", "VIALE_Contesto", "PARK_Contesto", "PARK_Contesto_Istanze", "VIALE_CtxFondale",
             "INCR_Molo_Link", "GIARDINI_Contesto", "CHIOSCO_Contesto")
# nel progetto UEFN sono nascosti o da togliere (scheda §5-6.2): non entrano nel contesto dei render
CTX_ESCLUSI = ("CTXI_Fondale_EdificioVetrate_00", "CTXI_GiardiniPubblici_Platano_03", "CTXI_GiardiniPubblici_Platano_05",
               "CTXI_GiardiniPubblici_Platano_06", "CTXI_GiardiniPubblici_Platano_07", "CTXI_Semaforo_01")
# riusi (asset gia' esportati) collegati per i render: (file .blend, oggetto)
RIUSI = {
    "SM_Morin_PinoDomestico": "arte_molo.blend", "SM_Albero_LatifogliaA": "arte_molo.blend",
    "SM_Albero_LatifogliaB": "arte_molo.blend",
    "SM_Morin_LampionePastorale": "arte_molo_italia.blend",
    "SM_Molo_Ombrellone3x3": "arte_dettagli_radice.blend",
    "SM_Garibaldi_Bicicletta": "piazza_garibaldi.blend", "SM_Garibaldi_Cestino": "piazza_garibaldi.blend",
    "SM_Morin_Auto_A_v2_Bianco": "arte_incrocio.blend", "SM_Morin_Auto_B_v2_Argento": "arte_incrocio.blend",
    "SM_Morin_Auto_C_v2_BluScuro": "arte_incrocio.blend", "SM_Morin_Auto_B_v2_GrigioScuro": "arte_incrocio.blend",
    "SM_Morin_Auto_A_v2_Rosso": "arte_incrocio.blend", "SM_Morin_Auto_C_v2_BiancoPerla": "arte_incrocio.blend",
    "SM_Morin_Auto_C_v2_Nero": "arte_incrocio.blend", "SM_Morin_Auto_A_v2_Azzurro": "arte_incrocio.blend",
    "SM_Fondale_Palazzo_A": "arte_incrocio.blend", "SM_Fondale_Palazzo_B": "arte_incrocio.blend",
    "SM_Fondale_Palazzo_C": "arte_incrocio.blend",
}


def setup_file():
    """File nuovo vuoto; contesto COLLEGATO (link, non copiato) da arte_incrocio.blend e arte_molo.blend."""
    bpy.ops.wm.read_homefile(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0
    ctx = pk._coll(CTX)
    # oggetti dei contesti di arte_incrocio, tranne gli esclusi e le auto in sosta su Viale Italia (nascoste in UEFN)
    with bpy.data.libraries.load(CTX_SRC, link=True) as (src, dst):
        dst.collections = [c for c in src.collections if c in CTX_COLLS]
        dst.worlds = ["W_Molo"]
        dst.objects = ["SUN_Molo"]
    n = 0
    for c in dst.collections:
        for o in c.all_objects:
            if o.name.startswith("UCX_") or o.name in CTX_ESCLUSI:
                continue
            if o.type == "MESH" and o.data and "_Auto_" in o.data.name and o.matrix_world.translation.y > 119.0:
                continue
            if o.name not in ctx.objects:
                ctx.objects.link(o)
                n += 1
    # passeggiata, palme, ponte (blockout) da arte_molo
    with bpy.data.libraries.load(PROJ + "/blender/arte_molo.blend", link=True) as (src, dst2):
        dst2.collections = [c for c in src.collections if c in ("CTX_Contesto",)]
    for c in dst2.collections:
        for o in c.all_objects:
            if not o.name.startswith(("UCX_", "REF_")) and o.name not in ctx.objects:
                ctx.objects.link(o)
                n += 1
    # riusi
    byfile = {}
    for ob, f in RIUSI.items():
        byfile.setdefault(f, []).append(ob)
    for f, obs in byfile.items():
        with bpy.data.libraries.load(PROJ + "/blender/" + f, link=True) as (src, dst3):
            dst3.objects = [o for o in src.objects if o in obs]
    s.world = dst.worlds[0] if dst.worlds else None
    if dst.objects:
        s.collection.objects.link(dst.objects[0])
    pk._coll(KIT)
    try:
        s.render.engine = "BLENDER_EEVEE"
    except TypeError:
        pass
    try:
        s.view_settings.view_transform = "AgX"
        s.view_settings.exposure = -0.6
    except TypeError:
        pass
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    return n


# =================================================================================================================
# 1. texture
# =================================================================================================================
_PH = {}


def photo(fn):
    if fn not in _PH:
        _PH[fn] = tp.load(f"{FOTO}/{fn}")[..., :3]
    return _PH[fn]


def _crop(fn, box):
    y0, y1, x0, x1 = box
    return photo(fn)[y0:y1, x0:x1]


def _save_set(name, rgb_top, h_top, rough, metal, alpha=None, strength=3.0):
    """Array con riga 0 = ALTO (come le foto)."""
    n, ao = mm._normal_ao(h_top, strength, 4.0, 3.0)
    d = np.clip(rgb_top, 0, 1)
    if alpha is not None:
        d = np.dstack([d, np.clip(alpha, 0, 1)])
    os.makedirs(TEXDIR, exist_ok=True)
    for suf, arr in (("D", d), ("N", n), ("ORM", mm._orm(ao, rough, metal))):
        tp.save(arr, f"{TEXDIR}/{name}_{suf}.png")
    return [f"{name}_{s}" for s in ("D", "N", "ORM")]


def tex_intonaco(size=1024, seed=7):
    """Intonaco rosa-salmone, ripetibile ogni 2 m. Dettaglio fine dal muro pieno del Pin in pin2 [SV, x 718-785, y 100-230];
    colore portato a #D9A88E (scheda §3.3, luce piena)."""
    a = _crop("pin2.png", (100, 230, 718, 785))
    a = tp.resize(a, a.shape[1] * 4, a.shape[0] * 4)
    hp = np.clip(tp.highpass(tp.lum(a), 5.0), 0.85, 1.15)
    syn = tp.splat_synth(hp[..., None], size, 128, 400, seed=seed)[..., 0]
    syn = syn / syn.mean()
    big = mm._noise(size, size, 60, seed + 1)
    mid = mm._noise(size, size, 6, seed + 2)
    base = np.array([217, 168, 142], np.float32) / 255.0
    k = (syn - 1) * 0.6 + 1 + 0.035 * big + 0.02 * mid
    rgb = base[None, None, :] * k[..., None]
    # leggere colature verticali (scheda: sotto le gronde)
    st = tp.resize(mm._noise(size, 32, 2, seed + 3)[..., None], size, size)[..., 0]
    rgb *= (1 - 0.03 * np.clip(st, 0, None))[..., None]
    h = 0.5 + 0.5 * (syn - 1) + 0.05 * mid
    return _save_set("T_Viale_Pin_Intonaco", rgb, h, np.full((size, size), 0.9, np.float32),
                     np.zeros((size, size), np.float32), strength=2.0)


def tex_tetto(size=1024, seed=11):
    """Lamiera grigia a giunti rialzati (passo 0,5 m su 2 m di tile) [F pin: tetto grigio medio #6C706C, giunti sottili]."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    u = (xx * 4) % 1.0                               # 4 giunti per tile da 2 m
    seam = np.exp(-((u - 0.5) / 0.012) ** 2)
    base = np.array([108, 112, 108], np.float32) / 255.0
    big = mm._noise(size, size, 40, seed)
    streak = tp.resize(mm._noise(size // 8, size, 4, seed + 1)[..., None], size, size)[..., 0]
    k = 1 + 0.05 * big + 0.03 * streak - 0.06 * seam
    rgb = base[None, None, :] * k[..., None]
    h = 0.5 + 0.4 * seam + 0.02 * big
    return _save_set("T_Viale_Pin_Tetto", rgb, h, np.full((size, size), 0.55, np.float32) + 0.05 * big,
                     np.full((size, size), 0.35, np.float32), strength=4.0)


def _hedge_tex(name, fn, box, size_w, size_h, tint, seed, patch=72):
    """Siepe ripetibile (4 m x h) sintetizzata da toppe di una striscia di foto [SV]; tinta media portata a `tint`."""
    a = _crop(fn, box)
    a = tp.resize(a, int(a.shape[1] * 2.5), int(a.shape[0] * 2.5))
    side = max(size_w, size_h)
    syn = tp.splat_synth(a, side, patch, int((side / patch) ** 2 * 6), seed=seed)
    syn = tp.resize(syn, size_w, size_h)
    syn = tp.match_color(syn, tint, 1.1)
    g = tp.lum(syn)
    h = tp.blur(g, 1.0)
    r = np.full(g.shape, 0.8, np.float32)
    return _save_set(name, syn, h, r, np.zeros_like(g), strength=3.0)


def _palette(fn, box, cond, n=4096, seed=0):
    a = _crop(fn, box).reshape(-1, 3)
    a = a[cond(a)]
    rng = np.random.default_rng(seed)
    return a[rng.integers(0, len(a), n)]


def _leafy(name, pal, alt, alt_frac, W=1024, H=512, ppm=256, leaf=(0.035, 0.07), n=26000, seed=0, rough=0.7):
    """Siepe ripetibile (W/ppm x H/ppm m) fatta di foglioline ellittiche disegnate con colori presi dalla foto [SV: solo
    colori]; le foglie dopo stanno davanti (piu' chiare); bordi periodici (texture tileable)."""
    rng = np.random.default_rng(seed)
    C = np.zeros((H, W, 3), np.float32) + np.median(pal, 0) * 0.35
    Hh = np.zeros((H, W), np.float32)
    AO = np.full((H, W), 0.45, np.float32)
    for i in range(n):
        depth = i / n
        L = rng.uniform(*leaf) * ppm
        Wd = L * rng.uniform(0.38, 0.55)
        th = rng.uniform(0, np.pi)
        sz = int(L * 1.1) + 2
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) - sz / 2
        u = xx * np.cos(th) + yy * np.sin(th)
        v = -xx * np.sin(th) + yy * np.cos(th)
        m = ((u / (L / 2)) ** 2 + (v / (Wd / 2)) ** 2 <= 1).astype(np.float32)
        base = alt[rng.integers(0, len(alt))] if rng.random() < alt_frac else pal[rng.integers(0, len(pal))]
        # luce dall'alto: le foglie in alto nella texture (riga 0) piu' chiare
        top = 1.0 + 0.15 * (1 - cy / H)
        col = np.clip(base * (0.55 + 0.6 * depth) * top * rng.uniform(0.9, 1.1), 0, 1)
        c = col[None, None, :] * (1 + 0.12 * (v / (Wd / 2)))[..., None]
        ys = (np.arange(sz) + int(cy - sz / 2)) % H
        xs = (np.arange(sz) + int(cx - sz / 2)) % W
        ix = np.ix_(ys, xs)
        mk = m[..., None]
        C[ix] = C[ix] * (1 - mk) + c * mk
        Hh[ix] = Hh[ix] * (1 - m) + (0.3 + 0.7 * depth) * m
        AO[ix] = AO[ix] * (1 - m) + (0.5 + 0.5 * depth) * m
    # ciuffi: modulazione a grande scala (periodica) di luce e profondita'
    clump = tp.blur(np.random.default_rng(seed + 99).standard_normal((H, W)).astype(np.float32), 18)
    clump = clump / (clump.std() + 1e-6)
    C = np.clip(C * (1 + 0.18 * clump)[..., None], 0, 1)
    Hh = Hh + 0.25 * clump
    AO = np.clip(AO * (1 + 0.15 * clump), 0, 1)
    n_, ao = mm._normal_ao(Hh, 3.0, 4.0, 3.0)
    ao = np.minimum(ao, AO)
    os.makedirs(TEXDIR, exist_ok=True)
    tp.save(C, f"{TEXDIR}/{name}_D.png")
    tp.save(n_, f"{TEXDIR}/{name}_N.png")
    tp.save(mm._orm(ao, np.full_like(ao, rough), np.zeros_like(ao)), f"{TEXDIR}/{name}_ORM.png")
    return [f"{name}_{s}" for s in ("D", "N", "ORM")]


def tex_siepi():
    # fotinia: rossi della siepe in pin.png (x 585-1470, y 440-498) + verde scuro delle foglie vecchie (pin3)
    rng = np.random.default_rng(5)

    def fam(cols, n, var=0.10):
        cols = np.array(cols, np.float32)
        p = cols[rng.integers(0, len(cols), n)]
        return np.clip(p * rng.uniform(1 - var, 1 + var, (n, 1)), 0, 1)

    # fotinia: mediana in foto #5D3831 (scheda §4.1); foglie giovani rosso vivo, vecchie verde scuro
    red_ph = _palette("pin.png", (440, 498, 585, 1470), lambda a: (a[:, 0] > a[:, 1] + 0.12) & (a.sum(1) > 0.35), seed=1)
    red = np.concatenate([0.35 * red_ph[:2048] + 0.65 * fam([(0.52, 0.10, 0.07), (0.40, 0.11, 0.09), (0.30, 0.10, 0.08),
                                                             (0.60, 0.16, 0.10)], 2048)], 0)
    dk = fam([(0.13, 0.17, 0.08), (0.10, 0.13, 0.07), (0.20, 0.16, 0.08)], 1024)
    out = _leafy("T_Viale_Fotinia", red, dk, 0.25, leaf=(0.05, 0.09), n=16000, seed=31, rough=0.6)
    gr_ph = _palette("pin3.png", (528, 600, 650, 1260), lambda a: (a[:, 1] > a[:, 0] + 0.02) & (a[:, 1] > a[:, 2] + 0.04),
                     seed=3)
    gr = 0.5 * gr_ph[:2048] + 0.5 * fam([(0.24, 0.34, 0.12), (0.18, 0.27, 0.10), (0.30, 0.38, 0.16), (0.14, 0.21, 0.08)], 2048)
    out += _leafy("T_Viale_SiepeVerde", gr, gr * 0.55, 0.3, leaf=(0.03, 0.055), n=30000, seed=37, rough=0.7)
    return out


def tex_recinzione(W=1024, H=512):
    """Modulo 4 x 2 m (256 px/m): barre verticali passo 0,12, due correnti, montanti doppi con archetto a ogiva ogni 2 m,
    puntali a sfera [F pin2, dopo_pin_giostre]. Grigio antracite, alfa per il materiale masked."""
    ppm = W / 4.0
    c = av.Canvas(0, 4, 0, 2, ppm, bg=(0.2, 0.2, 0.2), rough=0.6, metal=0.6)
    alpha = np.zeros((c.H, c.W), np.float32)
    col = (0.17, 0.18, 0.19)

    def mark(mask):
        nonlocal alpha
        alpha = np.maximum(alpha, np.clip(mask, 0, 1))

    X, Y = c.X, c.Y
    aa = 1.0 / ppm
    for x in np.arange(0.06, 4.0, 0.12):
        mark(np.clip((0.011 - np.abs(X - x)) / aa + 0.5, 0, 1) * (Y < 1.55))
        mark(np.clip((0.022 - np.hypot(X - x, Y - 1.57)) / aa + 0.5, 0, 1))
    for y in (0.14, 1.42):
        mark(np.clip((0.016 - np.abs(Y - y)) / aa + 0.5, 0, 1))
    for x0 in (0.0, 2.0, 4.0):
        for xp in (x0 - 0.13, x0 + 0.13):
            mark(np.clip((0.016 - np.abs(X - xp)) / aa + 0.5, 0, 1) * (Y < 1.62))
        # ogiva: due archi di cerchio (raggio 0,26) centrati sui montanti opposti, punta a 1,86 m
        for sgn in (-1, 1):
            cx = x0 - sgn * 0.13
            d = np.hypot(X - cx, Y - 1.62)
            arc = np.clip((0.013 - np.abs(d - 0.26)) / aa + 0.5, 0, 1)
            side = (X - x0) * sgn >= -0.002
            mark(arc * side * (Y >= 1.62) * (Y < 1.87))
        mark(np.clip((0.03 - np.hypot(X - x0, Y - 1.88)) / aa + 0.5, 0, 1))
    alpha = alpha[:, :c.W]
    rgb = np.zeros((c.H, c.W, 3), np.float32) + np.array(col, np.float32)
    rgb *= (1 + 0.08 * mm._noise(c.H, c.W, 3, 5))[..., None]
    h = 0.5 + 0.3 * alpha
    # riga 0 = basso nella tela: capovolgo per _save_set (riga 0 = alto)
    return _save_set("T_Viale_Recinzione", rgb[::-1], h[::-1], np.full(alpha.shape, 0.55, np.float32),
                     np.full(alpha.shape, 0.5, np.float32), alpha=alpha[::-1], strength=2.0)


def _magnolia_palette(n=4096, seed=0):
    """Verde scuro lucido della chioma delle magnolie in pin4 (x 1050-1560, y 100-560), senza cielo [SV: solo colori]."""
    a = _crop("pin4.png", (100, 560, 1050, 1560)).reshape(-1, 3)
    s = a.sum(1)
    ok = (a[:, 1] >= a[:, 2]) & (s > 0.12) & (s < 1.25) & (a[:, 2] < 0.45)
    a = a[ok]
    rng = np.random.default_rng(seed)
    return a[rng.integers(0, len(a), n)]


def tex_magnolia(seed=55):
    """Atlante 2048 della chioma: 4 ciuffi di foglie ellittiche lucide (8-18 cm), rovescio bruno-ruggine qua e la'."""
    S = 1024
    pal = _magnolia_palette(seed=seed)
    D = np.zeros((2 * S, 2 * S, 4), np.float32)
    Hh = np.zeros((2 * S, 2 * S), np.float32)
    AO = np.ones((2 * S, 2 * S), np.float32)
    R = np.full((2 * S, 2 * S), 0.65, np.float32)
    rust = np.array([0.30, 0.19, 0.11], np.float32)
    rngp = np.random.default_rng(seed + 1)
    ctrl = np.array([(0.13, 0.20, 0.09), (0.18, 0.25, 0.11), (0.10, 0.15, 0.07), (0.22, 0.28, 0.13)], np.float32)
    pal = 0.35 * pal + 0.65 * ctrl[rngp.integers(0, 4, len(pal))] * rngp.uniform(0.9, 1.1, (len(pal), 1))
    for q in range(4):
        rng = np.random.default_rng(seed + q * 13)
        C = np.zeros((S, S, 3), np.float32)
        A = np.zeros((S, S), np.float32)
        Hq = np.zeros((S, S), np.float32)
        Aq = np.ones((S, S), np.float32)
        Rq = np.full((S, S), 0.65, np.float32)
        # rametti
        Q = {"c": C, "a": A, "h": Hq, "ao": Aq}
        for k in range(7):
            ang = rng.uniform(0, 2 * np.pi)
            L = rng.uniform(0.22, 0.42) * S
            cx, cy = S / 2 + rng.normal(0, 25), S / 2 + rng.normal(0, 25)
            mm._line(Q, cx, cy, cx + np.cos(ang) * L, cy + np.sin(ang) * L, 3, np.array([0.30, 0.26, 0.20], np.float32),
                     0.3, 0.5)
        nleaf = 900
        for i in range(nleaf):
            r = S * 0.40 * np.sqrt(rng.uniform(0, 1))
            a_ = rng.uniform(0, 2 * np.pi)
            cx, cy = S / 2 + r * np.cos(a_), S / 2 + r * np.sin(a_)
            L = rng.uniform(70, 120)
            Wd = L * rng.uniform(0.30, 0.40)
            th = a_ + rng.normal(0, 0.6)
            sz = int(L * 1.1) | 1
            y0, x0 = int(cy - sz / 2), int(cx - sz / 2)
            if y0 < 0 or x0 < 0 or y0 + sz > S or x0 + sz > S:
                continue
            yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32) - sz / 2
            u = xx * np.cos(th) + yy * np.sin(th)
            v = -xx * np.sin(th) + yy * np.cos(th)
            m = ((u / (L / 2)) ** 2 + (v / (Wd / 2)) ** 2 <= 1).astype(np.float32)
            vein = np.clip(1 - np.abs(v) / 2.0, 0, 1) * m
            depth = i / nleaf
            under = rng.random() < 0.05
            base = rust if under else pal[rng.integers(0, len(pal))]
            col = np.clip(base * (0.75 + 0.45 * depth) * rng.uniform(0.92, 1.08), 0, 1)
            shade = 1 + 0.18 * (v / (Wd / 2))          # piega lungo la nervatura
            c = col[None, None, :] * np.clip(shade, 0.7, 1.3)[..., None] * (1 + 0.25 * vein[..., None])
            sl = (slice(y0, y0 + sz), slice(x0, x0 + sz))
            mk = m[..., None]
            C[sl] = C[sl] * (1 - mk) + c * mk
            A[sl] = np.maximum(A[sl], m)
            Hq[sl] = Hq[sl] * (1 - m) + (0.4 + 0.5 * depth + 0.15 * (1 - np.abs(v) / (Wd / 2 + 1e-3))) * m
            Aq[sl] = Aq[sl] * (1 - m) + (0.55 + 0.45 * depth) * m
            Rq[sl] = Rq[sl] * (1 - m) + (0.8 if under else 0.6) * m
        r0, c0 = (q // 2) * S, (q % 2) * S
        D[r0:r0 + S, c0:c0 + S, :3] = C
        D[r0:r0 + S, c0:c0 + S, 3] = A
        Hh[r0:r0 + S, c0:c0 + S] = Hq
        AO[r0:r0 + S, c0:c0 + S] = Aq
        R[r0:r0 + S, c0:c0 + S] = Rq
    a = D[..., 3]
    col = D[..., :3]
    fill = tp.blur(col * a[..., None], 6) / np.maximum(tp.blur(a, 6)[..., None], 1e-3)
    D[..., :3] = np.where(a[..., None] > 0.5, col, np.clip(fill, 0, 1))
    n = tp.normal_dx(tp.blur(Hh, 1.0), 1.5)
    os.makedirs(TEXDIR, exist_ok=True)
    tp.save(D, f"{TEXDIR}/T_Viale_Magnolia_Chioma_D.png")
    tp.save(n, f"{TEXDIR}/T_Viale_Magnolia_Chioma_N.png")
    tp.save(mm._orm(np.clip(AO, 0, 1), R, np.zeros_like(R)), f"{TEXDIR}/T_Viale_Magnolia_Chioma_ORM.png")
    # corteccia liscia grigia con lenticelle
    s2 = 512
    big = mm._noise(s2, s2, 20, seed + 5)
    fine = mm._noise(s2, s2, 1.2, seed + 6)
    rgb = np.array([0.40, 0.38, 0.34], np.float32)[None, None, :] * (1 + 0.08 * big + 0.05 * fine)[..., None]
    out = ["T_Viale_Magnolia_Chioma_D", "T_Viale_Magnolia_Chioma_N", "T_Viale_Magnolia_Chioma_ORM"]
    out += _save_set("T_Viale_Magnolia_Corteccia", rgb, 0.5 + 0.1 * fine, np.full((s2, s2), 0.8, np.float32),
                     np.zeros((s2, s2), np.float32), strength=2.0)
    return out


# ---------------------------------------------------------------------------------------------------------------
# atlante 2048 (padiglione, annesso, segnaletica, semafori, pannelli): regioni in unita' da 128 px (16 x 16)
# ---------------------------------------------------------------------------------------------------------------
ATLAS = av.Atlas("T_Viale_LatoCitta_Atlas", npx=2048, unit=128)
for _k, _r in {
    "vetro_A": (0, 0, 3, 4), "vetro_B": (3, 0, 3, 4), "vetro_C": (6, 0, 3, 4), "porta": (9, 0, 3, 4),
    "stretta": (12, 0, 1, 4),
    "alta_A": (0, 4, 3, 2), "alta_B": (3, 4, 3, 2), "alta_C": (6, 4, 3, 2), "vetrina": (12, 4, 4, 4),
    "insegna": (0, 6, 8, 2), "targa": (8, 6, 2, 2), "condiz": (10, 6, 2, 2),
    "pannello": (0, 8, 5, 3), "pannello_retro": (5, 8, 1, 1), "ztl": (6, 8, 2, 3), "p_blu": (8, 8, 2, 2),
    "div_sosta": (10, 8, 2, 2), "div_transito": (12, 8, 2, 2), "integrativo": (14, 8, 2, 1), "varco": (14, 9, 2, 1),
    "lant_veic": (0, 11, 1, 3), "lant_ped": (1, 11, 1, 2),
    "verde_palo": (2, 11, 1, 1), "grigio_centr": (3, 11, 1, 1), "bianco_telaio": (4, 11, 1, 1),
    "antracite": (5, 11, 1, 1), "nero": (6, 11, 1, 1), "pietra": (7, 11, 1, 1), "vern_bianca": (8, 11, 1, 1),
    "vern_rossa": (9, 11, 1, 1), "vern_blu": (10, 11, 1, 1), "applique": (11, 11, 1, 1), "ghisa": (12, 11, 1, 1),
    "coronamento": (13, 11, 1, 1), "telecamera": (14, 11, 1, 1), "giallo": (15, 11, 1, 1),
    "centr_fronte": (2, 12, 2, 3), "condiz_lato": (4, 12, 1, 1), "retro_cartello": (5, 12, 1, 1),
}.items():
    ATLAS.add(_k, *_r)

CELL_COLORS = {   # (sRGB, variazione, rugosita', metallo)
    "pannello_retro": ((0.55, 0.56, 0.55), 0.05, 0.5, 0.6), "verde_palo": ((0.13, 0.20, 0.15), 0.05, 0.45, 0.5),
    "grigio_centr": ((0.70, 0.70, 0.68), 0.06, 0.55, 0.1), "bianco_telaio": ((0.90, 0.90, 0.88), 0.03, 0.35, 0.2),
    "antracite": ((0.20, 0.21, 0.22), 0.05, 0.5, 0.5), "nero": ((0.05, 0.05, 0.05), 0.03, 0.4, 0.3),
    "pietra": ((0.62, 0.60, 0.56), 0.10, 0.8, 0.0), "vern_bianca": ((0.86, 0.86, 0.84), 0.08, 0.65, 0.0),
    "vern_rossa": ((0.66, 0.12, 0.10), 0.08, 0.65, 0.0), "vern_blu": ((0.10, 0.25, 0.62), 0.06, 0.65, 0.0),
    "applique": ((0.95, 0.95, 0.92), 0.02, 0.3, 0.0), "ghisa": ((0.10, 0.12, 0.11), 0.06, 0.55, 0.6),
    "coronamento": ((0.90, 0.89, 0.86), 0.05, 0.8, 0.0), "telecamera": ((0.80, 0.80, 0.78), 0.04, 0.4, 0.2),
    "giallo": ((0.85, 0.70, 0.10), 0.05, 0.5, 0.0), "condiz_lato": ((0.82, 0.82, 0.80), 0.04, 0.5, 0.2),
    "retro_cartello": ((0.62, 0.63, 0.62), 0.05, 0.45, 0.7),
}
GLASS_SKY = np.array([0.55, 0.62, 0.66], np.float32)
GLASS_DARK = np.array([0.10, 0.12, 0.12], np.float32)
PINE = np.array([0.12, 0.17, 0.10], np.float32)


def _glass_canvas(w, h, seed, frames, curtain=0.0, door=False):
    """Vetrata a telai bianchi: frames = posizioni relative dei montanti verticali (0..1) + traverso opzionale.
    Vetro scuro riflettente: cielo in alto, sagome dei pini, interno scuro; tende bianche opzionali (scheda §3.3)."""
    ppm = 200
    c = av.Canvas(0, w, 0, h, ppm, bg=(0.1, 0.1, 0.1), rough=0.08, metal=0.0)
    rng = np.random.default_rng(seed)
    t = (c.Y - 0) / h
    refl = GLASS_DARK[None, None, :] * (1 - t[..., None] ** 1.5) + GLASS_SKY[None, None, :] * (t[..., None] ** 1.5) * 0.8
    # sagome di chiome riflesse (pini: ombrelli scuri)
    tree = np.zeros(c.X.shape, np.float32)
    for k in range(3):
        cx = rng.uniform(-0.5, w + 0.5)
        cy = h * rng.uniform(0.55, 0.85)
        tree = np.maximum(tree, np.clip(1 - np.hypot((c.X - cx) / (w * 0.6), (c.Y - cy) / (h * 0.18)), 0, 1) * 4)
    tree = np.clip(tree, 0, 1)
    refl = refl * (1 - 0.7 * tree[..., None]) + PINE * 0.7 * tree[..., None]
    # riflesso diagonale
    diag = np.clip(1 - np.abs(((c.X / w) - (c.Y / h) * 0.6 + rng.uniform(-0.2, 0.4)) / 0.10), 0, 1) * 0.12
    refl = refl + diag[..., None]
    c.rgb = refl.astype(np.float32)
    if curtain > 0:
        cur = (c.Y > h * (1 - curtain)).astype(np.float32)
        folds = 0.85 + 0.15 * np.sin(c.X * 2 * np.pi * 6)
        c.rgb = c.rgb * (1 - 0.85 * cur[..., None]) + (np.array([0.82, 0.80, 0.76]) * folds[..., None]) * 0.85 * cur[..., None]
        c.r = c.r * (1 - cur) + 0.7 * cur
    fw = 0.055
    wh = (0.92, 0.92, 0.90)
    c.rect(0, 0, w, fw, wh, rough=0.35, dh=0.3)
    c.rect(0, h - fw, w, h, wh, rough=0.35, dh=0.3)
    c.rect(0, 0, fw, h, wh, rough=0.35, dh=0.3)
    c.rect(w - fw, 0, w, h, wh, rough=0.35, dh=0.3)
    for f in frames:
        if isinstance(f, tuple):        # traverso orizzontale
            c.rect(0, f[0] * h - 0.03, w, f[0] * h + 0.03, wh, rough=0.35, dh=0.3)
        else:
            c.rect(f * w - 0.03, 0, f * w + 0.03, h, wh, rough=0.35, dh=0.3)
    if door:
        c.rect(w * 0.47, h * 0.42, w * 0.49, h * 0.58, (0.6, 0.6, 0.6), rough=0.3, metal=0.9, dh=0.4)
        c.rect(w * 0.51, h * 0.42, w * 0.53, h * 0.58, (0.6, 0.6, 0.6), rough=0.3, metal=0.9, dh=0.4)
    return c


def _sign_canvas(w, h, kind):
    ppm = 300
    c = av.Canvas(0, w, 0, h, ppm, bg=(0.62, 0.63, 0.62), rough=0.4, metal=0.6)
    cx, cy = w / 2, h / 2
    if kind == "div_sosta":
        c.circle(cx, cy, 0.30, (0.75, 0.08, 0.08), rough=0.35, metal=0)
        c.circle(cx, cy, 0.24, (0.10, 0.25, 0.65), rough=0.35, metal=0)
        c.line([(cx - 0.17, cy - 0.17), (cx + 0.17, cy + 0.17)], 0.06, (0.75, 0.08, 0.08), rough=0.35)
    elif kind == "div_transito":
        c.circle(cx, cy, 0.30, (0.75, 0.08, 0.08), rough=0.35, metal=0)
        c.circle(cx, cy, 0.24, (0.93, 0.93, 0.92), rough=0.35, metal=0)
    elif kind == "p_blu":
        c.rect(0.02, 0.02, w - 0.02, h - 0.02, (0.10, 0.25, 0.65), rough=0.35, metal=0)
        c.text("P", 0.1, 0.06, w - 0.1, h - 0.06, (0.95, 0.95, 0.95), em=1.0, base=0.12, rough=0.35, metal=0)
    elif kind == "ztl":
        c.rect(0.02, 0.02, w - 0.02, h - 0.02, (0.93, 0.93, 0.92), rough=0.35, metal=0)
        c.circle(cx, h - 0.21, 0.16, (0.75, 0.08, 0.08), rough=0.35, metal=0)
        c.circle(cx, h - 0.21, 0.12, (0.93, 0.93, 0.92), rough=0.35, metal=0)
        c.text("ZONA", 0.05, 0.38, w - 0.05, 0.47, (0.1, 0.1, 0.1), font=av.F_BOLD)
        c.text("TRAFFICO LIMITATO", 0.04, 0.28, w - 0.04, 0.36, (0.1, 0.1, 0.1), font=av.F_BOLD)
        c.text("tutti i giorni 0-24", 0.06, 0.16, w - 0.06, 0.23, (0.15, 0.15, 0.15), font=av.F_SANS)
        c.text("eccetto autorizzati", 0.06, 0.06, w - 0.06, 0.13, (0.15, 0.15, 0.15), font=av.F_SANS)
    elif kind == "integrativo":
        c.rect(0.02, 0.02, w - 0.02, h - 0.02, (0.93, 0.93, 0.92), rough=0.35, metal=0)
        c.text("ECCETTO BICI", 0.05, 0.05, w - 0.05, h - 0.05, (0.1, 0.1, 0.1), font=av.F_BOLD)
    elif kind == "varco":
        c.rect(0.0, 0.0, w, h, (0.08, 0.08, 0.08), rough=0.3, metal=0)
        c.text("VARCO ATTIVO", 0.04, 0.03, w - 0.04, h - 0.03, (0.95, 0.35, 0.10), font=av.F_BOLD)
    return c


def _pannello_canvas(w, h):
    """Pannello del parco verde-bianco su due pali: testo inventato (scheda §4.2)."""
    c = av.Canvas(0, w, 0, h, 300, bg=(0.93, 0.93, 0.90), rough=0.5)
    g = (0.12, 0.38, 0.20)
    c.rect(0, h - 0.30, w, h, g, rough=0.5)
    c.rect(0, 0, w, 0.06, g)
    c.rect(0, 0, 0.06, h, g)
    c.rect(w - 0.06, 0, w, h, g)
    for k in range(2):                       # foglioline nel titolo
        c.ellipse(0.12, h - 0.11 - 0.08 * k, 0.07, 0.03, (0.55, 0.75, 0.40), rot=0.5 * (-1) ** k)
    c.text("PARCO SALVADOR ALLENDE", 0.25, h - 0.27, w - 0.08, h - 0.04, (0.97, 0.97, 0.95), font=av.F_BOLD)
    lines = ["Orario: 7.00 - 22.00", "Area giochi riservata ai bambini", "Cani al guinzaglio",
             "Rispetta il verde e gli arredi", "Comune della Spezia - Servizio Verde"]
    for i, t in enumerate(lines):
        y = h - 0.42 - i * 0.16
        c.circle(0.16, y + 0.05, 0.035, g)
        c.text(t, 0.25, y, w - 0.1, y + 0.11, (0.15, 0.15, 0.15), align="LEFT", font=av.F_SANS)
    c.grime(3, 0.04, 0.02)
    return c


def _insegna_canvas(w, h):
    """Cassonetto sul tetto dell'annesso: 'TERRAZZA OLIVONA' (nome-parodia, nessun logo reale)."""
    c = av.Canvas(0, w, 0, h, 256, bg=(0.95, 0.95, 0.93), rough=0.4)
    c.rect(0, 0, w, 0.05, (0.75, 0.75, 0.73))
    c.rect(0, h - 0.05, w, h, (0.75, 0.75, 0.73))
    c.text("TERRAZZA OLIVONA", 0.25, 0.30, w - 0.25, 0.72, (0.20, 0.30, 0.18), font=av.F_SERIF_B)
    c.text("giardino  ·  cucina  ·  caffe'", 0.6, 0.10, w - 0.6, 0.26, (0.35, 0.35, 0.33), font=av.F_SERIF)
    # oliva stilizzata
    c.ellipse(0.17, h / 2, 0.08, 0.12, (0.35, 0.45, 0.18), rot=0.4)
    c.ellipse(w - 0.17, h / 2, 0.08, 0.12, (0.35, 0.45, 0.18), rot=-0.4)
    return c


def _targa_canvas(w, h):
    """Targa nera tonda con puntina stilizzata (scheda §3.4) e la scritta LA PUNTINA."""
    c = av.Canvas(0, w, 0, h, 400, bg=(0.2, 0.2, 0.2), rough=0.5, metal=0.5)
    cx, cy = w / 2, h / 2
    c.circle(cx, cy, 0.29, (0.04, 0.04, 0.04), rough=0.35)
    c.circle(cx, cy, 0.275, (0.85, 0.85, 0.82), r_in=0.265, rough=0.35)
    c.circle(cx, cy + 0.09, 0.07, (0.93, 0.93, 0.90))
    c.poly([(cx - 0.03, cy + 0.04), (cx + 0.03, cy + 0.04), (cx, cy - 0.10)], (0.93, 0.93, 0.90))
    c.text("LA PUNTINA", cx - 0.22, cy - 0.21, cx + 0.22, cy - 0.13, (0.93, 0.93, 0.90), font=av.F_BOLD)
    return c


def _lanterna_canvas(w, h, ped=False):
    c = av.Canvas(0, w, 0, h, 300, bg=(0.06, 0.07, 0.06), rough=0.5)
    if ped:
        for k, col in enumerate(((0.10, 0.55, 0.25), (0.75, 0.10, 0.08))):
            y = h * (0.25 + 0.5 * k)
            c.circle(w / 2, y, 0.11, (0.10, 0.10, 0.10), rough=0.2)
            # omino stilizzato
            c.circle(w / 2, y + 0.06, 0.018, col, rough=0.2)
            c.rect(w / 2 - 0.02, y - 0.04, w / 2 + 0.02, y + 0.04, col, rough=0.2)
            c.line([(w / 2 - 0.01, y - 0.04), (w / 2 - 0.035, y - 0.08)], 0.015, col)
            c.line([(w / 2 + 0.01, y - 0.04), (w / 2 + 0.035, y - 0.08)], 0.015, col)
    else:
        for k, col in enumerate(((0.15, 0.55, 0.30), (0.80, 0.55, 0.10), (0.80, 0.10, 0.08))):
            y = h * (1 / 6 + k / 3)
            c.circle(w / 2, y, 0.105, (0.02, 0.02, 0.02), rough=0.3)
            c.circle(w / 2, y, 0.09, col, rough=0.15)
    return c


def _centralina_canvas(w, h):
    c = av.Canvas(0, w, 0, h, 300, bg=(0.70, 0.70, 0.68), rough=0.55, metal=0.1)
    c.rect(0.03, 0.05, w / 2 - 0.01, h - 0.06, (0.66, 0.66, 0.64), dh=0.1)
    c.rect(w / 2 + 0.01, 0.05, w - 0.03, h - 0.06, (0.66, 0.66, 0.64), dh=0.1)
    for k in range(8):
        y = h * 0.62 + k * 0.025
        c.rect(0.08, y, w / 2 - 0.06, y + 0.01, (0.35, 0.35, 0.34), dh=-0.2)
    c.rect(w / 2 - 0.06, h / 2, w / 2 - 0.03, h / 2 + 0.06, (0.2, 0.2, 0.2), metal=0.8)
    c.grime(9, 0.08, 0.06)
    return c


def _condiz_canvas(w, h):
    c = av.Canvas(0, w, 0, h, 300, bg=(0.84, 0.84, 0.82), rough=0.5, metal=0.2)
    c.circle(w * 0.62, h / 2, 0.24, (0.25, 0.25, 0.25), rough=0.6)
    for k in range(10):
        c.circle(w * 0.62, h / 2, 0.24 - k * 0.022, (0.55, 0.55, 0.55), r_in=0.24 - k * 0.022 - 0.006)
    c.grime(4, 0.06, 0.04)
    return c


def _vetrina_canvas(w, h, seed):
    return _glass_canvas(w, h, seed, frames=[0.33, 0.66, (0.78,)], curtain=0.0)


def atlas_painters():
    P = {}
    unit = ATLAS.unit

    def from_canvas(fn):
        def f(W, H):
            return fn().out(W, H)
        return f

    def dims(key):
        _, _, w, h = ATLAS.reg[key]
        return w, h

    P["vetro_A"] = from_canvas(lambda: _glass_canvas(1.8, 2.35, 1, [0.5, (0.83,)]))
    P["vetro_B"] = from_canvas(lambda: _glass_canvas(1.8, 2.35, 2, [0.5, (0.83,)], curtain=0.55))
    P["vetro_C"] = from_canvas(lambda: _glass_canvas(1.8, 2.35, 3, [0.5]))
    P["porta"] = from_canvas(lambda: _glass_canvas(1.8, 2.35, 4, [0.5, (0.86,)], door=True))
    P["stretta"] = from_canvas(lambda: _glass_canvas(0.6, 2.5, 5, [(0.5,)]))
    P["alta_A"] = from_canvas(lambda: _glass_canvas(1.8, 1.55, 6, [0.5]))
    P["alta_B"] = from_canvas(lambda: _glass_canvas(1.8, 1.55, 7, [0.5], curtain=0.3))
    P["alta_C"] = from_canvas(lambda: _glass_canvas(1.8, 1.55, 8, [0.33, 0.66]))
    P["vetrina"] = from_canvas(lambda: _vetrina_canvas(2.4, 2.4, 9))
    P["insegna"] = from_canvas(lambda: _insegna_canvas(4.0, 1.0))
    P["targa"] = from_canvas(lambda: _targa_canvas(0.6, 0.6))
    P["condiz"] = from_canvas(lambda: _condiz_canvas(0.9, 0.6))
    P["pannello"] = from_canvas(lambda: _pannello_canvas(2.2, 1.3))
    for k in ("ztl", "p_blu", "div_sosta", "div_transito", "integrativo", "varco"):
        w, h = dims(k)
        P[k] = (lambda kk, ww, hh: from_canvas(lambda: _sign_canvas(ww * 0.3, hh * 0.3, kk)))(k, w, h)
    P["lant_veic"] = from_canvas(lambda: _lanterna_canvas(0.3, 0.9))
    P["lant_ped"] = from_canvas(lambda: _lanterna_canvas(0.3, 0.6, ped=True))
    P["centr_fronte"] = from_canvas(lambda: _centralina_canvas(0.6, 1.3))
    for i, (k, spec) in enumerate(CELL_COLORS.items()):
        P[k] = av.color_cell(spec, 100 + i)
    return P


def tex_atlas():
    out = ATLAS.bake(atlas_painters(), TEXDIR, strength=4.0)
    return list(out.values())


def make_textures():
    out = []
    out += tex_intonaco()
    out += tex_tetto()
    out += tex_siepi()
    out += tex_recinzione()
    out += tex_magnolia()
    out += tex_atlas()
    return out


# =================================================================================================================
# 2. materiali
# =================================================================================================================
M_INT, M_ATL, M_TET = "M_Viale_Pin_Intonaco", "M_Viale_LatoCitta_Atlas", "M_Viale_Pin_Tetto"
M_FOT, M_SVE, M_REC = "M_Viale_Fotinia", "M_Viale_SiepeVerde", "M_Viale_Recinzione"
M_MCH, M_MCO = "M_Viale_Magnolia_Chioma", "M_Viale_Magnolia_Corteccia"
M_ASF, M_MAS, M_TER, M_FAS = "M_Molo_Asfalto", "M_Molo_Masselli", "M_Pav_Terra", "M_Pav_Fascia"   # riuso (gia' in UEFN)
TILES = {M_INT: 2.0, M_TET: 2.0, M_FOT: 4.0, M_SVE: 4.0, M_ASF: 6.0, M_MAS: 3.2, M_TER: 2.0, M_FAS: 1.0}


def build_materials():
    t = TEXDIR + "/"
    pbr(M_INT, t + "T_Viale_Pin_Intonaco")
    pbr(M_TET, t + "T_Viale_Pin_Tetto")
    pbr(M_ATL, t + "T_Viale_LatoCitta_Atlas")
    pbr(M_FOT, t + "T_Viale_Fotinia")
    pbr(M_SVE, t + "T_Viale_SiepeVerde")
    pbr(M_REC, t + "T_Viale_Recinzione", alpha=True)
    pbr(M_MCH, t + "T_Viale_Magnolia_Chioma", alpha=True)
    pbr(M_MCO, t + "T_Viale_Magnolia_Corteccia")
    pbr(M_ASF, PROJ + "/blender/textures/molo/T_Molo_Asfalto")
    pbr(M_MAS, PROJ + "/blender/textures/molo/T_Molo_Masselli")
    pbr(M_TER, PROJ + "/blender/textures/T_Pav_Terra")
    pbr(M_FAS, PROJ + "/blender/textures/T_Pav_Fascia")
    return True


# =================================================================================================================
# 3. costruttore di mesh con UV esplicite
# =================================================================================================================
class B:
    """Raccoglie facce con materiale e UV. uv: None -> proiezione mondo (tile del materiale), 'atlas:<key>' -> regione
    dell'atlante, lista -> UV date. flip: rovescia la faccia."""

    def __init__(self):
        self.bm = bmesh.new()
        self.layer = self.bm.loops.layers.uv.verify()
        self.mats = []

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, pts, mat, uv=None, flip=False):
        pts = [Vector(p) for p in pts]
        if flip:
            pts = pts[::-1]
        try:
            f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        except ValueError:
            return None
        f.material_index = self.mi(mat)
        if isinstance(uv, str) and uv.startswith("atlas:"):
            u0, v0, u1, v1 = ATLAS.uv_rect(uv[6:])
            base = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            uvs = base if not flip else [base[1], base[0], base[3], base[2]]
            if len(pts) != 4:
                cx, cy = (u0 + u1) / 2, (v0 + v1) / 2
                uvs = [(cx, cy)] * len(pts)
            for lp, q in zip(f.loops, uvs):
                lp[self.layer].uv = q
        elif uv is not None and not isinstance(uv, str):
            uvs = uv if not flip else uv[::-1]
            for lp, q in zip(f.loops, uvs):
                lp[self.layer].uv = q
        else:
            t = TILES.get(mat, 1.0)
            n = f.normal
            if abs(n.z) > 0.6:
                if uv == "slope":            # tetto: v lungo la linea di massima pendenza
                    d = Vector((n.x, n.y, 0))
                    d = d.normalized() if d.length > 1e-6 else Vector((0, 1, 0))
                    tt = Vector((-d.y, d.x, 0))
                    for lp in f.loops:
                        c = lp.vert.co
                        lp[self.layer].uv = (c.dot(tt) / t, c.dot(d) / t)
                else:
                    for lp in f.loops:
                        c = lp.vert.co
                        lp[self.layer].uv = (c.x / t, c.y / t)
            else:
                h = Vector((n.x, n.y, 0))
                h = h.normalized() if h.length > 1e-6 else Vector((1, 0, 0))
                tt = Vector((-h.y, h.x, 0))
                for lp in f.loops:
                    c = lp.vert.co
                    lp[self.layer].uv = (c.dot(tt) / t, c.z / t)
        return f

    def quad_atlas_rect(self, pts, mat, key, u_frac=(0, 1), v_frac=(0, 1)):
        u0, v0, u1, v1 = ATLAS.uv_rect(key)
        a0, a1 = u0 + (u1 - u0) * u_frac[0], u0 + (u1 - u0) * u_frac[1]
        b0, b1 = v0 + (v1 - v0) * v_frac[0], v0 + (v1 - v0) * v_frac[1]
        return self.face(pts, mat, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])

    def box(self, x0, x1, y0, y1, z0, z1, mat, uv=None, faces=("top", "bot", "xn", "xp", "yn", "yp"), M=None):
        P = {"top": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
             "bot": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
             "yn": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
             "yp": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
             "xn": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
             "xp": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]}
        out = []
        for k in faces:
            pts = P[k] if M is None else [tuple(M @ Vector(p)) for p in P[k]]
            u = uv.get(k) if isinstance(uv, dict) else uv
            out.append(self.face(pts, mat, u))
        return out

    def cyl(self, p0, p1, r, sides, mat, uv=None, cap=True, r1=None):
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        e1 = ax.cross(ref).normalized()
        e2 = ax.cross(e1)
        r1 = r if r1 is None else r1
        ring0 = [p0 + r * (math.cos(2 * math.pi * k / sides) * e1 + math.sin(2 * math.pi * k / sides) * e2) for k in range(sides)]
        ring1 = [p1 + r1 * (math.cos(2 * math.pi * k / sides) * e1 + math.sin(2 * math.pi * k / sides) * e2) for k in range(sides)]
        for k in range(sides):
            k1 = (k + 1) % sides
            self.face([ring0[k], ring0[k1], ring1[k1], ring1[k]], mat, uv)
        if cap:
            self.face(ring1, mat, uv)
            self.face(ring0[::-1], mat, uv)

    def finish(self, name, coll, smooth=None):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.normal_update()
        o = bpy.data.objects.get(name)
        if o is None or o.library is not None:
            me = bpy.data.meshes.new(name)
            o = bpy.data.objects.new(name, me)
            coll.objects.link(o)
        me = o.data
        me.materials.clear()
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(local_mat(m))
        for p in me.polygons:
            p.use_smooth = smooth is not None
        if smooth is not None:
            me.set_sharp_from_angle(angle=math.radians(smooth))
        me.update()
        if coll not in o.users_collection:
            coll.objects.link(o)
        o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1)
        return o


def lod_name(name, lod):
    return name if lod == 0 else f"{name}_LOD{lod}"


def ucx(name, boxes, coll):
    """Rimuove gli UCX vecchi di `name` (solo quelli generati qui) e ne crea di nuovi."""
    for o in [o for o in coll.objects if o.name.startswith(f"UCX_{name}_")]:
        bpy.data.objects.remove(o)
    pk._ucx(name, boxes, coll)


# =================================================================================================================
# 4. padiglione "LA PUNTINA" e annesso "TERRAZZA OLIVONA"
# =================================================================================================================
def _P(p0, t, n, s, d, z):
    return Vector(p0) + t * s + n * d + Vector((0, 0, z))


def _facade(b, p0, t, n, L, bays, lod, z0=-0.35, flare=None, alt_seed=0):
    """Facciata del Pin. bays: [(s0, s1, tipo)] tipo 'campata' (vetrata a due ordini fra pilastri, arretrata di PIL_D),
    'muro' (pieno, filo pilastri), 'porta'. flare: (s0, s1) tratto con la sommita' raccordata a curva verso la gronda."""
    rng = np.random.default_rng(alt_seed)
    t = Vector(t); n = Vector(n)
    P = lambda s, d, z: _P(p0, t, n, s, d, z)
    glass_bounds = set()
    for s0, s1, kind in bays:
        if kind == "muro":
            ztop = Z_FASCIA if lod >= 2 else Z_V2
            b.face([P(s0, PIL_D, z0), P(s1, PIL_D, z0), P(s1, PIL_D, ztop), P(s0, PIL_D, ztop)], M_INT)
            continue
        glass_bounds.update((round(s0, 4), round(s1, 4)))
        g0, g1 = s0 + PIL_W / 2, s1 - PIL_W / 2
        dg = 0.0 if lod < 2 else PIL_D
        kl = "porta" if kind == "porta" else ("vetro_A", "vetro_B", "vetro_C")[int(rng.integers(0, 3))]
        ku = ("alta_A", "alta_B", "alta_C")[int(rng.integers(0, 3))]
        b.face([P(g0, dg, Z_ZOC), P(g1, dg, Z_ZOC), P(g1, dg, Z_V1), P(g0, dg, Z_V1)], M_ATL, "atlas:" + kl)
        b.face([P(g0, dg, Z_TRAVE), P(g1, dg, Z_TRAVE), P(g1, dg, Z_V2), P(g0, dg, Z_V2)], M_ATL, "atlas:" + ku)
        dt = 0.07 if lod < 2 else PIL_D
        b.face([P(g0, dt, Z_V1), P(g1, dt, Z_V1), P(g1, dt, Z_TRAVE), P(g0, dt, Z_TRAVE)], M_INT)          # trave
        b.face([P(g0, dg, z0), P(g1, dg, z0), P(g1, dg, Z_ZOC), P(g0, dg, Z_ZOC)], M_INT)                   # zoccolo
        if lod < 2:
            b.face([P(g0, 0, Z_V1), P(g1, 0, Z_V1), P(g1, dt, Z_V1), P(g0, dt, Z_V1)], M_INT)         # intradosso trave
            b.face([P(g0, dt, Z_TRAVE), P(g1, dt, Z_TRAVE), P(g1, 0, Z_TRAVE), P(g0, 0, Z_TRAVE)], M_INT)
            b.face([P(g0, 0, Z_V2), P(g1, 0, Z_V2), P(g1, PIL_D, Z_V2), P(g0, PIL_D, Z_V2)], M_INT)       # sotto fascia
            b.face([P(g0, PIL_D, Z_ZOC), P(g1, PIL_D, Z_ZOC), P(g1, 0, Z_ZOC), P(g0, 0, Z_ZOC)], M_INT)   # soglia
    if lod < 2:
        # pilastri ai confini delle campate (e agli spigoli)
        for sb in sorted(glass_bounds):
            a, c = sb - PIL_W / 2, sb + PIL_W / 2
            if sb <= 1e-3:
                a = -PIL_D
            if sb >= L - 1e-3:
                c = L + PIL_D
            b.face([P(a, PIL_D, z0), P(c, PIL_D, z0), P(c, PIL_D, Z_V2), P(a, PIL_D, Z_V2)], M_INT)
            if sb > 1e-3:
                b.face([P(a, 0, z0), P(a, PIL_D, z0), P(a, PIL_D, Z_V2), P(a, 0, Z_V2)], M_INT)
            if sb < L - 1e-3:
                b.face([P(c, PIL_D, z0), P(c, 0, z0), P(c, 0, Z_V2), P(c, PIL_D, Z_V2)], M_INT)
        # fascia sopra le vetrate (continua) e tratto "a vela"
        segs = [(-PIL_D, L + PIL_D, False)]
        if flare:
            f0, f1 = flare
            segs = [(-PIL_D if f0 <= 0 else f0, f1, True)]
            if f1 < L:
                segs.append((f1, L + PIL_D, False))
            if f0 > 0:
                segs.insert(0, (-PIL_D, f0, False))
        for a, c, fl in segs:
            if not fl:
                b.face([P(a, PIL_D, Z_V2), P(c, PIL_D, Z_V2), P(c, PIL_D, Z_FASCIA), P(a, PIL_D, Z_FASCIA)], M_INT)
            else:
                nseg = 4 if lod == 0 else 2
                prof = [(Z_V2 + (Z_FASCIA - Z_V2) * k / nseg, PIL_D + 0.30 * (k / nseg) ** 2) for k in range(nseg + 1)]
                for (za, da), (zb, db) in zip(prof[:-1], prof[1:]):
                    b.face([P(a, da, za), P(c, da, za), P(c, db, zb), P(a, db, zb)], M_INT)
                for (za, da), (zb, db) in zip(prof[:-1], prof[1:]):
                    if c < L:
                        b.face([P(c, PIL_D, za), P(c, da, za), P(c, db, zb), P(c, PIL_D, zb)], M_INT, flip=True)
                    if a > 0:
                        b.face([P(a, PIL_D, za), P(a, da, za), P(a, db, zb), P(a, PIL_D, zb)], M_INT)
    else:
        b.face([P(-PIL_D, PIL_D, Z_V2), P(L + PIL_D, PIL_D, Z_V2), P(L + PIL_D, PIL_D, Z_FASCIA),
                P(-PIL_D, PIL_D, Z_FASCIA)], M_INT)


def _hip_roof(b, x0, x1, y0, y1, z, pitch, thick=0.12, lod=0):
    """Tetto a padiglione: bordo (spessore `thick`), cielino, falde (UV lungo la pendenza)."""
    W, D = x1 - x0, y1 - y0
    k = math.tan(math.radians(pitch))
    zt = z + thick
    if W >= D:
        r = D / 2
        ridge = [Vector((x0 + r, y0 + r, zt + r * k)), Vector((x1 - r, y0 + r, zt + r * k))]
    else:
        r = W / 2
        ridge = [Vector((x0 + r, y0 + r, zt + r * k)), Vector((x0 + r, y1 - r, zt + r * k))]
    c = [Vector((x0, y0, zt)), Vector((x1, y0, zt)), Vector((x1, y1, zt)), Vector((x0, y1, zt))]
    if W >= D:
        b.face([c[0], c[1], ridge[1], ridge[0]], M_TET, "slope")
        b.face([c[2], c[3], ridge[0], ridge[1]], M_TET, "slope")
        b.face([c[1], c[2], ridge[1]], M_TET, "slope")
        b.face([c[3], c[0], ridge[0]], M_TET, "slope")
    else:
        b.face([c[0], c[1], ridge[0]], M_TET, "slope")
        b.face([c[1], c[2], ridge[1], ridge[0]], M_TET, "slope")
        b.face([c[2], c[3], ridge[1]], M_TET, "slope")
        b.face([c[3], c[0], ridge[0], ridge[1]], M_TET, "slope")
    b.box(x0, x1, y0, y1, z, zt, M_ATL, uv="atlas:antracite", faces=("bot", "xn", "xp", "yn", "yp"))


def build_padiglione(coll, lod=0, name="SM_Viale_Padiglione"):
    ox, oy = PIN_ORIG[0], PIN_ORIG[1]
    xa, xb = PIN_X0 - ox, PIN_X1 - ox
    yb = PIN_Y1 - oy
    L = xb - xa
    b = B()
    # fronte su Viale Italia (11 campate) [F]
    n_c = 11
    bays = [(i * L / n_c, (i + 1) * L / n_c, "porta" if i in (3, 8) else "campata") for i in range(n_c)]
    _facade(b, (xa, 0, 0), (1, 0, 0), (0, -1, 0), L, bays, lod, alt_seed=1)
    # fianco su Viale Diaz (da Y 151 verso il parco): muro pieno con vela verso il viale (D4 [S] da pin2), poi 4 campate
    bays = [(0.0, 2.5, "muro")] + [(2.5 + i * (yb - 2.5) / 4, 2.5 + (i + 1) * (yb - 2.5) / 4, "campata") for i in range(4)]
    _facade(b, (xa, yb, 0), (0, -1, 0), (-1, 0, 0), yb, [(yb - s1, yb - s0, k) for s0, s1, k in bays][::-1], lod,
            flare=(yb - 2.5, yb), alt_seed=2)
    # fianco NE: dietro l'annesso fino a Y 158,5 pieno, poi 2 campate
    ya = ANN["y1"] - oy
    bays = [(0.0, ya, "muro")] + [(ya + i * (yb - ya) / 2, ya + (i + 1) * (yb - ya) / 2, "campata") for i in range(2)]
    _facade(b, (xb, 0, 0), (0, 1, 0), (1, 0, 0), yb, bays, lod, alt_seed=3)
    # retro (verso il parco): pieno, con il corpo posteriore in mezzo
    _facade(b, (xb, yb, 0), (-1, 0, 0), (0, 1, 0), L, [(0, L, "muro")], lod)
    ov = PIL_D + ROOF_OV
    _hip_roof(b, xa - ov, xb + ov, -ov, yb + ov, Z_FASCIA, ROOF_PITCH, lod=lod)
    # corpo posteriore [V impronta, S resto]: volume semplice h 4,5 con finestre strette dipinte
    rx0, rx1, ry1 = PIN_RX0 - ox, PIN_RX1 - ox, PIN_RY1 - oy
    hr = 4.5
    for p0, t, n, Lr in (((rx0, ry1, 0), (0, -1, 0), (-1, 0, 0), ry1 - yb), ((rx1, yb, 0), (0, 1, 0), (1, 0, 0), ry1 - yb),
                         ((rx1, ry1, 0), (-1, 0, 0), (0, 1, 0), rx1 - rx0)):
        p0, t, n = Vector(p0), Vector(t), Vector(n)
        b.face([p0 + Vector((0, 0, -0.35)), p0 + t * Lr + Vector((0, 0, -0.35)), p0 + t * Lr + Vector((0, 0, hr)),
                p0 + Vector((0, 0, hr))], M_INT)
        if lod < 2:
            m = int(Lr / 3.0)
            for k in range(1, m):
                s = k * Lr / m
                q = p0 + t * s + n * 0.01
                b.quad_atlas_rect([q - t * 0.3 + Vector((0, 0, 0.6)), q + t * 0.3 + Vector((0, 0, 0.6)),
                                   q + t * 0.3 + Vector((0, 0, 3.1)), q - t * 0.3 + Vector((0, 0, 3.1))], M_ATL, "stretta")
    _hip_roof(b, rx0 - 0.3, rx1 + 0.3, yb + PIL_D, ry1 + 0.3, hr, ROOF_PITCH, lod=lod)
    if lod == 0:
        # pluviali grigio antracite agli spigoli del fronte e accanto alla vela [F pin2]
        for (x, y) in ((xa - PIL_D - 0.07, -PIL_D - 0.07), (xb + PIL_D + 0.07, -PIL_D - 0.07), (xa - PIL_D - 0.07, 2.6),
                       (xa - PIL_D - 0.07, yb + PIL_D + 0.07)):
            b.cyl((x, y, -0.2), (x, y, Z_FASCIA + 0.05), 0.05, 6, M_ATL, "atlas:antracite", cap=False)
        # applique tonde bianche sui pilastri del fronte [F pin2]
        for i in range(1, 11, 2):
            x = xa + i * L / 11
            b.box(x - 0.11, x + 0.11, -PIL_D - 0.08, -PIL_D, 3.35, 3.57, M_ATL, uv="atlas:applique",
                  faces=("top", "bot", "xn", "xp", "yn"))
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(xa - PIL_D, xb + PIL_D, -PIL_D, yb, -0.35, Z_FASCIA), (rx0, rx1, yb, ry1, -0.35, hr)], coll)
    return o


def build_annesso(coll, lod=0, name="SM_Viale_PadiglioneAnnesso"):
    """Annesso a NE [S misure, F pin/pin3/pin4]: tetto piano con coronamento bianco, vetrine, porta, condizionatore,
    cassonetto-insegna 'TERRAZZA OLIVONA' sul tetto, targa nera tonda 'LA PUNTINA'. Origine al centro del fronte."""
    W = ANN["x1"] - ANN["x0"]
    D = ANN["y1"] - ANN["y0"]
    h = ANN["h"]
    x0, x1 = -W / 2, W / 2
    b = B()
    z0 = -0.35
    b.face([(x0, 0, z0), (x1, 0, z0), (x1, 0, h), (x0, 0, h)], M_INT)
    for xc, key, w_, h_ in ((-2.2, "vetrina", 2.4, 2.4), (0.6, "vetrina", 2.4, 2.4), (3.0, "porta", 1.4, 2.4)):
        b.quad_atlas_rect([(xc - w_ / 2, -0.01, 0.25), (xc + w_ / 2, -0.01, 0.25), (xc + w_ / 2, -0.01, 0.25 + h_),
                           (xc - w_ / 2, -0.01, 0.25 + h_)], M_ATL, key)
    b.face([(x1, 0, z0), (x1, D, z0), (x1, D, h), (x1, 0, h)], M_INT)
    b.face([(x1, D, z0), (x0, D, z0), (x0, D, h), (x1, D, h)], M_INT)
    b.quad_atlas_rect([(x1 + 0.01, 5.0, 0.25), (x1 + 0.01, 6.4, 0.25), (x1 + 0.01, 6.4, 2.45), (x1 + 0.01, 5.0, 2.45)],
                      M_ATL, "porta")
    b.face([(x0, 0, h), (x1, 0, h), (x1, D, h), (x0, D, h)], M_ATL, "atlas:antracite")
    hc = h + 0.35
    e = 0.05
    for a, c in (((x0 - e, -e), (x1 + e, -e)), ((x1 + e, -e), (x1 + e, D + e)), ((x1 + e, D + e), (x0 - e, D + e))):
        A, C = Vector((a[0], a[1], 0)), Vector((c[0], c[1], 0))
        nrm = (C - A).cross(Vector((0, 0, 1))).normalized()      # verso l'esterno
        b.face([A + Vector((0, 0, h - 0.25)), C + Vector((0, 0, h - 0.25)), C + Vector((0, 0, hc)), A + Vector((0, 0, hc))],
               M_ATL, "atlas:coronamento")
        if lod < 2:
            Ai, Ci = A - nrm * 0.2, C - nrm * 0.2
            b.face([A + Vector((0, 0, hc)), C + Vector((0, 0, hc)), Ci + Vector((0, 0, hc)), Ai + Vector((0, 0, hc))],
                   M_ATL, "atlas:coronamento")
            b.face([Ci + Vector((0, 0, h)), Ai + Vector((0, 0, h)), Ai + Vector((0, 0, hc)), Ci + Vector((0, 0, hc))],
                   M_ATL, "atlas:coronamento")
    zi0, zi1 = hc + 0.15, hc + 1.15
    b.box(-2.0, 2.0, 0.9, 1.25, zi0, zi1, M_ATL, uv={"yn": "atlas:insegna", "yp": "atlas:pannello_retro",
                                                    "top": "atlas:pannello_retro", "xn": "atlas:pannello_retro",
                                                    "xp": "atlas:pannello_retro"}, faces=("yn", "yp", "top", "xn", "xp"))
    if lod < 2:
        for xs in (-1.6, 1.6):
            b.box(xs - 0.04, xs + 0.04, 1.03, 1.11, h, zi0, M_ATL, uv="atlas:antracite", faces=("xn", "xp", "yn", "yp"))
        b.box(-0.6, 0.3, -0.35, -0.01, 2.95, 3.55, M_ATL,
              uv={"yn": "atlas:condiz", "top": "atlas:condiz_lato", "xn": "atlas:condiz_lato", "xp": "atlas:condiz_lato",
                  "bot": "atlas:condiz_lato"}, faces=("yn", "top", "xn", "xp", "bot"))
        b.box(3.45, 4.05, -0.04, -0.01, 2.75, 3.35, M_ATL, uv={"yn": "atlas:targa", "top": "atlas:nero",
                                                              "xn": "atlas:nero", "xp": "atlas:nero"},
              faces=("yn", "top", "xn", "xp"))
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(x0, x1, 0, D, z0, hc)], coll)
    return o


# =================================================================================================================
# 5. recinzione, siepi, magnolia
# =================================================================================================================
def build_recinzione(coll, lod=0, name="SM_Viale_RecinzioneOgive_Mod4m"):
    """Modulo da 4 m lungo +X, origine all'inizio sul filo della recinzione. Card masked two-sided (barre, ogive) su
    cordolo in pietra 0,30 x 0,25 [F pin2]."""
    b = B()
    zc = 0.25
    b.face([(0, 0, zc - 0.02), (4, 0, zc - 0.02), (4, 0, zc + 1.98), (0, 0, zc + 1.98)], M_REC,
           [(0, 0), (1, 0), (1, 1), (0, 1)])
    if lod < 2:
        b.box(0, 4, -0.15, 0.15, -0.05, zc, M_FAS, faces=("top", "yn", "yp") if lod == 0 else ("top", "yn"))
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(0, 4, -0.15, 0.15, 0.0, 1.9)], coll)
    return o


HEDGES = {  # nome: (altezza, profondita', materiale, ondulazione)
    "SM_Viale_SiepeFotinia_Mod4m": (1.65, 1.0, M_FOT, 0.10),
    "SM_Viale_SiepeVerde_Mod4m": (1.6, 0.8, M_SVE, 0.08),
    "SM_Viale_SiepeBassa_Mod4m": (0.95, 1.2, M_SVE, 0.06),
}


def build_siepe(coll, name, lod=0):
    """Modulo di siepe da 4 m lungo +X, centrato su Y 0. Fianchi e cima suddivisi con gonfiori casuali (nulli ai capi:
    i moduli si accostano senza gradini). UV: 4 m x 2 m di texture."""
    H, Dp, mat, amp = HEDGES[name]
    nx, nz = ((8, 3), (4, 2), (2, 1))[lod]
    rng = np.random.default_rng(sum(map(ord, name)))
    xs = np.linspace(0, 4, nx + 1)
    zs = np.linspace(0, H, nz + 1)
    bump = rng.uniform(-amp, amp, (nx + 1, nz + 1, 2))
    crown = np.abs(rng.uniform(0.02, 0.10, nx + 1))
    bump[0] = bump[-1] = 0.0
    crown[0] = crown[-1] = 0.05
    b = B()

    def sp(i, j, sgn):
        top = j == nz
        bulge = bump[i, j, 0 if sgn > 0 else 1] * (0.3 if j == 0 else 1.0)
        y = sgn * (Dp / 2 + bulge - (0.12 if top else 0.0))
        return Vector((xs[i], y, H - 0.05 if top else zs[j]))

    def mid(i):
        return Vector((xs[i], 0, H + crown[i]))

    for sgn in (-1, 1):
        for i in range(nx):
            for j in range(nz):
                pts = [sp(i, j, sgn), sp(i + 1, j, sgn), sp(i + 1, j + 1, sgn), sp(i, j + 1, sgn)]
                if sgn > 0:
                    pts = pts[::-1]
                b.face(pts, mat, [(p.x / 4, p.z / 2) for p in pts])
    for i in range(nx):
        for pts in ([sp(i, nz, -1), sp(i + 1, nz, -1), mid(i + 1), mid(i)], [mid(i), mid(i + 1), sp(i + 1, nz, 1), sp(i, nz, 1)]):
            b.face(pts, mat, [(v.x / 4, 0.5 + v.y / 2) for v in pts])
    for i, sgn in ((0, -1), (nx, 1)):
        ring = [sp(i, j, -1) for j in range(nz + 1)] + [mid(i)] + [sp(i, j, 1) for j in range(nz, -1, -1)]
        if sgn > 0:
            ring = ring[::-1]
        b.face(ring, mat, [(v.y / 2 + 0.5, v.z / 2) for v in ring])
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(0, 4, -Dp / 2, Dp / 2, 0, H)], coll)
    return o


MAGN = dict(seed=71, cz=5.7, cr=(2.4, 2.3, 3.0), trunk=2.6)


def build_magnolia(coll, lod=0, name="SM_Viale_Magnolia"):
    """Magnolia grandiflora stradale [F pin, pin3, pin4]: fusto corto (~2,3 m), chioma ovale densa h ~8,5 m, Ø ~5,3 m."""
    rng = np.random.default_rng(MAGN["seed"])
    cz, cr = MAGN["cz"], MAGN["cr"]
    bm_ = bmesh.new()
    sides = (8, 6, 5)[lod]
    trunk = mm._curve((0, 0, 0), Vector((0.04, 0.02, 1)), MAGN["trunk"] + 0.4, 0.05, 3, rng)
    mm._branch(bm_, trunk, 0.17, 0.13, sides, 0)
    centers = []
    top = trunk[-2]
    for i in range(5):
        ang = 2 * math.pi * i / 5 + rng.uniform(-0.3, 0.3)
        d = Vector((math.cos(ang) * 0.45, math.sin(ang) * 0.45, 1.0))
        limb = mm._curve(top, d, rng.uniform(3.5, 4.8), 0.12, 3, rng)
        mm._branch(bm_, limb, 0.09, 0.03, max(sides - 3, 4), 0)
        centers.append((tuple(limb[-1]), 1.3))
        centers.append((tuple(limb[1]), 1.1))
    for i in range(46):
        d = Vector(rng.normal(0, 1, 3)).normalized()
        f = rng.uniform(0.5, 0.95) if i < 36 else rng.uniform(0.9, 1.02)
        rr = rng.uniform(1.0, 1.5) if i < 36 else rng.uniform(0.7, 1.0)
        centers.append(((d.x * cr[0] * f, d.y * cr[1] * f, cz + d.z * cr[2] * f), rr))
    ncard = (2500, 1150, 360)[lod]
    size = ((0.6, 1.0), (0.9, 1.5), (1.6, 2.4))[lod]
    cards = mm._cards(bm_, centers, rng, ncard, size, (0, 0, cz), cr)
    for m in (M_MCO, M_MCH):        # mm._finish_tree cerca i materiali per nome: devono essere quelli locali
        assert local_mat(m) is not None
    o = mm._finish_tree(lod_name(name, lod), bm_, cards, [M_MCO, M_MCH], coll)
    o.data.materials[0] = local_mat(M_MCO)
    o.data.materials[1] = local_mat(M_MCH)
    if lod == 0:
        ucx(name, [(-0.17, 0.17, -0.17, 0.17, 0.0, MAGN["trunk"])], coll)
    return o


# =================================================================================================================
# 6. suolo: fascia lato citta', Viale Diaz, dehors
# =================================================================================================================
FASCIA_L = 19.0


def _paint(b, x0, x1, y0, y1, z, key="vern_bianca"):
    b.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], M_ATL, "atlas:" + key)


def build_fascia(coll, lod=0, name="SM_Viale_FasciaCitta_Mod19m"):
    """Modulo da 19 m (come i moduli del viale), origine sul cordolo lato citta' (Y 138,75) all'inizio del modulo.
    Aiuola (Y +0..1,4), ciclabile 2,5 m [V] con linee di bordo e tratteggio centrale, marciapiede in masselli fino alla
    recinzione, striscia di ghiaietto sotto il cordolo della recinzione. Quota 0,16: 1 cm sopra la banda esistente
    (Z 0,15), che resta com'e'."""
    L = FASCIA_L
    z = Z_FASCIA_S
    yc0, yc1 = Y_CICL[0] - Y_CORD, Y_CICL[1] - Y_CORD
    ym = Y_RECINZ - 0.2 - Y_CORD
    yr = Y_RECINZ - Y_CORD
    b = B()
    b.face([(0, 0, z + 0.01), (L, 0, z + 0.01), (L, yc0, z + 0.01), (0, yc0, z + 0.01)], M_TER)
    b.face([(0, yc0, z + 0.01), (L, yc0, z + 0.01), (L, yc0, z), (0, yc0, z)], M_TER)
    b.face([(0, yc0, z), (L, yc0, z), (L, yc1, z), (0, yc1, z)], M_ASF)
    b.face([(0, yc1, z), (L, yc1, z), (L, ym, z), (0, ym, z)], M_MAS)
    b.face([(0, ym, z), (L, ym, z), (L, yr, z), (0, yr, z)], M_TER)
    b.face([(L, yr, -0.05), (0, yr, -0.05), (0, yr, z), (L, yr, z)], M_MAS)
    if lod < 2:
        zp = z + 0.004
        _paint(b, 0, L, yc0 + 0.05, yc0 + 0.15, zp)
        _paint(b, 0, L, yc1 - 0.15, yc1 - 0.05, zp)
        if lod == 0:
            per = L / 9
            ym_ = (yc0 + yc1) / 2
            for k in range(9):
                _paint(b, k * per + 0.3, k * per + 1.3, ym_ - 0.05, ym_ + 0.05, zp)
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(0, L, 0, yr, -0.05, z)], coll)
    return o


def build_diaz(coll, name="SM_Viale_Diaz_Imbocco"):
    """Viale Armando Diaz dall'innesto su Viale Italia fino a Via Chiodo (pezzo unico in coordinate di progetto,
    origine 0,0,0). Carreggiata a senso unico verso la citta' con sosta in linea ai due lati [F, D3], marciapiedi in
    masselli a +0,14, ciclabile che attraversa a raso, cerchio dipinto rosso-bianco (D6 [S]) e freccia."""
    b = B()
    z = Z_FASCIA_S
    zs = 0.30
    xa, xb = DIAZ_X
    y0 = Y_CORD
    b.face([(xa, y0, z), (xb, y0, z), (xb, DIAZ_Y1, z), (xa, DIAZ_Y1, z)], M_ASF)
    b.face([(-30, CHIODO_Y[0], z), (50, CHIODO_Y[0], z), (50, CHIODO_Y[1], z), (-30, CHIODO_Y[1], z)], M_ASF)
    for (m0, m1, ys) in ((DIAZ_MW[0], DIAZ_MW[1], 145.0), (DIAZ_ME[0], DIAZ_ME[1], Y_RECINZ)):
        b.face([(m0, ys, zs), (m1, ys, zs), (m1, CHIODO_Y[0], zs), (m0, CHIODO_Y[0], zs)], M_MAS)
        b.face([(m0, ys, z), (m1, ys, z), (m1, ys, zs), (m0, ys, zs)], M_FAS)
        b.face([(m1, CHIODO_Y[0], z), (m0, CHIODO_Y[0], z), (m0, CHIODO_Y[0], zs), (m1, CHIODO_Y[0], zs)], M_FAS)
    b.face([(xa, CHIODO_Y[0], z), (xa, 145.0, z), (xa, 145.0, zs), (xa, CHIODO_Y[0], zs)], M_FAS, flip=True)
    b.face([(xb, Y_RECINZ, z), (xb, CHIODO_Y[0], z), (xb, CHIODO_Y[0], zs), (xb, Y_RECINZ, zs)], M_FAS, flip=True)
    b.face([(DIAZ_MW[0], 145.0, -0.05), (DIAZ_MW[0], CHIODO_Y[0], -0.05), (DIAZ_MW[0], CHIODO_Y[0], zs),
            (DIAZ_MW[0], 145.0, zs)], M_FAS, flip=True)
    b.face([(DIAZ_ME[1], CHIODO_Y[0], -0.05), (DIAZ_ME[1], Y_RECINZ, -0.05), (DIAZ_ME[1], Y_RECINZ, zs),
            (DIAZ_ME[1], CHIODO_Y[0], zs)], M_FAS, flip=True)
    zp = z + 0.004
    for yl in (Y_CICL[0] + 0.05, Y_CICL[1] - 0.15):
        _paint(b, xa, xb, yl, yl + 0.1, zp)
    for xl, ys in ((xa + 2.0, 146.0), (xb - 2.0, 158.0)):
        y = ys
        while y < DIAZ_Y1 - 4:
            _paint(b, xl - 0.06, xl + 0.06, y, y + 3.0, zp)
            y += 5.0
    # cerchio dipinto rosso-bianco [F incrocio; D6 S]
    cx, cy = 9.5, 144.4
    nseg = 20
    u0, v0, u1, v1 = ATLAS.uv_rect("vern_bianca")
    wc = ((u0 + u1) / 2, (v0 + v1) / 2)
    for k in range(nseg):
        a0, a1 = 2 * math.pi * k / nseg, 2 * math.pi * (k + 1) / nseg
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        b.face([(cx, cy, zp), (cx + 0.55 * c0, cy + 0.55 * s0, zp), (cx + 0.55 * c1, cy + 0.55 * s1, zp)], M_ATL, [wc] * 3)
        b.face([(cx + 0.55 * c0, cy + 0.55 * s0, zp), (cx + 0.8 * c0, cy + 0.8 * s0, zp),
                (cx + 0.8 * c1, cy + 0.8 * s1, zp), (cx + 0.55 * c1, cy + 0.55 * s1, zp)], M_ATL, "atlas:vern_rossa")
    ax, ay = 9.5, 151.0
    arrow = [(ax - 0.08, ay, zp), (ax + 0.08, ay, zp), (ax + 0.08, ay + 3.2, zp), (ax + 0.35, ay + 3.2, zp),
             (ax, ay + 4.5, zp), (ax - 0.35, ay + 3.2, zp), (ax - 0.08, ay + 3.2, zp)]
    b.face(arrow, M_ATL, [wc] * len(arrow))
    # approdo delle strisce lato citta' lastricato (niente aiuola) [F pin]
    za = Z_FASCIA_S + 0.017
    b.face([(DIAZ_X[1], Y_CORD, za), (18.9, Y_CORD, za), (18.9, Y_CICL[0], za), (DIAZ_X[1], Y_CICL[0], za)], M_MAS)
    b.face([(18.9, Y_CORD, Z_FASCIA_S), (18.9, Y_CICL[0], Z_FASCIA_S), (18.9, Y_CICL[0], za), (18.9, Y_CORD, za)], M_MAS)
    # 2026-11-26: tolto il piazzale in ghiaietto a ovest di Diaz (X -9,0...0,6, Y 145-172) e i suoi tre bordi: li' ci sono
    # i Giardini pubblici (in UEFN siepe e alberi)
    o = b.finish(name, coll)
    ucx(name, [(xa, xb, y0, DIAZ_Y1, -0.05, z)], coll)
    return o


def build_dehors(coll, name="SM_Viale_Parco_Dehors"):
    """Piano dentro la recinzione: masselli davanti al Pin e all'annesso, ghiaietto lungo il fianco su Diaz [F pin2-pin4].
    Coordinate di progetto, origine 0,0,0."""
    b = B()
    z = 0.15
    b.face([(17.9, Y_RECINZ, z), (62.0, Y_RECINZ - 0.2, z), (62.0, PIN_Y0, z), (17.9, PIN_Y0, z)], M_MAS)
    b.face([(17.9, PIN_Y0, z - 0.02), (PIN_X0 - PIL_D, PIN_Y0, z - 0.02), (PIN_X0 - PIL_D, PIN_Y1 + 1.0, z - 0.02),
            (18.3, PIN_Y1 + 1.0, z - 0.02)], M_TER)
    b.face([(62.0, Y_RECINZ - 0.2, -0.05), (62.0, PIN_Y0, -0.05), (62.0, PIN_Y0, z), (62.0, Y_RECINZ - 0.2, z)], M_MAS)
    o = b.finish(name, coll)
    ucx(name, [(17.9, 62.0, Y_RECINZ - 0.2, PIN_Y0, -0.05, z)], coll)
    return o


# =================================================================================================================
# 7. angolo delle strisce: semafori, varco ZTL, centraline, pannello, palo cartelli
# =================================================================================================================
def _lantern(b, cx, cy, z0, z1, face_dir, key, w=0.30, d=0.24, back="nero"):
    """Lanterna a scatola; face_dir: '+x' o '-y' (faccia con la grafica dell'atlante)."""
    bk = "atlas:" + back
    if face_dir == "+x":
        b.box(cx - d / 2, cx + d / 2, cy - w / 2, cy + w / 2, z0, z1, M_ATL,
              uv={"xp": "atlas:" + key, "xn": bk, "yn": bk, "yp": bk, "top": bk, "bot": bk})
    else:
        b.box(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, z0, z1, M_ATL,
              uv={"yn": "atlas:" + key, "yp": bk, "xn": bk, "xp": bk, "top": bk, "bot": bk})


def build_semaforo(coll, lod=0, name="SM_Viale_SemaforoSbraccio"):
    """Semaforo alto lato Pin [F pin, incrocio]: palo verde scuro 5,6 m, sbraccio ricurvo di ~3,8 m verso -Y (sopra la
    carreggiata lato citta') con lanterna, lanterna in cima e lanterna bassa rivolte a +X (traffico da NE), lanterna
    pedonale e pulsantiera rivolte a -Y (verso le strisce). Origine alla base del palo."""
    b = B()
    sd = (10, 8, 6)[lod]
    pal = "atlas:verde_palo"
    b.cyl((0, 0, 0), (0, 0, 0.45), 0.11, sd, M_ATL, pal)
    b.cyl((0, 0, 0.45), (0, 0, 5.6), 0.07, sd, M_ATL, pal, r1=0.055)
    arm = [(0, 0, 5.2), (0, -0.35, 5.62), (0, -1.0, 5.85), (0, -2.2, 5.95), (0, -3.8, 5.95)]
    if lod == 2:
        arm = [arm[0], arm[2], arm[-1]]
    for p, q in zip(arm[:-1], arm[1:]):
        b.cyl(p, q, 0.045, max(sd - 2, 4), M_ATL, pal, cap=False)
    _lantern(b, 0, -3.8, 4.95, 5.85, "+x", "lant_veic")
    _lantern(b, 0.16, 0, 4.65, 5.55, "+x", "lant_veic")
    _lantern(b, 0.16, 0, 2.35, 3.25, "+x", "lant_veic")
    _lantern(b, 0, -0.19, 2.0, 2.6, "-y", "lant_ped", w=0.30, d=0.22)
    if lod < 2:
        b.box(-0.08, 0.08, -0.14, -0.06, 1.0, 1.32, M_ATL, uv="atlas:giallo")
        b.box(-0.14, -0.12, -4.08, -3.52, 4.85, 5.95, M_ATL, uv="atlas:nero", faces=("xn", "xp"))
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(-0.11, 0.11, -0.11, 0.11, 0, 5.6)], coll)
    return o


def build_varco(coll, lod=0, name="SM_Viale_PaloVarcoZTL"):
    """Palo del varco ZTL all'imbocco di Diaz [V telecamera OSM (7,7; 138,6) · F incrocio]: palo 5,5 m, braccio di 3,5 m
    verso +X sopra la corsia, telecamera, pannello 'VARCO ATTIVO' (testo generico). Origine alla base."""
    b = B()
    sd = (8, 6, 5)[lod]
    b.cyl((0, 0, 0), (0, 0, 5.5), 0.07, sd, M_ATL, "atlas:antracite")
    b.cyl((0, 0, 5.3), (3.5, 0, 5.3), 0.045, max(sd - 2, 4), M_ATL, "atlas:antracite")
    b.box(3.2, 3.55, -0.35, 0.0, 5.05, 5.25, M_ATL, uv="atlas:telecamera")
    rc = "atlas:retro_cartello"
    b.box(-0.3, 0.3, -0.1, -0.07, 3.0, 3.3, M_ATL, uv={"yn": "atlas:varco", "yp": rc, "top": rc, "xn": rc, "xp": rc},
          faces=("yn", "yp", "top", "xn", "xp"))
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(-0.07, 0.07, -0.07, 0.07, 0, 5.5)], coll)
    return o


CENTR = {"SM_Viale_Centralina_A": (0.6, 0.3, 1.3), "SM_Viale_Centralina_B": (0.7, 0.4, 1.0)}


def build_centralina(coll, name, lod=0):
    """Armadio stradale grigio chiaro con antine e tettuccio [F pin]. Fronte verso -Y."""
    w, d, h = CENTR[name]
    b = B()
    g = "atlas:grigio_centr"
    b.box(-w / 2, w / 2, -d / 2, d / 2, 0, h, M_ATL, uv={"yn": "atlas:centr_fronte", "yp": g, "xn": g, "xp": g, "top": g},
          faces=("yn", "yp", "xn", "xp", "top"))
    if lod < 2:
        b.box(-w / 2 - 0.03, w / 2 + 0.03, -d / 2 - 0.04, d / 2 + 0.03, h, h + 0.04, M_ATL, uv=g)
        b.box(-w / 2 - 0.02, w / 2 + 0.02, -d / 2 - 0.02, d / 2 + 0.02, -0.05, 0.08, M_ATL, uv="atlas:pietra",
              faces=("top", "xn", "xp", "yn", "yp"))
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(-w / 2, w / 2, -d / 2, d / 2, 0, h)], coll)
    return o


def build_pannello(coll, lod=0, name="SM_Viale_PannelloParco"):
    """Pannello verde-bianco del parco su due pali [F pin, pin2]: 2,2 x 1,3 m, bordo superiore a 3 m; testo inventato."""
    b = B()
    sd = (8, 6, 4)[lod]
    for x in (-0.95, 0.95):
        b.cyl((x, 0.03, 0), (x, 0.03, 3.05), 0.04, sd, M_ATL, "atlas:verde_palo")
    v = "atlas:verde_palo"
    b.box(-1.1, 1.1, -0.02, 0.02, 1.7, 3.0, M_ATL, uv={"yn": "atlas:pannello", "yp": "atlas:pannello_retro",
                                                       "top": v, "bot": v, "xn": v, "xp": v})
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(-1.1, 1.1, -0.05, 0.08, 0, 3.05)], coll)
    return o


def build_palo_ztl(coll, lod=0, name="SM_Viale_PaloCartelliZTL"):
    """Palo con cartelli all'imbocco di Diaz [F pin, incrocio]: ZTL (testi generici), pannello integrativo, divieto di
    transito, divieto di sosta. Grafica generica, nessun testo copiato. Fronte verso -Y."""
    b = B()
    sd = (8, 6, 4)[lod]
    rc = "atlas:retro_cartello"
    b.cyl((0, 0.04, 0), (0, 0.04, 3.45), 0.03, sd, M_ATL, rc)
    for key, z0, w, h in (("ztl", 2.5, 0.6, 0.9), ("integrativo", 2.25, 0.6, 0.22), ("div_transito", 1.6, 0.6, 0.6),
                          ("div_sosta", 0.98, 0.6, 0.6)):
        b.box(-w / 2, w / 2, -0.01, 0.01, z0, z0 + h, M_ATL,
              uv={"yn": "atlas:" + key, "yp": rc, "top": rc, "bot": rc, "xn": rc, "xp": rc})
    o = b.finish(lod_name(name, lod), coll)
    if lod == 0:
        ucx(name, [(-0.3, 0.3, -0.03, 0.07, 0, 3.45)], coll)
    return o


# =================================================================================================================
# 8. costruzione di tutto il kit
# =================================================================================================================
LODDED = {
    "SM_Viale_Padiglione": lambda c, l: build_padiglione(c, l),
    "SM_Viale_PadiglioneAnnesso": lambda c, l: build_annesso(c, l),
    "SM_Viale_RecinzioneOgive_Mod4m": lambda c, l: build_recinzione(c, l),
    "SM_Viale_SiepeFotinia_Mod4m": lambda c, l: build_siepe(c, "SM_Viale_SiepeFotinia_Mod4m", l),
    "SM_Viale_SiepeVerde_Mod4m": lambda c, l: build_siepe(c, "SM_Viale_SiepeVerde_Mod4m", l),
    "SM_Viale_SiepeBassa_Mod4m": lambda c, l: build_siepe(c, "SM_Viale_SiepeBassa_Mod4m", l),
    "SM_Viale_Magnolia": lambda c, l: build_magnolia(c, l),
    "SM_Viale_FasciaCitta_Mod19m": lambda c, l: build_fascia(c, l),
    "SM_Viale_SemaforoSbraccio": lambda c, l: build_semaforo(c, l),
    "SM_Viale_PaloVarcoZTL": lambda c, l: build_varco(c, l),
    "SM_Viale_Centralina_A": lambda c, l: build_centralina(c, "SM_Viale_Centralina_A", l),
    "SM_Viale_Centralina_B": lambda c, l: build_centralina(c, "SM_Viale_Centralina_B", l),
    "SM_Viale_PannelloParco": lambda c, l: build_pannello(c, l),
    "SM_Viale_PaloCartelliZTL": lambda c, l: build_palo_ztl(c, l),
}
SINGLE = {"SM_Viale_Diaz_Imbocco": build_diaz, "SM_Viale_Parco_Dehors": build_dehors}
BUDGET = {"SM_Viale_Padiglione": 5000, "SM_Viale_PadiglioneAnnesso": 1500, "SM_Viale_RecinzioneOgive_Mod4m": 200,
          "SM_Viale_SiepeFotinia_Mod4m": 600, "SM_Viale_SiepeVerde_Mod4m": 600, "SM_Viale_SiepeBassa_Mod4m": 400,
          "SM_Viale_Magnolia": 6000, "SM_Viale_FasciaCitta_Mod19m": 300, "SM_Viale_Diaz_Imbocco": 800,
          "SM_Viale_Parco_Dehors": 300, "SM_Viale_SemaforoSbraccio": 1500, "SM_Viale_PaloVarcoZTL": 400,
          "SM_Viale_Centralina_A": 150, "SM_Viale_Centralina_B": 150, "SM_Viale_PannelloParco": 200,
          "SM_Viale_PaloCartelliZTL": 300}


def build_all():
    coll = pk._coll(KIT)
    out = {}
    for nm, fn in LODDED.items():
        for l in range(3):
            o = fn(coll, l)
            out[o.name] = pk.tri_count(o)
    for nm, fn in SINGLE.items():
        o = fn(coll)
        out[o.name] = pk.tri_count(o)
    for o in coll.objects:
        hide = o.name.startswith("UCX") or "_LOD" in o.name
        o.hide_render = hide
        o.hide_viewport = hide
    return out


# =================================================================================================================
# 9. posa (coordinate di progetto) e CSV
# =================================================================================================================
MAGNOLIE_X = (22.0, 43.0, 56.0, 69.0, 82.0, 95.0, 108.0, 121.0, 134.0, 147.0, 160.0)   # [F] 22 e 43 · passo 13 [S]
Y_SIEPE_STRADA = 139.45
PINI = ((30.0, 182.0), (48.0, 186.0), (62.0, 168.0), (78.0, 160.0), (92.0, 178.0))     # [S] scheda §6.1
AUTO_DIAZ = ("SM_Morin_Auto_A_v2_Bianco", "SM_Morin_Auto_B_v2_Argento", "SM_Morin_Auto_C_v2_BluScuro",
             "SM_Morin_Auto_B_v2_GrigioScuro", "SM_Morin_Auto_A_v2_Rosso", "SM_Morin_Auto_C_v2_BiancoPerla",
             "SM_Morin_Auto_C_v2_Nero", "SM_Morin_Auto_A_v2_Azzurro")


def _along(rows, asset, tag, pts, step, offset=0.0, z=0.0, nota="", min_last=0.0):
    """Moduli da `step` m lungo una polilinea (origine del modulo all'inizio, asse +X del modulo lungo il tratto);
    l'ultimo modulo di ogni tratto e' arretrato per finire sul vertice (sovrapposizione, niente buchi)."""
    k = 0
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        d = Vector((xb - xa, yb - ya, 0))
        L = d.length
        if L < min_last:
            continue
        t = d / L
        nrm = Vector((-t.y, t.x, 0))
        yaw = math.degrees(math.atan2(t.y, t.x))
        n = max(1, math.ceil(L / step - 1e-6))
        for i in range(n):
            s = min(i * step, L - step) if L >= step else 0.0
            p = Vector((xa, ya, 0)) + t * s + nrm * offset
            rows.append(ue_row(asset, f"{tag}_{k:03d}", round(p.x, 3), round(p.y, 3), z, round(yaw, 3), 1.0, nota))
            k += 1
    return k


def layout(seed=20261126):
    rng = np.random.default_rng(seed)
    R = []
    R.append(ue_row("SM_Viale_Padiglione", "Viale_Padiglione", *PIN_ORIG, 0.0, 1.0,
                    "Pin 'LA PUNTINA': impronta OSM 2013 [V], fronte Y 151,0 [S], gronda 5,0 [S]"))
    R.append(ue_row("SM_Viale_PadiglioneAnnesso", "Viale_PadiglioneAnnesso", *ANN_ORIG, 0.0, 1.0,
                    "'TERRAZZA OLIVONA' [S misure, F pin3-pin4]"))
    R.append(ue_row("SM_Viale_Diaz_Imbocco", "Viale_Diaz_Imbocco", 0.0, 0.0, 0.0, 0.0, 1.0, "pezzo in coordinate di progetto"))
    R.append(ue_row("SM_Viale_Parco_Dehors", "Viale_Parco_Dehors", 0.0, 0.0, 0.0, 0.0, 1.0, "pezzo in coordinate di progetto"))
    for k in range(9):
        R.append(ue_row("SM_Viale_FasciaCitta_Mod19m", f"Viale_FasciaCitta_{k:02d}", DIAZ_X[1] + FASCIA_L * k, Y_CORD, 0.0,
                        0.0, 1.0, "sopra la banda esistente Y 138,75-145 (+1 cm)"))
    _along(R, "SM_Viale_RecinzioneOgive_Mod4m", "Viale_Recinzione_Fronte", RECINZ_FRONTE, 4.0, z=0.12,
           nota="way 913139320 [V]")
    _along(R, "SM_Viale_RecinzioneOgive_Mod4m", "Viale_Recinzione_Diaz", RECINZ_DIAZ, 4.0, z=0.12, nota="way 913139320 [V]")
    _along(R, "SM_Viale_SiepeFotinia_Mod4m", "Viale_Fotinia", [(18.0, 147.48), (61.3, 147.27)], 4.0, offset=0.6, z=0.12,
           nota="[F pin, pin3] X 18-61")
    _along(R, "SM_Viale_SiepeVerde_Mod4m", "Viale_SiepeParco_Diaz", [(17.78, 148.2), (17.78, 153.31), (18.75, 191.86)],
           4.0, offset=-0.5, z=0.12, nota="rampicante/siepe verde [F pin2]")
    _along(R, "SM_Viale_SiepeVerde_Mod4m", "Viale_SiepeParco_Fronte", [(80.0, 147.18), (167.5, 146.74)], 4.0, offset=0.55,
           z=0.12, nota="siepe verde dietro la recinzione dell'area giochi [F giostre]")
    # siepe bassa stradale, interrotta alle magnolie
    xs = [19.0] + [v for x in MAGNOLIE_X for v in (x - 1.0, x + 1.0)] + [168.0]
    k = 0
    for a, b_ in zip(xs[0::2], xs[1::2]):
        if b_ - a < 2.5:
            continue
        n = math.ceil((b_ - a) / 4.0 - 1e-6)
        for i in range(n):
            s = min(a + 4.0 * i, b_ - 4.0) if b_ - a >= 4.0 else a
            R.append(ue_row("SM_Viale_SiepeBassa_Mod4m", f"Viale_SiepeStrada_{k:03d}", round(s, 3), Y_SIEPE_STRADA,
                            Z_FASCIA_S, 0.0, 1.0, "[F pin, pin3, giostre]"))
            k += 1
    for i, x in enumerate(MAGNOLIE_X):
        R.append(ue_row("SM_Viale_Magnolia", f"Viale_Magnolia_{i:02d}", x, Y_SIEPE_STRADA, Z_FASCIA_S,
                        round(float(rng.uniform(0, 360)), 1), round(float(rng.uniform(0.9, 1.1)), 2),
                        "[F] 22 e 43 · passo 13 m [S]"))
    R.append(ue_row("SM_Viale_SemaforoSbraccio", "Viale_Semaforo_LatoPin", 17.5, 139.6, Z_FASCIA_S, 0.0, 1.0,
                    "sostituisce Semaforo_01 (17,0; 139,1) [F pin, incrocio]"))
    R.append(ue_row("SM_Viale_PaloVarcoZTL", "Viale_VarcoZTL", 4.4, 139.4, 0.15, 0.0, 1.0,
                    "telecamera OSM (7,7; 138,6) [V], palo [S]"))
    R.append(ue_row("SM_Viale_PaloCartelliZTL", "Viale_CartelliZTL", 14.25, 143.0, Z_FASCIA_S, 0.0, 1.0, "[F pin] [S]"))
    R.append(ue_row("SM_Viale_Centralina_A", "Viale_Centralina_A", 23.0, 146.25, Z_FASCIA_S, 0.0, 1.0, "[F pin]"))
    R.append(ue_row("SM_Viale_Centralina_B", "Viale_Centralina_B", 27.0, 146.25, Z_FASCIA_S, 0.0, 1.0, "[F pin]"))
    R.append(ue_row("SM_Viale_PannelloParco", "Viale_PannelloParco", 20.6, 146.6, Z_FASCIA_S, 0.0, 1.0, "[F pin, pin2]"))
    # riusi
    R.append(ue_row("SM_Morin_LampionePastorale", "Viale_LampioneAngolo", 14.0, 139.35, Z_FASCIA_S, 90.0, 1.0,
                    "riuso (Molo Italia): lampione in ghisa all'angolo [F pin]"))
    R.append(ue_row("SM_Garibaldi_Cestino", "Viale_CestinoAngolo", 13.95, 141.0, Z_FASCIA_S, 0.0, 1.0, "riuso [F pin]"))
    R.append(ue_row("SM_Garibaldi_Bicicletta", "Viale_BiciAngolo", 18.4, 139.95, Z_FASCIA_S, 180.0, 1.0,
                    "riuso, appoggiata al semaforo [F pin]"))
    for i, x in enumerate((31.0, 38.5, 46.0, 54.6)):
        R.append(ue_row("SM_Molo_Ombrellone3x3", f"Viale_PinOmbrellone_{i}", x, 149.35, 0.15, 0.0, 1.0,
                        "riuso, dehors [F pin3, pin4]"))
    for i, (x, y) in enumerate(PINI):
        R.append(ue_row("SM_Morin_PinoDomestico", f"Viale_PinoAllende_{i}", x, y, 0.0, round(float(rng.uniform(0, 360)), 1),
                        round(float(rng.uniform(1.25, 1.4)), 2), "riuso, pini domestici del Parco Allende [F] posizioni [S]"))
    k = 0
    for xr, y0 in ((3.4, 156.0), (14.9, 153.0)):
        y = y0
        while y < 289.0:
            a = "SM_Albero_LatifogliaA" if k % 2 == 0 else "SM_Albero_LatifogliaB"
            R.append(ue_row(a, f"Viale_DiazPlatano_{k:02d}", xr + float(rng.normal(0, 0.15)), round(y, 2), 0.30,
                            round(float(rng.uniform(0, 360)), 1), round(float(rng.uniform(0.95, 1.05)), 2),
                            "platani di Viale Diaz [F] passo 7,5 [S]"))
            y += 7.5 + float(rng.uniform(-0.6, 0.6))
            k += 1
    k = 0
    for xc, y0, y1 in ((DIAZ_X[0] + 1.0, 147.5, 200.0), (DIAZ_X[1] - 1.0, 160.0, 200.0)):
        y = y0
        while y < y1:
            if rng.random() < 0.85:
                R.append(ue_row(AUTO_DIAZ[int(rng.integers(0, len(AUTO_DIAZ)))], f"Viale_DiazAuto_{k:02d}", xc,
                                round(y + 2.4, 2), Z_FASCIA_S, 90.0, 1.0, "sosta su Diaz (D3 [S] dalle foto), riuso auto v2"))
                k += 1
            y += 5.4
    # 2026-11-26: tolta la sosta a pettine a ovest di Diaz (X -3,2, Viale_DiazAuto_17-20): li' ci sono i Giardini pubblici
    for i, (a, x) in enumerate((("SM_Fondale_Palazzo_B", -16.0), ("SM_Fondale_Palazzo_A", 9.5), ("SM_Fondale_Palazzo_C", 34.0))):
        R.append(ue_row(a, f"Viale_DiazFondo_{i}", x, 306.0, 0.0, 0.0, 1.0,
                        "fondo di Diaz su Via Chiodo [S]: posare solo se il Blockout_Fondale_v5 non ha gia' un isolato li'"))
    return R


def write_csv(rows, path=EXPDIR + "/viale_lato_citta.csv"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = ["asset,nome,x_m,y_m,z_m,yaw_deg,scala,ue_x,ue_y,ue_z,ue_yaw,nota"]
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0.0"
    for r in rows:
        lines.append(",".join([r["asset"], r["nome"], f(r["x"]), f(r["y"]), f(r["z"]), f(r["yaw"]), f(r["scala"]),
                               f(r["x"] * 100), f(-r["y"] * 100), f(r["z"] * 100), f(-r["yaw"]),
                               '"' + r["nota"].replace('"', "'") + '"']))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return len(rows)


def build_context(rows, name="VLC_Istanze"):
    coll = pk._coll(name)
    for o in list(coll.objects):
        bpy.data.objects.remove(o)       # istanze di anteprima generate qui (rigenerate a ogni posa)
    for r in rows:
        src = bpy.data.objects.get(r["asset"])
        if src is None:
            print("manca", r["asset"])
            continue
        o = bpy.data.objects.new("CTXL_" + r["nome"], src.data)
        coll.objects.link(o)
        o.location = (r["x"], r["y"], r["z"])
        o.rotation_euler = (0, 0, math.radians(r["yaw"]))
        o.scale = (r["scala"],) * 3
    for o in bpy.data.collections[KIT].objects:
        o.hide_render = True
        o.hide_viewport = True
    return coll


# =================================================================================================================
# 10. export
# =================================================================================================================
def export_all(overwrite=False, names=None):
    import importlib
    import morin_export
    importlib.reload(morin_export)
    os.makedirs(EXPDIR, exist_ok=True)
    kit = bpy.data.collections[KIT]
    vis = {o.name: (o.hide_viewport, o.hide_get()) for o in kit.objects}
    for o in kit.objects:
        o.hide_viewport = False
        o.hide_set(False)
        o.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    preset = dict(morin_export.FBX_PRESET)
    reps = []
    try:
        for nm in (names or list(LODDED) + list(SINGLE)):
            for lod in ((0, 1, 2) if nm in LODDED else (0,)):
                on = lod_name(nm, lod)
                if lod:
                    morin_export.FBX_PRESET["embed_textures"] = False
                    morin_export.FBX_PRESET["path_mode"] = "STRIP"
                else:
                    morin_export.FBX_PRESET.clear()
                    morin_export.FBX_PRESET.update(preset)
                r = morin_export.export_fbx([bpy.data.objects[on]], f"{EXPDIR}/{on}.fbx", mode="asset",
                                            overwrite=overwrite, include_ucx=(lod == 0), bake_rotation=(lod > 0),
                                            verbose=False)
                reps.append(r)
    finally:
        morin_export.FBX_PRESET.clear()
        morin_export.FBX_PRESET.update(preset)
        for n, (hv, hg) in vis.items():
            o = bpy.data.objects.get(n)
            if o is not None:
                o.hide_viewport = hv
                o.hide_set(hg)
    return reps


# =================================================================================================================
# 11. camere e render di controllo
# =================================================================================================================
CAMS = {  # nome: (posizione, phi gradi di progetto (0 = +X, 90 = +Y), beccheggio, fov orizzontale, (larghezza, altezza))
    "CAM_VLC_Spawn": ((17.0, 97.0, 0.15 + 1.7), 90.0, 2.0, 80.0, (1600, 800)),
    "CAM_VLC_Strisce": ((15.25, 123.0, 0.02 + 1.7), 92.0, 3.0, 80.0, (1600, 800)),
    "CAM_VLC_Pin": ((20.0, 128.5, 2.5), 87.0, 2.0, 108.0, (1490, 715)),
    "CAM_VLC_Incrocio": ((5.0, 128.0, 2.5), 80.0, 3.0, 108.0, (1487, 704)),
}


def cameras():
    coll = pk._coll("VLC_Camere")
    out = []
    for name, (pos, phi, pitch, fov, res) in CAMS.items():
        cam = bpy.data.objects.get(name)
        if cam is None:
            cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
            coll.objects.link(cam)
        cam.location = pos
        a = math.radians(phi)
        fwd = Vector((math.cos(a), math.sin(a), math.tan(math.radians(pitch)))).normalized()
        cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.angle = math.radians(fov)
        cam.data.clip_start = 0.1
        cam.data.clip_end = 6000
        cam["res"] = res
        out.append(cam)
    return out


def render(cam, path, samples=48):
    s = bpy.context.scene
    try:
        s.render.engine = "CYCLES"
    except TypeError:
        pass
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    try:
        s.cycles.device = "GPU"
    except TypeError:
        pass
    c = bpy.data.objects[cam]
    s.camera = c
    s.render.resolution_x, s.render.resolution_y = c["res"]
    s.render.resolution_percentage = 100
    s.render.filepath = path
    s.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    return path


def confronto(render_path, foto, out):
    a = tp.load(f"{FOTO}/{foto}")[..., :3]
    b = tp.load(render_path)[..., :3]
    if b.shape[1] != a.shape[1]:
        b = tp.resize(b, a.shape[1], int(round(b.shape[0] * a.shape[1] / b.shape[1])))
    sep = np.ones((6, a.shape[1], 3), np.float32)
    tp.save(np.concatenate([a, sep, b], 0), out)
    return out


def renders(which=None):
    qa = PROJ + "/docs/qa"
    out = []
    todo = {"CAM_VLC_Spawn": "blender_pin_v1_spawn.png", "CAM_VLC_Strisce": "blender_pin_v1_strisce.png",
            "CAM_VLC_Pin": "blender_pin_v1_pin.png", "CAM_VLC_Incrocio": "blender_pin_v1_incrocio.png"}
    for cam, fn in todo.items():
        if which and cam not in which:
            continue
        p = render(cam, f"{qa}/{fn}")
        out.append(p)
        if cam == "CAM_VLC_Pin":
            out.append(confronto(p, "pin.png", f"{qa}/blender_pin_v1_pin_confronto.png"))
        if cam == "CAM_VLC_Incrocio":
            out.append(confronto(p, "incrocio_molo_italia_passegiata_morin_verso_giardini.png",
                                 f"{qa}/blender_pin_v1_incrocio_confronto.png"))
    return out
