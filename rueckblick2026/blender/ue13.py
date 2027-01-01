# Dezember → Bild 0: derselbe Flug wie im Einstieg, jetzt rückwärts durch das Jahr (November … März), während der Frage ruhig, danach schneller. Der Februar mit dem Tanker läuft ohne Naht in Bild 0 weiter.
from flug import *
import ue01 as E
AB = (80.70, 85.10); N = 85.10
TC = dict(nov=81.55, okt=82.25, sep=82.85, aug=83.33, jul=83.73, jun=84.08, mai=84.42, feb=84.80)      # Mitte der Öffnung zum jeweiligen Monat
WT = dict(nov=.24, okt=.22, sep=.20, aug=.18, jul=.17, jun=.16, mai=.16, feb=.19)                       # halbe Dauer der Öffnung
FOLGE = ['dez'] + list(TC)
BU = (0, 1.0, .42)
# Szene, Fahrt [(Anteil, Ort, Torpunkt, Bildstelle)], Miniaturzeit am Anfang, Tor, Zusatz
S = dict(
    nov=('m11_november', [(0, (0, -1.05, .57), E.LATERNE, (.50, .62)), (1, (.02, .10, .62), E.LATERNE, (.50, .72))], .7, E.LATERNE, {}),
    okt=('m10_oktober', [(0, (-.045, -.48, .565), BU, (.50, .86)), (1, (-.012, .02, .525), BU, (.50, .82))], 1.2, BU, {}),
    sep=('m09_september', [(0, (-.02, -1.05, .69), E.FENSTER, (.46, .66)), (.4, (-.02, -.62, .70), E.FENSTER, (.47, .70)), (1, (-.045, .60, .71), E.FENSTER, (.50, .85))], 3.4, E.FENSTER, dict(weg=())),
    aug=('m08_august', [(0, (.02, -.74, .70), E.KREIS, (.5, 1.22)), (1, (.0, -.12, .46), E.KREIS, (.5, 1.05))], 1.0, E.KREIS, dict(normale=(0, -.114, .993))),
    jul=('m07_juli', [(0, (.03, -.62, .60), E.KUGEL, (.44, .75)), (.35, (.045, -.38, .605), E.KUGEL, (.42, .74)), (1, (.16, .12, .61), E.FLUT, (.55, .66))], 1.6, E.FLUT, {}),
    jun=('m06_juni', [(0, (.20, -.72, .62), E.SONNE6, (.34, .72)), (1, (-.10, .12, .62), E.SONNE6, (.44, .75))], 2.6, E.SONNE6, {}),
    mai=('m05_mai', [(0, (.29, -.40, .245), E.SONNE5, (.34, .65)), (1, (.10, .18, .33), E.SONNE5, (.42, .72))], 1.0, E.SONNE5, {}))
def ein(n): return TC[n] - WT[n]
def zu(n): return TC[n] + WT[n] + .02
def _dez(t, b):
    """Anschluss an das fertige Video: aus dessen ruhiger Fahrt heraus auf die Abendglut hinter dem Hafen zu"""
    from direkt import richte, bildort, Vector
    k = anlauf((t - AB[0]) / (zu('nov') - AB[0]), 2.2); g = E.GLUT12; m = bildort(b, g); z = Vector((.02, .02, .325))
    return richte(b, b[0].lerp(z, k), g, (lerp(m[0], .52, k), lerp(m[1], .98, k)), lerp(b[3], 43.5, k))
AUFTRITTE = auftritte('dez', 'm12_dezember', AB[0], zu('nov'), _dez, lambda t: t - E.P.M['m12_dezember'][1], E.GLUT12, ein('nov'))
for i, n in enumerate(FOLGE[1:-1], 1):
    sz, Pk, m0, mitte, q = S[n]; a, b = ein(n), zu(FOLGE[i + 1]); AUFTRITTE.update(auftritte(n, sz, a, b, bahn([(a + u * (b - a), *p) for u, *p in Pk]), lambda t, a=a, m0=m0: m0 + t - a, mitte, ein(FOLGE[i + 1]), **q))
_f = E.feb(0); AUFTRITTE['feb'] = dict(szene='m02_februar', von=ein('feb'), bis=AB[1], kam=lambda t, b: _f(t - N, b), zeit=lambda t: E.ZF + t - N, licht=lambda t: 1.)
TOR = dict(dez=E.TOR['okt'][1], nov=E.TOR['dez'][1], okt=dict(farbe=(1, .88, .70), r0=.02, r1=1.0), sep=E.TOR['nov'][1], aug=E.TOR['sep'][1], jul=E.TOR['aug'][1], jun=E.TOR['jul'][1], mai=E.TOR['jun'][1])
def misch(t, hol, w):
    for a, n in zip(FOLGE, FOLGE[1:]):
        if t < ein(n): return hol(a, t)
        if t < TC[n] + WT[n]: return oeffne(hol(a, t), hol(n, t), hol(a + '_m', t), (t - ein(n)) / (2 * WT[n]), **TOR[a])
    return hol('feb', t)
