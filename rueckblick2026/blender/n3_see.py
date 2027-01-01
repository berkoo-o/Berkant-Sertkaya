# Stil 3 „Der Spiegelsee“: spiegelglatter flacher See bei Sonnenaufgang, 2026 als Bauwerk im Wasser, die Bilder des Jahres steigen als riesige, dünne Tafeln heraus.
# 1 Einheit = 1 m. Himmelsrichtungen als Azimut in Grad: 0 = +Y (Flug durch die Null), positiv = rechts. Zeitplan: neu.py (A = Einstieg, B = Monatswechsel).
from neu import *
from netzbau import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import map_coordinates
import figuren as fg
SONNE = (-100., 5.2)                                                   # Azimut, Höhe
def ri(az, el=0.): a, e = math.radians(az), math.radians(el); return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))

# ---------- Himmel ----------
def rausch(n, beta, seed, dehn=(1., 1.), kmin=1.):
    """nahtlos kachelbares Rauschen (Spektrum k^-beta), Mittel 0, Streuung 1; dehn > 1 streckt die Formen in dieser Richtung"""
    g = np.random.default_rng(seed); f = np.fft.fft2(g.standard_normal((n, n))); k = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(k * dehn[0], k * dehn[1]); K = np.hypot(X, Y); K[0, 0] = 1; a = np.where(K < kmin, 0, K ** -beta); a[0, 0] = 0
    r = np.real(np.fft.ifft2(f * a)); return ((r - r.mean()) / r.std()).astype(np.float32)
