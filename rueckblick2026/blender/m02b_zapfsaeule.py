# Februar, zweite Szene: moderne Zapfsäule bei Nacht im Nieselregen, der Dieselpreis läuft von 1,749 auf 2,447 € je Liter (Rekord laut ADAC, 07.04.2026).
# Säule in echten Metern gebaut (Vorderseite y = 0, Fahrbahn z = 0), Maßstab S. Hintergrund (Dach, Straße, parkendes Auto) ist ein selbst gerendertes Bild mit echter Unschärfe (m02b_hinten.exr),
# das von der Kameramitte C aus auf Rückwand, Seiten und den hinteren Bodenstreifen projiziert wird. Neu rendern: python m02b_zapfsaeule.py hinten
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rb import *
from netzbau import *
S, Y0 = .40, .62                                   # 1 m = 0,40 Fachbreiten, Vorderseite der Säule bei y = 0,62
C = (-.50, -2.75, 1.10)                            # Projektionsmitte in m (Mitte der Kamerafahrt)
BX, BZ = (-.15, .55), (-.36, .42)                  # Bildausschnitt des Hintergrunds als Steigung gegen die Blickachse +y
HINTEN = f'{D}/m02b_hinten.exr'
fa = lambda x, y, z: (x * S, Y0 + y * S, z * S)    # Meter → Fach

