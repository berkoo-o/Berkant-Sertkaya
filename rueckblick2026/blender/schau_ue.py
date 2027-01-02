# schau_ue.py <ueNN> <breite> <strahlen> <bilder je s> <ordner> [nur=t1,t2,…] [neu=a,b] [umfeld=.6]: rendert die Auftritte eines Übergangs (fehlende Bilder), mischt sie und legt Film und Kontaktbogen an
# <ordner>/<x>/fNNNN.png = Auftritt x, <ordner>/m/fNNNN.png = fertig gemischt, <ordner>/clip.mp4 = mit dem fertigen Video davor und dahinter, <ordner>/bogen.jpg. Bild f gehört zu t = f / (bilder je s).
# neu=a,b: diese Auftritte komplett neu rendern (nötig, wenn sich Kamera, Licht oder Zeit geändert hat; sonst werden alte Bilder weiterverwendet). nur=: nur diese Zeiten (Standbilder, ohne Film)
import sys, os, subprocess, importlib, inspect, math, glob; sys.dont_write_bytecode = True; import numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H)
ue, w, spp, fps, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), os.path.abspath(sys.argv[5]); O = dict(a.split('=') for a in sys.argv[6:]); U = importlib.import_module(ue); os.makedirs(out + '/m', exist_ok=True); a, b = U.AB
T = sorted({round(float(x) * fps) for x in O['nur'].split(',')}) if 'nur' in O else list(range(math.ceil(a * fps - 1e-6), math.ceil(b * fps - 1e-6)))
env = dict(os.environ, FPS=str(fps), PYTHONDONTWRITEBYTECODE='1', KERNE=os.environ.get('KERNE', '2')); J = []
for x in O.get('neu', '').split(','):
    for q in glob.glob(f'{out}/{x}/f*.png') if x else (): os.remove(q)
for x, A in U.AUFTRITTE.items():
    open(f'd_{ue}_{x}.py', 'w').write(f"from direkt import auftritt\nbuild = auftritt('{ue}', '{x}')\n"); F = [f for f in T if A['von'] - 1e-6 <= f / fps < A['bis'] - 1e-6 and not os.path.exists(f'{out}/{x}/f{f:04d}.png')]
    if not F: continue
    if 'nur' in O: c = ['run.py', f'd_{ue}_{x}', 'still', str(w), str(spp), f'{out}/{x}'] + [repr(f / fps) for f in F]
    else: c = ['run.py', f'd_{ue}_{x}', 'anim', str(w), str(spp), f'{out}/{x}', str(F[0]), str(F[-1] + 1)]
    J.append((x, F, subprocess.Popen([sys.executable] + c, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
for x, F, p in J:
    l = p.communicate()[0]; r = [z for z in l.splitlines() if 'Traceback' in z or 'Error:' in z or z.startswith('  File') or z.startswith('!!')]
    if p.returncode: print(f'Auftritt {x} ist abgebrochen:\n', '\n'.join(l.splitlines()[-12:])); sys.exit(1)
    if 'nur' in O:
        for f in F: q = f'{out}/{x}/t{f / fps:05.2f}.png'; os.path.exists(q) and os.replace(q, f'{out}/{x}/f{f:04d}.png')
_c = {}
def hol(x, t):
    """Bild des Auftritts x zur Zeit t (RGB 0 … 1); 'foto:mrz' = Originalfoto in der Fahrt des fertigen Videos; 'alt' = fertiges Video (mit Schrift, nur zum Vergleichen)"""
    if x.startswith('foto:'): import ueb; return ueb.foto(x[5:], t, w)
    f = round(t * fps); q = cv2.imread(f'{out}/{x}/f{f:04d}.png')
    if q is None: raise SystemExit(f'Bild fehlt: Auftritt {x}, t = {t:.3f} (Auftritt läuft von {U.AUFTRITTE[x]["von"]} bis {U.AUFTRITTE[x]["bis"]})')
    return q[..., ::-1].astype(np.float32) / 255.
M = []
for f in T: m = np.clip(U.misch(f / fps, hol, w), 0, 1); q = np.round(m[..., ::-1] * 255).astype(np.uint8); cv2.imwrite(f'{out}/m/f{f:04d}.png', q); M.append(q)
n = min(len(M), 24); I = np.linspace(0, len(M) - 1, n).round().astype(int); K = []
for i in I: k = cv2.resize(M[i], (216, 384), interpolation=cv2.INTER_AREA); cv2.putText(k, f'{T[i] / fps:.2f}', (6, 18), 0, .5, (255, 255, 255), 2); K.append(k)
while len(K) % 8: K.append(np.zeros_like(K[0]))
cv2.imwrite(out + '/bogen.jpg', np.vstack([np.hstack(K[i:i + 8]) for i in range(0, len(K), 8)]))
if 'nur' not in O:
    V = '/tmp/claude-0/s/292135342584/scratchpad/timmy/bild_gross.mp4'; d = float(O.get('umfeld', .6)); S = lambda t: t if t < 24.755 else t + 2.18; h = round(w * 16 / 9) // 2 * 2; R = []
    for t0, t1 in ((a - d, a), (b, b + d)):
        if t0 < 0 or t1 > P_DUR if (P_DUR := 85.1) else 0: R.append(None); continue
        q = f'{out}/u{len(R)}.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{S(t0 + 1e-4):.4f}', '-i', V, '-t', f'{t1 - t0:.3f}', '-vf', f'fps={fps},scale={w // 2 * 2}:{h}', '-an', '-c:v', 'libx264', '-crf', '18', q]); R.append(q)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-start_number', str(T[0]), '-i', f'{out}/m/f%04d.png', '-frames:v', str(len(T)), '-vf', f'scale={w // 2 * 2}:{h}', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', f'{out}/u2.mp4'])
    L = [q for q in (R[0], f'{out}/u2.mp4', R[1]) if q]; open(out + '/l.txt', 'w').write(''.join(f"file '{q}'\n" for q in L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + '/l.txt', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out + '/clip.mp4'])
print(len(M), 'Bilder gemischt →', out + '/bogen.jpg', '' if 'nur' in O else out + '/clip.mp4')
