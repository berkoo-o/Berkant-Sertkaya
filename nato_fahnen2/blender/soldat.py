# Soldatin und Soldat für „32 Fahnen“ (Fassung 2): Körper, Kleidung mit gerechneten Falten, Weste, Helm, Stiefel, Hände. Nur Prozessor, keine Grafikkarte.
# Aufruf: blender --background --factory-startup --python nato_fahnen2/blender/soldat.py -- <Zwischenordner> <Schritt> [<Schritt> …]
#   stoff   Jacke und Hose als Stoff rechnen (Federnetz: Stoff wird länger als der Körper, staut sich an Ellbogen, Knien, Koppel, Stiefeln)
#   teile   Kopf, Helm, Weste, Gerät, Handschuhe, Stiefel als glatte Volumen (OpenVDB), Nähte und Taschen auf dem Stoff
#   netz    leichte Netze (nah und Truppe), Abwicklung, Bilder (Normalen, Verschattung, Tarnfelder), Gewichte -> nato_fahnen2/modelle/soldat_*.bin/.png
#   hand    Handschuh-Hand für Nahaufnahmen -> modelle/soldat_hand.*
#   bild    Vorschau des feinen Modells (Cycles auf dem Prozessor)
# Maße in Metern, z oben, Blick nach −y, linke Seite des Soldaten = +x. Ruhehaltung: Arme schräg nach unten, Beine leicht auseinander.
import bpy, sys, os, time, json, math
sys.path.append(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs/Python/Python313/Lib/site-packages'))   # nur scipy
import numpy as np, openvdb as vdb
from scipy import ndimage, sparse
from scipy.spatial import cKDTree
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'modelle'); ARG = sys.argv[sys.argv.index('--') + 1:]; TMP = ARG[0]; SCHRITTE = ARG[1:]
T0 = time.time(); F = np.float32
def sag(*a): print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
A = lambda *a: np.array(a, np.float64)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ---------- Gelenke (Ruhehaltung) ----------
SW = math.radians(42); OA, UA = 0.292, 0.262
def gelenke():
    J = {'becken': A(0, 0, .985), 'lende': A(0, .008, 1.09), 'brust': A(0, .014, 1.26), 'hals': A(0, .020, 1.515), 'kopf': A(0, .004, 1.597)}
    for n, s in (('L', 1), ('R', -1)):
        J['schluessel' + n] = A(.03 * s, .005, 1.462); S = A(.178 * s, .014, 1.452); J['ober' + n] = S
        E = S + OA * A(math.sin(SW) * s, .03, -math.cos(SW)) / math.sqrt(1 + .03 ** 2); J['unter' + n] = E
        d = A(math.sin(SW) * s, -.20, -math.cos(SW)); d /= np.linalg.norm(d); W = E + UA * d; J['hand' + n] = W; J['griff' + n] = W + .085 * d; J['spitze' + n] = W + .19 * d
        J['schenkel' + n] = A(.092 * s, .004, .955); J['schien' + n] = A(.102 * s, -.004, .525); J['fuss' + n] = A(.108 * s, .020, .112); J['zehen' + n] = A(.116 * s, -.118, .035)
    return J
J = gelenke()

# ---------- Volumen ----------
def gitter(lo, hi, h):
    ax = [np.arange(l, u + h, h, dtype=F) for l, u in zip(lo, hi)]; return ax, np.meshgrid(*ax, indexing='ij', sparse=True)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * F(.25)
def smax(a, b, k): return -smin(-a, -b, k)
def rk(P, a, b, r1, r2):  # Kapsel mit zwei Radien
    X, Y, Z = P; a = [F(v) for v in a]; b = [F(v) for v in b]; d = [q - p for p, q in zip(a, b)]; L = sum(v * v for v in d)
    h = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / L, 0, 1)
    return np.sqrt((X - a[0] - h * d[0]) ** 2 + (Y - a[1] - h * d[1]) ** 2 + (Z - a[2] - h * d[2]) ** 2) - (F(r1) + F(r2 - r1) * h)
def kug(P, c, r): return np.sqrt((P[0] - F(c[0])) ** 2 + (P[1] - F(c[1])) ** 2 + (P[2] - F(c[2])) ** 2) - F(r)
def ell(P, c, r):
    q = [(p - F(m)) / F(s) for p, m, s in zip(P, c, r)]; k0 = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2); k1 = np.sqrt((q[0] / F(r[0])) ** 2 + (q[1] / F(r[1])) ** 2 + (q[2] / F(r[2])) ** 2); return k0 * (k0 - 1) / np.maximum(k1, F(1e-6))
def dose(x, y, z, a, b, c, r):  # Quader mit runden Kanten: halbe Maße a, b, c
    qx, qy, qz = np.abs(x) - F(a - r), np.abs(y) - F(b - r), np.abs(z) - F(c - r)
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - F(r)
def dreh(P, c, rx=0, ry=0, rz=0):  # Weltpunkte in das örtliche System einer gedrehten Dose (Drehung in Grad, x→y→z)
    a, b, g = [math.radians(v) for v in (rx, ry, rz)]; Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Rz = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
    M = (Rz @ Ry @ Rx).T; q = [p - F(m) for p, m in zip(P, c)]; return [F(M[i, 0]) * q[0] + F(M[i, 1]) * q[1] + F(M[i, 2]) * q[2] for i in range(3)]
class Rumpf:  # Querschnitte: z, halbe Breite, Tiefe vorn, Tiefe hinten, Exponent, Mitte y
    def __init__(s, R, zu=0.): s.R = np.array(R, float); s.zu = zu
    def ring(s, Z, w):
        z = np.asarray(Z, F); r = s.R; out = []
        for k in range(1, 6): out.append(F(np.interp(z, r[:, 0], r[:, k])) if k > 3 else F(np.interp(z, r[:, 0], r[:, k])) + F(w))
        return out
    def d(s, P, w=0.):  # ungefährer Abstand zur Wand (waagerecht gemessen)
        X, Y, Z = P; W, V, H, n, m = s.ring(Z, w); y = Y - m; D = np.where(y < 0, V, H); ax, ay = np.abs(X), np.abs(y); N = ((ax / W) ** n + (ay / D) ** n) ** (1 / n); q = np.sqrt(ax * ax + ay * ay); return q * (1 - 1 / np.maximum(N, F(.05))) * F(.93)
KR = Rumpf([[.80, .150, .070, .110, 2.2, .012], [.88, .168, .088, .118, 2.2, .010], [.96, .172, .098, .114, 2.2, .006], [1.03, .162, .101, .100, 2.2, .004], [1.10, .150, .100, .090, 2.2, .004], [1.20, .154, .106, .094, 2.3, .006], [1.30, .164, .114, .103, 2.5, .008], [1.38, .172, .108, .106, 2.6, .010], [1.44, .160, .084, .094, 2.4, .012], [1.475, .118, .062, .076, 2.2, .016], [1.51, .066, .054, .060, 2.0, .018], [1.60, .056, .056, .056, 2.0, .014]])
def koerper(P):  # nackter Körper ohne Kopf (nur Auflage für den Stoff)
    d = np.maximum(KR.d(P), np.maximum(F(.83) - P[2], P[2] - F(1.60)))
    for s in 'LR':
        g = lambda n: J[n + s]; d = smin(d, smin(rk(P, g('ober'), g('unter'), .060, .043), rk(P, g('unter'), g('hand'), .043, .028), .02), .05)
        d = smin(d, smin(rk(P, g('schenkel') + A(0, .004, -.03), g('schien'), .086, .056), rk(P, g('schien'), g('fuss'), .055, .038), .03), .03); wade = g('schien') * .72 + g('fuss') * .28 + A(0, .022, 0); d = smin(d, ell(P, wade, (.048, .048, .11)), .03)
        d = smin(d, ell(P, A(.075 * (1 if s == 'L' else -1), .068, .90), (.082, .075, .085)), .05)   # Gesäß
    return d
def netzaus(f, ax, iso=0.):  # Volumen → Netz
    h = float(ax[0][1] - ax[0][0]); G = vdb.FloatGrid(background=float(6 * h)); G.copyFromArray(np.clip(f, -6 * h, 6 * h).astype(F)); P, T, Q = G.convertToPolygons(isovalue=float(iso), adaptivity=0.)
    P = np.asarray(P, float) * h + A(*[a[0] for a in ax]); Q = np.asarray(Q, np.int64)
    a, b, c = P[Q[:, 0]], P[Q[:, 1]], P[Q[:, 2]]; n = np.cross(b - a, c - a); m = (a + c) / 2; aussen = np.sign(np.median(np.einsum('ij,ij->i', n[::97], grad(f, ax, m[::97])))) ; return P, (Q if aussen > 0 else Q[:, ::-1])
def tast(f, ax, P, o=1): h = float(ax[0][1] - ax[0][0]); return ndimage.map_coordinates(f, ((P - A(*[a[0] for a in ax])) / h).T, order=o, mode='nearest')
def grad(f, ax, P): h = float(ax[0][1] - ax[0][0]); return np.stack([tast(f, ax, P + e) - tast(f, ax, P - e) for e in np.eye(3) * h], 1) / (2 * h)
def normalen(P, Q):
    a, b, c, d = [P[Q[:, k]] for k in range(4)] if Q.shape[1] == 4 else [P[Q[:, 0]], P[Q[:, 1]], P[Q[:, 2]], P[Q[:, 2]]]; n = np.cross(c - a, d - b) if Q.shape[1] == 4 else np.cross(b - a, c - a); N = np.zeros_like(P)
    for k in range(Q.shape[1]):
        for i in range(3): N[:, i] += np.bincount(Q[:, k], n[:, i], len(P))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def putzen(P, Q, *mit):
    u = np.zeros(len(P), bool); u[Q.ravel()] = True; k = np.cumsum(u) - 1; return (P[u], k[Q]) + tuple(m[u] for m in mit)
def kanten(Q): e = np.concatenate([Q[:, [i, (i + 1) % Q.shape[1]]] for i in range(Q.shape[1])]); e.sort(1); return np.unique(e, axis=0)
def feiner(P, Q, *mit):  # jedes Viereck in vier (geglättet nach Catmull und Clark, Ränder bleiben)
    n = len(P); E = np.concatenate([Q[:, [i, (i + 1) % 4]] for i in range(4)]); Es = np.sort(E, 1); U, inv, cnt = np.unique(Es, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); m = len(U); q = len(Q)
    def teil(V, glatt):
        V = V.reshape(n, -1); fc = V[Q].mean(1); em = (V[U[:, 0]] + V[U[:, 1]]) / 2; W = V
        if glatt:
            s = np.zeros((m, V.shape[1])); [np.add.at(s, inv[i * q:(i + 1) * q], fc) for i in range(4)]; inn = cnt == 2; ep = em.copy(); ep[inn] = (V[U[inn, 0]] + V[U[inn, 1]] + s[inn]) / 4
            val = np.bincount(U.ravel(), minlength=n)[:, None]; Fm = np.zeros_like(V); [np.add.at(Fm, Q[:, i], fc) for i in range(4)]; nf = np.bincount(Q.ravel(), minlength=n)[:, None]; Em = np.zeros_like(V); np.add.at(Em, U[:, 0], em); np.add.at(Em, U[:, 1], em); W = (Fm / np.maximum(nf, 1) + 2 * Em / np.maximum(val, 1) + (val - 3) * V) / np.maximum(val, 1)
            rand = np.zeros(n, bool); rand[U[~inn].ravel()] = True; rb = U[~inn]; S = np.zeros_like(V); np.add.at(S, rb[:, 0], V[rb[:, 1]]); np.add.at(S, rb[:, 1], V[rb[:, 0]]); W[rand] = V[rand] * .75 + S[rand] * .125; em = ep
        return np.concatenate([W, em, fc])
    e = [n + inv[i * q:(i + 1) * q] for i in range(4)]; f = n + m + np.arange(q); N = np.concatenate([np.stack([Q[:, i], e[i], f, e[(i + 3) % 4]], 1) for i in range(4)]); return (teil(P, True), N) + tuple(teil(v, False).reshape((-1,) + v.shape[1:]) for v in mit)
_r = np.random.default_rng(5)
def rauschfeld(P, l, saat=0, okt=3):  # glattes Raumrauschen, Mittel 0, etwa −1 … 1
    o = np.zeros(len(P)); a = 1.; g = 0
    for k in range(okt):
        n = 24; G = np.random.default_rng(100 * saat + k).standard_normal((n, n, n)); G = ndimage.gaussian_filter(G, .8, mode='wrap'); G /= G.std(); o += a * ndimage.map_coordinates(G, (P / l * 2 ** k + 7.3 * k + saat).T, order=3, mode='grid-wrap'); g += a * a; a *= .5
    return o / math.sqrt(g) / 1.6

