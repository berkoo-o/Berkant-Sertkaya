# Juni: Hitzerekord 41,8 Grad. Ausgetrocknetes Flussbett mit aufgerissenen, hochgewölbten Schollen, ein gestrandetes Ruderboot, dürres Gras und ein kahler Baum
# vor der großen, flirrenden Sonne. Hauptmotiv ist ein emailliertes Glasthermometer; die rote Säule steigt von 36 auf genau 41,8.
from rb import *
from netzbau import *      # auch die Helfer mit Unterstrich (_map, _rau, _bump …)
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
VORN = .012; ZB = .105     # Schnittebene vorn, Höhe des Flussbetts
TX, TY = .085, .50; TN, TS = .150, .0104                  # Fußpunkt des Thermometers im Fach; Höhe der 0-Grad-Marke, Einheiten je Grad
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def _feld(seed, n=64):
    return gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), 1.1, mode='wrap')
_R1, _R2, _R3, _R4 = (_feld(s) for s in (1, 2, 3, 4)); _R1, _R2, _R3, _R4 = (f / f.std() for f in (_R1, _R2, _R3, _R4))
def rausch(f, x, y, sc):
    """weiches Zufallsfeld (Streuung 1), sc = Maschen je Einheit"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return map_coordinates(f, [np.atleast_1d(y).ravel() * sc % 64, np.atleast_1d(x).ravel() * sc % 64], order=1, mode='grid-wrap').reshape(x.shape)
def bett(x, y):
    """Höhe des Flussbetts: flache Rinne, vorn eben"""
    return ZB + .012 * sm(.55, 1.15, y) + .005 * rausch(_R1, x, y, 5.) * sm(0, .15, y) + .010 * np.exp(-((np.asarray(x) - TX) / .10) ** 2 - ((np.asarray(y) - TY) / .07) ** 2)
def ufer(x, y):
    """Böschung aus trockener Erde: liegt in der Rinne tief unter den Schollen und steigt hinten und an den Seiten darüber"""
    x, y = np.asarray(x, float), np.asarray(y, float); h = -.075 + .30 * sm(.80, 1.16, y + .09 * rausch(_R2, x, y, 3.) * .5) * (.62 + .38 * sm(-.25, .45, x)) + .17 * sm(.34, .52, np.abs(x) + .02 * rausch(_R3, x, y, 7.)) * sm(.30, .75, y); return bett(x, y) + h + .004 * rausch(_R4, x, y, 24.) * sm(-.03, .01, h)
# ==================== Schollen ====================
def schollen(seed=5):
    """Trockenrisse mit echter Dicke: Zellen eines Voronoi-Musters, Ränder hochgewölbt, Rissbreite je Nachbarpaar verschieden. Punkte, Flächen, Merkmale (Zufall, Randnähe, Flanke)"""
    R = np.random.default_rng(seed); P = []; y = -.10
    while y < 1.26: g = .088 - .012 * y; P += [(x + g * .36 * R.normal() * .75, y + g * .36 * R.normal() * .75) for x in np.arange(-.62 + (len(P) % 2) * g / 2, .64, g)]; y += g * .88
    P = np.array(P); kd = cKDTree(P); V, F, A = [], [], []; b = 0; paar = lambda i, j: (math.sin(min(i, j) * 12.9898 + max(i, j) * 78.233) * 43758.5453) % 1.
    for i, p in enumerate(P):
        if abs(p[0]) > .56 or p[1] < -.055 or p[1] > 1.12 or ufer(p[0], p[1]) > bett(p[0], p[1]) + .05: continue
        d, q = kd.query(p, 15); d, q = d[1:], q[1:]; nt = 56 if p[1] < .55 else 36; th = np.arange(nt) / nt * TAU; wi = np.arctan2(P[q, 1] - p[1], P[q, 0] - p[0]); gap = np.array([.0016 + .0060 * paar(i, j) ** 1.6 + (.0030 if paar(j + 7, i) > .72 else 0) for j in q]); c = np.cos(th[:, None] - wi[None]); r = np.where(c > .02, np.maximum(d[None] / 2 - gap[None], .004) / np.maximum(c, .02), 9.); r = (r ** -11.).sum(1) ** (-1 / 11.)
        rn, kipp = R.random(), R.normal(size=2) * .035; hub = .0065 + .0075 * R.random(); dz = .0035 * R.normal(); rad = [.03, .30, .52, .70, .82, .90, .955, .988, 1., .992, .965, .93]; tz = [0, 0, 0, 0, 0, 0, 0, -.0006, -.0032, -.012, -.028, -.050]; X = []
        for k, (f, z) in enumerate(zip(rad, tz)):
            x, y_ = p[0] + r * f * np.cos(th), p[1] + r * f * np.sin(th); o = min(k, 8); fo = rad[o]; h = hub * (fo ** 3.2) * (.55 + .45 * np.sin(th * 2 + rn * 9) ** 2 + .25 * np.sin(th * 3 + rn * 20)) + dz + (r * fo * np.cos(th)) * kipp[0] + (r * fo * np.sin(th)) * kipp[1]
            wx = x + .0070 * rausch(_R1, x, y_, 26.) + .0022 * rausch(_R3, x, y_, 110.); wy = y_ + .0070 * rausch(_R2, x, y_, 26.) + .0022 * rausch(_R4, x, y_, 110.); zz = bett(wx, wy) + h + z + .0011 * rausch(_R2, wx, wy, 70.) * (k < 9); X.append(np.stack([wx, np.maximum(wy, VORN), zz], 1)); A.append(np.stack([0 * x + rn, 0 * x + fo, 0 * x + max(0, k - 7) / 4], 1))
        V += X; K = len(rad); j = np.arange(nt); j1 = (j + 1) % nt; F += [np.stack([b + k * nt + j, b + k * nt + j1, b + (k + 1) * nt + j1, b + (k + 1) * nt + j], 1) for k in range(K - 1)]; F.append(np.stack([b + j[::2], b + (j[::2] + 1) % nt, b + (nt - 1 - j[::2]) % nt, b + (nt - 2 - j[::2]) % nt], 1)[:nt // 4]); b += K * nt
    return np.concatenate(V), np.concatenate(F), np.concatenate(A)
def netz_np(name, V, F, mats, mi=None, smooth=True, attr=None):
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * F.shape[1]); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(F), smooth))
    for k, a in (attr or {}).items(): c = me.attributes.new(k, 'FLOAT_VECTOR', 'POINT'); c.data.foreach_set('vector', np.asarray(a, np.float32).ravel())
    me.update(calc_edges=True); return me
def attr_(nt, n, teil):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = n; s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(a.outputs['Vector'], s.inputs[0]); return s.outputs[teil]
def rech(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def objz(nt, k=2):
    tc = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], s.inputs[0]); return s.outputs[k]
# ==================== Stoffe ====================
def lehm_mat():
    """Schollen: ausgebleichter Lehm, Ränder heller und abgebröckelt, Flanken dunkler, feine Zweitrisse"""
    m = bpy.data.materials.new('m06_lehm'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); rn, ra, fl = (attr_(nt, 'scholle', k) for k in range(3)); k = _misch(nt, rn, '#a98660', '#c7a77e'); k = _misch(nt, _rau(nt, o, 13, 6, .3, .7), k, '#8f6f4e'); k = _misch(nt, rech(nt, 'MULTIPLY', _bereich(nt, ra, .55, .97), .62), k, '#dcc39d')
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 62; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 40; L.new(o, n.inputs['Vector']); mx = nt.nodes.new('ShaderNodeVectorMath'); mx.operation = 'MULTIPLY_ADD'; L.new(n.outputs['Color'], mx.inputs[0]); mx.inputs[1].default_value = (.022,) * 3; L.new(o, mx.inputs[2]); L.new(mx.outputs[0], v.inputs['Vector']); ri = rech(nt, 'MULTIPLY', _bereich(nt, v.outputs[0], .045, .004), rech(nt, 'MULTIPLY', _rau(nt, o, 17, 3, .46, .60), _bereich(nt, fl, .2, .05)))
    k = _misch(nt, rech(nt, 'MULTIPLY', ri, .75), k, '#5a412b'); k = _misch(nt, _bereich(nt, fl, .12, .9), k, _misch(nt, _rau(nt, _map(nt, (60, 60, 190)), 1., 3, .3, .7), '#7c5c3e', '#4c3523')); k = _mal(nt, k, _rau(nt, o, 210, 4, .3, .7, .84, 1.12)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .93; b.inputs['Specular IOR Level'].default_value = .18
    L.new(_bump(nt, _rau(nt, o, 330, 4, .3, .7), .55, .0016, _bump(nt, ri, -.8, .0035, _bump(nt, _rau(nt, o, 48, 5, .3, .7), .45, .004))), b.inputs['Normal']); return m
def erde_mat():
    """Untergrund und Böschung: staubige, bröckelige Erde"""
    m = bpy.data.materials.new('m06_erde'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); k = _misch(nt, _rau(nt, o, 9, 6, .3, .7), '#b28a5e', '#8c6843'); k = _misch(nt, rech(nt, 'MULTIPLY', _rau(nt, o, 75, 3, .55, .68), .6), k, '#d3b68c'); k = _mal(nt, k, _bereich(nt, objz(nt), ZB - .045, ZB + .004, .34, 1.)); k = _mal(nt, k, _rau(nt, o, 260, 3, .3, .7, .80, 1.12)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .96; b.inputs['Specular IOR Level'].default_value = .1; L.new(_bump(nt, _rau(nt, o, 240, 5, .3, .7), .7, .003, _bump(nt, _rau(nt, o, 38, 5, .3, .7), .6, .008)), b.inputs['Normal']); return m
def schnitt_mat():
    """Schnittfläche vorn: Lagen aus Lehm, Kies und dunklem, noch feuchtem Grund"""
    m = bpy.data.materials.new('m06_schnitt'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); z = rech(nt, 'ADD', objz(nt), rech(nt, 'MULTIPLY_ADD', _rau(nt, _map(nt, (5, 5, 1)), 1., 4, .2, .8), .022, -.011)); c = nt.nodes.new('ShaderNodeValToRGB'); e = c.color_ramp.elements; S_ = [(0, '#3d2a1b'), (.20, '#543a25'), (.27, '#8a6a47'), (.42, '#9b7b55'), (.46, '#6b4c31'), (.60, '#7f5d3e'), (1, '#8f6c49')]
    while len(e) < len(S_): e.new(.5)
    for i, (p, f) in enumerate(S_): e[i].position = p; e[i].color = srgb(f)
    L.new(rech(nt, 'DIVIDE', z, .10), c.inputs[0]); k = _mal(nt, c.outputs[0], _rau(nt, o, 260, 3, .3, .7, .78, 1.15)); v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 88; L.new(_map(nt, (1, 1, 1.5)), v.inputs['Vector']); k = _misch(nt, rech(nt, 'MULTIPLY', _bereich(nt, v.outputs['Distance'], .30, .22), rech(nt, 'MULTIPLY', _bereich(nt, z, .020, .028), _bereich(nt, z, .048, .040))), k, '#b7a07e'); L.new(k, b.inputs['Base Color']); L.new(k, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .30; b.inputs['Roughness'].default_value = .92; L.new(_bump(nt, _rau(nt, o, 300, 4, .3, .7), .6, .002), b.inputs['Normal']); return m
def holz_mat(name, hell, dunkel, achse=2, rau=.55, fein=1., coat=0., abge=None):
    """Holz mit Maserung entlang der Achse; abge = Farbe des abblätternden Anstrichs"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; sc = [70 * fein] * 3; sc[achse] = 5. * fein; n = _rau(nt, _map(nt, tuple(sc)), 1., 7, .30, .70, 0, 1, .7); k = _mal(nt, _misch(nt, n, dunkel, hell), _rau(nt, _map(nt, (9, 9, 9)), 1., 3, .3, .7, .80, 1.10)); r = rau
    if abge: sa = [120., 120., 120.]; sa[achse] = 26.; f = rech(nt, 'MULTIPLY', _bereich(nt, _rau(nt, _map(nt, tuple(sa)), 1., 6, .25, .75), .40, .50), _bereich(nt, _rau(nt, _map(nt, (16, 16, 16)), 1., 5, .2, .8), .28, .44)); k = _misch(nt, f, k, _mal(nt, _misch(nt, _rau(nt, _map(nt, (30, 30, 30)), 1., 4, .3, .7), abge, '#c9c3b2'), _rau(nt, _map(nt, (60, 60, 60)), 1., 4, .3, .7, .82, 1.08)))
    L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = r; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12; L.new(_bump(nt, n, .35, .0018), b.inputs['Normal']); return m
