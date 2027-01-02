# März: ein junger Buckelwal liegt lebend auf einer Sandbank in der flachen Ostsee. Vier Helfer kümmern sich, hinten ein Schwimmbagger, Schilf und die Küste.
# Aufbau wie ein Schaukasten: Sand und Wasser sind vorn (y = 0,012) glatt angeschnitten, man sieht in das klare Wasser hinein.
from rb import *
from netzbau import *      # auch die Helfer mit Unterstrich (_map, _rau, _bump …)
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import figuren as fg
K_ = KM = .088        # 1 m = 0,088 Einheiten (Wal rund 10 m lang, Menschen 1,77 m, gleicher Maßstab)
ZH, ZW = .192, .145   # Höhe der Walachse, Wasserspiegel
VORN = .012           # Schnittebene vorn

# ==================== Wal ====================
_S = [0, .05, .15, .5, 1., 1.6, 2.3, 3.2, 4.2, 5.2, 6.2, 7.2, 8., 9., 9.6, 10.2]
_ob = PC(_S, [.0, .11, .20, .31, .40, .50, .64, .84, 1.00, 1.01, .90, .71, .55, .38, .27, .16])   # Höhe über, unter der Achse, halbe Breite (m)
_un = PC(_S, [.0, .20, .36, .61, .84, 1.02, 1.16, 1.24, 1.22, 1.05, .78, .50, .33, .21, .16, .11])
_br = PC(_S, [.0, .20, .37, .62, .80, .94, 1.04, 1.14, 1.17, 1.06, .84, .58, .39, .24, .20, .20])
_mu = PC([0, .5, 1., 1.4, 1.75, 2.0, 2.2, 2.4, 3.2, 4.2, 5.6, 7., 10.2], [90, 88., 86, 86, 90, 97, 107, 114, 116, 112, 107, 100, 95.])   # Winkel der Maullinie (hinter dem Mundwinkel nur Rasterlinie)
_eo = PC([0, 1., 2.3, 3.5, 5.5, 7.5, 10.2], [2.5, 2.7, 2.3, 2.05, 1.95, 1.75, 1.9]); _eu = PC([0, 1., 3., 5., 7.5, 10.2], [2.1, 2.15, 2.2, 2.1, 1.85, 1.9])
_zoff = PC([0, 4., 5.4, 6.4, 7.3, 8.1, 8.8, 9.5, 10.2, 11.5], [0, 0, -.05, -.18, -.37, -.48, -.42, -.12, .38, 1.55])
_psi = PC([0, 2.5, 4., 6., 8., 9.6, 11.5], [18, 20, 30, 48, 62, 60, 58.])
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
class Achse:
    """Mittellinie des Wals im Fach: Lage und Richtungen (T zum Schwanz, N zur Kamera, U nach oben)"""
    def __init__(s, kopf=(-.415, .40), heb=0.):
        q = np.linspace(0, 11.5, 1151); p = np.radians(_psi(q)); z = _zoff(q); z = z + heb * sm(7., 11.5, q) * np.maximum(q - 7.2, 0); dz = np.gradient(z, q); c = np.sqrt(np.maximum(1 - dz * dz, .05)); d = q[1] - q[0]; x = np.concatenate([[0], np.cumsum((np.cos(p) * c)[:-1] * d)]); y = np.concatenate([[0], np.cumsum((np.sin(p) * c)[:-1] * d)]); s.q = q; s.P = np.stack([kopf[0] + K_ * x, kopf[1] + K_ * y, ZH + K_ * z], 1); s.T = np.stack([np.cos(p) * c, np.sin(p) * c, dz], 1); s.T /= np.linalg.norm(s.T, axis=1)[:, None]; s.N = np.stack([np.sin(p), -np.cos(p), 0 * p], 1); s.U = np.cross(s.N, s.T)
    def __call__(s, X, S, Z):
        """Walmaße in m (X zur Kamera, S ab Schnauze, Z hoch) → Fach"""
        X, S, Z = np.broadcast_arrays(np.asarray(X, float), np.asarray(S, float), np.asarray(Z, float)); i = lambda A: np.stack([np.interp(S, s.q, A[:, k]) for k in range(3)], -1); return i(s.P) + K_ * (X[..., None] * i(s.N) + Z[..., None] * i(s.U)) + K_ * np.minimum(S, 0)[..., None] * s.T[0]
def normalen(P):
    a = np.gradient(P, axis=0); b = np.roll(P, -1, 1) - np.roll(P, 1, 1); n = np.cross(a, b); return n / (np.linalg.norm(n, axis=-1)[..., None] + 1e-12)
def rausch1(n, seed, sig):
    r = gaussian_filter1d(np.random.default_rng(seed).normal(size=n), sig, mode='wrap'); return r / (np.abs(r).max() + 1e-9)
def _hoecker():
    """Tuberkel: (s, Umfangsabstand zur Maullinie in m oder None = Mittelreihe, Radius, Höhe)"""
    R = np.random.default_rng(4); H = [(s + .04 * R.normal(), None, .055 + .018 * R.random(), .026) for s in np.linspace(.42, 1.72, 7)]
    H += [(s + .05 * R.normal(), .155 + .03 * R.normal(), .055 + .026 * R.random(), .028 + .014 * R.random()) for s in np.linspace(.28, 1.78, 9)] + [(s + .07 * R.normal(), .40 + .05 * R.normal(), .045 + .020 * R.random(), .022) for s in np.linspace(.58, 1.60, 6)]
    H += [(s + .05 * R.normal(), -.20 + .04 * R.normal(), .052 + .022 * R.random(), .026 + .012 * R.random()) for s in np.linspace(.22, 1.72, 9)] + [(s, -.38 + .08 * R.normal(), .055, .026) for s in (.16, .24, .36, .46)]; return H
