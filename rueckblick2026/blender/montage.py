# montage.py <ordner> [f0 f1]: letzter Schritt nach dem Rendern. Setzt die Originalfotos in Blenden, Fenster und Fotostrecken ein und überblendet die Szenenwechsel.
#   <ordner>/f%04d.png       Blender-Bilder; die ungeänderten bleiben in <ordner>/roh, deshalb darf das Skript beliebig oft laufen
#   <ordner>/alt/f%04d.png   ausgehende Szene während einer Überblendung (erste → zweite Szene eines Monats)
# fotos.py legt für die reinen Fotobilder Platzhalter an, damit kit/blender_pc.mjs die Bilder zählen kann.
import sys, os, shutil; sys.dont_write_bytecode = True; import numpy as np, cv2; from concurrent.futures import ProcessPoolExecutor
import filmplan as P, fotolage as L
def ss(a, b, x): x = min(1., max(0., (x - a) / (b - a))); return x * x * (3 - 2 * x)
FO = {'jan': 1, 'mrz': 3, 'apr': 4, 'aug': 8, 'sep': 9}; RAUS = {FO[k]: (k, a, b) for k in P.FOTOS if P.FOTOS[k][2] is None for a, b, A, B in P.FLUEGE if A == FO[k]}
R = np.random.default_rng(3); KORN = R.normal(0, 1, (5, 480, 270)).astype(np.float32)
def korn(b, f):
    """ganz feines Korn über dem Foto, damit es neben den Blender-Bildern nicht glatt wirkt; die Kornbilder wechseln nicht hart, sondern wiederholen sich alle fünf Bilder"""
    k = cv2.resize(KORN[f % 5], (b.shape[1], b.shape[0]), interpolation=cv2.INTER_CUBIC); return b + k[..., None] * .8
def lese(p): b = cv2.imread(p, cv2.IMREAD_UNCHANGED); return None if b is None else b.astype(np.float32)
def foto(k, t, w): return L.bild(k, t, w) * np.float32([[[.98, .98, .98]]])
def bild(D, f):
    t = f / P.FPS; p, r = f'{D}/f{f:04d}.png', f'{D}/roh/f{f:04d}.png'; art = None
    for k, (a, b, c, d) in P.FOTOS.items():
        ende = d if d else next(y for x, y, A, B in P.FLUEGE if A == FO[k]); start = ende if d else next(x for x, y, A, B in P.FLUEGE if A == FO[k])
        if a <= t < start: art = (k, ss(a, b, t) * (1 - ss(c, d, t) if d else 1.), None)
        elif not d and start <= t < ende: art = (k, 1., start)
    we = next((x for x in P.WECHSEL if x[0] <= t < x[1]), None)
    if not art and not we: return 0
    if not os.path.exists(r):
        if not os.path.exists(p): return -1
        shutil.copyfile(p, r + '.neu'); os.replace(r + '.neu', r)
    roh = lese(r)
    if roh is None: return -1
    h, w = roh.shape[:2]; o = roh[..., :3]
    if we:
        a = lese(f'{D}/alt/f{f:04d}.png')
        if a is None: return -1
        k = ss(we[0], we[1], t); o = a[..., :3] * (1 - k) + o * k
    if art:
        k, m, flug = art
        if flug is None:
            if m > 0: q = korn(foto(k, t, w), f); o = o * (1 - m) + q * m if m < 1 else q
        else:                                                                  # Foto liegt in der Fensteröffnung, die Kamera fährt zurück; Bewegungsunschärfe aus mehreren Teilbildern (Verschluss 180 Grad wie in Blender)
            al = roh[..., 3:] / 255. if roh.shape[2] == 4 else np.ones((h, w, 1), np.float32); n = 7; al = np.where(cv2.dilate(np.float32(al[..., 0] < 1), np.ones((3, 3), np.uint8))[..., None] > 0, cv2.GaussianBlur(al, (0, 0), .55)[..., None] if al.ndim == 3 and al.shape[2] == 1 else al, al); S = np.zeros((h, w, 3), np.float32)
            for i in range(n):
                q = t + ((i + .5) / n - .5) * SHUT / P.FPS; e = ECK(q) if q >= flug else None; S += L.im_fenster(k, q, e, w) if e else foto(k, q, w)
            S = korn(S / n, f); hell = lampe(FO[k], t); o = roh[..., :3] * al + S * hell * (1 - al)               # PNG-Bilder tragen unverrechnete Farben, das Loch hat Deckkraft 0
    cv2.imwrite(p + '.neu.png', np.clip(np.round(o), 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2]); os.replace(p + '.neu.png', p); return 1
SHUT = .5
def lampe(nr, t): return 1.
_E = None
def ECK(t):
    global _E
    if _E is None: import json; d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ecken.json'))); _E = (np.array(d['t']), np.array(d['e']).reshape(len(d['t']), -1))
    T, E = _E; i = int(np.clip(np.searchsorted(T, t), 1, len(T) - 1)); a, b = i - 1, i
    if T[b] - T[a] > .03: a = b = (a if t - T[a] < T[b] - t else b)                                               # Lücke zwischen zwei Flügen
    k = 0. if a == b else np.clip((t - T[a]) / (T[b] - T[a]), 0, 1); e = (E[a] * (1 - k) + E[b] * k).reshape(4, 2)
    return [(x, y * L.HB) for x, y in e]                                                                          # Breite = 1
def lauf(a): return [(f, bild(a[0], f)) for f in a[1]]
if __name__ == '__main__':
    D = sys.argv[1]; os.makedirs(f'{D}/roh', exist_ok=True); F = list(range(*(map(int, sys.argv[2:4]) if len(sys.argv) > 3 else (0, P.BILDER)))); K = max(1, min(12, int(os.environ.get('FAEDEN') or min(8, os.cpu_count() or 2)))); cv2.setNumThreads(1)
    with ProcessPoolExecutor(K) as ex: E = [x for q in ex.map(lauf, [(D, F[i::K * 8]) for i in range(K * 8)]) for x in q]
    fehlt = sorted(f for f, e in E if e < 0); print(sum(e == 1 for _, e in E), 'Bilder montiert, fehlende:', len(fehlt), fehlt[:8]); sys.exit(1 if fehlt and len(sys.argv) < 4 else 0)
