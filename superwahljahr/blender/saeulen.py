# Umfrage-Säulen: fahren aus Schächten mit Messingplatte, rote Maßlehre mit Schild zeigt den Abstand; graue Partner-Säule (Saarland), Kopf-an-Kopf-Rennen, Zählwerk 1945 … 2026 und neutrale Vorschau (Bremen)
# Wo nichts steht, schließen zwei Klappen in Landesfarbe den Schacht bündig im Messingrahmen; vor dem Auffahren klappen sie nach unten weg.
# bauen() → R mit R.setze(t), R.mov, R.vals. Alles hängt an GR[k] (Bremen an GR['NI'], dort steht es auf dem gelben Block). FREIRAUM = Kreise ohne Bäume und Häuser, vor karte() in KH.FREI übernehmen.
import sys; sys.dont_write_bytecode = True; import types, plan, karte_hell as KH
from karte_hell import *
from plan import L, KS, SB, SA, UMFRAGE, PARTEI, WERT, WEG, REIHE, ALLEIN, SEIT, HINTEN
# ---- Orte: nur wo plan.SAEULEN noch die ersten, über den Blockrand ragenden Werte hat, gilt der geprüfte Ort
ALT = {'SH': (.07, 1.97, .264), 'NW': (-.74, .22, .264), 'SL': (-1.28, -1.04, .264)}; NEU = {'SH': (-.03, 1.93, .264), 'NW': (-.78, .24, .264), 'SL': (-1.33, -1.04, .264)}
ORT = {k: NEU[k] if k in ALT and tuple(v) == ALT[k] else tuple(v) for k, v in plan.SAEULEN.items()}; LAND = {k: 'NI' if k == 'HB' else k for k in REIHE}
SPALT, RAND, PLH, BODEN = .005, .0095, .0115, .0036               # Luft im Schacht, Breite des Messingrands, Höhe der Platte und des dunklen Schachtbodens über dem Block
TIEF, ZTIEF = .062, .086                                          # so weit warten Säulen und Zählwerk unter der Oberfläche, damit die Klappen Platz haben
FUSSTIEF = .022                                                   # so tief steckt die ausgefahrene Säule noch im Schacht
PX0, PX1 = -SA, -(SB + .0022); PH_ = .285                         # Partner-Säule: Ort gegenüber der SPD-Säule beim Auffahren und angelehnt, Höhe
LY = .027                                                         # Lehre: Lage auf der Deckplatte (hinter der Zahl)
ZTEXT = 'SPD regiert'                                               # ohne „seit“: am Ende steht 2026 im Fenster, „regiert seit 2026“ wäre falsch
ZW, ZD, ZH = .300, .148, .152; ZR, ZA = .066, .061                # Zählwerk: Breite, Tiefe, Höhe über dem Block; Rollenradius, Achshöhe
ZY = ORT['HB'][1] - (SB / 2 + SPALT + RAND) - .005 - (ZD / 2 + SPALT + RAND)      # Mitte des Zählwerks, direkt vor den Säulen
FREIRAUM = {k: [] for k in plan.FARBE}
for _k in REIHE:
    _x, _y, _ = ORT[_k]; _n = len(UMFRAGE[_k]); FREIRAUM[LAND[_k]] += [(_x + (i - (_n - 1) / 2) * SA, _y - .03, .115) for i in range(-1 if _k == 'SL' else 0, _n)]
FREIRAUM['NI'] += [(ORT['HB'][0] + q * .085, ZY - .02, .125) for q in (-1, 1)]

# ===================================================================== Bewegung
def se(a, b_, t): return s5(a, b_, t)
def feder(u, a=7.6, b_=6.6, T=1.):
    """0 → 1 mit weichem Anlauf und kleinem Nachfedern (rund 2,7 %), nach 1,35·T genau 1"""
    u = u / T
    if u <= 0: return 0.
    return 1 - math.exp(-a * u) * (math.cos(b_ * u) + a / b_ * math.sin(b_ * u)) * (1 - ss(.95, 1.35, u))
