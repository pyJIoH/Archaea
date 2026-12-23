from lib import *

def shade(h, k, sat=.80):
    c = hexc(h); return mute(c, sat, k)
def _hx(c): return '#' + ''.join('%02x' % round(255 * min(1, max(0, (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)))) for x in c[:3])
def sea(top='#6fe3df', mid='#1390b0', bot='#083a66', glow=('#e8fff2', .5, .66, .28, .6), rays=.45, n=130, mote='#dffcff', seed=0, k=1., w=.6, cells=5):
    top, mid, bot = _hx(shade(top, .24, 1.25)), _hx(shade(mid, .30, 1.15)), _hx(shade(bot, .26, 1.1)); glow = (_hx(shade(glow[0], .45, 1.1)), glow[1], glow[2], glow[3] * 1.35, glow[4] * .50)
    world(vlerp(hexc(mid), (.30, .36, .46, 1), .5), w * .62); bd, bm = backdrop(top, mid, bot, glow=glow, rays=rays * .55); aqua_lights(k=k)
    M = Motes('motes', n, emitm('motem', hexc(mote), .8, .40), ((-4, -5, -5), (4, 7, 5)), seed=seed)
    # клетки не в фокусе — глубина кадра
    r = random.Random(seed + 50); bg = gummy('bgcell', hexc(mid), hexc(mid), hexc(top), alpha=.16, glow=.03); L = [(ball(f'bgc{i}', 1, bg, None, (r.choice([-1, 1]) * r.uniform(.6, 3.2), r.uniform(5.5, 8.), r.uniform(-4, 4)), 4, (r.uniform(.6, 1.3), r.uniform(.4, .8), r.uniform(.5, 1.0))), r.random() * 6) for i in range(cells)]; L0 = [tuple(o.location) for o, _ in L]
    def u(t):
        M.update(t); setv(bm, 'time', t * .12)
        for (o, ph), l in zip(L, L0): o.location = (l[0] + .15 * math.sin(.3 * t + ph), l[1], l[2] + .12 * math.cos(.25 * t + ph)); o.rotation_euler = (0, .1 * t + ph, 0)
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
        eat = 0.; m = B.root.matrix_basis @ Vector((.08, -.12, 0))      # вдох пузырьков кислорода 50.8–52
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
    finish(m, n, n.shmix(n.math('MULTIPLY', n.math('POWER', lw, 5.), n.val(.62, 'k'), cl=True), tr.outputs[0], e.outputs[0])); S = ball('shield', 1.75, m, None, (0, 0, 0), 5)
    def u(t):
        env(t); saved = ss(t, 60.9, 61.4)
        A.pose((-.15 + .03 * math.sin(43 * t) * (1 - saved), .7, .55 + .05 * math.sin(2 * t) * saved), (0, 0, 0), .86)
        A.update(t, look=(lerp(.5 * math.sin(5 * t), .2, saved), lerp(.5, -.4, saved)), open=lerp(.5, .3, saved), smile=lerp(-.7, .8, saved), brow=-.3 * (1 - saved), pupil=lerp(.65, 1.05, saved), arm_k=.8, sq=-.06)
        bx = .55 * math.sin(2.6 * (t - 59)); eat = 0
        B.pose((bx, -1.2, -1.0 + .25 * math.sin(3.4 * t)), (0, .25 * math.cos(2.6 * (t - 59)), 0), .84); mo = B.root.matrix_basis @ Vector((.08, -.12, 0))
        for i, (x, y) in enumerate(sd):
            T0 = 59.4 + i * .27; k = clamp((t - T0) / .9); side = -1 if i % 2 else 1; st = Vector((side * (2.4 + .4 * y), -1.0, 1.6 * x - .4)); p = st.lerp(mo, k ** 1.6) + Vector((0, 0, .3 * math.sin(k * math.pi)))
            O.set(i, p, (0 if t < T0 - .5 else ss(t, T0 - .5, T0)) * (1 - ss(k, .86, 1.)), t + i); eat = max(eat, bump(k, .55, .85, .95, 1.001) if k < 1 else 0)
        B.update(t, look=(.4 * math.sin(2.6 * t), .2), open=.35 + .65 * eat, smile=.9, brow=.25, squint=.15, sq=.15 * eat); setv(B.mat, 'glow', .2 + .5 * saved)
        S.location = (-.15, .6, .5); S.scale = (pop(t, 60.75, .6) + 1e-4,) * 3; setv(m, 'k', .75 + .25 * math.sin(8 * t)); C.set((0, -10.4, 0), (0, 0, -.55), t=t)
    return u, lambda t: dict(B=tuple(B.root.location))
