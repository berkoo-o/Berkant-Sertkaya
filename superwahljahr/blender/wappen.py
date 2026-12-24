# Fünf Landeswappen als Emaille-Schilder auf Messingstangen und fünf Zelt-Tischkalender, beide aus Messingschlitzen im Block. bauen() → R (setze, mov, vals)
# freihalten() vor karte_hell.karte() aufrufen (hält Bäume, Häuser und Hügel weg). Bilder und Umrisse: wappen_tex/ (bilder.py erzeugt sie).
import sys, json, datetime, types; sys.dont_write_bytecode = True; import plan
from plan import WAPPEN, KALENDER, STOSS, SINK, AN, DATUM, WEG, TERMIN, ROT, L
from karte_hell import *
from st_tafel_teile import K, rundkoerper, platte, glaetten, pil_font
from g_teile import _map, _rau, _bump
from scipy.sparse import lil_matrix; from scipy.sparse.linalg import spsolve
WT = f'{D}/wappen_tex'; UM = json.load(open(f'{WT}/umriss.json')); FH, FB = .0055, .0085    # Schlitzrahmen: Höhe, Breite
SPALT = .034; ZS = .150                                                         # Schlitztiefe in y; Unterkante des Schilds über dem Boden
breite = lambda k: float(np.ptp(np.array(UM[k]['P'])[:, 0])) + .024             # Schlitz eines Wappens innen
KB, KSCHL = .220, .238                                                          # Kalender: Breite der Pappe, Schlitz innen
KALLAND = {'SH': 'SH', 'NW': 'NW', 'SL': None, 'NI': 'NI', 'HB': 'NI'}          # Block, auf dem der Kalender steht (SL: feste Karte)
def kreise():
    """freie Kreise (Land, x, y, r): Wappenschlitz und Kalenderfuß"""
    A = [(k, x + q * (breite(k) / 2 - .012), y, .036) for k, (x, y, z) in WAPPEN.items() for q in (-1, -.5, 0, .5, 1)]
    for k, (x, y, z) in KALENDER.items(): A += [(l, x + q * .068, y - .012, .080) for l in ([KALLAND[k]] if KALLAND[k] else [q for q in LD if q not in WAHL]) for q in (-1, 0, 1)]
    return A
PLATZ = kreise()
def freihalten(): [FREI[k].append((x, y, r)) for k, x, y, r in PLATZ]

def messing():
    """helles, poliertes Messing ohne Wolken (flache Teile wirken sonst unter dem Himmel braun)"""
    def f(nt, b): b.inputs['Metallic'].default_value = 1.; b.inputs['Base Color'].default_value = srgb('#f4d28c'); nt.links.new(_rau(nt, _map(nt, (1, 1, 1)), 60., 3, .3, .7, .20, .29), b.inputs['Roughness'])
    return G_('wp_messing', f)

# ===================================================================== Wappen
def emaille(k):
    """Emaille mit Wappenbild: glasiger Überzug, leichtes Relief, ein wandernder Lichtstreifen (Wert „glanz“, ±1 = außerhalb)"""
    def f(nt, b):
        L_ = nt.links; q = K(nt); uv = nt.nodes.new('ShaderNodeUVMap').outputs[0]
        def t(n, farbe):
            i = nt.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{WT}/{k}_{n}.png'); i.image.colorspace_settings.name = 'sRGB' if farbe else 'Non-Color'; i.interpolation = 'Cubic'; i.extension = 'EXTEND'; L_.new(uv, i.inputs[0]); return i.outputs[0]
        L_.new(t('f', True), b.inputs['Base Color']); o = _map(nt, (1, 1, 1)); b.inputs['Roughness'].default_value = .24; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .035; b.inputs['Coat IOR'].default_value = 1.6
        welle = _bump(nt, _rau(nt, o, 26., 2, .3, .7), .10, .0016); L_.new(_bump(nt, t('h', False), .55, .0016, welle), b.inputs['Normal']); L_.new(_bump(nt, t('h', False), .20, .0016, welle), b.inputs['Coat Normal'])
        p = q.xyz(q.koord()); c = q.m('ADD', p[0], q.m('MULTIPLY', q.m('SUBTRACT', p[2], ZS + HOCH / 2), .55)); g = q.wert('glanz', -1.); d = q.m('ABSOLUTE', q.m('SUBTRACT', c, g)); band = q.m('ADD', q.glatt(d, .034, .012), q.m('MULTIPLY', q.glatt(q.m('ABSOLUTE', q.m('SUBTRACT', d, .046)), .007, .002), .45))
        b.inputs['Emission Color'].default_value = (1, .965, .90, 1); L_.new(q.m('MULTIPLY', band, .42), b.inputs['Emission Strength'])
    m = G_('wp_emaille_' + k, f); return m, m.node_tree.nodes['glanz'].outputs[0]
