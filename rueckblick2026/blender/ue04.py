# März → April: Die Kamera neigt sich vom stillen Wasser der Bucht hinauf in den blassen Himmel. Er wird blau, dann dunkel, die Sterne kommen, und von oben gleitet der Mondrand mit der Raumkapsel ins Bild, bis die Kamera wieder ruht.
# Eine einzige Neigung: Foto und Miniatur hängen an derselben Strecke weg(t) (in Bildhöhen), deshalb gibt es keinen Wechsel der Richtung oder des Tempos. Das All ist schwarz, der Mond kommt als Licht zum Himmel dazu (wie der Mond am Tag), nichts wird übereinandergeblendet.
from ueb import *
AB = (27.90, 29.05); HUB = 1.47; S0, SM = 28.24, 28.76; SHUT = .01                     # HUB = ganze Strecke in Bildhöhen; ab S0 wird die Miniatur gebraucht, bis SM die Maske der Kapsel (danach ist der Himmel schwarz); SHUT = Belichtung (180 Grad bei 50 Bildern/s)
def _rampe(x, a, e):
    """Weg 0 … 1 mit weichem Anlauf der Dauer a und weichem Auslauf der Dauer e, dazwischen gleichmäßig"""
    x = cl(x); v = 1 / (1 - a / 2 - e / 2); F = lambda u: u ** 3 - u ** 4 / 2      # Stammfunktion von 3u² − 2u³
    if x < a: return v * a * F(x / a)
    if x <= 1 - e: return v * (a / 2 + x - a)
    return 1 - v * e * F((1 - x) / e)
def weg(t): return HUB * _rampe((t - AB[0]) / (AB[1] - AB[0]), .38, .54)
def rest(t): return 1.08 * (HUB - weg(t))                                       # Strecke der Miniatur bis zum Schlussbild: etwas länger, damit die Kapsel erst in den dunklen Himmel kommt
def _kam_b(t, b):
    """Blick des fertigen Videos, um die restliche Strecke nach unten geneigt: Der Mond steht dann weiter oben im Bild oder darüber"""
    from rb import Matrix, Vector
    a = math.atan(rest(t) * 36 / b[3]); r = b[1].cross(b[2]).normalized(); R = Matrix.Rotation(-a, 3, r); return (b[0], (R @ b[1]).normalized(), (R @ b[2]).normalized()) + tuple(b[3:])
