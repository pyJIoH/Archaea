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
    if not mats or 'a' not in mats: mats['a'] = gummy('mitoA', hexc('#e8842f'), hexc('#a8380c'), hexc('#ffd9a0'), alpha=.6, glow=.05); mats['b'] = solid('mitoB', hexc('#ffb347'), emit=.35)
    e = empty(name, parent); T = Tube(name + 'a', 26, 16, mats['a'], e); u = np.linspace(-1, 1, 26); T.set(np.stack([u * L / 2, 0 * u, 0 * u], 1), L * .24 * np.clip(1 - np.abs(u) ** 3, .02, 1) ** .5)
    C = Tube(name + 'b', 110, 6, mats['b'], e); w = np.linspace(-1, 1, 110); C.set(np.stack([w * L * .40, 0 * w, L * .15 * np.tanh(2 * np.sin(w * 13)) * (1 - w ** 4)], 1), L * .024); return e
class Nucleus:
    def __init__(s, name, r, parent, col='#7a5bd0'):
        s.root = empty(name, parent); ball(name + 'o', r, gummy(name + 'm', hexc(col), hexc('#2b1a8f'), hexc('#d8c8ff'), alpha=.6, spots=.5), s.root, sub=5); ball(name + 'i', r * .38, solid(name + 'n', hexc('#c78be0'), emit=.25), s.root, (r * .15, .05, r * .1), 4)

# ---------- 6. ВЗРЫВ СЛОЖНОСТИ ----------
def s06a():
    env = sea('#b8f3ff', '#2a8fe6', '#1b2f8f', seed=21, glow=('#8fd0ff', .5, .6, .34, .7), mote='#fff6d8'); C = Cam(60, .3); mats = {}
    A = Archaeon('A', dna=False, seed=2, n_arm=9, arm_len=.62, size=(1.35, 1.1, 1.4), eye=.29); setv(A.mat, 'dense', .85); N = Nucleus('N', .50, A.root); M = [mito(f'm{i}', A.root, .5, mats) for i in range(8)]; r = random.Random(4); mp = [(1.0 * math.cos(a), .25, .98 * math.sin(a) - .05) for a in [i / 8 * TAU + .35 for i in range(8)]]
    er = solid('er', hexc('#8fd3ff'), emit=.25); ER = [Tube(f'er{i}', 40, 8, er, A.root) for i in range(3)]
    cols = [('#d4567f', '#4a1466', '#ffc2d6', '#1'), ('#b05aa8', '#3d1a6e', '#ecc8f0', '#1'), ('#d0605f', '#5e1a48', '#ffcdc4', '#1'), ('#a85fc0', '#331a78', '#e2ccff', '#1'), ('#cc5a92', '#481a5e', '#ffc8e2', '#1'), ('#c0506a', '#52163e', '#ffc0cc', '#1')]
    K = [Archaeon(f'K{i}', *c, seed=20 + i, n_arm=0, dna=False, voxel=.036, size=(1, .95, 1), alpha=.66, sub=4, guts=False) for i, c in enumerate(cols)]; KN = [Nucleus(f'KN{i}', .34, k.root, c[0]) for i, (k, c) in enumerate(zip(K, cols))]
    for i, k in enumerate(K): [mito(f'km{i}{j}', k.root, .36, mats).__setattr__('location', (.62 * math.cos(j * 2.1 + i), .1, .62 * math.sin(j * 2.1 + i))) for j in range(3)]
    for kn in KN: kn.root.location = (0, .1, -.42)
    pos = [(math.cos(a) * 1.02, (.35, -.25)[i % 2], .30 + math.sin(a) * 1.12) for i, a in enumerate([math.radians(x) for x in (90, 30, -30, -90, -150, 150)])]
    def u(t):
        env(t); g = pop(t, 78.45, 1.1, 1.3); cx = ss(t, 79.5, 80.0); hd = ss(t, 80.35, 81.1); sc = lerp(.62, 1.0, g) * lerp(1, .50, hd); A.pose((0, 0, .30 + .05 * math.sin(2 * t)), (0, .05 * math.sin(1.6 * t), 0), sc); burst = bump(t, 77.2, 77.6, 77.9, 78.4)
        A.dnak = 1 - ss(t, 79.3, 79.7); A.update(t, look=(.1 * math.sin(t), lerp(.1, .2, hd)), face=(0, .75), open=.35 + .5 * burst + .25 * hd, smile=.95, arm_k=1 - .85 * hd, sq=-.12 * burst + .08 * math.sin(clamp((t - 78.5) / .8) * TAU), pupil=1.1)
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
        s.root = empty(name); a = skin(name + 'a', '#6d4a2a', '#8a6238', rough=.38, scale=16, bump=.6); b = skin(name + 'b', '#3d291b', '#5b3e26', rough=.36, scale=16, bump=.6); c = skin(name + 'c', '#8b6a42', '#a5865a', rough=.45, scale=20)
        ball(name + 'h', 1, b, s.root, (0, 0, .62), 5, (.74, .24, .40)); ball(name + 'g', 1, a, s.root, (0, -.15, .58), 5, (.25, .20, .31)); [ball(f'{name}gl{i}{k}', 1, a, s.root, (k * .20, -.17, .42 + .13 * i), 3, (.10, .10, .055)) for i in range(3) for k in (-1, 1)]; s.seg = []
        for k in (-1, 1): Tube(f'{name}gs{k}', 16, 8, b, s.root).set(spline([(k * .66, 0, .52), (k * .80, .02, .15), (k * .76, .05, -.32)], 16), np.linspace(.075, .012, 16))
        for i in range(13):
            w = .70 - .026 * i; z = .33 - .108 * i; e = empty(f'{name}s{i}', s.root); e.location = (0, 0, z); ball(f'{name}x{i}', 1, c if i % 2 else a, e, (0, -.10, 0), 3, (.17 - .005 * i, .13, .066))
            for sg in (-1, 1): Tube(f'{name}p{i}{sg}', 14, 8, b if i % 2 else a, e).set(spline([(sg * .10, -.05, 0), (sg * w * .55, -.09, -.02), (sg * w * .95, .0, -.11), (sg * w * 1.04, .05, -.21)], 14), np.concatenate([np.linspace(.078, .070, 9), np.linspace(.064, .010, 5)]))
            s.seg.append((e, z))
        ball(name + 'py', 1, b, s.root, (0, .0, -1.12), 4, (.32, .12, .17)); lid = b; em = skin(name + 'ey', '#0c0a08', '#1a1512', rough=.12, scale=60, bump=1.); [ball(f'{name}ey{k}', 1, em, s.root, (k * .40, -.20, .70), 4, (.10, .085, .12)) for k in (-1, 1)]; o = ball(name + 'foc', .001, em, s.root); focus_on(o, (0, -.25, .4), .17); s.ant = [Tube(f'{name}an{k}', 30, 6, c, s.root) for k in (0, 1)]
    def update(s, t, curl=0., look=(0, 0)):
        for i, (e, z) in enumerate(s.seg): e.location = (.018 * math.sin(3 * t - .5 * i), -.035 * math.sin(2.4 * t - .4 * i), z); e.rotation_euler = (0, .03 * math.sin(3 * t - .5 * i), 0)
        w = np.linspace(0, 1, 30)
        for k, sg in ((0, -1), (1, 1)): s.ant[k].set(np.stack([sg * (.16 + .55 * w + .10 * np.sin(3 * w + 2 * t)), -.1 - .1 * w, .92 + .95 * w - .35 * w ** 2 + .05 * np.sin(5 * w - 3 * t)], 1), .020 * (1 - .75 * w))