HOCH = .285
def woelbung(P, sch=.0025):
    """glatte Wölbung über dem Umriss (Membran unter Druck), 0 am Rand, 1 in der Mitte: Abfrage (x, z) → Höhe"""
    lo, hi = P.min(0) - 2 * sch, P.max(0) + 2 * sch; nx, nz = (np.ceil((hi - lo) / sch) + 1).astype(int); gx, gz = np.meshgrid(lo[0] + np.arange(nx) * sch, lo[1] + np.arange(nz) * sch); i = in_poly(np.stack([gx.ravel(), gz.ravel()], 1), [P]).reshape(nz, nx); nr = -np.ones((nz, nx), int); nr[i] = np.arange(i.sum()); A = lil_matrix((i.sum(),) * 2)
    for z, x in zip(*np.where(i)):
        n = nr[z, x]; A[n, n] = 4.
        for a, c in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
            if nr[a, c] >= 0: A[n, nr[a, c]] = -1.
    u = np.zeros((nz, nx)); u[i] = spsolve(A.tocsr(), np.ones(i.sum())); u = np.clip(u / u.max(), 0, 1); return lambda V: map_coordinates(u, [(V[:, 1] - lo[1]) / sch, (V[:, 0] - lo[0]) / sch], order=1, mode='nearest') ** .62
