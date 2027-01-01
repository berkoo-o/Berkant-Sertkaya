# Wahrzeichen für „Superwahljahr 2027“ als feine Miniaturen in Karteneinheiten: Fußpunkt im Ursprung auf z = 0, Vorderseite nach −y.
# leuchtturm() → (objekt, licht) · holstentor() → objekt · dom() → objekt · muehle() → (objekt, fluegel) · stadtmusikanten() → objekt · foerderturm() → (objekt, [scheibe, scheibe]) · kutter() → objekt
# Bewegliches ist Kind des Objekts: licht.rotation_euler.z, fluegel.rotation_euler.y, scheibe.rotation_euler.y. Die Sockel reichen etwa 0,012 unter z = 0, damit nichts über unebenem Gelände schwebt.
import sys; sys.dont_write_bytecode = True
from st_tafel_teile import *
from g_teile import _map, _rau, _bump, _mal, _misch, _bereich
from contextlib import contextmanager
R8 = math.pi / 8

# =====================================================================  Baukasten
class W(Bau):
    """Bau mit örtlichen Lagen: with b.an(ort, drehung um z, maßstab): … ; in jeder Wandlage ist x die Breite, z die Höhe und −y außen"""
    @contextmanager
    def an(s, loc=(0, 0, 0), rz=0., sc=1., rot=None):
        X0 = s.X.copy(); s.X = X0 @ Matrix.Translation(loc) @ Euler(rot or (0, 0, rz)).to_matrix().to_4x4() @ Matrix.Scale(sc, 4)
        try: yield s
        finally: s.X = X0
    def rahmen(s, A, I, y0, y1, m):
        """Leibung zwischen zwei gleich langen Linienzügen (u, z): Stirnseite bei y0 (außen), dahinter bis y1"""
        n = len(A); V = [(u, y, z) for y in (y0, y1) for P in (A, I) for u, z in P]; F = []
        for i in range(n - 1): F += [(i, i + 1, n + i + 1, n + i), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
        return s.add(V, F, m)
    def scheibe(s, P, y, m): return s.add([(u, y, z) for u, z in P], [tuple(range(len(P)))], m)
    def pyramide(s, r, z0, z1, m, n=4, loc=(0, 0), r1=0., a0=None):
        a0 = math.pi / n if a0 is None else a0; f = 1 / math.cos(math.pi / n)
        if r1: s.dreh([(r * f, z0), (r1 * f, z1), (0, z1)], (*loc, 0), m, n, glatt=False, a0=a0)
        else: s.add([(loc[0] + r * f * math.cos(a0 + TAU * i / n), loc[1] + r * f * math.sin(a0 + TAU * i / n), z0) for i in range(n)] + [(*loc, z1)], [(i, (i + 1) % n, n) for i in range(n)], m)
        return s
    def oktaeder(s, p, r, m, h=None):
        x, y, z = p; h = h or r; return s.add([(x + r, y, z), (x, y + r, z), (x - r, y, z), (x, y - r, z), (x, y, z + h), (x, y, z - h)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], m)
    def kugel(s, p, r, m, n=12, k=7, sc=(1, 1, 1)):
        a = np.linspace(-math.pi / 2, math.pi / 2, k); V = [(p[0] + sc[0] * r * math.cos(q) * math.cos(TAU * i / n), p[1] + sc[1] * r * math.cos(q) * math.sin(TAU * i / n), p[2] + sc[2] * r * math.sin(q)) for q in a for i in range(n)]
        return s.add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)], m, True)
    def stab(s, p, q, w, m, d=None):
        """Vierkantstab von p nach q (w breit, d tief), Breite möglichst waagerecht"""
        p, q = np.array(p, float), np.array(q, float); t = q - p; t /= np.linalg.norm(t); u = np.cross(t, (0, 0, 1) if abs(t[2]) < .98 else (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, t); d = d or w
        V = [e + a * u * w / 2 + c * v * d / 2 for e in (p, q) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return s.add(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    def schrift(s, text, hoehe, m, loc, file='font_IT800.ttf', dicke=.02, space=1.05, breite=None):
        """Schrift auf einer Wandlage (Blick nach −y), Mitte bei loc"""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.font = bpy.data.fonts.load(f'{D}/{file}', check_existing=True); cu.size = 1.; cu.extrude = .02; cu.align_x = 'CENTER'; cu.space_character = space; cu.resolution_u = 3; o = link(bpy.data.objects.new('t', cu)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        V = np.array([v.co[:] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); h = V[:, 1].max() - V[:, 1].min(); k = hoehe / h; kx = k if breite is None else breite / np.ptp(V[:, 0])
        return s.add(np.stack([loc[0] + (V[:, 0] - V[:, 0].min() - np.ptp(V[:, 0]) / 2) * kx, loc[1] - (V[:, 2] / .02 + 1) * dicke / 2, loc[2] + (V[:, 1] - V[:, 1].min() - h / 2) * k], 1), F, m)

def bogen(w, h, r=1., n=5, fuss=0.):
    """Bogenfeld (u, z) von rechts unten über den Scheitel nach links unten; r = Bogenradius / Breite: .5 rund, 1 Spitzbogen, größer = spitzer"""
    r = r * w; hub = math.sqrt(max(r * r - (r - w / 2) ** 2, 0)); hs = h - hub; e = math.acos((r - w / 2) / r); R_ = [(w / 2 - r + r * math.cos(e * i / n), hs + r * math.sin(e * i / n)) for i in range(n + 1)]
    return [(w / 2, fuss)] + R_ + [(-u, z) for u, z in R_[-2::-1]] + [(-w / 2, fuss)]
def fenster(b, w, h, mr, mg, t=.3, f=.35, r=1., pfosten=1, rose=True, n=5, z=0., tief=.0):
    """gerahmtes Bogenfenster auf einer Wandlage: Rahmen steht t vor, dahinter dunkles Glas, davor Pfosten und Maßwerk"""
    A = [(u, q + z) for u, q in bogen(w + 2 * f, h + f, r, n)]; I = [(u, q + z) for u, q in bogen(w, h, r, n)]; b.rahmen(A, I, -t, tief, mr); b.scheibe(I, -t * .12, mg); hub = h - math.sqrt(max((r * w) ** 2 - (r * w - w / 2) ** 2, 0)); q = max(f * .55, w * .05)
    for i in range(pfosten): u = w * ((i + 1) / (pfosten + 1) - .5); b.box((q, t * .5, hub * 1.02 if rose else h * .97 - abs(u) * .9), (u, -t * .3, z + (hub * 1.02 if rose else h * .97 - abs(u) * .9) / 2), mr)
    if rose: ro = w * .27; b.ring(ro, (0, -t * .35, z + hub + ro * .95), mr, q * .5, 10, 4, (0, 1, 0)); b.box((w, t * .4, q), (0, -t * .25, z + hub), mr)
    b.box((w + 2.6 * f, t * 1.35, f * .8), (0, -t * .6, z - f * .4), mr)
def wimperg(b, w, z0, z1, m, t=.3, d=.35, krabben=4, k=.32, kreuz=True):
    """steiler Ziergiebel mit Krabben und Kreuzblume"""
    b.rahmen([(w / 2, z0), (0, z1), (-w / 2, z0)], [(w / 2 - d * 1.7, z0), (0, z1 - d * 1.7 * (z1 - z0) / (w / 2)), (-w / 2 + d * 1.7, z0)], -t, 0, m)
    for s_ in (-1, 1):
        for i in range(krabben): q = (i + .7) / (krabben + .4); b.oktaeder((s_ * (w / 2 * (1 - q) + k * .5), -t * .5, z0 + (z1 - z0) * q + k * .3), k, m)
    if kreuz: b.stab((0, -t * .5, z1 - d), (0, -t * .5, z1 + k * 4), k * .7, m); b.oktaeder((0, -t * .5, z1 + k * 2.4), k * 1.35, m, k * .8); b.oktaeder((0, -t * .5, z1 + k * 4), k * .8, m)
def fiale(b, x, y, z, w, h, m, krabben=3, schaft=.42):
    """gotisches Türmchen: Schaft, vier Giebelchen, Riese mit Krabben, Kreuzblume"""
    zs = z + h * schaft; b.box((w, w, h * schaft), (x, y, z + h * schaft / 2), m); g = w * 1.5
    with b.an((x, y, 0)): b.prisma([(-w * .62, zs - w * .1), (w * .62, zs - w * .1), (0, zs + g)], -w * .60, w * .60, m, 'y'); b.prisma([(-w * .62, zs - w * .1), (w * .62, zs - w * .1), (0, zs + g)], -w * .60, w * .60, m, 'x'); b.pyramide(w * .40, zs, z + h * .96, m)
    zt = z + h * .96
    for i in range(krabben):
        q = .28 + .60 * i / max(krabben - 1, 1); r = w * .40 * (1 - q) + w * .10; zz = zs + (zt - zs) * q
        for a in range(4): b.oktaeder((x + 1.35 * r * math.cos(math.pi / 4 + a * math.pi / 2), y + 1.35 * r * math.sin(math.pi / 4 + a * math.pi / 2), zz), w * .16, m)
    b.oktaeder((x, y, zt), w * .24, m, w * .16); b.oktaeder((x, y, z + h), w * .12, m, w * .3)
def polster(b, rx, ry, h, m, seed=1, unten=-.012, n=72, k=14, flach=.45, halme=1500, mh=None, frei=None, hh=.0045):
    """flacher Rasenhügel mit unregelmäßigem Rand und Halmen; Rückgabe z(x, y)"""
    R_ = np.random.default_rng(seed); ph = R_.random(4) * TAU
    def rand(a): return 1 + .030 * np.sin(3 * a + ph[0]) + .022 * np.sin(5 * a + ph[1]) + .012 * np.sin(9 * a + ph[2])
    def z(x, y): a = np.arctan2(np.asarray(y) / ry, np.asarray(x) / rx); q = np.hypot(np.asarray(x) / rx, np.asarray(y) / ry) / rand(a); s_ = np.clip((1 - q) / (1 - flach), 0, 1); return h * s_ * s_ * (3 - 2 * s_) + .0006 * np.sin(np.asarray(x) * 190 + ph[3]) * np.sin(np.asarray(y) * 170) * np.clip(s_ * 3, 0, 1)
    V = [(0, 0, float(z(0, 0)))]; a = np.arange(n) / n * TAU
    for j in range(1, k + 1): q = j / k; x, y = rx * q * rand(a) * np.cos(a), ry * q * rand(a) * np.sin(a); V += list(zip(x, y, z(x, y)))
    V += list(zip(rx * 1.01 * rand(a) * np.cos(a), ry * 1.01 * rand(a) * np.sin(a), np.full(n, unten))); F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(k) for i in range(n)]
    b.add(V, F, m, True)
    if halme and mh:
        q = np.sqrt(R_.random(halme)) * .985; a = R_.random(halme) * TAU; x, y = rx * q * rand(a) * np.cos(a), ry * q * rand(a) * np.sin(a); ok = np.ones(halme, bool) if frei is None else ~frei(x, y); x, y = x[ok], y[ok]; zz = z(x, y); w = R_.random(len(x)) * TAU; c, s_ = np.cos(w) * .00055, np.sin(w) * .00055; H = hh * R_.uniform(.45, 1., len(x)); nx, ny = R_.normal(size=(2, len(x))) * hh * .28
        V = np.stack([np.stack([x - c, y - s_, zz - .0004], 1), np.stack([x + c, y + s_, zz - .0004], 1), np.stack([x + nx, y + ny, zz + H], 1)], 1).reshape(-1, 3); b.add(V, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(x))], mh)
    return z

# =====================================================================  Materialien (Maße in Karteneinheiten)
def reihen_mat(name, c1, c2, fuge, h, l, rund=None, schuppe=False, rough=.8, fleck='#5d5a55', fl=.25, fs=38., tief=.0005, fb=.10, boden=False):
    """Mauerwerk (Fugen) oder Dachdeckung (schuppe): Reihen der Höhe h, Steine der Länge l, jeder Stein mit eigener Tönung. rund = (Achse x, Radius) für Rundtürme bei ±x, boden = Beläge auf waagerechten Flächen (Reihen nach y)"""
    def f(nt, b):
        k = K(nt); L = nt.links; P = k.xyz(k.koord()); N = k.xyz(k.koord('Normal')); z = k.m('DIVIDE', k.m('ADD', P[1 if boden else 2], 1.), h); re = k.m('FLOOR', z)
        if boden: u = P[0]
        elif rund: u = k.m('MULTIPLY', k.m('ARCTAN2', P[1], k.m('SUBTRACT', k.m('ABSOLUTE', P[0]), rund[0])), rund[1])
        else: u = k.m('SUBTRACT', k.m('MULTIPLY', N[0], P[1]), k.m('MULTIPLY', N[1], P[0]))
        u = k.m('ADD', k.m('DIVIDE', k.m('ADD', u, 1.), l), k.m('MULTIPLY', k.m('MODULO', re, 2.), .5)); w = nt.nodes.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '3D'; L.new(k.vek(k.m('FLOOR', u), re, 0.), w.inputs['Vector']); fz, fu = k.m('FRACT', z), k.m('FRACT', u)
        c = k.mix(w.outputs['Value'], c1, c2); g = _rau(nt, _map(nt, (1, 1, 1)), fs, 5, .35, .72); st = _rau(nt, _map(nt, (1, 1, .16)), fs * 2.6, 4, .45, .8); c = k.mix(k.m('MULTIPLY', k.m('MAXIMUM', g, st), fl), c, fleck)
        if schuppe: c = _mal(nt, c, k.glatt(fz, 0., .32, .55, 1.)); hh = k.m('SUBTRACT', 1., fz); hh = k.m('ADD', hh, k.m('MULTIPLY', w.outputs['Value'], .35))
        else: q = k.m('MULTIPLY', k.m('MULTIPLY', k.glatt(fz, 0., fb * 1.6), k.glatt(fz, 1., 1 - fb * 1.6)), k.m('MULTIPLY', k.glatt(fu, 0., fb), k.glatt(fu, 1., 1 - fb))); c = k.mix(q, fuge, c); hh = q
        L.new(c, b.inputs['Base Color']); L.new(k.glatt(w.outputs['Value'], 0., 1., rough - .10, min(rough + .08, 1.)), b.inputs['Roughness']); L.new(_bump(nt, hh, .8, tief, _bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 700., 3, .3, .7), .25, .0004)), b.inputs['Normal'])
    return G_(name, f)
def stein_mat(name, hell, mittel, dunkel, h=.0040, l=.0075, rough=.88):
    """alter Sandstein: Quader, helle Ausbesserungen, dunkle Kruste und Regenfahnen"""
    def f(nt, b):
        k = K(nt); L = nt.links; P = k.xyz(k.koord()); N = k.xyz(k.koord('Normal')); z = k.m('DIVIDE', k.m('ADD', P[2], 1.), h); re = k.m('FLOOR', z); u = k.m('SUBTRACT', k.m('MULTIPLY', N[0], P[1]), k.m('MULTIPLY', N[1], P[0])); u = k.m('ADD', k.m('DIVIDE', k.m('ADD', u, 1.), l), k.m('MULTIPLY', k.m('MODULO', re, 2.), .5)); w = nt.nodes.new('ShaderNodeTexWhiteNoise'); L.new(k.vek(k.m('FLOOR', u), re, 0.), w.inputs['Vector']); fz = k.m('FRACT', z)
        o = _map(nt, (1, 1, 1)); g = _rau(nt, o, 26., 6, .36, .66); st = _rau(nt, _map(nt, (1, 1, .14)), 95., 5, .42, .72); fe = _rau(nt, o, 160., 4, .3, .7); c = k.mix(g, mittel, dunkel); c = k.mix(k.m('MULTIPLY', k.glatt(w.outputs['Value'], .70, .95), .50), c, hell); c = k.mix(k.m('MULTIPLY', st, .60), c, dunkel); c = k.mix(k.m('MULTIPLY', k.glatt(N[2], .2, .9), .45), c, hell); c = _mal(nt, c, k.m('MULTIPLY', k.glatt(fe, 0., 1., .80, 1.16), k.m('MULTIPLY', k.glatt(fz, 0., .16, .80, 1.), k.glatt(w.outputs['Value'], 0., 1., .90, 1.08)))); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; L.new(_bump(nt, fe, .5, .0006), b.inputs['Normal'])
    return G_(name, f)
