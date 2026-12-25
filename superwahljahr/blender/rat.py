"""Superwahljahr, Baustein „Bundesrat und die gestoppte Prämie“: heller Halbkreis mit 69 Plätzen auf einer runden Versenkbühne, 22 Kugeln in den Landesfarben,
Bündel 1.000 €, Dokument „Steuerfreie Prämie“, Stempel GESTOPPT.
Aufruf:  vor karte():  rat.freihalten();  nach karte():  R = rat.bauen();  R.setze(t) je Bild;  R.mov, R.vals wie üblich.
bauen() schneidet die Öffnung der Bühne in Karte und Meer (loch()) und braucht karte_hell.GR für die fünf Messingringe hinter den Wappen.
Alles ist eine reine Funktion von t. Maße im Modell sind Bausteinmaße (Halbkreis Radius .96), das Leerobjekt rat_buehne verkleinert mit plan.RATG."""
import sys, os; sys.dont_write_bytecode = True
from st_tafel_teile import *
from g_teile import Bau, G_, lage, _map, _rau, _bump, _mal, _misch, _bereich
from krlib import *
import plan

X0 = Y0 = 0.; MX, MY = plan.RATM[:2]; GS = plan.RATG; ZP = plan.ZF + .012          # Modell um 0; Bühnenmitte und Maßstab in der Welt; Oberkante der Sockelplatte
R_AUS = .955
REIHEN = ((.440, 12), (.570, 15), (.700, 19), (.830, 23))            # Radius, Plätze: zusammen 69
ZT_ = -.004; ZI = .006; ZR = tuple(.045 + .055 * k for k in range(4))              # Unterkante, Boden der Mitte, Höhe der vier Stufen (0 = Oberkante der Bühne)
FOLGE = ('SL', 'NW', 'HB', 'NI', 'SH')                           # von links: 3 | 6 | 3 | 6 | 4, das wirkt spiegelgleich
ERSTER = 23                                                      # die 22 Plätze liegen in der Mitte (23 frei links, 24 frei rechts)
KR = .033; KRW = KR * GS; SITZH = .050                           # Kugelradius im Modell und in der Welt, Oberkante Sitzpolster über der Stufe
# ---- runde Bühne (Welt)
R_LOCH, R_SOCKEL, R_BUEHNE = .623, .676, .6205                   # Öffnung, Außenrand des Sockels, bewegte Platte
FREI_KREIS = (MX, MY, .70); FREI_LAND = ('BE', 'BB', 'ST', 'SN', 'MV')             # hier bleiben Bäume, Häuser und Hügel weg
TIEF = .345; KL_D, KL_Z = .014, -.022                            # so weit fährt die Bühne hinab; Klappen: Dicke, Höhe der Oberkante beim Verschieben (unter dem Meer)
AUF0, AUF1 = plan.WOANDERS + .4, plan.TROTZDEM + .5; AB0, AB1 = plan.FRAGE + .40, plan.FRAGE + 1.72; NEU = AB1 + .12     # Heben, Senken, danach (verdeckt) wieder der Zustand von Bild 0
# ---- Kugeln
TAKT = .036; FLUG = (plan.DRITTEL + .58 - plan.RAT) - 21 * TAKT  # Abstand der Starts, Flugzeit; die letzte sitzt bei DRITTEL + .58
DUESE = {'SH': (.025, .0535, 'SH'), 'NW': (0., .062, 'NW'), 'SL': (.086, .0535, 'SL'), 'NI': (0., .062, 'NI'), 'HB': (0., .092, 'NI')}       # Messingringe hinter den Wappen, aus denen die Kugeln kommen: Abstand vom Wappen (x, y), Block
BAUCH = {'SH': .42, 'NW': .10, 'SL': .10, 'NI': 0., 'HB': 0.}     # seitliche Wölbung der Flugbahn (Karteneinheiten); bei SH nötig, damit die Kugeln am Schild vorbeikommen
ALTWP = {'SH': (-.17, 2.05), 'NW': (-1.02, .33), 'SL': (-1.61, -1.03), 'NI': (-.42, .94), 'HB': (-.62, 1.31)}         # Startpunkte der Kugeln, für diese sind die Flugbahnen berechnet (die Wappen stehen dann nicht mehr)
def duese_ort(l): (x, y), (dx, dy, k) = ALTWP[l], DUESE[l]; return Vector((x + dx, y + dy, plan.OBEN[k] + .0014))
def freihalten():
    """vor karte_hell.karte() aufrufen"""
    import karte_hell as KH
    for k in FREI_LAND: KH.FREI[k].append(FREI_KREIS)
    for l in DUESE: KH.FREI[DUESE[l][2]].append((*duese_ort(l)[:2], .032))
