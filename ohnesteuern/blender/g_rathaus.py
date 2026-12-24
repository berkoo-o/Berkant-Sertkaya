"""Rathaus um 1900: Sandsteinarkaden, zwei verputzte Obergeschosse, Mittelrisalit mit Portal und Balkon, Walmdach in Schiefer, vorgestellter Uhrturm mit Glockengeschoss und Kupferhelm.
Einsturz: Die unteren Turmgeschosse brechen nach vorn weg, der obere Turm sinkt fast senkrecht nach wie ein Fernrohr, das vordere Zifferblatt fällt als ganze Scheibe auf den Platz,
rechts der Mitte klappt die Fassade weg und gibt Ratssaal und Archiv frei; beide Flügel bleiben stehen, Papier weht aus dem Archiv."""
from umfeld import *
import stk
STOSS.update(gaube=(5,), glocke=(0, 3), leuchter=(0, 3), frei=(19,), balkon=(3,), mast=(5,))
# gelöste Schieferfelder (Gruppe kugel) stoßen an Mauern, Decken und Möbel; Nachbarfelder greifen verzahnt ineinander und würden sich wegdrücken, deshalb bekommen sie in hilfe() vier verschiedene Nummern
_S = (9, 10, 11, 12); STOSS.update(kugel=(9,), decke=(0, 1, 2, 3, 4, 5) + _S, moebel=(0, 3, 4) + _S, wand=(0, 1, 2, 3, 4) + _S, saeule=(0, 1, 2, 3, 4) + _S, dach=(0, 1, 2, 3, 4) + _S)
STOSS.update(giebel=(0, 2, 3, 4), attika=(0, 2, 3, 4))          # Turmmauern (Gruppe giebel) und Brüstung stehen in den Aussparungen der Schieferfelder: kein Stoß mit deren Hülle
X0, X1, Y0, Y1 = -8., 8., 0., 8.8; ZS, Z1, Z2, ZD = .30, 3.50, 6.60, 9.00; W_ = .42; DK = .24     # Oberkanten: Sockel, Decke über Arkade, Decke über Saal, Dachboden
RX, RY = 3.10, -1.0                                                                               # Mittelrisalit: halbe Breite, Vorderkante
TX, TY0, TY1, ZT, BX, ZB = 2.0, -1.0, 3.0, 13.0, 1.72, 15.7                                       # Turm: halbe Breite, vorn, hinten, Oberkante Uhrgeschoss, halbe Breite und Oberkante Glockengeschoss
YM, HD, UE = 4.4, 3.2, .42; ST = HD / YM; VC = math.hypot(YM, HD) / YM; ZZ = ZD + .24             # Walmdach: First bei y = YM, Höhe, Überstand, Steigung; ZZ = Höhe der Schieferebene über der Wandflucht
TS, A_, TF, TU = .42, 4.7, 1.62, 1.02                                                              # Turm sinkt ab TS mit A_ m/s², fällt ab TF frei; das Zifferblatt löst sich bei TU
STEIN = lambda: beton('#c9a97f', False); QUADER = lambda: quaderstein('#ba9b71', '#6f5a40', .82, .40); PUTZ = lambda: putz('#f5e2b0', .35); SCHIEFER = lambda: ziegelton('#5c666f', .34, .10); ZINK = lambda: farbe('#89939a', .4, .7)
def kupfer(c='#74a896'):
    """Patinakupfer mit Schlieren und braunen Stellen"""
    def f(nt, b): o = ort(nt); k = _misch(nt, _rau(nt, o, 1.1, 5, .3, .7), c, dunkler(c, .72)); k = _mal(nt, k, _rau(nt, ort(nt, (5, 5, .35)), 1., 4, .3, .75, 1.10, .74)); nt.links.new(_misch(nt, _rau(nt, o, 1.7, 5, .60, .80, 0, .6), k, '#6d5a42'), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .25; b.inputs['Roughness'].default_value = .55; nt.links.new(_bump(nt, _rau(nt, o, 14, 4, .3, .7), .2, .01), b.inputs['Normal'])
    return G_(f'kupfer{c}', f)
GOLD = lambda: farbe('#d9a43a', .25, 1.)

# ====================================================================== Bögen, Gesimse, Schiefer
def vieleck(n, F, P, t0, t1, m):
    """Vieleck [(u, z), …] an der Wandfläche, von t0 bis t1 ausgezogen"""
    k = len(P); return n.add([F.p(u, t, z) for t in (t0, t1) for u, z in P], [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], m)
def leiste(n, F, p, q, b, t0, t1, m):
    d = Vector(q) - Vector(p); d.normalize(); e = Vector((-d.y, d.x)) * b / 2; p, q = Vector(p), Vector(q); return vieleck(n, F, [tuple(p - e), tuple(q - e), tuple(q + e), tuple(p + e)], t0, t1, m)
def bogenband(n, F, uc, zc, r0, r1, t0, t1, m, a0=0., a1=math.pi, k=18):
    V = [F.p(uc + r * math.cos(a), t, zc + r * math.sin(a)) for a in np.linspace(a0, a1, k + 1) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
    return n.add(V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(k) for j in range(4)] + [(0, 1, 2, 3), (4 * k + 3, 4 * k + 2, 4 * k + 1, 4 * k)], m)
def bo(uc, w, zu, zk): return dict(uc=uc, r=w / 2, u0=uc - w / 2, u1=uc + w / 2, zu=zu, zk=zk)
def bogenwand(H, achse, a, b, q, z0, z1, m, B, d=W_, aussen=-1, innen=None, keil=None, ring=.2, vor=.035, dicht=1., k=9):
    """Wand mit Rundbogenöffnungen B = [bo(Mitte, Breite, Unterkante, Kämpferhöhe), …]: Pfeiler, Keilsteine mit Schlussstein, Zwickel; alles konvex"""
    kern = bruchziegel(); innen = innen or farbe('#efe9dc', .85); keil = keil or STEIN(); se = {('-' if aussen > 0 else '+') + {'x': 'y', 'y': 'x'}[achse]: innen}; F = Flaeche(achse, q + aussen * d / 2, aussen); B = sorted(B, key=lambda o: o['u0']); C = [a] + [(p['u1'] + o['u0']) / 2 for p, o in zip(B, B[1:])] + [b]
    def S(u0, u1, v0, v1):
        if u1 - u0 > .01 and v1 - v0 > .01: H.quader(F.p(u0, 0, v0), F.p(u1, -d, v1), m, kern, max(1, round((u1 - u0) * (v1 - v0) * dicht + .3)), se)
    def K(P, mat, t0=0.): H.konvex(bm_konvex([F.p(u, t, z) for t in (t0, -d) for u, z in P]), mat, kern, 1, se)
    for i, o in enumerate(B):
        if i and B[i - 1]['zk'] == o['zk']: S(B[i - 1]['u1'], o['u0'], z0, o['zk'])
        else: S(C[i], o['u0'], z0, o['zk'])
        if i == len(B) - 1 or B[i + 1]['zk'] != o['zk']: S(o['u1'], C[i + 1], z0, o['zk'])
        S(o['u0'], o['u1'], z0, o['zu']); r, R, zk, uc = o['r'], o['r'] + ring, o['zk'], o['uc']; w = [math.pi - j * math.pi / k for j in range(k + 1)]; I = [(uc + r * math.cos(x), zk + r * math.sin(x)) for x in w]; A = [(uc + R * math.cos(x), zk + R * math.sin(x)) for x in w]; c = k // 2; ks = .07
        for j in range(k):
            if j == c: K([I[j], I[j + 1], A[j], A[j + 1], (A[j][0], A[j][1] + ks), (A[j + 1][0], A[j + 1][1] + ks)], keil, vor + .03)
            else: K([I[j], I[j + 1], A[j], A[j + 1]], keil, vor)
            if 0 < j < k - 1: h = ks if j == c else 0; K([(A[j][0], A[j][1] + h), (A[j + 1][0], A[j + 1][1] + h), (A[j + 1][0], z1), (A[j][0], z1)], m)
        K([(C[i], zk), A[0], A[1], (A[1][0], z1), (C[i], z1)], m); K([(C[i + 1], zk), A[k], A[k - 1], (A[k - 1][0], z1), (C[i + 1], z1)], m)
    return F
def bogenfeld(H, F, o, ra, t, ring=.42, strahlen=3):
    """halbrundes Oberlicht mit strahlenförmigen Sprossen"""
    uc, zk, r = o['uc'], o['zk'], o['r'] * .98; n = Netz('rahmen'); w = .07; bogenband(n, F, uc, zk, r - w, r, t - .07, t, ra); F.kiste(n, uc - r + .004, uc + r - .004, t - .07, t, zk, zk + w, ra, .006); bogenband(n, F, uc, zk + w * .5, r * ring - .02, r * ring + .02, t - .06, t - .01, ra, k=12)
    for i in range(1, strahlen + 1): a = math.pi * i / (strahlen + 1); leiste(n, F, (uc + r * ring * math.cos(a), zk + r * ring * math.sin(a)), (uc + (r - w * .6) * math.cos(a), zk + (r - w * .6) * math.sin(a)), .035, t - .06, t - .01, ra)
    H.teil(n, 'rahmen', 12)
    for g in H.konvex(bm_konvex([F.p(uc + (r - .03) * math.cos(a), x, zk + .03 + (r - .06) * math.sin(a)) for x in (t - .045, t - .031) for a in np.linspace(0, math.pi, 15)]), glas(), glas(), 3, None, 'glas', .8): g.visible_shadow = False
def bogenfenster(H, F, o, ra, nx=2, nz=2, reveal=.17, bank=True):
    zu, zk = o['zu'], o['zk']; q = of(o['u0'] + .004, o['u1'] - .004, zu, zk - .004, nx=nx, nz=nz, rahmen=ra, bank=bank, bankmat=STEIN()); H.oeffnung(F, q, reveal); bogenfeld(H, F, o, ra, -reveal)
def laibung(H, F, o, m, b=.2, t=.038):
    """Sandsteingewände seitlich eines Bogenfensters bis zum Kämpfer"""
    n = Netz('gewaende')
    for s, u in ((-1, o['u0']), (1, o['u1'])): F.kiste(n, min(u, u + s * b), max(u, u + s * b), .003, t, o['zu'] + .003, o['zk'] - .13, m, .006); F.kiste(n, min(u, u + s * (b + .05)), max(u, u + s * (b + .05)), .003, t + .04, o['zk'] - .125, o['zk'] - .004, m, .01)
    return H.teil(n, 'gewaende', 40)
def sims(H, F, u0, u1, z, prof, m, e0=0, e1=0, stueck=1.7):
    """Gesims mit sauber geführten Ecken: prof = [(Vorsprung, Höhe[, 'z' = Zahnschnitt])]; e0, e1 = 1: jede Schicht läuft um ihren Vorsprung über die Ecke, −1: sie hört davor auf"""
    k = max(1, round((u1 - u0) / stueck))
    for i in range(k):
        n = Netz('gesims'); a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k; zz = z
        for p in prof:
            v, h = p[:2]; a_ = a - e0 * v if i == 0 else a + .001; b_ = b + e1 * v if i == k - 1 else b - .001
            if len(p) > 2:
                g = .045; F.kiste(n, a - e0 * g if i == 0 else a, b + e1 * g if i == k - 1 else b, .003, g, zz, zz + h, m); c = max(1, round((b - a) / .26)); [F.kiste(n, a + (b - a) * (j + .22) / c, a + (b - a) * (j + .78) / c, .003, v, zz + .012, zz + h, m, .006) for j in range(c)]
            else: F.kiste(n, a_, b_, .003, v, zz, zz + h, m, .006)
            zz += h
        H.teil(n, 'gesims', 60)
def eckquader(H, F, u, ri, z0, z1, m, ueber=0., hb=.36, l_=(.62, .40)):
    """Eckquader im Wechsel lang und kurz; ri = Richtung von der Ecke in die Wand (±1), ueber = läuft um die Ecke"""
    n = Netz('ecke'); k = max(1, round((z1 - z0) / hb)); h = (z1 - z0) / k
    for i in range(k): l = l_[i % 2 == 0]; p, q = u - ri * ueber, u + ri * l; F.kiste(n, min(p, q), max(p, q), .003, .042, z0 + i * h + .008, z0 + (i + 1) * h - .008, m, .012)
    return H.teil(n, 'gewaende', 50)
def verdachung(H, F, uc, z, b, m, rund=False):
    """Giebelchen über einem Fenster, dreieckig oder als Segmentbogen"""
    n = Netz('verdachung'); F.kiste(n, uc - b / 2, uc + b / 2, .003, .13, z, z + .05, m, .008); P = [(uc - b / 2, z + .05), (uc + b / 2, z + .05)] + ([(uc + b / 2 * x, z + .05 + .22 * (1 - x * x)) for x in np.linspace(.92, -.92, 9)] if rund else [(uc, z + .29)]); vieleck(n, F, P, .003, .07, m)
    if rund: Q = [(uc + b / 2 * x, z + .05 + .22 * (1 - x * x)) for x in np.linspace(1, -1, 11)]
    else: Q = [(uc + b / 2, z + .06), (uc, z + .30), (uc - b / 2, z + .06)]
    [leiste(n, F, p, q, .05, .003, .14, m) for p, q in zip(Q, Q[1:])]; return H.teil(n, 'gewaende', 35)
def _ab(P, nx, ny, d):
    """Vieleck auf die Halbebene nx·u + ny·v ≤ d kürzen"""
    A = []
    for p, q in zip(P, P[1:] + P[:1]):
        a, b = nx * p[0] + ny * p[1] - d, nx * q[0] + ny * q[1] - d
        if a <= 0: A.append(p)
        if a * b < 0: s = a / (a - b); A.append((p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s))
    return A
def schindeln(n, O, U, V, poly, m, rg, loecher=(), bw=.29, rl=.215, ber=None, schalung=None):
    """Schieferschindeln auf der Ebene O + u·U + v·V innerhalb des konvexen Vielecks poly (gegen den Uhrzeigersinn), ohne die Rechtecke loecher (u0, u1, v0, v1)"""
    O, U, V = Vector(O), Vector(U), Vector(V); N = U.cross(V); N = -N if N.z < 0 else N; u0, u1, v0, v1 = ber or (min(p[0] for p in poly), max(p[0] for p in poly), min(p[1] for p in poly), max(p[1] for p in poly)); E = [(q[1] - p[1], p[0] - q[0], (q[1] - p[1]) * p[0] + (p[0] - q[0]) * p[1]) for p, q in zip(poly, poly[1:] + poly[:1])]; X, Fl, XS, FS = [], [], [], []
    for j in range(int(math.floor(v0 / rl + 1e-6)), int(math.ceil(v1 / rl - 1e-6))):
        for i in range(int(math.floor(u0 / bw + 1e-6)), int(math.ceil(u1 / bw - 1e-6))):
            a = i * bw + (bw / 2 if j % 2 else 0); b = a + bw; c = j * rl; T = [[(a + .004, c), (b - .004, c), (b - .004, c + rl * 1.45), (a + .004, c + rl * 1.45)]]
            for g in loecher:
                if a >= g[1] or b <= g[0] or c >= g[3] or c + rl * 1.45 <= g[2]: continue
                N_ = []
                for P in T:
                    M_ = _ab(_ab(P, 1, 0, g[1]), -1, 0, -g[0]) if len(P) > 2 else []; N_ += [_ab(P, 1, 0, g[0]), _ab(P, -1, 0, -g[1])] + ([_ab(M_, 0, 1, g[2]), _ab(M_, 0, -1, -g[3])] if len(M_) > 2 else [])
                T = [P for P in N_ if len(P) > 2]
            q = rg.uniform(-.003, .003)
            for P in T:
                for e in E:
                    P = _ab(P, *e)
                    if len(P) < 3: break
                if len(P) < 3 or max(p[0] for p in P) - min(p[0] for p in P) < .012: continue
                k = len(X); H_ = [.026 + q - .020 * (p[1] - c) / (rl * 1.45) for p in P]; X += [tuple(O + U * p[0] + V * p[1] + N * h) for p, h in zip(P, H_)]; Fl.append(tuple(range(k, k + len(P)))); un = [t for t in range(len(P)) if abs(P[t][1] - c) < 1e-6]
                if schalung: FS.append(tuple(range(len(XS), len(XS) + len(P)))[::-1]); XS += [tuple(O + U * p[0] + V * p[1] - N * .008) for p in P]      # Unterseite: Holzschalung statt schwarzer Rückseite
                if len(un) == 2: k2 = len(X); X += [tuple(O + U * P[t][0] + V * P[t][1] + N * -.002) for t in un]; Fl.append((k + un[0], k + un[1], k2 + 1, k2))
    if Fl: n.add(X, Fl, m)
    if FS: n.add(XS, FS, schalung)
    return bool(Fl)
def schieferdach(H, O, U, V, poly, m, loecher=(), feld=(1.45, 1.29)):
    """Schieferfläche in Feldern, die einzeln abrutschen"""
    ub, vb = max(p[0] for p in poly), max(p[1] for p in poly); hz = holz('#a67c50', '#75532f', 0)
    for i in range(int(math.ceil(ub / feld[0]))):
        for j in range(int(math.ceil(vb / feld[1]))):
            n = Netz('schiefer')
            if schindeln(n, O, U, V, poly, m, H.rng, loecher, ber=(i * feld[0], (i + 1) * feld[0], j * feld[1], (j + 1) * feld[1]), schalung=hz): H.teil(n, 'ziegel', 38)['feld'] = i % 2 + 2 * (j % 2)
def rohrstueck(H, p, q, r, m, gruppe, kg=8, l=1.2, n_=14):
    p, q = Vector(p), Vector(q); k = max(1, round((q - p).length / l))
    for i in range(k): n = Netz(gruppe); n.zyl(p + (q - p) * i / k, p + (q - p) * ((i + 1) / k - .002), r, m, n_); H.teil(n, gruppe, kg)
def rinne(H, F, u0, u1, t, z):
    zi = ZINK(); k = max(1, round((u1 - u0) / 2.)); A = [(t + .085 * math.cos(a), z + .085 * math.sin(a)) for a in np.linspace(math.pi, TAU, 9)]; B = [(t + .072 * math.cos(a), z + .072 * math.sin(a)) for a in np.linspace(math.pi, TAU, 9)]
    for i in range(k):
        a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k - .004; n = Netz('rinne')
        for p, q, r, s in zip(A, A[1:], B[1:], B): V = [F.p(u, *x) for u in (a, b) for x in (p, q, r, s)]; n.add(V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], zi)
        H.teil(n, 'rinne', 6)