def farb_mat(name, c, c2=None, rough=.5, fs=60., korn=.12, metal=0., coat=0., lauf=False):
    """gestrichene oder rohe Fläche mit leichten Wolken; lauf = senkrechte Fahnen"""
    def f(nt, b):
        k = K(nt); L = nt.links; g = _rau(nt, _map(nt, (1, 1, .15) if lauf else (1, 1, 1)), fs, 5, .35, .70); L.new(k.mix(g, c, c2 or c), b.inputs['Base Color']); L.new(k.glatt(g, 0., 1., rough - .06, min(1., rough + .10)), b.inputs['Roughness']); b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 900., 3, .3, .7), korn, .0004), b.inputs['Normal'])
    return G_(name, f)
def reet_mat(name='wz_reet', c1='#8a7552', c2='#5c4c37', c3='#a59369'):
    """Reet: feine Halme die Dachschräge hinab, graue Moosstellen, einzelne Lagen"""
    def f(nt, b):
        k = K(nt); L = nt.links; P = k.xyz(k.koord()); a = k.m('MULTIPLY', k.m('ARCTAN2', P[1], P[0]), .05); v = k.vek(k.m('MULTIPLY', a, 900.), k.m('MULTIPLY', P[2], 60.), 0.); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 4; L.new(v, n.inputs['Vector']); s_ = k.glatt(n.outputs[0], .3, .7); g = _rau(nt, _map(nt, (1, 1, 1)), 40., 4, .35, .7); la = k.m('FRACT', k.m('ADD', k.m('DIVIDE', P[2], .0125), k.m('MULTIPLY', g, .22)))
        c = k.mix(s_, c2, c1); c = k.mix(k.m('MULTIPLY', g, .5), c, c3); c = _mal(nt, c, k.glatt(la, 0., .22, .72, 1.)); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; L.new(_bump(nt, k.m('ADD', s_, k.m('MULTIPLY', la, -1.2)), .9, .0009), b.inputs['Normal'])
    return G_(name, f)
def gras_mat(): return farb_mat('wz_rasen', '#62733c', '#85904f', .95, 55., .9)
def halm_mat(): return bpy.data.materials.get('wz_halm') or laubmat('wz_halm', '#5b6f36', '#929d58', .35)
def glas_mat():
    def f(nt, b): b.inputs['Base Color'].default_value = srgb('#1c252c'); b.inputs['Roughness'].default_value = .10; b.inputs['Coat Weight'].default_value = 1.
    return G_('wz_glas', f)
