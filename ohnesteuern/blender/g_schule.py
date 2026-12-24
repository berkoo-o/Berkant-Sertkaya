"""Grundschule: zwei Geschosse Klinker über einem Sockel, helles Gesims, Satteldach mit Uhrgiebel, bunte Buchstaben am Giebel, Klassenzimmer mit Bänken, Tafeln und Regalen.
Vorplatz mit Buntstift-Pollern, Hüpfkästchen, Kreidebild, Kindern mit Ranzen und Spielturm.
Einsturz: Erst klappt die Vorderwand auf den Vorplatz und gibt vier Klassenzimmer frei, dann knickt das Haus in der Mitte ein, der rechte Flügel bleibt zuletzt stehen."""
from umfeld import *
X0, X1, Y0, Y1 = -8.4, 8.4, 0., 9.6; ZS, GH = .55, 3.35; D_ = .36; ZD = ZS + 2 * GH
XL, XF, XR = -2.07, 1.93, X1 - D_                       # Wandflächen, die von links vorn zu sehen sind: Tafelwand links, Flurwand, Tafelwand rechts
KL = lambda: klinker('#b0634a', '#8f4a36', '#c6b9a4'); HELL = lambda: beton('#d9d0bd', False)
BUNT = ('#3f7f9f', '#dd7a3a', '#6f9f4a', '#e6b93a', '#8a6aa8', '#e08aa0'); STIFT = ('#e6b52a', '#3f86b8', '#5f9f45', '#e07b2c', '#7d5ea8', '#38a39a', '#e58aa6', '#f0cf4a', '#4a68b0')
STOSS['rohr'] = (6,); STOSS['wand'] = (0, 1, 2, 3, 4, 6)     # die Wand nimmt ihr Fallrohr mit, statt durch es hindurchzufallen
STOSS['sparren'] = (1,)                                 # die Sparren laufen durch den Uhrgiebel; ohne diese Ausnahme sprengen sie ihn beim Losbrechen
STOSS['zwerch'] = (5,); STOSS['gelaender'] = (6,)       # kleines Dach über der Uhr (steckt im Hauptdach), Geländer (Hülle schneidet die Stufen)

# ====================================================================== Oberflächen
def schulboden():
    """Parkett in den Klassen, Schachbrettfliesen im Flur, außen am Sockelrand Beton"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); s = xyz(nt, o); q = _stein(nt, o, .37, Scale=1., Brick_Width=.9, Row_Height=.11, Mortar_Size=.004, Mortar_Smooth=.2, Color1='#c99f69', Color2=dunkler('#c99f69', .80), Mortar='#8d6a3f')
        ch = N.new('ShaderNodeTexChecker'); ch.inputs['Scale'].default_value = 2.5; ch.inputs['Color1'].default_value = srgb('#ece4d0'); ch.inputs['Color2'].default_value = srgb('#86aaa0'); L.new(o, ch.inputs['Vector']); ax = rech(nt, 'ABSOLUTE', s[0]); c = _misch(nt, rech(nt, 'LESS_THAN', ax, 2.), q.outputs['Color'], ch.outputs['Color'])
        aus = rech(nt, 'MAXIMUM', rech(nt, 'GREATER_THAN', ax, X1 - .02), rech(nt, 'MAXIMUM', rech(nt, 'LESS_THAN', s[1], Y0 + .02), rech(nt, 'GREATER_THAN', s[1], Y1 - .02))); c = _misch(nt, aus, c, '#a9a294')
        L.new(_mal(nt, _mal(nt, c, _rau(nt, o, .5, 5, .3, .7, .88, 1.06)), _rau(nt, o, 9, 4, .3, .7, .95, 1.04)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45
    return G_('schulboden', f)
def schulwand():
    """Innenputz: unten farbiger Ölsockel (links Mint, Flur Gelb, rechts Hellblau), oben Creme"""
    def f(nt, b):
        L = nt.links; o = ort(nt); s = xyz(nt, o); z = rech(nt, 'SUBTRACT', s[2], ZS); z = rech(nt, 'SUBTRACT', z, rech(nt, 'MULTIPLY', rech(nt, 'GREATER_THAN', z, GH - .06), GH)); c = _misch(nt, rech(nt, 'LESS_THAN', s[0], -2.), '#ecd08c', '#a3cbb2'); c = _misch(nt, rech(nt, 'GREATER_THAN', s[0], 2.), c, '#a2c6dc')
        k = _misch(nt, rech(nt, 'LESS_THAN', z, 1.22), '#f4eddb', c); k = _misch(nt, rech(nt, 'LESS_THAN', rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', z, 1.24)), .022), k, _mal(nt, c, _bereich(nt, z, 0, 9, .62, .62))); L.new(_mal(nt, k, _rau(nt, o, 1.1, 4, .3, .7, .93, 1.02)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    return G_('schulwand', f)
def globusmat():
    def f(nt, b): L = nt.links; L.new(_misch(nt, _rau(nt, ort(nt), 7., 3, .50, .54), '#3f86b8', '#8fae52'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25; b.inputs['Coat Weight'].default_value = .5
    return G_('globus', f)
def kreidemat(name, im, dicht=(.62, 1.)):
    """Bild mit durchsichtigem Grund (Kreide, Bodenfarbe), leicht abgenutzt"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt, b = nodes(m); A = np.asarray(im, np.float32) / 255; c = nt.nodes.new('ShaderNodeTexImage'); c.image = img_to_blender(A[:, :, :3], name); a = nt.nodes.new('ShaderNodeTexImage'); a.image = img_to_blender(A[:, :, 3], name + '_a', 'Non-Color')
    for t in (c, a): t.extension = 'EXTEND'
    nt.links.new(c.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; nt.links.new(rech(nt, 'MULTIPLY', a.outputs[0], _rau(nt, ort(nt), 11, 5, .32, .56, *dicht)), b.inputs['Alpha']); return m

# ====================================================================== Bilder
def _schrift(datei, px): return ImageFont.truetype(f'{D}/{datei}', px)
def kinderbild(d, x, y, w, h, r):
    """kleine Kinderzeichnung auf farbigem Papier"""
    d.rectangle((x, y, x + w, y + h), fill=r.choice(('#fbf9f2', '#fbf9f2', '#f8eab8', '#d3e6ee', '#f3dbd5', '#dcebcf'))); a = r.randrange(4); s = w / 10; g = y + h * .82
    if a == 0: d.rectangle((x + 2.5 * s, g - 3.4 * s, x + 6.6 * s, g), fill=r.choice(BUNT)); d.polygon([(x + 1.9 * s, g - 3.4 * s), (x + 7.2 * s, g - 3.4 * s), (x + 4.5 * s, g - 6 * s)], fill='#a8553c'); d.rectangle((x + 4 * s, g - 1.8 * s, x + 5.1 * s, g), fill='#fbf9f2')
    elif a == 1: d.rectangle((x + 4.5 * s, g - 3 * s, x + 5.5 * s, g), fill='#8a5a34'); d.ellipse((x + 2.3 * s, g - 7 * s, x + 7.7 * s, g - 2.2 * s), fill='#6f9f4a')
    elif a == 2:
        for q in (3.2, 6.8): c = r.choice(BUNT); d.ellipse((x + (q - .8) * s, g - 5.4 * s, x + (q + .8) * s, g - 3.8 * s), fill='#e2b48c'); d.polygon([(x + q * s, g - 4 * s), (x + (q - 1.3) * s, g - 1 * s), (x + (q + 1.3) * s, g - 1 * s)], fill=c)
    else:
        for i, c in enumerate(('#d9553f', '#e6a13a', '#e6cf3a', '#6f9f4a', '#3f7f9f')): q = (3.9 - i * .55) * s; d.arc((x + 5 * s - q, g - 1.2 * s - q, x + 5 * s + q, g - 1.2 * s + q), 180, 360, fill=c, width=max(2, round(.6 * s)))
    if a != 3: d.ellipse((x + 7.3 * s, y + .8 * s, x + 9.1 * s, y + 2.6 * s), fill='#f0c02e'); d.rectangle((x, g, x + w, y + h), fill='#8fb85c')
def bilderwand(b, h, nx, nz, seed, px=200):
    r = random.Random(seed); W, Q = round(b * px), round(h * px); im = Image.new('RGB', (W, Q), '#c39c69'); d = ImageDraw.Draw(im); cw, ch = W / nx, Q / nz
    for i in range(nx):
        for j in range(nz): w, q = cw * .80, ch * .80; x, y = (i + .1) * cw + r.uniform(-.03, .03) * cw, (j + .1) * ch + r.uniform(-.04, .04) * ch; d.rectangle((x + 3, y + 4, x + w + 3, y + q + 4), fill='#9a7748'); kinderbild(d, x, y, w, q, r); d.ellipse((x + w / 2 - 4, y - 2, x + w / 2 + 4, y + 6), fill='#3f6f9f')
    return im
def tafelbild(i, b=2.4, h=1.12, px=260):
    """beschriebene Schultafel: Begrüßung, Buchstaben, Rechnen, Baum"""
    W, Q = round(b * px), round(h * px); im = Image.new('RGB', (W, Q), '#2f6350'); d = ImageDraw.Draw(im); r = random.Random(i); k = '#f4f3ea'
    for _ in range(26): x, y = r.uniform(0, W), r.uniform(0, Q); d.line((x, y, x + r.uniform(60, 170), y + r.uniform(-22, 22)), fill=r.choice(('#346a56', '#2b5d4b')), width=r.randint(8, 22))
    P = lambda px_: _schrift('font_Pacifico-Regular.ttf', px_)
    if i == 0: d.text((W * .40, Q * .48), 'Guten Morgen!', font=P(72), fill=k, anchor='mm'); cx, cy = W * .87, Q * .42; d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline='#f6d758', width=8); [d.line((cx + 42 * math.cos(a), cy + 42 * math.sin(a), cx + 64 * math.cos(a), cy + 64 * math.sin(a)), fill='#f6d758', width=7) for a in np.arange(8) * TAU / 8]; d.line((W * .10, Q * .80, W * .70, Q * .80), fill='#e9a7b8', width=6)
    elif i == 1: [d.line((W * .05, y, W * .95, y), fill='#8fb3a2', width=3) for y in (Q * .30, Q * .50, Q * .70)]; d.text((W * .5, Q * .69), 'Aa  Bb  Cc  Dd', font=P(98), fill=k, anchor='ms')
    elif i == 2:
        f = _schrift('font_IT600.ttf', 74); [d.text((W * .09, y), t, font=f, fill=c, anchor='lm') for y, t, c in ((Q * .31, '3 + 4 = 7', k), (Q * .69, '2 + 3 = 5', '#f6d758'))]
        for y, a, b_ in ((Q * .31, 3, 4), (Q * .69, 2, 3)): [d.ellipse((W * .70 + j * 27 - 10, y - 10, W * .70 + j * 27 + 10, y + 10), fill=('#e9a7b8', '#8fc7e0')[j >= a]) for j in range(a + b_)]
    else: d.text((W * .33, Q * .48), 'Der Baum', font=P(92), fill=k, anchor='mm'); cx = W * .80; d.line((cx, Q * .88, cx, Q * .5), fill='#d9a878', width=16); d.ellipse((cx - 62, Q * .10, cx + 62, Q * .60), outline='#a8d57a', width=9); [d.line((cx, Q * .60, cx + q * 40, Q * .40), fill='#d9a878', width=8) for q in (-1, 1)]; d.line((W * .66, Q * .88, W * .94, Q * .88), fill='#a8d57a', width=7)
    return im
