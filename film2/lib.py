# Библиотека персонажей и материалов: всё процедурное, поза считается из времени t (сек).
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

TAU = math.tau
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- математика анимации ----------
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ss(t, a, b):
    x = clamp((t - a) / (b - a)) if b != a else float(t >= a)
    return x * x * x * (x * (6 * x - 15) + 10)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def pop(t, a, d=.6, over=1.9):
    """пружинное появление 0→1 с перелётом"""
    x = clamp((t - a) / d)
    if x <= 0: return 0.
    if x >= 1: return 1.
    c1 = over; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def bump(t, a, b, c, d): return ss(t, a, b) * (1 - ss(t, c, d))
def keys(t, *kv):
    """keys(t,(t0,v0),(t1,v1),...) — плавная интерполяция между позами"""
    if t <= kv[0][0]: return kv[0][1]
    for (a, va), (b, vb) in zip(kv, kv[1:]):
        if t <= b:
            k = ss(t, a, b)
            return vlerp(va, vb, k) if isinstance(va, (tuple, list)) else lerp(va, vb, k)
    return kv[-1][1]
def blink(t, seed=0):
    """0 открыто … 1 закрыто"""
    r = random.Random(seed); T = 2.6 + r.random() * 1.2; ph = r.random() * T
    x = (t + ph) % T
    v = max(0, 1 - abs(x - .09) / .09)
    if r.random() > .5: v = max(v, 1 - abs(x - .33) / .08)
    return v

def hexc(h, a=1.):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (a,)

# ---------- ноды ----------
class NT:
    """тонкая обёртка для быстрого набора шейдеров"""
    def __init__(s, tree): s.t = tree; s.n = tree.nodes; s.l = tree.links; s.x = 0
    def node(s, kind, inputs=None, **attrs):
        n = s.n.new(kind); s.x += 180; n.location = (s.x, 0)
        for k, v in attrs.items(): setattr(n, k, v)
        for k, v in (inputs or {}).items():
            sock = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
            else: sock.default_value = v
        return n
    def math(s, op, a, b=0., c=0., cl=False):
        n = s.n.new('ShaderNodeMath'); n.operation = op; n.use_clamp = cl
        for i, v in enumerate((a, b, c)):
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    def ramp(s, fac, stops, interp='EASE'):
        n = s.n.new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops):
            e.position = p; e.color = c if len(c) == 4 else (*c, 1)
        s.l.new(fac, n.inputs[0]); return n.outputs[0]
    def mix(s, f, a, b, blend='MIX'):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend; n.clamp_factor = True
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[2]
    def shmix(s, f, a, b):
        n = s.n.new('ShaderNodeMixShader')
        if isinstance(f, bpy.types.NodeSocket): s.l.new(f, n.inputs[0])
        else: n.inputs[0].default_value = f
        s.l.new(a, n.inputs[1]); s.l.new(b, n.inputs[2]); return n.outputs[0]
    def val(s, v, name):
        n = s.n.new('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
    def rgb(s, c, name):
        n = s.n.new('ShaderNodeRGB'); n.name = name; n.outputs[0].default_value = c; return n.outputs[0]

def new_mat(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    m.node_tree.nodes.clear()
    return m, NT(m.node_tree)
def finish(m, nt, shader):
    o = nt.n.new('ShaderNodeOutputMaterial'); nt.l.new(shader, o.inputs[0]); return m
def setv(m, name, v): m.node_tree.nodes[name].outputs[0].default_value = v

def gummy(name, base, deep, rim, alpha=.62, sss=.35, rough=.22, film=280., spots=0., glow=0.):
    """желейная мембрана: центр полупрозрачный, край плотный и светящийся"""
    m, n = new_mat(name)
    lw = n.node('ShaderNodeLayerWeight', {'Blend': .42}).outputs['Facing']
    col = n.ramp(lw, [(0., deep), (.45, base), (1., rim)])
    tc = n.node('ShaderNodeTexCoord').outputs['Object']
    if spots:
        vo = n.node('ShaderNodeTexVoronoi', {'Vector': tc, 'Scale': 5.5, 'Randomness': .9})
        f = n.math('MULTIPLY', n.math('SUBTRACT', .24, vo.outputs['Distance'], cl=True), 9 * spots, cl=True)
        col = n.mix(f, col, rim)
    nz = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 7., 'Detail': 3.})
    bp = n.node('ShaderNodeBump', {'Strength': .06, 'Distance': .1, 'Height': nz.outputs[0]})
    k = n.val(1., 'dense'); g = n.val(glow, 'glow'); tint = n.rgb((0, 0, 0, 1), 'tint'); tf = n.val(0., 'tintf')
    col = n.mix(tf, col, tint)
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': rough, 'Subsurface Weight': sss,
        'Subsurface Radius': (.6, .35, .3), 'Subsurface Scale': .25, 'Coat Weight': .6, 'Coat Roughness': .08,
        'Thin Film Thickness': film, 'Thin Film IOR': 1.35, 'Normal': bp.outputs[0], 'Emission Color': col})
    e = n.math('ADD', n.math('MULTIPLY', n.math('POWER', lw, 2.2), .55), g)
    n.l.new(e, p.inputs['Emission Strength'])
    a = n.ramp(lw, [(0., (alpha,) * 3), (.55, (min(1, alpha + .22),) * 3), (.9, (1, 1, 1))])
    a = n.math('MULTIPLY', a, k, cl=True)
    n.l.new(a, p.inputs['Alpha'])
    return finish(m, n, p.outputs[0])

def solid(name, col, rough=.35, sss=0., emit=0., coat=.3, metal=0., alpha=1.):
    m, n = new_mat(name); c = n.rgb(col, 'col'); e = n.val(emit, 'emit'); al = n.val(alpha, 'alpha')
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Scale': .15,
        'Coat Weight': coat, 'Coat Roughness': .1, 'Metallic': metal, 'Emission Color': c, 'Emission Strength': e, 'Alpha': al})
    return finish(m, n, p.outputs[0])
def emitm(name, col, strength=1., alpha=1.):
    m, n = new_mat(name)
    e = n.node('ShaderNodeEmission', {'Color': n.rgb(col, 'col'), 'Strength': n.val(strength, 'emit')})
    tr = n.node('ShaderNodeBsdfTransparent'); al = n.val(alpha, 'alpha')
    return finish(m, n, n.shmix(al, tr.outputs[0], e.outputs[0]))
def bubblem(name, col=(.75, .95, 1, 1), film=420.):
    m, n = new_mat(name)
    lw = n.node('ShaderNodeLayerWeight', {'Blend': .35}).outputs['Facing']
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': .03, 'Coat Weight': 1., 'Thin Film Thickness': film,
        'Thin Film IOR': 1.4, 'Emission Color': col, 'Emission Strength': n.math('MULTIPLY', n.math('POWER', lw, 2.5), 1.3),
        'Alpha': n.math('ADD', n.math('MULTIPLY', n.math('POWER', lw, 1.8), .85), .07, cl=True)})
    return finish(m, n, p.outputs[0])
def eyem(name, iris):
    """глаз: зрачок смотрит в -Y локальных координат"""
    m, n = new_mat(name)
    tc = n.node('ShaderNodeTexCoord').outputs['Object']
    nv = n.node('ShaderNodeVectorMath', {0: tc}, operation='NORMALIZE').outputs[0]
    d = n.node('ShaderNodeVectorMath', {0: nv, 1: (0, -1, 0)}, operation='DOT_PRODUCT').outputs['Value']
    ang = n.math('ARCCOSINE', d); sz = n.val(1., 'pupil'); ang = n.math('DIVIDE', ang, sz)
    ang = n.math('MULTIPLY', ang, 1 / 1.4, cl=True)
    dk = tuple(c * .25 for c in iris[:3]) + (1,)
    c = n.ramp(ang, [(0., (.004, .004, .008, 1)), (.30, (.004, .004, .008, 1)), (.325, dk), (.42, iris), (.50, dk), (.525, (.93, .95, .97, 1)), (1., (.93, .95, .97, 1))], 'LINEAR')
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .06, 'Coat Weight': 1., 'Emission Color': c, 'Emission Strength': .22})
    return finish(m, n, p.outputs[0])
def mouthm(name):
    m, n = new_mat(name); uv = n.node('ShaderNodeUVMap').outputs[0]
    sx = n.node('ShaderNodeSeparateXYZ', {0: uv})
    x = n.math('SUBTRACT', sx.outputs[0], .5); y = sx.outputs[1]
    r = n.math('ADD', n.math('POWER', n.math('ABSOLUTE', n.math('MULTIPLY', x, 2.4)), 2.), n.math('POWER', n.math('ABSOLUTE', n.math('SUBTRACT', y, 1.05)), 2.))
    f = n.math('LESS_THAN', r, .30)
    f = n.math('MULTIPLY', f, n.val(1., 'tongue'))
    c = n.mix(f, (.035, .004, .012, 1), (.85, .13, .17, 1))
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .3, 'Emission Color': c, 'Emission Strength': .25})
    return finish(m, n, p.outputs[0])

# ---------- геометрия ----------
def mesh_obj(name, V, F, mat=None, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist() if hasattr(V, 'tolist') else V, [], F)
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def upd(o, V):
    o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()
