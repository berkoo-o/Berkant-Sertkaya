"""Die Kreuzung hinten (stadt.LOCH: x 14,7 … 21,3, y 51,5 … 58) samt Müllwagen: Erst liegt die Fahrbahn heil und bündig da, ab zeit.STRASSE sackt sie ein und bricht von der Mitte nach außen in den Schacht.
Teil(S) baut alles in Stadtkoordinaten, pose(t, cam) stellt jedes Bild allein aus der Videozeit. Der Sturz der Platten ist einmal mit der Starrkörper-Physik gerechnet und liegt in pc-out/ohnesteuern/lagen_strasse_*.npz
(fehlt die Datei, rechnet Teil() sie selbst, rund eine Minute). KARTE(t) = Sekunde im Einbruch, zurück ab zeit.STRASSE_ZUR.
Schichten von oben: Asphaltdecke, Binder, Schotter, Kies, Lehm. Im Schacht enden Wasserrohr, Gasrohr, Abwasserrohr und Kabel; aus dem Wasserrohr schießt kurz Wasser."""
from umfeld import *
from stadt import LOCH, LAGER
from mathutils import noise, Quaternion
import time, zeit, muellwagen, vorrat
X0, X1, Y0, Y1 = LOCH; ZO, ZD, ZB = -.06, -.31, -1.75          # Oberkante Fahrbahn, Unterkante der Platten, Boden des Schachts
MX, MY = (X0 + X1) / 2, (Y0 + Y1) / 2; SX, SY = 18.15, 54.75     # Mitte des Lochs, tiefster Punkt der Senke
BILDER = 230; TE = (BILDER - 1) / 50                            # Länge des gerechneten Sturzes
KARTE = zeit.Karte([(zeit.STRASSE, 0.), (zeit.STRASSE + TE, TE)], zeit.STRASSE_ZUR)
ROTX, ROTB = 16.3, .34                                          # rote Leitung in der Fahrbahn: Mitte und Breite
WASSER = (19.55, 57.15, -.92); WV = .80                       # Bruchstelle des Wasserrohrs; Verzögerung, damit das Wasser erst durch die gebrochene Fahrbahn kommt
BUCKEL = ((16.9, 54.6, .55, .8, .42), (18.6, 55.6, .7, .5, .50), (19.7, 54.0, .5, .9, .38), (17.6, 56.3, .5, .4, .30), (18.2, 53.2, .7, .4, .34))      # Erdhaufen am Grund (x, y, Breite, Tiefe, Höhe): Die Platten bleiben schräg darauf liegen
LATERNE, SCHILD = (22.25, 58.85), (24.35, 58.55)

