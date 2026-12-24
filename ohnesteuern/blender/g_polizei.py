"""Polizeiwache der 1970er: Erdgeschoss aus Naturstein, Obergeschoss in cremefarbenem Putz mit Fensterband, umlaufendes blaues Band, Vordach mit zwei blauen Kugelleuchten, Garage mit zwei Sektionaltoren, abgespannter Funkmast.
Einsturz: Die rechten Abspannseile reißen, der Mast knickt in der Mitte und schlägt links aufs Dach. Dort bricht das Dach ein, die Vorderwand reißt von links nach rechts auf wie ein Reißverschluss, die Büros liegen offen, dann sackt der Bau zusammen. Die Garage bleibt halb stehen."""
from umfeld import *
from mathutils import Quaternion
D_ = .36; X0, X1, Y0, Y1 = -8.6, 2.6, 0., 9.4; ZS = .16; Z1 = 3.16; Z2 = 3.42; Z3 = 6.42; ZD = 6.68; ATT = .46      # Sockel, Decke über EG, Boden OG, Decke über OG, Dach
GX0, GX1, GY0, GY1 = X1 + .006, 8.6, 1.1, 8.3; GZ = 2.90; GD = 3.12                                                       # Garage
B0, B1 = 2.95, 3.66                                                                                                       # blaues Band
TX = -1.85                                                                                                                # Mitte des Eingangs
# Mast: Fuß, Fallrichtung, Teilstücke
MF = Vector((.95, 5.75, ZD + .22)); RI = Vector((-.965, -.262, 0)).normalized(); ML, MN = 1.1, 10; KN = 5; AL, AU = math.radians(44), math.radians(123); T_AUF = 1.22; T_SACK = 3.05
TREFF = MF + RI * 7.3                                                                                                     # hier schlägt die Spitze auf
BLAU = lambda: farbe('#1c4c8f', .34, .05, .5, .06); STEIN = lambda: quaderstein('#c3b8a3', '#877d6b', 1.18, .60); HELL = lambda: beton('#d8d0bf', False); DUNKEL = lambda: farbe('#46525c', .45, .3, .1); PUTZ = lambda: putz('#f8ecd0', .30)
HAUS = {}

# ====================================================================== Einrichtung
def aktenregal(H, x, y, z, b=1.5, h=2.0, rz=0., seed=1):
    """Stahlregal mit beschrifteten Ordnern, offen nach −y vor der Drehung"""
    r = random.Random(seed); n = Netz('aktenregal'); n.X = lage((x, y, z + .003), (0, 0, rz)); m = farbe('#9aa5ab', .4, .5); t = .34; k = 5; we = farbe('#f4f1e8', .7); [n.box((.03, t, h), (p * (b / 2 - .015), 0, h / 2), m) for p in (-1, 1)]; n.box((b, .01, h), (0, t / 2 - .005, h / 2), m); [n.box((b - .06, t - .02, .022), (0, 0, .012 + i * (h - .025) / k), m) for i in range(k + 1)]
    for i in range(k):
        u = -b / 2 + .06; F = r.choice((('#2c4f7c', '#27466e'), ('#3b4147', '#2f3439'), ('#5c7f94', '#2c4f7c'), ('#c9b98f', '#3b4147')))
        while u < b / 2 - .11:
            if r.random() < .88: n.box((.072, .26, .31), (u + .04, -.02, .03 + i * (h - .025) / k + .155), farbe(r.choice(F), .6), .004); n.box((.045, .004, .10), (u + .04, -.153, .03 + i * (h - .025) / k + .20), we)
            u += .078
    return H.teil(n, 'moebel', 60)
def spind(H, x, y, z, rz=0., k=3, c='#7d97a8'):
    """Reihe aus k Stahlspinden mit Lüftungsschlitzen und Griffen"""
    n = Netz('spind'); n.X = lage((x, y, z + .003), (0, 0, rz)); g = farbe('#8d979c', .4, .5); m = farbe(c, .4, .3, .2); dk = farbe('#2b3338', .5); b = .42; n.box((k * b, .48, 1.80), (0, .012, .98), g, .008); n.box((k * b - .04, .42, .08), (0, .03, .04), dk)
    for i in range(k): u = (i - (k - 1) / 2) * b; n.box((b - .03, .016, 1.70), (u, -.238, .98), m, .006); [n.box((.20, .006, .012), (u, -.248, zz), dk) for zz in (1.70, 1.66, 1.62, .34, .30, .26)]; n.box((.02, .02, .12), (u + .13, -.255, 1.02), farbe('#d5d9db', .3, .9)); n.box((.10, .004, .05), (u, -.248, 1.48), farbe('#f4f1e8', .7))
    return H.teil(n, 'moebel', 70)
def gitter(H, x0, x1, y, z0, z1, tuer=False):
    """Gitterfeld der Zelle in der Ebene y"""
    n = Netz('gitter'); st = farbe('#4a555d', .4, .7); w = x1 - x0; [n.box((.05, .05, z1 - z0), (x, y, (z0 + z1) / 2), st, .006) for x in (x0 + .025, x1 - .025)]; [n.box((w - .10, .045, .05), ((x0 + x1) / 2, y, z), st, .004) for z in (z0 + .03, z0 + 1.05, z1 - .03)]; k = round((w - .1) / .115)
    [n.zyl((x0 + .05 + (w - .1) * i / k, y, z0 + .05), (x0 + .05 + (w - .1) * i / k, y, z1 - .05), .013, st, 8) for i in range(1, k)]
    if tuer: n.box((.16, .09, .24), (x1 - .14, y - .02, z0 + 1.05), farbe('#2f383e', .4, .6), .01); n.zyl((x1 - .14, y - .06, z0 + 1.10), (x1 - .14, y - .14, z0 + 1.10), .02, farbe('#d0d4d6', .3, .9), 10)
    return H.teil(n, 'moebel', 45)
def buerostuhl(H, x, y, z, rz=0., c='#2f4a68'):
    n = Netz('buerostuhl'); n.X = lage((x, y, z + .003), (0, 0, rz)); m = farbe(c, .85); s = farbe('#2a2e31', .5, .3); n.box((.48, .46, .08), (0, 0, .48), m, .03); n.box((.44, .07, .52), (0, .23, .84), m, .03); n.zyl((0, 0, .08), (0, 0, .44), .028, s, 10); [n.box((.28, .045, .03), (.14 * math.cos(a), .14 * math.sin(a), .075), s, .004, (0, 0, a)) for a in np.arange(5) * TAU / 5]; [n.zyl((.27 * math.cos(a) - .02, .27 * math.sin(a), .032), (.27 * math.cos(a) + .02, .27 * math.sin(a), .032), .03, s, 10) for a in np.arange(5) * TAU / 5]; n.box((.05, .05, .34), (0, .235, .56), s); return H.teil(n, 'moebel', 11)
def pflanze(H, x, y, z, h=1.1, seed=1):
    r = random.Random(seed); n = Netz('pflanze'); n.dreh([(0, 0), (.14, 0), (.18, .30), (.155, .30), (.15, .26), (0, .26)], (x, y, z + .003), farbe('#d9d3c4', .6), 16); g = [farbe('#4f7a35', .5), farbe('#3c6430', .5)]
    for i in range(26):
        a = r.random() * TAU; l = r.uniform(.45, 1.) * h * .62; e = r.uniform(.72, 1.42); p = Vector((x, y, z + .28)); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s = Vector((-math.sin(a), math.cos(a), 0)) * .045; q = p + d * l * .6; t = p + d * l + Vector((0, 0, -.10 * l)); n.flach([p - s * .2, q - s, t, q + s, p + s * .2], g[i % 2])
    return H.teil(n, 'moebel', 12)
def tresen(H, x, y, z, b, seed):
    n = Netz('tresen'); X = (x, y, z + .003); h = holz('#b98a55', '#8f6638', 2); n.X = lage(X); n.box((b - .006, .10, 1.02), (0, -.24, .51), h); [n.box((b - .006, .012, .05), (0, -.296, q), BLAU(), .003) for q in (.30, .86)]; n.box((b - .006, .012, .10), (0, -.294, .06), DUNKEL()); n.box((b - .004, .36, .045), (0, -.17, 1.045), farbe('#e9e4d6', .3, 0, .4), .008); n.box((b - .006, .55, .03), (0, .09, .74), farbe('#e9e4d6', .4), .006); [n.box((.03, .5, .70), (p * (b / 2 - .03), .08, .36), farbe('#a9b2b6', .5)) for p in (-1, 1)]
    if seed == 1: n.box((.36, .03, .25), (-.1, .10, 1.0), farbe('#1d2023', .3, 0, .4), .008); n.box((.04, .04, .12), (-.1, .11, .82), DUNKEL()); n.box((.20, .14, .012), (-.1, .11, .762), DUNKEL())
    if seed == 2: n.box((.22, .20, .05), (.2, .05, .785), farbe('#2b2f33', .4), .015); n.box((.05, .20, .04), (.12, .05, .83), farbe('#2b2f33', .4), .015); n.box((.30, .22, .04), (-.25, .06, .78), farbe('#f4f1e8', .8))
    if seed == 0: n.box((.30, .21, .10), (0, -.16, 1.12), farbe('#e7e0cc', .8), .004)
    return H.teil(n, 'moebel', 70)
