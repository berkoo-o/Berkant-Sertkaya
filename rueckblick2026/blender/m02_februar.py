# Februar: beladener Öltanker in der Straße von Hormus, Abendglut, Boje mit rotem Warnlicht. Schiff in echten Metern (215 m), Maßstab 1 : 215 Fachbreiten.
from m0205_teile import *
S = 1 / 215.; Z0 = .070; KURS = math.radians(-128.); ORT = (.045, .665)
def rumpfstahl():
    def f(nt, b):
        L = nt.links; o = koord(nt); s = xyz(nt, o); c = _misch(nt, _rau(nt, o, .07, 6, .32, .68), '#2a333c', '#181f26'); c = _mal(nt, c, _rau(nt, koord(nt, (.5, .5, .10)), 1., 5, .35, .75, 1.12, .80))
        q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = .5; L.new(vek(nt, math_(nt, 'ADD', s[0], math_(nt, 'MULTIPLY', s[1], .0)), s[2]), q.inputs['Vector'])
        for n, v in (('Scale', 1.), ('Brick Width', 9.6), ('Row Height', 2.35), ('Mortar Size', .045), ('Mortar Smooth', .3), ('Bias', 0.), ('Color1', srgb('#ffffff')), ('Color2', srgb('#dfdfdf')), ('Mortar', srgb('#a9a9a9'))): q.inputs[n].default_value = v
        mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L.new(c, mu.inputs[0]); L.new(q.outputs['Color'], mu.inputs[1]); c = mu.outputs[0]
        schramme = math_(nt, 'MULTIPLY', _rau(nt, koord(nt, (.06, .06, 2.4)), 1., 5, .60, .72, 0, .42), _bereich(nt, s[2], 1.6, 3.2)); c = _misch(nt, schramme, c, '#5e6468')
        lauf = math_(nt, 'MULTIPLY', _rau(nt, koord(nt, (.85, .85, .045), (3, 1, 0)), 1., 6, .54, .70), _rau(nt, o, .05, 3, .38, .62, .25, 1.)); c = _misch(nt, math_(nt, 'MULTIPLY', lauf, .85), c, '#7a3b1b'); nah = math_(nt, 'MULTIPLY', _rau(nt, o, .55, 7, .55, .70), _bereich(nt, s[2], 5.2, 1.8, .15, .9)); c = _misch(nt, nah, c, '#5d2d17')
        wl = math_(nt, 'MULTIPLY_ADD', _rau(nt, koord(nt, (.10, .10, .2)), 1., 5, .3, .7), .30, 2.95); rot = _misch(nt, _rau(nt, koord(nt, (.4, .4, .16)), 1., 6, .32, .7), '#8a2a1c', '#4a1a14'); rot = _misch(nt, _rau(nt, koord(nt, (.3, .3, 1.6)), 1., 5, .58, .75, 0, .5), rot, '#8d8378'); rot = _misch(nt, _bereich(nt, s[2], 1.05, .3, 0, .72), rot, '#1d2319')
        c = _misch(nt, _bereich(nt, math_(nt, 'SUBTRACT', s[2], wl), -.02, .02), rot, c); salz = math_(nt, 'MULTIPLY', _rau(nt, koord(nt, (.22, .22, .30)), 1., 6, .50, .72, 0, .34), _bereich(nt, s[2], 5., 2.)); c = _misch(nt, salz, c, '#8f8f8a'); L.new(c, b.inputs['Base Color'])
        L.new(_rau(nt, koord(nt, (.3, .3, .3)), 1., 5, .3, .7, .34, .62), b.inputs['Roughness']); rip = nt.nodes.new('ShaderNodeTexWave'); rip.wave_type = 'BANDS'; rip.bands_direction = 'X'; rip.wave_profile = 'SIN'; rip.inputs['Scale'].default_value = .105; L.new(o, rip.inputs['Vector'])   # durchscheinende Spanten
        L.new(_bump(nt, q.outputs['Fac'], .5, -.00025, _bump(nt, math_(nt, 'MULTIPLY', rip.outputs['Fac'], _rau(nt, o, .09, 3, .3, .7, .3, 1.)), .5, .0011, _bump(nt, _rau(nt, o, .16, 3, .3, .7), .5, .0022))), b.inputs['Normal'])
    return G_('m02_rumpf', f)
def decksrot():
    def f(nt, b):
        L = nt.links; o = koord(nt); c = _misch(nt, _rau(nt, o, .16, 6, .32, .7), '#6b3024', '#3f211b'); c = _misch(nt, _rau(nt, koord(nt, (.06, .5, .5)), 1., 6, .52, .74, 0, .6), c, '#8a6a58'); c = _misch(nt, _rau(nt, o, .7, 7, .60, .74, 0, .7), c, '#26201d'); L.new(c, b.inputs['Base Color']); L.new(_rau(nt, o, .11, 5, .38, .62, .22, .74), b.inputs['Roughness']); L.new(_bump(nt, _rau(nt, o, .5, 5, .3, .7), .35, .0006), b.inputs['Normal'])
    return G_('m02_deck', f)
