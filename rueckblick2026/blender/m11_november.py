"""November: das Kapitol in Washington in der blauen Stunde, davor ein Wasserbecken auf nassem Vorplatz, kahle Bäume und warme Laternen.
Fenster, Säulenhallen und Kuppel leuchten von innen rot; ab t = 0,6 bis 2,4 läuft der Wechsel zu Blau vom rechten Flügel über die Kuppel zum linken Flügel, Fenstergruppe für Fenstergruppe.
Maßstab: 1 m = 1/142 Fachbreite, Seitenflügel gegenüber dem Vorbild verkürzt, Laterne ohne Figur, keine Flaggen, keine Personen."""
from rb import *
from netzbau import *                                # auch die Shader-Helfer mit Unterstrich
from stoffe import _stein, rech, xyz
S = 1 / 142.; YD, BZ = .805, .012                    # Maßstab, Kuppelachse, Höhe des Vorplatzsockels
KG = 1.17                                            # Kuppel leicht überhöht
ROT, BLAU = '#f01208', '#0f3dff'
WEIT = 4.5                                           # so viel heller strahlen die Fenster in die Umgebung, als sie selbst erscheinen (sonst laufen sie in Rosa und Hellblau aus)
XW = 60.                                             # halbe Gebäudebreite in m

# ---------- Stoffe ----------
def o_vek(nt, sc=(1, 1, 1), rot=(0, 0, 0), loc=(0, 0, 0)): return _map(nt, sc, loc, 'Object', rot)
def stein(name, c, rough=.62, quader=False):
    """heller Marmor und gestrichenes Eisen: Wolken, Regenspuren, feine Quaderfugen"""
    def f(nt, b):
        L = nt.links; o = o_vek(nt); k = _misch(nt, _rau(nt, o, 14, 5, .32, .70), c, tuple(x * .82 for x in srgb(c)[:3]) + (1,)); k = _mal(nt, k, _rau(nt, o_vek(nt, (150, 150, 9)), 1., 4, .38, .76, 1.03, .78)); h = None
        if quader:
            s = xyz(nt, o); co = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'ADD', s[0], s[1]), co.inputs[0]); L.new(s[2], co.inputs[1]); q = _stein(nt, co.outputs[0], .5, Scale=1., Brick_Width=2.2 * S, Row_Height=.9 * S, Mortar_Size=.05 * S, Mortar_Smooth=.2, Color1='#ffffff', Color2='#dddddd', Mortar='#7a7a7a')
            v = nt.nodes.new('ShaderNodeMix'); v.data_type = 'RGBA'; v.blend_type = 'MULTIPLY'; v.inputs[0].default_value = 1.; L.new(k, v.inputs[6]); L.new(q.outputs['Color'], v.inputs[7]); k = v.outputs[2]
        L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .35
    return G_(name, f)
def nass(name, c, fuge, g=(.030, .020), pf=(.42, .60), rough=.42):
    """nasses Pflaster: Platten mit Fugen, dazwischen flache Pfützen, in denen sich das Gebäude spiegelt"""
    def f(nt, b):
        L = nt.links; o = o_vek(nt); q = _stein(nt, o, .5, Scale=1., Brick_Width=g[0], Row_Height=g[1], Mortar_Size=.0006, Mortar_Smooth=.2, Color1=c, Color2=tuple(x * .72 for x in srgb(c)[:3]) + (1,), Mortar=fuge); p = _rau(nt, o_vek(nt, (1., 2.2, 1.)), 5.5, 5, *pf); k = _mal(nt, q.outputs['Color'], _rau(nt, o, 9, 5, .3, .7, .78, 1.1))
        L.new(_mal(nt, k, rech(nt, 'MULTIPLY_ADD', p, -.55, 1.)), b.inputs['Base Color']); L.new(rech(nt, 'MULTIPLY_ADD', p, .035 - rough, rough), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .6
        b_ = nt.nodes.new('ShaderNodeBump'); b_.inputs['Distance'].default_value = .0008; L.new(rech(nt, 'MULTIPLY_ADD', p, -.5, .5), b_.inputs['Strength']); L.new(rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), b_.inputs['Height']); L.new(b_.outputs[0], b.inputs['Normal'])
    return G_(name, f)
