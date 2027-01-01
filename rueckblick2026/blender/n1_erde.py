# Stil „Die Erde aus dem All“: Einstieg (0 … 6,55 s) und Baukasten für die Monatswechsel (B0 … B1). Einheit: Erdradius = 10 (1 Einheit = 637 km).
# Karten: einmal mit numpy gerechnet (karten()), liegen als n1_*.jpg neben dieser Datei. Alles leuchtet selbst (kein Lichttransport), deshalb schnell und rauschfrei.
from neu import *
R = 10.; LO0, LO1, LA0, LA1 = -100., 65., 5., 65.; NX, NY = 10240, 3840                                   # Ausschnittkarte: Amerika bis Persischer Golf
TEX = '/tmp/claude-0/s/292135342584/scratchpad/kal/tex/'; WA = ['/home/user/Berkant-Sertkaya/node_modules/world-atlas/countries-10m.json', '/tmp/claude-0/s/292135342584/scratchpad/geo/world-atlas-2.0.2/package/countries-10m.json']
ORTE = [('januar', 10.5, -66.9), ('berlin', 52.5, 13.4), ('februar', 27., 51.), ('maerz', 54., 10.8), ('mai', 28.3, -16.5), ('juni', 52.2, 12.2), ('juli', 40.8, -74.1), ('august', 51.4, 12.2), ('september', 52.1, 11.6), ('oktober', 50.1, 8.7), ('november', 38.9, -77.), ('dezember', 23.1, -82.4)]
ZA = (37.2, -25.5, 62.)                                     # Mitte der Lichterstadt 2026 (Breite, Länge) und Richtung, die im Bild oben ist (von Norden nach Osten)
ZB, ZH = 2.62, 1.86                                         # Breite und Tiefe der Zahl auf dem Boden (Einheiten)
FX, FY = .70, .66                                           # Anteil der Zahl an ihrer Karte
CC = (10.45, -66.85, .36)                                   # Karte von Caracas: Mitte, halbe Kantenlänge
def f_(n): return f'{D}/n1_{n}.jpg'

# ---------- Karten rechnen ----------
def _rauschen(h, w, start, okt, seed, rauh=.55):
    import cv2; g = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); s = 0.
    for o in range(okt):
        z = max(1., start / 2 ** o); k = rauh ** o; r = g.random((int(h / z) + 3, int(w / z) + 3), dtype=np.float32); a += k * cv2.resize(r, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)[int(z * .5):int(z * .5) + h, int(z * .5):int(z * .5) + w]; s += k
    return a / s
def _farben(n, g, kalt=.05):
    F = np.array([(1., .42, .10), (1., .56, .20), (1., .70, .36), (1., .84, .60), (.80, .90, 1.)], np.float32); p = np.array([.24, .34, .25, .17 - kalt, kalt]); return F[g.choice(5, n, p=p / p.sum())]
def _streuen(h, w, x, y, rgb):
    i = np.round(y).astype(np.int64); j = np.round(x).astype(np.int64); ok = (i >= 0) & (i < h) & (j >= 0) & (j < w); i = i[ok] * w + j[ok]; return np.stack([np.bincount(i, rgb[ok, c], h * w).reshape(h, w) for c in range(3)], -1).astype(np.float32)
def _speichern(name, lin_, skala, q=90):
    """szenenlineare Werte / skala, sRGB-kodiert"""
    x = np.clip(lin_ / skala, 0, 1); s = np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055); Image.fromarray((s * 255 + .5).astype(np.uint8)).save(f_(name), quality=q, subsampling=0)
def _kueste():
    """Landmaske des Ausschnitts, scharf aus den Vektordaten"""
    import json; j = json.load(open(next(p for p in WA if os.path.exists(p)))); sc, tr = j['transform']['scale'], j['transform']['translate']; A = []
    for a in j['arcs']: p = np.cumsum(np.array(a, float), 0); A.append(p * sc + tr)
    im = Image.new('L', (NX, NY), 0); d = ImageDraw.Draw(im)
    def ring(r): P = np.concatenate([(A[i] if i >= 0 else A[~i][::-1])[:None if k == len(r) - 1 else -1] for k, i in enumerate(r)]); return [(float(x), float(y)) for x, y in np.stack([(P[:, 0] - LO0) / (LO1 - LO0) * NX, (LA1 - P[:, 1]) / (LA1 - LA0) * NY], 1)]
    for g in j['objects']['countries']['geometries']:
        for poly in ([g['arcs']] if g['type'] == 'Polygon' else g.get('arcs', [])):
            for k, r in enumerate(poly): d.polygon(ring(r), fill=255 if k == 0 else 0)
    return np.asarray(im).astype(np.float32) / 255
def _lichtdichte():
    a = np.asarray(Image.open(TEX + 'nacht_4096.jpg').convert('RGB')).astype(np.float32); return np.clip((a[..., 0] - .30 * a[..., 2] - 5) / 78, 0, 1.2)
