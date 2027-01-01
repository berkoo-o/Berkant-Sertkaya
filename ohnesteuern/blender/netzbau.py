# Netz-Sammler (viele einfache Körper in einem Netz) und Shader-Helfer, herausgezogen aus krieg/blender/g_teile.py. 1 Einheit = 1 m.
from krlib import *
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
class Netz:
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
__all__ = [n for n in globals() if not n.startswith('__')]