def schild(k):
    """Schild samt Stange, Ursprung im Kugelgelenk auf dem Fuß (z = ZG über dem Boden)"""
    u = UM[k]; P = np.array(u['P']); mm = messing(); m, g = emaille(k); b = Bau('wappen_' + k); n = len(P); prof = [(.0012, -.0062), (.0004, -.0092), (-.0014, -.0104), (-.0032, -.0098), (-.0042, -.0078), (-.0042, .0062), (-.0030, .0078), (.0035, .0084)]; V = np.concatenate([np.stack([q[:, 0], np.full(n, y), q[:, 1] + ZS], 1) for q, y in ((innen(P, e), y) for e, y in prof)])
    b.add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], mm, True); b.add(V[-n:], [tuple(range(n))], mm)
    b.zyl((0, 0, ZG), (0, 0, ZS + .004), .0062, mm, 24); b.dreh([(0, ZS - .016), (.0075, ZS - .0135), (.0100, ZS - .008), (.0104, ZS - .003), (.0085, ZS + .002), (0, ZS + .004)], (0, 0, 0), mm, 28); b.dreh([(.0062, ZG + .006), (.0085, ZG + .008), (.0085, ZG + .011), (.0062, ZG + .013)], (0, 0, 0), mm, 28); koerper = glaetten(b.fertig(), 50)
    B = innen(P, .0010); sch = .0042; w = woelbung(P); lo, hi = B.min(0), B.max(0); gx, gz = np.meshgrid(np.arange(lo[0], hi[0], sch), np.arange(lo[1], hi[1], sch)); G = np.stack([gx.ravel(), gz.ravel()], 1); G = G[in_poly(G, [innen(P, .0034)])]; v, _, f, _, _, _ = delaunay_2d_cdt([Vector(q) for q in np.concatenate([B, G])], [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-7); v = np.array(v); f = [t for t, c in zip(f, in_poly([v[list(t)].mean(0) for t in f], [B])) if c]
    y = -.0068 - .0085 * w(v); me = bpy.data.meshes.new('emaille_' + k); me.from_pydata(np.stack([v[:, 0], y, v[:, 1] + ZS], 1).tolist(), [], f); me.materials.append(m); uv = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.stack([(v[li, 0] - u['x0']) / (u['x1'] - u['x0']), (v[li, 1] - u['z0']) / (u['z1'] - u['z0'])], 1).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update()
    if np.mean([p.normal.y for p in me.polygons]) > 0: me.flip_normals()
    o = link(bpy.data.objects.new('emaille_' + k, me)); o.parent = koerper; return koerper, g
def schlitz(name, W, ort, eltern):
    """flacher Messingrahmen mit dunklem Inneren; ort = Standfläche"""
    b = Bau(name); m = messing(); dk = M('wp_schacht', '#120f0c', .95); f = FB; rundkoerper(b, W + 2 * f, SPALT + 2 * f, SPALT / 2 + f, [(0, -.004), (0, FH - .002), (.0006, FH - .0006), (.002, FH), (f - .002, FH), (f - .0006, FH - .0006), (f, FH - .002), (f, -.004)], m, ebene='xy', n=10); rundkoerper(b, W + .004, SPALT + .004, SPALT / 2 + .002, [(0, .0022), (.001, .0023)], dk, ebene='xy', deckel=(False, True), n=10); o = glaetten(b.fertig(ort), 40); o.parent = eltern; return o
def klappen(name, W, ort, eltern):
    """zwei Messingklappen schließen den leeren Schlitz und schwenken nach innen unten weg; Drehpunkt an der Außenkante"""
    r = SPALT / 2 - .0006; a = np.linspace(0, math.pi / 2, 11); X = W / 2 - .0006 - r; A = []
    for s_ in (-1, 1): P = [(-X - r * math.cos(q), s_ * (r * math.sin(q) - r)) for q in a] + [(X + r * math.sin(q), s_ * (r * math.cos(q) - r)) for q in a]; P[0], P[-1] = (P[0][0], -s_ * (r - .0002)), (P[-1][0], -s_ * (r - .0002)); b = Bau(name); b.prisma(P[::-s_], -.0008, .0008, messing(), 'z'); o = b.fertig((ort[0], ort[1] + s_ * r, ort[2] + .0038)); bm_normal(o.data); o.parent = eltern; A.append(o)
    return A
def klappe_zu(A, zu): [setattr(o, 'rotation_euler', (s_ * (1 - zu) * math.radians(92), 0, 0)) for o, s_ in zip(A, (-1, 1))]
ZG = .021                                                                        # Höhe des Gelenks
def fuss(k):
    """Messingfuß: schließt oben den Schlitz wie ein Deckel, darauf ein gedrehter Sockel mit Kugelgelenk"""
    b = Bau('wfuss_' + k); m = messing(); platte(b, breite(k) - .003, SPALT - .003, .024, SPALT / 2 - .0015, m, (0, 0, FH + .0006 - .024), .0016, 10); z = FH + .0005; b.dreh([(.0148, z), (.0148, z + .0022), (.0135, z + .0034), (.0095, z + .0050), (.0080, z + .0085), (.0088, z + .0100)], (0, 0, 0), m, 40); b.dreh([(.0098 * math.sin(a), ZG - .0098 * math.cos(a)) for a in np.linspace(0, math.pi, 13)], (0, 0, 0), m, 32); return glaetten(b.fertig(), 40)

# ===================================================================== Kalender
LEG, BLH, BLB, R0, RR = .1965, .1870, .2100, .0050, .0085                        # Bein der Pappe, Blatthöhe und -breite, oberer Blattrand und Ringradius (Abstand von der Drehachse)
ALF, ALF0, KEIL, DEL = math.radians(15), .004, .014, .0062                       # halber Öffnungswinkel offen und gefaltet, Keil der Pappe, Winkel je Blatt
NR = 13; RX = [(i - (NR - 1) / 2) * .0158 for i in range(NR)]                    # Doppelringe der Spirale
MON = ('Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September')
def seiten(k):
    """Blätter (Tag, Monat) von vorne nach hinten, alles Sonntage 2027; das letzte ist das Wahldatum"""
    tag, mo = TERMIN[k]; z = MON.index(mo) + 1; mm = {4: (1, 2, 3), 5: (1, 2, 3, 4), 9: (1, 3, 5, 7, 8)}[z]; aus = []
    for i, q in enumerate(mm):
        d = datetime.date(2027, q, 1); so = [1 + (6 - d.weekday()) % 7 + 7 * j for j in range(4)]; aus.append((so[(2 * i + 1) % 4], MON[q - 1]))
    return aus + [(tag, mo)]
def blattbild(tag, mo, px=5200):
    n = f'wp_blatt_{tag}_{mo}'; im = bpy.data.images.get(n)
    if im: return im
    W, H = round(BLB * px), round(BLH * px); I = Image.new('RGB', (W, H), '#fcfaf5'); d = ImageDraw.Draw(I); kopf = round(.0520 * px); d.rectangle((0, 0, W, kopf), fill='#d8202c'); r_ = lambda v: round(v * px)
    for x in RX: X, Y = W / 2 + x * px, (RR - R0) * px; d.rounded_rectangle((X - r_(.0036), Y - r_(.0020), X + r_(.0036), Y + r_(.0020)), r_(.0018), fill='#3a1214')
    f = pil_font('font_IT800.ttf', .0315 * px); d.text((W / 2, r_(.0300)), mo, font=f, fill='#ffffff', anchor='mm')
    f = pil_font('font_IT800.ttf', .0960 * px); s = str(tag); bb = d.textbbox((0, 0), s, font=f); d.text((W / 2 - (bb[0] + bb[2]) / 2, r_(ZAHL) - (bb[1] + bb[3]) / 2), s, font=f, fill='#1c1d22')
    f = pil_font('font_Pop600.ttf', .0165 * px); a, c = d.textlength('Sonntag', font=f), d.textlength('2027', font=f); lu = .0085 * px; x0 = W / 2 - (a + c + 2 * lu) / 2; y = r_(.1690); d.text((x0, y), 'Sonntag', font=f, fill='#55565e', anchor='lm'); q = .0017 * px; d.ellipse((x0 + a + lu - q, y - q, x0 + a + lu + q, y + q), fill='#d8202c'); d.text((x0 + a + 2 * lu, y), '2027', font=f, fill='#55565e', anchor='lm')
    A = np.asarray(I, np.float32) / 255; im = img_to_blender(A, n); im.name = n; return im
ZAHL = .1045                                                                     # Mitte der Tageszahl unter dem oberen Blattrand
def blattmat(tag, mo):
    def f(nt, b):
        L_ = nt.links; i = nt.nodes.new('ShaderNodeTexImage'); i.image = blattbild(tag, mo); i.interpolation = 'Cubic'; i.extension = 'EXTEND'; L_.new(nt.nodes.new('ShaderNodeUVMap').outputs[0], i.inputs[0]); q = K(nt); L_.new(q.mix(q.geo('Backfacing'), i.outputs[0], '#f6f2ea'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; b.inputs['Coat Weight'].default_value = .12; b.inputs['Coat Roughness'].default_value = .3; L_.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 900., 2, .3, .7), .05, .0004), b.inputs['Normal'])
    return G_(f'wp_blatt_{tag}_{mo}', f)