def _netz_karte():
    """Stadtlichter des Ausschnitts: Punkte nach der Dichte der Nachtkarte, Ausfallstraßen und Fernstraßen"""
    import cv2; from scipy.spatial import Delaunay; from scipy.ndimage import maximum_filter
    g = np.random.default_rng(2); L = _lichtdichte(); px, py = 4096 / 360, 2048 / 180; x0, y0 = (LO0 + 180) * px, (90 - LA1) * py; X1, Y1 = (LO1 + 180) * px, (90 - LA0) * py; kx, ky = NX / (X1 - x0), NY / (Y1 - y0)
    S = L[int(y0):int(Y1) + 1, int(x0):int(X1) + 1]; hs, ws = S.shape; ox, oy = int(x0), int(y0); hoch = lambda x, y: ((x + ox - x0) * kx, (y + oy - y0) * ky); P, C = [], []
    def dazu(x, y, w, kalt=.05): P.append(np.stack([x, y], 1)); C.append(_farben(len(x), g, kalt) * w[:, None])
    n = 2600000; p = S.ravel() ** 1.25; i = g.choice(hs * ws, n, p=p / p.sum()); x, y = hoch(i % ws + g.random(n), i // ws + g.random(n)); dazu(x, y, g.lognormal(-.6, 1.05, n) * .55)
    G = gaussian_filter(S, .9); pk = (G == maximum_filter(G, 3)) & (G > .10); yi, xi = np.nonzero(pk); b = G[yi, xi]; cx, cy = hoch(xi + .5, yi + .5); K = np.stack([cx, cy], 1); print('Orte', len(K), flush=True)
    for q in range(9):                                      # Ausfallstraßen
        a = g.random(len(K)) * 6.283; ln = (6 + 46 * b) * g.uniform(.5, 1.3, len(K)); m = 70; u = g.random((len(K), m)) ** 1.4; w_ = np.cumsum(g.normal(0, .10, (len(K), 8)), 1); wi = np.stack([np.interp(u[k], np.linspace(0, 1, 8), w_[k]) for k in range(len(K))]); r = u * ln[:, None]
        dazu((cx[:, None] + np.cos(a[:, None] + wi) * r).ravel(), (cy[:, None] + np.sin(a[:, None] + wi) * r).ravel(), (g.lognormal(-1.2, .8, u.shape) * (b[:, None] * .75) * (1 - u) ** .7).ravel())
    T = Delaunay(K); E = np.unique(np.sort(np.concatenate([T.simplices[:, [0, 1]], T.simplices[:, [1, 2]], T.simplices[:, [0, 2]]]), 1), axis=0); nb = [set() for _ in K]; [(nb[a].add(c), nb[c].add(a)) for a, c in E]; dl = lambda a, c: math.hypot(*(K[a] - K[c])); EE = [(a, c) for a, c in E if dl(a, c) < 230 and all(max(dl(a, e), dl(c, e)) >= dl(a, c) for e in nb[a] & nb[c])]; print('Straßen', len(EE), flush=True)
    for a, c in EE:                                         # Fernstraßen, leicht geschwungen
        d = K[c] - K[a]; l = math.hypot(*d); m = int(l * 1.8) + 4; u = g.random(m); qn = np.array([-d[1], d[0]]) / max(l, 1); kn = np.concatenate([[0], g.normal(0, .055, 5) * l, [0]]); s = np.interp(u, np.linspace(0, 1, 7), gaussian_filter(kn, .6)); Q = K[a] + d * u[:, None] + qn * s[:, None]; k_ = min(b[a], b[c]); dazu(Q[:, 0], Q[:, 1], g.lognormal(-1.15, .75, m) * (.10 + .42 * k_) * math.exp(-l / 260), .02)
    P, C = np.concatenate(P), np.concatenate(C); M = _kueste(); im = _streuen(NY, NX, P[:, 0], P[:, 1], C); im *= np.maximum(M, .10)[..., None]
    H = np.stack([(np.arange(NX) + .5) / kx - .5 + x0 - ox], 0).repeat(NY, 0).astype(np.float32); V = np.stack([(np.arange(NY) + .5) / ky - .5 + y0 - oy], 1).repeat(NX, 1).astype(np.float32); Lu = cv2.remap(S.astype(np.float32), H, V, cv2.INTER_CUBIC); Lu = np.clip(Lu, 0, 1.2)
    im = cv2.GaussianBlur(im, (0, 0), .62) * 1.9; kern = (cv2.GaussianBlur(Lu, (0, 0), 2.) ** 2.2 * np.maximum(M, .15))[..., None] * np.array([1., .74, .42], np.float32); im += kern * .55; _speichern('licht', im, 6., 86)
    mi = cv2.resize(im, (2560, 960), interpolation=cv2.INTER_AREA); _speichern('licht_m', cv2.GaussianBlur(mi, (0, 0), .6), 6., 92); k0 = float(mi.mean()) / float((S ** 1.3).mean())
    W_ = cv2.resize(L ** 1.3, (2048, 1024), interpolation=cv2.INTER_AREA)[..., None] * np.array([1., .70, .37], np.float32) * k0 * 1.15; _speichern('welt_licht', cv2.GaussianBlur(W_, (0, 0), .7), 4., 93)
    # Gelände (R), Wolken (G), Wolkenrelief (B)
    t = np.asarray(Image.open(TEX + 'tag2_4096.jpg').convert('RGB')).astype(np.float32) / 255; t = t[..., 0] * .45 + t[..., 1] * .45 + t[..., 2] * .10; h = cv2.resize(np.asarray(Image.open(TEX + 'hoehe_2048.png')).astype(np.float32) / 255, (4096, 2048), interpolation=cv2.INTER_CUBIC); hl = np.clip(1 + 6. * (np.roll(h, 1, 1) - np.roll(h, -1, 1) + np.roll(h, 1, 0) - np.roll(h, -1, 0)), .45, 1.7); t = np.clip(t * hl, 0, 1); wa = np.asarray(Image.open(TEX + 'wasser_2048.jpg').convert('L').resize((4096, 2048), Image.LANCZOS)).astype(np.float32) / 255; w0 = np.asarray(Image.open(TEX + 'wolken_4096.jpg').convert('L')).astype(np.float32) / 255
    Hg = H + ox; Vg = V + oy; land = cv2.remap(t, Hg, Vg, cv2.INTER_CUBIC); land = M * (.16 + .84 * np.clip(land + (_rauschen(NY, NX, 24, 5, 5) - .5) * .12, 0, 1))
    n1, n2 = _rauschen(NY, NX, 46, 6, 11, .62), _rauschen(NY, NX, 60, 3, 12); c = np.clip(cv2.remap(w0, Hg + (n2 - .5) * 3.2, Vg + (n1 - .5) * 3.2, cv2.INTER_CUBIC) * 1.12 - .06, 0, 1); c = np.clip(c + (n1 - .5) * 2.3 * (c * (1 - c) * 4) ** .7, 0, 1)
    cb = cv2.GaussianBlur(c, (0, 0), 1.6); re = np.clip(.55 + 1.5 * (np.roll(cb, 4, 1) - np.roll(cb, -4, 1) + np.roll(cb, 4, 0) - np.roll(cb, -4, 0)) * .8 + (n1 - .5) * .35, 0, 1)
    Image.fromarray((np.stack([land, c, re], -1) * 255 + .5).astype(np.uint8)).save(f_('grund'), quality=84, subsampling=0)
    g_ = np.stack([(1 - np.clip(wa * 1.4 - .2, 0, 1)) * (.16 + .84 * t), np.clip(w0 * 1.12 - .06, 0, 1), np.full_like(t, .6)], -1); Image.fromarray((cv2.resize(g_, (2048, 1024), interpolation=cv2.INTER_AREA) * 255 + .5).astype(np.uint8)).save(f_('welt'), quality=92, subsampling=0)
def _viertel(x, y, g, n, w, h, sp):
    """Punkte auf ein Straßenraster rücken: n Stadtviertel mit eigener Richtung und eigenem Abstand; Rückgabe x, y, Hauptstraße?"""
    from scipy.spatial import cKDTree; s = np.stack([g.random(n) * w, g.random(n) * h], 1); k = cKDTree(s).query(np.stack([x + g.normal(0, sp * .5, len(x)), y + g.normal(0, sp * .5, len(x))], 1))[1]; a = (g.random(n) * 1.57)[k]; d = (sp * g.uniform(.7, 1.45, n))[k]; ca, sa = np.cos(a), np.sin(a); u, v = x * ca + y * sa, -x * sa + y * ca; q = g.random(len(x)) < .5
    un = np.where(q, np.round(u / d) * d, u); vn = np.where(q, v, np.round(v / d) * d); hs = (np.where(q, np.round(u / d), np.round(v / d)) % 5) == 0; un += g.normal(0, .5, len(x)); vn += g.normal(0, .5, len(x)); return un * ca - vn * sa, un * sa + vn * ca, hs
def _zahl_karte():
    """2026 als Großstadt bei Nacht: Straßenraster je Viertel, Ringstraße am Rand, Magistralen in der Mitte der Striche, Vororte"""
    import cv2; from scipy.ndimage import maximum_filter; g = np.random.default_rng(26); w, h = 4096, 2816; bw, bh = int(w * FX), int(h * FY); F = font('font_IT800.ttf', 1400); T = Image.new('L', (6000, 2000), 0); d = ImageDraw.Draw(T); x = 100
    for z in '2026': bb = d.textbbox((0, 0), z, font=F); d.text((x - bb[0], 200), z, font=F, fill=255); x += bb[2] - bb[0] + 105
    T = T.crop(T.getbbox()).resize((bw, bh), Image.LANCZOS); m = np.zeros((h, w), np.float32); y0, x0 = (h - bh) // 2, (w - bw) // 2; m[y0:y0 + bh, x0:x0 + bw] = np.asarray(T).astype(np.float32) / 255; rn = _rauschen(h, w, 70, 5, 3)
    B = (m > .5).astype(np.uint8); di = cv2.distanceTransform(B, cv2.DIST_L2, 5); da = cv2.distanceTransform(1 - B, cv2.DIST_L2, 5); s = di - da + (rn - .5) * 34; P, C = [], []
    def dazu(x, y, f): P.append(np.stack([x, y], 1)); C.append(f)
    def ziehen(dich, n): p = dich.ravel().astype(np.float64); i = g.choice(h * w, n, p=p / p.sum()); return i % w + g.random(n), i // w + g.random(n)
    inn = np.clip(s / 14, 0, 1); dichte = inn * (.45 + 1.0 * np.clip(rn * 2.6 - .8, 0, 1.4)) + .030 * np.exp(-np.maximum(-s, 0) / 26) * (s < 14) + .0022 * np.exp(-np.maximum(-s, 0) / 110)
    for n, w0, sg, sp in ((560000, .20, .7, 21), (120000, .75, .7, 21), (17000, 5.2, .55, 42)):
        x, y = ziehen(dichte, n); x, y, hs = _viertel(x, y, g, 170, w, h, sp); dazu(x, y, _farben(n, g, .06) * (g.lognormal(0, sg, n) * w0 * np.where(hs, 1.9, .85))[:, None])
    ri = np.exp(-((di - 13 + (rn - .5) * 6) / 2.2) ** 2) * (B > 0); n = 90000; x, y = ziehen(ri, n); dazu(x, y, np.array([1., .60, .24], np.float32) * (g.lognormal(0, .6, n) * .62)[:, None])       # Ringstraße
    db = cv2.GaussianBlur(di, (0, 0), 3); mi = ((db >= maximum_filter(db, 7) - .25) & (di > 26)).astype(np.float32); mi = cv2.GaussianBlur(mi, (0, 0), 2.4); n = 110000; x, y = ziehen(mi, n); dazu(x, y, np.array([1., .86, .62], np.float32) * (g.lognormal(0, .6, n) * 1.05)[:, None])       # Magistrale
    P, C = np.concatenate(P), np.concatenate(C); im = cv2.GaussianBlur(_streuen(h, w, P[:, 0], P[:, 1], C), (0, 0), 1.05) * 2.6; im += cv2.GaussianBlur(inn, (0, 0), 9)[..., None] * np.array([1., .47, .15], np.float32) * .16; _speichern('zahl', im, 9., 88)
    k = cv2.resize(im, (1024, 704), interpolation=cv2.INTER_AREA); _speichern('zahl_m', cv2.GaussianBlur(k, (0, 0), .8), 9., 93); _speichern('zahl_g', cv2.resize(cv2.GaussianBlur(k, (0, 0), 14), (512, 352)), 3., 95)
def _caracas_karte():
    import cv2; g = np.random.default_rng(5); n_ = 2048; la, lo, hw = CC; gr = 57.2958 / R; yy, xx = np.mgrid[0:n_, 0:n_].astype(np.float32); X = (xx / n_ - .5) * 2 * hw * gr / math.cos(math.radians(la)) + lo; Y = (.5 - yy / n_) * 2 * hw * gr + la; d = np.zeros((n_, n_), np.float32); rn = _rauschen(n_, n_, 120, 6, 9)
    ST = [(10.49, -66.88, .10, .035, 1.6), (10.48, -66.79, .06, .035, 1.2), (10.51, -66.95, .05, .03, 1.1), (10.47, -66.60, .07, .025, .8), (10.34, -67.04, .05, .035, .6), (10.60, -66.95, .16, .010, .9), (10.61, -66.72, .10, .008, .5), (10.25, -67.60, .09, .035, 1.1), (10.17, -68.00, .09, .06, 1.2), (10.24, -66.86, .06, .035, .6), (10.23, -66.68, .05, .03, .5), (10.48, -66.10, .04, .02, .35), (10.13, -64.68, .09, .03, .8), (10.22, -67.33, .05, .03, .6), (9.91, -67.36, .05, .03, .4), (10.47, -68.01, .05, .02, .6), (9.91, -68.30, .05, .03, .3), (10.06, -69.35, .08, .05, .8)]
    for a, o, sx, sy, k in ST: d += k * np.exp(-((X - o) / sx) ** 2 - ((Y - a) / sy) ** 2) + k * .10 * np.exp(-((X - o) / sx / 2.6) ** 2 - ((Y - a) / sy / 2.6) ** 2)
    M = _kueste(); Ml = cv2.remap(M, (X - LO0) / (LO1 - LO0) * NX, (LA1 - Y) / (LA1 - LA0) * NY, cv2.INTER_CUBIC); d *= np.clip(rn * 3.4 - .95, .02, 1.6) * np.clip(Ml * 1.6 - .5, 0, 1); d += .0010 * Ml * np.clip(rn * 4 - 2, 0, 1); P, C = [], []
    for n, w0, sg, sp in ((420000, .30, .7, 9), (90000, 1.1, .7, 9), (7000, 6.5, .5, 18)):
        p = np.maximum(d, 0).ravel().astype(np.float64) ** .9; i = g.choice(n_ * n_, n, p=p / p.sum()); x, y, hs = _viertel(i % n_ + g.random(n), i // n_ + g.random(n), g, 260, n_, n_, sp); P.append(np.stack([x, y], 1)); C.append(_farben(n, g, .06) * (g.lognormal(0, sg, n) * w0 * np.where(hs, 1.8, .9))[:, None])
    px = lambda a, o: np.array([((o - lo) * math.cos(math.radians(la)) / gr / hw / 2 + .5) * n_, (.5 - (a - la) / gr / hw / 2) * n_])
    for a, b in ((0, 5), (0, 1), (1, 3), (3, 11), (0, 4), (4, 13), (13, 7), (7, 8), (8, 15), (0, 9), (9, 10), (13, 14), (8, 16), (16, 17), (11, 12), (5, 6)):
        A, Z_ = px(*ST[a][:2]), px(*ST[b][:2]); v = Z_ - A; l = math.hypot(*v); m = int(l * 7); u = g.random(m); kn = np.concatenate([[0], g.normal(0, .06, 9) * l, [0]]); s = np.interp(u, np.linspace(0, 1, 11), gaussian_filter(kn, .8)); q = A + v * u[:, None] + np.array([-v[1], v[0]]) / l * s[:, None] + g.normal(0, .6, (m, 2)); P.append(q); C.append(np.array([1., .58, .22], np.float32) * (g.lognormal(0, .8, m) * .42)[:, None])
    P, C = np.concatenate(P), np.concatenate(C); im = cv2.GaussianBlur(_streuen(n_, n_, P[:, 0], P[:, 1], C), (0, 0), .85) * 1.5; im += cv2.GaussianBlur(d, (0, 0), 8)[..., None] * np.array([1., .5, .17], np.float32) * .25; _speichern('caracas', im, 9., 90)
def _schleier_karte():
    """Wolkenschleier: nahtlos kachelbar, Kanal R und B = Dichte (gleichverteilt 0 … 1), G = Licht auf den Ballen"""
    from scipy.ndimage import map_coordinates; n = 2048; g = np.random.default_rng(8); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
    def feld(e, k0=2.5): a = np.fft.ifft2(np.fft.fft2(g.normal(size=(n, n))) / (k ** 2 + k0 ** 2) ** (e / 2)).real; return a / a.std()
    yy, xx = np.mgrid[0:n, 0:n].astype(float); gl = lambda a: (np.argsort(np.argsort(a.ravel())).reshape(n, n) / (n * n - 1.)); O = []
    for i in range(2):
        a, u, v = feld(1.75), feld(2.4), feld(2.4); a = map_coordinates(a, [yy + v * 62, xx + u * 62], order=1, mode='wrap'); b = 1 - np.abs(feld(1.9, 5.)) * .8; b = map_coordinates(b, [yy + u * 44, xx - v * 44], order=1, mode='wrap'); O.append(gl(a + .55 * b))
    q = gaussian_filter(O[0], 2.2, mode='wrap'); s = np.clip(.5 + 5.5 * (np.roll(q, -9, 0) - np.roll(q, 9, 0)) + 2.2 * (np.roll(q, -9, 1) - np.roll(q, 9, 1)), 0, 1); s = np.clip(.62 * s + .38 * O[0], 0, 1); Image.fromarray((np.stack([O[0], s, O[1]], -1) * 255 + .5).astype(np.uint8)).save(f_('schleier'), quality=92, subsampling=0)
def karten():
    for n, f in (('schleier', _schleier_karte), ('zahl', _zahl_karte), ('caracas', _caracas_karte), ('licht', _netz_karte)):
        if not os.path.exists(f_(n)): t = time.time(); f(); print('Karte', n, round(time.time() - t, 1), 's', flush=True)

# ---------- Rechenhelfer ----------
def ku(la, lo, r=1.): a, o = math.radians(la), math.radians(lo); return Vector((math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a))) * r
def achsen(n, az):
    """Richtungen am Boden: rechts und oben, wenn oben im Bild nach az (Grad von Norden nach Osten) zeigt"""
    o = Vector((0, 0, 1)).cross(n).normalized(); nn = n.cross(o); a = math.radians(az); f = nn * math.cos(a) + o * math.sin(a); return f.cross(n).normalized(), f
def smax(x): return cl(x)
class Kn:
    """kurze Schreibweise für Rechenknoten"""
    def __init__(s, nt): s.nt, s.N, s.L = nt, nt.nodes, nt.links
    def an(s, v, k):
        if hasattr(v, 'is_output'): s.L.new(v, k)
        else: k.default_value = v
    def m(s, op, a, b=0., c=0., cl_=False):
        n = s.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = cl_
        for k, v in zip(n.inputs, (a, b, c)): s.an(v, k)
        return n.outputs[0]
    def v(s, op, a, b=(0, 0, 0), sc=None):
        n = s.N.new('ShaderNodeVectorMath'); n.operation = op; s.an(a, n.inputs[0])
        if sc is not None: s.an(sc, n.inputs['Scale'])
        elif op not in ('NORMALIZE', 'LENGTH'): s.an(b, n.inputs[1])
        return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs['Vector']
    def mul(s, a, b): return s.m('MULTIPLY', a, b)
    def add(s, a, b): return s.m('ADD', a, b)
    def sub(s, a, b): return s.m('SUBTRACT', a, b)
    def fma(s, a, b, c): return s.m('MULTIPLY_ADD', a, b, c)
    def pot(s, a, b): return s.m('POWER', s.m('MAXIMUM', a, 0.), b)
    def exp(s, a): return s.m('EXPONENT', a)
    def st(s, a, b, x, v0=0., v1=1.): return _bereich(s.nt, x, a, b, v0, v1)
    def vek(s, x=0., y=0., z=0.):
        n = s.N.new('ShaderNodeCombineXYZ'); [s.an(q, k) for q, k in zip((x, y, z), n.inputs)]; return n.outputs[0]
    def teil(s, v): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(v, n.inputs[0]); return n.outputs
    def farbe(s, f, k): return s.v('SCALE', f, sc=k)                       # Farbe (Tupel oder Anschluss) mal Zahl
    def plus(s, *a):
        r = a[0]
        for q in a[1:]: r = s.v('ADD', r, q)
        return r
    def mix(s, f, a, b): n = s.N.new('ShaderNodeMix'); n.data_type = 'VECTOR'; n.clamp_factor = True; s.an(f, n.inputs[0]); s.an(a, n.inputs[4]); s.an(b, n.inputs[5]); return n.outputs[1]
    def bild(s, im, uv, ext='EXTEND', ip='Linear'): n = s.N.new('ShaderNodeTexImage'); n.image = im; n.extension = ext; n.interpolation = ip; s.L.new(uv, n.inputs[0]); return n
    def wert(s, name, v=0.): n = s.N.new('ShaderNodeValue'); n.name = name; n.outputs[0].default_value = v; return n.outputs[0]
def stoff(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); m.cycles.emission_sampling = 'NONE'; return m, Kn(m.node_tree)
def aus(k, farbe, alpha=None, plus=False):
    """Ausgang: reine Emission; alpha = Deckung; plus = Licht nur dazulegen"""
    N, L = k.N, k.L; o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); k.an(farbe, e.inputs[0]); e.inputs[1].default_value = 1.; r = e.outputs[0]
    if plus: t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(t.outputs[0], a.inputs[0]); L.new(r, a.inputs[1]); r = a.outputs[0]
    elif alpha is not None: t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeMixShader'); k.an(alpha, a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(r, a.inputs[2]); r = a.outputs[0]
    L.new(r, o.inputs[0])
