"""Feuerwache mit Rettungswache: gelbbrauner Klinkerbau mit drei Toren, Mannschaftsräumen im Obergeschoss, Schlauchturm mit Kupferhaube.
Daneben, deutlich abgesetzt, die helle Rettungswache mit Sirene und Rettungswagen; sie ist kein Teil des Hauses und bleibt vollständig heil.
Einsturz: Der Schlauchturm knickt am Fuß ein, kippt wie ein gefällter Baum nach rechts durch das Hallendach und zerbricht; Dach und Front brechen ein, das Löschfahrzeug steht im Schutt."""
from umfeld import *
X0, X1, Y0, Y1 = -5.7, 5.7, 0., 9.4; D_ = .36
Z1, Z2 = 4.10, 4.32; Z3, Z4 = 7.02, 7.24; ZA = .50                      # Decke der Halle, Dachdecke, Attika
TX0, TX1, TY0, TY1 = -8.40, -5.72, 3.2, 5.88; TS = .90; TZ = 12.0       # Schlauchturm: Grundriss, Oberkante Sockel, Oberkante Mauerwerk
RX0, RX1, RY0, RY1 = 6.1, 11.1, .8, 8.0; RZ = 3.95                     # Rettungswache
TORE = (-3.55, 0., 3.55); TB, TH = 3.10, 3.50
LFX, LFY = 0., 1.67                                                       # Löschfahrzeug (Mitte), Schnauze 2,2 m vor dem Tor
RTW = ((9.45, -2.35, 0.), -.16)
KL = lambda: mauer(); KERN = lambda: mauerkern(); HELL = lambda: beton('#d6cfbf', False)
KRUEMEL = dict(n=9000); HAUS = []

# ====================================================================== Mauerwerk
def _lagen(nt):
    """Koordinate für Steinreihen: an senkrechten Flächen (x + y, z), an waagerechten (x, y), sonst zögen sich dort schräge Streifen wie Bretter durch"""
    o = ort(nt); v, s = _wandvek(nt, o); tc = nt.nodes.new('ShaderNodeTexCoord'); n = xyz(nt, tc.outputs['Normal']); w = rech(nt, 'GREATER_THAN', rech(nt, 'ABSOLUTE', n[2]), .7); m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'VECTOR'
    nt.links.new(w, m.inputs[0]); nt.links.new(v, m.inputs[4]); nt.links.new(o, m.inputs[5]); return o, m.outputs[1], s
def mauer(c1='#c29560', c2='#ab7c4b', dunkel='#7d563c', fuge='#ddd2bd', lang=.34, hoch=.118, dick=.017):
    """gelber Klinker mit breiten hellen Fugen: ruhige Steine ohne Streifen, jeder achte dunkler gebrannt (klinker() liest sich aus der Entfernung wie Holzmaserung)"""
    def f(nt, b):
        L = nt.links; o, v, s = _lagen(nt); q = _stein(nt, v, .5, Scale=1., Brick_Width=lang, Row_Height=hoch, Mortar_Size=dick, Mortar_Smooth=.1, Bias=0., Color1='#000000', Color2='#ffffff', Mortar='#000000'); t = q.outputs['Color']; k = _misch(nt, _bereich(nt, t, .89, .90), _misch(nt, t, c1, c2), dunkel)
        k = _mal(nt, k, _rau(nt, o, .7, 4, .3, .7, .90, 1.08)); k = _mal(nt, k, _rau(nt, o, 14, 3, .3, .7, .92, 1.06)); k = _misch(nt, q.outputs['Fac'], k, fuge); L.new(_mal(nt, k, _bereich(nt, s[2], .0, .7, .78, 1.)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85
        L.new(_bump(nt, _rau(nt, o, 45, 3, .3, .7), .3, .006, _bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .9, .016)), b.inputs['Normal'])
    return G_(f'mauer{c1}{c2}{dunkel}{fuge}{lang}{hoch}', f)
def mauerkern(c1='#b06a50', c2='#8f5240', fuge='#d8ccb8'):
    """Bruchfläche: Hintermauerung aus roten Ziegeln mit hellem Mörtel"""
    def f(nt, b):
        L = nt.links; o, v, s = _lagen(nt); q = _stein(nt, v, .5, Scale=1., Brick_Width=.30, Row_Height=.15, Mortar_Size=.020, Mortar_Smooth=.4, Color1=c1, Color2=c2, Mortar=fuge); c = _mal(nt, q.outputs['Color'], _rau(nt, o, 4, 5, .3, .7, .74, 1.15)); L.new(_misch(nt, _rau(nt, o, 1.6, 4, .55, .74, 0, .5), c, '#cdbfa9'), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .95; L.new(_bump(nt, _rau(nt, o, 9, 6, .3, .7), 1., .06, _bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .5, .02)), b.inputs['Normal'])
    return G_(f'mauerkern{c1}{c2}', f)

# ====================================================================== Helfer
def fase(n, bm, m, b=.04, seg=2):
    """beliebiger Körper mit gebrochenen Kanten in das Netz n"""
    if b: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); n.add([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], m); bm.free(); return n
def profil(P, x0, x1):
    """Seitenriss [(y, z), …] entlang x ausgezogen (auch nicht konvex)"""
    bm = bmesh.new(); A = [bm.verts.new((x0, y, z)) for y, z in P]; B = [bm.verts.new((x1, y, z)) for y, z in P]; k = len(P); bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], B[i], B[(i + 1) % k], A[(i + 1) % k])) for i in range(k)]; return bm
