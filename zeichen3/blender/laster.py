# Dreiachsiger Plane-Lkw für die zweite Nachtfahrt: frei erfunden, ohne Marke, 9,6 × 2,55 × 3,9 m. Nullpunkt Mitte der hinteren Stoßstange am Boden, Front +y, rechts +x, oben z, Meter.
# Aufruf:  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python zeichen3/blender/laster.py -- [grob]
# Das Fahrerhaus ist ein glattes Abstandsfeld, jedes Blech wird daraus geschnitten (Umriss in einer Karte, Fase, echte Spaltmaße). Aufbau, Heck, Rahmen und Räder aus gefasten Grundkörpern.
# Der Knotenname ist der Werkstoff (STOFF in src/laster_modell.js). rv_ = Vorderrad, rh_ = Hinterrad außen, rt_ = Reifen: um die Achse x gebaut, Außenseite +x. Weiße Tafel mit A und Kennzeichen setzt laster_modell.js.
import bpy, math, sys, os, time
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
def rmax(a, b, r, p=2.5): return np.minimum(np.maximum(a, b), -r) + (np.maximum(a + r, 0) ** p + np.maximum(b + r, 0) ** p) ** (1 / p)     # Schnitt mit krümmungsstetiger Rundung
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4

# ==================== Karten, Umrisse, Netze (Bauweise wie autozeichen/blender/wagen.py) ====================
def norm(F, P, e=6e-4):
    x, y, z = P.T; g = np.stack([F(x + e, y, z) - F(x - e, y, z), F(x, y + e, z) - F(x, y - e, z), F(x, y, z + e) - F(x, y, z - e)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
class Karte:
    def __init__(s, strahl, inv, weit=1.3): s.strahl, s.inv, s.weit = strahl, inv, weit
    def heben(s, F, uv):
        uv = np.asarray(uv, float).reshape(-1, 2); O, D = s.strahl(uv[:, 0], uv[:, 1]); a = np.zeros(len(uv)); b = np.full(len(uv), s.weit)
        for _ in range(30): m = (a + b) / 2; P = O + D * m[:, None]; i = F(*P.T) < 0; a = np.where(i, m, a); b = np.where(i, b, m)
        return O + D * a[:, None]
def st(*c): return np.stack(np.broadcast_arrays(*[np.atleast_1d(np.asarray(q, float)) for q in c]), 1)
def umlauf(cx, cy, r, vz):                                       # Umlauf um Heck (vz −1) oder Front (vz 1): u = 0 Mitte, dann Ecke, dann Seite; u < 0 linke Hälfte
    q = r * PI / 2
    def strahl(u, z):
        s = np.where(u < 0, -1, 1); a = np.abs(u); w = np.clip((a - cx) / r, 0, PI / 2); O = st(s * np.minimum(a, cx), vz * cy - vz * np.maximum(a - cx - q, 0), z); return O, st(s * np.sin(w), vz * np.cos(w), 0)
    def inv(P):
        s = np.where(P[:, 0] < 0, -1, 1); x = np.abs(P[:, 0]); y = vz * P[:, 1]; w = np.arctan2(np.maximum(x - cx, 0), np.maximum(y - cy, 1e-9)); u = np.where(x <= cx, x, np.where(y >= cy, cx + r * w, cx + q + (cy - y))); return st(s * u, P[:, 2])
    return Karte(strahl, inv, 1.)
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


# ==================== Weitere Bausteine ====================
def drehg(mat, prof, pos, achse, n=32, beide=False, knick=38):   # Drehkörper mit weichen Normalen: prof = [(r, h), …], Außenseite rechts der Laufrichtung, Kante ab knick Grad
    n = max(8, int(n / FEIN)); u, v, d = basis(achse); pos = A_(pos, float); p = A_(prof, float); q = np.diff(p, axis=0); l = np.hypot(*q.T); g = l > 1e-9; p = np.vstack([p[:-1][g], p[-1:]]); q, l = q[g], l[g]; nn = st(q[:, 1] / l, -q[:, 0] / l); w = np.linspace(0, 2 * PI, n + 1); e = np.outer(np.cos(w), u) + np.outer(np.sin(w), v); c = math.cos(math.radians(knick)); V, N, I = [], [], []; m = len(q)
    zu = np.hypot(*(p[0] - p[-1])) < 1e-6
    for k in range(m):
        a = nn[k]; b = nn[k]
        if (k or zu) and nn[k - 1] @ nn[k] > c: a = nn[k - 1] + nn[k]; a = a / np.hypot(*a)
        if (k < m - 1 or zu) and nn[(k + 1) % m] @ nn[k] > c: b = nn[(k + 1) % m] + nn[k]; b = b / np.hypot(*b)
        o = k * 2 * (n + 1); V += [pos + e * p[k, 0] + d * p[k, 1], pos + e * p[k + 1, 0] + d * p[k + 1, 1]]; N += [e * a[0] + d * a[1], e * b[0] + d * b[1]]
        for i in range(n): A = o + i; B = A + n + 1; I += [(A, A + 1, B + 1), (A, B + 1, B)]
    V, N, I = np.vstack(V), np.vstack(N), A_(I); q = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); s = (q * (N[I[:, 0]] + N[I[:, 1]] + N[I[:, 2]])).sum(1) < 0; I[s] = I[s][:, ::-1]; lege(mat, V, N, I[np.linalg.norm(q, axis=1) > 1e-13], beide)
def stab(mat, a, b, r, n=10, beide=False): a, b = A_(a, float), A_(b, float); l = np.linalg.norm(b - a); f = min(r * .3, .003); drehg(mat, [(0, 0), (r - f, 0), (r, f), (r, l - f), (r - f, l), (0, l)], a, b - a, n, beide)
def schraube(mat, p, achse, r=.009, h=.007, beide=False, n=6): drehk(mat, [(0, h), (r * .8, h), (r, h * .7), (r, 0)][::-1], p, achse, n, beide)
def netz(mat, F, P, beide=False, off=0.):                         # Punktgitter auf dem Feld mit Normalen aus dem Feld
    m, n = P.shape[:2]; W = P.reshape(-1, 3); N = norm(F, W); I = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1) for i in range(m - 1) for j in range(n - 1)] + [(i * n + j, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]; I = A_(I); q = np.cross(W[I[:, 1]] - W[I[:, 0]], W[I[:, 2]] - W[I[:, 0]]); s = (q * N[I[:, 0]]).sum(1) < 0; I[s] = I[s][:, ::-1]; lege(mat, W + N * off, N, I, beide)
def einzug(P, d):                                                # Vieleck nach innen versetzt
    P = np.asarray(P, float); P = P if flaeche2(P) > 0 else P[::-1]; t = np.roll(P, -1, 0) - P; t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); n1 = st(-t[:, 1], t[:, 0]); s = np.roll(n1, 1, 0) + n1; s /= np.maximum((s * s).sum(1, keepdims=True), .5) / 2; return P + s * d
def bolzenreihe(mat, a, b, n, achse, r=.007, h=.005, beide=False, k=6):
    a, b = A_(a, float), A_(b, float)
    for i in range(n): schraube(mat, a + (b - a) * (i / max(1, n - 1)), achse, r, h, beide, k)
def rau(x, s=0.): return .5 * np.sin(x * 1.7 + s) + .3 * np.sin(x * 3.9 + 1.3 * s + 2) + .2 * np.sin(x * 8.3 + 2.1 * s + 4)

RAD = .505; AV, AH, AN = 8.25, 3.05, 1.70                        # Reifenhalbmesser, Achsen: vorn, Antrieb, Nachlauf
YK, YB = 7.42, 7.10                                              # Rückwand Fahrerhaus, Stirnwand Aufbau
ZB, ZD = 1.155, 3.88                                             # Boden und Dach des Aufbaus

