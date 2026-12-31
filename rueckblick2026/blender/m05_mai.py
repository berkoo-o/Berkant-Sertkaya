# Mai: kleines Expeditions-Kreuzfahrtschiff (107 m) vor Anker in stiller Bucht, früher Morgen, gelbe Quarantäneflagge, Boot mit drei Helfern in Schutzanzügen. Ohne Namen, ohne Reederei.
from m0205_teile import *
import figuren as fg
LS = .87; S = LS / 107.; Z0 = .070; KURS = math.radians(-46.); ORT = (.015, .665); SB = S * 1.75   # SB = Maßstab des Boots im Vordergrund
def rumpfmat():
    """weiße Bordwand mit dunkelblauem Streifen über der Wasserlinie, Plattenstöße, leichte Rostfahnen"""
    def f(nt, b):
        L = nt.links; o = koord(nt); s = xyz(nt, o); w = _misch(nt, _rau(nt, o, .12, 5, .3, .7), '#dde2df', '#c6cdca'); w = _mal(nt, w, _rau(nt, koord(nt, (.8, .8, .09)), 1., 5, .45, .78, 1.02, .82)); rost = math_(nt, 'MULTIPLY', _rau(nt, koord(nt, (1.5, 1.5, .10), (4, 0, 0)), 1., 6, .62, .74), .45); w = _misch(nt, rost, w, '#8a5a38')
        sheer = math_(nt, 'MULTIPLY', _bereich(nt, s[0], 18., 54.), -.9); z = math_(nt, 'ADD', s[2], sheer); blau = _misch(nt, _rau(nt, o, .2, 5, .3, .7), '#122c57', '#0b1c3a'); blau = _misch(nt, math_(nt, 'MULTIPLY', _rau(nt, koord(nt, (.10, .10, 2.4)), 1., 5, .60, .74), .30), blau, '#6d7f92'); c = _misch(nt, _bereich(nt, z, 3.84, 3.80), w, blau); c = _misch(nt, math_(nt, 'MULTIPLY', _bereich(nt, z, 4.12, 4.14), _bereich(nt, z, 4.36, 4.34)), c, '#122c57')
        ub = _misch(nt, _rau(nt, koord(nt, (.4, .4, .8)), 1., 6, .35, .7), '#5e2a22', '#33201d'); c = _misch(nt, _bereich(nt, math_(nt, 'MULTIPLY_ADD', _rau(nt, o, .4, 4, .3, .7), -.12, s[2]), .72, .70), c, ub)
        q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = .5; L.new(vek(nt, s[0], s[2]), q.inputs['Vector'])
        for n, v in (('Scale', 1.), ('Brick Width', 6.2), ('Row Height', 1.72), ('Mortar Size', .022), ('Mortar Smooth', .4), ('Bias', 0.), ('Color1', srgb('#ffffff')), ('Color2', srgb('#f2f2f2')), ('Mortar', srgb('#d2d2d2'))): q.inputs[n].default_value = v
        mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L.new(c, mu.inputs[0]); L.new(q.outputs['Color'], mu.inputs[1]); L.new(mu.outputs[0], b.inputs['Base Color']); L.new(_rau(nt, o, .5, 4, .3, .7, .22, .42), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .15
        L.new(_bump(nt, q.outputs['Fac'], .4, -.0002, _bump(nt, _rau(nt, o, .45, 3, .3, .7), .5, .0010)), b.inputs['Normal'])
    return G_('m05_rumpf', f)
def lavamat():
    """Vulkaninsel: dunkler Basalt, moosgrüne Rippen, helle Asche in den Rinnen, nach hinten im Dunst"""
    def f(nt, b):
        L = nt.links; o = koord(nt); s = xyz(nt, o); st, mu = attr(nt, 'steil'), attr(nt, 'mulde'); c = _misch(nt, _rau(nt, o, 22., 6, .35, .68), '#2e3a34', '#4a5a49'); c = _misch(nt, _bereich(nt, mu, .52, .36), c, '#1f2826'); c = _misch(nt, math_(nt, 'MULTIPLY', _bereich(nt, mu, .56, .74), _rau(nt, o, 60., 5, .35, .65, .3, 1.)), c, '#66735c'); c = _misch(nt, _bereich(nt, s[2], .26, .40, 0, .55), c, '#5d5f5a'); c = _misch(nt, _bereich(nt, s[2], Z0 + .008, Z0 + .001, 0, .85), c, '#131a19'); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15
        L.new(_bump(nt, _rau(nt, o, 70., 7, .3, .7), .8, .0050), b.inputs['Normal']); d = _bereich(nt, s[1], .72, 1.18, .15, 1.); L.new(_misch(nt, d, (0, 0, 0, 1), '#8fa39c'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .26
    return G_('m05_lava', f)
def schiffbau(m, schiff):
    haut = rumpfmat(); weiss = lack('m05_weiss', '#dadfdc', .16, .38, .12, 0., .08); teak = lack('m05_teak', '#7c634a', .0, .7, fleck=.3); navy = lack('m05_navy', '#142c52', .12, .4); grau = lack('m05_grau', '#7d8686', .3, .5); dunkel = lack('m05_dunkel', '#23292c', .3, .5); rel = lack('m05_reling', '#e4e8e6', .1, .4); boot = lack('m05_bootdach', '#b0532a', .1, .45); stahl = lack('m05_stahl', '#8b9496', .1, .35, metall=.6); kette = lack('m05_kette', '#2d2b29', .5, .6)
    glas = M('m05_glas', '#0b1418', .06, 0., .4); vorh = M('m05_vorhang', '#59615e', .5); warm = m.glut(leucht('m05_kabine', '#ffbd70', 3.4)); warm2 = m.glut(leucht('m05_salon', '#ffcf94', 1.5)); br = m.glut(leucht('m05_bruecke', '#9fd0bf', .28)); toll = m.glut(leucht('m05_ankerlicht', '#fff0d2', 22.)); glb = M('m05_bruestung', '#6f8a8c', .08, 0., .3); gn = m.glut(leucht('m05_gang', '#ffd9a4', 3.))
    dk = lambda u: 6.9 + 1.5 * ss(.70, 1., u); ob = lambda u: dk(u) + .15 + 1.05 * ss(.755, .80, u) + .5 * ss(.8, 1., u)
    R = Rumpf(98., 17.6, dk, ob, tief=2.5, bug=.60, heck=.18, ausfall=7., uebh=2., nq=(1.75, 2.3), mq=(1.12, 1.62), hb=(.45, .10)); T = R.netz('m05_rumpf', haut, teak, haut); rnd = np.random.default_rng(11); N = Netz('m05_haus'); G = Netz('m05_technik'); H_ = Netz('m05_rumpfteile')
    W = lambda p=.16: warm if rnd.random() < p else (vorh if rnd.random() < .22 else glas)
    # ---- Rumpf: Bullaugen, Fenster, Pforte, Anker, Kette
    def wand(u, z, sg): p = np.array(R.punkt(u, z)) * (1, sg, 1); a = np.array(R.punkt(u + .004, z)) * (1, sg, 1); c = np.array(R.punkt(u, z + .3)) * (1, sg, 1); n = np.cross(a - p, c - p); n /= np.linalg.norm(n); return p, (n if n[1] * sg > 0 else -n)
    for sg in (1, -1):
        for u in np.arange(.10, .86, .0165):
            if not .425 < u < .475: p, n = wand(u, 3.05, sg); bullauge(H_, p, n, .27, W(.10), stahl)
        for u in np.arange(.085, .80, .020): p, n = wand(u, 5.45, sg); bullauge(H_, p, n, .36, W(.16), rel)
        p, n = wand(.945, 6.0, sg); H_.ring(.62, tuple(p + n * .05), rel, .13, 22, 8, tuple(n)); H_.zyl(p - n * .1, p + n * .03, .55, dunkel, 18)
        for u in np.arange(.20, .72, .13): p, n = wand(u, 6.35, sg); H_.box((.5, .10, .22), tuple(p + n * .02), dunkel)
    p, n = wand(.45, 2.0, -1); H_.box((2.3, .16, 2.7), (p[0], p[1] - .0, 2.35), stahl); H_.box((1.9, .10, 2.3), (p[0], p[1] - .07, 2.35), gn); H_.box((4.6, 1.9, .18), (p[0], p[1] - 1.0, 1.02), stahl); H_.box((4.6, .14, .5), (p[0], p[1] - 1.98, .95), dunkel, .05)   # offene Seitenpforte mit Plattform
    [H_.zyl((p[0] + a, p[1] - 1.85, 1.1), (p[0] + a, p[1] - 1.85, 2.2), .04, rel, 5) for a in (-2.2, -1.1, 1.1, 2.2)]; [H_.zyl((p[0] + a, p[1] - 1.85, 2.2), (p[0] + c, p[1] - 1.85, 2.2), .045, rel, 5) for a, c in ((-2.2, -1.1), (1.1, 2.2))]; pf = Vector((p[0], p[1] - 2.0, 0))
    q, n = wand(.945, 6.0, -1); ankerkette(H_, [tuple(q + n * .1), tuple(q + n * .5 + (.5, 0, -1.)), (q[0] + 3.4, q[1] - 1.6, 1.8), (q[0] + 5.0, q[1] - 2.3, -1.)], kette, .55, .085)
    q, n = wand(.945, 6.0, 1); H_.zyl(q + n * .1, q + n * .35 + (0, 0, -1.8), .16, dunkel, 8); H_.zug([tuple(q + n * .55 + (a, 0, c)) for a, c in ((-.9, -1.1), (-.7, -1.8), (0, -2.1), (.7, -1.8), (.9, -1.1))], [.08, .2, .24, .2, .08], dunkel, 8)
    # ---- Relings am Hauptdeck
    for sg in (1, -1): reling(N, R.linie(.0, .752, .25, 0, 60, sg), rel, 1.1, 4, 1.6, .038)
    e = R.linie(0., .01, .25, 0, 2, 1)[0]; reling(N, [(e[0] + .2, y, e[2]) for y in np.linspace(-e[1], e[1], 6)], rel, 1.1, 4, 1.6, .038)
    # ---- Decks: A Kabinen mit Fenstern, B und C Balkone, D Brücke, E Aussichtssalon
    def deckrand(x0, x1, b, nase, z, vorn=True): P = platte(N, x0, x1, b, nase, z, teak, .20, mrand=weiss); Q_ = umriss(x0 + .15, x1 - .2, b - .18, nase); reling(N, [(x, y, z) for x, y in Q_] + [(Q_[0][0], Q_[0][1], z)], rel, 1.1, 4, 1.5, .036)
    zA = 7.0; hA = 2.75; za, zb, zc, zd, ze = (zA + hA * k for k in range(5))
    P = haus(N, -38, 33.5, 7.55, 13., za, zb, weiss, neig=.5); F_ = entlang(P, 2.35, .035, .965)
    for p_, n_ in F_: fen(N, (p_[0] - .2, p_[1], za + 1.5), n_, 1.35, 1.15, W(.18), rel)
    deckrand(-41, 34.2, 8.75, 13.4, zb)
    haus(N, -36, 31.5, 6.4, 11.5, zb, zc, weiss, neig=.7); haus(N, -33, 29.5, 6.4, 10.5, zc, zd, weiss, neig=.8); deckrand(-38.5, 32., 8.6, 12.4, zc); deckrand(-35, 30.2, 8.5, 11.6, zd)
    for z, x0, x1, xv in ((zb, -31., 15.4, 31.5), (zc, -13., 14., 29.5)):                          # Balkonreihen
        n = round((x1 - x0) / 3.35); d = (x1 - x0) / n
        for sg in (1, -1):
            for i in range(n + 1): N.box((.10, 1.95, 2.5), (x0 + i * d, 7.35 * sg, z + 1.27), weiss)
            for i in range(n):
                x = x0 + (i + .5) * d; w = W(.22); fen(N, (x + .35, 6.4 * sg, z + 1.22), (0, sg), 1.9, 2.1, w, rel, .08); N.box((d - .16, .05, .92), (x, 8.33 * sg, z + .56), glb); N.zyl((x - d / 2, 8.33 * sg, z + 1.10), (x + d / 2, 8.33 * sg, z + 1.10), .05, stahl, 6)
                if rnd.random() < .7: N.box((.55, .55, .07), (x - .75, 7.45 * sg, z + .45), teak); N.box((.55, .07, .55), (x - .75, 7.72 * sg if rnd.random() < .5 else 7.2 * sg, z + .72), teak)
        P = umriss(-30, xv, 6.4, 11. if z == zb else 10., 2.5)
        for p_, n_ in entlang(P, 2.05):
            if p_[0] > x1 + 1.4: fen(N, (p_[0] - .28, p_[1], z + 1.45), n_, 1.5, 1.25, W(.25), rel, neig=.05)
    for sg in (1, -1): [fen(N, (x, 6.4 * sg, zc + 1.4), (0, sg), 1.5, 1.2, W(.25), rel) for x in (-31, -28.6)]
    # D: Brücke mit Nocken
    P = haus(N, -24, 25.5, 6.2, 5.2, zd, zd + 1.05, weiss, neig=0.); haus(N, -24, 25.35, 6.05, 5.1, zd + 1.05, zd + 2.3, glas, neig=-.45); haus(N, -24, 25.8, 6.2, 5.3, zd + 2.3, ze, weiss, neig=0.)
    for p_, n_ in entlang(umriss(4, 25.6, 6.1, 5.2, 2.5), 1.55): X = N.X.copy(); N.X = lage((p_[0] + .10, p_[1], zd + 1.67), (0, 0, math.atan2(n_[1], n_[0]))) @ lage((0, 0, 0), (0, .30 if p_[0] > 19 else 0, 0)); N.box((.16, .16, 1.34), (0, 0, 0), weiss); N.X = X
    N.box((7, 8.5, .9), (20.4, 0, zd + 1.62), br)
    for sg in (1, -1):
        N.box((29.8, .12, 1.25), (-9.2, 6.14 * sg, zd + 1.67), weiss); [fen(N, (x, 6.2 * sg, zd + 1.55), (0, sg), 2.2, 1.35, W(.4) if x < -4 else warm2, rel) for x in np.arange(-22, 5, 3.3)]
        N.box((4.4, 3.4, .16), (21.2, 7.7 * sg, zd + .06), weiss); N.box((4.2, .12, 1.05), (21.2, 9.3 * sg, zd + .6), weiss); [N.box((.12, 3.1, 1.05), (x, 7.75 * sg, zd + .6), weiss) for x in (19.15, 23.25)]; N.box((4.0, .06, .95), (21.2, 9.3 * sg, zd + 1.68), glas); [N.box((.05, 3.0, .95), (x, 7.75 * sg, zd + 1.68), glas) for x in (19.15, 23.25)]; N.box((4.6, 3.4, .16), (21.2, 7.75 * sg, zd + 2.24), weiss); [N.box((.14, .14, 1.0), (x, 9.3 * sg, zd + 1.68), weiss) for x in (19.15, 20.5, 21.9, 23.25)]
    deckrand(-26.5, 26.2, 6.7, 5.6, ze)
    haus(N, -20, 11.5, 4.9, 3.8, ze, ze + .7, weiss); haus(N, -20, 11.4, 4.8, 3.7, ze + .7, ze + 2.2, glas, neig=.3); platte(N, -21, 12.6, 5.4, 4.2, ze + 2.55, weiss, .35); [N.box((.16, .16, 1.5), (p_[0] - .1, p_[1], ze + 1.45), weiss) for p_, n_ in entlang(umriss(-20, 11.5, 4.9, 3.8), 1.7)]; N.box((22, 7.6, .9), (-6, 0, ze + 1.45), warm2)
    # Treppen und Deckgestühl achtern
    for z0, z1, x in ((za, zb, -40.5), (zb, zc, -38.), (zc, zd, -34.6)): [leiter(N, (x - 1.9, y, z0), (x + .3, y, z1), rel, 1., .28) for y in (-5.4, 5.4)]
    haus(N, -38.05, -37.95, 6.5, 0, za + .1, zb - .4, glas); [N.box((.12, .16, 2.4), (-38.1, y, za + 1.3), weiss) for y in np.linspace(-6.4, 6.4, 8)]
    # ---- Boote in Davits, Rettungsinseln, Schlauchboote, Kran
    for sg in (1, -1):
        for x in (-20.5, -31.0):
            zz = zc + .55 if x > -25 else zc + .55; prof = [(-4.6, .15, 1.0), (-4.2, .75, .72), (-3., 1.25, .35), (-1., 1.45, .15), (1.6, 1.42, .15), (3.4, 1.05, .40), (4.3, .45, .8), (4.6, .08, 1.15)]; y0 = 8.55 * sg
            RR = [[(x + a, y0 + w * math.cos(t), zz + 1.25 + ((1.25 - z0) if math.sin(t) < 0 else .0) * math.sin(t) * (1. if math.sin(t) < 0 else 0) + (0.) ) for t in np.linspace(-math.pi, 0, 11)] for a, w, z0 in prof]; V = np.array(RR); K, J = V.shape[:2]; G.add(V.reshape(-1, 3), [(k * J + j, (k + 1) * J + j, (k + 1) * J + j + 1, k * J + j + 1) for k in range(K - 1) for j in range(J - 1)], weiss, True)
            RR = [[(x + a * .97, y0 + w * .96 * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), zz + 1.25 + (1.35 if abs(a) < 3.2 else .7 if abs(a) < 4.3 else .1) * abs(math.sin(t)) ** .7) for t in np.linspace(0, math.pi, 13)] for a, w, z0 in prof]; V = np.array(RR); K, J = V.shape[:2]; G.add(V.reshape(-1, 3), [(k * J + j, (k + 1) * J + j, (k + 1) * J + j + 1, k * J + j + 1) for k in range(K - 1) for j in range(J - 1)], boot, True)
            G.zug([(x + a, y0 + w * 1.03 * sg, zz + 1.25) for a, w, z0 in prof], .09, dunkel, 6); [G.box((.75, .06, .42), (x + a, y0 + 1.42 * sg, zz + 1.95), glas, .02) for a in (-1.9, -.7, .5, 1.7)]
            for a in (-3.1, 3.1): G.zug([(x + a, 6.2 * sg, zz - .5), (x + a, 6.5 * sg, zz + 2.4), (x + a, 7.3 * sg, zz + 3.55), (x + a, y0, zz + 3.7)], .16, weiss, 8); G.zyl((x + a, y0, zz + 3.65), (x + a, y0, zz + 1.6), .04, dunkel, 5)
        for x in (14., 15.9, 17.8): G.zyl((x - .75, 5.9 * sg, ze + .55), (x + .75, 5.9 * sg, ze + .55), .36, weiss, 14); G.box((.12, .9, .4), (x, 5.9 * sg, ze + .2), grau)
    for k, (x, y) in enumerate(((-45.2, -3.6), (-45.2, 3.4))):
        for j in range(2): z = za + .5 + .75 * j; G.zug([(x - 2.4, y - .8, z), (x + 1.3, y - .8, z), (x + 2.3, y - .45, z + .15), (x + 2.6, y, z + .2), (x + 2.3, y + .45, z + .15), (x + 1.3, y + .8, z), (x - 2.4, y + .8, z)], .24, dunkel, 10); G.box((3.6, 1.3, .1), (x - .4, y, z - .08), grau)
    G.zyl((-42.6, 0, za), (-42.6, 0, za + 5.), .5, weiss, 14); G.zyl((-42.6, 0, za + 4.8), (-49.6, 1.2, za + 7.1), .28, weiss, 10, .16); G.zyl((-49.6, 1.2, za + 7.1), (-49.6, 1.2, za + 4.6), .04, dunkel, 5)
    # ---- Schornstein, Mast, Kuppeln
    zt = ze + 2.55; sch = lambda z, f, dx: [(-15.5 + dx + 3.3 * f * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), 2.1 * f * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)), z) for a in np.arange(26) / 26 * TAU]; ST = [(zt, 1., 0), (zt + 2.2, .97, -.4), (zt + 2.22, .985, -.4), (zt + 4.3, .95, -.8), (zt + 4.32, .93, -.8), (zt + 5.4, .90, -1.05)]
    [G.add(np.array(sch(*ST[k]) + sch(*ST[k + 1])), [(i, (i + 1) % 26, 26 + (i + 1) % 26, 26 + i) for i in range(26)], (weiss, navy, navy, navy, dunkel)[k], True) for k in range(5)]; G.flach(sch(*ST[5]), dunkel); [G.zyl((-16.6 + a, y, zt + 5.2), (-17.1 + a, y, zt + 6.7), .26, stahl, 10) for a, y in ((0, .6), (0, -.6), (1.4, 0))]
    mx = 7.6; [G.zyl((mx + a, y, zt - .1), (mx + a * .3 - .3, y * .3, zt + 7.4), .13, weiss, 8) for a, y in ((-1.2, -1.1), (-1.2, 1.1), (1.0, 0))]
    for q in np.arange(0, 7, 1.15): k = 1 - .7 * q / 7.4; [G.zyl((mx + a * k - .3 * q / 7.4, y * k, zt + q), (mx + c * k - .3 * q / 7.4, d * k, zt + q + .9), .05, weiss, 5, kappe=False) for a, y, c, d in ((-1.2, -1.1, 1., 0), (1., 0, -1.2, 1.1), (-1.2, 1.1, -1.2, -1.1))]
    G.box((2.4, 2.6, .12), (mx + .5, 0, zt + 4.1), weiss); G.zyl((mx - .3, 0, zt + 7.3), (mx - .3, 0, zt + 15.4), .13, weiss, 10, .06); G.zyl((mx - .3, -3.1, zt + 6.6), (mx - .3, 3.1, zt + 6.6), .07, weiss, 6); G.box((.3, .3, .32), (mx - .3, 0, zt + 15.5), toll); [G.zyl((mx - .3, y, zt + 6.6), (mx - .1, y * .5, zt + .1), .018, dunkel, 4, kappe=False) for y in (-2.9, 2.9)]
    for x, y, r in ((1.2, -2.7, 1.05), (1.2, 2.7, 1.05), (-9.8, 0, .7)): G.dreh([(0, 0), (r * .8, .05), (r, r * .8), (r * .93, r * 1.3), (r * .6, r * 1.72), (0, r * 1.9)], (x, y, zt + .5), rel, 24); G.zyl((x, y, zt - .05), (x, y, zt + .6), r * .4, grau, 12)
    [G.zyl((x, y, zt), (x, y, zt + h), .025, dunkel, 5) for x, y, h in ((4., 4., 4.5), (4., -4., 4.), (-7, 3.6, 5.2), (10.8, 0, 3.4))]
    # ---- Back
    zf = dk(.88)
    for sg in (1, -1): G.zyl((40.5, 1.1 * sg, zf + .9), (40.5, 3.6 * sg, zf + .9), .55, dunkel, 16); G.box((1.6, .2, 1.3), (40.5, 1.0 * sg, zf + .7), grau); G.box((1.6, .2, 1.3), (40.5, 3.7 * sg, zf + .7), grau); [G.zyl((x, 3.6 * sg * k, zf), (x, 3.6 * sg * k, zf + .75), .16, dunkel, 10) for x, k in ((44.2, .8), (45., .75), (37., 1.35), (36.2, 1.4))]
    G.zyl((46.5, 0, zf), (46.5, 0, zf + 6.4), .14, weiss, 10, .08); G.box((.26, .26, .3), (46.5, 0, zf + 6.5), toll); G.box((2., 2.6, 1.1), (36.4, 0, zf + .55), weiss, .1)
    m.an(*T, N.fertig(), G.fertig(), H_.fertig(), eltern=schiff); rad = []
    for i, (x, z, l) in enumerate(((mx + .9, zt + 4.75, 2.9), (mx + 9.5, ze + 2.5, 2.2))):
        E = Netz(f'm05_radar{i}'); E.box((.26, l, .30), (0, 0, .25), rel, .06); E.zyl((0, 0, -.55), (0, 0, .15), .2, grau, 10); o = E.fertig((x, 0, z)); m.an(o, bewegt=True, eltern=schiff); rad.append(o)
    G2 = Netz('m05_radarfuss'); G2.zyl((mx + 9.5, 0, ze - .1), (mx + 9.5, 0, ze + 2.), .12, weiss, 8); m.an(G2.fertig(), eltern=schiff); return R, rad, pf, (mx - .3, zt + 15.2)

