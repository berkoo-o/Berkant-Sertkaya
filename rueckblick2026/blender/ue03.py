# Februar → März: An der Zapfsäule steigt dunkles Wasser, die Kamera sinkt ihm entgegen, die Wasserlinie läuft von unten über das Bild. Unter Wasser ist es einen Augenblick lang nur trüb und ostseegrün,
# dann hebt sich die Kamera wieder, die Wasserlinie läuft nach unten ab und legt sich genau auf die vordere Wasserkante der Wal-Miniatur. Zapfsäule und Wal stehen nie zusammen im Bild: Die eine verschwindet ganz im Trüben, erst dann kommt der andere heraus.
from ueb import *
AB = (21.85, 23.00); A1, B0 = 22.48, 22.32; D0 = .30                       # Zapfsäule bis A1, Wal ab B0; D0 = Abstand der Wasserlinie vor der Kamera
# ---------- Zapfsäule: Kamera, Wasserstand, Lage der Wasserlinie ----------
def _saeule(t):
    """Blick des fertigen Videos an der Säule (wie nah(t) in m02b_zapfsaeule.py): x, y, z, Neigung"""
    u = max(-.2, min(1.6, (t - 19.75) / 5.)); d = (1.325 - .057 * u) / .466; x = -.70 + .42 * u; y = -.03 - math.sqrt(d * d - x * x); p = (.4 * x, .62 + .4 * y, .44); z = (0., .62 - .4 * .03, .4 * (.885 + .015 * u)); return p, math.atan2(z[2] - p[2], math.hypot(z[0] - p[0], z[1] - p[1]))
def sink(t): return .13 * ss(AB[0], 22.62, t) * 1.25                        # so weit ist die Kamera gesunken
def kipp(t): return math.radians(2.2) * ss(AB[0], 22.5, t)
def luft(t):
    """Höhe der Kamera über dem Wasserspiegel"""
    x = t - AB[0]; return .455 - 1.65 * x + 1.05 * x * x
def stand(t): return _saeule(t)[0][2] - sink(t) - luft(t)
def _zeile(hoehe, abstand, neigung, linse=43.5):
    """Bildzeile (Bildbreiten von oben) eines Punkts, der hoehe über der Kamera und abstand vor ihr liegt"""
    c, s = math.cos(neigung), math.sin(neigung); return (.5 - (hoehe * c - abstand * s) / (abstand * c + hoehe * s) * linse / 36) * HB
def linie_a(t): return _zeile(-luft(t), D0, _saeule(t)[1] + kipp(t))
def _kam_a(t, b):
    from rb import Matrix, Vector
    r = b[1].cross(b[2]).normalized(); v = (Matrix.Rotation(kipp(t), 3, r) @ b[1]).normalized(); return (b[0] - Vector((0, 0, sink(t))), v) + tuple(b[2:])
def _bau_a(m):
    """Wasserspiegel: beginnt D0 vor der Kamera (dort sieht man die Linie), reicht bis hinter die Rückwand und steigt"""
    import bpy; from rb import nodes, link, srgb
    mt = bpy.data.materials.new('ue03_wasser'); nt, b = nodes(mt); N, L = nt.nodes, nt.links; b.inputs['Base Color'].default_value = srgb('#0d2421'); b.inputs['Roughness'].default_value = .05; b.inputs['IOR'].default_value = 1.33
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1., 1.7, 1.); L.new(tc.outputs['Object'], mp.inputs[0]); S = []; h = None
    for sc, k in ((7., 1.), (19., .35), (46., .12)):
        n = N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 1.5; L.new(mp.outputs[0], n.inputs['Vector']); S.append(n.inputs['W']); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = k; L.new(n.outputs[0], q.inputs[0])
        if h is None: q.inputs[2].default_value = 0.
        else: L.new(h, q.inputs[2])
        h = q.outputs[0]
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .03; L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    me = bpy.data.meshes.new('ue03_wasser'); me.from_pydata([(-2, D0, 0), (2, D0, 0), (2, 3., 0), (-2, 3., 0)], [], [(0, 1, 2, 3)]); me.materials.append(mt); o = m.an(link(bpy.data.objects.new('ue03_wasser', me)), bewegt=True); o.visible_shadow = o.visible_diffuse = False
    for k in S: m.vals.append((k, 'default_value'))
    def stell(t):
        p, _ = _saeule(t); o.location = (p[0], p[1], stand(t)); o.rotation_euler = (0, 0, math.atan2(p[0], .608 - p[1]))          # Kante quer zur Blickrichtung (Blick geht durch x = 0, y = 0,608)
        for i, k in enumerate(S): k.default_value = t * (1.1 + .5 * i) + i * 3.
    return stell
# ---------- Wal: Kamera steigt von dicht über dem Wasser auf ----------
def _hub(t): return auslauf((t - 22.24) / (AB[1] - 22.24), 2.4)
def _kam_b(t, b):
    """von unten nach oben; der untere Bildrand bleibt dabei immer auf dem Boden der Miniatur"""
    from rb import Vector
    k = 1 - _hub(t); p = b[0] + Vector((0, .17, -.33)) * k; hf = math.atan(18 / b[3]); n0 = math.asin(b[1].z); zb = b[0].z + b[0].y * math.tan(hf - n0) - .014 * k; n = hf - math.atan((p.z - zb) / -p.y)
    w = math.atan2(b[1].x, b[1].y); v = Vector((math.sin(w) * math.cos(n), math.cos(w) * math.cos(n), math.sin(n))); return (p, v) + tuple(b[2:])