# ==================== Rahmen und Unterbau ====================
def rahmen():
    for z in (.775, 1.035): kiste('rahmen', (.08, 8.35, .012), (.40, 4.55, z), .003, k=1, beide=True)
    kiste('rahmen', (.012, 8.35, .27), (.436, 4.55, .905), .003, k=1, beide=True); bolzenreihe('rahmen', (.444, 3.7, .84), (.444, 7.2, .84), 22, (1, 0, 0), .010, .009, True); bolzenreihe('rahmen', (.444, 3.7, .97), (.444, 7.2, .97), 22, (1, 0, 0), .010, .009, True)
    for y in (.32, 1.05, 2.38, 3.75, 5.2, 6.9): kiste('rahmen', (.80, .10, .20), (0, y, .905), .01, k=1)
    for i in range(16):
        y = .42 + i * .437
        if min(abs(y - AH), abs(y - AN)) > .30: kiste('rahmen', (2.36, .05, .095), (0, y, 1.105), .006, k=1)
    kiste('rahmen', (.10, 7.0, .11), (.42, 3.6, 1.095), .008, k=1, beide=True)
    for y in (AH, AN):                                           # Achse, Luftfedern, Bremszylinder
        drehg('rahmen', [(0, -.62), (.075, -.62), (.085, -.3), (.085, .3), (.075, .62), (0, .62)], (0, y, RAD), (1, 0, 0), 18)
        for s in (-1, 1): drehg('gummi', [(0, 0), (.10, 0), (.135, .03), (.135, .07), (.115, .09), (.135, .11), (.135, .16), (.10, .19), (0, .19)], (.52, y + s * .42, .60), (0, 0, 1), 20, True); kiste('rahmen', (.10, .20, .05), (.52, y + s * .36, .575), .01, k=1, beide=True)
        drehg('rahmen', [(0, 0), (.08, 0), (.085, .02), (.085, .16), (.06, .19), (0, .19)], (.42, y - .16, .62), (0, -1, .15), 16, True)
    drehg('rahmen', [(0, -.24), (.14, -.22), (.21, -.10), (.22, .02), (.17, .16), (.10, .24), (0, .25)], (0, AH, RAD), (0, 1, 0), 26); drehg('rahmen', [(0, 0), (.055, 0), (.055, 3.4), (0, 3.4)], (0, 3.3, .66), (0, 1, .07), 14)
    drehg('rahmen', [(0, -.8), (.07, -.8), (.07, .8), (0, .8)], (0, AV, RAD - .05), (1, 0, 0), 14)
    for x, y in ((-.62, 4.75), (.62, 4.55), (.62, 5.2)): drehg('metall_matt', [(0, 0), (.09, .012), (.128, .035), (.138, .06), (.138, .72), (.128, .745), (.09, .768), (0, .78)], (x, y, .72), (0, 1, 0), 24)
    kiste('dunkel', (.86, 1.9, .62), (0, 8.35, .98), .05, k=1); kiste('dunkel', (1.9, .9, .06), (0, 8.9, .42), .02, k=1)
    # Schläuche und Kabel zwischen Fahrerhaus und Aufbau, Ansaugrohr
    for i, x in enumerate((-.50, -.38, -.26, .2, .34)): t = np.linspace(0, 1, 18); rohr('gummi', st(x + .04 * np.sin(t * 3 + i), 7.40 - .24 * t, 1.55 - .50 * np.sin(t * PI) * (.6 + .1 * i) - .3 * t), .014, 7)
    kiste('schwarz', (.42, .20, 1.7), (.62, 7.27, 2.25), .05, k=2); kiste('schwarz', (.34, .10, .42), (.62, 7.20, 3.25), .03, k=2)

# ==================== Plane ====================
PF = [7.05, 5.32, 3.58, 1.85, .16]; GURT = [.44 + i * .547 for i in range(13)]
def plane_x(y, z):
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); x = np.full(y.shape, 1.2575)
    for p in PF: x = x + .0065 * np.exp(-((y - p) / .055) ** 2) * ss(1.25, 1.5, z)
    i = np.clip(np.searchsorted(PF[::-1], y), 1, 4); P = A_(PF[::-1]); u = np.clip((y - P[i - 1]) / (P[i] - P[i - 1]), 0, 1); x = x - .011 * np.sin(PI * u) ** 1.3 * np.sin(PI * np.clip((z - 1.25) / 2.5, 0, 1))
    a = .5 + .5 * rau(y * .9, 3.); x = x + .0058 * np.sin(2 * PI * y / .31 + 1.3 * np.sin(y * 1.9) + .5 * np.sin(z * 1.3 + y)) * (.22 + .78 * ss(2.5, 3.72, z)) * (.35 + .9 * a)                        # Falten vom Laufwagen oben
    x = x + .0022 * np.sin(2 * PI * y / .105 + 2.1 * np.sin(y * 2.7) + z * .6) * ss(3.0, 3.7, z) * a
    for g in GURT:                                               # Zug der Gurte: Mulde am Gurt, Strahlenfalten daneben
        d = np.abs(y - g); w = ss(2.35, 1.35, z); x = x - .0050 * np.exp(-(d / .045) ** 2) * w + .0040 * np.exp(-((d - .10) / .05) ** 2) * w; x = x + .0022 * np.sin(d * 62 - (z - 1.25) * 17 + g * 7) * np.exp(-((d - .15) / .10) ** 2) * ss(2.0, 1.4, z)
    x = x + .0016 * rau(y * 2.3 + z * 1.1, 1.) + .0010 * rau(z * 3.1 - y * 1.7, 5.); x = mi(x, 1.2665, ss(1.40, 1.315, z)); return mi(x, 1.252, ss(3.70, 3.765, z))
def plane():
    Y = np.linspace(.185, 7.035, int(430 / FEIN)); Z = np.concatenate([np.linspace(1.288, 1.42, 5), np.linspace(1.47, 3.0, int(24 / FEIN)), np.linspace(3.06, 3.765, int(15 / FEIN))]); gy, gz = np.meshgrid(Y, Z, indexing='ij'); V = np.stack([plane_x(gy, gz), gy, gz], 2); gitter('plane', V, True, um=False)
    kiste('gummi', (.010, 6.86, .012), (1.2675, 3.61, 1.288), .004, k=1, beide=True)                                  # Saum
    def gurt(g, z0, z1, off, b=.048, n=14):
        zz = np.linspace(z0, z1, n); yy = g + np.linspace(-b / 2, b / 2, 4); a, c = np.meshgrid(yy, zz, indexing='ij'); X = plane_x(a, c) + off; X[0] -= .003; X[-1] -= .003; gitter('gurt', np.stack([X, a, c], 2), True)
    for i, g in enumerate(GURT):
        gurt(g, 1.50, 3.74, .0034, n=30); kiste('gurt', (.004, .10, .17), (plane_x(g, 1.93) + .0040, g, 1.93), .0018, k=1, beide=True)
        for d in (-.043, .043): kiste('naht', (.0012, .002, .155), (plane_x(g, 1.93) + .0064, g + d, 1.93), .0005, k=1, beide=True)
        x = 1.2700; kiste('stahl', (.012, .066, .135), (x + .004, g, 1.452), .005, k=1, beide=True); kiste('stahl', (.007, .050, .155), (x + .0145, g, 1.447), .003, (0, -.05, 0), k=1, beide=True); kiste('dunkel', (.004, .030, .012), (x + .0190, g, 1.492), .0015, (0, -.05, 0), k=1, beide=True)
        for z in (1.396, 1.505): stab('stahl', (x + .009, g - .038, z), (x + .009, g + .038, z), .0055, 8, True)
        zz = np.linspace(1.40, 1.148, 8); a, c = np.meshgrid(g + np.linspace(-.022, .022, 3), zz, indexing='ij'); gitter('gurt', np.stack([1.2722 + .003 * np.sin((c - 1.148) / .252 * PI), a, c], 2), True, um=True)
        kiste('stahl', (.020, .056, .014), (1.266, g, 1.143), .004, k=1, beide=True); kiste('stahl', (.006, .056, .050), (1.2745, g, 1.162), .002, k=1, beide=True)
        t = np.linspace(0, 1, 9); aa, cc = np.meshgrid(g + np.linspace(-.019, .019, 3), t, indexing='ij'); w = rau(g * 3) * .02; gitter('gurt', np.stack([1.290 + .010 * np.sin(cc * PI * .9) - .006 * cc, aa + w * cc ** 2, 1.40 - .17 * cc - .02 * cc * rau(g * 5, 2.)], 2), True, um=True)   # loses Gurtende
    # Spannrohre an beiden Enden mit Ratsche
    for y in (.176, 7.044): stab('stahl', (1.258, y, 1.17), (1.258, y, 3.74), .0155, 12, True)
    kiste('stahl', (.046, .07, .11), (1.246, .176, 1.235), .010, k=1, beide=True); drehk('stahl', [(0, 0), (.030, 0), (.030, .018), (.022, .022), (0, .022)][::-1], (1.258, .176, 1.29), (0, 0, 1), 14, True); schraube('stahl', (1.268, .176, 1.235), (1, 0, 0), .014, .010, True)

