from lib import *
from shots1 import sea
from shots2 import fogged, AN

class Clay:
    """мягкая «пластилиновая» фигура: эллипсоиды и трубки, слитые ремешем"""
    def __init__(s, name, parts, mat, parent=None, voxel=.04, smooth=6, sub=3):
        s.V0, F0 = ico(sub); s.parts = parts; F = []; off = 0; s.nt = 18
        for p in parts:
            if p[0] == 'e': F += [tuple(i + off for i in f) for f in F0]; off += len(s.V0)
            else: F += tube_faces(s.nt, 10, off); off += s.nt * 10 + 2
        s.o = mesh_obj(name, np.zeros((off, 3)), F, mat, parent); s.set(parts); m = s.o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True; m = s.o.modifiers.new('s', 'SMOOTH'); m.iterations = smooth
    def set(s, parts):
        L = []
        for p in parts:
            if p[0] == 'e':
                V = s.V0 * np.array(p[2])
                if len(p) > 3: V = V @ np.array(Euler(p[3]).to_matrix()).T
                L.append(V + np.array(p[1]))
            else: P = spline(np.array(p[1], float), s.nt); L.append(tube_verts(P, np.interp(np.linspace(0, 1, s.nt), np.linspace(0, 1, len(p[2])), p[2]), 10))
        upd(s.o, np.vstack(L))
def mito(name, parent, L=.42, mats={}):
    if not mats or 'a' not in mats: mats['a'] = gummy('mitoA', hexc('#ff8a2a'), hexc('#d9480f'), hexc('#ffd9a0'), alpha=.5, glow=.12); mats['b'] = solid('mitoB', hexc('#ffd23f'), emit=.7)
    e = empty(name, parent); T = Tube(name + 'a', 26, 16, mats['a'], e); u = np.linspace(-1, 1, 26); T.set(np.stack([u * L / 2, 0 * u, 0 * u], 1), L * .24 * np.clip(1 - np.abs(u) ** 3, .02, 1) ** .5)
    k = L / 2.1; xe = .43 * L; rf = lambda x: L * .24 * np.clip(1 - np.abs(x / (L / 2)) ** 3, .02, 1) ** .5; top = lambda x: .80 * rf(x) * np.clip(1 - (x / xe) ** 2, 0, 1) ** .2; e2 = empty(name + 'i', e); e2.rotation_euler = Euler((-.15, 0, .2))
    C = Inner(name + 'b', e2, xe, top, 6, .062 * k, .05 * k, .040 * k, sum(map(ord, name)), mats.get('in')); mats['in'] = C.mats; C.set(top, lambda x: 0 * x, lambda x: .25 * rf(x) + .02 * L); return e
class Nucleus:
    def __init__(s, name, r, parent, col='#7b4dff'):
        s.root = empty(name, parent); ball(name + 'o', r, gummy(name + 'm', hexc(col), hexc('#2b1a8f'), hexc('#d8c8ff'), alpha=.6, spots=.5), s.root, sub=5); ball(name + 'i', r * .38, solid(name + 'n', hexc('#ffb3f0'), emit=.5), s.root, (r * .15, .05, r * .1), 4)

# ---------- 6. ВЗРЫВ СЛОЖНОСТИ ----------
def s06a():
    env = sea('#b8f3ff', '#2a8fe6', '#1b2f8f', seed=21, glow=('#fff6d0', .5, .6, .34, .85), mote='#fff6d8'); C = Cam(60, .3); mats = {}
    A = Archaeon('A', dna=False, seed=2, n_arm=9, arm_len=.62, size=(1.35, 1.1, 1.4), eye=.29); setv(A.mat, 'dense', .62); N = Nucleus('N', .50, A.root); M = [mito(f'm{i}', A.root, .5, mats) for i in range(8)]; r = random.Random(4); mp = [(1.0 * math.cos(a), .25, .98 * math.sin(a) - .05) for a in [i / 8 * TAU + .35 for i in range(8)]]
    er = solid('er', hexc('#8fd3ff'), emit=.25); ER = [Tube(f'er{i}', 40, 8, er, A.root) for i in range(3)]
    cols = [('#ff8fb0', '#8a2fa2', '#ffd6e6', '#1fb6c9'), ('#b07bff', '#4a1f9e', '#e4d6ff', '#ffb020'), ('#ff7f6b', '#a02a5a', '#ffd9cf', '#2f9e44'), ('#5fc4ff', '#1b4fae', '#d6f1ff', '#e8590c'), ('#ffb45a', '#b0452a', '#ffe9c4', '#5b3df5'), ('#6fdc9a', '#157a5a', '#d9ffe0', '#d6336c')]
    K = [Archaeon(f'K{i}', *c, seed=20 + i, n_arm=0, dna=False, voxel=.036, size=(1, .95, 1), alpha=.72, sub=4) for i, c in enumerate(cols)]; KN = [Nucleus(f'KN{i}', .34, k.root, c[0]) for i, (k, c) in enumerate(zip(K, cols))]
    for i, k in enumerate(K): [mito(f'km{i}{j}', k.root, .36, mats).__setattr__('location', (.62 * math.cos(j * 2.1 + i), .1, .62 * math.sin(j * 2.1 + i))) for j in range(3)]
    for kn in KN: kn.root.location = (0, .1, -.42)
    pos = [(math.cos(a) * 1.02, (.35, -.25)[i % 2], .30 + math.sin(a) * 1.12) for i, a in enumerate([math.radians(x) for x in (90, 30, -30, -90, -150, 150)])]
    def u(t):
        env(t); g = pop(t, 78.45, 1.1, 1.3); cx = ss(t, 79.5, 80.0); hd = ss(t, 80.35, 81.1); sc = lerp(.62, 1.0, g) * lerp(1, .50, hd); A.pose((0, 0, .30 + .05 * math.sin(2 * t)), (0, .05 * math.sin(1.6 * t), 0), sc); burst = bump(t, 77.2, 77.6, 77.9, 78.4)
        A.update(t, look=(.1 * math.sin(t), lerp(.1, .2, hd)), face=(0, .75), open=.35 + .5 * burst + .25 * hd, smile=.95, arm_k=1 - .85 * hd, sq=-.12 * burst + .08 * math.sin(clamp((t - 78.5) / .8) * TAU), pupil=1.1)
        N.root.location = (.05, .15, -.52); N.root.scale = (max(1e-3, pop(t, 79.45, .5)),) * 3
        for i, (m, p) in enumerate(zip(M, mp)): e = pop(t, 76.75 + .09 * i, .5); m.location = (p[0] * (1 + .04 * math.sin(3 * t + i)), p[1], p[2] + .04 * math.cos(2.5 * t + i)); m.rotation_euler = (0, i * .8 + .3 * math.sin(1.4 * t + i), 0); m.scale = (max(1e-3, e) * (1 + .12 * math.sin(9 * t + i) * bump(t, 77, 77.3, 78, 78.4)),) * 3
        for i, T in enumerate(ER): a = np.linspace(.3 + .1 * i, 2.7 - .15 * i, 40) + math.pi; R = .66 + .12 * i; T.set(np.stack([.05 + R * np.cos(a) * 1.05, np.full(40, .2), -.52 + R * np.sin(a) * .8 + .035 * np.sin(a * 16 + 2 * t)], 1), .032 * cx * (1 - hd * .3) + 1e-4)
        for i, (k, p) in enumerate(zip(K, pos)):
            e = pop(t, 80.45 + .10 * i, .75, 1.5); q = ss(t, 80.4 + .10 * i, 81.0 + .1 * i); k.show(e > .02)
            if e > .02: q = lerp(.62, 1., q); k.pose((p[0] * q, p[1], lerp(.30, p[2], q) + .03 * math.sin(2.4 * t + i)), (0, .10 * math.sin(2 * t + i), 0), .50 * e + 1e-3); k.update(t + i * .7, look=(-.5 * math.cos(math.radians(90 - 60 * i)) * .6, -.4 * math.sin(math.radians(90 - 60 * i)) * .6), open=.35 + .3 * bump(t, 81.2, 81.4, 81.9, 82.1), smile=.95)
        C.set((0, -keys(t, (76.5, 5.2), (77.4, 7.8), (78.4, 8.4), (79.4, 9.8), (80.3, 10.0), (82.1, 9.2)), .25), (0, 0, lerp(-.02, -.12, ss(t, 77, 78.5))), t=t, shake=.02 * burst)
    return u, lambda t: dict(N=tuple(A.root.matrix_basis @ N.root.location), M=tuple(A.root.matrix_basis @ M[0].location))