RENN = (WERT['HB'][0], WERT['HB'][0] + 1.74); RUCK = WERT['HB'][1] + .15
def ab_(k, i, t): return se(WEG[k] + .62 + .07 * i, WEG[k] + 1.42 + .07 * i, t)
def hoch(k, i, t):
    """Lage der Säulenoberkante gegenüber dem Endstand (0 = steht oben)"""
    we = UMFRAGE[k][i][1]; H = we * KS; w = ab_(k, i, t)
    if k != 'HB': return -(H + TIEF) * (1 - feder(t - WERT[k][0] + .10 - .12 * i) * (1 - w))
    vor = -TIEF * (1 - se(RENN[0] - .16, RENN[0] + .06, t))                                              # erst bis unter die Oberfläche, dann beginnt das Rennen
    q = 2.3 * math.sin(TAU * 1.22 * (t - RENN[0]) - .35) * ss(RENN[0] + .12, RENN[0] + .55, t) * (1 - ss(RENN[1] - .50, RENN[1] - .02, t)); g = 20 * ss(*RENN, t) + (.5, -.5)[i] * q + (feder(t - RUCK, T=.34) if i else 0.)
    return (vor + (g - we) * KS) * (1 - w) - (H + TIEF) * w
def offen(k, i, t):
    """Klappen eines Schachts: 0 zu, 1 senkrecht nach unten; i = −1 Partner, 'z' Zählwerk"""
    Z = [(ZAUF, ZAB[1])] if i == 'z' else [(ALLEIN - .06, WEG[k] + 1.42)] if i == -1 else [(WERT[k][0] - .06 + .12 * i * (k != 'HB'), WEG[k] + 1.42 + .07 * i)] + ([(6.2 + .12 * i, 11.2 + .07 * i)] if k == 'HB' else [])
    return max(se(a - .44, a - .12, t) * (1 - se(b_ + .02, b_ + .38, t)) for a, b_ in Z)
def lehre(k, t):
    """(Hub der Lehre, Auszug des Fühlers) je 0 … 1; sie ist wieder in der Säule, bevor diese einfährt"""
    a = WERT[k][1] - .06 if k != 'HB' else RUCK + .20; w = WEG[k] + .30; return feder(t - a, T=.62) * (1 - se(w + .10, w + .42, t)), se(a + .34, a + .66, t) * (1 - se(w - .06, w + .16, t))
LAUF = (55.42, 56.62); ZAUF, ZAB = SEIT[0] - .35, (57.12, 57.56)   # Zählwerk: Lauf der Jahre, Auf- und Abfahrt
def jahr(t): return 1945. if t < LAUF[0] or t > 58.5 else 1945 + 81 * s5(*LAUF, t)
def rollen(v):
    """Stellung der vier Rollen in Ziffern; der Übertrag dreht die nächste Rolle kurz vor der vollen Zehn mit"""
    e = v % 10; return (math.floor(v / 1000) + ss(985, 1000, v % 1000), math.floor(v / 100) + ss(93.5, 100, v % 100), math.floor(v / 10) + ss(6.6, 10, e), v)
def vorschau(i, t):
    """neutrale weiße Säulen (Oberkante über dem Block): die linke sackt bei HINTEN hinter die rechte zurück"""
    a = feder(t - 6.2 - .12 * i) * (1 - se(10.4 + .07 * i, 11.2 + .07 * i, t)); f = feder(t - HINTEN + .05, T=.75); return a * (TIEF + ((.255 - .095 * f) if i == 0 else (.212 + .022 * f))) - TIEF