def empty(name, parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
_ico = {}
def ico(sub):
    if sub not in _ico:
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        bm.verts.ensure_lookup_table()
        _ico[sub] = (np.array([v.co[:] for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    return _ico[sub]
def ball(name, r, mat, parent=None, loc=(0, 0, 0), sub=4, scale=(1, 1, 1)):
    V, F = ico(sub); o = mesh_obj(name, V * r * np.array(scale), F, mat, parent); o.location = loc; return o

def tube_faces(K, R, off=0):
    F = []
    for i in range(K - 1):
        for j in range(R):
            a = i * R + j; b = i * R + (j + 1) % R
            F.append((off + a, off + b, off + b + R, off + a + R))
    c0 = off + K * R; c1 = c0 + 1
    for j in range(R):
        F.append((c0, off + (j + 1) % R, off + j)); F.append((c1, off + (K - 1) * R + j, off + (K - 1) * R + (j + 1) % R))
    return F
def tube_verts(P, rad, R):
    """P (K,3), rad (K,) → кольца вдоль пути, рамка параллельного переноса"""
    P = np.asarray(P, float); K = len(P)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    up = np.array([0, 1., 0]) if abs(T[0][1]) < .9 else np.array([1., 0, 0])
    N = np.zeros_like(P); v = up - T[0] * up.dot(T[0]); N[0] = v / np.linalg.norm(v)
    for i in range(1, K):
        v = N[i - 1] - T[i] * N[i - 1].dot(T[i]); N[i] = v / (np.linalg.norm(v) + 1e-9)
    B = np.cross(T, N); a = np.arange(R) / R * TAU
    ring = N[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]
    V = P[:, None] + ring * np.asarray(rad)[:, None, None]
    return np.vstack([V.reshape(-1, 3), P[:1], P[-1:]])
class Tube:
    def __init__(s, name, K, R, mat, parent=None):
        s.K, s.R = K, R
        s.o = mesh_obj(name, np.zeros((K * R + 2, 3)), tube_faces(K, R), mat, parent)
    def set(s, P, rad):
        if np.isscalar(rad): rad = np.full(s.K, rad)
        upd(s.o, tube_verts(P, rad, s.R))

def spline(P, n):
    """Катмулл—Ром через точки"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); m = len(P) - 1
    u = np.linspace(0, m, n); i = np.minimum(u.astype(int), m - 1); f = (u - i)[:, None]
    p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)

# ---------- лицо ----------
EYES = []
class Eye:
    def __init__(s, name, r, iris, lid_mat, parent):
        s.r = r; s.root = empty(name, parent); EYES.append(s)
        s.ball = ball(name + '_b', r, eyem(name + '_m', iris), s.root, sub=4)
        s.spark = ball(name + '_s', r * .17, emitm(name + '_sm', (1, 1, 1, 1), 3.), s.root, sub=2)
        s.spark2 = ball(name + '_s2', r * .08, emitm(name + '_sm2', (1, 1, 1, 1), 2.), s.root, sub=2)
        V, F = ico(4); keep = [f for f in F if min(V[list(f)][:, 2]) > -.02]
        idx = sorted({i for f in keep for i in f}); mp = {a: b for b, a in enumerate(idx)}
        H = V[idx] * r * 1.07; FF = [tuple(mp[i] for i in f) for f in keep]
        s.up = mesh_obj(name + '_u', H, FF, lid_mat, s.root); s.dn = mesh_obj(name + '_d', H * np.array([1, 1, -1]), [f[::-1] for f in FF], lid_mat, s.root)
    def set(s, look=(0, 0), close=0., squint=0., pupil=1., brow=0.):
        # look: x вправо (в кадре), y вверх; close 0..1
        yaw = look[0] * .62; pit = look[1] * .5
        s.ball.rotation_euler = Euler((-pit, 0, yaw)); setv(s.ball.data.materials[0], 'pupil', pupil)
        for sp, a, b in ((s.spark, -.36, .42), (s.spark2, .30, -.26)):
            d = Vector((a + look[0] * .22, -1, b + look[1] * .18)).normalized(); sp.location = d * s.r * 1.0
        c = max(close, squint * .45)
        s.up.rotation_euler = Euler((lerp(-1.25, .02, max(close, squint * .28)), brow, 0))
        s.dn.rotation_euler = Euler((lerp(1.25, -.02, c), 0, 0))
class Mouth:
    NU, NV = 25, 9
    def __init__(s, name, parent, line=.028):
        s.line = line; NU, NV = s.NU, s.NV
        F = [(i * NV + j, (i + 1) * NV + j, (i + 1) * NV + j + 1, i * NV + j + 1) for i in range(NU - 1) for j in range(NV - 1)]
        s.o = mesh_obj(name, np.zeros((NU * NV, 3)), F, mouthm(name + '_m'), parent)
        uv = s.o.data.uv_layers.new(name='UVMap'); u = np.repeat(np.linspace(0, 1, NU), NV); v = np.tile(np.linspace(0, 1, NV), NU)
        li = np.zeros(len(s.o.data.loops), int); s.o.data.loops.foreach_get('vertex_index', li)
        uv.data.foreach_set('uv', np.stack([u[li], v[li]], 1).ravel())
    def set(s, proj, x=0., z=0., w=.3, open=0., smile=.5):
        u = np.linspace(-1, 1, s.NU); v = np.linspace(0, 1, s.NV)
        env = np.sqrt(np.clip(1 - u ** 2, 0, 1)); mid = z + smile * w * .55 * (u ** 2 - .5)
        th = s.line * (.35 + .65 * env)
        top = mid + th - open * w * .10 * env; bot = mid - th - open * w * 1.05 * env
        X = np.repeat(x + u * w, s.NV); Z = (top[:, None] * (1 - v) + bot[:, None] * v).ravel()
        upd(s.o, proj(X, Z)); setv(s.o.data.materials[0], 'tongue', 1. if open > .18 else 0.)

# ---------- персонажи ----------
class Critter:
    """общая часть: корень, проекция лица на тело, глаза"""
    def base(s, name, parent=None):
        s.name = name; s.root = empty(name, parent)
    def pose(s, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.):
        s.root.location = loc; s.root.rotation_euler = Euler(rot)
        s.root.scale = (scale,) * 3 if np.isscalar(scale) else scale
    def show(s, v):
        for o in [s.root, *s.root.children_recursive]: o.hide_render = not v
    def make_proj(s, V, F, off=.02):
        bvh = BVHTree.FromPolygons(V.tolist(), F)
        def one(x, z):
            h = bvh.ray_cast(Vector((x, -20, z)), Vector((0, 1, 0)))
            return None if h[0] is None else h[0].y
        def proj(X, Z):
            out = np.zeros((len(X), 3)); last = 0.
            for i, (x, z) in enumerate(zip(X, Z)):
                y = one(float(x), float(z)); last = y if y is not None else last
                out[i] = (x, last - off, z)
            return out
        s.proj = proj

class Archaeon(Critter):
    """асгард-архея: мягкое тело + длинные щупальца-протрузии"""
    def __init__(s, name, base='#ff5d8f', deep='#7a1fa2', rim='#ffc2dd', iris='#1fb6c9', n_arm=9, size=(1., .92, 1.08), voxel=.021, seed=1, alpha=.62, eye=.27, spots=.7, arm_len=1.25, dna=True, sub=5):
        s.base(name); s.size = np.array(size); s.seed = seed; r = random.Random(seed)
        s.mat = gummy(name + '_mat', hexc(base), hexc(deep), hexc(rim), alpha=alpha, spots=spots)
        s.lid = solid(name + '_lid', hexc(base), rough=.3, sss=.3, emit=.12)
        s.D, s.F = ico(sub); s.nb = len(s.D); s.K, s.R = 22, 10
        F = list(s.F); s.arms = []
        for i in range(n_arm):
            F += tube_faces(s.K, s.R, s.nb + i * (s.K * s.R + 2))
            a = i / n_arm * TAU + r.uniform(-.12, .12)
            s.arms.append(dict(a=a, dep=r.uniform(-.25, .55), L=arm_len * r.uniform(.8, 1.25), ph=r.random() * TAU, k=r.uniform(3.2, 5.), c=r.uniform(-.7, .7), r=r.uniform(.085, .13)))
        s.body = mesh_obj(name + '_body', np.zeros((s.nb + n_arm * (s.K * s.R + 2), 3)), F, s.mat, s.root)
        md = s.body.modifiers.new('rm', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel; md.use_smooth_shade = True
        sm = s.body.modifiers.new('sm', 'SMOOTH'); sm.factor = .5; sm.iterations = max(4, int(.26 / voxel))
        s.er = eye
        s.eyes = [Eye(f'{name}_e{i}', eye, hexc(iris), s.lid, s.root) for i in (0, 1)]
        s.mouth = Mouth(name + '_mouth', s.root)
        cheek = emitm(name + '_ck', hexc('#ff8aa8'), .9, .35)
        s.cheeks = [ball(f'{name}_c{i}', 1., cheek, s.root, sub=3) for i in (0, 1)]
        s.dna = None; s.dnak = 1.; s.dnapos = (0, .1, -.62 * size[2])
        if dna:
            s.dna = Tube(name + '_dna', 110, 6, solid(name + '_dnam', hexc('#ffd9f0'), emit=.35), s.root)
            q = np.linspace(0, 1, 110) * TAU
            s.dnaP = np.stack([.30 * np.cos(q) + .07 * np.cos(14 * q), .10 * np.sin(14 * q), .13 * np.sin(q) + .07 * np.sin(14 * q) * np.sin(q)], 1)
    def arm_at(s, deg):
        a = math.radians(deg); return min(range(len(s.arms)), key=lambda i: abs((s.arms[i]['a'] - a + math.pi) % TAU - math.pi))
    def shape(s, D, t, sq=0., bulge=None, wob=1.):
        # sq>0 — приплюснуть, <0 — вытянуть (объём сохраняется)
        S = s.size * np.array([1 + sq * .5, 1 + sq * .5, 1 / (1 + sq * .5) ** 2])
        p = s.seed * 1.7
        w = .035 * np.sin(3 * D[:, 0] + 1.9 * t + p) + .03 * np.sin(4 * D[:, 2] - 2.3 * t + p) + .025 * np.sin(5 * D[:, 1] + 2.7 * D[:, 0] + 1.4 * t)
        P = D * (1 + wob * w)[:, None]
        P[:, 2] -= .10 * (1 - D[:, 2] ** 2) * (D[:, 2] < 0) * 0
        P[:, 0] *= 1 + .10 * np.clip(-D[:, 2], -1, 1)   # грушевидность
        P = P * S
        if bulge is not None:
            for (c, amp, wid) in bulge:
                c = np.array(c); d = np.linalg.norm(P - c, axis=1); n = P / (np.linalg.norm(P, axis=1, keepdims=True) + 1e-9)
                P = P + n * (amp * np.exp(-(d / wid) ** 2))[:, None]
        return P
    def update(s, t, look=(0, 0), close=None, open=0., smile=.7, sq=0., bulge=None, wave=1., arms=None, reach=None, arm_k=1., squint=0., brow=0., pupil=1., face=(0, 0), mw=.26, wob=1., cheek=1., armwid=1.):
        """reach: {i:(точки пути в локальных координатах, k)} — руки, которые тянутся"""
        P = s.shape(s.D, t, sq, bulge, wob); parts = [P]; u = np.linspace(0, 1, s.K)
        for i, a in enumerate(s.arms):
            an = a['a'] + .10 * math.sin(1.1 * t + a['ph'])
            d0 = np.array([math.cos(an), a['dep'], math.sin(an)]); d0 /= np.linalg.norm(d0)
            b = s.shape(d0[None], t, sq, bulge, wob)[0]
            L = a['L'] * arm_k; ph = a['k'] * u * 1.3 - 2.6 * t + a['ph']
            bend = a['c'] * u * 1.3 + wave * .55 * np.sin(ph) * u
            c, sn = np.cos(an + bend), np.sin(an + bend)
            st = np.stack([c, np.full(s.K, a['dep']) * .6 + .25 * np.sin(1.3 * t + a['ph']) * u, sn], 1) * (L / s.K)
            path = b * .80 + np.vstack([np.zeros(3), np.cumsum(st, 0)[:-1]])
            if reach and i in reach:
                Q, k = reach[i]; path = path * (1 - k) + spline(np.vstack([b * .8, np.asarray(Q)]), s.K) * k
            rad = a['r'] * armwid * (1.45 * (1 - u) ** 3 + .62 + .30 * u ** 6 * 1.6) * min(1., arm_k * 1.2)
            rad[-1] *= .55; rad[-2] *= .9
            parts.append(tube_verts(path, rad, s.R))
        V = np.vstack(parts); upd(s.body, V)
        s.make_proj(P, s.F)
        cl = blink(t, s.seed) if close is None else close
        sx, sy, sz = s.size; fx, fz = face; ex = s.er * 1.06
        for i, sg in ((0, -1), (1, 1)):
            q = s.proj([fx * .4 + sg * ex], [fz * .3 + .16 * sz])[0]
            s.eyes[i].root.location = (q[0], q[1] + s.er * .42, q[2])
            s.eyes[i].root.rotation_euler = Euler((0, 0, sg * .10 + fx * .3))
            s.eyes[i].set(look, cl, squint, pupil, brow * sg)
            k = s.proj([fx * .4 + sg * ex * 1.75], [fz * .3 - .13 * sz])[0]
            s.cheeks[i].location = (k[0], k[1] + .035, k[2]); s.cheeks[i].scale = (.13 * cheek + 1e-4, .05, .085 * cheek + 1e-4)
        s.mouth.set(s.proj, fx * .4, fz * .3 - .23 * sz, mw, open, smile)
        if s.dna:
            c, sn = math.cos(.5 * t), math.sin(.5 * t); Q = s.dnaP.copy(); Q[:, 0], Q[:, 1] = Q[:, 0] * c - Q[:, 1] * sn, Q[:, 0] * sn + Q[:, 1] * c
            s.dna.set(Q * s.dnak + np.array(s.dnapos), .024 * s.dnak + 1e-4)

class Bacterium(Critter):
    """бобовидная бактерия со жгутиком; cris>0 — уже митохондрия с кристами"""
    def __init__(s, name, base='#ff9a1f', deep='#d9480f', rim='#ffe08a', iris='#5b3df5', L=1.5, r=.52, seed=3, alpha=.7, eye=.2, flag=True, spots=0., glow=0., hairs=0, cristae=False, legs=0):
        s.base(name); s.L, s.rr, s.seed, s.er = L, r, seed, eye
        s.mat = gummy(name + '_mat', hexc(base), hexc(deep), hexc(rim), alpha=alpha, spots=spots, glow=glow)
        s.lid = solid(name + '_lid', hexc(base), rough=.3, sss=.3, emit=.15)
        s.K, s.R = 40, 28; s.F = tube_faces(s.K, s.R)
        s.body = mesh_obj(name + '_body', np.zeros((s.K * s.R + 2, 3)), s.F, s.mat, s.root)
        sb = s.body.modifiers.new('sd', 'SUBSURF'); sb.levels = sb.render_levels = 1
        s.eyes = [Eye(f'{name}_e{i}', eye, hexc(iris), s.lid, s.root) for i in (0, 1)]
        s.mouth = Mouth(name + '_mouth', s.root, line=.022)
        s.flag = Tube(name + '_fl', 60, 8, solid(name + '_flm', hexc(rim), emit=.25, sss=.2), s.root) if flag else None
        r_ = random.Random(seed); s.hairs = []
        for i in range(hairs):
            s.hairs.append((Tube(f'{name}_h{i}', 8, 6, solid(f'{name}_hm', hexc(rim), emit=.2) if i == 0 else s.hairs[0][0].o.data.materials[0], s.root), r_.uniform(.08, .92), r_.uniform(0, TAU), r_.uniform(.14, .24), r_.random() * TAU))
        s.cr = None
        if cristae:
            # внутренняя мембрана: одна непрерывная складчатая лента, как в учебнике
            m = solid(name + '_cr', hexc('#ffd23f'), emit=.55, rough=.3, sss=.2); m2 = solid(name + '_cr2', hexc('#ff5a1f'), emit=.35, rough=.35)
            s.cr = Tube(name + '_k', 320, 10, m, s.root); s.cr2 = Tube(name + '_k2', 90, 8, m2, s.root)
        else:
            s.nuc = Tube(name + '_nuc', 40, 6, solid(name + '_nucm', hexc('#fff3b0'), emit=.6), s.root)
    def axis(s, t, bend, wig):
        u = np.linspace(-1, 1, s.K); u = np.sign(u) * np.abs(u) ** .86   # гуще к торцам
        ph = u * 2.2 - 5 * t
        return u, np.stack([u * s.L * .5, np.zeros(s.K), bend * (.5 - u ** 2) * .5 + wig * .06 * np.sin(ph)], 1)
    def update(s, t, look=(0, 0), close=None, open=0., smile=.7, bend=.25, wig=1., sq=0., squint=0., brow=0., pupil=1., spin=9., face=0., mw=.17, cris=1., faceup=.1, infl=1.):
        u, A = s.axis(t, bend, wig); rad = s.rr * infl * np.clip(1 - np.abs(u) ** 3.2, 0, 1) ** .5 * (1 + .03 * np.sin(4 * u + 3 * t)) * (1 + sq * .4)
        rad[0] = rad[-1] = s.rr * .10; A[:, 0] *= 1 / (1 + sq * .4)
        V = tube_verts(A, rad, s.R); upd(s.body, V); s.make_proj(V, s.F, .015)
        cl = blink(t, s.seed) if close is None else close; fx = s.L * (.20 + face); ex = s.er * 1.04
        zc = float(np.interp(fx, A[:, 0], A[:, 2]))
        for i, sg in ((0, -1), (1, 1)):
            q = s.proj([fx + sg * ex], [zc + s.rr * (.18 + faceup)])[0]
            s.eyes[i].root.location = (q[0], q[1] + s.er * .42, q[2]); s.eyes[i].root.rotation_euler = Euler((0, 0, sg * .1 + .1))
            s.eyes[i].set(look, cl, squint, pupil, brow * sg)
        s.mouth.set(s.proj, fx, zc - s.rr * .40, mw, open, smile)
        if s.flag:
            v = np.linspace(0, 1, 60); a = v * 11 - spin * t; g = .20 * np.minimum(1, v * 4) * (1 - .3 * v)
            s.flag.set(np.stack([-s.L * .5 + .05 - v * 1.5, g * np.cos(a), A[0, 2] + g * np.sin(a) + .1 * np.sin(2 * t - 3 * v) * v], 1), .034 * (1 - .55 * v))
        for (T, p, an, L, ph) in s.hairs:
            i = int(p * (s.K - 1)); c = A[i]; d = np.array([.15 * math.sin(3 * t + ph), math.cos(an), math.sin(an)]); q = np.linspace(.85, 1, 8)
            T.set(c + d * (rad[i] * .92) + d[None] * (np.linspace(0, 1, 8)[:, None] * L) + np.stack([.05 * np.sin(4 * t + ph + 3 * np.linspace(0, 1, 8)), np.zeros(8), np.zeros(8)], 1), .017)
        if s.cr:
            w = np.linspace(0, 1, 320); x = lerp(-.44, .44, w) * s.L; ph_ = w * 7.5 * TAU; sq_ = np.tanh(2.2 * np.sin(ph_)) / .976
            rr = np.interp(x, A[:, 0], rad) * .80; z0 = np.interp(x, A[:, 0], A[:, 2]); fold = .86 + .14 * np.sin(3 * t + w * 20)
            s.cr.set(np.stack([x + .05 * np.sin(2 * ph_), .10 + .16 * np.cos(ph_ * .5), z0 + rr * sq_ * fold * (.25 + .75 * cris)], 1), .046 * cris + 1e-4)
            a_ = np.linspace(0, TAU, 90); xe = .455 * s.L * np.cos(a_); s.cr2.set(np.stack([xe, np.full(90, .12), np.interp(xe, A[:, 0], A[:, 2]) + np.interp(xe, A[:, 0], rad) * .90 * np.sign(np.sin(a_)) * np.abs(np.sin(a_)) ** .35], 1), .030 * cris + 1e-4)
        else:
            q = np.linspace(0, 1, 40); s.nuc.set(np.stack([(q - .5) * s.L * .55, .1 + .10 * np.cos(q * 25 + t), np.interp((q - .5) * s.L * .55, A[:, 0], A[:, 2]) + .13 * np.sin(q * 21 + t)], 1), .022)

class Cyano(Critter):
    """цепочка цианобактерий"""
    def __init__(s, name, n=6, r=.34, seed=5, faces=(5,)):
        s.base(name); s.n, s.r, s.seed = n, r, seed
        s.mat = gummy(name + '_mat', hexc('#27c46b'), hexc('#0a6e4f'), hexc('#c8ff9e'), alpha=.72, spots=.0)
        s.lid = solid(name + '_lid', hexc('#27c46b'), emit=.15, sss=.3)
        th = solid(name + '_th', hexc('#0d8f5a'), emit=.35)
        s.cells = [ball(f'{name}_b{i}', r, s.mat, s.root, sub=4) for i in range(n)]
        s.rings = []
        for i in range(n):
            for j in range(3):
                T = Tube(f'{name}_t{i}{j}', 28, 6, th, s.cells[i]); a = np.linspace(0, TAU, 28); rr = r * (.82 - .22 * j)
                T.set(np.stack([rr * np.cos(a) * .8, .05 + rr * np.sin(a) * .5, rr * np.sin(a) * .9], 1), .016); s.rings.append(T)
        s.faces = {}
        for i in faces:
            e = [Eye(f'{name}_e{i}{k}', r * .36, hexc('#ff7a1a'), s.lid, s.cells[i]) for k in (0, 1)]; s.faces[i] = (e, Mouth(f'{name}_m{i}', s.cells[i], .018))
        V, F = ico(4); s.make_proj(V * r, F, .012)
    def update(s, t, look=(0, 0), open=.3, smile=.8, amp=.16, close=None, glow=0., k=1.4, straight=0.):
        setv(s.mat, 'glow', glow)
        for i, c in enumerate(s.cells):
            x = (i - (s.n - 1) / 2) * s.r * 1.72; z = amp * math.sin(k * i * .7 + 1.8 * t + s.seed)
            c.location = (x, .05 * math.sin(i + t), z); sc = 1 + .05 * math.sin(3 * t + i * 1.1); c.scale = (1 / sc ** .5, 1, sc)
        for i, (e, m) in s.faces.items():
            cl = blink(t, s.seed + i) if close is None else close
            for kx, sg in ((0, -1), (1, 1)):
                q = s.proj([sg * s.r * .37], [s.r * .18])[0]; e[kx].root.location = (q[0], q[1] + s.r * .15, q[2]); e[kx].set(look, cl)
            m.set(s.proj, 0, -s.r * .36, s.r * .33, open, smile)

# ---------- молекулы и частицы ----------
class Mols:
    """пузырьки/молекулы: пары шариков (O2, H2) в прозрачном пузыре"""
    def __init__(s, name, n, col, r=.11, bubble=True, bubcol=(.75, .95, 1, 1), emit=.35):
        s.m = solid(name + '_m', col, rough=.2, emit=emit, coat=1.); s.b = bubblem(name + '_bm', bubcol) if bubble else None; s.it = []; s.r = r
        for i in range(n):
            e = empty(f'{name}_{i}'); a = ball(f'{name}_{i}a', r, s.m, e, (-r * .62, 0, 0), 3); b = ball(f'{name}_{i}b', r, s.m, e, (r * .62, 0, 0), 3)
            if bubble: ball(f'{name}_{i}c', r * 2.3, s.b, e, sub=4)
            s.it.append(e)
    def set(s, i, loc, scale=1., rot=0.):
        e = s.it[i]; e.location = loc; e.scale = (max(scale, 1e-4),) * 3; e.rotation_euler = Euler((.4 * math.sin(rot), rot, .5 * math.cos(rot * .7)))
        for o in [*e.children]: o.hide_render = scale < .01

def instances(name, P, S, src):
    """много одинаковых шариков одним мешем-инстансером"""
    e = mesh_obj(name, P, [], None); return e
class Motes:
    """планктон-пылинки по объёму кадра"""
    def __init__(s, name, n, mat, box, r=(.012, .04), seed=0, vel=(0, 0, .12)):
        g = np.random.default_rng(seed); s.P = g.uniform(np.array(box[0]), np.array(box[1]), (n, 3)); s.r = g.uniform(*r, n); s.ph = g.uniform(0, TAU, (n, 3)); s.box = np.array(box, float); s.vel = np.array(vel)
        V, F = ico(2); s.V = V; k = len(V); s.o = mesh_obj(name, np.zeros((n * k, 3)), [tuple(i + j * k for i in f) for j in range(n) for f in F], mat); s.n = n
        s.update(0)
    def update(s, t, drift=1., grow=1.):
        P = s.P + s.vel * t * drift + .08 * np.sin(s.ph + t * .8); lo, hi = s.box; P = lo + (P - lo) % (hi - lo)
        s.cur = P; upd(s.o, (P[:, None] + s.V[None] * (s.r * grow)[:, None, None]).reshape(-1, 3))

# ---------- окружение, камера, рендер ----------
def backdrop(top, mid, bot, y=9., size=30, glow=None, rays=.0, name='bd', strength=1.):
    """задник с градиентом и мягкими лучами света сверху"""
    m, n = new_mat(name); tc = n.node('ShaderNodeTexCoord').outputs['Generated']; sx = n.node('ShaderNodeSeparateXYZ', {0: tc})
    c = n.ramp(sx.outputs[2], [(.18, hexc(bot)), (.5, hexc(mid)), (.82, hexc(top))])
    if glow:
        d = n.node('ShaderNodeVectorMath', {0: tc, 1: (glow[1], 0, glow[2])}, operation='SUBTRACT').outputs[0]
        dd = n.node('ShaderNodeSeparateXYZ', {0: d}); r = n.math('SQRT', n.math('ADD', n.math('POWER', n.math('ABSOLUTE', dd.outputs[0]), 2.), n.math('POWER', n.math('ABSOLUTE', dd.outputs[2]), 2.)))
        f = n.math('POWER', n.math('SUBTRACT', 1., n.math('DIVIDE', r, glow[3]), cl=True), 2.)
        c = n.mix(n.math('MULTIPLY', f, glow[4]), c, hexc(glow[0]))
    tm = n.val(0., 'time')
    if rays:
        x = n.math('ADD', sx.outputs[0], n.math('MULTIPLY', n.math('SUBTRACT', sx.outputs[2], 1.1), .22))
        cv = n.node('ShaderNodeCombineXYZ', {0: n.math('MULTIPLY', x, 22.), 1: tm, 2: 0.})
        nz = n.node('ShaderNodeTexNoise', {'Vector': cv.outputs[0], 'Scale': 1., 'Detail': 1.5})
        f = n.math('MULTIPLY', n.math('SUBTRACT', nz.outputs[0], .5, cl=True), 4., cl=True)
        f = n.math('MULTIPLY', f, n.math('MULTIPLY', n.math('SUBTRACT', sx.outputs[2], .35, cl=True), 1.8, cl=True)); f = n.math('MULTIPLY', f, rays)
        c = n.mix(f, c, (1., 1., .92, 1), 'SCREEN')
    c = n.mix(n.val(0., 'tintf'), c, n.mix(n.ramp(sx.outputs[2], [(.2, (0, 0, 0, 1)), (.8, (1, 1, 1, 1))]), n.rgb((0, 0, 0, 1), 'tint0'), n.rgb((0, 0, 0, 1), 'tint1')))
    e = n.node('ShaderNodeEmission', {'Color': c, 'Strength': n.val(strength, 'emit')}); finish(m, n, e.outputs[0])
    s = size / 2; o = mesh_obj(name, np.array([[-s, y, -s], [s, y, -s], [s, y, s], [-s, y, s]], float), [(0, 1, 2, 3)], m, smooth=False)
    return o, m
def light(kind, loc, energy, col=(1, 1, 1), size=3., target=(0, 0, 0), name='L'):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col[:3]
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def aqua_lights(key=(1, .96, .88), fill=(.45, .75, 1.), rim=(1., .75, .9), k=1.):
    light('AREA', (-3.5, -5, 6), 620 * k, key, 4.); light('AREA', (5, -4, -1), 170 * k, fill, 5.); light('AREA', (2.5, 5, 4), 560 * k, rim, 3.); light('AREA', (-4, 4, -2), 240 * k, fill, 3.)
class Cam:
    def __init__(s, lens=50, fstop=None):
        c = bpy.data.cameras.new('cam'); s.o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(s.o); bpy.context.scene.camera = s.o
        c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_end = 500
        if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop * 1.5
    def set(s, loc, target, roll=0., focus=None, lens=None, shake=0., t=0.):
        l = Vector(loc) + Vector((math.sin(1.3 * t) * .04, 0, math.sin(1.7 * t + 1) * .05)) + Vector((math.sin(47 * t), 0, math.cos(53 * t))) * shake
        s.o.location = l; q = (Vector(target) - l).to_track_quat('-Z', 'Y'); s.o.rotation_euler = (q @ Euler((0, 0, roll)).to_quaternion()).to_euler()
        if focus is not None: s.o.data.dof.focus_distance = focus
        else: s.o.data.dof.focus_distance = (Vector(target) - l).length
        if lens: s.o.data.lens = lens

def autofocus():
    """Резкость на глазах: среднее расстояние до глаз в кадре, крупные весят больше (плавно, без рывков)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; cam = sc.camera; d = cam.data.dof
    if not d.use_dof: return
    W = .004 ** 4; S = W * d.focus_distance
    for e in EYES:
        if e.ball.hide_render or e.root.hide_render: continue
        M = e.ball.matrix_world; r = e.r * abs(M.to_scale().x); v = world_to_camera_view(sc, cam, M.translation)
        if v.z < .5 or r < 1e-3: continue
        o = max(abs(v.x - .5), abs(v.y - .5)); q = min(1., max(0., (.62 - o) / .16)); z = v.z - r * .8
        w = (r / v.z) ** 4 * q; W += w; S += w * z
    d.focus_distance = S / W
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w
def world(col, k=.6):
    w = bpy.context.scene.world
    try: w.use_nodes = True
    except Exception: pass
    b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    if not w.node_tree.nodes.get('World Output'):
        o = w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0], o.inputs[0])
    b.inputs[0].default_value = col; b.inputs[1].default_value = k; return b
def render_setup(pct=100, samples=48, engine='CYCLES', glare=.40, vt='AgX', look='AgX - Medium High Contrast', fps=30):
    s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct; r.fps = fps
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; r.use_persistent_data = True
    if engine == 'CYCLES':
        bpy.ops.preferences.addon_enable(module='cycles') if 'cycles' not in bpy.context.preferences.addons else None
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = d.type == 'METAL'
        r.engine = 'CYCLES'; c = s.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
        c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True
        c.max_bounces = 6; c.transparent_max_bounces = 40; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4
        c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    else:
        r.engine = 'BLENDER_EEVEE'; e = s.eevee; e.taa_render_samples = samples; e.use_raytracing = True
    try: s.view_settings.view_transform = vt
    except Exception as ex: print('vt', ex)
    if look:
        try: s.view_settings.look = look
        except Exception as ex: print('look', ex)
    if glare:
        g = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); s.compositing_node_group = g
        g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = g.nodes.new('CompositorNodeRLayers'); gl = g.nodes.new('CompositorNodeGlare'); o = g.nodes.new('NodeGroupOutput')
        for v in ('Bloom', 'BLOOM'):
            try: gl.inputs['Type'].default_value = v; break
            except Exception: pass
        gl.inputs['Threshold'].default_value = 1.; gl.inputs['Strength'].default_value = glare; gl.inputs['Size'].default_value = .55
        g.links.new(rl.outputs['Image'], gl.inputs['Image']); g.links.new(gl.outputs['Image'], o.inputs[0])

# =====================================================================
#  СТИЛЬ 2 — научная анимация: клетки без лиц, внутренности, спокойный свет
#  (определения ниже перекрывают одноимённые из первой версии)
# =====================================================================
FOCI = []
def focus_on(o, p, r): FOCI.append((o, Vector(p), r))
class _Stub:
    def __init__(s, *a, **k): s.root = type('R', (), {})(); s.o = s.root
    def set(s, *a, **k): pass
Mouth = _Stub
def mute(c, sat=1., k=.95):
    l = .25 * c[0] + .65 * c[1] + .10 * c[2]; return tuple(max(0, (l + (x - l) * sat) * k) for x in c[:3]) + (1,)
def autofocus():
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; cam = sc.camera; d = cam.data.dof
    if not d.use_dof: return
    W = .004 ** 4; S = W * d.focus_distance
    for o, p, r0 in FOCI:
        if o.hide_render: continue
        M = o.matrix_world; r = r0 * abs(M.to_scale().x); v = world_to_camera_view(sc, cam, M @ p)
        if v.z < .5 or r < 1e-3: continue
        q = min(1., max(0., (.62 - max(abs(v.x - .5), abs(v.y - .5))) / .16)); w = (r / v.z) ** 4 * q; W += w; S += w * v.z
    d.focus_distance = S / W

def gummy(name, base, deep, rim, alpha=.62, sss=.35, rough=.22, film=280., spots=0., glow=0.):
    """живая мембрана: прозрачная в середине, плотная по краю, мелкий рельеф белкового слоя"""
    base, deep, rim = mute(base), mute(deep, .9, .75), mute(rim, .8, .85); m, n = new_mat(name)
    lw = n.node('ShaderNodeLayerWeight', {'Blend': .38}).outputs['Facing']; tc = n.node('ShaderNodeTexCoord').outputs['Object']
    big = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 2.6, 'Detail': 5., 'Roughness': .6}).outputs[0]
    col = n.ramp(lw, [(0., deep), (.42, base), (1., rim)]); col = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', big, .42, cl=True), 2.2, cl=True), col, deep)
    vo = n.node('ShaderNodeTexVoronoi', {'Vector': tc, 'Scale': 17., 'Randomness': .95}).outputs['Distance']; fine = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 11., 'Detail': 5.}).outputs[0]
    if spots: col = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', .20, vo, cl=True), 2.4 * spots, cl=True), col, rim)
    k = n.val(1., 'dense'); g = n.val(glow, 'glow'); tint = n.rgb((0, 0, 0, 1), 'tint'); tf = n.val(0., 'tintf'); col = n.mix(tf, col, tint)
    h = n.math('ADD', n.math('MULTIPLY', vo, .30), n.math('MULTIPLY', fine, .8)); bp = n.node('ShaderNodeBump', {'Strength': .22, 'Distance': .045, 'Height': h})
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': n.math('ADD', n.math('MULTIPLY', fine, .22), rough), 'Subsurface Weight': sss, 'Subsurface Radius': (.6, .3, .25), 'Subsurface Scale': .22,
        'Coat Weight': .35, 'Coat Roughness': .16, 'Normal': bp.outputs[0], 'Emission Color': col})
    n.l.new(n.math('ADD', n.math('MULTIPLY', n.math('POWER', lw, 2.6), .34), g), p.inputs['Emission Strength'])
    a0 = alpha if alpha > .88 else alpha * .60; a = n.ramp(lw, [(0., (a0,) * 3), (.45, (min(1, a0 + .10),) * 3), (.80, (min(1, a0 + .45),) * 3), (1., (1, 1, 1))])
    n.l.new(n.math('MULTIPLY', a, k, cl=True), p.inputs['Alpha']); return finish(m, n, p.outputs[0])