def email_mat(b2, z0, z1):
    """emailliertes Blech: warmweiß, glänzend, an Rand und Schrauben kleine Abplatzer mit Rost. Maße im Thermometer: halbe Breite b2, z0 … z1"""
    m = bpy.data.materials.new('m06_email'); nt, b = nodes(m); L = nt.links; o = _map(nt, (1, 1, 1)); x = rech(nt, 'SUBTRACT', b2, rech(nt, 'ABSOLUTE', objz(nt, 0))); z = objz(nt); d = rech(nt, 'MINIMUM', x, rech(nt, 'MINIMUM', rech(nt, 'SUBTRACT', z, z0), rech(nt, 'SUBTRACT', z1, z))); a = rech(nt, 'ADD', d, rech(nt, 'MULTIPLY_ADD', _rau(nt, o, 95, 5, .25, .75), .030, -.0145)); ro = _bereich(nt, a, .0022, .0012); hof = _bereich(nt, a, .0062, .0018); k = _misch(nt, _rau(nt, o, 14, 4, .3, .7), '#f3eee0', '#e9e1cd'); k = _misch(nt, rech(nt, 'MULTIPLY', hof, .55), k, '#c79a62'); k = _misch(nt, ro, k, _misch(nt, _rau(nt, o, 160, 4, .3, .7), '#6a3820', '#2c1c15')); L.new(k, b.inputs['Base Color'])
    L.new(_bereich(nt, ro, 0, 1, .16, .85), b.inputs['Roughness']); L.new(_bereich(nt, ro, 0, 1, .6, 0), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .04; L.new(_bump(nt, ro, -.5, .0012, _bump(nt, _rau(nt, o, 24, 2, .3, .7), .10, .002)), b.inputs['Normal']); return m
def glas_mat_(name, ton=(.97, .985, .98), grund=.03):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*ton, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03; fr = N.new('ShaderNodeFresnel'); ge = N.new('ShaderNodeNewGeometry'); L.new(rech(nt, 'MULTIPLY_ADD', ge.outputs['Backfacing'], 1 / 1.5 - 1.5, 1.5), fr.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(rech(nt, 'MULTIPLY_ADD', fr.outputs[0], .9, grund), mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
SONNE = (-.215, .625, .108)                               # x, z auf der Rückwand, Radius
def himmel_mat(W_, hz=.268, glut=1.):
    """glühender Dunsthimmel mit großer Sonne; nahe am Horizont flimmert alles (Hügel, Luftspiegelung, Sonnenrand). Gibt (Stoff, Glut-Eingang) zurück"""
    m = bpy.data.materials.new('m06_himmel'); nt, b = nodes(m); L = nt.links; N = nt.nodes; z0, x0 = objz(nt), objz(nt, 0); q = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'MULTIPLY', x0, 7.), q.inputs[0]); L.new(rech(nt, 'MULTIPLY', z0, 62.), q.inputs[2])
    def fl(sc, loc): n = N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 2.; mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = loc; L.new(q.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector']); W_.append(n.inputs['W']); return rech(nt, 'SUBTRACT', n.outputs[0], .5)
    am = _bereich(nt, z0, hz + .60, hz, .010, .034); x = rech(nt, 'ADD', x0, rech(nt, 'MULTIPLY', fl(1., (0, 0, 0)), am)); z = rech(nt, 'ADD', z0, rech(nt, 'MULTIPLY', fl(1., (5, 2, 9)), rech(nt, 'MULTIPLY', am, .55)))
    c = N.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'EASE'; e = c.color_ramp.elements; S_ = [(0, '#ffdfae'), (.14, '#fbc27e'), (.42, '#ec9850'), (.72, '#cf6f35'), (1, '#a24a26')]
    while len(e) < len(S_): e.new(.5)
    for i, (p, f) in enumerate(S_): e[i].position = p; e[i].color = srgb(f)
    r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = hz; r.inputs['From Max'].default_value = H; L.new(z, r.inputs[0]); L.new(r.outputs[0], c.inputs[0]); k = c.outputs[0]; k = _misch(nt, rech(nt, 'MULTIPLY', _rau(nt, _map(nt, (1.5, 1.5, 13)), 1.6, 5, .46, .74), rech(nt, 'MULTIPLY', _bereich(nt, z, hz + .08, hz + .35), .30)), k, '#ffd9a4')
    d = rech(nt, 'SQRT', rech(nt, 'ADD', rech(nt, 'POWER', rech(nt, 'SUBTRACT', x, SONNE[0]), 2.), rech(nt, 'POWER', rech(nt, 'SUBTRACT', z, SONNE[1]), 2.))); hof = rech(nt, 'EXPONENT', rech(nt, 'MULTIPLY', rech(nt, 'MAXIMUM', rech(nt, 'SUBTRACT', d, SONNE[2]), 0.), -7.5)); k = _misch(nt, rech(nt, 'MULTIPLY', hof, .62), k, '#fff0cf'); so = _bereich(nt, d, SONNE[2] + .0035, SONNE[2] - .0035)
    def huegel(k, hoch, sc, seed, farbe, dicht): h = rech(nt, 'ADD', hz, rech(nt, 'MULTIPLY', _rau1(nt, x, sc, seed), hoch)); return _misch(nt, rech(nt, 'MULTIPLY', _bereich(nt, rech(nt, 'SUBTRACT', z, h), .0015, -.0015), dicht), k, farbe)
    k = huegel(k, .085, 3.2, 1.3, '#dd9f69', .55); k = huegel(k, .045, 5.5, 7.7, '#b97d52', .62); sp = _misch(nt, _bereich(nt, fl(1.6, (2, 1, 4)), -.10, .12), '#c98d5a', '#ffe2b4'); k = _misch(nt, _bereich(nt, z, hz + .001, hz - .003), k, sp); L.new(k, b.inputs['Base Color']); st = rech(nt, 'MULTIPLY_ADD', so, 7., 1.); L.new(_mal(nt, _misch(nt, so, k, '#fff1cf'), st), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = 0.; return m
def _rau1(nt, x, sc, seed):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '1D'; n.inputs['Detail'].default_value = 4; n.inputs['Scale'].default_value = sc; L = nt.links; L.new(rech(nt, 'ADD', x, seed), n.inputs['W']); return n.outputs[0]

# ==================== Thermometer ====================
def grad_z(t): return TN + TS * t                          # Skala ist streng linear: 1 Grad = 0,0104 Einheiten
def schrift(text, hoehe, m, x, y, z, datei='font_IT600.ttf', tief=.0008):
    """flache, leicht erhabene Schrift auf der Vorderseite (Blick aus −y); hoehe = Versalhöhe, (x, z) = Mitte"""
    cu = bpy.data.curves.new('m06_schrift', 'FONT'); cu.body = text; cu.font = bpy.data.fonts.load(f'{D}/{datei}', check_existing=True); cu.size = 1.; cu.extrude = .5; cu.resolution_u = 6; o = link(bpy.data.objects.new('m06_schrift', cu)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    n = len(me.vertices); v = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); F = [tuple(p.vertices) for p in me.polygons]; bpy.data.meshes.remove(me); s = hoehe / .727; a, b = v[:, 0].min(), v[:, 0].max(); c, d = v[:, 1].min(), v[:, 1].max()
    return np.stack([(v[:, 0] - (a + b) / 2) * s + x, y - (v[:, 2] + .5) * tief + .0003, (v[:, 1] - (c + d) / 2) * s + z], 1), F
def thermometer(m):
    """Brett aus dunklem Holz, Emailleblech mit Skala 0 bis 50, Glasröhre mit roter Säule, Messingbeschläge. Gibt (Leerobjekt, stellen(T)) zurück"""
    e = m.an(empty('m06_thermometer')); an = lambda o, **k: m.an(o, eltern=e, **k); messing = brushed('m06_messing', '#b98a3e', .26, axis=2, amt=.10, sc=(6, 90, 90), bump=.03); tinte = M('m06_tinte', '#1b1c1d', .35); rot = bpy.data.materials.get('m06_rot') or mat('m06_rot', '#c20d14', .18, coat=1., emit=.35); m.glut(rot)
    hb, top = .122, .735; P = [(-hb, -.075), (hb, -.075), (hb, top)] + [(hb * math.cos(a), top + .052 * math.sin(a)) for a in np.linspace(0, math.pi, 25)[1:-1]] + [(-hb, top)]; g = Netz('m06_brett'); g.prisma(P, -.012, .012, holz_mat('m06_brettholz', '#7d5230', '#3c2414', 2, .42, 1.1, .35)); o = an(g.fertig()); b = o.modifiers.new('b', 'BEVEL'); b.width = .0042; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); [setattr(p, 'use_smooth', False) for p in o.data.polygons]
    pb, z0, z1 = .101, .078, .728; P = [(x, z + (z0 + z1) / 2) for x, z in rrect_poly(2 * pb, z1 - z0, .012, 8)]; g = Netz('m06_email'); g.prisma(P, -.0185, -.0125, email_mat(pb, z0, z1)); o = an(g.fertig()); b = o.modifiers.new('b', 'BEVEL'); b.width = .0016; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)
    g = Netz('m06_skala'); y = -.0185
    for t in range(0, 51):
        l, d = (.030, .0023) if t % 10 == 0 else (.0215, .0016) if t % 5 == 0 else (.0130, .00105)
        for q in (-1, 1): g.box((l, .0012, d), (q * (.0165 + l / 2), y - .0002, grad_z(t)), tinte)
    for t in range(0, 51, 10):
        for q in (-1, 1): V, F = schrift(str(t), .036, tinte, q * .0745, y, grad_z(t)); g.add(V, F, tinte)
    for q in (-1, 1): V, F = schrift('°C', .0185, tinte, q * .0745, y, .7045); g.add(V, F, tinte)
    an(g.fertig()); yr = y - .0128; gl = glas_mat_('m06_glas'); g = Netz('m06_roehre'); g.dreh([(.0, .098), (.0125, .100), (.0190, .1075), (.0212, .1190), (.0190, .1305), (.0135, .1385), (.0115, .1445), (.0115, .7000), (.0100, .7075), (.0060, .7120), (.0, .7135)], (0, yr, 0), gl, 32); r = an(g.fertig()); r.visible_shadow = False
    g = Netz('m06_kugel'); g.dreh([(.0, .1005), (.0105, .1025), (.0165, .1090), (.0184, .1190), (.0165, .1285), (.0115, .1350), (.0078, .1400), (.0078, .1500)], (0, yr, 0), rot, 28); an(g.fertig()); g = Netz('m06_saeule'); g.zyl((0, 0, 0), (0, 0, 1), .0078, rot, 24); s = an(g.fertig((0, yr, .1495)), bewegt=True); g = Netz('m06_kuppe'); g.dreh([(.0078, -.0032), (.0072, -.0014), (.0048, -.0003), (0, 0)], (0, 0, 0), rot, 24); k = an(g.fertig((0, yr, .5)), bewegt=True)
    g = Netz('m06_beschlag')
    for z in (.1470, .6900): g.ring(.0128, (0, yr, z), messing, .0021, 32, 8, (0, 0, 1)); g.box((.052, .0022, .0085), (0, y - .0010, z), messing, .0008); [g.dreh([(.0, .0030), (.0022, .0026), (.0031, .0008), (.0031, 0)], (q * .0205, y - .0018, z), messing, 14, (0, -1, 0)) for q in (-1, 1)]
    for x, z in ((-.090, .0895), (.090, .0895), (-.090, .7165), (.090, .7165)): g.dreh([(.0, .0028), (.0030, .0024), (.0046, .0008), (.0046, 0)], (x, y, z), messing, 18, (0, -1, 0)); g.box((.0066, .0006, .0011), (x, y - .0028, z), M('m06_schlitz', '#2a2016', .7), 0, (0, .6 + 9 * x, 0))
    g.box((.030, .003, .030), (0, -.0135, .7565), messing, .001); g.ring(.0135, (0, -.0165, .7890), messing, .0024, 36, 10, (0, 1, .15)); g.dreh([(.0, .0040), (.0035, .0034), (.0052, .0010), (.0052, 0)], (0, -.0150, .7600), messing, 18, (0, -1, 0)); an(g.fertig())
    def stellen(T_): z = grad_z(T_); k.location = (0, yr, z); s.scale = (1, 1, z - .0030 - .1495)
    e.location = (TX, TY, float(bett(TX, TY)) - .012); e.rotation_euler = (-.085, .105, -.075); return e, stellen
def temperatur(t):
    """vor t = 0 bei 36 (kaum Bewegung), steigt von 0,2 bis 2,0 s weich auf genau 41,8 und bleibt"""
    if t >= 2.: return 41.8
    return lerp(36. + .06 * math.sin(t * .9) * (1 - ss(-.8, .2, t)), 41.8, ss(.2, 2., t) * .55 + s5(.2, 2., t) * .45)

# ==================== Boot, Pfähle, Baum, Gras ====================
def boot_netz():
    """altes Ruderboot in Klinkerbauweise (m): Spanten, Duchten, abblätternder Anstrich; Bug bei +y, Kiel auf z = 0"""
    au = holz_mat('m06_bootaussen', '#a78a68', '#6d5238', 1, .7, .10, 0, '#4f7f8e'); inn = holz_mat('m06_bootinnen', '#b3946c', '#775a3c', 1, .75, .10); ra = holz_mat('m06_bootrand', '#d0c3a6', '#8f7a5a', 1, .65, .10, 0, '#cfc7b2'); u = np.linspace(0, 1, 34); b = .74 * np.sin(np.clip(u * .86 + .34, 0, 1.2) / 1.2 * math.pi) ** .62 * (1 - sm(.80, 1., u) * .96); s = .52 + .06 * (1 - u) ** 2 + .24 * u ** 3; k = .02 + .30 * sm(.86, 1., u) ** 1.6 + .03 * (1 - u) ** 2; NP = 6; T_ = np.concatenate([(i + np.array([0., .5, .985])) / NP for i in range(NP)] + [[1.]]); g = Netz('m06_boot'); y = (u - .5) * 4.0
    def haut(dick, m, inn_=False):
        for q in (-1, 1):
            V = []
            for i in range(len(u)): t = T_; x = b[i] * (1 - (1 - t) ** 2.1) ** .78; z = k[i] + (s[i] - k[i]) * (.10 * t + .90 * t ** 1.9); st = (0 if inn_ else .020) * (1 - (t * NP) % 1.) * (t < 1) * min(1, b[i] / .2); V.append(np.stack([q * np.maximum(x - dick + st, 0.), 0 * t + y[i], z + dick * .8 * (1 - t)], 1))
            n = len(T_); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(u) - 1) for j in range(n - 1)]; g.add(np.concatenate(V), F if (q > 0) != inn_ else [f[::-1] for f in F], m, False)
    haut(0., au); haut(.035, inn, True)
    for q in (-1, 1): g.zug([(q * max(b[i] - .012, .004), y[i], s[i] + .008) for i in range(len(u))], [.034] * len(u), ra, 6)
    i = 0; sp = [(q * b[i] * (1 - (1 - t) ** 2.1) ** .78, k[i] + (s[i] - k[i]) * (.10 * t + .90 * t ** 1.9)) for q, R_ in ((-1, T_[::-1]), (1, T_)) for t in R_]; g.prisma(sp, y[0] - .02, y[0] + .025, au); g.box((1.10, .07, .05), (0, y[0], s[0] + .01), ra, .012)
    g.zug([(0, y[i], k[i] - .025) for i in range(0, 34, 1)], .030, ra, 6); g.box((.05, .06, .30), (0, y[-1] - .01, s[-1] - .10), ra, .015)
    for i in range(3, 31, 4): g.zug([(q * max(b[i] * (1 - (1 - t) ** 2.1) ** .78 - .05, .0), y[i], k[i] + (s[i] - k[i]) * (.10 * t + .90 * t ** 1.9) + .035 * (1 - t)) for q, R_ in ((-1, T_[::-3]), (1, T_[1::3])) for t in R_], .020, inn, 5)
    for x in np.linspace(-.30, .30, 5): g.box((.125, 2.7, .022), (x, -.15, .135), inn, .006)
    for yy in (-1.55, -.35, .75): i = int(np.argmin(np.abs(y - yy))); g.box((2 * b[i] * .90 - .06, .26, .035), (0, yy, s[i] - .15), ra, .010)
    for q in (-1, 1): i = int(np.argmin(np.abs(y - .15))); g.zyl((q * b[i], .15, s[i] + .02), (q * b[i], .15, s[i] + .13), .016, M('m06_eisen', '#5b3a28', .8), 8)
    g.zug([(-.42, -1.35, s[8] - .10), (.10, .20, s[20] - .06), (.52, 1.10, s[25] + .055), (.66, 1.52, s[28] + .10)], .026, inn, 7); g.box((.15, .62, .018), (.80, 1.95, s[28] + .155), inn, .008, (.08, .1, -.32)); return g.netz()