def stadtplan(b=2.2, h=1.3, seed=3):
    """erfundener Stadtplan als Bild: Blöcke, Straßen, Fluss, Park, ein paar Nadeln"""
    r = random.Random(seed); W, Q = 880, 520; im = Image.new('RGB', (W, Q), '#e8e2d2'); d = ImageDraw.Draw(im); X = [0]; Y = [0]
    while X[-1] < W: X.append(X[-1] + r.randint(42, 88))
    while Y[-1] < Q: Y.append(Y[-1] + r.randint(38, 74))
    for a, b_ in zip(X, X[1:]):
        for c, e in zip(Y, Y[1:]): d.rectangle((a + 5, c + 5, b_ - 5, e - 5), fill=r.choice(('#d9cfb8', '#d3c8ae', '#dcd4c0', '#bcd0a0', '#d9cfb8', '#cdbfa4')))
    d.line([(-20, 330), (190, 300), (360, 392), (560, 330), (900, 420)], fill='#8fbad0', width=44, joint='curve'); d.line([(120, -10), (250, 220), (520, 250), (640, 540)], fill='#f3c86a', width=13); d.line([(-10, 120), (400, 90), (900, 190)], fill='#f3c86a', width=13); d.line([(-10, 120), (400, 90), (900, 190)], fill='#ffffff', width=4)
    for i in range(9): x, y = r.randint(60, W - 60), r.randint(50, Q - 50); c = '#d0323c' if i < 2 else '#1c4c8f'; d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=c, outline='#ffffff', width=3)
    d.rectangle((0, 0, W - 1, Q - 1), outline='#8a7a5a', width=8); return im
def pinnwand(b=1.6, h=.95, seed=5):
    r = random.Random(seed); W, Q = 640, 380; im = Image.new('RGB', (W, Q), '#b98f5e'); d = ImageDraw.Draw(im)
    for i in range(5):
        for j in range(2):
            if r.random() < .15: continue
            x, y = 26 + i * 122 + r.randint(-6, 8), 24 + j * 172 + r.randint(-6, 12); w, q = r.randint(82, 104), r.randint(118, 142); c = r.choice(('#faf8f1', '#faf8f1', '#f3e39b', '#cfe0ea', '#f0ddd0')); d.rectangle((x, y, x + w, y + q), fill=c); z = y + 14
            if r.random() < .4: d.rectangle((x + 14, y + 14, x + w - 14, y + 66), fill=r.choice(('#7e97a8', '#a8947a', '#6f8a6a'))); z = y + 78
            while z < y + q - 12: d.line((x + 12, z, x + w - r.randint(12, 42), z), fill='#6a6a66', width=4); z += 13
            d.ellipse((x + w / 2 - 5, y - 2, x + w / 2 + 5, y + 8), fill='#1c4c8f')
    return im
def tafel(H, q, u, z, b, h, im, name, achse='x', aussen=-1, rahmen='#8a9298'):
    """Bild im Rahmen an einer Innenwand, 6 mm vor der Wand"""
    F = Flaeche(achse, q, aussen); n = Netz('wandtafel'); F.kiste(n, u - b / 2 - .03, u + b / 2 + .03, .006, .03, z - h / 2 - .03, z + h / 2 + .03, farbe(rahmen, .4, .5), .004); o = H.teil(n, 'moebel', 10); H.kind(o, F.feld(u - b / 2, u + b / 2, z - h / 2, z + h / 2, .033, bildmat(name, im, .6, .05))); return o

# ====================================================================== Fassade
def band(H, F, u0, u1, z0=B0, z1=B1, t=.13, st=1.55):
    """blaues Band in Kassetten mit heller Zierlinie oben und unten"""
    k = max(1, round((u1 - u0) / st)); bl, we = BLAU(), farbe('#eef1f2', .35, 0, .3)
    for i in range(k): a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k - .007; n = Netz('band'); F.kiste(n, a, b, .004, t, z0, z1, bl, .010); [F.kiste(n, a, b, t - .01, t + .012, z, z + .045, we, .004) for z in (z0 + .05, z1 - .095)]; H.teil(n, 'gesims', 110)
def fenstergitter(H, F, u0, u1, z0, z1):
    n = Netz('fenstergitter'); st = farbe('#3b454c', .45, .6); [F.kiste(n, u0 - .05, u1 + .05, .045, .065, z, z + .035, st) for z in (z0 + .06, (z0 + z1) / 2, z1 - .10)]; k = round((u1 - u0) / .13); [n.zyl(F.p(u0 + (u1 - u0) * i / k, .055, z0 - .03), F.p(u0 + (u1 - u0) * i / k, .055, z1 + .03), .011, st, 8) for i in range(k + 1)]; H.teil(n, 'gewaende', 12)
def sektionaltor(H, F, u0, u1, z0, z1, nr):
    """fünf Sektionen mit Rippen, eine Fensterreihe, seitliche Zargen, Nummer"""
    fb = farbe('#e2e4e1', .4, .1, .2); dk = farbe('#1b2429', .08, 0, 1.); ra = farbe('#5a666e', .45, .4); n = Netz('tor'); k = 5; h = (z1 - z0 - .10) / k; b0, b1 = u0 + .10, u1 - .10
    for i in range(k):
        z = z0 + .012 + i * h; F.kiste(n, b0, b1, -.17, -.12, z, z + h - .014, fb, .008)
        if i == 3:
            m = 4; w = (b1 - b0) / m
            for j in range(m): F.kiste(n, b0 + (j + .14) * w, b0 + (j + .86) * w, -.122, -.108, z + .09, z + h - .11, farbe('#c3c9cb', .4, .4), .004); F.kiste(n, b0 + (j + .19) * w, b0 + (j + .81) * w, -.112, -.104, z + .115, z + h - .135, dk, .002)
        else: [F.kiste(n, b0 + .04, b1 - .04, -.122, -.112, z + q * h, z + q * h + .02, farbe('#c9cdca', .45, .1), .003) for q in (.30, .62)]
    F.stab(n, (u0 + u1) / 2, z0 + .32, z0 + .36, -.06, .012, DUNKEL()); F.kiste(n, (u0 + u1) / 2 - .16, (u0 + u1) / 2 + .16, -.11, -.07, z0 + .33, z0 + .37, DUNKEL(), .006); H.teil(n, 'tor', 90); n = Netz('zarge'); [F.kiste(n, x, x + .09, -.20, .018, z0, z1, ra, .008) for x in (u0 + .003, u1 - .093)]; F.kiste(n, u0 + .095, u1 - .095, -.20, .018, z1 - .09, z1 - .003, ra, .008); H.teil(n, 'rahmen', 30)
def kamera_wand(H, F, u, z):
    n = Netz('kameraauge'); w = farbe('#eceeee', .4); F.kiste(n, u - .05, u + .05, .004, .03, z - .05, z + .05, w, .006); n.zyl(F.p(u, .03, z), F.p(u, .20, z - .02), .018, w, 10); n.zyl(F.p(u - .11, .24, z - .02), F.p(u + .13, .20, z - .10), .05, w, 14); n.zyl(F.p(u + .13, .20, z - .10), F.p(u + .145, .197, z - .105), .038, farbe('#14181b', .1, 0, 1.), 14); H.teil(n, 'lampe', 2)

def innenwand(H, achse, a, b, q, z0, z1, m, tueren=()):
    """wie trennwand, aber mit hellem Kalksandstein als Bruchfläche"""
    H.wand(achse, a, b, q, z0, z1, m, [of(t - .5, t + .5, z0, z0 + 2.1, 'loch') for t in tueren], .14, -1, bruchziegel('#ddd7c9', '#cbc3b3', '#b3ab9b'), m, .8)

