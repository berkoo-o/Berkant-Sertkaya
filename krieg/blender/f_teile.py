# Bausteine für F: Stollentor im Schwarzwald (Portal, Torflügel, Stollen, Hang, Fichten, Farn, Film, Hand). 1 Einheit = 1 m, der Berg liegt in +Y.
from bahn_teile import *
from wege import *
from figuren import *
from figuren import _daten, _mat, _netz
RO, ZC = 1.70, 2.10                      # lichter Radius und Kämpferhöhe des Mundlochs (3,40 m breit, 3,80 m hoch)

# ---------- Netze aus Zahlenfeldern ----------
class Bau:
    """sammelt viele Körper in einem Netz (schnell, ohne bpy.ops)"""
    def __init__(s): s.V, s.L, s.G, s.I, s.S, s.M, s.n = [], [], [], [], [], [], 0
    def add(s, V, F, m, glatt=True, mi=None):
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, int)
        if m not in s.M: s.M.append(m)
        s.V.append(V); s.L.append((F + s.n).ravel()); s.G.append(np.full(len(F), F.shape[1])); s.I.append(np.full(len(F), s.M.index(m)) if mi is None else mi); s.S.append(np.full(len(F), glatt)); s.n += len(V); return s
    def netz(s, name):
        V, L, G, I, S = (np.concatenate(q) for q in (s.V, s.L, s.G, s.I, s.S)); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L.astype(np.int32)); me.polygons.add(len(G)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(G)[:-1]]).astype(np.int32))
        [me.materials.append(m) for m in s.M]; me.polygons.foreach_set('material_index', I.astype(np.int32)); me.polygons.foreach_set('use_smooth', S); me.update(calc_edges=True); me.validate(); return me
    def objekt(s, name): return link(bpy.data.objects.new(name, s.netz(name)))
def sichern(f, **k):
    """Datei erst unter eigenem Namen schreiben, dann umbenennen: zwei Rechnungen nebeneinander stören sich so nicht"""
    x = f'{f}.{os.getpid()}.npz'; np.savez_compressed(x, **k); os.replace(x, f)
def speicher(fn):
    """merkt sich die Zahlenfelder eines aufwendigen Baus in f_netze/ (fehlt der Ordner oder ändert sich der Bauplan, wird neu gerechnet)"""
    import functools, hashlib, inspect
    @functools.wraps(fn)
    def h(*a, mats=(), **k):
        key = hashlib.md5((inspect.getsource(fn) + repr(a) + repr(sorted(k.items()))).encode()).hexdigest()[:12]; f = f'{D}/f_netze/{fn.__name__}_{key}.npz'; B = Bau()
        if os.path.exists(f): z = np.load(f); B.V, B.L, B.G, B.I, B.S = [z['V']], [z['L']], [z['G']], [z['I']], [z['S']]
        else:
            B = fn(*a, mats=list(range(len(mats))), **k); V, L, G, I, S = (np.concatenate(q) for q in (B.V, B.L, B.G, B.I, B.S)); I = np.array(B.M)[I]; B.V, B.L, B.G, B.I, B.S = [V.astype(np.float32)], [L.astype(np.int32)], [G.astype(np.int16)], [I.astype(np.int8)], [S]; os.makedirs(f'{D}/f_netze', exist_ok=True); sichern(f, V=B.V[0], L=B.L[0], G=B.G[0], I=B.I[0], S=B.S[0])
        B.M = list(mats); return B.netz(fn.__name__)
    return h
def rot3(rx=0., ry=0., rz=0.): return np.array(Euler((rx, ry, rz)).to_matrix())
_T = {}
def _vorlage(seg, fl):
    """abgerundeter Quader als Vorlage: Vorzeichen, Richtung im Eck, Lage auf der ebenen Fläche (−1…1) und Vierecke"""
    if (seg, fl) in _T: return _T[seg, fl]
    a = [(-1, math.tan((i / seg - 1) * math.pi / 4), -1.) for i in range(seg + 1)] + [(-1 + 2 * k / fl, 0., -1 + 2 * k / fl) for k in range(1, fl)] + [(1, math.tan(i / seg * math.pi / 4), 1.) for i in range(seg + 1)]
    n = len(a); P, F = [], []
    for ax in range(3):
        for q in (-1, 1):
            b = len(P)
            for i in range(n):
                for j in range(n):
                    s, d = np.zeros(3), np.zeros(3); s[ax] = q; d[ax] = q; u, v = (ax + 1) % 3, (ax + 2) % 3; s[u], d[u] = a[i][2], a[i][1]; s[v], d[v] = a[j][2], a[j][1]; P.append(np.concatenate([s, d / np.linalg.norm(d)]))
            F += [((b + i * n + j, b + (i + 1) * n + j, b + (i + 1) * n + j + 1, b + i * n + j + 1) if q > 0 else (b + i * n + j, b + i * n + j + 1, b + (i + 1) * n + j + 1, b + (i + 1) * n + j)) for i in range(n - 1) for j in range(n - 1)]
    P = np.array(P); _, ix, inv = np.unique(np.round(P, 5), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[np.array(F)]; _T[seg, fl] = (P[ix, :3], P[ix, 3:], F); return _T[seg, fl]
def rquader(size, r=.01, seg=2, fl=1):
    """Punkte und Vierecke eines Quaders mit runden Kanten, Mitte im Ursprung"""
    S, Dn, F = _vorlage(seg, fl); h = np.array(size) / 2; r = min(r, h.min() * .98); return S * (h - r) + r * Dn, F
def kasten(B, size, loc, m, r=.01, seg=2, rot=None, fl=1, stoer=None):
    P, F = rquader(size, r, seg, fl)
    if stoer: P = P + stoer(P)
    B.add((P if rot is None else P @ np.asarray(rot).T) + np.array(loc), F, m)
def dreh(B, prof, m, loc=(0, 0, 0), seg=48, rot=None, glatt=True, mi=None):
    """Drehkörper aus [(r, z), …] um die z-Achse"""
    pr = np.array(prof, float); a = TAU * np.arange(seg) / seg; V = np.stack([np.outer(pr[:, 0], np.cos(a)), np.outer(pr[:, 0], np.sin(a)), np.repeat(pr[:, 1:2], seg, 1)], -1).reshape(-1, 3); n = len(pr); k, i = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); j = (i + 1) % seg
    F = np.stack([k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i], -1).reshape(-1, 4); B.add((V if rot is None else V @ np.asarray(rot).T) + np.array(loc), F, m, glatt)
def rohrzug(B, P, r, m, seg=10, zu=True):
    """Rohr entlang eines Linienzugs; r = Zahl oder Liste"""
    P = np.array(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); R_ = np.broadcast_to(np.asarray(r, float), (n,)); a = TAU * np.arange(seg) / seg; V = []
    for i in range(n): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-12; v = np.cross(T[i], u); V.append(P[i] + R_[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
    k, i = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); j = (i + 1) % seg; F = np.stack([k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i], -1).reshape(-1, 4); B.add(np.concatenate(V), F, m)
    if zu: B.add(V[0], np.arange(seg)[::-1][None], m, False); B.add(V[-1], np.arange(seg)[None], m, False)
def zylinder(B, p, q, r, m, seg=16, fase=.0):
    p, q = np.array(p, float), np.array(q, float); L_ = np.linalg.norm(q - p); d = (q - p) / L_; f = min(fase, r * .5, L_ * .3); R_ = np.array(Vector(d).to_track_quat('Z', 'Y').to_matrix()); pr = [(0, 0), (r - f, 0), (r, f), (r, L_ - f), (r - f, L_), (0, L_)] if f else [(0, 0), (r, 0), (r, 0), (r, L_), (r, L_), (0, L_)]
    if f: dreh(B, pr, m, p, seg, R_)
    else: a = TAU * np.arange(seg) / seg; k = np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1); V = np.concatenate([k, k + (0, 0, L_)]) @ R_.T + p; i = np.arange(seg); j = (i + 1) % seg; B.add(V, np.stack([i, j, j + seg, i + seg], 1), m); B.add(k @ R_.T + p, i[::-1][None], m, False); B.add((k + (0, 0, L_)) @ R_.T + p, i[None], m, False)
class Rauschen:
    """glattes Zufallsfeld aus Sinuswellen (schnell, überall auswertbar)"""
    def __init__(s, seed, f=1., okt=3, n=9, dim=3): R_ = np.random.default_rng(seed); s.W = []; [s.W.append((R_.normal(size=(n, dim)) * f * 2 ** o, R_.random(n) * TAU, .55 ** o)) for o in range(okt)]
    def __call__(s, P): P = np.asarray(P, float); return sum(np.sin(P @ K.T + ph).mean(-1) * a * 1.9 for K, ph, a in s.W)
