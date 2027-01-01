# loop_einsetzen.py <ordner>: setzt den Anfang des Videos (Vorlauf <ordner>/vor/f3160 … f3273 aus S1) in das mittlere Bild des Filmstreifens der Schlussszene.
# Die Ecken des Bildfelds stehen in f_ecken.json ([[t, [[x, y] × 4]], …] für 1080 × 1920: oben links, oben rechts, unten rechts, unten links).
# Die ungeänderten Bilder bleiben in <ordner>/roh, deshalb darf das Skript beliebig oft laufen.
import sys, os, json, shutil; import numpy as np; from PIL import Image
FPS, VOR, ENDE = 50, 3160, 3273; D = sys.argv[1]; T0, T1 = 62.90, 63.20                                                    # von T0 bis T1 blendet das eingesetzte Bild über das gleiche Bild im Modell
E = json.load(open('f_ecken.json')); E = E if isinstance(E, list) else [[float(k), v] for k, v in E.items()]; E = sorted((float(a), np.array(b, float)) for a, b in E); ET = np.array([a for a, _ in E]); EP = np.stack([b for _, b in E])
def ecken(t): return np.stack([[np.interp(t, ET, EP[:, i, j]) for j in range(2)] for i in range(4)])
def koeff(ziel, quelle):
    """Vorwärts-Homographie Ziel → Quelle für Image.transform(PERSPECTIVE)"""
    A = []; b = []
    for (x, y), (u, v) in zip(ziel, quelle): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(b, float))
os.makedirs(f'{D}/roh', exist_ok=True); schritt = int(sys.argv[2]) if len(sys.argv) > 2 else 1; n = 0
for f in range(int(T0 * FPS), ENDE):
    p, r = f'{D}/f{f:04d}.png', f'{D}/roh/f{f:04d}.png'
    if not os.path.exists(p) and not os.path.exists(r): continue
    if not os.path.exists(r): shutil.copyfile(p, r)
    a = min(1., max(0., (f / FPS - T0) / (T1 - T0))); a = a * a * (3 - 2 * a); g = max(VOR, f); g -= (g - VOR) % schritt; bild = Image.open(r).convert('RGB'); W, H = bild.size; film = Image.open(f'{D}/vor/f{g:04d}.png').convert('RGB'); Z = ecken(f / FPS) * (W / 1080)
    if np.abs(Z - np.array([[0, 0], [W, 0], [W, H], [0, H]])).max() < .6: aus = film.resize((W, H), Image.LANCZOS) if film.size != (W, H) else film
    else:
        S = 2; br = np.linalg.norm(Z[1] - Z[0]); ho = np.linalg.norm(Z[3] - Z[0]); k = min(1., max(br / film.width, ho / film.height) * S * 1.05); q = film.resize((max(8, round(film.width * k)), max(8, round(film.height * k))), Image.LANCZOS) if k < 1 else film
        lo = np.floor(np.maximum(Z.min(0) - 2, 0)).astype(int); hi = np.ceil(np.minimum(Z.max(0) + 2, (W, H))).astype(int); w, h = (hi - lo)
        if w < 2 or h < 2: continue
        c = koeff((Z - lo) * S, [[0, 0], [q.width, 0], [q.width, q.height], [0, q.height]]); t = q.convert('RGBA').transform((int(w * S), int(h * S)), Image.PERSPECTIVE, tuple(c), Image.BICUBIC).resize((int(w), int(h)), Image.BOX)
        m = np.asarray(t, float); al = m[..., 3:] / 255; u = np.asarray(bild, float).copy(); T = u[lo[1]:hi[1], lo[0]:hi[0]]; full = np.asarray(q.transform((int(w * S), int(h * S)), Image.PERSPECTIVE, tuple(c), Image.BICUBIC).resize((int(w), int(h)), Image.BOX), float)
        T[:] = T * (1 - a * al) + a * full; T[:] = np.clip(T, 0, 255); u[lo[1]:hi[1], lo[0]:hi[0]] = T; aus = Image.fromarray(np.round(u).astype('uint8'))
    if a < 1 and aus.size == bild.size and np.abs(Z - np.array([[0, 0], [W, 0], [W, H], [0, H]])).max() < .6: aus = Image.blend(bild, aus, a)
    aus.save(p); n += 1
print(n, 'Bilder mit eingesetztem Anfang')