def fensterlicht(m, name, st, w):
    """Fensterlicht: Punktattribut 'ph' = Zeitpunkt des Farbwechsels in s; ein einziger Wert (Uhr) steuert alle Gruppen. In der Mitte des Wechsels sinkt das Licht kurz ab, damit Rot nicht über Lila nach Blau läuft."""
    k = bpy.data.materials.new(name); nt, b = nodes(k); N, L = nt.nodes, nt.links; b.inputs['Base Color'].default_value = (.01, .01, .012, 1); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'ph'; u = N.new('ShaderNodeMath'); u.operation = 'SUBTRACT'; u.inputs[0].default_value = -1.; L.new(a.outputs['Fac'], u.inputs[1]); q = _bereich(nt, u.outputs[0], 0., .34)
    c = N.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.inputs[6].default_value = srgb(ROT); c.inputs[7].default_value = srgb(BLAU); L.new(_bereich(nt, q, .40, .60), c.inputs[0]); dip = rech(nt, 'MULTIPLY_ADD', rech(nt, 'MULTIPLY', q, rech(nt, 'SUBTRACT', 1., q)), -3.5, 1.)
    dip = rech(nt, 'MULTIPLY', dip, rech(nt, 'MULTIPLY_ADD', q, w - 1., 1.)); g = N.new('ShaderNodeAttribute'); g.attribute_name = 'gl'; lp = N.new('ShaderNodeLightPath'); weit = rech(nt, 'MULTIPLY_ADD', lp.outputs['Is Camera Ray'], 1. - WEIT, WEIT); L.new(_mal(nt, c.outputs[2], rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', dip, weit), g.outputs['Fac'])), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = st; m.glut(k); m.vals.append((u.inputs[0], 'default_value')); return k, u.inputs[0]
def himmel_mat(m):
    """blaue Stunde: tiefes Blau oben, letzter kalt-rosa Schein am Horizont, langsam ziehende Wolkenbänder"""
    k = bpy.data.materials.new('m11_himmel'); nt, b = nodes(k); N, L = nt.nodes, nt.links; o = o_vek(nt); z = xyz(nt, o)[2]; r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'; e = r.color_ramp.elements; F = [(0., '#8c7f94'), (.16, '#76809f'), (.34, '#43628f'), (.62, '#1f3c69'), (1., '#0c1c3c')]
    while len(e) < len(F): e.new(.5)
    for i, (p, f) in enumerate(F): e[i].position = p; e[i].color = srgb(f)
    L.new(rech(nt, 'DIVIDE', z, H), r.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .56; n.inputs['Distortion'].default_value = .5; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.1, 2.1, 7.5); L.new(o, mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector'])
    d = _bereich(nt, n.outputs[0], .46, .72, 0., .62); d = rech(nt, 'MULTIPLY', d, _bereich(nt, z, .30, .62)); hell = _misch(nt, _bereich(nt, z, .55, 1.15), '#8390ad', '#2c4166'); L.new(_misch(nt, d, r.outputs[0], hell), b.inputs['Emission Color']); b.inputs['Base Color'].default_value = (0., 0., 0., 1)
    b.inputs['Emission Strength'].default_value = .50; b.inputs['Roughness'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = 0.; m.vals += [(n.inputs['W'], 'default_value'), (mp.inputs['Location'], 'default_value')]; return k, n.inputs['W'], mp.inputs['Location']

# ---------- Leuchtflächen mit Phase ----------
class Glut(Netz):
    """Netz, das sich zu jedem Körper Zeitpunkt und Helligkeit merkt"""
    def __init__(s, name): super().__init__(name); s.P = []
    def ph(s, t, g=1.): s.P += [(t, g)] * (s.n - len(s.P)); return s
    def fertig(s, *a, **k):
        o = super().fertig(*a, **k); A = np.array(s.P, np.float32)
        for i, n in enumerate(('ph', 'gl')): q = o.data.attributes.new(n, 'FLOAT', 'POINT'); q.data.foreach_set('value', A[:, i].copy())
        return o
def zeit(x, z=0.): return .60 + 1.46 * min(1., max(0., (XW - x) / (2 * XW)))               # rechts zuerst; mit 0,34 s Übergang fertig bei 2,4

# ---------- Bauteile, Maße in m ----------
def wand_loch(N, x0, x1, z0, z1, L, y0, y1, m):
    X = sorted({x0, x1, *[v for a in L for v in a[:2]]}); Z = sorted({z0, z1, *[v for a in L for v in a[2:]]})
    for i in range(len(X) - 1):
        for j in range(len(Z) - 1):
            cx, cz = (X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2
            if not any(a < cx < b and c < cz < d for a, b, c, d in L): N.flach([(X[i], y0, Z[j]), (X[i + 1], y0, Z[j]), (X[i + 1], y0, Z[j + 1]), (X[i], y0, Z[j + 1])], m)
    for a, b, c, d in L:
        for p, q in (((a, c), (a, d)), ((b, d), (b, c)), ((a, d), (b, d)), ((b, c), (a, c))): N.flach([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], m)
def saeule(N, x, y, z, h, r, m, n=12, platte=True):
    """korinthisch vereinfacht: Basis mit zwei Wülsten, Schaft mit Schwellung, Blattkapitell als Kelch, Abakus"""
    N.dreh([(1.38 * r, 0), (1.38 * r, .26 * r), (1.24 * r, .42 * r), (1.12 * r, .50 * r), (1.22 * r, .66 * r), (1.02 * r, .86 * r), (r, h * .30), (.86 * r, h - 2.4 * r), (.98 * r, h - 2.32 * r), (.88 * r, h - 2.2 * r), (1.08 * r, h - 1.5 * r), (1.02 * r, h - 1.35 * r), (1.45 * r, h - .42 * r)], (x, y, z), m, n)
    if platte: N.box((2.9 * r, 2.9 * r, .42 * r), (x, y, z + h - .21 * r), m); N.box((2.85 * r, 2.85 * r, .24 * r), (x, y, z + .02), m)
def balustrade(N, P, z, m, h=1.25, t=.9):
    """Brüstung entlang einer Punktfolge: Sockel, Handlauf, Docken, Pfosten"""
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); c = ((x0 + x1) / 2, (y0 + y1) / 2); N.box((L, .55, .22), (*c, z + .11), m, rot=(0, 0, a)); N.box((L, .60, .22), (*c, z + h - .11), m, rot=(0, 0, a)); k = max(2, round(L / t))
        for i in range(k): u = (i + .5) / k; q = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); N.zyl((*q, z + .2), (*q, z + h - .2), .17, m, 5, .12, False)
        for u in (0, 1): N.box((.8, .8, h + .12), (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z + h / 2 + .06), m, rot=(0, 0, a))
def gebaelk(N, x0, x1, y0, y1, z, m, zahn=True, aus=1.):
    """Architrav, Fries, Zahnschnitt, Kranzgesims um einen Block"""
    cx, cy, w, t = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    for dz, h, a in ((0, .75, .30), (.75, .28, .48), (1.03, .85, .26), (1.88, .22, .42)): N.box((w + 2 * a * aus, t + 2 * a * aus, h), (cx, cy, z + dz + h / 2), m)
    for dz, h, a in ((2.42, .20, .95), (2.62, .42, 1.20), (3.04, .18, 1.36)): N.box((w + 2 * a * aus, t + 2 * a * aus, h), (cx, cy, z + dz + h / 2), m, .05)
    N.box((w + 1.0 * aus, t + 1.0 * aus, .34), (cx, cy, z + 2.26), m)
    if zahn:
        k = round(w / 1.05); [N.box((.52, .40, .30), (x0 + (i + .5) * w / k, y0 - .62 * aus, z + 2.26), m) for i in range(k)]
def fenster(N, G, x, y, z, w, h, ph, m, tiefe=.9, giebel=0, gl=1., teil=(2, 3)):
    """Glas in der Laibung (Loch macht wand_loch), Sprossen, Gewände, Verdachung"""
    G.flach([(x - w / 2, y + tiefe, z), (x + w / 2, y + tiefe, z), (x + w / 2, y + tiefe, z + h), (x - w / 2, y + tiefe, z + h)], G.mat); G.ph(ph, gl); s = N.sprosse
    for i in range(1, teil[0]): N.box((.13, .10, h), (x - w / 2 + w * i / teil[0], y + tiefe - .12, z + h / 2), s)
    for i in range(1, teil[1]): N.box((w, .10, .13), (x, y + tiefe - .12, z + h * i / teil[1]), s)
    for q in (-1, 1): N.box((.34, .24, h + .5), (x + q * (w / 2 + .17), y - .06, z + h / 2 + .1), m)
    N.box((w + .68, .24, .34), (x, y - .06, z + h + .17), m); N.box((w + 1.1, .55, .26), (x, y - .14, z - .13), m)
    if giebel:
        N.box((w + 1.5, .75, .24), (x, y - .22, z + h + .72), m); [N.box((.28, .5, .6), (x + q * (w / 2 + .42), y - .16, z + h + .35), m) for q in (-1, 1)]
        if giebel == 2: N.prisma([(x - w / 2 - .75, z + h + .84), (x + w / 2 + .75, z + h + .84), (x, z + h + 1.62)], y - .58, y + .02, m)
        else: N.prisma([(x + (w / 2 + .75) * math.cos(q), z + h + .84 + .62 * math.sin(q)) for q in np.linspace(0, math.pi, 9)], y - .58, y + .02, m)
def front(N, G, x0, x1, y, n, ms, mq, gl=1., pil=True, t0=None):
    """Fassadenstück mit n Achsen: Rustikasockel, Hauptgeschoss mit Pilastern, Obergeschoss"""
    b = (x1 - x0) / n; A = [x0 + (i + .5) * b for i in range(n)]
    wand_loch(N, x0, x1, 0, 6., [(x - .75, x + .75, 1.7, 4.3) for x in A], y, y + .9, mq); wand_loch(N, x0, x1, 6., 19., [q for x in A for q in ((x - .92, x + .92, 7.7, 12.1), (x - .85, x + .85, 14.9, 17.3))], y + .15, y + 1.05, ms)
    N.box((x1 - x0, .5, .5), ((x0 + x1) / 2, y - .02, 6.05), ms, .06); N.box((x1 - x0 + .3, .5, .7), ((x0 + x1) / 2, y - .05, .35), mq)
    for i, x in enumerate(A):
        p = t0 if t0 is not None else zeit(x); fenster(N, G, x, y, 1.7, 1.5, 2.6, p, mq, gl=.75 * gl, teil=(2, 2)); fenster(N, G, x, y + .15, 7.7, 1.84, 4.4, p, ms, giebel=1 + i % 2, gl=gl); fenster(N, G, x, y + .15, 14.9, 1.70, 2.4, p, ms, gl=.9 * gl, teil=(2, 2))
    if pil:
        for i in range(n + 1): x = x0 + i * b; x += .62 if i == 0 else -.62 if i == n else 0.; N.box((1.05, .45, 12.7), (x, y + .02, 12.55), ms); N.box((1.35, .62, .5), (x, y - .02, 6.55), ms); N.box((1.30, .62, 1.0), (x, y - .02, 18.35), ms); N.box((1.55, .75, .22), (x, y - .04, 18.9), ms)
def giebel(N, cx, w, y0, y1, z, h, m):
    """Dreiecksgiebel: zurückgesetztes Feld, ansteigende Gesimse, First nach hinten"""
    N.prisma([(cx - w / 2, z), (cx + w / 2, z), (cx, z + h)], y0 + .9, y1, m)
    for d, a, b in ((.0, .0, .55), (-.35, .45, .85)):
        for s in (-1, 1): N.prisma([(cx + s * (w / 2 + .6), z + a), (cx + s * (w / 2 + .6), z + b), (cx, z + h + b + .15), (cx, z + h + a + .15)][::s], y0 + d, y1, m)
def portikus(N, G, cx, w, yv, yh, n, zb, h, m, r=.62, gh=4.6, gw=None, reihe2=True):
    """Säulenhalle: Boden, n Säulen, zweite Reihe, Gebälk, Kassettendecke mit Licht, Giebel"""
    N.box((w + 1.6, yh - yv + .8, .5), (cx, (yv + yh) / 2 - .4, zb - .25), m, .05); X = np.linspace(cx - w / 2 + .9, cx + w / 2 - .9, n)
    for x in X:
        saeule(N, x, yv + .9, zb, h, r, m, 14)
        if reihe2 and (x == X[0] or x == X[-1]): saeule(N, x, (yv + yh) / 2 + .6, zb, h, r, m, 12)
    gebaelk(N, cx - w / 2, cx + w / 2, yv, yh, zb + h, m)
    if gw: giebel(N, cx, gw, yv - 1., yh + 5, zb + h + 3.2, gh, m)
    N.box((w - .4, yh - yv - .3, .2), (cx, (yv + yh) / 2, zb + h - .06), m)
    k = max(3, n - 1)                                                                                                          # versteckte Lichtleisten oben hinter dem Architrav, je Joch eine: Decke und Rückwand glühen, die Säulen stehen davor
    for i in range(k): x = cx - w / 2 + (i + .5) * w / k; G.box((w / k * .8, .5, .12), (x, yv + 2.3, zb + h - .32), G.mat); G.ph(zeit(x), .85)
def treppe(N, cx, w, y0, z1, n, m, a=.62, wange=True):
    """Freitreppe: oberste Stufe bei y0, nach vorn fallend"""
    for i in range(n): z = z1 * (n - i) / n; N.box((w, a * 1.02, z), (cx, y0 - (i + .5) * a, z / 2), m, .03 if i < 40 else 0.)
    if wange:
        L = n * a
        for s in (-1, 1):
            x = cx + s * (w / 2 + .9); N.box((1.8, L * .52, z1 + .35), (x, y0 - L * .26, (z1 + .35) / 2), m, .08); N.box((1.8, L * .52, z1 * .52 + .3), (x, y0 - L * .76, (z1 * .52 + .3) / 2), m, .08)
            N.box((2.1, L * .52 + .2, .28), (x, y0 - L * .26, z1 + .46), m, .05); N.box((2.1, L * .52 + .2, .28), (x, y0 - L * .76, z1 * .52 + .42), m, .05)

def kuppel(N, G, ms):
    """Kuppel auf dem Dach (z = 0): Unterbau, Säulentambour mit 36 Säulen, Balustrade, Attika mit Bogenfenstern, gerippte Schale, Laterne"""
    X0 = N.X.copy(); K = X0 @ Matrix.Translation((0, 0, 24.2)) @ Matrix.Scale(KG, 4); N.X = K; G.X = K; n36 = lambda i, o=0.: TAU * (i + o) / 36 - math.pi / 2
    N.box((41, 38, 3.2), (0, 0, .9), ms, .1); N.dreh([(21.6, 1.), (21.6, 3.4), (22.1, 3.6), (22.1, 4.2), (20.6, 4.5), (20.6, 6.2), (20.9, 6.4), (20.9, 7.), (0, 7.)], (0, 0, 0), ms, 108, glatt=False)
    vis = lambda a: math.sin(a) < .45                                                                                          # nur was man von vorn sehen kann
    # Innentrommel hinter den Säulen, Fenster, Lichtring
    N.dreh([(15.1, 7.), (15.1, 17.6)], (0, 0, 0), ms, 144); N.dreh([(15.1, 16.6), (19.6, 16.6)], (0, 0, 0), ms, 108, glatt=False)
    for i in range(36):
        a = n36(i, .5)
        if not vis(a): continue
        ca, sa = math.cos(a), math.sin(a); u = np.array((-sa, ca, 0)); e = np.array((ca, sa, 0)); ph = zeit(15 * ca * KG); p = lambda x, z, r: tuple(e * r + u * x + np.array((0, 0, z)))
        def bogen(w, z0, z1, r): return [p(-w, z0, r), p(w, z0, r), *[p(w * math.cos(q), z1 + w * math.sin(q), r) for q in np.linspace(0, math.pi, 9)]]
        G.flach(bogen(.98, 8.3, 14.2, 15.16), G.mat); G.ph(ph, 1.25); N.zug(bogen(1.12, 8.2, 14.2, 15.2), .20, ms, 4, True); N.zug([p(0, 8.3, 15.22), p(0, 15.1, 15.22)], .07, N.sprosse, 4); [N.zug([p(-.98, z, 15.22), p(.98, z, 15.22)], .06, N.sprosse, 4) for z in (10.2, 12.2, 14.2)]
        G.add([p(-1.2, 7.12, 16.2), p(1.2, 7.12, 16.2), p(1.2, 7.12, 16.75), p(-1.2, 7.12, 16.75)], [(0, 1, 2, 3)], G.mat); G.ph(ph, 1.6)                       # Fluter am Fuß der Trommel
        # Attika: Bogenfenster, Pilaster
        r = 14.75; G.flach(bogen(.85, 22.6, 25.6, r + .08), G.mat); G.ph(ph + .05, 1.15); N.zug(bogen(1.0, 22.5, 25.6, r + .12), .20, ms, 4, True); N.zug([p(0, 22.6, r + .16), p(0, 26.4, r + .16)], .06, N.sprosse, 4)
        G.add([p(-1.15, 20.62, 17.0), p(1.15, 20.62, 17.0), p(1.15, 20.62, 17.6), p(-1.15, 20.62, 17.6)], [(0, 1, 2, 3)], G.mat); G.ph(ph + .05, 1.5)                 # Fluter hinter der Balustrade: streifen Attika und Schale
    for i in range(36):
        a = n36(i)
        if vis(a): saeule(N, 18.2 * math.cos(a), 18.2 * math.sin(a), 7., 9.4, .60, ms, 12, False)
        if vis(a): q = 14.95; N.box((.95, .5, 7.6), (q * math.cos(a), q * math.sin(a), 24.4), ms, rot=(0, 0, a + math.pi / 2)); N.box((1.25, .8, .5), (15.05 * math.cos(a), 15.05 * math.sin(a), 28.3), ms, rot=(0, 0, a + math.pi / 2)); N.box((1.1, 1.1, .3), (18.2 * math.cos(a), 18.2 * math.sin(a), 16.35), ms, rot=(0, 0, a))
    N.dreh([(17.3, 16.4), (19.05, 16.4), (19.05, 17.3), (19.25, 17.35), (19.25, 18.4), (19.7, 18.6), (20.5, 19.), (20.6, 19.5), (20.2, 19.7), (17.2, 20.2)], (0, 0, 0), ms, 108, glatt=False); N.dreh([(17.2, 20.2), (17.2, 20.6), (14.75, 20.6), (14.75, 28.6)], (0, 0, 0), ms, 144, glatt=False)
    for i in range(108):
        a = TAU * i / 108
        if not vis(a): continue
        N.box((.42, .5, .34), (19.65 * math.cos(a), 19.65 * math.sin(a), 18.72), ms, rot=(0, 0, a)); N.zyl((19.6 * math.cos(a), 19.6 * math.sin(a), 19.7), (19.6 * math.cos(a), 19.6 * math.sin(a), 21.1), .2, ms, 5, .14, False)
        if i % 3 == 0: N.box((.7, .8, 1.75), (19.6 * math.cos(a), 19.6 * math.sin(a), 20.5), ms, rot=(0, 0, a))
        N.box((.55, .36, .55), (15.4 * math.cos(a), 15.4 * math.sin(a), 29.1), ms, rot=(0, 0, a))
    N.dreh([(19.3, 21.1), (19.95, 21.1), (19.95, 21.4), (19.3, 21.4), (19.3, 21.1)], (0, 0, 0), ms, 108, glatt=False)
    N.dreh([(14.75, 28.4), (15.2, 28.6), (15.2, 28.85), (15.6, 29.4), (16.3, 29.6), (16.4, 30.1), (15.6, 30.3), (15.6, 30.9), (14.9, 31.1)], (0, 0, 0), ms, 144, glatt=False)
    # Schale mit 36 Rippen und Kassettenbändern
    seg, k = 36 * 6, 34; zz = lambda v: 31.1 + 18.2 * math.sin(v * math.pi / 2) ** 1.0; rr_ = lambda v: 4.35 + 10.35 * math.cos(v * math.pi / 2) ** .92; V, F = [], []
    for j in range(k + 1):
        v = j / k * .985; r0, z0 = rr_(v), zz(v); q = (j % 7) in (0,)
        for i in range(seg): a = TAU * (i - 1) / seg - math.pi / 2; rp = (i % 6) in (0, 1, 2); d = .42 * (1 - .45 * v) if rp else (.17 if q else 0.); V.append(((r0 + d) * math.cos(a), (r0 + d) * math.sin(a), z0 + d * .5 * v))
    F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(k) for i in range(seg)]; N.add(V, F, ms, False)
    for i in range(36):                                                                                                        # ovale Fenster zwischen den Rippen
        a = n36(i, .5)
        if not vis(a): continue
        for v, s_ in ((.105, 1.), (.31, .8)):
            r0, z0 = rr_(v) + .06, zz(v); r1, z1 = rr_(v + .02) + .06, zz(v + .02); e, u = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); up = e * (r1 - r0) + np.array((0, 0, z1 - z0)); up /= np.linalg.norm(up); c = e * (r0 + .05) + np.array((0, 0, z0)); O = [tuple(c + u * .42 * s_ * math.cos(q) + up * .62 * s_ * math.sin(q)) for q in np.linspace(0, TAU, 14, endpoint=False)]; G.flach(O, G.mat); G.ph(zeit(15 * math.cos(a) * KG) + .10, .95); N.zug([tuple(np.array(o) + (np.array(o) - c) * .22) for o in O], .11, ms, 4, True)
    # Laterne
    N.dreh([(4.2, 49.0), (5.3, 49.2), (5.5, 49.6), (5.5, 50.1), (3.9, 50.2), (3.9, 51.), (0, 51.)], (0, 0, 0), ms, 48, glatt=False); [N.zyl((5.1 * math.cos(q), 5.1 * math.sin(q), 50.1), (5.1 * math.cos(q), 5.1 * math.sin(q), 51.1), .10, ms, 5, None, False) for q in np.arange(36) / 36 * TAU]; N.dreh([(4.95, 51.1), (5.3, 51.1), (5.3, 51.3), (4.95, 51.3), (4.95, 51.1)], (0, 0, 0), ms, 48, glatt=False)
    for i in range(12): a = TAU * (i + .5) / 12; saeule(N, 3.35 * math.cos(a), 3.35 * math.sin(a), 51., 5.6, .30, ms, 10, False)
    G.dreh([(2.35, 51.2), (2.35, 56.3)], (0, 0, 0), G.mat, 24); G.ph(zeit(0) + .16, 1.5); N.dreh([(2.2, 56.3), (3.75, 56.4), (3.75, 57.2), (4.25, 57.5), (4.25, 57.9), (3.5, 58.1), (3.4, 58.8), (3.0, 60.0), (2.2, 61.1), (1.25, 61.8), (1.0, 62.3), (1.15, 62.7), (.55, 63.2), (.42, 64.6), (.62, 64.9), (.62, 65.3), (.2, 65.8), (.10, 67.6), (0, 67.7)], (0, 0, 0), ms, 32); N.X = X0; G.X = X0

def kapitol(m, lichtmat):
    ms, mq = stein('m11_marmor', '#d9d6cc'), stein('m11_quader', '#cfcbc0', quader=True); dach = M('m11_dach', '#6f7d80', .55, noise=.1); N = Netz('m11_kapitol'); G = Glut('m11_fenster'); G.mat = lichtmat; N.sprosse = M('m11_sprosse', '#201d1c', .6); X0 = lage((0, YD, BZ), s=S); N.X = X0; G.X = X0
    yc, yl, yw = -25., -20., -25.                                                                                              # Vorderkanten: Mitte, Zwischenbau, Flügel
    B = [(-26, 26, yc, 13), (-39, -26, yl, 9), (26, 39, yl, 9), (-XW, -39, yw, 13), (39, XW, yw, 13)]
    for x0, x1, y0, y1 in B:
        for x in (x0, x1): N.flach([(x, y0, 0), (x, y1, 0), (x, y1, 19.), (x, y0, 19.)], ms)
        N.flach([(x0, y1, 0), (x1, y1, 0), (x1, y1, 19.), (x0, y1, 19.)], ms); gebaelk(N, x0, x1, y0, y1, 19., ms); N.box((x1 - x0 - 1.5, y1 - y0 - 1.5, 1.2), ((x0 + x1) / 2, (y0 + y1) / 2, 22.6), dach); balustrade(N, [(x0 + .2, y1), (x0 + .2, y0 + .2), (x1 - .2, y0 + .2), (x1 - .2, y1)], 22.2, ms, 1.5, 1.15)
    # Mitte: Eckstücke mit Fenstern, breite Säulenhalle mit Giebel, Freitreppe
    front(N, G, -26, -18, yc, 2, ms, mq); front(N, G, 18, 26, yc, 2, ms, mq)
    T = [(x - 1.0, x + 1.0, 7.4, 12.6) for x in np.linspace(-15, 15, 7)]; O = [(x - .85, x + .85, 14.6, 16.6) for x in np.linspace(-15, 15, 7)]; wand_loch(N, -18, 18, 0, 19., T + O, yc, yc + .9, ms)
    for a, b, c, d in T + O: fenster(N, G, (a + b) / 2, yc, c, b - a, d - c, zeit((a + b) / 2), ms, gl=1.1, giebel=1 if d < 14 else 0, teil=(2, 3) if d < 14 else (2, 2))
    N.box((37., 9.4, 5.5), (0, yc - 4.6, 2.75), mq, .05); portikus(N, G, 0, 36., yc - 9., yc, 12, 6., 13., ms, .66, 5.6, 25.5); treppe(N, 0, 30., yc - 9.6, 5.9, 19, ms)
    for s in (-1, 1): N.box((3.6, 9.2, 6.2), (s * 17.6, yc - 13., 3.1), mq, .08); N.box((4.0, 9.6, .35), (s * 17.6, yc - 13., 6.35), ms, .05)
    # Zwischenbauten mit flacher Kuppel
    for s in (-1, 1):
        x0, x1 = (26, 39) if s > 0 else (-39, -26); front(N, G, x0, x1, yl, 3, ms, mq); c = (s * 32.5, -5., 23.2); N.dreh([(6.1, 0), (6.1, 1.6), (6.4, 1.8), (6.4, 2.2), (5.8, 2.4), (5.6, 3.3), (4.9, 4.4), (3.6, 5.5), (1.9, 6.2), (1.5, 6.3), (1.5, 6.5)], c, ms, 40); N.dreh([(1.5, 6.5), (1.5, 7.9), (1.8, 8.0), (1.7, 8.3), (.9, 9.0), (.15, 9.3), (.1, 10.2), (0, 10.2)], c, ms, 20)
        for q in range(8): a = TAU * (q + .5) / 8; e, u = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a))); G.flach([(c[0] + e[0] * 1.55 + u[0] * w_, c[1] + e[1] * 1.55 + u[1] * w_, c[2] + z_) for w_, z_ in ((-.3, 6.7), (.3, 6.7), (.3, 7.7), (-.3, 7.7))], G.mat); G.ph(zeit(c[0]), 1.2)
        # Flügel: Fensterachse, Säulenhalle mit Giebel, Fensterachse; Treppe
        a, b = (39, XW) if s > 0 else (-XW, -39); xm = (a + b) / 2; front(N, G, a, a + 3.4, yw, 1, ms, mq); front(N, G, b - 3.4, b, yw, 1, ms, mq); T = [(x - .95, x + .95, 7.4, 12.4) for x in (xm - 4.6, xm, xm + 4.6)]; O = [(x - .8, x + .8, 14.6, 16.6) for x in (xm - 4.6, xm, xm + 4.6)]; wand_loch(N, a + 3.4, b - 3.4, 0, 19., T + O, yw, yw + .9, ms)
        for p, q, c_, d in T + O: fenster(N, G, (p + q) / 2, yw, c_, q - p, d - c_, zeit((p + q) / 2), ms, gl=1.1, giebel=1 if d < 14 else 0, teil=(2, 3) if d < 14 else (2, 2))
        N.box((15.2, 6.4, 5.5), (xm, yw - 3.1, 2.75), mq, .05); portikus(N, G, xm, 14.4, yw - 6., yw, 6, 6., 13., ms, .60, 4.2, 14.6, False); treppe(N, xm, 11.2, yw - 6.6, 5.9, 15, ms, .60)
    N.box((2 * XW + 4, 46, .5), (0, -4, .15), mq, .06); kuppel(N, G, ms); me = N.netz(); me.set_sharp_from_angle(angle=math.radians(38)); o = link(bpy.data.objects.new('m11_kapitol', me)); m.an(o); g = m.an(G.fertig()); return o, g