# ====================================================================== Funkmast
def mast(H):
    st = farbe('#dfe4e6', .38, .25, .2, .06); hell = farbe('#f2f3f1', .4, 0, .3); dk = farbe('#2b3236', .5, .3); w = .27
    H.quader((MF.x - .62, MF.y - .62, ZD + .003), (MF.x + .62, MF.y + .62, MF.z - .004), HELL(), bruchbeton(), 4, None, 'dach')
    def neu(n, oben, kg): o = H.teil(n, 'mast', kg); o['mast'] = oben; return o
    E = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for i in range(MN):
        if i in (0, KN, KN + 3): n = Netz('mastteil')
        a, b = MF.z + i * ML + .004, MF.z + (i + 1) * ML - .004; P = lambda e, z: (MF.x + e[0], MF.y + e[1], z)
        for e in E: n.zyl(P(e, a), P(e, b), .034, st, 10); n.box((.13, .13, .022), P(e, a + .011), st); n.box((.13, .13, .022), P(e, b - .011), st)
        for j in range(4):
            p, q = E[j], E[(j + 1) % 4]; zz = [a + .03, (a + b) / 2, b - .03]; n.zyl(P(p, zz[0]), P(q, zz[0]), .017, st, 6); n.zyl(P(p, zz[0]), P(q, zz[1]), .015, st, 6); n.zyl(P(q, zz[1]), P(p, zz[2]), .015, st, 6); n.zyl(P(p, zz[1]), P(q, zz[1]), .013, st, 6)
        if i in (KN - 1, KN + 2, MN - 1): neu(n, int(i >= KN), 210 if i < KN else 120)
    # Antennen (hängen nur bis zum Aufschlag am Mast): Sektorfelder oben, Richtfunkschüssel, Stabantennen, Warnlicht
    zt = MF.z + MN * ML
    for k in range(3): a = math.radians(-115 + 120 * k); d = Vector((math.cos(a), math.sin(a), 0)); n = Netz('sektor'); n.X = lage((MF.x + d.x * .62, MF.y + d.y * .62, zt - 1.25), (0, 0, a + math.pi / 2)); n.box((.30, .13, 1.7), (0, 0, 0), hell, .04); [n.box((.06, .195, .06), (0, .163, q), dk) for q in (-.5, .5)]; neu(n, 1, 14)
    n = Netz('schuessel'); a = Vector((-.62, -.78, .05)).normalized(); m = Vector((MF.x, MF.y, zt - 3.3)) + a * .72; n.dreh([(0, 0), (.20, .025), (.38, .09), (.52, .18), (.54, .18), (.54, -.02), (.42, -.10), (0, -.14)], m, hell, 28, a); n.zyl(m + a * .02, m + a * .34, .025, dk, 8); n.zyl(m + a * .34, m + a * .40, .06, dk, 12); n.zyl(m - a * .14, m - a * .32, .05, dk, 10); neu(n, 1, 18)
    n = Netz('trommel'); a = Vector((.9, -.42, 0)).normalized(); m = Vector((MF.x, MF.y, zt - 4.2)) + a * .60; n.zyl(m, m + a * .26, .30, hell, 24); n.zyl(m - a * .22, m, .05, dk, 10); neu(n, 1, 12)
    n = Netz('dipole'); [(n.zyl((MF.x - .35, MF.y - .35, z), (MF.x - .75, MF.y - .62, z), .016, st, 6), n.zyl((MF.x - .75, MF.y - .62, z - .55), (MF.x - .75, MF.y - .62, z + .55), .020, hell, 8)) for z in (MF.z + 2.9, MF.z + 4.2)]; neu(n, 0, 10)
    n = Netz('mastspitze'); n.box((.74, .74, .04), (MF.x, MF.y, zt + .02), dk); [n.zyl((MF.x + x, MF.y + y, zt + .04), (MF.x + x, MF.y + y, zt + l), .018, hell, 8, .010) for x, y, l in ((-.28, -.28, 1.25), (.28, .28, 1.0), (.28, -.28, .8))]; n.zyl((MF.x, MF.y, zt + .04), (MF.x, MF.y, zt + .16), .07, dk, 14); n.zyl((MF.x, MF.y, zt + .16), (MF.x, MF.y, zt + .34), .075, licht('#ff2a22', 2.2), 14, .05); neu(n, 1, 14)
    # Abspannseile: (Ankerpunkt, Höhe am Mast, Teilstück); die rechten reißen am Anker
    SE = []; se = farbe('#79848b', .35, .6)
    for ax, ay, az, fest_ in ((-4.55, 1.0, ZD, 1), (-4.55, 8.55, ZD, 1), (7.75, 2.05, GD, 0), (7.75, 7.45, GD, 0)):
        n = Netz('anker'); n.box((.44, .44, .26), (ax, ay, az + .135), HELL(), .02); n.ring(.07, (ax, ay, az + .33), se, .016, 14, 6, (1, 0, 0)); an = H.teil(n, 'dach', 60)
        for hz, i in ((4.95, 4), (9.65, 8)):
            e = Vector((math.copysign(w, ax - MF.x), math.copysign(w, ay - MF.y), 0)); p, q = MF + e + Vector((0, 0, hz)), Vector((ax, ay, az + .40)); k = max(6, round((q - p).length / 1.15)); K = []
            for j in range(k):
                a, b = p.lerp(q, j / k), p.lerp(q, (j + 1) / k); n = Netz('seil'); n.zyl(a, b, .0165, se, 6)
                if j == k - 1: n.zyl(a.lerp(b, .55), a.lerp(b, .9), .032, se, 8)
                if j in (k // 3, 2 * k // 3): c = a.lerp(b, .5); u = (b - a).normalized(); [n.zyl(c + u * v, c + u * (v + .05), .045, dk, 10) for v in (-.09, 0, .09)]
                K.append((H.teil(n, 'seil', 2.5), a, b))
            SE.append((K, int(i >= KN), fest_, p, q))
    HAUS['seile'] = SE
STOSS['saeule'] = (0, 4); STOSS['mast'] = (0, 3, 4); STOSS['seil'] = (6,)

# ====================================================================== Haus
class Wache(Haus):
    """Scheiben zerfallen in viele kleine, dünne Scherben (vorn feiner als hinten), sonst liegen auf der Geschosskante große Platten wie Folie"""
    def quader(s, a, b, m, kern=None, n=1, seiten=None, gruppe='wand', dichte=1.):
        if gruppe == 'glas': a, b = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]; k = 0 if b[0] - a[0] < b[1] - a[1] else 1; c = (a[k] + b[k]) / 2; a[k], b[k] = c - .004, c + .004; n = round(n * (4 if b[1] < D_ else 2))
        return super().quader(a, b, m, kern, n, seiten, gruppe, dichte)
