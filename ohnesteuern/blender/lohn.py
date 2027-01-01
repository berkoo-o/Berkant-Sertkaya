"""Die andere Seite des Gedankenspiels: eine übergroße Lohnabrechnung im Messingrahmen an der linken vorderen Ecke des Platzes der Staatskasse, davor eine Person.
Bei „siebenhundertvierzig Euro“ streicht ein roter Pinselstrich die Lohnsteuer durch, das Zählwerk für das Netto rollt von 3.054 auf 3.796 Euro, und vor der Person wachsen Münzstapel aus dem Pflaster.
Die Sozialabgaben bleiben stehen. Ringsum ein kleines Café, Fahrrad, Tauben. Rot ist nur der Steuerbetrag und der Strich.
Alles hängt an einer Zahl tau = Sekunden seit dem Strich (s.K, eine zeit.Karte): Damit läuft es im Rückwärtslauf von selbst weich zurück, und bei t = L steht alles wie bei t = 0.
Rechnung (geprüft, recherche.json): 4.851 brutto − 742 Lohnsteuer − 1.055 Sozialabgaben = 3.054 netto, ohne Lohnsteuer 3.796 (Single, Steuerklasse I, kinderlos, 2026)."""
from umfeld import *
import zeit
from PIL import ImageFilter
O, RZ = (10.3, -28.7), math.radians(-30)     # Mitte des Aufstellers; die Schauseite zeigt genau zur Kamera (Azimut −30°)
_cu, _su = math.cos(RZ), math.sin(RZ)
def welt(x, y, z=0.):
    """Koordinaten vor dem Aufsteller (x nach rechts, y nach hinten, von der Kamera aus gesehen) → Stadt"""
    return (O[0] + _cu * x - _su * y, O[1] + _su * x + _cu * y, z)
BRUTTO, STEUER, SOZIAL = 4851, 742, 1055; NETTO0, NETTO1 = BRUTTO - STEUER - SOZIAL, BRUTTO - SOZIAL; assert (NETTO0, NETTO1) == (3054, 3796)
PW, PH, PZ = 3.6, 4.2, .76                   # Papier: Breite, Höhe, Unterkante
PX = 460                                     # Bildpunkte je Meter auf dem Papier
INK, ROT = '#1d2126', '#d5141f'
ZEILE = .66; L0 = .95                        # Zeilenhöhe, Oberkante der ersten Zeile (von der Papieroberkante)
ZC = PH - 3.36                               # Mitte des Zählwerks über der Papierunterkante
STEUERZEILE = PH - (L0 + ZEILE + .345)       # Mitte der Lohnsteuerzeile
FALZ = (PH - (L0 + 3 * ZEILE + .10), PH - (L0 + ZEILE))      # zwei Brieffalze, genau zwischen den Zeilen
ROLLEN = (.345, .10, .345, .345, .345, .36); FX1 = PW / 2 - .235; FX0 = FX1 - sum(ROLLEN) - .012 * 5      # Breiten: Tausender, Punkt, Hunderter, Zehner, Einer, Euro; rechter und linker Rand des Zählwerks
TEILUNG, RR, FB, FH = .50, .55, .345, .57    # Zählwerk: Ziffernabstand auf der Rolle, Rollenradius, Fensterbreite, Fensterhöhe
MR, MD = .34, .065                           # Münze: Radius, Dicke
STAPEL = ((1.75, -1.55, 14, .55), (1.00, -2.42, 9, .78), (2.32, -2.50, 5, .98))      # x, y, Münzen, Beginn (tau); der erste ist hüfthoch und trägt die Banderole
PERSON = (2.80, -1.40)

# ====================================================================== Zeit
T0 = zeit.B('lohn') + .49 * (zeit.E('lohn') - zeit.B('lohn'))          # „… siebenhundertvierzig Euro“: der Strich setzt an
def karte():
    """tau = 0 beim Ansetzen des Strichs; bis zum Satzende (tau = 2,36) an die Länge des Satzes angepasst, danach echte Sekunden"""
    d = max(1.7, min(3.2, zeit.E('lohn') - T0)); return zeit.Karte([(T0, 0.), (T0 + d, 2.36), (T0 + d + 5.6, 7.96)], zeit._zur(1))
STRICH = (0., .48); ROLLT = (.42, 1.80); ARM = (.34, 1.10, 3.5, 4.9)
def feder(x, w=4.3, z=.67):
    """Sprungantwort eines gedämpften Federschwingers: beginnt ohne Ruck, schwingt um 6 % über und beruhigt sich"""
    if x <= 0: return 0.
    q = math.sqrt(1 - z * z); return 1 - math.exp(-z * w * x) * (math.cos(w * q * x) + z / q * math.sin(w * q * x))
def ziffern(tau):
    """Stand der vier Rollen (Tausender … Einer); die hinteren drehen weiter und kommen zuletzt zur Ruhe"""
    a = ROLLT[0]; return (3., 0. + 7 * s5(a, a + .96, tau), 5. + 14 * s5(a, a + 1.17, tau), 4. + 22 * s5(a, ROLLT[1], tau))
assert [round(v) % 10 for v in ziffern(9.)] == [int(c) for c in str(NETTO1)] and [round(v) for v in ziffern(0.)] == [int(c) for c in str(NETTO0)]

