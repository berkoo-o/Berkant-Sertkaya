# Einstieg → Januar: ein einziger Flug durch das Jahr. Februar (Bild 0) → … → September → November → Dezember → Oktober; bei „vergessen“ gehen die Lichter aus, im Dunkeln schaltet der Hubschrauber seinen Suchscheinwerfer ein: Januar.
from flug import *
AB = (0.0, 6.55); W = .17
TC = dict(mrz=.52, apr=.92, mai=1.32, jun=1.70, jul=2.10, aug=2.50, sep=2.90, nov=3.36, dez=3.98, okt=4.46)      # Mitte der Öffnung zum jeweiligen Monat
AUS, AN = 5.04, 5.60                                              # „vergessen“: Lichter aus; Suchscheinwerfer an
SONNE2, HIMMEL3, ERDE, SONNE5, SONNE6, KUGEL, FLUT, KREIS, FENSTER, LATERNE, GLUT12, BUEHNE = (.150, 1.195, .235), (.10, 1.18, .50), (.20, 1.12, .686), (-.20, 1.18, .38), (-.218, 1.19, .625), (0, .5, .555), (.331, 1.05, .66), (0., .42, .080), (-.05, 1.18, .70), (0, .76, .665), (.05, 1.19, .24), (0, 1.0, .42)
def feb(tau):
    """Februar läuft über die Nahtstelle: tau = t im Einstieg, tau = t − 85,10 im Schluss"""
    return bahn([(-.75, (-.47, -.42, .270), SONNE2, (.50, .86)), (0., (-.395, -.24, .216), SONNE2, (.49, .83)), (.69, (-.06, .44, .245), SONNE2, (.50, .84))])
_feb = feb(0); ZF = .8                                            # Miniaturzeit in Bild 0
AUFTRITTE = {}
def dazu(*a, **q): AUFTRITTE.update(auftritte(*a, **q))
T = lambda a, b: (TC[a] - W, TC[b] + W + .02)
dazu('feb', 'm02_februar', 0., TC['mrz'] + W + .02, _feb, lambda t: ZF + t, SONNE2, TC['mrz'] - W)
def st(x, szene, nach, P, m0, mitte, **q):
    a, b = T(x, nach); dazu(x, szene, a, b, bahn([(a + u * (b - a), *p) for u, *p in P]), lambda t: m0 + t - a, mitte, TC[nach] - W, **q)
st('mrz', 'm03_maerz', 'apr', [(0, (0, -1.0, .64), HIMMEL3, (.60, .62)), (1, (.10, -.08, .44), HIMMEL3, (.50, .70))], 1.0, HIMMEL3)
st('apr', 'm04_april', 'mai', [(0, (.0, -.42, .63), ERDE, (.77, .80)), (1, (.16, .40, .72), ERDE, (.55, .82))], .8, ERDE)
st('mai', 'm05_mai', 'jun', [(0, (.29, -.40, .245), SONNE5, (.34, .65)), (1, (.10, .18, .33), SONNE5, (.42, .72))], 1.0, SONNE5)
st('jun', 'm06_juni', 'jul', [(0, (.20, -.72, .62), SONNE6, (.34, .72)), (1, (-.10, .12, .62), SONNE6, (.44, .75))], 1.6, SONNE6)
st('jul', 'm07_juli', 'aug', [(0, (.03, -.62, .60), KUGEL, (.44, .75)), (.35, (.045, -.38, .605), KUGEL, (.42, .74)), (1, (.16, .12, .61), FLUT, (.55, .66))], 1.6, FLUT)
st('aug', 'm08_august', 'sep', [(0, (.02, -.74, .70), KREIS, (.5, 1.22)), (1, (.0, -.12, .46), KREIS, (.5, 1.05))], 1.0, KREIS, normale=(0, -.114, .993))
st('sep', 'm09_september', 'nov', [(0, (-.02, -1.05, .69), FENSTER, (.46, .66)), (.4, (-.02, -.62, .70), FENSTER, (.47, .70)), (1, (-.045, .60, .71), FENSTER, (.50, .85))], 1.0, FENSTER, weg=())
st('nov', 'm11_november', 'dez', [(0, (0, -1.05, .57), LATERNE, (.50, .62)), (1, (.02, .10, .62), LATERNE, (.50, .72))], .7, LATERNE)
st('dez', 'm12_dezember', 'okt', [(0, (.01, -.72, .40), GLUT12, (.58, 1.14)), (1, (.02, .02, .325), GLUT12, (.52, .98))], 1.2, GLUT12)
# Oktober: brennt bis „vergessen“, dann flackern die Lichter aus
def _aus(t): d = t - AUS; return 1. if d < 0 else lerp(.055, 1., .20 if d < .04 else .55 if d < .09 else .22 * (1 - cl((d - .09) / .18)))
dazu('okt', 'm10_oktober', TC['okt'] - W, 5.60, bahn([(4.29, (-.045, -.48, .565), BUEHNE, (.50, .86)), (5.04, (-.02, -.20, .535), BUEHNE, (.50, .82)), (5.60, (-.012, -.12, .525), BUEHNE, (.50, .81))]), lambda t: 1.2 + t - 4.29, licht=_aus)
# Januar: im Dunkeln geht erst der Suchscheinwerfer an, dann die Stadt
def _jan(t, b):
    from direkt import blickauf
    k = (1 - auslauf((t - 5.30) / (AB[1] - 5.30), 3)); return (b[0] + (b[0] * 0) + _v((-.01, -.20, .01), k),) + tuple(b[1:])
