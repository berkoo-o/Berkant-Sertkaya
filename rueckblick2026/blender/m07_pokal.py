# Juli: Pokal der Fußball-Weltmeisterschaft (Form seit 1974) als Goldmodell, ohne Schrift und Logo.
# pokal() lädt das fertige Netz aus m07_pokal.npz. Neu bauen: python m07_pokal.py (rund 10 Sekunden); dabei werden Sockel (Drehkörper), spiralige Stränge und zwei Figuren aus Röhren und
# Ellipsoiden mit dem Remesh-Modifikator verschmolzen, geglättet und gefurcht, dazu kommt die Weltkugel mit Relief aus echten Küstenlinien (world-atlas land-50m). Bauen in Höhe 1, vorn ist -y.
import os
from netzbau import *
_HIER = os.path.dirname(os.path.abspath(__file__)); DATEN = os.path.join(_HIER, 'm07_pokal.npz')
KZ, KR = .8265, .1665                                 # Weltkugel: Mitte und Radius (Meereshöhe) bei Höhe 1

def _gold():
    def f(nt, b):
        L = nt.links; b.inputs['Metallic'].default_value = 1.; o = _map(nt, (1, 1, 1)); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'm07_tief'; ar = nt.nodes.new('ShaderNodeAttribute'); ar.attribute_name = 'm07_rau'
        hell = _misch(nt, _rau(nt, o, 9, 4, .35, .7), '#ffd672', '#f2bb50'); c = _misch(nt, at.outputs['Fac'], hell, '#9c6420'); L.new(c, b.inputs['Base Color'])
        r = _rau(nt, o, 22, 5, .3, .72, .18, .27); s = nt.nodes.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; L.new(ar.outputs['Fac'], s.inputs[0]); s.inputs[1].default_value = .22; L.new(r, s.inputs[2]); L.new(s.outputs[0], b.inputs['Roughness'])
        L.new(_bump(nt, _rau(nt, o, 70, 4, .25, .75), .16, .0012), b.inputs['Normal'])
        L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .03
    m = G_('m07_wm_gold', f); m.cycles.emission_sampling = 'NONE'; return m

def _malachit():
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 2.3)); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 12.; n.inputs['Detail'].default_value = 2.5; n.inputs['Distortion'].default_value = .7; L.new(o, n.inputs['Vector'])
        s = nt.nodes.new('ShaderNodeMath'); s.operation = 'MULTIPLY'; s.inputs[1].default_value = 88.; L.new(n.outputs[0], s.inputs[0]); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'SINE'; L.new(s.outputs[0], q.inputs[0])
        a = _bereich(nt, q.outputs[0], -.2, 1.); c = _misch(nt, a, '#04331f', '#0f6a42'); c = _misch(nt, _rau(nt, o, 5, 3, .4, .7, 0., .55), c, '#02201a'); L.new(c, b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .16; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .04
    return G_('m07_wm_malachit', f)

def pokal(H=.54, name='m07_pokal'):
    """Pokal als ein Netzobjekt, Fuß auf z = 0, Mitte x = y = 0, Höhe H, vorn -y. Slots: Gold, Malachit. Beide Stoffe mit m.glut(...) anmelden (Gold glimmt mit .03, damit Furchen nicht schwarz absaufen)."""
    d = np.load(DATEN); V = np.cumsum(d['V'], 0).astype(np.float32) * (d['q'] * H); F = np.cumsum(d['F'].reshape(-1, 4), 0).astype(np.int32); n = len(F)
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(4 * n); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n, dtype=np.int32) * 4)
    for m in (_gold(), _malachit()): me.materials.append(m)
    me.polygons.foreach_set('material_index', d['M'].astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(n, bool))
    for k, a in (('m07_tief', 'T'), ('m07_rau', 'R')): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', d[a].astype(np.float32) / 255.)
    me.update(calc_edges=True); o = bpy.data.objects.new(name, me); link(o); return o

