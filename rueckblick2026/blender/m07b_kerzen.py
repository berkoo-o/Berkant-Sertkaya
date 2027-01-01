"""Juli, zweite Szene: stilles Gedenken. Am Rand einer Berliner Straße stehen in der Abenddämmerung brennende Kerzen zwischen niedergelegten Blumen, davor liegt ein schmales Regenbogenband.
Alles ist in echten Metern gebaut und hängt an einem Leerobjekt mit dem Maßstab SM (0,6 Einheiten je m). Der unscharfe Hintergrund (Straße, Baumstamm, Beine stehender Menschen) besteht aus zwei
Bildern mit echter Blendenunschärfe (m07b_fern.exr, m07b_leute.exr, gebacken mit m07b_platten.py); sie stehen perspektivisch richtig hinter dem Bordstein.
Schärfentiefe im Vordergrund macht die Kamera des Videos: m.fokus(t) = Schärfepunkt (Fachkoordinaten), m.blende = Blendenzahl bei Linse 43,5."""
from rb import *
from netzbau import *
from stoffe import rech
N_ = 'm07b_'; SM = .6; YF, YL = 1.955, 1.885; BREIT = W / SM

# ---------- Stoffe ----------
def _oi(nt, was='Color'): o = nt.nodes.new('ShaderNodeObjectInfo'); return o.outputs[was]
def _flacker(nt): s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(_oi(nt), s.inputs[0]); return s.outputs[0]       # Helligkeit der Flamme steckt im Rotwert der Objektfarbe
def _xyz(nt, v=None): s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v or _map(nt, (1, 1, 1)), s.inputs[0]); return s.outputs
def _insel(nt): return nt.nodes.new('ShaderNodeNewGeometry').outputs['Random Per Island']
def _aus(nt): return next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
def _durch(nt, b, k, anteil, normale=None):
    """mischt Durchscheinen dazu (Blütenblatt, Papier)"""
    t = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(k, t.inputs[0]); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = anteil; nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], _aus(nt).inputs[0])
    if normale is not None: nt.links.new(normale, t.inputs['Normal'])
