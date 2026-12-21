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
v = np.array([o[1] for o in out]) if out else np.zeros(1); g = max(9., np.median(v) + 8 * (np.median(np.abs(v - np.median(v))) + .3))
bad = [o for o in out if o[1] > g or abs(o[2]) > 1.6]
print(f'geprüft {len(out)}, Grenze {g:.1f}, höchster Wert {v.max():.1f}', [(o[0], round(o[1], 1), round(o[2], 2)) for o in sorted(out, key=lambda o: -o[1])[:5]]); print('NEU', *[o[0] for o in bad])
