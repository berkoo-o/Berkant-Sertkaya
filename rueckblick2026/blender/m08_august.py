"""August: Vorfeld eines Flughafens bei Nacht. Eine schwarze Frachtdrohne ist abgestürzt und liegt schräg im harten Kegel eines Lichtmasts auf dem regennassen Asphalt.
Dahinter Absperrband, zwei Einsatzkräfte von hinten, ein Einsatzwagen mit kreisendem Blaulicht, ein großes Frachtflugzeug (frei gestaltet, ohne Marke), Frachthalle und Kontrollturm.
Der Boden steigt nach hinten leicht an (Bühnenschräge), das Flugzeug ist in der Tiefe gestaucht (Kulissenbau): von vorn richtige Verhältnisse auf wenig Platz."""
from jd_teile import *                                  # rb, netzbau und die Werkzeuge für Lichthöfe, Strahlen, glatte Körper
from figuren import punkte
import bmesh
PRE = 'm08_'
G0, STEIG = .030, .115                                  # Höhe der Vorderkante, Anstieg des Vorfelds
KIPP = math.atan(STEIG)
def bod(y): return G0 + STEIG * y
def auf(x, y, s=1., rz=0.): return Matrix.Translation((x, y, bod(y))) @ Matrix.Rotation(KIPP, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1.))
RND = .22
def wand_x(y): return .5 if y <= T - RND else .5 - RND + math.sqrt(max(0., RND ** 2 - (y - (T - RND)) ** 2))
LAMPE, ZIEL = (-.300, .760, .745), (.004, .505, .100)   # Kopf des Lichtmasts, Mitte des Lichtflecks

# ---------- Stoffe ----------
def leu(m, name, c, st):
    """kleiner Leuchtstoff: sichtbar und spiegelnd, aber keine eigene Lichtquelle (sonst rauscht es)"""
    k = leucht(PRE + name, c, st); k.cycles.emission_sampling = 'NONE'; return m.glut(k)
def attr(nt, n, aus='Vector'): a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs[aus]
def kombi(nt, x, y, z=0.):
    c = nt.nodes.new('ShaderNodeCombineXYZ')
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)): c.inputs[i].default_value = v
        else: nt.links.new(v, c.inputs[i])
    return c.outputs[0]
def bild(nt, arr, name, vek): t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(arr, PRE + name, 'Non-Color'); t.extension = 'EXTEND'; nt.links.new(vek, t.inputs[0]); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0]); return s.outputs
class Riss:
    """Zeichenfläche in Metern mit drei Kanälen (dreifach gerechnet, dann verkleinert)"""
    def __init__(s, u0, u1, v0, v1, w): s.b = (u0, u1, v0, v1); s.w = w; s.h = round(w * (v1 - v0) / (u1 - u0)); s.k = 3; s.im = [Image.new('L', (s.w * 3, s.h * 3), 0) for _ in range(3)]; s.d = [ImageDraw.Draw(i) for i in s.im]; s.pm = s.w * 3 / (u1 - u0)
    def P(s, u, v): return ((u - s.b[0]) * s.pm, (s.b[3] - v) * s.pm)
    def viel(s, k, Q, f=255): s.d[k].polygon([s.P(*q) for q in Q], fill=f)
    def linie(s, k, Q, b, f=255, zu=False): Q = [s.P(*q) for q in (list(Q) + ([Q[0], Q[1]] if zu else []))]; s.d[k].line(Q, fill=f, width=max(1, round(b * s.pm)), joint='curve')
    def kreis(s, k, u, v, r, f=255): x, y = s.P(u, v); r *= s.pm; s.d[k].ellipse((x - r, y - r, x + r, y + r), fill=f)
    def rund(s, k, u0, v0, u1, v1, r, f=255, rand=0.): a, b = s.P(u0, v1), s.P(u1, v0); s.d[k].rounded_rectangle((*a, *b), r * s.pm, **({'outline': f, 'width': max(1, round(rand * s.pm))} if rand else {'fill': f}))
    def arr(s): return np.stack([np.asarray(i.resize((s.w, s.h), Image.LANCZOS), np.float32) / 255 for i in s.im], 2)