def wachs(name, c, st=1.):
    """Wachs, das unter der Flamme durchscheint: der Ursprung des Netzes liegt am Docht, das Leuchten fällt nach unten ab"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); z = _xyz(nt, o)[2]; k = _mal(nt, _misch(nt, _rau(nt, o, 14, 4, .3, .7), c, tuple(x * .86 for x in srgb(c)[:3]) + (1,)), _rau(nt, _map(nt, (1, 1, .12)), 60, 3, .35, .7, .94, 1.03)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .40; b.inputs['Specular IOR Level'].default_value = .45; b.inputs['Coat Weight'].default_value = .15; b.inputs['Coat Roughness'].default_value = .25
        g = rech(nt, 'POWER', _bereich(nt, z, -.075, .004), 2.2); L.new(_mal(nt, _misch(nt, g, '#ff6a14', '#ffc070'), rech(nt, 'MULTIPLY', g, _flacker(nt))), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = st
        L.new(_bump(nt, _rau(nt, o, 45, 4, .3, .7), .18, .002), b.inputs['Normal'])
    return G_(N_ + name, f)
def glas(name, farbe=(.93, .95, .94), streu=0., streufarbe=(1, 1, 1), rau=.03, spiegel=.05):
    """dünne Wand ohne Brechung: Licht geht gerade durch (und wird gefärbt), ein Teil streut, Spiegelung nach Blickwinkel"""
    m = bpy.data.materials.get(N_ + name)
    if m: return m
    m = bpy.data.materials.new(N_ + name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); a = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*farbe, 1); letzter = t
    if streu:
        d = N.new('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value = (*streufarbe, 1); e = N.new('ShaderNodeBsdfDiffuse'); e.inputs[0].default_value = (*(x * .6 for x in streufarbe), 1); q = N.new('ShaderNodeMixShader'); q.inputs[0].default_value = .35; L.new(d.outputs[0], q.inputs[1]); L.new(e.outputs[0], q.inputs[2]); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = streu; L.new(t.outputs[0], x.inputs[1]); L.new(q.outputs[0], x.inputs[2]); letzter = x
    g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rau; w = N.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; k = rech(nt, 'MULTIPLY_ADD', rech(nt, 'POWER', w.outputs['Facing'], 2.4), .80, spiegel); x = N.new('ShaderNodeMixShader'); L.new(k, x.inputs[0]); L.new(letzter.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], a.inputs[0]); return m
def flamme_mat(hoch):
    """Kerzenflamme: unten bläulich und durchsichtig, dunkler Kern am Docht, darüber gelbweiß, zum Rand und zur Spitze orange und weich auslaufend"""
    m = bpy.data.materials.new(N_ + 'flamme'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); a = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); x = N.new('ShaderNodeMixShader'); u = rech(nt, 'DIVIDE', _xyz(nt)[2], hoch)
    def rampe(S, v):
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'; q = r.color_ramp.elements
        while len(q) < len(S): q.new(.5)
        for i, (p, f) in enumerate(S): q[i].position = p; q[i].color = srgb(f) if isinstance(f, str) else (f, f, f, 1)
        L.new(v, r.inputs[0]); return r.outputs[0]
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; rand = lw.outputs['Facing']; kern = _misch(nt, _bereich(nt, rand, .15, .95), rampe([(0, '#5a78ff'), (.10, '#c86a3a'), (.26, '#ff9a3c'), (.48, '#ffdc9a'), (.78, '#ffd080'), (1, '#ff9a3c')], u), '#ff7a1c')
    st = N.new('ShaderNodeSeparateColor'); L.new(rampe([(0, .10), (.12, .18), (.24, .42), (.42, 1.), (.80, 1.), (1, .55)], u), st.inputs[0]); L.new(_mal(nt, kern, rech(nt, 'MULTIPLY', st.outputs[0], _flacker(nt))), e.inputs[0]); e.inputs[1].default_value = 11.
    al = N.new('ShaderNodeSeparateColor'); L.new(rampe([(0, .10), (.14, .45), (.32, .92), (.80, 1.), (1, .60)], u), al.inputs[0]); L.new(rech(nt, 'MULTIPLY', al.outputs[0], _bereich(nt, rand, .98, .45)), x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], a.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def hof_mat(st):
    """weicher Lichthof um die Flamme (addiert Licht)"""
    m = bpy.data.materials.new(N_ + 'hof'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); a = N.new('ShaderNodeAddShader'); v = N.new('ShaderNodeVectorMath'); v.operation = 'LENGTH'; L.new(_map(nt, (1, 1, 1)), v.inputs[0])
    k = rech(nt, 'POWER', _bereich(nt, v.outputs['Value'], 1., 0.), 2.6); L.new(_mal(nt, _misch(nt, k, '#ff6a18', '#ffb060'), rech(nt, 'MULTIPLY', k, _flacker(nt))), e.inputs[0]); e.inputs[1].default_value = st; L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def licht_mat(st):
    m = bpy.data.materials.new(N_ + 'lichtquelle'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); L.new(_mal(nt, _misch(nt, 0., '#ffb860', '#ffb860'), _flacker(nt)), e.inputs[0]); e.inputs[1].default_value = st; L.new(e.outputs[0], o.inputs[0]); return m
def bild_mat(name, datei, st, frei=False):
    """gebackenes Bild (lineare Farben) als leuchtende Fläche; frei = mit Freistellung"""
    m = bpy.data.materials.new(N_ + name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{D}/{datei}', check_existing=True); i.extension = 'MIRROR' if frei else 'EXTEND'; s = _xyz(nt); c = N.new('ShaderNodeCombineXYZ')
    L.new(rech(nt, 'MULTIPLY_ADD', s[0], 1 / BREIT, .5), c.inputs[0]); L.new(rech(nt, 'DIVIDE', s[2], BREIT), c.inputs[1]); L.new(c.outputs[0], i.inputs[0]); L.new(i.outputs[0], e.inputs[0]); e.inputs[1].default_value = st; m.cycles.emission_sampling = 'NONE'
    if frei: t = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(i.outputs[1], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    else: L.new(e.outputs[0], o.inputs[0])
    return m
STAMM = (H - .004) / SM                                 # Höhe (m), bis zu der der Baumstamm im Vordergrundbild reicht
def rundum(m, sz):
    """setzt das Straßenbild oben und seitlich bis an die Fachwände fort, nur für die Kamera sichtbar (Licht und Spiegelungen kommen weiter von der Hülle). Jeder Punkt der Wände wird vom Standort der
    Kamera auf die Bildebene geworfen; außerhalb des Bildes läuft es entlang der Fluchtstrahlen gespiegelt zurück und wird dunkler, dadurch gehen Dachkanten und Himmel ohne Knick weiter"""
    yk, zk = -.42, .31; b, y1, o, ru = BREIT / 2, YF + .001, H / SM - .004, .20; b0 = b - .004; a = np.linspace(0, math.pi / 2, 16); g = np.linspace(.004, y1 - ru, 60, False)
    P = np.concatenate([np.stack([np.full(60, -b0), g], 1), np.stack([-b0 + ru - ru * np.cos(a), y1 - ru + ru * np.sin(a)], 1), np.stack([np.linspace(-b0 + ru, b0 - ru, 62)[1:-1], np.full(60, y1)], 1), np.stack([b0 - ru + ru * np.sin(a), y1 - ru + ru * np.cos(a)], 1), np.stack([np.full(60, b0), g[::-1]], 1)]); Z = np.linspace(.0, o, 100)
    V = [(x, y, z) for x, y in P for z in Z]; F = gitter(len(P) - 1, 99); k = len(V); X, Y = np.linspace(-b0, b0, 81), np.linspace(.004, y1, 81); V += [(x, y, o) for x in X for y in Y]; F = [tuple(f) for f in F] + [tuple(k + i for i in f) for f in gitter(80, 80)]; V = np.array(V)
    q = (YF - yk) / (V[:, 1] - yk); dx, dz = V[:, 0] * q, (V[:, 2] - zk) * q; rand = np.minimum(b / np.maximum(np.abs(dx), 1e-9), np.where(dz > 0, (BREIT - zk) / np.maximum(dz, 1e-9), zk / np.maximum(-dz, 1e-9))); l = np.maximum(-np.log(rand), 0.); s = np.where(l > 0, rand * np.exp(-.55 * np.tanh(l / .55)), 1.)
    U = np.stack([dx * s / BREIT + .5, (zk + dz * s) / BREIT], 1).clip(.001, .999); me = bpy.data.meshes.new(N_ + 'rundum'); me.from_pydata([tuple(v) for v in V], [], F); uv = me.uv_layers.new(name='UVMap'); i = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', i); uv.data.foreach_set('uv', U[i].astype(np.float32).ravel()); c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); h = np.exp(-(.85 + 1.5 * np.abs(dx) / (np.abs(dx) + np.abs(dz) + 1e-9)) * l)
    d = np.maximum(YL - V[:, 1], 0.); an = (np.arange(len(V)) >= k) & (V[:, 1] < YL + .03); c.data.foreach_set('color', np.stack([h, np.exp(-.6 * d), 7. * (1 - np.exp(-4. * l)), h * 0 + 1], 1).astype(np.float32).ravel()); z2 = 2 * BREIT - STAMM; uv = me.uv_layers.new(name='stamm'); uv.data.foreach_set('uv', np.stack([np.where(an, V[:, 0] / BREIT + .5, .001), (z2 - .235 + np.abs(d % .47 - .235)) / BREIT], 1)[i].astype(np.float32).ravel())      # an der Decke läuft der Baumstamm weiter und verliert sich im Dunkeln
    t = bpy.data.materials.new(N_ + 'rundum'); t.use_nodes = True; nt = t.node_tree; N, L = nt.nodes, nt.links; N.clear(); u = N.new('ShaderNodeUVMap'); u.uv_map = 'UVMap'; j = N.new('ShaderNodeTexImage'); j.image = bpy.data.images.load(f'{D}/m07b_fern.exr', check_existing=True); j.extension = 'EXTEND'; w = N.new('ShaderNodeVertexColor'); w.layer_name = 'Col'; w_ = N.new('ShaderNodeSeparateColor'); L.new(w.outputs[0], w_.inputs[0]); u2 = N.new('ShaderNodeUVMap'); u2.uv_map = 'stamm'; j2 = N.new('ShaderNodeTexImage'); j2.image = bpy.data.images.load(f'{D}/m07b_leute.exr', check_existing=True); L.new(u2.outputs[0], j2.inputs[0]); rot = N.new('ShaderNodeSeparateColor'); L.new(j.outputs[0], rot.inputs[0]); e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = 1.; L.new(u.outputs[0], j.inputs[0]); L.new(_misch(nt, j2.outputs[1], _mal(nt, j.outputs[0], rech(nt, 'DIVIDE', w_.outputs[0], rech(nt, 'MULTIPLY_ADD', rot.outputs[0], w_.outputs[2], 1.))), _mal(nt, j2.outputs[0], w_.outputs[1])), e.inputs[0]); L.new(e.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0]); t.cycles.emission_sampling = 'NONE'
    me.materials.append(m.glut(t)); me.update(); ob = m.an(link(bpy.data.objects.new(N_ + 'rundum', me)), eltern=sz); ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = False
def bluete(name, innen, aussen, r0, r1, durch=.35, streu=.10, rau=.55):
    """Blütenblatt: Farbe vom Ansatz (r0) zur Spitze (r1), jedes Blatt etwas anders, Gegenlicht scheint durch"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 0)); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'LENGTH'; L.new(o, v.inputs[0]); k = _misch(nt, _bereich(nt, v.outputs['Value'], r0, r1), innen, aussen); k = _mal(nt, k, rech(nt, 'MULTIPLY_ADD', _insel(nt), streu * 2, 1 - streu)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rau; b.inputs['Specular IOR Level'].default_value = .3; b.inputs['Sheen Weight'].default_value = .15
        L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 420, 3, .3, .7), .12, .0006), b.inputs['Normal']); _durch(nt, b, k, durch)
    return G_(N_ + name, f)
def gruen(name, c1, c2, durch=.25):
    def f(nt, b): L = nt.links; k = _misch(nt, _insel(nt), c1, c2); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45; b.inputs['Specular IOR Level'].default_value = .4; _durch(nt, b, k, durch)
    return G_(N_ + name, f)
def papier(name, c, durch=.30, knitter=.5):
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _mal(nt, _misch(nt, _rau(nt, o, 9, 4, .3, .7), c, tuple(x * .84 for x in srgb(c)[:3]) + (1,)), _rau(nt, o, 260, 3, .3, .7, .94, 1.04)); L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .72; b.inputs['Specular IOR Level'].default_value = .3
        v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'F1'; v.inputs['Scale'].default_value = 34; q = nt.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 9; L.new(o, q.inputs['Vector']); L.new(_misch(nt, .12, o, q.outputs['Color']), v.inputs['Vector']); n = _bump(nt, v.outputs['Distance'], knitter, .006, _bump(nt, _rau(nt, o, 22, 5, .3, .7), knitter * .7, .004)); L.new(n, b.inputs['Normal']); _durch(nt, b, k, durch, n)
    return G_(N_ + name, f)
