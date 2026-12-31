# Juli: „Spanien wird Weltmeister“. Offene Arena in der Dämmerung, volle Ränge, Flutlicht, in der Mitte ein frei gestalteter goldener Pokal mit zwei Henkeln, rot-gelbes Konfetti.
# Aufbau: Schüssel = Umriss C(u) (gerundetes U, offen zur Kamera), nach außen um d versetzt, Höhe z; vorn niedrig, hinten hoch. Zuschauer sind verknüpfte Kopien auf Dreiecksflächen (streuen).
from rb import *
from netzbau import *
import figuren as fg
N_ = 'm07_'
MITTE = (0., .50)                                    # Pokal steht hier
R_ = np.random.default_rng(7)

# ---------- Helfer ----------
def himmel_mat(name, stufen, glut, wolke=('#f0a070', .35), glanz=(0., .36, .55, '#ffb070', .5)):
    """Abendhimmel in Objektkoordinaten: Verlauf, dünne Wolkenstreifen (Farbe, Stärke), Glanz (x, z, Radius, Farbe, Stärke) am Horizont"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], s.inputs[0])
    r = N.new('ShaderNodeMapRange'); r.inputs['From Max'].default_value = H; L.new(s.outputs[2], r.inputs['Value']); c = N.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'EASE'; e = c.color_ramp.elements
    while len(e) < len(stufen): e.new(.5)
    for i, (p, f) in enumerate(stufen): e[i].position = p; e[i].color = srgb(f)
    L.new(r.outputs[0], c.inputs[0]); k = c.outputs[0]
    v = _map(nt, (2.2, 2.2, 15.)); w = _rau(nt, v, 1.6, 6, .50, .74, 0, wolke[1], .5); hz = _r(nt, 'MULTIPLY', _bereich(nt, s.outputs[2], .95, .40), _bereich(nt, s.outputs[1], .86, 1.10)); wf = N.new('ShaderNodeMath'); wf.operation = 'MULTIPLY'; L.new(w, wf.inputs[0]); L.new(hz, wf.inputs[1]); k = _misch(nt, wf.outputs[0], k, wolke[0])
    d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0, 1.5); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], d.inputs[0]); d.inputs[1].default_value = (glanz[0], 0, glanz[1] * 1.5); k = _misch(nt, _bereich(nt, d.outputs['Value'], glanz[2], .0, 0., glanz[4]), k, glanz[3])
    k = _mal(nt, k, _bereich(nt, s.outputs[1], -.1, .95, .42, 1.)); L.new(k, b.inputs['Base Color']); L.new(k, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut; b.inputs['Roughness'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = 0.; return m
def funkel(name, farbe, st):
    """kleiner Leuchtpunkt: nur sichtbar, beleuchtet nichts (kein Rauschen)"""
    m = leucht(name, farbe, st); m.cycles.emission_sampling = 'NONE'; return m
def zusatz_mat(name, farbe, st, bau_):
    """durchsichtiger Leuchtstoff (addiert Licht): bau_(nt) gibt den Verlauf 0 … 1 zurück; Stärke = Knoten Emission (für licht(k))"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); a = N.new('ShaderNodeAddShader'); c = N.new('ShaderNodeVectorMath'); c.operation = 'SCALE'; c.inputs[0].default_value = srgb(farbe)[:3]
    L.new(bau_(nt), c.inputs['Scale']); L.new(c.outputs[0], e.inputs['Color']); e.inputs['Strength'].default_value = st; L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs['Surface']); m.cycles.emission_sampling = 'NONE'; return m
