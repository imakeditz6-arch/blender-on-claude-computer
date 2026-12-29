"""Builds the "Falke GT" sports coupe (a German-style coupe, inspired by modern
Bavarian sports cars, with no real badges) in Blender from code.

RES=1  ->  game version, exported to racing/out/falke_gt.glb
RES=2  ->  detailed version, saved to racing/out/falke_gt_render.blend
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'out'))
RES = int(os.environ.get('RES', '1'))

SF, SR = 1.45, -1.41          # front / rear axle (Y, forward is +Y)
WR = 0.345                    # wheel radius
TRACK_F, TRACK_R = 0.80, 0.81  # wheel centre X


# ---------------------------------------------------------------- helpers
def pchip(xk, yk):
    xk = np.array(xk, float); yk = np.array(yk, float)
    h = np.diff(xk); d = np.diff(yk) / h
    m = np.zeros_like(yk); m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, len(xk) - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        x = float(np.clip(x, xk[0], xk[-1]))
        i = int(np.clip(np.searchsorted(xk, x) - 1, 0, len(xk) - 2))
        t = (x - xk[i]) / h[i]
        return ((2*t**3 - 3*t**2 + 1) * yk[i] + (t**3 - 2*t**2 + t) * h[i] * m[i]
                + (-2*t**3 + 3*t**2) * yk[i+1] + (t**3 - t**2) * h[i] * m[i+1])
    return f


def prof(pairs):
    pairs = sorted(pairs)
    return pchip([p[0] for p in pairs], [p[1] for p in pairs])


def smooth(e0, e1, x):
    t = min(max((x - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def crom(P0, P1, P2, P3, n):
    """centripetal Catmull-Rom from P1 to P2, n samples (P1 included, P2 not)"""
    P = [np.array(p, float) for p in (P0, P1, P2, P3)]
    def tj(ti, a, b):
        return ti + max(np.linalg.norm(b - a), 1e-6) ** 0.5
    t0 = 0.0; t1 = tj(t0, P[0], P[1]); t2 = tj(t1, P[1], P[2]); t3 = tj(t2, P[2], P[3])
    out = []
    for k in range(n):
        t = t1 + (t2 - t1) * k / n
        A1 = (t1-t)/(t1-t0)*P[0] + (t-t0)/(t1-t0)*P[1]
        A2 = (t2-t)/(t2-t1)*P[1] + (t-t1)/(t2-t1)*P[2]
        A3 = (t3-t)/(t3-t2)*P[2] + (t-t2)/(t3-t2)*P[3]
        B1 = (t2-t)/(t2-t0)*A1 + (t-t0)/(t2-t0)*A2
        B2 = (t3-t)/(t3-t1)*A2 + (t-t1)/(t3-t1)*A3
        out.append((t2-t)/(t2-t1)*B1 + (t-t1)/(t2-t1)*B2)
    return out


# ---------------------------------------------------------------- materials
MATS = {}

def mat(name, color, metal=0.0, rough=0.5, coat=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.03
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    MATS[name] = m
    return m


def make_materials():
    mat('paint', (0.015, 0.09, 0.42), metal=0.55, rough=0.28, coat=1.0)
    mat('black_gloss', (0.008, 0.008, 0.009), rough=0.12, coat=1.0)
    mat('carbon', (0.02, 0.02, 0.022), metal=0.2, rough=0.3, coat=1.0)
    mat('black_matte', (0.018, 0.018, 0.02), rough=0.65)
    mat('glass', (0.006, 0.008, 0.01), rough=0.02, coat=1.0)
    mat('chrome', (0.85, 0.86, 0.88), metal=1.0, rough=0.07)
    mat('lamp_inner', (0.35, 0.36, 0.38), metal=1.0, rough=0.18)
    mat('light_white', (0.9, 0.95, 1.0), rough=0.2, emit=(0.85, 0.92, 1.0), estr=12)
    mat('light_red', (0.5, 0.0, 0.0), rough=0.15, emit=(1.0, 0.02, 0.01), estr=4)
    mat('plate', (0.85, 0.85, 0.82), rough=0.4)
    mat('tire', (0.025, 0.025, 0.027), rough=0.8)
    mat('rim', (0.10, 0.10, 0.11), metal=1.0, rough=0.28)
    mat('disc', (0.45, 0.45, 0.46), metal=1.0, rough=0.42)
    mat('caliper', (0.75, 0.03, 0.02), rough=0.3, coat=0.6)


# ---------------------------------------------------------------- body shape
W = prof([(-2.40, 0.80), (-2.30, 0.86), (-2.05, 0.905), (-1.70, 0.945), (-1.41, 0.958),
          (-1.05, 0.94), (-0.5, 0.915), (0.3, 0.905), (1.0, 0.915), (1.45, 0.932),
          (1.85, 0.915), (2.15, 0.87), (2.40, 0.78)])
ZB = prof([(-2.40, 0.31), (-2.25, 0.25), (-1.9, 0.15), (-1.6, 0.13), (1.7, 0.13),
           (2.1, 0.15), (2.40, 0.19)])
ZS = prof([(-2.40, 0.90), (-2.0, 0.955), (-1.4, 0.968), (-0.6, 0.962), (0.2, 0.935),
           (1.0, 0.905), (1.45, 0.865), (2.0, 0.785), (2.40, 0.70)])
ZT = prof([(-2.40, 0.925), (-2.30, 0.99), (-2.15, 0.995), (-1.80, 0.998), (-1.55, 1.012),
           (-1.0, 1.20), (-0.55, 1.325), (-0.15, 1.372), (0.20, 1.368), (0.42, 1.33),
           (1.05, 0.975), (1.35, 0.935), (2.0, 0.84), (2.40, 0.735)])
WROOF = prof([(-1.6, 0.53), (-0.5, 0.60), (0.4, 0.605), (1.05, 0.64)])

SEGS = [('bottom', 3), ('rocker', 2), ('lowside', 3), ('side', 4), ('shoulder', 2),
        ('fender', 2), ('green', 6), ('rail', 3), ('top', 5)]


def cabin(s):
    return smooth(1.28, 1.02, s) * smooth(-1.75, -1.48, s)


def section_pts(s):
    w, zb, zs, zt = W(s), ZB(s), ZS(s), ZT(s)
    c = cabin(s); g = max(zt - zs, 0.012); wr = WROOF(s)
    return [(0.0, zb), (w - 0.12, zb), (w - 0.03, zb + 0.06), (w, zb + 0.30),
            (w + 0.004, zs - 0.12), (w - 0.035, zs),
            (w - 0.11, zs + 0.08 * g + 0.004),
            (lerp(w - 0.20, wr + 0.07, c), zs + 0.80 * g),
            (lerp(w * 0.50, wr - 0.06, c), zs + 0.97 * g),
            (0.0, zt)]


def half_ring(s, res):
    P = section_pts(s)
    ext = [(-P[1][0], P[1][1])] + P + [(-P[-2][0], P[-2][1])]
    pts, tags = [], []
    for j, (name, n) in enumerate(SEGS):
        n *= res
        sm = crom(ext[j], ext[j + 1], ext[j + 2], ext[j + 3], n)
        for k, p in enumerate(sm):
            pts.append(p); tags.append((j, (k + 0.5) / n))
    pts.append(np.array(P[-1], float))
    return pts, tags


def side_rear_edge(kk):
    return float(np.interp(kk, [0.25, 0.42, 0.58, 0.75, 0.92], [-0.80, -0.98, -1.02, -0.98, -0.88]))


def face_mat(s, seg, kk):
    if seg == 0 or seg == 1:
        return 'black_matte'
    if seg == 8:
        if 0.42 < s < 1.02:
            return 'glass'
        if -0.55 <= s <= 0.42:
            return 'carbon'
        if -1.50 < s < -0.55:
            return 'glass'
    if seg == 7 and kk < 0.34 and -1.0 < s < 0.98:
        return 'black_gloss'
    if seg == 6:
        rear = side_rear_edge(kk)
        if kk < 1 / 6:
            if -0.98 < s < 0.98:
                return 'black_gloss'
        elif rear < s < 0.98:
            if -0.36 < s < -0.31:
                return 'black_gloss'
            return 'glass'
        elif rear - 0.05 < s <= rear:
            return 'black_gloss'
    return 'paint'


def shape_offset(x, y, z, s):
    w = max(W(s), 0.3)
    f = smooth(1.75, 2.40, s)
    y -= f * (0.32 * (abs(x) / w) ** 3.2 + 0.07 * smooth(0.55, 0.75, z) - 0.02 * smooth(0.45, 0.2, z))
    r = smooth(-1.95, -2.40, s)
    y += r * (0.20 * (abs(x) / w) ** 3.5 + 0.05 * smooth(0.72, 0.95, z))
    return y


def build_body(res):
    ds = 0.045 / res
    main = list(np.arange(-2.34, 2.32 + 1e-6, ds))
    stations = []   # (s, k scale)
    for a in [90, 75, 58, 40, 20]:
        th = math.radians(a)
        stations.append((-2.34 - 0.06 * math.sin(th), math.cos(th)))
    stations += [(s, 1.0) for s in main]
    for a in [20, 40, 58, 75, 90]:
        th = math.radians(a)
        stations.append((2.32 + 0.08 * math.sin(th), math.cos(th)))

    verts, faces, fmats = [], [], []
    rings = []
    tags = None
    for (s, k) in stations:
        sc = min(max(s, -2.40), 2.40)
        if k < 1e-3:
            P, _ = half_ring(sc, res)
            cz = float(np.mean([p[1] for p in P]))
            y = shape_offset(0, s, cz, sc)
            verts.append((0, y, cz)); rings.append(len(verts) - 1)
            continue
        P, tg = half_ring(sc, res)
        tags = tg
        cz = float(np.mean([p[1] for p in P]))
        ring = [(p[0] * k, cz + (p[1] - cz) * k) for p in P]
        full = ring + [(-x, z) for (x, z) in ring[-2:0:-1]]
        idx = []
        for (x, z) in full:
            y = shape_offset(x, s, z, sc)
            verts.append((x, y, z)); idx.append(len(verts) - 1)
        rings.append(idx)
    nh = len(tags)          # faces per half side between ring vertices
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        s_mid = 0.5 * (stations[i][0] + stations[i + 1][0])
        if isinstance(a, int):
            n = len(b)
            for j in range(n):
                faces.append((a, b[(j + 1) % n], b[j])); fmats.append('paint')
            continue
        if isinstance(b, int):
            n = len(a)
            for j in range(n):
                faces.append((a[j], a[(j + 1) % n], b)); fmats.append('paint')
            continue
        n = len(a)
        for j in range(n):
            j2 = (j + 1) % n
            faces.append((a[j], a[j2], b[j2], b[j]))
            hj = j if j < nh else (n - 1 - j)
            seg, kk = tags[hj]
            fmats.append(face_mat(s_mid, seg, kk) if stations[i][1] == 1 and stations[i+1][1] == 1 else
                         ('black_matte' if seg <= 1 else 'paint'))
    me = bpy.data.meshes.new('body')
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new('Body', me)
    bpy.context.collection.objects.link(ob)
    names = list(MATS.keys())
    for nme in names:
        me.materials.append(MATS[nme])
    mi = [names.index(m) for m in fmats]
    me.polygons.foreach_set('material_index', mi)
    # make normals point outwards
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    return ob


def cut_arches(body):
    cutters = []
    for (y, r) in [(SF, 0.378), (SR, 0.383)]:
        for sgn in (1, -1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=0.8,
                                                location=(sgn * 0.90, y, WR + 0.01),
                                                rotation=(0, math.pi / 2, 0))
            c = bpy.context.active_object
            c.data.materials.append(MATS['black_matte'])
            cutters.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in cutters[1:]:
        c.select_set(True)
    cutters[0].select_set(True)
    bpy.context.view_layer.objects.active = cutters[0]
    bpy.ops.object.join()
    cut = bpy.context.active_object
    mod = body.modifiers.new('arch', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.object = cut; mod.solver = 'EXACT'
    mod.material_mode = 'TRANSFER'
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier='arch')
    bpy.data.objects.remove(cut, do_unlink=True)


# ---------------------------------------------------------------- decals
BVH = None

def ray_dir(view):
    return {'front': ((0, 6, 0), (0, -1, 0)), 'rear': ((0, -6, 0), (0, 1, 0)),
            'right': ((6, 0, 0), (-1, 0, 0)), 'left': ((-6, 0, 0), (1, 0, 0))}[view]


def to3(view, a, b):
    if view in ('front', 'rear'):
        return a, b       # (x, z)
    return a, b           # (y, z)


def project(view, a, b, off):
    o, d = ray_dir(view)
    if view in ('front', 'rear'):
        org = Vector((a, o[1], b))
    else:
        org = Vector((o[0], a, b))
    hit, nrm, _, _ = BVH.ray_cast(org, Vector(d), 20)
    if hit is None:
        return None
    if nrm.dot(Vector(d)) > 0:
        nrm = -nrm
    return hit + nrm * off


def rounded_poly(pts, r=0.02, n=4):
    """round the corners of a closed polygon"""
    P = [np.array(p, float) for p in pts]
    out = []
    N = len(P)
    for i in range(N):
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]
        u = a - b; v = c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        rr = min(r, lu * 0.45, lv * 0.45)
        p0 = b + u / lu * rr; p1 = b + v / lv * rr
        for k in range(n + 1):
            t = k / n
            out.append(tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p1))
    return out


def rrect(cx, cy, w, h, r, n=5):
    return rounded_poly([(cx - w/2, cy - h/2), (cx + w/2, cy - h/2), (cx + w/2, cy + h/2), (cx - w/2, cy + h/2)], r, n)


def decal(name, view, outline, material, off=0.003, thick=0.0, cuts=3, mirror=True):
    objs = []
    views = [view]
    if mirror:
        views.append({'front': 'front', 'rear': 'rear', 'right': 'left', 'left': 'right'}[view])
    for vi, vw in enumerate(views):
        flip = vi == 1
        pts = [(-a, b) if (flip and view in ('front', 'rear')) else (a, b) for (a, b) in outline]
        bm = bmesh.new()
        vs = []
        for (a, b) in pts:
            vs.append(bm.verts.new((a, b, 0)))
        f = bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='BEAUTY')
        if cuts:
            bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
        bad = []
        for v in bm.verts:
            p = project(vw, v.co.x, v.co.y, off)
            if p is None:
                bad.append(v)
            else:
                v.co = p
        if bad:
            bmesh.ops.delete(bm, geom=bad, context='VERTS')
        bm.normal_update()
        o, d = ray_dir(vw)
        avg = Vector((0, 0, 0))
        for fc in bm.faces:
            avg += fc.normal
        if avg.dot(Vector(d)) > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        me.materials.append(MATS[material])
        if thick:
            m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = thick; m.offset = 1.0
        objs.append(ob)
    return objs


def ring_decal(name, view, outer, inner, material, off=0.004, thick=0.012, mirror=True):
    """a frame between two loops with equal point counts"""
    objs = []
    views = [view] + ([{'front': 'front', 'rear': 'rear', 'right': 'left', 'left': 'right'}[view]] if mirror else [])
    for vi, vw in enumerate(views):
        flip = vi == 1 and view in ('front', 'rear')
        bm = bmesh.new()
        A = [bm.verts.new(((-a if flip else a), b, 0)) for (a, b) in outer]
        B = [bm.verts.new(((-a if flip else a), b, 0)) for (a, b) in inner]
        n = len(A)
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        for v in bm.verts:
            p = project(vw, v.co.x, v.co.y, off)
            if p is not None:
                v.co = p
        bm.normal_update()
        o, d = ray_dir(vw)
        avg = Vector()
        for fc in bm.faces:
            avg += fc.normal
        if avg.dot(Vector(d)) > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
        me.materials.append(MATS[material])
        if thick:
            m = ob.modifiers.new('s', 'SOLIDIFY'); m.thickness = thick; m.offset = 1.0
        objs.append(ob)
    return objs


def resample(loop, n):
    P = np.array(loop + [loop[0]], float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, d[-1], n, endpoint=False)
    return [tuple(x) for x in np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]]


def add_details(res):
    # --- kidney grille: two tall rounded shapes next to each other
    for side in (1,):
        outer = resample(rounded_poly([(0.035, 0.47), (0.30, 0.475), (0.325, 0.69), (0.05, 0.705)], 0.05, 6), 64)
        inner = resample(rounded_poly([(0.055, 0.49), (0.28, 0.495), (0.302, 0.672), (0.068, 0.684)], 0.04, 6), 64)
        ring_decal('grille_frame', 'front', outer, inner, 'chrome', off=0.004, thick=0.018)
        decal('grille_mesh', 'front', inner, 'black_matte', off=0.003, cuts=4)
        for i in range(8):
            x = 0.075 + i * 0.029
            decal('grille_slat', 'front', [(x - 0.005, 0.50), (x + 0.005, 0.50), (x + 0.006, 0.675), (x - 0.004, 0.675)],
                  'black_gloss', off=0.004, thick=0.012, cuts=2)
    # --- headlights (slim, angular)
    hl = rounded_poly([(0.40, 0.655), (0.47, 0.715), (0.66, 0.735), (0.82, 0.722), (0.865, 0.69),
                       (0.83, 0.655), (0.64, 0.64), (0.47, 0.628)], 0.018, 4)
    decal('headlight', 'front', hl, 'lamp_inner', off=0.004, thick=0.006, cuts=4)
    drl = rounded_poly([(0.46, 0.703), (0.66, 0.722), (0.82, 0.711), (0.835, 0.70), (0.66, 0.709), (0.47, 0.692)], 0.004, 2)
    decal('drl', 'front', drl, 'light_white', off=0.012, cuts=2)
    for cx in (0.56, 0.70):
        decal('projector', 'front', resample(rrect(cx, 0.675, 0.07, 0.04, 0.019, 6), 28), 'chrome', off=0.011, cuts=2)
        decal('projector_lens', 'front', resample(rrect(cx, 0.675, 0.045, 0.026, 0.012, 6), 28), 'light_white', off=0.013, cuts=1)
    # --- bumper: lower intakes, splitter, plate
    decal('intake_c', 'front', rounded_poly([(-0.36, 0.23), (0.36, 0.23), (0.40, 0.345), (-0.40, 0.345)], 0.03, 4),
          'black_matte', off=0.003, cuts=3, mirror=False)
    decal('intake_s', 'front', rounded_poly([(0.62, 0.24), (0.79, 0.24), (0.81, 0.46), (0.74, 0.47), (0.64, 0.36)], 0.025, 4),
          'black_matte', off=0.003, cuts=3)
    decal('curtain', 'front', rounded_poly([(0.805, 0.30), (0.84, 0.30), (0.845, 0.52), (0.815, 0.52)], 0.01, 2),
          'black_gloss', off=0.003, cuts=2)
    decal('splitter', 'front', rounded_poly([(0.0, 0.155), (0.84, 0.16), (0.86, 0.205), (0.0, 0.20)], 0.01, 2),
          'black_gloss', off=0.004, thick=0.03, cuts=3)
    decal('plate_f', 'front', [(-0.26, 0.38), (0.26, 0.38), (0.26, 0.49), (-0.26, 0.49)], 'plate', off=0.008, cuts=2, mirror=False)
    # --- rear lights (L shape), diffuser, exhausts, plate
    tl = rounded_poly([(0.46, 0.855), (0.86, 0.905), (0.93, 0.86), (0.92, 0.79), (0.84, 0.79), (0.80, 0.84), (0.47, 0.82)], 0.015, 4)
    decal('taillight', 'rear', tl, 'light_red', off=0.004, thick=0.008, cuts=4)
    decal('tail_bar', 'rear', [(0.0, 0.83), (0.46, 0.835), (0.46, 0.85), (0.0, 0.845)], 'black_gloss', off=0.003, cuts=2)
    decal('diffuser', 'rear', rounded_poly([(0.0, 0.17), (0.72, 0.17), (0.78, 0.36), (0.0, 0.36)], 0.03, 4),
          'black_matte', off=0.003, cuts=3)
    for k in range(4):
        decal('fin', 'rear', [(0.08 + k * 0.17, 0.17), (0.095 + k * 0.17, 0.17), (0.095 + k * 0.17, 0.25), (0.08 + k * 0.17, 0.25)],
              'black_gloss', off=0.003, thick=0.05, cuts=1)
    decal('plate_r', 'rear', [(-0.26, 0.60), (0.26, 0.60), (0.26, 0.71), (-0.26, 0.71)], 'plate', off=0.008, cuts=2, mirror=False)
    # --- sides: skirts, gills, door lines, handles
    decal('skirt', 'right', rounded_poly([(SR + 0.42, 0.15), (SF - 0.42, 0.15), (SF - 0.42, 0.26), (SR + 0.42, 0.25)], 0.02, 2),
          'black_gloss', off=0.004, thick=0.02, cuts=3)
    decal('gill', 'right', rounded_poly([(1.00, 0.57), (1.08, 0.58), (1.04, 0.70), (0.98, 0.69)], 0.01, 2),
          'black_gloss', off=0.003, thick=0.006, cuts=2)
    for (y0, y1) in [(0.975, 0.985)]:
        decal('door_line', 'right', [(y0, 0.27), (y1, 0.27), (y1 + 0.02, 0.90), (y0 + 0.02, 0.90)], 'black_matte', off=0.002, cuts=2)
    decal('door_line', 'right', [(-0.46, 0.27), (-0.45, 0.27), (-0.47, 0.95), (-0.48, 0.95)], 'black_matte', off=0.002, cuts=2)
    decal('door_line', 'right', [(-0.46, 0.265), (0.985, 0.265), (0.985, 0.275), (-0.46, 0.275)], 'black_matte', off=0.002, cuts=2)
    decal('handle', 'right', resample(rrect(-0.20, 0.865, 0.17, 0.035, 0.016, 5), 32), 'chrome', off=0.003, thick=0.012, cuts=2)


def solid(name, verts, faces, material):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    me.materials.append(MATS[material])
    return ob


def add_parts(res):
    # exhaust tips: two pairs
    objs = []
    for sx in (1, -1):
        for x in (0.40, 0.535):
            p = project('rear', sx * x, 0.26, 0.0)
            yb = p.y if p else -2.35
            bpy.ops.mesh.primitive_cylinder_add(vertices=24 * res, radius=0.045, depth=0.16, end_fill_type='NOTHING',
                                                location=(sx * x, yb - 0.02, 0.26), rotation=(math.pi / 2, 0, 0))
            t = bpy.context.active_object; t.data.materials.append(MATS['chrome'])
            m = t.modifiers.new('s', 'SOLIDIFY'); m.thickness = 0.006
            bpy.ops.mesh.primitive_circle_add(vertices=24 * res, radius=0.04, fill_type='NGON',
                                              location=(sx * x, yb + 0.02, 0.26), rotation=(math.pi / 2, 0, 0))
            c = bpy.context.active_object; c.data.materials.append(MATS['black_matte'])
            objs += [t, c]
    # mirrors
    for sx in (1, -1):
        y0 = 0.93; z0 = ZS(y0) + 0.10; x0 = sx * (W(y0) + 0.10)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16 * res, ring_count=10 * res, radius=1, location=(x0, y0, z0))
        mo = bpy.context.active_object
        mo.scale = (0.115, 0.06, 0.05); mo.rotation_euler = (0, sx * 0.12, sx * 0.25)
        bm = bmesh.new(); bm.from_mesh(mo.data)
        for v in bm.verts:      # teardrop: flat at the back, pointed at the front
            if v.co.y > 0:
                v.co.y *= 1.6; v.co.x *= 1 - 0.25 * v.co.y; v.co.z *= 1 - 0.2 * v.co.y
            else:
                v.co.y *= 0.45
        bm.to_mesh(mo.data); bm.free()
        mo.data.materials.append(MATS['paint'])
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * (W(y0) + 0.025), y0 + 0.01, z0 - 0.035))
        arm = bpy.context.active_object
        arm.scale = (0.08, 0.035, 0.02); arm.data.materials.append(MATS['black_gloss'])
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x0, y0 - 0.029, z0))
        gl = bpy.context.active_object; gl.rotation_euler = (math.pi / 2, 0, 0)
        gl.scale = (0.2, 0.085, 1); gl.data.materials.append(MATS['glass'])
        objs += [mo, arm, gl]
    # rear lip spoiler (black gloss, sits on the trunk edge)
    p = project('rear', 0.0, 0.97, 0.0)
    ys = (p.y if p else -2.3) + 0.04
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, ys - 0.03, 0.995))
    sp = bpy.context.active_object; sp.scale = (1.22, 0.085, 0.014); sp.rotation_euler = (-0.18, 0, 0)
    bv = sp.modifiers.new('b', 'BEVEL'); bv.width = 0.008; bv.segments = 2
    sp.data.materials.append(MATS['black_gloss'])
    objs.append(sp)
    return objs


# ---------------------------------------------------------------- wheel
def lathe(name, prof_pts, segs, material, axis_x=True, close=False, urep=1.0):
    verts, faces = [], []
    n = len(prof_pts)
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        for (r, x) in prof_pts:
            verts.append((x, r * ca, r * sa))
    for i in range(segs):
        i2 = (i + 1) % segs
        for j in range(n - 1 + (1 if close else 0)):
            j2 = (j + 1) % n
            faces.append((i * n + j, i * n + j2, i2 * n + j2, i2 * n + j))
    ob = solid(name, verts, faces, material)
    # texture coordinates: u around the wheel, v along the profile
    uv = ob.data.uv_layers.new(name='UVMap')
    for poly in ob.data.polygons:
        idxs = [ob.data.loops[li].vertex_index for li in poly.loop_indices]
        cols = [v // n for v in idxs]
        wrap = max(cols) == segs - 1 and min(cols) == 0
        for li, v in zip(poly.loop_indices, idxs):
            i, j = v // n, v % n
            u = (segs if (wrap and i == 0) else i) / segs
            uv.data[li].uv = (u * urep, j / (n - 1 + (1 if close else 0)))
    return ob


def build_wheel(res):
    segs = 48 * res
    parts = []
    tire = [(0.243, -0.122), (0.29, -0.134), (0.325, -0.131), (0.341, -0.112), (0.345, -0.08),
            (0.346, 0.0), (0.345, 0.08), (0.341, 0.112), (0.325, 0.131), (0.29, 0.134), (0.243, 0.122)]
    parts.append(lathe('tire', tire, segs, 'tire', urep=24))
    barrel = [(0.243, 0.112), (0.236, 0.10), (0.232, 0.06), (0.232, -0.10), (0.24, -0.118)]
    parts.append(lathe('barrel', barrel, segs, 'rim'))
    lip = [(0.243, 0.113), (0.226, 0.112), (0.222, 0.104)]
    parts.append(lathe('lip', lip, segs, 'rim'))
    # hub
    hub = [(0.0, 0.085), (0.035, 0.085), (0.05, 0.078), (0.075, 0.062), (0.075, 0.03)]
    parts.append(lathe('hub', hub, segs // 2, 'rim'))
    # spokes: 5 doubles, slightly dished (outer end further out)
    verts, faces = [], []
    for i in range(10):
        c = 2 * math.pi * (i // 2) / 5
        sg = 1 if i % 2 else -1
        for (r, ang, w, x) in [(0.066, c + sg * 0.11, 0.020, 0.070),
                               (0.14, c + sg * 0.135, 0.016, 0.085), (0.226, c + sg * 0.17, 0.019, 0.104)]:
            cy, cz = r * math.cos(ang), r * math.sin(ang)
            ty, tz = -math.sin(ang), math.cos(ang)
            for (dw, dx) in [(-w, 0), (w, 0), (w * 0.8, -0.03), (-w * 0.8, -0.03)]:
                verts.append((x + dx, cy + ty * dw, cz + tz * dw))
        b0 = i * 12
        for s in range(2):
            for e in range(4):
                a = b0 + s * 4 + e; b = b0 + s * 4 + (e + 1) % 4
                faces.append((a, b, b + 4, a + 4))
    parts.append(solid('spokes', verts, faces, 'rim'))
    # brake disc
    disc = [(0.08, 0.0), (0.185, 0.0), (0.185, -0.032), (0.08, -0.032)]
    d = lathe('disc', disc, segs, 'disc', close=True)
    # caliper (does not spin)
    cv, cf = [], []
    ang0, ang1 = math.radians(95), math.radians(150)
    ns = 8
    for i in range(ns + 1):
        a = ang0 + (ang1 - ang0) * i / ns
        for (r, x) in [(0.145, -0.055), (0.205, -0.055), (0.205, 0.035), (0.145, 0.035)]:
            cv.append((x, r * math.cos(a), r * math.sin(a)))
    for i in range(ns):
        for e in range(4):
            a = i * 4 + e; b = i * 4 + (e + 1) % 4
            cf.append((a, b, b + 4, a + 4))
    cf.append((0, 1, 2, 3)); cf.append(tuple(ns * 4 + k for k in (3, 2, 1, 0)))
    cal = solid('Caliper', cv, cf, 'caliper')
    return parts + [d], cal


# ---------------------------------------------------------------- assembly
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = name; ob.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


def clean_materials(ob):
    """drop unused material slots"""
    used = sorted(set(p.material_index for p in ob.data.polygons))
    keep = [ob.data.materials[i] for i in used]
    remap = {old: new for new, old in enumerate(used)}
    idx = [remap[p.material_index] for p in ob.data.polygons]
    ob.data.materials.clear()
    for m in keep:
        ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index', idx)


def smooth_shade(ob, angle=38):
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.data.set_sharp_from_angle(angle=math.radians(angle))


def top_uv(ob):
    """planar texture coordinates seen from above, in metres (for the carbon roof)"""
    me = ob.data
    uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co.x, co.y)


def build(res):
    global BVH
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_materials()
    body = build_body(res)
    cut_arches(body)
    deps = bpy.context.evaluated_depsgraph_get()
    BVH = BVHTree.FromObject(body, deps)
    add_details(res)
    parts = add_parts(res)
    smooth_shade(body, 40)
    others = [o for o in bpy.context.scene.objects if o is not body and o.type == 'MESH']
    for o in others:
        for p in o.data.polygons:
            p.use_smooth = True
    body = join([body] + others, 'Body')
    smooth_shade(body, 40)
    clean_materials(body)
    top_uv(body)
    wparts, cal = build_wheel(res)
    wheel = join(wparts, 'Wheel')
    smooth_shade(wheel, 50)
    smooth_shade(cal, 30)
    return body, wheel, cal


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    body, wheel, cal = build(RES)
    tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
    wt = sum(len(p.vertices) - 2 for p in wheel.data.polygons)
    print('BODY TRIS', tris, 'WHEEL TRIS', wt, 'MATS', [m.name for m in body.data.materials])
    if RES == 1:
        lod = body.copy(); lod.data = body.data.copy(); lod.name = 'BodyLOD'
        bpy.context.collection.objects.link(lod)
        dm = lod.modifiers.new('d', 'DECIMATE'); dm.ratio = 0.42
        bpy.context.view_layer.objects.active = lod
        bpy.ops.object.modifier_apply(modifier='d')
        print('LOD TRIS', sum(len(p.vertices) - 2 for p in lod.data.polygons))
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'falke_gt.glb'), export_format='GLB',
                                  use_selection=True, export_apply=True, export_yup=True,
                                  export_draco_mesh_compression_enable=False)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'falke_gt_game.blend'))
    else:
        # place four wheels for the picture
        wheels = []
        for (y, x) in [(SF, TRACK_F), (SR, TRACK_R)]:
            for sx in (1, -1):
                for src in (wheel, cal):
                    o = src.copy(); o.data = src.data
                    bpy.context.collection.objects.link(o)
                    o.location = (sx * x, y, WR); o.scale = (sx, 1, 1)
                    if src is cal and sx < 0:
                        pass
        wheel.hide_render = True; wheel.hide_viewport = True
        cal.hide_render = True; cal.hide_viewport = True
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'falke_gt_render.blend'))
