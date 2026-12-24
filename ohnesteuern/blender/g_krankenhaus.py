"""Krankenhaus: viergeschossiges Bettenhaus mit eingerichteten Patientenzimmern, OP und Säuglingsstation, gläsernes Treppenhaus mit grünem Turmkopf und weißem Kreuz,
Notaufnahme mit Vordach und Rettungswagen, Dachlandeplatz mit gelbem Rettungshubschrauber, Garten mit Bänken.
Dieses Gebäude stürzt NICHT ein: start() gibt immer None zurück, das ganze Haus ist deshalb zu wenigen Netzen zusammengefasst."""
from umfeld import *
X0, XA, XT, X1 = -8.4, 1.9, 4.9, 9.0                    # Bettenhaus X0…XA, Treppenhaus XA…XT, Notaufnahme XT…X1
Y0, Y1, YN = 0., 10., .4                               # YN = Vorderkante Notaufnahme
ZS, ZE, GH = .36, 4.15, 3.2; ZD = ZE + 3 * GH          # Boden Erdgeschoss, Boden 1. OG, Geschosshöhe, Dach
ZP, ZT = 15.62, 18.2                                   # Oberkante Landeplatz, Oberkante Turm
RAUM = ((-8.1, -4.87), (-4.75, -1.63), (-1.51, 1.6)); FEN = ((-7.72, -5.18), (-4.46, -1.92), (-1.20, 1.34))
GRUEN, TUERKIS, BLATT, MINT, GELB = '#12805f', '#23a094', '#6fb35c', '#a9d8c8', '#f3c11b'

# ====================================================================== Oberflächen
def paneel(c='#eef0ec', fuge='#9aa2a3', lang=1.6, hoch=.8, dz=0., rough=.42):
    """große Fassadenplatten mit Schattenfugen, um die Ecke laufend"""
    def f(nt, b):
        L = nt.links; v, s = _wandvek(nt, ort(nt, (1, 1, 1), (0, 0, dz))); q = _stein(nt, v, 0., Scale=1., Brick_Width=lang, Row_Height=hoch, Mortar_Size=.012, Mortar_Smooth=.1, Bias=0., Color1=c, Color2=dunkler(c, .95), Mortar=fuge)
        L.new(_mal(nt, q.outputs['Color'], _rau(nt, ort(nt, (2., 2., .2)), 1., 4, .35, .78, 1., .96)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = .12
        L.new(_bump(nt, rech(nt, 'SUBTRACT', 1., q.outputs['Fac']), .8, .014), b.inputs['Normal'])
    return G_(f'paneel{c}{lang}{hoch}{dz}', f)
WEISS = lambda: paneel(dz=-ZE); GRAU = lambda: paneel('#c9cfcf', '#878f91', 1.6, .8, -ZE); GRUENP = lambda: paneel(GRUEN, '#0b4d3a', 1.5, .775, -15.1, .35)
ALU = lambda: farbe('#5b6468', .35, .55); HELLALU = lambda: farbe('#c4cacb', .32, .6); WL = lambda: farbe('#f1f2ee', .38, 0, .3); DUNKEL = lambda: farbe('#23292b', .5)
HOLZ = lambda a=2: holz('#c79255', '#93612f', a, .5, .15); LAMELLEN = lambda: [holz('#cf9a5c', '#a06c38', 2), holz('#c08a4c', '#8d5c2d', 2), holz('#d6a669', '#a97844', 2)]
KLAR = lambda: glas((.96, .98, .975), .42, .012, .02); KLAR2 = lambda: glas((.98, .99, .985), .24, .012, .006)
def feinkies(c='#cfccc2'):
    def f(nt, b): L = nt.links; o = ort(nt); L.new(_mal(nt, _misch(nt, _rau(nt, o, 42, 2, .35, .65), dunkler(c, .72), dunkler(c, 1.08)), _rau(nt, o, .8, 4, .3, .7, .88, 1.05)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; L.new(_bump(nt, _rau(nt, o, 42, 2, .3, .7), .6, .015), b.inputs['Normal'])
    return G_(f'feinkies{c}', f)
MILCH = lambda: farbe('#e6efee', .25, 0, .5)

# ====================================================================== kleine Helfer
def quad_uv(P, m, name='bild'):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in P], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); me.update(); return me
def fasen(n, P, x0, x1, m, b=.05, seg=3, achse='x'):
    """Profil (u, z) quer ausgezogen, alle Kanten rund gefast"""
    bm = bmesh.new(); f = (lambda a, u, z: (a, u, z)) if achse == 'x' else (lambda a, u, z: (u, a, z)); A = [bm.verts.new(f(x0, *p)) for p in P]; B = [bm.verts.new(f(x1, *p)) for p in P]; k = len(P); bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], B[i], B[(i + 1) % k], A[(i + 1) % k])) for i in range(k)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=b, segments=seg, affect='EDGES', profile=.5); bm.verts.index_update(); n.add([tuple(v.co) for v in bm.verts], [tuple(v.index for v in q.verts) for q in bm.faces], m); bm.free(); return n