HOCH = (.035, .063, .080, -.036, .063, .056, -.023, -.016, .084, -.006, -.017, .048, -.040, .012, -.006, .022, .030, .036, .005, .073, .065, .080)      # Bogenhöhe je Kugel, so gesucht, dass zwischen zwei Kugeln immer Luft bleibt (geprüft: mindestens .024)
# ---- Tisch mit Geld und Dokument (Tischebene: y = die Schräge hinauf, z = Flächennormale; Nullpunkt = vordere Oberkante)
PN = math.radians(15.); TB, TY, TZ = .82, -.815, .040             # Neigung, Breite, Vorderkante (y), ihre Höhe
D1, STUFE, SH_L = .350, .024, .300                               # Tiefe des Dokumentfelds, Höhe der Stufe zum Geldfeld, Tiefe des Geldschachts
TL = D1 + .034 + SH_L + .032; SH_Y = D1 + .034 + SH_L / 2; SH_B = .560                   # ganze Tiefe; Mitte und Breite des Schachts
NW_, NH = .520, .262; LAGE = .0040; NDICK = .0030; LAGEN = 13     # Schein: Breite, Höhe; Abstand und Dicke der Lagen
DB, DH = .640, .312; DY = D1 / 2 - .002                          # Dokument und seine Mitte auf dem Feld
ST_B, ST_H, ST_R = .560, .132, math.radians(6.); ST_M = (0., -.036)                # Abdruck: Breite, Höhe, Schräglage, Mitte auf dem Dokument
GELD0, GELD1 = plan.STOPP0 + .34, plan.STOPP0 + 1.36; DECK_Z = -.004; BLATT0, BLATT1 = plan.STOPP0 + 1.24, plan.PRAEMIE - .02
STEMPEL_AN, STEMPEL_AB, STEMPEL_WEG = plan.STOPP - .70, plan.STOPP + .16, plan.STOPP + 1.05; SHOCH = 3.4            # er kommt von weit oben (außerhalb des Bildes)
NEUTRAL = '#cddbe4'