# ---------- Figuren im Schutzanzug ----------
def anzug(wer, lage_, name, ziel=4200):
    """Figur wird zum gesichtslosen Helfer im weißen Overall: Stoff liegt weit an, Kapuze, dunkle Schutzbrille, Maske, blaue Handschuhe"""
    F = fg._daten(wer)[0]; P = fg.punkte(wer, lage_); o0 = P[:, 2].max(); v = P[F]; n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); nv = np.zeros_like(P); [np.add.at(nv, F[:, i], n) for i in range(3)]; nv /= np.linalg.norm(nv, axis=1)[:, None] + 1e-12; h = P[:, 2] - (o0 - .27); kopf = h > 0; kp = P[P[:, 2] > o0 - .2].mean(0); dick = np.where(kopf, .020, .030) * np.where(P[:, 2] < .10, .3, 1.); Q_ = P + nv * dick[:, None]
    k = kopf; r = Q_[k] - kp; Q_[k] = kp + r * np.array((1.06, 1.05, 1.0)); q = Q_ - kp; vorn = -q[:, 1]; c = np.tile(np.array(srgb('#e9ece8')[:3]), (len(P), 1)); schuh = P[:, 2] < .09; c[schuh] = srgb('#2b3033')[:3]
    stirn = (vorn > .045) & (np.abs(q[:, 0]) < .078) & kopf; c[stirn & (h > .105) & (h < .165)] = srgb('#10191c')[:3]; c[stirn & (h <= .105) & (h > .02)] = srgb('#b9c6cc')[:3]
    me = bpy.data.meshes.new(name); me.from_pydata(Q_.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel())
    def f(nt, b): a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(_mal(nt, a.outputs[0], _rau(nt, koord(nt), 3., 4, .3, .7, .86, 1.04)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; nt.links.new(_bump(nt, _rau(nt, koord(nt, (1, 1, .45)), 9., 4, .3, .7, 0, 1, 1.2), .8, .0007), b.inputs['Normal'])
    me.materials.append(G_('m05_anzug', f)); return link(bpy.data.objects.new(name, me))
def boot(m, el):
    """festes Schlauchboot (7,4 m) mit Steuerstand und Außenborder, Bug nach +x"""
    gu = lack('m05_gummi', '#3a4145', .0, .55, fleck=.2); dk = lack('m05_dunkel', '#23292c', .3, .5); gr = lack('m05_bootgrau', '#97a09f', .05, .45); al = lack('m05_stahl', '#8b9496', .1, .35, metall=.6); gl = M('m05_glas', '#0b1418', .06, 0., .4); si = lack('m05_leine', '#c9ccc6', 0., .7); lp = m.glut(leucht('m05_bootslicht', '#fff2d8', 12.)); kis = lack('m05_kiste', '#c3c9c6', 0., .5)
    N = Netz('m05_boot'); P = [(-3.6, -1.02, .55), (-1., -1.08, .56), (1.2, -1.02, .60), (2.4, -.80, .68), (3.2, -.44, .78), (3.55, 0, .82), (3.2, .44, .78), (2.4, .80, .68), (1.2, 1.02, .60), (-1., 1.08, .56), (-3.6, 1.02, .55)]
    q = [spline([(i, p) for i, p in enumerate(P)], t) for t in np.linspace(0, 10, 61)]; r = [.12 if i in (0, 60) else .22 if i in (1, 59) else .27 for i in range(61)]; N.zug(q, r, gu, 16); [N.zug([(p[0], p[1] * 1.0 + (.255 if p[1] > .01 else -.255 if p[1] < -.01 else 0) + 0, p[2] + .04 + dz) for p in q[2:27]], .020, si, 6) for dz in (0.,)]; N.zug([(p[0], p[1] + .255, p[2] + .04) for p in q[34:59]], .020, si, 6)
    V = [(x, y, z) for x, b_, k in ((-3.3, .95, -.20), (-1, .98, -.22), (1.2, .85, -.15), (2.5, .5, .15), (3.35, .05, .62)) for y, z in ((-b_, .42), (-b_ * .9, .18), (0, k), (b_ * .9, .18), (b_, .42))]; N.add(V, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(4) for j in range(4)], gr, True); N.box((5.4, 1.72, .08), (-.5, 0, .36), dk); N.box((.1, 1.8, .55), (-3.3, 0, .55), gr)
    N.box((.55, .75, 1.0), (-.95, 0, .88), gr, .06); N.box((.06, .72, .45), (-.70, 0, 1.55), gl, .02, (0, -.35, 0)); N.box((.7, .7, .55), (-1.85, 0, .66), dk, .06); N.box((.95, .62, .42), (1.15, .25, .62), kis, .05); N.box((.55, .45, .35), (1.95, -.18, .60), kis, .04)
    N.box((.55, .46, .72), (-3.72, 0, 1.12), dk, .12); N.zyl((-3.75, 0, .9), (-3.72, 0, -.35), .11, dk, 10); [N.zyl((-2.75, y, .4), (-2.95, y, 2.05), .035, al, 8) for y in (-.75, .75)]; N.zyl((-2.95, -.75, 2.05), (-2.95, .75, 2.05), .035, al, 8); N.zyl((-2.95, 0, 2.05), (-2.95, 0, 2.45), .02, al, 6); N.dreh([(0, 0), (.06, 0), (.06, .13), (0, .14)], (-2.95, 0, 2.45), lp, 10)
    o = m.an(N.fertig(), eltern=el); M_ = []
    for i, (w, l, x, y, z, rz) in enumerate((('p1', 'steht', -1.45, .02, .40, math.pi / 2), ('p5', 'steht2', .30, -.38, .40, math.pi / 2 + .25), ('p3', 'arme', 2.0, .32, .44, math.pi / 2 - .30))): a = anzug(w, l, f'm05_helfer{i}'); a.location = (x, y, z); a.rotation_euler = (0, 0, rz); m.an(a, bewegt=True, eltern=el); M_.append((a, rz))
    return M_
def bootswelle(m, el):
    """sanfte Bugwellen und Schaumspur hinter dem Boot, Stärke über einen Wert regelbar"""
    mt, loc = kielwasser_mat('m05_kielwasser', '#0d1b1a', .05, '#c6cfcb', 1.1); nt = mt.node_tree; mx = next(n for n in nt.nodes if n.type == 'MIX_SHADER'); alt = mx.inputs[0].links[0].from_socket; k = nt.nodes.new('ShaderNodeValue'); nt.links.new(math_(nt, 'MULTIPLY', alt, k.outputs[0]), mx.inputs[0]); m.vals += [(loc, 'default_value'), (k.outputs[0], 'default_value')]
    x = np.linspace(4.5, -20, 150); y = np.linspace(-9, 9, 120); X, Y = np.meshgrid(x, y); d = np.maximum(3.4 - X, 0); a = np.abs(Y); c = .55 + .30 * d; ein = ss_(0, 1.5, d) * np.exp(-d / 13); H_ = .16 * ein * np.exp(-((a - c) / (.35 + .035 * d)) ** 2) + .09 * ein * np.exp(-((a - c * .62) / (.3 + .03 * d)) ** 2) * (d > 3) - .035
    heck = np.maximum(-3.6 - X, 0); hin = (X < -3.6); sch = .85 * ein * np.exp(-((a - c + .15) / (.25 + .03 * d)) ** 2) * np.exp(-d / 7) + hin * .95 * np.exp(-heck / 8) * np.exp(-(a / (.55 + .07 * heck)) ** 2) + .55 * np.exp(-((a - 1.25) / .22) ** 2) * ((X < 2.2) & (X > -3.8)); rd = ss_(9, 7.5, a) * ss_(-20, -15, X); H_ += .06 * hin * np.exp(-heck / 9) * np.exp(-(a / .8) ** 2); o = gitter('m05_bootswelle', np.stack([X, Y, H_ * rd - .03 * (1 - rd)], -1), mt, attrs={'schaum': np.clip(sch * rd, 0, 1), 'deckt': np.clip((H_ - .0) / .05, 0, 1) * rd}); o.visible_shadow = False; m.an(o, eltern=el); return loc, k.outputs[0]
def ss_(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

def bau():
    m = Mini(5); him = himmel_mat('m05_himmel', [(0, '#a9bab1'), (.16, '#93a8a1'), (.32, '#70877f'), (.52, '#4b6063'), (.76, '#2c3c42'), (1, '#18232a')], (-.30, .20), .92, .55, '#a9b8b2', .05, H, ((.16, '#ffe6c2', .55), (.45, '#d9d3b8', .16)), (.30, 1.0), (.42, .74), wsc=(1.3, 8.)); huelle(m, him, M('m05_grund', '#0c1413', .9))
    lava = lavamat(); m.glut(lava); land(m, 'm05_insel', 'm05', lava, 3.6, .012, Z0, stufe=1, glaett=1.1)
    wm, W_ = meer_mat('m05_meer', '#081312', '#12211f', .035, .16, 22., None, (1., 1.9, 1.)); kante = m.glut(kantenmat('m05_kante', '#040908', '#35544f', Z0, .40)); o, st = meer(m, 'm05_meer', wm, W_, Z0, nx=190, ny=230, wind=4.5, hoehe=.26, meter=150., steil=.6, seed=9, tempo=.55, skirt=kante, ruhig=.2); S_ = [st]
    liegt = m.an(empty('m05_liegt')); liegt.location = (*ORT, Z0); liegt.rotation_euler = (0, 0, KURS); liegt.scale = (S,) * 3; schiff = m.an(empty('m05_schiff'), bewegt=True, eltern=liegt); R, rad, pf, (fx, fz) = schiffbau(m, schiff)
    gelb = m.glut(stoffmat('m05_flagge', '#ffc800', .35, .16)); fl, fst, fw = fahne('m05_flagge', 11.5, 7.6, gelb); fl.location = (fx - .16, 0, fz - 4.2); m.an(fl, bewegt=True, eltern=schiff); m.vals += fw
    c, s_ = math.cos(KURS), math.sin(KURS); ziel = Vector((ORT[0] + (c * pf.x - s_ * pf.y) * S, ORT[1] + (s_ * pf.x + c * pf.y) * S)); start = Vector((.150, .055)); ende = ziel + Vector((.035, -.085)); kurs = (ende - start).normalized(); WEG = (ende - start).length
    fahrt = m.an(empty('m05_bootsfahrt'), bewegt=True); fahrt.scale = (SB,) * 3; fahrt.rotation_euler = (0, 0, math.atan2(kurs.y, kurs.x)); bt = m.an(empty('m05_boot_lage'), bewegt=True, eltern=fahrt); helfer = boot(m, bt); loc, kraft = bootswelle(m, fahrt)
    S_.append(schleier(m, 'm05_dunst1', (-.46, 1.00), (.47, 1.03), Z0 + .001, Z0 + .22, '#a7b8b1', .72, .72, tempo=.010)); S_.append(schleier(m, 'm05_dunst2', (-.49, .86), (.49, .95), Z0 + .001, Z0 + .10, '#9db0a9', .62, .50, tempo=-.008))
    m.lampe((0., .34, 1.20), (.02, .66, .12), .85, 26., '#cfe0dc', groesse_y=.55); m.lampe((-.42, .10, .62), (.05, .60, .16), .34, 9., '#e9efe6'); m.lampe((-.34, 1.04, .46), (.1, .5, .1), .22, 7., '#ffdcae'); tuer = m.lampe((ziel.x + .004, ziel.y - .012, Z0 + .020), (ziel.x + .03, ziel.y - .14, Z0), .006, .035, '#ffd09a', art='POINT')
    T0, TAU_ = .8, 7.5
    def bewegung(t):
        for f in S_: f(t)
        schiff.location = (0, 0, .05 * math.sin(t * .55)); schiff.rotation_euler = (math.radians(.25) * math.sin(t * .42 + 1.), math.radians(.10) * math.sin(t * .37), math.radians(.35) * math.sin(t * .11)); fst(t); fl.rotation_euler = (0, 0, .10 * math.sin(t * .43) + .06 * math.sin(t * .71 + 2.) + .20); [setattr(o_, 'rotation_euler', (0, 0, t * w)) for o_, w in zip(rad, (2.4, -3.1))]
        q = math.tanh((t - T0) / TAU_); weg = WEG * (.5 + .5 * q); v = 1 - q * q; p = start + kurs * weg; fahrt.location = (p.x, p.y, Z0); bt.location = (0, 0, .03 + .035 * math.sin(t * 1.9) + .02 * math.sin(t * 3.1 + 1)); bt.rotation_euler = (.030 * math.sin(t * 1.45 + .5), -.035 * v + .020 * math.sin(t * 1.9 + 1.2), .02 * math.sin(t * .6))
        for i, (a, rz) in enumerate(helfer): a.rotation_euler = (-.028 * math.sin(t * 1.45 + .5) , .018 * math.sin(t * 1.3 + i * 2.), rz + .10 * math.sin(t * (.33 + .07 * i) + i * 1.9))
        loc.default_value = (weg / SB * 1.0, 0, t * .10); kraft.default_value = min(1., .12 + v)
    m.bewegung = bewegung; bewegung(0.)
    m.kam['nah'] = lambda t: ((.300 - .012 * t, -.420 + .028 * t, .245 - .001 * t), (.010 - .002 * t, .80, .205), 43.5); return m