def felsmat():
    """gebankter Kalk der Meerenge: schräg liegende Schichten, helle Schutthänge in den Rinnen, dunkler Brandungssaum, nach hinten im Dunst"""
    def f(nt, b):
        L = nt.links; o = koord(nt); s = xyz(nt, o); st, mu = attr(nt, 'steil'), attr(nt, 'mulde'); lage_ = math_(nt, 'MULTIPLY_ADD', s[0], .34, math_(nt, 'MULTIPLY_ADD', s[1], -.16, s[2])); lage_ = math_(nt, 'MULTIPLY_ADD', _rau(nt, o, 9., 4, .3, .7), .022, lage_); sch = vek(nt, 0, 0, lage_)
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 62.; n.inputs['Detail'].default_value = 5; n.inputs['Roughness'].default_value = .7; L.new(sch, n.inputs['Vector']); band = _bereich(nt, n.outputs[0], .34, .66); c = _misch(nt, band, '#54392a', '#a57c58'); c = _misch(nt, _rau(nt, o, 30., 6, .35, .7, 0, .6), c, '#6d5040'); c = _misch(nt, math_(nt, 'MULTIPLY', _bereich(nt, mu, .50, .30), _bereich(nt, st, 1.6, .7)), c, '#b08c68'); c = _mal(nt, c, _bereich(nt, mu, .25, .62, .55, 1.12)); c = _misch(nt, _bereich(nt, s[2], Z0 + .012, Z0 + .002, 0, .9), c, '#1a1512')
        L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .2; L.new(_bump(nt, n.outputs[0], .55, .0055, _bump(nt, _rau(nt, o, 95., 7, .3, .7), .75, .0050)), b.inputs['Normal'])
        d = _bereich(nt, s[1], .72, 1.20, 0, 1.); L.new(_misch(nt, d, (0, 0, 0, 1), '#b8502c'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16
    return G_('m02_fels', f)

def tanker(m, fahrt, schiff):
    rump = rumpfstahl(); deckm = decksrot(); weiss = lack('m02_weiss', '#c9c3b4', .42, .5); grau = lack('m02_grau', '#8d8f8c', .5, .5); rohr = lack('m02_rohr', '#a8a294', .55, .42); dunkel = lack('m02_dunkel', '#24272a', .4, .55); buff = lack('m02_kran', '#c08a3a', .5, .5); kette = lack('m02_kette', '#3a2d26', .7, .6, metall=.5); rost = lack('m02_rostbraun', '#5d3022', .5, .75); ring = lack('m02_reling', '#bdb8ab', .35, .5)
    oran = M('m02_orange', '#c8481c', .5); glas = M('m02_glas', '#0c1216', .08, 0., .3); warm = m.glut(leucht('m02_kabine', '#ffc27a', 2.4)); warm2 = m.glut(leucht('m02_bruecke', '#ffd9a0', 1.6)); flut = m.glut(leucht('m02_flutlicht', '#ffe6bd', 26.)); rotl = m.glut(leucht('m02_topp_rot', '#ff3020', 9.)); gruen = m.glut(leucht('m02_seite_backbord', '#ff2a1c', 16.))
    dk = lambda u: 7.4 + 2.9 * ss(.880, .890, u) + 1.3 * ss(.88, 1., u) ** 2 + .5 * ss(.2, 0., u); ob = lambda u: dk(u) + .22 + 1.15 * ss(.945, .962, u)
    R = Rumpf(203., 42., dk, ob, bug=.775, heck=.17, ausfall=8.5, uebh=4.); T = R.netz('m02_rumpf', rump, deckm, rump)
    N = Netz('m02_deckwerk'); B = Netz('m02_aufbau'); F = Netz('m02_back'); rnd = np.random.default_rng(7); dz = 7.4; hi = lambda y: .25 * (1 - (y / 21.) ** 2)
    # ---- Relings
    for s_ in (1, -1): reling(N, R.linie(.165, .876, .30, .25 * 0, 80, s_), ring, 1.15, 3, 2.4, .05); reling(F, R.linie(.892, .946, .30, 0, 16, s_), ring, 1.15, 3, 2., .05)
    P = [p for p in R.linie(0, .165, .30, 0, 16, 1)]; reling(N, [(P[0][0] + .3, y, P[0][2]) for y in np.linspace(-P[0][1], P[0][1], 8)], ring, 1.15, 3, 2.4, .05); [reling(N, R.linie(0.003, .165, .30, 0, 16, s_), ring, 1.15, 3, 2.4, .05) for s_ in (1, -1)]
    # ---- Decksträger, Rohrleitungen, Laufsteg
    for x in np.arange(-60, 84, 7.2):
        w = R.b((x + 105.5) / 215., .95) - 1.2; N.prisma([(-w, dz - .1), (w, dz - .1), (w, dz + .34), (0, dz + .62), (-w, dz + .34)], x - .12, x + .12, rost, 'x')
    LR = [(-7.4, .42), (-6.1, .42), (-4.8, .42), (-3.7, .28), (3.3, .34), (4.3, .24), (5.4, .5), (6.9, .5), (8.1, .20)]
    for x in np.arange(-58, 82, 7.2): N.box((.30, 17.4, .26), (x + 3.6, .3, dz + 1.45), grau); [N.box((.22, .22, 1.3), (x + 3.6, y, dz + .75), grau) for y in (-8.3, -2.6, 2.4, 8.8)]
    for k, (y, r) in enumerate(LR):
        z = dz + 1.60 + r; e = 78 - 3.1 * (k % 4); P = [(-63, y, z)]
        for xb in ((-27., 40.) if r > .3 else ()): P += [(xb, y, z), (xb + .6, y, z + .6), (xb + .6, y, z + 1.9), (xb + 1.2, y, z + 2.5), (xb + 3.4, y, z + 2.5), (xb + 4., y, z + 1.9), (xb + 4., y, z + .6), (xb + 4.6, y, z)]
        P.append((e, y, z)); N.zug(P, r, rohr if k % 3 else rost, 12)
        for x in np.arange(-52 + k, e - 4, 14.4):
            if all(abs(x - q) > 7 for q in (-25, 42)): N.zyl((x - .16, y, z), (x + .16, y, z), r * 1.55, grau, 12)
        if r > .3:
            for x in (-44 + 2.1 * k, 22 + 1.7 * k, 62 - 1.2 * k): N.box((1.1, r * 2.3, r * 2.3), (x, y, z), dunkel, .08); N.zyl((x, y, z), (x, y, z + 1.5), .07, dunkel, 6); N.ring(.42, (x, y, z + 1.5), oran, .05, 14, 5, (0, 0, 1))
    N.box((146, 1.3, .10), (9, 0, dz + 3.1), grau); [reling(N, [(-64, y, dz + 3.15), (82, y, dz + 3.15)], ring, 1.1, 2, 2.4, .045) for y in (.62, -.62)]
    for x in np.arange(-60, 82, 7.2): [N.zyl((x, y, dz + .2), (x, y, dz + 3.1), .09, grau, 6) for y in (.6, -.6)]
    for x in (-38, -8, 34, 64): N.box((2.6, 2.6, .12), (x, 0, dz + 4.9), grau); [N.zyl((x + a, c, dz + 3.1), (x + a, c, dz + 4.9), .08, grau, 6) for a in (-1.1, 1.1) for c in (-1.1, 1.1)]; N.zyl((x, 0, dz + 4.9), (x, 0, dz + 6.3), .22, oran, 10); N.zyl((x - .2, 0, dz + 6.4), (x + 2.1, .5, dz + 7.2), .16, oran, 10, .10); reling(N, [(x - 1.2, -1.2, dz + 4.95), (x + 1.2, -1.2, dz + 4.95), (x + 1.2, 1.2, dz + 4.95), (x - 1.2, 1.2, dz + 4.95)], ring, 1., 2, 1.2, .04)
    # ---- Tanks: Luken, Entlüfter, Waschluken
    for i, x in enumerate(np.arange(-52, 80, 21.6)):
        for s_ in (1, -1):
            y = 12.6 * s_; zz = dz + hi(y); N.zyl((x, y, zz - .1), (x, y, zz + 1.05), 1.05, grau, 20); N.zyl((x, y, zz + 1.05), (x, y, zz + 1.22), 1.25, dunkel, 20); N.zyl((x - .9, y, zz + 1.3), (x + .9, y, zz + 1.3), .06, grau, 6)
            for j, (a, c) in enumerate(((6.5, 11.2), (-6., 15.6), (4., 16.6), (9., 13.8))): N.zyl((x + a, c * s_, dz), (x + a, c * s_, dz + .7), .45, rost, 12); N.zyl((x + a, c * s_, dz + .7), (x + a, c * s_, dz + .8), .56, grau, 12)
            N.zyl((x + 2.6, 10.6 * s_, dz), (x + 2.6, 10.6 * s_, dz + 3.1), .17, rohr, 10); N.zyl((x + 2.6, 10.6 * s_, dz + 3.1), (x + 2.6, 10.6 * s_, dz + 3.7), .36, oran, 12, .26)
            N.box((1.9, 1.2, 1.1), (x - 2.8, 15.2 * s_, dz + .6), grau, .08); N.zyl((x - 7.4, 17.6 * s_, dz), (x - 7.4, 17.6 * s_, dz + 1.3), .30, dunkel, 12); N.zyl((x - 7.4, 17.6 * s_, dz + 1.1), (x - 7.4, 17.6 * s_, dz + 1.45), .55, dunkel, 12)
    # ---- Anschlüsse mittschiffs, Schlauchkräne
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6, 5.6)):
        r = .46 if i < 4 else .26; z = dz + 2.95; N.zug([(x, -16.6, z), (x, -9.4, z), (x, -8.9, z - .4), (x, -8.6, dz + 1.7)], r, rohr, 12); N.zug([(x, 16.6, z), (x, 9.9, z), (x, 9.5, z - .4), (x, 9.2, dz + 1.7)], r, rohr, 12)
        for s_ in (1, -1): N.zyl((x, 16.6 * s_, z), (x, 16.95 * s_, z), r * 1.75, grau, 16); N.zyl((x, 16.98 * s_, z), (x, 17.2 * s_, z), r * 1.6, oran if i % 2 else dunkel, 16); N.box((.7, 1.3, 1.1), (x, 14.4 * s_, z), dunkel, .1); N.zyl((x, 14.4 * s_, z), (x, 14.4 * s_, z + 1.5), .06, grau, 6); N.ring(.40, (x, 14.4 * s_, z + 1.5), oran, .045, 14, 5, (0, 0, 1)); N.box((.5, .5, 2.6), (x, 12.4 * s_, dz + 1.3), grau)
    for s_ in (1, -1):
        N.box((13, 3.0, .9), (1, 17.2 * s_, dz + .55), rost, .1); N.zyl((10.5, 11.5 * s_, dz), (10.5, 11.5 * s_, dz + 8.4), .85, buff, 20); N.box((2.4, 2.2, 2.0), (10.5, 11.5 * s_, dz + 9.2), buff, .15); N.box((1.3, 1.1, 1.5), (11.6, 12.9 * s_, dz + 8.9), glas, .1)
        a, e = np.array((11.2, 11.5 * s_, dz + 9.6)), np.array((35., 11.5 * s_, dz + 6.6)); [N.zyl(a + (0, c, d_), e + (0, c * .4, d_ * .4), .11, buff, 6) for c in (-.55, .55) for d_ in (-.45, .45)]
        for q in np.arange(0, 1, .045): c = a + (e - a) * q; w = .55 * (1 - .6 * q); N.zyl(c + (0, -w, -w * .8), c + (e - a) * .045 + (0, w, -w * .8), .06, buff, 4, kappe=False); N.zyl(c + (0, w, -w * .8), c + (e - a) * .045 + (0, w, w * .8), .06, buff, 4, kappe=False); N.zyl(c + (0, -w, w * .8), c + (e - a) * .045 + (0, -w, -w * .8), .06, buff, 4, kappe=False)
        N.zyl((10.5, 11.5 * s_, dz + 10.2), (10.5, 11.5 * s_, dz + 13.4), .16, buff, 8); N.zyl((10.5, 11.5 * s_, dz + 13.3), e + (-1, 0, .3), .05, dunkel, 5); N.box((.5, 2.4, 5.6), (33.5, 11.5 * s_, dz + 2.9), grau); N.zyl(e, e + (0, 0, -2.2), .05, dunkel, 5); N.box((.4, .4, .7), e + (0, 0, -2.4), oran, .05)
    # ---- Klampen, Poller, Lüfter längs der Bordwand
    for s_ in (1, -1):
        for u in (.22, .30, .40, .52, .64, .75, .85): p = R.linie(u, u + .001, 1.7, 0, 2, s_)[0]; N.box((2.6, .9, .16), (p[0], p[1], p[2] + .1), dunkel); [N.zyl((p[0] + a, p[1], p[2]), (p[0] + a, p[1], p[2] + 1.05), .26, dunkel, 12) for a in (-.8, .8)]; [N.zyl((p[0] + a, p[1], p[2] + 1.05), (p[0] + a, p[1], p[2] + 1.15), .36, dunkel, 12) for a in (-.8, .8)]
        for x in (-48, 24, 58):
            N.zyl((x, 18.6 * s_, dz), (x, 18.6 * s_, dz + 8.6), .13, grau, 8, .09); N.box((.7, 1.0, .22), (x, 18.3 * s_, dz + 8.7), grau); N.box((.5, .8, .06), (x, 18.3 * s_, dz + 8.56), flut)
    # ---- Aufbau achtern
    W = lambda i, p=.42: warm if rnd.random() < p else glas
    B.box((31, 36, 3.6), (-81.5, 0, dz + 1.9), weiss, .1); reihe(B, 'x+', -66, -16, 16, dz + 2.3, .9, .9, 3.4, lambda i: W(i, .14), grau); [reihe(B, 'y' + v, 18 * w, -95, -68, dz + 2.3, .9, .9, 3.6, lambda i: W(i, .14), grau) for v, w in (('+', 1), ('-', -1))]
    reling(B, [(-66.2, 17.8, dz + 3.7), (-66.2, -17.8, dz + 3.7)], ring, 1.1, 3, 2., .05); [reling(B, [(-66.2, 17.8 * s_, dz + 3.7), (-96.8, 17.8 * s_, dz + 3.7)], ring, 1.1, 3, 2., .05) for s_ in (1, -1)]
    z = dz + 3.7
    for e in range(5):
        B.box((19, 27, 2.9), (-78, 0, z + 1.45), weiss); B.box((19.5, 31, .22), (-78, 0, z + 2.9), weiss); reihe(B, 'x+', -68.5, -12.6, 12.6, z + 1.65, .95, 1.15, 2.8, lambda i: W(i, .17), grau); B.box((.05, 27.02, .10), (-68.48, 0, z + .5), rost)
        for v, w in (('+', 1), ('-', -1)):
            reihe(B, 'y' + v, 13.5 * w, -86.5, -70, z + 1.65, .9, 1.05, 3., lambda i: W(i, .16), grau); fenster(B, 'y' + v, 13.5 * w, -78.4, z + 1.15, .85, 2., dunkel, grau); reling(B, [(-68.4, 15.4 * w, z + 3.0), (-87.6, 15.4 * w, z + 3.0)], ring, 1.1, 3, 1.9, .05); reling(B, [(-68.35, 15.4 * w, z + 3.0), (-68.35, 13.6 * w, z + 3.0)], ring, 1.1, 3, 1.9, .05); leiter(B, (-86. + 7 * (e % 2), 14.6 * w, z), (-86. + 7 * (1 - e % 2) - 1.5 + 3 * (e % 2), 14.6 * w, z + 2.95), ring, .8, .32); [B.zyl((x, 15.3 * w, z), (x, 15.3 * w, z + 2.9), .09, grau, 6) for x in (-87.4, -81, -74.6, -68.7)]
            B.box((.06, .5, .16), (-68.47, 12.95 * w, z + 2.55), flut)
        z += 3.0
    zb = z; B.box((11.5, 41.5, .35), (-73.6, 0, zb), weiss, .08)                    # Brückendeck mit Nocken
    for s_ in (1, -1):
        reling(B, [(-68.1, 11.4 * s_, zb + .2), (-68.1, 20.5 * s_, zb + .2), (-79.1, 20.5 * s_, zb + .2), (-79.1, 11.4 * s_, zb + .2)], ring, 1.15, 3, 1.8, .05); B.box((.10, 9.2, 1.0), (-68., 16. * s_, zb + .72), weiss); B.box((2.2, 1.6, 2.4), (-71., 19.6 * s_, zb + 1.4), weiss, .1); fenster(B, 'x+', -69.9, 19.6 * s_, zb + 1.75, 1.2, .9, warm2, dunkel); fenster(B, 'y+' if s_ > 0 else 'y-', 20.4 * s_, -71., zb + 1.75, 1.5, .9, warm2, dunkel)
        [B.zyl((x, 13.5 * s_, zb - 5.5), (x, 19.8 * s_, zb - .2), .16, weiss, 8) for x in (-71, -77)]; B.box((.5, .3, .5), (-69., 20.75 * s_, zb + .6), gruen if s_ > 0 else dunkel)
    B.box((13, 21, 1.35), (-75.6, 0, zb + .85), weiss, .05); B.box((13, 21, .7), (-75.6, 0, zb + 3.2), weiss, .05); B.box((12.6, 20.6, 1.4), (-75.6, 0, zb + 2.2), glas); B.box((14.6, 23, .24), (-75.4, 0, zb + 3.6), weiss, .06)   # Ruderhaus mit durchlaufendem Fensterband
    for y in np.linspace(-10.2, 10.2, 13): B.box((.20, .22, 1.42), (-69.18, y, zb + 2.2), weiss); [B.box((.04, 1.42, 1.1), (-69.27, y + .85, zb + 2.2), warm2)] if y < 10 and int(round((y + 10.2) / 1.7)) in (2, 3, 6, 8) else 0
    for x in np.linspace(-81.6, -69.4, 8): [B.box((.22, .2, 1.42), (x, 10.38 * s_, zb + 2.2), weiss) for s_ in (1, -1)]
    zm = zb + 3.7; reling(B, [(-68.3, -11.2, zm), (-68.3, 11.2, zm), (-82.4, 11.2, zm), (-82.4, -11.2, zm), (-68.3, -11.2, zm)], ring, 1.1, 3, 1.9, .05)
    for a, c in ((-.9, -.9), (-.9, .9), (.9, -.9), (.9, .9)): B.zyl((-76 + a, c, zm), (-76 + a * .35, c * .35, zm + 10), .13, weiss, 8)
    for q in np.arange(0, 10, 1.25): w = .9 * (1 - .65 * q / 10); [B.zyl((-76 + a * w, b_ * w, zm + q), (-76 + c * w, d_ * w, zm + q + 1.2), .06, weiss, 5, kappe=False) for a, b_, c, d_ in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    B.box((2.2, 2.4, .14), (-75.4, 0, zm + 5.), weiss); B.box((1.6, 1.8, .14), (-75.7, 0, zm + 8.), weiss); B.zyl((-76, 0, zm + 10), (-76, 0, zm + 14.5), .08, weiss, 6); B.zyl((-76, -4.2, zm + 9.1), (-76, 4.2, zm + 9.1), .07, weiss, 6); [B.dreh([(.0, 0), (.75, .15), (1., .8), (.75, 1.5), (.0, 1.8)], (-73 - 6 * k, 6.6 * (1 - 2 * k), zm + 1.3), weiss, 18) for k in (0, 1)]; [B.zyl((-73 - 6 * k, 6.6 * (1 - 2 * k), zm), (-73 - 6 * k, 6.6 * (1 - 2 * k), zm + 1.4), .18, weiss, 8) for k in (0, 1)]
    [B.zyl((x, y, zm), (x, y, zm + h), .035, dunkel, 5) for x, y, h in ((-71, -8, 5.5), (-71, 9.6, 6.), (-81, 3, 7.), (-80, -9.6, 4.8))]; B.box((.3, .3, .35), (-76, 0, zm + 14.5), flut); B.box((.3, .3, .3), (-76, 4.2, zm + 9.3), rotl)
    # ---- Schornstein, Rettungsboot, Heckkran
    B.box((8.5, 12, 15.5), (-93.4, 0, dz + 11.3), weiss, .1); [B.box((.1, 9, .6), (-97.7, 0, dz + 6 + 1.1 * k), dunkel) for k in range(4)]; P = lambda f, z_: [(-93.4 + 4.3 * f * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)) - (z_ - 26) * .10, 4.0 * f * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)), z_) for a in np.arange(28) / 28 * TAU]
    zz = [dz + 18.9, dz + 21, dz + 21.02, dz + 23.6, dz + 23.62, dz + 26.4, dz + 27.2]; R_ = [P(f, q) for f, q in zip((1., .99, 1.005, .985, .97, .95, .93), zz)]; [B.add(np.array(R_[k] + R_[k + 1]), [(i, (i + 1) % 28, 28 + (i + 1) % 28, 28 + i) for i in range(28)], (dunkel, dunkel, buff, dunkel, dunkel, dunkel)[k], True) for k in range(6)]; B.flach(R_[6], dunkel)
    [B.zyl((-93.6 + a, c, dz + 26), (-94.1 + a, c, dz + 29.4), r, rost, 12) for a, c, r in ((.9, 0, .62), (-1., 1.3, .34), (-1., -1.3, .34), (-2.2, 0, .3))]
    for s_ in (1, -1): B.zyl((-99, 13 * s_, dz), (-99, 13 * s_, dz + 6.5), .5, buff, 14); B.zyl((-99, 13 * s_, dz + 6.4), (-91, 15.5 * s_, dz + 10.2), .3, buff, 10, .2); B.zyl((-91, 15.5 * s_, dz + 10.2), (-91, 15.5 * s_, dz + 7.6), .05, dunkel, 5)
    B.X = lage((-103.5, 0, dz + 7.2), (0, math.radians(28), 0)); B.dreh([(0, -5), (.9, -4.7), (1.5, -3.6), (1.7, 0), (1.6, 2.8), (1.1, 4.4), (0, 5)], (0, 0, 0), oran, 18, (-1, 0, 0)); [B.box((11, .25, .3), (0, y, -1.8), grau) for y in (-1.1, 1.1)]; B.X = Matrix(); [B.zyl((x, y, dz), (x, y, dz + h), .18, grau, 8) for x, h in ((-100, 7), (-104.5, 4.6)) for y in (-1.1, 1.1)]
    # ---- Back: Ankerwinden, Ketten, Poller, Vormast
    zf = dk(.93); FX = lambda u: float(R.x(u, .95)); x0 = FX(.888)
    F.box((.25, 33, 2.8), (x0 - .1, 0, dz + 1.5), rost); [fenster(F, 'x-', x0 - .22, y, dz + 1.4, .9, 1.9, dunkel, grau) for y in (-9, 9)]; F.prisma([(94, zf - .2), (94.4, zf - .2), (93.2, zf + 1.3), (93., zf + 1.3)], -12.5, 12.5, rost, 'y')
    for s_ in (1, -1):
        y = 5.4 * s_; xw = 89.5; F.box((3.4, 7.6, .3), (xw, y, zf + .25), dunkel); F.zyl((xw, y - 3.2, zf + 1.6), (xw, y + 3.2, zf + 1.6), .28, grau, 12)
        for a, r, l in ((-2.5, 1.15, .18), (-.9, 1.15, .18), (.5, 1.25, .16), (1.7, 1.25, .16)): F.zyl((xw, y + a, zf + 1.6), (xw, y + a + l, zf + 1.6), r, dunkel, 24)
        F.zyl((xw, y - 2.4, zf + 1.6), (xw, y - .85, zf + 1.6), .82, buff, 20); F.zyl((xw, y + .6, zf + 1.6), (xw, y + 1.75, zf + 1.6), .75, kette, 12); F.box((1.8, 1.5, 1.7), (xw - .3, y + 3.0, zf + 1.15), grau, .12); F.zyl((xw - .3, y + 3.9, zf + 1.2), (xw - .3, y + 4.9, zf + 1.2), .5, grau, 14)
        [F.box((2.2, .22, 1.7), (xw, y + a, zf + .95), grau, .04) for a in (-2.9, .2, 2.1)]
        hx, hy = FX(.973), 7.2 * s_; ankerkette(F, [(xw + .7, y + 1.15, zf + 1.95), (xw + 2.6, y + 1.2, zf + 1.05), (hx - 4., hy - .3 * s_, zf + .60), (hx - 1.2, hy, zf + .55), (hx - .3, hy + .1 * s_, zf + .25)], kette, .62, .085); F.box((1.6, 1.5, 1.), (hx - 4.2, hy - .25 * s_, zf + .28), dunkel, .08); F.ring(.72, (hx - .6, hy, zf + .34), dunkel, .2, 20, 8, (.35, 0, 1))
        for u, e in ((.905, 1.8), (.935, 1.6), (.975, 2.2)): p = R.linie(u, u + .001, e, 0, 2, s_)[0]; q = (p[0], p[1], dk(u)); F.box((2.4, .9, .16), (q[0], q[1], q[2] + .1), dunkel); [F.zyl((q[0] + a, q[1], q[2]), (q[0] + a, q[1], q[2] + 1.05), .28, dunkel, 12) for a in (-.75, .75)]
        [F.zyl((x, y_ * s_, zf), (x, y_ * s_, zf + 1.2), .28, weiss, 12) for x, y_ in ((85.5, 12.5), (97.8, 1.6))]; [F.dreh([(.28, 0), (.62, .05), (.62, .3), (.3, .55), (0, .6)], (x, y_ * s_, zf + 1.1), weiss, 14) for x, y_ in ((85.5, 12.5), (97.8, 1.6))]
    F.zyl((99.5, 0, zf), (99.5, 0, zf + 11.5), .30, weiss, 12, .16); [F.zyl((97.6, y, zf), (99.4, 0, zf + 6.8), .11, weiss, 8) for y in (-1.6, 1.6)]; F.box((1.2, 2.2, .1), (99.7, 0, zf + 7.2), weiss); F.box((.35, .35, .4), (99.75, 0, zf + 11.6), flut); F.box((.5, .5, .4), (100.2, 0, zf + 7.5), flut); leiter(F, (99.05, 0, zf), (99.05, 0, zf + 11), weiss, .5, .35)
    F.zyl((106.8, 0, dk(1.)), (107.4, 0, dk(1.) + 4.2), .06, weiss, 6)
    # ---- Anker in der Klüse (Backbord sichtbar), Ladelinien
    for s_ in (1, -1):
        u = .962; z = 6.7; p = np.array(R.punkt(u, z)) * (1, s_, 1); q = np.array(R.punkt(u - .004, z)) * (1, s_, 1); r = np.array(R.punkt(u, z - 1.5)) * (1, s_, 1); tx = (p - q) / np.linalg.norm(p - q); tz = (p - r) / np.linalg.norm(p - r); nn = np.cross(tx, tz) * s_ ; nn = nn / np.linalg.norm(nn); nn = nn if nn[1] * s_ > 0 else -nn; tz = np.cross(nn, tx); tz = tz if tz[2] > 0 else -tz; A = np.array([tx, nn, tz]).T; o = p + nn * .05; g = lambda a, b_, c: tuple(o + A @ np.array((a, b_, c)))
        F.ring(1.15, g(0, .05, .7), dunkel, .26, 26, 8, tuple(nn)); F.zyl(g(0, .1, .8), g(0, .45, -1.6), .24, kette, 10); F.zug([g(-1.35, .55, -.75), g(-1.25, .6, -1.45), g(-.6, .5, -1.95), g(0, .5, -2.05), g(.6, .5, -1.95), g(1.25, .6, -1.45), g(1.35, .55, -.75)], [.10, .26, .30, .34, .30, .26, .10], kette, 10); F.zyl(g(-.75, .35, -2.1), g(.75, .35, -2.1), .2, kette, 10)
    G = [N.fertig(), B.fertig(), F.fertig()]; m.an(*T, *G, eltern=schiff)
    # drehende Radarbalken
    rad = []
    for i, (x, z, l) in enumerate(((-74.7, zm + 5.9, 4.4), (-75.2, zm + 8.8, 3.4))): E = Netz(f'm02_radar{i}'); E.box((.34, l, .42), (0, 0, .35), weiss, .08); E.zyl((0, 0, -.7), (0, 0, .2), .22, grau, 10); o = E.fertig((x, 0, z)); m.an(o, bewegt=True, eltern=schiff); rad.append(o)
    return R, rad, zb

