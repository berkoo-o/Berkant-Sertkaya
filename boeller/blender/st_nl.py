"""Station „Niederlande“: kleiner Backsteinladen mit Treppengiebel, völlig leere Regale, Wendeschild „Open“ → „Gesloten“, davor zwei Figuren mit Wunderkerzen.
Stellgrößen: zu 0 … 1 (darf etwas über 1 schwingen), funkeln 0 … 1. Beispielablauf 7,9 s; „Gesloten“ ist ab 5,2 s zu lesen."""
from st_laeden_teile import *
W_ZU = 4.55                               # Beginn der Drehung im Beispielablauf
def wende(t, t0=W_ZU, zeta=.52, wd=3.35):
    """gedämpfte Drehung an den Kettchen: läuft weich an, schwingt einmal gut 20 Grad über und pendelt aus (0 → 1)"""
    a = t - t0
    if a <= 0: return 0.
    w = wd / math.sqrt(1 - zeta ** 2); return 1 - math.exp(-zeta * w * a) * (math.cos(wd * a) + zeta * w / wd * math.sin(wd * a))

class Wunderkerze:
    """Sprühende Spitze: Strahlen mit kleinen Verzweigungen als Leuchtstreifen, dazu ein warmer Schein. Hängt nur von t, Ort und Stärke ab."""
    def __init__(s, st, name, n=120, seed=1):
        s.n, s.seed = n, seed; r = np.random.default_rng(seed); s.P = r.uniform(.15, .30, n); s.ph = r.uniform(0, 1, n); s.k = 6; m = n * s.k; me = s.me = bpy.data.meshes.new(name); F = np.arange(m * 6).reshape(m, 6); Q4 = np.concatenate([F[:, [0, 1, 3, 2]], F[:, [2, 3, 5, 4]]]); me.vertices.add(m * 6); me.loops.add(Q4.size); me.polygons.add(len(Q4)); me.loops.foreach_set('vertex_index', Q4.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, Q4.size, 4)); me.update()
        from feuerwerk import glut_mat, punkt_mat
        me.materials.append(glut_mat()); s.at = me.attributes.new('glut', 'FLOAT_COLOR', 'POINT'); s.o = st.an(link(bpy.data.objects.new(name, me))); mp = s.mp = bpy.data.meshes.new(name + '_schein'); mp.from_pydata([(0, 0, 0)] * 8, [], [(0, 1, 2, 3), (4, 5, 6, 7)]); uv = mp.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.tile([-1., -1, 1, -1, 1, 1, -1, 1], 2)); mp.materials.append(punkt_mat()); s.ap = mp.attributes.new('glut', 'FLOAT_COLOR', 'POINT'); s.p = st.an(link(bpy.data.objects.new(name + '_schein', mp)))
        for o in (s.o, s.p): o.visible_shadow = o.visible_diffuse = False
    def setze(s, t, ort, cam, f):
        ort = np.array(ort, float); n = s.n; u_ = t / s.P + s.ph; k = np.floor(u_); u = u_ - k; i = np.arange(n); h = lambda c: np.mod(np.sin(i * 12.9898 + k * 78.233 + c * 37.719 + s.seed * 4.1) * 43758.5453, 1.)
        z = 2 * h(1) - 1; a = TAU * h(2); q = np.sqrt(1 - z * z); D_ = np.stack([q * np.cos(a), q * np.sin(a), z], 1); L = (.075 + .190 * h(3) ** 1.6) * (.35 + .65 * f); weg = lambda v: L * (1 - np.exp(-3.2 * np.clip(v, 0, 1))) / (1 - math.exp(-3.2)); fall = lambda v: -.5 * 5. * (np.clip(v, 0, 1) * s.P) ** 2
        ort_ = lambda v: ort + D_ * weg(v)[:, None] + np.stack([0 * v, 0 * v, fall(v)], 1); A = [ort_(u - .30)]; B = [ort_(u)]; H = [np.clip(1 - u, 0, 1) ** .8 * 1.]; ue = .42 + .22 * h(4); O = ort_(ue); lebt = np.clip((u - ue) / .06, 0, 1) * (1 - np.clip((u - ue) / (1 - ue), 0, 1)) ** 1.1
        for j in range(5): z = 2 * h(10 + j) - 1; a = TAU * h(20 + j); q = np.sqrt(1 - z * z); d = np.stack([q * np.cos(a), q * np.sin(a), z], 1) + D_ * .7; l = (.012 + .020 * h(30 + j)) * np.clip((u - ue) / .18, 0, 1) ** .6; A.append(O + d * (l * .35)[:, None]); B.append(O + d * l[:, None]); H.append(lebt * 1.1)
        A, B, H = np.concatenate(A), np.concatenate(B), np.concatenate(H); S_ = B - A; v = B - cam; w = np.cross(S_, v); l = np.linalg.norm(w, axis=1, keepdims=True); w = np.where(l > 1e-9, w / (l + 1e-12), 0) * .0014 * (.4 + .6 * f); M_ = (A + B) / 2; V = np.stack([A - w * .15, A + w * .15, M_ - w, M_ + w, B - w * .55, B + w * .55], 1).reshape(-1, 3); s.me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        c0, c1, c2 = np.array([1., .34, .07]), np.array([1., .62, .24]), np.array([1., .88, .62]); I = (H * f * 20.)[:, None]; C = np.ones((len(A), 6, 4)); C[:, 0:2, :3] = (c0 * I * .12)[:, None]; C[:, 2:4, :3] = (c1 * I * .8)[:, None]; C[:, 4:6, :3] = (c2 * I)[:, None]; s.at.data.foreach_set('color', C.astype(np.float32).ravel()); s.me.update(); s.me.update_tag()
        v = cam - ort; v /= np.linalg.norm(v); r_ = np.cross((0, 0, 1.), v); r_ /= np.linalg.norm(r_); o_ = np.cross(v, r_); fl = s.flackern(t); V = []; C = []
        for R_, I, c in ((.34, 1.0, np.array([1., .55, .18])), (.034, 16., c2)): V += [ort + v * (.004 if R_ < .1 else .002) + R_ * (.5 + .5 * f) * (a * r_ + b * o_) for a, b in Q_]; C += [(*(c * I * f * fl), 1.)] * 4
        s.mp.vertices.foreach_set('co', np.array(V, np.float32).ravel()); s.ap.data.foreach_set('color', np.array(C, np.float32).ravel()); s.mp.update(); s.mp.update_tag()
    def flackern(s, t): return 1 + .13 * math.sin(t * 23.1 + s.seed * 2) * math.sin(t * 9.7 + s.seed) + .07 * math.sin(t * 41.3 + s.seed * 5)