def lade(n, daten=False):
    im = bpy.data.images.get('n1_' + n)
    if im is None: im = bpy.data.images.load(f_(n)); im.name = 'n1_' + n; im.colorspace_settings.name = 'Non-Color' if daten else 'sRGB'
    return im
def netzob(name, V, F, m, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(m)
    if uv is not None: u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array([uv[i] for f in F for i in f], np.float32).ravel())
    me.update(); return link(bpy.data.objects.new(name, me))
def kugel(name, r, m, nx=360, ny=180):
    a = np.linspace(-math.pi / 2, math.pi / 2, ny + 1); o = np.linspace(-math.pi, math.pi, nx, endpoint=False); V = np.stack([np.cos(a)[:, None] * np.cos(o), np.cos(a)[:, None] * np.sin(o), np.repeat(np.sin(a)[:, None], nx, 1)], -1).reshape(-1, 3) * r
    i, j = np.meshgrid(np.arange(ny), np.arange(nx), indexing='ij'); q = np.stack([i * nx + j, i * nx + (j + 1) % nx, (i + 1) * nx + (j + 1) % nx, (i + 1) * nx + j], -1).reshape(-1, 4); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(len(q)) * 4); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.materials.append(m); me.update(); return link(bpy.data.objects.new(name, me))

# ---------- Stoffe der Erde ----------
ZN = ku(*ZA[:2]); ZR, ZU = achsen(ZN, ZA[2]); ZX, ZY = ZB / FX, ZH / FY
class Erde:
    """gemeinsame Rechnung für Boden und Wolken: Lage, Karten, Dunst; pix = Brennweite in Bildpunkten"""
    def __init__(s, k, pix, licht):
        s.k = k; g = k.N.new('ShaderNodeNewGeometry'); s.P = g.outputs['Position']; s.I = g.outputs['Incoming']; s.n = k.v('NORMALIZE', s.P); x, y, z = k.teil(s.n); lo = k.mul(k.m('ARCTAN2', y, x), 57.29578); la = k.mul(k.m('ARCSINE', z), 57.29578)
        s.uw = k.vek(k.fma(lo, 1 / 360, .5), k.fma(la, 1 / 180, .5)); s.uc = k.vek(k.mul(k.sub(lo, LO0), 1 / (LO1 - LO0)), k.mul(k.sub(la, LA0), 1 / (LA1 - LA0)))
        rand = lambda v, a, b, w: k.mul(k.st(a, a + w, v), k.st(b, b - w, v)); s.im = k.mul(rand(lo, LO0, LO1, 3.), rand(la, LA0, LA1, 3.))      # 1 im Ausschnitt, weicher Rand
        cd = k.N.new('ShaderNodeCameraData'); s.d = cd.outputs['View Distance']; s.cos = k.m('MAXIMUM', k.v('DOT_PRODUCT', s.n, s.I), .02); fuss = k.m('DIVIDE', k.mul(s.d, 1 / pix), k.m('SQRT', k.m('MAXIMUM', s.cos, .12))); s.fuss = fuss      # Größe eines Bildpunkts am Boden
        s.st = lambda px: k.m('LOGARITHM', k.mul(fuss, px), 2.); s.licht = licht
        zx, zy, zz = k.v('DOT_PRODUCT', s.n, tuple(ZR * R)), k.v('DOT_PRODUCT', s.n, tuple(ZU * R)), k.v('DOT_PRODUCT', s.n, tuple(ZN)); s.vorn = k.st(.5, .6, zz); s.zx, s.zy = zx, zy; s.uz = k.vek(k.fma(zx, 1 / ZX, .5), k.fma(zy, 1 / ZY, .5))
    def dunst(s, sonne, kraft):
        """Lufthülle vor der Scheibe: zum Rand hin dichter, nachts blau, zur Sonne hin hell"""
        k = s.k; b = k.v('LENGTH', k.v('CROSS_PRODUCT', s.P, s.I)); w = k.m('SQRT', k.m('MAXIMUM', k.sub(1., k.pot(k.mul(b, 1 / 10.02), 2.)), .0009)); g = k.mul(k.m('MINIMUM', k.sub(k.m('DIVIDE', 1., w), 1.), 9.), k.st(0., 1.6, s.d)); sn = k.v('DOT_PRODUCT', s.n, sonne)
        nacht = k.farbe((.0009, .0026, .0068), g); daemm = k.farbe((.030, .075, .16), k.mul(g, k.pot(k.st(-.30, .10, sn), 2.2))); rot = k.farbe((.30, .11, .030), k.mul(g, k.pot(k.st(-.17, .02, sn), 2.))); return k.farbe(k.plus(nacht, daemm, rot), kraft)