# ==================== Aufbau und Heck ====================
def aufbau():
    kiste('alu', (.045, 6.92, .118), (1.2365, 3.60, 1.216), .006, beide=True, k=2); kiste('alu', (.010, 6.92, .016), (1.262, 3.60, 1.268), .004, k=1, beide=True); kiste('alu', (.010, 6.92, .012), (1.262, 3.60, 1.163), .004, k=1, beide=True); kiste('boden', (2.44, 6.94, .05), (0, 3.6, 1.18), .006, k=1)
    for i, g in enumerate(GURT[:-1]): kiste('band_gelb', (.0016, .425, .050), (1.2597, g + .2735, 1.216), .0007, k=1, beide=True)                                              # gelbe Umrissmarkierung, zwischen den Gurten
    kiste('alu', (.060, 6.98, .125), (1.232, 3.58, 3.800), .010, beide=True, k=2); kiste('alu', (.010, 6.98, .010), (1.264, 3.58, 3.762), .003, k=1, beide=True); kiste('gummi', (.006, 6.9, .018), (1.262, 3.58, 3.838), .002, k=1, beide=True); bolzenreihe('alu', (1.262, .5, 3.80), (1.262, 6.9, 3.80), 24, (1, 0, 0), .006, .004, True)
    X = np.linspace(-1.235, 1.235, 9); Y = np.linspace(.12, 7.08, 40); gx, gy = np.meshgrid(X, Y, indexing='ij'); gitter('dach', np.stack([gx, gy, 3.862 + .022 * (1 - (gx / 1.235) ** 2) + .003 * np.sin(gy * 9)], 2), um=False)
    kiste('stirn', (2.46, .035, 2.62), (0, 7.075, 2.50), .008, k=1); [kiste('stirn', (.05, .022, 2.5), (x, 7.10, 2.50), .008, k=1) for x in np.linspace(-1.08, 1.08, 10)]; kiste('alu', (.075, .10, 2.70), (1.233, 7.055, 2.51), .012, beide=True); kiste('alu', (2.50, .07, .11), (0, 7.07, 3.815), .012); kiste('alu', (2.50, .07, .11), (0, 7.07, 1.215), .012)
    # Portalrahmen
    kiste('portal', (.100, .120, 2.70), (1.222, .115, 2.505), .012, beide=True); kiste('portal', (2.544, .124, .165), (0, .115, 3.795), .014); kiste('portal', (2.544, .124, .150), (0, .115, 1.228), .014); kiste('gummi', (2.36, .016, .012), (0, .050, 3.888), .004, k=1); kiste('portal', (2.40, .05, .022), (0, .045, 3.892), .008, (-.25, 0, 0), k=1)   # Regenrinne
    for z, y in ((3.822, .112), (3.822, 7.05), (1.222, .112), (1.222, 7.05)):                                                                                  # Eckbeschläge
        kiste('guss', (.052, .150, .150), (1.2475, y, z), .014, beide=True); schraube('stahl', (1.2735, y, z), (1, 0, 0), .020, .003, True, 14); [schraube('stahl', (1.2735, y + a * .05, z + b * .05), (1, 0, 0), .0075, .0025, True) for a in (-1, 1) for b in (-1, 1)]
    for z in (3.822, 1.222): kiste('guss', (.150, .030, .148), (1.196, .048, z), .012, beide=True); [schraube('stahl', (1.196 + a * .052, .033, z + b * .050), (0, -1, 0), .0085, .005, True) for a in (-1, 1) for b in (-1, 1)]
    # Türen
    T0, T1, U0, U1 = .008, 1.166, 1.313, 3.707; tm, um_ = (T0 + T1) / 2, (U0 + U1) / 2; kiste('tuer', (T1 - T0, .030, U1 - U0), (tm, .070, um_), .006, beide=True)
    for x in (T0 + .026, T1 - .026): kiste('alu', (.050, .012, U1 - U0 - .004), (x, .053, um_), .004, beide=True, k=1)
    for z in (U0 + .028, U1 - .028): kiste('alu', (T1 - T0 - .10, .012, .054), (tm, .053, z), .004, beide=True, k=1)
    kiste('gummi', (.012, .022, U1 - U0), (0, .050, um_), .005, k=1); kiste('gummi', (.010, .018, U1 - U0), (T1 + .005, .053, um_), .004, k=1, beide=True); [kiste('gummi', (2.33, .018, .010), (0, .053, z), .004, k=1) for z in (U0 - .004, U1 + .004)]
    for x in (T0 + .026, T1 - .026): bolzenreihe('alu', (x, .047, U0 + .11), (x, .047, U1 - .11), 17, (0, -1, 0), .0065, .0030, True, 8)
    for z in (U0 + .028, U1 - .028): bolzenreihe('alu', (.10, .047, z), (1.07, .047, z), 8, (0, -1, 0), .0065, .0030, True, 8)
    for z in (2.42, 2.98): kiste('tuer', (.96, .006, .034), (tm, .054, z), .0028, beide=True, k=1)                                                            # flache Sicken
    # Drehstangen mit Nocken, Führungen, Griffen
    for x, r, zg in ((.205, 1, 1.475), (.955, -1, 1.575)):
        stab('stahl', (x, .0215, 1.195), (x, .0215, 3.825), .0140, 14, True)
        for z in (1.70, 2.62, 3.25): kiste('stahl', (.082, .010, .056), (x, .043, z), .004, k=1, beide=True); kiste('stahl', (.040, .034, .048), (x, .0260, z), .010, k=2, beide=True); [schraube('stahl', (x + d, .038, z), (0, -1, 0), .0070, .005, True) for d in (-.031, .031)]
        for z, s in ((3.795, 1), (1.228, -1)):
            kiste('stahl', (.120, .010, .092), (x, .0500, z), .005, k=1, beide=True); [kiste('stahl', (.022, .034, .070), (x + d, .032, z), .006, k=1, beide=True) for d in (-.042, .042)]; kiste('stahl', (.056, .026, .030), (x + .012, .0205, z - s * .010), .008, k=1, beide=True); [schraube('stahl', (x + d, .045, z + s * .034), (0, -1, 0), .0065, .004, True) for d in (-.045, 0, .045)]
        kiste('stahl', (.052, .034, .070), (x, .0220, zg), .010, beide=True); P = [(x + r * .015, .006, zg), (x + r * .10, .0045, zg - .002), (x + r * .28, .0055, zg - .004), (x + r * .36, .0040, zg - .012), (x + r * .43, .0040, zg - .030)]; rohr('stahl', bogen(P, 5), .0085, 8, True, (1.5, .8)); rohr('gummi', bogen(P[-2:], 5) - [0, .0003, 0], .0115, 8, True, (1.4, .85))
        kiste('stahl', (.060, .014, .085), (x + r * .335, .040, zg + .004), .006, k=1, beide=True); kiste('stahl', (.018, .040, .058), (x + r * .335, .021, zg + .016), .005, k=1, beide=True); kiste('stahl', (.046, .006, .030), (x + r * .335, -.0035, zg + .018), .0025, k=1, beide=True); schraube('stahl', (x + r * .335, .033, zg - .026), (0, -1, 0), .008, .005, True)
    for z in (1.60, 2.20, 2.86, 3.46):                                                                                                                        # Scharniere
        kiste('stahl', (.185, .012, .058), (1.080, .041, z), .005, k=1, beide=True); drehg('stahl', [(0, -.050), (.0165, -.050), (.0185, -.046), (.0185, .046), (.0165, .050), (0, .050)], (1.1765, .036, z), (0, 0, 1), 14, True); [schraube('stahl', (1.012 + k * .052, .035, z), (0, -1, 0), .0095, .006, True) for k in range(3)]; kiste('stahl', (.055, .014, .078), (1.214, .046, z), .005, k=1, beide=True); [schraube('stahl', (1.224, .039, z + b * .024), (0, -1, 0), .0075, .005, True) for b in (-1, 1)]
    # rote Umrissmarkierung: Pfosten und Kopfträger, unten auf der Schwelle
    ZL = [1.42, 1.545, 1.655, 2.145, 2.255, 2.805, 2.915, 3.405, 3.515, 3.72]
    for a, b in ((1.31, 1.548), (1.652, 2.148), (2.252, 2.808), (2.912, 3.408), (3.512, 3.735)): kiste('band_rot', (.050, .0014, b - a), (1.2285, .0545, (a + b) / 2), .0006, k=1, beide=True)
    for a, b in ((.0, .135), (.275, .885), (1.025, 1.115)): kiste('band_rot', (b - a - .004, .0014, .050), ((a + b) / 2, .0525, 3.803), .0006, k=1, beide=True); kiste('band_rot', (b - a - .004, .0014, .050), ((a + b) / 2, .0525, 1.236), .0006, k=1, beide=True)
    # Türhalter mit Kette, Gummipuffer, Begrenzungsleuchten oben
    kiste('gummi', (.095, .070, .125), (.580, .022, 1.222), .016, beide=True); [schraube('stahl', (.580, -.0125, 1.222 + b * .036), (0, -1, 0), .010, .002, True, 10) for b in (-1, 1)]
    for x in (.42, .52): kiste('schwarz', (.082, .020, .034), (x, .046, 3.858), .008, k=1, beide=True); kiste('led_begr', (.060, .012, .020), (x, .036, 3.858), .005, k=1, beide=True)
    # Lampenträger: Gehäuse, Kammern, Scheiben, Kennzeichenhalter
    kiste('unterfahr', (2.36, .070, .175), (0, .150, .985), .012); kiste('rahmen', (.10, .10, .26), (.95, .17, 1.08), .01, k=1, beide=True)
    kiste('schwarz', (.500, .085, .172), (.945, .078, .985), .022, beide=True, k=3); G = (.470, .142); kiste('lampe', (G[0], .006, G[1]), (.945, .0345, .985), .003, k=1, beide=True)
    kiste(('led_blink_r', 'led_blink_l'), (.094, .010, .112), (1.118, .030, .985), .010, beide=True)                                                                 # Blinker außen
    for a, b, c, d in ((.905, .985 + .056, .285, .014), (.905, .985 - .056, .285, .014), (.7695, .985, .014, .126), (1.0405, .985, .014, .126)): kiste('led_rueck', (c, .012, d), (a, .030, b), .0035, k=2, beide=True)                   # Lichtrahmen
    for i in range(4): kiste('led_brems', (.040, .010, .074), (.832 + i * .049, .030, .985), .007, beide=True, k=1)
    kiste('led_weiss_r', (.030, .010, .110), (.735, .030, .985), .006, beide=True, k=1); kiste('lens_rot', (.300, .012, .146), (.905, .0245, .985), .005, beide=True); kiste('lens_gelb', (.104, .012, .146), (1.114, .0245, .985), .005, beide=True); kiste('lens_klar', (.034, .012, .146), (.735, .0245, .985), .004, beide=True); [schraube('stahl', (x, .030, .985 + b * .078), (0, -1, 0), .005, .003, True) for x in (.73, 1.16) for b in (-1, 1)]
    kiste('schwarz', (.560, .024, .150), (0, .104, .985), .010); kiste('schwarz', (.10, .050, .030), (-.14, .085, 1.082), .008, k=1); kiste('schwarz', (.10, .050, .030), (.14, .085, 1.082), .008, k=1); [kiste('led_kz', (.07, .02, .006), (x, .082, 1.066), .002, k=1) for x in (-.14, .14)]
    drehg('reflektor', [(0, .010), (.034, .009), (.040, .004), (.040, 0)][::-1], (.555, .114, .985), (0, -1, 0), 22, True); drehg('schwarz', [(.047, 0), (.047, .008), (.040, .010)], (.555, .114, .985), (0, -1, 0), 22, True)
    # Gummiarme mit Umrissleuchten
    rohr('gummi', bogen([(1.150, .120, 1.120), (1.200, .110, 1.085), (1.246, .100, 1.060)], 5), .017, 8, True); kiste('schwarz', (.030, .062, .062), (1.254, .098, 1.052), .012, beide=True); drehg('led_begr', [(0, .012), (.018, .011), (.023, .004), (.023, 0)][::-1], (1.254, .067, 1.052), (0, -1, 0), 16, True)
    # Unterfahrschutz
    kiste('unterfahr', (2.34, .105, .125), (0, .0545, .500), .018); kiste('schwarz', (.022, .112, .132), (1.178, .0545, .500), .012, beide=True); kiste('unterfahr', (.075, .085, .50), (.46, .150, .73), .012, (-.10, 0, 0), beide=True); [schraube('stahl', (.46 + a * .02, .098, z), (0, -1, 0), .012, .010, True) for a in (-1, 1) for z in (.60, .66)]; kiste('unterfahr', (.14, .012, .15), (.46, .106, .520), .004, k=1, beide=True)
    for x in (.24, .73, 1.08): kiste('band_rot' if x != .73 else 'band_weiss', (.20, .0014, .075), (x, .0014, .500), .0006, k=1, beide=True)
    # Trittstufe rechts, Abschlepphaken, Schlauchhalter
    drehg('stahl', [(0, 0), (.028, 0), (.032, .006), (.032, .06), (0, .06)], (0, .150, .73), (0, -1, 0), 16); t = np.linspace(0, 2 * PI, 17)[:-1]; rohr('stahl', st(.045 * np.cos(t), 0 * t + .070, .73 + .055 * np.sin(t))[np.r_[0:16, 0]], .013, 8)
    # Schmutzfänger
    for y, z0 in ((AN - .655, .19),):
        X = np.linspace(.60, 1.235, 28); Z = np.linspace(z0, .80, 12); gx, gz = np.meshgrid(X, Z, indexing='ij'); yy = y - .035 * ((gz - .80) / .6) ** 2 + .0035 * np.sign(np.sin(gx * 72)) * (gz > .27) * (gz < .74); gitter('gummi_matt', np.stack([gx, yy, gz], 2), True, um=False); gitter('gummi_matt', np.stack([gx, yy + .008, gz], 2), True, um=True); kiste('stahl', (.60, .018, .030), (.92, y - .004, .795), .004, k=1, beide=True); [schraube('stahl', (x, y - .013, .795), (0, -1, 0), .008, .006, True) for x in (.68, .84, 1.0, 1.16)]