def klarglas():
    """dünnes Laternenglas: fast durchsichtig, nur Spiegelung am Rand"""
    m = bpy.data.materials.get('wz_klar')
    if m: return m
    m = bpy.data.materials.new('wz_klar'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.90, .95, .95, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .05; f = N.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .25; x = N.new('ShaderNodeMixShader'); L.new(f.outputs['Fresnel'], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
def matt(name, c, r=.7): return farb_mat('wz_' + name, c, c, r)

# =====================================================================  Leuchtturm Westerheversand (0,30 hoch, Hügel 0,27 × 0,19)
def leuchtturm():
    """(objekt, licht): licht dreht sich um seine z-Achse (Linse im Laternenhaus)"""
    b = W('leuchtturm'); rot, weiss = farb_mat('wz_ltrot', '#b3251f', '#9c211d', .42, 70., .10, lauf=True), farb_mat('wz_ltweiss', '#efece2', '#d9d4c6', .45, 70., .10, lauf=True); st, gr, gl, eis = matt('ltsockel', '#8f8a80', .9), gras_mat(), glas_mat(), farb_mat('wz_lteisen', '#3a4046', '#4a5157', .45); holz = matt('lttuer', '#2f5d4a', .5); weg = farb_mat('wz_weg', '#b9a27c', '#a28c68', .95, 90., .8)
    frei = lambda x, y: (np.hypot(x, y) < .031) | ((np.abs(np.abs(x) - .083) < .030) & (np.abs(y - .010) < .022)) | ((np.abs(x + .004 * np.sin(y * 60)) < .0075) & (y < 0)) | ((np.abs(y + .020) < .005) & (np.abs(x) < .085))
    z = polster(b, .136, .098, .026, gr, 4, halme=3600, mh=halm_mat(), frei=frei); z0 = .0252
    def pfad(P, w):          # Klinkerweg auf dem Gelände
        P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Q = np.stack([-T[:, 1], T[:, 0]], 1); V = []
        for s_ in (-1, -.8, .8, 1): R_ = P + Q * w * s_; V.append(np.stack([R_[:, 0], R_[:, 1], z(R_[:, 0], R_[:, 1]) + (.0010 if abs(s_) < 1 else -.001)], 1))
        n = len(P); b.add(np.concatenate(V), [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(3) for i in range(n - 1)], weg, True)
    y = np.linspace(-.094, -.024, 22); pfad(np.stack([-.004 * np.sin(y * 60), y], 1), .0052); x = np.linspace(-.083, .083, 40); pfad(np.stack([x, -.020 + 0 * x], 1), .0034)
    # Turm: Granitsockel, sieben Bänder aus Gusseisenplatten mit Flanschen
    b.dreh([(.0305, z0 - .008), (.0305, z0 + .0035), (.0288, z0 + .0050), (.0272, z0 + .0052), (.0272, z0 + .0115), (.0262, z0 + .0125), (.0245, z0 + .0125)], (0, 0, 0), st, 48); zu, zo = z0 + .0125, .2360; ru, ro = .0245, .0150; r_ = lambda q: ru + (ro - ru) * q ** .92
    for i in range(7):
        a, e = i / 7, (i + 1) / 7; b.dreh([(r_(a + (e - a) * q), zu + (zo - zu) * (a + (e - a) * q)) for q in np.linspace(0, 1, 5)], (0, 0, 0), (rot, weiss)[i % 2], 64)
        for q in (a, (a + e) / 2): rr_, zz = r_(q), zu + (zo - zu) * q; b.dreh([(rr_ - .0003, zz - .0007), (rr_ + .0007, zz - .0006), (rr_ + .0007, zz + .0006), (rr_ - .0003, zz + .0007)], (0, 0, 0), (rot, weiss)[i % 2], 64)
        for j in range(16):
            w = TAU * (j + .5 * (i % 2)) / 16; p, q = [(r_(k_) * math.cos(w), r_(k_) * math.sin(w), zu + (zo - zu) * k_) for k_ in (a, e)]; b.stab(p, q, .0007, (rot, weiss)[i % 2], .0007)
    for i, (h, w) in enumerate(((.075, 0), (.128, 0), (.181, 0), (.10, math.pi / 2), (.155, math.pi / 2), (.10, -math.pi / 2), (.155, -math.pi / 2), (.125, math.pi))):
        q = (h - zu) / (zo - zu)
        with b.an((0, 0, h), w):
            with b.an((0, -r_(q) + .0002, 0), rot=(-math.atan((ru - ro) / (zo - zu)), 0, 0)): b.box((.0072, .0022, .0105), (0, 0, 0), weiss if i in (0, 2) else eis, .0004); b.box((.0052, .0024, .0082), (0, -.0003, 0), gl); b.box((.0006, .0028, .0082), (0, -.0003, 0), weiss); b.box((.0084, .0036, .0009), (0, -.0006, -.0058), st)
    with b.an((0, -.0265, z0 + .0052)):          # Portal mit Treppe
        fenster(b, .0088, .0165, st, holz, .0022, .0018, .5, 0, False, 5, tief=.006); b.box((.0005, .0012, .0150), (0, -.0008, .0080), eis); b.kugel((.0012, -.0016, .0075), .0006, matt('gold', '#c9a24a', .3), 6, 4)
        for i in range(4): b.box((.0170 + .0018 * i, .0034, .0016), (0, -.0036 - .0026 * i, -.0008 - .0014 * i), st, .0003)
        for s_ in (-1, 1): b.zug([(s_ * .0092, -.0022, 0), (s_ * .0092, -.0022, .0078), (s_ * .0092, -.0118, .0036), (s_ * .0092, -.0118, -.0040)], .00042, eis, 6)
    # Konsolen, Galerie, Geländer
    for j in range(20):
        with b.an((0, 0, zo), TAU * j / 20): b.prisma([(-.0146, -.0085), (-.0146, .0006), (-.0232, .0006), (-.0228, -.0010), (-.0178, -.0030)], -.0006, .0006, eis, 'x')
    b.dreh([(.0140, zo), (.0242, zo), (.0246, zo + .0004), (.0246, zo + .0016), (.0240, zo + .0022), (.0110, zo + .0022)], (0, 0, 0), eis, 64); zg = zo + .0022
    for j in range(28): w = TAU * j / 28; b.zyl((.0236 * math.cos(w), .0236 * math.sin(w), zg), (.0236 * math.cos(w), .0236 * math.sin(w), zg + .0088), .00036, weiss, 5)
    for h, d in ((.0088, .00052), (.0060, .00030), (.0032, .00030)): b.ring(.0236, (0, 0, zg + h), weiss, d, 56, 5, (0, 0, 1))
    # Laternenhaus: Brüstung, Sprossen, Glas, zweiter Umgang, Kuppel mit Lüfter und Wetterfahne
    b.dreh([(.0122, zg - .001), (.0122, zg + .0100), (.0128, zg + .0104), (.0128, zg + .0116), (.0110, zg + .0118)], (0, 0, 0), rot, 48); zl = zg + .0116; hl = .0185
    b.box((.0052, .0012, .0084), (0, -.0121, zg + .0044), weiss); b.dreh([(.0110, zl), (.0110, zl + hl)], (0, 0, 0), klarglas(), 48)
    for j in range(12): w = TAU * (j + .5) / 12; b.stab((.0112 * math.cos(w), .0112 * math.sin(w), zl), (.0112 * math.cos(w), .0112 * math.sin(w), zl + hl), .0008, rot)
    for q in (.36, .70): b.ring(.0112, (0, 0, zl + hl * q), rot, .00036, 48, 5, (0, 0, 1))
    zk = zl + hl; b.dreh([(.0104, zk - .0004), (.0146, zk), (.0148, zk + .0008), (.0136, zk + .0016), (.0128, zk + .0040), (.0104, zk + .0076), (.0070, zk + .0102), (.0030, zk + .0116), (.0026, zk + .0122), (.0026, zk + .0144), (.0036, zk + .0148), (.0030, zk + .0160), (.0008, zk + .0168)], (0, 0, 0), rot, 48)
    for j in range(12): w = TAU * j / 12; b.zug([(r * math.cos(w), r * math.sin(w), zk + h) for r, h in ((.0138, .0017), (.0130, .0041), (.0106, .0078), (.0072, .0104), (.0032, .0118))], .00034, rot, 4)
    b.zyl((0, 0, zk + .0160), (0, 0, zk + .0265), .00036, eis, 6); b.kugel((0, 0, zk + .0180), .0011, matt('gold', '#c9a24a', .3), 10, 6); b.stab((-.0040, 0, zk + .0225), (.0035, 0, zk + .0225), .0005, eis); b.box((.0030, .0004, .0024), (.0040, 0, zk + .0225), eis)
    b.dreh([(.0036, zl - .001), (.0036, zl + .0030), (.0046, zl + .0034), (.0046, zl + .0040), (.0008, zl + .0040)], (0, 0, 0), eis, 24)
    # zwei Wärterhäuschen
    zi, da, wr = reihen_mat('wz_klinker', '#9f5c47', '#864a39', '#c4b8a5', .0019, .0052, rough=.85, tief=.0003), reihen_mat('wz_pfannen', '#a5472f', '#8b3826', '#4c2219', .0026, .0030, schuppe=True, rough=.6, tief=.0011), matt('ltrahmen', '#f1ede3', .6)
    for s_ in (-1, 1):
        zz = float(z(s_ * .083, .010)) - .0010
        with b.an((s_ * .083, .010, zz)):
            w, d, h, g = .046, .030, .0165, .0150; b.box((w + .0018, d + .0018, .008), (0, 0, -.0012), st); b.box((w, d, h), (0, 0, h / 2), zi); b.prisma([(-d / 2, h), (d / 2, h), (0, h + g)], -w / 2, w / 2, zi, 'x'); u = .0026; sl = g / (d / 2)
            for q in (-1, 1): b.prisma([(0, h + g + .0002), (q * (d / 2 + u), h - u * sl + .0002), (q * (d / 2 + u + .0012), h - u * sl + .0012), (0, h + g + .0022)], -w / 2 - .0020, w / 2 + .0020, da, 'x')
            b.zyl((-w / 2 - .0022, 0, h + g + .0022), (w / 2 + .0022, 0, h + g + .0022), .0009, da, 8)
            for x in (-.012, .012): b.box((.0052, .0044, .0100), (x, .003, h + g + .0015), zi); b.box((.0062, .0054, .0012), (x, .003, h + g + .0066), st)
            for x in (-.0165, -.0085, .0085, .0165):
                for q in (-1, 1): b.box((.0050, .0010, .0072), (x, q * (d / 2 + .0002), .0094), wr); b.box((.0036, .0014, .0058), (x, q * (d / 2 + .0002), .0094), gl); b.box((.0005, .0018, .0058), (x, q * (d / 2 + .0002), .0094), wr); b.box((.0036, .0018, .0005), (x, q * (d / 2 + .0002), .0106), wr)
            b.box((.0064, .0012, .0112), (0, -d / 2 - .0002, .0058), wr); b.box((.0046, .0018, .0096), (0, -d / 2 - .0002, .0050), holz); b.box((.0078, .0050, .0010), (0, -d / 2 - .0020, .0006), st)
            with b.an((0, -d / 4 - .002, h + .0045)): b.box((.0105, .0130, .0070), (0, 0, 0), wr); b.prisma([(-.0066, .0034), (.0066, .0034), (0, .0088)], -.0078, .0060, da, 'y'); b.box((.0056, .0010, .0050), (0, -.0066, -.0002), gl); b.box((.0005, .0014, .0050), (0, -.0066, -.0002), wr)
            for q in (-1, 1): b.box((.0010, .0040, .0052), (q * (w / 2 + .0002), 0, h + .0045), wr); b.box((.0014, .0028, .0040), (q * (w / 2 + .0002), 0, h + .0045), gl)
    # Schafe und Weidezaun auf der Warft
    wo, ko = farb_mat('wz_wolle', '#ece6d8', '#d3cab6', .98, 500., 1.), matt('schafkopf', '#2c2724', .8); R_ = np.random.default_rng(12)
    for x, y, a in ((-.052, -.047, .4), (-.038, -.060, 2.2), (.036, -.058, 3.6), (.056, -.046, 5.6), (.050, -.066, 1.0), (-.066, -.052, 3.0)):
        with b.an((x, y, float(z(x, y)) - .0003), a, 1.25):
            b.kugel((0, 0, .0036), .0021, wo, 10, 7, (1.55, 1, .95)); [b.kugel((float(q[0]) * .0024, float(q[1]) * .0013, .0040 + float(q[2]) * .0008), .0009, wo, 6, 4) for q in R_.uniform(-1, 1, (7, 3))]; b.kugel((.0040, 0, .0040), .0010, ko, 8, 5, (1.35, .8, .9)); [b.zyl((u, v, 0), (u, v, .0022), .00032, ko, 5) for u in (-.0017, .0017) for v in (-.0009, .0009)]
    for s_ in (-1, 1):
        A = [(s_ * (.020 + .0135 * i), -.074 + .0034 * i + .00036 * i * i) for i in range(7)]; ho = matt('pfahl', '#7b664c', .9)
        for x, y in A: h = float(z(x, y)); b.box((.0011, .0011, .0105), (x, y, h + .0040), ho)
        for h in (.0045, .0075): b.zug([(x, y - .0007, float(z(x, y)) + h) for x, y in A], .00030, ho, 4)
    o = b.fertig(); glaetten(o, 40.); l = W('leuchtturm_licht'); lin, hal = G_('wz_linse', lambda nt, q: (setattr(q.inputs['Base Color'], 'default_value', srgb('#fff3cf')), setattr(q.inputs['Roughness'], 'default_value', .12), setattr(q.inputs['Coat Weight'], 'default_value', 1.), setattr(q.inputs['Emission Color'], 'default_value', srgb('#ffdf9a')), setattr(q.inputs['Emission Strength'], 'default_value', 1.6))), matt('gold', '#c9a24a', .3)
    l.dreh([(.0030, -.0052), (.0046, -.0050)] + [(.0046 + .0007 * (i % 2), -.0044 + .0008 * i) for i in range(12)] + [(.0046, .0050), (.0030, .0052)], (0, 0, 0), lin, 24, glatt=False)
    for w in (0, math.pi):
        with l.an((0, 0, 0), w): l.dreh([(.0042, 0), (.0040, .0010), (.0026, .0019), (.0024, .0016), (.0012, .0022), (0, .0024)], (0, -.0046, 0), lin, 20, (0, -1, 0)); l.ring(.0042, (0, -.0050, 0), hal, .0004, 20, 5, (0, 1, 0))
    for w in range(4): a = TAU * (w + .5) / 4; l.stab((.0056 * math.cos(a), .0056 * math.sin(a), -.0054), (.0056 * math.cos(a), .0056 * math.sin(a), .0054), .0006, hal)
    lo = l.fertig((0, 0, zl + .0100)); parent(lo, o); return o, lo

# =====================================================================  Holstentor (0,17 hoch, 0,150 breit)
def holstentor():
    s_ = .17 / 36.2; b = W('holstentor'); X = 9.4; R = 5.9; K1, K2, F = '#935441', '#784635', '#95806e'; zr = reihen_mat('wz_httturm', K1, K2, F, .0025, .0062, (X * s_, R * s_), fl=.30, fleck='#4a302a'); zw = reihen_mat('wz_htwand', K1, K2, F, .0025, .0062, fl=.30, fleck='#4a302a'); sf = reihen_mat('wz_htschiefer', '#59626b', '#434b54', '#23282d', .0030, .0036, (X * s_, 3.5 * s_), True, .50, '#7b8078', .30, 45., .0012); sw = reihen_mat('wz_htschiefer2', '#59626b', '#434b54', '#23282d', .0030, .0036, None, True, .50, '#7b8078', .30, 45., .0012)
    gl, dk, te, gr, go, ei, hz = glas_mat(), farb_mat('wz_httschwarz', '#2c2624', '#3a302c', .38, 120., .2), farb_mat('wz_httterra', '#b17255', '#9a5d45', .75, 130., .5), farb_mat('wz_htgranit', '#8d877d', '#6f6a62', .9, 120., .8), matt('gold', '#c9a24a', .3), farb_mat('wz_htblei', '#8b9296', '#6d757a', .45), matt('nische', '#5d2c22', .95); weg = reihen_mat('wz_htpflaster', '#a39a8b', '#857d70', '#5d564c', .0030, .0030, None)
    pf = farb_mat('wz_htweg', '#a99f8e', '#8d8372', .95, 260., 1.); z = polster(b, .098, .064, .0035, gras_mat(), 9, halme=2600, mh=halm_mat(), frei=lambda x, y: (np.abs(x) < .0135) | (np.hypot(np.abs(x) - X * s_, y) < .031) | ((np.abs(x) < .05) & (np.abs(y) < .023)), flach=.90, hh=.0034); b.box((.024, .1235, .010), (0, 0, -.0008), pf, .0008)
    for q in (-1, 1): b.box((.0012, .1235, .010), (q * .0126, 0, -.0002), gr, .0003)
    with b.an((0, 0, .0034), 0, s_):
        def band(x, z0, h, N=36, mitte=True):          # Terrakottafries zwischen glasierten Schichten
            for q in (z0 - .22, z0 + h + .22): b.dreh([(R - .1, q - .16), (R + .17, q - .14), (R + .17, q + .14), (R - .1, q + .16)], (x, 0, 0), dk, 64)
            b.dreh([(R + .04, z0 - .1), (R + .04, z0 + h + .1)], (x, 0, 0), te, 64)
            for j in range(N):
                with b.an((x, 0, z0 + h / 2), TAU * j / N): b.box((h * .74, .16, h * .74), (0, -R - .06, 0), (te, zr)[j % 2], .05); b.oktaeder((0, -R - .15, 0), h * .20, dk if j % 2 else te)
        for x in (-X, X):
            b.dreh([(R + .42, -.6), (R + .42, .55), (R + .22, .85), (R, .95)], (x, 0, 0), gr, 64); b.dreh([(R, .5), (R, 19.6)], (x, 0, 0), zr, 72); band(x, 5.0, 1.15); band(x, 10.2, 1.15); band(x, 15.2, .95)
            for zo, h, w, N in ((1.6, 2.6, .55, 10), (6.7, 3.0, 1.25, 18), (11.9, 2.8, 1.25, 18), (16.6, 2.3, 1.05, 20)):
                for j in range(N):
                    with b.an((x, 0, zo), TAU * (j + .5) / N):
                        with b.an((0, -R + .03, 0)):
                            hell = (j * 7 + int(zo)) % 3 == 0 and w > .6; fenster(b, w, h, zr if w > .6 else gr, gl if hell or w < .6 else hz, .26, .26, .62, 1 if w > 1 else 0, False, 4)
            b.dreh([(R - .1, 19.1), (R + .22, 19.2), (R + .22, 19.5), (R + .62, 20.05), (R + .62, 20.45), (R - .2, 20.6)], (x, 0, 0), zr, 64)
            for j in range(44):
                with b.an((x, 0, 19.62), TAU * j / 44): b.box((.36, .55, .60), (0, -R - .28, 0), dk if j % 2 else te)
            b.dreh([(R + .95, 20.30), (R + 1.0, 20.42), (R + .28, 21.15), (R - .45, 22.4), (.34, 34.0)], (x, 0, 0), sf, 72); b.dreh([(R + .80, 20.28), (R + .95, 20.28)], (x, 0, 0), dk, 72); b.dreh([(.62, 33.0), (.50, 33.4), (.40, 34.1), (.62, 34.4), (.62, 34.8), (.2, 35.1), (.14, 36.4), (0, 36.5)], (x, 0, 0), ei, 16); b.kugel((x, 0, 35.5), .40, go, 12, 7); b.box((1.3, .10, .62), (x + .62, 0, 36.2), go)
            for j in range(6):          # Gauben
                w = TAU * (j + .5) / 6; zz = 24.0; rr_ = (R - .45) + (.34 - R + .45) * (zz - 22.4) / 11.6
                with b.an((x, 0, zz), w): b.box((.95, 1.3, 1.1), (0, -rr_ + .25, .1), dk); b.box((.55, .08, .70), (0, -rr_ - .43, .05), gl); b.prisma([(-.72, .62), (.72, .62), (0, 1.55)], -rr_ - .62, -rr_ + 1.1, sw, 'y')
        # Mittelbau mit offener Durchfahrt
        T = 4.35; w = 4.3; ar = bogen(4.7, 6.3, .62, 8, -.6); wand = [(-w, -.6), (-w, 17.4)] + [(w, 17.4), (w, -.6)] + ar
        b.prisma(wand, -T, T, zw, 'y')
        for q in (-1, 1): b.box((1.6, 2 * T + .5, .9), (q * 3.15, 0, .25), gr)
        for q in (0, math.pi):
            with b.an((0, 0, 0), q):
                for i, (e, t) in enumerate(((.0, .10), (.34, .26), (.68, .14), (1.02, .34))): b.rahmen(bogen(4.7 + 2 * e + .68, 6.3 + e + .34, .62, 8), bogen(4.7 + 2 * e, 6.3 + e, .62, 8), -T - t, -T + .02, (te, dk, zw, dk)[i])
                b.box((7.4, .22, .85), (0, -T - .06, 8.95), dk); b.box((7.6, .30, .14), (0, -T - .08, 9.45), te); b.box((7.6, .30, .14), (0, -T - .08, 8.45), te); b.schrift('CONCORDIA DOMI FORIS PAX', .50, go, (0, -T - .17, 8.95), dicke=.08, breite=6.7)
                for z0, h in ((10.2, 1.15), (15.2, .95)):
                    b.box((6.9, .10, h + .2), (0, -T - .02, z0 + h / 2), te); [b.box((6.9, .24, .30), (0, -T - .06, zz), dk) for zz in (z0 - .22, z0 + h + .22)]; n = 7
                    for j in range(n): b.box((h * .74, .2, h * .74), ((j - (n - 1) / 2) * .98, -T - .08, z0 + h / 2), (te, zw)[j % 2], .05); b.oktaeder(((j - (n - 1) / 2) * .98, -T - .19, z0 + h / 2), h * .2, dk if j % 2 else te)
                for j in range(5):
                    with b.an(((j - 2) * 1.42, -T + .03, 11.9)): fenster(b, 1.0, 2.8, zw, gl if j % 2 == 0 else hz, .30, .20, .62, 1, False, 4)
                b.box((8.6, .7, .45), (0, -T - .05, 17.5), dk); [b.box((.36, .5, .5), ((j - 9) * .45, -T - .22, 17.05), te if j % 2 else dk) for j in range(19)]
                # Stufengiebel mit drei Türmchen
                G = [(-w, 17.4), (-w, 19.5), (-3.05, 19.5), (-3.05, 21.4), (-1.75, 21.4), (-1.75, 23.4), (1.75, 23.4), (1.75, 21.4), (3.05, 21.4), (3.05, 19.5), (w, 19.5), (w, 17.4)]; b.prisma(G, -T, -T + .9, zw, 'y')
                for u0, u1, zz in ((-w, -3.05, 19.5), (-3.05, -1.75, 21.4), (-1.75, 1.75, 23.4), (1.75, 3.05, 21.4), (3.05, w, 19.5)): b.box((u1 - u0 + .24, 1.2, .24), ((u0 + u1) / 2, -T + .45, zz + .10), dk)
                for u, zz, h in ((-3.68, 18.0, 1.1), (-2.4, 18.0, 2.9), (-1.0, 18.0, 4.6), (0, 18.0, 4.9), (1.0, 18.0, 4.6), (2.4, 18.0, 2.9), (3.68, 18.0, 1.1)):
                    with b.an((u, -T + .02, zz)): fenster(b, .60, h, zw, hz if abs(u) > .1 else gl, .24, .16, .62, 0, False, 4)
                for u, zz in ((-3.05, 21.4), (0, 23.4), (3.05, 21.4)):
                    k = 1.25 if u == 0 else 1.; b.dreh([(.62 * k, zz - .4), (.62 * k, zz + 1.9 * k)], (u, -T + .45, 0), zw, 8, glatt=False, a0=R8); b.dreh([(.74 * k, zz + 1.75 * k), (.74 * k, zz + 2.0 * k), (.60 * k, zz + 2.05 * k)], (u, -T + .45, 0), dk, 8, glatt=False, a0=R8); b.dreh([(.80 * k, zz + 2.0 * k), (.55 * k, zz + 2.6 * k), (.04, zz + 5.0 * k)], (u, -T + .45, 0), sw, 8, glatt=False, a0=R8); b.kugel((u, -T + .45, zz + 5.05 * k), .16, go, 8, 5)
                    for j in range(8):
                        with b.an((u, -T + .45, zz + .5), TAU * j / 8): b.box((.20 * k, .05, 1.0 * k), (0, -.62 * k * math.cos(R8), .3 * k), gl)
        b.prisma([(-3.7, 17.3), (3.7, 17.3), (0, 22.2)], -T + .9, T - .9, sw, 'y')
    o = b.fertig(); return glaetten(o, 32.)

# =====================================================================  Kölner Dom (0,36 hoch, 0,147 breit an den Türmen, 0,18 am Querhaus, 0,27 tief)
def dom():
    """Westfassade nach −y, Mitte des Grundrisses im Ursprung"""
    s_ = .36 / 159.; b = W('dom'); st = stein_mat('wz_dom', '#b3a68d', '#8b816f', '#4c4740'); hl = stein_mat('wz_domhell', '#c6b99f', '#a49882', '#6a6255'); gl = farb_mat('wz_domglas', '#20262c', '#2e3438', .22, 200., .1, coat=.6); da = reihen_mat('wz_domdach', '#5f6a68', '#4d5857', '#333b3b', .0046, .0060, None, True, .48, '#87918b', .35, 30., .0008); pl = reihen_mat('wz_domplatte', '#b7b0a3', '#a19a8d', '#7d766a', .0072, .0110, fb=.05, boden=True, tief=.0003); be = farb_mat('wz_beton', '#a8a297', '#8d877c', .9, 70., .3); tu = farb_mat('wz_domtuer', '#4a3626', '#5d4632', .6, 120., .4); go = matt('gold', '#c9a24a', .3)
    with b.an((0, 0, 0), 0, s_):
        b.box((70, 126, 7), (0, 0, -2.6), be, .25); b.box((69.2, 125.2, .1), (0, 0, .92), pl); b.box((66, 122, 1.0), (0, 0, 1.2), be, .2); b.box((65.2, 121.2, .1), (0, 0, 1.70), pl)
        for i in range(3): b.box((56 - i * 2.4, 4.4 - i * 1.2, .5), (0, -57.4 + i * .6, 1.75 + i * .42), hl, .1)
    Y0 = -5.
    with b.an((0, Y0 * s_, 1.6 * s_), 0, s_):
        # ---- zwei Westtürme: drei quadratische Geschosse, Achteck, durchbrochener Helm
        for sx in (-1, 1):
            X, Y = sx * 18.2, -39.0
            for z0, z1, a, aussen in ((-1, 21.5, 11.4, 1), (21.5, 44, 10.9, 2), (44, 71, 10.1, 3)):
                b.box((2 * a, 2 * a, z1 - z0), (X, Y, (z0 + z1) / 2), st); b.box((2 * a + 1.5, 2 * a + 1.5, .8), (X, Y, z1 - .4), hl); b.box((2 * a + .9, 2 * a + .9, .5), (X, Y, z1 - 2.3), st)
                for r in range(4):
                    if aussen < 3 and ((sx < 0 and r == 1) or (sx > 0 and r == 3) or r == 2): continue
                    with b.an((X, Y, 0), r * math.pi / 2):
                        for u in (-1, 1):
                            with b.an((u * a * .47, -a, 0)):
                                if aussen > 1: H = z1 - z0 - 5.2; fenster(b, a * .52, H, hl, gl, .9, .55, 1.1, 2, True, 5, z0 + 1.6); wimperg(b, a * .74, z0 + H - 2.2, z1 + 2.6, st, 1.5, .42, 4, .36)
                                elif r: fenster(b, 5.6, 15., hl, gl, .8, .5, 1.1, 2, True, 5, 3.0); wimperg(b, 7.4, 15.2, 24., st, 1.3, .42, 4, .36)
                        for u in (-.24, .24, -.70, .70): b.box((.34, .5, z1 - z0 - 1), (u * a * 1., -a - .2, (z0 + z1) / 2), st)
                        # Brüstung mit kleinen Bögen
                        b.box((2 * a, .35, .35), (0, -a - .55, z1 + 1.55), hl); [b.box((.26, .30, 1.5), (u, -a - .55, z1 + .7), st) for u in np.linspace(-a, a, 17)]
                        # Strebepfeiler an den Ecken und in der Mitte, zweifach abgetreppt mit Fialen
                        for u, w in ((-a + .9, 2.5), (a - .9, 2.5), (0, 1.9)): h1 = z0 + (z1 - z0) * .60; b.box((w, 3.2, h1 - z0), (u, -a - .8, (z0 + h1) / 2), st); b.box((w * 1.08, 3.5, .45), (u, -a - .8, h1), hl); fiale(b, u, -a - 1.5, h1, w * .55, 10., st, 3); b.box((w * .82, 1.9, z1 - h1), (u, -a - .5, (h1 + z1) / 2), st); fiale(b, u, -a - .8, z1, w * .52, 8.5, hl if w < 2 else st, 3)
            for cx in (-1, 1):
                for cy in (-1, 1): x, y = X + cx * 8.3, Y + cy * 8.3; b.dreh([(1.75, 71), (1.75, 84), (2.0, 84.2), (2.0, 84.8), (1.5, 85)], (x, y, 0), st, 8, glatt=False, a0=R8); [fiale(b, x + 1.75 * math.cos(q), y + 1.75 * math.sin(q), 80, .62, 8., st, 2) for q in (.785, 2.356, 3.927, 5.498)]; b.pyramide(1.55, 85, 97.5, st, 8, (x, y)); [b.oktaeder((x + (1.6 * (1 - q) + .22) * math.cos(w * math.pi / 4), y + (1.6 * (1 - q) + .22) * math.sin(w * math.pi / 4), 85 + 12.5 * q), .24, hl) for q in (.2, .4, .6, .8) for w in range(0, 8, 2)]; b.oktaeder((x, y, 97.6), .55, hl, .4)
            A = 7.3; c8 = math.cos(R8); b.dreh([((A - .7) / c8, 70), ((A - .7) / c8, 99)], (X, Y, 0), st, 8, glatt=False, a0=R8); b.dreh([(A / c8 + .3, 98.2), (A / c8 + .7, 98.6), (A / c8 + .7, 99.3), (5.5, 99.3)], (X, Y, 0), hl, 8, glatt=False, a0=R8)
            for j in range(8):
                w = j * math.pi / 4
                with b.an((X, Y, 0), w):
                    with b.an((0, -A + .7, 0)): fenster(b, 3.5, 23., hl, gl, .8, .45, 1.2, 1, True, 5, 72.6); b.box((3.6, .4, .4), (0, -.25, 83), hl)
                    with b.an((0, -A, 0)): wimperg(b, 5.6, 93.5, 107., st, .7, .45, 5, .36)
                with b.an((X, Y, 0), w + R8): b.box((1.25, 1.5, 28.), (0, -A / c8, 85), st); fiale(b, 0, -A / c8 - .15, 97, .95, 11.5, st, 3)
            # Helm: acht Rippen mit Krabben, Ringe, Kreise und Pässe dazwischen
            zu, zo, ru = 99., 152., 6.7 / c8; r_ = lambda z: ru + (.55 - ru) * ((z - zu) / (zo - zu)) ** .96
            for j in range(8):
                w = j * math.pi / 4 + R8; c, q = math.cos(w), math.sin(w); Z = np.linspace(zu, zo, 9)
                for z0, z1 in zip(Z, Z[1:]): b.stab((X + r_(z0) * c, Y + r_(z0) * q, z0), (X + r_(z1) * c, Y + r_(z1) * q, z1 + .05), .95 - .45 * (z0 - zu) / (zo - zu), st)
                for z in np.arange(zu + 1.5, zo - 1, 1.9): b.oktaeder((X + (r_(z) + .52) * c, Y + (r_(z) + .52) * q, z), .50 - .18 * (z - zu) / (zo - zu), hl, .42)
            Z = [99.]; [Z.append(Z[-1] + .98 * 2 * r_(Z[-1]) * math.sin(R8) + .4) for _ in range(40) if Z[-1] < 147]
            for z0, z1 in zip(Z, Z[1:]):
                z1 = min(z1, 151.)
                for j in range(8):
                    w = j * math.pi / 4; q0, q1 = r_(z0) * c8, r_(z1) * c8; k = r_(z1) * math.sin(R8)
                    with b.an((X, Y, 0), w):
                        b.stab((-k, -q1, z1), (k, -q1, z1), .36, st, .42)
                        if z0 < 141: zm = (z0 + z1) / 2; qm = (q0 + q1) / 2; rk = min((z1 - z0) / 2, r_(zm) * math.sin(R8)) - .28; b.ring(rk, (0, -qm, zm), st, .19, 14, 4, (0, -1, -(q0 - q1) / (z1 - z0) * -1)); b.stab((-rk, -qm, zm), (rk, -qm, zm), .24, st); b.stab((0, -qm - (q0 - q1) / 2 * (rk / ((z1 - z0) / 2)), zm - rk), (0, -qm + (q0 - q1) / 2 * (rk / ((z1 - z0) / 2)), zm + rk), .24, st)
            b.dreh([(.62, 150.5), (.62, 152.5), (.95, 153), (.45, 153.6), (.40, 156.5), (.15, 159), (0, 159.4)], (X, Y, 0), hl, 8, glatt=False)
            for zz, rr_, k in ((153.9, 1.35, .62), (156.0, .85, .42)): [b.oktaeder((X + rr_ * math.cos(q), Y + rr_ * math.sin(q), zz), k, hl) for q in np.arange(8) * math.pi / 4]
        # ---- Mitte der Westfassade: Portale, großes Fenster, Giebel
        b.box((14.6, 20, 46), (0, -39.5, 22), st); yw = -49.5
        with b.an((0, yw, 0)):
            fenster(b, 8.6, 20.5, hl, gl, 1.0, .7, 1.05, 4, True, 7, 23.0); wimperg(b, 12.4, 40.5, 57.5, st, 1.2, .55, 6, .42); b.box((14, 1.6, .7), (0, -.4, 21.6), hl); b.box((14, .4, .4), (0, -1.0, 23.4), hl); [b.box((.26, .3, 1.5), (u, -1.0, 22.6), st) for u in np.linspace(-6.6, 6.6, 15)]; b.prisma([(-6.2, 45), (6.2, 45), (0, 61)], .2, 1.6, st, 'y'); b.ring(2.1, (0, -.1, 49.2), hl, .32, 20, 5, (0, 1, 0)); b.scheibe([(2.1 * math.cos(q), 49.2 + 2.1 * math.sin(q)) for q in np.arange(20) / 20 * TAU], .12, gl); [b.ring(.72, (.98 * math.cos(q), -.1, 49.2 + .98 * math.sin(q)), hl, .15, 10, 4, (0, 1, 0)) for q in np.arange(5) / 5 * TAU + .31]
            for u in (-6.6, 6.6): fiale(b, u, -.7, 43, 1.2, 15, st, 4)
        for u, w, h, yy in ((0, 5.6, 13.0, yw - 1.0), (-18.2 + 0, 4.6, 10.5, -50.4), (18.2, 4.6, 10.5, -50.4)):
            if u:          # das Seitenportal sitzt zwischen den Strebepfeilern der Türme: Pfeilermitte überbauen
                with b.an((u, yy, 0)): b.box((8.6, 5.4, 16.), (0, -.9, 8), st); yy2 = -3.6
            else:
                with b.an((u, yy, 0)): b.box((11.8, 3.6, 17.), (0, 0, 8.5), st); yy2 = -1.8
            with b.an((u, yy + yy2, 0)):
                for i in range(4): e = 1.0 * i * (w / 5.6); b.rahmen(bogen(w + 2 * e + .85, h + e * 1.1 + .5, 1.05, 7), bogen(w + 2 * e, h + e * 1.1, 1.05, 7), -.25 - .42 * i, .1, (hl, st)[i % 2])
                P = bogen(w, h, 1.05, 7); b.scheibe(P, -.05, st); zt = h * .52
                for q in (-1, 1): b.box((w * .44, .3, zt), (q * w * .235, -.1, zt / 2), tu); b.box((w * .40, .36, .25), (q * w * .235, -.1, zt * .8), go); b.box((w * .40, .36, .25), (q * w * .235, -.1, zt * .3), go)
                b.box((w, .5, .45), (0, -.15, zt + .2), hl); [b.box((.42, .4, 1.15), (q * w * .13, -.15, zt + 1.1), hl) for q in (-2, -1, 0, 1, 2)]; b.box((w * .62, .4, .3), (0, -.15, zt + 2.1), hl); [b.box((.40, .4, 1.0), (q * w * .13, -.15, zt + 2.8), hl) for q in (-1, 0, 1)]
                wimperg(b, w + 6.4 * (w / 5.6), h * .80, h * 1.95, st, 1.9, .55, 6, .42); b.ring(1.05 * w / 5.6, (0, -1.2, h * 1.42), hl, .24, 14, 4, (0, 1, 0)); [fiale(b, q * (w / 2 + 3.6 * w / 5.6), -1.1, h * .35, 1.05, h * .98, st, 3) for q in (-1, 1)]
        # ---- Langhaus, Querhaus, Chor
        yv, ye, yk = -28., 42., 18.; hw, hf = 7.4, 60.5
        b.box((2 * hw, ye - yv, 45), (0, (yv + ye) / 2, 21.5), st); b.prisma([(-hw - .5, 43.6), (hw + .5, 43.6), (0, hf)], yv - 1, ye, da, 'y'); b.box((2 * hw + 1.2, ye - yv, .7), (0, (yv + ye) / 2, 43.4), hl)
        def sued(sx, y, r):          # Joch: Seitenschiff-Fenster, Obergadenfenster
            with b.an((sx * 22.3, y, 0), sx * math.pi / 2): fenster(b, 4.2, 13.5, hl, gl, .7, .45, 1.05, 2, True, 5, 3.4); wimperg(b, 5.8, 15., 23., st, .9, .4, 3, .34)
            with b.an((sx * hw, y, 0), sx * math.pi / 2): fenster(b, 4.5, 16., hl, gl, .7, .45, 1.05, 3, True, 5, 25.5); wimperg(b, 6.0, 39.6, 48.5, st, .9, .4, 4, .34)
        def streben(sx, y):          # Pfeiler mit Fialen und doppelten Strebebögen
            b.box((3.4, 1.7, 26.), (sx * 23.2, y, 12), st); b.box((3.7, 2.0, .5), (sx * 23.2, y, 17), hl); b.box((2.6, 1.6, 8.), (sx * 22.9, y, 29), st); fiale(b, sx * 22.9, y, 33, 1.75, 14.5, st, 4); [fiale(b, sx * 24.2, y + q, 25., .85, 8., hl, 2) for q in (-.45, .45)]
            b.box((1.9, 1.5, 34), (sx * 15., y, 17), st); fiale(b, sx * 15., y, 34, 1.5, 12., st, 4)
            for x0, z0, x1, z1 in ((22.6, 28.5, 15.4, 32.), (22.6, 21.5, 15.4, 25.), (14.6, 34., hw - .2, 40.5), (14.6, 26.5, hw - .2, 33.)):
                n = 7; o_ = [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n + 1)]; u_ = [(x, z - .75 - 2.6 * (1 - math.sqrt(max(0, 1 - (1 - i / n) ** 2)))) for i, (x, z) in enumerate(o_)]; P = [(sx * x, z) for x, z in o_ + u_[::-1]]; b.prisma(P, y - .42, y + .42, st, 'y'); b.stab((sx * x0, y, z0 + .1), (sx * x1, y, z1 + .1), 1.15, hl, .3)
        joche = [-24.4, -17.2, -10.0, -2.8, 4.0]; pf = [-20.8, -13.6, -6.4, .6]; chor = [31.2, 38.2]; cpf = [34.7, 41.5]
        for sx in (-1, 1):
            for y0, y1 in ((-28, 7.8), (27.6, 42)): b.box((15.2, y1 - y0, 21), (sx * 14.9, (y0 + y1) / 2, 9.5), st); b.add([(sx * x, y, z) for y in (y0, y1) for x, z in ((22.9, 19.9), (hw, 24.2), (hw, 19.5), (22.9, 19.5))], [(0, 1, 5, 4), (0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3)], da); b.box((.4, y1 - y0, .35), (sx * 22.7, (y0 + y1) / 2, 21.6), hl); [b.box((.3, .26, 1.5), (sx * 22.7, y, 20.7), st) for y in np.arange(y0 + .5, y1, 1.35)]
            for y in joche + chor: sued(sx, y, 0)
            for y in pf + cpf: streben(sx, y)
            b.box((.4, ye - yv, .35), (sx * (hw + .35), (yv + ye) / 2, 45.6), hl); [b.box((.28, .26, 1.6), (sx * (hw + .35), y, 44.7), st) for y in np.arange(yv + .5, ye, 1.3) if abs(y - yk) > 8]
        # Querhaus
        xq = 36.; b.box((2 * xq, 14.8, 45), (0, yk, 21.5), st); b.prisma([(yk - 7.9, 43.6), (yk + 7.9, 43.6), (yk, hf)], -xq + .8, xq - .8, da, 'x'); b.box((2 * xq + .4, 16, .7), (0, yk, 43.4), hl)
        for q in (0, math.pi):
            with b.an((0, yk, 0), q + math.pi / 2):
                with b.an((0, -xq, 0)):
                    fenster(b, 8.4, 24.5, hl, gl, 1., .65, 1.05, 4, True, 7, 17.0); wimperg(b, 11.8, 38.5, 52.5, st, 1.3, .5, 6, .42); b.prisma([(-7.6, 44), (7.6, 44), (0, 62.5)], .1, 1.5, st, 'y'); b.box((14, .4, .4), (0, -1.0, 16.4), hl); [b.box((.26, .3, 1.5), (u, -1.0, 15.6), st) for u in np.linspace(-6.6, 6.6, 15)]; b.box((14.4, 1.6, .7), (0, -.4, 14.6), hl)
                    for w in np.linspace(.12, .88, 6): [b.oktaeder((e * 7.7 * (1 - w), .8, 44 + 18.8 * w), .42, hl) for e in (-1, 1)]
                    fiale(b, 0, .7, 61.5, .9, 7, hl, 2); fenster(b, 3.2, 9.0, hl, tu, .8, .5, 1.05, 1, False, 5, .2); wimperg(b, 6.6, 7.6, 15.6, st, 1.3, .45, 4, .36)
                    for u in (-4.9, 4.9):
                        with b.an((u, 0, 0)): fenster(b, 1.9, 7.4, hl, gl, .6, .4, 1.05, 1, False, 4, .8)
                    for u in (-7.3, 7.3): b.box((2.5, 3.4, 30), (u, -.6, 14), st); b.box((2.8, 3.8, .5), (u, -.6, 29), hl); b.box((2.1, 2.4, 16), (u, -.2, 36), st); fiale(b, u, -1.4, 29, 1.3, 12, st, 3); fiale(b, u, -.2, 44, 1.8, 17, st, 4)
                for e in (-1, 1):          # Fenster an den Längsseiten
                    for v in (-31.0, -26.6):
                        with b.an((e * 7.4, v, 0), e * math.pi / 2): fenster(b, 3.0, 17., hl, gl, .6, .42, 1.05, 1, True, 5, 25.); wimperg(b, 4.0, 39.8, 47.5, st, .8, .36, 3, .32); fenster(b, 3.0, 15., hl, gl, .6, .42, 1.05, 1, True, 5, 4.)
                    b.box((1.6, 1.5, 44), (e * 7.6, -28.8, 21), st); fiale(b, e * 7.8, -28.8, 43, 1.2, 9, st, 3)
        # Chorhaupt mit Kapellenkranz
        n = 7; W_ = [math.pi * (i / n) for i in range(n + 1)]
        def halb(r0, z0, r1, z1, m, y=ye): b.add([(r * math.cos(w), y + r * math.sin(w), z) for r, z in ((r0, z0), (r1, z1)) for w in W_], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m)
        halb(22.3, -1, 22.3, 18, st); halb(22.9, 18, 22.9, 18.8, hl); halb(22.3, 18, 22.9, 18, hl); halb(22.9, 18.8, hw, 24.2, da); halb(hw, 20, hw, 43.2, st); halb(hw + .6, 43.0, hw + .6, 43.8, hl); halb(hw, 43, hw + .6, 43., hl); halb(hw + .6, 43.8, .05, hf, da)
        for i in range(n):
            w = (W_[i] + W_[i + 1]) / 2 + math.pi / 2; c = math.cos(math.pi / n / 2)
            with b.an((0, ye, 0), w): 
                with b.an((0, -22.3 * c, 0)): fenster(b, 4.6, 11.5, hl, gl, .7, .45, 1.05, 2, True, 5, 3.); wimperg(b, 6.2, 13., 21.5, st, 1., .4, 4, .34)
                with b.an((0, -hw * c, 0)): fenster(b, 2.0, 16., hl, gl, .5, .35, 1.1, 1, False, 5, 25.5); wimperg(b, 2.9, 40.5, 47.5, st, .7, .32, 3, .28)
        for i in range(1, n):
            w = W_[i]
            with b.an((0, ye, 0), w - 0):
                b.box((3.2, 1.6, 25), (22.9, 0, 11.5), st); b.box((2.2, 1.5, 8), (22.6, 0, 28), st); fiale(b, 22.6, 0, 32, 1.6, 13, st, 4)
                for x0, z0, x1, z1 in ((22.0, 29., hw - .1, 39.5), (22.0, 23., hw - .1, 32.5)): m_ = 8; o_ = [(x0 + (x1 - x0) * k / m_, z0 + (z1 - z0) * k / m_) for k in range(m_ + 1)]; u_ = [(x, z - .75 - 3.2 * (1 - math.sqrt(max(0, 1 - (1 - k / m_) ** 2)))) for k, (x, z) in enumerate(o_)]; b.prisma(o_ + u_[::-1], -.42, .42, st, 'y'); b.stab((x0, 0, z0 + .1), (x1, 0, z1 + .1), 1.1, hl, .3)
                fiale(b, hw + .3, 0, 43, .8, 7, hl, 2)
        # Dachreiter über der Vierung, Firstkamm
        ble = farb_mat('wz_domblei', '#6d7775', '#525c5b', .5, 90., .3); b.dreh([(3.6, 55), (3.3, 62), (3.3, 72), (3.9, 72.3), (3.9, 73), (2.6, 73.2)], (0, yk, 0), ble, 8, glatt=False, a0=R8)
        for j in range(8):
            with b.an((0, yk, 0), j * math.pi / 4):
                with b.an((0, -3.3 * c8, 0)): fenster(b, 1.5, 8.6, ble, gl, .35, .22, 1.1, 0, False, 4, 62.6); wimperg(b, 2.7, 71, 77.5, ble, .4, .25, 3, .26)
            with b.an((0, yk, 0), j * math.pi / 4 + R8): fiale(b, 0, -3.5, 66, .6, 11, ble, 2)
        b.dreh([(2.7, 73), (.18, 104), (.18, 106)], (0, yk, 0), ble, 8, glatt=False, a0=R8); [b.oktaeder((r * math.cos(w), yk + r * math.sin(w), z), .30, ble) for z in np.arange(76, 102, 3.2) for r in (2.7 * (1 - (z - 73) / 33) + .2,) for w in np.arange(8) * math.pi / 4 + R8]; b.kugel((0, yk, 106.2), .55, go, 8, 5); b.stab((0, yk, 106), (0, yk, 110), .22, go); b.stab((-.9, yk, 108.6), (.9, yk, 108.6), .22, go)
        for y in np.arange(yv, ye, 1.7):
            if abs(y - yk) > 4: b.oktaeder((0, y, hf + .35), .34, ble, .62)
        for x in np.arange(-xq + 2.5, xq - 2, 1.7):
            if abs(x) > 4: b.oktaeder((x, yk, hf + .35), .34, ble, .62)
    return b.fertig()

# =====================================================================  Holländerwindmühle (0,30 hoch, Flügelkreis 0,216)
def muehle():
    """(objekt, fluegel): fluegel dreht sich um seine y-Achse (gegen den Uhrzeigersinn von vorn = rotation_euler.y wächst negativ)"""
    s_ = .30 / 24.75; b = W('muehle'); c8 = math.cos(R8); zi = reihen_mat('wz_mklinker', '#9c5d49', '#80493a', '#b0a08c', .0024, .0062, fl=.25, tief=.0004); re = reet_mat(); ws = matt('mweiss', '#ece6d6', .55); gr = farb_mat('wz_mgruen', '#2e5b48', '#274c3d', .5, 90., .15); gl = glas_mat(); ho = farb_mat('wz_mholz', '#8a6a48', '#785a3c', .8, 140., .22); dl = reihen_mat('wz_mdielen', '#9a7a56', '#846645', '#4a3826', .0100, .0022, fl=.2, tief=.0003); ei = farb_mat('wz_lteisen', '#3a4046', '#4a5157', .45); st = matt('ltsockel', '#8f8a80', .9); gk = 4.9
    z = polster(b, .098, .088, .006, gras_mat(), 6, halme=2400, mh=halm_mat(), frei=lambda x, y: (np.hypot(x, y) < .062) | ((np.abs(x) < .013) & (y < 0)), flach=.78, hh=.0036); b.box((.022, .032, .010), (0, -.071, .0014), farb_mat('wz_weg', '#b9a27c', '#a28c68', .95, 90., .8), .0012)
    with b.an((0, 0, .0052), 0, s_):
        b.dreh([(5.15 / c8, -.8), (5.15 / c8, .35), (4.9 / c8, .5)], (0, 0, 0), st, 8, glatt=False, a0=R8); b.dreh([(4.75 / c8, .3), (4.45 / c8, gk)], (0, 0, 0), zi, 8, glatt=False, a0=R8)
        for j in range(8):
            with b.an((0, 0, 0), j * math.pi / 4):
                with b.an((0, -4.79, 0), rot=(-math.atan(.30 / 4.6), 0, 0)):
                    if j in (0, 4): fenster(b, 2.1, 3.3, ws, gr, .20, .22, .5, 0, False, 6, .35); b.box((.07, .12, 3.1), (0, -.06, 1.9), ei); [b.box((.8, .14, .09), (q * .52, -.05, zz), ei) for q in (-1, 1) for zz in (1.0, 2.6)]
                    else: fenster(b, 1.0, 1.75, ws, gl, .16, .18, .5, 1, False, 5, 1.55); b.box((1.0, .16, .08), (0, -.08, 2.4), ws)
        # Galerie
        b.dreh([(4.2 / c8, gk - .10), (6.35 / c8, gk - .10), (6.35 / c8, gk + .10), (3.9 / c8, gk + .10)], (0, 0, 0), dl, 8, glatt=False, a0=R8)
        for j in range(8):
            w = j * math.pi / 4 + R8; c, q = math.cos(w), math.sin(w); f = 1 / c8; w2 = w + math.pi / 4; c2, q2 = math.cos(w2), math.sin(w2); R = 6.22 * f
            for t in (0, .5): x, y = (1 - t) * c + t * c2, (1 - t) * q + t * q2; b.stab((x * 4.62 * f, y * 4.62 * f, 2.75), (x * 6.05 * f, y * 6.05 * f, gk - .15), .20, ho); b.stab((x * 4.4 * f, y * 4.4 * f, gk - .22), (x * 6.3 * f, y * 6.3 * f, gk - .22), .20, ho, .22)
            for t in np.arange(4) / 4: x, y = R * ((1 - t) * c + t * c2), R * ((1 - t) * q + t * q2); b.box((.13, .13, 1.0), (x, y, gk + .55), ws)
            for zz, d in ((1.05, .13), (.70, .075), (.38, .075)): b.stab((R * c, R * q, gk + zz), (R * c2, R * q2, gk + zz), d, ws, d)
        # Achtkant in Reet mit hellen Eckbrettern
        P = [(4.30, gk + .10), (3.92, 6.6), (3.55, 8.4), (3.24, 10.2), (2.98, 12.0), (2.82, 13.6)]; b.dreh([(r / c8, zz) for r, zz in P], (0, 0, 0), re, 8, glatt=False, a0=R8)
        for j in range(8):
            w = j * math.pi / 4 + R8
            for (r0, z0), (r1, z1) in zip(P, P[1:]): b.stab((r0 / c8 * math.cos(w), r0 / c8 * math.sin(w), z0), (r1 / c8 * math.cos(w), r1 / c8 * math.sin(w), z1), .17, ho)
            with b.an((0, 0, 0), j * math.pi / 4):
                if j in (0, 4): b.box((1.25, .5, 2.05), (0, -4.0, gk + 1.1), ws); b.box((.95, .5, 1.80), (0, -4.06, gk + 1.0), gr); b.box((.06, .54, 1.8), (0, -4.06, gk + 1.0), ei)
                for zz, r in ((8.7, 3.50), (11.4, 3.07)):
                    if j % 2 == 0: b.box((.98, .62, 1.10), (0, -r + .05, zz), ws); b.box((.74, .64, .86), (0, -r + .02, zz), gl); b.box((.07, .68, .86), (0, -r + .02, zz), ws); b.box((.74, .68, .07), (0, -r + .02, zz + .1), ws); b.add([(u, -r + y, zz + h) for u in (-.72, .72) for y, h in ((-.40, .54), (.18, 1.0), (.18, .54))], [(0, 1, 4, 3), (0, 2, 1), (3, 4, 5), (0, 3, 5, 2)], re)
        # Haube: geschwungene Reetkappe auf Drehkranz
        b.dreh([(2.95, 13.45), (3.22, 13.5), (3.22, 13.95), (2.9, 14.0)], (0, 0, 0), gr, 48); b.dreh([(3.26, 13.62), (3.32, 13.66), (3.32, 13.78), (3.26, 13.82)], (0, 0, 0), ws, 48)
        S = [(-3.35, 2.05, 3.0), (-2.6, 2.62, 3.32), (-1.4, 3.02, 3.62), (0, 3.18, 3.70), (1.3, 3.05, 3.45), (2.5, 2.62, 2.92), (3.4, 1.85, 2.15), (3.95, .85, 1.2)]; n = 18; V = []
        for y, w, h in S: a = np.linspace(0, math.pi, n + 1); V += [(w * math.copysign(abs(math.cos(q)) ** .80, math.cos(q)), y, 13.9 + h * math.sin(q) ** .92) for q in a]
        b.add(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(S) - 1) for i in range(n)], re, True); b.add(V[-n - 1:], [tuple(range(n + 1))], re)
        fr = [(x * .97, 13.9 + (zz - 13.9) * .97) for x, _, zz in V[:n + 1]]; b.prisma(fr, -3.38, -3.10, gr, 'y'); b.rahmen([(x * 1.0, zz + .0) for x, _, zz in V[:n + 1]], [(x * .86, 13.9 + (zz - 13.9) * .90) for x, _, zz in V[:n + 1]], -3.52, -3.3, ws); b.box((4.1, .22, .26), (0, -3.42, 14.0), ws); [b.box((.05, .06, 2.0), (u, -3.40, 15.0), ei) for u in (-1.2, -.6, .6, 1.2)]
        # Windrose hinten
        for u in (-1, 1): b.stab((u * 1.1, 3.0, 15.2), (u * .35, 5.6, 17.6), .20, ws); b.stab((u * .9, 3.6, 14.3), (u * .35, 5.6, 17.4), .16, ws)
        b.stab((0, 2.2, 14.1), (0, 5.4, 14.1), .26, ho); b.stab((0, 5.3, 14.1), (0, 5.6, 17.4), .18, ws); b.zyl((-.55, 5.65, 17.6), (.95, 5.65, 17.6), .10, ei, 8); b.zyl((.70, 5.65, 17.6), (.98, 5.65, 17.6), .26, gr, 12)
        for j in range(8):
            w = j * math.pi / 4
            with b.an((.84, 5.65, 17.6), rot=(w, 0, 0)): b.stab((0, 0, .15), (0, 0, 1.6), .07, ws); b.add([(-.10, -.12, .55), (.10, .12, .55), (.16, .30, 1.62), (-.16, -.30, 1.62)], [(0, 1, 2, 3)], (ws, gr)[j % 2])
        # Mehlsäcke und Karre neben der Tür
        sa = farb_mat('wz_sack', '#cbb489', '#b59d72', .95, 260., .9)
        for x, y, q, a in ((2.0, -5.75, 1.0, .2), (2.75, -5.6, .9, 1.4), (2.4, -5.65, .8, .7)): zz = 0 if q > .85 else .95; b.kugel((x, y, zz + .42 * q), .40 * q, sa, 10, 7, (1, .8, 1.15)); b.zyl((x, y, zz + .84 * q), (x + .05, y, zz + 1.06 * q), .13 * q, sa, 7, .20 * q)
    o = b.fertig(); glaetten(o, 28.)
    # Flügelkreuz
    hub = 15.75; ax = empty('muehle_achse', (0, -4.55 * s_, .0052 + hub * s_)); ax.rotation_euler = (-math.radians(5.5), 0, 0); parent(ax, o); a = W('muehle_welle'); a.zyl((0, .55 * s_, 0), (0, 2.6 * s_, 0), .30 * s_, ei, 16); parent(a.fertig(), ax); f = W('muehle_fluegel'); R = 9.0
    with f.an((0, 0, 0), 0, s_):
        f.box((.86, .80, .86), (0, 0, 0), ei, .08); f.zyl((0, -.40, 0), (0, -.62, 0), .30, ei, 16, .20); f.kugel((0, -.60, 0), .20, matt('gold', '#c9a24a', .3), 10, 6)
        for j in range(4):
            y0 = -.17 if j % 2 == 0 else .17
            with f.an((0, y0, 0), rot=(0, j * math.pi / 2, 0)):
                pi_ = lambda r: math.radians(21 - 15 * (r - 1.6) / (R - 1.6)); P_ = lambda r, u: (u * math.cos(pi_(r)), -u * math.sin(pi_(r)) - .16, r)
                f.stab((0, 0, 0), (0, 0, R * .55), .36, gr, .34); f.stab((0, 0, R * .55), (0, 0, R), .29, gr, .27)
                rs = np.linspace(1.7, R - .08, 21)
                for r in rs: f.stab(P_(r, -.52), P_(r, 1.72), .085, ws, .085)
                for u, d in ((1.72, .11), (1.16, .075), (.60, .075), (-.52, .10)): [f.stab(P_(r0, u), P_(r1, u), d, ws, d) for r0, r1 in zip(rs, rs[1:])]
                tuch = farb_mat('wz_segel', '#e4d8bd', '#cfc0a0', .9, 180., .5)          # innen aufgerolltes Segeltuch entlang der Rute
                f.zug([(P_(r, .30)[0], P_(r, .30)[1] - .10, r) for r in np.linspace(2.2, 7.6, 9)], [.10, .15, .17, .16, .17, .15, .16, .14, .08], tuch, 8)
    fl = f.fertig(); parent(fl, ax); fl.rotation_euler = (0, .35, 0); return o, fl

