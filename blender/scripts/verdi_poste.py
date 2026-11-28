"""verdi_poste.py — Palazzo delle Poste (Angiolo Mazzoni, 1933), pezzo unico SM_Verdi_Poste (tranche 1, 2026-11-28).

Scheda ref/piazza_verdi.md §6 (fatti [V it.wikipedia], sagoma [V OSM 205837082 + torre 205841815, quote NC5], facciata [F C10]).
Budget: <= 25k triangoli LOD0 (deroga ai 5k del fondale, log decisioni di PLAN.md). Terna locale, origine (0,0,0) della piazza.

Volumi (impronte OSM semplificate a rettangoli; gronde NC5 assolute, Z locale = quota - 2,00):
  corpo principale  X -27,5…11,0  Y 27,8…39,2   gronda Z 15,32  (facciata: 9 nicchie con arcata alta + finestra, zoccolo in travertino
                    fino a Z 12,2, fascia in mattoni con finestre, cornicione in travertino, coppi a falde basse) [F C10]
  ala O             X -30,0…-21,6 Y 39,1…57,0   gronda 15,32 (mattoni, fianco su Via del Torretto / Scalinata Fillia)
  ala E             X  14,7…29,9  Y 33,3…57,0   gronda 15,32 (mattoni; davanti la scalinata angolare verso Via dei Colli)
  corpo posteriore  X -21,6…14,7  Y 39,3…48,0   gronda 7,14 [V NC5]
  torre             X  10,9…17,8  Y 26,5…33,5   gronda 22,88 [V NC5]: travertino a conci, orologio 3 m (12 tacche, senza numeri),
                    feritoia verticale, 3 finestre ad arco per lato in cima, cornice aggettante e coronamento piatto [F C10]
Scalinate: gradinata frontale (10 alzate da 0,16 m, piano del portico a Z 1,60 [F C10, S]); scalinata angolare E a gradini verso
Via dei Colli (fino a Z 3,2 [S]) con parapetto a gradoni; gradoni in travertino a O verso la Scalinata Fillia [S, simmetrica §6.1].
Pennoni: due, h 18 m, su basi in travertino [F C10; posizione S].

    import verdi_poste as vp; importlib.reload(vp); vp.build_all()
"""
import math

import bpy
from mathutils import Matrix, Vector

import garibaldi_facciate as gf
import morin_pav_kit as pk
import verdi_dati as vd
import verdi_tex as vt

COLL = "VERDI_Poste"
NAME = "SM_Verdi_Poste"
TC = "M_Verdi_TravertinoConci"
MA = "M_Verdi_Mattoni"
AT = "M_Verdi_Poste"
TR = "M_Verdi_Travertino"
CO = "M_Verdi_Coppi"
TILES = {TC: 4.0, MA: 2.0, TR: 2.0, CO: 4.0}
PI = math.pi

Z_GR = vd.gronda_z("H")            # 15,32
Z_TORRE = vd.gronda_z("H_torre")   # 22,88
Z_RETRO = vd.gronda_z("H_retro")   # 7,14
Z_PORT = 1.60                      # piano del portico [S]
Y_F = vd.Y_POSTE                   # 27,8 filo della facciata


def aatl(reg, fu, fv, inset=0.004):
    u0, v0, u1, v1 = reg
    return ((u0 + inset + (u1 - u0 - 2 * inset) * fu) / 8.0, (v0 + inset + (v1 - v0 - 2 * inset) * fv) / 8.0)


def sw(name, n=4):
    reg = vt.P_SWATCH[name]
    cu, cv = (reg[0] + reg[2]) / 2 / 8.0, (reg[1] + reg[3]) / 2 / 8.0
    o = 0.03 / 8.0
    return [(cu - o, cv - o), (cu + o, cv - o), (cu + o, cv + o), (cu - o, cv + o)][:n] + [(cu, cv)] * max(0, n - 4)