def kuerzen(H, n0, lim=1.45):
    """lange, schmale Wandstücke (Pfeiler, Hausecken) ab Teil n0 quer teilen, damit keine glatten Balken durch die Luft fliegen"""
    r = random.Random(23)
    for o in [o for o in H.teile[n0:] if o['g'] == 'wand']:
        me = o.data; h = Vector(o['heim']); V = np.array([list(v.co + h) for v in me.vertices]); lo, hi = V.min(0), V.max(0); d = hi - lo; a = int(np.argmax(d)); m = list(me.materials)
        if d[a] < lim or sorted(d)[1] > .5 * d[a]: continue
        se = {}
        for f in me.polygons:
            if f.material_index > 1: k = max(range(3), key=lambda q: abs(f.normal[q])); se[('-' if f.normal[k] < 0 else '+') + 'xyz'[k]] = m[f.material_index]
        k = math.ceil(d[a] / 1.1); P = []
        for i in range(k): q = [(lo[j] + hi[j]) / 2 + r.uniform(-.16, .16) * d[j] for j in range(3)]; q[a] = lo[a] + d[a] * (i + .5 + r.uniform(-.13, .13)) / k; P.append(Vector(q))
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.translate(bm, verts=bm.verts[:], vec=h); H.teile.remove(o); bpy.data.objects.remove(o); [H._stueck(q, m[0], m[1], se, 'wand', 1.) for q in zerlegen(bm, P)]
def bauen():
    KRUEMEL['mats'] = [farbe('#c9bfac', .95), farbe('#b3a994', .95), farbe('#8f897e', .95), farbe('#d9d2c2', .95)]; H = Wache(7); HAUS['H'] = H; r = random.Random(11); stein, hell, dkl, pz, bl = STEIN(), HELL(), DUNKEL(), PUTZ(), BLAU(); ra = farbe('#e9ebea', .4, .1, .2); ran = farbe('#3f4b55', .4, .4, .2); innen = farbe('#ece7da', .85); lino = platten('#93836b', '#75674f', .62, .62, 0, .5, .008, .12); fl = platten('#c9c3b4', '#a39c8b', .40, .40, 0, .35, .008, .10); stoff = ('#e8e3d4', '#8ea6b6', '#dfe3e2', '#d9c48f')
    bb = bruchbeton()
    H.quader((X0 - .05, Y0 - .05, 0), (X1, Y1 + .05, ZS), beton('#a39c8d'), bb, 26, {'+z': fl}, 'decke'); H.quader((TX - 2.25, -1.95, 0), (TX + 2.25, -.055, ZS - .004), hell, bb, 5, {'+z': platten('#b9b3a6', '#8f897c', .45, .45)}, 'decke'); H.quader((TX - 2.25, -2.30, 0), (TX + 2.25, -1.955, ZS * .5), hell, bb, 3, None, 'decke')
    F = {}
    # ---------- Erdgeschoss: Zelle links mit vergitterten Fenstern, Wache mit Eingang
    klein = lambda a, b: of(a, b, ZS + 1.55, ZS + 2.32, nx=2, rahmen=ra, bankmat=hell, gewaende=hell); f0 = lambda a, b, n, ro=0.: of(a, b, ZS + .85, ZS + 2.42, nx=n, nz=2, kaempfer=.72, rahmen=ra, bankmat=hell, gewaende=hell, rollo=ro, stoff=r.choice(stoff))
    V = [klein(-8.05, -7.05), klein(-6.55, -5.55), f0(-5.0, -3.62, 2, .35), of(TX - 1.12, TX + 1.12, ZS, ZS + 2.44, 'tuer', 2, blatt=ran, rahmen=ran, glasanteil=.90, oberlicht=.34), f0(-.12, 2.08, 3, .22)]
    LI = [klein(1.15, 2.15), klein(3.75, 4.75), of(6.35, 7.35, ZS, ZS + 2.30, 'tuer', 1, blatt=farbe('#3c5872', .4, .2, .3), rahmen=ran, glasanteil=0)]
    n0 = len(H.teile); F[0] = H.geschoss(X0, X1, Y0, Y1, ZS, Z1, stein, V, reihe(X0 + .5, X1 - .5, 5, 1.3, ZS + .85, ZS + 2.42, rahmen=ra, bankmat=hell), LI, [], innen=innen, kern=bb); [fenstergitter(H, F[0][0], a, b, ZS + 1.55, ZS + 2.32) for a, b in ((-8.05, -7.05), (-6.55, -5.55))]; [fenstergitter(H, F[0][2], a, b, ZS + 1.55, ZS + 2.32) for a, b in ((1.15, 2.15), (3.75, 4.75))]
    H.decke(X0, X1, Y0, Y1, Z1, Z2, lino, rand=stein); innenwand(H, 'y', Y0 + D_, 5.43, -5.2, ZS, Z1, innen); innenwand(H, 'x', X0 + D_, X1 - D_, 5.5, ZS, Z1, innen, (-2.9,)); innenwand(H, 'y', 5.57, Y1 - D_, -2.0, ZS, Z1, innen, (7.4,))
    # ---------- Obergeschoss: Fensterband zwischen zwei Betongesimsen
    zf0, zf1 = Z2 + .95, Z2 + 2.38; f1 = lambda a, b, n, bw: [dict(o, rollo=r.choice((0, 0, .22, .4, 0, .3)), stoff=r.choice(stoff)) for o in reihe(a, b, n, bw, zf0, zf1, nx=2, rahmen=ra, bankmat=hell)]
    VO, LO, RO = f1(-8.25, 2.25, 7, 1.34), f1(.50, 7.30, 4, 1.54), f1(1.2, 8.4, 4, 1.4); F[1] = H.geschoss(X0, X1, Y0, Y1, Z2, Z3, pz, VO, f1(-8.25, 2.25, 6, 1.3), LO, RO, innen=innen, kern=bruchziegel('#b98268', '#a56e55', '#cfc5b4')); kuerzen(H, n0)
    bpy.context.view_layer.update()
    for o in H.teile:
        if o['g'] == 'wand' and Z2 < o['heim'][2] < Z3 and min(max(o.dimensions[0], .001 if o.dimensions[1] < .3 else 9), max(o.dimensions[1], .001 if o.dimensions[0] < .3 else 9)) < .3 and max(o.dimensions[0], o.dimensions[1]) < .40: o['g'] = 'saeule'
    for F_, O, (g0, g1) in ((F[1][0], VO, (X0 - .10, X1 + .10)), (F[1][2], LO, (Y0 + .0, 7.55))):
        U = sorted([(o['u0'], o['u1']) for o in O]); H.gesims(F_, g0, g1, zf0 - .215, hell, ((.05, .05), (.10, .11))); H.gesims(F_, g0, g1, zf1 + .012, hell, ((.10, .05), (.22, .10)))
        for (a, b), (c, d) in zip(U, U[1:]): n = Netz('pfeiler'); F_.kiste(n, b + .004, c - .004, .004, .035, zf0 - .045, zf1, dkl, .006); H.teil(n, 'gewaende', 14)
    innenwand(H, 'x', X0 + D_, X1 - D_, 5.5, Z2, Z3, innen, (-6.0, -2.4, 1.4)); [innenwand(H, 'y', Y0 + D_, 5.43, q, Z2, Z3, innen) for q in (-4.9, -1.3)]; [innenwand(H, 'y', 5.57, Y1 - D_, q, Z2, Z3, innen, (6.5,)) for q in (-4.9, -1.3)]
    # ---------- Dach
    H.decke(X0, X1, Y0, Y1, Z3, ZD, kies(), rand=dkl, n=52); H.attika(X0 - .06, X1 + .06, Y0 - .06, Y1 + .06, ZD, ATT, dkl, .26, bb, farbe('#b9c0c4', .35, .7), 1.2)
    H.gesims(F[1][0], X0 - .06, X1 + .06, Z3 - .12, hell, ((.05, .115),)); H.gesims(F[1][2], Y0, Y1, Z3 - .12, hell, ((.05, .115),))
    # ---------- Garage
    gp = STEIN(); T = ((GX0 + .34, GX0 + 2.86), (GX0 + 3.14, GX1 - .34)); gz = .05; H.quader((GX0, GY0, 0), (GX1, GY1, gz - .003), beton('#8f8b82', False), bb, 8, None, 'decke')
    Fg = H.wand('x', GX0, GX1, GY0 + .15, gz, GZ, gp, [of(a, b, gz, gz + 2.42, 'loch') for a, b in T], .30, -1, innen=innen, kern=bb); H.wand('x', GX0, GX1, GY1 - .15, gz, GZ, gp, [of(4.6, 6.4, 1.5, 2.2, nx=3, rahmen=ra)], .30, 1, innen=innen, kern=bb); Fr = H.wand('y', GY0 + .30, GY1 - .30, GX1 - .15, gz, GZ, gp, [of(2.6, 4.2, 1.45, 2.3, nx=2, rahmen=ra, bankmat=hell), of(5.4, 7.0, 1.45, 2.3, nx=2, rahmen=ra, bankmat=hell)], .30, 1, innen=innen, kern=bb)
    for i, (a, b) in enumerate(T): sektionaltor(H, Fg, a, b, gz, gz + 2.42, i + 1)
    H.decke(GX0, GX1, GY0, GY1, GZ, GD, kies(), rand=gp, n=22); H.attika(GX0, GX1, GY0, GY1, GD, .50, dkl, .22, bb, farbe('#b9c0c4', .35, .7), 1.3)
    # ---------- blaues Band rundum und das Schild über dem Eingang
    s0, s1 = TX - 2.35, TX + 2.35; band(H, F[0][0], X0 - .13, s0 - .006); band(H, F[0][0], s1 + .006, X1 + .13); band(H, F[0][2], Y0, Y1 + .13); band(H, F[0][3], Y0, GY0 - .15); band(H, Fg, GX0 + .14, GX1 + .13); band(H, Fr, GY0, GY1)
    we = farbe('#eef1f2', .35, 0, .3); n0 = len(H.teile); H.buchstaben(F[0][0], 'POLIZEI', TX, 3.525, .72, farbe('#fbfaf5', .3, 0, .3), .09, t=.202, luft=.15); BU = H.teile[n0:]; del H.teile[n0:]; xs = [([v.co.x + o['heim'][0] for v in o.data.vertices], o) for o in BU]; xs = sorted([(min(q), max(q), o) for q, o in xs], key=lambda q: q[0]); cut = [s0, (xs[1][1] + xs[2][0]) / 2, (xs[4][1] + xs[5][0]) / 2, s1]      # die Buchstaben sitzen fest auf drei Tafeln: PO, LIZ, EI
    for a, b in zip(cut, cut[1:]):
        n = Netz('blende'); F[0][0].kiste(n, a, b - .005, .004, .20, 2.91, 4.13, bl, .012); [F[0][0].kiste(n, a, b - .005, .19, .215, z, z + .05, we, .005) for z in (2.95, 4.04)]; t_ = H.teil(n, 'gesims', 130)
        for q0, q1, o in xs:
            if a < (q0 + q1) / 2 < b: me = o.data; me.transform(Matrix.Translation(Vector(o['heim']))); H.kind(t_, me); bpy.data.objects.remove(o)
    # ---------- Vordach auf zwei Stahlstützen, blaue Kugelleuchten, Klingel, Kameras
    vx0, vx1 = TX - 2.05, TX + 2.05; H.quader((vx0, -1.80, 2.66), (vx1, -.045, 2.86), hell, bb, 6, None, 'decke'); [H.teil(Netz('blech').box(g, m, dkl, .006), 'blech', 6) for g, m in (*(((4.18 / 3 - .003, .03, .24), (TX + q * 4.18 / 3, -1.82, 2.76)) for q in (-1, 0, 1)), ((.03, 1.745, .24), (vx0 - .022, -.93, 2.76)), ((.03, 1.745, .24), (vx1 + .022, -.93, 2.76)), ((vx1 - vx0, .034, .05), (TX, -.026, 2.892)))]
    for x in (vx0 + .18, vx1 - .18): n = Netz('stuetze'); n.zyl((x, -1.62, ZS), (x, -1.62, 2.655), .05, dkl, 14); n.box((.22, .22, .02), (x, -1.62, ZS + .012), dkl); H.teil(n, 'saeule', 40)
    n = Netz('spots'); [n.zyl((TX + q, -.95, 2.654), (TX + q, -.95, 2.625), .10, licht('#fff0d0', 7.), 16) for q in (-1.1, 0, 1.1)]; H.teil(n, 'leuchte', 3); H.lampe(TX, -.95, 2.60, 3.2, 1.4, 26)
    for x in (TX - 2.62, TX + 2.62):
        n = Netz('kugelleuchte'); y = -1.98; n.zyl((x, y, .004), (x, y, .05), .15, dkl, 18); n.zyl((x, y, .05), (x, y, .55), .055, dkl, 14); n.zyl((x, y, .55), (x, y, 2.10), .038, dkl, 14); n.dreh([(.04, 2.06), (.13, 2.12), (.13, 2.15), (.0, 2.15)], (x, y, 0), dkl, 20); n.dreh([(.0001, -.25), (.10, -.229), (.187, -.166), (.238, -.077), (.25, .0), (.238, .077), (.187, .166), (.10, .229), (.0001, .25)], (x, y, 2.385), kugelglas(), 28); H.teil(n, 'frei', 22)
    H.schild(F[0][0], TX + 1.36, ZS + 1.42, .20, .32, im=klingel(), t=.03, rahmen=farbe('#c4c9cb', .3, .8)); kamera_wand(H, F[1][0], -8.35, Z3 - .28); kamera_wand(H, F[1][0], 2.3, Z3 - .28); kamera_wand(H, F[0][2], 5.6, 2.75)
    # linke Seite: Vordach über der Nebentür, Wandleuchte, Steigleiter aufs Dach, Fallrohr
    n = Netz('nebendach'); FL = F[0][2]; FL.kiste(n, 6.15, 7.55, .005, .75, 2.60, 2.68, dkl, .01); H.teil(n, 'gesims', 25); n = Netz('wandlampe'); FL.kiste(n, 5.95, 6.10, .005, .12, 2.05, 2.30, farbe('#f1ead6', .4), .02); H.teil(n, 'lampe', 3); H.quader((X0 - 1.1, 6.15, 0), (X0 - .055, 7.55, ZS - .02), hell, bb, 2, None, 'decke')
    st = farbe('#8d979d', .4, .7); lz = [2.35, 3.85, 5.45, 7.05]
    for a, b in zip(lz, lz[1:]):
        n = Netz('leiter'); [n.zyl((X0 - .28, y, a), (X0 - .28, y, b - .01), .022, st, 8) for y in (8.15, 8.60)]; [n.zyl((X0 - .28, 8.15, z), (X0 - .28, 8.60, z), .013, st, 6) for z in np.arange(a + .12, b, .29)]; [n.box((.27, .03, .03), (X0 - .142, y, (a + b) / 2), st) for y in (8.15, 8.60)]
        if a > 3: [n.zug([(X0 - .28, 8.15, z), (X0 - .55, 8.08, z), (X0 - .82, 8.22, z), (X0 - .90, 8.375, z), (X0 - .82, 8.53, z), (X0 - .55, 8.67, z), (X0 - .28, 8.60, z)], .014, st, 6) for z in (a + .15, (a + b) / 2, b - .15)]; [n.box((.012, .03, b - a - .02), (X0 - x, y, (a + b) / 2), st) for x, y in ((.82, 8.22), (.90, 8.375), (.82, 8.53))]
        H.teil(n, 'rohr', 14)
    for a, b in ((.2, 3.4), (3.4, 6.5)): n = Netz('fallrohr'); n.zyl((X0 - .21, 9.12, a), (X0 - .21, 9.12, b - .01), .048, st, 12); [n.box((.20, .12, .03), (X0 - .11, 9.12, z), st) for z in (a + .5, b - .5)]; H.teil(n, 'rohr', 8)
    dachaufbau(H); mast(H); einrichten(H, innen); return H
