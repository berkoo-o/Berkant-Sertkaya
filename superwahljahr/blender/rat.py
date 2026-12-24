"""Superwahljahr, Baustein „Bundesrat und die gestoppte Prämie“: Halbkreis mit 69 Plätzen, 22 Kugeln in den Landesfarben, Bündel 1.000 €, Stempel GESTOPPT.
Aufruf:  R = rat.bauen();  R.setze(t)  je Bild;  pose.mov += R.mov;  pose.vals += R.vals;  R.gestoppt_ort() = Mitte des Abdrucks (Weltpunkt).
Alles ist eine reine Funktion von t. Eigene Materialien heißen rat_*, damit nichts mit der Karte zusammenstößt."""
import sys, os; sys.dont_write_bytecode = True
from st_tafel_teile import *
from g_teile import Bau, G_, lage, _map, _rau, _bump, _mal, _misch, _bereich
from krlib import *
import plan

X0, Y0 = plan.RATM; ZT_ = plan.ZTISCH; R_AUS = plan.RATR - .075
REIHEN = ((.440, 12), (.570, 15), (.700, 19), (.830, 23))            # Radius, Plätze: zusammen 69
ZR = tuple(-.035 + .055 * k for k in range(4)); ZI = -.075       # Höhe der vier Stufen, Boden in der Mitte
FOLGE = ('SL', 'NW', 'HB', 'NI', 'SH')                           # von links; so kreuzen sich die Bahnen nicht
KR = .0265; SITZH = .050                                         # Kugelradius, Oberkante Sitzpolster über der Stufe
TAKT, FLUG = .040, 1.06                                          # Abstand der Kugeln, Flugzeit → die letzte liegt bei 59,24 s
HUB = (.035, .017, -.008, .037, .043, .040, .022, -.048, .006, -.060, .013, .036, -.014, .067, .018, .011, -.011, -.038, .019, -.001, -.060, .090)      # Bogenhöhe je Kugel, so gesucht, dass immer mindestens 0,04 Luft zwischen zwei Kugeln bleibt
AUS0, AUS1 = 67.95, 68.35                                        # danach (außerhalb des Bildes) wieder der Zustand von Bild 0
# Bündel und Pult
PN = math.radians(18.); PB, PL = .80, .455                       # Neigung, Breite, Länge der Schräge
PY = 2.785; PF = .056                                            # Vorderkante des Pults (y) und ihre Höhe über dem Tisch
NW_, NH = .60, .32; LAGE = .0042; NDICK = .0026; DREHP = -.27    # Schein: Breite, Höhe; Abstand der Lagen; Drehpunkt des Fächers unter der Scheinmitte
FAECHER = [(0, 0)] + [(q * a, 0) for a in (2.25, 4.5, 6.75, 9.) for q in (1, -1)] + [(0, .040)]      # Drehung in Grad, Versatz nach oben; vorn → hinten
ST_B, ST_H, ST_R = .52, .122, math.radians(8.)                   # Abdruck: Breite, Höhe, Schräglage
ST_M = (0., -.062)                                               # seine Mitte auf dem Schein
STEMPEL_AN, STEMPEL_AB, STEMPEL_WEG = plan.STOPP - .50, plan.STOPP + .11, plan.STOPP + .75
SH = 2.35                                                        # Höhe, aus der er kommt (entlang der Achse)
NEUTRAL = '#d9d3c6'

