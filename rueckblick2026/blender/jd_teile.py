# Gemeinsame Teile der beiden Nachtstädte m01_januar.py (Caracas) und m12_dezember.py (Havanna). Keine Miniatur, nur Werkzeug.
# Grundgedanke: Hunderte Laternen und Fenster als echte Lampen würden rauschen und flackern. Deshalb wird ihr Licht einmal beim Aufbau je Eckpunkt ausgerechnet
# (Abstand, Winkel, Schattenstrahl) und als Attribut 'licht' gespeichert; die Baustoffe addieren Farbe × licht als Eigenleuchten. Mond, Scheinwerfer und Wetterleuchten bleiben echte Lampen.
from rb import *
from netzbau import *
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
from scipy.spatial import cKDTree

# ---------- Rechnen ----------
def sgl(a, b, x): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def welle(P, seed=0, okt=4, freq=1., rau=.5):
    """fbm aus gedrehten Sinusfeldern mit Zufallsgitter: P (…, 2) → etwa −1 … 1 (glatt, ohne Zusatzpaket)"""
    r = np.random.default_rng(seed); G = r.random((64, 64)) * 2 - 1; P = np.asarray(P, float); out = np.zeros(P.shape[:-1]); a, s = 1., 0.
    for o in range(okt):
        q = P * freq + r.random(2) * 50; i = np.floor(q).astype(int); f = q - i; f = f * f * f * (f * (f * 6 - 15) + 10); g = lambda dx, dy: G[(i[..., 0] + dx) % 64, (i[..., 1] + dy) % 64]
        out += a * ((g(0, 0) * (1 - f[..., 0]) + g(1, 0) * f[..., 0]) * (1 - f[..., 1]) + (g(0, 1) * (1 - f[..., 0]) + g(1, 1) * f[..., 0]) * f[..., 1]); s += a; a *= rau; freq *= 2.03
    return out / s * 1.6
_LIN = {}
def lin(h):
    if h not in _LIN: _LIN[h] = np.array(srgb(h if len(h) == 7 else '#' + ''.join(q * 2 for q in h[1:]))[:3])
    return _LIN[h]
def puls(t, T, t0, b):
    """weicher Lichtpuls (0 … 1) alle T Sekunden bei t0, Breite b; stetig für jedes t"""
    d = (t - t0 + T / 2) % T - T / 2; return math.exp(-(d / b) ** 2)
def rausch1(t, seed=0):
    """stetiges Zufallssignal 0 … 1 (glatte Zwischenwerte zwischen Zufallszahlen je Sekunde)"""
    i = math.floor(t); f = t - i; f = f * f * (3 - 2 * f); h = lambda n: (math.sin((n * 127.1 + seed * 311.7) % 6283.) * 43758.5453) % 1.; return h(i) * (1 - f) + h(i + 1) * f

