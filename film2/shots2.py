from lib import *
from shots1 import sea
AN = dict(top='#b9f0a0', mid='#2f9e6b', bot='#06403c', glow=('#f7ffd0', .5, .7, .3, .7), mote='#eaffd9')   # зелёный архейский океан

def fogged(n, sh, col, near, far, mx=.92):
    d = n.node('ShaderNodeCameraData').outputs['View Distance']; f = n.math('MULTIPLY', n.math('DIVIDE', n.math('SUBTRACT', d, near), far - near, cl=True), mx)
    return n.shmix(f, sh, n.node('ShaderNodeEmission', {'Color': col, 'Strength': 1.}).outputs[0])

# ---------- планета ----------
class Planet:
    def __init__(s, r=1.):
        m, n = new_mat('planet'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nv = n.node('ShaderNodeVectorMath', {0: tc}, operation='NORMALIZE').outputs[0]; X = n.node('ShaderNodeSeparateXYZ', {0: nv})
        im = n.node('ShaderNodeTexEnvironment', {'Vector': n.node('ShaderNodeVectorMath', {0: nv, 1: (1., -1., 1.)}, operation='MULTIPLY').outputs[0]}); im.image = bpy.data.images.load(HERE + '/tex/earth_topo_bathy.jpg')
        nz = n.node('ShaderNodeTexNoise', {'Vector': nv, 'Scale': 2.1, 'Detail': 12., 'Roughness': .62}).outputs[0]; nf = n.node('ShaderNodeTexNoise', {'Vector': nv, 'Scale': 9., 'Detail': 9., 'Roughness': .6}).outputs[0]
        seaA = n.mix(n.ramp(nz, [(.40, (0, 0, 0, 1)), (.60, (1, 1, 1, 1))]), hexc('#0f7a55'), hexc('#57c98a')); seaB = n.mix(n.ramp(nz, [(.40, (0, 0, 0, 1)), (.60, (1, 1, 1, 1))]), hexc('#0b57b8'), hexc('#39b6e8'))
        blue = n.val(0., 'blue'); sea_ = n.mix(blue, seaA, seaB)
        landc = n.ramp(nf, [(.35, hexc('#4a2c2a')), (.55, hexc('#8a4b32')), (.7, hexc('#b9693d'))]); lm = n.ramp(nz, [(.585, (0, 0, 0, 1)), (.60, (1, 1, 1, 1))], 'LINEAR')
        old = n.mix(lm, sea_, landc); mod = n.val(0., 'modern'); col = n.mix(mod, old, n.node('ShaderNodeHueSaturation', {'Color': im.outputs[0], 'Saturation': 1.12, 'Value': 1.55}).outputs[0])
        lava = n.math('MULTIPLY', n.math('MULTIPLY', n.ramp(nf, [(.66, (0, 0, 0, 1)), (.70, (1, 1, 1, 1))]), n.ramp(nz, [(.62, (0, 0, 0, 1)), (.68, (1, 1, 1, 1))])), n.math('SUBTRACT', 1., mod))
        # лёд: сползает от полюсов
        ice = n.val(0., 'ice'); q = n.math('ADD', n.math('ABSOLUTE', X.outputs[2]), n.math('MULTIPLY', n.math('SUBTRACT', nf, .5), .30)); f = n.math('MULTIPLY', n.math('SUBTRACT', q, n.math('SUBTRACT', 1.12, n.math('MULTIPLY', ice, 1.25))), 14., cl=True)
        icec = n.mix(n.ramp(nf, [(.40, (0, 0, 0, 1)), (.62, (1, 1, 1, 1))]), hexc('#bfe4ff'), hexc('#ffffff')); col = n.mix(f, col, icec)
        # оранжевая дымка: исчезает волной от точки прорыва кислорода
        hz = n.val(1., 'haze'); fr = n.val(-1., 'front'); dt = n.node('ShaderNodeVectorMath', {0: nv, 1: Vector((-.25, -1, .1)).normalized()}, operation='DISTANCE').outputs['Value']
        dt = n.math('ADD', dt, n.math('MULTIPLY', n.math('SUBTRACT', nz, .5), .7)); wv = n.math('MULTIPLY', n.math('SUBTRACT', dt, fr), 4., cl=True)
        sw = n.node('ShaderNodeTexNoise', {'Vector': n.node('ShaderNodeVectorMath', {0: nv, 1: (1.5, 1.5, 5.)}, operation='MULTIPLY').outputs[0], 'Scale': 1.6, 'Detail': 4., 'Distortion': 1.2}).outputs[0]
        hc = n.ramp(sw, [(.35, hexc('#8f4a22')), (.5, hexc('#c97a35')), (.65, hexc('#e8b06a'))]); hf = n.math('MULTIPLY', n.math('MULTIPLY', hz, wv), n.ramp(sw, [(.38, (.22,) * 3), (.62, (.92,) * 3)])); col = n.mix(hf, col, hc)
        ring = n.math('MULTIPLY', n.math('SUBTRACT', 1., n.math('MULTIPLY', n.math('ABSOLUTE', n.math('SUBTRACT', dt, fr)), 15.), cl=True), n.val(0., 'ring'))
        bp = n.node('ShaderNodeBump', {'Strength': .25, 'Distance': .02, 'Height': nz}); p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': .62, 'Specular IOR Level': .18, 'Normal': bp.outputs[0]})
        em = n.node('ShaderNodeEmission', {'Color': hexc('#ff6a1a'), 'Strength': n.math('MULTIPLY', lava, n.math('SUBTRACT', 7., n.math('MULTIPLY', hf, 6.)))}); em2 = n.node('ShaderNodeEmission', {'Color': hexc('#8fe9ff'), 'Strength': n.math('MULTIPLY', ring, 3.)})
        a1 = n.node('ShaderNodeAddShader', {0: p.outputs[0], 1: em.outputs[0]}); a2 = n.node('ShaderNodeAddShader', {0: a1.outputs[0], 1: em2.outputs[0]}); s.m = finish(m, n, a2.outputs[0])
        s.root = empty('pl'); s.o = ball('planet', r, s.m, s.root, sub=6)
        m, n = new_mat('clouds'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; tc = n.node('ShaderNodeVectorMath', {0: tc, 1: (1.3, 1.3, 2.6)}, operation='MULTIPLY').outputs[0]
        c = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 2.4 / r, 'Detail': 14., 'Roughness': .68, 'Distortion': .45}).outputs[0]; c2 = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 7.5 / r, 'Detail': 12., 'Roughness': .70, 'Distortion': .8}).outputs[0]; c = n.math('ADD', n.math('MULTIPLY', c, .68), n.math('MULTIPLY', c2, .32)); al = n.math('MULTIPLY', n.ramp(c, [(.485, (0, 0, 0, 1)), (.56, (.42,) * 3), (.66, (1, 1, 1, 1))]), n.val(.9, 'k'), cl=True)
        p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': n.rgb((1, 1, 1, 1), 'col'), 'Roughness': .9, 'Alpha': al, 'Emission Color': (1, 1, 1, 1), 'Emission Strength': .05}); s.cm = finish(m, n, p.outputs[0]); s.c = ball('clouds', r * 1.018, s.cm, s.root, sub=6)
        m, n = new_mat('atmo'); lw = n.node('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; nd = n.math('SUBTRACT', 1., lw); a = n.ramp(nd, [(0., (0, 0, 0, 1)), (.10, (.05,) * 3), (.20, (.17,) * 3), (.31, (.36,) * 3), (.50, (.20,) * 3), (.75, (.07,) * 3), (1., (.02,) * 3)])
        vt = n.node('ShaderNodeVectorTransform', {0: n.node('ShaderNodeTexCoord').outputs['Object']}, vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD'); sd = n.node('ShaderNodeVectorMath', {0: n.node('ShaderNodeVectorMath', {0: vt.outputs[0]}, operation='NORMALIZE').outputs[0], 1: Vector((-.62, -.55, .56)).normalized()}, operation='DOT_PRODUCT').outputs['Value']; a = n.math('MULTIPLY', a, n.math('ADD', n.math('MULTIPLY', n.math('ADD', sd, .40, cl=True), 2.0), .03))
        e = n.node('ShaderNodeEmission', {'Color': n.rgb(hexc('#ff9a4a'), 'col'), 'Strength': n.val(1.35, 'emit')}); tr = n.node('ShaderNodeBsdfTransparent'); s.am = finish(m, n, n.shmix(a, tr.outputs[0], e.outputs[0])); s.a = ball('atmo', r * 1.05, s.am, s.root, sub=6)
        for o in (s.a, s.c): o.visible_shadow = False
    def set(s, rot, tilt=.38, modern=0., haze=1., front=-1., ring=0., ice=0., blue=0., atm=None, clouds=.9, cloudc=(1, 1, 1, 1), crot=0.):
        s.root.rotation_euler = Euler((.12, tilt, 0)); s.o.rotation_euler = (0, 0, rot); s.c.rotation_euler = (0, 0, rot * 1.0 + crot)
        for k, v in dict(modern=modern, haze=haze, front=front, ring=ring, ice=ice, blue=blue).items(): setv(s.m, k, v)
        setv(s.cm, 'k', clouds); s.cm.node_tree.nodes['col'].outputs[0].default_value = cloudc; s.am.node_tree.nodes['col'].outputs[0].default_value = atm or hexc('#ff9a4a')
def space(seed=0):
    world(hexc('#0a0d1c'), .20); backdrop('#070812', '#05060e', '#020308', y=40, size=60, glow=('#141c3a', .55, .55, .40, .5))
    r = random.Random(seed); m = emitm('star', (1, .96, .9, 1), 3.5); g = np.random.default_rng(seed); n = 520; V, F = ico(1)
    P = np.stack([g.uniform(-12, 12, n), g.uniform(24, 34, n), g.uniform(-20, 20, n)], 1); R = .008 + .032 * g.random(n) ** 5; mesh_obj('stars', (P[:, None] + V[None] * R[:, None, None]).reshape(-1, 3), [tuple(i + j * len(V) for i in f) for j in range(n) for f in F], m)
    light('SUN', (-7, -5, 5.5), 6.4, (1, .96, .90), .02); light('AREA', (6, 3, -3), 26, (.45, .55, 1.), 5)
def moon(r):
    m, n = new_mat('moon'); nv = n.node('ShaderNodeVectorMath', {0: n.node('ShaderNodeTexCoord').outputs['Object']}, operation='NORMALIZE').outputs[0]; im = n.node('ShaderNodeTexEnvironment', {'Vector': n.node('ShaderNodeVectorMath', {0: nv, 1: (1., -1., 1.)}, operation='MULTIPLY').outputs[0]}); im.image = bpy.data.images.load(HERE + '/tex/moon_1k.jpg'); bp = n.node('ShaderNodeBump', {'Strength': .35, 'Distance': .03 * r, 'Height': im.outputs[0]})
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': im.outputs[0], 'Roughness': .95, 'Specular IOR Level': .1, 'Normal': bp.outputs[0]}); return ball('moon', r, finish(m, n, p.outputs[0]), sub=6)

def s02a():
    space(1); P = Planet(1.55); M = moon(.30); C = Cam(60)
    def u(t):
        k = clamp((t - 6.5) / 3.8); sp = 2.9 - (t - 6.5) * .7 - 13.5 * ss(t, 6.8, 9.6); old = ss(t, 8.3, 9.15)
        P.root.location = (0, 0, .35); P.set(sp + 1.29, modern=1 - old, haze=old, clouds=lerp(.78, .35, old), cloudc=vlerp((1, 1, 1, 1), hexc('#ffd9a0'), old), atm=vlerp(hexc('#58b8ff'), hexc('#ff9440'), old), crot=.4 * t)
        a = 2.2 - 1.3 * (t - 6.5) - 5 * ss(t, 6.8, 9.6); R = lerp(3.4, 2.5, old); M.location = (R * math.cos(a), 1.2 + R * math.sin(a) * .9, .9 + .5 * math.cos(a)); M.scale = (lerp(1, 1.35, old),) * 3
        C.set((0, -lerp(13.4, 11.6, ss(t, 6.4, 10.2)), .3), (0, 0, .08), t=t, roll=.05 * math.sin(t))
    return u
def s03c():
    space(2); P = Planet(1.75); C = Cam(60); O = Mols('o', 10, hexc('#ff3b30'), r=.075); [setattr(o, 'visible_shadow', False) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('o_')]; r = random.Random(8); sd = [(r.uniform(-1., .75), r.uniform(-.7, .9), r.uniform(0, .9)) for _ in range(10)]
    def u(t):
        br = clamp((t - 37.55) / 1.9); fr = lerp(-.35, 2.6, br * br * (3 - 2 * br)); fz = ss(t, 39.7, 41.05); bl = ss(t, 37.9, 39.6)
        P.root.location = (0, 0, .32); P.set(.35 + .16 * (t - 35), haze=1., front=fr, ring=bump(t, 37.4, 37.7, 38.9, 39.4), ice=fz, blue=bl, clouds=lerp(.35, .8, bl), cloudc=vlerp(hexc('#ffd9a0'), (1, 1, 1, 1), bl), atm=vlerp(hexc('#ff9440'), hexc('#55b9ff'), bl), crot=.05 * t)
        for i, (x, z, d) in enumerate(sd):
            k = clamp((t - 37.0 - d) / 1.6); dr = Vector((x, -1.25, z)).normalized(); O.set(i, Vector((0, 0, .32)) + dr * lerp(1.6, 3.6, k) + Vector((0, 0, .5 * k)), 1.25 * math.sin(k * math.pi) ** .5 if 0 < k < 1 else 0, 2 * t + i)
        C.set((0, -keys(t, (35, 12.3), (37.5, 12.9), (39.5, 13.4), (41.3, 12.2)), .3), (0, 0, .05), t=t, shake=.025 * bump(t, 37.6, 37.75, 37.9, 38.4), roll=-.03 * math.sin(t))
    return u

# ---------- архейский пейзаж ----------
def s02b():
    HZ = hexc('#a8764c'); world(hexc('#8a5f45'), .42); C = Cam(38)
    m, n = new_mat('sky'); tc = n.node('ShaderNodeTexCoord').outputs['Generated']; sx = n.node('ShaderNodeSeparateXYZ', {0: tc}); c = n.ramp(sx.outputs[2], [(.46, hexc('#cfa071')), (.53, hexc('#b57c4a')), (.62, hexc('#83502f')), (.76, hexc('#4a2c26')), (.92, hexc('#1f1519'))])
    w = n.node('ShaderNodeTexNoise', {'Vector': n.node('ShaderNodeVectorMath', {0: n.node('ShaderNodeVectorMath', {0: tc, 1: n.node('ShaderNodeCombineXYZ', {0: n.val(0., 'time')}).outputs[0]}, operation='ADD').outputs[0], 1: (3., 1., 11.)}, operation='MULTIPLY').outputs[0], 'Scale': 1.5, 'Detail': 12., 'Roughness': .62, 'Distortion': .35}).outputs[0]
    c = n.mix(n.math('MULTIPLY', n.math('SUBTRACT', w, .48, cl=True), 2.0, cl=True), c, hexc('#d3a27a')); e = n.node('ShaderNodeEmission', {'Color': c, 'Strength': 1.}); skym = finish(m, n, e.outputs[0]); sk = mesh_obj('sky', np.array([[-90, 95, -110], [90, 95, -110], [90, 95, 110], [-90, 95, 110]], float), [(0, 1, 2, 3)], skym, smooth=False)
    ball('sun', 1.9, emitm('sunm', hexc('#fff0d0'), 9.), None, (-13, 88, 14), 5); mo = ball('moon2', 8.5, None, None, (11, 90, 33), 5)
    m, n = new_mat('mm'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; z = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': .28, 'Detail': 4.}).outputs[0]; v = n.node('ShaderNodeTexVoronoi', {'Vector': tc, 'Scale': .42}).outputs['Distance']
    c = n.mix(n.ramp(z, [(.4, (0, 0, 0, 1)), (.6, (1, 1, 1, 1))]), hexc('#a8754c'), hexc('#c99a6c')); c = n.mix(n.ramp(v, [(.16, (.5,) * 3), (.24, (0, 0, 0, 1))]), c, hexc('#936039')); mo.data.materials.append(finish(m, n, n.node('ShaderNodeEmission', {'Color': c, 'Strength': .95}).outputs[0]))
    # океан
    N = 150; gx = np.linspace(-1, 1, N); gx = np.sign(gx) * np.abs(gx) ** 1.6 * 45; gy = 78 * np.linspace(0, 1, N) ** 2.2 - 9; X, Y = np.meshgrid(gx, gy); F = [(i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j) for i in range(N - 1) for j in range(N - 1)]
    m, n = new_mat('ocean'); lw = n.node('ShaderNodeLayerWeight', {'Blend': .25}).outputs['Facing']; geo = n.node('ShaderNodeNewGeometry').outputs['Position']; pz = n.node('ShaderNodeSeparateXYZ', {0: geo}).outputs[2]
    c = n.ramp(n.math('ADD', n.math('MULTIPLY', pz, 1.3), .5), [(.25, hexc('#04251c')), (.5, hexc('#0b4a35')), (.72, hexc('#1f7a5c')), (.95, hexc('#6fb898'))]); gm = n.node('ShaderNodeVectorMath', {0: n.node('ShaderNodeVectorMath', {0: geo, 1: (1., 1.7, 1.)}, operation='MULTIPLY').outputs[0], 1: n.node('ShaderNodeCombineXYZ', {0: n.val(0., 'w1'), 1: n.val(0., 'w2'), 2: n.val(0., 'w3')}).outputs[0]}, operation='ADD').outputs[0]; nz = n.node('ShaderNodeTexNoise', {'Vector': gm, 'Scale': 1.5, 'Detail': 9., 'Roughness': .58, 'Distortion': .4}).outputs[0]
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .13, 'Specular IOR Level': .5, 'Emission Color': c, 'Emission Strength': .20, 'Normal': n.node('ShaderNodeBump', {'Strength': .85, 'Distance': .20, 'Height': nz}).outputs[0]}); om = finish(m, n, fogged(n, p.outputs[0], HZ, 22, 75, .9))
    sea_ = mesh_obj('ocean', np.stack([X, Y, X * 0], -1).reshape(-1, 3), F, om)
    def rockm(nm, a, b, lava=0.):
        m, n = new_mat(nm); geo = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeTexNoise', {'Vector': geo, 'Scale': 1.4, 'Detail': 14., 'Roughness': .66}).outputs[0]; c = n.mix(n.ramp(nz, [(.35, (0, 0, 0, 1)), (.65, (1, 1, 1, 1))]), hexc(a), hexc(b)); p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .75, 'Normal': n.node('ShaderNodeBump', {'Strength': .9, 'Distance': .5, 'Height': nz}).outputs[0]}); sh = p.outputs[0]
        if lava:
            at = n.node('ShaderNodeAttribute', attribute_name='lava').outputs['Fac']; at = n.math('MULTIPLY', at, n.ramp(n.node('ShaderNodeTexNoise', {'Vector': geo, 'Scale': 2.6, 'Detail': 10., 'Roughness': .7}).outputs[0], [(.40, (.12,) * 3), (.60, (1, 1, 1, 1))])); em = n.node('ShaderNodeEmission', {'Color': n.ramp(at, [(.2, hexc('#ff3b0a')), (.9, hexc('#ffd45a'))]), 'Strength': n.math('MULTIPLY', at, n.val(8., 'heat'))}); sh = n.shmix(n.math('MULTIPLY', at, 2., cl=True), sh, em.outputs[0])
        return finish(m, n, fogged(n, sh, HZ, 18, 80, .85))
    def cone(nm, cx, cy, H, W, mat, seed, crater=.9, lava=False):
        K = 170; q = np.linspace(-1, 1, K) * W * 3.2; x, y = np.meshgrid(q, q); r = np.hypot(x, y); a = np.arctan2(y, x); g = np.random.default_rng(seed); ph = g.uniform(0, TAU, 6)
        rid = sum(np.cos(a * k + ph[i] + .25 * r) * w_ for i, (k, w_) in enumerate(((5, .5), (9, .35), (14, .25), (23, .15)))); z = H * np.exp(-(r / W) ** .95) * 1.25; z = z * (1 + .09 * rid * np.clip(r / W, 0, 1)); z = np.where(r < crater, np.minimum(z, H * np.exp(-(crater / W) ** .95) * 1.25 - .35 * (1 - (r / crater) ** 2) * crater), z) - .55
        o = mesh_obj(nm, np.stack([x + cx, y + cy, z], -1).reshape(-1, 3), [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(K - 1) for j in range(K - 1)], mat)
        if lava:
            l = np.zeros_like(r)
            for a0, L, wd in ((-1.9, 6.5, .13), (-1.25, 9., .10), (-2.5, 5., .10), (-.7, 5.5, .08)): d = np.abs((a - a0 - .16 * np.sin(r * 1.1 + a0 * 3) + math.pi) % TAU - math.pi) * r; l = np.maximum(l, np.clip(1 - d / (wd * (1 + .12 * r)), 0, 1) * np.clip((L - r) / 1.5, 0, 1))
            l = np.maximum(l, np.clip((crater * 1.02 - r) / .25, 0, 1)); at = o.data.attributes.new('lava', 'FLOAT', 'POINT'); at.data.foreach_set('value', l.ravel().astype(np.float32))
        return H * math.exp(-(crater / W) ** .95) * 1.25 - .55
    vm = rockm('volc', '#120d0e', '#3a2620', 1.); top = cone('volcano', 3.2, 31, 13, 5.6, vm, 1, .95, True); cone('v2', -14, 46, 8, 5, rockm('r2', '#2a1c1c', '#5a3c30'), 2); cone('v3', 19, 55, 11, 6, rockm('r3', '#2a1c1c', '#5a3c30'), 3)
    # строматолиты и камни на мелководье
    r = random.Random(5); st = rockm('strom', '#2c261f', '#6e5d44'); rk = rockm('rock', '#141213', '#37302f')
    def lump(nm, x, y, R, h, mat, sd):
        V, F2 = ico(4); g = random.Random(sd); a, b = g.random() * 6, g.random() * 6; d = 1 + .10 * np.sin(4 * V[:, 0] + a) + .08 * np.sin(5 * V[:, 1] + b) + .05 * np.sin(11 * V[:, 2] + a); o = mesh_obj(nm, V * d[:, None] * np.array([R, R, h]), F2, mat); o.location = (x, y, -.12); return o
    for i in range(15): x = r.uniform(-4.2, 4.2); y = r.uniform(1.5, 8); x += math.copysign(.9, x); R = r.uniform(.22, .5); lump(f'st{i}', x, y, R, R * r.uniform(.8, 1.25), st, i)
    for i in range(6): lump(f'rk{i}', r.choice([-1, 1]) * r.uniform(2.4, 5.5), r.uniform(4, 15), r.uniform(.5, 1.2), r.uniform(.7, 1.5), rk, 50 + i)
    # дым
    m, n = new_mat('smoke'); g = n.node('ShaderNodeObjectInfo').outputs['Random']; c = n.mix(g, hexc('#1f1819'), hexc('#54403a')); nz = n.node('ShaderNodeTexNoise', {'Vector': n.node('ShaderNodeTexCoord').outputs['Object'], 'Scale': 1.8, 'Detail': 3.}).outputs[0]
    p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': 1., 'Subsurface Weight': .5, 'Subsurface Scale': .8, 'Emission Color': c, 'Emission Strength': .05, 'Normal': n.node('ShaderNodeBump', {'Strength': .6, 'Distance': .5, 'Height': nz}).outputs[0]}); sm = finish(m, n, fogged(n, p.outputs[0], HZ, 18, 90, .6))
    PV, PF = ico(3); NP = 90; kp = len(PV); PU = [(r.random(), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.7, 1.3)) for _ in range(NP)]; plume = mesh_obj('plume', np.zeros((NP * kp, 3)), [tuple(i + j_ * kp for i in f) for j_ in range(NP) for f in PF], sm)
    md = plume.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .15; md.use_smooth_shade = True; tx = bpy.data.textures.new('tx', 'CLOUDS'); tx.noise_scale = 1.0; tx.noise_depth = 5; md = plume.modifiers.new('d', 'DISPLACE'); md.texture = tx; md.strength = 1.25; md.mid_level = .45; md.texture_coords = 'OBJECT'; dr = empty('dr'); md.texture_coords_object = dr; md = plume.modifiers.new('s', 'SMOOTH'); md.iterations = 1
    bm_ = emitm('bomb', hexc('#ff8a2a'), 6.); BM = [(ball(f'bb{i}', .065, bm_, sub=3), r.random() * 1.7, r.uniform(-1, 1), r.uniform(.7, 1.2)) for i in range(16)]
    light('SUN', (-6, -3, 8), 2.2, (1, .86, .70), .1); light('SUN', (-13, 88, 20), 4.5, (1, .74, .50), .04); light('POINT', (3.2, 28.6, top + 1.2), 2200, hexc('#ff6a1a'), 1.); mt = [(ball(f'mt{i}', .12, emitm(f'mtm{i}', hexc('#fff2c0'), 9.), sub=3), Tube(f'mtt{i}', 12, 8, emitm(f'mtq{i}', hexc('#ffb45a'), 3., .8))) for i in range(2)]
    def u(t):
        z = .07 * np.sin(.9 * X + 1.6 * t) * np.cos(.5 * Y - .7 * t) + .08 * np.sin(1.3 * Y + .5 * X - 1.9 * t) + .055 * np.sin(2.9 * X - 1.7 * Y + 2.3 * t) + .03 * np.sin(5.3 * X + 3.1 * Y - 3 * t); upd(sea_, np.stack([X, Y, z * np.clip(1.3 - Y / 60, .15, 1)], -1).reshape(-1, 3)); setv(skym, 'time', .006 * t); setv(om, 'w1', .35 * t); setv(om, 'w2', -.5 * t); setv(om, 'w3', .45 * t)
        VV = np.zeros((NP, kp, 3)); dr.location = (-.6 * t, 0, 1.5 * t)
        for q, (ph, dx, dy, sc) in enumerate(PU):
            k = (t * .10 + ph) % 1; h = k ** .85 * 15; sz = sc * (.42 + 2.1 * k ** .8) * min(1, (1 - k) * 5) * min(1, k * 14 + .25); VV[q] = np.array([3.2 + dx * (.35 + 2.6 * k) - 6.5 * k ** 1.6, 31 + dy * (.4 + 1.8 * k), top + .1 + h]) + PV * max(sz, .01)
        upd(plume, VV.reshape(-1, 3))
        for o, ph, dx, v in BM: k = ((t + ph) % 1.7) / 1.7; o.location = (3.2 + dx * 4.5 * k, 30 - 1.5 * k, top + v * 13 * k - 15 * k * k); s = 1. if k < .92 else 1e-3; o.scale = (s, s, s)
        for i, (o, T) in enumerate(mt):
            k = clamp((t - (12.9, 13.7)[i]) / .75); a = Vector(((-14, 40, 34), (10, 50, 44))[i]); b = Vector(((-4, 60, 17), (-9, 70, 25))[i]); p = a.lerp(b, k); d = (a - b).normalized(); vis = 0 < k < 1; o.hide_render = T.o.hide_render = not vis; o.location = p; T.set(np.array([p + d * x for x in np.linspace(0, 6, 12)]), np.linspace(.12, .01, 12)); o.scale = (1.4,) * 3
        k = ss(t, 11.9, 14.4); cz = lerp(1.9, 3.2, k) + .1 * math.sin(t); tz = keys(t, (10., -1.6), (12.0, .4), (14.2, 9.6), (15.4, 8.4), (19.3, 8.0)); C.set((lerp(-1.6, .4, ss(t, 10, 15)), lerp(-7.5, -9.5, k), cz), (lerp(-.4, 1.2, ss(t, 10, 15)), 22, tz), t=t, lens=lerp(33, 27, k))
    return u, lambda t: dict(V=(3.2, 31, top))