# =====================================================================  Bremer Stadtmusikanten (0,24 hoch, Sockel 0,150 × 0,074)
def _oberflaeche(f, lo, hi, h):
    """Netz der Nullfläche von f(x, y, z) (innen negativ), Oberflächennetz mit Vierecken"""
    ax = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]; G = np.meshgrid(*ax, indexing='ij'); S = f(*G).astype(np.float32); I = S < 0; nx, ny, nz = S.shape; c = np.zeros((nx - 1, ny - 1, nz - 1), int)
    E = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; s_ = lambda A, e: A[e[0]:nx - 1 + e[0], e[1]:ny - 1 + e[1], e[2]:nz - 1 + e[2]]
    for e in E: c += s_(I, e)
    akt = (c > 0) & (c < 8); idx = -np.ones(akt.shape, int); n = int(akt.sum()); idx[akt] = np.arange(n); P = np.zeros((n, 3)); W_ = np.zeros(n)
    for e in E:
        for d in range(3):
            if e[d]: continue
            q = list(e); q[d] = 1; a, b_ = s_(S, e)[akt], s_(S, q)[akt]; w = (a < 0) != (b_ < 0); t = np.where(w, a / np.where(w, a - b_, 1), 0); p = np.tile(np.array(e, float), (n, 1)); p[:, d] += t; P += p * w[:, None]; W_ += w
    V = P / W_[:, None] + np.argwhere(akt); V = V * h + np.array([a[0] for a in ax]); F = []
    for d in range(3):          # Kanten in Richtung d mit Vorzeichenwechsel → Viereck aus den vier Nachbarzellen
        u, v = (d + 1) % 3, (d + 2) % 3; a = np.take(I, np.arange(S.shape[d] - 1), d); b_ = np.take(I, np.arange(1, S.shape[d]), d); w = a != b_; q = np.argwhere(w); q = q[(q[:, u] > 0) & (q[:, v] > 0) & (q[:, u] < S.shape[u] - 1) & (q[:, v] < S.shape[v] - 1)]; vz = a[tuple(q.T)]
        def zelle(du, dv): r = q.copy(); r[:, u] -= du; r[:, v] -= dv; return idx[tuple(r.T)]
        R_ = np.stack([zelle(1, 1), zelle(0, 1), zelle(0, 0), zelle(1, 0)], 1); R_[~vz] = R_[~vz][:, ::-1]; F.append(R_)
    return V, np.concatenate(F)
