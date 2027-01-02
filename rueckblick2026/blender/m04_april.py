# April: Raumkapsel vor Mond und Erdsichel. Mondrand (Kreis) und Erde liegen in einer Ebene y = YR senkrecht zur Deckungskamera; ein Schwenk quer dazu verschiebt beide genau wie zeiten.foto(t).
# Mondoberfläche: Kuppel über diesem Kreis mit echtem Relief (aus dem gemeinfreien NASA-Foto „The Edge of Two Worlds“ berechnet, m04_relief.npz), Farbe von der Deckungskamera aus aufprojiziert (m04_mond_*.png, m04_erde.png, AgX umgekehrt).
from rb import *
from netzbau import _mal, _misch, _rau, _bump, _bereich, _map, G_
from stoffe import xyz, rech
import zeiten as Zt
YR, DA, CX, CZ, KD, FP = 1.14, .75, .03, .75, .22, 2320.                # Ebene, Abstand, Kamera-Ort, Kuppelhöhe, Bildpunkte je Einheit Tangens (1080er Bild, Linse 43.5)
TM = Zt.MATCH - Zt.APRIL0; _x0, _ms, _ob = Zt.foto(Zt.MATCH); _S = DA / FP * _ms; VX = (Zt.foto(Zt.MATCH + 1)[0] - _x0) * _S
def _ort(px, py): return CX + ((px - _x0) * _ms - 540) * DA / FP, CZ + (960 - (py * _ms + _ob)) * DA / FP
XM, ZM = _ort(*Zt.MOND[:2]); RM = Zt.MOND[2] * _S; XE, ZE = _ort(*Zt.ERDE[:2]); RE = Zt.ERDE[2] * _S
KACH = (('mond_nah', -.17, .08, .42, .86), ('mond_unten', -.5, .12, 0., .51), ('mond_oben', -.5, .12, .50, 1.01))   # Bild, x0, x1, z0, z1
EMI, REL = .76, .00125                                                   # Anteil Eigenleuchten des Mondbilds, Reliefhöhe

def _bild(name):
    p = f'{D}/m04_{name}.png'; im = bpy.data.images.get(f'm04_{name}.png') or bpy.data.images.load(p); im.colorspace_settings.name = 'sRGB'; return im
def _bildstoff(name, kraft, albedo):
    """Bild als Eigenleuchten (kraft) und, für das Streiflicht auf dem Relief, als Farbe (albedo)"""
    m = bpy.data.materials.new('m04_' + name); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = _bild(name); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = kraft
    b.inputs['Roughness'].default_value = 1.; b.inputs['Specular IOR Level'].default_value = 0.
    if albedo: t.image.alpha_mode = 'CHANNEL_PACKED'; nt.links.new(_mal(nt, _misch(nt, t.outputs[1], '#000000', tuple(albedo * 1.7 * v for v in (1., .99, .985)) + (1,)), _rand(nt)), b.inputs['Base Color']); nt.links.new(_mal(nt, t.outputs[0], _rand(nt)), b.inputs['Emission Color'])
    else: b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    return m
def _rand(nt):
    """0 an der linken Fachwand und am Boden, 1 im Fach: der Mond verschwindet im Schatten statt an einer Schnittkante"""
    p = xyz(nt, _map(nt, (1, 1, 1))); u, v = rech(nt, 'SUBTRACT', p[0], XM), rech(nt, 'SUBTRACT', p[2], ZM); s = rech(nt, 'SQRT', rech(nt, 'ADD', rech(nt, 'MULTIPLY', u, u), rech(nt, 'MULTIPLY', v, v)))      # s = Abstand von der Mondmitte: innen beginnt die Nachtseite
    return rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY', _bereich(nt, p[0], -.494, -.36), _bereich(nt, p[2], .004, .15)), _bereich(nt, s, .34 * RM, .70 * RM, .05, 1.))
def _wert(nt, v): n = nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v; return n.outputs[0]
def _gitter(name, V, F, UV, MI, mats, mini):
    me = bpy.data.meshes.new(name); n = len(F); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(4 * n); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 4)
    [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', np.asarray(MI, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', UV.astype(np.float32).ravel()); me.update(); return mini.an(link(bpy.data.objects.new(name, me)))
