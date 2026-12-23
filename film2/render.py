# Blender -b --factory-startup -P render.py -- <shot> still <pct> <samples> <outdir> t1 t2 ...
#                                              <shot> anim  <pct> <samples> <outdir> [step] [part/parts]
import sys, os, time, json, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
from bpy_extras.object_utils import world_to_camera_view
import importlib
a = sys.argv[sys.argv.index('--') + 1:]; shot, mode, pct, smp, out = a[0], a[1], int(a[2]), int(a[3]), a[4]; rest = a[5:]
SH = {}
for m in ('shots1', 'shots2', 'shots3'):
    if os.path.exists(f'{HERE}/{m}.py'): SH.update(importlib.import_module(m).SHOTS)
t0, t1, build = SH[shot]
os.makedirs(out, exist_ok=True); random.seed(7); np.random.seed(7)
try:
    reset(); render_setup(pct, smp); r = build(); upd_fn, anch = r if isinstance(r, tuple) else (r, None)
    sc = bpy.context.scene
    def anchors(t):
        if not anch: return {}
        o = {}
        for k, p in anch(t).items():
            v = world_to_camera_view(sc, sc.camera, Vector(p)); o[k] = [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1)]
        return o
    MB = {'s02a': (9, .8)}.get(shot)  # размытие в движении: (подкадров, доля кадра)
    if MB: sc.cycles.samples = max(10, smp // 3)
    def pose(t): upd_fn(t); bpy.context.view_layer.update(); autofocus()
    def shoot(t, path):
        if not MB: pose(t); sc.render.filepath = path; bpy.ops.render.render(write_still=True); return
        n, sh = MB; acc = None
        for i in range(n):
            pose(t + ((i + .5) / n - .5) * sh / 30); q = path + f'.s{i}.jpg'; sc.render.filepath = q; bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(q); w, h = im.size; b = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(b); bpy.data.images.remove(im); os.remove(q); acc = b ** 2.2 if acc is None else acc + b ** 2.2
        im = bpy.data.images.new('mb', w, h); im.pixels.foreach_set((acc / n) ** (1 / 2.2)); im.filepath_raw = path; im.file_format = 'JPEG'; im.save(quality=95); bpy.data.images.remove(im); pose(t)
    if mode == 'still':
        for t in map(float, rest):
            T1 = T = time.time(); shoot(t, f'{out}/{shot}_{t:07.2f}.jpg'); print('TIME', shot, t, 'py %.2f' % (T1 - T), 'render %.2f' % (time.time() - T1), anchors(t), flush=True)
    else:
        step = int(rest[0]) if rest else 1; part, parts = map(int, rest[1].split('/')) if len(rest) > 1 else (0, 1)
        fr = [f for f in range(round(t0 * 30), round(t1 * 30)) if f % step == 0]; fr = [f for i, f in enumerate(fr) if i % parts == part]
        d = f'{out}/{shot}'; os.makedirs(d, exist_ok=True); A = {}; T = time.time()
        for f in fr:
            pose(f / 30); A[f] = anchors(f / 30); p = f'{d}/{f:05d}.jpg'
            if os.path.exists(p) and os.path.getsize(p) > 5000: continue
            shoot(f / 30, f'{d}/tmp_{part}.jpg'); os.replace(f'{d}/tmp_{part}.jpg', p)
        json.dump(A, open(f'{d}/anchors_{part}.json', 'w')); print('DONE', shot, len(fr), 'frames', round(time.time() - T), 's', flush=True)
except Exception:
    print('FAILED', shot); traceback.print_exc(); sys.stdout.flush(); sys.stderr.flush(); os._exit(1)