class W:
    """Piano di parete: origine a, direzione t (orizzontale), normale esterna n = (t.y, -t.x)."""

    def __init__(self, p0, p1, d=0.0):
        a, b = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
        self.t = (b - a).normalized()
        self.n = Vector((self.t.y, -self.t.x, 0))
        self.a = a + self.n * d
        self.L = (b - a).length
        self.s_off = p0[0] + p0[1]

    def P(self, s, z, d=0.0):
        return self.a + self.t * s + self.n * d + Vector((0, 0, z))

    def quad(self, B, s0, s1, z0, z1, mat, d=0.0, want=None):
        tl = TILES.get(mat, 4.0)
        q = [self.P(s0, z0, d), self.P(s1, z0, d), self.P(s1, z1, d), self.P(s0, z1, d)]
        uvs = [((self.s_off + s0) / tl, z0 / tl), ((self.s_off + s1) / tl, z0 / tl), ((self.s_off + s1) / tl, z1 / tl),
               ((self.s_off + s0) / tl, z1 / tl)]
        B.face(q, uvs, mat, want=want if want is not None else self.n)

    def holes(self, B, s0, s1, z0, z1, hs, mat, d=0.0):
        """Rettangolo di parete [s0,s1]x[z0,z1] con fori rettangolari hs [(x0,x1,za,zb)] (per colonne)."""
        hs = sorted(hs)
        cur = s0
        for (x0, x1, za, zb) in hs:
            if x0 - cur > 1e-4:
                self.quad(B, cur, x0, z0, z1, mat, d)
            if za - z0 > 1e-4:
                self.quad(B, x0, x1, z0, za, mat, d)
            if z1 - zb > 1e-4:
                self.quad(B, x0, x1, zb, z1, mat, d)
            cur = x1
        if s1 - cur > 1e-4:
            self.quad(B, cur, s1, z0, z1, mat, d)

    def box(self, B, s0, s1, d0, d1, z0, z1, mat, faces="ftblr", uvsw=None):
        """Parallelepipedo davanti al piano (d verso l'esterno)."""
        up = Vector((0, 0, 1))
        tl = TILES.get(mat, 4.0)
        F = {"f": ([(s0, z0, d1), (s1, z0, d1), (s1, z1, d1), (s0, z1, d1)], self.n),
             "t": ([(s0, z1, d0), (s1, z1, d0), (s1, z1, d1), (s0, z1, d1)], up),
             "b": ([(s0, z0, d0), (s1, z0, d0), (s1, z0, d1), (s0, z0, d1)], -up),
             "l": ([(s0, z0, d0), (s0, z0, d1), (s0, z1, d1), (s0, z1, d0)], -self.t),
             "r": ([(s1, z0, d0), (s1, z0, d1), (s1, z1, d1), (s1, z1, d0)], self.t),
             "k": ([(s0, z0, d0), (s1, z0, d0), (s1, z1, d0), (s0, z1, d0)], -self.n)}
        for k in faces:
            loc, want = F[k]
            pts = [self.P(s, z, d) for (s, z, d) in loc]
            if uvsw:
                uvs = sw(uvsw)
            elif k in "tb":
                uvs = [((self.s_off + s) / tl, d / tl) for (s, z, d) in loc]
            elif k in "lr":
                uvs = [((self.s_off + s + d) / tl, z / tl) for (s, z, d) in loc]
            else:
                uvs = [((self.s_off + s) / tl, z / tl) for (s, z, d) in loc]
            B.face(pts, uvs, mat if not uvsw else AT, want=want)

    def opening(self, B, x0, x1, z0, z1, depth, reg, lod, jmat=TC, arch=False, d=0.0, nseg=8):
        """Vano rettangolare o ad arco (z1 = sommita'): spallette in jmat (LOD<2) e fondo con la cella reg dell'atlante Poste."""
        w = x1 - x0
        if arch:
            zs = z1 - w / 2
            ap = [((x0 + x1) / 2 + w / 2 * math.cos(PI * (1 - k / nseg)), zs + w / 2 * math.sin(PI * (1 - k / nseg))) for k in range(nseg + 1)]
            outline = [(x0, z0), (x1, z0)] + list(reversed(ap))
        else:
            outline = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        dd = d - depth if lod < 2 else d + 0.01
        if lod < 2:
            m = len(outline)
            cen = Vector(((x0 + x1) / 2, (z0 + z1) / 2))
            for i in range(m):
                p0, p1 = outline[i], outline[(i + 1) % m]
                if (Vector(p0) - Vector(p1)).length < 1e-6:
                    continue
                if abs(p0[1] - z0) < 1e-6 and abs(p1[1] - z0) < 1e-6 and z0 <= Z_PORT + 0.01 and depth > 0.3:
                    pass
                q = [self.P(p0[0], p0[1], d), self.P(p1[0], p1[1], d), self.P(p1[0], p1[1], dd), self.P(p0[0], p0[1], dd)]
                mid = (Vector(p0) + Vector(p1)) / 2
                dv = cen - mid
                tl = TILES.get(jmat, 4.0)
                uvs = [((self.s_off + p0[0]) / tl, p0[1] / tl), ((self.s_off + p1[0]) / tl, p1[1] / tl),
                       ((self.s_off + p1[0] + depth) / tl, (p1[1] + depth) / tl), ((self.s_off + p0[0] + depth) / tl, (p0[1] + depth) / tl)]
                B.face(q, uvs, jmat, want=self.t * dv.x + Vector((0, 0, dv.y)))
        if arch:
            fs = vt.P_SPRING

            def fv(z):
                return fs * (z - z0) / (zs - z0) if z <= zs + 1e-6 else fs + (1 - fs) * (z - zs) / (w / 2)
            rect = [(x0, z0), (x1, z0), (x1, zs), (x0, zs)]
            B.face([self.P(x, z, dd) for x, z in rect], [aatl(reg, (x - x0) / w, fv(z)) for x, z in rect], AT, want=self.n)
            B.face([self.P(x, z, dd) for x, z in ap], [aatl(reg, (x - x0) / w, fv(z)) for x, z in ap], AT, want=self.n)
        else:
            rect = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            B.face([self.P(x, z, dd) for x, z in rect], [aatl(reg, (x - x0) / w, (z - z0) / (z1 - z0)) for x, z in rect], AT,
                   want=self.n)


def arch_wall(B, w, s0, s1, z0, z1, x0, x1, ztop, mat, d=0.0, nseg=8):
    """Parete [s0,s1]x[z0,z1] con un foro ad arco [x0,x1] da z0 a ztop (sommita')."""
    r = (x1 - x0) / 2
    zs = ztop - r
    w.quad(B, s0, x0, z0, z1, mat, d)
    w.quad(B, x1, s1, z0, z1, mat, d)
    xc = (x0 + x1) / 2
    for k in range(nseg):
        a0, a1 = PI * (1 - k / nseg), PI * (1 - (k + 1) / nseg)
        xa, za = xc + r * math.cos(a0), zs + r * math.sin(a0)
        xb, zb = xc + r * math.cos(a1), zs + r * math.sin(a1)
        tl = TILES.get(mat, 4.0)
        q = [w.P(xa, za, d), w.P(xb, zb, d), w.P(xb, z1, d), w.P(xa, z1, d)]
        B.face(q, [((w.s_off + xa) / tl, za / tl), ((w.s_off + xb) / tl, zb / tl), ((w.s_off + xb) / tl, z1 / tl),
                   ((w.s_off + xa) / tl, z1 / tl)], mat, want=w.n)