# ---------- Viereck-Sammler ----------
_KP = np.array([[(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]], float) * .5
_KU = np.array([(0, 1), (0, 2), (1, 2), (0, 2), (1, 2), (0, 1)])
class Feld:
    """viele Vierecke mit eigenen Ecken: Lage (n,4,3), UV in Fachmaß, Stoff, Farbe je Fläche. Gruppen (ein Haus) werden erst örtlich gebaut und mit setz() platziert."""
    def __init__(s, name): s.name = name; s.zmin = -9.; s.M = []; s.P, s.U, s.I, s.C = [], [], [], []; s.g = None
    def stoff(s, m):
        if m not in s.M: s.M.append(m)
        return s.M.index(m)
    def auf(s): s.g = ([], [], [], [])
    def quads(s, P, m, c=(1, 1, 1), uv=None):
        P = np.asarray(P, float).reshape(-1, 4, 3); n = len(P); c = np.asarray(lin(c) if isinstance(c, str) else c, float)
        if uv is None:
            a = np.linalg.norm(P[:, 1] - P[:, 0], axis=1); b = np.linalg.norm(P[:, 3] - P[:, 0], axis=1); z = np.zeros(n); uv = np.stack([np.stack([z, z], 1), np.stack([a, z], 1), np.stack([a, b], 1), np.stack([z, b], 1)], 1)
        g = s.g if s.g is not None else (s.P, s.U, s.I, s.C); g[0].append(P); g[1].append(np.asarray(uv, float).reshape(-1, 4, 2)); g[2].append(np.full(n, s.stoff(m))); g[3].append(np.broadcast_to(c, (n, 3))); return s
    def kasten(s, size, loc, m, c=(1, 1, 1), rz=0., unten=False, rx=0.):
        z = np.array(size, float); P = _KP[:6 if unten else 5] * z; u = np.stack([np.take_along_axis(P + z / 2, np.broadcast_to(_KU[:len(P), None, k:k + 1], (len(P), 4, 1)), 2)[..., 0] for k in (0, 1)], 2)
        if rx: q = math.cos(rx), math.sin(rx); P = np.stack([P[..., 0], P[..., 1] * q[0] - P[..., 2] * q[1], P[..., 1] * q[1] + P[..., 2] * q[0]], -1)
        if rz: q = math.cos(rz), math.sin(rz); P = np.stack([P[..., 0] * q[0] - P[..., 1] * q[1], P[..., 0] * q[1] + P[..., 1] * q[0], P[..., 2]], -1)
        return s.quads(P + np.array(loc, float), m, c, u)
    def wand(s, b, h, loecher, m, c, ort=(0, 0, 0), rz=0., teil=.02, tiefe=.0018, m_laib=None, c_laib=None):
        """Wand in der xz-Ebene (Außenseite −y), x 0 … b, z 0 … h, mit echten Öffnungen [(x0, x1, z0, z1, Stoff oder None, Farbe)]; Laibungen, dahinter die Scheibe"""
        def br(L, a): L = sorted({round(v, 6) for v in L}); o = []; [o.extend(np.linspace(p, q, max(1, math.ceil((q - p) / a)) + 1)[:-1]) for p, q in zip(L[:-1], L[1:])]; return np.array(o + [L[-1]])
        X = br([0, b] + [v for l in loecher for v in l[:2]], teil); Z = br([0, h] + [v for l in loecher for v in l[2:4]], teil); x0, z0 = np.meshgrid(X[:-1], Z[:-1]); x1, z1 = np.meshgrid(X[1:], Z[1:]); x0, x1, z0, z1 = [v.ravel() for v in (x0, x1, z0, z1)]; k = np.ones(len(x0), bool)
        for l in loecher: k &= ~((x0 > l[0] - 1e-6) & (x1 < l[1] + 1e-6) & (z0 > l[2] - 1e-6) & (z1 < l[3] + 1e-6))
        x0, x1, z0, z1 = x0[k], x1[k], z0[k], z1[k]; o = np.zeros_like(x0); W_ = np.stack([np.stack([x0, o, z0], 1), np.stack([x1, o, z0], 1), np.stack([x1, o, z1], 1), np.stack([x0, o, z1], 1)], 1); teile = [(W_, m, c, W_[..., [0, 2]])]
        for l in loecher:
            a, e, u, v = l[:4]; d = l[6] if len(l) > 6 else tiefe; L_ = np.array([[(a, 0, u), (a, 0, v), (a, d, v), (a, d, u)], [(e, 0, v), (e, 0, u), (e, d, u), (e, d, v)], [(a, 0, v), (e, 0, v), (e, d, v), (a, d, v)], [(e, 0, u), (a, 0, u), (a, d, u), (e, d, u)]], float)[:, ::-1]; teile.append((L_, m_laib or m, c if c_laib is None else c_laib, None))
            if l[4] is not None: teile.append((np.array([[(a, d, u), (e, d, u), (e, d, v), (a, d, v)]], float), l[4], l[5], np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], float)))
        q = math.cos(rz), math.sin(rz)
        for P, m_, c_, uv in teile: s.quads(np.stack([P[..., 0] * q[0] - P[..., 1] * q[1], P[..., 0] * q[1] + P[..., 1] * q[0], P[..., 2]], -1) + np.array(ort, float), m_, c_, uv)
        return s
    def setz(s, loc=(0, 0, 0), rz=0., gr=1.):
        """örtliche Gruppe drehen, vergrößern, verschieben und übernehmen"""
        if not s.g[0]: s.g = None; return
        P = np.concatenate(s.g[0]) * gr; c, d = math.cos(rz), math.sin(rz); s.P.append(np.stack([P[..., 0] * c - P[..., 1] * d, P[..., 0] * d + P[..., 1] * c, P[..., 2]], -1) + np.array(loc, float)); s.U.append(np.concatenate(s.g[1])); s.I.append(np.concatenate(s.g[2])); s.C.append(np.concatenate(s.g[3])); s.g = None
    def netz(s):
        P = np.concatenate(s.P); P[..., 2] = np.maximum(P[..., 2], s.zmin); n = len(P); me = bpy.data.meshes.new(s.name); me.vertices.add(4 * n); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(4 * n); me.loops.foreach_set('vertex_index', np.arange(4 * n, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n, dtype=np.int32) * 4)
        [me.materials.append(m) for m in s.M]; me.polygons.foreach_set('material_index', np.concatenate(s.I).astype(np.int32)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.concatenate(s.U).astype(np.float32).ravel())
        a = me.attributes.new('farbe', 'FLOAT_COLOR', 'FACE'); a.data.foreach_set('color', np.concatenate([np.concatenate(s.C), np.ones((n, 1))], 1).astype(np.float32).ravel()); me.update(); return me