# ======================================================================= Hintergrund (eigene Szene in Metern, läuft nur mit „hinten“)
def hinten_rendern(breite=900, spp=160):
    s = reset(breite, round(breite * (BZ[1] - BZ[0]) / (BX[1] - BX[0])), spp); s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.cycles.adaptive_threshold = .015; s.cycles.sample_clamp_indirect = 4; rnd = random.Random(4)
    nt, bg = world(None, 1.); L = nt.links; tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.020, .020, .024, 1); e[1].position = .32; e[1].color = (.0016, .0034, .0075, 1); L.new(sx.outputs[2], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0])
    def nass(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); pf = _rau(nt, o, .55, 5, .40, .62); L.new(_misch(nt, pf, '#25282b', '#121417'), b.inputs['Base Color']); L.new(_bereich(nt, pf, 0, 1, .24, .05), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .6; L.new(_bump(nt, _rau(nt, o, 9, 5, .3, .7), .10, .02), b.inputs['Normal'])
    N = Netz('boden'); N.flach([(-60, -8, 0), (60, -8, 0), (60, 90, 0), (-60, 90, 0)], G_('h_nass', nass)); N.box((60, 1.6, .16), (0, 15.6, .08), M('h_gehweg', '#55585c', .5)); N.box((60, .5, .20), (0, 30, .10), M('h_gehweg', '#55585c', .5)); N.fertig()
    # Dach mit Leuchtfeldern, Stützen
    N = Netz('dach'); d = M('h_dach', '#7f868d', .45); N.box((26, 13.6, .5), (3, 1.8, 4.17), d); N.box((26.2, .12, .62), (3, 8.66, 4.16), M('h_blende', '#d6dadf', .4)); fe = leucht('h_feld', '#e6f0ff', 9.); ra = M('h_rahmen', '#8d949b', .4)
    for x in (-6.1, -3.5, -.9, 1.7, 4.3, 6.9, 9.5):
        for y in (-.6, 1.4, 3.4, 5.4, 7.4): N.box((1.16, 1.16, .03), (x, y, 3.905), ra); N.box((1.02, 1.02, .02), (x, y, 3.885), fe)
    for x, y in ((5.6, 7.9), (-3.6, 7.9)): N.zyl((x, y, 0), (x, y, 3.95), .17, M('h_stuetze', '#aeb4ba', .35, .6), 32); N.box((.7, .7, .14), (x, y, .07), M('h_gehweg', '#55585c', .5), .02)
    N.fertig()
    # parkendes Auto rechts, Standlicht an
    leucht('ruecklicht', '#ff1006', 7.); leucht('scheinwerfer', '#fff1d8', 5.); a = kopie(auto_netz('#8f9aa6', 'suv', True), (3.10, 4.9, 0), math.radians(180 - 16)); N = Netz('streif'); N.box((.16, 6., .012), (1.75, 5.6, .012), M('h_linie', '#b9bcbd', .4)); N.box((.16, 6., .012), (4.6, 5.6, .012), M('h_linie', '#b9bcbd', .4)); N.fertig()
    # Straße: Laternen, Häuser mit Fenstern, ferne Lichter
    N = Netz('strasse'); mast = M('h_mast', '#2a2d31', .5); nat = leucht('h_natrium', '#ff9a3c', 170.); led = leucht('h_led', '#dfeaff', 150.); rot = leucht('h_rot', '#ff2418', 110.); gr = leucht('h_gruen', '#20ff9a', 90.); warm = leucht('h_warm', '#ffd08a', 90.)
    def punkt(sx, d, z, m, r=.11): N.dreh([(0.001, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (.001, r)], (C[0] + sx * d, C[1] + d, z), m, 14)
    for sx, d, z, m in ((-.105, 24, 4.4, nat), (-.050, 34, 4.9, nat), (-.018, 46, 5.4, nat), (.012, 60, 6.2, nat), (.035, 78, 7.2, nat), (.30, 27, 4.7, nat), (.365, 24, 4.2, nat), (.435, 33, 5.1, nat), (.40, 44, 5.6, nat)): punkt(sx, d, z, m, .15 if d < 40 else .22); N.zyl((C[0] + sx * d, C[1] + d + .15, 0), (C[0] + sx * d, C[1] + d + .15, z + .1), .06, mast, 8)
    for sx, d, z, m in ((-.074, 27, 2.6, rot), (.024, 30, 2.7, gr), (.345, 31, 2.9, rot), (-.092, 52, 1.0, warm), (-.030, 58, .9, warm), (-.012, 58, .9, warm), (.012, 66, .9, rot), (.022, 66, .9, rot), (.335, 60, .9, warm), (.352, 60, .9, warm), (.45, 40, 1.0, rot), (.465, 40, 1.0, rot), (-.12, 44, 1.4, led), (.385, 70, 3.2, led), (.47, 50, 3.6, led)): punkt(sx, d, z, m, .11 if d < 40 else .17)
    hm = [M(f'h_haus{i}', c, .85) for i, c in enumerate(('#2c2a2c', '#33302d', '#262a30'))]; fw = [leucht(f'h_fen{i}', c, w) for i, (c, w) in enumerate((('#ffbf73', 5.), ('#ffe0ae', 7.), ('#9fc4ff', 3.)))]; fd = M('h_fend', '#0b0d10', .2)
    x = -16.
    while x < 34.:
        b, h, y = rnd.uniform(6, 10), rnd.uniform(6.2, 9.4), 34 + rnd.uniform(0, 3); N.box((b, 8, h), (x + b / 2, y + 4, h / 2), rnd.choice(hm)); n = int(b / 1.7)
        for i in range(n):
            for z in np.arange(1.6, h - 1.2, 2.8): N.box((.95, .1, 1.45), (x + (i + .5) * b / n, y - .02, z + .4), rnd.choice(fw) if rnd.random() < .42 else fd)
        x += b + rnd.choice((.0, .0, 2.2))
    N.fertig()
    area('dachlicht', (1.5, 5, 3.8), (1.5, 5, 0), 8, 230, (.90, .95, 1.), 12); area('gegen', (-9, 20, 6), (2, 6, .5), 3, 500, (1., .62, .30))
    cam = camera(36 / (BZ[1] - BZ[0])); cam.location = C; cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.shift_x = sum(BX) / 2 / (BZ[1] - BZ[0]); cam.data.shift_y = sum(BZ) / 2 / (BZ[1] - BZ[0])
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 2.75; f = cam.data.lens / 1000; cam.data.dof.aperture_fstop = f / .062; cam.data.dof.aperture_blades = 0
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); print('Probe (soll 0 0 | 1 1):', [round(q, 3) for q in wc(s, cam, Vector((C[0] + BX[0] * 5, C[1] + 5, C[2] + BZ[0] * 5)))[:2]], [round(q, 3) for q in wc(s, cam, Vector((C[0] + BX[1] * 5, C[1] + 5, C[2] + BZ[1] * 5)))[:2]])
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.image_settings.exr_codec = 'DWAA'; s.render.image_settings.color_mode = 'RGB'; print('Hintergrund', round(render(HINTEN), 1), 's')
    rot_daempfen(s, png=sys.argv[2] if len(sys.argv) > 2 else None)
def rot_daempfen(s, png=None):
    """kräftig rote Lichter im Bild dunkler rechnen, sonst werden sie im Film rosa; speichert die Datei neu"""
    im = bpy.data.images.load(HINTEN, check_existing=False); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); q = p.reshape(h, w, 4); g = q[..., 1:3].max(-1); k = np.clip((q[..., 0] / np.maximum(g, 1e-5) - 2.2) / 2.5, 0, 1); hell = q[..., 0]; neu = np.where(hell > .5, .5 + .45 * (1 - np.exp(-(hell - .5) / .45)), hell); f = 1 - k + k * neu / np.maximum(hell, 1e-5); q[..., :3] *= f[..., None]
    im.pixels.foreach_set(q.ravel()); im.update(); e = s.render.image_settings; e.file_format = 'OPEN_EXR'; e.color_depth = '16'; e.exr_codec = 'DWAA'; e.color_mode = 'RGB'; im.save_render(HINTEN, scene=s)
    if png: c = q[::-1, :, :3]; Image.fromarray((np.clip(c / (c + .6) * 1.25, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(png)

# ======================================================================= Stoffe (Maße der Muster in m)
def ko(nt, sc=(1, 1, 1), loc=(0, 0, 0)): return _map(nt, tuple(c / S for c in ((sc,) * 3 if isinstance(sc, (int, float)) else sc)), loc)
def ma(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def sep(nt, v): s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v, s.inputs[0]); return s.outputs
def kom(nt, *a):
    c = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, v in enumerate(a):
        if isinstance(v, (int, float)): c.inputs[i].default_value = v
        else: nt.links.new(v, c.inputs[i])
    return c.outputs[0]
def tropfen(nt, sc, dicht=.5, vor=None, h=.0011):
    """Regentropfen als Relief: je Zelle ein Tropfen mit zufälliger Größe. Gibt (Normale, Maske) zurück"""
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1.; nt.links.new(ko(nt, (sc, sc, sc * .8)), v.inputs['Vector']); q = sep(nt, v.outputs['Color'])
    r = ma(nt, 'MULTIPLY', ma(nt, 'MULTIPLY_ADD', q[1], .24, .10), ma(nt, 'LESS_THAN', q[0], dicht)); k = ma(nt, 'DIVIDE', v.outputs['Distance'], ma(nt, 'MAXIMUM', r, .0001)); k = ma(nt, 'MINIMUM', k, 1.); hoch = ma(nt, 'SQRT', ma(nt, 'SUBTRACT', 1., ma(nt, 'MULTIPLY', k, k)))
    hoch = ma(nt, 'MULTIPLY', hoch, r); return _bump(nt, hoch, 1., h * S * 4, vor), ma(nt, 'LESS_THAN', k, .98)
def lack(name, c, rau=.30, coat=.8, nass=True, kratz=.5):
    """dunkler Lack: Staub in Wolken, feine Kratzer, abgelaufenes Wasser, Tropfen"""
    def f(nt, b):
        L = nt.links; o = ko(nt, 1.); st = _rau(nt, ko(nt, (2.2, 2.2, .35)), 1., 6, .40, .74); k = _misch(nt, ma(nt, 'MULTIPLY', st, .22), c, '#6d747b')
        kr = ma(nt, 'MULTIPLY', _rau(nt, ko(nt, (160., 160., 5.), (3., 1., 0.)), 1., 3, .70, .76), _rau(nt, o, 3.2, 3, .50, .66)); kr = ma(nt, 'MAXIMUM', kr, ma(nt, 'MULTIPLY', _rau(nt, ko(nt, (7., 7., 190.), (1., 4., 2.)), 1., 2, .73, .78), _rau(nt, o, 4.1, 3, .54, .66))); k = _misch(nt, ma(nt, 'MULTIPLY', kr, kratz), k, '#8f979e'); L.new(k, b.inputs['Base Color'])
        rr = _rau(nt, o, 7., 6, .30, .70, rau - .10, rau + .14); nrm = _bump(nt, _rau(nt, o, 420., 2, .3, .7), .05, .0004)
        if nass: nrm, mt = tropfen(nt, 62., .46, nrm); n2, m2 = tropfen(nt, 140., .40, nrm, .0007); nrm = n2; rr = ma(nt, 'MULTIPLY', rr, ma(nt, 'SUBTRACT', 1., ma(nt, 'MULTIPLY', ma(nt, 'MAXIMUM', mt, m2), .85)))
        L.new(rr, b.inputs['Roughness']); L.new(nrm, b.inputs['Normal']); L.new(nrm, b.inputs['Coat Normal']); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .07
    return G_(name, f)
def stahl(name, c='#b4b9be', achse=2, rau=.27, nass=.3):
    """gebürsteter Edelstahl, Bürstrichtung entlang achse, mit Fingerspuren und Tropfen"""
    def f(nt, b):
        L = nt.links; b.inputs['Metallic'].default_value = 1.; o = ko(nt, 1.); sc = [620.] * 3; sc[achse] = 5.; n = _rau(nt, ko(nt, tuple(sc)), 1., 4, .25, .75); fl = _rau(nt, o, 5.5, 6, .36, .70); L.new(_misch(nt, fl, c, '#8b9197'), b.inputs['Base Color'])
        r = ma(nt, 'ADD', ma(nt, 'MULTIPLY_ADD', n, .16, rau - .08), ma(nt, 'MULTIPLY', fl, .13)); nrm = _bump(nt, n, .22, .00022)
        if nass: nrm, mt = tropfen(nt, 75., nass, nrm); r = ma(nt, 'MULTIPLY', r, ma(nt, 'SUBTRACT', 1., ma(nt, 'MULTIPLY', mt, .7)))
        L.new(r, b.inputs['Roughness']); L.new(nrm, b.inputs['Normal'])
    return G_(name, f)
def plaste(name, c, rau=.45, korn=.25, spek=.5):
    """Kunststoff oder Gummi mit feiner Narbung und abgegriffenen Stellen"""
    def f(nt, b):
        L = nt.links; o = ko(nt, 1.); L.new(_misch(nt, _rau(nt, o, 16., 5, .45, .75, 0, .35), c, '#7c8084'), b.inputs['Base Color']); L.new(_rau(nt, o, 22., 4, .3, .7, rau - .12, rau + .10), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = spek; L.new(_bump(nt, _rau(nt, o, 700., 2, .3, .7), korn, .0002), b.inputs['Normal'])
    return G_(name, f)
def projektion(nt, name='m02b_hinten'):
    """Hintergrundbild von C aus auf jede Fläche des Fachs projiziert → Farbe"""
    im = bpy.data.images.get(name) or bpy.data.images.load(HINTEN); im.name = name; tc = nt.nodes.new('ShaderNodeTexCoord'); q = sep(nt, tc.outputs['Object']); dy = ma(nt, 'MULTIPLY_ADD', q[1], 1 / S, -Y0 / S - C[1]); u = ma(nt, 'DIVIDE', ma(nt, 'MULTIPLY_ADD', q[0], 1 / S, -C[0]), dy); v = ma(nt, 'DIVIDE', ma(nt, 'MULTIPLY_ADD', q[2], 1 / S, -C[2]), dy)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; nt.links.new(kom(nt, ma(nt, 'DIVIDE', ma(nt, 'SUBTRACT', u, BX[0]), BX[1] - BX[0]), ma(nt, 'DIVIDE', ma(nt, 'SUBTRACT', v, BZ[0]), BZ[1] - BZ[0])), t.inputs[0]); return t.outputs[0], q
def betonnass():
    """nasse Betoninsel: dunkle Wasserflecken, Poren, stumpfe trockene Stellen"""
    def f(nt, b):
        L = nt.links; o = ko(nt, 1.); pf = _rau(nt, o, 4.2, 5, .36, .60); k = _misch(nt, _rau(nt, o, 22., 6, .3, .7), '#484b4d', '#2b2e30'); k = _misch(nt, _rau(nt, o, 90., 3, .62, .72, 0, .7), k, '#17191b'); L.new(_mal(nt, k, _bereich(nt, pf, 0, 1, .95, .42)), b.inputs['Base Color']); L.new(_bereich(nt, pf, 0, 1, .34, .05), b.inputs['Roughness']); nr = _bump(nt, _rau(nt, o, 240., 4, .3, .7), .6, .0004); nr, _ = tropfen(nt, 48., .35, nr, .0008); L.new(nr, b.inputs['Normal'])
    return G_('m02b_sockel', f)
def huelle_mat():
    def f(nt, b):
        b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0.; b.inputs['Roughness'].default_value = 1.
        if os.path.exists(HINTEN): nt.links.new(projektion(nt)[0], b.inputs['Emission Color'])
        else: b.inputs['Emission Color'].default_value = srgb('#1c2a3c')
        b.inputs['Emission Strength'].default_value = 1.
    return G_('m02b_himmel', f)
def nassboden(uhr):
    """nasser Beton: Pfützen, Fugen, kleine Ringe der auftreffenden Tropfen; hinten geht er in das projizierte Bild über"""
    def f(nt, b):
        L = nt.links; o = ko(nt, 1.); pf = _rau(nt, ko(nt, (1., 1., 1.), (2.3, .4, 0)), 1.7, 4, .26, .46); k = _misch(nt, _rau(nt, o, 5., 7, .3, .7), '#37393c', '#1f2224'); k = _misch(nt, _rau(nt, o, 60., 3, .55, .7, 0, .5), k, '#505355'); k = _mal(nt, k, _bereich(nt, pf, 0, 1, .95, .45)); q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = 0.; L.new(ko(nt, 1., (.35, .62, 0)), q.inputs['Vector'])
        for n, v in (('Scale', 1.), ('Brick Width', 1.5), ('Row Height', 1.1), ('Mortar Size', .008), ('Mortar Smooth', .4), ('Color1', srgb('#ffffff')), ('Color2', srgb('#ffffff')), ('Mortar', srgb('#202224'))): q.inputs[n].default_value = v
        mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L.new(k, mu.inputs[0]); L.new(q.outputs['Color'], mu.inputs[1]); k = mu.outputs[0]; L.new(_bereich(nt, pf, 0, 1, .26, .04), b.inputs['Roughness']); b.inputs['IOR'].default_value = 1.40
        ringe = None
        for i, (sc, tempo) in enumerate(((9., 1.15), (14., 1.5))):
            v = nt.nodes.new('ShaderNodeTexVoronoi'); v.voronoi_dimensions = '2D'; v.inputs['Scale'].default_value = 1.; L.new(ko(nt, sc, (i * 3.7, i * 1.9, 0)), v.inputs['Vector']); c = sep(nt, v.outputs['Color']); z = nt.nodes.new('ShaderNodeMath'); z.operation = 'MULTIPLY_ADD'; z.inputs[1].default_value = tempo; L.new(c[0], z.inputs[2]); uhr.append(z.inputs[0]); a = ma(nt, 'FRACT', z.outputs[0])
            d = ma(nt, 'ABSOLUTE', ma(nt, 'SUBTRACT', v.outputs['Distance'], ma(nt, 'MULTIPLY', a, .40))); r = ma(nt, 'MULTIPLY', _bereich(nt, d, .055, 0.), ma(nt, 'MULTIPLY', ma(nt, 'POWER', ma(nt, 'SUBTRACT', 1., a), 1.6), _bereich(nt, a, 0., .10))); r = ma(nt, 'MULTIPLY', r, ma(nt, 'LESS_THAN', c[1], .6)); ringe = r if ringe is None else ma(nt, 'ADD', ringe, r)
        nr = _bump(nt, _rau(nt, o, 130., 4, .3, .7), 1., .0007); m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'VECTOR'; g = nt.nodes.new('ShaderNodeNewGeometry'); L.new(ma(nt, 'MULTIPLY', pf, .94), m2.inputs[0]); L.new(nr, m2.inputs[4]); L.new(g.outputs['Normal'], m2.inputs[5]); nr = _bump(nt, _rau(nt, o, 6., 2, .3, .7), .30, .0010, m2.outputs[1]); L.new(_bump(nt, ringe, .8, .0011, nr), b.inputs['Normal'])
        if os.path.exists(HINTEN):
            c, p = projektion(nt); w = _bereich(nt, p[1], .86, 1.17); L.new(_mal(nt, c, w), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; L.new(_mal(nt, k, ma(nt, 'SUBTRACT', 1., w)), b.inputs['Base Color']); L.new(ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', 1., w), .5), b.inputs['Specular IOR Level'])
        else: L.new(k, b.inputs['Base Color'])
    return G_('m02b_boden', f)

# ======================================================================= Preis: vier Rollen mit Ziffernband
ZB, ZH, ZR = .156, .285, .30        # Breite und Höhe eines Ziffernfelds, Halbmesser der Rolle (m)
START, ZIEL, T0, T1 = 1749., 2447., .30, 1.90
STUFEN = [.12, .25, .5, 1., 2., 4., 10.]    # Wischlängen (in Ziffern) der unscharfen Bänder
def wert(t):
    """Preis in Tausendstel Euro: bis T0 fest, dann zügig los und lange weich abgebremst, ab T1 genau ZIEL"""
    if t <= T0: return START
    if t >= T1: return ZIEL
    u = (t - T0) / (T1 - T0); return START + (ZIEL - START) * (1 - (1 - u) ** 4 * (1 + 4 * u))
def rollen(t):
    """Stellung der vier Rollen (Tausender … Einer) in Ziffern; jede Rolle nimmt die nächste mit wie bei einem echten Zählwerk. Der Mitnahmeweg w hängt nur vom Wert ab: nie rückwärts, bei START und ZIEL steht jede Ziffer genau"""
    v = wert(t); f = lambda b, w: math.floor(v / b) + ss(b - w, b, v % b); n = math.floor(v / 10); return [f(1000, 70), f(100, 42), f(10, {174: 1., 175: 6., 242: 8., 243: 6., 244: 3.}.get(n, 10.)), v]
def wisch(t):
    """Unschärfestufe je Rolle aus dem Weg während der Belichtung (1/50 s vor t)"""
    return [float(np.interp(math.log(max(1e-4, abs(b - a))), [math.log(x) for x in [.03] + STUFEN], range(len(STUFEN) + 1))) for a, b in zip(rollen(t - .02), rollen(t))]
def ziffernband(w, h):
    """Band 0 … 9 von oben nach unten, h Bildpunkte je Ziffer (linear, weiß auf schwarz)"""
    gr = h * .325 / ZH; F = ImageFont.truetype(f'{D}/{BC}', round(gr * 2)); im = Image.new('L', (w * 2, h * 20)); d = ImageDraw.Draw(im); g = .70 * gr * 2
    for i in range(10): b = d.textbbox((0, 0), str(i), font=F, anchor='ls'); m = F.getmask(str(i)).getbbox(); d.text((w - F.getlength(str(i)) / 2, h * 2 * (i + .5) + g / 2), str(i), font=F, fill=255, anchor='ls')
    return np.asarray(im.resize((w, h * 10), Image.LANCZOS), np.float32) / 255
def rollenstoff(m, i):
    from scipy.ndimage import uniform_filter1d
    a = bpy.data.images.get('m02b_band') or img_to_blender(ziffernband(176, 320), 'm02b_band', 'Non-Color'); g = bpy.data.images.get('m02b_wisch')
    if g is None: q = ziffernband(80, 146); g = img_to_blender(np.concatenate([uniform_filter1d(q, max(1, round(x * 146)), axis=0, mode='wrap') ** g_ * k for x, k, g_ in zip(STUFEN, (.97, .92, .82, .70, .62, .58, .56), (1., 1.05, 1.2, 1.4, 1.6, 1.8, 1.8))], 1), 'm02b_wisch', 'Non-Color')
    mat_ = bpy.data.materials.new(f'm02b_rolle{i}'); nt, b = nodes(mat_); L = nt.links; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; q = sep(nt, uv.outputs[0]); s = nt.nodes.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; L.new(q[1], s.inputs[1]); stell = s.inputs[0]; V = ma(nt, 'MULTIPLY_ADD', s.outputs[0], -.1, -.05)
    lv = nt.nodes.new('ShaderNodeMath'); lv.operation = 'MINIMUM'; lv.inputs[1].default_value = len(STUFEN) - .001; stufe = lv.inputs[0]; j = ma(nt, 'FLOOR', lv.outputs[0]); fr = ma(nt, 'FRACT', lv.outputs[0]); n = len(STUFEN)
    def bild(im, vec): t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.extension = 'REPEAT'; t.interpolation = 'Linear'; L.new(vec, t.inputs[0]); return t.outputs[0]
    sp = lambda k: kom(nt, ma(nt, 'DIVIDE', ma(nt, 'ADD', q[0], k), n), V)
    A = _misch(nt, ma(nt, 'GREATER_THAN', j, .5), bild(a, kom(nt, q[0], V)), bild(g, sp(ma(nt, 'MAXIMUM', ma(nt, 'SUBTRACT', j, 1.), 0.)))); c = _misch(nt, fr, A, bild(g, sp(j))); c = _mal(nt, c, _bereich(nt, ma(nt, 'ABSOLUTE', q[1]), .66, .30, .22, 1.)); mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L.new(c, mu.inputs[0]); mu.inputs[1].default_value = srgb('#fff4e2')[:3]
    L.new(mu.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.4; b.inputs['Base Color'].default_value = srgb('#1a1d21'); b.inputs['Roughness'].default_value = .38; m.glut(mat_); m.vals += [(stell, 'default_value'), (stufe, 'default_value')]; return mat_, stell, stufe
def bogen(name, x, z, b, mats, m, n=36, halb=.64):
    """sichtbares Stück einer Rolle: Mitte (x, z), Breite b; UV: u quer, v = Bogenlänge in Ziffern"""
    V, F, U = [], [], []; 
    for i in range(n + 1):
        a = lerp(-halb, halb, i / n) * ZH / ZR; y = -.026 + ZR * (1 - math.cos(a)); V += [fa(x - b / 2, y, z + ZR * math.sin(a)), fa(x + b / 2, y, z + ZR * math.sin(a))]
    for i in range(n): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)); v0, v1 = lerp(-halb, halb, i / n), lerp(-halb, halb, (i + 1) / n); U += [(0, v0), (1, v0), (1, v1), (0, v1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mats); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [c for q in U for c in q]); me.polygons.foreach_set('use_smooth', [True] * n); me.update(); return m.an(link(bpy.data.objects.new(name, me)))

# ======================================================================= Formen
def _ax(ax, u, v, a): return (u, a, v) if ax == 'y' else (u, v, a) if ax == 'z' else (a, u, v)
def rund(N, ax, cu, cv, w, h, r, a0, a1, m, f=.004, k=3, nk=6, beide=True):
    """abgerundeter Quader: Rechteck w × h mit Eckradius r um (cu, cv), ausgezogen von a0 (Schauseite) bis a1, Kanten mit Radius f gerundet. ax = Ausziehachse"""
    sg = 1 if a1 > a0 else -1; f = min(f, abs(a1 - a0) * .49, w * .49, h * .49); R_ = []; q = [(f * (1 - math.sin(x)), f * (1 - math.cos(x))) for x in np.linspace(0, math.pi / 2, k + 1)]; st = [(i, a0 + sg * a) for i, a in q] + ([(i, a1 - sg * a) for i, a in q[::-1]] if beide else [(0, a1)])
    for i, a in st: R_.append([_ax(ax, cu + u, cv + v, a) for u, v in rrect_poly(w - 2 * i, h - 2 * i, max(r - i, .0006), nk)])
    n = len(R_[0]); V = [p for x in R_ for p in x]; N.add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(R_) - 1) for i in range(n)], m, True); N.add(R_[0], [tuple(range(n))], m); N.add(R_[-1], [tuple(range(n))[::-1]], m); return N
def rahmen(N, cx, cz, w, h, r, wi, hi, ri, y0, y1, yi, m, f=.005, k=3, nk=8, dx=0., dz=0.):
    """Rahmen (Schauseite y0): außen w × h, Öffnung wi × hi (um dx, dz versetzt); außen bis y1, innen bis yi"""
    R_ = []
    def ring(w_, h_, r_, y, dx=0., dz=0.): R_.append([(cx + dx + u, y, cz + dz + v) for u, v in rrect_poly(w_, h_, max(r_, .0006), nk)])
    ring(w, h, r, y1)
    for x in np.linspace(0, math.pi / 2, k + 1): ring(w - 2 * f * (1 - math.cos(x)), h - 2 * f * (1 - math.cos(x)), r - f * (1 - math.cos(x)), y0 + f * (1 - math.sin(x)))
    a = len(R_)
    for x in np.linspace(0, math.pi / 2, k + 1): ring(wi + 2 * f * (1 - math.sin(x)), hi + 2 * f * (1 - math.sin(x)), ri + f * (1 - math.sin(x)), y0 + f * (1 - math.cos(x)), dx, dz)
    ring(wi, hi, ri, yi, dx, dz); n = len(R_[0]); V = [p for x in R_ for p in x]; fl = lambda j: [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    N.add(V, [q for j in range(len(R_) - 1) if j != a - 1 for q in fl(j)], m, True); N.add(R_[a - 1] + R_[a], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m); return N
_T = {}
def schrift(N, text, x, y, z, gr, m, datei=IT6, ort='l', weite=1.):
    """Schrift als ebene Fläche auf der Schauseite; gr = Schriftgrad in m, (x, z) = Grundlinie; gibt die Breite zurück"""
    k = (text, datei, weite)
    if k not in _T:
        cu = bpy.data.curves.new('m02b_t', 'FONT'); cu.body = text; cu.font = bpy.data.fonts.load(f'{D}/{datei}', check_existing=True); cu.size = 1.; cu.space_character = weite; cu.resolution_u = 8; o = link(bpy.data.objects.new('m02b_t', cu)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        _T[k] = (np.array([v.co[:2] for v in me.vertices]), [tuple(p.vertices) for p in me.polygons]); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    P, F = _T[k]; P = P * gr; b = P[:, 0].max(); P = P - [b if ort == 'r' else (b + P[:, 0].min()) / 2 if ort == 'm' else P[:, 0].min(), 0]; N.add([(x + u, y, z + v) for u, v in P], F, m); return b
def weich(P, n=14):
    """glatte Kurve durch Punkte (zentripetale Catmull-Rom), n Schritte je Stück"""
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; A = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; t0 = 0.; t1 = t0 + np.linalg.norm(b - a) ** .5; t2 = t1 + np.linalg.norm(c - b) ** .5; t3 = t2 + np.linalg.norm(d - c) ** .5
        for t in np.linspace(t1, t2, n, endpoint=False): a1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; a2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; a3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d; b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2; b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3; A.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return [tuple(p) for p in A] + [tuple(P[-2])]

# ======================================================================= Zapfpistole und Schlauch
def pistole(N, q, farbe, ST):
    """Zapfpistole an der Seite q (−1 links, 1 rechts): hängt mit dem Auslaufrohr in der Halterung, Schlauch unten. Gibt Schlauchanfang und -richtung zurück"""
    alu, sw, gu, hebel = ST; yaw, nei = math.radians(24), math.radians(17); e1 = np.array((-q * math.cos(yaw), math.sin(yaw), 0.)); zz = np.array((0, 0, 1.)); A = e1 * math.sin(nei) + zz * math.cos(nei); B = e1 * math.cos(nei) - zz * math.sin(nei); Cc = np.cross(A, B); P0 = np.array((q * .578, -.105, .872)); w = lambda a, b, c=0.: tuple(P0 + A * a + B * b + Cc * c)
    def koerper(prof, m, n=20, e=2.6):
        """prof: (a, b, halbe Dicke quer, halbe Dicke in b)"""
        V = []
        for a, b, hc, hb in prof:
            for i in range(n): t = TAU * i / n; c, s = math.cos(t), math.sin(t); V.append(w(a, b + math.copysign(abs(s) ** (2 / e), s) * hb, math.copysign(abs(c) ** (2 / e), c) * hc))
        K = len(prof); N.add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(K - 1) for i in range(n)] , m, True); N.add(V[:n], [tuple(range(n))], m); N.add(V[-n:], [tuple(range(n))], m)
    # Drehgelenk, Sechskant, Knickschutz
    N.zyl(w(-.012, 0), w(.004, 0), .0185, alu, 24); N.zyl(w(-.036, 0), w(-.013, 0), .0205, hebel, 6); N.zyl(w(-.050, 0), w(-.037, 0), .0165, alu, 24); [N.zyl(w(-.056 - i * .012, 0), w(-.064 - i * .012, 0), .0205 - i * .0005, gu, 20) for i in range(5)]; N.zyl(w(-.125, 0), w(-.050, 0), .0170, gu, 20)
    # Ventilkörper aus Guss, darüber die farbige Schutzhülle
    koerper([(.0, .0, .0150, .0150), (.012, .0, .0165, .0165), (.05, .0, .0165, .0170), (.10, .0, .0170, .0180), (.128, .004, .0215, .0240), (.16, .008, .0250, .0300), (.200, .006, .0250, .0290), (.226, .003, .0215, .0225), (.245, .003, .0165, .0170)], alu)
    koerper([(.006, -.006, .0120, .0100), (.010, -.007, .0195, .0165), (.05, -.007, .0210, .0180), (.10, -.007, .0215, .0190), (.130, -.007, .0245, .0225), (.165, -.007, .0275, .0260), (.205, -.007, .0270, .0250), (.232, -.006, .0225, .0190), (.240, -.004, .0140, .0110)], farbe, 24, 3.2)
    [N.zyl(w(.166, .032, -s), w(.166, .032, s), .0060, hebel, 14) for s in (.0285,)]; N.zyl(w(.150, .034), w(.150, .046), .0135, alu, 20)
    # Hebel und Schutzbügel
    H_ = weich([(.166, .034), (.135, .050), (.085, .054), (.040, .046), (.010, .044)], 5); n = len(H_); V = []
    for a, b in H_: V += [w(a, b - .0022, -.0105), w(a, b - .0022, .0105), w(a, b + .0022, .0105), w(a, b + .0022, -.0105)]
    N.add(V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)] + [(0, 1, 2, 3), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)], hebel)
    G_b = weich([(.205, .026), (.198, .060), (.165, .082), (.110, .088), (.050, .086), (.005, .074), (-.004, .040), (.004, .012)], 6)
    for s in (-.0085, .0085): N.zug([w(a, b, s) for a, b in G_b], .0052, sw, 10)
    [N.zyl(w(a, b, -.0085), w(a, b, .0085), .0038, sw, 8) for a, b in G_b[8:-8:9]]; N.box((.004, .004, .004), w(.10, .054), hebel)
    # Auslaufrohr mit Bogen in die Halterung, Schwappschutz
    R_ = .052; b0 = math.radians(73); K_ = [(.236, .003)] + [(.240 + R_ * math.sin(x), .003 + R_ * (1 - math.cos(x))) for x in np.linspace(0, b0, 12)]; ta, tb = math.cos(b0), math.sin(b0); a, b = K_[-1]; K_ += [(a + ta * l, b + tb * l) for l in (.03, .10)]; N.zug([w(*p) for p in K_], .0112, alu, 18)
    mitte = lambda l: (a + ta * l, b + tb * l); [N.zyl(w(*mitte(-.004 + i * .009)), w(*mitte(.002 + i * .009)), .0275 - .002 * abs(i - 1), gu, 26) for i in range(3)]; return np.array(w(-.125, 0)), -A, np.array(w(*mitte(.030))), A * ta + B * tb
