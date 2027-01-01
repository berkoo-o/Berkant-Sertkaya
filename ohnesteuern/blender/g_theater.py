"""Stadttheater: klassizistische Schauseite mit Freitreppe, vier Säulen, Schriftfries und Dreiecksgiebel, dahinter Saal mit zwei Rängen, Bühne und Bühnenturm mit Kupferdach, seitlich je ein Flügel mit Balustrade.
Einsturz: Die ganze Schauseite kippt in einem Stück nach vorn. Ihr offenes Mittelfenster fällt genau über das Kassenhäuschen, das unversehrt stehen bleibt; der Rest der Wand zerbricht beim Aufschlag. Danach stürzen Leuchter, Saaldach und Ränge ein, zuletzt sinkt der Bühnenturm.
Die Schauseite wird nicht von der Physik bewegt, sondern dreht sich nach der Pendelgleichung um ihre Fußkante (kippen). Beim Aufschlag bricht sie in Schollen (scholle, lage_fest), die Ränder und der ganze Giebel gehen an die Physik über, ebenso Säulentrommeln, Vasen, Buchstaben, Scheiben und Brocken."""
from umfeld import *
from stk import _kurven
from scipy.spatial import Delaunay
from mathutils import Quaternion
XF, XW, ZS, D_ = 4.75, 8.35, .60, .36        # halbe Breite Mittelbau, halbe Breite mit Flügeln, Podium, Wandstärke
YA, YT, YE, YW0, YW1 = .368, 7.40, 12.0, 1.0, 9.4   # Saal vorn, Bühnenturm vorn und hinten, Flügel vorn und hinten
ZG, ZT = 7.90, 12.0                          # Oberkante Gebälk, Oberkante Bühnenturm
YP = -.70                                    # Fußkante der Schauseite (Drehachse, Höhe ZS)
MF = dict(b=2.0, z0=3.50, zk=5.35)           # Mittelfenster: Breite, Unterkante, Kämpfer (Rundbogen darüber)
KY = YP - 4.05                               # Mitte des Kassenhäuschens = Abstand der Fensteröffnung vom Fuß der Wand
T_LOS, T_SAAL = .15, 2.55
FPS = 50
FASS = []                                    # Teile der Schauseite, o['fa'] = fest (eigene Bewegung bis zum Schluss) | los | scherbe (frei beim Aufschlag) | rand (frei gleich danach, mit eigenem Schwung)
HAUS = []                                    # das fertige Haus, damit kippen() die Dämpfung setzen kann
STEIN = lambda: beton('#efe5d0', False)
OCKER = lambda: putz('#e3c68c', .35)
SAND = lambda: quaderstein('#dccdb0', '#9a8d72', .95, .40)
GOLD = lambda: farbe('#c79c3f', .30, .85)
GRUEN = lambda: farbe('#24483a', .35, 0, .4)
SAMT = lambda: farbe('#2b5f48', .88)