# ====================================================================== Schmuck und Kleinteile
def blumen(n, x0, x1, y0, y1, z, seed, h=.20, dichte=1.):
    """Blattwerk und Blüten über einem Kasten"""
    r = random.Random(seed); gr = [farbe(c, .7) for c in ('#5f8a3a', '#47702d')]; bl = [farbe(c, .6) for c in ('#e58fae', '#f6efe4', '#e9b83f', '#d9688f')]; A = (x1 - x0) * (y1 - y0)
    def blatt(p, g, m): a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); b = a.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized(); n.add([p + a * g, p + b * g * .6, p - a * g, p - b * g * .6], [(0, 1, 2, 3)], m)
    for _ in range(int(min(900, 900 * A * dichte + 40))): blatt(Vector((r.uniform(x0, x1), r.uniform(y0, y1), z + r.uniform(-.02, h * .8))), r.uniform(.03, .06), r.choice(gr))
    for _ in range(int(min(260, 260 * A * dichte + 14))): p = (r.uniform(x0, x1), r.uniform(y0, y1), z + h * r.uniform(.45, 1.05)); g = r.uniform(.05, .085); n.box((g, g, g * .7), p, r.choice(bl), g * .28, (r.random(), r.random(), r.random()))
def blumenkasten(H, F, uc, z, b, seed):
    n = Netz('kasten'); F.kiste(n, uc - b / 2, uc + b / 2, .07, .27, z - .20, z - .02, farbe('#6b4a33', .7), .012); p, q = F.p(uc - b / 2 + .03, .09, z), F.p(uc + b / 2 - .03, .25, z); blumen(n, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), z - .02, seed); return H.teil(n, 'bank', 14)
def zifferbild():
    """emailliertes Zifferblatt mit römischen Zahlen und Minutenring"""
    s = 1024; im = Image.new('RGB', (s, s), hexrgb('#f7f2e4')); d = ImageDraw.Draw(im); c = s / 2; dk = hexrgb('#22262a'); d.ellipse((14, 14, s - 14, s - 14), outline=dk, width=14); d.ellipse((74, 74, s - 74, s - 74), outline=dk, width=5)
    for i in range(60): a = i * TAU / 60; w = 15 if i % 5 == 0 else 6; d.line([(c + r * math.sin(a), c - r * math.cos(a)) for r in (c - 72, c - 24)], fill=dk, width=w)
    f = ImageFont.truetype(f'{D}/font_IT800.ttf', 128)
    for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = i * TAU / 12; q = Image.new('L', (420, 420), 0); w = [d.textlength(ch, font=f) for ch in t]; x = 210 - (sum(w) + 6 * (len(t) - 1)) * .5; e = ImageDraw.Draw(q)
        for ch, b in zip(t, w): e.text((x, 210), ch, font=f, fill=255, anchor='lm'); x += b + 6
        k = .72 if len(t) > 3 else .86; q = q.resize((round(420 * k), 420), Image.LANCZOS).rotate(-math.degrees(a), Image.BICUBIC, True); im.paste(Image.new('RGB', q.size, dk), (round(c + 348 * math.sin(a) - q.width / 2), round(c - 348 * math.cos(a) - q.height / 2)), q)
    return im
def uhr(H, F, uc, zc, r, std=10, mi=9, ab=.004):
    """große Turmuhr: Steinring, Zifferblatt, Zeiger; fällt als ganze Scheibe"""
    n = Netz('uhr'); st = STEIN(); p = lambda t: F.p(uc, t, zc); n.zyl(p(ab), p(.10), r * 1.13, st, 56); n.zyl(p(.10), p(.15), r * 1.06, GOLD(), 56); sw = farbe('#1f2326', .35, .2); ri = F.rechts
    for a, l, b, t in ((TAU * (std + mi / 60) / 12, .56, .085, .185), (TAU * mi / 60, .82, .060, .205)): s, c = ri * math.sin(a), math.cos(a); leiste(n, F, (uc - s * l * r * .2, zc - c * l * r * .2), (uc + s * l * r * .8, zc + c * l * r * .8), b * r, t - .012, t, sw); e = (uc + s * l * r, zc + c * l * r); g = (uc + s * l * r * .72, zc + c * l * r * .72); vieleck(n, F, [e, (g[0] + c * b * r * 1.2, g[1] - s * b * r * 1.2), (g[0] - c * b * r * 1.2, g[1] + s * b * r * 1.2)], t - .012, t, sw)
    n.zyl(p(.15), p(.225), .07 * r, farbe('#e01e2b', .4), 18); o = H.teil(n, 'uhr', 260); k = 64; me = bpy.data.meshes.new('ziffern'); W = [(math.cos(TAU * i / k), math.sin(TAU * i / k)) for i in range(k)]; me.from_pydata([F.p(uc + ri * a * r, .154, zc + b * r) for a, b in W], [], [tuple(range(k))]); uv = me.uv_layers.new(name='UVMap')
    for i, (a, b) in enumerate(W): uv.data[i].uv = (.5 + a / 2, .5 + b / 2)
    me.materials.append(bpy.data.materials.get('zifferblatt') or bildmat('zifferblatt', zifferbild(), .3, .4)); me.update(); H.kind(o, me); return o
