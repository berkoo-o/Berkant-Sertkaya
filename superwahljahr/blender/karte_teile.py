# Superwahljahr 2027: Bausteine Karte, Gelände, Sessel und Säge (die Szene selbst steht in sz.py).
# 1 Einheit = 1 Karteneinheit (rund 30 cm im Atelier), x = Osten, y = Norden. Der Sessel ist in Metern gebaut (Blick nach −Y) und wird mit SG verkleinert.
import sys, os, json, zlib; sys.dont_write_bytecode = True; import plan
from st_tafel_teile import *
from g_teile import Bau, G_, lage, _z, _map, _rau, _bump, _mal, _misch, _bereich
from krlib import *
from mathutils.geometry import delaunay_2d_cdt
TX = f'{D}/ni_tex'; SG = plan.SG
RNG = np.random.default_rng(11)

# =====================================================================  Materialien
def leder_mat():
    """Ochsenblut-Leder: dunkle Falten, hellere abgewetzte Höhen (Attribut Led: r = tief, g = Abrieb), feine Narbung"""
    def f(nt, b):
        k = K(nt); L = nt.links; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Led'; x = k.xyz(a.outputs[0]); v = _map(nt, (1, 1, 1)); wo = _rau(nt, v, 5., 5, .3, .7); fl = _rau(nt, v, 26., 4, .35, .7)
        c = k.mix(wo, '#5c0b0e', '#7d1417'); c = k.mix(k.m('MULTIPLY', x[1], k.m('ADD', .30, k.m('MULTIPLY', fl, .55))), c, '#a83a2c'); c = k.mix(k.m('MULTIPLY', x[0], .88, zu=True), c, '#1c0305'); L.new(c, b.inputs['Base Color'])
        L.new(k.m('ADD', k.glatt(fl, 0., 1., .30, .41), k.m('MULTIPLY', x[0], .14)), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .30; b.inputs['Coat Roughness'].default_value = .16; b.inputs['Specular IOR Level'].default_value = .55
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 300.; vo.feature = 'DISTANCE_TO_EDGE'; L.new(v, vo.inputs['Vector']); n1 = _bump(nt, k.glatt(vo.outputs['Distance'], 0., .28), .22, .0012); kn = _rau(nt, _map(nt, (1, 1, .5)), 42., 6, .3, .7, verz=.8); L.new(_bump(nt, kn, .20, .003, n1), b.inputs['Normal'])
    return G_('ni_leder', f)
def holz_dunkel(achse='z', name=None, hell='#6b3a20', dunkel='#26110a', rough=.30):
    """dunkles poliertes Mahagoni mit gestreckter Maserung"""
    def f(nt, b):
        q = {'x': (1.6, 26, 26), 'y': (26, 1.6, 26), 'z': (26, 26, 1.6)}[achse]; k = K(nt); L = nt.links; v = _map(nt, q); m = _rau(nt, v, 1.4, 7, .32, .68, verz=.6); p = _rau(nt, _map(nt, tuple(i * 5 for i in q)), 2.2, 3, .55, .75); g = _rau(nt, _map(nt, (1, 1, 1)), 7., 4, .3, .7)
        c = k.mix(m, dunkel, hell); c = k.mix(k.m('MULTIPLY', p, .5), c, '#160805'); L.new(_mal(nt, c, k.glatt(g, 0., 1., .75, 1.15)), b.inputs['Base Color']); L.new(k.glatt(g, 0., 1., rough - .06, rough + .12), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .45; b.inputs['Coat Roughness'].default_value = .12; L.new(_bump(nt, m, .10, .0012), b.inputs['Normal'])
    return G_(name or f'ni_holz_{achse}', f)
def holz_frisch():
    """frisch gesägtes, helles Holz"""
    def f(nt, b):
        k = K(nt); m = _rau(nt, _map(nt, (60, 60, 6)), 1.5, 5, .3, .7); nt.links.new(k.mix(m, '#e9b876', '#f6dcab'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .75; nt.links.new(_bump(nt, m, .5, .002), b.inputs['Normal'])
    return G_('ni_frisch', f)
def birke(name, richtung='x', hell='#ead9b8', dunkel='#d6bd92', kanten=True, z0=0., lage_=.0085, sc=1., rough=.46):
    """Birkensperrholz in Weltkoordinaten: oben ruhige Maserung, an den Seiten helle und dunkle Schichten mit Leimfugen"""
    def f(nt, b):
        k = K(nt); L = nt.links; q = (1.1 * sc, 17 * sc, 1) if richtung == 'x' else (17 * sc, 1.1 * sc, 1); g = k.geo('Position'); P = k.xyz(g)
        def feld(m_, scale, det, a, c, verz=0.):
            mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = m_; mp.inputs['Location'].default_value = (zlib.crc32(name.encode()) % 97 * .37, 1.3, 0); L.new(g, mp.inputs[0]); return _rau(nt, mp.outputs[0], scale, det, a, c, verz=verz)
        m1 = feld(q, 1.3, 6, .30, .72, .9); m2 = feld(tuple(i * 5 for i in q), 2.4, 3, .50, .80); fl = feld((1, 1, 1), 1.7, 3, .3, .7)
        ob = k.mix(m1, hell, dunkel); ob = k.mix(k.m('MULTIPLY', m2, .28), ob, '#a9845a'); ob = _mal(nt, ob, k.glatt(fl, 0., 1., .93, 1.05))
        if kanten:
            z = k.m('DIVIDE', k.m('SUBTRACT', P[2], z0), lage_); fr = k.m('FRACT', z); zw = k.m('FRACT', k.m('MULTIPLY', k.m('FLOOR', z), .5)); wellig = feld((9, 9, 70), 2., 4, .3, .7); faser = feld((70, 70, 12), 2., 3, .3, .7)
            s_ = k.mix(k.glatt(zw, .2, .3), '#ecd3a4', '#b98a55'); s_ = k.mix(k.m('MULTIPLY', wellig, .35), s_, '#cfa671'); s_ = k.mix(k.m('MULTIPLY', faser, .22), s_, '#7d5733'); fuge = k.m('ADD', k.glatt(fr, .0, .10, 1., 0.), k.glatt(fr, .92, 1., 0., 1.), zu=True); s_ = k.mix(k.m('MULTIPLY', fuge, .55), s_, '#6d4526')
            n = k.xyz(k.geo('True Normal')); s_f = k.glatt(k.m('ABSOLUTE', n[2]), .45, .80, 1., 0.); ob = k.mix(s_f, ob, s_)
        L.new(ob, b.inputs['Base Color']); L.new(k.glatt(m1, 0., 1., rough - .05, rough + .10), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .10; b.inputs['Coat Roughness'].default_value = .3; L.new(_bump(nt, m2, .10, .002), b.inputs['Normal'])
    return G_(name, f)
def ms(): return messing('ni_messing', '#d9a648', .24)

# =====================================================================  Sessel (Meter, Blick nach −Y)
def gitter(name, P, m, led=None, zu=False, umdrehen=False):
    """Netz aus einem Punktgitter P[j, i, 3]; led = (tief, abrieb) je Punkt"""
    ny, nx = P.shape[:2]; V = P.reshape(-1, 3); J, I = np.meshgrid(np.arange(ny - 1), np.arange(nx if zu else nx - 1), indexing='ij'); I2 = (I + 1) % nx; F = np.stack([J * nx + I, J * nx + I2, (J + 1) * nx + I2, (J + 1) * nx + I], -1).reshape(-1, 4)
    if umdrehen: F = F[:, ::-1]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    ca = me.color_attributes.new('Led', 'FLOAT_COLOR', 'POINT'); c = np.zeros((len(V), 4)); c[:, 3] = 1
    if led is not None: c[:, 0], c[:, 1] = led[0].ravel(), led[1].ravel()
    ca.data.foreach_set('color', c.ravel()); me.update(); return link(bpy.data.objects.new(name, me))
def verein(objs, name):
    """Netze gleicher Materialien vereinen und das Attribut Led behalten"""
    V, F, I, C, S, mats, n = [], [], [], [], [], [], 0; bpy.context.view_layer.update()
    for o in objs:
        me = o.data; k = len(me.vertices); co = np.empty(k * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); X = np.array(o.matrix_world); co = co @ X[:3, :3].T + X[:3, 3]; V.append(co); ix = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            ix.append(mats.index(m))
        for p in me.polygons: F.append([v + n for v in p.vertices]); I.append(ix[p.material_index]); S.append(p.use_smooth)
        c = np.zeros((k, 4)); a = me.color_attributes.get('Led')
        if a: q = np.empty(k * 4); a.data.foreach_get('color', q); c = q.reshape(-1, 4)
        C.append(c); n += k; bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(), [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', I); me.polygons.foreach_set('use_smooth', S); ca = me.color_attributes.new('Led', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate(C).ravel()); me.update(); return me
def sweep(b, P, prof, m, breite=None, normal=None, zu=False, kappe=True):
    """Profil [(aussen, vorn), …] entlang einer Linie; aussen = Richtung N (Vorgabe: in der Ebene senkrecht zum Weg), vorn = Kreuzprodukt"""
    P = np.array(P, float); Kn = len(P); T = np.gradient(P, axis=0) if not zu else np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; E_ = np.array(normal, float); N_ = np.cross(T, E_); N_ /= np.linalg.norm(N_, axis=1)[:, None]; n = len(prof); w = np.ones(Kn) if breite is None else np.array(breite); V = []
    for i in range(Kn):
        for a, d in prof: V.append(P[i] + N_[i] * a * w[i] + E_ * d)
    F = [(k * n + i, k * n + (i + 1) % n, ((k + 1) % Kn) * n + (i + 1) % n, ((k + 1) % Kn) * n + i) for k in range(Kn if zu else Kn - 1) for i in range(n)]; b.add(V, F, m, True)
    if kappe and not zu: b.add(V[:n] + V[-n:], [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
W_, H_, AR = .58, .80, .085                      # Rückenpolster: Breite, Höhe (Mitte), Bogen
RT = math.radians(9.); RP = np.array((0., .245, .555))          # Neigung und Fußpunkt der Lehne
def lehne(P):
    """Lehnenkoordinaten (x, vorn, hoch) → Sesselkoordinaten"""
    P = np.asarray(P, float).reshape(-1, 3); c, s_ = math.cos(RT), math.sin(RT); return np.stack([P[:, 0], P[:, 1] * c + P[:, 2] * s_, P[:, 2] * c - P[:, 1] * s_], 1) + RP
def bogen_(x, auf=0.): return H_ - AR * (np.abs(x) / (W_ / 2)) ** 2.1 + auf
def naegel(b, P, N_, r, m):
    """Polsternägel: flache Kuppen an den Punkten P mit Normalen N_"""
    for p, n in zip(P, N_): b.dreh([(r, 0), (r * .96, r * .22), (r * .74, r * .50), (r * .40, r * .68), (.0, r * .74)], p, m, 9, tuple(n))
def entlang(P, abst):
    """Punkte in gleichem Abstand auf einem Linienzug, dazu die Richtungen"""
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, round(d[-1] / abst) + 1); s_ = np.linspace(0, d[-1], n); return np.stack([np.interp(s_, d, P[:, i]) for i in range(3)], 1)
BEIN = [(.0, .0), (.026, .0), (.033, .005), (.038, .018), (.038, .032), (.031, .046), (.022, .054), (.021, .060), (.030, .066), (.031, .073), (.029, .080), (.021, .086), (.021, .094), (.026, .120), (.035, .165), (.043, .205), (.0455, .232), (.043, .255), (.033, .274), (.024, .284), (.023, .292), (.034, .299), (.036, .307), (.034, .315), (.026, .321), (.026, .326)]
BX, BY, BYH = .305, -.275, .275; ZS = .205        # Beinmitten, Sägeschnitt
def rprofil(z): return np.interp(z, [q[1] for q in BEIN[1:]], [q[0] for q in BEIN[1:]])
def bein(b, x, y, m, z0=0., z1=.326, kanneliert=True, schnitt=None):
    """gedrechseltes Bein mit Rillen in der Vase; z0/z1 = Ausschnitt (für das angesägte Bein), schnitt = Material der Schnittfläche"""
    zz = np.unique(np.clip(np.concatenate([np.linspace(0, .326, 74), [q[1] for q in BEIN]]), z0, z1)); n = 48; a = np.arange(n) / n * TAU; V = []
    for z in zz:
        r = rprofil(z); w = ss(.098, .13, z) * (1 - ss(.225, .262, z)) if kanneliert else 0; R_ = r * (1 - .085 * w * (.5 + .5 * np.cos(a * 12)) ** 2); V.append(np.stack([x + R_ * np.cos(a), y + R_ * np.sin(a), np.full(n, z)], 1))
    J = len(zz); b.add(np.concatenate(V), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(J - 1) for i in range(n)], m, True)
    b.add(np.concatenate([V[0], V[-1]]), [tuple(range(n))[::-1], tuple(range(n, 2 * n))], schnitt or m)
def sitz_umriss(n=176, auf=0.):
    a = np.arange(n) / n * TAU + math.pi / 4 / 9; e = 2 / 6.5; c, s_ = np.cos(a), np.sin(a); x = np.sign(c) * np.abs(c) ** e; y = np.sign(s_) * np.abs(s_) ** e; yy = -.045 + y * (.285 + auf); hx = .335 - .035 * (y * .5 + .5) + auf; return np.stack([x * hx, yy - .012 * np.cos(x * 1.4) * (y < 0)], 1)
def sessel_leder():
    m = leder_mat(); O = []
    # Rückenpolster mit Rautenheftung
    nx, ny = 171, 231; U, Vv = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, ny)); X = U * W_ / 2; Z = Vv * bogen_(X); rand = np.minimum(np.minimum(W_ / 2 - np.abs(X), Z), bogen_(X) - Z); px, pz = .0735, .098; z0 = .118
    a, b_ = (X / px + (Z - z0) / pz) / 2, (X / px - (Z - z0) / pz) / 2; fa, fb = np.abs(a - np.round(a)), np.abs(b_ - np.round(b_)); mk = np.clip((rand - .012) / .045, 0, 1); mk = mk * mk * (3 - 2 * mk)
    kissen = (np.abs(np.sin(np.pi * a)) * np.abs(np.sin(np.pi * b_))) ** .42; falte = np.maximum(np.exp(-(fa / .05) ** 2) * (.55 + .45 * np.cos(np.pi * b_) ** 2), np.exp(-(fb / .05) ** 2) * (.55 + .45 * np.cos(np.pi * a) ** 2))
    i, j = np.round(X / px), np.round((Z - z0) / pz); KN = [(p * px, z0 + q * pz) for q in range(0, 9) for p in range(-3, 4) if (p + q) % 2 == 0 and z0 + q * pz < bogen_(p * px) - .05]; dk = np.full(X.shape, 9.)
    for x, z in KN: dk = np.minimum(dk, np.hypot(X - x, Z - z))
    knick = np.exp(-(dk / .017) ** 2); strahl = np.exp(-(dk / .05) ** 2); wel = .0016 * np.sin(X * 61 + 2 * np.sin(Z * 23)) + .0014 * np.sin(Z * 74 + 3 * X * 17)
    rr_ = np.clip(rand / .05, 0, 1); roll = np.sqrt(np.maximum(0, 1 - (1 - rr_) ** 2)); h = .010 + .046 * roll + .016 * np.cos(U * math.pi / 2) + mk * (.024 * kissen - .010 * falte - .020 * knick) + wel * mk
    tief = np.clip(.75 * falte ** 2 * mk + knick * 1.1 + .7 * np.exp(-rand / .010), 0, 1); ab = np.clip((kissen - .72) * 2.2, 0, 1) * mk * np.exp(-((Z - .42) / .36) ** 2) + .5 * np.exp(-((rand - .04) / .015) ** 2)
    P = lehne(np.stack([X, -h, Z], -1).reshape(-1, 3)).reshape(ny, nx, 3); O.append(gitter('ruecken', P, m, (tief, np.clip(ab, 0, 1))))
    b = Bau('knoepfe')
    for x, z in KN: b.dreh([(.0135, -.004), (.0135, .002), (.0115, .0062), (.0065, .0088), (0, .0095)], lehne([(x, -(.010 + .046 + .016 * math.cos(x / W_ * math.pi) - .030 + .009), z)])[0], m, 18, tuple(lehne([(0, -1, 0)])[0] - RP))
    # Keder um das Rückenpolster
    q = np.linspace(-1, 1, 61); rd = [(-W_ / 2, z) for z in np.linspace(0, bogen_(-W_ / 2), 24)[:-1]] + [(u * W_ / 2, float(bogen_(u * W_ / 2))) for u in q] + [(W_ / 2, z) for z in np.linspace(bogen_(W_ / 2), 0, 24)[1:]]; b.zug(lehne([(x, -.016, z) for x, z in rd]), .0068, m, 8)
    # Rückseite: glatt bespannt, leicht gewölbt
    U2, V2 = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 31)); X2 = U2 * (W_ / 2 + .004); Z2 = V2 * bogen_(X2); h2 = .046 + .014 * np.cos(U2 * math.pi / 2) ** .5 * np.sin(np.clip(V2, .001, .999) * math.pi) ** .5; O.append(gitter('hinten', lehne(np.stack([X2, h2, Z2], -1).reshape(-1, 3)).reshape(31, 25, 3), m, None, umdrehen=True))
    # Sitzkissen
    n = 176; R_, T_, A_ = [], [], []; th = np.arange(n) / n * TAU
    for z, a_ in ((.452, -.010), (.458, .0), (.470, .007), (.490, .0135), (.512, .0155), (.532, .0125), (.546, .006), (.553, .000)): u = sitz_umriss(n, a_); R_.append(np.c_[u, np.full(n, z) + .0011 * np.sin(th * 34) * (z > .46)]); T_.append(np.full(n, .55 * (z < .459) + .5 * (z > .552))); A_.append(np.full(n, .25 * (z > .53)))
    u0 = sitz_umriss(n, 0.); c0 = np.array((0, -.045))
    for r in (1 - np.linspace(0, 1, 34) ** 1.35)[1:]:
        g = c0 + (u0 - c0) * r; ran = 1 - r; hz = .553 + .050 * (1 - (1 - min(1, ran / .30)) ** 2) ** .5 + .012 * (1 - r * r); de = np.exp(-(((g[:, 0]) / .17) ** 2 + ((g[:, 1] + .02) / .15) ** 2)); fz = .0032 * np.sin(g[:, 0] * 70 + 4 * np.sin(g[:, 1] * 21)) * np.exp(-((g[:, 1] + .20) / .07) ** 2) + .0028 * np.sin(np.arctan2(g[:, 1] + .045, g[:, 0]) * 14) * np.exp(-((r - .62) / .16) ** 2)
        R_.append(np.c_[g, hz - .024 * de + fz]); T_.append(np.clip(.5 * np.exp(-ran / .02) - fz * 90, 0, .6)); A_.append(np.clip(.75 * np.exp(-((ran - .16) / .10) ** 2) * (g[:, 1] < .05) + .35 * de, 0, 1))
    O.append(gitter('sitz', np.stack(R_), m, (np.stack(T_), np.stack(A_)), zu=True)); u = sitz_umriss(n, .0015); b.zug(np.c_[u, np.full(n, .5535)], .0062, m, 8, True); u = sitz_umriss(n, .003); b.zug(np.c_[u, np.full(n, .4545)], .0055, m, 8, True)
    # Armpolster
    for s_ in (-1, 1):
        J, N_ = 26, 28; V = []
        for t in np.linspace(0, 1, J):
            e = (max(0., 1 - abs(2 * t - 1) ** 5)) ** .5; y = .135 - .335 * t; xx = s_ * (.345 + .022 * t); zz = .787 + .010 * math.sin(t * math.pi) + .012 * t; a = np.arange(N_) / N_ * TAU; V.append(np.stack([xx + .033 * e * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8, np.full(N_, y), zz + np.where(np.sin(a) > 0, .034, .006) * e * np.sin(a)], 1))
        tt = np.repeat(np.linspace(0, 1, J)[:, None], N_, 1); O.append(gitter('arm', np.stack(V), m, (np.zeros((J, N_)), .8 * np.exp(-((tt - .75) / .2) ** 2)), zu=True, umdrehen=s_ > 0 and False))
    O.append(link(bpy.data.objects.new('kn', b.netz()))); return verein(O, 'sessel_leder')
def blatt(b, p, richt, L_, B, D_, m, quer):
    """geschnitztes Blatt: gewölbter Tropfen mit Mittelrippe"""
    p, r, q = np.array(p, float), np.array(richt, float), np.array(quer, float); r /= np.linalg.norm(r); v = np.cross(r, q); v /= np.linalg.norm(v); V = []; J, N_ = 14, 14
    for t in np.linspace(0, 1, J):
        w = B * math.sin(math.pi * min(1, t ** .75 * .98 + .02)) ** .8 * .5 + 1e-4; hö = D_ * (math.sin(math.pi * (.12 + .86 * t)))
        for i in range(N_): a = math.pi * i / (N_ - 1); V.append(p + r * t * L_ + q * math.cos(a) * w + v * (math.sin(a) * hö * (1 - .35 * math.exp(-((a - math.pi / 2) / .22) ** 2)) - .002))
    b.add(V, [(j * N_ + i, j * N_ + i + 1, (j + 1) * N_ + i + 1, (j + 1) * N_ + i) for j in range(J - 1) for i in range(N_ - 1)], m, True)
def volute(b, c, ex, ey, r0, um, m, dick=.008, n=60, dreh=1):
    """eingerollte Schnecke in der Ebene (ex, ey)"""
    c, ex, ey = np.array(c, float), np.array(ex, float), np.array(ey, float); P, Rr = [], []
    for t in np.linspace(0, 1, n): a = um * TAU * t * dreh; r = r0 * (1 - t) ** .85 + .15 * dick; P.append(c + ex * r * math.cos(a) + ey * r * math.sin(a)); Rr.append(dick * (1 - .45 * t))
    b.zug(P, Rr, m, 8); return P[0]
def sessel_holz(ohne_bein=False):
    b = Bau('sessel_holz'); mz, mx, my, me_ = holz_dunkel('z'), holz_dunkel('x'), holz_dunkel('y'), ms(); fr = holz_frisch()
    for i, (x, y) in enumerate(((-BX, BY), (BX, BY), (-BX + .02, BYH), (BX - .02, BYH))):
        weg = ohne_bein and i == 1; bein(b, x, y, mz, ZS if weg else 0., .326, True, fr if weg else None); b.box((.086, .086, .124), (x, y, .386), mz, .007)
        if i < 2: b.dreh([(.030, 0), (.030, .004), (.025, .007), (.020, .005), (.014, .009), (.006, .012), (0, .012)], (x, y - .043, .392), mz, 24, (0, -1, 0)); [b.dreh([(.0055, 0), (.0045, .004), (0, .006)], (x + .0175 * math.cos(q), y - .047, .392 + .0175 * math.sin(q)), mz, 8, (0, -1, 0)) for q in np.arange(8) / 8 * TAU]
        if not weg: b.dreh([(.041, .0), (.0415, .010), (.0395, .024), (.036, .030), (.030, .031)], (x, y, 0), me_, 32)
    # Zargen: vorn geschwungen mit Schnitzerei, seitlich und hinten schlicht
    def zarge(p, q, tief, m, nach, dicke=.040):
        p, q = np.array(p, float), np.array(q, float); n = 41; V = []; nach = np.array(nach, float)
        for t in np.linspace(0, 1, n): c = p + (q - p) * t; un = .392 - tief * (.45 * math.exp(-((t - .5) / .10) ** 2) + .55 * (math.cos(TAU * t * 2) * -.5 + .5) * 0 + .75 * max(0, abs(2 * t - 1) - .55) / .45); V.append([c + nach * d + np.array((0, 0, z)) for d, z in ((.0, .449), (.004, .4455), (.004, .432), (-.001, .428), (-.001, un + .012), (.0035, un + .009), (.0035, un + .001), (0, un), (-dicke, un), (-dicke, .449))])
        k = 10; b.add(np.concatenate(V), [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(n - 1) for i in range(k)], m, False)
    zarge((-BX + .04, BY - .034, 0), (BX - .04, BY - .034, 0), .058, mx, (0, -1, 0)); zarge((BX + .030, BY + .04, 0), (BX + .010, BYH - .04, 0), .040, my, (1, 0, 0)); zarge((-BX - .010, BYH - .04, 0), (-BX - .030, BY + .04, 0), .040, my, (-1, 0, 0)); zarge((BX - .06, BYH + .034, 0), (-BX + .06, BYH + .034, 0), .02, mx, (0, 1, 0))
    b.box((.62, .55, .02), (0, 0, .440), mx)
    yf = BY - .036; ex, ez = (1, 0, 0), (0, 0, 1)
    for k in range(-3, 4): a = k * .42; blatt(b, (0, yf, .384), (math.sin(a), 0, math.cos(a)), .040 - .003 * abs(k), .016, .011, mz, (math.cos(a), 0, -math.sin(a)))
    b.dreh([(.011, 0), (.010, .007), (.005, .012), (0, .013)], (0, yf - .004, .384), mz, 14, (0, -1, 0))
    for s_ in (-1, 1):
        volute(b, (s_ * .062, yf, .398), (0, 0, 1), (s_, 0, 0), .018, 1.4, mz, .0055, dreh=-1); b.zug([(s_ * (.062 + .150 * t), yf, .413 - .012 * math.sin(t * math.pi) * 1. + .004 * t) for t in np.linspace(0, 1, 18)], [.0055 * (1 - .75 * t) for t in np.linspace(0, 1, 18)], mz, 7)
        for t in (.25, .5, .75): blatt(b, (s_ * (.062 + .150 * t), yf, .408), (s_ * 1., 0, -.55), .026, .010, .007, mz, (.55 * s_ * s_, 0, s_ * 1.))
    # Lehnenrahmen: Profilleiste um das Polster, Holme laufen bis zur Zarge
    prof = [(-.010, .050), (-.010, -.014), (-.003, -.026), (.008, -.030), (.017, -.026), (.021, -.018), (.030, -.018), (.036, -.024), (.044, -.022), (.049, -.012), (.050, .036), (.044, .050)]; q = np.linspace(-1, 1, 81); zu = float(bogen_(W_ / 2)); L_ = [(-W_ / 2, 0, z) for z in np.linspace(-.115, zu - .02, 26)]; w = [1.] * 26
    for u in q: L_.append((u * W_ / 2, 0, float(bogen_(u * W_ / 2)))); w.append(1. + .55 * math.exp(-(u / .30) ** 2) + .10 * math.cos(u * math.pi) ** 2)
    L_ += [(W_ / 2, 0, z) for z in np.linspace(zu - .02, -.115, 26)]; w += [1.] * 26
    n_ = lehne([(0, -1, 0)])[0] - RP; P = lehne(L_); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.cross(T, n_); V = []; N_ = gaussian_filter(N_, (1.6, 0)); N_ /= np.linalg.norm(N_, axis=1)[:, None]; N_ *= -1 if N_[0][0] > 0 else 1
    for i in range(len(P)):
        for a, d in prof: V.append(P[i] + N_[i] * a * w[i] - n_ * d)
    k = len(prof); F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(P) - 1) for i in range(k)]; b.add(V, F, mz, True); b.add(np.concatenate([V[:k], V[-k:]]), [tuple(range(k)), tuple(range(k, 2 * k))], mz)
    # Querholz unter dem Polster und Knäufe auf den Ecken
    b.X = Matrix.Translation(RP) @ Matrix.Rotation(-RT, 4, 'X'); b.box((W_ + .02, .05, .05), (0, .016, -.028), mx, .006)
    for s_ in (-1, 1): b.dreh([(.0, -.03), (.022, -.03), (.024, .0), (.030, .004), (.030, .012), (.020, .018), (.018, .024), (.027, .034), (.031, .048), (.028, .062), (.016, .072), (.010, .076), (.012, .084), (.007, .093), (0, .096)], (s_ * (W_ / 2 + .020), .012, zu + .030), mz, 28)
    # Krone: Palmette mit Schnecken, Ranken am Bogen
    zc = H_ + .026; y_ = -.026
    for k in range(-4, 5): a = k * .36; blatt(b, (0, y_, zc - .010), (math.sin(a), 0, math.cos(a)), .098 - .009 * abs(k), .026, .020, mz, (math.cos(a), 0, -math.sin(a)))
    b.dreh([(.019, 0), (.018, .010), (.011, .018), (0, .021)], (0, y_ - .006, zc - .010), mz, 20, (0, -1, 0))
    for s_ in (-1, 1):
        volute(b, (s_ * .100, y_ - .004, zc + .002), (0, 0, -1), (-s_, 0, 0), .030, 1.7, mz, .0095, 70, dreh=1); X = np.linspace(.105, .262, 26); b.zug([(s_ * x, y_ - .002, float(bogen_(x)) + .024 + .010 * math.sin((x - .105) / .157 * math.pi)) for x in X], [.0085 * (1 - .7 * t) for t in np.linspace(0, 1, 26)], mz, 8)
        for x in (.135, .165, .195, .225): blatt(b, (s_ * x, y_, float(bogen_(x)) + .026), (s_ * 1., 0, .55 - x), .040, .015, .011, mz, (-s_ * (.55 - x), 0, 1.))
    b.X = Matrix()
    # Armlehnen: geschwungenes Holz mit Schnecke vorn, gedrechselte Stütze
    for s_ in (-1, 1):
        t = np.linspace(0, 1, 34); Y = .262 - .545 * t; Xx = s_ * (.318 + .052 * np.sin(np.clip(t * 1.15, 0, 1) * math.pi / 2)); Zz = .792 - .030 * np.sin(t * math.pi) * (1 - t) + .010 * t - .055 * np.clip((t - .86) / .14, 0, 1) ** 2; A = np.stack([Xx, Y, Zz], 1); pr = [(-.031, .0), (-.031, -.016), (-.024, -.026), (.024, -.026), (.031, -.016), (.031, .0), (.026, .007), (-.026, .007)]; T = np.gradient(A, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S_ = np.cross(T, (0, 0, 1)); S_ /= np.linalg.norm(S_, axis=1)[:, None]; H = np.cross(S_, T); V = [A[i] + S_[i] * p + H[i] * q for i in range(34) for p, q in pr]; b.add(V, [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(33) for i in range(8)], my, True); b.add(np.concatenate([V[:8], V[-8:]]), [tuple(range(8))[::-1], tuple(range(8, 16))], my)
        c = (s_ * .370, -.268, .742); b.X = Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); b.dreh([(0, -.040), (.030, -.040), (.034, -.036), (.036, -.030), (.036, .030), (.034, .036), (.030, .040), (0, .040)], (0, 0, 0), mz, 40); b.X = Matrix()
        for q in (-1, 1): volute(b, (c[0] + q * .040, c[1], c[2]), (0, 0, 1), (0, 1, 0), .029, 2.1, mz, .0050, 80, dreh=1); b.dreh([(.008, 0), (.006, .006), (0, .008)], (c[0] + q * .040, c[1], c[2]), me_, 12, (q, 0, 0))
        b.dreh([(.0, 0), (.036, 0), (.036, .012), (.026, .018), (.020, .026), (.021, .040), (.030, .075), (.034, .105), (.030, .140), (.021, .185), (.017, .225), (.018, .240), (.026, .248), (.026, .258), (.018, .264), (.018, .280), (.030, .296), (.030, .33)], (s_ * .358, -.170, .446), mz, 32); b.box((.060, .086, .060), (s_ * .345, -.170, .424), mz, .008)
    # Polsternägel: um das Rückenpolster, am Sitzrand, an den Armpolstern
    zu2 = lambda u: float(bogen_(u * W_ / 2)); rd = [(-W_ / 2 - .010, -.034, z) for z in np.linspace(.004, zu2(1) - .005, 20)] + [(u * (W_ / 2 + .008), -.035, zu2(u) + .010) for u in np.linspace(-1, 1, 81)] + [(W_ / 2 + .010, -.034, z) for z in np.linspace(zu2(1) - .005, .004, 20)]; Q_ = entlang(lehne(rd), .0195); naegel(b, Q_, [n_] * len(Q_), .0082, me_)
    u = sitz_umriss(400, .012); u = u[(u[:, 1] < .20)]; i0 = np.argmax(np.linalg.norm(np.diff(u, axis=0), axis=1)) + 1; u = np.roll(u, -i0, 0); Q_ = entlang(np.c_[u, np.full(len(u), .4675)], .0215); T = np.gradient(Q_, axis=0); N_ = np.stack([T[:, 1], -T[:, 0], T[:, 0] * 0], 1); N_ /= np.linalg.norm(N_, axis=1)[:, None]; N_ *= np.sign((N_[:, :2] * (Q_[:, :2] - (0, -.045))).sum(1))[:, None]; naegel(b, Q_ + N_ * -.004, N_, .0080, me_)
    for s_ in (-1, 1):
        for q in (-1, 1): naegel(b, [(s_ * (.345 + .022 * t) + q * .0315, .115 - .300 * t, .785 + .012 * t) for t in np.linspace(0, 1, 15)], [(q, 0, .25)] * 15, .0052, me_)
    return b.netz()
