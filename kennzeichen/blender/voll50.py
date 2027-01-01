# Kennzeichen mit echten 50 Bildern/s: voll50.py <spp> <ordner> n0 n1   Bild n liegt bei Blender-Bild 5 + 0,6 n (30er-Zählung); jedes fünfte Bild gibt es schon (vC)
import sys; sys.path.insert(0, '.')
from voll import *
def bake(pose, f0, f1):
    """Lagen von f0−1 bis f1+1 als lineare Schlüsselbilder (nur Kanäle, die sich ändern)"""
    F = [q / 5 for q in range(5 * math.floor(f0 - 1), 5 * math.ceil(f1 + 1) + 1)]; N = len(F); M = pose.mov; L = np.zeros((len(M), N, 3)); R = [None] * len(M); SC = {}; FD = np.zeros(N); t0 = time.time(); quat = [o.rotation_mode == 'QUATERNION' for o in M]; prev = {}
    for j, f in enumerate(F):
        pose(f / 30)
        for i, o in enumerate(M):
            if j == 0: quat[i] = o.rotation_mode == 'QUATERNION'; R[i] = np.zeros((N, 4 if quat[i] else 3))
            L[i, j] = o.location; q = o.rotation_quaternion if quat[i] else o.rotation_euler; a = np.array(q)
            if quat[i] and j and a @ R[i][j - 1] < 0: a = -a
            R[i][j] = a
            if o.name.startswith('fr'): SC.setdefault(i, np.zeros((N, 3)))[j] = o.scale
        FD[j] = pose.cam.data.dof.focus_distance
    def put(id_, path, arr, k=None):
        for q in range(arr.shape[1]):
            if np.ptp(arr[:, q]) < 1e-7: continue
            if id_.animation_data is None: id_.animation_data_create()
            if id_.animation_data.action is None: id_.animation_data.action = bpy.data.actions.new(id_.name)
            fc = id_.animation_data.action.fcurve_ensure_for_datablock(id_, path, index=q); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([F, arr[:, q]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', np.ones(N, int)); fc.update()
    for i, o in enumerate(M): put(o, 'location', L[i]); put(o, 'rotation_quaternion' if quat[i] else 'rotation_euler', R[i]); (i in SC) and put(o, 'scale', SC[i])
    put(pose.cam.data.dof, 'focus_distance', FD[:, None]) if False else None; pose.fd = {round(q * 5): v for q, v in zip(F, FD)}; print('Schlüsselbilder', N, 'in', round(time.time() - t0, 1), 's', flush=True)
spp, out, a, b_ = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True); pf = lambda n: os.path.join(D, out, f'n{n:04d}.png')
for n in range(a, b_):
    if n % 5 == 0 and os.path.isdir(f'{D}/vC') and not os.path.exists(pf(n)): os.symlink(f'{D}/vC/f{5 + 3 * n // 5:04d}.png', pf(n))
todo = [n for n in range(a, b_) if not (os.path.exists(pf(n)) and os.path.getsize(pf(n)) > 5000)]
if todo:
    pose = build(810, 1440, spp); S = bpy.context.scene; S.render.motion_blur_shutter = .5; bake(pose, 5 + .6 * todo[0], 5 + .6 * todo[-1])
    for n in todo:
        q = 25 + 3 * n; f = q / 5; S.cycles.seed = n % 97 + 1; S.render.use_motion_blur = not 476.9 <= f <= 478.3; S.frame_set(q // 5, subframe=(q % 5) / 5); pose.cam.data.dof.focus_distance = pose.fd[q]; pose.state(f / 30); print('F', n, round(render(pf(n)), 1), flush=True)