def _uv(nt): u = nt.nodes.new('ShaderNodeUVMap'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(u.outputs[0], s.inputs[0]); return s.outputs
def _r(nt, op, a, b=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def _hof(nt):
    """runder Lichthof auf einem Quadrat (UV 0–1): heller Kern, langer weicher Auslauf bis genau 0"""
    u = _uv(nt); d = _r(nt, 'SQRT', _r(nt, 'ADD', _r(nt, 'POWER', _r(nt, 'SUBTRACT', u[0], .5), 2.), _r(nt, 'POWER', _r(nt, 'SUBTRACT', u[1], .5), 2.))); a = _bereich(nt, d, .5, .0); return _r(nt, 'POWER', a, 3.2)
def _kegel(nt):
    """weicher Lichtkegel: u quer (Mitte .5), v längs (0 = Lampe)"""
    u = _uv(nt); q = _r(nt, 'SUBTRACT', 1., _r(nt, 'ABSOLUTE', _r(nt, 'MULTIPLY_ADD', u[0], 2.))); return _r(nt, 'MULTIPLY', _r(nt, 'POWER', q, 1.7), _r(nt, 'MULTIPLY', _bereich(nt, u[1], 1., .05), _bereich(nt, u[1], -.02, .06)))
def tafel(name, P, m, nu=1, nv=1):
    """viereckige Fläche aus vier Ecken (unten links, unten rechts, oben rechts, oben links) mit UV 0–1, fein geteilt"""
    P = np.array(P, float); V, F, UV = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1): u, v = i / nu, j / nv; V.append(tuple((P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v))
    g = lambda i, j: j * (nu + 1) + i
    for j in range(nv):
        for i in range(nu): F.append((g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1))); UV.append([(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)])
    o = meshob(name, V, F, UV, [0] * len(F), [m]); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def schlank(name, wer, lage, ziel, m, hemd=None):
    """Figur mit rund `ziel` Flächen; Farbe im Attribut Col, Alpha = 1 dort, wo das Oberteil ist (dort färbt der Stoff je Kopie anders)"""
    q = fg._netz(wer, lage); o = link(bpy.data.objects.new('x', q)); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ziel / len(q.polygons); bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    n = len(r.vertices); V = np.zeros(n * 3); r.vertices.foreach_get('co', V); V = V.reshape(-1, 3); C = np.zeros(n * 4, np.float32); a = r.color_attributes['Col']; a.data.foreach_get('color', C); C = C.reshape(-1, 4); p = fg.punkte(wer, lage); c0 = fg._daten(wer)[1]; k = (p[:, 2] > 1.) & (p[:, 2] < 1.35) & (abs(p[:, 0]) < .14); t = np.median(c0[k], 0)
    C[:, 3] = (np.abs(C[:, :3] - t).sum(1) < .35 * max(.3, t.sum())) & (V[:, 2] > .75); a.data.foreach_set('color', C.ravel()); r.materials.clear(); r.materials.append(m); r.name = name; return r

# ---------- Stoffe ----------
def fan_mat():
    """Kleidung der Zuschauer: Oberteil je Kopie rot, gelb, weiß, dunkel; leicht selbstleuchtend, damit die Ränge im Abendlicht nicht zulaufen"""
    m = bpy.data.materials.new(N_ + 'fan'); nt, b = nodes(m); N, L = nt.nodes, nt.links; a = N.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; oi = N.new('ShaderNodeObjectInfo'); c = N.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'CONSTANT'; e = c.color_ramp.elements
    S = [(0, '#b5121b'), (.30, '#8f0f18'), (.44, '#d21f22'), (.56, '#f1b51c'), (.72, '#e09a12'), (.80, '#e8e4dc'), (.87, '#1d2536'), (.94, '#3b3f49')]
    while len(e) < len(S): e.new(.5)
    for i, (p, f) in enumerate(S): e[i].position = p; e[i].color = srgb(f)
    L.new(oi.outputs['Random'], c.inputs[0]); k = _misch(nt, a.outputs['Alpha'], a.outputs['Color'], c.outputs[0]); L.new(k, b.inputs['Base Color']); L.new(k, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .10; b.inputs['Roughness'].default_value = .8; m.cycles.emission_sampling = 'NONE'; return m
def rasen_mat():
    """Mähstreifen quer und längs, feines Korn, abgetretene Stellen"""
    m = bpy.data.materials.new(N_ + 'rasen'); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], s.inputs[0])
    def band(v, breite, off):
        w = _r(nt, 'PINGPONG', _r(nt, 'ADD', v, off), breite); return _bereich(nt, w, breite * .5 - .0012, breite * .5 + .0012)
    q = band(s.outputs[1], .058, .5); l = band(s.outputs[0], .0788, .5 * .0788 + .788)
    k = _misch(nt, q, '#285f20', '#457f30'); k = _mal(nt, k, _bereich(nt, l, 0, 1, .86, 1.12)); o = tc.outputs['Object']; k = _mal(nt, k, _rau(nt, o, 9, 5, .3, .7, .86, 1.12)); k = _mal(nt, k, _rau(nt, _map(nt, (1, .55, 1)), 420, 3, .3, .7, .70, 1.28)); L.new(k, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .25; b.inputs['Sheen Weight'].default_value = .15; L.new(_bump(nt, _rau(nt, _map(nt, (1, .6, 1)), 380, 3, .3, .7), .6, .003), b.inputs['Normal']); return m
def gold_mat(name, rau, streu, c='#ffdc7a', matt=0.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; b.inputs['Metallic'].default_value = 1.; o = _map(nt, (1, 1, 1)); L.new(_mal(nt, _misch(nt, _rau(nt, o, 7, 4, .35, .7), c, '#f6c65c'), _rau(nt, o, 30, 4, .3, .7, .92, 1.05)), b.inputs['Base Color'])
    L.new(_rau(nt, o, 14, 6, .3, .72, max(.03, rau - streu), rau + streu), b.inputs['Roughness'])
    L.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .045; m.cycles.emission_sampling = 'NONE'       # tiefste Stellen bleiben golden statt schwarz
    if matt: L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 60)), 12, 4, .3, .7), matt, .0006), b.inputs['Normal'])
    return m