def _kante(t):
    """Zeile der vorderen Wasserkante der Miniatur (y 0,012, z 0,145) für dieselbe Kamera"""
    u = t - 22.29; p = (.002 - .004 * u, -1.055 + .030 * u, .645 - .004 * u); z = (-.004 - .007 * u, .5, .424 - .009 * u); n0 = math.atan2(z[2] - p[2], math.hypot(z[0] - p[0], z[1] - p[1])); k = 1 - _hub(t); hf = math.atan(18 / 43.5); zb = p[2] + p[1] * math.tan(hf - n0) - .014 * k; y, h = p[1] + .17 * k, p[2] - .33 * k; n = hf - math.atan((h - zb) / -y)
    return _zeile(.145 - h, .012 - y, n)
L0, L1 = 22.40, 22.92                                                      # in dieser Zeit läuft die Linie von oben bis auf die Wasserkante
def lauf(t): x = cl((t - L0) / (L1 - L0)); return 1 - (1 - x) ** 2.2 * (1 + .9 * x)
def linie_b(t): return lerp(-.16, _kante(t), lauf(t))
AUFTRITTE = {'a': dict(szene='m02b_zapfsaeule', von=AB[0], bis=A1, kam=_kam_a, bau=_bau_a), 'b': dict(szene='m03_maerz', von=B0, bis=AB[1], kam=_kam_b)}
# ---------- Wasser im Bild ----------
def _wellen(x, t, a): return a * (.55 * np.sin(6.2832 * (.62 * x + .55 * t)) + .30 * np.sin(6.2832 * (1.35 * x - .90 * t + .3)) + .15 * np.sin(6.2832 * (2.9 * x + 1.6 * t + .1)))
def _hoch(t):
    """Weg der Schwebteilchen: Die Kamera sinkt (alles steigt im Bild) und hebt sich dann wieder"""
    return -1.5 * ss(22.05, 22.62, t) * (1 - ss(22.28, 22.60, t)) + .0
_r = np.random.default_rng(5); TEIL = np.stack([_r.uniform(0, 1, 90), _r.uniform(0, 1, 90), _r.exponential(.5, 90) + .3, _r.uniform(.5, 1.6, 90)], 1)
def _trueb(w, t, hell, y, x, tief):
    """trübes Ostseewasser: oben heller, nach unten dunkler, weiche Lichtbahnen, ein paar Schwebteilchen (Lichtwerte)"""
    dunkel, licht = np.float32([.0045, .0165, .0150]), np.float32([.215, .345, .255]); c = dunkel * (1 - hell) + licht * hell; tk = np.clip(tief / 1.9, 0, 1)[..., None]; c = c * np.exp(-tk * np.float32([2.3, 1.35, 1.55]) * (1.0 - .25 * hell)) * 1.25
    s = x + .30 * (y - .2); b = .5 + .25 * np.sin(6.2832 * (1.1 * s + .22 * t)) + .25 * np.sin(6.2832 * (2.7 * s - .31 * t + .4)); return c * (1 + (.30 * (b - .5) * np.exp(-np.clip(tief, 0, 9) / .9))[..., None])
def misch(t, hol, w):
    if t <= AB[0] + 1e-6: return hol('a', t)
    if t >= AB[1] - 1e-6: return hol('b', t)
    x, y = netz(w); auf = t < (A1 + L0) / 2
    if auf: z = linie_a(t); amp = .020
    else: z = linie_b(t); amp = .020 * (1 - lauf(t)) + .0015 * (1 - ss(L1 - .1, L1, t))
    zl = z + _wellen(x, t, amp); tief = y - zl; u = np.clip(tief * w * .8 + .5, 0, 1)                                       # u = 1 unter Wasser
    ga = 1 - ss(22.02, 22.36, t); gb = ss(22.40, 22.90, t); hell = ss(22.12, 22.52, t); oben = hol('a', t) if auf else hol('b', t)
    if u.max() <= 0: return oben
    # Bild unter Wasser: Brechung (näher und größer) und leichtes Wabern, dann trübe Schicht davor
    f = 1.0 + .16 * (1 if auf else 1 - ss(.55, 1., lauf(t))); wab = .010 * (1 if auf else 1 - ss(.55, 1., lauf(t))); mx = (.5 + (x - .5) / f + wab * np.sin(6.2832 * (2.1 * y + 1.3 * t)) * .6) * w - .5; my = (zl + (y - zl) / f + wab * np.sin(6.2832 * (1.7 * x + 2.3 * y - 1.1 * t))) * w - .5
    unten = lin(cv2.remap(oben, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)); tr = _trueb(w, t, hell, y, x, tief)
    if auf: dicht = 1.2 + 5.5 * (1 - ga); T = np.exp(-dicht * (.55 + .9 * np.clip(tief, 0, 2))[..., None] * np.float32([1.25, .8, .9]))
    else: dicht = 5.0 * (1 - gb) ** 1.6; T = np.exp(-dicht * (.55 + .6 * np.clip(tief, 0, 2))[..., None] * np.float32([1.2, .85, .95]))
    unten = unten * T + tr * (1 - T); aus = lin(oben) * (1 - u[..., None]) + unten * u[..., None]
    # Wasserlinie: dünner dunkler Saum, darunter eine helle Kante, in der sich das Licht bricht
    st = 1. if auf else 1 - ss(.80, 1., lauf(t)); g = lambda m, s: np.exp(-((tief - m) / s) ** 2); gl = lin(weich(oben, .03)).max(2, keepdims=True)
    aus = aus * (1 - .45 * st * g(-.0035, .0040)[..., None]) + (tr * 1.1 + gl * .55 * np.float32([.80, 1., .92]) + .018) * (st * .8 * g(.0055, .0050))[..., None]
    return sicht(aus)