def vorfeld_mat():
    """nasser Asphalt: Körnung, Teerfugen, Reifenspuren, abgefahrene Markierungen, flache Pfützen mit leicht zitterndem Spiegelbild"""
    R = Riss(-.5, .5, 0, 1.2, 850)
    k = [tuple(spline([(0, (-.30, -.02, 0)), (1, (-.205, .20, 0)), (2, (-.02, .46, 0)), (3, (.10, .72, 0)), (4, (.13, 1.22, 0))], t))[:2] for t in np.linspace(0, 4, 90)]
    R.linie(2, k, .030); R.linie(1, k, .0125)                                                                     # gelbe Rollleitlinie mit schwarzem Rand
    for y0, y1 in ((.585, .592), (.690, .697)): R.viel(0, [(-.5, y0), (.5, y0 + .02), (.5, y1 + .02), (-.5, y1)])  # weiße Fahrstraße quer
    for i in range(14): x = -.49 + i * .073; R.viel(0, [(x, .637), (x + .036, .638), (x + .036, .642), (x, .641)])
    for i in range(8): x = .285 + i * .034; R.viel(0, [(x, .06), (x + .012, .06), (x + .092, .20), (x + .080, .20)])                                   # Sperrfläche vorn rechts
    R.linie(0, [(.26, .055), (.505, .055)], .006); R.linie(0, [(.34, .205), (.505, .205)], .006); R.linie(0, [(.26, .055), (.34, .205)], .006); a = R.arr()
    def f(nt, b):
        L, N = nt.links, nt.nodes; ob = _map(nt, (1, 1, 1)); q = xyz_(nt, ob); me, ge, sw = bild(nt, a, 'markierung', kombi(nt, re_(nt, 'ADD', q[0], .5), re_(nt, 'DIVIDE', q[1], 1.2)))
        ab = re_(nt, 'MULTIPLY', _rau(nt, ob, 150, 4, .40, .56, .30, 1.), _rau(nt, _map(nt, (30, 9, 30)), 1., 4, .34, .56, .45, 1.)); s = lambda v: re_(nt, 'MULTIPLY', _bereich(nt, v, .35, .65), ab)
        c = _misch(nt, _rau(nt, ob, 5., 6, .32, .70), '#2b2d31', '#44474c'); c = _mal(nt, c, _rau(nt, ob, 420, 3, .28, .72, .55, 1.40)); c = _misch(nt, _rau(nt, _map(nt, (55, 2.2, 1), rot=(0, 0, .42)), 1., 4, .56, .74, 0, .75), c, '#0c0d0f')
        fl = _rau(nt, ob, 17, 4, .62, .70, 0, .55); c = _misch(nt, fl, c, '#121316'); c = _misch(nt, re_(nt, 'MULTIPLY', _bereich(nt, sw, .35, .65), .8), c, '#0d0e10'); c = _misch(nt, s(me), c, '#d4d5d2'); c = _misch(nt, s(ge), c, '#e0a010')
        br = N.new('ShaderNodeTexBrick'); br.offset = 0.; [setattr(br.inputs[n], 'default_value', v) for n, v in (('Scale', 1.), ('Brick Width', .245), ('Row Height', .245), ('Mortar Size', .0011), ('Mortar Smooth', .1), ('Color1', (1, 1, 1, 1)), ('Color2', (.86, .86, .86, 1)), ('Mortar', (.10, .10, .10, 1)))]; L.new(_map(nt, (1, 1, 1), (.09, .06, 0)), br.inputs['Vector'])
        mu = N.new('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; L.new(c, mu.inputs[0]); L.new(br.outputs['Color'], mu.inputs[1]); c = mu.outputs[0]
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5.0; no.inputs['Detail'].default_value = 2.6; no.inputs['Roughness'].default_value = .42; L.new(_map(nt, (1., 1.75, 1.), (.31, .12, 0)), no.inputs['Vector'])
        dx, dy = re_(nt, 'ABSOLUTE', re_(nt, 'ADD', q[0], .01)), re_(nt, 'SUBTRACT', q[1], .455); mi = _bereich(nt, re_(nt, 'SQRT', re_(nt, 'ADD', re_(nt, 'MULTIPLY', dx, dx), re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', dy, dy), 1.25))), .42, .24); w0 = re_(nt, 'SUBTRACT', no.outputs[0], re_(nt, 'MULTIPLY', mi, .16))
        p = _bereich(nt, w0, .540, .575); feucht = _bereich(nt, w0, .42, .55); L.new(_mal(nt, c, re_(nt, 'MULTIPLY_ADD', p, -.30, re_(nt, 'MULTIPLY_ADD', feucht, -.32, 1.))), b.inputs['Base Color'])
        r = re_(nt, 'ADD', re_(nt, 'MULTIPLY_ADD', feucht, -.09, _rau(nt, ob, 38, 4, .3, .7, .23, .36)), re_(nt, 'MULTIPLY', _bereich(nt, me, .35, .65), .05)); L.new(re_(nt, 'MULTIPLY_ADD', p, re_(nt, 'SUBTRACT', .028, r), r), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .62
        korn = N.new('ShaderNodeBump'); korn.inputs['Distance'].default_value = .0009; L.new(_rau(nt, ob, 700, 3, .25, .75), korn.inputs['Height']); L.new(re_(nt, 'MULTIPLY_ADD', _bereich(nt, w0, .515, .555), -.40, .40), korn.inputs['Strength'])
        w = N.new('ShaderNodeTexNoise'); w.noise_dimensions = '4D'; w.inputs['Scale'].default_value = 46.; w.inputs['Detail'].default_value = 2; w.name = 'welle'; L.new(ob, w.inputs['Vector']); hw = None
        for sc, ver in ((26., (0, 0, 0)), (33., (.37, .21, 0))):                                                            # Ringe der Regentropfen
            v = N.new('ShaderNodeTexVoronoi'); v.voronoi_dimensions = '2D'; v.inputs['Scale'].default_value = sc; L.new(_map(nt, (1, 1, 1), ver), v.inputs['Vector']); h = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], h.inputs[0]); u = re_(nt, 'ADD', h.outputs[0], 0.); u.node.name = 'ringe'; u = re_(nt, 'FRACT', u); d = re_(nt, 'SUBTRACT', v.outputs['Distance'], re_(nt, 'MULTIPLY', u, .42)); g = re_(nt, 'MULTIPLY', re_(nt, 'SINE', re_(nt, 'MULTIPLY', d, 75.)), re_(nt, 'EXPONENT', re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', d, d), -260.))); g = re_(nt, 'MULTIPLY', g, re_(nt, 'POWER', re_(nt, 'SUBTRACT', 1., u), 1.5)); hw = g if hw is None else re_(nt, 'ADD', hw, g)
        L.new(_bump(nt, w.outputs[0], .085, .003, _bump(nt, re_(nt, 'MULTIPLY', hw, p), .55, .0011, korn.outputs[0])), b.inputs['Normal'])
    return G_(PRE + 'vorfeld', f)
def schnitt_mat():
    """Schnittkante vorn: Asphaltdecke, Schotter, Erde"""
    def f(nt, b):
        L = nt.links; ob = _map(nt, (1, 1, 1)); z = re_(nt, 'ADD', xyz_(nt, ob)[2], re_(nt, 'MULTIPLY', _rau(nt, ob, 26, 3, .3, .7), .0022)); v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 170; L.new(ob, v.inputs['Vector']); h = nt.nodes.new('ShaderNodeRGBToBW'); L.new(v.outputs['Color'], h.inputs[0])
        c = _misch(nt, h.outputs[0], '#2a2622', '#6d655a'); c = _misch(nt, _bereich(nt, z, .0205, .0215), c, _misch(nt, _rau(nt, ob, 300, 3, .35, .65), '#17181a', '#34363a')); L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; L.new(_bump(nt, v.outputs['Distance'], .7, -.002), b.inputs['Normal'])
    return G_(PRE + 'schnitt', f)
def nasslack(name, c, rau=.38, dreck='#05060a', tropf=150., metall=0., spec=.55, kratz=.5):
    """dunkler Lack oder Verbundstoff mit Regentropfen, Wischern und hellen Kratzern (Maße des Netzes in m)"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; ob = _map(nt, (1, 1, 1)); k = _misch(nt, _rau(nt, ob, 5, 5, .35, .7), c, dreck); kr = _rau(nt, _map(nt, (9, 70, 40), rot=(.3, .2, .5)), 1., 5, .68, .76, 0, kratz); L.new(_misch(nt, kr, k, '#4b4e52'), b.inputs['Base Color']); b.inputs['Metallic'].default_value = metall; b.inputs['Specular IOR Level'].default_value = spec
        v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = tropf; L.new(ob, v.inputs['Vector']); h = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], h.inputs[0]); an = _bereich(nt, h.outputs[0], .66, .70); d = re_(nt, 'MULTIPLY', _bereich(nt, v.outputs['Distance'], .40, .10), an); L.new(re_(nt, 'MULTIPLY_ADD', _bereich(nt, d, .02, .12), .15 - rau, _rau(nt, ob, 11, 4, .3, .7, rau - .08, rau + .10)), b.inputs['Roughness']); L.new(_bump(nt, d, .55, .0026, _bump(nt, _rau(nt, ob, 260, 2, .3, .7), .10, .0010)), b.inputs['Normal'])
    return G_(PRE + name, f)

def ort_merken(me, X=None):
    """Punktlage in Baumaßen als Attribut 'ort' (für Muster auf verzerrt eingebauten Netzen); X = Lage zurück in Baumaße"""
    v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    if X is not None: X = np.array(X); v = v @ X[:3, :3].T + X[:3, 3]
    a = me.attributes.new('ort', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', v.astype(np.float32).ravel())

# ---------- Drohne (Maße in m, Nase −y, Rumpfunterseite etwa z = −0,05) ----------
MOT = [(sx * .60, sy * .56, .115) for sx in (-1, 1) for sy in (-1, 1)]; RP = .50
def blatt(N, mitte, w, m, m2, R=RP, dreh=1, bruch=None):
    """ein Rotorblatt: Profil mit Verwindung, breite Wurzel, zurückgezogene helle Spitze"""
    X0 = N.X; N.X = X0 @ Matrix.Translation(mitte) @ Matrix.Rotation(w, 4, 'Z'); ch = Pc([.035, .08, .17, .30, .42, .48, .50], [.034, .050, .086, .080, .060, .046, .020]); tw = Pc([.035, .12, .25, .50], [28, 23, 15, 7]); R1 = bruch or R; rs = np.concatenate([np.linspace(.035, R1 * .83, 12), np.linspace(R1 * .84, R1, 6)])
    def prof(r):
        c, a = ch(r), math.radians(tw(r)); zu = .018 * max(0, (r - .38) / .12) ** 2 * dreh; o = []
        for u, v in [(0, 0), (.06, .045), (.2, .075), (.42, .082), (.7, .05), (1., .006), (.7, -.012), (.4, -.022), (.15, -.028), (.04, -.02)]: y = (u - .35) * c; z = v * c; o.append((r, (y * math.cos(a) + z * math.sin(a)) * dreh + zu, -y * math.sin(a) + z * math.cos(a) + .012 * (r / R) ** 2))
        return o
    ringe(N, [prof(r) for r in rs[:12]], m, (True, bruch is not None))
    if bruch is None: ringe(N, [prof(r) for r in rs[11:]], m2, (False, True))
    N.X = X0
def drohne(m):
    sch = nasslack('schale', '#101215', .36); car = nasslack('carbon', '#0b0c0e', .33, kratz=.3); dk = M(PRE + 'dunkel', '#08090a', .6); alu = M(PRE + 'eloxal', '#3b3f45', .34, metal=.9); hell = M(PRE + 'stahl', '#a7abb0', .28, metal=1.); kupf = M(PRE + 'kupfer', '#8a4a22', .4, metal=.9); gum = M(PRE + 'gummi', '#0d0e0f', .85); kab = M(PRE + 'kabel', '#0a0a0b', .45); kro = M(PRE + 'kabelrot', '#7d1a14', .45)
    spi = nasslack('spitze', '#d9d7cd', .40, '#aaa89e', kratz=.15); glas = M(PRE + 'linse', '#030408', .04, coat=1.); band = M(PRE + 'klebeband', '#8e9296', .34, metal=.55); pak = nasslack('ladung', '#33372c', .55, '#1c1f18'); gelb = M(PRE + 'stecker', '#c98a10', .5); N = Netz(PRE + 'drohne')
    # Rumpfschale
    fw = Pc([-.44, -.41, -.34, -.22, 0, .22, .35, .42, .45], [.035, .085, .135, .175, .190, .172, .130, .080, .035]); fo = Pc([-.44, -.36, -.22, -.05, .18, .34, .45], [.050, .088, .128, .152, .150, .118, .070]); fu = Pc([-.44, -.36, -.2, .2, .36, .45], [.020, -.018, -.045, -.045, -.015, .035])
    def rg(y, plus=0., n=44): w, o, u = fw(y) + plus, fo(y) + plus, fu(y) - plus; e = 2 / 3.1; return [(w * math.copysign(abs(math.cos(a)) ** e, math.cos(a)), y, (o + u) / 2 + (o - u) / 2 * math.copysign(abs(math.sin(a)) ** e, math.sin(a))) for a in (TAU * i / n for i in range(n))]
    ringe(N, [rg(y) for y in np.concatenate([[-.44, -.43], np.linspace(-.41, .42, 30), [.44, .45]])], sch)
    for y in (-.265, .285): N.zug(rg(y, .0012), .0028, dk, 6, True)                                                      # umlaufende Fugen
    for s in (-1, 1):
        N.zug([(s * (fw(y) + .001), y, (fo(y) + fu(y)) / 2) for y in np.linspace(-.40, .41, 26)], .0026, dk, 6)
        for i in range(9): y = -.075 + i * .019; N.box((.010, .0075, .034), (s * (fw(y) - .001), y, .085), dk, .002, (0, s * -.10, .3 * s))   # Kühlschlitze
        for y in (-.33, -.20, .20, .35): N.dreh([(0, .003), (.006, .0028), (.0068, 0)], (s * fw(y) * .80, y, fo(y) * .985 - .004), hell, 10)
    for y, l in ((-.262, .135), (.268, .125)):                                                                               # Deckplatten über den Auslegerwurzeln
        z = fo(y) + .001; N.box((.215, l, .012), (0, y, z - .004), alu, .005, (-.24 if y < 0 else .16, 0, 0)); [N.dreh([(0, .0095), (.0055, .009), (.0065, .006)], (sx * .088, y + sy * l * .34, z - .004 + sy * l * .34 * (.24 if y < 0 else -.16) * (-1 if y < 0 else 1) * (-1 if y < 0 else 1)), hell, 10) for sx in (-1, 1) for sy in (-1, 1)]
    for s in (-1, 1): N.box((.016, .150, .052), (s * (fw(-.0) + .004), .165, .040), alu, .006); [N.box((.006, .009, .036), (s * (fw(0) + .013), .112 + i * .021, .040), dk, .001) for i in range(6)]; N.box((.012, .085, .020), (s * (fw(0) - .004), -.150, .035), gelb, .004); [N.box((.014, .009, .021), (s * (fw(0) - .0035), -.178 + i * .019, .035), dk, 0, (.5, 0, 0)) for i in range(4)]
    N.box((.225, .34, .010), (0, .01, .153), car, .004); N.box((.175, .285, .088), (0, .015, .200), dk, .016); N.box((.178, .10, .070), (0, .015, .198), alu, .008)       # Akku mit Riemen, Griff, Anzeige
    for y in (-.075, .105): N.box((.186, .024, .096), (0, y, .200), gum, .010); N.box((.032, .030, .008), (.045, y, .250), hell, .002)
    N.zug([(-.045, -.135, .222), (-.045, -.168, .236), (.045, -.168, .236), (.045, -.135, .222)], .008, gum, 8); led = leu(m, 'akku', '#6dff9a', 5.); [N.box((.009, .004, .009), (-.052 + i * .016, -.1290, .186), led if i < 3 else dk) for i in range(5)]
    for x, k in ((-.018, kro), (.0, kab)): N.zug([(x, .158, .205), (x, .195, .205), (x + .004, .225, .180), (x + .01, .240, .140)], .0068, k, 8)
    N.box((.034, .028, .018), (-.008, .190, .206), gelb, .004); N.dreh([(0, .315), (.030, .313), (.040, .303), (.040, .292), (.034, .287), (0, .287)], (0, .335, 0), sch, 28); N.zyl((0, .335, .10), (0, .335, .290), .0065, car, 10); N.zyl((0, .335, .112), (0, .335, .132), .016, alu, 14)   # Satellitenempfänger
    for s in (-1, 1): N.zug([(s * .085, .375, .100), (s * .105, .392, .170), (s * .118, .405, .285)], [.0075, .006, .0045], gum, 8); N.zyl((s * .083, .373, .090), (s * .088, .378, .118), .011, hell, 12)
    warn = leu(m, 'warnlicht', '#ff2414', 20.); wp = (-.150, .115, .128); N.dreh([(0, .010), (.007, .008), (.010, .002), (.010, -.004)], wp, warn, 14); N.dreh([(.010, .001), (.014, .001), (.014, -.006)], wp, alu, 14)
    # Nase: Fahrkamera, darunter Kamerakugel an einem Bügel
    N.zyl((0, -.425, .040), (0, -.449, .040), .024, alu, 22); N.zyl((0, -.448, .040), (0, -.452, .040), .017, glas, 20)
    N.box((.10, .05, .016), (0, -.275, -.045), alu, .005); [N.box((.010, .036, .075), (s * .056, -.275, -.080), alu, .004) for s in (-1, 1)]; N.dreh([(.046 * math.sin(a), -.046 * math.cos(a)) for a in np.linspace(.02, math.pi - .02, 14)], (0, -.275, -.090), dk, 26); N.zyl((0, -.315, -.096), (0, -.326, -.098), .026, alu, 22); N.zyl((0, -.3255, -.098), (0, -.3275, -.0985), .021, glas, 20)
    # Ausleger, Motoren, Rotoren
    WI = {0: 1.80, 1: 1.36, 2: 1.98, 3: 1.22}; laemp = leu(m, 'lage', '#ff3a22', 2.2)
    for i, (x, y, z) in enumerate(MOT):
        sx, sy = np.sign(x), np.sign(y); a = np.array((sx * .105, sy * .215, .060)); b = np.array((x, y, z - .035)); d = b - a; q = lambda u: tuple(a + d * u)
        N.zyl(q(0), q(1), .0225, car, 20); N.zyl(q(.10), q(.20), .034, alu, 20); N.zyl(q(.12), q(.135), .0365, dk, 20); N.zyl(q(.165), q(.18), .0365, dk, 20); N.zyl(q(.55), q(.565), .0255, alu, 18); n_ = np.cross(d / np.linalg.norm(d), (0, 0, 1)); n_ /= np.linalg.norm(n_)
        for s, k in ((-1, kab), (0, kro), (1, kab)): N.zug([tuple(np.array(q(u)) + n_ * s * .0085 + np.array((0, 0, .0265 + .004 * math.sin(u * 9 + s)))) for u in np.linspace(.17, .90, 9)], .0042, k, 6)
        for u in (.32, .46, .70, .82): N.zyl(q(u), q(u + .012), .0325, gum, 16)
        N.box((.022, .030, .020), tuple(np.array(q(.15)) + (0, 0, .040)), hell, .004)
        N.dreh([(0, -.062), (.030, -.060), (.050, -.050), (.054, -.030), (.054, -.012), (.040, -.008), (0, -.008)], (x, y, z), sch, 28); N.dreh([(0, -.072), (.012, -.070), (.016, -.060)], (x, y, z), laemp, 14); [N.dreh([(.054, -.046 + j * .010), (.062, -.045 + j * .010), (.062, -.041 + j * .010), (.054, -.040 + j * .010)], (x, y, z), alu, 28) for j in range(4)]
        N.dreh([(.046, -.006), (.056, -.004), (.056, .034), (.050, .044), (.026, .050), (0, .050)], (x, y, z), alu, 32); N.dreh([(.0565, .004), (.0565, .012)], (x, y, z), hell, 32); [N.box((.0040, .010, .020), (x + math.cos(w) * .0558, y + math.sin(w) * .0558, z + .020), kupf, 0, (0, 0, w)) for w in np.arange(16) / 16 * TAU]
        N.dreh([(0, .076), (.010, .075), (.020, .070), (.024, .058), (.024, .050)], (x, y, z), hell, 20); N.box((.075, .022, .010), (x, y, z + .060), alu, .003, (0, 0, WI[i])); ri = 1 if sx * sy > 0 else -1
        blatt(N, (x, y, z + .062), WI[i], car, spi, dreh=ri); blatt(N, (x, y, z + .062), WI[i] + math.pi, car, spi, dreh=ri, bruch=.25 if i == 1 else None)   # vorn ist ein Blatt abgebrochen
    # Ladung unter dem Rumpf: festgeklebter Behälter mit Kabel
    zl = -.108; N.zyl((0, -.165, zl), (0, .175, zl), .060, pak, 30); N.dreh([(.060, 0), (.052, .014), (.030, .020), (0, .020)], (0, .175, zl), pak, 30, (0, 1, 0)); N.dreh([(.060, 0), (.052, .014), (.030, .020), (0, .020)], (0, -.165, zl), pak, 30, (0, -1, 0))
    for y in (-.115, .0, .125): N.zyl((0, y - .020, zl), (0, y + .020, zl), .0618, band, 30); [N.box((.010, .040, .075), (s * .058, y, -.066), band, .002, (0, s * .16, 0)) for s in (-1, 1)]
    for s, k in ((-1, kro), (1, kab)): N.zug([(s * .02, .19, zl + .02), (s * .03, .235, zl + .025), (s * .035, .250, zl + .070), (s * .03, .235, -.030)], .0042, k, 6)
    gB = N.n                                                                                                                  # Kufe rechts (+x) ist heil
    for y in (-.17, .19): N.zug([(.120, y * .85, -.030), (.185, y, -.115), (.262, y * 1.08, -.290)], .0125, car, 12); N.zyl((.112, y * .84, -.018), (.128, y * .87, -.044), .021, alu, 14); N.box((.036, .040, .034), (.262, y * 1.08, -.288), alu, .008)
    N.zug([(.262, -.350, -.268), (.262, -.325, -.290), (.262, -.27, -.300), (.262, .29, -.300), (.262, .335, -.292)], .0125, car, 12); [N.zug([(.262, a_, -.300), (.262, b_, -.300)], .0185, gum, 14) for a_, b_ in ((-.25, -.09), (.10, .27))]; gC = N.n
    for y, l in ((-.17, .55), (.19, .30)): N.zug([(-.120, y * .85, -.030), (lerp(-.120, -.185, l), lerp(y * .85, y, l), lerp(-.030, -.115, l))], [.0125, .0115], car, 9); N.zyl((-.112, y * .84, -.018), (-.128, y * .87, -.044), .021, alu, 14)
    V = np.concatenate(N.V); A_, B_ = np.r_[0:gB], np.r_[gB:gC]                                                                  # Schräglage ausrechnen: aufliegen auf heiler Kufe und Ladung
    lo, hi = 0., .7
    for _ in range(40):
        w = (lo + hi) / 2; z = -V[:, 0] * math.sin(-w) * -1 + V[:, 2] * math.cos(w); z = V[:, 2] * math.cos(w) + V[:, 0] * math.sin(w); lo, hi = (w, hi) if z[B_].min() < z[A_].min() else (lo, w)
    z = V[:, 2] * math.cos(w) + V[:, 0] * math.sin(w); print('  m08 Drohne: Schräglage', round(math.degrees(w), 1), 'Grad, tiefster Punkt gesamt/Kufe/Rest', [round(float(q), 3) for q in (z.min(), z[B_].min(), z[A_].min())])
    X = Matrix.Translation((0, 0, -z.min() + .0015)) @ Matrix.Rotation(-w, 4, 'Y')
    # abgebrochene Kufe und Blattstück liegen davor
    T_ = Netz(PRE + 'truemmer'); T_.X = Matrix.Translation((-.62, -.40, .016)) @ Matrix.Rotation(1.25, 4, 'Z'); T_.zug([(-.10, 0, 0), (.36, 0, 0), (.40, 0, .012)], .0125, car, 12); T_.zug([(.02, 0, .003), (.20, 0, .003)], .0185, gum, 14); T_.zug([(.24, 0, .004), (.27, .10, .012), (.30, .16, .020)], [.0125, .0125, .010], car, 10); T_.box((.036, .040, .034), (.24, 0, .004), alu, .008)
    T_.X = Matrix.Translation((-.86, .16, .010)) @ Matrix.Rotation(-.7, 4, 'Z') @ Matrix.Rotation(math.radians(-10), 4, 'X') @ Matrix.Translation((-.31, 0, 0)); ch = blatt
    X1 = T_.X; blatt(T_, (0, 0, 0), 0, car, spi); T_.X = Matrix(); return N, T_, X, warn, wp

# ---------- Einsatzwagen (Maße in m, Nase −y) ----------
def wagen(m):
    R = Riss(-3.2, 3.2, 0, 2.8, 1024)
    R.viel(2, [(-2.12, 1.30), (-1.95, 1.42), (-1.13, 2.26), (-.98, 2.40), (-1.3, 2.8), (-3.2, 2.8), (-3.2, 1.30)]); R.viel(0, [(-1.66, 1.44), (-.96, 2.13), (-.50, 2.17), (-.50, 1.44)])
    for a, b in ((-.34, .92), (1.10, 2.62)): R.rund(0, a, 1.46, b, 2.17, .09); R.rund(1, a - .03, 1.43, b + .03, 2.20, .11, 200, .028)
    R.linie(1, [(-1.72, 1.40), (-.98, 2.17), (-.46, 2.21), (-.46, 1.40)], .035, 220, True)
    R.linie(1, [(-1.86, 1.36), (-1.80, .62), (-1.55, .48), (-.42, .48), (-.42, 2.30), (-1.0, 2.28)], .020, 200); R.linie(1, [(1.00, .48), (1.00, 2.32), (-.42, 2.32)], .020, 200); R.linie(1, [(-.42, 1.33), (2.72, 1.33)], .035, 180); R.linie(1, [(-2.92, 1.02), (-2.02, 1.26)], .02, 200); R.linie(1, [(2.76, .45), (2.76, 2.4)], .02, 170); R.linie(1, [(-3.2, .47), (3.2, .47)], .03, 160)
    for y in (-1.98, 1.72): R.kreis(1, y, .36, .435)
    for y in (-.62, 1.14): R.rund(1, y - .10, 1.17, y + .10, 1.22, .02)
    a = R.arr()
    def f(nt, b):
        L = nt.links; ob = attr(nt, 'ort'); q = xyz_(nt, ob); gs, fu, ws = bild(nt, a, 'wagenriss', kombi(nt, re_(nt, 'DIVIDE', re_(nt, 'ADD', q[1], 3.2), 6.4), re_(nt, 'DIVIDE', q[2], 2.8))); ax = re_(nt, 'ABSOLUTE', q[0]); g = re_(nt, 'MAXIMUM', _bereich(nt, gs, .4, .6), re_(nt, 'MULTIPLY', _bereich(nt, ws, .4, .6), _bereich(nt, ax, .835, .82)))
        seite = _bereich(nt, ax, .80, .86); bl = re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', _bereich(nt, q[2], .86, .868), _bereich(nt, q[2], 1.232, 1.224)), _bereich(nt, q[1], -2.75, -2.73)); ge = re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', _bereich(nt, q[2], .772, .780), _bereich(nt, q[2], .838, .830)), _bereich(nt, q[1], -2.75, -2.73))
        c = _misch(nt, _rau(nt, ob, 1.2, 4, .3, .7), '#c3c8cc', '#a9afb5'); c = _misch(nt, bl, c, '#0d2f7c'); c = _misch(nt, ge, c, '#c8b820'); c = _misch(nt, _bereich(nt, q[2], .80, .40, 0, .55), c, '#3a3631'); c = _misch(nt, _bereich(nt, q[2], .435, .425), c, '#0c0d0f'); c = _misch(nt, re_(nt, 'MULTIPLY', fu, seite), c, '#07080a'); L.new(_misch(nt, g, c, '#05080c'), b.inputs['Base Color'])
        L.new(re_(nt, 'MULTIPLY_ADD', g, -.22, .27), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .5; b.inputs['Specular IOR Level'].default_value = .55; L.new(_bump(nt, _rau(nt, ob, 42, 2, .55, .62), .18, .0003), b.inputs['Normal'])
    la = G_(PRE + 'wagenlack', f); N = Netz(PRE + 'wagen'); dk = M(PRE + 'dunkel', '#08090a', .6); gum = M(PRE + 'gummi', '#0d0e0f', .85); fel = M(PRE + 'felge', '#7f858b', .35, metal=.9); weiss = M(PRE + 'schildweiss', '#c9ccce', .5)
    w = Pc([-2.96, -2.90, -2.72, -2.3, -1.6, 2.5, 2.85, 2.95], [.74, .86, .955, .985, 1.0, 1.0, .985, .95]); zo = Pc([-2.96, -2.86, -2.5, -2.08, -1.1, -.75, 0, 2.4, 2.84, 2.95], [.92, 1.03, 1.17, 1.30, 2.30, 2.44, 2.50, 2.50, 2.46, 2.36]); zu = Pc([-2.96, -2.8, -2.4, 2.6, 2.95], [.40, .32, .27, .27, .34])
    def rg(y, n=56):
        o, u, b = zo(y), zu(y), w(y); e = 2 / 7.; P = []
        for i in range(n): a = TAU * i / n; z = (o + u) / 2 + (o - u) / 2 * math.copysign(abs(math.sin(a)) ** e, math.sin(a)); P.append((b * math.copysign(abs(math.cos(a)) ** e, math.cos(a)) * (1 - .145 * max(0., (z - 1.25) / 1.25) ** 1.35), y, z))
        return P
    ringe(N, [rg(y) for y in np.concatenate([np.linspace(-2.96, -2.7, 7), np.linspace(-2.6, -.7, 26), np.linspace(-.5, 2.5, 13), np.linspace(2.65, 2.95, 7)])], la); N.box((1.6, 5.2, .20), (0, 0, .27), dk, .05)
    sl = leu(m, 'scheinwerfer', '#eaf1ff', 30.); hl = leu(m, 'rueck', '#ff1a12', 6.)
    for s in (-1, 1):
        for y in (-1.98, 1.72): N.zyl((s * .78, y, .355), (s * 1.012, y, .355), .355, gum, 30); N.zyl((s * .90, y, .355), (s * 1.020, y, .355), .215, fel, 22); N.zyl((s * .90, y, .355), (s * 1.028, y, .355), .06, dk, 12); [N.box((.012, .036, .13), (s * 1.017, y + .125 * math.cos(v), .355 + .125 * math.sin(v)), dk, 0, (v + math.pi / 2, 0, 0)) for v in np.arange(6) / 6 * TAU]
        N.box((.36, .16, .20), (s * .66, -2.825, .86), dk, .05, (.35, 0, -s * .28)); N.box((.22, .06, .11), (s * .655, -2.900, .865), sl, .025, (.35, 0, -s * .28)); N.box((.08, .05, .20), (s * 1.03, -1.52, 1.50), dk, .02); N.box((.15, .13, .30), (s * 1.12, -1.56, 1.56), dk, .05); N.box((.10, .05, .42), (s * .90, 2.945, 1.30), hl, .02); N.box((.18, .05, .07), (s * .60, -2.955, .46), sl, .02)
    N.box((1.05, .06, .16), (0, -2.955, .74), dk, .03); N.box((1.5, .08, .16), (0, -2.945, .44), dk, .04); N.box((.52, .02, .11), (0, -2.985, .53), weiss, .006); [N.zug([(x, -2.10, 1.335), (x + .30, -1.86, 1.55), (x + .52, -1.80, 1.62)], .012, dk, 5) for x in (-.62, .04)]
    zb = 2.50; bl = [leu(m, f'blau{i}', '#1f5cff', 9.) for i in range(2)]; N.box((1.46, .34, .06), (0, -.52, zb + .02), dk, .02); N.box((.42, .30, .13), (0, -.52, zb + .10), M(PRE + 'balken', '#8b9096', .4), .03)
    for i, s in enumerate((-1, 1)): N.box((.50, .30, .15), (s * .475, -.52, zb + .115), bl[i], .055)
    for x in (-.55, .55): N.zug([(x, 0., zb + .05), (x, 2.4, zb + .05)], .022, dk, 6); [N.box((.05, .08, .07), (x, y, zb + .01), dk, .01) for y in (.02, .8, 1.6, 2.38)]
    N.zyl((.3, 2.5, zb - .02), (.34, 2.66, zb + .75), .010, dk, 5); return ordnen(N.netz()), bl

# ---------- Einsatzkräfte ----------
def einsatzkraft(m, wer, ort, rz, s, i):
    """gesichtslose Figur in dunkler Schutzkleidung mit Helm, Weste und Reflexstreifen; dreht langsam den Kopf. Gibt (Objekte, stell) zurück"""
    P1, P2 = punkte(wer, 'steht'), punkte(wer, 'steht2'); Fi = _daten_(wer)
    def f(nt, b):
        L = nt.links; ob = _map(nt, (1, 1, 1)); z = xyz_(nt, ob)[2]; c = _misch(nt, _rau(nt, ob, 9, 4, .3, .7), '#12161d', '#1d232c'); c = _misch(nt, _bereich(nt, z, .15, .13), c, '#070708'); st = 0.
        for a, e in ((.335, .375), (1.000, 1.045), (1.235, 1.280)): k = re_(nt, 'MULTIPLY', _bereich(nt, z, a - .004, a + .004), _bereich(nt, z, e + .004, e - .004)); st = k if isinstance(st, float) else re_(nt, 'MAXIMUM', st, k)
        c = _misch(nt, _bereich(nt, z, 1.47, 1.49), c, '#0b0c0f'); L.new(_misch(nt, st, c, '#c9cfc6'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Sheen Weight'].default_value = .15; L.new(_mal(nt, _misch(nt, .0, '#c9d2c8', '#c9d2c8'), re_(nt, 'MULTIPLY', st, .55)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, .5)), 16, 4, .3, .7), .5, .02), b.inputs['Normal'])
    neu = PRE + 'uniform' not in bpy.data.materials; un = G_(PRE + 'uniform', f); un.cycles.emission_sampling = 'NONE'; m.glut(un) if neu else None
    dk = M(PRE + 'dunkel', '#08090a', .6); he = M(PRE + 'helm', '#22272f', .28, coat=.6); re = M(PRE + 'reflex', '#c9cfc6', .4); kopf = P1[:, 2] > 1.58; A, B = P1[kopf], P2[kopf]; ca, cb = A.mean(0), B.mean(0); U, _, Vt = np.linalg.svd((A - ca).T @ (B - cb)); D_ = np.diag((1, 1, np.sign(np.linalg.det(Vt.T @ U.T)))); Q = Vt.T @ D_ @ U.T
    def paar(name, V, F, V2, mats, idx, glatt):
        me = bpy.data.meshes.new(PRE + name); me.from_pydata(V.tolist(), [], F); [me.materials.append(q) for q in mats]; me.polygons.foreach_set('material_index', idx); me.polygons.foreach_set('use_smooth', glatt); me.update(); o = link(bpy.data.objects.new(PRE + name, me)); o.matrix_basis = auf(*ort, s, 0.) @ Matrix.Rotation(-KIPP, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z'); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='kopf'); k.data.foreach_set('co', V2.astype(np.float32).ravel()); k.value = 0.; m.vals.append((k, 'value')); m.an(o); return k
    N = Netz(PRE + 'helm'); c = (float(ca[0]), float(ca[1]) + .008, float(A[:, 2].max()) - .115); N.dreh([(.132, -.030), (.130, .0), (.126, .045), (.108, .088), (.070, .118), (.030, .130), (0, .132)], c, he, 26); N.dreh([(.124, -.030), (.150, -.040), (.152, -.034), (.132, -.020)], (c[0], c[1] + .012, c[2]), he, 26); N.dreh([(.1325, .004), (.1325, .018)], c, re, 26); N.box((.022, .20, .020), (c[0], c[1], c[2] + .122), he, .008); N.box((.15, .035, .10), (c[0], c[1] + .098, c[2] - .078), dk, .02)
    V = np.concatenate(N.V); K = [paar('helm', V, N.F, (V - ca) @ Q.T + cb, N.M, N.I, N.S), paar('kraft', P1, Fi.tolist(), P2, [un], [0] * len(Fi), [True] * len(Fi))]
    N = Netz(PRE + 'weste'); N.X = auf(*ort, s, 0.) @ Matrix.Rotation(-KIPP, 4, 'X') @ Matrix.Rotation(rz, 4, 'Z'); rue = float(P1[(P1[:, 2] > 1.1) & (P1[:, 2] < 1.35)][:, 1].max()); N.box((.32, .07, .40), (0, rue + .008, 1.20), M(PRE + 'weste', '#161a20', .75), .03); N.box((.24, .02, .045), (0, rue + .046, 1.29), re, .004); [N.box((.07, .05, .12), (x, rue + .052, 1.07), dk, .015) for x in (-.09, .0, .09)]; N.box((.05, .03, .11), (.13, rue + .035, 1.40), dk, .008); N.zyl((.14, rue + .035, 1.45), (.145, rue + .04, 1.60), .006, dk, 5); m.an(N.fertig())
    def stell(u):
        for k in K: k.value = u
    return stell
def _daten_(wer):
    z = np.load(f'{D}/figuren.npz'); return z[wer + '_i'].astype(np.int32)

# ---------- Flugzeug (Maße in m, Nase −y bei y = 0, Boden z = 0) ----------
def flugzeug(m, X):
    R = Riss(-1, 55, 0, 19, 1024); R.viel(0, [(1.55, 6.05), (3.95, 6.55), (4.15, 7.35), (3.2, 7.55), (2.1, 6.95)])
    for a, b in (((2.62, 6.1), (2.95, 7.6)), ((3.42, 6.2), (3.62, 7.6))): R.linie(0, [a, b], .10, 0)
    for y0, z0, y1, z1, r in ((5.4, 4.6, 6.4, 6.9, .2), (11.0, 5.0, 15.6, 8.35, .25), (10.7, 3.0, 13.6, 4.5, .2), (36.5, 3.1, 39.2, 4.5, .2)): R.rund(1, y0, z0, y1, z1, r, 230, .09)
    for y in np.arange(8, 46, 3.1): R.linie(1, [(y, 1.5), (y, 9.2)], .035, 90)
    R.viel(2, [(41.0, 19), (55, 19), (55, 9.4), (47.5, 8.4), (43.6, 8.6), (38.5, 8.55)]); R.viel(2, [(-1, 4.5), (8, 4.05), (55, 4.05), (55, 0), (-1, 0)], 120); a = R.arr()
    def f(nt, b):
        L = nt.links; o = attr(nt, 'ort'); q = xyz_(nt, o); gl, fu, fa = bild(nt, a, 'flugriss', kombi(nt, re_(nt, 'DIVIDE', re_(nt, 'ADD', q[1], 1.), 56.), re_(nt, 'DIVIDE', q[2], 19.))); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5, .12, .5); L.new(o, mp.inputs[0])
        c = _misch(nt, _rau(nt, mp.outputs[0], 1.6, 5, .3, .72), '#dfe2e4', '#b9bdc0'); c = _misch(nt, _bereich(nt, fa, .30, .42), c, '#8c9298'); c = _misch(nt, _bereich(nt, fa, .72, .82), c, '#2d6a80'); c = _mal(nt, c, re_(nt, 'MULTIPLY_ADD', fu, -.62, 1.)); g = _bereich(nt, gl, .4, .6); L.new(_misch(nt, g, c, '#06080b'), b.inputs['Base Color']); L.new(re_(nt, 'MULTIPLY_ADD', g, -.20, .32), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .3
    la = G_(PRE + 'fluglack', f); al = M(PRE + 'lippe', '#b9bec3', .22, metal=1.); dk = M(PRE + 'dunkel', '#08090a', .6); gum = M(PRE + 'gummi', '#0d0e0f', .85); st = M(PRE + 'fahrwerk', '#8d9296', .45, metal=.5); N = Netz(PRE + 'flugzeug'); N.X = X
    r = Pc([0, .35, 1.1, 2.4, 4.2, 6.4, 8.2, 37, 42, 47, 51.5, 54], [.06, .85, 1.62, 2.34, 2.84, 3.06, 3.12, 3.12, 2.72, 1.85, .95, .38]); zc = Pc([0, 1.1, 2.4, 4.2, 8.2, 37, 42, 47, 51.5, 54], [4.95, 5.02, 5.20, 5.42, 5.62, 5.62, 5.92, 6.62, 7.30, 7.62])
    ringe(N, [[(r(y) * math.cos(w), y, zc(y) + r(y) * math.sin(w)) for w in np.arange(40) / 40 * TAU] for y in np.concatenate([[0, .12, .35, .7], np.linspace(1.1, 8.2, 14), np.linspace(11, 37, 9), np.linspace(39, 54, 13)])], la)
    def flaeche(p0, t0, d0, p1, t1, d1, k=5, n=11, hoch=False):
        def prof(p, t, d):
            U = (1 - np.cos(np.linspace(0, math.pi, n))) / 2; D_ = d * 2.96 * (.2969 * np.sqrt(U) - .126 * U - .3516 * U ** 2 + .2843 * U ** 3 - .1036 * U ** 4); O = [(u, v) for u, v in zip(U, D_)] + [(u, -v) for u, v in zip(U[::-1][1:-1], D_[::-1][1:-1])]; return [((p[0] + v, p[1] + u * t, p[2]) if hoch else (p[0], p[1] + u * t, p[2] + v)) for u, v in O]
        ringe(N, [prof([lerp(a_, b_, q) for a_, b_ in zip(p0, p1)], lerp(t0, t1, q), lerp(d0, d1, q)) for q in np.linspace(0, 1, k)], la)
    fl = M(PRE + 'fluegel', '#9da3a8', .38, metal=.35); kl = la
    for s in (-1, 1):
        flaeche((s * 1.5, 20.5, 4.3), 11.2, 1.35, (s * 9.2, 25.4, 5.0), 6.6, .75); flaeche((s * 9.2, 25.4, 5.0), 6.6, .75, (s * 21.8, 32.4, 6.3), 2.7, .30); flaeche((s * 21.8, 32.4, 6.3), 2.7, .30, (s * 22.4, 34.2, 8.2), 1.1, .12, 3); flaeche((s * .8, 46.6, 7.2), 5.6, .55, (s * 9.6, 51.4, 8.0), 2.3, .22)
        x, y, z = s * 8.7, 18.9, 2.75; N.dreh([(1.30, .55), (1.42, .12), (1.56, 0), (1.72, .12), (1.86, .9), (1.88, 2.2), (1.74, 3.8), (1.42, 5.0), (1.30, 5.0)], (x, y, z), la, 36, (0, 1, 0)); N.dreh([(1.33, .40), (1.42, .10), (1.56, -.03), (1.70, .10), (1.75, .22)], (x, y, z), al, 36, (0, 1, 0)); N.dreh([(1.34, .85), (.1, .85)], (x, y, z), dk, 36, (0, 1, 0)); N.dreh([(0, .15), (.16, .28), (.38, .62), (.42, .84)], (x, y, z), M(PRE + 'nabe', '#4a4f55', .4), 20, (0, 1, 0))
        for w in np.arange(18) / 18 * TAU: u = np.array((math.cos(w), 0, math.sin(w))); v = np.array((-math.sin(w), 0, math.cos(w))); c = np.array((x, y + .74, z)); N.flach([tuple(c + u * .40), tuple(c + u * 1.32 + v * .02), tuple(c + u * 1.30 + v * .30 + (0, .08, 0)), tuple(c + u * .42 + v * .10 + (0, .08, 0))], fl)
        N.dreh([(1.05, 4.6), (.85, 5.6), (.30, 6.6), (0, 6.8)], (x, y, z), st, 24, (0, 1, 0)); N.prisma([(y + 1.4, z + 1.7), (y + 5.6, z + 1.35), (y + 9.0, z + 2.1), (y + 7.0, z + 2.5)], x - .16, x + .16, la, 'x')
        for j in (-1, 1):
            for yy in (28.1, 29.6): N.zyl((s * 4.3 + j * .30, yy, .62), (s * 4.3 + j * .78, yy, .62), .62, gum, 20); N.zyl((s * 4.3 + j * .30, yy, .62), (s * 4.3 + j * .80, yy, .62), .30, st, 14)
        N.zyl((s * 4.3, 28.85, .6), (s * 4.0, 28.85, 4.2), .22, st, 10); N.box((.12, 2.6, 1.5), (s * 5.0, 28.9, 2.9), la, .05); N.zyl((s * .16, 5.6, .50), (s * .48, 5.6, .50), .50, gum, 18)
    N.zyl((0, 5.6, .5), (0, 5.3, 2.8), .15, st, 10); [N.box((.05, 1.5, 1.0), (s * .55, 5.3, 2.35), la, .02) for s in (-1, 1)]; flaeche((0, 41.5, 7.6), 10.4, 1.0, (0, 50.3, 17.4), 4.2, .42, 6, 11, True)
    # großes Frachttor vorn links, offen: warmes Licht im Laderaum, Tor hochgeklappt; davor die Hebebühne mit Containern
    in_ = leu(m, 'laderaum', '#ffb45c', 2.6); al2 = M(PRE + 'uld', '#9aa1a7', .38, metal=.6); W0, W1 = math.radians(-10), math.radians(56); r_ = lambda k, w: (k * math.cos(w), 5.62 + k * math.sin(w)); n = 7; A = [r_(3.15, lerp(W0, W1, i / n)) for i in range(n + 1)]
    N.add([(x, y, z) for x, z in A for y in (11.1, 15.5)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], in_, True); [N.zug([(x + .05, y, z) for x, z in A], .10, st, 5) for y in (11.05, 15.55)]
    x0, z0 = A[-1]; q = math.radians(64); K_ = [(x0 + (x - x0) * math.cos(q) - (z - z0) * math.sin(q), z0 + (x - x0) * math.sin(q) + (z - z0) * math.cos(q)) for x, z in A]
    N.add([(x + d, y, z + d * .5) for d in (0, .16) for x, z in K_ for y in (11.1, 15.5)], [(2 * i + k, 2 * i + 1 + k, 2 * i + 3 + k, 2 * i + 2 + k) for i in range(n) for k in (0, 2 * n + 2)], la, True); [N.box((.9, 1.75, 1.6), (3.3, y, 5.9), al2, .06) for y in (12.2, 14.3)]
    N.box((4.4, 4.2, .35), (6.1, 13.3, 4.75), M(PRE + 'geraetgelb', '#b98a12', .5), .06); N.box((4.6, 4.2, .7), (6.1, 13.3, .85), M(PRE + 'geraetgelb', '#b98a12', .5), .1); [N.zyl((6.1 + a_ * 1.9, 13.3 + b_ * 1.9, 1.1), (6.1 - a_ * 1.9, 13.3 + b_ * 1.9, 4.6), .11, st, 6) for a_ in (-1, 1) for b_ in (-1, 1)]; [N.zyl((6.1 + a_ * 1.7, 13.3 + b_ * 1.5, .42), (6.1 + a_ * 1.7, 13.3 + b_ * 2.05, .42), .42, gum, 14) for a_ in (-1, 1) for b_ in (-1, 1)]; N.box((2.4, 3.2, 2.3), (6.4, 13.4, 6.10), al2, .08)
    for i, (xx, yy) in enumerate(((13.5, 7.5), (17.5, 8.6), (21.5, 9.7), (27.0, 17.5), (31., 18.6))): N.box((3.1, 2.6, .28), (xx, yy, .75), dk, .05); N.box((2.9, 2.4, 2.25), (xx, yy, 2.05), al2 if i % 2 else M(PRE + 'uld2', '#8f959a', .42, metal=.5), .10); [N.zyl((xx + a_, yy - 1.32, .32), (xx + a_, yy + 1.32, .32), .30, gum, 12) for a_ in (-1.1, 1.1)]
    o = m.an(N.fertig()); ordnen(o.data); ort_merken(o.data, X.inverted()); return o

# ---------- Kontrollturm, Halle ----------
def turm(m, x, y, h=.52):
    """Schaft aus Beton mit Lichtschlitz, ausladende Kanzel mit schrägem Glas, Dach mit Antennen; Radarbalken dreht"""
    z = bod(y); be = G_(PRE + 'turmbeton', lambda nt, b: (nt.links.new(_mal(nt, _misch(nt, _rau(nt, _map(nt, (1, 1, 1)), 30, 5, .3, .7), '#9a958c', '#6d6a66'), _rau(nt, _map(nt, (160, 160, 9)), 1., 4, .4, .75, 1.05, .72)), b.inputs['Base Color']), b.inputs['Roughness'].__setattr__('default_value', .8))); dk = M(PRE + 'dunkel', '#08090a', .6); N = Netz(PRE + 'turm'); a8 = math.pi / 8; X0 = (x, y, z)
    N.dreh([(.0300, 0), (.0300, .020), (.0255, .024), (.0220, h * .80), (.0235, h * .82), (.0440, h * .885), (.0455, h * .895), (.0455, h * .905)], X0, be, 8, glatt=False, a0=a8); N.dreh([(.0460, h * .905), (.0490, h * .905), (.0490, h * .912), (.0425, h * .912)], X0, dk, 8, glatt=False, a0=a8)
    gl = leu(m, 'kanzel', '#bfe6c8', 1.7); g2 = leu(m, 'schlitz', '#ffcf8a', 2.0); zk0, zk1 = h * .912, h * 1.0; r0, r1 = .0400, .0470; V = []; F = []
    N.dreh([(r0, zk0), (r1, zk1)], X0, gl, 8, glatt=False, a0=a8)
    for i in range(16): w = TAU * i / 16 + a8; k = 1. if i % 2 == 0 else math.cos(a8); p = lambda r, q: (x + r * k * math.cos(w), y + r * k * math.sin(w), z + q); N.zyl(p(r0 + .0004, zk0), p(r1 + .0004, zk1), .0007 if i % 2 else .0011, dk, 5)
    N.dreh([(.0470, zk1), (.0525, zk1 + .001), (.0535, zk1 + .007), (.0460, zk1 + .012), (0, zk1 + .015)], X0, M(PRE + 'turmdach', '#3a3f45', .5), 8, glatt=False, a0=a8); N.zyl((x, y, z + zk1 + .012), (x, y, z + zk1 + .034), .0045, be, 10); [N.zyl((x + a_, y + b_, z + zk1 + .012), (x + a_, y + b_, z + zk1 + c_), .0008, dk, 5) for a_, b_, c_ in ((.030, -.010, .060), (-.028, .012, .075), (-.020, -.024, .045), (.018, .026, .052))]
    for q in np.linspace(.09, .76, 11): N.box((.0045, .003, .022 * h / .52), (x + .003, y - lerp(.0275, .0222, q / .8) * math.cos(a8) * .985, z + h * q), g2)
    for q in (.30, .60): N.dreh([(.0262 - .004 * q, h * q), (.0275 - .004 * q, h * q + .001), (.0262 - .004 * q, h * q + .003)], X0, dk, 8, glatt=False, a0=a8)
    N.box((.085, .06, .035), (x + .005, y - .005, z + .0175), be, .002); [N.box((.010, .002, .010), (x - .022 + i * .016, y - .0358, z + .022), g2) for i in range(4)]; m.an(N.fertig())
    R = Netz(PRE + 'radar'); R.box((.052, .0045, .0095), (0, -.002, .0065), M(PRE + 'radarweiss', '#c8ccd0', .45), .002, (-.15, 0, 0)); R.zyl((0, 0, -.001), (0, 0, .004), .004, dk, 10); [R.zyl((q, .001, .006), (q * .4, .010, .004), .0005, dk, 4) for q in (-.02, .02)]; o = m.an(R.fertig((x, y, z + zk1 + .036)), bewegt=True); rot = leu(m, 'hindernis', '#ff2a1c', 14.); K = Netz(PRE + 'hindernis'); K.dreh([(.0016, 0), (.002, .002), (.0012, .0042), (0, .0046)], (x - .028, y + .012, z + zk1 + .075), rot, 10); m.an(K.fertig()); return o, rot, (x - .028, y + .012, z + zk1 + .077)
def halle(m, y):
    """Frachthalle als Kulisse: Trapezblech, fünf Sektionaltore, drei davon offen mit warm beleuchtetem Innenraum und Regalen"""
    z = bod(y) - .001; X0, X1, h = -.300, .392, .165; dk = M(PRE + 'dunkel', '#08090a', .6)
    def blech(nt, b):
        w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.inputs['Scale'].default_value = 52; nt.links.new(_map(nt, (1, 1, 1)), w.inputs[0]); nt.links.new(_mal(nt, _mal(nt, _misch(nt, _rau(nt, _map(nt, (1, 1, 1)), 12, 4, .3, .7), '#5d666d', '#485057'), _rau(nt, _map(nt, (90, 90, 7)), 1., 4, .4, .75, 1.05, .75)), re_(nt, 'MULTIPLY_ADD', w.outputs['Fac'], .45, .62)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45; b.inputs['Metallic'].default_value = .3; nt.links.new(_bump(nt, w.outputs['Fac'], .8, .0015), b.inputs['Normal'])
    bl = G_(PRE + 'trapezblech', blech); to = M(PRE + 'tor', '#7c848a', .5); inn = leu(m, 'halleninnen', '#ffb866', 1.5); inn2 = leu(m, 'hallenlicht', '#ffe2b0', 9.); N = Netz(PRE + 'halle'); T_ = [(-.215 + i * .125, .082, .105) for i in range(5)]; off = {0: 1., 1: .15, 2: 1., 3: .0, 4: .85}
    xs = sorted({X0, X1, *[x + s * b / 2 for x, b, _ in T_ for s in (-1, 1)]}); ht = T_[0][2]
    for a, b in zip(xs[:-1], xs[1:]):
        tor = any(abs((a + b) / 2 - x) < .01 for x, _, _ in T_); z0 = ht if tor else 0.; N.box((b - a, .012, h - z0), ((a + b) / 2, y, z + (h + z0) / 2), bl)
    N.box((X1 - X0 + .010, .020, .012), ((X0 + X1) / 2, y - .002, z + h + .004), M(PRE + 'attika', '#2b3036', .5), .002); N.box((X1 - X0, .004, .006), ((X0 + X1) / 2, y - .008, z + ht + .016), dk)
    N.flach([(X0, y + .024, z), (X1, y + .024, z), (X1, y + .024, z + ht + .01), (X0, y + .024, z + ht + .01)], inn)
    for i, (x, b, _) in enumerate(T_):
        zu = (1 - off[i]) * ht
        if zu > .002:
            for j in range(round(zu / .0175)): N.box((b, .004, .0168), (x, y + .001, z + ht - .0175 * (j + .5)), to, .0012)
        [N.box((.004, .006, ht + .004), (x + s * (b / 2 + .001), y - .007, z + ht / 2), M(PRE + 'geraetgelb', '#b98a12', .5)) for s in (-1, 1)]; N.box((.018, .004, .0025), (x, y - .010, z + ht + .024), inn2)
        if off[i] > .5:
            for k in range(3): N.box((.002, .006, ht), (x - .034 + k * .034, y + .017, z + ht / 2), dk); N.box((b, .006, .0025), (x, y + .017, z + .030 + k * .030), dk)
            for k, (u, v, q) in enumerate(((-.020, .0105, .020), (.016, .009, .017), (-.016, .0405, .018), (.020, .0405, .016), (.0, .0705, .018))): N.box((.024, .006, q), (x + u, y + .014, z + v + q * .3), M(PRE + ('kiste1' if k % 2 else 'kiste2'), '#4b3a28' if k % 2 else '#30383f', .8), .001)
    m.an(N.fertig()); return [((x, y - .016, z + ht + .024), (1., .82, .55), .030, .55) for x, _, _ in T_]

def bau():
    m = Mini(8); rk = np.random.default_rng(8)
    # ---- Himmel: tief hängende Wolken, von unten gelblich angestrahlt ----
    sky = verlauf_mat(PRE + 'himmel', [(0, '#c98a45'), (.24, '#a87340'), (.38, '#66523f'), (.55, '#343a45'), (.78, '#1d2636'), (1, '#182030')], .85); nt = sky.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links; alt = b.inputs['Emission Color'].links[0].from_socket; tc = _map(nt, (1, 1, 1)); q = xyz_(nt, tc)
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 2.2, 6.2); L.new(tc, mp.inputs[0]); wo = _rau(nt, mp.outputs[0], 1., 7, .40, .74, 0, 1., .5); c = _misch(nt, re_(nt, 'MULTIPLY', wo, _bereich(nt, q[2], .20, .50, .25, .80)), alt, _misch(nt, _bereich(nt, q[2], .35, .95), '#a87f52', '#3d4552')); L.new(c, b.inputs['Emission Color'])
    L.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0.; huelle(m, sky, M(PRE + 'boden', '#0b0c0e', .9), RND); ziehen = mp.inputs['Location']; m.vals.append((ziehen, 'default_value'))
    # ---- Vorfeld ----
    vm = vorfeld_mat(); wl = next(n for n in vm.node_tree.nodes if n.name == 'welle').inputs['W']; m.vals.append((wl, 'default_value')); ring = [n.inputs[1] for n in vm.node_tree.nodes if n.name.startswith('ringe')]; [m.vals.append((k, 'default_value')) for k in ring]; y0 = .004; ys = [y0] + list(np.linspace(T - RND, T, 12)); P = [(-wand_x(y) + .0002, y) for y in ys] + [(wand_x(y) - .0002, y) for y in ys[::-1]]
    F = Netz(PRE + 'vorfeld'); F.add([(x, y, bod(y)) for x, y in P], [tuple(range(len(P)))[::-1]], vm); F.add([(-.4998, y0, .0), (.4998, y0, .0), (.4998, y0, bod(y0)), (-.4998, y0, bod(y0))], [(0, 1, 2, 3)], schnitt_mat()); m.an(F.fertig())
    # ---- Drohne ----
    N, T_, XD, warn, wp = drohne(m); sd = .282; ob = m.an(link(bpy.data.objects.new(PRE + 'drohne', ordnen(N.netz())))); XB = auf(.004, .488, sd, math.radians(80)); ob.matrix_basis = XB @ XD; tr = m.an(link(bpy.data.objects.new(PRE + 'truemmer', ordnen(T_.netz())))); tr.matrix_basis = XB
    pw = XB @ XD @ Vector(wp); hw = hoefe(m, PRE + 'hofwarn', [(tuple(pw + Vector((0, -.006, .001))), (1., .10, .05), .026, 1.1)], 1.)
    # ---- Einsatzwagen, Einsatzkräfte ----
    me, bl = wagen(m); sch_ = Matrix.Identity(4); sch_[2][1] = STEIG; wx, wy = .212, .880; XW = Matrix.Translation((wx, wy, bod(wy) + .0006)) @ sch_ @ Matrix.Rotation(math.radians(-30), 4, 'Z') @ Matrix.Diagonal((.066, .066, .066, 1)); ort_merken(me); me.transform(XW); me.update(); w = m.an(link(bpy.data.objects.new(PRE + 'wagen', me)))
    st1 = einsatzkraft(m, 'p1', (-.212, .785), math.radians(200), .096, 0); st2 = einsatzkraft(m, 'p7', (-.128, .812), math.radians(156), .094, 1)
    # ---- Flugzeug, Halle, Turm ----
    s = 1 / 54.; sh = Matrix.Identity(4); sh[2][1] = STEIG; XF = Matrix.Translation((-.375, .920, bod(.920))) @ sh @ Matrix.Diagonal((1, .27, 1, 1)) @ Matrix.Rotation(math.radians(-35), 4, 'Z') @ Matrix.Diagonal((s, s, s, 1)); flugzeug(m, XF)
    HO = halle(m, 1.162); radar, rot, prot = turm(m, .368, 1.080)
    # ---- Lichtmast ----
    al = M(PRE + 'mastalu', '#8b9197', .35, metal=.8); dk = M(PRE + 'dunkel', '#08090a', .6); ge = M(PRE + 'geraetgelb', '#b98a12', .5); flut = leu(m, 'flut', '#f4f8ff', 60.); N = Netz(PRE + 'lichtmast'); lx, ly, lz = LAMPE; zb = bod(ly); g_ = Vector(ZIEL) - Vector(LAMPE)
    N.box((.062, .040, .030), (lx, ly, zb + .026), ge, .004); N.box((.052, .034, .006), (lx, ly, zb + .043), dk, .002); [N.box((.012, .001, .003), (lx - .018 + i * .018, ly - .0205, zb + .022 + (i % 2) * .008), dk) for i in range(3)]; [N.zyl((lx + a, ly - .024, zb + .011), (lx + a, ly - .018, zb + .011), .0105, M(PRE + 'gummi', '#0d0e0f', .85), 18) for a in (-.020, .020)]; [N.zyl((lx + a * .03, ly + b_ * .02, zb + .018), (lx + a * .055, ly + b_ * .034, bod(ly + b_ * .034) + .002), .0016, al, 6) for a in (-1, 1) for b_ in (-1, 1)]; [N.zyl((lx + a * .055, ly + b_ * .034, bod(ly + b_ * .034) + .0008), (lx + a * .055, ly + b_ * .034, bod(ly + b_ * .034) + .003), .005, dk, 10) for a in (-1, 1) for b_ in (-1, 1)]
    for i in range(4): a, e = lerp(zb + .04, lz - .012, i / 4), lerp(zb + .04, lz - .012, (i + 1) / 4); N.zyl((lx, ly, a - .01), (lx, ly, e), .0052 - .0009 * i, al, 12); N.zyl((lx, ly, e - .006), (lx, ly, e), .0062 - .0009 * i, dk, 12)
    N.zug([(lx + .006 * math.cos(u * 40), ly + .006 * math.sin(u * 40), lerp(zb + .05, lz - .02, u)) for u in np.linspace(0, 1, 90)], .0009, dk, 4); XL = Matrix.Translation(LAMPE) @ g_.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); N.X = Matrix.Translation(LAMPE); N.box((.074, .005, .005), (0, 0, -.006), al, .001); N.X = XL
    for x in (-.0185, .0185):
        for y in (-.0125, .0125): N.box((.034, .022, .010), (x, y, .006), dk, .002); N.box((.029, .0175, .0012), (x, y, .0004), flut, .0004); [N.box((.030, .0008, .004), (x, y - .008 + j * .004, .0125), dk) for j in range(5)]
    N.X = Matrix(); la = m.an(N.fertig()); la.visible_shadow = False
    kopf = Vector(LAMPE) + g_.normalized() * .004; sp = m.lampe(kopf, ZIEL, .006, 118., '#f2f6ff', art='SPOT', kegel=49., weich=.16); laenge = g_.length * 1.02; ke = m.an(strahl(m, PRE + 'kegel', laenge, .018, laenge * math.tan(math.radians(23.5)), '#dfe9ff', .80, 1.5, .75, .60, staub=.30)); zielen(ke, kopf, g_)
    HO += [(tuple(kopf + Vector((0, -.006, 0))), (.86, .92, 1.), .105, 1.5)]
    # ---- Absperrband ----
    PF = [(-.455, .300, .150), (-.385, .580, .132), (-.150, .722, .146), (.120, .732, .144), (.378, .610, .138), (.460, .300, .150)]; stoff = M(PRE + 'pfosten', '#b3121c', .45); wm = M(PRE + 'pfostenweiss', '#d9d9d4', .45); gu = M(PRE + 'gummi', '#0d0e0f', .85); N = Netz(PRE + 'pfosten')
    for x, y, h in PF:
        z = bod(y); N.dreh([(.0175, .0005), (.0175, .004), (.0145, .007), (.0050, .008), (.0045, .012)], (x, y, z), gu, 20)
        for i in range(6): N.zyl((x, y, z + .008 + (h - .008) * i / 6), (x, y, z + .008 + (h - .008) * (i + 1) / 6), .0030, wm if i % 2 else stoff, 12)
        N.dreh([(.0036, 0), (.0042, .002), (.0036, .005), (0, .006)], (x, y, z + h), dk, 12)
    m.an(N.fertig())
    def bandmat(nt, b):
        q = xyz_(nt, nt.nodes.new('ShaderNodeTexCoord').outputs['UV']); k = re_(nt, 'FRACT', re_(nt, 'ADD', re_(nt, 'MULTIPLY', q[0], 1 / .034), re_(nt, 'MULTIPLY', q[1], .33))); f = re_(nt, 'MULTIPLY', _bereich(nt, k, .0, .025), _bereich(nt, k, .5, .475)); nt.links.new(_misch(nt, f, '#e2e2de', '#c40f1a'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Transmission Weight'].default_value = 0.
    bm = G_(PRE + 'absperrband', bandmat); V, V1, V2, FB, UV = [], [], [], [], []; hb = .0125
    for j, (p, q) in enumerate(zip(PF[:-1], PF[1:])):
        a = np.array((p[0], p[1], bod(p[1]) + p[2] - .013)); e = np.array((q[0], q[1], bod(q[1]) + q[2] - .013)); l = np.linalg.norm(e - a); nn = 34; d = (e - a) / l; quer = np.cross(d, (0, 0, 1)); quer /= np.linalg.norm(quer); b0 = len(V)
        for i in range(nn + 1):
            u = i / nn; k = math.sin(math.pi * u); mi = a + (e - a) * u - np.array((0, 0, .022 * l / .28)) * k ** 1.0 * (4 * u * (1 - u)) ** .3 - quer * .0034; tw = .55 * math.sin(u * 5.1 + j * 2.) * k; up = np.array((0, 0, 1.)) * math.cos(tw) + quer * math.sin(tw)
            for s_, r_ in ((-.5, 0), (.5, 1)):
                P_ = mi + up * hb * s_; w = u * l / .085 * TAU + j * 1.7 + r_ * .5; V.append(P_); V1.append(P_ + (quer * .0050 + np.array((0, 0, .0018))) * k * math.sin(w)); V2.append(P_ + (quer * .0050 + np.array((0, 0, .0018))) * k * math.cos(w)); UV.append((u * l + j * .31, r_))
        FB += [(b0 + 2 * i, b0 + 2 * i + 2, b0 + 2 * i + 3, b0 + 2 * i + 1) for i in range(nn)]
    me = bpy.data.meshes.new(PRE + 'band'); me.from_pydata([tuple(v) for v in V], [], FB); me.materials.append(bm); me.polygons.foreach_set('use_smooth', [True] * len(FB)); uv = me.uv_layers.new(name='UVMap'); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); uv.data.foreach_set('uv', np.array(UV, np.float32)[vi].ravel()); me.update(); bo = m.an(link(bpy.data.objects.new(PRE + 'band', me))); bo.shape_key_add(name='Basis'); BK = []
    for n_, W_ in (('a', V1), ('b', V2)): k = bo.shape_key_add(name=n_); k.slider_min = -1.5; k.slider_max = 1.5; k.data.foreach_set('co', np.array(W_, np.float32).ravel()); k.value = 0.; m.vals.append((k, 'value')); BK.append(k)
    # ---- Blaue Rollbahnfeuer ----
    blau = leu(m, 'rollfeuer', '#2348ff', 22.); so = M(PRE + 'feuersockel', '#23262a', .5, metal=.5); N = Netz(PRE + 'rollfeuer')
    FE = [(-.455, .115), (-.448, .200), (-.440, .430), (-.432, .640), (-.425, .800), (-.418, .900), (.455, .125), (.460, .400), (.462, .640), (.462, .770), (.460, .880), (.452, .980), (-.27, .880), (-.02, .900), (.05, .925)]
    for x, y in FE: g = lerp(1., .50, y); z = bod(y); N.dreh([(.0095 * g, .0004), (.0095 * g, .003 * g), (.0050 * g, .0045 * g), (.0050 * g, .012 * g)], (x, y, z), so, 16); N.dreh([(.0046 * g, .012 * g), (.0052 * g, .016 * g), (.0040 * g, .0215 * g), (0, .0235 * g)], (x, y, z), blau, 16); HO.append(((x, y - .006, z + .017 * g), (.10, .20, 1.), .036 * g, 1.3))
    m.an(N.fertig()); hoefe(m, PRE + 'hof', HO, 1., True); hr = hoefe(m, PRE + 'hofrot', [(prot, (1., .13, .08), .026, 1.4)], 1.)
    # ---- Blaulicht ----
    PB = [XW @ Vector((s_ * .475, -.52, 2.63)) for s_ in (-1, 1)]; hbl = [hoefe(m, PRE + f'hofblau{i}', [(tuple(p + Vector((0, -.022, 0))), (.10, .30, 1.), .085, 1.6)], 1., True) for i, p in enumerate(PB)]; pm = (PB[0] + PB[1]) / 2 + Vector((0, 0, .012)); dreh = m.lampe(pm, pm + Vector((0, -1, -.1)), .008, 46., '#1d55ff', art='SPOT', kegel=95., weich=1.); dreh.visible_glossy = False; dreh.rotation_mode = 'XYZ'; m.mov.append(dreh)
    PS = [XW @ Vector((s_ * .655, -2.95, .865)) for s_ in (-1, 1)]; hoefe(m, PRE + 'hofschein', [(tuple(p + Vector((0, -.008, 0))), (.85, .92, 1.), .050, 1.1) for p in PS], 1., True); pv = (PS[0] + PS[1]) / 2; fx = (XW.to_3x3() @ Vector((0, -1, -.16))).normalized(); m.lampe(pv + fx * .012, pv + fx, .012, 5., '#e6eeff', art='SPOT', kegel=75., weich=.8).visible_glossy = False
    # ---- Licht ----
    m.lampe((.34, .06, .74), (.0, .47, .13), .22, 4.2, '#a9c0e4')                                     # weiches kühles Licht von vorn oben
    m.lampe((.10, .70, 1.02), (.0, 1.04, .26), .20, 9.0, '#ffdcae', .5); m.lampe((-.06, 1.08, .74), (-.10, .72, .20), .16, 3.2, '#ffc27a')                             # Vorfeldmasten außerhalb des Bilds: Flugzeug und Halle
    # ---- Regen: wenige feine Striche, die nur im Lichtkegel aufleuchten ----
    ax_, co_ = g_.normalized(), math.tan(math.radians(24.))
    def regen(nt):
        N_, L_ = nt.nodes, nt.links; ob_ = _map(nt, (1, 1, 1)); d = N_.new('ShaderNodeVectorMath'); d.operation = 'SUBTRACT'; L_.new(ob_, d.inputs[0]); d.inputs[1].default_value = tuple(kopf); a = N_.new('ShaderNodeVectorMath'); a.operation = 'DOT_PRODUCT'; L_.new(d.outputs[0], a.inputs[0]); a.inputs[1].default_value = tuple(ax_); l = N_.new('ShaderNodeVectorMath'); l.operation = 'LENGTH'; L_.new(d.outputs[0], l.inputs[0]); w = a.outputs['Value']; ll = l.outputs['Value']; quer_ = re_(nt, 'SQRT', re_(nt, 'MAXIMUM', re_(nt, 'SUBTRACT', re_(nt, 'MULTIPLY', ll, ll), re_(nt, 'MULTIPLY', w, w)), 0.)); im = _bereich(nt, re_(nt, 'DIVIDE', quer_, re_(nt, 'MAXIMUM', w, .01)), co_, co_ * .75)
        k = re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY_ADD', im, .97, .03), _bereich(nt, w, .9, .1, .45, 1.6)); q = xyz_(nt, N_.new('ShaderNodeTexCoord').outputs['UV']); f = re_(nt, 'ADD', re_(nt, 'MULTIPLY', q[1], 4.6), 0.); f.node.name = 'fall'; f = re_(nt, 'FRACT', f); k = re_(nt, 'MULTIPLY', k, re_(nt, 'MULTIPLY', _bereich(nt, f, .0, .02), _bereich(nt, f, .17, .03))); return kombi(nt, re_(nt, 'MULTIPLY', k, .80), re_(nt, 'MULTIPLY', k, .88), k)
    rm = additiv(m, PRE + 'regen', regen, .85); fall = next(n for n in rm.node_tree.nodes if n.name == 'fall').inputs[1]; m.vals.append((fall, 'default_value')); RS = Feld(PRE + 'regen')
    for i in range(210): x, y = rk.uniform(-.36, .30), rk.uniform(.26, .80); z0, z1 = bod(y) + .001, .80; b_ = .00042; o_ = rk.uniform(0, 1); RS.quads([[(x - b_, y, z0), (x + b_, y, z0), (x + b_ + .030, y, z1), (x - b_ + .030, y, z1)]], rm, (1, 1, 1), [[(0, z0 + o_), (1, z0 + o_), (1, z1 + o_), (0, z1 + o_)]])
    m.an(still(link(bpy.data.objects.new(PRE + 'regen', RS.netz()))))
    def bewegung(t):
        fall.default_value = t * 6.1
        ph = t * TAU / 1.9; dreh.rotation_euler = (-(math.pi / 2 - .13), 0, ph)
        for i in range(2): k = (.5 + .5 * math.cos(ph - .5 + i * 1.0)) ** 3; m.glut_setzen(bl[i], 2.5 + 26. * k); m.glut_setzen(hbl[i].data.materials[0], .15 + 1.0 * k)
        BK[0].value = .75 * math.sin(t * 2.6) + .25 * math.sin(t * 1.1); BK[1].value = .75 * math.cos(t * 2.6) + .25 * math.cos(t * 1.7 + 1.)
        radar.rotation_euler = (0, 0, -t * TAU / 4.2); wl.default_value = t * .55; ring[0].default_value = t * .85; ring[1].default_value = t * .67 + .4; ziehen.default_value = (t * .010, 0, t * .004); r = .35 + .65 * (.5 + .5 * math.sin(t * TAU / 2.6)) ** 2; m.glut_setzen(rot, 14. * r); m.glut_setzen(hr.data.materials[0], r)
        r = ss(0, 1, .5 + .9 * math.sin(t * TAU / 1.7)); m.glut_setzen(warn, 1.5 + 26. * r); m.glut_setzen(hw.data.materials[0], .05 + .95 * r)
        st1(.5 + .5 * math.sin(t * .55)); st2(.5 + .5 * math.sin(t * .43 + 2.1))
    m.bewegung = bewegung; bewegung(0.); f_ = lambda t: 6 * math.tanh(t / 6)
    m.kam['nah'] = lambda t: ((.026 - .008 * f_(t), -.775 + .020 * f_(t), .708 - .004 * f_(t)), (.004, .60, .218), 43.5); m.kam['innen'] = lambda t: ((0, -.05, .60), (0, .62, .30), 43.5); m.kam['detail'] = lambda t: ((-.05, .02, .34), (.0, .46, .13), 43.5); return m