class Opabinia:
    """пятиглазая опабиния — настоящий кембрийский зверь"""
    def __init__(s, name='opa'):
        s.root = empty(name); s.mat = gummy(name + 'm', hexc('#7d8a5c'), hexc('#2c3a26'), hexc('#cdd6a4'), alpha=.93, spots=.8); s.lid = solid(name + 'l', hexc('#5f6d45'), rough=.5, emit=.03, sss=.2); s.c = Clay(name + 'b', s.parts(0), s.mat, s.root, .045); fm = gummy(name + 'f', hexc('#97a56e'), hexc('#3d4c2c'), hexc('#dfe6b8'), alpha=.6)
        s.fl = [(ball(f'{name}f{i}{sg}', 1, fm, s.root, sub=3, scale=(.34, .035, .12)), i, sg) for i in range(6) for sg in (-1, 1)]; s.eyes = [Eye(f'{name}e{i}', (.25, .27, .29, .27, .25)[i], hexc('#8a4a20'), s.lid, s.root) for i in range(5)]; s.st = [Tube(f'{name}st{i}', 8, 8, s.lid, s.root) for i in range(5)]; s.m = Mouth(name + 'mo', s.root, .02)
        s.ep = [(-.42, -.30, .80), (-.27, -.36, .98), (0, -.38, 1.05), (.27, -.36, .98), (.42, -.30, .80)]
    def parts(s, t):
        w = lambda k: .07 * math.sin(3 * t - .8 * k); P = [('e', (0, -.05, .42), (.46, .38, .40))] + [('e', (w(i), .05 * i, .10 - .27 * i), (.40 - .035 * i, .28 - .02 * i, .22)) for i in range(6)]; q = .25 * math.sin(2.2 * t)
        P.append(('t', [(0, -.30, .22), (.05, -.62, -.02), (.25 + q * .5, -.80, -.12), (.52 + q, -.85, .10)], [.12, .10, .09, .10])); P += [('t', [(.50 + q, -.85, .08), (.60 + q, -.88, .22), (.52 + q, -.88, .34)], [.06, .055, .03]), ('t', [(.50 + q, -.85, .08), (.70 + q, -.86, .10), (.80 + q, -.86, .24)], [.06, .055, .03])]; return P
    def update(s, t, look=(0, 0)):
        s.c.set(s.parts(t))
        for o, i, sg in s.fl: o.location = (sg * (.55 - .03 * i) + .07 * math.sin(3 * t - .8 * i), .05 * i, .08 - .27 * i); o.rotation_euler = (0, sg * (.35 + .35 * math.sin(6 * t - .9 * i)), 0)
        for i, (e, st, p) in enumerate(zip(s.eyes, s.st, s.ep)): p = Vector(p) + Vector((.03 * math.sin(3 * t + i), 0, .03 * math.cos(2.6 * t + i))); e.root.location = p; e.set((look[0] + .3 * math.sin(2 * t + 1.7 * i), look[1]), blink(t + .13 * i, 3)); st.set(np.linspace(np.array([p.x * .45, -.05, .60]), np.array(p) + np.array([0, .06, -.04]), 8), .055)
        s.m.set(lambda X, Z: np.stack([X, np.full_like(X, -.44), Z], 1), 0, .44, .15, .4, .95)
class Fish:
    """ранняя бесчелюстная рыба: веретено, хвостовая складка, маленький глаз"""
    def __init__(s, name='fish', top='#2c5468', belly='#c4cdc4', fin='#8aa09e', seed=4, L=2.3):
        s.root = empty(name); s.L, s.K, s.R = L, 56, 24; m = skin(name + 'm', top, belly, rough=.30, scale=13, bump=.35, stripe=('#16303c', 15.)); s.o = Tube(name + 'b', s.K, s.R, m, s.root); fm = gummy(name + 'f', hexc(fin), hexc(top), hexc(belly), alpha=.62)
        q = lambda nm, a, b: mesh_obj(name + nm, np.zeros((a * b, 3)), [(i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1) for i in range(a - 1) for j in range(b - 1)], fm, s.root); s.dor = q('d', 34, 4); s.cau = q('c', 14, 9); s.e = [Eye(f'{name}e{k}', .125, hexc('#b8902a'), m, s.root) for k in (0, 1)]; s.g = [Tube(f'{name}g{i}', 10, 6, solid(name + f'gm{i}', hexc('#1a2c34'), rough=.6, coat=0), s.root) for i in range(5)]
    def update(s, t, **k):
        L = s.L; sw = lambda u: .17 * np.clip(u, 0, 1.3) ** 1.6 * np.sin(4.6 * u - 6.5 * t); prof = lambda u: L * .152 * np.clip(u + .012, 0, 1) ** .42 * np.clip(1.03 - u, 0, 1) ** .72 * 1.62
        u = np.linspace(0, 1, s.K); r = prof(u); V = tube_verts(np.stack([L * (.46 - u), 0 * u, 0 * u], 1), r, s.R); uu = np.clip(.46 - V[:, 0] / L, 0, 1); V[:, 1] = V[:, 1] * .58 + sw(uu); upd(s.o.o, V)
        a = np.linspace(.30, .99, 34); h = np.linspace(0, 1, 4); z0 = prof(a) * .93; hh = L * .055 * np.sin((a - .30) / .69 * math.pi) ** .6; upd(s.dor, np.stack([(L * (.46 - a))[:, None] - .06 * h, sw(a)[:, None] + 0 * h, z0[:, None] + hh[:, None] * h], -1).reshape(-1, 3))
        c = np.linspace(.90, 1.22, 14); v = np.linspace(-1, 1, 9); fan = L * (.022 + .115 * ((c - .90) / .32) ** .9); upd(s.cau, np.stack([(L * (.46 - c))[:, None] + .10 * np.abs(v) * -((c - .9) / .32)[:, None], sw(c)[:, None] + 0 * v, fan[:, None] * v], -1).reshape(-1, 3))
        for k_, sg in ((0, -1), (1, 1)): s.e[k_].root.location = (L * .385, sg * prof(np.array(.075)) * .50, .045); s.e[k_].set((.1, 0), 0)
        for i, T in enumerate(s.g): x = .150 + .032 * i; w = np.linspace(-.55, .30, 10); rr = prof(np.array(x)); T.set(np.stack([np.full(10, L * (.46 - x)) - .02 * np.cos(w * 3), -np.sqrt(np.clip(1 - w ** 2, 0, 1)) * rr * .585 + float(sw(np.array(x))), w * rr], 1), .0085)
class Jelly:
    def __init__(s, name, col, r=.4):
        s.root = empty(name); s.r = r; V, F = ico(4); keep = [f for f in F if V[list(f)][:, 2].min() > -.22]; ix = sorted({i for f in keep for i in f}); mp = {a: b for b, a in enumerate(ix)}; s.V = V[ix]; m = gummy(name + 'm', hexc(col), hexc('#6a2fb0'), hexc('#ffe6ff'), alpha=.5, glow=.25); s.o = mesh_obj(name + 'd', s.V * r, [tuple(mp[i] for i in f) for f in keep], m, s.root); s.T = [Tube(f'{name}t{i}', 24, 6, m, s.root) for i in range(7)]
    def update(s, t):
        q = .12 * math.sin(4 * t); low = np.clip(.4 - s.V[:, 2], 0, 1); W = s.V.copy(); W[:, :2] *= (1 + q * 1.6 * low)[:, None]; W[:, 2] *= 1 - q; upd(s.o, W * s.r)
        for i, T in enumerate(s.T): a = i / 7 * TAU; w = np.linspace(0, 1, 24); T.set(np.stack([s.r * .7 * math.cos(a) * (1 - .3 * w) + .10 * w * np.sin(6 * w - 4 * t + i), np.full(24, s.r * .7 * math.sin(a)), -.05 - w * s.r * 3], 1), .026 * (1 - .7 * w))