def hip_roof(B, x0, x1, y0, y1, z, rise, over=0.5):
    x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over
    hw = min(x1 - x0, y1 - y0) / 2
    if x1 - x0 >= y1 - y0:
        r0, r1 = Vector((x0 + hw, (y0 + y1) / 2, z + rise)), Vector((x1 - hw, (y0 + y1) / 2, z + rise))
        faces = [([(x0, y0), (x1, y0)], [r1, r0], (0, -1)), ([(x1, y1), (x0, y1)], [r0, r1], (0, 1)),
                 ([(x1, y0), (x1, y1)], [r1], (1, 0)), ([(x0, y1), (x0, y0)], [r0], (-1, 0))]
    else:
        r0, r1 = Vector(((x0 + x1) / 2, y0 + hw, z + rise)), Vector(((x0 + x1) / 2, y1 - hw, z + rise))
        faces = [([(x1, y0), (x1, y1)], [r1, r0], (1, 0)), ([(x0, y1), (x0, y0)], [r0, r1], (-1, 0)),
                 ([(x0, y0), (x1, y0)], [r0], (0, -1)), ([(x1, y1), (x0, y1)], [r1], (0, 1))]
    for (base, top, dirn) in faces:
        pts = [Vector((p[0], p[1], z)) for p in base] + top
        # UV: u lungo la gronda, v verso il colmo (pendenza)
        dv = Vector((dirn[0], dirn[1], 0))
        tv = Vector((-dirn[1], dirn[0], 0))
        uvs = [((p.dot(tv)) / 4.0, (-(p.dot(dv)) + p.z * 0.3) / 4.0) for p in pts]
        B.face(pts, uvs, CO, want=(dirn[0], dirn[1], 2.0))


def block(B, x0, x1, y0, y1, z0, z1, mat, lod, faces=("S", "E", "N", "O"), win=None):
    """Volume a parete piena (lati S=-Y, E=+X, N=+Y, O=-X); win: (passo, larghezza, altezza, piani [(z,...)]) finestre in atlante."""
    sides = {"S": ((x0, y0), (x1, y0)), "E": ((x1, y0), (x1, y1)), "N": ((x1, y1), (x0, y1)), "O": ((x0, y1), (x0, y0))}
    for k in faces:
        p0, p1 = sides[k]
        w = W(p0, p1)
        if not win or lod >= 2 or w.L < 4:
            w.quad(B, 0, w.L, z0, z1, mat)
            if win and lod >= 2:
                pass
            continue
        step, ww, wh, zs = win
        nb = max(1, int(w.L / step))
        bw = w.L / nb
        hs = []
        for zz in zs:
            for i in range(nb):
                c = bw * (i + 0.5)
                hs.append((c - ww / 2, c + ww / 2, zz, zz + wh))
        # per fasce di piano
        zl = sorted(set(zs))
        cur = z0
        for zz in zl:
            w.quad(B, 0, w.L, cur, zz, mat)
            w.holes(B, 0, w.L, zz, zz + wh, [h for h in hs if abs(h[2] - zz) < 1e-6], mat)
            cur = zz + wh
        w.quad(B, 0, w.L, cur, z1, mat)
        for (a, b, za, zb) in hs:
            w.opening(B, a, b, za, zb, 0.18, vt.P_FIN, lod, jmat=TC)


def arch_ring(B, w, xc, zs, r, width, d, proj, lod, nseg, mat=TC):
    """v2: ghiera in travertino in rilievo attorno a un arco (fronte + bordo esterno), nel piano w a profondita' d."""
    tl = TILES.get(mat, 2.0)
    for k in range(nseg):
        a0, a1 = PI * (1 - k / nseg), PI * (1 - (k + 1) / nseg)
        ci = [(xc + r * math.cos(a), zs + r * math.sin(a)) for a in (a0, a1)]
        co = [(xc + (r + width) * math.cos(a), zs + (r + width) * math.sin(a)) for a in (a0, a1)]
        q = [w.P(ci[0][0], ci[0][1], d + proj), w.P(ci[1][0], ci[1][1], d + proj), w.P(co[1][0], co[1][1], d + proj),
             w.P(co[0][0], co[0][1], d + proj)]
        B.face(q, [((w.s_off + p[0]) / tl, p[1] / tl) for p in (ci[0], ci[1], co[1], co[0])], mat, want=w.n)
        if lod < 2:
            am = (a0 + a1) / 2
            rad = w.t * math.cos(am) + Vector((0, 0, math.sin(am)))
            q = [w.P(co[0][0], co[0][1], d), w.P(co[1][0], co[1][1], d), w.P(co[1][0], co[1][1], d + proj),
                 w.P(co[0][0], co[0][1], d + proj)]
            B.face(q, [((w.s_off + co[0][0]) / tl, 0), ((w.s_off + co[1][0]) / tl, 0), ((w.s_off + co[1][0]) / tl, proj / tl),
                       ((w.s_off + co[0][0]) / tl, proj / tl)], mat, want=rad)