def glatt(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ---------- Material-Werkzeug ----------
class Kn:
    """kurze Schreibweise für Knotenbäume"""
    def __init__(s, m): m.use_nodes = True; s.m, s.nt = m, m.node_tree; s.N, s.L = s.nt.nodes, s.nt.links; s.b = next((n for n in s.N if n.type == 'BSDF_PRINCIPLED'), None); s.out = next((n for n in s.N if n.type == 'OUTPUT_MATERIAL'), None)
    def an(s, w, sock):
        if hasattr(w, 'is_output'): s.L.new(w, sock)
        elif isinstance(w, str): sock.default_value = srgb(w)
        elif isinstance(w, tuple) and len(w) == 3 and sock.type == 'RGBA': sock.default_value = w + (1.,)
        else: sock.default_value = w
    def obj(s, name='Object'): return s.N.new('ShaderNodeTexCoord').outputs[name]
    def attr(s, name): n = s.N.new('ShaderNodeAttribute'); n.attribute_name = name; return n
    def abb(s, v, scale=(1, 1, 1), loc=(0, 0, 0), rot=(0, 0, 0)): n = s.N.new('ShaderNodeMapping'); s.L.new(v, n.inputs[0]); n.inputs['Scale'].default_value = scale; n.inputs['Location'].default_value = loc; n.inputs['Rotation'].default_value = rot; return n.outputs[0]
    def rausch(s, v, sc, det=3, rough=.5, dist=0.): n = s.N.new('ShaderNodeTexNoise'); s.L.new(v, n.inputs['Vector']); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; return n.outputs[0]
    def voro(s, v, sc, feat='F1', was='Distance', zuf=1.): n = s.N.new('ShaderNodeTexVoronoi'); n.feature = feat; s.L.new(v, n.inputs['Vector']); n.inputs['Scale'].default_value = sc; n.inputs['Randomness'].default_value = zuf; return n.outputs[was]
    def rech(s, op, a, b=None, c=None, zu=False):
        n = s.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = zu
        for w, i in ((a, 0), (b, 1), (c, 2)):
            if w is not None: s.an(w, n.inputs[i])
        return n.outputs[0]
    def bereich(s, w, a, b, c=0., d=1., weich=True): n = s.N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP' if weich else 'LINEAR'; s.an(w, n.inputs[0]); [setattr(n.inputs[i + 1], 'default_value', q) for i, q in enumerate((a, b, c, d))]; return n.outputs[0]
    def misch(s, f, a, b, art='MIX'): n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = art; s.an(f, n.inputs[0]); s.an(a, n.inputs[6]); s.an(b, n.inputs[7]); return n.outputs[2]
    def rampe(s, f, *st):
        n = s.N.new('ShaderNodeValToRGB'); s.an(f, n.inputs[0]); e = n.color_ramp.elements
        for i, (p, c) in enumerate(st): k = e[i] if i < 2 else e.new(p); k.position = p; k.color = srgb(c) if isinstance(c, str) else tuple(c) + (1.,)
        return n.outputs[0]
    def hub(s, h, st, di, vor=None):
        n = s.N.new('ShaderNodeBump'); s.L.new(h, n.inputs['Height']); s.an(st, n.inputs['Strength']); n.inputs['Distance'].default_value = di
        if vor is not None: s.L.new(vor, n.inputs['Normal'])
        return n.outputs[0]
    def zuf(s): return s.N.new('ShaderNodeNewGeometry').outputs['Random Per Island']
    def objzuf(s): return s.N.new('ShaderNodeObjectInfo').outputs['Random']
    def oben(s): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(s.N.new('ShaderNodeNewGeometry').outputs['Normal'], n.inputs[0]); return n.outputs[2]
    def xyz(s, v): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(v, n.inputs[0]); return n.outputs
    def setz(s, **k): [s.an(w, s.b.inputs[{'farbe': 'Base Color', 'rauh': 'Roughness', 'metall': 'Metallic', 'normal': 'Normal', 'lack': 'Coat Weight', 'lackrauh': 'Coat Roughness', 'glanz': 'Specular IOR Level', 'glut': 'Emission Color', 'glutst': 'Emission Strength', 'flaum': 'Sheen Weight'}[q]]) for q, w in k.items()]; return s.m
def neu(name): return Kn(bpy.data.materials.new(name))
def stein_mat(name, cs, moos=.5, nass=.0, hell=1.):
    """Naturstein: Farbe je Stein, Körnung, dunkle Laufspuren, Moos auf Flächen, die nach oben zeigen"""
    k = neu(name); o = k.obj(); z = k.zuf(); c = k.rampe(z, *[(i / (len(cs) - 1), q) for i, q in enumerate(cs)]); g = k.rausch(o, 5.5, 5, .6); c = k.misch(k.bereich(g, .35, .7), c, k.misch(1., c, (.50, .47, .44), 'MULTIPLY')); f = k.rausch(o, 75., 3, .6); c = k.misch(k.bereich(f, .52, .72, 0, .42), c, (.42 * hell, .40 * hell, .37 * hell)); c = k.misch(k.bereich(f, .30, .44, .40, 0.), c, (.035, .033, .032))
    la = k.rausch(k.abb(o, (3.2, 3.2, .32)), 1.6, 4, .6); c = k.misch(k.bereich(la, .50, .74, 0, .55), c, (.030, .029, .026)); mo = k.rausch(o, 2.4, 6, .62); up = k.oben(); mm = k.bereich(k.rech('ADD', k.rech('MULTIPLY', up, .55), mo), 1.02 - .36 * moos, 1.20 - .36 * moos); gr = k.misch(k.bereich(k.rausch(o, 34., 3), .35, .65), '#2f3d17', '#6b7a2c'); zz = k.xyz(o)[2]; m2 = k.rech('MULTIPLY', k.rech('MULTIPLY', k.bereich(k.rausch(o, 1.5, 7, .70), .50, .62), k.rech('MAXIMUM', k.bereich(zz, 1.0, .0), k.rech('MULTIPLY', k.bereich(zz, 4.55, 5.5), .9))), .8 * min(1., moos + .25)); mm = k.rech('MAXIMUM', mm, m2); c = k.misch(mm, c, gr)
    h1 = k.hub(k.rausch(o, 16., 6, .62), .55, .030); h2 = k.hub(k.rausch(o, 120., 3, .6), .30, .004, h1); h3 = k.hub(k.rausch(o, 170., 2), k.rech('MULTIPLY', mm, .9), .012, h2); return k.setz(farbe=c, rauh=k.bereich(la, .45, .75, .86, .62 - nass), normal=h3)

# ---------- Himmel ----------
def himmel_f(el=5., rot=-14., kipp=12., staerke=.16, wolken=.8, aerosol=1.5, filt=((-.10, (.60, .26, .08)), (.08, (.46, .25, .12)), (.24, (.40, .31, .27)), (.46, (.60, .68, .80))), glut=.8, kuehl=(.42, .56, .80)):
    """derselbe Abendhimmel wie über der Autobahn, aber um kipp Grad angehoben: der goldene Streifen liegt über dem Hang; gibt die (gekippte) Sonnenrichtung zurück"""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); k = N.new('ShaderNodeTexSky'); k.sky_type = 'MULTIPLE_SCATTERING'; k.sun_elevation = math.radians(el); k.sun_rotation = math.radians(rot); k.sun_disc = False
    for a in ('aerosol_density', 'dust_density'):
        if hasattr(k, a): setattr(k, a, aerosol)
    tc = N.new('ShaderNodeTexCoord'); ki = N.new('ShaderNodeVectorRotate'); ki.rotation_type = 'X_AXIS'; ki.inputs['Angle'].default_value = -math.radians(kipp); L.new(tc.outputs['Generated'], ki.inputs['Vector']); ri = ki.outputs[0]; sp = N.new('ShaderNodeSeparateXYZ'); L.new(ri, sp.inputs[0])
    mz0 = N.new('ShaderNodeMath'); mz0.operation = 'MAXIMUM'; mz0.inputs[1].default_value = .004; L.new(sp.outputs[2], mz0.inputs[0]); cv = N.new('ShaderNodeCombineXYZ'); L.new(sp.outputs[0], cv.inputs[0]); L.new(sp.outputs[1], cv.inputs[1]); L.new(mz0.outputs[0], cv.inputs[2]); L.new(cv.outputs[0], k.inputs[0])      # unter dem gekippten Horizont bleibt die Horizontfarbe
    mz = N.new('ShaderNodeMath'); mz.operation = 'MAXIMUM'; mz.inputs[1].default_value = .06; L.new(sp.outputs[2], mz.inputs[0]); q = []
    for i in (0, 1): d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; L.new(sp.outputs[i], d.inputs[0]); L.new(mz.outputs[0], d.inputs[1]); q.append(d)
    c = N.new('ShaderNodeCombineXYZ'); L.new(q[0].outputs[0], c.inputs[0]); L.new(q[1].outputs[0], c.inputs[1]); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, .9); mp.inputs['Scale'].default_value = (.60, .22, 1); mp.inputs['Location'].default_value = (.35, .2, 0); L.new(c.outputs[0], mp.inputs[0])
    no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .58; no.inputs['Distortion'].default_value = .7; L.new(mp.outputs[0], no.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .46; r.color_ramp.elements[1].position = .78; r.color_ramp.elements[0].color = (0, 0, 0, 1); r.color_ramp.elements[1].color = (wolken,) * 3 + (1,); L.new(no.outputs[0], r.inputs[0])
    s0 = Vector((math.sin(math.radians(rot)) * math.cos(math.radians(el)), math.cos(math.radians(rot)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(ri, dt.inputs[0]); dt.inputs[1].default_value = s0; cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .55; cr.color_ramp.elements[1].position = 1.; cr.color_ramp.elements[0].color = (1.9, 1.35, 1.25, 1); cr.color_ramp.elements[1].color = (9.5, 6.2, 3.4, 1); L.new(dt.outputs['Value'], cr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(r.outputs[0], mx.inputs[0]); L.new(k.outputs[0], mx.inputs[6]); L.new(cr.outputs[0], mx.inputs[7])
    # goldener Schein um die Sonne hinter dem Hang
    gl = N.new('ShaderNodeValToRGB'); e = gl.color_ramp.elements; e[0].position = .80; e[0].color = (0, 0, 0, 1); e[1].position = 1.; e[1].color = (7.0 * glut, 3.6 * glut, 1.15 * glut, 1); g2 = e.new(.95); g2.color = (2.3 * glut, 1.15 * glut, .40 * glut, 1); L.new(dt.outputs['Value'], gl.inputs[0]); ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; L.new(mx.outputs[2], ad.inputs[0]); L.new(gl.outputs[0], ad.inputs[1])
    fz = N.new('ShaderNodeMapRange'); fz.inputs[1].default_value = -.5; fz.inputs[2].default_value = 1.; L.new(sp.outputs[2], fz.inputs[0]); fr = N.new('ShaderNodeValToRGB'); e = fr.color_ramp.elements      # Abendfilter: unten golden, oben blau
    for i, (p_, c_) in enumerate(filt): q_ = e[i] if i < 2 else e.new((p_ + .5) / 1.5); q_.position = (p_ + .5) / 1.5; q_.color = c_ + (1,)
    L.new(fz.outputs[0], fr.inputs[0]); hz = N.new('ShaderNodeMapRange'); hz.interpolation_type = 'SMOOTHSTEP'; hz.inputs[1].default_value = -.35; hz.inputs[2].default_value = .45; L.new(sp.outputs[1], hz.inputs[0]); hm = N.new('ShaderNodeMix'); hm.data_type = 'RGBA'; L.new(hz.outputs[0], hm.inputs[0]); hm.inputs[6].default_value = kuehl + (1,); L.new(fr.outputs[0], hm.inputs[7]); mu = N.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L.new(ad.outputs[0], mu.inputs[0]); L.new(hm.outputs[2], mu.inputs[1]); L.new(mu.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = staerke
    return Matrix.Rotation(math.radians(kipp), 3, 'X') @ s0

# ---------- Gelände ----------
_r1, _r2, _r3, _r4 = Rauschen(31, .33, 3, 9, 2), Rauschen(32, 1.5, 3, 9, 2), Rauschen(33, 6., 2, 9, 2), Rauschen(34, .12, 2, 7, 2)
WASSER = -.050
def hoehe(x, y):
    """Höhe des Geländes: vorn Hohlweg mit Fahrspuren und kleinem Vorplatz, hinten der Hang über dem Portal"""
    x, y = np.asarray(x, float), np.asarray(y, float); P = np.stack([x, y], -1); ax = np.abs(x); vp = glatt(-5.2, -2.6, y); n1, n2, n3 = _r1(P), _r2(P), _r3(P); wb = lerp(1.45, 3.9, vp); weg = 1 - glatt(wb, wb + .65, ax + .10 * n2); i0 = lerp(1.9, 4.15, vp)
    pf = .016 + .020 * glatt(.0, .30, _r1(P * 1.9 + 7.) + .15); vorn = -.018 - pf * np.exp(-((ax - .66) / .24) ** 2) * weg * (1 - .75 * vp) + .016 * n2 * weg + .006 * n3 + (1 - weg) * (.03 + .05 * n2) + 2.75 * glatt(0, 4.5, ax + .35 * n1 - i0) + .36 * np.maximum(ax - i0 - 4.5, 0) + .16 * n1 * glatt(0., 2., ax - i0)
    q = np.maximum(y - .3, 0); hang = lerp(5.30, 4.27, glatt(2.60, 2.95, ax)) + 1.05 * glatt(2.60, 2.95, ax) * glatt(0, 2.4, q) + .235 * np.minimum(q, 26) + .03 * np.maximum(q - 26, 0) + 2.4 * glatt(1.8, 8.5, ax) * glatt(0, 1.6, q) + .16 * np.maximum(ax - 8.5, 0) + (.30 * n1 + .07 * n2) * glatt(0, 1.2, q) + 1.5 * _r4(P) * glatt(4, 22, q)
    w = glatt(4.3, 5.0, ax); k = (y > .2) * (1 - w) + glatt(-1.2, 2.8, y + .5 * n1) * w; return vorn * (1 - k) + hang * k
def gitter(name, xs, ys, m, loch=None):
    X, Y = np.meshgrid(xs, ys); Zz = hoehe(X, Y); V = np.stack([X, Y, Zz], -1).reshape(-1, 3); nx, ny = len(xs), len(ys); ix = np.arange(nx * ny).reshape(ny, nx); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1)
    if loch is not None: cx, cy = (X[:-1, :-1] + X[1:, 1:]) / 2, (Y[:-1, :-1] + Y[1:, 1:]) / 2; F = F[~loch(cx, cy)]
    F = F.reshape(-1, 4); B = Bau(); B.add(V, F, m); me = B.netz(name); P = np.stack([X, Y], -1).reshape(-1, 2); ax = np.abs(X.ravel()); wb = lerp(1.50, 3.95, glatt(-5.2, -2.6, P[:, 1])); weg = (1 - glatt(wb, wb + .65, ax + .22 * _r2(P))) * (1 - glatt(.0, .4, P[:, 1]))
    nass = np.clip(glatt(.12, .55, _r1(P * 1.9 + 7.) + .55 * np.exp(-((ax - .66) / .30) ** 2) + .10 * _r2(P * 2.)) * .85 + .5 * glatt(-3.6, -1.6, P[:, 1]), 0, 1); c = np.stack([weg, nass * weg, 0 * weg, 1 + 0 * weg], 1); a = me.color_attributes.new('zone', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.astype(np.float32).ravel()); return link(bpy.data.objects.new(name, me))
def hang_mat():
    """Waldboden am Hang: Moos, Gras und Nadelstreu"""
    k = neu('hang'); o = k.obj(); a, b, c = k.rausch(o, .7, 5, .6), k.rausch(o, 5., 5, .65), k.rausch(o, 36., 4, .7); f = k.rampe(k.rech('MULTIPLY_ADD', c, .5, k.rech('MULTIPLY', b, .5)), (.32, '#1a1e0e'), (.50, '#333d1a'), (.66, '#56602c')); n = k.rampe(c, (.32, '#1d140c'), (.55, '#443020'), (.7, '#6a4d33')); return k.setz(farbe=k.misch(k.bereich(a, .50, .62), f, n), rauh=.92, normal=k.hub(c, .8, .035, k.hub(b, .7, .12)))
def boden_mat():
    """Schotterweg (nass in den Fahrspuren), daneben Nadelstreu mit Moosflecken"""
    k = neu('waldweg'); o = k.obj(); z = k.N.new('ShaderNodeSeparateColor'); k.L.new(k.attr('zone').outputs['Color'], z.inputs[0]); weg, nass = z.outputs[0], z.outputs[1]
    def korn(sc): n = k.N.new('ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value = sc; k.L.new(k.abb(o, (1, 1, .0)), n.inputs['Vector']); s = k.N.new('ShaderNodeSeparateColor'); k.L.new(n.outputs['Color'], s.inputs[0]); return n.outputs['Distance'], s.outputs[0]
    d1, c1 = korn(27.); d2, c2 = korn(64.); ki = k.rampe(c1, (0., '#5a544b'), (.35, '#7d7467'), (.7, '#968b7b'), (1., '#aca08c')); ki = k.misch(k.bereich(d1, .30, .55), ki, k.rampe(c2, (0., '#3f3a33'), (1., '#6f675b'))); gro = k.rausch(o, .9, 4); ki = k.misch(k.bereich(gro, .35, .7, 0, .5), ki, '#5d5140')
    st = k.rampe(k.rausch(o, 42., 5, .7), (.30, '#1f140b'), (.52, '#4a3220'), (.72, '#7a5636')); mo = k.rausch(o, 1.35, 5, .6); mm = k.bereich(mo, .50, .60); st = k.misch(mm, st, k.misch(k.bereich(k.rausch(o, 26., 4), .35, .65), '#2c3c14', '#5f7228')); c = k.misch(weg, st, ki); c = k.misch(k.rech('MULTIPLY', nass, .55), c, k.misch(1., c, (.30, .28, .27), 'MULTIPLY'))
    h1 = k.rech('SUBTRACT', 1., k.bereich(d1, .0, .62)); h2 = k.rech('SUBTRACT', 1., k.bereich(d2, 0., .6)); hk = k.rech('MULTIPLY_ADD', h2, .35, h1); hw = k.rech('ADD', k.rausch(o, 38., 5, .65), k.rech('MULTIPLY', mm, .4)); b1 = k.hub(hk, k.rech('MULTIPLY', weg, k.rech('MULTIPLY_ADD', nass, -.6, .9)), .014); b2 = k.hub(hw, k.rech('SUBTRACT', 1., weg), .030, b1)
    return k.setz(farbe=c, rauh=k.rech('MULTIPLY_ADD', nass, -.56, .86), glanz=k.rech('MULTIPLY_ADD', nass, .35, .4), normal=b2)
def pfuetzen_mat():
    k = neu('pfuetze'); o = k.obj(); w = k.hub(k.rausch(o, 9., 2), .05, .004); return k.setz(farbe=(.010, .009, .008), rauh=.035, normal=w, glanz=.6)

# ---------- Pflanzen ----------
@speicher
def fichte_netz(seed=1, H=18., R=2.7, fein=5, st=.10, quirl=.40, je=7, zw=9, breit=1., mats=None):
    """Fichte: Stamm, Astquirle mit hängenden, gezackten Zweigen; H = Höhe, R = Kronenradius unten"""
    R_ = np.random.default_rng(seed); B = Bau(); m, rinde = mats; B.M = [m, rinde]
    rohrzug(B, [(R_.normal() * .012 * i, R_.normal() * .012 * i, -.5 + (H * 1.0 + .5) * i / 14) for i in range(15)], [max(.012, H * .0155 * (1 - i / 14) ** .85 + (.05 if i == 0 else 0)) for i in range(15)], rinde, 10); A = []
    z = H * st
    while z < H * .985:
        u = (z / H - st) / (1 - st); L_ = R * (1 - u) ** .82 * (.62 + .38 * min(1, u * 7 + .25)) + .10; n = max(4, round(je * (1 - .35 * u))); a0 = R_.random() * TAU
        for i in range(n): A.append((z + R_.normal() * .07, a0 + TAU * i / n + R_.normal() * .16, L_ * R_.uniform(.72, 1.10), u))
        if u < .93: [A.append((z + quirl * .5 + R_.normal() * .06, R_.random() * TAU, L_ * R_.uniform(.35, .62), u)) for _ in range(max(2, n // 2))]
        z += quirl * (1 - .45 * u) * R_.uniform(.9, 1.1)
    V, F = [], []; zack = np.array([.30, 1., .42, .92, .38, .80, .30, .62, .22, .40, .06])[:2 * fein + 1] if fein > 1 else np.array([.5, 1., .05]); nk = len(zack); zack[-1] = .05
    def zweig(p, d, l, w, hang, nrm):
        t = np.linspace(0, 1, nk)[:, None]; q = p + d * (l * t) + np.array([0, 0, -1.]) * (hang * l * t ** 1.6); s = np.cross(d, nrm); s /= np.linalg.norm(s) + 1e-9; wi = (w * breit * zack)[:, None]; b = sum(len(x) for x in V); V.append(np.stack([q - s * wi, q + s * wi], 1).reshape(-1, 3)); F.append(b + np.stack([2 * np.arange(nk - 1), 2 * np.arange(nk - 1) + 1, 2 * np.arange(nk - 1) + 3, 2 * np.arange(nk - 1) + 2], 1))
    for z, a, L_, u in A:
        e = np.array([math.cos(a), math.sin(a), 0.]); steig = lerp(-.18, .85, u ** 1.4) + R_.normal() * .06; kr = lerp(-.30, -.10, u); S = lambda s: np.array([0, 0, z]) + e * L_ * s + np.array([0, 0, 1.]) * L_ * (steig * s + kr * s * s + .30 * (1 - u) * s ** 4)
        quer = np.array([-e[1], e[0], 0.]); nz_ = zw if L_ > 1.0 else max(4, zw // 2)
        for i in range(nz_):
            s = .16 + .84 * (i + R_.random() * .5) / nz_; p = S(s); tg = S(min(1, s + .05)) - S(s - .05); tg /= np.linalg.norm(tg); l = (.40 * L_ * (1 - s) ** .75 + .11) * R_.uniform(.75, 1.2)
            for q in (-1, 1): d = tg * .62 + quer * q * R_.uniform(.65, .95); d /= np.linalg.norm(d); zweig(p, d, l, .034 + .020 * l, R_.uniform(.18, .55) * (1.1 - u), np.array([0, 0, 1.]) + R_.normal(size=3) * .35)
            if i % 2 == 0 and u < .85: d = np.array([R_.normal() * .25, R_.normal() * .25, -1.]); d /= np.linalg.norm(d); zweig(p, d, R_.uniform(.14, .34) * (1.2 - u), .030, 0, quer + R_.normal(size=3) * .4)
        zweig(S(.55), (S(1.) - S(.55)) / np.linalg.norm(S(1.) - S(.55)), .52 * L_, .055, .0, np.array([0, 0, 1.]))
    B.add(np.concatenate(V), np.concatenate(F), m, False); return B
def farn_netz(seed=1, n=9, L_=.75, m=None):
    """Farnbusch aus gebogenen, gefiederten Wedeln"""
    R_ = np.random.default_rng(seed); V, F = [], []; k = 0
    for i in range(n):
        a = TAU * i / n + R_.normal() * .18; l = L_ * R_.uniform(.75, 1.1); e = np.array([math.cos(a), math.sin(a), 0]); q = np.array([-e[1], e[0], 0]); st, kr = R_.uniform(1.15, 1.75), R_.uniform(1.0, 1.55); S = lambda s: e * l * (.10 * s + .80 * s ** 1.35) + np.array([0, 0, l * (st * s - kr * s * s) * .62]); nf = 17
        for j in range(nf):
            s = .16 + .84 * j / (nf - 1); p = S(s); t = S(min(1, s + .03)) - S(s - .03); t /= np.linalg.norm(t); w = l * .30 * math.sin(math.pi * min(1, (s - .08) * 1.02)) ** .8 * (1 - .35 * s) + .006; b = .018 * l * (1.25 - s) + .003; hn = np.cross(q, t)
            for r in (-1, 1): d = q * r * .94 + t * .34; d /= np.linalg.norm(d); P = [p - t * b, p + t * b, p + d * w * .55 + t * b * 1.1 - hn * w * .06, p + d * w * .55 - t * b * .9 - hn * w * .06, p + d * w - hn * w * .22]; V += P; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4, k + 4)]; k += 5
        for j in range(6): p, p2 = S(j / 6), S((j + 1) / 6); V += [p - q * .005, p + q * .005, p2 + q * .004, p2 - q * .004]; F.append((k, k + 1, k + 2, k + 3)); k += 4
    me = bpy.data.meshes.new(f'farn{seed}'); me.from_pydata([tuple(v) for v in V], [], [tuple(dict.fromkeys(f)) for f in F]); me.materials.append(m or M('farn', '#5d7f2c', .6)); me.update(); return me
def fels_netz(seed=1, m=None, n=5, flach=1.):
    """Felsblock mit Bruchflächen"""
    R_ = np.random.default_rng(seed); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=n, radius=1); o = bpy.context.object; me = o.data; P = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); P *= (1 + .16 * Rauschen(seed, 1.2, 3)(P))[:, None]
    for i in range(17): d = R_.normal(size=3); d /= np.linalg.norm(d); h = R_.uniform(.60, .92); u = P @ d; P -= np.outer(np.maximum(u - h, 0) * .94, d)
    P += P * (.030 * Rauschen(seed + 50, 5., 3)(P))[:, None]; P[:, 2] *= flach; me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); me.name = f'fels{seed}'; bpy.data.objects.remove(o); me.update(); return me

# ---------- Portal ----------
def _steinstoerung(R_, a=.010, f=5.):
    n = Rauschen(int(R_.integers(1e6)), f, 3, 7); n2 = Rauschen(int(R_.integers(1e6)), f * 4, 2, 7); return lambda P: P / (np.linalg.norm(P, axis=1)[:, None] + 1e-9) * (a * n(P) + a * .35 * n2(P))[:, None]
def portal(m_bogen, m_wand, m_moertel, m_deck, HB=5.42, BB=2.62):
    """Naturstein-Portal: Rundbogen aus Keilsteinen, Gewände, Schichtmauerwerk, Pfeilervorlagen, Abdeckplatten"""
    R_ = np.random.default_rng(5); B = Bau(); W = Bau()
    # Mörtelfläche hinter den Steinen (mit Bogenöffnung)
    n = 48; a = np.linspace(math.pi, 0, n + 1); inn = [(-RO - .02, 0)] + [((RO + .02) * math.cos(t), ZC + (RO + .02) * math.sin(t)) for t in a] + [(RO + .02, 0)]; aus = [(-4.7, 0)] + [(lerp(-4.7, 4.7, i / n), HB if abs(lerp(-4.7, 4.7, i / n)) < BB else 4.35) for i in range(n + 1)] + [(4.7, 0)]; V = [(x, .035, z) for x, z in inn] + [(x, .035, z) for x, z in aus]; k = len(inn); B.add(V, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], m_moertel, False)
    # Keilsteine
    N = 17; ri, ra = RO, RO + .42
    for i in range(N):
        w = math.pi / N; am = math.pi - (i + .5) * w; schl = i == N // 2; h = ra - ri + (.09 if schl else .012 * R_.normal()); vor = .13 if schl else .092 + .010 * R_.normal(); rm = (ri + ra) / 2; P, F = rquader((w * rm - .014, h, .50 + vor), .020, 2, 4); P = P + _steinstoerung(R_, .007)(P); r = ri + h / 2 + P[:, 1] + .002; t = am - P[:, 0] / rm; B.add(np.stack([r * np.cos(t), P[:, 2] + (.50 - vor) / 2, ZC + r * np.sin(t)], 1), F, m_bogen)
    for q in (-1, 1):
        for i in range(6): br = .42 + (.20 if i % 2 else 0) + .01 * R_.normal(); kasten(B, (br, .59, .35 - .014), (q * (RO + br / 2 + .001), .205 - .005 * R_.random(), .175 + .35 * i), m_bogen, .020, 2, None, 4, _steinstoerung(R_, .007))
        for i in range(12): hh = HB / 12; br = .56 + (.07 if i % 2 else 0); kasten(B, (br, .46, hh - .016), (q * (BB - .02), .02, hh * (i + .5)), m_bogen, .022, 2, None, 4, _steinstoerung(R_, .008))      # Pfeilervorlage
        kasten(B, (.80, .66, .17), (q * (BB - .02), .06, HB + .085), m_deck, .03, 3, None, 4, _steinstoerung(R_, .006)); kasten(B, (.60, .50, .14), (q * (BB - .02), .06, HB + .235), m_deck, .05, 3, None, 4, _steinstoerung(R_, .006))
    # Schichtmauerwerk
    def reihe(z0, z1, xa, xb):
        x = xa
        while x < xb - .04:
            br = min(R_.uniform(.30, .78) * (1 if z1 - z0 > .26 else .85), xb - x)
            if xb - x - br < .20: br = xb - x
            kasten(W, (br - .016, .20, z1 - z0 - .016), (x + br / 2, .085 + .014 * R_.normal(), (z0 + z1) / 2), m_wand, .026, 2, None, 3, _steinstoerung(R_, .011)); x += br
    z = 0.
    while z < HB - .05:
        h = min(R_.uniform(.21, .36), HB - z); h = HB - z if HB - z - h < .15 else h; zo = z + h
        x0 = RO + .30 if zo <= ZC + .05 else (math.sqrt(max(0, (RO + .36) ** 2 - (zo - ZC) ** 2)) if zo - ZC < RO + .36 else 0.)
        if x0 > .2: reihe(z, zo, -BB + .20, -x0); reihe(z, zo, x0, BB - .20)
        else: reihe(z, zo, -BB + .20, BB - .20)
        if z < 4.15: [reihe(z, min(zo, 4.35), *(x if q > 0 else (-x[1], -x[0]))) for q in (-1, 1) for x in ((BB + .22, 4.7),)]
        z = zo
    for i in range(6): b_ = (2 * BB - .74) / 6; kasten(B, (b_ - .012, .62, .13), (-BB + .37 + b_ * (i + .5), .13, HB + .065), m_deck, .022, 2, None, 4, _steinstoerung(R_, .006))
    for q in (-1, 1): [kasten(B, (.86, .60, .13), (q * (BB + .28 + .43 + .872 * i), .13, 4.35 + .065), m_deck, .022, 2, None, 4, _steinstoerung(R_, .006)) for i in range(2)]
    kasten(B, (2 * BB - .5, .42, .105), (0, .16, HB + .058), m_moertel, .004, 1); [kasten(B, (1.80, .42, .105), (q * (BB + .28 + .87), .16, 4.35 + .058), m_moertel, .004, 1) for q in (-1, 1)]      # Mörtel hinter den Fugen der Abdeckplatten
    return B.objekt('portal'), W.objekt('mauer')

# ---------- Stollen (Querschnitt, Regale, Fässer und Leuchten wie in Szene D) ----------
HBR, ZK, ZS = 2.05, 1.70, 3.95
def _bogen(dr=0., n=52, nw=12, unten=0.):
    P = [(HBR + dr, unten + (ZK - unten) * i / nw) for i in range(nw)] + [((HBR + dr) * math.cos(math.pi * i / n), ZK + (ZS - ZK + dr) * math.sin(math.pi * i / n)) for i in range(n + 1)]; return P + [(-x, z) for x, z in P[:nw][::-1]]
def gewoelbe(y0, y1, m, res=.11, seed=4):
    """Felsgewölbe: gebrochene Flächen wie nach dem Sprengen, mit Spritzbeton geglättet"""
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter as gf
    R_ = np.random.default_rng(seed); P = np.array(_bogen()); ny = round((y1 - y0) / res) + 1; Y = np.linspace(y0, y1, ny); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.stack([T[:, 1], -T[:, 0]], 1); U, V = np.meshgrid(d, Y); n = int(U.max() * (y1 - y0) / .30); S = np.stack([R_.uniform(0, d[-1], n), R_.uniform(y0, y1, n)], 1); g = R_.normal(size=(n, 2)) * .17; a = R_.normal(size=n) * .030; _, k = cKDTree(S * (1, .8)).query(np.stack([U.ravel(), V.ravel() * .8], 1)); h = a[k] + g[k, 0] * (U.ravel() - S[k, 0]) + g[k, 1] * (V.ravel() - S[k, 1]); h = gf(h.reshape(U.shape), .62); no = gf(R_.normal(size=U.shape), 9); h = np.clip(h + .035 * no / no.std(), -.045, .16); h *= lerp(.10, 1., glatt(1.55, 2.0, P[:, 1]))[None, :]; h += .05 * glatt(1.62, 1.74, P[:, 1])[None, :]; h[:, 0] = h[:, -1] = 0
    X = P[None, :, 0] + N_[None, :, 0] * h; Z_ = P[None, :, 1] + N_[None, :, 1] * h; Z_[:, 0] = Z_[:, -1] = -.05; nu = len(P); ix = np.arange(ny * nu).reshape(ny, nu); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); B = Bau(); B.add(np.stack([X, V, Z_], -1).reshape(-1, 3), F, m); return B.objekt('gewoelbe')
def rippe_netz(m, br=.34, vor=.10):
    a, b, f = _bogen(-vor), _bogen(.10), .025; q = lambda P, Q, k: [(x + (u - x) * k, z + (w - z) * k) for (x, z), (u, w) in zip(P, Q)]; R_ = [np.array([(x, y, z) for x, z in P]) for P, y in ((b, -br / 2), (q(a, b, f / (vor + .1)), -br / 2), (a, -br / 2 + f), (a, br / 2 - f), (q(a, b, f / (vor + .1)), br / 2), (b, br / 2))]; n = len(a); B = Bau()
    for i in range(5): F = np.stack([np.arange(n - 1), np.arange(1, n), n + np.arange(1, n), n + np.arange(n - 1)], 1); B.add(np.concatenate([R_[i], R_[i + 1]]), F, m, False)
    return B.netz('rippe')
P_FASS = [(0, .014), (.256, .014), (.265, .004), (.273, 0), (.2805, .006), (.2805, .020), (.274, .028), (.2725, .036), (.2725, .285), (.2755, .291), (.2822, .302), (.2836, .309), (.2822, .316), (.2755, .327), (.2725, .333), (.2725, .590), (.2755, .596), (.2822, .607), (.2836, .614), (.2822, .621), (.2755, .632), (.2725, .638), (.2725, .856), (.2745, .862)]
P_ZU = [(.284, .864), (.2888, .869), (.2895, .874), (.2895, .906), (.2888, .911), (.284, .916), (.268, .918), (.264, .914), (.256, .900), (.212, .898), (.206, .904), (.186, .904), (.180, .898), (.060, .898), (.055, .902), (0, .902)]
def fass_netz(st, nr, seg=36):
    P = P_FASS + P_ZU; P = [P[i] for i in (0, 2, 4, 6, 8, 11, 14, 15, 18, 21, 22, 24, 26, 27, 29, 30, 32, 33, 36, 39)]; w, r, n = .17 / .2745, .2745, 6; V, F, UV = [], [], []
    for i in range(n + 1): a = -math.pi / 2 + w * (i / n - .5); V += [(r * math.cos(a), r * math.sin(a), .748 + q * .0425) for q in (-1, 1)]
    for i in range(n): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)); UV.append([(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)])
    return netz([lathe('fass', P, [st], seg), meshob('schild', V, F, UV, [0] * n, [nr], smooth=True)], 'fass')
def regal_netz(g, L_=1.32, x0=.97, t=.60, H_=2.42, z1=.16, z2=1.24):
    """ein Regalfeld (zwei Fässer breit, zwei Böden) an der rechten Seite, Vorderkante bei x0"""
    k = M('regalkopf', '#8b9096', .35, metal=1.); B = Bau(); xs = (x0 + .025, x0 + t - .025)
    for x in xs:
        kasten(B, (.050, .050, H_), (x, 0, H_ / 2), g, .006, 2); kasten(B, (.11, .11, .012), (x, 0, .006), k, .003, 1); kasten(B, (.054, .054, .012), (x, 0, H_ + .006), k, .003, 1); [kasten(B, (.040, L_ / 2 - .025, .075), (x, q * (L_ / 4 + .0125), z - .0425), g, .006, 2) for z in (z1, z2) for q in (-1, 1)]; [kasten(B, (.034, L_ / 2 - .025, .040), (x, q * (L_ / 4 + .0125), H_ - .05), g, .005, 1) for q in (-1, 1)]
    [kasten(B, (t - .09, .045, .028), (x0 + t / 2, y, z - .016), k, .004, 1) for z in (z1, z2) for y in (-.46, -.20, .20, .46)]; kasten(B, (t - .1, .034, .034), (x0 + t / 2, 0, H_ - .05), g, .005, 1); return B.netz('regal')
def nummern_mat():
    k = neu('nummern'); i = k.N.new('ShaderNodeObjectInfo').outputs['Object Index']; u, v, _ = k.xyz(k.obj('UV')); c = k.N.new('ShaderNodeCombineXYZ'); k.L.new(k.rech('DIVIDE', k.rech('ADD', u, k.rech('MODULO', i, 20.)), 20.), c.inputs[0]); k.L.new(k.rech('SUBTRACT', 1., k.rech('DIVIDE', k.rech('SUBTRACT', k.rech('ADD', k.rech('FLOOR', k.rech('DIVIDE', i, 20.)), 1.), v), 20.)), c.inputs[1]); t = k.N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{D}/f_zahlen.png'); k.L.new(c.outputs[0], t.inputs[0]); return k.setz(farbe=t.outputs[0], rauh=.3, lack=.5)
def edelstahl_mat():
    k = neu('edelstahl'); z = k.objzuf(); n = k.rausch(k.abb(k.obj(), (1.6, 1.6, 95.)), 1.5, 5); g = k.rausch(k.obj(), 2.6, 4); return k.setz(farbe=k.misch(z, '#c9ced3', '#b0b5ba'), metall=1., rauh=k.rech('ADD', k.rech('MULTIPLY', n, .10), k.rech('MULTIPLY_ADD', g, .12, .06)), normal=k.hub(n, .06, .002))
def glut_mat(name, st):
    """leuchtet mit st mal dem Rot-Anteil der Objektfarbe (je Lampe animierbar), nur für Kamera und Spiegelungen: kein Rauschen"""
    k = neu(name); s = k.N.new('ShaderNodeSeparateColor'); k.L.new(k.N.new('ShaderNodeObjectInfo').outputs['Color'], s.inputs[0]); k.setz(farbe='#ece6d8', rauh=.3, glanz=.3, glut=(1., .72, .43)); lp = k.N.new('ShaderNodeLightPath'); sicht = k.rech('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']); k.L.new(k.rech('MULTIPLY', k.rech('MULTIPLY', s.outputs[0], st), sicht), k.b.inputs['Emission Strength']); return k.m