HOECKER = _hoecker(); AUGE = (2.24, .19)
def koerper(nu=330, no=66, nn=88, heb=0., atem=0.):
    """Körper als Gitter: Punkte (nu, 2(no+nn), 3) im Fach und Merkmale; Rasterlinie no liegt genau auf der Maullinie"""
    u = np.linspace(0, 1, 4000); L0 = 10.2; dicht = 1.0 + 1.5 * (1 - sm(2.7, 3.4, u * L0)) + 4. * np.exp(-u * L0 / .10) + .7 * np.exp(-((u * L0 - 6.6) / .5) ** 2); c = np.cumsum(dicht); c = (c - c[0]) / (c[-1] - c[0]); s = np.interp(np.linspace(0, 1, nu), c, u) * L0; s[0] = .0006
    tm = np.radians(_mu(s))[:, None]; a = np.linspace(0, 1, no + 1); a = .5 * a + .5 * (.5 - .5 * np.cos(a * math.pi)); a = .45 * a + .55 * (1 - (1 - a) ** 1.5); b = np.linspace(0, 1, nn + 1)[1:]; b = .75 * b + .25 * b ** 1.9
    th = np.concatenate([tm * a[None], tm + (math.pi - tm) * b[None]], 1); H = th.shape[1]
    S = np.repeat(s[:, None], H, 1); w, ho, hu = _br(s)[:, None], _ob(s)[:, None], _un(s)[:, None]; at = 1 + atem * .024 * np.exp(-((S - 3.9) / 1.7) ** 2)
    eo, eu = _eo(s)[:, None], _eu(s)[:, None]; si, co = np.sin(th), np.cos(th); e = np.where(co > 0, eo, eu); X = w * np.abs(si) ** (2 / e) * at; Z = np.where(co > 0, ho * np.abs(co) ** (2 / eo), -hu * np.abs(co) ** (2 / eu)) * at
    Y = S.copy(); kopf = 1 - sm(1.95, 2.4, S); oben = np.arange(H)[None] < no
    d_ = np.sqrt((X - X[:, no:no + 1]) ** 2 + (Z - Z[:, no:no + 1]) ** 2); X = np.where(oben, X * (1 - .085 * kopf * sm(0, .05, d_)), X); Y = np.where(oben, Y + .15 * np.exp(-S / .45) * sm(0, .06, d_) * kopf, Y)   # Oberkiefer schmaler und kürzer
    lipp = np.where(~oben, np.exp(-((d_ - .085) / .075) ** 2), 0) * kopf * sm(0, .25, S)
    X0 = X; Z = Z + .13 * np.exp(-((S - 6.35) / .55) ** 2) * np.exp(-(X0 / .30) ** 2)                                                       # Buckel, Rückenfinne, Knöchel am Schwanzstiel
    fl = 1.45 * np.interp(S, [5.95, 6.25, 6.45, 6.62, 6.74, 6.82, 6.92, 7.08], [0, .05, .15, .245, .27, .215, .08, 0]); Z = Z + fl * np.exp(-(X0 / (.045 + .10 * (1 - np.clip(fl / .39, 0, 1)))) ** 2); Y = Y + .16 * (fl / .39) ** 2 * np.exp(-(X0 / .07) ** 2)
    Z = Z + .030 * np.exp(-(X0 / .09) ** 2) * sm(7.0, 7.3, S) * (1 - sm(8.8, 9.3, S)) * (.5 + .5 * np.cos((S - 7.) * 2 * math.pi / .30))
    zf = -1.06 + .5 * sm(5.6, 7.6, S) - .6 * sm(7.8, 9, S); Z = np.where(Z < zf + .12, zf + .12 * np.exp((Z - zf - .12) / .12), Z)                                                  # liegt auf dem Sand auf
    sp = lambda A, q=1: np.concatenate([A, q * A[:, -2:0:-1]], 1); X, Y, Z, th, d_, lipp, S = sp(X, -1), sp(Y), sp(Z), sp(th), sp(d_), sp(lipp), sp(S); kopf = 1 - sm(1.95, 2.4, S); n = X.shape[1]; ob = np.concatenate([np.arange(H) < no, (np.arange(H) < no)[-2:0:-1]])[None]; seite = np.where(np.arange(n) < H, 1, -1)
    A = Achse(heb=heb); L = np.stack([X, Y, Z], -1); nn_ = normalen(L); nn_ *= np.sign((nn_ * np.stack([X, 0 * X, Z + .1], -1)).sum(-1).mean()); D_ = .055 * lipp; dunkel = np.zeros_like(D_); v = np.clip((th - tm) / (math.pi - tm), 0, 1)
    mt = np.exp(-(d_ / .022) ** 2) * (1 - sm(2.12, 2.36, S)) * sm(.0, .06, S); D_ -= .055 * mt; dunkel = np.maximum(dunkel, mt * .95)                                             # Maulspalte
    N = 13; ph = v * N; Rk = np.random.default_rng(9); end = 5.35 + .35 * Rk.normal(size=N + 2) - .5 * np.abs(np.linspace(0, 1, N + 2) - .6); anf = .30 + .10 * Rk.random(N + 2); r_ = np.clip(np.round(ph).astype(int), 0, N + 1)                  # Kehlfurchen
    g = np.exp(-(np.abs(ph - np.round(ph)) / .17) ** 2) * (r_ >= 1) * sm(0, .35, S - anf[r_]) * (1 - sm(-.9, 0, S - end[r_])); g = np.where(ob, 0, g); D_ += -.040 * g + .008 * np.where(ob | (ph < .6), 0, np.cos(ph * 2 * math.pi) * -.5) * sm(.2, .8, S) * (1 - sm(4.2, 5.4, S)); dunkel = np.maximum(dunkel, .72 * g)
    Pm = np.stack([X, Y, Z], -1); umf = d_ * np.where(ob, 1, -1); hk = np.zeros_like(D_); HP = []
    for s0, l, r, h in HOECKER:
        i0 = np.argmin(np.abs(s - s0)); i1 = slice(max(0, i0 - 60), i0 + 60)
        for q in ((1,) if l is None else (1, -1)):
            J = np.arange(n)[seite == q]; j0 = 0 if l is None else J[np.argmin(np.abs(umf[i0, J] - l))]; di = np.linalg.norm(Pm[i1] - Pm[i0, j0], axis=-1); bu = np.exp(-(di / r) ** 2.6) * h; D_[i1] += bu; hk[i1] = np.maximum(hk[i1], bu / h); HP.append((i0, j0, r))
    D_ += .060 * np.exp(-((S - 1.93) / .17) ** 2 - (X / .24) ** 2) * (Z > 0); sl = np.exp(-((np.abs(X) - .055 - .10 * np.clip(S - 2.06, 0, .3)) / .026) ** 2) * sm(2.00, 2.06, S) * (1 - sm(2.24, 2.32, S)) * (Z > 0); D_ -= .05 * sl; dunkel = np.maximum(dunkel, sl)          # Blasloch
    i0 = np.argmin(np.abs(s - AUGE[0])); augen = []
    for q in (1, -1):
        J = np.arange(n)[seite == q]; j0 = J[np.argmin(np.abs(umf[i0, J] - AUGE[1]))]; di = Pm - Pm[i0, j0]; r = np.sqrt((di[..., 1] / 1.5) ** 2 + di[..., 2] ** 2 + (di[..., 0] / 1.2) ** 2)
        D_ += .014 * np.exp(-((r - .070) / .026) ** 2) - .012 * np.exp(-(r / .036) ** 2) - .006 * np.exp(-((r - .135) / .020) ** 2) + .045 * np.exp(-(r / .24) ** 2); dunkel = np.maximum(dunkel, .8 * np.exp(-((r - .040) / .018) ** 2)); dunkel = np.maximum(dunkel, .28 * np.exp(-((r - .135) / .018) ** 2)); augen.append((i0, j0))
    D_ += .010 * np.sin(S * 7.1 + 1.3 * np.sin(th * 2.)) * np.exp(-((S - 2.75) / .28) ** 2) + .006 * np.sin(S * 15. + 2.2 * np.sin(th * 1.5)) * sm(6.9, 7.6, S) * (1 - sm(9, 9.6, S)); q = rausch1(nu, 3, 9)[:, None] * rausch1(n, 5, 9)[None] + rausch1(nu, 6, 16)[:, None] * rausch1(n, 8, 14)[None]; D_ += .014 * q * sm(.2, 1., S)   # Hautfalten, Unruhe
    D_ += .10 * np.exp(-((S - 3.42) / .50) ** 2 - ((Z + .46) / .30) ** 2)                                                                 # Schulter am Flossenansatz
    Lp = L + nn_ * D_[..., None]; P = A(Lp[..., 0], Lp[..., 1], Lp[..., 2]); weiss = np.where(ob, 0, sm(.10, .55, v)) * (1 - sm(4.4, 6.0, S + 1.2 * (1 - v)))
    return P, dict(weiss=weiss, dunkel=np.clip(dunkel, 0, 1), hoeck=hk, s=S, v=v, th=th, umf=umf, L=Lp, n=nn_, augen=augen, H=H, A=A, HP=HP)
def ringe(nu, n):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(n), indexing='ij'); k = (j + 1) % n; return np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4)
def flosse(A, seite=1, n=90, m=32, dz=0.):
    """Brustflosse, rund ein Drittel der Körperlänge, Knoten an der Vorderkante"""
    t = np.linspace(0, 1, n); W_ = np.array([(.55, 3.30, -.54), (1.12, 3.40, -.46), (1.74, 3.72, -.385), (2.34, 4.24, -.40), (2.82, 4.86, -.45), (3.10, 5.54, -.52), (3.18, 5.95, -.56)]); q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(W_, axis=0), axis=1))]); C = CS(q / q[-1], W_)(t); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]
    up = np.array([-.10, .10, 1.]); up /= np.linalg.norm(up); V = np.cross(T_, up); V /= np.linalg.norm(V, axis=1)[:, None]; U = np.cross(V, T_); V *= np.sign((V @ np.array([.3, -1, 0])).mean())
    ch = PC([0, .12, .28, .50, .72, .88, .96, 1.], [1.45, .95, .83, .71, .55, .40, .24, .03])(t); di = PC([0, .15, .4, .8, .96, 1], [.62, .29, .165, .095, .05, .012])(t); kn = np.zeros(n)
    for c, r, h in ((.19, .020, .05), (.29, .022, .075), (.385, .020, .055), (.475, .020, .060), (.56, .017, .050), (.645, .017, .055), (.72, .015, .045), (.79, .014, .045), (.855, .012, .035), (.91, .011, .03)): kn += h * np.exp(-((t - c) / r) ** 2)
    hk = .025 * np.sin(t * 38) * sm(.3, .5, t); a = np.arange(m) / m * TAU; x = .5 + .5 * np.cos(a); y = np.sin(a) * (.55 + .75 * x); P = np.zeros((n, m, 3))
    for k in range(n): l = (x - .55) * ch[k] + kn[k] * sm(.45, 1., x) + hk[k] * sm(.5, .0, x); P[k] = C[k] + l[:, None] * V[k] + (y * di[k] * .5 * (1 + .9 * kn[k] / .07 * sm(.6, 1, x)))[:, None] * U[k]
    P[..., 0] *= seite; P[..., 2] += dz * t[:, None] ** 1.5; w = np.clip(sm(.10, .26, t)[:, None] * (1 - .50 * sm(.86, 1., x)[None] * (.6 + .4 * np.sin(t * 60))[:, None]), 0, 1); return A(P[..., 0], P[..., 1], P[..., 2]), w, C