BOG, NS = 1.15, 18                                                               # Biegung der Formen „vor“ und „nach“ (Bogen über das Blatt), Teilung
def bogen(v, s):
    """Punkte des Blatts im Seitenriss (Abstand entlang, Auslenkung nach vorn) bei Biegung v (+ vor, − nach); s = 0 … 1 vom Ring zur freien Kante"""
    s = np.asarray(s, float); th = BOG * s ** 1.35; ds = np.diff(s, prepend=s[:1]); mi = np.r_[th[:1], (th[1:] + th[:-1]) / 2]; a, q = np.cumsum(ds * np.cos(mi)), np.cumsum(ds * np.sin(mi)); w = abs(v); return R0 + BLH * (s * (1 - w) + a * w), BLH * q * v
def blatt(name, tag, mo):
    s = np.linspace(0, 1, NS + 1); X = np.array([-.5, .5]) * BLB; P = lambda v: [(x, -q, -a) for a, q in zip(*bogen(v, s)) for x in X]; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(NS)]; me = bpy.data.meshes.new(name); me.from_pydata(P(0), [], F); me.materials.append(blattmat(tag, mo)); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: i = l.vertex_index; uv.data[l.index].uv = (i % 2, 1 - s[i // 2])
    me.polygons.foreach_set('use_smooth', np.ones(NS, bool)); me.update(); assert me.polygons[0].normal.y < 0; o = link(bpy.data.objects.new(name, me)); o.shape_key_add(name='basis', from_mix=False); S = []
    for n, v in (('vor', 1), ('nach', -1)): kb = o.shape_key_add(name=n, from_mix=False); kb.data.foreach_set('co', np.array(P(v), float).ravel()); kb.value = 0; S.append(kb)
    return o, S
def filzkreis(tag):
    """roter Kreis um die Tageszahl als Band knapp über dem Blatt; der Wert „stift“ (0 … 1) zieht ihn auf"""
    def f(nt, b):
        q = K(nt); u = q.xyz(nt.nodes.new('ShaderNodeUVMap').outputs[0]); w = q.wert('stift', 0.); b.inputs['Base Color'].default_value = srgb(ROT); b.inputs['Roughness'].default_value = .42; nt.links.new(q.m('MULTIPLY', q.m('LESS_THAN', u[0], w), .97), b.inputs['Alpha'])
    m = bpy.data.materials.new('wp_stift'); nt, b = nodes(m); f(nt, b); n = 150; s = np.linspace(0, 1, n); a = math.radians(118) + s * TAU * 1.09; dr = 1 + .055 * (s - .5) + .018 * np.sin(a * 2 + .6) + .010 * np.sin(a * 3); X, Z = .0790 * dr * np.cos(a), .0480 * dr * np.sin(a); T = np.stack([np.gradient(X), np.gradient(Z)], 1); T /= np.linalg.norm(T, axis=1)[:, None]; w = .0021 * (1 + .16 * np.sin(s * 17) + .10 * np.sin(s * 41 + 1)) * np.sqrt(np.clip(np.minimum(s, 1 - s) / .008, .02, 1)); zc = -(R0 + ZAHL); V = [(x - e * w_ * t[1], -.0007 - .0003 * q, zc + z + e * w_ * t[0]) for x, z, t, w_, q in zip(X, Z, T, w, s) for e in (-1, 1)]; me = bpy.data.meshes.new('filzkreis'); me.from_pydata(V, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)]); me.materials.append(m); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: uv.data[l.index].uv = (.004 + .99 * s[l.vertex_index // 2], l.vertex_index % 2)
    me.update(); o = link(bpy.data.objects.new('filzkreis', me)); o.visible_shadow = False; return o, nt.nodes['stift'].outputs[0]
def kalender(k):
    e = empty('kalender_' + k); m = messing(); b = Bau('spirale')
    for x in RX: [b.ring(RR, (x + q, 0, 0), m, .00105, 32, 8) for q in (-.0017, .0017)]
    o = b.fertig(); o.parent = e; pa = satin('wp_pappe', '#efe6d5', .5, .12); T = []
    for s_ in (-1, 1):                                                           # vordere (−1) und hintere Pappe: Keil, damit die Blätter genau auf ihr liegen
        b = Bau('pappe'); P = rr2(KB, LEG, .007); n = len(P); V = [(x, 0, -.0045 - z) for x, z in P] + [(x, s_ * (.0045 + z) * math.tan(KEIL * .82), -.0045 - z) for x, z in P]; b.add(V, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], pa); o = b.fertig(); q = o.data; bm_normal(q); o.parent = e; T.append(o)
    S = seiten(k); BL = [blatt(f'blatt_{k}{i}', *q) for i, q in enumerate(S)]
    for o, _ in BL: o.parent = e
    c, w = filzkreis(S[-1][0]); c.parent = BL[-1][0]; return types.SimpleNamespace(k=k, e=e, pappe=T, bl=BL, stift=w, n=len(S))
def rr2(W, H, r):
    """Rechteck oben eckig, unten gerundet: (x, Tiefe unter der Achse)"""
    a = np.linspace(0, math.pi / 2, 6); return [(-W / 2, 0), *[(-W / 2 + r - r * math.cos(q), H - r + r * math.sin(q)) for q in a], *[(W / 2 - r + r * math.sin(q), H - r + r * math.cos(q)) for q in a], (W / 2, 0)]
def bm_normal(me): import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.update()

# ===================================================================== Bewegung (reine Funktionen der Zeit)
def feder(x, w=19., d=8.):
    """0 → 1 mit weichem Start, zügigem Lauf und feinem Nachfedern; x in Sekunden, bei x ≈ .28 zum ersten Mal oben"""
    if x <= 0: return 0.
    return 1 - math.exp(-d * x) * (math.cos(w * .42 * x) + d / (w * .42) * math.sin(w * .42 * x))
TIEFW, TIEFK = ZS + HOCH + .030, .030                                            # Wappen verstaut: so tief; Kalender: Achse so tief unter der Standfläche
def wappen_lage(k, t):
    """(Höhe, Neigung nach hinten, Drehung, Glanz)"""
    a, z = STOSS[k] + .45, SINK[k] - .55; h = -TIEFW
    if a < t < z: h += TIEFW * feder(t - a)
    elif t >= z: h *= s5(z, z + .45, t)
    x = t - AN[k] - .1; dr = ne = 0.; gl = -1.
    if 0 < x < 2.2: hu = ss(0, .10, x) * (1 - ss(1.5, 2.2, x)); dr = math.radians(12.5) * math.exp(-1.9 * x) * math.sin(TAU * x / .95) * hu; ne = math.radians(3.2) * math.exp(-2.2 * x) * math.sin(TAU * x / .72) * hu
    if 0 < x < 1.0: gl = lerp(-.27, .27, ss(0, 1.0, x))
    return h, ne, dr, gl
def blaettern(p, r, v=None):
    """Drehwinkel und Biegung eines Blatts: p = 0 … 1; die freie Kante führt erst (wird angehoben), dann hängt sie im Fahrtwind nach und legt sich ab"""
    w = p * p * (3 - 2 * p); return w, .55 * math.sin(math.pi * cl(p / .42)) ** 2 * (1 - p) - .80 * math.sin(math.pi * cl((p - .30) / .70)) ** 2
TB, BEG = .36, .52                                                               # Dauer eines Blatts, Beginn des Blätterns nach dem Auftauchen
def kalender_lage(K_, t):
    """→ Höhe der Achse über der Standfläche, Öffnungswinkel, Wippen, [(Winkel, Biegung) je Blatt], Stift"""
    k, n = K_.k, K_.n; D0 = DATUM[k]; a, z = D0 - 1.15, WEG[k] + .3; auf = 0.; frei_ = .014
    if t <= a or t >= z + .75: c = None
    elif t < z: auf = s5(a + .32, a + .52, t); c = s5(a, a + .36, t); boden = lerp(frei_, .0028, ss(a + .42, a + .56, t))
    else: auf = 1 - s5(z, z + .24, t); c = 1 - s5(z + .23, z + .64, t); boden = lerp(.0028, frei_, ss(z, z + .14, t))
    al = lerp(ALF0, ALF, auf); H = LEG + .0045
    if c is None: h = -TIEFK
    else: h = lerp(-TIEFK, H * math.cos(al) + boden, c)
    E = D0 + .12; st = (E - TB - a - BEG) / max(1, n - 2); wi = 0.
    if E - .05 < t < E + 1.2: x = t - E + .05; wi = math.radians(.9) * math.exp(-5.5 * x) * math.sin(17 * x) * ss(0, .06, x) * (1 - ss(.9, 1.25, x))
    W = []
    for i in range(n):
        p = 0. if i == n - 1 or t > z + 1. else cl((t - a - BEG - i * st) / TB); w, v = blaettern(p, 0); vo, hi = al + KEIL + (n - i) * DEL, TAU - al - KEIL - (i + 1) * DEL; W.append((lerp(vo, hi, w), v if 0 < p < 1 else 0.))
    return h, al, wi, W, cl((t - D0 - .2) / .5) if t < z + 1. else 0.
def zu(t, a, z): return 1 - ss(a - .14, a + .01, t) if t < (a + z) / 2 else ss(z, z + .16, t)      # Klappen: 1 = geschlossen; offen von a bis z
def bauen(gr=None):
    gr = GR if gr is None else gr; R = types.SimpleNamespace(mov=[], vals=[]); WP, KA_ = [], []
    for k, (x, y, z) in WAPPEN.items():
        schlitz('wschlitz_' + k, breite(k), (x, y, z), gr.get(k)); kl = klappen('wklappe_' + k, breite(k), (x, y, z), gr.get(k)); f = fuss(k); s, g = schild(k); f.parent = gr.get(k)
        s.parent = f
        s.data.transform(Matrix.Translation((0, 0, -ZG))); [c.data.transform(Matrix.Translation((0, 0, -ZG))) for c in s.children]; s.location = (0, 0, ZG); s.rotation_mode = 'XYZ'; WP.append((k, f, s, g, kl)); R.mov += [f, s, *kl]; R.vals.append((g, 'default_value'))
    for k, (x, y, z) in KALENDER.items():
        g = gr.get(KALLAND[k]) if KALLAND[k] else None; schlitz('kschlitz_' + k, KSCHL, (x, y, z), g); q = kalender(k); q.kl = klappen('kklappe_' + k, KSCHL, (x, y, z), g); q.e.parent = g; KA_.append(q); R.mov += [q.e, *q.pappe, *[o for o, _ in q.bl], *q.kl]; R.vals += [(s, 'value') for _, S in q.bl for s in S] + [(q.stift, 'default_value')]
    def setze(t):
        t = t % L
        for k, f, s, g, kl in WP: h, ne, dr, gl = wappen_lage(k, t); klappe_zu(kl, zu(t, STOSS[k] + .45, SINK[k] - .10)); x, y, z = WAPPEN[k]; f.location = (x, y, z + h); s.rotation_euler = (-ne, 0, dr); g.default_value = gl
        for q in KA_:
            h, al, wi, W, st = kalender_lage(q, t); klappe_zu(q.kl, zu(t, DATUM[q.k] - 1.15, WEG[q.k] + .94)); x, y, z = KALENDER[q.k]; q.e.location = (x, y, z + h); q.e.rotation_euler = (wi, 0, 0); q.pappe[0].rotation_euler = (-al, 0, 0); q.pappe[1].rotation_euler = (al, 0, 0); q.stift.default_value = st
            for (o, (vor, nach)), (w, v) in zip(q.bl, W): o.rotation_euler = (-w, 0, 0); vor.value = max(0., v); nach.value = max(0., -v)
    R.setze = setze; R.wappen, R.kalender = WP, KA_; setze(0.); return R