def lampe_netz(g):
    """Emailleleuchte an der Pendelstange, Unterkante des Schirms bei z = 0"""
    w, k, d = glut_mat('lampe_innen', 2.4), glut_mat('lampe_glas', 16.), M('lampe_dunkel', '#15181a', .5); P = [(.030, .205), (.052, .200), (.060, .165), (.095, .140), (.165, .100), (.222, .048), (.242, .008), (.243, 0), (.236, .001), (.216, .044), (.160, .092), (.092, .130), (.050, .140), (0, .142)]
    return netz([lathe('schirm', P, [g, w], 40, [0] * 7 + [1] * 6), lathe('glas', [(0, .012), (.026, .018), (.046, .036), (.052, .060), (.046, .084), (.030, .112), (.030, .138)], [k], 20), cyl('stange', .011, .46, (0, 0, .43), d, verts=12), cyl('kappe', .055, .035, (0, 0, .64), d, verts=24, bevel=.008), cyl('fassung', .036, .05, (0, 0, .215), d, verts=20, bevel=.006)], 'lampe')
def nassboden_mat():
    k = neu('nassboden'); o = k.obj(); a = k.rausch(o, .62, 4, .55); c = k.rausch(o, 3.1, 5, .6); f = k.rausch(o, 60., 4, .6); s = k.rech('MULTIPLY_ADD', c, .26, a); pf, fe = k.bereich(s, .60, .70), k.bereich(s, .48, .66); far = k.misch(fe, k.rampe(c, (.3, '#4b4640'), (.7, '#766f65')), k.rampe(c, (.3, '#1f1c1a'), (.7, '#3a3530')))
    k.setz(farbe=far, rauh=.62, lack=k.rech('MULTIPLY_ADD', fe, .45, .26), lackrauh=k.rech('SUBTRACT', .20, k.rech('MULTIPLY', pf, .17)), normal=k.hub(f, .4, .004, k.hub(c, .3, .02))); k.L.new(k.hub(k.rausch(o, 7., 2), .25, .003), k.b.inputs['Coat Normal']); return k.m