# ==================== Seiten: Kotflügel, Tank, Seitenschutz, Kästen ====================
def seiten():
    for y in (AH, AN):                                           # Halbschalen aus Kunststoff, Lippe außen gerollt
        w = np.linspace(-.02, PI + .02, 34); q = [(.585, .588), (.585, .604), (1.232, .604), (1.246, .598), (1.250, .586), (1.250, .572), (1.240, .572), (1.236, .588), (.600, .588)]; V = np.stack([np.stack([np.full_like(w, x), y + np.cos(w) * r, RAD + np.sin(w) * r], 1) for x, r in q], 1); gitter('kunststoff', V, True, um=False)
        for a in (.35, PI - .35): kiste('rahmen', (.05, .04, .16), (.95, y + math.cos(a) * .63, RAD + math.sin(a) * .63 + .05), .006, k=1, beide=True)
        for a in np.linspace(.15, PI - .15, 7): schraube('stahl', (1.2495, y + math.cos(a) * .580, RAD + math.sin(a) * .580), (1, 0, 0), .006, .003, True)
    def schutz(s, y0, y1):                                       # Seitenschutz aus Aluprofilen
        for z in (.500, .830):
            kiste('alu', (.026, y1 - y0, .118), (s * 1.236, (y0 + y1) / 2, z), .005, k=2)
            for d in (-.030, .0, .030): kiste('alu', (.006, y1 - y0 - .006, .010), (s * 1.2495, (y0 + y1) / 2, z + d), .002, k=1)
            for y in (y0, y1): kiste('schwarz', (.036, .016, .126), (s * 1.236, y, z), .006, k=1)
        for y in np.linspace(y0 + .18, y1 - .18, 2): kiste('rahmen', (.045, .055, .66), (s * 1.198, y, .80), .006, k=1); [schraube('stahl', (s * 1.2495, y, z), (s, 0, 0), .011, .006) for z in (.500, .830)]
    schutz(-1, 4.62, 5.52); schutz(1, 3.80, 5.62)
    # Staukasten links
    kiste('kunststoff', (.52, .78, .56), (-.975, 4.16, .745), .035, k=3); kiste('kunststoff', (.022, .70, .47), (-1.238, 4.16, .755), .010, k=2); [kiste('kunststoff', (.008, .62, .018), (-1.2505, 4.16, .60 + i * .062), .004, k=1) for i in range(6)]; [(kiste('schwarz', (.018, .075, .085), (-1.253, y, .985), .008), kiste('stahl', (.008, .030, .050), (-1.263, y, .980), .003, k=1)) for y in (3.95, 4.37)]; kiste('rahmen', (.40, .80, .03), (-.95, 4.16, 1.045), .006, k=1)
    # Kraftstofftank links mit Spannbändern, Deckel und Trittrost; rechts Batteriekasten und Abgasanlage
    def tank(mat, s, y0, y1, cx, cz, hx, hz, r, e=.045):
        P = ecken([(cx - hx, cz - hz), (cx + hx, cz - hz), (cx + hx, cz + hz), (cx - hx, cz + hz)], r); P = dicht(np.vstack([P, P[:1]]), .05)[:-1]; R = []
        for t in np.linspace(0, PI / 2, 5): R.append((y0 + e - e * math.sin(t), e * (1 - math.cos(t))))
        R = [(y0, .9)] + [(y, d) for y, d in ((y0 + e * (1 - math.sin(t)), e * (1 - math.cos(t))) for t in np.linspace(PI / 2, 0, 6))]; R = R + [(y1 + y0 - y, d) for y, d in R[::-1]]; V = []
        for y, d in R: k = max(0., 1 - d / hx) if d < .5 else 0.; k2 = max(0., 1 - d / hz) if d < .5 else 0.; V.append(st(s * (cx + (P[:, 0] - cx) * k), y, cz + (P[:, 1] - cz) * k2))
        gitter(mat, np.stack(V), zu=(False, True), um=s < 0); return P
    P = tank('alu_blank', -1, 5.66, 6.98, .912, .720, .318, .312, .115)
    for y in (5.90, 6.32, 6.74):
        Q = np.vstack([P, P[:1]]); c = A_([.912, .720]); q = c + (Q - c) * 1.012; V = np.stack([np.stack([-q[:, 0], np.full(len(q), y + d), q[:, 1]], 1) for d in (-.026, -.024, .024, .026)]); V[0] = V[1] - (V[1] - np.stack([-Q[:, 0], np.full(len(Q), y - .026), Q[:, 1]], 1)) * 1.; V[3] = V[2] - (V[2] - np.stack([-Q[:, 0], np.full(len(Q), y + .026), Q[:, 1]], 1)); gitter('stahl', V, um=True); kiste('stahl', (.03, .06, .05), (-1.20, y, 1.02), .008, k=1)
    drehg('schwarz', [(0, .055), (.050, .053), (.060, .044), (.062, 0)][::-1], (-1.10, 6.10, 1.022), (-.35, 0, 1), 24); kiste('schwarz', (.09, .018, .016), (-1.120, 6.10, 1.080), .006, (0, .34, 0), k=1); drehg('alu_blank', [(.080, 0), (.080, .012), (.062, .014)], (-1.10, 6.10, 1.020), (-.35, 0, 1), 24)
    kiste('alu', (.24, .34, .022), (-1.10, 6.53, 1.045), .006, k=1); [kiste('alu', (.012, .30, .010), (-1.20 + i * .034, 6.53, 1.060), .003, k=1) for i in range(7)]
    tank('kunststoff', -1, 7.04, 7.40, .93, .74, .29, .28, .06, .03); drehg('kappe_blau', [(0, .042), (.040, .040), (.048, .030), (.048, 0)][::-1], (-1.10, 7.22, 1.010), (-.3, 0, 1), 20)
    kiste('kunststoff', (.55, .95, .58), (.955, 6.20, .72), .04, k=2); kiste('metall_matt', (.52, .60, .56), (.96, 7.02, .72), .07, k=3); drehg('stahl', [(.045, 0), (.05, .01), (.05, .20), (.043, .20), (.043, .02)], (1.05, 6.74, .47), (.7, -.7, -.25), 16)
    # gelbe Seitenleuchten
    for y in (.86, 2.375, 3.86, 5.30, 6.76): kiste('schwarz', (.020, .118, .042), (1.254, y, 1.122), .008, k=1, beide=True); kiste('led_seite', (.010, .094, .024), (1.2650, y, 1.122), .005, k=1, beide=True); kiste('rahmen', (.03, .05, .05), (1.236, y, 1.142), .005, k=1, beide=True)