# =====================================================================  Materialien
def ms_(): return messing('rat_messing', '#e0b45c', .24)
def marmor(name='rat_marmor', hell='#eee6d7', ader='#c9bba1', rough=.30, coat=.35, st=.55):
    """poliertes, cremefarbenes Porzellan mit kaum sichtbarer Marmorader"""
    def f(nt, b):
        k = K(nt); L = nt.links; o = _map(nt, (1, 1, 1), (3.1, .7, 1.9)); n = _rau(nt, o, 2.6, 6, 0., 1., verz=1.6); a = k.glatt(k.m('ABSOLUTE', k.m('SUBTRACT', n, .5)), 0., .035, 1., 0.); w = _rau(nt, o, 1.3, 3, .42, .66)
        c = k.mix(k.m('MULTIPLY', k.m('MULTIPLY', a, w), st), hell, ader); L.new(k.mix(k.m('MULTIPLY', w, .12), c, ader), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .10
    return G_(name, f)
def belag():
    def f(nt, b):
        k = K(nt); g = _rau(nt, _map(nt, (1, 1, 1)), 380., 3, .3, .7); nt.links.new(k.mix(g, '#d5dde0', '#e4e9ea'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Sheen Weight'].default_value = .2; nt.links.new(_bump(nt, g, .25, .0010), b.inputs['Normal'])
    return G_('rat_belag', f)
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
    q = 2; im = Image.new('RGB', (W * q, H * q), hexrgb('#c4e2c8')); a = np.asarray(im).astype(float) / 255; Y, X = np.mgrid[0:H * q, 0:W * q]; x, y = X / (W * q), Y / (H * q)
    v = .5 + .5 * np.sin(x * 5.2 + 1.2 * np.sin(y * 3.1)); a = a * (1 - .16 * v[..., None]) + np.array([.55, .80, .64]) * .16 * v[..., None]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); g1, g2, g3 = hexrgb('#8fc3a0'), hexrgb('#3f8f66'), hexrgb('#1c6040')
    for i in range(26): P = [(xx * q, (H * (.06 + .88 * i / 25) + 13 * math.sin(xx / 74 + i * .55) + 6 * math.sin(xx / 31 - i * .3)) * q) for xx in range(0, W + 9, 9)]; d.line(P, fill=g1, width=3)
    cx, cy = W * .5 * q, H * .5 * q
    d.ellipse([cx - 285 * q, cy - 285 * q, cx + 285 * q, cy + 285 * q], fill=hexrgb('#f1ecd4'))
    for i in range(18): r0, r1 = 268, 150; P = [((W * .5 + (r0 * math.cos(u) * .5 + (r0 * .5) * math.cos(u) + r1 * .14 * math.cos(9 * u + i * TAU / 18))) * q, (H * .5 + (r0 * math.sin(u) + r1 * .14 * math.sin(9 * u + i * TAU / 18))) * q) for u in np.linspace(0, TAU, 361)]; d.line(P, fill=g2, width=3)
    for i in range(14): P = [((W * .5 + (120 + 58 * math.sin(6 * u + i * TAU / 14)) * math.cos(u)) * q, (H * .5 + (120 + 58 * math.sin(6 * u + i * TAU / 14)) * math.sin(u)) * q) for u in np.linspace(0, TAU, 361)]; d.line(P, fill=g2, width=3)
    for e, w, c in ((22, 7, g3), (36, 3, g2)): d.rounded_rectangle([e * q, e * q, (W - e) * q, (H - e) * q], 26 * q, outline=c, width=w * q // 2)
    for x_, an in ((62, 'lm'), (W - 62, 'rm')): _text(d, (x_ * q, 112 * q), '100', 118 * q, g3, sp=-.02, anchor=an)
    for x_, w in ((168, 'MUSTER'), (W - 168, 'EURO')): _text(d, (x_ * q, 204 * q), w, 46 * q, g2, sp=.05)
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
BB, BH = .310, NH + .002                                          # Banderole: Breite, sichtbare Höhe
def bild_band(W=1300):
    H = round(W * BH / BB); im = Image.new('RGB', (W, H), hexrgb('#fbf6ea')); d = ImageDraw.Draw(im)
    for x in (26, W - 26 - 14): d.rectangle([x, 0, x + 14, H], fill=hexrgb('#cf9f45'))
    for x in (54, W - 54 - 4): d.rectangle([x, 0, x + 4, H], fill=hexrgb('#cf9f45'))
    _text(d, (W / 2, H * .5), '1.000 €', 318, hexrgb('#1c222d'), sp=-.02); return np.asarray(im).astype(np.float32) / 255
def bild_blatt(W=1536):
    """Dokument „Steuerfreie Prämie“: Überschrift, feine Linie, blasse Textzeilen"""
    H = round(W * DH / DB); im = Image.new('RGB', (W, H), hexrgb('#fffdf7')); d = ImageDraw.Draw(im); g = hexrgb('#dcd8ce')
    _text(d, (W / 2, H * .150), 'Steuerfreie Prämie', 148, hexrgb('#1c222d'), sp=-.012); d.rectangle([90, H * .292, W - 90, H * .292 + 7], fill=hexrgb('#cf9f45'))
    for i, l in enumerate((1., .97, .99, .94, 1., .62)): y = H * (.375 + .088 * i); d.rounded_rectangle([90, y, 90 + (W - 180) * l, y + 20], 10, fill=g)
    return np.asarray(im).astype(np.float32) / 255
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
    ma, g, fi = marmor(), ms_(), belag(); we = marmor('rat_weiss', '#f6f1e7', '#ded4c2', .26, .5, .3); O = []
    # Podest: ein durchgehendes Stufenprofil
    ri = [r - .065 for r, _ in REIHEN]; ra = R_AUS; f = .003; P = [(.0, ZT_), (.0, ZI), (ri[0], ZI)]
    for k in range(4): P += [(ri[k], ZR[k] - f), (ri[k] + f, ZR[k])] + ([(ri[k + 1], ZR[k])] if k < 3 else [])
    P += [(ra - .026, ZR[3]), (ra - .026, ZR[3] + .046 - f), (ra - .026 + f, ZR[3] + .046), (ra - f, ZR[3] + .046), (ra, ZR[3] + .046 - f), (ra, ZT_)]; O.append(halbdreh('rat_podest', P, [ma]))
    for k in range(4): a, z = ri[k] + .0085, ZR[k]; e = (ri[k + 1] if k < 3 else ra - .026) - .0015; O.append(halbdreh('rat_belag', [(a, z - .001), (a, z + .0010), (e, z + .0010), (e, z - .001)], [fi], .014))
    O.append(halbdreh('rat_boden', [(.0005, ZI - .001), (.0005, ZI + .0010), (ri[0] - .012, ZI + .0010), (ri[0] - .012, ZI - .001)], [fi], .014)); O.append(halbdreh('rat_bodenrand', [(ri[0] - .0125, ZI - .001), (ri[0] - .0125, ZI + .0016), (ri[0] - .0065, ZI + .0016), (ri[0] - .0065, ZI - .001)], [g], .008))
    # Messingkanten an den Stufen und auf der Brüstung
    for k in range(4): a, z = ri[k], ZR[k]; O.append(halbdreh('rat_kante', [(a - .0018, z - .0070), (a - .0018, z + .0018), (a + .0070, z + .0018), (a + .0070, z - .0012), (a + .0010, z - .0012), (a + .0010, z - .0070)], [g]))
    z = ZR[3] + .046; O.append(halbdreh('rat_handlauf', [(ra - .029, z - .002), (ra - .029, z + .0035), (ra - .026, z + .006), (ra, z + .006), (ra + .003, z + .0035), (ra + .003, z - .002)], [g])); O.append(halbdreh('rat_fussleiste', [(ra - .002, .0), (ra - .002, .012), (ra + .004, .012), (ra + .006, .010), (ra + .006, .0)], [g]))
    # Tische: geschwungene Bänder vor jeder Reihe, weißes Porzellan mit Messingkante
    for k, (r, n) in enumerate(REIHEN):
        a = r - .0615; z = ZR[k]; O.append(halbdreh('rat_tisch', [(a + .007, z), (a + .007, z + .042), (a + .026, z + .042), (a + .026, z)], [ma], .024)); O.append(halbdreh('rat_platte', [(a, z + .0415), (a, z + .0475), (a + .002, z + .0490), (a + .0315, z + .0490), (a + .034, z + .0475), (a + .034, z + .0415)], [we], .019)); O.append(halbdreh('rat_zier', [(a - .0012, z + .0425), (a - .0012, z + .0462), (a + .001, z + .0462), (a + .001, z + .0425)], [g], .019))
    # Rednerpult in der Mitte
    b = Bau('rat_rednerpult'); b.X = lage((0, .175, ZI + .001), s=1.45); b.box((.086, .056, .006), (0, 0, .003), g, .0015); b.box((.078, .048, .008), (0, 0, .009), ma, .002); b.box((.054, .028, .080), (0, 0, .050), we, .004)
    for q in (-1, 1): b.box((.0024, .0024, .074), (q * .0262, -.0132, .050), g, .0006)
    b.box((.094, .058, .0075), (0, 0, .097), we, .0025, rot=(.32, 0, 0)); b.box((.098, .062, .0028), (0, .0012, .0925), g, .001, rot=(.32, 0, 0)); b.box((.036, .027, .0012), (-.004, -.002, .1015), matt('rat_blatt', '#c9d8e2', .7), 0., rot=(.32, 0, 0)); b.zyl((.028, .010, .100), (.026, .002, .130), .0012, g, 8); b.dreh([(0, -.004), (.0026, -.003), (.0034, 0), (.0026, .003), (0, .004)], (.026, .001, .133), matt('rat_schwarz', '#2a2d33', .6), 12); O.append(b.fertig())
    return O + schild()
def schild():
    """kleines Schild „Bundesrat“ vorn auf der Bühne: cremefarbene Emaille mit Messingrahmen auf zwei Füßen"""
    g = ms_(); W, H = .500, .112; e = empty('rat_schild', (0, -.930, .012)); e.rotation_euler = (math.radians(72.), 0, 0); b = Bau('rat_schildplatte'); rundkoerper(b, W, H, .016, [(.0, .000), (.0, .0085), (.0012, .0100), (.0048, .0100), (.0058, .0085), (.0058, .000)], g, (0, H / 2, 0), 'xy', (False, False), 6); platte(b, W - .008, H - .008, .0080, .013, matt('rat_emaille', '#fffaf0', .22, .8), (0, H / 2, 0), .001, 6, 2); platte(b, W - .004, H - .004, .002, .014, g, (0, H / 2, -.001), .0004, 6, 1); o = glaetten(b.fertig()); o.parent = e
    t = text3d('Bundesrat', .1, matt('rat_schrift', '#1c222d', .35, .5), .0012, .0003, 'font_IT800.ttf', space=1.0); t.rotation_euler = (0, 0, 0); bpy.context.view_layer.update(); f = .395 / t.dimensions.x; bb = [v[1] for v in t.bound_box]; t.scale = (f, f, 1); t.location = (0, H / 2 - f * (min(bb) + max(bb)) / 2, .0086); t.parent = e
    b = Bau('rat_schildfuss'); [b.box((.030, .040, .012), (q * .17, -.922, .006), g, .002) for q in (-1, 1)]; return [e, b.fertig()]

def buendel():
    """ordentlicher Stapel Scheine mit Banderole; lokal wie die Tischebene, Unterseite z = 0, Mitte 0"""
    m = bildmat('rat_schein', bild_schein(), .62); rand = matt('rat_papier', '#a9cfb4', .8); V, F, UV, MI = [], [], [], []; nx, ny = 26, 7; u = np.linspace(-.5, .5, nx); v = np.linspace(-.5, .5, ny); U, W_ = np.meshgrid(u, v); rg = np.random.default_rng(4)
    for i in range(LAGEN):
        a, dx, dy = (rg.normal(0, .0045), rg.normal(0, .0016), rg.normal(0, .0011)) if i < LAGEN - 1 else (0, 0, 0); x, y = U * NW_, W_ * NH; X, Y = x * math.cos(a) - y * math.sin(a) + dx, x * math.sin(a) + y * math.cos(a) + dy; c = .55 * np.maximum(0, np.abs(X) - BB / 2) ** 2 * (i / LAGEN); z0 = i * LAGE; b0 = sum(len(q) for q in V)
        V.append(np.stack([X, Y, z0 + NDICK + c], -1).reshape(-1, 3)); V.append(np.stack([X, Y, z0 + c], -1).reshape(-1, 3)); n = nx * ny; J, I = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing='ij'); q = np.stack([J * nx + I, J * nx + I + 1, (J + 1) * nx + I + 1, (J + 1) * nx + I], -1).reshape(-1, 4); uv = np.stack([U + .5, W_ + .5], -1).reshape(-1, 2)
        F += [tuple(int(k) + b0 for k in f) for f in q]; UV += [[tuple(uv[k]) for k in f] for f in q]; MI += [0] * len(q); F += [tuple(int(k) + b0 + n for k in f[::-1]) for f in q]; UV += [[tuple(uv[k]) for k in f[::-1]] for f in q]; MI += [1] * len(q)
        r = [j for j in range(nx)] + [j * nx + nx - 1 for j in range(1, ny)] + [(ny - 1) * nx + j for j in range(nx - 2, -1, -1)] + [j * nx for j in range(ny - 2, 0, -1)]
        for j in range(len(r)): p, s = r[j], r[(j + 1) % len(r)]; F.append((p + b0 + n, s + b0 + n, s + b0, p + b0)); UV.append([(0, 0)] * 4); MI.append(1)
    o = meshob('rat_scheine', np.concatenate(V), F, UV, MI, [m, rand]); glaetten(o, 40.)
    zt = (LAGEN - 1) * LAGE + NDICK; d = .0014; h = NH / 2 + .0035; ob = [(-h, .0004), (-h, zt - .003), (-h + .0010, zt), (-h + .004, zt + d), (h - .004, zt + d), (h - .0010, zt), (h, zt - .003), (h, .0004)]; k = len(ob); V = [(x, y, z) for x in (-BB / 2, BB / 2) for y, z in ob]; F, UV = [], []
    for j in range(k - 1): F.append((j, k + j, k + j + 1, j + 1)); w = [.5 + ob[i][0] / BH if j == 3 else (.0 if j < 3 else 1.) for i in (j, j + 1)]; w = [cl(q, .002, .998) for q in w]; UV.append([(0, w[0]), (1, w[0]), (1, w[1]), (0, w[1])])
    bd = meshob('rat_banderole', V, F, UV, [0] * len(F), [bildmat('rat_band', bild_band(), .6)]); s = bd.modifiers.new('d', 'SOLIDIFY'); s.thickness = .0010; s.offset = -1.; return o, bd, zt + d
def blatt():
    """Dokument und Abdruck; lokal: Mitte 0, Unterseite z = 0"""
    b = meshob('rat_dokument', [(x * DB / 2, y * DH / 2, z) for z in (.0022, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (7, 6, 5, 4)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)], [[(0, 0), (1, 0), (1, 1), (0, 1)]] + [[(.01, .01)] * 4] * 5, [0] * 6, [bildmat('rat_dokument', bild_blatt(), .55)])
    a = bild_stempel(); c, s = math.cos(ST_R), math.sin(ST_R); P = [(ST_M[0] + x * c - y * s, ST_M[1] + x * s + y * c, .0027) for x, y in ((-ST_B / 2, -ST_H / 2), (ST_B / 2, -ST_H / 2), (ST_B / 2, ST_H / 2), (-ST_B / 2, ST_H / 2))]
    rot = np.zeros(a.shape + (3,), np.float32); rot[:] = [q / 255 for q in hexrgb('#c8001a')]; ab = meshob('rat_abdruck', P, [(0, 1, 2, 3)], [Q], [0], [bildmat('rat_farbe', rot, .55, a)]); ab.visible_shadow = False; ab.parent = b; return b, ab
def tisch():
    """Tisch aus Porzellan mit Messingkanten: vorn das Feld für das Dokument, dahinter eine Stufe höher das Geldfeld mit Schacht; in der Stufe sitzt der Schlitz für das Blatt"""
    b = Bau('rat_geldtisch'); ma, g, we = marmor(), ms_(), marmor('rat_weiss'); du = matt('rat_dunkel', '#2b2621', .8); c, s = math.cos(PN), math.sin(PN); p = lambda y, z: (TY + y * c - z * s, TZ + y * s + z * c); hb = TB / 2; un = lambda y: (y, ZT_)
    v, h = p(0, 0), p(D1 + .006, 0); f = .003; b.prisma([un(v[0]), (v[0], v[1] - f), p(f, 0), h, un(h[0])], -hb, hb, ma, 'x')                                       # Dokumentfeld
    pd = G_('rat_unterlage', lambda nt, q: (q.inputs['Base Color'].__setattr__('default_value', srgb('#b4c4cd')), q.inputs['Roughness'].__setattr__('default_value', .7), nt.links.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 500., 3, .3, .7), .2, .0008), q.inputs['Normal'])) and None)
    a0, a1 = D1 + .034, D1 + .034 + SH_L; sb = SH_B / 2
    for q in (-1, 1): x = sorted((q * sb, q * hb)); h0, h1, t0, t1 = p(D1, 0), p(TL, 0), p(D1, STUFE), p(TL, STUFE); b.prisma([un(h0[0]), h0, t0, t1, un(t1[0])], *x, ma, 'x')      # Wangen neben dem Schacht
    t0, t1, u0 = p(a1, STUFE), p(TL, STUFE), p(a1, -.10); b.prisma([(u0[0], u0[1]), t0, t1, un(t1[0]), un(u0[0])], -sb, sb, ma, 'x')                              # Rückwand
    b.X = lage((0, TY, TZ), (PN, 0, 0)); ze = .0115; b.box((TB - .040, D1 - .022, .0012), (0, D1 / 2 + .001, .0002), pd, .0005)
    b.box((SH_B + .002, .034, STUFE - ze), (0, D1 + .017, (STUFE + ze) / 2), ma); b.box((SH_B + .002, .004, ze + .10), (0, D1 + .026, (ze - .10) / 2), du)          # Steg über dem Schlitz, dunkle Tiefe
    b.box((SH_B, SH_L, .004), (0, SH_Y, -.100), du); [b.box((.003, SH_L, .118), (q * (sb - .0016), SH_Y, -.042), du) for q in (-1, 1)]; [b.box((SH_B, .003, .118), (0, y, -.042), du) for y in (a0 + .0016, a1 - .0016)]
    rundkoerper(b, SH_B + .022, SH_L + .022, .010, [(.0, STUFE - .001), (.0, STUFE + .0022), (.0010, STUFE + .0030), (.0110, STUFE + .0030), (.0118, STUFE + .0020), (.0118, STUFE - .012)], g, (0, SH_Y, 0), 'xy', (False, False), 4)       # Messingrahmen des Schachts
    w = DB + .020; b.box((SH_B + .002, .0020, .0030), (0, D1 - .0006, ze + .0012), g)
    b.box((w - SH_B, .0001, .0001), (0, D1, .001), du)
    for z, y0, y1 in ((0., 0., D1), (STUFE, D1, TL)): [b.box((.0040, y1 - y0, .0030), (q * (hb - .0018), (y0 + y1) / 2, z + .0006), g, .0008) for q in (-1, 1)]
    b.box((TB, .0040, .0060), (0, .0012, -.0012), g, .001); b.box((TB, .0040, .0030), (0, TL - .0018, STUFE + .0006), g, .0008); b.box((TB, .0030, .0040), (0, D1 + .0008, STUFE - .0012), g, .0008); return b.fertig()
