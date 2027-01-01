# November → Dezember: Die Kamera fährt auf die blau leuchtende Kuppel des Kapitols zu, bis sie das Bild füllt. Von der Laterne nach unten wird aus dem Marmor der grüne Stein der Kuppel von Havanna;
# beide Kuppeln liegen dabei in Achse, Fuß, Breite und Umriss genau aufeinander. Dann weicht die Kamera über den Hafen zurück, und die Suchscheinwerfer wachsen nacheinander in den Himmel.
from ueb import *
AB = (77.50, 78.65); S0, S1 = 77.95, 78.15                  # Marmor → grüner Stein
TA, TB = 78.06, 78.01                                       # Ende der Hinfahrt, Beginn der Rückfahrt
# Kuppeln: Achse (x, y), Höhe des Schalenfußes, Radius am Schalenfuß (mit Rippen)
KAP, HAV = (0., .805, .4386, .1240), (-.012, .985, .1940, .0472)
# Umrisse der Kuppeln über dem Schalenfuß: (Höhe, halbe Breite) in Radien, von unten nach oben
_v = np.linspace(0, 1, 40) * np.pi / 2
UMR_K = [(-9, 1.30), (-.80, 1.30), (-.78, 1.10), (0, 1.0)] + [(18.2 * np.sin(a) * .985 / 15.05 + .03 * np.sin(a), (4.35 + 10.35 * np.cos(a * .985) ** .92 + .4 * (1 - .45 * a / 1.571)) / 15.1) for a in _v[1:]] + [(1.225, .36), (1.31, .36), (1.33, .25), (1.68, .25), (1.69, .28), (1.78, .28), (1.80, .24), (1.93, .18), (2.06, .08), (2.14, .05), (2.30, .02), (2.43, .004)]
UMR_H = [(-9, 1.06), (-.24, 1.06), (-.20, .99), (0, 1.0)] + [(.0632 / .0472 * np.sin(a * .84), .0476 / .0472 * np.cos(a * .84)) for a in _v[1:]] + [(1.29, .24), (1.35, .24), (1.37, .19), (1.80, .19), (1.84, .225), (1.97, .17), (2.14, .08), (2.27, .022), (2.69, .013), (2.72, .004)]
# gemeinsame Fahrt: (ln Abstand in Radien, ln Linse, Höhe je Abstand, Seite je Abstand, Bildstelle x, y des Schalenfußes)
T_ = np.array([math.log(6.0), math.log(60.75), .110, 0., .50, 1.32])
def raus(x): x = cl(x); return x * x * (6 - 8 * x + 3 * x * x)      # weich an, lange aus
def hin(t): return ss(AB[0], TA, t)
def her(t): return raus((t - TB) / (AB[1] - TB))
KA0, KB1 = np.array([2.6887, 3.7728, .0819, -.0052, .4997, .8557]), np.array([3.5901, 3.7728, .1204, .0154, .4978, 1.2208])   # Werte am Anfang und am Ende (zahlen() rechnet sie aus)
def lage_von(k, b):
    """Blick b in Werten der Kuppel k"""
    from direkt import bildort
    d = k[1] - b[0].y; x, y, _ = bildort(b, k[:3]); return np.array([math.log(d / k[3]), math.log(b[3]), (b[0].z - k[2]) / d, (b[0].x - k[0]) / d, x, y])
def werte(t, a=None, e=None): u, v = hin(t), her(t); return (KA0 if a is None else a) * (1 - u) + T_ * (u - v) + (KB1 if e is None else e) * v
def blick_auf(k, b, w):
    from direkt import richte
    d = math.exp(w[0]) * k[3]; return richte(b, (k[0] + w[3] * d, k[1] - d, k[2] + w[2] * d), k[:3], (w[4], w[5]), math.exp(w[1]), scharf=b[5])
def _kam_a(t, b): return blick_auf(KAP, b, werte(t, a=lage_von(KAP, b)))
def _kam_b(t, b): return blick_auf(HAV, b, werte(t, e=lage_von(HAV, b)))
def _bau_b(m):
    """Suchscheinwerfer: erst aus, dann wächst einer nach dem anderen nach oben"""
    O = sorted((o for o in m.wurzel.children if o.name.startswith('m12_strahl')), key=lambda o: o.name); R = (2, 1, 3, 0, 4)
    def stell(t):
        for o in O: i = int(o.name.split('strahl')[1][0]); k = s5(0, 1, (t - 78.20 - .045 * R[i]) / .27); o.scale = (max(k, .001) ** .5, 1., max(k, .001)); m.glut_setzen(o.data.materials[0], (1.15, 1.35, 1.25, 1.05, .85)[i] * min(1., k * 4))
    return stell
AUFTRITTE = {'a': dict(szene='m11_november', von=AB[0], bis=S1, kam=_kam_a), 'b': dict(szene='m12_dezember', von=S0, bis=AB[1], kam=_kam_b, bau=_bau_b)}
# ---------- Mischung ----------
def umriss(U, w, t):
    """halbe Breite der Kuppel je Bildzeile (Bildbreiten)"""
    v = werte(t); m = math.exp(v[1]) / 36 * HB / math.exp(v[0]); z = (v[5] - (np.arange(round(w * HB)) + .5) / w) / m; return np.interp(z, [p[0] for p in U], [p[1] for p in U]) * m, v
def dehne(b, von, nach, ax):
    """verschiebt den Umriss je Zeile von der Breite „von“ auf „nach“; außerhalb läuft die Verschiebung aus"""
    h, w = b.shape[:2]; X = (np.arange(w, dtype=np.float32)[None] + .5) / w - ax; a = np.abs(X); n, v = np.maximum(nach, .002)[:, None], np.maximum(von, .002)[:, None]; r = n + .22
    q = np.where(a < n, a * v / n, a + (v - n) * np.clip((r - a) / (r - n), 0, 1) ** 2); return cv2.remap(b, ((np.sign(X) * q + ax) * w - .5).astype(np.float32), np.repeat(np.arange(h, dtype=np.float32)[:, None], w, 1), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
def misch(t, hol, w):
    if t < S0: return hol('a', t)
    if t >= S1 + .20: return hol('b', t)
    k = ss(S0, S1, t); ua, v = umriss(UMR_K, w, t); ub, _ = umriss(UMR_H, w, t); u = lerp(ua, ub, k); b = hol('b', t)
    if t >= S1: return b
    b = dehne(b, ub, u, v[4]); a = dehne(hol('a', t), ua, u, v[4]); x, y = netz(w); innen = np.clip((u[:, None] - np.abs(x - v[4])) / .012 + .5, 0, 1)
    f = lerp(-.25, 2.05, (t - S0) / (S1 - S0)) - .10 * ((x - v[4]) / .5) ** 2; f = f + .018 * np.sin(x * 41 + 1.3) * np.sin(x * 17 + y * 9) * innen; br = lerp(.42, .13, innen); m = np.clip((f - y) / br + .5, 0, 1); m = m * m * (3 - 2 * m); return blende(a, b, m)