class Trilobite:
    def __init__(s, name='tri'):
        s.root = empty(name); a = solid(name + 'a', hexc('#e8743b'), rough=.28, sss=.2, emit=.10, coat=.8); b = solid(name + 'b', hexc('#b23a2e'), rough=.3, sss=.2, emit=.08, coat=.8); c = solid(name + 'c', hexc('#ffc27a'), rough=.35, emit=.15)
        ball(name + 'h', 1, b, s.root, (0, 0, .62), 5, (.74, .26, .42)); ball(name + 'g', 1, a, s.root, (0, -.16, .60), 4, (.27, .24, .33)); s.seg = []
        for i in range(9): w = .70 - .035 * i; z = .32 - .155 * i; e = empty(f'{name}s{i}', s.root); e.location = (0, 0, z); ball(f'{name}x{i}', 1, a if i % 2 else c, e, (0, -.10, 0), 3, (.20, .17, .10)); [setattr(ball(f'{name}p{i}{sg}', 1, b if i % 2 else a, e, (sg * w * .52, 0, -.03), 3, (w * .48, .12, .10)), 'rotation_euler', (0, sg * .28, 0)) for sg in (-1, 1)]; s.seg.append((e, z))
        ball(name + 'py', 1, b, s.root, (0, 0, -1.12), 4, (.38, .15, .22)); lid = solid(name + 'l', hexc('#b23a2e'), emit=.1); s.eyes = [Eye(f'{name}e{k}', .17, hexc('#37b24d'), lid, s.root) for k in (0, 1)]; s.m = Mouth(name + 'mo', s.root, .02); s.ant = [Tube(f'{name}an{k}', 24, 6, c, s.root) for k in (0, 1)]
    def update(s, t, curl=0., look=(0, 0)):
        for i, (e, z) in enumerate(s.seg): e.location = (.03 * math.sin(4 * t - .6 * i), -.05 * math.sin(3 * t - .5 * i), z); e.rotation_euler = (0, .04 * math.sin(4 * t - .6 * i), 0)
        for k, sg in ((0, -1), (1, 1)):
            s.eyes[k].root.location = (sg * .36, -.24, .74); s.eyes[k].set(look, blink(t, 4)); w = np.linspace(0, 1, 24); s.ant[k].set(np.stack([sg * (.18 + .45 * w + .12 * np.sin(3 * w + 3 * t)), -.1 - .1 * w, .92 + .75 * w - .25 * w ** 2 + .05 * np.sin(5 * w - 4 * t)], 1), .032 * (1 - .7 * w))
        x = np.zeros(1); s.m.set(lambda X, Z: np.stack([X, np.full_like(X, -.43), Z], 1), 0, .46, .13, .3, .9)
class Opabinia:
    """пятиглазая опабиния — настоящий кембрийский зверь"""
    def __init__(s, name='opa'):
        s.root = empty(name); s.mat = gummy(name + 'm', hexc('#2ec4a6'), hexc('#0b6e7a'), hexc('#d3fff0'), alpha=.92, spots=.8); s.lid = solid(name + 'l', hexc('#2ec4a6'), emit=.12, sss=.2); s.c = Clay(name + 'b', s.parts(0), s.mat, s.root, .045); fm = gummy(name + 'f', hexc('#8ce99a'), hexc('#1b9e77'), hexc('#f0ffd0'), alpha=.8)
        s.fl = [(ball(f'{name}f{i}{sg}', 1, fm, s.root, sub=3, scale=(.34, .035, .12)), i, sg) for i in range(6) for sg in (-1, 1)]; s.eyes = [Eye(f'{name}e{i}', (.20, .22, .25, .22, .20)[i], hexc('#ff6b2c'), s.lid, s.root) for i in range(5)]; s.st = [Tube(f'{name}st{i}', 8, 8, s.lid, s.root) for i in range(5)]; s.m = Mouth(name + 'mo', s.root, .02)
        s.ep = [(-.62, -.35, .78), (-.36, -.42, 1.14), (0, -.45, 1.28), (.36, -.42, 1.14), (.62, -.35, .78)]
    def parts(s, t):
        w = lambda k: .07 * math.sin(3 * t - .8 * k); P = [('e', (0, -.05, .42), (.46, .38, .40))] + [('e', (w(i), .05 * i, .10 - .27 * i), (.40 - .035 * i, .28 - .02 * i, .22)) for i in range(6)]; q = .25 * math.sin(2.2 * t)
        P.append(('t', [(0, -.30, .22), (.05, -.62, -.02), (.25 + q * .5, -.80, -.12), (.52 + q, -.85, .10)], [.12, .10, .09, .10])); P += [('t', [(.50 + q, -.85, .08), (.60 + q, -.88, .22), (.52 + q, -.88, .34)], [.06, .055, .03]), ('t', [(.50 + q, -.85, .08), (.70 + q, -.86, .10), (.80 + q, -.86, .24)], [.06, .055, .03])]; return P
    def update(s, t, look=(0, 0)):
        s.c.set(s.parts(t))
        for o, i, sg in s.fl: o.location = (sg * (.55 - .03 * i) + .07 * math.sin(3 * t - .8 * i), .05 * i, .08 - .27 * i); o.rotation_euler = (0, sg * (.35 + .35 * math.sin(6 * t - .9 * i)), 0)
        for i, (e, st, p) in enumerate(zip(s.eyes, s.st, s.ep)): p = Vector(p) + Vector((.03 * math.sin(3 * t + i), 0, .03 * math.cos(2.6 * t + i))); e.root.location = p; e.set((look[0] + .3 * math.sin(2 * t + 1.7 * i), look[1]), blink(t + .13 * i, 3)); st.set(np.linspace(np.array([p.x * .45, -.05, .60]), np.array(p) + np.array([0, .06, -.04]), 8), .055)
        s.m.set(lambda X, Z: np.stack([X, np.full_like(X, -.44), Z], 1), 0, .44, .15, .4, .95)
class Fish:
    def __init__(s, name='fish', base='#3b8bff', deep='#1b3fae', rim='#c9ecff', fin='#ffb020', seed=4):
        s.b = Bacterium(name, base=base, deep=deep, rim=rim, iris='#1b1b3a', L=1.6, r=.50, flag=False, hairs=0, alpha=.97, seed=seed, spots=.6); s.b.show; s.b.nuc.o.hide_render = True; s.root = s.b.root; f = gummy(name + 'fm', hexc(fin), hexc('#e8590c'), hexc('#fff0c0'), alpha=.85); s.F = {k: ball(f'{name}{k}', 1, f, s.root, sub=4, scale=v) for k, v in dict(t1=(.36, .04, .16), t2=(.36, .04, .16), d=(.34, .04, .20), p=(.26, .04, .13), v=(.18, .04, .11)).items()}
    def update(s, t, **k):
        s.b.update(t, bend=.12 * math.sin(3 * t), wig=1.2, **k); sw = .35 * math.sin(7 * t); s.b.nuc.o.hide_render = True
        for n, l, r in (('t1', (-1.02, .02, .20), (0, .62, sw)), ('t2', (-1.02, .02, -.14), (0, -.62, sw)), ('d', (-.08, .05, .52), (0, .25 + .06 * math.sin(4 * t), 0)), ('p', (.05, -.50, -.20), (.3, -.5 + .35 * math.sin(5 * t), .5)), ('v', (-.30, -.1, -.48), (0, -.5 + .2 * math.sin(5 * t + 1), 0))): s.F[n].location = l; s.F[n].rotation_euler = r
class Jelly:
    def __init__(s, name, col, r=.4):
        s.root = empty(name); s.r = r; V, F = ico(4); keep = [f for f in F if V[list(f)][:, 2].min() > -.22]; ix = sorted({i for f in keep for i in f}); mp = {a: b for b, a in enumerate(ix)}; s.V = V[ix]; m = gummy(name + 'm', hexc(col), hexc('#6a2fb0'), hexc('#ffe6ff'), alpha=.5, glow=.25); s.o = mesh_obj(name + 'd', s.V * r, [tuple(mp[i] for i in f) for f in keep], m, s.root); s.T = [Tube(f'{name}t{i}', 24, 6, m, s.root) for i in range(7)]
    def update(s, t):
        q = .12 * math.sin(4 * t); low = np.clip(.4 - s.V[:, 2], 0, 1); W = s.V.copy(); W[:, :2] *= (1 + q * 1.6 * low)[:, None]; W[:, 2] *= 1 - q; upd(s.o, W * s.r)
        for i, T in enumerate(s.T): a = i / 7 * TAU; w = np.linspace(0, 1, 24); T.set(np.stack([s.r * .7 * math.cos(a) * (1 - .3 * w) + .10 * w * np.sin(6 * w - 4 * t + i), np.full(24, s.r * .7 * math.sin(a)), -.05 - w * s.r * 3], 1), .026 * (1 - .7 * w))
