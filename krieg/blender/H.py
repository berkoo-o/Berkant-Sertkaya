# Szene H: Schulhof in Rottenburg und das Krankenhaus darunter (27,96 bis 34,30 s)
from h_teile import *
from scipy.interpolate import PchipInterpolator, CubicSpline
import zeiten as Z
A, E = Z.H_AN, Z.H_AUS
YL, G = 2.10, 9.81                                   # Mitte der Bodenluke, Fallbeschleunigung
def _pc(K): t, x = zip(*K); f = PchipInterpolator(t, x); return lambda q: float(f(min(max(q, t[0]), t[-1])))
def _cs(K, v0=0., v1=0.): t, x = zip(*K); f = CubicSpline(t, x, bc_type=((1, v0), (1, v1))); return lambda q: float(f(min(max(q, t[0]), t[-1])))
def quint(t, t0, z0, v0, t1, z1, v1):
    """Bahn mit Tempo v0 und v1 an den Enden, dort ohne Beschleunigung"""
    h = t1 - t0; u = cl((t - t0) / h); a, b, d = v0 * h, v1 * h, z1 - z0; return z0 + a * u + (10 * d - 6 * a - 4 * b) * u ** 3 + (-15 * d + 8 * a + 7 * b) * u ** 4 + (6 * d - 3 * a - 3 * b) * u ** 5
_FA = {}
def faerben(me, wer, tausch):
    """Kleidungsfarben einer Figur tauschen (Abstufungen bleiben)"""
    if not tausch: return
    if wer not in _FA: _FA[wer] = np.load(f'{D}/figuren.npz')[wer + '_c'].astype(float) / 255
    c = _FA[wer].copy(); r = c.copy()
    for a, b in tausch.items(): a, b = np.array(HT.hexf(a)), np.array(HT.hexf(b)); k = c @ a / (a @ a); g = (np.linalg.norm(c - k[:, None] * a, axis=1) / np.linalg.norm(a) < .05) & (k > .45) & (k < 1.25); r[g] = np.minimum(k[g][:, None] * b, 1)
    me.color_attributes['Col'].data.foreach_set('color', np.concatenate([r ** 2, np.ones((len(r), 1))], 1).astype(np.float32).ravel()); me.update()
MUETZE = {'#d4d0c4': '#35618f'}; JACKE = dict(k0='#d45044', k1='#dca838', k2='#387484', k3='#805094', k4='#588044'); HOSE = dict(k0='#304058', k1='#343c48', k2='#443830', k3='#283038', k4='#2c3440')
def _haende(wer):
    """Mitte zwischen den Händen in den acht Wurflagen (Figur blickt nach −Y)"""
    s = punkte(wer, 'steht'); h = s[:, 2].max() / 1.4; m = [(np.abs(s[:, 0]) > .13 * h) & (s[:, 2] < .62 * h) & (s[:, 2] > .40 * h) & (np.sign(s[:, 0]) == q) for q in (-1, 1)]; R_ = []
    for i in range(8): p = punkte(wer, f'w{i}'); a, b = p[m[0]].mean(0), p[m[1]].mean(0); R_.append((a + b) / 2 + (0, -.030, .0))
    return np.array(R_)

