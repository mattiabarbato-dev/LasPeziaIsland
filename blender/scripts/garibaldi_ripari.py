"""garibaldi_ripari.py - gazebo del mercato di Piazza Garibaldi (ripari per l'arena del boss).

Asset: SM_Garibaldi_Gazebo_Mercato (3x3 m) e SM_Garibaldi_Gazebo_Mercato_Lungo (3x5 m), LOD0/1/2 + UCX.
Origine al centro della base, Z=0 a terra, lato lungo del tetto lungo X. Banconi bassi (1,1 m) sul lato -Y e sul lato -X.
Materiali (2 slot, texture GIA nel progetto, nessuna nuova): M_Molo_TendaRighe (tela bianca, meta inferiore di T_Molo_TendaRighe 1024; anche pali), M_Morin_Imbarco_Legno (T_Morin_Imbarco_Legno 2048, ~1 rip/m).
Uso (Blender in background):  blender -b blender/piazza_garibaldi.blend --python blender/scripts/garibaldi_ripari.py
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

PROJ = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
EXPDIR = PROJ + "/exports/piazza_garibaldi"
COLL = "GARIBALDI_Ripari"


TEX = PROJ + "/blender/textures"


def mat(name, tex_dir, tex_base):
    """Materiale con D/N/ORM da texture GIA presenti nel progetto (stessi nomi delle MI di UEFN)."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if any(n.type == "TEX_IMAGE" for n in nt.nodes):
        return m

    def img(suffix, cs):
        im = bpy.data.images.load(f"{TEX}/{tex_dir}/{tex_base}_{suffix}.png", check_existing=True)
        im.colorspace_settings.name = cs
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        return n
    d = img("D", "sRGB")
    nrm = img("N", "Non-Color")
    orm = img("ORM", "Non-Color")
    nt.links.new(d.outputs["Color"], b.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nrm.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(orm.outputs["Color"], sp.inputs["Color"])
    nt.links.new(sp.outputs["Green"], b.inputs["Roughness"])
    nt.links.new(sp.outputs["Blue"], b.inputs["Metallic"])
    return m


def box(bm, cx, cy, z0, sx, sy, sz, mi):
    r = bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    vs = r["verts"]
    for v in vs:
        v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, z0 + (v.co.z + 0.5) * sz))
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mi
    return vs


def cyl(bm, cx, cy, z0, rad, h, seg, mi):
    r = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=rad, radius2=rad, depth=h, calc_uvs=True)
    for v in r["verts"]:
        v.co = Vector((cx + v.co.x, cy + v.co.y, z0 + v.co.z + h / 2))
    for f in {f for v in r["verts"] for f in v.link_faces}:
        f.material_index = mi


def prism_roof(bm, L, W, eave, ridge, drop, mi):
    """Tetto a due falde con colmo lungo X: sezione pentagonale estrusa su L (convesso)."""
    prof = [(-W / 2, eave - drop), (-W / 2, eave), (0, ridge), (W / 2, eave), (W / 2, eave - drop)]
    vs = []
    for x in (-L / 2, L / 2):
        vs.append([bm.verts.new((x, y, z)) for y, z in prof])
    a, b = vs
    n = len(prof)
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    for f in bm.faces:
        if f.verts[0] in a + b or True:
            pass
    return a + b