def s06b():
    env = sea('#a8fff0', '#17a5b8', '#0a3f73', seed=22, glow=('#fffbe0', .5, .72, .32, .8), rays=.8, n=150); C = Cam(60, .30); K = 90; x, y = np.meshgrid(np.linspace(-5, 5, K), np.linspace(-3.5, 9, K)); hz = -2.25 + .14 * np.sin(1.2 * x) * np.cos(.9 * y) + .10 * y * .6; m, n = new_mat('sand'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 3., 'Detail': 6.}).outputs[0]; c = n.mix(nz, hexc('#c98f5a'), hexc('#ffe3ad')); p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .9, 'Normal': n.node('ShaderNodeBump', {'Strength': .4, 'Distance': .1, 'Height': nz}).outputs[0]}); mesh_obj('sand', np.stack([x, y, hz], -1).reshape(-1, 3), [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(K - 1) for j in range(K - 1)], finish(m, n, fogged(n, p.outputs[0], hexc('#1c9db4'), 9, 19, .9)))
    r = random.Random(6); cols = ['#ff6b9a', '#ffa94d', '#b197fc', '#ff8787', '#ffd43b', '#63e6be']; SP = []
    for i in range(20):
        a = r.choice([-1, 1]); X = a * r.uniform(.5, 2.4); Y = r.uniform(-.8, 4.2); H = r.uniform(.45, 1.25); cc = cols[i % 6]; w = np.linspace(0, 1, 26); o = Tube(f'sp{i}', 26, 18, solid(f'spm{i}', hexc(cc), rough=.55, sss=.4, emit=.12), None); kind = i % 3; SP.append((o, X, Y, H, kind, r.random() * 6, w))
    O = Mols('o2', 22, hexc('#ff3b30'), r=.085); od = [(r.uniform(-1.5, 1.5), r.uniform(-1.2, 1.2), r.uniform(0, 1.9)) for _ in range(22)]; T = Trilobite(); P = Opabinia(); FI = Fish(); F2 = Fish('f2', '#ff6b6b', '#a61e4d', '#ffe0e0', '#ffd43b', 7); J = [Jelly('j0', '#ff8ad8', .42), Jelly('j1', '#9f8bff', .30)]; PB = Motes('burst', 90, bubblem('bbm'), ((-.01,) * 3, (.01,) * 3), r=(.03, .11), seed=3); g = np.random.default_rng(1); BD = g.normal(size=(90, 3)); BD /= np.linalg.norm(BD, axis=1)[:, None]; BS = g.uniform(1.5, 5, 90)
    fl = light('POINT', (0, -2, .2), 0, (1, .95, .75), 1.)
    def u(t):
        env(t); up = ss(t, 82.3, 84.6); B = 85.50; b = clamp((t - B) / .9); out = 1 - (1 - b) ** 3; fl.data.energy = 2500 * max(0, 1 - abs(t - B - .05) / .22)
        for o, X, Y, H, kind, ph, w in SP: h = H * (.55 + .45 * up); sw = .08 * np.sin(1.6 * t + ph + 2 * w) * w; rad = {0: .10 + .10 * w + .04 * np.sin(w * 22), 1: .05 + .22 * w ** 1.4, 2: .16 * np.sin(np.clip(w * 2.7 + .35, 0, math.pi)) + .05}[kind] * (.6 + .5 * H); o.set(np.stack([X + sw, np.full(26, Y), -2.3 + .06 * Y + h * w], 1), rad)
        for i, (x, y, d) in enumerate(od): k = ((t - 82.8 - d) / 1.7) if t < 85.5 else 2; O.set(i, (x + .1 * math.sin(4 * t + i), y, lerp(-2.6, 3.6, clamp(k))), 1.1 if 0 < k < .98 else 0, 2 * t + i)
        PB.o.hide_render = not 0 < b < 1; pp = np.array([0, -.6, .1]) + BD * (BS * out)[:, None]; V, _ = ico(2); upd(PB.o, (pp[:, None] + V[None] * (PB.r * 1.6 * (1 - b) ** .5)[:, None, None]).reshape(-1, 3))
        def fly(home, front, t0, t1, big): k = bump(t, t0, t0 + .28, t1, t1 + .32); o = pop(t, B, .75, 1.4); h = Vector((0, 0, .1)).lerp(Vector(home), o); return h.lerp(Vector(front), k), o * lerp(1, big, k), k
        l, s_, k = fly((-.72, .8, 1.42), (0, -1.9, .28), 85.98, 86.55, 1.5); P.root.location = l; P.root.scale = (.62 * s_ + 1e-3,) * 3; P.root.rotation_euler = (0, .12 * math.sin(3 * t), .1 * math.sin(2 * t)); P.update(t)
        l, s_, k = fly((.80, .3, -.62), (0, -1.9, .30), 86.62, 87.12, 1.5); T.root.location = l; T.root.scale = (.60 * s_ + 1e-3,) * 3; T.root.rotation_euler = (lerp(-.35, -.1, k), lerp(-.5, .06 * math.sin(4 * t), k), lerp(.25, 0, k)); T.update(t)
        l, s_, k = fly((-.60, .2, -.35), (0, -1.9, .30), 87.18, 87.9, 1.45); FI.root.location = l; FI.root.scale = (.60 * s_ + 1e-3,) * 3; FI.root.rotation_euler = (0, .12 * math.sin(3 * t), .25 * math.sin(2 * t) * k); FI.update(t, open=.4, smile=.95)
        l, s_, k = fly((.55, 1.6, .75), (.5, 1, .75), 99, 99, 1); F2.root.location = l + Vector((.1 * math.sin(1.4 * t), 0, .06 * math.sin(2 * t))); F2.root.scale = (.42 * s_ + 1e-3,) * 3; F2.update(t + 1, open=.3)
        for i, (j, h) in enumerate(zip(J, ((.85, .9, 1.95), (-1.15, 1.8, .35)))): l, s_, k = fly(h, h, 99, 99, 1); j.root.location = l + Vector((0, 0, .12 * math.sin(1.3 * t + i))); j.root.scale = (s_ + 1e-3,) * 3; j.update(t + i)
        C.set((0, -keys(t, (81.9, 9.4), (85.3, 8.4), (85.9, 10.2), (88, 9.8)), lerp(-.1, .2, ss(t, 82, 85))), (0, 0, lerp(-.75, -.2, ss(t, 82, 85.2))), t=t, shake=.05 * bump(t, B - .05, B + .05, B + .15, B + .6))
    return u

