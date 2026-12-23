"""Helfer für die Stationen Sehtafel, Grablichter und Wahlurne: Rechenknoten, Metalle in Metern, gerundete Rahmen und Platten, Lochblech."""
from st_basis import *
from g_teile import _map, _rau, _bump, _mal, _misch, _bereich

class K:
    """Rechenknoten in kurzer Form: k = K(nt); k.m('ADD', a, b) Zahl, k.v('SUBTRACT', a, b) Vektor, k.wert(name, x) Stellwert (Rückgabe: Ausgang)"""
    def __init__(s, nt): s.nt, s.N, s.L = nt, nt.nodes, nt.links
    def _ein(s, sock, x):
        if hasattr(x, 'is_output'): s.L.new(x, sock)
        else: sock.default_value = x
    def m(s, op, a, b=None, c=None, zu=False):
        n = s.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = zu; [s._ein(n.inputs[i], x) for i, x in enumerate((a, b, c)) if x is not None]; return n.outputs[0]
    def v(s, op, a, b=None, zahl=False):
        n = s.N.new('ShaderNodeVectorMath'); n.operation = op; s._ein(n.inputs[0], a)
        if b is not None: s._ein(n.inputs['Scale'] if op == 'SCALE' else n.inputs[1], b)
        return n.outputs['Value' if zahl else 'Vector']
    def wert(s, name, x=0.): n = s.N.new('ShaderNodeValue'); n.name = n.label = name; n.outputs[0].default_value = x; return n.outputs[0]
    def xyz(s, v): n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(v, n.inputs[0]); return n.outputs
    def vek(s, x=0., y=0., z=0.): n = s.N.new('ShaderNodeCombineXYZ'); [s._ein(n.inputs[i], q) for i, q in enumerate((x, y, z))]; return n.outputs[0]
    def glatt(s, x, a, b, v0=0., v1=1.):
        n = s.N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [s._ein(n.inputs[i], q) for i, q in enumerate((x, a, b, v0, v1))]; return n.outputs[0]
    def mix(s, f, a, b): return _misch(s.nt, f, a, b)
    def farbe(s, c): n = s.N.new('ShaderNodeRGB'); n.outputs[0].default_value = srgb(c); return n.outputs[0]
    def koord(s, art='Object'): return s.N.new('ShaderNodeTexCoord').outputs[art]
    def geo(s, was): return s.N.new('ShaderNodeNewGeometry').outputs[was]
    def bild(s, im, u, v, interp='Cubic', ext='EXTEND'):
        t = s.N.new('ShaderNodeTexImage'); t.image = im; t.interpolation = interp; t.extension = ext; s.L.new(s.vek(u, v), t.inputs[0]); return t.outputs[0]

def metall(name, farbe='#aeb3b8', rauh=.30, richtung='x', hub=.10, fein=260., bump=.10):
    """gebürstetes Metall in Metern; richtung = Strichrichtung"""
    def f(nt, b):
        L = nt.links; q = {'x': (4, fein, fein), 'y': (fein, 4, fein), 'z': (fein, fein, 4)}[richtung]; s_ = _rau(nt, _map(nt, q), 1.6, 6, .25, .75); g = _rau(nt, _map(nt, (1, 1, 1)), 5., 4, .3, .7)
        b.inputs['Metallic'].default_value = 1.; L.new(_mal(nt, _misch(nt, s_, farbe, farbe), _bereich(nt, g, 0, 1, .88, 1.06)), b.inputs['Base Color']); k = K(nt); L.new(k.m('ADD', k.glatt(s_, 0., 1., rauh - hub, rauh + hub), k.glatt(g, 0., 1., -.03, .05)), b.inputs['Roughness']); L.new(_bump(nt, s_, bump, .0003), b.inputs['Normal'])
    return G_(name, f)
def messing(name='messing_pol', farbe='#dcb062', rauh=.27):
    def f(nt, b):
        L = nt.links; k = K(nt); g = _rau(nt, _map(nt, (1, 1, 1)), 14., 5, .3, .7); h = _rau(nt, _map(nt, (1, 1, 1)), 140., 3, .3, .7); b.inputs['Metallic'].default_value = 1.; L.new(_misch(nt, g, farbe, '#c4964a'), b.inputs['Base Color']); L.new(k.m('ADD', k.glatt(g, 0., 1., rauh - .04, rauh + .10), k.glatt(h, 0., 1., 0., .05)), b.inputs['Roughness'])
    return G_(name, f)
