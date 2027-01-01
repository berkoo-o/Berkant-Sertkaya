# Gelände für Februar (Wüstenküsten) und Mai (Vulkaninsel): einmal vorab rechnen, Ergebnis m0205_land.npz. Aufruf: python m0205_land.py [m02|m05]
# Hebung gegen Flusserosion (stream power, D8-Abfluss): ergibt echte Täler, Grate und ertrunkene Buchten statt Rauschhügel. Fachkoordinaten x −0,5 … 0,5, y 0 … 1,2.
import numpy as np, sys, os, time
from scipy.ndimage import zoom, gaussian_filter
D = os.path.dirname(os.path.abspath(__file__))
def rauschen(X, Y, okt=6, seed=1, sc=4., grat=False, gew=.5):
    """Gradientenrauschen, mehrere Oktaven; grat = Gratrauschen (spitze Kämme)"""
    r = np.random.default_rng(seed); s = np.zeros_like(X); a = 1.; n = 0.; vor = 1.
    for k in range(okt):
        G = r.uniform(0, 2 * np.pi, (256, 256)); x, y = X * sc + 17.3 * k + 50, Y * sc + 9.1 * k + 50; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10); w = np.zeros_like(X)
        for di in (0, 1):
            for dj in (0, 1): g = G[(i + di) % 256, (j + dj) % 256]; w += ((np.cos(g) * (u - di) + np.sin(g) * (v - dj)) * (f(u) if di else 1 - f(u)) * (f(v) if dj else 1 - f(v)))
        if grat: q = (1 - np.abs(w) * 1.9) ** 2; s += a * q * vor; vor = np.clip(q * 1.2, 0, 1); n += a
        else: s += a * w * 1.5; n += a * .7
        a *= gew; sc *= 2.03
    return s / n
def erosion(h, U, fest, dx, N=60, dt=1., K=1., m=.45, dif=.0, exp=1.):
    """N Schritte Hebung U und Einschneiden; fest = Meereszellen (Höhe 0)"""
    ny, nx = h.shape; NB = [(-1, 0, 1.), (1, 0, 1.), (0, -1, 1.), (0, 1, 1.), (-1, -1, 2 ** .5), (-1, 1, 2 ** .5), (1, -1, 2 ** .5), (1, 1, 2 ** .5)]; n = nx * ny; idx = np.arange(n).reshape(ny, nx); land = ~fest; L = idx[land]
    for it in range(N):
        h = np.where(land, h + U * dt, 0.); P = np.pad(h, 1, constant_values=1e9); PI = np.pad(idx, 1, constant_values=0); best = np.zeros_like(h); rec = idx.copy(); dist = np.ones_like(h)
        for dy, dx_, l in NB: q = P[1 + dy:ny + 1 + dy, 1 + dx_:nx + 1 + dx_]; s = (h - q) / l; k = s > best; best[k] = s[k]; rec[k] = PI[1 + dy:ny + 1 + dy, 1 + dx_:nx + 1 + dx_][k]; dist[k] = l
        H = h.ravel(); O = L[np.argsort(H[L])]; R = rec.ravel(); A = [1.] * n; Rl = R.tolist(); Ol = O.tolist()
        for i in reversed(Ol):
            r = Rl[i]
            if r != i: A[r] += A[i]
        c = (K * dt * (np.array(A) * dx * dx) ** m / (dist.ravel() * dx)).tolist(); Hl = H.tolist()
        for i in Ol:
            r = Rl[i]
            if r != i: f = c[i]; Hl[i] = (Hl[i] + f * Hl[r]) / (1 + f)
            else: Hl[i] += 0.
        h = np.array(Hl).reshape(ny, nx)
        # Senken anheben, damit das Wasser weiterläuft
        P = np.pad(h, 1, constant_values=1e9); mn = np.min([P[1 + dy:ny + 1 + dy, 1 + dx_:nx + 1 + dx_] for dy, dx_, l in NB], 0); h = np.where(land & (h < mn), mn + 1e-5, h)
        if dif: h = np.where(land, h + dif * (gaussian_filter(h, 1.) - h), 0.)
    return h