class Kid:
    """ребёнок в розовой толстовке — «ты»"""
    def __init__(s, name='kid', full=True, voxel=.035):
        s.root = empty(name); s.name = name; skin = solid(name + 'sk', hexc('#f0ac82'), rough=.45, sss=.35, emit=.10, coat=.1); hood = solid(name + 'hd', hexc('#ff5d8f'), rough=.7, sss=.1, emit=.08, coat=0); s.hoodm = hood; hair = solid(name + 'hr', hexc('#4a2a1c'), rough=.6, emit=.05, coat=0.); jean = solid(name + 'jn', hexc('#3b5bdb'), rough=.8, emit=.06, coat=0); shoe = solid(name + 'sh', hexc('#ffffff'), rough=.4, emit=.15)
        s.head = empty(name + 'h', s.root); V, F = ico(5); s.HV = V * np.array([.62, .56, .60]); s.HV[:, 0] *= 1 + .06 * np.clip(-V[:, 2], 0, 1); mesh_obj(name + 'face', s.HV, F, skin, s.head); Critter.make_proj(s, s.HV, F, .012); [ball(f'{name}ear{k}', 1, skin, s.head, (k * .62, .04, -.04), 3, (.09, .10, .14)) for k in (-1, 1)]; ball(name + 'nose', 1, skin, s.head, (0, -.575, -.10), 3, (.07, .07, .055))
        r = random.Random(3); parts = [('e', (0, .10, .16), (.66, .58, .56))]; parts += [('e', (.62 * math.cos(a) * .72, -.30 + .06 * math.sin(3 * a), .46 + .10 * math.sin(a)), (.17, .20, .15), (0, .4 * math.cos(a), 0)) for a in np.linspace(.15, math.pi - .15, 7)]; parts += [('t', [(.05, .05, .68), (.16, -.02, .88), (.32, -.05, .86)], [.10, .08, .02]), ('t', [(-.04, .05, .68), (-.05, 0, .86), (.08, -.05, .95)], [.09, .06, .02])]; Clay(name + 'hair', parts, hair, s.head, voxel, 5)
        lid = solid(name + 'lid', hexc('#eda076'), rough=.45, sss=.3, emit=.10); s.eyes = [Eye(f'{name}e{k}', .165, hexc('#3f8f5a'), lid, s.head) for k in (0, 1)]; s.brow = [Tube(f'{name}b{k}', 10, 8, hair, s.head) for k in (0, 1)]; s.mo = Mouth(name + 'mo', s.head, .018); ck = emitm(name + 'ck', hexc('#ff7a7a'), .9, .30); s.ck = [ball(f'{name}ck{k}', 1, ck, s.head, sub=3) for k in (0, 1)]
        s.tp = lambda b: [('e', (0, 0, -1.12), (.50 * (1 + .10 * b), .36 * (1 + .16 * b), .56)), ('e', (0, 0, -1.48), (.47, .35, .30)), ('e', (-.43, 0, -.88), (.20, .19, .20)), ('e', (.43, 0, -.88), (.20, .19, .20)), ('t', [(-.42, -.06, -.68), (0, -.34, -.76), (.42, -.06, -.68)], [.13, .13, .13]), ('t', [(-.42, .0, -.66), (0, .34, -.60), (.42, .0, -.66)], [.14, .17, .14])]; s.torso = Clay(name + 'to', s.tp(0), hood, s.root, voxel, 5); ball(name + 'neck', 1, skin, s.root, (0, 0, -.62), 3, (.19, .18, .16))
        s.arm = [Tube(f'{name}a{k}', 20, 14, hood, s.root) for k in (0, 1)]; s.hand = [ball(f'{name}ha{k}', .15, skin, s.root, sub=4) for k in (0, 1)]; s.str = [Tube(f'{name}st{k}', 8, 6, shoe, s.root) for k in (0, 1)]; [q.set(np.linspace((sg * .12, -.45, -.82), (sg * .13, -.44, -1.12), 8), .022) for q, sg in zip(s.str, (-1, 1))]
        if full: [Tube(f'{name}l{k}', 10, 14, jean, s.root).set(np.linspace((k * .20, 0, -1.62), (k * .22, 0, -2.18), 10), .19) for k in (-1, 1)]; [ball(f'{name}s{k}', 1, shoe, s.root, (k * .23, -.10, -2.30), 4, (.19, .28, .14)) for k in (-1, 1)]
    def update(s, t, look=(0, 0), open=.3, smile=.85, close=None, breath=0., hands=((-.72, -.05, -1.55), (.72, -.05, -1.55)), nod=0., tilt=0., browup=0., pupil=1.05):
        s.torso.set(s.tp(breath)); s.head.location = (0, -.02, .02 + .05 * breath); s.head.rotation_euler = (nod, tilt, 0); cl = blink(t, 11) if close is None else close
        for k, sg in ((0, -1), (1, 1)):
            q = s.proj([sg * .225], [.05])[0]; s.eyes[k].root.location = (q[0], q[1] + .075, q[2]); s.eyes[k].set(look, cl, pupil=pupil); w = np.linspace(-1, 1, 10); b = s.proj(sg * .235 + w * .115, .275 + .05 * browup + .03 * (1 - w ** 2)); s.brow[k].set(b, .026 * (1 - .5 * w ** 2)); c = s.proj([sg * .38], [-.16])[0]; s.ck[k].location = (c[0], c[1] + .02, c[2]); s.ck[k].scale = (.10, .04, .065)
            h = Vector(hands[k]); sh = Vector((sg * .44, 0, -.86)); mid = (sh + h) / 2 + Vector((sg * .22, .02, -.05)); P = spline([sh, mid, h], 20); s.arm[k].set(P, np.linspace(.165, .125, 20)); d = (h - mid).normalized(); s.hand[k].location = h + d * .08
        s.mo.set(s.proj, 0, -.24, .15, open, smile)