def mond(m):
    q = np.load(f'{D}/m04_relief.npz')['h'].astype(np.float32) / 31
    f = lambda a, b, n: np.linspace(a, b, n, endpoint=False); ph = np.radians(np.concatenate([f(-11, 15, 80), f(15, 48, 330), np.linspace(48, 70, 80)])); s = np.sin(np.radians(np.concatenate([f(20, 48, 62), f(48, 88, 150), np.linspace(88, 90, 12)])))
    # unten links (phi < -11) fehlt nichts: dort ist der Mond im Schatten; für die Ecke zusätzliche Strahlen
    ph = np.concatenate([np.radians(f(-36, -11, 40)), ph]); S, P = np.meshgrid(s, ph, indexing='ij'); X, Z = XM + RM * S * np.cos(P), ZM + RM * S * np.sin(P); nz, nx = S.shape
    ix = np.arange(S.size).reshape(nz, nx); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); X, Z = X.ravel(), Z.ravel(); inn = (X > -.4985) & (Z > .0015); F = F[inn[F].any(1)]; X, Z = np.maximum(X, -.4985), np.maximum(Z, .0015)
    S = np.minimum(np.hypot(X - XM, Z - ZM) / RM, 1.); h = q[np.clip(np.round((Z + .02) / 1.04 * 1799), 0, 1799).astype(int), np.clip(np.round((X + .52) / .64 * 1099), 0, 1099).astype(int)]
    V = np.stack([X, YR - KD * RM * np.sqrt(1 - S * S) - REL * h * np.clip((1 - S) / .01, .15, 1), Z], 1); n = len(F); c = V[F]; lo, hi = c.min(1), c.max(1); MI = np.where((lo[:, 0] > KACH[0][1]) & (hi[:, 0] < KACH[0][2]) & (lo[:, 2] > KACH[0][3]) & (hi[:, 2] < KACH[0][4]), 0, np.where(hi[:, 2] < .5095, 1, 2))
    K = np.array([k[1:] for k in KACH])[MI]; UV = np.stack([(c[..., 0] - K[:, None, 0]) / (K[:, 1] - K[:, 0])[:, None], (c[..., 2] - K[:, None, 2]) / (K[:, 3] - K[:, 2])[:, None]], -1)
    b = np.unique(F); neu = np.zeros(len(V), int); neu[b] = np.arange(len(b)); mats = [m.glut(_bildstoff(k[0], .6 * EMI, .30)) for k in KACH]; return _gitter('m04_mond', V[b], neu[F], UV, MI, mats, m)
def erde(m):
    """leicht gewölbte Scheibe: Rand genau in der Ebene YR; außen ein schmaler Ring mit dem Lichtsaum der Lufthülle"""
    s = np.concatenate([np.sin(np.linspace(.0, math.pi / 2, 34)), [1.03, 1.07, 1.12, 1.18]]); a = np.linspace(0, TAU, 129); S, A = np.meshgrid(s, a, indexing='ij'); X, Z = XE + RE * S * np.cos(A), ZE + RE * S * np.sin(A); V = np.stack([X, YR - .003 - .35 * RE * np.sqrt(np.clip(1 - S * S, 0, 1)), Z], -1).reshape(-1, 3)
    ix = np.arange(S.size).reshape(S.shape); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); U = np.stack([.5 + S * np.cos(A) / 2.44, .5 + S * np.sin(A) / 2.44], -1).reshape(-1, 2); return _gitter('m04_erde', V, F, U[F], np.zeros(len(F)), [m.glut(_bildstoff('erde', 9., 0))], m)
def sterne(m):
    r = np.random.default_rng(4); T = [Netz(f'm04_sterne{i}') for i in range(3)]; mt = [m.glut(leucht(f'm04_stern{i}', c, k)) for i, (c, k) in enumerate((('#dfe8ff', .9), ('#fff1dc', .5), ('#cfd8f0', .22)))]; n = 0
    while n < 120:
        x, z = r.uniform(-.49, .49), r.uniform(.05, 1.24); d = math.hypot(x - XE, z - ZE)
        if math.hypot(x - XM, z - ZM) < RM + .015 or d < RE * 1.6: continue
        k = min(2, int(r.exponential(1.) * 1.0)) if r.random() > .25 else 2; k = 2 - k if r.random() < .3 else 2; g = (.00115, .00085, .0006)[k] * r.uniform(.8, 1.15); T[k].flach([(x + g * math.cos(a), T_, z + g * math.sin(a)) for a in np.arange(8) / 8 * TAU for T_ in (1.192,)], mt[k]); n += 1
    [m.an(t.fertig()) for t in T if t.V]
def _lin(t, a=-1., b=4., g=1.5):
    """t mit gleichmäßigem Tempo zwischen a und b, davor und danach weich auslaufend"""
    return b + g * (1 - math.exp(-(t - b) / g)) if t > b else a - g * (1 - math.exp((t - a) / g)) if t < a else t
def _fahrt(u): u = cl(u); return u ** 4 * (15 - 24 * u + 10 * u * u)        # sanft an, spät am schnellsten, weich in die Deckungslage
def kamera(t):
    k = _fahrt((t - .95) / (TM - .15 - .95)); q = _lin(t); A = Vector((.012 + .008 * q, -.50 + .03 * q, .615)); B = Vector((CX + VX * (q - TM), YR - DA, CZ)); p = A.lerp(B, k); r = Vector((.0, 1., -.012)).lerp(Vector((0, 1, 0)), s5(.95, 2.3, t)); return tuple(p), tuple(p + r), 43.5