RL = .81                                                                                            # Rundloch in der Turmwand hinter dem großen Zifferblatt
def band(n, F, uc, zc, A, R0, R1, t0, t1, m):
    """Ringstück mit wechselnden Halbmessern: A = Winkel, R0/R1 = innerer und äußerer Halbmesser je Winkel (Zahnrad, abgerissener Putzrand)"""
    k = len(A) - 1; V = [F.p(uc + r * math.cos(a), t, zc + r * math.sin(a)) for a, r0, r1 in zip(A, R0, R1) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
    return n.add(V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(k) for j in range(4)] + [(0, 1, 2, 3), (4 * k + 3, 4 * k + 2, 4 * k + 1, 4 * k)], m)
def zahnrad(n, F, uc, zc, r, z, t0, t1, m, dreh=0., speichen=4):
    k = 4 * z; A = [dreh + TAU * i / k for i in range(k + 1)]; band(n, F, uc, zc, A, [r * .74] * (k + 1), [r if i % 4 < 2 else r - .035 for i in range(k + 1)], t0, t1, m); [leiste(n, F, (uc + math.cos(a) * r * .1, zc + math.sin(a) * r * .1), (uc + math.cos(a) * r * .78, zc + math.sin(a) * r * .78), r * .13, t0 + .006, t1 - .006, m) for a in np.arange(speichen) * TAU / speichen + dreh]; n.zyl(F.p(uc, t0 - .012, zc), F.p(uc, t1 + .018, zc), r * .2, m, 20)
def uhrloch(H, F, uc, zc, d, m, innen):
    """Rundloch hinter dem Zifferblatt: Zwickel im quadratischen Wandausschnitt, roher Ziegelrand, wo der Steinring saß, Räderwerk vor dunkler Rückwand. Unsichtbar, bis die Uhr fällt."""
    kern = bruchziegel()
    for sx in (-1, 1):
        for sz in (-1, 1):
            for j in range(4):
                a, b = j * math.pi / 8, (j + 1) * math.pi / 8; P = [(uc + sx * RL * x, zc + sz * RL * y) for x, y in ((math.cos(a), math.sin(a)), (math.cos(b), math.sin(b)), (1, 1))]
                for o in H.konvex(bm_konvex([F.p(u, t, z) for t in (0, -d) for u, z in P]), m, kern, 1, {'+y': innen}):
                    h = Vector(o['heim'])
                    for q in o.data.polygons:
                        c = h + q.center
                        if abs(q.normal.y) < .5 and math.hypot(c.x - uc, c.z - zc) < RL: q.material_index = 1
    r = random.Random(12); k = 10; rand = lambda a: 1.045 + .030 * math.sin(3 * a + .7) + .018 * math.sin(7 * a + 2.1) + r.uniform(-.012, .012)
    for i in range(k):
        A = [TAU * (i + j / 9) / k + (.004 if j == 0 else -.004 if j == 9 else 0) for j in range(10)]; n = Netz('putzrand'); band(n, F, uc, zc, A, [RL - .014] * 10, [rand(a) for a in A], .003, .008, kern); H.teil(n, 'gewaende', 6)
    n = Netz('rueckwand'); F.kiste(n, uc - .95, uc + .95, -d - .035, -d - .004, zc - .95, zc + .95, farbe('#2a2622', .85)); H.teil(n, 'schild', 40)
    n = Netz('raederwerk'); ms = farbe('#c9963c', .32, .75); ei = farbe('#4a4e52', .45, .8); w = lambda g: (uc + .545 * math.cos(math.radians(g)), zc + .545 * math.sin(math.radians(g))); [leiste(n, F, (uc + .74 * math.cos(math.radians(g)), zc + .74 * math.sin(math.radians(g))), (uc - .74 * math.cos(math.radians(g)), zc - .74 * math.sin(math.radians(g))), .09, -.385, -.355, ei) for g in (38, -68)]
    zahnrad(n, F, uc, zc, .37, 26, -.22, -.17, ms, .05, 5); [zahnrad(n, F, *w(g), .195, 14, -.23, -.18, x, v) for g, x, v in ((38, ms, .1), (-68, ms, .3), (163, ei, .2))]; zahnrad(n, F, *w(-142), .16, 11, -.30, -.26, ms, .2, 3); n.zyl(F.p(uc, -.37, zc), F.p(uc, -.03, zc), .042, farbe('#8f979b', .3, .9), 14); [n.zyl(F.p(*(q := w(g))[:1], -.36, q[1]), F.p(q[0], -.14, q[1]), .022, farbe('#8f979b', .3, .9), 10) for g in (38, -68, 163, -142)]; H.teil(n, 'schild', 60)
def baluster(H, F_, a, b, y, z, m, h=.86, quer=False, posten=(1, 1)):
    """Balustrade entlang x (quer: entlang y) bei fester Gegenkoordinate y"""
    n = Netz('balustrade'); g = (lambda u, v: (v, u)) if quer else (lambda u, v: (u, v)); s = lambda u, v: (v, u) if quer else (u, v); l = b - a
    for zz, hh, t in ((z + .035, .07, .22), (z + h - .05, .10, .24)): n.box((*s(l, t), hh), (*g((a + b) / 2, y), zz), m, .012)
    k = max(2, round(l / .2)); u0 = a + (.15 if posten[0] else .02); u1 = b - (.15 if posten[1] else .02)
    for i in range(k): u = u0 + (u1 - u0) * (i + .5) / k; n.dreh([(.045, z + .07), (.045, z + .07 + .05 * h), (.075, z + .07 + .24 * h), (.035, z + .07 + .50 * h), (.05, z + .07 + .62 * h), (.05, z + h - .10)], (*g(u, y), 0), m, 10)
    for q, u in zip(posten, (a + .11, b - .11)):
        if q: n.box((.22, .22, h + .03), (*g(u, y), z + (h + .03) / 2), m, .015)
    return H.teil(n, 'balkon', 110)
def gaube(H, x, y, z, rz, sch, m, rg, w=1.0):
    """Dachgaube mit Giebelchen; Ursprung = Fuß der Front auf der Schieferebene, Front nach −y vor der Drehung"""
    X = lage((x, y, z), (0, 0, rz)); F = Flaeche('x', 0, -1); hg = .98; hf = hg + .36; n = Netz('gaube'); n.X = X; ra = farbe('#f4f1e8', .4, 0, .2); b = w / 2
    vieleck(n, F, [(-b, -.12), (b, -.12), (b, hg), (0, hf), (-b, hg)], -.12, 0, m); F.kiste(n, -.33, .33, .0, .03, .13, .92, ra, .008); [F.kiste(n, p, q, .028, .036, .18, .87, farbe('#1d272d', .08, 0, 1.)) for p, q in ((-.29, -.025), (.025, .29))]; F.kiste(n, -.42, .42, .0, .09, .05, .12, m, .008)
    for s in (-1, 1): n.add([(s * b, 0, -.12), (s * b, 0, hg), (s * b, hg / ST, hg), (s * (b - .05), 0, -.12), (s * (b - .05), 0, hg), (s * (b - .05), hg / ST, hg)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2)], sch)
    e = b + .12; l = math.hypot(e, .36 * e / b); fz = hf + .05; ez = fz - .36 * e / b; zi = ZINK()
    for s in (-1, 1): V = Vector((-s * e, 0, fz - ez)).normalized(); d0, d1 = ez / ST + .16, fz / ST + .16; schindeln(n, (s * e, -.14 if s < 0 else d1, ez), (0, 1 if s < 0 else -1, 0), V, [(0, 0), (d0, 0), (d1, l), (0, l)] if s < 0 else [(d1 - d0, 0), (d1, 0), (d1 + .0, l), (0, l)] if False else ([(0, 0), (d0, 0), (d1, l), (0, l)] if s < 0 else [(d1 + .14 - d0, 0), (d1 + .14, 0), (d1 + .14, l), (.14, l)]), sch, rg); leiste(n, F, (s * e, ez - .03), (0, fz - .03), .09, .0, .15, m)
    n.zyl((0, -.16, fz + .02), (0, fz / ST, fz + .02), .055, zi, 10); H.teil(n, 'gaube', 230)
def saeule(H, x, y, z0, z1, r, m):
    k = 14; tr = lambda a, b, ra, rb, n=1: H.konvex(bm_konvex([(x + q * math.cos(TAU * i / k), y + q * math.sin(TAU * i / k), z) for z, q in ((a, ra), (b, rb)) for i in range(k)]), m, bruchbeton(), n, None, 'saeule')
    H.quader((x - r * 1.5, y - r * 1.5, z0), (x + r * 1.5, y + r * 1.5, z0 + .22), m, bruchbeton(), 1, None, 'saeule'); a, b = z0 + .22, z1 - .22; tr(a, a + .07, r * 1.35, r * 1.2); h = (b - a - .07) / 3; [tr(a + .07 + i * h, a + .07 + (i + 1) * h, r * (1 - .05 * i), r * (.95 - .05 * i)) for i in range(3)]; tr(b, b + .12, r * .9, r * 1.35); H.quader((x - r * 1.45, y - r * 1.45, b + .12), (x + r * 1.45, y + r * 1.45, z1 - .003), m, bruchbeton(), 1, None, 'saeule')
def helm(H, L, m):
    """Turmhelm aus Kupferplatten: L = [(z, halbe Breite), …] um (0, 1); hohl, mit Stehfalzen"""
    hz = holz('#8a6440', '#5f4228', 2); c = Vector((0, (TY0 + TY1) / 2, 0)); d = .11
    for i, ((z0, a0), (z1, a1)) in enumerate(zip(L, L[1:])):
        for s in range(4):
            R = Matrix.Rotation(s * TAU / 4, 3, 'Z'); q = 2 if a0 > 1.1 else 1
            for j in range(q):
                f0, f1 = -1 + 2 * j / q, -1 + 2 * (j + 1) / q; P = lambda f, a, z, inn: c + R @ Vector((f * (a - (d if inn else 0)), -(a - (d if inn else 0)), z)); b1 = max(a1, d + .02); O_ = H.konvex(bm_konvex([P(f, a, z, k) for f in (f0, f1) for a, z in ((max(a0, d + .02), z0), (b1, z1)) for k in (0, 1)]), m, hz, 1, None, 'dach', .5)
                n = Netz('falz'); k_ = max(1, round((f1 - f0) * a0 / .42)); [n.zyl(P(f0 + (f1 - f0) * t / k_, a0 + .005, z0, 0), P(f0 + (f1 - f0) * t / k_, b1 + .005, z1, 0), .018 if 0 < f0 + (f1 - f0) * t / k_ + 1 < 2 else .034, m, 6) for t in range(k_ + 1)]; H.kind(O_[0], n)

