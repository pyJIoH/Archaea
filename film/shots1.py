from lib import *

def sea(top='#6fe3df', mid='#1390b0', bot='#083a66', glow=('#e8fff2', .5, .66, .28, .6), rays=.45, n=130, mote='#dffcff', seed=0, k=1., w=.6):
    world(vlerp(hexc(mid), (.55, .6, .7, 1), .62), w); bd, bm = backdrop(top, mid, bot, glow=glow, rays=rays); aqua_lights(k=k)
    M = Motes('motes', n, emitm('motem', hexc(mote), 1.1, .55), ((-4, -5, -5), (4, 7, 5)), seed=seed)
    def u(t): M.update(t); setv(bm, 'time', t * .22)
    return u

def wave_path(t, sg=1, h=1.5, w=1.35, f=7.):
    a = math.sin(f * t) * .28
    return [(sg * w * .85, -.25, .45), (sg * (w + .25), -.35, h * .7), (sg * (w + .1 + a), -.35, h * 1.12), (sg * (w - .02 + 1.7 * a), -.35, h * 1.42)]

# ---------- 1. ХУК ----------
def s01():
    env = sea(); A = Archaeon('A', dna=False); B = Bacterium('B', hairs=16); C = Cam(60, .28)
    rw, lw, hug = A.arm_at(50), A.arm_at(130), A.arm_at(-10)
    UP = lambda s: [(s * 1.0, -.2, .6), (s * 1.25, -.3, 1.1), (s * 1.05, -.3, 1.6), (s * 1.15, -.3, 1.95)]
    def u(t):
        env(t)
        p = pop(t, -.30, .75); off = bump(t, 1.35, 1.6, 2.5, 2.75); proud = bump(t, 2.7, 3.0, 3.6, 4.0); fr = ss(t, 4.7, 5.4)
        A.pose((lerp(0, -.38, fr), 0, lerp(-3.2, .25, p) + .08 * math.sin(2.1 * t)), (0, .06 * math.sin(1.7 * t) - .10 * off + .12 * fr, .25 * off), 1.0)
        talk = .5 + .4 * math.sin(11 * t) if (t < 1.2 or 2.7 < t < 3.5) else .15
        rc = {rw: (wave_path(t), bump(t, .5, .9, 1.4, 1.8))}
        if proud > 0: rc = {rw: (UP(1), proud), lw: (UP(-1), proud)}
        if fr > 0: rc = {hug: ([(1.02, -.5, -.25), (1.25, -.8, -.48), (1.42, -1.0, -.70), (1.68, -1.05, -.76)], fr)}
        squash = .25 * math.sin(clamp((t - .35) / .5) * math.pi) - .12 * proud
        A.update(t, look=(lerp(0, .75, fr), lerp(-.05, -.35, fr)), open=talk * (1 - off), smile=lerp(.8, -.55, off), squint=off, brow=.35 * off, sq=squash, reach=rc, pupil=1.08)
        q = pop(t, 4.62, .8)
        B.pose((lerp(4.2, .92, q), -.95, lerp(-1.8, -1.02, q) + .07 * math.sin(2.6 * t)), (0, -.12 + .1 * math.sin(3 * t), .0), .80)
        B.update(t, look=(-.75 * bump(t, 5.0, 5.3, 6.6, 7), .3), open=.5, smile=.9)
        d = keys(t, (0, 5.4), (1.3, 6.0), (4.4, 9.2), (5.6, 10.8), (6.6, 10.2)); C.set((.0, -d, .15), (0, 0, lerp(-.02, -.28, ss(t, 1, 4.6))), t=t, roll=.02 * math.sin(t))
    return u, lambda t: dict(A=tuple(A.root.location), B=tuple(B.root.location))

