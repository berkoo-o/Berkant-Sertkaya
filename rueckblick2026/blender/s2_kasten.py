# Stil 2 „Setzkasten“: Schauschrank aus Nussbaum mit zwölf Fächern, Messing und Bilderleuchten in einem dunklen Sammlerkabinett.
# 1 Einheit = 25 cm. Vorderkante der Fächer y = 0, Rahmenfläche y = YF, Kamera kommt von −y. Öffnung unten links (Oktober): Unterkante z = 0.
# Eigene Aufrufe: python s2_kasten.py raum  → backt das unscharfe Zimmer nach s2_raum.jpg   |   python s2_kasten.py bahn → Bewegungsprüfung
from rb import *
from netzbau import _FC, _FA, _FF, _rau, _bump, _mal, _misch, _bereich
from stoffe import rech, xyz
import zeiten as Z, random
PX, PZ, YF, LE = 1.24, 1.49, -.08, .048            # Rastermaß, Rahmenfläche, Breite der Profilleiste um jede Öffnung
XA, OBEN, BODEN = 2.10, 3 * PZ + H, -1.70          # halbe Schrankbreite, Oberkante der obersten Öffnungen, Fußboden
def fach_ort(nr): i = nr - 1; return (i % 3 - 1) * PX, (3 - i // 3) * PZ

# ---------- Holzbau: Bretter und Profilleisten in einem Netz ----------
class Werk:
    """Netz-Sammler; jedes Brett bekommt eigene Faserkoordinaten ('hz' = längs, quer, tief) und einen Kantenwert ('kante' = abgegriffen)"""
    def __init__(s, name, saat=1): s.name, s.V, s.F, s.H, s.K, s.S, s.I, s.M, s.n = name, [], [], [], [], [], [], [], 0; s.r = random.Random(saat)
    def saat(s): return np.array([s.r.uniform(0, 60), s.r.uniform(-.42, .42), s.r.uniform(.12, .55)])
    def add(s, V, F, hz, kante, m, glatt=False):
        if m not in s.M: s.M.append(m)
        V = np.asarray(V, float).reshape(-1, 3); s.V.append(V); s.H.append(np.asarray(hz, float)); s.K.append(np.broadcast_to(np.asarray(kante, float), (len(V),))); s.F += [tuple(int(i) + s.n for i in f) for f in F]; s.S += [glatt] * len(F); s.I += [s.M.index(m)] * len(F); s.n += len(V)
    def brett(s, a, b, m, achse=0, fase=.004, X=None):
        """Brett zwischen zwei Ecken, Faser entlang achse"""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); h = (b - a) / 2; f = min(fase, h.min() * .9); V = _FC * (h - f * (np.arange(3)[None] != _FA[:, None])); q = [k for k in range(3) if k != achse]; q.sort(key=lambda k: -h[k]); o = s.saat()
        for teil, k in ((_FF[:6], .12), (_FF[6:], 1.)):
            ix = sorted({i for f_ in teil for i in f_}); r = {i: j for j, i in enumerate(ix)}; P = V[ix]; hz = P[:, [achse, q[0], q[1]]] + o; P = P + (a + b) / 2
            if X is not None: P = P @ np.array(X)[:3, :3].T + np.array(X)[:3, 3]
            s.add(P, [tuple(r[i] for i in f_) for f_ in teil], hz, k, m)
    def zug(s, P, zu, prof, abb, m, enden=False):
        """Profil entlang eines Linienzugs mit Gehrungen. P = 2D-Punkte, prof = Abschnitte [[(d, h, kante), …], …] (d nach rechts der Laufrichtung), abb(p, h) → (x, y, z)"""
        P = [np.array(p, float) for p in P]; n = len(P); T = [(P[(i + 1) % n] - P[i]) / np.linalg.norm(P[(i + 1) % n] - P[i]) for i in range(n if zu else n - 1)]; N_ = [np.array((t[1], -t[0])) for t in T]
        def geh(i):
            if not zu and i in (0, n - 1): return N_[0 if i == 0 else -1]
            a, b = N_[(i - 1) % len(N_)], N_[i % len(N_)]; return (a + b) / (1 + a @ b)
        for i in range(len(T)):
            p, q, gp, gq, o, bogen = P[i], P[(i + 1) % n], geh(i), geh((i + 1) % n if zu else i + 1), s.saat(), 0.
            for ab in prof:
                V, hz, ka = [], [], []
                for j, e in enumerate(ab):
                    d, h = e[0], e[1]; bogen += math.hypot(d - ab[j - 1][0], h - ab[j - 1][1]) if j else 0.
                    for c, g in ((p, gp), (q, gq)): w = c + g * d; V.append(abb(w, h)); hz.append(np.array((w @ T[i], bogen, 0.)) + o); ka.append(e[2] if len(e) > 2 else .1)
                s.add(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(ab) - 1)], hz, ka, m, len(ab) > 2)
            if enden:
                for c, g in ((p, gp), (q, gq)):
                    U = [e for ab in prof for e in ab]; s.add([abb(c + g * e[0], e[1]) for e in U], [tuple(range(len(U)))], [o + np.array((0, e[0], e[1])) for e in U], .2, m)
    def netz(s):
        me = bpy.data.meshes.new(s.name); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F); [me.materials.append(m) for m in s.M]; me.polygons.foreach_set('material_index', s.I); me.polygons.foreach_set('use_smooth', s.S)
        a = me.attributes.new('hz', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate(s.H).astype(np.float32).ravel()); a = me.attributes.new('kante', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.concatenate(s.K).astype(np.float32)); me.update(); return me
    def fertig(s): return link(bpy.data.objects.new(s.name, s.netz()))
def viertel(d0, h0, d1, h1, hohl=False, n=7, k=.5):
    """Viertelstab (gewölbt) oder Kehle (hohl) von (d0, h0) nach (d1, h1)"""
    R_ = []
    for i in range(n + 1): a = math.pi / 2 * i / n; u, v = (math.sin(a), 1 - math.cos(a)) if not hohl else (1 - math.cos(a), math.sin(a)); R_.append((d0 + (d1 - d0) * u, h0 + (h1 - h0) * v, k * math.sin(2 * a)))
    return R_
def stab(d, h, r, rd=1., n=9, a0=0., a1=180., k=.8):
    """Rundstab (Halbkreis) um (d, h)"""
    return [(d + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), h + r * rd * math.sin(math.radians(a0 + (a1 - a0) * i / n)), k) for i in range(n + 1)]

# ---------- Oberflächen ----------
def _attr(nt, name): a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = name; return a
def _skal(nt, v, sc, loc=(0, 0, 0)): m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = sc; m.inputs['Location'].default_value = loc; nt.links.new(v, m.inputs[0]); return m.outputs[0]
def _rampe(nt, w, stufen):
    c = nt.nodes.new('ShaderNodeValToRGB'); e = c.color_ramp.elements
    while len(e) < len(stufen): e.new(.5)
    for i, (p, f) in enumerate(stufen): e[i].position = p; e[i].color = srgb(f)
    nt.links.new(w, c.inputs[0]); return c.outputs[0]
