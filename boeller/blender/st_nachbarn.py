"""Sieben Nachbarn (fünf Erwachsene, zwei Kinder) stehen dicht als symmetrische Gruppe in Winterjacken und schauen leicht versetzt nacheinander in den Himmel; ein Paar hält sich im Arm, eine Person hat die Arme verschränkt, ein Kind zeigt nach oben.
Stellgröße: hoch 0 (Blick geradeaus) → 1 (alle schauen nach oben), gleichmäßig über etwa 2 s laufen lassen, die weichen Übergänge stecken in den Figuren. zeit(t) lässt alle kaum merklich atmen und schwanken. Es leuchtet nichts."""
from st_basis import *
from g_teile import _map, _rau, _bump, _mal, _misch, _bereich
from figuren import _daten
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
NK = 6                                                          # Zwischenlagen je Bewegung (weiche Drehung statt Schrumpfen)
def dreh_(a, b):
    """kleinste Drehung, die Richtung a auf b legt"""
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def stoff_mat():
    def f(nt, b):
        L = nt.links; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; o = _map(nt, (1, 1, 1), quelle='UV') if 0 else _map(nt, (1, 1, 1)); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'steppe'; sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(at.outputs['Vector'], sp.inputs[0])
        L.new(_mal(nt, _mal(nt, a.outputs[0], _rau(nt, o, 26, 4, .3, .7, .90, 1.08)), _bereich(nt, sp.outputs[0], 0, .35, .62, 1.)), b.inputs['Base Color']); L.new(_bereich(nt, sp.outputs[1], 0, 1, .74, .46), b.inputs['Roughness']); b.inputs['Sheen Weight'].default_value = .25
        h = nt.nodes.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; L.new(_rau(nt, _map(nt, (1, 1, 2.2)), 38, 4, .3, .7), h.inputs[0]); L.new(sp.outputs[1], h.inputs[1]); L.new(_bump(nt, h.outputs[0], .45, .006, _bump(nt, _rau(nt, o, 520, 2, .3, .7), .10, .001)), b.inputs['Normal'])
    return G_('nb_stoff', f)