def s06b():
    env = sea('#a8fff0', '#17a5b8', '#0a3f73', seed=22, glow=('#fffbe0', .5, .72, .32, .8), rays=.8, n=150); C = Cam(60, .30); K = 90; x, y = np.meshgrid(np.linspace(-5, 5, K), np.linspace(-3.5, 9, K)); hz = -2.25 + .14 * np.sin(1.2 * x) * np.cos(.9 * y) + .10 * y * .6; m, n = new_mat('sand'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 3., 'Detail': 6.}).outputs[0]; c = n.mix(nz, hexc('#6e5638'), hexc('#b49a6c')); p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .9, 'Normal': n.node('ShaderNodeBump', {'Strength': .4, 'Distance': .1, 'Height': nz}).outputs[0]}); mesh_obj('sand', np.stack([x, y, hz], -1).reshape(-1, 3), [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(K - 1) for j in range(K - 1)], finish(m, n, fogged(n, p.outputs[0], hexc('#0d3d4d'), 9, 19, .9)))
    r = random.Random(6); cols = ['#8f5a50', '#9a7a4a', '#5c5670', '#7c5a44', '#8c7c4c', '#4c6858']; SP = []
    for i in range(20):
        a = r.choice([-1, 1]); X = a * r.uniform(.5, 2.4); Y = r.uniform(-.8, 4.2); H = r.uniform(.45, 1.25); cc = cols[i % 6]; w = np.linspace(0, 1, 26); o = Tube(f'sp{i}', 26, 18, skin(f'spm{i}', cc, cc, rough=.9, scale=11, bump=1.2, sss=.25, emit=.03), None); kind = i % 3; SP.append((o, X, Y, H, kind, r.random() * 6, w))
    O = Mols('o2', 22, hexc('#ff3b30'), r=.085); od = [(r.uniform(-1.5, 1.5), r.uniform(-1.2, 1.2), r.uniform(0, 1.9)) for _ in range(22)]; T = Trilobite(); P = Opabinia(); FI = Fish(); F2 = Fish('f2', '#6b4a3a', '#c9b8a0', '#a08a70', 7); J = [Jelly('j0', '#d890b8', .42), Jelly('j1', '#9a90d0', .30)]; PB = Motes('burst', 90, bubblem('bbm'), ((-.01,) * 3, (.01,) * 3), r=(.03, .11), seed=3); g = np.random.default_rng(1); BD = g.normal(size=(90, 3)); BD /= np.linalg.norm(BD, axis=1)[:, None]; BS = g.uniform(1.5, 5, 90)
    fl = light('POINT', (0, -2, .2), 0, (1, .95, .75), 1.)
    def u(t):
        env(t); up = ss(t, 82.3, 84.6); B = 85.50; b = clamp((t - B) / .9); out = 1 - (1 - b) ** 3; fl.data.energy = 2500 * max(0, 1 - abs(t - B - .05) / .22)
        for o, X, Y, H, kind, ph, w in SP: h = H * (.55 + .45 * up); sw = .08 * np.sin(1.6 * t + ph + 2 * w) * w; rad = {0: .10 + .10 * w + .04 * np.sin(w * 22), 1: .05 + .22 * w ** 1.4, 2: .16 * np.sin(np.clip(w * 2.7 + .35, 0, math.pi)) + .05}[kind] * (.6 + .5 * H); o.set(np.stack([X + sw, np.full(26, Y), -2.3 + .06 * Y + h * w], 1), rad)
        for i, (x, y, d) in enumerate(od): k = ((t - 82.8 - d) / 1.7) if t < 85.5 else 2; O.set(i, (x + .1 * math.sin(4 * t + i), y, lerp(-2.6, 3.6, clamp(k))), 1.1 if 0 < k < .98 else 0, 2 * t + i)
        PB.o.hide_render = not 0 < b < 1; pp = np.array([0, -.6, .1]) + BD * (BS * out)[:, None]; V, _ = ico(2); upd(PB.o, (pp[:, None] + V[None] * (PB.r * 1.6 * (1 - b) ** .5)[:, None, None]).reshape(-1, 3))
        def fly(home, front, t0, t1, big): k = bump(t, t0, t0 + .28, t1, t1 + .32); o = pop(t, B, .75, 1.4); h = Vector((0, 0, .1)).lerp(Vector(home), o); return h.lerp(Vector(front), k), o * lerp(1, big, k), k
        l, s_, k = fly((-.72, .8, 1.42), (0, -1.9, .28), 85.98, 86.55, 1.5); P.root.location = l; P.root.scale = (.62 * s_ + 1e-3,) * 3; P.root.rotation_euler = (0, .12 * math.sin(3 * t), .1 * math.sin(2 * t)); P.update(t)
        l, s_, k = fly((.80, .3, -.62), (0, -1.9, .30), 86.62, 87.12, 1.5); T.root.location = l; T.root.scale = (.60 * s_ + 1e-3,) * 3; T.root.rotation_euler = (lerp(-.35, -.1, k), lerp(-.5, .06 * math.sin(4 * t), k), lerp(.25, 0, k)); T.update(t)
        l, s_, k = fly((-.60, .2, -.35), (0, -1.9, .30), 87.18, 87.9, 1.45); FI.root.location = l; FI.root.scale = (.60 * s_ + 1e-3,) * 3; FI.root.rotation_euler = (0, .12 * math.sin(3 * t), .25 * math.sin(2 * t) * k); FI.update(t)
        l, s_, k = fly((.55, 1.6, .75), (.5, 1, .75), 99, 99, 1); F2.root.location = l + Vector((.1 * math.sin(1.4 * t), 0, .06 * math.sin(2 * t))); F2.root.scale = (.42 * s_ + 1e-3,) * 3; F2.update(t + 1)
        for i, (j, h) in enumerate(zip(J, ((.85, .9, 1.95), (-1.15, 1.8, .35)))): l, s_, k = fly(h, h, 99, 99, 1); j.root.location = l + Vector((0, 0, .12 * math.sin(1.3 * t + i))); j.root.scale = (s_ + 1e-3,) * 3; j.update(t + i)
        C.set((0, -keys(t, (81.9, 9.4), (85.3, 8.4), (85.9, 10.2), (88, 9.8)), lerp(-.1, .2, ss(t, 82, 85))), (0, 0, lerp(-.75, -.2, ss(t, 82, 85.2))), t=t, shake=.05 * bump(t, B - .05, B + .05, B + .15, B + .6))
    return u

