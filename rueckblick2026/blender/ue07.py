# Juni → Juli: Die weiße Sonnenscheibe wandert in die Mitte, wächst und wird an derselben Stelle und in derselben Größe zur goldenen Weltkugel des Pokals: aus Weißglut wird Gold mit Relief.
# Von der Kugel aus wird der heiße Himmel zum Abendhimmel; die Kamera hebt sich und weicht zurück, der Pokal wird nach unten sichtbar und das Stadion öffnet sich.
from ueb import *
AB = (41.85, 43.25); S0, S1 = 42.38, 42.56                  # Weißglut → Gold (nur in der Scheibe)
H0, H1 = 42.44, 42.74                                       # Himmel: von der Kugel nach außen
TA, TB = 42.50, 42.44                                       # Ende der Hinfahrt, Beginn der Rückfahrt
SONNE, RS = (-.215, 1.2, .625), .108                        # Sonnenscheibe im Juni
KUGEL, RK = (.0003, .4996, .5351), .0912                          # Weltkugel des Pokals
PJ, PP = (-.200, .20, .60), (.0, -.56, .20)                 # Kameraorte im Moment der Verwandlung
T_ = np.array([.475, .920, math.log(.60)])                  # Bildstelle und Durchmesser der Scheibe in diesem Moment
KA0, KB1 = np.array([.1693, .8023, -1.3960]), np.array([.4888, .6878, -1.0778])      # am Anfang und am Ende (zahlen() rechnet sie aus)
def raus(x): x = cl(x); return x * x * (6 - 8 * x + 3 * x * x)      # weich an, lange aus
def hin(t): return ss(AB[0], TA, t)
def her(t): return raus((t - TB) / (AB[1] - TB))
def werte(t, a=None, e=None): u, v = hin(t), her(t); return (KA0 if a is None else a) * (1 - u) + T_ * (u - v) + (KB1 if e is None else e) * v
def scheibe(b, punkt, r, kugel):
    """Bildstelle und ln Durchmesser der Scheibe oder Kugel im Blick b"""
    from direkt import bildort
    x, y, e = bildort(b, punkt); return np.array([x, y, math.log(2 * (r / math.sqrt(1 - (r / e) ** 2) if kugel else r) / e * b[3] / 36 * HB)])
def decke(b, p, punkt, r, kugel, w):
    """Blick vom Ort p, in dem die Scheibe genau auf Bildstelle und Durchmesser w liegt"""
    from direkt import richte, linse_fuer
    k = richte(b, p, punkt, (w[0], w[1]), b[3], scharf=b[5])
    for _ in range(3): k = richte(b, p, punkt, (w[0], w[1]), k[3] * math.exp(w[2] - scheibe(k, punkt, r, kugel)[2]), scharf=b[5])
    return k
def _kam_a(t, b):
    from direkt import Vector
    return decke(b, b[0].lerp(Vector(PJ), hin(t)), SONNE, RS, False, werte(t, a=scheibe(b, SONNE, RS, False)))
def _kam_b(t, b):
    from direkt import Vector
    return decke(b, Vector(PP).lerp(b[0], her(t)), KUGEL, RK, True, werte(t, e=scheibe(b, KUGEL, RK, True)))
AUFTRITTE = {'a': dict(szene='m06_juni', von=AB[0], bis=H1, kam=_kam_a), 'b': dict(szene='m07_juli', von=S0, bis=AB[1], kam=_kam_b)}
def misch(t, hol, w):
    g = .30 * ss(42.0, S0, t) * (1 - ss(H0, 43.0, t))
    if t < S0: return schein(hol('a', t), g, .05)
    b = hol('b', t)
    if t >= H1: return schein(b, g, .05)
    a = hol('a', t); v = werte(t); r = math.exp(v[2]) / 2; x, y = netz(w); d = np.hypot(x - v[0], y - v[1]); k1 = ss(S0, S1, t); k = np.clip(((t - H0) / (H1 - H0) * 2.1 - (d - r)) / .7, 0, 1); k = k * k * (3 - 2 * k)
    gl = lin(b); gl = gl * (1 + 7 * (1 - k1) ** 2); gl = gl * k1 + np.float32((1, .99, .95)) * (1 - k1); im = np.clip((r - d) / .006 + .5, 0, 1)[..., None]
    aus = lin(a) * (1 - k[..., None]) + lin(b) * k[..., None]; return schein(sicht(aus * (1 - im) + gl * im), g, .05)
