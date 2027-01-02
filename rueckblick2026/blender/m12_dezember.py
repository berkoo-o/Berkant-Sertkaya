# Dezember: Hafen von Havanna bei Nacht. Links die Festung auf dem Felsen mit dem Leuchtturm, rechts die Uferstraße mit verblassten Kolonialhäusern und Arkaden, hinten die Kuppel;
# Suchscheinwerfer tasten den Himmel ab, weit hinter der Silhouette ein gedämpftes, unregelmäßiges Wetterleuchten mit dunkler Rauchfahne. Kein Einschlag, niemand kommt zu Schaden.
from jd_teile import *
PRE = 'm12_'; WS = .018; KAI = .044; E = .0115   # Wasserspiegel, Höhe der Uferstraße, 1 m am Haus
UFER = [(.500, .215), (.405, .300), (.318, .405), (.240, .525), (.172, .655), (.112, .785), (.065, .900)]
_U = np.array([tuple(spline([(i, (*p, 0.)) for i, p in enumerate(UFER)], t))[:2] for t in np.linspace(0, len(UFER) - 1, 220)]); _UL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_U, axis=0), axis=1))])
_UT = np.gradient(_U, axis=0); _UT /= np.linalg.norm(_UT, axis=1)[:, None]; _UW = np.stack([-_UT[:, 1], _UT[:, 0]], 1)   # Richtung zum Wasser
def ufer(s, q=0.):
    """Ort an der Uferlinie nach Weg s, q nach Land; dazu Tangente und Richtung zum Wasser"""
    i = float(np.interp(s, _UL, np.arange(len(_UL)))); a = int(min(i, len(_UL) - 2)); f = i - a; g = lambda A: A[a] * (1 - f) + A[a + 1] * f; w = g(_UW); return g(_U) - w * q, g(_UT), w
WARM = [(1., .55, .18), (1., .64, .28), (1., .48, .13), (1., .74, .42), (.95, .88, .70)]; WP = [.30, .28, .18, .16, .08]; BERN = (1., .56, .18)
PASTELL = ['#c7ab74', '#8fb0a4', '#c08a74', '#a9b7bf', '#cdbd97', '#9db083', '#bf9694', '#7f9fb0', '#d2c9b4']; LADEN = ['#3f5f55', '#4a6478', '#6b4a35', '#54684a', '#7b8a88']

# ---------- Baustoffmuster ----------
def altputz(nt, c, uv, ob):
    """verblasster Anstrich: Regenfahnen, ausgewaschene Wolken, abgeplatzte Stellen mit grauem Unterputz und Stein"""
    k = _mal(nt, c, _rau(nt, ob, 26, 6, .3, .72, .66, 1.12)); k = _misch(nt, _rau(nt, ob, 16, 5, .46, .72, 0, .45), k, '#b9ae9a'); k = _mal(nt, k, _rau(nt, _map(nt, (190, 190, 14)), 1., 5, .40, .74, 1.05, .50)); f = _rau(nt, ob, 58, 7, .605, .635, 0, 1.); k = _misch(nt, f, k, _misch(nt, _rau(nt, ob, 210, 3, .4, .6), '#7d6a58', '#8f8a80')); return k, re_(nt, 'SUBTRACT', re_(nt, 'MULTIPLY', _rau(nt, ob, 600, 4, .3, .7), .4), f)
def quader(nt, c, uv, ob):
    q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = .5; [setattr(q.inputs[n], 'default_value', v) for n, v in (('Scale', 1.), ('Brick Width', .0125), ('Row Height', .0058), ('Mortar Size', .00042), ('Mortar Smooth', .35), ('Color1', (1, 1, 1, 1)), ('Color2', (.72, .70, .66, 1)), ('Mortar', (.40, .38, .35, 1)))]; nt.links.new(uv, q.inputs['Vector'])
    m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; nt.links.new(c, m.inputs[0]); nt.links.new(q.outputs['Color'], m.inputs[1]); k = _mal(nt, m.outputs[0], _rau(nt, ob, 30, 6, .3, .72, .55, 1.2)); k = _mal(nt, k, _rau(nt, _map(nt, (150, 150, 10)), 1., 5, .42, .74, 1.05, .45)); return k, re_(nt, 'SUBTRACT', re_(nt, 'MULTIPLY', _rau(nt, ob, 420, 5, .3, .7), .55), q.outputs['Fac'])
def lamellen(nt, c, uv, ob):
    z = xyz_(nt, ob)[2]; w = re_(nt, 'FRACT', re_(nt, 'MULTIPLY', z, 1 / .00125)); return _mal(nt, _mal(nt, c, _rau(nt, ob, 90, 4, .3, .7, .7, 1.15)), re_(nt, 'MULTIPLY_ADD', w, .55, .50)), w
def steinmuster(nt, c, uv, ob): return _mal(nt, c, _rau(nt, ob, 55, 6, .3, .72, .58, 1.15)), _rau(nt, ob, 500, 4, .3, .7)
def felsmuster(nt, c, uv, ob):
    s = _rau(nt, _map(nt, (9, 9, 95)), 1., 5, .3, .7, 0, 1., .8); k = _misch(nt, s, '#4b4336', '#80735c'); k = _mal(nt, k, _rau(nt, ob, 70, 6, .3, .7, .5, 1.25)); z = xyz_(nt, ob)[2]; return _mal(nt, k, _bereich(nt, z, .020, .042, .30, 1.)), re_(nt, 'ADD', s, re_(nt, 'MULTIPLY', _rau(nt, ob, 160, 6, .3, .7), .6))