def fels_mat(name='stollenfels'):
    """oben Fels mit Spritzbeton, unten geschalter Betonsockel mit Fugen"""
    k = neu(name); o = k.obj(); z = k.xyz(o)[2]; y_ = k.xyz(o)[1]; so = k.bereich(z, 1.70, 1.64); a, c, f = k.rausch(o, .8, 5, .6), k.rausch(o, 4.5, 6, .62), k.rausch(o, 19., 5, .6); s = k.rausch(k.abb(o, (1.6, 1.6, .55)), 1.5, 5, .6, .4); m = k.rech('MULTIPLY_ADD', a, .55, k.rech('MULTIPLY', c, .45)); far = k.misch(k.bereich(s, .56, .72, 0, .42), k.rampe(m, (.34, '#38342f'), (.5, '#645d55'), (.66, '#8d857a')), '#2b2825'); fu = k.rech('ABSOLUTE', k.rech('SUBTRACT', k.rech('FRACT', k.rech('DIVIDE', y_, 1.2)), .5)); fg = k.bereich(fu, .490, .496); fl = k.rausch(o, 1.1, 5, .6); be = k.misch(k.bereich(fl, .35, .68), '#6d6a66', '#928e88'); be = k.misch(k.rech('MULTIPLY', k.bereich(z, .55, .0), k.bereich(c, .3, .6, .4, 1.)), be, '#35322e'); be = k.misch(k.rech('MULTIPLY', fg, .8), be, '#2a2826'); far = k.misch(so, far, be); gl = k.rech('SUBTRACT', 1., so); n1 = k.hub(c, k.rech('MULTIPLY_ADD', gl, .60, .08), .06); n2 = k.hub(f, k.rech('MULTIPLY_ADD', gl, .42, .10), .02, n1); return k.setz(farbe=far, rauh=k.misch(so, k.bereich(s, .54, .70, .86, .42), k.bereich(fl, .4, .7, .62, .40)), normal=k.hub(fg, k.rech('MULTIPLY', so, -.8), .01, n2))
def betonf_mat(name='betonf', c1='#77716a', c2='#a39c91', moos=0.):
    k = neu(name); o = k.obj(); a, f = k.rausch(o, 1.7, 5, .6), k.rausch(o, 42., 4, .6); s = k.rausch(k.abb(o, (3., 3., .4)), 1.6, 4); c = k.misch(k.bereich(s, .55, .72, 0, .55), k.rampe(a, (.32, c1), (.68, c2)), '#3d3832')
    if moos: c = k.misch(k.bereich(k.rausch(o, 1.9, 6, .62), .60 - .1 * moos, .70 - .1 * moos), c, '#46552a')
    return k.setz(farbe=c, rauh=k.bereich(s, .52, .7, .78, .40), normal=k.hub(f, .35, .006, k.hub(a, .4, .03)))
def stollendunst(ms, D0=85., c=(.40, .30, .205)):
    """entfernungsabhängiger warmer Schimmer nur im Stollen; brennt zwischen y > an und y > aus (animierbare Werte)"""
    g = bpy.data.node_groups.new('stollendunst', 'ShaderNodeTree'); [g.interface.new_socket('S', in_out=q, socket_type='NodeSocketShader') for q in ('INPUT', 'OUTPUT')]; k = Kn.__new__(Kn); k.nt, k.N, k.L = g, g.nodes, g.links; gi, go = k.N.new('NodeGroupInput'), k.N.new('NodeGroupOutput'); va, vb, vh = (k.N.new('ShaderNodeValue') for _ in range(3)); y = k.xyz(k.N.new('ShaderNodeNewGeometry').outputs['Position'])[1]; lp = k.N.new('ShaderNodeLightPath'); cd = k.N.new('ShaderNodeCameraData')
    w = lambda v: k.bereich(k.rech('SUBTRACT', y, v), -1.6, 1.6); an = w(va.outputs[0]); aus = k.rech('SUBTRACT', 1., w(vb.outputs[0])); f = k.rech('MULTIPLY', k.rech('SUBTRACT', 1., k.rech('EXPONENT', k.rech('DIVIDE', cd.outputs['View Distance'], -D0))), lp.outputs['Is Camera Ray']); em = k.N.new('ShaderNodeEmission'); em.inputs[0].default_value = c + (1.,); k.L.new(k.rech('MULTIPLY', k.rech('MULTIPLY', an, aus), vh.outputs[0]), em.inputs[1]); mx = k.N.new('ShaderNodeMixShader'); k.L.new(f, mx.inputs[0]); k.L.new(gi.outputs[0], mx.inputs[1]); k.L.new(em.outputs[0], mx.inputs[2]); 
    du = k.rech('MULTIPLY', k.bereich(k.rech('SUBTRACT', y, vb.outputs[0]), 4., 13.), lp.outputs['Is Camera Ray']); e0 = k.N.new('ShaderNodeEmission'); e0.inputs[0].default_value = (0, 0, 0, 1); e0.inputs[1].default_value = 0.; m2 = k.N.new('ShaderNodeMixShader'); k.L.new(du, m2.inputs[0]); k.L.new(mx.outputs[0], m2.inputs[1]); k.L.new(e0.outputs[0], m2.inputs[2]); k.L.new(m2.outputs[0], go.inputs[0])      # weit hinter der letzten brennenden Lampe: wirklich schwarz
    for m in ms: nt = m.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); q = o.inputs[0].links[0].from_socket; h = nt.nodes.new('ShaderNodeGroup'); h.node_tree = g; nt.links.new(q, h.inputs[0]); nt.links.new(h.outputs[0], o.inputs[0])
    return va.outputs[0], vb.outputs[0], vh.outputs[0]

# ---------- Tor ----------
TX, TY, TB, TR = 1.80, -.20, 1.79, 1.762      # Drehachse, Torebene, Flügelbreite, Bogenradius des Tors
def _torkontur(nb=30, spalt=.004):
    """Umriss des linken Flügels (geschlossen, x von −1.76 bis −spalt), gegen den Uhrzeigersinn von vorn"""
    a = [math.pi - i / nb * (math.pi / 2 - math.asin(spalt / TR)) for i in range(nb + 1)]; return [(-spalt, .03), (-spalt, ZC + math.sqrt(TR ** 2 - spalt ** 2))] + [(TR * math.cos(t), ZC + TR * math.sin(t)) for t in a[::-1][1:]] + [(-TR, .03)]
def torfluegel(m, me, q=-1):
    """Torflügel, Ursprung in der Drehachse (z = 0); q = −1 links, +1 rechts. Vorderseite −Y: aufgesetzter Rand, Querriegel, Nietreihen, lange Bänder, Drehstangenverschluss"""
    B = Bau(); K = _torkontur(); n = len(K); d = .045; X = lambda P: np.array(P, float) * (1, 1, 1) if q < 0 else np.array(P, float) * (-1, 1, 1); rel = lambda P: X(P) + (q * -TX * (1 if q < 0 else 1) * 0, 0, 0)
    def add(V, F, mt, gl=True): V = np.array(V, float); V[:, 0] += TX; F = np.asarray(F); V = V * (1, 1, 1) if q < 0 else V * (-1, 1, 1); B.add(V, F if q < 0 else F[:, ::-1], mt, gl)
    def teil(fn, *a, **k): b = Bau(); fn(b, *a, **k); [add(v, f.reshape(-1, g[0]), b.M[i[0]], bool(s[0])) for v, f, g, i, s in _einzeln(b)]
    # Blech
    f = [(x, -d / 2, z) for x, z in K]; r = [(x, d / 2, z) for x, z in K]; add(f, [list(range(n))[::-1]], m, False); add(r, [list(range(n))], m, False); add(f + r, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, False)
    # Rand: Flachstahl auf Vorder- und Rückseite entlang des Bogens
    cx, cz = -TR / 2, 1.6
    def innen(w): 
        ri = TR - w; a = [math.pi - i / 30 * (math.pi / 2 - math.asin((.004 + w) / ri)) for i in range(31)]; return [(-.004 - w, .03 + w), (-.004 - w, ZC + math.sqrt(ri ** 2 - (.004 + w) ** 2))] + [(ri * math.cos(t), ZC + ri * math.sin(t)) for t in a[::-1][1:]] + [(-ri, .03 + w)]
    I = innen(.11); J = innen(.004); U_ = innen(.106)
    for s, t in ((-1, .022), (1, .016)):
        y0, y1 = s * (d / 2 - .001), s * (d / 2 + t); L_ = [[(x, y0, z) for x, z in innen(.001)], [(x, y1 - s * .004, z) for x, z in innen(.001)], [(x, y1, z) for x, z in J], [(x, y1, z) for x, z in U_], [(x, y1 - s * .004, z) for x, z in I], [(x, y0, z) for x, z in I]]
        for i in range(5): F = [((j, (j + 1) % n, n + (j + 1) % n, n + j) if s < 0 else (j, n + j, n + (j + 1) % n, (j + 1) % n)) for j in range(n)]; add(L_[i] + L_[i + 1], F, m, False)
    hoch = lambda x: ZC + math.sqrt(max(0, (TR - .11) ** 2 - x * x))
    # Querriegel und Steher (vorn schmal, hinten kräftig)
    for z in (.72, 1.42, 2.12): teil(kasten, (TR - .225, .020, .085), (-(TR + .008) / 2, -d / 2 - .009, z), m, .004, 2); teil(kasten, (TR - .225, .05, .06), (-(TR + .008) / 2, d / 2 + .024, z), m, .006, 2)
    zz = 2.82; xe = -math.sqrt((TR - .11) ** 2 - (zz + .05 - ZC) ** 2); teil(kasten, (-xe - .114, .020, .085), ((xe - .114) / 2, -d / 2 - .009, zz), m, .004, 2); teil(kasten, (-xe - .114, .05, .06), ((xe - .114) / 2, d / 2 + .024, zz), m, .006, 2)
    for x in (-.62, -1.18): h = hoch(x) - .006; teil(kasten, (.05, .012, h - .14), (x, -d / 2 - .005, (h + .14) / 2), m, .003, 1); teil(kasten, (.06, .05, h - .14), (x, d / 2 + .022, (h + .14) / 2), m, .006, 1)
    # Nieten
    kn = lambda x, z, r=.0105, y=-d / 2 - .021: teil(dreh, [(r, 0), (r * .92, r * .35), (r * .62, r * .62), (r * .25, r * .74), (0, r * .76)], m, (x, y, z), 10, rot3(math.pi / 2))
    for i in range(24): z = .10 + i * (ZC - .10) / 16.5; (z < ZC + 1.55) and [kn(x, z) for x in (-.058, -TR + .055) if x > -1 or z < ZC]
    [kn((TR - .055) * math.cos(math.pi - a), ZC + (TR - .055) * math.sin(math.pi - a)) for a in np.arange(.045, math.pi / 2 - .06, .0735)]; [kn(-.17 - i * .125, .085) for i in range(12)]
    # lange Bänder zur Drehachse, Kloben
    for z in (.42, 1.77): teil(kasten, (1.28, .018, .11), (-1.18, -d / 2 - .030, z), me, .005, 2); teil(dreh, [(0, -.010), (.055, -.010), (.062, 0), (.055, .010), (0, .010)], me, (-.54, -d / 2 - .030, z), 24, rot3(math.pi / 2)); [teil(dreh, [(.016, 0), (.015, .006), (.008, .011), (0, .012)], me, (x, -d / 2 - .038, z), 12, rot3(math.pi / 2)) for x in (-.54, -.80, -1.05, -1.30, -1.55)]; teil(zylinder, (-TX, 0, z - .085), (-TX, 0, z + .085), .032, me, 18, .005); teil(kasten, (.060, .03, .11), (-TX + .030, -d / 2 - .012, z), me, .004, 1)
    # Drehstangenverschluss am Schlag
    x = -.20; teil(zylinder, (x, -d / 2 - .052, .06), (x, -d / 2 - .052, 3.40), .0165, me, 14); [teil(kasten, (.10, .034, .055), (x, -d / 2 - .034, z), me, .006, 1) for z in (.20, .95, 1.90, 2.60, 3.26)]; teil(kasten, (.030, .022, .34), (x - .005, -d / 2 - .082, 1.22), me, .008, 2); teil(kasten, (.05, .05, .05), (x, -d / 2 - .062, 1.38), me, .008, 2)
    if q > 0: teil(kasten, (.085, .014, 3.55), (-.001, -d / 2 - .029, 1.86), m, .004, 1)      # Schlagleiste deckt den Mittelspalt
    return B.netz('torfluegel')
def _einzeln(b):
    """zerlegt einen Bau wieder in seine Teile (gleiche Eckenzahl je Teil)"""
    n = 0
    for V, L_, G, I, S in zip(b.V, b.L, b.G, b.I, b.S): yield V, L_ - n, G, I, S; n += len(V)
def torrahmen(m, me):
    """Stahlrahmen zwischen Tor und Stein mit Klobenhaltern"""
    B = Bau(); a = np.linspace(0, math.pi, 49); pr = [(RO - .012, -.04), (RO - .012, -.165), (RO + .055, -.165), (RO + .055, -.150), (RO + .075, -.150), (RO + .075, -.04)]; W = lambda r: [(r, 0.)] + [(r * math.cos(t), ZC + r * math.sin(t)) for t in a] + [(-r, 0.)]; R_ = [np.array([(x, y, z) for x, z in W(r)]) for r, y in pr]; n = len(R_[0])
    for i in range(5): F = np.stack([np.arange(n - 1), np.arange(1, n), n + np.arange(1, n), n + np.arange(n - 1)], 1); B.add(np.concatenate([R_[i], R_[i + 1]]), F, m, False)
    for q in (-1, 1): [(kasten(B, (.10, .10, .075), (q * (TX + .045), -.135, z + e), me, .006, 2), zylinder(B, (q * TX, TY, z + e - .037), (q * TX, TY, z + e + .037), .032, me, 18, .004)) for z in (.42, 1.77) for e in (-.13, .13)]
    return B.objekt('torrahmen')

