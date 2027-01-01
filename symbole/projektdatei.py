# Speichert eine Szene als eigenständige Blender-Datei mit eingebackener Animation und eingepackten Texturen. (im Ordner symbole/blender starten) projektdatei.py <Szene> <ziel.blend> <bilder> [schritt]
import sys, os, importlib, time; sys.path.insert(0, '.'); from kzlib import *
FPS = 50; sc = importlib.import_module(sys.argv[1]); ziel, N, ST = os.path.abspath(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 2; pose = sc.build(1080, 1920, 64); S = bpy.context.scene; F = list(range(0, N, ST)) + ([N - 1] if (N - 1) % ST else []); t0 = time.time()
pose(0.); M = pose.mov; A = [np.zeros((len(F), 3 + (4 if o.rotation_mode == 'QUATERNION' else 3) + 3)) for o in M]; V = [[] for _ in pose.vals]
for n, f in enumerate(F):
    pose(f / FPS)
    for i, o in enumerate(M):
        r = list(o.rotation_quaternion) if o.rotation_mode == 'QUATERNION' else list(o.rotation_euler); a = A[i]
        if len(r) == 4 and n and np.dot(r, a[n - 1, 3:7]) < 0: r = [-q for q in r]
        a[n] = [*o.location, *r, *o.scale]
    for j, (d, p) in enumerate(pose.vals): v = d.path_resolve(p); V[j].append(list(v) if hasattr(v, '__len__') else [v])
keys = 0
def put(id_, path, arr, single=False):
    global keys; arr = np.array(arr, float)
    for q in range(arr.shape[1]):
        y = arr[:, q]
        if np.ptp(y) < 1e-7: continue
        d = np.ones(len(y), bool); d[1:-1] = np.abs(y[1:-1] - (y[:-2] + y[2:]) / 2) > 1e-6   # Stützen auf geraden Strecken weglassen
        if id_.animation_data is None: id_.animation_data_create()
        if id_.animation_data.action is None: id_.animation_data.action = bpy.data.actions.new(id_.name)
        fc = id_.animation_data.action.fcurve_ensure_for_datablock(id_, path, index=0 if single else q); x = np.array(F, float)[d]; fc.keyframe_points.add(len(x)); fc.keyframe_points.foreach_set('co', np.stack([x, y[d]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * len(x)); fc.update(); keys += len(x)
for i, o in enumerate(M): k = 7 if o.rotation_mode == 'QUATERNION' else 6; put(o, 'location', A[i][:, :3]); put(o, 'rotation_quaternion' if k == 7 else 'rotation_euler', A[i][:, 3:k]); put(o, 'scale', A[i][:, k:])
for j, (d, p) in enumerate(pose.vals): put(d.id_data, d.path_from_id(p) if d.id_data != d else p, V[j], len(V[j][0]) == 1)
S.render.fps = FPS; S.frame_start, S.frame_end = 0, N - 1; S.frame_set(140); S.render.filepath = '//'
try: bpy.ops.file.pack_all()
except Exception as e: print('Einpacken:', e)
bpy.ops.wm.save_as_mainfile(filepath=ziel, compress=True); D = bpy.data
print('Objekte', len(D.objects), '| davon bewegt', len(M), '| Netze', len(D.meshes), '| Flächen', sum(len(o.data.polygons) for o in D.objects if o.type == 'MESH'), '| Materialien', len(D.materials), '| Bilder', len(D.images), '| Schlüsselbilder', keys, '| Blender', bpy.app.version_string, '|', round(os.path.getsize(ziel) / 1e6, 1), 'MB |', round(time.time() - t0), 's', flush=True)
