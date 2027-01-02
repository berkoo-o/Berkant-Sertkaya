# Oktober, zweite Szene: Einkaufsstraße spät am Abend nach Regen, drei Ladenfronten schräg gesehen. Links ein Schuhladen mit gesprungener Scheibe und flackerndem Licht,
# in der Mitte ein Modeladen, vor dem bei t = 1,55 bis 1,95 der Rollladen herunterrauscht, rechts ein dritter Laden und der Durchblick auf die ferne Stadt.
# Gebaut in echten Metern in der Zeile (x entlang der Häuser, y ins Haus hinein, Straße y < 0, z oben); das Leerobjekt m10b_zeile setzt sie schräg und verkleinert ins Fach.
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rb import *
from netzbau import *
S, WINKEL, P0 = .075, math.radians(57.5), (-.50, .06)          # 1 m = 0,075 Fachbreiten
_c, _s = math.cos(WINKEL), math.sin(WINKEL)
fa = lambda x, y, z=0.: (P0[0] + S * (x * _c - y * _s), P0[1] + S * (x * _s + y * _c), S * z)   # Zeile (m) → Fach
PF = (4.42, 4.72, 8.42, 8.72, 11.68, 12.00, 13.36, 13.72)       # Pfeilerkanten: Laden A 4,72–8,42 · B 8,72–11,68 · C 12,00–13,36
GL, STURZ, BAND, SIMS = .27, 2.74, 3.06, 3.62                   # Glasebene, Unterkante Rollkasten, Unterkante Leuchtband, Oberkante Band
YR, ZU = .100, 1.95                                             # Rollladenebene, Aufsetzen

