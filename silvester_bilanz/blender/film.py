"""Silvester-Bilanz, der ganze Film in einer Fahrt: Neujahrsmorgen, eine Straße im Nebel. Alles, was fällt, ist aus der Nacht übrig. Nach P Metern sieht die Straße wieder aus wie am Anfang, deshalb endet die Fahrt am Anfang.
build(w, h, spp) → pose(t). Zeiten in plan.py, Gegenstände in teile.py."""
from teile import *
import plan as Z
from plan import P, DUR
G = 9.81
def fall(t, tl, hup=.0045):
    """Höhe über der Endlage: freier Fall bis tl, danach ein winziger Hüpfer"""
    d = tl - t
    if d > 0: return .5 * G * d * d
    u = -d / .11; return 4 * hup * u * (1 - u) if u < 1 else 0.
# ==== Kamera: (Zeit, Ort, Blickpunkt, Schärfepunkt) ====
K0 = ((.42, -1.58, .225), (.45, 0., .215), (.45, -.03, .25))
KAM = [(0., *K0),
       (1.3, (.40, -2.05, .40), (.40, 0., .40), (.40, -.03, .40)), (3.0, (.14, -3.40, .78), (.10, 0., .66), (.3, -.03, .7)), (4.9, (-.30, -4.45, .88), (.0, 0., .69), (.2, -.03, .7)),
       (9.0, (.02, -4.34, .94), (.02, 0., .70), (.2, -.03, .7)), (13.9, (.36, -4.05, .96), (.04, 0., .66), (0, -.03, .7)),
       (16.0, (.27, -3.12, .76), (.16, 0., .59), (.17, -.03, .5)), (18.6, (.40, -2.82, .80), (.18, 0., .57), (.1, -.03, .5)),
       (20.1, (1.36, -1.25, 1.22), (.10, 9.0, 1.10), (-.8, 9., 1.)), (21.3, (1.34, 1.45, 1.42), (-.50, 15., 1.20), (-1.5, 14., 1.)), (22.4, (1.00, 4.60, 2.25), (.45, 11.6, .40), (.7, 11., .0)),
       (23.4, (.75, 6.62, 3.58), (.75, 10.55, 0.), (.74, 10.8, 0.)), (24.8, (.78, 6.84, 3.54), (.78, 10.52, 0.), (.74, 10.8, 0.)),
       (26.05, (.20, 12.15, 1.95), (.06, 16.3, .02), (.05, 16.4, 0.)), (27.4, (.05, 13.55, 1.72), (.02, 18.2, .05), (0, 17.2, 0.)),
       (28.3, (.35, 18.90, 2.10), (1.60, 27.0, .30), (1.8, 27., .1)), (29.6, (2.20, 27.55, .62), (3.96, 29.98, .34), (3.9, 29.9, .25)), (31.5, (2.45, 28.00, .50), (3.98, 29.98, .33), (3.9, 29.9, .25)), (33.5, (2.58, 28.28, .47), (3.97, 30.0, .32), (3.9, 29.9, .25)),
       (35.2, (.95, 32.60, .74), (.33, 34.9, .09), (.3, 34.86, .05)), (36.5, (.42, 34.14, .36), (.29, 34.90, .064), (.30, 34.86, .06)), (39.35, (.25, 34.27, .31), (.29, 34.90, .066), (.30, 34.86, .06)),
       (40.5, (-.32, 36.98, .38), (-.21, 37.76, .060), (-.22, 37.74, .06)), (42.7, (-.12, 37.14, .31), (-.21, 37.78, .064), (-.22, 37.74, .06)),
       (44.2, (-.10, 39.38, .96), (.0, 43.0, .62), (0, 43., .6)), (46.9, (.06, 39.62, .88), (.0, 43.0, .63), (0, 43., .6)),
       (48.1, (.98, 43.80, .62), (.95, 46.7, .27), (.90, 46.67, .2)), (50.15, (.66, 45.30, .36), (.95, 46.75, .215), (.90, 46.67, .2)), (51.25, (.44, 46.95, .31), (.56, P - .1, .24), (.5, P - .1, .2)),
       (DUR, *[(a, b + P, c) for a, b, c in K0])]