# ====================================================================== das Haus
def bauen():
    global H_; H = H_ = Haus(5); r = random.Random(8); st, qu, pu, sch, zi = STEIN(), QUADER(), PUTZ(), SCHIEFER(), ZINK(); bb = bruchbeton(); ra = farbe('#f4f1e8', .4, 0, .2); eiche = holz('#7a5030', '#4a2d18', 2, .4, .3); par = platten('#b98a55', '#7c5a34', .9, .11, .37, .35, .004, .22); weiss = farbe('#efe8d8', .85)
    # ---------- Sockel, Freitreppe
    stufe = platten('#c9b192', '#856f56', .6, .6, .5, .8); H.quader((X0 - .06, Y0 - .06, 0), (X1 + .06, Y1 + .06, ZS), quaderstein('#a68f70', '#6d5a42', .9, .30), bb, 10, {'+z': stufe}, 'decke'); H.quader((-RX - .06, RY - .06, 0), (RX + .06, Y0 - .061, ZS), quaderstein('#a68f70', '#6d5a42', .9, .30), bb, 4, {'+z': stufe}, 'decke')
    for a, b in ((X0 - .06, -RX - .07), (RX + .07, X1 + .06)): H.quader((a, -.40, 0), (b, -.062, .15), st, bb, 3, None, 'decke')
    H.quader((-1.95, -2.10, 0), (1.95, RY - .062, ZS), st, bb, 4, {'+z': stufe}, 'decke'); H.quader((-2.25, -2.42, 0), (2.25, -2.102, .15), st, bb, 3, None, 'decke'); [H.quader((min(q * 1.952, q * 2.25), -2.10, 0), (max(q * 1.952, q * 2.25), RY - .062, .15), st, bb, 2, None, 'decke') for q in (-1, 1)]
    AX = [s * (4.0 + 1.5 * i) for s in (-1, 1) for i in range(3)]                                        # Achsen der Flügel
    # ---------- Erdgeschoss: offene Arkaden in den Flügeln, Portal im Risalit
    z0, z1 = ZS, Z1 - DK; ar = lambda x: bo(x, 1.08, z0, 2.12); FE = {}
    for s in (-1, 1):
        a, b = sorted((s * RX, s * X1)); FE[s] = bogenwand(H, 'x', a, b, Y0 + W_ / 2, z0, z1, qu, [ar(x) for x in AX if x * s > 0], innen=weiss)
        for x in AX:
            if x * s > 0: n = Netz('ampel'); n.zyl((x, 1.3, z1 - .02), (x, 1.3, z1 - .42), .012, farbe('#2b3033', .4, .6), 6); n.dreh([(.05, z1 - .42), (.12, z1 - .46), (.12, z1 - .72), (.05, z1 - .76)], (x, 1.3, 0), licht('#ffe0a8', 5.), 12, glatt=False); H.teil(n, 'lampe', 4)
        I_ = lambda o: dict(o, rahmen=farbe('#3f5a50', .4, 0, .3)); H.wand('x', *sorted((s * 3.02, s * (X1 - W_))), 2.32, z0, z1, putz('#f0e3c6', .15), [I_(of(AX[1 if s < 0 else 4] - .6, AX[1 if s < 0 else 4] + .6, z0, z0 + 2.45, 'tuer', 2, blatt=eiche, glasanteil=.6, oberlicht=.35)), I_(of(AX[0 if s < 0 else 3] - .5, AX[0 if s < 0 else 3] + .5, z0 + .8, z0 + 2.4, nx=2, nz=2, kaempfer=.7, bankmat=st)), I_(of(AX[2 if s < 0 else 5] - .5, AX[2 if s < 0 else 5] + .5, z0 + .8, z0 + 2.4, nx=2, nz=2, kaempfer=.7, bankmat=st))], .2, -1, innen=weiss, dicht=.7, reveal=.06)
        H.wand('y', Y0 + W_, 7.2, s * 2.95, z0, z1, weiss, [of(4.2, 5.3, z0, z0 + 2.2, 'loch')], .14, -s, innen=weiss, dicht=.6)
        # Seitenwand mit Bogen am Arkadenende und zwei Bogenfenstern
        q = s * (X1 - W_ / 2); B = [bo(1.32, 1.1, z0, 2.05), bo(4.2, 1.1, z0 + .75, 2.05), bo(6.9, 1.1, z0 + .75, 2.05)]
        if s < 0: F = bogenwand(H, 'y', Y0 + W_, Y1 - W_, q, z0, z1, qu, B, aussen=s, innen=st); [bogenfenster(H, F, o, ra) for o in B[1:]]
        else: H.wand('y', Y0 + W_, Y1 - W_, q, z0, z1, qu, [of(.8, 1.9, z0, 2.5, 'loch'), of(3.6, 4.7, z0 + .75, 2.6, rahmen=ra), of(6.3, 7.4, z0 + .75, 2.6, rahmen=ra)], W_, s, innen=st, dicht=.6)
    H.wand('x', X0, X1, Y1 - W_ / 2, z0, z1, qu, reihe(X0 + .6, X1 - .6, 5, 1.1, z0 + .9, z0 + 2.5, nx=2, rahmen=ra), W_, 1, innen=weiss, dicht=.55)
    PO = bo(0, 1.9, z0, 1.98); SB = [bo(s * 2.22, .92, z0 + .75, 2.1) for s in (-1, 1)]; FP = bogenwand(H, 'x', -RX, RX, RY + W_ / 2, z0, z1, qu, [SB[0], PO, SB[1]], innen=weiss); [bogenfenster(H, FP, o, ra) for o in SB]; H.oeffnung(FP, of(PO['u0'] + .004, PO['u1'] - .004, z0, PO['zk'] - .004, 'tuer', 2, blatt=eiche, glasanteil=.0, rahmen=eiche), .22); bogenfeld(H, FP, PO, eiche, -.22, .36, 5)
    def seitenwand(g, *a, **k):
        """Seitenwand des Risalits; die linke rückt mit der Front nach vorn weg (siehe hilfe), sonst bleibt sie als freie Säule vor der linken Turmuhr stehen"""
        n = len(H.teile); H.wand(*a, **k)
        if a[3] < 0:
            for o in H.teile[n:]: o['ruecken'] = g
    for s in (-1, 1): seitenwand(0, 'y', RY + W_, Y0 + W_, s * (RX - W_ / 2), z0, z1, qu, [], W_, s, innen=weiss)
    # ---------- Obergeschosse
    FF = {}; saal, buero = farbe('#7f9584', .8), farbe('#efe6cf', .85)
    for g, (z0, z1) in enumerate(((Z1, Z2 - DK), (Z2, ZD - DK))):
        zu, zo = (z0 + .72, z0 + 2.42) if g == 0 else (z0 + .68, z0 + 1.76); fe = lambda x, w=.92: of(x - w / 2, x + w / 2, zu, zo, nx=2, nz=2, kaempfer=.68, rahmen=ra, bankmat=st, gewaende=st, rollo=r.choice((0, 0, 0, .3, .5)), stoff=r.choice(('#e9e2d2', '#cdb98d', '#a9bdb0')))
        for s in (-1, 1):
            i_ = saal if g == 0 and s > 0 else buero; a, b = sorted((s * RX, s * X1)); FF[g, s] = H.wand('x', a, b, Y0 + W_ / 2, z0, z1, pu, [fe(x) for x in AX if x * s > 0], W_, -1, innen=i_)
            S = [fe(y) for y in (1.75, 4.4, 7.05)]; FF[g, s, 's'] = H.wand('y', Y0 + W_, Y1 - W_, s * (X1 - W_ / 2), z0, z1, pu, S if s < 0 else S[::2], W_, s, innen=i_, dicht=1. if s < 0 else .6)
            seitenwand(g + 1, 'y', RY + W_, Y0 + W_, s * (RX - W_ / 2), z0, z1, pu, [], W_, s, innen=saal if g == 0 else buero); FF[g, s, 'w'] = Flaeche('y', s * RX, s)
        H.wand('x', X0, X1, Y1 - W_ / 2, z0, z1, pu, reihe(X0 + .6, X1 - .6, 5, 1.1, zu, zo, nx=2, rahmen=ra), W_, 1, innen=buero, dicht=.55); FF[g, 'h'] = Flaeche('x', Y1, 1)
    BF = [bo(x, 1.24, Z1 if x == 0 else Z1 + .62, 5.12) for x in (-1.78, 0, 1.78)]; FR = bogenwand(H, 'x', -RX, RX, RY + W_ / 2, Z1, Z2 - DK, pu, BF, innen=saal); [(bogenfenster(H, FR, o, ra, bank=o['uc'] != 0), laibung(H, FR, o, st)) for o in BF]
    z0 = Z2; FR2 = H.wand('x', -RX, RX, RY + W_ / 2, Z2, ZD - DK, pu, [of(x - .5, x + .5, z0 + .72, z0 + 1.76, nx=2, nz=2, kaempfer=.68, rahmen=ra, bankmat=st, gewaende=st) for x in (-1.78, 0, 1.78)], W_, -1, innen=buero)
    # Decken: Hauptkörper und Risalit
    for z, ob, un in ((Z1, par, weiss), (Z2, platten('#a9a596', '#8b8779', .6, .6, 0, .5), weiss), (ZD, bb, weiss)): H.decke(X0, X1, Y0, Y1, z - DK, z, ob, un, st, n=44); H.decke(-RX, RX, RY, Y0 - .001, z - DK, z, ob, un, st, n=5)
    # Innenwände
    H.trennwand('x', -2.88, X1 - W_, 6.25, Z1, Z2 - DK, saal, (-1.4, 6.9)); H.trennwand('y', Y0 + W_, 6.1, -2.95, Z1, Z2 - DK, buero, (4.6,)); H.trennwand('x', X0 + W_, -3.03, 6.25, Z1, Z2 - DK, buero, (-5.,)); H.trennwand('x', -2.0, X1 - W_, 6.25, Z2, ZD - DK, farbe('#d9cfb6', .85), (-.6,)); H.trennwand('y', Y0 + W_, Y1 - W_, -2.1, Z2, ZD - DK, buero, (5.0,))
    for x in (-1.75, 1.75): [H.quader((x - .2, 2.55, a), (x + .2, 2.95, b), st, None, 2, None, 'saeule') for a, b in ((ZS, Z1 - DK), (Z1, Z2 - DK), (Z2, ZD - DK))]
    # ---------- Gesimse, Eckquader, Verdachungen, Blumen
    BAND = [(.05, .06), (.11, .10), (.07, .07)]; HAUPT = [(.05, .08), (.15, .13, 'z'), (.19, .10), (.27, .11), (.31, .08)]
    def kranz(z, prof, risalit=True):
        for s in (-1, 1): a, b = sorted((s * RX, s * X1)); F = Flaeche('x', Y0, -1); sims(H, F, a, b, z, prof, st, 1 if s < 0 else -1, -1 if s < 0 else 1); F = Flaeche('y', s * X1, s); sims(H, F, Y0, Y1, z, prof, st); F = Flaeche('y', s * RX, s); sims(H, F, RY, Y0, z, prof, st)
        sims(H, Flaeche('x', Y1, 1), X0, X1, z, prof, st, 1, 1)
        if risalit: sims(H, Flaeche('x', RY, -1), -RX, RX, z, prof, st, 1, 1)
        else: sims(H, Flaeche('x', RY, -1), -RX, -2.2, z, prof, st, 1, 0); sims(H, Flaeche('x', RY, -1), 2.2, RX, z, prof, st, 0, 1)
    kranz(Z1 - .23, BAND, False); kranz(Z2 - .20, BAND, False); kranz(ZD - .50, HAUPT)
    for g, (a, b) in enumerate(((Z1 + .02, Z2 - .22), (Z2 + .05, ZD - .52))):
        for s in (-1, 1): eckquader(H, FF[g, s], s * X1, -s, a, b, st, .042, l_=(.26, .37)); eckquader(H, FF[g, s, 's'], Y0, 1, a, b, st); eckquader(H, FR, s * RX, -s, a, b, st, .042, l_=(.28, .43)); eckquader(H, FF[g, s, 'w'], RY, 1, a, b, st)
    for i, x in enumerate(AX): verdachung(H, FF[0, 1 if x > 0 else -1], x, Z1 + 2.58, 1.26, st, i % 3 == 1); blumenkasten(H, FF[0, 1 if x > 0 else -1], x, Z1 + .70, .94, i)
    for i, y in enumerate((1.75, 4.4, 7.05)): verdachung(H, FF[0, -1, 's'], y, Z1 + 2.58, 1.30, st, i == 1); blumenkasten(H, FF[0, -1, 's'], y, Z1 + .70, 1.0, i + 9)
    n = Netz('schriftband'); FR.kiste(n, -2.17, 2.17, .003, .09, 6.20, 6.98, st, .012); [FR.kiste(n, a, b, .09, .115, c, d, st, .006) for a, b, c, d in ((-2.17, 2.17, 6.20, 6.26), (-2.17, 2.17, 6.92, 6.98), (-2.17, -2.11, 6.26, 6.92), (2.11, 2.17, 6.26, 6.92))]; H.teil(n, 'gesims', 160); H.buchstaben(FR, 'RATHAUS', 0, 6.59, .56, farbe('#23282c', .35, .4), .06, luft=.19, t=.093)
    # ---------- Balkon auf zwei Säulen, Laternen am Portal
    H.quader((-2.1, -2.12, Z1 - .22), (2.1, RY - .004, Z1 - .03), st, bb, 5, None, 'decke'); [saeule(H, x, -1.78, ZS + .003, Z1 - .222, .16, st) for x in (-1.5, 1.5)]; zb = Z1 - .025
    baluster(H, 0, -2.08, -.002, -1.98, zb, st, posten=(1, 0)); baluster(H, 0, .002, 2.08, -1.98, zb, st, posten=(1, 1)); [baluster(H, 0, -1.86, RY - .02, x, zb, st, quer=True, posten=(0, 0)) for x in (-1.97, 1.97)]
    for i, x in enumerate((-1.04, 1.04)): n = Netz('kasten'); n.box((1.7, .20, .18), (x, -2.24, zb + .72), farbe('#6b4a33', .7), .012); [n.box((.03, .16, .02), (x + q * .6, -2.16, zb + .82), farbe('#2b3033', .4, .6)) for q in (-1, 1)]; blumen(n, x - .82, x + .82, -2.33, -2.15, zb + .80, 30 + i, .24); H.teil(n, 'bank', 30)
    for x in (-1.22, 1.22): n = Netz('wandlaterne'); n.box((.05, .24, .04), (x, RY - .16, 2.62), farbe('#2b3033', .4, .6)); n.dreh([(.05, 2.28), (.09, 2.32), (.11, 2.55), (.03, 2.62)], (x, RY - .24, 0), licht('#ffe0a8', 6.), 10, glatt=False); H.teil(n, 'lampe', 4)
    for x in (-1.72, 1.72): n = Netz('kandelaber'); g = farbe('#2f3a38', .4, .6); n.dreh([(.13, 0), (.13, .10), (.07, .22), (.045, .4), (.04, 1.6), (.07, 1.66), (.03, 1.72)], (x, -2.28, .153), g, 14); n.dreh([(max(.003, .17 * math.sin(t)), 1.88 - .17 * math.cos(t)) for t in np.linspace(.2, math.pi, 14)], (x, -2.28, .153), licht('#ffe6bb', 3.), 24); H.teil(n, 'leuchter', 40)
    # Brüstung des Risalits neben dem Turm
    for s in (-1, 1):
        a, b = sorted((s * (TX + .01), s * RX)); H.quader((a, RY, ZD + .002), (b, RY + .25, ZD + .52), pu, None, 2, None, 'attika'); a2, b2 = sorted((s * (RX - .25), s * RX)); H.quader((a2, RY + .252, ZD + .002), (b2, Y0 - .02, ZD + .52), pu, None, 2, None, 'attika'); n = Netz('abdeckung'); n.box((b - a + .04, .33, .07), ((a + b) / 2 + s * .02, RY + .125, ZD + .56), st, .012); n.box((.33, .72, .07), (s * (RX - .125), RY + .66, ZD + .56), st, .012); H.teil(n, 'blech', 40)
        n = Netz('kugel'); x, y = s * (RX - .14), RY + .14; n.box((.34, .34, .30), (x, y, ZD + .75), st, .02); n.dreh([(.10, .90), (.06, .96)] + [(max(.003, .17 * math.sin(t)), 1.12 - .17 * math.cos(t)) for t in np.linspace(.35, math.pi, 10)], (x, y, ZD), st, 20); H.teil(n, 'blech', 45)
    # ---------- Walmdach in Schiefer
    c_, s_ = 1 / VC, ST / VC; a = YM + UE; L_ = a * VC; Lx, Ly = X1 - X0 + 2 * UE, Y1 - Y0 + 2 * UE; ze = ZZ - ST * UE; v = lambda y: (y + UE) * VC; u = lambda x: x - X0 + UE
    G = [(-3.92, .72), (-5.36, .72), (3.92, .72), (5.36, .72)]; gl = lambda x, y: (u(x) - .5, u(x) + .5, v(y), v(y) + .98 / ST * VC); SK = [(-6.0, 5.6), (5.2, 5.4)]
    schieferdach(H, (X0 - UE, Y0 - UE, ze), (1, 0, 0), (0, c_, s_), [(0, 0), (Lx, 0), (Lx - a, L_), (a, L_)], sch, [(u(-TX - .03), u(TX + .03), -1, v(TY1 + .03)), (u(-RX - .05), u(RX + .05), -1, v(Y0 + .04))] + [gl(*g) for g in G])
    schieferdach(H, (X1 + UE, Y1 + UE, ze), (-1, 0, 0), (0, -c_, s_), [(0, 0), (Lx, 0), (Lx - a, L_), (a, L_)], sch); GS = [(X0 + .72, 4.4)]
    schieferdach(H, (X0 - UE, Y1 + UE, ze), (0, -1, 0), (c_, 0, s_), [(0, 0), (Ly, 0), (Ly / 2, L_)], sch, [(Ly / 2 - .5, Ly / 2 + .5, v(.72), v(.72) + .98 / ST * VC)]); schieferdach(H, (X1 + UE, Y0 - UE, ze), (0, 1, 0), (-c_, 0, s_), [(0, 0), (Ly, 0), (Ly / 2, L_)], sch)
    for x, y in G: gaube(H, x, y, ZZ + ST * y, 0, sch, st, H.rng)
    gaube(H, X0 + .72, YM, ZZ + ST * .72, -math.pi / 2, sch, st, H.rng); hz = holz('#9c7248', '#6f4d2d', 1); zf = ZZ + HD
    rohrstueck(H, (X0 + YM, YM, zf + .02), (X1 - YM, YM, zf + .02), .085, zi, 'first')
    for sx in (-1, 1):
        for sy in (-1, 1): rohrstueck(H, (sx * (X1 + UE), YM + sy * a, ze + .02), (sx * (X1 - YM + .16), YM + sy * .16, zf + .02 - .16 * ST), .075, zi, 'first')
    def sparren(p, q): p, q = Vector(p), Vector(q); d = q - p; n = Netz('sparren'); n.X = Matrix.Translation((p + q) / 2) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4(); n.box((.09, d.length, .14), (0, 0, 0), hz, .008); H.teil(n, 'sparren', 28)
    zs = ZD + .125
    for i in range(15):
        x = X0 + .55 + i * (X1 - X0 - 1.1) / 14; t = min(YM - .10, X1 - abs(x) - .12); e = -UE * .75
        for sy in (-1, 1):
            if sy < 0 and abs(x) < TX + .15 or t < .5: continue
            e_ = .10 if sy < 0 and abs(x) < RX + .1 else e; sparren((x, YM + sy * (YM - e_), zs + ST * e_), (x, YM + sy * (YM - t), zs + ST * t))
    for i in range(7):
        y = Y0 + .75 + i * (Y1 - Y0 - 1.5) / 6; t = min(YM - .2, YM - abs(y - YM) - .14)
        if t > .4: [sparren((sx * (X1 + UE * .75), y, zs - ST * UE * .75), (sx * (X1 - t), y, zs + ST * t)) for sx in (-1, 1)]
    zr = ze - .03; [rinne(H, Flaeche('x', Y0, -1), *sorted((s * (RX + .32), s * (X1 + UE))), UE + .07, zr) for s in (-1, 1)]; rinne(H, Flaeche('x', Y1, 1), X0 - UE, X1 + UE, UE + .07, zr); [rinne(H, Flaeche('y', s * X1, s), Y0 - UE, Y1 + UE, UE + .07, zr) for s in (-1, 1)]
    for s in (-1, 1): x = s * (RX + .46); n = Netz('rohr'); n.zug([(x, -UE - .07, zr - .08), (x, -UE - .07, zr - .16), (x - s * .1, -.40, ZD - .66), (x - s * .1, -.17, ZD - .85), (x - s * .1, -.17, .55), (x - s * .1, -.30, .42)], .05, zi, 10); [n.box((.15, .16, .03), (x - s * .1, -.09, q), zi) for q in (1.2, 2.6, 4.3, 5.8, 7.4)]; H.teil(n, 'rohr', 12)
    for x, y in SK: schornstein(H, x, y, ZD + .01, ZZ + HD + .55, .62, .62, klinker('#9a5a44', '#7c4534'))
    # ---------- Turm: Uhrgeschoss, Glockengeschoss, Helm (sinkt als Ganzes)
    n0 = len(H.teile); cy = (TY0 + TY1) / 2; d = .40; UZ = 11.58; T = {}; k_ = dict(innen=weiss, dicht=.95); klein = [of(x - .24, x + .24, ZD + .42, ZD + 1.14, nx=1, nz=1, rahmen=ra, bankmat=st, gewaende=st) for x in (-1.05, 0, 1.05)]
    T['v'] = H.wand('x', -TX, TX, TY0 + d / 2, ZD, ZT, pu, klein + [of(-RL, RL, UZ - RL, UZ + RL, 'loch')], d, -1, **k_); uhrloch(H, T['v'], 0., UZ, d, pu, weiss); T['h'] = H.wand('x', -TX, TX, TY1 - d / 2, ZD, ZT, pu, [], d, 1, **k_)
    for s in (-1, 1): T[s] = H.wand('y', TY0 + d, TY1 - d, s * (TX - d / 2), ZD, ZT, pu, [], d, s, **k_)
    UHR = {}
    for q, uc in (('v', 0.), (-1, cy), (1, cy), ('h', 0.)): UHR[q] = uhr(H, T[q], uc, UZ, 1.0, ab=.012 if q == 'v' else .004)
    H_.uhr = UHR['v']; UP = [(.06, .07), (.13, .11), (.19, .09)]; GB = [(.05, .05), (.10, .09), (.17, .09), (.22, .07)]
    def ringsims(TX_, y0, y1, z, prof): sims(H, Flaeche('x', y0, -1), -TX_, TX_, z, prof, st, 1, 1, 2.1); sims(H, Flaeche('x', y1, 1), -TX_, TX_, z, prof, st, 1, 1, 2.1); [sims(H, Flaeche('y', s * TX_, s), y0, y1, z, prof, st, 0, 0, 2.1) for s in (-1, 1)]
    ringsims(TX, TY0, TY1, ZT - .27, UP); ringsims(TX, TY0, TY1, ZD + 1.32, [(.06, .05), (.09, .06)])
    for a, b in ((ZD + .60, ZD + 1.30), (ZD + 1.45, ZT - .29)):
        for s in (-1, 1): eckquader(H, T['v'], s * TX, -s, a, b, st, .042); eckquader(H, T[s], TY0, 1, a, b, st); eckquader(H, T[s], TY1, -1, max(a, 12.0), max(b, 12.7), st) if b > 12 else None
    H.quader((-TX, TY0, ZT + .001), (TX, TY1, ZT + .18), st, bb, 6, None, 'decke'); z0 = ZT + .182; db = .42; y0, y1 = cy - BX, cy + BX; bk = lambda uc: [bo(uc, 2.04, z0, 14.08)]
    n = Netz('kugeln'); [H.teil((lambda m: (m.box((.24, .24, .16), (sx * (TX - .15), y, ZT + .262), st, .015), m.dreh([(max(.003, .12 * math.sin(t)), ZT + .44 - .12 * math.cos(t)) for t in np.linspace(.2, math.pi, 9)], (sx * (TX - .15), y, 0), st, 16))[0])(Netz('kugel')), 'blech', 18) for sx in (-1, 1) for y in (TY0 + .15, TY1 - .15)]
    BG = [bogenwand(H, 'x', -BX, BX, y0 + db / 2, z0, ZB, qu, bk(0.), db, -1, st, st, .15, .03), bogenwand(H, 'x', -BX, BX, y1 - db / 2, z0, ZB, qu, bk(0.), db, 1, st, st, .15, .03)] + [bogenwand(H, 'y', y0 + db, y1 - db, s * (BX - db / 2), z0, ZB, qu, bk(cy), db, s, st, st, .15, .03) for s in (-1, 1)]
    ringsims(BX, y0, y1, ZB - .30, GB); [baluster(H, 0, uc - 1.005, uc + 1.005, yy, z0 + .003, st, .44, q, (0, 0)) for uc, yy, q in ((0, y0 + .16, False), (0, y1 - .16, False), (cy, -BX + .16, True), (cy, BX - .16, True))]
    H.quader((-BX, y0, ZB + .001), (BX, y1, ZB + .14), holz('#8a6440', '#5f4228', 0), None, 4, None, 'decke', .5); ku = kupfer(); helm(H, [(ZB + .142, 2.12), (ZB + .42, 1.66), (ZB + .90, 1.24), (ZB + 1.65, .90), (ZB + 2.6, .54), (ZB + 3.6, .16)], ku)
    n = Netz('spitze'); g = GOLD(); z = ZB + 3.61; n.dreh([(.18, 0), (.18, .03), (.06, .12), (.05, .20)], (0, cy, z), ku, 12); n.dreh([(max(.004, .17 * math.sin(t)), .34 - .17 * math.cos(t)) for t in np.linspace(.15, math.pi, 14)], (0, cy, z), g, 22); n.zyl((0, cy, z + .48), (0, cy, z + 1.25), .022, g, 8); n.box((.62, .02, .025), (-.04, cy, z + .74), g); n.prisma([(-.42, .74 + z), (-.30, .82 + z), (-.30, .66 + z)], cy - .012, cy + .012, g); n.prisma([(.03, .84 + z), (.62, .84 + z), (.46, .97 + z), (.62, 1.10 + z), (.03, 1.10 + z)], cy - .01, cy + .01, g); H.teil(n, 'dach', 30)
    n = Netz('joch'); n.box((2.5, .20, .20), (0, cy, 14.80), holz('#7a5636', '#523820', 0), .01); [n.box((.12, .12, .13), (x, cy, 14.63), farbe('#3a3f43', .5, .7)) for x in (-.16, .16)]; [n.box((.05, .05, .74), (x, cy, 15.29), farbe('#3a3f43', .5, .7)) for x in (-1.0, 1.0)]; joch = H.teil(n, 'glocke', 60); l = H.lampe(0, cy, ZB - .06, 2., 2., 38); l.parent = joch; l.location = Vector((0, cy, ZB - .06)) - Vector(joch['heim'])
    n = Netz('glocke'); br = farbe('#c08a3c', .30, 1., 0, .20); P = [(.10, 14.56), (.26, 14.54), (.33, 14.44), (.37, 14.12), (.46, 13.85), (.62, 13.64), (.69, 13.54), (.67, 13.52), (.56, 13.68), (.0, 14.38)]; n.dreh(P, (0, cy, 0), br, 32); n.ring(.385, (0, cy, 14.10), br, .014, 32, 6, (0, 0, 1)); n.zyl((0, cy, 14.36), (0, cy, 13.52), .02, farbe('#3a3f43', .5, .7), 8); n.dreh([(.004, 13.38), (.08, 13.44), (.08, 13.50), (.004, 13.56)], (0, cy, 0), farbe('#3a3f43', .5, .7), 12); H.teil(n, 'glocke', 320)
    for o in H.teile[n0:]:
        o['top'] = 1
        if o['g'] in ('wand', 'decke'): o['g'] = 'giebel'      # keine Staubwolken schon beim Absinken
    einrichten(H, r)
    for o in H.teile:
        if o['g'] == 'ziegel' and zone(o) != 'rest': o['g'] = 'kugel'
        c = o['heim']
        if o['g'] in ('gesims', 'gewaende') and -RX - .36 < c[0] < -RX and -1.05 < c[1] < -.02: o['ruecken'] = 0 if c[2] < Z1 - .25 else 1 if c[2] < Z2 - .22 else 2      # Schmuck an der linken Seitenwand rückt mit ihr weg
    return H