# ---------- Laternenlicht einrechnen ----------
def _roh(o):
    me = o.data; n = len(me.vertices); co = np.zeros(3 * n, np.float32); me.vertices.foreach_get('co', co); no = np.zeros(3 * n, np.float32); me.vertices.foreach_get('normal', no); return me, co.reshape(-1, 3).astype(float), no.reshape(-1, 3).astype(float)
def backen(obs, lampen, schatten=True, schwelle=.035, wrap=.18):
    """obs: feste Objekte in Fachkoordinaten (Ort 0, Drehung 0). lampen: [(ort, farbe (3), stärke, reichweite)]. Schreibt je Eckpunkt 'licht' (lineare Beleuchtung)."""
    D_ = [_roh(o) for o in obs]; V, F, b = [], [], 0
    if schatten:
        for me, co, _ in D_:
            nl = len(me.loops); vi = np.zeros(nl, np.int32); me.loops.foreach_get('vertex_index', vi); ls = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); V.append(co); F.append((vi, ls, b)); b += len(co)
        polys = []
        for vi, ls, b in F: vi = (vi + b).tolist(); e = ls.tolist() + [len(vi)]; polys += [vi[i:j] for i, j in zip(e[:-1], e[1:])]
        bvh = BVHTree.FromPolygons(np.concatenate(V).tolist(), polys, epsilon=0.); strahl = bvh.ray_cast
    ges = 0
    for (me, co, no), o in zip(D_, obs):
        mitte = co.copy()
        if o.get('quads'): q = co.reshape(-1, 4, 3); mitte = q + (q.mean(1, keepdims=True) - q) * .12; mitte = mitte.reshape(-1, 3)
        E = np.zeros((len(co), 3)); baum = cKDTree(co)
        for p, c, k, R in lampen:
            p = np.asarray(p, float); ix = np.array(baum.query_ball_point(p, R), int)
            if not len(ix): continue
            d = p - co[ix]; r = np.linalg.norm(d, axis=1) + 1e-6; w = np.einsum('ij,ij->i', d, no[ix]) / r; w = np.maximum(0, (w + wrap) / (1 + wrap)); e = k * w * (1 - (r / R) ** 2) ** 2 / (r * r + (R * .20) ** 2) * (R * .20) ** 2; g = e > schwelle; ix, e, r, d = ix[g], e[g], r[g], d[g]
            if schatten and len(ix):
                a = mitte[ix] + no[ix] * .0009; dd = p - a; l = np.linalg.norm(dd, axis=1); dd /= l[:, None]; ges += len(ix); f = np.array([strahl(x, y, z)[0] is None for x, y, z in zip(a.tolist(), dd.tolist(), np.maximum(l - .0035, 1e-5).tolist())], float); e = e * (.06 + .94 * f)
            E[ix] += e[:, None] * np.asarray(c, float)
        a = me.attributes.get('licht') or me.attributes.new('licht', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([E, np.ones((len(E), 1))], 1).astype(np.float32).ravel())
    return ges