def granit(name, c, hell=1., rau=.52):
    """Gehwegplatte: gesprenkelter Stein mit Flecken, jede Platte etwas anders, matter Glanz von vielen Schritten"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); g = srgb(c)[:3]; t = lambda q: tuple(min(1., x * q * hell) for x in g) + (1,); k = _misch(nt, _rau(nt, o, 260, 3, .42, .62), t(.52), t(1.15)); k = _misch(nt, _rau(nt, o, 150, 2, .60, .70), k, t(1.75)); k = _misch(nt, _rau(nt, o, 190, 2, .66, .72), k, t(.18)); k = _mal(nt, k, _rau(nt, o, 3.2, 6, .3, .7, .66, 1.12)); k = _mal(nt, k, rech(nt, 'MULTIPLY_ADD', _insel(nt), .34, .82)); L.new(k, b.inputs['Base Color'])
        L.new(_rau(nt, o, 7, 5, .3, .7, rau - .14, rau + .16), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5; L.new(_bump(nt, _rau(nt, o, 210, 4, .3, .7), .35, .0016, _bump(nt, _rau(nt, o, 18, 5, .3, .7), .35, .005)), b.inputs['Normal'])
    return G_(N_ + name, f)
def band_mat():
    """Satinband mit sechs Farbstreifen (Lage quer zum Band im UV-Wert v)"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; u = N.new('ShaderNodeUVMap'); s = _xyz(nt, u.outputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; F = ['#c4161f', '#e56a10', '#ecc21c', '#1c7a35', '#1c4a9c', '#5c2480']
        while len(e) < 6: e.new(.5)
        for i, c in enumerate(F): e[i].position = i / 6; e[i].color = srgb(c)
        L.new(s[1], r.inputs[0]); k = r.outputs[0]; L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .34; b.inputs['Specular IOR Level'].default_value = .5; b.inputs['Sheen Weight'].default_value = .3; w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 1.; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (420, 0, 0); L.new(u.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], w.inputs['Vector']); L.new(_bump(nt, w.outputs[1], .10, .0004), b.inputs['Normal']); _durch(nt, b, k, .18)
    return G_(N_ + 'band', f)

# ---------- Blüten (Kopf blickt nach +z, Ansatz im Ursprung) ----------
def gitter(n, k): return [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n) for i in range(k)]
def blatt(L, B, n=6, k=2, heben=.2, fallen=.3, rinne=.35, spitz=.75, dreh=0.):
    """einzelnes Blatt längs +x: L lang, B halbe Breite; hebt sich, fällt zur Spitze, Rinne in der Mitte"""
    u = np.linspace(0, 1, n + 1)[:, None]; v = np.linspace(-1, 1, k + 1)[None]; b = B * np.sin(math.pi * np.clip(u * .96 + .04, 0, 1) ** spitz) ** .8; b[-1] = B * .05; t = dreh * u * v; return np.stack([(L * u + 0 * v).ravel(), (b * v).ravel(), (L * (heben * u - fallen * u * u) + b * rinne * v * v + b * t).ravel()], 1), gitter(n, k)
