# S1 „Landung“ (0 … S1_AUS) und ihr Vorlauf (LOOP … ENDE): Er läuft am Schluss im Filmbild von Szene F, das letzte Bild geht nahtlos in das erste über
from autobahn import *
TD = 2.0; DP = (-.90, .95, 0.)
def wolkenrand(mittel=.22):
    """Schleierwolken laufen zum Horizont in ein gleichmäßiges Mittel aus; darunter hatte das Wolkenmuster feine senkrechte Streifen mit harter Oberkante"""
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes, nt.links; mx = next(n for n in N if n.type == 'MIX'); q = mx.inputs[0].links[0].from_socket; sp = next(n for n in N if n.type == 'SEPXYZ')
    mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = .064; mr.inputs['From Max'].default_value = .115; L.new(sp.outputs[2], mr.inputs['Value'])
    v = N.new('ShaderNodeMix'); v.name = 'wolkenrand'; v.data_type = 'FLOAT'; v.inputs[2].default_value = mittel; L.new(mr.outputs[0], v.inputs[0]); L.new(q, v.inputs[3]); L.new(v.outputs[0], mx.inputs[0])
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 24; W = landschaft(s, 7.5, -31., [DP]); su, R1 = W.su, np.random.default_rng(12); DK, SK = W.D[0]
    wolkenrand()
    T = tafel([('P', 2.12, 1.00, 1.42), ('1000 m', 1.08, 2.28, .80)], 5.2, 3.0, 1); T.location = (18.4, 62, 0); T.rotation_euler = (0, 0, -.10); ns = box('notruf', (.42, .42, 1.75), (13.6, 34, .87), mat('notruf', '#f08a12', .4, coat=.5), .08); ns.rotation_euler = (0, 0, .1)
    pm = planke_netz(); n = 62; K = [kopie(pm, (0, 6 + 4 * i, 0), 0, 1, 'planke') for i in range(n)]; huelsen([6 + 4 * i + d for i in range(n) for d in (-1, 1)]); [R1.random(3) for _ in K]      # Zufallsfolge wie in der ersten Fassung, damit der Rauch gleich bleibt
    # Leitplanke: öffnet sich vom Horizont zur Kamera wie ein Reißverschluss, lange bevor der Jet unten ist. Jedes Element kommt einen halben Meter aus den Hülsen, gleitet flach zur Seite und legt sich an den Fahrbahnrand; es bleibt immer unter der Blicklinie zum Jet. Die drei vordersten gehen nach rechts, damit nichts dicht vor der Kamera durchs Bild zieht; drei weiter hinten gehen nach links, weil rechts das weiße Auto fährt
    TL = [.10 + .56 * (1 - math.log((6 + 4 * i) / 6) / math.log(250 / 6)) for i in range(n)]; QL = [-1 if (i % 2 and i > 1) or 74 <= 6 + 4 * i <= 98 else 1 for i in range(n)]
    C = {k: auto_netz(*k) for k in (('#b4231e', 'kombi'), ('#e8ebee', 'limo'), ('#2f5f9e', 'klein'))}; V = [(kopie(C[k], (0, 0, 0)), x, ri, y, v) for k, x, ri, y, v in ((('#b4231e', 'kombi'), -4.35, -1, 31., 43.), (('#e8ebee', 'limo'), -8.05, -1, 15., 38.), (('#2f5f9e', 'klein'), -8.05, -1, -38., 36.), (('#e8ebee', 'limo'), 4.5, 1, 62., 40.))]
    J = jet(bremse=.42, brenner=0.); licht_jet(J); G = []
    for i, (c, st, hart) in enumerate((('#fff0d2', 9., 5.), ('#ffcf8e', .8, 2.4))): m_, v_ = schein_mat(f'glanz{i}', c, st, hart); G.append((karte('glanz', m_), v_, st))
    RA = []
    for i in range(14): m_, d_, f_ = rauch_mat(f'rauch{i}', '#fff4e2', seed=i * 3.1); RA.append((karte('rauch', m_), d_, f_, (1 if i % 2 else -1), TD + (i // 2) * .055, R1.uniform(.8, 1.25), R1.random() * 6))
    dunst(su, 620., c1=(.30, .38, .52), c2=(1.75, .92, .42), aus=[m.name for m in bpy.data.materials if m.name.startswith(('glanz', 'rs', 'rauch', 'landelicht'))]); cam = camera(44, 2.8); cam.data.clip_end = 2000; s.view_settings.exposure = .12
    def jy(t): return 27 + 42 * (TD - t) if t < TD else 27 - 42 * (t - TD) + 4.6 * (t - TD) ** 2
    def pose(tg):
        t = tg - ENDE if tg > ENDE / 2 else tg        # Schleife: das Ende liegt vor dem Anfang
        for i, o in enumerate(K):
            y0 = 6 + 4 * i; u = t - TL[i]; q = QL[i]
            if u <= 0: o.location = (0, y0, 0); o.rotation_euler = (0, 0, 0); continue
            o.location = (q * 10.85 * s5(.09, .62, u), y0, lerp(.50 * s5(0, .17, u), .30, ss(.17, .54, u))); o.rotation_euler = (0, q * math.pi / 2 * s5(.13, .54, u), 0)
        for o, x, ri, y, v in V: o.location = (x, y + ri * v * t, 0); o.rotation_euler = (0, 0, math.pi if ri > 0 else 0)
        y = jy(t); sinkt = max(0, TD - t); z = .02 + 2.5 * sinkt ** 1.25 if t < TD else .02 - .05 * math.exp(-(t - TD) * 5) * math.sin((t - TD) * 16); nase = .13 * (1 - ss(TD + .15, TD + .95, t)); J.location = (0, y, z); J.rotation_euler = (nase, .014 * math.sin(t * 2.3) * (1 if t < TD else .2), 0)
        # Kamera: gleitet im Vorlauf schon ruhig rückwärts, dann rollt der Jet über sie hinweg und sie schaut ihm nach oben nach
        P = spline([(-3.6, (-.92, 5.10, 1.30)), (-2.4, (-.92, 3.52, 1.28)), (-1.2, (-.92, 1.96, 1.235)), (0, (-.92, .4, 1.18)), (1.0, (-.92, -.9, 1.02)), (2.0, (-.90, -1.95, .84)), (2.9, (-.90, -2.2, .80))], t)
        cam.data.lens = 62 - 12 * s5(.9, 2.3, t); wi = kurve([(-3.6, 2.25), (-2.4, 2.3), (-1.2, 2.42), (0, 2.65), (1.4, 4.0), (2.12, 6.5), (2.42, 24.), (2.72, 50.), (2.9, 54.)], t); gi = kurve([(-3.6, -1.1), (-1.2, -.98), (0, -.9), (1.4, -.8), (2.9, -.4)], t)
        zi = .012 * ss(TD, TD + .1, t) * math.exp(-max(0, t - TD) * 2.0) + .010 * math.exp(-((t - 2.65) / .2) ** 2) if t > 0 else 0.; blick(cam, P + Vector((zi * math.sin(t * 61), 0, zi * math.cos(t * 53))), wi, gi)
        ff = lerp(lerp(45., 60., s5(.15, .9, t)), max(5., y - 6 - P.y), s5(1.2, 1.7, t)); ff = lerp(ff, .8, s5(2.35, 2.6, t)); cam.data.dof.focus_distance = max(.6, ff)
        lampen(W, t, cam, lambda y_: 1.18 + (1 - y_ / 340) * .55); deckel_bewegung(DK, SK, DP, 0., 5., 6.)
        lp_ = J.matrix_basis @ Vector((0, -5.55, .98)); d = (cam.location - lp_).length; vor = lp_.y > cam.location.y + 2
        for i, (o, v_, st) in enumerate(G): zur_kamera(o, lp_ + (cam.location - lp_).normalized() * (.8 - .08 * i), cam, (.55 + d * .020, 1.9 + d * .055)[i] if vor else .001); v_.inputs[1].default_value = st * (1 if vor else 0) * (lerp(.55, 1., ss(4, 60, d)) if i == 0 else ss(12, 48, d))
        for o, d_, f_, q, t0, sc, ro in RA:
            u = t - t0; yk = jy(t0) + 1.35
            if u <= 0: o.location = (0, 0, -50); d_.inputs[1].default_value = 0; continue
            g_ = 1 - math.exp(-u * 3.4); zur_kamera(o, (q * (1.62 + .8 * g_), yk + 3.5 * g_ - 1.5 * u, .45 + 1.35 * g_ + .5 * u), cam, sc * (.35 + 2.5 * g_), ro + u * .5); d_.inputs[1].default_value = 1.7 * ss(0, .05, u) * math.exp(-u * 1.55); f_.inputs['Location'].default_value[1] = ro + u * .5
        s.view_settings.exposure = .12 - 2.6 * ss(2.60, 2.71, t)
    lo, lv = lampen_werte(W); pose.mov = [DK, SK] + K + [v[0] for v in V] + [J, cam] + lo + [g_[0] for g_ in G] + [r[0] for r in RA]; pose.cam = cam
    pose.vals = lv + [(g_[1].inputs[1], 'default_value') for g_ in G] + [(r[1].inputs[1], 'default_value') for r in RA] + [(cam.data.dof, 'focus_distance'), (cam.data, 'lens'), (s.view_settings, 'exposure')]; return pose