# ---------- Hauptfigur p0 mit starren, weich geführten Armteilen ----------
def _starr(A, B):
    a, b = A.mean(0), B.mean(0); U, S, Vt = np.linalg.svd((A - a).T @ (B - b)); d = np.sign(np.linalg.det(Vt.T @ U.T)); R = Vt.T @ np.diag([1, 1, d]) @ U.T; return R, b - R @ a
class Armkette:
    """Oberarm und Unterarm (mit Bündchen) der hebenden Seite als starre Teile; Drehungen der Lagen f0 … f7 als glatte Kurve, Gelenke bleiben geschlossen (Figurenkoordinaten)"""
    OA, UA, ALLE = (2279, 2502), (1992, 2249), (1799, 2502); S0, E0, H0 = np.array([.190, 0., 1.395]), np.array([.217, .012, 1.096]), np.array([.2185, -.006, .845])
    def __init__(s):
        from scipy.spatial.transform import Rotation as Ro, RotationSpline
        from scipy.interpolate import CubicSpline
        P = [punkte('p0', f'f{k}') for k in range(8)]; b = P[0]; q = lambda i, j: [_starr(b[i:j], p[i:j]) for p in P]; ru, oa, ua = q(2502, 3548), q(*s.OA), q(*s.UA); s.sch = CubicSpline(range(8), [R @ s.S0 + t for R, t in ru]); s.roa = RotationSpline(range(8), Ro.from_matrix([R for R, _ in oa])); s.rua = RotationSpline(range(8), Ro.from_matrix([R for R, _ in ua])); s.b = b
    def __call__(s, u):
        """(Drehung, Verschiebung) von Oberarm und Unterarm, dazu Schulter, Ellbogen, Handgelenk"""
        u = max(0., min(7., u)); S = s.sch(u); A, B = s.roa(u).as_matrix(), s.rua(u).as_matrix(); ta = S - A @ s.S0; E = A @ s.E0 + ta; tb = E - B @ s.E0; return (A, ta), (B, tb), S, E, B @ s.H0 + tb
def teilnetz(wer, lage, maske, name):
    """Teil einer Figur (Punktmaske) als eigenes Netz samt Farben"""
    F, c, _, _ = _daten(wer); P = punkte(wer, lage); ix = np.where(maske)[0]; neu_ = -np.ones(len(P), int); neu_[ix] = np.arange(len(ix)); f = F[maske[F].all(1)]; B = Bau(); m = _mat(); B.add(P[ix], neu_[f], m); me = B.netz(name); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([c[ix], np.ones((len(ix), 1))], 1).astype(np.float32).ravel()); return me, ix

def himmelsblende(y=.54):
    """Karte im Portal, nur für Spiegelungen sichtbar: solange die Kamera im Stollen ist, spiegeln die Fässer keine blauen Streifen vom Himmel draußen; Deckkraft am zurückgegebenen Wert"""
    m = bpy.data.materials.new('himmelsblende'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o, v, t, e, x = [N.new('ShaderNode' + q) for q in ('OutputMaterial', 'Value', 'BsdfTransparent', 'BsdfDiffuse', 'MixShader')]; e.inputs[0].default_value = (0, 0, 0, 1); L.new(v.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    B = Bau(); B.add([(-2.3, y, -.1), (2.3, y, -.1), (2.3, y, 4.3), (-2.3, y, 4.3)], [(0, 1, 2, 3)], m, False); k = B.objekt('himmelsblende'); k.visible_camera = k.visible_diffuse = k.visible_shadow = k.visible_transmission = False; return v.outputs[0]
def dunst_f(su, D0=150., ab=20., c1=(.20, .24, .32), c2=(1.35, .72, .30), aus=()):
    """entfernungsabhängiger Dunst wie krlib.dunst, beginnt aber erst ab m vor der Kamera (die Nähe bleibt klar und tief)"""
    g = bpy.data.node_groups.new('dunst_f', 'ShaderNodeTree'); [g.interface.new_socket('S', in_out=q, socket_type='NodeSocketShader') for q in ('INPUT', 'OUTPUT')]; k = Kn.__new__(Kn); k.nt, k.N, k.L = g, g.nodes, g.links; gi, go = k.N.new('NodeGroupInput'), k.N.new('NodeGroupOutput'); d = k.rech('MAXIMUM', k.rech('SUBTRACT', k.N.new('ShaderNodeCameraData').outputs['View Distance'], ab), 0.); f = k.rech('MULTIPLY', k.rech('SUBTRACT', 1., k.rech('EXPONENT', k.rech('DIVIDE', d, -D0))), k.N.new('ShaderNodeLightPath').outputs['Is Camera Ray'])
    dt = k.N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; k.L.new(k.N.new('ShaderNodeNewGeometry').outputs['Incoming'], dt.inputs[0]); dt.inputs[1].default_value = -su; em = k.N.new('ShaderNodeEmission'); k.L.new(k.rampe(dt.outputs['Value'], (.45, c1), (1., c2)), em.inputs[0]); mx = k.N.new('ShaderNodeMixShader'); k.L.new(f, mx.inputs[0]); k.L.new(gi.outputs[0], mx.inputs[1]); k.L.new(em.outputs[0], mx.inputs[2]); k.L.new(mx.outputs[0], go.inputs[0])
    for m in bpy.data.materials:
        if m.name in aus or not m.use_nodes: continue
        nt = m.node_tree; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if o is None or not o.inputs[0].links: continue
        q = o.inputs[0].links[0].from_socket; h = nt.nodes.new('ShaderNodeGroup'); h.node_tree = g; nt.links.new(q, h.inputs[0]); nt.links.new(h.outputs[0], o.inputs[0])

# ---------- Figuren: Stoff, Haar, Haut ----------
def figur_mat():
    """ersetzt das einfache Figurenmaterial: Stoff mit Falten und Webstruktur, Haar mit Strähnen, Haut; Struktur klebt an der Ruhelage"""
    k = neu('figur'); far = k.attr('Col').outputs['Color']; r = k.attr('ruhe').outputs['Vector']; z = k.N.new('ShaderNodeSeparateColor'); k.L.new(k.attr('art').outputs['Color'], z.inputs[0]); ha, hu, sc = z.outputs
    st = k.rausch(k.abb(r, (1., 1., .045)), 210., 3, .6); st2 = k.rausch(k.abb(r, (1., 1., .10)), 46., 3, .55, .4); haar = k.misch(k.bereich(st2, .32, .68), k.misch(.45, far, (.012, .008, .006)), k.misch(.22, far, (.55, .36, .20)))
    gro = k.rausch(r, 4.2, 4, .55); stoff = k.misch(k.bereich(gro, .30, .72, .0, .30), far, k.misch(1., far, (.55, .53, .52), 'MULTIPLY')); we = k.rausch(k.abb(r, (1., 1., .35)), 560., 2); stoff = k.misch(k.bereich(we, .35, .65, 0., .22), stoff, k.misch(.35, far, (.9, .88, .85)))
    c = k.misch(ha, k.misch(hu, stoff, far), haar); fa = k.rausch(k.abb(r, (1., 1., .62), rot=(.0, .35, .3)), 7.5, 3, .5, 1.6); fa2 = k.rausch(k.abb(r, (1., 1., .8)), 19., 2, .5, .8); f = k.rech('MULTIPLY_ADD', fa2, .35, fa); ks = k.rech('SUBTRACT', 1., k.rech('MAXIMUM', k.rech('MAXIMUM', ha, hu), sc)); n = k.hub(f, k.rech('MULTIPLY', ks, .62), .030); n = k.hub(we, k.rech('MULTIPLY', ks, .30), .0012, n); n = k.hub(k.rech('MULTIPLY_ADD', st, .5, st2), k.rech('MULTIPLY', ha, .85), .006, n)
    k.setz(farbe=c, rauh=k.rech('ADD', k.rech('MULTIPLY_ADD', ha, -.40, .84), k.rech('MULTIPLY_ADD', hu, -.32, k.rech('MULTIPLY', sc, -.35))), normal=n, flaum=k.rech('MULTIPLY', ks, .35)); k.b.inputs['Sheen Roughness'].default_value = .5; return k.m
_ART = {}
def _arten(wer):
    """je Eckpunkt: Haar, Haut, Schuh (aus Lage und Farbe der zusammenhängenden Teile)"""
    if wer in _ART: return _ART[wer]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    F, c, _, _ = _daten(wer); P = punkte(wer, 'steht'); n = len(P); i = np.concatenate([F[:, 0], F[:, 1]]); j = np.concatenate([F[:, 1], F[:, 2]]); _, L_ = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), False); H_ = P[:, 2].max(); A = np.zeros((n, 4), np.float32); A[:, 3] = 1; haut = c[0]
    for k in range(L_.max() + 1):
        m = L_ == k; q = P[m]; f = c[m].mean(0)
        if np.abs(f - haut).max() < .02: A[m, 1] = 1
        elif q[:, 2].max() < .13 * H_ / 1.76: A[m, 2] = 1
        elif q[:, 2].max() > .93 * H_ and q[:, 2].min() > .70 * H_ or (q[:, 2].min() > .70 * H_ and q[:, 2].max() > .90 * H_ and m.sum() > 150): A[m, 0] = 1
    _ART[wer] = A; return A
def einkleiden(me, wer, ix=None):
    """Ruhelage und Teilart als Eckpunktdaten an ein Figurennetz hängen"""
    if me.attributes.get('ruhe'): return me
    P = punkte(wer, 'steht').astype(np.float32); A = _arten(wer)
    if ix is not None: P, A = P[ix], A[ix]
    a = me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', P.ravel()); a = me.color_attributes.new('art', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', A.ravel()); return me

# ---------- Hand mit Spitzgriff (glatte Vereinigung von Kapseln, daraus eine Oberfläche) ----------
W_REL = np.array([-.106, -.036, -.066])                # Handgelenk relativ zum Griffpunkt (x nach rechts, y vom Betrachter weg, z nach oben)
def _kaps(P, a, b, ra, rb): a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def _smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def _netzflaeche(D_, o, h):
    """Oberfläche eines Abstandsfelds (surface nets)"""
    nx, ny, nz = D_.shape; I = D_ < 0; c = np.zeros((nx - 1, ny - 1, nz - 1), int); K = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; sl = lambda i, j, k: (slice(i, nx - 1 + i), slice(j, ny - 1 + j), slice(k, nz - 1 + k)); [np.add(c, I[sl(*q)], out=c) for q in K]; Z_ = (c > 0) & (c < 8); ix = np.argwhere(Z_); S, N_ = np.zeros((len(ix), 3)), np.zeros(len(ix))
    for a in K:
        for ax in range(3):
            if a[ax]: continue
            b = list(a); b[ax] = 1; da, db = D_[tuple((ix + a).T)], D_[tuple((ix + b).T)]; m = (da < 0) != (db < 0); t = da[m] / (da[m] - db[m]); q = np.tile(np.array(a, float), (m.sum(), 1)); q[:, ax] = t; S[m] += q; N_[m] += 1
    V = (ix + S / N_[:, None]) * h + o; nr = -np.ones(Z_.shape, int); nr[tuple(ix.T)] = np.arange(len(ix)); F = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[ax] = slice(0, -1); s1[ax] = slice(1, None); m = I[tuple(s0)] != I[tuple(s1)]; e = np.argwhere(m); e = e[(e[:, u] > 0) & (e[:, v] > 0) & (e[:, u] < D_.shape[u] - 1) & (e[:, v] < D_.shape[v] - 1)]; g = lambda du, dv: nr[tuple((e - np.eye(3, dtype=int)[u] * du - np.eye(3, dtype=int)[v] * dv).T)]; q = np.stack([g(0, 0), g(1, 0), g(1, 1), g(0, 1)], 1); inn = I[tuple(e.T)]; F.append(np.where(inn[:, None], q, q[:, ::-1]))
    return V, np.concatenate(F)
def _hand_rechnen(h, W, A, q):
    ti = A([.003, .0079, .001]); di = q(ti, .021, (-.50, .34, .80)); pi_ = q(di, .024, (-.86, .20, .46)); mi = q(pi_, .042, (-.70, -.22, -.66)); td = A([-.0015, -.0090, -.0005]); ip = q(td, .027, (-.84, -.30, -.45)); mt = q(ip, .032, (-.70, -.06, -.70)); cm = q(mt, .042, (-.62, -.10, -.78)); fin = [[(mi, .0112), (pi_, .0092), (di, .0082), (ti, .0076)]]
    for i, (dx, dy, dz, l, a1, a2) in enumerate(((-.004, .0205, .001, 1.10, 0., 0.), (-.010, .0395, -.007, 1.02, .05, .10), (-.020, .0560, -.020, .82, .10, .20))): m0 = mi + (dx, dy, dz); p1 = q(m0, .044 * l, (.42 + a1, .10, .90 - a1)); p2 = q(p1, .027 * l, (.90, .02, .42 - a2)); p3 = q(p2, .021 * l, (.96, -.05, -.22 - a2)); r = 1. if i < 2 else .86; fin.append([(m0, .0110 * r), (p1, .0091 * r), (p2, .0081 * r), (p3, .0073 * r)])
    daum = [(cm, .0165), (mt, .0128), (ip, .0106), (td, .0096)]; un = A([-.02, -.456, -.888]); lo = A([-.150, -.075, -.125]); hi = A([.040, .095, .085]); n = np.ceil((hi - lo) / h).astype(int); G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1)
    P = _kaps(G, W, mi, .0165, .0120)
    for x in fin[1:]: P = _smin(P, _kaps(G, W + (0, .008, 0), x[0][0], .0165, .0112), .010)
    P = _smin(P, _kaps(G, W, W + .06 * un, .0215, .0235), .016); P = _smin(P, _kaps(G, cm, mt, .0175, .0130), .014); D_ = None
    for j, x in enumerate(fin + [daum]):
        d = _kaps(G, x[0][0], x[1][0], x[0][1], x[1][1]); d = _smin(d, _kaps(G, x[1][0], x[2][0], x[1][1], x[2][1]), .0035); d = _smin(d, _kaps(G, x[2][0], x[3][0], x[2][1], x[3][1]), .0030)
        if j == 0: d = np.maximum(d, -(G[..., 1] - .0007))
        if j == 4:      # Daumennagel und flache Kuppe am Film
            e = (td - ip) / np.linalg.norm(td - ip); o = td - .0088 * A([0, 1., 0]) + .0012 * e; L_ = G - o; ax = L_ @ e; nn = A([0, -1., 0]) - (A([0, -1., 0]) @ e) * e; nn /= np.linalg.norm(nn); qu = np.cross(e, nn); y, z_ = L_ @ qu, L_ @ nn; d = np.minimum(d, np.maximum((np.sqrt((ax / .0078) ** 2 + (y / .0060) ** 2 + 1e-9) - 1) * .0055, np.abs(z_ + 30. * y * y + .0004) - .0008)); d = np.maximum(d, G[..., 1] + .0007); na = (o, e, qu, nn)
        d = _smin(d, P, .0085 if j < 4 else .010); D_ = d if D_ is None else np.minimum(D_, d)
    V, F = _netzflaeche(D_, lo, h); keep = V @ un < (W + .056 * un) @ un; F = F[keep[F].all(1)]; us = np.unique(F); ne = -np.ones(len(V), int); ne[us] = np.arange(len(us)); V, F = V[us], ne[F]
    for _ in range(3):      # leichte Glättung gegen Gittertreppen
        S = np.zeros_like(V); c = np.zeros(len(V)); [(np.add.at(S, F[:, i], V[F[:, (i + 1) % 4]] + V[F[:, (i + 3) % 4]]), np.add.at(c, F[:, i], 2)) for i in range(4)]; V = V + .5 * (S / c[:, None] - V)
    V[:, 1] = np.where((np.abs(V[:, 1]) < .0008) & (np.abs(V[:, 0]) < .02), np.sign(V[:, 1]) * .0008, V[:, 1]); o, e, qu, nn = na; L_ = V - o; nag = ((L_ @ e / .0076) ** 2 + (L_ @ qu / .0058) ** 2 < 1) & (L_ @ nn > -.0024); kn = np.min([np.linalg.norm(V - x[i][0], axis=1) / x[i][1] for x in fin + [daum] for i in (1, 3)], 0); rot_ = np.clip(1.5 - kn, 0, 1); hf = (A([239, 205, 177]) / 255) ** 2; c = hf * (1 - .5 * rot_[:, None]) + .5 * rot_[:, None] * hf * (1.03, .72, .66); c[nag] = hf * (1.04, .84, .80)
    return V, F, c, nag