def bugwelle(m, R, fahrt):
    mt, loc = kielwasser_mat('m02_kielwasser', '#04101a', .08, '#a8a39c', .24); m.vals.append((loc, 'default_value')); U = np.concatenate([np.linspace(.12, .80, 60)[:-1], 1 - .20 * np.linspace(1, 0, 46) ** 1.7]); H0 = np.stack([R.x(U, 0 * U), R.b(U, 0 * U)], -1); H_ = np.concatenate([H0, (H0 * (1, -1))[::-1][1:]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(H_, axis=0), axis=1))]); d = np.abs(d - d[len(U) - 1]); t = np.gradient(H_, axis=0); n = np.stack([-t[:, 1], t[:, 0]], -1); n /= np.linalg.norm(n, axis=1)[:, None]; n[len(U) - 1] = (1, 0); n = n if n[10, 1] > 0 else -n
    n = gaussian_filter(n, (2.0, 0)); n /= np.linalg.norm(n, axis=1)[:, None]; s = np.concatenate([[-.8], np.linspace(0, 1, 44) ** 1.5 * 44]); P = np.zeros((len(s), len(H_), 3)); D_ = d[None]; s_ = s[:, None]; q = np.maximum(s_, 0); r = np.random.default_rng(2); wob = gaussian_filter(r.normal(size=P.shape[:2]), (1.5, 2.5)) * 2.6; c = 1.0 + .34 * D_ ** .96 + wob * .35; w = 1.5 + .055 * D_
    h = 2.5 * np.exp(-D_ / 42) * np.exp(-((q - c) / w) ** 2) * (1 + .25 * wob) + 1.5 * np.exp(-D_ / 9) * np.exp(-q / 2.4) + .9 * np.exp(-((D_ - 62) / 26) ** 2) * np.exp(-((q - 2 - .30 * np.maximum(D_ - 34, 0)) / 3.2) ** 2) + .55 * np.exp(-q / 1.3) - .35
    k = .92 * np.exp(-D_ / 48) * np.exp(-((q - c + .5) / (w * .95)) ** 2) + .95 * np.exp(-D_ / 20) * np.exp(-q / (3. + .35 * D_)) + .80 * np.exp(-q / (1.1 + .010 * D_)) * np.exp(-D_ / 190) + .34 * np.exp(-D_ / 80) * (q < c) * np.exp(-q / 16) + .55 * np.exp(-((D_ - 66) / 30) ** 2) * np.exp(-((q - 2 - .30 * np.maximum(D_ - 34, 0)) / 3.4) ** 2)
    k = np.clip(k + .05 * wob, 0, 1); rand = ss_(0., 7., s[-1] - s_) * np.ones_like(D_); h = h * rand - .5 * (1 - rand); P[..., 0] = H_[None, :, 0] + n[None, :, 0] * s_; P[..., 1] = H_[None, :, 1] + n[None, :, 1] * s_; P[..., 2] = h
    o = gitter('m02_bugwelle', P, mt, attrs={'schaum': k * rand, 'deckt': np.clip((h - .25) / .35, 0, 1) * np.ones_like(D_)}); o.visible_shadow = False; m.an(o, eltern=fahrt); return loc