# ---------- 4. ВСТРЕЧА ----------
def helmet(parent):
    """крылатый шлем — шутка про Тора"""
    gold = solid('gold', hexc('#ffc93c'), rough=.18, metal=1., emit=.08); steel = solid('steel', hexc('#c9d6e8'), rough=.2, metal=1., emit=.06); wh = solid('wing', hexc('#ffffff'), rough=.5, emit=.25)
    e = empty('helm', parent); V, F = ico(5); keep = [f for f in F if V[list(f)][:, 2].min() > -.02]; ix = sorted({i for f in keep for i in f}); mp = {a: b for b, a in enumerate(ix)}
    mesh_obj('dome', V[ix] * np.array([.80, .78, .62]), [tuple(mp[i] for i in f) for f in keep], steel, e)
    a = np.linspace(0, TAU, 64); T = Tube('rim', 64, 10, gold, e); T.set(np.stack([.81 * np.cos(a), .79 * np.sin(a), 0 * a], 1), .06)
    b = np.linspace(0, math.pi, 40); T2 = Tube('crest', 40, 10, gold, e); T2.set(np.stack([0 * b, -.79 * np.cos(b), .63 * np.sin(b)], 1), .05)
    for sg in (-1, 1):
        w = empty(f'w{sg}', e); w.location = (sg * .78, -.1, .12); w.rotation_euler = (0, sg * .30, 0)
        for i in range(4):
            L = .95 - .17 * i; f = ball(f'f{sg}{i}', 1, wh, w, (sg * (.10 + .085 * i), -.03 * i, .42 - .13 * i), 4, (.085, .05, L * .5)); f.rotation_euler = (0, sg * (.12 + .26 * i), 0)
    return e
def s04a():
    env = sea('#8fe8ff', '#1f86d6', '#0b2f73', seed=4, mote='#ffffff'); A = Archaeon('A', dna=False, n_arm=10, arm_len=1.45, seed=2); B = Bacterium('B', hairs=18, L=1.55); H = helmet(A.root)
    O = Mols('o2', 7, hexc('#ff3b30'), r=.13); C = Cam(60, .26); r = random.Random(4); pa = [(r.uniform(.2, 2.2), r.uniform(-1.6, 1.6)) for _ in range(7)]
    fl = light('AREA', (-1, -4, 5), 0, (.75, .85, 1), 3); tops = [i for i, a in enumerate(A.arms) if 25 < math.degrees(a['a']) % 360 < 155]
    def u(t):
        env(t); thor = bump(t, 48.75, 48.95, 49.95, 50.25); ent = ss(t, 43.7, 45.5)
        A.pose((lerp(-3.4, -.52, ent), 0, .62 + .09 * math.sin(1.8 * t)), (0, .10 * math.sin(1.5 * t) - .06 * thor, .15), .92)
        H.location = (0, .02, lerp(3.6, .84, pop(t, 48.72, .35, 1.2)) if t < 50 else lerp(.84, 4.4, ss(t, 50.0, 50.35))); H.rotation_euler = (-.12, .05 * math.sin(9 * t), 0)
        for o in H.children_recursive: o.hide_render = not (48.70 < t < 50.4)
        fl.data.energy = 2600 * max(0, 1 - abs(t - 49.0) / .10) + 1800 * max(0, 1 - abs(t - 49.25) / .08)
        see = ss(t, 45.8, 46.5); toB = ss(t, 49.6, 50.1)
        rc = {}
        for j, i in enumerate(tops):
            sg = 1 if math.cos(A.arms[i]['a']) > 0 else -1; q = .16 * j; rc[i] = ([(sg * 1.0, -.1 + q, .30 - q), (sg * 1.3, -.2 + q, .30 - q), (sg * 1.5, -.25 + q, .52 - q), (sg * 1.55, -.25 + q, .85 - q)], thor)
        A.update(t, look=(lerp(.2, lerp(.1, .8, toB), see), lerp(0, -.15, see)), open=.55 * thor + .25 * bump(t, 45.9, 46.1, 46.6, 46.9), smile=lerp(.6, 1., thor), reach=rc, sq=.22 * math.sin(clamp((t - 48.98) / .35) * math.pi))
        eb = ss(t, 44.0, 45.9)
        B.pose((lerp(3.8, .72, eb), -.55, lerp(-1.6, -1.22, eb) + .08 * math.sin(2.4 * t)), (0, .12 * math.sin(2.1 * t), 0), .82)
        eat = 0.; m = B.root.matrix_basis @ Vector((.30, -.62, -.22))      # вдох пузырьков кислорода 50.8–52
        for i in range(7):
            T0 = 50.35 + i * .24; k = ss(t, T0, T0 + .55); x0, z0 = -.25 + .36 * i, -2.55 - .22 * pa[i][1] * (1 if i % 2 else -1)
            idle = Vector((x0, -1.3, z0 + .1 * math.sin(2 * t + i))); O.set(i, idle.lerp(m, k), .95 * pop(t, 49.7 + .08 * i, .5) * (1 - ss(k, .72, 1.)), t + i); eat = max(eat, bump(k, .35, .7, .9, 1.))
        B.update(t, look=(lerp(-.7, .1, bump(t, 50.2, 50.5, 51.9, 52.2)), .35), open=lerp(.25, 1., eat), smile=.9, sq=.18 * eat); setv(B.mat, 'glow', .5 * ss(t, 50.8, 51.9) * (.7 + .3 * math.sin(9 * t)))
        x = keys(t, (46.7, 0.), (47.3, -.48), (49.6, -.48), (50.2, .70), (51.9, .70), (52.4, 0)); z = keys(t, (46.7, -.45), (47.3, .55), (49.6, .55), (50.2, -1.45), (51.9, -1.45), (52.4, -.4))
        d = keys(t, (44.4, 12.5), (46.6, 11.6), (47.3, 9.0), (49.6, 8.8), (50.2, 7.6), (51.9, 7.2), (52.4, 10.)); C.set((x * .9, -d, z + .15), (x, 0, z), t=t, shake=.02 * max(0, 1 - abs(t - 49.02) / .2))
    return u, lambda t: dict(A=(A.root.location.x, 0, A.root.location.z + 1.2), B=(B.root.location.x, 0, B.root.location.z + .7))