def hand_netz(name='f_hand', h=.0016):
    """linke Hand von hinten gesehen: Daumen vor dem Film, Zeigefinger dahinter, die übrigen Finger locker gebeugt; Ursprung im Griffpunkt, Achsen wie die Welt bei gehobenem Arm"""
    f = f'{D}/f_netze/hand_{int(h * 1e5)}_a.npz'; W = W_REL; A = np.array; q = lambda p, l, d: A(p) + l * A(d) / np.linalg.norm(d)
    if os.path.exists(f): z = np.load(f); V, F, c, nag = z['V'].astype(float), z['F'], z['c'], z['nag']
    else: V, F, c, nag = _hand_rechnen(h, W, A, q); os.makedirs(f'{D}/f_netze', exist_ok=True); sichern(f, V=V.astype(np.float32), F=F.astype(np.int32), c=c.astype(np.float32), nag=nag)
    m = M('hand', '#ffffff', .50); k = Kn(m)
    if not any(l.to_socket.name == 'Base Color' for l in k.L): k.L.new(k.attr('Col').outputs['Color'], k.b.inputs['Base Color']); k.b.inputs['Subsurface Weight'].default_value = .18; k.b.inputs['Subsurface Radius'].default_value = (.010, .004, .002); k.b.inputs['Subsurface Scale'].default_value = 1.; o_ = k.obj(); k.L.new(k.hub(k.rausch(o_, 900., 3), .12, .0006), k.b.inputs['Normal']); k.L.new(k.rech('MULTIPLY_ADD', k.attr('Nagel').outputs['Fac'], -.28, .52), k.b.inputs['Roughness'])
    B = Bau(); B.add(V, F, m); me = B.netz(name); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel()); a = me.attributes.new('Nagel', 'FLOAT', 'POINT'); a.data.foreach_set('value', nag.astype(np.float32)); return me

# ---------- Film ----------
FW, FBB, FBH, FLU, FO, FU = .058, .040, .040 * 16 / 9, .005, .045, .020; FLA = FO + 5 * FBH + 4 * FLU + FU      # Streifenbreite, Bildfeld, Steg, Vorlauf, Nachlauf, Länge
def film_netz(m, mb, mt):
    """senkrechter Filmstreifen (Oberkante z = 0, Vorderseite −Y): echte Perforation links und rechts, fünf Bildfelder im Hochformat, Randnummern"""
    B = Bau(); n = 56; dz = FLA / n; xi, xa = .0208, .0279; cx, w, h_, r = .02435, .0047, .0036, .0011; K = []; U_ = []
    for i in range(24):      # Zellenrand (mit Ecken) und Lochrand in gleicher Reihenfolge
        s_, t = divmod(i, 6); t = t / 6; e = [(-1 + 2 * t, -1), (1, -1 + 2 * t), (1 - 2 * t, 1), (-1, 1 - 2 * t)][s_]; K.append(((xi + xa) / 2 + e[0] * (xa - xi) / 2, e[1] * dz / 2)); a = math.atan2(e[1], e[0]); x, z = math.cos(a), math.sin(a); f = 1 / max(abs(x), abs(z)); x, z = x * f * w / 2, z * f * h_ / 2; gx, gz = max(abs(x) - (w / 2 - r), 0), max(abs(z) - (h_ / 2 - r), 0)
        if gx > 0 and gz > 0: q = r / math.hypot(gx, gz); x, z = math.copysign(w / 2 - r + gx * q, x), math.copysign(h_ / 2 - r + gz * q, z)
        U_.append((cx + x, z))
    ring = np.array([(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)])
    for j in range(n):
        zc = -dz * (j + .5); quad = lambda x0, x1: B.add([(x0, 0, zc - dz / 2), (x1, 0, zc - dz / 2), (x1, 0, zc + dz / 2), (x0, 0, zc + dz / 2)], [(0, 1, 2, 3)], m, False); quad(-xi, xi); quad(xa, FW / 2); quad(-FW / 2, -xa)
        for q in (1, -1): V = [(q * x, 0, zc + z) for x, z in K + U_]; B.add(V, ring if q > 0 else ring[:, ::-1], m, False)
    UV = {}
    for i in range(5):
        z0 = -(FO + i * (FBH + FLU)); k = 8; V = [(x * FBB / 2, -.00012, z0 - FBH * j / k) for j in range(k + 1) for x in (-1, 1)]; UV[len(B.G)] = [[(0, 1 - (j + 1) / k), (1, 1 - (j + 1) / k), (1, 1 - j / k), (0, 1 - j / k)] for j in range(k)]; B.add(V, [(2 * j + 2, 2 * j + 3, 2 * j + 1, 2 * j) for j in range(k)], mb[i], False)
        UV[len(B.G)] = [[(0, 1 - j / k), (1, 1 - j / k), (1, 1 - (j + 1) / k), (0, 1 - (j + 1) / k)] for j in range(k)]; B.add([(x, -y, z) for x, y, z in V], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(k)], mb[i], False)
        zt = z0 - FBH - .0025; UV[len(B.G)] = [[(0, 1 - (i + 1) / 5), (1, 1 - (i + 1) / 5), (1, 1 - i / 5), (0, 1 - i / 5)]]; B.add([(-.020, -.0001, zt - .0017), (.0074, -.0001, zt - .0017), (.0074, -.0001, zt + .0017), (-.020, -.0001, zt + .0017)], [(0, 1, 2, 3)], mt, False)
    ul = np.zeros((sum(len(q) for q in B.L), 2), np.float32); p = 0
    for i, l in enumerate(B.L):
        if i in UV: ul[p:p + len(l)] = np.array(UV[i]).reshape(-1, 2)
        p += len(l)
    me = B.netz('film'); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', ul.ravel()); return me
def film_biegung(z):
    """Durchbiegung des Streifens nach hinten (m) in Abhängigkeit von der Höhe z unter der Oberkante, bei Formschlüssel 1"""
    q = np.clip(-np.asarray(z, float) / FLA, 0, 1); return .075 * q ** 2.2 + .010 * np.sin(q * 5.2)
def film_basis_mat():
    """fast schwarzer, bernsteinfarben durchscheinender Schichtträger mit weichem Glanz"""
    k = neu('filmbasis'); k.setz(farbe=(.016, .012, .010), rauh=.24, glanz=.5); t = k.N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.115, .062, .034, 1); mx = k.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .72; k.L.new(k.b.outputs[0], mx.inputs[1]); k.L.new(t.outputs[0], mx.inputs[2]); k.L.new(mx.outputs[0], k.out.inputs[0]); return k.m
def filmbild_mat(name, img, grund=.03):
    """Bild im Durchlicht: leuchtet nur für Kamera und Spiegelungen, ohne Glanz davor; Stärke am zurückgegebenen Knoten"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o, t, e, v = N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeTexImage'), N.new('ShaderNodeEmission'), N.new('ShaderNodeValue'); t.image = img; t.extension = 'EXTEND'; t.interpolation = 'Linear'; v.outputs[0].default_value = grund; L.new(t.outputs[0], e.inputs[0]); L.new(v.outputs[0], e.inputs[1]); L.new(e.outputs[0], o.inputs[0]); return m, v.outputs[0]
def randnummern():
    """Tafel mit fünf Zeilen Randbeschriftung (bernsteinfarben auf Schwarz)"""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1096, 136; im = Image.new('RGB', (W, H * 5)); d = ImageDraw.Draw(im); f = ImageFont.truetype(f'{D}/{BC}', 124)
    for i in range(5): y = H * i + H / 2; d.polygon([(8, y - 40), (8, y + 40), (66, y)], fill=(255, 255, 255)); d.text((104, y - 2), str(i + 1), font=f, fill=(255, 255, 255), anchor='lm'); d.text((330, y - 2), 'SICHERUNGSFILM  2165', font=f, fill=(255, 255, 255), anchor='lm')
    return np.asarray(im).astype(np.float32) / 255
def agx_umkehren(B_, szene, n=14):
    """Szenenwerte, die nach der Ansichtsumwandlung (AgX samt Belichtung) wieder genau das Bild B_ (0 … 1, Zeile 0 oben) ergeben"""
    h, w, _ = B_.shape; tmp = f'{D}/f_netze/agx_{os.getpid()}.png'; os.makedirs(f'{D}/f_netze', exist_ok=True); r = szene.render.image_settings; alt = (r.file_format, r.color_mode, r.color_depth); r.file_format, r.color_mode, r.color_depth = 'PNG', 'RGB', '16'; im = bpy.data.images.new('agx', w, h, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; aus = bpy.data.images.new('agx2', 8, 8); lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4); Y = np.clip(lin(B_), 2e-4, .985); X = np.clip(.18 * (Y / .18) ** 1.0, 1e-4, 8.); P = np.ones((h, w, 4), np.float32)
    def vor(X): P[..., :3] = X[::-1]; im.pixels.foreach_set(P.ravel()); im.update(); im.save_render(tmp, scene=szene); q = bpy.data.images.load(tmp, check_existing=False); q.colorspace_settings.name = 'Non-Color'; a = np.zeros(w * h * 4, np.float32); q.pixels.foreach_get(a); bpy.data.images.remove(q); return np.clip(lin(a.reshape(h, w, 4)[::-1, :, :3]), 1e-5, 1.)
    for i in range(n): Z_ = vor(X); X = np.clip(X * np.clip((Y / (1.02 - Y)) / (Z_ / (1.02 - Z_)), .25, 4.) ** .85, 1e-5, 30.)
    e = np.abs(np.sqrt(vor(X)) - np.sqrt(Y)); r.file_format, r.color_mode, r.color_depth = alt; bpy.data.images.remove(im); bpy.data.images.remove(aus); os.remove(tmp); return X.astype(np.float32), float(e.mean()), float(np.percentile(e, 99))

# ---------- Tafel mit dem Schutzzeichen für Kulturgut ----------
SCHILDE = ((-.155, .175), (.155, .175), (0., -.205))      # Haager Konvention 1954, Art. 16/17: dreifach im Dreieck, ein Schild UNTEN. Regie-Fassung (eins oben): ((0., .205), (-.155, -.175), (.155, -.175))
def tafel(z=4.885, y=-.045, a=.118):
    """Steintafel mit drei blau-weißen Emailleschilden (blaues Quadrat auf der Spitze, darüber blaues Dreieck, seitlich weiß)"""
    B = Bau(); p = stein_mat('tafelstein', ('#6f6a60', '#7a7468'), .15); bl, we, sr = mat('emailblau', '#123f9a', .22, coat=.6, noise=.04, nscale=8), mat('emailweiss', '#e9e7df', .25, coat=.6, noise=.03, nscale=8), mat('tafelschraube', '#77797a', .35, metal=1.); kasten(B, (.80, .075, .92), (0, y, z), p, .018, 3)
    for sx, sz in SCHILDE:
        q = lambda P, y0, y1, m: (B.add([(sx + x, y1, z + sz + v) for x, v in P] , [list(range(len(P)))], m, False), B.add([(sx + x, y0, z + sz + v) for x, v in P] + [(sx + x, y1, z + sz + v) for x, v in P], [(i, (i + 1) % len(P), len(P) + (i + 1) % len(P), len(P) + i) for i in range(len(P))], m, False)); o = -a / 2; yf = y - .0375; b = a * 1.055; q([(0, -b * 1.03 + o), (b, .004 + o), (b, 2 * a + .055 * a + o), (-b, 2 * a + .055 * a + o), (-b, .004 + o)], yf, yf - .012, we); e = .985
        q([(0, -a * e + o), (a * e, 0 + o), (0, a * e + o), (-a * e, 0 + o)], yf - .011, yf - .0145, bl); q([(0, a * (2 - e) + o), (a * e, 2 * a + o), (-a * e, 2 * a + o)], yf - .011, yf - .0145, bl)
    for x in (-1, 1):
        for v in (-1, 1): dreh(B, [(.016, 0), (.014, .006), (.006, .009), (0, .009)], sr, (x * .355, y - .0375, z + v * .415), 14, rot3(math.pi / 2))
    return B.objekt('tafel')

# ---------- Bank, Kabel, Kleinteile ----------
def bank(loc, rz, L_=1.30):
    B = Bau(); h = neu('bankholz'); o = h.obj(); f = h.rausch(h.abb(o, (.8, 14., 14.)), 6., 5, .6, .3); h.setz(farbe=h.misch(h.zuf(), h.rampe(f, (.3, '#4a3a2a'), (.7, '#8b7355')), h.rampe(f, (.3, '#57483a'), (.7, '#9a876c'))), rauh=.62, normal=h.hub(f, .4, .004)); be = betonf_mat('bankfuss', moos=.6); me = M('bankeisen', '#24282a', .5, metal=.6)
    for x in (-L_ / 2 + .18, L_ / 2 - .18): kasten(B, (.10, .40, .40), (x, 0, .20), be, .015, 2); kasten(B, (.045, .035, .52), (x, .215, .62), me, .006, 2, rot3(-.16))
    for i in range(4): kasten(B, (L_, .088, .038), (0, -.155 + .100 * i, .42), h.m, .008, 2)
    for i in range(2): kasten(B, (L_, .030, .105), (0, .205 + .022 * i, .62 + .135 * i), h.m, .008, 2, rot3(-.16))
    [zylinder(B, (x, -.155 + .100 * i, .438), (x, -.155 + .100 * i, .441), .008, me, 10) for x in (-L_ / 2 + .18, L_ / 2 - .18) for i in range(4)]; ob = B.objekt('bank'); ob.location = loc; ob.rotation_euler.z = rz; return ob
def leitungen(y0, y1, g):
    """Kabelwannen mit Kabeln links und rechts, Rinne am Boden, Rohrschellen"""
    B = Bau(); k = M('kabelschwarz', '#17191b', .45); k2 = M('kabelgrau', '#6f7376', .5); z = M('zink', '#9aa0a4', .38, metal=1.); leitungen.mats = [k, k2, z]; R_ = np.random.default_rng(3)
    for q in (-1, 1):
        x0 = 1.79; zb = 2.52; kasten(B, (.20, y1 - y0, .006), (q * x0, (y0 + y1) / 2, zb), z, .002, 1); [kasten(B, (.006, y1 - y0, .055), (q * (x0 + d), (y0 + y1) / 2, zb + .027), z, .002, 1) for d in (-.10, .10)]
        for i, (d, r, m) in enumerate(((-.065, .016, k), (-.028, .013, k), (.010, .019, k2), (.055, .015, k))): Y = np.linspace(y0 + .02, y1, 70); rohrzug(B, np.stack([q * (x0 + d) + .006 * np.sin(Y * 1.3 + i * 2), Y, zb + .004 + r + .002 * np.sin(Y * 2.1 + i)], 1), r, m, 8)
        for y in np.arange(y0 + .6, y1, 1.2): kasten(B, (.26, .04, .03), (q * (x0 + .02), y, zb - .017), g, .004, 1); kasten(B, (.03, .04, .20), (q * (x0 + .135), y, zb - .10), g, .004, 1)
        kasten(B, (.16, y1 - y0, .012), (q * 1.80, (y0 + y1) / 2, .004), z, .003, 1); [kasten(B, (.13, .014, .006), (q * 1.80, y, .012), k, .001, 1) for y in np.arange(y0 + .1, min(y1, 12), .10)]
    return B.objekt('leitungen')

# ---------- Gepäck ----------
def rucksack(c1='#7b3b2a', c2='#5d2c20', s=1., hoehe_=.44):
    """Rucksack in Figurenkoordinaten (Rücken bei y = +0,13), hängt am Rücken; Ursprung wie die Figur"""
    k = neu('rucksack'); o = k.obj(); we = k.rausch(o, 420., 2); k.setz(farbe=k.misch(k.bereich(k.rausch(o, 9., 3), .3, .7, 0, .4), c1, c2), rauh=.8, normal=k.hub(we, .25, .0015, k.hub(k.rausch(o, 11., 3), .5, .012)), flaum=.2); g = M('gurt', '#1c1d20', .7); r = M('reissverschluss', '#8f9296', .4, metal=.8); B = Bau(); z0 = 1.20; y0 = .150
    kasten(B, (.30, .155, hoehe_), (0, y0 + .075, z0), k.m, .062, 5, None, 3); kasten(B, (.235, .075, .20), (0, y0 + .165, z0 - .085), k.m, .034, 4, None, 2); kasten(B, (.20, .035, .10), (0, y0 + .158, z0 + .115), k.m, .016, 3, None, 2)
    rohrzug(B, [(x, y0 + .2055 - .018 * (x / .1) ** 2 * .3, z0 - .012) for x in np.linspace(-.098, .098, 12)], .0032, r, 6); rohrzug(B, [(.142 * math.cos(a), y0 + .082 + .035 * math.sin(a) ** 2, z0 + .045 + .165 * math.sin(a)) for a in np.linspace(.0, math.pi, 26)], .0034, r, 6); rohrzug(B, [(-.035, y0 + .03, z0 + .215), (-.030, y0 + .035, z0 + .25), (0, y0 + .035, z0 + .262), (.030, y0 + .035, z0 + .25), (.035, y0 + .03, z0 + .215)], .007, g, 8)
    for q in (-1, 1):
        P = np.array([(q * .085, y0 + .012, z0 + .19), (q * .098, .118, z0 + .262), (q * .110, .070, z0 + .298), (q * .118, .012, z0 + .300), (q * .120, -.050, z0 + .270), (q * .122, -.100, z0 + .19), (q * .128, -.122, z0 + .06), (q * .150, -.098, z0 - .08), (q * .172, -.02, z0 - .16), (q * .150, .10, z0 - .19), (q * .12, y0 + .02, z0 - .18)])
        from scipy.interpolate import CubicSpline as CS
        c = CS(range(len(P)), P)(np.linspace(0, len(P) - 1, 40)); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S_ = np.tile([1., 0, 0], (40, 1)); S_ -= T * (S_ * T).sum(1)[:, None]; S_ /= np.linalg.norm(S_, axis=1)[:, None]; N_ = np.cross(T, S_); w, d = .024, .006; V = np.stack([c - S_ * w - N_ * d, c + S_ * w - N_ * d, c + S_ * w + N_ * d, c - S_ * w + N_ * d], 1).reshape(-1, 3); F = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(39) for j in range(4)]; B.add(V, F, g)
    if s != 1.: B.V = [v * s for v in B.V]
    return B.netz('rucksack')
def koffer(c='#2f4a57'):
    """kleiner Rollkoffer, Mitte im Ursprung, Räder auf z = 0"""
    B = Bau(); m = mat('kofferschale', c, .35, coat=.3, noise=.05, nscale=9); g = M('kofferteile', '#17181a', .5); al = M('kofferstange', '#a9adb1', .3, metal=1.); kasten(B, (.36, .23, .50), (0, 0, .305), m, .045, 4, None, 2); [kasten(B, (.022, .236, .44), (x, 0, .305), m, .010, 2) for x in (-.115, -.069, -.023, .023, .069, .115)]; kasten(B, (.364, .010, .504), (0, 0, .305), g, .004, 1)
    for x in (-.14, .14):
        for y in (-.075, .075): zylinder(B, (x - .011, y, .026), (x + .011, y, .026), .026, g, 16, .004); kasten(B, (.04, .035, .03), (x, y, .052), g, .006, 1)
    for x in (-.075, .075): zylinder(B, (x, .085, .54), (x, .085, .93), .0075, al, 10)
    kasten(B, (.185, .030, .026), (0, .085, .94), g, .010, 3); kasten(B, (.14, .022, .020), (0, 0, .572), g, .008, 2); return B.netz('koffer')
def tor_mat():
    """dunkelgrüner Lack auf Stahl: matte Stellen, Rostnasen, Schmutz unten"""
    k = neu('torgruen'); o = k.obj(); g = k.rausch(o, 2.2, 5, .6); f = k.rausch(o, 26., 4, .6); la = k.rausch(k.abb(o, (9., 9., .55)), 1.6, 4, .6); z = k.xyz(o)[2]; c = k.misch(k.bereich(g, .3, .7), '#1e3a24', '#2d4a30'); c = k.misch(k.bereich(la, .56, .76, 0, .55), c, '#111d14'); ro = k.rech('MULTIPLY', k.bereich(f, .60, .70), k.bereich(k.rausch(o, 1.3, 4), .50, .62)); c = k.misch(ro, c, '#5a3520'); u = k.rech('MULTIPLY', k.bereich(z, .65, .02), k.bereich(f, .30, .60)); c = k.misch(k.rech('MULTIPLY', u, .75), c, '#4a4237'); return k.setz(farbe=c, rauh=k.rech('ADD', k.bereich(g, .3, .7, .34, .50), k.rech('MULTIPLY', k.rech('MAXIMUM', ro, u), .3)), lack=.18, normal=k.hub(f, .10, .003, k.hub(k.rausch(o, 3.5, 3), .12, .02)))

def licht_nur(lampe, objs, name):
    """Lampe beleuchtet nur diese Gegenstände (Cycles: Light Linking)"""
    c = bpy.data.collections.new(name); [c.objects.link(o) for o in dict.fromkeys(objs)]; lampe.light_linking.receiver_collection = c
def schatten_nur(lampe, objs, name):
    """nur diese Gegenstände werfen im Licht der Lampe Schatten (Cycles: Shadow Linking)"""
    c = bpy.data.collections.new(name); [c.objects.link(o) for o in dict.fromkeys(objs)]; lampe.light_linking.blocker_collection = c
def umfaerben(me, paare, tol=.02):
    """Kleidungsfarben eines Figurennetzes tauschen: [((r, g, b) wie im Netz gespeichert, '#neu'), …]"""
    a = me.color_attributes['Col']; n = len(a.data); c = np.zeros(n * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); alt = c.copy()
    for von, nach in paare: m = np.abs(alt[:, :3] - np.array(von)).max(1) < tol; c[m, :3] = [(q / 255) ** 2 for q in hexrgb(nach)]
    a.data.foreach_set('color', c.ravel())
def belebt(wer, lage, ort, rz, s=1., farben=()):
    """Figur mit eigenem Netz und kleinen Bewegungen als Formschlüssel (−1 … 1): 'dreh' Kopf zur Seite (12 Grad), 'nick' Kopf vor/zurück (6 Grad), 'beuge' Oberkörper vor/zurück (2 Grad)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    me = _netz(wer, lage).copy(); einkleiden(me, wer); umfaerben(me, farben) if farben else None; F, c, _, _ = _daten(wer); P = punkte(wer, lage).astype(float); n = len(P); i = np.concatenate([F[:, 0], F[:, 1]]); j = np.concatenate([F[:, 1], F[:, 2]]); _, L_ = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), False); H_ = P[:, 2].max(); hi = np.zeros(L_.max() + 1); np.maximum.at(hi, L_, P[:, 2]); kopf = hi[L_] > .90 * H_
    N_ = np.array([P[kopf][:, 0].mean() * .5, .0, .925 * H_ - .0]); N_[2] = .905 * H_; N_[1] = P[kopf & (P[:, 2] > .9 * H_)][:, 1].mean() * .4; o = link(bpy.data.objects.new('mensch', me)); o.location = ort; o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3; o.shape_key_add(name='Basis'); K = {}
    lang = np.where(kopf, glatt(.80 * H_, .90 * H_, P[:, 2]), 0.)      # langes Haar folgt unten nur wenig, damit es nicht in den Rücken schwenkt
    q = (P - N_) @ rot3(0, 0, math.radians(12)).T + N_; A = {'dreh': P + (q - P) * (.35 + .65 * lang)[:, None] * kopf[:, None]}; q = (P - N_) @ rot3(math.radians(6)).T + N_; A['nick'] = P + (q - P) * (lang * kopf)[:, None]; Hu = np.array([0, 0, .55 * H_]); w = glatt(.52 * H_, .70 * H_, P[:, 2]); q = (P - Hu) @ rot3(math.radians(2)).T + Hu; A['beuge'] = P + (q - P) * w[:, None]
    for nm, q in A.items(): k = o.shape_key_add(name=nm); k.slider_min = -1; k.data.foreach_set('co', q.astype(np.float32).ravel()); k.value = 0; K[nm] = k
    return o, K
