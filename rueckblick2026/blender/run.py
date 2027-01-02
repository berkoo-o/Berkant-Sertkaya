# FPS=25 (Vorgabe) MINIS=platz (nur Platzhalter, schnell) run.py <Szene> still <breite> <spp> <ordner> t1 t2 …   |   run.py <Szene> anim <breite> <spp> <ordner> f0 f1 [schritt]
import sys, importlib, os, time; FPS = int(os.environ.get('FPS', 25)); sys.path.insert(0, '.'); from rb import *
sc = importlib.import_module(sys.argv[1]); mode, w, spp, out = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True); P_ = platz(); t0 = time.time()
pose = sc.build(w, round(w * 16 / 9), spp); S = bpy.context.scene; c = S.cycles; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.adaptive_threshold = .02
if not os.environ.get('FUNCTION_GPU'): c.denoising_prefilter = 'FAST'; S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('KERNE', 2))
if os.environ.get('FUNCTION_OIDN_GPU'): c.denoising_use_gpu = True                                    # auf dem Mietrechner rechnet auch der Rauschfilter auf der Karte, sonst bremst der Prozessor
if os.environ.get('FUNCTION_GPU') and os.environ.get('FAEDEN'): S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ['FAEDEN'])
print('Flächen', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'Lampen', sum(o.type == 'LIGHT' for o in bpy.data.objects))
print('Aufbau', round(time.time() - t0, 1), 's', len(bpy.data.objects), 'Objekte', flush=True)
def bake(f0, f1):
    """Lagen als lineare Schlüsselbilder; pose.mov = Objekte (Ort, Drehung, Größe), pose.vals = [(Datenblock, Pfad)] mit Zahlen"""
    F = list(range(f0 - 1, f1 + 2)); N = len(F); M = pose.mov; A = [[[], [], []] for _ in M]; V = [[] for _ in pose.vals]
    for f in F:
        pose(f / FPS)
        for i, o in enumerate(M):
            r = list(o.rotation_quaternion) if o.rotation_mode == 'QUATERNION' else list(o.rotation_euler)
            if o.rotation_mode == 'QUATERNION' and A[i][1] and sum(a * b for a, b in zip(r, A[i][1][-1])) < 0: r = [-q for q in r]
            A[i][0].append(list(o.location)); A[i][1].append(r); A[i][2].append(list(o.scale))
        for j, (d, p) in enumerate(pose.vals): v = d.path_resolve(p); V[j].append(list(v) if hasattr(v, '__len__') else [v])
    def put(id_, path, arr, single=False):
        arr = np.array(arr, float)
        for q in range(arr.shape[1]):
            if np.ptp(arr[:, q]) < 1e-7: continue
            if id_.animation_data is None: id_.animation_data_create()
            if id_.animation_data.action is None: id_.animation_data.action = bpy.data.actions.new(id_.name)
            fc = id_.animation_data.action.fcurve_ensure_for_datablock(id_, path, index=0 if single else q); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([F, arr[:, q]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', np.ones(N, int)); fc.update()
    for i, o in enumerate(M): put(o, 'location', A[i][0]); put(o, 'rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', A[i][1]); put(o, 'scale', A[i][2])
    for j, (d, p) in enumerate(pose.vals): put(d.id_data, d.path_from_id(p) if d.id_data != d else p, V[j], len(V[j][0]) == 1)
if mode == 'still':
    for t in sys.argv[6:]: pose(float(t)); getattr(pose, 'vor', lambda t: None)(float(t)); bpy.context.view_layer.update(); print('T', t, round(render(os.path.join(os.path.abspath(out), f't{float(t):05.2f}.png')), 1), flush=True)
else:
    a, b = int(sys.argv[6]), int(sys.argv[7]); st = int(sys.argv[8]) if len(sys.argv) > 8 else 1; todo = [f for f in range(a, b, st) if not (os.path.exists(os.path.join(D, out, f'f{f:04d}.png')) and os.path.getsize(os.path.join(D, out, f'f{f:04d}.png')) > 5000)]
    if todo:
        bake(todo[0], todo[-1]); S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5
        for f in todo: S.cycles.seed = f % 97 + 1; getattr(pose, 'vor', lambda t: None)(f / FPS); S.frame_set(f); print('F', f, round(render(os.path.join(D, out, f'f{f:04d}.png')), 1), flush=True)
