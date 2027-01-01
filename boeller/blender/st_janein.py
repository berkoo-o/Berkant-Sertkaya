"""Station „JA oder NEIN“: zwei gleich große Leuchtschriften auf gleichen Gestellen, gleicher Abstand zur Mitte, gleiche Farbe und Helligkeit.
In der Mitte bleiben 0,95 m frei für den Böller."""
from st_basis import *
from g_teile import _map, _rau, _bump, _mal, _misch, _bereich
HB, Z0, TB, MX, BG = 1.10, .70, .16, 1.545, 2.08      # Buchstabenhöhe, Unterkante, Tiefe, Mitte der Wörter (±), Breite der Gestelle
SX = .185                                             # Strichstärke
def _ell(cx, cz, rx, rz, a0, a1, n=22): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def buchstabe(c):
    """(Breite, Umrisse) einer schmalen, kräftigen Versalie, Höhe HB"""
    H, s, q = HB, SX, .170
    if c == 'I': return s, [[(0, 0), (s, 0), (s, H), (0, H)]]
    if c == 'E': w, m = .438, H * .515; return w, [[(0, 0), (w, 0), (w, q), (s, q), (s, m - q / 2), (w * .93, m - q / 2), (w * .93, m + q / 2), (s, m + q / 2), (s, H - q), (w, H - q), (w, H), (0, H)]]
    if c == 'N': w, k, y = .552, .170, .632; return w, [[(0, 0), (k, 0), (k, y), (w - k, 0), (w, 0), (w, H), (w - k, H), (w - k, H - y), (k, H), (0, H)]]
    if c == 'J': w, r = .700, .300; return w, [[(w, r), (w, H), (w - s, H), (w - s, r)] + _ell(w / 2, r, w / 2 - s, r - q, 0, -180)[1:] + [(s, r + .10), (0, r + .10)] + _ell(w / 2, r, w / 2, r, 180, 360)[:-1]]
    if c == 'A':
        w, f, g, z0, z1 = 1.040, .125, .204, .190, .345; k = (w / 2 - f) / H; i = lambda z: g + k * z; zs = (w / 2 - g) / k
        return w, [[(0, 0), (g, 0), (i(z0), z0), (w - i(z0), z0), (w - g, 0), (w, 0), (w / 2 + f, H), (w / 2 - f, H)], [(i(z1), z1), (w - i(z1), z1), (w / 2, zs)]]
LUFT = {'JA': [.100], 'NEIN': [.076, .070, .076]}   # „JA“ breiter geschnitten, damit beide Wörter fast gleich breit sind und die Lücke in der Mitte mittig sitzt
def wort(t):
    """alle Umrisse eines Worts, waagerecht um 0 zentriert; dazu je Buchstabe die Grenzen in x"""
    x, U, G = 0., [], []
    for i, c in enumerate(t): w, L = buchstabe(c); U += [[(a + x, z) for a, z in l] for l in L]; G.append((x, x + w)); x += w + (LUFT[t][i] if i < len(t) - 1 else 0)
    return [[(a - x / 2, z) for a, z in l] for l in U], [(a - x / 2, b - x / 2) for a, b in G], x
def leuchtbild(name, U, B):
    """Helligkeit der Acrylfront: gleichmäßig, zum Rand weich abfallend, die LED-Module dahinter kaum zu ahnen. Rückgabe Bild und Maße"""
    k, r = 420, .06; W, H = B + 2 * r, HB + 2 * r; im = Image.new('L', (round(W * k), round(H * k)), 0); d = ImageDraw.Draw(im)
    for j, l in enumerate(U): d.polygon([((a + B / 2 + r) * k, (HB + r - z) * k) for a, z in l], fill=255)
    if name == 'JA': d.polygon([((a + B / 2 + r) * k, (HB + r - z) * k) for a, z in U[-1]], fill=0)
    m = np.asarray(im, np.float32) / 255; w = gaussian_filter(m, .040 * k); w = np.clip((w - .38) / .60, 0, 1); yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]] / k; p = .5 + .5 * np.cos(xx * TAU / .075) * np.cos(yy * TAU / .075); a = np.clip(.34 + .56 * w + .10 * p * w, 0, 1); return np.repeat(a[:, :, None], 3, 2).astype(np.float32), W, H, r