# ==================== Fahrerhaus ====================
WB = Sp([(.28, 1.205), (.6, 1.228), (1.0, 1.243), (1.5, 1.248), (2.0, 1.246), (2.6, 1.226), (3.1, 1.196), (3.5, 1.160), (3.9, 1.12)]); FY = Sp([(.26, 9.47), (.40, 9.548), (.62, 9.585), (1.0, 9.590), (1.6, 9.575), (1.98, 9.545), (2.2, 9.500), (2.6, 9.395), (3.05, 9.250), (3.35, 9.080), (3.7, 8.80)]); DA = Sp([(9.5, 3.10), (9.2, 3.36), (8.8, 3.56), (8.3, 3.70), (7.8, 3.765), (7.3, 3.790)])
def kab(x, y, z):
    a = np.abs(x); s = a - WB(z) + .010 * ss(1.845, 1.80, z) * ss(1.55, 1.79, z); v = y - FY(z) + .090 * (a / 1.2) ** 2.4; t = z - DA(y) + .045 * (a / 1.15) ** 2.6; d = rmax(rmax(s, v, .33), YK - y, .05); return np.maximum(rmax(d, t, .15), .28 - z)
KS = Karte(lambda y, z: (st(0 * y, y, z), st(1 + 0 * y, 0, 0)), lambda P: P[:, [1, 2]]); KV = umlauf(.90, 9.05, .33, 1); KO = umlauf(.80, 8.55, .36, 1); KZ = Karte(lambda x, y: (st(x, y, 0 * x + 2.), st(0 * x, 0, 1)), lambda P: P[:, [0, 1]], 2.2)
def auf(K, P): return K.inv(KS.heben(kab, A_(P)))                  # Punkte der Seitenansicht (y, z) in eine andere Karte
TF = np.vstack([bogen([(9.236, 1.90), (9.230, 2.06), (9.165, 2.44), (9.075, 2.77), (8.975, 3.045)], 6)])     # Vorderkante der Tür
def haus():
    lk = dict(spalt=.0035, fase=.0035, tief=.030, h=.040, rand=.016)
    tuer = ecken(np.vstack([[(8.165, 1.325), (9.236, 1.325)], TF, [(8.165, 3.045)]]), [.055, .05] + [0] * (len(TF) - 1) + [.05, .06]); fen = ecken([(8.245, 2.105), (8.70, 2.105), (9.130, 2.030), (9.095, 2.42), (9.005, 2.72), (8.925, 2.950), (8.245, 2.950)], [.055, .25, .05, .3, .3, .07, .055])
    schnitt('lack', kab, KS, tuer, [fen], beide=True, linien=[(A_([(8.18, 1.82), (9.22, 1.82)]), (-.022, 0, .022))], **lk); schnitt('schwarz', kab, KS, fen, [einzug(fen, .030)], beide=True, off=-.004, spalt=.001, fase=.002, tief=.02, h=.04, rand=.014); schnitt('glas', kab, KS, einzug(fen, .026), beide=True, off=-.013, spalt=0, fase=.001, tief=0, h=.05, rand=.02)
    [stab('gummi', (KS.heben(kab, [(y0, 2.112)])[0] + [.006, 0, 0]), (KS.heben(kab, [(y1, 2.112)])[0] + [.006, 0, 0]), .006, 6, True) for y0, y1 in ((8.27, 8.68),)]
    hint = ecken([(YK + .022, 1.325), (8.150, 1.325), (8.150, 3.045), (YK + .022, 3.045)], [.02, .055, .06, .02]); schnitt('lack', kab, KS, hint, beide=True, linien=[(A_([(YK + .03, 1.82), (8.14, 1.82)]), (-.022, 0, .022))], **lk)
    w = np.radians(np.linspace(-1, 171, 40)); bog = st(AV + .640 * np.cos(w), RAD + .640 * np.sin(w)); kot = np.vstack([[(7.455, .60), (7.455, 1.310), (9.236, 1.310), (9.236, 1.245), (8.945, 1.245), (8.945, .50)], bog]); schnitt('kunststoff', kab, KS, kot, beide=True, spalt=.003, fase=.004, tief=.06, h=.05, rand=.018)
    V = np.stack([np.stack([np.full_like(w, x), AV + np.cos(w) * r, RAD + np.sin(w) * r], 1) for x, r in ((1.225, .640), (1.21, .652), (.70, .652))], 1); gitter('dunkel', V, True, um=True)
    # Einstieg: Stufen in schwarzer Nische
    kiste('schwarz', (.03, .30, .90), (1.03, 9.09, .80), .01, k=1, beide=True); kiste('schwarz', (.20, .016, .90), (1.13, 8.951, .80), .006, k=1, beide=True)
    for z in (.40, .80, 1.185): kiste('schwarz', (.205, .285, .050), (1.115, 9.095, z), .014, beide=True); [kiste('alu', (.180, .012, .010), (1.120, 9.00 + i * .034, z + .027), .003, k=1, beide=True) for i in range(6)]
    # Front: Stoßfänger, Grill, Ecken
    uU = auf(KV, [(9.243, .60)])[0, 0]; uO = auf(KV, [(9.243, 1.5)])[0, 0]; sch = ecken([(.735, .60), (1.235, .635), (1.225, .885), (.735, .865)], [.03, .06, .07, .03]); neb = lambda P: A_(P) * [-1, 1]
    git = ecken([(-.58, .40), (.58, .40), (.62, .60), (-.62, .60)], .03); lp = ecken([(-uU, .335), (uU, .335), (uU, .955), (-uU, .955)], [.02, .02, .03, .03]); schnitt('lack', kab, KV, lp, [sch, neb(sch), git], **lk); schnitt('schwarz', kab, KV, ecken([(-uU + .02, .282), (uU - .02, .282), (uU - .02, .330), (-uU + .02, .330)], .01), spalt=.002, fase=.004, tief=.05, off=.004, h=.05, rand=.018)
    def schale(mat, K, u0, u1, z0, z1, off, nu, nz): u, z = np.meshgrid(np.linspace(u0, u1, nu), np.linspace(z0, z1, nz), indexing='ij'); netz(mat, kab, K.heben(kab, st(u.ravel(), z.ravel())).reshape(nu, nz, 3), off=off)
    schale('dunkel', KV, -uO, uO, .34, 2.02, -.045, 60, 16)
    for z in (.44, .48, .52, .56): P = KV.heben(kab, st(np.linspace(-.6, .6, 20), np.full(20, z))); rohr('schwarz', P + [0, -.022, 0], .010, 6)
    # Scheinwerfer: dunkles Gehäuse, zwei Linsen, Tagfahrlicht als Winkel, Blinker, klare Scheibe
    for u, z, r in ((.835, .742, .070), (1.005, .752, .070)):
        P = KV.heben(kab, [(u, z)])[0]; n = norm(kab, P[None])[0]; drehg('chrom', [(r, -.01), (r * .86, -.045), (r * .5, -.06)], P - n * .025, n, 26, True); drehg('scheinwerfer', [(0, .012), (r * .35, .010), (r * .60, .002), (r * .72, -.012)][::-1], P - n * .052, n, 24, True); drehg('schwarz_glanz', [(r * 1.16, -.05), (r * 1.16, 0), (r, .002), (r, -.02)], P - n * .03, n, 26, True)
    P = KV.heben(kab, bogen([(.765, .640), (.90, .640), (1.08, .652), (1.170, .672), (1.190, .75), (1.187, .845)], 6)); rohr('led_tag', P - norm(kab, P) * .018, .0095, 7, True); schnitt(('led_blink_r', 'led_blink_l'), kab, KV, ecken([(1.10, .700), (1.160, .715), (1.158, .835), (1.10, .825)], .015), off=-.028, spalt=0, fase=.002, tief=.01, beide=True); schnitt('lens_klar', kab, KV, einzug(sch, .005), off=-.003, spalt=0, fase=.002, tief=0, beide=True, h=.04)
    eck = np.vstack([[(.845, .972), (uO, .972)], [(uO, 1.972)], [(.845, 1.972)]]); schnitt('lack', kab, KV, ecken(eck, .025), beide=True, linien=[], **lk)
    schnitt('schwarz_glanz', kab, KV, ecken([(-.838, .972), (.838, .972), (.838, 1.972), (-.838, 1.972)], .025), [ecken([(-.79, 1.02), (.79, 1.02), (.79, 1.925), (-.79, 1.925)], .03)], **{**lk, 'tief': .05})
    for i in range(7): z = 1.075 + i * .1285; schnitt('lack' if i % 2 == 0 else 'schwarz_glanz', kab, KV, ecken([(-.785, z - .040), (.785, z - .040), (.785, z + .040), (-.785, z + .040)], .012), off=-.010, spalt=.001, fase=.006, tief=.035, h=.05, rand=.018)
    schnitt('schwarz', kab, KV, ecken([(-1.262, 1.986), (1.262, 1.986), (1.262, 2.046), (-1.262, 2.046)], .012), spalt=.002, fase=.003, tief=.03, h=.05, rand=.016)
    sv = ecken([(-1.255, 2.058), (1.255, 2.058), (1.285, 3.020), (-1.285, 3.020)], [.05, .05, .09, .09]); schnitt('schwarz', kab, KV, sv, [einzug(sv, .042)], off=-.004, spalt=.001, fase=.002, tief=.02, h=.05, rand=.018); schnitt('glas_vorn', kab, KV, einzug(sv, .038), off=-.010, spalt=0, fase=.001, tief=0, h=.06, rand=.03)
    tf = auf(KV, dicht(TF, .04)); saeule = np.vstack([[(1.274, 1.986), (auf(KV, [(9.243, 1.99)])[0, 0], 1.986)], tf[tf[:, 1] > 2.0] + [-.009, 0], [(1.300, 3.045)]]); schnitt('lack', kab, KV, saeule, beide=True, **lk)
    for u0, u1, b in ((-.95, -.05, 1), (.05, .98, 1)):                                                                                                        # Wischer
        P = KV.heben(kab, bogen([(u0, 2.095), ((u0 + u1) / 2, 2.115), (u1, 2.165)], 8)); N = norm(kab, P); rohr('gummi', P + N * .018, .008, 6); rohr('schwarz', P[2:-3:2] + N[2:-3:2] * .030, .006, 6); A = KV.heben(kab, [((u0 + u1) / 2 + .32, 2.02), ((u0 + u1) / 2, 2.115)]); rohr('schwarz', bogen([A[0] + [0, .02, 0], (A[0] + A[1]) / 2 + [0, .045, 0], A[1] + [0, .036, 0]], 5), .010, 7); drehg('schwarz', [(0, .03), (.022, .028), (.026, .02), (.026, -.01)][::-1], A[0] + [0, .01, 0], (0, 1, .2), 14)
    # Stirn über der Scheibe, Dach
    uH = auf(KO, [(YK + .022, 3.2)])[0, 0]; schnitt('lack', kab, KO, ecken([(-uH, 3.058), (uH, 3.058), (uH, 3.440), (-uH, 3.440)], .02), **{**lk, 'h': .055})
    u = np.linspace(-uH, uH, 110); O, D = KO.strahl(u, np.full(len(u), 3.10)); R = []
    def treffer(O, D, w=1.4):
        a = np.zeros(len(O)); b = np.full(len(O), w)
        for _ in range(28): m = (a + b) / 2; i = kab(*(O + D * m[:, None]).T) < 0; a = np.where(i, m, a); b = np.where(i, b, m)
        return O + D * a[:, None]
    f0 = np.arctan2(3.447 - 3.10, np.linalg.norm(KO.heben(kab, st(u, np.full(len(u), 3.447)))[:, :2] - O[:, :2], axis=1))
    for t in np.linspace(0, 1, 14): f = f0 + (PI / 2 - f0) * t; R.append(treffer(O, D * np.cos(f)[:, None] + A_([0, 0, 1.]) * np.sin(f)[:, None]))
    netz('lack', kab, np.stack(R)); gx, gy = np.meshgrid(np.linspace(-.80, .80, 14), np.linspace(YK + .022, 8.55, 14), indexing='ij'); netz('lack', kab, treffer(st(gx.ravel(), gy.ravel(), np.full(gx.size, 3.1)), np.tile([0, 0, 1.], (gx.size, 1))).reshape(14, 14, 3)); schale('dunkel', KO, -uH, uH, 3.05, 3.46, -.04, 60, 5)
    for x in (-.80, -.40, 0, .40, .80): P = KO.heben(kab, [(x, 3.385)])[0]; n = norm(kab, P[None])[0]; kiste('schwarz', (.120, .050, .034), P + n * .012, .012, (-.5, 0, 0)); kiste('led_dach', (.090, .030, .022), P + n * .028, .009, (-.5, 0, 0))
    schnitt('visier', kab, KO, ecken([(-1.13, 2.935), (1.13, 2.935), (1.13, 3.085), (-1.13, 3.085)], .04), off=.085, spalt=0, fase=.003, tief=.008, h=.05, rand=.02); [kiste('schwarz', (.03, .10, .03), KO.heben(kab, [(x, 3.075)])[0] + [0, .04, 0], .006, k=1) for x in (-1.0, -.35, .35, 1.0)]
    # Rückwand, Windleitbleche seitlich und oben
    kiste('schwarz', (2.36, .030, 2.30), (0, YK + .015, 2.30), .02, k=1); kiste('lack', (.024, .250, 2.10), (1.205, 7.290, 2.36), .010, beide=True); kiste('gummi', (.012, .035, 2.08), (1.207, 7.158, 2.36), .005, k=1, beide=True)
    # Türgriff, Zierlinie, Leuchte am Kotflügel
    P = KS.heben(kab, [(8.33, 1.70)])[0]; kiste('schwarz', (.012, .210, .085), P + [-.001, 0, 0], .005, beide=True); kiste('schwarz_glanz', (.020, .165, .030), P + [.016, 0, .012], .009, beide=True); P = KS.heben(kab, [(8.43, 1.232)])[0]; kiste('schwarz', (.016, .115, .042), P + [.004, 0, 0], .007, beide=True, k=1); kiste('led_seite', (.010, .092, .026), P + [.012, 0, 0], .005, beide=True, k=1)
    # Spiegel: Gehäuse mit zwei Gläsern, Arme, Rampenspiegel
    kiste('lack', (.262, .115, .760), (1.480, 9.262, 2.440), .055, beide=True, k=4); kiste('schwarz', (.268, .050, .766), (1.480, 9.212, 2.440), .024, beide=True, k=3); kiste('spiegel', (.226, .008, .440), (1.480, 9.1845, 2.565), .0035, beide=True, k=1); kiste('spiegel', (.226, .008, .215), (1.480, 9.1845, 2.205), .0035, beide=True, k=1)
    for z in (2.76, 2.12): rohr('schwarz', bogen([(1.205, 9.20, z + .03), (1.29, 9.245, z + .022), (1.40, 9.262, z)], 6), .024, 9, True); kiste('schwarz', (.03, .11, .11), (1.205, 9.185, z + .03), .012, beide=True)