# ---------- Stoff ----------
# Örtliche Lage auf Arm und Bein: t = 0 … 1 entlang Oberarm (Oberschenkel), 1 … 2 entlang Unterarm (Schienbein), u = Bogenmaß um die Achse (m), 0 = außen, nach vorn wachsend
def glied(P, a, b, c, aussen):
    A1, A2 = b - a, c - b; L1, L2 = np.linalg.norm(A1), np.linalg.norm(A2); t1 = np.einsum('ij,j->i', P - a, A1) / L1 ** 2; t2 = np.einsum('ij,j->i', P - b, A2) / L2 ** 2
    m = A1 / L1 + A2 / L2; unten = (P - b) @ m > 0; t = np.where(unten, 1 + np.maximum(t2, 0), np.minimum(t1, 1)); ax = np.where(unten[:, None], A2 / L2, A1 / L1); fu = np.where(unten[:, None], b + np.maximum(t2, 0)[:, None] * A2, a + np.minimum(t1, 1)[:, None] * A1)
    q = P - fu; q -= np.einsum('ij,ij->i', q, ax)[:, None] * ax; r = np.linalg.norm(q, axis=1); o = aussen - np.einsum('j,ij->i', aussen, ax)[:, None] * ax; o /= np.linalg.norm(o, axis=1, keepdims=True); v = A(0, -1, 0) - ax * (-ax[:, 1:2]); v -= np.einsum('ij,ij->i', v, o)[:, None] * o; v /= np.linalg.norm(v, axis=1, keepdims=True)
    return t, np.arctan2(np.einsum('ij,ij->i', q, v), np.einsum('ij,ij->i', q, o)), r, ax
def arm(P, s): k = 1 if s == 'L' else -1; return glied(P, J['ober' + s], J['unter' + s], J['hand' + s], A(k, 0, .9))
def bein(P, s): k = 1 if s == 'L' else -1; return glied(P, J['schenkel' + s], J['schien' + s], J['fuss' + s], A(k, 0, 0))
JR = Rumpf([[.80, .200, .118, .150, 2.3, .012], [.88, .198, .118, .144, 2.3, .010], [.96, .192, .118, .134, 2.3, .006], [1.015, .184, .117, .118, 2.3, .004], [1.10, .182, .122, .114, 2.3, .004], [1.20, .184, .127, .116, 2.4, .006], [1.30, .190, .133, .124, 2.6, .008], [1.38, .194, .126, .126, 2.7, .010], [1.44, .180, .100, .112, 2.4, .012], [1.475, .134, .076, .092, 2.2, .016], [1.51, .080, .066, .074, 2.0, .018], [1.60, .070, .066, .070, 2.0, .014]])
def jacke0(P):
    d = np.maximum(JR.d(P), P[2] - F(1.60))
    for s in 'LR': g = lambda n: J[n + s]; ri = (g('hand') - g('unter')); d = smin(d, smin(rk(P, g('ober') + A(0, 0, -.006), g('unter'), .066, .062), rk(P, g('unter'), g('hand') + ri * .1, .061, .042), .02), .045)
    return d
HR = Rumpf([[.78, .185, .105, .125, 2.3, .012], [.88, .188, .106, .134, 2.3, .010], [.96, .184, .108, .126, 2.3, .006], [1.03, .172, .110, .110, 2.3, .004], [1.12, .168, .110, .104, 2.3, .004]])
def hose0(P):
    d = np.maximum(HR.d(P), F(.83) - P[2])
    for s in 'LR': g = lambda n: J[n + s]; k = 1 if s == 'L' else -1; d = smin(d, smin(rk(P, g('schenkel') + A(.004 * k, .006, -.04), g('schien'), .100, .074), rk(P, g('schien'), g('fuss'), .074, .056), .03), .025)
    return d
WZ = (1.075, 1.435)                                    # Weste: Unterkante, Oberkante
def simuliere(P, Q, B, ax, laenger, fest, hoechst, n, zug=.0, biege=.10, schwer=1.2e-5):  # Jacobi-Federnetz: Längen angleichen, Knicke glätten, außen am Körper bleiben
    E = kanten(Q); L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); D = np.concatenate([Q[:, [0, 2]], Q[:, [1, 3]]]); K = np.concatenate([E, D]); R = np.linalg.norm(P[K[:, 0]] - P[K[:, 1]], axis=1) * laenger((P[K[:, 0]] + P[K[:, 1]]) / 2, (P[K[:, 1]] - P[K[:, 0]]))
    N = len(P); M = len(K); G = sparse.csr_matrix((np.r_[np.ones(M), -np.ones(M)], (np.r_[K[:, 0], K[:, 1]], np.r_[np.arange(M)] * 1 if False else np.r_[np.arange(M), np.arange(M)])), (N, M)); gr = np.bincount(K.ravel(), minlength=N)[:, None]
    ne = sparse.csr_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)); gn = np.bincount(E.ravel(), minlength=N)[:, None]; X = P.copy(); V = np.zeros_like(X); no = normalen(X, Q); X += no * (rauschfeld(P, .05, 3)[:, None] * .0022 + rauschfeld(P, .16, 4)[:, None] * .002); X[fest] = P[fest]; hm = hoechst(P); Pf = P[fest].copy()
    for i in range(n):
        Y = X + V * .90; Y[:, 2] -= schwer; X0 = X
        for _ in range(3):
            d = Y[K[:, 0]] - Y[K[:, 1]]; l = np.linalg.norm(d, axis=1); c = (R - l) / np.maximum(l, 1e-9) * .5; c = np.where(c > 0, c, c * 1.0); Y = Y + (G @ (d * c[:, None])) / gr * 1.7
        lap = (ne @ Y) / gn - Y; Y += biege * (lap - .5 * ((ne @ lap) / gn))
        for lo in (0,):
            f = tast(B, ax, Y); g = grad(B, ax, Y); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); zu = np.maximum(.004 - f, 0) - np.maximum(f - hm, 0) * .5; Y += g * zu[:, None]
        Y[fest] = Pf; V = Y - X; m = np.linalg.norm(V, axis=1, keepdims=True); V *= np.minimum(1, .004 / np.maximum(m, 1e-9)); X = X + V if i else Y
    return X
def rand(Q): E = np.concatenate([np.sort(Q[:, [i, (i + 1) % 4]], 1) for i in range(4)]); U, c = np.unique(E, axis=0, return_counts=True); return np.unique(U[c == 1])
def buckel(x, m, b): return np.exp(-((x - m) / b) ** 2)
def stoff():
    ax, G = gitter((-.62, -.24, .05), (.62, .26, 1.62), .008); B = koerper(G).astype(F); sag('Körper', B.shape); out = {}
    axh, H = gitter((-.62, -.24, .15), (.62, .26, 1.62), .0095)
    # Jacke
    P, Q = netzaus(jacke0(H), axh); m = P[Q].mean(1); tl, tr = arm(m, 'L')[0], arm(m, 'R')[0]; k = (m[:, 2] > .872) & ~((m[:, 2] > 1.512) & (np.abs(m[:, 0]) < .115)) & ~((m[:, 0] > .2) & (tl > 1.985)) & ~((m[:, 0] < -.2) & (tr > 1.985)); P, Q = putzen(P, Q[k])
    for _ in range(3): P += .5 * (glatt(P, Q) - P)
    b = rand(Q)      # Säume gerade ziehen
    for S, k in (('L', 1), ('R', -1)): i = b[P[b, 0] * k > .3]; t, _, _, a = arm(P[i], S); P[i] += a * ((1.985 - t) * UA)[:, None]
    i = b[P[b, 2] < .95]; i = i[np.abs(P[i, 0]) < .3]; P[i, 2] = .866
    def lj(M, D):
        D = D / np.linalg.norm(D, axis=1, keepdims=True); s = np.where(M[:, 0] > 0, 1, -1); o = np.zeros(len(M)); r = np.zeros(len(M)); ar = np.zeros(len(M))
        for S, k in (('L', 1), ('R', -1)):
            t, u, _, a = arm(M, S); i = (s == k) & (np.abs(M[:, 0]) > .19); g = sm(.19, .25, np.abs(M[:, 0])); c = np.einsum('ij,ij->i', D, a) ** 2; q = 1.10 + .13 * buckel(t, 1.0, .30) + .15 * buckel(t, 1.85, .24) + .03 * buckel(t, .35, .3); o = np.where(i, g * (c * q + (1 - c) * 1.035), o); ar = np.where(i, g, ar)
        c = D[:, 2] ** 2; q = 1.07 + .06 * buckel(M[:, 2], 1.03, .05); return o + (1 - ar) * (c * q + (1 - c) * (1.05 + .06 * (1 - sm(.88, .97, M[:, 2]))))
    def hj(P):  # größter Abstand vom Körper: unter Weste und Koppel liegt der Stoff an
        w = sm(WZ[0] - .02, WZ[0] + .02, P[:, 2]) * (1 - sm(WZ[1] - .02, WZ[1] + .01, P[:, 2])) * (1 - sm(.185, .215, np.abs(P[:, 0]))); g = buckel(P[:, 2], 1.012, .020) * (np.abs(P[:, 0]) < .23); return .20 * (1 - np.maximum(w, g)) + .012 + .0 * w
    ta = np.where(P[:, 0] > 0, arm(P, 'L')[0], arm(P, 'R')[0]); fest = ((P[:, 2] > 1.500) & (np.abs(P[:, 0]) < .118)) | ((np.abs(P[:, 0]) > .3) & (ta > 1.955)); sag('Jacke', len(P)); X = simuliere(P, Q, B, ax, lj, np.where(fest)[0], hj, 260); P2, Q2, R2, f2 = feiner(X, Q, P, fest.astype(float)); sag('Jacke fein', len(P2))
    X = simuliere(P2, Q2, B, ax, lambda M, D: 1.022, np.where(f2 > .99)[0], lambda q: hj(R2), 110, biege=.045, schwer=4e-6); out['jacke'] = (X, Q2, R2); sag('Jacke fertig')
    # Hose
    P, Q = netzaus(hose0(H), axh); m = P[Q].mean(1); k = (m[:, 2] < 1.04) & (m[:, 2] > .238); P, Q = putzen(P, Q[k])
    for _ in range(3): P += .5 * (glatt(P, Q) - P)
    b = rand(Q); b = b[P[b, 2] < .5]; P[b, 2] = .236; unten = P[:, 2] < .258
    for S, k in (('L', 1), ('R', -1)):     # Bund am Stiefel zusammengezogen
        i = unten & (np.sign(P[:, 0]) == k); c = J['schien' + S] + (J['fuss' + S] - J['schien' + S]) * ((J['schien' + S][2] - .25) / (J['schien' + S][2] - J['fuss' + S][2])); d = P[i, :2] - c[:2]; r = np.linalg.norm(d, axis=1, keepdims=True); P[i, :2] = c[:2] + A(0, .008) + d / r * np.array([.067])
    Z = P.copy()
    def lh(M, D):
        D = D / np.linalg.norm(D, axis=1, keepdims=True); o = np.zeros(len(M))
        for S, k in (('L', 1), ('R', -1)):
            t, u, _, a = bein(M, S); c = np.einsum('ij,ij->i', D, a) ** 2; q = 1.055 + .10 * buckel(t, 1.02, .22) + .10 * buckel(t, .05, .14) + .19 * buckel(t, 1.60, .17); o = np.where(np.sign(M[:, 0]) == k, c * q + (1 - c) * 1.03, o)
        return o
    hh = lambda P: np.where(P[:, 2] > .99, .014, .25); fest = np.where((P[:, 2] > 1.02) | unten)[0]; sag('Hose', len(P)); X = simuliere(P, Q, B, ax, lh, fest, hh, 260); f = np.zeros(len(P)); f[fest] = 1; P2, Q2, R2, f2 = feiner(X, Q, P, f); X = simuliere(P2, Q2, B, ax, lambda M, D: 1.022, np.where(f2 > .99)[0], lambda q: np.where(R2[:, 2] > .99, .014, .25), 110, biege=.045, schwer=4e-6); out['hose'] = (X, Q2, R2)
    np.savez(f'{TMP}/stoff.npz', **{f'{n}_{k}': v for n, t in out.items() for k, v in zip('PQR', t)}); sag('Hose fertig', {n: len(t[0]) for n, t in out.items()})
def glatt(P, Q): E = kanten(Q); n = np.bincount(E.ravel(), minlength=len(P))[:, None]; S = np.zeros_like(P); np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]]); return S / n

# ---------- Vorschau ----------
def objekt(n, P, Q, farbe=None, glattschattiert=True):
    me = bpy.data.meshes.new(n); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, F).ravel()); k = Q.shape[1]; me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.astype(np.int32).ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, k, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(Q), glattschattiert)); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
    if farbe is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([farbe, np.ones((len(P), 1))], 1).astype(F).ravel())
    return o
def vorschau(teile, datei, kams, br=560, hh=1000, spp=20):  # teile: {name: (P, Q, Farbe oder Punktfarben)}, kams: [(Ort, Ziel, Brennweite)]
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.threads_mode = 'FIXED'; s.render.threads = 8; s.view_settings.view_transform = 'AgX'; s.render.resolution_x, s.render.resolution_y = br, hh; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    from mathutils import Vector
    for n, (P, Q, c) in teile.items():
        pf = isinstance(c, np.ndarray) and c.ndim == 2; o = objekt(n, P, Q, c if pf else None); m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .75
        if pf: a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value = (*c, 1)
        o.data.materials.append(m)
    so = bpy.data.lights.new('s', 'SUN'); so.energy = 4; so.angle = .03; so.color = (1, .86, .7); o = bpy.data.objects.new('s', so); s.collection.objects.link(o); o.rotation_euler = Vector((.62, .55, -.55)).to_track_quat('-Z', 'Y').to_euler()
    objekt('boden', A([-9, -9, 0], [9, -9, 0], [9, 9, 0], [-9, 9, 0]), np.array([[0, 1, 2, 3]])); bild = []
    for i, (ort, ziel, f) in enumerate(kams):
        c = bpy.data.cameras.new('k'); c.lens = f; c.clip_start = .02; o = bpy.data.objects.new('k', c); s.collection.objects.link(o); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; s.render.filepath = f'{TMP}/_v{i}.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(s.render.filepath); a = np.empty(im.size[0] * im.size[1] * 4, F); im.pixels.foreach_get(a); bild.append(a.reshape(im.size[1], im.size[0], 4))
    a = np.concatenate(bild, 1); im = bpy.data.images.new('x', a.shape[1], a.shape[0]); im.pixels.foreach_set(a.ravel()); im.filepath_raw = datei; im.file_format = 'JPEG'; im.save(); sag('Vorschau', datei)