# ---------- Kolonialhaus ----------
def palast(S, R, r, B_, b, d, n, farbe, sg):
    """Haus mit Arkade: x −b/2 … b/2, Front y = 0 nach −y, Tiefe d, n Obergeschosse. Gibt (Lampen, Höhe) örtlich zurück."""
    S.auf(); LA, g0, g1 = [], .047, .0385; k = max(2, round(b / .0255)); w = b / k; st = np.array(lin('#b9ad97')) * r.uniform(.8, 1.05); fa = lin(farbe); lad = r.choice(LADEN); at = .027; pf = .0062; rr = (w - pf) / 2; zs = .0265; An = np.linspace(math.pi, 0, 15)
    S.kasten((b, d + .008, .012), (0, d / 2 - .004, -.0052), B_['stein'], '#8b8578')
    # Arkade: Pfeiler, Bögen, dahinter beleuchteter Gang mit Türen
    for i in range(k + 1): x = -b / 2 + i * w; x = min(max(x, -b / 2 + pf / 2), b / 2 - pf / 2); S.kasten((pf, pf, zs), (x, pf / 2, zs / 2), B_['putz'], fa); S.kasten((pf + .0012, pf + .0012, .0030), (x, pf / 2, .0015), B_['stein'], st); S.kasten((pf + .0014, pf + .0014, .0012), (x, pf / 2, zs - .0004), B_['stein'], st, unten=True); S.kasten((.0034, .0010, g0 - zs), (x, -.0004, zs + (g0 - zs) / 2), B_['stein'], st)
    for i in range(k):
        xc = -b / 2 + (i + .5) * w; xa, xe = xc + rr * np.cos(An[:-1]), xc + rr * np.cos(An[1:]); za, ze = zs + rr * np.sin(An[:-1]), zs + rr * np.sin(An[1:]); o = np.zeros(14); t = o + g0; y1 = o + pf; f = lambda *q: np.stack([np.stack(p, 1) for p in q], 1)
        S.quads(f((xa, o, za), (xe, o, ze), (xe, o, t), (xa, o, t)), B_['putz'], fa); S.quads(f((xa, o, za), (xa, y1, za), (xe, y1, ze), (xe, o, ze)), B_['putz'], fa); q0, q1 = rr, rr + .0016; S.quads(f((xc + q0 * np.cos(An[:-1]), o - .0008, zs + q0 * np.sin(An[:-1])), (xc + q0 * np.cos(An[1:]), o - .0008, zs + q0 * np.sin(An[1:])), (xc + q1 * np.cos(An[1:]), o - .0008, zs + q1 * np.sin(An[1:])), (xc + q1 * np.cos(An[:-1]), o - .0008, zs + q1 * np.sin(An[:-1]))), B_['stein'], st); S.kasten((.0026, .0022, .0040), (xc, -.0006, zs + rr + .0012), B_['stein'], st)
        for e in (-1, 1): S.quads([[(xc + e * rr, 0, zs), (xc + e * w / 2, 0, zs), (xc + e * w / 2, 0, g0), (xc + e * rr, 0, g0)][::e]], B_['putz'], fa)
        if r.random() < .80: LA.append(((xc, at * .55, .0350), BERN, 3.0, .085)); R.append(('haenge', (xc, at * .55, .0365)))
        a, e = xc - .0052, xc + .0052; art = r.random(); S.wand(w, g0 - .002, [(w / 2 - .0052, w / 2 + .0052, .0004, .0285, *((B_['fenster'], np.array(WARM[r.choice(5, p=WP)]) * .55) if art < .3 else (B_['laden'], lin(lad))), .0012)], B_['putz'], fa * .9, (xc - w / 2, at, 0), 0., .009, m_laib=B_['stein'], c_laib=st); S.kasten((.0126, .0012, .0016), (xc, at - .0004, .0298), B_['stein'], st)
    S.quads([[(-b / 2 + b * i / 8, -.004, .0010), (-b / 2 + b * (i + 1) / 8, -.004, .0010), (-b / 2 + b * (i + 1) / 8, at, .0010), (-b / 2 + b * i / 8, at, .0010)] for i in range(8)], B_['stein'], '#8f897c'); S.quads([[(-b / 2 + b * i / 8, at, g0 - .0022), (-b / 2 + b * (i + 1) / 8, at, g0 - .0022), (-b / 2 + b * (i + 1) / 8, pf * .5, g0 - .0022), (-b / 2 + b * i / 8, pf * .5, g0 - .0022)] for i in range(8)], B_['putz'], fa * .95)
    for e in (-1, 1): S.wand(at - pf, g0, [], B_['putz'], fa, (e * (b / 2 - .0002), at if e > 0 else pf, 0), -math.pi / 2 * e, .010)
    S.kasten((b + .0022, .0034, .0020), (0, -.0004, g0), B_['stein'], st, unten=True)
    # Obergeschosse mit hohen Fenstertüren, Läden, Balkonen
    zz = g0 + .001; durch = r.random() < .45
    for e in range(n):
        L_, O = [], []
        for i in range(k):
            xc = (i + .5) * w; an = r.random() < .40; zu = not an and r.random() < .45; c = np.array(WARM[r.choice(5, p=WP)]) * min(1.5, .62 * math.exp(r.normal() * .5)) if an else np.array((.008, .013, .016)); O.append((xc - .0050, xc + .0050, .0032, .0290, B_['laden'] if zu else B_['fenster'], lin(lad) if zu else c, .0009 if zu else .0020)); L_.append((xc - b / 2, an, zu, c))
        S.wand(b, g1, O, B_['putz'], fa, (-b / 2, 0, zz), 0., .009, m_laib=B_['stein'], c_laib=st)
        for x, an, zu, c in L_:
            for q in (-1, 1): S.kasten((.0013, .0011, .0272), (x + q * .0057, -.0004, zz + .0163), B_['stein'], st)
            S.kasten((.0142, .0018, .0014), (x, -.0007, zz + .0304), B_['stein'], st, unten=True)
            if e == 0: S.kasten((.0154, .0030, .0010), (x, -.0013, zz + .0343), B_['stein'], st, unten=True); [S.kasten((.0011, .0022, .0032), (x + q * .0062, -.0010, zz + .0326), B_['stein'], st) for q in (-1, 1)]
            if not zu:
                S.kasten((.0006, .0005, .0258), (x, .0012, zz + .0161), B_['holz'], lin(lad) * .7); [S.kasten((.0100, .0005, .0005), (x, .0012, zz + z), B_['holz'], lin(lad) * .7) for z in (.0110, .0215)]
                if r.random() < .8: [S.kasten((.0048, .0006, .0256), (x + q * .0089, -.0014, zz + .0162), B_['laden'], lin(lad), q * r.uniform(-.22, .05)) for q in (-1, 1)]
            if an: LA.append(((x, -.010, zz + .016), c, .55, .055))
        if durch or e == 0:
            q = b - .003; S.kasten((q, .0100, .0014), (0, -.0050, zz + .0010), B_['stein'], st, unten=True); X_ = np.linspace(-q / 2 + .0005, q / 2 - .0005, k * 13)
            for x in X_: S.kasten((.00034, .00034, .0104), (x, -.0096, zz + .0069), B_['eisen'], '#1d2224')
            S.kasten((q, .0007, .0006), (0, -.0096, zz + .0123), B_['eisen'], '#1d2224'); S.kasten((q, .0004, .0004), (0, -.0096, zz + .0034), B_['eisen'], '#1d2224'); [S.kasten((.0014, .0066, .0030), (x, -.0034, zz - .0012), B_['stein'], st, unten=True) for x in np.linspace(-q / 2 + .004, q / 2 - .004, 2 * k)]
        else:
            for x, *_ in L_:
                if r.random() < .75: S.kasten((.0150, .0070, .0012), (x, -.0035, zz + .0010), B_['stein'], st, unten=True); [S.kasten((.00034, .00034, .0100), (u, -.0066, zz + .0066), B_['eisen'], '#1d2224') for u in np.linspace(x - .0072, x + .0072, 11)]; S.kasten((.0150, .0006, .0006), (x, -.0066, zz + .0118), B_['eisen'], '#1d2224')
        S.kasten((b + .0016, .0026, .0016), (0, -.0002, zz + g1 - .0010), B_['stein'], st, unten=True); zz += g1
    if r.random() < .6: [S.kasten((.0036, .0014, n * g1 - .003), (x, -.0003, g0 + n * g1 / 2), B_['stein'], st) for x in np.linspace(-b / 2 + .0020, b / 2 - .0020, k + 1 if k < 4 else 3)]
    for i, (v, h, zc) in enumerate(((.0036, .0020, .0008), (.0058, .0016, .0026), (.0082, .0018, .0043))): S.kasten((b + v * .9, v + .002, h), (0, -v / 2 + .001, zz + zc), B_['stein'], st, unten=True)
    [S.kasten((.0011, .0016, .0014), (x, -.0052, zz + .0014), B_['stein'], st) for x in np.linspace(-b / 2 + .002, b / 2 - .002, int(b / .0036))]
    zz += .0052; S.wand(d, zz, [], B_['putz'], fa * .82, (b / 2, 0, 0), math.pi / 2, .022); S.wand(d, zz, [], B_['putz'], fa * .82, (-b / 2, d, 0), -math.pi / 2, .022); S.wand(b, zz, [], B_['putz'], fa * .8, (b / 2, d, 0), math.pi, .04); S.quads([[(-b / 2, 0, zz), (b / 2, 0, zz), (b / 2, d, zz), (-b / 2, d, zz)]], B_['stein'], '#6e6a62')
    if r.random() < .62:
        S.kasten((b, .0024, .0016), (0, .0014, zz + .0008), B_['stein'], st); S.kasten((b, .0026, .0012), (0, .0014, zz + .0092), B_['stein'], st, unten=True); [S.kasten((.0040, .0032, .0116), (x, .0014, zz + .0058), B_['stein'], st) for x in np.linspace(-b / 2 + .002, b / 2 - .002, k + 1)]; [S.kasten((.0013, .0013, .0070), (x, .0014, zz + .0050), B_['stein'], st) for x in np.linspace(-b / 2 + .005, b / 2 - .005, int(b / .0032))]
    else: S.kasten((b, .0024, .0086), (0, .0014, zz + .0043), B_['putz'], fa); S.kasten((b + .001, .0034, .0012), (0, .0014, zz + .0092), B_['stein'], st, unten=True); S.kasten((w * 1.1, .0026, .0060), (0, .0014, zz + .0120), B_['putz'], fa); S.kasten((w * 1.2, .0034, .0010), (0, .0014, zz + .0154), B_['stein'], st, unten=True)
    if r.random() < .7: S.kasten((b * .34, d * .3, .020), (b * r.uniform(-.25, .25), d * .6, zz + .010), B_['putz'], fa * .75)
    for i in range(r.integers(1, 4)): R.append(('tank', (b * r.uniform(-.4, .4), d * r.uniform(.3, .85), zz)))
    if r.random() < .6: R.append(('antenne', (b * r.uniform(-.4, .4), d * r.uniform(.25, .5), zz)))
    return LA, zz

