# Januar → Februar: Die einzige Kerze im dunklen Haus wird zur Abendsonne über dem Tanker.
# Die Kamera gleitet auf das Fenster zu, die Flamme verliert die Schärfe und wird zur hellen Scheibe; an derselben Bildstelle und in derselben Größe steht die Sonne, ihr Licht breitet sich über das Bild aus.
# Von der Sonne weicht die Kamera über das Deck des Tankers zurück, bis das fertige Februarbild steht.
from ueb import *
AB = (15.85, 17.00); S0, S1 = 16.29, 16.45                  # Flamme → Sonne (von der Flamme aus nach außen)
TA, TB = 16.39, 16.33                                       # Ende der Fahrt zur Kerze, Beginn der Fahrt von der Sonne weg
KP, SO = (.15991, .71239, .47640), (.150, 1.2, .235)        # Mitte der Flamme in Berlin, Sonne im Februar (Fachkoordinaten)
def bahn(t): k = s5(AB[0], AB[1], t); return lerp(.784, .480, k), lerp(.713, .823, k)      # gemeinsamer Weg von Flamme und Sonne durchs Bild
def raus(x): x = cl(x); return x * x * (6 - 8 * x + 3 * x * x)      # weich an, lange aus
def _kam_a(t, b):
    from direkt import richte, bildort, Vector
    x = cl((t - AB[0]) / (TA - AB[0])); u = ss(0, 1, x); k = Vector(KP); w = b[0] - k; d0 = w.length; r = w / d0
    d = d0 * (.047 / d0) ** u; l = lerp(b[3], 43.5, u); m = bildort(b, KP); q = bahn(t); g = ss(0, .35, x); f = ss(.50, .88, x)
    return richte(b, k + r * d, KP, (lerp(m[0], q[0], g), lerp(m[1], q[1], g)), l, blende=24. * (5. / 24.) ** f, scharf=lerp(b[5], d * lerp(1., .66, f), ss(0, .2, x)))
def _kam_b(t, b):
    from direkt import richte, bildort, Vector
    x = (t - TB) / (AB[1] - TB); u = raus(x); e, s = b[0], Vector(SO); k = (.60 - e.y) / (s.y - e.y); m = bildort(b, SO); q = bahn(t); g = ss(.55, 1, x)
    return richte(b, e.lerp(s, k).lerp(e, u), SO, (lerp(q[0], m[0], g), lerp(q[1], m[1], g)), b[3] * (72. / b[3]) ** (1 - u), scharf=b[5])
AUFTRITTE = {'a': dict(szene='m01b_berlin', von=AB[0], bis=S1, kam=_kam_a), 'b': dict(szene='m02_februar', von=S0, bis=AB[1], kam=_kam_b)}
def unscharf(b, r): return sicht(weich(lin(b), r)) if r > 1e-4 else b
def misch(t, hol, w):
    if t < S0: return schein(hol('a', t), .35 * ss(15.95, S0, t), .05)
    b = schein(unscharf(hol('b', t), .022 * (1 - ss(S0, S1 + .09, t)) ** 1.5), .35 * (1 - ss(S0, S1 + .25, t)), .05)      # die Schärfe kehrt auf der Sonne zurück
    if t >= S1: return b
    x, y = netz(w); q = bahn(t); d = np.hypot(x - q[0], y - q[1]); k = np.clip(((t - S0) / (S1 - S0) * 2.0 - d * .75) / .75, 0, 1); k = k * k * (3 - 2 * k)
    return blende(schein(hol('a', t), .35, .05), b, k)