# ---------- Baustoffe ----------
class Nacht:
    """Baustoffe einer Nachtstadt mit eingerechnetem Laternenlicht und Dunst nach hinten. dunst = (y0, y1, Anteil hinten, Farbe, Höhe, bis zu der er liegt)"""
    def __init__(s, mini, pre, dunst): s.m, s.pre, s.d = mini, pre, dunst
    def __call__(s, name, farbe=None, rau=.85, metall=0., muster=None, licht=1., bump=None, spec=.3, extra=None):
        """farbe None = Attribut 'farbe'. muster(nt, farbe, uv, ob) → (Farbe, Höhe oder None)"""
        n = s.pre + name; m = bpy.data.materials.get(n)
        if m: return m
        m = bpy.data.materials.new(n); nt, b = nodes(m); L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); ob, uv = tc.outputs['Object'], tc.outputs['UV']
        if farbe is None: a = N.new('ShaderNodeAttribute'); a.attribute_name = 'farbe'; c = a.outputs['Color']
        else: r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = srgb(farbe); c = r.outputs[0]
        h = None
        if muster: c, h = muster(nt, c, uv, ob)
        if h is not None: st, di = bump or (.6, .0006); L.new(_bump(nt, h, st, di), b.inputs['Normal'])
        y0, y1, k, df, zh = s.d; q = xyz_(nt, ob); f = re_(nt, 'MULTIPLY', _bereich(nt, q[1], y0, y1, 0, k), _bereich(nt, q[2], zh, 0., .25, 1.)); L.new(_mal(nt, c, re_(nt, 'SUBTRACT', 1., f)), b.inputs['Base Color'])
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'licht'; mu = N.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L.new(c, mu.inputs[0]); L.new(_mal(nt, a.outputs['Color'], re_(nt, 'MULTIPLY', re_(nt, 'SUBTRACT', 1., f), licht)), mu.inputs[1])
        ad = N.new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[0].default_value = srgb(df)[:3]; co = N.new('ShaderNodeCombineXYZ'); [L.new(f, co.inputs[i]) for i in range(3)]; L.new(co.outputs[0], ad.inputs[1]); L.new(mu.outputs[0], ad.inputs[2])
        L.new(ad.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; b.inputs['Roughness'].default_value = rau; b.inputs['Metallic'].default_value = metall; b.inputs['Specular IOR Level'].default_value = spec
        if extra: extra(nt, b, uv, ob)
        m.cycles.emission_sampling = 'NONE'; s.m.glut(m); return m
    def fenster(s, name, staerke=3.):
        """erleuchtete Scheibe: Farbe je Fläche ('farbe'), nach unten und zu den Seiten dunkler, Vorhangfalten; dunkle Farbe = unbeleuchtetes Glas"""
        n = s.pre + name; m = bpy.data.materials.get(n)
        if m: return m
        m = bpy.data.materials.new(n); nt, b = nodes(m); L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); q = xyz_(nt, tc.outputs['UV']); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'farbe'
        k = re_(nt, 'MULTIPLY', _bereich(nt, q[1], -.25, .85, .30, 1.), _rau(nt, _map(nt, (170, 170, 60)), 1., 2, .3, .7, .62, 1.12)); c = _mal(nt, a.outputs['Color'], k); y0, y1, kd, df, zh = s.d; f = _bereich(nt, xyz_(nt, tc.outputs['Object'])[1], y0, y1, 0, kd * .7); c = _mal(nt, c, re_(nt, 'SUBTRACT', 1., f))
        L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = staerke; b.inputs['Base Color'].default_value = (.012, .014, .018, 1); b.inputs['Roughness'].default_value = .12; b.inputs['Specular IOR Level'].default_value = .6; m.cycles.emission_sampling = 'NONE'; s.m.glut(m); return m
def xyz_(nt, v): q = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v, q.inputs[0]); return q.outputs
def re_(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]