def einrichten(H, r):
    """Ratssaal, Archiv, Amtsstuben, Treppe"""
    hz = holz('#8f5f38', '#5f3c22'); hell = holz('#c9a06b', '#a87c48'); leder = '#2f5a4e'
    # Treppe in der Halle, vor der Rückwand
    n = Netz('treppe'); st = STEIN()
    for i in range(14): n.box((.30, 1.5, .19 * (i + 1)), (-2.1 + i * .30, 7.5, ZS + .003 + .19 * (i + 1) / 2), st)
    H.teil(n, 'moebel', 400); n = Netz('gelaender'); [n.zyl((-2.1 + i * .60, 6.70, ZS + .02), (-2.1 + i * .60, 6.70, ZS + .38 * i + 1.1), .015, farbe('#2b3033', .4, .6), 6) for i in range(7)]; n.zyl((-2.2, 6.70, ZS + 1.03), (1.6, 6.70, ZS + 3.43 - .25), .03, hz, 8); H.teil(n, 'moebel', 15)
    # Erdgeschoss: Bürgeramt links, Stadtkasse rechts
    for s in (-1, 1):
        for i, x in enumerate((4.1, 6.3)): schreibtisch(H, s * x, 4.0 + .5 * i, ZS, 0); stuhl(H, s * x, 3.25 + .5 * i, ZS, math.pi, '#3f6f8f')
        regal(H, s * 5.4, 8.12, ZS, 1.8, .34, 2.0, 0, seed=20 + s); H.lampe(s * 5.3, 4.6, Z1 - DK - .1, 4., 3.4, 70); H.lampe(s * 5.5, 1.3, Z1 - DK - .5, 4., .8, 26)
    # Ratssaal: Tischrund, Podium, Gemälde, Leuchter; Zuhörerstühle in der Mitte
    z = Z1; mx, my = 4.72, 3.25
    for i, w in enumerate(np.radians(np.linspace(192, 348, 7))):
        n = Netz('ratstisch'); n.X = lage((mx + 1.85 * math.cos(w), my + 1.85 * math.sin(w), z + .003), (0, 0, w + math.pi / 2)); n.box((.78, .46, .04), (0, 0, .74), hz, .008); n.box((.74, .03, .66), (0, .19, .37), hz); [n.box((.03, .40, .70), (p * .36, 0, .36), hz) for p in (-1, 1)]; n.box((.21, .28, .012), (-.1, -.04, .768), farbe('#f6f4ee', .8)); n.box((.20, .05, .09), (.18, .14, .81), farbe('#e9e6da', .6)); n.zyl((.30, .0, .76), (.30, .0, .88), .025, glas(), 10); H.teil(n, 'moebel', 32)
        n = Netz('sessel'); n.X = lage((mx + 2.42 * math.cos(w), my + 2.42 * math.sin(w), z + .003), (0, 0, w - math.pi / 2)); l = farbe(leder, .45, 0, .2); n.box((.46, .44, .10), (0, 0, .44), l, .03); n.box((.46, .08, .56), (0, .20, .74), l, .03); [n.box((.04, .04, .40), (p * .19, q * .17, .20), hz) for p in (-1, 1) for q in (-1, 1)]; H.teil(n, 'moebel', 9)
    n = Netz('podium'); n.box((3.6, 1.0, .18), (mx, 5.62, z + .094), hz, .01); H.teil(n, 'moebel', 90); n = Netz('praesidium'); n.box((2.7, .55, .05), (mx, 5.42, z + .92), hz, .01); n.box((2.6, .05, .70), (mx, 5.20, z + .54), hz, .01); [n.box((.70, .02, .46), (mx + q * .85, 5.17, z + .55), hell, .008) for q in (-1, 0, 1)]; [n.box((.05, .45, .70), (mx + q * 1.27, 5.44, z + .54), hz) for q in (-1, 1)]; [n.box((.21, .28, .012), (mx + q * .8, 5.4, z + .952), farbe('#f6f4ee', .8)) for q in (-1, 0, 1)]; H.teil(n, 'moebel', 80)
    for q in (-1, 0, 1): n = Netz('hochstuhl'); l = farbe(leder, .45, 0, .2); x = mx + q * .8; n.box((.50, .40, .10), (x, 5.88, z + .62), l, .03); n.box((.50, .07, .95 if q else 1.15), (x, 6.07, z + (1.06 if q else 1.16)), l, .03); n.box((.44, .34, .36), (x, 5.88, z + .38), hz); H.teil(n, 'moebel', 14)
    W = Flaeche('x', 6.18, -1); im = Image.new('RGB', (900, 420), hexrgb('#a9c3cf')); d = ImageDraw.Draw(im); d.polygon([(0, 250), (180, 170), (360, 235), (560, 150), (900, 240), (900, 420), (0, 420)], fill=hexrgb('#7f9a6b')); d.polygon([(0, 330), (300, 290), (900, 340), (900, 420), (0, 420)], fill=hexrgb('#c2ab68')); [d.rectangle((x, 300 - h, x + 46, 320), fill=hexrgb(c)) for x, h, c in ((380, 60, '#d9c7a0'), (430, 80, '#c98f74'), (480, 130, '#cbb58a'), (530, 62, '#e2d7c0'), (580, 76, '#b9a47c'))]; d.polygon([(476, 170), (503, 110), (530, 170)], fill=hexrgb('#5c7f74'))
    n = Netz('bild'); W.kiste(n, mx - 1.1, mx + 1.1, .004, .06, z + 1.42, z + 2.50, GOLD(), .012); o = H.teil(n, 'schild', 18); H.kind(o, W.feld(mx - 1.02, mx + 1.02, z + 1.50, z + 2.42, .064, bildmat('gemaelde', im, .6)))
    for a, b in ((-2.7, 1.9), (2.0, 6.3)): n = Netz('taefelung'); W.kiste(n, a, b, .004, .035, z + .01, z + 1.0, hz, .006); [W.kiste(n, a + .1 + i * .66, a + .1 + i * .66 + .52, .035, .05, z + .16, z + .86, hell, .006) for i in range(int((b - a - .1) / .66))]; H.teil(n, 'schild', 30) if a < 0 or True else None
    n = Netz('leuchter'); n.zyl((mx, my, Z2 - DK - .01), (mx, my, Z2 - DK - .55), .015, GOLD(), 6); n.ring(.62, (mx, my, Z2 - DK - .62), GOLD(), .025, 28, 8, (0, 0, 1)); [n.box((1.2, .02, .02), (mx, my, Z2 - DK - .60), GOLD(), 0, (0, 0, a)) for a in (0, math.pi / 2)]; [n.dreh([(.0, .0), (.055, .05), (.0, .13)], (mx + .62 * math.cos(a), my + .62 * math.sin(a), Z2 - DK - .60), licht('#ffe6bb', 8.), 10) for a in np.arange(8) * TAU / 8]; H.teil(n, 'leuchte', 12); H.lampe(mx, 3.4, Z2 - DK - .1, 5., 4.4, 210); H.lampe(-5.4, 3.2, Z2 - DK - .1, 4., 4., 70)
    for i in range(5):
        for j in range(2): stuhl(H, -2.2 + i * .72, 1.2 + j * 1.0, z, math.pi, leder)
    # Amtsstuben links
    for q, zz in enumerate((Z1, Z2)):
        for i, x in enumerate((-6.4, -4.4)): schreibtisch(H, x, 2.0 + i * 1.6, zz, 0); stuhl(H, x, 1.3 + i * 1.6, zz, math.pi, '#6b4a33')
        regal(H, -5.4, 5.98, zz, 2.2, .34, 1.8, 0, seed=30 + q)
    # Archiv: Regalreihen mit Akten, Tisch, Kartons
    z = Z2; ak = holz('#9a7a52', '#74583a')
    for i, x in enumerate((-.6, 1.3, 3.05, 4.75, 6.45)): regal(H, x, 5.95, z, 1.62, .36, 2.0, 0, ak, .95, 40 + i)
    for i, x in enumerate((2.95, 4.35, 5.75, 7.05)): regal(H, x, 3.35, z, 2.4, .36, 1.95, -math.pi / 2, ak, .93, 50 + i)
    for i, (x, y) in enumerate(((3.7, 1.15), (5.3, 1.15), (6.7, 1.2))): tisch(H, x, y, z, 1.1, .6, .72, hell)
    for x, y in ((2.6, .85), (2.6, 1.45), (4.5, .8), (6.05, .85), (4.48, 1.45)):
        n = Netz('karton'); n.box((.42, .34, .30), (x, y, z + .154), farbe('#b58f5e', .85), .008); n.box((.44, .36, .07), (x, y, z + .345), farbe('#a47f50', .85), .008); H.teil(n, 'moebel', 6)
    H.lampe(4.8, 3.2, ZD - DK - .08, 5., 4.6, 120); H.lampe(-5.4, 3.2, ZD - DK - .1, 4., 4., 60); [deckenleuchte(H, x, 2.1, ZD - DK, 1.2) for x in (3.6, 5.1, 6.5)]
    # Blätter: liegen gestapelt auf Tischen und Kartons, wehen beim Aufreißen hinaus
    pa = farbe('#f7f4ea', .8); P = []
    for (x, y, zz), k in (((3.45, 1.15, z + .73), 15), ((3.95, 1.1, z + .73), 13), ((5.05, 1.15, z + .73), 14), ((5.55, 1.2, z + .73), 12), ((6.6, 1.2, z + .73), 10), ((2.6, .85, z + .39), 12), ((4.5, .8, z + .39), 10)):
        for i in range(k): n = Netz('blatt'); n.X = lage((x, y, zz + .006 + i * .009), (0, 0, r.uniform(-.12, .12))); n.box((.30, .42, .004), (0, 0, 0), pa); o = H.teil(n, 'frei', .06); o['t0'] = 1.12 + 1.9 * r.random() - .008 * i; P.append(o)