def bau():
    m = Mini(12); r = np.random.default_rng(20261228)
    # ---------- Himmel mit Wolken, Rauchfahne und Wetterleuchten (alles auf der Rückwand) ----------
    sky = verlauf_mat(PRE + 'himmel', [(0, '#1b4a4d'), (.26, '#1f5a5e'), (.42, '#16474e'), (.62, '#0a2a32'), (1, '#03090d')], .62); nt = sky.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L, N = nt.links, nt.nodes; alt = b.inputs['Emission Color'].links[0].from_socket; tc = N.new('ShaderNodeTexCoord'); ob = tc.outputs['Object']; q = xyz_(nt, ob); ZEIT = []
    L.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0.
    def fluss(sc, tempo, det, a, e, seed, verz=.6):
        """nach oben ziehendes, sich umbildendes Rauschen"""
        c = N.new('ShaderNodeCombineXYZ'); L.new(re_(nt, 'MULTIPLY', q[0], sc[0]), c.inputs[0]); L.new(re_(nt, 'MULTIPLY', q[1], sc[1]), c.inputs[1]); z = N.new('ShaderNodeMath'); z.operation = 'MULTIPLY_ADD'; z.inputs[1].default_value = sc[2]; L.new(q[2], z.inputs[0]); L.new(z.outputs[0], c.inputs[2]); n = N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = verz; L.new(c.outputs[0], n.inputs['Vector']); ZEIT.append((z.inputs[2], tempo[0], seed)); ZEIT.append((n.inputs['W'], tempo[1], seed * 3.)); return _bereich(nt, n.outputs[0], a, e)
    wo = fluss((2.2, 2.2, 6.5), (0., .02), 7, .42, .72, 1.3); c = _misch(nt, re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', wo, _bereich(nt, q[2], .42, .66)), .60), alt, '#2f6a70')
    h = re_(nt, 'SUBTRACT', q[2], .17); hp = re_(nt, 'MAXIMUM', h, .001); mitte = re_(nt, 'ADD', re_(nt, 'MULTIPLY_ADD', hp, .20, .165), re_(nt, 'MULTIPLY', re_(nt, 'SUBTRACT', fluss((.5, .5, 3.), (-.05, .02), 2, 0., 1., 4.1, 0.), .5), .10)); br_ = re_(nt, 'MULTIPLY_ADD', re_(nt, 'POWER', hp, .75), .175, .016); d_ = re_(nt, 'DIVIDE', re_(nt, 'SUBTRACT', q[0], mitte), br_); huell = re_(nt, 'SUBTRACT', 1., re_(nt, 'MULTIPLY', d_, d_))
    r1 = fluss((9., 9., 7.), (-.42, .10), 7, .25, .75, 2.2); r2 = fluss((24., 24., 19.), (-1.25, .22), 5, .25, .75, 5.5); dichte = _bereich(nt, re_(nt, 'ADD', re_(nt, 'ADD', re_(nt, 'MULTIPLY', huell, .62), re_(nt, 'MULTIPLY', r1, .52)), re_(nt, 'MULTIPLY', r2, .16)), .42, .80); dichte = re_(nt, 'MULTIPLY', dichte, re_(nt, 'MULTIPLY', _bereich(nt, h, -.02, .02), _bereich(nt, q[2], 1.22, .55, .35, .94)))
    c = _misch(nt, dichte, c, _misch(nt, r1, '#020607', '#0e2226')); L.new(c, b.inputs['Emission Color']); aus = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); summe = b.outputs[0]; GLUT = []
    for x0, z0, bx, bz, f in ((.13, .19, .26, .15, '#ff8a35'), (.30, .20, .13, .20, '#ff6a20'), (-.10, .20, .16, .10, '#ff9a4a')):
        u, v = re_(nt, 'DIVIDE', re_(nt, 'SUBTRACT', q[0], x0), bx), re_(nt, 'DIVIDE', re_(nt, 'SUBTRACT', q[2], z0), bz); g = re_(nt, 'EXPONENT', re_(nt, 'MULTIPLY', re_(nt, 'ADD', re_(nt, 'MULTIPLY', u, u), re_(nt, 'MULTIPLY', v, v)), -1.)); g = re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', g, re_(nt, 'MULTIPLY_ADD', wo, .55, .55)), re_(nt, 'SUBTRACT', 1., re_(nt, 'MULTIPLY', dichte, re_(nt, 'MULTIPLY_ADD', r1, -.35, .95)))); e = N.new('ShaderNodeEmission'); L.new(_mal(nt, _farb(nt, f), g), e.inputs[0]); e.inputs['Strength'].default_value = .3; a = N.new('ShaderNodeAddShader'); L.new(summe, a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); summe = a.outputs[0]; GLUT.append(e.inputs['Strength'])
    L.new(summe, aus.inputs[0]); huelle(m, sky, M(PRE + 'grund', '#03090b', .9)); [m.vals.append((k, 'default_value')) for k, _, _ in ZEIT]
    # ---------- Baustoffe ----------
    NA = Nacht(m, PRE, (.55, 1.15, .50, '#123c42', .42)); S = Feld(PRE + 'stadt'); S.zmin = .001; R = Netz(PRE + 'rund'); LA, HO = [], []
    B_ = {'putz': NA('putz', None, .88, 0, altputz, bump=(.6, .0006)), 'stein': NA('stein', None, .85, 0, steinmuster, bump=(.5, .0004)), 'laden': NA('laden', None, .7, 0, lamellen, bump=(.8, .0004)), 'holz': NA('holz', None, .7), 'eisen': NA('eisen', None, .5), 'quader': NA('quader', None, .9, 0, quader, bump=(.9, .0010)), 'fenster': NA.fenster('fenster', 3.4), 'eisen_r': NA('eisenr', '#20282a', .5), 'stein_r': NA('steinr', '#a89d86', .85, 0, steinmuster, bump=(.5, .0004)), 'turm_r': NA('turmr', '#c4b797', .85, 0, turmmuster, bump=(.7, .0008))}; birne = NA.fenster('birne', 3.4)
    # ---------- Wasser ----------
    _, welle_ = wasser(m, PRE + 'wasser', '#02151a', '#06303a', .045, .55, 26., WS, -.4995, .4995, 0., 1.05, .45, (1., 2.1, 1.))
    # ---------- Ufer: Kaimauer, Brüstung, Straße, Gehweg ----------
    def P3(q_, z): A = _U - _UW * q_; return np.concatenate([A, np.full((len(A), 1), z)], 1)
    def band(q0, z0, q1, z1, mt, c, um=False): A, E_ = P3(q0, z0)[::2], P3(q1, z1)[::2]; Q_ = np.stack([A[:-1], A[1:], E_[1:], E_[:-1]], 1); S.quads(Q_ if um else Q_[:, ::-1], mt, c)
    band(-.004, .002, 0, KAI - .002, B_['quader'], '#8d846f'); band(-.0012, KAI - .002, -.0012, KAI + .0105, B_['stein'], '#a59b86'); band(-.0012, KAI + .0105, .0052, KAI + .0105, B_['stein'], '#b5ab96'); band(.0052, KAI + .0105, .0052, KAI, B_['stein'], '#a59b86'); band(-.0012, KAI - .002, -.0040, KAI - .002, B_['stein'], '#a59b86', True); band(-.0040, KAI - .002, -.0040, KAI - .005, B_['stein'], '#a59b86', True)
    band(.0052, KAI, .0190, KAI, NA('gehweg', None, .55, 0, steinmuster, spec=.5), '#8b867b'); band(.0190, KAI, .0190, KAI - .0014, B_['stein'], '#a09a8c'); band(.0190, KAI - .0014, .0590, KAI - .0014, NA('asphalt', None, .30, 0, steinmuster, spec=.6), '#26292a'); band(.0386, KAI - .0010, .0394, KAI - .0010, B_['stein'], '#b7b09c'); band(.0590, KAI - .0014, .0590, KAI, B_['stein'], '#a09a8c'); band(.0590, KAI, .25, KAI, NA('gehweg', None), '#8b867b')
    # Kandelaber: zwei Kugeln auf Gusssäule
    hof = []
    for i, s_ in enumerate(np.arange(.045, _UL[-1] - .02, .092)):
        p, t, w = ufer(s_, .0125); g = lerp(1.12, .72, s_ / _UL[-1]); x, y = p; R.X = lage((x, y, KAI), (0, 0, math.atan2(t[1], t[0])), g); R.dreh([(0, 0), (.0034, 0), (.0034, .0020), (.0022, .0034), (.0013, .0060), (.0010, .0130), (.0014, .0140), (.0008, .0152), (.0007, .0400), (.0013, .0410), (.0013, .0424), (.0004, .0450), (0, .0490)], (0, 0, 0), B_['eisen_r'], 14)
        for q_ in (-1, 1): R.zug([(0, 0, .0395), (q_ * .0035, 0, .0385), (q_ * .0068, 0, .0400), (q_ * .0074, 0, .0424)], .00042, B_['eisen_r'], 6); R.dreh([(0, .0424), (.0016, .0428), (.0030, .0444), (.0034, .0462), (.0030, .0480), (.0016, .0495), (0, .0499)], (q_ * .0074, 0, 0), leuchtkugel(m), 16); R.dreh([(.0018, .0422), (.0021, .0430), (.0012, .0432)], (q_ * .0074, 0, 0), B_['eisen_r'], 12)
        R.X = Matrix(); LA.append(((x, y, KAI + .0465 * g), BERN, 3.2, .135 * g)); HO.append(((x, y - .010, KAI + .0462 * g), BERN, .032 * g, .50))
    # ---------- Häuserzeile ----------
    s_ = .012; i = 0; HA = []
    farben = [PASTELL[k] for k in (0, 1, 2, 4, 7, 5, 6, 8, 3, 0, 1)]
    while s_ < _UL[-1] - .02:
        g = lerp(1.10, .66, s_ / _UL[-1]); b_ = r.uniform(.074, .100); n = [3, 2, 3, 2, 3, 3, 2, 3, 2, 2, 3][i % 11]; d = .088; p, t, w = ufer(s_ + b_ * g / 2, .0675); rz = math.atan2(-t[1], -t[0]); X_ = []; L2, hoch = palast(S, X_, r, B_, b_, d, n, farben[i % 11], 1.); S.setz((p[0], p[1], KAI), rz, g); ma = lage((p[0], p[1], KAI), (0, 0, rz), g)
        for o, f, k, rw in L2: LA.append((tuple(ma @ Vector(o)), f, k, rw * g))
        for art, o in X_:
            o = ma @ Vector(o); R.X = lage(o, (0, 0, rz), g)
            if art == 'tank': q_ = r.uniform(.0042, .0058); R.dreh([(0, .003), (q_, .003), (q_, q_ * 1.7), (q_ * 1.04, q_ * 1.74), (q_ * .9, q_ * 1.95), (q_ * .4, q_ * 2.15), (0, q_ * 2.2)], (0, 0, 0), NA('tank%d' % r.integers(2), ['#29455a', '#6f7674'][r.integers(2)], .5), 20); [R.zyl((u * q_ * .7, v * q_ * .7, -.001), (u * q_ * .7, v * q_ * .7, .0032), .0004, B_['eisen_r'], 5) for u in (-1, 1) for v in (-1, 1)]
            elif art == 'antenne': R.zyl((0, 0, -.001), (0, 0, .030), .0003, B_['eisen_r'], 5); [R.zyl((-.0045 * q_, 0, z), (.0045 * q_, 0, z), .00018, B_['eisen_r'], 4) for z, q_ in ((.029, .7), (.027, 1.), (.025, 1.2))]
            else: R.zyl((0, 0, .001), (0, 0, .009), .0002, B_['eisen_r'], 4); R.dreh([(0, -.0022), (.0012, -.0016), (.0016, 0), (.0012, .0014), (.0004, .0020)], (0, 0, 0), leuchtkugel(m), 10)
            R.X = Matrix()
        HA.append((p, hoch * g, b_ * g)); s_ += b_ * g + .0016; i += 1
    # ---------- Felsen und Festung ----------
    nx, ny = 150, 120; X, Y = np.meshgrid(np.linspace(-.4995, .02, nx), np.linspace(.36, 1.0, ny)); kante = .075 * welle(np.stack([X, Y], -1), 21, 4, 7.); d0 = np.minimum((-.060 + kante * .5) - X, (Y - .435) + kante * .55); d0 = np.minimum(d0, .99 - Y + 9.); hm = .092 * sgl(-.012, .040, d0) ** .7 + .020 * sgl(.03, .10, d0); Z = hm * (1 + .22 * welle(np.stack([X, Y], -1), 22, 4, 26.)) - .006 + .010 * welle(np.stack([X, Y], -1), 23, 3, 60.) * sgl(-.01, .02, d0) * sgl(.12, .03, d0); V = np.stack([X, Y, np.maximum(Z, .001)], -1).reshape(-1, 3); ix = np.arange(nx * ny).reshape(ny, nx); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(PRE + 'fels'); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(NA('fels', '#6d624e', .8, 0, felsmuster, bump=(1., .0035))); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); fels = m.an(link(bpy.data.objects.new(PRE + 'fels', me)))
    def mauer(P, z0, z1, aus, c, zinnen=True, zu=True):
        """Festungsmauer mit Anzug entlang eines Vielecks (gegen den Uhrzeiger), Kordon, Brüstung mit Scharten"""
        P = [np.array(p, float) for p in P]; k = len(P); No = []
        for i in range(k if zu else k - 1): e = P[(i + 1) % k] - P[i]; e /= np.linalg.norm(e); No.append(np.array([e[1], -e[0]]))
        def eck(i): a, b_ = (No[i - 1] if (zu or i > 0) else No[0]), (No[i] if i < len(No) else No[-1]); h = a + b_; h /= np.linalg.norm(h); return h / max(.5, h @ a)
        Ec = [eck(i) for i in range(k)]
        for i in range(len(No)):
            a, b_, u, v = P[i], P[(i + 1) % k], Ec[i], Ec[(i + 1) % k]; l = np.linalg.norm(b_ - a); ns, nz = max(1, round(l / .013)), max(1, round((z1 - z0) / .012)); s0 = np.linspace(0, 1, ns + 1); t0_ = np.linspace(0, 1, nz + 1); f = lambda s, t: np.array([*(a * (1 - s) + b_ * s + (u * (1 - s) + v * s) * aus * (1 - t)), z0 + (z1 - z0) * t]); Q_ = [[f(s0[j], t0_[h]), f(s0[j + 1], t0_[h]), f(s0[j + 1], t0_[h + 1]), f(s0[j], t0_[h + 1])] for j in range(ns) for h in range(nz)]; U = [[(s0[j] * l, t0_[h] * (z1 - z0)), (s0[j + 1] * l, t0_[h] * (z1 - z0)), (s0[j + 1] * l, t0_[h + 1] * (z1 - z0)), (s0[j] * l, t0_[h + 1] * (z1 - z0))] for j in range(ns) for h in range(nz)]; S.quads(Q_, B_['quader'], c, U)
            R.zug([(*(a + u * .001), z1), (*(b_ + v * .001), z1)], .0021, B_['stein_r'], 8, kappe=False)
            if zinnen:
                e = (b_ - a) / l; rz = math.atan2(e[1], e[0]); nm = No[i]; x = .004
                while x < l - .004: w = min(.0175, l - .002 - x); p = a + e * (x + w / 2) - nm * .0040; S.kasten((w, .0085, .0125), (p[0], p[1], z1 + .0070), B_['quader'], c, rz); x += w + .0050
                p = (a + b_) / 2 - nm * .0040; S.kasten((l, .0085, .0040), (p[0], p[1], z1 + .0022), B_['quader'], c, rz)
        m_ = np.mean(P, 0); S.quads([[(*P[i], z1 + .0008), (*P[(i + 1) % k], z1 + .0008), (*m_, z1 + .0008), (*m_, z1 + .0008)] for i in range(k)], B_['stein'], '#857b68'); return Ec
    FE = [(-.4985, .545), (-.425, .545), (-.375, .490), (-.325, .555), (-.262, .555), (-.190, .478), (-.112, .560), (-.150, .630), (-.128, .700), (-.128, .86), (-.4985, .86)]; mauer(FE, .072, .182, .020, '#b7a27c'); mauer([(-.4985, .66), (-.40, .66), (-.345, .625), (-.30, .66), (-.262, .72), (-.262, .85), (-.4985, .85)], .180, .232, .008, '#ab9771')
    for x, y, z in ((-.375, .496, .182), (-.190, .486, .182), (-.120, .562, .182), (-.345, .631, .232)):
        R.X = lage((x, y, z)); R.dreh([(0, -.016), (.0030, -.013), (.0088, -.002), (.0094, .0), (.0082, .0012), (.0080, .0190), (.0096, .0200), (.0096, .0214), (.0084, .0222), (.0076, .0262), (.0052, .0300), (.0018, .0322), (.0012, .0340), (.0014, .0354), (0, .0366)], (0, 0, 0), B_['stein_r'], 26)
        for a in (-1.2, -2.0, -.4): S.auf(); S.quads([[(-.0009, -.00815, .0085), (.0009, -.00815, .0085), (.0009, -.00815, .0160), (-.0009, -.00815, .0160)]], B_['fenster'], np.array(BERN) * .7); S.setz((x, y, z), a + math.pi / 2)
        R.X = Matrix()
    for x, y in ((-.440, .520), (-.375, .455), (-.292, .528), (-.226, .492), (-.150, .492), (-.088, .575), (-.105, .66)): z = float(np.interp(0, [0], [.080])); LA.append(((x, y, .088), (1., .60, .24), 5.2, .125)); HO.append(((x, y - .004, .086), (1., .58, .2), .018, .5)); S.kasten((.0034, .0030, .0026), (x, y, .0835), birne, np.array(BERN) * 2.2)
    for x, y in ((-.36, .600), (-.235, .610), (-.165, .600), (-.44, .605)): LA.append(((x, y, .206), BERN, 2.2, .075)); R.zyl((x, y, .182), (x, y, .205), .0005, B_['eisen_r'], 6); R.dreh([(0, 0), (.0016, .0006), (.0020, .0024), (.0010, .0040), (0, .0044)], (x, y, .204), leuchtkugel(m), 12); HO.append(((x, y - .004, .206), BERN, .016, .5))
    # ---------- Leuchtturm ----------
    TX, TY, TZ = -.205, .590, .183; hT = .405; pr = [(.0400, 0), (.0400, .010), (.0372, .013), (.0360, .030), (.0372, .032), (.0372, .035), (.0330, .038)] + [(lerp(.0318, .0232, (k / 30) ** .85), lerp(.040, hT, k / 30)) for k in range(31)] + [(.0252, hT + .003), (.0290, hT + .010), (.0345, hT + .014), (.0350, hT + .015), (.0350, hT + .019), (.0170, hT + .0192)]
    R.X = lage((TX, TY, TZ)); R.dreh(pr, (0, 0, 0), B_['turm_r'], 72); z = hT + .019; R.dreh([(.0168, z), (.0168, z + .010), (.0182, z + .011), (.0182, z + .013), (.0150, z + .013)], (0, 0, 0), B_['turm_r'], 48)
    for a in np.arange(28) / 28 * TAU: x, y = .0332 * math.cos(a), .0332 * math.sin(a); R.zyl((x, y, z), (x, y, z + .0115), .00035, B_['eisen_r'], 5, kappe=False)
    for h in (.0115, .0062): R.ring(.0332, (0, 0, z + h), B_['eisen_r'], .00042, 56, 6, (0, 0, 1))
    for a in np.arange(12) / 12 * TAU: x, y = .0148 * math.cos(a), .0148 * math.sin(a); R.zyl((x, y, z + .013), (x, y, z + .037), .00055, B_['eisen_r'], 6, kappe=False)
    R.ring(.0148, (0, 0, z + .025), B_['eisen_r'], .0005, 48, 6, (0, 0, 1)); R.dreh([(.0172, z + .0365), (.0178, z + .0375), (.0172, z + .0390), (.0150, z + .0450), (.0105, z + .0505), (.0052, z + .0540), (.0020, z + .0555), (.0018, z + .0590), (.0030, z + .0605), (.0030, z + .0625), (.0010, z + .0645), (.0004, z + .0760), (0, z + .0765)], (0, 0, 0), B_['eisen_r'], 48); R.X = Matrix()
    lampe_t = m.glut(leucht(PRE + 'leuchtfeuer', '#ffb24d', 14.)); K = Netz(PRE + 'laterne'); K.dreh([(0, 0), (.0100, .0005), (.0126, .006), (.0132, .0115), (.0126, .017), (.0100, .0225), (0, .023)], (0, 0, 0), lampe_t, 40); la = m.an(K.fertig((TX, TY, TZ + z + .0132))); la.visible_shadow = False; la.visible_diffuse = False
    for h, a in ((.075, -1.9), (.150, -1.2), (.225, -1.9), (.300, -1.2), (.365, -1.7)): rr = lerp(.0318, .0232, ((h - .04) / (hT - .04)) ** .85); S.auf(); S.kasten((.0052, .0012, .0100), (0, -rr - .0002, h), B_['stein'], '#8d826a'); S.quads([[(-.0016, -rr - .0011, h - .0036), (.0016, -rr - .0011, h - .0036), (.0016, -rr - .0011, h + .0036), (-.0016, -rr - .0011, h + .0036)]], B_['fenster'], np.array(BERN) * .9); S.setz((TX, TY, TZ), a + math.pi / 2)
    for a in (-2.6, -1.57, -.5): LA.append(((TX + .062 * math.cos(a), TY + .062 * math.sin(a), TZ + .012), (1., .62, .27), 9., .26))
    for a in np.arange(6) / 6 * TAU: LA.append(((TX + .038 * math.cos(a), TY + .038 * math.sin(a), TZ + hT + .044), (1., .66, .28), 1.8, .06))
    # ---------- Kuppel und ferne Stadt ----------
    KX, KY = -.012, .985; g = 1.0; kb = NA('kuppel', '#b8ad96', .8, 0, steinmuster, bump=(.4, .0005)); R.X = lage((KX, KY, KAI - .01), (0, 0, .16)); [R.box(s1, p1, B_['stein_r'], .001) for s1, p1 in (((.23, .070, .070), (0, 0, .035)), ((.236, .076, .004), (0, 0, .071)), ((.090, .092, .082), (0, -.006, .041)), ((.096, .098, .004), (0, -.006, .084)))]
    for x in np.linspace(-.036, .036, 8): R.zyl((x, -.057, .012), (x, -.057, .074), .0030, B_['stein_r'], 14, .0026)
    R.box((.094, .012, .010), (0, -.055, .079), B_['stein_r'], .001); R.box((.110, .030, .012), (0, -.056, .006), B_['stein_r'], .001); R.dreh([(.052, .080), (.052, .094), (.049, .096), (.049, .104)], (0, 0, 0), kb, 56)
    for a in np.arange(28) / 28 * TAU: R.zyl((.0455 * math.cos(a), .0455 * math.sin(a), .104), (.0455 * math.cos(a), .0455 * math.sin(a), .142), .0021, B_['stein_r'], 8, .0018)
    R.dreh([(.039, .104), (.039, .142)], (0, 0, 0), kb, 48); R.dreh([(.049, .142), (.050, .144), (.050, .148), (.0465, .150), (.0460, .160)] + [(.0455 * math.cos(q_), .160 + .062 * math.sin(q_)) for q_ in np.linspace(.05, 1.36, 14)] + [(.0110, .221), (.0110, .224), (.0088, .226), (.0088, .246), (.0106, .248), (.0082, .254), (.0036, .262), (.0010, .268), (.0006, .288), (0, .289)], (0, 0, 0), kb, 64)
    for a in np.arange(16) / 16 * TAU: R.zug([(.0466 * math.cos(q_) * math.cos(a), .0466 * math.cos(q_) * math.sin(a), .160 + .0632 * math.sin(q_)) for q_ in np.linspace(.05, 1.32, 9)], .0010, kb, 5, kappe=False)
    R.X = Matrix()
    for a in np.arange(8) / 8 * TAU: LA.append(((KX + .062 * math.cos(a), KY + .062 * math.sin(a), KAI + .085), (1., .60, .24), 4.6, .13))
    for x in (-.09, -.05, 0, .05, .09): LA.append(((KX + x, KY - .085, KAI + .006), (1., .58, .22), 4., .10))
    FA = ['#8d8574', '#7a8a86', '#94806c', '#6f7c80', '#a09478', '#857a70']
    for i in range(64):
        x = r.uniform(-.155, .49); y = r.uniform(.845, 1.075); p_u, _, _ = ufer(_UL[-1], 0)
        if (abs(x - KX) < .150 and y > .90) or (x > .02 and min(np.hypot(_U[:, 0] - x, _U[:, 1] - y)) < .165 and y < 1.0) or (x < .13 and y < .885): continue
        ferne(S, B_, r, x, y, r.uniform(.034, .062), .036, r.uniform(.045, .115) + .035 * (y > .98), r.choice(FA), r.uniform(-.25, .25) + .15, LA, WARM, WP)
    for i in range(26): x = r.uniform(-.145, .10); ferne(S, B_, r, x, .872 + .012 * r.random(), r.uniform(.026, .040), .024, r.uniform(.032, .062), r.choice(FA), r.uniform(-.06, .06), LA, WARM, WP) if i < 7 else None
    S.quads([[(-.17 + .035 * i, .846, .002), (-.135 + .035 * i, .846, .002), (-.135 + .035 * i, .846, KAI - .004), (-.17 + .035 * i, .846, KAI - .004)] for i in range(8)], B_['quader'], '#7f7763'); S.quads([[(-.17 + .035 * i, .846, KAI - .004), (-.135 + .035 * i, .846, KAI - .004), (-.135 + .035 * i, 1.08, KAI - .004), (-.17 + .035 * i, 1.08, KAI - .004)] for i in range(19)], B_['stein'], '#6e6a60')
    for x in np.arange(-.14, .07, .034): LA.append(((x, .842, KAI + .018), BERN, 3., .07)); R.zyl((x, .848, KAI - .004), (x, .848, KAI + .018), .0005, B_['eisen_r'], 5); R.dreh([(0, 0), (.0013, .0006), (.0016, .0018), (.0008, .0030), (0, .0033)], (x, .848, KAI + .018), leuchtkugel(m), 10); HO.append(((x, .843, KAI + .0195), BERN, .013, .55))
    # Palmen an der Straße und auf der Festung
    for x, y, z, h, sd in [(*ufer(.155, .0145)[0], KAI, .098, 1), (*ufer(.335, .0145)[0], KAI, .080, 2), (*ufer(.515, .0145)[0], KAI, .064, 3), (-.055, .866, KAI - .004, .070, 4), (.060, .874, KAI - .004, .062, 5), (-.300, .640, .182, .070, 6)]: palme(S, R, NA, B_, np.random.default_rng(sd), x, y, z, h)
    st = m.an(link(bpy.data.objects.new(PRE + 'stadt', S.netz()))); st['quads'] = 1; ru = m.an(link(bpy.data.objects.new(PRE + 'rund', ordnen(R.netz()))))
    print('  m12 Strahlen', backen([st, ru, fels], LA), 'Lampen', len(LA), 'Häuser', len(HA)); hoefe(m, PRE + 'hof', HO, 1.)
    # ---------- Boote ----------
    BO = []
    for i, (x, y, rz, g, f) in enumerate([(.115, .455, .95, .0098, '#7e9aa0'), (.030, .600, 1.25, .0082, '#a5563c'), (-.085, .245, -.62, .0112, '#c9c2ae'), (.345, .215, .75, .0110, '#4f6f8c')]): o, hl = boot(m, i, f); m.an(o, bewegt=True); o.scale = (g,) * 3; BO.append((o, x, y, rz, i * 1.7)); hf = m.an(hoefe(m, PRE + f'boothof{i}', [((0, 0, 0), BERN, .020, 1.)], .6, True), bewegt=True); BO[-1] += (hf, g)
    # ---------- Autos auf der Uferstraße ----------
    AU = [(m.an(link(bpy.data.objects.new(PRE + 'auto', auto(m, PRE, f, i))), bewegt=True), i % 2, a, v) for i, (f, a, v) in enumerate((('#7fa3a0', .10, .026), ('#a5473a', .46, .022), ('#c9b98a', .74, .024), ('#3d566e', .28, .020)))]
    # ---------- Suchscheinwerfer ----------
    ST = []
    for i, (x, y, l, w0, dw, T_, ph) in enumerate([(-.335, 1.02, 1.30, .30, .22, 13., .4), (-.075, 1.06, 1.30, -.16, .20, 17., 2.1), (.150, 1.09, 1.25, .26, .24, 15., 4.0), (.330, 1.04, 1.25, -.34, .18, 19., 1.2), (.020, 1.10, 1.25, -.52, .16, 21., 5.2)]):
        o = m.an(strahl(m, PRE + f'strahl{i}', l, .0045, .060, '#cdeeea', [1.15, 1.35, 1.25, 1.05, .85][i], 1.9, .80, .42, spiegel=True, staub=.30), bewegt=True); ST.append((o, x, y, w0, dw, T_, ph))
    feuer = [m.an(strahl(m, PRE + f'feuer{i}', .62, .0060, .052, '#ffc777', .8, 2., .9, .35, spiegel=True, staub=.25), bewegt=True) for i in range(2)]; turmhof = m.an(hoefe(m, PRE + 'turmhof', [((TX, TY - .020, TZ + z + .0245), (1., .64, .24), .115, 1.)], .9, True))
    # ---------- Licht ----------
    m.lampe((-.40, .08, 1.18), (-.10, .58, .25), .26, 30., '#86c9cf'); m.lampe((.36, .05, 1.15), (.12, .62, .15), .40, 11., '#6fb0ba'); m.lampe((-.46, .92, 1.05), (-.05, .60, .30), .18, 16., '#a6e4e4'); blitz = m.lampe((.17, 1.13, .30), (0, .5, .3), .05, 3., '#ff8a3a', art='POINT'); blitz.visible_glossy = False; tl = m.lampe((TX, TY, TZ + z + .0245), (0, 0, 0), .012, 1.1, '#ffb65a', art='POINT')
    GI = [next(g for g in m._glut if g[0] == k) for k in GLUT]
    # ---------- Bewegung ----------
    def bewegung(t):
        welle_(t)
        for k, v, s0 in ZEIT: k.default_value = t * v + s0 * 7.
        a = .30 + .35 * rausch1(t * .8, 1) + 1.9 * max(0., (rausch1(t * 1.9, 2) - .60) / .40) ** 1.6 * (.60 + .40 * rausch1(t * 7., 3)); b2 = .20 + .30 * rausch1(t * .7, 4) + 2.3 * max(0., (rausch1(t * 1.6 + 5.3, 5) - .64) / .36) ** 1.6 * (.6 + .4 * rausch1(t * 6., 6)); c2 = .16 + .25 * rausch1(t * .6, 7) + 1.3 * max(0., (rausch1(t * 1.3 + 2.1, 8) - .68) / .32) ** 1.6
        for g, w in zip(GI, (.62 * a, .62 * b2, .42 * c2)): g[1] = w; g[0].default_value = w * m.hell
        m.lampe_setzen(blitz, 1.2 + 3.4 * a + 2.2 * b2)
        for o, x, y, w0, dw, T_, ph in ST: w = w0 + dw * math.sin(t * TAU / T_ + ph) + .03 * math.sin(t * .9 + ph * 2); n = .05 * math.sin(t * TAU / (T_ * 1.3) + ph); zielen(o, (x, y, .10), (math.sin(w), -.06 + n, math.cos(w)))
        w = t * .55 + .9; hell = []
        for i, o in enumerate(feuer): v = w + math.pi * i; d = Vector((math.cos(v), math.sin(v), .035)); zielen(o, (TX + d.x * .014, TY + d.y * .014, TZ + z + .0245), d, (TX - 0, TY + .8, .15)); hell.append(.12 + .88 * abs(d.x) ** 1.2); m.glut_setzen(o.data.materials[0], .85 * abs(d.x) ** 1.5 * (.55 + .45 * (d.y < 0) if False else 1.))
        bl = max(0., -math.sin(w)) ** 10 + max(0., math.sin(w)) ** 10; m.glut_setzen(lampe_t, 9. + 16. * bl); m.glut_setzen(turmhof.data.materials[0], .70 + 1.1 * bl)
        for o, x, y, rz, ph, hf, g in BO: o.location = (x + .0012 * math.sin(t * .31 + ph), y, WS + .0011 * math.sin(t * 1.05 + ph)); o.rotation_euler = (.030 * math.sin(t * 1.05 + ph + .8), .050 * math.sin(t * .83 + ph), rz + .03 * math.sin(t * .23 + ph)); hf.location = o.location + Matrix.Rotation(o.rotation_euler.z, 3, 'Z') @ Vector((0, .95 * g, 3.02 * g)) + Vector((0, -.004, 0))
        for o, spur, s0, v in AU:
            u = ((s0 + t * v * (1 if spur else -1) / _UL[-1]) % 1.) * _UL[-1]; p, d, w_ = ufer(u, .0290 if spur else .0490); o.location = (p[0], p[1], KAI - .0012); o.rotation_euler = (0, 0, math.atan2(d[1], d[0]) + (math.pi / 2 if spur else -math.pi / 2)); g = float(sgl(0, .05, u) * sgl(_UL[-1], _UL[-1] - .06, u)); o.scale = (.0098 * lerp(1.10, .66, u / _UL[-1]) * max(g, .001),) * 3
    m.bewegung = bewegung; kl = lambda t: max(-3., min(9., t))
    m.kam['nah'] = lambda t: ((.020 - .007 * kl(t), -.74 + .018 * kl(t), .400), (-.005, .62, .445), 43.5); m.kam['innen'] = lambda t: ((0, -.05, .40), (0., .9, .42), 43.5); m.pose(0.); return m