def s05b():
    env = sea('#b6ffd9', '#1fae8e', '#07485a', seed=8, mote='#eafff3', glow=('#f4ffe0', .5, .6, .3, .6)); A = Archaeon('A', dna=False, n_arm=9, arm_len=1.0, seed=2); B = Bacterium('B', hairs=14); H = Mols('h2', 9, hexc('#f4fbff'), r=.095, bubcol=(.8, 1, .9, 1), emit=.6); C = Cam(60, .28)
    rr = A.arm_at(-20)
    def u(t):
        env(t); near = ss(t, 64.9, 66.3); eat = 0
        A.pose((lerp(-.72, -.45, near), 0, .62 + .06 * math.sin(2 * t)), (0, .08 * math.sin(2 * t) + .08 * near, .12), .88); B.pose((lerp(.86, .55, near), -.8, lerp(-1.15, -.85, near) + .06 * math.sin(2.6 * t)), (0, .15 + .06 * math.sin(3 * t), 0), .84)
        mo = A.root.matrix_basis @ Vector((.25, -.35, -.2)); src = B.root.matrix_basis @ Vector((-.55, -.35, .45))
        for i in range(9):
            T0 = 63.7 + i * .28; k = clamp((t - T0) / 1.0); q = math.sin(k * math.pi); p = src.lerp(mo, k) + Vector((.10 * q, -.45 * q, .05 * q))
            H.set(i, p, pop(t, T0, .35) * (1 - ss(k, .85, 1.)), t * 1.4 + i); eat = max(eat, bump(k, .5, .8, .9, 1.001) if k < 1 else 0)
        A.update(t, look=(.55, -.55), open=.2 + .8 * eat, smile=.95, sq=.10 * eat, reach={rr: ([(1.0, -.5, -.3), (1.35, -.8, -.7), (1.6, -1.0, -1.15), (1.9, -1.1, -1.35)], near)}, close=max(blink(t, 2), .85 * bump(t, 65.4, 65.6, 66.2, 66.4)))
        puff = math.sin(clamp(((t - 63.7) % .28) / .28) * math.pi) if 63.7 < t < 66.2 else 0
        B.update(t, look=(-.6, .6), open=.4, smile=.95, sq=.14 * puff); C.set((0, -10.6, 0), (0, 0, -.48), t=t)
    return u, lambda t: dict(A=(A.root.location.x, 0, A.root.location.z + 1.1), B=tuple(B.root.location))