# ====================================================================== Platz
def fahnenmast(x, y, c, h=7.6, seed=0):
    n = Netz('mast'); m = farbe('#e8eaea', .3, .4); n.dreh([(.16, 0), (.16, .06), (.07, .10), (.045, h)], (x, y, 0), m, 14); n.dreh([(.004, h), (.08, h + .06), (.08, h + .10), (.004, h + .17)], (x, y, 0), GOLD(), 14); n.zyl((x, y, h - .18), (x + 1.06, y, h - .18), .018, m, 8); K, L = 14, 34; b, l = .98, 3.1; s = random.Random(seed).random() * 6
    V = [(x + .07 + b * i / K, y + .10 * (j / L) * math.sin(5.2 * i / K + 2.6 * j / L + s) + .03 * math.sin(11 * i / K + s), h - .20 - l * j / L) for j in range(L + 1) for i in range(K + 1)]; n.add(V, [(j * (K + 1) + i, j * (K + 1) + i + 1, (j + 1) * (K + 1) + i + 1, (j + 1) * (K + 1) + i) for j in range(L) for i in range(K)], farbe(c, .85), True); fest(n)
def strahl():
    """fallendes Wasser: hell, leicht durchscheinend, mit etwas eigenem Licht, damit es im Schatten nicht schwarz wird"""
    def f(nt, b): b.inputs['Base Color'].default_value = srgb('#e9f5f8'); b.inputs['Roughness'].default_value = .18; b.inputs['Coat Weight'].default_value = .5; b.inputs['Alpha'].default_value = .82; b.inputs['Emission Color'].default_value = srgb('#dcf0f5'); b.inputs['Emission Strength'].default_value = .30
    return G_('wasserstrahl', f)