def m_boden(pix, V):
    m, k = stoff('n1_boden'); sonne, mond = V(k, 'sonne'), V(k, 'mond'); e = Erde(k, pix, None); W_ = k.wert
    l0 = k.farbe(k.bild(lade('licht'), e.uc).outputs[0], 6.); l1 = k.farbe(k.bild(lade('licht_m'), e.uc).outputs[0], 6.); l2 = k.farbe(k.bild(lade('welt_licht'), e.uw).outputs[0], 4.); q = e.st(62 * 5.73)
    li = k.mix(k.st(.2, 2.2, q), l0, l1); li = k.mix(k.st(2., 4.2, q), li, l2); li = k.mix(e.im, l2, li)
    cn = ku(*CC[:2]); cr, cu = achsen(cn, 0.); cx, cy = k.v('DOT_PRODUCT', e.n, tuple(cr * R)), k.v('DOT_PRODUCT', e.n, tuple(cu * R)); cz = k.v('DOT_PRODUCT', e.n, tuple(cn)); h = CC[2]; uc = k.vek(k.fma(cx, .5 / h, .5), k.fma(cy, .5 / h, .5)); q = e.st(1024 / h)
    f = k.mul(k.mul(k.st(h, h * .70, k.m('ABSOLUTE', cx)), k.st(h, h * .70, k.m('ABSOLUTE', cy))), k.mul(k.st(.8, .9, cz), k.st(4.2, 1.6, q))); li = k.mix(f, li, k.farbe(k.bild(lade('caracas'), uc, 'CLIP').outputs[0], 9.))
    q = e.st(4096 / ZX); z0 = k.farbe(k.bild(lade('zahl'), e.uz, 'CLIP').outputs[0], 9.); z1 = k.farbe(k.bild(lade('zahl_m'), e.uz, 'CLIP').outputs[0], 9.); zg = k.farbe(k.bild(lade('zahl_g'), e.uz, 'CLIP').outputs[0], 3.); za = k.mul(W_('zahl', 1.), e.vorn); z = k.farbe(k.plus(k.mix(k.st(.2, 2.4, q), z0, z1), k.farbe(zg, .10)), za)
    g0 = k.teil(k.bild(lade('grund', True), e.uc).outputs[0]); g1 = k.teil(k.bild(lade('welt', True), e.uw).outputs[0]); land = k.fma(k.sub(g0[0], g1[0]), e.im, g1[0]); ma = k.st(.06, .15, land)
    mo = k.m('MAXIMUM', k.v('DOT_PRODUCT', e.n, mond), 0.); mo = k.fma(mo, .8, .2); refl = k.v('REFLECT', k.farbe(e.I, -1.), e.n); gl = k.m('MAXIMUM', k.v('DOT_PRODUCT', refl, mond), 0.)
    boden = k.mix(ma, k.farbe((.0016, .0036, .0085), 1.), k.farbe((.040, .046, .058), k.pot(land, 1.5))); boden = k.farbe(boden, mo); glanz = k.farbe((.55, .75, 1.), k.mul(k.sub(1., ma), k.add(k.mul(k.pot(gl, 260.), .030), k.mul(k.pot(gl, 26.), .0085))))
    sn = k.v('DOT_PRODUCT', e.n, sonne); tag = k.farbe(k.mix(ma, (.010, .028, .07), k.farbe((.50, .40, .28), land)), k.mul(k.st(-.04, .30, sn), 2.2)); nacht = k.st(.06, -.10, sn)
    r = k.plus(boden, glanz, tag, k.farbe(k.plus(k.farbe(li, W_('staedte', 1.)), z), nacht), e.dunst(sonne, W_('dunst', 1.))); aus(k, r); return m