BRX = 1.10; BEINE = [(-BX * BRX, BY), (BX * BRX, BY), ((-BX + .02) * BRX, BYH), ((BX - .02) * BRX, BYH)]        # Sessel 10 % breiter als gebaut
def sessel(ledm, holzm, name):
    e = empty(name)
    for n, m in (('_l', ledm), ('_h', holzm)):
        if not m.get('breit'): m.transform(Matrix.Diagonal((BRX, 1, 1, 1))); m['breit'] = 1
        parent(link(bpy.data.objects.new(name + n, m)), e)
    return e

def saege(name='saege'):
    """Handsäge (Fuchsschwanz) ohne Marke: Blatt in der xz-Ebene, Griff bei x = 0, Spitze bei −x, Zähne unten"""
    b = Bau(name); st = metall('ni_saegeblatt', '#eef0f1', .42, 'x', .06, 160., .06); L_, h0, h1 = .56, .128, .048; n = 62; th = .0030; ob = [(-.02, .064), (-L_ + .02, h1 - .064 + .0), (-L_, h1 - .070)]; un = []
    for i in range(n): x0, x1 = -L_ + L_ * i / n, -L_ + L_ * (i + 1) / n; un += [(x0, -.064), (x0 + (x1 - x0) * .32, -.0725)]
    P = un + [(0, -.064), (0, .064)] + ob[1:]
    for y in (-th / 2, th / 2): b.add([(x, y, z) for x, z in P], [tuple(range(len(P)))], st)
    k = len(P); b.add([(x, y, z) for y in (-th / 2, th / 2) for x, z in P], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], st)
    o = link(bpy.data.objects.new(name, b.netz())); hz = holz_dunkel('x', 'ni_griff', '#c07a3c', '#7a4119', .34)
    A = [(-.045, .070), (.010, .078), (.040, .092), (.070, .098), (.088, .088), (.092, .070), (.098, .030), (.112, -.010), (.128, -.048), (.128, -.066), (.108, -.078), (.070, -.074), (.030, -.066), (-.010, -.070), (-.050, -.062), (-.036, -.030), (-.052, .010), (-.040, .040)]
    def rund(A, k=6):
        A = np.array(A); n = len(A); R_ = []
        for i in range(n):
            p = [A[(i + d) % n] for d in (-1, 0, 1, 2)]
            for t in np.arange(k) / k: R_.append(tuple(.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3)))
        return R_
    Lo = [(.036, .058), (.054, .056), (.062, .030), (.074, -.008), (.084, -.034), (.070, -.044), (.044, -.034), (.026, -.010), (.026, .030)]
    cu = bpy.data.curves.new('griff', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = .007; cu.bevel_depth = .0065; cu.bevel_resolution = 3; cu.offset = -.0065; cu.materials.append(hz)
    for Q_ in (rund(A), rund(Lo)[::-1]): sp = cu.splines.new('POLY'); sp.points.add(len(Q_) - 1); sp.points.foreach_set('co', [c for x, z in Q_ for c in (x, z, 0, 1)]); sp.use_cyclic_u = True
    g = link(bpy.data.objects.new('griff', cu)); g.rotation_euler = (math.pi / 2, 0, 0); parent(g, o); s_ = Bau('nieten')
    for x, z in ((-.022, .046), (-.026, .006), (-.026, -.042)): [s_.dreh([(.0095, 0), (.009, .003), (.006, .0045), (0, .005)], (x, q * .0145, z), ms(), 18, (0, q, 0)) for q in (-1, 1)]
    parent(link(bpy.data.objects.new('nieten', s_.netz())), o); me = netz([o], name); return link(bpy.data.objects.new(name, me))


# =====================================================================  der angesägte Sessel: kippt um die Achse vorn links – hinten rechts, das Bein vorn rechts knickt am Schnitt ein
def kippsessel(ledm):
    e = sessel(ledm, sessel_holz(True), 'bremen'); fr, mz = holz_frisch(), holz_dunkel('z'); fx, fy = BEINE[1]
    b = Bau('stumpf'); bein(b, 0, 0, mz, 0, ZS, True, fr); b.dreh([(.041, .0), (.0415, .010), (.0395, .024), (.036, .030), (.030, .031)], (0, 0, 0), ms(), 32); R_ = np.random.default_rng(4)
    r = rprofil(ZS)
    for i in range(44):          # ausgerissene Fasern an der Bruchstelle, am längsten hinten
        a = i / 44 * TAU * 3 + R_.random(); q = r * (.45 + .50 * R_.random()); p = np.array((q * math.cos(a), q * math.sin(a), ZS - .004)); h = (.008 + .022 * R_.random()) * (1.35 + .8 * math.sin(a)); d = np.array((R_.normal() * .006, R_.normal() * .006, h)); b.zyl(p, p + d, .0030 + .0025 * R_.random(), fr, 5, .0004, False)
    st = b.fertig(); b = Bau('splitter')
    for i in range(46): a = i / 46 * TAU * 3 + R_.random(); q = r * (.50 + .47 * R_.random()); p = np.array((fx + q * math.cos(a), fy + q * math.sin(a), ZS + .004)); d = np.array((R_.normal() * .006, R_.normal() * .006, -.010 - .030 * R_.random())); b.zyl(p, p + d, .0042 + .0030 * R_.random(), fr, 5, .0004, False)
    spl = b.fertig(); sg = saege(); P1, P2 = Vector((*BEINE[0], 0)), Vector((*BEINE[3], 0)); ax = (P2 - P1).normalized()
    return e, st, sg, spl, P1, ax

# =====================================================================  Karte und Gelände
KA = json.load(open(f'{D}/karte.json')); LD = {q['iso'][3:]: q for q in KA['states']}; WAHL = ('SH', 'NI', 'NW', 'SL', 'HB')
geo = lambda lo, la: (.4014 * (lo - 10.45), .64 * (la - 51.15))
HBC = np.array((-.6614, 1.2560)); HBF = 4.0                 # Bremen ist im Modell vergrößert, damit der Sessel darauf Platz hat
hbg = lambda P: [tuple((np.array(q) - HBC) * HBF + HBC) for q in P]
def ringe(k):
    """Umrisse eines Landes: Liste von [außen, Löcher …]; Bremen (Stadt) und das Loch in Niedersachsen vergrößert"""
    R_ = [[list(map(tuple, r)) for r in p] for p in LD[k]['polys']]
    if k == 'HB': R_[0][0] = hbg(R_[0][0])
    if k == 'NI': R_[0][1] = [tuple(q) for q in innen(hbg(LD['HB']['polys'][0][0]), -.007)][::-1]          # Aussparung genau um das vergrößerte Bremen
    if k == 'SL': R_ = [[[tuple((np.array(q) - plan.SLC) * plan.SLF + plan.SLC) for q in r] for r in p] for p in R_]
    return R_
ZF, ZT, ZB = .050, .150, .270                               # Oberkanten: flache Länder, Wahlländer, Bremen
GX0, GX1, GY0, GY1 = -1.95, .60, -1.42, 2.50
SITZE = plan.SITZE
FL = [(np.array([geo(*q) for q in P]), w) for P, w in (
    ([(9.65, 51.42), (9.52, 51.66), (9.45, 51.83), (9.36, 52.10), (9.10, 52.20), (8.92, 52.29), (9.02, 52.50), (9.21, 52.64), (9.16, 52.80), (9.23, 52.92), (9.05, 53.0), (8.80, 53.08), (8.62, 53.18), (8.48, 53.33), (8.49, 53.42), (8.50, 53.52), (8.43, 53.64), (8.2, 53.8)], .017),
    ([(9.93, 51.40), (9.93, 51.53), (9.85, 51.95), (9.73, 52.37), (9.60, 52.55), (9.60, 52.70), (9.40, 52.82), (9.23, 52.92)], .009), ([(10.6, 52.25), (10.3, 52.5), (10.08, 52.62), (9.8, 52.73), (9.60, 52.70)], .008),
    ([(7.45, 52.2), (7.32, 52.52), (7.25, 52.75), (7.39, 53.08), (7.3, 53.25), (7.15, 53.36), (6.95, 53.36)], .012), ([(10.95, 53.05), (10.6, 53.33), (10.2, 53.42), (9.9, 53.53), (9.5, 53.65), (9.3, 53.85), (8.9, 53.9), (8.4, 53.98)], .020),
    ([(9.15, 53.86), (9.22, 54.0), (9.40, 54.15), (9.66, 54.31), (9.95, 54.36), (10.16, 54.38), (10.3, 54.5)], .010),
    ([(7.25, 50.55), (7.1, 50.73), (6.96, 50.94), (6.86, 51.1), (6.77, 51.23), (6.70, 51.33), (6.75, 51.43), (6.68, 51.56), (6.6, 51.66), (6.42, 51.78), (6.1, 51.86)], .017), ([(8.5, 51.25), (8.06, 51.4), (7.75, 51.45), (7.47, 51.37), (7.2, 51.42), (7.0, 51.42), (6.75, 51.45)], .008), ([(8.75, 51.75), (8.33, 51.67), (7.8, 51.68), (7.2, 51.67), (6.6, 51.66)], .007),
    ([(7.05, 49.13), (7.0, 49.23), (6.85, 49.27), (6.75, 49.31), (6.70, 49.39), (6.64, 49.44), (6.59, 49.50), (6.62, 49.53), (6.52, 49.58)], .011))]
def glattzug(P, n=14):
    P = np.array(P); A = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.arange(n)[:, None] / n; R_ = [.5 * (2 * A[i] + (A[i + 1] - A[i - 1]) * t + (2 * A[i - 1] - 5 * A[i] + 4 * A[i + 1] - A[i + 2]) * t ** 2 + (3 * A[i] - A[i - 1] - 3 * A[i + 1] + A[i + 2]) * t ** 3) for i in range(1, len(A) - 2)]; return np.vstack(R_ + [P[-1:]])
FLG = [(glattzug(P), w) for P, w in FL]
ORTE = {   # Städte: Länge, Breite, Größe
 'NI': [(9.73, 52.37, 1.), (10.52, 52.26, .7), (9.93, 51.53, .5), (8.05, 52.28, .7), (8.21, 53.14, .6), (10.41, 53.25, .5), (10.08, 52.62, .4), (7.21, 53.37, .4), (8.11, 53.53, .4), (8.70, 53.84, .4), (9.24, 52.92, .4), (9.47, 53.60, .35), (7.32, 52.52, .4), (9.95, 52.15, .4), (8.62, 52.60, .3), (9.6, 53.17, .35), (7.9, 52.85, .3), (8.0, 53.5, .2)],
 'NW': [(6.96, 50.94, 1.), (6.80, 51.23, .8), (7.01, 51.46, .8), (7.47, 51.51, .8), (7.63, 51.96, .6), (8.53, 52.02, .6), (6.12, 50.78, .5), (8.02, 50.88, .4), (7.1, 50.73, .5), (8.75, 51.72, .4), (6.45, 51.2, .4), (6.55, 51.65, .3), (8.9, 52.28, .3)],
 'SH': [(10.13, 54.32, .7), (10.69, 53.87, .6), (9.44, 54.78, .5), (9.05, 54.48, .3), (9.9, 54.08, .4), (9.1, 54.2, .3), (10.75, 54.2, .3)], 'SL': [(7.0, 49.24, .8), (6.75, 49.32, .4), (7.17, 49.35, .4), (6.64, 49.45, .3), (7.05, 49.46, .3)], 'HB': []}
_gc = np.array((plan.SLC[0] / .4014 + 10.45, plan.SLC[1] / .64 + 51.15)); ORTE['SL'] = [(*((np.array(o[:2]) - _gc) * plan.SLF + _gc), o[2]) for o in ORTE['SL']]
FLG[-1] = ((FLG[-1][0] - plan.SLC) * plan.SLF + plan.SLC, FLG[-1][1])
KART = {}
TON = {'SH': .30, 'NI': .46, 'NW': .46, 'SL': .46, 'HB': 0.}          # wie stark das Gelände in der Landesfarbe getönt ist
def karten_land(neu=False):
    """malt Felder, Wiesen, Wald, Straßen und Ortsflächen von oben (900 Punkte je Einheit) und liefert Raster für Wald, Höhe und Randabstand"""
    from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt, map_coordinates
    PP = 900; f1, f2 = f'{TX}/land.png', f'{TX}/land.npz'
    if neu or not os.path.exists(f1):
        W, H = round((GX1 - GX0) * PP), round((GY1 - GY0) * PP); R_ = np.random.default_rng(5); px = lambda P: [((x - GX0) * PP, (GY1 - y) * PP) for x, y in P]
        ma = Image.new('L', (W, H), 0); d = ImageDraw.Draw(ma); hb = Image.new('L', (W, H), 0); dh = ImageDraw.Draw(hb)
        for k in WAHL:
            for p in ringe(k):
                d.polygon(px(p[0]), fill=255)
                if k == 'HB': dh.polygon(px(p[0]), fill=255)
        for k in ('NI',):          # Fuge um Bremen
            for l in ringe(k)[0][1:]: d.line(px(l + l[:1]), fill=0, width=6)
        ma, hb = np.asarray(ma) > 127, np.asarray(hb) > 127; rand = distance_transform_edt(ma) / PP
        S = np.c_[R_.uniform(GX0, GX1, 2600), R_.uniform(GY0, GY1, 2600)]; keep = [0]
        T = cKDTree(S); weg = set()
        for i, n in enumerate(T.query_ball_point(S, .042)):
            if i not in weg: weg.update(j for j in n if j != i)
        S = S[[i for i in range(len(S)) if i not in weg]]; T = cKDTree(S * (1, 1.25)); yy, xx = np.mgrid[0:H, 0:W]; X = xx / PP + GX0; Y = GY1 - yy / PP
        ns = lambda s_, sd: (lambda q: (q - q.mean()) / q.std())(zoom(gaussian_filter(np.random.default_rng(sd).normal(size=(H // 9 + 3, W // 9 + 3)), s_), 9, order=1)[:H, :W])
        wx, wy = ns(5, 1) * .006, ns(5, 2) * .006; dd, ii = T.query(np.stack([(X + wx).ravel(), ((Y + wy) * 1.25).ravel()], 1), k=2); naht = ((dd[:, 1] - dd[:, 0]) * .5).reshape(H, W); ii = ii[:, 0].reshape(H, W)
        pal = [('#7c9444', .055, 4), ('#8aa04c', .03, 4), ('#6c883c', .04, 3), ('#93a552', .03, 3), ('#c4a95a', .10, 2), ('#d2ba6c', .08, 2), ('#8b6b48', .16, 1.2), ('#d3bf3e', .06, 1.0), ('#5d7c38', .09, 2)]; pr = np.array([p[2] for p in pal], float); art = R_.choice(len(pal), len(S), p=pr / pr.sum()); C = np.array([hexrgb(p[0]) for p in pal], float)[art] * R_.uniform(.92, 1.08, (len(S), 1)); st = np.array([p[1] for p in pal])[art]; w = R_.uniform(0, math.pi, len(S)); fr = R_.uniform(520, 760, len(S))
        img = C[ii]; ph = (X * np.cos(w[ii]) + Y * np.sin(w[ii])) * fr[ii]; img = img * (1 + (st[ii] * np.sin(ph))[..., None]); g1, g2, g3 = ns(1.3, 3), ns(4, 4), ns(22, 6); img *= (1 + .035 * g1 + .045 * g2)[..., None]
        he = np.clip((.0034 - naht) / .0022, 0, 1)[..., None]; img = img * (1 - he * .8) + np.array(hexrgb('#4d6a30')) * he * .8
        # Wald
        wald = np.clip((g3 + .35 * g2 - 1.05) / .10, 0, 1); 
        for cx, cy, r in [(*SITZE[k], .19) for k in SITZE] + EBEN: wald *= np.clip((np.hypot(X - cx, Y - cy) - r) / .03, 0, 1)
        wald *= np.clip((np.hypot(X - HBC[0], Y - HBC[1]) - .30) / .03, 0, 1); wald *= np.clip((rand - .010) / .006, 0, 1); img = img * (1 - wald[..., None]) + np.array(hexrgb('#4a5f2c')) * wald[..., None]
        # Orte, Straßen, Uferstreifen
        L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L); O_ = Image.new('L', (W, H), 0); do = ImageDraw.Draw(O_); U = Image.new('L', (W, H), 0); du = ImageDraw.Draw(U); Sx = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(Sx)
        for k in ('NI', 'NW', 'SH', 'SL'):
            Q_ = [np.array(geo(*o[:2])) for o in ORTE[k]] + ([HBC] if k == 'NI' else [])
            for i, p in enumerate(Q_):
                for j in sorted(range(len(Q_)), key=lambda j: np.hypot(*(Q_[j] - p)))[1:3]:
                    a, b_ = p, Q_[j]; m_ = (a + b_) / 2 + np.array((-(b_ - a)[1], (b_ - a)[0])) * .14 * (1 if (i + j) % 2 else -1); P = [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * m_ + t * t * b_) for t in np.linspace(0, 1, 40)]; d.line(px(P), fill=255, width=9, joint='curve'); ds.line(px(P), fill=255, width=1)
        for k in ORTE:
            for lo, la, g in ORTE[k]:
                c = geo(lo, la)
                for _ in range(9): q = R_.normal(size=2) * .022 * (.5 + g); r = .030 * (.4 + g) * R_.uniform(.5, 1.); do.ellipse([*px([(c[0] + q[0] - r, c[1] + q[1] + r * .8)])[0], *px([(c[0] + q[0] + r, c[1] + q[1] - r * .8)])[0]], fill=255)
        for P, b_ in FLG: du.line(px([tuple(p) for p in P]), fill=255, width=round((b_ + .010) * PP), joint='curve')
        soft = lambda im, s_: gaussian_filter(np.asarray(im, np.float32) / 255, s_)[..., None]; o_ = soft(O_, 5) * .8; img = img * (1 - o_) + np.array(hexrgb('#b7aa92')) * o_; l_ = soft(L, .9); img = img * (1 - l_) + np.array(hexrgb('#8f8b84')) * l_ * (1 + .03 * g1[..., None]); s_ = soft(Sx, .5) * .75; img = img * (1 - s_) + 225 * s_; u_ = soft(U, 2.2); img = img * (1 - u_) + np.array(hexrgb('#7f7a4c')) * u_
        # Bremen: Pflasterplatz mit Grünrand; überall schmaler blanker Holzrand
        t = np.asarray(Image.open(f'{D}/g_tex/pflaster_c.png').convert('RGB').resize((330, 330), Image.LANCZOS), float); t = np.tile(t, (H // 330 + 1, W // 330 + 1, 1))[:H, :W]; t = t.mean(2, keepdims=True); t = np.clip((t - t.mean()) * 1.5 + 128, 0, 255) / 128 * np.array(hexrgb('#8d867b')); t *= (1 + .05 * g2)[..., None]; gr = np.clip((.026 + .010 * g2 - rand) / .008, 0, 1)[..., None]; b_ = np.array(hexrgb('#768d42')) * (1 + .07 * g1 + .05 * g2)[..., None]; img = np.where(hb[..., None], t * (1 - gr) + b_ * gr, img)
        fa = Image.new('RGB', (W, H), '#d9bd8c'); df = ImageDraw.Draw(fa)
        for k in ('NI', 'NW', 'SH', 'SL', 'HB'):
            for p in ringe(k): df.polygon(px(p[0]), fill=plan.FARBE[k])
        fa = np.asarray(fa, float); hell = img.mean(2, keepdims=True); mit = hell[ma].mean(); tw = Image.new('L', (W, H), 0); dt = ImageDraw.Draw(tw); [dt.polygon(px(p[0]), fill=round(TON[k] * 255)) for k in ('NI', 'NW', 'SH', 'SL', 'HB') for p in ringe(k)]; wieg = np.asarray(tw, float)[..., None] / 255; img = img * (1 - wieg) + np.clip(fa * (hell / mit) ** .75 * 1.04, 0, 255) * wieg
        kante = np.clip((rand - .0105 - .0010 * g1) / .002, 0, 1)[..., None]; img = img * kante + fa * (1 - kante); Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f1)
        ort = gaussian_filter(np.asarray(O_, np.float32) / 255, 3); fl = distance_transform_edt(np.asarray(U) < 128) / PP; q = 3; np.savez_compressed(f2, wald=wald[::q, ::q].astype(np.float16), rand=rand[::q, ::q].astype(np.float32), ort=ort[::q, ::q].astype(np.float16), fluss=fl[::q, ::q].astype(np.float32), strasse=(distance_transform_edt(np.asarray(L) < 128) / PP)[::q, ::q].astype(np.float32), naht=naht[::q, ::q].astype(np.float32))
    z = np.load(f2); PQ = PP / 3
    def lies(name, x, y): x, y = np.asarray(x, float), np.asarray(y, float); r = map_coordinates(z_[name], [np.atleast_1d((GY1 - y) * PQ), np.atleast_1d((x - GX0) * PQ)], order=1, mode='nearest'); return r if x.ndim else float(r[0])
    z_ = {k: z[k].astype(np.float32) for k in z.files}; KART['lies'] = lies; return f1
EBEN = [(*plan.SAEULEN[k], .165) for k in ('SH', 'NW', 'NI', 'HB')] + [(x, y, {'leuchtturm': .10, 'holstentor': .11, 'dom': .15, 'foerderturm': .08, 'muehle': .10, 'musikanten': .06}[n]) for n, (x, y, l) in plan.WZ.items() if l]
def hoehe(x, y, k=None):
    """Geländehöhe über der Holzplatte"""
    x, y = np.asarray(x, float), np.asarray(y, float); L = KART['lies']; g = lambda cx, cy, s_, h: h * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / s_ ** 2)
    h = .006 + .004 * np.sin(x * 21 + 2 * np.sin(y * 9)) * np.sin(y * 17 + x * 5) + g(*geo(10.45, 51.80), .13, .075) + g(*geo(9.6, 51.75), .10, .030) + g(*geo(8.35, 51.18), .22, .085) + g(*geo(7.7, 50.95), .14, .050) + g(*geo(8.7, 51.95), .09, .030) + g(*geo(7.05, 49.52), .10, .035) + g(*geo(6.4, 50.6), .12, .05) + g(*geo(9.95, 53.02), .09, .015)
    fl = .5 + .5 * np.sin(x * 47 + 3 * np.sin(y * 31)) * np.sin(y * 53); h = h * (.80 + .35 * fl); r = L('rand', x, y); f = np.clip(L('fluss', x, y) / .035, 0, 1); h = h * np.clip(r / .05, 0, 1) ** .8 * f ** 1.3
    for a, (cx, cy) in SITZE.items(): d = np.hypot(x - cx, y - cy); h = h * (np.clip((d - .165) / .10, 0, 1) ** 1.2 if a != 'HB' else np.clip((d - .25) / .1, 0, 1))
    for cx, cy, r in EBEN: d = np.hypot(x - cx, y - cy); h = h * np.clip((d - r) / .08, 0, 1) ** 1.2
    return h
def zugboden(P, b_, m, z=None, name='fluss', auf=.0024):
    """Band auf dem Gelände (Fluss aus Harz)"""
    P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.stack([-T[:, 1], T[:, 0]], 1); w = b_ * (1 + .12 * np.sin(np.arange(len(P)) * .9)) / 2; Q_ = np.stack([P + N_ * (w * q)[:, None] for q in (-1, -.6, 0, .6, 1)], 0); hz = np.array([.0, .0012, .0018, .0012, 0]); V = [(x, y, z + auf + hz[i]) for i in range(5) for x, y in Q_[i]]; n = len(P); F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(4) for j in range(n - 1)]; return V, F
def innen(P, d):
    """Umriss um d nach innen schieben (Eckpunkt-Normalen)"""
    P = np.array(P); a = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); N_ = np.stack([-T[:, 1], T[:, 0]], 1); N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9; return P + N_ * d * (1 if a > 0 else -1)
def in_poly(P, R_):
    """liegen Punkte im Umriss (gerade-ungerade)"""
    P = np.asarray(P); c = np.zeros(len(P), bool)
    for r in R_:
        A = np.array(r); B = np.roll(A, -1, 0)
        for (x0, y0), (x1, y1) in zip(A, B):
            if y0 == y1: continue
            k = ((y0 > P[:, 1]) != (y1 > P[:, 1])) & (P[:, 0] < (x1 - x0) * (P[:, 1] - y0) / (y1 - y0) + x0); c ^= k
    return c
def gelaende(k, zt, m, schritt=.016):
    V, F, U = [], [], []
    for p in ringe(k):
        R_ = [innen(r, .0025 if i == 0 else -.0025) for i, r in enumerate(p)]; B = np.concatenate(R_); lo, hi = B.min(0), B.max(0); gx, gy = np.meshgrid(np.arange(lo[0], hi[0], schritt), np.arange(lo[1], hi[1], schritt)); G = np.stack([gx.ravel() + (np.arange(gx.shape[0]) % 2 * schritt / 2).repeat(gx.shape[1]), gy.ravel()], 1); G = G[in_poly(G, R_)]; G = G[KART['lies']('rand', G[:, 0], G[:, 1]) > schritt * .45] if len(G) else G
        E_, o = [], 0
        for r in R_: n = len(r); E_ += [(o + i, o + (i + 1) % n) for i in range(n)]; o += n
        P = np.concatenate([B, G]) if len(G) else B; v, _, f, _, _, _ = delaunay_2d_cdt([Vector(q) for q in P], E_, [], 0, 1e-6); v = np.array(v); f = [t for t in f]; c = np.array([v[list(t)].mean(0) for t in f]); ok = in_poly(c, R_); z = hoehe(v[:, 0], v[:, 1], k); b_ = len(V); V += [(x, y, zt + .0016 + h) for (x, y), h in zip(v, z)]; F += [tuple(i + b_ for i in t) for t, q in zip(f, ok) if q]
    me = bpy.data.meshes.new('land_' + k); me.from_pydata(V, [], F); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update()
    if me.polygons and me.polygons[0].normal.z < 0: me.flip_normals()
    return link(bpy.data.objects.new('land_' + k, me))
def platte_(name, Rl, z0, z1, m, bev=.004, weit=0.):
    """ausgesägte Holzplatte mit gebrochenen Kanten; Rl = Umrisse mit Löchern"""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; h = (z1 - z0) / 2; cu.extrude = h - bev; cu.bevel_depth = bev; cu.bevel_resolution = 2; cu.offset = weit - bev; cu.materials.append(m)
    for r in Rl: sp = cu.splines.new('POLY'); sp.points.add(len(r) - 1); sp.points.foreach_set('co', [c for x, y in r for c in (x, y, 0, 1)]); sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.location = (0, 0, (z0 + z1) / 2); return o
def rechteckschnitt(P, x0, x1, y0, y1):
    """Umriss auf ein Rechteck zuschneiden"""
    for a, s_, g in ((0, 1, x0), (0, -1, x1), (1, 1, y0), (1, -1, y1)):
        out = []
        for i in range(len(P)):
            p, q = P[i - 1], P[i]; ip, iq = s_ * (p[a] - g) >= 0, s_ * (q[a] - g) >= 0
            if ip != iq: t = (g - p[a]) / (q[a] - p[a]); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            if iq: out.append(tuple(q))
        P = out
        if not P: return []
    return P

# =====================================================================  Modellmaterialien
def flock_mat():
    """beflocktes Gelände: Farbe aus der gemalten Karte, darüber feine Fasern"""
    def f(nt, b):
        k = K(nt); L = nt.links; P = k.xyz(k.geo('Position')); u = k.m('DIVIDE', k.m('SUBTRACT', P[0], GX0), GX1 - GX0); v = k.m('DIVIDE', k.m('SUBTRACT', P[1], GY0), GY1 - GY0); im = bpy.data.images.load(f'{TX}/land.png', check_existing=True); c = k.bild(im, u, v)
        n1 = _rau(nt, _map(nt, (1, 1, 1)), 330., 3, .3, .7); n2 = _rau(nt, _map(nt, (1, 1, 1)), 900., 2, .3, .7); L.new(_mal(nt, c, k.m('ADD', k.glatt(n1, 0., 1., .74, 1.12), k.glatt(n2, 0., 1., -.10, .10))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Sheen Weight'].default_value = .25; b.inputs['Specular IOR Level'].default_value = .2; L.new(_bump(nt, n2, .5, .002, _bump(nt, n1, .75, .004)), b.inputs['Normal'])
    return G_('ni_flock', f)
def harz_mat(name, c1, c2, rough=.05):
    """klares, leicht gefärbtes Gießharz mit sanften Wellen"""
    def f(nt, b):
        k = K(nt); L = nt.links; g = _rau(nt, _map(nt, (1, 1, 1)), 2.2, 4, .3, .7); w = _rau(nt, _map(nt, (1, 1.6, 1)), 16., 4, .25, .75, verz=.8); L.new(k.mix(k.m('ADD', k.m('MULTIPLY', g, .75), k.m('MULTIPLY', w, .25)), c1, c2), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .03; L.new(_bump(nt, w, .22, .006), b.inputs['Normal'])
    return G_(name, f)

# =====================================================================  Häuser, Bäume, Kleinteile
def haus_netz(i):
    """Modellhäuschen (Breite rund 1): Sockel, Putz oder Backstein, Fenster, Tür, Satteldach mit Überstand, Schornstein"""
    W = ('#efe6d4', '#b5583c', '#e6d3ae', '#d8dcd6', '#a94f38', '#f1ead9')[i % 6]; Dc = ('#a4452f', '#5b4a44', '#8f3b2b', '#b0553a', '#4a4b52', '#97402d')[i % 6]; b = Bau(f'haus{i}'); w, d, h, g = ((1., .72, .52, .44), (1.25, .7, .5, .46), (.85, .85, .74, .40), (1.5, .74, .56, .48), (.8, .7, .62, .52), (1.1, .8, .9, .42))[i % 6]
    mw, md, mf, mr, ms_ = M('ni_w' + W, W, .85, bump=.1, bscale=30), M('ni_d' + Dc, Dc, .7, bump=.5, bscale=22), M('ni_fenster', '#26313a', .15, coat=1.), M('ni_rahmen', '#f3efe6', .6), M('ni_sockel', '#8a8378', .9)
    b.box((w + .03, d + .03, .09), (0, 0, .045), ms_); b.box((w, d, h), (0, 0, h / 2 + .02), mw); b.prisma([(-d / 2, h + .02), (d / 2, h + .02), (0, h + g)], -w / 2, w / 2, mw, 'x'); u = .09; sl = g / (d / 2)
    for s_ in (-1, 1): a = np.array((0, h + g + .015)); e = np.array((s_ * (d / 2 + u), h - u * sl + .035)); n = np.array((s_ * g, d / 2)); n = n / np.linalg.norm(n) * .05; b.prisma([tuple(a), tuple(e), tuple(e + n), tuple(a + np.array((0, .062)))][::s_], -w / 2 - u, w / 2 + u, md, 'x')
    b.box((.13, .13, .34), (w * .22, d * .18, h + g * .85), M('ni_schornstein', '#8b5646', .9)); nx = max(2, round(w / .36)); et = 2 if h > .7 else 1
    for s_ in (-1, 1):
        for j in range(nx):
            for e in range(et):
                x = (j + .5) / nx * w - w / 2; z = .30 + e * .36; tu = s_ < 0 and j == nx // 2 and e == 0
                if tu: b.box((.15, .02, .30), (x, s_ * (d / 2 + .004), .18), M('ni_tuer', '#5a3a26', .5))
                else: b.box((.17, .02, .20), (x, s_ * (d / 2 + .003), z), mr); b.box((.13, .02, .16), (x, s_ * (d / 2 + .007), z), mf)
        b.box((.02, .15, .19), (s_ * (w / 2 + .004), 0, h + g * .28), mr); b.box((.02, .11, .15), (s_ * (w / 2 + .008), 0, h + g * .28), mf)
    return b.netz()
def turm_netz(i=0):
    """Stadtkirche"""
    b = Bau(f'kirche{i}'); mw, md = M('ni_wkirche', '#d9c8a6' if i else '#a9553c', .85), M('ni_dkirche', '#4f7a6a' if i == 0 else '#7a3528', .6); b.box((1.5, .7, .8), (.5, 0, .4), mw); b.prisma([(-.42, .78), (.42, .78), (0, 1.35)], -.3, 1.3, md, 'x'); b.box((.6, .6, 1.7), (-.45, 0, .85), mw); b.dreh([(.46, 1.68), (.40, 1.74), (.0, 3.1)], (-.45, 0, 0), md, 4, glatt=False, a0=math.pi / 4); mf = M('ni_fenster', '#26313a', .15, coat=1.)
    for z in (.7, 1.3): [b.box((.12, .02, .28), (-.45, s_ * .302, z), mf) for s_ in (-1, 1)]; b.box((.02, .12, .28), (-.752, 0, z), mf)
    for x in (.1, .5, .9): [b.box((.13, .02, .42), (x, s_ * .352, .42), mf) for s_ in (-1, 1)]
    return b.netz()
def laub(): return [laubmat('ni_laub' + str(i), a, c, .35) for i, (a, c) in enumerate((('#4c6a24', '#8aa53e'), ('#3f5c26', '#6f8f38'), ('#5d7426', '#a3ad45')))]
def orte_streuen(k, zt):
    R_ = np.random.default_rng(sum(map(ord, k))); P = [[] for _ in range(6)]; L = KART['lies']; bel = []
    for n, (lo, la, g) in enumerate(ORTE[k]):
        c = np.array(geo(lo, la)); s_ = .0165; a0 = R_.random() * math.pi; Z = round(16 + 46 * g)
        for v in range(Z * 7):
            q = c + R_.normal(size=2) * .034 * (.45 + g); o = np.round((q - c) / .030) * .030; q = c + o + R_.normal(size=2) * .003
            if len(bel) and min(np.hypot(*(q - e)) for e in bel) < .0275: continue
            if L('rand', *q) < .022 or L('fluss', *q) < .012 or L('strasse', *q) < .010 or np.hypot(*(q - np.array(SITZE[k]))) < .165 or np.hypot(*(q - HBC)) < .27 or not frei(k, q): continue
            bel.append(q); P[R_.integers(6)].append((q[0], q[1], zt + .0010 + float(hoehe(*q)), a0 + (math.pi / 2 if R_.random() < .35 else 0) + R_.normal() * .08, s_ * R_.uniform(.85, 1.2)))
            if sum(1 for e in bel) > 900 or v > Z * 7 - 2: break
        if g >= .5:
            for v in range(30):
                q = c + R_.normal(size=2) * .02
                if all(np.hypot(*(q - e)) > .034 for e in bel) and L('rand', *q) > .03 and L('fluss', *q) > .016 and frei(k, q): bel.append(q); kopie(TEILE['kirche'][n % 2], (*q, zt + float(hoehe(*q))), a0, .0195); break
    for i, p in enumerate(P):
        if p: streuen(f'haeuser_{k}{i}', TEILE['haus'][i], [(x, y, z, a, s_) for x, y, z, a, s_ in p])
SPERR = {k: [(x, y, r + .015) for x, y, r in EBEN] for k in WAHL}          # Kreise (x, y, r), in denen Schilder, Fahnen und Wahrzeichen stehen
def frei(k, q): return all(math.hypot(q[0] - x, q[1] - y) > r for x, y, r in SPERR[k])
def baeume_streuen(k, zt, dichte=1.):
    R_ = np.random.default_rng(3 + sum(map(ord, k))); L = KART['lies']; B = np.array([p for q in ringe(k) for p in q[0]]); lo, hi = B.min(0), B.max(0); n = int(5200 * (hi - lo).prod() * dichte * 3); X = np.stack([R_.uniform(lo[0], hi[0], n), R_.uniform(lo[1], hi[1], n)], 1); X = X[in_poly(X, [r for p in ringe(k) for r in p])]; w = L('wald', X[:, 0], X[:, 1]); r = L('rand', X[:, 0], X[:, 1]); f = L('fluss', X[:, 0], X[:, 1]); o = L('ort', X[:, 0], X[:, 1]); na = L('naht', X[:, 0], X[:, 1]); st = L('strasse', X[:, 0], X[:, 1])
    p = np.where(w > .5, .95, np.where(na < .0035, .20, .003) + np.where((f < .016) & (f > .006), .20, 0) + np.where(o > .3, .05, 0)); ok = (R_.random(len(X)) < p) & (r > .013) & (f > .006) & (st > .008); X, w = X[ok], w[ok]; g = {}; A = []; lok = {}
    for q, ww in zip(X, w):          # Mindestabstand über ein Raster
        c = (int(q[0] / .017), int(q[1] / .017)); d0 = .0150 if ww > .5 else .024
        if any(np.hypot(*(q - e)) < d0 for i in (-1, 0, 1) for j in (-1, 0, 1) for e in lok.get((c[0] + i, c[1] + j), ())) or np.hypot(*(q - np.array(SITZE[k]))) < (.215 if k == 'HB' else .178) or np.hypot(*(q - HBC)) < (.0 if k == 'HB' else .235) or not frei(k, q): continue
        lok.setdefault(c, []).append(q); A.append(q)
    if not A: return
    A = np.array(A); z = hoehe(A[:, 0], A[:, 1]); na_ = _hoch(A); a = np.where(R_.random(len(A)) < .15 + .7 * na_, 3 + R_.integers(0, 2, len(A)), R_.integers(0, 3, len(A)))
    for i in range(5):
        s_ = a == i
        if s_.any(): streuen(f'baeume_{k}{i}', TEILE['baum'][i], [(x, y, zt + h - .0005, R_.random() * TAU, R_.uniform(.78, 1.25)) for (x, y), h in zip(A[s_], z[s_])])
def _hoch(A): return np.clip(hoehe(A[:, 0], A[:, 1]) / .05, 0, 1)
TEILE = {}
def teile_bauen():
    l = laub(); nd = laubmat('ni_nadel', '#23402a', '#3f6236', .2); ri = M('ni_rinde', '#5a4632', .9); H = .040
    TEILE['baum'] = [baum_netz(1, H, .034, 1500, .0024, l[0], ri), baum_netz(2, H * .9, .036, 1500, .0024, l[1], ri), baum_netz(3, H * 1.15, .030, 1400, .0024, l[2], ri), baum_netz(4, H * 1.35, .024, 1600, .0022, nd, ri, 'nadel'), baum_netz(5, H * 1.15, .022, 1400, .0022, nd, ri, 'nadel')]; TEILE['haus'] = [haus_netz(i) for i in range(6)]; TEILE['kirche'] = [turm_netz(0), turm_netz(1)]


def karte():
    """Brett, Meer, Nachbarländer, flache Länder und die fünf Wahlländer mit Gelände, Flüssen, Orten und Bäumen"""
    karten_land(); teile_bauen(); fm = flock_mat(); hz = harz_mat('ni_fluss', '#2f6f78', '#5d9a96'); see = harz_mat('ni_see', '#3d6f7d', '#6f9da2', .07); tief = M('ni_fuge', '#6b4a2e', .8)
    bx0, bx1, by0, by1 = plan.BRETT; brett = birke('ni_brett', 'x', '#e2cda4', '#cbb084', lage_=.0125, sc=.7); platte_('brett', [[tuple(p) for p in rr(bx1 - bx0, by1 - by0, .05, 8) + ((bx0 + bx1) / 2, (by0 + by1) / 2)]], plan.ZTISCH, -.0005, brett, .006)
    e = .055; platte_('see', [[tuple(p) for p in rr(bx1 - bx0 - 2 * e, by1 - by0 - 2 * e, .02, 5) + ((bx0 + bx1) / 2, (by0 + by1) / 2)]], -.004, .0035, see, .0015); nb = birke('ni_nachbar', 'y', '#dcc9a6', '#c8b089', lage_=.011, sc=.9)
    for n in KA['neighbors']:
        for p in n['polys']:
            q = rechteckschnitt([tuple(v) for v in p[0]], bx0 + e + .004, bx1 - e - .004, by0 + e + .004, by1 - e - .004)
            if len(q) > 2: platte_('nachbar', [q] + [[tuple(v) for v in l] for l in p[1:] if all(bx0 + e < v[0] < bx1 - e and by0 + e < v[1] < by1 - e for v in l)], .0, .022, nb, .003)
    toene = [('#ecdcbd', '#dac39b'), ('#e5cfa6', '#cfb081'), ('#dfc398', '#c5a16f'), ('#efe2c8', '#dfcdaa')]; i = 0
    for k in LD:
        R_ = ringe(k)
        for p in R_: platte_('sockel_' + k, p[:1], .0, .016, tief, .002, .006)
        if k in WAHL: continue
        m = birke(f'ni_furnier{i % 4}{i % 2}', 'xy'[i % 2], *toene[i % 4], lage_=.0125); i += 1
        for p in R_: platte_('land_' + k, p, .012, ZF, m, .0035)
    for k in WAHL:
        zt = ZB if k == 'HB' else ZT; bl = M('sw_block_' + k, plan.FARBE[k], .42, coat=.35, bump=.04, bscale=60)
        for p in ringe(k): platte_('block_' + k, p, .010, zt, bl, .0025)
        gelaende(k, zt, fm)
        if k == 'SH': x, y, _ = plan.WZ['leuchtturm']; g = plan.WZG['leuchtturm']; platte_('halbinsel', [[(x + .131 * g * math.cos(a), y + .093 * g * math.sin(a)) for a in np.arange(48) / 48 * TAU]], .004, zt + .004, bl, .0025)          # Halbinsel unter dem Leuchtturm
    hbr = [ringe('HB')[0][0]]
    for P, b_ in FLG:          # Flüsse nur dort, wo sie über Wahlländer laufen
        r = KART['lies']('rand', P[:, 0], P[:, 1]); ok = (r > .004) & ~in_poly(P, hbr); i = 0
        while i < len(P):
            if not ok[i]: i += 1; continue
            j = i
            while j < len(P) and ok[j]: j += 1
            if j - i > 3: V, F = zugboden(P[max(0, i - 1):min(len(P), j + 1)], b_, hz, ZT); me = bpy.data.meshes.new('fluss'); me.from_pydata(V, [], F); me.materials.append(hz); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); (me.polygons[0].normal.z < 0) and me.flip_normals(); link(bpy.data.objects.new('fluss', me))
            i = j
    for k in WAHL: zt = ZB if k == 'HB' else ZT; orte_streuen(k, zt); baeume_streuen(k, zt, {'SH': 2.2, 'SL': 1.4}.get(k, .8))