# ---------- Lichtstrahlen und Lichthöfe (durchsichtige Leuchtflächen) ----------
def additiv(mini, name, bau_, staerke=1.):
    """Leuchtstoff, der nur Licht hinzufügt: bau_(nt) → Farbausgang"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); a = N.new('ShaderNodeAddShader'); L.new(bau_(nt), e.inputs[0]); e.inputs['Strength'].default_value = staerke; L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; mini.glut(m); return m
def still(o, spiegel=False):
    """nur für die Kamera (und auf Wunsch in Spiegelungen) sichtbar, wirft weder Licht noch Schatten"""
    o.visible_diffuse = False; o.visible_shadow = False; o.visible_transmission = False; o.visible_glossy = spiegel; return o
def strahl(mini, name, laenge, r0, r1, farbe, staerke, kern=2.2, abfall=1.2, ende=.75, spiegel=False, staub=.25):
    """Scheinwerferstrahl als Fläche in der örtlichen xz-Ebene: beginnt bei z = 0, zeigt nach +z, Breite 2·r0 → 2·r1. Profil quer wie durch einen echten Kegel (Sehnenlänge), längs auslaufend."""
    def f(nt):
        N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); q = xyz_(nt, tc.outputs['Object']); w = re_(nt, 'DIVIDE', q[2], laenge); r = re_(nt, 'MULTIPLY_ADD', w, r1 - r0, r0); d = re_(nt, 'DIVIDE', q[0], r); p = re_(nt, 'POWER', re_(nt, 'MAXIMUM', re_(nt, 'SUBTRACT', 1., re_(nt, 'MULTIPLY', d, d)), 0.), kern)
        l = re_(nt, 'POWER', re_(nt, 'DIVIDE', r0 + (r1 - r0) * .06, re_(nt, 'ADD', r, (r1 - r0) * .06)), abfall); k = re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', p, l), _bereich(nt, w, 1., ende, 0., 1.)); k = re_(nt, 'MULTIPLY', k, _bereich(nt, w, 0., .012, 0., 1.))
        if staub: k = re_(nt, 'MULTIPLY', k, _rau(nt, _map(nt, (7, 7, 2.2)), 1., 4, .3, .7, 1 - staub, 1 + staub))
        c = N.new('ShaderNodeCombineXYZ'); g = srgb(farbe); [L.new(re_(nt, 'MULTIPLY', k, g[i]), c.inputs[i]) for i in range(3)]; return c.outputs[0]
    m = additiv(mini, name, f, staerke); n = 14; V, F = [], []
    for i in range(n + 1): w = i / n; r = r0 + (r1 - r0) * w; V += [(-r, 0, laenge * w), (r, 0, laenge * w)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); me.update(); o = still(link(bpy.data.objects.new(name, me)), spiegel); o.rotation_mode = 'QUATERNION'; return o
def zielen(o, ort, richtung, blick_=(0, 1, 0)):
    """Strahl ausrichten: örtlich +z = richtung, Fläche quer zur Blickrichtung"""
    z = Vector(richtung).normalized(); x = Vector(blick_).cross(z).normalized(); y = z.cross(x); o.location = ort; o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
def hoefe(mini, name, P, staerke=1., spiegel=False, bewegt=False):
    """Lichthöfe als kleine Flächen quer zur Kamera (−y): P = [(ort, farbe rgb, radius, stärke)], alle in einem Netz"""
    def f(nt):
        N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); q = xyz_(nt, tc.outputs['UV']); r = re_(nt, 'SQRT', re_(nt, 'ADD', re_(nt, 'MULTIPLY', q[0], q[0]), re_(nt, 'MULTIPLY', q[1], q[1]))); g = re_(nt, 'MAXIMUM', re_(nt, 'SUBTRACT', 1., r), 0.); k = re_(nt, 'ADD', re_(nt, 'MULTIPLY', re_(nt, 'POWER', g, 2.6), .30), re_(nt, 'POWER', g, 9.)); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'farbe'; return _mal(nt, a.outputs['Color'], k)
    m = bpy.data.materials.get(name) or additiv(mini, name, f, staerke); S = Feld(name)
    for p, c, r, k in P: x, y, z = p; S.quads([[(x - r, y, z - r), (x + r, y, z - r), (x + r, y, z + r), (x - r, y, z + r)]], m, np.asarray(c, float) * k, [[(-1, -1), (1, -1), (1, 1), (-1, 1)]])
    o = still(link(bpy.data.objects.new(name, S.netz())), spiegel); mini.an(o, bewegt=bewegt); return o

# ---------- Glatte Körper ----------
class Pc:
    """monotone Kurve durch Stützpunkte (ohne Überschwingen)"""
    def __init__(s, x, y):
        o = np.argsort(x); s.x = np.asarray(x, float)[o]; s.y = np.asarray(y, float)[o]; h = np.diff(s.x); d = np.diff(s.y) / h; m = np.zeros(len(s.x)); m[0], m[-1] = d[0], d[-1]
        for i in range(1, len(d)):
            if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        s.m, s.h = m, h
    def __call__(s, t): i = int(np.clip(np.searchsorted(s.x, t) - 1, 0, len(s.h) - 1)); h = s.h[i]; u = (t - s.x[i]) / h; return (2 * u ** 3 - 3 * u * u + 1) * s.y[i] + (u ** 3 - 2 * u * u + u) * h * s.m[i] + (3 * u * u - 2 * u ** 3) * s.y[i + 1] + (u ** 3 - u * u) * h * s.m[i + 1]
def ringe(N, R, m, kappe=(True, True), glatt=True):
    """Haut aus gleich langen Punktringen in einen Netz-Sammler"""
    n = len(R[0]); V = [p for r in R for p in r]; F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(R) - 1) for i in range(n)]; N.add(V, F, m, glatt)
    if kappe[0]: N.add(R[0], [tuple(range(n))[::-1]], m)
    if kappe[1]: N.add(R[-1], [tuple(range(n))], m)
    return N
def ordnen(me):
    """Flächen nach außen richten"""
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me
# ---------- Wagen ----------
def auto(mini, PRE, farbe, i):
    """kleiner Wagen aus einem Guss (Maße in m, Nase −y) mit Scheinwerfern und Rücklichtern"""
    N = Netz(PRE + f'auto{i}'); la = M(PRE + 'autolack' + farbe, farbe, .28, coat=1.); gl = M(PRE + 'autoglas', '#0a0d12', .06, coat=1.); gu = M(PRE + 'gummi', '#101113', .85); vo = mini.glut(leucht(PRE + 'vorn', '#fff0d6', 22.)); hi = mini.glut(leucht(PRE + 'hinten', '#ff1c10', 9.))
    def rg(y, w, z0, z1, e=3.6, n=20): return [(w * math.copysign(abs(math.cos(a)) ** (2 / e), math.cos(a)), y, (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(math.sin(a)) ** (2 / e), math.sin(a))) for a in (TAU * k / n for k in range(n))]
    ringe(N, [rg(*q) for q in ((-2.3, .66, .42, .58), (-2.24, .82, .30, .70), (-1.9, .90, .24, .82), (-.9, .92, .22, .94), (0, .92, .22, .96), (1.3, .92, .22, .98), (1.95, .88, .28, .94), (2.2, .80, .36, .86), (2.26, .66, .45, .74))], la); ringe(N, [rg(*q) for q in ((-1.0, .74, .80, .95), (-.35, .72, .80, 1.34), (.05, .70, .80, 1.46), (.85, .70, .80, 1.45), (1.35, .70, .80, 1.26), (1.85, .70, .80, .96))], gl); N.box((1.16, 1.15, .05), (0, .42, 1.455), la, .02)
    for s in (-1, 1):
        for y in (-1.42, 1.38): N.zyl((s * .74, y, .32), (s * .93, y, .32), .32, gu, 18)
        N.box((.36, .10, .16), (s * .58, -2.23, .62), vo, .03); N.box((.34, .10, .14), (s * .58, 2.21, .70), hi, .03)
    return N.netz()
__all__ = [n for n in globals() if not n.startswith('__')]