def _farb(nt, h): r = nt.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value = srgb(h); return r.outputs[0]
def turmmuster(nt, c, uv, ob):
    """Leuchtturm: Quaderlagen, Regenfahnen, Salzflecken"""
    q = xyz_(nt, ob); z = re_(nt, 'FRACT', re_(nt, 'MULTIPLY', q[2], 1 / .0078)); f = _bereich(nt, re_(nt, 'ABSOLUTE', re_(nt, 'SUBTRACT', z, .5)), .44, .49); w = re_(nt, 'ARCTAN2', re_(nt, 'SUBTRACT', q[1], .590), re_(nt, 'SUBTRACT', q[0], -.205)); lg = re_(nt, 'FLOOR', re_(nt, 'MULTIPLY', q[2], 1 / .0078)); s = re_(nt, 'FRACT', re_(nt, 'ADD', re_(nt, 'MULTIPLY', w, 16 / TAU), re_(nt, 'MULTIPLY', lg, .5))); f = re_(nt, 'MAXIMUM', f, _bereich(nt, re_(nt, 'ABSOLUTE', re_(nt, 'SUBTRACT', s, .5)), .465, .49)); k = _mal(nt, c, _rau(nt, ob, 28, 6, .3, .72, .72, 1.12)); k = _mal(nt, k, _rau(nt, _map(nt, (130, 130, 8)), 1., 5, .42, .72, 1.04, .55)); return _mal(nt, k, re_(nt, 'SUBTRACT', 1., re_(nt, 'MULTIPLY', f, .35))), re_(nt, 'SUBTRACT', re_(nt, 'MULTIPLY', _rau(nt, ob, 400, 4, .3, .7), .4), f)
