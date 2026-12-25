# S2 „Flugplatz, Gullydeckel, Sprengung, 6.000 Sperren, Sturz“ (S1_AUS … S2_AUS). Blick dem Jet hinterher, der gerade über die Kamera gerollt ist; dasselbe goldene Gegenlicht wie in S1.
from s2_teile import *
from wege import hermite
DP = (0., 2., 0.); STECKT = int(__import__('os').environ.get('STECKT', 1)); A, E = S1_AUS, S2_AUS; TB = 14.17          # TB = Zündung auf „sprengen“
def tau(t):
    """Zeit nach der Zündung: Knall, kurzes Schweben, dann läuft alles rückwärts wieder an seinen Platz (nie passiert)"""
    if t <= TB or t >= TB + 1.22: return 0.
    u = t - TB; return hermite_(u, ((0, 0, 1.25), (.50, .47, .30), (.68, .50, 0.), (.86, .46, -.55), (1.22, 0., -1.75)))
def hermite_(u, K):
    for (a, p, m0), (b, q, m1) in zip(K, K[1:]):
        if u <= b: h = b - a; x = (u - a) / h; return max(0., p * (2*x**3 - 3*x**2 + 1) + m0 * h * (x**3 - 2*x**2 + x) + q * (-2*x**3 + 3*x**2) + m1 * h * (x**3 - x**2))
    return K[-1][1]
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 24; R1 = np.random.default_rng(5); dp2 = [(x, 2. + 16 * i, 0) for i in range(1, 26) for x in (-4.3, 0., 4.3)] + [(-4.3, 2., 0), (4.3, 2., 0)]
    W = landschaft(s, 7.5, -10., [DP], sonne=1.55, park=(46, 152), y0=-60, tiefe=0., ri=.42, korridor=False, seed=11); DK, SK = W.D[0]; bpy.data.objects.remove(bpy.data.objects['boden']); PL = platten(bpy.data.objects['fahrbahn'], DP); KR = krater(DP)
    # Schacht: Rohr wie in allen Übergängen, oben mit eigenem Konus unter dem Deckelsitz
    vor = set(bpy.data.objects); td = 17.00; AB = Abstieg(0., 2., 0., td, E, h0=1.75, v0=3.0); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in vor and o.name.startswith('konus')]; ko = lathe('konus', [(RR, -.62), (RR - .01, -.58), (.42, -.28), (.42, -.125)], [bpy.data.materials['rohrbeton']], 96); ko.location = DP; TU = [o for o in bpy.data.objects if o not in vor]; TU0 = [o.location.z for o in TU]; RG = [o for o in bpy.data.objects if o.name.startswith(('ring', 'sitz')) and o not in TU and o.type == 'MESH' and o.name != 'region']
    # weitere Deckel in der Straße und ihre Ringe
    e = empty('dk'); a_, b_ = deckel(); a_.parent = e; dn = netz([e], 'deckelnetz'); rm, rv = ring_netz(); sm = strahl_netz(); hm, hv = rotschein('ringschein'); hm0, hv0 = rotschein('ringschein0'); RI = []
    for x, y, z in [DP] + dp2:
        if (x, y) != (DP[0], DP[1]) and y > 2: kopie(dn, (x, y, .010), R1.random() * 6, 1, 'deckel_fern')
        o = kopie(rm, (x, y, 0), 0, 1, 'ring_rot'); k = karte('ringschein', hm0 if (x, y) == (0., 2.) else hm); k.location = (x, y, .03 + y * .0004); b = kopie(sm, (x, y, 0), 0, 1, 'strahl'); b.visible_shadow = False; RI.append((o, k, b, y, abs(x) / 4.3))
    # Leitplanke: nur das vorderste Element steckt sich in seine Hülsen und kommt wieder heraus; die übrigen liegen neben der Fahrbahn. Eine ganze Reihe sah so aus, als würde der Jet durch die Leitplanke fahren
    pm = planke_netz(); K = [kopie(pm, (0, 12 + 4 * i, 0), 0, 1, 'planke') for i in range(9)]; huelsen([12 + 4 * i + d for i in range(62) for d in (-1, 1)]); ZR = [(R1.uniform(-.2, .2), R1.uniform(-.4, .4), R1.uniform(.92, 1.1)) for _ in K]
    # Jets: einer rollt aus, einer landet, die übrigen stehen auf den Parkflächen
    J = jet(bremse=.55); licht_jet(J, kraft=0, kam=0.); J.rotation_mode = 'XYZ'; pj = netz([jet(lack=bpy.data.materials['jetlack'])], 'parkjet'); J2 = kopie(pj, (0, -200, 0), math.pi); PK = []
    for q in (-1, 1): PK += [kopie(pj, (q * 27.5, 58 + 15.5 * i, 0), q * -math.radians(48)) for i in range(6)]
    tw = tower_netz(); lk = lkw_netz('#59603a', '#4a5136'); PK += [kopie(tw, (-20.5, 50, 0), .35), kopie(lk, (20.5, 51, 0), -.12), kopie(lk, (41, 70, 0), .12), kopie(lk, (-40, 84, 0), -.1), kopie(lk, (40.5, 104, 0), math.pi), kopie(lk, (-40.5, 118, 0), .05)]; PK0 = [tuple(o.location) for o in PK]
    pz = panzer_netz(); PZ = [(kopie(pz, (0, 0, -60), 0), x, y) for x, y in ((-4.3, 0.), (4.4, 7.), (-4.2, 17.), (4.3, 25.), (-4.3, 36.))]
    RA = []
    for i in range(30): m_, d_, f_ = rauch_mat(f'staub{i}', ('#e8d3b4', '#d7bd9c', '#f1e2c9')[i % 3], seed=i * 2.3); a = TAU * i / 30 * 2 + R1.uniform(-.3, .3); r = (R1.uniform(.2, 1.3), R1.uniform(1.6, 3.4), R1.uniform(3.2, 5.4))[i % 3]; RA.append((karte('staub', m_), d_, f_, r, a, (R1.uniform(5.5, 9.), R1.uniform(3.5, 6.), R1.uniform(1.4, 3.))[i % 3], R1.uniform(.7, 1.25), R1.random() * 6, r / 60))
    QU = []
    for i in range(10): m_, d_, f_ = rauch_mat(f'reifen{i}', '#fff4e2', seed=40 + i * 3.1); QU.append((karte('reifenrauch', m_), d_, f_, (1 if i % 2 else -1), 7.94 + (i // 2) * .05, R1.uniform(.8, 1.25), R1.random() * 6))
    bn = brocken_netze(); BR = []
    for i in range(70): a = R1.random() * TAU; v = R1.uniform(1.5, 6.5); BR.append((kopie(bn[i % 3], (0, 0, -9), 0, R1.uniform(.10, .34), 'brocken'), Vector((math.cos(a) * v, math.sin(a) * v, R1.uniform(6.5, 13.5))), Vector((math.cos(a), math.sin(a), 0)) * R1.uniform(.2, 2.6), Vector((R1.normal(), R1.normal(), R1.normal())).normalized(), R1.uniform(-9, 9)))
    dunst(W.su, 640., c1=(.42, .40, .46), c2=(1.55, .80, .34), aus=[m.name for m in bpy.data.materials if m.name.startswith(('glanz', 'rs', 'staub', 'reifen', 'landelicht', 'sperring', 'ringschein', 'sperrstrahl'))]); cam = camera(44, 2.8); cam.data.clip_end = 2000; cam.data.dof.use_dof = True; hl, an = kopflampe(cam, s); sl = bpy.data.lights.new('schachtlicht', 'POINT'); sl.color = (1., .84, .62); sl.shadow_soft_size = .12; so = link(bpy.data.objects.new('schachtlicht', sl)); so.location = (.0, 1.72, -1.75); s.view_settings.exposure = .12
    def planke(o, y0, u, q, z_):
        """wie in S1: u = 0 steckt in den Hülsen, u = 1,15 liegt neben der Fahrbahn"""
        a, b_, c_ = z_
        if u <= 0: o.location = (0, y0, 0); o.rotation_euler = (0, 0, 0); return
        hub = 1.75 * s5(0, .30, u) * c_ - .5 * 9.0 * max(0, u - .30) ** 2 * .9; sx = q * 19.5 * max(0, min(1, (u - .16) / .92)) ** 1.35; fl = s5(.12, 1.0, u); o.location = (sx * (1 + .08 * b_), y0 + b_ * 2.2 * fl, max(.02, max(hub, .02) + .35 * math.sin(math.pi * fl))); o.rotation_euler = (b_ * .5 * math.sin(math.pi * fl), q * (1.45 * fl), a * 2.6 * fl)
    def hoehe(t): return AB.z(t) if t >= td else hermite(t, 16.6, 3.4, -3.06, td, 1.75, -3.0) if t > 16.6 else spline(KP, t).z      # ohne Stocken in den Sturz: das Tempo vor der Öffnung geht direkt in das Falltempo über
    def pose(t):
        krieg = t > 12.05; x_ = tau(t)
        for o, p in zip(PK, PK0): o.location = p if not krieg else (p[0], p[1], -80)
        for i, o in enumerate(K):
            y0 = 12 + 4 * i; ein = 4.84 + .045 * i; aus = 5.50 + .035 * i; u = 1.15 if i >= STECKT else max(0., (ein - t) * 1.25) if t < (ein + aus) / 2 else (t - aus) * 1.35; planke(o, y0, min(1.15, u), 1 if i % 2 else -1, ZR[i])
            if krieg: o.location = (0, y0, -80)
        # Jet 1 rollt aus (Fortsetzung von S1), Jet 2 landet, danach sind beide weg
        v = t - 2.72; J.location = (0, .86 + 35.4 * v - 1.15 * v * v, .02) if t < 9.0 else (0, 400, -80); J.rotation_euler = (.13 * (1 - ss(2.2, 3.1, t)), 0, math.pi); d2 = t - 7.94; y2 = 60 + 58 * d2 - (2.6 * d2 * d2 if d2 > 0 else 0); J2.location = (0, y2, .02 + (3.3 * -d2 if d2 < 0 else 0)) if 6.2 < t < 9.0 else (0, -300, -80); J2.rotation_euler = (.11 * (1 - ss(8.0, 9.0, t)), 0, math.pi)
        for o, d_, f_, q, t0, sc, ro in QU:
            u = t - t0
            if u <= 0 or t > 9.4: o.location = (0, 0, -50); d_.inputs[1].default_value = 0; continue
            g_ = 1 - math.exp(-u * 3.4); zur_kamera(o, (q * (1.62 + .9 * g_), 61.4 + 58 * (t0 - 7.94) + 5 * g_, .5 + 1.5 * g_ + .5 * u), cam, sc * (.5 + 3. * g_), ro + u * .5); d_.inputs[1].default_value = 1.6 * ss(0, .05, u) * math.exp(-u * 1.3)
        # Panzer rollen heran und laufen mit dem Rückwärtslauf wieder zurück
        weg = 7.5 * (min(t, TB + .55) - 12.3) - 26 * max(0, t - TB - .60) ** 1.4 if krieg else 0.
        for o, x, y in PZ: o.location = (x, 92 + y - weg, 0) if krieg and t < 16.5 else (x, y, -80)
        # Deckel: auf und zu für den Blick hinein, vor der Zündung zu, beim Knall fliegt er hoch, für den Sturz wieder auf
        if t < 11.9: z = -.65 + (t - 9.55) / 1.75 * 1.75
        elif t < 14.: z = 1.1 - (t - 12.42) * 1.9 if t > 12.42 else 1.1
        elif t < 16.: z = -1.
        else: z = (t - 16.42) / .52
        deckel_bewegung(DK, SK, DP, z, 0., 1.)
        if x_ > 0: DK.location = (DP[0] + 1.1 * x_, DP[1] - 1.2 * x_, 14.5 * x_ - 4.905 * x_ * x_); DK.rotation_euler = (7.5 * x_, 2.2 * x_, 0)
        KR.location.z = 0. if x_ > .004 else -30.
        for o, z0 in zip(TU, TU0): o.location.z = z0 if x_ <= .004 else z0 - 14
        for k, o in enumerate(RG): o.location = DP if x_ <= 0 else (DP[0] - .5 * x_, DP[1] - .9 * x_, 6.5 * x_ - 4.905 * x_ * x_); o.rotation_euler = (2.4 * x_, -1.2 * x_, 0)
        for q in PL: platte_stellen(q, x_)
        for o, d_, f_, r, a, v_, sc, ro, dl in RA:
            u = x_ - dl
            if u <= 0: o.location = (0, 0, -50); d_.inputs[1].default_value = 0; continue
            g_ = 1 - math.exp(-u * 4.2); zur_kamera(o, (DP[0] + math.cos(a) * (r + 1.4 * g_), DP[1] + math.sin(a) * (r + 1.4 * g_), -.1 + v_ * g_ * .62), cam, sc * (.45 + 2.9 * g_), ro + u * .8); d_.inputs[1].default_value = 1.35 * ss(0, .05, u); f_.inputs['Location'].default_value[1] = ro + u
        for o, v_, p, ax, w_ in BR: o.location = (DP[0] + p.x + v_.x * x_, DP[1] + p.y + v_.y * x_, v_.z * x_ - 4.905 * x_ * x_ - .1) if x_ > .01 else (0, 0, -40); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion(ax, w_ * x_)
        # Ringe: Welle vom nächsten Deckel bis zum Horizont
        P0 = hoehe(t); hv0.inputs[1].default_value = .8 * ss(1.3, 3.2, P0)
        for o, k, bs, y, q in RI: u = t - (15.42 + .0112 * (max(y, 2) - 2) ** .78 + .05 * q); b_ = ss(0, .10, u) * (1 + .55 * math.exp(-max(0, u) * 9) * math.sin(max(0, u) * 22)) if u > 0 else 0.; o.scale = (max(b_, 1e-4),) * 3; k.scale = (max(b_, 1e-4) * (1.96 + y * .010),) * 3; bs.scale = (max(b_, 1e-4), max(b_, 1e-4), max(1e-4, b_ * (1 + y * .004) * (ss(3.0, 4.3, P0) if y < 3 else 1.)))
        # Kamera
        P = spline(KP, t); P.z = hoehe(t) if 16.6 < t < td else P.z; wi = mono(KW, t); gi = mono(KG, t); cam.data.lens = mono(KL, t); cam.data.dof.aperture_fstop = mono(KB, t); cam.data.dof.focus_distance = max(.5, mono(KF, t))
        if t > td - 1e-6: P = Vector((DP[0], DP[1], AB.z(t))); wi = -90.; gi = 0.
        zi = .016 * math.exp(-(t - 2.72) * 2.2) + .006 * math.exp(-max(0, t - 4.84) * 9) * (t > 4.84) + .05 * math.exp(-max(0, t - TB) * 7) * (t > TB) + .02 * math.exp(-max(0, t - TB - 1.22) * 9) * (t > TB + 1.22); blick(cam, P + Vector((zi * math.sin(t * 61), 0, zi * math.cos(t * 53))), wi, gi); an(max(AB.lampe(t), .85 * ss(16.8, 17.15, t))); sl.energy = 34. * ss(10.9, 11.7, t) * (1 - ss(12.3, 12.7, t)) + 26. * ss(16.5, 16.95, t) * (1 - ss(17.35, 17.7, t))
        lampen(W, t, cam, lambda y_: -9.) if not krieg else lampen(W, 0., cam, lambda y_: 9.)
        s.view_settings.exposure = mono(KE, t) - 2.6 * (1 - ss(2.72, 2.84, t))
    KP = [(2.72, (.90, 2.20, .80)), (3.0, (.90, 2.45, .80)), (3.45, (.86, 4.2, .66)), (4.2, (.70, 7.5, .47)), (4.9, (.64, 8.75, .42)), (5.45, (.62, 8.95, .50)), (6.1, (.40, 5.4, 5.2)), (6.8, (.10, -2.8, 12.6)), (7.5, (0, -7.4, 15.4)), (8.2, (0, -7.2, 12.6)), (8.7, (0, -3.4, 6.6)), (9.2, (0, .1, 1.75)), (9.6, (0, .32, .84)), (10.5, (0, .42, .78)), (11.15, (0, .98, 1.22)), (11.75, (0, 1.72, 1.38)), (12.3, (0, 1.80, 1.22)), (12.9, (0, -1.4, 2.2)), (13.6, (0, -8.6, 3.7)), (14.17, (0, -10.9, 4.2)), (14.9, (0, -11.6, 4.5)), (15.5, (0, -10.9, 4.6)), (16.1, (0, -7.0, 4.5)), (16.6, (0, -.6, 3.4)), (17.0, (0, 2.0, 1.75))]
    KW = [(2.72, 54.), (3.0, 36.), (3.45, 6.), (4.2, 1.6), (4.9, .4), (5.45, .6), (6.1, -9.), (6.8, -15.), (7.6, -17.), (8.2, -21.), (8.7, -36.), (9.2, -38.), (9.6, -17.), (10.5, -17.5), (11.15, -50.), (11.75, -80.), (12.3, -83.), (12.9, -34.), (13.6, -13.5), (14.17, -10.5), (14.9, -10.), (15.5, -11.), (16.1, -17.), (16.6, -52.), (17.0, -90.)]
    KG = [(2.72, 0.), (3.45, 2.), (4.2, 5.), (4.9, 6.6), (5.45, 6.), (6.2, 2.), (7.0, 0.), (17.96, 0.)]; KL = [(2.72, 44.), (4.2, 42.), (5.3, 40.), (6.6, 31.), (7.8, 30.), (9.2, 38.), (10.6, 40.), (12.0, 36.), (13.4, 31.), (17.96, 30.)]
    KB = [(2.72, 2.8), (5.2, 2.6), (6.6, 5.), (8.4, 5.), (9.5, 2.6), (12.2, 3.5), (13.4, 5.6), (17.96, 5.6)]; KF = [(2.72, 6.), (3.4, 14.), (4.0, 5.), (4.5, 2.5), (4.9, 2.35), (5.5, 2.2), (6.3, 30.), (7.4, 60.), (8.3, 22.), (9.2, 2.9), (9.6, 1.9), (10.5, 1.8), (11.15, 1.6), (12.3, 1.5), (12.9, 5.), (13.6, 11.), (15.5, 13.), (16.2, 9.), (16.8, 3.2), (17.2, 2.4), (17.96, 2.4)]
    KE = [(2.72, 1.0), (2.9, .95), (3.12, .05), (3.5, -.22), (5.4, -.22), (6.6, -.46), (8.2, -.42), (9.4, -.12), (12.4, .0), (13.6, -.30), (16.2, -.34), (17.1, 0.), (17.96, .12)]
    lo, lv = lampen_werte(W); pose.mov = [DK, SK] + K + PK + [J, J2, cam] + [z[0] for z in PZ] + lo + [r[0] for r in RA] + [r[0] for r in QU] + [q['o'] for q in PL] + TU + [KR] + RG + [b[0] for b in BR] + [q for r in RI for q in r[:3]]; pose.cam = cam
    pose.vals = lv + [(r[1].inputs[1], 'default_value') for r in RA + QU] + [(cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop'), (cam.data, 'lens'), (s.view_settings, 'exposure'), (hl, 'energy'), (sl, 'energy'), (hv0.inputs[1], 'default_value')]; return pose