def _v(v, k):
    from direkt import Vector; return Vector(v) * k
def _schein(t): d = t - AN; return 0. if d < 0 else .8 if d < .04 else .25 if d < .08 else .9 if d < .14 else 1.
def _stadt(t): return .035 + .965 * ss(AN + .12, 6.30, t) ** 1.3
def _licht1(m):
    """Suchscheinwerfer (Lampe, Kegel, Lichthof) unabhängig von der übrigen Stadt schalten"""
    nah = ('m01_kegel', 'm01_suchhof'); G = [g for g in m._glut if any(q in g[0].id_data.name or any(q in x.name for x in _mat(g[0].id_data)) for q in nah)]; l = m._lampen[0]
    def stell(t):
        for g in G: g[0].default_value = g[1] * _schein(t)
        l[0].energy = l[1] * _schein(t)
    return stell
def _mat(nt):
    from direkt import bpy; return [x for x in bpy.data.materials if x.node_tree == nt]
AUFTRITTE['jan'] = dict(szene='m01_januar', von=5.30, bis=AB[1], kam=_jan, zeit=lambda t: t - 6.05, licht=_stadt, bau=_licht1)
# Aussehen der zehn Öffnungen: Farbe des Lichts, Radius am Anfang und Ende …
TOR = dict(mrz=('feb', dict(farbe=(1, .94, .80), r0=.024, r1=.95)), apr=('mrz', dict(farbe=(.90, .96, 1.), r0=.0, r1=1.1)), mai=('apr', dict(farbe=(.80, .90, 1.), r0=.0, r1=.85)), jun=('mai', dict(farbe=(1, .95, .84), r0=.0, r1=1.0)),
           jul=('jun', dict(farbe=(1, .97, .90), r0=.11, r1=1.15)), aug=('jul', dict(farbe=(1, .98, .93), r0=.02, r1=1.1)), sep=('aug', dict(farbe=(1, .98, .94), r0=.10, r1=1.0)), nov=('sep', dict(farbe=(1, .98, .93), r0=.02, r1=.8)),
           dez=('nov', dict(farbe=(1, .62, .48), r0=.01, r1=.7, hof=.4)), okt=('dez', dict(farbe=(1, .72, .42), r0=.01, r1=1.0, hof=.5)))
FOLGE = ['feb'] + list(TC)
def misch(t, hol, w):
    for i, n in enumerate(TC):
        c = TC[n]
        if t < c - W: return hol(FOLGE[i], t)
        if t < c + W: a, q = TOR[n]; return oeffne(hol(a, t), hol(n, t), hol(a + '_m', t), (t - c + W) / (2 * W), **q)
    if t < 5.34: return hol('okt', t)
    if t < 5.58: return blende(hol('okt', t), hol('jan', t), ss(5.34, 5.56, t))
    return hol('jan', t)