def roof(B, x0, x1, y0, y1, z, rise, lod, over=0.55):
    """v2: tetto a padiglione in coppi con sporto, frontalino di gronda, colmi in coppi (box) [F C10: falde basse, coppi rossi]."""
    hip_roof(B, x0, x1, y0, y1, z, rise, over=over)
    X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
    # frontalino (spessore della gronda) sui 4 lati
    for (p0, p1) in (((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))):
        w = W(p0, p1)
        w.quad(B, 0.0, w.L, z - 0.22, z, TC)
        if lod < 2:
            B.face([w.P(0, z - 0.22), w.P(w.L, z - 0.22), w.P(w.L, z - 0.22, -over), w.P(0, z - 0.22, -over)],
                   [(0, 0), (w.L / 2, 0), (w.L / 2, over / 2), (0, over / 2)], TR, want=(0, 0, -1))
    if lod >= 1:
        return
    hw = min(X1 - X0, Y1 - Y0) / 2
    if X1 - X0 >= Y1 - Y0:
        ym = (Y0 + Y1) / 2
        ridge = [((X0 + hw, ym), (X1 - hw, ym))]
        hips = [((X0, Y0), (X0 + hw, ym)), ((X0, Y1), (X0 + hw, ym)), ((X1, Y0), (X1 - hw, ym)), ((X1, Y1), (X1 - hw, ym))]
    else:
        xm = (X0 + X1) / 2
        ridge = [((xm, Y0 + hw), (xm, Y1 - hw))]
        hips = [((X0, Y0), (xm, Y0 + hw)), ((X1, Y0), (xm, Y0 + hw)), ((X0, Y1), (xm, Y1 - hw)), ((X1, Y1), (xm, Y1 - hw))]
    zr = z + rise
    for (a, b) in ridge:
        _cap(B, Vector((a[0], a[1], zr)), Vector((b[0], b[1], zr)))
    for (a, b) in hips:
        _cap(B, Vector((a[0], a[1], z)), Vector((b[0], b[1], zr)))


def _cap(B, a, b, r=0.14):
    """Colmo/displuvio in coppi: prisma triangolare lungo a-b."""
    t = (b - a)
    if t.length < 0.1:
        return
    t.normalize()
    side = t.cross(Vector((0, 0, 1)))
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    upv = side.cross(t).normalized()
    if upv.z < 0:
        upv = -upv
    L = (b - a).length
    for sg in (1, -1):
        q = [a + side * sg * r, b + side * sg * r, b + upv * r * 0.9, a + upv * r * 0.9]
        B.face(q, [(0, 0), (L / 4, 0), (L / 4, 0.1), (0, 0.1)], CO, want=side * sg + upv)


def chimney(B, x, y, z0, h, lod):
    w = 0.9
    for (p0, p1) in (((x - w / 2, y - w / 2), (x + w / 2, y - w / 2)), ((x + w / 2, y - w / 2), (x + w / 2, y + w / 2)),
                     ((x + w / 2, y + w / 2), (x - w / 2, y + w / 2)), ((x - w / 2, y + w / 2), (x - w / 2, y - w / 2))):
        ww = W(p0, p1)
        ww.quad(B, 0, w, z0, z0 + h, MA)
        ww.box(B, -0.1, w + 0.1, 0.0, 0.1, z0 + h, z0 + h + 0.15, TR, faces="ftb" if lod < 2 else "f")
    q = [(x - w / 2 - 0.1, y - w / 2 - 0.1, z0 + h + 0.15), (x + w / 2 + 0.1, y - w / 2 - 0.1, z0 + h + 0.15),
         (x + w / 2 + 0.1, y + w / 2 + 0.1, z0 + h + 0.15), (x - w / 2 - 0.1, y + w / 2 + 0.1, z0 + h + 0.15)]
    B.face(q, [(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)], TR, want=(0, 0, 1))


def clock(B, w, xc, zc, lod):
    """v2 [F C10 ritaglio]: niente quadrante: 12 tacche romboidali scure e due lancette applicate sul travertino."""
    up = Vector((0, 0, 1))
    R, rl, rw, dd = 1.40, 0.46, 0.12, 0.04
    for k in range(12):
        a = 2 * PI * k / 12
        dirv = (math.sin(a), math.cos(a))
        nv = (dirv[1], -dirv[0])
        c = (xc + dirv[0] * R, zc + dirv[1] * R)
        pts = [(c[0] + dirv[0] * rl / 2, c[1] + dirv[1] * rl / 2), (c[0] + nv[0] * rw / 2, c[1] + nv[1] * rw / 2),
               (c[0] - dirv[0] * rl / 2, c[1] - dirv[1] * rl / 2), (c[0] - nv[0] * rw / 2, c[1] - nv[1] * rw / 2)]
        B.face([w.P(p[0], p[1], dd) for p in pts], sw("ferro"), AT, want=w.n)
    # lancette (ore ~1:50 come nella foto): ore verso 55 gradi, minuti verso 300 gradi (da mezzogiorno, orario)
    for (ang, L, wd, d) in ((55.0, 0.95, 0.16, 0.06), (300.0, 1.30, 0.11, 0.08)):
        a = math.radians(ang)
        dv = (math.sin(a), math.cos(a))
        nv = (dv[1], -dv[0])
        pts = [(xc - dv[0] * 0.18 + nv[0] * wd / 2, zc - dv[1] * 0.18 + nv[1] * wd / 2), (xc + dv[0] * L, zc + dv[1] * L),
               (xc - dv[0] * 0.18 - nv[0] * wd / 2, zc - dv[1] * 0.18 - nv[1] * wd / 2)]
        B.face([w.P(p[0], p[1], d) for p in pts], sw("ferro"), AT, want=w.n)