# ---------- Pokal ----------
def pokal(gold, matt):
    """frei gestalteter Henkelpokal, Fuß auf z = 0, Höhe .52: gestufter Fuß, Nodus, unten gerippte Kuppa, mattes Band mit Lorbeerrelief, geschweifte Henkel mit Volute"""
    S, Q = .52, .80; n = 128
    A = [(.0, .0), (.250, .0), (.256, .006), (.256, .022), (.246, .030), (.232, .032), (.230, .046), (.222, .052), (.206, .058), (.170, .078), (.128, .108), (.092, .142), (.070, .176), (.060, .200), (.062, .206), (.078, .210), (.082, .217), (.078, .224), (.066, .228), (.074, .240), (.090, .252), (.096, .266), (.090, .280), (.074, .292), (.062, .302), (.066, .306), (.080, .310), (.082, .317), (.078, .323), (.070, .326)]
    G = [(.085, .334), (.130, .350), (.172, .374), (.206, .406), (.231, .444), (.248, .486), (.258, .520)]
    B = [(.262, .524), (.268, .528), (.268, .540), (.262, .544), (.2625, .560), (.262, .640), (.2615, .720), (.263, .742), (.269, .746), (.269, .756), (.264, .760), (.268, .800), (.277, .850), (.291, .900), (.308, .945), (.322, .972), (.330, .984), (.333, .994), (.328, 1.0), (.318, .996), (.300, .950), (.280, .890), (.262, .800), (.250, .640), (.230, .500), (.150, .400), (.0, .380)]
    N = Netz(N_ + 'pokal'); g = lambda P: [(r * Q * S, z * S) for r, z in P]
    def fein(P, k):
        """Profil nachglätten (Catmull-Rom), harte Stufen bleiben, weil dort die Punkte dicht liegen"""
        P = np.array(P); R = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; m = k if np.linalg.norm(c - b) > .02 else 1
            for j in range(m): t = j / m; R.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        return R + [tuple(P[-1])]
    N.dreh(g(fein(A, 3)), (0, 0, 0), gold, n)
    # gerippte Kuppa: 16 Züge, laufen oben glatt aus
    P = fein([A[-1]] + G + [B[0]], 4); V = []; K = len(P); a = np.arange(n * 2) / (n * 2) * TAU
    for i, (r, z) in enumerate(P): u = i / (K - 1); tief = .085 * math.sin(math.pi * min(1., u * 1.06)) ** .8 if u * 1.06 < 1 else 0.; rr = r * (1 - tief * (1 - np.abs(np.cos(a * 10)) ** .75)); V.append(np.stack([rr * np.cos(a) * Q * S, rr * np.sin(a) * Q * S, np.full(len(a), z * S)], 1))
    k = len(a); N.add(np.concatenate(V), [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(K - 1) for i in range(k)], gold, True)
    BF = fein(B, 3); z0, z1 = .545, .741; band = [p for p in BF if z0 <= p[1] <= z1 and p[0] > .255 and BF.index(p) < 40]; i0, i1 = BF.index(band[0]), BF.index(band[-1]); N.dreh(g(BF[:i0 + 1]), (0, 0, 0), gold, n); N.dreh(g(BF[i0:i1 + 1]), (0, 0, 0), matt, n); N.dreh(g(BF[i1:]), (0, 0, 0), gold, n)
    def perle(p, r):
        ph = np.linspace(0, math.pi, 6); N.dreh([(max(1e-5, r * math.sin(x)), -r * math.cos(x)) for x in ph], p, gold, 8)
    for i in range(44): w = TAU * i / 44; perle((.2685 * Q * S * math.cos(w), .2685 * Q * S * math.sin(w), .534 * S), .0030)
    for i in range(40): w = TAU * i / 40; perle((.236 * Q * S * math.cos(w), .236 * Q * S * math.sin(w), .0395 * S), .0028)
    # Lorbeerrelief auf dem matten Band, vorn und hinten
    def blatt(w, z, dreh, l, b):
        rr = .2625 * Q * S; T = np.array([-math.sin(w), math.cos(w), 0]); U = np.array([0, 0, 1.]); R = np.array([math.cos(w), math.sin(w), 0]); d = math.cos(dreh) * T + math.sin(dreh) * U; q = -math.sin(dreh) * T + math.cos(dreh) * U; V = []; c = np.array([rr * math.cos(w), rr * math.sin(w), z])
        for s, br in ((0, 0), (.2, .62), (.45, 1.), (.72, .74), (1., 0)):
            for v in (-1, 0, 1): p = c + d * l * (s - .5) + q * b * br * v; h = .0022 * (1 - abs(v)) * (1 if br else .4) + .0002; e = p[:2] / np.linalg.norm(p[:2]); V.append((*(e * (rr + h)), p[2]))
        N.add(V, [(j * 3 + i, j * 3 + i + 1, (j + 1) * 3 + i + 1, (j + 1) * 3 + i) for j in range(4) for i in range(2)], gold, True)
    for v0 in (-math.pi / 2, math.pi / 2):
        for s in (-1, 1):
            for i in range(9):
                p = i / 8; ph = -math.pi / 2 + s * (.22 + p * 2.35); x, z = .040 * math.cos(ph), .0415 * math.sin(ph); w = v0 + x / (.2625 * Q * S); tang = ph + s * math.pi / 2
                for q in (-1, 1): blatt(w + q * .0052 * math.cos(ph) / (.2625 * Q * S), .6425 * S + z + q * .0052 * math.sin(ph), tang - q * .55 * s, .0165 * (1 - .25 * p), .0036)
    # Henkel
    def bogen(P, m=10):
        P = [np.array(p, float) for p in P]; R = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for j in range(m): t = j / m; R.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        return R + [P[-1]]
    H1 = [(.262, .868), (.300, .915), (.362, .950), (.425, .930), (.458, .868), (.452, .790), (.420, .712), (.372, .640), (.318, .575), (.272, .515), (.244, .462)]
    spir = [(.244 + .036 + (.036 - .0030 * i) * math.cos(math.pi + i * .52), .462 + (.036 - .0030 * i) * math.sin(math.pi + i * .52)) for i in range(1, 11)]
    kopf = [(.300 + (.033 - .0028 * i) * math.cos(1.9 + i * .55) + .020, .950 + .030 + (.033 - .0028 * i) * math.sin(1.9 + i * .55)) for i in range(0, 10)]
    for s in (-1, 1):
        P = bogen(H1); K = len(P); R = [(.0105 + .0070 * math.sin(math.pi * min(1, i / (K - 1) * 1.05)) ** .8) * S * 1.15 for i in range(K)]; N.zug([(s * x * Q * S * 1.02, 0, z * S) for x, z in P], R, gold, 14)
        P = bogen([(.250, .470), (.244, .462)] + spir, 4); K = len(P); N.zug([(s * x * Q * S * 1.02, 0, z * S) for x, z in P], [(.0125 - .0065 * i / (K - 1)) * S for i in range(K)], gold, 12); perle((s * P[-1][0] * Q * S * 1.02, 0, P[-1][1] * S), .0056)
        # Blatt auf der Henkelschulter
        for i, (x, z, r) in enumerate(((.405, .955, .0060), (.428, .962, .0048), (.447, .958, .0036))): perle((s * x * Q * S * 1.02, 0, z * S), r)
    return N