def lack(name, farbe, rauh=.45, coat=.0, korn=.05):
    """Pulverlack: feines Korn, leichte Wolken in der Rauheit"""
    def f(nt, b):
        L = nt.links; k = K(nt); b.inputs['Base Color'].default_value = srgb(farbe); g = _rau(nt, _map(nt, (1, 1, 1)), 7., 4, .3, .7); L.new(k.glatt(g, 0., 1., rauh - .06, rauh + .08), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = coat; L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 900., 2, .3, .7), korn, .0004), b.inputs['Normal'])
    return G_(name, f)

def rr(w, h, r, n=8):
    """gerundetes Rechteck gegen den Uhrzeigersinn, Mitte 0"""
    r = max(min(r, w / 2 - 1e-5, h / 2 - 1e-5), 1e-5); P = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)): P += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return np.array(P)
def rundkoerper(b, W, H, R, prof, m, mitte=(0, 0, 0), ebene='xz', deckel=(False, False), n=8, glatt=True, m2=None):
    """Profil [(Einzug, Tiefe), …] um ein gerundetes Rechteck geführt. ebene 'xz': Tiefe = y (Vorderseite −Y), 'xy': Tiefe = z. deckel = Stirnflächen am Anfang und Ende schließen"""
    V = []; N_ = 4 * (n + 1)
    for e, d in prof:
        P = rr(W - 2 * e, H - 2 * e, R - e, n); V.append(np.stack([P[:, 0], np.full(N_, d), P[:, 1]], 1) if ebene == 'xz' else np.stack([P[:, 0], P[:, 1], np.full(N_, d)], 1))
    J = len(prof); V = np.concatenate(V) + np.array(mitte, float); F = [(j * N_ + i, j * N_ + (i + 1) % N_, (j + 1) * N_ + (i + 1) % N_, (j + 1) * N_ + i) for j in range(J - 1) for i in range(N_)]; seit = [(i % N_ + n / 2 + .5) // (n + 1) % 2 == 1 for j in range(J - 1) for i in range(N_)] if m2 else None
    if m2: b.add(V, [f for f, q in zip(F, seit) if not q], m, glatt); b.add(V, [f for f, q in zip(F, seit) if q], m2, glatt)
    else: b.add(V, F, m, glatt)
    if deckel[0]: b.add(V[:N_], [tuple(range(N_))], m)
    if deckel[1]: b.add(V[-N_:], [tuple(range(N_))], m)
    return b
def platte(b, W, D_, H, R, m, mitte=(0, 0, 0), f=.003, n=8, k=3):
    """liegende gerundete Platte, Unterkante bei mitte.z, Kanten mit Radius f"""
    a = [(f * (1 - math.sin(q)), f * (1 - math.cos(q))) for q in np.linspace(0, math.pi / 2, k + 1)]; return rundkoerper(b, W, D_, R, a + [(e, H - z) for e, z in a[::-1]], m, mitte, 'xy', (True, True), n)
def glaetten(o, grad=35.):
    """weiche Flächen mit scharfen Kanten"""
    me = o.data; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(grad)); return o
def schraube(b, p, r, m, md, achse=(0, -1, 0), w=.6):
    """Linsenkopfschraube mit Schlitz; p = Punkt auf der Fläche"""
    b.dreh([(r, 0), (r, r * .28), (r * .86, r * .48), (r * .5, r * .60), (0, r * .64)], p, m, 24, achse); q = Vector(achse).to_track_quat('Z', 'Y').to_matrix().to_4x4(); X0 = b.X; b.X = X0 @ Matrix.Translation(p) @ q @ Matrix.Rotation(w, 4, 'Z'); b.box((r * 1.5, r * .22, r * .20), (0, 0, r * .60), md); b.X = X0
def nachfedern(t, t1, hub=.012, w=17., d=6.5):
    """kleines Nachschwingen ab t1 (0 davor, Anstieg weich)"""
    x = max(0., t - t1); return hub * math.sin(w * x) * math.exp(-d * x) * min(1., x / .04)
def pil_font(name, px): return ImageFont.truetype(f'{D}/{name}', round(px))