def s04b():
    env = sea('#a6e4ff', '#2f7fe0', '#1a2a80', seed=5, mote='#fff2c9', glow=('#fff3d0', .5, .58, .3, .7)); A = Archaeon('A', dna=False, n_arm=10, arm_len=1.4, seed=2, size=(1.12, 1., 1.25)); B = Bacterium('B', hairs=14)
    sp = Motes('sp', 60, emitm('spm', hexc('#ffd76a'), 4., 1.), ((-1.6, -1.6, -2), (1.6, 1., 2)), r=(.012, .035), seed=9, vel=(0, 0, .5)); C = Cam(60, .3)
    r1, r2, l2 = A.arm_at(-30), A.arm_at(20), A.arm_at(-80); gl = light('POINT', (0, -1.4, -.4), 0, hexc('#ffb347'), .5)
    def u(t):
        env(t); hug = bump(t, 52.4, 53.2, 54.2, 54.9); en = ss(t, 53.2, 54.35); inn = ss(t, 53.9, 54.5); happy = ss(t, 54.6, 55.3)
        A.pose((0, 0, .30 + .07 * math.sin(1.8 * t)), (0, .04 * math.sin(1.5 * t), 0), 1.05); setv(A.mat, 'dense', lerp(1., .62, inn))
        bx = keys(t, (52.2, 1.2), (53.2, .72), (54.35, .06)); by = keys(t, (52.2, -.9), (53.2, -1.45), (54.0, -1.0), (54.4, -.35)); bz = keys(t, (52.2, -1.55), (53.2, -1.25), (54.35, -.86))
        tight = math.sin(clamp((t - 53.7) / .7) * math.pi); wx, wz = bx / 1.05, bz / 1.05
        rc = {r1: ([(1.2, -.6, -.6), (wx + .75, by - .2, wz - .35), (wx + .35, by - .45, wz - .58), (wx - .15, by - .5, wz - .54)], hug), r2: ([(1.25, -.5, .1), (wx + .85, by - .1, wz + .35), (wx + .55, by - .35, wz + .54), (wx + .05, by - .38, wz + .50)], hug), l2: ([(-.2, -.9, -1.1), (wx - .5, by + .1, wz - .6), (wx - .3, by - .3, wz - .60), (wx + .1, by - .4, wz - .62)], hug)}
        A.update(t, look=(lerp(.55, 0, ss(t, 54.4, 55.)), lerp(-.5, 0, ss(t, 55.2, 55.6))), open=.35 * tight + .3 * happy, smile=lerp(.5, 1., happy), face=(0, .75), reach=rc, sq=.10 * tight - .05 * happy, bulge=[((.35, -.75, -.75), .30 * tight, .55), ((0, -.95, -.55), .16 * inn, .6)], close=None if t < 54.9 else max(blink(t, 2), bump(t, 54.9, 55.05, 55.25, 55.4)))
        s = lerp(.78, .56, en); B.pose((bx, by, bz + .32), (0, .1 * math.sin(2.2 * t), 0), s)
        B.update(t, look=(lerp(-.6, 0, inn), lerp(.6, .1, inn)), open=.45, smile=1., spin=lerp(9, 2, inn)); setv(B.mat, 'glow', .15 + .28 * inn * (.7 + .3 * math.sin(5 * t)))
        gl.data.energy = 25 * inn; sp.update(t, grow=inn); C.set((0, -lerp(10.4, 8.6, ss(t, 53., 55.5)), .15), (0, 0, lerp(-.25, -.15, ss(t, 53, 55.5))), t=t)
    return u, lambda t: dict(A=(0, 0, 1.7), B=tuple(B.root.location))