def lade(n): z = np.load(f'{TMP}/{n}.npz'); return z

if 'stoff' in SCHRITTE: stoff()
if 'stoffbild' in SCHRITTE:
    z = lade('stoff'); T = {n: (z[n + '_P'], z[n + '_Q'], (.30, .33, .20)) for n in ('jacke', 'hose')}; Z = (0, 0, .88)
    vorschau(T, f'{TMP}/stoff.jpg', [((-1.4, -3.4, 1.3), Z, 62), ((3.4, -.6, 1.2), Z, 62), ((1.4, 3.4, 1.4), Z, 62), ((.9, -1.5, 1.4), (.25, 0, 1.2), 75)])

# ---------- Harte und weiche Ausrüstung als Volumen ----------
class Liste(list):  # Bauteile, jedes auf seinen Ausschnitt beschnitten (spart Speicher)
    def __init__(s, ax): s.ax = ax; s.n = tuple(len(a) for a in ax)
    def append(s, k):
        f = np.broadcast_to(k[1], s.n); nah = f < .012; sl = []
        for d in range(3): i = np.where(nah.any(tuple(e for e in range(3) if e != d)))[0]; sl.append(slice(max(0, i[0] - 2), i[-1] + 3) if len(i) else slice(0, 1))
        super().append((k[0], np.array(f[tuple(sl)], F), k[2], k[3], tuple(sl)))
    def summe(s):
        f = np.full(s.n, .05, F)
        for _, v, _, _, sl in s: f[sl] = np.minimum(f[sl], v)
        return f
def union(K, ax):  # K: [(Name, Volumen, zweite Farbe 0/1, Helligkeit)] → Punkte, Vierecke, zweite Farbe, Helligkeit
    if not isinstance(K, Liste): L = Liste(ax); [L.append(k) for k in K]; K = L
    P, Q = netzaus(K.summe(), ax); h = float(ax[0][1] - ax[0][0]); G = ((P - A(*[a[0] for a in ax])) / h).T; w = np.stack([ndimage.map_coordinates(v, G - A(*[q.start for q in sl])[:, None], order=1, mode='constant', cval=1.) for _, v, _, _, sl in K], 1); i = w.argmin(1); return P, Q, A(*[k[2] for k in K])[i], A(*[k[3] for k in K])[i]
