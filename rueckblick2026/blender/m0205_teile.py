# Gemeinsame Teile der zwei Schiffs-Miniaturen Februar (Tanker) und Mai (Expeditionsschiff): Meer, Himmel, Gelände, Rumpf, Relings, Fenster.
# Schiffe werden in echten Metern gebaut (Bug nach +x, Backbord +y, Wasserlinie z = 0) und als Ganzes verkleinert; Reliefabstände in den Materialien sind deshalb schon in Fachmaß angegeben.
from rb import *
def math_(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def koord(nt, sc=(1, 1, 1), loc=(0, 0, 0)): return _map(nt, sc, loc)
def xyz(nt, v): s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v, s.inputs[0]); return s.outputs
def vek(nt, x, y, z=0.):
    c = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)): c.inputs[i].default_value = v
        else: nt.links.new(v, c.inputs[i])
    return c.outputs[0]
def attr(nt, name): a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = name; return a.outputs['Fac']
def rampe(nt, v, stufen):
    c = nt.nodes.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'EASE'; e = c.color_ramp.elements
    while len(e) < len(stufen): e.new(.5)
    for i, (p, f) in enumerate(stufen): e[i].position = p; e[i].color = srgb(f)
    nt.links.new(v, c.inputs[0]); return c.outputs[0]
def dunkler(c, f): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * f))) for v in hexrgb(c))
from netzbau import _map, _rau, _bump, _mal, _misch, _bereich

def gitter(name, P, mats, mi=None, glatt=True, attrs=None, weg=None):
    """Punktfeld (n, m, 3) → Netz aus Vierecken; weg = Maske (n−1, m−1) der wegzulassenden Flächen"""
    n, m = P.shape[:2]; ix = np.arange(n * m).reshape(n, m); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    if weg is not None: F = F[~weg.ravel()]
    V = P.reshape(-1, 3); benutzt = np.zeros(n * m, bool); benutzt[F.ravel()] = True; neu = np.cumsum(benutzt) - 1; F = neu[F]; V = V[benutzt]
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F)) * 4)
    [me.materials.append(x) for x in (mats if isinstance(mats, (list, tuple)) else [mats])]
    if mi is not None: me.polygons.foreach_set('material_index', mi.ravel()[~weg.ravel()] if weg is not None else mi.ravel())
    me.polygons.foreach_set('use_smooth', np.full(len(F), glatt)); me.update(calc_edges=True)
    for k, a in (attrs or {}).items(): q = me.attributes.new(k, 'FLOAT', 'POINT'); q.data.foreach_set('value', a.ravel()[benutzt].astype(np.float32))
    return link(bpy.data.objects.new(name, me))

def lack(name, c, rost=.35, rau=.5, streifen=.16, metall=0., fleck=.16, rostfarbe='#6a3418'):
    """gestrichener Stahl mit Rostläufern, Flecken und feinem Salz (Koordinaten in m)"""
    def f(nt, b):
        L = nt.links; o = koord(nt); k = _misch(nt, _rau(nt, o, .30, 5, .3, .7), c, dunkler(c, 1 - fleck)); k = _mal(nt, k, _rau(nt, koord(nt, (1.3, 1.3, .12)), 1.1, 4, .42, .8, 1.04, .74)); r = math_(nt, 'MULTIPLY', _rau(nt, koord(nt, (1.7, 1.7, streifen)), 1., 6, .57, .72), rost); r = math_(nt, 'MAXIMUM', r, math_(nt, 'MULTIPLY', _rau(nt, o, 1.1, 7, .62, .74), rost * .9)); L.new(_misch(nt, r, k, rostfarbe), b.inputs['Base Color']); L.new(_rau(nt, o, 1.4, 4, .3, .7, max(.05, rau - .12), min(1, rau + .16)), b.inputs['Roughness']); b.inputs['Metallic'].default_value = metall
    return G_(name, f)