class LadenNL(Station):
    masse = (4.85, 2.9, 4.42); ziel = (0, 0, 2.12); WERTE = {'zu': 0., 'funkeln': 1.}; dauer = 7.9
    def bau(s):
        B, H, T_ = 4.6, 2.95, 1.75; zi = backstein('nl_ziegel', '#6e3829', '#8b4a37'); we = M('nl_rahmen', '#e9e7df', .34, coat=.3, noise=.05, nscale=8); st = M('nl_haustein', '#c9c4b6', .72, bump=.25, bscale=60); gr = M('nl_lack', '#1f4038', .26, coat=.6); so = M('nl_plinte', '#33353a', .66, bump=.3, bscale=40); ei = M('nl_eisen', '#17191c', .42, metal=.6); ms = M('messing', '#b08a45', .3, metal=1.); ho = holz_('nl_regal', '#cfa56c', '#a87b45', 0); hw = holz_('nl_regalwand', '#dfbd8a', '#c0965f', 2); wa = M('nl_innen', '#efe9dc', .8); bo = holz_('nl_dielen', '#a67a4c', '#7c5632', 0, .4)
        s.F0, s.TU = (.80, 2.02, .66, 2.03), (-.50, .50, .10, 2.20); W0 = [(-s.F0[1], -s.F0[0], *s.F0[2:]), s.F0]
        b = Bau('nl_mauer'); wand(b, B, H, [W0[0], s.TU, W0[1]], zi); b.box((.24, T_ - .25, H), (-B / 2 + .12, .245 + (T_ - .25) / 2, H / 2), zi); b.box((.24, T_ - .25, H), (B / 2 - .12, .245 + (T_ - .25) / 2, H / 2), zi)
        # Treppengiebel mit Decksteinen
        G = [(2.30, 2.95, 3.17), (1.86, 3.17, 3.47), (1.42, 3.47, 3.77), (.98, 3.77, 4.07), (.54, 4.07, 4.33)]; P = [(-B / 2, H - .001)] ; R_ = []
        for h, z0, z1 in G: R_ += [(h, z0), (h, z1)]
        b.prisma([(x, z) for x, z in R_] + [(-x, z) for x, z in R_[::-1]], .0, .24, zi)
        for (h, z0, z1), n_ in zip(G, [g[0] for g in G[1:]] + [0]):
            for q in ((-1, 1) if n_ else (0,)): w_ = h - n_ + .05 if n_ else 2 * h + .10; b.box((w_, .34, .065), (q * (n_ + w_ / 2 - .001) if n_ else 0, .11, z1 + .0335), st, .012)
        # Satteldach hinter dem Giebel (First nach hinten), flache Rückwand
        dz = M('nl_pfannen', '#4a3029', .62, bump=.4, bscale=18); z1, w1 = 3.98, 2.42; nq = math.atan2(z1 - 2.93, w1); L_ = math.hypot(z1 - 2.93, w1)
        for q in (-1, 1): X0 = b.X; b.X = Matrix.Translation((q * w1, 0, 2.93)) @ Matrix.Rotation(q * nq, 4, 'Y'); b.box((L_, T_ - .26, .09), (-q * L_ / 2, .25 + (T_ - .26) / 2, -.05), dz, .01); b.X = X0
        b.prisma([(-2.28, H), (2.28, H), (0, 3.90)], T_ - .02, T_ + .01, zi); b.box((B, .06, H), (0, T_ + .031, H / 2), zi)
        [b.box((B / 2 + .025 - .575, .12, .30), (q * (.575 + (B / 2 + .025 - .575) / 2), -.035, .15), so, .012) for q in (-1, 1)]; b.box((B, .04, .05), (0, -.004, 2.93), st, .008)       # Sockel und Band
        for x0, x1, z0, z_ in W0: b.box((x1 - x0 + .16, .32, .075), ((x0 + x1) / 2, .045, z0 - .037), st, .012)
        # Steinstufe vor der Tür
        b.box((1.30, .46, .095), (0, -.33, .0476), st, .015); s.an(b.fertig())
        # Rahmen und Sprossen
        b = Bau('nl_holz'); rs1, rs2 = M('nl_roll1', '#713a2b', .8, bump=.3, bscale=60), M('nl_roll2', '#602f23', .8, bump=.3, bscale=60)
        for x0, x1, z0, z_ in W0:
            q = .062
            for x_ in (x0 + q / 2, x1 - q / 2): b.box((q, .10, z_ - z0), (x_, .105, (z0 + z_) / 2), we, .008)
            for z__ in (z0 + q / 2, z_ - q / 2): b.box((x1 - x0 - 2 * q + .004, .096, q), ((x0 + x1) / 2, .105, z__), we, .008)
            zq = z_ - .40; b.box((x1 - x0 - .11, .072, .042), ((x0 + x1) / 2, .105, zq), we, .007)
            for k in (1, 2): x_ = lerp(x0 + q, x1 - q, k / 3); b.box((.026, .058, z_ - z0 - .11), (x_, .105, (z0 + z_) / 2), we, .006)
            [b.box((.0535, .030, .165), (lerp(x0 - .05, x1 + .05, (k + .5) / 22), -.006, z_ + .083), (rs1, rs2)[(k * 7) % 3 % 2], .004) for k in range(22)]
        x0, x1, z0, z_ = s.TU; q = .07
        for x_ in (x0 + q / 2, x1 - q / 2): b.box((q, .11, z_ - z0), (x_, .105, (z0 + z_) / 2), we, .008)
        b.box((x1 - x0 - 2 * q + .004, .106, q), (0, .105, z_ - q / 2), we, .008); b.box((x1 - x0, .20, .03), (0, .09, z0 + .012), so, .006)
        # Türblatt: Kassette unten, Glas oben
        tw, tz0, tz1 = .85, z0 + .034, z_ - q - .008; r_ = .105
        for x_ in (-1, 1): b.box((r_, .05, tz1 - tz0), (x_ * (tw / 2 - r_ / 2), .115, (tz0 + tz1) / 2), gr, .007)
        for z__, h_ in ((tz0 + .11, .22), (tz1 - .055, .11), (.92, .10)): b.box((tw - 2 * r_ + .004, .048, h_), (0, .115, z__), gr, .007)
        b.box((tw - 2 * r_ + .01, .026, .54), (0, .125, .61), gr); b.box((tw - 2 * r_ - .11, .026, .34), (0, .112, .62), gr, .012); [b.box((.022, .034, 1.05), (x_, .115, 1.50), gr, .005) for x_ in (0,)]
        b.box((.24, .012, .055), (0, .086, .92), ms, .005); b.box((.19, .010, .022), (0, .081, .922), M('messing_dunkel', '#6d5326', .4, metal=1.), .003)     # Briefschlitz
        b.box((.036, .008, .17), (-.375, .087, 1.10), ms, .003); b.zug([(-.375, .084, 1.13), (-.375, .050, 1.13), (-.362, .046, 1.13), (-.285, .046, 1.13)], .008, ms, 10); [b.zyl((.428, .088, z__ - .045), (.428, .088, z__ + .045), .009, ms, 10) for z__ in (.42, 1.80)]
        s.an(b.fertig()); [s.an(scheibe(x0 + .05, x1 - .05, z0 + .05, z_ - .05, .1055)) for x0, x1, z0, z_ in W0]; s.an(scheibe(-.33, .33, .95, tz1 - .09, .1165))
        s._innen(wa, bo, ho, hw, W0, T_); s._schmuck(we, st, gr, ei, ms, zi); s._schild(ei, ms); s._figuren()
    def _innen(s, wa, bo, ho, hw, W0, T_):
        b = Bau('nl_raum'); y0, y1 = .245, T_ - .03; b.box((4.10, y1 - y0, .04), (0, (y0 + y1) / 2, .10), bo); b.box((4.10, .03, 2.7), (0, y1 - .015, 1.45), wa); b.box((4.10, y1 - y0, .04), (0, (y0 + y1) / 2, 2.62), wa); [b.box((.03, y1 - y0, 2.6), (q * 2.03, (y0 + y1) / 2, 1.4), wa) for q in (-1, 1)]
        # leere Regale: Wangen, Rückwand, fünf Böden, weiße Preisschienen ohne Preise
        ps = M('nl_preisschiene', '#f4f2ec', .4, coat=.3); s.boeden = [.40, .78, 1.15, 1.52, 1.885]
        for q in (-1, 1):
            xm, bw, yv, yh = q * 1.36, 1.30, .72, 1.12; b.box((bw - .05, .016, 1.98), (xm, yh - .009, 1.20), hw)
            for k in (-1, 1): b.box((.034, yh - yv, 2.10), (xm + k * (bw / 2 - .017), (yv + yh) / 2, 1.17), ho, .004)
            for z_ in s.boeden: b.box((bw - .072, yh - yv - .03, .030), (xm, (yv + yh) / 2 - .010, z_), ho, .004); b.box((bw - .075, .008, .036), (xm, yv - .008, z_ - .001), ps, .002)
        for z_ in s.boeden: b.box((1.16, .30, .030), (0, 1.52, z_), ho, .004); b.box((1.155, .008, .036), (0, 1.366, z_ - .001), ps, .002)
        [b.box((.034, .32, 2.10), (q * .60, 1.53, 1.17), ho, .004) for q in (-1, 1)]
        # Papierschnipsel auf den Böden und Dielen, ein vergessenes leeres Preisschild
        r = rng(12); pa = [M('schnipsel_w', '#f3efe6', .85), M('schnipsel_r', '#c23a35', .8), M('schnipsel_g', '#d9b35a', .8)]
        for i in range(34):
            q = (-1, 1)[i % 2]; z_ = s.boeden[r.integers(1, 4)] + .0168 if i < 16 else .1218; x_ = q * r.uniform(.86, 1.90) if i < 28 else r.uniform(-.42, .42); y_ = r.uniform(.74, 1.02) if i < 16 else r.uniform(.34, .66); X0 = b.X; b.X = Matrix.Translation((x_, y_, z_)) @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z'); L_, B_ = r.uniform(.022, .055), r.uniform(.012, .026); n = 5; ku = r.uniform(.004, .014); V = []
            for k in range(n): u = k / (n - 1); V += [((u - .5) * L_, -B_ / 2, .001 + ku * (2 * u - 1) ** 2), ((u - .5) * L_, B_ / 2, .001 + ku * (2 * u - 1) ** 2 * 1.15)]
            b.add(V, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n - 1)], pa[0 if r.random() < .62 else int(r.integers(1, 3))]); b.X = X0
        ps_ = M('preiskarte', '#fbf8ef', .6); ro = M('preiskarte_rand', '#c4121b', .55); X0 = b.X; b.X = Matrix.Translation((1.36, .700, 1.222)) @ Matrix.Rotation(math.radians(-9), 4, 'Y') @ Matrix.Rotation(math.radians(-8), 4, 'X'); b.box((.185, .005, .120), (0, 0, 0), ro, .002); b.box((.163, .004, .098), (0, -.0030, 0), ps_, .001); b.box((.024, .016, .034), (0, .0, -.060), M('klammer', '#b9bec4', .3, metal=1.), .003); b.X = X0
        o = b.fertig(); s.an(o); le, w_ = leuchte('nl_led', '#ffe9c8', 5.); b = Bau('nl_leisten'); [b.box((1.10, .03, .014), (q * 1.36, .52, 2.592), le) for q in (-1, 1)]; o = s.an(b.fertig()); o.visible_shadow = False
        for q in (-1, 1): o, l = s.lampe('AREA', (q * 1.36, .42, 2.56), (q * 1.36, .95, 1.0), 62, (1., .88, .70), .9); l.size_y = .16; o.visible_camera = False; o.visible_glossy = False
        o, l = s.lampe('AREA', (0, .9, 2.55), (0, 1.5, 1.0), 14, (1., .84, .62), .5); o.visible_camera = o.visible_glossy = False
    def _schmuck(s, we, st, gr, ei, ms, zi):
        b = Bau('nl_schmuck'); b.box((3.30, .05, .36), (0, -.028, 2.56), gr, .012); [b.box((3.36, .075, .030), (0, -.034, z_), we, .008) for z_ in (2.755, 2.365)]
        # Rundfenster im Giebel mit Sprossenkreuz, Hebebalken mit Haken
        zc = 3.50; b.dreh([(.235, -.004), (.235, .050), (.300, .050), (.325, .032), (.325, -.004)], (0, .0, zc), we, 56, (0, -1, 0)); b.box((.026, .030, .47), (0, -.020, zc), we, .005); b.box((.47, .030, .026), (0, -.020, zc), we, .005); fe = uvmat('fenster_warm', 'fenster_c', .10, .10, 1.25); fe.cycles.emission_sampling = 'NONE'; P = [(.236 * math.cos(a), .236 * math.sin(a)) for a in np.arange(48) / 48 * TAU]; s.an(meshob('rundglas', [(x, -.004, zc + z) for x, z in P], [tuple(range(48))], [[(.42 + x * .9, .52 + z * 1.1) for x, z in P]], [0], [fe]))
        b.box((.085, .50, .11), (0, -.20, 4.17), M('nl_balken', '#3b2a1f', .6), .01); b.zyl((0, -.36, 4.115), (0, -.36, 4.06), .007, ei, 8); b.zug([(0, -.36 + .032 * math.sin(a), 4.030 + .032 * math.cos(a)) for a in np.linspace(0, 4.4, 16)], .007, ei, 8)
        for q in (-1, 1): b.zyl((q * 2.17, -.055, .30), (q * 2.17, -.055, 2.88), .036, M('nl_zink', '#8f979c', .38, metal=1., noise=.08, nscale=10), 16); [b.box((.095, .062, .022), (q * 2.17, -.034, z_), M('nl_zink', '#8f979c', .38, metal=1.), .004) for z_ in (.75, 1.65, 2.60)]
        mi, _ = leuchte('nl_lampenglut', '#ffd9a0', 4.); PL = [hofleuchte(b, x_, 2.83, ei, mi, .52, .16) for x_ in (-1.12, 1.12)]; s.an(b.fertig()); o = s.an(text3d('VUURWERK', .250, M('nl_gold', '#e3c176', .34, metal=.55), .006, .0025, IT8, space=1.22)); o.location = (0, -.0615, 2.56)
        for p in PL: s.lampe('SPOT', p, (p[0] * .72, .0, 2.0), 26, (1., .80, .52), .05, 2.2, .9)
    def _schild(s, ei, ms):
        """Wendeschild: hängt an einem Ausleger 32 cm vor der Mauer und dreht dort frei"""
        y, zt = -.34, 2.235; b = Bau('nl_ausleger'); b.box((.05, .012, .13), (0, -.008, zt + .035), ei, .004); b.zug([(0, -.01, zt + .07), (0, -.20, zt + .072), (0, y - .02, zt + .06), (0, y - .045, zt + .045)], .009, ei, 10); b.zug([(0, -.012, zt - .015), (0, -.10, zt - .0), (0, -.17, zt + .035), (0, -.20, zt + .068)], .006, ei, 8); b.kugel((0, y - .045, zt + .045), .013, ei) if hasattr(b, 'kugel') else b.dreh([(0, -.013), (.010, -.009), (.013, 0), (.010, .009), (0, .013)], (0, y - .047, zt + .044), ei, 14); b.zyl((0, y, zt + .062), (0, y, zt + .010), .006, ei, 10); s.an(b.fertig()); e = s.dreher = s.an(empty('wendeschild', (0, y, zt)))
        BS, HS, zs = .64, .35, -.520; b = Bau('wendeschild'); b.dreh([(0, .012), (.012, .010), (.014, 0), (.010, -.012), (0, -.014)], (0, 0, .002), ms, 16); P = [(x, z + zs) for x, z in rrect_poly(BS, HS, .028, 6)]; b.prisma(P, -.007, .007, M('schildkante', '#d7d2c4', .4, coat=.3))
        for q in (-1, 1):
            p0, p1 = np.array((q * .008, 0, -.010)), np.array((q * .262, 0, zs + HS / 2 + .012)); d = p1 - p0; L_ = np.linalg.norm(d); n = 17; d = d / L_; quer = np.array((d[2], 0, -d[0]))
            for k in range(n):
                c = p0 + d * L_ * (k + .5) / n; l_ = L_ / n * .72; v = quer if k % 2 else np.array((0, 1., 0)); b.zug([tuple(c + d * l_ * math.cos(a) + v * .0052 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], .0017, ms, 6, True)
            b.ring(.008, (q * .262, 0, zs + HS / 2 + .005), ms, .002, 14, 6, (0, 1, 0)); [b.dreh([(0, .003), (.006, .0025), (.009, 0)], (q * .262, y_ * .0092, zs + HS / 2 - .024), ms, 14, (0, y_, 0)) for y_ in (-1, 1)]
        o = b.fertig(); s.an(parent(o, e))
        for txt, c, h in (('Open', '#1c6b3c', False), ('Gesloten', '#c4121b', True)):
            gd, sc = ('#f7f3e6', c) if not h else (c, '#fff6e6'); a = Art(BS * 1000, HS * 1000, gd, 3); k_ = 15; a.rect(k_, k_, BS * 1000 - 2 * k_, HS * 1000 - 2 * k_, sc, 17); a.rect(k_ + 8, k_ + 8, BS * 1000 - 2 * k_ - 16, HS * 1000 - 2 * k_ - 16, gd, 10); g = min(232, fit(a, txt, 548, sp=0)); a.text(BS * 500, HS * 500 + g * .355, txt, g, sc, IT8, 'ms'); t = s.an(parent(tafel('schild_' + txt, BS - .003, HS - .003, .027, .0078 if h else -.0078, print_mat('wende_' + txt, a, .42, .12), h), e)); t.location = (0, 0, zs)
        o, l = s.lampe('SPOT', (0, -1.05, 2.62), (0, y, 1.68), 13, (1., .93, .82), .10, .62, .7); s.mov += [e]
    def _figuren(s):
        s.fig = []; dr = M('draht', '#6e6a64', .45, metal=.9); gl, w_ = leuchte('wunder_glut', '#ffd28a', 14.); s.glut = w_; sch = M('wunder_masse', '#4b4a4c', .9)
        for q, wer in ((-1, 'p1'), (1, 'p4')):
            o, stell, w = bewegt(wer, ['f5', 'f6', 'f7'], (q * 2.02, -.80, 0), 0., 1.); o.scale = (-q, 1, 1); o.rotation_euler = (0, 0, -q * .38); s.an(o); s.vals += w; P7 = punkte(wer, 'f7'); i = np.where((P7[:, 2] > 1.80) & (P7[:, 0] > .25))[0]; H_ = [punkte(wer, l)[i].mean(0) for l in ('f5', 'f6', 'f7')]
            e = s.an(empty('kerze', (0, 0, 0))); b = Bau('wunderkerze'); b.zyl((0, 0, -.075), (0, 0, .10), .0022, dr, 8); b.zyl((0, 0, .095), (0, 0, .262), .0040, sch, 10); s.an(parent(b.fertig(), e)); b = Bau('glutspitze'); b.dreh([(0, -.012), (.0045, -.010), (.0052, 0), (.004, .012), (0, .018)], (0, 0, .268), gl, 12); g = s.an(parent(b.fertig(), e)); g.visible_shadow = False
            k = Wunderkerze(s, f'funken{q}', 130, 3 + q); la, l = s.lampe('POINT', (0, 0, 2), (0, 0, 0), 1., (1., .66, .30), .035); s.fig.append((q, stell, H_, o, e, k, la, l, l.energy)); s.mov += [e, la]; s.vals += [(l, 'energy')]
        s.vals += [(s.glut.inputs[1], 'default_value')]
    def stell(s, zu, funkeln):
        s.dreher.rotation_euler = (0, 0, math.pi * zu); s.glut.inputs[1].default_value = 14. * funkeln + .02; s.zeit(0., None)
    def zeit(s, t, cam):
        """von selbst: das Schild wiegt sich kaum merklich im Wind, die Arme schwenken ruhig, die Funken sprühen"""
        zu, fu = s.w['zu'], s.w['funkeln']; s.dreher.rotation_euler = (.012 * math.sin(1.9 * t + .4), .010 * math.sin(1.3 * t) + .05 * math.sin(TAU * max(0, min(1, zu))) , math.pi * zu + .035 * math.sin(1.1 * t + .3) * (1 - .55 * min(1, abs(zu))))
        for q, stell, H_, o, e, k, la, l, E0 in s.fig:
            u = 1.42 + .42 * math.sin(1.55 * t + (0 if q < 0 else 2.2)); stell(u); i = min(1, int(u)); h = H_[i] * (1 - u + i) + H_[i + 1] * (u - i); R_ = o.rotation_euler.to_matrix(); p = R_ @ Vector((-q * h[0], h[1], h[2])) + o.location; d = (R_ @ Vector((-q * (.16 + .10 * (u - 1.4)), -.22 + .10 * (u - 1.4), 1.))).normalized()
            vor = R_ @ Vector((0, -.030, 0)); e.location = p + vor; e.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); sp = p + vor + d * .270; la.location = sp + Vector((0, -.05, .02)); l.energy = E0 * 7.5 * fu * k.flackern(t)
            if cam is not None: k.setze(t, sp, kamera_lokal(s, cam), max(fu, 1e-4))
    def probe(s, t): return {'zu': wende(t), 'funkeln': s5(.15, .9, t)}