def gras_netz(seed=1, n=26, h=.16, r=.09, m=None):
    """Grasbüschel aus gebogenen, spitzen Halmen"""
    R_ = np.random.default_rng(seed); V, F = [], []
    for i in range(n):
        a, d = R_.random() * TAU, r * R_.random() ** .6; p = np.array([d * math.cos(a), d * math.sin(a), 0]); b = a + R_.normal() * .7; e = np.array([math.cos(b), math.sin(b), 0]); q = np.array([-e[1], e[0], 0]); l = h * R_.uniform(.55, 1.15); nei = R_.uniform(.15, .75); w = .0035 * R_.uniform(.7, 1.3); k = len(V)
        for t in (0., .4, .75): c = p + e * l * nei * t ** 1.7 + np.array([0, 0, l * (t - .22 * nei * t * t)]); V += [c - q * w * (1 - t * .8), c + q * w * (1 - t * .8)]
        V.append(p + e * l * nei + np.array([0, 0, l * (1 - .22 * nei)])); F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 6)]
    me = bpy.data.meshes.new(f'gras{seed}'); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(m); me.update(); return me

def vorplatz(m):
    """Betonplatte vor dem Tor (Oberkante z = 0) mit gefaster Vorderkante, zwei Fugen und den Schleifspuren der Flügel"""
    B = Bau(); kasten(B, (4.7, 2.75, .30), (0, -1.21, -.162), m, .025, 2); return B.objekt('vorplatz')
def vorplatz_mat():
    k = neu('vorplatz'); o = k.obj(); x, y, _ = k.xyz(o); a, c, f = k.rausch(o, 1.7, 5, .6), k.rausch(o, 7., 5, .6), k.rausch(o, 48., 4, .6); fa = k.misch(k.bereich(a, .32, .68), '#5f5c57', '#8b877f'); d = None
    for q in (-1, 1): r = k.rech('SQRT', k.rech('ADD', k.rech('POWER', k.rech('SUBTRACT', x, q * TX), 2.), k.rech('POWER', k.rech('SUBTRACT', y, TY), 2.))); b = k.rech('MULTIPLY', k.bereich(k.rech('ABSOLUTE', k.rech('SUBTRACT', r, 1.735)), .020, .004), k.bereich(c, .40, .55)); d = b if d is None else k.rech('MAXIMUM', d, b)
    fa = k.misch(k.rech('MULTIPLY', d, .24), fa, '#b0aaa0'); nass = k.bereich(k.rech('MULTIPLY_ADD', c, .25, a), .60, .72); fa = k.misch(k.rech('MULTIPLY', nass, .6), fa, '#2b2926'); fu = k.bereich(k.rech('ABSOLUTE', k.rech('SUBTRACT', k.rech('ABSOLUTE', x), 1.18)), .010, .004); fa = k.misch(k.rech('MULTIPLY', fu, .8), fa, '#23211f'); mo = k.rech('MULTIPLY', k.bereich(k.rausch(o, 2.6, 6, .65), .56, .66), k.bereich(k.rech('ABSOLUTE', x), 1.4, 2.3)); fa = k.misch(mo, fa, '#46552a'); return k.setz(farbe=fa, rauh=k.rech('MULTIPLY_ADD', nass, -.55, .80), normal=k.hub(fu, -.8, .008, k.hub(f, .35, .004, k.hub(c, .3, .012))))