# ======================================================================= Stoffe (Muster in m, Reliefhöhen mal S, weil Bump in Weltmaßen rechnet)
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
def rel(nt, h, hoehe, vor=None): return _bump(nt, h, 1., hoehe * S, vor)
def ton(c, f): return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * f))) for v in hexrgb(c))
def stoff(name, c, rau=.6, metal=0., fleck=.18, sc=3., korn=.0006, ksc=70., coat=0., spek=.4, streif=0., rv=None):
    """einfache Oberfläche mit Flecken, wechselnder Rauheit und feinem Korn"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _misch(nt, _rau(nt, o, sc, 5, .3, .7), c, ton(c, 1 - fleck))
        if streif: k = _mal(nt, k, _rau(nt, _map(nt, (5, 5, .35)), 1., 5, .36, .72, 1.04, 1 - streif))
        L.new(k, b.inputs['Base Color']); L.new(_rau(nt, o, sc * 1.7, 4, .3, .7, max(.03, rau - (rv or .10)), min(1, rau + (rv or .08))), b.inputs['Roughness']); b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Specular IOR Level'].default_value = spek
        if korn: L.new(rel(nt, _rau(nt, o, ksc, 3, .3, .7), korn), b.inputs['Normal'])
    return G_('m10b_' + name, f)
def naturstein():
    """Fassadenplatten 1,2 × 0,6 m mit schattigen Fugen, Regenfahnen"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); s = sep(nt, o); q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = .5; L.new(kom(nt, ma(nt, 'ADD', s[0], s[1]), s[2], 0.), q.inputs['Vector'])
        for n, v in (('Scale', 1.), ('Brick Width', 1.2), ('Row Height', .56), ('Mortar Size', .006), ('Mortar Smooth', .1), ('Color1', srgb('#8d8478')), ('Color2', srgb('#766d63')), ('Mortar', srgb('#1d1b19'))): q.inputs[n].default_value = v
        k = _mal(nt, q.outputs['Color'], _rau(nt, _map(nt, (1.2, 1.2, 5)), 1.6, 7, .3, .7, .80, 1.10)); k = _mal(nt, k, _rau(nt, _map(nt, (4, 4, .22)), 1., 5, .38, .72, 1.03, .66)); L.new(k, b.inputs['Base Color'])
        L.new(_rau(nt, _map(nt, (4, 4, .22)), 1., 5, .38, .72, .62, .30), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .4; L.new(rel(nt, _rau(nt, o, 42, 4, .3, .7), .0012, rel(nt, ma(nt, 'SUBTRACT', 1., q.outputs['Fac']), .006)), b.inputs['Normal'])
    return G_('m10b_naturstein', f)
def nassstein():
    """Pflasterplatten nach dem Regen: jede Platte in eigenem Ton, Pfützenfilm spiegelt fast glatt, dazwischen feucht und rau"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); g = nt.nodes.new('ShaderNodeNewGeometry'); pf = _rau(nt, _map(nt, (.8, 1.25, 1)), .62, 5, .40, .60, 0, 1, .4)
        k = _misch(nt, g.outputs['Random Per Island'], '#6a6764', '#46464a'); k = _mal(nt, k, _rau(nt, o, 55, 3, .3, .7, .72, 1.22)); k = _mal(nt, k, _rau(nt, o, 1.1, 5, .3, .7, .8, 1.1)); L.new(_mal(nt, k, _bereich(nt, pf, 0, 1, 1., .50)), b.inputs['Base Color'])
        tn = nt.nodes.new('ShaderNodeTexCoord'); fl = _bereich(nt, sep(nt, tn.outputs['Normal'])[2], .80, .97, 0, 1); L.new(ma(nt, 'ADD', ma(nt, 'ADD', _bereich(nt, pf, 0, 1, .21, .045), _rau(nt, o, 7, 4, .4, .7, 0., .08)), ma(nt, 'MULTIPLY', ma(nt, 'SUBTRACT', 1., fl), .5)), b.inputs['Roughness']); L.new(ma(nt, 'MULTIPLY', fl, .75), b.inputs['Specular IOR Level']); L.new(ma(nt, 'MULTIPLY', fl, .25), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .05
        h = ma(nt, 'MULTIPLY', _rau(nt, o, 60, 4, .3, .7), _bereich(nt, pf, 0, 1, 1., .06)); L.new(rel(nt, h, .0010, rel(nt, _rau(nt, o, 5., 3, .3, .7), .0014)), b.inputs['Normal'])
    return G_('m10b_nassstein', f)
def glas(name, tint=(.93, .96, .96), st=.95, grund=.035, rau=.008, welle=.0010, voll=0.):
    """Scheibe ohne Brechung: durchsichtig, spiegelt nach Blickwinkel; voll = Anteil matter Kante (Splitter)"""
    m = bpy.data.materials.get('m10b_' + name)
    if m: return m
    m = bpy.data.materials.new('m10b_' + name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = rau
    fr = N.new('ShaderNodeFresnel'); ge = N.new('ShaderNodeNewGeometry'); L.new(ma(nt, 'MULTIPLY_ADD', ge.outputs['Backfacing'], 1 / 1.6 - 1.6, 1.6), fr.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(ma(nt, 'MULTIPLY_ADD', fr.outputs[0], st, grund), mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); aus = mx.outputs[0]
    if welle: L.new(rel(nt, _rau(nt, _map(nt, (1, 1, 1)), 1.3, 2, .2, .8), welle), g.inputs['Normal'])
    if voll: d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.85, .93, .94, 1); m2 = N.new('ShaderNodeMixShader'); m2.inputs[0].default_value = voll; L.new(aus, m2.inputs[1]); L.new(d.outputs[0], m2.inputs[2]); aus = m2.outputs[0]
    L.new(aus, o.inputs[0]); return m
def rissstoff():
    """Bruchlinie im Glas: streut Licht von vorn und von hinten"""
    m = bpy.data.materials.get('m10b_riss')
    if m: return m
    m = bpy.data.materials.new('m10b_riss'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); a = N.new('ShaderNodeBsdfTranslucent'); a.inputs[0].default_value = (.95, 1, 1, 1); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.9, .96, .97, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .25
    x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .35; y = N.new('ShaderNodeMixShader'); y.inputs[0].default_value = .30; L.new(a.outputs[0], x.inputs[1]); L.new(d.outputs[0], x.inputs[2]); L.new(x.outputs[0], y.inputs[1]); L.new(g.outputs[0], y.inputs[2]); L.new(y.outputs[0], o.inputs[0]); return m
def lamellenstoff(schlitz=False):
    """pulverbeschichtetes Aluminium, jede Lamelle mit eigenen Kratzern und Schmutz (Zufall je Objekt)"""
    def f(nt, b):
        L = nt.links; i = nt.nodes.new('ShaderNodeObjectInfo'); tc = nt.nodes.new('ShaderNodeTexCoord'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'ADD'; L.new(tc.outputs['Object'], v.inputs[0]); L.new(kom(nt, ma(nt, 'MULTIPLY', i.outputs['Random'], 37.), 0., ma(nt, 'MULTIPLY', i.outputs['Random'], 19.)), v.inputs[1]); o = v.outputs[0]
        k = _misch(nt, _rau(nt, o, 1.2, 6, .35, .72), '#b9bfc4', '#9ca2a8'); k = _mal(nt, k, ma(nt, 'MULTIPLY_ADD', i.outputs['Random'], .08, .96)); L.new(k, b.inputs['Base Color']); b.inputs['Metallic'].default_value = .30; L.new(_rau(nt, o, 1.4, 4, .3, .7, .32, .42), b.inputs['Roughness']); L.new(rel(nt, _rau(nt, o, 2.2, 2, .3, .7), .0012), b.inputs['Normal'])
    def g(nt, b):
        f(nt, b); q = sep(nt, _map(nt, (1, 1, 1))); u = ma(nt, 'FRACT', ma(nt, 'DIVIDE', ma(nt, 'ADD', q[0], 20.), .168)); k = ma(nt, 'MULTIPLY', ma(nt, 'MULTIPLY', ma(nt, 'LESS_THAN', ma(nt, 'ABSOLUTE', ma(nt, 'SUBTRACT', u, .5)), .32), ma(nt, 'LESS_THAN', ma(nt, 'ABSOLUTE', q[2]), .0092)), ma(nt, 'LESS_THAN', ma(nt, 'ABSOLUTE', q[0]), 1.34)); nt.links.new(ma(nt, 'SUBTRACT', 1., k), b.inputs['Alpha'])
    return G_('m10b_lamelle' + ('_schlitz' if schlitz else ''), g if schlitz else f)
def dielen(name, hell, dunkel, rau=.35):
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = .37; L.new(o, q.inputs['Vector'])
        for n, v in (('Scale', 1.), ('Brick Width', 1.4), ('Row Height', .16), ('Mortar Size', .002), ('Color1', srgb(hell)), ('Color2', srgb(dunkel)), ('Mortar', srgb('#1a120c'))): q.inputs[n].default_value = v
        L.new(_mal(nt, q.outputs['Color'], _rau(nt, _map(nt, (1.2, 14, 14)), 1.5, 6, .3, .7, .78, 1.1)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rau
    return G_('m10b_' + name, f)
def holz(name, hell, dunkel, rau=.45):
    def f(nt, b):
        L = nt.links; L.new(_misch(nt, _rau(nt, _map(nt, (.8, 16, 16)), 1.4, 7, .32, .68, 0, 1, .6), dunkel, hell), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rau; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .10
    return G_('m10b_' + name, f)
def acryl(name, c, st, mx, mz, hb, hh, teil=1.1):
    """hinterleuchtetes Acrylglas: zur Kante hin dunkler, dahinter ahnt man die Leuchtstäbe; ein Feld ist etwas matter"""
    m = bpy.data.materials.new('m10b_' + name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .12; ad = N.new('ShaderNodeMixShader'); ad.inputs[0].default_value = .05; q = sep(nt, _map(nt, (1, 1, 1)))
    u = ma(nt, 'ABSOLUTE', ma(nt, 'DIVIDE', ma(nt, 'SUBTRACT', q[mx[0]], mx[1]), hb)); w = ma(nt, 'ABSOLUTE', ma(nt, 'DIVIDE', ma(nt, 'SUBTRACT', q[2], mz), hh)); k = ma(nt, 'MULTIPLY', _bereich(nt, w, 1.05, .1, .34, 1.), _bereich(nt, u, 1.02, .80, .55, 1.)); k = ma(nt, 'MULTIPLY', k, ma(nt, 'MULTIPLY_ADD', ma(nt, 'COSINE', ma(nt, 'MULTIPLY', q[mx[0]], TAU / teil * 2)), .10, .90)); k = ma(nt, 'MULTIPLY', k, ma(nt, 'MULTIPLY_ADD', ma(nt, 'SINE', ma(nt, 'MULTIPLY', ma(nt, 'FLOOR', ma(nt, 'DIVIDE', q[mx[0]], teil)), 2.3)), .09, .91))
    L.new(_mal(nt, _misch(nt, k, ton(c, .82), c), k), e.inputs[0]); e.inputs['Strength'].default_value = st; L.new(e.outputs[0], ad.inputs[1]); L.new(g.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], o.inputs[0]); return m
def bildglut(name, arr, st):
    m = bpy.data.materials.new('m10b_' + name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(arr, 'm10b_' + name); t.extension = 'EXTEND'; e.inputs['Strength'].default_value = st; nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); return m

# ======================================================================= Bilder: ferne Stadt (unscharf) und Gegenüber für die Spiegelungen
def ferne(w=300, h=1024, hor=.092):
    """Blick die Straße hinunter: Hochhäuser im Dunst, Lichter als weiche Scheiben, nasser Boden. Zeile 0 = oben; hor = Augenhöhe von unten"""
    r = np.random.RandomState(8); H0 = round(h * (1 - hor)); z = np.linspace(0, 1, H0)[:, None, None]; A = np.zeros((h, w, 3), np.float32); A[:H0] = (np.array([.010, .016, .040]) * (1 - z) ** 1.2 + np.array([.105, .070, .085]) * z ** 2.4)
    for i, (x0, b, top) in enumerate(((150, 40, 300), (196, 34, 420), (108, 46, 470), (238, 52, 360), (64, 50, 520))):          # Türme
        c = np.array([.020, .025, .046]) * (1 + .25 * (i % 3)); A[top:H0, x0:x0 + b] = c + np.array([.05, .032, .036]) * np.linspace(0, 1, H0 - top)[:, None, None] ** 2
        for y in range(top + 8, H0 - 30, 9):
            for x in range(x0 + 3, x0 + b - 4, 6):
                if r.rand() < .27: A[y:y + 5, x:x + 4] = np.array([[1., .74, .42], [.80, .88, 1.], [1., .84, .60]][r.randint(3)]) * r.uniform(.10, .55)
    for x0, b, top, fx in ((60, 86, 650, 1), (214, 90, 600, 1)):                                                                       # Häuser der Straße
        A[top:H0, x0:x0 + b] = (.020, .018, .024)
        for y in range(top + 14, H0 - 74, 30):
            for x in range(x0 + 6, x0 + b - 8, 15):
                if r.rand() < .45: A[y:y + 17, x:x + 8] = np.array([1., .70, .38]) * r.uniform(.2, .6)
        
        for x in range(x0 + 4, x0 + b - 12, 14): A[H0 - 42:H0 - 8, x:x + 10] = np.array([[1., .74, .44], [1., .86, .66], [.7, .85, 1.]][r.randint(3)]) * r.uniform(.25, 1.)
    A = np.stack([gaussian_filter(A[..., k], (6., 5.)) for k in range(3)], 2); Y, X = np.mgrid[:h, :w]
    for x, y, q, c, st in ((166, 300, 5, (1, .12, .08), .9), (212, 420, 4, (1, .12, .08), .8), (150, H0 - 96, 13, (1, .72, .36), 1.5), (186, H0 - 70, 10, (1, .72, .36), 1.3), (206, H0 - 52, 8, (1, .76, .42), 1.1), (120, H0 - 128, 17, (1, .74, .40), 1.7), (172, H0 - 14, 8, (1, .86, .70), 1.0), (194, H0 - 10, 7, (1, .16, .10), .9), (226, H0 - 40, 9, (.55, .80, 1), .9), (140, H0 - 26, 9, (.62, .84, 1), .8), (243, H0 - 100, 14, (1, .74, .4), 1.3)):
        d = np.hypot(X - x, Y - y); k = np.clip((q + 1. - d) / 2., 0, 1) * (.80 + .20 * np.clip(d / q, 0, 1)); A += k[..., None] * np.array(c) * st * .62
    n = h - H0; ob = A[H0 - 1 - np.arange(n) * 3]; bo = np.stack([gaussian_filter(ob[..., k], (13., 2.)) for k in range(3)], 2); A[H0:] = bo * .62 + .004; return np.clip(A, 0, 4)
def gegenueber(w=640, h=512):
    """dunkle Häuserzeile gegenüber mit einzelnen hellen Fenstern und Laternen; nur in Spiegelungen zu sehen"""
    r = np.random.RandomState(3); A = np.zeros((h, w, 3), np.float32); A[:] = (.010, .012, .020)
    for x in range(10, w - 30, 46):
        for y in range(20, h - 170, 74):
            if r.rand() < .42: A[y:y + 48, x:x + 28] = np.array([[1., .70, .38], [.75, .85, 1.]][int(r.rand() < .25)]) * r.uniform(.15, .8)
    for x0, b, c in ((30, 120, (1, .82, .6)), (190, 150, (.8, .9, 1)), (380, 90, (1, .7, .5)), (500, 120, (1, .9, .75))): A[h - 130:h - 22, x0:x0 + b] = np.array(c) * .8
    A = np.stack([gaussian_filter(A[..., k], 3.) for k in range(3)], 2); return np.clip(A, 0, 4)
def bild_an(m, name, P, arr, st):
    """Bildtafel aus vier Fachpunkten (unten links, unten rechts, oben rechts, oben links, von der Kamera aus gesehen)"""
    me = bpy.data.meshes.new('m10b_' + name); me.from_pydata(P, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); s = 1. / max(1., arr.max()); bm = bildglut(name, np.where(arr * s <= .0031308, arr * s * 12.92, 1.055 * np.clip(arr * s, 1e-6, 1) ** (1 / 2.4) - .055), st / s); me.materials.append(bm); m.glut(bm); return m.an(link(bpy.data.objects.new('m10b_' + name, me)))

# ======================================================================= Hintergrund fürs Herausfliegen: nur Kamerastrahlen sehen ihn, Licht und Spiegelungen der Innenansicht bleiben dadurch unverändert
RUND = .22; UM = 2 * (T - RUND) + math.pi * RUND + W - 2 * RUND        # Bogenlänge der Innenhaut: vorn links über die Rückwand nach vorn rechts
def stadtrand(w=2568, h=1000, hor=.094):
    """abgewickelte Innenhaut: Nachthimmel mit demselben Verlauf wie die Tafel „ferne“, links und rechts der Tafel dunkle, unscharfe Häuser, unter dem Horizont die nasse Straße"""
    r = np.random.RandomState(12); pu, pz = w / UM, h / H; H0 = round(h - hor * pz); k = np.clip(1 - (H0 - 1 - np.arange(H0)) / ((1.18 - hor) * pz), 0, 1)[:, None, None]; A = np.zeros((h, w, 3), np.float32); A[:H0] = np.array([.010, .016, .040]) * (1 - k) ** 1.2 + np.array([.105, .070, .085]) * k ** 2.4
    for u, b, top, i in ((1.265, .060, .78, 0), (1.375, .048, .74, 1), (1.455, .058, .80, 2), (1.560, .044, .77, 1), (1.985, .046, .69, 1), (2.075, .056, .60, 0), (2.180, .050, .66, 2)):          # Türme: (Anfang, Breite, Höhe, Ton)
        x0, x1, y0 = round(u * pu), round((u + b) * pu), round(h - top * pz); A[y0:H0, x0:x1] = np.array([.016, .020, .037]) * (1 + .20 * i) + np.array([.05, .032, .036]) * np.linspace(0, 1, H0 - y0)[:, None, None] ** 2
        for y in range(y0 + 7, H0 - 24, 8):
            for x in range(x0 + 3, x1 - 3, 5):
                if r.rand() < .20: A[y:y + 4, x:x + 3] = np.array([[1., .74, .42], [.80, .88, 1.], [1., .84, .60]][r.randint(3)]) * r.uniform(.08, .40)
    for u, b, top in ((1.180, .130, .40), (1.310, .110, .47), (1.420, .150, .43), (1.860, .110, .486), (1.970, .086, .42), (2.056, .104, .53), (2.160, .110, .46), (2.270, .120, .50)):          # Häuser davor
        x0, x1, y0 = round(u * pu), round((u + b) * pu), round(h - top * pz); A[y0:H0, x0:x1] = (.020, .018, .024)
        for y in range(y0 + 12, H0 - 62, 28):
            for x in range(x0 + 6, x1 - 8, 12):
                if r.rand() < .34: A[y:y + 15, x:x + 6] = np.array([1., .70, .38]) * r.uniform(.12, .5)
        for x in range(x0 + 4, x1 - 9, 11): A[H0 - 36:H0 - 7, x:x + 8] = np.array([[1., .74, .44], [1., .86, .66], [.7, .85, 1.]][r.randint(3)]) * r.uniform(.10, .55)
    A = np.stack([gaussian_filter(A[..., k], 6.) for k in range(3)], 2); ob = A[H0 - 1 - np.arange(h - H0) * 3]; A[H0:] = np.stack([gaussian_filter(ob[..., k], (10., 2.)) for k in range(3)], 2) * .62 + .004
    return np.clip(A * r.normal(1., .015, (h, w, 1)), 0, 1)
def nur_kamera(o): o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = o.visible_shadow = False; return o
def nachthaut(m):
    """Innenhaut des Fachs: die Kamera sieht den Stadtrand, alle übrigen Strahlen weiter den alten dunklen Verlauf"""
    v = verlauf_mat('m10b_himmel', [(0, '#1a1722'), (.35, '#0c1120'), (1, '#04060c')], .10); nt = v.node_tree; N, L = nt.nodes, nt.links; aus = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); alt = aus.inputs[0].links[0].from_socket; A = stadtrand()
    t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(np.where(A <= .0031308, A * 12.92, 1.055 * np.clip(A, 1e-6, 1) ** (1 / 2.4) - .055), 'm10b_stadtrand'); t.extension = 'EXTEND'; e = N.new('ShaderNodeEmission'); L.new(t.outputs[0], e.inputs[0])
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(alt, mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], aus.inputs[0]); v.cycles.emission_sampling = 'NONE'
    o = huelle(m, v, None, RUND, z0=-.0022); me = o.data; n = len(me.vertices) // 2; C = np.array([q.co for q in me.vertices]); u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C[:n, :2], axis=0), axis=1))]); u /= u[-1]; uv = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): uv.data[li].uv = (0., 1.) if p.index == n - 1 else (u[vi % n], C[vi, 2] / H)
    return o
def weicher_rand(o, l, r, ob):
    """Tafel links, rechts und oben weich auslaufen lassen (Anteile der Breite bzw. Höhe)"""
    nt = o.data.materials[0].node_tree; N, L = nt.nodes, nt.links; aus = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); e = next(n for n in N if n.type == 'EMISSION'); tc = N.new('ShaderNodeTexCoord'); q = sep(nt, tc.outputs['UV'])
    mx = N.new('ShaderNodeMixShader'); L.new(ma(nt, 'MULTIPLY', ma(nt, 'MULTIPLY', _bereich(nt, q[0], 0., l), _bereich(nt, q[0], 1., 1. - r)), _bereich(nt, q[1], 1., 1. - ob)), mx.inputs[0]); L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], aus.inputs[0]); return o
def gegenhaus(m):
    """macht aus der Tafel „gegenueber“ ein Haus: Eckpfeiler, Gesimse, Dachrand, Mansarddach mit Gauben und Schornsteinen (Maße im Fach)"""
    N = Netz('m10b_gegenhaus'); st = stoff('gegenstein', '#3d3833', .8, 0, .25, 26, 0); da = stoff('gegendach', '#1d2127', .6, 0, .25, 30, 0); y0, y1 = .012, .972; ym = (y0 + y1) / 2
    N.box((.022, .022, .700), (.4875, .961, .350), st, .001); N.box((.018, .088, .700), (.4895, .056, .350), st, .001)
    N.box((.014, y1 - y0, .010), (.4915, ym, .189), st, .001); N.box((.024, y1 - y0, .010), (.4865, ym, .693), st, .001); N.box((.033, y1 - y0 + .012, .016), (.4820, ym, .706), st, .002)
    N.prisma([(.4700, .714), (.4985, .714), (.4985, .786), (.4910, .786)], y0, y1, da, 'y'); N.box((.011, y1 - y0, .005), (.4930, ym, .788), st)
    for i, y in enumerate((.14, .30, .46, .62, .78, .92)): N.box((.018, .044, .044), (.4830, y, .742), da, .001); N.box((.024, .052, .005), (.4820, y, .766), st); N.flach([(.4736, y + .015, .727), (.4736, y - .015, .727), (.4736, y - .015, .759), (.4736, y + .015, .759)], ST_['vorhang'] if i in (1, 4) else ST_['nacht'])
    for y in (.38, .70): N.box((.013, .046, .060), (.4915, y, .812), st, .001); N.box((.013, .054, .006), (.4915, y, .842), da)
    return nur_kamera(m.an(N.fertig()))

# ======================================================================= Bauteile
def loft(N, R, m, n=28, glatt=True, kappen=True):
    """Ringe [(z, rx, ry, cx, cy, falte, k, phase)] → Haut (Büsten, Kleidung)"""
    a = np.arange(n) / n * TAU; V = []
    for r in R:
        z, rx, ry, cx, cy, f, k, ph = (tuple(r) + (0., 0., 0., 0., 0.))[:8]; w = 1 + f * np.sin(k * a + ph); V.append(np.stack([cx + rx * w * np.cos(a), cy + ry * w * np.sin(a), np.full(n, z)], 1))
    K = len(R); N.add(np.concatenate(V), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(K - 1) for j in range(n)], m, glatt)
    if kappen: N.add(np.concatenate([V[0], V[-1]]), [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
def rahmen(N, x0, x1, z0, z1, y, m, b=.055, t=.09, gummi=None):
    """Fensterrahmen aus Aluminiumprofilen mit Glasleiste und Dichtung"""
    for q in ((x1 - x0, 0, (x0 + x1) / 2, z0 + b / 2), (x1 - x0, 0, (x0 + x1) / 2, z1 - b / 2)): N.box((q[0], t, b), (q[2], y, q[3]), m, .004)
    for x in (x0 + b / 2, x1 - b / 2): N.box((b, t, z1 - z0 - 2 * b - .002), (x, y, (z0 + z1) / 2), m, .004)
    if gummi:
        for z in (z0 + b + .006, z1 - b - .006): N.box((x1 - x0 - 2 * b, .03, .010), ((x0 + x1) / 2, y - .008, z), gummi)
        for x in (x0 + b + .006, x1 - b - .006): N.box((.010, .03, z1 - z0 - 2 * b - .024), (x, y - .008, (z0 + z1) / 2), gummi)
def turnschuh(N, X, oben, sohle, akz):
    """Turnschuh, Spitze nach −y, 29 cm, Sohle auf z = 0"""
    N.X = X; n = 20; a = np.arange(n) / n * TAU; T = ((-.145, .018, .030, .0), (-.132, .036, .044, .0), (-.105, .046, .056, .0), (-.065, .050, .070, .0), (-.025, .046, .090, .0), (.015, .041, .108, .0), (.06, .038, .116, .0), (.10, .036, .120, .0), (.128, .030, .112, .0), (.140, .016, .085, .0)); V = []
    for y, w, h, _ in T: c, s_ = np.cos(a), np.sin(a); V.append(np.stack([np.sign(c) * np.abs(c) ** .8 * w, np.full(n, y), .024 + (h - .024) * (.5 + .5 * np.sign(s_) * np.abs(s_) ** .7)], 1))
    K = len(T); N.add(np.concatenate(V), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(K - 1) for j in range(n)], oben, True); N.add(np.concatenate([V[0], V[-1]]), [tuple(range(n))[::-1], tuple(range(n, 2 * n))], oben)
    P = [(-w * 1.13, y * 1.03) for y, w, h, _ in T] + [(w * 1.13, y * 1.03) for y, w, h, _ in T[::-1]]; N.prisma(P[::-1], 0., .030, sohle, 'z')
    N.zug([(.030 * math.cos(q), .078 + .042 * math.sin(q), .119) for q in np.linspace(0, TAU, 14)[:-1]], .006, akz, 6, True)
    for y, h, w in ((-.055, .075, .030), (-.035, .087, .029), (-.015, .099, .028), (.005, .107, .027)): N.zyl((-w, y, h - .006), (w, y, h - .006), .0042, sohle, 6)
    for sx in (-1, 1): N.box((.004, .075, .016), (sx * .0465, -.005, .058), akz, 0, (0, sx * -.12, .10 * sx))
    N.X = Matrix()
def karton(N, X, m, lab, offen=False, deckel=None, g=(.33, .20, .12)):
    """Schuhkarton (Länge x) mit überstehendem Deckel und leerem Etikett; offen = ohne Deckel, mit Seidenpapier"""
    N.X = X; l, b, h = g
    if not offen: N.box((l, b, h - .004), (0, 0, h / 2 - .002), m, .002); N.box((l + .010, b + .010, .040), (0, 0, h - .018), deckel or m, .002)
    else:
        for q, p in (((l, b, .004), (0, 0, .002)), ((l, .004, h), (0, -b / 2 + .002, h / 2)), ((l, .004, h), (0, b / 2 - .002, h / 2)), ((.004, b - .009, h), (-l / 2 + .002, 0, h / 2)), ((.004, b - .009, h), (l / 2 - .002, 0, h / 2))): N.box(q, p, m)
    N.box((.0012, .085, .045), (-l / 2 - (.0058 if not offen else .0008), .02, h * .34), lab); N.X = Matrix()
def bueste(N, X, haut, stab, kleid, art=0, ph=0.):
    """Schneiderbüste ohne Kopf auf Ständer, mit Mantel (0), Pullover (1) oder Kleid (2)"""
    N.X = X; N.dreh([(.001, 0), (.15, 0), (.155, .008), (.15, .016), (.03, .024), (.013, .05)], (0, 0, 0), stab, 32); N.zyl((0, 0, .04), (0, 0, .82), .013, stab, 14)
    loft(N, [(.80, .10, .08), (.84, .155, .115), (.95, .172, .125), (1.06, .140, .105), (1.14, .128, .098), (1.25, .150, .115), (1.35, .168, .125), (1.43, .180, .110), (1.475, .165, .085), (1.505, .10, .065), (1.525, .060, .055), (1.60, .053, .053), (1.605, .050, .050)], haut, 32); N.dreh([(.052, 0), (.054, .010), (.040, .022), (.012, .028), (.012, .045), (.001, .050)], (0, 0, 1.605), stab, 20)
    if art == 0: R_ = [(.52, .235, .175, 0, 0, .060, 7, ph), (.70, .215, .160, 0, 0, .045, 7, ph + .1), (.90, .200, .148, 0, 0, .022, 7, ph + .2), (1.08, .172, .130, 0, 0, .012, 5, ph), (1.16, .166, .126), (1.28, .182, .138), (1.38, .200, .140), (1.44, .212, .122), (1.485, .178, .096), (1.510, .105, .075), (1.535, .080, .072), (1.565, .086, .078)]
    elif art == 1: R_ = [(.93, .186, .140, 0, 0, .02, 9, ph), (.96, .190, .143, 0, 0, .02, 9, ph), (1.10, .170, .128, 0, 0, .02, 6, ph), (1.25, .176, .134, 0, 0, .012, 5, ph), (1.38, .196, .138), (1.44, .206, .120), (1.485, .172, .094), (1.512, .100, .072), (1.55, .068, .063), (1.585, .070, .065)]
    else: R_ = [(.34, .30, .24, 0, 0, .11, 9, ph), (.55, .255, .20, 0, 0, .09, 9, ph + .1), (.78, .205, .155, 0, 0, .05, 9, ph + .2), (.98, .176, .130, 0, 0, .02, 9, ph + .2), (1.10, .143, .108), (1.16, .134, .103), (1.27, .158, .122), (1.37, .174, .130), (1.43, .172, .108), (1.455, .150, .09)]
    loft(N, R_, kleid, 40, True, False)
    if art < 2:                                                                        # Ärmel
        for sx in (-1, 1): L = .60 if art == 0 else .52; N.zug([(sx * .185, 0, 1.425), (sx * .222, .004, 1.33), (sx * .240, .012, 1.18), (sx * .247, .004, 1.02), (sx * .243, -.012, 1.43 - L)], [.050, .058, .054, .050, .046], kleid, 14)
        if art == 0: N.box((.010, .004, .80), (.012, -.158, .98), ST_['naht'], 0, (.045, 0, 0)); [N.dreh([(.001, 0), (.010, 0), (.010, .004), (.001, .005)], (-.03, -.150 - .008 * (1.3 - z), z), ST_['naht'], 10, (0, -1, 0)) for z in (.95, 1.08, 1.21)]
    N.X = Matrix()
def kleid_am_buegel(N, x, y, z, m, lang, br, ph, metall):
    """Kleidungsstück auf Bügel an einer Stange entlang x: schmal in x, breit in y"""
    N.X = lage((x, y, z), (0, 0, .06 * math.sin(ph * 3))); N.zug([(0, 0, .0), (.0, .018, .018), (0, .02, .045), (0, 0, .060), (0, -.012, .048)], .0025, metall, 5); r = [(-.055, .020, .05), (-.085, .024, br * .72), (-.13, .028, br * .98), (-.30, .030, br * .92), (-lang * .6, .032, br * .92), (-lang, .036, br * 1.0)]
    loft(N, [(q[0], q[1], q[2], .004 * math.sin(ph + q[0] * 9), 0, .10, 7, ph) for q in r[::-1]], m, 26); N.X = Matrix()
ST_ = {}

# ======================================================================= Bau
def fassade(m, E):
    """Pfeiler, Leuchtbänder, Obergeschosse"""
    N = Netz('m10b_fassade'); st = naturstein(); gr = stoff('granit', '#33363a', .18, 0, .35, 30, .0002, 90, .6, .6, rv=.04); al = ST_['alu']; dk = ST_['dunkel']; gu = ST_['gummi']
    for a, b in zip(PF[::2], PF[1::2]): N.box((b - a, .30, BAND - .42), ((a + b) / 2, .15, .40 + (BAND - .40) / 2), st, .004); N.box((b - a - .002, .33, .398), ((a + b) / 2, .145, .199), gr, .006)
    N.box((.30, 3.0, BAND), (PF[-1] - .15, 1.80, BAND / 2), st); N.box((PF[-1] - PF[0] + .06, .42, .11), ((PF[0] + PF[-1]) / 2 + .03, .07, SIMS + .055), stoff('sims', '#6d665d', .4, 0, .3, 4, .001, 60, 0, .5, .3), .012)
    N.box((PF[-1] - PF[0], .10, SIMS - BAND), ((PF[0] + PF[-1]) / 2, .20, (SIMS + BAND) / 2), dk)
    # Obergeschosse: Fensterachsen, Brüstungen, Laibungen
    z0 = SIMS + .11; AX = [(4.95 + i * 1.90, 1.12) for i in range(5)]; top = 10.4; NL = Netz('m10b_og')
    for za, zb in ((4.55, 6.75), (7.85, 9.75)):
        for i, (x, b) in enumerate(AX):
            rahmen(NL, x - b / 2, x + b / 2, za, zb, .205, dk, .05, .06); NL.box((.045, .055, zb - za - .1), (x, .205, (za + zb) / 2), dk, .003); NL.box((b + .12, .20, .045), (x, .06, za - .024), al, .006)
            NL.flach([(x - b / 2, .215, za), (x + b / 2, .215, za), (x + b / 2, .215, zb), (x - b / 2, .215, zb)], ST_['ogglas']); hell = (i, za) in ((3, 4.55), (1, 7.85)); NL.flach([(x - b / 2, .30, za), (x + b / 2, .30, za), (x + b / 2, .30, zb), (x - b / 2, .30, zb)], ST_['vorhang'] if hell else ST_['nacht'])
            if not hell and (i + int(za)) % 2: NL.prisma([(x - b / 2 + (k % 2) * .0 + k * b / 26, .262 + (.010 if k % 2 else -.008)) for k in range(27)] + [(x + b / 2, .280), (x - b / 2, .280)], za + .05, zb - .05, ST_['gardine'], 'z')
    kx = [PF[0]] + [v for x, b in AX for v in (x - b / 2, x + b / 2)] + [PF[-1]]
    for i in range(0, len(kx), 2): N.box((kx[i + 1] - kx[i], .24, top - z0), ((kx[i] + kx[i + 1]) / 2, .12, (top + z0) / 2), st)
    for x, b in AX:
        for za, zb in ((z0, 4.55), (6.75, 7.85), (9.75, top)): N.box((b, .238, zb - za - .002), (x, .121, (za + zb) / 2), st)
    N.box((PF[-1] - PF[0] + .2, .5, .16), ((PF[0] + PF[-1]) / 2, .10, top + .08), st); m.an(N.fertig(), NL.fertig(), eltern=E)
def ladenfront(m, E, x0, x1, tuer=None, riss=None):
    """Rahmen, Scheiben, Rollkasten; tuer = (x0, x1) einer Glastür, riss = Mitte des Einschlags"""
    N = Netz('m10b_front'); al = ST_['alu']; dk = ST_['dunkel']; gu = ST_['gummi']; sock = .15; ob = STURZ - .02
    N.box((x1 - x0 - .004, .16, sock), ((x0 + x1) / 2, GL + .01, sock / 2), stoff('sockel', '#24272a', .3, .3, .3, 8, .0003, 60), .006)
    feld = [(x0 + .002, x1 - .002)] if not tuer else [q for q in ((x0 + .002, tuer[0]), (tuer[1], x1 - .002)) if q[1] - q[0] > .2]
    for a, b in feld:
        rahmen(N, a, b, sock + .002, ob, GL, al, .055, .09, gu)
        if not riss: N.flach([(a + .05, GL, sock + .05), (b - .05, GL, sock + .05), (b - .05, GL, ob - .05), (a + .05, GL, ob - .05)], ST_['glas'])
    if tuer:
        a, b = tuer; rahmen(N, a + .004, b - .004, .02, 2.22, GL, al, .07, .06, gu); rahmen(N, a, b, 2.225, ob, GL, al, .055, .09, gu); N.flach([(a + .06, GL, .08), (b - .06, GL, .08), (b - .06, GL, 2.16), (a + .06, GL, 2.16)], ST_['glas']); N.flach([(a + .05, GL, 2.27), (b - .05, GL, 2.27), (b - .05, GL, ob - .05), (a + .05, GL, ob - .05)], ST_['glas'])
        N.zyl((a + .13, GL - .085, .72), (a + .13, GL - .085, 1.62), .014, ST_['edel'], 14); [N.zyl((a + .13, GL - .085, z), (a + .10, GL - .03, z), .008, ST_['edel'], 10) for z in (.80, 1.54)]
    # Rollkasten: Front, Deckel, Rücken, Boden mit Schlitz bei YR
    f0, f1 = YR - .040, YR + .325; mx = (x0 + x1) / 2; b = x1 - x0 - .004; N.box((b, .010, BAND - STURZ), (mx, f0 + .005, (BAND + STURZ) / 2), al, .002); N.box((b, f1 - f0, .010), (mx, (f0 + f1) / 2, BAND - .006), al); N.box((b, .010, BAND - STURZ - .012), (mx, f1, (BAND + STURZ) / 2), al)
    N.box((b, f1 - YR - .022, .010), (mx, (f1 + YR + .022) / 2, STURZ + .005), al); N.box((b, .016, .010), (mx, YR - .030, STURZ + .005), al); N.box((b, .004, .012), (mx, f0 - .003, STURZ + .02), dk); N.box((b, .004, .008), (mx, f0 - .003, BAND - .05), dk)
    for x in (x0 + .012, x1 - .012, mx): N.dreh([(.001, .004), (.007, .004), (.008, 0)], (x, f0, STURZ + .16), ST_['edel'], 12, (0, -1, 0))
    # Führungsschienen: U-Profil mit Bürstendichtung
    for s_, x in ((1, x0 + .003), (-1, x1 - .003)): N.box((.005, .066, STURZ - .004), (x + s_ * .0025, YR, STURZ / 2), al); N.box((.052, .006, STURZ - .004), (x + s_ * .031, YR - .030, STURZ / 2), al, .001); N.box((.052, .006, STURZ - .004), (x + s_ * .031, YR + .030, STURZ / 2), al, .001); N.box((.005, .010, STURZ - .008), (x + s_ * .054, YR - .0205, STURZ / 2), gu)
    m.an(N.fertig(), eltern=E)
def leuchtband(N, x0, x1, licht, art=0):
    """Leuchtkasten ohne Schrift über der Front: Metallrahmen, Acrylfront, Lichtkante"""
    al, dk = ST_['alu'], ST_['dunkel']; mx, b, zm = (x0 + x1) / 2, x1 - x0, (BAND + SIMS) / 2; N.box((b, .16, SIMS - BAND - .012), (mx, .055, zm), dk, .006)
    if art == 0: N.box((b - .14, .030, .30), (mx, -.040, zm), al, .004); N.box((b - .18, .012, .26), (mx, -.058, zm), licht, .004); [N.box((.010, .003, .262), (x, -.0655, zm), dk) for x in np.arange(math.ceil((x0 + .2) / 1.24) * 1.24, x1 - .1, 1.24)]
    elif art == 1: N.box((b - .10, .020, .36), (mx, -.036, zm + .02), stoff('blech', '#4a3d30', .38, .7, .2, 2, 0), .004); N.box((b - .10, .016, .022), (mx, -.036, BAND + .040), licht)
    else: N.box((b - .30, .030, .16), (mx, -.040, zm), al, .004); N.box((b - .33, .012, .13), (mx, -.058, zm), licht, .003)
def raum(N, x0, x1, tief, wand, boden, decke, rechts=None):
    """Innenraum als Schachtel hinter der Front"""
    a, b, y0, h = x0 - .02, x1 + .02, GL + .10, 2.98; N.flach([(a, y0 - .10, .02), (b, y0 - .10, .02), (b, tief, .02), (a, tief, .02)], boden); N.flach([(a, tief, .02), (b, tief, .02), (b, tief, h), (a, tief, h)], wand); N.flach([(b, y0, .02), (b, y0, h), (b, tief, h), (b, tief, .02)], rechts or wand); N.flach([(a, y0, .02), (a, tief, .02), (a, tief, h), (a, y0, h)], wand)
    N.flach([(a, YR + .34, h), (a, tief, h), (b, tief, h), (b, YR + .34, h)], decke)
def scheibe_riss(m, E, x0, x1, z0, z1, cx, cz, seed=5):
    """gesprungene Scheibe: Loch, Bruchstücke mit eigener Neigung (die Spiegelung bricht), Bruchlinien als Strahlen und Ringstücke"""
    r = random.Random(seed); N = Netz('m10b_bruchglas'); gl = ST_['glas']; ri = rissstoff(); y = GL; ek = [math.atan2(z - cz, x - cx) % TAU for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]; W_ = sorted(ek + [a for a in (i * TAU / 17 + r.uniform(-.13, .13) for i in range(17)) if min(abs((a - e + math.pi) % TAU - math.pi) for e in ek) > .14]); W_ = [a % TAU for a in W_]; W_.sort(); n = len(W_)
    def rand(a): c, s_ = math.cos(a), math.sin(a); k = min((((x1 if c > 0 else x0) - cx) / c) if abs(c) > 1e-6 else 9e9, (((z1 if s_ > 0 else z0) - cz) / s_) if abs(s_) > 1e-6 else 9e9); return k
    pol = lambda q, a: (cx + q * math.cos(a), cz + q * math.sin(a)); R0 = [r.uniform(.12, .25) for _ in W_]; R1 = [q + r.uniform(.10, .17) for q in R0]; R2 = [min(q + r.uniform(.14, .26), rand(a) * .9) for q, a in zip(R1, W_)]
    def platte(P, neig):
        mx, mz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); ax, az = r.uniform(-neig, neig), r.uniform(-neig, neig); N.flach([(p[0], y + (p[0] - mx) * ax + (p[1] - mz) * az, p[1]) for p in P], gl)
    Z_ = []
    for i in range(n):
        j = (i + 1) % n; a, b = W_[i], W_[j]; mid = (a + ((b - a) % TAU) / 2)
        zacke = pol((R0[i] + R0[j]) / 2 * r.uniform(1.05, 1.35), mid); Z_.append(zacke); platte([pol(R0[i], a), pol(R1[i], a), pol(R1[j], b), pol(R0[j], b), zacke][::-1], .035); platte([pol(R1[i], a), pol(R2[i], a), pol(R2[j], b), pol(R1[j], b)][::-1], .018); platte([pol(R2[i], a), pol(rand(a), a), pol(rand(b), b), pol(R2[j], b)][::-1], 0.)
    def linie(P, b0, b1):
        """Band entlang einer Punktliste, Breite läuft aus"""
        V, F = [], []; K = len(P)
        for i, p in enumerate(P): q, o = P[max(i - 1, 0)], P[min(i + 1, K - 1)]; dx, dz = o[0] - q[0], o[1] - q[1]; l = math.hypot(dx, dz) or 1; b = (b0 + (b1 - b0) * i / (K - 1)) / 2; V += [(p[0] - dz / l * b, y - .004, p[1] + dx / l * b), (p[0] + dz / l * b, y - .004, p[1] - dx / l * b)]
        N.add(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(K - 1)], ri)
    for i, a in enumerate(W_):
        L = min(rand(a) * .97, r.choice((R2[i] + .05, R2[i] + .25, .95, 1.35)) * r.uniform(.85, 1.1)); K = 7; P = []; q = 0.
        for k in range(K): rr = R0[i] + (L - R0[i]) * k / (K - 1); q += r.uniform(-.010, .010) if rr > R2[i] else 0.; P.append(pol(rr, a + q))
        linie(P, .011, .0025)
        if r.random() < .5 and L > R2[i] + .2: k0 = 4; p = P[k0]; a2 = a + r.choice((-1, 1)) * r.uniform(.35, .7); g = r.uniform(.12, .32); linie([p, (p[0] + g * .5 * math.cos(a2), p[1] + g * .5 * math.sin(a2)), (p[0] + g * math.cos(a2 + .1), p[1] + g * math.sin(a2 + .1))], .005, .0018)
    for i in range(n):
        j = (i + 1) % n; a, b = W_[i], W_[j]
        for R_, p_, br in ((R1, .92, .008), (R2, .70, .006)):
            if r.random() < p_: linie([pol(R_[i], a), pol(R_[j], b)], br, br * .8)
        linie([pol(R0[i], a), Z_[i], pol(R0[j], b)], .010, .010)
        for _ in range(3): g = a + ((b - a) % TAU) * r.uniform(.1, .9); q = (R0[i] + R0[j]) / 2 * 1.2; linie([pol(q, g), pol(q + r.uniform(.03, .10), g + r.uniform(-.10, .10)), pol(q + r.uniform(.10, .19), g + r.uniform(-.2, .2))], .007, .002)
    m.an(N.fertig(), eltern=E)
def splitter(m, E, cx, cy, n=190, seed=9):
    """Scherben und Krümel, die flach auf dem Gehweg liegen und sich nicht überdecken"""
    r = random.Random(seed); N = Netz('m10b_splitter'); gl = glas('scherbe', (.84, .95, .94), .95, .30, .03, 0., .10); ka = ST_['kante']; B = []
    def frei(x, y, q):
        if any((x - a) ** 2 + (y - b) ** 2 < (q + c) ** 2 for a, b, c in B): return False
        B.append((x, y, q)); return True
    i = 0
    while i < n:
        i += 1; q = (r.uniform(.045, .14) if i < 60 else r.uniform(.012, .04)); w = r.gauss(0, .62); d = abs(r.gauss(0, .62)) + .03; x, y = cx + w, cy - d
        if y < -2.1 or y > .10 or not frei(x, y, q): continue
        k = r.choice((3, 3, 4, 4, 5)); a0 = r.uniform(0, TAU); P = [(q * r.uniform(.55, 1.) * math.cos(a0 + TAU * (j + r.uniform(-.25, .25)) / k), q * r.uniform(.55, 1.) * math.sin(a0 + TAU * (j + r.uniform(-.25, .25)) / k)) for j in range(k)]; d_ = .008 if q > .04 else .006; nx, ny = r.gauss(0, .075), r.gauss(0, .075); hz = lambda p: p[0] * nx + p[1] * ny; mi = min(hz(p) for p in P)
        U = [(x + p[0], y + p[1], .0055 + hz(p) - mi) for p in P]; O = [(a, b, c + d_) for a, b, c in U]; N.add(O, [tuple(range(k))], gl); N.add(U + O, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)], ka)
    for _ in range(520):
        x, y = cx + r.gauss(0, .62), cy - abs(r.gauss(0, .52)) + .10; q = r.uniform(.004, .008)
        if y < .14 and y > -2. and frei(x, y, q * 1.2): N.box((q * 1.5, q * 1.2, q), (x, y, .0055 + q / 2), ka if r.random() < .5 else gl, 0, (0, 0, r.uniform(0, 3)))
    m.an(N.fertig(), eltern=E)

def boden(m, E):
    """Granitplatten einzeln verlegt (kleine Neigungen brechen die Spiegelung), Schlitzrinne, dunkles Bett"""
    r = random.Random(21); N = Netz('m10b_pflaster'); st = nassstein(); bett = stoff('bett', '#141414', .5, 0, .2, 8, .002); y = .19; reihe = 0; B = Netz('m10b_bett'); B.flach([(-W / 2, 0, -.022 * S), (W / 2, 0, -.022 * S), (W / 2, T, -.022 * S), (-W / 2, T, -.022 * S)], bett); m.an(B.fertig())
    drin = lambda xa, xb, ya, yb: all(abs(q[0]) <= W / 2 and 0 <= q[1] <= T for q in (fa(x, y) for x in (xa, xb) for y in (ya, yb)))          # Platten außerhalb des Fachs weglassen
    KA = Netz('m10b_pflasterrand')                                                                                             # eigenes Netz: die Zufallstöne der ganzen Platten bleiben gleich
    def rest(xa, xb, ya, yb, mm):
        """Platte über der Fachkante: nur der Teil im Fach, als Fläche mit derselben Fuge (beim Herausfliegen sieht man sonst einen gezackten Pflasterrand)"""
        P = [fa(x, y)[:2] for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))]
        for ax, g_, v_ in ((0, -W / 2 + .001, 1), (0, W / 2 - .001, -1), (1, .001, 1), (1, T - .001, -1)):
            Q = []
            for a, b in zip(P, P[1:] + P[:1]):
                da, db = (a[ax] - g_) * v_, (b[ax] - g_) * v_
                if da >= 0: Q.append(a)
                if (da >= 0) != (db >= 0): k = da / (da - db); Q.append((a[0] + k * (b[0] - a[0]), a[1] + k * (b[1] - a[1])))
            P = Q
            if len(P) < 3: return
        KA.flach([(((X - P0[0]) * _c + (Y - P0[1]) * _s) / S, (-(X - P0[0]) * _s + (Y - P0[1]) * _c) / S, -.0002) for X, Y in P], mm)
    while y > -7.2:
        if reihe == 5:                                                                                                       # Schlitzrinne
            for i in range(20):
                if not drin(-1. + i, i, y - .11, y): rest(-.9925 + i, -.0075 + i, y - .1075, y - .0025, ST_['rinne']); continue
                N.box((.985, .105, .02), (-.5 + i, y - .055, -.011), ST_['rinne'], .002); [N.box((.085, .016, .002), (-.5 + i - .43 + k * .123, y - .055, .0005), ST_['nacht']) for k in range(8)]
            y -= .118
        b = (.40, .40, .30, .50)[reihe % 4] if reihe else .40; x = 1. - r.random() * .7; g = .006
        while x < 19.5:
            l = r.choice((.6, .6, .8, .5)); xm, ym = x + l / 2, y - b / 2; 
            if drin(x, x + l, y - b, y): N.X = lage((xm, ym, -.030 + r.uniform(-.0010, .0006)), (r.gauss(0, .00045), r.gauss(0, .00045), 0)); N.box((l - g, b - g, .06), (0, 0, 0), st, .0020); N.X = Matrix()
            else: rest(x + g / 2, x + l - g / 2, y - b + g / 2, y - g / 2, st)
            x += l
        y -= b; reihe += 1
    m.an(N.fertig(), eltern=E); nur_kamera(m.an(KA.fertig(), eltern=E))
def laden_a(m, E):
    """Schuhladen: Regalwand mit Kartons, Podeste im Fenster, Spuren (leere Fächer, Kartons am Boden)"""
    x0, x1 = PF[1], PF[2]; r = random.Random(4); N = Netz('m10b_laden_a'); w = stoff('wand_a', '#b9bcbd', .8, 0, .06, 1.2, 0); raum(N, x0, x1, 2.72, w, stoff('estrich', '#6b6e70', .25, 0, .25, 1.5, 0, 60, .3), stoff('decke_a', '#5a5e61', .9, 0, .08, 2, 0), stoff('rueck_a', '#2b3236', .7, 0, .15, 2, 0))
    led, dl = ST_['a_led'], ST_['a_decke']; me = ST_['regal']; K = [ST_[f'k{i}'] for i in range(7)]; lab = ST_['etikett']; X = x1 - .02
    for y in (.52, 1.24, 1.96, 2.68): N.box((.34, .025, 2.62), (X - .17, y, 1.33), me, .003)
    Z = (.12, .56, 1.00, 1.44, 1.88, 2.32)
    for z in Z + (2.66,): N.box((.34, 2.18, .024), (X - .17, 1.60, z), me, .003); [N.box((.014, .66, .010), (X - .325, yy, z - .019), led) for yy in (.88, 1.60, 2.32) if z > .2]
    leer = {(1, 1), (1, 2), (0, 2), (2, 3), (0, 3)}
    for f in range(3):
        for zi, z in enumerate(Z):
            for sp in range(3):
                y = .52 + .72 * f + .135 + sp * .225; k = 0 if (f, zi) in leer and r.random() < .75 else (r.choice((2, 3, 3)) if zi < 5 else r.choice((1, 2))); c = r.choice(K); de = r.choice((c, c, K[0], K[2]))
                for i in range(k): karton(N, lage((X - .185 + r.uniform(-.015, .008), y + r.uniform(-.006, .006), z + .0125 + i * .124), (0, 0, r.gauss(0, .025))), c, lab, False, de)
    # Podeste mit Schuhen
    wei = stoff('podest', '#8b8c8e', .4, 0, .05, 2, 0); so = ST_['sohle']
    for x, y, b, h in ((5.75, .85, .5, .45), (6.45, 1.05, .55, .85), (7.20, .78, .55, .50), (7.70, 1.35, .42, 1.02)): N.box((b, .42, h), (x, y, .02 + h / 2), wei, .006); N.box((b + .01, .43, .012), (x, y, .02 + h - .06), ST_['dunkel'])
    F = [ST_['s0'], ST_['s1'], ST_['s2'], ST_['s3']]
    for i, (x, y, z, a) in enumerate(((5.72, .85, .47, .9), (6.35, 1.05, .87, .8), (6.58, 1.02, .87, 1.0), (7.10, .78, .52, .7), (7.32, .80, .52, .95), (7.70, 1.35, 1.04, 1.1))): turnschuh(N, lage((x, y, z), (0, 0, a)), F[i % 4], so, F[(i + 2) % 4])
    turnschuh(N, lage((6.80, .62, .069), (0, math.pi / 2, 1.9)), F[1], so, F[3])
    for x, y, a in ((6.05, .66, .5), (7.75, .72, -.4), (7.55, 1.75, 1.1), (6.55, 1.75, .2)): karton(N, lage((x, y, .021), (0, 0, a)), r.choice(K), lab, False, K[0])
    karton(N, lage((7.50, .60, .021), (0, 0, 1.2)), K[2], lab, True)
    # Deckenlicht: Lichtlinien, Stromschiene mit Strahlern
    for x in (5.6, 7.0): N.box((.07, 2.0, .05), (x, 1.62, 2.95), ST_['dunkel'], .003); N.box((.05, 1.96, .006), (x, 1.62, 2.922), dl)
    N.box((3.2, .03, .03), (6.8, .74, 2.955), ST_['dunkel'])
    for i, x in enumerate((5.9, 6.6, 7.3, 8.0)): N.zyl((x, .74, 2.94), (x, .74, 2.86), .012, ST_['dunkel'], 8); N.zyl((x - .02, .70, 2.87), (x + .04, .82, 2.76), .034, ST_['dunkel'], 16); N.zyl((x + .0402, .8204, 2.7597), (x + .042, .824, 2.7564), .028, dl, 16)
    m.an(N.fertig(), eltern=E)
def laden_b(m, E):
    """Modeladen: Büsten im Fenster, Kleiderständer, Holzwand"""
    x0, x1 = PF[3], PF[4]; r = random.Random(12); N = Netz('m10b_laden_b'); raum(N, x0, x1, 2.72, stoff('wand_b', '#b8a68e', .8, 0, .08, 1.2, 0), dielen('dielen', '#8a6239', '#74502c'), stoff('decke_b', '#6d6459', .9, 0, .06, 2, 0)); hz = holz('leisten', '#80604a', '#543c2b', .5); me = ST_['schwarz']; T_ = [ST_[f't{i}'] for i in range(8)]
    for i in range(40): N.box((.030, .034, 2.92), (x1 - .012, .44 + i * .058, 1.49), hz, .003)
    # Stange an der Wand rechts (entlang y) und freier Ständer (entlang x)
    N.X = lage((x1 - .36, 0, 0), (0, 0, math.pi / 2)); N.zyl((.75, 0, 1.78), (2.62, 0, 1.78), .014, me, 12)
    for x in (.80, 1.70, 2.58): N.zyl((x, 0, 1.78), (x, -.36, 1.80), .009, me, 8)
    N.X = Matrix(); q = Netz('t')
    def reihe(X, n, dx, z, lo, hi):
        for i in range(n):
            t = r.choice(T_); K_ = Netz('k'); kleid_am_buegel(K_, 0, 0, 0, t, r.uniform(lo, hi), r.uniform(.19, .23), r.uniform(0, 6), me); Y_ = X @ lage((i * dx, 0, z))
            for V, in zip(K_.V): pass
            b = 0; mi = K_.I; Vv = np.concatenate(K_.V); M_ = np.array(Y_); Vv = Vv @ M_[:3, :3].T + M_[:3, 3]
            for k, mm in enumerate(K_.M): ix = [j for j, a in enumerate(mi) if a == k]; N.add(Vv, [K_.F[j] for j in ix], mm, [K_.S[j] for j in ix])
    reihe(lage((x1 - .36, .86, 0), (0, 0, math.pi / 2)), 20, .086, 1.722, .62, 1.05)
    N.zyl((9.45, 1.95, 1.50), (10.85, 1.95, 1.50), .015, me, 12); [(N.zyl((x, 1.95, .06), (x, 1.95, 1.50), .015, me, 12), N.zyl((x, 1.70, .05), (x, 2.20, .05), .015, me, 10)) for x in (9.5, 10.8)]; reihe(lage((9.60, 1.95, 0)), 14, .084, 1.442, .60, .95)
    pod = stoff('podest_b', '#5d4a38', .45, 0, .1, 2, 0); N.box((2.5, .62, .14), (10.34, .82, .09), pod, .01)
    ha, sb = stoff('leinen', '#c9bda8', .85, 0, .1, 4, .0006, 240), holz('fuss', '#6b4527', '#3c2413', .4)
    for x, y, z, a, art, k in ((9.92, .74, .16, .75, 0, 0), (10.62, .86, .16, .85, 2, 1), (11.20, .72, .16, .80, 1, 3)): bueste(N, lage((x, y, z), (0, 0, a)), ha, sb, T_[k], art, x)
    for i in range(6): N.zyl((9.2 + .42 * i, .78, 2.978), (9.2 + .42 * i, .78, 2.972), .050, ST_['b_licht'], 20); N.zyl((9.2 + .42 * i, 1.85, 2.978), (9.2 + .42 * i, 1.85, 2.972), .050, ST_['b_licht'], 20)
    m.an(N.fertig(), eltern=E)
def laden_c(m, E):
    """dritter Laden: helle Regale mit Taschen und Schachteln, Glastür"""
    x0, x1 = PF[5], PF[6]; r = random.Random(7); N = Netz('m10b_laden_c'); raum(N, x0, x1, 2.4, stoff('wand_c', '#aeb7bb', .8, 0, .06, 1.2, 0), stoff('boden_c', '#7d8386', .2, 0, .15, 1.5, 0), stoff('decke_c', '#737a7e', .9, 0, .06, 2, 0)); X = x1; K = [ST_[f'k{i}'] for i in range(7)]
    for z in (.45, .85, 1.25, 1.65, 2.05, 2.45):
        N.box((.28, 1.7, .022), (X - .13, 1.35, z), ST_['regal'], .003); N.box((.012, 1.66, .010), (X - .25, 1.35, z - .017), ST_['c_led']); y = .60
        while y < 2.1: b, h = r.uniform(.10, .24), r.uniform(.12, .30); N.box((.16, b, h), (X - .13, y + b / 2, z + .0115 + h / 2), r.choice(K), .012); y += b + r.uniform(.02, .10)
    N.box((.9, 1.6, .02), (12.68, 1.35, 2.965), ST_['c_led']); m.an(N.fertig(), eltern=E)

def rollladen(m, E):
    """35 Lamellen aus demselben Netz plus Endleiste; oben laufen sie im Kasten auf eine Spirale. Gibt stell(t) zurück"""
    x0, x1 = PF[3] + .012, PF[4] - .012; L = x1 - x0; P = .077; n = 35; h = P / 2 - .0002; lm = lamellenstoff()
    au = [(-.0052 - .0073 * (1 - (2 * k / 10 - 1) ** 2) ** .8, -.0345 + .069 * k / 10) for k in range(11)]; prof = [(.0058, -h), (.0036, -h), (.0036, -.0346)] + au + [(.0036, .0346), (.0036, h), (.0058, h)]     # (y, z): Außenwölbung zur Straße, Gelenknut oben und unten
    N = Netz('m10b_lamelle'); N.prisma(prof, -L / 2, L / 2, lm, 'x'); N.S = [False] * len(N.S); k = len(prof)
    for i in range(3, 13): N.S[2 + i] = True
    me = N.netz(); me2 = me.copy(); me2.materials.clear(); me2.materials.append(lamellenstoff(True)); A = []
    for i in range(n): A.append(m.an(link(bpy.data.objects.new(f'm10b_lam{i:02d}', me2 if 14 <= i <= 27 else me)), bewegt=True, eltern=E))
    N = Netz('m10b_endleiste'); N.box((L, .026, .070), (0, 0, .047), ST_['alu'], .004); N.box((L - .01, .018, .013), (0, 0, .0065), ST_['gummi'], .004); N.box((L * .16, .008, .014), (0, -.017, .055), ST_['dunkel'], .003); leiste = m.an(N.fertig(), bewegt=True, eltern=E)
    R1, st, zc, yc = .137, .0195, 2.895, YR + .137; auf = STURZ - .055; W0 = zc
    def hoehe(t):
        """Höhe der Unterkante über dem Boden"""
        u = (t - (ZU - .40)) / .40; a = .38
        if u <= 0: return auf
        if u < 1: return auf * (1 - (u * u / (2 * a) if u < a else u - a / 2) / (1 - a / 2))
        d = t - ZU; return .016 * math.sin(math.pi * d / .13) ** 1 if d < .13 else 0.                                       # ein knappes Nachfedern, dann Ruhe
    def stell(t):
        b = .0014 + hoehe(t); leiste.location = (x0 + L / 2, YR, b)
        for i, o in enumerate(A):
            z = b + .0825 + P * (i + .5); q = z - zc
            if q <= 0: o.location = (x0 + L / 2, YR, z); o.rotation_euler = (0, 0, 0)
            else: k = st / (4 * math.pi); w = (R1 - math.sqrt(max(1e-6, R1 * R1 - 4 * k * q))) / (2 * k); r_ = R1 - st * w / TAU; o.location = (x0 + L / 2, yc - r_ * math.cos(w), zc + r_ * math.sin(w)); o.rotation_euler = (-w, 0, 0)
    stell(0.); return stell

def strassenmoebel(m, E):
    """Bank, umgekippter Abfallbehälter mit Inhalt, Kartons und Papier; zwei Blätter zittern im Wind"""
    N = Netz('m10b_bank'); hz = holz('bankholz', '#7a4f2e', '#4d2f1a', .30); an = stoff('anthrazit', '#25282b', .35, .6, .2, 6, .0004); X = lage((7.90, -2.45, .003), (0, 0, .03)); N.X = X                       # Bank, Lehne zur Straße
    for x in (-.72, .72): N.box((.06, .46, .035), (x, 0, .0175), an, .006); N.box((.05, .045, .42), (x, -.16, .235), an, .006); N.box((.05, .045, .42), (x, .17, .235), an, .006); N.box((.05, .47, .035), (x, .0, .435), an, .006); N.box((.05, .035, .46), (x, -.235, .665), an, .006, (.20, 0, 0)); N.box((.045, .40, .03), (x, .02, .640), an, .008); N.box((.045, .03, .20), (x, .20, .54), an, .006)
    for i in range(5): N.box((1.80, .078, .035), (0, -.175 + i * .092, .471), hz, .008)
    for i in range(3): N.box((1.80, .028, .085), (0, -.205 - i * .021, .60 + i * .108), hz, .008, (.20, 0, 0))
    N.X = Matrix(); m.an(N.fertig(), eltern=E)
    N = Netz('m10b_eimer'); bl = stoff('eimerblech', '#6a7278', .32, .7, .2, 3, .0003, rv=.05); inn = stoff('eimerinnen', '#15171a', .7); a = 2.72; q = Vector((math.cos(a), math.sin(a), 0)); p = Vector((7.72, -1.18, .213)); R = .205
    N.X = Matrix.Translation(p) @ q.to_track_quat('Z', 'X').to_matrix().to_4x4()                                                                                                          # liegt auf der Seite, Öffnung nach links vorn
    N.dreh([(.001, 0), (.18, 0), (.196, .012), (R - .005, .03), (R - .005, .74), (.196, .76), (.150, .775), (.146, .770), (.146, .752), (.186, .735), (.186, .03), (.001, .03)], (0, 0, 0), bl, 48)
    for z in (.05, .38, .72): N.ring(R - .003, (0, 0, z), bl, .007, 48, 8, (0, 0, 1))
    for i in range(24): w = TAU * (i + .5) / 24; N.box((.014, .003, .26), ((R - .004) * math.cos(w), (R - .004) * math.sin(w), .215), inn, 0, (0, 0, w + math.pi / 2)); N.box((.014, .003, .26), ((R - .004) * math.cos(w), (R - .004) * math.sin(w), .550), inn, 0, (0, 0, w + math.pi / 2))
    N.X = Matrix(); r = random.Random(6); pa, be, br = ST_['papier'], ST_['becher'], ST_['braun']
    def knaeuel(x, y, R_, mm, z=.004, fl=(1., 1.)):
        n1, n2 = 26, 17; V = [(0, 0, -R_)]; F = []; kn = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.80, .97)) for _ in range(85)]
        def rad(d): return R_ * min(1.04, min(a / max(1e-3, d @ k) if d @ k > 0 else 9. for k, a in kn)) * r.uniform(.965, 1.02)          # viele Schnittebenen ergeben Knicke
        for i in range(1, n2):
            for j in range(n1): d = Vector((math.sin(math.pi * i / n2) * math.cos(TAU * j / n1), math.sin(math.pi * i / n2) * math.sin(TAU * j / n1), -math.cos(math.pi * i / n2))); V.append(tuple(d * rad(d)))
        V.append((0, 0, R_)); F += [(0, 1 + (j + 1) % n1, 1 + j) for j in range(n1)] + [(1 + i * n1 + j, 1 + i * n1 + (j + 1) % n1, 1 + (i + 1) * n1 + (j + 1) % n1, 1 + (i + 1) * n1 + j) for i in range(n2 - 2) for j in range(n1)] + [(len(V) - 1, 1 + (n2 - 2) * n1 + j, 1 + (n2 - 2) * n1 + (j + 1) % n1) for j in range(n1)]
        V = np.array(V) * (*fl, 1.); V[:, 2] -= V[:, 2].min(); N.add(V + (x, y, z), F, mm)
    def becher(x, y, a):
        N.X = lage((x, y, .0465), (math.pi / 2 - .13, 0, a)); N.dreh([(.001, 0), (.029, 0), (.041, .105), (.0425, .108), (.0385, .105), (.027, .006), (.001, .006)], (0, 0, 0), be, 24); N.dreh([(.0355, .035), (.0400, .078)], (0, 0, 0), br, 24); N.X = Matrix()
    knaeuel(6.72, -.98, .045, pa); knaeuel(6.55, -1.42, .036, pa); knaeuel(6.92, -1.52, .050, br); becher(6.80, -1.25, 1.1); becher(8.30, -1.65, 2.6); m.an(N.fertig(), eltern=E)
    # Kartons vor dem Schuhladen
    N = Netz('m10b_kartons'); K = [ST_[f'k{i}'] for i in range(7)]; lab = ST_['etikett']; karton(N, lage((6.02, -.62, .006), (0, 0, .62)), K[4], lab, True); karton(N, lage((6.32, -1.02, .006), (0, 0, -.35)), K[1], lab, False, K[1]); karton(N, lage((8.12, -.42, .006), (0, 0, .95)), K[2], lab, False, K[2]); karton(N, lage((8.10, -.43, .131), (0, 0, .62)), K[5], lab, False, K[0]); N.X = lage((6.42, -.38, .006), (0, 0, 1.0)); [N.box(q, p, K[4]) for q, p in (((.34, .21, .003), (0, 0, .002)), ((.34, .003, .04), (0, .1035, .02)), ((.34, .003, .04), (0, -.1035, .02)), ((.003, .204, .04), (.1685, 0, .02)), ((.003, .204, .04), (-.1685, 0, .02)))]; N.X = Matrix()
    [knaeuel(6.02 + a, -.62 + b, .072, pa, .012, (1.05, 1.05)) for a, b in ((-.055, -.038), (.058, .045))]; turnschuh(N, lage((6.72, -1.98, .006), (0, 0, 2.3)), ST_['s0'], ST_['sohle'], ST_['s2']); m.an(N.fertig(), eltern=E)
    # Papier: gewellte Blätter, eine Kante liegt auf
    def blatt(name, w, h, welle, sd):
        q = random.Random(sd); n = 12; k1, k2 = q.uniform(2, 4), q.uniform(0, 6); V = [(w * (i / n - .5), h * j / n, .0035 + welle * (j / n) ** 1.5 * (.55 + .45 * math.sin(k1 * i / n * 2 + k2)) + .0015 * abs(math.sin(5 * i / n + j))) for j in range(n + 1) for i in range(n + 1)]; N = Netz('m10b_' + name); N.add(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], pa, True); return N.netz()
    B = [blatt(f'blatt{i}', .21, .297, w, i) for i, w in enumerate((.022, .010, .035))]; ru = [(9.15, -1.05, .4, 1), (5.65, -1.6, 2.2, 0), (9.95, -.62, 1.3, 2), (6.10, -2.45, .9, 1), (11.3, -1.35, 2.8, 0), (10.65, -2.0, 5.0, 1)]; W_ = []
    for i, (x, y, a, k) in enumerate(ru): o = m.an(link(bpy.data.objects.new(f'm10b_papier{i}', B[k])), bewegt=i in (0, 2), eltern=E); o.location = (x, y, .004); o.rotation_euler = (0, 0, a); W_ += [(o, i)] if i in (0, 2) else []
    def wind(t):
        for o, i in W_: o.rotation_euler = (.055 + .030 * math.sin(t * 2.1 + i) + .022 * math.sin(t * 5.3 + 2 * i), 0, o.rotation_euler[2])
    return wind

def stoffe_anlegen(m):
    ST_.clear(); gl = lambda k, c, st: ST_.__setitem__(k, m.glut(leucht('m10b_' + k, c, st)))
    ST_.update(alu=stoff('alu', '#a3a8ac', .36, .75, .08, 1.6, .0002, 120, rv=.03), dunkel=stoff('dunkel', '#1e2124', .38, .5, .2, 5, .0002, 90), gummi=stoff('gummi', '#0c0d0e', .7, 0, .1, 5, 0), edel=stoff('edel', '#b8bcc0', .16, 1., .06, 6, 0), rinne=stoff('rinne', '#5b6064', .28, .85, .3, 9, .0003), regal=stoff('regal', '#d2d3d1', .4, 0, .06, 3, 0), schwarz=stoff('schwarz', '#17181a', .35, .6, .1, 4, 0),
        nacht=stoff('nacht', '#07080a', .8, 0, .1, 1, 0), ogglas=glas('ogglas', (.55, .62, .66), .95, .06, .015, .004), glas=glas('glas'), kante=glas('kante', (.80, .97, .95), .9, .30, .06, 0., .35), gardine=stoff('gardine', '#6f6a64', .9, 0, .15, 3, 0), etikett=stoff('etikett', '#e8e6e0', .6, 0, .04, 5, 0), sohle=stoff('sohle', '#e6e3dc', .55, 0, .06, 9, 0), naht=stoff('naht', '#2b1d12', .5, 0, .1, 9, 0), papier=stoff('papier', '#cfcac0', .65, 0, .16, 7, .0004, 50), becher=stoff('becher', '#dcd8cf', .5, 0, .06, 9, 0), braun=stoff('braun', '#7d5a3a', .7, 0, .15, 9, .0004, 60))
    for i, c in enumerate(('#d8d5cd', '#a9805a', '#26292d', '#2e6168', '#b4532f', '#7d8a90', '#d0a44c')): ST_[f'k{i}'] = stoff(f'karton{i}', c, .62, 0, .10, 6, .0002, 90)
    for i, c in enumerate(('#e2dfd8', '#23262b', '#b9472c', '#3c6a80')): ST_[f's{i}'] = stoff(f'schuh{i}', c, .55, 0, .08, 14, .0004, 150)
    for i, c in enumerate(('#a9763f', '#6e1f2a', '#2f4a3c', '#1f2c44', '#cfc4b0', '#4b4f55', '#7c6a4d', '#8d3b26')): t = stoff(f'tuch{i}', c, .9, 0, .14, 5, .0008, 220, 0, .2); ST_[f't{i}'] = t; next(n for n in t.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Sheen Weight'].default_value = .3
    gl('a_led', '#eaf3ff', 7.); gl('a_decke', '#eef4ff', 9.); ST_['a_band'] = m.glut(acryl('a_band', '#a9dbe0', .72, (0, 6.56), 3.34, 1.86, .135, 1.24)); gl('b_band', '#ffcf94', 9.); gl('b_licht', '#ffdcae', 14.); gl('c_led', '#e6f0ff', 8.); gl('c_band', '#ffe9cf', 1.0); ST_['nase'] = m.glut(acryl('nase', '#ffd6a4', 1.1, (1, -.46), 3.98, .28, .28, 9.)); gl('vorhang', '#d9924f', .28)

EIN = ((.62, .072, .72), (2.62, .075, .78), (2.90, .060, .50))          # Einbrüche des Lichts im Schuhladen: Zeit, halbe Breite, Tiefe
def flacker(t):
    k = 1. + .035 * math.sin(t * 7.3) * math.sin(t * 1.9 + .4) - .02 * math.sin(t * 3.1 + 1.)
    for z, b, d in EIN: k *= 1 - d * math.exp(-((t - z) / b) ** 2)
    return k
def bau():
    m = Mini(16); stoffe_anlegen(m); nachthaut(m)
    E = m.an(empty('m10b_zeile')); E.location = (P0[0], P0[1], .0); E.rotation_euler = (0, 0, WINKEL); E.scale = (S,) * 3
    fassade(m, E); ladenfront(m, E, PF[1], PF[2], None, True); ladenfront(m, E, PF[3], PF[4]); ladenfront(m, E, PF[5], PF[6], (PF[5] + .02, PF[5] + 1.0)); scheibe_riss(m, E, PF[1] + .057, PF[2] - .057, .205, STURZ - .075, 7.42, 1.42)
    N = Netz('m10b_baender'); leuchtband(N, PF[1] - .12, PF[2] + .10, ST_['a_band'], 0); leuchtband(N, PF[3] - .10, PF[4] + .10, ST_['b_band'], 1); leuchtband(N, PF[5] - .10, PF[6] + .14, ST_['c_band'], 2)
    x, zz = (PF[4] + PF[5]) / 2, 3.98; N.zyl((x, .02, zz + .26), (x, -.80, zz + .26), .014, ST_['dunkel'], 10); N.zyl((x, .02, zz - .26), (x, -.80, zz - .26), .014, ST_['dunkel'], 10); N.box((.13, .60, .60), (x, -.46, zz), ST_['dunkel'], .02); [N.box((.010, .54, .54), (x + s_ * .068, -.46, zz), ST_['nase'], .004) for s_ in (-1, 1)]; m.an(N.fertig(), eltern=E)
    laden_a(m, E); laden_b(m, E); laden_c(m, E); boden(m, E); splitter(m, E, 7.35, .02); rollen = rollladen(m, E); wind = strassenmoebel(m, E)
    weicher_rand(bild_an(m, 'ferne', [(.02, 1.135, 0), (.32, 1.135, 0), (.32, 1.135, 1.18), (.02, 1.135, 1.18)], ferne(), 1.), .10, .13, .12); bild_an(m, 'gegenueber', [(.486, .95, 0), (.486, .10, 0), (.486, .10, .70), (.486, .95, .70)], gegenueber(), 1.8); gegenhaus(m)
    la = m.lampe(fa(6.9, 1.35, 2.86), fa(6.9, .55, .0), 2.6 * S, 1.9, '#e9f1ff', 1.3 * S); m.lampe(fa(10.2, 1.25, 2.86), fa(10.2, .35, .0), 2.4 * S, 2.4, '#ffd3a0', 1.3 * S)
    m.lampe(fa(8.6, -4.6, 7.2), fa(9.9, -.2, 1.2), .35 * S, 8., '#ffd3a8', art='SPOT', kegel=82, weich=.9)                     # Straßenlaterne über dem Gehweg, außerhalb des Bilds
    D_ = m.an(empty('m10b_blau'), bewegt=True); D_.location = fa(12.0, -6.3, 2.3); 
    for s_ in (1, -1): m.lampe((s_ * .004, 0, 0), (s_, 0, -.10), .16 * S, 12., '#2f62ff', art='SPOT', kegel=122, weich=1.).parent = D_
    m.lampe((.05, .30, 1.15), (.0, .62, .1), .55, .9, '#7f9cd6')
    def bewegung(t):
        rollen(t); wind(t); k = flacker(t); m.lampe_setzen(la, 1.9 * k); m.glut_setzen(ST_['a_led'], 7. * k); m.glut_setzen(ST_['a_decke'], 9. * k); D_.rotation_euler = (0, 0, BLAU0 - TAU * t / 2.8)
    def nah(t):
        a = 1.6; p = -a * (1 - math.exp(t / a)) if t < 0 else t if t <= 5 else 5 + a * (1 - math.exp(-(t - 5) / a)); k = p / 5; o = (.25 + 1.0 * k, -6.25 + .60 * k, 1.42 + .05 * k); w = math.radians(57.3 - .3 * k)
        return fa(*o), fa(o[0] + 10 * math.sin(w), o[1] + 10 * math.cos(w), o[2] + .10), 43.5
    m.bewegung = bewegung; m.kam['nah'] = nah; bewegung(0.); return m
BLAU0 = math.radians(57.5 + 180)