# ---------- Schüssel ----------
VORN, ACH, BCH, YM = .085, .335, .375, .475                 # vordere Kante, halbe Innenbreite, Tiefe der Rundung, Mittelpunkt der Rundung
def umriss(n=190):
    """innere Kante der Ränge als Punkte mit Außennormale, gleichmäßig verteilt (rechts vorn → hinten → links vorn)"""
    th = np.linspace(0, math.pi, 600); e = 2 / 3.1; x = ACH * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** e; y = YM + BCH * np.sin(th) ** e; P = np.concatenate([np.stack([np.full(60, ACH), np.linspace(VORN, YM, 60, endpoint=False)], 1), np.stack([x, y], 1), np.stack([np.full(60, -ACH), np.linspace(YM, VORN, 61)[1:]], 1)])
    P = P[np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6])]; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s = np.linspace(0, l[-1], n); P = np.stack([np.interp(s, l, P[:, 0]), np.interp(s, l, P[:, 1])], 1)
    T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; Nn = np.stack([T_[:, 1], -T_[:, 0]], 1); return P, Nn, s
def weite(P, Nn, rand=.006):
    """Abstand bis zur Innenhaut des Fachs entlang der Normalen (gerundete hintere Ecken, Halbmesser .22)"""
    W_ = []
    for p, q in zip(P, Nn):
        a, b = 0., 1.
        for _ in range(30):
            m = (a + b) / 2; x, y = abs(p[0] + q[0] * m), p[1] + q[1] * m; ok = x < .5 - rand and y < T - rand
            if x > .28 and y > T - .22: ok = ok and math.hypot(x - .28, y - (T - .22)) < .22 - rand
            a, b = (m, b) if ok else (a, m)
        W_.append(a)
    return np.array(W_)
def profil():
    """Reihen als (d, z, Art): d 0 … 1 nach außen, z 0 … 1 nach oben. Art: sitz, gang, wand, licht"""
    R = []; d, z = .035, .035
    for tier, (n, st) in enumerate(((10, .0165), (9, .0245), (10, .0335))):
        for i in range(n): R.append((d, z, tier)); d += .0305; z += st
        d += .012; z += .060
    return R, d