def sonnenblume(seed, M_):
    r = np.random.default_rng(seed); n = Netz(N_ + f'sonne{seed}')
    for ring, (zahl, r0, L, z, he) in enumerate(((21, .024, .043, .002, .10), (19, .023, .040, .005, .32), (13, .022, .031, .008, .62))):
        for i in range(zahl): V, F = blatt(L * (.86 + .28 * r.random()), .0082 * (.85 + .3 * r.random()), 7, 2, he + .22 * r.random() - .1, .34 + .3 * r.random(), .30, .80, .4 * r.normal()); n.X = lage((0, 0, z), (0, 0, TAU * (i + .5 * ring) / zahl + .07 * r.normal())) @ lage((r0, 0, 0)); n.add(V, F, M_['gelb'], True)
    n.X = Matrix(); n.dreh([(.0, .0105), (.010, .0110), (.019, .0125), (.026, .0095), (.0285, .004), (.024, .0)], (0, 0, 0), M_['kern'], 28)
    for i in range(300):
        q = .0275 * math.sqrt((i + .5) / 300); a = i * 2.39996; z = .0105 + .002 * math.sin(math.pi * min(1, q / .025)) - (0 if q < .022 else (q - .022) * .6); h = .0010 + .0024 * (q / .0275) ** 2; d = .0010 + .0006 * q / .0275; x, y = q * math.cos(a), q * math.sin(a); n.add([(x + d * math.cos(a + w), y + d * math.sin(a + w), z) for w in (0, TAU / 4, TAU / 2, TAU * .75)] + [(x * 1.03, y * 1.03, z + h)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M_['kern'] if q < .017 else M_['samen'])
    for i in range(16): V, F = blatt(.040, .0085, 4, 2, -.12, .2, .2, .6); n.X = lage((0, 0, -.002), (0, 0, TAU * i / 16 + .1 * r.normal())) @ lage((.010, 0, 0)); n.add(V, F, M_['blatt'], True)
    n.X = Matrix(); n.dreh([(.0, -.016), (.008, -.013), (.022, -.004), (.024, .001)], (0, 0, 0), M_['blatt'], 14); return n.netz()
def rose(seed, M_, N=27):
    """gefüllte Rose: Blätter im goldenen Winkel, innen eng gewickelt, außen offen mit umgeschlagenem Rand"""
    r = np.random.default_rng(seed); n = Netz(N_ + f'rose{seed}'); K = 7; Q = 6; u = np.linspace(0, 1, K + 1)[:, None]; v = np.linspace(-1, 1, Q + 1)[None]
    for k in range(N):
        p = k / (N - 1); a0 = k * 2.39996 + .15 * r.normal(); R = .0035 + .0225 * p ** .9; ha = 1.45 - .72 * p; h = .031 - .005 * p + .0015 * r.normal(); c = np.clip((u - .66) / .34, 0, 1) ** 2
        rho = R * (.28 + .72 * np.sin(np.clip(u * 1.2, 0, 1) * math.pi / 2)) * (1 - .5 * (1 - p) ** 3 * u * u) + .011 * p ** 2.2 * u ** 1.6 + c * .0065 * p + .0011 * v * (1 - .4 * p) + .0006 * np.sin(5 * v + k) * u; z = h * u * (1 - .30 * p ** 2 * u) - c * .0075 * p * (1 + .3 * r.random()) - .0055 * p * u * np.abs(v) ** 2.6 + .0045 * (1 - p); a = a0 + v * ha * (.55 + .45 * np.sin(np.clip(u * 1.3, 0, 1) * math.pi / 2)) * (1 - .10 * u)
        n.add(np.stack([(rho * np.cos(a)).ravel(), (rho * np.sin(a)).ravel(), (z + 0 * v).ravel()], 1), gitter(K, Q), M_['weiss'], True)
    for i in range(5): V, F = blatt(.024, .0045, 4, 2, -.25, .45, .2, .5); n.X = lage((0, 0, .0), (0, 0, TAU * i / 5)) @ lage((.004, 0, 0)); n.add(V, F, M_['blatt'], True)
    n.X = Matrix(); n.dreh([(0, -.012), (.0045, -.010), (.0062, -.003), (.0050, .002)], (0, 0, 0), M_['blatt'], 10); return n.netz()
def margerite(seed, M_):
    r = np.random.default_rng(seed); n = Netz(N_ + f'marg{seed}')
    for i in range(22): V, F = blatt(.0185 * (.88 + .22 * r.random()), .0031, 4, 2, .08 + .22 * r.random(), .28, .25, .9); n.X = lage((0, 0, 0), (0, 0, TAU * i / 22 + .05 * r.normal())) @ lage((.0058, 0, .0006 * (i % 3))); n.add(V, F, M_['margerite'], True)
    n.X = Matrix(); n.dreh([(0, .0052), (.004, .0046), (.0068, .0020), (.0070, -.001)], (0, 0, 0), M_['dotter'], 16); n.dreh([(0, -.006), (.005, -.003), (.007, -.0005)], (0, 0, 0), M_['blatt'], 10); return n.netz()
def kornblume(seed, M_):
    r = np.random.default_rng(seed); n = Netz(N_ + f'korn{seed}')
    for i in range(34): in_ = i > 13; V, F = blatt((.010 if in_ else .017) * (.85 + .3 * r.random()), .0034 if not in_ else .0014, 3, 2, (1.1 if in_ else .45) + .3 * r.random(), .15, .7, 1.7, .5); n.X = lage((0, 0, .003), (0, 0, i * 2.39996)) @ lage((.0028, 0, 0)); n.add(V, F, M_['violett'] if in_ and i % 2 else M_['blau'], True)
    n.X = Matrix(); n.dreh([(0, -.010), (.0045, -.007), (.0052, -.001), (.0034, .004)], (0, 0, 0), M_['blatt'], 10); return n.netz()
def rispe(seed, M_):
    """violette Blütenrispe (Salbei, Lavendel), 7 cm lang"""
    r = np.random.default_rng(seed); n = Netz(N_ + f'rispe{seed}'); n.zug([(0, 0, -.03), (0, 0, .03), (.002, 0, .066)], .0009, M_['blatt'], 5)
    for i in range(46): t = i / 46; a = i * 2.39996; V, F = blatt(.0085 * (1.1 - .6 * t), .0026 * (1.1 - .5 * t), 3, 2, .9, .3, .6, 1.); n.X = lage((.002 * t, 0, .004 + .062 * t), (0, 0, a)); n.add(V, F, M_['violett'], True)
    n.X = Matrix(); return n.netz()
def schleier(seed, M_):
    """Schleierkraut: feine Stiele mit kleinen weißen Blüten"""
    r = np.random.default_rng(seed); n = Netz(N_ + f'schleier{seed}')
    for i in range(26):
        a, q = r.random() * TAU, .034 * math.sqrt(r.random()); p = np.array((q * math.cos(a), q * math.sin(a), .028 + .02 * r.random())); n.zug([(0, 0, -.03), p * (.3, .3, .5), p], .0004, M_['blatt'], 3, kappe=False)
        for j in range(6): V, F = blatt(.0032, .0014, 2, 2, .5, .3, .4, 1.); n.X = lage(tuple(p), (0, 0, TAU * j / 6 + a)); n.add(V, F, M_['margerite'], True)
        n.X = Matrix()
    return n.netz()
def laub(seed, M_):
    """Rosenlaub: fünf Blättchen an einem Stiel"""
    r = np.random.default_rng(seed); n = Netz(N_ + f'laub{seed}'); n.zug([(0, 0, -.05), (0, 0, 0), (.004, 0, .055)], .0011, M_['blatt'], 5)
    for z, a, s in ((.010, 1.2, .8), (.012, -1.2, .8), (.032, 1.0, 1.), (.034, -1.0, 1.), (.056, 0., 1.15)): V, F = blatt(.034 * s, .0125 * s, 6, 4, .15, .35, .35, .75); n.X = lage((.002, 0, z), (0, 0, a + .1 * r.normal())) @ lage((0, 0, 0), (0, -.75 if a else -1.25, 0)); n.add(V, F, M_['laub'], True)
    n.X = Matrix(); return n.netz()

# ---------- Kerzen (Ursprung = Docht am Wachsspiegel) ----------
def stumpen(seed, r, h, M_, wachs_):
    """Stumpenkerze: unregelmäßiger geschmolzener Rand, flüssiger Wachsspiegel, Tropfnasen, gebogener Docht; steht mit dem Fuß auf z = −h"""
    g = np.random.default_rng(seed); n = Netz(N_ + f'stumpen{seed}'); S_ = 56; a = np.arange(S_) / S_ * TAU; rand = .0045 + .0035 * np.sin(a + g.random() * 6) + .0016 * np.sin(3 * a + g.random() * 6) + .0008 * np.sin(7 * a + 1.); nasen = [(g.random() * TAU, .16 + .08 * g.random(), .02 + (h - .03) * (.25 + .6 * g.random())) for _ in range(5)]; V = []
    def aussen(z):
        q = np.full(S_, r)
        for a0, b, l in nasen: d = (a - a0 + math.pi) % TAU - math.pi; tief = np.clip((z + l) / .006, 0, 1); q = q + np.exp(-(d / b) ** 2 * 2.2) * (.0016 + .0014 * np.exp(-((z + l - .006) / .006) ** 2)) * tief
        return q
    Z = [-h, -h + .0015, -h + .004] + list(np.linspace(-h + .012, -.010, 12)); ringe = [(aussen(z) * (.965 if i == 0 else .99 if i == 1 else 1.), np.full(S_, z)) for i, z in enumerate(Z)] + [(aussen(0) * .998, rand - .003), (aussen(0) * .975, rand - .0006), (np.full(S_, r * .93), rand), (np.full(S_, r * .885), rand - .0012), (np.full(S_, r * .85), rand * .3 - .0004), (np.full(S_, r * .80), np.full(S_, -.0006)), (np.full(S_, r * .45), np.full(S_, -.0009)), (np.full(S_, .002), np.full(S_, -.0004))]
    for q, z in ringe: V.append(np.stack([q * np.cos(a), q * np.sin(a), z], 1))
    n.add(np.concatenate(V), [(k * S_ + i, k * S_ + (i + 1) % S_, (k + 1) * S_ + (i + 1) % S_, (k + 1) * S_ + i) for k in range(len(ringe) - 1) for i in range(S_)] + [tuple(range(S_))[::-1]], wachs_, True); docht(n, M_); return n.netz()
def docht(n, M_, h=.011): n.zug([(0, 0, -.001), (.0002, 0, h * .45), (.0010, -.0006, h * .8), (.0026, -.0010, h)], [.00085, .0008, .0008, .0006], M_['docht'], 6)
def fuellung(n, r, h, wachs_, M_): n.dreh([(r * .98, -h), (r, -h + .001), (r, .0016), (r * .97, .0010), (r * .90, -.0004), (r * .4, -.0008), (.0015, -.0004)], (0, 0, 0), wachs_, 40); docht(n, M_)
def grablicht(M_, stoff, wachs_, deckel=True, hoch=.112, r=.034, voll=.056, name='grab'):
    """Grablicht: geriffelter Becher, Fuß- und Randwulst, mit oder ohne goldenen Deckel; Boden bei −voll − 0,004"""
    n = Netz(N_ + name); z0 = -voll - .004; S_ = 96; a = np.arange(S_) / S_ * TAU; ri = 1 + .016 * np.cos(a * 24); P = [(r * .90, 0., 0), (r * .99, .003, 0), (r * 1.03, .007, 0), (r * .98, .012, 0), (r * .965, .016, 1), (r * .985, hoch * .5, 1), (r * 1.0, hoch - .014, 1), (r * 1.02, hoch - .010, 0), (r * 1.04, hoch - .005, 0), (r * 1.02, hoch, 0)]; V = [np.stack([q * (ri if k else 1.) * np.cos(a), q * (ri if k else 1.) * np.sin(a), np.full(S_, z0 + z)], 1) for q, z, k in P]
    n.add(np.concatenate(V), [(k * S_ + i, k * S_ + (i + 1) % S_, (k + 1) * S_ + (i + 1) % S_, (k + 1) * S_ + i) for k in range(len(P) - 1) for i in range(S_)], stoff, True); fuellung(n, r * .93, voll, wachs_, M_)
    if deckel:
        zt = z0 + hoch; n.dreh([(r * 1.075, -.006), (r * 1.085, -.004), (r * 1.085, .003), (r * 1.05, .006), (r * .92, .007), (r * .86, .014), (r * .62, .020), (r * .40, .022)], (0, 0, zt), M_['gold'], 48); n.dreh([(r * .52, .0225), (r * .54, .0265), (r * .40, .030), (r * .12, .032), (r * .11, .036), (r * .16, .039), (r * .10, .043), (0, .044)], (0, 0, zt), M_['gold'], 32)
        for i in range(10): n.X = lage((0, 0, zt + .0170), (0, 0, TAU * i / 10)) @ lage((r * .745, 0, 0), (0, math.radians(33), 0)); n.box((.0052, .0060, .0006), (0, 0, .0007), M_['loch'], .0002)
        n.X = Matrix()
    return n.netz()
def windlicht(M_, stoff, wachs_, r=.037, hoch=.088, voll=.034, name='wind'):
    """klares Glas mit dickem Boden und rundem Rand"""
    n = Netz(N_ + name); z0 = -voll - .006; n.dreh([(0, 0), (r * .86, 0), (r * .97, .003), (r, .010), (r * 1.01, hoch * .5), (r, hoch - .002), (r * .985, hoch)], (0, 0, z0), stoff, 56); n.zug([(r * .985 * math.cos(q), r * .985 * math.sin(q), z0 + hoch) for q in np.linspace(0, TAU, 57)[:-1]], .0011, glas('glasrand', (.80, .84, .84), 0., (1, 1, 1), .06, .30), 8, True); fuellung(n, r * .945, voll, wachs_, M_); return n.netz()
def teelicht(M_, wachs_):
    n = Netz(N_ + 'tee'); r, h = .0195, .0150; n.dreh([(r * .94, 0), (r * .97, .0006), (r, .002), (r * 1.0, h - .001), (r * 1.045, h), (r * 1.045, h + .0006), (r * .985, h + .0004), (r * .975, h - .002)], (0, 0, -h + .0025), M_['alu'], 40); n.dreh([(r * .975, -.0006), (r * .90, -.0010), (r * .3, -.0011), (.0015, -.0004)], (0, 0, 0), wachs_, 32); docht(n, M_, .0085); return n.netz()
FH = .034                                              # Höhe der Flamme im Netz
def flammen_netz(m):
    """vordere Hälfte eines Tropfens (eine einzige durchsichtige Schicht), Fuß im Ursprung"""
    V = []; K, S_ = 16, 14
    for k in range(K + 1):
        u = k / K; r = .0058 * (math.sin(math.pi / 2 * u / .30) ** .75 if u < .30 else math.cos(math.pi / 2 * (u - .30) / .70) ** 1.15 if u < 1 else 0.) + .00005; x0 = .0010 * math.sin(math.pi * u) - .0008 * u * u
        for i in range(S_ + 1): a = math.pi + math.pi * i / S_; V.append((x0 + r * math.cos(a), r * math.sin(a), FH * u))
    me = bpy.data.meshes.new(N_ + 'flamme'); me.from_pydata(V, [], gitter(K, S_)); me.polygons.foreach_set('use_smooth', [True] * (K * S_)); me.materials.append(m); me.update(); return me
def scheibe_netz(m, n=24): me = bpy.data.meshes.new(N_ + 'hof'); me.from_pydata([(math.cos(TAU * i / n), 0, math.sin(TAU * i / n)) for i in range(n)], [], [tuple(range(n))]); me.materials.append(m); me.update(); return me
def okta_netz(m, r=.0065): me = bpy.data.meshes.new(N_ + 'quelle'); me.from_pydata([(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r * 1.7), (0, 0, -r * 1.7)], [], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); me.materials.append(m); me.update(); return me

# Aufstellung: (Art, x, y, Größe) in m, y = Tiefe ab der Öffnung
KERZEN = [('s17', -.050, .735, 1.), ('rot', .074, .640, 1.), ('klar', -.048, .575, 1.), ('s12', .022, .830, 1.), ('tee', .020, .545, 1.), ('tee', .128, .575, 1.), ('tee', -.108, .640, 1.), ('s21', .108, .865, 1.), ('klar', .180, .800, .92), ('tee', .062, .735, 1.),
    ('rot2', -.130, .905, 1.), ('s08', -.050, .935, 1.), ('milch', .186, .985, 1.), ('s24', -.175, 1.120, 1.), ('klar', -.080, 1.190, 1.), ('s12b', .215, 1.120, 1.), ('rot', .165, 1.270, 1.), ('s17b', -.245, 1.300, 1.), ('s08', -.150, 1.340, .95), ('s21b', -.010, 1.520, 1.), ('rot2', -.120, 1.500, 1.), ('klar', .245, 1.400, 1.), ('s12', .190, 1.560, 1.), ('s17', .330, 1.520, 1.), ('milch', -.280, 1.560, 1.), ('s08', .060, 1.640, 1.)]

def strauss(m, sz, netze, M_, name, x, y, winkel, papier_, koepfe, R=.072, gruenzeug=9, weite=.098, streu=0.):
    """liegender Strauß in Papier: Achse längs +x vom Stielende zu den Blüten; gibt (Papier-Objekt, zwei Verformungen) zurück"""
    rng = np.random.default_rng(sum(map(ord, name))); e = m.an(empty(N_ + name, (x, y, 0)), eltern=sz); e.rotation_euler = (0, 0, winkel); K, S_ = 20, 60; L = .345; ph = rng.random(6) * TAU; zc = lambda s: .82 * rho(s) + .003
    def rho(s): return .017 + .011 * math.exp(-((s) / .13) ** 2) + (weite - .017) * max(0., (s - .24) / .76) ** .85 if s > .24 else .017 + .011 * math.exp(-(s / .13) ** 2)
    def huelle_(d1=0., d2=0.):
        V = []
        for k in range(K + 1):
            s = k / K; q = max(0., (s - .24) / .76)
            for i in range(S_ + 1):
                a = -2.2 + TAU * 1.10 * i / S_; f = 1 + q * (.075 * math.sin(4 * a + ph[0]) + .050 * math.sin(7 * a + ph[1]) + .030 * math.sin(11 * a + ph[2] + 3 * s)) + .05 * (1 - q) * math.sin(9 * a + ph[3]) + (.020 * i / S_ - .010) + q * q * (.05 * d1 * math.sin(a + ph[4]) + .045 * d2 * math.sin(2 * a + ph[5]))
                r = rho(s) * f + .010 * q ** 5 * (1 + math.sin(3 * a + ph[1])); xx = L * s + q ** 3 * (.020 * math.sin(3 * a + ph[4]) + .012 * math.sin(5 * a + ph[5])); z = zc(s) + r * math.sin(a); z = .0022 + .5 * (z + math.sqrt(z * z + .00006)) if z < .03 else z; V.append((xx, r * math.cos(a), z))
        return V
    me = bpy.data.meshes.new(N_ + name + '_papier'); me.from_pydata(huelle_(), [], gitter(K, S_)); me.polygons.foreach_set('use_smooth', [True] * (K * S_)); me.materials.append(papier_); me.update(); p = m.an(link(bpy.data.objects.new(N_ + name + '_papier', me)), eltern=e); p.shape_key_add(name='Basis'); W_ = []
    for d in ((1., 0.), (0., 1.)): k = p.shape_key_add(name=N_ + 'wind'); k.data.foreach_set('co', np.array(huelle_(*d), np.float32).ravel()); k.slider_min = -2.; k.slider_max = 2.; k.value = 0.; W_.append(k)
    n = Netz(N_ + name + '_stiele'); r0 = rho(.24)
    for i in range(3): n.zug([(L * (.225 + .010 * i) + .0012 * math.sin(a * 2), (r0 * 1.10 + .0012) * math.cos(a), max(.0014, zc(.24) + (r0 * 1.10 + .0012) * math.sin(a))) for a in np.linspace(0, TAU, 28)[:-1]], .0013, M_['bast'], 6, True)
    n.zug([(L * .235, 0, zc(.24) + r0 * 1.14 + .001), (L * .20, .012, zc(.24) + r0 + .010), (L * .16, .020, zc(.24) + r0 * .7), (L * .13, .026, .010)], .0012, M_['bast'], 6)
    P = []; N = len(koepfe)
    for i, (art, s) in enumerate(koepfe):
        rk = {'sonne': .066, 'rose': .030, 'marg': .024, 'korn': .017, 'rispe': .012, 'schleier': .034}[art[:-1]] * s; q = R * math.sqrt((i + .35) / N); a = i * 2.39996 + ph[0]; yy = q * math.cos(a); zz = zc(1.) + .006 + q * math.sin(a) * .85; tiefe = .030 * (1 - (q / R) ** 2) + .018 * (i % 2) + streu * rng.random() - (.040 if art == 'rispe1' else 0.); d = Vector((1., .75 * yy / R + .10 * rng.normal(), .62 * (zz - zc(1.)) / R + .34 + .10 * rng.normal())).normalized(); zz = max(zz, rk * .98 + .006); ort_ = Vector((L + .034 + tiefe, yy, zz)); P.append((ort_, rk))
        o = m.an(link(bpy.data.objects.new(N_ + art, netze[art][int(rng.random() * len(netze[art]))])), eltern=e); o.location = ort_; o.rotation_euler = (d.to_track_quat('Z', 'Y') @ Euler((0, 0, rng.random() * TAU)).to_quaternion()).to_euler(); o.scale = (s,) * 3
        f = ort_ - d * (.012 * s); n.zug([(L * .24, yy * .10, zc(.24) + (zz - zc(1.)) * .08), tuple(Vector((L * .72, yy * .55, zc(.7) + (zz - zc(1.)) * .5))), tuple(f - d * .02), tuple(f)], .0032 if art[:-1] == 'sonne' else .0018 if art[:-1] == 'rose' else .0010, M_['stiel'], 6, kappe=False)
    for i in range(14): a = i * 2.39996; q = .012 * math.sqrt((i + .5) / 14); l = .045 + .045 * rng.random(); n.zug([(L * .24, q * math.cos(a), zc(.24) + q * math.sin(a)), (0, q * 1.1 * math.cos(a), zc(0) + q * math.sin(a)), (-l, q * 1.7 * math.cos(a), max(.0035, zc(0) - .004 + q * 1.6 * math.sin(a)))], .0026, M_['stiel'], 7)
    m.an(n.fertig(), eltern=e)
    for i in range(gruenzeug):
        a = TAU * i / gruenzeug + .4 * rng.random(); yy, zz = R * 1.0 * math.cos(a), zc(1.) + R * .95 * math.sin(a); d = Vector((1., .8 * math.cos(a), .7 * math.sin(a) + .15)).normalized()
        if zz < .044: continue
        o = m.an(link(bpy.data.objects.new(N_ + 'laub', netze['laub'][i % 2])), eltern=e); o.location = (L - .004, yy, zz); o.rotation_euler = (d.to_track_quat('Z', 'Y') @ Euler((0, 0, a * 3)).to_quaternion()).to_euler(); o.scale = (.95,) * 3
    return W_

def regenbogen(m, sz, M_):
    """schmales Satinband: liegt in weiten Bögen auf den Platten, legt sich in den Kurven schräg und hebt sich an zwei Stellen etwas"""
    P = [(.232, .470), (.176, .520), (.108, .505), (.052, .470), (-.012, .478), (-.070, .505), (-.128, .478), (-.168, .420), (-.224, .405)]; N = 150; Q_ = 12; B = .0145; T = np.linspace(0, len(P) - 1, N + 1); C = np.array([spline([(i, (*p, 0.)) for i, p in enumerate(P)], t) for t in T])
    C = np.stack([gaussian_filter(C[:, j], 3., mode='nearest') for j in range(3)], 1); D1 = np.gradient(C, axis=0); D1 /= np.linalg.norm(D1, axis=1)[:, None]; win = np.unwrap(np.arctan2(D1[:, 1], D1[:, 0])); kr = gaussian_filter(np.gradient(win) / np.linalg.norm(np.gradient(C, axis=0), axis=1), 4.); neig = np.clip(kr * .045, -1.05, 1.05); s = np.linspace(0, 1, N + 1); heb = .013 * np.exp(-((s - .36) / .055) ** 2) + .010 * np.exp(-((s - .70) / .05) ** 2)
    def form(d1=0., d2=0.):
        V = []
        for i in range(N + 1):
            quer = np.array([-D1[i][1], D1[i][0], 0.]); w = neig[i] + .10 * math.sin(s[i] * 19) * (.4 + heb[i] / .02) + d2 * .22 * math.exp(-((s[i] - .52) / .2) ** 2) * math.sin(s[i] * 14); h = heb[i] * (1 + .35 * d1) + d1 * .0012 * math.sin(math.pi * s[i]) ** 2; hz = .0016 + B * abs(math.sin(w)) + h
            for j in range(Q_ + 1): v = -1 + 2 * j / Q_; p = C[i] + quer * (B * v * math.cos(w)); V.append((p[0], p[1], hz + B * v * math.sin(w) + .0006 * (1 - v * v)))
        return V
    me = bpy.data.meshes.new(N_ + 'band'); F = gitter(N, Q_); me.from_pydata(form(), [], F); uv = me.uv_layers.new(name='UVMap'); q = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', q); uv.data.foreach_set('uv', np.stack([(q // (Q_ + 1)) / N, (q % (Q_ + 1)) / Q_], 1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(band_mat()); me.update()
    o = m.an(link(bpy.data.objects.new(N_ + 'band', me)), eltern=sz); o.shape_key_add(name='Basis'); W_ = []
    for d in ((1., 0.), (0., 1.)): k = o.shape_key_add(name=N_ + 'wind'); k.data.foreach_set('co', np.array(form(*d), np.float32).ravel()); k.slider_min = -2.; k.slider_max = 2.; k.value = 0.; W_.append(k)
    return W_

def bau():
    m = Mini(15); rng = np.random.default_rng(15); sz = m.an(empty(N_ + 'szene')); sz.scale = (SM,) * 3; S = bpy.context.scene.cycles; S.transparent_max_bounces = max(S.transparent_max_bounces, 14)       # Gläser, Flammen, Lichthöfe und Hintergrund liegen hintereinander
    huelle(m, verlauf_mat(N_ + 'himmel', [(0, '#141a26'), (.35, '#1a2a4c'), (1, '#0a1430')], .30), None, .05).visible_camera = False; rundum(m, sz)      # Hülle nur noch als Licht, zu sehen ist das fortgesetzte Straßenbild
    M_ = {'gelb': bluete('gelb', '#d9760a', '#f7b512', .022, .050, .38, .10), 'weiss': bluete('weiss', '#e9d9a8', '#f4efe6', .002, .016, .34, .04), 'margerite': bluete('margerite', '#ece9d8', '#f6f4ee', .004, .012, .30, .05), 'blau': bluete('blau', '#3a3fae', '#3f63d6', .003, .016, .30, .16), 'violett': bluete('violett', '#5a2f8e', '#7a4cb8', .001, .010, .30, .18),
        'kern': G_(N_ + 'kern', lambda nt, b: (nt.links.new(_misch(nt, _insel(nt), '#241509', '#4a3212'), b.inputs['Base Color']), setattr(b.inputs['Roughness'], 'default_value', .8))[0]), 'samen': G_(N_ + 'samen', lambda nt, b: (nt.links.new(_misch(nt, _insel(nt), '#5a3210', '#a8641a'), b.inputs['Base Color']), setattr(b.inputs['Roughness'], 'default_value', .8))[0]), 'dotter': M(N_ + 'dotter', '#e6a312', .7, bump=.6, bscale=900),
        'blatt': gruen('kelch', '#3c5a26', '#567a34'), 'laub': gruen('laub', '#243f1e', '#3b5c2a', .18), 'stiel': gruen('stiel', '#46642c', '#6b8440', .05), 'bast': M(N_ + 'bast', '#b89a66', .85), 'docht': M(N_ + 'docht', '#15100d', .9), 'gold': brushed(N_ + 'gold', '#d9b06a', .44, 2, .06, (3., 90, 90)), 'loch': M(N_ + 'loch', '#080605', .9), 'alu': brushed(N_ + 'alu', '#b9bcc0', .28, 2, .06, (3., 200, 200))}
    creme, weiss = wachs('wachs_creme', '#e4d2a6', 1.35), wachs('wachs_weiss', '#ebe5d2', 1.25); rot_ = glas('rot', (.60, .014, .008), .42, (.80, .020, .010), .08); klar = glas('klar'); milch = glas('milch', (.80, .76, .70), .62, (.95, .90, .82), .20); rotwachs = wachs('wachs_rot', '#b8452c', 1.2); [m.glut(x) for x in (creme, weiss, rotwachs)]
    # ---- Boden: Gehwegplatten, Mosaikpflaster, Bordstein ----
    n = Netz(N_ + 'platten'); g = granit('platte', '#77736d'); la, br = .50, .355; y = -.02
    for j in range(4):
        for i in range(-3, 4):
            x = (i + (.68 if j % 2 else .22)) * la
            if abs(x) - la / 2 > BREIT / 2: continue
            x0, x1 = max(-BREIT / 2, x - la / 2 + .0022), min(BREIT / 2, x + la / 2 - .0022); n.box((x1 - x0, br - .0045, .05), ((x0 + x1) / 2, y + br / 2, -.025 - .0012 * rng.random()), g, .0022, (.0012 * rng.normal(), .0010 * rng.normal(), 0))
        y += br
    ym = y; m.an(n.fertig(), eltern=sz); n = Netz(N_ + 'mosaik'); mk = granit('mosaik', '#6a6a6c', 1., .48); q = .058; nx = int(BREIT / q)
    for j in range(int((1.715 - ym) / q) + 1):
        for i in range(nx):
            x = -BREIT / 2 + q * (i + .5 + (.5 if j % 2 else 0) * .9); s = q - .007 - .006 * rng.random()
            if abs(x) < BREIT / 2 - .03: n.box((s, q - .007 - .006 * rng.random(), .05), (x + .002 * rng.normal(), ym + q * (j + .5) + .002 * rng.normal(), -.0265 - .003 * rng.random()), mk, .007, (.03 * rng.normal(), .03 * rng.normal(), .07 * rng.normal()))
    yb = ym + q * (int((1.715 - ym) / q) + 1) + .006
    for i in range(3): n.box((BREIT / 3 - .004, 1.878 - yb, .16), (BREIT * (i - 1) / 3, (yb + 1.878) / 2, -.076), g, .010)
    m.an(n.fertig(), eltern=sz); me = bpy.data.meshes.new(N_ + 'fugen'); me.from_pydata([(-BREIT / 2, 0, -.0045), (BREIT / 2, 0, -.0045), (BREIT / 2, 1.96, -.0045), (-BREIT / 2, 1.96, -.0045)], [], [(0, 1, 2, 3)]); me.materials.append(M(N_ + 'fuge', '#5a5146', .95, bump=.8, bscale=300)); m.an(link(bpy.data.objects.new(N_ + 'fugen', me)), eltern=sz)
    # ---- Hintergrund ----
    for name, datei, y, st, frei in (('fern', 'm07b_fern.exr', YF, 1., False), ('leute', 'm07b_leute.exr', YL, 1., True)):
        me = bpy.data.meshes.new(N_ + name); me.from_pydata([(-BREIT / 2, y, 0), (BREIT / 2, y, 0), (BREIT / 2, y, STAMM if frei else BREIT), (-BREIT / 2, y, STAMM if frei else BREIT)], [], [(0, 1, 2, 3)]); me.materials.append(m.glut(bild_mat(name, datei, st, frei))); o = m.an(link(bpy.data.objects.new(N_ + name, me)), eltern=sz); o.visible_shadow = o.visible_diffuse = False
    # ---- Kerzen ----
    netze = {k: (stumpen(sd, r, h, M_, w), h) for k, sd, r, h, w in (('s17', 1, .034, .165, creme), ('s17b', 2, .032, .150, weiss), ('s12', 3, .038, .115, weiss), ('s12b', 4, .034, .125, creme), ('s21', 5, .029, .205, weiss), ('s21b', 6, .031, .195, creme), ('s24', 7, .031, .235, creme), ('s08', 8, .040, .078, creme))}
    netze.update(rot=(grablicht(M_, rot_, rotwachs, True, .112, .034, .056, 'grab1'), .060), rot2=(grablicht(M_, rot_, rotwachs, False, .100, .036, .050, 'grab2'), .054), milch=(grablicht(M_, milch, weiss, False, .096, .034, .046, 'grab3'), .050), klar=(windlicht(M_, klar, creme), .040), tee=(teelicht(M_, weiss), .0125))
    fm = m.glut(flamme_mat(FH)); hm = m.glut(hof_mat(.42)); qm = m.glut(licht_mat(165.)); fn, hn, qn = flammen_netz(fm), scheibe_netz(hm), okta_netz(qm); K = []
    for i, (art, x, y, s) in enumerate(KERZEN):
        me, h = netze[art]; o = m.an(link(bpy.data.objects.new(N_ + 'kerze', me)), eltern=sz); o.location = (x, y, h * s + .0006); o.rotation_euler = (0, 0, rng.random() * TAU); o.scale = (s,) * 3; glas_ = art in ('rot', 'rot2', 'milch', 'klar'); gr = (.80 if art == 'tee' else .90 if glas_ else 1.06) * (.94 + .14 * rng.random()); z = h * s + (.0050 if art == 'tee' else .0062)
        f = m.an(link(bpy.data.objects.new(N_ + 'flamme', fn)), eltern=sz, bewegt=True); f.location = (x, y - .0006, z); f.visible_shadow = f.visible_diffuse = False
        c = m.an(link(bpy.data.objects.new(N_ + 'hof', hn)), eltern=sz); c.location = (x, y - .004, z + FH * gr * .5); c.scale = (.052 if glas_ or art == 'tee' else .066,) * 3; c.visible_shadow = c.visible_diffuse = c.visible_glossy = False
        l = m.an(link(bpy.data.objects.new(N_ + 'quelle', qn)), eltern=sz); l.location = (x, y, z + FH * gr * .52); l.visible_camera = l.visible_glossy = False
        for q in (o, f, c, l): m.vals.append((q, 'color'))
        K.append((o, f, c, l, x, gr, .30 if glas_ else 1., rng.random(5) * TAU, (2.0 + 1.3 * rng.random(), 4.6 + 2.2 * rng.random(), 8.2 + 2.6 * rng.random(), 1.1 + .7 * rng.random())))
    # ---- Blumen ----
    B = {'sonne1': [sonnenblume(1, M_), sonnenblume(2, M_)], 'rose1': [rose(1, M_), rose(2, M_), rose(3, M_)], 'marg1': [margerite(1, M_), margerite(2, M_)], 'korn1': [kornblume(1, M_), kornblume(2, M_)], 'rispe1': [rispe(1, M_)], 'schleier1': [schleier(1, M_)], 'laub': [laub(1, M_), laub(2, M_)]}
    kraft, seide, creme_p = papier('kraft', '#a57c52', .22, .55), papier('seide', '#e7e3da', .42, .40), papier('karte', '#efeade', .18, .06); wind = []
    sonnig = [('sonne1', 1.), ('sonne1', .94), ('sonne1', .98), ('sonne1', .88), ('sonne1', .92)]; rosig = [('rose1', 1.05), ('rose1', 1.), ('rose1', .96), ('rose1', 1.02), ('rose1', .92), ('rose1', 1.), ('rose1', .95), ('schleier1', .9), ('schleier1', .9)]; wild = [(k, .9 + .25 * rng.random()) for k in ('marg1', 'korn1', 'rispe1', 'marg1', 'marg1', 'korn1', 'marg1', 'rispe1', 'korn1', 'marg1', 'schleier1', 'marg1', 'korn1', 'marg1', 'rispe1', 'marg1', 'korn1', 'marg1')]
    wind.append(strauss(m, sz, B, M_, 'sonnenstrauss', -.415, .890, math.radians(-58), kraft, sonnig, .078, 8)); wind.append(strauss(m, sz, B, M_, 'rosenstrauss', .455, .930, math.radians(-122), seide, rosig, .070, 9)); wind.append(strauss(m, sz, B, M_, 'wildstrauss', .070, 1.440, math.radians(-94), kraft, wild, .080, 7, .090, .03))
    wind.append(strauss(m, sz, B, M_, 'rosen2', -.490, 1.500, math.radians(-66), seide, rosig[:7], .066, 8)); wind.append(strauss(m, sz, B, M_, 'sonnen2', .560, 1.560, math.radians(-116), kraft, sonnig[:4], .070, 8))
    band = regenbogen(m, sz, M_); [m.vals.append((k, 'value')) for w in wind + [band] for k in w]
    # ---- Kleinigkeiten: gefaltete Karten ohne Schrift, abgefallene Blätter, Wachstropfen, Streichhölzer ----
    n = Netz(N_ + 'karten')
    for x, y, rz, b, h, o_ in ((-.158, .775, .80, .084, .062, .026), (.170, .705, -.85, .076, .058, .024), (.300, 1.290, -.25, .10, .072, .028)):
        n.X = lage((x, y, .0012), (0, 0, rz)); q = 8
        for s_ in (-1, 1): v = np.linspace(0, 1, q + 1); V = [(xx, s_ * (o_ * (1 - w) + .0028 * math.sin(math.pi * w)), h * w) for w in v for xx in (-b / 2, b / 2)]; V += [(a, c - s_ * .0005, d) for a, c, d in V]; k = 2 * (q + 1); n.add(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(q)] + [(k + 2 * i, k + 2 * i + 2, k + 2 * i + 3, k + 2 * i + 1) for i in range(q)], creme_p, True)
    n.X = Matrix(); m.an(n.fertig(), eltern=sz); n = Netz(N_ + 'streu')
    for i, (x, y) in enumerate([(-.115, .545), (-.085, .455), (-.150, .555), (-.020, .420), (-.190, .640), (-.095, .395), (.010, .640)]): V, F = blatt(.041, .0085, 6, 2, .10, .16, .5, .8, .5); n.X = lage((x, y, .0026), (0, 0, rng.random() * TAU)); n.add(V, F, bluete('blatt_gelb', '#e8950c', '#f5b415', .0, .04, .3, .08), True)
    for x, y in [(.150, .440), (.118, .420), (.085, .565), (.205, .620), (.060, .415), (.215, .425)]: V, F = blatt(.026, .0125, 6, 4, .10, .06, .22, .62); n.X = lage((x, y, .0018), (0, 0, rng.random() * TAU)); n.add(V, F, bluete('blatt_weiss', '#ece2c4', '#f4efe6', .0, .02, .3, .04), True)
    for x, y, r in [(-.006, .725, .006), (.002, .738, .0035), (.066, .815, .005), (.135, .845, .0055), (.142, .858, .003), (-.088, .700, .004)]: n.X = lage((x, y, 0), (0, 0, x * 90)); n.dreh([(r, 0), (r * .92, r * .16), (r * .55, r * .30), (0, r * .34)], (0, 0, 0), creme, 14)
    for x, y, rz in [(-.018, .612, .5), (.022, .608, 2.4)]: n.X = lage((x, y, .0014), (0, 0, rz)); n.box((.034, .0020, .0020), (0, 0, 0), M(N_ + 'holz', '#c9a877', .8)); n.box((.009, .0021, .0021), (.0212, 0, 0), M_['docht'], .0004)
    n.X = Matrix(); m.an(n.fertig(), eltern=sz)
    # ---- Licht: blaue Dämmerung von oben und hinten, dazu ein Hauch Laternenlicht ----
    m.lampe((-.12, .10, 1.16), (0, .50, 0), .80, 4.6, '#6c90e0', .6); m.lampe((.05, .02, .40), (0, .40, .05), .40, .42, '#ffb066', .20); m.lampe((-.38, 1.00, .80), (.02, .50, .05), .34, 2.2, '#7fa2ee'); m.lampe((.44, .92, .72), (.02, .50, .05), .22, 1.1, '#ffb070')
    def bewegung(t):
        for o, f, c, l, x, gr, zug_, ph, w in K:
            wi = .6 * math.sin(.52 * t + 2.1 * x) + .4 * math.sin(.89 * t + 3.3 * x + 1.3); fl = 1 + .085 * math.sin(w[0] * t + ph[0]) + .055 * math.sin(w[1] * t + ph[1]) + .028 * math.sin(w[2] * t + ph[2]); f.rotation_euler = (.03 * math.sin(w[3] * t + ph[3]), zug_ * (.075 * wi + .045 * math.sin(w[0] * .8 * t + ph[4])) + .012 * math.sin(w[1] * t + ph[1]), 0); f.scale = (gr * (1.03 - .25 * (fl - 1)), gr, gr * (1 + 1.05 * (fl - 1)))
            for q in (o, f, c, l): q.color = (fl, fl, fl, 1.)
        for i, (a, b) in enumerate(wind): a.value = .55 * math.sin(.62 * t + 1.9 * i) + .30 * math.sin(1.37 * t + .7 * i); b.value = .50 * math.sin(.81 * t + 2.3 * i + 1.) + .25 * math.sin(1.73 * t + i)
        band[0].value = .55 * math.sin(.58 * t) + .30 * math.sin(1.21 * t + .8); band[1].value = .55 * math.sin(.71 * t + 1.) + .25 * math.sin(1.53 * t + 2.)
    def nah(t):
        """langsame Fahrt nach rechts und nach vorn, läuft vor und nach dem Satz weich aus"""
        s = 5.5 * math.tanh((t - 2.5) / 5.5); return tuple(v * SM for v in (.023 * s, -.375 + .016 * s, .312 - .002 * s)), tuple(v * SM for v in (.004 * s, .95, .048)), 43.5
    m.bewegung = bewegung; m.kam['nah'] = nah; m.fokus = lambda t: (.0, .625 * SM, .11 * SM); m.blende = 2.4; bewegung(0.); return m