# ---------- планетка: суша, динозавры, звери, ты ----------
def s06c():
    world(vlerp(hexc('#bfe6ff'), (.6, .6, .7, 1), .4), .75); backdrop('#5fb8ff', '#a9defc', '#ffe9c9', glow=('#fff8dc', .72, .74, .22, .9), rays=.0); light('AREA', (-4, -6, 7), 900, (1, .95, .85), 4); light('AREA', (5, -4, 0), 220, (.6, .8, 1), 5); light('AREA', (2, 5, 5), 420, (1, .85, .7), 3); C = Cam(60, .4); R = 2.3; W = empty('world')
    m, n = new_mat('grass'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 1.3, 'Detail': 4.}).outputs[0]; sx = n.node('ShaderNodeSeparateXYZ', {0: tc}); a = n.math('ARCTAN2', sx.outputs[0], sx.outputs[2]); c = n.ramp(nz, [(.4, hexc('#4fae4a')), (.6, hexc('#8fd65a'))]); wm = n.math('MULTIPLY', n.math('SUBTRACT', n.math('ADD', a, n.math('MULTIPLY', n.math('SUBTRACT', nz, .5), .5)), .50), 9., cl=True); sm = n.math('MULTIPLY', n.math('SUBTRACT', n.math('ADD', a, n.math('MULTIPLY', n.math('SUBTRACT', nz, .5), .5)), .32), 9., cl=True); c = n.mix(sm, c, hexc('#ffe0a0')); c = n.mix(wm, c, hexc('#2fa8e6')); p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .55, 'Subsurface Weight': .15, 'Normal': n.node('ShaderNodeBump', {'Strength': .3, 'Distance': .08, 'Height': nz}).outputs[0]}); ball('globe', R, finish(m, n, p.outputs[0]), W, sub=6)
    def at(ang, y=0., h=0.): e = empty(f'at{ang}{y}', W); a = math.radians(ang); q = math.sqrt(max(.01, R * R - y * y)); e.location = (q * math.sin(a), y, q * math.cos(a)); e.rotation_euler = (0, a, 0); f = empty(f'in{ang}{y}', e); f.location = (0, 0, h); return f
    tr = solid('trunk', hexc('#8a5a3a'), rough=.8, coat=0); gr = [solid(f'leaf{i}', hexc(c), rough=.6, sss=.3, emit=.08, coat=.1) for i, c in enumerate(('#2f9e44', '#66bb3a', '#1f8a5a', '#f2a03d'))]; r = random.Random(2); TR = []
    for i, (ang, y, k) in enumerate(((-18, .7, 0), (-60, .95, 1), (-52, .8, 0), (-72, .7, 2), (-100, .75, 1), (-118, -.6, 2), (-128, .8, 0), (-146, .6, 1), (-165, .7, 2), (-184, .5, 0), (-205, .7, 1), (8, .9, 2))):
        f = at(ang, y); H = r.uniform(.45, .8); Tube(f'tk{i}', 8, 8, tr, f).set(np.linspace((0, 0, -.1), (0, 0, H), 8), np.linspace(.07, .045, 8)); TR.append(f)
        if k == 0: [ball(f'lf{i}{j}', .2 + .06 * r.random(), gr[j % 2], f, (.16 * math.cos(j * 2.1), .1 * math.sin(j * 2.1), H + .1 * (j % 2)), 3) for j in range(4)]
        elif k == 1: [ball(f'lf{i}{j}', 1, gr[2], f, (0, 0, H * .5 + j * .19), 3, (.27 - .07 * j, .27 - .07 * j, .16)) for j in range(4)]
        else: [setattr(ball(f'lf{i}{j}', 1, gr[1], f, (.20 * math.cos(j * 1.05), .12 * math.sin(j * 1.05), H + .02), 3, (.24, .06, .05)), 'rotation_euler', (0, .45, j * 1.05)) for j in range(6)]
    # тиктаалик-подобный
    a0 = at(28, -.35); gm = gummy('tik', hexc('#4fbf8f'), hexc('#1b6e6a'), hexc('#d8ffd0'), alpha=.97, spots=1.); TK = Clay('tk', [('e', (0, 0, .24), (.42, .22, .18))] * 1 + [('e', (-.44, 0, .28), (.24, .23, .15)), ('t', [(.3, 0, .24), (.7, 0, .22), (1.05, .05, .30)], [.15, .09, .03])] + [('t', [(x, y, .2), (x - .03, y * 1.6, .1), (x - .08, y * 1.9, .0)], [.08, .07, .08]) for x in (-.2, .25) for y in (-.2, .2)], gm, a0, .03, 5); lid = solid('tkl', hexc('#4fbf8f'), emit=.1); te = [Eye(f'te{k}', .105, hexc('#ffb020'), lid, a0) for k in (0, 1)]; te[0].root.location = (-.52, -.17, .42); te[1].root.location = (-.34, -.20, .44); tm = Mouth('tkmo', a0, .014); tm.set(lambda X, Z: np.stack([X - .46, np.full_like(X, -.245), Z + .25], 1), 0, 0, .10, .3, .9)
    # зауропод
    a1 = at(-34, -.15); dm = gummy('din', hexc('#6fcf5a'), hexc('#1f7a4a'), hexc('#e9ffc0'), alpha=.98, spots=1.); dp = lambda t: [('e', (0, 0, .62), (.58, .36, .38)), ('t', [(-.38, 0, .72), (-.72, 0, 1.05), (-.80 + .04 * math.sin(2 * t), 0, 1.50), (-.95 + .06 * math.sin(2 * t), 0, 1.78)], [.23, .16, .12, .12]), ('e', (-1.05 + .06 * math.sin(2 * t), 0, 1.80), (.25, .17, .16)), ('t', [(.42, 0, .62), (.92, 0, .52), (1.35, .05, .66 + .10 * math.sin(3 * t))], [.24, .12, .03])] + [('t', [(x, y, .5), (x + .10 * math.sin(6 * t + ph), y, .22), (x + .12 * math.sin(6 * t + ph), y, .02)], [.15, .12, .13]) for x, y, ph in ((-.32, -.2, 0), (.32, -.2, 3.1), (-.26, .2, 3.1), (.36, .2, 0))]; DN = Clay('dn', dp(0), dm, a1, .035, 5); dl = solid('dnl', hexc('#6fcf5a'), emit=.1); de = [Eye(f'de{k}', .10, hexc('#7a3df5'), dl, a1) for k in (0, 1)]; dmo = Mouth('dnm', a1, .014)
    # мамонт
    a2 = at(-84, -.15); mm = solid('mam', hexc('#a5673f'), rough=.85, sss=.15, emit=.06, coat=0); mp = lambda t: [('e', (.12, 0, .68), (.58, .40, .46)), ('e', (-.48, 0, .92), (.33, .31, .35)), ('e', (-.42, 0, 1.24), (.20, .22, .14)), ('t', [(-.72, -.02, .85), (-.90, -.04, .55), (-.92 + .06 * math.sin(3 * t), -.04, .28), (-1.10 + .08 * math.sin(3 * t), -.04, .22)], [.15, .11, .085, .065])] + [('t', [(x, y, .5), (x + .07 * math.sin(6 * t + ph), y, .2), (x + .09 * math.sin(6 * t + ph), y, .02)], [.17, .15, .16]) for x, y, ph in ((-.25, -.2, 0), (.42, -.2, 3.1), (-.20, .2, 3.1), (.46, .2, 0))]; MM = Clay('mm', mp(0), mm, a2, .035, 4); iv = solid('iv', hexc('#fff4dc'), rough=.25, emit=.15); Tube('tusk', 16, 10, iv, a2).set(spline([(-.66, -.24, .72), (-.86, -.34, .48), (-1.14, -.32, .50), (-1.22, -.28, .72)], 16), np.linspace(.065, .02, 16)); ball('mear', 1, solid('mearm', hexc('#8a4f2f'), rough=.8, coat=0), a2, (-.26, -.30, .98), 4, (.15, .05, .20)); ml = solid('mml', hexc('#a5673f'), emit=.08); me = [Eye(f'me{k}', .10, hexc('#2b6cb0'), ml, a2) for k in (0, 1)]; me[0].root.location = (-.72, -.22, 1.02); me[1].root.location = (-.53, -.29, 1.04)
    a3 = at(-134, -.1); KD = Kid('kid', True, .04); KD.root.parent = a3; KD.root.location = (0, 0, 1.08); KD.root.scale = (.45,) * 3
    def u(t):
        ang = keys(t, (87.8, -44), (88.35, -26), (88.75, -22), (89.05, 33), (89.45, 37), (89.75, 83), (90.02, 87), (90.36, 133), (91.1, 135)); W.rotation_euler = (0, math.radians(ang), 0); W.location = (0, 0, -1.75); hop = lambda f, a, b: abs(math.sin(5 * t)) * .06
        a0.location = (0, 0, .02 + hop(0, 0, 0) * .5); [e.set((-.3, .1), blink(t, 2)) for e in te]; DN.set(dp(t)); dx = .06 * math.sin(2 * t); de[0].root.location = (-1.14 + dx, -.13, 1.90); de[1].root.location = (-.98 + dx, -.16, 1.91); [e.set((-.3, .1), blink(t, 5)) for e in de]; dmo.set(lambda X, Z: np.stack([X - 1.08 + dx, np.full_like(X, -.185), Z + 1.73], 1), 0, 0, .08, .3, .9); a1.location = (0, 0, .5 * hop(0, 0, 0)); MM.set(mp(t)); [e.set((-.3, .05), blink(t, 8)) for e in me]; a2.location = (0, 0, .5 * hop(0, 0, 0))
        w = bump(t, 90.2, 90.5, 91.3, 91.6); KD.update(t, look=(0, .05), open=.45 * w + .1, smile=.95, hands=((-.72, -.05, -1.5), (lerp(.72, .95, w), -.15, lerp(-1.5, -.25, w) + 0) if w < .01 else (lerp(.72, .92, w) + .16 * math.sin(11 * t) * w, -.15, lerp(-1.5, -.20, w))))
        C.set((0, -keys(t, (87.8, 9.0), (89.9, 9.6), (90.6, 7.4), (91.1, 7.1)), keys(t, (87.8, 1.7), (89.9, 1.8), (90.6, 1.35))), (0, 0, keys(t, (87.8, .55), (89.9, .65), (90.6, .72))), t=t)
    return u