def leuchtkugel(m): return m.glut(leucht(PRE + 'kugel', '#ffb863', 5.))
def ferne(S, B_, r, x, y, b, d, h, c, rz, LA, WARM, WP):
    """Haus der zweiten Reihe: Baukörper, Gesims, Fensterraster, Dachaufbau"""
    S.auf(); c = lin(c); S.wand(b, h, [], B_['putz'], c, (-b / 2, -d / 2, 0), 0, .012); S.wand(d, h, [], B_['putz'], c * .85, (b / 2, -d / 2, 0), math.pi / 2, .02); S.wand(d, h, [], B_['putz'], c * .85, (-b / 2, d / 2, 0), -math.pi / 2, .02); S.quads([[(-b / 2, -d / 2, h), (b / 2, -d / 2, h), (b / 2, d / 2, h), (-b / 2, d / 2, h)]], B_['stein'], '#5f5c55'); S.kasten((b + .002, .0030, .0022), (0, -d / 2, h), B_['stein'], c * 1.1, unten=True); S.kasten((b, .0016, .0042), (0, -d / 2 + .0006, h + .0026), B_['putz'], c)
    g = .0125; n = max(1, int(h / g)); k = max(2, round(b / .0095)); i, j = np.meshgrid(np.arange(k), np.arange(n)); i, j = i.ravel(), j.ravel(); X = -b / 2 + b * (i + .5) / k; Z = j * g + .0032; an = r.random(len(X)) < .38; C = np.where(an[:, None], np.array(WARM)[r.choice(5, len(X), p=WP)] * r.uniform(.3, 1.1, (len(X), 1)), np.array((.006, .011, .013))); Y = np.full(len(X), -d / 2 - .0006); bw = .0040; P = np.stack([np.stack([X - bw / 2, Y, Z], 1), np.stack([X + bw / 2, Y, Z], 1), np.stack([X + bw / 2, Y, Z + .0070], 1), np.stack([X - bw / 2, Y, Z + .0070], 1)], 1); g_ = S.g; g_[0].append(P); g_[1].append(np.broadcast_to(np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], float), (len(X), 4, 2))); g_[2].append(np.full(len(X), S.stoff(B_['fenster']))); g_[3].append(C)
    [S.kasten((b, .0014, .0009), (0, -d / 2 - .0004, z), B_['stein'], c * 1.1, unten=True) for z in np.arange(1, n + 1) * g - .0008 if z < h - .002]; S.kasten((b * .3, d * .4, .012), (b * r.uniform(-.25, .25), 0, h + .006), B_['putz'], c * .8); S.setz((x, y, KAI - .006), rz)