def kurve3(Pk, n=120):  # glatte Kurve durch Punkte
    Pk = np.array(Pk, float); m = len(Pk); t = np.linspace(0, m - 1, n); i = np.minimum(t.astype(int), m - 2); u = (t - i)[:, None]; g = lambda k: Pk[np.clip(k, 0, m - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
def schlauch(P, K, r):  # Abstand zu einer dicht abgetasteten Punktfolge
    sh = np.broadcast_shapes(*[p.shape for p in P]); X = np.stack([np.broadcast_to(p, sh).ravel() for p in P], 1); d, i = cKDTree(K).query(X, workers=-1, distance_upper_bound=.05); d = np.where(np.isfinite(d), d, .05); r = np.asarray(r); return (d - (r if r.ndim == 0 else r[np.minimum(i, len(K) - 1)])).reshape(sh).astype(F)
WR = Rumpf([[1.02, .176, .117, .110, 2.7, .004], [1.10, .177, .121, .112, 2.8, .004], [1.20, .180, .128, .116, 3.0, .006], [1.30, .183, .134, .123, 3.2, .008], [1.40, .180, .126, .126, 3.2, .010], [1.47, .165, .104, .114, 3.0, .012]])
_th = np.linspace(-math.pi, math.pi, 1441); _wr = np.array(WR.ring(np.array([1.24]), 0.)).ravel()
def _kontur():
    x, y = np.sin(_th), -np.cos(_th); D = np.where(y < 0, _wr[1], _wr[2]); N = ((np.abs(x) / _wr[0]) ** _wr[3] + (np.abs(y) / D) ** _wr[3]) ** (1 / _wr[3]); p = np.stack([x / N, y / N + _wr[4]], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; return s - s[720], p
_ks, _kp = _kontur(); UMF = _ks[-1] - _ks[0]
def bogen(P): return F(np.interp(np.arctan2(P[0], -(P[1] - F(_wr[4]))), _th, _ks))      # Bogenlänge um den Rumpf, 0 = vorn Mitte, + = linke Seite
def kopfvol(P):
    X, Y, Z = P; d = ell(P, (0, .012, 1.742), (.076, .097, .090)); d = smin(d, ell(P, (0, -.022, 1.672), (.058, .070, .066)), .035); d = smin(d, ell(P, (0, -.074, 1.622), (.026, .024, .021)), .028)      # Schädel, Gesicht, Kinn
    for k in (1, -1):
        d = smin(d, ell(P, (.046 * k, -.052, 1.690), (.022, .028, .019)), .022); d = smin(d, rk(P, (.060 * k, .000, 1.662), (.030 * k, -.060, 1.620), .016, .014), .030); d = smin(d, rk(P, (.010 * k, -.083, 1.733), (.044 * k, -.066, 1.729), .010, .009), .018)      # Wangenknochen, Unterkiefer, Augenbrauenbogen
        d = smax(d, -ell(P, (.031 * k, -.101, 1.712), (.020, .016, .011)), .016)      # Augenhöhle, nur angedeutet
    d = smin(d, rk(P, (0, -.090, 1.722), (0, -.108, 1.690), .0075, .0095), .014); d = smin(d, ell(P, (0, -.103, 1.685), (.0155, .010, .008)), .010); d = smin(d, ell(P, (0, -.080, 1.655), (.026, .016, .013)), .018)      # Nase, Mundpartie glatt
    return smin(d, rk(P, (0, .026, 1.49), (0, .016, 1.640), .0575, .0495), .034)
def helmkante(X, Y):  # Unterkante des Helms über dem Winkel (0 = vorn)
    g = np.degrees(np.arctan2(np.abs(X), -(Y - F(.010)))); return F(np.interp(g, [0, 35, 60, 80, 105, 125, 145, 180], [1.752, 1.750, 1.742, 1.738, 1.736, 1.716, 1.688, 1.674]))
def kopfteile():
    ax, P = gitter((-.15, -.165, 1.47), (.15, .185, 1.885), .0018); X, Y, Z = P; kd = kopfvol(P); sag('Kopf'); out = {'haut': union([('haut', smax(kd, Z - F(1.80), .004), 0, 1.)], ax)}
    c = (0, .012, 1.722); aus = ell(P, c, (.1275, .1510, .1400)); g = np.degrees(np.arctan2(np.abs(X), -(Y - F(.010)))); hz = Z - helmkante(X, Y); la = np.abs
    falten = F(.0011) * np.sin(g * F(.42) + F(1.2) * np.sin(g * F(.13))) * np.exp(-((hz - F(.012)) / F(.016)) ** 2) + F(.0009) * np.exp(-((la(X) - F(.047)) / F(.0016)) ** 2) * (Z > 1.79) - F(.0012) * np.exp(-((la(X) - F(.0505)) / F(.0012)) ** 2) * (Z > 1.79)
    huelle = smax(aus - falten, -hz, .006); huelle = np.maximum(huelle, -(np.maximum(aus + F(.012), -(hz - F(.016))))); wulst = np.maximum(la(aus + F(.002)) - F(.0045), la(hz - F(.002)) - F(.0035)) - F(.0015)
    band = np.maximum(la(aus) - F(.0022), la(hz - F(.034)) - F(.0085)) - F(.0004); schl = np.maximum(la(aus) - F(.0032), np.maximum(la(hz - F(.034)) - F(.010), la(np.mod(g + F(6), F(24)) - F(12)) - F(1.2))) - F(.0004)
    pol = np.maximum(np.maximum(la(aus + F(.016)) - F(.006), -(hz + F(.001))), hz - F(.05)); K = [('stoff', huelle, 0, 1.), ('wulst', wulst, 0, .86), ('band', band, 0, .74), ('schl', schl, 0, .62), ('pol', pol, 1, .5)]
    a = np.maximum(np.maximum(la(X) - F(.024), la(Z - F(1.798)) - F(.022)), la(aus - F(.0015)) - F(.0032)) - F(.0012); loch = np.sqrt(X * X + (Z - F(1.798)) ** 2) - F(.0065); K.append(('nvg', np.where(Y < 0, np.maximum(a, -np.maximum(loch, la(aus - F(.0065)) - F(.0035))), F(.02)), 1, .9))
    hs = hz - F(.021) - F(.00012) * (g - F(92)); sl = np.maximum(np.maximum(la(g - F(92)) - F(30), la(hs) - F(.0125)), la(aus - F(.0045)) - F(.0042)) - F(.001); sl = np.maximum(sl, -np.maximum(np.maximum(la(hs) - F(.0040), la(aus - F(.0105)) - F(.0045)), la(g - F(92)) - F(26))); K.append(('schiene', sl, 1, 1.))
    q = dreh(P, (0, .150, 1.742), rx=-14); K.append(('akku', dose(q[0], q[1], q[2], .034, .013, .024, .005), 0, .8)); q = dreh(P, (0, .1565, 1.700), rx=14); K.append(('drehrad', dose(q[0], q[1], q[2], .018, .006, .010, .004), 1, 1.)); out['helm'] = union(K, ax); sag('Helm'); kn = ell(P, (0, .112, 1.640), (.036, .027, .031)) - F(.0016) * np.sin(np.arctan2(X, Z - F(1.640)) * F(9) + F(260) * np.sqrt(X * X + (Z - F(1.640)) ** 2)); out['haar'] = union([('knoten', smin(kn, smax(ell(P, (0, .030, 1.700), (.074, .083, .085)), -(Y - F(.060)), .01), .012), 0, 1.)], ax)
    K = []      # Gehörschutz mit Mikrofon, Kinnriemen
    def lege(pk, r=.0018):  # Punkte auf die Haut setzen
        C = kurve3(pk, 160)
        for _ in range(6): C = C - grad(kd, ax, C) * (tast(kd, ax, C) - r)[:, None]
        return C
    for s in (1, -1):
        q = dreh(P, (.0845 * s, .014, 1.690), rz=6 * s, ry=-5 * s); K.append(('muschel', dose(q[0], q[1], q[2], .0150, .0275, .0385, .0125), 1, 1.25)); K.append(('ring', np.maximum(la(q[0] + F(.0085 * s)) - F(.0050), dose(q[0], q[1], q[2], .03, .0315, .0425, .020)), 1, .65)); K.append(('deckel', dose(q[0] - F(.0150 * s), q[1], q[2] + F(.004), .0022, .017, .024, .002), 1, .9)); K.append(('arm', schlauch(P, kurve3([(.098 * s, .020, 1.722), (.112 * s, .022, 1.742), (.124 * s, .020, 1.757)], 60), .0042), 1, 1.))
        vo, hi, kn, ki = (.0765 * s, -.040, 1.742), (.0750 * s, .072, 1.700), (.0665 * s, -.004, 1.644), (.034 * s, -.066, 1.606)
        for pk, br in (((vo, (.074 * s, -.026, 1.690), kn), .0078), ((hi, (.0735 * s, .040, 1.668), kn), .0078), ((kn, (.052 * s, -.036, 1.618), ki, (.012 * s, -.090, 1.602), (0, -.094, 1.6015)), .0085)): K.append(('riemen', np.maximum(la(kd - F(.0014)) - F(.0013), schlauch(P, lege(pk), 0.) - F(br)) - F(.0005), 0, 1.))
        K.append(('schnalle', np.maximum(la(kd - F(.003)) - F(.0030), schlauch(P, lege((kn, (.0645 * s, -.012, 1.638))), 0.) - F(.0105)) - F(.0006), 1, 1.1))
    kinn = ell(P, (0, -.092, 1.606), (.024, .022, .0125)); K.append(('kinnschale', np.maximum(la(kd - F(.0022)) - F(.0022), kinn) - F(.0004), 0, .72)); C = kurve3([(.094, -.006, 1.664), (.094, -.045, 1.646), (.074, -.088, 1.640), (.045, -.111, 1.642), (.022, -.1195, 1.645)], 160); K.append(('buegel', schlauch(P, C, .0021), 1, 1.)); K.append(('mikro', ell(P, (.018, -.120, 1.6455), (.012, .0065, .0075)), 1, .7))
    out['riemen'] = union([(n, np.maximum(d, -(kd + F(.0012))), m, a) for n, d, m, a in K], ax); sag('Riemen und Kopfhörer'); return out
def molle(s, z, z0, z1, h=.0017): return F(h) * (np.abs(np.mod(z - F(z0), F(.044)) - F(.022)) < F(.0125)) * (np.abs(np.mod(s, F(.038)) - F(.019)) < F(.0172)) * (z > z0) * (z < z1)      # aufgenähte Schlaufenbänder
def westenteile(jacke):
    ax, P = gitter((-.245, -.215, .915), (.245, .225, 1.60), .0018); X, Y, Z = P; s = bogen(P); d = WR.d(P); la = np.abs; sR = F(UMF / 2) - la(s); K = Liste(ax); ecke = lambda q, c: q * F(.80) + Z * F(.60) - F(c); ms = la(s)
    K.append(('vorn', smax(dose(s, d - F(.012), Z - F(1.252), .147, .0165, .177, .012) - molle(s, Z, 1.095, 1.27), ecke(ms, .9385), .010), 0, 1.)); K.append(('hinten', smax(dose(sR, d - F(.012), Z - F(1.252), .147, .0165, .177, .012) - molle(sR, Z, 1.095, 1.42), ecke(sR, .9385), .010), 0, 1.)); K.append(('seite', dose(s * F(0), d - F(.008), Z - F(1.158), .02, .0075, .069, .005) - molle(s, Z, 1.096, 1.22), 0, .94))
    for k in (-1, 1):  # Schulterträger folgen dem gerechneten Stoff und laufen in die Platten aus
        J2 = jacke[la(jacke[:, 0] * k - .092) < .030]; y0, z0 = .012, 1.36; w = np.arctan2(J2[:, 2] - z0, J2[:, 1] - y0); r = np.hypot(J2[:, 2] - z0, J2[:, 1] - y0); W = np.linspace(math.radians(8), math.radians(172), 28); R = np.array([np.percentile(r[la(w - a) < .09], 88) if (la(w - a) < .09).any() else np.nan for a in W]); g = np.isfinite(R); R = np.interp(W, W[g], R[g]); R = ndimage.gaussian_filter1d(R, 1.4) + .0065
        C = np.stack([y0 + R * np.cos(W), z0 + R * np.sin(W)], 1); C = np.concatenate([[(.150, 1.375)], C[C[:, 1] > 1.405], [(-.143, 1.375)]]); C = kurve3(np.c_[C, np.zeros(len(C))], 500)[:, :2]; sh = np.broadcast_shapes(Y.shape, Z.shape); yz = np.stack([np.broadcast_to(Y, sh).ravel(), np.broadcast_to(Z, sh).ravel()], 1); dc = cKDTree(C).query(yz)[0].reshape(sh).astype(F); TR = C
        K.append(('traeger', smax(la(X * F(k) - F(.093)) - F(.0285), dc - F(.0078), .006), 0, .92)); K.append(('traeger2', np.maximum(la(X * F(k) - F(.093)) - F(.0115), dc - F(.0100)), 0, .72))
    d0 = .0285
    for sm0 in (-.0865, 0., .0865):  # Magazintaschen mit Klappe
        K.append(('tasche', dose(s - F(sm0), d - F(d0 + .0165) + F(.0010) * np.sin((Z - F(1.1)) * F(90)), Z - F(1.150), .0385, .0185, .064, .009), 0, 1.02)); K.append(('klappe', dose(s - F(sm0), d - F(d0 + .0178), Z - F(1.197), .0400, .0205, .0265, .006), 0, 1.08)); K.append(('zug', dose(s - F(sm0), d - F(d0 + .0372), Z - F(1.171), .0105, .0024, .0155, .0022), 1, 1.1))
    K.append(('kartentasche', dose(s, d - F(d0 + .0085), Z - F(1.318), .0860, .0110, .0470, .006), 0, 1.)); K.append(('rv', np.maximum(la(Z - F(1.3575)) - F(.0026), np.maximum(la(s) - F(.080), la(d - F(d0 + .0200)) - F(.0020))), 1, 1.)); K.append(('klett', dose(s, d - F(d0 + .0205), Z - F(1.314), .0530, .0024, .0360, .0012), 0, .72))
    q = s - F(.345)      # Funkgerät hinten links
    K.append(('funktasche', dose(q, d - F(.034), Z - F(1.165), .036, .0205, .070, .008), 0, .98)); K.append(('funkgeraet', dose(q, d - F(.034), Z - F(1.232), .0300, .0155, .055, .005), 1, 1.15)); K.append(('gurt', dose(q, d - F(.0355), Z - F(1.228), .0125, .0215, .010, .003), 0, .7)); K.append(('knopf', dose(q - F(.016), d - F(.034), Z - F(1.292), .0070, .0070, .0090, .003), 1, .9))
    def pt(w, ab, z): p = _kp[np.argmin(np.abs(_ks - w))]; p = p * (1 + ab / np.linalg.norm(p)); return p[0], p[1], z
    K.append(('antenne', schlauch(P, kurve3([pt(.357, .034, 1.285), pt(.360, .036, 1.36), pt(.364, .044, 1.45), pt(.370, .060, 1.555)], 200), np.r_[np.full(40, .0055), np.linspace(.0040, .0030, 150), np.full(10, .0040)]), 1, .8))
    q = -s - F(.345); vb = dose(q, d - F(.040), Z - F(1.165), .052, .0265, .068, .012); K.append(('verband', vb, 0, 1.)); K.append(('verbandrv', np.maximum(la(d - F(.040)) - F(.0024), la(vb) - F(.0016)), 1, 1.)); K.append(('griff', dose(q, d - F(.0675), Z - F(1.178), .012, .0022, .030, .002), 1, 1.2))      # Verbandtasche hinten rechts
    q = dreh(P, (.093, -.1400, 1.418), rx=-14); K.append(('taste', dose(q[0], q[1] + F(.0085), q[2], .0205, .0125, .0320, .006), 1, 1.2)); K.append(('gitter', dose(q[0], q[1] + F(.0212), q[2] - F(.006), .0130, .0012, .0130, .001) + F(.0010) * (np.mod(q[2], F(.005)) < .0022), 1, .55))      # Sprechtaste am linken Träger, Kabel über die Schulter
    i = np.linspace(len(TR) - 40, 60, 14).astype(int); kab = [(.112, y + (y - .012) * .02, z + .0115) for y, z in TR[i]]; kab = kurve3([(.100, -.158, 1.388), (.121, -.150, 1.392)] + kab[1:] + [(.128, .152, 1.36), (.130, .150, 1.30)], 700); K.append(('kabel', schlauch(P, kab, .0036 + .0007 * np.sin(np.linspace(0, 2 * math.pi * 60, 700))), 1, .8))
    rk1 = dose(sR, d - F(.052), Z - F(1.262), .108, .0300, .150, .024); K.append(('ruecken', smax(rk1 + F(.0014) * np.sin(Z * F(55) + F(2) * np.sin(sR * F(30))), ecke(sR, .926), .02), 0, 1.02)); K.append(('ruecken2', dose(sR, d - F(.086) + F(.0012) * np.sin(sR * F(60)), Z - F(1.195), .084, .0165, .070, .012), 0, 1.06)); K.append(('rrv', np.maximum(la(d - F(.062)) - F(.0026), la(rk1) - F(.0018)), 1, 1.))      # Trinkrucksack
    K.append(('kompr', np.maximum(la(sR - F(.058)) - F(.0095), np.maximum(la(d - F(.0835)) - F(.0018), la(Z - F(1.30)) - F(.090))) - F(.0006), 1, 1.25)); K.append(('henkel', schlauch(P, kurve3([(-.028, .168, 1.408), (-.024, .172, 1.436), (0, .174, 1.446), (.024, .172, 1.436), (.028, .168, 1.408)], 80), .0050), 1, 1.2))
    dk = KR.d(P, .0215); K.append(('koppel', np.maximum(la(dk) - F(.0042), la(Z - F(1.012)) - F(.0215)) - F(.001), 1, 1.35)); K.append(('schliesse', np.maximum(np.maximum(la(X) - F(.030), la(Z - F(1.012)) - F(.0215)), la(dk - F(.0070)) - F(.0045)) - F(.0012) + F(9) * (Y > 0), 1, .8))
    for k in (1, -1): q = s * F(k) - F(UMF / 2 - .098); K.append(('ktasche', dose(q, dk - F(.030), Z - F(.990), .050, .0250, .058, .012), 0, .98)); K.append(('kklappe', dose(q, dk - F(.0315), Z - F(1.030), .0515, .0270, .023, .007), 0, 1.06))
    out = union(K, ax); sag('Weste', len(out[0])); return out, K.summe(), ax
def stiefel():
    ax, P = gitter((.035, -.235, -.004), (.190, .105, .300), .0018); X, Y, Z = P; a = math.radians(4); mx, my = .1125, -.06; x = (X - F(mx)) * F(math.cos(a)) + (Y - F(my)) * F(math.sin(a)); y = -(X - F(mx)) * F(math.sin(a)) + (Y - F(my)) * F(math.cos(a)); P2 = [x, y, Z]
    Y0 = [-.158, -.150, -.130, -.100, -.060, -.010, .040, .085, .115, .133, .142]; B0 = [.004, .022, .037, .0455, .0475, .0400, .0350, .0365, .0330, .0220, .004]; M0 = [.010, .010, .008, .004, .000, -.002, -.002, .000, .001, .001, .001]; hb = F(np.interp(y, Y0, B0)); mm = F(np.interp(y, Y0, M0)); dx = (np.abs(x + mm) - hb) * F(.93); dx = np.where((y < Y0[0]) | (y > Y0[-1]), F(.02), dx)      # Umriss der Sohle
    steg = np.where((y > .010) & (y < .052), F(.007), F(0)); unten = steg + np.where(y < -.11, (F(-.11) - y) * F(.20), F(0)); prof = F(.0035) * (np.mod(y, F(.0155)) < F(.0055)) * (Z < .017); sohle = smax(dx + F(.0010) + prof, np.maximum(unten - Z, Z - F(.0285)), .004); rahmen = smax(dx - F(.0002), np.abs(Z - F(.0275)) - F(.0030), .002)
    o = rk(P2, (0, .098, .068), (0, .040, .070), .0355, .036); o = smin(o, rk(P2, (-.001, .02, .062), (-.002, -.060, .050), .038, .0385), .03); o = smin(o, rk(P2, (-.004, -.075, .049), (-.009, -.118, .0455), .0385, .030), .03); o = smin(o, rk(P2, (0, .040, .118), (-.002, -.028, .080), .042, .035), .035); o = smin(o, rk(P2, (0, .066, .100), (.001, .062, .285), .0440, .0560), .03); o = np.maximum(smax(o, F(.024) - Z, .006), Z - F(.272))
    falte = F(.0013) * np.sin(Z * F(260) + F(3) * np.sin(x * F(40))) * np.exp(-((Z - F(.118)) / F(.022)) ** 2) * (y > -.02); kappe = -F(.0014) * np.exp(-((y + F(.098) + F(6) * x * x) / F(.0016)) ** 2) - F(.0012) * np.exp(-((y - F(.102) + F(.30) * (Z - F(.05))) / F(.0016)) ** 2) * (Z < .13) + F(.0014) * (y < -.0995 - 6 * x * x)
    zunge = -F(.0022) * ((np.abs(x) < F(.0165)) & (y < .055)) * (Z > .082); o = o - falte - kappe - zunge; K = [('leder', o, 0, 1.), ('sohle', sohle, 1, 1.), ('rahmen', rahmen, 1, .8), ('kragen', np.maximum(np.abs(Z - F(.262)) - F(.010), np.abs(o) - F(.0035)) - F(.002), 0, .82)]
    C = []      # Schnürung: über die Zunge gekreuzt, folgt dem Leder
    for i in range(8):
        z0 = .088 + i * .0215
        for u in np.linspace(0, 1, 24): xx = -.0185 + .037 * u; C += [(xx, z0 + .0215 * u), (-xx, z0 + .0215 * u)]
    C = np.array(C); f = np.broadcast_to(o, tuple(len(q) for q in ax)); wx = lambda c, t: np.stack([mx + c[:, 0] * math.cos(a) - t * math.sin(a), my + c[:, 0] * math.sin(a) + t * math.cos(a), c[:, 1]], 1); lauf = np.full(len(C), np.nan)
    for t in np.arange(-.12, .10, .0016): v = tast(f, ax, wx(C, np.full(len(C), t))); n = np.isnan(lauf) & (v < 0); lauf[n] = t
    ok = ~np.isnan(lauf); K.append(('senkel', schlauch(P, wx(C, lauf - .0012)[ok], .0021), 1, 1.5)); sag('Stiefel'); return union(K, ax), np.array(f, F), ax
# ---------- Hand: x entlang der Finger, y zum Daumen, z = Handrücken; Ursprung im Handgelenk ----------
FING = {'zeige': ((.1000, .0310, .0015), (.047, .028, .0215), .0108, 4.5), 'mittel': ((.1045, .0088, .0035), (.051, .032, .0225), .0112, 0.), 'ring': ((.0995, -.0130, .0020), (.047, .029, .0215), .0106, -4.), 'klein': ((.0885, -.0325, -.0015), (.036, .022, .0195), .0096, -9.)}
def fingerkette(n, beuge=(18, 24, 14)):  # Gelenke eines Fingers in der Handlage
    b, L, r, sp = FING[n]; p = A(*b); P = [p]; a = 0; c, s = math.cos(math.radians(sp)), math.sin(math.radians(sp))
    for l, w in zip(L, beuge): a += math.radians(w); p = p + l * A(math.cos(a) * c, math.cos(a) * s, -math.sin(a)); P.append(p)
    return P, r
DAUM = [A(.018, .026, -.006), A(.056, .052, -.017), A(.088, .063, -.024), A(.113, .067, -.029)]
def handteile(P, beuge=(18, 24, 14), fein=False):  # P in Handkoordinaten → Bauteile
    X, Y, Z = P; d = None; K = []; la = np.abs
    for n in FING: G, r = fingerkette(n, beuge); h = rk(P, A(.012, G[0][1] * .55, -.001), G[0] - A(0, 0, .0035), .0165, .0142); d = h if d is None else smin(d, h, .012)
    d = smin(d, ell(P, (.046, .031, -.013), (.036, .020, .0165)), .014); d = smin(d, ell(P, (.044, -.029, -.009), (.040, .0145, .0150)), .012); d = smin(d, rk([X, Y * F(.86), Z * F(1.22)], (-.075, 0, 0), (.004, 0, 0), .0275, .0255), .018); fing = []; pol = []
    for n in FING:
        G, r = fingerkette(n, beuge); f = smin(rk(P, G[0], G[1], r * 1.06, r * .985), rk(P, G[1], G[2], r * .985, r * .93), .003); f = smin(f, rk(P, G[2], G[2] + (G[3] - G[2]) * .80, r * .93, r * .86), .003); f = smin(f, kug(P, G[1] + A(0, 0, .0008), r * 1.02), .004)
        for j, st in ((1, 1.), (2, .7)):   # Beugefalten auf der Innenseite
            t = (G[j] - G[j - 1]) / np.linalg.norm(G[j] - G[j - 1]); u = [X - F(G[j][0]), Y - F(G[j][1]), Z - F(G[j][2])]; f = f + np.exp(-(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) / F(.0105 ** 2)) * F(.00045 * st) * np.sin((u[0] * F(t[0]) + u[1] * F(t[1]) + u[2] * F(t[2])) * F(1050) + F(2) * np.sin(Y * F(260))) * (F(.55) - F(.45) * np.tanh((Z - F(G[j][2])) * F(400)))
        fing.append(f); pol.append(ell(P, G[0] + A(-.003, 0, .0102), (.0150, .0100, .0044))); pol.append(rk(P, G[0] * .55 + G[1] * .45 + A(0, 0, r * .80), G[0] * .22 + G[1] * .78 + A(0, 0, r * .80), .0048, .0045)); pol.append(rk(P, G[1] * .66 + G[2] * .34 + A(.001, 0, r * .72), G[1] * .34 + G[2] * .66 + A(.001, 0, r * .72), .0042, .0040))
    for f in fing: d = smin(d, f, .0065)
    t = smin(rk(P, DAUM[0], DAUM[1], .0205, .0148), rk(P, DAUM[1], DAUM[2], .0142, .0125), .008); t = smin(t, rk(P, DAUM[2], DAUM[2] + (DAUM[3] - DAUM[2]) * .72, .0125, .0108), .004); d = smin(d, t, .014); innen = Z + F(.004) - F(.10) * np.maximum(X - F(.09), 0); h = F(0)
    if fein: h = -F(.0006) * np.exp(-((innen) / F(.0010)) ** 2) + F(.0005) * np.sin(X * F(420) + F(5) * np.sin(Y * F(90))) * np.exp(-((X - F(.006)) / F(.016)) ** 2)
    K.append(('stoff', d - h, 0, 1.)); p = pol[0]
    for q in pol[1:]: p = np.minimum(p, q)
    K.append(('polster', smax(p, d - F(.0024), .0025), 1, 1.12)); K.append(('leder', np.maximum(d - F(.0007), innen + F(.002)), 1, .86)); K.append(('band', np.maximum(la(X + F(.018)) - F(.0125), la(d - F(.0012)) - F(.0020)), 1, .95)); K.append(('lasche', np.maximum(np.maximum(la(X + F(.018)) - F(.0105), la(Y + F(.004)) - F(.018)), np.where(Z > 0, la(d - F(.0036)) - F(.0014), F(.02))), 1, 1.25)); return K
def handlage(s):  # Drehmatrix (Spalten: Finger, Daumen, Handrücken) und Ursprung der ruhenden Hand am Körper
    k = 1 if s == 'L' else -1; d = J['spitze' + s] - J['hand' + s]; d /= np.linalg.norm(d); v = A(0, -1, 0) - d * -d[1]; v /= np.linalg.norm(v); r = A(k, 0, .9); r -= d * (r @ d); r -= v * (r @ v); r /= np.linalg.norm(r); return np.stack([d, v, r], 1), J['hand' + s]
def handschuh():
    ax, P = gitter((-.052, -.060, -.075), (.205, .085, .040), .0013); T = union([(n, np.maximum(f, -(P[0] + F(.046))), m, a) for n, f, m, a in handteile(P)], ax); sag('Handschuh', len(T[0])); return T
def spiegel(T): P, Q, *r = T; return (P * A(-1, 1, 1), Q[:, ::-1], *r)
# ---------- Nähte, Taschen, Klappen auf dem Stoff ----------
def kasten(s, t, a, b, r=.004, k=.0025):  # weiche Rechteckmaske in Metern (1 innen) und Abstand zum Rand
    qx, qy = np.abs(s) - (a - r), np.abs(t) - (b - r); d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r; return 1 - sm(-k, k, d), d
def aufnaht(s, t, a, b, h, bauch, r=.006):  # aufgenähte Tasche
    m, d = kasten(s, t, a, b, r); g = np.clip(1 - (s / a) ** 2, 0, 1) * np.clip(1 - (t / b) ** 2, 0, 1); return m * h + bauch * np.sqrt(np.maximum(g, 0)) * (d < 0) - .0007 * np.exp(-((d + .0055) / .0011) ** 2), d
def stoffnaehte(n, P, Q, R):  # P gerechnet, R Ruhelage: Höhe über dem Stoff, zweite Farbe, Helligkeit
    h = np.zeros(len(P)); m = np.zeros(len(P)); a = np.ones(len(P)); naht = lambda d, b=.0014: -.0011 * np.exp(-(d / b) ** 2) + .0007 * np.exp(-((np.abs(d) - .0042) / .0020) ** 2); G = lambda x, b: np.exp(-(x / b) ** 2)
    if n == 'jacke':
        for S, k in (('L', 1), ('R', -1)):
            t, th, r, _ = arm(R, S); i = (R[:, 0] * k > .17); g = i & (t < 1) & (t > .02); s = th * .070; z = (t - .50) * OA; q, d = aufnaht(s - .004, z, .064, .068, .0032, .0050); h += np.where(g & (d < .02), q, 0); q, d = kasten(s - .004, z + .046, .066, .024, .004); h += np.where(g, q * .0024, 0); a *= np.where(g & (np.abs(d) < .0035), 1.12, 1); q, d = kasten(s - .004, z - .012, .050, .032, .003); a *= np.where(g, 1 - .16 * q, 1); h += np.where(g, q * .0008, 0)
            un = np.abs(np.abs(th) - math.pi) * .055; h += np.where(i, naht(un), 0); q = np.where(t < 1, (t - 1) * OA, (t - 1) * UA); e, d = kasten((th + 2.0) * .060, q, .055, .085, .02); h += np.where(i, e * .0010 - .0008 * G(d + .004, .0012), 0)      # Ellbogenbesatz
            cu = (1.985 - t) * UA; h += np.where(i, .0022 * (1 - sm(.049, .052, cu)) - .0008 * G(cu - .046, .0012) - .0008 * G(cu - .006, .0012), 0); e, d = kasten((th - 1.2) * .045, cu - .027, .030, .017, .004); h += np.where(i, e * .0020, 0); a *= np.where(i & (np.abs(d) < .003), 1.1, 1); ae = np.abs(np.abs(R[:, 0]) - .197 + .10 * (R[:, 2] - 1.40)); h += np.where((R[:, 0] * k > .1) & (R[:, 2] > 1.33), naht(ae), 0)      # Bündchen, Ärmelnaht
        ru = np.abs(R[:, 0]) < .2; v = (R[:, 1] < 0) & ru; h += np.where(ru, -.0009 * G(R[:, 2] - .890, .0014) + .0009 * (1 - sm(.888, .892, R[:, 2])), 0); h += np.where(v, .0022 * (1 - sm(.027, .030, np.abs(R[:, 0]))) - .0008 * G(np.abs(R[:, 0]) - .022, .0012), 0); h += np.where((R[:, 2] < 1.30) & (np.abs(R[:, 0]) > .13) & (np.abs(R[:, 0]) < .21), naht(R[:, 1] - .01), 0)      # Saum, Knopfleiste, Seitennaht
        for k in (1, -1): q, d = aufnaht(R[:, 0] - .105 * k, R[:, 2] - .925, .048, .034, .0030, .002); h += np.where(v & (d < .02), q, 0); a *= np.where(v & (np.abs(d) < .003), 1.1, 1)
    else:
        for S, k in (('L', 1), ('R', -1)):
            t, th, r, _ = bein(R, S); i = R[:, 0] * k > 0; s = th * .098; z = np.where(t < 1, (t - 1) * .43, (t - 1) * .413); q, d = aufnaht(s + .006, z + .185, .088, .092, .0042, .0085); h += np.where(i & (d < .02), q, 0); e, d2 = kasten(s + .006, z + .250, .091, .030, .005); h += np.where(i, e * .0034, 0); a *= np.where(i & (np.abs(d2) < .0035), 1.12, 1); a *= np.where(i & (np.abs(d) < .0035), 1.07, 1)      # Beintasche mit Klappe
            for x0 in (-.055, .043): e, _ = kasten(s - x0, z + .250, .010, .020, .002); h += np.where(i, e * .0010, 0); a *= np.where(i, 1 - .22 * e, 1)
            h += np.where(i & ((z > -.09) | (z < -.29)), naht(th * .09), 0); h += np.where(i, naht(np.abs(np.abs(th) - math.pi) * .085), 0); e, d = kasten((th - 1.45) * .080, z + .005, .072, .105, .022); h += np.where(i, e * .0014 - .0009 * G(d + .005, .0012) - .0008 * G(d + .010, .0012), 0); a *= np.where(i & (np.abs(d) < .003), 1.08, 1)      # Kniebesatz
        h += np.where((np.abs(R[:, 0]) < .03) & (R[:, 1] < 0) & (R[:, 2] > .86), naht(R[:, 0]), 0); h += np.where((np.abs(R[:, 0]) < .02) & (R[:, 1] > .05) & (R[:, 2] > .84), naht(R[:, 0]), 0)
        for k in (1, -1): q = (R[:, 0] * k - .118) + (R[:, 2] - .93) * .45; h += np.where((R[:, 1] < -.02) & (R[:, 2] > .86) & (R[:, 2] < .985), naht(q), 0)
    N = normalen(P, Q); P2 = P + N * h[:, None]; g = glatt(P2, Q)
    for _ in range(3): g = glatt(g, Q)
    kr = np.einsum('ij,ij->i', P2 - g, N); a *= np.clip(1 + kr / kr.std() * .045, .80, 1.18); return P2, m, a      # Kanten heller, Mulden dunkler
def kragen():
    ax, P = gitter((-.125, -.115, 1.465), (.125, .135, 1.60), .0022); X, Y, Z = P; w = np.arctan2(X, -(Y - F(.018))); m = F(.018) - (Z - F(1.50)) * F(.12); r = np.sqrt((X / F(.0715)) ** 2 + ((Y - m) / F(.0765)) ** 2) * F(.074); weit = F(.074) + F(.009) * np.exp(-((Z - F(1.480)) / F(.016)) ** 2) + F(.0014) * np.sin(w * F(3) + Z * F(60)) + F(.0010) * np.sin(w * F(7) - Z * F(90)); ob = F(1.545) + F(.012) * (1 - np.cos(w)) / 2 - F(.010) * np.exp(-(w / F(.20)) ** 2)
    ring = np.maximum(np.abs(r - weit) - F(.0032), np.maximum(Z - ob, F(1.482) - Z)) - F(.0012); saum = np.maximum(np.abs(r - weit) - F(.0040), np.abs(Z - ob + F(.004)) - F(.0025)) - F(.0010); patte = np.maximum(np.maximum(np.abs(r - weit - F(.0040)) - F(.0018), (np.abs(w - F(.22)) - F(.42)) * F(.077)), np.abs(Z - F(1.522)) - F(.0120)) - F(.0010); return union([('ring', ring, 0, 1.), ('saum', saum, 0, .92), ('patte', patte, 0, 1.06)], ax)
def teile():
    z = lade('stoff'); T = {}; K = kopfteile(); W, Wf, Wa = westenteile(z['jacke_P']); kr = kragen(); st, Sf, Sa = stiefel(); hs = handschuh(); lo, hi = A(*[a[0] for a in Wa]) + .004, A(*[a[-1] for a in Wa]) - .004
    for n in ('jacke', 'hose'):  # Stoff unter Ausrüstung nach innen legen, dann verfeinern
        P, Q, R = z[n + '_P'].copy(), z[n + '_Q'], z[n + '_R']
        for _ in range(16): N = normalen(P, Q); f = tast(Wf, Wa, P); P -= N * ((f < .0025) & np.all((P > lo) & (P < hi), 1))[:, None] * .0020
        if n == 'jacke': dk = KR.d([P[:, 0], P[:, 1], P[:, 2]], .0215); q = np.maximum(dk + .0070, 0) * (1 - sm(.022, .040, np.abs(P[:, 2] - 1.012))) * (np.abs(P[:, 0]) < .23); r = np.hypot(P[:, 0], P[:, 1]); P[:, :2] *= (1 - q / np.maximum(r, .05))[:, None]
        else:
            for _ in range(12):
                N = normalen(P, Q)
                for k in (1, -1): V = P * A(k, 1, 1); i = np.all((V > A(.04, -.23, 0)) & (V < A(.185, .10, .272)), 1); f = tast(Sf, Sa, V[i]); f = np.where(f < -.012, 1, f); P[i] += N[i] * ((f < .0060) * .0018)[:, None]
        verd = np.zeros(len(P))
        if n == 'jacke': d = WR.d([P[:, 0], P[:, 1], P[:, 2]]); verd = ((d < .004) & (P[:, 2] > 1.10) & (P[:, 2] < 1.40) & (np.abs(P[:, 0]) < .118)).astype(float)
        P, Q, R, verd = feiner(P, Q, R, verd); P, Q, R, verd = feiner(P, Q, R, verd); P, m, a = stoffnaehte(n, P, Q, R); T[n] = (P, Q, m, a, verd); sag(n, len(P))
    for n in K: K[n][0][:, 2] -= .015
    T['haut'] = K['haut'] + (None,); T['helm'] = K['helm'] + (None,); T['haar'] = K['haar'] + (None,); T['riemen'] = K['riemen'] + (None,); T['weste'] = W + (None,); T['kragen'] = kr + (None,); T['stiefelL'] = st + (None,); T['stiefelR'] = spiegel(st) + (None,)
    for s in 'LR': M, o = handlage(s); V, Q, m, a = hs; T['handschuh' + s] = (V @ M.T + o, Q[:, ::-1] if s == 'L' else Q, m, a, None)
    np.savez(f'{TMP}/teile.npz', **{f'{n}_{k}': v for n, t in T.items() for k, v in zip(('P', 'Q', 'm', 'a', 'v'), t) if v is not None}); sag('Teile fertig', {n: len(t[0]) for n, t in T.items()})
FARB = {'haar': (.05, .035, .02), 'jacke': (.115, .125, .070), 'hose': (.115, .125, .070), 'kragen': (.115, .125, .070), 'haut': (.52, .33, .23), 'helm': (.125, .130, .080), 'riemen': (.10, .10, .075), 'weste': (.105, .105, .070), 'stiefel': (.105, .070, .042), 'handschuh': (.12, .10, .07)}
def bunt(z, n): c = A(*FARB[n.rstrip('LR')]); m, a = z[n + '_m'][:, None], z[n + '_a'][:, None]; return (c * (1 - m) + A(.018, .018, .018) * m) * a
def teileliste(): z = lade('teile'); return {n[:-2]: (z[n], z[n[:-2] + '_Q'], bunt(z, n[:-2])) for n in z.files if n.endswith('_P')}
if 'teile' in SCHRITTE: teile()
if 'teilebild' in SCHRITTE:
    T = teileliste(); Z = (0, 0, .95); vorschau(T, f'{TMP}/teile1.jpg', [((-1.5, -3.5, 1.35), Z, 60), ((1.6, 3.4, 1.4), Z, 60), ((-.45, -1.25, 1.60), (0, 0, 1.52), 62), ((1.15, -.75, 1.45), (.02, 0, 1.42), 60)], 620, 1100, 16)
if 'nahbild' in SCHRITTE:
    T = teileliste(); vorschau(T, f'{TMP}/teile2.jpg', [((-.10, -.95, 1.70), (0, 0, 1.68), 80), ((.85, -.30, 1.70), (.05, 0, 1.60), 80), ((-.3, 1.2, 1.5), (0, 0, 1.38), 62), ((.45, -1.0, .35), (.02, -.03, .20), 62), ((1.05, -.75, 1.05), (.48, -.05, 1.12), 80)], 620, 800, 16)

# ---------- Leichte Netze, Gewichte, Bilder ----------
KNO = ['becken', 'lende', 'brust', 'hals', 'kopf']; ELT = {'becken': None, 'lende': 'becken', 'brust': 'lende', 'hals': 'brust', 'kopf': 'hals'}; FI = ['zeige', 'mittel', 'ring', 'klein']
for S_ in 'LR':
    for n_, e_ in [('schluessel', 'brust'), ('ober', 'schluessel' + S_), ('unter', 'ober' + S_), ('dreh', 'unter' + S_), ('hand', 'unter' + S_)] + [(f + str(j), ('hand' if j == 1 else f + '1') + S_) for f in FI + ['daumen'] for j in (1, 2)] + [('schenkel', 'becken'), ('schien', 'schenkel' + S_), ('fuss', 'schien' + S_), ('zehen', 'fuss' + S_)]: KNO.append(n_ + S_); ELT[n_ + S_] = e_
KI = {n: i for i, n in enumerate(KNO)}
def ruhe():  # Drehpunkte aller Knochen in Ruhe
    R = {n: J[n] for n in KNO if n in J}
    for S in 'LR':
        M, o = handlage(S); R['dreh' + S] = J['unter' + S]
        for f in FI: G, _ = fingerkette(f); R[f + '1' + S] = M @ G[0] + o; R[f + '2' + S] = M @ G[1] + o
        R['daumen1' + S] = M @ DAUM[0] + o; R['daumen2' + S] = M @ DAUM[1] + o
    return R
def gewichte(teil, P):  # Anteile je Knochen
    W = np.zeros((len(P), len(KNO))); x, y, z = P.T; se = lambda n, w: W.__setitem__((slice(None), KI[n]), W[:, KI[n]] + w)
    if teil == 'haut': q = z - .4 * y; k = sm(1.525, 1.600, q); se('kopf', k); se('hals', 1 - k)
    elif teil in ('helm', 'riemen', 'haar'): se('kopf', 1.)
    elif teil == 'kragen': k = .55 * sm(1.495, 1.545, z); se('hals', k); se('brust', 1 - k)
    elif teil == 'weste': u = z < 1.062; se('becken', u * 1.); se('brust', 1. - u)
    elif teil in ('jacke', 'flaggeArm'):
        ar = np.zeros(len(P)); schl = np.zeros(len(P))
        for S, k in (('L', 1), ('R', -1)):
            t, th, r, ax = arm(P, S); s = x * k > 0; q = (P - J['ober' + S]) @ ((J['unter' + S] - J['ober' + S]) / OA); w = sm(-.060, .085, q) * sm(.115, .180, x * k) * s; x0 = np.where(z < 1.345, .183 + .40 * (1.345 - z), .183 - .9 * (z - 1.345)); wd = .014 + .35 * np.maximum(z - 1.345, 0); w = np.where((x * k > .26), 1., w) * s * sm(-1, 1, (x * k - x0) / wd) * (1 - sm(.110, .150, r)); e = (np.where(t < 1, (t - 1) * OA, (t - 1) * UA)); wu = sm(-.055, .060, e); d = sm(.20, .92, t - 1); se('ober' + S, w * (1 - wu)); se('unter' + S, w * wu * (1 - d)); se('dreh' + S, w * wu * d); ar += w
            c = (1 - w) * sm(.085, .165, x * k) * sm(1.33, 1.43, z) * s; se('schluessel' + S, c); schl += c
        rest = np.clip(1 - ar - schl, 0, 1); b = sm(1.015, 1.085, z); se('brust', rest * b); sch = .42 * (1 - sm(.868, .985, z)); li = sm(-.05, .05, x); se('schenkelL', rest * (1 - b) * sch * li); se('schenkelR', rest * (1 - b) * sch * (1 - li)); se('becken', rest * (1 - b) * (1 - sch))
    elif teil == 'hose':
        b = sm(.835, .995, z); li = sm(-.03, .03, x); se('becken', b)
        for S, w in (('L', li), ('R', 1 - li)): t = bein(P, S)[0]; e = np.where(t < 1, (t - 1) * .43, (t - 1) * .413); k = sm(-.065, .065, e); se('schenkel' + S, (1 - b) * w * (1 - k)); se('schien' + S, (1 - b) * w * k)
    elif teil[:-1] == 'stiefel': S = teil[-1]; k = 1 - sm(.095, .200, z); t = sm(.088, .135, -y) * k; se('schien' + S, 1 - k); se('fuss' + S, k - t); se('zehen' + S, t)
    elif teil[:-1] == 'handschuh':
        S = teil[-1]; M, o = handlage(S); V = (P - o) @ M; h = sm(-.034, .006, V[:, 0]); se('dreh' + S, 1 - h); D = []; Bz = []
        for f in FI:
            G, r = fingerkette(f); seg = np.min([np.linalg.norm(V - (a + np.clip(((V - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a)), axis=1) for a, b in zip(G[:-1], G[1:])], 0) - r; D.append(seg); t0 = (G[1] - G[0]) / np.linalg.norm(G[1] - G[0]); t1 = (G[2] - G[1]) / np.linalg.norm(G[2] - G[1]); Bz.append((sm(-.014, .013, (V - G[0]) @ t0), sm(-.008, .008, (V - G[1]) @ (t0 + t1) / 2)))
        D = np.array(D); i = D.argmin(0); fw = np.zeros(len(P))
        for j, f in enumerate(FI): an = np.exp(-np.maximum(D[j] - D.min(0), 0) / .0016); an /= np.exp(-np.maximum(D - D.min(0), 0) / .0016).sum(0); w = an * Bz[j][0] * h; se(f + '1' + S, w * (1 - Bz[j][1])); se(f + '2' + S, w * Bz[j][1]); fw += w
        dd = np.min([np.linalg.norm(V - (a + np.clip(((V - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a)), axis=1) for a, b in zip(DAUM[1:-1], DAUM[2:])], 0); ta = (DAUM[1] - DAUM[0]) / np.linalg.norm(DAUM[1] - DAUM[0]); tb = (DAUM[2] - DAUM[1]) / np.linalg.norm(DAUM[2] - DAUM[1]); nah = 1 - sm(.012, .026, np.minimum(dd, np.linalg.norm(V - (DAUM[0] + np.clip((V - DAUM[0]) @ ta, 0, .046)[:, None] * ta), axis=1) - .004)); w1 = nah * sm(.012, .050, (V - DAUM[0]) @ ta) * (V[:, 1] > .015); w2 = sm(-.010, .010, (V - DAUM[1]) @ (ta + tb) / 2); w1 = np.minimum(w1, 1 - fw); se('daumen1' + S, w1 * h * (1 - w2)); se('daumen2' + S, w1 * h * w2); se('hand' + S, np.maximum(h - fw - w1 * h, 0))
    elif teil == 'flaggeWeste': se('brust', 1.)
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
def vier(W):  # die vier stärksten Knochen, Summe 255
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w /= w.sum(1, keepdims=True); q = np.round(w * 255).astype(int); q[:, 0] += 255 - q.sum(1); return i.astype(np.uint8), q.astype(np.uint8)
KLASSE = {'haut': 0, 'jacke': 1, 'hose': 1, 'kragen': 1, 'helm': 2, 'weste': 3, 'riemen': 4, 'stiefelL': 5, 'stiefelR': 5, 'handschuhL': 6, 'handschuhR': 6, 'flaggeArm': 7, 'flaggeWeste': 7, 'haar': 8}
STUFE = {'nah': dict(haar=190, haut=820, helm=1650, riemen=1450, kragen=300, jacke=2950, hose=2000, weste=2700, stiefel=500, handschuh=520, bild=2048, tarn=1024), 'fern': dict(haar=50, haut=170, helm=400, riemen=260, kragen=70, jacke=820, hose=560, weste=640, stiefel=120, handschuh=140, bild=1024, tarn=512)}
def leichter(P, Q, ziel, n):  # Dreiecksnetz mit etwa ziel Dreiecken
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    o = objekt(n, P, Q); bpy.context.view_layer.objects.active = o; k = len(Q) * (Q.shape[1] - 2); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ziel / k; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get('co', V); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); V, T = V.reshape(-1, 3).astype(float), T.reshape(-1, 3).astype(np.int64)
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; _, i = np.unique(np.sort(T, 1), axis=0, return_index=True); return putzen(V, T[np.sort(i)])
def abwickeln(P, T, ins, bild, gr):  # ins: Inselnummer je Dreieck (−1 = Blender wählt); Rückgabe uv je Dreiecksecke
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    o = objekt('uv', P, T); me = o.data; me.uv_layers.new(name='uv'); bpy.context.view_layer.objects.active = o; o.select_set(True); frei = ins < 0; V = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', V); assert (V.reshape(-1, 3) == T).all(), 'Netz geändert'
    E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', E); E = np.sort(E.reshape(-1, 2), 1); ke = E[:, 0].astype(np.int64) * len(P) + E[:, 1]; so = np.argsort(ke); a = np.concatenate([np.sort(T[:, [i, (i + 1) % 3]], 1) for i in range(3)]); kk = np.searchsorted(ke[so], a[:, 0] * len(P) + a[:, 1]); kk = so[kk]; lo = np.full(len(E), 10 ** 6); hi = np.full(len(E), -10 ** 6); I = np.tile(ins, 3); np.minimum.at(lo, kk, I); np.maximum.at(hi, kk, I); me.edges.foreach_set('use_seam', (lo != hi)); wahl = lambda m: (me.polygons.foreach_set('select', m), me.update())
    bpy.context.tool_settings.mesh_select_mode = (False, False, True); wahl(frei); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0., area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); wahl(~frei); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=3.2 / bild, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, F); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2).astype(float); d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; sag('Abwicklung nutzt', round(float(np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2), 3)); return uv
def raster(uv, n):  # Bildpunkte → Dreieck und Anteile
    tri = np.full((n, n), -1, np.int32); bar = np.zeros((n, n, 3), F); p = uv * n - .5
    for k in range(len(p)):
        a, b, c = p[k]; lo = np.maximum(np.floor(p[k].min(0)).astype(int) - 1, 0); hi = np.minimum(np.ceil(p[k].max(0)).astype(int) + 2, n); D = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(D) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); u = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / D; v = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / D; w = 1 - u - v; e = .02; i = (u >= -e) & (v >= -e) & (w >= -e); tri[Y[i], X[i]] = k; bar[Y[i], X[i]] = np.stack([w[i], u[i], v[i]], 1)
    return tri, bar
def verschattung(teile, P, N, weit=.45, n=64):  # Anteil des freien Halbraums
    from mathutils.bvhtree import BVHTree
    V = []; T = []; o = 0
    for p, t in teile: V.append(p); T.append(t + o); o += len(p)
    B = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(T).tolist()); out = np.zeros(len(P)); g = (1 + 5 ** .5) / 2; i = np.arange(n) + .5; zz = np.sqrt(1 - i / n * .98); rr = np.sqrt(1 - zz * zz); ph = 2 * math.pi * i / g; D = np.stack([rr * np.cos(ph), rr * np.sin(ph), zz], 1); h = np.where(np.abs(N[:, 2:]) < .9, A(0, 0, 1), A(1, 0, 0)); tx = np.cross(h, N); tx /= np.linalg.norm(tx, axis=1, keepdims=True); ty = np.cross(N, tx); O = P + N * .0035
    for k in range(len(P)):
        R = D[:, :1] * tx[k] + D[:, 1:2] * ty[k] + D[:, 2:] * N[k]; ok = O[k].tolist(); s = 0.
        for r in R.tolist(): q = B.ray_cast(ok, r, weit)[3]; s += 1. if q is None else (q / weit) ** 2 * .6
        out[k] = s / n
    return out
def schreib(datei, meta, felder):  # eine Datei: Länge, JSON, Daten
    off = 0; meta['felder'] = {}; roh = b''
    for n, a in felder.items(): meta['felder'][n] = [str(a.dtype), list(a.shape), off]; b = a.tobytes(); b += b'\0' * (-len(b) % 4); roh += b; off += len(b)
    j = json.dumps(meta, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(datei, 'wb').write(np.uint32(len(j)).tobytes() + j + roh); sag(datei, os.path.getsize(datei) // 1024, 'KB')
def bildschreib(datei, a):  # verlustfrei, erste Zeile = v 0
    from PIL import Image
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(datei, lossless=True, quality=70, method=5); sag(datei, os.path.getsize(datei) // 1024, 'KB')
def erf01(x): return .5 * (1 + np.sign(x) * np.sqrt(1 - np.exp(-(x * x) * 2 / math.pi)))      # Normalverteilung → Flächenanteil
def tarnfelder(P): return np.stack([erf01(rauschfeld(P * A(1, 1, 1.45), .082, 11, 3) * 1.6), erf01(rauschfeld(P * A(1, 1, 1.35), .056, 12, 3) * 1.6), erf01(rauschfeld(P, .024, 13, 2) * 1.6)], 1)
def patches(z, fein):  # kleine Landesflaggen: linker Oberarm und Weste, uv = Flagge (0,0 = oben am Mast)
    nu, nv = (6, 4) if fein else (2, 1); g = np.stack(np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'), -1).reshape(-1, 2); q = lambda i, j: i * (nv + 1) + j; T = np.array([t for i in range(nu) for j in range(nv) for t in ((q(i, j), q(i, j + 1), q(i + 1, j + 1)), (q(i, j), q(i + 1, j + 1), q(i + 1, j)))]); out = []
    R, P, Q = z['ruheA'], z['jacke_P'], z['jacke_Q']; t, th, r, _ = arm(R, 'L'); m = (R[:, 0] > .2) & (t > .1) & (t < .95) & (np.abs(th) < 1.3); X = np.stack([th[m] * .070 - .004, (t[m] - .5) * OA], 1); N = normalen(P, Q); d, i = cKDTree(X).query(np.stack([.042 - .084 * g[:, 0], .012 - .028 + .056 * g[:, 1]], 1), k=60); p = P[m][i].mean(1); n = N[m][i].mean(1); n /= np.linalg.norm(n, axis=1, keepdims=True); out.append(('flaggeArm', p + n * (.0030 if fein else .0060), T, n, g))
    s = -.0465 + .093 * g[:, 0]; zz = 1.314 + .031 - .062 * g[:, 1]; w = np.interp(s, _ks, _th); D = np.stack([np.sin(w), -np.cos(w), 0 * w], 1); lo, hi = np.full(len(s), .05), np.full(len(s), .3); ziel = .0285 + .0205 + .0024 + (.0016 if fein else .0035)
    for _ in range(40): mid = (lo + hi) / 2; p = D * mid[:, None] + A(0, _wr[4], 0) + np.stack([0 * s, 0 * s, zz], 1); f = WR.d(p.T.astype(F)); lo = np.where(f < ziel, mid, lo); hi = np.where(f < ziel, hi, mid)
    n = np.stack([np.sin(w) * .5, -np.cos(w), 0 * w], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); out.append(('flaggeWeste', p, T, n, g)); out2 = []
    for a, p, T, n, g in out:  # Umlaufsinn nach außen
        c = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); out2.append((a, p, T if np.einsum('ij,ij->i', c, n[T[:, 0]]).mean() > 0 else T[:, ::-1], n, g))
    return out2
def insel(teil, P, T):  # Schnittmuster der Kleidung: Vorder- und Rückseite je Schlauch, sonst −1
    m = P[T].mean(1); i = np.full(len(T), -1)
    if teil == 'jacke':
        i = (m[:, 1] > .008).astype(int)
        for S, k in (('L', 1), ('R', -1)): t, th, _, _ = arm(m, S); g = (np.abs(m[:, 0]) > .19) & (m[:, 0] * k > 0); i[g] = (2 if S == 'L' else 4) + (np.abs(th[g]) > math.pi / 2)
    if teil == 'hose':
        for S, k in (('L', 1), ('R', -1)): g = m[:, 0] * k >= 0; i[g] = (10 if S == 'L' else 12) + (m[g, 1] > .004)
    if teil == 'kragen': i = 20 + (m[:, 1] > .018)
    return i
def zusammen(D):  # gleiche Punkte (Lage, uv) wieder zusammenlegen
    K = np.concatenate([np.round(D['P'] * 2e5), np.round(D['uv'] * 32767), D['k'][:, None] * 1.], 1); _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); return i, inv.ravel()
def netz(stufe):
    S = STUFE[stufe]; z = dict(lade('teile')); st = lade('stoff'); z['ruheA'] = None; H = {}
    # Ruhelage des feinen Stoffs für die Armflagge
    a, b, c = st['jacke_P'], st['jacke_Q'], st['jacke_R']; a, b, c = feiner(a, b, c); a, b, c = feiner(a, b, c); z['ruheA'] = c; teile_ = [n[:-2] for n in z if n.endswith('_P')]; L = {}
    for n in teile_:
        P, Q = z[n + '_P'], z[n + '_Q']; k = STUFE[stufe][n if n in S else n[:-1]]
        if n in ('jacke', 'hose'): Q0 = st[n + '_Q']; P0 = P[:len(st[n + '_P'])]; v = z[n + '_v'][:len(P0)] * (np.abs(P0[:, 0]) < .118); Q0 = Q0[~(v[Q0] > .5).all(1)]; Q0 = Q0[P0[Q0].mean(1)[:, 2] < (.955 if n == 'hose' else 9)]; P0, Q0 = putzen(P0, Q0)
        else:
            P0, Q0 = P, Q; m = P0[Q0].mean(1); k0 = np.ones(len(Q0), bool)
            if n == 'haut': k0 = (m[:, 2] > 1.490) & ~((m[:, 2] > 1.775))
            if n[:-1] == 'stiefel': k0 = m[:, 2] < .262
            P0, Q0 = putzen(P0, Q0[k0])
        L[n] = leichter(P0, Q0, k * (1.07 if n in ('weste', 'helm', 'riemen') else 1), n); H[n] = cKDTree(P)
    for n in ('weste', 'helm', 'riemen', 'kragen'):  # nie sichtbare Innenseiten weglassen
        p, t = L[n]; c = p[t].mean(1); nn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12); a = verschattung(list(L.values()), c, nn, .45, 20); a = np.maximum(a, 0) > .012; L[n] = putzen(p, t[a])
    sag('verkleinert', {n: len(t[1]) for n, t in L.items()})
    # Verschattung auf den leichten Netzen der nahen Stufe
    if stufe == 'nah':
        PA_ = []; NA = []
        for n in teile_: P, Q = z[n + '_P'], z[n + '_Q']; N = normalen(P, Q); i = np.random.default_rng(1).permutation(len(P))[:{'jacke': 14000, 'hose': 8000, 'weste': 16000, 'helm': 7000, 'riemen': 5000}.get(n, 3500)]; PA_.append(P[i]); NA.append(N[i])
        ao = verschattung([(p, t) for p, t in L.values()], np.concatenate(PA_), np.concatenate(NA)); np.savez(f'{TMP}/ao.npz', P=np.concatenate(PA_), N=np.concatenate(NA), ao=ao, t=np.repeat(np.arange(len(PA_)), [len(p) for p in PA_])); sag('Verschattung', ao.mean())
    ao = lade('ao'); V = []; T = []; I = []; te = []; o = 0
    for j, n in enumerate(teile_): p, t = L[n]; i = insel(n, p, t); V.append(p); T.append(t + o); I.append(np.where(i >= 0, i, -1)); te.append(np.full(len(t), j)); o += len(p)
    V, T, I, te = [np.concatenate(q) for q in (V, T, I, te)]; uv = abwickeln(V, T, I, S['bild'], S); n = S['bild']; tri, bar = raster(uv, n); da = tri >= 0; pt = np.einsum('ij,ijk->ik', bar[da], V[T[tri[da]]]); fn = normalen(V, T); nt = np.einsum('ij,ijk->ik', bar[da], fn[T[tri[da]]]); nt /= np.linalg.norm(nt, axis=1, keepdims=True); tt = te[tri[da]]; No = np.zeros((len(pt), 3)); Mo = np.zeros((len(pt), 3)); po = pt.copy()
    for j, m in enumerate(teile_):
        i = np.where(tt == j)[0]; P, Q = z[m + '_P'], z[m + '_Q']; N = normalen(P, Q); p = pt[i]; ns = nt[i]
        for r in range(2): d, k = H[m].query(p, k=6, workers=-1); g = np.maximum(np.einsum('ijk,ik->ij', N[k], ns), 0) ** 2 / (d + 2e-4) + 1e-9; g /= g.sum(1, keepdims=True); q = np.einsum('ij,ijk->ik', g, P[k]); p = p + ns * np.einsum('ij,ij->i', q - p, ns)[:, None]
        d, k = H[m].query(p, k=4, workers=-1); g = (np.maximum(np.einsum('ijk,ik->ij', N[k], ns), 0) + .02) / (d + 2e-4); g /= g.sum(1, keepdims=True); no = np.einsum('ij,ijk->ik', g, N[k]); No[i] = no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9); po[i] = p; Mo[i, 1] = np.einsum('ij,ij->i', g, z[m + '_a'][k]) * 127.5; Mo[i, 2] = np.einsum('ij,ij->i', g, z[m + '_m'][k]) * 255
        a = np.where(ao['t'] == j)[0]; d, k = cKDTree(ao['P'][a]).query(p, k=10, workers=-1); g = (np.maximum(np.einsum('ijk,ik->ij', ao['N'][a][k], No[i]), 0) ** 2 + .01) / (d + .002) ** 2; g /= g.sum(1, keepdims=True); Mo[i, 0] = np.einsum('ij,ij->i', g, ao['ao'][a][k]) * 255
    sag('Bildpunkte', len(pt)); fuell = ndimage.distance_transform_edt(~da, return_distances=False, return_indices=True)
    def bild(w, m): a = np.zeros((n, n, 3)); a[da] = w; a = a[fuell[0], fuell[1]]; return a if m == n else a.reshape(m, n // m, m, n // m, 3).mean((1, 3))
    bildschreib(f'{ZIEL}/soldat_{stufe}_n.webp', bild(No * 127.5 + 127.5, n)); bildschreib(f'{ZIEL}/soldat_{stufe}_m.webp', bild(Mo, n)); bildschreib(f'{ZIEL}/soldat_{stufe}_t.webp', bild(tarnfelder(po) * 255, S['tarn']))
    # Punkte je Ecke, dann gleiche zusammenlegen
    D = {'P': V[T].reshape(-1, 3), 'uv': uv.reshape(-1, 2), 'k': np.array([KLASSE[m] for m in teile_])[np.repeat(te, 3)], 'N': fn[T].reshape(-1, 3)}; W = np.zeros((len(V), len(KNO))); o = 0
    for m in teile_: p = L[m][0]; W[o:o + len(p)] = gewichte(m, p); o += len(p)
    W = W[T].reshape(-1, len(KNO)); i, inv = zusammen(D); D = {k: v[i] for k, v in D.items()}; W = W[i]; X = inv.reshape(-1, 3)
    for m, p, t, no, g in patches(z, stufe == 'nah'): X = np.concatenate([X, t + len(D['P'])]); D = {'P': np.r_[D['P'], p], 'uv': np.r_[D['uv'], g], 'k': np.r_[D['k'], np.full(len(p), 7)], 'N': np.r_[D['N'], no]}; W = np.r_[W, gewichte(m, p)]
    bi, bw = vier(W); R = ruhe(); meta = {'knochen': KNO, 'eltern': [KI[ELT[k]] if ELT[k] else -1 for k in KNO], 'ruhe': [[round(float(q), 5) for q in R[k]] for k in KNO], 'hand': {s: [[round(float(q), 5) for q in r] for r in handlage(s)[0].T] for s in 'LR'}, 'spitze': {s: [round(float(q), 5) for q in J['spitze' + s]] for s in 'LR'}, 'dreiecke': len(X), 'punkte': len(D['P'])}
    schreib(f'{ZIEL}/soldat_{stufe}.bin', meta, {'ort': D['P'].astype(F), 'uv': np.round(np.clip(D['uv'], 0, 1) * 65535).astype(np.uint16), 'normale': np.round(np.c_[D['N'], 0 * D['N'][:, :1]] * 127).astype(np.int8), 'knochen': bi, 'gewicht': bw, 'klasse': np.c_[D['k'], D['k'] * 0, D['k'] * 0, D['k'] * 0].astype(np.uint8), 'ecken': X.astype(np.uint16)}); sag(stufe, len(X), 'Dreiecke', len(D['P']), 'Punkte')
if 'netz' in SCHRITTE: os.makedirs(ZIEL, exist_ok=True); netz('nah'); netz('fern')
if 'nahnetz' in SCHRITTE: netz('nah')
if 'fernnetz' in SCHRITTE: netz('fern')

# ---------- Hand für Nahaufnahmen: Handschuh und Unterarm mit Ärmel, Fingerspitzen nach +x, Daumen +y, Handrücken +z, Ursprung im Handgelenk (rechte Hand; die linke ist gespiegelt) ----------
HKN = ['arm', 'hand'] + [f + str(j) for f in FI for j in (1, 2, 3)] + ['daumen1', 'daumen2', 'daumen3']; HEL = [-1, 0] + [q for i in range(4) for q in (1, 2 + 3 * i, 3 + 3 * i)] + [1, 14, 15]
def handgewichte(V, arm_):
    W = np.zeros((len(V), len(HKN))); h = sm(-.036, .008, V[:, 0]) * (~arm_); W[:, 0] = 1 - h; D = []; Bz = []
    ab = lambda a, b: np.linalg.norm(V - (a + np.clip(((V - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a)), axis=1); ri = lambda a, b: (b - a) / np.linalg.norm(b - a)
    for f in FI:
        G, r = fingerkette(f); D.append(np.min([ab(a, b) for a, b in zip(G[:-1], G[1:])], 0) - r); t = [ri(a, b) for a, b in zip(G[:-1], G[1:])]; Bz.append((sm(-.016, .013, (V - G[0]) @ t[0]), sm(-.0085, .0085, (V - G[1]) @ (t[0] + t[1]) / 2), sm(-.007, .007, (V - G[2]) @ (t[1] + t[2]) / 2)))
    D = np.array(D); an = np.exp(-np.maximum(D - D.min(0), 0) / .0013); an /= an.sum(0); fw = np.zeros(len(V))
    for j in range(4): a, b, c = Bz[j]; w = an[j] * a * h; W[:, 2 + 3 * j] = w * (1 - b); W[:, 3 + 3 * j] = w * b * (1 - c); W[:, 4 + 3 * j] = w * b * c; fw += w
    ta, tb, tc = ri(DAUM[0], DAUM[1]), ri(DAUM[1], DAUM[2]), ri(DAUM[2], DAUM[3]); d = np.minimum(np.minimum(ab(DAUM[1], DAUM[2]), ab(DAUM[2], DAUM[3])), ab(DAUM[0], DAUM[1]) - .004); w = (1 - sm(.012, .027, d)) * sm(.008, .050, (V - DAUM[0]) @ ta) * (V[:, 1] > .012) * h; w = np.minimum(w, h - fw); b = sm(-.011, .011, (V - DAUM[1]) @ (ta + tb) / 2); c = sm(-.009, .009, (V - DAUM[2]) @ (tb + tc) / 2)
    W[:, 14] = w * (1 - b); W[:, 15] = w * b * (1 - c); W[:, 16] = w * b * c; W[:, 1] = np.maximum(h - fw - w, 0); return W / W.sum(1, keepdims=True)
def hand():
    h = .00075; ax, P = gitter((-.050, -.056, -.074), (.200, .082, .034), h); T = union([(n, np.maximum(f, -(P[0] + F(.046))), m, a) for n, f, m, a in handteile(P, fein=True)], ax); sag('Hand fein', len(T[0])); V, Q, m, a = T
    z = lade('teile'); st = lade('stoff'); R, B_ = st['jacke_R'], st['jacke_Q']; pf, qf = st['jacke_P'], B_
    for _ in range(2): pf, qf, R = feiner(pf, qf, R)
    P2 = z['jacke_P']; Q2 = z['jacke_Q']; t = arm(R, 'L')[0]; M, o = handlage('L'); g = (R[:, 0] > .22) & (t > .55); Q2 = Q2[g[Q2].all(1)][:, ::-1]; n0 = len(st['jacke_P']); Pg = P2[:n0]; Qg = B_[g[:n0][B_].all(1)][:, ::-1]; fein, Qf, ma, aa, Rf = putzen(P2, Q2, z['jacke_m'], z['jacke_a'], R); fein = (fein - o) @ M; grob, Qg = putzen(Pg, Qg); b = rand(Qg); t_, _, _, a_ = arm(grob[b], 'L'); i = t_ < .8; grob[b[i]] += a_[i] * ((.545 - t_[i]) * OA)[:, None]; grob = (grob - o) @ M
    # Landesflagge auf dem Unterarm, mit Klettfeld darunter
    s0, b0, h0 = -.105, .0410, .0275
    def zf(p): x, y = p[:, 0] - s0, p[:, 1]; return np.stack([1 + 0 * x, x, y, x * x, x * y, y * y], 1)
    N = normalen(fein, Qf); i = (N[:, 2] > .25) & (np.abs(fein[:, 0] - s0) < b0 * 1.4) & (np.abs(fein[:, 1]) < h0 * 1.4) & (fein[:, 2] > 0); KO = np.linalg.lstsq(zf(fein[i]), fein[i][:, 2], rcond=None)[0]; KO[0] += .001
    def flach(p, n): z_ = zf(p) @ KO; q_, _ = kasten(p[:, 0] - s0, p[:, 1], b0 + .013, h0 + .011, .008, .010); q_ = q_ * (n[:, 2] > 0) * (np.abs(p[:, 2] - z_) < .030); p = p.copy(); p[:, 2] += q_ * (z_ - p[:, 2]); return p      # Stoff unter der Flagge glatt
    fein = flach(fein, N); grob = flach(grob, normalen(grob, Qg)); N = normalen(fein, Qf); oben_ = (N[:, 2] > .25) & (fein[:, 2] > 0); X = fein[:, :2]; k = cKDTree(X[oben_]); feld, d = kasten(X[:, 0] - s0, X[:, 1], b0 + .006, h0 + .005, .004, .0012); fein = fein + N * (feld * oben_ * .0012)[:, None]; aa = aa * np.where(oben_, 1 - .2 * feld, 1)
    L = [leichter(V, Q, 5200, 'hand'), leichter(grob, Qg, 2600, 'aermel')]; H = [(V, normalen(V, Q), m, a), (fein, normalen(fein, Qf), ma, aa)]; VV = np.concatenate([L[0][0], L[1][0]]); TT = np.concatenate([L[0][1], L[1][1] + len(L[0][0])]); te = np.repeat([0, 1], [len(L[0][1]), len(L[1][1])]); mi_ = VV[TT].mean(1); fo = normalen(VV, TT); fm = fo[TT].mean(1)
    ins = np.where(te == 1, 1 + (mi_[:, 2] > np.interp(mi_[:, 0], [-.3, 0], [-.01, -.004])), -1); uv = abwickeln(VV, TT, ins, 2048, None); tri, bar = raster(uv, 2048); da = tri >= 0; pt = np.einsum('ij,ijk->ik', bar[da], VV[TT[tri[da]]]); nt = np.einsum('ij,ijk->ik', bar[da], fo[TT[tri[da]]]); nt /= np.linalg.norm(nt, axis=1, keepdims=True); tt = te[tri[da]]; No = np.zeros_like(pt); Mo = np.zeros_like(pt); po = pt.copy()
    PA_ = []; NA = []
    for q in H: i = np.random.default_rng(2).permutation(len(q[0]))[:14000]; PA_.append(q[0][i]); NA.append(q[1][i])
    ao = verschattung(L, np.concatenate(PA_), np.concatenate(NA), .12, 48); ao = [ao[:14000], ao[14000:]]
    for j, (hp, hn, hm, ha) in enumerate(H):
        i = np.where(tt == j)[0]; K = cKDTree(hp); p = pt[i]; ns = nt[i]
        for r in range(2): d, k = K.query(p, k=6, workers=-1); g = np.maximum(np.einsum('ijk,ik->ij', hn[k], ns), 0) ** 2 / (d + 2e-4) + 1e-9; g /= g.sum(1, keepdims=True); q = np.einsum('ij,ijk->ik', g, hp[k]); p = p + ns * np.einsum('ij,ij->i', q - p, ns)[:, None]
        d, k = K.query(p, k=4, workers=-1); g = (np.maximum(np.einsum('ijk,ik->ij', hn[k], ns), 0) + .02) / (d + 1e-4); g /= g.sum(1, keepdims=True); no = np.einsum('ij,ijk->ik', g, hn[k]); No[i] = no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9); po[i] = p; Mo[i, 1] = np.einsum('ij,ij->i', g, ha[k]) * 127.5; Mo[i, 2] = np.einsum('ij,ij->i', g, hm[k]) * 255
        d, k = cKDTree(PA_[j]).query(p, k=10, workers=-1); g = (np.maximum(np.einsum('ijk,ik->ij', NA[j][k], No[i]), 0) ** 2 + .01) / (d + .001) ** 2; g /= g.sum(1, keepdims=True); Mo[i, 0] = np.einsum('ij,ij->i', g, ao[j][k]) * 255
    # Nähte am Handschuh: Stichlinien an den Fingerseiten als feine Zeichnung
    f = ndimage.distance_transform_edt(~da, return_distances=False, return_indices=True)
    def bild(w, m_): a_ = np.zeros((2048, 2048, 3)); a_[da] = w; a_ = a_[f[0], f[1]]; return a_ if m_ == 2048 else a_.reshape(m_, 2048 // m_, m_, 2048 // m_, 3).mean((1, 3))
    bildschreib(f'{ZIEL}/soldat_hand_n.webp', bild(No * 127.5 + 127.5, 2048)); bildschreib(f'{ZIEL}/soldat_hand_m.webp', bild(Mo, 2048)); bildschreib(f'{ZIEL}/soldat_hand_t.webp', bild(tarnfelder(po @ M.T + o) * 255, 1024))
    D = {'P': VV[TT].reshape(-1, 3), 'uv': uv.reshape(-1, 2), 'k': np.where(np.repeat(te, 3) == 0, 6, 1), 'N': fo[TT].reshape(-1, 3)}; i, inv = zusammen(D); D = {k: v[i] for k, v in D.items()}; X3 = inv.reshape(-1, 3)
    nu, nv = 8, 5; g = np.stack(np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'), -1).reshape(-1, 2); xy = np.stack([s0 + b0 * (2 * g[:, 0] - 1), h0 * (1 - 2 * g[:, 1])], 1); Po, No_ = fein[oben_], normalen(fein, Qf)[oben_]; d, k = cKDTree(Po[:, :2]).query(xy, k=30); p = np.c_[xy, zf(xy) @ KO + .0012]; e_ = 1e-4; n = np.stack([-(zf(xy + A(e_, 0)) - zf(xy - A(e_, 0))) @ KO / (2 * e_), -(zf(xy + A(0, e_)) - zf(xy - A(0, e_))) @ KO / (2 * e_), 1 + 0 * xy[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); q = lambda i, j: i * (nv + 1) + j; pt_ = np.array([t for i in range(nu) for j in range(nv) for t in ((q(i, j), q(i, j + 1), q(i + 1, j + 1)), (q(i, j), q(i + 1, j + 1), q(i + 1, j)))]); c = np.cross(p[pt_[:, 1]] - p[pt_[:, 0]], p[pt_[:, 2]] - p[pt_[:, 0]]); pt_ = pt_ if np.einsum('ij,ij->i', c, n[pt_[:, 0]]).mean() > 0 else pt_[:, ::-1]
    n1 = len(D['P']); X3 = np.concatenate([X3, pt_ + n1]); arm_ = np.r_[D['k'] == 1, np.ones(len(p), bool)]; D = {'P': np.r_[D['P'], p + n * .0014], 'uv': np.r_[D['uv'], g], 'k': np.r_[D['k'], np.full(len(p), 7)], 'N': np.r_[D['N'], n]}
    bi, bw = vier(handgewichte(D['P'], arm_)); ge = [A(-.26, 0, 0), A(0, 0, 0)]
    for f_ in FI: ge += fingerkette(f_)[0][:3]
    ge += DAUM[:3]; meta = {'knochen': HKN, 'eltern': HEL, 'ruhe': [[round(float(v), 5) for v in g_] for g_ in ge], 'spitzen': {**{f_: [round(float(v), 5) for v in fingerkette(f_)[0][3]] for f_ in FI}, 'daumen': [round(float(v), 5) for v in DAUM[3]]}, 'dreiecke': len(X3), 'punkte': len(D['P'])}
    schreib(f'{ZIEL}/soldat_hand.bin', meta, {'ort': D['P'].astype(F), 'uv': np.round(np.clip(D['uv'], 0, 1) * 65535).astype(np.uint16), 'normale': np.round(np.c_[D['N'], 0 * D['N'][:, :1]] * 127).astype(np.int8), 'knochen': bi, 'gewicht': bw, 'klasse': np.c_[D['k'], D['k'] * 0, D['k'] * 0, D['k'] * 0].astype(np.uint8), 'ecken': X3.astype(np.uint16)}); sag('hand', len(X3), 'Dreiecke')
if 'hand' in SCHRITTE: hand()