def innenraum():
    kiste('innen', (2.30, 1.75, .05), (0, 8.35, 1.42), .01, k=1); kiste('innen', (2.20, .42, .40), (0, 9.02, 1.86), .09, k=3); kiste('innen', (.74, .30, .20), (-.56, 8.86, 2.02), .07, k=3); kiste('innen', (2.2, .04, 1.5), (0, 7.62, 2.30), .02, k=1)
    for s in (-1, 1): x = s * .56; kiste('sitz', (.52, .50, .16), (x, 8.36, 1.90), .06, k=3); kiste('sitz', (.50, .15, .72), (x, 8.09, 2.28), .06, (-.12, 0, 0), k=3); kiste('sitz', (.28, .11, .20), (x, 8.02, 2.72), .045, (-.1, 0, 0), k=3); kiste('innen', (.30, .30, .38), (x, 8.36, 1.62), .04, k=1)
    a = np.linspace(0, 2 * PI, 33); M, p = matrix((-.56, 8.715, 2.14), (math.radians(38), 0, 0)); rohr('innen', st(np.cos(a) * .225, np.sin(a) * .225, 0 * a) @ M.T + p, .016, 8); kiste('innen', (.12, .10, .04), p, .015, (math.radians(38), 0, 0)); [kiste('innen', (.42, .03, .02), p, .008, (math.radians(38), 0, 0), k=1)]
    # Fahrer als dunkle Gestalt ohne Gesicht
    drehg('gestalt', [(0, 0), (.17, .0), (.185, .10), (.175, .28), (.205, .44), (.185, .53), (.09, .585), (.060, .60), (.060, .66), (0, .66)], (-.56, 8.22, 1.96), (0, .06, 1), 26); drehg('gestalt', [(0, -.135), (.05, -.125), (.085, -.07), (.098, .01), (.088, .085), (.050, .128), (0, .138)], (-.56, 8.275, 2.725), (0, .05, 1), 22)
    for s in (-1, 1): rohr('gestalt', bogen([(-.56 + s * .185, 8.24, 2.44), (-.56 + s * .255, 8.38, 2.21), (-.56 + s * .17, 8.60, 2.20)], 6), .050, 10)
    kiste('led_instr', (.30, .006, .09), (-.56, 8.735, 2.075), .01, (-.5, 0, 0), k=1); kiste('led_instr', (.20, .006, .11), (-.05, 8.80, 2.05), .01, (-.4, 0, 0), k=1)