# ---------- Himmel ----------
def himmel_mat(name, stufen, sonne=None, glut=1., wolken=.25, wolke_farbe='#ff9a50', z0=0., z1=H, hof=((.10, '#fff0c0', 3.), (.34, '#ff8a3c', .9)), woz=(.35, .95), dichte=(.48, .72), wsc=(1.7, 15.), auge=(-3.2, .55), scheibe=None, verz=.25, korn=1.6):
    """gemalter Himmel, der nur selbst leuchtet (wirft Lampenlicht kaum zurück, so bleibt die Hülle unsichtbar). Alles wird vom Punkt auge = (y, z) auf die Rückwand y = T projiziert, deshalb sieht man die Ecken des Fachs nicht:
    Verlauf, Sonnenhof um sonne = (x, z), Sonnenscheibe (Radius, Farbe, Stärke), langgezogene Wolkenbänder"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L = nt.links; s = xyz(nt, koord(nt)); f = math_(nt, 'DIVIDE', T - auge[0], math_(nt, 'SUBTRACT', s[1], auge[0])); px = math_(nt, 'MULTIPLY', s[0], f); pz = math_(nt, 'MULTIPLY_ADD', math_(nt, 'SUBTRACT', s[2], auge[1]), f, auge[1])
    def wolk(sx, sz, det, a, b_, v0, v1, dx=0.): return _rau(nt, vek(nt, math_(nt, 'MULTIPLY_ADD', px, sx, dx), math_(nt, 'MULTIPLY', pz, sz), dx), korn, det, a, b_, v0, v1, verz)
    w = wolk(*wsc, 5, .3, .7, -.5, .5); z = math_(nt, 'MULTIPLY_ADD', w, .10 * wolken, pz); c = rampe(nt, _bereich_lin(nt, z, z0, z1), stufen)
    band = math_(nt, 'MULTIPLY', _bereich(nt, math_(nt, 'ABSOLUTE', px), .50, .36), wolk(wsc[0], wsc[1], 8, *dichte, 0, wolken, 3.1)); band = math_(nt, 'MULTIPLY', band, math_(nt, 'MULTIPLY', _bereich(nt, pz, woz[0] - .15, woz[0] + .1), _bereich(nt, pz, woz[1] + .15, woz[1] - .15))); c = _misch(nt, band, c, wolke_farbe)
    if sonne:
        dx, dz = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', px, sonne[0]), .62), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', pz, sonne[1]), 1.25); l = math_(nt, 'SQRT', math_(nt, 'ADD', math_(nt, 'MULTIPLY', dx, dx), math_(nt, 'MULTIPLY', dz, dz)))
        def dazu(c, e, f): a = nt.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[0].default_value = srgb(f)[:3]; L.new(vek(nt, e, e, e), a.inputs[1]); L.new(c, a.inputs[2]); return a.outputs[0]
        for rad, fa, st in hof: c = dazu(c, math_(nt, 'MULTIPLY', math_(nt, 'EXPONENT', math_(nt, 'MULTIPLY', math_(nt, 'POWER', math_(nt, 'DIVIDE', l, rad), 1.3), -1.)), st), fa)
        if scheibe: ex, ez = math_(nt, 'SUBTRACT', px, sonne[0]), math_(nt, 'SUBTRACT', pz, sonne[1]); r = math_(nt, 'SQRT', math_(nt, 'ADD', math_(nt, 'MULTIPLY', ex, ex), math_(nt, 'MULTIPLY', ez, ez))); c = dazu(c, _bereich(nt, r, scheibe[0] * 1.10, scheibe[0] * .92, 0, scheibe[2]), scheibe[1])
    L.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glut; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = 0.; return m
def _bereich_lin(nt, v, a, b):
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; nt.links.new(v, r.inputs['Value']); return r.outputs[0]
def kantenmat(name, unten, oben, z, st=.35):
    """Schnittkante des Modellmeers vorn: oben scheint Licht ins Wasser, nach unten wird es dunkel"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); s = xyz(nt, koord(nt)); n = _rau(nt, koord(nt, (6, 1, 2.)), 1., 4, .3, .7, .6, 1.); k = _misch(nt, _bereich(nt, s[2], z * .15, z), unten, oben); c = _mal(nt, k, n); nt.links.new(c, b.inputs['Base Color']); nt.links.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = st; b.inputs['Roughness'].default_value = .12; return m