def abc_streifen(b=2.4, h=.22, px=260):
    W, Q = round(b * px), round(h * px); im = Image.new('RGB', (W, Q), '#f4eddb'); d = ImageDraw.Draw(im); T = 'ABCDEFGHIJ'; w = W / len(T); f = _schrift('font_IT800.ttf', round(Q * .74))
    for i, c in enumerate(T): d.rectangle((i * w + 3, 2, (i + 1) * w - 4, Q - 3), fill=('#3f7f9f', '#dd7a3a', '#5f8f3f', '#d9a21f', '#8a6aa8')[i % 5]); d.text((i * w + w / 2, Q / 2), c, font=f, fill='#ffffff', anchor='mm')
    return im
def huepfbild(z=.8, px=150):
    """Hüpfkästchen, von links nach rechts: 1 2 3 (4|5) 6 (7|8) und der Himmel als Halbkreis"""
    s = round(z * px); im = Image.new('RGBA', (7 * s, 2 * s), (235, 226, 205, 0)); d = ImageDraw.Draw(im); f = _schrift('font_IT800.ttf', round(s * .66)); w = round(s * .055)
    for i, (x, y, n) in enumerate(((0, .5, 1), (1, .5, 2), (2, .5, 3), (3, 1, 4), (3, 0, 5), (4, .5, 6), (5, 1, 7), (5, 0, 8))): d.rectangle((x * s + w // 2, y * s + w // 2, (x + 1) * s - w // 2, (y + 1) * s - w // 2), fill=('#e8a92c', '#3f8fc0', '#e0763a', '#6fa84a', '#8a68b0', '#e8a92c', '#3f8fc0', '#e07f9c')[i], outline='#fbf8ee', width=w); d.text(((x + .5) * s, (y + .5) * s), str(n), font=f, fill='#ffffff', anchor='mm')
    d.pieslice((5 * s + w, w // 2, 7 * s - w, 2 * s - w // 2), -90, 90, fill='#5fb0c8', outline='#fbf8ee', width=w); return im
def kreidebild(px=150):
    """Straßenkreide: Haus, Sonne, Regenbogen, Blumen, Kinder"""
    W, Q = round(3.6 * px), round(2.8 * px); im = Image.new('RGBA', (W, Q), (214, 200, 180, 0)); d = ImageDraw.Draw(im); w = 13; bl, ro, ge, gr, li = '#2f76b5', '#d9567e', '#eba21e', '#4f9540', '#7b58ac'
    for i, c in enumerate((ro, '#e67d2e', ge, gr, bl, li)): q = 232 - i * 21; d.arc((W * .62 - q, Q * .62 - q, W * .62 + q, Q * .62 + q), 182, 358, fill=c, width=17)
    cx, cy = 78, 76; d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=ge); [d.line((cx + 46 * math.cos(a), cy + 46 * math.sin(a), cx + 70 * math.cos(a), cy + 70 * math.sin(a)), fill=ge, width=w) for a in np.arange(10) * TAU / 10]
    x, y = W * .52, Q * .60; d.rectangle((x, y, x + 108, y + 92), outline=bl, width=w); d.line([(x - 12, y + 4), (x + 54, y - 58), (x + 120, y + 4)], fill=ro, width=w, joint='curve'); d.rectangle((x + 40, y + 42, x + 68, y + 92), fill=li)
    for x, c, e in ((70, li, bl), (158, gr, ro)): y = Q * .52; d.ellipse((x - 21, y - 21, x + 21, y + 21), outline=c, width=10); d.line((x, y + 21, x, y + 86), fill=c, width=w); d.line((x - 34, y + 44, x + 34, y + 44), fill=c, width=w); d.line([(x - 26, y + 128), (x, y + 84), (x + 26, y + 128)], fill=e, width=w, joint='curve')
    for x, c in ((W * .84, ro), (W * .93, ge), (W * .43, ro)): y = Q * .74; d.line((x, y, x, Q * .93), fill=gr, width=9); [d.ellipse((x + 17 * math.cos(a) - 12, y + 17 * math.sin(a) - 12, x + 17 * math.cos(a) + 12, y + 17 * math.sin(a) + 12), fill=c) for a in np.arange(5) * TAU / 5]
    d.line((10, Q * .95, W - 10, Q * .95), fill=gr, width=w); return im

# ====================================================================== Einrichtung
def schulbank(H, x, y, z, r, kunst=False):
    """Zweiertisch, Blick nach +x, mit Heften, Büchern, Mäppchen; Ranzen unter dem Tisch"""
    n = Netz('schulbank'); h = .68; m = holz('#dcb984', '#c0945c', 1); g = farbe('#5b6166', .4, .7); n.box((.52, 1.26, .03), (x, y, z + h - .015), m, .008); [n.box((.035, .035, h - .034), (x + p * .21, y + q * .57, z + (h - .034) / 2 + .003), g) for p in (-1, 1) for q in (-1, 1)]; [n.box((.44, .03, .03), (x, y + q * .57, z + .10), g) for q in (-1, 1)]
    for q in (-1, 1):
        v = y + q * .31; a = r.uniform(-.12, .12); t = z + h + .001
        if kunst:
            n.box((.32, .44, .004), (x - .06, v, t + .002), farbe('#fbf9f2', .8), 0, (0, 0, a)); [n.box((r.uniform(.07, .15), r.uniform(.08, .18), .003), (x - .06 + r.uniform(-.08, .08), v + r.uniform(-.12, .12), t + .006 + i * .002), farbe(r.choice(BUNT), .7), 0, (0, 0, r.random())) for i in range(3)]; e = r.randrange(6); [n.zyl((x + .17, v - .15 + i * .09, t), (x + .17, v - .15 + i * .09, t + .07), .032, farbe(BUNT[(i + e) % 6], .4), 10) for i in range(4)]
        else:
            if r.random() < .75: n.box((.23, .34, .008), (x - .08, v, t + .004), farbe(r.choice(BUNT), .6), 0, (0, 0, a)); [n.box((.205, .15, .006), (x - .08 - math.sin(a) * p * .08, v + math.cos(a) * p * .08, t + .011), farbe('#fbf9f2', .8), 0, (0, 0, a)) for p in (-1, 1)]
            else: [n.box((.24, .18, .025), (x - .06, v + r.uniform(-.02, .02), t + .013 + i * .026), farbe(r.choice(BUNT), .6), .004, (0, 0, a + r.uniform(-.2, .2))) for i in range(r.randint(1, 3))]
            n.box((.07, .21, .05), (x + .17, v + r.uniform(-.06, .06), t + .026), farbe(r.choice(BUNT), .8), .02)
            if r.random() < .3: n.zyl((x + .19, v + .23 * q, t), (x + .19, v + .23 * q, t + .17), .032, farbe(r.choice(BUNT), .3, 0, .5), 12)
        if r.random() < .7: c = r.choice(BUNT); n.box((.17, .30, .36), (x + .07, v, z + .21), farbe(c, .7), .04); n.box((.02, .28, .20), (x - .024, v, z + .28), farbe(dunkler(c, .7), .7), .008)
    return H.teil(n, 'moebel', 22)
def lehrerpult(H, x, y, z):
    n = Netz('pult'); m = holz('#b98a55', '#8f6638', 1); n.box((.64, 1.34, .04), (x, y, z + .74), m, .008); n.box((.03, 1.26, .62), (x - .27, y, z + .40), m); [n.box((.58, .03, .71), (x, y + q * .62, z + .36), m) for q in (-1, 1)]; t = z + .761; gx, gy = x, y - .40; go = farbe('#c9a24a', .3, .9)
    n.zyl((gx, gy, t), (gx, gy, t + .02), .10, farbe('#7a5230', .4), 20); n.zyl((gx, gy, t + .02), (gx, gy, t + .10), .014, go, 8); n.dreh([(max(.002, .165 * math.sin(a)), .265 - .165 * math.cos(a)) for a in np.linspace(0, math.pi, 15)], (gx, gy, t), globusmat(), 26); n.zug([(gx, gy + .185 * math.cos(a), t + .265 + .185 * math.sin(a)) for a in np.linspace(-1.9, 1.2, 14)], .010, go, 6)
    [n.box((.30, .21, .035), (x + .02, y + .08, t + .018 + i * .036), farbe(c, .6), .004, (0, 0, .2 * i)) for i, c in enumerate(('#3f6f9f', '#d9a21f', '#5f8f3f'))]; n.dreh([(.002, 0), (.030, .004), (.042, .035), (.030, .068), (.002, .062)], (x - .05, y + .42, t), farbe('#7fa83a', .3, 0, .4), 14); return H.teil(n, 'moebel', 45)
def wandbild(H, F, u, z, b, h, name, im, rand='#c9a06b', t=.004, ablage=False):
    """Tafel oder Pinnwand, 4 mm vor der Wand; das Bild folgt dem Rahmen"""
    n = Netz('wandbild'); m = holz(rand, dunkler(rand, .8), 1); F.kiste(n, u - b / 2 - .04, u + b / 2 + .04, t, t + .03, z - h / 2 - .04, z + h / 2 + .04, m, .006)
    if ablage: F.kiste(n, u - b / 2, u + b / 2, t + .03, t + .12, z - h / 2 - .035, z - h / 2 - .012, m); [F.kiste(n, u + q, u + q + .08, t + .06, t + .075, z - h / 2 - .011, z - h / 2 + .004, farbe(c, .8)) for q, c in ((-.7, '#f6f4ec'), (-.5, '#f6d758'), (.2, '#e9a7b8'))]; F.kiste(n, u + .5, u + .66, t + .05, t + .11, z - h / 2 - .011, z - h / 2 + .035, farbe('#e6b93a', .9), .01)
    o = H.teil(n, 'moebel', 14 + 8 * b * h); H.kind(o, F.feld(u - b / 2, u + b / 2, z - h / 2, z + h / 2, t + .032, bildmat(name, im, .7, .0))); return o
def pflanze(n, x, y, z, h, r, topf='#d9d3c4'):
    n.dreh([(0, 0), (.10, 0), (.14, .22), (.12, .22), (.11, .18), (0, .18)], (x, y, z), farbe(topf, .6), 16); g = [farbe('#5a8a3c', .5), farbe('#447034', .5)]
    for i in range(20): a = r.random() * TAU; l = r.uniform(.5, 1.) * h * .6; e = r.uniform(.8, 1.4); p = Vector((x, y, z + .2)); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s = Vector((-math.sin(a), math.cos(a), 0)) * .035; q = p + d * l * .6; n.flach([p - s * .2, q - s, p + d * l - Vector((0, 0, .1 * l)), q + s, p + s * .2], g[i % 2])
def klasse(H, sg, g, z0, z1, r):
    """Klassenzimmer: Bankreihen zur Tafel (+x-Wand), Pult mit Globus, ABC-Streifen, Bücherregale, Lampen"""
    wx = XL if sg < 0 else XR; F = Flaeche('y', wx, -1); nr = (0 if sg < 0 else 1) + 2 * g; w = wx - XL
    for i, x in enumerate((-7.02, -5.52, -4.02)):
        for j, y in enumerate((1.32, 3.0, 4.66)):
            if j == 2 and i == 2: continue
            schulbank(H, x + w, y, z0, r, nr == 3); [stuhl(H, x + w - .545, y + q * .31, z0, math.pi / 2 + r.uniform(-.12, .12), r.choice(BUNT[:4])) for q in (-1, 1)]
    lehrerpult(H, wx - .92, 1.45, z0); stuhl(H, wx - .375, 1.45, z0, -math.pi / 2, '#7a5230'); wandbild(H, F, 1.98, z0 + 1.24, 2.4, 1.12, f'tafel{nr}', tafelbild(nr), ablage=True); wandbild(H, F, 1.98, z0 + 2.04, 2.4, .22, 'abc', abc_streifen(), '#e9e2d0')
    regal(H, wx - .172, 4.35, z0, 1.7, .32, .78, -math.pi / 2, seed=nr * 3 + 1, voll=.9); n = Netz('aufregal'); pflanze(n, wx - .20, 3.75, z0 + .787, .6, r); H.teil(n, 'moebel', 4); n = Netz('kaesten'); [n.box((.22, .30, .16), (wx - .18, 4.45 + i * .36, z0 + .787 + .08), farbe(BUNT[(i + nr) % 6], .6), .012) for i in range(2)]; H.teil(n, 'moebel', 6)
    for q, h, v in ((4.4, 1.5, .85), (6.3, 1.1, .8)): regal(H, sg * q, 5.745, z0, 1.6, .32, h, 0., seed=int(q) + nr, voll=v)
    for x in (-6.5, -3.7): deckenleuchte(H, x + w, 2.9, z1, 1.3, 2.4)
    H.lampe(sg * 5., 3.1, z1 - .12, 4.6, 3.6, 78)
def flur_eg(H, z0, r):
    """Garderobe mit Jacken und Schuhbank, Kinderbilder darüber, Treppe nach oben"""
    F = Flaeche('y', XF, -1); hz = holz('#c9a06b', '#a87c48', 1); n = Netz('garderobe'); F.kiste(n, .72, 3.12, .004, .034, z0 + 1.24, z0 + 1.38, hz, .006)
    for i in range(8):
        u = .87 + i * .30; F.kiste(n, u - .012, u + .012, .034, .10, z0 + 1.30, z0 + 1.325, farbe('#8d979d', .3, .8)); c = BUNT[(i * 5 + 1) % 6]
        if i % 4 == 3: F.kiste(n, u - .10, u + .10, .036, .15, z0 + .92, z0 + 1.28, farbe(c, .8), .04)      # Turnbeutel
        else: F.kiste(n, u - .115, u + .115, .036, .16, z0 + .75, z0 + 1.29, farbe(c, .9), .05); F.kiste(n, u - .05, u + .05, .05, .165, z0 + 1.22, z0 + 1.33, farbe(dunkler(c, .8), .9), .03)
    H.teil(n, 'moebel', 16); n = Netz('schuhbank'); F.kiste(n, .72, 3.12, .004, .36, z0 + .37, z0 + .41, hz, .008); [F.kiste(n, u, u + .03, .01, .35, z0 + .003, z0 + .37, hz) for u in (.74, 1.92, 3.07)]; F.kiste(n, .77, 3.07, .02, .34, z0 + .14, z0 + .16, hz)
    for i in range(14): u = .84 + i * .16 + (.02 if i > 6 else 0); F.kiste(n, u, u + .07, .08, .29, z0 + (.162 if i % 3 else .004), z0 + (.24 if i % 3 else .08), farbe(BUNT[(i * 3) % 6], .7), .02)
    for u, c in ((1.1, '#dd7a3a'), (2.4, '#6f9f4a')): F.kiste(n, u, u + .30, .08, .24, z0 + .412, z0 + .73, farbe(c, .7), .04); F.kiste(n, u + .01, u + .29, .24, .26, z0 + .54, z0 + .72, farbe(dunkler(c, .7), .7), .008)
    H.teil(n, 'moebel', 30); wandbild(H, F, 1.92, z0 + 1.80, 2.4, .66, 'flurbilder', bilderwand(2.4, .66, 5, 1, 4)); n = Netz('matte'); n.box((1.9, 1.0, .014), (0, 1.02, z0 + .010), farbe('#4c5254', .95), .004); H.teil(n, 'moebel', 12)
    tr = beton('#d6cdb9', False); st = .285
    for i in range(10): H.quader((.52, 3.55 + i * st, z0 + .003), (XF - .02, 3.55 + (i + 1) * st, z0 + (i + 1) * .172), tr, bruchbeton(), 1, None, 'decke')
    n = Netz('gelaender'); g = farbe('#2f5b57', .4, 0, .3); a = lambda y: z0 + (y - 3.55) / st * .172 + .172; n.zug([(.42, 3.62, a(3.62) + .82), (.42, 6.2, a(6.2) + .82)], .028, g, 8); [n.zyl((.42, y, max(z0 + .004, a(y) - .30)), (.42, y, a(y) + .82), .012, g, 6) for y in np.arange(3.62, 6.21, .43)]; H.teil(n, 'moebel', 18)
def flur_og(H, z0, r):
    """Leseecke: runder Teppich, Sitzsäcke, Bücherbank, große Bilderwand"""
    F = Flaeche('y', XF, -1); wandbild(H, F, 1.95, z0 + 1.50, 2.5, 1.02, 'leseecke', bilderwand(2.5, 1.02, 5, 2, 9)); regal(H, XF - .172, 1.95, z0, 2.3, .32, .80, -math.pi / 2, seed=31, voll=.92); n = Netz('teppich'); cx, cy = .15, 2.35
    for i, (a, c) in enumerate(((1.30, '#3f7f9f'), (1.05, '#f0e6cd'), (.80, '#e6b93a'), (.52, '#dd7a3a'), (.24, '#f0e6cd'))): n.dreh([(a, .003), (a, .012 + i * .0015), (.0, .012 + i * .0015)], (cx, cy, z0), farbe(c, .95), 40)
    H.teil(n, 'moebel', 10)
    for x, y, c in ((.75, 1.62, '#6f9f4a'), (-.35, 2.65, '#8a6aa8'), (.85, 3.05, '#dd7a3a')): n = Netz('sitzsack'); n.dreh([(0, 0), (.28, .0), (.40, .09), (.42, .20), (.36, .33), (.24, .44), (.10, .50), (0, .50)], (x, y, z0 + .024), farbe(c, .9), 22); H.teil(n, 'moebel', 6)
    n = Netz('pflanzen'); pflanze(n, 1.55, 4.3, z0 + .003, 1.0, r, '#dd7a3a'); H.teil(n, 'moebel', 9)

# ====================================================================== Fassade
def gewaende(H, F, o, m, b=.13):
    """Fenstereinfassung aus drei Steinen, die einzeln fallen (als ein Rahmen bliebe sie im Schutt aufrecht stehen)"""
    for a, c, z0, z1 in ((o['u0'] - b, o['u0'], o['z0'], o['z1'] - .003), (o['u1'], o['u1'] + b, o['z0'], o['z1'] - .003), (o['u0'] - b - .03, o['u1'] + b + .03, o['z1'], o['z1'] + b + .02)): n = Netz('gewaende'); F.kiste(n, a, c, .003, .035, z0, z1, m, .008); H.teil(n, 'gewaende', 12)
def fensterbilder(H):
    """aus Tonpapier: Blumen, Schmetterlinge, Sonnen, Fische an den Scheiben; hängen am Rahmen"""
    r = random.Random(12)
    def kreis(n, u, v, a, b, c, w=0., vor=0., k=14): n.prisma([(u + a * math.cos(t) * math.cos(w) - b * math.sin(t) * math.sin(w), v + a * math.cos(t) * math.sin(w) + b * math.sin(t) * math.cos(w)) for t in np.arange(k) * TAU / k], .166 - vor, .176, farbe(c, .7), 'y')
    for o in [o for o in H.teile if o['g'] == 'rahmen' and o['heim'][1] < Y0 + D_ and 1.2 < abs(o['heim'][0])]:
        x, _, z = o['heim']; n = Netz('fensterbilder'); z -= .885; k = 0
        for q in (-1, 0, 1):
            if r.random() > .62: continue
            u, v, c = x + q * .455, z + r.uniform(.45, .92), r.choice(('#e6b52a', '#3f86b8', '#e07b2c', '#7d5ea8', '#e5789a', '#5f9f45')); a = r.randrange(4); k += 1
            if a == 0: [kreis(n, u + .085 * math.cos(t), v + .085 * math.sin(t), .058, .058, c) for t in np.arange(6) * TAU / 6]; kreis(n, u, v, .05, .05, '#f7e27a', 0, .002); n.box((.018, .006, .24), (u, .172, v - .25), farbe('#5f9f45', .7))
            elif a == 1: [kreis(n, u + p * .075, v + s * .045, .085, .055, c, p * s * .6) for p in (-1, 1) for s in (-1, 1)]; n.box((.022, .013, .20), (u, .170, v), farbe('#3a3230', .7))
            elif a == 2: kreis(n, u, v, .095, .095, '#f0be2c'); [n.box((.022, .008, .065), (u + .15 * math.sin(t), .171, v + .15 * math.cos(t)), farbe('#f0be2c', .7), 0, (0, t, 0)) for t in np.arange(10) * TAU / 10]
            else: kreis(n, u, v, .13, .075, c); n.prisma([(u + .10, v), (u + .18, v + .07), (u + .18, v - .07)], .166, .176, farbe(c, .7), 'y'); kreis(n, u - .07, v + .015, .016, .016, '#ffffff', 0, .002)
        if k: H.kind(o, n)
def schriftband(H, F, text, z, m):
    """Schulname auf drei Steinplatten; die Buchstaben bleiben beim Sturz an ihrer Platte und sind im Schutt noch zu lesen"""
    k = len(H.teile); H.buchstaben(F, text, 0, z, .40, farbe('#2b3a3c', .35, .3), .05, t=.162); B = sorted(H.teile[k:], key=lambda o: o['heim'][0]); del H.teile[k:]; V = lambda o: [v.co.x + o['heim'][0] for v in o.data.vertices]; S = [-2.75] + [(max(V(B[i - 1])) + min(V(B[i]))) / 2 for i in (4, 7)] + [2.75]; T = []
    for a, b in zip(S, S[1:]): n = Netz('schriftband'); F.kiste(n, a + .001, b - .001, .115, .16, z - .30, z + .30, m, .004); T.append(H.teil(n, 'gesims', 32))
    for o in B: me = o.data; x = o['heim'][0]; me.transform(Matrix.Translation(Vector(o['heim']))); bpy.data.objects.remove(o); H.kind(T[sum(x > q for q in S[1:3])], me)
def rinnen(H):
    """die vorderen Dachrinnen hängen an der untersten Ziegelreihe, statt als lose Stangen vor dem Haus zu schweben"""
    Z = [o for o in H.teile if o['g'] == 'ziegel' and o['heim'][1] < 1.2]; u = min(o['heim'][1] for o in Z); Z = [o for o in Z if o['heim'][1] < u + .3]
    for o in [o for o in H.teile if o['g'] == 'rinne' and o['heim'][1] < 0]: me = o.data; h = Vector(o['heim']); me.transform(Matrix.Translation(h)); H.teile.remove(o); bpy.data.objects.remove(o); H.kind(min(Z, key=lambda q: abs(q['heim'][0] - h.x)), me)
def eingangslampen(H):
    """Die sichtbaren Lampen hängen an ihrem Mauerstück und fallen mit ihm. Der gemeinsame Körper bleibt unsichtbar in der Rechnung, damit der geprüfte Einsturz unverändert bleibt (als ein Teil lag er quer auf den Trümmern, und beide Lampen schwebten)"""
    def lampe(n, x): n.zyl((x, -.20, ZS + 2.35), (x, -.20, ZS + 2.65), .09, licht('#ffe2b0', 3.), 16)
    def arm(n, x): n.box((.05, .22, .04), (x, -.11, ZS + 2.68), farbe('#2b3033', .4, .6))
    n = Netz('lampen'); [lampe(n, x) for x in (-1.5, 1.5)]; [arm(n, x) for x in (-1.5, 1.5)]; H.teil(n, 'lampe', 6).hide_render = True; W = [o for o in H.teile if o['g'] == 'wand' and o['heim'][1] < Y0 + D_]
    for x in (-1.5, 1.5): n = Netz('lampe'); lampe(n, x); arm(n, x); H.kind(min(W, key=lambda o: (Vector(o['heim']) - Vector((x, .18, ZS + 2.6))).length), n)
def fallrohre(H):
    """die zwei vorderen Fallrohre in je drei Stücken statt als eine 6 m lange Stange"""
    zi = farbe('#8f979b', .4, .7); c_, s_ = 4.8 / math.hypot(4.8, 3.5), 3.5 / math.hypot(4.8, 3.5); yy = -(.5 * c_ + .06); zz = ZD - .5 * s_ + .165; ya = -.09
    for o in [o for o in H.teile if o['g'] == 'rohr' and o['heim'][1] < 0]: H.teile.remove(o); bpy.data.objects.remove(o)
    for x in (X0 + .14, X1 - .14):
        for P, K in (([(x, yy, zz - .07), (x, yy, zz - .18), (x, ya, zz - .48), (x, ya, 4.72)], (5.8,)), ([(x, ya, 4.71), (x, ya, 2.42)], (4.2, 2.8)), ([(x, ya, 2.41), (x, ya, .28), (x, ya - .10, .14)], (1.0,))): n = Netz('rohr'); n.zug(P, .045, zi, 10); [n.box((.13, .06, .03), (x, ya + .03, q), zi) for q in K]; H.teil(n, 'rohr', 9)
def dachaufbauten(H):
    """zwei Schornsteine auf der Vorderseite und Dachfenster, die an ihren Ziegelfeldern hängen"""
    st = 3.5 / 4.8; w = math.atan(st); c_, s_ = math.cos(w), math.sin(w); dach = lambda y, a: ZD + .1875 + y * st + a / c_
    for x, y in ((-5.7, 3.62), (6.3, 3.62)):
        a, b = .31, .29; oben = ZD + 4.35; H.konvex(bm_konvex([(x + p * a, y + q * b, z) for p in (-1, 1) for q in (-1, 1) for z in (dach(y + q * b, .135), oben)]), klinker('#a35c45', '#84442f', '#c6b9a4'), None, 4, None, 'dach'); n = Netz('kappe'); n.box((.78, .74, .08), (x, y, oben + .045), HELL(), .015); [n.dreh([(.10, 0), (.085, .24), (.11, .25), (.11, .29), (.07, .29), (.065, .02)], (x + q * .16, y, oben + .086), ziegelton('#a5563c'), 16) for q in (-1, 1)]; H.teil(n, 'dach', 40)
        n = Netz('schuerze'); n.box((.90, .92, .010), (x, y - s_ * .118, ZD + .1875 + y * st + c_ * .118), farbe('#8f979b', .4, .7), 0, (w, 0, 0)); H.teil(n, 'blech', 6)
    Z = [o for o in H.teile if o['g'] == 'ziegel' and o['heim'][1] < 4.6 and abs(o['heim'][2] - dach(o['heim'][1], .05)) < .25]
    for x in (-6.6, -3.9, 4.2, 6.7):
        o = min(Z, key=lambda o: abs(o['heim'][0] - x) + 3 * abs(o['heim'][1] - 2.15)); hx, hy, _ = o['heim']; n = Netz('dachfenster'); n.X = Matrix.Translation((hx, hy, dach(hy, .085))) @ Euler((w, 0, 0)).to_matrix().to_4x4(); n.box((.92, 1.20, .05), (0, 0, 0), farbe('#565d61', .4, .6), .01); n.box((.80, 1.06, .07), (0, 0, .02), farbe('#e8e4d8', .4), .012); n.box((.68, .92, .012), (0, 0, .054), farbe('#51707f', .06, 0, 1.)); H.kind(o, n)
def eingang(H):
    """Kübel mit Blumen, Geländer an der Treppe, Bänke, Papierkorb: lose Teile, die die Wand mitreißt"""
    for x, s in ((-2.62, 5), (2.62, 6)):
        n = Netz('kuebel'); y = -1.02; n.dreh([(0, .003), (.34, .003), (.42, .42), (.46, .43), (.46, .49), (.38, .49), (.36, .42), (0, .42)], (x, y, 0), beton('#b9ae98', False), 24); r = np.random.default_rng(s); k = 520; a = r.random(k) * TAU; q = r.random(k) ** .5 * .43; P = np.stack([x + q * np.cos(a), y + q * np.sin(a), .47 + .36 * r.random(k) * (1.15 - q)], 1)
        u = r.normal(size=(k, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, r.normal(size=(k, 3))); v /= np.linalg.norm(v, axis=1)[:, None]; g = (.045 + .03 * r.random(k))[:, None]; n.add(np.stack([P + u * g, P + v * g * .55, P - u * g, P - v * g * .55], 1).reshape(-1, 3), np.arange(k * 4).reshape(-1, 4).tolist(), farbe('#5b8a3a', .7))
        for i in range(46): b = r.random() * TAU; q = .40 * math.sqrt(r.random()); n.box((.075, .075, .05), (x + q * math.cos(b), y + q * math.sin(b), .66 + .20 * r.random()), farbe(('#f0be2c', '#f6efe4', '#e5789a', '#7d5ea8')[i % 4], .6), .02, (r.random(), r.random(), r.random()))
        H.teil(n, 'frei', 190)
    g = farbe('#2f5b57', .4, 0, .3)
    for x in (-1.62, 1.62): n = Netz('gelaender'); n.zug([(x, -.90, .19), (x, -.90, 1.02), (x, -.80, 1.10), (x, -.24, 1.45), (x, -.14, 1.45), (x, -.14, .555)], .024, g, 8); n.zyl((x, -.52, .37), (x, -.52, 1.27), .016, g, 8); H.teil(n, 'gelaender', 25)
    for x in (-5.05, 6.05): me = bank_netz(1.8); me.transform(Matrix.Translation((x, -1.05, .003))); H.teil(me, 'frei', 240)
    me = eimer_netz(); me.transform(Matrix.Translation((-6.45, -1.0, .003))); H.teil(me, 'frei', 90)

def bauen():
    H = Haus(3); kl, hell = KL(), HELL(); rahm = farbe('#f4f1e8', .4, 0, .2); par = platten('#c59a64', '#8d6a3f', .9, .11, .37, .35, .004, .22); r = random.Random(4); putzi = farbe('#efe7d2', .85); innen = schulwand(); boden = schulboden(); F = {}
    # Sockel und Eingangstreppe
    H.quader((X0 - .06, Y0 - .06, 0), (X1 + .06, Y1 + .06, ZS), beton('#a9a294'), bruchbeton(), 46, {'+z': boden}, 'decke')
    for i in range(3): H.quader((-1.7, -.30 * (3 - i) - .06, 0), (1.7, -.30 * (2 - i) - .06, ZS * (i + 1) / 3), hell, bruchbeton(), 3, None, 'decke')
    for g in range(2):
        z0 = ZS + g * GH; z1 = z0 + GH - .24; f = lambda a, b, n: [dict(o, rollo=r.choice((0, 0, 0, .3, .45)), stoff=r.choice(('#e9e2d2', '#d8b45a', '#b9cdbd'))) for o in reihe(a, b, n, 1.42, z0 + .85, z0 + 2.62, nx=3, nz=2, kaempfer=.70, rahmen=rahm, bankmat=hell)]
        V = f(X0 + .5, -1.9, 3) + ([of(-1.15, 1.15, z0, z0 + 2.75, 'tuer', 2, blatt=farbe('#2f5b57', .35, 0, .5), glasanteil=.62, oberlicht=.42, rahmen=rahm)] if g == 0 else [of(-1.05, 1.05, z0 + .55, z0 + 2.62, nx=3, nz=2, kaempfer=.7, rahmen=rahm, bankmat=hell)]) + f(1.9, X1 - .5, 3)
        O = (V, f(X0 + .5, X1 - .5, 7), f(Y0 + .7, Y1 - .7, 2), f(Y0 + .7, Y1 - .7, 2)[1:]); F[g] = H.geschoss(X0, X1, Y0, Y1, z0, z1, kl, *O, innen=innen); [gewaende(H, W, o, hell) for W, Q in zip(F[g], O) for o in Q if o['art'] == 'fenster']      # rechts vorn hängt innen die Tafel, deshalb dort kein Fenster
        H.decke(X0, X1, Y0, Y1, z1, z1 + .24, boden if g == 0 else par, rand=hell)
        for q in (-2.0, 2.0): H.trennwand('y', Y0 + D_, Y1 - D_, q, z0, z1, innen, (6.4,))
        H.trennwand('x', X0 + D_, -2.07, 6.0, z0, z1, innen, (-3.,)); H.trennwand('x', 2.07, X1 - D_, 6.0, z0, z1, innen, (3.,))
        [klasse(H, sg, g, z0, z1, random.Random(20 + g * 2 + sg)) for sg in (-1, 1)]; (flur_eg, flur_og)[g](H, z0, random.Random(8 + g)); H.lampe(0, 2.6, z1 - .12, 2.8, 4., 62); deckenleuchte(H, .2, 2.6, z1, 1.3, 2.4)
    # Gesimse, Schrift, Uhrgiebel
    H.gesims(F[0][0], X0 - .06, X1 + .06, ZS + GH - .30, hell); H.gesims(F[1][0], X0 - .10, X1 + .10, ZD - .30, hell, ((.04, .07), (.10, .10), (.17, .09))); H.gesims(F[1][1], X0 - .10, X1 + .10, ZD - .30, hell, ((.04, .07), (.10, .10), (.17, .09)))
    schriftband(H, F[0][0], 'GRUNDSCHULE', ZS + GH - .03, hell)
    [H.buchstaben(F[1][2], c, 4.8 + d, ZD + 1.02, 1.25, farbe(m, .4, 0, .3), .09, t=.02) for c, d, m in (('A', 1.42, '#e6b52a'), ('B', 0., '#3f86b8'), ('C', -1.40, '#5f9f45'))]
    H.satteldach(X0, X1, Y0, Y1, ZD, 3.5, .5, ziegelton('#9a5640'), kl)
    # Zwerchgiebel in der Mitte mit Uhr
    H.wand('x', -2.1, 2.1, Y0 + D_ / 2, ZD, ZD + 1.5, kl, [], D_, -1, innen=putzi, gruppe='giebel'); H.konvex(bm_konvex([(x, y, z) for y in (Y0 + .001, Y0 + D_) for x, z in ((-2.1, ZD + 1.5), (2.1, ZD + 1.5), (0, ZD + 3.15))]), kl, None, 5, None, 'giebel'); n = Netz('uhr'); zu = ZD + 1.55
    n.zyl((0, -.01, zu), (0, -.07, zu), .74, hell, 48); n.zyl((0, -.07, zu), (0, -.085, zu), .66, farbe('#fbf8ef', .4), 48); sw = farbe('#23272a', .4)
    for i in range(12): a = i * TAU / 12; n.box((.035 if i % 3 else .06, .012, .10 if i % 3 else .15), (.55 * math.sin(a), -.09, zu + .55 * math.cos(a)), sw, 0, (0, a, 0))
    for a, l, b in ((TAU * 7.95 / 12, .36, .055), (TAU * 57 / 60, .52, .038)): n.box((b, .014, l), (l * .42 * math.sin(a), -.10, zu + l * .42 * math.cos(a)), sw, 0, (0, a, 0))
    n.zyl((0, -.09, zu), (0, -.115, zu), .05, farbe('#e01e2b', .4), 16); H.teil(n, 'uhr', 60)
    k = len(H.teile)
    for sg in (-1, 1): V = Vector((-sg * 2.1, 0, 1.65)).normalized(); L_ = math.hypot(2.1, 1.65); H.ziegelfeld(Vector((sg * 2.1, Y0 - .28, ZD + 1.62)) - V * .25, (0, 1, 0), V, 2.2, L_ + .25, ziegelton('#9a5640'))
    for o in H.teile[k:]: o['g'] = 'zwerch'
    # Lampen am Eingang, Papierblumen an den Fenstern, Dach, Vorplatz
    eingangslampen(H)
    fensterbilder(H); rinnen(H); fallrohre(H); dachaufbauten(H); eingang(H); return H

# ====================================================================== Umfeld
STIFTE = [(-6.55 + i * 1.62, -5.66) for i in range(9)]; TURM = (-10.95, 3.0); RAD = (9.7, 2.4)
def bodenfeld(x0, x1, y0, y1, z, m):
    me = bpy.data.meshes.new('bodenfeld'); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); me.update(); return fest(me)
def strassenschrift(text, x, y, b, h, z, m):
    """Fahrbahnmarkierung, auf b × h m gezogen, von vorn lesbar"""
    c = bpy.data.curves.new('ss', 'FONT'); c.body = text; c.font = bpy.data.fonts.load(f'{D}/font_IT600.ttf', check_existing=True); c.size = 1.; c.space_character = 1.08; q = link(bpy.data.objects.new('ss', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0)
    v[:, 0] = (v[:, 0] - (lo[0] + hi[0]) / 2) * b / (hi[0] - lo[0]) + x; v[:, 1] = (v[:, 1] - (lo[1] + hi[1]) / 2) * h / (hi[1] - lo[1]) + y; v[:, 2] = z; me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update(); return fest(me)
def ranzen_netz(c, y=0., z=0.):
    """Schulranzen, Rückenseite bei y, Mitte bei z"""
    n = Netz('ranzen'); n.X = lage((0, y, z)); n.box((.30, .15, .36), (0, .080, 0), farbe(c, .6, 0, .2), .035); n.box((.31, .025, .23), (0, .162, .055), farbe(dunkler(c, .72), .6), .010); [n.box((.045, .012, .05), (q * .09, .179, -.03), farbe('#f5d84a', .3), .004) for q in (-1, 1)]; n.box((.24, .010, .022), (0, .162, -.11), farbe('#f2f0e6', .3)); return n
def kind_(wer, lage_, x, y, rz, c=None, z=0.):
    """Schulkind; Ranzen am Rücken. Namen beginnen mit „mensch“, damit im Einsturz niemand mehr auf dem Platz steht"""
    figuren.mensch(wer, lage_, (x, y, z), rz); h = {'k0': 1.40, 'k1': 1.32, 'k2': 1.44, 'k3': 1.28, 'k4': 1.39}[wer]
    if c: o = fest(ranzen_netz(c, .098, h * .635), (x, y, z), rz); o.name = 'mensch_ranzen'
def spielturm(x, y):
    n = Netz('turm'); n.X = lage((x, y, 0)); hz = holz('#c2945c', '#94683a', 2); hx = holz('#c9a06b', '#a07645', 0); ge, bl, gr, og = (farbe(c, .35, 0, .5) for c in ('#f0c02e', '#3f86b8', '#6fa84a', '#e07b2c')); zp = 1.25; w = .58; me = farbe('#8b9296', .35, .8)
    [n.box((.10, .10, 2.15), (p * w, q * w, 1.075), hz, .012) for p in (-1, 1) for q in (-1, 1)]; [n.box((2 * w + .1, .13, .035), (0, -w + .02 + i * .144, zp), hx, .006) for i in range(9)]; [n.box((2 * w, .05, .10), (0, q * w, zp - .075), hx) for q in (-1, 1)]
    n.box((.035, 2 * w - .1, .55), (-w, 0, zp + .33), bl, .01); n.box((.035, 2 * w - .1, .55), (w, 0, zp + .33), gr, .01); n.box((2 * w - .1, .035, .55), (0, w, zp + .33), og, .01); n.dreh([(.0, 0), (.13, 0)], (-w - .021, 0, zp + .34), ge, 20, (-1, 0, 0))
    for q in (-1, 1): n.box((.92, 1.55, .045), (q * .36, 0, 2.42), (bl, ge)[q > 0], .012, (0, q * .66, 0))
    [n.prisma([(-.62, 2.14), (.62, 2.14), (0, 2.62)], q * .60 - .02, q * .60 + .02, ge, 'y') for q in (-1, 1)]
    # Rutsche nach vorn, Leiter links
    K = [(-w - .02, zp + .02), (-w - .30, zp - .02), (-w - .75, zp - .33), (-w - 1.35, zp - .78), (-w - 1.80, .28), (-w - 2.15, .22)]; V = [(sx * .25, yy, z + dz) for yy, z in K for sx, dz in ((-1, .20), (-1, .0), (1, .0), (1, .20))]
    n.add(V + [(a * 1.08, b, c - .03) for a, b, c in V], [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(5) for j in range(3)] + [(24 + i * 4 + j, 24 + i * 4 + j + 4, 24 + i * 4 + j + 5, 24 + i * 4 + j + 1) for i in range(5) for j in range(3)], ge); [n.zyl((q * .2, -w - 1.95, 0), (q * .2, -w - 1.95, .20), .02, me, 8) for q in (-1, 1)]; [n.zug([(q * .27, -w - .06, zp + .22), (q * .27, -w - .06, zp + .55), (q * .27, -w + .02, zp + .60)], .018, me, 8) for q in (-1, 1)]
    [n.zyl((-w - .62, q * .24, 0), (-w - .06, q * .24, zp + .1), .028, hz, 8) for q in (-1, 1)]; [n.zyl((-w - .62 + .56 * t, -.24, t * (zp + .1)), (-w - .62 + .56 * t, .24, t * (zp + .1)), .02, og, 8) for t in (.18, .38, .58, .78)]; fest(n)
def umfeld():
    TX, TY = TURM; P = math.pi
    platte(platten('#c7bfae', '#90897b', .4, .4, .5, .85), ((X0 - 1.2, X1 + 5.2, -.5, Y1 + 1.5), (TX - 1.75, TX + 1.45, .15, 4.6)), 1, radstaender=RAD, autos=((-9.5, -7.6, 0, 1), (3.3, -10.9, 2, -1)), leute=((10.5, -13.9, 'geht2', -1.5), (-3.2, -14.1, 'geht1', 1.6)),
        baeume=((-17.5, -3.2, 0, 1.), (17.5, -3.4, 1, 1.05), (-14.6, 7.6, 1, 1.), (14.2, 9., 0, .95), (-15., 16., 2, 1.), (16., 18., 2, 1.05), (-7., 19.5, 0, .9), (4., 21., 1, 1.1), (-24., -17.3, 1, .9), (-15.6, -17.7, 1, .66), (14.5, -17.3, 0, .72), (27., -17., 1, .9), (0., 33., 0, 1.1), (-12., 38., 2, 1.1), (13., 36., 1, 1.2), (24., 30., 0, 1.)))
    # Weg zum Eingang, Schrift auf der Fahrbahn, Hüpfkästchen, Straßenkreide
    flaeche(-1.75, 1.75, -5.98, -.97, -.02, .004, platten('#b8997c', '#8a705a', .2, .1, .5, .85, .006, .22)); n = Netz('saum'); [n.box((.12, 5.01, .006), (x, -3.475, .003), HELL()) for x in (-1.82, 1.82)]; fest(n); flaeche(-3.95, -3.05, -8.45, -7.55, -.10, -.0445, asphalt()); strassenschrift('SCHULE', -1.95, -7.62, 7.3, 1.9, -.0425, farbe('#f1eee4', .7, 0, 0, .05))
    bodenfeld(2.35, 7.95, -4.25, -2.65, .0045, kreidemat('huepf', huepfbild(), (.80, 1.))); bodenfeld(-7.35, -3.75, -4.95, -2.15, .0045, kreidemat('kreide', kreidebild(), (.50, 1.)))
    # Buntstifte als Poller
    n = Netz('stifte'); hz = farbe('#e3bf8c', .7)
    for (x, y), c in zip(STIFTE, STIFT): m = farbe(c, .35, 0, .5); n.zyl((x, y, 0), (x, y, .80), .10, m, 6); n.zyl((x, y, .80), (x, y, .98), .10, hz, 6, .036); n.zyl((x, y, .98), (x, y, 1.045), .036, m, 6, .004)
    fest(n)
    # Spielturm im Sand, Hecken
    flaeche(TX - 1.6, TX + 1.3, .30, 4.45, -.06, .035, putz('#dcc79c', 0., 2.)); n = Netz('kante'); hk = holz('#a8763f', '#7a5228', 0); [n.box((3.06, .10, .17), (TX - .15, y, .045), hk, .012) for y in (.25, 4.5)]; [n.box((.10, 4.15, .17), (x, 2.375, .045), hk, .012) for x in (TX - 1.63, TX + 1.33)]; fest(n); spielturm(TX, TY); hecke(X0 - 5.4, X0 - 4.75, .6, 9., 1.0, 3); hecke(X0 - .95, X0 - .38, .75, 8.9, .50, 5)
    # Kinder und Erwachsene
    kind_('k0', 'l2', -.75, -3.35, P - .15, '#3f86b8'); kind_('k3', 'g2', .75, -2.35, P + .1, '#e07b2c'); kind_('k1', 'l5', -.2, -4.85, P + .22, '#e5789a'); kind_('k2', 'l5', 4.35, -3.42, P / 2, None, .06); kind_('k3', 'steht2', 1.98, -3.75, P / 2 + .3, '#7d5ea8'); kind_('k1', 'schaut', 7.75, -2.05, -P * .55, '#5f9f45'); kind_('k0', 'steht', 6.95, -2.15, P * .5, '#f0be2c')
    kind_('k2', 'steht2', -3.35, -2.65, -P / 2, '#e07b2c'); kind_('k3', 'steht', -7.95, -2.3, P / 2 - .3, '#38a39a'); kind_('k2', 'geht1', -9.75, -4.1, P / 2, '#5f9f45'); figuren.mensch('p4', 'geht2', (-9.7, -4.75, 0), P / 2); figuren.mensch('p7', 'steht', (3.75, -1.75, 0), -.35); figuren.mensch('p1', 'handy', (9.5, -.9, 0), -.6); kind_('k1', 'steht', TX, TY - .1, 0., None, 1.268)

# ====================================================================== Einsturz
def vorn(o): return o['heim'][1] < Y0 + .4 and ZS < o['heim'][2] < ZD - .02 and o['g'] not in ('ziegel', 'first', 'rinne', 'sparren', 'moebel', 'decke', 'leuchte', 'frei')
def start(o, c):
    """Erst klappt die Vorderwand nach vorn weg und gibt die Klassenzimmer frei, dann knickt das Haus in der Mitte ein; der rechte Giebel bleibt am längsten stehen"""
    if o['g'] == 'frei': return .05
    if vorn(o): return .06
    if c.x > 6.0 and o['g'] in TRAGEND and c.z < ZD: return 2.9 + .1 * c.z
    return 1.85 + abs(c.x + .8) * .11 + max(0, c.z - ZS) * .02
def trenn(a, b):
    """nicht verklebt: Vorderwand gegen den Rest, Uhrgiebel gegen den Rest (nur sein Dreieck mit der Uhr hält zusammen), sonst hinge er nach dem Einbruch in der Luft"""
    g = [o['g'] == 'giebel' for o in (a, b)]; return vorn(a) != vorn(b) or g[0] != g[1] or (all(g) and min(a['heim'][2], b['heim'][2]) < ZD + 1.5)
def druecker(add, a, b, weg, t0, dauer, fps=50):
    """wie stk.schieber, nimmt aber auch die Scheiben mit, damit keine Scherben auf den Klassenböden liegen bleiben"""
    o = schieber(add, a, b, weg, t0, dauer, fps); o.rigid_body.collision_collections = [i in (0, 2, 3, 4) for i in range(20)]; return o
KISTEN = (((-11.9, -8.55, 0), (-8.35, -6.65, 1.40)), ((-8.35, -8.55, 0), (-7.1, -6.65, .92)), ((2.25, -11.85, 0), (5.75, -9.95, 1.40)), ((.85, -11.85, 0), (2.25, -9.95, .92)), ((-13.6, -5.5, 0), (-13.4, -5.3, 5)), ((13.4, -5.5, 0), (13.6, -5.3, 5)), ((-12.15, -1.35, 0), (-10.25, -.78, .86)), ((-10.15, -1.35, 0), (-9.65, -.78, .95)),
    ((TURM[0] - .66, TURM[1] - .66, 0), (TURM[0] + .66, TURM[1] + .66, 2.6)), ((TURM[0] - .28, TURM[1] - 2.75, 0), (TURM[0] + .28, TURM[1] - .66, .75))) + tuple(((x - .10, y - .10, 0), (x + .10, y + .10, 1.0)) for x, y in STIFTE) + tuple(((RAD[0] + i * .9 - .10, RAD[1] - .85, 0), (RAD[0] + i * .9 + .26, RAD[1] + .85, .95)) for i in (0, 1, 3))
PHYSIK = dict(bilder=230, kleber=.6, halt=1.3, schwach=1.2, trenn=trenn, hilfe=lambda add: [druecker(add, (X0 + .5, Y0 + D_ + .01, ZS + .3), (X1 - .5, Y0 + D_ + .06, ZD - .3), (0, -.75, 0), .10, .34)], kisten=KISTEN)
LICHT_AUS = 2.2
KAMERA = dict(ziel=(0.2, 3.2, 5.1), azimut=-30, hoehe=23, weite=22.5)
STAUB = dict(anzahl=240, gr=1.15, kraft=.24)
