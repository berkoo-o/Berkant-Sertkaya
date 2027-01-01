# Juli → August (Kerzen für das Opfer des Anschlags → Flughafen bei Nacht): Die Schärfe der Kamera wandert ganz nach vorn, aus den Flammen werden weiche Lichtkreise. Dieselben Kreise gleiten ein kleines Stück
# weiter und sind die Lichter des Flughafens; die Schärfe kommt auf der Drohne zurück. Der Hintergrund ist die echte Unschärfe aus Blender (Blende 2,4, Schärfepunkt kurz vor der Linse), die Lichtkreise rechnet misch()
# nach derselben Linsenformel, weil winzige helle Punkte in der Unschärfe sonst rauschen und flackern.
from ueb import *
AB = (50.45, 51.60); MITTE = 50.99; S0, S1 = 50.87, 51.11                     # in MITTE ist die Unschärfe am größten; S0 … S1: das eine unscharfe Bild geht in das andere über
CM = .190                                                                      # Durchmesser der Lichtkreise in MITTE (Bildbreiten)
LINSE = 43.5; F43 = LINSE / 36 * 16 / 9                                        # Bildbreiten je Steigung 1
A_ = LINSE / 2400.                                                             # Öffnung der Linse bei Blende 2,4

# ---------- Kamera (reine Zahlen, damit misch ohne Blender dieselben Werte hat) ----------
def _auf(t): return ss(AB[0] + .01, MITTE, t) ** 1.15                          # Unschärfe der Kerzen 0 … 1
def _zu(t): return 1 - ss(MITTE, 51.45, t)                                     # Unschärfe des Flughafens 1 … 0
def _nah_a(t):
    q = t - P.M['m07b_kerzen'][1]; s = 5.5 * math.tanh((q - 2.5) / 5.5); return [v * .6 for v in (.023 * s, -.375 + .016 * s, .312 - .002 * s)], [v * .6 for v in (.004 * s, .95, .048)]
def _nah_b(t):
    q = t - P.M['m08_august'][1]; f = 6 * math.tanh(q / 6); return [.026 - .008 * f, -.775 + .020 * f, .708 - .004 * f], [.004, .60, .218]
def _vor_a(t): x = cl((t - AB[0]) / (S1 - AB[0])); return .050 * x ** 2.4       # ruhig auf die Kerzen zu
def _vor_b(t): x = cl((AB[1] - t) / (AB[1] - S0)); return -.060 * x ** 2.4      # dieselbe Bewegung läuft auf dem Vorfeld aus
def _schiebe(pz, weg):
    p, z = np.array(pz[0], float), np.array(pz[1], float); v = (z - p) / np.linalg.norm(z - p); return p + v * weg, v
def _blick_a(t): return _schiebe(_nah_a(t), _vor_a(t))
def _blick_b(t):
    """etwas weiter hinten, dafür ein wenig nach oben geneigt: die vordere Kante des Vorfelds bleibt dort, wo sie im fertigen Video liegt"""
    q = _schiebe(_nah_b(t), 0.); p, v = _schiebe(_nah_b(t), _vor_b(t)); ziel = _ort(q, KANTE)[1]
    for _ in range(12):
        e = _ort((p, v), KANTE)[1] - ziel; o = np.cross(np.cross(v, (0, 0, 1.)), v); v = v - o / np.linalg.norm(o) * (-e) / F43 * .6; v = v / np.linalg.norm(v)
    return p, v
KANTE = (.02, .030, .0)
def _schaerfe_a(t): b = .6025; return 1 / b + _auf(t) * CM / (F43 * A_)         # Kehrwert der Schärfeweite
def _schaerfe_b(t): return lerp(1 / 1.31, 1 / .75, ss(51.42, AB[1], t)) + _zu(t) * CM / (F43 * A_)
def _blende_b(t): return 2.4 * (24 / 2.4) ** ss(51.25, AB[1], t)
def _ort(blick, pkt):
    p, v = blick; r = np.cross(v, (0, 0, 1.)); r /= np.linalg.norm(r); o = np.cross(r, v); d = np.array(pkt, float) - p; e = d @ v; return .5 + d @ r / e * F43, HB / 2 - d @ o / e * F43, e