def palme(S, R, NA, B_, r, x, y, z, h):
    """Königspalme: leicht gebogener glatter Stamm, Wedel mit einzelnen Fiedern"""
    nx, ny = r.uniform(-.008, .008), r.uniform(-.004, .004); P = [(x + nx * u * u, y + ny * u * u, z - .002 + h * u) for u in np.linspace(0, 1, 9)]; q = h / .09; R.zug(P, [.0024 * q, .0021 * q, .0020 * q, .0021 * q, .0021 * q, .0019 * q, .0017 * q, .0015 * q, .0014 * q], NA('stamm', '#8a8272', .8), 10); R.zyl(P[-1], (P[-1][0], P[-1][1], P[-1][2] + .010 * q), .0014 * q, NA('krone', '#4d6b3a', .6), 10, .0009 * q); o = np.array(P[-1]) + (0, 0, .009 * q); m_ = NA('wedel', None, .55, spec=.5); Q_ = []
    for i in range(17):
        a = TAU * i * .382 + r.uniform(-.1, .1); st = r.uniform(.15, 1.15); L_ = .036 * q * r.uniform(.85, 1.1); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-math.sin(a), math.cos(a), 0]); M_ = []
        for u in np.linspace(0, 1, 15): M_.append(o + d * L_ * (u * math.cos(st) * .9 + .25 * u) + np.array([0, 0, 1]) * L_ * (u * math.sin(st) - 1.05 * u * u * (.6 + .4 * math.cos(st))))
        M_ = np.array(M_)
        for k in range(14):
            u = (k + .5) / 14; l = .0125 * q * math.sin(math.pi * min(1, u * .93 + .10)) ** .7; b = .00085 * q
            for e in (-1, 1): p = M_[k]; t = M_[k + 1] - M_[k]; t /= np.linalg.norm(t); w = s * e * .88 + t * .42 - np.array([0, 0, .38 + .25 * r.random()]); w /= np.linalg.norm(w); Q_.append([p - t * b, p + t * b, p + w * l + t * b * .15, p + w * l - t * b * .15])
            Q_.append([M_[k] - s * .0004 * q, M_[k] + s * .0004 * q, M_[k + 1] + s * .0003 * q, M_[k + 1] - s * .0003 * q])
    Q_ = np.array(Q_); [S.quads(Q_[i:i + 90], m_, lin('#3f6238') * r.uniform(.6, 1.35)) for i in range(0, len(Q_), 90)]