def stempel_bauen():
    """großer Handstempel: Gummi, roter Block mit Messingband, Griff aus cremefarbenem Porzellan"""
    b = Bau('rat_stempel'); rot = matt('rat_lackrot', '#d01c26', .26, .9); gum = matt('rat_gummi', '#7a1218', .7); g = ms_(); we = matt('rat_griff', '#fbf6ea', .20, .8)
    platte(b, ST_B + .012, ST_H + .012, .012, .014, gum, (0, 0, 0), .0015, 6, 2); platte(b, ST_B + .042, ST_H + .038, .010, .020, g, (0, 0, .011), .002, 6, 3); platte(b, ST_B + .036, ST_H + .032, .056, .020, rot, (0, 0, .021), .012, 8, 5)
    b.dreh([(.062, .076), (.062, .081), (.058, .085), (.042, .087), (.038, .091)], (0, 0, 0), g, 48); b.dreh([(.037, .088), (.034, .100), (.028, .114), (.0255, .135), (.0275, .160), (.035, .190), (.046, .218), (.053, .242), (.054, .262), (.049, .282), (.037, .298), (.019, .307), (0, .3095)], (0, 0, 0), we, 56); b.dreh([(.0290, .1110), (.0320, .1125), (.0320, .1175), (.0288, .1190)], (0, 0, 0), g, 48); return glaetten(b.fertig(), 32.)

