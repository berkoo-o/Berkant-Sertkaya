# Aufruf: run.py <Szene> still <breite> <spp> <ordner> t1 t2 …   |   run.py <Szene> anim <breite> <spp> <ordner> f0 f1 [schritt]
import sys, importlib, os; sys.path.insert(0, '.'); from kzlib import *
sc = importlib.import_module(sys.argv[1]); mode, w, spp, out = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; os.makedirs(out, exist_ok=True)
pose = sc.build(w, round(w * 16 / 9), spp)
S = bpy.context.scene
if '-nb' not in sys.argv:   # Bewegungsunschärfe: alle Bilder vorab als Schlüsselbilder ablegen
    S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; n = int(sc.DUR * 30)
    for f in range(-1, n + 2): pose(max(0, f / 30) if not getattr(pose, 'pre', False) else f / 30); pose.keys(f)
    for act in bpy.data.actions:
        for fc in ([c for l in act.layers for st in l.strips for b in st.channelbags for c in b.fcurves] if hasattr(act, 'layers') else act.fcurves):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if 'hide' in fc.data_path else 'LINEAR'
args = [x for x in sys.argv[6:] if x != '-nb']
if mode == 'still':
    for t in args: S.frame_set(round(float(t) * 30)); print('T', t, round(render(f'{D}/{out}/t{float(t):05.2f}.png'), 1), flush=True)
else:
    a, b = int(args[0]), int(args[1]); st = int(args[2]) if len(args) > 2 else 1
    for f in range(a, b, st):
        p = f'{D}/{out}/f{f:04d}.png'
        if os.path.exists(p) and os.path.getsize(p) > 5000: continue
        S.cycles.seed = f % 97 + 1; S.frame_set(f); print('F', f, round(render(p), 1), flush=True)