def _feld(rng, ny, nx, sy, sx):
    """nahtlos kachelbares, weich gefiltertes Rauschen (Korrelation in Pixeln), auf Standardabweichung 1 gebracht"""
    fy, fx = np.fft.fftfreq(ny)[:, None], np.fft.rfftfreq(nx)[None]; a = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((ny, nx))) * np.exp(-2 * math.pi ** 2 * ((fy * sy) ** 2 + (fx * sx) ** 2)), (ny, nx)); return (a / a.std()).astype(np.float32)
def _eindim(rng, x, k):
    """glattes Zufallsprofil entlang x mit Stützstellen im Abstand k"""
    w = rng.uniform(-1, 1, 4096); x = x / k + 2048.37; i = np.floor(x).astype(int); f = x - i; f = f * f * (3 - 2 * f); return (w[i % 4096] * (1 - f) + w[(i + 1) % 4096] * f).astype(np.float32)
NU, NV, NP = 6., 2., 448                             # Furnierbild: 6 × 2 Einheiten, Bildpunkte je Einheit
def nuss_bild():
    """Nussbaum als Furnierbild, gerechnet wie ein angeschnittener Stamm. R = Farbton, G = Poren und Furchen, B = Flecken (Abrieb, Staub, Glanz)"""
    im = bpy.data.images.get('s2_nuss')
    if im: return im
    rng = np.random.default_rng(12); nx, ny = int(NU * NP), int(NV * NP); k = NP; v = ((np.arange(ny) + .5) / ny - .5)[:, None] * NV
    r = np.sqrt((v + .10 * _feld(rng, ny, nx, .28 * k, 1.1 * k)) ** 2 + .30 ** 2) + .010 * _feld(rng, ny, nx, .05 * k, .30 * k) + .0016 * _feld(rng, ny, nx, .008 * k, .12 * k); phi = r * 40.; phi = phi + .55 * _eindim(rng, phi, 1.7); ring = phi - np.floor(phi); ton = _eindim(rng, phi, 1.) * .5 + _eindim(rng, phi, 4.3) * .9 + _eindim(rng, phi, 11.) * .7
    spaet = np.clip((ring - .55) / .40, 0, 1) ** 2 * (1 - np.clip((ring - .965) / .035, 0, 1)); faser = .6 * _feld(rng, ny, nx, 1.1, .20 * k) + .5 * _feld(rng, ny, nx, 2.6, .5 * k); wolke = _feld(rng, ny, nx, .16 * k, .9 * k); schimmer = _feld(rng, ny, nx, .22 * k, .035 * k) * np.clip(_feld(rng, ny, nx, .3 * k, .8 * k), 0, 2)
    p = rng.random((ny, nx)); p = (p > .9970 - .0030 * (1 - ring)).astype(np.float32); L = int(.050 * k); kern = np.hanning(L + 2)[1:-1]; p = np.fft.irfft2(np.fft.rfft2(p) * np.fft.rfft(np.pad(kern, (0, nx - L)))[None], (ny, nx)); pore = np.clip(gaussian_filter(p, (.6, 0), mode='wrap') * 1.9, 0, 1)
    h = .50 + .115 * ton - .24 * spaet + .060 * faser + .045 * wolke + .010 * schimmer; fl = .5 + .06 * _feld(rng, ny, nx, 60, 90) + .06 * _feld(rng, ny, nx, 18, 26) + .06 * _feld(rng, ny, nx, 5, 8) + .05 * _feld(rng, ny, nx, 1.6, 3.)
    im = img_to_blender(np.stack([np.clip(h, 0, 1), np.clip(.80 * pore + .20 * spaet, 0, 1), np.clip(fl, 0, 1)], -1), 's2_nuss', 'Non-Color'); return im
def nussbaum(name, stufen=((.20, '#150d09'), (.40, '#33221a'), (.56, '#4e372a'), (.80, '#785b46')), rau=.34, lack=.30, staub=.5, abrieb='#8f6e55'):
    """Nussbaum mit Schellack: Maserung aus dem Furnierbild (jedes Brett an anderer Stelle geschnitten), Poren, abgegriffene Kanten, Staub auf waagerechten Flächen"""
    def f(nt, b):
        L, N = nt.links, nt.nodes; oi = N.new('ShaderNodeObjectInfo'); s = xyz(nt, _attr(nt, 'hz').outputs['Vector']); z = oi.outputs['Random']
        def bild(ku, kv, du, dv):
            co = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'MULTIPLY_ADD', rech(nt, 'MULTIPLY_ADD', z, 23., s[0]), ku / NU, du), co.inputs[0]); L.new(rech(nt, 'MULTIPLY_ADD', rech(nt, 'ADD', rech(nt, 'MULTIPLY_ADD', z, .4, -.2), rech(nt, 'ADD', s[1], s[2])), kv / NV, dv), co.inputs[1]); t = N.new('ShaderNodeTexImage'); t.image = nuss_bild(); t.extension = 'MIRROR'; L.new(co.outputs[0], t.inputs[0]); c = N.new('ShaderNodeSeparateColor'); L.new(t.outputs[0], c.inputs[0]); return c.outputs
        a = bild(1., 1., 0., .32); c = bild(2.3, 2.3, .31, .7); k = _rampe(nt, a[0], stufen); k = _mal(nt, k, rech(nt, 'MULTIPLY_ADD', a[1], -.50, 1.05))
        ka = rech(nt, 'MULTIPLY', _attr(nt, 'kante').outputs['Fac'], _bereich(nt, c[2], .44, .66)); k = _misch(nt, rech(nt, 'MULTIPLY', ka, .45), k, abrieb)
        ge = N.new('ShaderNodeNewGeometry'); st = rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', _bereich(nt, xyz(nt, ge.outputs['Normal'])[2], .55, .98), _bereich(nt, c[2], .30, .65, .3, 1.)), staub); k = _misch(nt, rech(nt, 'MULTIPLY', st, .36), k, '#8d8373'); L.new(k, b.inputs['Base Color'])
        L.new(rech(nt, 'ADD', rech(nt, 'MULTIPLY_ADD', c[2], .20, rau - .10), rech(nt, 'MULTIPLY_ADD', st, .35, rech(nt, 'MULTIPLY', a[1], .18))), b.inputs['Roughness'])
        b.inputs['Coat Weight'].default_value = lack; b.inputs['Coat Roughness'].default_value = .17; b.inputs['Specular IOR Level'].default_value = .45; L.new(_bump(nt, rech(nt, 'MULTIPLY_ADD', a[1], -1., rech(nt, 'MULTIPLY', a[0], .5)), .30, .0024), b.inputs['Normal'])
    return G_(name, f)
