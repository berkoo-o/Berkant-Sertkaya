# Bausteine der Szene G (Doppelgarage und Geldbunker). 1 Einheit = 1 m, Kamera fährt nach +Y, x = 0 ist die Symmetrieachse.
from bahn_teile import *
from wege import *
TEX = f'{D}/g_tex'
# ---------- feste Maße ----------
GT, GB, GH = 4.80, 2.75, 2.45            # Garage: Tiefe (Vorderseite der Panzertür), halbe Breite, Höhe
PW, PH, PD = 1.35, 2.25, .40             # Panzertürflügel: Breite, Höhe, Dicke
GA0, GA1, GAB, GAH = 5.20, 9.60, 1.30, 2.55     # Gang: Anfang, Ende, halbe Breite, Höhe
TA, TH, TM, TN = 1.85, 3.55, 3.20, 13    # Tresor: halbe Gangbreite, Höhe, Feldlänge, Feldzahl
YK, YD = 17.00, 17.94                    # Rollwagen mit Karton, runder Deckel

# ---------- Netz-Sammler ----------
def _fase_topo():
    S = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; ix, V, F = {}, [], []
    for c in S:
        for a in range(3): ix[c, a] = len(V); V.append((c, a))
    for a in range(3):
        u, v = [k for k in range(3) if k != a]
        for s in (-1, 1):
            q = []
            for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c = [0] * 3; c[a], c[u], c[v] = s, su, sv; q.append(ix[tuple(c), a])
            F.append(q)
        for su in (-1, 1):
            for sv in (-1, 1): c0 = [0] * 3; c0[u], c0[v] = su, sv; c1 = list(c0); c0[a], c1[a] = -1, 1; F.append([ix[tuple(c0), u], ix[tuple(c1), u], ix[tuple(c1), v], ix[tuple(c0), v]])
    F += [[ix[c, k] for k in range(3)] for c in S]; C = np.array([c for c, a in V], float); A = np.array([a for c, a in V]); P = C * (1 - .2 * (np.arange(3)[None] != A[:, None])); G = []
    for f in F: q = P[f]; n = np.cross(q[1] - q[0], q[2] - q[0]); G.append(tuple(f if n @ q.mean(0) > 0 else f[::-1]))
    return C, A, G
_FC, _FA, _FF = _fase_topo(); _BF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
class Bau:
    """viele einfache Körper in einem Netz; X = aktuelle Lage (Matrix), alle Maße in m"""
    def __init__(s, name): s.name, s.V, s.F, s.I, s.S, s.M, s.n, s.X = name, [], [], [], [], [], 0, Matrix()
    def add(s, V, F, m, smooth=False):
        if m not in s.M: s.M.append(m)
        k = s.M.index(m); V = np.asarray(V, float).reshape(-1, 3); X = np.array(s.X); s.V.append(V @ X[:3, :3].T + X[:3, 3]); b = s.n; s.F += [tuple(i + b for i in f) for f in F]; s.I += [k] * len(F); s.S += (smooth if hasattr(smooth, '__len__') else [smooth] * len(F)); s.n += len(V); return s
    def box(s, size, loc, m, b=0., rot=None):
        h = np.array(size, float) / 2
        if b > 0: b = min(b, h.min() * .98); V = _FC * (h - b * (np.arange(3)[None] != _FA[:, None])); F = _FF
        else: x, y, z = h; V = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]); F = _BF
        if rot is not None: V = V @ np.array(Euler(rot).to_matrix()).T
        return s.add(V + np.array(loc, float), F, m)
    def zyl(s, p, q, r, m, n=16, r2=None, kappe=True):
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d = d / L; u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.arange(n) / n * TAU; C = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v; r2 = r if r2 is None else r2
        V = np.concatenate([p + C * r, q + C * r2]); F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; s.add(V, F, m, True)
        if kappe: s.add(V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
        return s
    def zug(s, P, r, m, n=10, zu=False, kappe=True):
        """Rohr entlang einer Punktliste"""
        P = np.array(P, float); K = len(P); T = np.array([P[(i + 1) % K if zu else min(i + 1, K - 1)] - P[(i - 1) % K if zu else max(i - 1, 0)] for i in range(K)]); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); V = []; a = np.arange(n) / n * TAU; R_ = r if hasattr(r, '__len__') else [r] * K
        for i in range(K): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); v = np.cross(T[i], u); V.append(P[i] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) * R_[i])
        F = [(k * n + i, k * n + (i + 1) % n, ((k + 1) % K) * n + (i + 1) % n, ((k + 1) % K) * n + i) for k in range(K if zu else K - 1) for i in range(n)]; s.add(np.concatenate(V), F, m, True)
        if kappe and not zu: s.add(np.concatenate([V[0], V[-1]]), [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
        return s
    def dreh(s, prof, loc, m, n=32, achse=(0, 0, 1), glatt=True, a0=0.):
        """Drehkörper [(r, z), …] um die Achse durch loc"""
        q = np.array(Vector(achse).to_track_quat('Z', 'Y').to_matrix()); a = np.arange(n) / n * TAU + a0; V = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, z)], 1) for r, z in prof]) @ q.T + np.array(loc, float); K = len(prof)
        return s.add(V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(K - 1) for i in range(n)], m, glatt)
    def ring(s, r, loc, m, d=.03, n=48, k=10, achse=(1, 0, 0)):
        """Torus"""
        q = np.array(Vector(achse).to_track_quat('Z', 'Y').to_matrix()); return s.zug([tuple(q @ np.array((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), 0)) + np.array(loc, float)) for i in range(n)], d, m, k, True)
    def flach(s, P, m): return s.add(P, [tuple(range(len(P)))], m)
    def prisma(s, P, a0, a1, m, achse='y'):
        """Vieleck [(u, v), …] entlang einer Achse ausgezogen: y → (u, a, v), x → (a, u, v), z → (u, v, a)"""
        g = {'y': lambda u, v, a: (u, a, v), 'x': lambda u, v, a: (a, u, v), 'z': lambda u, v, a: (u, v, a)}[achse]; n = len(P); V = [g(u, v, a) for a in (a0, a1) for u, v in P]; F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]; s.add(V, F, m); return s
    def netz(s):
        me = bpy.data.meshes.new(s.name); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F); [me.materials.append(m) for m in s.M]; me.polygons.foreach_set('material_index', s.I); me.polygons.foreach_set('use_smooth', s.S); me.update(); return me
    def fertig(s, loc=(0, 0, 0), rz=0.): o = link(bpy.data.objects.new(s.name, s.netz())); o.location = loc; o.rotation_euler = (0, 0, rz); return o
def lage(loc=(0, 0, 0), rot=(0, 0, 0), s=1.): return Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ (Matrix.Diagonal((*((s,) * 3 if not hasattr(s, '__len__') else s), 1.)))

# ---------- Materialien ----------
def bild(name, farbe=True):
    im = bpy.data.images.get(name) or bpy.data.images.load(f'{TEX}/{name}.png'); im.name = name; im.colorspace_settings.name = 'sRGB' if farbe else 'Non-Color'; return im
def _tex(nt, name, vec, farbe=True, box=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bild(name, farbe); t.interpolation = 'Linear'; nt.links.new(vec, t.inputs[0])
    if box: t.projection = 'BOX'; t.projection_blend = .02
    return t.outputs[0]
def _map(nt, sc, loc=(0, 0, 0), quelle='Object', rot=(0, 0, 0)):
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; mp.inputs['Location'].default_value = loc; mp.inputs['Rotation'].default_value = rot; nt.links.new(tc.outputs[quelle], mp.inputs[0]); return mp.outputs[0]
def _rau(nt, vec, sc, det=4, a=.35, b=.65, v0=0., v1=1., verz=0.):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = verz; nt.links.new(vec, n.inputs['Vector']); r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = a, b, v0, v1; nt.links.new(n.outputs[0], r.inputs[0]); return r.outputs[0]
def _bump(nt, h, st, di, vor=None):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = di; nt.links.new(h, b.inputs['Height'])
    if vor is not None: nt.links.new(vor, b.inputs['Normal'])
    return b.outputs[0]
def _mal(nt, col, fac):
    m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'SCALE'; nt.links.new(col, m.inputs[0]); nt.links.new(fac, m.inputs['Scale']); return m.outputs[0]
def _misch(nt, f, a, b):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'
    for s_, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, (int, float)): m.inputs[s_].default_value = v
        elif isinstance(v, (tuple, list)): m.inputs[s_].default_value = tuple(v)
        elif isinstance(v, str): m.inputs[s_].default_value = srgb(v)
        else: nt.links.new(v, m.inputs[s_])
    return m.outputs[2]
def _z(nt, welt=True):
    g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], s.inputs[0]); return s.outputs
def _bereich(nt, v, a, b, v0=0., v1=1.):
    r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = a, b, v0, v1; nt.links.new(v, r.inputs[0]); return r.outputs[0]
def G_(name, f):
    """Material nur einmal anlegen: f(nt, bsdf)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt, b = nodes(m); f(nt, b); return m
def pflaster_mat():
    def f(nt, b):
        L = nt.links; v = _map(nt, (.25, .25, 1), (.125, 0, 0)); c = _tex(nt, 'pflaster_c', v); h = _tex(nt, 'pflaster_h', v, False); o = _map(nt, (1, 1, 1)); nass = _rau(nt, o, .42, 3, .40, .62); gr = _rau(nt, o, .9, 4, .3, .7, .80, 1.18); c = _mal(nt, _mal(nt, c, gr), _bereich(nt, nass, 0, 1, 1.05, .62)); L.new(c, b.inputs['Base Color'])
        ho = nt.nodes.new('ShaderNodeMath'); ho.operation = 'MULTIPLY_ADD'; L.new(h, ho.inputs[0]); ho.inputs[1].default_value = -.22; L.new(_bereich(nt, nass, 0, 1, .80, .46), ho.inputs[2]); L.new(ho.outputs[0], b.inputs['Roughness']); L.new(_bump(nt, h, .85, .030), b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .55
    return G_('g_pflaster', f)
def putz_mat(name='g_putz', c='#d8cfbe', c2='#c3b8a4', fuss='#8f8574'):
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); lauf = _map(nt, (1.4, 1.4, .22)); k = _misch(nt, _rau(nt, lauf, 1.1, 5, .38, .72), c, c2); z = _z(nt)[2]; k = _misch(nt, _bereich(nt, z, .55, .02, 0, .55), k, fuss); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .86; v = _map(nt, (.5, .5, .5)); L.new(_bump(nt, _tex(nt, 'putz_h', v, False, True), .55, .006), b.inputs['Normal'])
    return G_(name, f)
def schiefer_mat(name='g_schiefer', schraeg=None):
    """Schieferdeckung; schraeg = Neigung in Grad für die Dachflächen (Koordinate läuft dann die Schräge hinauf)"""
    def f(nt, b):
        L = nt.links
        if schraeg is None: v = _map(nt, (1 / 2.4, 1 / 2.4, .5))
        else:
            sx = _z(nt); c = nt.nodes.new('ShaderNodeCombineXYZ'); a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = 1 / 2.4; L.new(sx[1], a.inputs[0]); d = nt.nodes.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; d.inputs[1].default_value = .5 / math.sin(math.radians(schraeg)); L.new(sx[2], d.inputs[0]); L.new(a.outputs[0], c.inputs[0]); L.new(d.outputs[0], c.inputs[1]); v = c.outputs[0]
        L.new(_mal(nt, _tex(nt, 'schiefer_c', v, True, schraeg is None), _rau(nt, _map(nt, (1, 1, 1)), .8, 3, .3, .7, .82, 1.1)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .50; L.new(_bump(nt, _tex(nt, 'schiefer_h', v, False, schraeg is None), .9, .022), b.inputs['Normal'])
    return G_(name, f)
def beton_mat2(name='g_beton', hell=1., kachel=(5., 2.5), loc=(0, 0, 0), rough=.72, tint=None):
    def f(nt, b):
        L = nt.links; v = _map(nt, (1 / kachel[0], 1 / kachel[0], 1 / kachel[1]), loc); c = _tex(nt, 'beton_c', v, True, True); k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; L.new(c, k.inputs[0]); t = srgb(tint)[:3] if tint else (1, 1, 1); k.inputs[1].default_value = tuple(hell * q for q in t); L.new(k.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; L.new(_bump(nt, _tex(nt, 'beton_h', v, False, True), .7, .010, _bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 95, 4, .3, .7), .16, .002)), b.inputs['Normal'])
    return G_(name, f)
def boden_mat(name='g_boden', tint='#d2dad8', glanz=.10, loc=(.5, 0, 0)):
    def f(nt, b):
        L = nt.links; v = _map(nt, (.25, .125, 1), loc); k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; L.new(_tex(nt, 'boden_c', v), k.inputs[0]); k.inputs[1].default_value = srgb(tint)[:3]; L.new(k.outputs[0], b.inputs['Base Color']); L.new(_bereich(nt, _tex(nt, 'boden_r', v, False), .1, .95, .42 - glanz, .50 - glanz), b.inputs['Roughness']); L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 38, 4, .3, .7), .10, .003), b.inputs['Normal'])
    return G_(name, f)
def c_(nt, c): n = nt.nodes.new('ShaderNodeRGB'); n.outputs[0].default_value = srgb(c); return n.outputs[0]
def pappe_mat(name='g_pappe', c='#9c7148'):
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); L.new(_mal(nt, _mal(nt, c_(nt, c), _rau(nt, o, 3.1, 3, .3, .7, .93, 1.05)), _rau(nt, _map(nt, (60, 60, 900)), 1., 3, .2, .8, .93, 1.07)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; L.new(_bump(nt, _rau(nt, o, 160, 3, .3, .7), .12, .002), b.inputs['Normal'])
    return G_(name, f)
def uvmat(name, tex, rough=.6, coat=0., glut=0., bump=0.):
    """Bild über UV; glut = Eigenleuchten"""
    def f(nt, b):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bild(tex); t.extension = 'EXTEND'; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat
        if glut: b.inputs['Base Color'].default_value = (0, 0, 0, 1); nt.links.remove(b.inputs['Base Color'].links[0]); nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut
        if bump: nt.links.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 200, 3, .3, .7), bump, .002), b.inputs['Normal'])
    return G_(name, f)
def nurkamera(name, col, st=1.):
    """leuchtet nur für Kamera und Spiegelungen (kein Rauschen durch kleine grelle Flächen); Stärke = Eingang 1 des Wertknotens"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(col); lp = N.new('ShaderNodeLightPath'); g = N.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = .10; L.new(lp.outputs['Is Glossy Ray'], g.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L.new(lp.outputs['Is Camera Ray'], a.inputs[0]); L.new(g.outputs[0], a.inputs[1]); w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.name = 'staerke'; L.new(a.outputs[0], w.inputs[0]); w.inputs[1].default_value = st; L.new(w.outputs[0], e.inputs[1]); L.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m, w