def front_mat(name, U, B):
    """Acrylfront; Stärke 3,4 für die Kamera (Zeichnung bleibt sichtbar), 6 für die Umgebung (kräftiger Schein auf Boden und Böller)"""
    a, W, H, r = leuchtbild(name, U, B); m = bpy.data.materials.new('front_' + name); nt, b = nodes(m); N, L = nt.nodes, nt.links; t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(a, 'leucht_' + name); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'EXTEND'; t.interpolation = 'Cubic'
    L.new(_map(nt, (1 / W, 1 / H, 1), ((B / 2 + r) / W, r / H, 0)), t.inputs[0]); v = N.new('ShaderNodeValue'); v.name = 'hell'; v.outputs[0].default_value = 0.; q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; h = N.new('ShaderNodeMath'); h.operation = 'POWER'; h.inputs[1].default_value = 1.7; L.new(v.outputs[0], h.inputs[0]); L.new(h.outputs[0], q.inputs[0]); lp = N.new('ShaderNodeLightPath'); st = N.new('ShaderNodeMapRange'); L.new(lp.outputs['Is Camera Ray'], st.inputs[0]); st.inputs['To Min'].default_value, st.inputs['To Max'].default_value = 6., 3.4; L.new(st.outputs[0], q.inputs[1]); L.new(q.outputs[0], b.inputs['Emission Strength'])
    ton = N.new('ShaderNodeVectorMath'); ton.operation = 'MULTIPLY'; L.new(t.outputs[0], ton.inputs[0]); ton.inputs[1].default_value = (1., .62, .27); L.new(ton.outputs[0], b.inputs['Emission Color']); b.inputs['Base Color'].default_value = srgb('#77736a'); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .12
    return m, v.outputs[0]
KURVE = [(0, 0), (.05, .62), (.10, .10), (.17, .06), (.22, .82), (.28, .34), (.40, .93), (.75, 1.)]
def flackern(t, t0):
    """natürliches Einschalten: zwei kurze Zündversuche, dann ruhig; 0 vor t0, 1 ab t0 + 0,75 s"""
    u = t - t0
    if u <= 0: return 0.
    for (a, x), (b, y) in zip(KURVE, KURVE[1:]):
        if u < b: return lerp(x, y, ss(a, b, u))
    return 1.