def schleier(mini, name, P0, P1, z0, z1, farbe, st, deck, sc=(3., 3., 9.), tempo=.012, rand=.12):
    """Dunstschleier: senkrechte, leicht gebogene Fläche von P0 nach P1 mit weich auslaufendem Leuchtstoff. Gibt stell(t) zurück (zieht ganz langsam)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(farbe); e.inputs[1].default_value = st; mx = N.new('ShaderNodeMixShader')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; L.new(tc.outputs['Object'], mp.inputs[0]); s = xyz(nt, tc.outputs['Object']); n = _rau(nt, mp.outputs[0], 1., 4, .25, .75, .35, 1., .4); uv = xyz(nt, tc.outputs['UV'])
    a = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', _bereich(nt, uv[1], 1., .15), _bereich(nt, uv[1], 0., .06)), math_(nt, 'MULTIPLY', _bereich(nt, uv[0], 0., rand), _bereich(nt, uv[0], 1., 1 - rand))); L.new(math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', a, n), deck), mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    me = bpy.data.meshes.new(name); me.from_pydata([(*P0, z0), (*P1, z0), (*P1, z1), (*P0, z1)], [], [(0, 1, 2, 3)]); me.materials.append(m); u = me.uv_layers.new(name='UVMap'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; ob = mini.an(link(bpy.data.objects.new(name, me))); ob.visible_shadow = False; ob.visible_diffuse = False
    mini.glut(m); k = mp.inputs['Location']; mini.vals.append((k, 'default_value'))
    def stell(t_): k.default_value = (t_ * tempo * sc[0], 0, t_ * tempo * .3)
    stell(0.); return stell

# ---------- Meer ----------
def meer_mat(name, tief, flach, rau=.09, fein=.35, massstab=26., schaum=None, streif=(1., 1.5, 1.)):
    """Wasser über einem Netz mit echten Wellen: feine Kräusel als Relief (zwei Lagen, W = Zeit), optional Schaum aus Attribut. Gibt (Material, [W-Eingänge]) zurück"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; S = []; o = koord(nt, streif)
    def ra(sc, det, r=.55): n = N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = r; L.new(o, n.inputs['Vector']); S.append(n.inputs['W']); return n.outputs[0]
    a, c = ra(massstab, 3), ra(massstab * 4.1, 3); n3 = N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = massstab * 15; n3.inputs['Detail'].default_value = 2; L.new(o, n3.inputs['Vector']); h = math_(nt, 'MULTIPLY_ADD', n3.outputs[0], .075, math_(nt, 'MULTIPLY_ADD', c, .30, a)); g = ra(5., 2); f = _bereich(nt, g, .35, .65, .45, 1.15)   # Windstriche: mal glatter, mal rauer
    bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .012; L.new(math_(nt, 'MULTIPLY', f, fein), bp.inputs['Strength']); L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    k = _misch(nt, _bereich(nt, a, .35, .75), tief, flach); b.inputs['Specular IOR Level'].default_value = .5; b.inputs['IOR'].default_value = 1.33; r0 = rau
    if schaum: q = _bereich(nt, math_(nt, 'MULTIPLY_ADD', c, .5, math_(nt, 'MULTIPLY', attr(nt, schaum), 1.)), .62, .95); k = _misch(nt, q, k, '#b9b4ac'); r0 = math_(nt, 'MULTIPLY_ADD', q, .6, rau); L.new(r0, b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rau
    L.new(k, b.inputs['Base Color']); return m, S
def meer(mini, name, mat, W_, z=.09, nx=250, ny=330, wind=14., hoehe=1., meter=190., steil=.9, seed=3, tempo=1., skirt=None, ruhig=.35, richtung=0.):
    """Meer aus dem Ocean-Modifikator (echtes Wellenspektrum, choppy), Netz genau in Fachgröße mit Schürze vorn (Schnittkante wie beim gegossenen Modellmeer). meter = Seitenlänge der Wellenkachel in m; stell(t)"""
    S = 1.2 / meter; X, Y = np.meshgrid(np.linspace(-.498, .498, nx), np.linspace(0, 1, ny) ** 1.35 * 1.192 + .004); Z = np.zeros_like(X); P = np.stack([X / S, Y / S, Z], -1); mats = [mat]; o = gitter(name, P, mats); o.location = (0, 0, z); o.scale = (S,) * 3; mini.an(o)
    d = o.modifiers.new('meer', 'OCEAN'); d.geometry_mode = 'DISPLACE'; d.spatial_size = round(meter); d.resolution = d.viewport_resolution = 18; d.wind_velocity = wind; d.wave_scale = hoehe; d.choppiness = steil; d.random_seed = seed; d.wave_alignment = ruhig; d.wave_direction = richtung; d.damping = .3; d.wave_scale_min = .4; mini.vals.append((d, 'time'))
    if skirt: q = gitter(name + '_kante', np.stack([np.repeat(np.linspace(-.498, .498, 40)[None], 2, 0), np.full((2, 40), .006), np.repeat(np.array([0., z + .001])[:, None], 40, 1)], -1), skirt, glatt=False); mini.an(q)
    for k in W_: mini.vals.append((k, 'default_value'))
    def stell(t):
        d.time = 40 + t * tempo
        for i, k in enumerate(W_): k.default_value = t * (.30, .62, .05)[i % 3] * tempo + 3 * i
    stell(0.); return o, stell

# ---------- Gelände ----------
def land(mini, name, welches, mat, hoch, weg, z, x0=-.5, x1=.5, y0=0., y1=1.2, stufe=1, glaett=.9):
    """Ausschnitt des vorab gerechneten Geländes (m0205_land.npz) als Netz; hoch = Streckung der Höhe, weg = so tief ertrinkt es im Meer, z = Meereshöhe"""
    h = np.load(f'{D}/m0205_land.npz')[welches] / 65535.; h[:, :7] = h[:, 7:8]; h[:, -7:] = h[:, -8:-7]; h[-7:] = h[-8:-7]; ny, nx = h.shape; X, Y = np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(0, 1.2, ny)); q = (slice(None, None, stufe),) * 2; h, X, Y = h[q], X[q], Y[q]; Z = gaussian_filter(h, glaett) * hoch - weg; k = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1) & (Z > -.012); w = ~(k[:-1, :-1] | k[1:, :-1] | k[:-1, 1:] | k[1:, 1:]); X = np.clip(X, -.497, .497); Y = np.minimum(Y, 1.194)
    gy, gx = np.gradient(gaussian_filter(h * hoch, 1.), 1.2 / (h.shape[0] - 1)); st = np.hypot(gx, gy); l = gaussian_filter(h, 1.2) - gaussian_filter(h, 7.)
    return mini.an(gitter(name, np.stack([X, Y, Z + z], -1), mat, attrs={'steil': st, 'mulde': np.clip(.5 + l * hoch * 28, 0, 1)}, weg=w))

