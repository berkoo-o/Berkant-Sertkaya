"""Rechte Hand im Wollhandschuh, die einen Zylinder hält (Griffkoordinaten: Zylinderachse = Z, der Betrachter schaut nach +Y), dazu Bündchen und gesteppter Jackenärmel."""
from bo_teile import *
import os
A_ = np.array
def _kaps(P, a, b, ra, rb): a, b = A_(a, float), A_(b, float); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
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
WR = A_([.050, -.054, -.030])                         # Handgelenk
DA = A_([-.18, -.73, -.66]); DA = DA / np.linalg.norm(DA)     # Richtung Handgelenk → Ellbogen
FING = [(.0330, .0116, 190), (.0112, .0119, 206), (-.0108, .0114, 203), (-.0312, .0102, 192)]        # Höhe, Halbmesser, Winkel der Kuppe
def _rechnen(h, Rc=RBO):
    lo, hi = A_([-.062, -.105, -.085]), A_([.088, .062, .062]); n = np.ceil((hi - lo) / h).astype(int); G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32)
    pol = lambda w, r, z: A_([r * math.cos(math.radians(w)), r * math.sin(math.radians(w)), z]); D_, P = None, None; MCP = []
    for i, (z, rf, ende) in enumerate(FING):
        rg = Rc + rf - .0010; W_ = np.concatenate([[30, 48, 66], np.linspace(84, ende, 9)]); R_ = [.0475, .0435, .0385] + [rg] * 9; pts = [pol(w, r, z + (.0016 * (1.5 - i)) * (-ss(90, 200, w))) for w, r in zip(W_, R_)]; rad = np.interp(W_, [30, 60, 110, ende - 12, ende], [rf * 1.10, rf * 1.04, rf, rf * .97, rf * .90]); MCP.append(pts[0]); d = None
        for k in range(len(pts) - 1): c = _kaps(G, pts[k], pts[k + 1], rad[k], rad[k + 1]); d = c if d is None else _smin(d, c, .003)
        D_ = d if D_ is None else np.minimum(D_, d) if i else d
        FING_D = d if i == 0 else np.minimum(FING_D, d)
    for i, m in enumerate(MCP): w0 = WR + A_([-.004, .002, .015 - .0105 * i]); c = _kaps(G, w0, m, .0175, .0136); P = c if P is None else _smin(P, c, .014)
    P = _smin(P, _kaps(G, WR + (-.002, .004, .012), (.030, -.0415, .013), .0190, .0150), .014); P = _smin(P, _kaps(G, WR + .05 * DA, WR, .0265, .0235), .020)
    th = [A_([.0400, -.0440, .0080]), A_([.0230, -.0408, .0185]), A_([-.0020, -.0378, .0262]), A_([-.0218, -.0296, .0310])]; rt = [.0158, .0136, .0125, .0112]; T = None
    for k in range(3): c = _kaps(G, th[k], th[k + 1], rt[k], rt[k + 1]); T = c if T is None else _smin(T, c, .005)
    P = _smin(P, FING_D, .009); D_ = np.minimum(_smin(P, T, .010), 1.)
    # Falten im Strick an den Gelenken
    V, F = _netzflaeche(D_, lo, h)
    for _ in range(3):
        S = np.zeros_like(V); c = np.zeros(len(V)); [(np.add.at(S, F[:, i], V[F[:, (i + 1) % 4]] + V[F[:, (i + 3) % 4]]), np.add.at(c, F[:, i], 2)) for i in range(4)]; V = np.where(c[:, None] > 0, V + .5 * (S / np.maximum(c, 1)[:, None] - V), V)
    r = np.hypot(V[:, 0], V[:, 1]); innen = (r < Rc + .0004) & (np.abs(V[:, 2]) < .05); k = (Rc + .0004) / np.maximum(r, 1e-6); V[innen, 0] *= k[innen]; V[innen, 1] *= k[innen]; return V, F