def rund(n, size, loc, m, b=.05, seg=3): a = [loc[i] - size[i] / 2 for i in range(3)]; return fase(n, bm_quader(a, [a[i] + size[i] for i in range(3)]), m, b, seg)
def feldnetz(P, m):
    """bedrucktes Viereck: Ecken unten links, unten rechts, oben rechts, oben links"""
    me = bpy.data.meshes.new('feld'); me.from_pydata([tuple(p) for p in P], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    me.materials.append(m); me.update(); return me
def seitenfeld(X, seite, q, a0, a1, z0, z1, m):
    """Aufschrift an einem Fahrzeug, von außen richtig herum: seite '-x', '+x' (a = y) oder '-y' (a = x)"""
    if seite == '-x': P = [(q, a1, z0), (q, a0, z0), (q, a0, z1), (q, a1, z1)]
    elif seite == '+x': P = [(q, a0, z0), (q, a1, z0), (q, a1, z1), (q, a0, z1)]
    else: P = [(a0, q, z0), (a1, q, z0), (a1, q, z1), (a0, q, z1)]
    return feldnetz([X @ Vector(p) for p in P], m)
def druck(text, b, h, bg, fg, **k): im = schriftbild(text, b, h, bg, fg, **k); return bildmat('druck' + hashlib.md5(np.asarray(im).tobytes()).hexdigest()[:8], im, .35, .5)
def rad(n, x, y, r, b, aussen):
    """Rad mit Felge; aussen = ±1, Seite der Radschüssel"""
    gu, fe, na = farbe('#1b1c1e', .85), farbe('#c3c7ca', .3, .85), farbe('#4c5154', .4, .7); n.dreh([(r * .60, -b / 2), (r * .93, -b / 2), (r, -b * .36), (r, b * .36), (r * .93, b / 2), (r * .60, b / 2)], (x, y, r), gu, 40, (1, 0, 0)); [n.ring(r * 1.0, (x + q * b, y, r), gu, .006, 40, 4) for q in (-.2, 0, .2)]
    n.zyl((x - b * .45, y, r), (x + b * .45, y, r), r * .61, na, 28); xa = x + aussen * b * .5; n.dreh([(r * .60, 0), (r * .56, .012), (r * .50, -.03), (r * .24, -.03), (r * .20, .035), (0, .04)], (xa, y, r), fe, 32, (aussen, 0, 0))
    for i in range(8): a = i * TAU / 8; n.zyl((xa - aussen * .03, y + r * .30 * math.cos(a), r + r * .30 * math.sin(a)), (xa - aussen * .005, y + r * .30 * math.cos(a), r + r * .30 * math.sin(a)), .018 * r / .5 + .004, na, 8); n.zyl((xa - aussen * .035, y + r * .41 * math.cos(a + .39), r + r * .41 * math.sin(a + .39)), (xa - aussen * .026, y + r * .41 * math.cos(a + .39), r + r * .41 * math.sin(a + .39)), .05 * r, na, 10)
def bogen(n, x0, x1, y, z, r, m, tief=None):
    """dunkler Radkasten als Halbkreis"""
    n.prisma([(y + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(y - r, tief or z), (y + r, tief or z)], x0, x1, m, 'x')
def blaulicht(n, x, y, z, r=.10, h=.17):
    n.zyl((x, y, z), (x, y, z + .035), r * 1.12, farbe('#1d2023', .4), 20); n.dreh([(r, 0), (r, h * .6), (r * .86, h * .88), (r * .45, h), (0, h)], (x, y, z + .035), licht('#2b62ff', 2.2), 20)

# ====================================================================== Fahrzeuge (Schnauze nach −y, Räder auf z = 0)
def loeschfahrzeug(H, x, y):
    n = Netz('lf'); n.X = lage((x, y, .012)); ro = farbe('#961d17', .27, 0, 1., .04); wei = farbe('#efece4', .3, 0, .8, .04); alu = farbe('#c2c6c8', .34, .8); al2 = farbe('#8f9599', .4, .8); sw = farbe('#191b1d', .6); gl = farbe('#10171c', .06, 0, 1.); dk = farbe('#2d3134', .7); ge = farbe('#e4d56a', .5)
    n.box((.95, 6.9, .28), (0, .05, .66), sw)
    # Fahrerhaus
    fase(n, profil([(-3.58, .60), (-3.70, .72), (-3.70, 1.60), (-3.47, 2.72), (-3.30, 2.86), (-.88, 2.86), (-.88, .60)], -1.22, 1.22), ro, .055, 3); w = lambda s: (-3.70 + .23 * s, 1.60 + 1.12 * s)
    def scheibe(x0, x1, s0, s1, m, t): a, b = w(s0), w(s1); f = (-.979 * t, .201 * t); n.flach([(x0, a[0] + f[0], a[1] + f[1]), (x1, a[0] + f[0], a[1] + f[1]), (x1 - .05 * (x1 > 0) , b[0] + f[0], b[1] + f[1]), (x0 + .05, b[0] + f[0], b[1] + f[1])], m)
    scheibe(-1.13, 1.13, .02, .90, sw, .006); scheibe(-1.07, 1.07, .06, .86, gl, .010)
    for q in (-.55, .35): a, b = w(.09), w(.55); n.zyl((q, a[0] - .02, a[1]), (q + .34, b[0] - .02, b[1]), .009, sw, 6)
    for q in (-1, 1):
        xa = q * 1.224; P = lambda L, m, t=0.: n.flach([(xa + q * t, a, b) for a, b in L], m); P([(-3.45, 1.66), (-2.20, 1.66), (-2.20, 2.60), (-3.27, 2.60)], sw, .001); P([(-3.36, 1.72), (-2.26, 1.72), (-2.26, 2.54), (-3.22, 2.54)], gl, .004); P([(-2.04, 1.66), (-1.02, 1.66), (-1.02, 2.60), (-2.04, 2.60)], sw, .001); P([(-1.98, 1.72), (-1.08, 1.72), (-1.08, 2.54), (-1.98, 2.54)], gl, .004)
        [n.box((.006, .014, 1.95), (xa, yy, 1.72), sw) for yy in (-2.12, -.95)]; [n.box((.03, .17, .03), (xa + q * .012, yy, 1.52), alu, .008) for yy in (-2.32, -1.16)]; n.box((.008, 2.55, .10), (xa, -2.22, 1.30), wei); n.box((.010, 2.55, .025), (xa, -2.22, 1.22), ge)
        [n.box((.16, .62, .05), (q * 1.12, yy, .50), al2, .01) for yy in (-1.62,)]; n.zyl((q * 1.14, -3.44, 2.44), (q * 1.33, -3.52, 2.44), .016, sw, 8); n.zyl((q * 1.33, -3.52, 2.44), (q * 1.33, -3.52, 1.80), .016, sw, 8); rund(n, (.16, .10, .42), (q * 1.33, -3.50, 2.10), sw, .03)
        rund(n, (.40, .09, .20), (q * .94, -3.705, .95), sw, .02); n.box((.33, .02, .13), (q * .94, -3.755, .95), licht('#fff3dc', 1.3), .008); n.box((.10, .02, .05), (q * 1.12, -3.75, .74), licht('#ff9a30', .9), .006); blaulicht(n, q * .98, -3.02, 2.86, .11, .19); n.box((.13, .02, .06), (q * .42, -3.725, 1.24), licht('#2b62ff', 2.), .006)
    rund(n, (1.42, .05, .30), (0, -3.705, 1.22), sw, .02); [n.box((1.34, .02, .022), (0, -3.735, 1.12 + i * .066), al2) for i in range(4)]; rund(n, (2.46, .26, .30), (0, -3.70, .60), wei, .05); n.box((.52, .015, .12), (0, -3.837, .60), farbe('#f7f6f1', .4), .004); [n.zyl((q * .8, -3.83, .52), (q * .8, -3.86, .52), .05, licht('#fff3dc', .7), 14) for q in (-1, 1)]; rund(n, (1.5, .30, .10), (0, -2.98, 2.91), dk, .03); n.box((1.2, .20, .05), (0, -2.98, 2.985), licht('#2b62ff', 1.6), .02)
    # Aufbau: offenes Gerippe mit Fächern, davor Rollläden; ein Fach an der linken Seite steht offen
    n.box((.96, 4.30, 2.2), (0, 1.42, 1.80), dk); fase(n, bm_quader((-1.25, -.74, 2.56), (1.25, 3.62, 2.98)), ro, .035); n.box((2.44, 4.30, .10), (0, 1.42, .74), al2); [fase(n, bm_quader((-1.25, a, .70), (1.25, b, 2.57)), ro, .014, 1) for a, b in ((-.74, -.60), (.64, .76), (2.60, 2.72), (3.50, 3.62))]; bg = farbe('#b8bcbd', .5, .4)
    for q in (-1, 1):
        for i, (a, b, z0) in enumerate(((-.60, .64, .84), (.76, 2.60, 1.24), (2.72, 3.50, .84))):
            n.box((.05, b - a, .10), (q * 1.225, (a + b) / 2, z0 - .055), ro if i == 1 else al2, .008); offen = q < 0 and i == 0; k = round((2.55 - z0) / .062)
            for j in range(k):
                if offen and j < k - 5: continue
                n.box((.022, b - a - .03, .050), (q * 1.215, (a + b) / 2, z0 + .03 + j * .062), alu, .010)
            zg = z0 + .05 + (k - 5) * .062 if offen else z0 + .06; n.zyl((q * 1.245, a + .12, zg), (q * 1.245, b - .12, zg), .015, sw, 8)
        n.box((.010, 4.36, .10), (q * 1.253, 1.44, 2.645), wei); [n.box((.05, .10, .05), (q * 1.255, yy, 2.93), licht('#ff9a30', .5), .01) for yy in (.7, 2.6)]
    for z in (1.42, 1.98): n.box((.72, 1.22, .025), (-.85, .02, z), bg)
    for j, (yy, c) in enumerate(((-.38, '#d8d0ba'), (-.12, '#a4211a'), (.14, '#d8d0ba'), (.40, '#4f7487'))): n.zyl((-1.12, yy - .10, 1.62), (-1.12, yy + .10, 1.62), .17, farbe(c, .9), 26); n.zyl((-1.12, yy - .105, 1.62), (-1.12, yy + .105, 1.62), .05, al2, 14)
    n.box((.45, .55, .42), (-.95, -.25, 1.06), farbe('#c9a21f', .5), .03); n.zyl((-1.05, .35, .85), (-1.05, .35, 1.34), .09, farbe('#a4211a', .4), 16); [n.zyl((-1.1, -.45 + i * .14, 2.02), (-1.1, -.45 + i * .14, 2.32), .05, ge if i % 2 else alu, 12) for i in range(7)]
    # Räder
    for yy in (-2.62, 1.70):
        for q in (-1, 1): bogen(n, q * 1.10, q * 1.232, yy, .62, .60, sw, .48); rad(n, q * 1.08, yy, .50, .30, q)
    n.box((2.3, .04, .30), (0, 3.64, .90), wei); [n.box((.16, .04, .30), (q * 1.05, 3.66, .90), licht('#ff2a16', .6), .01) for q in (-1, 1)]; [n.box((.20, .012, 1.7), (-.9 + i * .30, 3.63, 1.85), ge if i % 2 else ro, 0, (0, .5, 0)) for i in range(7)]
    # Dach: Leitern, Saugschläuche, Kasten, Schlauchringe
    n.box((2.3, 4.2, .012), (0, 1.42, 2.984), al2)
    for q in (-1, 1): n.zug([(q * 1.17, -.62, 2.98), (q * 1.17, -.62, 3.10), (q * 1.17, 3.50, 3.10), (q * 1.17, 3.50, 2.98)], .018, alu, 8)
    for zz, x0 in ((3.03, .30), (3.13, .34)):
        [n.box((.045, 4.9, .075), (x0 + p, .95, zz), alu, .006) for p in (0, .58)]; [n.zyl((x0, -1.35 + i * .29, zz), (x0 + .58, -1.35 + i * .29, zz), .014, al2, 6) for i in range(16)]
    for x_ in (-.55, -.72, -.89): n.zyl((x_, -.35, 3.06), (x_, 1.70, 3.06), .062, sw, 14); [n.zyl((x_, yy - .06, 3.06), (x_, yy + .06, 3.06), .076, alu, 14) for yy in (-.35, 1.70)]
    rund(n, (.80, 1.3, .24), (-.68, 2.65, 3.11), alu, .02); [n.zyl((-.10, yy, 2.99), (-.10, yy, 3.09), .19, farbe(c, .9), 26) for yy, c in ((2.3, '#d8d0ba'), (2.8, '#a4211a'))]; n.zyl((-.10, .2, 3.0), (-.10, .2, 3.16), .10, sw, 16)
    o = H.teil(n, 'fahrzeug', 12000); X = lage((x, y, .012)); sch = druck('FEUERWEHR', 1.50, .20, '#961d17', '#f6f3ea', gr=.92); H.kind(o, seitenfeld(X, '-y', -3.712, -.75, .75, 1.40, 1.60, sch)); sch = druck('FEUERWEHR', 2.0, .24, '#961d17', '#f6f3ea', gr=.95); H.kind(o, seitenfeld(X, '-x', -1.256, .5, 2.5, 2.70, 2.94, sch)); H.kind(o, seitenfeld(X, '+x', 1.256, .5, 2.5, 2.70, 2.94, sch)); return o
def herzlinie(bg, fg, b=1.2, h=.5):
    """Herzschlaglinie als neutrales Zeichen des Rettungsdienstes"""
    W, K = round(b * 260), round(h * 260); im = Image.new('RGB', (W, K), hexrgb(bg)); d = ImageDraw.Draw(im); P = [(.02, .5), (.28, .5), (.34, .38), (.40, .5), (.46, .5), (.50, .62), (.56, .10), (.63, .90), (.68, .5), (.76, .5), (.81, .40), (.86, .5), (.98, .5)]; d.line([(u * W, v * K) for u, v in P], fill=hexrgb(fg), width=round(K * .085), joint='curve'); return bildmat('herz' + bg + fg, im, .35, .5)
def rettungswagen(ort_, rz):
    n = Netz('rtw'); wei = farbe('#f2f1eb', .25, 0, 1., .03); ge = farbe('#e8c71c', .32, 0, 1., .03); bl = farbe('#24507e', .35, 0, .8, .03); sw = farbe('#1b1d1f', .6); gl = farbe('#10171c', .06, 0, 1.); alu = farbe('#c2c6c8', .34, .8); mg = farbe('#c9d3d6', .25, 0, .6); gr = farbe('#55595c', .6)
    fase(n, profil([(-3.06, .40), (-3.16, .52), (-3.15, .98), (-2.98, 1.13), (-2.34, 1.29), (-1.66, 2.10), (-1.40, 2.24), (-1.0, 2.26), (-1.0, .40)], -.99, .99), wei, .05, 3); fase(n, bm_quader((-1.09, -1.04, .46), (1.09, 3.12, 2.78)), wei, .07, 3); fase(n, profil([(-1.02, 2.20), (-1.72, 2.20), (-1.60, 2.46), (-1.22, 2.74), (-1.02, 2.76)], -.98, .98), wei, .05, 3); n.box((.9, 5.9, .2), (0, 0, .42), sw)
    d = Vector((0, .68, .81)).normalized(); f = Vector((0, -d.z, d.y)); q0, q1 = Vector((0, -2.34, 1.29)), Vector((0, -1.66, 2.10)); V = lambda x, s, t: Vector((x, 0, 0)) + q0.lerp(q1, s) + f * t; n.flach([V(-.92, .02, .006), V(.92, .02, .006), V(.84, .97, .006), V(-.84, .97, .006)], sw); n.flach([V(-.87, .06, .010), V(.87, .06, .010), V(.79, .92, .010), V(-.79, .92, .010)], gl)
    for x_ in (-.45, .25): n.zyl(V(x_, .08, .02), V(x_ + .30, .5, .02), .008, sw, 6)
    for q in (-1, 1):
        xa = q * .992; P = lambda L, m, t: n.flach([(xa + q * t, a, b) for a, b in L], m); P([(-2.20, 1.36), (-1.16, 1.36), (-1.16, 2.06), (-1.62, 2.06)], sw, .001); P([(-2.10, 1.40), (-1.21, 1.40), (-1.21, 2.01), (-1.60, 2.01)], gl, .004); n.box((.006, .012, 1.30), (xa, -1.10, 1.0), sw); n.box((.006, .012, .75), (xa, -2.22, .95), sw); n.box((.02, .15, .028), (xa + q * .012, -1.30, 1.20), sw, .006); rund(n, (.20, .10, .28), (q * 1.12, -2.16, 1.46), sw, .03)
        n.box((.008, 1.05, .34), (xa, -1.62, .98), ge); n.box((.008, .55, .22), (xa, -2.80, .90), ge); xb = q * 1.092; n.box((.008, 4.06, .56), (xb, 1.04, 1.12), ge); n.box((.010, 4.06, .07), (xb, 1.04, .80), bl); n.box((.010, 4.06, .05), (xb, 1.04, 1.44), bl)
        n.box((.010, 1.20, .44), (xb, 1.95, 2.10), sw); n.box((.014, 1.13, .37), (xb, 1.95, 2.10), mg); [n.box((.006, .012, 2.0), (xb, yy, 1.62), sw) for yy in (-.86, .22)]; n.box((.006, 1.08, .012), (xb, -.32, 2.62), sw); n.box((.010, .60, .44), (xb, -.42, 2.10), sw); n.box((.014, .53, .37), (xb, -.42, 2.10), mg); n.box((.03, .05, .22), (xb, .12, 1.62), sw, .008); n.box((.03, 4.0, .05), (xb, 1.04, .52), gr, .01)
        rund(n, (.34, .10, .20), (q * .74, -3.12, .86), sw, .03); n.box((.27, .02, .12), (q * .74, -3.175, .86), licht('#fff3dc', 1.3), .008); blaulicht(n, q * .78, -1.36, 2.62, .10, .17); blaulicht(n, q * .92, 2.95, 2.77, .08, .13); n.box((.10, .05, .30), (q * .98, 3.12, 1.2), licht('#ff2a16', .5), .01)
        for yy in (-2.22, 1.72): bogen(n, q * .93, q * (.998 if yy < 0 else 1.0965), yy, .44, .45, sw, .34); rad(n, q * (.86 if yy < 0 else .955), yy, .36, .24, q)
    rund(n, (1.96, .16, .26), (0, -3.10, .50), gr, .04); rund(n, (.90, .04, .22), (0, -3.145, .84), sw, .02); [n.box((.84, .02, .016), (0, -3.17, .77 + i * .05), alu) for i in range(4)]; n.box((.50, .015, .11), (0, -3.185, .50), farbe('#f7f6f1', .4), .004); n.box((1.1, .16, .06), (0, -1.36, 2.66), licht('#2b62ff', 1.6), .02); n.box((.5, .5, .16), (.3, 1.2, 2.84), alu, .02); n.box((1.5, .014, .20), (0, -3.156, 1.04), ge)
    fest(n, ort_, rz); s = druck('RETTUNGSDIENST', 2.9, .42, '#e8c71c', '#1f4a78', gr=.86)
    for w_, xb in (('-x', -1.0975), ('+x', 1.0975)): fest(seitenfeld(Matrix(), w_, xb, -.42, 2.90, .885, 1.375, druck('RETTUNGSDIENST', 3.32, .49, '#e8c71c', '#1f4a78', gr=.80)), ort_, rz); fest(seitenfeld(Matrix(), w_, xb, .36, 1.22, 1.88, 2.32, herzlinie('#f2f1eb', '#24507e', .86, .44)), ort_, rz)

# ====================================================================== Tore, Möbel der Wache
def sektionaltor(H, F, u0, u1, z0, z1, offen=False, farbton='#ebe7dc'):
    """helles Sektionaltor mit zwei Reihen Sichtfenstern; offen = unter die Hallendecke gefahren"""
    we = farbe(farbton, .38, 0, .35, .05); ra = farbe('#7f878b', .4, .6); gl = glas(); sw = farbe('#26292b', .7); k = 5; h = (z1 - z0 - .10) / k; t = -.19
    for x in (u0 + .003, u1 - .073): H.teil(F.kiste(Netz('zarge'), x, x + .07, -.33, -.08, z0 + .003, z1 - .105, ra, .008), 'rahmen', 15)
    H.teil(F.kiste(Netz('zarge'), u0 + .003, u1 - .003, -.33, -.08, z1 - .10, z1 - .004, ra, .008), 'rahmen', 15); n = Netz('tor'); a, b = u0 + .078, u1 - .078; m = 4
    if offen:
        for i in range(k): n.box((b - a, h - .015, .045), ((a + b) / 2, F.q + .62 + h * (i + .5), Z1 - .33), we, .01); [n.box((.05, h * .8, .02), (a + (b - a) * (j + .5) / 3, F.q + .62 + h * (i + .5), Z1 - .30), ra) for j in range(3)]
        for x in (a + .02, b - .02): n.box((.05, k * h + .2, .06), (x, F.q + .62 + k * h / 2, Z1 - .27), ra); [n.box((.03, .03, .20), (x, F.q + .8 + j * 1.5, Z1 - .14), ra) for j in range(3)]
        return H.teil(n, 'tor', 90)
    for i in range(k):
        za, zb = z0 + .02 + i * h, z0 + .02 + (i + 1) * h - .012
        if i in (2, 3):
            w = (b - a) / m; [F.kiste(n, a, b, t - .05, t, p, q, we, .008) for p, q in ((za, za + .10), (zb - .10, zb))]
            for j in range(m + 1): x = a + j * w; F.kiste(n, max(a, x - .055), min(b, x + .055), t - .05, t, za + .10, zb - .10, we, .006)
            F.kiste(n, a + .02, b - .02, t - .030, t - .022, za + .09, zb - .09, gl); [F.kiste(n, a + j * w + .055, a + (j + 1) * w - .055, t - .008, t + .003, p, q, sw) for j in range(m) for p, q in ((za + .10, za + .115), (zb - .115, zb - .10))]
        else: F.kiste(n, a, b, t - .05, t, za, zb, we, .010); [F.kiste(n, a + .10, b - .10, t - .002, t + .012, za + h * p - .05, za + h * p + .05, we, .010) for p in (.25, .72)]
    F.kiste(n, a, b, t - .05, t, z0 + .004, z0 + .018, sw); [F.kiste(n, (a + b) / 2 + q - .10, (a + b) / 2 + q + .10, t + .004, t + .05, z0 + .30, z0 + .34, sw, .008) for q in (-.7, .7)]; return H.teil(n, 'tor', 110)
def spinde(H, x, y, z, rz=0., k=2, seed=1):
    """k offene Einsatzspinde (je 0,5 m): Helm, Jacke mit Reflexstreifen, Hose, Stiefel; offene Seite −y vor der Drehung"""
    r = random.Random(seed); n = Netz('spind'); n.X = lage((x, y, z + .003), (0, 0, rz)); g = farbe('#8d979c', .4, .4); he = farbe('#dfe06a', .35, 0, .6); ja = farbe('#2b3447', .9); st = farbe('#d9e04e', .6); si = farbe('#d8dcdc', .35, .3); sw = farbe('#1e2022', .6); rt = farbe('#b8382c', .7); b = k * .5
    n.box((b, .015, 2.05), (0, .23, 1.03), g); n.box((b, .46, .02), (0, 0, 2.05), g); n.box((b, .46, .02), (0, 0, 1.66), g); n.box((b, .46, .04), (0, 0, .34), holz('#c9a06b', '#a87c48', 0), .006)
    for i in range(k + 1): n.box((.018, .46, 2.05), (-b / 2 + .009 + i * (b - .018) / k, 0, 1.03), g)
    for i in range(k):
        u = -b / 2 + .25 + i * .5; n.dreh([(.155, 0), (.15, .02), (.125, .02), (.125, .06), (.115, .12), (.08, .16), (0, .175)], (u, -.03, 1.672), he if r.random() < .75 else farbe('#e9e6dc', .35, 0, .6), 22); n.box((.20, .02, .06), (u, -.15, 1.71), sw, .008); n.zyl((u - .2, 0, 1.60), (u + .2, 0, 1.60), .010, si, 6)
        n.box((.36, .17, .62), (u, -.03, 1.24), ja, .05); [n.box((.09, .13, .58), (u + q * .20, -.05, 1.22), ja, .04, (0, q * -.08, 0)) for q in (-1, 1)]; [n.box((.375, .185, .035), (u, -.03, zz), st) for zz in (1.06, 1.36)]; n.box((.378, .188, .012), (u, -.03, 1.06), si); n.box((.10, .17, .42), (u - .09, 0, .72), ja, .04); n.box((.10, .17, .42), (u + .09, 0, .72), ja, .04); [n.box((.105, .175, .03), (u + q * .09, 0, .62), st) for q in (-1, 1)]
        [(n.box((.10, .24, .09), (u + q * .08, -.07, .05), sw, .03), n.zyl((u + q * .08, 0, .05), (u + q * .08, 0, .30), .055, sw, 10)) for q in (-1, 1)]; n.box((.14, .006, .05), (u, -.234, 2.0), farbe('#f3f1ea', .5))
    return H.teil(n, 'moebel', 45)
def schlauchregal(H, x, y, z, rz=0., b=2.0, seed=2):
    """Stahlregal mit gerollten Schläuchen, offene Seite −y"""
    r = random.Random(seed); n = Netz('schlauchregal'); n.X = lage((x, y, z + .003), (0, 0, rz)); g = farbe('#3f6f8f', .45, .3); al = farbe('#c2c6c8', .3, .85); [n.box((.045, .045, 2.1), (p * (b / 2 - .023), q * .20, 1.05), g) for p in (-1, 1) for q in (-1, 1)]; F_ = ('#ddd5c0', '#ddd5c0', '#c9bf9f', '#b5483a', '#5b8397', '#ddd5c0')
    for j in range(4):
        zz = .18 + j * .50; n.box((b, .44, .025), (0, 0, zz), al); u = -b / 2 + .24
        while u < b / 2 - .16:
            if r.random() < .92: c = farbe(r.choice(F_), .92); q = zz + .195; [n.dreh([(rr - .012, -.05), (rr, -.055), (rr + .010, -.05), (rr + .010, .05), (rr, .055), (rr - .012, .05)], (u, -.06, q), c, 26, (0, 1, 0)) for rr in (.045, .07, .095, .12, .145, .168)]; n.dreh([(0, -.042), (.165, -.042)], (u, -.06, q), farbe('#9a9280', .95), 24, (0, 1, 0)); n.zyl((u + .10, -.15, q + .15), (u + .10, -.05, q + .15), .035, al, 12)
            u += r.uniform(.37, .42)
    return H.teil(n, 'moebel', 90)
def rollwagen(H, x, y, z, rz=0.):
    """Rollcontainer mit Verkehrskegeln und Kisten"""
    n = Netz('rollwagen'); n.X = lage((x, y, z + .003), (0, 0, rz)); g = farbe('#8d979c', .4, .6); n.box((.8, 1.1, .05), (0, 0, .20), g); [n.zyl((p * .32 - .03, q * .45, .09), (p * .32 + .03, q * .45, .09), .085, farbe('#1e2022', .7), 14) for p in (-1, 1) for q in (-1, 1)]; [n.zyl((p * .38, q * .53, .2), (p * .38, q * .53, 1.15), .016, g, 8) for p in (-1, 1) for q in (-1, 1)]; [n.zyl((p * .38, -.53, zz), (p * .38, .53, zz), .012, g, 8) for p in (-1, 1) for zz in (.7, 1.15)]
    n.box((.6, .42, .34), (0, .26, .40), farbe('#3f6f8f', .5), .02); n.box((.56, .40, .26), (0, .26, .71), farbe('#c9a21f', .5), .02); ke = farbe('#d9682a', .6); n.box((.36, .36, .03), (0, -.28, .245), ke, .01); [n.dreh([(.13 - .008 * i, 0), (.035, .46)], (0, -.28, .26 + i * .07), ke if i % 2 == 0 else farbe('#efece4', .6), 18) for i in range(4)]; return H.teil(n, 'moebel', 40)
def kuechenzeile(H, x, y, z, b=2.6):
    n = Netz('kueche'); w = farbe('#e9e6dc', .4, 0, .2); a = holz('#b98a55', '#8a5f35', 0); al = farbe('#c2c6c8', .3, .85); sw = farbe('#1e2022', .3, 0, .5); n.box((b, .58, .84), (x, y, z + .45), w, .01); n.box((b + .02, .62, .04), (x, y, z + .895), a, .006); [(n.box((b / 5 - .02, .02, .70), (x - b / 2 + (i + .5) * b / 5, y - .295, z + .48), farbe('#7f9fa8', .4, 0, .2), .006), n.box((.16, .02, .015), (x - b / 2 + (i + .5) * b / 5, y - .31, z + .78), al)) for i in range(5)]; n.box((.55, .40, .01), (x - .6, y, z + .92), al); n.zug([(x - .6, y + .2, z + .92), (x - .6, y + .2, z + 1.18), (x - .6, y + .05, z + 1.22), (x - .6, y + .02, z + 1.16)], .014, al, 8); n.box((.56, .46, .012), (x + .55, y, z + .921), sw)
    n.box((b, .012, .57), (x, y + .280, z + 1.20), farbe('#cfd8d6', .25, 0, .4)); n.box((b, .32, .60), (x, y + .13, z + 1.78), w, .01); [n.box((.012, .01, .5), (x - b / 2 + i * b / 5, y - .035, z + 1.78), farbe('#a9a69c', .5)) for i in range(1, 5)]; n.box((.22, .22, .32), (x + 1.0, y, z + 1.08), sw, .03); return H.teil(n, 'moebel', 80)
def sofa(H, x, y, z, rz=0., c='#4f7487'):
    n = Netz('sofa'); n.X = lage((x, y, z + .003), (0, 0, rz)); s = farbe(c, .95); rund(n, (1.8, .78, .30), (0, 0, .28), s, .06); rund(n, (1.8, .22, .50), (0, .28, .62), s, .07); [rund(n, (.20, .78, .34), (q * .80, 0, .50), s, .06) for q in (-1, 1)]; [n.box((.05, .05, .13), (p * .75, q * .3, .065), farbe('#5b4632', .6)) for p in (-1, 1) for q in (-1, 1)]; return H.teil(n, 'moebel', 35)
def stadtplan(b=2.6, h=1.5):
    """Einsatzkarte an der Wand"""
    r = random.Random(3); W, K = round(b * 200), round(h * 200); im = Image.new('RGB', (W, K), hexrgb('#e9e2cd')); d = ImageDraw.Draw(im)
    for _ in range(9): x, y, a = r.uniform(0, W), r.uniform(0, K), r.uniform(30, 85); d.ellipse((x - a, y - a * .7, x + a, y + a * .7), fill=hexrgb('#b9cc95'))
    d.line([(0, K * .75), (W * .3, K * .6), (W * .55, K * .72), (W, K * .45)], fill=hexrgb('#8fb6c9'), width=22)
    for i in range(9): d.line([(W * i / 8, 0), (W * i / 8 + r.uniform(-50, 50), K)], fill=hexrgb('#ffffff'), width=6)
    for i in range(6): d.line([(0, K * i / 5), (W, K * i / 5 + r.uniform(-40, 40))], fill=hexrgb('#ffffff'), width=6)
    d.line([(0, K * .35), (W, K * .55)], fill=hexrgb('#e0a63c'), width=12)
    for _ in range(9): x, y = r.uniform(20, W - 20), r.uniform(20, K - 20); d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=hexrgb(r.choice(('#c0392b', '#24507e'))))
    d.rectangle((0, 0, W - 1, K - 1), outline=hexrgb('#5a5f66'), width=6); return im

def sirene(H, x, y, z, s=1.3):
    """Dachsirene auf Dreibein"""
    hell = HELL(); g = farbe('#b9bfc1', .35, .6); d2 = farbe('#5b6166', .5, .6); n = Netz('sirene'); n.X = lage((x, y, z), (0, 0, 0), s); x = y = z = 0.; n.box((.7, .7, .10), (x, y, z + .05), hell, .02); n.zyl((x, y, z + .1), (x, y, z + 1.55), .07, g, 14); [n.zyl((x + .30 * math.cos(a), y + .30 * math.sin(a), z + .1), (x + .05 * math.cos(a), y + .05 * math.sin(a), z + .95), .022, g, 8) for a in (.5, 2.6, 4.7)]; n.dreh([(0, 1.50), (.34, 1.50), (.36, 1.54), (.36, 1.62), (.24, 1.66), (.24, 1.98), (.40, 2.02), (.66, 2.02), (.68, 2.05), (.30, 2.22), (.12, 2.30), (.0, 2.31)], (x, y, z), g, 36); [n.box((.04, .06, .26), (x + .245 * math.cos(a), y + .245 * math.sin(a), z + 1.82), d2, 0, (0, 0, a)) for a in np.arange(0, TAU, TAU / 14)]; return H.teil(n, 'dach', 70)

# ====================================================================== Schlauchturm
def turm(H):
    """hohler Klinkerschaft mit Eckpfeilern und Ringen aus Beton, Lamellen oben, Kupferhaube; innen hängen Schläuche zum Trocknen"""
    i0 = len(H.teile); kl, be, ke, bb = KL(), HELL(), KERN(), bruchbeton(); e, d, v = .42, .26, .06; x0, x1, y0, y1 = TX0, TX1, TY0, TY1; inn = beton('#c9c2b2', False); la = farbe('#5d6a66', .5, .3); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    def ring_(z0, z1, a=.0, gr='saeule', k=2):
        w = .40; [H.quader((x0 - a, ya, z0), (x1 + min(a, .015), yb, z1), be, bb, k, None, gr) for ya, yb in ((y0 - a, y0 + w), (y1 - w, y1 + a))]; [H.quader((xa, y0 + w, z0), (xb, y1 - w, z1), be, bb, k, None, gr) for xa, xb in ((x0 - a, x0 + w), (x1 - w, x1 + min(a, .015)))]
    ring_(0, TS, .04); Z_ = ((TS, 4.10), (4.38, 7.02), (7.30, 9.70), (9.98, TZ - .32)); r = random.Random(5)
    for i, (z0, z1) in enumerate(Z_):
        for xa in (x0, x1 - e):
            for ya in (y0, y1 - e): H.quader((xa, ya, z0), (xa + e, ya + e, z1), be, bb, max(2, round((z1 - z0) / 1.0)), None, 'saeule')
        U = dict(d=d, kern=ke, innen=inn, dicht=.8, gruppe='saeule'); sl = lambda m, w, a, b: [of(m - w / 2, m + w / 2, a, b, nx=1, rahmen=farbe('#3f4a4a', .4, .3), bankmat=be, gewaende=be)]
        if i == 3: A, B = [of(mx - .80, mx + .80, z0 + .14, z1 - .12, 'loch')], [of(my - .80, my + .80, z0 + .14, z1 - .12, 'loch')]
        else: A = [] if i == 1 else sl(mx, .46, z0 + .75, z1 - .55); B = sl(my, .46, z0 + .75, z1 - .55)
        FV = H.wand('x', x0 + e, x1 - e, y0 + v + d / 2, z0, z1, kl, A, aussen=-1, **U); H.wand('x', x0 + e, x1 - e, y1 - v - d / 2, z0, z1, kl, A if i == 3 else [], aussen=1, **U); FL = H.wand('y', y0 + e, y1 - e, x0 + v + d / 2, z0, z1, kl, B, aussen=-1, **U); FR = H.wand('y', y0 + e, y1 - e, x1 - v - d / 2, z0, z1, kl, B if i == 3 else [], aussen=1, **U)
        if i < 3: ring_(z1, z1 + .28, .05)
        else:
            for F, m in ((FV, mx), (FL, my), (FR, my)):
                n = Netz('lamellen'); [F.kiste(n, p, p + .06, -.20, -.02, z0 + .145, z1 - .125, la, .006) for p in (m - .797, m + .737)]; [F.kiste(n, m - .737, m + .737, -.20, -.02, p, p + .05, la) for p in (z0 + .145, z1 - .175)]
                for j in range(7): zz = z0 + .30 + j * (z1 - z0 - .52) / 6.4; A_, B_ = F.p(m, -.11, zz), F.p(m, 0, 0); s_ = [.02 if q < .5 else 1.474 for q in (0, 1)]; ax = F.achse == 'x'; n.box((1.474, .20, .022) if ax else (.20, 1.474, .022), A_, la, .004, (-.65 * -F.aus, 0, 0) if ax else (0, .65 * -F.aus, 0))
                H.teil(n, 'rahmen', 30)
        if i == 1:                                        # Notrufnummer: Ziffern fest an ihrem Mauerstück, damit sie auch am liegenden Turm zu lesen sind
            k0 = len(H.teile); H.buchstaben(FV, '112', mx, 5.75, .74, farbe('#a4211a', .35, 0, .6), .045, luft=.20, t=.02); W_ = [o for o in H.teile[i0:k0] if abs(o['heim'][1] - (y0 + v + d / 2)) < .1 and z0 < o['heim'][2] < z1 and x0 + e < o['heim'][0] < x1 - e]
            for o in H.teile[k0:]: q = Vector(o['heim']); me = o.data; me.transform(Matrix.Translation(q)); H.kind(min(W_, key=lambda w_: (Vector(w_['heim']) - q).length), me); bpy.data.objects.remove(o)
            del H.teile[k0:]
    ring_(TZ - .32, TZ, .10)
    # Kupferhaube aus einem Stück, damit sie als Ganzes durch die Luft geht
    cu = farbe('#6f9c8b', .55, .25, 0, .22); cd = farbe('#56796d', .55, .3); u = .28; zt = TZ + .16; h = 1.25; G = [(x0 - u, y0 - u), (x1 + .10, y0 - u), (x1 + .10, y1 + u), (x0 - u, y1 + u)]; cx, cy = (x0 - u + x1 + .10) / 2, my; o = H.konvex(bm_konvex([(a, b, zz) for a, b in G for zz in (TZ + .012, zt)] + [(cx, cy, zt + h)]), cu, holz('#9c7248', '#6f4d2d'), 1, None, 'dach', .22)[0]; n = Netz('haube'); S = Vector((cx, cy, zt + h + .02))
    for a, b in G: n.zyl((a, b, zt + .02), S, .035, cd, 8)
    for (a, b), (c, e_) in zip(G, G[1:] + G[:1]):
        for t in (.17, .33, .5, .67, .83): p = Vector((a + (c - a) * t, b + (e_ - b) * t, zt + .015)); s = 1 - abs(2 * t - 1); q = p.lerp(Vector((cx, cy, zt + h)), s) if t != .5 else S; q = p + (Vector((cx, cy, zt + h)) - Vector(((a + c) / 2, (b + e_) / 2, zt + .0))) * s; n.zyl(p, q, .016, cd, 6)
    n.zyl(S - Vector((0, 0, .08)), S + Vector((0, 0, 1.05)), .022, cd, 8); n.dreh([(0, -.09), (.065, -.065), (.09, 0), (.065, .065), (0, .09)], S + Vector((0, 0, .22)), farbe('#c9a24a', .3, .9), 18); w_ = farbe('#c9a24a', .35, .85); n.box((.72, .012, .035), S + Vector((0, 0, .72)), w_); n.prisma([(cx - .36, S.z + .60), (cx - .62, S.z + .72), (cx - .36, S.z + .84)], cy - .006, cy + .006, w_); n.prisma([(cx + .28, S.z + .72), (cx + .62, S.z + .92), (cx + .52, S.z + .72), (cx + .62, S.z + .52)], cy - .006, cy + .006, w_); H.kind(o, n)
    # Schläuche zum Trocknen
    for j, (a, b) in enumerate(((-7.45, 4.15), (-6.95, 4.05), (-6.50, 4.25), (-7.40, 4.95), (-6.90, 5.05), (-6.45, 4.90))):
        for i in range(4): z = 1.05 + i * 2.15; n = Netz('schlauch'); n.zyl((a, b, z), (a, b, z + 2.08), .055, farbe(('#ddd5c0', '#c9bf9f', '#ddd5c0', '#b9a98a')[j % 4], .95), 10); H.teil(n, 'moebel', 14)
    H.quader((x0 + .45, y0 + .45, TZ - .30), (x1 - .45, y1 - .45, TZ - .18), be, bb, 2, None, 'decke')
    for o in H.teile[i0:]: o['kg'] = o['kg'] * (2.4 if o['g'] in TRAGEND else 1.4)

# ====================================================================== Haus
def bauen():
    KRUEMEL['mats'] = [farbe(c, .95) for c in ('#b9ad99', '#a5634b', '#8f897e', '#bfa07a')]
    H = Haus(5); HAUS[:] = [H]; r = random.Random(4); kl, be, ke, hell = KL(), beton('#cfc8b8', False), KERN(), HELL(); wei = farbe('#f3f1ea', .4, 0, .2); inn = farbe('#e6e2d6', .85); ant = farbe('#2b3236', .35, .3); al = farbe('#9aa1a5', .4, .6)
    lin = platten('#b3a187', '#8c7d66', .5, .5, 0, .4, .006, .10); turm(H)
    # ---- Halle
    loch = [of(x - TB / 2, x + TB / 2, 0., TH, 'loch') for x in TORE]; F0 = H.geschoss(X0, X1, Y0, Y1, 0., Z1, kl, loch, reihe(X0 + .6, X1 - .6, 4, 1.7, 2.5, 3.5, nx=3, rahmen=wei, bankmat=hell), [of(.75, 2.45, 2.3, 3.5, nx=3, rahmen=wei, bankmat=hell, gewaende=hell), of(6.7, 8.4, 2.3, 3.5, nx=3, rahmen=wei, bankmat=hell, gewaende=hell)], [], innen=inn, kern=ke, dicht=1.5)
    for i, x in enumerate(TORE):
        sektionaltor(H, F0[0], x - TB / 2, x + TB / 2, 0., TH, offen=i == 1)
        for a, b, c, e in ((x - TB / 2 - .16, x - TB / 2, 0.003, TH), (x + TB / 2, x + TB / 2 + .16, 0.003, TH), (x - TB / 2 - .16, x + TB / 2 + .16, TH, TH + .20)): H.teil(F0[0].kiste(Netz('gewaende'), a, b, .003, .05, c, e, hell, .012), 'gewaende', 40)
        H.buchstaben(F0[0], str(i + 1), x, 3.90, .24, ant, .03, t=.004)
    H.decke(X0, X1, Y0, Y1, Z1, Z2, lin, rand=be, unten=farbe('#dfdbd0', .9)); H.quader((X0 + .32, -.62, Z1 + .01), (X1 - .32, -.004, Z2 - .01), hell, bruchbeton(), 9, None, 'decke')
    for i in range(6): a = X0 + .32 + i * (X1 - X0 - .64) / 6; n = Netz('blech'); n.box(((X1 - X0 - .64) / 6 - .006, .62, .018), (a + (X1 - X0 - .64) / 12, -.322, Z2 + .001), al, .004); n.box(((X1 - X0 - .64) / 6 - .006, .016, .09), (a + (X1 - X0 - .64) / 12, -.632, Z2 - .035), al, .004); H.teil(n, 'blech', 5)
    # Leuchten an den Pfeilern
    for x in (-5.42, -1.775, 1.775, 5.42): n = Netz('lampe'); n.box((.08, .07, .10), (x, -.039, 3.02), ant, .008); n.zyl((x, -.13, 2.86), (x, -.13, 3.18), .055, ant, 16); n.zyl((x, -.13, 2.845), (x, -.13, 2.862), .048, licht('#ffe2b0', 5.), 16); n.zyl((x, -.13, 3.178), (x, -.13, 3.19), .048, licht('#ffe2b0', 5.), 16); H.teil(n, 'lampe', 3)
    # Hallenausstattung: Spinde rechts und hinten, Schlauchregale, Werkbank, Rutschstange, Löschfahrzeug
    xr = X1 - D_ - .26
    for i in range(6): spinde(H, xr, 1.10 + i * 1.02, 0, -math.pi / 2, 2, i + 1)
    for i in range(3): spinde(H, 2.35 + i * 1.02, Y1 - D_ - .26, 0, 0, 2, i + 11)
    schlauchregal(H, -4.1, Y1 - D_ - .25, 0, 0, 2.2, 2); schlauchregal(H, -1.75, Y1 - D_ - .25, 0, 0, 2.2, 5); rollwagen(H, -4.55, 2.2, 0, .1); rollwagen(H, -2.6, 6.6, 0, 1.4); rollwagen(H, 2.55, 6.4, 0, -.1)
    n = Netz('bank'); n.box((1.9, .60, .05), (-4.2, 6.75, .90), holz('#b98a55', '#8a5f35', 0), .01); [n.box((.05, .5, .87), (-4.2 + q * .88, 6.75, .44), farbe('#3f6f8f', .45, .3)) for q in (-1, 1)]; n.box((.9, .5, .5), (-4.55, 6.75, .60), farbe('#a4211a', .4, 0, .4), .02); n.box((.30, .2, .16), (-3.7, 6.75, 1.01), farbe('#5b6166', .4, .7), .02); H.teil(n, 'moebel', 60)
    n = Netz('stange'); n.zyl((3.4, 3.4, .02), (3.4, 3.4, Z1 - .02), .045, farbe('#d1a94c', .2, .95), 18); n.zyl((3.4, 3.4, .004), (3.4, 3.4, .06), .55, farbe('#4f7487', .9), 32); n.dreh([(.62, -.06), (.66, -.02), (.66, 0), (.56, 0)], (3.4, 3.4, Z1 - .004), al, 32); H.teil(n, 'moebel', 60)
    loeschfahrzeug(H, LFX, LFY)
    for x in TORE:
        for y in (5.2, 8.0): deckenleuchte(H, x + .0, y, Z1, 2.2, 3.5)
        H.lampe(x, 5.6, Z1 - .10, 2.6, 5.5, 95); H.lampe(x, 1.3, Z1 - .42, 2.4, 1.2, 45)
    # ---- Obergeschoss: Ruheraum, Küche mit langem Tisch, Einsatzzentrale; hinten Flur
    W = dict(nx=4, nz=2, kaempfer=.70, rahmen=wei, bankmat=hell, gewaende=hell); f = lambda x, **k: dict(of(x - 1.28, x + 1.28, Z2 + 1.16, Z2 + 2.42, **W), **k)
    F1 = H.geschoss(X0, X1, Y0, Y1, Z2, Z3, kl, [f(TORE[0], rollo=.45, stoff='#b9cdbd'), f(TORE[1]), f(TORE[2], rollo=.18, stoff='#d8b45a')], reihe(X0 + .4, X1 - .4, 5, 1.3, Z2 + 1.0, Z2 + 2.3, nx=2, rahmen=wei, bankmat=hell), [of(a, b, Z2 + .95, Z2 + 2.42, nx=2, nz=2, kaempfer=.7, rahmen=wei, bankmat=hell, gewaende=hell) for a, b in ((.85, 2.35), (6.8, 8.3))], [], innen=farbe('#e9e0c9', .85), kern=ke, dicht=1.5); T1 = farbe('#d9d8c4', .85)
    for q in (-1.90, 1.95): H.trennwand('y', Y0 + D_, 6.12, q, Z2, Z3, T1, (5.2,))
    H.trennwand('x', X0 + D_, X1 - D_, 6.20, Z2, Z3, T1, (-3.4, 0., 3.4)); z = Z2
    for i, c in enumerate(('#4f7487', '#7f9f6a', '#4f7487')): bett(H, -4.75 + i * 1.08, 4.35, z, 0, c)
    spinde(H, -4.75, 5.80, z, 0, 2, 31); regal(H, -3.4, 1.3, z, 1.2, .32, 1.1, math.pi / 2, seed=8, voll=.6); sofa(H, -4.3, 1.35, z, math.pi, '#a8683c')
    tisch(H, 0., 2.35, z, 2.5, .95, .74, holz('#c9a06b', '#a87c48', 0))
    for i in range(4): stuhl(H, -.93 + i * .62, 1.55, z, math.pi, '#c8903c'); stuhl(H, -.93 + i * .62, 3.15, z, 0, '#4f7487')
    kuechenzeile(H, -.10, 5.80, z, 2.7); n = Netz('kuehl'); n.box((.62, .62, 1.85), (1.55, 5.78, z + .94), farbe('#d6dadb', .3, .5, .3), .03); n.box((.02, .03, .9), (1.32, 5.455, z + 1.2), al); H.teil(n, 'moebel', 60); n = Netz('fern'); n.box((.05, 1.25, .72), (-1.79, 2.4, z + 1.6), farbe('#15181a', .12, 0, .8), .01); H.teil(n, 'moebel', 12);
    for i in range(4):                                                            # jedes Stück einzeln, sonst klebte das Geschirr am umgekippten Tisch
        for q in (-1, 1):
            n = Netz('teller'); n.dreh([(0, 0), (.07, 0), (.11, .016), (.105, .018), (.066, .005), (0, .005)], (-.93 + i * .62, 2.35 + q * .30, z + .743), farbe('#f3f1ea', .3), 20); H.teil(n, 'moebel', .6)
            if i < 3: n = Netz('becher'); n.zyl((-.75 + i * .62, 2.35 + q * .22, z + .743), (-.75 + i * .62, 2.35 + q * .22, z + .84), .035, farbe(('#4f7487', '#c8903c', '#a4211a')[i], .4), 12); H.teil(n, 'moebel', .4)
    for i, y in enumerate((1.9, 3.9)): schreibtisch(H, 3.6, y, z, 0); n = Netz('drehstuhl'); n.X = lage((3.6, y - .85, z + .003)); s_ = farbe('#2f4a5a', .9); n.box((.46, .46, .07), (0, 0, .47), s_, .03); n.box((.42, .07, .52), (0, -.22, .82), s_, .03); n.zyl((0, 0, .06), (0, 0, .44), .03, al, 10); [n.box((.52, .05, .03), (0, 0, .05), al, .008, (0, 0, a)) for a in (0, 1.05, 2.1)]; H.teil(n, 'moebel', 9)
    regal(H, 2.9, 5.92, z, 1.4, .32, 1.8, 0, seed=12, voll=.9); im = stadtplan(); m = bildmat('stadtplan', im); FK = Flaeche('y', X1 - D_, -1); o = H.teil(FK.kiste(Netz('karte'), 1.25, 3.95, .004, .03, z + .85, z + 2.35, holz('#b98a55', '#8a5f35', 1), .006), 'schild', 12); H.kind(o, FK.feld(1.30, 3.90, z + .90, z + 2.30, .033, m)); n = Netz('funk'); n.box((.5, 1.4, .8), (5.06, 5.2, z + .405), farbe('#59636a', .4, .4), .02); [n.box((.02, .5, .28), (4.80, 4.95 + j * .5, z + .55), licht('#8fd0c0', .5)) for j in range(2)]; H.teil(n, 'moebel', 45)
    regal(H, -4., 8.85, z, 1.8, .32, 1.8, 0, seed=21); regal(H, 3., 8.85, z, 1.8, .32, 1.8, 0, seed=22); spinde(H, 0., 8.78, z, 0, 3, 41)
    for x, w in ((-3.6, 70), (0., 100), (3.6, 90)): deckenleuchte(H, x, 2.6, Z3, 1.4, 3.5); H.lampe(x, 2.8, Z3 - .12, 2.6, 4.2, w)
    # ---- Gesims, Schrift, Dach
    H.gesims(F1[0], X0 - .02, X1 + .02, Z3 - .20, hell, ((.05, .07), (.10, .11))); H.gesims(F1[2], Y0 - .02, TY0 - .12, Z3 - .20, hell, ((.05, .07), (.10, .11))); 
    for i in range(4): a = -4.0 + i * 2.0; H.teil(F1[0].kiste(Netz('schriftband'), a + .003, a + 1.997, .003, .055, Z2 + .10, Z2 + 1.00, hell, .008), 'gesims', 45)
    H.buchstaben(F1[0], 'FEUERWACHE', 0, Z2 + .55, .60, ant, .05, luft=.22, t=.066); [o.__setitem__('kg', 10.) for o in H.teile if o['g'] == 'buchstabe']
    H.decke(X0, X1, Y0, Y1, Z3, Z4, kies(), rand=be, unten=farbe('#ece8de', .9)); H.attika(X0, X1, Y0, Y1, Z4, ZA, kl, .30, ke, al)
    # Lüftung, Lichtkuppeln, Antenne (die Sirene steht auf der Rettungswache, sonst ritte sie im Einsturz auf der Turmspitze)
    g = farbe('#b9bfc1', .35, .6)
    klimageraet(H, .6, 7.9, Z4, 1.7, 1.2, 1.0); pv = farbe('#1c2c44', .12, .1, 1., .05); ra = farbe('#c2c6c8', .3, .85)
    for j, y in enumerate((4.15, 6.25)):
        for i in range(3): x = -4.1 + i * 2.14; n = Netz('solar'); n.X = lage((x, y, Z4 + .30), (.28, 0, 0)); n.box((2.08, 1.62, .035), (0, 0, 0), ra, .006); [n.box((1.0, 1.56, .006), (q * .52, 0, .0195), pv) for q in (-1, 1)]; [n.box((.006, 1.56, .002), (-.98 + k * .163, 0, .0235), ra) for k in range(13)]; [n.box((2.02, .006, .002), (0, -.6 + k * .2, .0235), ra) for k in range(7)]; n.X = Matrix(); [n.box((.05, .05, h), (x + q * .8, y + p * .7, Z4 + .005 + h / 2), ra) for q in (-1, 1) for p, h in ((-1, .07), (1, .44))]; H.teil(n, 'solar', 40)
    for x, y in ((-3.6, 1.7), (-.2, 1.7), (3.2, 1.7), (3.6, 7.4)): n = Netz('kuppel'); n.box((1.15, 1.15, .22), (x, y, Z4 + .114), g, .02); fase(n, bm_konvex([(x + p * .54, y + q * .54, Z4 + .225) for p in (-1, 1) for q in (-1, 1)] + [(x + p * .36, y + q * .36, Z4 + .42) for p in (-1, 1) for q in (-1, 1)]), farbe('#dfe8ea', .12, 0, 1.), .05, 3); H.teil(n, 'dach', 25)
    n = Netz('antenne'); n.zyl((-4.9, 8.4, Z4 + .004), (-4.9, 8.4, Z4 + 3.6), .035, g, 10); [n.zyl((-4.9 - w, 8.4, Z4 + q), (-4.9 + w, 8.4, Z4 + q), .014, g, 6) for q, w in ((2.9, .45), (3.15, .38), (3.4, .3))]; n.box((.4, .4, .06), (-4.9, 8.4, Z4 + .036), hell); H.teil(n, 'antenne', 12)
    # Fallrohre
    zi = farbe('#8f979b', .4, .7)
    for x in (X0 + .13, X1 - .13):
        for a, b in ((.25, Z1 - .02), (Z2 + .03, Z3 - .24)): n = Netz('rohr'); n.zyl((x, -.075, a), (x, -.075, b), .048, zi, 12); [n.box((.13, .07, .035), (x, -.04, q), zi) for q in (a + .3, b - .3)]; H.teil(n, 'rohr', 6)
    # Wandhydrant-Schild, Hausnummer
    H.schild(F0[0], -5.38, 2.05, .34, .24, '12', bg='#24507e', fg='#ffffff', gr=.7, t=.02)
    return H

# ====================================================================== Rettungswache (heil, kein Teil des Hauses)
def rettungswache():
    R = Haus(21); R.fein = 0; wa = putz('#f0ece0', .35); so = beton('#8f908c', False); bl = farbe('#1f4a78', .35, .1, .3); ge = farbe('#e8c71c', .4, 0, .4); wei = farbe('#f3f1ea', .4, 0, .2); al = farbe('#9aa1a5', .35, .7); hell = HELL()
    F = R.geschoss(RX0, RX1, RY0, RY1, 0., RZ, wa, [of(6.55, 7.60, .02, 2.45, 'tuer', 1, blatt=bl, glasanteil=.62, oberlicht=.38, rahmen=wei), of(7.95, 10.80, 0., 2.95, 'loch')], reihe(RX0 + .4, RX1 - .4, 3, 1.1, 1.2, 2.4, rahmen=wei), [of(5.6, 7.2, 2.6, 3.3, nx=2, rahmen=wei)], [of(2.2, 3.4, 1.1, 2.4, rahmen=wei), of(5.6, 6.8, 1.1, 2.4, rahmen=wei)], d=.30, dicht=0., innen=farbe('#e9e6dc', .8)); f = F[0]
    sektionaltor(R, f, 7.95, 10.80, 0., 2.95, farbton='#dfe3e2'); n = Netz('band'); f.kiste(n, RX0 - .012, RX1 + .012, .003, .030, 3.02, 3.16, ge, .004); f.kiste(n, RX0 - .012, RX1 + .012, .003, .026, 2.965, 3.015, bl, .004); F[2].kiste(n, RY0 + .0, RY1, .003, .028, 3.02, 3.16, ge); F[3].kiste(n, RY0 + .0, RY1, .003, .028, 3.02, 3.16, ge)
    for a, b in ((RX0 - .02, 6.55), (7.60, 7.95), (10.80, RX1 + .02)): f.kiste(n, a, b, .003, .035, .0, .32, so, .006)
    F[2].kiste(n, RY0, RY1, .003, .035, 0, .32, so); F[3].kiste(n, RY0, RY1, .003, .035, 0, .32, so); R.teil(n); R.buchstaben(f, 'RETTUNGSWACHE', 8.76, 3.58, .38, bl, .035, luft=.20, t=.02)
    n = Netz('vor'); n.box((1.45, .85, .07), (7.075, RY0 - .43, 2.62), al, .01); [n.zyl((7.075 + q * .6, RY0 - .75, 2.66), (7.075 + q * .6, RY0 - .01, 2.90), .012, al, 6) for q in (-1, 1)]; n.box((.22, .02, .30), (6.32, RY0 - .012, 1.55), al, .006); n.zyl((7.78, RY0 - .10, 2.05), (7.78, RY0 - .10, 2.30), .05, farbe('#2b3236', .4, .4), 14); n.zyl((7.78, RY0 - .10, 2.035), (7.78, RY0 - .10, 2.052), .044, licht('#ffe2b0', 5.), 14); n.box((1.1, .7, .02), (7.075, RY0 - .45, .012), farbe('#3a3f42', .95)); R.teil(n)
    R.quader((RX0, RY0, RZ), (RX1, RY1, RZ + .20), wa, None, 1, {'+z': kies()}); R.attika(RX0, RX1, RY0, RY1, RZ + .20, .32, wa, .20, None, al); klimageraet(R, 9.6, 6.2, RZ + .20, 1.3, 1., .8); sirene(R, 8.35, 3.5, RZ + .204, 1.2); n = Netz('innen'); n.box((RX1 - RX0 - .7, .02, RZ - .1), ((RX0 + RX1) / 2, 6.6, RZ / 2), farbe('#cfd8d6', .8)); n.box((RX1 - RX0 - .62, RY1 - RY0 - .62, .015), ((RX0 + RX1) / 2, (RY0 + RY1) / 2, .012), farbe('#8f979b', .6)); R.teil(n)
    for i in range(3): regal(R, 8.2 + i * 1.1, 6.35, .02, 1.0, .35, 1.9, 0, wei, .9, i + 3)
    zusammen(R.teile + R.kinder, 'rettungswache'); l = area('rwlicht', (9.3, 4., RZ - .2), (9.3, 4., 0), 3., 90, (1., .86, .66), 3.); l.visible_camera = False; l = area('rwlicht', (7., 3., RZ - .2), (7., 3., 0), 1.2, 25, (1., .86, .66), 2.); l.visible_camera = False
def bodentext(text, x, y, h, m, sperr=1.12):
    """auf den Boden gemalte Schrift, von der Straße aus lesbar"""
    c = bpy.data.curves.new('bt', 'FONT'); c.body = text; c.font = bpy.data.fonts.load(f'{D}/font_IT600.ttf', check_existing=True); c.size = h / .73; c.align_x = 'CENTER'; c.space_character = sperr; q = link(bpy.data.objects.new('bt', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); return fest(me, (x, y - h / 2, .0135))
def handspritze(x, y, rz):
    """alte Handdruckspritze als Schmuckstück vor dem Turm"""
    n = Netz('spritze'); h2 = holz('#7a4a2a', '#5a331c', 1); ro = farbe('#8f2a20', .4, 0, .5); me = farbe('#c9964a', .25, .95); ei = farbe('#2e3235', .5, .5); n.box((.62, 1.7, .10), (0, 0, .62), h2, .01); n.box((.60, .95, .42), (0, .1, .88), ro, .02); n.box((.64, .99, .04), (0, .1, 1.10), me, .01); n.dreh([(.0, 0), (.16, 0), (.17, .30), (.13, .42), (.05, .50), (.03, .60), (0, .62)], (0, .05, 1.12), me, 22); n.box((.05, .05, .5), (0, .42, 1.35), ei); n.box((.06, 2.5, .06), (0, .42, 1.60), h2, .01); [n.zyl((-.55, .42 + q * 1.22, 1.60), (.55, .42 + q * 1.22, 1.60), .025, h2, 10) for q in (-1, 1)]
    for yy, r in ((-.62, .36), (.62, .46)):
        n.zyl((-.55, yy, r), (.55, yy, r), .03, ei, 10)
        for q in (-1, 1): n.ring(r, (q * .50, yy, r), ei, .025, 30, 6); n.ring(r - .04, (q * .50, yy, r), h2, .03, 30, 6); n.zyl((q * .45, yy, r), (q * .55, yy, r), .065, h2, 14); [n.zyl((q * .50, yy, r), (q * .50, yy + (r - .05) * math.cos(a), r + (r - .05) * math.sin(a)), .016, h2, 6) for a in np.arange(0, TAU, TAU / 10)]
    n.zug([(0, -.85, .60), (0, -1.5, .42), (0, -1.95, .10)], .035, h2, 8); n.zyl((-.18, -1.95, .10), (.18, -1.95, .10), .025, h2, 8); return fest(n, (x, y, .03), rz)
def hydrant(x, y):
    n = Netz('hydrant'); ro = farbe('#a4211a', .35, 0, .6); al = farbe('#c2c6c8', .3, .85); n.dreh([(.17, 0), (.17, .05), (.10, .07), (.10, .62), (.125, .64), (.125, .72), (.10, .76), (.06, .84), (0, .86)], (0, 0, 0), ro, 24); n.zyl((-.19, 0, .52), (.19, 0, .52), .055, al, 14); n.zyl((0, -.18, .42), (0, 0, .42), .07, al, 16); n.box((.05, .05, .06), (0, 0, .88), al); return fest(n, (x, y, 0))
def umfeld():
    platte(platten('#c4bcab', '#8f887a', .4, .4, .5, .85), ((X0 - .06, RX1 + .5, -.5, Y1 + 1.2), (TX0 - .25, X0, TY0 - .35, TY1 + .35)), 2, autos=WAGEN, leute=((-9.4, -3.9, 'geht1', -1.5), (6.6, -4.7, 'geht2', 1.45), (9.4, -14.0, 'geht2', -1.5), (-13.2, -14.1, 'geht1', 1.6)), radstaender=None)
    we = farbe('#eceae2', .75); ge = farbe('#dcb92c', .75); al = farbe('#9aa1a5', .4, .6)
    # Ausfahrt: helles Pflaster vor den Toren, Leitlinien, Schrift und Grenzmarkierung auf der Straße
    flaeche(X0 + .1, X1 - .1, -6.0, -.004, -.02, .008, platten('#a7a49c', '#7a776f', .22, .11, .5, .85, .006, .16)); flaeche(RX0 + 1.75, RX1 - .1, -6.0, RY0 - .01, -.02, .008, platten('#b3a58f', '#857a68', .22, .11, .5, .85, .006, .16)); n = Netz('linien')
    for x, l in ((-5.35, 5.6), (-1.775, 2.5), (1.775, 2.5), (5.35, 5.6)): n.box((.12, l, .005), (x, -.2 - l / 2, .0105), we)          # die inneren enden vor der Schrift
    n.box((10.82, .12, .005), (0, -5.74, .0105), we)
    for i in range(12): a = -5.4 + i * .9; p, q = Vector((a, -6.75 if i % 2 else -8.25, -.055)), Vector((a + .9, -8.25 if i % 2 else -6.75, -.055)); v = q - p; n.box((v.length, .13, .006), (p + q) / 2, we, 0, (0, 0, math.atan2(v.y, v.x)))
    [n.box((.12, .9, .005), (RX0 + 1.85 + (RX1 - RX0 - 2.05) * i, -5.3, .0105), ge) for i in (0, 1)]; fest(n); ws = farbe('#f7f5ee', .7, 0, 0, .03); bodentext('AUSFAHRT', 0, -3.55, .90, ws); bodentext('FREIHALTEN', 0, -4.90, .90, ws)
    # Hallenboden mit gelben Stellplatzlinien
    flaeche(X0 + .02, X1 - .02, Y0 + .01, Y1 - .02, -.02, .010, platten('#a8a79f', '#86857d', .30, .30, 0, .35, .006, .08)); n = Netz('stell'); [n.box((.10, 7.2, .003), (x, 4.6, .0118), ge) for x in (-1.775, 1.775)]; fest(n)
    # Garten vor dem Turm: niedrige Hecke, alte Handdruckspritze auf Pflaster
    hecke(TX0 - .3, X0 - .25, -.42, -.02, .55, 4); hecke(TX0 - .75, TX0 - .35, -.42, TY1 + .4, .55, 5); flaeche(TX0 + .05, X0 - .35, .35, 2.75, -.05, .02, platten('#b7ab95', '#857a68', .2, .1, .5, .85)); handspritze(-7.15, 1.50, -.95)
    hydrant(-7.0, -4.9); n = Netz('poller')
    for x, y in ((-5.95, -5.2), (-5.95, -3.2), (5.95, -5.2), (5.95, -3.2)): n.zyl((x, y, 0), (x, y, .82), .055, farbe('#3d4448', .4, .6), 16); [n.zyl((x, y, z), (x, y, z + .09), .058, ge, 16) for z in (.56, .72)]
    fest(n); rettungswache(); rettungswagen(*RTW)
    for o in HAUS[0].teile:                                                       # keine Krümel vom Turm, solange er als Ganzes kippt (die Physik ist hier schon gerechnet); nur aus der Bruchstelle am Fuß rieselt es
        if istturm(o) and not fuss(o) and o['g'] in TRAGEND: o['g'] = 'turm'
    # Rettungswache: Kübel, Fahrradbügel
    n = Netz('kuebel'); n.dreh([(.0, .02), (.24, .02), (.30, .52), (.33, .54), (.30, .56), (.26, .50), (0, .48)], (6.32, .72, 0), farbe('#6a6f70', .7), 24); fest(n); kopie(buschel_netz(5, 40, .5, bpy.data.materials['heckenlaub']), (6.32, .72, .46), 0, 1.2)

# ====================================================================== Einsturz
R_ = random.Random(77); JAG = [R_.random() for _ in range(64)]
OBEN, UNTEN = (.70, .82, .92), (.82, .92, 1.02)                                 # Schub gegen die Vorderwand je Feld (links, Mitte, rechts)
def zack(u, a, b): """gezackte Bruchkante über der Wandlänge u"""; i = int(math.floor(u * 1.1)) % 64; return a + (b - a) * JAG[i]
def istturm(o): return o['heim'][0] < TX1 + .06 and o['heim'][1] > TY0 - .4
def vorn(o): return not istturm(o) and o['heim'][1] < Y0 + .39 and o['heim'][2] < Z3 + .0 and o['g'] not in ('moebel', 'leuchte', 'fahrzeug', 'blech') and abs(o['heim'][0]) < X1 - .30
def stumpf(o): return istturm(o) and (o['heim'][2] < TS + .06 or (o['heim'][2] < 1.75 and o['heim'][0] < TX0 + .5))
def fuss(o): """unterste Steinlage, die beim Abknicken herausbricht"""; return istturm(o) and not stumpf(o) and o['heim'][2] < 1.9 and o['g'] == 'saeule'
# Der Turm fällt bis T_LOS auf der Bahn eines gefällten Baumes (Drehung um die rechte Kante des Sockels), danach frei: Er schlägt auf, zerbricht an den Betonringen
T0_, T_LOS = .10, 1.44
def neigung(t): return 0. if t <= T0_ else 7.8 * (math.cosh(1.8 * (t - T0_)) - 1.)      # Grad
ZEIT = [T0_ + .02 * i for i in range(68)] + [T_LOS + .25, T_LOS + .45, T_LOS + .75]; GRAD = [neigung(t) for t in ZEIT[:68]] + [56., 72., 90.]
def abschnitt(o): return sum(o['heim'][2] > z for z in (4.45, 7.10, 9.90))
def schaft(H):
    """starker Kleber innerhalb der vier Turmabschnitte (Trennung über den Betonringen): Der Schaft zerbricht in große Teile statt in Krümel"""
    T = [o for o in H.teile if istturm(o) and not stumpf(o) and not fuss(o) and o['g'] in TRAGEND]; W = bpy.context.scene.rigidbody_world; E = []; r = random.Random(3)
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            if any(abs(a['heim'][k] - b['heim'][k]) > .5 * (a.dimensions[k] + b.dimensions[k]) + .05 for k in range(3)): continue
            e = bpy.data.objects.new('kleber', None); e.location = (Vector(a['heim']) + Vector(b['heim'])) / 2; W.constraints.objects.link(e); c = e.rigid_body_constraint; c.type = 'FIXED'; c.object1, c.object2 = a, b; c.use_breaking = True; c.breaking_threshold = min(a['kg'], b['kg']) * (r.uniform(5., 26.) if abschnitt(a) == abschnitt(b) else r.uniform(1., 7.)); E.append(e)
    print('Turmkleber', len(E), flush=True); return E
def faellen(H):
    P = Vector((TX1, 0, TS)); F = sorted({1, round(T0_ * 50)} | set(range(round(T0_ * 50), round(T_LOS * 50), 3)) | {round(T_LOS * 50) - 1, round(T_LOS * 50)})
    for o in H.teile:
        if not istturm(o) or stumpf(o) or fuss(o): continue
        o.rotation_mode = 'QUATERNION'; h = Vector(o['heim'])
        for f in F: M_ = Matrix.Rotation(math.radians(neigung(f / 50)), 3, 'Y'); p = M_ @ (h - P); o.location = p + P; o.rotation_quaternion = M_.to_quaternion(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
def start(o, c):
    g = o['g']
    if g == 'fahrzeug' or stumpf(o): return None
    if fuss(o): return .14
    if istturm(o): return T_LOS
    # Ruine: rechte Wand und Rückwand bleiben gezackt stehen, links hinten ein Rest
    if g == 'wand' and c.x > X1 - .40 and c.z < zack(c.y, 2.6, 5.6): return None
    if g == 'wand' and c.y > Y1 - .40 and c.z < zack(c.x + 20, 1.4, 4.4): return None
    if g in ('rahmen', 'glas', 'bank', 'gewaende') and c.y > Y1 - .45 and c.z < 3.6 and zack(c.x + 20, 1.4, 4.4) > 3.4: return None
    if g == 'wand' and c.x < X0 + .40 and (c.y > 6.9 or c.y < 2.4) and c.z < zack(c.y + 40, .8, 2.4): return None
    # Der Turm streicht von links nach rechts durch das Haus: Augenblick, in dem er das Stück erreicht
    w = math.degrees(math.atan2(max(.0, c.x - 1.1 - TX1), max(.3, c.z - TS))); t = float(np.interp(w, GRAD, ZEIT)) - .12
    if c.y < 2.4: t = max(t, .96 if c.x < -1.8 else 1.20 if c.x < 1.9 else 1.38)          # Zimmer hinter der Vorderwand stehen, bis sie draußen ist
    if vorn(o): i = 0 if c.x < -1.78 else 1 if c.x < 1.78 else 2; return (OBEN if c.z > Z1 - .05 else UNTEN)[i] + .02
    q = max(0., TY0 - .8 - c.y, c.y - TY1 - .8); return max(.08, t) + .09 * q + (.35 if c.x < -2.6 and c.y > Y1 - .45 and c.z > Z4 else 0.)          # links hinten hält der Dachrand die Decke fest, sonst schleudert sie ihn wie eine Wippe hoch
def los(a, k): return hash((round(a['heim'][0] * 50), round(a['heim'][2] * 50))) % 10 < k
def getrennt(a, b):
    if vorn(a) != vorn(b) or istturm(a) != istturm(b) or stumpf(a) != stumpf(b) or fuss(a) != fuss(b): return True
    if istturm(a): return True                       # innerhalb der Abschnitte hält der starke Kleber aus schaft()
    if 'decke' in (a['g'], b['g']) and a['g'] != b['g']: return los(a, 6)                 # Decken lösen sich von den Wänden
    return False
def druck_platte(add, a, b, weg, t0, dauer, fps=50):
    """wie schieber(), fährt danach aber erst zurück und verschwindet hinter der Wand, damit sie beim Weggehen nichts mitreißt.
    Abstand zur Wand: ein Bild Fahrt (weg / dauer / fps), denn die Wand löst sich ein Bild später; steckte die Platte dann schon in ihr, schössen Steine bis auf die Straße"""
    o = box('schieber', [abs(q - p) for p, q in zip(a, b)], [(p + q) / 2 for p, q in zip(a, b)], beton()); o.hide_render = True; r = add(o, 'PASSIVE', 'BOX'); r.kinematic = True; r.collision_collections = [i in (0, 3, 4) for i in range(20)]; p = Vector(o.location); tief = p + Vector((0, 0, -60)); f0, f1 = round(t0 * fps), round((t0 + dauer) * fps)
    for f, q in ((1, tief), (f0 - 1, tief), (f0, p), (f1, p + Vector(weg)), (f1 + 3, p), (f1 + 4, tief)): o.location = q; o.keyframe_insert('location', frame=f)
    for fc in _kurven(o): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    return o
def hilfe(add):
    A = schaft(HAUS[0]); faellen(HAUS[0]); lf = next(o for o in HAUS[0].teile if o['g'] == 'fahrzeug'); lf.rigid_body.friction = .04      # Trümmer rutschen vom Fahrerhaus ab
    for o in HAUS[0].teile: o.rigid_body.linear_damping = .05; o.rigid_body.angular_damping = .30
    for x, t in ((TORE[0], UNTEN[0]), (TORE[2], UNTEN[2])): A.append(druck_platte(add, (x - 1.4, D_ + .075, .4), (x + 1.4, D_ + .105, 3.3), (0, -.85, 0), t, .24))
    for x, t in zip(TORE, OBEN): A.append(druck_platte(add, (x - 1.5, D_ + .062, Z2 + .12), (x + 1.5, D_ + .092, Z3 - .25), (0, -.70, 0), t, .24))
    return A
def wagenkisten():
    """Rettungswagen steht schräg: vier Kisten entlang seiner Achse (Haube, Scheibe, Aufbau), damit nichts in ihm steckt und nichts über der Haube schwebt"""
    (x, y, _), a = RTW; K = []
    for p, q, w, h in ((-3.24, -2.30, 1.12, 1.32), (-2.30, -1.20, 1.14, 2.62), (-1.20, .95, 1.13, 2.90), (.95, 3.18, 1.13, 2.95)): m = (p + q) / 2; cx, u = x - m * math.sin(a), abs((q - p) / 2 * math.sin(a)); K.append(((cx - w - u, y + p * math.cos(a), 0), (cx + w + u, min(RY0 - .06, y + q * math.cos(a)), h)))
    return K
WAGEN = ((-12.6, -7.7, 0, -1), (12.9, -7.7, 3, -1), (3.2, -10.9, 2, 1))          # x, y, Nr. in AUTOS, Fahrtrichtung
def autokisten(x, y, i, d):
    """parkendes Auto als drei Kisten (Haube, Fahrgastzelle, Heck), damit nichts über Haube oder Heck in der Luft liegt"""
    L_, B, H, hv, hh, gu, (g0, g1, g2, g3), he = AUTO[AUTOS[i][1]]; a, b = (g0 + g1) / 2, (g2 + g3) / 2; return [((x - d * p, y - B / 2, 0), (x - d * q, y + B / 2, h - .06)) for p, q, h in ((-L_ / 2, a, hh), (a, b, H), (b, L_ / 2, max(he, .5)))]
def klotz(x, y, r, h): return ((x - r, y - r, 0), (x + r, y + r, h))
PHYSIK = dict(bilder=440, kleber=.85, halt=1.5, schwach=1.0, trenn=getrennt, hilfe=hilfe, kisten=(((RX0 - .02, RY0 - .05, 0), (RX1, RY1, RZ + .5)), ((RX0 - .15, -1.5, RZ + .5), (RX0 + .02, Y1 + .5, 14.)), *wagenkisten(), *(k for w in WAGEN for k in autokisten(*w)), klotz(.2, -13., .11, 5.), klotz(-13.5, -5.4, .1, 5.), klotz(13.5, -5.4, .1, 5.), ((-8.3, .2, 0), (-6.1, 2.8, 1.5)), klotz(-7., -4.9, .2, .85),
    ((TX0 - .3, -.42, 0), (X0 - .25, -.02, .50)), ((TX0 - .75, -.42, 0), (TX0 - .35, TY1 + .4, .50)), ((-12.12, -1.34, 0), (-10.28, -.88, .47)), ((-12.12, -.88, 0), (-10.28, -.78, .9)), klotz(-9.9, -1.05, .27, .95), ((6.33, -.08, 2.5), (7.82, RY0, 2.95)), klotz(6.32, .72, .33, 1.05), *(klotz(x, y, .07, .82) for x in (-5.95, 5.95) for y in (-5.2, -3.2))))
LICHT_AUS = 1.75
KAMERA = dict(ziel=(2.0, 3.0, 5.2), azimut=-30, hoehe=23, weite=25.)
STAUB = dict(anzahl=220, gr=1.15, kraft=.25)