def flaechenlicht(name, loc, ziel, sx, sy, watt, col, streu=None):
    o = area(name, loc, ziel, sx, watt, col, sy, streu); o.visible_camera = False; return o
def uvflaeche(name, P, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))): return meshob(name, P, [(0, 1, 2, 3)], [list(uv)], [0], [m])
def nebel_an(mats, D0, col):
    """entfernungsabhängiger blauer Abenddunst nur in den genannten Materialien"""
    for mt in mats:
        nt = mt.node_tree; N, L = nt.nodes, nt.links; o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); q = o.inputs[0].links[0].from_socket; cd = N.new('ShaderNodeCameraData'); a = N.new('ShaderNodeMath'); a.operation = 'DIVIDE'; a.inputs[1].default_value = -D0; L.new(cd.outputs['View Distance'], a.inputs[0]); e = N.new('ShaderNodeMath'); e.operation = 'EXPONENT'; L.new(a.outputs[0], e.inputs[0]); f = N.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1.; L.new(e.outputs[0], f.inputs[1]); lp = N.new('ShaderNodeLightPath'); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L.new(f.outputs[0], m.inputs[0]); L.new(lp.outputs['Is Camera Ray'], m.inputs[1]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = col + (1,); mx = N.new('ShaderNodeMixShader'); L.new(m.outputs[0], mx.inputs[0]); L.new(q, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])

# ==================== DRAUSSEN ====================
def blaue_stunde(st=1.):
    """Himmel nach Sonnenuntergang: tiefes Blau, über dem Hang ein letzter warmer Streifen, dünne Schleierwolken. Gibt den Wertknoten der Stärke zurück"""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; r.color_ramp.interpolation = 'EASE'; e[0].position, e[1].position = 0., 1.; e[0].color = (.115, .150, .270, 1); e[1].color = (.020, .038, .110, 1)
    for p, c in ((.30, (.135, .185, .345)), (.50, (.085, .135, .300)), (.72, (.040, .074, .195))): k = e.new(p); k.color = c + (1,)
    L.new(sp.outputs[2], r.inputs[0]); fw = _bereich(nt, sp.outputs[1], .55, .93)
    a = N.new('ShaderNodeValToRGB'); q = a.color_ramp.elements; a.color_ramp.interpolation = 'EASE'; q[0].position, q[1].position = .20, .74; q[0].color = (1.60, .58, .20, 1); q[1].color = (.080, .130, .295, 1)
    for p, c in ((.40, (1.50, .56, .215)), (.47, (1.12, .47, .255)), (.55, (.56, .345, .350)), (.63, (.225, .235, .375))): k = q.new(p); k.color = c + (1,)
    L.new(sp.outputs[2], a.inputs[0]); fz = _bereich(nt, sp.outputs[2], .70, .42); f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; L.new(fw, f.inputs[0]); L.new(fz, f.inputs[1]); col = _misch(nt, f.outputs[0], r.outputs[0], a.outputs[0])
    ge = N.new('ShaderNodeMath'); ge.operation = 'MULTIPLY'; L.new(_bereich(nt, sp.outputs[1], .15, -.75), ge.inputs[0]); L.new(_bereich(nt, sp.outputs[2], .75, .10), ge.inputs[1]); col = _misch(nt, ge.outputs[0], col, (.62, .50, .66, 1))
    mz = N.new('ShaderNodeMath'); mz.operation = 'MAXIMUM'; mz.inputs[1].default_value = .08; L.new(sp.outputs[2], mz.inputs[0]); c = N.new('ShaderNodeCombineXYZ')
    for i in (0, 1): d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; L.new(sp.outputs[i], d.inputs[0]); L.new(mz.outputs[0], d.inputs[1]); L.new(d.outputs[0], c.inputs[i])
    mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, -.16); mp.inputs['Scale'].default_value = (.16, 1.05, 1); mp.inputs['Location'].default_value = (.35, .2, 0); L.new(c.outputs[0], mp.inputs[0]); wo = _rau(nt, mp.outputs[0], 1.5, 8, .50, .80, 0., .62, .5); wf = _misch(nt, f.outputs[0], (.150, .170, .290, 1), (1.05, .46, .34, 1)); col = _misch(nt, wo, col, wf)
    L.new(col, bg.inputs[0]); bg.inputs[1].default_value = st; return bg.inputs[1]
RZ, TERR = 2.3, (17.0, 25.5)               # Abstand der Rebzeilen, Lage der beiden Terrassenmauern
def hang(x, y):
    """Höhe des Weinbergs hinter dem Haus: flacher Garten, dann Steillage bis zum Grat"""
    y = np.maximum(np.asarray(y, float), .6); x = np.asarray(x, float); S = lambda v, a, b: np.where(v < a, 0, np.where(v < b, (b - a) * (np.clip((v - a) / (b - a), 0, 1) ** 3 - np.clip((v - a) / (b - a), 0, 1) ** 4 / 2), (b - a) / 2 + (v - b)))
    z = 2.75 + .08 * y + .84 * S(y, 8.5, 14.) - .90 * S(y, 33., 41.) + .010 * x * x * np.clip((y - 6) / 26, 0, 1) + .30 * np.sin(x * .23 + 1.) * np.sin(y * .22) * np.clip((y - 10) / 8, 0, 1)
    for ty in TERR: z = z + 1.15 * np.clip((y - ty) / .12, 0, 1)
    return z
def erdhang_mat():
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); p = _z(nt); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = TAU / RZ; m.inputs[2].default_value = 0.; L.new(p[0], m.inputs[0]); c = nt.nodes.new('ShaderNodeMath'); c.operation = 'COSINE'; L.new(m.outputs[0], c.inputs[0]); g = _bereich(nt, c.outputs[0], .35, -.45)
        sch = _misch(nt, _rau(nt, o, 7, 5, .35, .65), '#a3a6a8', '#7d8084'); gr = _misch(nt, _rau(nt, o, 3.1, 5, .35, .65), '#4a5a2c', '#5e6234'); L.new(_misch(nt, g, sch, gr), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; L.new(_bump(nt, _rau(nt, o, 9, 5, .2, .8), .8, .08), b.inputs['Normal'])
    return G_('g_hang', f)
def rebe_netz(seed=1, n=150):
    """ein Stück Rebzeile (1,3 m lang in y): Pfahl, Stamm, Drahtrahmen und herbstliches Laub"""
    R_ = np.random.default_rng(seed); V, F, I = [], [], []
    def st(p, q, r, k=4):
        b = len(V); a = np.arange(k) / k * TAU; d = np.array(q, float) - p; d /= np.linalg.norm(d); u = np.cross(d, (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
        for c in (p, q): V.extend((np.array(c, float) + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) * r).tolist())
        F.extend([(b + i, b + (i + 1) % k, b + k + (i + 1) % k, b + k + i) for i in range(k)]); I.extend([1] * k)
    st((0, -.6, -.1), (0, -.6, 1.95), .030); st((.02, .05, -.1), (.0, 0, .85), .028); st((0, 0, .85), (0, .55, 1.05), .014); st((0, 0, .85), (0, -.5, 1.08), .014)
    for i in range(n):
        z = .62 + 1.28 * R_.random() ** .85; br = .24 * math.sin(math.pi * min(1, (z - .45) / 1.6)) + .05; p = np.array((R_.normal(0, br * .7), R_.uniform(-.68, .68), z)); q = R_.normal(size=3); q[0] *= 1.6; q /= np.linalg.norm(q); u = np.cross(q, R_.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(q, u); s_ = .062 + .055 * R_.random(); b = len(V); V.extend([(p + s_ * u).tolist(), (p + s_ * .8 * v).tolist(), (p - s_ * u).tolist(), (p - s_ * .8 * v).tolist()]); F.append((b, b + 1, b + 2, b + 3)); I.append(0)
    me = bpy.data.meshes.new(f'rebe{seed}'); me.from_pydata(V, [], F); me.materials.append(bpy.data.materials.get('g_reblaub') or laubmat('g_reblaub', '#5a6b25', '#b9983a', .35)); me.materials.append(mat('g_pfahl', '#7a746c', .8) if not bpy.data.materials.get('g_pfahl') else bpy.data.materials['g_pfahl']); me.polygons.foreach_set('material_index', I); me.update(); return me
def bruch_mats(): return [G_(f'g_bruch{i}', (lambda c: lambda nt, b: (b.inputs['Roughness'].__setattr__('default_value', .72), nt.links.new(_mal(nt, _misch(nt, _rau(nt, _map(nt, (1, 1, 1)), 5, 5, .3, .7), c, '#33373c'), _rau(nt, _map(nt, (1, 1, 5)), 9, 4, .3, .7, .8, 1.15)), b.inputs['Base Color']), nt.links.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 6)), 7, 6, .2, .8), .6, .012), b.inputs['Normal'])))(c)) for i, c in enumerate(('#5b6067', '#6a6a68', '#75695c', '#4b525c'))]
def mauer_netz(L_=4.0, H=1.1, seed=1, fein=True):
    """Trockenmauer aus flachen Schieferstücken; Vorderseite y = 0, zeigt nach −Y"""
    R_ = np.random.default_rng(seed); b = Bau(f'mauer{seed}'); M_ = bruch_mats(); b.box((L_, .20, H - .02), (0, .17, H / 2), M('g_fuge', '#1c1d1f', .95)); z = 0.
    while z < H - .02:
        h = min(R_.uniform(.055, .12) if fein else R_.uniform(.12, .22), H - z); h = H - z if H - z - h < .04 else h; x = -L_ / 2
        while x < L_ / 2 - .01:
            w = R_.uniform(.14, .50) if fein else R_.uniform(.35, .9); w = L_ / 2 - x if L_ / 2 - x - w < .10 else w; d = R_.uniform(-.022, .020); b.box((w - .008, .16, h - .008), (x + w / 2, .08 + d, z + h / 2), M_[int(R_.integers(0, 4))], .008 if fein else 0, (0, R_.normal(0, .006), R_.normal(0, .02))); x += w
        z += h
    if fein:
        x = -L_ / 2
        while x < L_ / 2 - .01: w = min(R_.uniform(.45, .8), L_ / 2 - x); w = L_ / 2 - x if L_ / 2 - x - w < .2 else w; b.box((w - .008, .34, .06), (x + w / 2, .13, H + .03), M_[int(R_.integers(0, 4))], .012); x += w
    return b.netz()
def hecke_netz(L_=2.0, B=1.0, H=1.25, n=5600, seed=3):
    """geschnittene Hecke, Unterkante z = 0; viele kleine Blätter auf dunklem Kern"""
    R_ = np.random.default_rng(seed); V, F = [], []; fl = [(L_ * H, 0), (L_ * H, 1), (L_ * B * 1.3, 2)]; ges = sum(a for a, _ in fl); I = []
    for a, k in fl:
        for i in range(int(n * a / ges)):
            y = R_.uniform(-L_ / 2, L_ / 2); u = R_.random(); t = abs(R_.normal(0, .035)) - .015
            if k < 2: q = -1 if k else 1; p = np.array((q * (B / 2 - t), y, u * H)); nn = np.array((q, 0, .3))
            else: p = np.array((R_.uniform(-B / 2, B / 2), y, H - t)); nn = np.array((0, 0, 1.))
            nn = nn + R_.normal(size=3) * .75; nn /= np.linalg.norm(nn); a_ = np.cross(nn, R_.normal(size=3)); a_ /= np.linalg.norm(a_); c = np.cross(nn, a_); s_ = R_.uniform(.022, .040); b = len(V); V.extend([(p + s_ * a_).tolist(), (p + s_ * .55 * c).tolist(), (p - s_ * a_).tolist(), (p - s_ * .55 * c).tolist()]); F.append((b, b + 1, b + 2, b + 3)); I.append(0)
    b = len(V); x, y, z = B / 2 - .05, L_ / 2, H - .05; V += [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]; F += [tuple(q + b for q in f) for f in _BF]; I += [1] * 6
    me = bpy.data.meshes.new('hecke'); me.from_pydata(V, [], F); me.materials.append(bpy.data.materials.get('g_heckenlaub') or laubmat('g_heckenlaub', '#2f4a20', '#4f6e2c', .25)); me.materials.append(M('g_heckenkern', '#0f170b', .95)); me.polygons.foreach_set('material_index', I); me.update(); return me
def asphalt_mat():
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _rau(nt, o, 46, 3, .38, .66); g = _rau(nt, o, .55, 4, .3, .7); c = _misch(nt, k, '#2f3033', '#66666a'); L.new(_mal(nt, c, _bereich(nt, g, 0, 1, .72, 1.12)), b.inputs['Base Color']); L.new(_bereich(nt, g, 0, 1, .42, .68), b.inputs['Roughness']); L.new(_bump(nt, k, .7, .010), b.inputs['Normal'])
    return G_('g_asphalt', f)
def matt_glas(m):
    """Glas mit halber Spiegelung: der helle Horizont blitzt beim Hochschwenken nicht in den Scheiben auf"""
    next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .22; return m
