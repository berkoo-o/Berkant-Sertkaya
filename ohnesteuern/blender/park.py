"""Kleiner Park auf den Rasenflächen links und rechts vom Platz der Staatskasse: geschwungene Kieswege, Teich mit Enten und Schilf, Beete, Bänke, Laternen, Bäume, Picknick.
belegt(x, y) sagt stadt.py, wo keine Grashalme wachsen (Wege, Teich, Beete)."""
from umfeld import *
WEGE = (((-5.5, -15.0), (-6.2, -18.2), (-9.4, -21.0), (-9.6, -24.6), (-6.0, -27.6), (-.8, -28.6), (4.0, -28.0), (7.5, -28.4)), ((-9.4, -21.6), (-13.8, -21.6), (-19.6, -23.4)), ((-6.0, -27.8), (-7.0, -31.2), (-9.4, -36.2)),
        ((28.5, -28.4), (33.0, -28.2), (38.5, -25.6), (43.0, -25.4), (47.4, -28.0), (55.6, -28.6)), ((40.6, -25.4), (41.4, -20.6), (41.0, -15.0)))
B2 = 1.05                                       # halbe Wegbreite
TEICH = (-14.6, -29.2, 3.9, 2.7)                # Mitte, Halbachsen
BEETE = ((-3.2, -.2, -24.2, -21.6), (1.6, 4.8, -24.6, -22.2), (-14.4, -11.4, -19.4, -17.6), (32.0, 35.2, -24.6, -22.4), (45.4, 48.8, -23.8, -21.4))
def _glatt(P, n=14):
    """weiche Kurve durch die Punkte (Catmull-Rom)"""
    Q = [Vector(p) for p in P]; Q = [Q[0] * 2 - Q[1]] + Q + [Q[-1] * 2 - Q[-2]]; O = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n): t = k / n; O.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return O + [Q[-2]]
KURVEN = [_glatt(w) for w in WEGE]; _K = [np.array([tuple(p) for p in k]) for k in KURVEN]
def _teichrand(a): return 1 + .10 * math.sin(2 * a + .6) + .06 * math.sin(3 * a + 2.)
def belegt(x, y):
    if y > -14.9: return False
    if any((np.hypot(k[:, 0] - x, k[:, 1] - y)).min() < B2 + .10 for k in _K): return True
    u, v = (x - TEICH[0]) / TEICH[2], (y - TEICH[1]) / TEICH[3]
    if math.hypot(u, v) < 1.16 * _teichrand(math.atan2(v, u)): return True
    return any(a - .05 < x < b + .05 and c - .05 < y < d + .05 for a, b, c, d in BEETE)
