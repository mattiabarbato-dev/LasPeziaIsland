"""garibaldi_fontana.py — Fontana del Dialogo (Piazza Garibaldi), v2 2026-11-25.

Fonte: ref/piazza_garibaldi.md §5 (5.3-5.8, schizzo quotato), foto W1-W10 in ref/foto/piazza_garibaldi/.
Terna locale: origine al centro della fontana, Z = 0 pavimento della piazza, metri. Fessura della scultura lungo Y, vele a ±X.

Oggetti prodotti (collezione GARIBALDI_Fontana):
  SM_Garibaldi_Fontana        piattaforma (cordolo antracite + cubetti di marmo ad archi + chiusini + faretti), muro a lastre,
                              bordo-sedile a toro in 16 conci, faccia interna, anello beige, fondo della vasca, bocchette,
                              pannello bruno, basamento Ø 3,0, scultura cava a due vele (±6°, SC_ROT_USE; confermato dall'utente 2026-11-25), ugello del gorgogliatore
  SM_Garibaldi_Fontana_Acqua  specchio d'acqua (Z 0,70), velo sul basamento con bordo che trabocca, schiuma del gorgogliatore
                              (materiale traslucido: va composto in UEFN; nessuna collisione)
  SM_Garibaldi_Griglia        caditoia in ghisa 0,8 x 0,2 al piede del gradino, lato SO (asset a parte, pivot proprio)
  + _LOD1 / _LOD2 e UCX_SM_Garibaldi_Fontana_NN (convessi)

    import garibaldi_fontana as gfo; importlib.reload(gfo)
    gfo.build_all()
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

COLL = "GARIBALDI_Fontana"

# ------------------------------------------------------------------ misure (scheda §5.8) ------------------------------------------
R_PLAT = 6.425          # filo esterno del cordolo [V OSM]
R_CORD_IN = 6.15        # cordolo antracite pedata 0,275
Z_PLAT = 0.16           # gradino [F]
R_MURO = 4.83           # faccia del muro a lastre
R_TORO = 4.90           # massimo aggetto del toro
Z_MURO_TOP = 0.64       # fondo del toro
Z_SEDUTA = 0.94         # piano di seduta [F]
R_SEDUTA_IN = 4.25      # spigolo interno del piano di seduta
R_ANELLO_OUT, R_ANELLO_IN = 4.05, 3.95
Z_ANELLO = 0.745
Z_ACQUA = 0.70
Z_FONDO = 0.35          # [S]
R_DISCO = 1.50
Z_DISCO = 0.72
N_CONCI = 16
N_LASTRE = 120

# scultura
SC_H = 2.50             # altezza sul basamento
SC_RMAX = 1.225         # raggio massimo (lungo Y)
SC_HMAX = 0.85          # quota del massimo sul basamento
SC_SX = 0.90            # scala X (2,20 in X)
SC_SHELL = 0.30
SC_ROT = 12.5           # gradi, ogni meta'
SC_PIVOT = 0.65         # perno sul basamento


def _coll(name=COLL):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


class MB:
    """Mesh builder con materiali per nome e UV."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []

    def mi(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)

    def face(self, pts, uvs, mat):
        vs = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self.mi(mat)
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv].uv = uv
        return f

    def finish(self, name, coll, smooth=None):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        o = bpy.data.objects.get(name)
        if o is None:
            o = bpy.data.objects.new(name, bpy.data.meshes.new(name))
        if coll not in o.users_collection:
            coll.objects.link(o)
        me = o.data
        me.materials.clear()
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            mat = bpy.data.materials.get(m) or bpy.data.materials.new(m)
            me.materials.append(mat)
        if smooth is not None:
            _smooth_by_angle(me, smooth)
        me.update()
        o.location = (0, 0, 0)
        o.rotation_euler = (0, 0, 0)
        o.scale = (1, 1, 1)
        return o


def _smooth_by_angle(me, deg):
    """Smooth sulle facce + bordi sharp oltre l'angolo (equivale a 'shade auto smooth', esportato con le normali)."""
    for p in me.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(me)
    lim = math.radians(deg)
    for e in bm.edges:
        if len(e.link_faces) == 2:
            a, b = e.link_faces
            if a.normal.angle(b.normal, 0) > lim or a.material_index != b.material_index:
                e.smooth = False
        else:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()