def maserknolle(name='s2_maser', b_=1.93, h_=1.2):
    """Wurzelmaser-Furnier als Bild (halbe Breite), in der Mitte gespiegelt gelegt (Schmetterlingsbild)"""
    rng = np.random.default_rng(31); nx, ny = 1000, 640; y, x = np.mgrid[0:ny, 0:nx].astype(np.float32); a, c = 26 * _feld(rng, ny, nx, 46, 46) + 7 * _feld(rng, ny, nx, 13, 13), 26 * _feld(rng, ny, nx, 46, 46) + 7 * _feld(rng, ny, nx, 13, 13); f = np.zeros((ny, nx), np.float32); tief = np.zeros((ny, nx), np.float32)
    d = np.full((ny, nx), 1e9, np.float32)
    for _ in range(90): px, py, g = rng.uniform(-40, nx + 40), rng.uniform(-40, ny + 40), rng.uniform(.8, 1.7); q = np.hypot(x + a - px, (y + c - py) * 1.15) / g; d = np.minimum(d, q); tief = np.maximum(tief, np.exp(-(q / rng.uniform(4, 9)) ** 2))
    phi = d / 6. + .8 * _feld(rng, ny, nx, 22, 22); f = .5 + .16 * np.sin(TAU * phi) * (.6 + .4 * _feld(rng, ny, nx, 30, 30).clip(-1, 1)) + .055 * _feld(rng, ny, nx, 60, 60) + .06 * _feld(rng, ny, nx, 3, 3) + .05 * _feld(rng, ny, nx, 1.1, 1.1); f = np.clip(f * (1 - .75 * tief), 0, 1); im = img_to_blender(f, name, 'Non-Color')
    def g(nt, b):
        L, N = nt.links, nt.nodes; tc = N.new('ShaderNodeTexCoord'); s = xyz(nt, tc.outputs['Object']); co = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'DIVIDE', rech(nt, 'ABSOLUTE', s[0]), b_), co.inputs[0]); L.new(rech(nt, 'DIVIDE', rech(nt, 'SUBTRACT', s[2], 5.95), h_), co.inputs[1]); t = N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'MIRROR'; L.new(co.outputs[0], t.inputs[0])
        L.new(_rampe(nt, t.outputs[0], ((.12, '#080403'), (.38, '#1c100b'), (.60, '#352015'), (.86, '#5c3e2a'))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .10; b.inputs['Specular IOR Level'].default_value = .4
    return G_(name, g)
def messing(name, farbe='#d8a24a', rau=.20, streu=.10, fleck='#7a5222', alter=.35, buerste=None):
    """Messing mit Fingerspuren und leichtem Anlaufen; buerste = Schliffrichtung (Skalierung je Achse)"""
    def f(nt, b):
        L = nt.links; tc = nt.nodes.new('ShaderNodeTexCoord'); o = tc.outputs['Object']; b.inputs['Metallic'].default_value = 1.; L.new(_misch(nt, _rau(nt, o, 3.1, 5, .45, .75, 0, alter), farbe, fleck), b.inputs['Base Color']); R_ = _rau(nt, o, 7., 5, .3, .72, rau - streu * .5, rau + streu)
        if buerste: n = _rau(nt, _skal(nt, o, buerste), 1., 4, .25, .75, -.09, .09); R_ = rech(nt, 'ADD', R_, n); L.new(_bump(nt, n, .5, .002), b.inputs['Normal'])
        L.new(R_, b.inputs['Roughness'])
    return G_(name, f)
def _glueh(name, farbe, st):
    """Leuchtstoff, der nur zu sehen ist (das eigentliche Licht kommt von der Lampe dahinter)"""
    m = emis(name, farbe, st)[0]; m.cycles.emission_sampling = 'NONE'; return m

# ---------- Teile ----------
def schild(nr, b=.86, h=.134):
    """Messingschild mit eingraviertem Monatsnamen, vier Zierlinien und zwei Schrauben; Vorderseite −y"""
    k = 1190; w, hh = round(b * k), round(h * k); im = Image.new('L', (w, hh), 0); d = ImageDraw.Draw(im); tx = MONATE[nr - 1].upper(); gr = 134; f = ImageFont.truetype(f'{D}/font_IT800.ttf', gr); sp = gr * .11; L_ = sum(d.textlength(c, font=f) for c in tx) + sp * (len(tx) - 1); x = (w - L_) / 2; cap = gr * .728; y = (hh + cap) / 2
    for c in tx: d.text((x, y), c, font=f, fill=255, anchor='ls'); x += d.textlength(c, font=f) + sp
    d.rounded_rectangle((13, 13, w - 14, hh - 14), 9, outline=170, width=3); a = np.asarray(im, np.float32) / 255; weich = gaussian_filter(a, 1.3); m = bpy.data.materials.new(f's2_schild_{nr}'); nt, bs = nodes(m); L = nt.links; tc = nt.nodes.new('ShaderNodeTexCoord')
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img_to_blender(weich, f's2_schild_{nr}', 'Non-Color'); ti.extension = 'EXTEND'; ma = _bereich(nt, ti.outputs[0], .2, .8); o = _skal(nt, tc.outputs['Object'], (1, 1, 1), (nr * 3.7, 0, nr * 1.9)); schliff = _rau(nt, _skal(nt, o, (2.2, 170, 170)), 1., 4, .25, .75)
    L.new(_misch(nt, ma, _misch(nt, _rau(nt, o, 4., 5, .48, .80, 0, .35), '#ecc983', '#b98d4e'), '#0b0603'), bs.inputs['Base Color']); L.new(rech(nt, 'SUBTRACT', 1., rech(nt, 'MULTIPLY_ADD', ma, .78, .18)), bs.inputs['Metallic']); L.new(rech(nt, 'ADD', rech(nt, 'MULTIPLY_ADD', schliff, .14, .33), rech(nt, 'MULTIPLY', ma, .3)), bs.inputs['Roughness']); L.new(_bump(nt, rech(nt, 'MULTIPLY_ADD', ti.outputs[0], -1., rech(nt, 'MULTIPLY', schliff, .06)), .6, .004), bs.inputs['Normal'])
    A = rrect_poly(b, h, .012, 5); I_ = rrect_poly(b - .008, h - .008, .009, 5); n = len(A); V = [(x, -.012, z) for x, z in I_] + [(x, -.009, z) for x, z in A] + [(x, 0., z) for x, z in A]; F = [tuple(range(n))[::-1]] + [(i + a, (i + 1) % n + a, (i + 1) % n + a + n, i + a + n) for a in (0, n) for i in range(n)]
    me = bpy.data.meshes.new('s2_schild'); me.from_pydata(V, [], F); uv = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); P = np.array(V); uv.data.foreach_set('uv', np.stack([P[li, 0] / b + .5, P[li, 2] / h + .5], 1).astype(np.float32).ravel()); me.materials.append(m); me.update(); return link(bpy.data.objects.new('s2_schild', me))
def leuchte_netz(ms, mm, L_=.46):
    """Bilderleuchte: lange Halbschale mit Endkappen auf zwei geschwungenen Armen; Ursprung = Mitte der Öffnungsoberkante. Rundung y −.150, z +.022"""
    n = Netz('s2_leuchte'); y0, z0, r = -.152, .026, .0215; A = [math.radians(a) for a in np.linspace(-18, 198, 17)]
    for x0, x1, rr in ((-L_, L_, r), (-L_ - .012, -L_, r * 1.12), (L_, L_ + .012, r * 1.12)):
        P = [(y0 + rr * math.cos(a), z0 + rr * math.sin(a)) for a in A] + [(y0 + (rr - .004) * math.cos(a), z0 + (rr - .004) * math.sin(a)) for a in A[::-1]]; k = len(P); n.add([(x, y, z) for x in (x0, x1) for y, z in P], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], ms, True)
        for x in (x0, x1): n.add([(x, y0 + rr * math.cos(a), z0 + rr * math.sin(a)) for a in np.linspace(0, TAU, 24, False)], [tuple(range(24))], ms) if abs(x) > L_ - .001 else None
    for s in (-1, 1):
        x = s * (L_ - .012); n.zug([(x, YF - .006, .115), (x, YF - .030, .122), (x, YF - .058, .114), (x, y0 + .002, .090), (x, y0, .066), (x, y0, z0 + r * .8)], .0052, ms, 10); n.dreh([(.0, .010), (.010, .010), (.0165, .006), (.0175, 0.)], (x, YF, .115), ms, 24, (0, -1, 0)); n.dreh([(0, .006), (.0075, .004), (.0095, 0), (.0075, -.004), (0, -.006)], (x, y0, z0 + r + .003), ms, 18)
    return n.netz(), (y0, z0, L_)