# ---------- 7. ДЕРЕВО ЖИЗНИ ----------
def tree(t0, mode):
    world(hexc('#2a2060'), .55); backdrop('#2f2a86', '#1d1a5c', '#0b0a2e', glow=('#7a5cff', .5, .55, .34, .7)); light('AREA', (-4, -6, 6), 620, (1, .95, .88), 4); light('AREA', (5, -4, -1), 200, (.5, .6, 1), 5); light('AREA', (2, 4, 4), 420, (.8, .7, 1), 3); MO = Motes('mo', 120, emitm('mom', hexc('#cfc6ff'), 1.5, .7), ((-4, 0, -5), (4, 7, 5)), r=(.01, .03), seed=5); C = Cam(60, .45)
    cb, ca, ce = '#ff9a1f', '#ff5d8f', '#4fd16a'; M = {k: solid('br' + k, hexc(c), rough=.35, sss=.25, emit=.42, coat=.6) for k, c in dict(b=cb, a=ca, e=ce, r='#cbbcff').items()}
    T = {k: Tube('T' + k, 40, 14, M[k]) for k in ('b', 'a', 'e')}; TR = Tube('Tr', 20, 14, M['r']); g = random.Random(4); TW = [(Tube(f'tw{i}', 18, 8, M[k]), k, p, sg * g.uniform(.45, .85), g.uniform(.28, .55), ball(f'tb{i}', .055, M[k], sub=3)) for i, (k, p, sg) in enumerate([(k, p, sg) for k in ('b', 'a') for p, sg in ((.40, -1), (.55, 1), (.68, -1), (.80, 1))] + [('e', .5, 1), ('e', .72, -1)])]
    B = Bacterium('B', hairs=10); A = Archaeon('A', dna=False, seed=2, n_arm=9, arm_len=.8, voxel=.04); K = Kid('kid', False, .04); node = ball('node', .13, M['r'], sub=4); node2 = ball('node2', .11, emitm('nd', hexc('#fff3a0'), 3.), sub=4); fr = Vector((.05, 0, -4.2)); EB = {k: ball('eb' + k, .075, M[k], sub=4) for k in ('b', 'a', 'e')}
    def u(t):
        MO.update(t); two = mode == 2; q = ss(t, 100.35, 101.35) if two else 0; at_ = ss(t, 102.95, 104.0) if two else 0; gr = lambda d: 1. if two else ss(t, 91.05 + d, 91.80 + d)
        tip = dict(b=Vector((-.98, 0, 1.05)), a=Vector((.0, 0, 1.45)).lerp(Vector((.28, 0, 1.45)), q), e=Vector((.98, 0, 1.05)).lerp(Vector((.92, -.5, -.95)), q).lerp(Vector((1.0, -.25, .42)), at_)); root = Vector((0, 0, -.75))
        def curve(k):
            e = tip[k]; m = root.lerp(e, .5) + Vector((e.x * .28, 0, -.12)); return spline([root, m, e], 40)
        P = {k: curve(k) for k in ('b', 'a')}; j = Vector(P['a'][int(39 * .42)]); s0 = root.lerp(Vector((.50, -.45, -1.45)), q).lerp(j, at_); e = tip['e']; m = s0.lerp(e, .5) + Vector((.22 * (1 - at_), -.05, -.10 - .12 * at_)); P['e'] = spline([s0, m, e], 40); hi = dict(b=bump(t, 101.45, 101.7, 102.0, 102.3), a=max(bump(t, 102.2, 102.45, 102.8, 103.1), .8 * bump(t, 103.8, 104.1, 104.6, 105.)), e=bump(t, 103.0, 103.4, 104.6, 105.)) if two else dict(b=0, a=0, e=0)
        G = dict(b=gr(.20), a=gr(.55), e=gr(.90))
        for k in T:
            n_ = G[k]; V = P[k]; w = np.linspace(0, 39 * max(n_, .02), 40); V = np.stack([np.interp(w, np.arange(40), V[:, i]) for i in range(3)], 1); T[k].set(V, np.linspace(.115, .06, 40) * (1 + .35 * hi[k]) * (n_ > .01) + 1e-4); setv(M[k], 'emit', .42 + .9 * hi[k])
            EB[k].location = V[-1]; EB[k].scale = ((1 + .35 * hi[k]) * (n_ > .01) + 1e-3,) * 3
        tg = gr(-.55) if not two else 1; TR.set(np.linspace(fr, fr.lerp(root, max(.02, tg)), 20), np.linspace(.30, .13, 20)); node.location = fr.lerp(root, max(.02, tg)); node.scale = (tg + 1e-3,) * 3; node2.location = j; node2.scale = (at_ * (1 + .2 * math.sin(8 * t)) + 1e-3,) * 3
        for (Tq, k, p, sg, L, bl) in TW:
            i = int(39 * p); o = P[k][i]; d = P[k][min(39, i + 2)] - P[k][max(0, i - 2)]; d /= np.linalg.norm(d); nrm = np.array([d[2], 0, -d[0]]) * np.sign(sg); LL = L * (.6 if k == 'e' else 1) * ss(G[k], p, min(1, p + .25)); s_ = np.linspace(0, 1, 18); V = o + (d * .75)[None] * (s_ * LL)[:, None] + nrm[None] * (np.sqrt(s_) * LL * .55 * abs(sg))[:, None]; Tq.set(V, (.04 - .02 * s_) * (LL > .01) + 1e-4); bl.location = V[-1]; bl.scale = (min(1, LL * 4) + 1e-3,) * 3
        pb = (pop(t, 91.80, .5) if not two else 1), (pop(t, 92.15, .5) if not two else 1), (pop(t, 92.5, .5) if not two else 1)
        B.pose(tip['b'] + Vector((-.02, -.1, .24)), (0, .10 * math.sin(2 * t) - .1, 0), .46 * pb[0] * (1 + .25 * hi['b']) + 1e-3); B.update(t, look=(.4 - 2 * at_ * 0, -.1), open=.3 + .5 * hi['b'], smile=.9); A.pose(tip['a'] + Vector((0, -.1, .46)), (0, .08 * math.sin(1.7 * t), 0), .42 * pb[1] * (1 + .22 * hi['a']) + 1e-3); A.update(t, look=(lerp(0, .3, at_), lerp(0, -.6, at_)), open=.3 + .5 * hi['a'], smile=.95)
        sur = bump(t, 100.4, 100.8, 102.6, 103.2) if two else 0; K.root.location = tip['e'] + Vector((0, -.12, .42)); K.root.scale = (.46 * pb[2] * (1 + .12 * hi['e']) + 1e-3,) * 3; K.root.rotation_euler = (0, .25 * math.sin(9 * t) * bump(q, .05, .3, .7, .95) + .06 * math.sin(2 * t), 0); K.update(t, look=(-.4 * sur + .0, .1), open=.35 + .5 * sur, smile=lerp(.95, .0, sur), browup=sur, pupil=lerp(1.05, .7, sur))
        z = ss(t, 103.2, 105) if two else 0; dd = lerp(10.6, 10.0, ss(t, t0, t0 + 3)); C.set((lerp(0, .32, z), -lerp(dd, 8.0, z), lerp(.15, .35, z)), (lerp(0, .36, z), 0, lerp(-.30, .18, z)), t=t)
    return u, lambda t: dict(B=tuple(B.root.location), A=tuple(A.root.location), K=tuple(K.root.location))
def s07a(): return tree(90.9, 1)
def s07c(): return tree(98.9, 2)

