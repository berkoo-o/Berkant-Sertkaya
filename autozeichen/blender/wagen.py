# Rotes Auto für „6 Geheimzeichen an deinem Auto“: frei erfundener Kompaktwagen, 4,17 × 1,78 × 1,48 m. Nullpunkt Mitte am Boden, Front +y, rechts +x, oben z, Meter. Ohne Räder, ohne hinteres Kennzeichen, ohne Tankklappe.
# Aufruf:  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python autozeichen/blender/wagen.py -- [grob] [bild=<ordner>] [blick=heck,rechts,seite,front,rad]
# Die Außenhaut ist ein glattes Abstandsfeld (Seite, Heck, Front, Oberseite, Kabine, mit krümmungsstetigen Rundungen). Jedes Blechteil wird aus dieser Haut geschnitten (Umriss in einer Karte, Netz per Delaunay, Normalen aus dem Feld),
# bekommt eine Fase und eine Tiefe: dadurch echte Spaltmaße ohne Beulen. Die Seitenscheiben liegen genau auf oben() aus src/auto.js (eis.js legt dort die Eisblumen auf).
import bpy, math, sys, os, json, time
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
HIER = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(os.path.dirname(HIER), 'modelle'); PI = math.pi; T0 = time.time()
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; GROB = 'grob' in ARG; OPT = dict(a.split('=', 1) for a in ARG if '=' in a); FEIN = 1.6 if GROB else 1.
A_ = np.array
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mi(a, b, t): return a + (b - a) * t
class Sp:                                                        # natürliche kubische Kurve (krümmungsstetig), außen gerade weiter
    def __init__(s, P):
        P = sorted(P); s.x = A_([p[0] for p in P], float); s.y = A_([p[1] for p in P], float); n = len(P); h = np.diff(s.x); M = np.eye(n); r = np.zeros(n)
        for i in range(1, n - 1): M[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; r[i] = 6 * ((s.y[i + 1] - s.y[i]) / h[i] - (s.y[i] - s.y[i - 1]) / h[i - 1])
        s.m = np.linalg.solve(M, r); s.h = h
        s.a = (s.y[1] - s.y[0]) / h[0] - h[0] * s.m[1] / 6; s.b = (s.y[-1] - s.y[-2]) / h[-1] + h[-1] * s.m[-2] / 6
    def __call__(s, t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(s.x, t) - 1, 0, len(s.h) - 1); h = s.h[i]; a = (s.x[i + 1] - t) / h; b = 1 - a
        v = a * s.y[i] + b * s.y[i + 1] + ((a ** 3 - a) * s.m[i] + (b ** 3 - b) * s.m[i + 1]) * h * h / 6
        return np.where(t < s.x[0], s.y[0] + s.a * (t - s.x[0]), np.where(t > s.x[-1], s.y[-1] + s.b * (t - s.x[-1]), v))
def kurve(P):                                                    # wie kurve() in auto.js
    P = A_(P, float)
    def f(x): x = np.asarray(x, float); i = np.clip(np.searchsorted(P[:, 0], x) - 1, 0, len(P) - 2); return mi(P[i, 1], P[i + 1, 1], ss(P[i, 0], P[i + 1, 0], x))
    return f
def rmax(a, b, r, p=2.5): return np.minimum(np.maximum(a, b), -r) + (np.maximum(a + r, 0) ** p + np.maximum(b + r, 0) ** p) ** (1 / p)     # Schnitt mit krümmungsstetiger Rundung
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4

# ==================== Außenhaut ====================
R = .318; YV, YH = 1.29, -1.27; RA = .364                         # Radmitten, Radhausausschnitt
BREIT = Sp([(-2.2, .838), (-1.75, .866), (-1.27, .877), (-.7, .868), (0, .861), (.6, .865), (1.29, .877), (1.75, .864), (2.2, .83)])
SICKE = Sp([(-2.1, .876), (-1.27, .846), (-.4, .818), (.5, .802), (1.29, .796), (1.9, .765)]); UNTEN = Sp([(-.95, .475), (-.4, .435), (.3, .385), (.95, .345)])
def seite_x(y, z):
    h = z - SICKE(y); q = np.sqrt(h * h + .0035 ** 2) - .0035; amp = mi(1., .45, ss(1.35, 1.95, y)) * mi(1., .6, ss(-1.6, -2.0, y)); u = np.maximum(h, 0)
    x = BREIT(y) - .019 * amp * (1 - np.exp(-q / .055)) - .75 * u * u
    x = x + .010 * np.exp(-((y + 1.30) / .42) ** 2) * ss(.62, .80, z)                                                                      # Hüfte über dem Hinterrad
    g = z - UNTEN(y); w = ss(-.93, -.62, y) * ss(.95, .62, y); k = .5 - .5 * g / np.sqrt(g * g + .011 ** 2); x = x + .021 * w * k * np.exp(-np.maximum(-g, 0) / .11) - .020 * np.exp(-((z - .56) / .13) ** 2) * w * .35   # Lichtkante über dem Schweller
    x = x - .9 * np.maximum(.285 - z, 0) ** 2 * 3.2                                                                                       # unten eingezogen
    for yw in (YV, YH): r = np.hypot(y - yw, z - R); x = x + .0135 * (1 - ss(.385, .50, r)) + .0045 * (1 - ss(.382, .404, r))               # Kotflügel ausgestellt, schmale Lippe am Radlauf
    return x
HECK = Sp([(.12, -1.86), (.20, -1.965), (.28, -2.035), (.36, -2.076), (.44, -2.094), (.52, -2.099), (.565, -2.099), (.592, -2.094), (.612, -2.081), (.65, -2.0785), (.76, -2.070), (.86, -2.061), (.93, -2.060), (.985, -2.056), (1.06, -2.040)])
FRONT = Sp([(.12, 1.90), (.20, 1.985), (.30, 2.040), (.42, 2.070), (.54, 2.080), (.64, 2.072), (.72, 2.045), (.80, 1.99), (.90, 1.90)])
RAND = Sp([(-2.1, .966), (-2.0, .991), (-1.9, 1.001), (-1.6, .994), (-1.0, .966), (-.5, .949), (0, .933), (.5, .915), (.9, .897), (1.3, .866), (1.6, .822), (1.9, .755), (2.1, .69)]); WOELB = Sp([(.5, 0), (.75, .03), (.95, .050), (1.3, .056), (1.7, .050), (2.1, .035)])
def oben_z(x, y):
    a = np.abs(x); z = RAND(y) + WOELB(y) * np.where(y > .5, 1, 0) * (1 - (a / .80) ** 2.3); xc = mi(.47, .36, ss(1.0, 1.95, y)); q = a - xc
    return z + .0075 * ss(.9, 1.15, y) * (.5 - .5 * q / np.sqrt(q * q + .014 ** 2)) * mi(1, .5, ss(1.6, 2.0, y))                            # Haube mit zwei feinen Kanten
def unterbau(x, y, z):
    a = np.abs(x); s = a - seite_x(y, z); h = HECK(z) + .075 * np.maximum((a - .28) / .47, 0) ** 2.4 - y; v = y - FRONT(z) + .115 * np.maximum((a - .05) / .65, 0) ** 2.2
    d = rmax(rmax(s, h, .235), v, .36); t = z - oben_z(x, y); r = mi(mi(.050, .020, ss(-1.72, -1.95, y)), .095, ss(.85, 1.25, y)); return np.maximum(rmax(d, t, r), .138 - z)
HO = kurve([[-2.1, .955], [-1.5, .975], [.7, .905], [1.35, .845], [2.1, .70]])
def lin(P):
    P = A_(P, float)
    def f(x): i = np.clip(np.searchsorted(P[:, 0], x) - 1, 0, len(P) - 2); return P[i, 1] + (P[i + 1, 1] - P[i, 1]) * (x - P[i, 0]) / (P[i + 1, 0] - P[i, 0])
    return f
kB = lin([[0, .795], [.5, .715], [1, .625]]); kV = lin([[0, 1.02], [.5, .50], [1, .045]]); kH = Sp([(0, -2.012), (.5, -1.878), (.8, -1.745), (1, -1.62)]); N_ = 4.9
def zu_f(y, z): u = HO(y) - .015; return (z - u) / (1.375 + .02 * np.cos((y + .7) * 1.4) - u)
def zu_z(y, f): u = HO(y) - .015; return u + (1.375 + .02 * np.cos((y + .7) * 1.4) - u) * f
DACH = Sp([(.55, 1.275), (.25, 1.378), (.0, 1.430), (-.3, 1.460), (-.7, 1.472), (-1.1, 1.462), (-1.5, 1.434), (-1.8, 1.402), (-2.0, 1.375)])
def dach_z(x, y): return DACH(y) - .050 * (np.abs(x) / .6) ** 2.2
def glas(x, y, z):                                                # Kabine: Schleifen von oben() aus auto.js
    f = np.clip(zu_f(y, z), 0, 1.4); A = kB(f) + .02 * np.sin(PI * np.minimum(f, 1)); B = np.where(y > -.62, kV(f) + .62, -.62 - kH(f)); g = ((np.abs(x) / A) ** N_ + (np.abs(y + .62) / np.maximum(B, .05)) ** N_) ** (1 / N_)
    return (g - 1) * A
def kabine(x, y, z): return rmax(glas(x, y, z), z - dach_z(x, y), mi(.065, .10, ss(-.25, .1, y)))
def haut(x, y, z): return smin(unterbau(x, y, z), kabine(x, y, z), .030)

# ==================== Karten: (u, v) → Strahl → Punkt auf dem Feld ====================
def norm(F, P, e=6e-4):
    x, y, z = P.T; g = np.stack([F(x + e, y, z) - F(x - e, y, z), F(x, y + e, z) - F(x, y - e, z), F(x, y, z + e) - F(x, y, z - e)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
class Karte:
    def __init__(s, strahl, inv, weit=1.3): s.strahl, s.inv, s.weit = strahl, inv, weit
    def heben(s, F, uv):
        uv = np.asarray(uv, float).reshape(-1, 2); O, D = s.strahl(uv[:, 0], uv[:, 1]); a = np.zeros(len(uv)); b = np.full(len(uv), s.weit)
        for _ in range(30): m = (a + b) / 2; P = O + D * m[:, None]; i = F(*P.T) < 0; a = np.where(i, m, a); b = np.where(i, b, m)
        return O + D * a[:, None]
def st(*c): return np.stack(np.broadcast_arrays(*[np.atleast_1d(np.asarray(q, float)) for q in c]), 1)
KS = Karte(lambda y, z: (st(0 * y, y, z), st(1 + 0 * y, 0, 0)), lambda P: P[:, [1, 2]])                                                     # Seite
KZ = Karte(lambda x, y: (st(x, y, 0 * x + .5), st(0 * x, 0, 1)), lambda P: P[:, [0, 1]])                                                    # von oben
KR = Karte(lambda x, z: (st(x, 0 * x - .8, z), st(0 * x, -1, 0)), lambda P: P[:, [0, 2]], 1.6)                                               # Heck
KA = Karte(lambda x, z: (st(x, 0 * x + .8, z), st(0 * x, 1, 0)), lambda P: P[:, [0, 2]], 1.6)                                                # Front
FX, FZ, FR = .35, .55, .42                                       # Walze längs y: deckt Seite, Schulter, Säulen und Dachkante ab
KF = Karte(lambda y, v: (st(0 * y + FX, y, 0 * y + FZ), st(np.cos(v / FR), 0 * y, np.sin(v / FR))), lambda P: st(P[:, 1], np.arctan2(P[:, 2] - FZ, P[:, 0] - FX) * FR))
def umlauf(cx, cy, r, vz):                                       # Umlauf um Heck (vz −1) oder Front (vz 1): u = 0 Mitte, dann Ecke, dann Seite; u < 0 linke Hälfte
    q = r * PI / 2
    def strahl(u, z):
        s = np.where(u < 0, -1, 1); a = np.abs(u); w = np.clip((a - cx) / r, 0, PI / 2); O = st(s * np.minimum(a, cx), vz * cy - vz * np.maximum(a - cx - q, 0), z); return O, st(s * np.sin(w), vz * np.cos(w), 0)
    def inv(P):
        s = np.where(P[:, 0] < 0, -1, 1); x = np.abs(P[:, 0]); y = vz * P[:, 1]; w = np.arctan2(np.maximum(x - cx, 0), np.maximum(y - cy, 1e-9)); u = np.where(x <= cx, x, np.where(y >= cy, cx + r * w, cx + q + (cy - y))); return st(s * u, P[:, 2])
    return Karte(strahl, inv, 1.)
KH = umlauf(.50, 1.62, .38, -1); KV = umlauf(.40, 1.52, .46, 1)

# ==================== Linien und Umrisse ====================
def dicht(P, max_):
    P = np.asarray(P, float); o = []
    for a, b in zip(P[:-1], P[1:]): n = max(1, int(math.ceil(np.linalg.norm(b - a) / max_))); o += [a + (b - a) * i / n for i in range(n)]
    return A_(o + [P[-1]])
def bogen(P, n=14):                                              # glatte Kurve durch die Punkte (zentripetale Catmull-Rom)
    P = [A_(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]; t1 = np.linalg.norm(p1 - p0) ** .5 + 1e-9; t2 = t1 + np.linalg.norm(p2 - p1) ** .5 + 1e-9; t3 = t2 + np.linalg.norm(p3 - p2) ** .5 + 1e-9
        for k in range(n + (i == len(P) - 3)):
            t = t1 + (t2 - t1) * k / n; a1 = (t1 - t) / t1 * p0 + t / t1 * p1; a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / t2 * a1 + t / t2 * a2; b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3; o.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return A_(o)
def flaeche2(P): x, y = P.T; return .5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)
def ecken(P, r):                                                 # Vieleck mit gerundeten Ecken; r Zahl oder Liste
    P = np.asarray(P, float); n = len(P); r = [r] * n if np.isscalar(r) else r; o = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; w = math.acos(np.clip(u @ v, -1, 1))
        if r[i] < 1e-6 or w > PI - .02: o.append(b); continue
        d = min(r[i] / math.tan(w / 2), lu * .49, lv * .49); q = d * math.tan(w / 2); m = b + (u + v) / np.linalg.norm(u + v) * (q / math.sin(w / 2)); s, e = b + u * d - m, b + v * d - m; k = max(3, int((PI - w) / .20))
        for j in range(k + 1): t = j / k; p = s * (1 - t) + e * t; o.append(m + p / np.linalg.norm(p) * q)
    return A_(o)
def sauber(P, e=8e-4):
    o = [P[0]]
    for p in P[1:]:
        if np.linalg.norm(p - o[-1]) > e: o.append(p)
    if np.linalg.norm(o[0] - o[-1]) < e: o.pop()
    return A_(o)
def duenn(P, tol=.00025, lang=.02):                              # geschlossener Umriss: gerade Stücke bis lang, Rundungen bleiben fein
    P = np.vstack([P, P[:1]]); o = [0]; i = 0; n = len(P) - 1
    while i < n:
        j = i + 1
        while j < n:
            k = j + 1; d = P[k] - P[i]; l = math.hypot(*d)
            if l > lang or l < 1e-9: break
            w = P[i + 1:k] - P[i]
            if np.abs(w[:, 0] * d[1] - w[:, 1] * d[0]).max() / l > tol: break
            j = k
        o.append(j); i = j
    return P[o[:-1]]
def drin(P, K):                                                  # Punkte P im Vieleck K (gerade/ungerade)
    a, b = K, np.roll(K, -1, 0); o = np.zeros(len(P), bool); d = np.where(np.abs(b[:, 1] - a[:, 1]) < 1e-15, 1e-15, b[:, 1] - a[:, 1])
    for i in range(0, len(P), 4000): p = P[i:i + 4000]; y = p[:, 1:2]; c = ((a[None, :, 1] > y) != (b[None, :, 1] > y)) & (p[:, :1] < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / d + a[:, 0]); o[i:i + 4000] = c.sum(1) % 2 == 1
    return o
def abstand(P, K, zu=True):
    a, b = (K, np.roll(K, -1, 0)) if zu else (K[:-1], K[1:]); d = b - a; l = np.maximum((d * d).sum(1), 1e-18); o = np.empty(len(P))
    for i in range(0, len(P), 3000): w = P[i:i + 3000, None] - a[None]; t = np.clip((w * d[None]).sum(2) / l, 0, 1); o[i:i + 3000] = np.sqrt((((w - t[..., None] * d[None])) ** 2).sum(2).min(1))
    return o

# ==================== Netze sammeln ====================
TEILE = {}
def dazu(mat, V, N, I): TEILE.setdefault(mat, []).append((np.asarray(V, float), np.asarray(N, float), np.asarray(I, int)))
SPIEGELN = [False]
def spiegel(V, N, I): return V * [-1, 1, 1], N * [-1, 1, 1], I[:, ::-1]
def lege(mat, V, N, I, beide):                                    # beide: auch die linke Hälfte; mat darf ein Paar (rechts, links) sein
    m = mat if isinstance(mat, tuple) else (mat, mat); dazu(m[0], V, N, I)
    if beide: dazu(m[1], *spiegel(np.asarray(V, float), np.asarray(N, float), np.asarray(I, int)))
def schnitt(mat, F, K, umriss, loecher=(), h=.014, spalt=.0021, fase=.0016, tief=.014, off=0., linien=(), beide=False, rand=.008, hoehe=None, innen_tief=None, wand=None):
    """Blechteil: umriss, loecher in 3D-Punkten oder Kartenmaß; spalt = Einzug je Seite, fase, tief = Kantentiefe, off = Lage zur Haut, linien = Formkanten (Kartenmaß), an denen das Netz dicht liegt, wand = Werkstoff der Schnittkante"""
    kk = lambda P: K.inv(np.asarray(P, float)) if np.asarray(P).shape[1] == 3 else np.asarray(P, float)
    h, rand = h * FEIN, rand * FEIN; RI = []
    def hebe(uv, d=0., nd=None):
        P = K.heben(F, uv); n = norm(F, P); return P + n * (off + d), n
    for j, q in enumerate([umriss, *loecher]):
        q = sauber(kk(q), 3e-4); q = duenn(q, .00022, rand * 2.4); q = sauber(dicht(np.vstack([q, q[:1]]), rand * 2.4)[:-1], 1e-4)
        if (flaeche2(q) < 0) != (j > 0): q = q[::-1]
        RI.append(q)
    def ein(q, d):                                               # nach innen um d Meter (Maß in 3D)
        t = np.roll(q, -1, 0) - q; t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12); n1 = st(-t[:, 1], t[:, 0]); n0 = np.roll(n1, 1, 0); s = n0 + n1; s /= np.maximum((s * s).sum(1, keepdims=True), .55) / 2
        e = 2e-3; l = np.linalg.norm(s, axis=1, keepdims=True); P = K.heben(F, q); Q = K.heben(F, q + s / l * e); m = np.linalg.norm(Q - P, axis=1, keepdims=True) / e; return q + s * d / np.clip(m, .35, 3.5)
    G = [ein(q, spalt + fase) for q in RI]; pts = np.vstack(G); lo, hi = G[0].min(0), G[0].max(0); X = np.arange(lo[0] + h / 2, hi[0], h); Y = np.arange(lo[1] + h / 2, hi[1], h * .866)
    gx, gy = np.meshgrid(X, Y); gx = gx + (np.arange(len(Y)) % 2)[:, None] * h / 2; g = st(gx.ravel(), gy.ravel()); ex = []; g = g[drin(g, G[0])]
    if len(g) > 60:                                              # flache Gegenden bekommen weniger Punkte
        ix = np.round((g[:, 1] - Y[0]) / (h * .866)).astype(int); iy = np.round((g[:, 0] - X[0] - (ix % 2) * h / 2) / h).astype(int); _, n0 = hebe(g); _, n1 = hebe(g + [h, 0]); _, n2 = hebe(g + [0, h]); kr = np.maximum(np.linalg.norm(n1 - n0, axis=1), np.linalg.norm(n2 - n0, axis=1)); zus = [g[kr > .20] + d for d in A_([(1, 0), (-1, 0), (0, 1), (0, -1)]) * h / 3] + [g[kr > .42] + d for d in A_([(1, 1), (-1, 1), (1, -1), (-1, -1)]) * h / 3]; g = g[(kr > .06) | ((kr > .018) & (ix % 2 == 0) & (iy % 2 == 0)) | ((ix % 4 == 0) & ((iy + (ix // 4 % 2) * 2) % 4 == 0))]; g = np.vstack([g, *zus])
    for li in linien:
        li, ab = li; li = dicht(li, h * 2.2)
        t = np.gradient(li, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); nn = st(-t[:, 1], t[:, 0]); ex += [li + nn * a for a in ab]
        if len(g): g = g[abstand(g, li, False) > max(map(abs, ab)) + h * .45]
    if ex: g = np.vstack([g, *ex])
    ok = drin(g, G[0])
    for q in G[1:]: ok &= ~drin(g, q)
    g = g[ok]
    for i, q in enumerate(G):
        if len(g): g = g[abstand(g, q) > rand * .55]
    alle = np.vstack([pts, g]); ed = []; o = 0
    for q in G: ed += [(o + i, o + (i + 1) % len(q)) for i in range(len(q))]; o += len(q)
    r = delaunay_2d_cdt([Vector(p) for p in alle], ed, [], 0, 1e-7); v2 = A_([tuple(p) for p in r[0]]); tri = A_(r[2]); c = v2[tri].mean(1); ok = drin(c, G[0])
    for q in G[1:]: ok &= ~drin(c, q)
    tri = tri[ok]; P, N = hebe(v2) if hoehe is None else hebe(v2)
    q = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]); um = (q * N[tri[:, 0]]).sum(1) < 0; tri[um] = tri[um][:, ::-1]; ar = np.linalg.norm(q, axis=1); tri = tri[ar > 1e-11]; lege(mat, P, N, tri, beide)
    if tief <= 0: return
    # Kante: Fase in drei Stufen, dann nach innen; außen herum dieselben Umrisse
    for q in RI:
        n = len(q); a = ein(q, spalt + fase); b = ein(q, spalt + fase * .3); c = ein(q, spalt); pa, na = hebe(a); pb, _ = hebe(b, -fase * .30); pc, nc = hebe(c, -fase); pd = pc - nc * (tief - fase); aus = pc - pa + na * fase; aus -= na * (aus * na).sum(1, keepdims=True); aus /= np.maximum(np.linalg.norm(aus, axis=1, keepdims=True), 1e-9); nm = na * .72 + aus * .70; j = (np.arange(n) + 1) % n; i = np.arange(n)
        def band(A, NA, B, NB, m):
            I = np.vstack([st(i, j, j + n), st(i, j + n, i + n)]).astype(int); V = np.vstack([A, B]); w = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); NN = np.vstack([NA, NB]); u = (w * NN[I[:, 0]]).sum(1) < 0; I[u] = I[u][:, ::-1]; lege(m, V, NN, I, beide)
        band(pa, na, pb, nm, mat); band(pb, nm, pc, aus, mat); band(pc, aus, pd, aus, wand or mat)

# ---------- Grundkörper ----------
def matrix(pos=(0, 0, 0), rot=(0, 0, 0)):
    cx, sx, cy, sy, cz, sz = (f(a) for a in rot for f in (math.cos, math.sin)); M = A_([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ A_([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ A_([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); return M, A_(pos, float)
def kiste(mat, s, pos, r=.004, rot=(0, 0, 0), k=2, beide=False, M=None):
    h = A_(s, float) / 2; r = min(r, *(h * .98)); w = np.tan(np.linspace(0, PI / 4, k + 1)); g = np.concatenate([-w[::-1], w]); si = np.concatenate([-np.ones(k + 1), np.ones(k + 1)]); V, N, I = [], [], []
    for ax in range(3):
        for v in (-1, 1):
            a, b = (ax + 1) % 3, (ax + 2) % 3; n = len(g); gi, gj = np.meshgrid(range(n), range(n), indexing='ij'); d = np.zeros((n * n, 3)); sg = np.zeros((n * n, 3)); d[:, ax] = v; sg[:, ax] = v; d[:, a] = g[gi.ravel()]; d[:, b] = g[gj.ravel()]; sg[:, a] = si[gi.ravel()]; sg[:, b] = si[gj.ravel()]
            d /= np.linalg.norm(d, axis=1, keepdims=True); o = sum(len(q) for q in V); V.append(sg * (h - r) + d * r); N.append(d)
            for i in range(n - 1):
                for j in range(n - 1): p = o + i * n + j; q = [p, p + n, p + n + 1, p + 1]; q = q if v > 0 else q[::-1]; I += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    D, p = M or matrix(pos, rot); lege(mat, np.vstack(V) @ D.T + p, np.vstack(N) @ D.T, A_(I), beide)
def basis(d): d = A_(d, float); d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); return u, np.cross(d, u), d
def drehk(mat, prof, pos, achse, n=32, beide=False, hart=.6):       # Drehkörper: prof = [(r, h), …], Normale rechts der Laufrichtung (außen)
    n = int(n / (1.3 if GROB else 1)); u, v, d = basis(achse); pos = A_(pos, float); prof = A_(prof, float); V, N, I = [], [], []; w = np.linspace(0, 2 * PI, n + 1); e = np.outer(np.cos(w), u) + np.outer(np.sin(w), v)
    for (r0, h0), (r1, h1) in zip(prof[:-1], prof[1:]):
        l = math.hypot(r1 - r0, h1 - h0)
        if l < 1e-9: continue
        nr, nh = (h1 - h0) / l, -(r1 - r0) / l; o = sum(len(q) for q in V); V += [pos + e * r0 + d * h0, pos + e * r1 + d * h1]; N += [e * nr + d * nh] * 2
        for i in range(n): a = o + i; b = a + n + 1; I += [(a, a + 1, b + 1), (a, b + 1, b)]
    V, N, I = np.vstack(V), np.vstack(N), A_(I); q = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); s = (q * (N[I[:, 0]] + N[I[:, 1]] + N[I[:, 2]])).sum(1) < 0; I[s] = I[s][:, ::-1]; lege(mat, V, N, I[np.linalg.norm(q, axis=1) > 1e-13], beide)
def rohr(mat, P, r, n=8, beide=False, flach=None):                 # Schlauch; r Zahl oder je Punkt, flach = (Breite, Höhe)-Faktor längs/quer zu oben
    P = np.asarray(P, float); m = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); w = np.linspace(0, 2 * PI, n, endpoint=False); r = np.broadcast_to(r, m); V, N = [], []; fx, fz = flach or (1, 1)
    for p, t, q in zip(P, T, r):
        u = np.cross(t, (0, 0, 1) if abs(t[2]) < .95 else (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, t); V.append(p + q * (np.outer(np.cos(w) * fx, u) + np.outer(np.sin(w) * fz, v))); d = np.outer(np.cos(w) / fx, u) + np.outer(np.sin(w) / fz, v); N.append(d / np.linalg.norm(d, axis=1, keepdims=True))
    I = []
    for i in range(m - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; I += [(a, b, b + n), (a, b + n, a + n)]
    V, N = np.vstack(V), np.vstack(N); I = A_(I); q = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); s = (q * N[I[:, 0]]).sum(1) < 0; I[s] = I[s][:, ::-1]; lege(mat, V, N, I, beide)
    for i, s in ((0, -1), (m - 1, 1)): V2 = np.vstack([P[i], V[i * n:i * n + n]]); lege(mat, V2, np.tile(T[i] * s, (n + 1, 1)), A_([(0, 1 + j, 1 + (j + 1) % n) if s > 0 else (0, 1 + (j + 1) % n, 1 + j) for j in range(n)]), beide)
def gitter(mat, V, beide=False, zu=(False, False), glatt=True, um=False):  # Netz aus einem Punktgitter [m, n, 3], Normalen aus den Flächen
    V = np.asarray(V, float); m, n = V.shape[:2]; W = V.reshape(-1, 3); I = []
    for i in range(m - (0 if zu[0] else 1)):
        for j in range(n - (0 if zu[1] else 1)): a, b, c, d = i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j; I += [(a, b, c), (a, c, d)]
    I = A_(I); I = I[:, ::-1] if um else I; q = np.cross(W[I[:, 1]] - W[I[:, 0]], W[I[:, 2]] - W[I[:, 0]]); N = np.zeros_like(W)
    for k in range(3): np.add.at(N, I[:, k], q)
    lege(mat, W, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15), I, beide)

exec(compile(open(os.path.join(HIER, 'wagen_teile.py'), encoding='utf-8').read(), 'wagen_teile.py', 'exec'))