def brunnen(x, y):
    n = Netz('brunnen'); st, w = beton('#c2a98a', False), farbe('#7fb0b5', .03, 0, 1.); a0 = math.pi / 8; n.dreh([(1.75, 0), (1.75, .14), (1.45, .14), (1.45, .16)], (x, y, 0), st, 8, glatt=False, a0=a0); n.dreh([(1.38, .14), (1.38, .56), (1.48, .58), (1.48, .68), (1.18, .68), (1.18, .20), (0, .20)], (x, y, 0), st, 8, glatt=False, a0=a0); n.dreh([(0, .55), (1.20, .55)], (x, y, 0), w, 8, glatt=False, a0=a0)
    n.dreh([(.32, .2), (.32, .75), (.20, .85), (.15, 1.0), (.15, 1.45), (.22, 1.52), (.60, 1.68), (.72, 1.78), (.72, 1.83), (.62, 1.81), (.0, 1.74)], (x, y, 0), st, 24); n.dreh([(0, 1.80), (.63, 1.80)], (x, y, 0), w, 24); n.dreh([(.10, 1.74), (.09, 2.15), (.15, 2.22), (.06, 2.30)] + [(max(.004, .17 * math.sin(t)), 2.46 - .17 * math.cos(t)) for t in np.linspace(.35, math.pi, 10)], (x, y, 0), st, 18); g = strahl(); we = farbe('#f6fbfc', .5); r = random.Random(4)
    for i in range(8):
        a = i * TAU / 8 + a0; n.zug([(x + math.cos(a) * (.70 + .26 * t), y + math.sin(a) * (.70 + .26 * t), 1.82 + .04 * t - 1.30 * t * t) for t in np.linspace(0, 1., 12)], [.030 - .008 * j / 11 + r.uniform(-.003, .003) for j in range(12)], g, 8, kappe=False)
        q = (x + math.cos(a) * .96, y + math.sin(a) * .96, .55); n.dreh([(.0, .036), (.045, .030), (.085, .012), (.10, .001)], q, we, 14); n.ring(.155, (q[0], q[1], .552), we, .007, 22, 5, (0, 0, 1))
    fest(n)
def kuebel(x, y, seed, b=.9): n = Netz('kuebel'); n.dreh([(.0, .0), (b * .38, 0), (b * .5, .42), (b * .54, .44), (b * .54, .50), (b * .44, .50), (b * .42, .40), (0, .40)], (x, y, 0), beton('#b7a78d', False), 20); blumen(n, x - b * .33, x + b * .33, y - b * .33, y + b * .33, .46, seed, .34, 1.4); fest(n)
def schaukasten(x, y, rz=0.):
    n = Netz('schaukasten'); g = farbe('#2f4a45', .4, .4, .2); [n.box((.07, .07, 2.05), (q * .72, 0, 1.025), g, .01) for q in (-1, 1)]; n.box((1.5, .14, 1.10), (0, 0, 1.45), g, .012); n.box((1.38, .02, .84), (0, -.072, 1.38), farbe('#e6ddc8', .8)); n.box((1.62, .26, .05), (0, -.03, 2.06), g, .015); r = random.Random(3)
    for i in range(5):
        for j in range(2): n.box((.20, .006, .28), (-.54 + i * .27, -.085, 1.56 - j * .36), farbe(r.choice(('#f7f4ea', '#f7f4ea', '#e9d9a0', '#cfe0e2')), .7)); [n.box((.14, .004, .012), (-.54 + i * .27, -.089, 1.64 - j * .36 - k * .045), farbe('#6d7276', .7)) for k in range(4)]
    fest(n, (x, y, 0), rz); F = Flaeche('x', 0, -1); q = fest(F.feld(-.69, .69, 1.83, 1.98, .073, bildmat('amtlich', schriftbild('BEKANNTMACHUNGEN', 1.38, .15, '#2f4a45', '#f4efe0', px=700))), (x, y, 0), rz)
def umfeld():
    pf = platten('#bcab90', '#83745c', .24, .17, .5, .85, .012, .20); platte(pf, ((X0 - 1.6, X1 + 1.9, -.5, Y1 + 1.4),), 1, autos=((-9.5, -7.6, 0, 1), (1.5, -10.9, 2, -1)), leute=((-2.6, -4.6, 'geht1', 1.2), (3.4, -3.6, 'steht', .5), (4.2, -3.9, 'steht2', -1.2), (-7.6, -4.9, 'geht2', 1.7), (10.5, -13.9, 'geht2', -1.5), (-11.5, -14.1, 'geht1', 1.6)), radstaender=(9.0, 1.6))
    flaeche(X0 - 1.6, X1 + 1.9, -5.95, -.02, -.10, .006, pf); hb = beton('#c9bda6', False); n = Netz('bahn'); [n.box((.30, 5.88, .004), (x, -2.99, .008), hb) for x in (X0 - 1.45, X1 + 1.75)]; n.box((19.2, .30, .004), (.15, -5.75, .0085), hb); fest(n)
    brunnen(-5.35, -3.2); [fahnenmast(x, -4.6, c, 7.6, i) for i, (x, c) in enumerate(((6.1, '#2f6f8f'), (7.3, '#d9a23a')))]
    for x, y, rz in ((-7.75, -2.75, math.pi / 2), (-3.05, -2.7, -math.pi / 2)): fest(bank_netz(), (x, y, .006), rz)
    kuebel(-7.7, -.95, 61); kuebel(-3.5, -1.0, 62); kuebel(5.3, -1.15, 63); kuebel(7.4, -1.15, 64); schaukasten(9.0, -1.2, -.35)
    for o in H_.teile:      # der sinkende Turm selbst verliert keine Krümel, solange er ganz ist
        if o.get('top') and o['g'] in stk.TRAGEND: o['g'] = 'turm'

# ====================================================================== Einsturz
def _q(c): return (math.sin(c.x * 12.9898 + c.y * 78.233 + c.z * 37.719) * 43758.5453) % 1
def zone(o):
    """top = Turm, mitte = Loch in der Hausmitte, rechts = Fassade vor Ratssaal und Archiv, rest = bleibt stehen"""
    if o.get('top'): return 'top'
    c = Vector(o['heim']); g = o['g']; q = _q(c); dach = g in ('ziegel', 'kugel', 'first', 'sparren', 'gaube', 'dach')
    if c.z < ZS + .02 and g == 'decke': return 'rest'
    if dach:
        if c.y < YM + .3 and abs(c.x) < 3.4 + .5 * q: return 'mitte'
        if abs(c.x) < 2.2 + .8 * q and g != 'sparren': return 'mitte'
        return 'rest'
    if -RX - .02 < c.x < RX + .35 and c.y < .6 or abs(c.x) < 2.95 + .5 * q and c.y < 4.3 + .9 * q: return 'mitte'
    if 'ruecken' in o: return 'mitte'
    if c.z > Z1 - .30 and RX < c.x < 6.5 and c.y < .47: return 'rechts'
    if g in ('wand', 'decke') and abs(c.x) < 3.9 and c.y < 3.4 and q < .35: return 'mitte'
    return 'rest'