def s07b():
    env = sea('#1d5f8f', '#0a2a52', '#04101f', seed=31, glow=('#3fa0c8', .5, .72, .3, .5), rays=.0, k=.38, w=.35, n=170, mote='#9fd6ff'); C = Cam(60, .3); A = Archaeon('A', dna=False, seed=2, n_arm=11, arm_len=1.5, size=(.95, .9, 1.)); r = random.Random(3)
    def rk(nm, a, b): m, n = new_mat(nm); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 3.2, 'Detail': 7.}).outputs[0]; p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': n.mix(n.ramp(nz, [(.35, (0, 0, 0, 1)), (.65, (1, 1, 1, 1))]), hexc(a), hexc(b)), 'Roughness': .8, 'Normal': n.node('ShaderNodeBump', {'Strength': .7, 'Distance': .15, 'Height': nz}).outputs[0]}); return finish(m, n, fogged(n, p.outputs[0], hexc('#0b2c52'), 10, 18, .9))
    rm = rk('rkm', '#2a2638', '#8a6a52'); K = 80; x, y = np.meshgrid(np.linspace(-5, 5, K), np.linspace(-3, 9, K)); z = -2.3 + .25 * np.sin(1.1 * x + 1) * np.cos(.8 * y) + .12 * np.sin(3 * x) * np.sin(2.6 * y) + .05 * y; mesh_obj('floor', np.stack([x, y, z], -1).reshape(-1, 3), [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(K - 1) for j in range(K - 1)], rm); CH = [(-1.35, 1.6, 2.6, .40), (1.45, 2.6, 3.1, .45), (-.3, 4.2, 2.2, .42), (1.05, .6, 1.2, .26)]
    for i, (X, Y, H, w) in enumerate(CH): u_ = np.linspace(0, 1, 30); Tube(f'ch{i}', 30, 20, rm).set(np.stack([X + .10 * np.sin(5 * u_ + i), np.full(30, Y) + .06 * np.cos(4 * u_), -2.4 + H * u_], 1), w * (1.25 - .75 * u_ + .16 * np.sin(17 * u_ + i) * (1 - .5 * u_)))
    m, n = new_mat('smk'); lw = n.node('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': hexc('#2b2f45'), 'Roughness': 1., 'Emission Color': hexc('#5a6a94'), 'Emission Strength': .25, 'Alpha': n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1., lw), 1.8), .42, cl=True)}); finish(m, n, p.outputs[0]); S = [(ball(f'sm{i}', 1, m, sub=3), i % 4, r.random(), r.uniform(-1, 1), r.uniform(.8, 1.2)) for i in range(110)]
    beam, n = new_mat('beam'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; sx = n.node('ShaderNodeSeparateXYZ', {0: tc}); lw = n.node('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; al = n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1., lw), 2.), n.math('MULTIPLY', n.math('SUBTRACT', 1., n.math('DIVIDE', sx.outputs[2], 6.), cl=True), n.val(.5, 'k'))); finish(beam, n, n.shmix(al, n.node('ShaderNodeBsdfTransparent').outputs[0], n.node('ShaderNodeEmission', {'Color': hexc('#e6fbff'), 'Strength': 1.2}).outputs[0]))
    RV = empty('rov'); yl = solid('yl', hexc('#ffc21a'), rough=.3, emit=.12, coat=.8); dk = solid('dk', hexc('#2b3448'), rough=.4); Clay('rovb', [('e', (0, 0, 0), (.42, .34, .26)), ('e', (0, 0, .20), (.34, .30, .14))], yl, RV, .03, 3); [Tube(f'sk{k}', 12, 8, dk, RV).set(spline([(k * .30, -.30, -.30), (k * .32, 0, -.36), (k * .30, .30, -.30)], 12), .04) for k in (-1, 1)]; ball('glass', .22, bubblem('gl'), RV, (0, -.24, .02), 5); lp = ball('lamp', .09, emitm('lampm', (1, 1, .92, 1), 14.), RV, (0, -.30, -.20), 4); CN = Tube('cone', 24, 32, beam, RV); w = np.linspace(0, 1, 24); CN.set(np.stack([0 * w, 0 * w, 6 * w], 1), .08 + 1.35 * w); sp = light('SPOT', (0, 0, 0), 0, (.9, 1, 1), .1); sp.data.spot_size = math.radians(44); sp.data.spot_blend = .6; sp.parent = RV
    # две цепочки ДНК: у археи и у человека — с одинаковыми «золотыми» генами
    D = []; hb = [solid(f'dn{i}', hexc(c), rough=.25, emit=e, coat=.8) for i, (c, e) in enumerate((('#ff5d8f', .55), ('#4fd16a', .55), ('#ffd43b', 1.3), ('#dfe6ff', .35)))]
    for k in (0, 1): e = empty(f'dna{k}'); st = [Tube(f'ds{k}{q}', 70, 8, hb[k], e) for q in (0, 1)]; rg = [(Tube(f'dr{k}{i}', 6, 8, hb[3], e), Tube(f'dg{k}{i}', 6, 8, hb[2], e)) for i in range(15)]; D.append((e, st, rg))
    gold = {2, 5, 7, 10, 12}
    def u(t):
        env(t); se = ss(t, 93.8, 95.0); fd = ss(t, 95.0, 95.7); ge = ss(t, 96.5, 97.1); RV.location = Vector((2.6, -.2, 3.4)).lerp(Vector((.72, -.3, 2.05)), se) + Vector((.05 * math.sin(1.3 * t), 0, .05 * math.sin(1.9 * t))); tgt = Vector((-.25, .1, -.35)); d = tgt - RV.location; CN.o.location = (0, -.30, -.20); lead = lerp(.9, 0, ss(t, 94.6, 95.4)) * math.sin(3 * t); d = (d + Vector((lead, 0, 0))).normalized(); CN.o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sp.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sp.location = (0, -.3, -.2); sp.data.energy = 900; setv(beam, 'k', .34)
        for o, c, ph, dx, sc in S: X, Y, H, w = CH[c]; k = (t * .22 + ph) % 1; s_ = sc * (.10 + .55 * k) * min(1, (1 - k) * 4); o.location = (X + dx * .35 * k + .25 * math.sin(2 * k * 3 + t) * k, Y, -2.35 + H + 3.4 * k); o.scale = (s_ + 1e-3,) * 3
        A.pose((lerp(-.25, -.05, ge), -.75, lerp(-.95, -.22, ss(t, 95.0, 95.9)) - .55 * ge * 0 + .05 * math.sin(2 * t)), (0, .07 * math.sin(1.7 * t), 0), lerp(.55, .72, fd)); A.update(t, look=(lerp(.6, 0, ss(t, 96.2, 96.6)), lerp(.7, -.1, ss(t, 96.2, 96.6))), open=.5 * fd, smile=.85, close=lerp(1, 0, ss(t, 95.1, 95.4)) if t < 95.5 else None, pupil=lerp(.6, 1.05, ss(t, 95.4, 96)))
        for k, (e, st, rg) in enumerate(D):
            ap = pop(t, 96.55 + .75 * k, .6, 1.2); e.location = ((-.80, -1.5, -.86), (.80, -1.5, -.86))[k]; e.scale = (ap * .60 + 1e-3,) * 3; e.rotation_euler = (0, 0, 0); h = np.linspace(-.85, .85, 70); ph = 4.6 * h + 1.6 * t * (1, 1)[k]; [q.set(np.stack([h * 0 + .26 * np.cos(ph + s_), .26 * np.sin(ph + s_), h], 1), .042) for q, s_ in zip(st, (0, math.pi))]; lit = ss(t, 97.3, 97.9)
            for i, (r1, r2) in enumerate(rg): z_ = lerp(-.80, .80, i / 14); a = 4.6 * z_ + 1.6 * t; c = np.array([.26 * math.cos(a), .26 * math.sin(a), z_]); V = np.linspace(c, c * np.array([-1, -1, 1]), 6); g_ = i in gold and lit > .02; r1.set(V, .024 if not g_ else 1e-4); r2.set(V, (.026 + .016 * lit * (1 + .2 * math.sin(8 * t))) if g_ else 1e-4)
        C.set((0, -keys(t, (93.5, 10.8), (95.6, 9.6), (99.1, 9.0)), .1), (0, 0, -.25), t=t)
    return u, lambda t: dict(A=tuple(A.root.location), D0=(-.62, -1.5, -.6), D1=(.62, -1.5, -.6))

# ---------- 8. ФИНАЛ ----------
def s08a():
    world(vlerp(hexc('#ffd9e6'), (.6, .6, .7, 1), .4), .75); bd, bm = backdrop('#8fd8ff', '#c6b6ff', '#ff9cc4', glow=('#fff8e0', .5, .62, .32, .9), rays=.25); light('AREA', (-4, -6, 6), 760, (1, .95, .88), 4); light('AREA', (5, -4, 0), 220, (.7, .8, 1), 5); light('AREA', (2, 4, 4), 520, (1, .8, .85), 3); C = Cam(60, .4); K = Kid('kid', True, .03); m, n = new_mat('hill'); nz = n.node('ShaderNodeTexNoise', {'Vector': n.node('ShaderNodeTexCoord').outputs['Object'], 'Scale': .9, 'Detail': 4.}).outputs[0]; p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': n.ramp(nz, [(.4, hexc('#4fae4a')), (.6, hexc('#8fd65a'))]), 'Roughness': .6, 'Subsurface Weight': .15, 'Normal': n.node('ShaderNodeBump', {'Strength': .3, 'Distance': .1, 'Height': nz}).outputs[0]}); ball('hill', 7., finish(m, n, p.outputs[0]), None, (0, 1.5, -8.655), 6); M = Bacterium('M', base='#ff7a2a', deep='#c92a2a', rim='#ffd08a', L=2.1, r=.72, eye=.24, flag=False, cristae=True, alpha=.34, glow=.05); MO = Motes('mo', 90, emitm('mom', (1, 1, 1, 1), 1.5, .6), ((-3, -1, -4), (3, 6, 4)), r=(.012, .04), seed=8); gb = ball('lens', .78, bubblem('lens', (1, .85, .92, 1)), sub=6); cy = ball('cyt', .74, gummy('cytm', hexc('#ff9cc4'), hexc('#b0357f'), hexc('#ffe0ee'), alpha=.80, glow=.10), sub=5); O = Mols('o2', 14, hexc('#ff3b30'), r=.085); r = random.Random(6); od = [(r.uniform(0, TAU), r.uniform(2.0, 2.8), r.uniform(0, .75)) for _ in range(14)]
    def u(t):
        setv(bm, 'time', .2 * t); MO.update(t); pt = bump(t, 105.7, 106.0, 106.7, 107.1); op = pop(t, 107.0, .7, 1.4) * (1 - ss(t, 108.45, 108.75)); inh = bump(t, 108.65, 109.6, 110.4, 111); look = keys(t, (106.8, (0, .05)), (107.2, (0, -.7)), (108.4, (0, -.7)), (108.7, (0, .25))); rest = ((-.74, -.05, -1.6), (.74, -.05, -1.6)); H = ((-.74, -.05, -1.6), tuple(Vector(rest[1]).lerp(Vector((.16, -.50, -1.02)), pt))); hh = ss(t, 106.95, 107.3) * (1 - ss(t, 108.45, 108.8)); H = (tuple(Vector(H[0]).lerp(Vector((-.80, -.55, -1.25)), hh)), tuple(Vector(H[1]).lerp(Vector((.80, -.55, -1.25)), hh)))
        K.root.location = (0, 0, .75 + .03 * math.sin(2 * t)); K.root.scale = (1.05,) * 3; K.update(t, look=look, open=.4 * pt + .35 * hh + .05 * inh, smile=.95 * (1 - .6 * inh), breath=.12 * math.sin(2 * t) + 1.5 * inh, hands=H, nod=.16 * hh - .14 * inh, tilt=.05 * math.sin(1.6 * t), browup=.6 * hh + .8 * inh, close=.95 * bump(t, 108.9, 109.15, 110.2, 110.5) if t > 108.8 else None)
        c = Vector((0, -1.05, -.42 + .02 * math.sin(3 * t))); gb.location = c; gb.scale = (op + 1e-3,) * 3; cy.location = c + Vector((0, .15, 0)); cy.scale = (op + 1e-3, op * .5 + 1e-3, op + 1e-3); M.pose(c + Vector((0, -.25, 0)), (0, .10 * math.sin(3 * t), 0), .50 * op + 1e-3); M.show(op > .02); gb.hide_render = cy.hide_render = op < .02
        if op > .02: M.update(t, look=(0, .3), open=.5, smile=1., mw=.22)
        for i, (a, R, d) in enumerate(od): k = clamp((t - 108.55 - d) / .75); n_ = Vector((0, -.72, .62)); O.set(i, (Vector((R * math.cos(a) * .72, -1.2, .6 + R * math.sin(a)))).lerp(n_, k ** 1.7), pop(t, 108.45 + d * .5, .4) * (1 - ss(k, .75, 1)), 2 * t + i)
        C.set((0, -keys(t, (105, 8.8), (106.9, 8.2), (107.4, 7.6), (108.5, 7.6), (109.9, 6.2)), .2), (0, 0, keys(t, (105, -.10), (106.9, -.15), (107.4, -.20), (108.5, -.20), (109.9, .30))), t=t)
    return u, lambda t: dict(L=(0, -1.05, -.42))
def s08b():
    world(vlerp(hexc('#7a2a78'), (.55, .5, .6, 1), .6), .55); bd, bm = backdrop('#ffa0c8', '#b0408f', '#3a1158', glow=('#ffe3b0', .5, .56, .32, .95)); aqua_lights(fill=(1, .55, .9), rim=(1, .8, .5)); C = Cam(60, .24); ves = gummy('ves', hexc('#ff7fb2'), hexc('#a8327f'), hexc('#ffd6ea'), alpha=.45); r = random.Random(12); V = [ball(f'v{i}', r.uniform(.2, .55), ves, None, (r.choice([-1, 1]) * r.uniform(1., 3), r.uniform(2.5, 6), r.uniform(-4, 4)), 4) for i in range(16)]; V0 = [tuple(v.location) for v in V]
    M = Bacterium('M', base='#ff7a2a', deep='#c92a2a', rim='#ffd08a', L=2.1, r=.72, eye=.24, flag=False, cristae=True, alpha=.34, glow=.05); m2 = {}; SM = [mito(f'sm{i}', None, .8, m2) for i in range(5)]; sp = [(-1.3, 2.6, 1.7), (1.4, 3.2, 1.2), (-1.5, 2.4, -1.5), (1.3, 2.8, -1.9), (.2, 3.6, 2.7)]; O = Mols('o2', 14, hexc('#ff3b30'), r=.11); od = [(r.uniform(0, TAU), r.uniform(2.3, 3.0), i * .115) for i in range(14)]; am = emitm('atp', hexc('#fff07a'), 6.); S = [ball(f's{i}', r.uniform(.03, .065), am, None, sub=3) for i in range(50)]; sd = [(r.uniform(0, TAU), r.uniform(-.7, 1.), r.uniform(0, 1.6), r.uniform(1.8, 3.3)) for _ in S]
    red = solid('hrt', hexc('#ff3d6e'), rough=.2, emit=.5, coat=1.); w = np.linspace(0, TAU, 40); HR = []
    na, nb = 48, 14; ph = np.arange(na) / na * TAU; th = np.linspace(.02, math.pi - .02, nb); hx = 16 * np.sin(ph) ** 3 / 16; hz = (13 * np.cos(ph) - 5 * np.cos(2 * ph) - 2 * np.cos(3 * ph) - np.cos(4 * ph)) / 16
    HV = np.stack([np.outer(np.sin(th) ** .8, hx), -np.outer(np.cos(th), np.ones(na)) * .42, np.outer(np.sin(th) ** .8, hz)], -1).reshape(-1, 3) * .17; HF = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nb - 1) for j in range(na)] + [tuple(range(na))[::-1], tuple((nb - 1) * na + j for j in range(na))]
    for i in range(7): HR.append((mesh_obj(f'h{i}', HV, HF, red), r.uniform(-1., 1.), r.uniform(0, 1.0), r.uniform(.8, 1.3)))
    pl = light('POINT', (0, -1.5, 0), 60, hexc('#ffc46b'), .6)
    def u(t):
        setv(bm, 'time', .2 * t); gl = ss(t, 110.8, 111.4); eat = 0.; z = .28 + .06 * math.sin(2 * t); mo = Vector((.42, -1.0, z - .28))
        for v, l in zip(V, V0): v.location = (l[0] + .2 * math.sin(.7 * t + l[2]), l[1], l[2] + .2 * math.cos(.6 * t + l[0]))
        for i, (s_, p) in enumerate(zip(SM, sp)): s_.location = (p[0] + .1 * math.sin(t + i), p[1], p[2] + .1 * math.cos(1.2 * t + i)); s_.rotation_euler = (0, i + .3 * math.sin(.8 * t + i), 0)
        for i, (a, R, d) in enumerate(od): k = clamp((t - 109.75 - d * .75) / .8); O.set(i, Vector((R * math.cos(a) * .75, -1.2, z + R * math.sin(a))).lerp(mo, k ** 1.5), pop(t, 109.5 + d * .4, .4) * (1 - ss(k, .8, 1.)), 2 * t + i); eat = max(eat, bump(k, .5, .8, .92, 1.001) if k < 1 else 0)
        wk = bump(t, 111.45, 111.6, 111.95, 112.1); M.pose((0, 0, z), (0, .07 * math.sin(2 * t) + .06 * math.sin(6 * t) * gl, 0), 1 + .05 * eat); M.update(t, look=(0, .05), open=max(.45, 1.0 * eat), smile=1., mw=.22, close=0., sq=.05 * math.sin(9 * t) * gl + .10 * eat); [e.set((0, .05), wk if i == 1 else (blink(t, 3) if t < 111.2 else (0 if t < 112.4 else blink(t, 3)))) for i, e in enumerate(M.eyes)]; setv(M.mat, 'glow', .03 + .07 * gl * (.7 + .3 * math.sin(6 * t)))
        for o, (a, zz, dt, s2) in zip(S, sd): x = ((t - 110.9 - dt) % 1.6) / 1.6 if t > 110.9 + dt else 0; R = .8 + s2 * x; o.location = (R * math.cos(a), -.4 + zz, z + R * math.sin(a)); q = math.sin(x * math.pi) ** .6 if x > 0 else 1e-4; o.scale = (q, q, q)
        for i, (o, x, d, s2) in enumerate(HR): k = ((t - 111.2 - d) / 1.7); o.location = (x + .12 * math.sin(4 * t + i), -.9, z + .5 + 1.9 * clamp(k)); q = s2 * pop(k, 0, .25) * (1 - ss(k, .75, 1.)) if 0 < k < 1 else 1e-4; o.scale = (q, q, q)
        pl.data.energy = 50 + 110 * gl; C.set((0, -keys(t, (109.7, 8.8), (111.4, 7.8), (113.3, 7.5)), .15), (0, 0, -.12), t=t)
    return u, lambda t: dict(M=(0, 0, .3))
SHOTS = dict(s06a=(76.55, 82.15, s06a), s06b=(81.95, 88.05, s06b), s06c=(87.85, 91.1, s06c), s07a=(90.9, 93.85, s07a), s07b=(93.65, 99.1, s07b), s07c=(98.9, 105.2, s07c), s08a=(105.0, 110.0, s08a), s08b=(109.8, 113.27, s08b))
