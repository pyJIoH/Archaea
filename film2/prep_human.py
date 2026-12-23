# Готовит фигуру человека: меш (CC0, Blender Human Base Meshes) + кости + автоматические веса → tex/human.npz
import bpy, sys, os, numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); src = HERE + '/../assets/hbm/x/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src) as (a, b): b.objects = ['GEO-body_male_realistic', 'GEO-body_male_realistic.eye.L', 'GEO-body_male_realistic.eye.R']; b.texts = ['License']
print('LICENSE', bpy.data.texts[0].as_string()[:260].replace('\n', ' '))
o = b.objects[0]; o.parent = None; bpy.context.scene.collection.objects.link(o); o.modifiers.clear(); bpy.context.view_layer.update()
V = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]); V[:, 0] -= (V[:, 0].max() + V[:, 0].min()) / 2; V[:, 2] -= V[:, 2].min(); print('bounds', V.min(0).round(3), V.max(0).round(3))
o.matrix_world.identity()
for v, c in zip(o.data.vertices, V): v.co = c
if '--probe' in sys.argv:
    for z in np.arange(.05, 1.82, .09):
        q = V[np.abs(V[:, 2] - z) < .015]; c = q[np.abs(q[:, 0]) < .2]; print('z%.2f x±%.3f  y[%.3f %.3f] центр y[%.3f %.3f]' % (z, np.abs(q[:, 0]).max(), q[:, 1].min(), q[:, 1].max(), c[:, 1].min() if len(c) else 0, c[:, 1].max() if len(c) else 0))
    r = V[V[:, 0] > .15]
    for x in np.arange(.16, .45, .03):
        q = r[np.abs(r[:, 0] - x) < .012]; q = q[q[:, 2] > .7]
        if len(q): print('рука x%.2f' % x, 'z[%.3f %.3f] y[%.3f %.3f]' % (q[:, 2].min(), q[:, 2].max(), q[:, 1].min(), q[:, 1].max()) if len(q) else '')
# --- закрытая оболочка: глаза + тело → воксельный ремеш, внутренние полости выбрасываем ---
import bmesh; bpy.context.view_layer.update(); raw = V.copy()
sh = np.array([(o0.matrix_world @ o0.data.vertices[0].co)[:] for o0 in []] or [[0, 0, 0]])
E_ = [];
for e in b.objects[1:]: e.parent = None; bpy.context.scene.collection.objects.link(e); bpy.context.view_layer.update(); E_.append(np.array([(e.matrix_world @ v.co)[:] for v in e.data.vertices]))
hd = V[V[:, 2] > 1.5]; print('глаза исходно', [x.mean(0).round(3) for x in E_])
bm = bmesh.new(); bm.from_mesh(o.data)
for k in (-1, 1): bmesh.ops.create_icosphere(bm, subdivisions=4, radius=.0128, matrix=__import__("mathutils").Matrix.Translation((k * .0329, -.1206, 1.5792)))
me = bpy.data.meshes.new('shell'); bm.to_mesh(me); o = bpy.data.objects.new('shell', me); bpy.context.scene.collection.objects.link(o); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .0060; md.adaptivity = 0; sm = o.modifiers.new('s', 'SMOOTH'); sm.iterations = 4
me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = set(); isl = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; q = []; seen.add(v.index)
    while st:
        x = st.pop(); q.append(x)
        for ed in x.link_edges:
            y = ed.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    isl.append(q)
isl.sort(key=len, reverse=True); print('островов', [len(q) for q in isl][:6]); bmesh.ops.delete(bm, geom=[v for q in isl[1:] for v in q], context='VERTS'); bm.to_mesh(me); o = bpy.data.objects.new('body', me); bpy.context.scene.collection.objects.link(o); V = np.array([v.co[:] for v in me.vertices]); print('оболочка', V.shape)
# сгладить анатомию: манекен без деталей
ed = np.array([e.vertices[:] for e in me.edges]); dg = np.zeros(len(V)); np.add.at(dg, ed[:, 0], 1); np.add.at(dg, ed[:, 1], 1); r0 = np.sqrt((V[:, 0] / .115) ** 2 + ((V[:, 2] - .815) / .125) ** 2); m1 = np.clip(1.25 - r0, 0, 1) * (V[:, 1] < .03); m2 = np.clip(1.2 - np.sqrt(((np.abs(V[:, 0]) - .10) / .06) ** 2 + ((V[:, 2] - 1.19) / .06) ** 2), 0, 1) * (V[:, 1] < -.05)
def lap(V, m, it):
    for _ in range(it): S = np.zeros_like(V); np.add.at(S, ed[:, 0], V[ed[:, 1]]); np.add.at(S, ed[:, 1], V[ed[:, 0]]); V = V + (S / dg[:, None] - V) * m[:, None] * .6
    return V