def bubblem(name, col=(.75, .95, 1, 1), film=420.):
    m, n = new_mat(name); lw = n.node('ShaderNodeLayerWeight', {'Blend': .28}).outputs['Facing']
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': .04, 'Coat Weight': .6, 'Emission Color': col, 'Emission Strength': n.math('MULTIPLY', n.math('POWER', lw, 3.), .45), 'Alpha': n.math('ADD', n.math('MULTIPLY', n.math('POWER', lw, 2.4), .55), .025, cl=True)})
    return finish(m, n, p.outputs[0])
def skin(name, top, belly, rough=.55, scale=9., bump=.5, spot=0., emit=.02, sss=.12, stripe=None, vor=1., spec=.5):
    """кожа/чешуя животного: тёмная спина, светлое брюхо, рельеф"""
    m, n = new_mat(name); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeSeparateXYZ', {0: n.node('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    big = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': scale * .35, 'Detail': 6., 'Roughness': .62}).outputs[0]; vo = n.node('ShaderNodeTexVoronoi', {'Vector': tc, 'Scale': scale * 2.4}).outputs['Distance']
    c = n.mix(n.math('MULTIPLY', n.math('ADD', nz, n.math('ADD', n.math('SUBTRACT', big, .5), .62)), .95, cl=True), hexc(belly), hexc(top)); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', big, .5, cl=True), 2.5, cl=True), c, tuple(x * .45 for x in hexc(top)[:3]) + (1,))
    if stripe: sx = n.node('ShaderNodeSeparateXYZ', {0: tc}).outputs[0]; w = n.math('SINE', n.math('MULTIPLY', n.math('ADD', sx, n.math('MULTIPLY', big, .25)), stripe[1])); c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', w, .35, cl=True), .9, cl=True), c, hexc(stripe[0]))
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rough, 'Subsurface Weight': sss, 'Subsurface Scale': .06, 'Coat Weight': .12 * min(1., spec * 2), 'Specular IOR Level': spec, 'Emission Color': c, 'Emission Strength': emit, 'Normal': n.node('ShaderNodeBump', {'Strength': bump, 'Distance': .02, 'Height': n.math('ADD', n.math('MULTIPLY', vo, vor), big)}).outputs[0]}); return finish(m, n, p.outputs[0])
def eyem(name, iris):
    """глаз животного: почти весь — тёмная радужка"""
    m, n = new_mat(name); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nv = n.node('ShaderNodeVectorMath', {0: tc}, operation='NORMALIZE').outputs[0]; d = n.node('ShaderNodeVectorMath', {0: nv, 1: (0, -1, 0)}, operation='DOT_PRODUCT').outputs['Value']
    ang = n.math('MULTIPLY', n.math('ARCCOSINE', d), 1 / 1.57, cl=True); n.val(1., 'pupil'); ir = tuple(c * .42 for c in iris[:3]) + (1,); dk = tuple(c * .06 for c in iris[:3]) + (1,)
    c = n.ramp(ang, [(0., (.003, .003, .005, 1)), (.36, (.003, .003, .005, 1)), (.42, ir), (.66, tuple(x * .6 for x in ir[:3]) + (1,)), (.80, dk), (1., dk)], 'LINEAR')
    return finish(m, n, n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .05, 'Coat Weight': 1., 'Emission Color': c, 'Emission Strength': .06}).outputs[0])
