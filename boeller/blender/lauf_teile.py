"""Figur, die einen riesigen Böller auf der Schulter trägt und läuft (Beine aus der Gehreihe, Oberkörper und Tragearm aus der Hebereihe); gespiegelt, damit der Kopf vor dem Böller liegt."""
from bo_teile import *
from figuren import _daten, _mat
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
class Traeger:
    def __init__(s, wer='p0', arm=3.6, sc=.86, name='traeger'):
        F, c, P, L = _daten(wer); s.sc = sc; g = lambda l: np.stack([P[L.index(l)][:, 0], -P[L.index(l)][:, 2], P[L.index(l)][:, 1]], 1) / 1e4; n = len(c); R0 = g('steht'); _, K = connected_components(coo_matrix((np.ones(len(F)), (F[:, 0], F[:, 1])), (n, n)) + coo_matrix((np.ones(len(F)), (F[:, 1], F[:, 2])), (n, n)), False); w = np.zeros(n); trag = np.zeros(n)
        for k in range(K.max() + 1):
            m = K == k; q = R0[m]; mx = q[:, 0].mean(); z0, z1 = q[:, 2].min(), q[:, 2].max()
            if abs(mx) > .15 and z0 > .68: w[m] = 1; trag[m] = 1. if mx > 0 else 0.       # Arme; +x ist der Tragearm
            elif z1 > 1.2: w[m] = np.clip((q[:, 2] - .93) / .20, 0, 1)
        a, b = int(arm), arm - int(arm); FA = g(f'f{a}') * (1 - b) + g(f'f{min(7, a + 1)}') * b; s.G = np.stack([g(f'g{i}') for i in range(8)]); hu = (np.abs(R0[:, 2] - .97) < .04) & (np.abs(R0[:, 0]) < .15); s.w, s.trag, s.FA, s.R0 = w, trag, FA, R0; s.hu = np.array([(G_[hu] - R0[hu]).mean(0) for G_ in s.G]); me = s.me = bpy.data.meshes.new(name); F2 = F[:, ::-1]; me.from_pydata([(0, 0, 0)] * n, [], F2.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([c, np.ones((n, 1))], 1).astype(np.float32).ravel()); me.materials.append(_mat()); s.o = link(bpy.data.objects.new(name, me)); s.o.scale = (sc,) * 3; s.stell(0., 1.)
    def stell(s, u, k=1.):
        """u = Schrittphase (0 … 8 je Doppelschritt), k = 1 geht, 0 steht"""
        i = int(math.floor(u)) % 8; q = u - math.floor(u); G = s.G[i] * (1 - q) + s.G[(i + 1) % 8] * q; h = s.hu[i] * (1 - q) + s.hu[(i + 1) % 8] * q; G = s.R0 * (1 - k) + G * k; h = h * k; U = np.where(s.trag[:, None] > 0, s.FA, s.R0 * 1.) + h; frei = (s.w == 1) & (s.trag == 0) & (np.abs(s.R0[:, 0]) > .13); U[frei] = G[frei] * .75 + (s.R0[frei] + h) * .25; X = G * (1 - s.w[:, None]) + U * s.w[:, None]; X = X.copy(); X[:, 0] *= -1; s.me.vertices.foreach_set('co', X.astype(np.float32).ravel()); s.me.update(); s.me.update_tag(); return h * s.sc