# ================= Bauen (nur bei direktem Aufruf) =================
def _ell(N, c, r, rot=(0, 0, 0), n=28, dreh=None):
    a = np.arange(n) / n * TAU; h = np.linspace(-np.pi / 2, np.pi / 2, n // 2 + 1); P = np.stack([np.cos(h)[:, None] * np.cos(a) * r[0], np.cos(h)[:, None] * np.sin(a) * r[1], np.repeat(np.sin(h)[:, None], n, 1) * r[2]], -1).reshape(-1, 3)
    P = P @ np.array(Euler(rot).to_matrix()).T + np.array(c, float); P = dreh(P) if dreh else P; K = n // 2 + 1
    N.add(P, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(K - 1) for i in range(n)], None, True)

def bauen(vox=.0027, land=None):
    from scipy.interpolate import PchipInterpolator as Pc
    from scipy.ndimage import gaussian_filter, map_coordinates
    from scipy.sparse import coo_matrix, diags
    import cv2, json, time
    t0 = time.time(); R = np.random.default_rng(1974); pc = lambda P: Pc([p[0] for p in P], [p[1] for p in P], extrapolate=True)
    # Drall der Falten: Winkel (Grad) über der Höhe, von unten links nach oben rechts
    TW = pc([(.0, -170), (.12, -122), (.2, -84), (.3, -46), (.4, -21), (.5, -5), (.57, 0), (.7, 2), (1., 2)]); rad = np.radians
    def dreh(P):
        a = rad(TW(P[:, 2])); c, s = np.cos(a), np.sin(a); return np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1)
    # Außenmaß des Körpers über der Höhe
    RK = pc([(.10, .166), (.135, .166), (.17, .153), (.21, .133), (.26, .110), (.31, .0965), (.36, .0935), (.42, .096), (.50, .100), (.56, .103), (.62, .108), (.67, .118), (.71, .130)])
    N = Netz('m07_roh')
    # ---- Kern und Fußring ----
    z = np.linspace(.10, .725, 90); kern = [(0., .10)] + [(float(RK(q)) - .017 * min(1., max(.25, (q - .12) / .05)) - .012 * ss(.38, .5, q) + .010 * ss(.55, .68, q), float(q)) for q in z] + [(0., .725)]; N.dreh(kern, (0, 0, 0), None, 96)
    K_ = N.V[-1]; kq = np.array([ss(.55, .635, q) for q in K_[:, 2]]); K_[:, 1] *= 1 - .40 * kq; K_[:, 0] *= 1 + .13 * kq; kr = np.hypot(K_[:, 0], K_[:, 1]); kg = np.sqrt(np.maximum(0, (KR + np.interp(K_[:, 2], [.69, .715], [.012, -.003])) ** 2 - (K_[:, 2] - KZ) ** 2)); K_[:, :2] *= np.where(K_[:, 2] > .69, np.minimum(1, kg / np.maximum(kr, 1e-6)), 1.)[:, None]   # oben zwischen den Armen quer gestellt, damit die Kugel vorn frei liegt
    # ---- Stränge ----
    n = 18
    for i in range(n):
        a0 = TAU * (i + R.uniform(-.22, .22)) / n; w = R.uniform(.72, 1.28); ze = R.choice([.40, .46, .52, .57]); vorn = abs(math.sin(a0 + rad(float(TW(.45)) ))) > .62; ze = R.choice([.45, .48, .52]) if vorn else ze + .02; ph = R.uniform(0, TAU, 3); zz = np.linspace(.115, ze, 34); P, Q = [], []
        for q in zz:
            r = float(RK(q)); br = np.pi * r / n; ro = br * w * (1.12 + .16 * math.sin(q * 26 + ph[0])) * (1 - .90 * min(1., max(0., (q - ze + .21) / .21)) ** 1.4); a = a0 + rad(float(TW(q))) + .05 * math.sin(q * 19 + ph[1])
            rm = r - ro * .86 + .003 * math.sin(q * 23 + ph[2]) - .020 * ss(ze - .21, ze, q); P.append((rm * math.cos(a), rm * math.sin(a), q)); Q.append(ro)
        N.zug(P, Q, None, 14)
    # ---- zwei Figuren, Rücken an Rücken ----
    def figur(dw, kipp, sp):
        c0, s0 = math.cos(dw), math.sin(dw)
        def D(P): P = np.asarray(P, float).copy(); P[:, 0] += kipp * np.interp(P[:, 2], [.12, .34, .45, .58, .63, .68, .73, .78], [-.02, -.055, 0, .115, .125, .085, .03, 0]); P = np.stack([P[:, 0] * c0 - P[:, 1] * s0, P[:, 0] * s0 + P[:, 1] * c0, P[:, 2]], 1); return dreh(P)
        E = lambda c, r, rot=(0, 0, 0): _ell(N, c, r, rot, dreh=D); 
        def Z(P, r, k=26):
            P = np.array(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, u[-1], k); N.zug(D(np.stack([Pc(u, P[:, j])(t) for j in range(3)], 1)), Pc(u, np.array(r, float))(t).tolist(), None, 16)
        E((0, -.040, .385), (.068, .046, .055)); E((0, -.050, .440), (.060, .038, .060)); E((0, -.053, .508), (.088, .048, .074), (.10, 0, 0))              # Becken, Bauch, Brustkorb
        for s in (-1, 1):
            Z([(s * .010, -.082, .514), (s * .042, -.0795, .540), (s * .072, -.069, .570), (s * .098, -.063, .598)], [.0130, .0225, .0220, .0190], 16)             # Brustmuskel, vom Brustbein zur Schulter gespannt
            E((s * .080, -.056, .582), (.044, .032, .030), (0, s * -.6, 0)); E((s * .070, -.062, .498), (.030, .028, .058), (0, s * .12, 0))                    # Schulter, Sägemuskel
            Z([(s * .013, -.058, .355), (s * .015, -.073, .392), (s * .017, -.084, .43), (s * .018, -.0905, .47), (s * .022, -.0905, .500)], [.004, .009, .0130, .0130, .007], 12)             # Bauchmuskeln
            Z([(s * .036, -.030, .325), (s * .058, -.044, .375), (s * .075, -.048, .43), (s * .094, -.050, .505), (s * .112, -.055, .570), (s * .126, -.062, .620)], [.005, .018, .025, .028, .027, .022], 18)   # breiter Rücken bis in den Oberarm
            Z([(s * .020, -.074, .575), (s * .052, -.064, .592), (s * .084, -.058, .600)], [.016, .019, .016], 10)                                                # Schlüsselbein und Trapezmuskel
            q_ = np.linspace(.40, .125, 26); ro = np.interp(q_, [.125, .20, .30, .36, .40], [.024, .024, .023, .018, .008]); rk = RK(q_) - ro * .70 - .024 * np.array([ss(.29, .39, q) for q in q_]); w_ = -np.pi / 2 + s * rad(np.interp(q_, [.12, .28, .40], [40., 34., 24.]))
            N.zug(D(np.stack([rk * np.cos(w_), rk * np.sin(w_), q_], 1)), ro.tolist(), None, 16)                                                          # Schenkel laufen als dicke Falte in den Fuß
            h = (.010 * s + .004) * sp; v = 1 + .03 * s * sp
            Z([(s * .066, -.052, .566), (s * .102, -.061, .600 + h), (s * .130 * v, -.071, .642 + h), (s * .147 * v, -.080, .690 + h), (s * .151, -.089, .735 + h), (s * .1445, -.097, .775 + h), (s * .137, -.105, .803 + h)], [.030, .034, .0315, .0245, .0270, .0190, .0145], 34)      # Arm
            E((s * .104, -.046, .640), (.034, .030, .075), (0, s * .42, 0)); Z([(s * .100, -.042, .560), (s * .113, -.044, .640), (s * .1295, -.044, .698), (s * .1455, -.046, .752), (s * .1560, -.050, .790)], [.026, .032, .0255, .0145, .004], 22)                    # Falte zwischen Arm und Kugel schließt die Lücke
            H0 = np.array((s * .1345, -.108, .812 + h)); E(tuple(H0), (.013, .0225, .025), (0, 0, s * .68))                                             # Hand
            for j, (dy, l) in enumerate(((.62, .036), (.30, .050), (-.02, .054), (-.36, .048), (-.80, .030))):                                          # Finger liegen auf der Kugel
                rr = KR + .0045; m0 = H0 - (0, 0, KZ); e = m0 / np.linalg.norm(m0); up = np.array((0, 0, 1.)) - e * e[2]; up /= np.linalg.norm(up); si = np.cross(e, up); d_ = up * math.cos(dy) + si * math.sin(dy); b0 = e + si * dy * .06
                Z([tuple(np.array((0, 0, KZ)) + rr * (q / np.linalg.norm(q))) for q in (b0, b0 + d_ * l * 3, b0 + d_ * l * 6)], [.0090, .0080, .0056], 10)
        Z([(0, -.062, .552), (0, -.080, .584), (0, -.100, .616)], [.044, .0330, .0265], 12)                                                                # Hals
        E((.002 * sp, -.1060, .6430), (.0298, .0355, .0330), (-.25, 0, .25 * sp)); E((.007 * sp, -.1190, .6270), (.0215, .0220, .0275), (-.20, 0, .25 * sp))    # Schädel und Gesichtsfläche, ohne Gesicht
    figur(rad(-4), .10, 1.); figur(math.pi - rad(4), .08, -1.)
    # Kugelkern: sorgt für weiche Übergänge zwischen Händen und Kugel
    a = 64; _ell(N, (0, 0, KZ), (KR - .0025,) * 3, n=a)
    N.M = [bpy.data.materials.new('m07_bau')]; o = N.fertig(); vl = bpy.context.view_layer; vl.objects.active = o; o.select_set(True)
    m = o.modifiers.new('verschmelzen', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True
    k = o.modifiers.new('glatt', 'SMOOTH'); k.factor = .5; k.iterations = round(9 * (.0024 / vox) ** 2)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); nv = len(me.vertices); V = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float)
    F = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', F); assert len(F) == 4 * len(me.polygons); F = F.reshape(-1, 4); print('Remesh', len(F), round(time.time() - t0, 1), 's', flush=True)
    i_ = np.concatenate([F[:, k] for k in range(4)]); j_ = np.concatenate([F[:, (k + 1) % 4] for k in range(4)]); A0 = coo_matrix((np.ones(2 * len(i_)), (np.r_[i_, j_], np.r_[j_, i_])), (nv, nv)).tocsr(); A0.data[:] = 1.; A0 = diags(1 / np.maximum(1, np.asarray(A0.sum(1)).ravel())) @ A0; nachbar_ = lambda V: A0 @ V
    # unten bündig mit dem Sockelrand: Radius weich begrenzen
    def deckel(V): rr = np.hypot(V[:, 0], V[:, 1]); g = np.interp(V[:, 2], [.12, .135, .17, .24, .34, .40], [.1655, .168, .164, .134, .112, 9.]); k_ = np.where(rr > g - .01, g - .01 + .01 * np.tanh((rr - g + .01) / .01), rr) / np.maximum(rr, 1e-9); V[:, :2] *= np.where(V[:, 2] < .40, k_, 1.)[:, None]; return V
    V = deckel(V)
    for _ in range(9): b_ = ((V[:, 2] > .43) & (V[:, 2] < .585) & (abs(V[:, 0]) < .10))[:, None]; V = V + b_ * .5 * (nachbar_(V) - V)                    # Oberkörper weicher
    # ---- Furchen ----
    def norm(V, F):
        n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); o = np.zeros_like(V); [np.add.at(o, F[:, k], n) for k in range(4)]; return o / np.maximum(1e-12, np.linalg.norm(o, axis=1))[:, None]
    A = A0; S = lambda x, k: [x := A @ x for _ in range(k)][-1]
    x, y, zz = V.T; fi = (np.arctan2(y, x) - rad(TW(zz))) / TAU % 1.
    def rausch(nf, nz, sf, sz): q = gaussian_filter(R.normal(size=(nf, nz)), (sf, sz), mode=('wrap', 'nearest')); q /= q.std(); return lambda f, h: map_coordinates(np.pad(q, ((2, 2), (0, 0)), 'wrap'), [f * nf + 2, np.clip(h, 0, 1) * (nz - 1)], order=1)
    g1, g2 = rausch(720, 240, 2.6, 15), rausch(1440, 240, 2.3, 9); kl = gaussian_filter(R.normal(size=(64, 64, 128)), 1.3); kl /= kl.std(); lehm = map_coordinates(kl, [(x + .2) * 160, (y + .2) * 160, zz * 127], order=1)
    st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1)); dk = np.sqrt(x * x + y * y + (zz - KZ) ** 2)
    fuss = st(.130, .165, zz); unten = 1 - st(.36, .50, zz); kugelnah = st(KR + .001, KR + .012, dk); kopf = 1 - np.exp(-(np.minimum(np.hypot(x - .02, y + .10), np.hypot(x + .02, y - .10)) / .045) ** 4 - ((zz - .635) / .045) ** 4)
    furche = lambda g: np.minimum(g, .6)                                                                                                                # Kämme rund, Täler scharf
    d = fuss * kugelnah * kopf * ((.0010 + .0028 * unten) * furche(g1(fi, zz)) + (.0004 + .0013 * unten) * furche(g2(fi, zz)) + (.0005 + .0006 * unten) * lehm); V = V + norm(V, F) * d[:, None]
    for _ in range(2): V = V + .45 * (A @ V - V)
    V = deckel(V)
    n_ = norm(V, F); tief = (((S(V, 22) - V) * n_).sum(1)) / .0045; tief = np.clip(tief, 0, 1) * fuss
    # alles tief in der Kugel und im Sockel weglassen
    weg = (dk < KR - .0012) & (zz > .55) | (zz < .126); b = ~weg[F].all(1); F = F[b]; u, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 4); V, tief = V[u], tief[u]; T1 = (V, F, np.zeros(len(F), int), tief, tief * .35 + .05)
    # ---- Sockel ----
    n = 224; pr, mk = [], []
    def zg(P, m): [(pr.append(p), mk.append(m)) for p in P]
    zg([(0, .0), (.168, .0), (.1735, .0), (.1755, .0012), (.1764, .0035), (.1764, .0110), (.1757, .0134), (.1742, .0146), (.1733, .0150)], 0)
    zg([(.1733, .0150), (.1737, .0158), (.1728, .037), (.1716, .0592), (.1711, .0600)], 1)
    zg([(.1711, .0600), (.1722, .0606), (.1732, .0624), (.1734, .0675), (.1729, .0726), (.1717, .0744), (.1703, .0750)], 0)
    zg([(.1703, .0750), (.1706, .0758), (.1695, .097), (.1680, .1192), (.1675, .1200)], 1)
    zg([(.1675, .1200), (.1685, .1206), (.1694, .1224), (.1693, .1262), (.1680, .1296), (.1655, .1318), (.150, .1330)], 0)
    a = np.arange(n) / n * TAU; V2 = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, h)], 1) for r, h in pr]); F2, M2 = [], []
    for k in range(len(pr) - 1):
        if pr[k] == pr[k + 1] or k + 1 == len(pr): continue
        F2 += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]; M2 += [mk[k + 1]] * n
    T2 = (V2, np.array(F2), np.array(M2), np.zeros(len(V2)), np.full(len(V2), .05))
    # ---- Weltkugel mit Kontinenten ----
    J = json.load(open(land)); sc, tr = J['transform']['scale'], J['transform']['translate']; bg = [np.cumsum(np.array(a), 0) * sc + tr for a in J['arcs']]; B, L_ = 4096, 2048; karte = np.zeros((L_, B), np.uint8)
    def ringe(o): return [r for g in o['geometries'] for r in ringe(g)] if 'geometries' in o else ([o['arcs']] if o['type'] == 'Polygon' else o['arcs'])
    for poly in ringe(J['objects']['land']):
        P = []
        for r in poly: q = np.concatenate([bg[i] if i >= 0 else bg[~i][::-1] for i in r]); P.append(np.stack([(q[:, 0] + 180) / 360 * B, (90 - q[:, 1]) / 180 * L_], 1).round().astype(np.int32))
        cv2.fillPoly(karte, P, 255)
    karte[int(L_ * 150 / 180):] = 0                                                                                                                      # Antarktis liegt verdeckt über den Köpfen
    k0 = karte / 255.; w = gaussian_filter(k0, 11, mode=('nearest', 'wrap')); fl = 1 / (1 + np.exp(-(w - .42) * 15)); gross = gaussian_filter(k0, 46, mode=('nearest', 'wrap'))
    ru = gaussian_filter(R.normal(size=(L_ // 4, B // 4)), 3.0, mode=('nearest', 'wrap')); ru = cv2.resize(ru / ru.std(), (B, L_), interpolation=cv2.INTER_CUBIC); re = gaussian_filter(R.normal(size=(L_ // 4, B // 4)), 7, mode=('nearest', 'wrap')); re = cv2.resize(re / re.std(), (B, L_), interpolation=cv2.INTER_CUBIC)
    hoehe = fl * (.0050 + .0018 * gross + .00060 * ru + .0007 * re) + (1 - fl) * .00022 * re
    nu, nk = 512, 256; la = np.linspace(-np.pi / 2, np.pi / 2, nk + 1); lo = np.arange(nu) / nu * TAU - np.pi; LA, LO = np.meshgrid(la, lo, indexing='ij'); smp = lambda f: map_coordinates(np.pad(f, ((0, 0), (0, 2)), 'wrap'), [(np.pi / 2 - LA) / np.pi * (L_ - 1), (LO + np.pi) / TAU * B], order=1)
    h, f3 = smp(hoehe).ravel(), smp(fl).ravel(); a = LO.ravel() - rad(16) - np.pi / 2; P = np.stack([np.cos(LA).ravel() * np.cos(a), np.cos(LA).ravel() * np.sin(a), np.sin(LA).ravel()], 1) @ np.array(Euler((rad(9), 0, 0)).to_matrix()).T
    V3 = P * (KR + h)[:, None] + (0, 0, KZ); F3 = np.array([(k * nu + i, k * nu + (i + 1) % nu, (k + 1) * nu + (i + 1) % nu, (k + 1) * nu + i) for k in range(nk) for i in range(nu)]); kn = gaussian_filter(k0, 7, mode=('nearest', 'wrap')); rand_ = smp(np.clip(4 * kn * (1 - kn), 0, 1) * .5).ravel()
    # verdeckte Flächen unter Figuren und Armen weglassen: nur grob, unterhalb der Körperoberkante
    r_, zz3 = np.hypot(V3[:, 0], V3[:, 1]), V3[:, 2]; b = ~(r_ < .055)[F3].all(1) | (zz3 > .8)[F3].any(1); F3 = F3[b]; u, F3 = np.unique(F3, return_inverse=True); F3 = F3.reshape(-1, 4); V3, f3, rand_ = V3[u], f3[u], rand_[u]
    T3 = (V3, F3, np.zeros(len(F3), int), rand_, f3)
    # ---- zusammensetzen, auf Höhe 1 bringen, speichern ----
    off, X = 0, [[], [], [], [], []]
    for t in (T1, T2, T3): X[0].append(t[0]); X[1].append(t[1] + off); X[2].append(t[2]); X[3].append(t[3]); X[4].append(t[4]); off += len(t[0])
    V, F, M_, T_, R__ = [np.concatenate(q) for q in X]; V[:, 2] -= V[:, 2].min(); V /= V[:, 2].max(); q = 1 / 60000.; I = np.round(V / q).astype(np.int32)
    for h0 in (.2, .3, .4, .5, .6, .7, .82): s_ = V[abs(V[:, 2] - h0) < .006]; print(f'z {h0}: x {s_[:, 0].min():.3f} … {s_[:, 0].max():.3f}  y {s_[:, 1].min():.3f} … {s_[:, 1].max():.3f}')
    np.savez_compressed(DATEN, V=np.diff(I, axis=0, prepend=0), F=np.diff(F.astype(np.int32), axis=0, prepend=0), M=M_.astype(np.uint8), T=(T_ * 255).round().astype(np.uint8), R=(np.clip(R__, 0, 1) * 255).round().astype(np.uint8), q=np.float32(q))
    print('Flächen', len(F), [len(t[1]) for t in (T1, T2, T3)], 'Datei', round(os.path.getsize(DATEN) / 1e6, 2), 'MB', round(time.time() - t0, 1), 's', flush=True)

if __name__ == '__main__':
    import sys
    reset(); bauen(float(sys.argv[1]) if len(sys.argv) > 1 else .0027, os.environ.get('LAND', '/tmp/claude-0/s/292135342584/scratchpad/geo/world-atlas-2.0.2/package/land-50m.json'))