def m_wolken(pix, V):
    m, k = stoff('n1_wolken'); sonne, mond = V(k, 'sonne'), V(k, 'mond'); e = Erde(k, pix, None); W_ = k.wert
    g0 = k.teil(k.bild(lade('grund', True), e.uc).outputs[0]); g1 = k.teil(k.bild(lade('welt', True), e.uw).outputs[0]); a = k.fma(k.sub(g0[1], g1[1]), e.im, g1[1]); re = k.fma(k.sub(g0[2], .6), e.im, .6)
    r2 = k.add(k.pot(k.m('ABSOLUTE', k.mul(e.zx, 1 / 1.75)), 2.6), k.pot(k.m('ABSOLUTE', k.mul(k.add(e.zy, .1), 1 / 1.35)), 2.6)); a = k.mul(a, k.mix(e.vorn, 1., k.st(.45, 1.9, r2, .30, 1.)) if False else k.sub(1., k.mul(e.vorn, k.st(1.9, .45, r2, 0., .66))))
    a = k.mul(k.pot(k.st(.06, .95, a), .85), .94); a = k.mul(a, k.st(.012, .10, e.d))
    glow = k.farbe(k.bild(lade('welt_licht'), e.uw).outputs[0], 4. * .34); glow = k.plus(glow, k.farbe(k.farbe(k.bild(lade('licht_m'), e.uc).outputs[0], 6. * .10), e.im)); zg = k.farbe(k.bild(lade('zahl_g'), e.uz, 'CLIP').outputs[0], 3. * .62); glow = k.plus(glow, k.farbe(zg, k.mul(W_('zahl', 1.), e.vorn)))
    mo = k.fma(k.m('MAXIMUM', k.v('DOT_PRODUCT', e.n, mond), 0.), .85, .15); sn = k.v('DOT_PRODUCT', e.n, sonne); hell = k.farbe((.040, .052, .076), k.mul(mo, k.fma(re, 1.3, .25))); abend = k.farbe((1.5, .52, .17), k.mul(k.mul(k.st(-.13, .0, sn), k.st(.22, .02, sn)), k.fma(re, 1.2, .2))); tag = k.farbe((1.5, 1.38, 1.25), k.mul(k.st(-.02, .28, sn), k.fma(re, .9, .3)))
    r = k.plus(hell, k.farbe(glow, k.fma(re, .8, .5)), k.farbe(abend, .8), tag, e.dunst(sonne, W_('dunst', 1.))); aus(k, r, a); return m