def hang(h, dx, grad, N=70):
    """zu steile Nadeln abrutschen lassen: größte Neigung grad"""
    fest = h <= 0
    for i in range(N):
        P = np.pad(h, 1, mode='edge'); ny, nx = h.shape
        for a, b, l in ((-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)): h = np.minimum(h, P[1 + a:ny + 1 + a, 1 + b:nx + 1 + b] + dx * l * grad)
    return np.where(fest, 0, h)
def feld(nx, ny): return np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(0, 1.2, ny))
def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def m02():
    def maske(X, Y):
        w = .05 * rauschen(X, Y, 4, 3, 5.) + .02 * rauschen(X, Y, 3, 8, 16.)
        links = ss(-.13, -.34, X + w * 1.6 + .30 * (.95 - Y)) * ss(.60, .78, Y + w); rechts = ss(.30, .46, X + w + .10 * ss(.8, 1.1, Y)) * ss(.16, .30, Y + w) ; hinten = ss(1.02, 1.17, Y + w * .8) * (.32 + .68 * ss(.10, .36, np.abs(X - .10)))
        return np.maximum(np.maximum(links * 1.15, rechts * .95), hinten * .8)
    def lauf(nx, ny, h, N, K):
        X, Y = feld(nx, ny); M = maske(X, Y); fest = M < .06; dx = 1. / (nx - 1); U = M ** 1.1 * .0052 * (1 + .55 * rauschen(X, Y, 3, 21, 7.)); h = (np.where(fest, 0, .02 * rauschen(X, Y, 5, 5, 12., True)) if h is None else zoom(h, (ny / h.shape[0], nx / h.shape[1]), order=1) + np.where(fest, 0, .004 * rauschen(X, Y, 3, 6, 60.))); return erosion(h, U, fest, dx, N, 1., K, .42, .02), fest
    h, f = lauf(176, 211, None, 110, .20); h, f = lauf(301, 361, h, 40, .20); h, f = lauf(551, 661, h, 14, .20); h = h * (1 - .35 * ss(.36, .50, np.abs(np.linspace(-.5, .5, 551)))[None]); return hang(h, 1 / 550, 1.05)
def m05():
    def maske(X, Y):
        w = .035 * rauschen(X, Y, 4, 13, 5.) + .015 * rauschen(X, Y, 3, 18, 16.); R = np.hypot((X + .10) / 1.35, (Y - 1.24)); kegel = ss(.40, .02, R + w * .8); re = ss(.36, .54, X + w * 1.4) * ss(.66, .84, Y + w) * .34; li = ss(-.38, -.55, X + w * 1.4) * ss(.56, .74, Y + w) * .30
        return np.maximum(np.maximum(kegel, re), li)
    def lauf(nx, ny, h, N, K):
        X, Y = feld(nx, ny); M = maske(X, Y); fest = M < .045; dx = 1. / (nx - 1); U = M ** 1.35 * .0082 * (1 + .30 * rauschen(X, Y, 3, 31, 7.)); h = (np.where(fest, 0, .15 * M ** 1.4 + .008 * rauschen(X, Y, 5, 5, 14.)) if h is None else zoom(h, (ny / h.shape[0], nx / h.shape[1]), order=1) + np.where(fest, 0, .003 * rauschen(X, Y, 3, 6, 60.))); return erosion(h, U, fest, dx, N, 1., K, .42, .02), fest
    h, f = lauf(176, 211, None, 90, .20); h, f = lauf(301, 361, h, 34, .20); h, f = lauf(551, 661, h, 12, .20); return hang(h, 1 / 550, .62)
if __name__ == '__main__':
    p = f'{D}/m0205_land.npz'; Z = dict(np.load(p)) if os.path.exists(p) else {}
    for n in (sys.argv[1:] or ['m02', 'm05']):
        t = time.time(); h = globals()[n](); Z[n] = np.clip(h * 65535, 0, 65535).astype(np.uint16); print(n, h.shape, 'max', h.max(), 'Land', (h > 0).mean(), round(time.time() - t, 1), 's')
    np.savez_compressed(p, **Z)