def fluke(A, n=121, m=26):
    """Schwanzflosse, Spannweite 3,5 m, geschwungene, leicht gezackte Hinterkante mit Kerbe"""
    q = np.linspace(-1, 1, n); a = np.abs(q); vor = PC([0, .12, .3, .55, .8, .93, 1.], [9.30, 9.34, 9.52, 9.86, 10.27, 10.56, 10.84])(a); hin = PC([0, .05, .16, .32, .52, .72, .88, 1.], [10.24, 10.42, 10.66, 10.76, 10.72, 10.66, 10.71, 10.86])(a); rn = rausch1(n, 12, 1.3) + .6 * rausch1(n, 13, .7); hin = hin + .035 * rn * sm(.04, .15, a) * (1 - sm(.9, 1, a));
    X = q * 1.80; dick = (.20 * (1 - a) ** 1.25 + .035 + .06 * np.exp(-(a / .10) ** 2)) * (1 - .85 * sm(.93, 1, a)); b = np.arange(m) / m * TAU; x = .5 - .5 * np.cos(b); y = np.sin(b) * (1.35 * (1 - x) ** .6 + .12); P = np.zeros((n, m, 3))
    P[..., 0] = X[:, None]; P[..., 1] = vor[:, None] + (hin - vor)[:, None] * x[None]; P[..., 2] = dick[:, None] * .5 * y[None] + (-.05 - .19 * a ** 2)[:, None] + .10 * (a[:, None] ** 1.5) * x[None]; return A(P[..., 0], P[..., 1], P[..., 2]), a[:, None] + 0 * P[..., 0], x[None] + 0 * P[..., 0]
def tuch(m, P, s0, s1, a0, a1, seed, nx=46, ny=60, aus=.026):
    """nasses Tuch, das dem Rücken folgt: s0…s1 längs, a0…a1 Winkel (0 = oben, + zur Kamera)"""
    R = np.random.default_rng(seed); gs, ga = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing='ij'); rx = lambda n, sg: gaussian_filter1d(R.normal(size=n), sg)
    S = s0 + (s1 - s0) * gs + (.16 * rx(ny, 9) / .2)[None] * .35 * (2 * gs - 1); T_ = a0 + (a1 - a0) * ga + (rx(nx, 8) / .2)[:, None] * .05 * (2 * ga - 1); s = m['s'][:, 0]; H = m['H']; I = np.interp(S, s, np.arange(len(s))); th = m['th'][:, :H]; Li, Ni = m['L'], m['n']; n = Li.shape[1]; J = np.zeros_like(I)
    for k in range(nx):
        for q in (1, -1): w = (T_[k] >= 0) if q > 0 else (T_[k] < 0); j = np.interp(np.abs(T_[k][w]), th[int(I[k].mean())], np.arange(H)); J[k][w] = j if q > 0 else (n - j) % n
    i0 = np.clip(I.astype(int), 0, len(s) - 2); fi = (I - i0)[..., None]; j0 = np.floor(J).astype(int); fj = (J - j0)[..., None]; g = lambda A_: (A_[i0, j0 % n] * (1 - fj) + A_[i0, (j0 + 1) % n] * fj) * (1 - fi) + (A_[i0 + 1, j0 % n] * (1 - fj) + A_[i0 + 1, (j0 + 1) % n] * fj) * fi
    p, nr = g(Li), g(Ni); fa = .5 + .5 * np.sin(ga * 34 + 5 * np.sin(gs * 5 + seed) + 3 * gs); fb = .5 + .5 * np.sin(gs * 26 + 4 * np.sin(ga * 4 + seed)); h = aus + .020 * fa ** 3 * (.4 + .6 * sm(.1, .6, np.abs(2 * ga - 1))) + .013 * fb ** 4
    oben, unten = p + nr * h[..., None], p + nr * (h - .016)[..., None]; k = lambda Q: m['A'](Q[..., 0], Q[..., 1], Q[..., 2]).reshape(-1, 3); N = nx * ny; ix = np.arange(N).reshape(nx, ny); fl = lambda a, b, c, d: np.stack([a.ravel(), b.ravel(), c.ravel(), d.ravel()], 1); F = fl(ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]); rd = np.concatenate([ix[0, :], ix[1:, -1], ix[-1, -2::-1], ix[-2:0:-1, 0]]); rn = np.roll(rd, -1)
    return np.concatenate([k(oben), k(unten)]), np.concatenate([F, F[:, ::-1] + N, np.stack([rd, rn, rn + N, rd + N], 1)])
def pocken(m, P, nr=150):
    """Seepocken: kleine Kegelstümpfe auf Höckern, Kinn und Flossenkante"""
    R = np.random.default_rng(21); V, F, b = [], [], 0; HP = m['HP']; Q = []
    for _ in range(nr):
        i, j, r = HP[int(R.random() ** 1.0 * len(HP))]; i2 = int(np.clip(i + R.normal() * 4, 1, P.shape[0] - 2)); j2 = int(j + R.normal() * 3) % P.shape[1]; Q.append((i2, j2))
    return Q
def wal_punkte(heb=0., atem=0., fl=0.):
    """alle Teile des Wals: Liste (Punkte, Flächen, Merkmale weiss/dunkel/hoeck, Material)"""
    P, m = koerper(heb=heb, atem=atem); nu, n = P.shape[:2]; T_ = []; f3 = lambda a, b, c: np.stack([np.broadcast_to(np.asarray(q, float), a.shape).ravel() for q in (a, b, c)], 1); T_.append((P.reshape(-1, 3), ringe(nu, n), f3(m['weiss'], m['dunkel'], m['hoeck']), 0))
    for s in (1, -1): Q, w, _ = flosse(m['A'], s, dz=fl if s > 0 else 0.); T_.append((Q.reshape(-1, 3), ringe(*Q.shape[:2]), f3(w * 1.6, 0 * w, 0 * w), 0))
    Q, a, x = fluke(m['A']); T_.append((Q.reshape(-1, 3), ringe(*Q.shape[:2]), f3(.25 * sm(.6, 1, x) * sm(.1, .5, a), 0 * a, 0 * a), 0))
    u = np.linspace(.001, math.pi - .001, 12); w = np.arange(20) / 20 * TAU; ku = np.stack([np.sin(u)[:, None] * np.cos(w), np.sin(u)[:, None] * np.sin(w), np.cos(u)[:, None] + 0 * w], -1)
    for a in m['augen']: T_.append(((P[a] + ku * .0043).reshape(-1, 3), ringe(12, 20), np.zeros((240, 3)), 1))
    for k, a in enumerate(((3.30, 4.05, -.75, 1.0, 3), (4.62, 5.08, -.85, .66, 8))): V, F = tuch(m, P, *a); T_.append((V, F, np.zeros((len(V), 3)), 2 + k))
    al = np.arange(7) / 7 * TAU; NN = normalen(P); NN *= np.sign((NN * (P - P.mean(1, keepdims=True))).sum(-1).mean()); V, F = [], []; R = np.random.default_rng(5)
    for k, (i, j) in enumerate(pocken(m, P)):
        c, z = P[i, j], NN[i, j]; r = (.0011 + .0013 * R.random() ** 2); x = np.cross(z, (0, 0, 1.) if abs(z[2]) < .9 else (1., 0, 0)); x /= np.linalg.norm(x); y = np.cross(z, x); b = k * 21
        for q, h in ((1.25, -.0006), (.72, r * .9), (.36, r * .55)): V.append(c + z * h + r * q * (np.cos(al)[:, None] * x + np.sin(al)[:, None] * y))
        F += [(b + 7 * l + o, b + 7 * l + (o + 1) % 7, b + 7 * l + 7 + (o + 1) % 7, b + 7 * l + 7 + o) for l in (0, 1) for o in range(7)]
    T_.append((np.concatenate(V), np.array(F), np.zeros((len(V) * 7, 3)), 4)); return T_, m, P

# ==================== Netze und Stoffe ====================
def netz_np(name, V, F, mats, mi=None, smooth=True, attr=None):
    """Netz aus numpy-Feldern (alle Flächen Vierecke); attr = {name: (n, 3)-Feld}"""
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * F.shape[1]); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(F), smooth))
    for k, a in (attr or {}).items(): c = me.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); c.data.foreach_set('vector', np.asarray(a, np.float32).ravel())
    me.update(calc_edges=True); return me
def aussen(V, F):
    """Flächen eines geschlossenen Körpers nach außen drehen (Vorzeichen des Rauminhalts)"""
    a, b, c, d = (V[F[:, k]] for k in range(4)); v = (np.cross(a, b) * c).sum(1) + (np.cross(a, c) * d).sum(1); return F if v.sum() > 0 else F[:, ::-1]