def ziffern(ms, md):
    """2026 aus poliertem Messing, in eine Vertiefung mit Ebenholzrand eingelassen"""
    kap = .95; gr = kap / .728; o = text3d('2026', gr, ms, .030, .014, IT8); o.name = 's2_2026'; o.location = (0, -.062, 6.60); o.data.bevel_resolution = 4; r = text3d('2026', gr, md, .002, 0., IT8); r.name = 's2_2026r'; r.data.offset = .020; r.location = (0, -.0425, 6.60); r.rotation_euler = o.rotation_euler; return o, r

# ---------- Schrank ----------
def schrank(h1, h2, hm, ms, mh):
    """Korpus, Rahmen, Leisten, Kopf und Sockel; h1 Rahmenholz, h2 dunkles Gesims, hm Maserfurnier, ms Messing, mh Messing dunkler"""
    w = Werk('s2_schrank', 5); yz = lambda p, h: (p[0], h, p[1]); xy = lambda p, h: (p[0], p[1], h); U, O_ = -.20, OBEN + .19; li = LE
    # Rahmenwerk: durchlaufende Pfosten, eingezapfte Riegel
    for x in (-PX / 2, PX / 2): w.brett((x - .12 + li, YF, U), (x + .12 - li, YF + .05, O_), h1, 2, .0016)
    for r in range(5):
        z0, z1 = (r * PZ - .24 + li, r * PZ - li) if r else (U, -li); z1 = O_ if r == 4 else z1
        for c in (-1, 0, 1): w.brett((c * PX - .5 - li, YF, z0), (c * PX + .5 + li, YF + .05, z1), h1, 0, .0016)
    for s in (-1, 1): w.brett((s * (1.5 * PX - .12 + li), YF, U), (s * XA, YF + .05, O_), h1, 2, .0016)
    # kannelierte Pilaster außen mit Fuß und Kapitell
    for s in (-1, 1):
        xm = s * 1.945; pr = [[(-.118, YF, .1), (-.118, YF - .030, 1.)]]; q = -.118
        for k in range(4): m_ = -.0825 + k * .055; pr += [[(q, YF - .030, .6), (m_ - .019, YF - .030, .6)], [(m_ + .019 * math.cos(math.radians(a)) * -1, YF - .030 + .017 * math.sin(math.radians(a)), .3) for a in np.linspace(0, 180, 9)]]; q = m_ + .019
        pr += [[(q, YF - .030, .6), (.118, YF - .030, 1.)], [(.118, YF - .030, 1.), (.118, YF, .1)]]; w.zug([(U + .13, xm), (O_ - .12, xm)], False, pr, lambda p, h: (p[1], h, p[0]), h1)
        for z0, z1 in ((U, U + .13), (O_ - .12, O_)): w.brett((xm - .132, YF - .042, z0), (xm + .132, YF, z1), h1, 0, .006)
        for z0 in (U + .13, O_ - .145): w.brett((xm - .126, YF - .036, z0), (xm + .126, YF, z0 + .014), h2, 0, .006)
    # Korpus: Seiten mit Füllung, Rücken, Deckel
    for s in (-1, 1):
        w.brett((s * (XA - .06), YF + .045, BODEN), (s * XA, 1.40, 7.30), h1, 2, .004)
        for z0, z1 in ((.0, 2.7), (2.95, 5.65)): w.zug([(.12, z0), (1.25, z0), (1.25, z1), (.12, z1)], True, [[(0, 0, .3)] + stab(.022, .0, .022, .8, 9, 180, 0) + [(.05, 0, .3)]], lambda p, h, s=s: (s * (XA + h), p[0], p[1]), h1)
    w.brett((-XA + .05, 1.36, BODEN), (XA - .05, 1.40, 7.30), h2, 2); w.brett((-XA, 0, 7.28), (XA, 1.42, 7.34), h2, 0)
    # umlaufende Gesimse: Pfad von links hinten über die Front nach rechts hinten (rechts der Laufrichtung = außen)
    pfad = [(-XA, 1.40), (-XA, YF), (XA, YF), (XA, 1.40)]; um = lambda pr, m: w.zug(pfad[::-1], False, pr, xy, m)
    a = O_; um([[(0, a, .1), (.012, a, 1.)], [(.012, a, 1.), (.012, a + .018, 1.)], viertel(.012, a + .018, .050, a + .050, True), [(.050, a + .050, 1.), (.060, a + .050, 1.), (.060, a + .072, 1.), (0, a + .072, .2)]], h2)                       # Architrav
    fz0, fz1 = O_ + .072, 7.24
    w.brett((-XA, YF, fz0), (XA, YF + .03, fz0 + .02), h1, 0, .002); w.brett((-XA, YF, fz1 - .03), (XA, YF + .03, fz1), h1, 0, .002)
    for s in (-1, 1): w.brett((s * 1.955, YF, fz0 + .02), (s * XA, YF + .03, fz1 - .03), h1, 2, .002)
    a = 7.24; um([[(0, a - .015, .1)] + stab(0, a, .016, 1., 8, -90, 90) , viertel(0, a + .018, .070, a + .085, True, 9), [(.070, a + .085, 1.), (.082, a + .085, 1.), (.082, a + .100, 1.)], [(.082, a + .100, 1.), (.20, a + .108, .2)], [(.20, a + .108, 1.), (.20, a + .200, 1.)],
        [(.20, a + .200, 1.), (.212, a + .200, 1.), (.212, a + .215, 1.)], viertel(.212, a + .215, .262, a + .262, False, 7), viertel(.262, a + .262, .318, a + .330, True, 7), [(.318, a + .330, 1.), (.330, a + .330, 1.), (.330, a + .372, 1.)], [(.330, a + .372, 1.), (0, a + .385, .2)]], h2)                       # Kranzgesims
    for i in range(41): x = (i - 20) * .104; w.brett((x - .030, YF - .150, a + .108 - .046), (x + .030, YF - .086, a + .107), h2, 0, .003)                                             # Zahnschnitt
    a = U; um([[(0, a, .1), (.030, a, 1.)], [(.030, a, 1.), (.030, a - .014, 1.)], viertel(.030, a - .014, .066, a - .050, False), [(.066, a - .050, 1.), (.066, a - .062, 1.)], viertel(.066, a - .062, .028, a - .100, True), [(.028, a - .100, 1.), (0, a - .100, .1)]], h2)                      # Gurtgesims
    # Schubladen
    s0, s1 = -1.20, -.32; w.brett((-XA, YF, s0 - .06), (XA, YF + .03, s0), h1, 0, .002); w.brett((-XA, YF, s1), (XA, YF + .03, U - .095), h1, 0, .002)
    for x in (-XA, -PX / 2 - .03, PX / 2 - .03, XA - .22): w.brett((x, YF, s0), (x + (.22 if abs(x) > 1.5 else .06), YF + .03, s1), h1, 2, .002)
    for c in (-1, 0, 1):
        x0, x1 = (-1.88 if c < 0 else c * PX - .59), (1.88 if c > 0 else c * PX + .59)
        for z0, z1 in ((s0, (s0 + s1) / 2 - .012), ((s0 + s1) / 2 + .012, s1)):
            w.brett((x0 + .006, YF - .012, z0 + .006), (x1 - .006, YF + .03, z1 - .006), h1, 0, .005); w.zug([(x0 + .006, z0 + .006), (x1 - .006, z0 + .006), (x1 - .006, z1 - .006), (x0 + .006, z1 - .006)][::-1], True, [stab(.010, YF - .012, .009, 1., 7, 180, 360, .8)], yz, h2)
        w.brett((x0, YF, (s0 + s1) / 2 - .012), (x1, YF + .03, (s0 + s1) / 2 + .012), h1, 0, .001)
    # Sockel
    a = s0 - .06; um([[(0, a, .1), (.020, a, 1.)], viertel(.020, a, .062, a - .055, True), [(.062, a - .055, 1.), (.072, a - .055, 1.), (.072, a - .070, 1.)], [(.072, a - .070, 1.), (.072, BODEN + .10, .3)], [(.072, BODEN + .10, 1.), (.086, BODEN + .09, 1.), (.086, BODEN, 1.)]], h2)
    o = w.fertig()
    # Kopffüllung mit Rahmenleiste
    k = Werk('s2_kopf', 9); K = [(-1.905, fz0 + .070), (1.905, fz0 + .070), (1.905, fz1 - .078), (-1.905, fz1 - .078)]; k.zug(K, True, [[(0, -.040, .1), (0, -.052, .8)], viertel(0, -.052, .020, -.074, False, 6), [(.020, -.074, 1.), (.026, -.074, 1.)], viertel(.026, -.074, .044, -.088, True, 5), [(.044, -.088, 1.), (.050, -.088, 1.), (.050, YF + .002, .3)]], yz, h2); k.fertig()
    p = bpy.data.meshes.new('s2_furnier'); p.from_pydata([(-1.93, -.042, fz0 + .04), (1.93, -.042, fz0 + .04), (1.93, -.042, fz1 - .05), (-1.93, -.042, fz1 - .05)], [], [(0, 1, 2, 3)]); p.materials.append(hm); link(bpy.data.objects.new('s2_furnier', p))
    g = Werk('s2_ader', 3); g.zug([(-1.845, fz0 + .115), (1.845, fz0 + .115), (1.845, fz1 - .123), (-1.845, fz1 - .123)], True, [[(0, -.0428), (.007, -.0428)]], yz, ms); g.fertig()                                      # Messingader im Furnier
    # Leisten um die Öffnungen: ein Netz, zwölfmal (die Maserung würfelt der Shader je Objekt)
    r = Werk('s2_rahmen', 17); R_ = [(-.5, 0), (.5, 0), (.5, H), (-.5, H)]; r.zug(R_, True, [[(.10, .003, .0), (0, .003, .0)], [(0, .003, .1), (0, -.026, .5)], [(.011, -.030, .4), (.011, -.036, .7)], viertel(.011, -.036, .026, -.056, False, 6), [(.026, -.056, .9), (.030, -.056, .6)], viertel(.030, -.056, .042, -.078, True, 6), [(.042, -.078, 1.), (.042, -.086, 1.), (.048, -.086, 1.)], [(.048, -.086, 1.), (.050, YF + .002, .3)]], yz, h1); rm = r.netz()
    e = Werk('s2_falz', 1); e.zug(R_, True, [[(0, -.026), (.0012, -.0325), (.006, -.034), (.0105, -.0325), (.0118, -.028)]], yz, ms); em = e.netz()
    for nr in range(1, 13):
        x, z = fach_ort(nr)
        for me in (rm, em): link(bpy.data.objects.new(me.name, me)).location = (x, 0, z)
    # Beschläge der Schubladen: Muschelgriffe und Schlüsselschild
    b = Netz('s2_griff'); P = [(0, .062), (.020, .058), (.040, .044), (.050, .024), (.052, 0.)]
    for i, (r_, h_) in enumerate(P[:-1]): r2, h2_ = P[i + 1]; V = []; V += [(1.9 * r_ * math.cos(t), -h_ * .9, r_ * math.sin(t)) for t in np.linspace(0, math.pi, 21)]; V += [(1.9 * r2 * math.cos(t), -h2_ * .9, r2 * math.sin(t)) for t in np.linspace(0, math.pi, 21)]; b.add(V, [(j, j + 1, 22 + j, 21 + j) for j in range(20)], mh, True)
    b.box((.235, .008, .018), (0, -.004, .052), mh, .003); gm = b.netz()
    for c in (-1, 0, 1):
        for zz in (-.98, -.54): link(bpy.data.objects.new('s2_griff', gm)).location = (c * PX * (1.02 if c else 1), YF - .013, zz)
    return o