def lose(o):
    """linke Ecke des Risalits samt Brüstung: nicht verklebt, damit sie zerfällt und die linke Turmuhr frei wird"""
    c = o['heim']; return 'ruecken' in o or not o.get('top') and c[0] < -2.35 and c[1] < .5 and c[2] > ZS + .1
def start(o, c):
    g = o['g']; q = _q(c)
    if g == 'frei': return None
    z = zone(o)
    if o.name == H_.uhr.name: return None      # fliegt auf fester Bahn, siehe _uhrbahn
    if z == 'top': return TF
    if z == 'rest': return None
    if z == 'rechts': return .86
    if 'ruecken' in o: return RUECK[o['ruecken']][1]
    if c.z > ZD + .02 and abs(c.x) < 3.95 and c.y < YM + .35: return .40 + .06 * q      # Dach und Brüstung rund um den Turm sind weg, bevor er einsinkt
    if c.z > ZD + .02: return .50 + .12 * abs(c.x) + .1 * q
    if abs(c.x) > 2.9 and c.y > .6: return .75 + .3 * q
    return .10 + (.0 if c.z < Z1 - .02 else .12 if c.z < Z2 - .02 or c.y < RY and c.z < Z2 + .4 else .22) + .06 * q + .03 * max(0, c.y)
RUECK = ((.20, .50, -.7), (.32, .62, -.95), (.42, .72, -1.))                                                        # Zeiten und Weg, auf dem die linke Seitenwand des Risalits je Geschoss nach vorn rückt
def _tm(t):
    """Lage des sinkenden Turms zur Zeit t"""
    s = .5 * A_ * max(0., t - TS) ** 2; k = s / (.5 * A_ * (TF - TS) ** 2); P = Vector((0, 1., ZD)); return Matrix.Translation(P - Vector((0, 0, s))) @ Euler((-.055 * k ** 1.4, -.050 * k ** 1.4, .02 * k)).to_matrix().to_4x4() @ Matrix.Translation(-P)
def _uhrbahn(t, M0):
    """das große Zifferblatt: löst sich bei TU, fällt nach vorn auf den Platz, schlägt mit der Unterkante auf, kippt nach hinten und lehnt am Schutt, dem Betrachter zugewandt"""
    g = 9.81; r = 1.13; p0 = M0.translation; yb, zb, th0, th1 = -5.62, .34, math.radians(27), math.radians(47); zt = zb + r * math.cos(th0) + .06; T = (-2.2 + math.sqrt(2.2 ** 2 + 2 * g * (p0.z - zt))) / g; u = t - TU; ps, ro = math.radians(-19), math.radians(9)
    if u < T: q = u / T; c = Vector((p0.x - .45 * q, p0.y + (yb + r * math.sin(th0) - p0.y) * q, p0.z - 2.2 * u - g / 2 * u * u)); th = th0 * (.35 * q + .65 * ss(0, 1, q)); k = q
    else: w = u - T; th = th1 - (th1 - th0) * math.exp(-w / .17) * math.cos(w * 8.5); y = yb - .30 * (1 - math.exp(-w / .14)); c = Vector((p0.x - .45 - .06 * (1 - math.exp(-w / .14)), y + r * math.sin(th), zb + r * math.cos(th) + .06 + .10 * math.exp(-w / .10) * math.sin(min(math.pi, w * 22)))); k = 1.
    R = Matrix.Rotation(ps * k, 4, 'Z') @ Matrix.Rotation(-th, 4, 'X') @ Matrix.Rotation(ro * k, 4, 'Y') @ M0.to_3x3().to_4x4(); return Matrix.Translation(c) @ R
SPERR = (((6.1, -4.75, 0), (8.4, -4.45, 7.9)), ((6.6, -.1, 0), (8.2, .42, 9.)), ((-.9, -11.9, 0), (3.9, -9.9, 1.4)), ((-7.2, -5.0, 0), (-3.6, -1.4, 2.4)), ((4.9, -1.6, 0), (7.8, -.7, .8)))
def blattbahn(o, h, f0, versuch):
    r = random.Random(o.name + '_' * versuch); t0 = f0 / 50; P = Vector(o['heim']); vy = -r.uniform(4., 15.); v = Vector((r.uniform(-13., 4.), vy, -vy * r.uniform(.2, .62))); vs = r.uniform(.75, 1.6); w, ph, fr = r.uniform(0, TAU), r.uniform(0, TAU), r.uniform(.7, 1.25); am = r.uniform(.15, .5); dr = r.uniform(-2.5, 2.5); g0 = r.uniform(.012, .05); B = []
    for f in range(f0 + 2, 241, 3):
        u = f / 50 - t0; k = (1 - math.exp(-2.4 * u)) / 2.4; an = min(1., u * 1.5); q = P + v * k + Vector((math.cos(w), math.sin(w), 0)) * am * an * math.sin(TAU * fr * u + ph) - Vector((0, 0, vs * (u - k) + .10 * an * math.cos(2 * TAU * fr * u))); z = max(g0 - (.06 if -12.5 < q.y < -6. else 0.), q.z); q.z = z; b = min(1., max(0., (z - g0) / .5)); B.append((f, Matrix.Translation(q) @ Euler((an * b * .95 * math.cos(TAU * fr * u + ph), an * b * .6 * math.sin(TAU * fr * u + ph * 2), dr * (1 - math.exp(-u)))).to_matrix().to_4x4()))
    return B
def strasse(add):
    """die Straße liegt 6 cm tiefer als der Gehweg: Boden absenken, Gehwege als feste Platten darauf"""
    next(o for o in bpy.data.objects if o.name.startswith('boden_phys')).location.z -= .06; W = []
    for y0, y1 in ((-6., 60.), (-60., -12.5)): b = box('gehweg_phys', (120, y1 - y0, 1.), (0, (y0 + y1) / 2, -.5), beton()); b.hide_render = True; add(b, 'PASSIVE', 'BOX'); W.append(b)
    return W
def hilfe(add):
    for o in H_.teile:
        if o['g'] == 'kugel': o.rigid_body.collision_collections = [i == 9 + o['feld'] for i in range(20)]
    W = strasse(add); f0, f1, fu = round(TS * 50), round(TF * 50), round(TU * 50)
    def key(o, f, M): o.location = M.translation; o.rotation_euler = M.to_euler(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    def linear(o):
        for fc in stk._kurven(o):
            if fc.data_path in ('location', 'rotation_euler'): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    for o in H_.teile:
        h = Matrix.Translation(Vector(o['heim']))
        if o.get('top'):
            u = o.name == H_.uhr.name; e = fu if u else f1; [key(o, f, _tm(f / 50) @ h) for f in sorted({1, *range(f0, e, 3), e})]
            if u: [key(o, f, _uhrbahn(f / 50, _tm(fu / 50) @ h)) for f in [*range(fu + 1, 165), 240]]
            linear(o)
            if u:      # unsichtbare, glatte Scheibe dicht vor dem Zifferblatt: Trümmer rutschen ab, statt auf den Zahlen liegen zu bleiben
                n = Netz('schutz'); n.zyl((0, -.235, 0), (0, -.34, 0), 1.03, beton(), 32); q = n.fertig(); q.hide_render = True; b = add(q, 'PASSIVE', 'CONVEX_HULL'); b.kinematic = True; b.friction = 0.; W.append(q)
                [key(q, f, _tm(f / 50) @ h) for f in sorted({1, *range(f0, e, 3), e})]; [key(q, f, _uhrbahn(f / 50, _tm(fu / 50) @ h)) for f in [*range(fu + 1, 165), 240]]; linear(q)
        elif 'ruecken' in o:
            a, b, weg = RUECK[o['ruecken']]; [key(o, f, Matrix.Translation((0, w, 0)) @ h) for f, w in ((1, 0.), (round(a * 50), 0.), (round(b * 50), weg))]; linear(o)
        elif o['g'] == 'frei':
            # Papier: Windstoß nach vorn, dann pendelndes Sinken; auf festen Bahnen, damit kein Blatt an Trümmern hängen bleibt
            f0 = round(o['t0'] * 50)
            for versuch in range(60):
                B = blattbahn(o, h, f0, versuch)
                if not any(all(p - .3 < c < q + .3 for p, q, c in zip(a_, b_, M.translation)) for f, M in B for a_, b_ in SPERR): break
            key(o, 1, h); key(o, f0, h); [key(o, f, M) for f, M in B]
            linear(o)
    W += [druck(add, (-2.6, RY + W_ + .01, a), (2.6, RY + W_ + .05, b), (0, -.8, 0), t, .30) for a, b, t in ((ZS + .1, Z1 - DK - .06, .20), (Z1 + .06, Z2 - DK - .06, .32))]
    W += [druck(add, (RX + .1, Y0 + W_ + .01, a), (6.0, Y0 + W_ + .05, b), (0, -.72, 0), .90, .34) for a, b in ((Z1 + .06, Z2 - DK - .06), (Z2 + .06, ZD - DK - .06))]; return W
def druck(add, a, b, weg, t0, dauer, fps=50):
    """wie schieber(), steht aber von Anfang an unsichtbar bereit und springt danach weit genug weg, dass es unterwegs nichts trifft"""
    o = box('schieber', [abs(q - p) for p, q in zip(a, b)], [(p + q) / 2 for p, q in zip(a, b)], beton()); o.hide_render = True; r = add(o, 'PASSIVE', 'BOX'); r.kinematic = True; r.collision_collections = [i in (0, 3, 4) for i in range(20)]; p = Vector(o.location); f0, f1 = round(t0 * fps), round((t0 + dauer) * fps)
    for f, q in ((1, p), (f0, p), (f1, p + Vector(weg)), (f1 + 5, p + Vector(weg) * .6), (f1 + 6, p + Vector((0, 0, -9000)))): o.location = q; o.keyframe_insert('location', frame=f)
    for fc in stk._kurven(o): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    return o
PHYSIK = dict(bilder=240, kleber=.6, halt=1.3, schwach=0., trenn=lambda a, b: zone(a) != zone(b) or lose(a) or lose(b), hilfe=hilfe, kisten=(((-11.86, -8.52, -.06), (-7.14, -6.68, .86)), ((-11.6, -8.35, .5), (-9.2, -6.85, 1.42)), ((-13.6, -5.5, 0), (-13.4, -5.3, 5)), ((13.4, -5.5, 0), (13.6, -5.3, 5)), ((-6.7, -4.55, 0), (-4.0, -1.85, .68)), ((-5.55, -3.4, 0), (-5.15, -3.0, 2.63)), ((-5.95, -3.8, 1.5), (-4.75, -2.6, 1.85)), ((-3.9, -1.4, 0), (-3.2, -.6, .55)), ((6.02, -4.68, 0), (6.18, -4.52, 7)), ((7.22, -4.68, 0), (7.38, -4.52, 7)), ((-3.3, -3.6, 0), (-2.8, -1.8, .8)), ((-.88, -11.82, -.06), (3.88, -9.98, .86)), ((1.2, -11.6, .5), (3.0, -10.2, 1.39)), ((4.9, -1.55, 0), (5.7, -.75, .6)), ((7.0, -1.55, 0), (7.8, -.75, .6))))
LICHT_AUS = 99.
KAMERA = dict(ziel=(-0.22, 2.2, 8.2), azimut=-30, hoehe=23, weite=23.2)
STAUB = dict(anzahl=230, gr=1.05, kraft=.21)