def strick_mat(name='strick', c='#2c4157', c2='#5b7590', sc=1.):
    """Walkstrick: kurze, dicht liegende Fasern und feine Maschenreihen, weicher Flaum am Rand"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; at = N.new('ShaderNodeTexCoord').outputs['Object']; mp = N.new('ShaderNodeMapping'); L.new(at, mp.inputs[0]); mp.inputs['Rotation'].default_value = (.5, .35, .2); mp.inputs['Scale'].default_value = (1, 1, .38)
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 620 * sc; n1.inputs['Detail'].default_value = 4; n1.inputs['Roughness'].default_value = .62; n1.inputs['Distortion'].default_value = .6; L.new(mp.outputs[0], n1.inputs['Vector']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 34 * sc; n2.inputs['Detail'].default_value = 3; L.new(at, n2.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); L.new(n1.outputs[0], r.inputs[0]); r.inputs[1].default_value = .30; r.inputs[2].default_value = .70; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = srgb(c); mx.inputs[7].default_value = srgb(c2); L.new(r.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Sheen Weight'].default_value = .7; b.inputs['Sheen Roughness'].default_value = .35; b.inputs['Specular IOR Level'].default_value = .15
    b1 = N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .8; b1.inputs['Distance'].default_value = .0013 / sc; L.new(r.outputs[0], b1.inputs['Height']); b2 = N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .004 / sc; L.new(n2.outputs[0], b2.inputs['Height']); L.new(b2.outputs[0], b1.inputs['Normal']); L.new(b1.outputs[0], b.inputs['Normal']); return m
def nylon_mat(name='nylon', c='#232a31'):
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; at = N.new('ShaderNodeTexCoord').outputs['Object']; b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .30; b.inputs['Sheen Weight'].default_value = .35; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 5; n.inputs['Distortion'].default_value = 1.4; L.new(at, n.inputs['Vector']); w = N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 2600; L.new(at, w.inputs['Vector']); b1 = N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .40; b1.inputs['Distance'].default_value = .0035; L.new(n.outputs[0], b1.inputs['Height']); b2 = N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .25; b2.inputs['Distance'].default_value = .0004; L.new(w.outputs[0], b2.inputs['Height']); L.new(b1.outputs[0], b2.inputs['Normal']); L.new(b2.outputs[0], b.inputs['Normal']); return m
def _rohr(name, prof, m, seg=96, rippen=0, tiefe=0., falten=0., seed=1):
    """Schlauch entlang DA ab dem Handgelenk: prof = [(Strecke, Halbmesser)]"""
    d = Vector(DA); q = d.to_track_quat('Z', 'Y').to_matrix(); e1, e2 = A_(q.col[0]), A_(q.col[1]); r_ = np.random.default_rng(seed); ph = r_.uniform(0, 6.28, (6,)); V, F, UV = [], [], []; n = len(prof)
    for j, (s_, R_) in enumerate(prof):
        for i in range(seg): a = 2 * math.pi * i / seg; rr = R_ + tiefe * math.cos(rippen * a) + falten * sum(math.sin((3 + 2 * k) * a + ph[k] + s_ * (90 + 40 * k)) / (1.5 + k) for k in range(5)); V.append(tuple(WR + DA * s_ + rr * (math.cos(a) * e1 + math.sin(a) * e2)))
    for j in range(n - 1):
        for i in range(seg): F.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)); UV.append([(0, 0)] * 4)
    return meshob(name, V, F, UV, [0] * len(F), [m], True)
def hand(h=.0011):
    """(Leerobjekt, Teile): Hand mit Bündchen und Ärmel, Griffmitte im Ursprung"""
    f = f'{D}/hand_griff_{int(h * 1e5)}_c.npz'
    if os.path.exists(f): z = np.load(f); V, F = z['V'], z['F']
    else: V, F = _rechnen(h); np.savez_compressed(f, V=V.astype(np.float32), F=F.astype(np.int32))
    e = empty('hand'); st = strick_mat(); me = bpy.data.meshes.new('handschuh'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.materials.append(st); me.update(); o = parent(link(bpy.data.objects.new('handschuh', me)), e)
    bu = [(.004, .0262), (.006, .0290), (.009, .0302), (.016, .0306), (.030, .0312), (.046, .0318), (.058, .0312)]; parent(_rohr('buendchen', bu, strick_mat('strick_b', '#2a3b4d', '#465a70'), 160, 40, .0011), e)
    P = []; s_ = np.linspace(0, .46, 190)
    for x in s_: k = (x % .046) / .046; P.append((.036 + x, .0405 + .011 * float(ss(0, .20, x)) + .0050 * (math.sin(math.pi * k) ** .6)))
    P = [(.050, .0360), (.040, .0375), (.036, .0420)] + P; parent(_rohr('aermel', P, nylon_mat(), 128, falten=.0011), e); return e