def _kap(p, q, r0, r1, fy=1.):
    """Kegelkapsel von p nach q; fy > 1 flacht quer (y) ab"""
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = d @ d
    def f(X, Y, Z): t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1] + (Z - p[2]) * d[2]) / L, 0, 1) if L > 0 else 0.; return np.sqrt((X - p[0] - t * d[0]) ** 2 + ((Y - p[1] - t * d[1]) * fy) ** 2 + (Z - p[2] - t * d[2]) ** 2) - (r0 + (r1 - r0) * t)
    return f, np.minimum(p, q) - max(r0, r1) - .8, np.maximum(p, q) + max(r0, r1) + .8
def _zugk(P, R_, fy=1., n=4):
    """Kapselkette auf einer weichen Kurve durch die Punkte"""
    if len(P) > 2:
        A = np.concatenate([np.array(P, float), np.array(R_, float)[:, None]], 1); A = np.concatenate([[2 * A[0] - A[1]], A, [2 * A[-1] - A[-2]]]); B_ = []
        for a, b, c, d in zip(A, A[1:], A[2:], A[3:]): B_ += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(n) / n]
        B_ = np.array(B_ + [A[-2]]); P, R_ = B_[:, :3], np.maximum(B_[:, 3], .02)
    return [_kap(p, q, r0, r1, fy) for p, q, r0, r1 in zip(P, P[1:], R_, R_[1:])]