# ---------------------------------------------------------------------------------------------------------------
def build(lod=0, coll=None):
    """v2 (2026-11-28, ritocco dell'utente sul confronto con C10): piloni in aggetto fra nicchie profonde, arcate e finestre con
    spallette (strombature) profonde, ghiere in travertino sugli archi, cornice marcapiano a due ordini, davanzale continuo nella
    fascia in mattoni, cornicione a tre ordini; torre con cornice di cella, archi della cella con ghiera, orologio a tacche romboidali
    senza quadrante, feritoia incorniciata, tetto in coppi; tetti a padiglione con sporto, frontalino, colmi e comignoli; scalinata
    angolare a cascata con fioriere a gradoni; nessuna insegna (in C10 non c'e': solo il bancomat, reso generico)."""
    coll = coll or gf._coll(COLL)
    B = gf.Builder()
    nseg = 12 if lod == 0 else (8 if lod == 1 else 4)
    up = Vector((0, 0, 1))
    XF0, XF1 = -27.5, 10.9           # facciata del corpo principale
    Z_TRAV = 12.3                    # sommita' dello zoccolo in travertino [F C10]
    full = lod == 0                  # LOD1: niente rilievi minori (lesene, frontalini, colmi, comignoli), solo i vani
    # ---------------- facciata principale: piloni a filo Y 27,8, nicchie profonde 0,60 ----------------
    f = W((XF0, Y_F), (XF1, Y_F))
    nbay = 9
    margin = 1.75
    bw = (f.L - 2 * margin) / nbay
    niche_w, niche_d = 2.62, 0.60
    hs = []
    for i in range(nbay):
        c = margin + bw * (i + 0.5)
        hs.append((c - niche_w / 2, c + niche_w / 2, Z_PORT, 11.55))
    f.holes(B, 0.0, f.L, 0.0, Z_TRAV, hs, TC)
    # zoccolo dei piloni (dietro la gradinata) e lesene in leggero aggetto sui piloni [F C10]
    if full:
        piers = [(0.0, hs[0][0])] + [(hs[i][1], hs[i + 1][0]) for i in range(nbay - 1)] + [(hs[-1][1], f.L)]
        for (a, b) in piers:
            if b - a > 0.6:
                f.box(B, a + 0.12, b - 0.12, 0.0, 0.07, Z_PORT, 11.55, TC, faces="flr")
    # cornice marcapiano in travertino a due ordini sopra lo zoccolo
    f.box(B, -0.35, f.L + 0.35, 0.0, 0.22, Z_TRAV - 0.35, Z_TRAV - 0.05, TC, faces="ftblr" if full else "fb")
    f.box(B, -0.45, f.L + 0.45, 0.0, 0.40, Z_TRAV - 0.05, Z_TRAV + 0.15, TC, faces="ftblr" if full else "ft")
    # fascia in mattoni con finestre (3° piano): davanzale continuo in travertino, finestre senza cornice [F C10]
    zw0, zw1 = 12.95, 14.55
    win3 = [(margin + bw * (i + 0.5) - 0.8, margin + bw * (i + 0.5) + 0.8, zw0, zw1) for i in range(nbay)]
    f.quad(B, 0.0, f.L, Z_TRAV + 0.15, zw0, MA)
    f.holes(B, 0.0, f.L, zw0, zw1, win3, MA)
    f.quad(B, 0.0, f.L, zw1, Z_GR - 0.35, MA)
    f.box(B, -0.2, f.L + 0.2, 0.0, 0.08, zw0 - 0.12, zw0, TC, faces="ftb" if full else "f")
    for (a, b, za, zb) in win3:
        f.opening(B, a, b, za, zb, 0.28, vt.P_FIN, lod, jmat=MA)
    # cornicione a tre ordini
    f.box(B, -0.3, f.L + 0.3, 0.0, 0.15, Z_GR - 0.35, Z_GR - 0.15, TC, faces="ftblr" if full else "f")
    f.box(B, -0.45, f.L + 0.45, 0.0, 0.35, Z_GR - 0.15, Z_GR + 0.05, TC, faces="ftblr" if full else "fb")
    f.box(B, -0.6, f.L + 0.6, 0.0, 0.55, Z_GR + 0.05, Z_GR + 0.25, TC, faces="ftblr" if full else "fb")
    # nicchie
    for k, (a, b, za, zb) in enumerate(hs):
        if full:
            for (s, wv) in ((a, f.t), (b, -f.t)):
                q = [f.P(s, za), f.P(s, za, -niche_d), f.P(s, zb, -niche_d), f.P(s, zb)]
                B.face(q, [((f.s_off + s) / 4, za / 4), ((f.s_off + s + niche_d) / 4, za / 4), ((f.s_off + s + niche_d) / 4, zb / 4),
                           ((f.s_off + s) / 4, zb / 4)], TC, want=wv)
            q = [f.P(a, zb), f.P(b, zb), f.P(b, zb, -niche_d), f.P(a, zb, -niche_d)]
            B.face(q, [((f.s_off + a) / 4, 0), ((f.s_off + b) / 4, 0), ((f.s_off + b) / 4, niche_d / 4), ((f.s_off + a) / 4, niche_d / 4)],
                   TC, want=-up)
        B.face([f.P(a, za), f.P(b, za), f.P(b, za, -niche_d - 0.45), f.P(a, za, -niche_d - 0.45)], sw("travertino"), AT, want=up)
        c = (a + b) / 2
        aw = 2.10
        ax0, ax1, atop = c - aw / 2, c + aw / 2, Z_PORT + 7.3
        arch_wall(B, f, a, b, za, 9.0, ax0, ax1, atop, TC, d=-niche_d, nseg=nseg)
        f.holes(B, a, b, 9.0, zb, [(c - 0.72, c + 0.72, 9.35, 11.15)], TC, d=-niche_d)
        f.opening(B, ax0, ax1, za, atop, 0.45, vt.P_ARCATA, lod, arch=True, d=-niche_d, nseg=nseg)
        f.opening(B, c - 0.72, c + 0.72, 9.35, 11.15, 0.30, vt.P_FIN, lod, d=-niche_d)
        # ghiera dell'arco e davanzale della finestra
        arch_ring(B, f, c, atop - aw / 2, aw / 2, 0.20, -niche_d, 0.05, lod, nseg)
        if full:
            f.box(B, ax0 - 0.2, ax0, -niche_d, -niche_d + 0.05, za, atop - aw / 2, TC, faces="flr")
            f.box(B, ax1, ax1 + 0.2, -niche_d, -niche_d + 0.05, za, atop - aw / 2, TC, faces="flr")
            f.box(B, c - 0.92, c + 0.92, -niche_d, -niche_d + 0.14, 9.20, 9.35, TR, faces="ftlr")
        if k == 0:
            dd = -niche_d - 0.45 + 0.06
            q = [f.P(c - 0.55, za, dd), f.P(c + 0.55, za, dd), f.P(c + 0.55, za + 2.5, dd), f.P(c - 0.55, za + 2.5, dd)]
            B.face(q, [aatl(vt.P_POSTAMAT, 0, 0), aatl(vt.P_POSTAMAT, 1, 0), aatl(vt.P_POSTAMAT, 1, 1), aatl(vt.P_POSTAMAT, 0, 1)], AT,
                   want=f.n)
    # ---------------- fianchi e ali ----------------
    win_m = (4.2, 1.3, 1.8, [2.6, 6.4, 9.6, 13.0])
    wO = W((XF0, 39.1), (XF0, Y_F))
    wO.quad(B, 0, wO.L, 0.0, Z_TRAV, TC)
    wO.quad(B, 0, wO.L, Z_TRAV, Z_GR - 0.3, MA)
    wO.box(B, -0.45, wO.L + 0.45, 0.0, 0.40, Z_TRAV - 0.05, Z_TRAV + 0.15, TC, faces="ftblr" if full else "ft")
    wO.box(B, -0.5, wO.L + 0.5, 0.0, 0.55, Z_GR - 0.3, Z_GR + 0.25, TC, faces="ftblr" if full else "fb")
    block(B, -30.0, -21.6, 39.1, 57.0, 0.0, Z_GR, MA, lod, faces=("S", "O"), win=win_m)
    block(B, 17.8, 29.9, 33.3, 57.0, 0.0, Z_GR, MA, lod, faces=("S", "E"), win=win_m)
    block(B, -21.6, 14.7, 39.3, 48.0, 0.0, Z_RETRO, MA, lod, faces=("N",))
    for (x0, x1, y0, y1) in ((-30.0, -21.6, 39.1, 57.0), (14.7, 29.9, 33.3, 57.0)):
        W((x1, y1), (x0, y1)).quad(B, 0, x1 - x0, 0.0, Z_GR, MA)
    # basamento in travertino delle ali (fino al primo marcapiano) e cornicioni [F C10: ala E]
    for (p0, p1) in (((-30.0, 39.1), (-21.6, 39.1)), ((-30.0, 57.0), (-30.0, 39.1)), ((17.8, 33.3), (29.9, 33.3)),
                     ((29.9, 33.3), (29.9, 57.0))):
        ww = W(p0, p1)
        ww.box(B, -0.05, ww.L + 0.05, 0.0, 0.06, 0.0, 3.2, TC, faces="ft" if full else "f")
        ww.box(B, -0.3, ww.L + 0.3, 0.0, 0.25, Z_TRAV - 0.05, Z_TRAV + 0.15, TC, faces="ftb" if full else "f")
        ww.box(B, -0.4, ww.L + 0.4, 0.0, 0.45, Z_GR - 0.25, Z_GR + 0.2, TC, faces="ftblr" if full else "fb")
    # tetti
    roof(B, XF0, 10.9, Y_F, 39.2, Z_GR + 0.25, 1.7, lod)
    roof(B, -30.0, -21.6, 39.1, 57.0, Z_GR + 0.2, 1.7, lod)
    roof(B, 14.7, 29.9, 33.3, 57.0, Z_GR + 0.2, 1.7, lod)
    roof(B, -21.6, 14.7, 39.3, 48.0, Z_RETRO, 1.1, lod, over=0.3)
    if full:
        for (cx, cy) in ((-24.5, 31.0), (-6.0, 37.8), (24.0, 50.0)):
            chimney(B, cx, cy, Z_GR + 0.5, 2.4, lod)
    # ---------------- torre ----------------
    TX0, TX1, TY0, TY1 = 10.9, 17.8, 26.5, 33.5
    tw = {"S": W((TX0, TY0), (TX1, TY0)), "E": W((TX1, TY0), (TX1, TY1)), "N": W((TX1, TY1), (TX0, TY1)), "O": W((TX0, TY1), (TX0, TY0))}
    z_top = Z_TORRE
    zc0 = z_top - 3.5                # base della cella campanaria
    for k, w in tw.items():
        L = w.L
        ww_, wh_ = 0.90, 2.2
        tops = [(L / 2 + o - ww_ / 2, L / 2 + o + ww_ / 2, zc0 + 0.45, zc0 + 0.45 + wh_) for o in (-1.75, 0.0, 1.75)]
        w.holes(B, 0, L, zc0, z_top, tops, TC)
        if k == "S":
            fer = (L - 1.35, L - 0.85, 11.4, 19.0)
            w.holes(B, 0, L, 0.0, zc0, [fer], TC)
            w.opening(B, *fer, 0.3, vt.P_FERITOIA, lod)
            if full:
                w.box(B, fer[0] - 0.14, fer[1] + 0.14, 0.0, 0.05, fer[2] - 0.16, fer[2], TC, faces="ftlr")
                w.box(B, fer[0] - 0.14, fer[0], 0.0, 0.05, fer[2], fer[3] + 0.14, TC, faces="flr")
                w.box(B, fer[1], fer[1] + 0.14, 0.0, 0.05, fer[2], fer[3] + 0.14, TC, faces="flr")
                w.box(B, fer[0], fer[1], 0.0, 0.05, fer[3], fer[3] + 0.14, TC, faces="fbt")
            clock(B, w, L / 2 - 0.55, 17.3, lod)
        elif k == "E":
            lv = [(L / 2 - 1.6, L / 2 - 1.1, 8.0, 18.0), (L / 2 + 1.1, L / 2 + 1.6, 8.0, 18.0)]
            w.holes(B, 0, L, 0.0, zc0, lv, TC)
            for h in lv:
                w.opening(B, *h, 0.3, vt.P_FERITOIA, lod)
        else:
            w.quad(B, 0, L, 0.0, zc0, TC)
        for (a, b, za, zb) in tops:
            w.opening(B, a, b, za, zb, 0.40, vt.P_FIN_TORRE, lod, arch=True, nseg=max(4, nseg // 2))
            arch_ring(B, w, (a + b) / 2, zb - (b - a) / 2, (b - a) / 2, 0.14, 0.0, 0.04, lod, max(4, nseg // 2))
        # zoccolo, cornice della cella (due ordini) e cornicione di coronamento
        if full:
            w.box(B, -0.08, L + 0.08, 0.0, 0.08, 0.0, 0.6, TC, faces="ftlr")
        w.box(B, -0.25, L + 0.25, 0.0, 0.18, zc0 - 0.35, zc0 - 0.05, TC, faces="ftblr" if full else "f")
        w.box(B, -0.4, L + 0.4, 0.0, 0.32, zc0 - 0.05, zc0 + 0.12, TC, faces="ftblr" if full else "ft")
        w.box(B, -0.3, L + 0.3, 0.0, 0.2, z_top - 0.1, z_top + 0.15, TC, faces="ftblr" if full else "f")
        w.box(B, -0.55, L + 0.55, 0.0, 0.5, z_top + 0.15, z_top + 0.5, TC, faces="ftblr" if full else "fb")
    roof(B, TX0, TX1, TY0, TY1, z_top + 0.5, 1.3, lod, over=0.45)
    # ---------------- scalinate ----------------
    nst = 10
    rise = Z_PORT / nst
    tread = 0.35
    for k in range(nst):
        y0 = Y_F - (nst - k) * tread
        z1 = (k + 1) * rise
        xa, xb = XF0 - 0.3, TX0
        q = [(xa, y0, z1), (xb, y0, z1), (xb, Y_F, z1), (xa, Y_F, z1)]
        B.face(q, [(p[0] / 2, p[1] / 2) for p in q], TR, want=up)
        q = [(xa, y0, z1 - rise), (xb, y0, z1 - rise), (xb, y0, z1), (xa, y0, z1)]
        B.face(q, [(p[0] / 2, p[2] / 2) for p in q], TR, want=(0, -1, 0))
    xs = XF0 - 0.3
    q = [(xs, Y_F - nst * tread, 0.0), (xs, Y_F, 0.0), (xs, Y_F, Z_PORT), (xs, Y_F - tread, Z_PORT)]
    B.face(q, [(p[1] / 2, p[2] / 2) for p in q], TR, want=(-1, 0, 0))
    # scalinata angolare E a cascata [F C10 ritaglio]: rampa di gradini al centro, fioriere a gradoni sul lato della piazza
    SX0, SX1, SY0, SY1, SZ = 17.8, 29.9, Y_F, 33.3, 3.2
    ns = 20
    st_l = (SX1 - SX0 - 1.2) / ns
    for k in range(ns):
        xa = SX0 + 1.2 + k * st_l
        z1 = (k + 1) * SZ / ns
        q = [(xa, SY0 + 1.2, z1), (SX1, SY0 + 1.2, z1), (SX1, SY1, z1), (xa, SY1, z1)]
        B.face(q, [(p[0] / 2, p[1] / 2) for p in q], TR, want=up)
        q = [(xa, SY0 + 1.2, z1 - SZ / ns), (xa, SY1, z1 - SZ / ns), (xa, SY1, z1), (xa, SY0 + 1.2, z1)]
        B.face(q, [(p[1] / 2, p[2] / 2) for p in q], TR, want=(-1, 0, 0))
    nb_ = 6
    for k in range(nb_):
        xa = SX0 + k * (SX1 - SX0) / nb_
        xb = SX0 + (k + 1) * (SX1 - SX0) / nb_
        zt = SZ * (k + 1) / nb_ + 0.55
        wq = W((xa, SY0), (xb, SY0))
        wq.box(B, 0, wq.L, -1.2, 0.0, 0.0, zt, TR, faces="ftlr" if full else "ft")
        if full:
            q = [wq.P(0.12, zt + 0.01, -0.12), wq.P(wq.L - 0.12, zt + 0.01, -0.12), wq.P(wq.L - 0.12, zt + 0.01, -1.08),
                 wq.P(0.12, zt + 0.01, -1.08)]
            B.face(q, sw("verde"), AT, want=up)
    W((SX1, SY0), (SX1, SY1)).quad(B, 0, SY1 - SY0, 0.0, SZ + 0.55, TR)
    for k in range(3):
        w3 = W((-36.0, Y_F), (-27.8, Y_F))
        zt = 0.8 * (3 - k)
        w3.box(B, k * 2.6, k * 2.6 + 2.6, -5.5, 0.0, 0.0, zt, TR, faces="ftl" if k == 0 else "ft")
        if full:
            q = [w3.P(k * 2.6 + 0.15, zt + 0.01, -0.15), w3.P(k * 2.6 + 2.45, zt + 0.01, -0.15), w3.P(k * 2.6 + 2.45, zt + 0.01, -1.0),
                 w3.P(k * 2.6 + 0.15, zt + 0.01, -1.0)]
            B.face(q, sw("verde"), AT, want=up)
    # ---------------- pennoni ----------------
    for px in (-16.0, 2.0):
        c = Vector((px, 23.2, 0.0))
        bw2 = 0.45
        for (p0, p1) in (((px - bw2, 23.2 - bw2), (px + bw2, 23.2 - bw2)), ((px + bw2, 23.2 - bw2), (px + bw2, 23.2 + bw2)),
                         ((px + bw2, 23.2 + bw2), (px - bw2, 23.2 + bw2)), ((px - bw2, 23.2 + bw2), (px - bw2, 23.2 - bw2))):
            W(p0, p1).quad(B, 0, 2 * bw2, 0.0, 1.3, TR)
        q = [(px - bw2, 23.2 - bw2, 1.3), (px + bw2, 23.2 - bw2, 1.3), (px + bw2, 23.2 + bw2, 1.3), (px - bw2, 23.2 + bw2, 1.3)]
        B.face(q, [(p[0] / 2, p[1] / 2) for p in q], TR, want=up)
        ns_ = 8 if lod == 0 else 6
        r0, r1, h = 0.15, 0.07, 18.0
        for k in range(ns_):
            a0, a1 = 2 * PI * k / ns_, 2 * PI * (k + 1) / ns_
            q = [c + Vector((r0 * math.cos(a0), r0 * math.sin(a0), 1.3)), c + Vector((r0 * math.cos(a1), r0 * math.sin(a1), 1.3)),
                 c + Vector((r1 * math.cos(a1), r1 * math.sin(a1), h)), c + Vector((r1 * math.cos(a0), r1 * math.sin(a0), h))]
            B.face(q, sw("pennone"), AT, want=Vector((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)))
    name = NAME + ("" if lod == 0 else f"_LOD{lod}")
    o = B.finish(name, coll)
    if lod == 0:
        for k in range(40):
            u = bpy.data.objects.get(f"UCX_{name}_{k:02d}")
            if u is not None:
                bpy.data.objects.remove(u)
        boxes = [(XF0, TX0, Y_F, 39.2, 0.0, Z_GR + 1.0), (-30.0, -21.6, 39.1, 57.0, 0.0, Z_GR + 1.0),
                 (14.7, 29.9, 33.3, 57.0, 0.0, Z_GR + 1.0), (-21.6, 14.7, 39.2, 48.0, 0.0, Z_RETRO + 1.0),
                 (TX0, TX1, TY0, TY1, 0.0, Z_TORRE + 1.8),
                 (SX0, SX1, SY0, SY0 + 1.2, 0.0, SZ + 0.55),
                 (-36.0, -33.4, Y_F - 5.5, Y_F, 0.0, 2.4), (-33.4, -30.8, Y_F - 5.5, Y_F, 0.0, 1.6), (-30.8, -28.2, Y_F - 5.5, Y_F, 0.0, 0.8)]
        for k in range(nst):
            boxes.append((XF0 - 0.3, TX0, Y_F - (nst - k) * tread, Y_F, 0.0, (k + 1) * rise))
        for px in (-16.0, 2.0):
            boxes.append((px - 0.45, px + 0.45, 22.75, 23.65, 0.0, 18.0))
        pk._ucx(name, boxes, coll)
        pts = [(SX0 + 1.2, SY0 + 1.2, 0.0), (SX1, SY0 + 1.2, SZ), (SX1, SY1, SZ), (SX0 + 1.2, SY1, 0.0),
               (SX1, SY0 + 1.2, 0.0), (SX1, SY1, 0.0)]
        pk._ucx_hull(name, len(boxes), pts, coll)
    return o


def build_all(lods=(0, 1, 2)):
    res = {}
    for lod in lods:
        o = build(lod)
        o.data.calc_loop_triangles()
        res[o.name] = len(o.data.loop_triangles)
    return res