def farbe(c): return np.array(srgb(c)[:3])
class Mensch:
    """eine Figur mit Winterjacke; lage(u) = Eckpunkte bei Blickhöhe u"""
    def __init__(s, wer, jacke, hose=None, muetze=None, handschuh=None, schal=None, verschraenkt=False, arme=None, neig=0., kipp=0., steppung=.078, blick=1.):
        s.wer, s.arme, s.neig, s.kipp, s.blick = wer, arme or {}, neig, kipp, blick; F, c, _, _ = _daten(wer); P0 = punkte(wer, 'steht'); s.P, s.Q = P0, (punkte(wer, 'arme') if verschraenkt else P0) + 0.; ds = punkte(wer, 'schaut') - P0; c = c.copy(); c[(abs(c - (np.array([239, 205, 177]) / 255) ** 2) < 1e-3).all(1)] = farbe('#d3a37f'); n = len(P0); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); _, K = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n))); N = np.bincount(K); ix = [np.flatnonzero(K == i) for i in range(len(N))]
        kopf = next(i for i in ix if len(i) == 591); s.zk = P0[kopf][:, 2].min(); s.hh = P0[kopf][:, 2].max() - s.zk; s.H = P0[:, 2].max(); g = s.H / 1.76 if wer[0] == 'p' else P0[kopf][:, 2].max() / 1.74
        s.kopf = np.zeros(n); s.rumpf = np.zeros(n); J = np.zeros(n, bool); s.t0, s.t1, s.ph = np.zeros(n), np.zeros(n), np.zeros(n); s.glied = {}; ha = {-1: [], 1: []}; torso = None
        for i in ix:
            q = P0[i]; z0, z1, xm, m = q[:, 2].min(), q[:, 2].max(), q[:, 0].mean(), len(i)
            if z0 >= s.zk - .012 and m != 1046: s.kopf[i] = 1.
            elif m == 68 and abs(xm) < .02 and z1 > s.zk: s.kopf[i] = np.clip((q[:, 2] - z0) / (z1 - z0), 0, 1); s.hals = i
            elif m == 1046: J[i] = True; torso = i; s.t0[i], s.t1[i] = .013, .012; s.ph[i] = (q[:, 2] - z0) / (steppung * g)
            elif m == 223 and z0 > .4 * s.H: J[i] = True; s.t0[i], s.t1[i] = .009, .009; s.glied[1 if xm > 0 else -1, 'o'] = i; s.ph[i] = (z1 - q[:, 2]) / (steppung * g)
            elif m == 189: J[i] = True; s.t0[i], s.t1[i] = .009, .008; s.glied[1 if xm > 0 else -1, 'u'] = i; s.ph[i] = (z1 - q[:, 2]) / (steppung * g)
            elif m == 68 and abs(xm) > .1: s.t0[i] = .013; c[i] = farbe(jacke) * .72; ha[1 if xm > 0 else -1].append(i)
            elif m in (103, 90, 30) and abs(xm) > .1:
                ha[1 if xm > 0 else -1].append(i)
                if handschuh: c[i] = farbe(handschuh); s.t0[i] = .004 if m != 30 else .008
            elif m == 144: s.t0[i] = .017; c[i] = farbe(jacke) * .72
            elif m in (319, 28) and z0 > .7 * s.H and any(len(j) == 319 for j in ix): s.t0[i] = .020; schal and c.__setitem__(i, farbe(schal))      # Schal liegt auf der Jacke
            elif abs(xm) > .1 and .40 * s.H < z0 < .62 * s.H: ha[1 if xm > 0 else -1].append(i); c[i] = farbe(jacke) * .6      # Hemdmanschetten gehen mit dem Unterarm
            elif z0 > .47 * s.H: s.t0[i] = .008; c[i] = farbe(jacke) * .72                              # Hemdteile und Knöpfe verschwinden unter der Jacke
            if hose and m in (511, 262, 202) or hose and (m <= 20 and z1 < .62 * s.H): c[i] = farbe(hose)
        c[J] = farbe(jacke); s.J, s.torso = J, torso; [(s.glied.__setitem__((q, 'h'), np.concatenate(ha[q])), s.glied.__setitem__((q, 'fi'), np.concatenate([i for i in ha[q] if len(i) != 68]))) for q in (-1, 1)]; W = s.kopf < .5; s.ds = ds * W[:, None]
        s.gel = {}
        for q in (-1, 1):
            o, u = P0[s.glied[q, 'o']], P0[s.glied[q, 'u']]; e = lambda A, k: A[np.argsort(A[:, 2])[:14] if k == 0 else np.argsort(-A[:, 2])[:14]].mean(0); S = e(o, 1) - (0, 0, .03 * g); s.gel[q] = (S, (e(o, 0) + e(u, 1)) / 2, e(u, 0))
        # Zusatz: Mütze von p7/k4 (gleiche Kopfform), Stehkragen; danach Jacke einmal feiner teilen
        zP, zF, zc, zk = [], [], [], []
        if muetze:
            v = 'k4' if wer[0] == 'k' else 'p7'; F2, c2, _, _ = _daten(v); P2 = punkte(v, 'steht'); E = np.concatenate([F2[:, [0, 1]], F2[:, [1, 2]]]); _, K2 = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(P2),) * 2)); hell = (c2 > .55).all(1) & (P2[:, 2] > .8 * P2[:, 2].max()); k2 = next(np.flatnonzero(K2 == i) for i in range(K2.max() + 1) if (K2 == i).sum() == 591); sel = np.flatnonzero(hell & ~np.isin(np.arange(len(P2)), k2)); mp = -np.ones(len(P2), int); mp[sel] = np.arange(len(sel)); eig = wer == v; sk = s.hh / (P2[k2][:, 2].max() - P2[k2][:, 2].min()); A = (P2[sel] - (0, 0, P2[k2][:, 2].min())) * sk + (0, 0, s.zk); fz = np.where((A[:, 2] > A[:, 2].max() - (.055 if wer[0] == 'p' else .036))[:, None], farbe(muetze[1]), farbe(muetze[0]))
            if eig: c[sel] = fz                                   # hat schon eine Mütze: nur umfärben
            else: zP.append(A); zF.append(mp[F2[np.isin(F2, sel).all(1)]]); zc.append(fz); zk.append(np.ones(len(sel)))
        if len(np.flatnonzero([len(i) == 319 for i in ix])) == 0:             # kein Schal: gefütterter Stehkragen
            zt = P0[torso][:, 2].max(); a = np.arange(40) / 40 * TAU; R = [(.082, -.030), (.096, -.012), (.099, .010), (.095, .034), (.086, .046), (.077, .040), (.074, .015)]; hz = P0[s.hals].mean(0); A = np.concatenate([np.stack([r * g * np.cos(a) * .98, hz[1] - .004 + r * g * np.sin(a) * 1.0, np.full(40, zt + z * g) - .010 * (np.sin(a) < -.92)], 1) for r, z in R]); zP.append(A); zF.append(np.array([t for k in range(len(R) - 1) for i in range(40) for t in ((k * 40 + i, k * 40 + (i + 1) % 40, (k + 1) * 40 + (i + 1) % 40), (k * 40 + i, (k + 1) * 40 + (i + 1) % 40, (k + 1) * 40 + i))])); zc.append(np.tile(farbe(jacke) * .85, (len(A), 1))); zk.append(np.zeros(len(A)))
        b = n
        for A, F_, c_2, k_ in zip(zP, zF, zc, zk): m = len(A); s.P, s.Q = np.concatenate([s.P, A]), np.concatenate([s.Q, A]); F = np.concatenate([F, F_ + b]); c = np.concatenate([c, c_2]); s.kopf = np.concatenate([s.kopf, k_]); s.ds = np.concatenate([s.ds, np.zeros((m, 3))]); s.J = np.concatenate([s.J, np.zeros(m, bool)]); s.t0, s.t1, s.ph = (np.concatenate([x, np.zeros(m)]) for x in (s.t0, s.t1, s.ph)); b += m
        s.n0 = b; jf = s.J[F].all(1); G = F[jf]; e = np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), 1); s.E, iv = np.unique(e, axis=0, return_inverse=True); iv = iv.reshape(3, -1) + b; a_, b_, c_ = G.T; ab, bc, ca = iv; s.F = np.concatenate([F[~jf], np.stack([a_, ab, ca], 1), np.stack([ab, b_, bc], 1), np.stack([ca, bc, c_], 1), np.stack([ab, bc, ca], 1)]); md = lambda x: np.concatenate([x, (x[s.E[:, 0]] + x[s.E[:, 1]]) / 2]); s.c = md(c); s.t0, s.t1, s.ph, jj = md(s.t0), md(s.t1), md(s.ph), md(s.J.astype(float)); s.md = md
        s.puff = np.abs(np.sin(math.pi * s.ph)) ** .55; s.st = np.stack([np.where(jj > .5, s.puff, 1.), jj, 0 * jj], 1)
        # Reißverschluss: dunkler Streifen vorn in der Mitte der Jacke
        q = s.md(s.P); T = np.zeros(len(q), bool); T[torso] = True; Tm = np.concatenate([T[:s.n0], T[s.E].all(1)]); zi = Tm & (abs(q[:, 0]) < .006 * g) & (q[:, 1] < 0); s.c[zi] *= .35
    def lage(s, u):
        Q = s.Q + s.ds * u; q = s.Q.copy(); g = s.hh / .22
        for k, ziel in s.arme.items():
            S, E, W = s.gel[k]; l1, l2 = np.linalg.norm(E - S), np.linalg.norm(W - E); T, pol, hand = (*ziel(u, S, l1 + l2), None)[:3]; T, pol = np.array(T, float), np.array(pol, float); d = T - S; D_ = min(np.linalg.norm(d), (l1 + l2) * .995); d = d / np.linalg.norm(d); T = S + d * D_; a = (l1 * l1 - l2 * l2 + D_ * D_) / (2 * D_); h = math.sqrt(max(0, l1 * l1 - a * a)); p = pol - d * (pol @ d); p /= np.linalg.norm(p); E2 = S + d * a + p * h; R1, R2 = dreh_(E - S, E2 - S), dreh_(W - E, T - E2)
            i = s.glied[k, 'o']; Q[i] = (s.Q[i] - S) @ R1.T + S
            for t in 'uh': i = s.glied[k, t]; Q[i] = (s.Q[i] - E) @ R2.T + E2
            if hand is not None:                                    # Hand am Gelenk abknicken; 0 = steckt in der Tasche
                i = s.glied[k, 'fi']; W2_ = (W - E) @ R2.T + E2; Q[i] = W2_ + (d * .01 if isinstance(hand, int) else (s.Q[i] - W) @ dreh_(W - E, np.array(hand, float)).T)
        # Kopf in den Nacken: um den Halsansatz drehen, der Hals geht weich mit
        a = s.neig * u - math.radians(31 * s.blick) * u; piv = np.array([0, .012, s.zk - .012]); R = lambda w: np.array(Euler((a * w, s.kipp * w, 0)).to_matrix())
        for w in np.unique(np.round(s.kopf, 3)):
            if w > 0: i = np.flatnonzero(np.round(s.kopf, 3) == w); Q[i] = (Q[i] - piv) @ R(w).T + piv
        zp = .50 * s.H; h = np.clip((Q[:, 2] - zp) / (.22 * s.H), 0, 1); w = h * h * (3 - 2 * h) * math.radians(3.5) * u; dz = Q[:, 2] - zp; Q = np.stack([Q[:, 0], Q[:, 1] + w * dz, Q[:, 2] - w * Q[:, 1] * 0 - w * w * dz / 2], 1)       # Oberkörper lehnt sich leicht zurück
        Q = s.md(Q); f = s.F; v = np.cross(Q[f[:, 1]] - Q[f[:, 0]], Q[f[:, 2]] - Q[f[:, 0]]); N = np.zeros_like(Q); [np.add.at(N, f[:, k], v) for k in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; return Q + N * (s.t0 + s.t1 * s.puff)[:, None]
    def objekt(s, name):
        L = [s.lage(i / (NK - 1)) for i in range(NK)]; me = bpy.data.meshes.new(name); me.from_pydata(L[0].tolist(), [], s.F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(s.F), bool)); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([s.c, np.ones((len(s.c), 1))], 1).astype(np.float32).ravel()); a = me.attributes.new('steppe', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', s.st.astype(np.float32).ravel()); me.materials.append(stoff_mat()); me.update(); o = link(bpy.data.objects.new(name, me)); o.shape_key_add(name='Basis'); s.K = []
        for i in range(1, NK): k = o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', L[i].astype(np.float32).ravel()); k.value = 0.; s.K.append(k)
        s.o = o; return o
    def blicke(s, u):
        x = cl(u) * (NK - 1); i = min(int(x), NK - 2); q = x - i
        for j, k in enumerate(s.K): k.value = (1 - q) if j + 1 == i else q if j == i else 0.
class Nachbarn(Station):
    masse = (2.45, 1.6, 1.95); ziel = (0, 0, .98); WERTE = {'hoch': 0.}; dauer = 4.7
    def bau(s):
        fest = lambda *a: (lambda u, S, l: a); V = lambda a, b, u: tuple(np.array(a) * (1 - u) + np.array(b) * u)
        tasche = {q: fest((q * .128, -.080, .990), (q * .9, .8, 0), 0) for q in (-1, 1)}
        def zeigt(u, S, l): k = s5(.15, 1., u); w = math.radians(6 + 134 * k); a = .16 + .24 * k; d = np.array([a, -math.sin(w), -math.cos(w)]); return S + d / np.linalg.norm(d) * l * (.985 - .10 * math.sin(math.pi * k)), (.6, .6, -.5)
        kreuz = {1: fest((-.030, -.318, 1.158), (.75, -.05, -.75), (-1, .42, .10)), -1: fest((.030, -.208, 1.190), (-.75, .0, -.75), (1, .10, -.05))}
        # (Name, Figur, Ort, Drehung, Größe, Beginn auf hoch)
        L = [('hinten', Mensch('p7', '#7a2430', '#2c3038', muetze=('#d9d3c4', '#efeade'), handschuh='#2a2c31', arme=tasche), (0, .65, 0), 0, 1.05, .16),
             ('links', Mensch('p3', '#3f5a3c', '#2f3a4c', handschuh='#6b4a34', arme=kreuz), (-.850, .16, 0), 11, 1.0, .30),
             ('rechts', Mensch('p8', '#27406b', '#33353c', muetze=('#b98a2e', '#d3a748'), schal='#c9c2b2', arme=tasche), (.850, .16, 0), -11, 1.01, .08),
             ('paar_l', Mensch('p1', '#4a5560', '#23262c', handschuh='#9a6a3e', schal='#a63a30', arme={1: fest((.500, .165, 1.235), (.3, 1., -.5)), -1: tasche[-1]}, kipp=.07), (-.262, .10, 0), 3, 1.03, .22),
             ('paar_r', Mensch('p9', '#c08a2c', '#3b4a63', handschuh='#6e2a2e', arme={-1: fest((-.045, -.215, 1.105), (-.7, .35, -.8)), 1: fest((.075, -.225, 1.055), (.9, .25, -.6))}, kipp=-.13), (.250, -.055, 0), -4, .955, .22),
             ('kind_l', Mensch('k4', '#c2572b', '#2f3a4c', muetze=('#33557a', '#dfe3e6'), handschuh='#2f3a4c', blick=1.1), (-.33, -.55, 0), 5, .90, .0),
             ('kind_r', Mensch('k2', '#2f7f86', '#3a3f4a', handschuh='#c9a13a', arme={1: zeigt}, blick=1.15), (.33, -.55, 0), -5, .93, .12)]
        s.leute = []
        for n, m, ort, rz, g, b in L: o = s.an(m.objekt('nb_' + n)); o.location = ort; o.rotation_euler = (0, 0, math.radians(rz)); o.scale = (g,) * 3; s.leute.append((m, o, math.radians(rz), b))
        s.mov = [o for _, o, _, _ in s.leute]; s.vals = [(k, 'value') for m, *_ in s.leute for k in m.K]
    def stell(s, hoch):
        for m, o, rz, b in s.leute: m.blicke(s5(b, b + .66, hoch))
    def zeit(s, t, cam=None):
        for i, (m, o, rz, b) in enumerate(s.leute):
            if m.wer in ('p1', 'p9'): i = 2                     # das Paar bewegt sich gemeinsam
            w = TAU * (.21 + .013 * i); o.rotation_euler = (math.radians(.35) * math.sin(w * t + i * 1.9), math.radians(.40) * math.sin(w * .8 * t + i * 2.7), rz)
    def probe(s, t): return {'hoch': cl((t - .55) / 2.1)}