# ------------------------------------------------------------------ superfici di rivoluzione ------------------------------------
def lathe(B, prof, angles, mats, uv_mode="arc", zoff=0.0, tile=2.0, vtile=None, groove=None):
    """prof: [(r, z), ...] dal basso/esterno; angles: lista di angoli (rad, aperta: l'ultimo = primo + 2pi);
    mats: materiale per ogni segmento del profilo (len(prof)-1).
    UV: u = lunghezza d'arco al raggio medio / tile, v = ascissa curvilinea del profilo / (vtile or tile).
    groove: funzione(angolo) -> rientro radiale (per i giunti dei conci)."""
    vt = vtile or tile
    s = [0.0]
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        s.append(s[-1] + math.hypot(r1 - r0, z1 - z0))
    rows = []
    for a in angles:
        g = groove(a) if groove else 0.0
        rows.append([((r - g) * math.cos(a), (r - g) * math.sin(a), z + zoff) for r, z in prof])
    for j in range(len(prof) - 1):
        rm = (prof[j][0] + prof[j + 1][0]) / 2
        for i in range(len(angles) - 1):
            a0, a1 = angles[i], angles[i + 1]
            p = [rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]]
            u0, u1 = a0 * rm / tile, a1 * rm / tile
            uv = [(u0, s[j] / vt), (u1, s[j] / vt), (u1, s[j + 1] / vt), (u0, s[j + 1] / vt)]
            if prof[j][0] < 1e-6:
                p, uv = [p[0], p[2], p[3]], [uv[0], uv[2], uv[3]]
            elif prof[j + 1][0] < 1e-6:
                p, uv = p[:3], uv[:3]
            B.face(p, uv, mats[j])


def angles_n(n, extra=()):
    a = sorted(set([2 * math.pi * k / n for k in range(n)] + [x % (2 * math.pi) for x in extra]))
    return a + [a[0] + 2 * math.pi]


def disc(B, r_in, r_out, z, angles, mat, tile=2.0, planar=True):
    """Anello piano (o disco se r_in = 0) con UV planari mondo."""
    for i in range(len(angles) - 1):
        a0, a1 = angles[i], angles[i + 1]
        po = [(r_out * math.cos(a0), r_out * math.sin(a0)), (r_out * math.cos(a1), r_out * math.sin(a1))]
        if r_in < 1e-6:
            pts = [(0, 0, z), (po[0][0], po[0][1], z), (po[1][0], po[1][1], z)]
        else:
            pi_ = [(r_in * math.cos(a0), r_in * math.sin(a0)), (r_in * math.cos(a1), r_in * math.sin(a1))]
            pts = [(pi_[0][0], pi_[0][1], z), (po[0][0], po[0][1], z), (po[1][0], po[1][1], z), (pi_[1][0], pi_[1][1], z)]
        B.face(pts, [(p[0] / tile, p[1] / tile) for p in pts], mat)


# ------------------------------------------------------------------ scultura ------------------------------------------------------
def egg_r(h, R=SC_RMAX, hm=SC_HMAX, ht=SC_H, hb=-0.20):
    if h <= hm:
        t = (hm - h) / (hm - hb)
        return R * math.sqrt(max(0.0, 1 - t * t))
    t = (h - hm) / (ht - hm)
    return R * max(0.0, (1 - t ** 2.0)) ** 0.62


def egg_profile(n=40, R=SC_RMAX, hm=SC_HMAX, ht=SC_H, hb=-0.20):
    hs = []
    for k in range(n + 1):
        # piu' densita' vicino alla punta e al fondo
        t = k / n
        hs.append(hb + (ht - hb) * (0.5 - 0.5 * math.cos(math.pi * t)))
    return [(egg_r(h, R, hm, ht, hb), h) for h in hs]


def _offset_profile(prof, d):
    """Offset verso l'interno del profilo (r, z) di d (normale 2D), per la cavita'."""
    out = []
    n = len(prof)
    for i in range(n):
        r, z = prof[i]
        a = prof[max(0, i - 1)]
        b = prof[min(n - 1, i + 1)]
        tr, tz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tr, tz) or 1
        nr, nz = tz / L, -tr / L          # normale esterna (profilo dal basso verso l'alto, r a destra)
        out.append((r - nr * d, z - nz * d))
    out = [(max(0.0, r), z) for r, z in out]
    # chiude agli estremi sull'asse
    lo = [p for p in out if p[0] > 0.02]
    return [(0.0, lo[0][1] + 0.02)] + lo + [(0.0, lo[-1][1] - 0.02)]