def _tier(T, k=.35):
    """weich verschmolzene Kapseln"""
    def f(X, Y, Z):
        S = None
        for g, lo, hi in T:
            D_ = g(X, Y, Z)
            if S is None: S = D_
            else: h = np.clip(.5 + .5 * (S - D_) / k, 0, 1); S = S + (D_ - S) * h - k * h * (1 - h)
        return S
    lo = np.min([a for _, a, _ in T], 0); hi = np.max([a for _, _, a in T], 0); return f, lo, hi
def bronze_mat():
    """dunkel patinierte Bronze; Eigenschaft blank = von Händen goldglänzend poliert"""
    def f(nt, b):
        k = K(nt); L = nt.links; g = _rau(nt, _map(nt, (1, 1, 1)), 45., 5, .34, .68); fe = _rau(nt, _map(nt, (1, 1, 1)), 300., 4, .3, .7); st = _rau(nt, _map(nt, (1, 1, .2)), 130., 4, .50, .78); a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'blank'; bl = a.outputs['Fac']
        c = k.mix(g, '#77624a', '#544636'); c = k.mix(k.m('MULTIPLY', st, .38), c, '#6f8d7c'); c = k.mix(bl, c, '#c9a05c'); L.new(c, b.inputs['Base Color']); b.inputs['Metallic'].default_value = .92; r = k.m('ADD', k.glatt(g, 0., 1., .34, .48), k.m('MULTIPLY', st, .16)); L.new(k.m('SUBTRACT', r, k.m('MULTIPLY', bl, .14)), b.inputs['Roughness']); L.new(_bump(nt, fe, .35, .0008), b.inputs['Normal'])
    return G_('wz_bronze', f)