def _maske(m):
    """zweiter Durchgang: Kapsel weiß, alles andere schwarz, damit der Himmel hinter der Kapsel bleibt und nicht durch sie hindurchscheint"""
    import bpy; v = bpy.context.scene.view_settings; v.view_transform = 'Raw'; v.look = 'None'; c = bpy.context.scene.cycles; c.max_bounces = 0
    def stoff(n, k): x = bpy.data.materials.new(n); x.use_nodes = True; nt = x.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = k; nt.links.new(e.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return x
    w, s = stoff('ue04_weiss', 1.), stoff('ue04_schwarz', 0.)
    def setze(o):
        if o.type == 'LIGHT': o.hide_render = True
        if o.type == 'MESH':
            k = s if o.name.startswith(('huelle', 'm04_mond', 'm04_erde', 'm04_sterne', 'boden')) else w
            for i in range(len(o.material_slots)): o.material_slots[i].material = k
        for x in o.children: setze(x)
    setze(m.wurzel)
AUFTRITTE = {'b': dict(szene='m04_april', von=S0, bis=AB[1], kam=_kam_b), 'm': dict(szene='m04_april', von=S0, bis=SM, kam=_kam_b, bau=_maske)}
_h = {}
def _himmel():
    """Foto (Lichtwerte) und darüber sein eigener Himmel, gespiegelt und nach oben immer weicher, bis nur die mittlere Farbe bleibt"""
    if 'p' not in _h:
        im = L.lade('mrz')[..., ::-1].astype(np.float32) * (.98 / 255); k = 4; x0, x1 = 1500, 2640; q = lin(im[:, x0:x1]); o = q[:700]; n = 2600; E = np.empty((n, x1 - x0, 3), np.float32); f = o[:120].mean((0, 1)) * np.float32([.96, .99, 1.04])
        g = np.concatenate([o, o[::-1]], 0); g = np.concatenate([g] * 2, 0)[:n]; kl = cv2.resize(g, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA); w1 = cv2.resize(cv2.GaussianBlur(kl, (0, 0), 14), (x1 - x0, n), interpolation=cv2.INTER_CUBIC); w2 = cv2.resize(cv2.GaussianBlur(kl, (0, 0), 50), (x1 - x0, n), interpolation=cv2.INTER_CUBIC)
        y = np.arange(n, dtype=np.float32)[:, None, None]; s = lambda a, b: np.clip((y - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((y - a) / (b - a), 0, 1))
        E = g * (1 - s(0, 260)) + w1 * s(0, 260); E = E * (1 - s(200, 800)) + w2 * s(200, 800); E = E * (1 - s(700, 1900)) + f * s(700, 1900); _h['p'] = np.concatenate([E[::-1], q], 0); _h['n'] = n; _h['x0'] = x0
    return _h['p'], _h['n'], _h['x0']
def _foto(t, d, w):
    """Foto in seiner Fahrt zur Zeit t, um d Bildhöhen nach unten geschoben (Lichtwerte)"""
    P_, n, xl = _himmel(); x0, y0, s = L.lage('mrz', t); h = round(w * HB); f = 1 / (s * w); y0 = y0 + n - d * HB / s; x0 = x0 - xl; q = P_
    if f > 1.6: r = 1.25 / f; key = round(r, 2); r = key; q = _h.setdefault(key, cv2.resize(P_, None, fx=r, fy=r, interpolation=cv2.INTER_AREA)); x0, y0, f = x0 * r, y0 * r, f * r
    M = np.array([[f, 0, x0 + .5 * f - .5], [0, f, y0 + .5 * f - .5]]); return cv2.warpAffine(q, M, (w, h), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1)
STUFEN = np.float32([[1, 1, 1], [.66, .78, .96], [.23, .35, .58], [.040, .080, .185], [.006, .012, .036], [0, 0, 0]])      # wie viel Licht vom Himmel bleibt: blass, blau, tiefblau, Nacht, schwarz
def _licht(t, w):
    """Die Nacht legt sich von oben über das Bild: Licht je Bildzeile (h, 1, 3)"""
    h = round(w * HB); y = (np.arange(h, dtype=np.float32) + .5) / h; q = np.clip(5.9 * _rampe((t - 27.95) / .70, .55, .30) - .95 * y * ss(27.95, 28.15, t), 0, 4.999); i = q.astype(int); u = (q - i)[:, None]; E = np.log(STUFEN + .0012); return (np.exp(E[i] * (1 - u) + E[i + 1] * u) - .0012)[:, None].astype(np.float32)
MO = (-.607, .831, 1.222)                                                   # Mondscheibe im Schlussbild: Mitte x, Zeile (Bildhöhen), Halbmesser (Bildbreiten)
def _sterne(t, w):
    """Sterne unterhalb des Schlussbilds (dort hat die Miniatur keine): hängen an derselben Neigung, ziehen wie in Blender kurze Spuren und liegen nicht auf der Nachtseite des Mondes"""
    h = round(w * HB); B = np.zeros((h, w, 3), np.float32); r = np.random.default_rng(11); sg = max(.00085 * w, .55); kr = (.00085 * w / sg) ** 2; n = 9
    for _ in range(110):
        x, v, g, c = r.uniform(.01, .99), r.uniform(.93, 2.5), r.exponential(.5) + .25, r.random()
        if (x - MO[0]) ** 2 + ((v - MO[1]) * HB) ** 2 < (MO[2] + .03) ** 2: continue
        f = np.float32([1, .93, .84]) * (1 - c) + np.float32([.82, .90, 1]) * c
        for i in range(n):
            y = (v - rest(t + ((i + .5) / n - .5) * SHUT * .5)) * h; X = x * w
            if not -4 < y < h + 4: continue
            x0, y0 = int(X) - 3, int(y) - 3; xs, ys = np.arange(max(x0, 0), min(x0 + 8, w)), np.arange(max(y0, 0), min(y0 + 8, h))
            if len(xs) and len(ys): B[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] += (np.exp(-((xs + .5 - X)[None] ** 2 + (ys + .5 - y)[:, None] ** 2) / (2 * sg * sg)) * min(g, 1.6) * .85 * kr / n)[..., None] * f
    return B
def misch(t, hol, w):
    if t <= AB[0] + 1e-6: return sicht(_foto(t, 0, w))
    n = 5; a = sum(_foto(t, weg(t + ((i + .5) / n - .5) * SHUT), w) for i in range(n)) / n * _licht(t, w)
    a = a + _sterne(t, w) * ss(28.28, 28.48, t)
    if t < S0 - 1e-6: return sicht(a)
    b = lin(hol('b', t)) * ss(S0, S0 + .06, t)
    if t >= SM - 1e-6: return sicht(a + b)
    m = hol('m', t).max(2, keepdims=True); m = m * ss(S0, S0 + .06, t); h = b.shape[0]; v = (np.arange(h, dtype=np.float32)[:, None, None] + .5) / h + rest(t)      # v = Zeile im ruhigen Schlussbild (1 = unterer Rand)
    k = ss(SM, SM - .36, t); g = np.clip((1.0 - v) / .62, 0, 1); g = g * g * (3 - 2 * g); return sicht(a * (1 - m) + b * (m + (1 - m) * (1 - k + k * g)))                       # der Mond läuft nach unten weich in die Nachtseite aus, solange man unter ihm hindurchsieht