# ---------- 5. ГИПОТЕЗЫ ----------
def s05q():
    env = sea('#b9a7ff', '#5b4bd6', '#23166b', seed=6, mote='#ffffff', glow=('#f0e6ff', .5, .6, .3, .6)); A = Archaeon('A', dna=False, n_arm=10, arm_len=1.3, seed=2, size=(1.12, 1., 1.25)); B = Bacterium('B', hairs=0, flag=False); C = Cam(60, .3)
    rr, ll = A.arm_at(30), A.arm_at(150); SHR = lambda s: [(s * 1.3, -.3, .1), (s * 1.7, -.5, .35), (s * 1.85, -.7, .8), (s * 2.2, -.8, .95)]
    def u(t):
        env(t); A.pose((0, 0, .25 + .06 * math.sin(2 * t)), (0, .10 * math.sin(2.4 * t), 0), 1.05); setv(A.mat, 'dense', .55); sh = bump(t, 57.0, 57.4, 58.5, 58.9)
        A.update(t, look=(0, lerp(-.9, .1, ss(t, 57.6, 57.9))), face=(0, .75), open=.35 * bump(t, 57.2, 57.4, 57.8, 58), smile=-.25, bulge=[((0, -.95, -.55), .16, .6)], reach={rr: (SHR(1), sh), ll: (SHR(-1), sh)})
        B.pose((.05, -.35, -.50 + .03 * math.sin(3 * t)), (0, .1 * math.sin(2 * t), 0), .60); B.update(t, look=(.8 * math.sin(3 * t), .3), open=.3); setv(B.mat, 'glow', .6); C.set((0, -9.4, .15), (0, 0, -.2), t=t)
    return u
def s05a():
    env = sea('#ffb199', '#d8455a', '#4a0f3c', seed=7, mote='#ffd9c9', glow=('#ffe1c9', .5, .6, .3, .6)); A = Archaeon('A', dna=False, n_arm=8, arm_len=1.0, seed=2); B = Bacterium('B', hairs=14, glow=.2)
    O = Mols('o2', 12, hexc('#ff2a2a'), r=.13, bubcol=(1, .75, .7, 1)); C = Cam(60, .28); r = random.Random(3); sd = [(r.uniform(-1, 1), r.uniform(0, 1)) for _ in range(12)]
    m, n = new_mat('sh'); lw = n.node('ShaderNodeLayerWeight', {'Blend': .3}).outputs['Facing']; e = n.node('ShaderNodeEmission', {'Color': hexc('#ffd257'), 'Strength': 2.2}); tr = n.node('ShaderNodeBsdfTransparent')
    finish(m, n, n.shmix(n.math('MULTIPLY', n.math('POWER', lw, 3.), n.val(.9, 'k'), cl=True), tr.outputs[0], e.outputs[0])); S = ball('shield', 1.75, m, None, (0, 0, 0), 5)
    def u(t):
        env(t); saved = ss(t, 60.9, 61.4)
        A.pose((-.15 + .03 * math.sin(43 * t) * (1 - saved), .7, .55 + .05 * math.sin(2 * t) * saved), (0, 0, 0), .86)
        A.update(t, look=(lerp(.5 * math.sin(5 * t), .2, saved), lerp(.5, -.4, saved)), open=lerp(.5, .3, saved), smile=lerp(-.7, .8, saved), brow=-.3 * (1 - saved), pupil=lerp(.65, 1.05, saved), arm_k=.8, sq=-.06)
        bx = .55 * math.sin(2.6 * (t - 59)); eat = 0
        B.pose((bx, -1.2, -1.0 + .25 * math.sin(3.4 * t)), (0, .25 * math.cos(2.6 * (t - 59)), 0), .84); mo = B.root.matrix_basis @ Vector((.30, -.62, -.2))
        for i, (x, y) in enumerate(sd):
            T0 = 59.4 + i * .27; k = clamp((t - T0) / .9); side = -1 if i % 2 else 1; st = Vector((side * (2.4 + .4 * y), -1.0, 1.6 * x - .4)); p = st.lerp(mo, k ** 1.6) + Vector((0, 0, .3 * math.sin(k * math.pi)))
            O.set(i, p, (0 if t < T0 - .5 else ss(t, T0 - .5, T0)) * (1 - ss(k, .86, 1.)), t + i); eat = max(eat, bump(k, .55, .85, .95, 1.001) if k < 1 else 0)
        B.update(t, look=(.4 * math.sin(2.6 * t), .2), open=.35 + .65 * eat, smile=.9, brow=.25, squint=.15, sq=.15 * eat); setv(B.mat, 'glow', .2 + .5 * saved)
        S.location = (-.15, .6, .5); S.scale = (pop(t, 60.75, .6) + 1e-4,) * 3; setv(m, 'k', .75 + .25 * math.sin(8 * t)); C.set((0, -10.4, 0), (0, 0, -.55), t=t)
    return u, lambda t: dict(B=tuple(B.root.location))