class Eye:
    K = .55
    def __init__(s, name, r, iris, lid_mat, parent):
        r = r * s.K; s.r = r; s.root = empty(name, parent); s.ball = ball(name + '_b', r, eyem(name + '_m', iris), s.root, sub=4); focus_on(s.ball, (0, -r, 0), r * 1.4)
        V, F = ico(4); keep = [f for f in F if min(V[list(f)][:, 2]) > -.02]; ix = sorted({i for f in keep for i in f}); mp = {a: b for b, a in enumerate(ix)}; H = V[ix] * r * 1.09; FF = [tuple(mp[i] for i in f) for f in keep]
        s.up = mesh_obj(name + '_u', H, FF, lid_mat, s.root); s.dn = mesh_obj(name + '_d', H * np.array([1, 1, -1]), [f[::-1] for f in FF], lid_mat, s.root)
    def set(s, look=(0, 0), close=0., squint=0., pupil=1., brow=0.):
        s.ball.rotation_euler = Euler((-look[1] * .3, 0, look[0] * .4)); s.up.rotation_euler = Euler((lerp(-.98, .02, close), 0, 0)); s.dn.rotation_euler = Euler((lerp(1.05, -.02, close), 0, 0))

class Specks:
    """много мелких шариков одним мешем (рибосомы, гранулы)"""
    def __init__(s, name, P, R, mat, parent=None, sub=1):
        V, F = ico(sub); s.V, s.P, s.R, s.n = V, np.asarray(P, float), np.asarray(R, float), len(P); k = len(V)
        s.o = mesh_obj(name, np.zeros((s.n * k, 3)), [tuple(i + j * k for i in f) for j in range(s.n) for f in F], mat, parent); s.set()
    def set(s, P=None, k=1.):
        P = s.P if P is None else P; upd(s.o, (P[:, None] + s.V[None] * (s.R * k)[:, None, None]).reshape(-1, 3))