# ---------- Rumpf ----------
class Rumpf:
    """Schiffsrumpf in m. deck(u), ober(u) = Deckshöhe und Oberkante der Außenhaut für u = 0 (Heck) … 1 (Bug). Nach dem Bau: breite(x, z) = halbe Breite, x-Lage über xz(u, z)"""
    def __init__(s, Lw, B, deck, ober, tief=3., bug=.80, heck=.16, ausfall=8., uebh=6., nq=(2., 2.9), mq=(1.3, 2.2), hb=(.55, .16), dz=None):
        s.L, s.B, s.deck, s.ober, s.tief, s.ub, s.us, s.aus, s.uebh, s.nq, s.mq, s.hb = Lw, B, deck, ober, tief, bug, heck, ausfall, uebh, nq, mq, hb
    def b(s, u, q):
        """halbe Breite; q = 0 Wasserlinie … 1 Oberkante"""
        q = np.clip(q, -.4, 1.); t = np.clip((u - s.ub) / (1 - s.ub), 0, 1); n = lerp(*s.nq, np.maximum(q, 0)); m = lerp(*s.mq, np.maximum(q, 0)); r = np.clip(1 - t ** n, 0, 1) ** (1 / m); h = np.clip((s.us - u) / s.us, 0, 1); return s.B / 2 * r * (1 - lerp(s.hb[0], s.hb[1], np.maximum(q, 0) ** .7) * h ** 2.1) * (1 - .06 * np.maximum(-q, 0))
    def x(s, u, q): q = np.maximum(q, 0); return lerp(-s.L / 2 - s.uebh * q ** .8, s.L / 2 + s.aus * q ** 1.25, u)
    def punkt(s, u, z): q = z / s.ober(u); return float(s.x(u, q)), float(s.b(u, q)), z
    def netz(s, name, m, m_deck, m_heck=None, nu=150, nv=22, schanz=True):
        U = np.concatenate([np.linspace(0, s.us, 22)[:-1], np.linspace(s.us, s.ub, 30)[:-1], 1 - (1 - s.ub) * np.linspace(1, 0, 60) ** 1.6]); Q = np.concatenate([[-s.tief, -s.tief * .5], np.linspace(0, 1, nv)]); O = np.array([s.ober(u) for u in U]); R = []
        for q in Q:
            z = np.full_like(U, q) if q < 0 else q * O; qq = q if q < 0 else q; b = s.b(U, qq if q >= 0 else q / O); x = s.x(U, q if q >= 0 else 0 * U); R.append(np.concatenate([np.stack([x, b, z], -1), np.stack([x, -b, z], -1)[::-1][1:]]))
        P = np.stack(R); a = gitter(name, P, m); n = len(U)
        # Heckspiegel und Innenseite der Schanz
        h = P[:, 0]; g = P[:, -1]; H_ = gitter(name + '_h', np.stack([h * (1 - k) + g * k for k in np.linspace(0, 1, 9)]), m_heck or m)
        Dk = np.array([s.deck(u) for u in U]); qd = Dk / O; bd = s.b(U, qd) - .12; xd = s.x(U, qd); xd[-1] -= .25; K = np.linspace(1, -1, 13); d = gitter(name + '_d', np.stack([np.stack([xd, np.maximum(bd, .02) * k, Dk + .25 * (1 - k * k)], -1) for k in K]), m_deck)
        T = [a, H_, d]
        if schanz:
            I = []
            for w in (0, 1): z = Dk if w == 0 else O; bi = np.maximum(s.b(U, z / O) - .14, .01); xi = s.x(U, z / O) - (.14 if w else .14); I.append(np.concatenate([np.stack([xi, bi, z], -1), np.stack([xi, -bi, z], -1)[::-1][1:]]))
            I.append(P[-1].copy()); T.append(gitter(name + '_i', np.stack(I), m, glatt=False))
        return T
    def linie(s, u0, u1, ein=.35, dz=0., n=60, seite=1, deck=True):
        """Punktliste entlang der Deckskante (für Relings und Poller)"""
        U = np.linspace(u0, u1, n); return [(float(s.x(u, s.deck(u) / s.ober(u))) - (ein if u > .97 else 0), seite * max(.0, float(s.b(u, s.deck(u) / s.ober(u))) - ein), (s.deck(u) if deck else s.ober(u)) + dz) for u in U]