# ===================================================================== Bauteile
def ms(): return messing('sl_messing', '#dcb062', .25)
def rot(): return satin('sl_rot', plan.ROT, .34, .4, .0)
def weiss(): return satin('sl_weiss', '#fbf9f4', .45, .1, .0)
def deck(): return satin('sl_deck', '#efe8d9', .50, .12)
def dunkel(k): return M('sl_schacht_' + k, hexmix(plan.FARBE[k], '#0a0d12', .86), .85)
def schriftnetz(s_, file, eng):
    """Schriftzug der Größe 1 als (Punkte 2D, Dreiecke, Randkanten); überlappende Umrisse der Schriftdatei werden dabei vereinigt"""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s_; cu.font = bpy.data.fonts.load(f'{D}/{file}', check_existing=True); cu.space_word = eng; cu.resolution_u = 8; cu.extrude = 0; o = link(bpy.data.objects.new('t', cu)); cu.dimensions = '2D'; cu.fill_mode = 'NONE'; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    V = np.array([v.co[:2] for v in me.vertices]); E_ = [tuple(e.vertices) for e in me.edges]; bpy.data.objects.remove(o); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me); nb = {}
    for a, c in E_: nb.setdefault(a, []).append(c); nb.setdefault(c, []).append(a)
    RI, da = [], set()
    for a in sorted(nb):
        if a in da: continue
        r = [a]; da.add(a); q = a
        while True:
            w = [c for c in nb[q] if c not in da]
            if not w: break
            q = w[0]; r.append(q); da.add(q)
        r = r if len(r) < 3 or r[1] < r[-1] else r[:1] + r[1:][::-1]; RI.append(V[r])           # Laufrichtung wie in der Schriftdatei
    P = np.concatenate(RI); K_, o_ = [], 0
    for r in RI: n = len(r); K_ += [(o_ + i, o_ + (i + 1) % n) for i in range(n)]; o_ += n
    v, _, f, _, _, _ = delaunay_2d_cdt([Vector(q) for q in P], K_, [], 0, 1e-6); v = np.array(v); f = np.array(f); c = v[f].mean(1); wi = np.zeros(len(c), int)
    for r in RI:                                                                                 # Umlaufzahl: überlappende Teile bleiben gefüllt, Löcher leer
        for (x0, y0), (x1, y1) in zip(r, np.roll(r, -1, 0)):
            if y0 == y1: continue
            k = ((y0 > c[:, 1]) != (y1 > c[:, 1])) & (c[:, 0] < (x1 - x0) * (c[:, 1] - y0) / (y1 - y0) + x0); wi += k * (1 if y1 > y0 else -1)
    f = f[wi != 0]; a = v[f]; e, g = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; dr = e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0] < 0; f[dr] = f[dr][:, ::-1]; ka = {(t[i], t[(i + 1) % 3]) for t in f.tolist() for i in range(3)}; return v, f, [(a, c) for a, c in ka if (c, a) not in ka]
def txt(b, s_, gr, ort, m, weit=9., erh=.0016, file=IT8, flach=False, eng=.6):
    """echte Schrift als Netz: ort = Mitte (Höhe = Versalhöhe) auf der Fläche; Vorderseite nach −y, flach = liegend, lesbar von Süden"""
    v, f, ka = schriftnetz(s_, file, eng); n = len(v); u = np.unique(f); lo, hi = v[u, 0].min(), v[u, 0].max(); q = gr * min(1., weit / ((hi - lo) * gr)); x = (v[:, 0] - (lo + hi) / 2) * q; y = (v[:, 1] - .364) * q; F = [tuple(t) for t in f.tolist()] + [(a + n, c + n, c, a) for a, c in ka]
    x, y, z = np.r_[x, x], np.r_[y, y], np.r_[np.full(n, erh / 2), np.full(n, -erh / 2)]; b.eben = getattr(b, 'eben', []) + [(len(b.F), len(b.F) + len(F))]; return b.add(np.stack([x, y, z] if flach else [x, -z, y], 1) + np.array(ort, float), F, m)
def fertig_(b, e=None, loc=(0, 0, 0)):
    """Netz mit scharfen Kanten und flächengewichteten Normalen (ebene Flächen bleiben eben, Fasen weich)"""
    o = glaetten(b.fertig(loc)); [setattr(p, 'use_smooth', False) for u, v in getattr(b, 'eben', []) for p in o.data.polygons[u:v]]; w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 100
    if e is not None: o.parent = e
    return o
def schacht(k, name, x, y, z, OE, e):
    """Messingplatte mit Öffnungen OE = [(x0, x1, Tiefe)] (gegenüber x, y) und dunklem Schachtboden"""
    rk = lambda x0, x1, d, r: rr(x1 - x0, d, r, 6) + np.array(((x0 + x1) / 2 + x, y)); x0, x1, d = min(o[0] for o in OE), max(o[1] for o in OE), max(o[2] for o in OE)
    R_ = [[tuple(p) for p in rk(x0 - RAND, x1 + RAND, d + 2 * RAND, .017)]] + [[tuple(p) for p in rk(*o, .0095)][::-1] for o in OE]; o = platte_(name, R_, z - .004, z + PLH, ms(), .0014); o.parent = e
    b = Bau(name + '_boden'); [b.box((c[1] - c[0] + .006, c[2] + .006, .004), ((c[0] + c[1]) / 2 + x, y, z + BODEN - .002), dunkel(k)) for c in OE]; b.fertig().parent = e; return o