def kugelglas():
    """blaue Kugelleuchte: glänzendes blaues Glas, das leicht von innen leuchtet"""
    def f(nt, b): b.inputs['Base Color'].default_value = srgb('#1746c8'); b.inputs['Roughness'].default_value = .12; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Emission Color'].default_value = srgb('#2a63ff'); b.inputs['Emission Strength'].default_value = .85
    return G_('kugelglas', f)
def klingel():
    im = Image.new('RGB', (60, 96), '#b9c0c4'); d = ImageDraw.Draw(im); [d.line((14, y, 46, y), fill='#3a4248', width=3) for y in (16, 23, 30, 37)]; d.ellipse((20, 54, 40, 74), fill='#1c4c8f', outline='#eef1f2', width=3); return im
def dachaufbau(H):
    zi = farbe('#c3c9cc', .4, .5); dk = farbe('#3a4247', .5, .3); klimageraet(H, -6.6, 7.7, ZD, 1.7, 1.15, 1.05); klimageraet(H, -2.9, 7.75, ZD, 1.5, 1.1, .95)
    n = Netz('kanal'); n.box((1.98, .46, .42), (-4.72, 7.75, ZD + .42), zi, .02); [n.box((.05, .52, .48), (x, 7.75, ZD + .42), zi, .006) for x in (-5.4, -4.72, -4.04)]; [n.box((.06, .40, .20), (x, 7.75, ZD + .105), dk) for x in (-5.2, -4.2)]; H.teil(n, 'dach', 35)
    for x, y in ((-3.0, 3.0), (-.9, 3.0)):
        n = Netz('lichtkuppel'); n.box((1.12, 1.12, .20), (x, y, ZD + .103), farbe('#dfe2e0', .5), .02); m = farbe('#c8d8dc', .08, 0, 1., .02)
        for j in range(5): a0, a1 = j * math.pi / 10, (j + 1) * math.pi / 10; r0, r1 = .52 * math.cos(a0) ** .6, .52 * max(.001, math.cos(a1)) ** .6; h0, h1 = .34 * math.sin(a0), .34 * math.sin(a1); n.add([(x + sx * r_, y + sy * r_, ZD + .205 + h_) for r_, h_ in ((r0, h0), (r1, h1)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)], m)
        H.teil(n, 'dach', 40)
    for x, y, h in ((-7.7, 6.4, .75), (-.4, 8.3, .9), (-1.0, 8.3, .6), (4.4, 6.6, .6), (6.0, 6.6, .6)): z = ZD if x < X1 else GD; n = Netz('luefter'); n.zyl((x, y, z + .004), (x, y, z + h - .12), .09, zi, 14); n.zyl((x, y, z + h - .13), (x, y, z + h - .02), .17, zi, 18, .10); n.zyl((x, y, z + .004), (x, y, z + .03), .17, dk, 14); H.teil(n, 'dach', 9)
    for x, y, h in ((-8.25, 8.95, 3.1), (2.2, 8.95, 2.6), (2.2, .45, 2.2)): n = Netz('stabantenne'); n.box((.24, .24, .06), (x, y, ZD + .035), dk); n.zyl((x, y, ZD + .06), (x, y, ZD + h * .45), .030, zi, 10); n.zyl((x, y, ZD + h * .45), (x, y, ZD + h), .017, farbe('#eceeec', .4), 8, .010); H.teil(n, 'dach', 7)
    n = Netz('sat'); a = Vector((-.5, -.75, .42)).normalized(); m = Vector((-.55, 1.35, ZD + 1.0)); n.dreh([(0, 0), (.18, .02), (.34, .075), (.46, .14), (.475, .13), (.34, .045), (0, -.03)], m, farbe('#e9ebe9', .4, 0, .2), 28, a); n.zyl((m.x + .06, m.y + .10, ZD + .03), (m.x + .06, m.y + .10, ZD + 1.0), .03, dk, 10); n.zug([m + a * .02 + Vector((0, 0, -.35)), m + a * .30 + Vector((0, 0, -.22)), m + a * .48], .012, dk, 6); n.zyl(m + a * .44, m + a * .54, .04, dk, 10); n.box((.4, .4, .05), (m.x + .06, m.y + .10, ZD + .03), dk); H.teil(n, 'dach', 14)