def ss_(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

def boje(m):
    """Gefahrentonne: Schwimmkörper, Gitterturm, Laterne"""
    k = lack('m02_tonne', '#a8481f', .6, .55); d = lack('m02_tonne_dunkel', '#2a2624', .6, .65); g = lack('m02_grau', '#8d8f8c', .5, .5); N = Netz('m02_boje'); L = m.glut(leucht('m02_warnlicht', '#ff1606', 9.))
    N.dreh([(0, -1.6), (1.6, -1.5), (2.15, -.6), (2.2, .55), (2.05, .8), (1.1, .95), (0, 1.)], (0, 0, 0), d, 32); N.dreh([(2.23, .12), (2.27, .2), (2.27, .55), (2.23, .62)], (0, 0, 0), k, 32); N.ring(2.1, (0, 0, .82), k, .10, 32, 8, (0, 0, 1))
    A = [TAU * i / 4 + .4 for i in range(4)]
    for i, a in enumerate(A):
        p = lambda q, z, a=a: (math.cos(a) * q, math.sin(a) * q, z); b = A[(i + 1) % 4]; N.zyl(p(1.55, .9), p(.55, 6.2), .10, k, 8); e = lambda q, z: (math.cos(b) * q, math.sin(b) * q, z)
        for z0, z1 in ((.9, 2.6), (2.6, 4.4), (4.4, 6.2)): r0, r1 = 1.55 - (z0 - .9) * .189, 1.55 - (z1 - .9) * .189; N.zyl(p(r0, z0), e(r1, z1), .055, k, 6); N.zyl(p(r1, z1), e(r1, z1), .06, k, 6)
        N.add(np.array([p(1.2, 2.9), e(1.2, 2.9), e(.86, 4.7), p(.86, 4.7)]) * (1.02, 1.02, 1), [(0, 1, 2, 3)], k)
    N.zyl((0, 0, 6.15), (0, 0, 6.32), .95, d, 20); N.zyl((0, 0, 6.3), (0, 0, 6.75), .34, d, 14); N.dreh([(.0, 6.75), (.36, 6.76), (.40, 7.1), (.36, 7.5), (0, 7.6)], (0, 0, 0), L, 18); N.zyl((0, 0, 7.58), (0, 0, 7.75), .42, d, 14); [N.zyl((.46 * math.cos(a), .46 * math.sin(a), 6.3), (.46 * math.cos(a), .46 * math.sin(a), 7.8), .04, g, 5) for a in A]; N.box((1.1, .06, .8), (0, .75, 6.7), d, rot=(.5, 0, 0))
    return N.fertig(), L

def bau():
    m = Mini(2); so = (.150, .235)
    him = himmel_mat('m02_himmel', [(0, '#ff9440'), (.14, '#f2702c'), (.27, '#c4401f'), (.43, '#7a2424'), (.62, '#3c1826'), (.82, '#1a101f'), (1, '#0b0914')], so, 1., .60, '#e85a28', .05, H, ((.040, '#ffe2a0', 2.6), (.13, '#ffa040', 1.3), (.40, '#e04a18', .50)), (.36, .80), (.50, .74), scheibe=(.0225, '#fff0c8', 16.)); huelle(m, him, M('m02_grund', '#0a0f12', .9))
    fels = felsmat(); m.glut(fels); land(m, 'm02_kueste', 'm02', fels, 1.95, .020, Z0, glaett=.8)
    wm, W_ = meer_mat('m02_meer', '#02080b', '#06171d', .07, .85, 30., None); kante = m.glut(kantenmat('m02_kante', '#02080b', '#1b4650', Z0)); o, st = meer(m, 'm02_meer', wm, W_, Z0, wind=7.5, hoehe=1.25, meter=258., steil=1.0, seed=4, skirt=kante, ruhig=.55, richtung=math.radians(-60)); S_ = [st]
    fahrt = m.an(empty('m02_fahrt'), bewegt=True); fahrt.rotation_euler = (0, 0, KURS); fahrt.scale = (S,) * 3; schiff = m.an(empty('m02_schiff'), bewegt=True, eltern=fahrt); R, rad, zb = tanker(m, fahrt, schiff); foam = bugwelle(m, R, fahrt)
    bo, bl = boje(m); bo.scale = (S * 1.15,) * 3; m.an(bo, bewegt=True); BO = (-.185, .118)
    # Dunst zwischen den Bergketten und Lichtschein dahinter
    S_.append(schleier(m, 'm02_dunst1', (-.47, 1.02), (.47, 1.06), Z0 + .002, Z0 + .17, '#e8743a', .75, .50)); S_.append(schleier(m, 'm02_dunst2', (-.49, .80), (.02, .97), Z0 + .002, Z0 + .10, '#b85a38', .5, .32))
    fm = bpy.data.materials.new('m02_schein'); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = 1.; t = nt.nodes.new('ShaderNodeBsdfTransparent'); a = nt.nodes.new('ShaderNodeAddShader'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); s = xyz(nt, koord(nt)); r2 = math_(nt, 'ADD', math_(nt, 'POWER', math_(nt, 'DIVIDE', s[0], .17), 2.), math_(nt, 'POWER', math_(nt, 'DIVIDE', s[2], .15), 2.)); k = math_(nt, 'MULTIPLY', math_(nt, 'EXPONENT', math_(nt, 'MULTIPLY', r2, -2.2)), _rau(nt, koord(nt, (6, 6, 11)), 1., 4, .3, .7, .5, 1.)); nt.links.new(_misch(nt, k, (0, 0, 0, 1), '#ffb878'), e.inputs[0]); nt.links.new(e.outputs[0], a.inputs[0]); nt.links.new(t.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], ou.inputs[0]); m.glut(fm)
    q = bpy.data.meshes.new('m02_schein'); q.from_pydata([(-.21, 0, -.2), (.3, 0, -.2), (.3, 0, .4), (-.21, 0, .4)], [], [(0, 1, 2, 3)]); q.materials.append(fm); so_ = m.an(link(bpy.data.objects.new('m02_schein', q))); so_.location = (-.19, 1.188, .30); so_.visible_shadow = False; so_.visible_diffuse = False; so_.visible_glossy = False
    # Licht: flache Abendsonne von rechts hinten, kühles Himmelslicht von vorn oben, Decksflutlicht, Warnlicht
    m.lampe((.44, .86, .34), (-.16, .40, .12), .12, 13., '#ff9a4e').visible_glossy = False; m.lampe((.14, 1.10, .42), (.0, .3, .06), .10, 9., '#ffb066'); m.lampe((-.06, .30, 1.20), (-.02, .62, .10), .80, 10., '#6f8fdc', groesse_y=.50); m.lampe((-.40, .02, .13), (-.25, .40, .085), .16, 3.2, '#7f9fe8', groesse_y=.07).visible_glossy = False; fl = m.lampe((0, 0, 0), (0, 0, 0), .004, .05, '#ffdcae', art='SPOT', kegel=95., weich=.9); m.mov.append(fl); wl = m.lampe((BO[0], BO[1], Z0 + .040), (0, 0, 0), .002, .02, '#ff2414', art='POINT'); m.mov.append(wl)
    c, s_ = math.cos(KURS), math.sin(KURS); ankunft = Vector((-68., 0, zb - .8)) * S
    def welt(p): return Vector((fahrt.location.x + c * p[0] - s_ * p[1], fahrt.location.y + s_ * p[0] + c * p[1], fahrt.location.z + p[2]))
    B0 = [(3.9 + 11.3 * k + 3.1 * math.sin(k * 2.7), .55 + .45 * math.sin(k * 5.1 + 1) ** 2, -.10 * (k % 3)) for k in range(-3, 14)]
    def schein(t):
        r = 0.
        for t0, a, _ in B0:
            for d, w in ((0., 1.), (.42, .55)): u = t - t0 - d; r += 0. if u < 0 else a * w * (1 - math.exp(-u / .07)) * math.exp(-u / .38)
        return r
    def bewegung(t):
        for f in S_: f(t)
        weg = .011 * 9. * math.atan(t / 9.); fahrt.location = (ORT[0] + c * weg, ORT[1] + s_ * weg, Z0)
        schiff.location = (0, 0, .28 * math.sin(t * .62) + .12 * math.sin(t * 1.07 + 1.)); schiff.rotation_euler = (math.radians(.35) * math.sin(t * .47 + .6), math.radians(.32) * math.sin(t * .55 + 2.), 0)
        foam.default_value = (t * 3.4, 0, t * .35); [setattr(o_, 'rotation_euler', (0, 0, t * w)) for o_, w in zip(rad, (2.1, -2.8))]
        fl.location = welt(ankunft); fl.rotation_euler = (Vector((c, s_, -.62)).to_track_quat('-Z', 'Y')).to_euler()
        bo.location = (BO[0], BO[1], Z0 + .0012 + .0022 * math.sin(t * 1.15) + .0009 * math.sin(t * 2.3 + 1)); bo.rotation_euler = (.085 * math.sin(t * .95 + .4), .10 * math.sin(t * 1.21), .15 * math.sin(t * .21))
        p = (t % 1.6) / 1.6; b = s5(0, .10, p) * (1 - s5(.38, .60, p)); m.glut_setzen(bl, .12 + 9. * b); m.lampe_setzen(wl, .0002 + .05 * b); wl.location = bo.location + Euler(bo.rotation_euler).to_matrix() @ Vector((0, 0, 8.6 * S)); m.glut_setzen(fm, 2.4 * schein(t))
    m.bewegung = bewegung; bewegung(0.)
    m.kam['nah'] = lambda t: ((-.400 + .010 * t, -.265 + .024 * t, .212 + .001 * t), (.006 + .004 * t, .80, .196), 43.5); return m