# ---------- Umgebung ----------
def baum(name, seed, h, rinde):
    """kahler Baum: Stamm und Äste verzweigen sich über sieben Stufen, Dicken nach der Leonardo-Regel"""
    R_ = np.random.default_rng(seed); N = Netz(name)
    def ast(p, d, l, r, st):
        P = [p]; K = 3 if st < 3 else 2; q = p; e = d
        for i in range(K): e = e + R_.normal(size=3) * (.10 + .03 * st) + np.array((0, 0, .05)); e /= np.linalg.norm(e); q = q + e * l / K; P.append(q)
        r1 = r * (.72 if st < 6 else .4); N.zug(P, [lerp(r, r1, i / K) for i in range(K + 1)], rinde, 7 if st < 2 else 5 if st < 4 else 3, kappe=False)
        if st >= 6: return
        n = 3 if R_.random() < (.62 if st < 5 else .85) else 2; w0 = R_.random() * TAU
        for i in range(n):
            a = w0 + TAU * i / n + R_.normal() * .35; u = np.cross(e, (0, 0, 1) if abs(e[2]) < .95 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(e, u); s = math.radians(R_.uniform(20, 46)) * (.55 if i == 0 else 1.); f = e * math.cos(s) + (u * math.cos(a) + v * math.sin(a)) * math.sin(s); ast(q, f / np.linalg.norm(f), l * R_.uniform(.68, .84), max(.0016 * h, r1 * (.80 if i == 0 else .62)), st + 1)
    ast(np.array((0, 0, 0.)), np.array((0, 0, 1.)), h * .235, h * .022, 0); return N.netz()
def laterne_netz(m):
    """Kandelaber: gusseiserner Mast, Milchglaskugel"""
    e = M('m11_eisen', '#17191b', .42, .6); g = m.glut(leucht('m11_lampe', '#ffb566', 26.)); N = Netz('m11_laterne'); N.dreh([(.42, 0), (.42, .25), (.30, .40), (.26, .95), (.14, 1.1), (.10, 3.6), (.15, 3.7), (.10, 3.8), (.26, 4.15), (.26, 4.25)], (0, 0, 0), e, 12); N.dreh([(.02 + .36 * math.sin(q), 4.62 - .38 * math.cos(q)) for q in np.linspace(.25, math.pi - .1, 9)], (0, 0, 0), g, 16); N.dreh([(.20, 4.98), (.10, 5.1), (.02, 5.3)], (0, 0, 0), e, 10); return N.netz()

def wagen(m):
    """vier dunkle Wagen auf einer geschlossenen Runde um das Gebäude, vorn zwischen Becken und Treppe; Schrittgeschwindigkeit"""
    A = []; X, Y0, Y1, R_ = .4525, .436, 1.030, .045; G = [2 * (X - R_), TAU / 4 * R_, Y1 - Y0 - 2 * R_, TAU / 4 * R_] * 2; U = sum(G)
    for f, typ in (('#101418', 'limo'), ('#1d2327', 'suv')):
        me = auto_netz(f, typ)
        for i, q in enumerate(me.materials): k = bpy.data.materials.get('m11_' + q.name) or q.copy(); k.name = 'm11_' + q.name.replace('m11_', ''); me.materials[i] = m.glut(k) if any(n.type == 'BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value > 0 for n in k.node_tree.nodes) else k
        A.append(me)
    O = [m.an(kopie(A[i % 2], (0, 0, 0), 0, S * 1.05, 'm11_wagen'), bewegt=True) for i in range(4)]
    def ort(u):
        """Weg u auf dem abgerundeten Rechteck gegen den Uhrzeiger, Beginn vorn links: (x, y, Fahrtwinkel)"""
        u %= U; a = 0.; C = ((-X + R_, Y0, 0.), (X - R_, Y0 + R_, None), (X, Y0 + R_, TAU / 4), (X - R_, Y1 - R_, None), (X - R_, Y1, TAU / 2), (-X + R_, Y1 - R_, None), (-X, Y1 - R_, 3 * TAU / 4), (-X + R_, Y0 + R_, None))
        for i, L in enumerate(G):
            if u <= L or i == 7:
                x, y, w = C[i]
                if w is not None: return x + math.cos(w) * u, y + math.sin(w) * u, w
                w = (i // 2) * TAU / 4 + u / R_; return x + R_ * math.sin(w), y - R_ * math.cos(w), w
            u -= L
    def stell(t):
        for i, o in enumerate(O): x, y, w = ort(t * .042 + U * (.055 + (0, .21, .46, .74)[i])); o.location = (x, y, .0006); o.rotation_euler = (0, 0, w + TAU / 4 + TAU * math.floor((t * .042 + U * (.055 + (0, .21, .46, .74)[i])) / U))
    return stell
def bau():
    m = Mini(11); hm, hw, hl = himmel_mat(m); huelle(m, hm, nass('m11_platz', '#4a4d52', '#26282c'), rund=.10); lm, uhr = fensterlicht(m, 'm11_licht', 1.15, 1.7); kapitol(m, lm)
    # Vorplatz: Wasserbecken mit Steinfassung, Rasen, Hecken, Mauern
    kante = stein('m11_fassung', '#a9a79f', .35); rasen = G_('m11_rasen', lambda nt, b: (nt.links.new(_mal(nt, _misch(nt, _rau(nt, o_vek(nt), 26, 5, .3, .7), '#4c5636', '#343d2a'), _rau(nt, o_vek(nt), 240, 3, .3, .7, .6, 1.25)), b.inputs['Base Color']), nt.links.new(_bump(nt, _rau(nt, o_vek(nt), 260, 3, .3, .7), .8, .002), b.inputs['Normal']))); hecke = G_('m11_hecke', lambda nt, b: (nt.links.new(_misch(nt, _rau(nt, o_vek(nt), 190, 4, .35, .65), '#1c2a1c', '#38492c'), b.inputs['Base Color']), nt.links.new(_bump(nt, _rau(nt, o_vek(nt), 170, 4, .3, .7), 1., .004), b.inputs['Normal'])))
    bx, y0, y1 = .272, .075, .385; wo, well = wasser(m, 'm11_wasser', '#04090f', '#0a141e', .03, .030, 13., .0052, -bx, bx, y0, y1, .30, (1., 1.9, 1.)); nodes(wo.data.materials[0])[1].inputs['IOR'].default_value = 2.3; N = Netz('m11_vorplatz'); hk = .0085
    for s in (-1, 1): N.box((.012, y1 - y0 + .024, hk), (s * (bx + .006), (y0 + y1) / 2, hk / 2), kante, .0014); N.box((2 * bx, .012, hk), (0, (y0 - .006) if s < 0 else (y1 + .006), hk / 2), kante, .0014)
    for s in (-1, 1): N.box((.112, .30, .006), (s * .430, .262, .003), rasen, .002); N.box((.112, .008, .014), (s * .430, .405, .007), hecke, .003); N.box((.008, .30, .014), (s * .371, .262, .007), hecke, .003)
    for s in (-1, 1):                                                                                                            # Gartenstreifen mit Mauer zwischen den Treppen
        N.box((.108, .048, .012), (s * .212, .560, .006), kante, .001); N.box((.104, .044, .004), (s * .212, .560, .0135), rasen); N.box((.100, .008, .012), (s * .212, .541, .0185), hecke, .003)
    for x in np.linspace(-.44, .44, 23): N.dreh([(.0, 0), (.022, 0), (.028, .02 + .012 * math.sin(x * 97)), (.020, .046 + .016 * math.sin(x * 61)), (0, .060 + .016 * math.sin(x * 61))], (x, 1.140 + .012 * math.sin(x * 41), 0), M('m11_ferne', '#1b2430', 1.), 9)
    m.an(N.fertig()); la = laterne_netz(m)
    for s in (-1, 1):
        for y in (.100, .195, .290, .385): m.an(kopie(la, (s * .312, y, .0004), 0, S * 1.85, 'm11_laterne'))
        m.an(kopie(la, (s * 17.6 * S, YD + (-25. - 13. - 3.) * S, BZ + 6.55 * S), 0, S * 1.25, 'm11_laterne')); [m.an(kopie(la, (s * x, .497, .0004), 0, S * 1.5, 'm11_laterne')) for x in (.165, .262, .405)]
    ri = M('m11_rinde', '#2a2320', .9, noise=.08); B = [baum(f'm11_baum{i}', 20 + i, 1., ri) for i in range(3)]
    for i, (x, y, h) in enumerate(((-.392, .235, .315), (.398, .250, .300), (-.455, .145, .270), (.458, .160, .280), (-.440, .360, .230), (.436, .365, .235), (-.482, .560, .215), (.482, .600, .225), (-.482, .800, .23), (.482, .840, .23), (-.30, 1.075, .20), (.31, 1.08, .19), (-.12, 1.09, .16), (.44, 1.075, .2))): m.an(kopie(B[i % 3], (x, y, .004), i * 2.4, h, 'm11_baum'))
    W = wagen(m)
    # Licht: Himmelslicht hoch von links vorn (formt die Kuppel), Rest vom Abendrot als Streiflicht rechts hinten, schwaches weißes Flutlicht auf Kuppel und Front
    m.lampe((-.44, .16, 1.06), (.02, .78, .36), .34, 6.0, '#86a6dc'); m.lampe((.47, 1.02, .62), (0, .76, .46), .14, 2.6, '#ffae92', .4); m.lampe((.40, .20, .42), (0, .78, .50), .12, 1.5, '#f1ece2'); m.lampe((-.40, .20, .34), (0, .78, .46), .12, 1.0, '#e6e8ee')
    def bewegung(t):
        W(t); uhr.default_value = cl(t, 0., 3.); well(t); hw.default_value = t * .018; hl.default_value = (t * .012, 0., 0.)
    m.bewegung = bewegung; bewegung(0.)
    def fahrt(t): k = .5 + .5 * math.tanh((t - 1.6) / 2.8); return (lerp(.050, -.035, k), lerp(-1.10, -.985, k), lerp(.560, .600, k)), (0, .75, lerp(.405, .420, k)), 43.5
    m.kam['nah'] = fahrt; m.kam['innen'] = lambda t: ((0, -.10, .46), (0, .8, .44), 43.5); return m