def einrichten(H, innen):
    r = random.Random(5); z = ZS; hz = holz('#c9a06b', '#a87c48')
    # Zelle: Gitter mit Tür, Pritsche, Edelstahl-Toilette; davor Schreibtisch des Gewahrsams
    xa, xb = X0 + D_ + .01, -5.28; w = (xb - xa) / 3; [gitter(H, xa + i * w + .006, xa + (i + 1) * w - .006, 3.0, z + .006, Z1 - .01, i == 1) for i in range(3)]
    n = Netz('pritsche'); n.box((2.0, .82, .10), (-7.15, 4.94, z + .42), hz, .01); [n.box((.10, .74, .36), (-7.15 + q * .85, 4.94, z + .185), DUNKEL(), .01) for q in (-1, 1)]; n.box((1.92, .74, .11), (-7.15, 4.94, z + .53), farbe('#4c6f94', .85), .04); n.box((.42, .62, .09), (-7.88, 4.94, z + .63), farbe('#e4e2da', .9), .04); n.box((.75, .70, .05), (-6.62, 4.94, z + .61), farbe('#8f9ca4', .95), .02); H.teil(n, 'moebel', 60)
    n = Netz('wc'); s = farbe('#c8ced1', .25, .9); n.box((.42, .30, .95), (-5.62, 5.24, z + .48), s, .02); n.dreh([(0, 0), (.13, 0), (.15, .28), (.22, .42), (.17, .42), (.10, .30), (0, .28)], (-5.62, 4.86, z + .004), s, 20); H.teil(n, 'moebel', 30)
    schreibtisch(H, -6.75, 1.55, z, 0.); buerostuhl(H, -6.85, .85, z, math.pi); aktenregal(H, -5.50, 1.9, z, 1.3, 1.9, -math.pi / 2, 3)
    # Wache: Tresen in drei Stücken, zwei Arbeitsplätze, Stadtplan, Warteplätze
    for i in range(3): tresen(H, -3.9 + i * 1.30, 2.55, z, 1.30, i)
    schreibtisch(H, -3.6, 4.25, z, math.pi, '#c2a77c'); buerostuhl(H, -3.55, 3.55, z, math.pi, '#2f4a68'); schreibtisch(H, -1.0, 4.25, z, math.pi, '#c2a77c'); buerostuhl(H, -1.05, 3.55, z, math.pi, '#2f4a68'); tafel(H, 5.43, -.9, z + 1.85, 2.2, 1.3, stadtplan(), 'stadtplan'); aktenregal(H, 1.25, 5.20, z, 1.7, 2.0, 0., 8); aktenregal(H, -4.45, 5.20, z, 1.2, 2.0, 0., 9)
    n = Netz('wartebank'); m = farbe('#2f5f94', .4, .1, .2); s = farbe('#8d979d', .35, .8); n.box((1.9, .05, .05), (1.05, 3.35, z + .36), s); [n.box((.05, .42, .04), (1.05 + q * .8, 3.35, z + .03), s) for q in (-1, 1)]; [n.box((.05, .05, .33), (1.05 + q * .8, 3.35, z + .19), s) for q in (-1, 1)]; [(n.box((.46, .44, .035), (.42 + i * .63, 3.30, z + .42), m, .012), n.box((.46, .035, .40), (.42 + i * .63, 3.53, z + .68), m, .012)) for i in range(3)]; H.teil(n, 'moebel', 35); pflanze(H, 1.55, 1.15, z, 1.2, 2)
    for x, y, b, w in ((-6.75, 1.6, 2., 60), (-6.75, 4.2, 2., 45), (-3.6, 2.9, 2.6, 95), (.3, 2.9, 3., 95)): H.lampe(x, y, Z1 - .13, b, 2.6, w)
    for x, y in ((-6.75, 1.6), (-6.75, 4.2), (-3.6, 3.3), (-1.5, 3.3), (.7, 2.6)): deckenleuchte(H, x, y, Z1, 1.2, 2.2)
    # Obergeschoss: zwei Büros und die Umkleide
    z = Z2
    for k, xm in enumerate((-6.55, -3.1)):
        for q in (-1, 1): schreibtisch(H, xm + q * .82, 2.35, z, math.pi if (k + q) % 4 else 0., '#c9a06b' if k else '#b99b72')
        buerostuhl(H, xm - .85, 1.55 if k else 3.15, z, math.pi if k else .2, '#2f4a68'); buerostuhl(H, xm + .80, 1.52, z, math.pi + .3, '#2f4a68'); aktenregal(H, xm - .75, 5.21, z, 1.40, 2.1, 0., 20 + k) if k else aktenregal(H, xm + 1.0, 5.21, z, 1.15, 2.1, 0., 24); pflanze(H, -7.72 if k == 0 else -4.36, .86, z, 1.0, 7 + k)
        tafel(H, 5.43, xm - .82 if k == 0 else xm + 1.05, z + 1.75, 1.35 if k == 0 else .95, .9, pinnwand(seed=5 + k), f'pinnwand{k}'); deckenleuchte(H, xm - .7, 2.4, Z3, 1.3, 2.2); deckenleuchte(H, xm + .8, 2.4, Z3, 1.3, 2.2); H.lampe(xm, 2.7, Z3 - .13, 2.8, 3.2, 110)
    aktenregal(H, -5.17, 3.70, z, 1.5, 2.1, -math.pi / 2, 31); aktenregal(H, -1.57, 3.70, z, 1.5, 2.1, -math.pi / 2, 32)
    for i, x in enumerate((-.50, .78)): spind(H, x + (.0 if i == 0 else 0.), 5.15, z, 0., 3) if i == 0 else None
    spind(H, 1.96, 3.9, z, -math.pi / 2, 3); spind(H, 1.96, 2.55, z, -math.pi / 2, 3); n = Netz('bank'); [n.box((1.7, .10, .04), (.35, 2.6 + q * .13, z + .44), hz, .008) for q in (-1, 0, 1)]; [(n.box((.05, .36, .05), (.35 + q * .7, 2.6, z + .39), DUNKEL()), n.box((.05, .05, .37), (.35 + q * .7, 2.6, z + .19), DUNKEL())) for q in (-1, 1)]; H.teil(n, 'moebel', 20)
    n = Netz('jacken'); n.box((2.0, .03, .10), (-1.205, 2.6, z + 1.75), hz) if 0 else None
    deckenleuchte(H, .5, 2.6, Z3, 1.4, 2.2); H.lampe(.5, 2.8, Z3 - .13, 2.6, 3., 100)
    # Garage: Werkbank, Reifenstapel, Kegel
    n = Netz('werkbank'); n.box((2.2, .65, .06), (4.6, 7.55, .05 + .87), hz, .01); [n.box((.07, .55, .83), (4.6 + q, 7.55, .05 + .42), DUNKEL()) for q in (-1, 1)]; n.box((1.7, .55, .04), (4.6, 7.55, .05 + .30), DUNKEL()); n.box((.42, .24, .22), (4.1, 7.5, .05 + 1.01), farbe('#c4622c', .4, .2), .02); n.box((.3, .2, .16), (5.1, 7.5, .05 + .98), farbe('#2f5f94', .4, .2), .02); H.teil(n, 'moebel', 80)
    n = Netz('reifen'); [n.ring(.27, (7.9, 7.35, .05 + .115 + i * .205), farbe('#1b1d1f', .85), .10, 26, 10, (0, 0, 1)) for i in range(4)]; H.teil(n, 'moebel', 40); aktenregal(H, 7.95, 5.4, .05, 1.4, 1.9, -math.pi / 2, 41); deckenleuchte(H, 4.2, 4.6, GZ, 1.4, 2.2); deckenleuchte(H, 7.1, 4.6, GZ, 1.4, 2.2); H.lampe(5.6, 4.6, GZ - .13, 4.4, 3.2, 45)

