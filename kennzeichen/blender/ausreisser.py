# ausreisser.py <ordner> <f0> <f1>: Bilder, die von BEIDEN Nachbarn abweichen, während die Nachbarn sich gleichen (Rechenfehler in einem Einzelbild)
import sys, os, numpy as np
from PIL import Image
d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); W, H = 54, 96
def L(f):
    p = f'{d}/f{f:04d}.png'
    return np.asarray(Image.open(p).convert('RGB').resize((W, H), Image.BOX), float) if os.path.exists(p) else None
I = {f: L(f) for f in range(a, b)}; out = []
for f in range(a, b):
    n = [I.get(f - 1), I.get(f + 1)]
    if I[f] is None or n[0] is None and n[1] is None: continue
    if n[0] is None or n[1] is None: continue
    e = np.minimum(np.abs(I[f] - n[0]).max(2), np.abs(I[f] - n[1]).max(2)) - np.abs(n[0] - n[1]).max(2); hell = I[f].mean() - (n[0].mean() + n[1].mean()) / 2
    out.append((f, float(np.sort(e.ravel())[-12:].mean()), float(hell)))
E = {o[0]: o[1] for o in out}; HL = {o[0]: o[2] for o in out}; bad = []; q = {}
for f, e, h in out:   # nur melden, was auch gegenüber der normalen Bewegung davor und danach heraussticht (sonst schlägt jeder schnelle Vorgang an)
    u = [E[k] for k in (f - 3, f - 2, f + 2, f + 3) if k in E]; m = max(u) if u else 0; uh = max([abs(HL[k]) for k in (f - 3, f - 2, f + 2, f + 3) if k in HL] or [0]); q[f] = e / (m + 6)
    if e > 9 and e > 1.5 * m + 8 or abs(h) > 1.2 + 2 * uh: bad.append(f)
print(f'geprüft {len(out)}', 'auffälligste', [(f, round(E[f], 1), round(q[f], 2), round(HL[f], 2)) for f in sorted(q, key=lambda k: -q[k])[:6]]); print('NEU', *bad)