def klappen(k, name, x, y, z, x0, x1, d, e, eck=(1, 1)):
    """zwei Klappen in Landesfarbe an der vorderen und hinteren Kante eines Schachts; eck = Außenecken links und rechts gerundet; Rückgabe (vorn, hinten)"""
    K = []; w = (x1 - x0) / 2 - .0005; r_ = .0092; bo = [(r_ * (1 - math.sin(a)), r_ * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 7)]
    for q in (-1, 1): b = Bau(name); m = satin('sl_klappe_' + k, hexmix(plan.FARBE[k], '#101820', .07), .36, .35, .02); l_ = d / 2 - .0015; P = [(w - u, -.0005 + v) for u, v in bo[::-1]] if eck[1] else [(w, -.0005)]; P2 = [(-w + u, -.0005 + v) for u, v in bo] if eck[0] else [(-w, -.0005)]; P = [(w, l_ - .0004)] + P + P2 + [(-w, l_ - .0004)]; b.prisma([(u, -q * v) for u, v in P], -.0009, .0009, m, 'z'); o = b.fertig(((x0 + x1) / 2 + x, y + q * (d / 2 - .0014), z + PLH - .0024)); o.parent = e; K.append(o)
    return K
def saeule(name, H, farbe, zahl=None, partei=None, frage=None, fc='#fbf9f4', schlitz=False):
    """Säule mit Oberkante H über dem Block (Nullpunkt = Blockoberfläche): Lack, Schattenfuge, helle Deckplatte, Schrift"""
    b = Bau(name); m = satin('sl_lack_' + farbe, farbe, *((.34, .45) if sum(hexrgb(farbe)) > 180 else (.52, .10)), .03); F_, T = .0022, .0075; a = np.linspace(0, math.pi / 2, 4); fa = lambda q: [(F_ * (1 - math.cos(w)), q - F_ + F_ * math.sin(w)) for w in a]
    rundkoerper(b, SB, SB, .0085, [(0, -FUSSTIEF)] + fa(H - T - .0022), m, (0, 0, 0), 'xy', (True, True)); rundkoerper(b, SB - .006, SB - .006, .006, [(0, H - T - .003), (0, H - T + .001)], ms(), (0, 0, 0), 'xy'); f1 = [(e, z) for e, z in fa(H)]; rundkoerper(b, SB, SB, .0085, [(e, 2 * H - T - z) for e, z in f1[::-1]] + f1, deck(), (0, 0, 0), 'xy', (True, True)); v = -SB / 2 - .0006; dk = farbe if farbe != '#ffffff' else '#24242a'
    if zahl: txt(b, zahl, .0450, (0, v, H - .0375), weiss(), .083); txt(b, partei, .0290, (0, v, H - .0775), weiss(), .083); txt(b, zahl, .0360, (0, -.011, H), satin('sl_zahl_' + dk, dk, .4, .2, 0.), .080, .0012, flach=True)
    if frage: txt(b, '?', .112, (0, v, H - .072), satin('sl_frage_' + fc, fc, .4, .2, 0.), .085, .0020)
    if schlitz: rundkoerper(b, .0905, .0170, .004, [(0, H - .0002), (0, H + .0011), (.0004, H + .0015), (.0028, H + .0015), (.0032, H + .0011), (.0032, H + .0004)], ms(), (0, LY, 0), 'xy'); b.box((.0845, .0110, .0004), (0, LY, H + .0003), M('sl_schlitz', '#17181b', .8))
    return fertig_(b)
def schild(b, z, zahl, wort, h=.060):
    """Emailleschild mit Messingrand, passt durch den Schlitz (.0841 × .0106)"""
    q = h / .046; rundkoerper(b, .080, h, .006, [(.0007, -.0026), (0, -.0020), (0, .0020), (.0007, .0026)], ms(), (0, LY, z), 'xz', (True, True)); rundkoerper(b, .0752, h - .0048, .0045, [(.0004, -.0032), (0, -.0029), (0, .0029), (.0004, .0032)], rot(), (0, LY, z), 'xz', (True, True)); txt(b, zahl, .0320 * q, (0, LY - .0036, z + .0065 * q), weiss(), .068, .0012); txt(b, wort, .0132 * q, (0, LY - .0036, z - .0125 * q), weiss(), .068, .0010, IT8)