def lathe(name, prof, mat, parent=None, n=56):
    a = np.arange(n) / n * TAU; V = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, z)], 1) for r, z in prof]); m = len(prof)
    return mesh_obj(name, V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)], mat, parent)
def toque(parent):
    """поварской колпак"""
    h = empty('toque', parent); w = solid('tqw', hexc('#ffffff'), rough=.6, sss=.25, emit=.16, coat=0.); lathe('tqb', [(.001, .0), (.24, .0), (.262, .02), (.272, .20), (.262, .225), (.001, .225)], w, h)
    ball('tqc', .25, w, h, (0, 0, .40), 4, (1, 1, .82))
    for i in range(7): a = i / 7 * TAU + .3; ball(f'tqp{i}', .155, w, h, (.20 * math.cos(a), .20 * math.sin(a), .37 + .02 * math.sin(3 * a)), 4)
    return h
def s05b():
    env = sea('#b6ffd9', '#1fae8e', '#07485a', seed=8, mote='#eafff3', glow=('#f4ffe0', .5, .6, .3, .6)); A = Archaeon('A', dna=False, n_arm=9, arm_len=1.0, seed=2); B = Bacterium('B', hairs=10); C = Cam(60, .28)
    N = 4; H = Mols('h2', N, hexc('#dff1ff'), r=.100, bubble=False, emit=.16); hat = toque(B.root); hat.location = (.27, .02, .43); arm = A.arm_at(-52); hnd = [Tube(f'ch{i}', 24, 10, B.hairs[0][0].o.data.materials[0]) for i in (0, 1)]; hb = [ball(f'chb{i}', .062, B.hairs[0][0].o.data.materials[0], sub=3) for i in (0, 1)]
    steel = solid('pan', hexc('#34405f'), rough=.28, metal=.55, emit=.05, coat=.6); pan = empty('panr'); lathe('panb', [(.001, .0), (.30, .0), (.345, .03), (.385, .13), (.405, .135), (.40, .12), (.36, .01), (.31, -.03), (.001, -.03)], steel, pan); HT = Tube('panh', 12, 12, solid('panhm', hexc('#8a4b2a'), rough=.4, coat=.6), pan); q = np.linspace(0, 1, 12); HT.set(np.stack([-.39 - .50 * q, 0 * q, .10 + .03 * q], 1), .036 + .012 * q)
    plate = empty('plr'); lathe('plb', [(.001, .0), (.24, .0), (.28, .015), (.40, .07), (.415, .066), (.29, -.02), (.20, -.035), (.001, -.035)], solid('plm', hexc('#2f56c4'), rough=.18, emit=.10, coat=1.), plate); lathe('plg', [(.392, .068), (.404, .080), (.420, .074), (.415, .060)], solid('plgm', hexc('#ffd257'), rough=.2, emit=.25, metal=.3), plate)
    lf = solid('leaf', hexc('#5fe07a'), rough=.4, emit=.2); LF = [ball(f'lf{i}', 1, lf, plate, (.25 + .05 * i, -.10 + .10 * i, .05), 3, (.085, .035, .018)) for i in (0, 1)]; [setattr(l, 'rotation_euler', (0, -.25, .5 + 1.1 * i)) for i, l in enumerate(LF)]
    bm = bubblem('stm', (.85, 1, .95, 1)); rs = random.Random(3); ST = [(ball(f'st{i}', rs.uniform(.025, .055), bm, None, sub=3), rs.uniform(-.24, .24), rs.random(), rs.uniform(.7, 1.1)) for i in range(9)]
    ps = [(-.20, .02, .10), (.20, .04, .10), (.0, .20, .10), (.0, -.18, .10)]; pl = [(-.17, -.06, .10), (.17, -.07, .10), (.0, .15, .10), (.0, .0, .27)]; order = [3, 1, 0, 2]; TS = (62.72, 63.42, 63.98); SV = 64.52
    def u(t):
        env(t); serve = ss(t, SV - .12, SV + .12); toss = max(bump(t, a, a + .10, a + .12, a + .34) for a in (*TS, SV)); done = ss(t, 64.95, 65.2); eat = 0.
        A.pose((.50, 0, .60 + .05 * math.sin(2 * t)), (0, .07 * math.sin(2 * t) - .05, -.10), .80); B.pose((-.74, -.55, -.80 + .05 * math.sin(2.6 * t) + .04 * toss), (0, .05 * math.sin(3 * t) - .10 * toss, 0), .86)
        hat.rotation_euler = (.0, .10 + .05 * math.sin(5 * t) + .10 * toss, 0); hat.scale = (1 - .05 * toss, 1 - .05 * toss, 1 + .10 * toss)
        pan.location = (.40, -1.25, -1.24 + .13 * toss + .02 * math.sin(3 * t)); pan.rotation_euler = Euler((.50, -.20 * toss + .16 * serve * toss, 0)); plate.location = (.80, -1.30, -.42 + .03 * math.sin(2 * t + .6) - .06 * bump(t, SV + .42, SV + .50, SV + .55, SV + .8)); plate.rotation_euler = Euler((.50, .04 * math.sin(2 * t), 0)); Pm, Lm = pan.matrix_basis, plate.matrix_basis; mo = A.root.matrix_basis @ Vector((.05, -1.05, -.28))
        for i in range(N):
            a = Pm @ Vector(ps[i]); b = Lm @ Vector(pl[i]); hop = 0.; rot = (.35, -.4, .1, .25)[i] + .12 * math.sin(3 * t + i)
            for T0 in TS: k = clamp((t - T0 - .05 - .025 * i) / .50); hop = max(hop, 4 * k * (1 - k)); rot += TAU * k * (1 if i % 2 else -1)
            p = a + Vector((ps[i][0] * .75 * hop, 0, (.46 + .16 * math.sin(i * 2.1 + .6)) * hop)); k = clamp((t - SV - .06 * i) / .46)
            if k > 0: p = a.lerp(b, k) + Vector((0, -.10 * math.sin(k * math.pi), .62 * 4 * k * (1 - k))); rot += TAU * k
            e = clamp((t - 65.20 - .285 * order.index(i)) / .40)
            if e > 0: e_ = e * e * (3 - 2 * e); p = b.lerp(mo, e_) + Vector((.05 * math.sin(e * math.pi), -.30 * math.sin(e * math.pi), .10 * math.sin(e * math.pi)))
            H.set(i, p, pop(t, 62.4 + .03 * i, .3) * (1 - ss(e, .82, 1.)), rot); eat = max(eat, bump(e, .25, .65, .88, 1.001) if 0 < e < 1 else 0)
        for i, (o, x, ph, sp) in enumerate(ST): k = (t * sp * .8 + ph) % 1; w = Pm @ Vector((x, 0, .1)); o.location = w + Vector((.06 * math.sin(5 * t + i), .05, .75 * k)); s = math.sin(k * math.pi) * (1 - ss(t, 64.7, 65.1)) + 1e-4; o.scale = (s, s, s)
        inv = A.root.matrix_basis.inverted(); hold = inv @ (Lm @ Vector((.22, .05, -.06))); chew = ss(t, 65.35, 65.6)
        A.update(t, look=(lerp(-.55, .25, ss(t, SV + .15, SV + .5)), -.62), open=lerp(.28, .15, chew) + .95 * eat, smile=.95, sq=.10 * eat + .05 * math.sin(16 * t) * chew * (1 - eat), reach={arm: ([(1.02, -.35, -.72), (hold.x + .22, hold.y + .25, hold.z - .22), tuple(hold)], 1.)}, close=max(blink(t, 2), .85 * bump(t, 65.75, 65.95, 66.9, 67.1)))
        B.update(t, look=(lerp(.35, .55, serve), lerp(-.55, .60, ss(t, SV + .1, SV + .4))), open=.30 + .45 * toss, smile=1., sq=.10 * toss, spin=11.); Bm = B.root.matrix_basis
        gr = Pm @ Vector((-.70, -.02, .13)); s0 = Bm @ Vector((.22, -.34, -.36)); wv = max(done, .55 * toss); up = Bm @ Vector((-.62 + .07 * math.sin(7 * t) * done, -.40, lerp(.52, .86, wv))); s1 = Bm @ Vector((-.40, -.20, .34))
        for T, h, a, b, sag in ((hnd[0], hb[0], s0, gr, -.10), (hnd[1], hb[1], s1, up, .03)): m = a.lerp(b, .5) + Vector((0, -.12, sag)); T.set(spline(np.array([a, m, b]), 24), .036); h.location = b
        C.set((0, -10.6, 0), (0, 0, -.48), t=t)
    return u, lambda t: dict(A=(A.root.location.x, 0, A.root.location.z + 1.1), B=tuple(B.root.location))