def baum_kahl(seed=11):
    """kahler, vertrockneter Baum, Höhe rund 0,42 Einheiten"""
    R = np.random.default_rng(seed); ri = holz_mat('m06_rinde', '#6a5442', '#33261c', 2, .9, 1.6); g = Netz('m06_baum')
    def ast(p, d, l, r, tiefe):
        n = 6 if tiefe < 2 else 4; P = [p]; q = np.array(d, float); kr = R.normal(size=3) * .30
        for _ in range(n): q = q + kr / n + R.normal(size=3) * .13 + np.array([0, 0, .05]); q /= np.linalg.norm(q); P.append(P[-1] + q * l / n)
        rr = [r * (1 - .50 * i / n) for i in range(n + 1)] if tiefe < 4 else [r * (1 - .85 * i / n) for i in range(n + 1)]; g.zug([tuple(x) for x in P], rr, ri, 8 if tiefe < 2 else 5 if tiefe < 4 else 3, kappe=tiefe >= 4)
        if tiefe >= 5: return
        for i in range(2 if tiefe else 3): a = R.normal(size=3); a -= q * (a @ q); a /= np.linalg.norm(a); w = .42 + .38 * R.random(); ast(P[-1], q * math.cos(w) + a * math.sin(w), l * (.62 + .20 * R.random()), rr[-1] * (.92 - .16 * i), tiefe + 1)
        if tiefe and R.random() < .75: i = int(R.integers(2, n)); a = R.normal(size=3); a -= q * (a @ q); a /= np.linalg.norm(a); ast(P[i], q * .5 + a * .85, l * .50, rr[i] * .5, max(tiefe + 1, 3))
    ast(np.array([0, 0, -.02]), (.10, -.02, 1.), .135, .0135, 0)
    for a in np.linspace(0, TAU, 6)[:-1]: g.zug([(.004 * math.cos(a), .004 * math.sin(a), .022), (.016 * math.cos(a), .016 * math.sin(a), .004), (.040 * math.cos(a + .3), .040 * math.sin(a + .3), -.010)], [.0075, .0058, .002], ri, 6)
    return g.netz()
