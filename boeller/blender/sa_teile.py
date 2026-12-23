"""Grenzstraße bei Nacht: links Niederlande (Backstein, große Fenster), rechts Deutschland (Putz, Rollläden). x = 0 ist die Grenze, die Kamera schaut nach +Y."""
from g_teile import *
from g_teile import _map, _rau, _bump, _mal, _misch, _z, _bereich, _tex
from sylib import *
FB, KB, HF = 3.60, .15, 6.30       # halbe Fahrbahn, Bordstein, Hausflucht (|x|)
rng = np.random.default_rng

def nass_mat():
    """nasser Asphalt: dunkler Grund, darüber ein Wasserfilm; in den Senken fast glatt, sonst fein rau (lange, weiche Spiegelstreifen)"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _rau(nt, o, 58, 3, .38, .66); pf = _rau(nt, _map(nt, (.42, .16, 1)), 1.0, 4, .42, .66); g = _rau(nt, o, .5, 4, .3, .7)
        c = _misch(nt, k, '#0b0c0e', '#1b1c1f'); L.new(_mal(nt, c, _bereich(nt, g, 0, 1, .8, 1.15)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; b.inputs['Specular IOR Level'].default_value = .35
        b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat IOR'].default_value = 1.6; L.new(_bereich(nt, pf, 0, 1, .17, .035), b.inputs['Coat Roughness'])
        h = nt.nodes.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; L.new(k, h.inputs[0]); L.new(_bereich(nt, pf, 0, 1, 1, .0), h.inputs[1]); L.new(_bump(nt, k, .5, .008), b.inputs['Normal']); w = _rau(nt, _map(nt, (1, .35, 1)), 2.2, 3, .2, .8); L.new(_bump(nt, w, .055, .05, _bump(nt, h.outputs[0], .10, .004)), b.inputs['Coat Normal'])
    return G_('nassasphalt', f)
def ziegelwand_mat(name, c1, c2, fuge='#8d867c'):
    """Backstein im Läuferverband aus der eingebauten Ziegeltextur, in Wandkoordinaten (Weltmaß)"""
    def f(nt, b):
        L = nt.links; N = nt.nodes; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); L.new(tc.outputs['Object'], mp.inputs[0]); q = N.new('ShaderNodeTexBrick'); q.offset = .5; q.inputs['Scale'].default_value = 1.; q.inputs['Brick Width'].default_value = .22; q.inputs['Row Height'].default_value = .0667; q.inputs['Mortar Size'].default_value = .0065; q.inputs['Mortar Smooth'].default_value = .25; q.inputs['Bias'].default_value = -.1
        q.inputs['Color1'].default_value = srgb(c1); q.inputs['Color2'].default_value = srgb(c2); q.inputs['Mortar'].default_value = srgb(fuge); L.new(mp.outputs[0], q.inputs['Vector']); L.new(_mal(nt, q.outputs['Color'], _rau(nt, _map(nt, (1, 1, 1)), 1.3, 4, .3, .7, .78, 1.12)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82
        iv = N.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.; L.new(q.outputs['Fac'], iv.inputs[1]); L.new(_bump(nt, iv.outputs[0], .6, .010), b.inputs['Normal'])
    return G_(name, f)
def wand(b, B, H, OF, m, d=.24):
    """Wand von x = −B/2 … B/2 mit Öffnungen (x0, x1, z0, z1); Öffnungen dürfen übereinander liegen, solange sie dieselben x-Grenzen haben"""
    sp = {}
    for a, c, z0, z1 in OF: sp.setdefault((a, c), []).append((z0, z1))
    x = -B / 2
    for (a, c), L in sorted(sp.items()):
        b.box((a - x, d, H), ((a + x) / 2, d / 2, H / 2), m); z = 0
        for z0, z1 in sorted(L):
            if z0 - z > .001: b.box((c - a, d, z0 - z), ((a + c) / 2, d / 2, (z0 + z) / 2), m)
            z = z1
        b.box((c - a, d, H - z), ((a + c) / 2, d / 2, (H + z) / 2), m); x = c
    b.box((B / 2 - x, d, H), ((B / 2 + x) / 2, d / 2, H / 2), m)
def rahmen(b, a, c, z0, z1, m, teile=(), quer=(), q=.075, y=.10):
    for x_ in (a + q / 2, c - q / 2): b.box((q, .08, z1 - z0), (x_, y, (z0 + z1) / 2), m, .008)
    for z_ in (z0 + q / 2, z1 - q / 2): b.box((c - a, .08, q), ((a + c) / 2, y, z_), m, .008)
    for x_ in teile: b.box((q * .9, .07, z1 - z0), (x_, y, (z0 + z1) / 2), m, .008)
    for z_ in quer: b.box((c - a, .07, q * .8), ((a + c) / 2, y, z_), m, .008)
def dach(b, B, HE, T_, W, m, mr, ue=.30):
    """Satteldach, First längs der Straße; W = Neigung in Grad"""
    t = math.tan(math.radians(W)); c_, s_ = math.cos(math.radians(W)), math.sin(math.radians(W)); L_ = (T_ / 2 + ue) / c_
    for q, y0 in ((1, -ue), (-1, T_ + ue)):
        X0 = b.X; b.X = Matrix.Translation((0, y0, HE - ue * t)) @ Matrix.Rotation(q * math.radians(W), 4, 'X'); b.box((B + .02, L_, .11), (0, q * L_ / 2, .055), m); b.X = X0
    b.box((B + .02, .26, .13), (0, T_ / 2, HE + T_ / 2 * t + .10), m, .04); b.zyl((-B / 2, -ue - .03, HE - ue * t + .02), (B / 2, -ue - .03, HE - ue * t + .02), .075, mr, 12); return HE + T_ / 2 * t
def giebel(b, B, HE, T_, W, m):
    t = math.tan(math.radians(W))
    for q in (-1, 1): b.prisma([(0, 0), (T_, 0), (T_, HE), (T_ / 2, HE + T_ / 2 * t), (0, HE)], q * (B / 2 - .02) - .02, q * (B / 2 - .02) + .02, m, 'x')
def scheiben(OF, hell, seed=1, y=.13):
    """Fensterflächen: hell = Liste, ob das Zimmer erleuchtet ist"""
    fe = uvmat('fenster_warm', 'fenster_c', .10, .10, 1.25); fe.cycles.emission_sampling = 'NONE'; dk = matt_glas(M('fensterdunkel', '#0b1019', .06, coat=.4)); O = []
    for (a, c, z0, z1), h in zip(OF, hell):
        P = [(a, y, z0), (c, y, z0), (c, y, z1), (a, y, z1)]
        if h: u0 = .06 + .1 * ((seed * 7 + int(a * 10)) % 5) / 5; O.append(uvflaeche('scheibe', P, fe, ((u0, .03), (u0 + .62, .03), (u0 + .62, .97), (u0, .97))))
        else: O.append(uvflaeche('scheibe', P, dk))
    return O
def zusammen(name, o, O):
    """Fensterflächen in das Hausnetz übernehmen, damit Kopien nur ein Objekt sind"""
    for q in O: q.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(active_object=o, selected_editable_objects=[o] + O, object=o, selected_objects=[o] + O): bpy.ops.object.join()
    o.name = name; me = o.data; bpy.data.objects.remove(o); return me

def haus_nl(seed=1, stein=('#6d3a2b', '#83493a'), tuer='#1d3a36', hell=(1, 0, 1), B=5.4):
    HE, T_, W = 5.70, 8.4, 44; b = Bau(f'nl{seed}'); wa = ziegelwand_mat(f'ziegel{seed}', *stein); w = M('nl_weiss', '#e4e2da', .35, coat=.3); st = M('nl_stein', '#a7a49a', .75); dz = M('nl_dach', '#3a2a26', .7, bump=.5, bscale=14); zk = M('rinne', '#d5d2ca', .4)
    F0, F1, F2, TU = (-2.25, .35, .75, 2.60), (-2.10, -.60, 3.65, 5.15), (.60, 2.10, 3.65, 5.15), (1.05, 2.05, .12, 2.62)
    # Spalten müssen gleiche Grenzen haben: Erdgeschoss und Obergeschoss getrennt bauen
    wand(b, B, 3.05, [F0, TU], wa); X0 = b.X; b.X = Matrix.Translation((0, 0, 3.05)); wand(b, B, HE - 3.05, [(a, c, z0 - 3.05, z1 - 3.05) for a, c, z0, z1 in (F1, F2)], wa); b.X = X0
    b.box((B, .30, .16), (0, .12, 3.05), st, .01); b.box((B, .28, .34), (0, .13, .17), M('nl_sockel', '#35363a', .7), .01)
    for a, c, z0, z1 in (F0, F1, F2): b.box((c - a + .18, .34, .07), ((a + c) / 2, .06, z0 - .035), st, .012); b.box((c - a + .16, .05, .22), ((a + c) / 2, -.012, z1 + .11), M('nl_sturz', '#8a5140', .8), .006)
    rahmen(b, *F0, w, (-1.52, -.38), (2.12,), .085); rahmen(b, *F1, w, (-1.35,), (4.72,)); rahmen(b, *F2, w, (1.35,), (4.72,)); rahmen(b, *TU, w, (), (2.16,), .08)
    tm = M(f'nl_tuer{seed}', tuer, .25, coat=.6); b.box((.84, .05, 1.98), (1.55, .13, 1.12), tm, .01); [b.box((.62, .02, .78), (1.55, .10, z_), tm, .012) for z_ in (.62, 1.55)]; b.box((.03, .05, .16), (1.24, .08, 1.12), M('messing', '#b08a45', .3, metal=1.), .008); b.box((1.3, .42, .14), (1.55, -.16, .07), st, .015)
    zf = dach(b, B, HE, T_, W, dz, zk); giebel(b, B, HE, T_, W, wa); b.box((.62, .62, 1.7), (B / 2 - .5, T_ / 2 + .3, zf + .35), wa, .01); b.box((.74, .74, .10), (B / 2 - .5, T_ / 2 + .3, zf + 1.22), st, .012); b.box((B, .04, HE), (0, T_ - .02, HE / 2), wa)
    b.zyl((-B / 2 + .10, -.07, .1), (-B / 2 + .10, -.07, HE - .1), .045, zk, 10)
    if seed % 2:          # Dachgaube
        b.box((1.7, 1.6, 1.25), (0, 1.25, HE + 1.15), w, .02); b.box((1.95, 1.85, .10), (0, 1.15, HE + 1.83), M('gaubendach', '#2c2e33', .6), .02); GF = (-.62, .62, HE + .72, HE + 1.58)
    else: GF = None
    # Hecke und Fahrradständer wären zu dicht am Gehweg: nur ein Blumenkübel
    b.dreh([(0, 0), (.20, 0), (.26, .42), (.22, .42), (0, .36)], (2.42, -.34, 0), M('kuebel', '#33363c', .5), 20)
    o = b.fertig(); O = scheiben([F0, F1, F2, (1.13, 1.97, 2.20, 2.54)], (hell[0], hell[1], hell[2], hell[0]), seed)
    if GF: O += scheiben([GF], [hell[1]], seed + 3, .42)
    return zusammen(f'haus_nl{seed}', o, O)
def haus_de(seed=1, putz=('#d9cfb8', '#c9bca2'), tuer='#5a3a24', hell=(0, 1, 1, 0), B=6.2):
    HE, T_, W = 5.90, 8.8, 40; b = Bau(f'de{seed}'); wa = putz_mat(f'putz{seed}', *putz); w = M('de_weiss', '#e9e8e4', .35, coat=.3); st = M('de_stein', '#8c8a84', .8); dz = M('de_dach', '#26282d', .55, bump=.5, bscale=14); zk = M('de_zink', '#8d959b', .4, metal=1.)
    F0, F1, TU = (-2.55, -1.25, .95, 2.35), (-.75, .55, .95, 2.35), (1.25, 2.30, .16, 2.36); G0, G1, G2 = (-2.55, -1.25, 3.70, 5.10), (-.75, .55, 3.70, 5.10), (1.10, 2.40, 3.70, 5.10)
    wand(b, B, 3.0, [F0, F1, TU], wa); X0 = b.X; b.X = Matrix.Translation((0, 0, 3.0)); wand(b, B, HE - 3.0, [(a, c, z0 - 3., z1 - 3.) for a, c, z0, z1 in (G0, G1, G2)], wa); b.X = X0
    b.box((B, .27, .55), (0, .125, .275), M('de_sockel', '#5b5d61', .85, bump=.4, bscale=30), .01)
    for a, c, z0, z1 in (F0, F1, G0, G1, G2): b.box((c - a + .14, .32, .05), ((a + c) / 2, .06, z0 - .025), st, .01); b.box((c - a, .10, .20), ((a + c) / 2, .09, z1 - .10), w, .01); rahmen(b, a, c, z0, z1 - .18, w, ((a + c) / 2,))
    # halb geschlossene Rollläden
    ro = M('rollladen', '#c9c7c0', .55)
    for (a, c, z0, z1), k in ((G0, .45), (F1, .0), (G2, .75)):
        n = int(k * (z1 - z0 - .2) / .05); [b.box((c - a - .06, .018, .046), ((a + c) / 2, .055, z1 - .23 - i * .05), ro, .006) for i in range(n)]
    tm = M(f'de_tuer{seed}', tuer, .4, coat=.4); b.box((.93, .06, 2.06), (1.775, .12, 1.21), tm, .01); b.box((.20, .02, 1.3), (1.60, .085, 1.35), M('milchglas', '#c9b68a', .4, emit=.35), .006); b.box((.03, .06, .5), (2.10, .06, 1.2), M('edelstahl', '#b9bec4', .25, metal=1.), .01); b.box((1.6, .95, .07), (1.775, -.36, 2.62), M('vordach', '#3a3d42', .4, metal=.6), .015); b.box((1.5, .70, .16), (1.775, -.30, .08), st, .015)
    zf = dach(b, B, HE, T_, W, dz, zk); giebel(b, B, HE, T_, W, wa); b.box((.7, .6, 1.5), (-B / 2 + 1.0, T_ / 2 + .4, zf + .3), M('de_kamin', '#7b4a3c', .8), .01); b.box((B, .04, HE), (0, T_ - .02, HE / 2), wa); b.zyl((B / 2 - .12, -.07, .1), (B / 2 - .12, -.07, HE - .1), .045, zk, 10)
    if seed % 2: b.dreh([(0, .0), (.16, .02), (.30, .07), (.38, .13)], (-B / 2 + .45, -.30, 4.6), M('schuessel', '#b7bbbf', .5), 24, (0, -.9, .45)); b.zyl((-B / 2 + .45, .0, 4.45), (-B / 2 + .45, -.25, 4.5), .02, zk, 8)
    else: b.box((1.0, .07, 1.0), (1.2, 1.35, HE + 1.35), w, .01, (math.radians(W), 0, 0)); b.box((.84, .03, .84), (1.2, 1.31, HE + 1.38), M('dachfenster', '#0b1019', .06), 0, (math.radians(W), 0, 0))
    o = b.fertig(); O = scheiben([(a, c, z0, z1 - .18) for a, c, z0, z1 in (F0, F1, G0, G1)] + [(G2[0], G2[1], G2[2], G2[3] - .18)], (hell[0], hell[1], hell[2], hell[3], hell[0]), seed); return zusammen(f'haus_de{seed}', o, O)

def lampenglas():
    m = nurkamera('lampenglas', '#ffe1b8', 16.)[0]; next(n for n in m.node_tree.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.name != 'staerke').inputs[1].default_value = 1.; return m
def laterne_netz(stil='nl'):
    b = Bau('laterne'); m = M('mast', '#3c4146', .42, metal=.7, noise=.1, nscale=6); b.dreh([(.10, 0), (.10, .5), (.062, .55), (.045, 5.2), (.045, 5.4)], (0, 0, 0), m, 20); b.zug([(0, 0, 5.3), (0, -.15, 5.62), (0, -.55, 5.80), (0, -1.05, 5.82)], .034, m, 12); b.box((.24, .62, .09), (0, -1.28, 5.80), m, .035); o = b.fertig(); return zusammen('laterne', o, [uvflaeche('lampenglas', [(-.10, -1.54, 5.752), (-.10, -1.02, 5.752), (.10, -1.02, 5.752), (.10, -1.54, 5.752)], lampenglas())])
class Flagge:
    """Fahne am Mast, weht nach +X; Streifen waagerecht"""
    def __init__(s, name, farben, fuss, H0=6.4, W=2.0, H=1.32, NX=40, NY=16):
        s.W, s.H, s.NX, s.NY = W, H, NX, NY; s.p = np.array(fuss, float) + (0.05, 0, H0 - .10); u, v = np.meshgrid(np.linspace(0, 1, NX + 1), np.linspace(0, 1, NY + 1)); s.u, s.v = u.ravel(), v.ravel(); F = [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)]
        A = np.zeros((90, 16, 3), np.float32)
        for i, c in enumerate(farben): A[round(i * 90 / len(farben)):round((i + 1) * 90 / len(farben))] = np.array(hexrgb(c)) / 255
        m = print_mat(name, A, .8, 0., .12, .0, 30); s.o = meshob(name, [(0, 0, 0)] * len(s.u), F, [[(s.u[k], 1 - s.v[k]) for k in f] for f in F], [0] * len(F), [m], True); b = Bau(name + '_mast'); w = M('fahnenmast', '#d9dade', .30, coat=.4); b.dreh([(.05, 0), (.045, 2.), (.028, H0), (.0, H0)], fuss, w, 18); b.dreh([(0, .06), (.045, .04), (.055, 0), (.04, -.04), (0, -.05)], np.array(fuss, float) + (0, 0, H0 + .04), M('messing', '#b08a45', .3, metal=1.), 16); b.dreh([(.16, 0), (.16, .05), (.06, .07)], fuss, M('granit', '#6d6f73', .55), 18); b.fertig(); s.setze(0)
    def setze(s, t):
        u, v = s.u, s.v; k = u ** .8; ph = u * 7.2 - t * 4.6; x = u * s.W * (.965 - .02 * np.sin(t * 1.3)); y = (np.sin(ph) * .17 + np.sin(ph * 1.9 + v * 2.2 + .6) * .055) * k; z = -v * s.H - .16 * u ** 1.6 * s.W * .5 + np.sin(ph * .8 + 1.1) * .045 * k - .05 * u * np.sin(v * 3.1)
        P = np.stack([s.p[0] + x, s.p[1] + y, s.p[2] + z], 1); s.o.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); s.o.data.update(); s.o.data.update_tag()
def sterne(n=520, seed=3, R=420., gr=1., s0=.16):
    r = rng(seed); az = r.uniform(-.62, .62, n); el = np.arcsin(r.uniform(s0, .97, n)); P = np.stack([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), np.sin(el)], 1) * R; g = r.pareto(2.2, n) * .12 + .14; g = np.clip(g, 0, 1.); V, F, UV, C = [], [], [], []
    for p, s_ in zip(P, g): d = p / np.linalg.norm(p); u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(u, d); q = .50 * gr * (.6 + s_); n0 = len(V); V += [tuple(p + q * (a * u + b * v)) for a, b in Q_]; F.append((n0, n0 + 1, n0 + 2, n0 + 3)); UV.append(Q_); c = np.array([.80, .88, 1.]) if s_ < .5 else np.array([1., .95, .86]); C += [tuple(c * s_ * 1.6) + (1,)] * 4
    from feuerwerk import punkt_mat
    o = meshob('sterne', V, F, UV, [0] * len(F), [punkt_mat()]); a = o.data.attributes.new('glut', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(C, np.float32).ravel()); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
Q_ = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