# ====================================================================== eigene Oberflächen
def saalwand():
    """Innenwand des Saals nach der Höhe gegliedert: grüner Sockel, goldene Leisten, gestreifte Tapete, darüber rohes Mauerwerk unter dem Dach"""
    def f(nt, b):
        L = nt.links; o = ort(nt); v, s = _wandvek(nt, o); z = s[2]; u = rech(nt, 'FRACT', rech(nt, 'DIVIDE', rech(nt, 'ADD', s[0], s[1]), .46)); st = rech(nt, 'MULTIPLY', _bereich(nt, u, .47, .49), rech(nt, 'SUBTRACT', 1., _bereich(nt, u, .97, .99)))
        k = _misch(nt, st, '#efdfba', '#dfc692'); q = _bereich(nt, z, 1.62, 1.63); k = _misch(nt, q, _misch(nt, _bereich(nt, rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', u, .5)), .40, .41), '#3c6450', '#2b4a3b'), k)
        for a, h in ((1.60, .07), (3.26, .06), (5.20, .06), (6.86, .10)): k = _misch(nt, rech(nt, 'MULTIPLY', _bereich(nt, z, a, a + .004), rech(nt, 'SUBTRACT', 1., _bereich(nt, z, a + h, a + h + .004))), k, '#b98f3c')
        zi = _stein(nt, v, .5, Scale=1., Brick_Width=.25, Row_Height=.083, Mortar_Size=.012, Mortar_Smooth=.2, Color1='#b3694d', Color2='#8c4a37', Mortar='#c2b5a0'); k = _misch(nt, _bereich(nt, z, 7.03, 7.05), k, zi.outputs['Color']); L.new(_mal(nt, k, _rau(nt, o, .8, 5, .3, .72, .82, 1.06)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; L.new(_bump(nt, _rau(nt, o, 22, 4, .3, .7), .25, .006), b.inputs['Normal'])
    return G_('saalwand', f)
def kupfer(c='#7fb09c', d='#5a8d7e'):
    """altes Kupferdach: helle Patina, dunklere Läufer in Fallrichtung, braune Stellen"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); g = N.new('ShaderNodeNewGeometry'); k = _misch(nt, _rau(nt, o, .7, 5, .3, .7), c, d); k = _misch(nt, _rau(nt, ort(nt, (2.6, 2.6, .5)), 1., 6, .50, .78, 0, .75), k, '#a9c9b6'); k = _misch(nt, _rau(nt, o, 1.5, 6, .60, .78, 0, .7), k, '#5d5340'); k = _mal(nt, k, _bereich(nt, g.outputs['Random Per Island'], 0, 1, .90, 1.08)); L.new(k, b.inputs['Base Color'])
        b.inputs['Metallic'].default_value = .15; b.inputs['Roughness'].default_value = .58; L.new(_bump(nt, _rau(nt, o, 4, 4, .3, .7), .25, .02), b.inputs['Normal'])
    return G_(f'kupfer{c}', f)
def schach(c1='#efe9dc', c2='#6f7a72', a=.42):
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt, (1, 1, 0), (0, .1, .01)); t = N.new('ShaderNodeTexChecker'); t.inputs['Scale'].default_value = 1 / a; t.inputs['Color1'].default_value = srgb(c1); t.inputs['Color2'].default_value = srgb(c2); L.new(o, t.inputs['Vector']); L.new(_mal(nt, t.outputs[0], _rau(nt, ort(nt), 1.4, 6, .3, .7, .86, 1.05)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .28; b.inputs['Coat Weight'].default_value = .2
    return G_(f'schach{c1}{c2}{a}', f)

# ====================================================================== gemalte Bilder (alles erfunden)
def _f(datei, px): return ImageFont.truetype(f'{D}/{datei}', px)
def _mitte(d, x, y, t, datei, px, c, breite):
    """Zeile mittig, so verkleinert, dass sie in die Breite passt"""
    while d.textlength(t, font=_f(datei, px)) > breite: px -= 2
    d.text((x, y), t, font=_f(datei, px), fill=c, anchor='mm')
def plakat(i):
    W, H_ = 420, 600; T = (('DER MOND-', 'VERKÄUFER', 'Komödie'), ('SPATZ', 'UND KAISER', 'Singspiel'), ('DIE UHR', 'IM REGEN', 'Schauspiel'), ('HERR PAPIER', 'VERREIST', 'Lustspiel'), ('KAPITÄN', 'FEDER', 'Familienstück'), ('TANTE', 'ORAKEL', 'Schwank'))[i]
    bg, fg, ak = (('#16294d', '#ffffff', '#ffd45e'), ('#e0a93c', '#2a2116', '#fff3d2'), ('#1f6a6e', '#ffffff', '#f3e3b5'), ('#d98d4c', '#2b2018', '#fff1d2'), ('#7fb7cf', '#14313f', '#ffffff'), ('#4d3a6b', '#ffffff', '#f0b8c8'))[i]; im = Image.new('RGB', (W, H_), bg); d = ImageDraw.Draw(im)
    if i == 0: d.ellipse((90, 40, 330, 280), fill=ak); d.ellipse((150, 25, 370, 245), fill=bg); [d.ellipse((x, y, x + 9, y + 9), fill='#ffffff') for x, y in ((60, 60), (330, 90), (300, 210), (50, 230), (370, 300), (100, 330))]; d.line((250, 400, 300, 200), fill='#c98d4d', width=9); d.line((290, 408, 336, 210), fill='#c98d4d', width=9); [d.line((250 + q * 10, 390 - q * 38, 292 + q * 9, 398 - q * 38), fill='#c98d4d', width=7) for q in range(5)]; d.rectangle((0, 400, W, 412), fill='#2c4470')
    if i == 1: d.polygon([(110, 200), (110, 90), (165, 150), (210, 60), (255, 150), (310, 90), (310, 200)], fill=fg); d.rectangle((110, 208, 310, 236), fill=fg); [d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=ak) for x, y in ((110, 84), (210, 54), (310, 84))]; d.ellipse((130, 262, 270, 372), fill='#7a4a28'); d.ellipse((230, 240, 300, 310), fill='#7a4a28'); d.polygon([(296, 268), (334, 280), (296, 290)], fill=ak); d.ellipse((262, 262, 274, 274), fill='#ffffff'); d.polygon([(150, 320), (70, 280), (100, 350)], fill='#5a3419')
    if i == 2: d.ellipse((85, 70, 335, 320), fill=ak); d.ellipse((103, 88, 317, 302), fill='#ffffff'); d.line((210, 195, 210, 115), fill=bg, width=14); d.line((210, 195, 268, 225), fill=bg, width=14); [d.line((x, y, x - 14, y + 44), fill='#a8d3d4', width=5) for x, y in ((50, 60), (380, 100), (60, 210), (370, 260), (120, 340), (300, 340), (210, 350), (30, 330))]
    if i == 3: d.polygon([(70, 250), (350, 90), (250, 330), (195, 268)], fill='#ffffff', outline=fg); d.polygon([(195, 268), (350, 90), (178, 330)], fill='#c9bfa6'); [d.arc((20 + q * 46, 330 + (q % 2) * 12, 56 + q * 46, 366 + (q % 2) * 12), 180, 360, fill=ak, width=8) for q in range(4)]; d.ellipse((300, 260, 380, 340), fill=ak)
    if i == 4: d.polygon([(100, 300), (330, 300), (290, 370), (140, 370)], fill='#8a4f2b'); d.line((212, 300, 212, 60), fill=fg, width=9); d.polygon([(222, 70), (222, 285), (340, 285)], fill=ak); d.polygon([(200, 100), (200, 285), (110, 285)], fill='#f3c65a'); [d.arc((x, 362, x + 70, 400), 0, 180, fill='#2f6d8a', width=9) for x in range(0, W, 70)]
    if i == 5: d.ellipse((100, 60, 320, 280), fill='#b79be0'); d.ellipse((135, 85, 230, 170), fill='#e6dafc'); d.polygon([(140, 290), (280, 290), (320, 370), (100, 370)], fill=ak); [d.line((x - 16, y, x + 16, y), fill=ak, width=6) or d.line((x, y - 16, x, y + 16), fill=ak, width=6) for x, y in ((60, 100), (365, 80), (355, 300), (60, 310))]
    _mitte(d, W / 2, 442, T[0], 'font_BarlowCondensed-SemiBold.ttf', 84, fg, W * .9); _mitte(d, W / 2, 512, T[1], 'font_BarlowCondensed-SemiBold.ttf', 84, fg, W * .9); _mitte(d, W / 2, 570, T[2], 'font_Pop600.ttf', 30, ak if i not in (3, 4) else fg, W * .9); return im
def prospekt():
    """Hintergrund der Bühne: Nacht mit Mond, Bergen und Schloss"""
    W, H_ = 1200, 816; a = (np.linspace(0, 1, H_)[:, None, None]) ** 1.3; r = np.random.default_rng(3); im = Image.fromarray((np.broadcast_to(np.array(hexrgb('#16305f')) * (1 - a) + np.array(hexrgb('#f0a878')) * a, (H_, W, 3))).astype(np.uint8)); d = ImageDraw.Draw(im); [d.ellipse((x, y, x + 6, y + 6), fill='#fff6dc') for x, y in zip(r.uniform(0, W, 90), r.uniform(0, 560, 90))]
    d.ellipse((980, 470, 1140, 630), fill='#fdf0c0'); d.ellipse((1010, 505, 1046, 541), fill='#eed89a'); d.ellipse((1070, 560, 1110, 600), fill='#eed89a'); d.polygon([(0, 640), (150, 520), (300, 640), (430, 540), (560, 650), (700, 560), (860, 660), (1040, 570), (W, 650), (W, H_), (0, H_)], fill='#6d6f9c'); d.polygon([(0, 720), (240, 650), (520, 720), (800, 630), (1000, 690), (W, 640), (W, H_), (0, H_)], fill='#3d5a66'); s = '#2a2f52'
    for x, b, h in ((770, 70, 230), (850, 110, 150), (950, 62, 270), (712, 50, 150)): d.rectangle((x, 700 - h, x + b, 730), fill=s); d.polygon([(x - 12, 700 - h), (x + b + 12, 700 - h), (x + b / 2, 700 - h - 88)], fill='#8a4a3c'); [d.rectangle((x + b * .34, 700 - h + 26 + k * 52, x + b * .66, 700 - h + 56 + k * 52), fill='#ffd36a') for k in range(int(h / 62))]
    d.rectangle((0, 722, W, H_), fill='#3f6b4a'); [d.polygon([(x, 800), (x + 40, 690 + (x * 7 % 50)), (x + 80, 800)], fill='#2b5240') for x in range(-20, W, 64) if not 640 < x < 1060]; d.polygon([(860, 730), (930, 730), (1010, H_), (760, H_)], fill='#d9b98a'); return im
def poly(P, uc, zc, s=1., rot=0.): c, q = math.cos(rot), math.sin(rot); return [(uc + s * (x * c - z * q), zc + s * (x * q + z * c)) for x, z in P]

# ====================================================================== Bauteile
def bogen(uc, r, zk, n=12, a0=0., a1=math.pi): return [(uc - r * math.cos(a0 + (a1 - a0) * i / n), zk + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def ringband(n, uc, zk, r0, r1, y0, y1, m, k=16):
    A, B = bogen(uc, r0, zk, k), bogen(uc, r1, zk, k); [n.prisma([A[i], A[i + 1], B[i + 1], B[i]], y0, y1, m) for i in range(k)]
def rustika(H, F, u0, u1, z0, z1, m, h=.40, l=.9, gruppe='gesims', stuecke=None, r=None):
    """Bossenquader im Verband mit echten Fugen. Mit stuecke (Bruchstücke der Wand dahinter) sitzt ein Teil der Steine fest auf seinem Mauerstück und bricht mit ihm, die übrigen fallen einzeln"""
    n = Netz('rustika'); k = max(1, round((z1 - z0) / h)); h = (z1 - z0) / k; a_ = 0 if F.achse == 'x' else 1; T, N_ = [], {}
    for o in stuecke or ():
        v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) + np.array(o['heim'][:]); T.append((o, Delaunay(v[:, [a_, 2]])))
    for i in range(k):
        x = u0 - (l / 2 if i % 2 else 0)
        while x < u1 - .02:
            a, b = max(u0, x), min(u1, x + l)
            if u1 - b < .22: b = u1
            if b - a > .05:
                if stuecke is None: q = n
                else:
                    da = [o for o, t in T if t.find_simplex(((a + b) / 2, z0 + (i + .5) * h)) >= 0]; q = N_.setdefault(da[0].name, (da[0], Netz('quader')))[1] if da and r.random() < .55 else Netz('quader')
                F.kiste(q, a + .008, b - .008, .002, .045, z0 + i * h + .010, z0 + (i + 1) * h - .010, m, .014)
                if stuecke is not None and not any(q is w for _, w in N_.values()): H.teil(q, 'frei' if r.random() < .6 else gruppe, 9)     # frei: ohne Kleber, bricht als Erstes heraus
            x = b if b == u1 else x + l
    if stuecke is None: return H.teil(n, gruppe, 60)
    for o, q in N_.values(): H.kind(o, q)
def saeule(H, x, y, z0, z1, r, m, gold):
    """Säule mit Basis, kannelierten Trommeln und ionischem Kapitell"""
    n = Netz('basis'); n.box((.76, .70, .16), (x, y - .035, z0 + .08), m, .012); n.dreh([(0, .16), (.36, .16), (.385, .20), (.385, .24), (.36, .28), (.325, .30), (.325, .325), (.35, .35), (.35, .385), (.32, .41), (.30, .44), (0, .44)], (x, y, z0), m, 36); H.teil(n, 'fassade', 250); za, zb = z0 + .443, z1 - .40; k = 5; f = 20
    for i in range(k):
        a, b = za + (zb - za) * i / k, za + (zb - za) * (i + 1) / k - .004; R = lambda z: r * (1 - .16 * ((z - za) / (zb - za)) ** 1.7); w = np.arange(f * 6) / (f * 6) * TAU; kan = 1 - .052 * np.maximum(0, np.sin((np.arange(f * 6) % 6) / 6 * math.pi)) ** .8; V = np.concatenate([np.stack([x + q * R(z) * kan * np.cos(w), y + q * R(z) * kan * np.sin(w), np.full(f * 6, z)], 1) for q, z in ((.985, a), (1, a + .012), (1, b - .012), (.985, b))]); N_ = f * 6
        n = Netz('trommel'); n.add(V, [(j * N_ + c, j * N_ + (c + 1) % N_, (j + 1) * N_ + (c + 1) % N_, (j + 1) * N_ + c) for j in range(3) for c in range(N_)] + [tuple(range(N_))[::-1], tuple(range(3 * N_, 4 * N_))], m); H.teil(n, 'trommel', 420)
    n = Netz('kapitell'); q = r * .84; n.dreh([(0, 0), (q * 1.06, 0), (q * 1.10, .03), (q, .05), (q, .09), (q * 1.32, .17), (q * 1.32, .20), (0, .20)], (x, y, zb), m, 32); n.box((.66, .56, .10), (x, y, zb + .25), m, .02); n.box((.74, .665, .085), (x, y - .018, z1 - .046), m, .015)
    for sx in (-1, 1): n.zyl((x + sx * .30, y - .31, zb + .185), (x + sx * .30, y + .25, zb + .185), .125, m, 24); [n.ring(rr, (x + sx * .30, y - .315, zb + .185), m, .014, 24, 6, (0, 1, 0)) for rr in (.105, .062)]; n.zyl((x + sx * .30, y - .32, zb + .185), (x + sx * .30, y - .345, zb + .185), .032, gold, 14)
    H.teil(n, 'fassade', 220)
def vase(n, p, m, s=1., gruen=None): n.dreh([(0, 0), (.17 * s, 0), (.17 * s, .05 * s), (.07 * s, .09 * s), (.07 * s, .16 * s), (.20 * s, .30 * s), (.25 * s, .48 * s), (.22 * s, .52 * s), (.27 * s, .56 * s), (.27 * s, .60 * s), (0, .60 * s)], p, m, 24)
def lyra(n, p, h, m, d=.05):
    x, y, z = p; n.box((h * .46, d * 2.4, h * .10), (x, y, z + h * .05), m, .01); n.box((h * .20, d * 2., h * .16), (x, y, z + h * .16), m, .01)
    for q in (-1, 1): n.zug([(x + q * h * a, y, z + h * b) for a, b in ((.05, .22), (.20, .27), (.30, .40), (.29, .55), (.19, .70), (.17, .84), (.24, .95), (.33, .97))], [d * v for v in (1, 1.1, 1.1, 1, .9, .85, .8, .5)], m, 10)
    n.zyl((x - h * .20, y, z + h * .82), (x + h * .20, y, z + h * .82), d * .7, m, 10); [n.zyl((x + q * h * .055, y, z + h * .22), (x + q * h * .055, y, z + h * .82), d * .22, m, 6) for q in (-1.5, -.5, .5, 1.5)]
def maske(n, uc, zc, y, s, froh, rot, m, dk):
    """Theatermaske im Giebel: lachend oder weinend"""
    P = []
    for a in np.linspace(0, TAU, 34)[:-1]: x, z = .42 * math.cos(a) * (1 - .16 * max(0, -math.sin(a))), .54 * math.sin(a); P.append((x, z if z < .34 else .34 + (z - .34) * .35))
    n.prisma(poly(P, uc, zc, s, rot), y - .07, y, m); n.prisma(poly(P, uc, zc, s * .86, rot), y - .11, y - .07, m)
    for q in (-1, 1): e = [(q * .17 + .105 * math.cos(a), .10 + .055 * math.sin(a) + (-.05 if froh else .05) * q * math.cos(a) * -1) for a in np.linspace(0, TAU, 14)[:-1]]; n.prisma(poly(e, uc, zc, s, rot), y - .118, y - .10, dk); br = [(q * (.06 + .24 * t), .215 + (.05 * math.sin(t * math.pi) if froh else .07 * (1 - t))) for t in np.linspace(0, 1, 7)]; [n.prisma(poly([br[i], br[i + 1], (br[i + 1][0], br[i + 1][1] + .035), (br[i][0], br[i][1] + .035)], uc, zc, s, rot), y - .13, y - .10, m) for i in range(6)]
    n.prisma(poly([(-.04, .06), (.04, .06), (.065, -.09), (-.065, -.09)], uc, zc, s, rot), y - .145, y - .10, m); t = np.linspace(0, math.pi, 12); A = [(.23 * math.cos(v), (-.17 - .19 * math.sin(v)) if froh else (-.35 + .17 * math.sin(v))) for v in t]; B = [(.23 * math.cos(v), (-.17 - .045 * math.sin(v)) if froh else (-.35 + .035 * math.sin(v))) for v in t]
    [n.prisma(poly([A[i], A[i + 1], B[i + 1], B[i]], uc, zc, s, rot), y - .118, y - .10, dk) for i in range(11)]
def blechdach(H, O, U, V, b, L, m, lu=None, extra=(), bahn=.56, je=2, teilung=1.8):
    """Stehfalzdach: O = Ecke an der Traufe, U = Traufrichtung, V = Richtung zum First, lu(u) = Länge der Bahn an der Stelle u (Walm); fällt in Tafeln"""
    O, U, V = Vector(O), Vector(U).normalized(), Vector(V).normalized(); W = U.cross(V); W = -W if W.z < 0 else W; lu = lu or (lambda u: L); k = max(1, round(b / bahn)); E = sorted({round(b * i / k, 4) for i in range(k + 1)} | {round(e, 4) for e in extra}); nv = max(1, round(L / teilung)); hv = L / nv
    for i0 in range(0, len(E) - 1, je):
        for j in range(nv):
            n = Netz('blech'); v0, v1 = j * hv, (j + 1) * hv - .006; da = False
            for u0, u1 in zip(E[i0:i0 + je + 1], E[i0 + 1:i0 + je + 1]):
                a, c = lu(u0), lu(u1)
                if max(a, c) <= v0 + .02: continue
                um = lambda v: u0 + (u1 - u0) * (v - a) / (c - a) if abs(c - a) > 1e-6 else u0
                P = [(u0, v0) if a > v0 else (um(v0), v0), (u1, v0) if c > v0 else (um(v0), v0)] + ([(u1, min(c, v1))] if c > v0 else []) + ([(um(v1), v1)] if (a - v1) * (c - v1) < 0 else []) + ([(u0, min(a, v1))] if a > v0 else []); Q = []
                for p in P:
                    if not Q or abs(p[0] - Q[-1][0]) + abs(p[1] - Q[-1][1]) > 1e-4: Q.append(p)
                if len(Q) < 3: continue
                da = True; q = len(Q); X_ = [O + U * u + V * v + W * h for h in (0, .022) for u, v in Q]; n.add(X_, [tuple(range(q))[::-1], tuple(range(q, 2 * q))] + [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)], m)
                if a > v0 + .15: e = min(a - .10, v1); X_ = [O + U * (u0 + du) + V * v + W * h for v in (v0, e) for du, h in ((.002, .0), (.034, .0), (.034, .075), (.002, .075))]; n.add(X_, [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
            if da: H.teil(n, 'ziegel', 34)
def balustrade(H, F, u0, u1, z, m):
    k = max(1, round((u1 - u0) / 1.25))
    for i in range(k):
        a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k - .005; n = Netz('balustrade'); F.kiste(n, a, b, -.32, -.04, z, z + .12, m, .012); F.kiste(n, a, b, -.33, -.03, z + .60, z + .72, m, .015); F.kiste(n, a, a + .22, -.31, -.05, z + .12, z + .60, m); q = max(2, round((b - a - .22) / .21))
        for j in range(q): n.dreh([(.06, 0), (.06, .04), (.035, .07), (.072, .17), (.066, .22), (.032, .38), (.05, .42), (.05, .48)], F.p(a + .22 + (b - a - .22) * (j + .5) / q, -.18, z + .12), m, 10)
        H.teil(n, 'balustrade', 60)
def stoffbahn(n, A, B, z0, z1, m, falten=6, tief=.06, raff=None, nz=14):
    """Vorhang zwischen den Punkten A und B (x, y); raff = (Höhe, Restbreite, Seite 0/1): zusammengebunden"""
    A, B = np.array(A, float), np.array(B, float); d = B - A; l = np.linalg.norm(d); q = np.array((-d[1], d[0])) / l; nu = falten * 8; P = []
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz; w = 1.
        if raff: zr, rb, se = raff; t = (z - zr) / (z1 - zr) if z > zr else (zr - z) / (zr - z0) * .45; w = rb + (1 - rb) * max(0, min(1, t)) ** .8
        for i in range(nu + 1): u = i / nu; uu = u * w if not raff or raff[2] == 0 else 1 - (1 - u) * w; x = A + d * uu + q * tief * math.sin(u * falten * TAU) * (.6 + .4 * w); P.append((x[0], x[1], z))
    n.add(P, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nz) for i in range(nu)], m, True)
def stoffbahn_(n, A, B, z0, z1): stoffbahn(n, A, B, z0, z1, SAMT(), 3, .035); return n
def sessel(H, x, y, z, rz=0.):
    """Theatersessel mit runder Lehne; Blick nach +y vor der Drehung"""
    n = Netz('sessel'); n.X = lage((x, y, z + .003), (0, 0, rz)); s = SAMT(); h = holz('#7a4c2a', '#54311b', 2, .4, .3); R = lambda b, h1: [(-b, .36), (b, .36), (b, .80)] + [(b * math.cos(a), .80 + h1 * math.sin(a)) for a in np.linspace(.25, math.pi - .25, 7)] + [(-b, .80)]; n.box((.43, .42, .14), (0, .02, .40), s, .045); n.prisma(R(.225, .15), -.255, -.165, s); n.prisma(R(.25, .185), -.285, -.257, h); n.prisma(R(.19, .10), -.295, -.283, s)
    for q in (-1, 1): n.box((.045, .44, .05), (q * .262, 0, .62), h, .012); n.box((.04, .34, .60), (q * .262, 0, .30), h, .008)
    return H.teil(n, 'moebel', 14)
def bildtuch(H, x0, x1, z0, z1, y, d, nx, nz, hinten, bild, gruppe, kg):
    """bemalter Bühnenprospekt aus nx × nz Bahnen, die im Sturz auseinanderreißen (als eine Tafel stünde er am Ende aufrecht im Schutt)"""
    F = Flaeche('x', y - d / 2, -1)
    for i in range(nx):
        for j in range(nz):
            a, b, c, e = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx, z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz; o = H.teil(Netz('tuch').box((b - a - .004, d, e - c - .004), ((a + b) / 2, y, (c + e) / 2), hinten), gruppe, kg); me = F.feld(a, b, c, e, .002, bild); uv = me.uv_layers[0]
            for q in uv.data: q.uv = ((i + q.uv[0]) / nx, (j + q.uv[1]) / nz)
            H.kind(o, me)
def baumkulisse(H, x, y, z, h, b, c, seed):
    r = random.Random(seed); n = Netz('kulisse'); P = [(-.12, 0), (.12, 0), (.10, .34)] + [(.5 * math.cos(a) * (1 + .16 * math.sin(a * 7 + seed)), .66 + .34 * math.sin(a) * (1 + .12 * math.sin(a * 5 + seed))) for a in np.linspace(-.9, math.pi + .9, 30)] + [(-.10, .34)]; n.prisma([(x + p * b, z + .004 + q * h) for p, q in P], y - .02, y + .02, farbe(c, .85)); n.prisma([(x + p * b * .62 - .06, z + .16 * h + q * h * .80) for p, q in P[3:-1]], y - .032, y - .021, farbe(dunkler(c, 1.28), .85)); n.box((.10, .5, .06), (x, y + .27, z + .035), holz('#b98a55', '#8a5f35', 1)); return H.teil(n, 'moebel', 16)
def bogenfenster(H, F, uc, b, z0, zk, ra):
    """hohes Rundbogenfenster mit Sprossen und Fächer; Glas in Scherben"""
    n = Netz('rahmen'); r = b / 2; w = .075; t0, t1 = -.22, -.14; y0, y1 = .14, .22; [F.kiste(n, x, x + w, t0, t1, z0, zk, ra, .008) for x in (uc - r, uc + r - w)]; F.kiste(n, uc - r + w, uc + r - w, t0, t1, z0, z0 + w, ra, .008); F.kiste(n, uc - r + w, uc + r - w, t0 + .005, t1 + .02, zk - .05, zk + .05, ra, .008); ringband(n, uc, zk, r - w, r - .002, y0, y1, ra)
    F.kiste(n, uc - .045, uc + .045, t0 + .01, t1 + .012, z0 + w, zk - .05, ra, .006); [F.kiste(n, uc + a, uc + e, t0 + .02, t1 - .01, z - .02, z + .02, ra, .004) for z in (z0 + (zk - z0) / 3, z0 + (zk - z0) * 2 / 3) for a, e in ((-r + w, -.045), (.045, r - w))]; ringband(n, uc, zk + .05, .26, .30, y0 + .015, y1 - .01, ra, 10)
    for a in (math.pi / 4, math.pi / 2, math.pi * 3 / 4): c, s = math.cos(a), math.sin(a); n.box((r - w - .30, .05, .04), (uc + c * (.30 + r - w) / 2, y0 + .035, zk + .03 + s * (.30 + r - w) / 2), ra, 0, (0, -a, 0))
    H.teil(n, 'rahmen', 45); g = glas(); q = r - w * .5; S = H.quader(F.p(uc - q, -.19, z0 + .03), F.p(uc + q, -.176, zk - .003), g, g, 9, None, 'glas', .8) + H.konvex(bm_konvex([(x, y, z) for y in (.176, .19) for x, z in bogen(uc, q, zk + .003, 14)]), g, g, 5, None, 'glas', .8)
    for o in S: o.visible_shadow = False
def fluegelfenster(H, uc, b, z0, zk, ra, gl, winkel=math.radians(98)):
    """zwei nach innen aufgeschlagene Fensterflügel mit Viertelbogen"""
    r = b / 2 - .07; w = .06
    for sg in (-1, 1):
        n = Netz('fluegel'); n.X = lage((uc - sg * (r + .005), .20, 0), (0, 0, sg * winkel)); X = lambda a0, a1: (sg * (a0 + a1) / 2); A = lambda a: zk + math.sqrt(max(0, r * r - (r - a) ** 2)); n.box((w, .045, zk - z0 - .02), (X(0, w), 0, (z0 + zk) / 2), ra, .006); n.box((w, .045, zk + r - z0 - .03), (X(r - w, r), 0, (z0 + zk + r) / 2), ra, .006); n.box((r - 2 * w, .045, w), (X(w, r - w), 0, z0 + .04), ra, .006); [n.box((r - 2 * w, .035, .035), (X(w, r - w), 0, z), ra) for z in (z0 + (zk - z0) / 3, z0 + (zk - z0) * 2 / 3, zk)]
        T = [r * (1 - math.cos(q)) for q in np.linspace(0, math.pi / 2, 10)]
        for a, c in zip(T, T[1:]): n.prisma([(sg * a, A(a)), (sg * c, A(c)), (sg * max(c, a + .001), A(c) - w * 1.1), (sg * max(a, .0), max(zk, A(a) - w * 1.1))], -.0225, .0225, ra)
        P = [(sg * .02, z0 + .05), (sg * (r - .02), z0 + .05)] + [(sg * min(a, r - .02), A(a) - .02) for a in T[::-1][:-1]]; n.prisma(P, -.005, .005, gl); n.zyl((sg * (r - .03), -.06, z0 + 1.), (sg * (r - .03), -.06, z0 + 1.16), .012, GOLD(), 8); H.teil(n, 'fassade', 30)

def bruchfeld(H, bm, n, r, m, kern, seiten, drin=lambda x, z: True, tief=.05):
    """Mauerfläche in der Ebene y = 0 in rund n vieleckige Bruchstücke teilen (H.quader zerlegt lange Streifen nur der Länge nach, dann laufen die Risse schnurgerade)"""
    V = np.array([v.co[:] for v in bm.verts]); a, b = V.min(0), V.max(0); P = []
    while len(P) < n:
        K = []
        while len(K) < 12:
            x, z = r.uniform(a[0], b[0]), r.uniform(a[2], b[2])
            if drin(x, z): K.append((min([math.hypot(x - q.x, z - q.z) for q in P], default=0) * r.uniform(.6, 1), x, z))
        _, x, z = max(K); P.append(Vector((x, (a[1] + b[1]) / 2 + r.uniform(-tief, tief), z)))
    return [H._stueck(q, m, kern, seiten, 'fassade', 1.) for q in zerlegen(bm, P)]
def giebelrand(H, sg, schnitte, st, ku, r):
    """Giebelschräge aus Stein mit Kupferabdeckung, quer in Stücke gebrochen: sg = Seite, schnitte = Abstände der Bruchflächen von der Mitte. Im heilen Haus schließen die schrägen Bruchflächen fugenlos"""
    bb = bruchbeton('#b8aa8f'); k1 = (9.70 - ZG - .003) / 4.55; LI = (lambda x: max(ZG + .004, ZG + .007 + (4.55 - x) * k1), lambda x: 9.85 - x * .384, lambda x: 10.0 - x * .38538, lambda x: 10.002 - x * .38538, lambda x: 10.025 - x * .38538); HH = (0., .16, .31, .312, .335)
    E = [(0., 0., 0.)] + [(s, r.uniform(-.45, .45), r.uniform(-.20, .20)) for s in schnitte] + [(None, 0., 0.)]
    for (s0, a0, b0), (s1, a1, b1) in zip(E, E[1:]):
        n = Netz('giebelrand')
        for lo, hi, y0, y1, xe, m in ((0, 1, -.80, D_, 5.0, st), (1, 2, -.90, D_, 5.05, st), (3, 4, -.915, D_, 5.06, ku)):
            R = []
            for y in (y0, y1):
                X = lambda s, a, b, j: xe if s is None else s + a * HH[j] + b * (y + .04)
                A = [(X(s0, a0, b0, lo), lo), (X(s1, a1, b1, lo), lo), (X(s1, a1, b1, hi), hi), (X(s0, a0, b0, hi), hi)]
                if lo == 0 and s1 is None: A.insert(1, (4.557, 0))      # Knick am Fußpunkt des Giebels
                R.append([(sg * x, y, LI[j](x)) for x, j in A])
            q = len(R[0]); se = [(i, q + i, q + (i + 1) % q, (i + 1) % q) for i in range(q)]; zu = {q - 1} | ({q - 3} if s1 is not None else set()); n.add(R[0] + R[1], [tuple(range(q)), tuple(range(q, 2 * q))[::-1]] + [f for i, f in enumerate(se) if i not in zu], m); n.add(R[0] + R[1], [f for i, f in enumerate(se) if i in zu], bb if m is st else ku)
        wo = lambda x: s0 <= x < (s1 or 9.)
        for i in range(9):      # Falze der Abdeckung
            x = .3 + i * .56; z = 10.025 - x * .38538
            if wo(x): n.box((.035, 1.27, .05), (sg * x, -.277, z + .02), ku, 0, (0, sg * math.atan(.38538), 0))
        o = H.teil(n, 'fassade', 110); o['fa'] = 'rand'; n = Netz('zahnschnitt'); Z = [x for x in (4.40 - i * .162 for i in range(27)) if wo(x)]; [n.box((.075, .12, .085), (sg * x, -.52, 9.635 - x * .387), st, 0, (0, sg * math.atan(.388), 0)) for x in Z]
        if Z: H.kind(o, n)
def brocken(H, r, k=110):
    """kleine Mauerbrocken, die bis zum Aufschlag unsichtbar im Mauerwerk der Schauseite stecken und dann an den Rändern herausspringen (Gruppe bank: stoßen nur an Boden, Treppe und Hindernisse)"""
    M = (bruchziegel('#a9654b', '#8a5240'), bruchbeton('#b8aa8f'), OCKER())
    for i in range(k):
        g = r.uniform(.045, .145) if i % 3 else r.uniform(.03, .07); sg = r.choice((-1, 1))
        if i < k * .5: x = r.uniform(.3, 4.2); p = (sg * x, r.uniform(-.30, .20), ZG + (4.55 - x) * .395 - .17)
        else: p = (sg * (XF - .16), .18, r.uniform(1.0, 7.7))
        V = [Vector([r.gauss(0, 1) for _ in range(3)]).normalized() * g * r.uniform(.75, 1.05) for _ in range(9)]; m = M[0 if r.random() < .55 else r.choice((1, 2))]; o = H.konvex(bm_konvex([Vector(p) + v for v in V]), m, m, 1, None, 'bank')[0]; o['fa'] = 'rand'

# ====================================================================== Schauseite (fällt in einem Stück, zerbricht beim Aufschlag)
def schauseite(H):
    i0 = len(H.teile); st, oc, sa, gr, go, iw = STEIN(), OCKER(), SAND(), GRUEN(), GOLD(), saalwand(); F = Flaeche('x', 0., -1); kern = bruchziegel('#8a5a45', '#71483a', '#937f6c'); ra = farbe('#f4efe2', .4, 0, .2); IN = {'+y': iw}; zd, zt = 3.00, 6.60; z0, zk = MF['z0'], MF['zk']; FE = [(-2.80, 1.6), (0., MF['b']), (2.80, 1.6)]; TU = [(-2.80, 1.30), (0., 1.70), (2.80, 1.30)]
    rb = random.Random(21); Q = lambda u0, u1, a, b, m, n: bruchfeld(H, bm_quader((u0, 0, a), (u1, D_, b)), n, rb, m, kern, {**IN, '+z': kern} if b == ZG else IN)
    ed = [-XF] + [v for c, b in TU for v in (c - b / 2, c + b / 2)] + [XF]; ef = [-XF] + [v for c, b in FE for v in (c - b / 2, c + b / 2)] + [XF]
    for u0, u1 in zip(ed[::2], ed[1::2]): Q(u0, u1, ZS + .003, zd, sa, 6); rustika(H, F, u0, u1, ZS + .01, zd, st, gruppe='fassade')
    Q(-XF, XF, zd, z0, oc, 13)
    for u0, u1 in zip(ef[::2], ef[1::2]): Q(u0, u1, z0, zt, oc, 9)
    for c, b in FE:
        P = bogen(c, b / 2, zk, 10); [H.konvex(bm_konvex([(x, y, z) for y in (0, D_) for x, z in (p, q, (q[0], zt), (p[0], zt))]), oc, kern, 1, IN, 'fassade') for p, q in zip(P, P[1:])]
    Q(-XF, XF, zt, ZG, oc, 28)
    # Türen, Verdachungen, Fenster
    for c, b in TU:
        H.oeffnung(F, of(c - b / 2, c + b / 2, ZS + .01, zd, 'tuer', 2, blatt=gr, glasanteil=.62, oberlicht=.42, rahmen=gr)); n = Netz('tuergewaende'); [F.kiste(n, x, x + .15, .003, .075, ZS + .02, zd, st, .01) for x in (c - b / 2 - .15, c + b / 2)]; F.kiste(n, c - b / 2 - .15, c + b / 2 + .15, .003, .085, zd, zd + .14, st, .01); F.kiste(n, c - b / 2 - .24, c + b / 2 + .24, .003, .20, zd + .14, zd + .19, st, .008); F.kiste(n, c - b / 2 - .28, c + b / 2 + .28, .003, .26, zd + .19, zd + .25, st, .012); [F.kiste(n, x - .05, x + .05, .003, .17, zd - .06, zd + .14, st, .01) for x in (c - b / 2 - .08, c + b / 2 + .08)]; H.teil(n, 'fassade', 90)
    for i, (c, b) in enumerate(FE):
        n = Netz('bogengewaende'); r = b / 2; ringband(n, c, zk, r, r + .17, -.055, -.003, st); ringband(n, c, zk, r + .115, r + .17, -.085, -.055, st); [F.kiste(n, x, x + .17, .003, .05, z0 - .0, zk - .10, st, .008) for x in (c - r - .17, c + r)]; [F.kiste(n, x, x + .23, .003, .09, zk - .10, zk, st, .01) for x in (c - r - .20, c + r - .03 + .0)]; F.kiste(n, c - r - .24, c + r + .24, .003, .13, z0 - .11, z0 - .003, st, .012); [F.kiste(n, x - .07, x + .07, .003, .10, z0 - .22, z0 - .11, st, .012) for x in (c - r - .08, c + r + .08)]
        n.prisma([(c - .085, zk + r - .03), (c + .085, zk + r - .03), (c + .14, zk + r + .24), (c - .14, zk + r + .24)], -.13, -.003, st); H.teil(n, 'fassade', 120)
        if i != 1: bogenfenster(H, F, c, b, z0, zk, ra)
        else:
            n = Netz('zarge'); [F.kiste(n, x, x + .065, -.24, -.16, z0 + .002, zk, ra, .008) for x in (c - r + .002, c + r - .067)]; ringband(n, c, zk, r - .065, r - .002, .16, .24, ra); H.teil(n, 'fassade', 25); fluegelfenster(H, c, b, z0, zk, ra, glas())
        # Vorhänge auf der Innenseite
        for sg in (-1, 1): H.teil(stoffbahn_(Netz('vorhang'), (c + sg * (r + .02), .42), (c + sg * (r + (.30 if i == 1 else .34)), .42), z0 - .35, zk + r + .12), 'fassade', 6)
        H.teil(Netz('stange').zyl((c - r - .40, .42, zk + r + .16), (c + r + .40, .42, zk + r + .16), .028, go, 10), 'fassade', 6)
    # Säulen
    for x in (-4.15, -1.45, 1.45, 4.15): saeule(H, x, -.32, ZS + .003, 6.75, .285, st, go)
    # Gebälk
    fr = beton('#e9dcc0', False)
    for name, L in (('architrav', ((4.68, .003, .575, 6.752, 6.88, st), (4.70, .003, .60, 6.88, 7.00, st), (4.73, .003, .645, 7.00, 7.05, st))), ('fries', ((4.68, .003, .58, 7.052, 7.64, fr),)), ('gesims', ((4.74, .003, .645, 7.642, 7.70, st), (4.74, .003, .66, 7.70, 7.775, st), (4.92, -.03, .84, 7.777, 7.85, st), (4.97, -.03, .89, 7.85, ZG - .003, st)))):
        E = [-9.] + [x + rb.uniform(-.22, .22) for x in (-3.55, -2.2, -.75, .85, 2.3, 3.6)] + [9.]
        for e0, e1 in zip(E, E[1:]):
            n = Netz(name); [F.kiste(n, max(-b, e0), min(b, e1), t0, t1, a, c, m, .004) for b, t0, t1, a, c, m in L]
            if name == 'gesims': [F.kiste(n, u, u + .075, .60, .725, 7.70, 7.775, st) for u in np.arange(-4.76, 4.70, .151) if e0 <= u + .037 < e1]
            o = H.teil(n, 'fassade', 120)
            if min(abs(e0), abs(e1)) > 2.7: o['fa'] = 'rand'
            if name == 'gesims' and max(abs(e0), abs(e1)) > 8: q = Netz('kopf'); sg = -1 if e0 < -8 else 1; [F.kiste(q, *sorted((sg * XF, sg * b)), -.355, -.031, a, c, st, .004) for b, a, c in ((4.92, 7.777, 7.85), (4.97, 7.85, ZG - .003))]; H.kind(o, q)     # Rückläufe an der Seite: ihre Hülle läge sonst mitten in der Wand
    # Giebel
    rw = random.Random(12); ku = kupfer(); K = bruchfeld(H, bm_konvex([(x, y, z) for y in (-.46, D_) for x, z in ((-4.55, ZG + .003), (4.55, ZG + .003), (0, 9.70))]), 21, rw, oc, kern, {'+y': iw, '+z': kern, '-z': kern}, lambda x, z: z < 9.62 - abs(x) * .395, .22)
    for o in K: o['fa'] = 'rand'
    giebelrand(H, -1, (1.14, 1.70, 2.82, 3.94), st, ku, rw); giebelrand(H, 1, (.58, 1.70, 2.26, 3.38, 3.94), st, ku, rw); brocken(H, rw)
    hz = holz('#a87c4c', '#74502f', 2); hx = holz('#a87c4c', '#74502f', 0)
    for x, z, b, h in ((-1.55, 8.02, 2.5, .13), (1.75, 8.18, 1.9, .13), (.15, 8.62, .13, 1.5), (-.35, 8.95, .11, .9)): n = Netz('balken'); n.box((b, .075, h), (x, .402 + (.08 if b < h else 0), z), hx if b > h else hz, .008); o = H.teil(n, 'sparren', 25); o['fa'] = 'rand'      # lose Hölzer vom Dachansatz
    dk = farbe('#2a2620', .6); n = Netz('masken'); maske(n, -.50, 8.62, -.462, 1.02, True, .16, go, dk); maske(n, .52, 8.60, -.462, 1.02, False, -.16, go, dk); H.teil(n, 'zier', 60); n = Netz('laub')
    for sg in (-1, 1): [n.prisma(poly([(0, 0), (.13, .055), (.30, .02), (.13, -.055)], sg * (1.15 + i * .30), 8.30 + .02 * i + q * .05, 1., (0 if sg > 0 else math.pi) + q * .55), -.50, -.46, go) for i in range(5) for q in (-1, 1)]; n.zug([(sg * (1.05 + i * .33), -.48, 8.30 + .02 * i) for i in range(6)], .018, go, 6); H.teil(n, 'zier', 12); n = Netz('laub')
    n = Netz('lyra'); n.box((.42, .42, .16), (0, -.50, 10.06), st, .012); lyra(n, (0, -.50, 10.14), .92, go, .052); H.teil(n, 'bank', 40)['fa'] = 'los'
    for sg in (-1, 1): n = Netz('eckvase'); n.box((.44, .44, .22), (sg * 4.72, -.52, 8.17), st, .012); vase(n, (sg * 4.72, -.52, 8.28), st, 1.1); H.teil(n, 'bank', 70)['fa'] = 'los'
    H.buchstaben(F, 'STADTTHEATER', 0, 7.345, .43, farbe('#2c2620', .35, .4), .05, luft=.34, t=.582)
    for o in H.teile[i0:]:
        g = o['g']; ax = abs(o['heim'][0]); z = o['heim'][2]; mauer = o.data.name.startswith('fassade')
        if not o.get('fa'): o['fa'] = 'scherbe' if g == 'glas' else 'los' if g in ('trommel', 'zier', 'buchstabe') else 'rand' if mauer and z > 1.3 and (ax > 3.95 and rw.random() < .8 or z > 7.0 and ax > 2.9) else 'fest'
        FASS.append(o)

# ====================================================================== Haus
def bauen():
    FASS.clear(); H = Haus(5); st, oc, sa, go, iw = STEIN(), OCKER(), SAND(), GOLD(), saalwand(); r = random.Random(7); ra = farbe('#f4efe2', .4, 0, .2); granit = beton('#b3ab9c', False); bb = bruchbeton(); kern = bruchziegel(); ku = kupfer(); par = platten('#a9743f', '#6b4522', .9, .11, .37, .35, .004, .22); buehne = platten('#5b4430', '#2f2218', 2.4, .16, .4, .6, .006, .25); innenp = farbe('#e9dfca', .85)
    # ---------- Unterbau (bleibt liegen)
    S = lambda a, b, m, oben=None: H.quader(a, b, m, bb, 1, {'+z': oben} if oben else None, 'decke')
    S((-4.80, YP + .01, 0), (4.80, .362, ZS - .002), granit, platten('#d9cfba', '#9d9079', .8, .5, .5, .6)); S((-4.80, .362, 0), (4.80, 2.25, ZS), granit, schach()); S((-4.80, 2.25, 0), (4.80, 7.0, ZS), granit, par); S((-4.80, 7.0, 0), (4.80, YE + .05, ZS), granit)
    tritt = beton('#ddd5c4', False); setz = beton('#a0988a', False)
    for i in range(4): y0, y1 = YP - .02 - .32 * (3 - i), YP - .02 - .32 * (2 - i); z = .15 * (i + 1); S((-4.88, y0, 0), (4.88, min(y1, YP), z - .045), setz); S((-4.88, y0 - .035, z - .045), (4.88, min(y1, YP + .3), z), tritt)
    for sg in (-1, 1): S((sg * 4.89, YP - 1.08, 0), (sg * 5.45, .93, ZS + .02), granit); S((sg * 4.87, YP - 1.10, ZS + .021), (sg * 5.47, .93, ZS + .10), st); S((sg * 4.80, YW0 - .06, 0), (sg * (XW + .06), YW1 + .06, ZS), granit, platten('#cbb99a', '#8f7d60', .4, .4, 0, .5))
    S((-4.38, 6.85, ZS + .002), (4.38, YT - .004, 1.5), holz('#6b4a2c', '#4a3019', 0), buehne); S((-2.98, YT - .004, ZS + .002), (2.98, YT + D_ + .004, 1.5), buehne); S((-4.38, YT + D_ + .004, ZS + .002), (4.38, YE - D_ - .006, 1.5), buehne)
    schauseite(H)
    # ---------- Saal: Seitenwände, Decke, Dach
    for sg in (-1, 1):
        F = H.wand('y', YA, YT - .003, sg * (XF - D_ / 2), ZS + .003, 7.66, oc, [of(3.0, 4.0, ZS + .003, 2.75, 'loch'), of(5.4, 6.4, ZS + .003, 2.75, 'loch')], D_, sg, kern, iw, .95); H.gesims(F, YA + .002, YT - .02, 7.40, st, ((.04, .07), (.10, .08), (.20, .10)))
        l = (YT - YA - .03) / 3; [H.teil(Netz('pfette').box((.16, l - .004, .18), (sg * 4.50, YA + .015 + (i + .5) * l, 7.755), holz('#9c7248', '#6f4d2d', 1), .006), 'sparren', 20) for i in range(3)]     # in Stücken, ein 7 m langer Balken schnellt als Hebel hoch
    H.quader((-4.385, YA + .002, 7.05), (4.385, YT - .004, 7.22), farbe('#efe2c4', .8), bb, 24, {'-z': farbe('#f0e4c6', .85), '+z': beton()}, 'decke'); hz = holz('#9c7248', '#6f4d2d', 1); ze, zf, xe = 7.99, 9.93, 5.02; m_ = (zf - ze) / xe
    for i in range(9):
        y = YA + .12 + (YT - YA - .42) * i / 8
        for sg in (-1, 1): a, b = Vector((sg * 4.92, y, ze + .10 * m_ - .13)), Vector((sg * .06, y, zf - .06 * m_ - .13)); n = Netz('sparren'); n.box(((b - a).length, .09, .17), (a + b) / 2, hz, .008, (0, sg * math.atan(m_), 0)); H.teil(n, 'sparren', 28)
        n = Netz('kehlbalken'); n.box((5.0, .06, .15), (0, y + .085, 8.75), hz, .006); H.teil(n, 'sparren', 24); H.teil(Netz('haengesaeule').box((.10, .06, 1.30), (0, y + .155, 7.98), hz, .006), 'sparren', 9)     # getrennt, sonst wippt der Balken beim Fallen und wirft Dachtafeln hoch
    for sg in (-1, 1): blechdach(H, (sg * xe, YA + .004, ze), (0, 1, 0), (-sg * xe, 0, zf - ze), YT - YA - .012, math.hypot(xe, zf - ze), ku)
    for i in range(5): n = Netz('firstblech'); a = YA + .01 + (YT - YA - .03) * i / 5; n.zyl((0, a, zf + .01), (0, a + (YT - YA - .03) / 5 - .01, zf + .01), .09, ku, 12); H.teil(n, 'first', 10)
    for sg in (-1, 1): n = Netz('rinne'); zi = farbe('#6f9c8c', .5, .4); n.zyl((sg * (xe + .06), YA + .01, ze - .04), (sg * (xe + .06), YT - .02, ze - .04), .075, zi, 12); H.teil(n, 'rinne', 12)
    # ---------- Saal: Ränge, Sessel, Leuchter, Foyer
    for sg in (-1, 1):
        for z in (3.20, 5.12):
            H.quader((sg * 3.12, .56, z), (sg * 4.383, 6.82, z + .17), st, bb, 8, {'+z': platten('#2f5a47', '#2a5040', 3., 3., 0, .9), '-z': farbe('#efe2c4', .8)}, 'decke'); k = 6
            for i in range(k):
                a, b = .57 + 6.25 * i / k, .57 + 6.25 * (i + 1) / k - .01; n = Netz('bruestung'); cr = farbe('#f3e8cf', .45, 0, .2); X = sg * 3.035; n.box((.08, b - a, .62), (X, (a + b) / 2, z + .33), cr, .01); n.box((.13, b - a, .06), (X, (a + b) / 2, z + .67), farbe('#2b5f48', .85), .025); n.box((.12, b - a, .035), (X, (a + b) / 2, z + .56), go, .01); n.box((.12, b - a, .05), (X, (a + b) / 2, z + .04), go, .012); n.box((.05, (b - a) * .62, .24), (X - sg * .035, (a + b) / 2, z + .31), go, .02); n.box((.05, (b - a) * .54, .18), (X - sg * .045, (a + b) / 2, z + .31), cr, .02); n.zyl((X - sg * .05, (a + b) / 2, z + .31), (X - sg * .085, (a + b) / 2, z + .31), .075, go, 14); H.teil(n, 'gesims', 26)
            for i in range(6): sessel(H, sg * 3.72, .95 + i * 1.02, z + .17, sg * .62)
        for y in (.75, 2.75, 4.75, 6.65):
            for z0, z1 in ((ZS + .004, 3.196), (3.374, 5.116)): n = Netz('stuetze'); n.dreh([(.12, 0), (.12, .06), (.065, .12), (.055, z1 - z0 - .22), (.07, z1 - z0 - .18), (.13, z1 - z0 - .04), (.13, z1 - z0)], (sg * 3.25, y, z0), go if z0 < 1 else st, 16); H.teil(n, 'saeule', 40)
    for j in range(5):
        for i in range(4): [sessel(H, sg * (.84 + i * .60), 2.75 + j * .88, ZS) for sg in (-1, 1)]
    n = Netz('leuchter'); zc, yc = 4.95, 3.4; n.zyl((0, yc, 7.02), (0, yc, zc + .8), .02, go, 8); n.dreh([(0, 7.02 - zc), (.16, 7.02 - zc), (.10, 6.93 - zc), (0, 6.93 - zc)], (0, yc, zc), go, 18); n.dreh([(0, -.45), (.05, -.40), (.11, -.28), (.05, -.12), (.16, .05), (.07, .22), (.05, .5), (.12, .62), (.04, .8), (0, .8)], (0, yc, zc), go, 20)
    for R, zz, k in ((.95, 0, 12), (.55, .42, 8)):
        n.ring(R, (0, yc, zc + zz), go, .03, 40, 8, (0, 0, 1)); kr = farbe('#fff6de', .08, 0, 1.)
        for i in range(k): a = i * TAU / k; x, y = R * math.cos(a), yc + R * math.sin(a); n.zug([(0, yc, zc + zz - .12), (x * .5, yc + (y - yc) * .5, zc + zz - .20), (x, y, zc + zz)], .014, go, 6); n.zyl((x, y, zc + zz + .02), (x, y, zc + zz + .17), .026, kr, 8); n.dreh([(0, 0), (.032, .035), (.02, .08), (0, .12)], (x, y, zc + zz + .17), licht('#ffd79a', 14.), 8); n.dreh([(0, -.20), (.035, -.10), (0, 0)], (x, y, zc + zz - .03), kr, 6)
    H.teil(n, 'kugel', 70)
    for sg in (-1, 1):   # Foyer vorn im Saal
        n = Netz('rundbank'); n.dreh([(0, 0), (.62, 0), (.62, .10), (.66, .14), (.66, .42), (.60, .47), (.30, .47), (.22, .90), (0, .90)], (sg * 2.15, 1.35, ZS + .004), SAMT(), 32); n.dreh([(.665, .10), (.68, .12), (.665, .15)], (sg * 2.15, 1.35, ZS + .004), go, 32); vase(n, (sg * 2.15, 1.35, ZS + .905), st, .7); H.teil(n, 'moebel', 40)
        n = Netz('pult'); n.box((.5, 1.3, 1.02), (sg * 4.10, 1.55, ZS + .514), holz('#7a4c2a', '#54311b', 2), .02); n.box((.6, 1.42, .05), (sg * 4.06, 1.55, ZS + 1.055), st, .012); H.teil(n, 'moebel', 60)
    for x in (-1.05, 1.05):
        n = Netz('pfosten'); [n.dreh([(0, 0), (.15, 0), (.15, .02), (.03, .05), (.025, .92), (.05, .95), (.04, 1.0), (0, 1.02)], (x, y, ZS + .004), go, 14) for y in (.85, 2.1)]; n.zug([(x, .85 + 1.25 * t, ZS + .90 - .55 * t * (1 - t) * 1.6) for t in np.linspace(0, 1, 9)], .025, SAMT(), 8); H.teil(n, 'moebel', 9)
    H.lampe(0, 3.4, 4.6, 5.0, 4.5, 210); H.lampe(0, 1.3, 3.1, 6.5, 1.2, 60)
    # ---------- Bühnenturm: Portalwand, Seiten, Rückwand, Kupferdach
    H.wand('x', -XF, XF, YT + D_ / 2, ZS + .003, 7.22, iw, [of(-3.0, 3.0, ZS + .003, 5.65, 'loch')], D_, -1, kern, farbe('#4a4038', .9), .85); FT = H.wand('x', -XF, XF, YT + D_ / 2, 7.223, ZT, oc, [], D_, -1, kern, farbe('#4a4038', .9), .8); FS = {}
    for sg in (-1, 1): FS[sg] = H.wand('y', YT + D_, YE - D_, sg * (XF - D_ / 2), ZS + .003, ZT, oc, [], D_, sg, kern, farbe('#4a4038', .9), .75)
    H.wand('x', -XF, XF, YE - D_ / 2, ZS + .003, ZT, oc, [], D_, 1, kern, farbe('#4a4038', .9), .5); pr = ((.05, .10), (.09, .07), (.17, .06), (.24, .10))
    for F, a, b in ((FT, -XF - .22, XF + .22), (FS[-1], YT + .002, YE), (FS[1], YT + .002, YE)):
        H.gesims(F, a, b, 11.62, st, pr); n_ = 4 if F is FT else 2; w = (XF * 2 if F is FT else YE - YT) / n_; lo = -XF if F is FT else YT
        zu = 9.0 if F is not FT else 7.3; [H.teil(F.kiste(Netz('lisene'), lo + i * w - (0 if i == 0 else .55 if i == n_ else .275), lo + i * w + (.55 if i == 0 else 0 if i == n_ else .275), .003, .055, max(zu, 8.1), 11.60, st, .008), 'gesims', 90) for i in range(n_ + 1)]
        for i in range(n_):   # Rundfenster zwischen den Lisenen
            u = lo + (i + .5) * w; n = Netz('rundfenster'); A = F.p(u, .004, 10.88); q = Vector(F.p(u, 1, 0)) - Vector(F.p(u, 0, 0)); [n.zyl(Vector(A) + q * t0, Vector(A) + q * t1, R, m, 32) for t0, t1, R, m in ((0, .05, .50, st), (.05, .085, .45, st), (.03, .088, .37, farbe('#1d2a2c', .08, 0, 1.)))]; F.kiste(n, u - .37, u + .37, .075, .10, 10.86, 10.90, ra); F.kiste(n, u - .02, u + .02, .075, .10, 10.51, 11.25, ra); H.teil(n, 'uhr', 45)
            if F is not FT and i < 2: n = Netz('laden'); F.kiste(n, u - .42, u + .42, .003, .07, 8.25, 9.95, st, .01); [F.kiste(n, u - .33, u + .33, .06, .10, 8.36 + j * .125, 8.44 + j * .125, farbe('#4f6e60', .6), .004) for j in range(12)]; H.teil(n, 'uhr', 60)
    ex, ey, zt = 5.02, .27, 12.20; hx, hy = ex, (YE - YT) / 2 + ey; h_ = 1.75; a_ = hy * 1.02; L1, L2 = math.hypot(hy, h_), math.hypot(a_, h_); ym = (YT + YE) / 2; brett = lambda i, j: Netz('traufbrett').box(((2 * hx - .1) / 3 - .004, (2 * hy - .1) / 3 - .004, .05), (i * (2 * hx - .1) / 3, ym + j * (2 * hy - .1) / 3, zt - .06), ku, .004); H.teil(brett(0, 0), 'first', 60)
    for sg in (-1, 1):
        blechdach(H, (-hx, ym + sg * hy, zt), (1, 0, 0), (0, -sg * hy, h_), 2 * hx, L1, ku, lambda u: .985 * L1 * max(0, min(1, u / a_, (2 * hx - u) / a_)), (a_, 2 * hx - a_)); blechdach(H, (sg * hx, ym - hy, zt), (0, 1, 0), (-sg * a_, 0, h_), 2 * hy, L2, ku, lambda u: .985 * L2 * max(0, min(1, u / hy, (2 * hy - u) / hy)), (hy,))
        for s2 in (-1, 1): n = Netz('grat'); n.zyl((sg * hx, ym + s2 * hy, zt + .03), (sg * (hx - a_ + .12), ym + s2 * .10, zt + h_ - .02), .07, ku, 10); H.teil(n, 'first', 12)
        for i in range(8): x = -(hx - a_) + 2 * (hx - a_) * i / 7; a, b = Vector((x, ym + sg * (hy - .25), zt + .05)), Vector((x, ym + sg * .07, zt + h_ - .22)); n = Netz('sparren'); n.box((.09, (b - a).length, .15), (a + b) / 2, hz, .008, (math.atan2(b.z - a.z, b.y - a.y), 0, 0)); H.teil(n, 'sparren', 26)
    n = Netz('firstrohr'); n.zyl((-(hx - a_), ym, zt + h_ + .03), (hx - a_, ym, zt + h_ + .03), .085, ku, 12); H.teil(n, 'first', 25)
    for sg in (-1, 1):
        n = Netz('knauf'); n.dreh([(0, 0), (.16, 0), (.10, .12), (.05, .20), (.05, .45), (.14, .55), (.16, .66), (.10, .78), (.02, .84), (.015, 1.25), (0, 1.27)], (sg * (hx - a_), ym, zt + h_ + .11 - .10), go, 18)
        # Der Knauf sitzt fest auf der obersten Blechtafel der Walmseite und fällt mit ihr, sonst schwebt er beim Einsinken über dem Dach
        def nah_(o): v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); return np.linalg.norm(v.reshape(-1, 3) + np.array(o['heim'][:]) - (sg * (hx - a_), ym, zt + h_), axis=1).min()
        H.kind(min((o for o in H.teile if o['g'] == 'ziegel' and o['heim'][2] > 12.5 and nah_(o) < .30), key=lambda o: abs(o['heim'][1] - ym) - .5 * sg * o['heim'][0]), n)
    # ---------- Bühne: Portal, Vorhang, Kulissen, Prospekte
    F = Flaeche('x', YT, -1); [H.teil(F.kiste(F.kiste(Netz('portal'), *sorted((sg * 3.0, sg * 3.34)), .004, .16, 1.503, 5.645, go, .03), *sorted((sg * 3.36, sg * 3.62)), .004, .10, 1.503, 5.64, farbe('#f3e8cf', .45, 0, .2), .02), 'portal', 60) for sg in (-1, 1)]; n = Netz('portalsturz'); F.kiste(n, -3.34, 3.34, .004, .16, 5.65, 5.98, go, .03); F.kiste(n, -3.62, 3.62, .004, .12, 6.0, 6.22, go, .03); lyra(n, (0, YT - .14, 6.2), .70, go, .04); H.teil(n, 'portal', 60)
    for sg in (-1, 1):
        n = Netz('hauptvorhang'); y = YT + D_ + .16; stoffbahn(n, (sg * 2.95, y), (sg * 1.35, y), 1.56, 5.75, SAMT(), 8, .075, (2.75, .50, 0)); n.box((.62, .20, .09), (sg * 2.58, y, 2.75), go, .03); stoffbahn(n, (sg * 2.95, y), (sg * 1.95, y), 1.515, 1.60, go, 8, .08); H.teil(n, 'moebel', 24)
    n = Netz('lambrequin'); [stoffbahn(n, (x, YT + D_ + .30), (x + .98, YT + D_ + .30), 4.85 + .20 * abs(math.sin(i)), 5.72, SAMT(), 3, .05) for i, x in enumerate(np.arange(-2.95, 2.5, .985))]; H.teil(n, 'moebel', 20)
    n = Netz('rampe'); n.box((5.4, .16, .10), (0, 6.98, 1.555), farbe('#2a2622', .5), .01); [n.dreh([(0, 0), (.055, .02), (.05, .07), (0, .09)], (x, 7.02, 1.605), licht('#ffdf9e', 5.), 10) for x in np.arange(-2.5, 2.6, .5)]; H.teil(n, 'moebel', 12)
    pb = bildmat('prospekt', prospekt(), .8, 0, .30); bildtuch(H, -3.6, 3.6, 1.53, 6.43, 9.57, .03, 4, 3, farbe('#cdbf9f', .9), pb, 'moebel', 5); tu = bildmat('turmtuch', prospekt().transpose(Image.FLIP_LEFT_RIGHT), .8, 0)
    for i, y in enumerate((8.45, 9.35, 10.25)): bildtuch(H, -3.1, 3.1, 7.4, 10.995, y, .02, 4, 2, farbe(('#7f9f8a', '#c9a878', '#88a4b8')[i], .9), tu if i % 2 == 0 else pb, 'prospekt', 4); H.teil(Netz('zugstange').zyl((-3.2, y, 11.03), (3.2, y, 11.03), .03, farbe('#30343a', .4, .7), 8), 'prospekt', 12)
    for x, y, h, b, c, s in ((-2.1, 8.55, 2.6, 1.4, '#4d7a4a', 1), (2.75, 8.65, 2.2, 1.1, '#4f8a55', 2), (1.55, 10.4, 2.6, 1.3, '#5f8a4e', 4), (-1.3, 10.8, 2.7, 1.4, '#4a7a58', 5)): baumkulisse(H, x, y, 1.5, h, b, c, s)
    n = Netz('hauskulisse'); n.X = lage((-.85, -.35, 0)); hk = farbe('#e6c79a', .85); n.prisma([(-.1, 1.505), (1.0, 1.505), (1.0, 3.1), (1.2, 3.1), (.45, 3.95), (-.3, 3.1), (-.1, 3.1)], 9.18, 9.22, hk); n.prisma([(1.2, 3.1), (.45, 3.95), (-.3, 3.1), (-.3, 3.0), (.45, 3.82), (1.2, 3.0)], 9.14, 9.18, farbe('#7a4a36', .8)); n.box((.36, .02, .85), (.22, 9.165, 1.95), farbe('#5c7f8f', .7)); n.box((.32, .02, .36), (.72, 9.165, 2.45), farbe('#ffe0a0', .7)); n.box((.36, .02, .04), (.72, 9.155, 2.45), farbe('#7a4a36', .8)); n.box((.10, .5, .06), (.45, 9.48, 1.54), hz); H.teil(n, 'moebel', 22)
    n = Netz('truhe'); n.X = lage((1.35, .0, 0)); n.box((.8, .5, .42), (-.55, 8.35, 1.72), holz('#9a6a38', '#6a4420', 0), .03); n.box((.84, .54, .07), (-.55, 8.35, 1.965), holz('#7a4c2a', '#54311b', 0), .02); n.box((.12, .02, .14), (-.55, 8.09, 1.90), go, .01); H.teil(n, 'moebel', 18); l = H.lampe(0, 8.6, 6.4, 5.0, 2.6, 620, (1., .86, .66)); l = area('raumlicht', (.7, 7.95, 5.2), (.9, 9.6, 2.2), 3.4, 330, (1., .90, .76), .6); l.visible_camera = False; H.lampen.append(l)
    # ---------- Flügel
    for sg in (-1, 1): fluegel_bau(H, sg, r)
    for sg in (-1, 1): n = Netz('kandelaber'); laterne_klein(n, (sg * 5.17, YP - .72, ZS + .103)); H.teil(n, 'kandelaber', 80)
    [H.teil(brett(i, j), 'glas', 15) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]     # übrige Felder der Dachuntersicht; Gruppe glas: ohne Kleber, stößt nur an Decken und Boden
    HAUS[:] = [H]; pruefe(H); return H
def laterne_klein(n, p, h=2.1):
    g = farbe('#2f3a35', .4, .6); x, y, z = p; n.dreh([(0, 0), (.17, 0), (.17, .08), (.10, .16), (.10, .34), (.05, .42), (.04, h - .5), (.07, h - .46), (.03, h - .40), (0, h - .40)], p, g, 16); n.dreh([(.0, h - .40), (.09, h - .40), (.16, h - .02), (.0, h - .02)], p, licht('#ffe3b0', 5.), 6, glatt=False); [n.zyl((x + .09 * math.cos(a), y + .09 * math.sin(a), z + h - .40), (x + .16 * math.cos(a), y + .16 * math.sin(a), z + h), .011, g, 6) for a in np.arange(6) * TAU / 6]; n.dreh([(0, h - .02), (.20, h - .02), (.10, h + .10), (.05, h + .13), (.05, h + .19), (0, h + .21)], p, g, 12, glatt=False)
def fluegel_bau(H, sg, r):
    st, oc, go = STEIN(), OCKER(), GOLD(); kern = bruchziegel(); ra = farbe('#f4efe2', .4, 0, .2); ip = farbe('#e9dfca', .85); x0, x1 = sorted((sg * (XF + .003), sg * XW)); um = lambda u: u; par = platten('#c59a64', '#8d6a3f', .9, .11, .37, .35, .004, .22); uc = sg * 6.62; Z = ((ZS + .003, 3.20), (3.40, 6.10)); ES = ((ZS, 3.2), (3.4, 6.1))
    for g, (z0, z1) in enumerate(Z):
        V = [] if g == 0 else [dict(o, rollo=r.choice((0, .3, .45)), stoff='#e9e2d2') for o in (of(uc + q * .90 - .48, uc + q * .90 + .48, z0 + .72, z0 + 2.32, nx=2, nz=2, kaempfer=.68, rahmen=ra, bankmat=st, gewaende=st) for q in (-1, 1))]; W = [dict(o, rollo=r.choice((0, 0, .3)), stoff='#e9e2d2') for o in reihe(YW0 + .8, YW1 - .6, 3, 1.05, z0 + (.75 if g else .85), z0 + (2.32 if g else 2.35), nx=2, nz=2, kaempfer=.68, rahmen=ra, bankmat=st, gewaende=st)]
        i0 = len(H.teile); F = H.wand('x', x0, x1, YW0 + D_ / 2, z0, z1, oc if g else putz('#cfc0a0', .6), V, D_, -1, kern, ip, 1.05 if g else 1.35); i1 = len(H.teile); A = H.wand('y', YW0 + D_, YW1 - D_, sg * (XW - D_ / 2), z0, z1, oc, W, D_, sg, kern, ip, .95); MF_, MA_ = ([o for o in q if o['g'] == 'wand'] for q in (H.teile[i0:i1], H.teile[i1:])); H.wand('x', x0, x1, YW1 - D_ / 2, z0, z1, oc, [], D_, 1, kern, ip, .6); FA = (F, A) if g == 0 else FB
        if g == 0:
            FB = (F, A); rq = random.Random(40 + sg); rustika(H, F, x0 + (.05 if sg > 0 else .0), x1 - (.05 if sg < 0 else 0.), ZS + .01, 3.10, st, stuecke=MF_, r=rq); wo = sorted([(o['u0'] - .145, o['u1'] + .145) for o in W]); ed = [YW0 - .045] + [v for p in wo for v in p] + [YW1]
            for a, b in zip(ed[::2], ed[1::2]): rustika(H, A, a, b, ZS + .01, 3.10, st, stuecke=MA_, r=rq)
        else:
            for q in (-1, 1): c = uc + q * .90; n = Netz('verdachung'); F.kiste(n, c - .64, c + .64, .003, .13, z0 + 2.49, z0 + 2.55, st, .01); F.kiste(n, c - .68, c + .68, .003, .18, z0 + 2.55, z0 + 2.60, st, .01); H.teil(n, 'gesims', 40)
            for o in W: c = (o['u0'] + o['u1']) / 2; n = Netz('verdachung'); A.kiste(n, c - .70, c + .70, .003, .14, z0 + 2.49, z0 + 2.58, st, .01); H.teil(n, 'gesims', 40)
        H.decke(x0, x1, YW0, YW1, z1, z1 + .20, par if g == 0 else kies('#b5ae9f'), rand=st); e0, e1 = (x0 + .22, x1 + .10) if sg > 0 else (x0 - .10, x1 - .22)
        H.gesims(F, e0, e1, 3.12 if g == 0 else 6.005, st, ((.04, .07), (.10, .12)) if g == 0 else ((.05, .08), (.10, .07), (.20, .14)), 1.2); H.gesims(A, YW0, YW1, 3.12 if g == 0 else 6.005, st, ((.04, .07), (.10, .12)) if g == 0 else ((.05, .08), (.10, .07), (.20, .14)))
        H.lampe(uc, 4.5, z1 - .10, 2.2, 5.5, 60)
    F, A = FB; balustrade(H, F, x0 + (.02 if sg > 0 else 0), x1 - (.0 if sg > 0 else .02), 6.303, st); balustrade(H, A, YW0 + .36, YW1, 6.303, st); n = Netz('eckvase'); n.box((.40, .40, .10), (sg * (XW - .19), YW0 + .19, 7.075), st, .01); vase(n, (sg * (XW - .19), YW0 + .19, 7.125), st, 1.15); H.teil(n, 'zier', 50)
    n = Netz('oberlicht'); n.box((1.5, 3.4, .30), (sg * 6.5, 5.2, 6.455), farbe('#cfd3d0', .5, .3), .02); [n.box((.72, .78, .04), (sg * 6.5 + p * .37, 3.95 + i * .83, 6.625), farbe('#28383c', .08, 0, 1.), .004) for p in (-1, 1) for i in range(4)]; H.teil(n, 'dach', 120)
    # Schaukasten mit zwei Plakaten
    br = farbe('#5a4426', .35, .7); n = Netz('schaukasten'); b, h, zc = 2.52, 1.72, 1.86; F.kiste(n, uc - b / 2, uc + b / 2, .048, .10, zc - h / 2, zc + h / 2, farbe('#f2ead6', .7)); [F.kiste(n, x, x + .08, .048, .20, zc - h / 2 - .04, zc + h / 2 + .04, br, .012) for x in (uc - b / 2 - .04, uc - .04, uc + b / 2 - .04)]; [F.kiste(n, uc - b / 2, uc + b / 2, .048, .20, z, z + .08, br, .012) for z in (zc - h / 2 - .04, zc + h / 2 - .04)]
    F.kiste(n, uc - b / 2 - .14, uc + b / 2 + .14, .048, .46, zc + h / 2 + .07, zc + h / 2 + .12, kupfer(), .01); F.kiste(n, uc - b / 2 + .1, uc + b / 2 - .1, .36, .42, zc + h / 2 + .035, zc + h / 2 + .068, licht('#fff0cf', 7.)); o = H.teil(n, 'schild', 45)
    for i, q in enumerate((-1, 1)): k = i + (0 if sg < 0 else 2); H.kind(o, F.feld(uc + q * .605 - .50, uc + q * .605 + .50, zc - .715, zc + .715, .104, bildmat(f'plakat{k}', plakat(k), .5, .1, .12)))
    # Einrichtung: Garderobe und Probenraum
    k = sg * 6.2
    n = Netz('tresen'); n.box((2.2, .55, 1.0), (k, 3.0, ZS + .505), holz('#7a4c2a', '#54311b', 2), .02); n.box((2.34, .68, .05), (k, 3.0, ZS + 1.032), st, .01); H.teil(n, 'moebel', 60); [kleiderstange(H, k, 4.2 + i * .95, ZS + .004, 2.0, i + sg + 3) for i in range(4)]
    if sg < 0: [kleiderstange(H, k, 2.4 + i * 1.05, 3.404, 2.1, i + 11, True) for i in range(5)]; regal(H, k, 8.75, 3.4, 2., .4, 1.9, 0., seed=4)
    else:
        n = Netz('klavier'); sw = farbe('#1b1a1c', .15, 0, 1.); n.box((1.45, .62, .62), (k, 2.6, 3.4 + .92), sw, .02); n.box((1.45, .34, .10), (k, 2.14, 3.4 + .72), sw, .015); n.box((1.30, .16, .02), (k, 2.06, 3.4 + .782), farbe('#f6f2e6', .3)); [n.box((.10, .5, .60), (k + q * .66, 2.4, 3.4 + .306), sw, .01) for q in (-1, 1)]; H.teil(n, 'moebel', 120); [stuhl(H, k + (i % 3 - 1) * .75, 4.3 + (i // 3) * .9, 3.4, math.pi, r.choice(('#3f7f9f', '#c98a3a', '#6f8f4a'))) for i in range(9)]; regal(H, k, 8.75, 3.4, 2., .4, 1.9, 0., seed=8)
def kleiderstange(H, x, y, z, b, seed, bunt=False):
    r = random.Random(seed); n = Netz('kleiderstange'); me = farbe('#8b8f92', .3, .8); [n.zyl((x + q * b / 2, y, z), (x + q * b / 2, y, z + 1.65), .02, me, 8) for q in (-1, 1)]; [n.box((.05, .5, .04), (x + q * b / 2, y, z + .022), me) for q in (-1, 1)]; n.zyl((x - b / 2, y, z + 1.62), (x + b / 2, y, z + 1.62), .018, me, 8); u = -b / 2 + .12
    while u < b / 2 - .1: h = r.uniform(.8, 1.25); c = r.choice(('#c98a3a', '#4f7fa0', '#8a4f7a', '#d8c08a', '#4f8a6a', '#e4dccb', '#7a5aa0') if bunt else ('#2f3338', '#5a4a3a', '#6d7378', '#8a7a62', '#39465a')); n.box((.07, .42, h), (x + u, y, z + 1.55 - h / 2), farbe(c, .9), .03); u += r.uniform(.09, .15)
    return H.teil(n, 'moebel', 16)

# ====================================================================== Kippen der Schauseite
def pose(th):
    """Drehung der Schauseite um ihre Fußkante"""
    P = Vector((0, YP, ZS)); return P, Euler((th, 0, 0)).to_quaternion()
def grund(y): return np.where(y < -6.08, -.06, np.where(y < -6., .03, np.where(y < YP - .98, 0., np.minimum(ZS, .15 * np.ceil((y - (YP - .98)) / .32)))))
def endwinkel():
    """Winkel, bei dem der erste feste Teil der Schauseite den Boden berührt"""
    Q = []
    for o in FASS:
        if o['fa'] in ('fest', 'rand'): v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) + np.array(o['heim'][:]); Q.append(v[:, 1:] - (YP, ZS))
    Q = np.concatenate(Q); Q = Q[Q[:, 1] > 1.2]
    for g in np.arange(86., 102., .1):
        t = math.radians(g); y, z = YP + Q[:, 0] * math.cos(t) - Q[:, 1] * math.sin(t), ZS + Q[:, 0] * math.sin(t) + Q[:, 1] * math.cos(t)
        if (z - grund(y)).min() < .012: return t
    return math.radians(95)
def verlauf(te):
    """Winkel je Bild ab T_LOS: Pendel mit Schwerpunkt auf halber Höhe, kleiner Stoß am Anfang, ein knapper Rückprall"""
    th, w, A, n, auf = 0., 0., [0.], 8, None; dt = 1 / FPS / n; k = 1.5 * 9.81 / 9.4
    for f in range(1, 400):
        for i in range(n):
            t = (f - 1 + i / n) / FPS; w += (k * math.sin(th) + (1.9 if t < .32 else 0)) * dt; th += w * dt
            if th >= te:
                th = te
                if auf is None: auf = f; w = -.05 * w
                else: w = 0. if abs(w) < .06 else -.25 * w
        A.append(th)
        if auf and f > auf + 45: break
    return A, auf
def pruefe(H):
    """rechnet nach, wie viel Luft das Kassenhäuschen in der Fensteröffnung hat"""
    te = endwinkel(); A, auf = verlauf(te); K = np.array([(x * r, KY + y * r, z) for z, r in KIOSK_UMRISS for x, y in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -.68), (-.68, -1), (1, -.68), (.68, -1), (-1, .68), (-.68, 1), (1, .68), (.68, 1), (0, 0))]); r = MF['b'] / 2 - .067; z0, zk = MF['z0'], MF['zk']; m = 9.
    for t in np.linspace(math.radians(40), te, 400):
        dy, dz = K[:, 1] - YP, K[:, 2] - ZS; ny, nz = dy * math.cos(t) + dz * math.sin(t), -dy * math.sin(t) + dz * math.cos(t); y, z = ny + YP, nz + ZS; i = (y > -.10) & (y < D_ + .10)
        for x, zz in zip(K[i, 0], z[i]): m = min(m, zz - z0, (r - abs(x)) if zz < zk else r - math.hypot(x, zz - zk))
    lage_fest(te); print('Physik Schauseite: Endwinkel', round(math.degrees(te), 1), 'Grad, Aufschlag bei', round(T_LOS + auf / FPS, 2), 's, Luft um das Kassenhäuschen', round(m, 3), 'm', flush=True); return te, A, auf
def scholle(x, z):
    """Lage der Bruchscholle, zu der die Stelle (x, z) der Schauseite nach dem Aufschlag gehört: Das Feld um das Mittelfenster bleibt liegen, die Seitenfelder knicken nach außen ab, der Fuß knickt über der Treppe ab"""
    f = .28 * math.sin(5.1 * x + .7) + .2 * math.sin(11.3 * x + 2.); D3 = lambda a, w, ax, t: Matrix.Translation(Vector(a) + Vector(t)) @ Matrix.Rotation(w, 4, ax) @ Matrix.Translation(-Vector(a)); sg = -1 if x < 0 else 1
    if z > 6.95 + f: return Matrix()
    if z < 3.15 + f: i = 0 if x < -1.5 else 1 if x < 1.5 else 2; return D3((0, 0, 3.05), (-.090, -.062, -.078)[i], 'X', (0, -.02, 0)) @ D3(((-3.1, 0, 3.1)[i], 0, 0), (.03, -.012, -.025)[i], 'Z', (0, 0, 0))
    if abs(x) > 1.5 + .2 * math.sin(4 * z + x): return D3((sg * 1.75, 0, 0), -sg * (.105 if sg < 0 else .085), 'Z', (sg * .03, -.05, 0)) @ D3((0, 0, 5.), -.018 * sg, 'X', (0, 0, 0))
    return D3((0, 0, 5.), .010, 'X', (0, -.03, 0))
def lage_fest(te):
    """Endlage der festen Teile nach dem Bruch: {Name: (Ort, Drehung)}. Kein Teil steckt im Boden oder in der Treppe, das Kassenhäuschen bleibt frei"""
    r = random.Random(3); P, q = pose(te); W = Matrix.Translation(P) @ q.to_matrix().to_4x4() @ Matrix.Translation(-P); L = {}; m = 9.; hub = 0.
    for o in FASS:
        if o['fa'] != 'fest': continue
        c = Vector(o['heim']); M = scholle(c.x, c.z); mauer = o.data.name.startswith('fassade'); a = .55 + .45 * min(1., math.hypot(c.x / 3.2, (c.z - 4.4) / 2.6)); fuss = c.z < 2.0
        nm = o.data.name; weit = Vector((c.x * .030, 0, (c.z - 4.4) * .030)); w3 = lambda a, b, c_: Euler((r.uniform(-a, a), r.uniform(-b, b), r.uniform(-c_, c_)))
        if mauer: a *= 1.5 if c.z > 6.7 else 1.; j = weit + Vector((0, r.uniform(-.03, .05) if fuss else r.uniform(-.11, .02) * a, 0)); e = w3(.060 * a, .025 * a, .060 * a)
        elif nm.startswith(('architrav', 'fries', 'gesims')): j = weit + Vector((0, r.uniform(-.04, 0), 0)); e = w3(.03, .015, .02)
        elif nm.startswith('vorhang'): innen_ = abs(c.x) < 1.5; j = weit + Vector((0 if innen_ else r.uniform(-.08, .08), .025, 0 if innen_ else r.uniform(-.1, .1))); e = Euler((r.uniform(-.02, .02), r.uniform(-.045, .045) if innen_ else r.choice((-1, 1)) * r.uniform(.06, .17), 0))
        elif nm.startswith('stange'): j = weit + Vector((0, .02, 0)); e = w3(0, .05, .02)
        elif o['g'] in ('tuer', 'rahmen'): j = weit + Vector((0, r.uniform(-.03, .01), 0)); e = w3(.03, .015, .03)
        else: j = weit; e = Euler((0, 0, 0))
        T = W @ M @ Matrix.Translation(c + j) @ e.to_matrix().to_4x4(); v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ np.array(T)[:3, :3].T + np.array(T)[:3, 3]; auf_ = max(0., float((grund(v[:, 1]) + .012 - v[:, 2]).max())); hub = max(hub, auf_); T = Matrix.Translation((0, 0, auf_)) @ T; v[:, 2] += auf_; rk = np.interp(v[:, 2], [z for z, _ in KIOSK_UMRISS], [w for _, w in KIOSK_UMRISS]); m = min(m, float((np.maximum(np.abs(v[:, 0]), np.abs(v[:, 1] - KY)) - rk).min())); L[o.name] = (T.to_translation(), T.to_quaternion())
    print('Physik-Vorschau Bruch der Schauseite:', len(L), 'feste Teile, Luft um das Kassenhäuschen', round(m, 3), 'm, größte Anhebung', round(hub, 3), 'm', {k: sum(o['fa'] == k for o in FASS) for k in ('fest', 'rand', 'los', 'scherbe')}, flush=True); return L
def kippen(add):
    te = endwinkel(); A, auf = verlauf(te); f0 = round(T_LOS * FPS) + 1; r = random.Random(3); L = lage_fest(te)
    for o in FASS:
        rb = o.rigid_body; c = Vector(o['heim']); d = c - Vector((0, YP, ZS)); o.rotation_mode = 'QUATERNION'; art = o['fa']; frei = auf if art in ('los', 'scherbe') else auf + 2 if art == 'rand' else None
        for i, th in enumerate(A):
            if frei and i > frei: break
            P, q = pose(min(th, te)); p = P + q @ d
            if art == 'fest' and i > auf: a, b = L[o.name]; P1, q1 = pose(te); k = min(1., (i - auf) / 7) ** 1.5; p = p + (a - (P1 + q1 @ d)) * k; q = q.slerp(b, k)
            if art == 'rand' and i > auf:       # eigener Schwung: nach außen und etwas hoch, die Stücke der Giebelschräge kippen um ihre Längsachse
                if i == auf + 1:
                    klein, rand = o['g'] == 'bank', o['kg'] == 110; a = Vector((c.x / 4.75, -(c.z - 4.4) / 4.6, 0)); a = a.normalized() if a.length > .01 else Vector((0, -1, 0)); v = a * (r.uniform(1.0, 4.6) if klein else r.uniform(.5, 2.2) if rand else r.uniform(.15, 1.2)) + Vector((r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(1.0, 3.4) if klein else r.uniform(.1, .9))); w = Vector([r.uniform(-1., 1.) for _ in range(3)]) * (6. if klein else .9)
                    if rand: w = Vector((1, .385 * (1 if c.x > 0 else -1), 0)).normalized() * r.choice((2.6, 2.2, 1.9, -1.9, .3)) + w * .4
                    P1, q1 = pose(te); p1 = P1 + q1 @ d
                j = i - auf; p = p1 + v * (j / FPS); q = Quaternion(w.normalized(), w.length * j / FPS) @ q1
            o.location = p; o.rotation_quaternion = q; o.keyframe_insert('location', frame=f0 + i); o.keyframe_insert('rotation_quaternion', frame=f0 + i)
        if frei: rb.kinematic = False; rb.keyframe_insert('kinematic', frame=f0 + frei)
        for fc in _kurven(o): [setattr(k, 'interpolation', 'CONSTANT' if 'kinematic' in fc.data_path else 'LINEAR') for k in fc.keyframe_points]
    for o in HAUS[0].teile:     # gegen Ende kommt der Schutt zur Ruhe
        if o['fa'] != 'fest' if o.get('fa') else True:
            for f, l, w in ((280, .03, .12), (320, .50, .65), (365, .95, .98), (420, .985, .99)): o.rigid_body.linear_damping = l; o.rigid_body.angular_damping = w; o.rigid_body.keyframe_insert('linear_damping', frame=f); o.rigid_body.keyframe_insert('angular_damping', frame=f)
            o.rigid_body.linear_damping = .03; o.rigid_body.angular_damping = .12
    return []

# ====================================================================== Umgebung
KIOSK_UMRISS = ((.0, .58), (2.12, .58), (2.20, .66), (2.56, .66), (2.64, .38), (2.80, .22), (3.18, .08))   # Höhe, halbe Breite
def kassenhaeuschen(x, y):
    """Kassenhäuschen mit Kupferhaube, Schaufenstern und Schild; bleibt unversehrt"""
    n = Netz('kasse'); g, go, ku, st = GRUEN(), GOLD(), kupfer(), STEIN(); n.X = lage((x, y, 0)); A8 = lambda b, f=.20: [(-b + f, -b), (b - f, -b), (b, -b + f), (b, b - f), (b - f, b), (-b + f, b), (-b, b - f), (-b, -b + f)]; P = lambda b, z0, z1, m, f=.20: n.prisma([(u, v) for u, v in A8(b, f)], z0, z1, m, 'z'); P(.60, 0, .14, st); P(.55, .14, .95, g); P(.58, .95, 1.01, go); P(.57, 1.93, 2.12, g); P(.61, 2.12, 2.17, go); P(.66, 2.17, 2.25, g, .22)
    for i in range(8):   # Eckpfosten, Füllungen, Scheiben
        a, b = A8(.545)[i], A8(.545)[(i + 1) % 8]; n.zyl((*a, .95), (*a, 1.95), .032, go, 10); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); w = math.atan2(b[1] - a[1], b[0] - a[0]); l = math.hypot(b[0] - a[0], b[1] - a[1]); n.box((l * .72, .03, .52), (m[0] * 1.012, m[1] * 1.012, .55), farbe('#2f5c4a', .35, 0, .4), .012, (0, 0, w)); n.box((l * .52, .03, .34), (m[0] * 1.035, m[1] * 1.035, .55), g, .012, (0, 0, w)); n.box((l - .06, .012, .92), (m[0], m[1], 1.47), glas(), 0, (0, 0, w)); n.box((l - .05, .035, .035), (m[0], m[1], 1.76), go, 0, (0, 0, w))
    P(.44, 1.905, 1.925, licht('#ffd99a', 9.)); n.box((.7, .5, .04), (0, .05, 1.0), holz('#9a6a38', '#6a4420', 0)); [n.box((.10, .10, .07), (-.25 + i * .14, -.18, 1.055), farbe(c, .6), .01) for i, c in enumerate(('#e8b54a', '#7fb0c4', '#d98a6a', '#93b26a'))]; n.box((.60, .12, .035), (0, -.60, 1.03), st, .01); n.box((.24, .012, .18), (0, -.562, 1.17), farbe('#f6eed8', .7))
    pr = ((2.25, .645), (2.31, .61), (2.38, .55), (2.50, .47), (2.64, .40), (2.76, .27), (2.84, .13), (2.88, .06)); R = [[(u, v, z) for u, v in A8(b, b * .34)] for z, b in pr]; n.add([p for q in R for p in q], [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(len(R) - 1) for i in range(8)], ku); [n.zug([(q[i][0], q[i][1], q[i][2] + .008) for q in R], .014, ku, 6) for i in range(8)]; n.dreh([(0, 2.86), (.05, 2.88), (.03, 2.93), (.085, 3.01), (.085, 3.05), (.03, 3.12), (0, 3.18)], (0, 0, 0), go, 18)
    fest(n); bm = bildmat('kasse', schriftbild('KASSE', 1.16, .32, '#24483a', '#f6e3ae', gr=.78, rand='#c79c3f'), .4, .2, .25)
    for f, u, q in ((Flaeche('x', y - .635, -1), x, 0), (Flaeche('y', x - .635, -1), y, 1)): n = Netz('kasseschild'); f.kiste(n, u - .56, u + .56, -.03, .0, 2.24, 2.55, go, .006); fest(n); fest(f.feld(u - .545, u + .545, 2.255, 2.535, .003, bm))
def litfass(x, y):
    n = Netz('litfass'); n.X = lage((x, y, 0)); g = farbe('#d9d2c0', .7); gr = GRUEN(); n.dreh([(0, 0), (.72, 0), (.72, .12), (.66, .20), (.62, .30), (.60, .32), (.60, 2.72), (.64, 2.76), (.74, 2.84), (.74, 2.92), (.62, 3.0), (.48, 3.22), (.22, 3.40), (.08, 3.46), (.06, 3.60), (0, 3.62)], (0, 0, 0), g, 40); n.dreh([(.745, 2.83), (.752, 2.88), (.745, 2.93)], (0, 0, 0), GOLD(), 40); n.dreh([(.60, .325), (.612, .33), (.612, .40), (.60, .41)], (0, 0, 0), gr, 40); fest(n)
    r = random.Random(4); k = 10; reihen = ((.48, 1.52), (1.60, 2.64)); W = TAU / 5
    for j, (z0, z1) in enumerate(reihen):
        for i in range(5):
            a0 = -math.pi / 2 - .30 + i * W + (.62 if j else 0); V, F_, UV = [], [], []
            for c in range(k + 1): a = a0 + (W - .10) * c / k; R = .606 + .001 * j; V += [(x + R * math.cos(a), y + R * math.sin(a), z0), (x + R * math.cos(a), y + R * math.sin(a), z1)]; UV += [(c / k, 0), (c / k, 1)]
            F_ = [(2 * c, 2 * c + 2, 2 * c + 3, 2 * c + 1) for c in range(k)]; me = bpy.data.meshes.new('plakat'); me.from_pydata(V, [], F_); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[l.index], 'uv', UV[l.vertex_index]) for l in me.loops]; q = ((3, 0, 2, 1, 4), (1, 0, 4, 5, 2))[j][i]; me.materials.append(bildmat(f'plakat{q}', plakat(q), .5, .1, .12)); me.update(); fest(me)
def kuebel(x, y, s=1.):
    """Kugelbuchs im Kübel"""
    n = Netz('kuebel'); n.dreh([(0, 0), (.24 * s, 0), (.27 * s, .06), (.33 * s, .46 * s), (.36 * s, .50 * s), (.30 * s, .50 * s), (0, .47 * s)], (x, y, 0), beton('#c9bda6', False), 24); fest(n); r = np.random.default_rng(int(abs(x * 100))); k = 2600; a = r.normal(size=(k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; P = a * (.42 * s) * (1 + .06 * r.normal(size=(k, 1))) + (x, y, .86 * s); m = bpy.data.materials.get('heckenlaub') or laubmat('heckenlaub', '#3f5c26', '#6d8a3c', .30); u = np.cross(a, r.normal(size=(k, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(a, u) + a * .5; g = .035 + .03 * r.random((k, 1))
    me = bpy.data.meshes.new('buchs'); me.from_pydata(np.stack([P + u * g, P + v * g, P - u * g, P - v * g], 1).reshape(-1, 3).tolist(), [], np.arange(k * 4).reshape(-1, 4).tolist()); me.materials.append(m); me.update(); link(bpy.data.objects.new('buchs', me)); n = Netz('kern'); n.dreh([(0, -.38 * s), (.27 * s, -.27 * s), (.38 * s, 0), (.27 * s, .27 * s), (0, .38 * s)], (x, y, .86 * s), farbe('#2f4022', .95), 16); fest(n)
def umfeld():
    for o in FASS:   # aus der Schauseite bröckelt Mörtel; Staub quillt nur am Rand hervor, damit das Kassenhäuschen im Fenster zu sehen bleibt
        if o['g'] == 'fassade' and o['kg'] > 150: o['g'] = 'wand'
        if abs(o['heim'][0]) < 3.6 and o['heim'][2] < 8.2: o['kg'] = min(o['kg'], 20.)
    pf = platten('#cdbf9f', '#8f8267', .24, .24, .5, .85, .012, .22); platte(platten('#c7bfae', '#90897b', .4, .4, .5, .85), ((-XW - 1.1, XW + 5.0, -.5, YE + 1.0),), 1, autos=((-9.7, -7.6, 0, 1), (8.0, -7.6, 2, 1)), leute=((-6.6, -4.9, 'geht1', 1.5), (.55, -6.6 + .95, 'steht', -.15 + math.pi), (1.15, -5.1, 'handy', 2.0), (3.6, -3.4, 'geht2', -2.2), (6.9, -4.6, 'geht1', -1.6), (-3.2, -3.6, 'steht2', 2.7), (-2.6, -3.3, 'schaut', 2.9), (12.5, -13.9, 'geht2', -1.5), (-13.2, -14.1, 'geht1', 1.6)),
        baeume=((-17.5, -3.2, 0, 1.), (17.5, -3.4, 1, 1.05), (-13.8, 5., 1, 1.), (14.6, 8., 0, .95), (-15., 16., 2, 1.), (16., 18., 2, 1.05), (-8.5, 18.5, 0, .9), (6., 20.5, 1, 1.1), (-24., -17.3, 1, .9), (-14.2, -17.5, 1, .72), (12.5, -17.4, 0, .72), (27., -17., 1, .9), (0., 33., 0, 1.1), (-12., 38., 2, 1.1), (13., 36., 1, 1.2), (24., 30., 0, 1.)), radstaender=(10.0, -1.9))
    for o in list(bpy.data.objects):
        if o.name.startswith('laterne') and abs(o.location.x - .2) < .1: o.location.x = 7.5     # die Laterne gegenüber stünde sonst mitten vor dem Theater
    # Vorplatz aus kleinem Pflaster mit dunklem Fries
    n = Netz('vorplatz'); dk = platten('#8d8574', '#5f584a', .16, .16, .5, .85, .01, .2); n.box((17.0, 4.0, .02), (0, -3.72, -.006), pf); [n.box((17.24, .24, .022), (0, y, -.006), dk) for y in (-1.74, -5.72)]; [n.box((.24, 4.0, .022), (x, -3.72, -.006), dk) for x in (-8.5, 8.5, -5.6, 5.6)]; n.dreh([(.92, .005), (1.10, .005)], (0, KY, 0), dk, 48); fest(n)
    kassenhaeuschen(0, KY); litfass(-8.0, -4.4); [kuebel(x, y, s) for x, y, s in ((-5.85, -.55, 1.), (5.85, -.55, 1.), (8.75, -.6, 1.), (-8.75, -.6, 1.))]; [hecke(min(a, b), max(a, b), .12, .82, .52, 3) for a, b in ((5.6, 8.35), (-5.6, -8.35))]; fest(bank_netz(), (7.1, -1.35, 0)); fest(bank_netz(), (-7.3, -1.35, 0)); fest(eimer_netz(), (5.95, -1.45, 0))
    n = Netz('aufsteller'); n.X = lage((5.95, -3.05, 0), (0, 0, -.25)); br = holz('#7a4c2a', '#54311b', 2); [n.box((.70, .04, 1.12), (0, q * .19, .58), br, .01, (q * .28, 0, 0)) for q in (-1, 1)]; fest(n); me = Flaeche('x', 0, -1).feld(-.30, .30, -.44, .44, .0, bildmat('plakat4', plakat(4), .5, .1, .12)); o = fest(me); o.matrix_world = lage((5.95, -3.05, 0), (0, 0, -.25)) @ lage((0, -.213, .586), (-.28, 0, 0))

# ====================================================================== Einsturz
def start(o, c):
    """Schauseite: eigene Bewegung (None). Dann Leuchter, Saaldach von der Mitte aus, Ränge, Flügel, zuletzt der Bühnenturm"""
    g = o['g']; ax = abs(c.x); turm = c.y > YT - .30 and not (g == 'decke' and c.z > 7.) and not (ax > XF and c.y < YW1 + .3 and c.z < 8.)
    if o.get('fa') or c.z < ZS + .05 or g == 'kandelaber' or (g == 'decke' and c.z < 1.6): return None
    if g == 'kugel': return T_SAAL - .60
    # Dachtafeln und Sparren eines Daches lösen sich gemeinsam: Liegt eine Tafel noch fest, während die Nachbarin schon darunterrutscht, schnellt sie sonst beim Loslassen hoch
    if turm: return T_SAAL + 1.05 if c.z > 11.9 else T_SAAL + .75 + .10 * (c.x + XF) / XF + .02 * (YE - c.y) + .012 * c.z
    if ax < XF + .5 and c.z > 7.3 and g in ('ziegel', 'sparren', 'first', 'rinne'): return T_SAAL + .12
    if ax > XF + .003 and c.z > 6.05: return T_SAAL + (.62 if c.x > 0 else .46)
    if ax > XF + .003: return T_SAAL + .40 + .08 * (ax - XF) + .02 * c.y + (.20 if c.x > 0 else 0)
    if c.z > 7.0 and ax < XF - .1: return T_SAAL + .05 * abs(c.y - 3.8) + .04 * ax
    if g == 'moebel': return T_SAAL - .1
    if ax < XF - .4: return T_SAAL + .18 + .05 * c.y + (.12 if c.x < 0 else 0)
    return T_SAAL + .30 + .05 * c.y
def _bank(x, y): return (((x - .92, y - .28, 0), (x + .92, y + .16, .47)), ((x - .92, y + .18, 0), (x + .92, y + .32, .90)))
KISTEN = (((-11.9, -8.6, 0), (-7.4, -6.7, 1.35)), ((5.8, -8.6, 0), (10.1, -6.7, 1.4)), ((-13.6, -5.5, 0), (-13.4, -5.3, 5)), ((13.4, -5.5, 0), (13.6, -5.3, 5)), ((-.64, KY - .64, 0), (.64, KY + .64, 2.25)), ((-8.55, -4.95, 0), (-7.45, -3.85, 3.3)),
    *_bank(7.1, -1.35), *_bank(-7.3, -1.35), *_bank(-11.2, -1.1), ((5.72, -1.68, 0), (6.18, -1.12, .95)), ((-10.13, -1.33, 0), (-9.67, -.8, .95)), ((5.6, -3.3, 0), (6.3, -2.8, 1.12)), ((9.85, -2.75, 0), (12.9, -1.1, .95)),      # Bänke, Eimer, Plakatständer, Fahrräder
    *(((x - .35, -.9 if abs(x) < 6 else -.95, 0), (x + .35, -.2 if abs(x) < 6 else -.25, 1.2)) for x in (-5.85, 5.85, 8.75, -8.75)), *((((a, .16, 0), (b, .78, .48))) for a, b in ((5.6, 8.35), (-8.35, -5.6))))      # Buchskugeln, Hecken
PHYSIK = dict(bilder=450, kleber=.55, halt=1.0, schwach=1.2, hilfe=kippen, kisten=KISTEN)
LICHT_AUS, LICHT_REST = T_SAAL + .5, .25
KAMERA = dict(ziel=(-.15, 3.2, 5.5), azimut=-21, hoehe=21, weite=21.6)
STAUB = dict(anzahl=310, gr=1.15, kraft=.25)
KRUEMEL = dict(n=12000)