def _kam_a(t, b):
    from direkt import blickauf
    if t <= AB[0] + 1e-6: return b
    p, v = _schiebe((list(b[0]), list(b[0] + b[1])), _vor_a(t)); k = 1 / (1 / b[5] + _auf(t) * CM / (F43 * A_)); return blickauf(b, ort_=p, scharf=float(k))
def _kam_b(t, b):
    from direkt import blickauf
    p, v = _blick_b(t); return blickauf(b, ort_=p, ziel=p + v, blende=_blende_b(t), scharf=float(1 / _schaerfe_b(t)))

# ---------- kleine helle Dinge gehen in der Unschärfe an misch() über ----------
def _kreis_a(t): return CM * _auf(t)
def _kreis_b(t): return CM * _zu(t) * 2.4 / _blende_b(t)
def _an_a(t): return ss(.030, .070, _kreis_a(t))                                # 0 = Flammen aus Blender, 1 = Lichtkreise aus misch()
def _an_b(t): return ss(.018, .060, _kreis_b(t))
def _bau_a(m):
    F = [o for o in m.mov if o.name.startswith('m07b_flamme')]
    def stell(t):
        k = max(1e-3, math.sqrt(max(0., 1 - _an_a(t))))
        for o in F: o.scale = tuple(x * k for x in o.scale)
    return stell
LAMPEN_B = ('flut', 'hallenlicht', 'hof', 'hofrot', 'hofblau0', 'hofblau1', 'hofschein', 'hofwarn', 'scheinwerfer', 'rueck', 'blau0', 'blau1', 'warnlicht', 'lage', 'akku', 'hindernis', 'rollfeuer')
def _bau_b(m):
    import bpy
    T = {bpy.data.materials[k].node_tree for k in ('m08_' + x for x in LAMPEN_B) if k in bpy.data.materials}; G = [g[0] for g in m._glut if g[0].id_data in T]
    def stell(t):
        k = 1 - _an_b(t)
        for g in G: g.default_value *= k
    return stell
def _licht_b(t): return lerp(.22, 1., ss(50.95, 51.46, t))
AUFTRITTE = {'a': dict(szene='m07b_kerzen', von=AB[0], bis=S1, kam=_kam_a, bau=_bau_a), 'b': dict(szene='m08_august', von=S0, bis=AB[1], kam=_kam_b, bau=_bau_b, licht=_licht_b)}

# ---------- Lichtkreise ----------
W1, W2, GELB, ROT_, BLAU, WEISS, KALT, GRUEN = (1., .56, .20), (1., .62, .27), (1., .70, .36), (1., .10, .05), (.10, .30, 1.), (.86, .92, 1.), (.72, .84, 1.), (.55, 1., .70)
# (Flamme im Fach, Stärke, Farbe) → (Licht des Flughafens im Fach, Stärke, Farbe, eigene Größe, bleibt sichtbar); None = kommt neu dazu oder geht einfach aus
PAARE = [((-.105, .6706, .1547), 1.0, W1, (-.215, 1.146, .292), .50, GELB, .012, 1), ((-.0292, .4392, .1135), 1.1, W2, (-.090, 1.146, .292), .50, GELB, .012, 1), ((-.0058, .9103, .1306), .85, W1, (.035, 1.146, .292), .30, GELB, .012, 0),
    ((.0658, .5175, .1372), 1.05, W2, (.168, .844, .304), 1.2, BLAU, .020, 1), ((.1301, .6705, .0887), .95, W1, (.222, .813, .300), 1.1, BLAU, .020, 1), ((.1993, .9106, .1128), .85, W1, (.371, 1.057, .320), .25, WEISS, .010, 0),
    ((-.1473, .7786, .1054), .90, W1, (-.190, .966, .268), .35, W2, .020, 0), ((.0142, .4960, .0830), 1.05, W2, (.050, .925, .146), .40, BLAU, .008, 0), ((.0446, .3822, .0495), .75, ROT_, (.077, .725, .172), .80, KALT, .014, 1),
    ((-.0287, .3436, .0377), .95, W2, (-.037, .430, .154), .85, ROT_, .010, 1), ((.1118, .5898, .0423), .60, W1, (.152, .682, .167), .80, KALT, .014, 1), ((.0770, .3438, .0183), .80, W2, None, 0., W2, .01, 0),
    ((-.0648, .3827, .0190), .80, W2, None, 0., W2, .01, 0), ((.0122, .3254, .0193), .80, W2, (.035, .441, .181), .35, GRUEN, .008, 1), ((-.0898, .8026, .0582), .80, W1, (-.020, .900, .144), .30, BLAU, .008, 0),
    (None, 0., KALT, (-.300, .752, .742), 2.4, WEISS, .036, 1), (None, 0., ROT_, (.340, 1.092, .752), .70, ROT_, .008, 1)]