def _shared(key, make):
    m = bpy.data.materials.get(key); return m or make()
class Guts:
    """нуклеоид (клубок ДНК) и рибосомы"""
    def __init__(s, name, parent, size, seed=0, n_rib=230, dna_r=.40, dw=.015, rr=(.012, .024)):
        g = np.random.default_rng(seed + 77); s.size = np.array(size); q = g.normal(size=(19, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= (g.random((19, 1)) ** .5) * dna_r; q = q * s.size; q = np.vstack([q, q[:1]]); s.path = spline(q, 330)
        w = np.linspace(0, 1, 330) * TAU * 46; T = np.gradient(s.path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, [0, 1, .3]); A /= np.linalg.norm(A, axis=1)[:, None]; Bn = np.cross(T, A); s.path = s.path + (A * np.cos(w)[:, None] + Bn * np.sin(w)[:, None]) * dw * 1.3; s.dw = dw
        s.dna = Tube(name + '_dna', 330, 6, _shared('dnaM', lambda: solid('dnaM', hexc('#a9c8ff'), rough=.4, emit=.55, sss=.2)), parent)
        p = g.normal(size=(n_rib, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p *= (.30 + .70 * g.random((n_rib, 1))) ** (1 / 2.2) * .84; s.rib = Specks(name + '_rib', p * s.size, g.uniform(*rr, n_rib), _shared('ribM', lambda: solid('ribM', hexc('#ffd2a0'), rough=.5, emit=.22, coat=0)), parent, 2); s.ph = g.uniform(0, TAU, (n_rib, 3))
    def update(s, t, off=(0, 0, 0), dnak=1., bend=None):
        c, sn = math.cos(.22 * t), math.sin(.22 * t); Q = s.path.copy(); x, y = Q[:, 0] / s.size[0], Q[:, 1] / s.size[1]; Q[:, 0], Q[:, 1] = (x * c - y * sn) * s.size[0], (x * sn + y * c) * s.size[1]; Q = Q * (1 + .03 * np.sin(1.3 * t + 6 * Q[:, [2]])); P = s.rib.P + .022 * np.sin(s.ph + 1.1 * t)
        if bend is not None: Q[:, 2] += bend(Q[:, 0]); P[:, 2] += bend(P[:, 0])
        s.dna.set(Q * dnak + np.array(off), s.dw * dnak + 1e-4); s.rib.set(P + np.array(off))

class Archaeon(Critter):
    """асгард-архея: тело неправильной формы, длинные тонкие выросты, внутри ДНК и рибосомы"""
    def __init__(s, name, base='#d4467f', deep='#4a1466', rim='#ffb3cf', iris=None, n_arm=9, size=(1., .92, 1.08), voxel=.021, seed=1, alpha=.62, eye=.27, spots=.7, arm_len=1.25, dna=True, sub=5, guts=True):
        s.base(name); s.size = np.array(size); s.seed = seed; r = random.Random(seed); s.mat = gummy(name + '_mat', hexc(base), hexc(deep), hexc(rim), alpha=alpha, spots=spots * .5)
        s.D, s.F = ico(sub); s.nb = len(s.D); s.K, s.R = 26, 10; F = list(s.F); s.arms = []
        for i in range(n_arm):
            F += tube_faces(s.K, s.R, s.nb + i * (s.K * s.R + 2)); a = i / n_arm * TAU + r.uniform(-.16, .16)
            s.arms.append(dict(a=a, dep=r.uniform(-.35, .55), L=arm_len * r.uniform(.85, 1.45), ph=r.random() * TAU, k=r.uniform(2.6, 4.6), c=r.uniform(-.7, .7), r=r.uniform(.050, .078)))
        s.body = mesh_obj(name + '_body', np.zeros((s.nb + n_arm * (s.K * s.R + 2), 3)), F, s.mat, s.root); md = s.body.modifiers.new('rm', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = min(voxel, .024) if sub > 4 else voxel; md.use_smooth_shade = True
        sm = s.body.modifiers.new('sm', 'SMOOTH'); sm.factor = .5; sm.iterations = max(3, int(.12 / md.voxel_size)); s.eyes = []; s.dnak = 1.
        # второй ярус — тонкие нити
        s.thin = [dict(a=r.uniform(0, TAU), dep=r.uniform(-.75, .7), L=arm_len * r.uniform(.5, 1.25), ph=r.random() * TAU, k=r.uniform(3., 6.), c=r.uniform(-1., 1.), r=r.uniform(.018, .030), T=Tube(f'{name}_n{i}', 24, 7, s.mat, s.root)) for i in range(int(n_arm * 1.7))]
        s.guts = Guts(name + '_g', s.root, s.size, seed, 260 if sub > 4 else 90, .56, .017) if guts else None; focus_on(s.body, (0, -size[1] * .80, 0), .27 * size[0])
    def arm_at(s, deg):
        a = math.radians(deg); return min(range(len(s.arms)), key=lambda i: abs((s.arms[i]['a'] - a + math.pi) % TAU - math.pi))
    def shape(s, D, t, sq=0., bulge=None, wob=1.):
        sq *= .7; S = s.size * np.array([1 + sq * .5, 1 + sq * .5, 1 / (1 + sq * .5) ** 2]); p = s.seed * 1.7; x, y, z = D[:, 0], D[:, 1], D[:, 2]
        w = .028 * np.sin(3 * x + 1.2 * t + p) + .024 * np.sin(4 * z - 1.5 * t + p) + .02 * np.sin(5 * y + 2.7 * x + t) + .055 * np.sin(2.1 * x + 1.7 * z + p * 3) + .035 * np.sin(4.3 * z - 2.6 * x + p * 2) + .016 * np.sin(8 * x + 5 * y + p) * np.sin(7 * z + p)
        P = D * (1 + wob * w)[:, None] * S
        if bulge is not None:
            for (c, amp, wid) in bulge: d = np.linalg.norm(P - np.array(c), axis=1); P = P + P / (np.linalg.norm(P, axis=1, keepdims=True) + 1e-9) * (amp * np.exp(-(d / wid) ** 2))[:, None]
        return P
    def _arm(s, a, t, K, L, wave, sq, bulge, wob, root=.82):
        u = np.linspace(0, 1, K); an = a['a'] + .08 * math.sin(.8 * t + a['ph']); d0 = np.array([math.cos(an), a['dep'], math.sin(an)]); d0 /= np.linalg.norm(d0); b = s.shape(d0[None], t, sq, bulge, wob)[0]
        bend = a['c'] * u * 1.3 + wave * .60 * np.sin(a['k'] * u * 1.5 - 1.5 * t + a['ph']) * u ** .8; c, sn = np.cos(an + bend), np.sin(an + bend)
        st = np.stack([c, np.full(K, a['dep']) * .6 + .35 * np.sin(.9 * t + a['ph'] + 2 * u) * u, sn], 1) * (L / K); return u, b, b * root + np.vstack([np.zeros(3), np.cumsum(st, 0)[:-1]])
    def update(s, t, look=(0, 0), close=None, open=0., smile=.7, sq=0., bulge=None, wave=1., arms=None, reach=None, arm_k=1., squint=0., brow=0., pupil=1., face=(0, 0), mw=.26, wob=1., cheek=1., armwid=1.):
        P = s.shape(s.D, t, sq, bulge, wob); parts = [P]
        for i, a in enumerate(s.arms):
            u, b, path = s._arm(a, t, s.K, a['L'] * arm_k, wave, sq, bulge, wob)
            if reach and i in reach: Q, k = reach[i]; path = path * (1 - k) + spline(np.vstack([b * .8, np.asarray(Q)]), s.K) * k
            rad = a['r'] * armwid * (1.9 * (1 - u) ** 5 + .82 - .30 * u + .16 * np.sin(u * 17 + a['ph']) * (u > .15)) * min(1., arm_k * 1.2); rad = rad * np.clip(np.sqrt((1 - u) / .10), .28, 1); parts.append(tube_verts(path, rad, s.R))
        upd(s.body, np.vstack(parts))
        for a in s.thin: u, b, path = s._arm(a, t, 24, a['L'] * arm_k, wave, sq, bulge, wob, .975); a['T'].set(path, a['r'] * (1.2 - .62 * u + 1.5 * np.exp(-13. * u)) * np.sqrt(np.clip((1 - u) / .09, 0, 1)) * min(1., arm_k * 1.3) + 1e-4)
        if s.guts: s.guts.update(t, dnak=s.dnak)

class Bacterium(Critter):
    """альфа-протеобактерия: двойная мембрана, ДНК, рибосомы, жгутик; cristae=True — митохондрия"""
    def __init__(s, name, base='#e0892a', deep='#8a3208', rim='#ffd695', iris=None, L=1.5, r=.52, seed=3, alpha=.7, eye=.2, flag=True, spots=0., glow=0., hairs=0, cristae=False, legs=0, tilt=(-.16, 0, .26)):
        s.base(name); s.L, s.rr, s.seed = L, r, seed; s.mat = gummy(name + '_mat', hexc(base), hexc(deep), hexc(rim), alpha=alpha if not cristae else .46, spots=spots * .5, glow=glow); s.eyes = []
        s.inn = empty(name + '_in', s.root); s.inn.rotation_euler = Euler(tilt if not cristae else (-.30, 0, .46)); s.K, s.R = 44, 32; s.F = tube_faces(s.K, s.R); s.body = mesh_obj(name + '_body', np.zeros((s.K * s.R + 2, 3)), s.F, s.mat, s.inn); sb = s.body.modifiers.new('sd', 'SUBSURF'); sb.levels = sb.render_levels = 1
        focus_on(s.body, (0, -r * .8, 0), .22 * r / .52); s.flag = Tube(name + '_fl', 90, 8, solid(name + '_flm', mute(hexc(rim)), emit=.10, sss=.2), s.inn) if flag else None; r_ = random.Random(seed); s.hairs = []; hm = solid(name + '_hm', mute(hexc(rim)), emit=.12) if hairs else None
        for i in range(int(hairs * 2.2)): s.hairs.append((Tube(f'{name}_h{i}', 8, 5, hm, s.inn), r_.uniform(.05, .95), r_.uniform(0, TAU), r_.uniform(.10, .30), r_.random() * TAU))
        s.cr = None
        if cristae:
            s.nu, s.nv = 460, 13; m = gummy(name + '_cr', hexc('#ffb347'), hexc('#c2410c'), hexc('#ffe0a3'), alpha=.95, sss=.4, rough=.35, glow=.10); s.crm = m
            F = [(i * s.nv + j, (i + 1) * s.nv + j, (i + 1) * s.nv + j + 1, i * s.nv + j + 1) for i in range(s.nu - 1) for j in range(s.nv - 1)]; s.cr = mesh_obj(name + '_k', np.zeros((s.nu * s.nv, 3)), F, m, s.inn); so = s.cr.modifiers.new('so', 'SOLIDIFY'); so.thickness = .045; so.offset = 0; sb = s.cr.modifiers.new('sb', 'SUBSURF'); sb.levels = sb.render_levels = 1
            g = np.random.default_rng(seed); q = g.normal(size=(150, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= g.random((150, 1)) ** .4; s.gr = Specks(name + '_gr', q * [L * .44, r * .72, r * .80], g.uniform(.010, .022, 150), _shared('ribM', lambda: solid('ribM', hexc('#ffd2a0'), rough=.5, emit=.22, coat=0)), s.inn)
        else:
            s.inmat = gummy(name + '_im', hexc(base), hexc(deep), hexc(rim), alpha=.34, spots=0); s.inner = mesh_obj(name + '_inner', np.zeros((s.K * s.R + 2, 3)), s.F, s.inmat, s.inn); s.guts = Guts(name + '_g', s.inn, (L * .44, r * .74, r * .74), seed, 150, .62, .013, (.010, .019))
    def axis(s, t, bend, wig):
        u = np.linspace(-1, 1, s.K); u = np.sign(u) * np.abs(u) ** .86; return u, np.stack([u * s.L * .5, np.zeros(s.K), bend * (.5 - u ** 2) * .5 + wig * .035 * np.sin(u * 2.2 - 3 * t)], 1)
    def update(s, t, look=(0, 0), close=None, open=0., smile=.7, bend=.25, wig=1., sq=0., squint=0., brow=0., pupil=1., spin=9., face=0., mw=.17, cris=1., faceup=.1, infl=1.):
        sq *= .7; u, A = s.axis(t, bend, wig); rad = s.rr * infl * np.clip(1 - np.abs(u) ** 3.6, 0, 1) ** .5 * (1 + .025 * np.sin(4 * u + 2 * t) + .02 * np.sin(9 * u + s.seed)) * (1 + sq * .4); rad[0] = rad[-1] = s.rr * .10; A[:, 0] *= 1 / (1 + sq * .4); upd(s.body, tube_verts(A, rad, s.R)); bz = lambda x: np.interp(x, A[:, 0], A[:, 2])
        if s.flag: v = np.linspace(0, 1, 90); a = v * 15 - spin * .75 * t; g = .17 * np.minimum(1, v * 4) * (1 - .3 * v); s.flag.set(np.stack([-s.L * .5 + .05 - v * 2.0, g * np.cos(a), A[0, 2] + g * np.sin(a) + .12 * np.sin(1.6 * t - 3 * v) * v], 1), .020 * (1 - .5 * v))
        q = np.linspace(0, 1, 8)
        for (T, p, an, L, ph) in s.hairs: i = int(p * (s.K - 1)); d = np.array([.2 * math.sin(1.7 * t + ph), math.cos(an), math.sin(an)]); T.set(A[i] + d * (rad[i] * .95) + d[None] * (q[:, None] * L) + np.stack([.05 * np.sin(2.4 * t + ph + 3 * q) * q, 0 * q, 0 * q], 1), .0085 * (1 - .5 * q))
        if s.cr is not None:
            w = np.linspace(0, 1, s.nu); ph_ = w * 8.5 * TAU; x = lerp(-.445, .445, w) * s.L + .030 * np.sin(2 * ph_); R = np.interp(x, A[:, 0], rad) * .86; f = np.tanh(2.6 * np.sin(ph_)) / .989; amp = .80 + .20 * np.sin(w * 23 + s.seed) * np.sin(w * 9); f = np.where(f > 0, f * np.clip(amp + .15, 0, 1), f * np.clip(1.25 - amp * .5, 0, 1)) * (.20 + .80 * cris) * (1 + .02 * np.sin(2 * t + w * 20))
            z = f * R; dep = np.sqrt(np.clip(1.02 - f ** 2, .02, 1)) * R * .92; v = np.linspace(-1, 1, s.nv); X = x[:, None] + .05 * np.sin(3 * v[None] + w[:, None] * 12) * (1 - np.abs(f[:, None])); Y = v[None] * dep[:, None]; Z = (z + bz(x))[:, None] * np.ones(s.nv)[None]; upd(s.cr, np.stack([X, Y, Z], -1).reshape(-1, 3)); s.cr.scale = (1, max(cris, .01), 1); P = s.gr.P.copy(); P[:, 2] += bz(P[:, 0]); s.gr.set(P)
        else: upd(s.inner, tube_verts(A * np.array([.955, 1, 1]), rad * .90, s.R)); s.guts.update(t, bend=bz)
        if s.cr is not None: s.cr.hide_render = cris < .02

class Cyano(Critter):
    """нить цианобактерий: клетки с тилакоидами"""
    def __init__(s, name, n=6, r=.34, seed=5, faces=()):
        s.base(name); s.n, s.r, s.seed = n, r, seed; s.mat = gummy(name + '_mat', hexc('#2fae6a'), hexc('#0a4f3c'), hexc('#c4f59a'), alpha=.62, spots=0.); th = solid(name + '_th', hexc('#1f9d55'), emit=.22, rough=.4); dk = solid(name + '_gr', hexc('#d8f7a8'), emit=.15); s.cells = []; g = np.random.default_rng(seed)
        for i in range(n):
            c = ball(f'{name}_b{i}', r, s.mat, s.root, sub=5); s.cells.append(c); focus_on(c, (0, -r * .8, 0), r * .30)
            for j in range(5):
                T = Tube(f'{name}_t{i}{j}', 60, 6, th, c); a = np.linspace(0, TAU, 60); rr = r * (.86 - .115 * j); wv = 1 + .05 * np.sin(5 * a + j + i); T.set(np.stack([rr * np.cos(a) * .86 * wv, .05 * r + rr * np.sin(a) * .45, rr * np.sin(a) * .96 * wv], 1), r * .024)
            q = g.normal(size=(26, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; Specks(f'{name}_s{i}', q * g.random((26, 1)) * r * .55, g.uniform(.03, .07, 26) * r, dk, c)
    def update(s, t, look=(0, 0), open=.3, smile=.8, amp=.16, close=None, glow=0., k=1.4, straight=0.):
        setv(s.mat, 'glow', glow * .6)
        for i, c in enumerate(s.cells): x = (i - (s.n - 1) / 2) * s.r * 1.62; c.location = (x, .06 * math.sin(i + .7 * t), amp * .8 * math.sin(k * i * .7 + 1.2 * t + s.seed)); q = 1 + .03 * math.sin(2 * t + i * 1.1); c.scale = (.93 / q ** .5, 1, 1.05 * q)

class Human:
    """стеклянная фигура человека, наполненная клетками; двухзвенная кинематика рук, лёгкие"""
    S = 1.85
    def __init__(s, name='hum', cells=15000, col=('#86a9d6', '#1a2c50', '#d3e6ff'), alpha=.20, cr=(.0006, .0021), lungs=True, glow=.0):
        Z = np.load(HERE + '/tex/human.npz'); s.Z = {k: Z[k] for k in Z.files}; z = s.Z; s.names = list(z['names']); s.root = empty(name); s.off = np.array([0, .045, -1.57]); F = [tuple(int(i) for i in f if i >= 0) for f in z['F']]
        s.mat = gummy(name + '_m', hexc(col[0]), hexc(col[1]), hexc(col[2]), alpha=alpha, sss=.0, rough=.16, glow=glow); s.o = mesh_obj(name + '_b', z['V'], F, s.mat, s.root); sm = s.o.modifiers.new('s', 'SMOOTH'); sm.factor = .5; sm.iterations = 3
        focus_on(s.o, (0, -.1 * s.S, -.45), .30); g = np.random.default_rng(2); n = min(cells, len(z['C'])); s.C, s.CW = z['C'][:n], z['CW'][:n]; k = int(n * .84); s.cph = g.uniform(0, TAU, (n, 3)); s.ck = k
        s.cm = solid(name + '_cm', hexc('#ff6a9c'), rough=.5, emit=1.5, coat=0); s.om = solid(name + '_om', hexc('#ffae45'), rough=.5, emit=3.2, coat=0); R = (cr[0] + (cr[1] - cr[0]) * g.random(n) ** 2.2) * s.S; s.c1 = Specks(name + '_c1', s.C[:k], R[:k], s.cm, s.root); s.c2 = Specks(name + '_c2', s.C[k:], R[k:] * .8, s.om, s.root); s.lung = None
        if lungs:
            N, PA, RR = z['LN'], z['LP'], z['LR']; s.LN = N; s.lm = solid(name + '_lm', hexc('#6fd0ff'), rough=.3, emit=.25, sss=0); V = []; F = []; Rn = 6; s.seg = [(PA[i], i) for i in range(1, len(N))]
            for (a, b) in s.seg:
                o0 = len(V) * 2 * Rn; d = N[b] - N[a]; d = d / (np.linalg.norm(d) + 1e-9); q = np.cross(d, [0.3, 1, .1]); q /= np.linalg.norm(q); w = np.cross(d, q); an = np.arange(Rn) / Rn * TAU; ring = q[None] * np.cos(an)[:, None] + w[None] * np.sin(an)[:, None]; V.append(np.vstack([N[a] + ring * RR[a], N[b] + ring * RR[b]])); F += [(o0 + j, o0 + (j + 1) % Rn, o0 + Rn + (j + 1) % Rn, o0 + Rn + j) for j in range(Rn)]
            s.LV = np.vstack(V); s.lung = mesh_obj(name + '_lung', s.LV, F, s.lm, s.root); s.al = Specks(name + '_al', N[25:], np.full(len(N) - 25, .0019) * s.S, s.lm, s.root)
        s.pose()
    def _ik(s, sd, target, pole):
        z = s.Z; i, j, h = (s.names.index(q + sd) for q in ('up', 'fo', 'ha')); a = z['head'][i]; b = z['head'][j]; c = z['head'][h]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b); t = np.asarray(target, float); d = t - a; L = min(np.linalg.norm(d), (l1 + l2) * .995); d /= np.linalg.norm(d); ca = (l1 ** 2 + L ** 2 - l2 ** 2) / (2 * l1 * L); p = np.asarray(pole, float); p = p - d * p.dot(d); p /= np.linalg.norm(p); e = a + d * l1 * ca + p * l1 * math.sqrt(max(0, 1 - ca ** 2)); w = a + d * L
        rot = lambda u, v: np.array(Vector(u).rotation_difference(Vector(v)).to_matrix()); return i, j, h, rot(b - a, e - a), rot(c - b, w - e), e, w
    def pose(s, armL=None, armR=None, nod=0., turn=0., breath=0., hand=(None, None), t=0., drift=1.):
        """armL/armR: (цель запястья, полюс локтя, доля) в метрах; armL — левая рука человека (+X)"""
        z = s.Z; nb = len(s.names); M = np.repeat(np.eye(3)[None], nb, 0); T = np.zeros((nb, 3)); ix = s.names.index
        def about(k, R, c): c = np.asarray(c); M[k] = R; T[k] = c - R @ c
        for k, f in (('neck', .4), ('head', 1.)): about(ix(k), np.array(Euler((-nod * f, 0, turn * f)).to_matrix()), z['head'][ix('neck')])
        for sd, k, arm in (('L', 1, armL), ('R', -1, armR)):
            rest = np.array([k * .312, -.055, .853]); tgt, pole, q = arm if arm else (rest, (k * .5, .8, 0), 0.); tgt = rest * (1 - q) + np.asarray(tgt) * q; po = np.array([k * .5, .8, .0]) * (1 - q) + np.asarray(pole) * q; i, j, h, R1, R2, e, w = s._ik(sd, tgt, po); a = z['head'][i]
            M[i] = R1; T[i] = a - R1 @ a; M[j] = R2; T[j] = e - R2 @ z['head'][j]; hr = hand[0 if sd == 'L' else 1]; Rh = np.array(Euler(hr).to_matrix()) @ R2 if hr is not None else R2; M[h] = Rh; T[h] = w - Rh @ z['head'][h]
        def lbs(V, W): return np.einsum('vk,vka->va', W, np.einsum('kab,vb->vka', M, V) + T[None])
        def br(V, k=1.): q = np.exp(-(((V[:, 2] - 1.21) / .13) ** 2)) * k * breath; O = V.copy(); O[:, 1] = V[:, 1] * (1 + .13 * q) - .010 * q; O[:, 0] = V[:, 0] * (1 + np.where(np.abs(V[:, 0]) < .19, .045, .02) * q); O[:, 2] = V[:, 2] + .010 * q; return O
        X = lambda V: (V + s.off) * s.S; upd(s.o, X(lbs(br(z['V']), z['W']))); C = X(lbs(br(s.C), s.CW)) + .010 * drift * np.sin(s.cph + 1.2 * t); s.c1.set(C[:s.ck]); s.c2.set(C[s.ck:])
        if s.lung: G = lambda V: X(br(np.stack([V[:, 0] * (1 + .10 * breath), V[:, 1] * (1 + .10 * breath), 1.30 + (V[:, 2] - 1.30) * (1 + .10 * breath * (V[:, 2] < 1.30))], 1))); upd(s.lung, G(s.LV)); s.al.set(G(s.LN[25:]))

# ---------- окружение ----------
def aqua_lights(key=(1, .95, .86), fill=(.40, .65, 1.), rim=(.85, .85, 1.), k=1.):
    light('AREA', (-3.5, -4.5, 6), 460 * k, key, 2.6); light('AREA', (5, -4, -1), 70 * k, fill, 5.); light('AREA', (2.8, 5, 4.5), 900 * k, rim, 2.4); light('AREA', (-4.5, 4, -1), 420 * k, fill, 2.4)
class Motes(Motes):
    def __init__(s, name, n, mat, box, r=(.012, .04), seed=0, vel=(0, 0, .12)): super().__init__(name, int(n * 1.5) if name in ('motes', 'mo') else n, mat, box, (r[0] * .55, r[1] * .6) if name in ('motes', 'mo') else r, seed, (vel[0], vel[1], vel[2] * .6))