# ---------- p0: Haar aus Strähnen, Jacke mit Nähten ----------
def _starr_teil(wer, von, nach, i, j): return _starr(punkte(wer, von)[i:j].astype(float), punkte(wer, nach)[i:j].astype(float))
def haar_p0(n=1700, k=26, seed=6):
    """glattes, langes Haar von p0 als feine Strähnen über einer Unterlage (statt der Haarplatte der Figur); eigene Formschlüssel f1 … f7 passend zu den Lagen der Figur"""
    from mathutils.bvhtree import BVHTree
    R_ = np.random.default_rng(seed); F, c, _, _ = _daten('p0'); kap, lang = (591, 1096), (4012, 4948); P = punkte('p0', 'f0').astype(float)
    def bvh(lage, tl): Q_ = punkte('p0', lage); fl = F[np.any([(F >= a) & (F < b) for a, b in tl], 0).all(1)]; return BVHTree.FromPolygons(Q_.tolist(), fl.tolist())
    B0 = bvh('f0', (kap, lang)); H_ = np.concatenate([P[slice(*kap)], P[slice(*lang)]]); zt = H_[:, 2].max(); zg = np.linspace(1.318, zt - .0006, 60); fall = lambda B, x, z: B.ray_cast(Vector((x, 1., z)), Vector((0, -1., 0)))
    def halb(z):      # halbe Breite der Frisur in der Höhe z
        a, b = 0., .13
        for _ in range(18): m = (a + b) / 2; a, b = (m, b) if fall(B0, m, z)[0] is not None and fall(B0, m, z)[0].y > -.012 else (a, m)
        return a
    X = np.array([halb(z) for z in zg]); X[1:-1] = (X[:-2] + 2 * X[1:-1] + X[2:]) / 4; unten = []
    ux = np.linspace(-1, 1, 41); xb = X[np.argmin(abs(zg - 1.36))]
    for u in ux:
        a, b = 1.29, 1.45
        for _ in range(16): m = (a + b) / 2; a, b = (a, m) if fall(B0, u * xb * .985, m)[0] is not None else (m, b)
        unten.append(b)
    unten = np.array(unten)
    def ort(u, z, ab): x = u * float(np.interp(z, zg, X)); h = fall(B0, x * .992, z); q = np.array(h[0]) if h[0] is not None else np.array([x, .02, z]); q[1] = max(q[1], -.01); nn = np.array(h[1]) if h[0] is not None else np.array([np.sign(u), .0, 0]); nn = nn if nn[1] > -.2 else -nn; return q + nn * ab, nn
    C_ = np.array([0., .004, 1.655]); ko = 14; Xm = float(np.interp(C_[2], zg, X)); th_ = np.radians(np.linspace(-58, 90, ko))
    def oben(psi, t, ab):      # Oberkopf: Strähnen laufen parallel von der Stirn über den Scheitel nach hinten
        d = np.array([math.sin(psi), math.cos(psi) * math.sin(t), math.cos(psi) * math.cos(t)]); h = B0.ray_cast(Vector(C_ + .4 * d), Vector(-d)); q, nn = (np.array(h[0]), np.array(h[1])) if h[0] is not None else (C_ + .09 * d, d); nn = nn if nn @ d > 0 else -nn; return q + nn * ab, nn
    def linie(u, ze, ab, wel):
        psi = math.asin(max(-1., min(1., u))) * .985; Q_, N_ = [], []
        for i, t in enumerate(th_): q, nn = oben(psi, t, ab); Q_.append(q); N_.append(nn)
        ua = float(np.clip(Q_[-1][0] / Xm, -1, 1))
        for i in range(1, k - ko + 1): f = i / (k - ko); z = Q_[ko - 1][2] - (Q_[ko - 1][2] - ze) * f; q, nn = ort(float(np.clip(ua + wel[0] * math.sin(f * 4 + wel[1]) * f, -1, 1)), z, ab); Q_.append(q); N_.append(nn)
        Q_, N_ = np.array(Q_), np.array(N_)
        for _ in range(4): Q_[ko - 3:-1] = (Q_[ko - 4:-2] + 2 * Q_[ko - 3:-1] + Q_[ko - 2:]) / 4; N_[1:-1] = (N_[:-2] + 2 * N_[1:-1] + N_[2:]) / 4
        return Q_, N_
    L_, NN, BR, FA, KI = [], [], [], [], []
    for i in range(n): u = math.sin(R_.uniform(-1, 1) * math.pi / 2 * .97); fl = R_.random() < .03; ze = float(np.interp(u, ux, unten)) + R_.normal() * .006 + (R_.uniform(.0, .05) if R_.random() < .25 else 0.); Q_, N_ = linie(u, ze, R_.uniform(.0008, .0045) + (.004 if fl else 0), (R_.normal() * .022, R_.random() * 6)); L_.append(Q_); NN.append(N_); BR.append(R_.uniform(.0009, .0019) * (.5 if fl else 1)); FA.append(R_.uniform(.55, 1.5) * np.array([1, R_.uniform(.94, 1.06), R_.uniform(.9, 1.1)])); KI.append(R_.normal() * .45)
    us = np.sin(np.linspace(-1, 1, 33) * math.pi / 2); G = [linie(float(u), float(np.interp(u, ux, unten)) + .028, -.0012, (0, 0)) for u in us]; L_ = np.array(L_); NN = np.array(NN); G0 = np.array([g[0] for g in G]); alle = np.concatenate([L_.reshape(-1, 3), G0.reshape(-1, 3)]); Kp = {}
    G_ = lambda Q_, w: Q_ + w * np.concatenate([np.zeros_like(Q_[:, :1]), (Q_[:, :-2] - 2 * Q_[:, 1:-1] + Q_[:, 2:]) / 4, np.zeros_like(Q_[:, :1])], 1)
    for i in range(8):      # Lagen: oben folgt das Haar dem Kopf, unten dem Rücken, dazwischen weich; nie durch Kopf oder Nacken
        (Rk, tk), (Rr, tr) = _starr_teil('p0', 'f0', f'f{i}', *kap), _starr_teil('p0', 'f0', f'f{i}', *lang); w = (1 - glatt(1.40, 1.64, alle[:, 2]))[:, None]; Q_ = ((alle @ Rk.T + tk) * (1 - w) + (alle @ Rr.T + tr) * w).reshape(-1, k, 3)
        if i:
            Bk = bvh(f'f{i}', (kap, (0, 591), (2502, 3548))); ab = .0012 + .0028 * R_.random(Q_.shape[:2]); zo = (glatt(.0, .06, w.reshape(-1, k)) * (1 - glatt(.90, 1., w.reshape(-1, k))))[..., None]
            for _ in range(10): Q_ = G_(Q_, zo)
            for run in range(2):
                d = np.zeros(Q_.shape[:2])
                for j, l in zip(*np.nonzero((w.reshape(-1, k) > .015) & (w.reshape(-1, k) < .985))): q = Q_[j, l]; h = fall(Bk, float(q[0]) * .97, float(q[2])); d[j, l] = max(0., h[0].y + ab[j, l] - q[1]) if h[0] is not None else 0.
                m = d.copy()
                for _ in range(4): m[:, 1:-1] = np.maximum(d[:, 1:-1], (m[:, :-2] + 2 * m[:, 1:-1] + m[:, 2:]) / 4)
                Q_[..., 1] += m; Q_ = G_(G_(Q_, zo), zo) if run == 0 else Q_
        Kp[i] = Q_.reshape(-1, 3)
    def baue(Q_):
        S = Q_[:n * k].reshape(n, k, 3); T = np.gradient(S, axis=1); T /= np.linalg.norm(T, axis=2)[..., None] + 1e-9; q = np.cross(T, NN); q /= np.linalg.norm(q, axis=2)[..., None] + 1e-9; no = np.cross(q, T); ki = np.array(KI)[:, None, None]; q = q * np.cos(ki) + no * np.sin(ki); sp = np.array(BR)[:, None] * np.clip((1 - np.linspace(0, 1, k)) * 5 + .12, 0, 1); return np.concatenate([np.stack([S - q * sp[..., None], S + q * sp[..., None]], 2).reshape(-1, 3), Q_[n * k:]])
    V = baue(Kp[0]); i, j = np.meshgrid(np.arange(n), np.arange(k - 1), indexing='ij'); b = (i * k + j).ravel() * 2; F1 = np.stack([b, b + 1, b + 3, b + 2], 1); o = n * k * 2; i, j = np.meshgrid(np.arange(32), np.arange(k - 1), indexing='ij'); b = (i * k + j).ravel(); F2 = np.stack([b, b + k, b + k + 1, b + 1], 1) + o
    m = neu('haar_p0'); fa = m.attr('Straehne').outputs['Color']; x = m.b.inputs; m.setz(farbe=m.misch(1., (.062, .029, .0155), fa, 'MULTIPLY'), rauh=.36, glanz=.55); x['Anisotropic'].default_value = .0; B = Bau(); B.add(V, np.concatenate([F1, F2]), m.m); me = B.netz('p0_haar'); a = me.color_attributes.new('Straehne', 'FLOAT_COLOR', 'POINT'); co = np.concatenate([np.repeat(np.array(FA), 2 * k, 0), np.full((33 * k, 3), .45)]); a.data.foreach_set('color', np.concatenate([co, np.ones((len(co), 1))], 1).astype(np.float32).ravel()); ob = link(bpy.data.objects.new('p0_haar', me)); ob.shape_key_add(name='Basis'); K = []
    for i in range(1, 8): q = ob.shape_key_add(name=f'f{i}'); q.data.foreach_set('co', baue(Kp[i]).astype(np.float32).ravel()); q.value = 0; K.append(q)
    return ob, K
def jacke_p0():
    """Figurenmaterial von p0 mit Rückenpasse, Mittelnaht, Steppnähten und Strickbund (Lage aus der Ruheform)"""
    m = bpy.data.materials['figur'].copy(); m.name = 'figur_p0'; k = Kn(m); r = k.attr('ruhe').outputs['Vector']; x, y, z = k.xyz(r); ax = k.rech('ABSOLUTE', x); ru = k.rech('MULTIPLY', k.bereich(ax, .186, .180), k.rech('MULTIPLY', k.bereich(y, .0, .02), k.rech('MULTIPLY', k.bereich(z, .905, .909), k.bereich(z, 1.50, 1.49)))); zp = k.rech('SUBTRACT', z, k.rech('MULTIPLY_ADD', k.rech('MULTIPLY', x, x), .55, 1.352)); li = lambda v, b=.0011: k.bereich(k.rech('ABSOLUTE', v), b * 2.2, b * .6); bund = k.rech('MULTIPLY', k.bereich(z, .948, .944), k.bereich(z, .88, .885)); unter = k.rech('MULTIPLY', k.bereich(zp, .0, -.002), k.bereich(z, .944, .950))
    naht = k.rech('MULTIPLY', ru, k.rech('MAXIMUM', li(zp), k.rech('MAXIMUM', k.rech('MULTIPLY', li(x), unter), li(k.rech('SUBTRACT', z, .946))))); st = lambda v: k.bereich(k.rech('ABSOLUTE', k.rech('SUBTRACT', k.rech('FRACT', k.rech('MULTIPLY', v, 230.)), .5)), .36, .28); step = k.rech('MULTIPLY', ru, k.rech('MAXIMUM', k.rech('MULTIPLY', k.rech('MAXIMUM', li(k.rech('ADD', zp, .0065), .0005), li(k.rech('ADD', zp, .0115), .0005)), st(x)), k.rech('MULTIPLY', k.rech('MULTIPLY', li(k.rech('SUBTRACT', ax, .0060), .0005), unter), st(z))))
    ri = k.rech('MULTIPLY', bund, k.rech('SINE', k.rech('MULTIPLY', k.rech('ARCTAN2', x, y), 210.))); b = k.b.inputs; alt = b['Base Color'].links[0].from_socket; c = k.misch(k.rech('MULTIPLY', naht, .62), alt, k.misch(1., alt, (.22, .19, .18), 'MULTIPLY')); c = k.misch(k.rech('MULTIPLY', step, .55), c, (.80, .32, .20)); c = k.misch(k.rech('MULTIPLY', bund, .35), c, k.misch(1., c, (.55, .5, .5), 'MULTIPLY')); n0 = b['Normal'].links[0].from_socket; nn = k.hub(k.rech('ADD', k.rech('MULTIPLY_ADD', naht, -1., k.rech('MULTIPLY', step, .5)), k.rech('MULTIPLY', ri, .5)), .7, .003, n0); k.L.new(c, b['Base Color']); k.L.new(nn, b['Normal']); return m

# ---------- Staub beim Zufallen des Tors ----------
def staubschleier(y=-.335):
    """Staub, der aus der Bogenfuge vor dem geschlossenen Tor herabrieselt; Werte: Deckkraft, untere und obere Grenze (Tiefe unter dem Bogen in m), Fallweg"""
    m = bpy.data.materials.new('staub'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; k = Kn(m); o = k.obj(); x, _, z = k.xyz(o); W = []
    for nm in ('deck', 'unten', 'oben', 'weg'): v = N.new('ShaderNodeValue'); v.name = nm; v.outputs[0].default_value = 0.; W.append(v.outputs[0])
    A_, un, ob, weg = W; d = k.rech('SUBTRACT', k.rech('ADD', ZC, k.rech('SQRT', k.rech('MAXIMUM', k.rech('SUBTRACT', RO * RO, k.rech('MULTIPLY', x, x)), 0.))), z); vek = lambda a, b, c: (lambda n: ([k.an(q, n.inputs[i]) for i, q in enumerate((a, b, c))], n.outputs[0])[1])(N.new('ShaderNodeCombineXYZ')); zf = k.rech('ADD', z, weg)
    n1 = k.rausch(vek(k.rech('MULTIPLY', x, 44.), 0., k.rech('MULTIPLY', zf, 1.7)), 1., 4, .6, .5); n2 = k.rausch(vek(k.rech('MULTIPLY', x, 3.1), 3., k.rech('MULTIPLY', zf, .5)), 1., 3); n3 = k.rausch(vek(k.rech('MULTIPLY', x, 7.), 9., 0.), 1., 3, .6); n4 = k.rausch(vek(k.rech('MULTIPLY', x, 1.6), 5., k.rech('MULTIPLY', zf, 1.1)), 1., 4, .55, .8)
    un = k.rech('MULTIPLY', un, k.bereich(n3, .30, .70, .45, 1.45)); f = k.rech('ADD', k.rech('MULTIPLY', k.rech('MULTIPLY', k.bereich(n1, .42, .78), k.bereich(n2, .40, .66, .10, 1.)), .30), k.rech('MULTIPLY', k.bereich(n4, .30, .75), .20)); q = k.rech('MULTIPLY', k.bereich(k.rech('SUBTRACT', d, un), 0., -.95), k.bereich(k.rech('SUBTRACT', d, ob), -.05, .9)); q = k.rech('MULTIPLY', q, k.rech('MULTIPLY', k.bereich(k.rech('ABSOLUTE', x), RO - .01, RO - .14), k.bereich(d, .0, .03))); a = k.rech('MULTIPLY', k.rech('MULTIPLY', f, q), A_); a.node.use_clamp = True
    df = N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = srgb('#cfc4b2'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.24, .20, .16, 1); em.inputs[1].default_value = 1.0; ad = N.new('ShaderNodeAddShader'); L.new(df.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(a, mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], k.out.inputs[0])
    me = bpy.data.meshes.new('staub'); me.from_pydata([(-RO, y, .02), (RO, y, .02), (RO, y, ZC + RO), (-RO, y, ZC + RO)], [], [(0, 1, 2, 3)]); me.materials.append(m); me.update(); ob_ = link(bpy.data.objects.new('staub', me)); ob_.visible_shadow = False; ob_.visible_diffuse = False; ob_.visible_glossy = False
    KA = []      # Staubwölkchen am Boden, die der Luftzug des Tors nach vorn schiebt
    for i, (x0, dr) in enumerate(((-1.25, -.5), (-.42, .1), (.42, -.1), (1.25, .5), (0., 0.))): mt, dk, fl = rauch_mat(f'staubwolke{i}', '#c9beae', 3.1 * i); [setattr(n.inputs[1], 'default_value', .05) for n in mt.node_tree.nodes if n.type == 'EMISSION']; c = karte(f'staubwolke{i}', mt); dk.inputs[1].default_value = 0.; KA.append((c, dk.inputs[1], fl.inputs['Location'], x0, dr)); c.visible_diffuse = c.visible_glossy = False
    return W, KA
def staub_stellen(W, KA, e):
    """Zustand des Staubs e Sekunden nach dem Zufallen"""
    q = max(0., e); W[0].default_value = 0. if e <= 0 else 1. * float(glatt(0, .08, e)) * (1 - float(glatt(.75, 2.3, e))); fall = lambda s_: .0 if s_ <= 0 else 2.0 * (s_ - .12 * (1 - math.exp(-s_ / .12))); W[1].default_value = .35 + fall(q) * 1.9; W[2].default_value = fall(q - .55) * 1.25; W[3].default_value = fall(q)
    for i, (c, dk, fl, x0, dr) in enumerate(KA): r = 1 - math.exp(-q / .38); c.location = (x0 + dr * r, -.42 - .85 * r, .16 + .20 * r); c.rotation_euler = (math.pi / 2 - .12, 0, .3 * i); c.scale = (.42 + .62 * r, .16 + .34 * r, 1.); dk.default_value = .9 * float(glatt(0, .09, e)) * (1 - float(glatt(.25, 1.9, e))); fl.default_value[2] = .12 * q

def efeu(objs, m, seed=11, n=15):
    """Efeu, das von den Mauerkronen links und rechts herabhängt: Ranken mit einzelnen gefalteten Blättern auf der echten Maueroberfläche"""
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for o in objs: b = len(V); V += [tuple(v.co) for v in o.data.vertices]; F += [tuple(b + i for i in p.vertices) for p in o.data.polygons]
    T = BVHTree.FromPolygons(V, F); R_ = np.random.default_rng(seed); BV, BF, S = [], [], []; L0 = np.array([(0, 0, 0), (-.42, .10, .30), (-.50, .10, .62), (-.16, .02, .74), (0, -.04, 1.08), (.16, .02, .74), (.50, .10, .62), (.42, .10, .30), (0, -.05, .55)]); LF = [(0, 8, 1), (1, 8, 2), (2, 8, 3), (3, 8, 4), (4, 8, 5), (5, 8, 6), (6, 8, 7), (7, 8, 0)]
    for q in (-1, 1):
        for i in range(n):
            x = q * R_.uniform(2.38, 4.55); z = 5.58 if abs(x) < 2.95 else 4.50; lang = R_.gamma(3., .22) + .15; a = 0.; P = []; schritt = .028
            for j in range(int(lang / schritt)):
                a = a * .92 + R_.normal() * .16; h = T.ray_cast(Vector((x, -2., z)), Vector((0, 1., 0))); y = h[0].y if h[0] is not None and h[0].y < .3 else (P[-1][1] if P else -.2); P.append((x, y - .012, z)); x += schritt * math.sin(a); z -= schritt * math.cos(a)
                if z < .25: break
            if len(P) < 4: continue
            P = np.array(P); P[:, 1] = np.minimum(P[:, 1], np.convolve(np.pad(P[:, 1], 2, 'edge'), np.ones(5) / 5, 'valid')); S.append(P)
            for j, p in enumerate(P):
                for _ in range(1 + (R_.random() < .45)):
                    g = R_.uniform(.034, .072) * (1.1 - .5 * j / len(P)); R3 = rot3(R_.uniform(-.55, .25), R_.uniform(-.4, .4), 0) @ rot3(0, math.pi + R_.normal() * .8, 0); b = len(BV); BV += [tuple(p + np.array([R_.normal() * .016, -.006 - .018 * R_.random(), .0]) + R3 @ (v * g)) for v in L0]; BF += [tuple(b + k for k in f) for f in LF]
    B = Bau(); B.add(np.array(BV), np.array(BF), m, False); st = M('efeuranke', '#3a2c1e', .85); [rohrzug(B, P[::2], .0035, st, 5) for P in S if len(P) > 6]; return B.objekt('efeu')