# ====================================================================== Oberflächen
def schicht():
    """Straßenaufbau im Anschnitt, von der Tiefe abhängig: Asphaltdecke, gröberer Binder, Schotter, heller Kies, Lehm"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; o = ort(nt); z = rech(nt, 'ADD', xyz(nt, o)[2], rech(nt, 'MULTIPLY', rech(nt, 'SUBTRACT', _rau(nt, o, 1.7, 4, .3, .7), .5), .09))
        def stein(sc, c1, c2, fuge, tief=.42):
            v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; L.new(o, v.inputs['Vector']); h = N.new('ShaderNodeRGBToBW'); L.new(v.outputs['Color'], h.inputs[0]); k = _bereich(nt, v.outputs['Distance'], tief + .16, tief - .10); return _misch(nt, k, fuge, _misch(nt, h.outputs[0], c1, c2)), k
        a, ka = stein(42, '#33353a', '#5d5e60', '#26272a'); c, kc = stein(22, '#45464a', '#7a766f', '#2b2c2e'); s, ks = stein(13, '#8d877c', '#c2bbad', '#5c5448'); g, kg = stein(17, '#b2946a', '#d6c29c', '#8d7350'); e = _misch(nt, _rau(nt, o, 1.4, 5, .3, .7), '#8a6443', '#5f432c'); e = _mal(nt, e, _rau(nt, o, 9, 5, .3, .7, .74, 1.18)); le, kl = stein(5.5, '#9c866a', '#6f5a45', '#000000', .16)
        e = _misch(nt, rech(nt, 'MULTIPLY', kl, _rau(nt, o, 2.3, 2, .52, .60)), e, le); stufe = lambda w, d=.012: _bereich(nt, z, w - d, w + d)
        k = _misch(nt, stufe(-.62, .05), e, g); k = _misch(nt, stufe(-.33, .03), k, s); k = _misch(nt, stufe(-.185), k, c); k = _misch(nt, stufe(-.105, .008), k, a); k = _mal(nt, k, _bereich(nt, _z(nt)[2], -1.55, -.30, .34, 1.)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .2
        L.new(_bump(nt, ks, .8, .035, _bump(nt, _rau(nt, o, 8, 6, .3, .7), .9, .05)), b.inputs['Normal'])
    return G_('schicht_strasse', f)
def schlamm():
    """steigendes Wasser im Schacht: trüb und spiegelnd"""
    def f(nt, b): b.inputs['Base Color'].default_value = srgb('#5a4a36'); b.inputs['Roughness'].default_value = .05; b.inputs['Coat Weight'].default_value = 1.; nt.links.new(_bump(nt, _rau(nt, ort(nt), 3.2, 3, .3, .7), .25, .03), b.inputs['Normal'])
    return G_('schlammwasser', f)
def tropfen_mat():
    def f(nt, b):
        N, L = nt.nodes, nt.links; b.inputs['Base Color'].default_value = srgb('#f3f9fc'); b.inputs['Roughness'].default_value = .45; b.inputs['Emission Color'].default_value = srgb('#dcebf2'); b.inputs['Emission Strength'].default_value = .22; b.inputs['Alpha'].default_value = .42
    return G_('wassertropfen', f)

# ====================================================================== Schacht
def _tiefe(u, z):
    """Wie weit die Schachtwand an der Stelle u (m am Rand entlang) in der Höhe z in das Loch hineinragt"""
    q = lambda f, s: noise.noise(Vector((u * f, z * f * 1.3, s))); s = u % 26.2; west = 1. if s > 19.4 else 0.       # Ränder: Süd 0 … 6,6, Ost … 13,1, Nord … 19,7, West … 26,2
    return max(.03, (.20 - .12 * west) + .13 * q(.55, 3.) + .07 * q(1.7, 9.) + .035 * q(5., 4.) - .07 * math.exp(-((z + .52) / .16) ** 2) + .42 * math.exp(-(z - ZB) / .24) + .05 * ss(-.7, -1.4, z))
def _rand(u):
    a, b = X1 - X0, Y1 - Y0; u %= 2 * (a + b)
    if u < a: return X0 + u, Y0
    if u < a + b: return X1, Y0 + u - a
    if u < 2 * a + b: return X1 - (u - a - b), Y1
    return X0, Y1 - (u - 2 * a - b)
def _boden(x, y): d = min(x - X0, X1 - x, y - Y0, Y1 - y); return ZB + .035 + .05 * (noise.noise(Vector((x * 1.1, y * 1.1, 2.))) + .5) + .03 * noise.noise(Vector((x * 4, y * 4, 5.))) + .34 * math.exp(-max(0, d - .30) / .30) + sum(h * math.exp(-(((x - a) / b) ** 2 + ((y - c) / e) ** 2)) for a, c, b, e, h in BUCKEL)
def schacht():
    """Wände (mit Absatz unter den Randplatten) und Boden als feste Netze; gibt die Objekte zurück, an denen die Platten abprallen"""
    m = schicht(); n = 380; Z = [-.062, ZD + .001] + list(np.linspace(ZD, ZB, 24)); V = []
    for j, z in enumerate(Z):
        for i in range(n):
            x, y = _rand(26.2 * i / n); cx, cy = max(X0 + 1.5, min(X1 - 1.5, x)), max(Y0 + 1.5, min(Y1 - 1.5, y)); r = Vector((cx - x, cy - y, 0)).normalized(); d = .004 if j < 2 else _tiefe(26.2 * i / n, z); V.append((x + r.x * d, y + r.y * d, z))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(n)]; w = bpy.data.meshes.new('schachtwand'); w.from_pydata(V, [], F); w.materials.append(m); w.polygons.foreach_set('use_smooth', [j > 1 for j in range(len(Z) - 1) for i in range(n)]); w.update()
    k = 76; xs, ys = np.linspace(X0 + .02, X1 - .02, k), np.linspace(Y0 + .02, Y1 - .02, k); b = bpy.data.meshes.new('schachtboden'); b.from_pydata([(x, y, _boden(x, y)) for y in ys for x in xs], [], [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(k - 1) for i in range(k - 1)]); b.materials.append(m); b.polygons.foreach_set('use_smooth', [True] * len(b.polygons)); b.update()
    O = [fest(w), fest(b)]; O[0].name = 'schachtwand'; O[1].name = 'schachtboden'
    # lose Steine am Fuß der Wände
    r = np.random.default_rng(3); q = np.array([(-1, -1, -1), (1, -1, -.7), (.9, 1, -1), (-1, .8, -.8), (-.8, -1, .9), (1, -.8, .7), (.7, .9, 1), (-1, 1, .8)], float); N_ = Netz('steine'); ms = [beton('#a39c8f', False), beton('#8a7a63', False), farbe('#55565a', .9)]
    for i in range(420):
        x, y = r.uniform(X0 + .25, X1 - .25), r.uniform(Y0 + .25, Y1 - .25)
        if min(x - X0, X1 - x, y - Y0, Y1 - y) > 1.3 and r.random() < .6: continue
        s = .025 + .085 * r.random() ** 2.6; N_.X = lage((x, y, _boden(x, y) + s * .4), tuple(r.uniform(0, TAU, 3))); N_.add(q * r.uniform(.5, 1.05, (8, 3)) * s, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ms[r.integers(3)])
    fest(N_); return O
def leitungsreste():
    """abgerissene Rohre und Kabel in den Schachtwänden"""
    n = Netz('rohre'); gu, gr, ro = farbe('#4f7288', .55, .35, 0, .25), farbe('#2b2e30', .8), farbe('#7b4e34', .85, .3, 0, .4); ge = farbe('#d9ac22', .5); be = beton('#aaa598', False); x, y, z = WASSER; r = random.Random(5)
    def zacken(p, d, r0, m, k=14, l=.16):
        """ausgefranstes Rohrende: Zacken verschiedener Länge am Rand, Achse d"""
        q = np.array(Vector(d).to_track_quat('Z', 'Y').to_matrix()); P = lambda a, rr, h: tuple(np.array(p) + q @ np.array((rr * math.cos(a), rr * math.sin(a), h)))
        for i in range(k): a, b = TAU * i / k, TAU * (i + 1) / k; h = l * r.uniform(.15, 1.); auf = 1 + r.uniform(-.05, .28); n.flach([P(a, r0, 0), P(b, r0, 0), P((a + b) / 2 + r.uniform(-.1, .1), r0 * auf, h)], m); n.flach([P(b, r0 * .9, 0), P(a, r0 * .9, 0), P((a + b) / 2, r0 * auf * .9, h)], ro)
    # Wasserrohr (Guss, blaugrau) mit Flansch und Schrauben
    n.zyl((x, Y1 + .02, z), (x, y, z), .15, gu, 28, None, False); n.dreh([(.135, 0), (.135, .5)], (x, y, z), ro, 24, (0, 1, 0)); n.dreh([(0, .48), (.135, .48)], (x, y, z), gr, 20, (0, 1, 0)); n.dreh([(.135, 0), (.15, 0)], (x, y, z), ro, 28, (0, 1, 0)); zacken((x, y, z), (0, -1, 0), .15, gu); n.dreh([(.15, 0), (.225, 0), (.225, .05), (.15, .05)], (x, y + .22, z), gu, 28, (0, 1, 0)); [n.zyl((x + .19 * math.cos(a), y + .19, z + .19 * math.sin(a)), (x + .19 * math.cos(a), y + .30, z + .19 * math.sin(a)), .016, gr, 6) for a in np.arange(8) * TAU / 8]
    n.zyl((x, Y0 - .02, z), (x, Y0 + .55, z), .15, gu, 20)
    for q, l in ((Y0, .34), (Y1, -.30)): n.zyl((ROTX, q - l * .05, -.135), (ROTX, q + l, -.15), .062, farbe('#5a1216', .35, 0, .6), 18); n.dreh([(0, 0), (.05, 0)], (ROTX, q + l * 1.004, -.15), gr, 16, (0, 1 if l > 0 else -1, 0))       # Stümpfe der roten Leitung
    # Gasrohr gelb, verbogen; Abwasserrohr aus Beton
    n.zug([(18.45, Y1 + .02, -.74), (18.45, 57.45, -.74), (18.47, 57.22, -.77), (18.52, 57.02, -.87), (18.57, 56.90, -1.02)], .055, ge, 14, kappe=False); n.dreh([(0, 0), (.045, 0)], (18.568, 56.905, -1.015), gr, 12, (.25, -.55, -.8))
    n.dreh([(.225, .0), (.30, .0), (.30, .62), (.36, .62), (.36, .75)], (X1 - .52, 53.15, -1.17), be, 32, (1, 0, 0)); n.dreh([(.225, 0), (.225, .55), (0, .55)], (X1 - .52, 53.15, -1.17), farbe('#33302b', .95), 28, (1, 0, 0))
    # Leerrohre mit herabhängenden Kabeln (Ostwand), Kabelbündel (Nordwand)
    for i in range(3):
        for j in range(2):
            yy, zz = 55.05 + i * .15, -.60 - j * .15; n.zyl((X1 + .02, yy, zz), (X1 - .40, yy, zz), .062, farbe('#c9772a', .55), 14, None, False); n.dreh([(0, 0), (.050, 0)], (X1 - .36, yy, zz), gr, 12, (-1, 0, 0))
    KA = ('#1b1c1e', '#2d5f8a', '#1b1c1e', '#5f8f3a', '#1b1c1e', '#8a8f92')
    for i, c in enumerate(KA):
        yy, zz = 55.05 + (i % 3) * .15, -.60 - (i // 3) * .15; l = r.uniform(.45, 1.0); a = r.uniform(-.25, .25); P = [(X1 - .30, yy, zz), (X1 - .46, yy, zz - .01), (X1 - .60, yy + a * .2, zz - .08), (X1 - .68, yy + a * .45, zz - .24), (X1 - .70, yy + a * .8, zz - .24 - l * .45), (X1 - .66, yy + a, max(zz - .24 - l, -1.62))]; n.zug(P, .021, farbe(c, .6), 8); e = P[-1]; [n.zyl(e, (e[0] + r.uniform(-.06, .06), e[1] + r.uniform(-.06, .06), e[2] - r.uniform(.03, .08)), .005, farbe('#c07a3e', .3, .9), 5) for _ in range(5)]
    for i, c in enumerate(('#1b1c1e', '#1b1c1e', '#c9772a', '#8a8f92')):
        xx = 20.45 + i * .07; l = r.uniform(.5, .95); n.zug([(xx, Y1, -.50), (xx, Y1 - .34, -.50), (xx + .02, Y1 - .50, -.56), (xx + .05 * i - .1, Y1 - .60, -.74), (xx + .10 * i - .2, Y1 - .62, -.60 - l)], .024, farbe(c, .6), 8)
    fest(n)

# ====================================================================== Fahrbahnplatten
def deckschicht():
    """Asphalt der Platten: oben genau wie die übrige Fahrbahn; je tiefer ein Stück liegt, desto dunkler und staubiger wird es (hängt nur von der Höhe ab, also ohne Sprung)"""
    m = bpy.data.materials.get('asphalt_platte')
    if m: return m
    m = asphalt().copy(); m.name = 'asphalt_platte'; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); q = b.inputs['Base Color'].links[0].from_socket; z = _z(nt)[2]; o = ort(nt); st = rech(nt, 'MULTIPLY', _bereich(nt, z, -.30, -.95), _rau(nt, o, 1.9, 5, .32, .66, .12, .80)); k = _misch(nt, st, q, '#7d6a50'); nt.links.new(_mal(nt, k, _bereich(nt, z, -.12, -1.40, 1., .34)), b.inputs['Base Color']); return m
def platten_bauen():
    """Fahrbahn unsichtbar geteilt: große Platten in der Mitte, einige davon in Brocken zersprungen, kleinere Stücke am Rand. Rückgabe: Haus mit den Stücken; o['start'] = Sekunde des Abbruchs (−1 = bleibt liegen)"""
    H = Haus(4); r = random.Random(12); P = []; m, k = deckschicht(), schicht()
    for ax, L_ in ((0, X1 - X0), (1, Y1 - Y0)):         # Randstücke, im Westen (vor dem Müllwagen) besonders schmal
        for seite in (0, 1):
            t = r.uniform(.25, .5)
            while t < L_ - .2: d = .06 if (ax, seite) == (1, 0) else .15 + .07 * r.random(); P.append(Vector((X0 + t, (Y0 + d, Y1 - d)[seite], -.185) if ax == 0 else ((X0 + d, X1 - d)[seite], Y0 + t, -.185))); t += r.uniform(.55, .95)
    innen = []
    for _ in range(27):
        K = [Vector((r.uniform(X0 + .62, X1 - .72), r.uniform(Y0 + .72, Y1 - .72), -.185 + r.uniform(-.05, .05))) for _ in range(14)]; innen.append(max(K, key=lambda v: min([(v - q).length for q in innen + P], default=9) * r.uniform(.7, 1)))
    grob = zerlegen(bm_quader((X0, Y0, ZD), (X1, Y1, ZO)), P + innen); B = []
    for bm in grob:
        V = [v.co for v in bm.verts]; c = sum(V, Vector()) / len(V); a = [min(v[i] for v in V) for i in range(3)]; b = [max(v[i] for v in V) for i in range(3)]; fl = bm.calc_volume() / .25
        if fl > .85 and r.random() < .55 or fl > 1.9:
            Q = []; bm.normal_update(); Fs = [(f.normal.copy(), f.verts[0].co.copy()) for f in bm.faces]
            while len(Q) < (3 if fl < 1.2 else 4 + (r.random() < .5)):
                p = Vector((r.uniform(a[0], b[0]), r.uniform(a[1], b[1]), -.185 + r.uniform(-.05, .05)))
                if all(n.dot(p - q) < -.03 for n, q in Fs): Q.append(p)
            B += zerlegen(bm, Q)
        else: B.append(bm)
    g = [k_ for k_ in ('-z', '-x', '+x', '-y', '+y')]
    for bm in B:
        streifen = _streifen(bm); o = H._stueck(bm, m, k, {q: k for q in g}, 'wand', 1.); c = o['heim']; dr = min(c[0] - X0, X1 - c[0], c[1] - Y0, Y1 - c[1]); west = c[0] - X0 < .35; q = math.hypot(c[0] - SX, c[1] - SY)
        o['start'] = .24 + .70 * (min(q, 3.3) / 3.3) ** 1.25 + r.uniform(0, .34)
        if dr < .36: o['start'] = (-1. if r.random() < .80 else r.uniform(1.25, 1.7)) if not west else (r.uniform(1.15, 1.9) if 52.0 < c[1] < 54.6 or r.random() < .35 else -1.)
        if min(abs(c[0] - X0), abs(c[0] - X1)) < .5 and min(abs(c[1] - Y0), abs(c[1] - Y1)) < .5: o['start'] = -1.
        if o['start'] < 0:       # Randstücke bleiben hängen und neigen sich ins Loch: Achse am Rand, Winkel, Beginn
            nx = (c[0] - X0 < .5) - (X1 - c[0] < .5); ny = (c[1] - Y0 < .5) - (Y1 - c[1] < .5); o['achse'] = [X0 if nx > 0 else X1 if nx < 0 else c[0], Y0 if ny > 0 else Y1 if ny < 0 else c[1], -ny, nx]; o['neig'] = math.radians(r.uniform(3, 8) if nx and ny else r.uniform(4, 11) if west else r.uniform(8, 23)); o['ab'] = r.uniform(.35, 1.0)
        if streifen: o['rot'] = 1; [H.kind(o, s) for s in streifen]
    # Schachtdeckel auf dem Stück, das ihn ganz trägt
    o = min(H.teile, key=lambda o: math.hypot(o['heim'][0] - 19.35, o['heim'][1] - 53.75) - .5 * min(o.dimensions[0], o.dimensions[1])); x, y = o['heim'][0], o['heim'][1]; n = Netz('deckel'); g_ = farbe('#3b3d3e', .5, .6); n.dreh([(.33, 0), (.33, .010), (.285, .012), (.28, .006), (.272, .006), (.265, .012), (0, .012)], (x, y, ZO), g_, 30); [n.box((.05, .035, .006), (x + .19 * math.cos(a), y + .19 * math.sin(a), ZO + .014), farbe('#55595b', .5, .6), 0, (0, 0, a)) for a in np.arange(10) * TAU / 10]; [n.box((.05, .035, .006), (x + .09 * math.cos(a), y + .09 * math.sin(a), ZO + .014), farbe('#55595b', .5, .6), 0, (0, 0, a)) for a in np.arange(5) * TAU / 5]; H.kind(o, n)
    return H
def _streifen(bm):
    """Teile der roten Leitung, die zu diesem Stück gehören (Körper der Leitung am Stück abgeschnitten)"""
    out = []; bm.normal_update()
    for (a, b, mat_) in rote_leitung():
        q = bm_quader(a, b)
        for f in bm.faces:
            if abs(f.normal.z) > .7: continue
            e = [x for x in bmesh.ops.bisect_plane(q, geom=q.verts[:] + q.edges[:] + q.faces[:], dist=1e-6, plane_co=f.verts[0].co, plane_no=f.normal, clear_outer=True)['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
            if e: bmesh.ops.contextual_create(q, geom=e)
        if len(q.verts) > 3: bmesh.ops.recalc_face_normals(q, faces=q.faces); me = bpy.data.meshes.new('rot'); q.to_mesh(me); me.materials.append(mat_); me.update(); out.append(me)
        q.free()
    return out
def rote_leitung():
    """Querschnitt der roten Leitung in der Fahrbahn: [(Ecke, Ecke, Material), …]. Kommt aus leitungen.py, sobald es den Baustein gibt, sonst ein eigener Leuchtstreifen"""
    try: import leitungen; f = getattr(leitungen, 'strassenstueck', None)
    except ImportError: f = None
    if f: return f()
    return [((ROTX - ROTB / 2, Y0, ZO), (ROTX + ROTB / 2, Y1, ZO + .008), farbe('#8b9296', .35, .8)), ((ROTX - ROTB / 2 + .05, Y0, ZO + .008), (ROTX + ROTB / 2 - .05, Y1, ZO + .012), farbe('#c21f1f', .25, 0, 1.))]

# ====================================================================== Physik
def _senke(o, t):
    """Lage eines Stücks, solange die Fahrbahn nur einsackt: flache Schüssel, die Stücke kippen zur Mitte"""
    c = Vector(o['heim']); a = .26 * ss(0, .75, t) ** 1.4; d = Vector((c.x - SX, c.y - SY, 0)); q = d.length; R_ = 3.1
    if o['start'] < 0:
        x, y, ax, ay = o['achse']; w = o['neig'] * sprung(t - o['ab'], 1.1, .45); d = Quaternion(Vector((ax, ay, 0)).normalized(), w); p = Vector((x, y, ZO)); return p + d @ (c - p), d
    if q >= R_: return c, Quaternion()
    s = 1 - ss(0, R_, q); st = 6 * (q / R_) * (1 - q / R_) / R_; w = math.atan(a * st); ach = Vector((-d.y, d.x, 0)); return c + Vector((0, 0, -a * s)), Quaternion(ach.normalized(), -w) if q > .02 else Quaternion()
def rechnen(H, hart):
    """Sturz ausrechnen: Stücke sacken erst geführt ein, werden dann nacheinander losgelassen. Lagen [Bild, Stück, 7]"""
    fps = 50; S = bpy.context.scene; S.render.fps = fps; S.frame_start = 1; S.frame_end = BILDER; bpy.ops.rigidbody.world_add(); W = S.rigidbody_world; W.substeps_per_frame = 16; W.solver_iterations = 30; W.point_cache.frame_start = 1; W.point_cache.frame_end = BILDER; W.collection = bpy.data.collections.new('koerper'); weg = []
    def add(o, typ, form, reib=.75):
        W.collection.objects.link(o); q = o.rigid_body; q.type = typ; q.collision_shape = form; q.friction = reib; q.restitution = .04; q.use_margin = True; q.collision_margin = .004; return q
    for o in hart: add(o, 'PASSIVE', 'MESH')
    for a, b in (((X0 - 3, Y0 - 3, ZB - 2), (X1 + 3, Y1 + 3, ZB - .02)), ((X0 - 3, Y0 - 3, ZB - 1), (X0 - .01, Y1 + 3, ZO - .01)), ((X1 + .01, Y0 - 3, ZB - 1), (X1 + 3, Y1 + 3, ZO - .01)), ((X0 - 3, Y0 - 3, ZB - 1), (X1 + 3, Y0 - .01, ZO - .01)), ((X0 - 3, Y1 + .01, ZB - 1), (X1 + 3, Y1 + 3, ZO - .01))):
        b_ = box('phys', [q - p for p, q in zip(a, b)], [(p + q) / 2 for p, q in zip(a, b)], schicht()); add(b_, 'PASSIVE', 'BOX'); weg.append(b_)
    for o in H.teile:
        q = add(o, 'ACTIVE', 'CONVEX_HULL'); q.mass = o['kg']; q.linear_damping = .04; q.angular_damping = .18; o.scale = (.982, .982, .97); q.kinematic = True; q.keyframe_insert('kinematic', frame=1); o.rotation_mode = 'QUATERNION'
        fe = max(2, round(o['start'] * fps) + 1) if o['start'] >= 0 else BILDER
        for f in list(range(1, fe, 2)) + [fe]: p, d = _senke(o, (f - 1) / fps); o.location = p; o.rotation_quaternion = d; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        if o['start'] >= 0: q.kinematic = False; q.keyframe_insert('kinematic', frame=fe)
        for f, l, w in ((150, .04, .18), (185, .6, .7), (215, .97, .98)): q.linear_damping, q.angular_damping = l, w; q.keyframe_insert('linear_damping', frame=f); q.keyframe_insert('angular_damping', frame=f)
        for fc in _kurven(o): [setattr(k, 'interpolation', 'CONSTANT' if 'kinematic' in fc.data_path else 'LINEAR') for k in fc.keyframe_points]
    t0 = time.time(); X = np.zeros((BILDER, len(H.teile), 7), np.float32); N_ = [o.name for o in weg]
    for f in range(1, BILDER + 1):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(H.teile): p, d, _ = o.evaluated_get(dg).matrix_world.decompose(); X[f - 1, i, :3] = p; X[f - 1, i, 3:] = d
    for o in H.teile: o.animation_data_clear(); o.scale = (1, 1, 1)
    S.frame_set(1); bpy.ops.rigidbody.world_remove(); [bpy.data.objects.remove(bpy.data.objects[n]) for n in N_ if n in bpy.data.objects]; X[0, :, :3] = [o['heim'][:] for o in H.teile]; X[0, :, 3:] = (1, 0, 0, 0)
    v = np.linalg.norm(np.diff(X[:, :, :3], axis=0), axis=2) * fps; e = X[-1, :, :3]; print('Straße:', len(H.teile), 'Stücke,', round(time.time() - t0, 1), 's; schnellstes', round(float(v.max()), 1), 'm/s; am Ende noch', round(float(v[-1].max()), 3), 'm/s; höchster Punkt', round(float(X[:, :, 2].max()), 2), 'm; tiefster', round(float(e[:, 2].min()), 2), '; außerhalb', int(((e[:, 0] < X0 - .3) | (e[:, 0] > X1 + .3) | (e[:, 1] < Y0 - .3) | (e[:, 1] > Y1 + .3)).sum()), '; noch oben', int(((e[:, 2] > -.4) & np.array([o['start'] >= 0 for o in H.teile])).sum()), flush=True); return X
def abdruck(H, hart):
    h = hashlib.md5(); [h.update(np.round(np.array([v.co[:] for v in o.data.vertices]) + np.array(o['heim'][:]), 4).tobytes() + f"{o['start']:.4f}".encode()) for o in H.teile]; [h.update(np.round(np.array([v.co[:] for v in list(o.data.vertices)[::7]]), 3).tobytes()) for o in hart]; h.update(repr([c for c in _senke.__code__.co_consts if isinstance(c, (int, float))]).encode() + repr([[round(v, 4) for v in o.get('achse', ())] + [round(o.get('neig', 0), 4), round(o.get('ab', 0), 4)] for o in H.teile]).encode() + str(BILDER).encode() + b'v1'); return h.hexdigest()[:10]
def lagen(H, hart):
    n = f'lagen_strasse_{abdruck(H, hart)}'; X = vorrat.lagen(n)
    if X is None and not vorrat.RECHNEN: X = vorrat.aehnlich('lagen_strasse_', [o['heim'][:] for o in H.teile])
    if X is None: vorrat.nur_pc(n); X = rechnen(H, hart); np.savez_compressed(os.path.join(LAGER, n + '.npz'), x=X)
    return X

# ====================================================================== Wasser, Laterne, Schild
class Wasser:
    """Fontäne aus dem gebrochenen Rohr: viele Tropfen auf Wurfbahnen, ein Netz, allein von der Videozeit abhängig"""
    def __init__(s, n=9000, seed=8):
        r = np.random.default_rng(seed); u = np.linspace(.42, 5.4, 4000); d = np.array([s.druck(q) for q in u]) ** .6 * np.interp(u, (0, 3, 5.4), (1, .7, .4)); c = np.cumsum(d); s.t0 = np.interp(np.sort(r.random(n)), c / c[-1], u); k = np.array([s.druck(q) for q in s.t0]); ri = np.array((-.10, -.42, 1.)) + r.normal(size=(n, 3)) * (.115, .115, .06); fl = r.random(n) < .30; ri[fl] = np.array((0, -1., .10)) + r.normal(size=(int(fl.sum()), 3)) * (.24, .10, .22); ri /= np.linalg.norm(ri, axis=1)[:, None]
        s.v = ri * ((1.3 + 5.6 * k) * r.uniform(.80, 1.06, n))[:, None]; s.v[fl] *= .55; a = r.random(n) * TAU; q = .11 * r.random(n) ** .5; s.p = np.array(WASSER) + np.stack([q * np.cos(a), np.full(n, -.06), q * np.sin(a)], 1); s.g = .004 + .010 * r.random(n) ** 2.6; O = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); s.O = O; F = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
        me = bpy.data.meshes.new('tropfen'); me.from_pydata(np.zeros((n * 6, 3)).tolist(), [], (F[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3).tolist()); me.materials.append(tropfen_mat()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); s.me = me; s.o = link(bpy.data.objects.new('wasser', me)); s.o.hide_render = True; s.nr, s.nk = 18, 12; k_ = s.nk; st = bpy.data.meshes.new('strahl'); st.from_pydata(np.zeros((s.nr * k_, 3)).tolist(), [], [(j * k_ + i, j * k_ + (i + 1) % k_, (j + 1) * k_ + (i + 1) % k_, (j + 1) * k_ + i) for j in range(s.nr - 1) for i in range(k_)]); st.materials.append(tropfen_mat()); st.polygons.foreach_set('use_smooth', [True] * len(st.polygons)); s.st = st; s.so = link(bpy.data.objects.new('strahl', st)); s.so.hide_render = True
    @staticmethod
    def druck(u): return ss(.42, .70, u) * (1 - .90 * ss(1.0, 2.35, u)) * (1 - ss(4.2, 5.2, u))
    def pose(s, u):
        an = .42 < u < 6.4; s.o.hide_render = not an; s.so.hide_render = not an
        if not an: return
        t = u - s.t0; P = s.p + s.v * np.maximum(t, 0)[:, None]; P[:, 2] -= 4.905 * np.maximum(t, 0) ** 2; v = s.v.copy(); v[:, 2] -= 9.81 * np.maximum(t, 0); da = (t > 0) & (P[:, 2] > -1.66) & (P[:, 1] < Y1 - .1); vb = np.linalg.norm(v, axis=1)[:, None] + 1e-6; e = v / vb; a = np.cross(e, (.3, .2, 1.)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(e, a); g = (s.g * da)[:, None]; l = g * 1.1 + .013 * vb * da[:, None]
        V = np.stack([a * g * o[0] + b * g * o[1] + e * l * o[2] for o in s.O], 1) + np.where(da[:, None], P, (MX, MY, -1.74))[:, None]; s.me.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.me.update()
        # zusammenhängender Strahl: Wasser, das vor a Sekunden austrat
        A = np.linspace(0, .42, s.nr); e = np.array((-.10, -.42, 1.)); e /= np.linalg.norm(e); C = []; w = np.arange(s.nk) / s.nk * TAU
        for a in A: k = s.druck(u - a); q = .035 + .055 * min(1, k * 2.2) + .16 * a; q *= ss(0, .10, k) * (1 - .75 * ss(.16, .42, a)); p = np.array(WASSER) + (0, -.04, 0) + e * (1.3 + 5.6 * k) * .93 * a + (0, 0, -4.905 * a * a); ru = 1 + .28 * np.array([noise.noise(Vector((math.cos(x) * 1.3, math.sin(x) * 1.3, a * 9 - u * 7))) for x in w]); C.append(p + (np.cos(w) * q * ru)[:, None] * np.array((1., 0, .10)) + (np.sin(w) * q * ru)[:, None] * np.array((0, .92, .39)))
        s.st.vertices.foreach_set('co', np.concatenate(C).astype(np.float32).ravel()); s.st.update()
def sprung(u, f=.6, d=.22):
    """weicher Übergang 0 → 1 mit Nachschwingen (Feder), Anfang ohne Ruck"""
    if u <= 0: return 0.
    w = TAU * f; wd = w * math.sqrt(1 - d * d); return 1 - math.exp(-d * w * u) * (math.cos(wd * u) + d * w / wd * math.sin(wd * u))
class Mast:
    """etwas Senkrechtes am Rand, das zum Loch kippt; ein Stück Gehweg hebt sich mit. r = Richtung, in die die Spitze fällt"""
    def __init__(s, me, ort_, rz, winkel, t0, breite=1.0, f=.6, d=.2, r=(-1, -.2)):
        s.w, s.t0, s.f, s.d = winkel, t0, f, d; x, y = ort_; r = Vector((*r, 0)).normalized(); s.ach = Vector((-r.y, r.x, 0)); s.E = link(bpy.data.objects.new('mast', None)); s.E.location = (x, y, 0); s.E.rotation_mode = 'QUATERNION'; o = link(bpy.data.objects.new('mast', me)); o.parent = s.E; o.rotation_euler = (0, 0, rz)
        # Gehwegplatten im gleichen Raster wie der Gehweg, darunter ein Ballen Erde
        x0, y0 = round(x * 2) / 2 - breite / 2, round(y * 2) / 2 - breite / 2; s.B = link(bpy.data.objects.new('scholle', None)); s.B.location = (x, y, 0); s.B.rotation_mode = 'QUATERNION'; n = Netz('scholle'); weg = platten('#beb8ac', '#857f74', .5, .5, .5, .85); k = round(breite / .5); [n.box((.494, .494, .075), (x0 + .25 + i * .5, y0 + .25 + j * .5, -.035), weg) for i in range(k) for j in range(k)]; n.box((breite * .94, breite * .94, .40), (x0 + breite / 2, y0 + breite / 2, -.272), schicht()); q = fest(n); q.parent = s.B; q.location = (-x, -y, 0)
    def pose(s, tau): a = s.w * (lambda q, k: q + (1 - q) * k)(sprung(tau - s.t0, s.f, s.d), ss(TE - 1.2, TE, tau)); s.E.rotation_quaternion = Quaternion(s.ach, a); s.B.rotation_quaternion = Quaternion(s.ach, a * .62)
def schild_netz():
    """Mast mit Vorfahrtszeichen (gelbe Raute) und Straßenname"""
    n = Netz('schild'); g = farbe('#9aa1a5', .35, .8); n.zyl((0, 0, 0), (0, 0, 2.95), .032, g, 14); n.dreh([(.034, 2.95), (.036, 2.965), (0, 2.985)], (0, 0, 0), farbe('#3b3f42', .5), 14); n.dreh([(.09, 0), (.09, .02), (.045, .05), (.034, .05)], (0, 0, .004), g, 16)
    for h, m, t in ((.340, farbe('#f3f1ea', .35, 0, .4), 0.), (.315, farbe('#2a2d2f', .5), .0035), (.300, farbe('#f3f1ea', .35, 0, .4), .007), (.205, farbe('#eebc1f', .35, 0, .5), .0105)): n.box((2 * h, .016 if t == 0 else .004, 2 * h), (0, -.052 - t - (.006 if t else 0), 2.40), m, .004 if t == 0 else 0, (0, math.pi / 4, 0))
    [n.box((.10, .05, .03), (0, -.025, z), g, .006) for z in (2.22, 2.58, 1.72)]; n.box((1.26, .022, .24), (0, -.058, 1.72), farbe('#e9ebec', .35, .3), .006); return n.netz()

# ====================================================================== Baustein
wagen_ort = muellwagen.wagen_ort
class Teil:
    def __init__(s, S):
        s.frei(S); s.hart = schacht(); leitungsreste(); H = s.H = platten_bauen(); X = s.X = lagen(H, s.hart); s.tau = None; s.W = muellwagen.Muellwagen(); s.wasser = Wasser(); s.pfuetze = flaeche(X0 + .02, X1 - .02, Y0 + .02, Y1 - .02, -.01, 0., schlamm());
        r = random.Random(21); D_ = s.D = Staub(H, X, anzahl=1, ton='#b7aa96', kraft=.30, gr=1.); alt = D_.P[0][0].data if D_.P else None; [bpy.data.objects.remove(p[0]) for p in D_.P]; D_.P = []; on = [i for i, o in enumerate(H.teile) if o['start'] >= 0]
        me = alt or bpy.data.meshes.get('puff')
        for j in range(96):
            i = r.choice(on); q = Vector(H.teile[i]['heim']); a = Vector((q.x - MX, q.y - MY, 0)); a = a.normalized() if a.length > .3 else Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)); a = (a + Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), 0))) * r.uniform(.3, 1.9); o = link(bpy.data.objects.new('puff', me)); o.visible_shadow = False; D_.P.append((o, (H.teile[i]['start'] + r.uniform(.18, .75)) * 50, Vector((q.x, q.y, r.uniform(-1.5, -.9))), a, r.uniform(.45, 1.0), r.random() * TAU, r.uniform(1.0, 2.1)))
        Y = X.copy(); Y[:, :, 2] -= ZB + .05; s.K = Kruemel(H, Y, n=5200, mats=[farbe('#3c3e41', .95), farbe('#57585a', .95), farbe('#9a9384', .95), farbe('#86684a', .95)], seed=9); s.K.o.location.z = ZB + .05; s.K.v[:, :2] *= .7
        # zweite Sorte: Krümel, die über den Rand springen und auf der Fahrbahn liegen bleiben
        Y = X.copy(); Y[:, :, 2] -= ZO; K = s.K2 = Kruemel(H, Y, n=5200, mats=[farbe('#4a4b4d', .95), farbe('#6a675f', .95), farbe('#9a9384', .95)], seed=4); K.o.location.z = ZO; g_ = np.random.default_rng(6); a = np.arctan2(K.p[:, 1] - MY, K.p[:, 0] - MX) + g_.normal(size=5200) * .5; w = g_.uniform(.5, 2.6, 5200); K.v = np.stack([np.cos(a) * w, np.sin(a) * w, g_.uniform(.8, 2.6, 5200)], 1); K.p[:, 2] = -.02; K.g *= .55; fl = (K.v[:, 2] + np.sqrt(K.v[:, 2] ** 2 + 19.62 * .02)) / 9.81; e = K.p[:, :2] + K.v[:, :2] * (fl + .35)[:, None]; m_ = .06; weg = (e[:, 0] > X0 - m_) & (e[:, 0] < X1 + m_) & (e[:, 1] > Y0 - m_) & (e[:, 1] < Y1 + m_) | (e[:, 0] < 15.8) & (e[:, 1] < 55); weg |= (np.minimum(np.abs(K.p[:, 0] - X0), np.abs(K.p[:, 0] - X1)) > .9) & (np.minimum(np.abs(K.p[:, 1] - Y0), np.abs(K.p[:, 1] - Y1)) > .9); K.t0 = np.where(weg, 1e6, K.t0 * .6 + .38)
        # Gischt um die Fontäne
        G_i = s.G = Staub(H, X, anzahl=1, ton='#eef4f6', kraft=.55, seed=2); pu = G_i.P[0][0].data; [bpy.data.objects.remove(p[0]) for p in G_i.P]; G_i.P = []
        for j in range(46): u0 = .70 + 1.7 * (j / 46) ** 1.2; k = Wasser.druck(u0); h = r.uniform(.2, .95) * (1.3 + 5.6 * k) ** 2 / 19.62 * min(1., .15 + (u0 - .70) / .5); o = link(bpy.data.objects.new('gischt', pu)); o.visible_shadow = False; G_i.P.append((o, u0 * 50, Vector((WASSER[0] - .06 * h + r.uniform(-.12, .12), WASSER[1] - .30 * h - .1 + r.uniform(-.12, .12), WASSER[2] + h - .2)), Vector((r.uniform(-.5, .3), r.uniform(-.9, -.1), -.9)), r.uniform(.20, .38) * (.5 + k), r.random() * TAU, r.uniform(.55, 1.0)))
        s.M = [Mast(laterne(S), LATERNE, math.radians(-38), math.radians(15.), 1.40, 1., .50, .32)]; sn = schild_netz(); setort(sn); m = Mast(sn, SCHILD, math.radians(-16), math.radians(12.), 1.75, 1., .85, .26, (-1, -.6)); s.M.append(m); o = link(bpy.data.objects.new('name', Flaeche('x', -.069, -1).feld(-.61, .61, 1.612, 1.828, .001, bildmat('strassenname', schriftbild('Hauptstraße', 1.22, .216, '#1f4f8a', '#ffffff', 'font_IT600.ttf', .74, 420, '#ffffff'), .35, .5)))); o.parent = m.E; o.rotation_euler = (0, 0, math.radians(-16))
        # zwei Tonnen warten am Straßenrand
        t_ = tonne_netz('#4b545a', '#3c444a'); setort(t_); [kopie(t_, (x, 51.15, 0), math.pi + a, name='tonne') for x, a in ((2.55, .06), (3.35, -.09))]
    def frei(s, S):
        """was dem Müllwagen im Weg steht oder ihn verdeckt, bleibt ausgeblendet, bis stadt.py und g_krankenhaus.py es weglassen: das parkende Auto auf seiner Spur, die Fußgängerin auf dem Zebrastreifen, drei Bäume im Vordergrund"""
        for o in bpy.data.objects:
            if o.name.startswith('baum') and 46 < o.location.y < 49 and -8.5 < o.location.x < 13: o.hide_render = True
        for o in S.obj.get('krankenhaus', ()):
            x, y = o.location.x, o.location.y
            if o.name.startswith('kran:laterne') and abs(x - 8.4) < .1 and y < -12: o.hide_render = True      # stünde genau vor dem Müllwagen
            if o.parent is S.E['krankenhaus'] and ((':auto' in o.name and abs(x - 4.6) < .1 and abs(y + 10.9) < .1) or (':kh_person' in o.name and abs(x + 1.9) < .1 and abs(y + 9.6) < .1)): o.hide_render = True
    def pose(s, t, cam):
        s.W.pose(t); tau = KARTE(t); u = t - zeit.STRASSE; rueck = KARTE.rueckwaerts(t)
        if tau != s.tau:
            s.tau = tau; stellen(s.H, s.X, tau * 50); [m.pose(tau) for m in s.M]; s.pfuetze.location.z = lerp(-1.80, -1.605, ss(.7, TE, tau))
        s.wasser.pose(u - WV if not rueck else -1.)
        if rueck: s.K.pose(tau * 50); s.K2.pose(tau * 50); s.D.pose(-1e3, cam); s.G.pose(-1e3, cam)
        else: s.K.pose(max(u, 0.) * 50); s.K2.pose(max(u, 0.) * 50); s.D.pose(u * 50, cam); s.G.pose((u - WV) * 50, cam)
def laterne(S): return S._laterne()
