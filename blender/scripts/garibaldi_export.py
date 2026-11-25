"""garibaldi_export.py — export FBX della Piazza Garibaldi con morin_export (preset CLAUDE.md §4) e render di controllo.

LOD0: con UCX ed Embed Textures (preset). LOD1/LOD2: rotazione nei vertici (bake_rotation, per import_lod/set_lod_from_static_mesh)
e SENZA texture incorporate (in UEFN servono solo come geometria dei LOD: i materiali sono quelli del LOD0), cosi' la cartella
non triplica il peso delle texture.

    import garibaldi_export as ge; importlib.reload(ge)
    rep = ge.export_all(overwrite=False)
    ge.renders()
"""
import importlib
import os

import bpy

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
EXPDIR = PROJ + "/exports/piazza_garibaldi"
QA = PROJ + "/docs/qa"


def assets():
    out = []
    for c in ("GARIBALDI_Suolo", "GARIBALDI_Facciate", "GARIBALDI_Fondali"):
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


def renders(samples=64, pct=100):
    sc = bpy.context.scene
    for o in bpy.data.objects:
        if o.name.startswith("UCX_") or "_LOD" in o.name or o.name.startswith("REF_"):
            o.hide_render = True
    try:
        sc.render.engine = "CYCLES"
    except TypeError:
        pass
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 900, pct
    out = []
    for cam, fn in (("CAM_Arrivo", "blender_garibaldi_v1_arrivo.png"),
                    ("CAM_Prione", "blender_garibaldi_v1_imbocco_prione.png"),
                    ("CAM_VersoPrione", "blender_garibaldi_v1_verso_prione.png")):
        sc.camera = bpy.data.objects[cam]
        sc.render.filepath = f"{QA}/{fn}"
        bpy.ops.render.render(write_still=True)
        out.append(sc.render.filepath)
    return out