class JaNein(Station):
    masse = (5.2, 1.3, Z0 + HB + .03); WERTE = {'ja': 0., 'nein': 0.}; dauer = 6.2
    def bau(s):
        s.W = {}; al = brushed('jn_zarge', '#b4b9be', .36, 2, .07); nodes(al)[1].inputs['Metallic'].default_value = .72; kan = M('jn_kante', '#d3d6d9', .30, metal=.55)
        for q, t in ((-1, 'JA'), (1, 'NEIN')):
            U, G, B = wort(t); e = s.an(empty('jn_' + t.lower(), (q * MX, 0, 0))); m, s.W[t] = front_mat(t, U, B)
            o = parent(shape3d('zarge_' + t, U, al, 1., TB / 2 - .004, .004), e); o.location = (0, 0, Z0)
            r = parent(shape3d('rand_' + t, U, kan, 1., .006, .003), e); r.location = (0, -TB / 2 - .002, Z0); r.data.offset = .0025                 # schmale Zierkante vorn
            f = parent(shape3d('front_' + t, U, m, 1., .003, .002), e); f.location = (0, -TB / 2 - .0125, Z0); f.data.offset = -.017; f.data.bevel_depth = .0015; f.data.name = 'front_' + t
            s.gestell(e, t, U, G)
        s.vals = [(s.W[t], 'default_value') for t in ('JA', 'NEIN')]
    def gestell(s, e, t, U, G):
        b = Bau('gestell_' + t); st = M('jn_stahl', '#868d93', .42, metal=.55, noise=.08, nscale=9); sr = M('jn_schraube', '#b4b9be', .28, metal=1.); gu = M('jn_gummi', '#121315', .75); X = BG / 2 - .20; yr = TB / 2 + .075; yp = yr + .055
        for z in (Z0 + .27, Z0 + HB - .27):                                                  # zwei Querrohre, an beiden Wörtern gleich lang
            b.box((BG, .035, .045), (0, yr, z), st, .006); [b.box((.006, .037, .047), (q * (BG / 2 + .003), yr, z), gu, .002) for q in (-1, 1)]
            for a, c in G:                                                                   # Abstandsbolzen, wo hinter dem Rohr wirklich Blech steht
                for x in (a + SX * .5, c - SX * .5) if c - a > .3 else ((a + c) / 2,):
                    if _innen(U, x, z - Z0): b.zyl((x, TB / 2 - .002, z), (x, yr, z), .011, sr, 12); b.zyl((x, TB / 2 - .002, z), (x, TB / 2 + .008, z), .020, sr, 16)
            for q in (-1, 1): b.box((.075, .018, .075), (q * X, yr - .026, z), st, .004); [b.zyl((q * X + dx, yr - .043, z + dz), (q * X + dx, yr - .034, z + dz), .0075, sr, 6) for dx in (-.026, .026) for dz in (-.028, .028)]
        for q in (-1, 1):
            x = q * X; b.zyl((x, yp, .015), (x, yp, Z0 + HB - .16), .022, st, 20); b.dreh([(.022, 0), (.020, .010), (0, .014)], (x, yp, Z0 + HB - .16), st, 20)
            b.dreh([(0, 0), (.185, 0), (.190, .004), (.190, .012), (.184, .016), (.045, .016), (.040, .050), (.030, .056), (.022, .056)], (x, yp - .02 + .02, 0), st, 48); [b.zyl((x + .135 * math.cos(w), yp + .135 * math.sin(w), .014), (x + .135 * math.cos(w), yp + .135 * math.sin(w), .024), .013, sr, 6) for w in (math.pi / 4 + k * math.pi / 2 for k in range(4))]
            b.zyl((x, yp + .01, .86), (x, yp + .56, .03), .014, st, 14); b.box((.09, .13, .012), (x, yp + .57, .006), st, .003); b.box((.05, .05, .09), (x, yp + .012, .86), st, .006)      # Strebe nach hinten
        # Netzteil und Kabel an der Innenseite, bei beiden gleich
        b.box((.26, .07, .13), (0, yr + .045, Z0 + .27), st, .010); [b.box((.012, .012, .10), (-.09 + k * .03, yr + .083, Z0 + .27), st, .002) for k in range(7)]
        P = [(0, yr + .045, Z0 + .205), (0, yr + .05, Z0 + .16), (-X * .25, yr + .06, Z0 + .10), (-X * .7, yr + .07, Z0 + .10), (-X + .032, yp + .010, Z0 + .02), (-X + .030, yp + .004, .45), (-X + .030, yp + .004, .12), (-X + .06, yp + .02, .035), (-X + .20, yp + .20, .012), (-X + .25, yp + .60, .012)]
        b.zug([tuple(spline([(i, p) for i, p in enumerate(P)], u)) for u in np.linspace(0, len(P) - 1, 60)], .0075, gu, 8); [b.box((.062, .062, .012), (-X + .004, yp, z), gu, .003) for z in (.22, .46)]
        parent(b.fertig(), e)
    def stell(s, ja, nein): s.W['JA'].default_value, s.W['NEIN'].default_value = ja, nein
    def probe(s, t): aus = 1 - s5(4.9, 5.7, t); return {'ja': flackern(t, 1.4) * aus, 'nein': flackern(t, 2.1) * aus}
def _innen(U, x, z):
    """liegt der Punkt im Buchstaben (Löcher zählen nicht)?"""
    n = False
    for l in U:
        for (a, b), (c, d) in zip(l, l[1:] + l[:1]):
            if (b > z) != (d > z) and x < a + (z - b) / (d - b) * (c - a): n = not n
    return n
