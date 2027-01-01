# Oktober: „Zehntausende junge Menschen gehen auf die Straße“. Deutscher Stadtplatz am Abend, von schräg hinten über die Menge gesehen, leere Schilder und helle Tücher im Gegenlicht.
# Aufbau: Häuser und Platz sind in echten Metern gebaut (X rechts, Y Tiefe, Z hoch) und werden mit karte() perspektivisch ins Fach gestaucht (Maßstab vorn .100, hinten .034 je Meter; Geraden bleiben gerade).
# Menschen stehen unverzerrt mit der Größe s(y) auf dem nach hinten ansteigenden Platz: vorn einzeln bewegt, dahinter verknüpfte Kopien in Gruppen.
from rb import *
from netzbau import *
import figuren as fg
N_ = 'm10_'
Y0, Y1, S0, S1, D_, STEIG = .14, 1.05, .100, .034, 25., .33
KS = (S0 - S1) / (Y1 - Y0)
def sy(y): return S0 - (y - Y0) * KS                                     # Maßstab je Meter an der Stelle y
def zg(y): return max(0., STEIG * (y - Y0) / (Y1 - Y0))                  # Höhe des Platzes
def ytief(Y): return Y0 + (S0 - S0 * D_ / (D_ + Y)) / KS                 # Meter Tiefe → y im Fach
def karte(V):
    V = np.asarray(V, float).reshape(-1, 3); s = S0 * D_ / (D_ + V[:, 1]); y = Y0 + (S0 - s) / KS; return np.stack([V[:, 0] * s, y, STEIG * (y - Y0) / (Y1 - Y0) + V[:, 2] * s], 1)
def ort(X, Y, Z=0.): return tuple(karte([(X, Y, Z)])[0])
class Raum(Netz):
    """Netz in Metern; beim Fertigstellen durch karte() ins Fach gestaucht"""
    def fertig_(s, m):
        s.V = [karte(v) for v in s.V]
        for v in s.V: v[:, 0] = np.clip(v[:, 0], -.4965, .4965)          # nichts ragt durch die Seitenwand
        return m.an(s.fertig())
def kappen(n, X):
    """entfernt Flächen eines Netzes, die mit der Lage X seitlich, oben oder vorn aus dem Fach ragen würden"""
    A = np.array(X); V = np.concatenate(n.V) @ A[:3, :3].T + A[:3, 3]; ok = (np.abs(V[:, 0]) < .494) & (V[:, 1] > .10) & (V[:, 2] < 1.2); Z = [(f, i, g) for f, i, g in zip(n.F, n.I, n.S) if all(ok[list(f)])]; n.F, n.I, n.S = [z[0] for z in Z], [z[1] for z in Z], [z[2] for z in Z]; return n