def schlauch(m, q, P, richt, gu, schw):
    """hängender Schlauch von der Pistole zum Ausleger; ein zweiter Formschlüssel lässt ihn im Wind leicht schwingen"""
    p = P + richt * .05; K = [tuple(P), tuple(p), (q * .612, -.150, .60), (q * .588, -.165, .42), (q * .545, -.110, .305), (q * .530, .010, .275), (q * .545, .120, .335), (q * .580, .172, .52), (q * .606, .172, .85), (q * .612, .170, 1.25), (q * .612, .170, 1.500)]; a = weich(K, 11); W_ = np.array(a); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(W_, axis=0), axis=1))]); u = L_ / L_[-1]; h = (np.sin(math.pi * u) ** 2)[:, None]
    N = Netz('m02b_schlauch'); N.X = lage((0, Y0, 0), s=S); N.zug(a, .0142, gu, 18); me = N.netz(); o = m.an(link(bpy.data.objects.new('m02b_schlauch', me))); o.shape_key_add(name='Basis')
    for i, r in enumerate(((.017, .006, .002), (.002, .020, .003))):
        M_ = Netz('x'); M_.X = N.X; M_.zug([tuple(x) for x in W_ + h * np.array(r)], .0142, gu, 18); k = o.shape_key_add(name=f'wind{i}'); k.slider_min = -2; k.slider_max = 2; k.data.foreach_set('co', np.concatenate(M_.V).ravel()); k.value = 0.; schw.append((k, q, i)); m.vals.append((k, 'value'))
    return o