def stadtmusikanten(h=.105):
    """Esel, Hund, Katze und Hahn blicken nach +x"""
    s_ = .01; b = W('stadtmusikanten'); br = bronze_mat(); st = stein_mat('wz_sockelstein', '#cfc4ad', '#b9ae98', '#8f8571', .0400, .0800); pl = farb_mat('wz_beton', '#a8a297', '#8d877c', .9, 70., .7); z0 = 4.6
    with b.an((0, 0, 0), 0, s_):
        b.box((17.4, 9.6, 1.7), (0, 0, -.55), pl, .10); b.box((14.8, 7.2, .7), (0, 0, .65), st, .12); b.box((13.4, 5.6, 2.9), (0, 0, 2.4), st, .10); b.box((14.0, 6.2, .45), (0, 0, 1.15), st, .14); b.box((13.9, 6.1, .75), (0, 0, 4.0), st, .16); b.box((13.0, 5.2, .30), (0, 0, 4.45), br, .08); b.schrift('BREMER STADTMUSIKANTEN', .62, br, (0, -2.78, 2.65), dicke=.10, breite=10.6)
    E = ([_kap((-3.0, 0, 6.75), (2.3, 0, 6.85), 1.50, 1.42, 1.12), _kap((-3.1, 0, 6.9), (-3.4, 0, 6.3), 1.55, 1.25, 1.1), _kap((-.6, 0, 6.35), (.4, 0, 6.35), 1.45, 1.45, 1.05), _kap((2.4, 0, 7.0), (2.7, 0, 6.2), 1.35, 1.15, 1.1), *_zugk([(2.6, 0, 7.5), (3.7, 0, 9.0), (4.5, 0, 10.3)], [1.20, .92, .72], 1.35), *_zugk([(4.5, 0, 10.5), (5.5, 0, 9.9), (6.5, 0, 9.0)], [.80, .66, .48], 1.1), _kap((6.5, 0, 8.95), (6.75, 0, 8.72), .52, .46), _kap((5.0, 0, 9.75), (5.3, 0, 9.55), .72, .6, 1.2)])
    def beine(vx, hx, y, zt, zu, r, v1=0., v2=0.):          # vorn gerade, hinten mit Sprunggelenk
        T = []
        for q in (-1, 1): d = .35 * q * (zt - zu) / 6; T += _zugk([(vx, q * y * .75, zt), (vx + .10 + d * v1, q * y, zu + (zt - zu) * .50), (vx + .02 + d * v1, q * y, zu + (zt - zu) * .15), (vx + .18 * r / .4 + d * v1, q * y, zu + r * .75)], [r * 1.9, r * .92, r * .62, r * .92]); T += _zugk([(hx, q * y * .75, zt), (hx - .10 - d * v2, q * y, zu + (zt - zu) * .66), (hx - .22 * (zt - zu) / 1.6 * .55 - d * v2, q * y, zu + (zt - zu) * .44), (hx - .16 * (zt - zu) / 1.6 * .5 - d * v2, q * y, zu + (zt - zu) * .15), (hx - .05 - d * v2, q * y, zu + r * .75)], [r * 2.5, r * 1.55, r * .86, r * .64, r * .92])
        return T
    E = _tier(E + beine(2.7, -3.4, .80, 6.1, 0., .42, .7, 1.), .26); E2 = _tier([_kap((x, y, .04), (x + .06, y, .42), .56, .40, 1.05) for x, y in ((2.98, .8), (2.74, -.8), (-3.80, .8), (-3.50, -.8))] + [_kap((5.42, q * .60, 10.18), (5.48, q * .60, 10.15), .13, .12) for q in (-1, 1)], .03); O_ = _tier([k for q in (-1, 1) for k in _zugk([(4.25, q * .38, 10.9), (3.95, q * .70, 11.8), (4.0, q * .85, 12.7), (4.3, q * .82, 13.15)], [.24, .40, .30, .08], 1.5)], .15); Sch = _tier([*_zugk([(-4.3, 0, 7.4), (-5.1, 0, 6.6), (-5.35, 0, 5.2), (-5.3, 0, 4.2)], [.30, .20, .17, .20]), *_zugk([(-5.32, 0, 4.4), (-5.35, 0, 3.4), (-5.15, 0, 2.6)], [.22, .36, .08])], .2); Mae = _tier(_zugk([(4.25, 0, 11.25), (3.55, 0, 10.35), (2.9, 0, 9.3), (2.2, 0, 8.35)], [.20, .30, .32, .18], 1.6), .15)
    hz = 8.28; hu = lambda x, y, z: (x - .85, y, z + hz)          # Hund auf dem Eselsrücken
    H = ([_kap(hu(-2.2, 0, 2.55), hu(.9, 0, 2.75), .78, .92, 1.15), _kap(hu(.9, 0, 2.7), hu(1.15, 0, 2.3), .95, .75, 1.15), *_zugk([hu(1.2, 0, 3.0), hu(1.9, 0, 3.9), hu(2.15, 0, 4.4)], [.72, .58, .60], 1.1), *_zugk([hu(2.2, 0, 4.55), hu(2.9, 0, 4.42), hu(3.65, 0, 4.18)], [.66, .46, .30], 1.05), _kap(hu(3.6, 0, 4.25), hu(3.75, 0, 4.22), .27, .22)]); H = _tier(H + beine(.20, -3.20, .50, hz + 2.2, hz - .10, .225, .5, .6), .18); H2 = _tier([_kap(hu(3.88, 0, 4.36), hu(3.95, 0, 4.33), .13, .11)] + [_kap(hu(2.75, q * .47, 4.72), hu(2.80, q * .47, 4.70), .085, .08) for q in (-1, 1)], .02); HO = _tier([k for q in (-1, 1) for k in _zugk([hu(2.05, q * .48, 5.0), hu(1.75, q * .72, 4.75), hu(1.65, q * .82, 4.05), hu(1.75, q * .78, 3.65)], [.18, .28, .30, .12], 1.7)], .12); HS = _tier(_zugk([hu(-2.8, 0, 2.8), hu(-3.6, 0, 3.4), hu(-4.0, 0, 4.2), hu(-3.95, 0, 4.9)], [.26, .20, .15, .06]), .12)
    kz = 11.72; ka = lambda x, y, z: (x - .75, y, z + kz)          # Katze auf dem Hunderücken, Katzenbuckel
    K_ = ([*_zugk([ka(-2.2, 0, 1.75), ka(-1.1, 0, 2.15), ka(.2, 0, 1.85)], [.60, .66, .58], 1.15), *_zugk([ka(.3, 0, 2.0), ka(.75, 0, 2.6)], [.50, .44]), _kap(ka(.95, 0, 2.95), ka(1.15, 0, 2.90), .56, .46, .95), _kap(ka(1.35, 0, 2.78), ka(1.55, 0, 2.74), .27, .20)]); K_ = _tier(K_ + beine(-.50, -2.90, .36, kz + 1.5, kz - .02, .155, .4, .5), .13); K2 = _tier([_kap(ka(1.42, q * .27, 3.02), ka(1.45, q * .27, 3.01), .075, .07) for q in (-1, 1)], .02); KO = _tier([_kap(ka(.92, q * .30, 3.25), ka(.88, q * .42, 3.80), .24, .03, 1.) for q in (-1, 1)], .06); KS = _tier(_zugk([ka(-2.6, 0, 1.9), ka(-3.3, 0, 1.9), ka(-3.75, 0, 2.5), ka(-3.6, 0, 3.3), ka(-3.95, 0, 3.9)], [.22, .17, .15, .14, .07]), .10)
    gz = 14.42; ga = lambda x, y, z: (x - .95, y, z + gz)          # Hahn, kräht
    G = _tier([_kap(ga(-1.35, 0, 1.55), ga(-.45, 0, 1.45), .62, .80, 1.15), *_zugk([ga(-.25, 0, 1.75), ga(.10, 0, 2.6), ga(.22, 0, 3.25)], [.66, .42, .32], 1.1), _kap(ga(.22, 0, 3.3), ga(.38, 0, 3.32), .33, .27)], .22); GB = _tier([k for q in (-1, 1) for k in _zugk([ga(-.65, q * .28, .9), ga(-.72, q * .28, .42), ga(-.62, q * .26, -.12)], [.24, .10, .10]) + [_kap(ga(-.62, q * .26, .0), ga(-.18, q * .30, -.04), .10, .06), _kap(ga(-.62, q * .26, .0), ga(-.95, q * .26, -.02), .09, .05)]], .06)
    GS = _tier([_kap(ga(.62, 0, 3.42), ga(1.10, 0, 3.62), .15, .02), _kap(ga(.60, 0, 3.25), ga(.98, 0, 3.16), .11, .02)], .04); GK = _tier([*[_kap(ga(-.02 + .17 * i, 0, 3.55), ga(-.10 + .19 * i, 0, 3.55 + (.36, .48, .46, .32)[i]), .13, .07, 1.7) for i in range(4)], _kap(ga(.50, 0, 3.05), ga(.52, 0, 2.70), .12, .16, 1.4)], .08); GF = _tier([k for q in (-1, 1) for k in [_kap(ga(-.25, q * .62, 1.65), ga(-1.45, q * .52, 1.30), .42, .16, 2.4), _kap(ga(-.45, q * .66, 1.45), ga(-1.65, q * .50, 1.05), .30, .10, 2.4)]], .06)
    fed = []          # sechs Sichelfedern
    for i, (dx, h_, y) in enumerate(((-2.3, 2.0, .0), (-2.0, 2.6, .16), (-1.75, 3.0, -.16), (-2.45, 1.35, .22), (-2.35, 1.5, -.22), (-1.35, 3.1, .0))): p0 = np.array(ga(-1.55, y * .5, 1.75)); p1 = p0 + (dx * .30, y * .6, h_ * .85); p2 = p0 + (dx * .80, y, h_ * .80); p3 = p0 + (dx * 1.05, y * 1.2, h_ * .10); T_ = np.linspace(0, 1, 9); C = [((1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t * t * (1 - t) * p2 + t ** 3 * p3) for t in T_]; fed += _zugk(C, [.24, .25, .24, .22, .20, .18, .15, .11, .05], 1.7, 2)
    TV, TF, Bl, n = [], [], [], 0; polier = [((6.6, 0, 8.8), .95), ((2.95, -.8, 1.3), 1.7), ((2.95, .8, 1.3), 1.7)]
    for (f, lo, hi), q in ((E, .110), (E2, .070), (O_, .085), (Sch, .085), (Mae, .085), (H, .085), (H2, .050), (HO, .070), (HS, .060), (K_, .065), (K2, .035), (KO, .045), (KS, .055), (G, .075), (GB, .042), (GS, .035), (GK, .040), (GF, .050), (_tier(fed, .05), .055)): v, F = _oberflaeche(f, lo, hi, q); TV.append(v); TF.append(F + n); n += len(v)
    V = np.concatenate(TV); F = np.concatenate(TF); bl = np.max([np.clip(1.35 - np.linalg.norm(V - np.array(p), axis=1) / r, 0, 1) for p, r in polier], 0); X0 = b.n
    with b.an((-.55 * s_, 0, z0 * s_), 0, s_): b.add(V, [tuple(q) for q in F.tolist()], br, True)
    o = b.fertig(); a = o.data.attributes.new('blank', 'FLOAT', 'POINT'); w = np.zeros(len(o.data.vertices), np.float32); w[X0:X0 + len(V)] = bl ** 1.5 * .85; a.data.foreach_set('value', w); return o

# =====================================================================  Förderturm (0,24 hoch, 0,27 breit)
def _seilscheibe(m, m2, r):
    b = W('seilscheibe'); b.dreh([(r * .86, -.085 * r), (r * .985, -.090 * r), (r, -.075 * r), (r * .945, 0), (r, .075 * r), (r * .985, .090 * r), (r * .86, .085 * r), (r * .86, -.085 * r)], (0, 0, 0), m, 56, (0, 1, 0)); b.dreh([(0, -.17 * r), (r * .15, -.17 * r), (r * .17, -.14 * r), (r * .17, .14 * r), (r * .15, .17 * r), (0, .17 * r)], (0, 0, 0), m2, 20, (0, 1, 0))
    for j in range(8):
        a = TAU * j / 8
        for q in (-1, 1): b.stab((r * .13 * math.cos(a), q * .11 * r, r * .13 * math.sin(a)), (r * .88 * math.cos(a), q * .055 * r, r * .88 * math.sin(a)), r * .065, m, r * .035)
        b.stab((r * .50 * math.cos(a), -.085 * r, r * .50 * math.sin(a)), (r * .50 * math.cos(a), .085 * r, r * .50 * math.sin(a)), r * .04, m)
    return glaetten(b.fertig(), 35.)
def foerderturm():
    """(objekt, [scheibe, scheibe]): beide drehen sich um ihre y-Achse. Das Maschinenhaus steht rechts (+x)"""
    s_ = .24 / 49.2; b = W('foerderturm'); xs = -7.5; stl = farb_mat('wz_stahl', '#5d7480', '#4c606b', .50, 80., .08, lauf=True); ro = farb_mat('wz_rost', '#75533f', '#5d6a6f', .75, 120., .5, lauf=True); du = farb_mat('wz_lteisen', '#3a4046', '#4a5157', .45); rad = farb_mat('wz_scheibe', '#a8382a', '#8c2f24', .45, 90., .2); zi = reihen_mat('wz_zeche', '#9a5946', '#7f4738', '#a8957f', .0022, .0058, fl=.30, fleck='#4d352d', tief=.0004); da = reihen_mat('wz_zechedach', '#6b665f', '#57534e', '#2f2d2b', .0032, .0044, None, True, .7, '#8d8779', .3, 45., .0009); be = farb_mat('wz_beton', '#a8a297', '#8d877c', .9, 70., .7); ki = farb_mat('wz_schotter', '#8e8578', '#6b645a', .95, 420., 1.); gl = glas_mat(); ws = matt('ltrahmen', '#f1ede3', .6); ko = farb_mat('wz_kohle', '#1b1b1d', '#2a2a2d', .45, 700., 1.); seil = matt('seil', '#2b2d30', .5); ge = matt('gelaender', '#d8b13c', .5)
    b.box((58 * s_, 25 * s_, .0150), (0, 0, -.0045), ki, .0012); b.box((57 * s_, 24 * s_, .0012), (0, 0, .0031), ki)
    r = 3.9; zc = 43.2; C = [(-4.3, -1.25), (4.3, 1.25)]; hx0, hx1 = 23.5, 34.5
    with b.an((xs * s_, 0, .0036), 0, s_):
        def nieten(p, q, w, d, m=stl):          # genieteter Kastenträger: Steg mit vorstehenden Gurten
            b.stab(p, q, w * .72, m, d); p, q = np.array(p, float), np.array(q, float); t = (q - p) / np.linalg.norm(q - p); u = np.cross(t, (0, 0, 1)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .01 else np.array((1., 0, 0)); [b.stab(p + u * e * w * .43, q + u * e * w * .43, w * .14, m, d * 1.12) for e in (-1, 1)]; L_ = np.linalg.norm(q - p); [b.stab(p + t * (z - .35), p + t * (z + .35), w * .98, m, d * 1.06) for z in np.arange(4., L_ - 2, 5.2)]
        zp = 39.0; F_ = {(-1, -1): ((-8.6, -4.0, zp), (-18.0, -8.2, 0)), (-1, 1): ((-8.6, 4.0, zp), (-18.0, 8.2, 0)), (1, -1): ((8.6, -4.0, zp), (18.8, -8.2, 0)), (1, 1): ((8.6, 4.0, zp), (18.8, 8.2, 0))}; at = lambda k, h: tuple(np.array(F_[k][1]) + (np.array(F_[k][0]) - np.array(F_[k][1])) * h)
        for k, (p, q) in F_.items(): nieten(q, p, 1.45, 1.25); b.box((3.0, 3.0, 1.6), (q[0], q[1], .5), be, .12)
        for sx in (-1, 1):          # Querverbände je Strebenpaar
            H_ = [.16, .40, .63, .88, .97] if sx > 0 else [.16, .40, .62, .82, .97]
            for h in H_: b.stab(at((sx, -1), h), at((sx, 1), h), .62, stl)
            for h0, h1 in [z for z in zip(H_, H_[1:]) if sx < 0 or z[0] != .63]: b.stab(at((sx, -1), h0), at((sx, 1), h1), .40, stl, .30); b.stab(at((sx, 1), h0), at((sx, -1), h1), .40, stl, .30)
        # Führungsgerüst über dem Schacht (umschließt beide Förderseile)
        gx0, gx1, gy = -9.4, 1.6, 2.7; Z = np.linspace(6.5, zp, 8)
        for x in (gx0, gx1):
            for y in (-gy, gy): b.stab((x, y, 0), (x, y, zp), .72, stl)
        for z0, z1 in zip(Z, Z[1:]):
            for y in (-gy, gy): b.stab((gx0, y, z0), (gx1, y, z0), .42, stl); b.stab((gx0, y, z0), ((gx0 + gx1) / 2, y, z1), .32, stl); b.stab((gx1, y, z0), ((gx0 + gx1) / 2, y, z1), .32, stl)
            for x in (gx0, gx1): b.stab((x, -gy, z0), (x, gy, z0), .42, stl); b.stab((x, -gy, z0), (x, gy, z1), .32, stl)
        for x in (-3.9,): b.stab((x, 0, 6), (x, 0, zp), .35, stl)
        for h in (.40, .62, .82):          # Verbindung Strebe – Führungsgerüst
            for y in (-1, 1): p = at((-1, y), h); b.stab(p, (gx0, y * gy, p[2]), .42, stl); p = at((1, y), h); b.stab(p, (gx1, y * gy, p[2]), .42, stl)
        # Bühne, Geländer, Lagerböcke, Kranbahn über den Scheiben
        [b.box((x1 - x0, y1 - y0, .55), ((x0 + x1) / 2, (y0 + y1) / 2, zp + .3), ro) for x0, x1, y0, y1 in ((-10.5, 1.6, -5.3, 5.3), (6.2, 10.5, -5.3, 5.3), (1.6, 6.2, -5.3, -1.8), (1.6, 6.2, -.7, 5.3))]; [b.box((21, .5, 1.1), (0, y, zp - .3), stl) for y in (-4.4, 0, 4.4)]; [b.box((.5, 10.6, 1.0), (x, 0, zp - .3), stl) for x in (-10, -5, -1.2, 7.2, 10)]; zb = zp + .58
        P = [(-10.2, -5.1), (10.2, -5.1), (10.2, 5.1), (-10.2, 5.1)]
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            for h in (1.25, .68): b.stab((x0, y0, zb + h), (x1, y1, zb + h), .16, ge)
            n = max(3, round(math.hypot(x1 - x0, y1 - y0) / 2.0)); [b.stab((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, zb), (x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, zb + 1.3), .16, ge) for i in range(n)]
        for cx, cy in C:
            for e in (-1, 1): y = cy + e * 1.0; b.add([(cx - 1.9, y - .22, zb), (cx + 1.9, y - .22, zb), (cx + .55, y - .22, zc), (cx - .55, y - .22, zc), (cx - 1.9, y + .22, zb), (cx + 1.9, y + .22, zb), (cx + .55, y + .22, zc), (cx - .55, y + .22, zc)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], stl); b.zyl((cx, y - .34, zc), (cx, y + .34, zc), .72, du, 16)
            b.zyl((cx, cy - 1.5, zc), (cx, cy + 1.5, zc), .30, du, 12)
        zk = 48.4
        for x in (-9.4, 0, 9.4):
            for y in (-3.6, 3.6): b.stab((x, y, zb), (x, y, zk), .42, stl)
            b.stab((x, -3.6, zk), (x, 3.6, zk), .48, stl); b.stab((x, -3.6, zk - 2.2), (x, -1.6, zk), .26, stl); b.stab((x, 3.6, zk - 2.2), (x, 1.6, zk), .26, stl)
        for y in (-3.6, 3.6): b.stab((-10.4, y, zk + .3), (10.4, y, zk + .3), .55, stl)
        b.box((22.0, 9.0, .25), (0, 0, zk + .72), du); [b.box((22.0, .12, .16), (0, y, zk + .90), du) for y in np.linspace(-4.2, 4.2, 9)]
        # Seile: senkrecht in den Schacht, über die Scheibe, schräg ins Maschinenhaus
        rs = r * .965
        for (cx, cy), (ex, ez) in zip(C, ((hx0 + .4, 9.6), (hx0 + .4, 8.6))):
            d = math.hypot(ex - cx, ez - zc); a1 = math.atan2(ez - zc, ex - cx) + math.acos(rs / d); W_ = np.linspace(math.pi, a1, 22); b.zug([(cx - rs, cy, 3.0), (cx - rs, cy, 20.)] + [(cx + rs * math.cos(w), cy, zc + rs * math.sin(w)) for w in W_] + [(ex, cy, ez)], .15, seil, 6)
        # Treppe an der linken Strebe
        for y in (-9.6, -11.0): b.stab((-19.6, y + .6, .2), (-9.6, y * .62 + .6, zb - .2), .20, ge, .34); b.stab((-19.6, y + .6, 1.6), (-9.6, y * .62 + .6, zb + 1.2), .12, ge)
        for q in np.linspace(.01, .99, 58): x = -19.6 + 10.0 * q; y0, y1 = [y + .6 + (y * .62 - y) * q for y in (-9.6, -11.0)]; z_ = .2 + (zb - .4) * q; b.box((.42, y0 - y1, .09), (x, (y0 + y1) / 2, z_), ro)
        # Schachthalle
        def halle(x0, x1, d, h, g, nx, laterne=True):
            xm, w = (x0 + x1) / 2, x1 - x0; b.box((w + .5, 2 * d + .5, 1.3), (xm, 0, .3), be); b.box((w, 2 * d, h), (xm, 0, h / 2), zi)
            for q in (-1, 1): b.box((w + .3, .3, .45), (xm, q * (d + .05), h - .3), be)
            for i in range(nx):
                x = x0 + (i + .5) / nx * w
                for q in (0, math.pi):
                    with b.an((x if q == 0 else x, -d if q == 0 else d, 0), q): fenster(b, w / nx * .50, h * .60, ws, gl, .16, .20, .62, 2, False, 5, h * .20); [b.box((w / nx * .50, .14, .10), (0, -.10, h * z), ws) for z in (.36, .52, .66)]
            for i in range(nx + 1): x = x0 + .3 + i / nx * (w - .6); [b.box((.75, .5, h - .2), (x, q * (d + .02), (h - .2) / 2), zi) for q in (-1, 1)]
        halle(-12.6, 4.8, 5.0, 6.6, 0, 5); b.box((17.0, 9.7, .5), (-3.9, 0, 6.75), be); b.box((16.2, 8.9, .3), (-3.9, 0, 6.95), du)
        halle(hx0, hx1, 6.0, 9.4, 3.4, 3); d, h, g = 6.0, 9.4, 3.6
        b.prisma([(-d, h - .1), (d, h - .1), (0, h + g)], hx0, hx1, zi, 'x'); sl = g / d
        for q in (-1, 1): b.prisma([(0, h + g), (q * (d + .7), h - .7 * sl), (q * (d + .8), h - .7 * sl + .38), (0, h + g + .42)], hx0 - .45, hx1 + .45, da, 'x')
        b.box((8.0, 2.4, 1.5), ((hx0 + hx1) / 2, 0, h + g + .1), zi); b.box((7.2, 2.5, .75), ((hx0 + hx1) / 2, 0, h + g + .25), gl); [b.box((.18, 2.56, .75), (x, 0, h + g + .25), ws) for x in np.linspace(hx0 + 1.9, hx1 - 1.9, 9)]; b.prisma([(-1.6, h + g + .8), (1.6, h + g + .8), (0, h + g + 1.7)], hx0 + 1.1, hx1 - 1.1, da, 'x')
        for (cx, cy), ez in zip(C, (9.6, 8.6)): b.box((.5, 1.7, 2.4), (hx0 - .1, cy, ez + .1), be); b.box((.6, 1.1, 1.8), (hx0 - .12, cy, ez + .1), du)
        with b.an((hx1, 0, 0), math.pi / 2): fenster(b, 3.0, 4.6, ws, matt('lttuer', '#2f5d4a', .5), .2, .3, .62, 0, False, 6, .9); b.ring(1.0, (0, -.12, 9.4), ws, .16, 20, 5, (0, 1, 0)); b.scheibe([(math.cos(q), 9.4 + math.sin(q)) for q in np.arange(20) / 20 * TAU], -.06, gl)
        # Gleis mit Kohlewagen davor, Kohlehaufen
        yg = -11.2
    with b.an((0, 0, .0036), 0, s_):
        for q in (-.62, .62): b.box((52, .16, .28), (1.0, yg + q, .42), du)
        [b.box((.42, 2.0, .26), (x, yg, .18), farb_mat('wz_mholz', '#8a6a48', '#785a3c', .8, 140., .22)) for x in np.arange(-24.5, 27, 1.25)]; R_ = np.random.default_rng(5)
        for x in (-6.4, -2.4, 1.6):
            b.add([(x + a * u, yg + c * v, z_) for z_, u, v in ((1.15, 1.20, .75), (2.75, 1.65, 1.10)) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ro); [b.stab(p, q, .16, du) for p, q in zip([(x + a * 1.65, yg + c * 1.1, 2.75) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x + a * 1.65, yg + c * 1.1, 2.75) for a, c in ((1, -1), (1, 1), (-1, 1), (-1, -1))])]; b.box((2.6, .9, .35), (x, yg, 1.0), du)
            for u in (-.8, .8): [b.zyl((x + u, yg + v - .1, .92), (x + u, yg + v + .1, .92), .40, du, 14) for v in (-.62, .62)]
            [b.oktaeder((x + 1.25 * p, yg + .78 * q, 2.72 + .30 * (1 - max(abs(p), abs(q))) + .1 * k), .26 + .16 * k, ko, .22 + .12 * k) for p, q, k in zip(R_.uniform(-1, 1, 34), R_.uniform(-1, 1, 34), R_.random(34))]; b.stab((x + 1.6, yg, 1.0), (x + 2.4, yg, 1.0), .16, du) if x < 1 else None
    o = b.fertig(); S_ = []
    for cx, cy in C: q = _seilscheibe(rad, du, r * s_); q.location = ((cx + xs) * s_, cy * s_, .0036 + zc * s_); parent(q, o); S_.append(q)
    return o, S_

# =====================================================================  Krabbenkutter (0,14 lang, Wasserlinie z = 0, Bug nach +x)
def kutter():
    s_ = .01; b = W('kutter'); ru = farb_mat('wz_krumpf', '#1f5c63', '#1a4d54', .38, 60., .15, coat=.3); un = farb_mat('wz_unterwasser', '#8e3a2c', '#73301f', .6, 80., .4); ws = farb_mat('wz_kuweiss', '#f0ece2', '#dcd6c8', .42, 70., .12, lauf=True); de = reihen_mat('wz_kudeck', '#b08a5c', '#987447', '#5c452c', .0020, .0300, fb=.07, boden=True, fl=.15, tief=.0002); ho = farb_mat('wz_mholz', '#8a6a48', '#785a3c', .8, 140., .22); gl = glas_mat(); du = farb_mat('wz_lteisen', '#3a4046', '#4a5157', .45); ge = matt('gelaender', '#d8b13c', .5); ora = matt('orange', '#e0702a', .5); sg = matt('seilhell', '#c9b78f', .9); gu = matt('gummi', '#1f1f21', .8); si = matt('kessel', '#a9adb0', .35)
    ST = [(-6.9, 1.55, 1.35, -.10), (-6.4, 1.85, 1.28, -.45), (-5.2, 2.12, 1.18, -.85), (-3.6, 2.28, 1.10, -1.0), (-1.8, 2.34, 1.08, -1.0), (0, 2.32, 1.15, -1.0), (1.8, 2.20, 1.32, -1.0), (3.4, 1.90, 1.58, -1.0), (4.8, 1.42, 1.90, -.95), (5.9, .86, 2.20, -.85), (6.6, .40, 2.42, -.6), (7.05, .07, 2.58, -.2)]
    q_ = np.linspace(ST[0][0], ST[-1][0], 45); S = np.array(ST); I = np.stack([np.interp(q_, S[:, 0], S[:, i]) for i in range(4)], 1)
    for _ in range(3): I[1:-1, 1:] = (I[:-2, 1:] + 2 * I[1:-1, 1:] + I[2:, 1:]) / 4
    def quer(x, w, zo, zk, m=11):          # halber Spant: Kiel → Dollbord
        g = ((.12 - zk) / (zo - zk)) ** .8; f = ((zo - .30 - zk) / (zo - zk)) ** .8; t = np.concatenate([np.linspace(0, g, 5), np.linspace(g, f, 6)[1:], [1.]]); return [(w * (.10 + .90 * math.sin(min(1, a * 1.25) * math.pi / 2) ** .75) * (1 - .10 * (1 - a) * (x > 3)) if a else 0., zk + (zo - zk) * a ** 1.25) for a in t]
    Q_ = [quer(*i) for i in I]; m = 11; n = len(I)
    for y in (-1, 1):
        V = [(i[0] + (.30 * (z - i[2]) if i[0] > 6 else 0), y * w, z) for i, c in zip(I, Q_) for w, z in c]; F1, F2, F3 = [], [], []
        for j in range(n - 1):
            for k in range(m - 1): zz = (V[j * m + k][2] + V[j * m + k + 1][2]) / 2; (F1 if zz < .16 else F3 if k == m - 2 else F2).append((j * m + k, (j + 1) * m + k, (j + 1) * m + k + 1, j * m + k + 1))
        b.add(V, F1, un, True); b.add(V, F2, ru, True); b.add(V, F3, ws, True)
    c = [(I[0][0], y * w, z) for y, C in ((-1, Q_[0]), (1, Q_[0][::-1])) for w, z in C]; b.add(c, [tuple(range(len(c)))], ru)
    zd = lambda x: float(np.interp(x, I[:, 0], I[:, 2])) - .62; wd = lambda x: float(np.interp(x, I[:, 0], I[:, 1]))
    b.add([(x, y * (wd(x) - .06), zd(x)) for x in I[:-1, 0] for y in (-1, 1)], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(n - 2)], de)
    for y in (-1, 1):          # Schanzkleid innen, Handlauf, Scheuerleiste, Speigatten
        b.add([(x, y * (wd(x) - (.10 if x < 6.6 else .03)), z) for x in I[:-1, 0] for z in (zd(x) - .02, zd(x) + .62)], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(n - 2)], ws); P = [(x, y * (wd(x) - .03), zd(x) + .64) for x in I[:, 0]]; [b.stab(p, q, .17, ho, .10) for p, q in zip(P, P[1:])]; P = [(x, y * (wd(x) + .02), zd(x) + .12) for x in I[:-2, 0]]; b.zug(P, .075, du, 6)
        for x in (-4.8, -2.6, -.4, 1.8): b.ring(.27, (x, y * (wd(x) + .13), .52), gu, .10, 14, 6, (0, 1, 0)); b.zyl((x, y * (wd(x) + .10), .78), (x, y * (wd(x) + .02), zd(x) + .62), .028, sg, 5)
    b.stab((I[0][0] - .02, -1.55, zd(-6.9) + .64), (I[0][0] - .02, 1.55, zd(-6.9) + .64), .17, ho, .10); b.add([(I[0][0] + .06, y, z) for y in (-1.5, 1.5) for z in (zd(-6.9), zd(-6.9) + .62)], [(0, 1, 3, 2)], ws)
    b.stab((7.02, 0, 2.62), (7.18, 0, 2.95), .16, ho); b.stab((-6.95, 0, -.6), (-6.95, 0, .7), .08, du, .5)
    # Ruderhaus achtern
    x0, x1, d, z0 = -5.1, -1.9, 1.35, zd(-3.5) - .02; h = 2.35; P = [(x0, z0), (x1, z0), (x1 + .05, z0 + 1.25), (x1 - .22, z0 + h), (x0, z0 + h)]; b.prisma(P, -d, d, ws, 'y'); b.box((x1 - x0 + .02, 2 * d + .03, .16), ((x0 + x1) / 2, 0, z0 + .16), ru); b.box((x1 - x0 + .55, 2 * d + .5, .12), ((x0 + x1) / 2 - .02, 0, z0 + h + .06), ru, .04); b.box((x1 - x0 + .30, 2 * d + .26, .06), ((x0 + x1) / 2 - .02, 0, z0 + h + .14), ws)
    ne = math.atan(.27 / 1.1)
    with b.an((x1 - .085, 0, z0 + 1.80), rot=(0, -ne, 0)):
        for y in (-.88, 0, .88): b.box((.05, .76, .74), (0, y, 0), du); b.box((.08, .66, .64), (0, y, 0), gl)
    for y in (-1, 1):
        for x in (x1 - .75, x1 - 1.55): b.box((.62, .05, .66), (x, y * d, z0 + 1.78), du); b.box((.52, .08, .56), (x, y * d, z0 + 1.78), gl)
        b.box((.62, .06, 1.72), (x0 + .62, y * d, z0 + .98), ho); b.box((.36, .09, .42), (x0 + .62, y * d, z0 + 1.45), gl); b.ring(.23, (x1 - 1.15, y * (d + .06), z0 + .82), ora, .065, 18, 6, (0, 1, 0)); [b.box((.10, .16, .16), (x1 - 1.15 + .23 * math.cos(a), y * (d + .06), z0 + .82 + .23 * math.sin(a)), ws) for a in (.785, 2.356, 3.927, 5.498)]; b.box((.22, .12, .16), (x1 - .30, y * (d + .10), z0 + h - .02), matt('steuer' if y < 0 else 'backbord', '#2c8a4a' if y < 0 else '#b3251f', .3))
    zt = z0 + h + .17; b.zyl((x0 + .7, 0, zt), (x0 + .55, 0, zt + 1.15), .24, ru, 16); b.zyl((x0 + .575, 0, zt + .92), (x0 + .55, 0, zt + 1.16), .255, du, 16); b.zyl((x1 - .8, .55, zt), (x1 - .8, .55, zt + .35), .06, ws, 8); b.box((.16, .95, .12), (x1 - .8, .55, zt + .40), ws, .03); b.zyl((x1 - 1.4, -.7, zt), (x1 - 1.4, -.7, zt + 2.0), .022, ws, 5); b.zyl((x1 - 1.7, .1, zt), (x1 - 1.7, .1, zt + 2.6), .10, ws, 8, .06); b.box((.10, 1.0, .07), (x1 - 1.7, .1, zt + 1.75), ws); b.kugel((x1 - 1.7, .1, zt + 2.66), .09, ora, 8, 5)
    # Mast, Ausleger mit Netzen
    mx = .55; zm = zd(mx); b.zyl((mx, 0, zm), (mx, 0, 7.6), .17, ho, 14, .10); b.dreh([(.32, zm), (.32, zm + .25), (.18, zm + .45)], (mx, 0, 0), du, 16); b.kugel((mx, 0, 7.66), .13, matt('gold', '#c9a24a', .3), 8, 5); b.stab((mx, -.75, 6.2), (mx, .75, 6.2), .13, ho); net = bpy.data.materials.get('wz_netz')
    if net is None:
        net = bpy.data.materials.new('wz_netz'); nt, q = nodes(net); k = K(nt); P = k.xyz(k.koord()); q.inputs['Base Color'].default_value = srgb('#5a6f52'); q.inputs['Roughness'].default_value = .9; f1 = k.m('FRACT', k.m('MULTIPLY', k.m('ADD', P[0], P[2]), 640.)); f2 = k.m('FRACT', k.m('MULTIPLY', k.m('SUBTRACT', P[0], P[2]), 640.)); nt.links.new(k.m('ADD', k.m('GREATER_THAN', k.m('MAXIMUM', f1, f2), .62), .22, zu=True), q.inputs['Alpha'])
    for y in (-1, 1):
        A = np.array((mx + .05, y * .30, zm + .75)); w = math.radians(57); E_ = A + np.array((.25, y * math.cos(w) * 5.6, math.sin(w) * 5.6)); b.zyl(A, E_, .11, ge, 10, .075); b.kugel(E_, .10, du, 8, 5); b.stab((mx, y * .05, zm + .75), A + (0, 0, 0), .16, du, .16); b.kugel(A, .15, du, 9, 6); b.zyl(E_, (mx, y * .12, 7.35), .026, du, 5); b.zyl(A + (E_ - A) * .55, (mx, y * .12, 6.3), .022, du, 5); b.zyl((mx, 0, 7.4), (5.9, y * .75, zd(5.9) + .6), .024, du, 5); b.zyl((mx, 0, 7.4), (x0 - 1.3, y * 1.55, zd(-6.4) + .6), .024, du, 5)
        # Baumkurre: Baum längs mit zwei Kufen, darunter hängt das Netz
        T_ = A + (E_ - A) * .93; bx = np.array((T_[0], T_[1], T_[2] - 1.0)); b.zyl(T_, bx, .03, du, 5); l_ = 1.55; b.zyl(bx - (l_, 0, 0), bx + (l_, 0, 0), .07, ho, 8); [b.zyl(T_ - (0, 0, .12), bx + (e * l_ * .8, 0, 0), .02, du, 4) for e in (-1, 1)]
        for e in (-1, 1): b.ring(.24, bx + (e * l_, 0, -.12), du, .05, 14, 5, (1, 0, 0))
        n1, n2 = 26, 12; V = []
        for j in range(n2 + 1):
            t = j / n2; ha = l_ * .92 * (1 - t) ** .75 * (1 - .12 * t) + .13; ti = .10 + .26 * math.sin(math.pi * min(1, t * 1.15)) ** 1. + .04
            for i in range(n1): a = TAU * i / n1; f = 1 + .10 * math.sin(6 * a + 5 * t); V.append((bx[0] + ha * math.cos(a) * f, bx[1] + ti * math.sin(a) * f, bx[2] - .08 - 2.15 * t))
        b.add(V, [(j * n1 + i, j * n1 + (i + 1) % n1, (j + 1) * n1 + (i + 1) % n1, (j + 1) * n1 + i) for j in range(n2) for i in range(n1)], net, True); b.kugel((bx[0], bx[1], bx[2] - 2.28), .16, ora, 8, 5); [b.kugel((bx[0] + l_ * u, bx[1] - y * .0, bx[2] - .16), .085, ora, 7, 5) for u in np.linspace(-.8, .8, 7)]
    # Deck: Krabbenkessel, Siebtrommel, Kisten, Winde, Tau, Anker
    zz = zd(-.9); b.zyl((-.75, .55, zz), (-.75, .55, zz + .75), .42, si, 20); b.dreh([(.45, .75), (.45, .82), (.10, .95), (.06, 1.02), (0, 1.02)], (-.75, .55, zz), si, 20); zz = zd(2.4); b.box((.9, 1.5, .5), (1.75, 0, zd(1.75) + .27), du); b.zyl((1.75, -.75, zd(1.75) + .62), (1.75, .75, zd(1.75) + .62), .22, sg, 14); [b.zyl((1.75, y - .04, zd(1.75) + .62), (1.75, y + .04, zd(1.75) + .62), .36, du, 16) for y in (-.75, 0, .75)]
    kr = matt('krabben', '#d98a63', .7); R_ = np.random.default_rng(2)
    for x, y, e in ((-.70, -.75, 0), (-.70, -.75, 1), (.05, -1.45, 0), (3.1, .75, 0), (3.1, .75, 1), (3.2, -.65, 0)):
        zz = zd(x) + .02 + .30 * e; b.box((.66, .46, .28), (x, y, zz + .14), (matt('kiste', '#2f6aa3', .5), ge)[(e + (x > 1)) % 2], .02); b.box((.58, .38, .04), (x, y, zz + .275), kr); [b.oktaeder((x + .25 * u, y + .15 * v, zz + .30), .055, kr) for u, v in R_.uniform(-1, 1, (16, 2))]
    for i in range(4): b.ring(.26 - .02 * i, (4.5, .1, zd(4.5) + .06 + .07 * i), sg, .045, 18, 5, (0, 0, 1))
    b.zyl((5.3, 0, zd(5.3)), (5.3, 0, zd(5.3) + .55), .10, du, 10); b.stab((5.3, -.22, zd(5.3) + .42), (5.3, .22, zd(5.3) + .42), .08, du)
    mo = matt('ltweissm', '#f4f1ea', .7); mg = matt('moewe', '#8d949a', .7)
    for x, y, z, a in ((mx, .62, 6.265, .4), (x0 + 1.4, -.8, zt, 2.6)):          # Möwen
        with b.an((x, y, z), a, .95): b.kugel((0, 0, .24), .12, mo, 9, 6, (1.7, 1, .95)); b.kugel((-.05, 0, .28), .115, mg, 9, 5, (1.8, 1.04, .75)); b.kugel((.19, 0, .39), .075, mo, 8, 5); b.stab((.24, 0, .385), (.34, 0, .37), .03, ge); b.stab((-.18, 0, .25), (-.36, 0, .24), .07, mg, .03); [b.stab((.02, e * .05, 0), (.02, e * .05, .16), .02, ora) for e in (-1, 1)]
    for v in b.V: v *= s_
    o = b.fertig(); return glaetten(o, 38.)