def assign_uv(bm):
    """UV a proiezione a scatola (1 UV = 1 m)."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            p = l.vert.co
            if f.material_index == 1:
                # legno: 1 ripetizione/m, doghe lungo l'orizzontale (u = quota o y, v = coordinata orizzontale)
                l[uv].uv = {0: (p.z, p.y), 1: (p.z, p.x), 2: (p.y, p.x)}[ax]
            else:
                # tela: meta inferiore (bianca) della texture, V ~0,14..0,37 (dentro la meta bianca); 0,2 U/m, 0,04 V/m
                a, b = {0: (p.y, p.z), 1: (p.x, p.z), 2: (p.x, p.y)}[ax]
                l[uv].uv = (0.2 * a, 0.25 + 0.04 * b)


def produce(bm, x0, x1, y, z0, mi, rich):
    """Cassette basse con prodotti stilizzati (cumuli) in fila sul piano del bancone."""
    n = max(2, int(round((x1 - x0) / 0.5)))
    w = (x1 - x0) / n
    for i in range(n):
        cx = x0 + (i + 0.5) * w
        box(bm, cx, y, z0, w - 0.05, 0.42, 0.10, mi)
        if rich:
            r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.13, calc_uvs=True)
            for v in r["verts"]:
                v.co = Vector((cx + v.co.x * 1.2, y + v.co.y * 1.1, z0 + 0.15 + v.co.z * 0.8))
            for f in {f for v in r["verts"] for f in v.link_faces}:
                f.material_index = mi
        else:
            box(bm, cx, y, z0 + 0.10, w - 0.12, 0.34, 0.07, mi)


def build(name, L, W=3.0, rich=True, collisions=True):
    hx, hy = L / 2 - 0.05, W / 2 - 0.05
    bm = bmesh.new()
    MT, ML = 0, 1  # Tela, Legno
    # pali (ottagoni) e traversi
    for sx in (-1, 1):
        for sy in (-1, 1):
            if rich:
                cyl(bm, sx * hx, sy * hy, 0, 0.035, 2.2, 8, MT)
                box(bm, sx * hx, sy * hy, 0, 0.12, 0.12, 0.03, MT)
            else:
                box(bm, sx * hx, sy * hy, 0, 0.07, 0.07, 2.2, MT)
    # tetto: due falde, gronda 2,2 m, colmo 2,9 m, balza (frangia) che scende a 2,0 m
    ro = bmesh.new()
    prism_roof(ro, L + 0.3, W + 0.3, 2.2, 2.9, 0.2, MT)
    ro.faces.ensure_lookup_table()
    for f in ro.faces:
        f.material_index = MT
    tmp = bpy.data.meshes.new("_t")
    ro.to_mesh(tmp)
    ro.free()
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    if rich:  # colmo rilevato e fascia sotto la gronda
        box(bm, 0, 0, 2.86, L + 0.34, 0.10, 0.07, MT)
    # bancone lato -Y (lungo) e lato -X (corto): corpo a cassette sovrapposte + piano
    d = 0.55
    yb = -hy + d / 2 + 0.02
    xb = -hx + d / 2 + 0.02
    segs = [(-hx + 0.25, hx - 0.25, yb, "L"), ]
    # corpo lato lungo
    box(bm, 0, yb, 0, 2 * hx - 0.4, d, 1.0, ML)
    box(bm, 0, yb, 1.0, 2 * hx - 0.3, d + 0.08, 0.06, ML)
    produce(bm, -hx + 0.25, hx - 0.25, yb, 1.06, ML, rich)
    # corpo lato corto (-X), dal bancone lungo verso +Y
    ly = W - 2 * d - 0.5
    box(bm, xb, yb + d / 2 + 0.25 + ly / 2 - 0.1, 0, d, ly, 1.0, ML)
    box(bm, xb, yb + d / 2 + 0.25 + ly / 2 - 0.1, 1.0, d + 0.08, ly + 0.1, 0.06, ML)
    if rich:
        # liste di legno sulla fronte del bancone (cassette): 3 fasce rilevate
        for k in range(3):
            box(bm, 0, yb - d / 2 - 0.01, 0.12 + k * 0.30, 2 * hx - 0.45, 0.02, 0.05, ML)
        # banchetto retro (cassetta pieghevole dietro)
        box(bm, hx - 0.55, hy - 0.3, 0, 0.9, 0.4, 0.5, ML)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    assign_uv(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    for m in (bpy.data.materials["M_Molo_TendaRighe"], bpy.data.materials["M_Morin_Imbarco_Legno"]):
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    return ob, (hx, hy, d, yb, xb, ly)


def _purge(prefix):
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]:
        bpy.data.objects.remove(o)
    for m in [m for m in bpy.data.meshes if m.name.startswith(prefix) and m.users == 0]:
        bpy.data.meshes.remove(m)


def ucx(name, idx, cx, cy, z0, sx, sy, sz, coll):
    bm = bmesh.new()
    box(bm, cx, cy, z0, sx, sy, sz, 0)
    me = bpy.data.meshes.new(f"UCX_{name}_{idx:02d}")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    o.name = me.name
    o.display_type = "WIRE"
    coll.objects.link(o)
    return o


def ucx_roof(name, idx, L, W, coll):
    bm = bmesh.new()
    prism_roof(bm, L + 0.3, W + 0.3, 2.2, 2.9, 0.2, 0)
    me = bpy.data.meshes.new(f"UCX_{name}_{idx:02d}")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(me.name, me)
    o.name = me.name
    o.display_type = "WIRE"
    coll.objects.link(o)
    return o


def decimate(o, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = ratio
    m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    o.modifiers.remove(m)
    old = o.data
    o.data = me
    me.name = o.name
    bpy.data.meshes.remove(old)


def tris(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    t = sum(len(p.vertices) - 2 for p in me.polygons)
    o.evaluated_get(dg).to_mesh_clear()
    return t


def build_all():
    c = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    mat("M_Molo_TendaRighe", "molo", "T_Molo_TendaRighe")
    mat("M_Morin_Imbarco_Legno", "imbarco", "T_Morin_Imbarco_Legno")
    res = {}
    for name, L in (("SM_Garibaldi_Gazebo_Mercato", 3.0), ("SM_Garibaldi_Gazebo_Mercato_Lungo", 5.0)):
        for lod in (0, 1, 2):
            on = name if lod == 0 else f"{name}_LOD{lod}"
            old = bpy.data.objects.get(on)
            if old:
                bpy.data.objects.remove(old)
            for m in [m for m in bpy.data.meshes if m.name.startswith(on) and m.users == 0]:
                bpy.data.meshes.remove(m)
            ob, (hx, hy, d, yb, xb, ly) = build(name, L, rich=(lod < 2))
            ob.name = on
            ob.data.name = on
            c.objects.link(ob)
            if lod == 1:
                decimate(ob, 0.5)
            if lod == 2:
                decimate(ob, 0.4)
        W = 3.0
        _purge(f"UCX_{name}_")
        i = 0
        for sx in (-1, 1):
            for sy in (-1, 1):
                ucx(name, i, sx * hx, sy * hy, 0, 0.08, 0.08, 2.2, c); i += 1
        ucx(name, i, 0, yb, 0, 2 * hx - 0.3, d + 0.08, 1.12, c); i += 1
        ucx(name, i, xb, yb + d / 2 + 0.25 + ly / 2 - 0.1, 0, d + 0.08, ly + 0.1, 1.12, c); i += 1
        ucx_roof(name, i, L, W, c)
        res[name] = [tris(bpy.data.objects[name]), tris(bpy.data.objects[name + "_LOD1"]), tris(bpy.data.objects[name + "_LOD2"])]
    return res


def export_all():
    sys.path.append(PROJ + "/blender/scripts")
    import morin_export
    preset = dict(morin_export.FBX_PRESET)
    out = []
    for name in ("SM_Garibaldi_Gazebo_Mercato", "SM_Garibaldi_Gazebo_Mercato_Lungo"):
        for lod in (0, 1, 2):
            on = name if lod == 0 else f"{name}_LOD{lod}"
            if True:  # niente texture incorporate: in UEFN si agganciano le MI esistenti
                morin_export.FBX_PRESET["embed_textures"] = False
                morin_export.FBX_PRESET["path_mode"] = "STRIP"
            else:
                morin_export.FBX_PRESET.update(preset)
            out.append(morin_export.export_fbx([bpy.data.objects[on]], f"{EXPDIR}/{on}.fbx", mode="asset",
                                               overwrite=True, include_ucx=(lod == 0), bake_rotation=(lod > 0), verbose=False))
    return out


if __name__ == "__main__" or True:
    r = build_all()
    print("TRIS", r)