# ======================================================================= Säule
def saeule(m):
    X = lage((0, Y0, 0), s=S); N, K, T = Netz('m02b_saeule'), Netz('m02b_technik'), Netz('m02b_schrift')
    for n in (N, K, T): n.X = X
    la = lack('m02b_lack', '#141b22'); la2 = lack('m02b_lack2', '#1a232b', .34, .7); ed = stahl('m02b_edel_z', achse=2); ex = stahl('m02b_edel_x', achse=0); gl = lack('m02b_blende', '#06080a', .13, 1., False, .10); sw = plaste('m02b_schwarz', '#0d0f11', .42); gu = plaste('m02b_gummi', '#101113', .36, .5); alu = stahl('m02b_guss', '#a3a8ad', 2, .36, 0); hebel = stahl('m02b_hebel', '#c6cacd', 0, .24, 0); tief = plaste('m02b_tief', '#050607', .7, 0., .2); gruen = plaste('m02b_gruen', '#12703a', .36); dkl = plaste('m02b_diesel', '#15181b', .34)
    beton = betonnass(); ws = m.glut(leucht('m02b_weiss', '#fff6ea', 3.0)); gr = m.glut(leucht('m02b_grau', '#c9d6e4', 1.5)); led = m.glut(leucht('m02b_led', '#eaf3ff', 9.)); gn = m.glut(leucht('m02b_bereit', '#3dff9a', 4.)); blau = m.glut(leucht('m02b_karte', '#6fb6ff', 3.)); lcd = m.glut(leucht('m02b_lcd', '#9fc7e6', .55)); druck = M('m02b_druck', '#d9dde0', .5); dr2 = M('m02b_druck2', '#15181b', .5)
    # Insel, Sockel, Korpus
    rund(N, 'z', 0, .20, 2.36, .92, .06, .055, .0, beton, .010); rund(N, 'x', -.246, .0530, .034, .0095, .003, -1.165, 1.165, ex, .0015); rund(N, 'z', 0, .22, 1.06, .56, .02, .064, .055, ex, .003); rund(N, 'z', 0, .26, .74, .44, .02, .130, .064, ex, .004); rund(N, 'x', .020, .1305, .012, .005, .002, -.35, .35, m.glut(leucht('m02b_fuss', '#dbe8ff', 14.)), .0004)
    rund(N, 'z', 0, .26, .800, .52, .030, 1.500, .134, la, .006); rund(N, 'y', 0, .268, .752, .236, .012, -.009, .0, la2, .004); [rund(N, 'y', 0, .172 + i * .013, .34, .006, .0029, -.0105, -.009, tief, .0005) for i in range(4)]; N.zyl((.325, -.009, .345), (.325, -.014, .345), .0085, ed, 20); N.box((.0022, .002, .010), (.325, -.0148, .345), tief)
    # Bedienfeld: Bildschirm, Kartenschlitz, Tastenfeld
    zb = .520; rahmen(N, 0, zb, .764, .236, .014, .728, .200, .009, -.020, .0, -.004, ex, .003); rund(N, 'y', 0, zb, .728, .200, .009, -.0045, .0, gl, .0004)
    rund(K, 'y', -.232, zb, .218, .150, .008, -.0125, -.004, sw, .003); rund(K, 'y', -.232, zb + .006, .188, .108, .003, -.0136, -.0125, lcd, .0004); schrift(T, 'Bitte an der', -.232, -.0142, zb + .022, .026, dr2, IT6, 'm'); schrift(T, 'Kasse zahlen', -.232, -.0142, zb - .012, .026, dr2, IT6, 'm')
    rund(K, 'y', .000, zb + .020, .150, .080, .008, -.022, -.004, sw, .005); rund(K, 'y', .000, zb + .022, .094, .0065, .003, -.0232, -.022, tief, .0004); rund(K, 'y', .000, zb + .046, .094, .0045, .002, -.0230, -.022, blau, .0004); rund(K, 'y', .000, zb - .058, .110, .030, .006, -.013, -.004, ex, .003); rund(K, 'y', .000, zb - .060, .086, .007, .003, -.0140, -.013, tief, .0004)
    x0, z0 = .150, zb + .060; rund(K, 'y', x0 + .0815, zb, .214, .172, .008, -.0125, -.004, ex, .003); sonder = {(3, 0): ('#a8231d', 'Abbruch'), (3, 1): ('#c79a1c', 'Korrektur'), (3, 2): ('#1b7a3d', 'OK')}
    for i in range(4):
        for j in range(4):
            s_ = sonder.get((i, j)); x, z = x0 + i * .050 + (.008 if i == 3 else 0) - .0095, z0 - j * .040; rund(K, 'y', x, z, .046 if s_ else .040, .031, .005, -.0205, -.0125, plaste('m02b_t' + s_[1], s_[0], .4) if s_ else stahl('m02b_taste', '#c2c6ca', 0, .30, 0), .0028)
            tx = s_[1] if s_ else (['1', '2', '3'][i] if j == 0 else ['4', '5', '6'][i] if j == 1 else ['7', '8', '9'][i] if j == 2 else ['*', '0', '#'][i]) if i < 3 else 'F'; g_ = .0085 if s_ else .022; schrift(T, tx, x, -.0211, z - g_ * .36, g_, druck if s_ else dr2, IT6, 'm')
    # Anzeige: Edelstahlrahmen, schwarze Blende mit Fenster für die Rollen
    zc, zp = 1.018, .952; rahmen(N, 0, zc, .792, .706, .034, .738, .652, .016, -.066, .0, -.040, ex, .009, 4); rahmen(N, 0, zc, .740, .654, .016, .704, .312, .010, -.046, -.020, .040, gl, .0025, 3, 8, 0, zp - zc)
    N.box((.72, .004, .40), (0, .045, zp), tief); xs = [-.260, -.052, .104, .260]; xk = (xs[0] + xs[1]) / 2; stell = []
    for i, x in enumerate(xs): mt, a, b = rollenstoff(m, i); bogen(f'm02b_rolle{i}', x, zp, ZB - .006, mt, m); stell.append((a, b))
    for x in (xs[0] - ZB / 2 - .006, xk - .029, xk + .029, xs[1] + ZB / 2 + .002, xs[2] + ZB / 2 + .002, xs[3] + ZB / 2 + .006): N.box((.005, .05, .36), (x, .006, zp), tief)
    N.box((.054, .004, .36), (xk, .012, zp), tief); schrift(T, ',', xk - .001, -.026, zp - .1138, .355, ws, BC, 'm')
    schrift(T, 'Diesel', -.345, -.0482, 1.196, .118, ws, IT8, 'l', 1.035); schrift(T, '€ je Liter', .345, -.0482, 1.196, .066, gr, IT6, 'r'); N.box((.690, .0016, .0022), (0, -.0470, 1.158), gr); schrift(T, 'Zapfpistole entnehmen', -.345, -.0482, .726, .030, gr, IT6); K.dreh([(0.0001, -.003), (.006, -.002), (.0085, 0)], (.336, -.0470, .7365), gn, 20, (0, 1, 0)); schrift(T, 'bereit', .319, -.0482, .726, .030, gr, IT6, 'r')
    for sx in (-1, 1):
        for sz in (-1, 1): K.zyl((sx * .3825, -.0665, zc + sz * .33), (sx * .3825, -.069, zc + sz * .33), .0052, hebel, 14); K.box((.0062, .0016, .0012), (sx * .3825, -.0694, zc + sz * .33), tief, 0., (0, .5 * sx, 0))
    # Kopf mit Regenschirmkante und Leuchtleiste
    rund(N, 'x', .185, 1.452, .620, .092, .022, -.404, .404, la, .006); rund(N, 'x', -.118, 1.4045, .010, .0045, .002, -.360, .360, led, .0004); N.box((.74, .020, .004), (0, -.110, 1.405), sw)
    # Seitensäulen, Querholm, Ausleger, Halterungen, Pistolen, Schläuche
    rund(N, 'x', .170, 1.690, .230, .090, .018, -.500, .500, la, .006); rund(N, 'x', .0535, 1.690, .004, .006, .0018, -.44, .44, m.glut(leucht('m02b_holm', '#c9d6e4', .45)), .0004); schw = []
    for q, f in ((-1, dkl), (1, gruen)):
        xs_ = q * .4475; rund(N, 'z', xs_, .170, .082, .270, .014, 1.645, .064, ed, .003); rund(N, 'y', xs_, 1.35, .030, .30, .010, .0335, .035, tief, .0005); rund(N, 'z', xs_, .170, .100, .290, .012, .092, .064, ex, .004)
        for z in (.20, .62, 1.56): N.zyl((xs_, .035, z), (xs_, .0322, z), .0060, hebel, 14); N.box((.0070, .0012, .0014), (xs_, .0318, z), tief, 0., (0, .6 + z, 0))
        a, ri, k, kr = pistole(K, q, f, (alu, sw, gu, hebel)); kr = kr / np.linalg.norm(kr)
        rund(K, 'y', q * .4480, 1.075, .094, .250, .016, -.075, .035, sw, .010, 4); rund(K, 'y', q * .4480, 1.012, .070, .070, .006, -.0762, -.075, druck, .0004)       # Halterung mit Sortenschild
        if q < 0: rahmen(K, q * .4480, 1.012, .056, .056, .003, .050, .050, .001, -.0770, -.0762, -.0764, dr2, .0003, 1, 2)
        else: K.ring(.0272, (q * .4480, -.0768, 1.012), dr2, .0014, 40, 6, (0, 1, 0))
        schrift(T, 'B7' if q < 0 else 'E5', q * .4480, -.0772, 1.012 - .0098, .027, dr2, IT8, 'm'); p1 = k - kr * .004; p2 = k + kr * .055; K.zyl(tuple(p1), tuple(p2), .0215, sw, 28, .026); K.zyl(tuple(p1 - kr * .003), tuple(p1), .0235, gu, 28)
        K.zyl((q * .500, -.040, .905), (q * .558, -.085, .897), .0065, hebel, 12); K.ring(.0225, (q * .5735, -.0975, .8945), gu, .0052, 28, 8, (q * -.27, .12, .95)); rund(K, 'y', q * .489, .905, .012, .050, .003, -.050, .035, ed, .002)     # untere Auflage
        arm = weich([(q * .470, .170, 1.690), (q * .560, .170, 1.692), (q * .600, .170, 1.668), (q * .612, .170, 1.620), (q * .612, .170, 1.590)], 8); N.zug(arm, .0175, ed, 20); N.zyl((q * .4995, .17, 1.690), (q * .510, .17, 1.690), .034, ex, 32); K.zyl((q * .612, .17, 1.592), (q * .612, .17, 1.560), .0225, hebel, 6); K.zyl((q * .612, .17, 1.560), (q * .612, .17, 1.528), .0190, alu, 24); K.zyl((q * .612, .17, 1.530), (q * .612, .17, 1.478), .0178, gu, 20)
        m.an(schlauch(m, q, a - ri * .02, ri, gu, schw))
    m.an(N.fertig(), K.fertig(), T.fertig()); return stell, schw, gn