def build(w, h, spp):
    s = reset(w, h, spp, 25); c = s.cycles; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 2; c.transparent_max_bounces = 6; c.sample_clamp_indirect = 4; s.view_settings.exposure = 0.
    cam = camera(LIN, BL); lampe, lamp = kopflampe(cam, s); su, sonne = himmel_tag(29., -124., .26, 1.)
    # Fallrohr: hängt über dem Hof und wird nach dem Fall nach oben aus dem Bild gezogen
    O0 = set(bpy.data.objects); an = Ankunft(0, 4.6, 13., A, 1.7, 1.45); rohr_e = empty('rohr_e'); [parent(o, rohr_e) for o in bpy.data.objects if o not in O0 and o != rohr_e and o.parent is None]
    hinten, vorn = hof(); schnitt(); LA, boden, SO = saal(); dk, sk = luke(YL, ZF); O0 = set(bpy.data.objects); stanzen(boden, 0, YL, ZF, r=.52); ab = Abstieg(0, YL, ZF - .125, 33.46, E, h0=1.325, v0=3.5); SO += [o for o in bpy.data.objects if o not in O0]
    SE = sonne.data.energy
    # Die Sonne scheint nicht in den Saal hinein (sonst stünde ein greller Fleck auf den ersten Betten)
    col = bpy.data.collections.new('ohne_sonne'); [col.objects.link(o) for o in SO]; sonne.light_linking.receiver_collection = col
    for q in col.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    schule(); bm = [laubbaum(3, 7.4, 2.15, 2.5, 12000), laubbaum(8, 9.6, 3.1, 3.0, 15000, .13), laubbaum(12, 6.6, 1.9, 2.3, 10000)]
    for i, x, y, sz, r in ((0, -7.6, 18.6, 1., .3), (0, 7.6, 18.6, 1., 2.1), (1, -15.2, 26.5, 1.1, 1.), (1, 15.2, 26.5, 1.1, 2.6), (1, -19.5, 31., 1.25, .2), (1, 19.5, 31., 1.25, 4.), (1, -13.7, 5.3, 1., 1.7), (1, -16.5, 13.5, .95, 3.), (1, 14.2, 14.5, 1., 5.), (1, 14.5, 4.5, 1.05, .6), (1, -24, 33., 1.2, 2.2), (1, 24, 33., 1.2, 5.2)): kopie(bm[i], (x, y, 0), r, sz)
    bu = [busch_netz(i, .52, 1500) for i in (1, 2, 3)]; R_ = np.random.default_rng(3); [streuen(f'hecke{i}', b_, [(q * x, YS - .55 + R_.normal() * .05, .46, R_.random() * TAU, R_.uniform(.92, 1.12)) for q in (-1, 1) for x in np.arange(3.9 + .16 * i, 12.3, .48)]) for i, b_ in enumerate(bu)]; [kopie(bu[0], (q * 3.86, YS - .55 - 2.55, 1.10), q, 1.0) for q in (-1, 1)]
    beet = Kn('h_beet').fertig('#4a3a2a', .95); quader([(min(q * 3.5, q * 12.6), max(q * 3.5, q * 12.6), YS - .95, YS - .05, 0, .07) for q in (-1, 1)], beet); quader([(min(q * 3.42, q * 12.7), max(q * 3.42, q * 12.7), YS - 1.05, YS - .95, 0, .11) for q in (-1, 1)], M('h_bord', '#a9a59b', .8, bump=.2, bscale=30))
    bl = [blatt_netz(1), blatt_netz(2)]; [streuen(f'blaetter{i}', b_, [(x, y, .004, R_.random() * TAU, R_.uniform(.05, .085)) for x, y in zip(R_.uniform(-12, 12, 90), R_.uniform(.3, 22, 90)) if math.hypot(x, y - 4.6) > 3.5]) for i, b_ in enumerate(bl)]
    bn, kn = bank_netz(), korb_netz(); [kopie(bn, (q * 4.05, 4.6, 0), q * -math.pi / 2) for q in (-1, 1)]; tt = tischtennis_netz(); [kopie(tt, (q * 6.7, 15.3, 0), q * .04) for q in (-1, 1)]; [kopie(kn, (q * 4.05, 6.35, 0), q * -math.pi / 2) for q in (-1, 1)]; rz = [ranzen_netz(a, b) for a, b in (('#2f6fb0', '#e8b83c'), ('#7a52a0', '#58b8a8'), ('#2f8a62', '#f0a040'))]
    [kopie(rz[i], (x, y, 0), r) for i, x, y, r in ((0, 3.62, 3.25, -1.25), (1, 3.70, 3.72, -1.75), (2, -3.64, 3.30, 1.35), (0, -3.72, 5.92, 1.75), (1, 5.0, 15.9, .4), (2, -5.0, 15.75, -.5))]
    kreidestuecke()
    # ---------- Kinder ----------
    mov, vals, tick = [], [], []
    def kind(wer, lagen, ort, r=0., s_=1., f=None, rund=False): f = {**(MUETZE if wer == 'k4' else {}), **(f or {})}; o, stell, we = bewegt(wer, lagen, (ort[0], ort[1], 0), r, s_, rund); faerben(o.data, wer, f); vals.extend(we); return o, stell
    # Ballkreis: k1 → k0 → k2 → k4 → k0
    W_ = [f'w{i}' for i in range(8)]; KR = {}
    for n, (wi, f) in {'k2': (90, None), 'k1': (30, None), 'k3': (150, None), 'k4': (-30, None), 'k0': (210, {JACKE['k0']: '#3b7fc4', HOSE['k0']: '#4a4038'})}.items():
        a = math.radians(wi); P = (3.0 * math.cos(a), 4.6 + 3.0 * math.sin(a)); r = math.atan2(-math.cos(a), math.sin(a)); o, st = kind(n, W_, P, r, 1., f); KR[n] = dict(P=P, r=r, st=st, H=_haende(n))
    def hand(n, u):
        q = KR[n]; u = min(max(u, 0), 6.999); i = int(u); p = q['H'][i] * (1 - u + i) + q['H'][i + 1] * (u - i); ca, sa = math.cos(q['r']), math.sin(q['r']); return np.array([q['P'][0] + ca * p[0] - sa * p[1], q['P'][1] + sa * p[0] + ca * p[1], p[2]])
    # (von, nach, Abwurf, Ankunft, Handhöhe beim Fangen, Aufprall)
    PA = [('k1', 'k0', 28.52, 29.30, 3.9, 0), ('k0', 'k2', 30.02, 30.66, 4.1, 0), ('k2', 'k4', 31.02, 31.66, 4.0, 0), ('k4', 'k0', 32.00, 32.86, 3.1, 1), ('k0', 'k1', 33.4, 34.2, 4., 0)]; AB_, HA, RB = 5.0, 3.6, .115
    U = {n: [(27., .5)] for n in KR}; U['k1'] = [(27., HA)]
    for a, b, t0, t1, fa, _ in PA: U[a] += [(t0 - .35, HA), (t0 - .18, 2.7), (t0, AB_), (t0 + .13, 6.0), (t0 + .34, 4.6), (t0 + .90, .6)]; U[b] += [(t1 - .56, .6), (t1 - .17, fa + .1), (t1, fa), (t1 + .13, fa - .75), (t1 + .32, HA)]
    def saub(K):        # doppelte oder rückwärts laufende Zeitpunkte zusammenfassen
        R2 = [K[0]]
        for t, v in K[1:]:
            while len(R2) > 1 and t - R2[-1][0] < .05: R2.pop()
            R2.append((t, v))
        return R2
    UF = {n: _pc(saub(K) + [(36., K[-1][1])]) for n, K in U.items()}
    FL = []
    for a, b, t0, t1, fa, auf in PA:
        p, q = hand(a, AB_), hand(b, fa); T = t1 - t0
        if not auf: v = (q - p) / T; v[2] += G * T / 2; FL.append((t0, t1, [(t0, p, v)]))
        else:      # Aufprall genau in der Mitte des Wurfs
            tb = T / 2; vz = (RB - p[2] + G * tb * tb / 2) / tb; vi = G * tb - vz; v2 = (q[2] - RB + G * (T - tb) ** 2 / 2) / (T - tb); print('Ball: Stoßzahl', round(v2 / vi, 3))
            vh = (q - p) / T; pb = p + vh * tb; pb[2] = RB; FL.append((t0, t1, [(t0, p, np.array([vh[0], vh[1], vz])), (t0 + tb, pb, np.array([vh[0], vh[1], v2]))])); print('Ball prallt auf bei', round(t0 + tb, 3), 'an', pb.round(2))
    build.flug = FL
    ball_m = Kn('h_ball'); x, y, z = ball_m.xyz(); rl = ball_m.m('MINIMUM', ball_m.m('ABSOLUTE', ball_m.m('SUBTRACT', ball_m.m('ABSOLUTE', z), .045)), ball_m.m('ADD', ball_m.m('ABSOLUTE', x), .0)); ball_m = ball_m.fertig(ball_m.farbe(ball_m.stufe(rl, .0022, .0034, 1., 0.), '#d3121c', '#f6f1e6'), .32, ball_m.bump(ball_m.stufe(rl, .001, .005, 1., 0.), .3, .002), Coat_Weight=.35, Coat_Roughness=.15)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=RB); ball = bpy.context.object; ball.name = 'ball'; ball.data.polygons.foreach_set('use_smooth', [True] * len(ball.data.polygons)); ball.data.materials.append(ball_m); mov.append(ball)
    def ball_ort(t):
        if t < FL[0][0]: return hand('k1', UF['k1'](t)), 0.
        w_ = 0.
        for i, (t0, t1, S_) in enumerate(FL):
            if t < t1 or i == len(FL) - 1 and t >= t1:
                if t >= t0: ts, p, v = [q for q in S_ if q[0] <= t][-1]; q = min(t, t1) - ts; return p + v * q + np.array([0, 0, -G * q * q / 2]), w_ + 9. * (t - t0)
                return hand(PA[i][0], UF[PA[i][0]](t)), w_
            w_ += 9. * (t1 - t0)
    build.ball = ball_ort
    # Läuferpaare auf festen Wegen: Linienzug mit Tempo
    def laeufer(P, wer, v, t0, weg0=0., f=None, s_=1.):
        """P = dichte Punkte, zur Zeit t0 ist der Weg weg0 erreicht"""
        P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o, schr, we = geher(wer, (0, 0, 0), 0., s_, True); faerben(o.data, wer, {**({'#d4d0c4': '#8a3f6a'} if wer == 'k4' else {}), **(f or {})}); vals.extend(we); mov.append(o)
        def st(t): q = weg0 + v * (t - t0); q = min(max(q, .01), L[-1] - .01); x, y = np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1]); a = .12; x2, y2 = np.interp(q + a, L, P[:, 0]), np.interp(q + a, L, P[:, 1]); x1, y1 = np.interp(q - a, L, P[:, 0]), np.interp(q - a, L, P[:, 1]); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.atan2(x2 - x1, -(y2 - y1))); schr(q)
        tick.append(st); return o
    bo_ = lambda cx, cy, r, a0, a1, n=24: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    gerade = lambda a, b, n=30: [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
    W1 = gerade((9, .35), (-4.45, .35)) + bo_(-4.45, .90, .55, 270, 90)[1:] + gerade((-4.45, 1.45), (12, 1.45))[1:]       # am vorderen Rand: erst nach links, dann im Doppelbild nach rechts
    for wer, d, f in (('k1', 0., {JACKE['k1']: '#e98a2e', '#342418': '#7a4a22', '#805038': '#e8c0a0'}), ('k3', -1.35, {JACKE['k3']: '#35a08c', HOSE['k3']: '#3a4a66'})): laeufer(W1, wer, 2.75, 28.98, 9.0 + d, f)
    W2 = gerade((-14, 9.35), (14, 9.35)); [laeufer(W2, wer, 2.7, 31.32, 14. + d, f) for wer, d, f in (('k4', 0., {JACKE['k4']: '#e4c23a'}), ('k2', -1.3, {JACKE['k2']: '#c9739a', '#64402c': '#d8a883'}))]
    W3 = gerade((16, 13.0), (-16, 13.0)); [laeufer(W3, wer, 2.6, 32.3, 15. + d, f) for wer, d, f in (('k0', 0., {JACKE['k0']: '#5aa050'}), ('k1', -1.2, {JACKE['k1']: '#3c70b8'}))]
    # Gruppe rechts, Aufsicht links, Kinder an der Treppe
    def ruht(wer, ort, r, f=None, ph=0., s_=1.): o, st = kind(wer, ['steht', 'steht2'], ort, r, s_, f); tick.append(lambda t: st(.5 + .5 * math.sin(1.5 * t + ph)))
    for i, (wer, dx, dy, f) in enumerate((('k3', -.46, -.30, None), ('k4', .42, -.40, {JACKE['k4']: '#dd8a3a'}), ('k0', .48, .42, {JACKE['k0']: '#4aa79a'}), ('k1', -.38, .50, {JACKE['k1']: '#d9d3c2'}))): ruht(wer, (4.0 + dx, 10.9 + dy), math.atan2(-dx, dy) + .15 * (-1) ** i, f, i * 1.7)
    for i, (wer, x, y, r, f) in enumerate((('k2', -2.3, 17.1, .9, {JACKE['k2']: '#7a63b4'}), ('k1', -1.75, 16.9, -1.0, None), ('k4', 2.0, 17.0, 1.1, None), ('k3', 2.55, 17.25, -.9, {JACKE['k3']: '#3f86c4'}))): ruht(wer, (x, y), r, f, 2 + i)
    ao, ast_ = kind('p9', [f'd{i}' for i in range(8)], (-3.9, 10.9), .28, 1.); tick.append(lambda t: ast_(3.5 + 3.2 * math.sin(.9 * (t - 30.6)))); schr = None
    # ---------- Kamera ----------
    YK = _cs([(29.52, 4.6), (29.95, 4.30), (30.35, 3.20), (30.75, 1.50), (31.1, -.45), (31.45, -3.30), (31.75, -5.30), (32.0, -6.03), (32.25, -6.2), (32.48, -6.08), (32.7, -5.30), (32.95, -3.40), (33.2, -.80), (33.4, 1.00), (33.55, 1.84), (33.71, YL)])
    te = an.ta + 1.5; ZK = _cs([(te, 1.75), (30.5, 1.75), (30.95, 1.88), (31.2, 1.90), (31.5, 1.46), (31.75, .92), (32.0, .53), (32.22, .35), (32.45, .19), (32.62, -.16), (32.8, -1.02), (33.0, -2.03), (33.2, -2.68), (33.46, ZF - .125 + 1.325)], 0., -3.5)
    LK = _pc([(28.51, LIN), (29.6, 27.), (30.6, 26.), (31.1, 24.5), (31.75, 21.6), (32.5, 21.4), (33.0, 23.5), (33.74, LIN)]); SK = _pc([(31.15, 0.), (31.85, -.0417), (32.55, -.0417), (33.05, 0.)])
    BK = _pc([(28.51, BL), (29.3, 3.), (29.75, 1.7), (30.7, 1.7), (31.2, 4.), (31.8, 8.), (32.6, 8.), (33.05, 4.), (33.3, 2.4), (33.5, 2.6), (33.74, BL)]); EK = _pc([(28.4, 0.), (29., 0.), (32.45, 0.), (33.1, .45), (34.4, .45)])
    def zk(t): return an.z(t) if t <= an.ta else quint(t, an.ta, an.zd, -VF, te, 1.75, 0.) if t < te else ZK(t) if t < 33.46 else ab.z(t)
    FK = _pc([(29.75, 1.95), (29.96, 2.25), (30.16, 3.3), (30.42, 4.6), (30.66, 5.5), (31.1, 8.1), (31.6, 8.6), (32.3, 9.0), (32.8, 7.), (33.1, 4.4), (33.25, 2.9), (33.42, 1.85), (33.55, 1.8), (33.74, 2.4)])
    def fokus(t):
        z = zk(t)
        if t < 28.51: return 2.4
        if t < 29.75: return lerp(2.4, max(z - .02, 1.4), ss(28.51, 28.80, t))
        return FK(t)
    def lampen(t):
        aus = 1 - ss(33.74, 33.96, t); sonne.data.energy = SE * aus        # tief im Rohr rechnet nur noch die Kopflampe, sonst rauscht der Deckel unten
        for y, sock, l in LA: u = t - (31.90 + .95 * (1 - math.exp(-(y - 1.) / TAKT / 6))); f = ss(0, .10, u) * (1 + .55 * math.exp(-8 * max(u, 0))) if u > 0 else 0.; sock.default_value = 5.2 * f; l.energy = 40. * f * aus
    def pose(t):
        an.deckel(t); rohr_e.location = (0, 0, 260. * s5(29.3, 29.95, t)); vorn.location = (0, -40. * s5(29.95, 30.95, t), 0)
        # Luke im Mittelgang: gleitet nach +Y (entlang des Gangs)
        a, b = 32.84, 33.42; d = b - a; u = s5(a - .45, a + .10, t); sk.rotation_euler = (0, 0, -u * 4.2); h_ = s5(a, a + .42 * d, t); w_ = s5(a + .25 * d, b, t); dk.location = (0, YL + 1.22 * w_, ZF + .30 * h_ * (1 - .62 * s5(a + .62 * d, b + .05, t)) + .02 * h_); dk.rotation_euler = (-.10 * h_ * (1 - w_), 0, .5 * w_)
        lampen(t); [KR[n]['st'](UF[n](t) + .10 * math.sin(2.1 * t + 1.3 * i)) for i, n in enumerate(KR)]; [f(t) for f in tick]; p, dr = ball_ort(t); ball.location = tuple(p); ball.rotation_euler = (dr * .8, dr * .35, .4)
        wi = -90 + 90 * s5(29.12, 30.95, t) - 90 * s5(32.94, 33.72, t); y = 4.6 if t < 29.52 else YK(t); blick(cam, (0, y, zk(t)), wi); cam.data.lens = LK(t); cam.data.shift_y = SK(t); cam.data.dof.aperture_fstop = BK(t); cam.data.dof.focus_distance = fokus(t); s.view_settings.exposure = EK(t); lamp(max(an.lampe(t), ab.lampe(t), ss(ZF + .45, ZF - .75, zk(t)) if t > 33.4 else 0.))
    pose.mov = [cam, an.d, rohr_e, vorn, dk, sk] + mov; pose.vals = vals + [(cam.data, 'lens'), (cam.data, 'shift_y'), (cam.data.dof, 'aperture_fstop'), (cam.data.dof, 'focus_distance'), (s.view_settings, 'exposure'), (lampe, 'energy'), (sonne.data, 'energy')] + [(l, 'energy') for _, _, l in LA] + [(k, 'default_value') for _, k, _ in LA]; pose.cam = cam; pose.zk = zk; pose(A); return pose