# ---------- Zimmer ----------
RB, RH, RY = 34., 24., 15.                         # Bildwand des Zimmers: Breite, Höhe, Abstand
def raum_bild(cam0):
    """das gebackene, unscharfe Zimmer als leuchtende Wand hinter dem Schrank (für Streulicht unsichtbar, damit nichts rauscht)"""
    m = bpy.data.materials.new('s2_raum'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{D}/s2_raum.jpg'); t.extension = 'EXTEND'; nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; e.inputs[1].default_value = 1.
    x, z = cam0.x, cam0.z; me = bpy.data.meshes.new('s2_raum'); me.from_pydata([(x - RB / 2, RY, z - RH / 2), (x + RB / 2, RY, z - RH / 2), (x + RB / 2, RY, z + RH / 2), (x - RB / 2, RY, z + RH / 2)], [], [(0, 1, 2, 3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(m); w = link(bpy.data.objects.new('s2_raum', me)); w.visible_diffuse = False; w.visible_shadow = False; return e
def parkett(m, n=6, b=.34):
    """Fischgrätparkett (echter Verband, Stäbe 6:1), dunkel geölt"""
    w = Werk('s2_parkett', 21); X = Matrix.Translation((0, 3., BODEN - .02)) @ Matrix.Rotation(math.pi / 4, 4, 'Z')
    for j in range(-6, 7):
        for i in range(-60, 60):
            for quer in (0, 1):
                c = Vector(((i + n + .5 + 2 * n * j) * b, (i - n / 2 + 1) * b, 0)) if quer else Vector(((i + n / 2 + 2 * n * j) * b, (i + .5) * b, 0)); q = X @ c
                if abs(q.x) > 12 or not -16 < q.y < RY + 1: continue
                g = Vector((b / 2, n * b / 2, .02)) if quer else Vector((n * b / 2, b / 2, .02)); w.brett(c - g, c + g, m, quer, .005, X)
    return w.fertig()
def staub(pfad, n=150):
    """wenige feine Staubteilchen im Licht, in drei Schichten, die langsam treiben; der Flugweg der Kamera bleibt frei"""
    R_ = random.Random(4); m = bpy.data.materials.new('s2_staub'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); a = nt.nodes.new('ShaderNodeAddShader'); e.inputs[0].default_value = srgb('#ffd9a6'); e.inputs[1].default_value = .55; nt.links.new(e.outputs[0], a.inputs[0]); nt.links.new(t.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; S = []
    for k in range(3):
        n_ = Netz('s2_staub')
        for _ in range(n // 3):
            p = Vector((R_.uniform(-3.4, 3.4), R_.uniform(-8., -.5), R_.uniform(-.8, 8.2)))
            if min((p - q).length for q in pfad) < .75: continue
            r = R_.uniform(.0022, .0055); n_.add([tuple(p + Vector(v) * r) for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], m, True)
        s = n_.fertig(); s.visible_shadow = s.visible_diffuse = s.visible_glossy = False; S.append(s)
    return S

# ---------- Kamera ----------
P0, Z0, P1, Z1 = Vector((-2.7, -7.3, 4.55)), Vector((-.12, 0, 5.02)), Vector((.10, -12.75, 5.05)), Vector((0, 0, 3.36))
FL, REIF = 43.5, 1.75
def wand(t):
    """Wandansicht: zu Beginn aus der Nähe schräg von links, zieht in einem Bogen zurück (stark gebremst), danach ruhiges Gleiten nach links und leicht nach vorn"""
    q = 1 - (1 - min(1., t / REIF)) ** 3; g = Vector((.34 - .125 * t, .085 * t, .02 * t)); return P0.lerp(P1, q) + g + Vector((-.55 * math.sin(math.pi * cl(q)), 0, 0)), Z0.lerp(Z1, q) + Vector((.05 - .018 * t, 0, 0))
def fahrt(t, april):
    """(Ort, Ziel, hoch, Linse, Fokusabstand, Blende)"""
    p, z = wand(t); fo, bl = (p - Vector((p.x, .10, p.z))).length, .36; k = s5(*Z.FLUG, t); u = Vector((0, 0, 1)); l = FL
    if k > 0:
        P, Q, u, l = kam_welt(april, 'nah', t - Z.APRIL0)
        if k >= 1: return P, Q, u, l, (Q - P).length, 3.2
        yr = Q.y + .35; da, db = yr - p.y, yr - P.y; d = da ** (1 - k) * db ** k; f = (da - d) / (da - db)          # gleichmäßiger Zoom: der Abstand schrumpft in jeder Bildfolge um denselben Anteil
        n = p.lerp(P, f); fz = 1 - (1 - f) ** 1.6; z = z.lerp(Q, fz); fo2 = (z - n).length; fo = lerp(n.y * -1 + .10, fo2, f); p = n; l = lerp(FL, l, k); bl = math.exp(lerp(math.log(bl), math.log(3.2), k))
    return p, z, u, l, fo, bl

def nur_schrank(lampen, teile=('s2_',)):
    """Lichtverknüpfung: Diese Lampen beleuchten nur Schrank und Zimmer (alles mit Namen s2_…), nie das Innere der Fächer. So bleibt ein ausgeschaltetes Fach wirklich dunkel und jede Miniatur so, wie sie gebaut ist."""
    k = bpy.data.collections.new('s2_empfaenger' + teile[0])
    for o in bpy.data.objects:
        if o.name.startswith(teile) and o.type != 'LIGHT': k.objects.link(o)
    for l in lampen: l.light_linking.receiver_collection = k
# ---------- Bild ----------
def build(w, h, spp):
    reset(w, h, spp, 25); s = bpy.context.scene; c = s.cycles; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.sample_clamp_indirect = 3.; c.sample_clamp_direct = 0.
    nt, bg = world('esplanade', .020); cam = camera(FL, .13); mov, vals = [cam], [(cam.data, 'lens'), (cam.data, 'dof.focus_distance'), (cam.data, 'dof.aperture_fstop')]
    G = []
    for i in range(12): m = laden(i + 1); x, z = fach_ort(m.nr); m.wurzel.location = (x, 0, z); G.append(m)
    april = G[3]; bpy.context.view_layer.update()
    h1 = nussbaum('s2_nuss'); h2 = nussbaum('s2_nuss_dunkel', ((.20, '#0d0705'), (.40, '#201410'), (.56, '#35241b'), (.80, '#543e30')), .32, .38, .7, '#7a5539'); ms = messing('s2_messing', '#e2ad54', .15, .08, '#a87530', .25); mh = messing('s2_messing_alt', '#c99648', .26, .12, '#6d4a20', .6); mp = messing('s2_messing_ziffer', '#efbd62', .13, .05, '#c98f3c', .30); eben = M('s2_eben', '#0b0605', .45)
    schrank(h1, h2, maserknolle(), ms, mh); ziffern(mp, eben)
    # je Fach: Schild, Leuchte, Licht (hängt an Z.hell)
    le, (ly, lz, ll) = leuchte_netz(ms, mh); SCH = []; LA = []; LB = []; schraube = Netz('s2_schraube'); schraube.dreh([(0, .0058), (.006, .0052), (.0095, .003), (.0105, 0)], (0, 0, 0), ms, 20, (0, -1, 0)); schraube.box((.017, .0012, .0026), (0, -.0060, 0), eben, 0, (0, .5, 0)); schraube = schraube.netz()
    for nr in range(1, 13):
        x, z = fach_ort(nr); o = schild(nr); o.location = (x, YF, z - .121)
        for sx in (-1, 1): q = link(bpy.data.objects.new('s2_schraube', schraube)); q.location = (x + sx * .405, YF - .012, z - .121); q.rotation_euler = (0, nr * 1.7 + sx, 0)
        link(bpy.data.objects.new('s2_leuchte', le)).location = (x, 0, z + H)
        gl = _glueh(f's2_rohr_{nr}', '#ffd49a', 1.); r = Netz('s2_rohr'); r.zyl((x - ll + .014, ly, z + H + lz - .006), (x + ll - .014, ly, z + H + lz - .006), .0135, gl, 16); r = r.fertig(); r.visible_shadow = r.visible_diffuse = False
        a = area('s2_leuchte', (x, ly - .004, z + H + lz - .012), (x, ly + .012, z), .84, 1., srgb('#ffd3a0')[:3], .02, math.radians(165)); a.visible_camera = a.visible_glossy = False
        v = P1 - Vector((x, YF, z - .121)); v = Vector((-v.x * .8, v.y, -v.z)).normalized(); b = area('s2_schildlicht', Vector((x, YF, z - .121)) + Vector((v.x * 1.7, v.y * 1.7, v.z * 1.7 + .30)), (x, YF, z - .121), 1.0, 1., srgb('#ffe0b4')[:3], .22, math.radians(60)); b.visible_camera = False
        k = next(n for n in gl.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; SCH.append((nr, k, a.data, b.data)); LA.append(a); LB.append(b); vals += [(k, 'default_value'), (a.data, 'energy'), (b.data, 'energy')]
    # Zimmer
    raum_bild(Vector((0, 0, 5.0))); parkett(nussbaum('s2_parkett', ((.18, '#0c0705'), (.42, '#1d120c'), (.6, '#2d1d13'), (.82, '#46301f')), .32, .28, .3, '#3f2a1c'))
    # Raumlicht: warmes Streiflicht von rechts oben (Kronleuchter), kühler Schein vom Fenster links, Streiflicht der Jahreszahl
    L = []
    def li(name, *a, glanz=True, **k): o = area(name, *a, **k); o.visible_camera = False; o.visible_glossy = glanz; L.append(o); return o
    li('s2_streif', (8.8, -5.2, 10.), (-.2, 0, 3.6), 2.4, 520, srgb('#ffdcb4')[:3], spread=math.radians(60)); li('s2_fuell', (-4., -15., 7.), (0, 0, 3), 6., 60, srgb('#ffd8b0')[:3], spread=math.radians(80)); li('s2_kuehl', (-9., -2.2, 7.5), (0, 0, 3.4), 2.2, 170, srgb('#86a8ff')[:3], spread=math.radians(70)); li('s2_kuehl2', (-8., 6., 8.), (-2., .5, 3.5), 2.5, 160, srgb('#7fa4ff')[:3])
    li('s2_kopf', (0, -.62, 7.52), (0, -.03, 6.50), 3.5, 26, srgb('#ffd9a0')[:3], size_y=.05, spread=math.radians(120), glanz=False)
    # Spiegelbild für die Messingziffern: eine Tafel mit Verlauf und Lichtstreifen hinter der Kamera, nur in Spiegelungen zu sehen; sie wandert und zieht dabei einen Glanz über die 2026
    m = bpy.data.materials.new('s2_glanz'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; K = nt.links; o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); tc = N.new('ShaderNodeTexCoord'); sp = xyz(nt, tc.outputs['Object']); d = rech(nt, 'MULTIPLY_ADD', sp[2], .55, sp[0])
    def band(x0, br, st): return rech(nt, 'MULTIPLY', _bereich(nt, rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', d, x0)), br, br * .2), st)
    K.new(rech(nt, 'ADD', rech(nt, 'ADD', band(0., 1.3, 3.4), band(-9., 1.1, 2.6)), rech(nt, 'ADD', band(-10.6, .35, 1.6), _bereich(nt, sp[2], -1.5, 1.3, .07, 1.05))), e.inputs[1]); e.inputs[0].default_value = srgb('#ffe3b8'); K.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    me = bpy.data.meshes.new('s2_glanz'); me.from_pydata([(-34, 0, -3.5), (24, 0, -3.5), (24, 0, 4.5), (-34, 0, 4.5)], [], [(0, 1, 2, 3)]); me.materials.append(m); gt = link(bpy.data.objects.new('s2_glanz', me)); gt.location = (0, -15.5, 10.5); gt.visible_camera = gt.visible_diffuse = gt.visible_shadow = False; mov.append(gt)
    st = staub([fahrt(t, april)[0] for t in np.arange(0, 9, .04)]); mov += st
    nur_schrank(L + LA); nur_schrank(LB, ('s2_schild', 's2_schraube'))
    def pose(t):
        for m in G: m.licht(Z.hell(m.nr, t)); m.pose(t - Z.APRIL0 if m.nr == 4 else t - 4.5 - (m.nr * .73) % 3)
        for nr, k, a, b in SCH: q = Z.hell(nr, t); k.default_value = .02 + 5. * q; a.energy = 4.6 * q; b.energy = 2.4 * q + .6
        gt.location.x = 2.6 + 2.2 * t
        for i, o in enumerate(st): o.location = (.10 * math.sin(t * .31 + i * 2.1), .08 * math.sin(t * .23 + i), .12 * math.sin(t * .17 + i * 1.3) - .012 * t)
        p, z, u, l, fo, bl = fahrt(t, april); blick(cam, p, z, u, l); cam.data.dof.focus_distance = fo; cam.data.dof.aperture_fstop = bl
    pose(0); return sammeln(pose, G, mov, vals)

# ---------- eigene Aufrufe ----------
def raum_backen(w=1360, spp=48):
    """Bibliothek eines Sammlers bei Nacht: links ein hohes Sprossenfenster im blauen Restlicht, rechts Bücherwände mit Galerie, dazu warme Lampen. Mit weit offener Blende gerendert."""
    h = round(w * RH / RB); reset(w, h, spp, 25); world(None, .05, color='#3a4660'); s = bpy.context.scene; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; R_ = random.Random(3); q = (RY + 13.4)
    cam = camera(36 / (2 * RH / 2 / q), .32); blick(cam, (0, -13.4, 5.0), (0, 0, 5.0)); cam.data.dof.focus_distance = 15.; Y = 25.
    holz = mat('h', '#3a2212', .4, coat=.3, noise=.1, nscale=3); n = Netz('regal'); FB = [mat(f'b{i}', c, .6, noise=.15, nscale=20) for i, c in enumerate(('#5b1f1a', '#24382c', '#7a5a2c', '#2a2f45', '#8b7a5c', '#3d1a14', '#6b3b1e', '#a08a62', '#1f2a2e', '#4a2b18'))]; gold = mat('g', '#c9973f', .3, 1.)
    def regal(x0, x1, z0, z1):
        n.box((x1 - x0, .15, z1 - z0), ((x0 + x1) / 2, Y + 1.5, (z0 + z1) / 2), holz); k = max(1, round((x1 - x0) / 2.9)); br = (x1 - x0) / k
        for i in range(k + 1): n.box((.26, 1.6, z1 - z0), (x0 + i * br, Y + .7, (z0 + z1) / 2), holz, .04)
        z = z0
        while z < z1 - .8:
            n.box((x1 - x0, 1.5, .10), ((x0 + x1) / 2, Y + .75, z), holz)
            for i in range(k):
                x = x0 + i * br + .18
                while x < x0 + (i + 1) * br - .32:
                    b_ = R_.uniform(.09, .24); hh = R_.uniform(.72, 1.02)
                    if R_.random() < .07: x += R_.uniform(.15, .5); continue
                    f = FB[R_.randrange(len(FB))]; n.box((b_ * .94, .9, hh), (x + b_ / 2, Y + .62, z + .06 + hh / 2), f, .02)
                    if R_.random() < .5: n.box((b_ * .96, .02, .03), (x + b_ / 2, Y + .16, z + .06 + hh * .8), gold)
                    x += b_
            z += 1.32
    regal(3.6, 21., BODEN, 9.6); regal(-5.6, 21., 11.2, 20.); regal(-21., -9.6, BODEN, 9.6); regal(-21., -9.6, 11.2, 20.)
    n.box((44, .3, 24), (0, Y + 2.2, 9), mat('w', '#33251a', .8)); n.box((18., 2.6, .35), (12.5, Y - .6, 10.3), holz, .05); n.box((11.4, 2.6, .35), (-15.3, Y - .6, 10.3), holz, .05)
    for x in np.arange(3.8, 21, .42): n.zyl((x, Y - 1.8, 10.5), (x, Y - 1.8, 12.), .035, gold, 8)
    n.box((17.6, .14, .12), (12.4, Y - 1.8, 12.), holz, .03); n.box((46, 30, .3), (0, 12, 20.5), mat('d', '#2a1d14', .8))
    for x in np.arange(-22, 23, 3.4): n.box((.5, 30, .5), (x, 12, 20.1), holz, .05)
    # Fenster links mit Sprossen, Bogen und Vorhang
    xf, bf = -7.6, 2.5; blau = verl = bpy.data.materials.new('nacht'); nt, b = nodes(verl); tc = nt.nodes.new('ShaderNodeTexCoord'); g = xyz(nt, tc.outputs['Object']); L = nt.links; L.new(_misch(nt, _bereich(nt, g[2], -1., 15.), '#6d86b8', '#16264a'), b.inputs['Emission Color']); L.new(_rau(nt, tc.outputs['Object'], .5, 4, .3, .7, .55, 1.25), b.inputs['Emission Strength']); b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    n.box((bf, .05, 16.5), (xf, Y + .9, 7.), blau); n.zyl((xf, Y + .95, 15.2), (xf, Y + .85, 15.2), bf / 2, blau, 48)
    for x in np.linspace(xf - bf / 2, xf + bf / 2, 4): n.box((.13, .3, 18.), (x, Y + .7, 7.6), holz)
    for z in np.arange(-.5, 17, 2.1): n.box((bf, .3, .14), (xf, Y + .7, z), holz)
    stoff = mat('v', '#4a1512', .85, sheen=.5)
    for sx in (-1, 1):
        P = [(xf + sx * (bf / 2 + .35) + .4 * u, Y - .1 + .28 * math.sin(u * 19)) for u in np.linspace(-1, 1, 90)]; n.add([(x, y, z) for z in (BODEN, 18.) for x, y in P], [(i, i + 1, 91 + i, 90 + i) for i in range(89)], stoff, True)
    n.fertig(); b = Netz('boden'); b.box((60, 60, .1), (0, 10, BODEN - .05), mat('bo', '#2b1a10', .28, coat=.4, noise=.08, nscale=2)); b.fertig()
    # Lampen: Tischlampen, Kugelleuchter, Bilderleuchten an den Regalen, eine beleuchtete Vitrine
    def lampe(x, y, z, r, st, f='#ffb45e'): k = Netz('l'); k.dreh([(r * .55, r * .55), (r, -r * .5), (r, -r * .52), (r * .55, r * .53)], (x, y, z), emis(f'e{x}{z}', f, st)[0], 32); k.zyl((x, y, z - r * 3), (x, y, z), r * .07, gold); k.zyl((x, y, z - r * 3.05), (x, y, z - r * 2.95), r * .5, gold); k.fertig(); l = bpy.data.lights.new('p', 'POINT'); l.energy = st * r * r * 300; l.color = srgb('#ffb066')[:3]; l.shadow_soft_size = r * .5; o = link(bpy.data.objects.new('p', l)); o.location = (x, y - r * 1.6, z)
    lampe(7.0, Y - 3.2, 3.4, .70, 4.); lampe(-5.4, Y - 1.5, 6.6, .34, 5.); lampe(13.5, Y - 4., 3.6, .9, 4.); [lampe(x, Y - 1.2, 15.6, .34, 5.) for x in (-12.5, -4., 0., 4., 8., 12.)]; [lampe(x, Y - 1.2, 8.7, .26, 5.) for x in (5.4, 8.6, 12.)]
    n = Netz('tisch'); n.box((5., 2.4, .2), (8., Y - 3.2, .72), holz, .05); [n.zyl((x, y, BODEN), (x, y, .7), .12, holz) for x in (5.8, 10.2) for y in (Y - 4.2, Y - 2.2)]
    for i in range(7): n.box((R_.uniform(.9, 1.3), .9, .16), (9.4 + R_.uniform(-.1, .1), Y - 3.3, .92 + i * .17), FB[i], .02, (0, 0, R_.uniform(-.2, .2)))
    n.fertig(); k = Netz('leuchter'); bi = emis('birne', '#ffc77e', 16.)[0]
    for i in range(12): a = TAU * i / 12; k.zyl((2.7 + 1.3 * math.cos(a), 13 + 1.3 * math.sin(a), 13.9), (2.7 + 1.3 * math.cos(a), 13 + 1.3 * math.sin(a), 14.15), .07, bi, 12)
    k.ring(1.3, (2.7, 13, 13.8), gold, .05, 48, 8, (0, 0, 1)); k.zyl((2.7, 13, 13.8), (2.7, 13, 20), .05, gold); k.fertig()
    l = bpy.data.lights.new('p', 'POINT'); l.energy = 2600; l.color = srgb('#ffb870')[:3]; l.shadow_soft_size = 1.; link(bpy.data.objects.new('p', l)).location = (2.7, 13, 13.2); area('mond', (-9, Y - .3, 9), (-3, 6, -1.7), 5, 700, srgb('#7fa0ff')[:3], 12)
    s.render.threads_mode = 'FIXED'; s.render.threads = 2; f = '/tmp/claude-0/s/292135342584/scratchpad/rb/t_s2_kasten/raum.png' if os.path.isdir('/tmp/claude-0/s/292135342584') else f'{D}/s2_raum.png'; print('Zimmer', round(render(f), 1), 's'); a = np.asarray(Image.open(f).convert('RGB'), np.float32) / 255
    a = np.stack([gaussian_filter(a[..., i], w * .0012) for i in range(3)], -1); a += np.random.default_rng(1).normal(0, .004, a.shape); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{D}/s2_raum.jpg', quality=93)
if __name__ == '__main__':
    if sys.argv[1] == 'raum': P_ = platz(); raum_backen()