def abstand(P, d):
    """Punktliste gleichmäßig neu verteilen (Schrittweite d)"""
    P = np.array(P, float); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(1, round(l[-1] / d)); q = np.linspace(0, l[-1], n + 1); return np.stack([np.interp(q, l, P[:, i]) for i in range(3)], 1)
def reling(N, P, m, h=1.1, holm=3, d=2., r=.045, n=4):
    P = abstand(P, d); E = [P[0]]
    for i in range(1, len(P) - 1):                     # gerade Stücke zusammenfassen
        a, b = P[i] - E[-1], P[i + 1] - P[i]; a /= np.linalg.norm(a); b /= np.linalg.norm(b)
        if a @ b < .9995: E.append(P[i])
    E.append(P[-1])
    for k in range(holm): N.zug([(p[0], p[1], p[2] + h * (k + 1) / holm) for p in E], r if k < holm - 1 else r * 1.25, m, n, kappe=False)
    for p in P: N.zyl(p, (p[0], p[1], p[2] + h), r * 1.1, m, n, kappe=False)
    return N
def leiter(N, p, q, m, b=.7, tritt=.3):
    """Leiter oder steile Treppe von p nach q (Breite quer in y oder x)"""
    p, q = np.array(p, float), np.array(q, float); d = q - p; quer = np.array((0., 1, 0)) if abs(d[0]) > abs(d[1]) or (abs(d[0]) + abs(d[1]) < .01) else np.array((1., 0, 0)); n = max(2, int(np.linalg.norm(d) / tritt))
    for s_ in (-1, 1): N.zyl(p + quer * b / 2 * s_, q + quer * b / 2 * s_, .06, m, 4, kappe=False)
    for i in range(1, n): c = p + d * i / n; N.zyl(c - quer * b / 2, c + quer * b / 2, .035, m, 4, kappe=False)
