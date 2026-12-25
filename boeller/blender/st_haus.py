"""Station „Haus mit 100 Fenstern“: 10 Reihen zu 10 Fenstern, jedes Fenster ist ein Prozent der Befragten.
Reihenweise von unten nach oben und von links nach rechts: 62 warm, 28 kühl blau, die oberste Reihe gedimmt grau.
Die Zimmer sind echte kleine Räume mit eingebackenem Licht je Eckpunkt; ihre Helligkeit hängt nur an drei Werten (warm, blau, grau), keine Lampe je Fenster."""
from st_basis import *
from g_teile import _map, _rau, _bump, _mal, _misch, _bereich, _tex
NX, NZ = 10, 10
BR, TI, EG, AT = 12.0, 5.2, 2.90, .62            # Breite, Tiefe, Erdgeschoss, Attika
PX_, PZ_, MITTE, BAND = 1.09, 1.33, .20, .12     # Raster, Zugabe in der Mittelachse und über der fünften Reihe
FW, FH = .82, .98                                # lichte Fensteröffnung
WD = .26                                         # Wanddicke
HO = EG + NZ * PZ_ + BAND + AT                   # Oberkante Attika
N_WARM, N_BLAU, N_GRAU = 62, 28, 10
WEICH = 7.                                       # so viele Fenster sind beim Angehen gleichzeitig unterwegs
def zelle(n):
    """Fenster n = 0 … 99: Mitte x, Unterkante z der Öffnung"""
    i, j = n % NX, n // NX; return (i - 4.5) * PX_ + (MITTE / 2 if i >= 5 else -MITTE / 2), EG + j * PZ_ + (BAND if j >= 5 else 0) + .20
OEFF = [(zelle(n)[0] - FW / 2, zelle(n)[0] + FW / 2, zelle(n)[1], zelle(n)[1] + FH) for n in range(100)]

def putz(name, c, c2, fuss, gr=1.):
    """Putz in Hauskoordinaten (wächst mit dem Maßstab), feine Laufspuren, unten etwas dunkler"""
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _misch(nt, _rau(nt, _map(nt, (1.7, 1.7, .16)), 1.3, 5, .40, .74), c, c2); k = _mal(nt, k, _rau(nt, o, .35, 3, .3, .7, .92, 1.06)); s = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(o, s.inputs[0]); k = _misch(nt, _bereich(nt, s.outputs[2], 1.0, .02, 0, .6), k, fuss)
        L.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .88; L.new(_bump(nt, _tex(nt, 'putz_h', _map(nt, (.5, .5, .5)), False, True), .55, .006 * gr), b.inputs['Normal'])
    return G_(name, f)
def scheiben_mat():
    """dünne Scheibe: durchsichtig mit Spiegelung nach Blickwinkel, leicht welliges Glas"""
    m = bpy.data.materials.get('haus_scheibe')
    if m: return m
    m = bpy.data.materials.new('haus_scheibe'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); mi = N.new('ShaderNodeMixShader'); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.93, .96, .95, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .04; fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = .9; k.inputs[2].default_value = .012; L.new(fr.outputs[0], k.inputs[0]); L.new(k.outputs[0], mi.inputs[0]); L.new(t.outputs[0], mi.inputs[1]); L.new(g.outputs[0], mi.inputs[2])
    # Hauch von Nachthimmel auf dem Glas, damit dunkle Fenster nicht wie schwarze Löcher wirken
    e = N.new('ShaderNodeEmission'); L.new(_misch(nt, _rau(nt, _map(nt, (.45, .45, 1.4)), 1., 2, .3, .7), (.003, .006, .015, 1), (.012, .023, .050, 1)), e.inputs[0]); ad = N.new('ShaderNodeAddShader'); L.new(mi.outputs[0], ad.inputs[0]); L.new(e.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 1.7, 2, .2, .8), .05, .02), g.inputs['Normal']); return m