def attr_(nt, n, teil=None):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = n
    if teil is None: return a.outputs['Vector']
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(a.outputs['Vector'], s.inputs[0]); return s.outputs[teil]
def rech(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def objz(nt, k=2):
    tc = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], s.inputs[0]); return s.outputs[k]
def rausch4(nt, vec, sc, det, W_, rau=.55, verz=0.):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rau; n.inputs['Distortion'].default_value = verz; nt.links.new(vec, n.inputs['Vector']); W_.append(n.inputs['W']); return n.outputs[0]

def haut_mat():
    """nasse Walhaut: dunkelgrau, helle Kehle und Flossen, Narben, dunkler Saum am Wasser"""
    m = bpy.data.materials.new('m03_haut'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); w, d, h = (attr_(nt, 'haut', k) for k in range(3))
    k = _misch(nt, _rau(nt, o, 9, 5, .32, .70), '#14191e', '#333c44'); k = _misch(nt, _rau(nt, o, 34, 4, .56, .74, 0, .5), k, '#4d5861')
    na = rech(nt, 'MAXIMUM', _rau(nt, _map(nt, (150, 26, 26), rot=(0, .35, .5)), 1., 2, .69, .72), _rau(nt, _map(nt, (30, 26, 170), rot=(.5, .2, .9)), 1., 2, .70, .73)); k = _misch(nt, rech(nt, 'MULTIPLY', na, .38), k, '#8f9a9f')     # feine Kratzer
    fl = nt.nodes.new('ShaderNodeTexVoronoi'); fl.inputs['Scale'].default_value = 58; L.new(o, fl.inputs['Vector']); pt = rech(nt, 'MULTIPLY', _bereich(nt, fl.outputs['Distance'], .20, .12), _rau(nt, o, 11, 3, .50, .66)); k = _misch(nt, rech(nt, 'MULTIPLY', pt, .42), k, '#a9b0b0')                                          # helle Punkte (alte Seepocken)
    wm = _bereich(nt, rech(nt, 'ADD', w, rech(nt, 'MULTIPLY_ADD', _rau(nt, o, 14, 6, .25, .75), .9, -.45)), .38, .62); k = _misch(nt, rech(nt, 'MULTIPLY', wm, .93), k, _misch(nt, _rau(nt, o, 26, 5, .3, .7), '#cfd0ca', '#a7aaa7')); k = _misch(nt, rech(nt, 'MULTIPLY', h, .30), k, '#6d757a')
    k = _misch(nt, rech(nt, 'MULTIPLY', d, .92), k, '#0a0b0d'); z = objz(nt); k = _mal(nt, k, _bereich(nt, z, ZW + .012, ZW + .001, 1., .62)); L.new(k, b.inputs['Base Color'])
    L.new(_rau(nt, o, 24, 5, .3, .7, .20, .44), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .55; b.inputs['Coat Weight'].default_value = .20; b.inputs['Coat Roughness'].default_value = .12
    L.new(_bump(nt, _rau(nt, o, 260, 3, .3, .7), .10, .0010, _bump(nt, _rau(nt, _map(nt, (40, 40, 90)), 1., 5, .3, .7), .30, .0022)), b.inputs['Normal']); return m
def tuch_mat(name, c):
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); L.new(_mal(nt, _misch(nt, _rau(nt, o, 30, 4, .3, .7), c, (*[min(1., 1.25 * v) for v in srgb(c)[:3]], 1.)), _rau(nt, o, 55, 4, .3, .75, .74, 1.)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; b.inputs['Coat Weight'].default_value = .15; b.inputs['Coat Roughness'].default_value = .25; b.inputs['Sheen Weight'].default_value = .15
    L.new(_bump(nt, _rau(nt, o, 420, 2, .3, .7), .15, .0008), b.inputs['Normal']); return m
def sand_mat(W_):
    """Sand: trocken hell, am Wasserrand dunkel und nass, unter Wasser grünlich mit wandernden Lichtnetzen"""
    m = bpy.data.materials.new('m03_sand'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); z = rech(nt, 'ADD', objz(nt), rech(nt, 'MULTIPLY_ADD', _rau(nt, o, 16, 4, .3, .7), .008, -.004))
    k = _misch(nt, _rau(nt, o, 12, 6, .3, .7), '#d9c49c', '#bfa77f'); k = _mal(nt, k, _rau(nt, o, 420, 2, .3, .7, .82, 1.14)); na = _bereich(nt, z, ZW + .016, ZW + .004); k = _misch(nt, rech(nt, 'MULTIPLY', na, .8), k, _mal(nt, k, _rau(nt, o, 9, 3, .3, .7, .42, .52)))
    t = _bereich(nt, objz(nt), ZW - .004, ZW - .10); n1 = rausch4(nt, _map(nt, (1, 1, .2)), 24, 1.5, W_, .4, .9); n2 = rausch4(nt, _map(nt, (1, 1, .2), (3, 1, 0)), 37, 1.5, W_, .4, .9); r = lambda n: rech(nt, 'POWER', rech(nt, 'SUBTRACT', 1., rech(nt, 'ABSOLUTE', rech(nt, 'MULTIPLY_ADD', n, 5., -2.5))), 5.)
    kn = rech(nt, 'MAXIMUM', rech(nt, 'MAXIMUM', r(n1), 0.), rech(nt, 'MULTIPLY', rech(nt, 'MAXIMUM', r(n2), 0.), .7)); k = _mal(nt, k, rech(nt, 'MULTIPLY_ADD', rech(nt, 'MULTIPLY', kn, _bereich(nt, objz(nt), ZW - .003, ZW - .03)), 1.5, 1.)); k = _misch(nt, rech(nt, 'MULTIPLY', t, .46), _mal(nt, k, _bereich(nt, t, 0, 1, 1.25, 1.15)), '#62897f'); L.new(k, b.inputs['Base Color'])
    L.new(_bereich(nt, na, 0, 1, .92, .30), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .35; L.new(_bump(nt, _rau(nt, o, 520, 2, .3, .7), .35, .0012, _bump(nt, _rau(nt, o, 70, 4, .3, .7), .25, .003)), b.inputs['Normal']); return m
def schnitt_mat():
    """glatter Schnitt durch den Meeresboden: Lagen von Sand, Schlick und Muschelschill"""
    m = bpy.data.materials.new('m03_schnitt'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); z = rech(nt, 'ADD', objz(nt), rech(nt, 'MULTIPLY', _rau(nt, _map(nt, (5, 5, 1)), 1., 4, .2, .8), .022)); c = nt.nodes.new('ShaderNodeValToRGB'); e = c.color_ramp.elements; S_ = [(0, '#3f372c'), (.16, '#5a4c38'), (.22, '#8b7756'), (.44, '#9d8660'), (.47, '#6d5c44'), (.53, '#a89069'), (.8, '#b8a078'), (1, '#c6b08a')]
    while len(e) < len(S_): e.new(.5)
    for i, (p, f) in enumerate(S_): e[i].position = p; e[i].color = srgb(f)
    L.new(rech(nt, 'DIVIDE', z, .13), c.inputs[0]); k = _mal(nt, c.outputs[0], _rau(nt, o, 300, 3, .3, .7, .80, 1.15)); v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 95; L.new(_map(nt, (1, 1, 1.6)), v.inputs['Vector']); k = _misch(nt, rech(nt, 'MULTIPLY', _bereich(nt, v.outputs['Distance'], .22, .16), _rau(nt, o, 13, 3, .52, .60)), k, '#ddd2bb'); L.new(k, b.inputs['Base Color'])
    L.new(k, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .30; b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2; L.new(_bump(nt, _rau(nt, o, 380, 3, .3, .7), .5, .0015), b.inputs['Normal']); return m
def wasser_mat(name, W_, ton, grund=0., gischt=False, welle=.34, trueb='#7f9c97'):
    """klares Wasser ohne Brechung: durchsichtig, spiegelt nach Blickwinkel, trübt mit der Tiefe (Attribut 'tiefe': Tiefe, Saum, –)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = srgb(ton); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .045; fr = N.new('ShaderNodeFresnel'); ge = N.new('ShaderNodeNewGeometry'); L.new(rech(nt, 'MULTIPLY_ADD', ge.outputs['Backfacing'], 1 / 1.33 - 1.33, 1.33), fr.inputs[0]); fac = fr.outputs[0]
    if welle:
        v = _map(nt, (1., 1.9, 1.)); a = rausch4(nt, v, 11, 3, W_); c = rausch4(nt, v, 46, 3, W_); h = rech(nt, 'MULTIPLY_ADD', c, .24, a); bp = _bump(nt, h, welle, .02); L.new(bp, g.inputs['Normal']); L.new(bp, fr.inputs['Normal'])
    mx = N.new('ShaderNodeMixShader'); df = N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = srgb(trueb); m0 = N.new('ShaderNodeMixShader'); L.new(t.outputs[0], m0.inputs[1]); L.new(df.outputs[0], m0.inputs[2])
    if gischt: L.new(rech(nt, 'MULTIPLY', _bereich(nt, attr_(nt, 'tiefe', 0), .01, .12), .17), m0.inputs[0])
    else: m0.inputs[0].default_value = grund
    L.new(fac, mx.inputs[0]); L.new(m0.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); aus = mx.outputs[0]
    if gischt:
        s = attr_(nt, 'tiefe', 1); q = rech(nt, 'MULTIPLY', _bereich(nt, rech(nt, 'ADD', s, rech(nt, 'MULTIPLY_ADD', rausch4(nt, _map(nt, (1, 1, 1)), 95, 4, W_, .65), 1.3, -.75)),   .42, .85), .50); d2 = N.new('ShaderNodeBsdfDiffuse'); d2.inputs[0].default_value = srgb('#eef3f2'); m2 = N.new('ShaderNodeMixShader'); L.new(q, m2.inputs[0]); L.new(aus, m2.inputs[1]); L.new(d2.outputs[0], m2.inputs[2]); aus = m2.outputs[0]
    L.new(aus, o.inputs[0]); return m
def himmel_mat(W_, horizont=.262, glut=.72):
    """Vorfrühlingshimmel über der Wismarbucht: ferne See, dunstiger Küstenstreifen, helle Wolkenbänke, alles in einem Stoff"""
    m = bpy.data.materials.new('m03_himmel'); nt, b = nodes(m); L = nt.links; z = objz(nt); fern = rech(nt, 'ADD', objz(nt, 1), 1.55); px, pz = rech(nt, 'DIVIDE', objz(nt, 0), fern), rech(nt, 'DIVIDE', rech(nt, 'SUBTRACT', z, horizont), fern)
    def pm(sx, sz, lx=0., lz=0.):
        q = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'MULTIPLY_ADD', px, sx, lx), q.inputs[0]); L.new(rech(nt, 'MULTIPLY_ADD', pz, sz, lz), q.inputs[1]); return q.outputs[0]                   # Wolken perspektivisch von einem Punkt vor dem Fach aus: so verschwinden die Ecken
    c = nt.nodes.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'EASE'; e = c.color_ramp.elements; S_ = [(0, '#efe3d0'), (.09, '#dcdcd6'), (.30, '#aebfcb'), (.62, '#7f9ab2'), (1, '#5b7896')]
    while len(e) < len(S_): e.new(.5)
    for i, (p, f) in enumerate(S_): e[i].position = p; e[i].color = srgb(f)
    L.new(_bereich_lin(nt, pz, 0., .40), c.inputs[0]); k = c.outputs[0]; n1 = rausch4(nt, pm(4.4, 17., .2, .1), 1.5, 7, W_, .56, .5); w1 = rech(nt, 'MULTIPLY', _bereich(nt, n1, .46, .70), rech(nt, 'MULTIPLY', _bereich(nt, pz, .01, .12), _bereich(nt, objz(nt, 1), .25, .95))); k = _misch(nt, rech(nt, 'MULTIPLY', w1, .80), k, '#ece8e0'); n2 = _rau(nt, pm(4.4, 17., 3.2, .42), 1.9, 7, .48, .74); k = _misch(nt, rech(nt, 'MULTIPLY', n2, rech(nt, 'MULTIPLY', _bereich(nt, pz, .10, .26), rech(nt, 'MULTIPLY', _bereich(nt, objz(nt, 1), .25, .95), .55))), k, '#8296ab')
    lx = rech(nt, 'MULTIPLY', px, 2.75); sonne = rech(nt, 'EXPONENT', rech(nt, 'MULTIPLY', rech(nt, 'ADD', rech(nt, 'POWER', rech(nt, 'DIVIDE', rech(nt, 'ADD', lx, .20), .34), 2.), rech(nt, 'POWER', rech(nt, 'DIVIDE', rech(nt, 'SUBTRACT', z, .62), .30), 2.)), -1.)); k = _misch(nt, rech(nt, 'MULTIPLY', sonne, .55), k, '#fff4e0')
    kh = rech(nt, 'ADD', horizont, rech(nt, 'MULTIPLY', _rau(nt, _map(nt, (9, 9, 0)), 1., 6, .30, .75), .017)); land = _bereich(nt, rech(nt, 'SUBTRACT', z, kh), .0012, -.0008); k = _misch(nt, rech(nt, 'MULTIPLY', land, .80), k, _misch(nt, _rau(nt, _map(nt, (60, 60, 90)), 1., 3, .3, .7), '#7d8c93', '#64747a'))
    see = _misch(nt, _bereich(nt, z, ZW, horizont), '#8ba3a9', '#bccacd'); see = _mal(nt, see, _rau(nt, _map(nt, (14, 14, 190)), 1., 3, .3, .7, .90, 1.10)); k = _misch(nt, _bereich(nt, z, horizont + .0008, horizont - .0008), k, see); dk = nt.nodes.new('ShaderNodeValue'); dk.outputs[0].default_value = .22; L.new(_mal(nt, k, dk.outputs[0]), b.inputs['Base Color']); L.new(k, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = 0.; return m
def _bereich_lin(nt, v, a, b): r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, b; nt.links.new(v, r.inputs[0]); return r.outputs[0]

# ==================== Boden, Wasser, Schilf ====================
def _wellig(x, y, seed=0.):
    return np.sin(x * 13.1 + 2.1 * np.sin(y * 9.3 + seed)) * .5 + np.sin(y * 17.7 + 1.7 * np.sin(x * 11.2 + 2 * seed)) * .5
def sandhoehe(x, y, baum=None):
    """Höhe des Sandbodens: vorn tiefer, um den Wal flach, hinten links und rechts trockene Bankrücken, dahinter die Fahrrinne"""
    h = .047 + .053 * sm(.03, .40, y) - .075 * sm(.86, 1.06, y) + .092 * np.exp(-((x + .53) / .17) ** 2 - ((y - .74) / .20) ** 2) + .092 * np.exp(-((x - .56) / .13) ** 2 - ((y - .45) / .17) ** 2) + .0045 * _wellig(x, y) + .010 * np.exp(-((x - .30) / .16) ** 2 - ((y - .10) / .12) ** 2)
    a = .0021 * (1 - sm(ZW - .004, ZW + .012, h)) + .0007; ph = (y * 1. + .22 * x) * TAU / .0275 + 2.6 * np.sin(x * 11 + 1.2 * np.sin(y * 13)) + 1.5 * np.sin(x * 23 + y * 7.); h = h + a * (np.abs(np.sin(ph * .5)) ** .8 * -2 + 1) * (.55 + .45 * np.sin(x * 7 + y * 9))   # Rippeln
    if baum is not None: d = baum.query(np.stack([x.ravel(), y.ravel()], 1))[0].reshape(x.shape); h = h + .012 * np.exp(-((d - .030) / .020) ** 2) - .004 * np.exp(-(d / .012) ** 2)            # aufgeschobener Sand am Wal
    return h
def schilf_netz(seed, m_halm, m_blatt, m_rispe, n=42):
    """Schilfbüschel vom Vorjahr: strohgelbe Halme mit Blättern und Rispen; Höhe rund 0,2 Einheiten"""
    R = np.random.default_rng(seed); g = Netz(f'm03_schilf{seed}')
    for i in range(n):
        a, r = R.random() * TAU, .050 * R.random() ** .6; x, y = r * math.cos(a), r * math.sin(a); h = .13 + .085 * R.random(); nx, ny = .035 * R.normal() + .02, .02 * R.normal(); P = [(x + nx * u ** 2, y + ny * u ** 2, h * u) for u in (0, .35, .7, 1.)]; g.zug(P, [.0011, .0010, .0008, .0005], m_halm, 4, kappe=False)
        for k in range(3):
            u = .30 + .55 * R.random(); p = np.array([x + nx * u ** 2, y + ny * u ** 2, h * u]); d = R.random() * TAU; l = .030 + .025 * R.random(); dx, dy = math.cos(d), math.sin(d); w = .0014; q = np.array([-dy, dx, 0]) * w; e1 = p + np.array([dx * l * .5, dy * l * .5, l * .55]); e2 = p + np.array([dx * l, dy * l, l * (.45 - .5 * R.random())]); g.add([p - q, p + q, e1 + q, e1 - q, e2], [(0, 1, 2, 3), (3, 2, 4)], m_blatt)
        if R.random() < .7:
            t = np.array(P[-1]); d = np.array([.012 + .010 * R.random(), .006 * R.normal(), 0]); C = [t + d * u ** 1.6 + np.array([0, 0, .030 * (u - .45 * u * u)]) for u in np.linspace(0, 1, 5)]; g.zug([tuple(c) for c in C], [.0008, .0030, .0038, .0026, .0006], m_rispe, 5)
    return g.netz()

# ==================== Helfer ====================
def helfer(wer, lage, anzug, jacke, muetze, bug=0., name='m03_helfer'):
    """gesichtslose Figur im Watanzug (Eckfarben nach Körperhöhe), Oberkörper um bug (rad) vorgebeugt; gibt (Netz-Punkte-Funktion, Flächen, Farben) zurück"""
    F, c, _, _ = fg._daten(wer); st = fg.punkte(wer, 'steht'); w7 = fg.punkte(wer, 'w7'); x, y, z = st.T; arm = (np.linalg.norm(w7 - st, axis=1) > .16) & (np.abs(x) > .13) & (z < 1.50); arm |= (np.abs(x) > .215) & (z > .70) & (z < 1.45); hand = arm & (z < .84); kopf = z > 1.50; C = np.array(c, float); hell = c.sum(1); haar = kopf & ((y > .035) | (z > 1.68)) & (hell < np.percentile(hell[kopf], 62)); an, ja, mu = (np.array(srgb(k)[:3]) for k in (anzug, jacke, muetze))
    latz = ~arm & ~kopf & (z < 1.27); C[~kopf & ~hand] = ja; C[latz] = an; C[~arm & ~kopf & (np.abs(np.abs(x) - .085) < .022) & (z >= 1.27)] = an; C[latz & (np.abs(z - 1.255) < .012)] = an * .5; C[~arm & (np.abs(z - .98) < .016)] = an * .35; C[~arm & (z < .11)] = an * .45; C[z > 1.655] = mu; C[haar] = mu; C[hand] = np.array(srgb('#d8a33a')[:3]) * .8                                    # Latzhose bis zur Brust, Träger, Gurt, Stiefel, Mütze, Gummihandschuhe
    def P(l, b=bug):
        p = fg.punkte(wer, l).copy(); q = np.where(arm | kopf, 1., sm(.84, 1.18, z)) * b; dy, dz = p[:, 1] - .02, p[:, 2] - .93; o = np.where(q > 0, 1., 0.); p[:, 1] = np.where(o > 0, .02 + dy * np.cos(q) - dz * np.sin(q), p[:, 1]); p[:, 2] = np.where(o > 0, .93 + dy * np.sin(q) + dz * np.cos(q), p[:, 2]); return p
    haende = [np.nonzero(hand & (x * q > 0) & (z < .76))[0] for q in (-1, 1)]; return P, F, C, haende
def figur_ob(name, V, F, C):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
    def f(nt, b): a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; b.inputs['Coat Weight'].default_value = .12; b.inputs['Coat Roughness'].default_value = .3
    me.materials.append(G_('m03_figur', f)); me.update(); return link(bpy.data.objects.new(name, me))
def eimer_netz(m, mb, mw, voll=True):
    g = Netz('m03_eimer'); g.dreh([(.0, .0), (.105, .0), (.112, .006), (.145, .262), (.152, .262), (.152, .278), (.143, .278), (.108, .02), (.0, .02)], (0, 0, 0), m, 28); g.ring(.147, (0, 0, .215), m, .005, 28, 5, (0, 0, 1)); g.zug([(.150 * math.cos(a), 0, .262 + .165 * math.sin(a)) for a in np.linspace(0, math.pi, 15)], .0045, mb, 6); g.zyl((-.045, 0, .427), (.045, 0, .427), .012, mw, 8)
    if voll: g.dreh([(.0, .215), (.134, .215)], (0, 0, 0), M('m03_eimerwasser', '#5f7f86', .06), 28)
    return g.netz()

# ==================== Schwimmbagger (Maße in m) ====================
def bagger():
    """Schwimmbagger: dunkler Ponton mit Stelzen, Reling und Steuerhaus, darauf ein gelber Hydraulikbagger. Gibt (Leerobjekt, Oberwagen) zurück"""
    ge = M('m03_gelb', '#d9a21f', .45, noise=.15, nscale=2.); sw = M('m03_ponton', '#33393d', .6, noise=.2, nscale=1.5); ro = M('m03_rost', '#7a4a30', .85); we = M('m03_weiss', '#d5d8d6', .5); gl = M('m03_fenster', '#1b2830', .08, coat=1.); gr = M('m03_stahl', '#868d90', .45, metal=.6); dk = M('m03_dunkel', '#1c1f21', .6); e = empty('m03_bagger')
    g = Netz('m03_ponton'); g.box((15, 6.4, 1.3), (0, 0, .25), sw, .12); g.box((15.05, 6.45, .16), (0, 0, .30), ro, .04); g.box((14.8, 6.2, .06), (0, 0, .93), M('m03_deck', '#6b6257', .85), 0)
    for x in np.linspace(-6.4, 6.4, 7): g.zyl((x, -3.24, .55), (x, -3.24, .02), .28, dk, 12)                                              # Reifenfender
    for y in (-3.05, 3.05):
        for x in np.linspace(-7.3, -1.5, 5) if y < 0 else np.linspace(-7.3, 7.3, 11): g.zyl((x, y, .96), (x, y, 2.05), .035, we, 6)
        for z in (1.5, 2.05): g.zyl((-7.3, y, z), ((-1.5 if y < 0 else 7.3), y, z), .030, we, 6)
    for x, y in ((-6.2, 2.2), (6.4, 2.2)): g.box((.9, .9, 1.4), (x, y, 1.6), sw, .05); g.zyl((x, y, -2.), (x, y, 9.5), .28, ro, 12); g.zyl((x, y, 9.5), (x, y, 9.8), .34, dk, 12)
    g.box((3.2, 2.6, 2.4), (-4.6, .8, 2.15), we, .08); g.box((3.5, 2.9, .14), (-4.6, .8, 3.42), dk, .03)
    for x in (-5.6, -4.6, -3.6): g.box((.72, .05, .8), (x, -.52, 2.55), gl, .01)
    g.zyl((-4.2, 1.2, 3.4), (-4.2, 1.2, 6.2), .05, we, 6); g.zyl((-4.9, 1.2, 5.2), (-3.5, 1.2, 5.2), .03, we, 6); g.zyl((3.6, 2.4, .96), (3.6, 2.4, 1.9), .5, M('m03_tank', '#4f6b78', .5), 16)
    for y in (-1.15, 1.15): g.prisma([(-.2, .96), (4.0, .96), (4.35, 1.35), (4.0, 1.75), (-.2, 1.75), (-.55, 1.35)], y - .3, y + .3, dk)
    parent(g.fertig(), e); o = empty('m03_oberwagen', (1.9, 0, 1.8)); parent(o, e); u = Netz('m03_ober'); u.zyl((0, 0, -.05), (0, 0, .22), .95, dk, 24); u.box((3.6, 2.6, 1.05), (.75, 0, .78), ge, .14); u.box((1.0, 2.5, 1.2), (2.3, 0, .88), ge, .22); u.box((1.5, .95, 1.55), (-.55, -.80, 1.95), ge, .10); u.box((1.52, .80, .95), (-.57, -.82, 2.12), gl, .06); u.box((1.0, .97, .95), (-.62, -.80, 2.12), gl, .06); u.box((1.6, 1.05, .10), (-.55, -.80, 2.76), ge, .03)
    B = [(-.9, 1.05), (-2.4, 3.6), (-3.9, 4.75), (-6.0, 4.55)]                                                                             # Ausleger als Knickträger
    for (a, b_), (c, d) in zip(B[:-1], B[1:]): l = math.hypot(c - a, d - b_); u.box((l + .35, .42, .62), ((a + c) / 2, .25, (b_ + d) / 2), ge, .06, (0, -math.atan2(d - b_, c - a), 0))
    u.zyl((-1.6, .25, .9), (-2.9, .25, 3.5), .13, gr, 12); u.zyl((-3.0, .25, 5.25), (-5.6, .25, 5.45), .11, gr, 12); u.box((.34, .36, 4.0), (-6.35, .25, 2.95), ge, .05, (0, .12, 0)); u.zyl((-6.0, .25, 4.6), (-5.75, .25, 5.45), .10, gr, 10)
    u.prisma([(-6.75, 1.25), (-6.15, 1.2), (-5.75, .55), (-6.0, -.15), (-6.75, -.25), (-7.2, .35)], -.35, .85, dk); [u.box((.14, .10, .35), (-6.75 + .2 * k, -.3 + .27 * k, -.30), gr, .01) for k in range(4)]; parent(u.fertig(), o); return e, o

# ==================== Miniatur ====================
def bau():
    m = Mini(3); W_ = []; him = himmel_mat(W_); huelle(m, him); R = np.random.default_rng(3)
    # --- Wal: ein Netz mit Formschlüsseln für Atem, Schwanz und Flosse ---
    T_, inf, P = wal_punkte(); mats = [haut_mat(), M('m03_auge', '#0b0908', .04, coat=1.), tuch_mat('m03_tuch1', '#6f93a6'), tuch_mat('m03_tuch2', '#b3a88e'), M('m03_pocken', '#97958a', .8)]; V, F, A_, I, b = [], [], [], [], 0
    for v, f, a, k in T_: f = aussen(v, np.asarray(f)) if k < 4 else np.asarray(f); V.append(v); F.append(f + b); A_.append(a); I += [k] * len(f); b += len(v)
    V = np.concatenate(V); me = netz_np('m03_wal', V, np.concatenate(F), mats, I, True, {'haut': np.concatenate(A_)}); wal = m.an(link(bpy.data.objects.new('m03_wal', me))); wal.shape_key_add(name='Basis'); K = {}
    for n, kw in (('schwanz', dict(heb=.10)), ('atem', dict(atem=1.)), ('flosse', dict(fl=.16))): q = np.concatenate([x[0] for x in wal_punkte(**kw)[0]]); k = wal.shape_key_add(name=n); k.data.foreach_set('co', q.astype(np.float32).ravel()); k.slider_min = -2; k.slider_max = 2; k.value = 0.; K[n] = k; m.vals.append((k, 'value'))
    # --- Sand mit Schnittkante ---
    nah = V[np.abs(V[:, 2] - .115) < .02][::6, :2]; bk = cKDTree(nah); x = np.linspace(-.5, .5, 250); y = VORN + (T - .004 - VORN) * np.linspace(0, 1, 262) ** 1.12; X, Y = np.meshgrid(x, y); Z = sandhoehe(X, Y, bk); n = X.shape; ix = np.arange(n[0] * n[1]).reshape(n); G = lambda i: np.stack([i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()], 1); VS = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); u = np.stack([x, 0 * x + VORN, 0 * x], 1); N0 = len(VS); r = np.arange(len(x) - 1); FS = np.concatenate([G(ix), np.stack([N0 + r, N0 + r + 1, r + 1, r], 1)])
    VS = np.concatenate([VS, u, ]); s_ = m.an(link(bpy.data.objects.new('m03_sand', netz_np('m03_sand', VS, FS, [sand_mat(W_), m.glut(schnitt_mat())], [0] * ((n[0] - 1) * (n[1] - 1)) + [1] * len(r), True)))); hs = lambda a, b_: float(sandhoehe(np.array([a]), np.array([b_]))[0])
    # --- Wasser: Oberfläche mit Tiefe und Saum je Punkt, dazu die glatte Schnittfläche ---
    lin = V[np.abs(V[:, 2] - ZW) < .0025][::3, :2]; stehen = []; x = np.linspace(-.5, .5, 180); y = np.linspace(VORN + .003, T - .003, 210); X, Y = np.meshgrid(x, y); tief = ZW - sandhoehe(X, Y, bk)
    BEINE = [tuple(inf['A'](a, c, 0.)[:2]) for a, c in ((1.95, 2.95), (1.45, 8.05), (0, 0), (-2.05, 4.5))]; BEINE[2] = (.335, .205); PSI = [math.radians(float(_psi(c))) for c in (2.95, 8.05, 0, 4.5)]; lin = np.concatenate([lin] + [np.array([(a + .011 * math.cos(w) + q * .010, b_ + .011 * math.sin(w)) for w in np.linspace(0, TAU, 12) for q in (-1, 1)]) for a, b_ in BEINE]); d = cKDTree(lin).query(np.stack([X.ravel(), Y.ravel()], 1))[0]; saum = np.exp(-(d / .0075) ** 1.3) + .8 * np.exp(-(np.abs(tief.ravel()) / .0035) ** 2); ix = np.arange(X.size).reshape(X.shape); r = np.arange(len(x) - 1); N0 = X.size
    vv = np.concatenate([np.stack([X.ravel(), Y.ravel(), 0 * X.ravel() + ZW], 1), np.stack([x, 0 * x + VORN, 0 * x + ZW - .003], 1)]); a_ = np.stack([np.concatenate([tief.ravel(), 0 * x + .05]), np.concatenate([np.clip(saum, 0, 1.3), 0 * x]), np.zeros(len(vv))], 1); m.an(link(bpy.data.objects.new('m03_wasser', netz_np('m03_wasser', vv, np.concatenate([G(ix), np.stack([N0 + r, N0 + r + 1, r + 1, r], 1)]), [wasser_mat('m03_wasser', W_, '#e2eeea', gischt=True)], None, True, {'tiefe': a_}))))
    zs = sandhoehe(x, 0 * x + VORN, None); vv = np.concatenate([np.stack([x, 0 * x + VORN, zs - .004], 1), np.stack([x, 0 * x + VORN, 0 * x + ZW - .003], 1)]); q = len(x); m.an(link(bpy.data.objects.new('m03_wasserschnitt', netz_np('m03_wasserschnitt', vv, np.stack([r, r + 1, q + r + 1, q + r], 1), [wasser_mat('m03_wasserschnitt', W_, '#c2e0d8', grund=.02, welle=0)], None, False))))
    # --- Atemwolke: zwei weiche Schleier über dem Blasloch ---
    bl = P[np.argmin(np.abs(inf['s'][:, 0] - 2.12)), 0]; ate = bpy.data.materials.new('m03_atem'); ate.use_nodes = True; nt = ate.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb('#f3f7f8'); em.inputs[1].default_value = .85; mx = N.new('ShaderNodeMixShader'); sx, sz = objz(nt, 0), objz(nt, 2)
    hub = N.new('ShaderNodeValue'); st = N.new('ShaderNodeValue'); co = N.new('ShaderNodeCombineXYZ'); L.new(sx, co.inputs[0]); L.new(rech(nt, 'SUBTRACT', sz, hub.outputs[0]), co.inputs[2]); L.new(objz(nt, 1), co.inputs[1]); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 17.; ns.inputs['Detail'].default_value = 6; ns.inputs['Roughness'].default_value = .62; ns.inputs['Distortion'].default_value = .6; L.new(co.outputs[0], ns.inputs['Vector'])
    br = rech(nt, 'MULTIPLY_ADD', sz, .46, .010); rx = rech(nt, 'DIVIDE', rech(nt, 'ADD', sx, rech(nt, 'MULTIPLY', rech(nt, 'POWER', rech(nt, 'MAXIMUM', sz, 0.), 1.5), -.35)), br); qu = rech(nt, 'EXPONENT', rech(nt, 'MULTIPLY', rech(nt, 'POWER', rech(nt, 'ABSOLUTE', rx), 2.2), -1.6)); ho = rech(nt, 'MULTIPLY', _bereich(nt, sz, .0, .03), _bereich(nt, rech(nt, 'ADD', sz, rech(nt, 'MULTIPLY_ADD', ns.outputs[0], .10, -.05)), .24, .10)); al = rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', qu, ho), _bereich(nt, ns.outputs[0], .30, .72)), st.outputs[0]); L.new(al, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.glut(ate); m.vals += [(hub.outputs[0], 'default_value'), (st.outputs[0], 'default_value')]
    vv = []; [vv.extend([(-.13, dy, -.004), (.17, dy, -.004), (.17, dy, .26), (-.13, dy, .26)]) for dy in (-.010, .012)]; wo = m.an(link(bpy.data.objects.new('m03_atemwolke', netz_np('m03_atemwolke', np.array(vv), np.array([(0, 1, 2, 3), (4, 5, 6, 7)]), [ate], None, False)))); wo.location = tuple(bl + np.array([0, 0, .001])); wo.visible_shadow = False
    # --- Schilf auf den trockenen Rücken ---
    mh = M('m03_halm', '#c2a265', .7); mb = laubmat('m03_blatt', '#b08f52', '#d6bd84', .35); mr = laubmat('m03_rispe', '#8a6f52', '#a98f6e', .35); NS = [schilf_netz(k, mh, mb, mr) for k in range(4)]; halme = []; PS = [(-.445, .70), (-.40, .78), (-.46, .82), (-.36, .86), (-.43, .92), (-.33, .945), (-.47, .60), (.462, .56), (.475, .47), (.440, .47), (.478, .38), (.455, .39), (-.40, .66)]
    for i, (a, c) in enumerate(PS):
        o = m.an(kopie(NS[i % 4], (a, c, max(.10, hs(a, c)) - .004), R.random() * TAU, .80 + .35 * R.random(), 'm03_schilf'), bewegt=True); halme.append((o, o.rotation_euler.z, R.random() * TAU, a))
    # --- Küste: Windräder, Werfthalle und Seezeichen vor dem Horizont ---
    fe = M('m03_ferne', '#a7b4b8', .9); fw = M('m03_fernweiss', '#d3dade', .8); g = Netz('m03_kueste'); g.box((.16, .02, .030), (.12, 1.170, .277), fw, .001); g.box((.158, .02, .007), (.12, 1.1685, .272), fe, 0)
    for i in range(9): a = -.30 + .052 * i + .012 * R.normal(); hh = .006 + .010 * R.random(); g.box((.016 + .012 * R.random(), .012, hh), (a if a < .02 or a > .22 else -.36, 1.172, .264 + hh / 2), fe, 0)
    g.zyl((-.105, 1.172, .264), (-.105, 1.172, .318), .0017, fe, 8); m.an(g.fertig()); rot = []
    for i, (a, h, s) in enumerate(((.262, .075, 1.), (.312, .066, .88), (.215, .058, .78))):
        t = Netz('m03_mast'); t.zyl((0, 0, 0), (0, 0, h), .0016 * s, fw, 8, .0009 * s); m.an(t.fertig((a, 1.150, .262))); f = Netz('m03_rotor'); f.dreh([(.0, -.0022), (.0016, -.0012), (.0018, .001), (0, .001)], (0, 0, 0), fw, 10, (0, 1, 0))
        for k in range(3): w = k * TAU / 3; l = .034 * s; c, z_ = math.cos(w), math.sin(w); f.add([(-.0011 * z_, 0, .0011 * c), (.0011 * z_, 0, -.0011 * c), (l * .3 * c + .0014 * z_, 0, l * .3 * z_ - .0014 * c), (l * c, 0, l * z_), (l * .3 * c - .0012 * z_, 0, l * .3 * z_ + .0012 * c)], [(0, 1, 2, 3, 4)], fw)
        rot.append((m.an(f.fertig((a, 1.1465, .262 + h)), bewegt=True), .55 + .13 * i, i * .9))
    # --- Schwimmbagger ---
    bg, ob = bagger(); bg.scale = (.0165,) * 3; bg.location = (-.205, 1.015, ZW + .002); bg.rotation_euler = (0, 0, -.16); m.an(bg, bewegt=True); m.mov.append(ob)
    # --- Helfer ---
    eb = eimer_netz(M('m03_eimerblau', '#2f5f7d', .4), M('m03_buegel', '#b4b8ba', .35, metal=1.), M('m03_griff', '#e4e0d4', .6)); es = eimer_netz(M('m03_eimergrau', '#3a4147', .45), M('m03_buegel', '#b4b8ba', .35, metal=1.), M('m03_griff', '#e4e0d4', .6)); wieg = []
    def aufbau(nr, wer, lage, bug, blick, farben, sink=.0): Pf, Ff, C, H_ = helfer(wer, lage, *farben, bug); o = figur_ob(f'm03_helfer{nr}', Pf(lage), Ff, C); a, c = BEINE[nr]; o.location = (a, c, hs(a, c) - .002 - sink); o.rotation_euler = (0, 0, blick); o.scale = (KM,) * 3; m.an(o, bewegt=True); wieg.append((o, blick, nr * 1.7)); return o, Pf, H_
    oliv, orange, blau = ('#5b6240', '#c26a26', '#26323c'), ('#4c5a4a', '#31566e', '#b5482f'), ('#6a6547', '#c79a2c', '#39434a')
    # 0: beugt sich zum Auge und legt beide Hände an die Haut
    o0, P0, H0 = aufbau(0, 'p0', 'w2', .52, math.pi + PSI[0] - .12, oliv); o0.shape_key_add(name='Basis'); k0 = o0.shape_key_add(name='streicht'); k0.data.foreach_set('co', P0('w3', .50).ravel()); k0.value = 0.; m.vals.append((k0, 'value'))
    # 1: gießt am Schwanzstiel Wasser aus dem Eimer
    o1, P1, H1 = aufbau(1, 'p3', 'w1', .10, math.pi + PSI[1], orange); o1.shape_key_add(name='Basis'); k1 = o1.shape_key_add(name='hebt'); q0, q1 = P1('w1', .10), P1('w4', .16); k1.data.foreach_set('co', q1.ravel()); k1.value = 0.; m.vals.append((k1, 'value')); hv = lambda q: (q[H1[0]].mean(0) + q[H1[1]].mean(0)) / 2; h0, h1 = hv(q0), hv(q1)
    e1 = link(bpy.data.objects.new('m03_eimer1', es)); e1.parent = o1; m.mov.append(e1)
    # 2: vorn rechts, trägt einen Eimer
    o2, P2, H2 = aufbau(2, 'p7', 'steht2', .0, 2.55, blau); q = P2('steht2')[H2[0]].mean(0); e2 = link(bpy.data.objects.new('m03_eimer2', eb)); e2.parent = o2; e2.location = (q[0] - .02, q[1] - .02, q[2] - .465); e2.rotation_euler = (0, 0, 1.2); m.mov.append(e2)
    # 3: hinter dem Wal am Tuch
    o3, P3, H3 = aufbau(3, 'p5', 'w3', .30, PSI[3], ('#5b6240', '#8a3f33', '#c8782c'), -.012)
    # Strahl aus dem Eimer
    gus = wasserstrahl(m)
    # --- Licht ---
    m.lampe((-.22, 1.02, 1.12), (-.05, .45, .18), .30, 19., '#ffeccf'); m.lampe((.10, .06, 1.16), (0, .55, .15), .55, 6.0, '#dfeaf5', .30); m.lampe((-.46, .10, .62), (-.12, .42, .18), .22, 1.6, '#fff4e6')
    for k in W_: m.vals.append((k, 'default_value'))
    TE = [.11, .035, .05][:0]; tempi = [(.020, .0)] + [(.22 + .05 * (i % 4), i * 1.7) for i in range(1, len(W_))]
    PA = 9.5
    def bewegung(t):
        for k, (v, p) in zip(W_, tempi): k.default_value = t * v + p + 4.
        a = (t - 1.1) % PA; w = TAU * t / PA; K['atem'].value = .5 + .5 * math.cos(TAU * (a - .1) / PA) if a > .1 else 1.; K['schwanz'].value = .55 * math.sin(t * .62 - .5) + .30 * math.sin(t * .29 + 1.); K['flosse'].value = .45 + .45 * math.sin(t * .41 + .7); wal.location.z = .0016 * K['atem'].value
        st.outputs[0].default_value = .95 * ss(0, .45, a) * (1 - ss(.9, 3.6, a)); hub.outputs[0].default_value = .16 * (1 - math.exp(-a * 1.1)) + .012 * a
        for o, rz, p, q in halme: o.rotation_euler = (.020 * math.sin(t * .9 + p) , .045 + .038 * math.sin(t * 1.15 + p * .4 + q * 4) + .014 * math.sin(t * 2.3 + p), rz)
        for o, v, p in rot: o.rotation_euler = (0, -(t * v + p), 0)
        bg.location.z = ZW + .002 + .0008 * math.sin(t * .8); bg.rotation_euler = (.006 * math.sin(t * .7), .005 * math.sin(t * .53 + 1), -.16); ob.rotation_euler = (0, 0, .28 * math.sin(t * .21 + .4) + .10)
        for o, rz, p in wieg: o.rotation_euler = (.012 * math.sin(t * .7 + p), .010 * math.sin(t * .53 + p), rz + .05 * math.sin(t * .37 + p))
        k0.value = .5 + .5 * math.sin(t * .85); g = (t + 1.2) % 8.; k = ss(0, 1.9, g) * (1 - ss(4.6, 6.6, g)); k1.value = k; e1.location = tuple(lerp(h0[i], h1[i], k) + (0, .02, -.40 + .10 * k)[i] for i in range(3)); kip = ss(1.5, 2.7, g) * (1 - ss(3.9, 4.9, g)); e1.rotation_euler = (1.45 * kip, 0, 0); gus(o1, e1, ss(2.2, 2.7, g) * (1 - ss(3.7, 4.2, g)), t)
        e2.rotation_euler = (.05 * math.sin(t * 1.3), .04 * math.sin(t * 1.1 + 1), 1.2)
    m.bewegung = bewegung; bewegung(0.)
    def nah(t): u = max(-2., min(9., t)); return (.002 - .004 * u, -1.055 + .030 * u, .645 - .004 * u), (-.004 - .007 * u, .5, .424 - .009 * u), 43.5
    m.kam['nah'] = nah; m.kam['auge'] = lambda t: ((-.13, .0, .30), (-.20, .45, .185), 43.5); m.kam['flosse'] = lambda t: ((.16, .06, .36), (.20, .80, .19), 43.5)
    return m
def wasserstrahl(m):
    return lambda o, e, k, t: None
