# Wappen und Kalender der Stationen: beide springen ohne Schlitz aus dem Boden auf (wachsen aus dem Fußpunkt, federn einmal nach) und verschwinden ebenso. Bausteine aus wappen.py. bauen() → R (setze, mov, vals)
import sys, types; sys.dont_write_bytecode = True; import plan, wappen as W
from plan import L, WAPPEN, KALENDER, WTAB, KTAB, DATUM, AN, REIHE
from wappen import *
GW, GK = .84, 1.12                                                  # Größe von Wappen und Kalender gegenüber dem Baustein
PLATZ = [(k, x, y, .06) for k, (x, y, z) in WAPPEN.items()] + [(k, x + q, y, .11) for k, (x, y, z) in KALENDER.items() for q in (-.05, .05)] + [(k, x, y - .40, .27) for x, y in plan.STATION.values() for k in REIHE]          # keine Bäume unter Untertitel und Quelle
def feder(x, w=15., d=9.5):
    """0 → 1, schnell, mit einem kleinen Überschwingen (rund 4 %)"""
    if x <= 0: return 0.
    return 1 - math.exp(-d * x) * (math.cos(w * x * .62) + d / (w * .62) * math.sin(w * .62 * x))
def auf(F, t, zu=.26):
    """Größe 0 … 1 aus den Fenstern F"""
    for a, z in F:
        if a < t < z + zu: return feder(t - a) * (1 - s5(z, z + zu, t))
    return 0.
def fussplatte():
    b = Bau('wfuss'); m = messing(); b.dreh([(.046, -.002), (.046, .0045), (.0445, .0062), (.042, .0070), (.016, .0085), (.0095, .0115), (.0080, .016), (.0080, .026)], (0, 0, 0), m, 56); return b.netz()
def zeige(o, x, y, z, g, s):
    """Ort und Größe; ganz klein = weit unter der Karte abgelegt"""
    if s < .004: o.location, o.scale = (x, y, -9.), (1e-3,) * 3
    else: o.location, o.scale = (x, y, z), (g * s,) * 3
def bauen():
    R = types.SimpleNamespace(mov=[], vals=[]); fu = fussplatte(); WP, KA_ = [], []
    for k in REIHE:
        e = empty('wort_' + k); f = link(bpy.data.objects.new('wfuss_' + k, fu)); f.parent = e; s, g = W.schild(k); s.parent = e; s.data.transform(Matrix.Translation((0, 0, -ZG))); [c.data.transform(Matrix.Translation((0, 0, -ZG))) for c in s.children]; s.location = (0, 0, ZG); s.rotation_mode = 'XYZ'; WP.append((k, e, s, g)); R.mov += [e, s]; R.vals.append((g, 'default_value'))
        q = W.kalender(k); KA_.append(q); R.mov += [q.e, *[o for o, _ in q.bl]]; R.vals += [(s_, 'value') for _, S in q.bl for s_ in S] + [(q.stift, 'default_value')]
        for i, o in enumerate(q.pappe): o.rotation_euler = ((-ALF, ALF)[i], 0, 0)
    H = (LEG + .0045) * math.cos(ALF) + .0028
    def blaetter(k, n, t):
        """[(Winkel, Biegung) je Blatt], Wippen, Stift"""
        a, z = KTAB[k]; D0 = DATUM[k]; E = D0 + .10; T0 = a + .30; st = (E - TB - T0) / max(1, n - 2); wi = 0.; A = []
        if E - .05 < t < E + 1.2: x = t - E + .05; wi = math.radians(.9) * math.exp(-5.5 * x) * math.sin(17 * x) * ss(0, .06, x) * (1 - ss(.9, 1.25, x))
        for i in range(n):
            p = 0. if i == n - 1 or t > z + 1. or t < a else cl((t - T0 - i * st) / TB); w, v = blaettern(p, 0); vo, hi = ALF + KEIL + (n - i) * DEL, TAU - ALF - KEIL - (i + 1) * DEL; A.append((lerp(vo, hi, w), v if 0 < p < 1 else 0.))
        return A, wi, cl((t - D0 - .16) / .42) if a < t < z + 1. else 0.
    def setze(t):
        t = t % L
        for k, e, s, g in WP:
            x, y, z = WAPPEN[k]; zeige(e, x, y, z, GW, auf(WTAB[k], t)); a = WTAB[k][-2][0] if k != 'SH' else AN['SH'] + .3; q = t - a - .06; dr = ne = 0.; gl = -1.
            if 0 < q < 2.2: hu = ss(0, .10, q) * (1 - ss(1.5, 2.2, q)); dr = math.radians(11) * math.exp(-1.9 * q) * math.sin(TAU * q / .95) * hu; ne = math.radians(2.6) * math.exp(-2.2 * q) * math.sin(TAU * q / .72) * hu
            if .15 < q < 1.15: gl = lerp(-.27, .27, ss(.15, 1.15, q))
            s.rotation_euler = (-ne, 0, dr); g.default_value = gl
        for q in KA_:
            x, y, z = KALENDER[q.k]; s_ = auf([KTAB[q.k]], t); zeige(q.e, x, y, z + H * GK * s_, GK, s_); B, wi, st = blaetter(q.k, q.n, t); q.e.rotation_euler = (wi, 0, 0); q.stift.default_value = st
            for (o, (vor, nach)), (w, v) in zip(q.bl, B): o.rotation_euler = (-w, 0, 0); vor.value = max(0., v); nach.value = max(0., -v)
    R.setze = setze; R.wappen, R.kalender = WP, KA_; setze(0.); return R