# =====================================================================  Materialien
def holz(name, hell, dunkel, achse='x', welt=False, rough=.40, coat=.15, poren='#6d4a2c', lagen=False, sc=1.):
    """Holz mit gestreckter Maserung; welt = Weltkoordinaten (nur für Ruhendes), lagen = Sperrholzschichten an senkrechten Flächen"""
    def f(nt, b):
        k = K(nt); L = nt.links; q = {'x': (1.3, 18, 18), 'y': (18, 1.3, 18), 'z': (18, 18, 1.3)}[achse]
        def feld(m_, scale, det, a, c, verz=0.):
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = tuple(i * sc for i in m_); mp.inputs['Location'].default_value = (3.7, 1.3, .6); L.new(k.geo('Position') if welt else k.koord(), mp.inputs[0]); return _rau(nt, mp.outputs[0], scale, det, a, c, verz=verz)
        m1 = feld(q, 1.3, 6, .30, .72, .9); m2 = feld(tuple(i * 5 for i in q), 2.4, 3, .50, .80); fl = feld((1, 1, 1), 1.7, 3, .3, .7)
        c = k.mix(m1, hell, dunkel); c = k.mix(k.m('MULTIPLY', m2, .30), c, poren); c = _mal(nt, c, k.glatt(fl, 0., 1., .92, 1.06))
        if lagen:
            P = k.xyz(k.geo('Position')); z = k.m('DIVIDE', k.m('SUBTRACT', P[2], ZT_), .0110); fr = k.m('FRACT', z); zw = k.m('FRACT', k.m('MULTIPLY', k.m('FLOOR', z), .5)); w = feld((9, 9, 70), 2., 4, .3, .7)
            s_ = k.mix(k.glatt(zw, .2, .3), '#ead3a8', '#d3b07e'); s_ = k.mix(k.m('MULTIPLY', w, .35), s_, '#cfa671'); fu = k.m('ADD', k.glatt(fr, .0, .10, 1., 0.), k.glatt(fr, .92, 1., 0., 1.), zu=True); s_ = k.mix(k.m('MULTIPLY', fu, .30), s_, '#8a6238')
            n = k.xyz(k.geo('True Normal')); c = k.mix(k.glatt(k.m('ABSOLUTE', n[2]), .45, .80, 1., 0.), c, s_)
        L.new(c, b.inputs['Base Color']); L.new(k.glatt(m1, 0., 1., rough - .05, rough + .09), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .2; L.new(_bump(nt, m2, .10, .0015), b.inputs['Normal'])
    return G_(name, f)
def birke_(): return holz('rat_birke', '#ead9b8', '#d3b98c', welt=True, lagen=True, rough=.46, coat=.1)
def nuss(): return holz('rat_nuss', '#8a5a37', '#5a3620', welt=True, rough=.34, coat=.35, poren='#3a2012')
def nuss_o(): return holz('rat_nuss_o', '#8f5e3a', '#5d3822', welt=False, rough=.34, coat=.35, poren='#3a2012')
def ms_(): return messing('rat_messing', '#dcae57', .26)
def filz():
    def f(nt, b):
        k = K(nt); g = _rau(nt, _map(nt, (1, 1, 1)), 420., 3, .3, .7); nt.links.new(k.mix(g, '#a9a79f', '#c2c0b7'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Sheen Weight'].default_value = .3; nt.links.new(_bump(nt, g, .35, .0010), b.inputs['Normal'])
    return G_('rat_filz', f)
def stoff():
    """Bezug der Sessel: Farbe = Objektfarbe, ihr Alpha = Aufleuchten"""
    def f(nt, b):
        k = K(nt); L = nt.links; oi = nt.nodes.new('ShaderNodeObjectInfo'); g = _rau(nt, _map(nt, (1, 1, 1)), 900., 3, .3, .7); fl = _rau(nt, _map(nt, (1, 1, 1)), 40., 3, .3, .7)
        L.new(_mal(nt, oi.outputs['Color'], k.m('MULTIPLY', k.glatt(g, 0., 1., .92, 1.05), k.glatt(fl, 0., 1., .95, 1.04))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Sheen Weight'].default_value = .25; b.inputs['Sheen Roughness'].default_value = .4
        L.new(oi.outputs['Color'], b.inputs['Emission Color']); L.new(k.m('MULTIPLY', oi.outputs['Alpha'], 1.), b.inputs['Emission Strength']); L.new(_bump(nt, g, .15, .0006), b.inputs['Normal'])
    return G_('rat_stoff', f)
def kugelmat():
    def f(nt, b): oi = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(oi.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .22; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .03
    return G_('rat_kugel', f)
def matt(name, c, r=.5, coat=0.):
    def f(nt, b): b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = r; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    return G_(name, f)
def bildmat(name, arr, rough=.6, alpha=None):
    """bedrucktes Papier; alpha = zweites Bild (Deckung)"""
    def f(nt, b):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(arr, name); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
        if alpha is not None: a = nt.nodes.new('ShaderNodeTexImage'); a.image = img_to_blender(alpha, name + '_a', 'Non-Color'); a.interpolation = 'Linear'; a.extension = 'EXTEND'; nt.links.new(a.outputs[0], b.inputs['Alpha'])
    return G_(name, f)

# =====================================================================  Druckbilder
def _text(d, xy, s, px, c, file='font_IT800.ttf', sp=0., anchor='mm'):
    """Text mit Laufweite, Mitte bei xy (Höhe nach Versalien)"""
    f = pil_font(file, px); B = [f.getlength(q) for q in s]; w = sum(B) + sp * px * (len(s) - 1); x = xy[0] - (w / 2 if anchor[0] == 'm' else w if anchor[0] == 'r' else 0); y = xy[1] + px * .364
    for q, b_ in zip(s, B): d.text((x, y), q, font=f, fill=c, anchor='ls'); x += b_ + sp * px
    return w
def bild_schein(W=1500, H=800):
    """frei gestalteter Musterschein: helles Grün, Linienrosette, Wellenlinien, Zahl 100 und MUSTER (keine Nachbildung einer echten Banknote)"""
    q = 2; im = Image.new('RGB', (W * q, H * q), hexrgb('#dcead9')); a = np.asarray(im).astype(float) / 255; Y, X = np.mgrid[0:H * q, 0:W * q]; x, y = X / (W * q), Y / (H * q)
    v = .5 + .5 * np.sin(x * 5.2 + 1.2 * np.sin(y * 3.1)); a = a * (1 - .16 * v[..., None]) + np.array([.74, .87, .77]) * .16 * v[..., None]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); g1, g2, g3 = hexrgb('#a9cbb0'), hexrgb('#5f9b76'), hexrgb('#2e6b4d')
    for i in range(26): P = [(xx * q, (H * (.06 + .88 * i / 25) + 13 * math.sin(xx / 74 + i * .55) + 6 * math.sin(xx / 31 - i * .3)) * q) for xx in range(0, W + 9, 9)]; d.line(P, fill=g1, width=3)
    cx, cy = W * .5 * q, H * .5 * q
    d.ellipse([cx - 285 * q, cy - 285 * q, cx + 285 * q, cy + 285 * q], fill=hexrgb('#d3e6d3'))
    for i in range(18): r0, r1 = 268, 150; P = [((W * .5 + (r0 * math.cos(u) * .5 + (r0 * .5) * math.cos(u) + r1 * .14 * math.cos(9 * u + i * TAU / 18))) * q, (H * .5 + (r0 * math.sin(u) + r1 * .14 * math.sin(9 * u + i * TAU / 18))) * q) for u in np.linspace(0, TAU, 361)]; d.line(P, fill=g2, width=3)
    for i in range(14): P = [((W * .5 + (120 + 58 * math.sin(6 * u + i * TAU / 14)) * math.cos(u)) * q, (H * .5 + (120 + 58 * math.sin(6 * u + i * TAU / 14)) * math.sin(u)) * q) for u in np.linspace(0, TAU, 361)]; d.line(P, fill=g2, width=3)
    for e, w, c in ((22, 7, g3), (36, 3, g2)): d.rounded_rectangle([e * q, e * q, (W - e) * q, (H - e) * q], 26 * q, outline=c, width=w * q // 2)
    for x_, an in ((62, 'lm'), (W - 62, 'rm')): _text(d, (x_ * q, 112 * q), '100', 118 * q, g3, sp=-.02, anchor=an)
    for x_, w in ((168, 'MUSTER'), (W - 168, 'EURO')): _text(d, (x_ * q, 204 * q), w, 46 * q, g2, sp=.05)
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
BB, BH = .345, .325                                              # Banderole: Breite, sichtbare Höhe vorn
def bild_band(W=1300):
    H = round(W * BH / BB); im = Image.new('RGB', (W, H), hexrgb('#f3ecdc')); d = ImageDraw.Draw(im)
    for x in (26, W - 26 - 12): d.rectangle([x, 0, x + 12, H], fill=hexrgb('#c79a45'))
    for x in (52, W - 52 - 4): d.rectangle([x, 0, x + 4, H], fill=hexrgb('#c79a45'))
    _text(d, (W / 2, H * .200), '1.000 €', 322, hexrgb('#1d2430'), sp=-.02); a = np.asarray(im).astype(np.float32) / 255; n = gaussian_filter(np.random.default_rng(5).normal(0, 1, (H, W)), 2.2); return np.clip(a * (1 + .035 * n[..., None] / n.std() * .5), 0, 1)
def bild_stempel(W=1560):
    """Deckung des Abdrucks: Rahmen und Schrift mit leicht ungleichmäßiger Farbe"""
    H = round(W * ST_H / ST_B); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); e = 9; d.rounded_rectangle([e, e, W - e, H - e], 44, outline=255, width=30); d.rounded_rectangle([e + 40, e + 40, W - e - 40, H - e - 40], 20, outline=255, width=6)
    _text(d, (W / 2, H / 2), 'GESTOPPT', 268, 255, sp=.012); a = np.asarray(im).astype(np.float32) / 255; R_ = np.random.default_rng(12); g = gaussian_filter(R_.normal(0, 1, a.shape), 3.2); g /= g.std(); f = gaussian_filter(R_.normal(0, 1, a.shape), 60); f /= f.std()
    a = gaussian_filter(a, 1.4); fl = np.clip((g + .55 * f + 2.55) / .35, 0, 1); return np.clip(a * (.72 + .28 * fl) * (.965 + .035 * np.clip(f, -1, 1)), 0, 1)

# =====================================================================  Körper
def halbdreh(name, prof, mats, g=0., n=150, grad=30.):
    """geschlossenes Profil [(r, z), …] um die Mitte des Halbkreises geführt, mit Stirnflächen; g = Abstand der Enden von der geraden Kante (gleichlaufend zu ihr)"""
    J = len(prof); E = [math.asin(min(1., g / r)) if r > 1e-6 else 0. for r, z in prof]; V = [(X0 + r * math.cos(lerp(e, math.pi - e, k / n)), Y0 + r * math.sin(lerp(e, math.pi - e, k / n)), z) for k in range(n + 1) for (r, z), e in zip(prof, E)]; F, I = [], []
    for k in range(n):
        for j in range(J): F.append((k * J + j, k * J + (j + 1) % J, (k + 1) * J + (j + 1) % J, (k + 1) * J + j)); I.append(0)
    F += [tuple(range(J)), tuple(range(n * J, (n + 1) * J))[::-1]]; I += [0, 0]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', I)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update(); return glaetten(link(bpy.data.objects.new(name, me)), grad)
def kissen(b, W, D_, H, c, m, e=.30, bieg=0., kipp=0., nu=28, nv=14):
    """abgerundeter Polsterkörper (Superellipsoid); bieg = Krümmung (Ränder nach vorn), kipp = Neigung nach hinten"""
    u = np.arange(nu) / nu * TAU; v = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); p = lambda q: np.sign(q) * np.abs(q) ** e; V = []
    for w in v: V.append(np.stack([W / 2 * p(np.cos(w)) * p(np.cos(u)), D_ / 2 * p(np.cos(w)) * p(np.sin(u)), np.full(nu, H / 2 * p(np.sin(w)))], 1))
    V = np.concatenate(V); V[:, 1] += -bieg * V[:, 0] ** 2 + math.tan(kipp) * (V[:, 2] + H / 2); return b.add(V + np.array(c), [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)], m, True)
def sessel_netz():
    """kleiner Drehsessel, Blick nach −Y, Stufe auf z = 0; dazu ein Blatt Papier auf dem Tisch davor"""
    b = Bau('rat_sessel'); s, g = stoff(), ms_()
    b.dreh([(.0, 0), (.022, 0), (.022, .0022), (.019, .0040), (.0065, .0060), (.0060, .034), (.012, .037)], (0, .004, 0), g, 24)
    kissen(b, .074, .062, .020, (0, .002, SITZH - .010), s, .42); kissen(b, .080, .015, .074, (0, .0335, SITZH + .029), s, .42, 5.5, .16)
    for q in (-1, 1): kissen(b, .010, .044, .010, (q * .0405, .006, SITZH + .022), s, .5); b.zyl((q * .0405, .004, SITZH - .008), (q * .0405, .004, SITZH + .019), .0022, g, 8)
    me = b.netz(); return me
def plaetze():
    """[(φ, r, z, Reihe)] aller 69 Plätze von links (Westen) nach rechts"""
    P = []
    for k, (r, n) in enumerate(REIHEN):
        m = .076 / r
        for i in range(n): P.append((math.pi - (m + i * (math.pi - 2 * m) / (n - 1)), r, ZR[k], k))
    return sorted(P, key=lambda q: (-round(q[0], 5), q[1]))

def halbkreis():
    bi, nu, g, fi = birke_(), nuss(), ms_(), filz(); O = []
    # Podest: ein durchgehendes Stufenprofil, die Auftritte mit Filz belegt
    ri = [r - .065 for r, _ in REIHEN]; ra = R_AUS; f = .0025; P = [(.0, ZT_), (.0, ZI), (ri[0], ZI)]
    for k in range(4): P += [(ri[k], ZR[k] - f), (ri[k] + f, ZR[k])] + ([(ri[k + 1], ZR[k])] if k < 3 else [])
    P += [(ra - .026, ZR[3]), (ra - .026, ZR[3] + .046 - f), (ra - .026 + f, ZR[3] + .046), (ra - f, ZR[3] + .046), (ra, ZR[3] + .046 - f), (ra, ZT_)]; O.append(halbdreh('rat_podest', P, [bi]))
    for k in range(4): a, z = ri[k] + .0065, ZR[k]; e = (ri[k + 1] if k < 3 else ra - .026) - .0015; O.append(halbdreh('rat_belag', [(a, z - .001), (a, z + .0010), (e, z + .0010), (e, z - .001)], [fi], .012))
    O.append(halbdreh('rat_boden', [(.0005, ZI - .001), (.0005, ZI + .0010), (ri[0] - .0015, ZI + .0010), (ri[0] - .0015, ZI - .001)], [fi]))
    # Messingkanten an den Stufen, auf der Brüstung und als Fußleiste
    for k in range(4): a, z = ri[k], ZR[k]; O.append(halbdreh('rat_kante', [(a - .0016, z - .0060), (a - .0016, z + .0016), (a + .0060, z + .0016), (a + .0060, z - .0012), (a + .0010, z - .0012), (a + .0010, z - .0060)], [g]))
    z = ZR[3] + .046; O.append(halbdreh('rat_handlauf', [(ra - .029, z - .002), (ra - .029, z + .0035), (ra - .026, z + .006), (ra, z + .006), (ra + .003, z + .0035), (ra + .003, z - .002)], [g]))
    # Tische: geschwungene Bänder vor jeder Reihe
    cr = matt('rat_creme', '#e9e4d9', .48, .15)
    for k, (r, n) in enumerate(REIHEN):
        a = r - .0615; z = ZR[k]; O.append(halbdreh('rat_tisch', [(a + .006, z), (a + .006, z + .042), (a + .026, z + .042), (a + .026, z)], [cr], .024)); O.append(halbdreh('rat_platte', [(a, z + .0420), (a, z + .0470), (a + .0015, z + .0485), (a + .0325, z + .0485), (a + .034, z + .0470), (a + .034, z + .0420)], [nu], .019)); O.append(halbdreh('rat_zier', [(a + .0045, z + .032), (a + .0045, z + .0350), (a + .007, z + .0350), (a + .007, z + .032)], [g], .024))
    # Pultkasten mit dem Messingschild „BUNDESRAT“ in der geraden Kante
    b = Bau('rat_schildkasten'); hw = .334; Q_ = [(Y0 - .002, ZT_), (Y0 - .002, -.062), (Y0 + .001, -.058), (Y0 + .110, .051), (Y0 + .114, .053), (Y0 + .146, .053), (Y0 + .149, .050), (Y0 + .149, ZT_)]; b.prisma(Q_, X0 - hw, X0 + hw, nu, 'x'); O.append(b.fertig())
    n_ = Vector((0, -1, 1)).normalized(); mi = Vector((X0, Y0 + .0555, -.0035)); e = empty('rat_schild', mi); e.rotation_euler = (math.pi / 4, 0, 0)          # lokal: x = Osten, y = die Schräge hinauf, z = Flächennormale
    b = Bau('rat_messingschild'); platte(b, .630, .126, .0040, .010, metall('rat_schildmessing', '#f2d08c', .42, 'x', .05, 260., .05), (0, 0, -.0005), .0012, 6, 2); o = b.fertig(); o.parent = e
    b = Bau('rat_schildrand'); rundkoerper(b, .640, .136, .014, [(0., -.0005), (0., .0050), (.0010, .0060), (.0034, .0060), (.0044, .0050), (.0044, -.0005)], g, (0, 0, 0), 'xy', (False, False), 6); o = glaetten(b.fertig()); o.parent = e
    for q in (-1, 1):
        for p in (-1, 1): b = Bau('rat_schraube'); b.dreh([(.0042, 0), (.0042, .0010), (.0032, .0018), (0, .0020)], (q * .302, p * .050, .0034), g, 16); o = b.fertig(); o.parent = e
    t = text3d('BUNDESRAT', .104, matt('rat_schrift', '#1b1e26', .35, .5), .0012, .0003, 'font_IT800.ttf', space=1.05); t.rotation_euler = (0, 0, 0); t.location = (0, 0, .0044); t.parent = e; bpy.context.view_layer.update(); lb = t.dimensions.x; t.scale = (.560 / lb,) * 2 + (1,); O += [t]
    # Rednerpult in der Mitte
    b = Bau('rat_rednerpult'); b.X = lage((X0, Y0 + .275, ZI + .001), s=1.5); b.box((.074, .046, .006), (0, 0, .003), nu, .002); b.box((.050, .026, .080), (0, 0, .045), nu, .004); b.box((.034, .003, .040), (0, -.0135, .052), cr, .001); b.box((.084, .052, .0065), (0, 0, .093), nu, .002, rot=(.32, 0, 0)); b.box((.034, .026, .0012), (-.004, -.002, .0965), matt('rat_blatt', '#f4f1ea', .7), 0., rot=(.32, 0, 0)); b.zyl((.026, .010, .096), (.024, .002, .124), .0011, g, 8); b.dreh([(0, -.004), (.0026, -.003), (.0032, 0), (.0026, .003), (0, .004)], (.024, .001, .127), matt('rat_schwarz', '#17181b', .6), 12); O.append(b.fertig())
    return O

def buendel():
    """zehn Scheine als symmetrischer Fächer mit Banderole; lokal: x = Breite, y = die Schräge hinauf, z = Normale, Unterseite z = 0"""
    m = bildmat('rat_schein', bild_schein(), .62); rand = matt('rat_papier', '#cfe0cf', .8); V, F, UV, MI = [], [], [], []; nx, ny = 26, 9; N_ = len(FAECHER); u = np.linspace(-.5, .5, nx); v = np.linspace(-.5, .5, ny); U, W_ = np.meshgrid(u, v)
    for i, (g, h) in enumerate(FAECHER):
        a = math.radians(g); x, y = U * NW_, W_ * NH - DREHP; X, Y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a) + DREHP + h; z0 = (N_ - 1 - i) * LAGE; c = .75 * np.maximum(0, np.abs(X) - .272) ** 2; b0 = sum(len(q) for q in V)
        V.append(np.stack([X, Y, z0 + NDICK + c], -1).reshape(-1, 3)); V.append(np.stack([X, Y, z0 + c], -1).reshape(-1, 3)); n = nx * ny; J, I = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing='ij'); q = np.stack([J * nx + I, J * nx + I + 1, (J + 1) * nx + I + 1, (J + 1) * nx + I], -1).reshape(-1, 4); uv = np.stack([U + .5, W_ + .5], -1).reshape(-1, 2)
        F += [tuple(int(k) + b0 for k in f) for f in q]; UV += [[tuple(uv[k]) for k in f] for f in q]; MI += [0] * len(q); F += [tuple(int(k) + b0 + n for k in f[::-1]) for f in q]; UV += [[tuple(uv[k]) for k in f[::-1]] for f in q]; MI += [1] * len(q)
        r = [j for j in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + j for j in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
        for j in range(len(r)): p, s = r[j], r[(j + 1) % len(r)]; F.append((p + b0 + n, s + b0 + n, s + b0, p + b0)); UV.append([(0, 0)] * 4); MI.append(1)
    o = meshob('rat_scheine', np.concatenate(V), F, UV, MI, [m, rand]); glaetten(o, 40.)
    zt = (N_ - 1) * LAGE + NDICK; d = .0014; ob = [(-.2060, .0004), (-.2060, .005), (-.1665, zt - .001), (-.1640, zt + d * .55), (-.1605, zt + d), (.1605, zt + d), (.1640, zt + d * .55), (.1665, zt - .001), (.2085, .005), (.2085, .0004)]; V, F, UV, MI = [], [], [], []
    for x in (-BB / 2, BB / 2): V += [(x, y, z) for y, z in ob]
    k = len(ob)
    for j in range(k - 1): F.append((j, k + j, k + j + 1, j + 1)); w = [-q * .5 if q < 0 else 1 - (q - 1) * .4 if q > 1 else q for q in ((ob[i][0] + BH / 2) / BH for i in (j, j + 1))]; UV.append([(0, w[0]), (1, w[0]), (1, w[1]), (0, w[1])]); MI.append(0)
    bd = meshob('rat_banderole', V, F, UV, MI, [bildmat('rat_band', bild_band(), .7)]); s = bd.modifiers.new('d', 'SOLIDIFY'); s.thickness = .0010; s.offset = -1.
    a = bild_stempel(); c, s = math.cos(ST_R), math.sin(ST_R); zc = zt + d + .0005; P = [(ST_M[0] + x * c - y * s, ST_M[1] + x * s + y * c, zc) for x, y in ((-ST_B / 2, -ST_H / 2), (ST_B / 2, -ST_H / 2), (ST_B / 2, ST_H / 2), (-ST_B / 2, ST_H / 2))]
    rot = np.zeros(a.shape + (3,), np.float32); rot[:] = [q / 255 for q in hexrgb('#b9000f')]; ab = meshob('rat_abdruck', P, [(0, 1, 2, 3)], [Q], [0], [bildmat('rat_farbe', rot, .55, a)]); ab.visible_shadow = False
    return o, bd, ab, zc

def pult_bauen():
    """schräges Pult aus Nussbaum mit Messingleiste; lokal: Vorderkante unten = 0, Schräge nach +y"""
    b = Bau('rat_pult'); nu, g = nuss_o(), ms_(); t = PL * math.cos(PN); h = PF + PL * math.sin(PN); f = .003
    b.prisma([(f, 0), (0, f), (0, PF - f * .6), (f * .8, PF), (t - f, h - f * .1), (t, h - f), (t, f), (t - f, 0)], -PB / 2, PB / 2, nu, 'x')
    for q in (-1, 1): b.prisma([(.0, .0), (.0, PF + .002), (t, h + .002), (t, 0)], q * PB / 2 - .0035 + q * .0035, q * PB / 2 + .0035 + q * .0035, g, 'x')
    o = b.fertig(); b = Bau('rat_leiste'); b.box((PB - .03, .008, .026), (0, .0075, .011), g, .0025); l = b.fertig(); l.rotation_euler = (PN, 0, 0); l.location = (0, 0, PF); l.parent = o; return o

def stempel_bauen():
    """Handstempel: Gummiplatte unten (z = 0), roter Block, gedrechselter Holzgriff mit Messingring"""
    b = Bau('rat_stempel'); rot = matt('rat_lackrot', '#b3141f', .30, .8); gum = matt('rat_gummi', '#5b1418', .75); g = ms_(); ho = holz('rat_griff', '#d9a766', '#b27a3f', 'z', False, .28, .6, '#7a4a22')
    platte(b, ST_B + .012, ST_H + .012, .012, .016, gum, (0, 0, 0), .0015, 6, 2); platte(b, ST_B + .044, ST_H + .040, .012, .020, ho, (0, 0, .012), .003, 6, 3); platte(b, ST_B + .034, ST_H + .030, .046, .020, rot, (0, 0, .024), .010, 8, 5)
    b.dreh([(.060, .069), (.060, .073), (.056, .077), (.040, .079), (.036, .083)], (0, 0, 0), g, 48); b.dreh([(.036, .080), (.034, .092), (.027, .104), (.0235, .125), (.0245, .150), (.031, .180), (.041, .208), (.0475, .232), (.0485, .252), (.044, .272), (.033, .288), (.017, .297), (0, .2995)], (0, 0, 0), ho, 56); b.dreh([(.0275, .1010), (.0300, .1025), (.0300, .1065), (.0270, .1080)], (0, 0, 0), g, 48); return glaetten(b.fertig(), 32.)

# =====================================================================  Bewegung
WEG = 1e-4                                                       # Größe unsichtbarer Dinge
class Rat:
    def __init__(s):
        s.mov, s.vals, s.fest = [], [], halbkreis(); me = sessel_netz(); s.platz = plaetze(); s.sitz = []; ne = srgb(NEUTRAL)
        for i, (p, r, z, k) in enumerate(s.platz): o = kopie(me, (X0 + r * math.cos(p), Y0 + r * math.sin(p), z + .0010), p - math.pi / 2, 1., f'rat_sessel{i:02d}'); o.color = (*ne[:3], 0.); s.sitz.append(o)
        b = Bau('rat_kugel'); n = 24; b.dreh([(KR * math.sin(math.pi * i / n), -KR * math.cos(math.pi * i / n)) for i in range(n + 1)], (0, 0, 0), kugelmat(), 40); km = b.netz(); s.kugel = []; i = 0
        for l in FOLGE:
            for j in range(plan.STIMMEN[l]):
                p, r, z, k = s.platz[i]; x, y = plan.SITZE[l]; st = Vector((x, y, .68 if l == 'HB' else .55)); zi = Vector((X0 + (r + .001) * math.cos(p), Y0 + (r + .001) * math.sin(p), z + .0010 + SITZH + KR - .0008)); o = kopie(km, st, 0., WEG, f'rat_kugel{i:02d}'); o.color = srgb(plan.FARBE[l]); s.kugel.append((o, st, zi, plan.RAT + i * TAKT, srgb(plan.FARBE[l]), s.sitz[i])); s.mov.append(o); s.vals.append((s.sitz[i], 'color')); i += 1
        s.pult = pult_bauen(); s.auf = empty('rat_auflage'); s.auf.rotation_euler = (PN, 0, 0); s.auf.location = (0, 0, PF); s.auf.parent = s.pult; s.stapel = empty('rat_stapel'); s.stapel.parent = s.auf; a, b, c, s.zc = buendel(); s.abdruck = c
        for o in (a, b, c): o.parent = s.stapel
        s.my = .0125 + .216; s.stempel = stempel_bauen(); s.stempel.rotation_mode = 'QUATERNION'; s.nrm = Vector((0, -math.sin(PN), math.cos(PN))); s.mov += [s.pult, s.stapel, s.abdruck, s.stempel]; s.setze(0.)
    def gestoppt_ort(s):
        """Weltpunkt der Mitte des Abdrucks (Endlage)"""
        y, z = s.my + ST_M[1], s.zc + .0006; return Vector((X0 + ST_M[0], PY + y * math.cos(PN) - z * math.sin(PN), ZT_ + PF + y * math.sin(PN) + z * math.cos(PN)))
    def flug(s, i, t):
        """Ort und Größe der Kugel i"""
        o, a, z, t0, c, _ = s.kugel[i]; u = cl((t - t0) / FLUG); q = 1 - (1 - u) ** 1.40; w = 1 - (1 - min(1., u / .92)) ** 1.40; h = .30 + .085 * (z - a).length + HUB[i]; p = a.lerp(z, w); p.z = lerp(a.z, z.z, q); p.z += 4 * h * q * (1 - q); x = t - t0 - FLUG
        if 0 < x < .30: p.z += .011 * abs(math.sin(math.pi * x / .15)) * (1. if x < .15 else .28)
        g = ss(0., .10, t - t0) * (1 - ss(AUS0, AUS1, t)); return p, max(g, WEG)
    def setze(s, t):
        aus = 1 - ss(AUS0, AUS1, t); ne = srgb(NEUTRAL); dr = ss(plan.DRITTEL, plan.DRITTEL + .42, t) * (1 - ss(59.22, 59.75, t))
        for i, (o, a, z, t0, c, si) in enumerate(s.kugel):
            p, g = s.flug(i, t); o.location = p; o.scale = (g,) * 3; tl = t0 + FLUG; f = ss(tl - .03, tl + .20, t) * aus; bl = ss(tl - .03, tl + .06, t) * (1 - ss(tl + .06, tl + .40, t)); si.color = (*(lerp(ne[q], c[q], f) for q in range(3)), (.36 * dr * f + .22 * bl) * aus)
        # Pult mit Bündel gleitet von rechts vor die Kante
        an = plan.STOPP0 - .10 < t < AUS1; x = cl((t - plan.STOPP0) / 1.55); x = 1 - (1 - x) ** 3.2 * (1 + 3.2 * x * (1 - x) * .0); s.pult.scale = (1. if an else WEG,) * 3; s.pult.location = (X0 + 2.05 * (1 - x), PY, ZT_)
        # Schlag: das Papier wird zusammengedrückt, federt zurück und hüpft kurz
        d = t - plan.STOPP; ab = t - STEMPEL_AB; dr_ = .30 * ss(0., .035, d) * (1 - ss(0., .16, ab)); fe = .16 * math.sin(26 * (ab - .14)) * math.exp(-9 * (ab - .14)) * ss(.14, .20, ab) if ab > .14 else 0.; hu = .012 * math.sin(math.pi * ab / .17) ** 2 if 0 < ab < .17 else .003 * math.sin(math.pi * (ab - .17) / .11) ** 2 if .17 <= ab < .28 else 0.
        s.stapel.scale = (1., 1., 1 - dr_ + fe); s.stapel.location = (0, s.my, .0006 + hu); s.abdruck.scale = (1. if d >= -.001 and an else WEG,) * 3
        # Stempel: fällt beschleunigt entlang der Pultnormale, hält kurz, verschwindet nach oben
        if d < 0: h = SH * (1 - cl((t - STEMPEL_AN) / (plan.STOPP - STEMPEL_AN)) ** 2.1)
        elif ab < 0: h = -dr_ * s.zc
        else: h = -.30 * s.zc + (SH + .1) * cl(ab / (STEMPEL_WEG - STEMPEL_AB)) ** 1.6
        o = s.gestoppt_ort() - s.nrm * .0004 + s.nrm * h; s.stempel.location = o; q = Euler((PN, 0, 0)).to_quaternion() @ Euler((0, 0, ST_R + .10 * cl(h / SH))).to_quaternion(); s.stempel.rotation_quaternion = q; s.stempel.scale = (1. if STEMPEL_AN - .02 < t < STEMPEL_WEG else WEG,) * 3
def bauen(): return Rat()

# =====================================================================  Testszene (nur mit TEST=…)
if os.environ.get('TEST'):
    def build(w, h, spp):
        reset(w, h, spp); world(color='#cfd6df', strength=.42); r = Vector((.78, -.30, .50)).normalized(); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 4.2; l.angle = math.radians(1.6); l.color = (1., .86, .68); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = r.to_track_quat('Z', 'Y').to_euler(); area('fenster', (4.8, 1.2, 2.6), (-.4, .4, .1), 4.2, 330, (.90, .95, 1.), 2.6)
        box('tisch', (14, 14, .04), (0, 0, ZT_ - .02), mat('tisch', '#8f8a82', .6)); x0, x1, y0, y1 = plan.BRETT; box('brett', (x1 - x0, y1 - y0, .114), ((x0 + x1) / 2, (y0 + y1) / 2, ZT_ / 2), birke_(), .006)
        for k, (x, y) in plan.SITZE.items(): z = plan.ZB if k == 'HB' else plan.ZT; box('sockel', (.40, .34, z), (x, y, z / 2), mat('s' + k, plan.FARBE[k], .6), .01); lr = mat('lr' + k, '#8b1a1c', .4); box('sessel', (.22, .2, .16), (x, y, z + .08), lr, .02); box('sessel', (.22, .05, .36), (x, y + .09, z + .18), lr, .02)
        R = bauen(); cam = camera(35); wahl = os.environ['TEST']; g = R.gestoppt_ort()
        def pose(t):
            R.setze(t)
            if wahl == 'nah': cam.data.lens = 70; look(cam, (-.35, .75, 1.75), (-.35, 3.75, .05))
            elif wahl == 'links': cam.data.lens = 60; look(cam, (-1.5, 2.4, 1.1), (-1.0, 3.75, .05))
            elif wahl == 'ende': cam.data.lens = 130; look(cam, (-1.5, 2.4, 1.1), (-1.08, 3.38, .05))
            elif wahl == 'geld': cam.data.lens = 75; look(cam, (-.35, .75, 1.75), g + Vector((0, .06, .03)))
            elif wahl == 'total': cam.data.lens = 40; look(cam, (0, -3.6, 5.2), (0, 1.2, 0))
            else: cam.data.lens = float(os.environ.get('LINSE', 35)); look(cam, (-.35, .75, 1.75), (-.35, 3.45, .05))
        pose.mov = [cam] + R.mov; pose.vals = R.vals; pose.R = R; return pose