# =====================================================================  runde Versenkbühne
def loch():
    """schneidet die runde Öffnung in Kartenplatten, Gelände, Flüsse, Nachbarländer und Meer"""
    dg = bpy.context.evaluated_depsgraph_get(); na = ('block_', 'nachbar', 'meer', 'land_', 'fluss_'); r = R_LOCH + .004; ka = None
    for o in [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and o.name.startswith(na)]:
        B = [o.matrix_world @ Vector(q) for q in o.bound_box]; lo, hi = [min(q[i] for q in B) for i in (0, 1)], [max(q[i] for q in B) for i in (0, 1)]; dx, dy = max(lo[0] - MX, 0, MX - hi[0]), max(lo[1] - MY, 0, MY - hi[1])
        if math.hypot(dx, dy) > r: continue
        if o.name.startswith(('land_', 'fluss_')):
            bm = bmesh.new(); bm.from_mesh(o.data); X = o.matrix_world; weg = [f for f in bm.faces if any(math.hypot((X @ v.co).x - MX, (X @ v.co).y - MY) < r for v in f.verts)]
            if weg: bmesh.ops.delete(bm, geom=weg, context='FACES'); bm.to_mesh(o.data)
            bm.free(); continue
        if ka is None: ka = cyl('rat_schnitt', r, 4., (MX, MY, 0), marmor(), verts=160)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bm.to_mesh(me); bm.free(); n = o.name; q = link(bpy.data.objects.new(n + '_l', me)); q.matrix_world = o.matrix_world; q.parent = o.parent
        m = q.modifiers.new('l', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = ka; m.solver = 'EXACT'; bpy.context.view_layer.update(); neu = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); q.data = neu; bpy.data.objects.remove(o); q.name = n; dg = bpy.context.evaluated_depsgraph_get()
    if ka: bpy.data.objects.remove(ka)