def blattwerk(n, P, g, m, seed=1):
    """kleine Blätter als Rauten um die Punkte P (k × 3), Größe g"""
    r = np.random.default_rng(seed); P = np.asarray(P, float); k = len(P); a = r.normal(size=(k, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(size=(k, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; s = (g * r.uniform(.7, 1.4, k))[:, None]
    return n.add(np.stack([P + a * s, P + b * s * .5, P - a * s, P - b * s * .5], 1).reshape(-1, 3), np.arange(k * 4).reshape(-1, 4).tolist(), m)
def laubstoff(): return bpy.data.materials.get('kh_laub') or laubmat('kh_laub', '#4c7a35', '#86ab4c', .30)
def pflanze(n, x, y, z, h=1.5, seed=1, topf='#e9e9e4'):
    n.dreh([(0, 0), (.17, 0), (.22, .42), (.19, .42), (.18, .36), (0, .36)], (x, y, z), farbe(topf, .4), 20); r = np.random.default_rng(seed); k = 150; q = r.normal(size=(k, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= r.uniform(.3, 1., k)[:, None]; n.zyl((x, y, z + .36), (x, y, z + h * .7), .018, farbe('#6d5638', .9), 6)
    return blattwerk(n, np.array((x, y, z + h * .68)) + q * (.34, .34, h * .32), .11, laubstoff(), seed)
def beet(x0, x1, y0, y1, z=0., seed=1, hoch=.30, farben=('#f4efe2', '#f0c63a', '#8e78c0', '#e59a62'), rand=None, dicht=1., H=None):
    """Blumenbeet mit Erde, Blattwerk und offenen Blüten"""
    n = Netz('beet'); r = np.random.default_rng(seed); A = (x1 - x0) * (y1 - y0); n.box((x1 - x0, y1 - y0, .10), ((x0 + x1) / 2, (y0 + y1) / 2, z + .05), farbe('#5a4633', .95))
    if rand:
        for a, b, c, d in ((x0 - .07, x1 + .07, y0 - .07, y0), (x0 - .07, x1 + .07, y1, y1 + .07), (x0 - .07, x0, y0, y1), (x1, x1 + .07, y0, y1)): n.box((b - a, d - c, rand[1]), ((a + b) / 2, (c + d) / 2, z + rand[1] / 2), rand[0], .01)
        z += rand[1] - .10; n.box((x1 - x0, y1 - y0, .04), ((x0 + x1) / 2, (y0 + y1) / 2, z + .06), farbe('#5a4633', .95))
    k = int(A * 330 * dicht); P = np.stack([r.uniform(x0 + .03, x1 - .03, k), r.uniform(y0 + .03, y1 - .03, k), z + .08 + hoch * r.random(k) ** .8 * .8], 1); blattwerk(n, P, .055, laubstoff(), seed)
    k = int(A * 58 * dicht); C = np.stack([r.uniform(x0 + .05, x1 - .05, k), r.uniform(y0 + .05, y1 - .05, k), z + .08 + hoch * r.uniform(.72, 1.1, k)], 1); a = np.arange(6) / 6 * TAU; g = r.integers(0, len(farben), k)
    for j, c in enumerate(farben):
        Q = C[g == j]; s = r.uniform(.035, .06, len(Q)); ne = r.normal(size=(len(Q), 2)) * .35; V = np.stack([np.stack([Q[:, 0] + s * math.cos(w), Q[:, 1] + s * math.sin(w), Q[:, 2] + s * (math.cos(w) * ne[:, 0] + math.sin(w) * ne[:, 1])], 1) for w in a], 1)
        if len(Q): n.add(V.reshape(-1, 3), np.arange(len(Q) * 6).reshape(-1, 6).tolist(), farbe(c, .7))
    return H.teil(n, 'beet') if H else fest(n)
def textnetz(text, h, m, tief=.02, datei='font_IT800.ttf', sperren=1.):
    """Schrift als Netz: Mitte im Ursprung, Versalhöhe h, liegt in der x-z-Ebene und ist von −y aus lesbar"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.font = bpy.data.fonts.load(f'{D}/{datei}', check_existing=True); c.size = h / .73; c.extrude = tief / 2; c.resolution_u = 3; c.space_character = sperren; q = link(bpy.data.objects.new('t', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
    v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 0] -= (v[:, 0].min() + v[:, 0].max()) / 2; v[:, 1] -= h / 2; me.vertices.foreach_set('co', np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).astype(np.float32).ravel()); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update(); return me
def beschriftet(text, b, h, bg, fg='#ffffff', caps=.6, datei='font_BarlowCondensed-SemiBold.ttf', px=260, links=None):
    """Schild b × h m, Schrift mit Versalhöhe caps · h; links = 'kreuz' setzt ein weißes Kreuz davor"""
    W, H_ = round(b * px), round(h * px); im = Image.new('RGB', (W, H_), hexrgb(bg)); d = ImageDraw.Draw(im); s = 10
    while True:
        f = ImageFont.truetype(f'{D}/{datei}', s); q = d.textbbox((0, 0), 'H', font=f)
        if q[3] - q[1] >= H_ * caps or d.textlength(text, font=f) > W * (.92 if not links else .92 - .8 * H_ / W): break
        s += 2
    x = W / 2
    if links: k = H_ * .62; cx = W * .04 + k / 2; [d.rectangle((cx - a, H_ / 2 - b_, cx + a, H_ / 2 + b_), fill=hexrgb(fg)) for a, b_ in ((k / 2, k * .16), (k * .16, k / 2))]; x = (cx + k / 2 + W) / 2
    q = d.textbbox((0, 0), 'H', font=f, anchor='ls'); d.text((x, H_ / 2 + (q[3] - q[1]) / 2), text, font=f, fill=hexrgb(fg), anchor='ms'); return im
def kreuz(H, F, u, z, s, m, t=.02, tief=.07, d=.31):
    n = Netz('kreuz'); F.kiste(n, u - s / 2, u + s / 2, t, t + tief, z - s * d / 2, z + s * d / 2, m, .012); [F.kiste(n, u - s * d / 2, u + s * d / 2, t, t + tief, a, b, m, .012) for a, b in ((z - s / 2, z - s * d / 2), (z + s * d / 2, z + s / 2))]; return H.teil(n, 'schild')
def latten(H, F, u0, u1, z0, z1, aus=(), t=.035, tief=.055, b=.085, l=.045, seed=1):
    """senkrechte Holzlamellen vor dunklem Grund; aus = Öffnungen (u0, u1, z0, z1), die frei bleiben"""
    r = random.Random(seed); n = Netz('latten'); M_ = LAMELLEN(); dk = farbe('#3b3228', .9); k = max(1, round((u1 - u0) / (b + l))); w = (u1 - u0) / k
    for i in range(k):
        a, e = u0 + i * w, u0 + (i + 1) * w; z = z0; m = r.choice(M_)
        for (p, q) in sorted((c, d) for x, y, c, d in aus if y > a + .01 and x < e - .01) + [(z1, None)]:
            if p > z + .02: F.kiste(n, a, e, .003, t, z, p, dk); F.kiste(n, a + l / 2, e - l / 2, t, t + tief, z + .01, p - .01, m)
            z = q if q is not None else z
    return H.teil(n, 'latten')
def kasten(H, F, u0, u1, z0, z1, vor, d, m, m2=None):
    """vorstehende Einfassung eines Fensters; m2 = andere Farbe für die linke Wange"""
    n = Netz('kasten'); F.kiste(n, u0 - d, u0, .003, vor, z0 - d, z1 + d, m2 or m, .008); F.kiste(n, u1, u1 + d, .003, vor, z0 - d, z1 + d, m2 or m, .008); F.kiste(n, u0, u1, .003, vor, z1, z1 + d, m, .008); F.kiste(n, u0, u1, .003, vor * .7, z0 - d, z0, m, .008); return H.teil(n, 'kasten')
def glasfront(H, F, u0, u1, zs, nx, m, tief=.10, w=.055, gruppe='glas'):
    """Pfosten-Riegel-Fassade: zs = Höhen der Riegel von unten nach oben"""
    n = Netz('pfosten')
    for i in range(nx + 1): u = u0 + (u1 - u0) * i / nx; F.kiste(n, u - w / 2, u + w / 2, -tief, .03, zs[0], zs[-1], m, .006)
    [F.kiste(n, u0, u1, -tief * .8, .015, z - w / 2, z + w / 2, m, .006) for z in zs]; H.teil(n, 'rahmen'); g = Netz('glas'); [F.kiste(g, u0 + .01, u1 - .01, -.05, -.036, a, b, glas()) for a, b in zip(zs, zs[1:])]; H.teil(g, gruppe)
def gelaender(n, P, h=.95, m=None, stab=.9, mitte=2, r=.022):
    """Geländer entlang der Punkte P (Fußpunkte)"""
    m = m or HELLALU(); P = [np.array(p, float) for p in P]; up = np.array((0, 0, 1.)); n.zug([p + up * h for p in P], r * 1.2, m, 8); [n.zug([p + up * h * (j + 1) / (mitte + 1) for p in P], r * .6, m, 6) for j in range(mitte)]
    for a, b in zip(P, P[1:]): k = max(1, round(np.linalg.norm(b - a) / stab)); [n.zyl(a + (b - a) * i / k, a + (b - a) * i / k + up * h, r, m, 8) for i in range(k + 1)]
    return n

# ====================================================================== Menschen in Berufskleidung (gesichtslos)
KLEID = {'pflege': ('#3aa596', '#f3f4f1', '#f4f4f2', 0, None), 'pflege2': ('#8cc8dc', '#f3f4f1', '#f4f4f2', 0, None), 'arzt': ('#f6f7f5', '#b9c7cf', '#e9e9e6', 1, None), 'op': ('#3f9a7a', '#3f9a7a', '#dfe6e2', 0, '#2f8266'), 'sani': ('#f0c423', '#22334a', '#1d1f22', 0, None), 'patient': ('#86b6d8', '#86b6d8', '#f4f4f2', 0, None), 'patient2': ('#a8c58e', '#a8c58e', '#f4f4f2', 0, None), 'blau': ('#5d8fb8', '#4a4f58', '#e9e9e6', 0, None), 'grau': ('#8d949a', '#39424e', '#1d1f22', 0, None)}
def person(H, wer, lage_, ort_, rz=0., kleid=None, X=None):
    """Figur; kleid färbt Oberteil, Hose, Schuhe (und beim OP-Team die Haube) um. Name beginnt nicht mit „mensch“, damit sie nie ausgeblendet wird"""
    name = f'kh_{wer}_{lage_}_{kleid}'; me = bpy.data.meshes.get(name)
    if me is None:
        me = figuren._netz(wer, lage_)
        if kleid:
            me = me.copy(); me.name = name; _, c, _, _ = figuren._daten(wer); h = figuren.punkte(wer, 'steht')[:, 2]; o, u, s, lang, haube = KLEID[kleid]; c = c.copy(); alt = np.round(c * 1e5).astype(np.int64); f = lambda q: (np.array(hexrgb(q)) / 255.) ** 2
            for q in np.unique(alt, axis=0):
                i = (alt == q).all(1); a, b = h[i].min(), h[i].max()
                if a < .055 and b < .3 or (a < .055 and b > .8 and i.sum() < 700): c[i] = f(s)
                elif b < 1.12: c[i] = f(u); c[i & (h > .60)] = f(o) if lang else f(u)
                elif a > .80 and b < 1.57: c[i] = f(o)
                elif a > 1.25 and haube: c[i] = f(haube)
            me.color_attributes['Col'].data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel()); me.update()
    o = link(bpy.data.objects.new('kh_person', me)); o.matrix_world = X if X is not None else lage(ort_, (0, 0, rz))
    if H: H.kinder.append(o)
    return o

# ====================================================================== Einrichtung
def decke_netz(n, c, y0=-.99, y1=.40, bauch=1.):
    """Bettdecke, die sich über den Körper wölbt und an den Seiten herabhängt"""
    U = np.linspace(-1, 1, 21); V_ = np.linspace(0, 1, 15); P = []
    for v in V_:
        for u in U:
            a = abs(u); x = math.copysign(min(a / .82, 1.) * .47 + max(0, a - .82) * .12, u); y = y0 + (y1 - y0) * v; h = .30 * bauch * (1 - min(1, a / .82) ** 4) * (1 + .22 * math.exp(-((v - .06) / .10) ** 2)); z = .69 + h - max(0, a - .82) * 1.15 + .010 * math.sin(9 * x + 14 * y) * (a < .8) + .006 * math.sin(31 * y + 5 * x); P.append((x, y, z))
    k = len(U); O_ = P[-3 * k:] + [(p[0] * .97, p[1] + .07, .66 + (p[2] - .66) * .45 if p[2] > .66 else p[2]) for p in P[-k:]]; P = [(p[0], y0 - .035, min(p[2], .60)) for p in P[:k]] + P; n.add(P, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(V_)) for j in range(k - 1)], farbe(c, .9), True); n.add([(p[0] * 1.012, p[1] + .012, p[2] + .016) for p in O_], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(3) for j in range(k - 1)], farbe('#f7f7f3', .9), True); return n
def krankenbett(H, x, y, z, rz=-math.pi / 2, c=TUERKIS, wer=None, tropf=True, kleid='patient', holzton=True):
    """Pflegebett: Kopfende bei +y vor der Drehung; rz = −90° dreht das Kopfende nach +x"""
    n = Netz('kbett'); X = lage((x, y, z), (0, 0, rz)); n.X = X; w = WL(); g = HELLALU(); hb = HOLZ(0) if holzton else farbe(MINT, .4); weich = farbe('#f7f7f3', .85); dk = farbe('#3b4347', .5)
    n.box((.86, 1.96, .07), (0, 0, .43), g, .01); n.box((.34, .9, .16), (0, 0, .28), farbe('#d5dadb', .4), .03); n.box((.92, 2.0, .15), (0, 0, .57), weich, .05); [n.zyl((p * .36 - .025, q * .82, .075), (p * .36 + .025, q * .82, .075), .075, dk, 14) for p in (-1, 1) for q in (-1, 1)]; [n.zyl((p * .36, q * .82, .1), (p * .36, q * .82, .42), .02, g, 8) for p in (-1, 1) for q in (-1, 1)]
    for q, h in ((-1, .82), (1, 1.05)): n.box((.94, .045, h - .42), (0, q * 1.045, (h + .42) / 2), hb, .02); n.zug([(-.44, q * 1.045, h - .08), (-.44, q * 1.045, h + .03), (.44, q * 1.045, h + .03), (.44, q * 1.045, h - .08)], .018, w, 8)
    for p in (-1, 1): [n.zug([(p * .50, a, .55), (p * .50, a, .92), (p * .50, b, .92), (p * .50, b, .55)], .014, w, 8) for a, b in ((.12, .88),)]; n.box((.012, .72, .05), (p * .50, .5, .74), w, .004)
    n.box((.62, .36, .12), (0, .74, .69), weich, .055)
    if wer: decke_netz(n, c)
    else: n.box((.95, 1.35, .05), (0, -.32, .665), farbe(c, .9), .022); n.box((.95, .22, .055), (0, .30, .668), weich, .022)
    n.zug([(.40, 1.08, .4), (.40, 1.08, 1.75), (.36, 1.02, 1.92), (.10, .55, 1.98)], .022, w, 8); n.zyl((.10, .56, 1.97), (.10, .56, 1.62), .006, dk, 5); n.zug([(.02, .56, 1.50), (.10, .56, 1.62), (.18, .56, 1.50)], .012, farbe(TUERKIS, .4), 6, True)
    if tropf: n.X = X @ lage((-.72, .80, 0)); [n.zyl((0, 0, .06), (.24 * math.cos(a), .24 * math.sin(a), .04), .014, g, 6) for a in np.arange(5) * TAU / 5]; n.zyl((0, 0, .05), (0, 0, 1.95), .013, g, 8); n.zyl((-.14, 0, 1.93), (.14, 0, 1.93), .01, g, 6); n.box((.13, .04, .22), (-.12, 0, 1.78), farbe('#dcecf2', .15, 0, .6), .018); n.box((.12, .10, .18), (0, -.05, 1.25), farbe('#eef0ef', .4), .015); n.zug([(-.12, 0, 1.68), (-.08, 0, 1.4), (0, -.03, 1.2), (.25, -.1, .95)], .006, farbe('#cfe3ea', .3), 5)
    H.teil(n, 'moebel')
    if wer: person(H, wer, 'steht', None, 0, kleid, X @ lage((0, -.93, .80), (-math.pi / 2, 0, 0)))
def nachttisch(n, x, y, z, seed=1):
    r = random.Random(seed); n.box((.44, .44, .62), (x, y, z + .39), WL(), .012); [n.box((.01, .38, .24), (x - .222, y, z + .24 + i * .28), holz('#e0bd88', '#c79c62', 1, .5, .1), .004) for i in range(2)]; n.box((.48, .48, .025), (x, y, z + .712), holz('#e0bd88', '#c79c62', 1, .5, .1), .006); n.dreh([(.0, 0), (.035, 0), (.05, .14), (.035, .2), (0, .2)], (x + .1, y + .1, z + .725), farbe('#a7d3dd', .1, 0, .6), 12); r2 = np.random.default_rng(seed); P = np.array((x + .1, y + .1, z + 1.02)) + r2.normal(size=(26, 3)) * (.06, .06, .05); blattwerk(n, P, .05, laubstoff(), seed)
    [n.dreh([(0, -.03), (.035, 0), (0, .03)], tuple(p), farbe(r.choice(('#f0c63a', '#f2eee2', '#e59a62', '#b79ad8')), .7), 8) for p in P[:9]]; n.zyl((x - .1, y - .1, z + .725), (x - .1, y - .1, z + .84), .035, farbe('#e8f3f4', .1, 0, .6), 12)
def ekg():
    W, H_ = 320, 220; im = Image.new('RGB', (W, H_), '#0b1a22'); d = ImageDraw.Draw(im)
    for y0, c, a, p in ((55, '#5df08a', 34, 64), (120, '#59c8f0', 16, 80), (175, '#f0d85a', 13, 46)):
        P = []
        for x in range(12, 236): u = (x % p) / p; P.append((x, y0 - a * ((1. if .42 < u < .47 else -.35 if .47 <= u < .52 else .14 * math.exp(-((u - .72) / .07) ** 2)) if y0 == 55 else .6 * math.sin(u * TAU) * (1 - u))))
        d.line(P, fill=c, width=4)
    f = ImageFont.truetype(f'{D}/font_IT800.ttf', 40); [d.text((248, y - 24), t, font=f, fill=c) for y, t, c in ((55, '72', '#5df08a'), (120, '98', '#59c8f0'), (175, '16', '#f0d85a'))]; return im
def monitor(H, x, y, z, rz, b=.5, st=2.2, arm=True):
    """Überwachungsmonitor, Bildseite nach −y vor der Drehung"""
    n = Netz('monitor'); X = lage((x, y, z), (0, 0, rz)); n.X = X; n.box((b + .05, .05, b * .69 + .05), (0, .03, 0), farbe('#e3e6e5', .4), .015)
    if arm: n.zyl((0, .05, 0), (0, .30, 0), .02, HELLALU(), 8)
    H.teil(n, 'monitor'); h = b * .69; me = quad_uv([X @ Vector(p) for p in ((-b / 2, .003, -h / 2), (b / 2, .003, -h / 2), (b / 2, .003, h / 2), (-b / 2, .003, h / 2))], bildmat('ekg', ekg(), .2, .3, st)); H.kinder.append(link(bpy.data.objects.new('kh_bild', me)))
def vorhang(n, p, q, z0, z1, c, schiene=None):
    """Faltenvorhang zwischen den Punkten p und q (x, y); schiene = Endpunkt der Deckenschiene"""
    p, q = np.array(p, float), np.array(q, float); L_ = np.linalg.norm(q - p); d = (q - p) / L_; e = np.array((-d[1], d[0])); k = max(12, round(L_ / .022)); S = np.linspace(0, L_, k); A = [p + d * s + e * .042 * math.sin(s * TAU / .155) for s in S]; V = [(*a, z) for z in (z0, z1) for a in A]; n.add(V, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], farbe(c, .85), True); r = np.array(schiene, float) if schiene is not None else q; n.zyl((*(p - d * .02), z1 + .03), (*r, z1 + .03), .016, HELLALU(), 6)
def sessel(n, x, y, z, rz=0., c=TUERKIS): alt = n.X.copy(); n.X = alt @ lage((x, y, z), (0, 0, rz)); m = farbe(c, .8); n.box((.62, .60, .16), (0, 0, .36), m, .05); n.box((.62, .15, .50), (0, .27, .66), m, .06); [n.box((.10, .58, .22), (p * .31, 0, .50), m, .04) for p in (-1, 1)]; [n.zyl((p * .24, q * .22, 0), (p * .24, q * .22, .29), .016, HOLZ(2), 6) for p in (-1, 1) for q in (-1, 1)]; n.X = alt
def wandlicht(H, x, y, z, rz, b=1.6):
    """Leiste am Kopfende mit warmem Licht"""
    n = Netz('leiste'); n.X = lage((x, y, z), (0, 0, rz)); n.box((b, .05, 1.0), (0, .03, -.35), holz('#e0bd88', '#c79c62', 1, .5, .1), .01); n.box((b, .09, .09), (0, .0, .22), WL(), .015); n.box((b - .1, .012, .03), (0, -.045, .245), licht('#ffe6bd', 9.)); [n.box((.08, .02, .08), (q, -.002, -.05), WL(), .004) for q in (-.5, -.38, .38, .5)]; H.teil(n, 'leiste')
def zimmer(H, i, g, betten, seed, sitz=True, wand='#a9d8c8'):
    """Patientenzimmer mit ein oder zwei Betten; Kopfende an der rechten Wand"""
    xa, xb = RAUM[i]; z = ZE + g * GH; r = random.Random(seed); n = Netz('zimmer'); ys = (1.42, 3.70) if len(betten) == 2 else (1.75,)
    n.box((.012, 4.9, 2.92), (xb - .008, 2.8, z + 1.47), farbe(wand, .85))
    for y, (wer, c, kl) in zip(ys, betten): krankenbett(H, xb - 1.24, y, z, -math.pi / 2, c, wer, True, kl); nachttisch(n, xb - .30, y - .82, z, seed + int(y)); wandlicht(H, xb - .02, y, z + 1.35, math.pi / 2 * -1); monitor(H, xb - .34, y + .52, z + 1.62, -math.pi / 2 + .25, .46)
    if len(betten) == 2: vorhang(n, (xb - .15, 2.62), (xb - 1.35, 2.62), z + .25, z + 2.45, r.choice((MINT, '#f0dfae', '#bcd9e6')), (xa + .5, 2.62))
    if sitz: sessel(n, xa + .55, 3.9, z, -math.pi / 2 - .3, r.choice((TUERKIS, BLATT, '#e0a94a'))); n.zyl((xa + .5, 3.1, z + .5), (xa + .5, 3.1, z + .53), .28, HOLZ(0), 24); n.zyl((xa + .5, 3.1, z + .02), (xa + .5, 3.1, z + .5), .03, HELLALU(), 10); n.zyl((xa + .5, 3.1, z + .005), (xa + .5, 3.1, z + .025), .2, HELLALU(), 20)
    n.box((.03, 1.1, .7), (xb - .02, 4.75, z + 1.5), HOLZ(1), .008); H.teil(n, 'moebel'); H.lampe((xa + xb) / 2, 2.5, z + 2.88, 2.4, 4., 105)
def op_saal(H, g):
    """OP über zwei Achsen: Tisch nah am Fenster, Team in Grün dahinter, OP-Leuchten, Narkosegerät, Monitore, Instrumente"""
    xa, xb = RAUM[1][0], RAUM[2][1]; z = ZE + g * GH; n = Netz('op'); st = farbe('#c7cdcf', .22, .85); tuch = '#7cc3d6'; cx, cy = -2.75, .90; w = WL()
    n.box((xb - xa, 4.95, .006), ((xa + xb) / 2, 2.78, z + .004), platten('#8fc9b6', '#6fa896', .9, .9, 0, .3, .006, .05)); n.box((.5, .42, .06), (cx, cy, z + .04), st, .02); n.box((.24, .24, .7), (cx, cy, z + .42), st, .03); n.box((2.05, .56, .09), (cx, cy, z + .80), farbe('#2b3236', .6), .03)
    n.X = lage((cx, cy, z + .10), (0, 0, -math.pi / 2)); decke_netz(n, tuch, -.99, .50, .78); n.box((.30, .26, .02), (0, .05, .945), farbe('#f3f3ee', .9), .006); n.X = Matrix(); person(H, 'p2', 'steht', None, 0, 'patient', lage((cx - .93, cy, z + .88), (0, 0, -math.pi / 2)) @ lage((0, 0, 0), (-math.pi / 2, 0, 0)))
    for lx, ly, hz, k in ((cx - .40, cy - .12, 1.94, .66), (cx + .70, cy + .02, 2.50, 1.)):      # k = Größe; die vordere Leuchte hängt aus Sicht der Kamera in der Lücke zwischen zwei Köpfen, die hintere über dem Team
        n.zug([(lx + .1, cy + 1.1, z + 2.92), (lx + .1, cy + 1.1, z + 2.62), (lx, ly + .30, z + max(hz + .32, 2.62)), (lx, ly + .04, z + hz + .12), (lx, ly, z + hz + .09 * k)], .022, w, 10); n.dreh([(0, .11 * k), (.18 * k, .11 * k), (.34 * k, .03), (.35 * k, .012)], (lx, ly, z + hz), w, 40); n.dreh([(.35 * k, .012), (.352 * k, 0), (.33 * k, -.008)], (lx, ly, z + hz), licht('#fff1d6', 5.), 40); n.dreh([(0, -.004), (.33 * k, -.004)], (lx, ly, z + hz), licht('#fff6e4', 14.), 32); n.zyl((lx, ly, z + hz - .006), (lx, ly, z + hz - .11), .018, st, 10)
    for px, py, rz_, wer, l in ((cx - .44, cy + .62, .1, 'p5', 'w3'), (cx + .44, cy + .60, -.05, 'p9', 'w3'), (cx + 1.05, cy + .66, -.30, 'p1', 'arme')): person(H, wer, l, (px, py, z + .008), rz_, 'op')
    X = lage((-.05, 1.35, z), (0, 0, -.25)); n.X = X; n.box((.66, .56, 1.20), (0, 0, .70), w, .04); n.box((.56, .02, .16), (0, -.285, 1.12), farbe(TUERKIS, .4), .01); [n.box((.56, .02, .20), (0, -.285, .30 + i * .24), farbe('#d3dcdc', .4), .01) for i in range(3)]; [n.zyl((q * .16, -.36, .84), (q * .16, -.36, 1.08), .055, farbe(c, .4), 12) for q, c in ((-1, '#f0c63a'), (0, '#4b7fb0'), (1, '#e9ecea'))]; [n.zyl((p * .27, q * .22 - .03, .06), (p * .27, q * .22 + .03, .06), .06, farbe('#3b4347', .5), 12) for p in (-1, 1) for q in (-1, 1)]; n.X = Matrix()
    n.zug([(-.42, 1.30, z + .95), (-.62, .70, z + .98), (-1.10, .60, z + .99), (cx + 1.22, cy - .16, z + .95), (cx + .98, cy - .15, z + .868), (cx + .78, cy - .13, z + .875), (cx + .68, cy - .08, z + .98)], .016, farbe('#9ed0dc', .4), 8); monitor(H, -.05, 1.35, z + 1.55, -.30, .56, 2.4, False)
    n.X = lage((.95, .95, z)); n.box((.62, .46, .03), (0, 0, .88), st, .008); n.box((.58, .42, .014), (0, 0, .903), farbe('#5fb39a', .9), .003); [n.box((.018, .24, .012), (-.22 + k * .062, 0, .918), st, 0, (0, 0, (k % 3 - 1) * .1)) for k in range(8)]; n.box((.6, .44, .03), (0, 0, .35), st, .008); [n.box((.22, .16, .10), (q * .14, 0, .42), farbe(c, .6), .01) for q, c in ((-1, '#5f9fc4'), (1, '#f1f1ec'))]; [n.zyl((p * .28, q * .2, .02), (p * .28, q * .2, .88), .013, st, 6) for p in (-1, 1) for q in (-1, 1)]; n.X = Matrix(); person(H, 'p8', 'handy', (.95, 1.52, z + .008), .1, 'op')
    n.box((2.4, .45, 1.9), (xb - 1.4, 4.95, z + .97), farbe('#e4ecea', .35), .015); [n.box((.55, .01, .82), (xb - 2.3 + a * .6, 4.72, z + .53 + b * .9), farbe('#b6d9d8', .15, 0, .5), .004) for a in range(4) for b in range(2)]; H.teil(n, 'moebel'); H.lampe(-1.6, 2.4, z + 2.88, 5.2, 4., 135, (.95, .98, 1.))
def saeuglinge(H, i, g):
    """Säuglingsstation: sechs Babybettchen, Wickeltisch, Schwester mit Kind"""
    xa, xb = RAUM[i]; z = ZE + g * GH; n = Netz('babys'); gl = farbe('#d9edf2', .15, 0, .6); F_ = ['#f3b9c4', '#9fd0ea', '#f6dc83', '#a6dcb2', '#9fd0ea', '#f3b9c4']
    for k in range(6):
        x = xa + .62 + (k % 3) * .98; y = 1.02 + (k // 3) * 1.15; n.X = lage((x, y, z), (0, 0, .0)); n.box((.50, .74, .06), (0, 0, .62), WL(), .015); n.box((.46, .62, .30), (0, 0, .32), farbe((MINT, '#f0dfae', '#bcd9e6')[k % 3], .5), .015); [n.zyl((p * .2, q * .3, .06), (p * .2, q * .3, .6), .014, HELLALU(), 6) for p in (-1, 1) for q in (-1, 1)]; [n.zyl((p * .2 - .02, q * .3, .05), (p * .2 + .02, q * .3, .05), .05, farbe('#3b4347', .5), 10) for p in (-1, 1) for q in (-1, 1)]
        [n.box(s, o, gl, .003) for s, o in (((.50, .014, .15), (0, -.37, .73)), ((.50, .014, .15), (0, .37, .73)), ((.014, .74, .15), (-.25, 0, .73)), ((.014, .74, .15), (.25, 0, .73)))]; n.box((.45, .69, .08), (0, 0, .69), farbe('#f8f8f4', .9), .03); n.box((.34, .44, .13), (0, -.10, .77), farbe(F_[k], .9), .06); n.dreh([(.085 * math.cos(a), .085 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)], (0, .20, .81), farbe(('#efc9ad', '#8f5f44', '#d9a580')[k % 3], .8), 14); n.dreh([(.092 * math.cos(a), .092 * math.sin(a)) for a in np.linspace(.35, math.pi / 2, 6)], (0, .215, .815), farbe(F_[(k + 2) % 6], .9), 14)
    n.X = Matrix(); n.box((1.7, .6, .85), (xb - 1.0, 4.6, z + .44), HOLZ(0), .01); n.box((1.7, .62, .05), (xb - 1.0, 4.6, z + .9), farbe('#f3e3a4', .8), .02)
    for c, a in (('#f0c63a', 1.15), (BLATT, .98), (TUERKIS, .81), ('#e59a62', .64)): n.add([(xb - .012, 1.75 + rr * math.cos(w), z + .75 + rr * math.sin(w)) for rr in (a, a - .15) for w in np.linspace(0, math.pi, 25)], [(j, j + 1, 25 + j + 1, 25 + j) for j in range(24)], farbe(c, .8))
    H.teil(n, 'moebel'); person(H, 'p0', 'arme', (xa + 1.55, 3.15, z), .15, 'pflege'); H.lampe((xa + xb) / 2, 2.4, z + 2.88, 2.4, 4., 105)
def kinderzimmer(H, i, g):
    xa, xb = RAUM[i]; z = ZE + g * GH; n = Netz('kinder'); krankenbett(H, xb - 1.24, 1.75, z, -math.pi / 2, '#f0c63a', 'p7', True, 'patient', False); nachttisch(n, xb - .30, .90, z, 5); wandlicht(H, xb - .02, 1.75, z + 1.35, -math.pi / 2); monitor(H, xb - .34, 2.3, z + 1.62, -math.pi / 2 + .25, .46)
    for (x, y, h), c in zip(((xb - 2.15, 1.15, 1.75), (xb - 2.35, 1.32, 1.98), (xb - 2.02, 1.42, 2.12)), (TUERKIS, '#e59a62', BLATT)): n.dreh([(.17 * math.cos(a), .20 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 13)], (x, y, z + h), farbe(c, .2, 0, .7), 20); n.zyl((x, y, z + h - .2), (xb - 2.2, 1.35, z + .84), .004, farbe('#f3f3ef', .6), 4)
    n.box((1.5, 1.3, .012), (xa + .95, 3.6, z + .008), farbe('#8fcbd8', .95)); [n.box((.16, .16, .16), (xa + .6 + a, 3.4 + b, z + .095 + c_), farbe(c, .5), .012, (0, 0, a * 3)) for a, b, c_, c in ((0, 0, 0, '#f0c63a'), (.24, .1, 0, TUERKIS), (.11, .05, .165, '#e59a62'), (.55, .3, 0, BLATT))]; sessel(n, xa + .55, 4.5, z, -.3, '#e0a94a'); H.teil(n, 'moebel'); person(H, 'p3', 'w3', (xb - 2.02, 2.78, z), .35, 'pflege2'); H.lampe((xa + xb) / 2, 2.5, z + 2.88, 2.4, 4., 105)
def empfang(H):
    """Eingangshalle: geschwungener Tresen, Wartebereich, Pflanzen"""
    z = ZS + .004; n = Netz('empfang'); w = WL(); cx, cy = -5.35, 5.0
    def bogen(r0, r1, a0, a1, z0, z1, m, k=22):
        for a, b in zip(np.linspace(a0, a1, k)[:-1], np.linspace(a0, a1, k)[1:]): n.prisma([(cx + r * math.cos(w_), cy + .8 * r * math.sin(w_)) for r, w_ in ((r0, a), (r1, a), (r1, b), (r0, b))], z0, z1, m, 'z')
    a0, a1 = math.radians(195), math.radians(345); bogen(1.72, 1.80, a0, a1, z + .10, z + 1.02, HOLZ(2)); bogen(1.70, 1.785, a0, a1, z, z + .10, licht('#bff0e4', 3.)); bogen(1.45, 1.92, a0 - .02, a1 + .02, z + 1.02, z + 1.08, w); bogen(1.05, 1.62, a0, a1, z + .70, z + .74, w)
    t = textnetz('EMPFANG', .27, farbe(GRUEN, .4), .03); t.transform(lage((cx, cy - 1.80 * .8 - .035, z + .60))); H.teil(t, 'schrift'); [n.box((.44, .035, .28), (cx + q, cy - .92, z + 1.0), farbe('#1d2427', .3), .01) for q in (-.55, .55)]
    n.box((5.6, .10, 3.2), (-4.9, 6.6, z + 1.62), HOLZ(2)); n.box((1.2, .012, .8), (-7.2, 6.54, z + .9), farbe(MINT, .5))
    for k, (x, y, rz) in enumerate(((-7.0, 2.0, 0.), (-6.25, 2.0, 0.), (-7.0, 3.35, math.pi), (-6.25, 3.35, math.pi))): sessel(n, x, y, z, math.pi - rz, (TUERKIS, BLATT, '#e0a94a', TUERKIS)[k])
    n.zyl((-6.62, 2.68, z + .34), (-6.62, 2.68, z + .37), .34, HOLZ(0), 28); n.zyl((-6.62, 2.68, z), (-6.62, 2.68, z + .34), .03, HELLALU(), 8); n.box((.22, .3, .015), (-6.7, 2.7, z + .38), farbe('#dfe9ec', .4)); n.box((2.3, 2.6, .012), (-6.62, 2.68, z + .004), farbe('#9cc9bd', .95)); pflanze(n, -7.25, 1.55 + 3.0, z, 1.9, 3); pflanze(n, -4.85, 1.75, z, 1.7, 4); pflanze(n, -3.65, 1.7, z, 1.6, 8); H.teil(n, 'moebel')
    person(H, 'p6', 'steht', (cx - .5, cy - .45, z), 0, 'pflege'); person(H, 'p5', 'handy', (cx + .55, cy - .45, z), .2, 'pflege'); person(H, 'p2', 'steht2', (cx + .25, cy - 2.2, z), math.pi - .2); person(H, 'p9', 'sitzt', (-6.25, 3.30, z), 0.); person(H, 'p4', 'geht1', (-1.9, 1.9, z), .15); person(H, 'p8', 'steht', (-2.7, 3.0, z), .8, 'arzt')
    H.lampe(-5.9, 3.0, 3.8, 3.2, 3.2, 210); H.lampe(-1.4, 3.0, 3.8, 5., 3.2, 190)

# ====================================================================== Gebäudeteile
def bettenhaus(H):
    wd = WEISS(); alu = ALU(); w = WL(); r = random.Random(11); F_ = (TUERKIS, BLATT, '#8ccfc0'); rm = dict(rahmen=alu, bank=False)
    H.quader((X0 - .05, Y0 - .05, 0), (XA, Y1 + .05, ZS), beton('#aeaaa0', False), seiten={'+z': platten('#d8d2c4', '#b0a999', .8, .8, 0, .35, .008, .06)})
    # Erdgeschoss: zurückgesetzte Glashalle unter dem auskragenden Bettenhaus
    za, zb = ZS, ZE - .26; xl = X0 + .75; V = [of(-7.45, -4.72, za + .06, zb - .12, 'schaufenster', 3, 1, **rm), of(-4.5, -3.35, za + .06, zb - .12, 'schaufenster', 1, 1, **rm), of(-3.2, -.55, za, zb - .12, 'tuer', 2, 1, alu, blatt=alu, glasanteil=.93, oberlicht=.62), of(-.4, 1.65, za + .06, zb - .12, 'schaufenster', 2, 1, **rm)]
    H.geschoss(xl, XA, .9, Y1, za, zb, paneel('#d3d8d7', '#8d9596', 1.6, .8, -ZE), V, reihe(xl + .4, XA - .4, 3, 2., za + .9, zb - .3, nx=2, **rm), [of(a, b, za + .06, zb - .12, 'schaufenster', n_, 1, **rm) for a, b, n_ in ((1.35, 4.2, 3), (4.4, 6.4, 2), (7.2, 9.3, 2))], (), d=.24, innen=farbe('#efe9dc', .85)); empfang(H)
    n = Netz('stuetzen'); [n.zyl((x, y, ZS + .002), (x, y, ZE - .262), .15, w, 28) for x, y in ((X0 + .36, .40), (-4.6, .40), (1.45, .40), (X0 + .36, 5.0), (X0 + .36, 9.6))]; H.teil(n, 'stuetze')
    H.decke(X0, XA, Y0, Y1, ZE - .26, ZE, platten('#d9c6a0', '#b59f77', 1.2, .2, .5, .4, .003, .12), farbe('#efece4', .8), wd, eisen=False)
    # drei Bettengeschosse
    for g in range(3):
        z0 = ZE + g * GH; z1 = z0 + GH - .26; fz = (z0 + .42, z0 + 2.72); V = [of(a, b, *fz, nx=3, rollo={(2, 0): .15, (1, 1): .12}.get((g, i), 0), stoff='#f0eee6', **rm) for i, (a, b) in enumerate(FEN)]; L_ = [of(.75, 3.75, *fz, nx=3, **rm), of(5.55, 6.75, z0 + .06, fz[1], nx=1, **rm), of(7.45, 9.25, *fz, nx=2, **rm)]
        F = H.geschoss(X0, XA, Y0, Y1, z0, z1, wd, V, reihe(X0 + .4, XA - .4, 4, 1.7, *fz, nx=2, **rm), L_, (), d=.30, reveal=.10, innen=farbe('#f1ece0', .85))
        H.decke(X0, XA, Y0, Y1, z1, z1 + .26, platten('#d9c6a0', '#b59f77', 1.2, .2, .5, .4, .003, .12) if g < 2 else kies(), farbe('#f1efe8', .9), wd, eisen=False)
        for i, (a, b) in enumerate(FEN): kasten(H, F[0], a, b, *fz, .24, .055, HELLALU(), farbe(F_[(i + g) % 3], .35, 0, .5))
        for o in L_: kasten(H, F[2], o['u0'], o['u1'], o['z0'], o['z1'], .20, .05, HELLALU(), farbe(F_[(g + 1) % 3], .35, 0, .5))
        # Holzlamellen auf den Pfeilern, von Geschoss zu Geschoss versetzt, und ein durchgehendes Feld an der Seite
        P = ((X0 + .02, FEN[0][0] - .07), (FEN[0][1] + .07, FEN[1][0] - .07), (FEN[1][1] + .07, FEN[2][0] - .07), (FEN[2][1] + .07, XA - .02)); [latten(H, F[0], *P[i], z0 + .02, z0 + GH - .02, seed=g * 5 + i) for i in ((1, 2) if g % 2 == 0 else (0, 2, 3))]
        latten(H, F[2], 3.95, 5.42, z0 + .02, z0 + GH - .02, seed=g + 40)
        n = Netz('fuge'); [f.kiste(n, a, b, .004, .05, z0 - .05, z0 - .01, HELLALU(), .006) for f, a, b in ((F[0], X0 - .05, XA), (F[2], Y0, Y1))]; H.teil(n, 'profil')
        for q, (a, b) in ((-4.81, (Y0 + .3, 5.3)), (-1.57, (Y0 + .3, 5.3))):
            if not (g == 0 and q > -2): H.trennwand('y', a, b, q, z0, z1, farbe('#e3ecdf' if (g + (q < -2)) % 2 else '#f0e3c4', .85), (), .12)
        H.trennwand('x', X0 + .3, XA - .3, 5.36, z0, z1, farbe('#efe9dc', .85), [x_ for a, b in RAUM for x_ in (a + .75,)], .12); n = Netz('tueren'); [n.box((.98, .05, 2.08), (a + .75, 5.36, z0 + 1.05), HOLZ(2), .006) for a, b in RAUM]; [n.box((.05, .10, .03), (a + 1.1, 5.30, z0 + 1.05), HELLALU()) for a, b in RAUM]; H.teil(n, 'tuer')
        # Dienstzimmer hinten links, durch die Seitenfenster zu sehen
        schreibtisch(H, -7.1, 8.7, z0, math.pi / 2); regal(H, -5.9, 9.45, z0, 1.8, .34, 1.9, 0., seed=g + 3); person(H, ('p3', 'p1', 'p8')[g], 'steht', (-7.2, 6.2, z0), -1.2, ('arzt', 'pflege', 'arzt')[g]); H.lampe(-6.2, 7.6, z1 - .06, 3., 3., 70)
    zimmer(H, 0, 0, (('p7', TUERKIS, 'patient'), ('p1', '#e8c777', 'patient2')), 1, True, '#f2d79a'); op_saal(H, 0); zimmer(H, 0, 1, (('p6', '#8fc3dc', 'patient'), (None, MINT, None)), 2, True, '#bfe0d2'); kinderzimmer(H, 1, 1); zimmer(H, 2, 1, (('p3', BLATT, 'patient'), ('p0', TUERKIS, 'patient2')), 4, True, '#bcd9ea'); zimmer(H, 0, 2, (('p5', '#e8c777', 'patient'),), 5, True, '#bcd9ea'); zimmer(H, 1, 2, (('p8', TUERKIS, 'patient2'), ('p2', '#8fc3dc', 'patient')), 6, True, '#f2d79a'); saeuglinge(H, 2, 2)
    person(H, 'p2', 'steht', (-7.45, 1.9, ZE), 1.7, 'arzt'); person(H, 'p9', 'sitzt', (-7.45, 2.55, ZE + 2 * GH + .02), 1.9); n = Netz('besuch'); sessel(n, -7.40, 2.55, ZE + 2 * GH, 1.9, '#e0a94a'); H.teil(n, 'moebel'); person(H, 'p4', 'w2', (-.95, 1.35, ZE + GH), math.pi / 2 + .2); person(H, 'p5', 'w3', (-7.15, 1.25, ZE + GH), math.pi / 2, 'pflege'); person(H, 'p3', 'steht2', (-4.25, 1.1, ZE + 2 * GH), 1.2); person(H, 'p9', 'handy', (-3.9, 1.72, ZE + 2 * GH), 1.4, 'arzt')
    # Dachrand mit Schriftzug
    H.attika(X0, XA, Y0, Y1, ZD, 1.18, wd, .24, None, HELLALU()); H.quader((X0 + .25, Y0 + .25, ZD + .01), (XA - .25, Y1 - .25, ZD + 1.02), feinkies('#e4e1d6')); F = Flaeche('x', Y0, -1); H.buchstaben(F, 'KRANKENHAUS', (X0 + XA) / 2, ZD + .57, .87, farbe('#0c6a50', .32, 0, .5), .12, t=.03, luft=.15); n = Netz('fuge'); [f.kiste(n, a, b, .004, .05, ZD - .05, ZD - .01, HELLALU(), .006) for f, a, b in ((F, X0 - .05, XA), (Flaeche('y', X0, -1), Y0, Y1))]; H.teil(n, 'profil')
def eingang(H):
    """Vorplatzstufen, Rampe mit Geländer und weites Vordach"""
    st = beton('#cfcabd', False); n = Netz('podest'); n.box((5.9, 2.68, ZS), (-1.7, -1.39, ZS / 2), st, .012); [n.box((5.9, .32, ZS * (2 - i) / 3), (-1.7, -2.89 - i * .32, ZS * (2 - i) / 6), st, .012) for i in range(2)]; n.prisma([(-8.2, .004), (-4.65, ZS), (-4.65, .004)], -1.62, -.30, st, 'y'); n.box((5.9, .10, .01), (-1.7, -2.66, ZS + .002), farbe('#3f4a4c', .7)); n.box((2.6, 1.3, .012), (-1.85, .1, ZS + .008), farbe('#49544f', .95)); H.teil(n, 'podest')
    n = Netz('gelaender'); g = farbe(TUERKIS, .35, .2, .4); [gelaender(n, [(-8.2, y, 0), (-4.65, y, ZS)], .95, g) for y in (-1.58,)]; gelaender(n, [(-4.62, -1.58, ZS), (-4.62, -2.66, ZS)], .95, g, .55); [n.zug([(x, -2.72, ZS + .0), (x, -2.72, ZS + .92), (x, -3.45, .92), (x, -3.45, .0)], .024, g, 8) for x in (-.4,)]; H.teil(n, 'gelaender')
    # Vordach: helle Scheibe mit Holzuntersicht, Leuchten, zwei schlanke Stützenpaare
    n = Netz('vordach'); x0, x1, y0, y1, z0 = -4.75, 1.3, -2.85, -.02, 3.42; n.box((4.9, .06, .05), ((x0 + x1) / 2, y0 + .165, z0 + .385), HELLALU(), .006); fasen(n, [(x0, z0 + .04), (x1, z0 + .04), (x1, z0 + .36), (x0, z0 + .36)], y0, y1, WL(), .035, 2, 'y'); n.box((x1 - x0 - .2, y1 - y0 - .2, .03), ((x0 + x1) / 2, (y0 + y1) / 2, z0 + .02), HOLZ(0), .004); n.box((x1 - x0 - .5, y1 - y0 - .5, .02), ((x0 + x1) / 2, (y0 + y1) / 2, z0 + .372), feinkies()); n.box((x1 - x0 + .01, .012, .05), ((x0 + x1) / 2, y0 - .003, z0 + .10), licht('#d6fff2', 3.))
    [n.zyl((x, -2.5, ZS + .002), (x, -2.5, z0 + .01), .075, WL(), 20) for x in (x0 + .45, x1 - .45)]; [n.zyl((x, y, z0 + .003), (x, y, z0 - .004), .11, licht('#ffe6bd', 12.), 18) for x in np.linspace(x0 + .9, x1 - .9, 5) for y in (-1.9, -.8)]; H.teil(n, 'vordach'); H.lampe((x0 + x1) / 2, -1.3, z0 - .03, 4.8, 2., 60); t = textnetz('HAUPTEINGANG', .38, farbe('#0d5f49', .32, 0, .5), .07, sperren=1.07); t.transform(Matrix.Translation(((x0 + x1) / 2, y0 + .165, z0 + .36 + .24))); H.teil(t, 'buchstabe')
    n = Netz('kuebel')
    for x, s in ((-4.05, 3), (.55, 4)): n.box((.62, .62, .55), (x, -.55, ZS + .28), farbe('#4c5a5b', .5), .03); n.dreh([(.38 * math.cos(a), .38 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 9)], (x, -.55, ZS + 1.0), farbe('#33501f', .95), 18); P = np.random.default_rng(s).normal(size=(900, 3)); P /= np.linalg.norm(P, axis=1)[:, None]; blattwerk(n, np.array((x, -.55, ZS + 1.0)) + P * np.random.default_rng(s + 1).uniform(.36, .46, 900)[:, None], .06, laubstoff(), s)
    H.teil(n, 'kuebel')
def treppenhaus(H):
    alu = HELLALU(); w = WL(); q = [ZS] + [ZE + g * GH for g in range(4)]; zt = 15.1; ym = 1.8; F = Flaeche('x', -.7, -1); H.quader((XA + .001, -.75, 0), (XT, 4.6, ZS), beton('#aeaaa0', False), seiten={'+z': platten('#d8d2c4', '#b0a999', .8, .8, 0, .35, .008, .06)})
    zs = [ZS + .03]
    zs += [b - .08 for b in q[1:]] + [zt - .03]; [glasfront(H, F_, a, b, zs, k, w, .10, .05, 'glas_t') for F_, a, b, k in ((F, XA + .03, XT - .03, 3), (Flaeche('y', XA + .03, -1), -.68, .0, 1), (Flaeche('y', XT - .03, 1), -.68, YN, 1))]; H.quader((XA + .05, ym, ZS), (XT - .02, ym + .15, zt), farbe('#5fb5a3', .8)); H.quader((XT - .2, YN, ZE + 3.), (XT, 4.6, zt), WEISS()); H.quader((XA + .02, 0.02, ZD + 1.1), (XA + .2, 4.6, zt), WEISS())
    n = Netz('treppe'); st = farbe('#eceae2', .6); tr = farbe('#c9c4b6', .7); g = farbe('#2f4448', .35, .4); xa, xb = XA + .72, XT - .72
    for i, (a, b) in enumerate(zip(q, q[1:])):
        m = (a + b) / 2; k = 9
        for y0, y1, z0, z1, u, v in ((-.45, .52, a, m, xa, xb), (.62, 1.58, m, b, xb, xa)):
            h = (z1 - z0) / k; d = (v - u) / k
            for j in range(k): n.box((abs(d) + .03, y1 - y0, h * 1.15), (u + (j + .5) * d, (y0 + y1) / 2, z0 + (j + .5) * h), st); n.box((abs(d) + .04, y1 - y0 + .02, .025), (u + (j + .5) * d, (y0 + y1) / 2, z0 + (j + 1) * h + .012), tr)
            [gelaender(n, [(u, y, z0 + .05), (v, y, z1 + .05)], .92, g, .42, 1, .016) for y in ((y0 + .04, y1 - .04) if y0 < 0 else (y0 + .04,))]
        n.box((XT - .08 - xb, 2.1, .16), ((xb + XT - .08) / 2, .60, m - .08), st); gelaender(n, [(XT - .14, -.45, m), (XT - .14, 1.5, m)], .92, g, .5, 1, .016); gelaender(n, [(xb, -.45, m), (XT - .14, -.45, m)], .92, g, .5, 1, .016)
        n.box((xa - XA - .08, 2.1, .16), ((xa + XA + .08) / 2, .60, b - .08), st); gelaender(n, [(XA + .14, -.45, b), (xa, -.45, b)], .92, g, .5, 1, .016)
        H.lampe((XA + XT) / 2, .5, b - .20, 2.2, 1.8, 72); t = textnetz('E123'[i], .95, farbe('#f7f8f5', .6), .02); t.transform(lage((XT - .55, ym - .02, a + (.55 if i else .62) + .95))); H.teil(t, 'schrift')
    n.box((XT - XA - .2, 2.1, .16), ((XA + XT) / 2, .75, ZD - .08), st); H.teil(n, 'treppe'); H.lampe((XA + XT) / 2, .5, zt - .1, 2.2, 1.8, 70); person(H, 'p8', 'g1', (XA + .42, .2, q[2]), 1.2); person(H, 'p5', 'steht2', (XT - .95, -.05, q[4] + .002), .1, 'pflege'); person(H, 'p3', 'g3', (XT - .42, .5, (q[1] + q[2]) / 2 + .002), -.4)
    # Turmkopf in Grün mit weißem Kreuz, Ausgang zum Landeplatz
    gp = GRUENP(); n = Netz('kopf'); H.quader((XA, -.75, zt), (XT + .02, 4.6, ZT), gp); H.quader((XA - .04, -.79, ZT), (XT + .06, 4.64, ZT + .10), alu); H.quader((XA - .03, -.78, zt - .10), (XT + .05, 4.62, zt), alu); Fv, Fl = Flaeche('x', -.75, -1), Flaeche('y', XA, -1); ws = farbe('#fbfcfa', .35, 0, .4); kreuz(H, Fv, (XA + XT) / 2 + .01, (zt + ZT) / 2, 2.05, ws); kreuz(H, Fl, .75, (zt + ZT) / 2 + .15, 1.75, ws)
    n = Netz('ausgang'); Fl.kiste(n, 2.55, 4.05, .0, .06, ZP + .02, ZP + 2.15, w, .01); Fl.kiste(n, 2.65, 3.95, .06, .075, ZP + .06, ZP + 2.05, farbe('#8fb9bd', .08, 0, 1.), .004); Fl.kiste(n, 3.28, 3.32, .075, .09, ZP + .06, ZP + 2.05, w); Fl.kiste(n, 2.4, 4.2, .0, .75, ZP + 2.25, ZP + 2.33, w, .01); H.teil(n, 'ausgang')
    n = Netz('dachgeraete'); dk = farbe('#7d8688', .45, .4); z = ZT + .1; n.zyl((XA + .5, 3.9, z), (XA + .5, 3.9, z + 2.0), .025, dk, 8); [n.zyl((XA + .5 - s, 3.9, z + h), (XA + .5 + s, 3.9, z + h), .010, dk, 6) for s, h in ((.35, 1.9), (.28, 1.72), (.22, 1.54))]; n.dreh([(0, 0), (.24, .04), (.38, .14)], (XT - .7, 3.4, z + .55), w, 24, (-.5, -.8, .5)); n.zyl((XT - .7, 3.4, z), (XT - .7, 3.4, z + .55), .03, dk, 8); H.teil(n, 'dach'); klimageraet(H, XT - 1.1, 1.4, ZT + .1, 1.3, 1., .7)
    n = Netz('licht'); n.dreh([(0, .0), (.07, 0), (.07, .12), (0, .16)], (XT - .2, -.5, z), licht('#ff6a3c', 3.), 14); H.teil(n, 'licht')
    H.quader((XA + .01, 4.62, 0), (XT - .01, Y1 - .3, ZE + GH), WEISS()); H.quader((XA + .01, 4.62, ZE + GH), (XT - .01, Y1 - .3, ZE + GH + .06), feinkies())
def notaufnahme(H):
    alu = ALU(); w = WL(); rm = dict(rahmen=alu, bank=False); gp = paneel(GRUEN, '#0b4d3a', 1.35, .8, -ZE, .35); H.quader((XT + .001, YN - .05, 0), (X1 + .05, 9.55, ZS), beton('#aeaaa0', False), seiten={'+z': platten('#d8e2dd', '#aebdb6', .8, .8, 0, .35, .008, .05)}); zb = ZE - .26
    H.geschoss(XT, X1, YN, 9.5, ZS, zb, gp, [of(5.25, 5.95, ZS + .06, 3.15, 'schaufenster', 1, 1, **rm), of(6.1, 8.45, ZS, 3.15, 'tuer', 2, 1, alu, blatt=alu, glasanteil=.93, oberlicht=.45)], (), (), reihe(1., 9., 3, 1.6, ZS + .9, 3.1, nx=2, **rm), d=.26, innen=farbe('#eef2ec', .8)); H.decke(XT, X1, YN, 9.5, zb, ZE, None, None, WEISS(), eisen=False)
    z0 = ZE; z1 = z0 + GH - .26; fz = (z0 + .45, z0 + 2.55); F = H.geschoss(XT, X1, YN, 9.5, z0, z1, WEISS(), [of(5.45, 8.5, *fz, nx=4, **rm)], (), (), reihe(1., 9., 3, 1.6, *fz, nx=2, **rm), d=.26, reveal=.10, innen=farbe('#e3ecdf', .85)); H.decke(XT, X1, YN, 9.5, z1, z1 + .26, holz('#b98a57', '#8b6136', 0, .7), None, WEISS(), eisen=False)
    kasten(H, F[0], 5.45, 8.5, *fz, .26, .06, w); latten(H, F[0], XT + .02, X1, z0 + .02, z1 + .24, [(5.38, 8.57, fz[0] - .07, fz[1] + .07)], seed=77); latten(H, F[3], YN, 9.5, z0 + .02, z1 + .24, [(o['u0'] - .05, o['u1'] + .05, fz[0] - .05, fz[1] + .05) for o in reihe(1., 9., 3, 1.6, *fz)], seed=78)
    # Behandlungsraum im Obergeschoss, Schleuse im Erdgeschoss
    n = Netz('behandlung'); n.box((1.9, .68, .1), (6.75, 1.95, z0 + .66), farbe(TUERKIS, .7), .04); n.box((.55, .66, .12), (7.55, 1.95, z0 + .80), farbe(TUERKIS, .7), .04, (0, -.4, 0)); n.box((1.2, .45, .5), (6.75, 1.95, z0 + .33), w, .03); n.box((.6, .5, 1.45), (8.2, 2.6, z0 + .74), farbe('#dfe7e8', .4), .04); n.dreh([(0, .1), (.2, .1), (.3, .0)], (6.6, 2.1, z0 + 2.1), w, 24); n.dreh([(0, .0), (.28, .0)], (6.6, 2.1, z0 + 2.098), licht('#fff6e4', 12.), 24); n.zug([(6.6, 2.6, z0 + 2.9), (6.6, 2.6, z0 + 2.4), (6.6, 2.1, z0 + 2.2)], .025, w, 8); vorhang(n, (8.6, 1.2), (7.9, 1.2), z0 + .3, z0 + 2.4, '#f0dfae', (7.0, 1.2)); H.teil(n, 'moebel'); regal(H, 5.75, 4.4, z0, 1.1, .34, 1.7, 0., seed=31)
    monitor(H, 8.05, 2.2, z0 + 1.75, -.5, .5, 2.4, False); person(H, 'p9', 'w3', (6.35, 2.75, z0), 0, 'arzt'); person(H, 'p0', 'sitzt', (7.0, 1.85, z0 + .27), .1, 'patient2'); person(H, 'p7', 'steht', (5.6, 1.6, z0), 1.2, 'pflege'); H.lampe(7., 2.6, z1 - .06, 3.2, 3.6, 120); H.lampe(7., 2.6, 3.75, 3.2, 3.6, 150)
    n = Netz('schleuse'); n.box((2.2, .55, 1.05), (7.4, 5.0, ZS + .53), HOLZ(2), .01); n.box((2.3, .65, .05), (7.4, 5.0, ZS + 1.08), w, .01); n.box((.03, 2.6, .10), (8.72, 3., ZS + .95), farbe(TUERKIS, .5)); H.teil(n, 'moebel'); person(H, 'p6', 'steht', (7.2, 3.2, ZS), .1, 'pflege')
    # Vordach mit Leuchtschild, Podest und Rampe
    n = Netz('dach'); a, b, y0 = XT + .06, X1 + .25, -2.45; n.box((b - a, YN - y0 - .01, .16), ((a + b) / 2, (YN + y0) / 2, 3.62), w, .02); n.box((b - a - .3, YN - y0 - .4, .015), ((a + b) / 2, (YN + y0) / 2, 3.712), feinkies()); [n.zyl((x, y0 + .35, ZS if x < 6 else ZS), (x, y0 + .35, 3.56), .08, w, 20) for x in (a + .22, b - .22)]; [n.box((1.1, .12, .02), (x, y, 3.53), licht('#eafff8', 9.)) for x in (6.1, 8.) for y in (-1.6, -.5)]; n.box((.12, YN - y0, .74), (a + .06, (YN + y0) / 2 - .15, 3.72), farbe(GRUEN, .35, 0, .4), .012); n.box((.12, YN - y0, .74), (b - .06, (YN + y0) / 2, 3.72), farbe(GRUEN, .35, 0, .4), .012); H.teil(n, 'vordach'); H.lampe((a + b) / 2, -1.1, 3.5, 3.6, 2., 60)
    H.schild(Flaeche('x', y0, -1), (a + b) / 2, 3.72, b - a, .80, im=beschriftet('NOTAUFNAHME', b - a, .80, GRUEN, '#ffffff', .56, links='kreuz'), t=.12, glut=.35, rahmen=w)
    n = Netz('rampe'); st = beton('#cfcabd', False); n.box((b - a, YN - .06 + 1.5, ZS), ((a + b) / 2, (YN - .06 - 1.5) / 2, ZS / 2), st, .012); n.prisma([(-3.5, .004), (-1.5, ZS), (-1.5, .004)], 5.7, 8.8, asphalt('#6a6d6f'), 'x'); [n.prisma([(-3.42, .012 + .004), (-1.5, ZS + .006), (-1.5, ZS), (-3.42, .01)], x, x + .1, farbe(GELB, .6), 'x') for x in (5.8, 8.6)]; n.box((3.0, 1.2, .012), (7.25, -.6, ZS + .005), farbe('#49544f', .95)); gelaender(n, [(5.62, -3.5, 0), (5.62, -1.5, ZS)], .95, farbe(TUERKIS, .35, .2, .4), .7); gelaender(n, [(8.88, -3.5, 0), (8.88, -1.5, ZS)], .95, farbe(TUERKIS, .35, .2, .4), .7); gelaender(n, [(a + .08, -1.42, ZS), (5.62, -1.42, ZS)], .95, farbe(TUERKIS, .35, .2, .4), .5); H.teil(n, 'rampe')
    # Dachterrasse: Glasbrüstung, Hochbeete, Bank, Sonnenschirm; Technik dahinter
    z = z1 + .26; H.attika(XT, X1, YN, 9.5, z, .28, WEISS(), .22, None, HELLALU()); n = Netz('bruestung'); g = Netz('glas')
    for F_, u0, u1 in ((Flaeche('x', YN + .11, -1), XT + .1, X1 - .1), (Flaeche('y', X1 - .11, 1), YN + .1, 5.6)): F_.kiste(n, u0, u1, -.02, .02, z + 1.14, z + 1.19, HELLALU(), .008); [F_.kiste(n, u - .02, u + .02, -.02, .02, z + .30, z + 1.14, HELLALU(), .006) for u in np.linspace(u0, u1, max(2, round((u1 - u0) / 1.2)) + 1)]; F_.kiste(g, u0 + .03, u1 - .03, -.006, .006, z + .36, z + 1.12, glas())
    n.box((X1 - XT - .5, .08, 1.7), ((XT + X1) / 2, 5.65, z + .85), HOLZ(0), .01); [n.box((X1 - XT - .5, .03, .10), ((XT + X1) / 2, 5.59, z + .16 + i * .17), HOLZ(0), .005) for i in range(9)]; H.teil(n, 'bruestung'); o = H.teil(g, 'glas'); o.visible_shadow = False
    [klimageraet(H, x, 7.6, z, 1.6, 1.3, 1.1) for x in (6., 8.)]; n = Netz('schirm'); n.zyl((7.7, 2.7, z), (7.7, 2.7, z + 2.35), .025, HOLZ(2), 8); K = 8
    for i in range(K): a_, b_ = i * TAU / K, (i + 1) * TAU / K; n.add([(7.7, 2.7, z + 2.4), (7.7 + 1.25 * math.cos(a_), 2.7 + 1.25 * math.sin(a_), z + 1.98), (7.7 + 1.25 * math.cos(b_), 2.7 + 1.25 * math.sin(b_), z + 1.98)], [(0, 1, 2)], farbe('#f4f3ec' if i % 2 else TUERKIS, .85))
    n.zyl((7.7, 2.7, z + .7), (7.7, 2.7, z + .73), .42, HOLZ(0), 28); n.dreh([(0, 0), (.25, 0), (.25, .06), (0, .08)], (7.7, 2.7, z), DUNKEL(), 20); H.teil(n, 'schirm'); stuhl(H, 7.0, 2.65, z, math.pi / 2, '#6fb35c'); stuhl(H, 8.35, 2.8, z, -math.pi / 2, '#6fb35c'); person(H, 'p7', 'sitzt', (7.02, 2.65, z + .02), math.pi / 2, 'patient'); beet(XT + .35, X1 - .4, YN + .32, YN + .72, z, 12, .34, rand=(HOLZ(0), .34), H=H); beet(X1 - .85, X1 - .4, 3.6, 5.4, z, 13, .40, ('#f4efe2', '#8e78c0', '#f0c63a'), (HOLZ(1), .34), H=H)
def landeplatz(H):
    """Stahldeck auf Stützen mit H, Randleuchten, Fangnetz und Windsack; gelber Rettungshubschrauber"""
    x0, x1, y0, y1, c = X0 - .15, XA - .22, .35, Y1 + .1, 1.9; P = [(x0 + c, y0), (x1 - .5, y0), (x1, y0 + .5), (x1, y1 - .6), (x1 - .6, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]; n = Netz('deck'); de = platten('#53666a', '#465659', 2.4, 1.2, 0, .55, .012, .06); w = farbe('#f6f7f3', .55); st = HELLALU(); ze = ZP - .30
    n.prisma(P, ze, ZP - .004, farbe('#dfe3e2', .4, .2), 'z'); H.teil(n, 'deck'); n = Netz('belag'); n.prisma([((a - (x0 + x1) / 2) * .985 + (x0 + x1) / 2, (b - (y0 + y1) / 2) * .985 + (y0 + y1) / 2) for a, b in P], ZP - .004, ZP, de, 'z'); H.teil(n, 'deck'); n = Netz('markierung')
    def linie(P_, b, z, m, zu=True):
        P_ = [np.array(p) for p in P_]; mi = np.mean(P_, 0); k = len(P_)
        for i in range(k): p, q = P_[i], P_[(i + 1) % k]; n.flach([(*p, z), (*q, z), (*(q + (mi - q) * b / np.linalg.norm(mi - q)), z), (*(p + (mi - p) * b / np.linalg.norm(mi - p)), z)], m)
    linie([((a - (x0 + x1) / 2) * .95 + (x0 + x1) / 2, (b - (y0 + y1) / 2) * .95 + (y0 + y1) / 2) for a, b in P], .20, ZP + .004, w); hx, hy, hr = -5.75, 3.35, 2.35; m_ = 72
    n.add([(hx + r * math.cos(a), hy + r * math.sin(a), ZP + .005) for r in (hr, hr - .24) for a in np.arange(m_) * TAU / m_], [(i, (i + 1) % m_, m_ + (i + 1) % m_, m_ + i) for i in range(m_)], farbe(GELB, .55)); n.X = lage((hx, hy, ZP + .006), (0, 0, -.30)); [n.box((.42, 2.7, .006), (q * .78, 0, 0), w) for q in (-1, 1)]; n.box((1.2, .42, .006), (0, 0, 0), w); n.X = Matrix(); H.teil(n, 'markierung')
    # Tragwerk, Randleuchten, Netz
    n = Netz('tragwerk'); [n.zyl((x, y, ZD + 1.02), (x, y, ze), .11, st, 14) for x in (-7.2, -4.2, -1.2, 1.1) for y in (1.2, 5., 8.8)]; mi = np.array(((x0 + x1) / 2, (y0 + y1) / 2)); K = len(P)
    for i in range(K):
        p, q = np.array(P[i]), np.array(P[(i + 1) % K]); L_ = np.linalg.norm(q - p); d = (q - p) / L_; au = np.array((d[1], -d[0])); k = max(1, round(L_ / 1.15))
        for j in range(k + 1):
            s = p + d * L_ * j / k; n.dreh([(.0, 0), (.06, 0), (.06, .05), (.045, .10), (0, .12)], (*(s - au * .12), ZP), licht('#9dffce', 7.), 12)
            if i not in (1, 2): n.zyl((*s, ze + .12), (*(s + au * .85), ZP - .02), .018, st, 6)
        if i not in (1, 2): n.zyl((*(p + au * .85), ZP - .02), (*(q + au * .85), ZP - .02), .02, st, 6); [n.zyl((*(p + au * .85 * f), ze + .12 + (ZP - .14 - ze) * f), (*(q + au * .85 * f), ze + .12 + (ZP - .14 - ze) * f), .007, st, 4) for f in (.2, .4, .6, .8)]; [n.zyl((*(p + d * u), ze + .12), (*(p + d * u + au * .85), ZP - .02), .007, st, 4) for u in np.arange(.2, L_, .2)]
    n.box((.9, 1.2, .10), (XA - .10, 3.3, ZP - .055), st, .01); sx, sy = x0 + 1.1, y1 - .9; n.zyl((sx, sy, ZP), (sx, sy, ZP + 2.6), .035, w, 10); n.ring(.17, (sx + .22, sy, ZP + 2.5), st, .012, 20, 6, (1, 0, 0)); H.teil(n, 'tragwerk'); n = Netz('windsack')
    for i in range(5): r0, r1 = .17 - i * .018, .17 - (i + 1) * .018; n.zyl((sx + .22 + i * .30, sy + i * .03, ZP + 2.5 - i * i * .022), (sx + .22 + (i + 1) * .30, sy + (i + 1) * .03, ZP + 2.5 - (i + 1) ** 2 * .022), r0, farbe('#ef7d2a' if i % 2 == 0 else '#f6f4ee', .8), 16, r1, False)
    H.teil(n, 'windsack')
    for me, X in hubschrauber(): me.transform(lage((-1.55, 6.15, ZP + .005), (0, 0, math.radians(-66)), .77) @ X); o = H.teil(me, 'hubschrauber'); o['uv'] = 1
    person(H, 'p4', 'steht', (-6.7, 6.9, ZP), 1.12, 'sani'); person(H, 'p9', 'steht', (-1.9, 1.5, ZP), -2.5, 'sani')      # beide außerhalb des Rotorkreises (Halbmesser 3,9 m um −1,5 / 6,1)

# ====================================================================== Fahrzeuge und Gerät
def hubschrauber():
    """zweimotoriger Rettungshubschrauber, Nase nach −y, Kufen auf z = 0, Maße des Originals in m (Rumpf 10 m, Rotor 10,2 m); Rückgabe [(Netz, Lage)]"""
    from scipy.interpolate import PchipInterpolator as Pc
    ge = farbe(GELB, .28, 0, 1.); w = farbe('#f7f7f3', .3, 0, 1.); gl = farbe('#10181c', .06, 0, 1.); dk = farbe('#2b3236', .5, .3); gr = farbe(GRUEN, .3, 0, 1.); st = farbe('#8d979b', .3, .7); K, N = 96, 64
    T = np.array([(-2.98, .10, .08, 1.02), (-2.90, .52, .42, 1.06), (-2.62, 1.02, .86, 1.18), (-2.15, 1.38, 1.34, 1.36), (-1.5, 1.56, 1.76, 1.52), (-.6, 1.60, 1.90, 1.57), (.5, 1.60, 1.90, 1.57), (1.25, 1.48, 1.74, 1.64), (1.9, 1.10, 1.26, 1.86), (2.5, .68, .80, 2.05), (3.3, .48, .54, 2.12), (4.6, .38, .42, 2.18), (5.9, .30, .34, 2.24)]); Y = np.concatenate([np.linspace(-2.98, -2.6, 12)[:-1], np.linspace(-2.6, 5.9, K - 11)]); W, Hh, Zc = (Pc(T[:, 0], T[:, k])(Y) for k in (1, 2, 3)); n = Netz('heli'); V = []
    for k in range(K):
        e = 2.0 + 1.0 * ss(-2.9, -1.2, Y[k]) - 1.0 * ss(1.4, 3., Y[k])
        for i in range(N): a = TAU * i / N; c, s = math.cos(a), math.sin(a); V.append((math.copysign(abs(c) ** (2 / e), c) * W[k] / 2, Y[k], Zc[k] + math.copysign(abs(s) ** (2 / e), s) * Hh[k] / 2))
    M_ = [ge, gl, w, gr, dk]; F, I = [], []
    for k in range(K - 1):
        for i in range(N):
            j = (i + 1) % N; F.append((k * N + i, k * N + j, (k + 1) * N + j, (k + 1) * N + i)); y = (Y[k] + Y[k + 1]) / 2; g = (i + .5) / N * 360; q = g if g <= 90 else 180 - g if g <= 270 else g - 360; m = 0       # q: Winkel über der Mitte, links wie rechts
            if -2.80 < y < -1.42 and q > 13 + 10 * max(0, y + 2.0) and abs(g - 90) > 3.2: m = 1
            elif (-1.22 < y < -.34 or .72 < y < 1.22) and 12 < q < 45 or -.10 < y < .60 and 12 < q < 45: m = 1
            elif q < -58 and y < 1.6: m = 4
            elif -20 < q < -6 and y > -2.3: m = 2
            elif -26 < q <= -20 and y > -2.2: m = 3
            I.append(m)
    for m in M_: n.M.append(m)
    n.V.append(np.array(V)); n.F += F; n.I += I; n.S += [True] * len(F); n.n += len(V); n.add([V[(K - 1) * N + i] for i in range(N)], [tuple(range(N))], ge)
    # Triebwerksverkleidung, Mast, Rotor
    Q = [(-1.25, .30, .10, 2.44), (-.95, .72, .42, 2.50), (-.2, .98, .72, 2.56), (.9, 1.02, .76, 2.56), (1.8, .84, .60, 2.50), (2.5, .36, .30, 2.40)]; R_ = [sring(y, b, h, z, 0., 2.6, 28) for y, b, h, z in Q]; n.add([p for r in R_ for p in r], [(k * 28 + i, k * 28 + (i + 1) % 28, (k + 1) * 28 + (i + 1) % 28, (k + 1) * 28 + i) for k in range(len(Q) - 1) for i in range(28)], ge, True); [n.zyl((q * .24, 1.95, 2.58), (q * .36, 2.55, 2.70), .13, dk, 16) for q in (-1, 1)]; [n.box((.02, .5, .22), (q * .495, .35, 2.60), dk, .008) for q in (-1, 1)]
    n.zyl((0, .1, 2.85), (0, .1, 3.32), .085, st, 14); n.dreh([(0, .12), (.10, .12), (.24, .05), (.24, -.05), (.10, -.10), (0, -.10)], (0, .1, 3.32), dk, 20)
    for a in np.arange(4) * TAU / 4 + math.radians(20 + 66): n.X = lage((0, .1, 3.32), (0, 0, a)); n.box((.75, .10, .07), (.48, 0, 0), st, .02); [n.box((l, .30, .035), (x, 0, z), m, .012, (0, .022, 0)) for l, x, z, m in ((3.75, 2.70, -.025), (.55, 4.82, -.072), (.10, 5.12, -.08))[:0]]; P = [(.82, 0.), (2.2, -.01), (3.6, -.05), (4.55, -.10), (4.78, -.115), (5.1, -.135)]; [n.add([(x0, -.14, z0 + .02), (x1, -.14, z1 + .02), (x1, .16, z1), (x0, .16, z0), (x0, -.14, z0 - .015), (x1, -.14, z1 - .015), (x1, .16, z1 - .01), (x0, .16, z0 - .01)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], ge if i == 3 else dk) for i, ((x0, z0), (x1, z1)) in enumerate(zip(P, P[1:]))]
    n.X = Matrix()
    # Heck: ummantelter Rotor, Flossen, Höhenleitwerk
    n.ring(.60, (0, 6.35, 2.36), ge, .15, 40, 14, (1, 0, 0)); n.zyl((-.03, 6.35, 2.36), (.03, 6.35, 2.36), .58, dk, 36); [n.box((.05, .10, .50), (.05, 6.35 + .30 * math.sin(a), 2.36 + .30 * math.cos(a)), st, .01, (-a, 0, 0)) for a in np.arange(9) * TAU / 9]; n.zyl((-.10, 6.35, 2.36), (.10, 6.35, 2.36), .13, st, 16); fasen(n, [(5.95, 2.90), (6.50, 3.78), (6.98, 3.78), (6.86, 2.85)], -.07, .07, ge, .03, 2); fasen(n, [(6.52, 3.44), (6.56, 3.785), (6.99, 3.785), (6.95, 3.44)], -.075, .075, gr, .03, 2); fasen(n, [(6.1, 1.86), (6.35, 1.42), (6.62, 1.42), (6.72, 1.90)], -.06, .06, ge, .025, 2)
    n.box((2.5, .44, .05), (0, 4.75, 2.26), ge, .02); [n.box((.05, .62, .55), (q * 1.26, 4.80, 2.32), w, .02) for q in (-1, 1)]
    # Kufen, Türen, Scheinwerfer, Antennen
    for q in (-1, 1):
        n.zug([(q * .98, -2.12, .30), (q * .98, -1.95, .12), (q * .98, -1.75, .055), (q * .98, 1.55, .055)], .05, dk, 10); [n.zug([(q * .98, y, .06), (q * .90, y, .34), (q * .62, y, .60), (q * .30, y, .68)], .04, dk, 8) for y in (-1.15, .75)]; n.box((.012, .012, 1.30), (q * .802, -1.30, 1.45), dk); n.box((.012, .012, 1.30), (q * .806, -.22, 1.45), dk); n.box((.03, .16, .035), (q * .812, -.42, 1.40), st, .008); n.box((.10, .40, .02), (q * .98, -.75, .12), st)
    n.dreh([(0, 0), (.10, 0), (.12, .08)], (0, -2.35, .72), licht('#fff3dc', 6.), 16, (0, -.8, -.6)); n.zyl((0, 2.9, 2.38), (0, 3.0, 2.75), .012, dk, 6); n.dreh([(0, .0), (.06, 0), (.05, .10), (0, .12)], (0, 6.75, 3.78), licht('#ff5a3c', 3.), 10); X = Matrix(); out = [(n.netz(), X)]
    for q in (-1, 1): t = textnetz('LUFTRETTUNG', .215, farbe('#143f34', .4), .012); out.append((t, lage((q * .262, 3.75, 2.215), (0, 0, q * (math.pi / 2 - .030)))))
    for q in (-1, 1): t = textnetz('112', .34, farbe('#143f34', .4), .012); out.append((t, lage((q * .800, 1.02 - .62, 1.03), (0, 0, q * math.pi / 2)) @ lage((0, 0, .0), (.10, 0, 0))))
    return out
def rtw_bild(b=4.25, h=2.24, px=260):
    """Seitenwand des Rettungswagens: weiß, breites gelbes Band mit Schachbrett, Schrift, Kreuz auf Grün"""
    W, H_ = round(b * px), round(h * px); im = Image.new('RGB', (W, H_), '#f7f7f4'); d = ImageDraw.Draw(im); m = lambda v: round(v * px); y0, y1 = m(.98), m(1.72); d.rectangle((0, y0, W, y1), fill=GELB); k = (y1 - y0) // 2; n = m(.30)
    for i in range(W // n + 2): d.rectangle((i * n, y1, (i + 1) * n, y1 + n // 2), fill='#1c8a68' if i % 2 == 0 else '#f7f7f4'); d.rectangle((i * n, y1 + n // 2, (i + 1) * n, y1 + n), fill='#1c8a68' if i % 2 else '#f7f7f4')
    d.rectangle((0, y0 - m(.05), W, y0), fill='#1c8a68'); s = 20
    while d.textlength('RETTUNGSDIENST', font=ImageFont.truetype(f'{D}/font_IT800.ttf', s)) < W * .90: s += 2
    f = ImageFont.truetype(f'{D}/font_IT800.ttf', s); d.text((W / 2, (y0 + y1) / 2), 'RETTUNGSDIENST', font=f, fill='#173a5e', anchor='mm'); q = m(.62); x, y = m(1.42), m(.17); d.rounded_rectangle((x, y, x + q, y + q), m(.05), fill=GRUEN); [d.rectangle((x + q / 2 - a, y + q / 2 - c, x + q / 2 + a, y + q / 2 + c), fill='#ffffff') for a, c in ((q * .38, q * .12), (q * .12, q * .38))]
    f = ImageFont.truetype(f'{D}/font_IT800.ttf', m(.62)); d.text((m(3.45), m(.49)), '112', font=f, fill='#173a5e', anchor='mm'); [d.line((m(u), 0, m(u), H_), fill='#b9bfbf', width=3) for u in (.10, 1.28)]; return im
def rtw(loc, rz):
    """Rettungswagen mit Kofferaufbau, Nase nach −y, 6,4 m lang"""
    n = Netz('rtw'); w = farbe('#f7f7f4', .28, 0, 1.); ge = farbe(GELB, .3, 0, 1.); gl = farbe('#10181c', .06, 0, 1.); dk = farbe('#17191b', .6); st = farbe('#aeb6b9', .3, .7); blau = licht('#1a4dff', 2.6); gr = farbe('#6b7376', .5)
    fasen(n, [(-3.05, .40), (-3.17, .62), (-3.11, 1.03), (-2.52, 1.29), (-1.86, 2.22), (-1.55, 2.36), (-1.08, 2.36), (-1.08, .40)], -.98, .98, w, .07); fasen(n, [(-1.12, .42), (-1.12, 2.82), (3.24, 2.82), (3.24, .42)], -1.06, 1.06, w, .07); fasen(n, [(-1.86, 2.24), (-1.30, 2.92), (-1.0, 2.92), (-1.0, 2.24)], -.93, .93, w, .08); n.box((1.98, .26, .28), (0, -3.10, .52), gr, .05); n.box((2.06, 4.2, .22), (0, 1.05, .42), gr, .03)
    a, b = np.array((0, -2.52, 1.29)), np.array((0, -1.86, 2.22)); d = b - a; no = np.array((0, -d[2], d[1])) / np.linalg.norm(d) * .010; p, q = a + d * .10 + no, a + d * .93 + no; n.flach([(-.86, *p[1:]), (.86, *p[1:]), (.78, *q[1:]), (-.78, *q[1:])], gl); n.box((1.70, .04, .16), (0, -2.98, 1.12), ge, .01, (-.41, 0, 0)); n.box((1.9, .5, .012), (0, -2.80, 1.178), ge, .004, (.415, 0, 0))
    for s in (-1, 1):
        n.prisma([(-2.30, 1.36), (-1.80, 2.07), (-1.22, 2.08), (-1.22, 1.36)], s * .984, s * .990, gl, 'x'); n.box((.012, 1.86, .34), (s * .984, -2.08, 1.10), ge); n.box((.03, .16, .03), (s * .995, -1.38, 1.24), dk, .008); n.box((.20, .14, .30), (s * 1.16, -2.12, 1.52), dk, .04); n.zyl((s * .96, -2.12, 1.45), (s * 1.10, -2.12, 1.50), .02, dk, 8); n.box((.34, .10, .20), (s * .74, -3.12, .88), licht('#fff3dc', 2.4), .04, (0, 0, -s * .2)); n.box((.10, .05, .06), (s * .30, -3.19, .83), blau, .015)
        for y in (-2.36, 2.02):
            x = .99 if y < 0 else 1.075; n.prisma([(y + .46 * math.cos(t), .36 + .46 * math.sin(t)) for t in np.linspace(-.12, math.pi + .12, 22)], s * (x - .30), s * (x + .004), dk, 'x'); n.zyl((s * (x - .25), y, .36), (s * (x + .012), y, .36), .36, farbe('#1b1c1e', .85), 32); n.zyl((s * (x - .1), y, .36), (s * (x + .020), y, .36), .215, st, 24); n.zyl((s * x, y, .36), (s * (x + .03), y, .36), .07, dk, 12)
        n.box((.012, .72, .46), (s * 1.070, -.42, 2.12), gl, .004); n.box((.012, .66, .46), (s * 1.070, 1.42, 2.12), farbe('#c9d6d8', .3, 0, .6), .004); n.box((.03, .16, .04), (s * 1.075, .12, .72), dk, .01); n.box((.10, .28, .12), (s * .92, 3.10, 2.88), blau, .03); [n.box((.03, .10, .05), (s * 1.07, y, 2.68), blau, .01) for y in (-.6, 1., 2.6)]; n.box((.05, .06, .5), (s * .95, 3.25, 1.1), licht('#ff3a22', 1.2), .015)
    n.box((1.55, .26, .13), (0, -1.18, 2.98), blau, .04); n.box((1.65, .30, .03), (0, -1.18, 2.92), dk, .01); n.box((.9, .05, .20), (0, -3.16, .86), dk, .02); n.box((.52, .02, .11), (0, -3.245, .52), farbe('#f2f3f1', .4), .004); n.box((.8, 1.0, .10), (0, 1.3, 2.86), farbe('#e4e6e4', .4), .04); n.box((.02, .012, 2.1), (0, 3.245, 1.6), dk); [n.box((.7, .012, .5), (s * .5, 3.247, 2.05), gl, .004) for s in (-1, 1)]; fest(n, loc, rz).visible_glossy = False
    for s in (-1, 1): fest(Flaeche('y', s * 1.06, s).feld(-1.03, 3.16, .54, 2.76, .006, bildmat('rtw_seite', rtw_bild(), .28, 1.)), loc, rz)
def rollstuhl(loc, rz, wer='p7', kleid='patient', schieber_=('p0', 'pflege')):
    n = Netz('rollstuhl'); g = farbe('#b9c1c4', .25, .8); s = farbe('#22282b', .7); c = farbe('#2f6f8f', .8)
    for q in (-1, 1): n.ring(.29, (q * .31, .10, .305), s, .018, 32, 6, (1, 0, 0)); n.ring(.25, (q * .345, .10, .305), g, .008, 32, 5, (1, 0, 0)); [n.zyl((q * .31, .10, .305), (q * .31, .10 + .28 * math.cos(a), .305 + .28 * math.sin(a)), .004, g, 4) for a in np.arange(12) * TAU / 12]; n.ring(.075, (q * .24, -.42, .09), s, .018, 16, 6, (1, 0, 0)); n.zug([(q * .24, -.42, .1), (q * .25, -.36, .30), (q * .26, -.22, .46), (q * .26, .24, .46), (q * .26, .26, .92), (q * .26, .40, .95)], .014, g, 8); n.box((.05, .32, .03), (q * .28, .02, .70), s, .01); n.zyl((q * .28, -.10, .46), (q * .28, -.10, .70), .012, g, 6); n.zug([(q * .22, -.36, .40), (q * .20, -.56, .16)], .012, g, 6); n.box((.16, .14, .02), (q * .13, -.58, .13), s, .005)
    n.box((.48, .44, .045), (0, .0, .455), c, .015); n.box((.48, .04, .42), (0, .235, .70), c, .015); fest(n, loc, rz); X = lage(loc, (0, 0, rz)); person(None, wer, 'sitzt', None, 0, kleid, X @ lage((0, .04, .045)))
    if wer and schieber_: person(None, schieber_[0], 'w3', None, 0, schieber_[1], X @ lage((0, .86, 0)))
def trage(loc, rz, wer='p2'):
    """Fahrtrage mit Patient, Fußende nach −y"""
    n = Netz('trage'); g = farbe('#c9cfd1', .3, .7); dk = farbe('#22282b', .7); n.X = lage((0, 0, .18)); n.box((.58, 1.95, .10), (0, 0, .62), farbe('#e2a03a', .7), .04); n.box((.46, .3, .08), (0, .76, .70), farbe('#f7f7f3', .9), .035); n.X = lage((0, 0, .29), s=(.66, 1., .80)); decke_netz(n, '#dfeaf0', -.95, .30, .95); n.X = Matrix(); [n.zug([(q * .28, -.98, .72), (q * .28, .98, .72)], .02, g, 8) for q in (-1, 1)]; [n.zyl((q * .26, s * .75, .12), (q * .26, -s * .35, .70), .016, g, 8) for q in (-1, 1) for s in (-1, 1)]; [n.zyl((q * .26 - .02, s * .75, .10), (q * .26 + .02, s * .75, .10), .10, dk, 16) for q in (-1, 1) for s in (-1, 1)]; fest(n, loc, rz); person(None, wer, 'steht', None, 0, 'grau', lage(loc, (0, 0, rz)) @ lage((0, -.93, .915), (-math.pi / 2, 0, 0)))
def stele(loc, rz):
    """Wegweiser am Eingang"""
    b, h = 1.75, 2.5; px = 340; W, H_ = round(b * px), round(h * px); im = Image.new('RGB', (W, H_), '#f6f7f4'); d = ImageDraw.Draw(im); y0 = round(H_ * .40); d.rectangle((0, 0, W, y0), fill=GRUEN); c, k = (W / 2, y0 / 2), y0 * .33; [d.rectangle((c[0] - a, c[1] - e, c[0] + a, c[1] + e), fill='#fff') for a, e in ((k, k * .32), (k * .32, k))]; T = ('Eingang', 'Notfall'); s = 60
    while max(d.textlength(t, font=ImageFont.truetype(f'{D}/font_BarlowCondensed-SemiBold.ttf', s + 2)) for t in T) < W - 150: s += 2
    f = ImageFont.truetype(f'{D}/font_BarlowCondensed-SemiBold.ttf', s); m = (H_ - y0) / 2; d.rectangle((26, y0 + m - 3, W - 26, y0 + m + 3), fill='#cfd6d4')
    for i, t in enumerate(T): y = y0 + m * (i + .5); d.text((128, y + d.textbbox((0, 0), 'E', font=f, anchor='ls')[1] * -.5), t, font=f, fill='#17302f', anchor='ls'); d.polygon([(108, y), (62, y - 44), (62, y + 44)], fill='#12805f'); d.rectangle((22, y - 14, 66, y + 14), fill='#12805f')
    n = Netz('stele'); n.box((b + .06, .16, h + .10), (0, 0, h / 2 + .10), farbe('#d7dcdb', .35, .3), .02); n.box((b + .3, .4, .06), (0, 0, .03), beton('#aeaaa0', False), .01); fest(n, loc, rz); fest(Flaeche('x', -.08, -1).feld(-b / 2, b / 2, .13, .13 + h, .004, bildmat('stele', im, .35, .3)), loc, rz)

# ====================================================================== Zusammenbau
def bauen():
    H = Haus(5, 0.); bettenhaus(H); eingang(H); treppenhaus(H); notaufnahme(H); landeplatz(H)
    # feststehendes Haus: alles in wenige Netze; Bilder (mit UV) und Menschen (mit Eckfarben) bleiben einzeln
    bpy.context.view_layer.update(); kl = KLAR()
    for k in H.kinder: X = k.matrix_world.copy(); k.parent = None; k.matrix_world = X
    G = [o for o in H.teile if o['g'] in ('glas', 'glas_t')]; R = [o for o in H.teile if o['g'] not in ('glas', 'glas_t')]
    for o in G: o.data.materials.clear(); o.data.materials.append(KLAR2() if o['g'] == 'glas_t' else kl)
    a, b = zusammen(R, 'krankenhaus'), zusammen(G, 'krankenhaus_glas'); b.visible_shadow = False; H.teile = [a, b]
    for o in H.teile: o['g'] = 'wand'; o['heim'] = Vector((0, 0, 0)); o['kg'] = 1000.
    return H
def umfeld():
    pl = platten('#cbc4b4', '#968f80', .6, .4, .5, .85); r = random.Random(3)
    platte(pl, ((X0 - 1.3, X1 + 2.8, -.5, Y1 + 1.4), (-20., X0 - 1.3, 3.55, 4.75), (-12.6, -11.5, -.02, 3.55)), 1, True, ((-10.4, -7.6, 2, 1), (4.6, -10.9, 3, -1)), ((-17.5, -3.2, 0, 1.), (17.5, -3.4, 1, 1.05), (-14.4, 7.6, 1, .72), (14.4, 8., 0, .95), (-15., 16., 2, 1.), (16., 18., 2, 1.05), (-7., 19.5, 0, .9), (4., 21., 1, 1.1), (-24., -17.3, 1, .9), (-18.6, -17.4, 1, .8), (14.5, -17.3, 0, .72), (27., -17., 1, .9), (0., 33., 0, 1.1), (-12., 38., 2, 1.1), (13., 36., 1, 1.2), (24., 30., 0, 1.)), (), None)
    for o in bpy.data.objects:
        if o.name.startswith('laterne') and abs(o.location.x - .2) < .05 and o.location.y < -12: o.location.x = 8.4       # stünde sonst genau vor dem Rettungswagen
    # Mittellinie endet 65 cm vor und hinter dem Zebrastreifen (x −3,2 … 0), der Kanaldeckel rückt daneben
    for o in [q for q in bpy.data.objects if q.name.startswith('fest') and q.type == 'MESH']:
        v = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); l = (abs(v[:, 1] + 9.25) < .065) & (abs(v[:, 2] + .057) < .0035); a = l & (v[:, 0] > -3.15) & (v[:, 0] < -3.05); b = l & (v[:, 0] > -1.05) & (v[:, 0] < .95); d = (np.hypot(v[:, 0] + 3.5, v[:, 1] + 8.) < .37) & (abs(v[:, 2] + .053) < .009)
        if a.any() and b.any(): v[b, 0] = np.where(v[b, 0] < 0, .65, 1.8); v[a, 0] = -3.85; v[d, 0] -= .35; o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
    # Vorfahrt der Rettungswagen: Asphalt mit gelber Markierung
    n = Netz('vorfahrt'); n.box((9.4, 2.42, .012), (7.3, -4.74, .002), asphalt('#56595c')); ge = farbe(GELB, .7); [n.box((9.0, .12, .006), (7.4, y, .010), ge) for y in (-5.85, -3.62)]; n.box((.12, 2.1, .006), (2.96, -4.74, .010), ge); [n.box((.12, 1.0, .006), (3.3 + i * .32, -4.1 + (i % 1), .010), ge, 0, (0, 0, .6)) for i in range(0)]; we = farbe('#f0eee6', .75); [n.box((3.2, .45, .006), (-1.6, -11.95 + i * .92, -.050), we) for i in range(7)]; fest(n)
    rtw((6.75, -4.76, .008), -math.pi / 2); trage((3.35, -2.6, 0), math.radians(118)); X = lage((3.35, -2.6, 0), (0, 0, math.radians(118))); person(None, 'p1', 'w3', None, 0, 'sani', X @ lage((0, 1.62, 0))); person(None, 'p3', 'g5', None, 0, 'sani', X @ lage((-.72, -.3, 0)))
    # Eingang: Rollstuhl auf der Rampe, Besucher, Wegweiser, Beete, Fahrräder, Poller
    q = ZS / 3.55; rollstuhl((-6.35, -.98, .175), math.pi / 2, 'p2', 'patient2', ('p6', 'pflege')); stele((-10.1, -3.9, 0), -.42); beet(X0 + .2, -5.0, -2.95, -1.95, 0., 4, .34, rand=(beton('#cfcabd', False), .30)); beet(X0 + .2, X0 + 3.2, -.22, .62 - .06, ZS * 0, 5, .30) if 0 else None
    n = Netz('buegel'); g = farbe('#8b9296', .35, .8); [n.zug([(x, -4.75, 0), (x, -4.75, .72), (x, -4.65, .82), (x, -4.05, .82), (x, -3.95, .72), (x, -3.95, 0)], .025, g, 8) for x in (-7.6, -6.8, -6.0)]; [n.dreh([(.09, 0), (.09, .78), (.07, .86), (0, .88)], (x, -5.65, 0), farbe('#4c5a5b', .4, .3), 16) for x in (-4.6, -3.4, .2, 1.6)]; [n.dreh([(.094, .62), (.094, .70)], (x, -5.65, 0), farbe('#f3f3ee', .4), 16) for x in (-4.6, -3.4, .2, 1.6)]; fest(n); [fest(rad_netz(c), (x + .09, -4.35, 0), math.pi / 2 + a) for x, c, a in ((-7.6, '#2f8f7f', .04), (-6.8, '#c99a3a', -.05), (-6.0, '#4b6f94', .03))]
    person(None, 'p4', 'geht1', (-2.9, -4.3, 0), math.pi - .3); person(None, 'p9', 'geht2', (-1.95, -4.5, 0), math.pi - .25); person(None, 'p5', 'handy', (-.35, -4.15, 0), .7, 'arzt'); person(None, 'p7', 'steht', (.35, -4.45, 0), -1.9, 'pflege2'); person(None, 'p8', 'geht1', (-1.9, -9.6, -.055), math.pi - .1); person(None, 'p7', 'geht2', (-1.0, -13.4, 0), math.pi + .1); person(None, 'p6', 'geht2', (10.6, -13.9, 0), -1.5); person(None, 'p1', 'steht', (.2, -1.9, ZS), .3); person(None, 'p2', 'geht1', (-12.0, -3.6, 0), 1.4)
    # Garten links: Bänke, Beete, Hecke, Vogeltränke, Patientin mit Pflegerin
    hecke(-15.2, X0 - 1.4, 9.6, 10.3, 1.1, 5); fest(bank_netz(), (-10.55, 2.9, .0), 0); fest(bank_netz(), (-13.75, 2.7, -.03), .1); person(None, 'p0', 'sitzt', (-10.9, 2.86, .035), 0., 'patient'); person(None, 'p3', 'sitzt', (-10.2, 2.86, .035), .2); rollstuhl((-12.05, 4.15, .002), math.pi / 2 + .1, 'p7', 'patient', ('p9', 'pflege')); beet(-11.35, -9.95, .35, 1.75, -.03, 7, .36); beet(-15.2, -12.8, .3, 1.2, -.03, 8, .34, ('#f4efe2', '#8e78c0', '#b9a4dd')); beet(-11.3, -9.9, 5.15, 6.6, -.03, 9, .42, ('#f0c63a', '#f4efe2', '#e59a62')); hecke(X0 - 1.25, X0 - .45, 5.3, 9.4, .7, 6)
    n = Netz('brunnen'); s = beton('#c9c3b4', False); n.dreh([(0, 0), (.30, 0), (.26, .10), (.12, .18), (.10, .62), (.18, .70), (.50, .82), (.54, .92), (.48, .92), (.40, .84), (0, .80)], (-13.6, 5.9, -.03), s, 36); n.dreh([(0, 0), (.46, 0)], (-13.6, 5.9, .86), farbe('#7fb6c2', .05, 0, 1.), 36); fest(n)
def start(o, c): return None            # das Krankenhaus bleibt stehen
PHYSIK = dict(bilder=20, kleber=0)
LICHT_AUS = 1e9
KRUEMEL = dict(n=1)
STAUB = dict(anzahl=0)
KAMERA = dict(ziel=(1.0, 3.3, 7.6), azimut=-30, hoehe=23, weite=27.)