def umgebung():
    """Hof, Hecken, Straße, Stützmauern, Weinberg mit Rebzeilen"""
    R_ = np.random.default_rng(21); pf = pflaster_mat(); f = flaeche('hof', -4.9, 4.9, -14.6, .02, 0, pf); O = [f]; rasen = G_('g_rasen', lambda nt, b: (nt.links.new(_misch(nt, _rau(nt, _map(nt, (1, 1, 1)), 6, 5, .3, .7), '#3c5226', '#566a30'), b.inputs['Base Color']), b.inputs['Roughness'].__setattr__('default_value', .9), nt.links.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 70, 4, .3, .7), 1., .03), b.inputs['Normal'])))
    [flaeche('seitenweg', min(q * 4.3, q * 4.92), max(q * 4.3, q * 4.92), .015, 9.4, -.004, pf) for q in (-1, 1)]; [flaeche('rasen', min(q * 4.9, q * 60), max(q * 4.9, q * 60), -14.6, .8, -.02, rasen) for q in (-1, 1)]; flaeche('strasse', -60, 60, -24, -14.9, -.08, asphalt_mat()); flaeche('vorn', -60, 60, -80, -24, -.06, rasen); flaeche('unterbau', -60, 60, -15.3, -14.5, -.118, M('g_fugengrund', '#191a1c', .95))
    b = Bau('bord'); gr = mat('g_granit', '#7b7c7f', .82, noise=.12, nscale=8, bump=.3, bscale=60); x = -60.
    while x < 60: fl_ = abs(x + .5) < 3.6; b.box((.99, .22 if fl_ else .16, .20), (x + .5, -14.72 if fl_ else -14.75, -.094 if fl_ else -.03), gr, .008 if fl_ else .015); x += 1.   # vor der Einfahrt abgesenkt
    for q in (-1, 1):
        y = -14.6
        while y < -2.7: b.box((.10, .99, .24), (q * 3.40, y + .5, .0), gr, .012); y += 1.
        b.box((1.42, .10, .24), (q * 4.16, -2.58, 0.), gr, .012)
    guss = M('g_gusseisen', '#3a3b3d', .45, metal=.8, noise=.12, nscale=6)
    # Rinne aus zwei Reihen Granitpflaster, mittiger Straßenablauf, Mittelnaht im Asphalt
    ko = [M(f'g_kopfstein{i}', c, .72, bump=.4, bscale=45) for i, c in enumerate(('#6d6f72', '#7f7f7e', '#5b5e63', '#8a8781'))]
    for r_ in range(2):
        x = -7. + .085 * r_
        while x < 7.:
            w_ = .15 + .03 * R_.random()
            if abs(x + w_ / 2) > .30: b.box((w_ - .012, .128, .06), (x + w_ / 2, -14.912 - .138 * r_, -.092 + .004 * R_.random()), ko[R_.integers(4)], .012, (.02 * (R_.random() - .5), .02 * (R_.random() - .5), 0))
            x += w_
    b.box((.52, .36, .03), (0, -15.00, -.105), M('g_schwarz', '#050506', .9)); [b.box((.55, .035, .04), (0, -15.00 + q * .175, -.080), guss, .006) for q in (-1, 1)]; [b.box((.035, .36, .04), (q * .258, -15.00, -.080), guss, .006) for q in (-1, 1)]; [b.box((.020, .33, .034), (-.21 + i * .0467, -15.00, -.084), guss, .004) for i in range(10)]; b.box((.50, .020, .030), (0, -15.00, -.086), guss, .004)
    xs_ = np.linspace(-7, 7, 60); yn = -17.45 + .012 * np.sin(xs_ * 2.1) + .008 * np.sin(xs_ * 5.3 + 1); tn = M('g_teernaht', '#141517', .38, coat=.4); b.add([(x_, y_ + d_, -.0775) for x_, y_ in zip(xs_, yn) for d_ in (-.022, .022)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(59)], tn)
    b.box((5.24, .16, .02), (0, -.62, -.004), M('g_schwarz', '#050506', .9)); [b.box((5.24, .022, .03), (0, -.62 + q * .080, .0), guss, .003) for q in (-1, 1)]; [b.box((.016, .14, .022), (-2.60 + i * .04, -.62, .001), guss, .003) for i in range(131)]; b.fertig()
    hn = hecke_netz(); [kopie(hn, (q * 3.97, -13.6 + 2 * i, .0), math.pi * (i % 2), 1, 'hecke') for q in (-1, 1) for i in range(6)]
    mz = [mauer_netz(4.0, 1.42, i) for i in (1, 2)]; [kopie(mz[(i + j) % 2], (q * (4.5 + 2 + 4 * i), .50 + .05 * j, 1.40 * j), 0, 1, 'mauer') for q in (-1, 1) for i in range(3) for j in range(2)]
    # Weinberg
    ys = np.unique(np.concatenate([np.linspace(.6, 16.9, 34), [17., 17.13], np.linspace(17.5, 25.3, 14), [25.5, 25.63], np.linspace(26., 44, 34), np.linspace(46, 90, 12)])); xs = np.linspace(-60, 60, 121); X, Y = np.meshgrid(xs, ys); Zz = hang(X, Y); nx, ny = len(xs), len(ys); ix = np.arange(nx * ny).reshape(ny, nx); inn = (np.abs(X[:-1, :-1] + .5) < 4.6) & (Y[:-1, :-1] < 9.); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1)[~inn]; me = bpy.data.meshes.new('hang'); me.from_pydata(np.stack([X, Y, Zz], -1).reshape(-1, 3).tolist(), [], F.tolist()); eh = erdhang_mat(); me.materials.append(eh); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); O.append(link(bpy.data.objects.new('hang', me)))
    RB = [rebe_netz(i) for i in range(3)]; P = [[], [], []]
    for k in range(16):
        for q in (-1, 1):
            x = q * RZ * (k + .5); y = 11.0 if abs(x) < 7 else 4.
            while y < 40.5:
                if abs(x) < .56 * (y + 9.5) + 5 and not any(-.9 < y - ty < .9 for ty in TERR): P[int(R_.integers(0, 3))].append((x + R_.normal(0, .03), y, float(hang(x, y)) - .05, (math.pi if R_.random() < .5 else 0) - math.pi / 3 + R_.normal(0, .03), R_.uniform(.92, 1.12)))
                y += 1.02
    [streuen(f'reben{i}', RB[i], P[i]) for i in range(3)]; fm = [mauer_netz(6.0, 1.3, 10 + i, False) for i in (0, 1)]
    for j, ty in enumerate(TERR):
        for i in range(12): xa, xb = -36 + 6 * i, -30 + 6 * i; za, zb = float(hang(xa, ty - .2)), float(hang(xb, ty - .2)); o = kopie(fm[(i + j) % 2], ((xa + xb) / 2, ty - .12, (za + zb) / 2 - .12), 0, 1, 'terrasse'); o.rotation_euler = (0, -math.atan2(zb - za, 6.), 0); o.scale = (1.03, 1, 1.12)
    tj = baum_netz(31, H=4.3, B=1.75, blaetter=5200, bl=.085, form='nadel', laub=laubmat('g_thuja', '#243c1f', '#3d5a2a', .2)); [kopie(tj, (q * 5.75, -1.35, 0), q * .8, 1., 'thuja') for q in (-1, 1)]; bu = baum_netz(33, H=3.0, B=2.8, blaetter=2600, bl=.10, laub=laubmat('g_busch', '#3a4d22', '#8a7a30', .3)); [kopie(bu, (q * 7.3, 1.9, 2.7), q * 1.9, .8, 'busch') for q in (-1, 1)]
    lb = baum_netz(35, H=7.5, B=6., blaetter=2400, bl=.28, laub=bpy.data.materials['g_busch']); [kopie(lb, (x, 42, float(hang(x, 42)) - .4), x, s_, 'gratbaum') for x, s_ in ((-19, .62), (-15.2, .45), (-24, .8), (19, .62), (15.2, .45), (24, .8))]
    # Laub auf dem Hof
    V, F = [], []
    for i in range(230): x = R_.choice([-1, 1]) * (3.28 - abs(R_.normal(0, .55 if i % 4 else 1.5))); y = R_.uniform(-14, -.9); a, s_ = R_.random() * TAU, R_.uniform(.028, .05); u, v = np.array((math.cos(a), math.sin(a), R_.normal(0, .12))) * s_, np.array((-math.sin(a), math.cos(a), R_.normal(0, .12))) * s_ * .75; p = np.array((x, y, .016)); n = len(V); V += [(p + u).tolist(), (p + v).tolist(), (p - u).tolist(), (p - v).tolist()]; F.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new('laub'); me.from_pydata(V, [], F); me.materials.append(laubmat('g_falllaub', '#8a6a24', '#a8431f', .2)); me.update(); link(bpy.data.objects.new('laub', me))
    nebel_an([bpy.data.materials[n] for n in ('g_hang', 'g_reblaub', 'g_pfahl', 'g_busch')], 420., (.085, .115, .215)); return O

def pilzleuchten():
    """drei Paar Gartenleuchten am Rand der Einfahrt"""
    dk = M('g_metall_dunkel', '#25282b', .45, metal=.6); lm, lw = nurkamera('g_pilzglas', '#ffd49a', 5.); b = Bau('pilzleuchten'); g = Bau('pilzglas'); W = []
    for y in (-12.6, -8.6, -4.6):
        for q in (-1, 1): p = (q * 3.20, y, 0); b.dreh([(0, 0), (.07, 0), (.07, .012), (.022, .02), (.022, .40)], p, dk, 20); b.dreh([(.045, .525), (.165, .505), (.170, .512), (.12, .555), (.04, .578), (0, .582)], p, dk, 28); g.dreh([(.040, .40), (.050, .405), (.050, .515), (.040, .52)], p, lm, 20); l = bpy.data.lights.new('pilzlicht', 'POINT'); l.energy = 9.; l.color = (1., .66, .34); l.shadow_soft_size = .05; o = link(bpy.data.objects.new('pilzlicht', l)); o.location = (q * 3.20, y, .455); o.visible_camera = False; W.append(l)
    for o in (b.fertig(), g.fertig()): o.visible_shadow = o.name.startswith('pilzleuchten')
    return W, lw