def s05c():
    env = sea('#ffe39a', '#f08a24', '#7a2413', seed=9, mote='#fff4d0', glow=('#fff6d8', .5, .62, .3, .6)); A = Archaeon('A', dna=False, n_arm=8, arm_len=1.15, seed=2, size=(1.15, 1., 1.25)); B = Bacterium('B', hairs=10); C = Cam(60, .28)
    rr, ll = A.arm_at(-5), A.arm_at(185); metal = solid('mt', hexc('#e8eef7'), rough=.15, metal=1., emit=.08)
    def rod(nm, par, x, a, b, r, R=8): T = Tube(nm, 10, R, metal, par); T.set(np.stack([np.full(10, x), np.zeros(10), np.linspace(a, b, 10)], 1), r)
    fk = empty('fork'); rod('fh', fk, 0, -.65, .25, .05); T = Tube('fb', 12, 8, metal, fk); T.set(np.stack([np.linspace(-.16, .16, 12), np.zeros(12), np.full(12, .27)], 1), .045)
    for i in range(3): rod(f'ft{i}', fk, -.16 + .16 * i, .27, .68, .036)
    kn = empty('knife'); rod('kh', kn, 0, -.65, .05, .055); ball('kb', 1, metal, kn, (.02, 0, .38), 4, (.10, .03, .36))
    def u(t):
        env(t); op = bump(t, 67.3, 67.8, 68.45, 68.62); inn = ss(t, 68.15, 68.55); gulp = clamp((t - 68.6) / .45); oops = ss(t, 69.05, 69.3); late = t >= 68.62
        A.pose((-.12, 0, .42 + .05 * math.sin(2 * t) - .05 * math.sin(gulp * math.pi)), (0, .05 * math.sin(2.2 * t), 0), .98); setv(A.mat, 'dense', lerp(1., .55, ss(t, 68.7, 69.2)))
        hold = 1 - ss(t, 68.95, 69.2); a = [(1.15, -.5, -.25), (1.38, -.8, -.12), (1.40, -.95, .18), (1.32, -1.0, .40)]; b = [(-x, y, z) for x, y, z in a]
        A.update(t, look=(lerp(.1, 0, oops), lerp(lerp(-.1, -.6, ss(t, 66.6, 67.2)), -.85, oops)), face=(0, .62), open=.30 * oops * (1 + .3 * math.sin(14 * t)) if late else lerp(.25, 1.25, op), mw=lerp(.26, .17, oops) if late else lerp(.26, .56, op), smile=lerp(.9, .1, oops) * (1 - .8 * op),
                 sq=-.14 * op + .22 * math.sin(gulp * math.pi), pupil=lerp(1.1, .62, oops), bulge=[((0, -.95, lerp(-.35, -.62, gulp)), .26 * ss(t, 68.55, 68.7) * (1 + .15 * math.sin(16 * t) * oops), .55)], reach={rr: (a, hold), ll: (b, hold)}, close=0. if t > 67 else None)
        M = A.root.matrix_basis; dr = ss(t, 68.95, 69.8); fall = Vector((0, 0, -4 * dr * dr)); fk.location = M @ Vector((-1.32, -1.08, .55)) + fall; kn.location = M @ Vector((1.32, -1.08, .55)) + fall
        cl = .22 * math.sin(9 * t) * bump(t, 66.5, 66.8, 67.4, 67.8); fk.rotation_euler = (0, .25 + cl + 2 * dr, 0); kn.rotation_euler = (0, -.25 - cl - 2 * dr, 0)
        mo = M @ Vector((0, -1.15, -.18)); p = Vector((keys(t, (66.4, 2.7), (67.4, .9), (68.1, .35)), -2.0, lerp(-1.5, -.55, ss(t, 66.4, 68.1)))).lerp(mo, inn)
        if t > 68.58: p = Vector((mo.x, .1, mo.z)).lerp(M @ Vector((0, -.42, -.60)), gulp)
        s = lerp(lerp(.62, .34, inn), .56, ss(t, 68.6, 69.1)); B.pose(p, (0, .2 * math.sin(4 * t), 0), s)
        B.update(t, look=(-.4 * (1 - oops) + .6 * math.sin(5 * t) * oops, .35), open=.35 + .3 * oops, smile=.9 if t < 67.3 or t > 68.7 else -.2, pupil=lerp(1., .7, op)); setv(B.mat, 'glow', .55 * oops); B.show(not 68.56 < t < 68.66)
        C.set((0, -lerp(10.4, 9.2, ss(t, 68.9, 69.6)), .1), (0, 0, -.2), t=t)
    return u, lambda t: dict(B=tuple(B.root.location))
