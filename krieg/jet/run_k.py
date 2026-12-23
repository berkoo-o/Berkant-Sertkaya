# FPS=50 (Vorgabe 30) run.py <Szene> still <breite> <spp> <ordner> t1 t2 …   |   run.py <Szene> anim <breite> <spp> <ordner> f0 f1 [schritt]
import sys, importlib, os, time; FPS = int(os.environ.get('FPS', 30)); sys.path.insert(0, '.'); from kzlib import *
sc = importlib.import_module(sys.argv[1]); mode, w, spp, out = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True); t0 = time.time()
pose = sc.build(w, round(w * 16 / 9), spp); S = bpy.context.scene; c = S.cycles; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'HIGH'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.adaptive_threshold = .02

if os.environ.get('FAEDEN'): S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ['FAEDEN'])
if os.environ.get('SCHNELL'): c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_threshold = .06; c.max_bounces = min(c.max_bounces, 5)
print('Aufbau', round(time.time() - t0, 1), 's', len(bpy.data.objects), 'Objekte', flush=True)
def bake(f0, f1):
    """Lagen als lineare Schlüsselbilder; pose.mov = Objekte (Ort, Drehung, Größe), pose.vals = [(Datenblock, Pfad)] mit Zahlen"""
    F = list(range(f0 - 1, f1 + 2)); N = len(F); M = pose.mov; A = [[[], [], []] for _ in M]; V = [[] for _ in pose.vals]
    for f in F:
        pose(f / FPS)
        for i, o in enumerate(M):
            Q = o.rotation_mode == 'QUATERNION'; r = list(o.rotation_quaternion) if Q else list(o.rotation_euler.to_quaternion())
            if A[i][1] and sum(a * b for a, b in zip(r, A[i][1][-1][0])) < 0: r = [-q for q in r]
            A[i][0].append(list(o.location)); A[i][1].append((r, list(o.rotation_euler), Q)); A[i][2].append(list(o.scale))
        for j, (d, p) in enumerate(pose.vals): v = d.path_resolve(p); V[j].append(list(v) if hasattr(v, '__len__') else [v])
    def put(id_, path, arr, single=False):
        arr = np.array(arr, float)
        for q in range(arr.shape[1]):
            if np.ptp(arr[:, q]) < 1e-7: continue
            if id_.animation_data is None: id_.animation_data_create()
            if id_.animation_data.action is None: id_.animation_data.action = bpy.data.actions.new(id_.name)
            fc = id_.animation_data.action.fcurve_ensure_for_datablock(id_, path, index=0 if single else q); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([F, arr[:, q]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', np.ones(N, int)); fc.update()
    for i, o in enumerate(M):
        put(o, 'location', A[i][0]); put(o, 'scale', A[i][2])
        if any(x[2] for x in A[i][1]): o.rotation_mode = 'QUATERNION'; put(o, 'rotation_quaternion', [x[0] for x in A[i][1]])   # auch wenn die Drehart erst unterwegs wechselt (Rauchkarten)
        else: put(o, 'rotation_euler', [x[1] for x in A[i][1]])
    for j, (d, p) in enumerate(pose.vals): put(d.id_data, d.path_from_id(p) if d.id_data != d else p, V[j], len(V[j][0]) == 1)
if mode == 'still':
    for t in sys.argv[6:]: pose(float(t)); bpy.context.view_layer.update(); print('T', t, round(render(f'{out}/t{float(t):05.2f}.png'), 1), flush=True)
else:
    a, b = int(sys.argv[6]), int(sys.argv[7]); st = int(sys.argv[8]) if len(sys.argv) > 8 else 1; todo = [f for f in range(a, b, st) if not (os.path.exists(os.path.join(out, f'f{f:04d}.png')) and os.path.getsize(os.path.join(out, f'f{f:04d}.png')) > 5000)]
    if todo:
        bake(todo[0], todo[-1]); S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5
        KA = __import__('json').load(open(os.environ['KASTEN'])) if os.environ.get('KASTEN') else {}      # Ausschnitt je Bild [x0, y0, x1, y1] als Anteile, oben links = 0
        for f in todo:
            k_ = KA.get(str(f)); S.render.use_border = bool(k_); S.render.use_crop_to_border = False
            if k_: S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = k_[0], k_[2], 1 - k_[3], 1 - k_[1]
            S.cycles.seed = f % 97 + 1; S.frame_set(f); print('F', f, round(render(os.path.join(out, f'f{f:04d}.png')), 1), flush=True)