def _mesh_obj(name, bm, coll):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def _solid_lathe(name, prof, n, coll, sx=1.0, z0=0.0):
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r < 1e-6:
            rings.append([bm.verts.new((0, 0, z + z0))])
        else:
            rings.append([bm.verts.new((sx * r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z + z0))
                          for k in range(n)])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(n):
            k1 = (k + 1) % n
            if len(b) == 1:
                bm.faces.new((a[k], a[k1], b[0]))
            elif len(a) == 1:
                bm.faces.new((a[0], b[k1], b[k]))
            else:
                bm.faces.new((a[k], a[k1], b[k1], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _mesh_obj(name, bm, coll)


def _box_obj(name, x0, x1, y0, y1, z0, z1, coll, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    if mat is not None:
        bmesh.ops.transform(bm, matrix=mat, verts=bm.verts)
    return _mesh_obj(name, bm, coll)


def _prism_y(name, poly_xz, y0, y1, coll):
    """Prisma lungo Y dal poligono (x, z) (antiorario visto da -Y)."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in poly_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in poly_xz]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    n = len(poly_xz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _mesh_obj(name, bm, coll)


def _bool(target, cutter, op):
    m = target.modifiers.new("b", "BOOLEAN")
    m.operation = op
    m.object = cutter
    m.solver = "EXACT"
    dg = bpy.context.evaluated_depsgraph_get()
    ev = target.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    target.modifiers.clear()
    old = target.data
    target.data = me
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(cutter)


def _kill(o):
    me = o.data
    bpy.data.objects.remove(o)
    if me and me.users == 0:
        bpy.data.meshes.remove(me)


def heart_poly(width=0.42, h_tip=0.90, h_top=2.05, n=40):
    """Contorno a cuore (x, h sul basamento), larghezza totale 'width', punta a h_tip, lobi a h_top. Antiorario."""
    pts = []
    for k in range(n):
        t = 2 * math.pi * k / n
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x, z))
    zmin = min(p[1] for p in pts)
    zmax = max(p[1] for p in pts)
    sx = width / 32.0
    sz = (h_top - h_tip) / (zmax - zmin)
    out = [(x * sx, h_tip + (z - zmin) * sz) for x, z in pts]
    # antiorario nel piano (x, z)
    a = sum(out[i][0] * out[(i + 1) % n][1] - out[(i + 1) % n][0] * out[i][1] for i in range(n))
    return out if a > 0 else out[::-1]


def build_scultura(n_out=64, n_in=48, rings=40, coll=None, name="_TMP_Scultura", rot=None, heart_w=0.42):
    """Ovoide cavo tagliato a X = 0, meta' ruotate ±rot attorno a Y sul perno, unite; base piana e apertura a Λ.
    Il cuore (§5.6 punto 4) e' un ritaglio passante lungo Y sul bordo interno delle due meta' (mezzo cuore ciascuna).
    Restituisce un oggetto (coordinate locali con basamento a Z_DISCO)."""
    coll = coll or _coll()
    rot = SC_ROT if rot is None else rot
    z0 = Z_DISCO
    prof = egg_profile(rings)
    inner = _offset_profile(prof, SC_SHELL)
    halves = []
    for side in (1, -1):
        o = _solid_lathe(f"{name}_{side}", prof, n_out, coll, sx=SC_SX, z0=z0)
        cav = _solid_lathe(f"{name}_cav{side}", inner, n_in, coll, sx=(SC_SX * SC_RMAX - SC_SHELL) / (SC_RMAX - SC_SHELL), z0=z0)
        _bool(o, cav, "DIFFERENCE")
        # tieni solo il lato 'side'
        cut = _box_obj("_cut", -3 if side > 0 else 0, 0 if side > 0 else 3, -3, 3, -1, 5, coll)
        _bool(o, cut, "DIFFERENCE")
        if heart_w > 0:
            hp = [(x, z + z0) for x, z in heart_poly(heart_w)]
            _bool(o, _prism_y("_cuore", hp, -3, 3, coll), "DIFFERENCE")
        # rotazione attorno all'asse Y passante per il perno: la punta della meta' +X va verso +X
        piv = Vector((0, 0, z0 + SC_PIVOT))
        R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(rot * side), 4, "Y") @ Matrix.Translation(-piv)
        o.data.transform(R)
        halves.append(o)
    a, b = halves
    _bool(a, b, "UNION")
    # base piana sul basamento
    _bool(a, _box_obj("_base", -3, 3, -3, 3, z0 - 2, z0, coll), "DIFFERENCE")
    # apertura a Λ alla base (larga 0,7, alta 0,6) lungo Y
    lam = [(-0.35, z0 - 0.05), (0.35, z0 - 0.05), (0.0, z0 + 0.60)]
    _bool(a, _prism_y("_lam", lam, -3, 3, coll), "DIFFERENCE")
    a.name = name
    return a


def _uv_box(me, tile=2.0, mat_index=None):
    """UV a proiezione di box (asse dominante della normale), metri / tile."""
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        if mat_index is not None and f.material_index != mat_index:
            continue
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            c = lp.vert.co
            if ax == 0:
                lp[uv].uv = (c.y / tile, c.z / tile)
            elif ax == 1:
                lp[uv].uv = (c.x / tile, c.z / tile)
            else:
                lp[uv].uv = (c.x / tile, c.y / tile)
    bm.to_mesh(me)
    bm.free()


# ------------------------------------------------------------------ atlante dettagli della fontana (T_Garibaldi_FontanaDettagli) ---
# regioni (u0, v0, u1, v1) in 0..1
AT = {
    "FONDO": (0.0, 0.0, 0.5, 0.5),          # fondo della vasca (disco planare)
    "PANNELLO": (0.5, 0.0, 1.0, 0.25),      # pannello bruno-ruggine 1,35 x 0,48
    "GRIGLIA": (0.5, 0.25, 0.75, 0.5),      # caditoia in ghisa 0,8 x 0,2 (fessure trasversali)
    "FARETTO": (0.75, 0.25, 1.0, 0.5),      # faretto tondo: anello inox + vetro verdastro
    "ACCIAIO": (0.0, 0.5, 0.25, 0.75),      # telaio dei chiusini
    "UGELLO": (0.25, 0.5, 0.5, 0.75),       # ugello scuro
    "BOCCHETTA": (0.5, 0.5, 0.75, 0.75),    # bocchetta di ricircolo
    "VETRO": (0.75, 0.5, 1.0, 0.75),        # vetro (pieno)
    "TRAV": (0.0, 0.94, 1.0, 1.0),          # anello beige: striscia su tutta la circonferenza
    "FILA": (0.0, 0.875, 1.0, 0.935),       # fila di cubetti lungo il muro e lungo il cordolo
}
M_MARMO = "M_Garibaldi_Marmo"
M_SCULT = "M_Garibaldi_MarmoScultura"     # v3: avorio-beige caldo
M_LASTRE = "M_Garibaldi_MarmoLastre"
M_CUBM = "M_Garibaldi_CubettiMarmo"
M_SCURA = "M_Garibaldi_PietraScura"
M_DET = "M_Garibaldi_FontanaDettagli"
M_ACQUA = "M_Garibaldi_Acqua"
M_SCHIUMA = "M_Garibaldi_Schiuma"
SC_ROT_USE = 6.0     # rotazione effettiva delle meta' (docs/decisioni.md 2026-11-25: con ±12,5° la V in cima e' 0,80 m, W8/W10 ~0,4 m)
HEART_W = 0.55


def at_uv(reg, fu, fv, inset=0.004):
    u0, v0, u1, v1 = AT[reg]
    return (u0 + inset + (u1 - u0 - 2 * inset) * fu, v0 + inset + (v1 - v0 - 2 * inset) * fv)


def lathe_strip(B, prof, angles, mat, reg, uscale=1.0):
    """Superficie di rivoluzione con UV su una striscia dell'atlante: u = angolo / 2pi (x uscale), v = ascissa del profilo."""
    s = [0.0]
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        s.append(s[-1] + math.hypot(r1 - r0, z1 - z0))
    for j in range(len(prof) - 1):
        for i in range(len(angles) - 1):
            a0, a1 = angles[i], angles[i + 1]
            (r0, z0), (r1, z1) = prof[j], prof[j + 1]
            p = [(r0 * math.cos(a0), r0 * math.sin(a0), z0), (r0 * math.cos(a1), r0 * math.sin(a1), z0),
                 (r1 * math.cos(a1), r1 * math.sin(a1), z1), (r1 * math.cos(a0), r1 * math.sin(a0), z1)]
            fu0, fu1 = (a0 / (2 * math.pi) * uscale) % 1.0, None
            fu1 = fu0 + (a1 - a0) / (2 * math.pi) * uscale
            fv0, fv1 = s[j] / s[-1], s[j + 1] / s[-1]
            if r0 < 1e-6:
                p = [p[0], p[2], p[3]]
                uvs = [at_uv(reg, fu0, fv0, 0), at_uv(reg, fu1, fv1, 0), at_uv(reg, fu0, fv1, 0)]
            elif r1 < 1e-6:
                p = p[:3]
                uvs = [at_uv(reg, fu0, fv0, 0), at_uv(reg, fu1, fv0, 0), at_uv(reg, fu1, fv1, 0)]
            else:
                uvs = [at_uv(reg, fu0, fv0, 0), at_uv(reg, fu1, fv0, 0), at_uv(reg, fu1, fv1, 0), at_uv(reg, fu0, fv1, 0)]
            B.face(p, uvs, mat)


def _rect_on_floor(B, cx, cy, ang, w, h, z, mat, reg):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for fu, fv in ((0, 0), (1, 0), (1, 1), (0, 1)):
        lx, ly = (fu - 0.5) * w, (fv - 0.5) * h
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z))
    B.face(pts, [at_uv(reg, fu, fv) for fu, fv in ((0, 0), (1, 0), (1, 1), (0, 1))], mat)


def _frame_on_floor(B, cx, cy, ang, w, t, z, mat, reg):
    """Telaio quadrato w x w con bordo t (4 listelli piani)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z)
    h = w / 2
    for (x0, y0, x1, y1) in ((-h, -h, h, -h + t), (-h, h - t, h, h), (-h, -h + t, -h + t, h - t), (h - t, -h + t, h, h - t)):
        q = [P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)]
        B.face(q, [at_uv(reg, *f) for f in ((0, 0), (1, 0), (1, 1), (0, 1))], mat)


def _faretto(B, cx, cy, z, nseg):
    """Faretto incassato Ø 0,25: anello inox e vetro, piano a +3 mm (UV sul disegno tondo dell'atlante)."""
    ang = [2 * math.pi * k / nseg for k in range(nseg)]

    def fuv(px, py):
        return at_uv("FARETTO", 0.5 + (px - cx) / 0.26, 0.5 + (py - cy) / 0.26)
    for i in range(nseg):
        a0, a1 = ang[i], ang[(i + 1) % nseg]
        t = [(cx, cy, z), (cx + 0.125 * math.cos(a0), cy + 0.125 * math.sin(a0), z), (cx + 0.125 * math.cos(a1), cy + 0.125 * math.sin(a1), z)]
        B.face(t, [fuv(p[0], p[1]) for p in t], M_DET)


def build_fontana(lod=0, coll=None):
    """Tutto tranne l'acqua: un unico oggetto SM_Garibaldi_Fontana(_LODn)."""
    coll = coll or _coll()
    B = MB()
    nA = {0: 128, 1: 96, 2: 32}[lod]
    nM = {0: N_LASTRE, 1: 60, 2: 24}[lod]
    angs = angles_n(nA)
    # --- cordolo antracite (pedata + alzata) con smusso di 1,5 cm
    prof_c = [(R_PLAT + 0.004, -0.03), (R_PLAT, Z_PLAT - 0.015), (R_PLAT - 0.015, Z_PLAT), (R_CORD_IN, Z_PLAT)]
    lathe(B, prof_c, angs, [M_SCURA] * 3, tile=1.0)
    # --- piattaforma a cubetti di marmo (UV planari 2 m) + una fila di cubetti al piede del muro e una lungo il cordolo [F W4, W6]
    rf = 0.10
    disc(B, R_MURO + rf, R_CORD_IN - rf, Z_PLAT, angs, M_CUBM, tile=2.0)
    lathe_strip(B, [(R_MURO, Z_PLAT), (R_MURO + rf, Z_PLAT)], angs, M_DET, "FILA", uscale=1.0)
    lathe_strip(B, [(R_CORD_IN - rf, Z_PLAT), (R_CORD_IN, Z_PLAT)], angs, M_DET, "FILA", uscale=1.0)
    # --- chiusini 0,6 x 0,6 (lato SE = -Y) e faretti a pavimento (4, ogni 90°) [F W6; numero S]
    if lod < 2:
        for th in (-72.0, -106.0):
            a = math.radians(th)
            _frame_on_floor(B, 5.55 * math.cos(a), 5.55 * math.sin(a), a, 0.60, 0.035, Z_PLAT + 0.003, M_DET, "ACCIAIO")
        for th in (45.0, 135.0, -45.0, -135.0):
            a = math.radians(th)
            _faretto(B, 5.25 * math.cos(a), 5.25 * math.sin(a), Z_PLAT + 0.003, 16 if lod == 0 else 10)
    # --- caditoia in ghisa al piede del gradino, lato SO (~(-6,7; 0)), lato lungo tangente (lungo Y) [F W4, W5, W9]
    _rect_on_floor(B, -6.72, 0.0, math.pi / 2, 0.80, 0.20, 0.004, M_DET, "GRIGLIA")
    # --- muro a lastre verticali (una faccia piana per lastra da ~0,25 m)
    angm = angles_n(nM)
    lathe(B, [(R_MURO, Z_PLAT - 0.01), (R_MURO, Z_MURO_TOP)], angm, [M_LASTRE], tile=4.0, vtile=0.5)
    # pannello bruno-ruggine (~1,35 x 0,48) lato SO-O, a (-4,8; 0) [F W4, W9; posizione S]
    half = 0.675 / R_MURO
    k0 = int(round((math.pi - half) / (2 * math.pi) * nM))
    k1 = int(round((math.pi + half) / (2 * math.pi) * nM))
    rp = R_MURO + 0.006
    for k in range(k0, k1):
        a0, a1 = 2 * math.pi * k / nM, 2 * math.pi * (k + 1) / nM
        fu0, fu1 = (k - k0) / (k1 - k0), (k + 1 - k0) / (k1 - k0)
        q = [(rp * math.cos(a0), rp * math.sin(a0), Z_PLAT + 0.02), (rp * math.cos(a1), rp * math.sin(a1), Z_PLAT + 0.02),
             (rp * math.cos(a1), rp * math.sin(a1), Z_MURO_TOP - 0.02), (rp * math.cos(a0), rp * math.sin(a0), Z_MURO_TOP - 0.02)]
        B.face(q, [at_uv("PANNELLO", fu0, 0), at_uv("PANNELLO", fu1, 0), at_uv("PANNELLO", fu1, 1), at_uv("PANNELLO", fu0, 1)], M_DET)
    # --- bordo-sedile: toro r 0,15 (aggetto 0,07), piano di seduta Z 0,94 largo ~0,60, spigolo interno r 0,05, faccia interna inclinata
    na = {0: 7, 1: 5, 2: 3}[lod]
    tor = [(4.75 + 0.15 * math.cos(math.radians(a)), 0.79 + 0.15 * math.sin(math.radians(a)))
           for a in [-62 + (152 * i / (na - 1)) for i in range(na)]]
    prof_b = [(R_MURO, Z_MURO_TOP)] + tor + [(4.50, 0.937), (4.29, 0.932), (4.255, 0.925), (4.235, 0.905), (4.065, 0.745)]
    joints = [2 * math.pi * (k + 0.5) / N_CONCI for k in range(N_CONCI)]
    if lod == 0:
        d = 0.010 / 4.8
        angb = angles_n(nA, extra=[j + e for j in joints for e in (-d, 0.0, d)])
    else:
        angb = angs
    lathe(B, prof_b, angb, [M_MARMO] * (len(prof_b) - 1), tile=2.0)
    # --- anello beige a bauletto (a filo dell'acqua) e parete della vasca sotto l'acqua
    prof_a = [(4.065, 0.745), (4.05, 0.750), (4.02, 0.756), (3.985, 0.755), (3.96, 0.744), (R_ANELLO_IN, 0.725)]
    lathe_strip(B, prof_a, angs, M_DET, "TRAV")
    lathe(B, [(R_ANELLO_IN, 0.725), (R_ANELLO_IN, Z_FONDO)], angs, [M_MARMO], tile=2.0)
    # --- fondo della vasca (planare sull'atlante)
    for i in range(len(angs) - 1):
        a0, a1 = angs[i], angs[i + 1]
        for r0, r1 in ((0.0, R_DISCO), (R_DISCO, R_ANELLO_IN)):
            if r0 < 1e-6 and lod > 0:
                continue
            pts = [(r0 * math.cos(a0), r0 * math.sin(a0), Z_FONDO), (r1 * math.cos(a0), r1 * math.sin(a0), Z_FONDO),
                   (r1 * math.cos(a1), r1 * math.sin(a1), Z_FONDO), (r0 * math.cos(a1), r0 * math.sin(a1), Z_FONDO)]
            if r0 < 1e-6:
                pts = pts[:3]
            B.face(pts, [at_uv("FONDO", 0.5 + p[0] / 8.0, 0.5 + p[1] / 8.0) for p in pts], M_DET)
    if lod < 2:
        for th in (30.0, 210.0):
            a = math.radians(th)
            _rect_on_floor(B, 3.70 * math.cos(a), 3.70 * math.sin(a), a + math.pi / 2, 0.20, 0.10, Z_FONDO + 0.002, M_DET, "BOCCHETTA")
    # --- basamento Ø 3,0 con bordo arrotondato
    nb = {0: 64, 1: 40, 2: 24}[lod]
    angd = angles_n(nb)
    prof_d = [(R_DISCO, Z_FONDO), (R_DISCO, Z_DISCO - 0.04), (R_DISCO - 0.012, Z_DISCO - 0.012), (R_DISCO - 0.04, Z_DISCO)]
    lathe(B, prof_d, angd, [M_MARMO] * 3, tile=2.0)
    disc(B, 0.0, R_DISCO - 0.04, Z_DISCO, angd, M_MARMO, tile=2.0)
    # --- ugello del gorgogliatore (Ø 0,15) dentro l'apertura a Λ
    prof_u = [(0.075, Z_DISCO), (0.075, Z_DISCO + 0.05), (0.05, Z_DISCO + 0.05), (0.0, Z_DISCO + 0.04)]
    lathe_strip(B, prof_u, angles_n(12), M_DET, "UGELLO")
    name = "SM_Garibaldi_Fontana" + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        _grooves(o, joints)
    # --- scultura (booleane) unita al resto
    sc = build_scultura(n_out={0: 64, 1: 52, 2: 22}[lod], n_in={0: 48, 1: 40, 2: 14}[lod], rings={0: 40, 1: 34, 2: 12}[lod],
                        coll=coll, name="_TMP_Scultura", rot=SC_ROT_USE, heart_w=HEART_W)
    _uv_box(sc.data, tile=2.0)
    _join_into(o, sc, M_SCULT)
    _smooth_by_angle(o.data, 40)
    me = o.data
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    me.uv_layers[0].active = True
    me.uv_layers[0].active_render = True
    return o


def _grooves(o, joints):
    """Giunti dei 16 conci: i vertici del bordo esattamente sugli angoli dei giunti rientrano di 6 mm verso il centro del blocco."""
    me = o.data
    for v in me.vertices:
        c = v.co
        r = math.hypot(c.x, c.y)
        if not (4.2 < r < 4.95 and 0.65 < c.z < 0.95):
            continue
        a = math.atan2(c.y, c.x) % (2 * math.pi)
        for j in joints:
            if abs(((a - j + math.pi) % (2 * math.pi)) - math.pi) < 1e-5:
                dr, dz = 4.55 - r, 0.80 - c.z
                L = math.hypot(dr, dz) or 1
                nr = r + dr / L * 0.006
                v.co.x, v.co.y, v.co.z = nr * math.cos(a), nr * math.sin(a), c.z + dz / L * 0.006
                break
    me.update()


def _join_into(target, src, matname):
    """Unisce la mesh di src in target (materiale unico matname per src), poi elimina src."""
    mats = [m.name for m in target.data.materials]
    if matname not in mats:
        target.data.materials.append(bpy.data.materials.get(matname) or bpy.data.materials.new(matname))
        mats.append(matname)
    mi = mats.index(matname)
    # v3: il layer UV di src deve chiamarsi come quello di target ("UVMap"), altrimenti l'unione crea un secondo layer
    # ("Float2", attivo al render) e tutte le facce della fontana campionano il texel (0,0) (bug della v2: muro verde-grigio)
    tname = target.data.uv_layers[0].name if target.data.uv_layers else "UVMap"
    for i, l in enumerate(list(src.data.uv_layers)):
        if i == 0:
            l.name = tname
    while len(src.data.uv_layers) > 1:
        src.data.uv_layers.remove(src.data.uv_layers[-1])
    bm2 = bmesh.new()
    bm2.from_mesh(src.data)
    for f in bm2.faces:
        f.material_index = mi
    bm = bmesh.new()
    bm.from_mesh(target.data)
    tmp = bpy.data.meshes.new("_tmpj")
    bm2.to_mesh(tmp)
    bm2.free()
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    bm.to_mesh(target.data)
    bm.free()
    _kill(src)


def build_acqua(lod=0, coll=None):
    coll = coll or _coll()
    B = MB()
    n = {0: 96, 1: 48, 2: 24}[lod]
    angs = angles_n(n)
    disc(B, R_DISCO + 0.02, R_ANELLO_IN + 0.012, Z_ACQUA, angs, M_ACQUA, tile=2.0)
    # velo d'acqua sul basamento e bordo che trabocca [F W3, W10]
    disc(B, 0.0, R_DISCO + 0.008, Z_DISCO + 0.008, angs, M_ACQUA, tile=2.0)
    lathe(B, [(R_DISCO + 0.008, Z_DISCO + 0.008), (R_DISCO + 0.016, Z_DISCO - 0.004), (R_DISCO + 0.02, Z_ACQUA)],
          angs, [M_ACQUA] * 2, tile=2.0)
    # schiuma del gorgogliatore: cupola mossa alta 0,35 dentro l'apertura a Λ [F W8, W10]
    if lod < 2:
        prof = [(0.17, Z_DISCO + 0.008), (0.16, Z_DISCO + 0.08), (0.12, Z_DISCO + 0.20), (0.06, Z_DISCO + 0.30), (0.0, Z_DISCO + 0.35)]
        angf = angles_n(12 if lod == 0 else 8)

        def lump(a):
            return 0.02 * math.sin(3 * a) + 0.015 * math.sin(5 * a + 1)
        lathe(B, prof, angf, [M_SCHIUMA] * 4, tile=0.5, groove=lump)
    name = "SM_Garibaldi_Fontana_Acqua" + ("" if lod == 0 else f"_LOD{lod}")
    return B.finish(name, coll, smooth=60)


def build_ucx(coll=None):
    """Collisioni convesse di SM_Garibaldi_Fontana: piattaforma, fondo vasca, 16 settori di muro + bordo (ci si siede e ci si sale),
    basamento, inviluppo di ciascuna meta' della scultura (non si entra nel cuore ne' nella cavita')."""
    coll = coll or _coll()
    name = "SM_Garibaldi_Fontana"
    for o in list(bpy.data.objects):
        if o.name.startswith(f"UCX_{name}_"):
            _kill(o)
    hulls = []

    def cyl(r, z0, z1, n=24):
        return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n) for z in (z0, z1)]
    hulls.append(cyl(R_PLAT, -0.05, Z_PLAT))
    hulls.append(cyl(R_ANELLO_IN, Z_PLAT, Z_FONDO))
    for k in range(N_CONCI):
        a0, a1 = 2 * math.pi * k / N_CONCI, 2 * math.pi * (k + 1) / N_CONCI
        pts = []
        for a in (a0, (a0 + a1) / 2, a1):
            for r in (R_SEDUTA_IN - 0.05, R_TORO):
                for z in (Z_PLAT, Z_SEDUTA):
                    pts.append((r * math.cos(a), r * math.sin(a), z))
        hulls.append(pts)
    hulls.append(cyl(R_DISCO, Z_FONDO, Z_DISCO, 16))
    prof = egg_profile(16)
    for side in (1, -1):
        piv = Vector((0, 0, Z_DISCO + SC_PIVOT))
        R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(SC_ROT_USE * side), 4, "Y") @ Matrix.Translation(-piv)
        pts = []
        for r, h in prof:
            for k in range(13):
                a = -math.pi / 2 + math.pi * k / 12
                p = R @ Vector((side * SC_SX * r * math.cos(a), r * math.sin(a), h + Z_DISCO))
                pts.append((p.x, p.y, max(p.z, Z_DISCO)))
        hulls.append(pts)
    out = []
    for i, pts in enumerate(hulls):
        bm = bmesh.new()
        for p in pts:
            bm.verts.new(p)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bmesh.ops.convex_hull(bm, input=bm.verts)
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
        o = _mesh_obj(f"UCX_{name}_{i:02d}", bm, coll)
        o.display_type = "WIRE"
        o.hide_render = True
        out.append(o.name)
    return out


def build_all():
    coll = _coll()
    for o in list(bpy.data.objects):
        if o.name.startswith(("_TMP", "_cut", "_cav", "_cuore", "_lam", "_base")):
            _kill(o)
    res = {}
    for lod in (0, 1, 2):
        for f in (build_fontana, build_acqua):
            o = f(lod, coll)
            o.data.calc_loop_triangles()
            res[o.name] = len(o.data.loop_triangles)
    res["UCX"] = len(build_ucx(coll))
    return res