def lehre_bau(k, H, G, schild_=None, eigen=True):
    """rote Maßlehre auf der niedrigeren Säule: Grundbalken, Stange mit Spitzen, Oberbalken auf Höhe der höheren Säule, davor das Schild; Rückgabe (Körper, Fühler)"""
    b = Bau('lehre_' + k); r = rot(); b.box((.0800, .0080, .0044), (0, LY, H - .0006), r, .0006)
    if G > .03:
        b.zyl((0, LY, H), (0, LY, H + G - .002), .0015, r, 14); h = .0082
        b.dreh([(0, H + .0015), (.0043, H + .0015 + h), (0, H + .0015 + h)], (0, LY, 0), r, 20); b.dreh([(0, H + G - .0037), (.0043, H + G - .0037 - h), (0, H + G - .0037 - h)], (0, LY, 0), r, 20)
    else: b.box((.0040, .0040, G - .002), (0, LY, H + G / 2 - .001), r)
    b.box((.0800, .0062, .0036), (0, LY, H + G - .0018), r, .0006)
    if schild_: schild(b, H + G / 2 - .0008, *schild_)
    o = fertig_(b); f = Bau('fuehler_' + k); s_ = -1 if k != 'HB' else 1; f.box((.0560, .0040, .0022), (s_ * .0115, LY, H + G - .0018), r); f.box((.0050, .0074, .0050), (s_ * .0373, LY, H + G - .0025), ms(), .0006); return o, fertig_(f)
def rollen_netz(w):
    """eine Ziffernrolle: Mantel mit Bild (0 unten … 9 oben), Kanten gefast; Achse = x, Ziffer d steht vorn, wenn rotation.x = d·36°"""
    P = 1400 / .0415; W_, H_ = round(w * P / 4), round(TAU * ZR * P / 4); im = Image.new('L', (W_, H_), 255); d = ImageDraw.Draw(im); c = H_ / 10; f = pil_font(IT8, c * 1.09)
    for i in range(10): x0, y0, x1, y1 = f.getbbox(str(i)); u0, v0, u1, v1 = f.getbbox('0'); d.text((W_ / 2 - (x0 + x1) / 2, H_ - (i + .5) * c - (v0 + v1) / 2), str(i), font=f, fill=0)
    a = np.asarray(im, float)[:, :, None] / 255; hell, dkl = (np.array(hexrgb(q)) / 255 for q in ('#fbf8f1', '#1b1c20')); bi = img_to_blender(hell * a + dkl * (1 - a), 'sl_ziffern')
    def mm(nt, b): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bi; t.interpolation = 'Cubic'; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38; b.inputs['Coat Weight'].default_value = .3; b.inputs['Coat Roughness'].default_value = .15
    n, fz = 160, .0012; prof = [(-w / 2, ZR - fz), (-w / 2 + fz, ZR), (w / 2 - fz, ZR), (w / 2, ZR - fz)]; ph = np.arange(n + 1) / n * TAU - math.pi / 10; V = [(x, -r * math.cos(p), r * math.sin(p)) for p in ph for x, r in prof]; F, UV = [], []
    for i in range(n):
        for j in range(3): F.append((i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1, (i + 1) * 4 + j)); u = [prof[q][0] / w + .5 for q in (j, j + 1)]; UV += [(u[0], i / n), (u[1], i / n), (u[1], (i + 1) / n), (u[0], (i + 1) / n)]
    F += [tuple(i * 4 for i in range(n)), tuple(i * 4 + 3 for i in range(n))[::-1]]; UV += [(.02, .001)] * (2 * n); me = bpy.data.meshes.new('rolle'); me.from_pydata(V, [], F); me.materials.append(G_('sl_rolle', mm)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * (3 * n) + [False] * 2); me.update(); return me