def _pchip(T, Y):
    """Steigungen ohne Überschwingen: An einer ruhigen Stelle bleibt die Kamera wirklich ruhig"""
    h = np.diff(T); d = np.diff(Y, axis=0) / h[:, None]; m = np.zeros_like(Y); a, b = d[:-1], d[1:]; w1, w2 = (2 * h[1:] + h[:-1])[:, None], (h[1:] + 2 * h[:-1])[:, None]
    with np.errstate(divide='ignore', invalid='ignore'): q = (w1 + w2) / (w1 / a + w2 / b)
    m[1:-1] = np.where(a * b > 0, q, 0.); return m
_T = np.array([k[0] for k in KAM]); _Y = [np.array([k[j] for k in KAM], float) for j in (1, 2, 3)]; _MM = [_pchip(_T, y) for y in _Y]
def _roh(t, j): i = int(np.clip(np.searchsorted(_T, t, 'right') - 1, 0, len(_T) - 2)); h = _T[i + 1] - _T[i]; u = np.clip((t - _T[i]) / h, 0, 1); y, m = _Y[j - 1], _MM[j - 1]; return y[i] * (2*u**3 - 3*u**2 + 1) + m[i] * h * (u**3 - 2*u**2 + u) + y[i + 1] * (-2*u**3 + 3*u**2) + m[i + 1] * h * (u**3 - u**2)
def kam(t, j):
    """Kamerawert, über ±0,22 s geglättet, damit kein Schlüsselpunkt als Ruck zu spüren ist; an der Naht läuft die Bahn um P versetzt weiter"""
    S = np.zeros(3); W = 0.
    for e in np.linspace(-.22, .22, 9): w = math.cos(e / .22 * math.pi / 2) ** 2 + .02; u = t + e; v = np.array([0., P, 0.]); S += w * (_roh(u + DUR, j) - v if u < 0 else _roh(u - DUR, j) + v if u > DUR else _roh(u, j)); W += w
    return tuple(S / W)