# ---------- Raumkapsel (Achse +Z = Flugrichtung, 1 Einheit = 1 m, frei gestaltet) ----------
def _folie(nt, b):
    """zerknitterte Goldfolie"""
    b.inputs['Metallic'].default_value = 1.; v = _map(nt, (1, 1, 1)); N = nt.nodes; w = N.new('ShaderNodeTexVoronoi'); w.feature = 'F1'; w.distance = 'MANHATTAN'; w.inputs['Scale'].default_value = 3.4; nt.links.new(_bump_vek(nt, v), w.inputs['Vector']); nt.links.new(_misch(nt, _rau(nt, v, 2.2, 5, .3, .7), '#b8781f', '#e8b04a'), b.inputs['Base Color']); nt.links.new(_rau(nt, v, 5., 3, .3, .7, .16, .34), b.inputs['Roughness'])
    nt.links.new(_bump(nt, w.outputs['Distance'], .8, .16, _bump(nt, _rau(nt, v, 9., 5, .25, .75, verz=1.2), .7, .05)), b.inputs['Normal'])
def _bump_vek(nt, v):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 3; nt.links.new(v, n.inputs['Vector']); m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = (.5, .5, .5); nt.links.new(n.outputs['Color'], m.inputs[0]); nt.links.new(v, m.inputs[2]); return m.outputs[0]
def _kachel(c1, c2, metall, rau, bump=.25):
    """Hitzeschutzkacheln oder Bleche: jede Kachel (Insel) mit eigenem Ton, feine Schlieren"""
    def f(nt, b):
        g = nt.nodes.new('ShaderNodeNewGeometry'); v = _map(nt, (1, 1, 1)); k = _misch(nt, g.outputs['Random Per Island'], c1, c2); nt.links.new(_mal(nt, k, _rau(nt, _map(nt, (4, 4, .7)), 1.5, 5, .3, .7, .80, 1.06)), b.inputs['Base Color']); b.inputs['Metallic'].default_value = metall; nt.links.new(_rau(nt, v, 3.5, 5, .3, .7, max(.05, rau - .10), rau + .12), b.inputs['Roughness']); nt.links.new(_bump(nt, _rau(nt, v, 14, 4, .3, .7), bump, .012, _bump(nt, _rau(nt, v, 1.6, 3, .3, .7), bump, .05)), b.inputs['Normal'])
    return f