def zaehlwerk(x, y, z, e):
    """rotes Emaille-Gehäuse mit Fenster, vier echte Ziffernrollen auf einer Achse; Rückgabe (Leerobjekt, Rollen)"""
    ort = empty('zaehlwerk', (x, y, z)); ort.parent = e; b = Bau('zaehlwerk_g'); r = rot(); n = 8; unten = -FUSSTIEF; H = ZH - unten; zm = (ZH + unten) / 2; rw, lu = .0545, .0025; fw, fh = 4 * rw + 3 * lu + .006, .0500; vy = -ZD / 2
    f_ = .011; A_ = [(rr(ZW, H, .016, n), ZD / 2)] + [(rr(ZW - 2 * f_ * (1 - math.cos(a)), H - 2 * f_ * (1 - math.cos(a)), .016 - f_ * (1 - math.cos(a)) * .8, n), vy + f_ * (1 - math.sin(a))) for a in np.linspace(0, math.pi / 2, 6)]
    fe = lambda q: rr(fw + 2 * q, fh + 2 * q, .005 + q, n) + np.array((0, ZA - zm)); A_ += [(fe(.0046), vy), (fe(.0046), vy + .004)]; N_ = 4 * (n + 1)
    V = np.concatenate([np.stack([P[:, 0], np.full(N_, d), P[:, 1] + zm], 1) for P, d in A_]); b.add(V, [(j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i) for j in range(len(A_) - 1) for i in range(N_)] + [tuple(range(N_))[::-1]], r, True)
    B_ = [(fe(.0050), vy + .0005), (fe(.0050), vy - .0016), (fe(.0042), vy - .0024), (fe(.0010), vy - .0024), (fe(0.), vy - .0014), (fe(0.), vy + .0060)]; V = np.concatenate([np.stack([P[:, 0], np.full(N_, d), P[:, 1] + zm], 1) for P, d in B_]); b.add(V, [(j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i) for j in range(len(B_) - 1) for i in range(N_)], ms(), True)      # Messingrahmen des Fensters
    u = rr(ZW - .030, ZH - .024, .010, n) + np.array((0, ZH / 2)); i_ = rr(ZW - .034, ZH - .028, .008, n) + np.array((0, ZH / 2)); V = np.concatenate([np.stack([P[:, 0], np.full(N_, d), P[:, 1]], 1) for P, d in ((u, vy + .0003), (u, vy - .0008), (i_, vy - .0008), (i_, vy + .0003))]); b.add(V, [(j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i) for j in range(3) for i in range(N_)], ms(), True)
    txt(b, ZTEXT, .0350, (0, vy - .0006, ZA + fh / 2 + .0046 + .0235), weiss(), .236, .0016, eng=.8); by = vy + .0075 + ZR; ac = Bau('zaehlwerk_achse'); ac.zyl((-fw / 2 - .012, by, ZA), (fw / 2 + .012, by, ZA), ZR - .010, M('sl_achse', '#3a3c40', .5, metal=.6), 48)
    g = fertig_(b, ort); ac.fertig().parent = ort; RO = []; me = rollen_netz(rw)
    for i in range(4): o = link(bpy.data.objects.new(f'rolle{i}', me)); o.location = ((i - 1.5) * (rw + lu), by, ZA); o.rotation_mode = 'XYZ'; o.parent = ort; RO.append(o)
    return ort, g, RO