def buehne():
    """fester Sockelring mit Schacht, zwei halbrunde Klappen, bewegte Platte (hängt am Modell)"""
    ma, g_ = marmor(), ms_(); g = ma; du = matt('rat_schacht', '#b9ae9b', .7); b = Bau('rat_sockel'); r, a = R_LOCH, R_SOCKEL; n = 160; f = .004
    b.dreh([(r + .012, ZP - .002), (r + .012, ZP), (a - f, ZP), (a - f * .3, ZP - f * .3), (a, ZP - f), (a, .036), (a + .004, .034), (a + .004, -.02)], (0, 0, 0), ma, n); b.dreh([(a + .0002, .0395), (a + .0024, .0395), (a + .0024, .0440), (a + .0002, .0440)], (0, 0, 0), g, n); b.dreh([(r, ZP - .03), (r, ZP + .0004), (r + .0010, ZP + .0014), (r + .0108, ZP + .0014), (r + .0120, ZP + .0004), (r + .0120, ZP - .004)], (0, 0, 0), g, n)
    b.dreh([(r + .0006, ZP - .004), (r + .0006, -.60)], (0, 0, 0), du, n); so = glaetten(b.fertig((MX, MY, 0)), 40.); kl = []
    for q in (-1, 1):
        w = np.linspace(-math.pi / 2, math.pi / 2, 81); rk = r - .0012; P = [(q * rk * math.cos(u), rk * math.sin(u)) for u in w]; P = [(q * max(.0007, abs(x)), y) for x, y in P]; b = Bau('rat_klappe'); b.prisma(P, -KL_D, 0, ma, 'z'); kl.append(b.fertig((MX, MY, ZP)))
    R_ = R_BUEHNE / GS; b = Bau('rat_drehplatte'); b.dreh([(0, 0), (R_ - .016, 0)], (0, 0, 0), ma, n, glatt=False); b.dreh([(R_ - .016, -.001), (R_ - .016, .0012), (R_ - .011, .0012), (R_ - .011, -.001)], (0, 0, 0), g_, n); b.dreh([(R_ - .011, 0), (R_ - .002, 0), (R_, -.002), (R_, -.11), (0, -.11)], (0, 0, 0), ma, n); return so, kl, glaetten(b.fertig(), 40.)