def zimmer_mat():
    """Eigenlicht der Zimmer. Attribute: Col = gebackene Farbe, nr = laufende Nummer in der Gruppe, art = (warm, blau, grau), hell = Eigenheit des Zimmers"""
    m = bpy.data.materials.new('zimmer'); nt, b = nodes(m); N, L = nt.nodes, nt.links; m.cycles.emission_sampling = 'NONE'
    def attr(n): a = N.new('ShaderNodeAttribute'); a.attribute_name = n; return a
    def ma(op, *v):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, x in enumerate(v):
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: L.new(x, q.inputs[i])
        return q.outputs[0]
    col, nr, art, he = attr('Col').outputs['Color'], attr('nr').outputs['Fac'], attr('art').outputs['Color'], attr('hell').outputs['Fac']; sp = N.new('ShaderNodeSeparateColor'); L.new(art, sp.inputs[0]); W, st = {}, []
    for i, (n, anz) in enumerate((('warm', N_WARM), ('blau', N_BLAU), ('grau', N_GRAU))):
        v = N.new('ShaderNodeValue'); v.name = v.label = n; v.outputs[0].default_value = 0.; W[n] = v.outputs[0]
        u = ma('DIVIDE', ma('SUBTRACT', ma('MULTIPLY', v.outputs[0], (anz + WEICH) / anz), nr), WEICH); st.append(ma('MULTIPLY', _bereich(nt, u, 0., 1.), sp.outputs[i]))
    bw = N.new('ShaderNodeRGBToBW'); L.new(col, bw.inputs[0]); summe = None
    for q, ton, kraft, eigen in zip(st, ((1., .47, .13), (.05, .22, 1.), (.62, .70, .80)), (2.6, 3.0, .52), (.80, .22, .15)):
        f = _misch(nt, eigen, bw.outputs[0], col); t = N.new('ShaderNodeVectorMath'); t.operation = 'MULTIPLY'; L.new(f, t.inputs[0]); t.inputs[1].default_value = ton; e = _mal(nt, t.outputs[0], ma('MULTIPLY', ma('MULTIPLY', q, kraft), he))
        if summe is None: summe = e
        else: a = N.new('ShaderNodeVectorMath'); a.operation = 'ADD'; L.new(summe, a.inputs[0]); L.new(e, a.inputs[1]); summe = a.outputs[0]
    L.new(summe, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.; L.new(_mal(nt, col, c_wert(nt, .30)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1; return m, W
def c_wert(nt, v): n = nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v; return n.outputs[0]

class Zimmer:
    """sammelt die Einrichtung aller Zimmer in einem Netz; jede Farbe wird mit dem Licht der Zimmerlampe verrechnet"""
    def __init__(s): s.V, s.F, s.C, s.N, s.G, s.n = [], [], [], [], [], 0
    def raum(s, n, L, k=1.): s.nr, s.L, s.k = n, np.array(L, float), k
    def add(s, V, F, c, eigen=0., glatt=False):
        """c = Farbe (Hex, RGB oder je Eckpunkt); eigen = selbst leuchtend statt beleuchtet"""
        V = np.asarray(V, float).reshape(-1, 3); c = np.array(srgb(c)[:3]) if isinstance(c, str) else np.asarray(c, float); c = np.broadcast_to(c, V.shape); d2 = ((V - s.L) ** 2).sum(1); li = eigen if eigen else .20 + .95 / (1 + d2 / .16)
        s.V.append(V); s.C.append(c * np.reshape(li, (-1, 1)) * s.k); s.N.append(np.full(len(V), s.nr)); s.F += [tuple(i + s.n for i in f) for f in F]; s.G += [glatt] * len(F); s.n += len(V)
    def feld(s, o, u, v, c, nu=8, nv=8, **k):
        a, b = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); o, u, v = (np.array(q, float) for q in (o, u, v)); P = o + a.reshape(-1, 1) * u + b.reshape(-1, 1) * v; s.add(P, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], c, **k)
    def kiste(s, g, m, c, **k):
        x, y, z = np.array(g) / 2; V = np.array([(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]) + np.array(m); s.add(V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, **k)
    def rund(s, prof, o, c, n=16, **k):
        a = np.arange(n) / n * TAU; V = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, z)], 1) for r, z in prof]) + np.array(o); s.add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], c, glatt=True, **k)
    def vorhang(s, x0, x1, z0, z1, y, c, falten, amp=.022, ph=0., raff=0., tr=.62):
        """Stoffbahn mit Falten; raff = nach unten zur Außenseite gerafft (−1 links, 1 rechts). Durchleuchtet: Täler dunkler, oben etwas heller"""
        nu, nv = int(falten * 8), 8; V, C = [], []; b = np.array(srgb(c)[:3])
        for j in range(nv + 1):
            q = j / nv; z = z0 + (z1 - z0) * q; h = 1 - .42 * abs(raff) * math.sin(math.pi * min(1., (1 - q) * 1.25)) if raff else 1.
            for i in range(nu + 1):
                u = i / nu; w = u * falten * TAU + ph; x = x0 + (x1 - x0) * u; x = x0 + (x - x0) * h if raff < 0 else x1 - (x1 - x) * h if raff > 0 else x; V.append((x + .008 * math.sin(w * 1.0 + q * 2), y + amp * math.sin(w + .5 * math.sin(q * 3 + ph)), z)); C.append(b * tr * (.72 + .30 * math.sin(w + .9)) * (.78 + .30 * q))
        s.add(V, [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], np.array(C), eigen=1., glatt=True)
    def pflanze(s, r, o, h, c, art=0):
        """Topfpflanze: 0 = schmale Blätter nach oben, 1 = runde Blätter an Stielen, 2 = Hängepflanze"""
        x, y, z = o; s.rund([(0, 0), (.045, 0), (.062, .10), (.055, .10), (0, .09)], o, r.choice(['#c8c2b6', '#9a5a40', '#54606a']), 14); V, F = [], []; b = np.array(srgb(c)[:3]); C = []
        for i in range(13 if art else 11):
            a = r.uniform(0, TAU); n = r.uniform(.10, .55) if art == 0 else r.uniform(.3, 1.0); L_ = h * r.uniform(.65, 1.); d = np.array((math.cos(a) * n, math.sin(a) * n * .5, 1.)); d /= np.linalg.norm(d); q = np.array((-math.sin(a), math.cos(a), 0.)); p = np.array((x, y, z + .09)); w = (.016 if art == 0 else .045) * (h / .4) ** .5; f = r.uniform(.6, 1.15); K = 6; b0 = len(V)
            for k in range(K + 1):
                t = k / K; pr = math.sin(math.pi * min(1, .12 + .88 * t)) ** .8 if art == 0 else (0.10 if t < .55 else math.sin(math.pi * (t - .55) / .45 * .94 + .16)); g = np.array((math.cos(a), math.sin(a) * .5, 0)) * .30 * h * t * t - np.array((0, 0, .26 * h * t * t * n * 1.6)); m = p + d * L_ * t + g; V += [m - q * w * pr, m + q * w * pr]; C += [b * f * (.6 + .5 * t)] * 2
            F += [(b0 + 2 * k, b0 + 2 * k + 1, b0 + 2 * k + 3, b0 + 2 * k + 2) for k in range(K)]
        V = np.array(V); V[:, 1] = np.minimum(V[:, 1], y + .30); V[:, 1] = np.maximum(V[:, 1], y - .05); s.add(V, F, np.array(C))
    def mensch(s, wer, lage_, x, y, zf, boden, rz, gr=.74, c=.16):
        """Umriss einer Figur; alles unter dem Zimmerboden fällt weg"""
        I, col, _, _ = _figur(wer); P = punkte(wer, lage_) * gr; c_, s_ = math.cos(rz), math.sin(rz); P = np.stack([P[:, 0] * c_ - P[:, 1] * s_ + x, P[:, 0] * s_ + P[:, 1] * c_ + y, P[:, 2] + zf], 1); F = I[(P[I][:, :, 2] > boden + .004).all(1)]; u, inv = np.unique(F, return_inverse=True); s.add(P[u], [tuple(f) for f in inv.reshape(-1, 3).tolist()], np.clip(col[u] * .6 + .02, 0, 1) * c * 2.2, glatt=True)
    def fertig(s, m):
        me = bpy.data.meshes.new('zimmer'); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F); me.polygons.foreach_set('use_smooth', s.G); me.materials.append(m); n = np.concatenate(s.N); C = np.concatenate(s.C)
        a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel()); g = np.where(n < N_WARM, 0, np.where(n < N_WARM + N_BLAU, 1, 2)); a = me.attributes.new('nr', 'FLOAT', 'POINT'); a.data.foreach_set('value', (n - np.array([0, N_WARM, N_WARM + N_BLAU])[g]).astype(np.float32))
        K = np.zeros((len(n), 4), np.float32); K[np.arange(len(n)), g] = 1; a = me.attributes.new('art', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', K.ravel()); r = rng(77).uniform(.84, 1.12, 100); a = me.attributes.new('hell', 'FLOAT', 'POINT'); a.data.foreach_set('value', r[n.astype(int)].astype(np.float32)); me.update(); return link(bpy.data.objects.new('zimmer', me))
def _figur(wer):
    from figuren import _daten
    return _daten(wer)

class Haus100(Station):
    masse = (12.2, 6.7, 17.4); ziel = (0, 0, HO / 2 + .1); WERTE = {'warm': 0., 'blau': 0., 'grau': 0.}; dauer = 6.2
    def bau(s):
        s.rohbau(); s.fenster(); s.eingang(); s.garten(); zi = s.zimmer(); m, W = zimmer_mat(); s.an(zi.fertig(m)); s.W = W; s.vals = [(W[k], 'default_value') for k in ('warm', 'blau', 'grau')]
    # ---------- Baukörper ----------
    def rohbau(s):
        b = Bau('haus'); wa = putz('haus_putz', '#6f7276', '#5f6266', '#4a4b4d', s.gross); fa = putz('haus_fasche', '#8f9194', '#808386', '#626467', s.gross); so = M('haus_sockel', '#5d5f63', .78, bump=.35, bscale=26); ble = M('haus_blech', '#70777d', .38, metal=.9, noise=.08, nscale=5); st = M('haus_bank', '#b9bbba', .42, metal=.35, noise=.08, nscale=8)
        wand(b, BR, EG, [(-.78, .78, 0, 2.30)], wa, WD); X0 = b.X; b.X = Matrix.Translation((0, 0, EG)); wand(b, BR, HO - AT - EG, [(a, c, z0 - EG, z1 - EG) for a, c, z0, z1 in OEFF], wa, WD); b.X = X0
        b.box((BR, WD, AT), (0, WD / 2, HO - AT / 2), wa); b.box((BR, TI - WD, .20), (0, WD + (TI - WD) / 2, HO - AT + .10), so)                             # Attika vorn, Dachfläche
        for q in (-1, 1): b.box((.30, TI - WD, HO), (q * (BR / 2 - .15), WD + (TI - WD) / 2, HO / 2), wa)
        b.box((BR - .6, .25, HO), (0, TI - .125, HO / 2), wa)
        # Blechkante mit Tropfnase, Stöße alle 2 m
        k = .36
        for x in np.arange(-5, 6, 2.): b.box((1.992, k, .055), (x, k / 2 - .07, HO + .0275), ble, .008); b.box((1.992, .016, .13), (x, -.066, HO - .045), ble, .005)
        for q in (-1, 1): b.box((k, TI - k + .06, .055), (q * (BR / 2 + .07 - k / 2), k - .062 + (TI - k + .06) / 2, HO + .0275), ble, .008); b.box((.016, TI + .1, .13), (q * (BR / 2 + .066), TI / 2, HO - .045), ble, .005)
        b.box((BR, k, .055), (0, TI + .17, HO + .0275), ble, .008)
        # Gesimse: über dem Erdgeschoss, über der fünften Reihe, unter der Attika
        for z, h, t in ((EG - .06, .16, .085), (EG + 5 * PZ_ + BAND / 2 - .01, .10, .045), (HO - AT + .02, .12, .06)): b.box((BR + .0, t, h), (0, -t / 2 + .004, z), fa, .012); b.box((BR + .0, t + .03, .02), (0, -(t + .03) / 2 + .004, z + h / 2 + .012), ble, .004)
        # Lisenen an den Rändern und Schattenfuge in der Mittelachse
        for q in (-1, 1): b.box((.17, .03, HO - AT - EG - .08), (q * (BR / 2 - .085), -.011, (HO - AT + EG) / 2 + .0), fa, .006)
        for a, c, z0, z1 in OEFF:                               # Putzfaschen und Fensterbänke
            f = .065
            for q in (-1, 1): b.box((f, .022, z1 - z0 + f), ((a if q < 0 else c) + q * f / 2, -.007, (z0 + z1 + f) / 2), fa, .004)
            b.box((c - a, .022, f), ((a + c) / 2, -.007, z1 + f / 2), fa, .004); b.box((c - a + .20, .20, .030), ((a + c) / 2, .004, z0 - .017), st, .006, (.05, 0, 0)); b.box((c - a + .20, .014, .052), ((a + c) / 2, -.092, z0 - .036), st, .004); [b.box((.014, .19, .05), ((a if q < 0 else c) + q * .098, .002, z0 + .002), st, .003) for q in (-1, 1)]
        # Erdgeschoss: Quaderputz mit Fugen, davor der Sockel
        TX = 1.02
        for q in (-1, 1):
            for r in range(6):
                z = .50 + r * .375; x = TX; w = 0
                while x < BR / 2 - .02:
                    w = min(1.02 if (r % 2 or x > TX + .01) else .51, BR / 2 - x); w = BR / 2 - x if BR / 2 - x - w < .3 else w; b.box((w - .016, .05, .359), (q * (x + w / 2), -.016, z + .1875), fa, .012); x += w
            b.box((BR / 2 - TX + .02, .09, .48), (q * (BR / 2 + TX) / 2, -.032, .24), so, .014)
        # Regenrohre mit Kästen, Schellen und Standrohr
        zi = M('haus_zink', '#8e979c', .36, metal=.9, noise=.10, nscale=7)
        for q in (-1, 1):
            x = q * (BR / 2 - .30); b.box((.26, .19, .24), (x, -.125, HO - AT - .22), zi, .02); b.box((.30, .22, .03), (x, -.125, HO - AT - .09), zi, .008); b.zyl((x, -.125, .75), (x, -.125, HO - AT - .33), .048, zi, 18); b.zyl((x, -.125, .0), (x, -.125, .80), .060, M('haus_guss', '#3d4246', .5, metal=.6), 18); b.zug([(x, -.125, HO - AT - .16), (x, -.05, HO - AT - .02), (x, .10, HO - AT + .06)], .045, zi, 12)
            for z in np.arange(1.6, HO - AT - .6, 1.33 * 1.5): b.zyl((x, -.125, z - .02), (x, -.125, z + .02), .058, ble, 18); b.zyl((x, -.13, z), (x, .02, z), .012, ble, 8); b.zyl((x, -.125, z + .60), (x, -.125, z + .64), .053, zi, 18)
        # Dachaufbauten: Treppenhauskopf mittig, Lüfter und Geländer links und rechts gleich
        b.box((2.6, 1.7, .80), (0, 2.9, HO - .10), wa, .01); b.box((2.8, 1.9, .07), (0, 2.9, HO + .335), ble, .01)
        for q in (-1, 1):
            for x in (2.6, 4.1): b.zyl((q * x, 2.6, HO - AT + .1), (q * x, 2.6, HO + .30), .11, zi, 20); b.dreh([(0, .17), (.17, .10), (.19, .05), (.17, .05)], (q * x, 2.6, HO + .30), zi, 20)
        s.an(b.fertig())
    # ---------- Fensterrahmen und Scheiben ----------
    def fenster(s):
        b = Bau('fenster'); w = M('haus_rahmen', '#dcdad2', .34, coat=.3); du = M('haus_dichtung', '#17181a', .7); gr = M('haus_griff', '#b9bec2', .3, metal=1.); V, F = [], []; r = rng(5)
        for n, (a, c, z0, z1) in enumerate(OEFF):
            m, h, y = (a + c) / 2, (z0 + z1) / 2, .125
            for q in (-1, 1): b.box((.050, .075, z1 - z0), (m + q * (FW / 2 - .025), y, h), w, .006); b.box((.048, .060, FH - .13), (m + q * (FW / 2 - .078), y - .012, h), w, .009)
            for q in (-1, 1): b.box((FW - .1, .075, .050), (m, y, h + q * (FH / 2 - .025)), w, .006); b.box((FW - .108, .060, .048), (m, y - .012, h + q * (FH / 2 - .078)), w, .009)
            for q in (-1, 1): b.box((.006, .02, FH - .20), (m + q * (FW / 2 - .1045), y - .022, h), du); b.box((FW - .20, .02, .006), (m, y - .022, h + q * (FH / 2 - .1045)), du)
            k = len(V); V += [(m - FW / 2 + .09, y, z0 + .09), (m + FW / 2 - .09, y, z0 + .09), (m + FW / 2 - .09, y + r.uniform(-.004, .004), z1 - .09), (m - FW / 2 + .09, y + r.uniform(-.004, .004), z1 - .09)]; F.append((k, k + 1, k + 2, k + 3))
        s.an(b.fertig()); me = bpy.data.meshes.new('scheiben'); me.from_pydata(V, [], F); me.materials.append(scheiben_mat()); me.update(); o = s.an(link(bpy.data.objects.new('scheiben', me))); o.visible_shadow = False
    # ---------- Zimmer ----------
    def zimmer(s):
        Z = Zimmer(); r = rng(41); T = 1.05; WF = ['#e9dcc4', '#dfe3da', '#e8d3bd', '#d9dde4', '#efe6d2', '#d8c9b2']; ST = ['#efe6d6', '#d9b48c', '#b9c4b0', '#c98f74', '#e8dccb', '#9fb0bd', '#d8c27a']; HO_ = ['#6b4a30', '#8a6a48', '#4a3a2e', '#d6d0c4']; GR = ['#3f6b35', '#557d3a', '#2f5a3a', '#6d8a45']
        # feste Mischung, damit Vorhänge, Pflanzen, Lampen und Figuren gleichmäßig verteilt sind
        art = np.array([0, 1, 2, 3, 4] * 20); r.shuffle(art); figur = set()
        for j in range(10): figur |= {j * 10 + int(k) for k in r.permutation(10)[:2 if j % 3 == 0 else 1]}
        lagen = ['steht', 'handy', 'arme', 'steht2', 'schaut']; nf = 0
        for n in range(100):
            x, z0 = zelle(n); z1 = z0 + FH; zb, zd, y0, x0, x1 = z0 - .10, z1 + .11, WD + .002, x - .525, x + .525; lx = x + r.uniform(-.24, .24); steh = r.random() < .35; Z.raum(n, (lx, y0 + .55, z0 + .62 if steh else z1 - .16)); wf = WF[r.integers(6)]; y1 = y0 + T
            Z.feld((x0, y1, zb), (x1 - x0, 0, 0), (0, 0, zd - zb), wf, 12, 12); Z.feld((x0, y0, zb), (0, T, 0), (0, 0, zd - zb), wf); Z.feld((x1, y0, zb), (0, T, 0), (0, 0, zd - zb), wf); Z.feld((x0, y0, zb), (x1 - x0, 0, 0), (0, T, 0), HO_[r.integers(3)]); Z.feld((x0, y0, zd), (x1 - x0, 0, 0), (0, T, 0), '#f2efe8')
            # Rückwand: Bild, Regal, Schrank oder Tür
            mo = r.integers(4); q = r.choice([-1, 1]); yb = y1 - .012
            if mo == 0: cx, w_, h_ = x - q * .14, r.uniform(.26, .40), r.uniform(.24, .34); Z.kiste((w_ + .05, .02, h_ + .05), (cx, yb, z0 + .62), HO_[r.integers(4)]); Z.kiste((w_, .02, h_), (cx, yb - .012, z0 + .62), '#efece4'); Z.kiste((w_ * .62, .02, h_ * .6), (cx, yb - .022, z0 + .62), r.choice(['#b5533a', '#3f6f8a', '#c79a3a', '#57724f']))
            elif mo in (1, 2):
                h_ = HO_[r.integers(4)]; cx = x + q * .16
                for k in range(4): Z.kiste((.62, .16, .022), (cx, y1 - .09, z0 + .12 + k * .24), h_)
                for k in (-1, 1): Z.kiste((.022, .16, .95), (cx + k * .31, y1 - .09, z0 + .40), h_)
                for k in range(4):
                    u = cx - .29
                    while u < cx + .24:
                        if r.random() < .18: u += r.uniform(.05, .12); continue
                        w_ = r.uniform(.018, .045); hh = r.uniform(.12, .20); Z.kiste((w_ - .003, .11, hh), (u + w_ / 2, y1 - .10, z0 + .131 + k * .24 + hh / 2), r.choice(['#8a3b2c', '#c9a24a', '#33506b', '#dcd5c6', '#5c6f4a', '#7a5a44', '#a9b3b8'])); u += w_
            else: Z.kiste((.44, .03, 1.02), (x + q * .2, yb, zb + .51), '#cfc7b8'); Z.kiste((.34, .02, .36), (x + q * .2, yb - .02, zb + .72), '#b9b0a0'); Z.kiste((.02, .03, .10), (x + q * .03, yb - .03, zb + .5), '#4b4b4b')
            # Leuchte: Pendel oder Stehlampe
            if steh: Z.rund([(.0, -.14), (.115, -.14), (.075, .08), (0, .08)], (lx, y0 + .72, z0 + .62), '#ffe9c4', 20, eigen=2.1); Z.rund([(.009, zb - z0 - .62), (.009, -.14)], (lx, y0 + .72, z0 + .62), '#3a332c', 8)
            else:
                Z.rund([(.004, .0), (.004, .25)], (lx, y0 + .55, z1 - .12), '#2a2622', 6)
                if r.random() < .5: a_ = np.linspace(-math.pi / 2, math.pi / 2, 9); Z.rund([(.085 * math.cos(t), .085 * math.sin(t)) for t in a_], (lx, y0 + .55, z1 - .19), '#fff0d2', 18, eigen=2.3)
                else: Z.rund([(.13, -.05), (.05, .05), (.02, .07)], (lx, y0 + .55, z1 - .17), r.choice(['#8c3a2a', '#2f4a54', '#c9a24a', '#d8d4ca']), 20); Z.rund([(0, -.046), (.12, -.046)], (lx, y0 + .55, z1 - .17), '#fff0d2', 20, eigen=2.5)
            # Stoff am Fenster
            a_ = art[n]; c = ST[r.integers(len(ST))]; ph = r.uniform(0, 6); yv = y0 + .05
            if n in figur: a_ = 0 if a_ in (1, 3) else a_
            if a_ == 0:
                w_ = r.uniform(.15, .21); Z.vorhang(x - .49, x - .49 + w_ + .07, zb + .01, z1 + .05, yv, c, 3, ph=ph, raff=-1 if r.random() < .4 else 0); Z.vorhang(x + .49 - w_ - .07, x + .49, zb + .01, z1 + .05, yv, c, 3, ph=ph + 2, raff=0)
            elif a_ == 1: Z.vorhang(x - .50, x + .50, z0 + .02, z1 + .05, yv, '#f3ede0', 9, .014, ph, tr=.58)                                                    # Stores über die ganze Breite
            elif a_ == 2:                                                                                                                                        # Rollo, unterschiedlich weit herunter
                h_ = r.uniform(.22, .52); Z.feld((x - .43, yv, z1 + .02 - h_), (.86, 0, 0), (0, 0, h_), np.array(srgb(c)[:3]) * .52, 4, 6, eigen=1.); Z.kiste((.86, .02, .018), (x, yv, z1 + .012 - h_), '#cfc8ba'); Z.kiste((.004, .004, .12), (x, yv - .004, z1 - h_ - .05), '#cfc8ba')
            elif a_ == 3: Z.vorhang(x - .50, x + .10 * q, zb + .01, z1 + .05, yv, c, 6, ph=ph) if q < 0 else Z.vorhang(x + .10 * q, x + .50, zb + .01, z1 + .05, yv, c, 6, ph=ph)   # eine Bahn zugezogen
            # Fensterbrett innen: Pflanzen, Vase
            if a_ != 1:
                Z.kiste((1.0, .15, .025), (x, y0 + .095, z0 + .012), '#e6e1d6'); u = r.random(); fx = x - q * r.uniform(.10, .24)
                if a_ == 3: fx = x - q * .24
                if u < .42: Z.pflanze(r, (fx, y0 + .13, z0 + .026), r.uniform(.26, .46), GR[r.integers(4)], int(r.integers(0, 2)))
                elif u < .56 and n not in figur: [Z.pflanze(r, (fx + d, y0 + .13, z0 + .026), r.uniform(.14, .24), GR[r.integers(4)], int(r.integers(0, 2))) for d in (-.09, .09)]
                elif u < .68: Z.rund([(0, 0), (.035, 0), (.052, .06), (.03, .14), (.036, .18), (.03, .18)], (fx, y0 + .13, z0 + .026), r.choice(['#4d6f86', '#b26a4a', '#e2dccf']), 18)
            if n in figur: Z.mensch(f'p{nf % 10}', lagen[nf % 5], x + (q * .06 if a_ != 2 else 0), y0 + .42, z0 - .52 - (.10 if a_ == 2 else 0), zb, r.uniform(-.9, .9)); nf += 1
        return Z
    # ---------- Eingang ----------
    def eingang(s):
        b = Bau('eingang'); ho = M('haus_tuer', '#3b2a20', .38, coat=.35, noise=.08, nscale=9); fa = M('haus_portal', '#b7b1a5', .72, bump=.2, bscale=30); ed = brushed('haus_edel', '#b9bec4', .28, 2); an = M('haus_anthrazit', '#2b2f34', .38, metal=.7, noise=.06); sto = M('haus_stufe', '#85868a', .7, bump=.25, bscale=24); du = M('haus_dichtung', '#17181a', .7)
        for q in (-1, 1): b.box((.24, .18, 2.30), (q * .90, -.035, 1.15), fa, .015); b.box((.02, WD, 2.30), (q * .775, WD / 2 + .002, 1.15), fa)
        b.box((2.04, .18, .14), (0, -.035, 2.372), fa, .015); b.box((1.60, .03, 2.34), (0, .24, 1.15), du)
        for q in (-1, 1): b.box((.07, .11, 2.05), (q * .73, .12, 1.265), an, .008)
        b.box((1.53, .11, .06), (0, .12, 2.262), an, .008); mg = nurkamera('haus_milchglas', '#ffc27e', 1.1)[0]
        for q in (-1, 1):                                       # zwei Türblätter, Glasschlitz und Stoßgriff
            b.box((.055, .06, 1.96), (q * .032, .14, 1.25), ho, .008); b.box((.48, .06, 1.96), (q * .450, .14, 1.25), ho, .008); [b.box((.15, .058, h), (q * .134, .14, z), ho, .004) for h, z in ((.36, .45), (.22, 2.12))]
            for k in range(4): b.box((.42, .008, .010), (q * .452, .1085, .72 + k * .39), du)
            b.zyl((q * .275, .045, .80), (q * .275, .045, 1.80), .017, ed, 14); [b.zyl((q * .275, .045, z), (q * .275, .12, z), .010, ed, 10) for z in (.90, 1.70)]
            b.box((.40, .008, .17), (q * .452, .1075, .40), ed, .003); s.an(uvflaeche('milchglas', [(q * .134 - .075, .150, .62), (q * .134 + .075, .150, .62), (q * .134 + .075, .150, 2.02), (q * .134 - .075, .150, 2.02)], mg))
        b.box((2.5, .95, .12), (0, -.46, .06), sto, .012); b.box((2.1, .62, .12), (0, -.30, .18), sto, .012); b.box((1.55, WD, .24), (0, WD / 2 + .015, .12), sto); b.box((1.1, .40, .02), (0, -.33, .25), M('haus_matte', '#1d1f22', .95, bump=.6, bscale=80), .004)
        # Vordach: schmale Platte an zwei Zugstangen, darauf die Hausnummer
        b.box((2.6, 1.05, .075), (0, -.62, 2.480), an, .012); b.box((2.48, .93, .012), (0, -.62, 2.440), M('haus_untersicht', '#d9d6cd', .6), .003)
        for q in (-1, 1): b.zyl((q * 1.16, -1.04, 2.51), (q * 1.16, -.07, 2.80), .010, ed, 10); b.zyl((q * 1.16, -.10, 2.80), (q * 1.16, -.05, 2.80), .035, ed, 16)
        # Wandleuchten und Klingeltableau, beidseitig gleich
        le = nurkamera('haus_leuchte', '#ffc98a', 2.2)[0]
        for q in (-1, 1): b.box((.10, .10, .34), (q * 1.36, -.115, 1.95), an, .010); b.box((.20, .02, .30), (q * 1.36, -.052, 1.30), ed, .004); s.an(uvflaeche('leuchte', [(q * 1.36 - .04, -.1665, 1.83), (q * 1.36 + .04, -.1665, 1.83), (q * 1.36 + .04, -.1665, 2.07), (q * 1.36 - .04, -.1665, 2.07)], le)); [b.zyl((q * 1.36 + dx, -.066, 1.20 + dz), (q * 1.36 + dx, -.058, 1.20 + dz), .010, an, 12) for dx in (-.05, .05) for dz in (0, .07, .14, .21)]
        s.an(b.fertig()); z = s.an(text3d('100', .40, M('haus_nummer', '#e4e6e8', .3, metal=.6), .022, .004, IT8)); z.data.align_y = 'BOTTOM_BASELINE'; z.location = (0, -1.05, 2.524)
        l = s.lampe('SPOT', (0, -.62, 2.42), (0, -.40, 0), 45, (1., .80, .56), .22, 2.4, .8)[1]
    def garten(s):
        hk = hecke_netz(4.05, .60, .62, 5200, 11); kan = M('haus_kante', '#7b7c7e', .8, bump=.3, bscale=30); er = M('haus_erde', '#241c15', .95); b = Bau('beet')
        for q in (-1, 1):
            o = s.an(link(bpy.data.objects.new('hecke', hk))); o.rotation_euler = (0, 0, math.pi / 2 * q); o.location = (q * 3.72, -.62, .06); x0, x1 = 1.52, 5.92; m = (x0 + x1) / 2
            b.box((x1 - x0, .06, .13), (q * m, -1.02, .065), kan, .008); [b.box((.06, .90, .13), (q * x, -.535, .065), kan, .008) for x in (x0 + .03, x1 - .03)]; b.box((x1 - x0 - .1, .92, .07), (q * m, -.55, .035), er)
        s.an(b.fertig())
    # ---------- Ablauf ----------
    def stell(s, warm, blau, grau):
        for k, v in (('warm', warm), ('blau', blau), ('grau', grau)): s.W[k].default_value = v
    def probe(s, t):
        """62 auf „zweiundsechzig Prozent“ (1,0–2,2 s), dann 28 (2,6–3,3 s) und 10 (3,3–3,7 s); sanft an- und auslaufend, damit man die Reihen mitzählen kann"""
        def lauf(a, b, anz): x = cl((t - a) / (b - a)); return anz * (.35 * x + .65 * ss(0, 1, x))
        return {'warm': lauf(1.0, 2.2, N_WARM), 'blau': lauf(2.6, 3.3, N_BLAU), 'grau': lauf(3.3, 3.7, N_GRAU)}