def build(w, h, spp):
    s = reset(w, h, spp, Z.FPS); s.view_settings.exposure = .15; cam = camera(42, 3.2); cam.data.clip_end = 900; cam.data.clip_start = .02; R_ = rng(4)
    nt, bg = world(color='#e7d8c8', strength=1.); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); r = N.new('ShaderNodeValToRGB'); L.new(sx.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0., srgb('#edcaa6'); e[1].position, e[1].color = .75, srgb('#34506f')
    for p_, c_ in ((.07, '#e6c0a0'), (.20, '#a9a5b0'), (.40, '#5d7693')): q = e.new(p_); q.color = srgb(c_)
    L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.
    # ==== Straße, drei gleiche Abschnitte ====
    for k in (-1, 0, 1):
        for o in (flaeche('fahrbahn', -3.4, 3.4, -8, P - 8, 0, asphalt_morgen()), flaeche('gehweg', 3.56, 15, -8, P - 8, .1185, pflaster_mat()), flaeche('gehweg', -15, -3.56, -8, P - 8, .1185, pflaster_mat()), flaeche('grund', -15, 15, -8, P - 8, -.06, M('fuge', '#2b2a29', .95))): o.location.y += k * P
    flaeche('ferne', -15, 15, 2 * P - 8, 400, 0, asphalt_morgen()); gr = M('granit', '#8b8d90', .7, bump=.35, bscale=26); b = Bau('bord'); n_ = 50; st_ = P / n_
    for q in (-1, 1): [b.box((.20, st_ - .016, .26), (q * 3.5, -8 + st_ * (i + .5), -.01), gr, .014) for i in range(n_)]
    me = b.netz(); [kopie(me, (0, k * P, 0), 0., 1., 'bord') for k in (-1, 0, 1)]
    DE = [haus_de(1, hell=(0, 0, 0, 0)), haus_de(2, ('#b9c0b6', '#a5ada2'), '#2d3a33', (0, 0, 0, 1)), haus_de(3, ('#cfae9a', '#bd9a86'), '#4a2a1c', (0, 0, 0, 0)), haus_de(4, ('#c8ccd2', '#b2b7bf'), '#30353d', (0, 1, 0, 0))]
    for q in (-1, 1):
        for i in range(-3, 21): o = kopie(DE[(i + (0 if q > 0 else 2)) % 4], (q * 6.0, 6.1 + 6.22 * i, .12), -q * math.pi / 2, 1., 'haus'); o.visible_shadow = False
    la = laterne_netz(); [kopie(la, (q * 3.95, 8.6 + P / 4 * i, .12), -q * math.pi / 2, 1., 'laterne') for q in (-1, 1) for i in range(-1, 9)]
    # ==== Papierreste auf dem ganzen Weg, nach P Metern gleich ====
    rr = rng(2); n = 52000; X = rr.normal(0, 1.15, n); Y = rr.uniform(-8, P - 8, n); dicht = .22 + .78 * np.clip(sum(np.exp(-((Y - y0) / br) ** 2) for y0, br in ((-.5, 3.4), (P - .5, 3.4), (10.8, 2.0), (34.9, 1.4), (37.8, 1.4), (43, 1.8), (30, 1.6))), 0, 1)
    ok = (np.abs(X) < 3.35) & (rr.uniform(0, 1, n) < dicht) & ~((np.abs(X) < .90) & (Y > -.12) & (Y < .07)) & ~((np.abs(X) < .52) & (Y > 42.88) & (Y < 43.07)); fz = fetzen('fetzen', X[ok], Y[ok], 5); [kopie(fz, (0, k * P, 0), 0., 1., 'fetzen') for k in (-1, 0, 1)]; print('Fetzen', int(ok.sum()))
    b = Bau('reste'); FREI = [(-1.1, 1.1, -5., .5), (-.5, 1.9, 9., 12.4), (-1.7, 1.7, 14.6, 23.4), (-.6, .9, 34.0, 35.8), (-.9, .5, 36.9, 38.6), (-.9, .9, 39.6, 43.6), (.0, 1.0, 44, 48)]; z = 0
    while z < 46:
        x, y = rr.uniform(-3.1, 3.1), rr.uniform(-7.5, P - 8.5)
        if any(a - .3 < x < b_ + .3 and c - .3 < y < d + .3 for a, b_, c, d in FREI): continue
        rakete(b, (x, y, .006), rr.uniform(0, TAU), rr.uniform(.36, .46), int(rr.integers(0, 3))); z += 1
    [rakete(b, (x, y, .006), a, l, f_) for x, y, a, l, f_ in ((-1.02, .75, .5, .42, 0), (.55, .75, 2.3, .40, 1), (-1.3, 1.5, 2.0, .42, 2), (1.25, 1.6, .2, .42, 0), (.15, 1.25, 2.9, .4, 0), (-.80, -.62, -.35, .44, 1))]
    gl = M('flasche', '#1d3a22', .08, coat=1.)
    for p_, ac in (((-1.25, .16, 0), (0, 0, 1)), ((1.15, .55, .044), (-.75, .6, 0)), ((-2.4, 7.2, .044), (.3, 1, 0)), ((2.6, 15.2, 0), (0, 0, 1)), ((-2.2, 24.5, .044), (1, .4, 0)), ((-1.6, 33.2, 0), (0, 0, 1)), ((2.1, 40.4, .044), (.6, -1, 0))): b.dreh(FL, p_, gl, 32, ac)
    st = M('stab', '#b08d5c', .8); b.zyl((-1.25, .16, .20), (-1.21, .18, .62), .003, st, 8); b.zyl((-1.232, .169, .50), (-1.224, .173, .60), .012, M('rak_gold', '#a8822f', .5, metal=.3), 14); me = b.netz(); [kopie(me, (0, k * P, 0), 0., 1., 'reste') for k in (-1, 0, 1)]
    bn, ln = boeller_netz(); mov, vals, FA = [cam], [(cam.data.dof, 'focus_distance')], []          # FA: (Objekt, Endlage, Aufschlag, Gier, Spin am Ende, Umfärbung)
    for i in range(40):
        x, y = rr.uniform(-2.9, 2.9), rr.uniform(-7.5, P - 8.5)
        if any(a - .2 < x < b_ + .2 and c - .2 < y < d + .2 for a, b_, c, d in FREI): continue
        yw, sp = rr.uniform(0, TAU), rr.uniform(0, TAU); [liegt(bn, (x, y + k * P, RBO * .8), yw, sp, .8, 'lose') for k in (-1, 0, 1)]
    # ein unbenutzter Böller mit Lunte liegt im Vordergrund der Anfangseinstellung
    for k in (0, 1): [liegt(m_, (.335, -.40 + k * P, RBO * 1.05), .42, 0., 1.05, 'heil') for m_ in (bn, ln)]
    for m_ in (bn, ln): o = liegt(m_, (.90, 46.7, LBO / 2 * 1.62 + .001), 0, 0, 1.62, 'frage'); o.rotation_quaternion = Euler((0, 0, -.16)).to_quaternion()          # der einzelne Böller zur Schlussfrage
    o = liegt(bn, (-.02, 35.22, RBO * .86), 2.2, .9, .86, 'verbrannt'); o.color = (.02, .017, .015, .82)
    # ==== Säulen: 77 Böller ====
    stahl = M('halter', '#2a2d31', .35, metal=.8); schild = M('zahlkarte', '#f4f1e8', .7); tx = M('zahl_dunkel', '#1b1c1f', .6); KA = []
    def karte(name, zahl, x, y, zt, tl, gz=.150, b_=.286):
        e = empty('karte_' + name); T = [box('karte', (b_, .004, .205), (0, 0, .112), schild, .003)]
        for s_, g_, z_, f_ in ((zahl, gz, .142, IT8), (name, .060, .046, IT6)): t_ = text3d(s_, g_, tx, .0008, 0, f_); t_.location = (0, -.0032, z_); T.append(t_)
        [parent(o, e) for o in T]; e.location = (x, y - .002, zt); KA.append((e, zt, tl)); mov.append(e)
    def halter(X_, y): 
        b = Bau('halter')
        for x, z in X_:
            b.box((LBO * SK + .030, .075, .012), (x, y, .006), stahl, .003); [b.zyl((x + q * LBO * SK * .30, y + RBO * SK + .005, .006), (x + q * LBO * SK * .30, y + RBO * SK + .005, .012 + z * D_ + .20), .0032, stahl, 12) for q in (-1, 1)]
        return b.netz()
    hn = halter([((k - 2) * AB, z) for k, (_, z) in enumerate(Z.ORTE)], 0.); [kopie(hn, (0, k * P, 0), 0., 1., 'halter') for k in (0, 1)]; FW = {(3, 15)}; HF = {2: {3, 5, 8, 10}}; RT = {(2, 6)}; A_ = []
    for k, (name, z) in enumerate(Z.ORTE):
        x = (k - 2) * AB
        for i in range(z):
            art = 'feuer' if (k, i) in FW or i in HF.get(k, ()) else 'rettung' if (k, i) in RT else 'polizei'; A_.append(art); tf = {'polizei': Z.BLAU + .030 * i + .05 * abs(k - 2), 'feuer': Z.GELB + .10 * (i % 5), 'rettung': Z.WEISS}[art]; ft = {'polizei': '#1d4fa8', 'feuer': '#e6b800', 'rettung': '#e9ebee'}[art]
            loc = (x + R_.normal(0, .0016), 0., .012 + D_ * (i + .5)); yw, sp = R_.normal(0, .05), R_.normal(0, .07); o = liegt(bn, loc, yw, sp); mov.append(o); vals.append((o, 'color')); FA.append((o, loc, Z.landung(k, i), yw, sp, (tf, srgb(ft))))
            if i < 9: lo = (loc[0], P, loc[2]); o = liegt(bn, lo, yw, sp); mov.append(o); FA.append((o, lo, DUR + Z.landung(k, i), yw, sp, None))
        karte(name, str(z), x, RBO * SK, .012 + z * D_, Z.KARTE[name])
    print('Böller', len(A_), {a: A_.count(a) for a in set(A_)})
    # ==== Löschfahrzeug ====
    fw, LI = loeschwagen(); wa = empty('wagen'); parent(kopie(fw), wa); mov.append(wa); BL = []
    for q, m_ in enumerate(LI): parent(kopie(m_), wa); l = bpy.data.lights.new('blitz', 'POINT'); l.color = (.10, .28, 1.); l.shadow_soft_size = .15; l.energy = 0; o = parent(link(bpy.data.objects.new('blitz', l)), wa); o.location = ((-1, 1)[q] * .62, .6, 3.15); em = next(n for n in bpy.data.materials['blau%d' % q].node_tree.nodes if n.type in ('EMISSION', 'BSDF_PRINCIPLED')); BL.append((l, em.inputs['Strength' if em.type == 'EMISSION' else 'Emission Strength'])); vals.append((l, 'energy')); vals.append((BL[-1][1], 'default_value'))
    fl = bpy.data.lights.new('fern', 'SPOT'); fl.energy = 900; fl.spot_size = 1.1; fl.spot_blend = .8; fl.color = (1., .93, .80); fl.shadow_soft_size = .08; o = parent(link(bpy.data.objects.new('fern', fl)), wa); o.location = (0, -.3, 1.0); o.rotation_euler = (math.radians(-80), 0, 0); vals.append((fl, 'energy'))
    # ==== Uhr aus 60 Böllern, die Rakete ist der Sekundenzeiger ====
    UX, UY, UR = .74, 10.80, .87; UH = []
    for i in range(60):
        a = math.pi / 2 - TAU * i / 60; g_ = i % 5 == 0; s_ = SK if g_ else .86; loc = (UX + (UR - (0 if g_ else .03)) * math.cos(a), UY + (UR - (0 if g_ else .03)) * math.sin(a), RBO * s_ + .001); sp = R_.normal(0, .3) + math.pi / 2 * 0; o = liegt(bn, loc, a, sp, s_); mov.append(o); vals.append((o, 'color')); tl = Z.RING0 + .0085 * i + R_.uniform(0, .04); FA.append((o, loc, tl, a, sp, (Z.ZEIGER[0] + (Z.ZEIGER[1] - Z.ZEIGER[0]) * (i / 25), srgb('#e6b800')) if i <= 25 else None)); UH.append(o)
    b = Bau('zeiger'); rakete(b, (-.16, 0, 0), 0., .84, 3); b.zyl((0, 0, -.046), (0, 0, .012), .030, M('messing', '#b08a45', .3, metal=1.), 32); ze = b.fertig(); ze.location = (UX, UY, .048); mov.append(ze)
    # ==== 409 Handschellen ====
    hs = handschellen(); HS = []
    for i in range(409):
        re, sp_ = divmod(i, 17); x = (sp_ - 8) * .172 + R_.normal(0, .004); y = 15.4 + re * .315 + R_.normal(0, .006); o = kopie(hs, (x, y, 0), R_.normal(0, .05), 1.22, 'hs'); mov.append(o); HS.append((o, x, y, o.rotation_euler[2], Z.CUFF[0] + Z.CUFF[1] * (re / 24) ** .9 + R_.uniform(0, .10), R_.uniform(-.25, .25), R_.uniform(-.25, .25)))
    # ==== zwei Grablichter am Straßenrand, im Schatten ====
    GL = []
    for j, (x, y, s_) in enumerate(((3.84, 29.80, 1.28), (4.05, 30.18, 1.28))):
        g_, m_ = grablicht(j); [kopie(g_, (x, y + k * P, .12), .4 * j, s_, 'grablicht') for k in (0, 1)]; l = bpy.data.lights.new('kerze', 'POINT'); l.color = (1., .25, .09); l.shadow_soft_size = .05; o = link(bpy.data.objects.new('kerze', l)); o.location = (x, y, .12 + .12 * s_); vals.append((l, 'energy')); wn = m_.node_tree.nodes['glut'].inputs[1]; vals.append((wn, 'default_value')); GL.append((l, wn))
        for me_ in (g_,): pass
    for o in bpy.data.objects:
        if o.name.startswith('grablicht'): o.visible_shadow = False
    b = Bau('blumen'); stiel = M('stiel', '#3f5a38', .7); bl = M('rose', '#ece6da', .7, sheen=.3)
    for i, (a0, l_) in enumerate(((.10, .34), (.32, .36), (-.14, .33))):
        p0 = np.array([3.74 + .02 * i, 29.50 + .012 * i, .135 + .010 * i]); d_ = np.array([math.cos(a0 + .35), math.sin(a0 + .35), 0]); b.zug([tuple(p0 + d_ * l_ * u + np.array([0, 0, .006 * math.sin(3 * u)])) for u in np.linspace(0, 1, 8)], .0030, stiel, 8); c = p0 + d_ * (l_ + .015)
        for j in range(9): a = j * 2.4; r_ = .0045 * math.sqrt(j); b.dreh([(0, -.016), (.010, -.014), (.016 - .0004 * j, .0), (.013, .013), (.011, .015), (.012, .0)], tuple(c + np.array([d_[0] * .003 * j, d_[1] * .003 * j, .002]) + np.array([-d_[1], d_[0], 0]) * r_ * math.cos(a) + np.array([0, 0, 1]) * r_ * math.sin(a)), bl, 14, tuple(d_ + .35 * (np.array([-d_[1], d_[0], 0]) * math.cos(a) + np.array([0, 0, 1]) * math.sin(a))))
    me = b.netz(); [kopie(me, (0, k * P, 0), 0., 1., 'blumen') for k in (0, 1)]
    for k in (-1, 0, 1): sc = box('schatten', (3.0, 7.0, 10.0), (-8.0, 23.6 + k * P, 5.0), M('dunkel', '#111111', 1.)); sc.visible_camera = sc.visible_diffuse = sc.visible_glossy = sc.visible_transmission = False      # hohes Haus links: wirft nur Schatten
    # ==== zwei Kinderhandschuhe ====
    for (nm, c, x, y, rz, seed, voll) in (('luebeck', ('#2c8aa3', '#78c0cf', '#1f6174', '#56a3b6'), .30, 34.88, -.72, 1, False), ('unna', ('#c98a12', '#f0bd4a', '#a8480f', '#d9763a'), -.22, 37.76, -1.10, 2, True)):
        e = handschuh(nm, *c, kind=.86, seed=seed, brand=.078 if not voll else .088); TE = list(e.children)
        if voll: TE.append(parent(liegt(bn, (0, 0, .012), 0, 0, 1., 'griff'), e)); TE[-1].rotation_mode = 'XYZ'; TE[-1].rotation_euler = (0, 0, .5)
        e.rotation_mode = 'QUATERNION'; best = None; VV = np.concatenate([np.array([v.co[:] for v in o.data.vertices])[::7] for o in TE if o.name.startswith(('handschuh', 'buendchen'))])
        for a in np.linspace(0, TAU, 36, endpoint=False):
            for bb in np.linspace(-math.pi / 2, math.pi / 2, 31): q_ = Euler((bb, 0, 0)).to_quaternion() @ Euler((0, a, 0)).to_quaternion(); Q3 = np.array(q_.to_matrix()); zz = (VV @ Q3.T)[:, 2]; m0 = zz.min(); sup = -(zz.max() - m0); best = max(best, (sup, tuple(q_), m0)) if best else (sup, tuple(q_), m0)
        import mathutils; q_ = mathutils.Quaternion(best[1]); e.rotation_quaternion = Euler((0, 0, rz)).to_quaternion() @ q_; e.location = (x, y, -best[2] * .86 + .001); print(nm, 'Auflage', best[0], round(-best[2], 4))
        bpy.context.view_layer.update()
        for o in TE: o2 = link(bpy.data.objects.new(o.name + '_k', o.data)); o2.matrix_world = Matrix.Translation((0, P, 0)) @ o.matrix_world; o2.color = (0, 0, 0, 0)
    # ==== Vergleich: ein Böller = 100 Einsätze ====
    hv = halter([(-.26, 18), (.26, 16)], 43.); kopie(hv, (0, 0, 0), 0., 1., 'halter_v'); kopie(hv, (0, P, 0), 0., 1., 'halter_v')
    for k, (n, x, f_) in enumerate(((18, -.26, '#8c8a86'), (16, .26, None))):
        for i in range(n): loc = (x + R_.normal(0, .0016), 43., .012 + D_ * (i + .5)); yw, sp = R_.normal(0, .05), R_.normal(0, .07); o = liegt(bn, loc, yw, sp); o.color = (*srgb(f_)[:3], .85) if f_ else (0, 0, 0, 0); mov.append(o); FA.append((o, loc, Z.VGL + Z.VGL_TAKT * i + .04 * k, yw, sp, None))
        karte(('2025/26', '2026/27')[k], ('1.830', '1.611')[k], x, 43. + RBO * SK, .012 + n * D_, Z.VGL + Z.VGL_TAKT * n + .42 + .1 * k, .118, .40)
    l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 4.2; l.color = (1., .78, .54); l.angle = math.radians(2.2); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = (Vector((0, 0, 0)) - Vector((-2.4, -1.5, 1.35))).to_track_quat('-Z', 'Y').to_euler()
    bpy.data.materials['lampenglas'].node_tree.nodes['staerke'].inputs[1].default_value = .55; nebel(list(bpy.data.materials)); bpy.context.view_layer.update()
    def pose(t):
        o_, z_, f_ = kam(t, 1), kam(t, 2), kam(t, 3); look(cam, o_, z_, 0., f_)
        for o, lo, tl, yw, sp, fa in FA:
            h_ = fall(t, tl); dt = max(0., tl - t); u = 0.
            if fa and len(fa) == 2: u = float(ss(fa[0], fa[0] + .42, t)); o.color = (*fa[1][:3], float(ss(.30, .62, u)))
            o.location = (lo[0], lo[1], lo[2] + min(h_, 60.)); o.rotation_quaternion = lage_q(yw, sp + 5.5 * min(dt, 3.) + (TAU * u if lo[1] < 1 else 0.))
        for e, zt, tl in KA: u = float(ss(tl - .36, tl, t)); k_ = .62 + .38 * u; e.scale = (k_, 1., k_); e.location.z = zt - .142 * (1 - u) if t > tl - .36 else 60.   # die Karte schiebt sich hinter den Böllern hoch
        y = Z.WAGEN[1] - Z.WAGEN[2] * (t - Z.WAGEN[0]); an = y > -9 and y < 70; wa.location = (-1.95, y if an else 300., 0); fl.energy = 900. if an else 0.
        for q, (l_, st_) in enumerate(BL): ph = (t * 1.5 + .5 * q) % 1.; k = math.exp(-((ph - .5) / .17) ** 2); l_.energy = 620. * k if an else 0.; st_.default_value = 3. + 34. * k   # weich auf- und abschwellend, sonst flackert die ganze Straße
        ze.location.z = .048 + min(fall(t, Z.RING0 + .68, .004), 60.); u = cl((t - Z.ZEIGER[0]) / (Z.ZEIGER[1] - Z.ZEIGER[0])); se = 25 * u; ze.rotation_euler = (0, 0, math.pi / 2 - TAU * se / 60)
        for o, x, y_, rz, tl, a, c in HS: d = max(0., tl - t); o.location = (x, y_, min(fall(t, tl, .010), 60.)); o.rotation_euler = (a * min(d, .6) * 4, c * min(d, .6) * 4, rz)
        for j, (l_, w_) in enumerate(GL): f = 1 + .16 * math.sin(TAU * 2.3 * t + 2 * j) * math.sin(TAU * .9 * t + j) + .09 * math.sin(TAU * 5.1 * t + 3 * j); l_.energy = 2.2 * f; w_.default_value = 1.05 * f
    [setattr(o, 'visible_camera', False) for o in bpy.data.objects if o.type == 'LIGHT']; pose.mov, pose.vals, pose.cam = mov, vals, cam; return pose