def weinranken():
    """alter Hausstock: Stamm an beiden Hausecken, Ranken am Spalierdraht unter den Seitenfenstern, Herbstlaub"""
    R_ = np.random.default_rng(17); b = Bau('weinranken'); ho, dr = M('g_rebholz', '#4f3d2e', .85, bump=.6, bscale=30), M('g_zink', '#8d959b', .42, metal=1., noise=.12, nscale=5); la = [laubmat('g_ranke1', '#6d7a2a', '#a8842c', .35), laubmat('g_ranke2', '#b0702a', '#a23a22', .35), laubmat('g_ranke3', '#54702c', '#7d8a34', .35)]
    for q in (-1, 1):
        P = [(q * (4.12 + .05 * math.sin(z * 4.1)), -.055 - .015 * math.sin(z * 3), z) for z in np.linspace(0, 3.05, 16)]; b.zug(P, list(np.linspace(.030, .016, 16)), ho, 8); H_ = []
        for z0 in (3.10, 3.38): b.zyl((q * 4.30, -.045, z0), (q * 2.30, -.045, z0), .003, dr, 5); K = [(q * x, -.055 - .012 * math.sin(x * 9), z0 + .035 * math.sin(x * 5.3 + z0 * 7)) for x in np.linspace(4.10, 2.36, 14)]; b.zug([(q * 4.12, -.055, 3.0)] + K, list(np.linspace(.014, .005, 15)), ho, 6); H_ += K
        for i in range(620):
            if i < 480: p = np.array(H_[int(R_.integers(0, len(H_)))]) + (R_.normal(0, .075), -abs(R_.normal(0, .045)) - .005, R_.normal(-.02, .085))
            else: p = np.array(P[int(R_.integers(6, 16))]) + (R_.normal(0, .06), -abs(R_.normal(0, .035)) - .01, R_.normal(0, .09))
            n = np.array((0, -1., .45)) + R_.normal(size=3) * .55; n /= np.linalg.norm(n); u = np.cross(n, R_.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(n, u); s_ = R_.uniform(.040, .070); W = [p + s_ * (math.cos(a) * u + math.sin(a) * v) * r + n * d for a, r, d in ((0, 1., -.012), (.9, .62, 0), (1.5, .95, -.012), (2.4, .60, 0), (3.14, .55, .004), (3.9, .60, 0), (4.8, .95, -.012), (5.4, .62, 0))]; b.add(W, [tuple(range(8))], la[int(R_.integers(0, 3))])
    return b.fertig()
# ==================== HAUS ====================
DS = 32.                                  # Dachneigung in Grad
def geranien_netz(L_=1.16, seed=5):
    """Blumenkasten mit Geranien, Kasten hängt an z = 0 nach unten"""
    R_ = np.random.default_rng(seed); b = Bau('geranien'); ka = M('g_kasten', '#6b4a30', .7); b.prisma([(-.09, -.02), (.09, -.02), (.075, -.17), (-.075, -.17)], -L_ / 2, L_ / 2, ka, 'x'); gr, ro = bpy.data.materials.get('g_geranie') or laubmat('g_geranie', '#35562a', '#4e7a35', .25), M('g_bluete', '#b3202a', .6)
    for i in range(420):
        x, y, z = R_.uniform(-L_ / 2 + .02, L_ / 2 - .02), R_.normal(0, .070), abs(R_.normal(0, .075)) - .03; bl = R_.random() < .24; z += .085 if bl else 0; y -= .02 if bl else 0; n = R_.normal(size=3) + (0, -.8, .8); n /= np.linalg.norm(n); u = np.cross(n, R_.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(n, u); s_ = R_.uniform(.018, .030); p = np.array((x, y, z)); b.add([p + s_ * u, p + s_ * v, p - s_ * u, p - s_ * v], [(0, 1, 2, 3)], ro if bl else gr)
    return b.netz()
def haus():
    """Wohnhaus der 1960er Jahre, Giebel zur Straße: Doppelgarage unten, Balkon, erleuchtetes Wohnzimmer, Schiefergiebel"""
    pu = putz_mat(); w = M('g_weisslack', '#dedcd4', .38, coat=.3); sch = schiefer_mat(); sd = schiefer_mat('g_schieferdach', DS); zk = M('g_zink', '#8d959b', .42, metal=1., noise=.12, nscale=5); hz = M('g_holz_dunkel', '#4a3324', .6, bump=.25, bscale=18); dk = M('g_metall_dunkel', '#25282b', .45, metal=.6); B = 4.42; ZE = 5.45; b = Bau('haus'); bx = b.box
    # Garagengeschoss: Pfeiler links und rechts, Sturz (Öffnung 5,04 x 2,16 m)
    for q in (-1, 1): bx((B - 2.52, .24, 2.72), (q * (B + 2.52) / 2, .12, 1.36), pu, .01)
    bx((5.04, .24, .56), (0, .12, 2.44), pu, .01)
    # Obergeschoss mit Öffnungen: Balkonfenster (±1,55, 2,95 … 5,05), zwei kleine Fenster (Mitte ±3,08, 1,0 x 1,3 m)
    OF = [(-3.58, -2.58, 3.75, 5.05), (-1.55, 1.55, 2.92, 5.05), (2.58, 3.58, 3.75, 5.05)]; x = -B
    for a, c, z0, z1 in OF:
        bx((a - x, .30, ZE - 2.72), ((a + x) / 2, .15, (ZE + 2.72) / 2), pu, 0); bx((c - a, .30, ZE - z1), ((a + c) / 2, .15, (ZE + z1) / 2), pu, 0); bx((c - a, .30, z0 - 2.72), ((a + c) / 2, .15, (z0 + 2.72) / 2), pu, 0); x = c
    bx((B - x, .30, ZE - 2.72), ((B + x) / 2, .15, (ZE + 2.72) / 2), pu, 0); bx((.02, 9.2, 5.45), (-B, 4.75, 2.72), pu); bx((.02, 9.2, 5.45), (B, 4.75, 2.72), pu); [bx((B - 1.6, .1, 5.4), (q * (B + 1.6) / 2, 9.3, 2.7), pu) for q in (-1, 1)]; bx((3.2, .1, 2.6), (0, 9.3, 4.1), pu)
    # Natursteinsockel seitlich der Tore
    for q in (-1, 1): bx((B - 2.60, .05, .34), (q * (B + 2.60) / 2, -.02, .17), M('g_sockel', '#5a5d61', .75, bump=.5, bscale=22), .012)
    # Giebel mit Schiefer, Ortgang, Dachflächen, Dachuntersicht
    t = math.tan(math.radians(DS)); hg = B * t; b.prisma([(-B - .03, ZE), (B + .03, ZE), (0, ZE + hg + .02)], -.05, .28, sch); ue, vo = .48, .42; c_, s_ = math.cos(math.radians(DS)), math.sin(math.radians(DS)); L_ = (B + ue) / c_; bx((2 * B + .10, .07, .13), (0, -.055, ZE - .01), w, .01)
    for q in (-1, 1):
        X0 = b.X; mx, mz = q * (B + ue) / 2, ZE + hg - (B + ue) / 2 * t; b.X = Matrix.Translation((mx, 0, mz)) @ Matrix.Rotation(q * math.radians(DS), 4, 'Y')
        b.box((L_, 9.9, .10), (0, 4.95 - vo, .11), sd, 0); b.box((L_, 9.9, .03), (0, 4.95 - vo, .045), w, 0); b.box((L_ + .02, .035, .24), (0, -vo - .017, .045), hz, .006); b.box((L_ + .05, .10, .022), (0, -vo + .01, .176), zk, .004); b.X = X0
        # Rinne, Fallrohr
        rx, rz = q * (B + ue + .05), ZE + hg - (B + ue) * t + .02; b.zyl((rx, -vo, rz), (rx, 9.5, rz), .075, zk, 14); b.zug([(rx, -.22, rz - .05), (rx, -.22, rz - .22), (q * (B - .10), -.07, rz - .52), (q * (B - .10), -.07, .12)], .042, zk, 12); [b.zyl((q * (B - .10), -.07, z_), (q * (B - .10), -.07, z_ + .035), .052, zk, 12) for z_ in (.9, 2.4, 3.9)]
    b.zyl((0, -vo, ZE + hg + .17), (0, 9.5, ZE + hg + .17), .085, zk, 12); bx((.95, .60, 1.5), (0, 5.4, ZE + hg + .55), M('g_klinker', '#7c4a3c', .8, bump=.4, bscale=30), .02); bx((1.10, .74, .08), (0, 5.4, ZE + hg + 1.33), M('g_beton_hell', '#9a978f', .8), .015)
    # Antenne
    an_ = Vector((0, 5.0, ZE + hg)); b.zyl(an_, an_ + Vector((0, 0, 2.9)), .022, zk, 8); b.zyl(an_ + Vector((-.75, 0, 2.7)), an_ + Vector((.75, 0, 2.7)), .012, zk, 6); [b.zyl(an_ + Vector((x_, -.42 + abs(x_) * .16, 2.7)), an_ + Vector((x_, .42 - abs(x_) * .16, 2.7)), .007, zk, 5) for x_ in np.linspace(-.7, .7, 8)]
    # Dachfenster im Giebel
    bx((1.02, .10, 1.02), (0, -.07, 6.70), w, .012); bx((.84, .02, .84), (0, -.115, 6.70), matt_glas(M('g_glas_dunkel', '#1a2233', .08, coat=.25)), 0); bx((.05, .035, .84), (0, -.125, 6.70), w, .005); bx((.84, .035, .05), (0, -.125, 6.70), w, .005); bx((1.16, .16, .045), (0, -.10, 6.17), zk, .006)
    # Fensterrahmen
    def rahmen(a, c, z0, z1, teile, q=.055, y=.13):
        for x_ in (a + q / 2, c - q / 2): bx((q, .07, z1 - z0), (x_, y, (z0 + z1) / 2), w, .008)
        for z_ in (z0 + q / 2, z1 - q / 2): bx((c - a, .07, q), ((a + c) / 2, y, z_), w, .008)
        for x_ in teile: bx((q * 1.5, .08, z1 - z0), (x_, y - .004, (z0 + z1) / 2), w, .008)
    rahmen(*OF[1], (-.72, .72)); bx((3.1, .08, .05), (0, .126, 4.62), w, .006)
    for q in (0, 2): a, c, z0, z1 = OF[q]; rahmen(a, c, z0, z1, ((a + c) / 2,)); bx((c - a + .16, .24, .05), ((a + c) / 2, -.02, z0 - .025), M('g_beton_hell', '#9a978f', .8), .010)
    for q in (0, 2):       # Klappläden
        a, c, z0, z1 = OF[q]
        for x_ in (a - .26, c + .26):
            bx((.46, .045, z1 - z0 + .04), (x_, -.024, (z0 + z1) / 2), hz, .008); [bx((.36, .02, .035), (x_, -.052, z0 + .10 + .065 * i), M('g_holz_hell', '#5e4330', .6), .004, (.5, 0, 0)) for i in range(18)]
    # Balkon mit Stabgeländer und Blumenkästen
    be = M('g_beton_hell', '#9a978f', .8); bb = 2.16; by = -1.22; bx((2 * bb, -by, .17), (0, by / 2, 2.81), be, .012); bx((2 * bb + .03, .03, .20), (0, by - .012, 2.80), w, .006); [bx((2 * bb - .05, .126, .012), (0, -.075 - .132 * i, 2.718), M('g_untersicht', '#574230', .55, noise=.14, nscale=2.2, bump=.18, bscale=12, coat=.15), .003) for i in range(9)]
    for x_ in np.linspace(-bb + .04, bb - .04, 5): bx((.045, .045, .98), (x_, by + .05, 3.38), dk, .005)
    n = 40; [b.zyl((x_, by + .05, 2.99), (x_, by + .05, 3.80), .008, dk, 6, kappe=False) for x_ in np.linspace(-bb + .1, bb - .1, n)]; bx((2 * bb, .035, .035), (0, by + .05, 2.99), dk, .004); bx((2 * bb + .04, .085, .045), (0, by + .05, 3.88), hz, .012)
    for q in (-1, 1): bx((.035, -by, .035), (q * (bb - .02), by / 2, 2.99), dk, .004); bx((.085, -by, .045), (q * (bb - .02), by / 2, 3.88), hz, .012); [b.zyl((q * (bb - .02), y_, 2.99), (q * (bb - .02), y_, 3.80), .008, dk, 6, kappe=False) for y_ in np.linspace(by + .15, -.08, 9)]
    # Torzarge, Hausleuchten, Briefkasten
    for q in (-1, 1): bx((.052, .10, 2.16), (q * 2.492, .07, 1.08), w, .006)
    bx((5.04, .10, .013), (0, .07, 2.1535), w, .003); LA = []
    for q in (-1, 1):
        x_ = q * 3.04; bx((.13, .03, .24), (x_, -.015, 2.02), dk, .01); bx((.05, .10, .03), (x_, -.07, 2.12), dk, .006); b.dreh([(0, .055), (.085, .035), (.09, .0), (.02, .0)], (x_, -.13, 2.10), dk, 24); b.dreh([(.0, -.005), (.066, 0), (.066, .012), (0, .012)], (x_, -.13, 1.885), dk, 24); LA.append(Vector((x_, -.13, 1.995)))
    bx((.38, .13, .29), (-3.72, -.065, 1.20), M('g_briefkasten', '#23453a', .42, coat=.4), .02, None); bx((.30, .015, .035), (-3.72, -.135, 1.275), M('g_schwarz', '#050506', .9), .003); bx((.12, .012, .05), (-3.72, -.134, 1.16), w, .003)
    b.zug([(-3.86, -.10, 1.315), (-3.60, -.10, 1.325)], .035, M('g_zeitung', '#d5d2c6', .9), 10)
    # Kübel mit Buchs links, Tonne rechts
    zt = M('g_ton', '#94593c', .8, bump=.2, bscale=20); b.dreh([(0, 0), (.16, 0), (.23, .30), (.25, .30), (.25, .36), (.215, .36), (.20, .30), (0, .30)], (-3.72, -.42, .0), zt, 36); R_ = np.random.default_rng(8); la = bpy.data.materials.get('g_heckenlaub') or laubmat('g_heckenlaub', '#2f4a20', '#4f6e2c', .25); b.zyl((-3.72, -.42, .3), (-3.72, -.42, .5), .02, hz, 8)
    for i in range(1500): d = R_.normal(size=3); d /= np.linalg.norm(d); p = np.array((-3.72, -.42, .66)) + d * .285 * (1 - abs(R_.normal(0, .05))); n_ = d + R_.normal(size=3) * .6; n_ /= np.linalg.norm(n_); u = np.cross(n_, R_.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(n_, u); s2 = R_.uniform(.013, .021); b.add([p + s2 * u, p + s2 * .6 * v, p - s2 * u, p - s2 * .6 * v], [(0, 1, 2, 3)], la)
    b.dreh([(.0, -.2), (.2, -.12), (.25, 0), (.2, .16), (0, .24)], (-3.72, -.42, .66), M('g_heckenkern', '#0f170b', .95), 20)
    ti = M('g_tonne', '#8b9298', .40, metal=1., noise=.16, nscale=7, bump=.08, bscale=12); pr = [(0, .02), (.205, .02), (.215, .0), (.222, .03)]
    for i in range(9): z_ = .07 + i * .062; pr += [(.226 + .0018 * i, z_), (.236 + .0018 * i, z_ + .015), (.236 + .0018 * i, z_ + .035), (.228 + .0018 * i, z_ + .05)]
    b.dreh(pr + [(.247, .66), (.262, .665), (.262, .69), (.247, .69)], (3.72, -.42, 0), ti, 40); b.dreh([(.268, .672), (.272, .70), (.255, .725), (.12, .765), (0, .775)], (3.72, -.42, 0), ti, 40); b.zug([(3.62, -.42, .765), (3.62, -.42, .815), (3.72, -.42, .835), (3.82, -.42, .815), (3.82, -.42, .765)], .011, ti, 8); [b.zug([(3.72 + q * .255, -.42 - .06, .52), (3.72 + q * .315, -.42 - .06, .52), (3.72 + q * .315, -.42 + .06, .52), (3.72 + q * .255, -.42 + .06, .52)], .010, ti, 8) for q in (-1, 1)]
    o = b.fertig()
    # Fensterflächen mit Einblick, Hausnummer, Blumenkästen
    fe = uvmat('g_fenster', 'fenster_c', .10, .10, 1.45); fe.cycles.emission_sampling = 'NONE'; next(n for n in fe.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .10;   # kaum Himmelsspiegelung, sonst wandert eine helle Kante über die Vorhänge
    f2 = matt_glas(uvmat('g_fenster2', 'fenster2_c', .08, .25)); a, c, z0, z1 = OF[1]; uvflaeche('einblick', [(a, .17, z0), (c, .17, z0), (c, .17, z1), (a, .17, z1)], fe)
    for q in (0, 2): a, c, z0, z1 = OF[q]; uvflaeche('einblick2', [(a, .17, z0), (c, .17, z0), (c, .17, z1), (a, .17, z1)], f2)
    uvflaeche('hausnr', [(-3.83, -.012, 1.60), (-3.61, -.012, 1.60), (-3.61, -.012, 1.82), (-3.83, -.012, 1.82)], uvmat('g_hausnr', 'hausnr_c', .25, .8)); ge = geranien_netz(); [kopie(ge, (x_, by - .075, 3.80), 0, 1, 'geranien') for x_ in (-1.32, 0, 1.32)]
    # Lampenglas (nur für die Kamera hell), Schein und Licht
    lm, lw = nurkamera('g_lampe', '#ffd9a0', 7.); W = []; sm, sw = schein_mat('g_lampenschein', '#ffb868', .55, 2.6)
    for p in LA: g = Bau('glas'); g.dreh([(.058, -.10), (.064, -.095), (.064, .095), (.058, .10)], p, lm, 24); g.fertig(); l = bpy.data.lights.new('hauslicht', 'POINT'); l.energy = 26; l.color = (1., .66, .34); l.shadow_soft_size = .10; lo = link(bpy.data.objects.new('hauslicht', l)); lo.location = p + Vector((0, -.12, 0)); lo.visible_camera = False; W.append((l, karte('lampenschein', sm), p + Vector((0, -.16, 0))))
    dl = Bau('balkonleuchte'); dl.dreh([(.0, .0), (.15, .0), (.155, -.02), (.15, -.035)], (0, -.603, 2.712), M('g_metall_dunkel', '#25282b', .45, metal=.6), 36); dl.dreh([(.142, -.03), (.138, -.075), (.11, -.105), (.05, -.122), (.0, -.125)], (0, -.603, 2.712), lm, 36); dl.fertig(); l = bpy.data.lights.new('balkonlicht', 'AREA'); l.shape = 'DISK'; l.size = .34; l.energy = 42; l.color = (1., .75, .47); lo = link(bpy.data.objects.new('balkonlicht', l)); lo.location = (0, -.603, 2.566); lo.visible_camera = False
    fl = flaechenlicht('fensterlicht', (0, -.02, 4.0), (0, -3, 3.4), 2.9, 1.9, 26, (1., .68, .36)); return W, lw, sw, fl
def tor(leiste=False):
    """Schwingtor, 2,44 x 2,10 m: Ursprung an der Oberkante (Laufrolle), Blech mit senkrechten Sicken, innen Rahmen und Streben"""
    bl = G_('g_torblech', lambda nt, b: (nt.links.new(_misch(nt, _bereich(nt, _z(nt)[2], .35, .0, 0, .35), _misch(nt, _rau(nt, _map(nt, (1.2, 1.2, .3)), 1.6, 4, .35, .75), '#c9c4b2', '#b7b19d'), '#77705f'), b.inputs['Base Color']), b.inputs['Roughness'].__setattr__('default_value', .42), b.inputs['Coat Weight'].__setattr__('default_value', .25))); st = M('g_torrahmen', '#a9a698', .5, metal=.2); dk = M('g_metall_dunkel', '#25282b', .45, metal=.6); al = M('g_alu', '#c3c8cc', .3, metal=1.); W_, H_ = 2.44, 2.10; b = Bau('tor')
    P = []; n = 21; p_ = (W_ - .14) / n
    for i in range(n): x = -W_ / 2 + .07 + i * p_; P += [(x, -.018), (x + p_ * .30, -.018), (x + p_ * .38, -.036), (x + p_ * .92, -.036), (x + p_, -.018)]
    V = [(x, y, z) for z in (-.06, -H_ + .06) for x, y in P]; k = len(P); b.add(V, [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)], bl)
    for z in (-.035, -H_ + .035): b.box((W_, .05, .07), (0, -.018, z), bl, .006)
    for q in (-1, 1): b.box((.075, .05, H_), (q * (W_ / 2 - .036), -.018, -H_ / 2), bl, .006)
    if leiste: b.box((.128, .006, H_ - .05), (W_ / 2 + .012, -.047, -H_ / 2 - .025), M('g_dichtung', '#1b1d1f', .8), 0); b.box((.10, .020, H_ - .05), (W_ / 2 + .012, -.058, -H_ / 2 - .025), M('g_weisslack', '#dedcd4', .38, coat=.3), .005)
    b.box((.13, .012, .20), (0, -.046, -1.16), al, .006); b.dreh([(0, 0), (.022, 0), (.022, .03), (.012, .045), (0, .045)], (0, -.050, -1.14), dk, 16, (0, -1, 0)); b.box((.13, .020, .030), (0, -.086, -1.14), dk, .009); b.zyl((0, -.05, -1.22), (0, -.055, -1.22), .012, dk, 14)
    for z in (-.10, -.75, -1.40, -H_ + .10): b.box((W_ - .10, .035, .045), (0, .022, z), st, .004)
    for x in (-W_ / 2 + .06, -.42, .42, W_ / 2 - .06): b.box((.045, .035, H_ - .1), (x, .030, -H_ / 2), st, .004)
    [b.box((.03, .02, .96), (q * .79, .045, -1.06), st, .003, (0, q * .92, 0)) for q in (-1, 1)]
    for q in (-1, 1): b.zyl((q * (W_ / 2 - .02), .01, -.02), (q * (W_ / 2 + .001), .01, -.02), .018, dk, 14); b.box((.018, .03, .9), (q * (W_ / 2 - .012), .058, -1.35), al, .004)
    return b.netz()

# ==================== GARAGE UND GEHEIMTÜR ====================
TS, TL_, TA_ = 1.35, .6905, (.12, 1.45)   # Schwingtor: Abstand Gelenk–Laufrolle, Armlänge, Drehpunkt des Arms (y, z)
def tor_lage(th):
    """Lage des Schwingtors beim Winkel th: y der Laufrolle, Winkel des Arms"""
    zm = 2.12 - TS * math.cos(th); ym = TA_[0] - math.sqrt(max(0, TL_ ** 2 - (zm - TA_[1]) ** 2)); return ym + TS * math.sin(th), math.atan2(ym - TA_[0], -(zm - TA_[1]))
def innenputz(): return putz_mat('g_innenputz', '#ded9cc', '#cbc5b6', '#aea797')
def oelsockel(): return M('g_oelsockel', '#8d9d93', .36, coat=.3, noise=.06, nscale=3)
def garage():
    w, oe = innenputz(), oelsockel(); st = M('g_zargenstahl', '#757d82', .42, metal=.85, noise=.04, nscale=9); be = M('g_beton_hell', '#9a978f', .8); al = M('g_alu', '#c3c8cc', .3, metal=1.); dk = M('g_metall_dunkel', '#25282b', .45, metal=.6); ws = M('g_weisslack', '#dedcd4', .38, coat=.3); b = Bau('garage'); bx = b.box; ym = (GT + .2) / 2
    flaeche('garagenboden', -GB, GB, .02, GT + .4, 0, boden_mat('g_estrich', '#b9b1a4', -.10, (.1, .3, 0)))
    for q in (-1, 1): bx((.1, GT + .3, GH), (q * (GB + .05), GT / 2 + .27, GH / 2), w); bx((.006, GT - .24, 1.15), (q * (GB - .003), (GT + .24) / 2, .575), oe); bx((.30, .10, GH), (q * (GB - .10), .19, GH / 2), w)
    bx((2 * GB + .2, GT + .5, .12), (0, GT / 2 + .27, GH + .06), be); bx((2 * GB, .10, GH - 2.16), (0, .19, (GH + 2.16) / 2), w)
    for q in (-1, 1): bx((GB - PW - .03, .40, GH), (q * (GB + PW + .03) / 2, GT + .20, GH / 2), w); bx((GB - PW - .05, .006, 1.15), (q * (GB + PW + .05) / 2, GT - .003, .575), oe); bx((.03, .40, PH + .03), (q * (PW + .015), GT + .20, (PH + .03) / 2), st)
    bx((2 * PW + .06, .40, GH - PH - .03), (0, GT + .20, (GH + PH + .03) / 2), w); bx((2 * PW, .40, .03), (0, GT + .20, PH + .015), st); bx((2 * PW + .06, .42, .012), (0, GT + .20, .0), st)
    for q in (-1, 1):      # Heizungsrohre verdecken die Fuge an den Bändern
        b.zyl((q * (PW + .036), GT - .026, .0), (q * (PW + .036), GT - .026, GH), .021, ws, 14); [b.zyl((q * (PW + .036), GT - .026, z_), (q * (PW + .036), GT - .026, z_ + .03), .028, al, 14) for z_ in (.35, 1.30, 2.25)]
    # Laufschienen der Tore, Leuchten
    for q in (-1, 1):
        for x_ in (.022, 2.478): bx((.034, 2.0, .034), (q * x_, 1.12, 2.165), al, .004); [bx((.02, .02, .27), (q * x_, y_, 2.31), al, .002) for y_ in (.9, 2.05)]
    lm, lw = nurkamera('g_neon_warm', '#fff0d8', 5.); g = Bau('garagenneon')
    for q in (-1, 1): bx((.13, 1.36, .05), (q * 1.30, 2.62, GH - .025), ws, .008); [bx((.05, .03, .07), (q * 1.30, 2.62 + r * .64, GH - .07), ws, .005) for r in (-1, 1)]; g.zyl((q * 1.30, 2.0, GH - .085), (q * 1.30, 3.24, GH - .085), .019, lm, 14)
    g.fertig(); LI = [flaechenlicht('garagenlicht', (q * 1.30, 2.62, GH - .14), (q * 1.1, 2.62, 0), .30, 1.6, 1., (1., .90, .74)) for q in (-1, 1)]
    # Wandschrank links hinten, Werkbank rechts hinten (beides außerhalb des Schwenkbereichs der Geheimtür)
    hz = M('g_regalholz', '#a98556', .6, noise=.12, nscale=5, bump=.1, bscale=30); pa = pappe_mat(); rt = M('g_rot', '#a3281e', .35, coat=.5); bl = M('g_blau', '#2d4f78', .4, coat=.3); gn = M('g_gruen', '#41603a', .45, coat=.2); ge = M('g_gelb', '#c89a28', .45, coat=.2)
    x0 = -GB + .20
    for y_ in (2.62, 4.42): [bx((.035, .035, 1.9), (x0 + d_, y_, .95), al, .003) for d_ in (-.18, .18)]
    for z_ in (.18, .72, 1.26, 1.84): bx((.40, 1.86, .022), (x0, 3.52, z_), hz, .004)
    R_ = np.random.default_rng(4)
    for z_ in (.191, .731, 1.271, 1.851):
        y_ = 2.72
        while y_ < 4.25:
            c = R_.random(); L_ = R_.uniform(.20, .42)
            if c < .55: h_ = R_.uniform(.18, .36); bx((R_.uniform(.26, .34), L_ - .03, h_), (x0 + .01, y_ + L_ / 2, z_ + h_ / 2), pa if R_.random() < .7 else (bl if R_.random() < .5 else gn), .006, (0, 0, R_.normal(0, .03)))
            else: r_ = min(.10, L_ / 2 - .01); L_ = 2 * r_ + .03; eimer(b, (x0 + .02, y_ + L_ / 2, z_), r_, R_.uniform(.16, .22), (ws, al)[int(R_.integers(0, 2))], (rt, bl, ge, gn)[int(R_.integers(0, 4))])
            y_ += L_
    x1 = GB - .27; bx((.52, 1.42, .05), (x1, 3.98, .88), hz, .008); [bx((.07, .07, .86), (x1 + dx, 3.98 + dy, .43), hz, .006) for dx in (-.20, .20) for dy in (-.64, .64)]; bx((.40, 1.30, .025), (x1, 3.98, .24), hz, .004); bx((.24, .46, .20), (x1 + .06, 4.30, 1.005), rt, .02); bx((.03, .30, .025), (x1 + .06, 4.30, 1.125), dk, .008); bx((.16, .10, .14), (x1 - .12, 3.52, .975), bl, .012); bx((.05, .18, .06), (x1 - .20, 3.52, 1.06), dk, .008); eimer(b, (x1 + .05, 3.72, .905), .075, .15, al, ge); eimer(b, (x1, 3.7, .253), .12, .25, ws, bl); eimer(b, (x1, 4.05, .253), .12, .25, ws, rt); bx((.30, .34, .26), (x1, 4.42, .383), pa, .006)
    # Leiter und Schlitten an der linken Wand, Schlauch rechts
    for z_ in (1.98, 2.22): bx((.03, 2.2, .055), (-GB + .05, 1.45, z_), hz, .006)
    for i in range(8): b.zyl((-GB + .05, .52 + i * .265, 1.98), (-GB + .05, .52 + i * .265, 2.22), .014, hz, 8)
    [b.ring(.155 + .017 * (i % 3), (GB - .07 - .03 * (i // 3), 1.62, 1.62), gn, .013, 36, 8) for i in range(9)]; b.fertig()
    kopie(fahrrad(), (-2.30, 1.38, 0), .07, 1, 'fahrrad'); kopie(maeher(), (2.12, 1.12, 0), -.10, 1, 'maeher'); rf = reifen_netz(); [kopie(rf, (2.38 + (.01, -.012, .008, -.006)[i], 2.46 + (0, .012, -.01, .005)[i], .195 * i), i * 1.7, 1, 'reifen') for i in range(4)]; return LI, lw
def eimer(b, p, r, h, m, md):
    """Farbeimer mit farbigem Deckel, Rand und Bügel"""
    x, y, z = p; b.dreh([(0, 0), (r * .90, 0), (r * .90, .004), (r * .97, h - .03), (r * 1.03, h - .028), (r * 1.03, h - .010)], p, m, 24); b.dreh([(r * 1.03, h - .010), (r * 1.03, h), (r * .92, h + .002), (r * .90, h - .004), (0, h - .004)], p, md, 24); b.dreh([(r * .955, h * .18), (r * .995, h * .18), (r * 1.005, h * .66), (r * .965, h * .66)], p, md, 24)
def fahrrad():
    """Tourenrad der 1970er, Vorderrad zeigt nach −Y"""
    b = Bau('fahrrad'); la, ch, gu, sa = M('g_radlack', '#205868', .22, coat=.9), M('g_chrom', '#d3d7da', .18, metal=1.), M('g_gummi', '#17181a', .75), M('g_sattel', '#5c3c26', .5); R0 = .335; yv, yh = -.53, .53; z = b.zyl
    for y in (yv, yh):
        b.ring(R0 - .018, (0, y, R0), gu, .018, 48, 10); b.ring(R0 - .042, (0, y, R0), ch, .009, 48, 8); z((-.05, y, R0), (.05, y, R0), .017, ch, 12)
        for i in range(20): a = TAU * i / 20; q = 1 if i % 2 else -1; z((q * .026, y + .017 * math.cos(a + 1.2 * q), R0 + .017 * math.sin(a + 1.2 * q)), (0, y + (R0 - .045) * math.cos(a), R0 + (R0 - .045) * math.sin(a)), .0016, ch, 4, kappe=False)
        P = [(0, y + (R0 + .016) * math.cos(a), R0 + (R0 + .016) * math.sin(a)) for a in (np.linspace(.05, 2.7, 22) if y > 0 else np.linspace(.75, 3.05, 20))]; b.zug(P, .020, la, 8)
    T, S_, K0, K1 = (0, .10, .285), (0, .235, .80), (0, -.345, .84), (0, -.385, .68); z(T, S_, .016, la, 12); z(S_, (0, .245, .90), .012, ch, 12); z((0, .215, .72), (0, -.352, .81), .014, la, 12); z(T, K1, .017, la, 12); z(K0, K1, .020, la, 12)
    for q in (-1, 1): z((q * .02, T[1] + .02, T[2]), (q * .045, yh, R0), .009, la, 8); z((q * .015, .222, .75), (q * .045, yh, R0), .008, la, 8); b.zug([(q * .02, -.392, .655), (q * .042, -.415, .60), (q * .045, -.475, .44), (q * .045, yv, R0)], .010, la, 8)
    z(K0, (0, -.335, .94), .012, ch, 12); b.zug([(-.30, -.10, .985), (-.285, -.17, .995), (-.22, -.27, 1.00), (-.08, -.335, .955), (0, -.34, .945), (.08, -.335, .955), (.22, -.27, 1.0), (.285, -.17, .995), (.30, -.10, .985)], .011, ch, 10); [z((q * .30, -.10, .985), (q * .306, .01, .975), .016, sa, 12) for q in (-1, 1)]
    b.prisma([(-.012, .13), (-.05, .17), (-.085, .30), (-.075, .38), (-.03, .405), (.03, .405), (.075, .38), (.085, .30), (.05, .17), (.012, .13)], .905, .965, sa, 'z'); z((-.07, .10, .285), (.07, .10, .285), .02, ch, 12); b.ring(.092, (.05, .10, .285), ch, .006, 32, 6); b.box((.012, .02, .17), (.075, .12, .21), ch, .004, (.2, 0, 0)); b.box((.012, .02, .17), (-.075, .08, .36), ch, .004, (.2, 0, 0)); b.box((.09, .07, .02), (.125, .14, .13), gu, .005); b.box((.09, .07, .02), (-.125, .065, .44), gu, .005)
    b.box((.016, .52, .075), (.052, .31, .325), la, .007, (.10, 0, 0)); [b.box((.012, .40, .008), (q * .055, yh, .735), ch, .002) for q in (-1, 0, 1)]; [z((q * .055, yh + .12, .735), (q * .045, yh, R0), .005, ch, 6) for q in (-1, 1)]
    b.dreh([(0, .075), (.026, .06), (.040, .0), (.042, -.012), (.0, -.006)], (0, -.415, .84), ch, 20, (0, 1, 0)); b.box((.035, .012, .05), (0, .885, .57), M('g_rot', '#a3281e', .35, coat=.5), .005); z((.03, .16, .28), (.19, .24, .005), .008, ch, 8)
    # Drahtkorb auf dem Gepäckträger
    for zz in (.755, .83, .905): b.zug([(-.15, yh - .19, zz), (.15, yh - .19, zz), (.15, yh + .19, zz), (-.15, yh + .19, zz)], .0035, ch, 6, True)
    for i in range(9): [z((q * .15, yh - .19 + .0475 * i, .75), (q * .15, yh - .19 + .0475 * i, .905), .0022, ch, 4) for q in (-1, 1)]
    for i in range(7): [z((-.15 + .05 * i, yh + q * .19, .75), (-.15 + .05 * i, yh + q * .19, .905), .0022, ch, 4) for q in (-1, 1)]
    return b.netz()
def maeher():
    """Benzin-Rasenmäher, Front zeigt nach −Y"""
    b = Bau('maeher'); ro, dk, gu, al = M('g_maeherrot', '#b03420', .30, coat=.7), M('g_metall_dunkel', '#25282b', .45, metal=.6), M('g_gummi', '#17181a', .75), M('g_alu', '#c3c8cc', .3, metal=1.); P = [(-.26, -.24), (-.18, -.33), (.18, -.33), (.26, -.24), (.26, .26), (.19, .33), (-.19, .33), (-.26, .26)]; b.prisma(P, .09, .20, ro, 'z'); b.prisma([(x * .86, y * .86) for x, y in P], .20, .235, ro, 'z')
    b.dreh([(0, .235), (.15, .235), (.15, .27), (.115, .29), (.115, .40), (.125, .41), (.12, .44), (.05, .455), (0, .455)], (0, -.02, 0), dk, 32); b.box((.09, .17, .13), (.0, -.19, .32), al, .008); [b.box((.10, .175, .006), (0, -.19, .275 + i * .02), al, .002) for i in range(6)]; b.zyl((0, -.28, .32), (0, -.31, .32), .012, gu, 10); b.box((.13, .10, .075), (-.10, .13, .31), ro, .02); b.zyl((-.10, .13, .345), (-.10, .13, .37), .022, dk, 14); b.box((.09, .06, .08), (.16, .02, .30), al, .01)
    for q in (-1, 1):
        for y, r in ((-.25, .09), (.25, .10)): b.dreh([(0, -.02), (r * .62, -.022), (r * .66, -.024), (r, -.018), (r, .018), (r * .66, .024), (r * .62, .022), (0, .02)], (q * .305, y, r), gu, 28, (1, 0, 0)); b.dreh([(0, -.026), (r * .60, -.026), (r * .60, .026), (0, .026)], (q * .305, y, r), al, 20, (1, 0, 0))
        b.zug([(q * .21, .27, .19), (q * .21, .40, .34), (q * .21, .78, .78), (q * .205, .86, .88)], .0125, al, 10)
    b.zug([(-.205, .86, .88), (-.20, .90, .92), (-.17, .915, .935), (.17, .915, .935), (.20, .90, .92), (.205, .86, .88)], .0125, al, 10); b.zyl((-.13, .915, .935), (.13, .915, .935), .018, gu, 12); b.box((.36, .30, .27), (0, .50, .30), M('g_fangkorb', '#3a4038', .9, bump=.4, bscale=200), .04, (-.35, 0, 0)); return b.netz()
def reifen_netz():
    b = Bau('reifen'); gu, al = M('g_reifengummi', '#1a1b1d', .8, bump=.15, bscale=40), M('g_felge', '#a5abaf', .35, metal=1.); b.dreh([(.185, .02), (.20, .006), (.255, .0), (.295, .012), (.306, .035), (.306, .155), (.295, .178), (.255, .19), (.20, .184), (.185, .17)], (0, 0, 0), gu, 56)
    for i in range(44): [b.box((.014, .030, .036), (.306 * math.cos(a), .306 * math.sin(a), z), gu, .003, (.0, 0, a)) for z, a in ((.052, TAU * i / 44), (.095, TAU * (i + .5) / 44), (.138, TAU * i / 44))]
    b.dreh([(.187, .165), (.176, .160), (.172, .11), (.12, .10), (.055, .125), (.045, .135), (0, .135)], (0, 0, 0), al, 40); [b.zyl((.072 * math.cos(a), .072 * math.sin(a), .115), (.072 * math.cos(a), .072 * math.sin(a), .128), .009, gu, 6) for a in np.arange(4) * TAU / 4]; return b.netz()

# ---------- Panzertürflügel ----------
BZ = ((.32, .78, 1.24, 1.70, 2.08), (.55, 1.01, 1.47, 1.90))      # Höhen der Riegelbolzen rechts und links (gegeneinander versetzt)
def panzerstahl(): return M('g_panzerstahl', '#7b8984', .40, metal=.45, noise=.035, nscale=6, coat=.25)
def fluegel(q):
    """Türflügel, Ursprung am Band (vordere Außenecke, Boden); w = Abstand vom Band zur Türmitte. Vorn Wand mit Regal und Werkzeug, hinten Riegelwerk"""
    w_, oe, ps = innenputz(), oelsockel(), panzerstahl(); ks = M('g_kantenstahl', '#b2b8ba', .30, metal=1., noise=.045, nscale=14); dk = M('g_metall_dunkel', '#25282b', .45, metal=.6); al = M('g_alu', '#c3c8cc', .3, metal=1.); hz = M('g_regalholz', '#a98556', .6, noise=.12, nscale=5, bump=.1, bscale=30); ge = M('g_gelb', '#c89a28', .45, coat=.2); rt, bl, gn = M('g_rot', '#a3281e', .35, coat=.5), M('g_blau', '#2d4f78', .4, coat=.3), M('g_gruen', '#41603a', .45, coat=.2); ws = M('g_weisslack', '#dedcd4', .38, coat=.3); pa = pappe_mat()
    b = Bau('fluegel'); X = lambda w: -q * w; bx = lambda w0, w1, y0, y1, z0, z1, m, f=0.: b.box((abs(w1 - w0), y1 - y0, z1 - z0), (X((w0 + w1) / 2), (y0 + y1) / 2, (z0 + z1) / 2), m, f); H0, H1 = .015, PH - .008
    bx(.002, 1.3455, .0, .022, H0, H1, w_); bx(.002, 1.3455, -.006, .0, H0, 1.15, oe); bx(.004, 1.345, .022, .10, H0, H1, ps, .004); bx(.02, 1.31, .10, .26, H0 + .02, H1 - .03, ps, .006); bx(.04, 1.275, .26, .40, H0 + .04, H1 - .06, ps, .008)
    # blanke Stufen an der Mittelkante, Buchsen der Bolzen
    bx(1.300, 1.3115, .115, .245, .05, H1 - .05, ks, .003); bx(1.268, 1.2765, .275, .385, .07, H1 - .08, ks, .003)
    for z in BZ[q > 0]: b.dreh([(.0, 0), (.058, 0), (.058, .012), (.045, .016), (0, .016)], (X(1.276), .33, z), dk, 28, (-q, 0, 0))
    # Riegelwerk innen (y .40 … .52)
    bx(.10, 1.20, .40, .412, .12, 2.10, ks, .004)
    for w0, w1, z0, z1 in ((.10, .16, .12, 2.10), (1.14, 1.20, .12, 2.10), (.10, 1.20, .12, .18), (.10, 1.20, 2.04, 2.10)): bx(w0, w1, .41, .432, z0, z1, ps, .005)
    for z in BZ[q > 0]:
        b.zyl((X(.60), .455, z), (X(1.26), .455, z), .021, ks, 14); [bx(w - .035, w + .035, .405, .487, z - .045, z + .045, ps, .010) for w in (.80, 1.10)]
    bx(.565, .635, .43, .480, .22, 2.0, ks, .008); bx(.42, .86, .41, .47, .98, 1.38, ps, .018); b.zyl((X(.64), .47, 1.18), (X(.64), .56, 1.18), .034, ks, 20)
    b.ring(.20, (X(.64), .555, 1.18), ks, .016, 40, 10, (0, 1, 0)); [b.zyl((X(.64), .553, 1.18), (X(.64) + .20 * math.cos(a), .553, 1.18 + .20 * math.sin(a)), .010, ks, 8) for a in (TAU / 4, TAU / 4 + TAU / 3, TAU / 4 + 2 * TAU / 3)]; b.dreh([(0, .0), (.045, 0), (.045, .02), (.03, .032), (0, .034)], (X(.64), .55, 1.18), dk, 20, (0, 1, 0))
    for w in (.13, 1.17):
        for z in np.linspace(.15, 2.07, 12): b.dreh([(.013, 0), (.013, .006), (.007, .011), (0, .012)], (X(w), .432, z), ks, 8, (0, 1, 0))
    bx(.24, .44, .412, .418, 1.62, 1.76, ge, .002); bx(.26, .42, .418, .420, 1.655, 1.675, dk); bx(.26, .42, .418, .420, 1.705, 1.725, dk)
    # Regal vorn (Bretter hängen am Flügel und schwingen mit)
    R_ = np.random.default_rng(40 + q); FA = (rt, bl, ge, gn, ws)
    for w in (.115, 1.322): [bx(w - .014, w + .014, -.262, -.236, .02, 1.33, hz, .003), bx(w - .014, w + .014, -.030, -.007, .02, 1.33, hz, .003)]
    for z in (.10, .52, .94, 1.315): bx(.10, 1.336, -.270, -.007, z - .022, z, hz, .003)
    for j, z in enumerate((.10, .52, .94, 1.315)):
        w = .15
        while w < 1.27:
            c = R_.random(); r = (.105, .098, .070, .060)[j] * R_.uniform(.88, 1.05); L_ = 2 * r + .022
            if j == 2 and c < .35 and w < 1.05: L_ = .24; bx(w, w + .22, -.235, -.06, z, z + R_.uniform(.12, .17), rt if c < .15 else pa, .006)
            elif j == 0 and c < .30 and w < .97: L_ = .33; bx(w, w + .31, -.250, -.03, z, z + R_.uniform(.20, .28), pa, .006)
            elif j == 3 and c < .5: w += .10; continue
            elif w + L_ < 1.31: eimer(b, (X(w + r), -.137, z), r, r * R_.uniform(1.7, 2.1), (ws, ws, al)[int(R_.integers(0, 3))], FA[int(R_.integers(0, 5))])
            w += L_
    # Lochwand mit Werkzeug
    lo = M('g_lochwand', '#c7bda4', .7); bx(.12, 1.32, -.020, -.004, 1.42, 2.16, lo, .003); [bx(.12, 1.32, -.026, -.004, z, z + .016, hz, .002) for z in (1.41, 2.155)]
    yb = -.034; P = lambda w, z, pts, m, d=.007: b.prisma([(X(w + a), z + c) for a, c in pts], yb - d, yb + d, m)
    P(.20, 1.93, [(0, 0), (.40, .045), (.40, .115), (0, .15)], ks, .0015); P(.13, 1.92, [(0, .0), (.085, -.01), (.10, .02), (.10, .15), (.03, .165), (.0, .12)], hz, .010)
    for i in range(6): L_ = .15 + .028 * i; w = .70 + .062 * i; P(w, 2.09 - L_, [(-.006, 0), (.006, 0), (.006, L_), (-.006, L_)], ks, .003); [b.dreh([(.007 + .001 * i, -.004), (.014 + .0012 * i, -.004), (.014 + .0012 * i, .004), (.007 + .001 * i, .004), (.007 + .001 * i, -.004)], (X(w), yb, z), ks, 14, (0, 1, 0)) for z in (2.09 - L_, 2.09)]
    for i, m in enumerate((rt, ge, rt, bl, ge)): w = .17 + .055 * i; b.zyl((X(w), yb, 1.86), (X(w), yb, 1.775), .013, m, 10); b.zyl((X(w), yb, 1.775), (X(w), yb, 1.775 - .07 - .012 * i), .004, ks, 6)
    for i, w in enumerate((.52, .60)): P(w, 1.55, [(-.010, 0), (.010, 0), (.008, .25), (-.008, .25)], hz, .010); P(w, 1.80, [(-.055, -.014), (.045, -.014), (.045, .016), (-.02, .018), (-.055, .002)], dk, .013)
    for i, m in enumerate((rt, bl)): w = .72 + .12 * i; P(w, 1.56, [(-.030, 0), (-.018, 0), (.0, .13), (.018, 0), (.030, 0), (.012, .16), (.014, .21), (.0, .235), (-.014, .21), (-.012, .16)], m, .006)
    P(.93, 1.50, [(0, 0), (.055, 0), (.055, .60 - .22), (0, .60 - .22)], ge, .010); [b.ring(.075 + .012 * (i % 2), (X(1.13), yb - .010 * (i // 2), 1.66), M('g_orange', '#c8641e', .5), .0065, 32, 6, (0, 1, 0)) for i in range(5)]; P(1.255, 1.50, [(-.014, 0), (.014, 0), (.014, .10), (.008, .16), (-.008, .16), (-.014, .10)], hz, .008); P(1.255, 1.47, [(-.030, -.05), (.030, -.05), (.026, .03), (-.026, .03)], dk, .009)
    e = empty('fluegel'); e.location = (q * PW, GT, 0); parent(b.fertig(), e); BO = []
    for z in BZ[q > 0]: o = cyl('bolzen', .036, .20, (0, 0, 0), ks, verts=28, bevel=.006); o.rotation_euler = (0, math.pi / 2, 0); parent(o, e); o.location = (X(1.17), .33, z); BO.append(o)
    return e, BO

# ==================== GANG UND TRESOR ====================
def gang():
    be = beton_mat2('g_betongang', 1.35, (5., 2.55), (.1, 0, 0)); fl_ = boden_mat(); zk = M('g_luftrohr', '#aeb6ba', .34, metal=.9, noise=.07, nscale=4); st = M('g_zargenstahl', '#757d82', .42, metal=.85, noise=.04, nscale=9); dk = M('g_metall_dunkel', '#25282b', .45, metal=.6); L_ = GA1 - GA0; ym = (GA0 + GA1) / 2; b = Bau('gang')
    for q in (-1, 1): b.box((.2, L_, GAH), (q * (GAB + .1), ym, GAH / 2), be)
    b.box((2 * GAB + .4, L_, .2), (0, ym, GAH + .1), be); flaeche('gangboden', -GAB - .02, GAB + .02, GA0 - .4, GA1 + .3, .001, fl_)
    for q in (-1, 1): b.prisma([(q * (GAB + .005), GA0 + .46), (q * (GAB + .005), GA1), (q * (GAB - .095), GA1), (q * (GAB - .095), GA0 + .62), (q * (GAB - .070), GA0 + .52)][::q], .0, .10, M('g_sockelband', '#59655f', .5, coat=.2), 'z'); b.box((PW - GAB + .02, .02, GAH), (q * (GAB + .025), GA0 + .018, GAH / 2), be)
    # Lüftungsrohre mit Flanschen, am Ende ein Bogen in die Wand
    for q in (-1, 1):
        x, z, r = q * 1.05, 2.26, .175; W = [(q * (GAB + .1), GA0 + .42, z)] + [(x + q * .33 * (1 - math.cos(a)), GA0 + .75 - .33 * math.sin(a), z) for a in np.linspace(TAU / 4, .15, 9)] + [(x, y, z) for y in np.linspace(GA0 + .75, GA1 - .75, 5)] + [(x + q * .33 * (1 - math.cos(a)), GA1 - .75 + .33 * math.sin(a), z) for a in np.linspace(.15, TAU / 4, 9)] + [(q * (GAB + .1), GA1 - .42, z)]; b.zug(W, r, zk, 32, kappe=False)
        for y in np.arange(GA0 + .80, GA1 - .7, .92): b.ring(r + .006, (x, y, z), zk, .014, 32, 6, (0, 1, 0)); b.ring(r + .006, (x, y + .024, z), zk, .014, 32, 6, (0, 1, 0)); b.box((.03, .03, .16), (x, y + .5, GAH - .06), dk, .003); b.ring(r + .004, (x, y + .5, z), dk, .007, 28, 6, (0, 1, 0))
        [b.dreh([(r + .0, -.012), (r + .05, -.012), (r + .05, .004), (r, .004)], (q * (GAB - .0), y, z), dk, 32, (-q, 0, 0)) for y in (GA0 + .42, GA1 - .42)]
        # Kabelbahn mit Kabeln
        X_, Z_ = q * (GAB - .105), 1.94; b.box((.20, L_ - .44, .008), (X_, ym + .21, Z_), st); [b.box((.006, L_ - .44, .055), (X_ + d, ym + .21, Z_ + .024), st) for d in (-.10, .10)]; R_ = np.random.default_rng(5)
        for i, m in enumerate((dk, M('g_kabelrot', '#8d2a22', .5), dk, M('g_kabelgrau', '#777b7e', .5), dk, M('g_kabelblau', '#2c4a6c', .5), dk)): rr = R_.uniform(.009, .016); b.zug([(X_ + (-.078 + .026 * i) + .006 * math.sin(y * 3.1 + i), y, Z_ + .005 + rr + .003 * math.sin(y * 5 + 2 * i)) for y in np.linspace(GA0 + .44, GA1 - .02, 22)], rr, m, 7)
        for y in np.arange(GA0 + .60, GA1, .80): b.box((.215, .035, .03), (X_, y, Z_ - .02), dk, .004); b.box((.02, .035, .16), (q * (GAB - .01), y, Z_ - .06), dk, .004)
    lm, lw = nurkamera('g_schiffslampe', '#f2f6ff', 5.); g = Bau('schiffslampen')
    for q in (-1, 1):
        for y in GA0 + np.array([.75, 2.20, 3.65]):
            z = 1.62; b.dreh([(0, 0), (.095, 0), (.095, .03), (.082, .036), (.082, .03)], (q * GAB, y, z), dk, 28, (-q, 0, 0)); g.dreh([(.078, .028), (.074, .055), (.055, .078), (.028, .090), (0, .093)], (q * GAB, y, z), lm, 28, (-q, 0, 0))
            for a in (0, TAU / 8, TAU / 4, 3 * TAU / 8): b.zug([(q * (GAB - .03 - .072 * math.sin(k)), y + .086 * math.cos(k) * math.cos(a), z + .086 * math.cos(k) * math.sin(a)) for k in np.linspace(0, math.pi, 12)], .0035, dk, 6)
    g.fertig()
    # Zarge am Übergang zum Tresorraum
    for q in (-1, 1): b.box((.12, .16, GAH - .02), (q * (GAB - .05), GA1 - .06, GAH / 2), st, .012); [b.dreh([(.014, 0), (.014, .008), (0, .012)], (q * (GAB - .05), GA1 - .14, z), dk, 8, (0, -1, 0)) for z in np.linspace(.2, 2.35, 9)]
    b.box((2 * GAB, .16, .17), (0, GA1 - .06, GAH - .085), st, .012); b.fertig(); ms = M('g_schriftschwarz', '#08090a', .95); next(n for n in ms.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .05; tx = text3d('TRESORRAUM', .120, ms, .003, 0.); tx.location = (0, GA1 - .1425, GAH - .127); return flaechenlicht('ganglicht', (0, ym, GAH - .02), (0, ym, 0), 1.3, L_ - .3, 1., (.86, .94, 1.)), lw
def kartonwand(seed, sp=7, rh=10):
    """ein Feld gestapelter Kartons, Fronten bei x = 0 mit Blick nach −x, y 0 … 3,2, auf Palette; Bildausschnitt je Karton aus dem Atlas"""
    R_ = np.random.default_rng(seed); V, F, UV, MI = [], [], [], []; pw = (TM - .10) / sp; h = .336; fm, pm = uvmat('g_karton', 'karton_c', .8, 0, 0, .10), pappe_mat(); C, A, T = _FC, _FA, _FF; leer = {(int(R_.integers(0, sp)), rh - 1)} if seed % 2 else set()
    for r in range(rh):
        for c in range(sp):
            if (c, r) in leer: continue
            s_ = np.array((.36, pw - R_.uniform(.012, .024), h - .003)); d = np.array((.18 + R_.normal(0, .009), .05 + pw * (c + .5) + R_.normal(0, .003), .125 + h * (r + .5))); a = R_.normal(0, .012); H_ = s_ / 2; P = C * (H_ - .004 * (np.arange(3)[None] != A[:, None])); Q = np.array(((math.cos(a), -math.sin(a), 0), (math.sin(a), math.cos(a), 0), (0, 0, 1))); n = len(V); V += (P @ Q.T + d).tolist(); k = int(R_.integers(0, 30)); cc, rr = k % 6, k // 6
            for f in T:
                p = P[list(f)]; front = np.ptp(p[:, 0]) < 1e-6 and p[0, 0] < 0; F.append(tuple(i + n for i in f)); MI.append(0 if front else 1); u = .5 - p[:, 1] / s_[1]; v = p[:, 2] / s_[2] + .5; UV.append([((cc + .004 + .992 * a_) / 6, 1 - (rr + 1 - (.004 + .992 * b_)) / 5) for a_, b_ in zip(u, v)])
    o = meshob(f'kartons{seed}', V, F, UV, MI, [fm, pm]); me = o.data; bpy.data.objects.remove(o); return me
def palette_netz():
    b = Bau('palette'); hz = M('g_palette', '#8c7350', .8, noise=.12, nscale=5, bump=.2, bscale=20); [b.box((.40, 1.52, .022), (.20, .83 + 1.55 * i, .112), hz, .003) for i in range(2)]; [b.box((.40, .09, .078), (.20, y, .05), hz, .004) for y in (.12, .83, 1.54, 1.68, 2.39, 3.08)]; b.box((.02, 3.10, .02), (.012, 1.6, .012), hz); return b.netz()
def gitter_netz():
    """geschweißtes Gitter eines Felds in der Ebene x = 0, y 0 … 3,2"""
    b = Bau('gitter'); s = M('g_gitterstahl', '#c6ccca', .34, metal=.65, coat=.2); b.box((.09, .09, TH), (0, 0, TH / 2), s, .010); b.box((.16, .16, .014), (0, 0, .008), s, .003); Z = (.07, .92, 1.77, 2.62, TH - .06)
    for z in Z: b.box((.010, TM - .09, .055), (.011, TM / 2, z), s, .002)
    n = 18
    for i in range(n): y = .045 + (TM - .09) * (i + .5) / n; b.zyl((0, y, .02), (0, y, TH - .01), .0075, s, 8, kappe=False); [b.box((.016, .024, .012), (.002, y, z), s, .003) for z in Z]
    return b.netz()
def tresor():
    """langer Tresorraum mit Kartons hinter Gittern, Licht in Zonen; gibt [(Lampe, Leuchtwert), …] von vorn nach hinten zurück"""
    y0, y1 = GA1, GA1 + TN * TM; ym, L_ = (y0 + y1) / 2, y1 - y0; be = beton_mat2('g_betontresor', 1.05, (6.4, 3.55), (.07, 0, 0)); fl_ = boden_mat(); dk = M('g_metall_dunkel', '#25282b', .45, metal=.6); b = Bau('tresor')
    for q in (-1, 1): b.box((.2, L_, TH), (q * 2.60, ym, TH / 2), be); b.box((2.7 - GAB, .2, TH), (q * (2.7 + GAB) / 2, y0 + .02, TH / 2), be)
    b.box((2 * GAB, .2, TH - GAH), (0, y0 + .02, (TH + GAH) / 2), be); b.box((5.4, L_, .2), (0, ym, TH + .1), be); b.box((5.4, .2, TH), (0, y1 + .1, TH / 2), be); fu = M('g_fuge', '#1c1d1f', .95)
    for k in range(TN + 1): b.box((2 * TA, .014, .004), (0, y0 + k * TM, TH - .001), fu)
    for q in (-1, 1): b.box((.10, L_, .012), (q * (TA - .17), ym, .003), M('g_randstreifen', '#c9b13a', .5))
    # Boden mit rundem Loch für den Deckel
    flaeche('tresorboden', -2.6, 2.6, y0 - .1, YD - .8, 0, fl_); flaeche('tresorboden', -2.6, 2.6, YD + .8, y1, 0, fl_); [flaeche('tresorboden', min(q * .8, q * 2.6), max(q * .8, q * 2.6), YD - .8, YD + .8, 0, fl_) for q in (-1, 1)]; n = 96; a = np.arange(n) / n * TAU; ci = np.stack([.584 * np.cos(a), YD + .584 * np.sin(a), np.zeros(n)], 1); m_ = np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))); qu = np.stack([.8 * np.cos(a) / m_, YD + .8 * np.sin(a) / m_, np.zeros(n)], 1); lo = Bau('lochboden'); lo.add(np.concatenate([ci, qu]), [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], fl_); lo.fertig()
    # Felder
    KW = [kartonwand(i) for i in (1, 2, 3, 4)]; pn, gi = palette_netz(), gitter_netz(); R_ = np.random.default_rng(9); X_ = TA + .13; le = -1
    for k in range(TN):
        for q in (-1, 1):
            i = int(R_.integers(0, 4)); i = (i + 1) % 4 if i == le else i; le = i; yy = y0 + .12 + k * TM; rz, dy = (0, 0) if q > 0 else (math.pi, TM); kopie(KW[i], (q * X_, yy + dy, 0), rz, 1, 'kartons'); kopie(pn, (q * X_, yy + dy, 0), rz, 1, 'palette'); kopie(gi, (q * TA, yy + dy, 0), rz, 1, 'gitter')
    # Feldnummern an den Pfosten
    fm = uvmat('g_feldnr', 'feld_c', .4)
    for k in range(min(8, TN)):
        c, r = k % 4, k // 4; uv = ((c / 4, .5 - r / 2), ((c + 1) / 4, .5 - r / 2), ((c + 1) / 4, 1 - r / 2), (c / 4, 1 - r / 2)); yy = y0 + .12 + k * TM + .048
        for q in (-1, 1): x = q * (TA - .20); uvflaeche('feldnr', [(x - .13, yy, 2.52), (x + .13, yy, 2.52), (x + .13, yy, 2.78), (x - .13, yy, 2.78)], fm, uv); b.box((.268, .012, .268), (x, yy + .008, 2.65), dk, .002)
    # Leuchtröhren über den Gittern, je Zone zwei Felder
    W = []; ws = M('g_weisslack', '#dedcd4', .38, coat=.3); zo = [(0, 1), (1, 2), (2, 3), (3, 5), (5, 7), (7, 10), (10, TN)]
    for z, (k0, k1) in enumerate(zo):
        lm, lw = nurkamera(f'g_roehre{z}', '#dcebff', 6.); g = Bau('roehren')
        for k in range(k0, k1):
            for q in (-1, 1): x = q * (TA - .13); ya = y0 + .12 + (k + .5) * TM; b.box((.12, 2.75, .05), (x, ya, TH - .025), ws, .006); g.zyl((x, ya - 1.30, TH - .080), (x, ya + 1.30, TH - .080), .019, lm, 12); [b.box((.05, .03, .06), (x, ya + r * 1.32, TH - .075), ws, .004) for r in (-1, 1)]
        g.fertig(); ya, yb = y0 + .12 + k0 * TM, y0 + .12 + k1 * TM; W.append((flaechenlicht('tresorlicht', (0, (ya + yb) / 2, TH - .10), (0, (ya + yb) / 2, 0), 3.2, yb - ya - .2, 1., (.78, .91, 1.)), lw, yb - ya))
    b.fertig(); return W

# ==================== ROLLWAGEN, KARTON, SCHEINE, DECKEL ====================
KX, KY, KZ0, KZ1 = .54, .37, .335, .640    # Karton: Breite, Tiefe, Unterkante, Rand
def buendel_netz(seed, NX=.1675, NY=.0838, H=.0140):
    """Bündel aus 100 Scheinen mit Banderole: oben gewölbt, unter der Banderole eingeschnürt; Unterkante z = 0"""
    R_ = np.random.default_rng(seed); us = np.array([0, .03, .10, .20, .30, .38, .425, .50, .58, .625, .70, .80, .90, .97, 1.]); k = lambda u: H * (1 - .16 * np.exp(-((u - .50) / .11) ** 2) + .05 * np.sin(u * 5 + seed)); V, F, UV, MI = [], [], [], []; n = len(us)
    for v in (0., 1.):
        for u in us: V += [((u - .5) * NX, (v - .5) * NY, 0.), ((u - .5) * NX, (v - .5) * NY, float(k(u)))]
    ob = lambda i, v: 2 * (v * n + i) + 1; un = lambda i, v: 2 * (v * n + i)
    for i in range(n - 1):
        a, c = us[i], us[i + 1]; F.append((ob(i, 0), ob(i + 1, 0), ob(i + 1, 1), ob(i, 1))); UV.append([(a, 0), (c, 0), (c, 1), (a, 1)]); MI.append(0)
        for v, d in ((0, 1), (1, -1)): f = (un(i, v), un(i + 1, v), ob(i + 1, v), ob(i, v)); F.append(f[::d]); w = [(a, 0), (c, 0), (c, 1), (a, 1)]; UV.append(w[::d]); MI.append(1)
    for i, d in ((0, -1), (n - 1, 1)): f = (un(i, 0), un(i, 1), ob(i, 1), ob(i, 0)); F.append(f[::d]); w = [(0, 0), (1, 0), (1, 1), (0, 1)]; UV.append(w[::d]); MI.append(1)
    # Banderole
    b = len(V); ub = (.42, .50, .58); e = .0007
    for u in ub: x = (u - .5) * NX; z = float(k(u)) + e; V += [(x, -NY / 2 - e, 0), (x, -NY / 2 - e, z), (x, NY / 2 + e, z), (x, NY / 2 + e, 0)]
    for i in range(2):
        p, q = b + 4 * i, b + 4 * (i + 1); s0, s1 = i / 2, (i + 1) / 2
        for j, (v0, v1) in enumerate(((0, .02), (0, 1), (.98, 1))): F.append((p + j, q + j, q + j + 1, p + j + 1)); UV.append([(v0, 1 - s0) if False else (v0, s0), (v0, s1), (v1, s1), (v1, s0)]); MI.append(2)
    o = meshob(f'buendel{seed}', V, F, UV, MI, [uvmat('g_schein', 'schein_c', .55, 0, 0, .06), uvmat('g_stapel', 'stapel_c', .8), uvmat('g_banderole', 'banderole_c', .6)]); me = o.data; bpy.data.objects.remove(o); return me
def loser_schein(loc, rz, bieg=.010, NX=.1675, NY=.0838, drall=.0):
    n, m = 18, 6; V, F, UV = [], [], []
    for j in range(m + 1):
        for i in range(n + 1): u, v = i / n, j / m; V.append(((u - .5) * NX, (v - .5) * NY, bieg * (2 * u - 1) ** 2 + drall * (2 * u - 1) * (2 * v - 1) + .0015 * math.sin(u * 7 + v * 3)))
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1)); UV.append([(i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m)])
    o = meshob('schein', V, F, UV, [0] * len(F), [uvmat('g_schein', 'schein_c', .55, 0, 0, .06)], True); o.location = loc; o.rotation_euler = (0, 0, rz); return o
def wagen(y=YK):
    """Rollwagen mit offenem Karton; gibt die vier Klappen zurück [(Objekt, Drehung um z, Öffnungswinkel, Verzögerung)]"""
    pa, hz = pappe_mat('g_pappe2', '#9f7044'), M('g_multiplex', '#b48c5c', .5, noise=.10, nscale=4, bump=.08, bscale=30, coat=.2); st, gu, dk = M('g_wagenstahl', '#c4cbd0', .28, metal=1.), M('g_gummi', '#17181a', .75), M('g_metall_dunkel', '#25282b', .45, metal=.6); bl = M('g_wagenblau', '#2b557f', .34, coat=.5); b = Bau('wagen'); b.X = Matrix.Translation((0, y, 0)); ax, ay = .36, .25
    b.box((2 * ax, 2 * ay, .024), (0, 0, KZ0 - .012), hz, .006); [b.box((2 * ax + .05, .025, .05), (0, q * (ay + .012), KZ0 - .022), bl, .008) for q in (-1, 1)]; [b.box((.025, 2 * ay + .05, .05), (q * (ax + .012), 0, KZ0 - .022), bl, .008) for q in (-1, 1)]
    for qx in (-1, 1):
        b.box((.04, 2 * ay, .04), (qx * (ax - .07), 0, KZ0 - .046), bl, .004)
        for qy in (-1, 1):
            x, y_ = qx * (ax - .07), qy * (ay - .07); b.dreh([(.0, .0), (.045, 0), (.045, .012), (.02, .02), (0, .02)], (x, y_, KZ0 - .088), st, 20); [b.box((.006, .07, .13), (x + d, y_ + .022, .175), st, .002) for d in (-.026, .026)]; b.box((.058, .07, .008), (x, y_ + .022, .240), st, .002); b.dreh([(0, -.016), (.060, -.018), (.064, -.018), (.095, -.013), (.095, .013), (.064, .018), (.060, .018), (0, .016)], (x, y_ + .032, .095), gu, 32, (1, 0, 0)); b.dreh([(0, -.021), (.055, -.021), (.055, .021), (0, .021)], (x, y_ + .032, .095), M('g_radkern', '#c9b26a', .5), 24, (1, 0, 0)); b.zyl((x - .036, y_ + .032, .095), (x + .036, y_ + .032, .095), .008, st, 10)
            b.zyl((qx * (ax + .012), qy * (ay + .012), KZ0 - .05), (qx * (ax + .012), qy * (ay + .012), KZ0 + .012), .024, gu, 16)
    # Karton: vier Wände, Boden, oben offene Kante aus Wellpappe
    t = .006; hm = (KZ0 + KZ1) / 2; H_ = KZ1 - KZ0
    for q in (-1, 1): b.box((KX, t, H_), (0, q * (KY - t) / 2, hm), pa, .0012); b.box((t, KY - 2 * t, H_), (q * (KX - t) / 2, 0, hm), pa, .0012)
    b.box((KX - t, KY - t, .01), (0, 0, KZ0 + .006), pa); b.box((KX - 2 * t - .004, KY - 2 * t - .004, H_ - .085), (0, 0, KZ0 + .006 + (H_ - .085) / 2), M('g_fuellung', '#4a4a3c', .9)); b.box((.052, .0008, .10), (0, -KY / 2 - .0006, KZ1 - .05), M('g_klebeband', '#8d6233', .3, coat=.4)); b.fertig()
    ex, ez = .100, .0566; cx, cz = -.125, .475; uvflaeche('etikett', [(cx - ex, y - KY / 2 - .0009, cz - ez), (cx + ex, y - KY / 2 - .0009, cz - ez), (cx + ex, y - KY / 2 - .0009, cz + ez), (cx - ex, y - KY / 2 - .0009, cz + ez)], uvmat('g_etikett', 'etikett_c', .5))
    # Bündel in 3 Spalten, 4 Reihen, zwei sichtbare Lagen
    BN = [buendel_netz(i) for i in range(3)]; R_ = np.random.default_rng(6); ix, iy = KX - 2 * t, KY - 2 * t; px, py = ix / 3, iy / 4; zt = KZ1 - .076
    for lage_ in range(3):
        for i in range(3):
            for j in range(4): kopie(BN[int(R_.integers(0, 3))], ((i - 1) * px + R_.normal(0, .0014), y + (j - 1.5) * py + R_.normal(0, .0009), zt + .0150 * lage_ + R_.uniform(0, .0010)), R_.normal(0, .009), 1, 'buendel')
    loser_schein((.085, y + .062, KZ1 - .076 + .0470), .30, .006, drall=.004); loser_schein((-.128, y - .046, KZ1 - .076 + .0465), -.19, .005, drall=-.003)
    # Klappen
    KL = []; kb = M('g_klebeband', '#8d6233', .3, coat=.4); kf = pappe_mat('g_pappe3', '#ad8053')
    for q, rz, L_, d in ((-1, 0., KX - .002, KY / 2 - .002), (1, math.pi, KX - .002, KY / 2 - .002), (-1, -math.pi / 2, KY - 2 * t - .004, KY / 2 - .004), (1, math.pi / 2, KY - 2 * t - .004, KY / 2 - .004)):
        aussen = rz in (0., math.pi); g = Bau('klappe'); g.box((L_, d - .004, .0045), (0, .004 + (d - .004) / 2, .00225), pa, .0010); g.box((L_ - .002, d - .006, .0008), (0, .004 + (d - .004) / 2, -.0003), kf)
        if aussen: g.box((.052, d - .004, .0006), (0, d / 2, .0050), kb)
        o = g.fertig(); o.location = (0, y + q * (KY / 2 - .001), KZ1 + .0080) if aussen else (q * (KX / 2 - .001), y, KZ1 + .0008); o.rotation_euler = (0, 0, rz); KL.append((o, rz, 202. if aussen else 198., 0. if aussen else .13))
    return KL
def bodenluke(y=YD):
    """Betonring mit dem runden Deckel (gleiche Teile wie in der Autobahnszene)"""
    rb = M('ringbeton', '#8f8a82', .8, bump=.5, bscale=14); o = lathe('deckelring', [(.464, -.13), (.464, -.002), (.472, .004), (.575, .004), (.585, -.004), (.585, -.13)], [rb], 96); o.location = (0, y, 0); o = lathe('deckelsitz', [(.464, -.125), (.44, -.125), (.42, -.135)], [rb], 96); o.location = (0, y, 0); return deckel()
def deckel_auf(dk, sk, dp, t, z0, z1):
    """Schraube dreht, Deckel hebt sich und gleitet zur Seite nach +X"""
    d = z1 - z0; u = s5(z0 - .55, z0 + .10, t); sk.rotation_euler = (0, 0, -u * 4.2); h_ = s5(z0, z0 + .42 * d, t); w_ = s5(z0 + .25 * d, z1, t); dk.location = (dp[0] + 1.20 * w_, dp[1] + .10 * w_, dp[2] + .30 * h_ * (1 - .62 * s5(z0 + .62 * d, z1 + .05, t)) + .02 * h_); dk.rotation_euler = (.10 * h_ * (1 - w_), .16 * math.sin(math.pi * w_), .5 * w_)