#TEST
# =====================================================================  Testszene: TEST=<name>[,<name>…] zeigt nur diese Teile
if os.environ.get('TEST'):
    def build(w, h, spp):
        reset(w, h, spp); world(color='#cfd6df', strength=.42); r = Vector((.78, -.30, .50)); r = Vector((.55, -.55, .62)).normalized(); l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 4.2; l.angle = math.radians(1.6); l.color = (1., .88, .72); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = r.to_track_quat('Z', 'Y').to_euler(); area('fenster', (4.8, 1.2, 2.6), (0, 0, .1), 4.2, 250, (.90, .95, 1.), 2.6)
        box('boden', (30, 30, .02), (0, 0, -.0101), mat('boden', '#cdbb98', .7)); A = {'leuchtturm': leuchtturm, 'holstentor': holstentor, 'dom': globals().get('dom'), 'muehle': globals().get('muehle'), 'stadtmusikanten': globals().get('stadtmusikanten'), 'foerderturm': globals().get('foerderturm'), 'kutter': globals().get('kutter')}
        namen = list(A) if os.environ['TEST'] in ('1', 'alle') else os.environ['TEST'].split(','); X = {'dom': (0, .62), 'leuchtturm': (-.13, .32), 'muehle': (.15, .30), 'holstentor': (-.14, .06), 'stadtmusikanten': (.11, .04), 'foerderturm': (.05, -.16), 'kutter': (-.12, -.30)}; dr = []
        for n in namen:
            q = A[n](); o = q[0] if isinstance(q, tuple) else q; o.location = (*X[n], 0) if len(namen) > 1 else (0, 0, 0); teile = [o] + list(o.children_recursive); tri = sum(len(p.vertices) - 2 for t in teile if t.type == 'MESH' for p in t.data.polygons); bpy.context.view_layer.update(); E = np.array([t.matrix_world @ Vector(c) for t in teile if t.type == 'MESH' for c in t.bound_box]) - np.array(o.location); print(n, tri, 'Dreiecke', E.min(0).round(3), E.max(0).round(3), flush=True)
            if isinstance(q, tuple): dr += [(d, n) for d in (q[1] if isinstance(q[1], list) else [q[1]])]
        cam = camera(50); zi = {'leuchtturm': .15, 'dom': .17, 'muehle': .15, 'holstentor': .08, 'stadtmusikanten': .12, 'foerderturm': .12, 'kutter': .035}
        def pose(t):          # t = 0 Übersicht, 1–5 Einzelansichten: schräg von vorn, frontal, hinten, nah oben, nah unten
            for d, n in dr: d.rotation_euler[2 if n == 'leuchtturm' else 1] = t * .37
            if len(namen) > 1: look(cam, (0, -2.0, 1.15), (0, .14, .10)); cam.data.lens = 72; return
            z = zi[namen[0]]; i = int(t); f = z / .15
            if i == 1: look(cam, (.42 * f, -.95 * f, z + .45 * f), (0, 0, z)); cam.data.lens = 50
            elif i == 2: look(cam, (0, -1.0 * f, z + .10 * f), (0, 0, z)); cam.data.lens = 60
            elif i == 3: look(cam, (-.6 * f, .8 * f, z + .5 * f), (0, 0, z)); cam.data.lens = 50
            elif i == 6: look(cam, (.16 * f, -.62 * f, z * 1.25 + .10 * f), (0, 0, z * 1.15)); cam.data.lens = 95
            elif i == 4: look(cam, (.25 * f, -.60 * f, z * 1.6 + .20 * f), (0, 0, z * 1.55)); cam.data.lens = 85
            else: look(cam, (.20 * f, -.60 * f, z * .5 + .18 * f), (0, 0, z * .45)); cam.data.lens = 75
        pose.mov = [cam] + [d for d, n in dr]; pose.vals = []; return pose