# ---------- микробы-хозяева ----------
def s02c():
    env = sea(**AN, seed=3); C = Cam(60, .3)
    A = [Archaeon('A0', seed=2, n_arm=8, arm_len=.9, dna=False, voxel=.03), Archaeon('A1', base='#8f6bff', deep='#3a1f9e', rim='#d9ccff', iris='#ffb020', seed=5, n_arm=6, arm_len=.6, dna=False, voxel=.03, size=(.95, .9, .95)), Archaeon('A2', base='#22c7c7', deep='#0b5f8a', rim='#c2fff4', iris='#ff5d8f', seed=8, n_arm=10, arm_len=.5, dna=False, voxel=.03, size=(.9, .85, 1.15))]
    B = [Bacterium('B0', hairs=12), Bacterium('B1', base='#ffd43b', deep='#e08e00', rim='#fff3bf', iris='#d6336c', seed=6, L=1.25, r=.55, flag=False, hairs=26), Bacterium('B2', base='#4dabf7', deep='#1864ab', rim='#d0ebff', iris='#e8590c', seed=9, L=1.9, r=.42)]
    pa = [(-.55, 0, -.36, .57), (.70, .3, -.62, .52), (.10, -.1, -1.42, .46)]; pb = [(-.42, -.1, 1.62, .70), (.70, .3, 1.08, .70), (-.60, .9, .82, .60)]
    def u(t):
        env(t); ub = bump(t, 20.95, 21.2, 21.6, 21.85); ua = bump(t, 21.75, 22.0, 22.8, 23.)
        for i, (o, (x, y, z, s)) in enumerate(zip(A, pa)): e = pop(t, 19.15 + .12 * i, .7); o.pose((x + lerp((-3, 3, 0)[i], 0, e), y - .5 * ua, z + lerp((0, 0, -3)[i], 0, e) + .07 * math.sin(2 * t + i)), (0, .12 * math.sin(1.7 * t + i * 2), 0), s * (1 + .16 * ua)); o.update(t + i, look=(.2 * math.sin(t + i), .1 + .3 * ub), open=.25 + .5 * ua, smile=.9, sq=.10 * math.sin(10 * t + i) * ua)
        for i, (o, (x, y, z, s)) in enumerate(zip(B, pb)): e = pop(t, 19.25 + .12 * i, .7); o.pose((x + lerp((-3, 3, -3)[i], 0, e), y - .5 * ub, z + .09 * math.sin(2.3 * t + i)), (0, .15 * math.sin(2 * t + i) - .1, 0), s * (1 + .2 * ub)); o.update(t + i, look=(.1, -.1 - .3 * ua), open=.25 + .5 * ub, smile=.9, sq=.10 * math.sin(10 * t + i) * ub)
        C.set((0, -lerp(10.8, 9.9, ss(t, 19.2, 22.8)), .0), (0, 0, -.28), t=t)
    return u, lambda t: dict(A=(0, 0, -.6), B=(0, 0, 1.2))