def _matte(nt, b):
    """weiße Isoliermatte, gesteppt"""
    v = _map(nt, (1, 1, 1)); nt.links.new(_misch(nt, _rau(nt, v, 1.2, 5, .35, .7), '#e9e6df', '#bfbab0'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; w = nt.nodes.new('ShaderNodeTexVoronoi'); w.inputs['Scale'].default_value = 5.; w.inputs['Randomness'].default_value = .35; nt.links.new(v, w.inputs['Vector']); nt.links.new(_bump(nt, w.outputs['Distance'], .45, -.05, _bump(nt, _rau(nt, v, 11, 4, .3, .7), .35, .02)), b.inputs['Normal'])
def _duese(nt, b):
    """angelassenes Metall der Triebwerksglocke: Farbverlauf entlang der Achse"""
    b.inputs['Metallic'].default_value = 1.; z = nt.nodes.new('ShaderNodeSeparateXYZ'); v = _map(nt, (1, 1, 1)); nt.links.new(v, z.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; [e.new(.5) for _ in range(3)]
    for i, (p, c) in enumerate(((0, '#5f574f'), (.3, '#6d5a4c'), (.55, '#5a5f78'), (.75, '#94754f'), (1, '#8d8f94'))): e[i].position = p; e[i].color = srgb(c)
    nt.links.new(_bereich(nt, z.outputs[2], -5.05, -3.5), r.inputs[0]); nt.links.new(_mal(nt, r.outputs[0], _rau(nt, _map(nt, (5, 5, .4)), 2., 4, .3, .7, .75, 1.15)), b.inputs['Base Color']); nt.links.new(_rau(nt, v, 4, 4, .3, .7, .20, .42), b.inputs['Roughness'])
def _zellen(nt, b):
    """Solarzellen: Raster aus fast schwarzblauen Zellen mit Silberlinien und Sammelschienen (Objektkoordinaten x, y in m)"""
    N, L = nt.nodes, nt.links; v = _map(nt, (1, 1, 0)); q = N.new('ShaderNodeTexBrick'); q.offset = 0.
    for n, w in (('Scale', 1.), ('Brick Width', .25), ('Row Height', .125), ('Mortar Size', .0045), ('Mortar Smooth', .1)): q.inputs[n].default_value = w
    q.inputs['Color1'].default_value = srgb('#070d22'); q.inputs['Color2'].default_value = srgb('#101c44'); q.inputs['Mortar'].default_value = srgb('#7d8696'); L.new(v, q.inputs['Vector']); w = N.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.inputs['Scale'].default_value = 3.82; L.new(v, w.inputs['Vector'])
    L.new(_misch(nt, _bereich(nt, w.outputs[1], .955, .995, 0, .35), q.outputs['Color'], '#9aa3b5'), b.inputs['Base Color']); L.new(_bereich(nt, q.outputs['Fac'], 0., 1., .13, .35), b.inputs['Roughness']); b.inputs['Metallic'].default_value = .55; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .05
def _fenster():
    """Blick in die beleuchtete Kabine: oben hell, unten dunkler, mit Andeutung von Geräten"""
    m = bpy.data.materials.new('m04_fenster'); nt, b = nodes(m); v = _map(nt, (1, 1, 1)); z = xyz(nt, v)[2]; w = nt.nodes.new('ShaderNodeTexVoronoi'); w.distance = 'CHEBYCHEV'; w.inputs['Scale'].default_value = 7.; nt.links.new(v, w.inputs['Vector']); f = rech(nt, 'MULTIPLY', _bereich(nt, z, 1.02, 1.52, .10, 1.), _bereich(nt, xyz(nt, w.outputs['Color'])[0], .25, .8, .45, 1.))
    nt.links.new(_mal(nt, _misch(nt, f, '#e07a24', '#ffcf8f'), f), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.2; b.inputs['Base Color'].default_value = (.01, .01, .012, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Coat Weight'].default_value = 1.; return m
def _stoffe():
    g = {'folie': G_('m04_goldfolie', _folie), 'kachel': G_('m04_kachel', _kachel('#c4c7c9', '#a2a6aa', .55, .34, .10)), 'blech': G_('m04_blech', _kachel('#d6d4cd', '#b4b2ac', .25, .45, .15)), 'matte': G_('m04_matte', _matte), 'duese': G_('m04_duese', _duese), 'zellen': G_('m04_zellen', _zellen)}
    g.update(dunkel=M('m04_dunkel', '#15171a', .5), titan=M('m04_titan', '#8b8f94', .30, metal=1., noise=.10, nscale=4), alu=M('m04_alu', '#cfd3d7', .24, metal=1.), schwarz=M('m04_schwarz', '#050506', .75), kupfer=M('m04_kapton', '#8a5a2a', .42, metal=.35, bump=.2, bscale=6), scheibe=M('m04_scheibe', '#0a0d12', .06, coat=1.)); return g
KR = lambda z: 2.42 - .636 * (z - .32)                                   # Kegelradius der Kapsel in Höhe z
def _auf_kegel(a, z, ab=0.):
    """Lage auf dem Kegel: z' nach außen, y' den Hang hinauf"""
    n = Vector((math.cos(a), math.sin(a), .636)).normalized(); u = Vector((-.636 * math.cos(a), -.636 * math.sin(a), 1)).normalized(); x = u.cross(n); R_ = Matrix((x, u, n)).transposed().to_4x4(); return Matrix.Translation(Vector((KR(z) * math.cos(a), KR(z) * math.sin(a), z)) + n * ab) @ R_
def _rahmen(N, P, innen, d, m):
    """Rahmen aus zwei Umrissen gleicher Punktzahl, d hoch"""
    n = len(P); V = [(x, y, 0) for x, y in P] + [(x, y, d) for x, y in P] + [(x, y, d) for x, y in innen] + [(x, y, -.02) for x, y in innen]; N.add(V, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)], m)
def _trapez(b0, b1, h, r=.07, n=5):
    q = [(b0 / 2, -h / 2), (b1 / 2, h / 2), (-b1 / 2, h / 2), (-b0 / 2, -h / 2)]; P = []
    for i in range(4):
        p, a, c = Vector(q[i]), Vector(q[i - 1]), Vector(q[(i + 1) % 4]); u, v = p + (a - p).normalized() * r, p + (c - p).normalized() * r
        P += [tuple((1 - s) ** 2 * u + 2 * s * (1 - s) * p + s * s * v) for s in np.linspace(0, 1, n)]
    return P
def _schalen(N, z0, z1, r0, r1, n, d, m, spalt=.03, a0=0., bogen=None, teil=4):
    """Ring aus gewölbten Platten mit Fugen (Kegel oder Zylinder)"""
    H_ = math.hypot(z1 - z0, r1 - r0); nz, nr = (r0 - r1) / H_, (z1 - z0) / H_; w = TAU / n if bogen is None else bogen
    for i in range(n):
        A = a0 + TAU * i / n; g = spalt / max(r0, .3) / 2; a = np.linspace(A + g, A + w - g, teil + 1); V = []
        for e in (0., d):
            for z, r in ((z0 + spalt / 2, r0), (z1 - spalt / 2, r1)): V += [((r + e * nr) * math.cos(b), (r + e * nr) * math.sin(b), z + e * nz) for b in a]
        k = teil + 1; F = [(2 * k + j, 2 * k + j + 1, 3 * k + j + 1, 3 * k + j) for j in range(teil)] + [(j, j + 1, 2 * k + j + 1, 2 * k + j) for j in range(teil)] + [(k + j + 1, k + j, 3 * k + j, 3 * k + j + 1) for j in range(teil)] + [(k, 0, 2 * k, 3 * k), (k - 1, 2 * k - 1, 4 * k - 1, 3 * k - 1)]; N.add(V, F, m)
def kapsel(m):
    g = _stoffe(); warm = m.glut(_fenster()); blitz = m.glut(leucht('m04_blitz', '#eaf2ff', 0.02)); N = Netz('m04_kapsel'); X0 = Matrix()
    # --- Kommandokapsel: dunkler Unterbau, Kachelringe, Hitzeschild
    N.dreh([(2.30, .02), (2.48, .10), (2.505, .20), (2.44, .31), (1.03, 2.51), (.98, 2.52)], (0, 0, 0), g['dunkel'], 72); Zr = (.33, .74, 1.12, 1.48, 1.82, 2.14, 2.47)
    for i in range(6): _schalen(N, Zr[i], Zr[i + 1], KR(Zr[i]), KR(Zr[i + 1]), (40, 36, 32, 28, 24, 20)[i], .035, g['kachel'], .036, a0=.07 * i, teil=2)
    N.dreh([(2.50, .02), (2.545, .07), (2.55, .20), (2.50, .305), (2.46, .315)], (0, 0, 0), g['titan'], 96)
    # Bug: Ring, Kopplungsstutzen mit Blütenblättern, Haltegriffe
    N.dreh([(1.04, 2.48), (1.07, 2.52), (1.06, 2.60), (.93, 2.68), (.88, 2.70)], (0, 0, 0), g['blech'], 64); N.dreh([(.86, 2.66), (.86, 3.02), (.90, 3.03), (.90, 3.12), (.84, 3.14), (.74, 3.13), (.72, 3.02), (.70, 2.80), (.0, 2.79)], (0, 0, 0), g['alu'], 64); N.dreh([(.70, 2.795), (.0, 2.80)], (0, 0, 0), g['dunkel'], 32); N.ring(.60, (0, 0, 3.17), g['alu'], .035, 56, 10, (0, 0, 1)); N.dreh([(.42, 2.81), (.40, 2.92), (.30, 2.95), (0, 2.95)], (0, 0, 0), g['kupfer'], 32)
    for i in range(12): a = TAU * i / 12; N.X = lage((.88 * math.cos(a), .88 * math.sin(a), 2.86), (0, 0, a)); N.box((.05, .16, .22), (0, 0, 0), g['titan'], .012)
    for i in range(3): a = TAU * i / 3 + .4; N.X = lage((.60 * math.cos(a), .60 * math.sin(a), 3.20), (0, .35, a)); N.prisma([(-.17, 0), (.17, 0), (.08, .24), (-.08, .24)], -.025, .025, g['alu'], 'x')
    for i in range(6): a = TAU * i / 6; N.X = Matrix.Rotation(a, 4, 'Z'); N.zyl((.62, 0, 2.98), (.62, .30, 3.16), .02, g['titan'], 8); N.zyl((.62, 0, 2.98), (.62, -.30, 3.16), .02, g['titan'], 8)
    # Fenster: Rahmen auf dem Kegel, dahinter warmes Licht, äußere Scheibe
    for a, z, b0, b1, h in FENSTER:
        N.X = _auf_kegel(a, z, .03); P, Q = _trapez(b0 + .22, b1 + .22, h + .22, .12), _trapez(b0, b1, h, .07); _rahmen(N, P, Q, .055, g['titan']); N.add([(x, y, .004) for x, y in Q], [tuple(range(len(Q)))], warm); [N.zyl((x, y, .05), (x, y, .068), .016, g['alu'], 6) for x, y in _trapez(b0 + .12, b1 + .12, h + .12, .1, 3)]
        T_ = _trapez(b0 - .05, b1 - .05, h - .05, .05); _rahmen(N, Q, T_, .012, g['schwarz']); _rahmen(N, _trapez(b0 - .10, b1 - .10, h - .10, .045), _trapez(b0 - .125, b1 - .125, h - .125, .04), .020, g['kupfer'])
    # Luke mit rundem Fenster und Griffen
    N.X = _auf_kegel(-2.78, 1.12, .035); P, Q = _trapez(1.06, .86, 1.02, .16, 6), _trapez(.98, .78, .94, .14, 6); _rahmen(N, P, Q, .035, g['titan']); N.add([(x, y, .022) for x, y in Q], [tuple(range(len(Q)))], g['blech']); N.ring(.17, (0, .16, .03), g['alu'], .028, 28, 8, (0, 0, 1)); N.zyl((0, .16, .018), (0, .16, .034), .15, g['scheibe'], 24); [N.zug([(s_ * .36, -.30, .02), (s_ * .36, -.26, .09), (s_ * .36, .06, .09), (s_ * .36, .10, .02)], .016, g['alu'], 6) for s_ in (-1, 1)]
    # Lagedüsen, Griffe, Antennenfelder auf dem Kegel
    for a, z in ((-2.35, .52), (-1.18, .52), (.55, .86), (2.6, .86), (-2.4, 2.12), (.9, 2.12)):
        N.X = _auf_kegel(a, z, .035); N.box((.46, .24, .03), (0, 0, .012), g['schwarz'], .012); [N.dreh([(.085, .055), (.055, .02), (.0, .015)], (x, 0, 0), g['titan'], 18) for x in (-.11, .11)]; [N.ring(.088, (x, 0, .052), g['alu'], .012, 18, 6, (0, 0, 1)) for x in (-.11, .11)]
    for a in (-1.05, -.15, 2.2): N.X = _auf_kegel(a, 1.66, .035); N.box((.30, .26, .03), (0, 0, .014), g['blech'], .01)
    N.X = X0; [N.zug([(KR(z) * 1.045 * math.cos(b), KR(z) * 1.045 * math.sin(b), z + .06) for b in np.linspace(a - .20, a + .20, 9)], .017, g['alu'], 6) for a, z in ((-1.78, 1.93), (-1.78, .52), (.35, 1.35))]
    # --- Zwischenring mit Klappen und Versorgungsarm
    N.dreh([(2.44, .06), (2.44, -.50)], (0, 0, 0), g['dunkel'], 72); _schalen(N, -.50, .02, 2.45, 2.45, 24, .04, g['blech'], .04, teil=3); N.ring(2.47, (0, 0, .03), g['alu'], .035, 96, 8, (0, 0, 1)); N.ring(2.44, (0, 0, -.52), g['titan'], .04, 96, 8, (0, 0, 1))
    N.X = Matrix.Rotation(-.72, 4, 'Z'); N.box((.30, .62, .95), (2.52, 0, .02), g['matte'], .06); N.box((.22, .50, .40), (2.36, 0, .62), g['matte'], .05, (0, -.55, 0)); N.zug([(2.62, .2, .3), (2.70, .2, .0), (2.62, .2, -.5), (2.25, .2, -.8)], .045, g['alu'], 8); N.zug([(2.62, -.2, .3), (2.70, -.2, .0), (2.62, -.2, -.5), (2.25, -.2, -.8)], .045, g['kupfer'], 8); N.X = X0
    # --- Versorgungsmodul: Folie, Kühlflächen, Fachwerk, Kugeltanks, Geräte
    N.dreh([(2.38, -.54), (2.02, -.74), (2.02, -3.30), (1.96, -3.36)], (0, 0, 0), g['folie'], 96); _schalen(N, -2.02, -.80, 2.09, 2.09, 6, .045, g['blech'], .16, a0=.12, teil=10); [[N.zug([(2.145 * math.cos(b), 2.145 * math.sin(b), z) for b in np.linspace(TAU * i / 6 + .19, TAU * (i + 1) / 6 + .05, 12)], .011, g['alu'], 5) for z in np.linspace(-1.92, -.90, 9)] for i in range(6)]
    for z, r in ((-.78, 2.06), (-2.08, 2.10), (-3.32, 2.04)): N.ring(r, (0, 0, z), g['titan'], .045, 96, 8, (0, 0, 1))
    for i in range(12):
        a, b = TAU * i / 12, TAU * (i + .5) / 12; p = lambda w, z: (2.10 * math.cos(w), 2.10 * math.sin(w), z)
        N.zyl(p(a, -2.10), p(b, -3.30), .026, g['alu'], 8); N.zyl(p(a, -2.10), p(b - TAU / 12, -3.30), .026, g['alu'], 8); N.X = lage(p(a, -2.10), (0, 0, a)); N.box((.12, .16, .12), (0, 0, 0), g['titan'], .02); N.X = lage(p(b, -3.30), (0, 0, b)); N.box((.12, .16, .12), (0, 0, 0), g['titan'], .02); N.X = X0
    for i in range(8):
        a = TAU * (i + .5) / 8 + (.13 if i % 2 else -.13); c = (1.98 * math.cos(a), 1.98 * math.sin(a), -2.70); r = .30; N.dreh([(r * math.sin(b), -r * math.cos(b)) for b in np.linspace(.02, math.pi - .02, 15)], c, g['titan' if i % 2 else 'matte'], 28); N.ring(r * 1.01, c, g['alu'], .014, 28, 6, (0, 0, 1))
    for i, (a, z, s_) in enumerate(((-1.35, -2.42, (.16, .46, .36)), (-1.95, -2.92, (.18, .40, .42)), (-.95, -2.95, (.16, .52, .30)), (.35, -2.6, (.2, .5, .5)), (1.2, -2.8, (.18, .4, .44)), (2.7, -2.5, (.2, .5, .4)))): N.X = lage((2.10 * math.cos(a), 2.10 * math.sin(a), z), (0, 0, a)); N.box(s_, (0, 0, 0), g['matte' if i % 2 else 'dunkel'], .025); N.box((s_[0] * .6, s_[1] * .55, s_[2] * .5), (s_[0] * .4, 0, 0), g['kupfer'], .015); N.X = X0
    for i in range(6):
        a = TAU * i / 6 + .02; N.X = lage((2.16 * math.cos(a), 2.16 * math.sin(a), -2.98), (0, 0, a)); N.box((.20, .34, .30), (0, 0, 0), g['blech'], .03)
        for q, w in (((.10, 0, .10), (.6, 0, 1)), ((.10, 0, -.10), (.6, 0, -1)), ((.10, .14, 0), (.4, 1, 0)), ((.10, -.14, 0), (.4, -1, 0))): N.dreh([(.022, 0), (.03, .05), (.062, .15), (.058, .15), (.02, .04), (0, .03)], q, g['titan'], 14, w)
        N.X = X0
    for a in (-1.62, -.62, .9, 2.0): N.zug([(2.17 * math.cos(a + .05 * math.sin(k)), 2.17 * math.sin(a + .05 * math.sin(k)), -2.06 - .2 * k) for k in range(7)], .022, g['kupfer'], 6)
    # Boden, Zusatzdüsen, Haupttriebwerk
    N.dreh([(1.98, -3.36), (1.55, -3.42), (.62, -3.40), (.0, -3.38)], (0, 0, 0), g['folie'], 64); N.ring(1.72, (0, 0, -3.42), g['titan'], .05, 72, 8, (0, 0, 1))
    for i in range(8):
        a = TAU * (i + .5) / 8; N.X = lage((1.36 * math.cos(a), 1.36 * math.sin(a), -3.42), (math.pi, 0, 0)); N.zyl((0, 0, -.05), (0, 0, .12), .10, g['dunkel'], 14); N.dreh([(.05, .10), (.07, .16), (.13, .30), (.165, .46), (.155, .46), (.12, .30), (.04, .14), (0, .13)], (0, 0, 0), g['titan'], 22); N.X = X0
    N.dreh([(.60, -3.38), (.58, -3.50), (.34, -3.58), (.26, -3.66), (.24, -3.74), (.30, -3.84), (.42, -4.02), (.55, -4.28), (.66, -4.62), (.735, -5.00), (.755, -5.02), (.75, -5.05), (.72, -5.03), (.64, -4.62), (.53, -4.28), (.40, -4.02), (.27, -3.84), (.20, -3.74), (0, -3.72)], (0, 0, 0), g['duese'], 72); [N.ring(r, (0, 0, z), g['titan'], .016, 56, 6, (0, 0, 1)) for r, z in ((.43, -4.02), (.565, -4.28), (.675, -4.62))]; [N.zug([(.30 * math.cos(a), .30 * math.sin(a), -3.44), (.56 * math.cos(a + .2), .56 * math.sin(a + .2), -3.62), (.40 * math.cos(a + .3), .40 * math.sin(a + .3), -3.98)], .024, g['alu'], 7) for a in np.arange(6) * TAU / 6]
    # Positionslicht
    N.X = lage((2.20 * math.cos(-1.70), 2.20 * math.sin(-1.70), -2.25), (0, 0, -1.70)); N.box((.08, .14, .14), (0, 0, 0), g['dunkel'], .02); N.zyl((.04, 0, 0), (.09, 0, 0), .045, blitz, 14); N.X = X0
    # --- Sonnenflügel: eigenes Netz (Drehgelenk am Ursprung, Flügel nach +x, Zellen nach +z), vier verknüpfte Kopien
    F = Netz('m04_fluegel'); F.zyl((-.10, 0, 0), (.22, 0, 0), .15, g['titan'], 24); F.zyl((.02, 0, 0), (.10, 0, 0), .20, g['alu'], 24); b, l, x = 1.94, 1.52, 1.02
    for s_ in (-1, 1): F.zyl((.18, 0, 0), (x - .02, s_ * b * .40, 0), .038, g['alu'], 10); F.zyl((.62, 0, 0), (x - .02, s_ * b * .20, 0), .024, g['alu'], 8)
    F.zyl((.18, 0, 0), (x - .02, 0, 0), .030, g['alu'], 8); F.zyl((x - .03, -b * .46, 0), (x - .03, b * .46, 0), .035, g['alu'], 10); F.zug([(.1, .05, .1), (.4, .10, .09), (.8, .12, .06), (x, .14, .03)], .014, g['kupfer'], 6)
    for k in range(3):
        u = x + k * (l + .07); w = (.0, .035, -.02)[k]; F.X = lage((u, 0, 0), (0, w, 0)); F.box((l, b, .030), (l / 2, 0, -.010), g['kupfer']); F.flach([(.03, -b / 2 + .03, .0072), (l - .03, -b / 2 + .03, .0072), (l - .03, b / 2 - .03, .0072), (.03, b / 2 - .03, .0072)], g['zellen'])
        [F.box((l, .045, .055), (l / 2, s_ * b / 2, -.004), g['alu'], .008) for s_ in (-1, 1)]; [F.box((.045, b, .055), (q, 0, -.004), g['alu'], .008) for q in (.0, l)]; F.box((.022, b - .06, .012), (l / 2, 0, .0125), g['alu']); [F.box((l, .03, .05), (l / 2, y, -.045), g['alu']) for y in (-b / 4, b / 4)]
        if k: [F.zyl((-.035, y - .10, 0), (-.035, y + .10, 0), .042, g['titan'], 12) for y in (-b * .36, 0, b * .36)]
        F.X = X0
    lage_ = m.an(link(bpy.data.objects.new('m04_flug', None)), bewegt=True); rolle = m.an(link(bpy.data.objects.new('m04_rolle', None)), bewegt=True, eltern=lage_); k = m.an(N.fertig(), eltern=rolle); me = F.netz(); G = [k]; fl = []
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; h = m.an(link(bpy.data.objects.new('m04_wurzel', None)), eltern=rolle); h.location = (2.06 * math.cos(a), 2.06 * math.sin(a), -2.70); h.rotation_euler = (0, 0, a); o = m.an(link(bpy.data.objects.new('m04_fluegel', me)), bewegt=True, eltern=h); o.rotation_euler = (0, 0, 0); fl.append(o); G.append(o)
    # Richtantenne auf Ausleger
    A = Netz('m04_antenne'); A.dreh([(.0, .02), (.16, .035), (.30, .085), (.42, .17), (.425, .165), (.30, .07), (.16, .018), (0, .0)], (0, 0, 0), g['matte'], 40); A.zyl((0, 0, .02), (0, 0, .30), .014, g['alu'], 8); [A.zyl((.33 * math.cos(q), .33 * math.sin(q), .10), (0, 0, .30), .009, g['alu'], 6) for q in (0, 2.1, 4.2)]; A.zyl((0, 0, .28), (0, 0, .34), .05, g['titan'], 14); A.zyl((0, 0, -.12), (0, 0, .01), .06, g['titan'], 14); an = m.an(A.fertig(), bewegt=True, eltern=rolle); G.append(an)
    a = -.35; p = Vector((2.10 * math.cos(a), 2.10 * math.sin(a), -2.2)); q = Vector((3.0 * math.cos(a), 3.0 * math.sin(a), -1.75)); B = Netz('m04_ausleger'); B.zyl(tuple(p), tuple(q), .035, g['alu'], 10); B.zyl(tuple(p), tuple(p.lerp(q, .12)), .07, g['titan'], 12); G.append(m.an(B.fertig(), eltern=rolle)); an.location = q
    return lage_, rolle, fl, an, blitz, G
FENSTER = [(-1.78 + .235 * k, z, b0, b1, h) for k, z, b0, b1, h in ((-1, 1.32, .52, .40, .52), (1, 1.32, .52, .40, .52), (3.1, 1.28, .46, .36, .44))]
KS, YAW = .0335, math.radians(43)                                        # Maßstab der Kapsel, Drehung der Flugrichtung zur Kamera hin
def ort_kapsel(t): q = .5 + .5 * math.tanh((t - 1.9) / 4.5); return Vector((-.01 + .135 * q + .004 * math.sin(t * .23), .42 - .05 * q, .485 + .005 * math.sin(t * .31 + .6)))


def bau():
    m = Mini(4); w = verlauf_mat('m04_all', [(0, '#000001'), (1, '#000001')], 0.); w.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.; huelle(m, w, w, rund=.02)
    mo = mond(m); erde(m); sterne(m); flug, rolle, fl, an, blitz, G = kapsel(m); flug.scale = (KS,) * 3
    # Lichter wirken getrennt auf Mond und Kapsel (Lichtgruppen), damit das Streiflicht die Kapsel nicht ausbleicht und umgekehrt
    def nur(o, L, name):
        c = bpy.data.collections.get(name) or bpy.data.collections.new(name); [c.objects.link(x) for x in L if x.name not in c.objects]; o.light_linking.receiver_collection = c; return o
    streif = nur(m.lampe((.46, .62, .95), (-.25, 1.0, .45), .05, 8., '#fff9f2'), [mo], 'm04_g_mond')
    nur(m.lampe((.46, -.02, 1.02), (.03, .33, .50), .10, 16., '#fff4e4'), G, 'm04_g_kapsel'); nur(m.lampe((-.42, .75, .35), (.03, .33, .50), .5, 5., '#a9bbd6'), G, 'm04_g_kapsel'); nur(m.lampe((-.30, .02, .98), (.03, .33, .50), .35, 1.6, '#cfdcf2'), G, 'm04_g_kapsel')
    R0 = Matrix.Rotation(math.pi / 2 - YAW, 3, 'Z') @ Matrix.Rotation(math.pi / 2 - .06, 3, 'X')       # +Z → Flugrichtung nach rechts und zur Kamera
    def bewegung(t):
        flug.location = ort_kapsel(t); d = Vector((math.cos(YAW), -math.sin(YAW), .07 + .02 * math.sin(t * .19))).normalized(); x = Vector((0, 0, 1)).cross(d).normalized(); flug.rotation_euler = Matrix((x, d.cross(x), d)).transposed().to_euler(); rolle.rotation_euler = (0, 0, .10 - math.pi / 2 + .26 * math.sin(t * .11))
        for i, o in enumerate(fl): o.rotation_euler = (.30 + .10 * math.sin(t * .13 + i * .4), 0, 0)
        an.rotation_euler = (.9 + .25 * math.sin(t * .17), .5 * math.sin(t * .13), 0); m.glut_setzen(blitz, 30. * max(0., math.cos(t * TAU / 2.4)) ** 24 + .02)
        m.lampe_setzen(streif, 8. * (1 - .93 * s5(.9, 2.3, t) * (1 - s5(3.4, 7., t))))
    m.bewegung = bewegung; m.kam['nah'] = m.kam['match'] = kamera
    return m