def fenster(N, seite, fest, a, z, b, h, mg, mr, rand=.12, tiefe=.05):
    """ein Fenster auf einer achsparallelen Wand: seite 'x+','x-','y+','y-'; fest = Lage der Wand, a = Mitte entlang der Wand, z = Mitte"""
    v = 1 if seite[1] == '+' else -1
    f = (lambda d_, w, hh, off: ((d_, w, hh), (fest + v * off, a, z))) if seite[0] == 'x' else (lambda d_, w, hh, off: ((w, d_, hh), (a, fest + v * off, z)))
    for (sz, lo), m in ((f(tiefe, b + 2 * rand, h + 2 * rand, tiefe / 2 - .02), mr), (f(tiefe, b, h, tiefe / 2 + .005), mg)): N.box(sz, lo, m)
def reihe(N, seite, fest, a0, a1, z, b, h, d, wahl, mr, rand=.12, tiefe=.05):
    n = max(1, int((abs(a1 - a0)) / d)); st = (a1 - a0) / n
    for i in range(n): fenster(N, seite, fest, a0 + st * (i + .5), z, b, h, wahl(i), mr, rand, tiefe)
def ankerkette(N, P, m, g=.55, d=.075):
    """Kette aus wirklichen Gliedern entlang P"""
    P = abstand(P, g * .72)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; t = (b - a) / np.linalg.norm(b - a); u = np.cross(t, (0, 0, 1.) if abs(t[2]) < .9 else (0, 1., 0)); u /= np.linalg.norm(u); v = np.cross(t, u); w = u if i % 2 else v; c = (a + b) / 2
        N.zug([tuple(c + t * math.cos(x) * g * .52 + w * math.sin(x) * g * .30) for x in np.arange(8) / 8 * TAU], d, m, 5, True)