def _u(t, i): d = .05 * math.sin(2.4 * i + .7); return s5(50.80 + d * .5, 51.29 + d * .4, t)                                # Weg von der Flamme zum Licht
def _blaulicht(t, i): return (.5 + .5 * math.cos((t - P.M['m08_august'][1]) * 2 * math.pi / 1.9 - .5 + i)) ** 3
def kreise(t, w):
    """Licht der Kreise in Lichtwerten (h, w, 3)"""
    h = round(w * HB); S = np.zeros((h, w, 3), np.float32); k = _an_a(t) if t < MITTE else _an_b(t)
    if k <= 0: return S
    c = _kreis_a(t) if t < MITTE else _kreis_b(t); ba, bb = _blick_a(t), _blick_b(t)
    for i, (fa, sa, ca, fb, sb, cb, gr, bleibt) in enumerate(PAARE):
        u = _u(t, i); xa = _ort(ba, fa) if fa else None; xb = _ort(bb, fb) if fb else None
        if xa is None: x, y = xb[:2]
        elif xb is None: x, y = xa[:2]
        else: x, y = lerp(xa[0], xb[0], u), lerp(xa[1], xb[1], u)
        ta = (1 / .17 - 1 / xa[2]) / (1 / .17 - 1 / .7) if xa else 1.; tb = (1 / .2 - 1 / xb[2]) / (1 / .2 - 1 / 1.6) if xb else 1.; r0 = lerp(.0075, gr, u)
        R = math.hypot(.5 * c * lerp(ta, tb, u), r0); flack = 1 + .05 * math.sin(11.3 * t + 2.1 * i) + .04 * math.sin(17.9 * t + 1.3 * i)
        st = lerp(sa * flack, sb * ((.30 + .70 * _blaulicht(t, i - 3)) if i in (3, 4) else 1.), u) * k
        if not bleibt: st *= 1 - ss(51.06, 51.32, t)
        if st < 1e-3: continue
        f = np.array(ca, np.float32) * (1 - u) + np.array(cb, np.float32) * u; st *= .50 * (.5 * CM / R) ** 1.25; q = R * 1.25 + 2 / w; x0, x1, y0, y1 = max(0, int((x - q) * w)), min(w, int((x + q) * w) + 2), max(0, int((y - q) * w)), min(h, int((y + q) * w) + 2)
        if x0 >= x1 or y0 >= y1: continue
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); d = np.hypot((X + .5) / w - x, (Y + .5) / w - y) / R; rand = max(.10, 1.2 / (R * w)); a = np.clip((1 + rand / 2 - d) / rand, 0, 1); a = a * a * (3 - 2 * a) * (.86 + .22 * np.clip(d, 0, 1) ** 5)
        S[y0:y1, x0:x1] += (a * st)[..., None] * f
    return S
def misch(t, hol, w):
    b = hol('a', t) if t < S0 else hol('b', t) if t >= S1 else blende(hol('a', t), hol('b', t), s5(S0, S1, t))
    S = kreise(t, w)
    if S.max() <= 0: return b
    l = lin(b); S = 1 - np.exp(-S); return sicht(1 - (1 - l) * (1 - S))