def s05c():
    """«неудачный обед» = фагоцитоз: мембрана обхватывает бактерию, ферменты её не берут"""
    env = sea('#ffe39a', '#f08a24', '#7a2413', seed=9, mote='#fff4d0', glow=('#fff6d8', .5, .62, .3, .6)); A = Archaeon('A', n_arm=11, arm_len=1.15, seed=2, size=(1.15, 1., 1.25)); B = Bacterium('B', hairs=10); C = Cam(60, .28)
    vm = gummy('vac', hexc('#ffe0a8'), hexc('#b5651d'), hexc('#fff2d0'), alpha=.20, spots=0); VC = ball('vac', 1, vm, None, sub=5); g = np.random.default_rng(5); n = 70; d = g.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; EN = Specks('enz', d, g.uniform(.016, .030, n), solid('enzm', hexc('#a8f08a'), emit=.9)); a4 = [A.arm_at(x) for x in (15, -25, -70, -115)]
    def u(t):
        env(t); op = ss(t, 67.0, 67.75); cup = bump(t, 66.9, 67.8, 68.25, 68.75); inn = ss(t, 68.05, 68.7); att = bump(t, 68.95, 69.25, 69.7, 70.1); safe = ss(t, 69.3, 69.7)
        A.pose((-.12, 0, .42 + .05 * math.sin(1.6 * t)), (0, .04 * math.sin(1.6 * t), 0), .98); setv(A.mat, 'dense', lerp(1., .72, ss(t, 68.5, 69.1))); M = A.root.matrix_basis; c = Vector((.62, -.92, -.52))
        A.update(t, sq=.05 * math.sin(3 * t) * cup, bulge=[((.60, -.70, -.48), .52 * cup, .80), ((.62, -.80, -.50), -.62 * cup, .40), ((.2, -.95, -.45), .10 * ss(t, 68.6, 68.9), .6)],
                 reach={a4[0]: ([(1.2, -.6, .10), (c.x + .45, c.y - .25, c.z + .55), (c.x + .15, c.y - .55, c.z + .42), (c.x - .15, c.y - .62, c.z + .20)], cup), a4[1]: ([(1.35, -.5, -.45), (c.x + .75, c.y - .25, c.z + .02), (c.x + .55, c.y - .55, c.z - .02), (c.x + .15, c.y - .70, c.z - .02)], cup), a4[2]: ([(.7, -.6, -1.25), (c.x + .30, c.y - .20, c.z - .62), (c.x + .15, c.y - .52, c.z - .45), (c.x - .05, c.y - .64, c.z - .20)], cup), a4[3]: ([(-.2, -.6, -1.25), (c.x - .45, c.y - .10, c.z - .55), (c.x - .35, c.y - .50, c.z - .32), (c.x - .20, c.y - .64, c.z - .08)], cup)})
        out = Vector((keys(t, (66.3, 3.0), (67.3, 1.05), (68.0, .72)), keys(t, (66.3, -1.6), (67.4, -1.35), (68.0, -1.12)), keys(t, (66.3, -1.35), (67.4, -.42), (68.0, -.36)))); into = M @ Vector((.16, -.30, -.28)); p = out.lerp(into, inn) + Vector((.012 * math.sin(31 * t), 0, .012 * math.cos(37 * t))) * att
        B.pose(p, (0, .18 * math.sin(2.4 * t) * (1 - .6 * inn), 0), lerp(.60, .52, inn)); B.update(t, spin=lerp(9, 3, inn)); setv(B.mat, 'glow', .10 * inn + .40 * safe * (.75 + .25 * math.sin(6 * t)))
        va = pop(t, 68.45, .5, 1.1) * (1 - ss(t, 69.75, 70.2)); VC.location = p; VC.scale = (.60 * va + 1e-3, .46 * va + 1e-3, .46 * va + 1e-3); R = lerp(1.15, .56, ss(t, 68.85, 69.25)) + .10 * abs(math.sin(7 * t)) * att; k = ss(t, 68.75, 69.0) * (1 - ss(t, 69.6, 70.0)); a = 1.5 * t; Q = d.copy(); Q[:, 0], Q[:, 2] = d[:, 0] * math.cos(a) - d[:, 2] * math.sin(a), d[:, 0] * math.sin(a) + d[:, 2] * math.cos(a); EN.set(Q * np.array([1.05, .8, .85]) * R + np.array(p), k + 1e-3)
        C.set((0, -lerp(10.2, 8.8, ss(t, 68.6, 69.7)), .1), (0, 0, -.2), t=t)
    return u, lambda t: dict(B=tuple(B.root.location))
def s05m():
    world(vlerp(hexc('#7a2a78'), (.40, .36, .46, 1), .6), .34); bd, bm = backdrop('#5a2348', '#3d1140', '#14061f', glow=('#c98a5a', .5, .55, .34, .55)); aqua_lights(fill=(1, .55, .9), rim=(1, .8, .5))
    ves = gummy('ves', hexc('#a85a80'), hexc('#4a1c44'), hexc('#d8a8c0'), alpha=.26); r = random.Random(2)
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
