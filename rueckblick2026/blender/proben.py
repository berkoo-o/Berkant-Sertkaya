# proben.py <Szene> <breite> <spp> <ordner> <schritt> [zurueck]: jedes n-te Bild des Films ohne Bewegungsunschärfe, in einem einzigen Aufbau (Prüffassung für die Cloud)
import sys, os, importlib, time; sys.path.insert(0, '.'); from rb import *; import filmplan as P
n, w, spp, D_, st = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]); F = [(z, f) for s_, a, b, z in P.teile() if s_ == n for f in range(a, b) if f % st == 0]
if len(sys.argv) > 6: F.reverse()
os.makedirs(D_ + '/alt', exist_ok=True); weg = lambda z, f: f'{D_}/{z + "/" if z else ""}f{f:04d}.png'; F = [x for x in F if not os.path.exists(weg(*x))]
if F:
    pose = importlib.import_module(n).build(w, round(w * 16 / 9), spp); S = bpy.context.scene; c = S.cycles; c.denoising_prefilter = 'FAST'; c.adaptive_threshold = .03; S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ.get('KERNE', 2)); print(n, 'Aufbau', len(F), 'Bilder', flush=True); t0 = time.time(); k = 0
    for z, f in F:
        p = weg(z, f)
        if os.path.exists(p) or os.path.exists(p + '.in'): continue
        open(p + '.in', 'w').close(); t = f / P.FPS; pose(t); getattr(pose, 'vor', lambda t: None)(t); bpy.context.view_layer.update(); render(p + '.neu.png'); os.replace(p + '.neu.png', p); os.remove(p + '.in'); k += 1
    print(n, k, 'Bilder', round((time.time() - t0) / max(1, k), 1), 's je Bild', flush=True)