# ---------- планетка: суша, динозавры, звери, ты ----------
def s06c():
    """суша → динозавры → звери → ты: большой горизонт на закате"""
    R = 7.; Q = 2.3 / R; world(hexc('#7a86a4'), .62); backdrop('#2f4c78', '#c07a4a', '#e8a866', y=30, size=25, glow=('#ffe0ae', .5, .53, .42, .9)); light('AREA', (-5, -5, 5), 1050, (1, .88, .74), 3); light('AREA', (5, -6, 3), 320, (.75, .85, 1), 4); light('AREA', (3, 7, 3.2), 1500, (1, .62, .34), 3); light('AREA', (-4, 6, 3), 700, (1, .70, .45), 3); C = Cam(60, .55); W = empty('world'); r = random.Random(2); g = np.random.default_rng(6)
    m, n = new_mat('ground'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 1.1, 'Detail': 10.}).outputs[0]; nf = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 14., 'Detail': 8.}).outputs[0]; sx = n.node('ShaderNodeSeparateXYZ', {0: tc}); a = n.math('ARCTAN2', sx.outputs[0], sx.outputs[2]); c = n.mix(nf, n.ramp(nz, [(.38, hexc('#2e3a1a')), (.62, hexc('#5d6a30'))]), hexc('#4a3a22'))
    edge = lambda k: n.math('MULTIPLY', n.math('SUBTRACT', n.math('ADD', a, n.math('MULTIPLY', n.math('SUBTRACT', nz, .5), .5 * Q)), k * Q), 9. / Q, cl=True); wet = edge(.52); c = n.mix(edge(.30), c, n.mix(nf, hexc('#8a7048'), hexc('#c2a878'))); c = n.mix(wet, c, hexc('#0f3040')); p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': n.math('SUBTRACT', .95, n.math('MULTIPLY', wet, .80)), 'Normal': n.node('ShaderNodeBump', {'Strength': n.math('SUBTRACT', .6, n.math('MULTIPLY', wet, .42)), 'Distance': .06, 'Height': n.math('ADD', nz, n.mix(wet, nf, n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 34., 'Detail': 6., 'Distortion': .6}).outputs[0]))}).outputs[0]}); ball('globe', R, finish(m, n, fogged(n, p.outputs[0], hexc('#c98a58'), 10.5, 15, .75)), W, sub=7)
    def at(ang, y=0., h=0.): e = empty(f'at{ang}{y}', W); a = math.radians(ang * Q); q = math.sqrt(R * R - y * y); e.location = (q * math.sin(a), y, q * math.cos(a)); e.rotation_euler = (0, a, 0); f = empty(f'in{ang}{y}', e); f.location = (0, 0, h); return f
    def blades(nm, P, D, L, w, mat, par):
        P, D = np.asarray(P), np.asarray(D); sd = np.cross(D, g.normal(size=D.shape)); sd /= np.linalg.norm(sd, axis=1)[:, None] + 1e-9; w = np.broadcast_to(w, (len(P),))[:, None]; L = np.broadcast_to(L, (len(P),))[:, None]; md = P + D * L * .55 + sd * w * .2; V = np.stack([P - sd * w, P + sd * w, md + sd * w * .7, P + D * L, md - sd * w * .7], 1).reshape(-1, 3); return mesh_obj(nm, V, [tuple(5 * i + k for k in range(5)) for i in range(len(P))], mat, par, smooth=False)
    # трава
    n_ = 26000; an = g.uniform(math.radians(-215 * Q), .27 * Q, n_); y = g.uniform(-1.9, 2.6, n_); q = np.sqrt(R * R - y * y); P = np.stack([q * np.sin(an), y, q * np.cos(an)], 1); D = P / R + g.normal(size=(n_, 3)) * .28; D /= np.linalg.norm(D, axis=1)[:, None]; L = g.uniform(.04, .13, n_) * (1 + .7 * np.sin(an * 31) * np.sin(y * 4)); blades('grass', P, D, L, .006, skin('grs', '#6f7d38', '#46521f', rough=.8, sss=.3, spec=.1), W)
    bark = skin('bark', '#4a3524', '#2e2016', rough=.9, scale=14, bump=1.); lf = [skin(f'leaf{i}', c, c, rough=.8, sss=.35, emit=.01, spec=.06) for i, c in enumerate(('#3c5423', '#55662a', '#2a4326'))]
    for i, (ang, yy, k) in enumerate(((-18, 1.3, 0), (-60, 1.6, 1), (-52, 1.2, 0), (-72, 1.4, 2), (-100, 1.5, 1), (-112, 1.9, 1), (-118, 1.1, 0), (-150, 1.3, 0), (-165, 1.7, 1), (-184, 1.2, 0), (-205, 1.5, 1), (6, 1.4, 2), (-30, 2.2, 1), (-88, 2.3, 1), (-140, 2.3, 1), (-172, 2.4, 1))):
        f = at(ang, yy); H = r.uniform(1.0, 1.7); Tube(f'tk{i}', 14, 10, bark, f).set(spline([(0, 0, -.1), (.04, 0, H * .5), (-.03, 0, H)], 14), np.linspace(.085, .030, 14))
        if k == 0: NL = 5200; d = g.normal(size=(NL, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; ce = np.array([(0, 0, H + .15), (.35, .1, H - .05), (-.36, 0, H), (.1, -.2, H + .38), (-.15, .2, H + .32)])[g.integers(0, 5, NL)]; blades(f'lf{i}', ce + d * (.40 * g.random(NL) ** .45)[:, None], d * .6 + g.normal(size=(NL, 3)) * .5, .052, .016, lf[i % 2], f)
        elif k == 1: h = g.random(1900) ** .8; a_ = g.uniform(0, TAU, 1900); rr = (.42 * (1 - h) + .02) * (.55 + .45 * np.abs(np.sin(h * 26))); d = np.stack([np.cos(a_), np.sin(a_), 0 * a_ - .35], 1); blades(f'lf{i}', np.stack([rr * .55 * np.cos(a_), rr * .55 * np.sin(a_), .30 + h * (H + .45)], 1), d, rr * .9 + .02, .014, lf[2], f)
        else:
            PP = []; DD = []
            for j in range(11): a_ = j / 11 * TAU; w = np.linspace(.05, 1, 60); rib = np.stack([.75 * w * math.cos(a_), .75 * w * math.sin(a_), H + .38 * w - .62 * w ** 2], 1); sd = np.array([-math.sin(a_), math.cos(a_), -.25]); PP += [rib, rib]; DD += [np.tile(sd, (60, 1)), np.tile(sd * [-1, -1, 1], (60, 1))]
            blades(f'lf{i}', np.vstack(PP), np.vstack(DD), .17, .014, lf[1], f)
    # тиктаалик
    a0 = at(28, -.35); gm = skin('tik', '#4a5534', '#a8a07a', rough=.32, scale=15, bump=.9); TK = Clay('tk', [('e', (0, 0, .20), (.50, .20, .15)), ('e', (-.50, 0, .24), (.30, .19, .095)), ('t', [(.3, 0, .20), (.8, 0, .18), (1.35, .06, .16)], [.15, .09, .025])] + [('t', [(x, y, .16), (x - .04, y * 1.8, .10), (x - .12, y * 2.3, .02)], [.075, .06, .045]) for x in (-.22, .30) for y in (-.18, .18)], gm, a0, .022, 4); te = [Eye(f'te{k}', .062, hexc('#c8a030'), gm, a0) for k in (0, 1)]; te[0].root.location = (-.56, -.09, .325); te[1].root.location = (-.52, .07, .33)
    # зауропод
    a1 = at(-34, -.15); a1.scale = (.80,) * 3; dm = skin('din', '#4f5a44', '#a39a7c', rough=.65, scale=11, bump=1.)
    def dp(t): s_ = .05 * math.sin(1.4 * t); return [('e', (-.05, 0, 1.02), (.58, .33, .38)), ('e', (.30, 0, 1.0), (.46, .30, .34)), ('t', [(-.42, 0, 1.12), (-.86, 0, 1.45), (-1.12 + s_ * .5, 0, 1.92), (-1.34 + s_, 0, 2.30)], [.25, .15, .10, .075]), ('e', (-1.46 + s_, 0, 2.33), (.18, .085, .085)), ('t', [(.55, 0, 1.0), (1.15, 0, .88), (1.85, .06, .84 + .05 * math.sin(2 * t)), (2.5, .12, .95 + .08 * math.sin(2 * t))], [.24, .13, .055, .012])] + [('t', [(x, y, .85), (x + .05 * math.sin(3 * t + ph), y, .45), (x + .08 * math.sin(3 * t + ph), y, .02)], [.17, .115, .12]) for x, y, ph in ((-.36, -.17, 0), (.46, -.17, 3.1), (-.28, .17, 3.1), (.54, .17, 0))]
    DN = Clay('dn', dp(0), dm, a1, .032, 4); de = Eye('de', .05, hexc('#a06a28'), dm, a1)
    # мамонт
    a2 = at(-84, -.15); mm = skin('mam', '#3d2616', '#4a2e1c', rough=.95, scale=9, bump=1., sss=.05, vor=0., spec=.1); mp = lambda t: [('e', (.12, 0, .86), (.58, .36, .44)), ('e', (-.42, 0, 1.12), (.33, .28, .34)), ('e', (-.42, 0, 1.44), (.17, .18, .13)), ('t', [(-.68, -.02, 1.02), (-.88, -.03, .66), (-.92 + .04 * math.sin(2 * t), -.03, .34), (-1.05 + .05 * math.sin(2 * t), -.03, .22)], [.14, .095, .065, .045])] + [('t', [(x, y, .6), (x + .04 * math.sin(3 * t + ph), y, .3), (x + .06 * math.sin(3 * t + ph), y, .02)], [.16, .125, .135]) for x, y, ph in ((-.25, -.18, 0), (.44, -.18, 3.1), (-.18, .18, 3.1), (.48, .18, 0))]; MM = Clay('mm', mp(0), mm, a2, .032, 3)
    nf_ = 46000; CE = np.array([(.12, 0, .86), (-.42, 0, 1.12), (-.42, 0, 1.44)] + [(x + .02, y, .36) for x, y in ((-.25, -.18), (.44, -.18), (-.18, .18), (.48, .18))]); RA = np.array([(.58, .36, .44), (.33, .28, .34), (.17, .18, .13)] + [(.15, .15, .36)] * 4)
    d = g.normal(size=(nf_, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; k = g.choice(7, nf_, p=[.52, .20, .08, .05, .05, .05, .05]); D = d * .42 + np.array([.12, 0, -1.]) + g.normal(size=(nf_, 3)) * .13; D /= np.linalg.norm(D, axis=1)[:, None]; low = np.clip(.35 - d[:, 2], .25, 1.); Lf = g.uniform(.09, .24, nf_) * np.where(k == 0, .45 + .75 * low, np.where(k == 1, .8, np.where(k == 2, .55, .45))); PF_ = CE[k] + d * RA[k] * .985; PF_[:, 2] = np.maximum(PF_[:, 2], .06); Lf = np.minimum(Lf, np.maximum(PF_[:, 2] - .01, .02) * 1.4); blades('fur', PF_, D, Lf, .0036, skin('fur', '#7a5031', '#3a2416', rough=.85, scale=5, bump=0, spec=.12), a2)
    iv = solid('iv', hexc('#cdbf9c'), rough=.35, emit=.02, coat=.3); [Tube(f'tusk{q}', 26, 12, iv, a2).set(spline([(-.62, q * .17, .92), (-.88, q * .26, .60), (-1.22, q * .24, .52), (-1.46, q * .14, .74), (-1.46, q * .06, 1.0)], 26), np.linspace(.060, .014, 26)) for q in (-1, 1)]; ball('mear', 1, mm, a2, (-.22, -.27, 1.16), 4, (.12, .04, .17)); me = Eye('me', .042, hexc('#6a4a2a'), mm, a2); me.root.location = (-.62, -.215, 1.17)
    a3 = at(-134, -.1); H = Human('you', 9000, lungs=False, alpha=.62, glow=.02); setv(H.cm, 'emit', 2.6); setv(H.om, 'emit', 5.); H.root.parent = a3; H.root.location = (0, 0, 1.285); H.root.scale = (.443,) * 3; H.root.rotation_euler = (0, 0, -.35)
    # дальние холмы
    HL = []
    for i, (yy, hh, cc) in enumerate(((11., .75, '#8a5c48'), (15., 1.25, '#b07a56'))): x = np.linspace(-16, 16, 220); z = -.55 + hh * (.5 + .5 * np.sin(x * .55 + i * 2)) * (.6 + .4 * np.sin(x * 1.3 + i)) + .09 * np.sin(x * 3.1 + i) + .04 * np.sin(x * 7.7); o = mesh_obj(f'hill{i}', np.vstack([np.stack([x, 0 * x + yy, 0 * x - 6], 1), np.stack([x, 0 * x + yy, z], 1)]), [(j, j + 1, 221 + j, 220 + j) for j in range(219)], emitm(f'hm{i}', hexc(cc), .62), None, smooth=False); HL.append((o, (.35, .18)[i]))
    def u(t):
        ang = keys(t, (87.8, -44), (88.35, -26), (88.75, -22), (89.05, 33), (89.45, 37), (89.75, 83), (90.02, 87), (90.36, 133), (91.1, 135)); W.rotation_euler = (0, math.radians(ang * Q), 0); W.location = (0, 0, .55 - R)
        for o, k in HL: o.location = (ang / 57.3 * 2.3 * k, 0, .55)
        [e.set((0, 0), 0) for e in te]; DN.set(dp(t)); de.root.location = (-1.51 + .05 * math.sin(1.4 * t), -.078, 2.365); de.set(); MM.set(mp(t)); me.set(); H.pose(t=t, breath=.3 * math.sin(2 * t), nod=.06)
        C.set((0, -keys(t, (87.8, 9.0), (89.9, 9.6), (90.6, 7.2), (91.1, 6.9)), keys(t, (87.8, 1.25), (89.9, 1.35), (90.6, 1.25))), (0, 0, keys(t, (87.8, .80), (89.9, 1.05), (90.6, 1.05))), t=t)
    return u
# ---------- 7. ДЕРЕВО ЖИЗНИ ----------
def tree(t0, mode):
    world(hexc('#161c38'), .35); backdrop('#0c1230', '#0a1028', '#04060f', glow=('#2f4a8a', .5, .58, .42, .55)); light('AREA', (-4, -6, 6), 620, (1, .95, .88), 4); light('AREA', (5, -4, -1), 200, (.5, .6, 1), 5); light('AREA', (2, 4, 4), 420, (.8, .7, 1), 3); MO = Motes('mo', 120, emitm('mom', hexc('#cfc6ff'), 1.5, .7), ((-4, 0, -5), (4, 7, 5)), r=(.01, .03), seed=5); C = Cam(60, .45)
    cb, ca, ce = '#f0962e', '#e8508a', '#5fc987'; M = {k: solid('br' + k, hexc(c), rough=.4, sss=.2, emit=.75, coat=.3) for k, c in dict(b=cb, a=ca, e=ce, r='#9fb4e0').items()}
    T = {k: Tube('T' + k, 40, 14, M[k]) for k in ('b', 'a', 'e')}; TR = Tube('Tr', 20, 14, M['r']); g = random.Random(4); TW = [(Tube(f'tw{i}', 18, 8, M[k]), k, p, sg * g.uniform(.45, .85), g.uniform(.24, .62), ball(f'tb{i}', .020, M[k], sub=3)) for i, (k, p, sg) in enumerate([(k, p, sg) for k in ('b', 'a') for p, sg in ((.26, 1), (.34, -1), (.42, 1), (.50, -1), (.57, 1), (.64, -1), (.71, 1), (.78, -1), (.84, 1), (.90, -1))] + [('e', .40, 1), ('e', .52, -1), ('e', .64, 1), ('e', .76, -1), ('e', .86, 1)])]
    B = Bacterium('B', hairs=10); A = Archaeon('A', dna=False, seed=2, n_arm=9, arm_len=.8, voxel=.03); K = Human('you', 9000, lungs=False, alpha=.34, glow=.03); node = ball('node', .06, M['r'], sub=4); node2 = ball('node2', .065, emitm('nd', hexc('#fff3c0'), 4.), sub=4); fr = Vector((.05, 0, -4.2)); EB = {k: ball('eb' + k, .032, M[k], sub=4) for k in ('b', 'a', 'e')}
    def u(t):
        MO.update(t); two = mode == 2; q = ss(t, 100.35, 101.35) if two else 0; at_ = ss(t, 102.95, 104.0) if two else 0; gr = lambda d: 1. if two else ss(t, 91.05 + d, 91.80 + d)
        tip = dict(b=Vector((-.98, 0, 1.05)), a=Vector((.0, 0, 1.45)).lerp(Vector((.28, 0, 1.45)), q), e=Vector((.98, 0, 1.05)).lerp(Vector((.92, -.5, -.95)), q).lerp(Vector((1.0, -.25, .42)), at_)); root = Vector((0, 0, -.75))
        def curve(k):
            e = tip[k]; m = root.lerp(e, .5) + Vector((e.x * .28, 0, -.12)); return spline([root, m, e], 40)
        P = {k: curve(k) for k in ('b', 'a')}; j = Vector(P['a'][int(39 * .42)]); s0 = root.lerp(Vector((.50, -.45, -1.45)), q).lerp(j, at_); e = tip['e']; m = s0.lerp(e, .5) + Vector((.22 * (1 - at_), -.05, -.10 - .12 * at_)); P['e'] = spline([s0, m, e], 40); hi = dict(b=bump(t, 101.45, 101.7, 102.0, 102.3), a=max(bump(t, 102.2, 102.45, 102.8, 103.1), .8 * bump(t, 103.8, 104.1, 104.6, 105.)), e=bump(t, 103.0, 103.4, 104.6, 105.)) if two else dict(b=0, a=0, e=0)
        G = dict(b=gr(.20), a=gr(.55), e=gr(.90))
        for k in T:
            n_ = G[k]; V = P[k]; w = np.linspace(0, 39 * max(n_, .02), 40); V = np.stack([np.interp(w, np.arange(40), V[:, i]) for i in range(3)], 1); T[k].set(V, np.linspace(.050, .022, 40) * (1 + .35 * hi[k]) * (n_ > .01) + 1e-4); setv(M[k], 'emit', .75 + 1.6 * hi[k])
            EB[k].location = V[-1]; EB[k].scale = ((1 + .35 * hi[k]) * (n_ > .01) + 1e-3,) * 3
        tg = gr(-.55) if not two else 1; TR.set(np.linspace(fr, fr.lerp(root, max(.02, tg)), 20), np.linspace(.085, .050, 20)); node.location = fr.lerp(root, max(.02, tg)); node.scale = (tg + 1e-3,) * 3; node2.location = j; node2.scale = (at_ * (1 + .2 * math.sin(8 * t)) + 1e-3,) * 3
        for (Tq, k, p, sg, L, bl) in TW:
            i = int(39 * p); o = P[k][i]; d = P[k][min(39, i + 2)] - P[k][max(0, i - 2)]; d /= np.linalg.norm(d); nrm = np.array([d[2], 0, -d[0]]) * np.sign(sg); LL = L * (.6 if k == 'e' else 1) * ss(G[k], p, min(1, p + .25)); s_ = np.linspace(0, 1, 18); V = o + (d * .75)[None] * (s_ * LL)[:, None] + nrm[None] * (np.sqrt(s_) * LL * .55 * abs(sg))[:, None]; Tq.set(V, (.017 - .011 * s_) * (LL > .01) + 1e-4); bl.location = V[-1]; bl.scale = (min(1, LL * 4) + 1e-3,) * 3
        pb = (pop(t, 91.80, .5) if not two else 1), (pop(t, 92.15, .5) if not two else 1), (pop(t, 92.5, .5) if not two else 1)
        B.pose(tip['b'] + Vector((-.02, -.1, .24)), (0, .10 * math.sin(2 * t) - .1, 0), .46 * pb[0] * (1 + .25 * hi['b']) + 1e-3); B.update(t, look=(.4 - 2 * at_ * 0, -.1), open=.3 + .5 * hi['b'], smile=.9); A.pose(tip['a'] + Vector((0, -.1, .46)), (0, .08 * math.sin(1.7 * t), 0), .42 * pb[1] * (1 + .22 * hi['a']) + 1e-3); A.update(t, look=(lerp(0, .3, at_), lerp(0, -.6, at_)), open=.3 + .5 * hi['a'], smile=.95)
        sur = bump(t, 100.4, 100.8, 102.6, 103.2) if two else 0; ks = .31 * pb[2] * (1 + .10 * hi['e']) + 1e-3; K.root.location = tip['e'] + Vector((0, 0, 2.905 * ks)); K.root.scale = (ks,) * 3; K.root.rotation_euler = (0, .03 * math.sin(1.5 * t), -.30 + .2 * math.sin(.5 * t)); K.pose(t=t, breath=.3 * math.sin(2 * t), nod=.10 * at_)
        z = ss(t, 103.2, 105) if two else 0; dd = lerp(10.6, 10.0, ss(t, t0, t0 + 3)); C.set((lerp(0, .32, z), -lerp(dd, 8.0, z), lerp(.15, .35, z)), (lerp(0, .36, z), 0, lerp(-.30, .18, z)), t=t)
    return u, lambda t: dict(B=tuple(B.root.location), A=tuple(A.root.location), K=(EB['e'].location.x, EB['e'].location.y - .12, EB['e'].location.z + .42))
def s07a(): return tree(90.9, 1)
def s07c(): return tree(98.9, 2)

def s07b():
    env = sea('#2d7fb0', '#164a80', '#0a2440', seed=31, glow=('#3fa0c8', .5, .72, .3, .5), rays=.0, k=.38, w=.35, n=170, mote='#9fd6ff'); C = Cam(60, .3); A = Archaeon('A', dna=False, seed=2, n_arm=11, arm_len=1.5, size=(.95, .9, 1.)); r = random.Random(3)
    def rk(nm, a, b): m, n = new_mat(nm); tc = n.node('ShaderNodeTexCoord').outputs['Object']; nz = n.node('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 3.2, 'Detail': 7.}).outputs[0]; p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': n.mix(n.ramp(nz, [(.35, (0, 0, 0, 1)), (.65, (1, 1, 1, 1))]), hexc(a), hexc(b)), 'Roughness': .8, 'Normal': n.node('ShaderNodeBump', {'Strength': .7, 'Distance': .15, 'Height': nz}).outputs[0]}); return finish(m, n, fogged(n, p.outputs[0], hexc('#06182c'), 10, 18, .9))
    rm = rk('rkm', '#17161c', '#5a4a3c'); K = 80; x, y = np.meshgrid(np.linspace(-5, 5, K), np.linspace(-3, 9, K)); z = -2.3 + .25 * np.sin(1.1 * x + 1) * np.cos(.8 * y) + .12 * np.sin(3 * x) * np.sin(2.6 * y) + .05 * y; mesh_obj('floor', np.stack([x, y, z], -1).reshape(-1, 3), [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(K - 1) for j in range(K - 1)], rm); CH = [(-1.35, 1.6, 2.6, .40), (1.45, 2.6, 3.1, .45), (-.3, 4.2, 2.2, .42), (1.05, .6, 1.2, .26)]
    for i, (X, Y, H, w) in enumerate(CH): u_ = np.linspace(0, 1, 30); Tube(f'ch{i}', 30, 20, rm).set(np.stack([X + .10 * np.sin(5 * u_ + i), np.full(30, Y) + .06 * np.cos(4 * u_), -2.4 + H * u_], 1), w * (1.25 - .75 * u_ + .16 * np.sin(17 * u_ + i) * (1 - .5 * u_)))
    m, n = new_mat('smk'); lw = n.node('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; p = n.node('ShaderNodeBsdfPrincipled', {'Base Color': hexc('#2b2f45'), 'Roughness': 1., 'Emission Color': hexc('#5a6a94'), 'Emission Strength': .25, 'Alpha': n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1., lw), 1.8), .42, cl=True)}); finish(m, n, p.outputs[0]); S = [(ball(f'sm{i}', 1, m, sub=3), i % 4, r.random(), r.uniform(-1, 1), r.uniform(.8, 1.2)) for i in range(110)]
    beam, n = new_mat('beam'); tc = n.node('ShaderNodeTexCoord').outputs['Object']; sx = n.node('ShaderNodeSeparateXYZ', {0: tc}); lw = n.node('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']; al = n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1., lw), 2.), n.math('MULTIPLY', n.math('SUBTRACT', 1., n.math('DIVIDE', sx.outputs[2], 6.), cl=True), n.val(.13, 'k'))); finish(beam, n, n.shmix(al, n.node('ShaderNodeBsdfTransparent').outputs[0], n.node('ShaderNodeEmission', {'Color': hexc('#e6fbff'), 'Strength': 1.2}).outputs[0]))
    RV = empty('rov'); yl = skin('yl', '#d9a516', '#a87c10', rough=.5, scale=3, bump=.1, emit=.05); dk = solid('dk', hexc('#20252e'), rough=.35, metal=.7, emit=.02); wt = solid('wt', hexc('#aeb6c0'), rough=.4, emit=.03)
    def box(nm, c, h, mat, bv=.02): V = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * np.array(h) + np.array(c); o = mesh_obj(nm, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, RV, smooth=False); b_ = o.modifiers.new('b', 'BEVEL'); b_.width = bv; b_.segments = 3; return o
    box('foam', (0, 0, .20), (.42, .30, .12), yl, .05); box('core', (0, .05, -.06), (.30, .22, .11), wt); [Tube(f'fr{i}', 2, 8, dk, RV).set(np.array([a, b], float), .018) for i, (a, b) in enumerate([((x, y, .10), (x, y, -.30)) for x in (-.38, .38) for y in (-.27, .27)] + [((x, -.30, z), (x, .30, z)) for x in (-.38, .38) for z in (-.30, -.08)] + [((-.38, y, -.30), (.38, y, -.30)) for y in (-.27, .27)])]; ball('cam', .075, solid('camg', hexc('#0a1420'), rough=.05, coat=1.), RV, (0, -.25, -.04), 4); [ball(f'lm{k}', .045, emitm(f'lmm{k}', (.9, .97, 1, 1), 9.), RV, (k * .27, -.29, .02), 4) for k in (-1, 1)]; Tube('thr', 24, 8, dk, RV).set(np.stack([.10 * np.cos(np.linspace(0, TAU, 24)) + .0, np.full(24, .1), .34 + .0 * np.linspace(0, 1, 24) + .02 * np.sin(np.linspace(0, TAU, 24))], 1), .02); Tube('umb', 40, 8, dk, RV).set(spline([(0, .05, .30), (.05, .1, 1.0), (.25, .3, 2.4), (.1, .5, 4.5)], 40), .016); lp = ball('lamp', .09, emitm('lampm', (1, 1, .92, 1), 14.), RV, (0, -.30, -.20), 4); CN = Tube('cone', 24, 32, beam, RV); w = np.linspace(0, 1, 24); CN.set(np.stack([0 * w, 0 * w, 6 * w], 1), .08 + 1.35 * w); sp = light('SPOT', (0, 0, 0), 0, (.9, 1, 1), .1); sp.data.spot_size = math.radians(44); sp.data.spot_blend = .6; sp.parent = RV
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
    world(hexc('#141c34'), .34); bd, bm = backdrop('#0b1330', '#121b3c', '#05070f', glow=('#5f7fb8', .5, .60, .36, .55), rays=.10); aqua_lights(k=.95); C = Cam(60, .6); K = Human('you', 15000); K.root.scale = (1.5,) * 3; MO = Motes('mo', 90, emitm('mom', (.8, .88, 1, 1), 1., .45), ((-3, -1, -4), (3, 6, 4)), r=(.012, .04), seed=8)
    M = Bacterium('M', base='#ff7a2a', deep='#c92a2a', rim='#ffd08a', L=2.1, r=.72, flag=False, cristae=True, alpha=.34, glow=.05); gb = ball('lens', .80, bubblem('lens', (1, .9, .94, 1)), sub=6); cy = ball('cyt', .77, gummy('cytm', hexc('#b8457f'), hexc('#3a0f3c'), hexc('#ffc0d8'), alpha=.95, glow=.03), sub=5); O = Mols('o2', 26, hexc('#ff3b30'), r=.050); r = random.Random(6); od = [(r.uniform(-.9, .9), r.uniform(-.5, .5), r.uniform(0, .95)) for _ in range(26)]; pl = light('POINT', (0, -.9, .2), 0, hexc('#7fd4ff'), .5)
    def u(t):
        setv(bm, 'time', .12 * t); MO.update(t); pt = 0.; op = pop(t, 107.0, .6, 1.05) * (1 - ss(t, 108.35, 108.7)); inh = ss(t, 108.6, 109.7); lit = ss(t, 108.95, 109.75)
        K.root.location = (0, 0, 1.25); K.root.rotation_euler = (0, 0, .30 * math.cos(.45 * (t - 105))); K.pose(armR=((-.055, -.205, 1.165), (-.9, -.15, -.6), pt), hand=(None, tuple(x * pt for x in (.0, .0, .55))), nod=lerp(.05, .14, inh) - .16 * op, breath=.18 * math.sin(2 * t) * (1 - inh) + 1.25 * inh, t=t); setv(K.lm, 'emit', .20 + 2.6 * lit); setv(K.cm, 'emit', 1.5 + 1.6 * ss(t, 109.35, 110.0)); setv(K.om, 'emit', 3.2 + 5 * ss(t, 109.35, 110.0) + 3. * op); pl.data.energy = 60 * lit
        c = Vector((0, -1.0, .12 + .015 * math.sin(2 * t))); gb.location = c; gb.scale = (op + 1e-3,) * 3; cy.location = c + Vector((0, .25, 0)); cy.scale = (op + 1e-3, op * .45 + 1e-3, op + 1e-3); M.pose(c + Vector((0, -.20, 0)), (0, .06 * math.sin(2 * t), 0), .52 * op + 1e-3); M.show(op > .02); gb.hide_render = cy.hide_render = op < .02
        if op > .02: M.update(t)
        ns = Vector((.0, -.36, 1.17)); hi_ = Vector((0, -.02, .84)); ca = Vector((0, .06, .40))
        for i, (x, z, d) in enumerate(od): k = clamp((t - 108.45 - d) / .95); st = Vector((x * 1.3, -1.9, 1.35 + z)); q = clamp(k / .62); p = st.lerp(ns, q ** 1.5) if k < .62 else ns.lerp(hi_, (k - .62) / .14) if k < .76 else hi_.lerp(ca, (k - .76) / .24); O.set(i, p, ss(k, 0, .15) * (1 - ss(k, .88, 1)) * lerp(1, .55, ss(k, .4, .65)), 2 * t + i)
        C.set((lerp(-.25, 0, ss(t, 105, 107)), -keys(t, (105, 8.4), (106.9, 7.6), (107.4, 6.9), (108.5, 6.9), (109.9, 4.7)), .35), (0, 0, keys(t, (105, .02), (106.9, .02), (107.4, .0), (108.5, .10), (109.9, .36))), t=t)
    return u, lambda t: dict(L=(0, -1.05, .12))
def s08b():
    world(vlerp(hexc('#7a2a78'), (.40, .36, .46, 1), .6), .34); bd, bm = backdrop('#5a2348', '#3d1140', '#14061f', glow=('#c98a5a', .5, .56, .40, .75)); aqua_lights(fill=(1, .55, .9), rim=(1, .8, .5)); C = Cam(60, .24); ves = gummy('ves', hexc('#a85a80'), hexc('#4a1c44'), hexc('#d8a8c0'), alpha=.26); r = random.Random(12); V = [ball(f'v{i}', r.uniform(.2, .55), ves, None, (r.choice([-1, 1]) * r.uniform(1., 3), r.uniform(2.5, 6), r.uniform(-4, 4)), 4) for i in range(16)]; V0 = [tuple(v.location) for v in V]
    M = Bacterium('M', base='#ff7a2a', deep='#c92a2a', rim='#ffd08a', L=2.1, r=.72, eye=.24, flag=False, cristae=True, alpha=.34, glow=.05); m2 = {}; SM = [mito(f'sm{i}', None, .8, m2) for i in range(5)]; sp = [(-1.3, 2.6, 1.7), (1.4, 3.2, 1.2), (-1.5, 2.4, -1.5), (1.3, 2.8, -1.9), (.2, 3.6, 2.7)]; O = Mols('o2', 14, hexc('#ff3b30'), r=.11); od = [(r.uniform(0, TAU), r.uniform(2.3, 3.0), i * .115) for i in range(14)]; am = emitm('atp', hexc('#fff07a'), 6.); S = [ball(f's{i}', r.uniform(.03, .065), am, None, sub=3) for i in range(50)]; sd = [(r.uniform(0, TAU), r.uniform(-.7, 1.), r.uniform(0, 1.6), r.uniform(1.8, 3.3)) for _ in S]
    red = solid('hrt', hexc('#ff3d6e'), rough=.2, emit=.5, coat=1.); w = np.linspace(0, TAU, 40); HR = []
    na, nb = 48, 14; ph = np.arange(na) / na * TAU; th = np.linspace(.02, math.pi - .02, nb); hx = 16 * np.sin(ph) ** 3 / 16; hz = (13 * np.cos(ph) - 5 * np.cos(2 * ph) - 2 * np.cos(3 * ph) - np.cos(4 * ph)) / 16
    HV = np.stack([np.outer(np.sin(th) ** .8, hx), -np.outer(np.cos(th), np.ones(na)) * .42, np.outer(np.sin(th) ** .8, hz)], -1).reshape(-1, 3) * .17; HF = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nb - 1) for j in range(na)] + [tuple(range(na))[::-1], tuple((nb - 1) * na + j for j in range(na))]
    for i in range(7): HR.append((mesh_obj(f'h{i}', HV, HF, red), r.uniform(-1., 1.), r.uniform(0, 1.0), r.uniform(.8, 1.3)))
    pl = light('POINT', (0, -1.5, 0), 60, hexc('#ffc46b'), .6)
    def u(t):
        setv(bm, 'time', .2 * t); gl = ss(t, 110.8, 111.4); eat = 0.; z = .28 + .06 * math.sin(2 * t); mo = Vector((.05, -.25, z))
        for v, l in zip(V, V0): v.location = (l[0] + .2 * math.sin(.7 * t + l[2]), l[1], l[2] + .2 * math.cos(.6 * t + l[0]))
        for i, (s_, p) in enumerate(zip(SM, sp)): s_.location = (p[0] + .1 * math.sin(t + i), p[1], p[2] + .1 * math.cos(1.2 * t + i)); s_.rotation_euler = (0, i + .3 * math.sin(.8 * t + i), 0)
        for i, (a, R, d) in enumerate(od): k = clamp((t - 109.75 - d * .75) / .8); O.set(i, Vector((R * math.cos(a) * .75, -1.2, z + R * math.sin(a))).lerp(mo, k ** 1.5), pop(t, 109.5 + d * .4, .4) * (1 - ss(k, .8, 1.)), 2 * t + i); eat = max(eat, bump(k, .5, .8, .92, 1.001) if k < 1 else 0)
        wk = bump(t, 111.45, 111.6, 111.95, 112.1); M.pose((0, 0, z), (0, .07 * math.sin(2 * t) + .06 * math.sin(6 * t) * gl, 0), 1 + .05 * eat); M.update(t, look=(0, .05), open=max(.45, 1.0 * eat), smile=1., mw=.22, close=0., sq=.05 * math.sin(9 * t) * gl + .10 * eat); [e.set((0, .05), wk if i == 1 else (blink(t, 3) if t < 111.2 else (0 if t < 112.4 else blink(t, 3)))) for i, e in enumerate(M.eyes)]; setv(M.mat, 'glow', .03 + .07 * gl * (.7 + .3 * math.sin(6 * t)))
        for o, (a, zz, dt, s2) in zip(S, sd): x = ((t - 110.9 - dt) % 1.6) / 1.6 if t > 110.9 + dt else 0; R = .8 + s2 * x; o.location = (R * math.cos(a), -.4 + zz, z + R * math.sin(a)); q = math.sin(x * math.pi) ** .6 if x > 0 else 1e-4; o.scale = (q, q, q)
        for i, (o, x, d, s2) in enumerate(HR): k = ((t - 111.2 - d) / 1.7); o.location = (x + .12 * math.sin(4 * t + i), -.9, z + .5 + 1.9 * clamp(k)); q = 1e-4; o.hide_render = True; o.scale = (q, q, q)
        pl.data.energy = 50 + 110 * gl; C.set((0, -keys(t, (109.7, 8.8), (111.4, 7.8), (113.3, 7.5)), .15), (0, 0, -.12), t=t)
    return u, lambda t: dict(M=(0, 0, .3))
SHOTS = dict(s06a=(76.55, 82.15, s06a), s06b=(81.95, 88.05, s06b), s06c=(87.85, 91.1, s06c), s07a=(90.9, 93.85, s07a), s07b=(93.65, 99.1, s07b), s07c=(98.9, 105.2, s07c), s08a=(105.0, 110.0, s08a), s08b=(109.8, 113.27, s08b))