class Teil:
    def __init__(s, S):
        import g_krankenhaus as KH
        r = random.Random(12); kies_ = platten('#d2c3a2', '#b9a884', .05, .05, .5, .9, .004, .35); stein = beton('#bdb5a5', False); n = Netz('weg')
        for K in KURVEN:      # Weg mit leichter Wölbung und Stahlkante
            L, R_ = [], []
            for i, p in enumerate(K): d = (K[min(i + 1, len(K) - 1)] - K[max(i - 1, 0)]).normalized(); q = Vector((-d.y, d.x)); L.append(p + q * B2); R_.append(p - q * B2)
            for i in range(len(K) - 1):
                a, b, m, o = (Vector((*K[i], -.004)), Vector((*K[i + 1], -.004)), [Vector((*v, -.020)) for v in (L[i], L[i + 1])], [Vector((*v, -.020)) for v in (R_[i], R_[i + 1])]); n.flach([m[0], a, b, m[1]], kies_); n.flach([a, o[0], o[1], b], kies_)
            ka = farbe('#7c7f7a', .5, .5)
            for V in (L, R_): n.zug([(v.x, v.y, -.022) for v in V[::3] + V[-1:]], .022, ka, 6)
        fest(n)
        # Teich: Ufersteine, Wasser, Seerosen, Schilf, Enten
        x0, y0, a_, b_ = TEICH; rand = lambda w, f: (x0 + math.cos(w) * a_ * f * _teichrand(w), y0 + math.sin(w) * b_ * f * _teichrand(w)); n = Netz('teich'); wa = farbe('#4f7f86', .04, 0, 1., .02); m = 72
        n.flach([Vector((*rand(TAU * i / m, 1.02), -.012)) for i in range(m)], wa)
        for i in range(64):
            w = TAU * i / 64 + r.uniform(-.02, .02); p = rand(w, 1.08 + r.uniform(-.02, .04)); g = r.uniform(.16, .30); n.box((g * 1.5, g, .16 + g * .3), (p[0], p[1], .0), stein, .05, (r.uniform(-.15, .15), r.uniform(-.15, .15), w + math.pi / 2 + r.uniform(-.3, .3)))
        gr = farbe('#5f8a45', .55); ro = farbe('#f3e6ea', .5)
        for i in range(16):
            w, f = r.uniform(2.2, 4.4), r.uniform(.45, .88); p = rand(w, f); q = r.uniform(.13, .24); n.dreh([(0, .0), (q, .002), (q, .008), (0, .010)], (p[0], p[1], -.006), gr, 14)
            if i % 4 == 0: n.dreh([(0, .0), (.05, .02), (.09, .07), (.05, .09), (0, .06)], (p[0], p[1], .004), ro, 10)
        fest(n); h_ = bpy.data.materials['halm']; sch = buschel_netz(21, 26, .95, h_)
        for i in range(26): w = r.uniform(.2, 2.0) if i < 17 else r.uniform(4.6, 5.6); p = rand(w, r.uniform(.92, 1.12)); kopie(sch, (p[0], p[1], -.03), r.random() * TAU, r.uniform(.7, 1.25), name='schilf')
        for x, y, w, k in ((-14.0, -29.8, .5, 0), (-13.3, -30.3, .7, 1), (-15.8, -28.4, 2.6, 0), (-13.1, -29.6, .4, 1)): s._ente(x, y, w, k)
        # Beete mit niedriger Steinkante
        for i, (a, b, c, d) in enumerate(BEETE): KH.beet(a, b, c, d, -.03, 30 + i, .34, (('#f4efe2', '#f0c63a', '#8e78c0', '#e59a62'), ('#f4efe2', '#8e78c0', '#b9a4dd'), ('#f0c63a', '#f4efe2', '#e59a62'))[i % 3], rand=(beton('#cfc7b6', False), .26))
        # Bänke, Laternen, Eimer am Weg
        la = laterne_netz(3.6); setort(la)
        for x, y, w in ((-11.7, -20.1, math.pi), (-7.6, -25.0, -1.1), (.6, -30.2, math.pi), (36.6, -24.6, .45), (44.4, -23.8, -.2)): fest(bank_netz(), (x, y, -.03), w)
        for x, y, w in ((-8.0, -19.0, .6), (-3.6, -30.0, math.pi), (4.9, -26.5, 0.), (31.4, -30.0, math.pi), (39.4, -22.6, 1.2), (50.6, -26.9, 0.)): o = link(bpy.data.objects.new('laterne', la)); o.location = (x, y, -.03); o.rotation_euler = (0, 0, w)
        fest(eimer_netz(), (-13.1, -20.2, -.03)); fest(eimer_netz(), (1.9, -30.1, -.03)); fest(eimer_netz(), (38.0, -24.0, -.03))
        # Picknick: Decke, Korb, zwei Leute auf der Bank daneben
        n = Netz('decke'); w1, w2 = farbe('#e9e2d0', .9), farbe('#5d86a3', .9)
        for i in range(6):
            for j in range(5): n.box((.36, .36, .012), (-.9 + i * .36, -.72 + j * .36, .006), w1 if (i + j) % 2 else w2)
        ko = holz('#b98a4e', '#8a6232', 0); n.box((.46, .30, .24), (.35, .25, .14), ko, .03); n.zug([(.35, .11, .24), (.35, .13, .46), (.35, .37, .46), (.35, .39, .24)], .016, ko, 8); n.dreh([(0, 0), (.15, 0), (.17, .03), (0, .02)], (-.35, -.2, .012), farbe('#f3f1ea', .3), 20); n.dreh([(0, 0), (.04, 0), (.045, .16), (.018, .22), (.018, .27), (0, .27)], (.0, .42, .012), farbe('#5f8a55', .1, 0, .6), 14); fest(n, (-1.6, -32.4, -.01), .35)
        for p, l, x, y, w in (('p3', 'sitzt', -11.4, -20.14, math.pi), ('p8', 'sitzt', -12.1, -20.14, math.pi), ('p5', 'sitzt', .3, -30.24, math.pi), ('p1', 'steht2', -2.9, -31.6, .9), ('p6', 'handy', -8.9, -26.3, 2.2), ('p2', 'sitzt', 36.5, -24.64, .45), ('p9', 'schaut', 46.9, -26.6, -2.4)): o = figuren.mensch(p, l, (x, y, -.03 if l == 'sitzt' else -.005), w); o.name = 'park_' + o.name
        for x, y, w in ((-2.2, -33.0, .7), (-.7, -32.1, -2.3)): o = figuren.mensch('k1' if w > 0 else 'k3', 'steht', (x + .9, y - .5, -.03), w); o.name = 'park_kind'
        # Bäume: hoch nur dort, wo sie weder Theater noch Rathaus verdecken
        B = S._baeume()
        for x, y, i, q in ((-17.2, -18.4, 1, .72), (-18., -33.4, 0, .84), (-12.6, -24.6, 2, .60), (-2.6, -26.0, 1, .52), (-4.4, -34.0, 0, .66), (4.2, -33.4, 1, .60), (5.2, -20.2, 2, .46), (30.8, -33.6, 1, .66), (37.0, -31.8, 0, .72), (44.0, -32.6, 2, .74), (52.4, -32.8, 0, .80), (51.6, -23.2, 1, .72), (36.8, -20.0, 1, .50), (54., -17.6, 2, .60)): kopie(B[i], (x, y, -.03), r.random() * TAU, q, name='baum')
    def _ente(s, x, y, w, k):
        """schwimmende Stockente: Erpel (k = 0) oder graubraunes Weibchen"""
        n = Netz('ente'); ko = farbe('#d9d6cc' if k == 0 else '#9a7f5c', .7); kp = farbe('#2f5b46' if k == 0 else '#8a7050', .4, 0, .3); sn = farbe('#d9a43a', .5); hi = farbe('#3b3733' if k == 0 else '#6f5a40', .7)
        n.dreh([(0, -.24), (.07, -.20), (.115, -.06), (.11, .08), (.06, .20), (0, .25)], (0, 0, .05), ko, 16); n.box((.10, .12, .05), (0, .22, .10), hi, .02, (.5, 0, 0)); n.zyl((0, -.15, .08), (0, -.19, .22), .035, kp, 10); n.dreh([(0, -.05), (.04, -.03), (.052, 0), (.04, .035), (0, .05)], (0, -.20, .24), kp, 12); n.box((.035, .07, .014), (0, -.275, .232), sn, .005)
        o = fest(n, (x, y, 0.), w)
        return o
    def pose(s, t, cam): pass
