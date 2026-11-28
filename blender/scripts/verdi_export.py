"""verdi_export.py — export FBX della Piazza Verdi (tranche 1, 2026-11-28) con morin_export (preset CLAUDE.md §4), CSV di posa e render.

LOD0: con UCX ed Embed Textures (preset). LOD1/LOD2: rotazione nei vertici (bake_rotation, per import_lod) e senza texture incorporate
(come garibaldi_export). Tutti gli asset hanno origine (0,0,0) della terna locale: in UEFN si posano tutti nel punto T della scheda §15
(solo traslazione, yaw 0).

    import verdi_export as ve; importlib.reload(ve)
    rep = ve.export_all(overwrite=False)
    ve.write_csv(); ve.renders()
"""
import csv
import importlib
import os

import bpy

import verdi_dati as vd

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
EXPDIR = PROJ + "/exports/piazza_verdi"
QA = PROJ + "/docs/qa"
COLLS = ("VERDI_Suolo", "VERDI_Facciate", "VERDI_Fondali", "VERDI_Poste", "VERDI_Buren")   # VERDI_Posa (anteprima) non si esporta


def assets():
    out = []
    for c in COLLS:
        for o in bpy.data.collections[c].objects:
            if o.type == "MESH" and o.name.startswith("SM_") and "_LOD" not in o.name:
                out.append(o.name)
    return sorted(out)


def export_all(overwrite=False, names=None):
    import morin_export
    importlib.reload(morin_export)
    os.makedirs(EXPDIR, exist_ok=True)
    reps = []
    vis = {o.name: (o.hide_viewport, o.hide_get()) for o in bpy.context.scene.objects}
    for o in bpy.context.scene.objects:
        o.hide_viewport = False
        o.hide_set(False)
    bpy.context.view_layer.update()
    preset = dict(morin_export.FBX_PRESET)
    try:
        for nm in (names or assets()):
            for lod in (0, 1, 2):
                on = nm if lod == 0 else f"{nm}_LOD{lod}"
                if lod:
                    morin_export.FBX_PRESET["embed_textures"] = False
                    morin_export.FBX_PRESET["path_mode"] = "STRIP"
                else:
                    morin_export.FBX_PRESET.update(preset)
                r = morin_export.export_fbx([bpy.data.objects[on]], f"{EXPDIR}/{on}.fbx", mode="asset", overwrite=overwrite,
                                            include_ucx=(lod == 0), bake_rotation=(lod > 0), verbose=False)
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


NOTE = {
    "SM_Verdi_Poste": "pezzo unico (deroga 25k): torre, scalinate, pennoni [V OSM/NC5, F C10]",
    "SM_Verdi_Suolo_Centro": "cavea abbassata 0,9 m con gradoni e rampe [S]",
}


# asset posati con un CSV proprio (non nel punto T): verdi_buren.write_csv() -> verdi_buren_posizioni.csv
PROPS = ("SM_Verdi_Buren_Portale", "SM_Verdi_Buren_Colonna", "SM_Verdi_Buren_ColonnaVasca", "SM_Verdi_Vasca_Centrale",
         "SM_Verdi_AranciaA", "SM_Verdi_AranciaB")


def write_csv(path=None):
    """Una riga per asset: tutti in (0,0,0) della terna locale = punto T. Colonne: metri locali, uu relativi a T, uu assoluti con il
    T proposto dalla scheda §15 (T_Verdi = (-50000, 130000, 30000))."""
    path = path or f"{EXPDIR}/verdi_posizioni.csv"
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["asset", "nome", "x_m", "y_m", "z_m", "yaw_deg", "scala", "ue_rel_x", "ue_rel_y", "ue_rel_z", "ue_yaw",
                    "ue_x", "ue_y", "ue_z", "lod1", "lod2", "nota"])
        for nm in assets():
            if nm in PROPS:
                continue
            ax, ay, az = vd.to_ue(0.0, 0.0, 0.0)
            w.writerow([nm, nm.replace("SM_", ""), 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, ax, ay, az,
                        f"{nm}_LOD1.fbx", f"{nm}_LOD2.fbx", NOTE.get(nm, "")])
    return path


def renders(samples=64, pct=100, only=None):
    """Render Cycles dalle camere CAM_Verdi_* in docs/qa/arte_verdi_*.png (risoluzione dalla proprieta' "res" della camera, se c'e')."""
    sc = bpy.context.scene
    hidden = {o.name for o in bpy.data.collections["VERDI_Buren"].objects} if "VERDI_Buren" in bpy.data.collections else set()
    for o in bpy.data.objects:
        o.hide_render = o.name.startswith("UCX_") or "_LOD" in o.name or o.name in hidden
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_percentage = pct
    out = []
    for cam in sorted(o.name for o in bpy.data.objects if o.name.startswith("CAM_Verdi_")):
        if only and cam[len("CAM_Verdi_"):] not in only:
            continue
        sc.camera = bpy.data.objects[cam]
        sc.render.resolution_x, sc.render.resolution_y = tuple(sc.camera.get("res", (1600, 900)))
        sc.render.filepath = f"{QA}/arte_verdi_{cam[len('CAM_Verdi_'):].lower()}.png"
        bpy.ops.render.render(write_still=True)
        out.append(sc.render.filepath)
    return out


def confronto(foto, render, out, crop=None, gap=12):
    """Foto | render affiancati alla stessa altezza (PNG in docs/qa). crop = (x0, y0, x1, y1) in pixel della foto (toglie bordi/interfaccia)."""
    import numpy as np
    import morin_texphoto as tp
    a = tp.load(foto)[..., :3]
    if crop:
        x0, y0, x1, y1 = crop
        a = a[y0:y1, x0:x1]
    b = tp.load(render)[..., :3]
    H = max(a.shape[0], b.shape[0])
    a = tp.resize(a, int(round(a.shape[1] * H / a.shape[0])), H)
    b = tp.resize(b, int(round(b.shape[1] * H / b.shape[0])), H)
    img = np.ones((H, a.shape[1] + gap + b.shape[1], 3), np.float32)
    img[:, :a.shape[1]] = a
    img[:, a.shape[1] + gap:] = b
    tp.save(img, out)
    return out