def kielwasser_mat(name, tief, rau=.1, farbe='#b5b0a8', zelle=.30):
    """Wasser mit Schaum aus dem Attribut 'schaum' (0 … 1): wenig = feines Netz aus Schaumlinien, viel = geschlossene Gischt. Der Schaum treibt nach achtern: Rückgabe (Material, Vektor-Eingang)"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); v0 = mp.outputs[0]; k = attr(nt, 'schaum')
    ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = zelle * .9; ns.inputs['Detail'].default_value = 4; L.new(v0, ns.inputs['Vector']); w = N.new('ShaderNodeVectorMath'); w.operation = 'MULTIPLY_ADD'; L.new(ns.outputs['Color'], w.inputs[0]); w.inputs[1].default_value = (1.1 / zelle,) * 3; L.new(v0, w.inputs[2]); v = w.outputs[0]
    def netz_(sc): vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = sc; L.new(v, vo.inputs['Vector']); return vo.outputs[0]
    fl = _rau(nt, v0, zelle * .45, 5, .32, .68, -.30, .22); kk = math_(nt, 'ADD', k, math_(nt, 'MULTIPLY', fl, _bereich(nt, k, .0, .25)))
    def lage_(sc, f): return _bereich(nt, math_(nt, 'MULTIPLY_ADD', kk, -f, netz_(sc)), .035, -.05)
    s = math_(nt, 'MAXIMUM', lage_(zelle, .42), math_(nt, 'MULTIPLY', lage_(zelle * 3.3, .50), _bereich(nt, kk, .10, .5))); s = math_(nt, 'MULTIPLY', s, _bereich(nt, kk, .02, .30)); s = math_(nt, 'MULTIPLY', s, _rau(nt, v0, zelle * 7, 3, .3, .7, .62, 1.))
    L.new(_misch(nt, s, tief, farbe), b.inputs['Base Color']); L.new(math_(nt, 'MULTIPLY_ADD', s, .7, rau), b.inputs['Roughness']); b.inputs['IOR'].default_value = 1.33; L.new(_bump(nt, _rau(nt, v0, .5, 6, .3, .7), .8, .0035, _bump(nt, s, .6, .0010)), b.inputs['Normal'])
    t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); al = attr(nt, 'deckt'); L.new(math_(nt, 'MAXIMUM', s, al), mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m, mp.inputs['Location']

# ---------- Aufbauten mit runder Front ----------
def umriss(x0, x1, b, nase=0., e=2.5, n=16):
    """Grundriss eines Deckshauses (Bug nach +x): von achtern Steuerbord über die gerundete Front nach achtern Backbord"""
    if nase <= 0: return [(x0, -b), (x1, -b), (x1, b), (x0, b)]
    A = np.linspace(-math.pi / 2, math.pi / 2, 2 * n + 1); return [(x0, -b)] + [(x1 - nase + nase * abs(math.cos(a)) ** (2 / e), b * math.copysign(abs(math.sin(a)) ** (2 / e), a)) for a in A] + [(x0, b)]
def haus(N, x0, x1, b, nase, z0, z1, m, dach=None, neig=0., e=2.5):
    """Deckshaus: Wände (vorn geglättet), Dach; neig = so weit weicht die Front oben zurück"""
    P = umriss(x0, x1, b, nase, e); Q_ = umriss(x0, x1 - neig, b, max(nase - 0, 0), e); n = len(P); V = [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in Q_]; N.add(V, [(i, i + 1, n + i + 1, n + i) for i in range(1, n - 2)], m, nase > 0); N.add(V, [(0, 1, n + 1, n), (n - 2, n - 1, 2 * n - 1, 2 * n - 2), (n - 1, 0, n, 2 * n - 1)], m); N.add(V[n:], [tuple(range(n))], dach or m); return P
def platte(N, x0, x1, b, nase, z, m, d=.18, e=2.5, mrand=None):
    P = umriss(x0, x1, b, nase, e); n = len(P); V = [(x, y, z - d) for x, y in P] + [(x, y, z) for x, y in P]; N.add(V, [tuple(range(n))[::-1]], mrand or m); N.add(V, [tuple(range(n, 2 * n))], m); N.add(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mrand or m); return P
def fen(N, p, nr, b, h, mg, mr, rand=.10, tief=.05, neig=0.):
    """Fenster frei auf einer Wand: p = Mitte, nr = Wandnormale (x, y); Rahmen steht vor, Glas sitzt darin"""
    X = N.X.copy(); a = math.atan2(nr[1], nr[0]); N.X = X @ lage(tuple(p), (0, 0, a)) @ lage((0, 0, 0), (0, -neig, 0)); t = tief
    for y, z, w, k in ((0, h / 2 + rand / 2, b + 2 * rand, rand), (0, -h / 2 - rand / 2, b + 2 * rand, rand), (b / 2 + rand / 2, 0, rand, h), (-b / 2 - rand / 2, 0, rand, h)): N.box((t, w, k), (t / 2 - .01, y, z), mr)
    N.box((.03, b, h), (.012, 0, 0), mg); N.X = X
def entlang(P, d, a=0., b=1.):
    """Punkte und Normalen im Abstand d auf einem Umriss (Anteile a … b der Länge); Normale zeigt nach außen (rechts der Laufrichtung)"""
    P = np.array(P, float); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L0, L1 = l[-1] * a, l[-1] * b; n = max(1, int((L1 - L0) / d)); R_ = []
    for i in range(n):
        s = L0 + (L1 - L0) * (i + .5) / n; k = min(len(l) - 2, int(np.searchsorted(l, s, 'right') - 1)); f = (s - l[k]) / (l[k + 1] - l[k]); p = P[k] + (P[k + 1] - P[k]) * f; t = (P[min(k + 2, len(P) - 1)] - P[max(k - 1, 0)]) if 1 < k < len(P) - 3 else P[k + 1] - P[k]; t = t / np.linalg.norm(t); R_.append((p, (t[1], -t[0])))
    return R_
def bullauge(N, p, nr, r, mg, mr):
    p, nr = np.array(p, float), np.array(nr, float); nr /= np.linalg.norm(nr); N.zyl(p - nr * .05, p + nr * .035, r, mg, 18); N.ring(r * 1.10, tuple(p + nr * .02), mr, r * .16, 20, 6, tuple(nr))

# ---------- Stoff ----------
def fahne(name, L_, H_, mat, wellen=((.105, 1.15, .22, 2.3, .4, .9), (.040, 2.3, -.35, 3.9, 1.7, 1.1), (.018, 4.1, .5, 6.1, 3.1, 1.3), (.012, 1.7, 1.1, 1.35, .3, .7)), nx=56, ny=34, haengt=.13):
    """Flagge am Liek x = 0, weht nach −x, Höhe H_ um z = 0. Wanderwellen (Höhe, Wellen je Länge, Schräge, Kreisfrequenz, Phase, Zunahme zum freien Ende), je zwei Formschlüssel: dadurch stetig und für jede Zeit gleich.
    Gibt (Objekt, stell(t), werte) zurück"""
    s, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); zug = haengt * L_ * s ** 1.5 * (1.05 - .5 * v); falte = .018 * L_ * np.sin(TAU * (1.4 * s + .9 * v)) * s * (1 - v) ; X = -(s * L_ * .935 - .05 * L_ * s * (v - .5) ** 2); Z = (v - .5) * H_ * (1 - .05 * s) - zug; Y = falte - .05 * L_ * s ** 2
    o = gitter(name, np.stack([X, Y, Z], -1), mat); o.shape_key_add(name='Basis'); K = []
    for A, k, q, w, ph, p in wellen:
        th = TAU * (k * s + q * v) + ph; a = A * L_ * np.minimum(s * 3.5, 1) * s ** p
        for f, g in ((np.sin(th), 0), (-np.cos(th), 1)):
            key = o.shape_key_add(name=f'w{len(K)}'); key.slider_min = -1.; key.data.foreach_set('co', np.stack([X + .25 * a * np.cos(th + g) * .4, Y + a * f, Z + a * f * .10], -1).reshape(-1, 3).astype(np.float32).ravel()); K.append((key, w, g))
    def stell(t):
        for key, w, g in K: key.value = math.sin(w * t) if g else math.cos(w * t)
    stell(0.); return o, stell, [(k, 'value') for k, _, _ in K]
def stoffmat(name, c, durch=.4, glut=0.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); L, N = nt.links, nt.nodes; o = koord(nt); n = N.new('ShaderNodeTexWave'); n.inputs['Scale'].default_value = 6.; n.bands_direction = 'DIAGONAL'; L.new(o, n.inputs['Vector']); c_ = _misch(nt, _rau(nt, o, .5, 4, .3, .7, 0, .25), c, dunkler(c, .78)); L.new(c_, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .72; b.inputs['Sheen Weight'].default_value = .25
    if glut: b.inputs['Emission Color'].default_value = srgb(c); b.inputs['Emission Strength'].default_value = glut
    t = N.new('ShaderNodeBsdfTranslucent'); L.new(c_, t.inputs[0]); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = durch; ou = next(q for q in N if q.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ou.inputs[0]); return m
__all__ = [n for n in globals() if not n.startswith('__')]
