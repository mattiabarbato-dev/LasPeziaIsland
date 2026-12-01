"""sfide_mesh.py - mesh delle Sfide: SM_Sfide_Anello (boa per la Regata) e SM_Sfide_Ancora (collezionabile).

Uso (background):  blender -b --factory-startup --python blender/scripts/sfide_mesh.py
Crea blender/sfide.blend e esporta in exports/sfide/ (LOD0 + LOD1 + LOD2 per mesh) con morin_export.
Anello: torus interno 4 m (R 2.25 m, r 0.25 m), pivot al centro a livello acqua, UCX a 12 box solo sul tubo (foro libero).
Ancora: ~0,8 m, pivot alla base, oro, senza collisione.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = r"C:/Users/matti/Documents/LaSpeziaFortnite/LaSpezia-Fortnite"
EXP = ROOT + "/exports/sfide"
sys.path.append(ROOT + "/blender/scripts")
import morin_export

# ---------- scena pulita, unita metriche ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 1.0


def mat_principled(name, color, metallic, rough, tex=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if tex is not None:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = tex
        t.interpolation = "Closest"
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = color
    return m


# ---------- texture anello: 128x8, 16 bande alternate rosso/bianco lungo il tubo ----------
os.makedirs(ROOT + "/blender/tex", exist_ok=True)
img = bpy.data.images.new("T_Sfide_Anello", 128, 8, alpha=False)
red, white = (0.62, 0.03, 0.03, 1.0), (0.85, 0.85, 0.82, 1.0)
px = []
for y in range(8):
    for x in range(128):
        px += red if (x // 8) % 2 == 0 else white
img.pixels = px
img.filepath_raw = ROOT + "/blender/tex/T_Sfide_Anello.png"
img.file_format = "PNG"
img.save()

M_ANELLO = mat_principled("M_Sfide_Anello", None, 0.0, 0.55, tex=img)
M_ORO = mat_principled("M_Sfide_Ancora", (1.0, 0.70, 0.18, 1.0), 1.0, 0.28)

R_MAJ, R_MIN, Z_RING = 2.25, 0.25, 0.08


def make_anello(name, major, minor):
    bpy.ops.mesh.primitive_torus_add(major_segments=major, minor_segments=minor, major_radius=R_MAJ,
                                     minor_radius=R_MIN, location=(0, 0, Z_RING), generate_uvs=True)
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    o.data.materials.append(M_ANELLO)
    bpy.ops.object.shade_smooth()
    return o


def make_ucx_anello(parent_name):
    n = 12
    out = []
    ln = 2 * R_MAJ * math.tan(math.pi / n) + 0.12
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.active_object
        o.name = f"UCX_{parent_name}_{i:02d}"
        o.dimensions = (2 * R_MIN, ln, 2 * R_MIN)  # X radiale, Y tangente
        ap = R_MAJ * math.cos(math.pi / n)  # apotema del poligono sul centro del tubo
        o.location = (ap * math.cos(a), ap * math.sin(a), Z_RING)
        o.rotation_euler = (0, 0, a)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.display_type = "WIRE"
        out.append(o)
    return out


def make_ancora(name, sides_bevel, arc_pts, ring_seg, ring_minor):
    """Ancora in piano XZ (stock lungo Y), base a z=0, ~0,8 m."""
    zc = 0.30  # centro arco
    rad = 0.22
    zshift = -(zc - rad - 0.04)  # porta il fondo del tubo a z=0
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.04
    cu.bevel_resolution = sides_bevel
    cu.use_fill_caps = True
    cu.resolution_u = 1

    def spline(points):
        s = cu.splines.new("POLY")
        s.points.add(len(points) - 1)
        for p, c in zip(s.points, points):
            p.co = (c[0], c[1], c[2] + zshift, 1.0)

    # fusto
    spline([(0, 0, zc - rad), (0, 0, 0.69)])
    # braccia ad arco (semicerchio inferiore)
    arc = []
    for i in range(arc_pts + 1):
        t = math.pi + math.pi * i / arc_pts
        arc.append((rad * math.cos(t), 0, zc + rad * math.sin(t)))
    spline(arc)
    # ceppo (stock) perpendicolare
    cu.splines.new("POLY")
    cu.splines.remove(cu.splines[-1])
    spline([(0, -0.17, 0.57), (0, 0.17, 0.57)])
    o = bpy.data.objects.new(name + "_c", cu)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    body = bpy.context.active_object

    parts = [body]
    # marre (cono) alle punte delle braccia
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=max(4, sides_bevel * 2 + 2), radius1=0.075, radius2=0.0, depth=0.13,
                                        location=(sx * rad, 0, zc + 0.05 + zshift))
        parts.append(bpy.context.active_object)
    # sfera ai capi del ceppo + anello in testa
    for sy in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=max(5, sides_bevel * 2 + 2), ring_count=max(3, sides_bevel + 2),
                                             radius=0.055, location=(0, sy * 0.17, 0.57 + zshift))
        parts.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_torus_add(major_segments=ring_seg, minor_segments=ring_minor, major_radius=0.055,
                                     minor_radius=0.02, location=(0, 0, 0.745 + zshift))
    t = bpy.context.active_object
    t.rotation_euler = (math.pi / 2, 0, 0)  # anello nel piano XZ
    parts.append(t)
    for p in bpy.context.selected_objects:
        p.select_set(False)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    o.data.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.location = (0, 0, 0)
    o.data.materials.clear()
    o.data.materials.append(M_ORO)
    bpy.ops.object.shade_smooth()
    return o


# LOD0/1/2
anello = [make_anello("SM_Sfide_Anello", 32, 16), make_anello("SM_Sfide_Anello_LOD1", 32, 8),
          make_anello("SM_Sfide_Anello_LOD2", 16, 5)]
make_ucx_anello("SM_Sfide_Anello")
ancora = [make_ancora("SM_Sfide_Ancora", 3, 14, 12, 6), make_ancora("SM_Sfide_Ancora_LOD1", 2, 7, 8, 4),
          make_ancora("SM_Sfide_Ancora_LOD2", 1, 3, 5, 3)]

# origine di ogni oggetto a (0,0,0): offset e rotazioni cotti nei vertici (pivot = livello acqua al centro / base)
for o in bpy.data.objects:
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/blender/sfide.blend")

os.makedirs(EXP, exist_ok=True)
preset = dict(morin_export.FBX_PRESET)
reps = []
try:
    for nm in ("SM_Sfide_Anello", "SM_Sfide_Ancora"):
        for lod in (0, 1, 2):
            on = nm if lod == 0 else f"{nm}_LOD{lod}"
            if lod:
                morin_export.FBX_PRESET["embed_textures"] = False
                morin_export.FBX_PRESET["path_mode"] = "STRIP"
            else:
                morin_export.FBX_PRESET.update(preset)
            reps.append(morin_export.export_fbx([bpy.data.objects[on]], f"{EXP}/{on}.fbx", mode="asset", overwrite=True,
                                                include_ucx=(lod == 0), bake_rotation=(lod > 0), verbose=False))
finally:
    morin_export.FBX_PRESET.clear()
    morin_export.FBX_PRESET.update(preset)
for r in reps:
    print("REPORT", {k: r[k] for k in r if k in ("file", "bytes", "tris", "bbox_m", "bbox_uu", "warnings", "triangles")} or r)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/blender/sfide.blend")
