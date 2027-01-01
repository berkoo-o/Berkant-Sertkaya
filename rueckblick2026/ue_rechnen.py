# ue_rechnen.py <ordner> [breite=1080] [spp=48] [fps=50] [procs=4] [nur=ue02,ue05]: rechnet alle direkten Übergänge in voller Größe (Grafikkarte), mischt sie und legt je Übergang <ordner>/fertig/ueNN.mp4 an.
# Läuft mit einer Warteschlange: nie mehr als procs Blender zugleich, fehlende Bilder werden nach einem Absturz in weiteren Durchgängen nachgeholt (erst OptiX, dann CUDA).
# ue_rechnen.py mische <ueNN> <ordner> <breite> <fps> <i> <n>: mischt jedes n-te Bild (eigener Prozess)
import sys, os, subprocess, importlib, math, glob, time; sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); B = H + '/blender'; os.chdir(B); sys.path.insert(0, B)
from concurrent.futures import ThreadPoolExecutor
def zeiten(U, fps): a, b = U.AB; return range(math.ceil(a * fps - 1e-6), math.ceil(b * fps - 1e-6))
def dran(A, T, fps): return [f for f in T if A['von'] - 1e-6 <= f / fps < A['bis'] - 1e-6]
def da(p): return os.path.exists(p) and os.path.getsize(p) > 5000
def mische(ue, out, w, fps, i, n):
    import numpy as np, cv2; cv2.setNumThreads(1); U = importlib.import_module(ue)
    def hol(x, t):
        if x.startswith('foto:'): import ueb; return ueb.foto(x[5:], t, w)
        q = cv2.imread(f'{out}/{ue}/{x}/f{round(t * fps):04d}.png')
        if q is None: raise SystemExit(f'Bild fehlt: {ue}/{x}, t = {t:.3f}')
        return q[..., ::-1].astype(np.float32) / 255.
    for f in list(zeiten(U, fps))[i::n]:
        z = f'{out}/{ue}/_mix/f{f:04d}.png'
        if da(z): continue
        m = np.clip(U.misch(f / fps, hol, w), 0, 1); cv2.imwrite(z[:-4] + '.t.png', np.round(m[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(z[:-4] + '.t.png', z)
def main(out, O):
    w, spp, fps, procs = (int(O.get(k, v)) for k, v in (('breite', 1080), ('spp', 48), ('fps', 50), ('procs', 4))); kerne = int(os.environ.get('FAEDEN') or os.cpu_count()); mp = int(O.get('mischer', max(2, min(8, kerne // 2))))
    alle = [os.path.basename(p)[:-3] for p in sorted(glob.glob('ue[0-9][0-9].py'))]; nur = [u for u in O.get('nur', '').split(',') if u]; folge = [u for u in ('ue01', 'ue13') + tuple(alle) if not nur or u in nur]; folge = list(dict.fromkeys(folge))
    env = dict(os.environ, FPS=str(fps), PYTHONDONTWRITEBYTECODE='1'); os.makedirs(out + '/fertig', exist_ok=True); U = {u: importlib.import_module(u) for u in folge}; J = []
    for u in folge:
        for x, A in U[u].AUFTRITTE.items():
            open(f'd_{u}_{x}.py', 'w').write(f"from direkt import auftritt\nbuild = auftritt('{u}', '{x}')\n"); J.append((u, x, dran(A, zeiten(U[u], fps), fps)))
    soll = sum(len(F) for *_, F in J); zahl = lambda: sum(da(f'{out}/{u}/{x}/f{f:04d}.png') for u, x, F in J for f in F); t0 = time.time(); print(f'{len(J)} Auftritte, {soll} Bilder, {w} px, {spp} Abtastungen, {fps} Bilder/s, {procs} Blender', flush=True)
    offen = {u: sum(1 for j in J if j[0] == u) for u in folge}; mix = ThreadPoolExecutor(1); M = []; log = open(out + '/blender.log', 'a')
    def fehlt(u, x, F): return [f for f in F if not da(f'{out}/{u}/{x}/f{f:04d}.png')]
    def lauf(j):
        u, x, F = j
        for v in range(5):
            G = fehlt(*j)
            if not G: break
            e = dict(env, **({'FUNCTION_GPU': 'CUDA'} if v >= 2 and env.get('FUNCTION_GPU') else {})); s = time.time()
            r = subprocess.run([sys.executable, 'run.py', f'd_{u}_{x}', 'anim', str(w), str(spp), f'{out}/{u}/{x}', str(G[0]), str(G[-1] + 1)], env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); log.write(f'== {u}/{x} Lauf {v}: {r.returncode}\n{r.stdout[-3000:]}\n'); log.flush()
            print(f'{u}/{x}: {len(G) - len(fehlt(*j))} von {len(G)} Bildern in {time.time() - s:.0f} s · gesamt {zahl()}/{soll} nach {(time.time() - t0) / 60:.1f} min' + ('' if r.returncode == 0 else f' · ABBRUCH {r.returncode}: ' + ' | '.join(r.stdout.splitlines()[-3:])[:300]), flush=True)
        offen[u] -= 1
        if offen[u] == 0: M.append(mix.submit(fertig, u))
    def fertig(u):
        s = time.time(); os.makedirs(f'{out}/{u}/_mix', exist_ok=True); T = zeiten(U[u], fps); P = [subprocess.Popen([sys.executable, __file__, 'mische', u, out, str(w), str(fps), str(i), str(mp)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(mp)]
        for p in P:
            l = p.communicate()[0]
            if p.returncode: print(f'✖ {u} mischen: {l[-600:]}', flush=True)
        n = sum(da(f'{out}/{u}/_mix/f{f:04d}.png') for f in T)
        if n < len(T): print(f'✖ {u}: nur {n} von {len(T)} Bildern gemischt', flush=True); return False
        z = f'{out}/fertig/{u}.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-start_number', str(T[0]), '-i', f'{out}/{u}/_mix/f%04d.png', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '9', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-f', 'mp4', z + '.t'], check=True); os.replace(z + '.t', z)
        print(f'✔ {u} gemischt: {n} Bilder in {time.time() - s:.0f} s, {os.path.getsize(z) // 1000} kB', flush=True); return True
    with ThreadPoolExecutor(procs) as X: list(X.map(lauf, J))
    ok = [m.result() for m in M]; print(('FERTIG' if all(ok) and len(ok) == len(folge) else 'MIT LÜCKEN') + f': {sum(ok)} von {len(folge)} Übergängen in {(time.time() - t0) / 60:.1f} Minuten', flush=True); return 0 if all(ok) else 1
if __name__ == '__main__':
    if sys.argv[1] == 'mische': mische(sys.argv[2], sys.argv[3], *map(int, sys.argv[4:8]))
    else: sys.exit(main(os.path.abspath(sys.argv[1]), dict(a.split('=') for a in sys.argv[2:])))