# ---------- цианобактерии и фотосинтез ----------
def s03a():
    env = sea(**{**AN, 'glow': ('#fffbd0', .5, .82, .42, .95)}, rays=.9, seed=11, k=1.1); C = Cam(60, .26); Z = [Cyano('Z0', 9, .40, 5), Cyano('Z1', 11, .30, 9), Cyano('Z2', 9, .27, 3)]
    red = solid('Om', hexc('#ff3b30'), rough=.18, emit=.35, coat=1.); wh = solid('Hm', hexc('#f4fbff'), rough=.18, emit=.45, coat=1.); OO = [ball(f'O{i}', .22, red, sub=4) for i in (0, 1)]; HH = [ball(f'H{i}', .135, wh, sub=4) for i in range(4)]; bb = ball('bub', .62, bubblem('bubm'), sub=5)
    ph = emitm('photon', hexc('#ffe9a0'), 7.); r = random.Random(3); PH = [(ball(f'p{i}', .045, ph, sub=3), r.uniform(-1.3, 1.3), r.random() * 1.1, r.uniform(-.3, .3)) for i in range(34)]; SM = Mols('sm', 16, hexc('#ff3b30'), r=.075); sd = [(r.uniform(-1.1, 1.1), r.random() * .9, r.uniform(-.3, .3)) for _ in range(16)]; sun = light('AREA', (0, -2, 7), 0, (1, .95, .6), 3)
    def u(t):
        env(t); inn = ss(t, 22.6, 24.0); shine = bump(t, 25.6, 26.4, 28.4, 29.4); sun.data.energy = 1500 * shine; job = bump(t, 28.9, 29.2, 30.6, 31.2)
        Z[0].pose((lerp(-4.6, 0, inn), 0, .52 + .05 * math.sin(2 * t)), (0, .10 * math.sin(.9 * t) - .08, 0), .62); Z[0].update(t, look=(0, lerp(-.05, .8, shine)), open=.35 + .3 * shine + .5 * job * abs(math.sin(9 * t)), glow=.55 * shine + .25 * job)
        Z[1].pose((lerp(4.6, .35, ss(t, 23, 24.6)), 2., 1.75), (0, .2, 0), .62); Z[1].update(t + 2, look=(0, .5 * shine), glow=.4 * shine); Z[2].pose((lerp(-4.6, -.45, ss(t, 23.2, 25.)), 2.4, 2.75), (0, -.2, 0), .62); Z[2].update(t + 5, look=(0, .5 * shine), glow=.4 * shine)
        for o, x, d, dx in PH: k = ((t - 25.7 - d) % 1.1) / 1.1 if t > 25.7 + d and t < 29.2 else 0; o.location = (x + dx * k, -.35, lerp(3.4, .45, k)); s = min(1, 5 * (1 - k)) if k > 0 else 1e-4; o.scale = (s * .32, s * .32, s * 4.2)
        # 2 H2O → O2 + 4H: молекулы воды, вспышка, разрыв
        ap = pop(t, 27.05, .6); sp = ss(t, 28.0, 28.55); up = ss(t, 30.35, 31.3); mg = ss(t, 28.25, 28.95); base = [(-.60, -1.1, -.52), (.60, -1.1, -.52)]; ce = Vector((0, -1.1, -.58 + .05 * math.sin(3 * t))).lerp(Vector((0, -2.6, .10)), up)
        for i in (0, 1):
            w = Vector(base[i]) + Vector((0, 0, .06 * math.sin(3 * t + i * 2))); tgt = ce + Vector(((-.135, .135)[i], 0, 0)); an = .8 * up * math.sin(6 * t); tgt = ce + Vector(((-.135, .135)[i] * math.cos(an), 0, (-.135, .135)[i] * math.sin(an))); OO[i].location = w.lerp(tgt, mg); OO[i].scale = (ap + 1e-4,) * 3
            for j in (0, 1):
                a = math.radians((218, 322)[j]) + .15 * math.sin(4 * t + i); h = w + Vector((math.cos(a), -.05, math.sin(a))) * .27 * (1 + .12 * math.sin(26 * t) * bump(t, 27.6, 27.9, 28.0, 28.1)); q = i * 2 + j; to = Vector(((-.85, -.28, .28, .85)[q], -.2, .52)); hh = h.lerp(to, sp) + Vector((0, 0, -.35 * math.sin(sp * math.pi))); HH[q].location = hh; HH[q].scale = (ap * (1 - ss(t, 28.4, 28.6)) + 1e-4,) * 3
        bb.location = ce; bb.scale = (pop(t, 28.8, .5) * (1 + .03 * math.sin(7 * t)) + 1e-4,) * 3
        for i, (x, d, dx) in enumerate(sd): k = clamp((t - 29.0 - d) / 1.9); SM.set(i, (x + dx * k + .1 * math.sin(5 * t + i), -.5, .72 + 3.6 * k), (pop(t, 29.0 + d, .3) if k < .98 else 0), 2 * t + i)
        C.set((0, -keys(t, (22.6, 9.4), (25, 8.6), (31.5, 7.8)), .15), (0, 0, keys(t, (22.6, .4), (26.5, .10), (28., -.02), (31.5, -.02))), t=t)
    return u, lambda t: dict(Z=(0, 0, .28), W=(0, -1.1, -.52), O=tuple(bb.location))