def gras_netz(seed, m, n=46, h=.050):
    """dürres Grasbüschel mit überhängenden Halmen"""
    R = np.random.default_rng(seed); V, F = [], []
    for i in range(n):
        a = R.random() * TAU; r = .012 * R.random() ** .6; l = h * (.45 + .75 * R.random()); w = .0009 + .0005 * R.random(); k = l * (.18 + .75 * R.random() ** 1.5); d = a + .8 * R.normal(); dx, dy = math.cos(d), math.sin(d); b = len(V); x, y = r * math.cos(a), r * math.sin(a)
        for u, f in ((0, 1.), (.4, .85), (.75, .6), (1., .08)): z = l * (u - .42 * u ** 3 * min(1., k / l * 1.3)); V += [(x + dx * k * u ** 2 + dy * w * f, y + dy * k * u ** 2 - dx * w * f, z), (x + dx * k * u ** 2 - dy * w * f, y + dy * k * u ** 2 + dx * w * f, z)]
        F += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(3)]
    me = bpy.data.meshes.new(f'm06_gras{seed}'); me.from_pydata(V, [], F); me.materials.append(m); me.update(); return me
def pfahl_netz(h, r, seed):
    """alter Anlegepfahl mit eingetrocknetem Algenrand: so hoch stand einmal das Wasser"""
    def f(nt, b): L = nt.links; o = _map(nt, (1, 1, 1)); n = _rau(nt, _map(nt, (150, 150, 9)), 1., 6, .3, .7); z = rech(nt, 'ADD', objz(nt), rech(nt, 'MULTIPLY_ADD', _rau(nt, o, 60, 4, .3, .7), .016, -.008)); k = _misch(nt, n, '#5d4733', '#a08a6d'); k = _misch(nt, rech(nt, 'MULTIPLY', _bereich(nt, z, .135, .125), .72), k, _misch(nt, _rau(nt, o, 120, 4, .3, .7), '#4e4a2e', '#8b8560')); k = _misch(nt, rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', _bereich(nt, z, .125, .130), _bereich(nt, z, .143, .137)), .7), k, '#d8d0b4'); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; L.new(_bump(nt, n, .8, .003), b.inputs['Normal'])
    g = Netz('m06_pfahl'); R = np.random.default_rng(seed); g.dreh([(r * 1.05, -.03), (r, .0), (r * .97, h * .5), (r * .94, h - .006), (r * .82, h), (0, h + .002)], (0, 0, 0), G_('m06_pfahl', f), 20); return g.netz()

# ==================== Miniatur ====================
def bau():
    m = Mini(6); W_ = []; huelle(m, himmel_mat(W_)); R = np.random.default_rng(8)
    V, F, A = schollen(); m.an(link(bpy.data.objects.new('m06_schollen', netz_np('m06_schollen', V, F, [lehm_mat()], None, True, {'scholle': A}))))
    # Untergrund und Böschung mit Schnittkante
    x = np.linspace(-.5, .5, 190); y = VORN + (T - .004 - VORN) * np.linspace(0, 1, 200); X, Y = np.meshgrid(x, y); Z = np.maximum(ufer(X, Y), bett(X, Y) - .048); Z = Z + .004 * sm(0, .02, Z - bett(X, Y)) * rausch(_R3, X, Y, 45.); n = X.shape; ix = np.arange(X.size).reshape(n); G = np.stack([ix[:-1, :-1].ravel(), ix[:-1, 1:].ravel(), ix[1:, 1:].ravel(), ix[1:, :-1].ravel()], 1); r = np.arange(len(x) - 1); N0 = X.size
    m.an(link(bpy.data.objects.new('m06_erde', netz_np('m06_erde', np.concatenate([np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), np.stack([x, 0 * x + VORN, 0 * x], 1)]), np.concatenate([G, np.stack([N0 + r, N0 + r + 1, r + 1, r], 1)]), [erde_mat(), m.glut(schnitt_mat())], [0] * len(G) + [1] * len(r), True)))); hz = lambda a, b_: float(max(ufer(a, b_), bett(a, b_)))
    # Krümel und Muschelschalen auf den Schollen
    kr = M('m06_kruemel', '#a9875f', .95); mu = M('m06_muschel', '#e6dcc6', .5); g = Netz('m06_kruemel')
    for i in range(150):
        a, c = (.96 * R.random() - .48, .10 + .75 * R.random()) if i > 45 else (TX + .13 * R.normal(), TY - .02 + .06 * R.normal()); q = .0014 + .0030 * R.random() ** 2; g.X = lage((a, c, hz(a, c) + .006 + q * .3), tuple(R.random(3) * 6), (q, q * .8, q * .65)); g.dreh([(0, -1), (.75, -.7), (1, .05), (.7, .75), (0, 1)], (0, 0, 0), kr, 6, glatt=False)
    for i in range(16): a, c = .8 * R.random() - .42, .12 + .5 * R.random(); g.X = lage((a, c, hz(a, c) + .0085), (.5 * R.normal(), .5 * R.normal(), R.random() * 6), .0052); g.dreh([(1, 0), (.86, .30), (.5, .52), (0, .6)], (0, 0, 0), mu, 12)
    g.X = Matrix(); m.an(g.fertig())
    therm, stellen = thermometer(m)
    # Boot, Pfähle, Tau
    s = .084; bo = m.an(kopie(boot_netz(), (-.262, .575, ZB + .006), -.62, s, 'm06_boot')); bo.rotation_euler = (.03, -.24, -.62); PF = [(-.385, .835, .235, .0125, .10, -.05), (-.315, .905, .185, .0115, -.06, .04)]
    for i, (a, c, h, r_, k1, k2) in enumerate(PF): o = m.an(kopie(pfahl_netz(h, r_, i), (a, c, hz(a, c) - .004), i * 2., 1., 'm06_pfahl')); o.rotation_euler = (k1, k2, i * 2.)
    # Baum und Gras
    TB = (.345, .955); ba = m.an(kopie(baum_kahl(), (*TB, hz(*TB)), .6, 1.06, 'm06_baum'), bewegt=True); gm = laubmat('m06_gras', '#b08a4a', '#dcc084', .35); NG = [gras_netz(i, gm) for i in range(4)]; halme = []; PS = []
    for i in range(400):
        a, c = .94 * R.random() - .47, .14 + .98 * R.random(); d = float(ufer(a, c) - bett(a, c))
        if d > .010 and math.hypot(a - TB[0], c - TB[1]) > .03 and len(PS) < 74 and all(math.hypot(a - u, c - v) > .032 for u, v in PS): PS.append((a, c))
    PS += [(.30, .30), (-.40, .30), (.215, .62), (-.13, .74), (.40, .22), (.02, .80)]
    for i, (a, c) in enumerate(PS): o = m.an(kopie(NG[i % 4], (a, c, hz(a, c) - .003), R.random() * TAU, .7 + .75 * R.random(), 'm06_gras'), bewegt=True); halme.append((o, o.rotation_euler.z, R.random() * TAU, a))
    # Staubschleier über dem Boden
    st = bpy.data.materials.new('m06_staub'); st.use_nodes = True; nt = st.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb('#ffd5a0'); em.inputs[1].default_value = .85; mx = N.new('ShaderNodeMixShader'); we = N.new('ShaderNodeValue'); q = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'SUBTRACT', objz(nt, 0), we.outputs[0]), q.inputs[0]); L.new(rech(nt, 'MULTIPLY', objz(nt, 2), 2.6), q.inputs[1]); L.new(objz(nt, 1), q.inputs[2]); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 5.5; ns.inputs['Detail'].default_value = 5; L.new(q.outputs[0], ns.inputs['Vector'])
    al = rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', _bereich(nt, ns.outputs[0], .34, .74), rech(nt, 'MULTIPLY', _bereich(nt, objz(nt, 2), .30, .0), _bereich(nt, objz(nt, 2), -.10, .02))), rech(nt, 'MULTIPLY', _bereich(nt, rech(nt, 'ABSOLUTE', objz(nt, 0)), .47, .30), .62)); L.new(al, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.glut(st); m.vals.append((we.outputs[0], 'default_value'))
    for c in (.72, 1.04): w = m.an(link(bpy.data.objects.new('m06_staub', netz_np('m06_staub', [(-.48, 0, -.10), (.48, 0, -.10), (.48, 0, .30), (-.48, 0, .30)], [(0, 1, 2, 3)], [st], None, False)))); w.location = (0, c, ZB + .03); w.visible_shadow = False
    # Licht: Sonne von hinten links, harte Mittagssonne von vorn links oben, warmer Aufheller
    m.lampe((-.26, 1.06, .74), (.05, .30, .10), .16, 13., '#ffb469'); m.lampe((-.36, .05, 1.16), (.08, .52, .30), .07, 15., '#ffe6c2'); m.lampe((.35, .03, .95), (.05, .6, .35), .40, 2.6, '#ffc890')
    for k in W_: m.vals.append((k, 'default_value'))
    def bewegung(t):
        stellen(temperatur(t)); [setattr(k, 'default_value', t * v + p) for k, v, p in zip(W_, (.95, .80, .70), (3., 7., 11.))]; we.outputs[0].default_value = t * .016
        for o, rz, p, q in halme: o.rotation_euler = (.025 * math.sin(t * 1.3 + p), .05 + .060 * math.sin(t * 1.7 + p * .4 + q * 5) + .025 * math.sin(t * 3.1 + p), rz)
        ba.rotation_euler = (.004 * math.sin(t * .8), .006 * math.sin(t * 1.05 + 1), .6)
    m.bewegung = bewegung; bewegung(0.)
    def nah(t): u = max(-2., min(9., t)); return (.030 + .004 * u, -.80 + .034 * u, .615 + .003 * u), (.052 + .003 * u, .5, .560 + .005 * u), 43.5
    m.kam['nah'] = nah; m.kam['skala'] = lambda t: ((.04, -.02, .72), (.11, .5, .66), 43.5); m.kam['boden'] = lambda t: ((-.10, .02, .36), (-.14, .60, .14), 43.5); return m