def m_luft(V):
    """Saum der Lufthülle: nur die Rückseite der Schale leuchtet, gerechnet über die Höhe, in der der Blick die Luft streift"""
    m, k = stoff('n1_luft'); sonne = V(k, 'sonne'); g = k.N.new('ShaderNodeNewGeometry'); P_, I = g.outputs['Position'], g.outputs['Incoming']; b = k.v('LENGTH', k.v('CROSS_PRODUCT', P_, I)); T = k.v('NORMALIZE', k.v('SUBTRACT', P_, k.farbe(I, k.v('DOT_PRODUCT', P_, I)))); s = k.v('DOT_PRODUCT', T, sonne); h = k.m('MAXIMUM', k.sub(b, 10.), 0.); ex = lambda H_: k.exp(k.mul(h, -1 / H_))
    nacht = k.plus(k.farbe((.010, .034, .105), ex(.055)), k.farbe((.004, .013, .050), ex(.15)), k.farbe((.0050, .0105, .0052), k.exp(k.mul(k.pot(k.mul(k.sub(h, .165), 1 / .020), 2.), -1.))))
    dm = k.pot(k.st(-.42, .06, s), 2.6); ro = k.pot(k.st(-.30, .0, s), 2.4); r = k.plus(nacht, k.farbe((2.6, .80, .16), k.mul(ex(.030), ro)), k.farbe((.55, .85, 1.25), k.mul(ex(.075), k.mul(dm, 1.7))), k.farbe((.05, .20, .75), k.mul(ex(.17), k.mul(dm, 1.1))))
    aus(k, k.farbe(r, k.mul(g.outputs['Backfacing'], k.mul(k.st(.62, .40, h), k.wert('luft', 1.)))), plus=True); return m
def sterne(f):
    g = np.random.default_rng(7); n = 2600; v = g.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; gr = np.clip(g.lognormal(-.25, .45, n), .5, 2.4) * 300 / f * .62; V, F = [], []; far = g.integers(0, 3, n)
    m, k = stoff('n1_sterne'); a = k.N.new('ShaderNodeAttribute'); a.attribute_name = 'hell'; aus(k, k.farbe(a.outputs['Color'], k.wert('sterne', 1.)), plus=False)
    for i in range(n): p = Vector(v[i]) * 300; x = p.orthogonal().normalized(); y = p.normalized().cross(x); V += [p + x * gr[i], p + y * gr[i], p - x * gr[i], p - y * gr[i]]; F.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
    o = netzob('n1_sterne', V, F, m); c = o.data.color_attributes.new('hell', 'FLOAT_COLOR', 'POINT'); f_a = np.array([(.75, .86, 1.), (1., .93, .82), (1., 1., 1.)])[far] * np.clip(g.lognormal(-1.5, 1.05, n), .03, 3.)[:, None]; c.data.foreach_set('color', np.concatenate([np.repeat(f_a, 4, 0), np.ones((4 * n, 1))], 1).astype(np.float32).ravel()); return o
def m_nadel():
    """Lichtnadel: Kern und zarter Hof quer, nach oben auslaufend"""
    m, k = stoff('n1_nadel'); tc = k.N.new('ShaderNodeTexCoord'); x, _, z = k.teil(tc.outputs['Object']); ob = k.N.new('ShaderNodeObjectInfo').outputs['Color']; kr = k.teil(ob)[0]; q = k.m('ABSOLUTE', x)
    kern = k.exp(k.mul(k.pot(k.mul(q, 1 / .045), 2.), -1.)); hof = k.exp(k.mul(k.pot(k.mul(q, 1 / .30), 1.4), -1.)); hof = k.mul(hof, k.st(1., .55, q)); lauf = k.mul(k.pot(k.sub(1., k.m('MINIMUM', z, 1.)), 1.5), k.st(0., .015, z)); r = k.plus(k.farbe((1., .95, .86), k.mul(kern, 5.5)), k.farbe((.62, .78, 1.), k.mul(hof, .20))); aus(k, k.farbe(r, k.mul(lauf, kr)), plus=True); return m
def m_fuss():
    m, k = stoff('n1_fuss'); tc = k.N.new('ShaderNodeTexCoord'); r = k.v('LENGTH', tc.outputs['Object']); kr = k.teil(k.N.new('ShaderNodeObjectInfo').outputs['Color'])[0]; a = k.plus(k.farbe((1., .95, .86), k.mul(k.exp(k.mul(k.pot(k.mul(r, 1 / .085), 2.), -1.)), 7.)), k.farbe((.85, .88, 1.), k.mul(k.exp(k.mul(r, -1 / .13)), .42))); aus(k, k.farbe(a, k.mul(kr, k.st(1., .6, r))), plus=True); return m
def m_sonne():
    """Blendlicht der aufgehenden Sonne: Kern, Hof und ein feiner waagerechter Zug, keine Linsenringe"""
    m, k = stoff('n1_sonne'); tc = k.N.new('ShaderNodeTexCoord'); x, y, _ = k.teil(tc.outputs['Object']); r = k.v('LENGTH', k.vek(x, y, 0.)); s = k.wert('sonne', 0.); v = k.wert('vor', 0.)
    kern = k.farbe((1., .90, .74), k.mul(k.exp(k.mul(k.pot(k.mul(r, 1 / .0125), 2.), -1.)), 160.)); hof = k.farbe((1., .62, .30), k.m('DIVIDE', .0011, k.add(k.pot(r, 2.), .0010))); weit = k.farbe((1., .42, .14), k.mul(k.exp(k.mul(r, -1 / .20)), .20)); zug = k.farbe((1., .66, .38), k.mul(k.mul(k.exp(k.mul(k.m('ABSOLUTE', y), -1 / .0030)), k.exp(k.mul(k.m('ABSOLUTE', x), -1 / .13))), 2.4)); rand = k.st(1.4, .7, r)
    vor = k.farbe((1., .45, .15), k.mul(k.exp(k.mul(r, -1 / .10)), .8)); aus(k, k.farbe(k.plus(k.farbe(k.plus(kern, hof, weit, zug), s), k.farbe(vor, v)), rand), plus=True); return m