# ---------- океан ржавеет ----------
def s03b():
    env = sea(**AN, seed=12, rays=.6); bdm = bpy.data.materials['bd']; setc = lambda k, c: setattr(bdm.node_tree.nodes[k].outputs[0], 'default_value', c); setc('tint0', hexc('#5e1f12')); setc('tint1', hexc('#ff9a5a')); C = Cam(60, .3); g = np.random.default_rng(4); n = 170; V, F = ico(3); kf = len(V); FF = [tuple(i + j * kf for i in f) for j in range(n) for f in F]
    G = mesh_obj('fe', np.zeros((n * kf, 3)), FF, solid('fem', hexc('#6fae8c'), rough=.3, metal=.55, emit=.12)); Ru = mesh_obj('ru', np.zeros((n * kf, 3)), FF, solid('rum', hexc('#c9481a'), rough=.8, emit=.10, coat=0)); P = np.stack([g.uniform(-1.9, 1.9, n), g.uniform(-1.6, 2.5, n), g.uniform(-1.6, 3.2, n)], 1); R = g.uniform(.04, .085, n); T0 = 31.9 + (3.2 - P[:, 2]) * .22 + g.uniform(0, .9, n)
    cr = 1 + .09 * np.sin(3 * V[:, 0] + 1) + .08 * np.sin(4 * V[:, 1]) + .08 * np.sin(3 * V[:, 2] + 2); O = Mols('o2', 16, hexc('#ff3b30'), r=.09); r = random.Random(1); od = [(r.uniform(-1.4, 1.4), r.uniform(-1.4, .6), r.uniform(0, 1.6)) for _ in range(16)]
    LY = []; cols = ['#4a1a10', '#7a3216', '#38302f', '#8f4722', '#541c0e', '#443937', '#803a18']
    for i, c in enumerate(cols):
        K = 60; x, y = np.meshgrid(np.linspace(-4, 4, K), np.linspace(-2.6, 6, K)); m = solid(f'ly{i}', hexc(c), rough=.85, coat=0, emit=.12); o = mesh_obj(f'ly{i}', np.zeros((K * K * 2, 3)), [(a * K + b, a * K + b + 1, (a + 1) * K + b + 1, (a + 1) * K + b) for a in range(K - 1) for b in range(K - 1)] + [(b, b + K * K, b + 1 + K * K, b + 1) for b in range(K - 1)], m); LY.append((o, x, y))
    def u(t):
        env(t); setv(bdm, 'tintf', .8 * ss(t, 32.6, 34.6)); q = P + .08 * np.stack([np.sin(t * 1.3 + P[:, 2] * 5), 0 * R, np.cos(t * 1.1 + P[:, 0] * 5)], 1); a = np.clip((t - T0) / .25, 0, 1); f = np.clip(t - T0 - .15, 0, None); qz = q.copy(); qz[:, 2] = np.maximum(q[:, 2] - .55 * f - .55 * f ** 2, -1.6); s1 = R * (1 - a); s2 = R * 1.35 * a * (qz[:, 2] > -1.59)
        upd(G, (q[:, None] + V[None] * s1[:, None, None]).reshape(-1, 3)); upd(Ru, (qz[:, None] + (V * cr[:, None])[None] * s2[:, None, None]).reshape(-1, 3))
        for i, (x, y, d) in enumerate(od): k = clamp((t - 31.2 - d) / 1.5); O.set(i, (x + .1 * math.sin(4 * t + i), y, lerp(3.6, -.9, k)), 1.1 * (1 - ss(k, .82, 1.)) * (k > 0), 2 * t + i)
        H = -2.75
        for i, (o, x, y) in enumerate(LY):
            h = .27 * ss(t, 32.3 + .30 * i, 32.9 + .30 * i); H0 = H; H = H + h; wv = .05 * np.sin(1.3 * x + i) + .04 * np.sin(1.9 * y + 2 * i); z = H + wv * (h > .001); V1 = np.stack([x, y, z], -1).reshape(-1, 3); V2 = V1.copy(); V2[:, 2] = H0 - .05; upd(o, np.vstack([V1, V2])); o.hide_render = h < .002
        C.set((0, -9.4, lerp(.4, -.75, ss(t, 32, 34.5))), (0, 0, lerp(.35, -.28, ss(t, 32, 34.5))), t=t)
    return u