# ---------- Helfer (wie Juli) ----------
def _r(nt, op, a, b=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def _uv(nt): u = nt.nodes.new('ShaderNodeUVMap'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(u.outputs[0], s.inputs[0]); return s.outputs
def himmel_mat(name, stufen, glut, wolke, glanz):
    """Abendhimmel in Objektkoordinaten: Verlauf, Wolkenstreifen (Farbe unten, Farbe oben, Stärke), Glanz (x, z, Radius, Farbe, Stärke)"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], s.inputs[0])
    r = N.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value = H; L.new(s.outputs[2], r.inputs['Value']); c = N.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'EASE'; e = c.color_ramp.elements
    while len(e) < len(stufen): e.new(.5)
    for i, (p, f) in enumerate(stufen): e[i].position = p; e[i].color = srgb(f)
    L.new(r.outputs[0], c.inputs[0]); k = c.outputs[0]
    d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0, 1.35); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], d.inputs[0]); d.inputs[1].default_value = (glanz[0], 0, glanz[1] * 1.35); k = _misch(nt, _bereich(nt, d.outputs['Value'], glanz[2], .0, 0., glanz[4]), k, glanz[3])
    w = _r(nt, 'MULTIPLY', _rau(nt, _map(nt, (1.7, 1.7, 8.5), (.3, 0, .2)), 2.0, 7, .47, .72, 0, wolke[2], .7), _bereich(nt, s.outputs[1], .80, 1.10)); wc = _misch(nt, _bereich(nt, s.outputs[2], .45, 1.0), wolke[0], wolke[1]); k = _misch(nt, w, k, wc)
    k = _mal(nt, k, _bereich(nt, s.outputs[1], -.1, 1.0, .22, 1.)); L.new(k, b.inputs['Base Color']); L.new(k, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut; b.inputs['Roughness'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = 0.; return m
def funkel(name, farbe, st): m = leucht(name, farbe, st); m.cycles.emission_sampling = 'NONE'; return m
def zusatz_mat(name, farbe, st, bau_):
    """durchsichtiger Leuchtstoff (addiert Licht), Verlauf aus bau_(nt)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); a = N.new('ShaderNodeAddShader'); c = N.new('ShaderNodeVectorMath'); c.operation = 'SCALE'; c.inputs[0].default_value = srgb(farbe)[:3]
    L.new(bau_(nt), c.inputs['Scale']); L.new(c.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = st; L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs['Surface']); m.cycles.emission_sampling = 'NONE'; return m
def _hof(nt):
    u = _uv(nt); d = _r(nt, 'SQRT', _r(nt, 'ADD', _r(nt, 'POWER', _r(nt, 'SUBTRACT', u[0], .5), 2.), _r(nt, 'POWER', _r(nt, 'SUBTRACT', u[1], .5), 2.))); return _r(nt, 'POWER', _bereich(nt, d, .5, .0), 3.2)
def _dunst(nt):
    u = _uv(nt); return _r(nt, 'MULTIPLY', _r(nt, 'MULTIPLY', _bereich(nt, u[1], 1., .25), _bereich(nt, u[1], 0., .3)), _r(nt, 'MULTIPLY', _bereich(nt, u[0], .0, .3), _bereich(nt, u[0], 1., .7)))
class Bilder:
    """Quadrate mit UV 0–1, Blick nach −y (Lichthöfe, Dunst), in einem Netz"""
    def __init__(s, name, mat): s.n, s.m, s.V, s.F, s.U = name, mat, [], [], []
    def q(s, x, y, z, b, h): k = len(s.V); s.V += [(x - b / 2, y, z - h / 2), (x + b / 2, y, z - h / 2), (x + b / 2, y, z + h / 2), (x - b / 2, y, z + h / 2)]; s.F.append((k, k + 1, k + 2, k + 3)); s.U.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    def fertig(s, m): o = m.an(meshob(s.n, s.V, s.F, s.U, [0] * len(s.F), [s.m])); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o

# ---------- Menschen ----------
FARBEN = ['#23262d', '#2e3b52', '#4b5341', '#7b6b54', '#5b2c34', '#85888c', '#394a60', '#9d855f', '#2f4540', '#6a4a36', '#b3ada0', '#3f3b45']
def person(name, wer, lage_, ziel, m, farbe=None, rucksack=None, muetze=None):
    """vereinfachte Figur (rund `ziel` Flächen) mit umgefärbtem Oberteil, wahlweise Rucksack und Mütze; Blick nach −Y, in Metern"""
    q = fg._netz(wer, lage_); o = link(bpy.data.objects.new('x', q)); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ziel / len(q.polygons); bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    n = len(r.vertices); V = np.zeros(n * 3); r.vertices.foreach_get('co', V); V = V.reshape(-1, 3); C = np.zeros(n * 4, np.float32); r.color_attributes['Col'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]; F = [tuple(p.vertices) for p in r.polygons]; bpy.data.meshes.remove(r)
    if farbe:
        p = fg.punkte(wer, lage_); c0 = fg._daten(wer)[1]; k = (p[:, 2] > 1.) & (p[:, 2] < 1.35) & (abs(p[:, 0]) < .14); t = np.median(c0[k], 0); k = (np.abs(C - t).sum(1) < .35 * max(.3, t.sum())) & (V[:, 2] > .75); C[k] = np.array(srgb(farbe)[:3]) * np.clip(C[k].mean(1) / t.mean(), .6, 1.4)[:, None]
    X = Netz('x'); T_ = []
    def teil(f, c): a = X.n; f(); T_.append((X.n - a, srgb(c)[:3]))
    if rucksack:
        def f():
            nb, nh = 9, 7; U = []                                       # weich gerundeter Rucksack (Superellipsoid)
            for j in range(nh + 1):
                b = -math.pi / 2 + math.pi * j / nh
                for i in range(nb * 2): a = TAU * i / (nb * 2); e = lambda v, w: math.copysign(abs(v) ** w, v); U.append((.138 * e(math.cos(b), .42) * e(math.cos(a), .55) * (1 - .10 * math.sin(b)), .205 + .085 * e(math.cos(b), .5) * e(math.sin(a), .7) * (1 - .18 * math.sin(b)), 1.235 + .200 * e(math.sin(b), .62)))
            k = nb * 2; X.add(U, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(nh) for i in range(k)], None, True)
        teil(f, rucksack); teil(lambda: X.box((.205, .045, .150), (0, .290, 1.135), None, .02), dunkel_(rucksack, 1.35)); teil(lambda: X.zug([(-.035, .20, 1.425), (-.028, .215, 1.462), (.028, .215, 1.462), (.035, .20, 1.425)], .008, None, 5), '#17181b'); teil(lambda: X.box((.21, .010, .012), (0, .300, 1.345), None), '#b9b4a6')
        teil(lambda: [X.zug([(sx * .085, .135, 1.40), (sx * .105, .075, 1.485), (sx * .110, -.02, 1.492), (sx * .108, -.105, 1.42)], .017, None, 5) for sx in (-1, 1)], '#1b1c20')
    if muetze: teil(lambda: X.dreh([(.106, 0), (.111, .012), (.112, .035), (.104, .040), (.100, .072), (.078, .104), (.045, .122), (.0, .128)], (0, .022, 1.655), None, 14), muetze)
    if X.n: E = np.concatenate(X.V); V = np.concatenate([V, E]); F += [tuple(i + n for i in f) for f in X.F]; C = np.concatenate([C] + [np.tile(c, (k, 1)) for k, c in T_])
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel()); me.materials.append(m); me.update(); return me
def dunkel_(c, f): return '#%02x%02x%02x' % tuple(int(v * f) for v in hexrgb(c))
def stoff_mat():
    m = bpy.data.materials.new(N_ + 'figur'); nt, b = nodes(m); N, L = nt.nodes, nt.links; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; oi = N.new('ShaderNodeObjectInfo'); L.new(_mal(nt, a.outputs[0], _r(nt, 'ADD', _r(nt, 'MULTIPLY', oi.outputs['Random'], .6), .80)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .74; b.inputs['Sheen Weight'].default_value = .35; b.inputs['Sheen Roughness'].default_value = .4; return m
def tuch_mat(name, c, durch=.45, korn=0., falten=0.):
    """Papier, Pappe, Stoff: lässt Gegenlicht durch"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; o = _map(nt, (1, 1, 1)); k = _mal(nt, _misch(nt, _rau(nt, o, 3, 4, .3, .7), c, dunkel_(c, .90)), _rau(nt, _map(nt, (1, 1, 14)), 30, 3, .3, .7, 1 - korn, 1.)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8; b.inputs['Specular IOR Level'].default_value = .25
    if falten: f_ = _bump(nt, _rau(nt, _map(nt, (1, 1, .35), rot=(0, .25, 0)), 2.6, 3, .25, .75, verz=.6), falten, .12, _bump(nt, _rau(nt, _map(nt, (1, 1, .5)), 11, 3, .3, .7), falten * .6, .02)); L.new(f_, b.inputs['Normal'])
    t = N.new('ShaderNodeBsdfTranslucent'); L.new(k, t.inputs[0]); x = N.new('ShaderNodeMixShader')
    if falten: L.new(f_, t.inputs['Normal']); x.inputs[0].default_value = durch; q = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], q.inputs[0]); return m

# ---------- Häuser ----------
def altbau(n, X, L, stock, W_, rng, eg=4.2, sh=3.35, achse=2.1, balkon=None, hell=.45):
    """Gründerzeitfassade in der Ebene v = 0, Blick nach −v (u nach rechts): Putz, Gesimse, Fenster mit Faschen, Verdachung und Vorhang, Läden im Erdgeschoss"""
    n.X = X; k = max(1, round(L / achse)); a = L / k; h = eg + stock * sh; n.box((L, .5, h), (L / 2, .25, h / 2), W_['wand'])
    n.box((L + .1, .16, .5), (L / 2, -.08, .25), W_['sockel']); n.box((L + .2, .30, .22), (L / 2, -.15, eg - .1), W_['stuck']); n.box((L + .2, .22, .10), (L / 2, -.11, eg - .32), W_['stuck'])
    for i in range(k):
        u = a * (i + .5); lb = a * .80; an = rng.random() < .8; g = W_['laden'] if an else W_['glas']; n.box((lb, .04, eg - 1.25), (u, -.02, .55 + (eg - 1.25) / 2), g)
        for s_ in (-1, 1): n.box((.12, .16, eg - .5), (u + s_ * (lb / 2 + .06), -.08, eg / 2), W_['stuck'])
        n.box((lb, .10, .08), (u, -.06, eg - 1.35), W_['rahmen']); n.box((.06, .10, eg - 1.3), (u + lb * .18, -.06, eg / 2 - .1), W_['rahmen'])
        for j in range(stock):
            z0 = eg + j * sh + .75; fh = sh - 1.25; fb = 1.02; q = rng.random(); g = W_['warm'] if q < hell * .6 else W_['gelb'] if q < hell * .85 else W_['matt'] if q < hell else W_['glas']
            n.box((fb, .03, fh), (u, -.015, z0 + fh / 2), g)
            if q < hell:
                vb = fb * (.14 + .16 * rng.random())
                for s_ in (-1, 1): n.box((vb, .03, fh), (u + s_ * (fb - vb) / 2, -.034, z0 + fh / 2), W_['vorhang'])
            n.box((.055, .05, fh), (u, -.055, z0 + fh / 2), W_['rahmen']); n.box((fb, .05, .055), (u, -.055, z0 + fh * .68), W_['rahmen'])
            for s_ in (-1, 1): n.box((.13, .13, fh + .1), (u + s_ * (fb / 2 + .065), -.065, z0 + fh / 2), W_['stuck'])
            n.box((fb + .5, .24, .10), (u, -.12, z0 - .06), W_['stuck']); n.box((fb + .44, .16, .14), (u, -.08, z0 + fh + .12), W_['stuck'])
            if j < 2: n.box((fb + .62, .30, .09), (u, -.15, z0 + fh + .36), W_['stuck'])
            if balkon is not None and i == balkon and 0 < j < stock:
                n.box((a * .98, .95, .13), (u, -.475, z0 - .72), W_['stuck'])
                for g_ in range(11): n.box((.028, .028, .85), (u - a * .47 + a * .94 * g_ / 10, -.92, z0 - .23), W_['eisen'])
                n.box((a * .98, .05, .05), (u, -.92, z0 + .21), W_['eisen'])
    for j in range(1, stock): n.box((L + .08, .11, .13), (L / 2, -.055, eg + j * sh + .14), W_['stuck'])
    n.box((L + .5, .62, .20), (L / 2, -.31, h - .06), W_['stuck']); n.box((L + .3, .40, .18), (L / 2, -.20, h - .25), W_['stuck'])
    for i in range(int(L / .62)): n.box((.14, .34, .22), (.31 + i * .62, -.17, h - .43), W_['stuck'])
    n.X = Matrix(); return h
def mansarde(n, x0, x1, y0, y1, z, h, W_, rng, gauben=()):
    """Mansarddach über dem Grundriss; gauben = [(Mitte, 'v' vorn | 'r' rechts | 'l' links)]"""
    e = 1.15; V = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 + e, y0 + e, z + h), (x1 - e, y0 + e, z + h), (x1 - e, y1 - e, z + h), (x0 + e, y1 - e, z + h)]; n.add(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], W_['dach'])
    for c, w in gauben:
        X = Matrix.Translation((c, y0, z)) if w == 'v' else Matrix.Translation((x1, c, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') if w == 'r' else Matrix.Translation((x0, c, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')
        n.X = X; n.box((1.25, 1.3, 1.6), (0, .85, .95), W_['dach']); n.box((1.0, .05, 1.2), (0, .18, .95), W_['warm'] if rng.random() < .6 else W_['glas']); n.box((1.5, 1.5, .12), (0, .80, 1.80), W_['stuck']); n.box((.06, .06, 1.2), (0, .14, .95), W_['rahmen']); n.X = Matrix()
def buero(n, X, L, stock, W_, rng, eg=4.4, sh=3.5, achse=1.55):
    """Bürofassade: helle Natursteinlisenen, Glasfelder von Geschoss zu Geschoss, dahinter erleuchtete Räume mit Deckenleuchten"""
    n.X = X; k = round(L / achse); a = L / k; h = eg + stock * sh; n.box((L, .3, h), (L / 2, .75, h / 2), W_['dunkel'])
    for j in range(-1, stock):
        z0 = eg + j * sh if j >= 0 else 0.; hh = sh if j >= 0 else eg; bl = rng.random(); lauf = 0
        for i in range(k):
            if lauf <= 0: an = rng.random() < (.62 if j >= 0 else .9); lauf = 1 + int(rng.random() * 3); art = W_['buero'] if rng.random() < .6 else W_['buero2']
            lauf -= 1; u = a * (i + .5); n.box((a, .04, hh - .42), (u, .50, z0 + .21 + (hh - .42) / 2), art if an else W_['glas'])
            if an:
                n.box((a * .9, .30, .05), (u, .34, z0 + hh - .30), W_['decke'])
                if rng.random() < .5: n.box((a * .5, .22, .9), (u + a * .1, .36, z0 + .66), W_['dunkel'])
        n.box((L, .60, .42), (L / 2, .30, z0 + hh - .02), W_['stein2'])
    for i in range(k + 1): n.box((.30, .62, h), (a * i, .05, h / 2), W_['stein'])
    for i in range(k):
        for j in range(stock): n.box((.05, .10, sh - .42), (a * (i + .5), .05, eg + j * sh + sh / 2), W_['rahmen'])
    n.box((L + .5, .85, .55), (L / 2, .10, h + .2), W_['stein']); n.X = Matrix(); return h + .47
def baum(name, seed, m_holz, m_laub, blatt=420):
    """Spätherbstbaum in Metern: sechs Stufen feiner Äste, nur noch wenige Blätter"""
    R = np.random.default_rng(seed); n = Netz(name); E = []
    def ast(p, d, l, r, tief):
        q = p + d * l * .5 + R.normal(size=3) * l * .04; e = q + (d + np.array([0, 0, .10]) + R.normal(size=3) * .10) * l * .5; n.zug([p, q, e], [r, r * .86, r * .70], m_holz, 7 if tief > 3 else 4, kappe=False)
        if tief == 0: E.append(e); return
        d2 = e - q; d2 /= np.linalg.norm(d2); k = 3 if tief > 1 else 2; w0 = R.random() * TAU
        for i in range(k):
            s = np.cross(d2, (.3, .2, 1.) if abs(d2[2]) < .9 else (1., 0, 0)); s /= np.linalg.norm(s); t = np.cross(d2, s); w = w0 + TAU * i / k + R.normal() * .3; sp = .42 + .30 * R.random(); v = d2 * math.cos(sp) + (s * math.cos(w) + t * math.sin(w)) * math.sin(sp); ast(e, v / np.linalg.norm(v), l * (.70 + .14 * R.random()), r * .62, tief - 1)
            if tief < 3: E.append(e)
    ast(np.zeros(3), np.array([.02, 0, 1.]), 2.3, .13, 5); V, F = [], []
    for i in range(blatt): p = E[int(R.integers(len(E)))] + R.normal(size=3) * .13; a = R.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, R.normal(size=3)); b /= np.linalg.norm(b); g = .085 * (.7 + .6 * R.random()); k = len(V); V += [p + a * g, p + b * g * .6, p - a * g, p - b * g * .6]; F.append((k, k + 1, k + 2, k + 3))
    n.add(V, F, m_laub); return n
def laterne(hof):
    """Straßenlaterne in Metern: gusseiserner Mast, Laternenkopf mit Haube"""
    n = Netz(N_ + 'laterne'); e, g = M(N_ + 'eisen', '#1a1d20', .5, .6), hof
    n.dreh([(.0, 0), (.17, 0), (.17, .12), (.13, .16), (.12, .62), (.085, .70), (.055, .85), (.045, 2.6), (.060, 2.66), (.040, 2.74), (.036, 3.75), (.075, 3.82), (.03, 3.90)], (0, 0, 0), e, 14); n.zyl((-.30, 0, 3.35), (.30, 0, 3.35), .018, e, 8)
    n.dreh([(.10, 3.90), (.17, 4.42)], (0, 0, 0), g, 8, glatt=False); n.dreh([(0, 3.88), (.11, 3.88), (.11, 3.91), (0, 3.91)], (0, 0, 0), e, 8, glatt=False); n.dreh([(.21, 4.42), (.20, 4.46), (.09, 4.62), (.05, 4.66), (.03, 4.78), (.0, 4.80)], (0, 0, 0), e, 8, glatt=False)
    for i in range(8): a = TAU * i / 8; n.zyl((.105 * math.cos(a), .105 * math.sin(a), 3.90), (.176 * math.cos(a), .176 * math.sin(a), 4.42), .010, e, 5)
    return n

def bau():
    m = Mini(10); rng = np.random.default_rng(12)
    huelle(m, himmel_mat(N_ + 'himmel', [(0, '#b05a3c'), (.32, '#c96a44'), (.43, '#b45a58'), (.56, '#744178'), (.74, '#372a64'), (1, '#151436')], .62, ('#ff9d5c', '#5b3a72', .62), (.02, .44, .44, '#ffb45c', 1.)))
    def lw(n, c, st): return m.glut(leucht(N_ + n, c, st))
    W_ = {'wand': M(N_ + 'putz', '#8a7a63', .9, noise=.05, bump=.2, bscale=90), 'sockel': M(N_ + 'sockel', '#6d665c', .9), 'stuck': M(N_ + 'stuck', '#a3957c', .85), 'rahmen': M(N_ + 'rahmen', '#2c2a2a', .5), 'eisen': M(N_ + 'eisen', '#1a1d20', .5, .6), 'glas': m.glut(M(N_ + 'glas', '#2a2f4a', .10, coat=.5, emit=.35)), 'dach': M(N_ + 'schiefer', '#33353f', .6, noise=.1, bump=.3, bscale=70),
          'warm': lw('warm', '#ffb35e', 2.1), 'gelb': lw('gelb', '#ffd092', 1.7), 'matt': lw('matt', '#c97f3e', .8), 'vorhang': lw('vorhang', '#d98d48', .75), 'laden': lw('laden', '#ffcf94', 2.2), 'dunkel': M(N_ + 'dunkel', '#1c1e24', .7), 'buero': lw('buero', '#ffd49a', 1.0), 'buero2': lw('buero2', '#e6e2f0', .75), 'decke': lw('decke', '#fff3dc', 3.4), 'stein': M(N_ + 'stein', '#74706a', .8, bump=.1, bscale=80), 'stein2': M(N_ + 'stein2', '#5d5f66', .7)}
    WB = dict(W_, wand=M(N_ + 'putz2', '#785a48', .9, noise=.05, bump=.2, bscale=90), stuck=M(N_ + 'stuck2', '#97836c', .85)); WC = dict(W_, wand=M(N_ + 'putz3', '#6e7369', .9, noise=.05, bump=.2, bscale=90), stuck=M(N_ + 'stuck3', '#9a978b', .85))
    dreh90 = Matrix.Rotation(math.pi / 2, 4, 'Z'); drehm = Matrix.Rotation(-math.pi / 2, 4, 'Z')
    # ---- Platz: nasses Pflaster ----
    pf = bpy.data.materials.new(N_ + 'pflaster'); nt, b = nodes(pf); L = nt.links; o_ = _map(nt, (1, 1, 1)); br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = .5
    for k_, v in (('Scale', 1.), ('Brick Width', .019), ('Row Height', .0125), ('Mortar Size', .0011), ('Mortar Smooth', .4), ('Color1', srgb('#56534f')), ('Color2', srgb('#403e3d')), ('Mortar', srgb('#1d1c1c'))): br.inputs[k_].default_value = v
    L.new(o_, br.inputs['Vector']); L.new(_mal(nt, br.outputs[0], _rau(nt, o_, 14, 4, .3, .7, .7, 1.15)), b.inputs['Base Color']); L.new(_rau(nt, o_, 7, 4, .42, .60, .10, .55), b.inputs['Roughness']); L.new(_bump(nt, _r(nt, 'SUBTRACT', 1., br.outputs['Fac']), .5, .0015), b.inputs['Normal'])
    ys = [0., Y0] + list(np.linspace(Y0, 1.195, 9)[1:]); me = bpy.data.meshes.new(N_ + 'platz'); me.from_pydata([(x, y, zg(y)) for y in ys for x in (-.499, .499)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)]); me.materials.append(pf); m.an(link(bpy.data.objects.new(N_ + 'platz', me)))
    # ---- Häuser ----
    A = Raum(N_ + 'altbau'); xa, xb, ya, yb = -4.45, -7.75, 14., 27.; ha = altbau(A, Matrix.Translation((xb, ya, 0)), xa - xb, 3, W_, rng, sh=3.0, eg=3.8, achse=1.65, hell=.72); altbau(A, Matrix.Translation((xa, ya, 0)) @ dreh90, yb - ya, 3, W_, rng, sh=3.0, eg=3.8, balkon=2, hell=.62); mansarde(A, xb, xa, ya, yb, ha, 2.1, W_, rng, [(-6.1, 'v')] + [(16 + 2.9 * i, 'r') for i in range(4)]); A.fertig_(m)
    B = Raum(N_ + 'altbau2'); hb = altbau(B, Matrix.Translation((-4.6, 27.4, 0)) @ dreh90, 14., 3, WB, rng, sh=3.2, eg=4., balkon=1); B.box((3.4, .4, hb), (-6.3, 27.6, hb / 2), WB['wand']); mansarde(B, -8., -4.6, 27.4, 41.4, hb, 2.3, WB, rng, [(29. + 2.7 * i, 'r') for i in range(5)]); B.fertig_(m)
    C = Raum(N_ + 'buero'); hc = buero(C, Matrix.Translation((4.6, 12.6, 0)), 2.8, 3, W_, rng, eg=4.0, sh=3.25, achse=1.4); buero(C, Matrix.Translation((4.6, 25., 0)) @ drehm, 12.4, 3, W_, rng, eg=4.0, sh=3.25); C.box((3.0, 12., .3), (6.0, 18.8, hc - .2), W_['dunkel']); C.fertig_(m)
    E_ = Raum(N_ + 'altbau3'); he = altbau(E_, Matrix.Translation((4.8, 39.5, 0)) @ drehm, 14., 3, WC, rng, sh=3.1, eg=4., balkon=3); E_.box((3.2, .4, he), (6.4, 25.7, he / 2), WC['wand']); mansarde(E_, 4.8, 8., 25.5, 39.5, he, 2.3, WC, rng, [(27 + 2.7 * i, 'l') for i in range(5)]); E_.fertig_(m)
    # ferne Dächer als Schattenriss vor dem Abendhimmel
    fern = M(N_ + 'fern', '#21182c', .95); Z_ = Raum(N_ + 'ferne'); x = -12.
    while x < 11.:
        w = 3.2 + 2.4 * rng.random(); h = 6.5 + 4.5 * rng.random(); Y = 58 + 8 * rng.random()
        if abs(x + w / 2) < 3.2: h *= .55
        Z_.prisma([(x, 0), (x + w, 0), (x + w, h), (x + w / 2, h + w * .55), (x, h)], Y, Y + 3, fern)
        for i in range(int(w / 1.1)):
            for j in range(int(h / 2.2)):
                if rng.random() < .28: Z_.box((.42, .02, .7), (x + .7 + i * 1.05, Y - .02, 1.6 + j * 2.1), W_['matt'])
        if rng.random() < .7: Z_.box((.5, .5, 1.6), (x + w * .72, Y + 1.5, h + w * .30 + .5), fern)
        x += w + .15
    Z_.box((2.0, 2.0, 15.), (-3.4, 70, 7.5), fern); Z_.box((2.3, 2.3, .3), (-3.4, 70, 15.1), fern); Z_.dreh([(1.35, 15.2), (.95, 16.6), (.42, 18.4), (.12, 21.5), (0, 22.6)], (-3.4, 70, 0), fern, 8, glatt=False, a0=math.pi / 8); Z_.box((.5, .05, .9), (-3.4, 68.95, 12.6), W_['warm']); Z_.fertig_(m)
    # ---- Bühne ----
    YB = 33.; sb = sy(ytief(YB)); bx, by, bz = ort(.4, YB); X0 = lage((bx, by, bz), s=sb); st = Netz(N_ + 'buehne'); st.X = X0; schwarz = M(N_ + 'schwarz', '#101114', .6); alu = M(N_ + 'alu', '#9aa0a6', .35, .9); plane = tuch_mat(N_ + 'plane', '#6b3a3f', .35)
    st.box((6.6, 3.2, 1.3), (0, 1.6, .65), schwarz); st.box((6.7, 3.3, .08), (0, 1.6, 1.33), W_['stein2'])
    for sx in (-1, 1):
        for y_ in (.15, 3.0):
            for a_, b_ in ((-.12, -.12), (.12, -.12), (.12, .12), (-.12, .12)): st.zyl((sx * 3.2 + a_, y_ + b_, 1.3), (sx * 3.2 + a_, y_ + b_, 6.0), .028, alu, 6)
            for k_ in range(12): z_ = 1.35 + k_ * .38; st.zyl((sx * 3.2 - .12, y_ - .12, z_), (sx * 3.2 + .12, y_ - .12, z_ + .38), .014, alu, 5)
        for k_ in range(3): st.box((.72, .62, .66), (sx * 3.95, .35, 1.0 + .70 * k_), schwarz, .03); st.dreh([(0, 0), (.24, 0), (.26, .02), (.16, -.06), (0, -.07)], (sx * 3.95, .035, 1.0 + .70 * k_), W_['dunkel'], 14, (0, -1, 0))
        st.box((.95, .8, .8), (sx * 3.95, .4, .30), schwarz, .03)
    for y_ in (.03, .27):
        for z_ in (5.75, 6.0): st.zyl((-3.3, y_, z_), (3.3, y_, z_), .03, alu, 6)
    for k_ in range(17): x_ = -3.2 + k_ * .4; st.zyl((x_, .03, 5.75 if k_ % 2 else 6.), (x_ + .4 if k_ < 16 else x_, .03, 6. if k_ % 2 else 5.75), .015, alu, 5)
    st.box((6.4, .05, 3.9), (0, 3.1, 3.55), plane); par = lw('par', '#ffe2b0', 30.); hofm = m.glut(zusatz_mat(N_ + 'hof', '#ffc98a', .9, _hof)); hofk = m.glut(zusatz_mat(N_ + 'hofk', '#eaf0ff', 1.3, _hof)); HF, HK = Bilder(N_ + 'hoefe', hofm), Bilder(N_ + 'hoefek', hofk)
    for k_ in range(6): x_ = -2.6 + k_ * 1.04; st.dreh([(.0, .0), (.13, .0), (.15, .30), (.13, .30), (.0, .28)], (x_, -.05, 5.55), schwarz, 12, (0, -.8, -.6)); st.dreh([(0, .305), (.125, .305)], (x_, -.05, 5.55), par, 12, (0, -.8, -.6)); HF.q(bx + x_ * sb, by - .012, bz + 5.38 * sb, .062, .062)
    m.an(st.fertig()); fm = stoff_mat()
    for x_, l_, w_ in ((-1.2, 'arme', 'p1'), (.15, 'w3', 'p6'), (1.5, 'steht2', 'p8')): o = m.an(link(bpy.data.objects.new(N_ + 'redner', person(N_ + 'redner_' + w_, w_, l_, 900, fm, FARBEN[4 if w_ == 'p6' else 1])))); o.location = X0 @ Vector((x_, .9 + .3 * abs(x_), 1.372)); o.scale = (sb,) * 3
    mik = Netz(N_ + 'mikro'); mik.X = X0; mik.zyl((.05, .35, 1.37), (.05, .35, 2.85), .018, schwarz, 6); mik.zyl((.05, .35, 2.85), (.05, .55, 2.95), .03, schwarz, 6); m.an(mik.fertig())
    # ---- Laternen, Bäume ----
    lk = lw('lampe', '#ffc37a', 16.); ln = laterne(lk).netz(); LAT = [(-.372, .47), (.400, .44), (-.225, .800), (.230, .770)]
    for x, y in LAT: s = sy(y) * 1.08; m.an(kopie(ln, (x, y, zg(y)), 0., s, N_ + 'laterne')); HF.q(x, y - .3 * s, zg(y) + 4.18 * s, 2.9 * s, 2.9 * s)
    holz_, laub_ = M(N_ + 'rinde', '#2d2622', .95), laubmat(N_ + 'laub', '#8a4a14', '#d9962a', .5)
    for i, (x, y, k_) in enumerate(((-.430, .400, .80), (.440, .360, .76), (-.285, .690, .92), (.290, .665, .90))): o = m.an(kappen(baum(f'{N_}baum{i}', 5 + i, holz_, laub_), lage((x, y, zg(y)), (0, 0, i * 1.3), sy(y) * k_)).fertig((x, y, zg(y)), i * 1.3)); o.scale = (sy(y) * k_,) * 3
    # ---- Schilder und Tücher ----
    pappen = [tuch_mat(N_ + 'pappe', '#b58a57', .22, .16), tuch_mat(N_ + 'weiss', '#f1ece0', .5), tuch_mat(N_ + 'creme', '#eadfc2', .48), tuch_mat(N_ + 'ocker', '#d9a441', .42), tuch_mat(N_ + 'blau', '#7fa3bd', .42), tuch_mat(N_ + 'lachs', '#cf7f68', .42)]; latte = M(N_ + 'latte', '#a98458', .75)
    def schild(name, b_, h_, mat, neig, bieg):
        """Schild an einer Latte, Drehpunkt = Hand (0, 0, 0), Fläche quer zur Blickrichtung, in Metern"""
        n = Netz(name); n.X = Matrix.Rotation(neig, 4, 'Y'); n.box((.028, .018, 1.02), (0, 0, .17), latte); V = [((i / 6 - .5) * b_, -.016 + bieg * ((i / 6 - .5) ** 2) * 4 + d, .42 + h_ * j) for i in range(7) for j in (0, 1) for d in (-.007, 0)]; F = []
        for i in range(6): a = i * 4; F += [(a, a + 4, a + 6, a + 2), (a + 1, a + 3, a + 7, a + 5), (a, a + 1, a + 5, a + 4), (a + 2, a + 6, a + 7, a + 3)]
        F += [(0, 2, 3, 1), (24, 25, 27, 26)]; n.add(V, F, mat); n.box((.05, .006, h_ * .8), (0, .001, .42 + h_ * .45), latte); return n.netz()
    SF = [(.86, .60, 1, .05, .03), (.80, .58, 0, -.07, -.04), (.70, .86, 2, .03, .03), (1.0, .66, 1, -.04, .05), (.84, .60, 3, .09, .02), (.62, .80, 0, -.10, .03), (.90, .62, 4, .02, -.03), (.78, .56, 5, -.05, .04), (.96, .62, 2, .08, .04), (.74, .54, 1, -.12, .02)]; SN = [schild(f'{N_}schild{i}', a, b_, pappen[c], d, e) for i, (a, b_, c, d, e) in enumerate(SF)]
    # ---- Menge ----
    RS = ['#2b3442', '#5a3b2c', '#3b4a3a', '#7d2f2c', '#24262a', '#8c7440']; MZ = ['#2a2c33', '#7a3a30', '#b08a3c', '#4d5a66']; HAND, HOCH = Vector((.385, -.135, 1.90)), Vector((.37, -.345, 1.93))
    def satz(pre, ziel, anz):
        """Netze je Haltung: 'frei' (ohne Schild), 'schild' (Arm hoch mit Latte), 'handy'"""
        S = {'frei': [], 'schild': [], 'handy': []}; i = 0
        for art, lagen, k in (('frei', ['steht', 'steht2', 'schaut', 'arme', 'steht', 'w2'], anz), ('schild', ['f7'], anz), ('handy', ['f5'], max(2, anz // 2))):
            for j in range(k): S[art].append(person(f'{N_}{pre}{art}{j}', f'p{(i * 3 + j) % 10}', lagen[j % len(lagen)], ziel, fm, FARBEN[(i * 5 + j * 3) % 12], RS[(i + j) % 6] if (i + j) % 5 < 3 else None, MZ[(i + j) % 4] if (i * 2 + j) % 5 == 1 else None)); i += 1
        return S
    nah, mittel, fern_ = satz('n', 2600, 8), satz('m', 700, 8), satz('f', 260, 6); TUCH = [(.05, .520, 3.5, .92, 0), (-.185, .365, 2.2, .78, 1), (-.09, .700, 3.2, .95, 2), (.235, .610, 2.2, .85, 1)]
    GP, GS, vorn, handyp, blitz = {}, {}, [], [], []; y = .172; reihe = 0; alte = []
    while y < .865:
        s = sy(y); rand = .452 if y < .60 else min(.452, 4.0 * s); stufe = nah if y < .32 else mittel if y < .60 else fern_; x = -rand + s * .6 * rng.random(); letzt = -9.
        while x < rand:
            px, py = x + (rng.random() - .5) * .14 * s, y + (rng.random() - .5) * .15 * s; x += s * (.61 + .10 * rng.random()); blick_ = math.pi - math.atan2(bx - px, by + .3 - py) * .55 + rng.normal() * .10; q = rng.random()
            frei = all(math.hypot(px - lx, (py - ly)) > .34 * s for lx, ly in LAT + [(-.430, .400), (.440, .360), (-.285, .690), (.290, .665)])
            if not frei: continue
            tuch = any(abs(py - ty) < .75 * s and abs(px - tx) < (tw / 2 + .55) * s for tx, ty, tw, th_, c in TUCH); g_ = s * (.95 + .10 * rng.random()); sp = -1 if rng.random() < .5 else 1; R3 = Matrix.Translation((px, py, zg(py))) @ Matrix.Rotation(blick_, 4, 'Z')
            hand = R3 @ (Vector((HAND.x * sp, HAND.y, HAND.z)) * g_)
            if q < (.40 if y > .22 else .30) and not tuch and hand.x - letzt > 1.02 * s and abs(hand.x) < .455 and all(math.hypot(hand.x - lx, (hand.y - ly)) > .75 * s for lx, ly in LAT) and all(abs(hand.y - a_[1]) > .22 * s or abs(hand.x - a_[0]) > 1.02 * s for a_ in alte): art = 'schild'; letzt = hand.x; alte.append((hand.x, hand.y))
            elif q > .86 and not tuch: art = 'handy'
            else: art = 'frei'
            k_ = int(rng.integers(len(stufe[art]))); sn = int(rng.integers(len(SN)))
            if y < .345:
                o = m.an(link(bpy.data.objects.new(N_ + 'vorn', stufe[art][k_])), bewegt=True); o.location = (px, py, zg(py)); o.scale = (g_ * sp, g_, g_); w = None
                if art == 'schild': w = m.an(link(bpy.data.objects.new(N_ + 'schild_v', SN[sn])), bewegt=True); w.scale = (g_,) * 3
                vorn.append((o, w, blick_, rng.random(6), sp, g_, (px, py, zg(py))))
            else:
                GP.setdefault((id(stufe), art, k_), (stufe[art][k_], []))[1].append((px, py, zg(py), blick_ - math.radians(150), g_))
                if art == 'schild': GS.setdefault((sn, int(rng.integers(2))), []).append((*hand, blick_ - math.radians(150) + rng.normal() * .12, g_))
            if art == 'handy': h_ = R3 @ (Vector((HOCH.x * (sp if y < .345 else 1), HOCH.y, HOCH.z)) * g_); (handyp if rng.random() < .55 else blitz).append((h_, g_, blick_, y < .345))
        y += s * .60; reihe += 1
    gm = [(m.an(streuen(f'{N_}menge{i}', me, P), bewegt=True), rng.random() * TAU) for i, (me, P) in enumerate(GP.values())]; gs = [(m.an(streuen(f'{N_}schilder{i}', SN[k[0]], P), bewegt=True), rng.random() * TAU) for i, (k, P) in enumerate(GS.items())]
    # Handys: Bildschirme (zur Kamera) und Taschenlampen
    schirm = m.glut(funkel(N_ + 'schirm', '#a9c4ff', 3.2)); led = m.glut(funkel(N_ + 'led', '#f2f6ff', 40.)); HY = Netz(N_ + 'handys')
    for h_, g_, bl, v_ in handyp: HY.X = Matrix.Translation(h_) @ Matrix.Rotation(bl, 4, 'Z') @ Matrix.Rotation(-.12, 4, 'X') @ Matrix.Scale(g_, 4); HY.box((.155, .012, .078), (0, 0, .03), schwarz, .004); HY.box((.146, .002, .070), (0, .0085, .03), schirm)
    for h_, g_, bl, v_ in blitz: HY.X = Matrix.Translation(h_) @ Matrix.Scale(g_, 4); HY.box((.078, .014, .155), (0, 0, .05), schwarz, .004); HY.box((.030, .006, .030), (0, -.011, .10), led); HK.q(h_.x, h_.y - .02 * g_ - .0012, h_.z + .10 * g_, .34 * g_, .34 * g_)
    o = m.an(HY.fertig()); o.visible_diffuse = False
    # große Tücher zwischen zwei Latten, wandernde Welle über zwei Formschlüssel
    TB = []; tm = [tuch_mat(N_ + 'tuch0', '#efe6d2', .5, falten=.7), tuch_mat(N_ + 'tuch1', '#e8d6ae', .5, falten=.7), tuch_mat(N_ + 'tuch2', '#ece4da', .5, falten=.7)]
    for i, (x, y, b_, h_, c) in enumerate(TUCH):
        s = sy(y); nx, nz = 36, 8; U, W3 = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1), indexing='ij'); fest = np.sin(math.pi * U) ** .6; durch = -.10 * np.sin(math.pi * U) * (1.1 - .5 * W3); basis = np.stack([(U - .5) * b_ * (1 - .012), .03 * np.sin(U * 21 + W3 * 3) * fest, 2.02 + h_ * W3 + durch], -1).reshape(-1, 3); f = (fest * (.6 + .5 * (1 - W3))).ravel(); ph = (U * TAU * b_ / 1.9 + W3 * 1.3).ravel()
        g = lambda a, b: a * (nz + 1) + b; me = bpy.data.meshes.new(f'{N_}tuch{i}'); me.from_pydata(basis.tolist(), [], [(g(a, b), g(a + 1, b), g(a + 1, b + 1), g(a, b + 1)) for a in range(nx) for b in range(nz)]); me.polygons.foreach_set('use_smooth', np.ones(nx * nz, bool)); me.materials.append(tm[c]); o = m.an(link(bpy.data.objects.new(f'{N_}tuch{i}', me)), bewegt=True); o.location = (x, y, zg(y)); o.scale = (s,) * 3; o.shape_key_add(name='Basis'); K_ = []
        for fu in (np.sin, np.cos): k = o.shape_key_add(name='w'); p = basis.copy(); p[:, 1] += .11 * fu(ph) * f; p[:, 2] += .03 * fu(ph * .7 + 1) * f; k.data.foreach_set('co', p.ravel()); k.slider_min = -1.; k.value = 0.; m.vals.append((k, 'value')); K_.append(k)
        la = Netz(N_ + 'tuchlatte'); [la.zyl((sx * b_ / 2 * .994, .024, .95), (sx * b_ / 2 * .994, .024, 2.06 + h_), .017, latte, 8) for sx in (-1, 1)]; m.an(la.fertig(), eltern=o); TB.append((o, K_, 2.2 + .5 * rng.random(), rng.random() * TAU, (x, y, zg(y))))
        for sx in (-1, 1):                                             # zwei Träger, Hand an der Latte (Lage f3: Hand vorn auf 1,35 m)
            w = person(f'{N_}traeger{i}{sx}', f'p{(i * 2 + (sx > 0)) % 10}', 'f3', 2200 if y < .35 else 900, fm, FARBEN[(i * 4 + sx) % 12], RS[i % 6] if sx > 0 else None); p = m.an(link(bpy.data.objects.new(N_ + 'traeger', w))); p.rotation_euler = (0, 0, math.pi); p.scale = (s,) * 3; p.location = (x + (sx * b_ / 2 * .994 + .285) * s, y + (.024 - .555) * s, zg(y)); p.location.z = zg(p.location.y)
    HF.fertig(m); HK.fertig(m)
    # Dunst über der Menge vor der Bühne
    du = m.glut(zusatz_mat(N_ + 'dunst', '#ff9a55', .16, _dunst)); D1 = Bilder(N_ + 'dunst', du); D1.q(0, .88, .50, .56, .42); D1.q(0, .66, .42, .80, .40); D1.fertig(m)
    # ---- Laub: am Boden und fallend ----
    lb = Netz(N_ + 'laub_boden')
    for i in range(170): x, y = (rng.random() - .5) * .96, .01 + rng.random() ** 1.3 * .20; a = rng.random() * TAU; g_ = .0052 * (.7 + .6 * rng.random()); c, s_ = math.cos(a) * g_, math.sin(a) * g_; z = zg(y) + .0022 + .001 * rng.random(); lb.add([(x + c, y + s_, z), (x - s_ * .55, y + c * .55, z + .0014), (x - c, y - s_, z), (x + s_ * .55, y - c * .55, z + .0008)], [(0, 1, 2, 3)], laub_)
    m.an(lb.fertig()); bl = Netz(N_ + 'blatt'); bl.add([(.005, 0, 0), (0, .0028, .0012), (-.005, 0, 0), (0, -.0028, .0012)], [(0, 1, 2, 3)], laub_); bl = bl.netz(); BL = []
    for i in range(34): se = -1 if rng.random() < .5 else 1; x, y = se * (.20 + .26 * rng.random()), .20 + .42 * rng.random(); o = m.an(link(bpy.data.objects.new(N_ + 'fallblatt', bl)), bewegt=True); BL.append((o, x, y, zg(y) + 1.9 * sy(y), rng.random(), .030 + .018 * rng.random(), rng.random(3) * TAU, (rng.random(3) - .5) * 4 + .5))
    # ---- Licht ----
    m.lampe((.02, 1.09, .68), (0, .30, .20), .30, 24., '#ff9a52', .18); m.lampe((bx, by - .02, bz + 5.6 * sb), (0, .45, .18), .14, 3.2, '#ffd7a0', .05); m.lampe((0, .04, 1.18), (0, .50, .20), .55, 7.0, '#b1a6dc')
    for x, y in LAT[:2]: m.lampe((x * .97, y - .02, zg(y) + 4.05 * sy(y)), (0, .3, 0), .012, .55, '#ffbf78', art='POINT')
    m.lampe((-.30, .16, .95), (.05, .40, .15), .20, 4.0, '#d6bff0')
    # ---- Bewegung ----
    zt = .92
    def bewegung(t):
        for o, w, bl_, r, sp, g_, p in vorn:
            w1, w2 = 1.1 + .7 * r[0], .7 + .5 * r[1]; lx, ly, rz = .022 * math.sin(w1 * t + r[2] * TAU), .030 * math.sin(w2 * t + r[3] * TAU), bl_ + .09 * math.sin(.55 * w2 * t + r[4] * TAU); o.rotation_euler = (lx, ly, rz); o.location = (p[0], p[1], p[2] + .010 * g_ * (1 + math.sin(2 * w1 * t + r[5] * TAU)))
            if w: E = Euler((lx, ly, rz)).to_matrix(); w.location = Vector(o.location) + E @ (Vector((HAND.x * sp, HAND.y, HAND.z)) * g_); w.rotation_euler = (lx + .07 * math.sin(1.3 * w1 * t + r[5] * TAU), ly + .10 * math.sin(1.15 * w1 * t + r[3] * 5), bl_ + .10 * math.sin(.5 * w1 * t + r[0] * 9))
        for i, (o, ph) in enumerate(gm): o.location = (.0010 * math.sin(.9 * t + ph), 0, .0007 * (1 + math.sin((1.9 + .06 * i) * t + ph)))
        for i, (o, ph) in enumerate(gs): o.location = (.0030 * math.sin((1.1 + .07 * i) * t + ph), 0, .0018 * math.sin((1.7 + .09 * i) * t + ph * 2))
        for o, K_, w, ph, p in TB: K_[0].value = math.cos(w * t + ph); K_[1].value = -math.sin(w * t + ph); o.rotation_euler = (0, .012 * math.sin(.8 * t + ph), 0)
        for o, x, y, zb, ph, v, a, w in BL: u = (ph + t * v / (zt - zb)) % 1.; z = zt - u * (zt - zb); o.location = (x + .022 * math.sin(z * 24 + a[0]), y + .012 * math.sin(z * 19 + a[1]), z); o.rotation_euler = (a[0] + w[0] * t, a[1] + w[1] * t, a[2] + w[2] * t); o.scale = (max(1e-4, ss(zt - .005, zt - .06, z) * ss(zb + .005, zb + .03, z)),) * 3
    m.bewegung = bewegung; bewegung(0.)
    f_ = lambda t: 9 * math.tanh(t / 9)
    m.kam['nah'] = lambda t: ((-.050 + .010 * f_(t), -.50 + .036 * f_(t), .560 + .004 * f_(t)), (.005, .60, .450), 43.5)
    m.kam['detail'] = lambda t: ((-.10, -.12, .30), (.03, .30, .22), 43.5)
    return m