# ====================================================================== Streifenwagen und Vorplatz
def streifenlack():
    def f(nt, b):
        L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); s = xyz(nt, tc.outputs['Object']); z, y = s[2], s[1]; ax = rech(nt, 'ABSOLUTE', s[0]); im = lambda v, a, c: rech(nt, 'MULTIPLY', rech(nt, 'GREATER_THAN', v, a), rech(nt, 'LESS_THAN', v, c))
        k = _misch(nt, im(z, .555, .835), '#ccd1d5', '#174a9c'); k = _misch(nt, im(z, .515, .545), k, '#d8dc3a'); hb = rech(nt, 'MULTIPLY', im(ax, .26, .50), rech(nt, 'MULTIPLY', rech(nt, 'LESS_THAN', y, -.70), rech(nt, 'GREATER_THAN', z, .66))); k = _misch(nt, hb, k, '#174a9c'); fuge = 0.
        for q in (-.62, .46, 1.40): d = rech(nt, 'LESS_THAN', rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', y, q)), .009); fuge = d if q < -.6 else rech(nt, 'MAXIMUM', fuge, d)
        k = _misch(nt, rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', fuge, rech(nt, 'GREATER_THAN', ax, .6)), im(z, .32, .95)), k, '#20262b'); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .03
    return G_('streifenlack', f)
def streifenwagen():
    """Kombi aus auto_netz in Silber mit blauem Band, Schriftzug, Blaulichtbalken und Antenne; ohne Wappen"""
    me = auto_netz('#ccd1d6', 'kombi', False); [me.materials.__setitem__(i, streifenlack()) for i, m in enumerate(me.materials) if m and m.name.startswith('lack')]; setort(me); T = [link(bpy.data.objects.new('t', me))]; h = Haus(1); we = farbe('#f6f7f5', .4, 0, .3)
    for sg in (-1, 1): h.buchstaben(Flaeche('y', sg * .902, sg), 'POLIZEI', .02, .695, .17, we, .012, t=.004, luft=.16)
    n = Netz('balken'); g = farbe('#e6e9ea', .35, 0, .5); dk = farbe('#1d2226', .5); y = .52; [n.box((.10, .24, .05), (q * .42, y, 1.525), dk, .01) for q in (-1, 1)]; n.box((1.16, .27, .035), (0, y, 1.558), dk, .01); [n.box((.40, .25, .105), (q * .375, y, 1.625), blaulicht(), .035) for q in (-1, 1)]; n.box((.34, .24, .10), (0, y, 1.622), g, .02); n.zyl((-.25, 1.62, 1.49), (-.25, 1.72, 1.98), .009, dk, 6); n.zyl((.28, 1.62, 1.49), (.28, 1.62, 1.56), .05, g, 12); T.append(fest(n)); o = zusammen(T + h.teile, 'streife'); m = o.data; bpy.data.objects.remove(o); return m
def blaulicht():
    def f(nt, b): b.inputs['Base Color'].default_value = srgb('#0f3fd0'); b.inputs['Roughness'].default_value = .10; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Emission Color'].default_value = srgb('#1f5dff'); b.inputs['Emission Strength'].default_value = 1.3
    return G_('blaulicht', f)
def tafelschild(text, b, h, x, y, z, rz=0., bg='#1c4c8f', fg='#ffffff', pfosten=1, **k):
    n = Netz('pfosten'); g = farbe('#8d979d', .35, .8); [n.zyl((q, .03, 0), (q, .03, z + h / 2 - .02), .03, g, 12) for q in ((0,) if pfosten == 1 else (-b / 2 + .06, b / 2 - .06))]; n.box((b + .04, .03, h + .04), (0, -.015, z), farbe('#d5d9db', .4, .4), .008); fest(n, (x, y, 0), rz); im = schriftbild(text, b, h, bg, fg, rand=fg, **k); fest(Flaeche('x', -.032, -1).feld(-b / 2, b / 2, z - h / 2, z + h / 2, .0, bildmat('ts' + text[:9], im)), (x, y, 0), rz)
def kuebel(x0, x1, y0, y1, h=.46, seed=1):
    n = Netz('kuebel'); w = beton('#b9b0a0', False); t = .07; [n.box((x1 - x0, t, h), ((x0 + x1) / 2, y, h / 2), w, .015) for y in (y0 + t / 2, y1 - t / 2)]; [n.box((t, y1 - y0 - 2 * t, h), (x, (y0 + y1) / 2, h / 2), w, .015) for x in (x0 + t / 2, x1 - t / 2)]; n.box((x1 - x0 - .1, y1 - y0 - .1, .02), ((x0 + x1) / 2, (y0 + y1) / 2, h - .06), farbe('#4b3a2a', .95)); fest(n); hecke(x0 + .12, x1 - .12, y0 + .12, y1 - .12, h + .42, seed)
POLLER = (-8.6, -7.0, -5.4, -3.8, -2.2, -.6, 1.0, 2.5)
KUEBEL = ((-8.2, -5.3, -2.35, -1.65), (1.15, 2.55, -2.35, -1.65))
def umfeld():
    pl = platten('#c9c1b1', '#938c7e', .5, .5, .5, .85); platte(pl, ((X0 - 1.6, GX1 + 4.4, -.5, Y1 + 1.6),), 2, autos=((9.8, -7.6, 3, 1), (.9, -10.9, 4, -1)), radstaender=(9.7, 1.6), leute=((-10.6, -3.6, 'geht1', 1.4), (1.6, -4.2, 'steht', .6), (10.6, -3.4, 'geht2', -1.5), (-3.2, -14.1, 'geht1', 1.6)))
    sw = streifenwagen(); kopie(sw, (-5.6, -7.62, -.06), math.pi / 2); kopie(sw, (4.25, -2.35, .004), -.05)
    # Einfahrt vor der Garage mit Markierung
    flaeche(2.86, 8.55, -6.0, GY0 - .01, -.10, .004, asphalt('#66686a')); n = Netz('markierung'); we = farbe('#ece9e0', .7); [n.box((.10, 5.2, .003), (x, -2.4, .0062), we) for x in (2.98, 5.68, 8.42)]; fest(n)
    for x0, x1, y0, y1 in KUEBEL: kuebel(x0, x1, y0, y1, seed=int(x0 * 10) % 97)
    n = Netz('poller'); g = farbe('#6d7980', .4, .6)
    for x in POLLER: n.zyl((x, -5.55, 0), (x, -5.55, .86), .055, g, 14); n.zyl((x, -5.55, .86), (x, -5.55, .90), .055, g, 14, .03); n.zyl((x, -5.55, .66), (x, -5.55, .75), .0575, we, 14)
    fest(n); tafelschild('EINSATZ-\nFAHRZEUGE', 1.15, .62, 8.95, -4.3, 2.0, -.25); hecke(X0 - 5.4, X0 - 4.6, .6, 9., 1.0, 3)
    n = Netz('kegel'); [(n.box((.30, .30, .03), (x, y, .02), farbe('#d8632a', .5)), n.zyl((x, y, .03), (x, y, .50), .11, farbe('#d8632a', .5), 16, .025), n.zyl((x, y, .22), (x, y, .32), .078, we, 16, .058)) for x, y in ((6.1, .35), (6.55, .55))]; fest(n)

# ====================================================================== Einsturz
def garage(c): return c.x > X1 + .003 and c.y > GY0 - .2 and c.z < GD + 1.2
def dach_ab(o):
    """Dachstücke über dem linken Büro, die der Mast durchschlägt"""
    c = o['heim']; return c[0] < -4.95 and c[1] < 5.6 and c[2] > Z3 and o['g'] in ('decke', 'attika', 'dach', 'blech')
def vorn(o):
    c = o['heim']; g = o['g']
    if g == 'wand' and c[0] > X1 - .46: return False      # die rechte Hausecke bleibt wie die linke stehen und fällt erst mit sacken()
    if g in ('moebel', 'attika', 'dach', 'mast', 'seil') or (g == 'leuchte' and c[1] > 0) or c[2] < ZS or c[2] > Z3 or c[0] > X1 + .2: return False
    return c[1] < (0. if g == 'decke' else Y0 + D_ + .02)
FELD = 2.09
def feld(x): return min(4, max(0, int((x - X0 - .42) / FELD)))
def reiss(x): return T_AUF + .15 + feld(x) * .13      # der Riss läuft feldweise von links nach rechts
def sacken(x): return T_SACK + (x - X0) * .05
def start(o, c):
    g = o['g']
    if g in ('mast', 'seil') or c.z < ZS: return None
    if garage(c): return None if c.x > 5.75 or (g == 'decke' and c.z < .1) else sacken(X1) + .15 + (c.x - X1) * .12
    if dach_ab(o) or (g == 'leuchte' and c.x < -5 and c.y < 5 and c.z > Z2 + 1.5): return T_AUF + .06      # auch die Leuchten unter dem Loch, sonst wird das Dach zwischen Stempel und Leuchte eingeklemmt
    if g == 'gesims' and vorn(o): return min(reiss(c.x + v.co.x) for v in o.data.vertices)      # Band, Schild und Gesimse lösen sich mit der Wand darüber, sonst klemmt die Brüstung zwischen Schieber und Band und schießt danach davon
    if vorn(o): return reiss(c.x) + (0 if c.z > Z2 else .32)      # Obergeschoss samt Brüstung zuerst, das Erdgeschoss folgt
    return sacken(c.x) + max(0, c.z - ZS) * .015
def mastlage(t):
    """vorgegebene Fallbewegung: untere und obere Hälfte kippen über ihre Kante; Rückgabe zwei Abbildungen Heimatlage → Lage und die Drehungen"""
    u = min(1., max(0., (t - .06) / (T_AUF - .06))); ac = Vector((-RI.y, RI.x, 0)); qa, qb = Quaternion(ac, AL * u ** 2.0), Quaternion(ac, AU * (.08 * u + .92 * u ** 1.68)); P = MF + RI * .43; K0 = P + Vector((0, 0, KN * ML)); K = P + qa @ (K0 - P); return (lambda x: P + qa @ (x - P), qa), (lambda x: K + qb @ (x - K0), qb)
def _kurven_(o): return [fc for l in o.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
def bahn(o, L, Q, f_frei):
    """Lage und Drehung für die Bilder 1 … n fest vorgeben, ab Bild f_frei (None = nie) übernimmt die Physik"""
    o.rotation_mode = 'QUATERNION'; o.location = L[0]; o.rotation_quaternion = Q[0]; o.keyframe_insert('location', frame=1); o.keyframe_insert('rotation_quaternion', frame=1); n = len(L); r = o.rigid_body
    if f_frei: r.kinematic = True; r.keyframe_insert('kinematic', frame=1); r.kinematic = False; r.keyframe_insert('kinematic', frame=f_frei)
    for fc in _kurven_(o):
        if 'kinematic' in fc.data_path: [setattr(k, 'interpolation', 'CONSTANT') for k in fc.keyframe_points]; continue
        A = L if fc.data_path == 'location' else Q; fc.keyframe_points.add(n - 1); fc.keyframe_points.foreach_set('co', [v for i in range(n) for v in (i + 1., float(A[i][fc.array_index]))]); [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]; fc.update()
def boden(x, y):
    """Höhe, auf der ein Seil liegen bleibt"""
    innen = (x > X0) & (x < X1) & (y > Y0) & (y < Y1); rand = innen & ((x < X0 + .2) | (x > X1 - .2) | (y < Y0 + .2) | (y > Y1 - .2)); g = (x >= X1) & (x < GX1) & (y > GY0) & (y < GY1); gr = g & ((x > GX1 - .2) | (y < GY0 + .2) | (y > GY1 - .2)); return np.where(rand, ZD + ATT + .05, np.where(innen, ZD + .025, np.where(gr, GD + .55, np.where(g, GD + .025, .02))))
def seilfall(p, q, oben, fest_, n, bilder, sub=8, it=24):
    """Seil als Punktkette: oben am Mast, unten am Anker (die rechten sind dort gerissen); nach dem Aufschlag frei. Rückgabe [Bild, Punkt, 3]"""
    A = np.array([list(p.lerp(q, j / n)) for j in range(n + 1)]); B = A.copy(); l = (q - p).length / n; dt = 1 / 50 / sub; hoch = A[:, 2] + 2.6; out = [A.copy()]
    for f in range(1, bilder):
        for s_ in range(sub):
            t = (f - 1 + (s_ + 1) / sub) / 50; V = (A - B) * .9985; V[:, 2] -= 9.81 * dt * dt; V *= np.minimum(1., 13. * dt / (np.linalg.norm(V, axis=1) + 1e-9))[:, None]; B = A.copy(); A = A + V; A[:, 2] = np.minimum(A[:, 2], hoch); top = None
            if t < T_AUF + .04: top = np.array(mastlage(t)[1 if oben else 0][0](p)[:])
            un = np.array(q[:]) if fest_ or t < .06 else None
            for _ in range(it):
                for k in (0, 1):
                    a, b = A[k:-1:2], A[k + 1::2]; m = len(b); a = a[:m]; d = b - a; L_ = np.linalg.norm(d, axis=1)[:, None] + 1e-9; c = d * np.maximum(0, (L_ - l) / L_) * .5; A[k:-1:2][:m] += c; A[k + 1::2] -= c
                if top is not None: A[0] = top
                if un is not None: A[-1] = un
            h = boden(A[:, 0], A[:, 1]); u = A[:, 2] < h; u &= (h - A[:, 2]) < .9; A[u, 2] = h[u]; B[u] = A[u] - (A[u] - B[u]) * (.80, .80, 0)
        out.append(A.copy())
    return np.array(out)
def druecker(add, a, b, weg, t0, dauer, gruppen=(0, 3, 4)):
    """unsichtbare Platte (Ecken a, b): wartet an ihrem Platz, schiebt sich ab t0 um weg und schrumpft danach auf der Stelle zu nichts (ein Wegspringen würde alles in der Bahn mitreißen)"""
    o = box('druecker', [abs(q - p) for p, q in zip(a, b)], [(p + q) / 2 for p, q in zip(a, b)], beton()); o.hide_render = True; r = add(o, 'PASSIVE', 'BOX'); r.kinematic = True; r.collision_collections = [i in gruppen for i in range(20)]; p = Vector(o.location); f0, f1 = round(t0 * 50), round((t0 + dauer) * 50)
    for f, q in ((1, 0.), (f0, 0.), (round(lerp(f0, f1, .25)), .07), (round(lerp(f0, f1, .5)), .28), (round(lerp(f0, f1, .75)), .60), (f1, 1.)): o.location = p + Vector(weg) * q; o.keyframe_insert('location', frame=f)
    for f, k in ((1, 1.), (f1, 1.), (f1 + 2, .004)): o.scale = (k,) * 3; o.keyframe_insert('scale', frame=f)
    for fc in _kurven_(o): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    return o
def hilfe(add):
    """Mast und Seile laufen bis zum Aufschlag auf vorgegebener Bahn und werden dann frei; Stempel und Schieber drücken Dach und Vorderwand der Reihe nach heraus"""
    W = bpy.context.scene.rigidbody_world; weg = []; H = HAUS['H']; fr = round(T_AUF * 50); LG = [mastlage(f / 50) for f in range(0, fr + 2)]
    def klebe(a, b, p, kraft): e = bpy.data.objects.new('kleber', None); e.location = p; W.constraints.objects.link(e); c = e.rigid_body_constraint; c.type = 'FIXED'; c.object1 = a; c.object2 = b; c.use_breaking = True; c.breaking_threshold = kraft; weg.append(e)
    for o in [o for o in H.teile if o['g'] == 'mast']: h = Vector(o['heim']); bahn(o, [l[o['mast']][0](h) for l in LG], [l[o['mast']][1] for l in LG], fr); o.rigid_body.linear_damping = .12; o.rigid_body.angular_damping = .5; o.rigid_body.restitution = 0.
    for o in H.teile:
        if o.data.name.startswith(('blende', 'band')) or o['g'] == 'seil': o.rigid_body.linear_damping = .35; o.rigid_body.angular_damping = .5      # große leichte Tafeln segeln sonst über die Straße
        elif vorn(o) and o['heim'][2] > B1: o.rigid_body.linear_damping = .35; o.rigid_body.angular_damping = .3
    for e in W.constraints.objects:
        c = e.rigid_body_constraint; a, b = c.object1, c.object2
        if a and b and (trenn(a, b) or 'rahmen' in (a['g'], b['g']) or (vorn(a) and vorn(b) and abs(start(a, Vector(a['heim'])) - start(b, Vector(b['heim']))) > .02)): c.enabled = False      # Was sich nacheinander löst, darf nicht aneinander kleben: Sonst hält das noch feste Stück das andere gegen den Schieber fest, bis es davonschießt, und Gesimse bleiben an der Hausecke hängen
    for o in [o for o in H.teile if o.data.name.startswith('blende')]: o.rigid_body.friction = .03; x = [o['heim'][0] + v.co.x for v in o.data.vertices]; weg.append(druecker(add, (min(x) + .05, .012, 2.95), (max(x) - .05, .03, 3.12), (0, -.60, 0), start(o, Vector(o['heim'])) + .02, .28, (3,)))      # tritt die Schildtafeln unten nach vorn; glatt rutschen sie vom Vordach und fallen eher mit der Schrift nach oben
    M = sorted([o for o in H.teile if o.data.name.startswith('mastteil')], key=lambda o: o['heim'][2]); S_ = next(o for o in H.teile if o.data.name.startswith('mastspitze')); klebe(M[-1], S_, Vector(S_['heim']), 260.); S_.rigid_body.linear_damping = .5
    N = 210; t0 = time.time()
    for K, oben, fest_, p, q in HAUS['seile']:
        X = seilfall(p, q, oben, fest_, len(K), N)
        for j, (o, a, b) in enumerate(K):
            d0 = (b - a).normalized(); L, Q = [], []; alt = None
            for f in range(N):
                A, B = Vector(X[f, j]), Vector(X[f, j + 1]); z = d0.rotation_difference((B - A).normalized())
                if alt and alt.dot(z) < 0: z.negate()
                alt = z; L.append((A + B) / 2); Q.append(z)
            e = L[-1]; ga = e.x > X1 and e.y > GY0 and e.y < GY1 and e.x < GX1; bahn(o, L, Q, None if ga and e.x > 5.75 else min(N, round(50 * (sacken(min(X1, max(X0, e.x))) + .1))))
    print('Seile', round(time.time() - t0, 1), 's', flush=True)
    weg.append(druecker(add, (-7.5, 2.0, ZD + .01), (-5.95, 4.6, ZD + .9), (0, 0, -1.1), T_AUF + .10, .36, (1,)))
    for i in range(5): a = X0 + .42 + i * FELD; b = a + FELD - (.62 if i < 4 else .1); t = reiss(a + 1.) + .03; weg.append(druecker(add, (a, Y0 + D_ + .01, Z2 + .25), (-2.16 if i == 2 else b, Y0 + D_ + .06, Z3 - .35), (0, -.62, 0), t, .46)); weg.append(druecker(add, (a, Y0 + D_ + .02, Z2 + .012), (a + FELD - .1, Y0 + D_ + .07, Z2 + .7), (0, -.80, 0), t + .30, .40, (2,))); weg.append(druecker(add, (a, Y0 + D_ + .01, ZS + .3), (b, Y0 + D_ + .06, Z1 - .2), (0, -.56, 0), t + .33, .46))
    # Zusammensacken: Im Erdgeschoss werden die tragenden Wände weggedrückt, dann fällt alles darüber
    # (Gruppe 1: trifft Wände und Decken, aber keine Möbel; die Platten sparen Querwände aus)
    zu, zo = ZS + .4, Z1 - .35; [weg.append(druecker(add, (X0 + D_ + .01, a, zu), (X0 + D_ + .05, b, zo), (-.60, 0, 0), sacken(X0 + .9) + .08, .44, (1,))) for a, b in ((.8, 5.40), (5.60, 8.6))]
    for a, b in ((-8.0, -5.6), (-4.9, -3.6), (-1.3, 1.9)): t = sacken(b + .7) + .08; weg.append(druecker(add, (a, 5.36, zu), (b, 5.42, zo), (0, .70, 0), t, .44, (1,))); weg.append(druecker(add, (a, Y1 - D_ - .06, zu), (b, Y1 - D_ - .01, zo), (0, .60, 0), t + .04, .44, (1,)))
    weg.append(druecker(add, (-5.33, .8, zu), (-5.28, 5.0, zo), (.70, 0, 0), sacken(-4.6) + .08, .44, (1,))); weg.append(druecker(add, (-2.13, 6., zu), (-2.08, 8.6, zo), (.70, 0, 0), sacken(-1.4) + .08, .44, (1,)))
    # Die linke Hälfte der Garage gibt nach
    weg.append(druecker(add, (2.95, 1.7, GD + .01), (4.75, 7.7, GD + .5), (0, 0, -1.5), sacken(X1) + .62, .5, (5,)))
    return weg
def trenn(a, b): return vorn(a) != vorn(b) or dach_ab(a) != dach_ab(b)
PHYSIK = dict(bilder=325, kleber=.6, halt=1.3, schwach=1.0, trenn=trenn, hilfe=hilfe, kisten=(((-7.95, -8.53, 0), (-4.9, -6.71, 1.52)), ((-4.9, -8.53, 0), (-3.27, -6.71, .98)), ((3.33, -3.1, 0), (5.3, 0., 1.52)), ((3.25, -4.72, 0), (5.15, -3.1, .98)), ((7.7, -8.6, 0), (12., -6.7, 1.6)), ((-1.05, -11.77, 0), (.3, -10.03, .96)), ((.3, -11.77, 0), (2.87, -10.03, 1.5)), ((-30., -12.5, 0), (30., -12.35, 1.4)), ((-13.6, -5.5, 0), (-13.4, -5.3, 5)), ((13.4, -5.5, 0), (13.6, -5.3, 5))) + tuple(((a, c, 0), (b, d, .5)) for a, b, c, d in KUEBEL) + tuple(((x - .06, -5.61, 0), (x + .06, -5.49, .9)) for x in POLLER) + (((-12.1, -1.33, 0), (-10.3, -.90, .47)), ((-12.1, -.90, 0), (-10.3, -.80, .89)), ((-10.14, -1.34, 0), (-9.66, -.80, .95)), ((-30., -9.45, 0), (30., -9.3, .9))))      # Autos, Kübel, Poller, Bank, Mülleimer; Trümmer bleiben auf der vorderen Straßenhälfte
LICHT_AUS = 3.1
KAMERA = dict(ziel=(-.45, 3.2, 6.3), azimut=-30, hoehe=23, weite=22.4)
STAUB = dict(anzahl=200, gr=1.0, kraft=.20, ton='#d3c9b6')
KRUEMEL = dict(n=9000)      # die Farben trägt bauen() ein, weil Materialien erst nach dem Leeren der Szene angelegt werden dürfen