# ====================================================================== Oberflächen
def messing():
    """gebürstetes Messing mit dunkleren, matten Stellen"""
    def f(nt, b):
        L = nt.links; o = ort(nt); k = _rau(nt, o, 2.4, 6, .35, .75); L.new(_misch(nt, k, '#e2b65c', '#c4923f'), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .85; L.new(rech(nt, 'ADD', rech(nt, 'MULTIPLY', k, .10), _rau(nt, o, 9, 4, .3, .7, .22, .30)), b.inputs['Roughness']); L.new(_bump(nt, _rau(nt, o, 26, 4, .3, .7), .06, .003), b.inputs['Normal'])
    return G_('lohn_messing', f)
def gold():
    """Münzgold: warm, poliert, in den Vertiefungen matter; jede Münze minimal anders"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); oi = N.new('ShaderNodeObjectInfo'); k = _misch(nt, _rau(nt, o, 7, 5, .35, .7), '#ffd873', '#eebb4c'); L.new(_mal(nt, k, _bereich(nt, oi.outputs['Random'], 0, 1, .92, 1.05)), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .82; L.new(_rau(nt, o, 14, 4, .3, .7, .22, .34), b.inputs['Roughness']); L.new(_bump(nt, _rau(nt, o, 60, 3, .3, .7), .10, .002), b.inputs['Normal'])
    return G_('lohn_gold', f)
def marmor():
    def f(nt, b):
        L = nt.links; o = ort(nt); a = _rau(nt, o, 3.2, 8, .47, .53, 0, 1, 1.6); c = _rau(nt, o, 3.2, 8, .53, .59, 1, 0, 1.6); L.new(_misch(nt, rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', a, c), .6), '#efece4', '#8f918f'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .18; b.inputs['Coat Weight'].default_value = .3
    return G_('lohn_marmor', f)
def strichfarbe():
    """dick aufgetragene rote Farbe mit Borstenspuren; der Wert „fort“ (0 … 1) lässt den Strich von links nach rechts wachsen"""
    m = bpy.data.materials.get('lohn_strich')
    if m: return m
    m = bpy.data.materials.new('lohn_strich'); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); s = xyz(nt, tc.outputs['UV']); co = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'MULTIPLY', s[0], 3.), co.inputs[0]); L.new(rech(nt, 'MULTIPLY', s[1], 26.), co.inputs[1]); bo = _rau(nt, co.outputs[0], 1., 3, .3, .7)
    L.new(_misch(nt, bo, '#e01a26', '#b80d18'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .34; b.inputs['Coat Weight'].default_value = .35; L.new(_bump(nt, bo, .5, .012), b.inputs['Normal']); v = N.new('ShaderNodeValue'); v.name = v.label = 'fort'; co2 = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'MULTIPLY', s[1], 14.), co2.inputs[1]); fr = _rau(nt, co2.outputs[0], 1., 3, .3, .7, 0., .030)
    r = rech(nt, 'SUBTRACT', rech(nt, 'MULTIPLY', v.outputs[0], 1.05), rech(nt, 'ADD', s[0], fr)); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(_bereich(nt, r, 0., .008), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs[0]); return m
def rollenmat(i, name, bild, scharf_von=1.):
    """bedruckte Rolle: Der Wert „lage“ verschiebt das Ziffernband, „tempo“ blendet auf ein verwischtes Band über (sonst flimmern schnelle Ziffern)"""
    m = bpy.data.materials.new(f'lohn_rolle{i}'); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); s = xyz(nt, tc.outputs['UV']); v, w = N.new('ShaderNodeValue'), N.new('ShaderNodeValue'); v.name, w.name = 'lage', 'tempo'; co = N.new('ShaderNodeCombineXYZ'); L.new(s[0], co.inputs[0]); L.new(rech(nt, 'ADD', s[1], v.outputs[0]), co.inputs[1]); T = []
    for n in name:
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.get(n) or img_to_blender(np.asarray(bild[n], np.float32) / 255, n); t.extension = 'REPEAT'; L.new(co.outputs[0], t.inputs[0]); T.append(t.outputs[0])
    w.outputs[0].default_value = 0.; k = _misch(nt, w.outputs[0], T[0], T[-1]); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .22; return m          # matt, sonst spiegelt sich die Messingblende braun in den Ziffern

# ====================================================================== gezeichnete Bilder
def _f(datei, px): return ImageFont.truetype(f'{D}/font_{datei}.ttf', round(px))
def papierbild():
    """die Lohnabrechnung ohne die Nettozahl (die läuft auf den Rollen): Endlospapier mit Lochrand, zwei Falzen, fünf Zeilen"""
    q = PX; W, H_ = round(PW * q), round(PH * q); r = np.random.default_rng(7); a = np.full((H_, W, 3), hexrgb('#fbf6ea'), np.float32); g = np.asarray(Image.fromarray((r.random((H_ // 6, W // 6)) * 255).astype(np.uint8)).resize((W, H_), Image.BICUBIC), np.float32) / 255 - .5; a += g[:, :, None] * 5 + r.normal(size=(H_, W, 1)) * 1.6
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); x0, x1 = .27, PW - .27
    def T(x, y, t, f, s, c, an='ls', breite=None):
        while breite and d.textlength(t, font=_f(f, s * q)) > breite * q: s *= .985
        d.text((x * q, y * q), t, font=_f(f, s * q), fill=c, anchor=an); return d.textlength(t, font=_f(f, s * q)) / q
    B = lambda a, b, c, e, f: d.rectangle((a * q, b * q, c * q, e * q), fill=f)
    for i in (0, 2): B(.17, L0 + i * ZEILE, PW - .17, L0 + (i + 1) * ZEILE, '#e9efe9')               # zarte Zeilenbänder
    for x in (.17, PW - .17): [d.line((x * q, y, x * q, y + 9), fill='#c7c1b2', width=2) for y in range(4, H_, 18)]
    for x in (.085, PW - .085):
        for i in range(21): y = (.10 + i * .2) * q; k = .026 * q; d.ellipse((x * q - k, y - k, x * q + k, y + k), fill='#33403c'); d.arc((x * q - k - 2, y - k - 2, x * q + k + 2, y + k + 2), 200, 340, fill='#b9b3a4', width=2)
    T(x0 - .012, .56, 'Lohnabrechnung', 'IT800', .40, INK, breite=x1 - x0); T(x0 + .005, .80, 'Single · Steuerklasse I · kinderlos · 2026', 'Pop500', .134, '#5f6466')
    for i, (l, b, c) in enumerate((('Brutto', f'{BRUTTO:,} €', INK), ('Lohnsteuer', f'−{STEUER} €', ROT), ('Sozialabgaben', f'−{SOZIAL:,} €', INK))):
        y = L0 + i * ZEILE; B(x0, y - .006, x1, y + .006, '#b8b5a8'); T(x0, y + .445, l, 'IT600', .247, INK); T(x1, y + .445, b.replace(',', '.'), 'IT800', .318, c, 'rs')
        if i == 2: T(x0 + .005, y + .585, 'Rente · Krankheit · Pflege · Arbeitslosigkeit', 'Pop500', .078, '#6d7274')
    y = L0 + 3 * ZEILE; B(x0, y - .004, x1, y + .030, INK); T(x0, PH - ZC + .148, 'Netto', 'IT800', .405, INK); T(x0 + .005, 3.93, 'Durchschnittslohn Vollzeit 2025 (Destatis),', 'Pop500', .088, '#6d7274'); T(x0 + .005, 4.06, 'Abzüge nach dem Stand 2026, gerundet', 'Pop500', .088, '#6d7274')
    a = np.asarray(im, np.float32); z = np.arange(H_) / q
    for f in (PH - FALZ[0], PH - FALZ[1]): a = a * (1 - .10 * np.exp(-((z - f - .008) / .010) ** 2) + .03 * np.exp(-((z - f + .010) / .012) ** 2))[:, None, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def bandbild(zeichen, breite, px=440):
    """senkrechtes Band mit je einem Zeichen pro Feld (von oben nach unten), dazu dieselbe Fassung verwischt"""
    w, h = round(breite * px), round(TEILUNG * px); im = Image.new('RGB', (w, h * len(zeichen)), '#f7f1e1'); d = ImageDraw.Draw(im); f = _f('IT800', .495 * px)
    for i, c in enumerate(zeichen): d.text((w / 2, h * (i + .5) + .495 * px * .3635), c, font=f, fill=INK, anchor='ms'); d.line((0, h * i, w, h * i), fill='#d9d1bb', width=2)
    a = np.asarray(im, np.float32); k = round(h * .55); s = np.concatenate([a[-k:], a, a[:k]]); c = np.cumsum(s, 0); b = ((c[k:] - c[:-k]) / k)[k // 2:k // 2 + len(a)]; return a, b
def tafelbild():
    """Kreidetafel vor dem Café"""
    W, H_ = 460, 700; r = np.random.default_rng(2); im = Image.new('RGB', (W, H_), '#26302d'); d = ImageDraw.Draw(im)
    for _ in range(26): x, y = r.uniform(0, W), r.uniform(0, H_); d.line((x, y, x + r.uniform(-90, 90), y + r.uniform(-14, 14)), fill='#2d3835', width=int(r.uniform(6, 26)))
    im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im); w = '#f2efe4'; d.text((W / 2, 118), 'Café', font=ImageFont.truetype(f'{D}/font_Pacifico-Regular.ttf', 118), fill=w, anchor='mm'); d.arc((120, 190, 340, 214), 10, 170, fill='#e9c46a', width=5)
    d.rounded_rectangle((150, 330, 290, 440), 26, outline=w, width=7); d.arc((272, 345, 338, 415), -90, 90, fill=w, width=7); d.arc((110, 430, 330, 474), 5, 175, fill=w, width=7)
    for x in (185, 220, 255): d.line([(x + 9 * math.sin(k * .55), 312 - k * 7) for k in range(9)], fill='#cfd6cf', width=5)
    d.text((W / 2, 545), 'Kaffee', font=_f('BarlowCondensed-SemiBold', 76), fill=w, anchor='mm'); d.text((W / 2, 620), '& Kuchen', font=_f('BarlowCondensed-SemiBold', 76), fill='#e9c46a', anchor='mm'); return im
def banderolenbild():
    im = Image.new('RGB', (1024, 420), '#fbf7ee'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1024, 26), fill='#2f4a44'); d.rectangle((0, 394, 1024, 420), fill='#2f4a44'); d.text((512, 212), f'+{STEUER} €', font=_f('IT800', 268), fill=INK, anchor='mm'); return im

# ====================================================================== Aufsteller
def yp(x, z):
    """Lage der Papierfläche: leicht nach vorn gewölbt, zwei flache Falze vom Brief, die Ecke unten rechts rollt sich auf"""
    a = np.clip(2 * np.asarray(x, float) / PW, -1, 1); z = np.asarray(z, float); k = np.clip(1 - ((PW / 2 - x) + z) / .55, 0, None); e = (0., *FALZ, PH); f = sum(np.where((z >= u) & (z < v), np.sin(math.pi * (z - u) / (v - u)), 0.) for u, v in zip(e, e[1:])); return -(1 - a * a) * (.078 + .02 * np.sin(math.pi * z / PH)) - .020 * f * (1 - a ** 4) - .19 * k * k
def gitter(name, X, Z, y, m, UV=None, weg=None):
    """gewölbtes Blatt: X, Z = Raster, y = Tiefe; weg(x, z) = Ausschnitt"""
    nz, nx = X.shape; me = bpy.data.meshes.new(name); V = np.stack([X, y, Z], 2).reshape(-1, 3); F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1) if weg is None or not weg((X[j, i] + X[j, i + 1]) / 2, (Z[j, i] + Z[j + 1, i]) / 2)]; me.from_pydata(V.tolist(), [], F); uv = me.uv_layers.new(name='UVMap'); U = UV if UV is not None else np.stack([(X - X.min()) / np.ptp(X), (Z - Z.min()) / np.ptp(Z)], 2); li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', U.reshape(-1, 2)[li].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); me.update(); return me
def schraube(n, x, y, z, r, m, w=0.):
    """Linsenkopfschraube mit Schlitz, Kopf nach vorn"""
    n.dreh([(r, 0), (r, r * .28), (r * .8, r * .5), (r * .4, r * .62), (0, r * .66)], (x, y, z), m, 16, (0, -1, 0)); n.box((r * 1.5, .004, r * .26), (x, y - r * .66, z), farbe('#4a3a1c', .6, .5), 0, (0, w, 0))
def aufsteller():
    me = messing(); st = beton('#d9cfbc', False); dk = farbe('#2c3b37', .7); z0, z1 = PZ - .09, PZ + PH + .09; xi = PW / 2 + .055; xa = xi + .115; za, zb = z0 - .02, z1 + .02
    n = Netz('sockel'); n.box((4.5, 1.50, .15), (0, .05, .077), st, .022); n.box((4.14, 1.12, .24), (0, .05, .274), st, .03); n.box((3.96, .94, .045), (0, .05, .418), st, .014); [n.box((3.7, .02, .016), (0, -.516, z), dk) for z in (.23, .32)]
    n.box((1.30, .014, .125), (0, -.517, .275), me, .005); [schraube(n, x, -.524, .275, .012, me, .5) for x in (-.61, .61)]; o = fest(n, (*O, 0), RZ)
    s = schriftbild('Durchschnittslohn, ein Monat', 1.14, .10, '#cda24f', '#2a2115', 'font_IT600.ttf', .84, 700); fl = Flaeche('x', -.5245, -1); fest(fl.feld(-.57, .57, .225, .325, .0, bildmat('lohn_plakette', s, .4, .1)), (*O, 0), RZ)
    # Rahmen auf Gehrung, innen ein Perlstab, unten zwei Füße in Muffen, hinten Streben
    n = Netz('rahmen'); [n.prisma(P, -.065, .065, me, 'y') for P in ([(-xa, za - .095), (xa, za - .095), (xi, za + .02), (-xi, za + .02)], [(-xi, zb - .02), (xi, zb - .02), (xa, zb + .095), (-xa, zb + .095)], [(-xa, za - .095), (-xi, za + .02), (-xi, zb - .02), (-xa, zb + .095)], [(xi, za + .02), (xa, za - .095), (xa, zb + .095), (xi, zb - .02)])]
    ec = [(-xi - .028, za - .008), (xi + .028, za - .008), (xi + .028, zb + .008), (-xi - .028, zb + .008)]
    for a, b in zip(ec, ec[1:] + ec[:1]): n.zyl((a[0], -.066, a[1]), (b[0], -.066, b[1]), .017, me, 10)
    for x in (-1, 1):
        [n.dreh([(.001, 0), (.030, 0), (.030, .012), (0, .020)], (x * (xi + .028), -.066, z), me, 12, (0, -1, 0)) for z in (za - .008, zb + .008)]
        for z, q in ((za - .038, 1), (zb + .038, -1)): n.prisma([(x * (xa - .012), z - q * .045), (x * (xa - .012), z + q * .30), (x * (xa - .092), z + q * .30), (x * (xa - .092), z + q * .035), (x * (xa - .36), z + q * .035), (x * (xa - .36), z - q * .045)][::1 if x * q > 0 else -1], -.074, -.064, me, 'y'); [schraube(n, x * (xa - u), -.074, z + q * v, .017, me, w) for u, v, w in ((.052, -.005, .4), (.052, .24, 1.2), (.30, -.005, 2.1))]
        n.dreh([(.0, 0), (.055, 0), (.055, .025), (.030, .04), (.028, .075), (.078, .135), (.088, .175), (.078, .215), (.030, .262), (.012, .30), (0, .305)], (x * (xa - .057), 0, zb + .095), me, 24)
        n.dreh([(.15, .0), (.15, .035), (.125, .05), (.10, .055), (.092, .10), (0, .10)], (x * 1.52, 0, .441), me, 28); n.zyl((x * 1.52, 0, .52), (x * 1.52, 0, za - .09), .052, me, 20)
        n.zyl((x * 1.30, .42, .44), (x * 1.30, .07, 2.75), .026, me, 10); n.dreh([(.07, 0), (.07, .02), (.03, .035), (0, .035)], (x * 1.30, .42, .441), me, 16); n.box((.12, .03, .16), (x * 1.30, .078, 2.75), me, .008)
    n.box((2 * xi - .01, .02, zb - za + .02), (0, .052, (za + zb) / 2), dk); fest(n, (*O, 0), RZ)
    # Papier, Klemmen, Pinselstrich
    h = (FX0 - .02, FX1 + .02, ZC - FH / 2 - .02, ZC + FH / 2 + .02); X, Z = np.meshgrid(np.union1d(np.linspace(-PW / 2, PW / 2, 73), h[:2]), np.union1d(np.linspace(0, PH, 91), h[2:] + FALZ)); p = gitter('papier', X, Z + PZ, yp(X, Z), bildmat('lohn_papier', papierbild(), .72, .0, .16), weg=lambda x, z: h[0] < x < h[1] and h[2] < z - PZ < h[3]); p.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .25; fest(p, (*O, 0), RZ)
    n = Netz('klemmen')
    for x, z in ((-1.25, PH), (0., PH), (1.25, PH), (-1.25, 0)): q = 1 if z else -1; y = float(yp(x, z)); n.box((.20, .020, .135), (x, y - .013, PZ + z - q * .015), me, .007); n.zyl((x - .085, y - .036, PZ + z + q * .035), (x + .085, y - .036, PZ + z + q * .035), .015, me, 10); n.box((.07, abs(y) + .05, .045), (x, (y - .02) / 2 + .02, PZ + z + q * .072), me, .006)
    fest(n, (*O, 0), RZ); u, v = np.meshgrid(np.linspace(0, 1, 150), np.linspace(-1, 1, 11)); a, b = -PW / 2 + .20, PW / 2 - .19; X = a + u * (b - a) + .016 * (1 - v * v) * (2 * u - 1); w = (.041 + .006 * np.sin(u * 7 + .5) + .003 * np.sin(u * 31 + v)) * (1 - .35 * np.exp(-u / .012) - .45 * np.exp(-(1 - u) / .02)); Z = STEUERZEILE - .036 + .075 * u + .012 * np.sin(u * 5.2) + v * w
    me_ = gitter('strich', X, Z + PZ, yp(X, Z) - .004 - .012 * (1 - v ** 4), strichfarbe(), np.stack([u, v * .5 + .5], 2)); o = fest(me_, (*O, 0), RZ); o.name = 'lohn_strich'; return o
def zaehlwerk():
    """vier Ziffernrollen hinter einer Messingblende, Punkt und Eurozeichen auf festen Rollen; Rückgabe: Materialien der vier beweglichen Rollen"""
    me = messing(); dk = farbe('#23211c', .8); B = ROLLEN; q, e, sp = B[1], B[5], .012; x0, x1 = FX0, FX1; b = x1 - x0; zc = PZ + ZC; yf = -.165; ti = .13
    n = Netz('blende'); r = .042
    for a, c, d_, f in ((x0 - r, x1 + r, zc - FH / 2 - r, zc - FH / 2), (x0 - r, x1 + r, zc + FH / 2, zc + FH / 2 + r), (x0 - r, x0, zc - FH / 2, zc + FH / 2), (x1, x1 + r, zc - FH / 2, zc + FH / 2)): n.box((c - a, ti, f - d_), ((a + c) / 2, yf + ti / 2, (d_ + f) / 2), me, .007)
    n.box((b, .01, FH), ((x0 + x1) / 2, yf + ti - .006, zc), dk); [schraube(n, x, yf, z, .011, me, w) for x, w in ((x0 - r / 2, .3), (x1 + r / 2, 1.4)) for z in (zc - FH / 2 - r / 2, zc + FH / 2 + r / 2)]
    z_, zu = bandbild('0123456789', FB); pu, _ = bandbild('.', q); eu, _ = bandbild('€', e); BI = {'lohn_ziffern': z_, 'lohn_ziffern_w': zu, 'lohn_punkt': pu, 'lohn_euro': eu}; M_ = []; x = x0; w = math.asin(FH / 2 / RR)
    for i, bb in enumerate(B):
        k = 1 if i in (1, 5) else 10; U, A = np.meshgrid(np.linspace(0, 1, 3), np.linspace(-w, w, 25)); X = x + U * bb; Y = yf + .014 + RR - RR * np.cos(A); Z = zc + RR * np.sin(A); m = rollenmat(i, ('lohn_punkt',) if i == 1 else ('lohn_euro',) if i == 5 else ('lohn_ziffern', 'lohn_ziffern_w'), BI); m.node_tree.nodes['lage'].outputs[0].default_value = .5
        fest(gitter('rolle', X, Z, Y, m, np.stack([U, A * RR / (TEILUNG * k)], 2)), (*O, 0), RZ); x += bb
        if i < 5: n.box((sp, .03, FH), (x + sp / 2, yf + .055, zc), dk); x += sp
        if k == 10: M_.append(m)
    fest(n, (*O, 0), RZ); return M_

# ====================================================================== Münzen
def muenze_netz():
    """neutrale Münze: erhabener Rand mit Rändelung, Perlkreis, ein schlichter Strahlenkranz. Unterseite bei z = 0"""
    n = Netz('muenze'); g = gold(); d = MD; R = MR; prof = [(0, 0), (R - .02, 0), (R - .006, .006), (R - .006, d - .006), (R - .014, d), (R - .045, d), (R - .055, d - .010), (R * .60, d - .010), (R * .585, d - .004), (R * .555, d - .004), (R * .54, d - .010), (0, d - .010)]; [n.dreh([a, b], (0, 0, 0), g, 56) for a, b in zip(prof, prof[1:])]          # je Absatz ein eigener Ring: scharfe Kanten, runder Umfang
    for i in range(84): a = TAU * i / 84; n.box((.010, .012, d - .018), (math.cos(a) * (R - .003), math.sin(a) * (R - .003), d / 2), g, 0, (0, 0, a))
    for i in range(30): a = TAU * i / 30; n.dreh([(.013, 0), (.010, .006), (0, .008)], (math.cos(a) * R * .74, math.sin(a) * R * .74, d - .011), g, 8)
    for i in range(12): a = TAU * i / 12; l = R * (.42 if i % 2 == 0 else .30); c, s = math.cos(a), math.sin(a); P = [(c * .05, s * .05), (c * l * .55 - s * .020, s * l * .55 + c * .020), (c * l, s * l), (c * l * .55 + s * .020, s * l * .55 - c * .020)]; k = d - .011; n.add([(*p, k) for p in P] + [(c * l * .55, s * l * .55, k + .011)], [(0, 3, 4), (3, 2, 4), (2, 1, 4), (1, 0, 4)], g)
    me = n.netz(); setort(me); return me
class Stapel:
    """Münzsäule, die als Ganzes aus einem Messingring im Pflaster fährt und oben kurz nachfedert; tau ≤ Beginn: nur die oberste Münze liegt bündig im Ring"""
    def __init__(s, me, x, y, n, t0, seed, band=False):
        r = random.Random(seed); s.n, s.t0 = n, t0; s.M = []; X, Y, _ = welt(x, y); ri = Netz('ring'); m = messing(); ri.dreh([(MR + .022, .0), (MR + .022, .010), (MR + .030, .014), (MR + .085, .014), (MR + .095, .008), (MR + .095, 0)], (0, 0, 0), m, 64); ri.dreh([(0, .0035), (MR + .023, .0035)], (0, 0, 0), farbe('#1b1a18', .9), 48)
        for i in range(8): a = TAU * (i + .5) / 8; ri.dreh([(.012, .013), (.010, .018), (0, .019)], (math.cos(a) * (MR + .058), math.sin(a) * (MR + .058), 0), m, 10)
        fest(ri, (X, Y, 0))
        for i in range(-1, n): o = link(bpy.data.objects.new('lohn_muenze', me)); j = (.013 if i < n - 1 else .008) if i > 0 and not (band and 4 <= i <= 10) else .004; o.location = (X + r.uniform(-j, j), Y + r.uniform(-j, j), 0); o.rotation_euler = (0, 0, r.random() * TAU); s.M.append((i, o))
        s.band = None
        if band:
            R = MR + .012; h = .30; w = .84; U, V = np.meshgrid(np.linspace(0, 1, 41), np.linspace(0, 1, 3)); A = (U - .5) * 2 * w; P = gitter('banderole', R * np.sin(A), V * h, -R * np.cos(A), bildmat('lohn_banderole', banderolenbild(), .6, .05)); s.band = fest(P, (X, Y, 0), RZ); A = np.linspace(w, TAU - w, 60); U, V = np.meshgrid(A, np.linspace(0, 1, 2)); q = fest(gitter('banderole2', R * np.sin(U), V * h, -R * np.cos(U), farbe('#fbf7ee', .6)), (0, 0, 0)); q.parent = s.band
        s.stell(0.)
    def stell(s, tau):
        x = tau - s.t0; h = feder(x); g = .0055 * math.sin(math.pi * cl((x - .62) / .62)) ** 2; b = (h - 1) * s.n * MD + .016
        for i, o in s.M: o.location.z = b + i * MD + max(0, i) * g; o.hide_render = o.location.z < -MD + .010
        if s.band: i = 5.2; s.band.location.z = b + i * MD + i * g; k = s.band.location.z < -.31; s.band.hide_render = k; s.band.children[0].hide_render = k

# ====================================================================== Tauben
def bunt(n, V, F, M):
    """ein Körper mit eigener Farbe je Fläche (die Rundung bleibt über Farbgrenzen glatt)"""
    k = len(n.I); n.add(V, F, M[0], True); [n.M.append(m) for m in dict.fromkeys(M) if m not in n.M]; n.I[k:] = [n.M.index(m) for m in M]
def taube(pick=0., flug=0., auf=0.):
    """Taube, Blick nach −y, Füße auf z = 0. pick = 0 … 1 pickt am Boden, flug = 0 … 1 Flügel ausgebreitet, auf = −1 … 1 Flügelschlag. Gleiche Punktfolge für alle Haltungen"""
    n = Netz('taube'); gr, hg, kr, du, sc, rs = (farbe(c, .6) for c in ('#8b94a0', '#b4bac2', '#3f6a5e', '#4c5561', '#2b2f35', '#c98477')); R = [(.215, .150, .032, .005, sc), (.150, .152, .036, .011, gr), (.095, .156, .045, .034, gr), (.045, .152, .062, .057, gr), (-.015, .150, .069, .066, gr), (-.065, .160, .059, .062, gr), (-.098, .188, .042, .044, kr), (-.112, .218, .029, .032, kr), (-.119, .243, .025, .025, du), (-.130, .264, .026, .025, du), (-.150, .266, .020, .018, sc), (-.162, .262, .008, .007, sc), (-.184, .253, .002, .002, sc)]
    a1, a2 = .62 * pick, 1.15 * pick; K = 12; C = []
    def dreh(y, z, py, pz, a): c, s = math.cos(a), math.sin(a); y, z = y - py, z - pz; return py + c * y - s * z, pz + s * y + c * z
    for i, (y, z, w, h, m) in enumerate(R):
        if i > 5: y, z = dreh(y, z, -.055, .170, a2 * min(1, (i - 5) / 3))
        C.append(dreh(y, z, .0, .115, a1))
    V = []
    for i, (c, r) in enumerate(zip(C, R)):
        t = np.subtract(C[min(i + 1, len(C) - 1)], C[max(i - 1, 0)]); t = t / np.linalg.norm(t); q = (t[1], -t[0])
        V += [(r[2] * math.cos(TAU * k / K), c[0] + q[0] * r[3] * math.sin(TAU * k / K), c[1] + q[1] * r[3] * math.sin(TAU * k / K)) for k in range(K)]
    bunt(n, V, [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(len(R) - 1) for k in range(K)], [R[i + 1][4] if i else sc for i in range(len(R) - 1) for k in range(K)])
    for sx in (-1, 1):     # Flügel als flache Linse mit zwei dunklen Binden
        P, NA, NB = [], 9, 5
        for j in (1, -1):
            for a in range(NA):
                u = a / (NA - 1)
                for b in range(NB): v = b / (NB - 1) * 2 - 1; s_ = math.sin(math.pi * (.12 + .80 * u)) ** .6; y, z = dreh(-.070 + .235 * u, .170 - .012 * u + v * .043 * s_, 0, .115, a1); x = .057 + .018 * math.sin(math.pi * min(1, u + .18)) + (.006 if j > 0 else -.004) * (1 - v * v); sp = u ** .85; X = .05 + .33 * sp; Y = -.045 + .06 * u + (v * .5 + .5) * (.115 * s_); ZZ = .185 + auf * (.20 * sp ** 1.4) + .004 * j; P.append((sx * (x + (X - x) * flug), y + (Y - y) * flug, z + (ZZ - z) * flug))
        F = [(j * NA * NB + a * NB + b, j * NA * NB + a * NB + b + 1, j * NA * NB + (a + 1) * NB + b + 1, j * NA * NB + (a + 1) * NB + b)[::1 if (j == 0) == (sx < 0) else -1] for j in (0, 1) for a in range(NA - 1) for b in range(NB - 1)]
        bunt(n, P, F, [{3: sc, 5: sc, 7: du}.get((i // (NB - 1)) % (NA - 1), hg) for i in range(len(F))])
    for sx in (-1, 1):
        n.zyl((sx * .026, .012, .110), (sx * .028, .004, .006), .006, rs, 6); [n.zyl((sx * .028, .004, .006), (sx * .028 + dx, .004 + dy, .004), .004, rs, 5) for dx, dy in ((0, -.040), (-.018, -.032), (.018, -.032), (0, .024))]
    return n
class Tauben:
    """Punkte (x, y, Drehung) vor dem Aufsteller. Die meisten trippeln in einer Runde, die im Video ganzzahlig aufgeht; zwei weichen den Münzen mit einem Flatterhüpfer aus"""
    def __init__(s, laufend, fluechtig):
        t = taube(); me = t.netz(); setort(me); V = [np.concatenate(taube(*a).V).astype(np.float32).ravel() for a in ((1, 0, 0), (0, 1, 1), (0, 1, -1))]; s.L = laufend; s.F = fluechtig; s.O = []
        for i in range(len(laufend) + len(fluechtig)):
            o = link(bpy.data.objects.new('lohn_taube', me.copy())); o.shape_key_add(name='Basis'); k = []
            for j, v in enumerate(V): q = o.shape_key_add(name=f'k{j}'); q.data.foreach_set('co', v); q.value = 0.; k.append(q)
            o.scale = (1.12 + .06 * (i % 3),) * 3; s.O.append((o, k))
    def pose(s, t, tau):
        for i, (o, k) in enumerate(s.O):
            if i < len(s.L):
                P, n = s.L[i][0], s.L[i][1]; T = zeit.L / n; u = ((t / T + s.L[i][2]) % 1.) * len(P); j = int(u) % len(P); u -= int(u); (x0, y0), (x1, y1) = P[j], P[(j + 1) % len(P)]; d = T / len(P); g = 1.1 / d          # erst picken, dann weitertrippeln
                w = lambda a, b: math.atan2(b[0] - a[0], -(b[1] - a[1])); wa, wb = w(P[j - 1], P[j]), w(P[j], P[(j + 1) % len(P)]); dw = (wb - wa + math.pi) % TAU - math.pi; q = s5(1 - g, 1, u); rz = wa + dw * s5(1 - 1.9 * g, 1 - .9 * g, u); x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
                z = .006 * abs(math.sin(q * math.pi * 5)); pk = 0.; e = u * d
                for m in range(int((d - 2.6) / .85)): pk = max(pk, math.sin(math.pi * cl((e - .5 - m * .85 - .22 * math.sin(m * 2.4 + i)) / .55)) ** 2 * (1 if (m * 7 + i * 3) % 5 else 0))
                W = (pk, 0., 0.)
            else:
                (x0, y0, r0), (x1, y1, r1), a, dau = s.F[i - len(s.L)]; u = cl((tau - a) / dau); q = u * u * (3 - 2 * u); x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q; z = .55 * math.sin(math.pi * u) ** 1.3; rz = r0 + (r1 - r0) * s5(0, .5, u); f = s5(0, .14, u) * (1 - s5(.84, 1., u)); c = .5 + .5 * math.cos(TAU * 5 * u); e = (t % (zeit.L / 14)) if u in (0., 1.) else 9.; W = (math.sin(math.pi * cl((e - .6 - .5 * (i % 2)) / .55)) ** 2, f * c, f * (1 - c))
            o.location = welt(x, y, .004 + z); o.rotation_euler = (0, 0, rz + RZ)
            for a_, b_ in zip(k, W): a_.value = b_

# ====================================================================== Café, Fahrrad
def stuhl_netz(c='#c9a878'):
    """Kaffeehausstuhl: runder Sitz mit Geflecht, gebogene Lehne aus Rundholz, ausgestellte Beine. Lehne nach +y"""
    n = Netz('stuhl'); h = holz('#6b4327', '#472b18', 2, .38, .3); f = farbe(c, .75); n.dreh([(.17, .435), (.205, .435), (.212, .447), (.205, .460), (.17, .460)], (0, 0, 0), h, 28); n.dreh([(0, .452), (.172, .452)], (0, 0, 0), f, 28)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)): n.zug([(sx * .15, sy * .14, .44), (sx * .165, sy * .155, .25), (sx * .195, sy * .185, .0)], [.015, .014, .012], h, 8)
    n.ring(.155, (0, 0, .24), h, .008, 24, 6, (0, 0, 1)); n.zug([(-.165 * math.cos(a) * (1 if abs(math.cos(a)) < .99 else 1), .165 + .055 * math.sin(a), .44 + .42 * math.sin(a) ** .8) for a in np.linspace(0.02, math.pi - .02, 18)], .014, h, 8); n.zug([(-.098 * math.cos(a), .168 + .045 * math.sin(a), .44 + .31 * math.sin(a) ** .8) for a in np.linspace(0.02, math.pi - .02, 14)], .009, h, 8); return n
def tisch_netz():
    n = Netz('tisch'); e = farbe('#23282a', .42, .6); n.dreh([(0, .715), (.345, .715), (.362, .722), (.362, .736), (.350, .742), (0, .742)], (0, 0, 0), marmor(), 40); n.dreh([(.364, .717), (.372, .722), (.372, .738), (.363, .741)], (0, 0, 0), messing(), 40); n.dreh([(.12, .714), (.10, .690), (.035, .66), (.026, .40), (.040, .36), (.026, .32), (.030, .12), (.055, .085), (.03, .06), (0, .06)], (0, 0, 0), e, 20)
    for i in range(3): a = TAU * i / 3 + .5; n.zug([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((.03, .10), (.12, .115), (.22, .06), (.285, .016))], [.022, .020, .016, .014], e, 8); n.dreh([(0, 0), (.026, 0), (.026, .012), (0, .018)], (math.cos(a) * .285, math.sin(a) * .285, .001), e, 12)
    return n
def tasse(n, x, y, z, w=0.):
    p = farbe('#f4f1ea', .22, 0, .4); n.dreh([(0, 0), (.040, 0), (.074, .012), (.076, .015), (.040, .006), (0, .006)], (x, y, z), p, 24); n.dreh([(0, .007), (.022, .007), (.026, .012), (.041, .050), (.043, .060), (.039, .060), (.036, .048), (0, .048)], (x, y, z), p, 24); n.dreh([(0, .0535), (.0375, .0535)], (x, y, z), farbe('#4a2a17', .2), 20); n.ring(.014, (x + math.cos(w) * .050, y + math.sin(w) * .050, z + .036), p, .0045, 14, 6, (-math.sin(w), math.cos(w), 0)); n.box((.075, .009, .004), (x - .01, y - .056, z + .018), farbe('#c4c8ca', .2, 1.), .001, (0, 0, w + .4))
def kuchen(n, x, y, z, w=0.):
    p = farbe('#f4f1ea', .22, 0, .4); n.dreh([(0, 0), (.06, 0), (.105, .014), (.105, .018), (.06, .007), (0, .007)], (x, y, z), p, 28); X = n.X; n.X = X @ lage((x, y, z + .009), (0, 0, w)); T = [(-.05, -.035), (.055, 0), (-.05, .035)]; [n.prisma(T, a, b, farbe(c, .7), 'z') for a, b, c in ((0, .020, '#b98149'), (.020, .030, '#f3e6c4'), (.030, .048, '#b98149'), (.048, .058, '#f6ecd4'))]; n.dreh([(.012, 0), (.013, .010), (0, .018)], (-.028, 0, .058), farbe('#3c3f6b', .3), 10); n.X = X
def schirm(x, y, r=1.42):
    """Sonnenschirm mit acht Bahnen, Volant und Streben; Rückgabe: das Dach (schwingt ganz leicht im Wind)"""
    h = holz('#9a6a3c', '#734a26', 2, .4, .3); n = Netz('mast'); n.zyl((0, 0, .10), (0, 0, 2.82), .024, h, 12); n.dreh([(0, 0), (.22, 0), (.23, .015), (.23, .055), (.20, .075), (.07, .085), (.05, .10), (.045, .24), (.03, .25), (0, .25)], (0, 0, .001), beton('#a9a59b', False), 32); n.dreh([(.0, 2.08), (.045, 2.08), (.045, 2.15), (.0, 2.15)], (0, 0, 0), messing(), 16); fest(n, (x, y, 0))
    A, B = farbe('#f4ecd8', .85), farbe('#4b7796', .85); n = Netz('schirm'); K, J = 8, 6; prof = [(0, .60), (.22, .555), (.55, .42), (.88, .255), (1.18, .085), (1.40, -.06)]; f = r / 1.40
    for i in range(K):
        V, F = [], []
        for q, (rr, z) in enumerate(prof):
            for j in range(J + 1): u = j / J; a = (i + u) * TAU / K; s = 1 - .035 * math.sin(math.pi * u) * rr; V.append((math.cos(a) * rr * f * s, math.sin(a) * rr * f * s, z - .055 * math.sin(math.pi * u) * rr))
        for j in range(J + 1): u = j / J; V.append((V[-J - 1][0] * 1.004, V[-J - 1][1] * 1.004, V[-J - 1][2] - .13 - .055 * math.sin(math.pi * u)))
        F = [(q * (J + 1) + j, q * (J + 1) + j + 1, (q + 1) * (J + 1) + j + 1, (q + 1) * (J + 1) + j) for q in range(len(prof)) for j in range(J)]; n.add(V, F, B if i % 2 else A, [k < J * (len(prof) - 1) for k in range(len(F))]); a = i * TAU / K; c, s = math.cos(a), math.sin(a); n.zug([(c * rr * f, s * rr * f, z - .018) for rr, z in prof[1:]], .008, h, 6); n.zyl((c * .035, s * .035, -.36), (c * .80 * f, s * .80 * f, .275), .008, h, 6); n.dreh([(.014, 0), (.014, .02), (0, .03)], (c * 1.40 * f, s * 1.40 * f, -.065), messing(), 8)
    n.dreh([(.24, .545), (.10, .625), (.02, .655), (.02, .66), (.034, .69), (.034, .71), (.012, .74), (0, .745)], (0, 0, 0), h, 20); o = fest(n, (x, y, 2.44)); return o
def lavendel(x, y, b, rz, seed):
    """Holzkasten mit Lavendel"""
    n = Netz('kasten'); h = holz('#9b7147', '#74502f', 0); [n.box((b, .022, .098), (0, s * .19, .09 + i * .104), h, .006) for s in (-1, 1) for i in range(4)]; [n.box((.022, .36, .098), (s * (b / 2 - .011), 0, .09 + i * .104), h, .006) for s in (-1, 1) for i in range(4)]; [n.box((.05, .05, .47), (p * (b / 2 - .04), q * .165, .235), h, .006) for p in (-1, 1) for q in (-1, 1)]; n.box((b - .05, .34, .02), (0, 0, .42), farbe('#4a3524', .95)); r = np.random.default_rng(seed); gr = [farbe(c, .8) for c in ('#7f9468', '#657d55')]; bl = [farbe(c, .75) for c in ('#8f7fc4', '#7566ad', '#a796d6')]
    for i in range(int(230 * b)):
        px, py = r.uniform(-b / 2 + .06, b / 2 - .06), r.uniform(-.14, .14); l = r.uniform(.20, .38); d = np.array((px * .35 + r.normal() * .07, py * 1.0 + r.normal() * .07, l)); w = r.random() * TAU; s = np.array((math.cos(w), math.sin(w), 0)) * .006; p = np.array((px, py, .42)); e = p + d; n.add([p - s, p + s, e + s * .5, e - s * .5], [(0, 1, 2, 3)], gr[i % 2])
        if i % 5 != 4: k = d / np.linalg.norm(d); n.zyl(e - k * .02, e + k * r.uniform(.06, .10), .013, bl[i % 3], 5, .005)
    for i in range(int(260 * b)): p = np.array((r.uniform(-b / 2 + .04, b / 2 - .04), r.uniform(-.16, .16), .42 + r.uniform(0, .10))); a = r.normal(size=3); a /= np.linalg.norm(a); c = np.cross(a, r.normal(size=3)); c /= np.linalg.norm(c); n.add([p + a * .045, p + c * .010, p - a * .045, p - c * .010], [(0, 1, 2, 3)], gr[i % 2])
    fest(n, (x, y, .002), rz)
def cafe():
    """zwei Tische, vier Stühle, Schirm, Gäste, Bedienung, Kreidetafel, Lavendel; alles in Stadtkoordinaten. Rückgabe: Schirmdach"""
    st = stuhl_netz().netz(); setort(st); ti = tisch_netz().netz(); setort(ti); A, B = (8.95, -26.1), (9.35, -22.1)          # die Laterne der Staatskasse steht bei (8,4 | −24,3)
    def platz(M, w, r, wer=None):
        x, y = M[0] + math.cos(w) * r, M[1] + math.sin(w) * r; rz = w - math.pi / 2; kopie(st, (x, y, .002), rz, name='stuhl')
        if wer: figuren.mensch(wer, 'sitzt', (x, y, .012), rz)
    [kopie(ti, (*M, .002), .4 * i, name='tisch') for i, M in enumerate((A, B))]; platz(A, math.radians(205), .80, 'p6'); platz(A, math.radians(28), .80, 'p3'); platz(B, math.radians(190), .68); platz(B, math.radians(-50), .80, 'p9'); platz(B, math.radians(65), .68)
    n = Netz('gedeck'); z = .744; n.X = lage((*A, 0)); tasse(n, -.20, -.10, z, 2.4); tasse(n, .20, .10, z, -.8); kuchen(n, .02, -.22, z, 1.); n.dreh([(0, 0), (.026, 0), (.030, .10), (.028, .10), (.024, .006), (0, .006)], (-.05, .21, z), glas((.93, .97, .97), .6), 16); n.X = lage((*B, 0)); tasse(n, .02, -.20, z, .3); [n.box((.30, .21, .004), (-.10, .08, z + .003 + i * .005), farbe(c, .9), 0, (0, 0, .5 + i * .06)) for i, c in enumerate(('#e9e6dc', '#f4f1e8'))]; [n.box((.24 - .1 * (i % 2), .008, .001), (-.10 + .035 * i - .05, .08 + .06 - .03 * i, z + .0115), farbe('#7b7d7c', .9), 0, (0, 0, .56)) for i in range(4)]; n.dreh([(0, 0), (.022, 0), (.026, .05), (.018, .07), (.018, .085), (0, .09)], (.12, .12, z), farbe('#dfe3e2', .2, .3), 14); fest(n)
    # Bedienung mit Schürze und Block
    x, y = 8.00, -25.25; rz = math.radians(48); figuren.mensch('p5', 'handy', (x, y, .002), rz); P = figuren.punkte('p5', 'handy'); F = figuren._daten('p5')[0]; q = (np.abs(P[:, 0]) < .175) & (P[:, 2] > .50) & (P[:, 2] < 1.04) & (P[:, 1] < .02); f = F[q[F].all(1)]; N = np.zeros_like(P); nn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(N, F[:, k], nn) for k in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; f = f[N[f].mean(1)[:, 1] < -.05]; ix = np.unique(f); neu = {int(v): i for i, v in enumerate(ix)}; me = bpy.data.meshes.new('schuerze'); me.from_pydata((P[ix] + N[ix] * .009).tolist(), [], [tuple(neu[int(v)] for v in g) for g in f]); me.materials.append(farbe('#2f4a44', .85)); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.update(); fest(me, (x, y, .002), rz)
    # Klapptafel
    n = Netz('tafel'); br = holz('#7a4c2a', '#54311b', 2); M = lage((*welt(-2.78, -.25), 0), (0, 0, RZ + .22)); n.X = M
    for q in (-1, 1): n.X = M @ lage((0, q * .20, .53), (q * .26, 0, 0)); [n.box((.045, .035, 1.06), (s * .315, 0, 0), br, .006) for s in (-1, 1)]; [n.box((.585, .035, .045), (0, 0, z), br, .006) for z in (.505, -.42)]; n.box((.585, .014, .90), (0, 0, .045), farbe('#26302d', .8))
    fest(n); b = Flaeche('x', 0, -1).feld(-.29, .29, -.395, .48, .0, bildmat('lohn_tafel', tafelbild(), .85, 0.)); o = fest(b); o.matrix_world = M @ lage((0, -.20, .53), (-.26, 0, 0)) @ lage((0, -.009, 0)); lavendel(7.85, -29.14, 1.1, math.pi / 2 + .02, 3); lavendel(7.90, -21.0, 1.2, math.pi / 2 - .02, 4); return schirm(*A)
def fahrrad():
    x, y = 8.02, -30.75; n = Netz('buegel'); g = farbe('#8b9296', .35, .8); n.zug([(-.38, 0, 0), (-.38, 0, .70), (-.30, 0, .79), (.30, 0, .79), (.38, 0, .70), (.38, 0, 0)], .024, g, 12); [n.dreh([(.055, 0), (.055, .008), (.03, .014), (0, .014)], (s * .38, 0, .001), g, 16) for s in (-1, 1)]; fest(n, (x, y, 0), math.pi / 2)
    M = lage((x + .075, y - .05, .002), (0, 0, -math.pi / 2 + .035)) @ lage((0, 0, 0), (-.045, 0, 0)); me = rad_netz('#3e7f74'); setort(me); o = link(bpy.data.objects.new('rad', me)); o.matrix_world = M; n = Netz('korb'); n.X = M; f = holz('#b98d55', '#8d6535', 0, .7); s = farbe('#17191b', .5); m = farbe('#c4c8ca', .25, 1.)
    for i in range(6): z = .80 + i * .038; k = 1 + i * .035; n.zug([(.60 + dx * .115 * k, dy * .155 * k, z) for dx, dy in ((-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8))], .010 if i < 5 else .014, f, 6, True)
    for i in range(22): a = TAU * i / 22; c, q = math.cos(a), math.sin(a); r = 1 / max(abs(c), abs(q)); n.zyl((.60 + c * r * .108, q * r * .148, .79), (.60 + c * r * .130, q * r * .176, .995), .006, f, 5)
    n.box((.21, .28, .012), (.60, 0, .795), f, .004); n.zug([(.53, .05, .90), (.58, -.02, 1.08), (.63, -.09, 1.26)], [.028, .036, .022], farbe('#c98f4b', .8), 10); n.box((.13, .15, .24), (.62, .065, .925), farbe('#c9a77c', .9), .012, (.05, .06, .2)); n.dreh([(.05, 0), (.055, .03), (.03, .05), (0, .055)], (.62, -.08, .81), farbe('#7f9a4c', .5), 14)
    for x_ in (-.52, .52): n.zug([(x_ + .365 * math.cos(a), 0, .35 + .365 * math.sin(a)) for a in np.linspace(.35, 2.9, 14)], .012, s, 6)            # Schutzbleche, Gepäckträger, Kettenschutz, Licht, Klingel
    n.box((.36, .11, .012), (-.56, 0, .745), m, .003); [n.zyl((-.66, q * .045, .74), (-.52, q * .035, .36), .005, m, 6) for q in (-1, 1)]; n.box((.42, .018, .06), (-.32, -.055, .345), farbe('#2b5f57', .4, .2), .008); n.dreh([(.030, 0), (.034, .03), (.030, .035), (0, .036)], (.405, 0, .84), m, 16, (1, 0, 0)); n.dreh([(.018, 0), (.018, .008), (.010, .018), (0, .02)], (.33, -.15, 1.012), m, 12); n.zyl((-.12, -.10, .32), (-.02, -.10, .19), .008, m, 6); n.box((.09, .035, .02), (-.015, -.13, .185), s, .004); n.zyl((-.12, .10, .32), (-.22, .10, .45), .008, m, 6); n.box((.09, .035, .02), (-.225, .13, .455), s, .004); fest(n)
def tasche(x, y, rz):
    """lederne Umhängetasche neben den Füßen"""
    n = Netz('tasche'); l = farbe('#7a4a2b', .55, 0, .15, .2); d = farbe('#5a3520', .5, 0, .15); m = messing(); n.box((.38, .11, .27), (0, 0, .137), l, .025); n.box((.385, .012, .17), (0, -.060, .185), d, .005); n.box((.384, .125, .012), (0, 0, .274), d, .005); [n.box((.028, .016, .19), (s * .11, -.066, .165), l, .004) for s in (-1, 1)]; [n.box((.036, .010, .030), (s * .11, -.075, .115), m, .003) for s in (-1, 1)]; n.zug([(-.19, 0, .26), (-.17, .02, .36), (-.05, .07, .33), (.08, .10, .12), (.17, .10, .02), (.21, .06, .02), (.20, .0, .25)], .011, d, 8); fest(n, (*welt(x, y)[:2], .003), rz + RZ)

# ====================================================================== Baustein
class Teil:
    def __init__(s, S=None):
        vor = set(bpy.data.objects); s.K = karte(); s.strich = aufsteller(); s.fort = s.strich.data.materials[0].node_tree.nodes['fort'].outputs[0]; s.R = [m.node_tree.nodes for m in zaehlwerk()]; me = muenze_netz(); s.S = [Stapel(me, x, y, n, t0, i + 5, i == 0) for i, (x, y, n, t0) in enumerate(STAPEL)]
        n = Netz('fries'); dk = platten('#8d8574', '#5f584a', .16, .16, .5, .85, .01, .2); [n.box(g, c, dk) for g, c in (((5.02, .16, .02), (0, -.94, .0005)), ((5.02, .16, .02), (0, 1.04, .0005)), ((.16, 1.82, .02), (-2.43, .05, .0005)), ((.16, 1.82, .02), (2.43, .05, .0005)))]; fest(n, (*O, 0), RZ); s.dach = cafe(); fahrrad(); tasche(PERSON[0] + .36, PERSON[1] - .16, .5)
        rz = math.atan2(-1., -.16) + RZ; s.mensch, s.arm, _ = figuren.bewegt('p1', [f'f{i}' for i in range(8)], welt(*PERSON, .003), rz)
        s.T = Tauben(((((-.35, -2.00), (.10, -2.45), (.42, -1.95), (-.10, -1.45)), 3, .0), (((.40, -3.15), (.82, -3.45), (.95, -3.08)), 3, .37), (((1.75, -3.35), (2.20, -3.55), (2.50, -3.22)), 2, .62), (((-2.70, .25), (-2.95, .75), (-2.68, 1.0)), 2, .2)), (((1.36, -2.08, -.9), (.45, -1.24, -2.31), .44, .80), ((2.98, -2.38, 2.5), (3.85, -2.20, 1.77), .86, .85)))
        s.obj = [o for o in bpy.data.objects if o not in vor]
        for o in s.obj:
            if not o.name.startswith('lohn'): o.name = 'lohn:' + o.name
        s.alt = None; s.pose(0., None)
    def pose(s, t, cam):
        tau = s.K(t); s.T.pose(t, tau); a = TAU * t / zeit.L; s.dach.rotation_euler = (.007 * math.sin(13 * a), .006 * math.sin(9 * a), 0.)
        if tau == s.alt: return
        s.alt = tau; p = ss(*STRICH, tau); s.fort.default_value = p; s.strich.hide_render = p <= 0; Z0, Z1 = ziffern(s.K(t - .01)), ziffern(s.K(t + .01))
        for N, z, a0, a1 in zip(s.R, ziffern(tau), Z0, Z1): N['lage'].outputs[0].default_value = 1 - (z % 10 + .5) / 10; N['tempo'].outputs[0].default_value = cl((abs(a1 - a0) - .10) / .28)
        [q.stell(tau) for q in s.S]; s.arm(7 * s5(ARM[0], ARM[1], tau) - 3.6 * s5(ARM[2], ARM[3], tau))
if __name__ == '__main__': print('T0', round(T0, 2), karte().P, karte().z); papierbild().save(os.path.join(sys.argv[1], 'papierbild.png'))