# ---------- Tafel und Wolkenschleier vor der Kamera ----------
def leer(name): im = bpy.data.images.get(name) or bpy.data.images.new(name, 4, 4, float_buffer=True); return im
def farbton(key):
    """stark geglättetes, kleines Szenenbild: daraus nehmen die Wolken ihre Farbe"""
    n = 'n1_ton_' + os.path.basename(key)
    if n in bpy.data.images: return bpy.data.images[n]
    q = bildtextur(key); w, h = q.size; b = np.empty(w * h * 4, np.float32); q.pixels.foreach_get(b); b = b.reshape(h, w, 4)[..., :3]; b = np.minimum(b, np.percentile(b, 97)); b = np.stack([gaussian_filter(b[..., c], h / 14, mode='nearest') for c in range(3)], -1)[h // 72::h // 36, w // 40::w // 20]; H_, W_ = b.shape[:2]
    im = bpy.data.images.new(n, W_, H_, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.concatenate([b, np.ones((H_, W_, 1), np.float32)], 2).ravel()); im.update(); return im
def tafel(name):
    """Szenenbild, dreimal so groß wie der Bildausschnitt, außerhalb gespiegelt (Rand nur hinter Wolken)"""
    m, k = stoff(name); uv = k.N.new('ShaderNodeUVMap').outputs[0]; t = k.bild(leer('n1_leer'), uv, 'MIRROR', 'Cubic'); t.name = 'BILD'; aus(k, t.outputs[0], k.wert('auf', 0.)); b = 9 / 16
    return netzob(name, [(-1.5 * b, -1.5, 0), (1.5 * b, -1.5, 0), (1.5 * b, 1.5, 0), (-1.5 * b, 1.5, 0)], [(0, 1, 2, 3)], m, [(-1, -1), (2, -1), (2, 2), (-1, 2)]), m
SCH = [(0, (.13, .41), .55, .3), (2, (.62, .17), .80, 1.9), (0, (.37, .83), 1.15, 4.1)]      # Schleier: Kanal, Versatz, Kachelmaß, Drehung
def schleier(i):
    m, k = stoff(f'n1_schleier{i}'); ka, of, mass, dr = SCH[i]; tc = k.N.new('ShaderNodeTexCoord'); x, y, _ = k.teil(tc.outputs['Object']); c, s = math.cos(dr), math.sin(dr); uv = k.vek(k.fma(k.fma(x, c, k.mul(y, -s)), mass, of[0]), k.fma(k.fma(x, s, k.mul(y, c)), mass, of[1])); T = k.teil(k.bild(lade('schleier', True), uv, 'REPEAT').outputs[0])
    w = tc.outputs['Window']; wx, wy, _ = k.teil(w); r = k.v('LENGTH', k.vek(k.mul(k.sub(wx, .5), .72), k.sub(wy, .53), 0.)); deck = k.wert('deck', -1.); a = k.st(1., 1.55, k.add(k.add(T[ka], deck), k.mul(k.sub(r, .3), k.wert('rand', .9))))
    A, B = k.bild(leer('n1_leer'), w), k.bild(leer('n1_leer'), w); A.name, B.name = 'VON', 'NACH'; A.interpolation = B.interpolation = 'Cubic'; ton = k.mix(k.wert('hin', 0.), A.outputs[0], B.outputs[0]); hell = k.fma(T[1], 1.25, .42); nacht = (.030, .041, .064)
    f = k.farbe(k.mix(k.wert('ton', 0.), nacht, k.farbe(ton, 1.12)), k.mul(hell, k.wert('licht', 1.))); aus(k, f, a); q = 3.2; o = netzob(f'n1_schleier{i}', [(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [(0, 1, 2, 3)], m); return o, m

# ---------- Kamera ----------
def schau(la, lo, D_, neig, az, linse=26., hoeh=0.):
    """Kamera, die auf einen Ort am Boden schaut: Entfernung D_, Neigung gegen die Senkrechte, Richtung az im Bild oben; hoeh = Anteil der halben Bildhöhe, um den der Ort über der Mitte liegt"""
    n = ku(la, lo) if not isinstance(la, Vector) else la; r, f = achsen(n, az); a = math.radians(neig); v = f * math.sin(a) - n * math.cos(a); p = n * R - v * D_; up = f * math.cos(a) + n * math.sin(a); b = math.atan(hoeh * 18 / linse); v2 = v * math.cos(b) - up * math.sin(b); return p, v2, (up * math.cos(b) + v * math.sin(b)), linse
def weg(keys, t):
    """weiche Fahrt durch Schlüsselstellungen (t, Breite, Länge, Entfernung, Neigung, Richtung, Linse, Höhe im Bild)"""
    q = lambda a: tuple(spline([(k[0], tuple(b)) for k, b in zip(keys, [k_[i:i + 3] for k_ in keys])], t) for i in a); (la, lo, D_), (ne, az, li) = q((1, 4)); ho = spline([(k[0], (k[7], 0, 0)) for k in keys], t)[0]; return la, lo, math.exp(D_), ne, az, li, ho

# ---------- Ablauf ----------
ORT = {k: (a, b) for k, a, b in ORTE}; ORT.update(zapf=(52.5, 13.4), april=(28.6, -80.6), kerzen=(51.4, 12.2), laden=(50.1, 8.7))
WECHSEL = [(B0, B1, 'berlin', 'februar')]                   # Baukasten: (Beginn, Ende, von, nach); Orte aus ORT, Wolkenfarben aus den Szenenbildern
FA = [(-.9, 37.4, -25.0, math.log(3.95), 52., 60., 26., -.16), (0., 37.2, -25.5, math.log(4.45), 50.5, 62., 26., -.15), (1.3, 36.6, -26.0, math.log(6.7), 42., 64., 26., -.05), (2.6, 35.0, -26.5, math.log(12.6), 20., 67., 26., .09), (3.7, 34.2, -26.0, math.log(16.0), 9.5, 68., 26., .145), (5.45, 34.0, -25.0, math.log(16.9), 7., 70., 26., .15)]
ZUENDUNG = 2.45, .145                                       # erste Lichtnadel, Abstand
AUS_ = 'mai'                                                # dieser Ort erlischt bei „vergessen“
T0, T1 = 5.45, 6.55
def flug_a(t):
    """Sturzflug auf Caracas: der Ort bleibt im Bild stehen und rückt zur Mitte, die Entfernung fällt gleichmäßig im Verhältnis"""
    k0 = weg(FA, T0); x = cl((t - T0) / 1.02); u = x * x * x * (x * (x * 6 - 15) + 10) * .55 + .45 * (1 - (1 - x ** 2.2) ** 1.6); D0, D1 = k0[2], .30; D_ = math.exp(lerp(math.log(D0), math.log(D1), u)); w = 1 - (1 - (D0 - D_) / (D0 - D1)) * (1 - ss(0, .72, u)); a = ku(k0[0], k0[1]); b = ku(*ORT['januar']); n = a.slerp(b, w) if w < 1 else b
    return schau(n, 0, D_, lerp(k0[3], 24., ss(0, 1, u)), lerp(k0[4], 24., ss(0, 1, u)), 26., lerp(k0[6], 0., ss(0, .8, u)))
def flug_b(x, von, nach):
    """Bogen über die Erde von Ort zu Ort: hoch, hinüber, hinunter; im Bild überall gleich schnell"""
    a, b = ku(*ORT[von]), ku(*ORT[nach]); w = a.angle(b); Dm = cl(w * 15.5, 2.4, 15.); u = ss(.16, .84, x); DD = lambda q: math.exp(lerp(math.log(.85), math.log(Dm), math.sin(math.pi * q) ** .85 if 0 < q < 1 else 0.)); S_ = [DD((i + .5) / 200) for i in range(200)]; g = u * 200; i = int(min(g, 199)); k = (sum(S_[:i]) + S_[i] * (g - i)) / sum(S_)
    n = a.slerp(b, k) if w > 1e-4 else a; o, nn = achsen(a.slerp(b, .5), 0.); d = b - a; az = math.degrees(math.atan2(-d.dot(o), -d.dot(nn))); az = (az + 180) % 360 - 180; az = cl(az * .55, -34, 34); return schau(n, 0, DD(u), 6 + 20 * math.sin(math.pi * u), az, 26., 0.)
def sonnenstand(kam, hoehe, seite):
    """Richtung zur Sonne: hoehe = Grad über dem Erdrand, wie die Kamera ihn sieht; seite = Lage am Rand (Bogenmaß von der Bildmitte)"""
    p, v, u, _ = kam; d = -p.normalized(); f = (u - d * u.dot(d)).normalized(); r = d.cross(f); a = math.asin(min(1., R / p.length)) + math.radians(hoehe); q = f * math.cos(seite) + r * math.sin(seite); return d * math.cos(a) + q * math.sin(a)

def build(w, h, spp):
    karten(); s = reset(w, h, spp, 25); c = s.cycles; c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 0; c.diffuse_bounces = c.glossy_bounces = c.transmission_bounces = 0; c.transparent_max_bounces = 40; c.use_light_tree = False; world(None, 0., color='#000000'); cam = camera(26.); cam.data.clip_end = 900.; pix = h * 26 / 36; vals = [(cam.data, 'lens')]; RI = {'sonne': [], 'mond': []}
    def V(k, name): n = k.N.new('ShaderNodeCombineXYZ'); n.name = name; RI[name].append(n); vals.extend((q, 'default_value') for q in n.inputs); return n.outputs[0]
    def reg(m, name): q = m.node_tree.nodes[name].outputs[0]; vals.append((q, 'default_value')); return q
    mb, mw, ml = m_boden(pix, V), m_wolken(pix, V), m_luft(V); kugel('n1_boden', R, mb); kugel('n1_wolken', R + .020, mw); kugel('n1_luft', 10.7, ml, 180, 90); ST = sterne(pix); dunst = [reg(mb, 'dunst'), reg(mw, 'dunst')]
    mn, mf, ms = m_nadel(), m_fuss(), m_sonne(); NA = []; ring = [(math.cos(a), math.sin(a), 0) for a in np.linspace(0, TAU, 33)[:-1]]
    for i, (n, la, lo) in enumerate(ORTE): a = netzob('n1_nadel_' + n, [(-1, 0, 0), (1, 0, 0), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], mn); b = netzob('n1_fuss_' + n, ring, [tuple(range(32))], mf); a.rotation_mode = b.rotation_mode = 'QUATERNION'; NA.append((n, ku(la, lo), a, b, i)); vals += [(a, 'color'), (b, 'color')]
    so = netzob('n1_sonne', [(-1.5, -1.5, 0), (1.5, -1.5, 0), (1.5, 1.5, 0), (-1.5, 1.5, 0)], [(0, 1, 2, 3)], ms); so.rotation_mode = 'QUATERNION'; sk, sv = reg(ms, 'sonne'), reg(ms, 'vor')
    TA = [tafel('n1_tafel_von'), tafel('n1_tafel_nach')]; TR = [reg(m, 'auf') for _, m in TA]; SL = [schleier(i) for i in range(3)]; SR = [{n: reg(m, n) for n in ('deck', 'rand', 'hin', 'ton', 'licht')} for _, m in SL]; DT = .150, .145; DS = .135, .120, .105
    for o, _ in TA + SL: o.parent = cam
    stand = {}
    def bilder(von, nach):
        for (o, m), k in zip(TA, (von, nach)):
            if k: m.node_tree.nodes['BILD'].image = bildtextur(k)
        for _, m in SL:
            for n, k in (('VON', von), ('NACH', nach)):
                if k: m.node_tree.nodes[n].image = farbton(k)
    def vor(t):
        """Bilder wechseln und Verdecktes ausblenden; greift nur, wenn nichts davon zu sehen ist"""
        x = next((q for q in WECHSEL if q[0] - .5 <= t <= q[1] + .5), (T0, T1, None, 'januar'))[2:]
        if stand.get('b') != x: bilder(*x); stand['b'] = x
        for (o, _), q in zip(TA, TR): o.hide_render = q.default_value <= 0.
        for (o, _), q in zip(SL, SR): o.hide_render = q['deck'].default_value <= -.9
        so.hide_render = sk.default_value <= 0 and sv.default_value <= 0
        for *_, a, b, i in NA: a.hide_render = b.hide_render = a.color[0] <= 0
    def stelle(k): blick(cam, k[0], k[0] + k[1], k[2], k[3])
    def setz(name, v):
        for n in RI[name]:
            for q, x in zip(n.inputs, v): q.default_value = x
    def nadeln(k, kr):
        """kr[Name] = (Helligkeit, Höhe 0 … 1)"""
        for n, d, a, b, i in NA:
            hl, ho = kr.get(n, (0., 0.)); p = d * (R + .004); z = k[0] - p; l = z.length; nah = ss(.9, 3.2, l); x = d.cross(z); x = x.normalized() if x.length > 1e-5 else d.orthogonal().normalized(); a.location = p; a.rotation_quaternion = Matrix((x, d.cross(x), d)).transposed().to_quaternion(); a.scale = (l * .0250, 1, max(1e-4, 1.75 * ho * (1 + .05 * math.sin(i * 2.4)))); a.color = (hl * nah, 0, 0, 1)
            b.location = p + z.normalized() * min(.12, l * .1); b.rotation_quaternion = cam.rotation_quaternion; b.scale = (l * .032,) * 3; b.color = (hl * nah, 0, 0, 1)
    def vorhang(auf, groesse, deck, gr, hin, ton, licht):
        H_ = 36. / cam.data.lens
        for (o, _), q, d, a, g in zip(TA, TR, DT, auf, groesse): o.location = (0, 0, -d); o.scale = (d * H_ * g, d * H_ * g, 1); q.default_value = a
        for i, ((o, _), q, d) in enumerate(zip(SL, SR, DS)): o.location = (0, 0, -d); g = gr[i]; o.scale = (d * H_ * g, d * H_ * g, 1); q['deck'].default_value = deck[i]; q['hin'].default_value = hin; q['ton'].default_value = ton; q['licht'].default_value = licht
    def auftritt(x):
        """hinunter durch die Wolke ins Szenenbild, x 0 … 1: (Deckung je Schleier, Größe je Schleier, Tafel an, Tafelgröße, Tonanteil)"""
        d = [lerp(-1., 1.25, ss(a, b, x)) - lerp(0., 2.25, ss(c_, e, x)) for a, b, c_, e in ((.20, .52, .60, .99), (.06, .46, .54, .93), (.0, .42, .50, .86))]; z = ss(0, 1, x) * .5 + .5 * (1 - (1 - x) ** 2.2); return d, [math.exp(lerp(math.log(a), math.log(b), z)) for a, b in ((.55, 1.7), (.62, 2.6), (.75, 4.2))], ss(.47, .54, x), lerp(.80, 1., 1 - (1 - cl((x - .4) / .6)) ** 2.6), ss(.18, .50, x)
    def pose(t):
        w_ = next((q for q in WECHSEL if q[0] - .5 <= t <= q[1] + .5), None)
        if w_ is None:                                      # Einstieg
            k = schau(*weg(FA, t)) if t < T0 else flug_a(t); stelle(k); hoe = -15. + 15.2 * (1 - (1 - cl(t / 2.15)) ** 1.9) + .55 * ss(2.0, 5.4, t); sn = sonnenstand(k if t < T0 else schau(*weg(FA, T0)), hoe, .47); setz('sonne', sn); setz('mond', ku(24, -58)); tief = ss(T0, T0 + .55, t)
            vis = ss(-.15, .45, hoe) * (1 - tief); sk.default_value = vis * (.50 + .25 * ss(2.2, 5.2, t)); sv.default_value = .55 * ss(-7., 0., hoe) * (1 - tief); so.location = k[0] + sn * .4; so.rotation_quaternion = cam.rotation_quaternion; so.scale = (.32, .32, .32); kr = {}
            for n, d, a, b, i in NA:
                q = t - ZUENDUNG[0] - ZUENDUNG[1] * i; ho = 1 - (1 - cl(q / .55)) ** 3; hl = (ss(0, .10, q) * (1 + 1.3 * math.exp(-max(q, 0) * 7.))) if q > 0 else 0.
                if n == AUS_ and t > 4.98: f = t - 4.98; fl = lerp(1., .28, ss(0, .05, f)) if f < .07 else lerp(.28, .95, ss(.07, .11, f)) if f < .14 else lerp(.95, .0, ss(.14, .44, f)); hl *= fl; ho *= 1 - .96 * ss(.16, .44, f)
                kr[n] = (hl, ho)
            nadeln(k, kr); x = cl((t - 6.02) / (T1 - 6.02)); de, gr, an, tg, ton = auftritt(x); vorhang((0., an), (1., tg), de if x > 0 else (-1.,) * 3, gr, 1., ton, 1.)
        else:                                               # Wechsel von Monat zu Monat
            t0, t1, von, nach = w_; x = cl((t - t0) / (t1 - t0)); k = flug_b(x, von, nach); stelle(k); mi = flug_b(.5, von, nach); setz('sonne', sonnenstand(mi, -4.5, .45)); setz('mond', (ku(*ORT[von]) + ku(*ORT[nach]) + Vector((0, 0, -.9))).normalized()); sk.default_value = sv.default_value = 0.; nadeln(k, {von: (.55, 1.), nach: (1.25, 1.)} if ORT[von] != ORT[nach] else {nach: (1., 1.)})
            A = .40; z = x < .5; q = (1 - x / A) if z else (x - (1 - A)) / A; q = cl(q); de, gr, an, tg, ton = auftritt(q); vorhang((an, 0.) if z else (0., an), (tg, tg), de if q > 0 else (-1.,) * 3, gr, 0. if z else 1., ton, 1.)
    pose(0); vor(0); sammeln(pose, [], [cam, so] + [q for _, _, a, b, _ in NA for q in (a, b)] + [o for o, _ in TA + SL], vals); pose.vor = vor; return pose
if __name__ == '__main__': karten()