# ---------- кислород — яд ----------
def s03d():
    env = sea('#a9d8ff', '#3f7fb8', '#16264f', seed=13, glow=('#ffd9c9', .5, .7, .3, .5)); C = Cam(60, .28)
    A = [Archaeon('A0', seed=2, n_arm=8, arm_len=.95, dna=False, voxel=.027), Archaeon('A1', base='#8f6bff', deep='#3a1f9e', rim='#d9ccff', iris='#ffb020', seed=5, n_arm=6, arm_len=.6, dna=False, voxel=.027, size=(.95, .9, .95))]; B = [Bacterium('B1', base='#ffd43b', deep='#e08e00', rim='#fff3bf', iris='#d6336c', seed=6, L=1.25, r=.55, flag=False, hairs=26)]; O = Mols('o2', 20, hexc('#ff2a2a'), r=.11, bubcol=(1, .7, .65, 1)); r = random.Random(12); sd = [(r.uniform(-1.6, 1.6), r.uniform(-1.6, .4), r.uniform(0, 1.8), r.uniform(1.5, 2.2)) for _ in range(20)]
    pl = [(-.42, 0, .72, .82), (.72, .5, -.72, .66), (-.62, -.2, -1.05, .70)]
    def u(t):
        env(t)
        for i, (o, (x, y, z, s)) in enumerate(zip([*A, *B], pl)):
            sick = ss(t, 42.1 + .25 * i, 43.1 + .25 * i); o.pose((x + .025 * math.sin(40 * t + i) * sick, y, z + .05 * math.sin(2 * t + i) - .28 * ss(t, 43.3, 44.6)), (0, (.12 * math.sin(2 * t + i)) * (1 - sick) + (.38, -.42, .35)[i] * sick, 0), s); o.mat.node_tree.nodes['tint'].outputs[0].default_value = hexc('#5d6148'); setv(o.mat, 'tintf', .72 * sick); kw = dict(look=(.5 * math.sin(4 * t + i) * sick, lerp(.6, -.2, sick)), open=lerp(.5, .28, sick), smile=lerp(-.2, -.9, sick), pupil=lerp(.75, .55, sick), squint=.75 * sick, brow=-.3 * sick, close=0.); kw.update(dict(wob=1 + 1.7 * sick, arm_k=1 - .45 * sick) if i < 2 else dict(infl=1 - .22 * sick)); o.update(t + i, **kw)
        for i, (x, y, d, sp) in enumerate(sd): k = ((t - 40.6 - d) / sp) % 1 if t > 40.6 + d else 0; O.set(i, (x + .15 * math.sin(3 * t + i), y, lerp(3.4, -3.4, k)), 1. * (k > 0), 2 * t + i)
        C.set((0, -9.9, .1), (0, 0, -.1), t=t, roll=.03 * math.sin(2.2 * t))
    return u
SHOTS = dict(s02a=(6.4, 10.25, s02a), s02b=(10.0, 19.4, s02b), s02c=(19.2, 22.95, s02c), s03a=(22.7, 31.55, s03a), s03b=(31.35, 35.15, s03b), s03c=(34.95, 41.35, s03c), s03d=(41.15, 44.45, s03d))