# ======================================================================= Regen und Verkehr
def regen(m, uhr):
    """Nieselregen: feine Leuchtstriche auf vier durchsichtigen Ebenen, laufen im Shader, kein Sprung"""
    for i, (y, br, sp, he) in enumerate(((.34, .0105, 1.55, .34), (.50, .0085, 1.35, .24), (.86, .0075, 1.10, .17), (1.06, .0060, .95, .12))):
        mt = bpy.data.materials.new(f'm02b_regen{i}'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); L = nt.links; tc = nt.nodes.new('ShaderNodeTexCoord'); q = sep(nt, tc.outputs['Object']); x = ma(nt, 'DIVIDE', ma(nt, 'MULTIPLY_ADD', q[2], .035, q[0]), br); sa = ma(nt, 'FLOOR', x)
        w = nt.nodes.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '2D'; L.new(kom(nt, sa, i * 7.3), w.inputs['Vector']); z = sep(nt, w.outputs['Color']); u = nt.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; uhr.append(u.inputs[0]); L.new(ma(nt, 'MULTIPLY_ADD', z[0], .35 * sp / .30, .85 * sp / .30), u.inputs[1])
        s_ = ma(nt, 'ADD', ma(nt, 'MULTIPLY_ADD', q[2], 1 / .30, ma(nt, 'MULTIPLY', z[1], 17.)), u.outputs[0]); w2 = nt.nodes.new('ShaderNodeTexWhiteNoise'); w2.noise_dimensions = '2D'; L.new(kom(nt, sa, ma(nt, 'FLOOR', s_)), w2.inputs['Vector']); z2 = sep(nt, w2.outputs['Color']); fr = ma(nt, 'FRACT', s_)
        l = ma(nt, 'MULTIPLY', _bereich(nt, fr, .06, .11), _bereich(nt, fr, .24, .13)); mi = ma(nt, 'MULTIPLY_ADD', z2[1], .6, .2); d = ma(nt, 'MULTIPLY', ma(nt, 'ABSOLUTE', ma(nt, 'SUBTRACT', ma(nt, 'FRACT', x), mi)), br); k = ma(nt, 'MULTIPLY', ma(nt, 'MULTIPLY', l, _bereich(nt, d, .00075, .00015)), ma(nt, 'LESS_THAN', z2[0], .34)); k = ma(nt, 'MULTIPLY', k, ma(nt, 'MULTIPLY_ADD', z2[2], .7, .3))
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = he; L.new(_mal(nt, kom(nt, .82, .91, 1.), k), e.inputs['Color']); t = nt.nodes.new('ShaderNodeBsdfTransparent'); a = nt.nodes.new('ShaderNodeAddShader'); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o_.inputs[0]); m.glut(mt)
        b = .5 if y < .95 else .40; me = bpy.data.meshes.new(f'm02b_regen{i}'); me.from_pydata([(-b, y, .0), (b, y, .0), (b, y, H - .01), (-b, y, H - .01)], [], [(0, 1, 2, 3)]); me.materials.append(mt); o = m.an(link(bpy.data.objects.new(me.name, me))); o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
