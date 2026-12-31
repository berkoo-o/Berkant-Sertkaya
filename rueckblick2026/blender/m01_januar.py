# Januar: Caracas bei Nacht. Ein dunkler Transporthubschrauber (frei gestaltet, ohne Kennzeichen) steht über den Hangvierteln und tastet mit dem Suchscheinwerfer über die Dächer.
# Kühl-blaue Mondnacht, warme Fenster und Laternen, dahinter Hochhäuser und der hohe Bergzug. Licht der Laternen: eingerechnet (jd_teile.backen).
from jd_teile import *
PRE = 'm01_'
STRASSE = [(.485, .235), (.36, .245), (.27, .285), (.215, .37), (.185, .48), (.155, .60), (.12, .72), (.10, .83), (.085, .92)]
_ST = np.array([tuple(spline([(i, (*p, 0.)) for i, p in enumerate(STRASSE)], t))[:2] for t in np.linspace(0, len(STRASSE) - 1, 160)]); _SL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_ST, axis=0), axis=1))])
def _strz(s): return np.interp(s / _SL[-1], [0, .25, .6, 1.], [.052, .056, .088, .115])
def _abstand(x, y):
    P = np.stack([np.ravel(x), np.ravel(y)], 1).astype(float); d, i = cKDTree(_ST).query(P); return d.reshape(np.shape(x)), _SL[i].reshape(np.shape(x))
def gelaende(x, y):
    """Höhe des Hangs: links hoch hinauf, in der Mitte das Tal mit der Avenue, rechts ein kleiner Rücken"""
    x, y = np.asarray(x, float), np.asarray(y, float); a = sgl(.10, .92, y); L = 1 - sgl(-.42, .22, x); R = sgl(.20, .50, x)
    h = .010 + .050 * sgl(0, .5, y) + a * (.03 + .375 * L ** 1.15) + .165 * R * np.exp(-((y - .56) / .23) ** 2) + .012 * welle(np.stack([x, y], -1), 3, 3, 5.) * sgl(.03, .25, y)
    d, s = _abstand(x, y); k = sgl(.024, .085, d); return h * k + _strz(s) * (1 - k)

def berg(X, Y):
    """Bergzug hinter der Stadt: hoher Grat mit Rippen und Schluchten"""
    X, Y = np.asarray(X, float), np.asarray(Y, float); u = (Y - .965) / .23; grat = .575 + .050 * np.sin(X * 4.6 + 2.4) + .050 * welle(np.stack([X, X * 0 + 3.3], -1), 11, 5, 5., .55); rip = 1 - np.abs(welle(np.stack([X * 1.5 + u * .25, u * .30], -1), 5, 4, 8.)); k = np.sin(np.clip(u * 1.2, 0, 1) * math.pi / 2) ** .9
    return .06 + (grat - .06) * k - .085 * (1 - rip) * np.sin(np.clip(u * 1.15, 0, 1) * math.pi) ** .8 + (.016 * welle(np.stack([X, u * .45], -1), 8, 4, 16.) + .010 * welle(np.stack([X * 1.1, u * .32], -1), 9, 3, 38.)) * k - .20 * np.clip(u - .86, 0, 1)
# ---------- Hubschrauber (Maße in m, Nase −y, Rotorachse x = y = 0) ----------
ZN = 1.35; VORN = -4.9; NASE = 2.75
_fy = [-4.9, -3.5, -1., 1.5, 2.8, 4., 5.2, 6.6, 8.2, 9.6, 10.4]
_fw = Pc(_fy, [1.20, 1.22, 1.22, 1.20, 1.10, .88, .64, .48, .39, .32, .24]); _fo = Pc(_fy, [3.0, 3.05, 3.05, 3.03, 3.0, 2.95, 2.90, 2.86, 2.84, 2.82, 2.78]); _fu = Pc(_fy, [.42, .40, .40, .45, .66, 1.08, 1.54, 1.88, 2.10, 2.22, 2.32]); _fe = Pc(_fy, [2.7, 3.2, 3.3, 3.2, 3., 2.7, 2.4, 2.2, 2., 2., 2.])
def _mass(y):
    if y >= VORN: return _fw(y), _fo(y), _fu(y), _fe(y)
    t = min(1., (VORN - y) / NASE); return 1.2 * (1 - t ** 2.5) ** (1 / 1.9), ZN + (3. - ZN) * (1 - t ** 1.62) ** (1 / 1.34), ZN - (ZN - .42) * (1 - t ** 2.7) ** (1 / 1.9), 2.7 - .5 * t
def _ring(y, n=56):
    w, o, u, e = _mass(y); m = u + (o - u) * .44; R = []
    for i in range(n): a = TAU * i / n; s, c = math.sin(a), math.cos(a); R.append((w * abs(s) ** (2 / e) * (1 if s >= 0 else -1), y, m + (o - m if c >= 0 else m - u) * abs(c) ** (2 / e) * (1 if c >= 0 else -1)))
    return R
Y0, Y1, Z0, Z1 = -9., 12., -.4, 5.6
def _risse():
    """Seitenriss als Bild: Rot = Scheiben, Grün = Fugen und Öffnungen, Blau = Nieten"""
    W_, H_ = 1024, 512; k = 3; im = [Image.new('L', (W_ * k, H_ * k), 0) for _ in range(3)]; d = [ImageDraw.Draw(i) for i in im]; P = lambda y, z: ((y - Y0) / (Y1 - Y0) * W_ * k, (1 - (z - Z0) / (Z1 - Z0)) * H_ * k)
    def runde(Q, r, n=6):
        o = []; m = len(Q)
        for i in range(m):
            a, b, c = [np.array(q, float) for q in (Q[i - 1], Q[i], Q[(i + 1) % m])]; u = (a - b) / np.linalg.norm(a - b); v = (c - b) / np.linalg.norm(c - b); q = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); o += [tuple((1 - t) ** 2 * (b + u * q) + 2 * t * (1 - t) * b + t * t * (b + v * q)) for t in np.linspace(0, 1, n)]
        return o
    def scheibe(Q, r=.09): Q = [P(*q) for q in runde(Q, r)]; d[0].polygon(Q, fill=255); d[1].line(Q + Q[:2], fill=255, width=round(.065 * 1024 * k / 21), joint='curve')
    def fuge(Q, r=.12, b=.028, zu=True): Q = [P(*q) for q in (runde(Q, r) if zu else Q)]; d[1].line(Q + (Q[:2] if zu else []), fill=190, width=max(3, round(b * 1024 * k / 21)), joint='curve')
    def niet(p, q, n):
        for t in np.linspace(0, 1, n): x, y = P(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); d[2].ellipse((x - 2.6, y - 3.4, x + 2.6, y + 3.4), fill=255)
    scheibe([(-9, 1.72), (-7.02, 1.66), (-6.32, 1.72), (-5.62, 2.74), (-5.75, 3.2), (-9, 3.2)], .12); scheibe([(-6.12, 1.62), (-5.0, 1.56), (-5.0, 2.52), (-5.42, 2.56)], .14); scheibe([(-7.35, 1.36), (-6.55, 1.22), (-6.15, .92), (-6.35, .62), (-7.4, .8)], .12)
    for y in (-3.05, .15, 1.75): scheibe([(y - .36, 1.62), (y + .36, 1.62), (y + .36, 2.36), (y - .36, 2.36)], .2)
    fuge([(-6.2, .72), (-4.85, .72), (-4.85, 2.66), (-5.5, 2.70), (-6.28, 1.5)], .15); fuge([(-3.95, .66), (-2.15, .66), (-2.15, 2.72), (-3.95, 2.72)], .16, .045); d[1].line([P(-3.9, 2.80), P(-.2, 2.80)], fill=150, width=9)
    for y in (-4.5, -1.7, -.6, 1.0, 2.5, 3.5, 4.6, 5.8, 7.1, 8.4, 9.6): fuge([(y, 0), (y, 3.4)], zu=False, b=.022)
    for z in (1.12, 2.55): fuge([(-4.9, z), (3.2, z)], zu=False, b=.018)
    fuge([(3.0, 1.9), (4.6, 1.95), (6.2, 2.25)], zu=False, b=.03); fuge([(5.0, 2.2), (6.2, 2.3), (6.2, 2.62), (5.0, 2.6)], .06); fuge([(-1.35, 1.3), (-.85, 1.3), (-.85, 1.75), (-1.35, 1.75)], .06); fuge([(-2.4, 3.25), (-.3, 3.2), (-.3, 3.62), (-2.4, 3.62)], .1); fuge([(.0, 3.2), (1.9, 3.2), (1.9, 3.6), (0, 3.66)], .1)
    for i in range(7): d[1].line([P(2.3 + i * .13, 3.15), P(2.36 + i * .13, 3.52)], fill=255, width=10)
    for y in (-4.42, -1.62, -.52, 1.08, 2.58, 3.58, 4.68, 5.88, 7.18, 8.48): niet((y, .5), (y, 3.2), 34)
    for z in (1.19, 2.62): niet((-4.8, z), (3.1, z), 90)
    niet((9.0, 2.9), (10.2, 5.0), 24); niet((9.7, 2.8), (10.8, 4.9), 24); a = [np.asarray(i.resize((W_, H_), Image.LANCZOS), np.float32) / 255 for i in im]; return np.stack(a, 2)