# ==================== Räder (Achse x, Außenseite +x, Nullpunkt Radmitte) ====================
def raeder():
    H = .1575; T = RAD - .014
    pr = [(.284, -.108), (.290, -.122), (.312, -.134), (.350, -.150), (.392, -.1575), (.430, -.1560), (.462, -.1500), (.478, -.1445), (T - .004, -.1330), (T, -.126), (T, .126), (T - .004, .1330), (.478, .1445), (.474, .1462), (.462, .1500), (.4585, .1530), (.4545, .1512), (.430, .1560), (.392, .1575), (.374, .1552), (.3715, .1580), (.3675, .1540), (.350, .150), (.326, .1405), (.3235, .1428), (.3200, .1380), (.312, .134), (.290, .122), (.284, .108)]
    drehg('rt_gummi', pr, (0, 0, 0), (1, 0, 0), 84, knick=50)
    V, N, I = [], [], []; n = int(58 / FEIN); da = 2 * PI / n                                                          # Profil: fünf Rippen aus schrägen Klötzen, Schulter nach unten gezogen
    def block(x0, x1, a0, a1, sch, r0=T - .002):
        r = lambda x: RAD - 26 * max(0, abs(x) - .085) ** 2.; o = len(V); P = [(x0, a0), (x1, a0 + sch), (x1, a1 + sch), (x0, a1)]; c = lambda x, a, q: (x, math.sin(a) * q, math.cos(a) * q)
        top = [c(x * .985 + .015 * (x0 + x1) / 2, a, r(x)) for x, a in P]; bot = [c(x, a, r0 - .3 * max(0, abs(x) - .12)) for x, a in P]; m = np.mean(top, 0); m = m * [0, 1, 1]; m /= np.linalg.norm(m); V.extend(top); N.extend([m] * 4); I.extend([(o, o + 1, o + 2), (o, o + 2, o + 3)])
        for i in range(4): j = (i + 1) % 4; q = [top[i], top[j], bot[j], bot[i]]; e = np.cross(A_(q[1]) - q[0], A_(q[3]) - q[0]); e /= max(np.linalg.norm(e), 1e-9); e = e if (A_(q[0]) - np.mean(top + bot, 0)) @ e > 0 else -e; k = len(V); V.extend(q); N.extend([e] * 4); I.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    for i in range(n):
        a = i * da
        for x0, x1, v, w, sch in ((-.150, -.092, .04, .80, .10), (-.084, -.034, .50, .84, -.16), (-.026, .026, .16, .86, .16), (.034, .084, .62, .84, -.16), (.092, .150, .22, .80, -.10)): block(x0, x1, a + v * da, a + (v + w) * da, sch * da)
    V, N, I = A_(V), A_(N), A_(I); q = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); s = (q * N[I[:, 0]]).sum(1) < 0; I[s] = I[s][:, ::-1]; dazu('rt_profil', V, N, I)
    KX = Karte(lambda a, b: (st(-1 + 0 * a, a, b), st(1 + 0 * a, 0, 0)), lambda P: P[:, [1, 2]], 2.); kreis = lambda r, n, cy=0., cz=0., e=1., w0=0.: A_([(cy + math.cos(w0) * r * math.cos(t) - math.sin(w0) * r * e * math.sin(t), cz + math.sin(w0) * r * math.cos(t) + math.cos(w0) * r * e * math.sin(t)) for t in np.linspace(0, 2 * PI, n, endpoint=False)])
    def scheibe(vor, hf, ra, ri, nl=10):
        F = lambda x, y, z: x - hf(np.hypot(y, z)); L = [kreis(.0285, 18, .2125 * math.cos(w), .2125 * math.sin(w), 1.28, w) for w in np.arange(nl) * 2 * PI / nl]; schnitt(vor + 'felge', F, KX, kreis(ra, 72), [kreis(ri, 40)] + L, h=.022, spalt=0, fase=.004, tief=.022, rand=.012)
    # Vorderrad: Schüssel nach außen gewölbt
    hv = lambda r: np.interp(r, [0, .10, .135, .185, .215, .250, .275], [.118, .118, .118, .114, .100, .082, .074]); scheibe('rv_', hv, .266, .104)
    drehg('rv_felge', [(.258, .070), (.266, .078), (.272, .096), (.283, .110), (.297, .118), (.3015, .1245), (.2990, .1290), (.2930, .1262), (.285, .118)][::-1], (0, 0, 0), (1, 0, 0), 72, knick=60); drehg('rv_felge', [(.285, .118), (.268, .100), (.262, .06), (.262, -.10), (.285, -.118)], (0, 0, 0), (1, 0, 0), 48); drehg('rv_nabe', [(.108, .100), (.108, .128), (.104, .136), (.090, .140), (.086, .160), (.080, .166), (.030, .170), (0, .171)], (0, 0, 0), (1, 0, 0), 44)
    # Hinterrad außen: tiefe Schüssel, Nabe mit Flansch
    hh = lambda r: np.interp(r, [0, .10, .16, .20, .235, .258], [-.050, -.050, -.050, -.046, -.030, -.012]); scheibe('rh_', hh, .252, .118)
    drehg('rh_felge', [(.250, -.024), (.2545, -.008), (.2585, .040), (.266, .086), (.283, .108), (.297, .118), (.3015, .1245), (.2990, .1290), (.2930, .1262), (.285, .118)][::-1], (0, 0, 0), (1, 0, 0), 72, knick=60); drehg('rh_nabe', [(.120, -.052), (.120, .020), (.116, .030), (.112, .032), (.092, .036), (.090, .064), (.084, .070), (.030, .072), (0, .072)], (0, 0, 0), (1, 0, 0), 44)
    for vor, x0, rb, nb in (('rv_', .1165, .058, 6), ('rh_', -.050, .101, 10)):
        for w in np.arange(10) * 2 * PI / 10 + PI / 10: p = (x0, .1675 * math.cos(w), .1675 * math.sin(w)); drehg(vor + 'mutter', [(.026, 0), (.026, .004), (.021, .008)], p, (1, 0, 0), 14); drehk(vor + 'mutter', [(.0185, .004), (.0185, .028), (.015, .032), (.0115, .032), (.0115, .046), (.009, .049), (0, .049)], p, (1, 0, 0), 6 if not GROB else 8)
        for w in np.arange(nb) * 2 * PI / nb: schraube(vor + 'mutter', ((.139 if vor == 'rv_' else .032), rb * math.cos(w), rb * math.sin(w)) if vor == 'rh_' else (.168, rb * math.cos(w), rb * math.sin(w)), (1, 0, 0), .009, .008)