def verkehr(m):
    """unscharfe Lichter fahrender Autos auf der Straße links; sie verschwinden hinter der Säule"""
    A = []
    for i, (c, he, z, r, n, tempo, ph) in enumerate((('#ffe9c4', 2.6, .404, .0165, 2, .085, .0), ('#ff2a1c', 1.5, .398, .0135, 2, -.066, .35), ('#ffe2b4', 1.9, .410, .0120, 2, .070, .62))):
        mt = bpy.data.materials.new(f'm02b_fern{i}'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); L = nt.links; uv = nt.nodes.new('ShaderNodeUVMap'); q = sep(nt, uv.outputs[0]); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = he; L.new(_mal(nt, kom(nt, *srgb(c)[:3]), _bereich(nt, q[0], 1., .84)), e.inputs['Color'])
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); a = nt.nodes.new('ShaderNodeAddShader'); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o_.inputs[0]); m.glut(mt)
        V, F, U = [], [], []
        for x in (-.021, .021):
            b = len(V); V.append((x, 0, 0)); V += [(x + r * math.cos(TAU * k / 32), 0, r * math.sin(TAU * k / 32)) for k in range(32)]
            for k in range(32): F.append((b, b + 1 + k, b + 1 + (k + 1) % 32)); U += [0, 0, 1, 0, 1, 0]
        me = bpy.data.meshes.new(f'm02b_fern{i}'); me.from_pydata(V, [], F); me.materials.append(mt); me.uv_layers.new(name='UVMap').data.foreach_set('uv', U); me.update(); o = m.an(link(bpy.data.objects.new(me.name, me)), bewegt=True); o.visible_shadow = o.visible_diffuse = False; A.append((o, z, tempo, ph, 1.165 - i * .004))
    def stell(t):
        for o, z, v, ph, y in A: u = (t * v / .58 + ph) % 1.; x = -.43 + .58 * u; k = ss(-.43, -.38, x) * ss(.13, .05, x); o.location = (x, y, z); o.scale = (max(k, .001),) * 3
    return stell