def s05m():
    world(vlerp(hexc('#7a2a78'), (.55, .5, .6, 1), .6), .55); bd, bm = backdrop('#f77fb4', '#8f2a86', '#2c0c4d', glow=('#ffd9a8', .5, .55, .26, .7)); aqua_lights(fill=(1, .55, .9), rim=(1, .8, .5))
    ves = gummy('ves', hexc('#ff7fb2'), hexc('#a8327f'), hexc('#ffd6ea'), alpha=.45); r = random.Random(2)
    V = [ball(f'v{i}', r.uniform(.2, .6), ves, None, (r.uniform(-3, 3), r.uniform(1.5, 5), r.uniform(-4, 4)), 4) for i in range(16)]; V0 = [tuple(v.location) for v in V]
    B = Bacterium('B', hairs=16, L=1.7, r=.58, eye=.22); M = Bacterium('M', base='#ff7a2a', deep='#c92a2a', rim='#ffd08a', L=2.1, r=.72, eye=.24, flag=False, cristae=True, alpha=.34, glow=.05)
    am = emitm('atp', hexc('#fff07a'), 6.); S = [ball(f's{i}', r.uniform(.03, .07), am, None, sub=3) for i in range(46)]; sd = [(r.uniform(0, TAU), r.uniform(-.7, 1.), r.uniform(0, 1.6), r.uniform(1.8, 3.3)) for _ in S]
    pl = light('POINT', (0, -1.5, 0), 0, hexc('#ffc46b'), .6); C = Cam(60, .24)
    def u(t):
        setv(bm, 'time', t * .2); k = ss(t, 73.0, 74.0); fl = bump(t, 73.2, 73.75, 73.8, 74.35); morph = t > 73.72
        for v, l in zip(V, V0): v.location = (l[0] + .2 * math.sin(.7 * t + l[2]), l[1], l[2] + .2 * math.cos(.6 * t + l[0]))
        B.show(not morph); M.show(morph); z = .30 + .07 * math.sin(2 * t); tw = TAU * ss(t, 72.95, 74.35)
        if not morph: B.pose((0, 0, z), (0, .08 * math.sin(2 * t), tw), 1 + .12 * k); B.update(t, look=(0, .1), open=.35, smile=.8, spin=lerp(9, 24, k)); setv(B.mat, 'glow', .1 + 2.2 * fl)
        else:
            pw = ss(t, 74.8, 75.3); M.pose((0, 0, z), (0, .06 * math.sin(2 * t), tw - TAU), pop(t, 73.6, .8, 1.2) * .2 + .85)
            M.update(t, look=(0, .05), open=.45 + .35 * pw, smile=1., cris=ss(t, 73.7, 74.8), mw=.22, close=1. if 75.55 < t < 75.8 else None, sq=.06 * math.sin(10 * t) * pw); setv(M.mat, 'glow', .03 + 2.2 * fl + .12 * pw * (.6 + .4 * math.sin(12 * t)))
        for o, (a, zz, dt, sp) in zip(S, sd):
            x = ((t - 74.3 - dt) % 1.6) / 1.6 if t > 74.3 + dt else 0; R = .8 + sp * x; o.location = (R * math.cos(a), -.4 + zz, z + R * math.sin(a)); s = math.sin(x * math.pi) ** .6 if x > 0 else 1e-4; o.scale = (s, s, s)
        pl.data.energy = 60 + 900 * fl + 120 * ss(t, 74.6, 75.2); C.set((0, -lerp(8.8, 7.8, ss(t, 71.7, 76.5)), .1), (0, 0, -.12), t=t, shake=.03 * fl)
    return u, lambda t: dict(M=(0, 0, .3))
SHOTS = dict(s01=(0, 6.75, s01), s04a=(44.2, 52.35, s04a), s04b=(52.2, 56.85, s04b), s05q=(56.65, 59.0, s05q), s05a=(58.85, 62.75, s05a), s05b=(62.55, 66.55, s05b), s05c=(66.35, 70.2, s05c), s05m=(71.5, 76.75, s05m))