def boot(m, i, farbe):
    """kleines Fischerboot (Maße in m, Bug −y, Wasserlinie z = 0) mit Kajüte, Mast, Netzen und Laterne"""
    N = Netz(PRE + f'boot{i}'); fa = M(PRE + 'boot' + farbe, farbe, .5, noise=.12, nscale=2.5); ho = M(PRE + 'bootholz', '#6f573e', .7, bump=.2, bscale=6); dk = M(PRE + 'bootdunkel', '#15181a', .7); ws = M(PRE + 'bootweiss', '#b9b6a8', .6); li = m.glut(leucht(PRE + 'bootlicht', '#ffc070', 9.)); gl = m.glut(leucht(PRE + 'bootfenster', '#ffb060', 1.4))
    def sp(y, e=1.): u = (y + 3.4) / 6.6; w = 1.12 * (math.sin(min(1., u * 1.55 + .02) * math.pi / 2) ** .8) * (1 - .12 * max(0, u - .6) / .4); o = .62 + .62 * (1 - u) ** 2.6 + .10 * u; return w * e, o
    Y = -3.4 + 6.6 * np.linspace(0, 1, 24) ** 1.25; A = []
    for y in Y: w, o = sp(y); A.append([(w * math.sin(a) ** .8 * (1 if a <= math.pi else 1), y, -.38 + (o + .38) * (1 - math.cos(a * .5) ** 1.5) if False else -.38 + (o + .38) * (a / (math.pi / 2)) ** 1.7) for a in np.linspace(0, math.pi / 2, 9)])
    V = [(s * p[0], p[1], p[2]) for ring in A for s, seq in ((-1, ring[::-1]), (1, ring[1:])) for p in seq]; n = 17; N.add(V, [(k * n + j, k * n + j + 1, (k + 1) * n + j + 1, (k + 1) * n + j) for k in range(23) for j in range(n - 1)], fa, True); N.add([V[23 * n + j] for j in range(n)], [tuple(range(n))], fa)
    D_ = [(s * sp(y, .97)[0], y, sp(y)[1] - .16) for y in Y for s in (-1, 1)]; N.add(D_, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(23)], ho)
    for s in (-1, 1): N.zug([(s * sp(y)[0], y, sp(y)[1] + .02) for y in Y], .055, ho, 8); N.zug([(s * (sp(y)[0] * .985 + .02), y, sp(y)[1] - .22) for y in Y[1:]], .03, ws, 6)
    N.box((1.25, 1.75, 1.45), (0, .95, 1.22), ws, .06); N.box((1.55, 2.15, .10), (0, .90, 1.99), fa, .04); [N.box((.38, .03, .42), (x, .065, 1.50), gl, .01) for x in (-.33, .33)]; [N.box((.03, .5, .42), (s * .63, y, 1.50), gl, .01) for s in (-1, 1) for y in (.62, 1.3)]
    N.zyl((0, .95, 1.9), (0, .95, 4.2), .05, ho, 10, .03); N.zyl((0, .95, 3.3), (0, 2.9, 2.6), .03, ho, 8); [N.zyl((0, .95, 4.1), p, .010, dk, 4) for p in ((0, -3.3, 1.25), (-1., 1.8, .8), (1., 1.8, .8))]; N.dreh([(0, -.13), (.09, -.10), (.13, 0), (.09, .10), (0, .13)], (0, .80, 3.02), li, 14); N.box((.7, .8, .22), (.1, 2.45, .70), dk, .08); N.box((.5, .5, .3), (-.2, -1.2, .82), ho, .03); N.zyl((.35, -1.9, .72), (.35, -1.9, .86), .26, dk, 18); [N.ring(.17, (s * 1.10, y, .42), dk, .06, 18, 8, (1, 0, 0)) for s in (-1, 1) for y in (-.6, 1.0)]
    return N.fertig(), None