def bau():
    m = Mini(14); uhr = []
    huelle(m, huelle_mat()); me = bpy.data.meshes.new('m02b_boden'); me.from_pydata([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, T, 0), (-W / 2, T, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m.glut(nassboden(uhr))); m.an(link(bpy.data.objects.new('m02b_boden', me)))
    stell, schw, gn = saeule(m); regen(m, uhr); fahrt = verkehr(m); m.vals += [(k, 'default_value') for k in uhr]
    m.lampe((.02, .24, 1.20), (0, .60, .42), .62, 24., '#eaf2ff', .34); m.lampe((-.45, 1.00, .80), (-.10, .62, .45), .22, 9., '#ff9c4e'); m.lampe((.45, 1.02, .86), (.12, .62, .45), .22, 8., '#8db6ff')
    m.lampe((-.47, .12, .50), (-.02, .62, .42), .09, 5., '#dfeaff', .75); m.lampe((.47, .16, .50), (.05, .62, .42), .09, 3.6, '#ffd9b0', .75)
    def bewegung(t):
        for (a, b), p, w in zip(stell, rollen(t), wisch(t)): a.default_value = p; b.default_value = w
        for k in uhr: k.default_value = t
        for k, q, i in schw: k.value = (.55 * math.sin(t * 1.13 + q * .8 + i * 1.7) + .30 * math.sin(t * 1.87 + q * 2.1 + i)) * (1. if i else .8)
        fahrt(t); m.glut_setzen(gn, 2.6 + 1.6 * math.sin(t * 2.4))
    def nah(t):
        """ruhiger Bogen von links nach vorn und dabei leicht näher heran (von t = −1 bis 8 gleichmäßig, davor und danach steht die Kamera)"""
        u = max(-.2, min(1.6, t / 5.)); b = 1.325 - .057 * u; d = b / .466; x = -.70 + .42 * u; return fa(x, -.03 - math.sqrt(max(.1, d * d - x * x)), 1.10), fa(.0, -.03, .885 + .015 * u), 43.5
    m.bewegung = bewegung; m.kam['nah'] = nah; m.fokus = lambda t: fa(0., -.05, .95); m.blende = 22.; bewegung(0.); return m     # fokus: Schärfepunkt auf der Anzeige


if __name__ == '__main__' and 'hinten' in sys.argv: P_ = platz(); hinten_rendern(*[int(x) for x in sys.argv[3:5]])