def hol(im, u, v): n = im.shape[0]; return map_coordinates(im, [(v % 1) * n, (u % 1) * n], order=1, mode='grid-wrap')
def weich(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def himmelsbild(W=8192, H=1280):
    """Himmel als Streifen: u = Azimut (−180 … 180 Grad), v = Wurzel(Höhe / 90 Grad), Zeile 0 = Horizont; Werte szenenlinear"""
    az = (np.arange(W) + .5) / W * 2 * np.pi - np.pi; v = (np.arange(H) + .5) / H; el = v * v * np.pi / 2; A, E = np.meshgrid(az.astype(np.float32), el.astype(np.float32)); g = np.degrees(E); sa, se = map(math.radians, SONNE)
    c = np.sin(E) * math.sin(se) + np.cos(E) * math.cos(se) * np.cos(A - sa); w = np.degrees(np.arccos(np.clip(c, -1, 1))); da = np.degrees(np.abs((A - sa + np.pi) % (2 * np.pi) - np.pi)); nah = np.exp(-(da / 62.) ** 2)[..., None]; fern = weich(95, 170, da)[..., None]
    def zug(st):
        h = [s[0] for s in st]; return np.stack([PchipInterpolator(h, [s[1][k] for s in st])(g) for k in range(3)], -1).astype(np.float32)
    # Verlauf zur Sonne hin (Gold), seitlich (Rosé) und gegenüber (Rosé über blaugrauem Erdschatten); oben überall klares Blau
    gold = zug([(0, (2.30, 1.38, .72)), (3, (2.15, 1.34, .76)), (9, (1.55, 1.06, .74)), (18, (.92, .80, .74)), (32, (.42, .56, .76)), (55, (.19, .36, .64)), (90, (.12, .26, .52))])
    seit = zug([(0, (1.55, 1.02, .74)), (3, (1.48, .92, .74)), (8, (1.16, .74, .74)), (15, (.76, .63, .76)), (27, (.40, .52, .78)), (48, (.19, .36, .66)), (90, (.11, .25, .52))])
    geg = zug([(0, (.92, .78, .80)), (3, (1.02, .74, .78)), (8, (1.06, .68, .74)), (15, (.74, .60, .76)), (27, (.38, .50, .77)), (48, (.19, .36, .66)), (90, (.11, .25, .52))])
    C = seit * (1 - fern) + geg * fern; C = C * (1 - nah) + gold * nah
    # Wolken: zwei Schichten auf ebenen Flächen, mit dem Blick zum Horizont hin gestaucht
    r = 1 / (np.sin(E) + .045); X, Y = np.sin(A) * r, np.cos(A) * r; q1, q2 = rausch(1024, 1.7, 5), rausch(1024, 1.7, 6)
    ci = rausch(2048, 1.55, 11, (1., 3.6)); al = rausch(2048, 1.35, 12, (1., 1.7), 2.); gr = rausch(1024, 2.1, 13, kmin=1.); sdx, sdy = math.sin(sa), math.cos(sa)
    def wolke(im, m, dreh, verz, a, b, ver=0.):
        cs, sn = math.cos(dreh), math.sin(dreh); x, y = (X * cs + Y * sn) * m + ver, (-X * sn + Y * cs) * m; dx, dy = hol(q1, x * .7, y * .7) * verz, hol(q2, x * .7, y * .7) * verz
        d = hol(im, x + dx, y + dy); e = .010; sx, sy = (sdx * cs + sdy * sn) * e, (-sdx * sn + sdy * cs) * e; l = d - hol(im, x + dx + sx, y + dy + sy); return weich(a, b, d), l
    m1, l1 = wolke(ci, .052, .55, .018, -.35, 2.3, .31); m2, l2 = wolke(al, .085, .15, .012, .15, 1.9, .12); G = weich(-.7, 1.1, hol(gr, X * .035 + .2, Y * .035 + .55)); G2 = weich(-.2, 1.2, hol(gr, X * .030 + .7, Y * .030 + .1))
    dunst = np.exp(-g / 2.6); zu = (.35 + .65 * np.exp(-(w / 55) ** 2))[..., None]
    licht = np.array([2.5, 1.55, 1.02], np.float32) * zu + np.array([1.05, .82, .86], np.float32) * (1 - zu); schatt = np.array([.62, .50, .62], np.float32)
    for m, l, d, k in ((m1, l1, G, .62), (m2, l2, G2, .85)):
        a = (m * d * k * (1 - .75 * dunst))[..., None]; s = np.clip(.62 + l * 1.5, 0, 1)[..., None]; far = schatt * (1 - s) + licht * s; C = C * (1 - a) + far * a
    # Sonnenschein: breiter Hof (die Scheibe selbst sitzt im Knotenbaum)
    C += np.exp(-w / 2.0)[..., None] * np.array([9., 5.8, 2.7], np.float32) + np.exp(-w / 7.5)[..., None] * np.array([1.9, 1.15, .52], np.float32) + np.exp(-w / 24)[..., None] * np.array([.32, .18, .07], np.float32)
    return C
def bergbild(W=8192, H=256, hoch=4.):
    """zarte Bergketten am Horizont als Streifen mit Deckkraft: v = Höhe / hoch Grad"""
    az = np.arange(W) / W; el = (np.arange(H) + .5) / H * hoch; E = el[:, None]; A = az[None] * 360 - 180; da = np.abs((A - SONNE[0] + 180) % 360 - 180); nah = np.exp(-(da / 45.) ** 2)[..., None]; C = np.zeros((H, W, 4), np.float32)
    def kamm(seed, grob, h0, h1):
        g = np.random.default_rng(seed); k = np.fft.rfftfreq(W) * W; a = np.where(k < 1, 0, 1 / np.maximum(k, grob) ** 1.28); r = np.fft.irfft(a * np.exp(2j * np.pi * g.random(len(k))), W); r = (r - r.min()) / np.ptp(r); return h0 + h1 * r ** 1.35
    for seed, grob, h0, h1, c0, c1, al in ((3, 5, .25, 2.5, (.86, .62, .70), (1.75, 1.05, .62), .50), (8, 8, .05, 1.55, (.62, .50, .64), (1.35, .78, .50), .62)):
        h = kamm(seed, grob, h0, h1)[None]; d = 1 - weich(-.012, .012, E - h); fuss = .45 + .55 * weich(0, 1.4, E / np.maximum(h, .2)); col = np.array(c0, np.float32) * (1 - nah) + np.array(c1, np.float32) * nah; a = (d * al * fuss)[..., None]
        C[..., :3] = C[..., :3] * (1 - a) + col * a; C[..., 3:] = C[..., 3:] * (1 - a) + a
    C[..., :3] /= np.maximum(C[..., 3:], 1e-4); return C
def textur(name, arr):
    """Feld H × B × 1…4 (Zeile 0 = unten) als Fließkomma-Bild ohne Farbumrechnung"""
    h, w = arr.shape[:2]; a = np.ones((h, w, 4), np.float32); a[..., :arr.shape[2]] = arr; im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(a.ravel()); im.update(); return im

def vorrat(name, f):
    """einmal gerechnete Felder im Zwischenspeicher (Schlüssel = Quelltext dieses Abschnitts), spart rund 12 s Aufbau"""
    import hashlib, tempfile
    q = open(__file__).read(); k = hashlib.md5((name + q[q.index('# ---------- Himmel'):q.index('# ---------- Knoten')]).encode()).hexdigest()[:10]; o = '/tmp/claude-0/s/292135342584/scratchpad/kal/e3'; o = o if os.path.isdir(o) else tempfile.gettempdir(); p = f'{o}/n3_{name}_{k}.npy'
    if os.path.exists(p): return np.load(p)
    a = f().astype(np.float16); np.save(p + f'.{os.getpid()}.npy', a); os.replace(p + f'.{os.getpid()}.npy', p); return a

# ---------- Knoten ----------
def _n(nt, typ, *ein, **eig):
    """Knoten anlegen: Eingänge der Reihe nach (Wert oder Ausgang), Eigenschaften als Schlüsselwörter; gibt den Knoten zurück"""
    n = nt.nodes.new('ShaderNode' + typ)
    for k, v in eig.items(): setattr(n, k, v)
    for i, v in enumerate(ein):
        if v is None: continue
        if hasattr(v, 'is_output'): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n
def _m(nt, op, a, b=None, c=None, zu=False): return _n(nt, 'Math', a, b, c, operation=op, use_clamp=zu).outputs[0]
def _v(nt, op, a, b=None, c=None): n = _n(nt, 'VectorMath', a, b, c, operation=op); return n.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']
def _skal(nt, a, k): n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; nt.links.new(a, n.inputs[0]); (nt.links.new(k, n.inputs['Scale']) if hasattr(k, 'is_output') else setattr(n.inputs['Scale'], 'default_value', k)); return n.outputs[0]
def _bild(nt, im, vek, ext='REPEAT', ip='Linear'): n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = ext; n.interpolation = ip; nt.links.new(vek, n.inputs[0]); return n
def _abb(nt, vek, loc=(0, 0, 0), sc=(1, 1, 1)): n = nt.nodes.new('ShaderNodeMapping'); nt.links.new(vek, n.inputs[0]); n.inputs['Location'].default_value = loc; n.inputs['Scale'].default_value = sc; return n
def _mix(nt, f, a, b, art='MIX'):
    n = _n(nt, 'Mix', data_type='RGBA', blend_type=art)
    for k, v in ((0, f), (6, a), (7, b)):
        if hasattr(v, 'is_output'): nt.links.new(v, n.inputs[k])
        else: n.inputs[k].default_value = v if not isinstance(v, (tuple, list)) or len(v) == 4 else (*v, 1)
    return n.outputs[2]
def stoff(name):
    """leeres Material: (Material, Knotenbaum, Ausgang)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')

# ---------- Licht im Jahreslauf ----------
# (Filmzeit, Farbfaktor Horizont, Farbfaktor Zenit, Sonne Stärke, Sonne Farbe): Januar Morgenrot … Sommer hell … Herbst golden … Dezember blaue Stunde; am Ende zurück zum Anfang
TAG = [(0., (1., 1., 1.), (1., 1., 1.), 1., (1., .66, .38)), (17., (1., 1., 1.), (1., 1., 1.), 1., (1., .66, .38)), (28., (.95, 1.08, 1.18), (1.05, 1.1, 1.1), 1.25, (1., .80, .58)), (42., (.95, 1.22, 1.5), (1.25, 1.35, 1.3), 1.6, (1., .92, .80)), (52., (1., 1.18, 1.35), (1.2, 1.25, 1.2), 1.5, (1., .88, .72)),
       (64., (1.15, .98, .75), (1.1, .95, .85), 1.2, (1., .68, .36)), (74., (.80, .62, .62), (.72, .66, .78), .55, (1., .50, .28)), (80., (.30, .36, .62), (.32, .42, .75), .05, (.7, .75, 1.)), (81.5, (.30, .36, .62), (.32, .42, .75), .05, (.7, .75, 1.)), (85.1, (1., 1., 1.), (1., 1., 1.), 1., (1., .66, .38))]
def stimmung(t):
    i = max(k for k in range(len(TAG)) if TAG[k][0] <= max(0., min(t, 85.09))); a, b = TAG[i], TAG[min(i + 1, len(TAG) - 1)]; k = ss(a[0], b[0], t) if b[0] > a[0] else 0.; g = lambda x, y: tuple(lerp(p, q, k) for p, q in zip(x, y)); return g(a[1], b[1]), g(a[2], b[2]), lerp(a[3], b[3], k), g(a[4], b[4])
def welt():
    """Himmel mit Wolken, Bergkette und Sonnenscheibe; gibt die angemeldeten Regler zurück"""
    s = bpy.context.scene; w = bpy.data.worlds.new('see'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); L = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord').outputs['Generated']; x = _n(nt, 'SeparateXYZ', tc).outputs; az = _m(nt, 'ARCTAN2', x[0], x[1]); u = _m(nt, 'MULTIPLY_ADD', az, 1 / TAU, .5); el = _m(nt, 'ABSOLUTE', _m(nt, 'ARCSINE', x[2])); v = _m(nt, 'SQRT', _m(nt, 'DIVIDE', el, math.pi / 2))
    hi = _bild(nt, textur('n3_himmel', vorrat('himmel', himmelsbild)), _n(nt, 'CombineXYZ', u, v, 0.).outputs[0], 'EXTEND').outputs[0]
    be = _bild(nt, textur('n3_berge', vorrat('berge', bergbild)), _n(nt, 'CombineXYZ', u, _m(nt, 'DIVIDE', el, math.radians(4.)), 0.).outputs[0], 'EXTEND')
    lp = nt.nodes.new('ShaderNodeLightPath'); dt = _v(nt, 'DOT_PRODUCT', tc, tuple(ri(*SONNE))); sch = _n(nt, 'MapRange', dt, math.cos(math.radians(.80)), math.cos(math.radians(.62)), 0., 1., interpolation_type='SMOOTHSTEP').outputs[0]
    sch = _m(nt, 'MULTIPLY', sch, _m(nt, 'SUBTRACT', 1., lp.outputs['Is Diffuse Ray'])); kr = _n(nt, 'Value'); kr.outputs[0].default_value = 1.
    c = _v(nt, 'ADD', hi, _skal(nt, _n(nt, 'CombineXYZ', 60., 46., 28.).outputs[0], _m(nt, 'MULTIPLY', sch, kr.outputs[0]))); c = _mix(nt, be.outputs[1], c, be.outputs[0])
    gu, go = nt.nodes.new('ShaderNodeRGB').outputs[0], nt.nodes.new('ShaderNodeRGB').outputs[0]; k = _n(nt, 'MapRange', el, 0., .55, 0., 1., interpolation_type='SMOOTHSTEP').outputs[0]; c = _mix(nt, 1., c, _mix(nt, k, gu, go), 'MULTIPLY'); L.new(c, bg.inputs[0]); bg.inputs[1].default_value = 1.
    w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512
    l = bpy.data.lights.new('sonne', 'SUN'); l.angle = math.radians(1.1); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = ri(*SONNE).to_track_quat('Z', 'Y').to_euler(); o.visible_glossy = False; o.visible_camera = False
    def stell(t):
        a, b, e, f = stimmung(t); gu.default_value = (*a, 1); go.default_value = (*b, 1); l.energy = 5.4 * e; l.color = f; kr.outputs[0].default_value = min(1., e)
    stell(0.); return stell, [(gu, 'default_value'), (go, 'default_value'), (l, 'energy'), (l, 'color'), (kr.outputs[0], 'default_value')]

# ---------- Wasser ----------
def neigung(n, beta, seed, kmax, dehn=(1., 1.)):
    """kachelbares Wellenbild als Neigung (x, y), Streuung 1"""
    h = rausch(n, beta, seed, dehn, 2.); f = np.fft.fft2(h); k = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(k, k); f *= np.exp(-(np.hypot(X, Y) / kmax) ** 2); g = np.stack([np.real(np.fft.ifft2(1j * X * f)), np.real(np.fft.ifft2(1j * Y * f))], -1); return (g / g.std()).astype(np.float32)
def ringbild(az, n=512, halb=.30, seed=1):
    """Wellen, die von einer aufsteigenden Tafel weglaufen (Neigung in Weltachsen: Rot, Grün), dazu Schaum (Blau). Bildkante = 1, Tafelbreite = 2 × halb × Bildkante / 2"""
    q = (np.arange(n) + .5) / n * 2 - 1; X, Y = np.meshgrid(q, q); a = math.radians(az); ux, uy = math.cos(a), -math.sin(a)       # Richtung der Tafelbreite
    s = np.clip(X * ux + Y * uy, -halb, halb); dx, dy = X - s * ux, Y - s * uy; r = np.hypot(dx, dy) + 1e-6; R = r / (1 - halb * .35); st = rausch(n, 1.4, seed); st2 = rausch(n, .9, seed + 7)
    huell = weich(.02, .30, R) * (1 - weich(.62, .98, R)); ph = R ** .82 * 2 * np.pi * 10.5 + st * .55; w = np.cos(ph) * huell * (1 + .35 * st2); wild = np.exp(-(R / .20) ** 2); g = np.stack([dx / r * w, dy / r * w], -1); nn = neigung(n, 1.5, seed + 3, 60); g = g + nn * wild[..., None] * .9
    sch = weich(.15, 1.7, st2 * .8 + st * .5 + 2.1 * np.exp(-(R / .10) ** 2) - .9 * weich(.1, .5, R)) * (1 - weich(.30, .55, R)); return np.concatenate([g, sch[..., None]], -1).astype(np.float32)
class See:
    """Wasserfläche: fast vollkommener Spiegel, feines Relief aus gegenläufigen Wellenbildern, dazu Ringe um bewegte Tafeln (ring) – ein Knotenbaum, eine Auswertung je Strahl"""
    def __init__(s):
        s.m, s.nt, aus = stoff('n3_wasser'); nt = s.nt; s.vals = []; s.roll = []; geo = nt.nodes.new('ShaderNodeNewGeometry'); s.P = geo.outputs['Position']; cd = nt.nodes.new('ShaderNodeCameraData'); dist = cd.outputs['View Distance']
        A, B = textur('n3_wa', neigung(1024, 1.9, 21, 150)), textur('n3_wb', neigung(1024, 1.5, 22, 210, (1., 1.5))); S = None
        for im, kachel, staerke, (vx, vy) in ((A, 61., .0065, (.35, .22)), (A, 23.7, .0065, (-.30, .16)), (B, 9.3, .0060, (.12, -.24)), (B, 3.1, .0045, (-.10, -.05))):
            mp = _abb(nt, s.P, (0, 0, 0), (1 / kachel,) * 3); c = _bild(nt, im, mp.outputs[0]).outputs[0]; c = _skal(nt, c, staerke); S = c if S is None else _v(nt, 'ADD', S, c); s.roll.append((mp.inputs['Location'], vx / kachel, vy / kachel, kachel)); s.vals.append((mp.inputs['Location'], 'default_value'))
        s.S = S; s.dist = dist; s.aus = aus; s.ringe = []
    def ring(s, ort, az, seed):
        nt = s.nt; mp = _abb(nt, s.P); c = _bild(nt, textur(f'n3_ring{seed}', ringbild(az, seed=seed)), mp.outputs[0], 'CLIP').outputs[0]; n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = 'MULTIPLY'; nt.links.new(c, n.inputs[0]); s.S = _v(nt, 'ADD', s.S, n.outputs[0]); s.vals += [(mp.inputs['Location'], 'default_value'), (mp.inputs['Scale'], 'default_value'), (n.inputs[1], 'default_value')]
        def stell(R, welle, schaum): k = 1 / max(R, .01); mp.inputs['Scale'].default_value = (k, k, 1); mp.inputs['Location'].default_value = (.5 - ort[0] * k, .5 - ort[1] * k, 0); n.inputs[1].default_value = (welle, welle, schaum)
        stell(1., 0, 0); return stell
    def fertig(s):
        nt = s.nt; x = _n(nt, 'SeparateXYZ', s.S).outputs; ruhe = _m(nt, 'DIVIDE', 1., _m(nt, 'ADD', 1., _m(nt, 'DIVIDE', s.dist, 130.)))
        no = _v(nt, 'NORMALIZE', _n(nt, 'CombineXYZ', _m(nt, 'MULTIPLY', x[0], ruhe), _m(nt, 'MULTIPLY', x[1], ruhe), 1.).outputs[0]); ge = nt.nodes.new('ShaderNodeNewGeometry'); cos = _m(nt, 'ABSOLUTE', _v(nt, 'DOT_PRODUCT', ge.outputs['Incoming'], no))
        f = _m(nt, 'MULTIPLY_ADD', _m(nt, 'POWER', _m(nt, 'SUBTRACT', 1., cos), 3.2), .46, .52, True)                                     # Spiegelanteil: steil 52 %, flach 98 %
        gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.distribution = 'GGX'; gl.inputs['Color'].default_value = (.95, .97, 1., 1); gl.inputs['Roughness'].default_value = .028; nt.links.new(no, gl.inputs['Normal'])
        gr = nt.nodes.new('ShaderNodeBsdfDiffuse'); gr.inputs[0].default_value = (.20, .30, .38, 1); sch = nt.nodes.new('ShaderNodeBsdfDiffuse'); sch.inputs[0].default_value = (.86, .88, .92, 1)
        a = _n(nt, 'MixShader', f, gr.outputs[0], gl.outputs[0]); b = _n(nt, 'MixShader', _m(nt, 'MULTIPLY', x[2], 1., zu=True), a.outputs[0], sch.outputs[0]); nt.links.new(b.outputs[0], s.aus.inputs[0])
        g = 9000.; me = bpy.data.meshes.new('n3_see'); me.from_pydata([(-g, -g, 0), (g, -g, 0), (g, g, 0), (-g, g, 0)], [], [(0, 1, 2, 3)]); me.materials.append(s.m); s.o = link(bpy.data.objects.new('n3_see', me)); s.stell(0.); return s
    def stell(s, t):
        for k, vx, vy, ka in s.roll: k.default_value = (vx * t, vy * t, 0)

# ---------- 2026 ----------
ZH, ZB, ZS, ZT, ZL = 16., 6.4, 1.75, 3.6, 1.9                       # Höhe, Breite, Strichstärke, Tiefe, Lücke
def ziffer(c, H=ZH, B=ZB, s=ZS):
    """Umriss einer hohen, schmalen Ziffer mit gleichmäßiger Strichstärke: [Außenlinie, Loch, …], x 0 … B, z 0 … H"""
    R, r = B / 2, B / 2 - s; n = 40; bo = lambda cx, cy, rad, a0, a1, n=n: [(cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
    if c == '0': return [bo(R, H - R, R, 0, 180) + bo(R, R, R, 180, 360), bo(R, H - R, r, 0, 180) + bo(R, R, r, 180, 360)]
    hk = 1.9                                                             # Länge des Hakens unter dem Bogen
    if c == '6':
        h6 = H * .585; zt = h6 - R + math.sqrt(R * R - (R - s) ** 2); a1 = math.degrees(math.atan2(zt - (h6 - R), s - R))
        return [bo(R, R, R, 180, 360) + bo(R, h6 - R, R, 0, a1, 30) + bo(R, H - R, r, 180, 0) + [(B - s, H - R - hk), (B, H - R - hk)] + bo(R, H - R, R, 0, 180), bo(R, h6 - R, r, 0, 180) + bo(R, R, r, 180, 360)]
    if c == '2':
        P = [np.array(p) for p in ((B - s / 2, H - R), (B - s / 2, H * .50), (s / 2, H * .47), (s / 2, s))]; u = np.linspace(0, 1, 60)[:, None]; C = P[0] * (1 - u) ** 3 + 3 * P[1] * u * (1 - u) ** 2 + 3 * P[2] * u * u * (1 - u) + P[3] * u ** 3
        T = 3 * ((P[1] - P[0]) * (1 - u) ** 2 + 2 * (P[2] - P[1]) * u * (1 - u) + (P[3] - P[2]) * u * u); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); re, li = C + N * s / 2, C - N * s / 2          # N zeigt beim Abstieg nach rechts
        return [[(0, H - R - hk), (s, H - R - hk)] + bo(R, H - R, r, 180, 0) + [tuple(p) for p in li[1:]] + [(0, 0)] + [(B, 0), (B, s)] + [tuple(p) for p in re[::-1][:-1]] + bo(R, H - R, R, 0, 180)]
def steinstoff():
    """heller Sichtbeton in großen Tafeln: feine Fugen, leichte Farbunterschiede, unten nasse dunkle Kante mit Salzrand"""
    m = bpy.data.materials.new('n3_stein'); nt, b = nodes(m); L = nt.links; o = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; x = _n(nt, 'SeparateXYZ', o).outputs; q = _n(nt, 'CombineXYZ', _m(nt, 'ADD', x[0], x[1]), x[2], 0.).outputs[0]
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = .5; L.new(q, br.inputs['Vector']); br.inputs['Color1'].default_value = (.66, .62, .57, 1); br.inputs['Color2'].default_value = (.58, .545, .50, 1); br.inputs['Mortar'].default_value = (.20, .185, .17, 1)
    for k, v in (('Scale', 1.), ('Mortar Size', .016), ('Mortar Smooth', .1), ('Bias', 0.), ('Brick Width', 2.35), ('Row Height', 1.6)): br.inputs[k].default_value = v
    f = _rau(nt, o, .55, 5, .3, .7, .86, 1.08); lauf = _rau(nt, _abb(nt, o, sc=(2.2, 2.2, .10)).outputs[0], 1., 4, .45, .75, 1., .84); c = _mal(nt, _mal(nt, br.outputs[0], f), lauf)
    ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = .9; ns.inputs['Detail'].default_value = 5; L.new(o, ns.inputs['Vector']); hz = _m(nt, 'ADD', x[2], _m(nt, 'MULTIPLY', _m(nt, 'SUBTRACT', ns.outputs[0], .5), -1.1)); nass = _bereich(nt, hz, .62, .50, 0., 1.); salz = _m(nt, 'MULTIPLY', _bereich(nt, hz, .52, .66, 0., 1.), _bereich(nt, hz, 1.15, .70, 0., 1.))
    c = _mix(nt, _m(nt, 'MULTIPLY', salz, .55), c, (.86, .85, .83, 1)); c = _mix(nt, _m(nt, 'MULTIPLY', nass, .74), c, (.045, .05, .055, 1)); L.new(c, b.inputs['Base Color']); L.new(_m(nt, 'MULTIPLY_ADD', nass, -.46, .60), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .35
    fein = nt.nodes.new('ShaderNodeTexNoise'); fein.inputs['Scale'].default_value = 7.; fein.inputs['Detail'].default_value = 6; L.new(o, fein.inputs['Vector']); h = _m(nt, 'MULTIPLY_ADD', br.outputs['Fac'], -1., _m(nt, 'MULTIPLY', fein.outputs[0], .25)); L.new(_bump(nt, h, .55, .05), b.inputs['Normal']); return m
def zahl():
    """2026: vier Ziffern in einer Reihe, Vorderseite nach −Y, Mitte der Null bei x = 0 (Öffnung 2,9 m breit)"""
    m = steinstoff(); O = []
    for i, c in enumerate('2026'):
        cu = bpy.data.curves.new('n3_' + c, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = ZT / 2 - .07; cu.bevel_depth = .07; cu.bevel_resolution = 1; cu.offset = -.07
        for K in ziffer(c):
            P = [K[0]]
            for p in K[1:]:
                if math.dist(p, P[-1]) > .004: P.append(p)
            if math.dist(P[0], P[-1]) < .004: P.pop()
            sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1); sp.use_cyclic_u = True
            for q, p in zip(sp.points, P): q.co = (p[0], p[1], 0, 1)
        t_ = bpy.data.objects.new('t', cu); link(t_); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t_.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t_)
        me.transform(Matrix.Translation(((i - 1) * (ZB + ZL) - ZB / 2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(24)); me.update(); O.append(link(bpy.data.objects.new('n3_ziffer', me)))
    return O

# ---------- Bildtafeln ----------
TB, TH, TT = 18., 32., .22                                             # Breite, Höhe, Dicke in m; Unterkante des Bilds = Wasserlinie
FD = abstand(TH)                                                       # Abstand, aus dem eine Tafel das Bild genau füllt
KURZ = lambda k: k if os.path.exists(pfad(k)) else next(q for q in (ERSATZ.get(k, 'maerz'), 'berlin') if os.path.exists(pfad(q)))
ERSATZ = {'mai': 'april', 'juni': 'zapf', 'juli': 'maerz', 'kerzen': 'zapf', 'august': 'april', 'september': 'maerz', 'oktober': 'zapf', 'laden': 'zapf', 'november': 'februar', 'dezember': 'berlin'}
def tafelstoff(k):
    """Bild als reines Leuchten; Regler: hell (Ferne), spiegel (Himmel bei streifendem Blick), nass (ablaufendes Wasser bricht das Bild), blass (Erinnerung verblasst)"""
    m, nt, aus = stoff('n3_tafel_' + k); L = nt.links; o = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; w = lambda v: _n(nt, 'Value').outputs[0]; hell, spiegel, nass, blass, fall = [w(0) for _ in range(5)]
    uv = nt.nodes.new('ShaderNodeUVMap').outputs[0]; mp = _abb(nt, o, sc=(1.3, 0., .085)); L.new(_n(nt, 'CombineXYZ', 0., 0., fall).outputs[0], mp.inputs['Location']); ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.; ns.inputs['Detail'].default_value = 3; L.new(mp.outputs[0], ns.inputs['Vector'])
    d = _m(nt, 'SUBTRACT', ns.outputs[0], .5); v = _m(nt, 'MULTIPLY', d, nass); im = _bild(nt, bildtextur(KURZ(k)), _v(nt, 'ADD', uv, _n(nt, 'CombineXYZ', _m(nt, 'MULTIPLY', v, .10), _m(nt, 'MULTIPLY', v, .16), 0.).outputs[0]), 'EXTEND').outputs[0]
    bw = nt.nodes.new('ShaderNodeRGBToBW'); L.new(im, bw.inputs[0]); c = _mix(nt, blass, im, _mix(nt, .55, _n(nt, 'CombineXYZ', bw.outputs[0], bw.outputs[0], bw.outputs[0]).outputs[0], (.42, .44, .50, 1)))
    glanz = _m(nt, 'MULTIPLY', _bereich(nt, ns.outputs[0], .54, .74), nass, zu=True); c = _mix(nt, _m(nt, 'MULTIPLY', glanz, .60), c, (.95, .92, .95, 1)); em = nt.nodes.new('ShaderNodeEmission'); L.new(c, em.inputs[0]); L.new(hell, em.inputs[1])
    ge = nt.nodes.new('ShaderNodeNewGeometry'); cos = _m(nt, 'ABSOLUTE', _v(nt, 'DOT_PRODUCT', ge.outputs['Incoming'], ge.outputs['Normal'])); f = _m(nt, 'MULTIPLY', _m(nt, 'POWER', _m(nt, 'SUBTRACT', 1., cos), 4.), spiegel, zu=True); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .03; gl.inputs['Color'].default_value = (.9, .92, .95, 1)
    L.new(_n(nt, 'MixShader', f, em.outputs[0], gl.outputs[0]).outputs[0], aus.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m, dict(hell=hell, spiegel=spiegel, nass=nass, blass=blass, fall=fall)
def kantenstoff():
    m, nt, aus = stoff('n3_kante'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.62, .86, .88, 1); em.inputs[1].default_value = .85; gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .08; nt.links.new(_n(nt, 'MixShader', .4, em.outputs[0], gl.outputs[0]).outputs[0], aus.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
class Tafel:
    """eine Bildtafel: Mitte der Unterkante, Blickrichtung az, aus der man sie gerade ansieht"""
    def __init__(s, k, ort, az, kante):
        s.k, s.ort, s.az = k, Vector((*ort, 0)), az; s.m, s.w = tafelstoff(k); b, t, u, h = TB / 2, TT / 2, -1.5, TH; f = u / TH
        V = [(-b, -t, u), (b, -t, u), (b, -t, h), (-b, -t, h), (b, t, u), (-b, t, u), (-b, t, h), (b, t, h)]; F = [(0, 1, 2, 3), (4, 5, 6, 7), (1, 4, 7, 2), (5, 0, 3, 6), (3, 2, 7, 6)]; me = bpy.data.meshes.new('n3_tafel'); me.from_pydata(V, [], F); me.materials.append(s.m); me.materials.append(kante); me.polygons.foreach_set('material_index', [0, 0, 1, 1, 1])
        uv = me.uv_layers.new(name='UVMap'); UV = [(0, f), (1, f), (1, 1), (0, 1)] * 2 + [(0, 0)] * 12; uv.data.foreach_set('uv', np.array(UV, np.float32).ravel()); me.update(); s.o = link(bpy.data.objects.new('n3_tafel_' + k, me)); s.o.location = s.ort; s.o.rotation_euler = (0, 0, -math.radians(az)); s.vals = [(v, 'default_value') for v in s.w.values()]; s.set(hell=1.3, spiegel=.8)
    def set(s, **k):
        for n, v in k.items(): s.w[n].default_value = v
    def davor(s, d=0., quer=0., z=TH / 2): r = ri(s.az); q = Vector((r.y, -r.x, 0)); p = s.ort - r * (FD + TT / 2 + d) + q * quer; return Vector((p.x, p.y, z))

# ---------- Lageplan ----------
# Monat: (x, y), Azimut. Lockerer, unregelmäßiger Bogen um die freie Wasserfläche bei (−25, 45); die Null steht am offenen Ende.
ORTE = {1: ((-101.9, 59.1), -78.), 2: ((-83.6, 8.6), -120.), 3: ((-57., -23.), -155.), 4: ((-22., -45.), 175.), 5: ((40., -6.), 128.), 6: ((50., 14.), 115.), 7: ((24., 42.), 85.), 8: ((36., 80.), 58.), 9: ((12., 98.), 28.), 10: ((-20., 128.), 3.), 11: ((-56., 118.), -24.), 12: ((-84., 92.), -50.)}
VERGESSEN = 5; VOR_JANUAR = ((-57., 47.), -72.)                        # dieser Monat steht im Einstieg vor dem Januar und versinkt bei „vergessen“
ZWEIT = {1: 'berlin', 2: 'zapf', 7: 'kerzen', 10: 'laden'}             # zweite Szene desselben Monats: hängt an derselben Tafel, sobald die Kamera darin steckt
AUF = {7: -.75, 6: -1.0, 8: -.10, 9: .15, 10: .55, 11: .80, 12: 1.0, 1: 1.25, 5: 1.0, 2: 1.3, 3: -3., 4: -3.}; DAUER = 2.5      # Beginn des Auftauchens
UNTER = -(TH + 1.2)
def hoehe(nr, t):
    """Lage der Unterkante: 0 = steht, UNTER = ganz unter Wasser"""
    if nr == VERGESSEN and t < 10: return UNTER * (1 - (1 - cl((t - AUF[nr]) / DAUER)) ** 2.4 if False else 1.) if t < AUF[nr] else UNTER * (1 - cl((t - AUF[nr]) / DAUER)) ** 2.4 if t < 4.6 else UNTER * s5(4.62, 5.78, t)
    return UNTER * (1 - cl((t - AUF[nr]) / DAUER)) ** 2.4

# ---------- Kamera ----------
WEG = [(0., (-13., -27., 1.7)), (1.05, (-6.2, -14.5, 2.5)), (2.1, (0., 0., 3.7)), (3.1, (-2.2, 16.5, 3.1)), (4.1, (-8.0, 29.5, 2.7)), (5.1, (-15.5, 38.5, 3.0)), (6.55, (-23., 43.5, 4.))]
SICHT = [(0., (26., 7.5, 23.)), (1.05, (19., 7.5, 23.)), (2.1, (1., 5., 25.)), (3.1, (-16., 5., 28.)), (4.1, (-41., 4.5, 31.)), (5.1, (-65., 5., 34.)), (6.55, (-76., 3., 36.))]
_W = CubicSpline([k[0] for k in WEG], [k[1] for k in WEG], bc_type=((1, (3.2, 7.5, .3)), (1, (-2., 1., 0.)))); _S = CubicSpline([k[0] for k in SICHT], [k[1] for k in SICHT], bc_type=((1, (-3., 0., 0.)), (1, (0., 0., 0.))))
def einstieg(t, ziel):
    """(Ort, Azimut, Neigung, Linse) im Einstieg: ein einziger Linksbogen durch die Null auf die Januar-Tafel zu"""
    p, s = Vector(_W(t)), _S(t); u = s5(5.12, 6.55, t); return p.lerp(ziel.davor(), u), lerp(s[0], ziel.az, u), lerp(s[1], 0., u), lerp(s[2], 43.5, u)
def wechsel(x, von, nach, zurueck=17., tief=8.5, weit=15.):
    """Monatswechsel, x = 0 … 1: gerade aus der Tafel `von` heraus, flacher Bogen über das Wasser, gerade in die Tafel `nach`. Eine Bewegung, an beiden Enden in Ruhe"""
    u = s5(0, 1, x); r = 1 - u; a, d = von.davor(), nach.davor(); b, c = von.davor(zurueck * 4 / 3), nach.davor(zurueck * 4 / 3); p = a * r ** 3 + b * (3 * r * r * u) + c * (3 * r * u * u) + d * u ** 3; m = 4 * u * r
    da = (nach.az - von.az + 180) % 360 - 180; return Vector((p.x, p.y, TH / 2 - tief * m ** 1.3)), von.az + da * u, 1.6 * m, 43.5 - weit * m ** 1.4

def build(w, h, spp):
    s = reset(w, h, spp, 25); c = s.cycles; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transmission_bounces = 0; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 5; c.sample_clamp_direct = 12
    licht, W = welt(); cam = camera(24.); cam.data.clip_start = .1; cam.data.clip_end = 20000.; see = See(); kante = kantenstoff(); zahl(); T = {}
    for nr, (o, az) in ORTE.items():
        if nr == VERGESSEN: o, az = VOR_JANUAR
        T[nr] = Tafel(ZWOELF[nr - 1], o, az, kante)
    Z2 = {1: Tafel('berlin', *ORTE[1], kante)}; R = {nr: see.ring(T[nr].ort, T[nr].az, nr) for nr in (6, 7, 8, 9, 10, 11, 12, 1, 5)}; see.fertig()
    def kamera(t):
        if t < 10: return einstieg(min(t, 6.55), T[1])
        for a, b, x, y in P.FLUEGE[1:-1]:
            if t <= b: return wechsel(cl((t - a) / (b - a)), T[x], T[y])
    def pose(t):
        p, az, ne, li = kamera(t); cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = ri(az, ne).to_track_quat('-Z', 'Y'); cam.data.lens = li; licht(t); see.stell(t)
        for nr, q in list(T.items()) + [(k, z) for k, z in Z2.items()]:
            z = hoehe(nr, t); q.o.location.z = z; d = (Vector((q.ort.x, q.ort.y, p.z)) - p).length; nah = ss(FD + 2., FD + 40., d); st = t - AUF[nr]; sink = ss(4.5, 5.5, t) if nr == VERGESSEN and t < 10 else 0.
            q.set(hell=1 + .55 * nah, spiegel=.8 * nah, nass=max(0., 1 - ss(DAUER * .55, DAUER + 1.0, st)) if t < 10 else 0., blass=.8 * sink, fall=t * .55)
        for nr, f in R.items():
            st = t - AUF[nr] - .05
            if nr == VERGESSEN and t > 4.4: st = t - 4.75; f(54 + 58 * max(0., st) ** .8, .060 * ss(0, .35, st) * math.exp(-max(0., st) / 1.6), .55 * ss(0, .3, st) * math.exp(-max(0., st) / .9)); continue
            f(46 + 62 * max(0., st) ** .75, .085 * ss(0, .25, st) * math.exp(-max(0., st) / 1.5) if t < 10 else 0., 1.1 * ss(0, .2, st) * math.exp(-max(0., st) / 1.3) if t < 10 else 0.)
    def vor(t):
        for nr, q in T.items(): q.o.hide_render = hoehe(nr, t) < UNTER + .4 and hoehe(nr, t + .04) < UNTER + .4 or nr in Z2 and t > 10
        for q in Z2.values(): q.o.hide_render = t < 10
    pose(0.); vor(0.); alle = list(T.values()) + list(Z2.values()); pose.vor = vor; pose.kamera = kamera; pose.T = T
    return sammeln(pose, [], [cam] + [q.o for q in alle], W + see.vals + [v for q in alle for v in q.vals] + [(cam.data, 'lens')])
if __name__ == '__main__':                                             # Weg der Kamera prüfen: Abstand zu den Wänden der Null, Tempo
    for t in np.arange(1.6, 2.7, .1): p = _W(t); print(round(float(t), 2), [round(float(q), 2) for q in p], 'Tempo', round(float(np.linalg.norm(_W(t, 1))), 1))