V = lap(V, np.clip(m1 * 2.2, 0, 1), 420); V = lap(V, m2, 60); V = lap(V, np.full(len(V), .5), 3); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update()
# --- кости (метры, фигура смотрит в -Y) ---
B = {'hips': ((0, -.02, .86), (0, -.02, .99), None), 'chest': ((0, -.02, .99), (0, .0, 1.36), 'hips'), 'neck': ((0, .0, 1.36), (0, -.04, 1.47), 'chest'), 'head': ((0, -.04, 1.47), (0, -.05, 1.68), 'neck')}
for sd, k in (('L', 1), ('R', -1)):
    B[f'clav{sd}'] = ((k * .03, .0, 1.35), (k * .14, .015, 1.335), 'chest'); B[f'up{sd}'] = ((k * .165, .018, 1.31), (k * .305, .035, 1.075), f'clav{sd}'); B[f'fo{sd}'] = ((k * .305, .035, 1.075), (k * .380, -.035, .865), f'up{sd}'); B[f'ha{sd}'] = ((k * .380, -.035, .865), (k * .410, -.09, .70), f'fo{sd}')
    B[f'th{sd}'] = ((k * .09, -.02, .85), (k * .125, -.0, .47), 'hips'); B[f'sh{sd}'] = ((k * .125, -.0, .47), (k * .165, .06, .08), f'th{sd}'); B[f'ft{sd}'] = ((k * .165, .06, .08), (k * .20, -.06, .02), f'sh{sd}')
ad = bpy.data.armatures.new('arm'); ao = bpy.data.objects.new('arm', ad); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
for n, (h, t, p) in B.items(): e = ad.edit_bones.new(n); e.head = h; e.tail = t; e.parent = ad.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao; o.vertex_groups.clear(); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
names = list(B); gi = {g.index: names.index(g.name) for g in o.vertex_groups if g.name in names}; W = np.zeros((len(V), len(names)))
for v in o.data.vertices:
    for g in v.groups:
        if g.group in gi: W[v.index, gi[g.group]] = g.weight
bad = W.sum(1) < 1e-4; print('без веса', bad.sum())
if bad.any(): ok = np.where(~bad)[0]; [W.__setitem__(i, W[ok[np.argmin(((V[ok] - V[i]) ** 2).sum(1))]]) for i in np.where(bad)[0]]
W /= W.sum(1, keepdims=True); F = [tuple(p.vertices) for p in o.data.polygons]; assert all(len(f) in (3, 4) for f in F), {len(f) for f in F}; FF = np.array([f if len(f) == 4 else (*f, -1) for f in F])
# --- точки-клетки внутри тела ---
from mathutils.bvhtree import BVHTree
bv = BVHTree.FromPolygons(V.tolist(), F); g = np.random.default_rng(3); lo, hi = V.min(0), V.max(0); C = []; CW = []; d1 = Vector((.13, .97, .2)).normalized()
def inside(p):
    for d in (d1, Vector((-.7, .1, .7)).normalized(), Vector((.2, -.9, -.4)).normalized()):
        c = 0; q = Vector(p)
        for _ in range(24):
            h = bv.ray_cast(q, d)
            if h[0] is None: break
            c += 1; q = h[0] + d * 1e-4
        if c % 2 == 0: return False
    return True
while len(C) < 15000:
    for p in g.uniform(lo, hi, (4000, 3)):
        near = bv.find_nearest(Vector(p))
        if near[3] > .004 and inside(p): C.append(p); CW.append(W[list(F[near[2]])].mean(0))
        if len(C) >= 15000: break
# --- лёгкие: ветвящееся дерево бронхов ---
N = [np.array([0, -.045, 1.465])]; PA = [-1]
for z in np.linspace(1.445, 1.275, 7): N.append(np.array([0, -.040 + .20 * (1.465 - z), z])); PA.append(len(N) - 2)
car = len(N) - 1
for k in (1, -1):
    hil = car
    for q in ((k * .018, .000, 1.255), (k * .034, .001, 1.236)): N.append(np.array(q)); PA.append(hil); hil = len(N) - 1
    own = [hil]; c = np.array([k * .073, -.005, 1.205]); R = np.array([.052, .058, .104]); T = g.normal(size=(330, 3)); T /= np.linalg.norm(T, axis=1)[:, None]; T = T * g.random((330, 1)) ** (1 / 3); T = T[~((T[:, 2] < -.35) & (T[:, 1] < -.1) & (T[:, 0] * k < -.1))] * R + c; T = T[np.argsort(np.linalg.norm(T - N[hil], axis=1))]
    for p in T:
        D = [np.linalg.norm(p - N[i]) for i in own]; i = own[int(np.argmin(D))]; d = min(D); st = max(1, int(d / .014)); a = N[i].copy()
        for s in range(1, st + 1): N.append(a + (p - a) * s / st + g.normal(size=3) * .0012); PA.append(i); i = len(N) - 1; own.append(i)
N = np.array(N); PA = np.array(PA); cnt = np.ones(len(N))
for i in range(len(N) - 1, 0, -1): cnt[PA[i]] += cnt[i]
RD = np.clip(.0008 * cnt ** .40, .0008, .0075)
np.savez_compressed(HERE + '/tex/human.npz', V=V, F=FF, W=W.astype(np.float32), names=np.array(names), head=np.array([B[n][0] for n in names]), tail=np.array([B[n][1] for n in names]), parent=np.array([names.index(B[n][2]) if B[n][2] else -1 for n in names]), C=np.array(C), CW=np.array(CW, np.float32), LN=N, LP=PA, LR=RD); print('OK', V.shape, FF.shape, len(C), 'бронхов', len(N))