def _lack(mini):
    m = bpy.data.materials.new(PRE + 'lack'); nt, b = nodes(m); L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); ob = tc.outputs['Object']; q = xyz_(nt, ob); co = N.new('ShaderNodeCombineXYZ'); L.new(re_(nt, 'DIVIDE', re_(nt, 'SUBTRACT', q[1], Y0), Y1 - Y0), co.inputs[0]); L.new(re_(nt, 'DIVIDE', re_(nt, 'SUBTRACT', q[2], Z0), Z1 - Z0), co.inputs[1])
    t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(_risse(), PRE + 'riss', 'Non-Color'); t.extension = 'EXTEND'; L.new(co.outputs[0], t.inputs[0]); s = N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0], s.inputs[0]); gl, fu, ni = s.outputs
    ax = re_(nt, 'ABSOLUTE', q[0]); pf = _bereich(nt, ax, .07, .045); vorn = _bereich(nt, q[1], -5.2, -5.3); pf = re_(nt, 'MULTIPLY', pf, vorn); gl = re_(nt, 'MULTIPLY', gl, re_(nt, 'SUBTRACT', 1., pf)); gl = re_(nt, 'MULTIPLY', gl, _bereich(nt, ax, .02, .021, 1., 1.)); g = _bereich(nt, gl, .4, .6)
    seite = re_(nt, 'MULTIPLY', _bereich(nt, ax, .22, .40), _bereich(nt, q[2], 5.5, 5.4)); fu = re_(nt, 'MULTIPLY', fu, re_(nt, 'MAXIMUM', seite, _bereich(nt, q[1], 8., 8.4)))
    c = _misch(nt, _rau(nt, ob, .55, 5, .3, .7), '#343d42', '#252c30'); c = _misch(nt, _rau(nt, _map(nt, (1.2, 5., 1.2)), 1., 6, .58, .78, 0, .55), c, '#4b5457'); c = _misch(nt, re_(nt, 'MULTIPLY', _bereich(nt, q[1], 1.6, 4.5), _rau(nt, _map(nt, (2.4, .5, 2.4)), 1., 5, .35, .7, .1, .75)), c, '#15181a'); c = _mal(nt, c, re_(nt, 'SUBTRACT', 1., re_(nt, 'MULTIPLY', fu, .72))); L.new(_misch(nt, g, c, '#04070a'), b.inputs['Base Color'])
    L.new(re_(nt, 'ADD', re_(nt, 'MULTIPLY', re_(nt, 'SUBTRACT', 1., g), _rau(nt, ob, 1.6, 4, .3, .7, .36, .58)), re_(nt, 'MULTIPLY', g, .05)), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .55
    h = re_(nt, 'SUBTRACT', re_(nt, 'MULTIPLY', ni, .35), re_(nt, 'MULTIPLY', fu, 1.)); L.new(_bump(nt, h, .7, .0011, _bump(nt, _rau(nt, ob, .9, 2, .2, .8), .10, .003)), b.inputs['Normal'])
    k = re_(nt, 'MULTIPLY', g, re_(nt, 'MULTIPLY', _bereich(nt, q[2], 2.5, 1.55), _bereich(nt, q[1], -4.9, -5.1))); k2 = re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', g, _bereich(nt, q[1], -4.6, -4.5)), 1.); e = N.new('ShaderNodeVectorMath'); e.operation = 'ADD'; r1 = _mal(nt, _rgb(nt, '#7fd8c8'), re_(nt, 'MULTIPLY', k, .030)); r2 = _mal(nt, _rgb(nt, '#ffb070'), re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', k2, _bereich(nt, q[2], 2.5, 1.5, .3, 1.)), .012)); L.new(r1, e.inputs[0]); L.new(r2, e.inputs[1])
    L.new(e.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; m.cycles.emission_sampling = 'NONE'; mini.glut(m); return m
def _rgb(nt, h): r = nt.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value = srgb(h); return r.outputs[0]
def _tragfl(N, R0, R1, m, k=6, n=11, hoch=False):
    """Fläche zwischen zwei Profilen (mitte (3), Tiefe, Dicke); hoch: Seitenflosse"""
    def prof(p, t, d):
        U = (1 - np.cos(np.linspace(0, math.pi, n))) / 2; D = d * 2.96 * (.2969 * np.sqrt(U) - .126 * U - .3516 * U ** 2 + .2843 * U ** 3 - .1036 * U ** 4); O = [(u, v) for u, v in zip(U, D)] + [(u, -v) for u, v in zip(U[::-1][1:-1], D[::-1][1:-1])]
        return [((p[0] + v, p[1] + u * t, p[2]) if hoch else (p[0], p[1] + u * t, p[2] + v)) for u, v in O]
    ringe(N, [prof([lerp(a, b, q) for a, b in zip(R0[0], R1[0])], lerp(R0[1], R1[1], q), lerp(R0[2], R1[2], q)) for q in np.linspace(0, 1, k)], m)
def hubschrauber(mini):
    lack = _lack(mini); dk = M(PRE + 'dunkel', '#0b0d0f', .7); gum = M(PRE + 'gummi', '#101113', .85); met = M(PRE + 'metall', '#5b6266', .38, metal=.8); lk2 = M(PRE + 'lack2', '#2a3135', .5); glas = M(PRE + 'optik', '#06080c', .06, coat=1.); aus = mini.glut(leucht(PRE + 'abgas', '#ff6a2a', .5))
    N = Netz(PRE + 'heli'); YR = [VORN - NASE * math.sin(a) for a in np.linspace(1.545, .08, 24)] + list(np.linspace(VORN, 4., 26)) + list(np.linspace(4.4, 10.4, 16)); ringe(N, [_ring(y) for y in YR], lack)
    # Aufbau mit Getriebe, Triebwerke mit Einlauf und Abgasrohr
    hw = Pc([-4.1, -3.4, -2.2, -.5, 1.5, 3.2, 4.6, 5.6], [.12, .52, .74, .80, .80, .68, .42, .12]); ho = Pc([-4.1, -3.4, -2.2, -.5, 1.5, 3.2, 4.6, 5.6], [3.02, 3.34, 3.72, 3.92, 3.90, 3.62, 3.22, 2.92])
    def hr(y, n=36): w, o = hw(y), ho(y); return [(w * abs(math.sin(a)) ** .75 * (1 if math.sin(a) >= 0 else -1), y, 2.7 + (o - 2.7 if math.cos(a) >= 0 else .15) * abs(math.cos(a)) ** .75 * (1 if math.cos(a) >= 0 else -1)) for a in (TAU * i / n for i in range(n))]
    ringe(N, [hr(y) for y in np.linspace(-4.1, 5.6, 30)], lack)
    for s in (1, -1):
        el = lambda y, rx, rz, x=1.14, z=3.40, n=28: [(s * x + rx * math.cos(TAU * i / n), y, z + rz * math.sin(TAU * i / n)) for i in range(n)]
        ringe(N, [el(-2.55, .27, .27), el(-2.95, .30, .30), el(-3.02, .345, .345), el(-2.95, .40, .40), el(-2.6, .445, .44), el(-1.6, .475, .46), el(0, .475, .46), el(1.1, .44, .43), el(1.9, .34, .34)], lack, (True, False)); N.add(el(-2.56, .268, .268), [tuple(range(28))], dk); N.dreh([(0, -.30), (.07, -.24), (.11, -.1), (.12, 0)], (s * 1.14, -2.58, 3.40), met, 18, (0, 1, 0))
        P = [(s * 1.14, 1.75, 3.40), (s * 1.18, 2.2, 3.41), (s * 1.30, 2.6, 3.45), (s * 1.50, 2.95, 3.50)]; N.zug(P, [.33, .335, .32, .315], dk, 20, kappe=False); N.zyl(tuple(Vector(P[2])), tuple(Vector(P[3]) - Vector((s * .05, .09, .01))), .27, aus, 20); N.box((.34, 3.2, .16), (s * .84, -.8, 3.30), lk2, .05)
        # Seitentank mit Fahrwerk
        def sp(y): t = (y - 1.2) / 2.6; q = max(0., 1 - abs(t) ** 2.6) ** (1 / 2.2); return [(s * 1.50 + (.12 + .44 * q) * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), y, .93 + (.05 + .44 * q) * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in (TAU * i / 28 for i in range(28))]
        ringe(N, [sp(y) for y in 1.2 + 2.6 * np.sin(np.linspace(-1.5, 1.5, 20))], lack); N.zyl((s * 1.62, 2.2, .62), (s * 1.66, 2.35, .06), .075, met, 12); N.zyl((s * 1.52, 2.35, .04), (s * 1.84, 2.35, .04), .43, gum, 30); N.zyl((s * 1.50, 2.35, .04), (s * 1.86, 2.35, .04), .20, met, 20); N.zyl((s * .10, -5.45, .12), (s * .27, -5.45, .12), .29, gum, 26); N.zyl((s * .09, -5.45, .12), (s * .28, -5.45, .12), .14, met, 18)
        _tragfl(N, ((s * .2, 8.55, 2.62), 1.35, .20), ((s * 2.35, 9.05, 2.70), .85, .11), lack); N.box((.03, .62, .10), (s * 1.232, -4.52, 1.5), met, .012); N.box((.06, 1.9, .05), (s * 1.24, -3.05, .60), met, .02); N.zyl((s * 1.0, -6.2, 2.62), (s * 1.16, -6.55, 2.60), .02, dk, 8); N.box((.05, .16, .26), (s * 1.17, -6.58, 2.52), dk, .02)
        for y in (-.9, 4.9): N.box((.02, .30, .20), (s * (_mass(y)[0] * .55), y, _mass(y)[2] - .06), dk, .008, (.2, 0, 0))
    N.zyl((0, -5.4, .55), (0, -5.45, .12), .07, met, 12); _tragfl(N, ((0, 8.35, 2.5), 2.35, .44), ((0, 10.05, 5.25), 1.10, .22), lack, 8, 13, True); N.box((.18, 1.0, .14), (0, 10.62, 5.28), lk2, .06); N.zyl((0, 9.3, 2.3), (0, 9.75, 1.45), .05, met, 10); N.dreh([(0, -.06), (.10, -.03), (.10, .03), (0, .06)], (0, 9.8, 1.42), gum, 16)
    # Betankungsrohr, Kamerakugel, Suchlicht, Antennen, Seilwinde
    N.zyl((-.86, -4.7, .92), (-.86, -8.2, .92), .115, lk2, 16, .10); N.zyl((-.86, -8.2, .92), (-.86, -10.1, .92), .075, met, 14, .07); N.dreh([(.07, 0), (.11, .06), (.11, .26), (.05, .42), (0, .43)], (-.86, -10.05, .92), dk, 16, (0, -1, 0)); N.box((.30, .5, .22), (-.98, -4.9, .92), lk2, .08)
    N.dreh([(0, -.27), (.12, -.245), (.21, -.17), (.26, -.05), (.265, .05), (.22, .16), (.19, .22), (.19, .34)], (0, -6.75, .42), lk2, 26); N.zyl((-.05, -6.95, .40), (-.05, -7.03, .39), .10, glas, 18); N.zyl((.11, -6.94, .42), (.11, -7.00, .41), .06, glas, 14); N.zyl((.55, -5.75, .36), (.55, -5.98, .10), .20, dk, 24, .25); N.zyl((.55, -5.62, .62), (.55, -5.75, .36), .06, met, 10)
    for y, z in ((-3.9, 3.05), (5.9, 2.90), (7.3, 2.86)): N.box((.03, .26, .36), (0, y, z + .14), dk, .01, (.3, 0, 0))
    N.zug([(.42, 4.2, 2.98), (.36, 6.2, 3.06), (.20, 9.0, 3.05)], .012, dk, 5); N.box((.34, .75, .28), (1.18, -3.2, 3.02), lk2, .09); N.zyl((1.36, -3.2, 2.98), (1.36, -3.2, 2.70), .05, met, 10)
    # Mast und Rotorkopf (steht still, die Wurzeln der Blätter drehen mit der Scheibe)
    N.dreh([(.42, 3.72), (.34, 3.95), (.20, 4.05), (.17, 4.40)], (0, 0, 0), lk2, 28); N.dreh([(0, 4.98), (.16, 4.97), (.30, 4.88), (.36, 4.76), (.34, 4.70), (.20, 4.66), (.20, 4.40)], (0, 0, 0), met, 28); N.zyl((-.02, 10.55, 4.72), (.52, 10.55, 4.72), .10, met, 14)
    he = mini.an(link(bpy.data.objects.new(PRE + 'heli', ordnen(N.netz()))), bewegt=True)
    # Rotorscheibe: verwischte Blätter
    def scheibe(name, ri, ra, n, blaetter, hoch, dicht, farbe, glut):
        def f(nt):
            pass
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; NN, L = nt.nodes, nt.links; NN.clear(); o = NN.new('ShaderNodeOutputMaterial'); tc = NN.new('ShaderNodeTexCoord'); q = xyz_(nt, tc.outputs['Object']); r = re_(nt, 'SQRT', re_(nt, 'ADD', re_(nt, 'MULTIPLY', q[0], q[0]), re_(nt, 'MULTIPLY', q[1], q[1]))); w = re_(nt, 'ARCTAN2', q[1], q[0]); u = re_(nt, 'ABSOLUTE', re_(nt, 'SUBTRACT', re_(nt, 'FRACT', re_(nt, 'ADD', re_(nt, 'MULTIPLY', w, blaetter / TAU), 10.)), .5))
        v = _bereich(nt, u, .27, .0, 0., 1.); a = re_(nt, 'MULTIPLY_ADD', v, dicht * .62, dicht * .38); a = re_(nt, 'MULTIPLY', a, _bereich(nt, r, ra, ra * .30, .55, 1.25)); a = re_(nt, 'MULTIPLY', a, _bereich(nt, r, ra, ra * .985)); a = re_(nt, 'MULTIPLY', a, _bereich(nt, r, ri, ri * 1.6)); sp = re_(nt, 'MULTIPLY', _bereich(nt, r, ra * .90, ra * .93), v); a = re_(nt, 'MINIMUM', re_(nt, 'MULTIPLY_ADD', sp, dicht * .45, a), .95)
        t = NN.new('ShaderNodeBsdfTransparent'); d = NN.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = srgb(farbe); e = NN.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(farbe); e.inputs['Strength'].default_value = glut; ad = NN.new('ShaderNodeAddShader'); L.new(d.outputs[0], ad.inputs[0]); L.new(e.outputs[0], ad.inputs[1]); mx = NN.new('ShaderNodeMixShader'); L.new(a, mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; mini.glut(m)
        S = Netz(name); S.dreh([(ri + (ra - ri) * k / 10, hoch * (ri + (ra - ri) * k / 10) ** 1.0) for k in range(11)], (0, 0, 0), m, n)
        if ri > .5:
            for i in range(blaetter): S.X = Matrix.Rotation(TAU * i / blaetter + TAU / blaetter / 2, 4, 'Z'); S.box((1.0, .20, .12), (.72, 0, .02), met, .03)
        o = link(bpy.data.objects.new(name, S.netz())); o.visible_shadow = False; o.visible_diffuse = False; return o
    ro = mini.an(scheibe(PRE + 'rotor', .9, 8.9, 128, 6, .055, .46, '#7f93ac', .09), bewegt=True, eltern=he); ro.location = (0, 0, 4.72); hr_ = mini.an(scheibe(PRE + 'heckrotor', .15, 1.75, 64, 4, .0, .50, '#7f93ac', .09), bewegt=True, eltern=he); hr_.location = (.55, 10.55, 4.72); hr_.rotation_mode = 'XYZ'; hr_.rotation_euler = (0, math.pi / 2, 0)
    return he, ro, hr_

# ---------- Häuser ----------
ZIEG = ['#a35f47', '#95523c', '#ab6c52', '#8a5342', '#ad7359']; PUTZ = ['#c9b795', '#8ea6a2', '#c08d68', '#98a585', '#cda963', '#ab6d58', '#7d93ab', '#d3cbb8', '#b9776a']; WARM = [(1., .56, .20), (1., .66, .32), (1., .50, .15), (1., .74, .44), (.98, .84, .62), (.70, .86, 1.)]; WP = [.26, .26, .16, .16, .11, .05]
def ziegelwand(nt, c, uv, ob):
    q = nt.nodes.new('ShaderNodeTexBrick'); q.offset = .5; [setattr(q.inputs[n], 'default_value', v) for n, v in (('Scale', 1.), ('Brick Width', .0034), ('Row Height', .0021), ('Mortar Size', .00022), ('Mortar Smooth', .2), ('Color1', (1, 1, 1, 1)), ('Color2', (.70, .66, .62, 1)), ('Mortar', (.62, .60, .56, 1)))]; nt.links.new(uv, q.inputs['Vector'])
    m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; nt.links.new(c, m.inputs[0]); nt.links.new(q.outputs['Color'], m.inputs[1]); k = _mal(nt, m.outputs[0], _rau(nt, ob, 60, 5, .3, .72, .66, 1.18)); k = _misch(nt, _rau(nt, ob, 95, 4, .60, .70, 0, .55), k, '#8f867a'); return k, re_(nt, 'SUBTRACT', 1., q.outputs['Fac'])
def putzwand(nt, c, uv, ob):
    k = _mal(nt, c, _rau(nt, ob, 45, 6, .3, .72, .70, 1.12)); k = _mal(nt, k, _rau(nt, _map(nt, (260, 260, 24)), 1., 4, .40, .74, 1.04, .62)); f = _rau(nt, ob, 120, 5, .62, .67, 0, 1.); return _misch(nt, f, k, '#8a5a45'), re_(nt, 'SUBTRACT', _rau(nt, ob, 900, 3, .3, .7), f)
def betonmuster(nt, c, uv, ob): return _mal(nt, c, _rau(nt, ob, 90, 6, .3, .72, .62, 1.14)), _rau(nt, ob, 700, 4, .3, .7)
def wellblech(nt, c, uv, ob):
    w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.wave_profile = 'SIN'; w.inputs['Scale'].default_value = 105; w.inputs['Distortion'].default_value = 0; nt.links.new(uv, w.inputs[0]); r = _rau(nt, ob, 70, 6, .46, .66); k = _misch(nt, r, c, '#6b3a22'); return _mal(nt, _mal(nt, k, _rau(nt, ob, 260, 3, .3, .7, .8, 1.12)), re_(nt, 'MULTIPLY_ADD', w.outputs['Color'], .35, .72)), w.outputs['Color']
def haus(S, R, r, B_, b, d, n, g, vorn=1.):
    """ein gewachsenes Haus: x −b/2 … b/2, Front y = 0 nach −y, Tiefe d, n Geschosse zu g; B_ = Baustoffe. Gibt Fensterorte (örtlich) zurück."""
    S.auf(); F_ = []; zz = 0.; w0 = r.random() < .50; cz = r.choice(ZIEG); cp = r.choice(PUTZ); be = '#8f8b84'; S.kasten((b + .001, d + .001, .06), (0, d / 2, -.0302), B_['beton'], '#77736c')
    for e in range(n):
        zi = w0 if e == 0 else (r.random() < .58); m_, c_ = (B_['ziegel'], cz) if zi else (B_['putz'], cp); vor = .0024 if e and r.random() < .35 else 0.
        def off(l, seite):
            O = []; k = max(1, round(l / (.0165 if seite else .0145)))
            for i in range(k):
                if r.random() < (.55 if seite else .12): continue
                x = l * (i + .5) / k + r.uniform(-.0015, .0015); tuer = not seite and e == 0 and i == k // 2; bw = .0052 if tuer else r.uniform(.0052, .0076); z0, z1 = (0.0002, g * .74) if tuer else (g * r.uniform(.33, .42), g * .78); an = r.random() < (.44 if vorn > .8 else .56)
                c = np.array(WARM[r.choice(6, p=WP)]) * min(1.6, .62 * math.exp(r.normal() * .62)) if an else np.array((.010, .013, .020)); O.append((x - bw / 2, x + bw / 2, z0, z1, B_['fenster'], c, .0014)); F_.append((x - l / 2, zz + (z0 + z1) / 2, seite, an, c, bw, z1 - z0))
            return O
        S.wand(b, g, off(b, 0), m_, c_, (-b / 2, -vor, zz), 0., .016, m_laib=B_['beton'], c_laib='#6f6a62'); S.wand(d + vor, g, off(d, 1), m_, c_, (b / 2, -vor, zz), math.pi / 2, .02, m_laib=B_['beton'], c_laib='#6f6a62'); S.wand(d + vor, g, off(d, -1), m_, c_, (-b / 2, d, zz), -math.pi / 2, .02, m_laib=B_['beton'], c_laib='#6f6a62'); S.wand(b, g, [], m_, c_, (b / 2, d, zz), math.pi, .04)
        S.kasten((b + .0022, d + vor + .0022, .0019), (0, (d - vor) / 2, zz + g - .0009), B_['beton'], be, unten=True)
        if zi:
            for x in (-b / 2, b / 2): S.kasten((.0021, .0021, g), (x * .985, -vor + .0004, zz + g / 2), B_['beton'], be)
        for x, z, se, an, c, bw, bh in F_[-8:]:
            if se or z < zz: continue
            z -= 0.; S.kasten((.0004, .0004, bh), (x, -vor + .0002, z), B_['dunkel'], '#2a2724'); S.kasten((bw, .0004, .0004), (x, -vor + .0002, z + bh * .16), B_['dunkel'], '#2a2724')
            if bh < g * .6: S.kasten((bw + .0016, .0016, .0007), (x, -vor - .0006, z - bh / 2 - .0004), B_['beton'], be)
            if r.random() < .30 and bh < g * .6: [S.kasten((.00032, .00032, bh), (x - bw / 2 + bw * i / 4, -vor - .0009, z), B_['dunkel'], '#1d1b1a') for i in range(5)]
        if e and r.random() < .30:   # Balkon
            q = b * r.uniform(.5, .95); S.kasten((q, .0068, .0012), (0, -vor - .0034, zz + .0002), B_['beton'], be, unten=True); [S.kasten((.00035, .00035, .0072), (-q / 2 + .0005 + (q - .001) * i / 11, -vor - .0064, zz + .0044), B_['dunkel'], '#3a3632') for i in range(12)]; S.kasten((q, .0006, .0005), (0, -vor - .0064, zz + .0081), B_['dunkel'], '#3a3632')
        zz += g
    art = r.random()
    if art < .52:   # Wellblechdach, schräg
        t = r.uniform(.06, .16) * (1 if r.random() < .5 else -1); c = r.choice(['#8f979b', '#7a8184', '#9a8f86', '#6f7f8a', '#84746a']); S.kasten((b + .006, d + .008, .0009), (0, d / 2 - .001, zz + abs(t) * d / 2 + .0021), B_['blech'], c, unten=True, rx=t)
        for k in range(r.integers(2, 6)): y = r.uniform(.15, .85) * d; S.kasten((.0026, .0020, .0014), (r.uniform(-.4, .4) * b, y, zz + abs(t) * d / 2 + .0036 + t * (y - d / 2 + .001)), B_['beton'], '#8a8176', r.uniform(0, 3))
        hoch = zz + abs(t) * d / 2 + .004
        for y, hh in ((d * .02, max(0., abs(t) * d / 2 - t * d * .48)), (d * .98, max(0., abs(t) * d / 2 + t * d * .48))):
            if hh > .001: S.kasten((b, .0012, hh + .0008), (0, y, zz + hh / 2), B_['beton'], '#7b6a5c')
        for x in (-b / 2 + .0008, b / 2 - .0008): u = abs(t) * d / 2; S.quads([[(x, 0, zz - .001), (x, d, zz - .001), (x, d, zz + u + t * d / 2 + .0012), (x, 0, zz + u - t * d / 2 + .0012)]], B_['ziegel'], cz)
    else:           # Flachdach mit Brüstung, Eisen, Wäsche
        hb = r.uniform(.003, .006)
        for sz, p in (((b, .0015, hb), (0, .0008, zz + hb / 2)), ((b, .0015, hb), (0, d - .0008, zz + hb / 2)), ((.0015, d - .003, hb), (-b / 2 + .0008, d / 2, zz + hb / 2)), ((.0015, d - .003, hb), (b / 2 - .0008, d / 2, zz + hb / 2))): S.kasten(sz, p, B_['ziegel'] if r.random() < .5 else B_['putz'], cz)
        for x in (-1, 1):
            for y in (.0015, d - .0015): [S.kasten((.0003, .0003, r.uniform(.006, .011)), (x * (b / 2 - .0015) + u, y + v, zz + hb + .003), B_['dunkel'], '#4a3326') for u, v in ((-.0005, -.0005), (.0005, .0004), (.0004, -.0005))]
        if r.random() < .5:
            z = zz + hb + .0095; [S.kasten((.0005, .0005, hb + .010), (x * b * .42, d * .55, zz + (hb + .010) / 2), B_['dunkel'], '#4a4038') for x in (-1, 1)]; S.kasten((b * .84, .00025, .00025), (0, d * .55, z), B_['dunkel'], '#777'); x = -b * .38
            while x < b * .34: w = r.uniform(.003, .0065); h_ = r.uniform(.004, .0075); S.quads([[(x, d * .55, z - h_), (x + w, d * .55 + .0006, z - h_), (x + w, d * .55, z), (x, d * .55, z)]], B_['putz'], r.choice(['#d8d4cc', '#a8493f', '#4d6f96', '#c9a24a', '#e2ded6', '#56796a'])); x += w + r.uniform(.0006, .002)
        if r.random() < .3: q = r.uniform(.35, .55); S.kasten((b * q, d * .5, g * .8), (b * (.5 - q / 2) * r.choice([-1, 1]) * .9, d * .7, zz + g * .4), B_['ziegel'], cz)
        hoch = zz + .001
    return F_, hoch, art

def bau():
    m = Mini(1); r = np.random.default_rng(20260103)
    # ---------- Himmel ----------
    sky = verlauf_mat(PRE + 'himmel', [(0, '#2a4a7c'), (.40, '#34609e'), (.50, '#27508f'), (.64, '#143064'), (.80, '#0a1a42'), (1, '#060e2a')], .62); nt = sky.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links; alt = b.inputs['Emission Color'].links[0].from_socket; tc = nt.nodes.new('ShaderNodeTexCoord'); q = xyz_(nt, tc.outputs['Object'])
    wo = re_(nt, 'MULTIPLY', _rau(nt, _map(nt, (2.0, 2.0, 7.)), 1., 7, .44, .74, 0, 1., .4), _bereich(nt, q[2], .48, .66)); c = _misch(nt, re_(nt, 'MULTIPLY', wo, .50), alt, '#3f5f92'); dun = re_(nt, 'MULTIPLY', _bereich(nt, q[2], .74, .38), _bereich(nt, re_(nt, 'ABSOLUTE', re_(nt, 'SUBTRACT', q[0], .10)), .62, .0, .25, 1.)); c = _misch(nt, re_(nt, 'MULTIPLY', dun, .62), c, '#6d7f9d')
    v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 34; L.new(tc.outputs['Object'], v.inputs['Vector']); h = nt.nodes.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], h.inputs[0]); st = re_(nt, 'MULTIPLY', re_(nt, 'MULTIPLY', _bereich(nt, v.outputs['Distance'], .050, .012), _bereich(nt, h.outputs[0], .55, 1.)), re_(nt, 'MULTIPLY', _bereich(nt, q[2], .62, .85), re_(nt, 'SUBTRACT', 1., wo))); c = _misch(nt, re_(nt, 'MULTIPLY', st, .75), c, '#dfe8ff'); L.new(c, b.inputs['Emission Color']); pass
    b.inputs['Base Color'].links[0].from_socket and L.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0.; huelle(m, sky, M(PRE + 'boden', '#0d1118', .9))
    # ---------- Baustoffe ----------
    NA = Nacht(m, PRE, (.42, 1.12, .62, '#243f6c', .62)); B_ = {'ziegel': NA('ziegel', None, .9, 0, ziegelwand, bump=(.8, .0005)), 'putz': NA('putz', None, .88, 0, putzwand, bump=(.5, .0004)), 'beton': NA('beton', None, .9, 0, betonmuster, bump=(.5, .0003)), 'blech': NA('blech', None, .42, .55, wellblech, bump=(.8, .0008), spec=.5), 'dunkel': NA('dunkel', None, .7), 'fenster': NA.fenster('fenster', 3.4)}
    # ---------- Hang ----------
    nx, ny = 130, 126; X, Y = np.meshgrid(np.linspace(-.4995, .4995, nx), np.linspace(.0, 1.02, ny)); Z = gelaende(X, Y); V = np.stack([X, Y, Z], -1).reshape(-1, 3); ix = np.arange(nx * ny).reshape(ny, nx); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    def erde(nt, c, uv, ob): k = _misch(nt, _rau(nt, ob, 14, 6, .42, .60), '#4a3b2c', '#2c3322'); return _mal(nt, k, _rau(nt, ob, 130, 5, .3, .7, .6, 1.25)), _rau(nt, ob, 240, 6, .3, .7)
    me = bpy.data.meshes.new(PRE + 'hang'); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(NA('erde', '#3d3a2c', .95, 0, erde, bump=(.9, .0025))); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); hang = m.an(link(bpy.data.objects.new(PRE + 'hang', me)))
    # ---------- Avenue ----------
    S = Feld(PRE + 'viertel'); S.zmin = .001; R = Netz(PRE + 'rund'); LA = []; HO = []; T_ = np.gradient(_ST, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; NO_ = np.stack([-T_[:, 1], T_[:, 0]], 1); sz = _strz(_SL) + .0022
    def asphalt_(nt, c, uv, ob): return _mal(nt, c, _rau(nt, ob, 60, 5, .3, .7, .7, 1.25)), _rau(nt, ob, 900, 3, .3, .7)
    asp = NA('asphalt', None, .38, 0, asphalt_, bump=(.3, .0003), spec=.6); gew = NA('gehweg', None, .8, 0, betonmuster)
    def band(a, e, dz, mt, c): A = np.concatenate([_ST + NO_ * a, (sz + dz)[:, None]], 1); E_ = np.concatenate([_ST + NO_ * e, (sz + dz)[:, None]], 1); S.quads(np.stack([A[:-1], E_[:-1], E_[1:], A[1:]], 1)[:, ::-1], mt, c)
    band(-.0135, .0135, 0, asp, '#26282b'); band(-.0195, -.0135, .0012, gew, '#7d7a74'); band(.0135, .0195, .0012, gew, '#7d7a74'); band(-.0003, .0003, .0004, B_['beton'], '#b9a24a')
    for s_ in (-1, 1): A = np.concatenate([_ST + NO_ * s_ * .0135, (sz)[:, None]], 1); E_ = A.copy(); E_[:, 2] += .0012; Q_ = np.stack([A[:-1], A[1:], E_[1:], E_[:-1]], 1); S.quads(Q_ if s_ < 0 else Q_[:, ::-1], gew, '#7d7a74')
    def laterne(x, y, z, h, arm, f, k, reich, hof=.016):
        R.zyl((x, y, z - .002), (x, y, z + h), .00055, B_['dunkel_r'], 6, .00038); q = Vector((arm[0], arm[1], 0)); e = Vector((x, y, z + h)) + q; R.zyl((x, y, z + h), tuple(e + Vector((0, 0, .0010))), .00032, B_['dunkel_r'], 5); S.kasten((.0030, .0018, .0007), (e.x, e.y, e.z + .0010), B_['dunkel'], '#3a3d40', math.atan2(arm[1], arm[0])); S.kasten((.0024, .0014, .0005), (e.x, e.y, e.z + .0003), lampe_, np.array(f) * 5., math.atan2(arm[1], arm[0]), unten=True); LA.append(((e.x, e.y, e.z - .0006), f, k, reich)); HO.append(((e.x, e.y - .0014, e.z), f, hof, .55))
    B_['dunkel_r'] = NA('dunkelr', '#26282a', .6); lampe_ = NA.fenster('birne', 3.4); NATR = (1., .50, .14); LED = (.86, .93, 1.)
    for i in range(6, 150, 9): x, y = _ST[i] + NO_[i] * .0165 * (1 if (i // 9) % 2 else -1); a = -NO_[i] * .0075 * (1 if (i // 9) % 2 else -1); laterne(x, y, sz[i], .026 * lerp(1.1, .75, y), a, NATR, 3.0, .095)
    # ---------- Häuser in Zeilen den Hang hinauf ----------
    zeile = 0; y = .055; H_ = []
    while y < .965:
        k = lerp(1.22, .66, sgl(.05, .95, y)); g = .0200 * k; x = -.492; naechste = []
        while x < .488:
            b_ = r.uniform(.026, .046) * k; d_ = r.uniform(.026, .034) * k; xm = x + b_ / 2; yy = y + .012 * math.sin(xm * 9 + zeile * .8) + .006 * math.sin(xm * 23 + zeile); luecke = .0022 * k
            if xm + b_ / 2 > .494: break
            ab, _ = _abstand(np.array([xm - b_ / 2, xm, xm + b_ / 2, xm]), np.array([yy, yy, yy, yy + d_])); turmzone = yy > .70 and -.10 < xm < .50 and gelaende(xm, yy) < .235; hz = float(gelaende(xm, yy))
            if ab.min() > .0225 and not turmzone and r.random() > .035:
                n = int(r.choice([1, 2, 3, 4], p=[.22, .42, .28, .08])); n = min(n, 2) if y < .16 else n; rz = -math.atan(.108 * math.cos(xm * 9 + zeile * .8)) * -.55 + r.normal() * .02; ecken = gelaende(np.array([xm - b_ / 2, xm + b_ / 2, xm]), np.array([yy, yy, yy + .004])); z = float(max(hz, ecken.min() + .002)); F_, hoch, art = haus(S, R, r, B_, b_ / k, d_ / k, n, .0200, k); S.setz((xm, yy, z), rz, k); c, s_ = math.cos(rz), math.sin(rz)
                for fx, fz, se, an, col, bw, bh in F_:
                    if an and se == 0 and r.random() < .55: LA.append(((xm + (fx * c + .007 * s_) * k, yy + (fx * s_ - .007 * c) * k, z + fz * k), col, .55, .045 * k))
                H_.append((xm, yy, z, b_, d_, z + hoch * k, art, k, rz))
                if r.random() < .5:   # Wassertank
                    u, w = r.uniform(-.25, .25) * b_, d_ * r.uniform(.55, .8); X0, Y0_ = xm + u * c - w * s_, yy + u * s_ + w * c; q = r.uniform(.0030, .0042) * k; zt = z + hoch * k; tm = B_t(NA, r); R.dreh([(0, .0002), (q, .0002), (q, q * .6), (q * 1.03, q * .62), (q * 1.03, q * .72), (q, q * .74), (q, q * 1.35), (q * .93, q * 1.55), (q * .45, q * 1.78), (q * .42, q * 1.9), (0, q * 1.93)], (X0, Y0_, zt + (.0020 * k if art >= .52 else .0012 * k)), tm, 18)
                    if art < .52: [S.kasten((.0008 * k, .0008 * k, .004 * k), (X0 + q * .6 * e, Y0_ + q * .6 * f, zt - .0010 * k), B_['dunkel'], '#555') for e in (-1, 1) for f in (-1, 1)]
                if r.random() < .30: u = r.uniform(-.35, .35) * b_; X0, Y0_ = xm + u * c, yy + .004 * k; zt = z + hoch * k; R.zyl((X0, Y0_, zt - .002 * k), (X0, Y0_, zt + .004 * k), .0003 * k, B_['dunkel_r'], 5); R.dreh([(0, 0), (.0016 * k, .0002 * k), (.0030 * k, .0010 * k), (.0031 * k, .0011 * k), (.0016 * k, .0004 * k), (0, .0002 * k)], (X0, Y0_, zt + .0045 * k), NA('schuessel', '#a9adb0', .5), 16, (-.45, -.6, .66))
            elif ab.min() > .024 and not turmzone: naechste.append((xm, yy + d_ * .4, hz))
            x += b_ + luecke + (r.uniform(.006, .012) if r.random() < .16 else 0.)
        for xm in np.arange(-.46 + .05 * r.random(), .48, .088):
            yy = y - .0085 * k; ab, _ = _abstand(np.array([xm]), np.array([yy]))
            if ab[0] < .03 or (yy > .69 and xm > -.12) or yy < .03: continue
            z = float(gelaende(xm, yy)); laterne(xm, yy, z, .024 * k * r.uniform(.9, 1.25), (0, .004 * k * r.choice([-1, 1])), NATR if r.random() < .78 else LED, 2.6, .098 * k, .014 * k)
        for p in naechste: busch(S, NA, r, p, .012 * k)
        y += lerp(.0505, .0305, sgl(.05, .95, y)); zeile += 1
    # ---------- Hochhäuser ----------
    gl = NA.fenster('hochglas', 2.6)
    for x, y, b_, d_, h_, art, rz in [(-.035, .93, .060, .045, .245, 0, .12), (.045, .985, .052, .05, .335, 1, -.1), (.155, .93, .046, .046, .385, 2, .35), (.218, .955, .046, .046, .365, 2, .35), (.30, .90, .075, .042, .235, 0, -.12), (.365, .985, .05, .05, .30, 1, .2), (.425, .87, .07, .045, .215, 0, -.2), (.235, .845, .06, .04, .150, 0, .05), (.03, .845, .055, .04, .135, 0, .1), (-.115, .985, .05, .045, .30, 1, -.08), (.345, .80, .062, .04, .125, 0, -.1)]:
        z0 = .085; turm(S, B_, gl, r, x, y, z0, b_, d_, h_, art, rz)
        if h_ > .29: HO.append(((x, y - .02, z0 + h_ + .022), (1., .10, .05), .010, .9)); R.zyl((x, y + d_ * .3, z0 + h_), (x, y + d_ * .3, z0 + h_ + .022), .0007, B_['dunkel_r'], 6, .0003)
    # ferne Lichter im Tal und am Bergfuß
    P = []; C_ = []
    for i in range(1500):
        x = r.uniform(-.17, .485); y, z = (r.uniform(.72, .965), .088 + .014 * r.random()) if i % 5 < 4 else ((yb := .966 + .016 * r.random() ** 1.7), float(berg(x, yb)) + .0015); s_ = r.uniform(.0005, .0011) * (1 if z < .11 else .8); P.append([(x - s_, y - .001, z), (x + s_, y - .001, z), (x + s_, y - .001, z + 1.7 * s_), (x - s_, y - .001, z + 1.7 * s_)]); C_.append(np.array(WARM[r.choice(6, p=WP)]) * r.uniform(.25, 1.5))
    P = np.array(P); [S.quads(P[i:i + 1], gl, C_[i], [[(.5, .8)] * 4]) for i in range(len(P))]
    # Leitungen quer über die Gassen
    for i in range(46):
        a = H_[r.integers(len(H_))]; K = [q for q in H_ if q is not a and .05 < math.hypot(q[0] - a[0], q[1] - a[1]) < .11]
        if not K: continue
        e = K[r.integers(len(K))]; p, q = Vector((a[0], a[1] + .002, a[5] + .002)), Vector((e[0], e[1] + .002, e[5] + .002)); R.zug([tuple(p.lerp(q, t) - Vector((0, 0, .008 * 4 * t * (1 - t)))) for t in np.linspace(0, 1, 9)], .00022, B_['dunkel_r'], 4, kappe=False)
    vi = m.an(link(bpy.data.objects.new(PRE + 'viertel', S.netz()))); vi['quads'] = 1; ru = m.an(link(bpy.data.objects.new(PRE + 'rund', ordnen(R.netz()))))
    print('  m01 Strahlen', backen([vi, ru, hang], LA), 'Lampen', len(LA), 'Häuser', len(H_)); hoefe(m, PRE + 'hof', HO, 1.)
    # ---------- Bergzug ----------
    bx, by = 260, 80; X, Y = np.meshgrid(np.linspace(-.4995, .4995, bx), np.linspace(.965, 1.195, by)); Z = berg(X, Y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); ix = np.arange(bx * by).reshape(by, bx); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); NB = Nacht(m, PRE + 'b_', (.93, 1.0, .72, '#22406c', .56))
    def wald(nt, c, uv, ob): return _mal(nt, _misch(nt, _rau(nt, ob, 22, 6, .38, .66), '#141f22', '#232f30'), _rau(nt, ob, 60, 5, .3, .7, .7, 1.25)), _rau(nt, ob, 130, 8, .3, .7)
    me = bpy.data.meshes.new(PRE + 'berg'); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(NB('wald', '#1c2a25', .95, 0, wald, 0., (.45, .003))); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); m.an(link(bpy.data.objects.new(PRE + 'berg', me)))
    # ---------- Autos ----------
    AU = []; karos = [auto(m, PRE, f, i) for i, f in enumerate(('#7d8489', '#23303f', '#8c8478'))]
    for i in range(9): AU.append((m.an(link(bpy.data.objects.new(PRE + 'auto', karos[i % 3])), bewegt=True), i % 2, i / 9 + .03 * (i * 7 % 5), .030 + .004 * (i * 3 % 4)))
    # ---------- Hubschrauber, Scheinwerfer, Blinklichter ----------
    he, ro, hr_ = hubschrauber(m); GR = .0262; he.scale = (GR,) * 3
    kegel = m.an(strahl(m, PRE + 'kegel', .66, .0042, .098, '#d6e6ff', 1.75, 2.1, 1.15, .50, staub=.30), bewegt=True); spot = m.lampe((0, .4, .6), (0, .5, .1), .0035, 270., '#e2edff', art='SPOT', kegel=12.6, weich=.38); spot.rotation_mode = 'QUATERNION'; m.mov.append(spot); kopf = m.an(hof1(m, PRE + 'suchhof', (.84, .92, 1.), .040, 1.5), bewegt=True)
    L_ = {'heck': ((0, 10.62, 5.42), (1., 1., 1.), 1.31, .25), 'bauch': ((0, 1.0, .26), (1., .10, .05), 1.07, .8), 'links': ((-1.95, .4, 1.0), (1., .10, .04), 0, 0), 'rechts': ((1.95, .4, 1.0), (.1, 1., .45), 0, 0)}; BL = {}
    for n, (p, f, T0, t0) in L_.items():
        mt = m.glut(leucht(PRE + 'blink_' + n, '#%02x%02x%02x' % tuple(int(255 * v) for v in f), 6.)); kg = Netz(PRE + 'blink'); kg.dreh([(0, -.09), (.07, -.06), (.09, 0), (.07, .06), (0, .09)], p, mt, 12); m.an(kg.fertig(), eltern=he); BL[n] = (mt, m.an(hof1(m, PRE + 'hof_' + n, f, .030 if T0 else .013, 1.), bewegt=True), p, T0, t0)
    # ---------- Licht ----------
    m.lampe((-.40, .62, 1.20), (.05, .55, .30), .28, 52., '#9dbcff'); m.lampe((.30, .06, 1.20), (0, .55, .35), .45, 13., '#7fa0e4'); m.lampe((.46, .88, .80), (0, .45, .64), .16, 13., '#a9c6ff'); m.lampe((.02, .36, .33), (0, .47, .66), .30, 1.3, '#ffb77c').visible_glossy = False
    # ---------- Bewegung ----------
    def lage_(t): return Matrix.Translation((.012 + .013 * math.sin(t * .53) + .005 * math.sin(t * 1.31 + 1), .47 + .010 * math.sin(t * .37 + 2), .655 + .009 * math.sin(t * .71 + .5) + .003 * math.sin(t * 1.9))) @ Euler((.075 + .016 * math.sin(t * .61 + 1), .022 * math.sin(t * .47), -.93 + .055 * math.sin(t * .29))).to_matrix().to_4x4()
    def ziel(t): x = -.115 + .150 * math.sin(t * .42 - .5); y = .505 + .085 * math.sin(t * .27 + .4); return Vector((x, y, float(gelaende(x, y)) + .012))
    GS = _SL[-1]
    def bewegung(t):
        X_ = lage_(t); he.location = X_.to_translation(); he.rotation_euler = X_.to_euler(); ro.rotation_euler = (.03, .02, t * 9.4 % (TAU * 1000)); hr_.rotation_euler = (t * 13.1, math.pi / 2, 0) if False else (0, math.pi / 2, t * 13.1); XM = X_ @ Matrix.Scale(GR, 4)
        p = XM @ Vector((.55, -6.0, .07)); z = ziel(t); zielen(kegel, p, z - p); spot.location = p; spot.rotation_quaternion = (z - p).to_track_quat('-Z', 'Y'); kopf.location = p + Vector((0, -.004, 0))
        for n, (mt, ho, q, T0, t0) in BL.items():
            k = (.04 + puls(t, T0, t0, .055) + .8 * puls(t, T0, t0 + .19, .05) * (n == 'heck')) if T0 else .5; m.glut_setzen(mt, 26. * k if T0 else 5.); m.glut_setzen(ho.data.materials[0], 1.5 * k if T0 else .5); ho.location = XM @ Vector(q) + Vector((0, -.012, 0))
        for o, spur, s0, v in AU:
            u = ((s0 + t * v * (1 if spur else -1)) % 1.) * GS; i = float(np.interp(u, _SL, np.arange(len(_SL)))); a = int(min(i, len(_SL) - 2)); f = i - a; P0 = _ST[a] * (1 - f) + _ST[a + 1] * f; n0 = NO_[a] * (1 - f) + NO_[a + 1] * f; d0 = T_[a] * (1 - f) + T_[a + 1] * f; s_ = -1 if spur else 1; q = P0 + n0 * .0068 * s_; o.location = (q[0], q[1], float(np.interp(u, _SL, sz)) + .0004); w = math.atan2(d0[1], d0[0]) + (math.pi / 2 if spur else -math.pi / 2); o.rotation_euler = (0, 0, w); g = float(sgl(0, .05, u) * sgl(GS, GS - .06, u)); o.scale = (.0068 * lerp(1.05, .72, q[1]) * max(g, .001),) * 3
    m.bewegung = bewegung; kl = lambda t: max(-3., min(9., t))
    m.kam['nah'] = lambda t: ((-.030 + .007 * kl(t), -.80 + .018 * kl(t), .475), (.0, .60, .535), 43.5); m.kam['innen'] = lambda t: ((-.02, -.05, .52), (.0, .9, .52), 43.5); m.pose(0.); return m

def B_t(NA, r): i = int(r.integers(4)); return NA(f'tank{i}', ['#2d5f9c', '#14181d', '#3f77a8', '#8f8a80'][i], .45, spec=.5)
def hof1(mini, name, f, r_, k): S = hoefe(mini, name, [((0, 0, 0), f, r_, 1.)], k); return S
def busch(S, NA, r, p, g):
    m_ = NA('laub', None, .7); n = 150; d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d[:, 2] = np.abs(d[:, 2]); c = np.array(p) + d * g * (.45 + .55 * r.random((n, 1)) ** .5) * [1, 1, 1.1]; u = np.cross(d + r.normal(size=(n, 3)) * .6, r.normal(size=(n, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, d); s = g * r.uniform(.10, .20, (n, 1)); P = np.stack([c + u * s, c + v * s * .55, c - u * s, c - v * s * .55], 1)
    for i in range(0, n, 30): S.quads(P[i:i + 30], m_, np.array(lin('#3f5a2c')) * r.uniform(.5, 1.5))
def turm(S, B_, gl, r, x, y, z0, b, d, h, art, rz):
    """Hochhaus mit Fensterraster, Deckenkanten und Dachaufbau; art 0 Wohnblock mit Balkonen, 1 Büroturm mit Lisenen, 2 Betonturm"""
    S.auf(); g = .0098; n = int(h / g); c0 = ['#8f8a80', '#5d6670', '#97887a'][art]; S.kasten((b, d, h), (0, 0, h / 2), B_['beton'], c0)
    for rz_, l, t in ((0, b, d), (math.pi / 2, d, b), (-math.pi / 2, d, b)):
        k = max(3, round(l / [.0088, .0060, .0074][art])); i, j = np.meshgrid(np.arange(k), np.arange(n)); i, j = i.ravel(), j.ravel(); w = l / k; bw = w * [.66, .80, .60][art]; hw = g * [.55, .74, .52][art]; X = -l / 2 + (i + .5) * w; Z = (j + .30) * g; Y = np.full(len(X), -t / 2 - .0007); P = np.stack([np.stack([X - bw / 2, Y, Z], 1), np.stack([X + bw / 2, Y, Z], 1), np.stack([X + bw / 2, Y, Z + hw], 1), np.stack([X - bw / 2, Y, Z + hw], 1)], 1); q = math.cos(rz_), math.sin(rz_); P = np.stack([P[..., 0] * q[0] - P[..., 1] * q[1], P[..., 0] * q[1] + P[..., 1] * q[0], P[..., 2]], -1)
        an = r.random(len(X)) < [.46, .34, .42][art]
        if art == 1: an &= r.random(n)[j] < .75
        C = np.where(an[:, None], np.array(WARM)[r.choice(6, len(X), p=WP if art != 1 else [.10, .15, .05, .25, .30, .15])] * r.uniform(.35, 1.1, (len(X), 1)), np.array((.008, .012, .022))); g_ = S.g; U = np.broadcast_to(np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], float), (len(X), 4, 2)); g_[0].append(P); g_[1].append(U); g_[2].append(np.full(len(X), S.stoff(gl))); g_[3].append(C)
    if art != 1:
        for j in range(n + 1): S.kasten((b + (.0062 if art == 0 else .0024), d + .0032, .0011), (0, -.0008 if art == 0 else 0, j * g + .0006), B_['beton'], c0)
    if art == 0: [S.kasten((.0010, .0040, h), (-b / 2 + b * i / 4, -d / 2 - .0012, h / 2), B_['beton'], c0) for i in range(5)]
    else: [S.kasten((.0010 if art == 1 else .0022, .0026, h + .003), (-b / 2 + b * i / (8 if art == 1 else 5), -d / 2 - .0008, h / 2), B_['beton'], c0) for i in range(9 if art == 1 else 6)]
    S.kasten((b + .003, d + .003, .004), (0, 0, h + .002), B_['beton'], c0); S.kasten((b * .45, d * .5, .012), (b * .1, d * .1, h + .010), B_['beton'], '#6d6962'); S.kasten((b * .16, d * .2, .008), (-b * .28, d * .1, h + .008), B_['beton'], '#6d6962'); S.setz((x, y, z0 - .002), rz)