# ===================================================================== Aufbau
def bauen():
    R = types.SimpleNamespace(mov=[], vals=[], teile={}); S, LE, KL = {}, {}, {}
    for k in REIHE:
        x, y, z = ORT[k]; e = KH.GR[LAND[k]]; U = UMFRAGE[k]; n = len(U); X = [(i - (n - 1) / 2) * SA for i in range(n)]; h = SB / 2 + SPALT; OE = [(q - h, q + h, 2 * h) for q in X]
        if k == 'SL': OE[0] = (X[0] + PX0 - h, X[0] + h, 2 * h)                # der Partner bekommt links neben der SPD-Säule seinen eigenen Platz und kann heranrücken
        schacht(LAND[k], 'schacht_' + k, x, y, z, OE, e); [KL.__setitem__((k, i), klappen(LAND[k], f'klappe_{k}{i}', x, y, z, q - h, q + h, 2 * h, e)) for i, q in enumerate(X)]
        if k == 'SL': [bpy.data.objects.remove(o) for o in KL[k, 0]]; tr = X[0] + PX1 + SB / 2 + .0006; KL[k, 0] = klappen(k, 'klappe_SL0', x, y, z, tr, X[0] + h, 2 * h, e, (0, 1)); KL[k, -1] = klappen(k, 'klappe_SLp', x, y, z, OE[0][0], tr, 2 * h, e, (1, 0))
        ni = min((w, i) for i, (_, w) in enumerate(U[:2]))[1]
        for i, (pa, we) in enumerate(U): o = saeule(f'saeule_{k}{i}', we * KS, PARTEI[pa], f'{we} %', pa, schlitz=i == ni or (k == 'HB' and i < 2)); o.parent = e; S[k, i] = (o, x + X[i], y, z, we); R.mov.append(o)
        d = abs(U[0][1] - U[1][1]); le, fu = lehre_bau(k, U[ni][1] * KS, d * KS, (f'+{d}', 'Punkte', .046 if k == 'NI' else .060) if k != 'HB' else None); le.parent = S[k, ni][0]; fu.parent = le; LE[k] = (le, fu, d * KS + .009); R.mov += [le, fu]
    b = Bau('schild_HB'); H = UMFRAGE['HB'][1][1] * KS; schild(b, H + .0385, '+1', 'Punkt'); [b.zyl((q * .024, LY, H - .002), (q * .024, LY, H + .010), .0018, ms(), 12) for q in (-1, 1)]; b.box((.0800, .0080, .0044), (0, LY, H - .0006), rot(), .0006); sb = fertig_(b); sb.parent = S['HB', 1][0]; R.mov.append(sb)
    pa = saeule('partner', PH_, '#8e949a', frage=True); pa.parent = KH.GR['SL']; vs = [saeule(f'vorschau{i}', .26, '#eeeae0', frage=True, fc='#3a3e45') for i in (0, 1)]; [setattr(o, 'parent', KH.GR['NI']) for o in vs]
    xh, yh, zh = ORT['HB']; schacht('NI', 'schacht_ZW', xh, ZY, zh, [(-ZW / 2 - SPALT, ZW / 2 + SPALT, ZD + 2 * SPALT)], KH.GR['NI']); KL['HB', 'z'] = klappen('NI', 'klappe_ZW', xh, ZY, zh, -ZW / 2 - SPALT, ZW / 2 + SPALT, ZD + 2 * SPALT, KH.GR['NI']); zw, zg, RO = zaehlwerk(xh, ZY, zh, KH.GR['NI']); R.mov += [pa, *vs, zw, *RO, *(o for v in KL.values() for o in v)]
    R.teile = dict(saeulen={q: v[0] for q, v in S.items()}, lehren=LE, schild=sb, partner=pa, vorschau=vs, zaehlwerk=zw, gehaeuse=zg, rollen=RO, klappen=KL)
    def setze(t):
        t = t % L; vz = 5.9 < t < 12.                                       # solange stehen im Bremer Schacht die neutralen Säulen, die echten warten tiefer
        for (k, i), (o, x, y, z, we) in S.items(): o.location = (x, y, z + hoch(k, i, t) - (2. if k == 'HB' and vz else 0.))
        for k, (le, fu, hub) in LE.items(): a, f = lehre(k, t); le.location = (0, 0, -hub * (1 - a)); fu.location = ((.0335 if k == 'HB' else -.0335) * f, 0, 0)
        a = RUCK + .14; w = WEG['HB'] + .30; sb.location = (0, 0, -.0755 * (1 - feder(t - a, T=.62) * (1 - se(w + .06, w + .40, t))))
        x, y, z = ORT['SL']; xs = x - SA / 2; q = feder(t - ALLEIN) * (1 - se(WEG['SL'] + .62, WEG['SL'] + 1.42, t)); pa.location = (xs + PX0 + (PX1 - PX0) * se(ALLEIN + .92, ALLEIN + 1.50, t) * (t < WEG['SL'] + 2.), y, z - (PH_ + TIEF) * (1 - q))
        for i, o in enumerate(vs): o.location = (xh + (i - .5) * SA, yh, zh - .26 + vorschau(i, t) - (0. if vz else 2.))
        zw.location = (xh, ZY, zh - (ZH + ZTIEF) * (1 - feder(t - ZAUF, T=.85) * (1 - se(*ZAB, t))))
        for o, v in zip(RO, rollen(jahr(t))): o.rotation_euler = (math.radians(36 * v + 4.5), 0, 0)
        for (k, i), (v, h) in KL.items(): a = math.pi / 2 * offen(k, i, t); v.rotation_euler = (-a, 0, 0); h.rotation_euler = (a, 0, 0)
    R.setze = setze; setze(0.); return R