def bau():
    m = Mini(7); W_ = {}
    huelle(m, himmel_mat(N_ + 'himmel', [(0, '#26325a'), (.28, '#525c8e'), (.42, '#3d5088'), (.66, '#1b3064'), (1, '#0b1638')], .42, ('#d98a78', .34), (0., .33, .52, '#ffa552', 1.)))
    beton = M(N_ + 'beton', '#4a4e58', .85, noise=.1, nscale=40, bump=.15, bscale=120); dunkel = M(N_ + 'dunkel', '#1b1e26', .7); stahl = M(N_ + 'stahl', '#8f959d', .4, .8); weiss = M(N_ + 'linie', '#eef0ea', .8)
    band_r = m.glut(leucht(N_ + 'band_rot', '#e0231c', 1.5)); band_g = m.glut(leucht(N_ + 'band_gelb', '#ffb81f', 1.7)); kante = m.glut(leucht(N_ + 'kante', '#ffe6bd', 3.)); warm = m.glut(leucht(N_ + 'gang', '#ffb467', 1.6))
    # ---- Rasen und Linien ----
    me = bpy.data.meshes.new(N_ + 'rasen'); me.from_pydata([(-.5, 0, 0), (.5, 0, 0), (.5, .9, 0), (-.5, .9, 0)], [], [(0, 1, 2, 3)]); me.materials.append(rasen_mat()); m.an(link(bpy.data.objects.new(N_ + 'rasen', me)))
    L = Netz(N_ + 'linien'); zl, b2 = .0024, .0017
    def strich(x0, y0, x1, y1): L.flach([(min(x0, x1) - b2, min(y0, y1) - b2, zl), (max(x0, x1) + b2, min(y0, y1) - b2, zl), (max(x0, x1) + b2, max(y0, y1) + b2, zl), (min(x0, x1) - b2, max(y0, y1) + b2, zl)], weiss)
    def kreis(cx, cy, r, a0, a1, n=96):
        A = np.linspace(math.radians(a0), math.radians(a1), n + 1); V = [(cx + (r + s * b2) * math.cos(a), cy + (r + s * b2) * math.sin(a), zl) for a in A for s in (-1, 1)]; L.add(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], weiss)
    sx, yt = .300, .822; strich(-sx, .02, -sx, yt); strich(sx, .02, sx, yt); strich(-sx + .004, yt, sx - .004, yt); strich(-sx + .004, MITTE[1], -.187, MITTE[1]); strich(.187, MITTE[1], sx - .004, MITTE[1]); kreis(*MITTE, .183, 0, 360)
    strich(-.165, yt - .115, -.165, yt - .004); strich(.165, yt - .115, .165, yt - .004); strich(-.161, yt - .115, .161, yt - .115); strich(-.075, yt - .04, -.075, yt - .004); strich(.075, yt - .04, .075, yt - .004); strich(-.071, yt - .04, .071, yt - .04)
    m.an(L.fertig())
    tor = Netz(N_ + 'tor'); tb, th, tt = .042, .032, .022
    for s in (-1, 1): tor.zyl((s * tb, yt, 0), (s * tb, yt, th), .0013, weiss, 8); tor.zyl((s * tb, yt + tt, 0), (s * tb, yt + tt * .5, th), .0006, stahl, 6)
    tor.zyl((-tb, yt, th), (tb, yt, th), .0013, weiss, 8); netzm = zusatz_mat(N_ + 'netz', '#dfe6ee', .10, lambda nt: _bereich(nt, _uv(nt)[1], -1., 2.)); m.glut(netzm); m.an(tor.fertig()); m.an(tafel(N_ + 'tornetz', [(-tb, yt + tt, .001), (tb, yt + tt, .001), (tb, yt + tt * .5, th), (-tb, yt + tt * .5, th)], netzm))
    # ---- Ränge ----
    P, Nn, s = umriss(); dm = weite(P, Nn); R, dg = profil(); n = len(P); tief = np.minimum(.300, dm - .002); hoch = .15 + (.365 - .15) * np.array([ss(.06, .80, y) for y in P[:, 1]]); zm = R[-1][1] + .05
    def pt(i, d, z, dz=0.): k = min(1., d / dg); return (P[i, 0] + Nn[i, 0] * tief[i] * k, P[i, 1] + Nn[i, 1] * tief[i] * k, z / zm * hoch[i] + dz)
    B = Netz(N_ + 'raenge')
    def streif(q0, q1, mat): B.add([pt(i, *q) for i in range(n) for q in (q0, q1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], mat, [True] * (n - 1))
    # Bande am Spielfeldrand: Leuchtband in Rot und Gelb, ohne Schrift
    def bande(d, z0, z1, breit=9):
        V = [pt(i, d, z) for i in range(n) for z in (z0, z1)]
        for q, mt in ((0, band_r), (1, band_g)): F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1) if ((i // breit) % 2) == q]; B.add(V, F, mt)
        streif((d, z1), (d + .004, z1), dunkel)
    bande(.004, 0., .030, 14); streif((.008, .030), (.034, .0305), beton)
    for j, (d, z, t_) in enumerate(R):
        vor = R[j - 1] if j else None
        if vor is None or vor[2] != t_:                    # Brüstung mit Leuchtband vor jedem Rang
            zu = .030 if vor is None else vor[1]; dv = d - .006
            if vor is not None:
                streif((vor[0] + .0305, vor[1]), (dv, vor[1]), beton); streif((dv, zu), (dv, z - .024), dunkel); V = [pt(i, dv - .0012, q) for i in range(n) for q in (z - .022, z - .004)]
                for q, mt in ((0, band_g), (1, band_r)): B.add(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1) if ((i // 23) % 2) == q], mt)
                streif((dv, z - .024), (dv, z), dunkel)
            else: streif((dv, .030), (dv, z), beton)
            streif((dv, z), (d, z), beton)
        else: streif((d, vor[1]), (d, z), beton)
        streif((d, z), (d + .0305, z), beton)
    de = R[-1][0] + .0305; ze = R[-1][1]; streif((de, ze), (de, zm), dunkel); streif((de, zm), (dg, zm), beton); streif((de - .001, zm + .001), (de - .001, zm + .009), kante)
    # Schnittflächen vorn: Betonquerschnitt mit beleuchteten Umgängen
    for i, q in ((0, 1), (n - 1, -1)):
        prof = [(.004, 0.)] + [(.004, .030)]
        for j, (d, z, t_) in enumerate(R): prof += [(d, prof[-1][1]), (d, z), (d + .0305, z)]
        prof += [(dg, prof[-1][1]), (dg, 0.)]; V = [pt(i, d, z) for d, z in prof]; B.flach(V[::q], beton)
        for d0, d1, z0, z1 in ((.30, .56, .03, .125), (.66, .90, .03, .125), (.66, .90, .20, .33)):
            q4 = [pt(i, d0, z0), pt(i, d1, z0), pt(i, d1, z1), pt(i, d0, z1)]; B.flach([(x, y - .0024, z) for x, y, z in q4], warm); x0, x1 = q4[0][0], q4[1][0]
            for k in range(4): x = x0 + (x1 - x0) * k / 3; B.box((.0022, .003, q4[2][2] - q4[0][2]), (x, VORN - .0035, (q4[0][2] + q4[2][2]) / 2), beton)
    m.an(B.fertig())
    # ---- Zuschauer ----
    fm = fan_mat(); m.glut(fm); LA = [('p1', 'w7'), ('p3', 'f7'), ('p5', 'w5'), ('p8', 'f7'), ('p0', 'steht'), ('p6', 'w7'), ('p2', 'f5'), ('p9', 'steht'), ('p4', 'w6'), ('p7', 'schaut')]; netze = [schlank(f'{N_}fan{i}', a, l, 170, fm) for i, (a, l) in enumerate(LA)]
    plaetze = [[] for _ in range(10)]; sk = .0126; treppe = np.linspace(s[0] + .03, s[-1] - .03, 17); handy = [[] for _ in range(5)]; fahnen = []
    for j, (d, z, t_) in enumerate(R):
        dd = d + .013; X = np.array([pt(i, dd, z) for i in range(n)]); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X[:, :2], axis=0), axis=1))]); u = .006 + R_.random() * .004
        while u < l[-1] - .006:
            i = int(np.searchsorted(l, u)) - 1; i = max(0, min(n - 2, i)); f = (u - l[i]) / max(1e-9, l[i + 1] - l[i]); p = X[i] * (1 - f) + X[i + 1] * f; w = s[i] * (1 - f) + s[i + 1] * f; nn = Nn[i] * (1 - f) + Nn[i + 1] * f; u += .0092 + R_.random() * .0022
            if np.abs(treppe - w).min() < .0055 or R_.random() < .035: continue
            blick_ = math.atan2(MITTE[1] - p[1], MITTE[0] - p[0]) + math.pi / 2; plaetze[int(R_.integers(10))].append((p[0], p[1], p[2], blick_ - math.radians(150) + R_.normal() * .18, sk * (.93 + .14 * R_.random())))
            q = R_.random()
            if q < .034: handy[int(R_.integers(5))].append((p[0] - nn[0] * .004, p[1] - nn[1] * .004, p[2] + sk * 2.02))
            elif q > .9962 and p[1] > .45 and j > 2: fahnen.append((p, blick_))
    gruppen = [m.an(streuen(f'{N_}ränge{i}', me, Q_), bewegt=True) for i, (me, Q_) in enumerate(zip(netze, plaetze))]
    HL = [funkel(f'{N_}handy{i}', '#eaf2ff', 40.) for i in range(5)]
    for i, Q_ in enumerate(handy):
        h = Netz(f'{N_}handys{i}'); m.glut(HL[i])
        for x, y, z in Q_: h.box((.0024, .0012, .0024), (x, y, z), HL[i])
        o = m.an(h.fertig()); o.visible_diffuse = o.visible_shadow = False
    # ---- Fahnen in der Menge (rot-gelb-rot, ohne Wappen) ----
    rot, gelb = M(N_ + 'tuch_rot', '#b3121b', .75), M(N_ + 'tuch_gelb', '#f2b41d', .75); fv = []
    for a in range(3):
        f = Netz(f'{N_}fahne{a}'); f.zyl((0, 0, .010), (0, 0, .062), .0006, stahl, 6); nx = 9
        for z0, z1, mt in ((.034, .040, rot), (.040, .054, gelb), (.054, .060, rot)): V = [(.0008 + .042 * i / nx, .0042 * math.sin(i * .85 + a * 1.7) * (i / nx) ** .7, z + .0022 * math.sin(i * .5 + a) * i / nx) for i in range(nx + 1) for z in (z0, z1)]; f.add(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(nx)], mt, True)
        fv.append(f.netz())
    FA = []
    for i, (p, bl) in enumerate(fahnen[:14]): o = m.an(link(bpy.data.objects.new(f'{N_}fahne', fv[i % 3])), bewegt=True); o.location = p; FA.append((o, R_.random() * TAU, 1.6 + R_.random() * .8))
    # ---- Flutlicht ----
    leuchte = m.glut(leucht(N_ + 'flut', '#fff4e0', 26.)); hof = m.glut(zusatz_mat(N_ + 'hof', '#ffe9c8', 1.5, _hof)); kegel = m.glut(zusatz_mat(N_ + 'kegel', '#ffe8c6', .95, _kegel))
    F = Netz(N_ + 'flutlicht')
    for x, y, z, br, sp, zi in ((-.372, 1.03, .655, .150, 7, (.05, .74, .13)), (.372, 1.03, .655, .150, 7, (-.05, .74, .13))):
        o_ = Vector((x, y, z)); ri = (Vector((zi[0], zi[1] - .3, .1)) - o_).normalized(); q = ri.to_track_quat('-Y', 'Z').to_matrix().to_4x4(); X0 = Matrix.Translation(o_) @ q; zeilen = 4; hh = br * .56; F.X = X0; F.box((br, .010, hh), (0, .006, 0), dunkel, .002)
        for a in (-1, 1): F.box((.0035, .014, hh + .008), (a * (br / 2 + .001), .006, 0), stahl); F.box((br + .009, .014, .0035), (0, .006, a * (hh / 2 + .002)), stahl)
        for a in range(sp):
            for c in range(zeilen): px, pz = (a - (sp - 1) / 2) * br / sp, (c - (zeilen - 1) / 2) * hh / zeilen; rr = min(br / sp, hh / zeilen) * .42; F.zyl((px, .001, pz), (px, -.0045, pz), rr * .86, stahl, 14, rr * 1.06, False); F.zyl((px, -.0014, pz), (px, -.0022, pz), rr * .93, leuchte, 14)
        F.X = Matrix(); fuss = .20
        for a, b in ((-.018, -.008), (.018, -.008), (0, .014)): F.zyl((x + a, y + b, fuss), (x + a * .45, y + b * .5 + .012, z), .0026, stahl, 8)
        for k in range(9): z0 = fuss + (z - fuss) * k / 9; z1 = fuss + (z - fuss) * (k + 1) / 9; f0, f1 = 1 - .55 * k / 9, 1 - .55 * (k + 1) / 9; g_ = 1 if k % 2 else -1; F.zyl((x + g_ * .018 * f0, y - .008 * f0 + .006 * k / 9, z0), (x - g_ * .018 * f1, y - .008 * f1 + .006 * (k + 1) / 9, z1), .0012, stahl, 6)
        g = min(br * 2.6, 2 * (.496 - abs(x))); m.an(tafel(N_ + 'hof', [(x - g / 2, y - .030, z - g / 2), (x + g / 2, y - .030, z - g / 2), (x + g / 2, y - .030, z + g / 2), (x - g / 2, y - .030, z + g / 2)], hof))
        e = Vector(zi); d = (e - o_); quer = Vector((d.z, 0, -d.x)).normalized(); b0, b1 = br * .52, br * 1.55; m.an(tafel(N_ + 'kegel', [o_ - quer * b0 + Vector((0, -.02, 0)), o_ + quer * b0 + Vector((0, -.02, 0)), e + quer * b1, e - quer * b1], kegel, 8, 16))
    m.an(F.fertig())
    # ---- Sockel und Pokal ----
    lack = M(N_ + 'lack', '#15171c', .22, coat=.6, noise=.05, nscale=18); gold = gold_mat(N_ + 'gold', .13, .05); matt = gold_mat(N_ + 'goldmatt', .33, .06, '#ffd078', .5); SO = .088
    K = Netz(N_ + 'sockel'); K.dreh([(0, .0), (.158, .0), (.158, .015), (.156, .017), (.137, .017), (.137, .019), (.1335, .022), (.1335, SO - .010), (.1355, SO - .006), (.1355, SO - .002), (.1335, SO), (0, SO)], (0, 0, 0), lack, 96, glatt=False); K.ring(.1338, (0, 0, .028), gold, .0016, 96, 8, (0, 0, 1)); m.an(K.fertig((*MITTE, .0002)))
    m.glut(gold); m.glut(matt); po = m.an(pokal(gold, matt).fertig((*MITTE, SO + .0004), .0))
    # ---- Konfetti ----
    papier = [M(N_ + 'kf_rot', '#b90c15', .42), M(N_ + 'kf_gelb', '#fbb512', .36), M(N_ + 'kf_dunkelrot', '#860a13', .4)]; stuecke = []
    for i, mt in enumerate((papier[0], papier[1], papier[2], papier[1])):
        l, br, kr = ((.0118, .0074, .0016), (.0118, .0074, -.0018), (.0100, .0085, .0012), (.0150, .0046, .0024))[i]; f = Netz(f'{N_}papier{i}'); f.add([(l * (a / 4 - .5), y, kr * math.sin(a / 4 * math.pi)) for a in range(5) for y in (-br / 2, br / 2)], [(2 * a, 2 * a + 2, 2 * a + 3, 2 * a + 1) for a in range(4)], mt, True); stuecke.append(f.netz())
    def grund(x, y):
        r = math.hypot(x - MITTE[0], y - MITTE[1])
        if r < .165: return .017
        i = int(np.argmin((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2)); d = (x - P[i, 0]) * Nn[i, 0] + (y - P[i, 1]) * Nn[i, 1]
        if d < 0: return .0
        d = d / tief[i] * dg; z = max([.03] + [q[1] for q in R if q[0] <= d]); return z / zm * hoch[i] + .020
    KF = []; rk = np.random.default_rng(3)
    while len(KF) < 250:
        x, y = (rk.random() - .5) * .92, .15 + rk.random() * .85; dx, dy = abs(x - MITTE[0]), abs(y - MITTE[1])
        if math.hypot(dx, dy) < .178 or (dx < .245 and dy < .045) or (y > .92 and abs(abs(x) - .37) < .11): continue
        o = m.an(link(bpy.data.objects.new(N_ + 'konfetti', stuecke[int(rk.integers(4))])), bewegt=True); zg = grund(x, y); KF.append((o, x, y, zg, rk.random(), .034 + .026 * rk.random(), rk.random(3) * TAU, (rk.random(3) - .5) * np.array([5.2, 5.2, 2.4]) + np.sign(rk.random(3) - .5) * np.array([1.1, .9, .3]), .008 + .010 * rk.random(), 1.1 + rk.random() * .9, .85 + .4 * rk.random()))
    liegt = Netz(N_ + 'konfetti_liegt'); k = 0
    while k < 620:
        x, y = (rk.random() - .5) * .66, .03 + rk.random() * .83; r = math.hypot(x, y - MITTE[1])
        if r < .162: zz = SO + .0012 if .112 < r < .128 else (.0182 if .139 < r < .153 else None)
        else: zz = .0034
        if zz is None or (r >= .162 and grund(x, y) > .0): continue
        mt = papier[int(rk.integers(3))]; liegt.X = lage((x, y, zz + .0012 * rk.random()), ((rk.random() - .5) * .35, (rk.random() - .5) * .35, rk.random() * TAU)); l, br = .0100, .0066; liegt.add([(-l / 2, -br / 2, 0), (0, -br / 2, .0012), (l / 2, -br / 2, 0), (l / 2, br / 2, 0), (0, br / 2, .0012), (-l / 2, br / 2, 0)], [(0, 1, 4, 5), (1, 2, 3, 4)], mt); k += 1
    m.an(liegt.fertig())
    # ---- Licht ----
    m.lampe((-.34, .06, 1.12), (0, .50, .34), .26, 14., '#ffeccc'); m.lampe((.40, .16, .62), (0, .50, .38), .10, 5., '#ffc98c', .42)
    m.lampe((.36, .97, .70), (0, .50, .40), .14, 9., '#fff0d8'); m.lampe((-.36, .97, .70), (0, .50, .40), .14, 9., '#fff0d8')
    m.lampe((0, .62, 1.20), (0, .60, 0), .55, 15., '#e9f0ff')
    # ---- Bewegung ----
    zt = 1.235
    def bewegung(t):
        for i, o in enumerate(gruppen): o.location.z = .0013 * (1 + math.sin(t * (4.2 + .33 * i) + i * 2.4))
        for i, q in enumerate(HL): m.glut_setzen(q, 40. * (.62 + .38 * math.sin(t * (.9 + .23 * i) + i * 1.9)))
        for o, ph, w in FA: o.rotation_euler = (.10 * math.sin(t * w * .7 + ph), .30 * math.sin(t * w + ph), .55 * math.sin(t * w * .5 + ph * 2))
        for o, x, y, zg, ph, v, a, w, A, k_, g_ in KF:
            u = (ph + t * v / (zt - zg)) % 1.; z = zt - u * (zt - zg); q = TAU * k_ * z / .30; o.location = (x + A * math.sin(q + a[0]), y + A * .7 * math.sin(q * .83 + a[1]), z); o.rotation_euler = (a[0] + w[0] * t, a[1] + w[1] * t, a[2] + w[2] * t); o.scale = (max(1e-4, g_ * ss(zt - .008, zt - .05, z) * ss(zg + .006, zg + .022, z)),) * 3
    m.bewegung = bewegung; bewegung(0.)
    f_ = lambda t: 9 * math.tanh(t / 9)
    m.kam['nah'] = lambda t: ((.060 - .012 * f_(t), -.67 + .034 * f_(t), .61 - .004 * f_(t)), (.004, .55, .420), 43.5)
    m.kam['detail'] = lambda t: ((.16, .10, .52), (.02, .52, .42), 43.5)
    return m