def duesen():
    """je Land ein flacher Messingring mit dunkler Öffnung hinter dem Wappen: daraus kommen die Kugeln"""
    try: from karte_hell import GR
    except Exception: GR = {}
    O = {}; du = matt('rat_dunkel', '#2b2621', .8)
    for l in FOLGE:
        x, y, z = duese_ort(l); r = KRW + .0022; b = Bau('rat_duese_' + l); b.dreh([(r + .0036, -.012), (r + .0036, .0012), (r + .0028, .0022), (r + .0010, .0022), (r, .0010), (r, -.001)], (0, 0, 0), ms_(), 40); b.dreh([(r + .001, .0002), (0, .0002)], (0, 0, 0), du, 40); o = b.fertig((x, y, z)); O[l] = Vector((x, y, z))
        if DUESE[l][2] in GR: o.parent = GR[DUESE[l][2]]
    return O

# =====================================================================  Bewegung
WEG = 1e-4                                                       # Größe von Dingen, die gerade weit außerhalb des Bildes sind
def weich(x, e=3.): x = cl(x); return x ** e / (x ** e + (1 - x) ** e)
class Rat:
    def __init__(s):
        s.mov, s.vals = [], []; loch(); s.wo = duesen(); vor = set(bpy.data.objects); s.hub = empty('rat_buehne', (MX, MY, ZP)); s.hub.scale = (GS,) * 3; halbkreis(); me = sessel_netz(); s.platz = plaetze(); s.sitz = []; ne = srgb(NEUTRAL)
        for i, (p, r, z, k) in enumerate(s.platz): o = kopie(me, (r * math.cos(p), r * math.sin(p), z + .0010), p - math.pi / 2, 1., f'rat_sessel{i:02d}'); o.color = (*ne[:3], 0.); s.sitz.append(o)
        tisch(); s.auf = empty('rat_auflage', (0, TY, TZ)); s.auf.rotation_euler = (PN, 0, 0); s.lift = empty('rat_lift'); s.lift.parent = s.auf; a, c, s.zg = buendel(); a.parent = c.parent = s.lift; b = Bau('rat_liftplatte'); b.box((SH_B - .010, SH_L - .010, .006), (0, 0, -.0032), marmor('rat_weiss'), .001); b.fertig().parent = s.lift
        b = Bau('rat_deckel'); b.box((SH_B - .006, SH_L - .006, .007), (0, 0, -.0035), marmor('rat_weiss'), .0012); b.box((.10, .012, .0016), (0, -.105, .0), ms_(), .0006); s.deckel = b.fertig(); s.deckel.parent = s.auf
        s.doku, s.abdruck = blatt(); s.doku.parent = s.auf; s.stempel = stempel_bauen(); s.stempel.parent = s.auf; so, s.klappen, dp = buehne()
        for o in bpy.data.objects:
            if o not in vor and o is not s.hub and o.parent is None and o is not so and o not in s.klappen: o.parent = s.hub
        b = Bau('rat_kugel'); n = 24; b.dreh([(KRW * math.sin(math.pi * i / n), -KRW * math.cos(math.pi * i / n)) for i in range(n + 1)], (0, 0, 0), kugelmat(), 40); km = b.netz(); s.kugel = []; i = ERSTER; je = {}
        for l in FOLGE: je[l] = list(range(i, i + plan.STIMMEN[l])); i += plan.STIMMEN[l]
        for j in range(6):
            for l in FOLGE:
                if j >= plan.STIMMEN[l]: continue
                n = len(s.kugel); p, r, z, k = s.platz[je[l][j]]; a = s.wo[l] - Vector((0, 0, KRW + .0015)); zi = Vector((MX + GS * (r - .011) * math.cos(p), MY + GS * (r - .011) * math.sin(p), ZP + GS * (z + .0010 + SITZH + KR - .0010))); o = kopie(km, a, 0., 1., f'rat_kugel{n:02d}'); o.color = srgb(plan.FARBE[l])
                s.kugel.append((o, a, zi, plan.RAT + n * TAKT, srgb(plan.FARBE[l]), s.sitz[je[l][j]], -.055 - j * .037, BAUCH[l])); s.mov.append(o); s.vals.append((s.sitz[je[l][j]], 'color'))
        s.mov += [s.hub, s.deckel, s.lift, s.doku, s.abdruck, s.stempel] + s.klappen; s.setze(0.)
    def ort(s, x, y, z=0.):
        """Weltpunkt eines Punkts der Tischebene bei gehobener Bühne"""
        c, n = math.cos(PN), math.sin(PN); return Vector((MX + GS * x, MY + GS * (TY + y * c - z * n), ZP + GS * (TZ + y * n + z * c)))
    def gestoppt_ort(s): return s.ort(ST_M[0], DY + ST_M[1], .004)
    def geld_ort(s): return s.ort(0, SH_Y, STUFE + s.zg)
    def flug(s, i, t):
        """Ort der Kugel i: ruht verdeckt unter der Karte, schießt durch den Ring hoch, fliegt im Bogen und setzt sich von oben in den Sessel"""
        o, a, z, t0, c, _, tief, ba = s.kugel[i]; h = .19 + .09 * (z - a).length + HOCH[i]; x = t - t0; v0 = 4 * h / FLUG + (z.z - a.z) / FLUG
        if x < 0: p = a.copy(); p.z = max(tief, a.z + v0 * x); return p
        u = cl(x / FLUG); w = s5(0., 1., cl(u * .97 / .95)); p = a.lerp(z, w); d = (z - a).to_2d().normalized(); q = ba * math.sin(math.pi * w); p.x -= d.y * q; p.y += d.x * q; p.z = lerp(a.z, z.z, u) + 4 * h * u * (1 - u); x -= FLUG
        if 0 < x < .34: p.z += .018 * abs(math.sin(math.pi * x / .17)) * (1. if x < .17 else .25)
        return p
    def setze(s, t):
        an = t < NEU and t > AUF0 - .5
        # Bühne und Klappen
        kl_d = s5(AUF0, AUF0 + .24, t) - s5(AB0 + 1.10, AB1, t); kl_s = s5(AUF0 + .18, AUF0 + .74, t) - s5(AB0 + .62, AB0 + 1.16, t); u = s5(AUF0 + .56, AUF1 - .12, t) - s5(AB0, AB0 + .82, t); dz = -TIEF * (1 - u) + (nachfedern(t, AUF1 - .20, .0045, 15., 6.) if t < AB0 else 0.); s.hub.location = (MX, MY, ZP + dz)
        for o, q in zip(s.klappen, (-1, 1)): o.location = (MX + q * kl_s * (R_LOCH + .03), MY, ZP + .0002 + (KL_Z - ZP) * kl_d)
        # Kugeln und Sessel
        ne = srgb(NEUTRAL)
        for i, (o, a, z, t0, c, si, tief, _) in enumerate(s.kugel):
            if t < NEU: p = s.flug(i, t); p.z += dz if t > AB0 else 0.
            else: p = Vector((a.x, a.y, tief))
            o.location = p; tl = t0 + FLUG; f = ss(tl - .03, tl + .22, t) if t < NEU else 0.; bl = ss(tl - .03, tl + .06, t) * (1 - ss(tl + .06, tl + .45, t)); si.color = (*(lerp(ne[q], c[q], f) for q in range(3)), .30 * bl)
        # Geld fährt aus dem Schacht, danach gleitet das Dokument aus dem Schlitz
        x = cl((t - GELD0) / (GELD1 - GELD0)) if an else 0.; g = 1 - (1 - s5(0, 1, x ** .8)); d = t - plan.STOPP; stoss = .010 * math.sin(math.pi * cl(d / .15)) if an else 0.; fe = nachfedern(t, GELD1 - .16, .0035, 16., 7.) if an else 0.
        zu = -.0195 - s.zg; s.lift.location = (0, SH_Y, lerp(zu, STUFE, g) + fe + stoss * .6); s.deckel.location = (0, SH_Y - (SH_L + .012) * (s5(plan.STOPP0 + .10, plan.STOPP0 + .46, t) if an else 0.), lerp(STUFE + .0004, DECK_Z, s5(plan.STOPP0 - .04, plan.STOPP0 + .12, t) if an else 0.))
        x = cl((t - BLATT0) / (BLATT1 - BLATT0)) if an else 0.; x = 1 - (1 - x) ** 3 * (1 + 0 * x); x = x * ss(0, .25, cl((t - BLATT0) / (BLATT1 - BLATT0))) if an else 0.; ab = t - STEMPEL_AB; hu = .010 * math.sin(math.pi * cl(ab / .20)) ** 2 if an else 0.
        s.doku.location = (0, DY + (DH + .012) * (1 - x), .0014 + hu - .114 * (1 - (s5(BLATT0 - .09, BLATT0 - .005, t) if an else 0.))); s.abdruck.scale = (1. if an and d >= -.001 else WEG,) * 3
        # Stempel: fällt beschleunigt entlang der Tischnormale, drückt, hebt sich wieder aus dem Bild
        if d < 0: h = SHOCH * (1 - cl((t - STEMPEL_AN) / (plan.STOPP - STEMPEL_AN)) ** 2.0)
        elif ab < 0: h = 0.
        else: y = cl(ab / (STEMPEL_WEG - STEMPEL_AB)); h = .20 * s5(0, .45, y)          # hebt kurz ab und fährt nach rechts aus dem Bild
        s.stempel.location = (ST_M[0] + (1.9 * cl((ab / (STEMPEL_WEG - STEMPEL_AB) - .18) / .82) ** 2.2 if ab > 0 else 0.), DY + ST_M[1], .0040 + h); s.stempel.rotation_euler = (0, 0, ST_R + .12 * cl(h / 1.5)); s.stempel.scale = (1. if STEMPEL_AN - .02 < t < STEMPEL_WEG else WEG,) * 3
def bauen(): return Rat()