# ==================== Ausgabe ====================
def ausgeben():
    ges = {}; bpy.ops.wm.read_factory_settings(use_empty=True)
    for m, L in TEILE.items():
        V, N, I = [], [], []; o = 0
        for v, n, i in L: V.append(v); N.append(n); I.append(i + o); o += len(v)
        V, N, I = np.vstack(V), np.vstack(N), np.vstack(I); s = np.round(np.hstack([V * 2e4, N * 60])).astype(np.int64); _, e, inv = np.unique(s, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); V, N, I = V[e], N[e], inv[I]; I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
        me = bpy.data.meshes.new(m); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(I) * 3); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(0, len(I) * 3, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); me.update(); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); me.normals_split_custom_set_from_vertices(N.astype(np.float32).tolist())
        ma = bpy.data.materials.new(m); me.materials.append(ma); bpy.context.scene.collection.objects.link(bpy.data.objects.new(m, me)); ges[m] = len(I)
    print('Dreiecke', sum(ges.values()), dict(sorted(ges.items(), key=lambda q: -q[1])))
for f_ in (rahmen, plane, aufbau, seiten, haus, innenraum, raeder):
    try: t_ = time.time(); f_(); print(f_.__name__, round(time.time() - t_, 1), 's')
    except Exception:
        import traceback; traceback.print_exc()
ausgeben(); os.makedirs(AUS, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(AUS, 'laster.glb'), export_format='GLB', export_yup=False, export_texcoords=False, export_normals=True, export_tangents=False, export_materials='EXPORT', export_animations=False); print('laster.glb', round(os.path.getsize(os.path.join(AUS, 'laster.glb')) / 1e6, 2), 'MB')
print('fertig', round(time.time() - T0, 1), 's')
