# Bausteine fuer Szene D (Stollen mit den Stahlfaessern). 1 Einheit = 1 m, der Stollen laeuft nach +Y, Boden z = 0
from bahn_teile import *
from wege import *
HB, ZK, ZS = 2.05, 1.70, 3.95                    # halbe Breite, Kaempferhoehe, Scheitelhoehe
FR, FH = .28, .904                               # Fassradius, Fasshoehe bis zur Randoberkante

# ---------- Fahrt: gleichmaessig weiche Zahlenkurve ohne Ueberschwingen ----------
class Fahrt:
    """[(t, wert), …] -> formtreue Kurve (PCHIP), danach mit sig Sekunden geglaettet; ausserhalb konstant"""
    def __init__(s, keys, sig=.07):
        from scipy.interpolate import PchipInterpolator
        from scipy.ndimage import gaussian_filter1d
        T, W = zip(*keys); s.t = np.arange(T[0] - .6, T[-1] + .6, .002); s.w = gaussian_filter1d(PchipInterpolator(T, W)(np.clip(s.t, T[0], T[-1])), sig / .002, mode='nearest')
    def __call__(s, t): return float(np.interp(t, s.t, s.w))

# ---------- Rechnen mit Shader-Ausgaengen ----------
class Kn:
    def __init__(s, nt, o): s.nt, s.o = nt, o
    def m(s, op, *a, clamp=False):
        n = s.nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((s,) + a):
            if isinstance(v, Kn): s.nt.links.new(v.o, n.inputs[i])
            else: n.inputs[i].default_value = v
        return Kn(s.nt, n.outputs[0])
    def __add__(s, v): return s.m('ADD', v)
    __radd__ = __add__
    def __mul__(s, v): return s.m('MULTIPLY', v)
    __rmul__ = __mul__
    def __sub__(s, v): return s.m('SUBTRACT', v)
    def __rsub__(s, v): return s.m('MULTIPLY', -1.) + v
    def __truediv__(s, v): return s.m('DIVIDE', v)
    def ss(s, a, b, c=0., d=1.):
        n = s.nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [setattr(n.inputs[k], 'default_value', v) for k, v in (('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d))]; s.nt.links.new(s.o, n.inputs['Value']); return Kn(s.nt, n.outputs[0])
    def an(s, sock): s.nt.links.new(s.o, sock); return s
def koord(nt, art='Object', sc=None):
    tc = nt.nodes.new('ShaderNodeTexCoord'); o = tc.outputs[art]
    if sc: mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; nt.links.new(o, mp.inputs[0]); o = mp.outputs[0]
    return o
def xyz(nt, v): s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(v, s.inputs[0]); return [Kn(nt, q) for q in s.outputs]
def rausch(nt, v, sc, det=3, ro=.5, dist=0.): n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = ro; n.inputs['Distortion'].default_value = dist; nt.links.new(v, n.inputs['Vector']); return Kn(nt, n.outputs[0])
def farbe(nt, f, stufen):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = stufen[0][0], stufen[-1][0]; e[0].color, e[1].color = srgb(stufen[0][1]), srgb(stufen[-1][1]); [setattr(e.new(p), 'color', srgb(c)) for p, c in stufen[1:-1]]; nt.links.new(f.o, r.inputs[0]); return r.outputs[0]
def mische(nt, f, a, b, art='MIX'):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = art; (f.an(n.inputs[0]) if isinstance(f, Kn) else setattr(n.inputs[0], 'default_value', f))
    for v, i in ((a, 6), (b, 7)): (setattr(n.inputs[i], 'default_value', srgb(v) if isinstance(v, str) else v) if isinstance(v, (str, tuple)) else nt.links.new(v, n.inputs[i]))
    return n.outputs[2]
def hoecker(nt, h, st, di, vor=None):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = di; nt.links.new(h.o, b.inputs['Height']); vor is not None and nt.links.new(vor, b.inputs['Normal']); return b.outputs[0]
def wert(nt, name, v=0.): n = nt.nodes.new('ShaderNodeValue'); n.name = n.label = name; n.outputs[0].default_value = v; return Kn(nt, n.outputs[0])

# ---------- Materialien ----------
def m_fels():
    m = bpy.data.materials.new('fels'); nt, b = nodes(m); v = koord(nt); a = rausch(nt, v, .8, 5, .6); c = rausch(nt, v, 4.5, 6, .62); f = rausch(nt, v, 19., 5, .6); s = rausch(nt, koord(nt, sc=(2.2, 2.2, .35)), 1.5, 4)
    nt.links.new(mische(nt, s.ss(.54, .68, 0, .75), farbe(nt, a * .55 + c * .45, ((.34, '#2f2d2a'), (.5, '#57524b'), (.66, '#827a6e'))), '#1f1d1b'), b.inputs['Base Color']); s.ss(.52, .66, .86, .30).an(b.inputs['Roughness']); nt.links.new(hoecker(nt, f, .5, .02, hoecker(nt, c, .7, .06)), b.inputs['Normal']); return m
def m_beton(name='beton_d', c1='#8d8880', c2='#bdb7ac', st=1.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); v = koord(nt); a = rausch(nt, v, 1.7, 5, .6); f = rausch(nt, v, 42., 4, .6); s = rausch(nt, koord(nt, sc=(3., 3., .4)), 1.6, 4); nt.links.new(mische(nt, s.ss(.55, .72, 0, .55), farbe(nt, a, ((.32, c1), (.68, c2))), '#3d3832'), b.inputs['Base Color']); s.ss(.52, .7, .74, .34).an(b.inputs['Roughness']); nt.links.new(hoecker(nt, f, .35 * st, .006, hoecker(nt, a, .4 * st, .03)), b.inputs['Normal']); return m
def m_boden():
    """nasser Betonboden: rauer Grund, darueber Wasserfilm mit Pfuetzen; Ringwellen eines Tropfens unter dem Schacht (Wert „tropf“ = Sekunden seit dem Aufprall)"""
    m = bpy.data.materials.new('nassboden'); nt, b = nodes(m); v = koord(nt); x, y, z = xyz(nt, v); r = (x * x + y * y).m('SQRT'); a = rausch(nt, v, .62, 4, .55); c = rausch(nt, v, 3.1, 5, .6); f = rausch(nt, v, 60., 4, .6)
    pf = (a + c * .22).ss(.535, .605).m('MAXIMUM', (r + c * .5).ss(1.35, .95)); feucht = (a + c * .3).ss(.46, .66)
    nt.links.new(mische(nt, feucht, farbe(nt, c, ((.3, '#232424'), (.7, '#3a3a39'))), farbe(nt, c, ((.3, '#0c0d0d'), (.7, '#181919')))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .12; b.inputs['Coat IOR'].default_value = 1.55
    ((feucht * .55 + pf * .6 + .30).m('MINIMUM', 1.) * .72).an(b.inputs['Coat Weight']); (.115 - feucht * .05 - pf * .055).m('MAXIMUM', .012).an(b.inputs['Coat Roughness']); nt.links.new(hoecker(nt, f, .4, .004, hoecker(nt, c, .3, .02)), b.inputs['Normal'])
    h = None
    for i in range(2): t = wert(nt, f'tropf{i}', -1.); u = r - t * .85; w = (u * 46.).m('SINE') * ((u * u) * -115.).m('EXPONENT') * (t * -1.5).m('EXPONENT') * t.ss(0., .05); h = w if h is None else h + w
    kl = rausch(nt, v, 7., 2); nt.links.new(hoecker(nt, h * .00042 * r.ss(1.6, .9) + kl * .00006, 1., 1.), b.inputs['Coat Normal']); return m, [nt.nodes['tropf0'].outputs[0], nt.nodes['tropf1'].outputs[0]]
def m_stahl(name='edelstahl', hell='#cdd2d7', r=.30, an=.80, band=0.):
    """blank polierter Edelstahl, umlaufend gebuerstet: der Glanz steht als senkrechter Streifen auf dem Mantel und strahlt auf dem Deckel; jede Kopie ein wenig anders"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); b.inputs['Metallic'].default_value = 1.; oi = nt.nodes.new('ShaderNodeObjectInfo'); z = Kn(nt, oi.outputs['Random']); n = rausch(nt, koord(nt, sc=(1.4, 1.4, 60.)), 1.5, 4); g = rausch(nt, koord(nt), 3.1, 5)
    col = mische(nt, z, hell, tuple(q * .82 for q in srgb(hell)[:3]) + (1.,))
    if band:                                                                # feste Spiegelstreifen von Nachbarfaessern und Regalen (Winkel ab der Schildmitte): Metallkontrast ohne Rauschen
        x, y, _ = xyz(nt, koord(nt)); w = x.m('ARCTAN2', y * -1.) + (z - .5) * .30; a = w.m('ABSOLUTE'); c = nt.nodes.new('ShaderNodeCombineXYZ'); (w * 5.).an(c.inputs[0]); (z * 40.).an(c.inputs[1]); f = rausch(nt, c.outputs[0], 1., 2)
        k = (1. - a.ss(.40, .56) * (1. - a.ss(.70, .96)) * .72 * band - a.ss(1.10, 1.40) * .66 * band) * (.72 + f * .56); g3 = nt.nodes.new('ShaderNodeCombineColor'); [k.an(g3.inputs[i]) for i in range(3)]; col = mische(nt, 1., col, g3.outputs[0], 'MULTIPLY')
    nt.links.new(col, b.inputs['Base Color']); ((n - .5) * .05 + (g - .5) * .10 + z * .04 + r).an(b.inputs['Roughness']); b.inputs['Anisotropic'].default_value = an; b.inputs['Anisotropic Rotation'].default_value = .25; t = nt.nodes.new('ShaderNodeTangent'); t.direction_type = 'RADIAL'; t.axis = 'Z'; nt.links.new(t.outputs[0], b.inputs['Tangent']); return m
def m_nummer():
    """Emailleschild: die Nummer waehlt der Objekt-Index (pass_index 0 … 399) aus der Tafel d_zahlen.png"""
    m = bpy.data.materials.new('nummern'); nt, b = nodes(m); oi = nt.nodes.new('ShaderNodeObjectInfo'); i = Kn(nt, oi.outputs['Object Index']); u, v, _ = xyz(nt, koord(nt, 'UV')); sp = i.m('MODULO', 20.); ze = (i / 20.).m('FLOOR'); c = nt.nodes.new('ShaderNodeCombineXYZ'); ((u + sp) / 20.).an(c.inputs[0]); (1. - (ze + 1. - v) / 20.).an(c.inputs[1]); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{D}/d_zahlen.png'); nt.links.new(c.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .5; return m
def m_schild(): m = bpy.data.materials.new('schild2165'); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{D}/d_schild.png'); t.interpolation = 'Cubic'; nt.links.new(koord(nt, 'UV'), t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .5; return m
def gruen(): return M('stollengruen', '#24403a', .42, coat=.25, noise=.08, nscale=6)

# ---------- Gewoelbe, Rippen, Boden ----------
def _bogen(dr=0., n=52, nw=12, unten=0.):
    P = [(HB + dr, unten + (ZK - unten) * i / nw) for i in range(nw)] + [((HB + dr) * math.cos(math.pi * i / n), ZK + (ZS - ZK + dr) * math.sin(math.pi * i / n)) for i in range(n + 1)]; return P + [(-x, z) for x, z in P[:nw][::-1]]
def gewoelbe(y0, y1, m, res=.095, loch=.62, seed=4):
    """Felsgewoelbe: gebrochene Flaechen wie nach dem Sprengen, mit Spritzbeton geglaettet; rundes Loch im Scheitel bei y = 0"""
    from scipy.spatial import cKDTree
    R_ = np.random.default_rng(seed); P = np.array(_bogen()); ny = round((y1 - y0) / res) + 1; Y = np.linspace(y0, y1, ny); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.stack([T[:, 1], -T[:, 0]], 1)      # nach aussen
    U, V = np.meshgrid(d, Y); n = int(U.max() * (y1 - y0) / .30); S = np.stack([R_.uniform(0, d[-1], n), R_.uniform(y0, y1, n)], 1); g = R_.normal(size=(n, 2)) * .17; a = R_.normal(size=n) * .030; _, k = cKDTree(S * (1, .8)).query(np.stack([U.ravel(), V.ravel() * .8], 1)); h = a[k] + g[k, 0] * (U.ravel() - S[k, 0]) + g[k, 1] * (V.ravel() - S[k, 1]); h = gaussian_filter(h.reshape(U.shape), .62); no = gaussian_filter(R_.normal(size=U.shape), 9); h = np.clip(h + .035 * no / no.std(), -.045, .16); h[:, 0] = h[:, -1] = 0
    X = P[None, :, 0] + N_[None, :, 0] * h; Z = P[None, :, 1] + N_[None, :, 1] * h; Z[:, 0] = Z[:, -1] = -.05; nu = len(P); ix = np.arange(ny * nu).reshape(ny, nu); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); mx, my, mz = [q.ravel()[F].mean(1) for q in (X, V, Z)]; F = F[~((np.hypot(mx, my) < loch) & (mz > 3))]
    me = bpy.data.meshes.new('gewoelbe'); me.from_pydata(np.stack([X, V, Z], -1).reshape(-1, 3).tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(m); me.update(); return link(bpy.data.objects.new('gewoelbe', me))
def rippe_netz(m, br=.36, vor=.13):
    """Betonbogen, ragt vor den Fels; Kanten gefast"""
    a, b, f = _bogen(-vor), _bogen(.10), .025; q = lambda P, Q, k: [(x + (u - x) * k, z + (w - z) * k) for (x, z), (u, w) in zip(P, Q)]; R_ = [[(x, y, z) for x, z in P] for P, y in ((b, -br / 2), (q(a, b, f / (vor + .1)), -br / 2), (a, -br / 2 + f), (a, br / 2 - f), (q(a, b, f / (vor + .1)), br / 2), (b, br / 2))]
    return netz([loft('rippe', R_, m, cap=False, closed=False, smooth=False)], 'rippe')

# ---------- Faesser ----------
P_FASS = [(0, .014), (.256, .014), (.265, .004), (.273, 0), (.2805, .006), (.2805, .020), (.274, .028), (.2725, .036), (.2725, .285), (.2755, .291), (.2822, .302), (.2836, .309), (.2822, .316), (.2755, .327), (.2725, .333), (.2725, .590), (.2755, .596), (.2822, .607), (.2836, .614), (.2822, .621), (.2755, .632), (.2725, .638), (.2725, .856), (.2745, .862)]
P_ZU = [(.284, .864), (.2888, .869), (.2895, .874), (.2895, .906), (.2888, .911), (.284, .916), (.268, .918), (.264, .914), (.256, .900), (.212, .898), (.206, .904), (.186, .904), (.180, .898), (.060, .898), (.055, .902), (0, .902)]
def schildflaeche(b, h, z, m, r=.2745, n=10, zu=0.):
    """auf den Mantel gebogenes Schild, Mitte nach −Y (zu = Drehung)"""
    w = b / r; V, F, UV = [], [], []
    for i in range(n + 1): a = -math.pi / 2 + zu + w * (i / n - .5); V += [(r * math.cos(a), r * math.sin(a), z - h / 2), (r * math.cos(a), r * math.sin(a), z + h / 2)]
    for i in range(n): F.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)); UV.append([(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)])
    return meshob('schild', V, F, UV, [0] * n, [m], smooth=True)
def fass_netz(st, nr, seg=48, fein=True):
    """geschlossenes Fass fuer die Regale, Schild nach −Y"""
    P = P_FASS + P_ZU
    if not fein: P = [P[i] for i in (0, 2, 4, 6, 8, 11, 14, 15, 18, 21, 22, 24, 26, 27, 29, 30, 32, 33, 36, 39)]
    T = [lathe('fass', P, [st], seg), schildflaeche(.17, .085, .748, nr, n=6)]
    if fein: a = -1.05; k = M('hebel', '#8d9298', .28, metal=1.); T += [box('hebel', (.115, .012, .026), (.2955 * math.cos(a), .2955 * math.sin(a), .890), k, .004, 2, rot=(0, 0, a + math.pi / 2)), box('schloss', (.030, .020, .034), (.297 * math.cos(a - .22), .297 * math.sin(a - .22), .890), k, .004, 2, rot=(0, 0, a - .22 + math.pi / 2))]
    return netz(T, 'fass')
def regal_netz(g, L_=1.32, x0=.97, t=.60, H_=2.42, z1=.16, z2=1.24, fein=True):
    """ein Regalfeld (zwei Faesser breit, zwei Boeden) an der rechten Seite, Vorderkante bei x0, Mitte bei y = 0"""
    e = empty('regal'); P = lambda o: parent(o, e); f = lambda q: q if fein else 0; k = M('regalkopf', '#747a80', .52, metal=1.); xs = (x0 + .025, x0 + t - .025)
    for x in xs:
        P(box('stuetze', (.050, .050, H_), (x, 0, H_ / 2), g, f(.006), 2)); P(box('fuss', (.11, .11, .012), (x, 0, .006), k, f(.003), 2)); P(box('kappe', (.054, .054, .012), (x, 0, H_ + .006), k, f(.003), 2))
        for z in (z1, z2): P(box('holm', (.040, L_ - .050, .075), (x, 0 + L_ / 2 * 0, z - .0425), g, f(.006), 2)) if False else [P(box('holm', (.040, L_ / 2 - .025, .075), (x, q * (L_ / 4 + .0125), z - .0425), g, f(.006), 2)) for q in (-1, 1)]
        [P(box('oben', (.034, L_ / 2 - .025, .040), (x, q * (L_ / 4 + .0125), H_ - .05), g, f(.005), 2)) for q in (-1, 1)]
    for z in (z1, z2):
        [P(box('auflage', (t - .09, .045, .028), (x0 + t / 2, y, z - .016), k, f(.004), 2)) for y in (-.46, -.20, .20, .46)]; [P(cyl('schraube', .008, .006, (x0 - .001, q * .012, z - .0425 + d), k, (0, math.pi / 2, 0), 8)) for q in (-1, 1) for d in (-.018, .018) if fein]
    P(box('quer', (t - .1, .034, .034), (x0 + t / 2, 0, H_ - .05), g, f(.005), 2)); return netz([e], 'regal')

# ---------- Lampen ----------
def lampe_netz():
    """Emailleleuchte an der Pendelstange, Unterkante des Schirms bei z = 0; Glaskugel und Innenseite leuchten ueber die Objektfarbe"""
    g = gruen(); w = lampen_glut('lampe_innen', 2.6, .16); k = lampen_glut('lampe_glas', 15., .02); d = M('lampe_dunkel', '#15181a', .5); P = [(.030, .205), (.052, .200), (.060, .165), (.095, .140), (.165, .100), (.222, .048), (.242, .008), (.243, 0), (.236, .001), (.216, .044), (.160, .092), (.092, .130), (.050, .140), (0, .142)]
    s = lathe('schirm', P, [g, w], 48, [0] * 7 + [1] * 6); o = [s, lathe('glas', [(0, .012), (.026, .018), (.046, .036), (.052, .060), (.046, .084), (.030, .112), (.030, .138)], [k], 24), cyl('stange', .011, .46, (0, 0, .43), d, verts=12), cyl('kappe', .055, .035, (0, 0, .64), d, verts=24, bevel=.008), cyl('fassung', .036, .05, (0, 0, .215), d, verts=20, bevel=.006)]; return netz(o, 'lampe')
def lampen_glut(name, st, grund):
    """leuchtet mit st mal Rot-Anteil der Objektfarbe (animierbar je Lampe)"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); oi = nt.nodes.new('ShaderNodeObjectInfo'); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(oi.outputs['Color'], s.inputs[0]); (Kn(nt, s.outputs[0]) * st).an(b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1., .74, .46, 1); b.inputs['Base Color'].default_value = srgb('#ece6d8'); b.inputs['Roughness'].default_value = .3; b.inputs['Specular IOR Level'].default_value = .3; return m

# ---------- Dunst in die Tiefe, haengt an den schon brennenden Lampen (rauscht nicht) ----------
def dunst_stollen(aus=(), D0=62.):
    """mischt in alle Materialien entfernungsabhaengigen Schimmer; Wert „front“ = bis zu diesem y brennen die Lampen, „hell“ = Staerke"""
    g = bpy.data.node_groups.new('stollendunst', 'ShaderNodeTree'); g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); N, L = g.nodes, g.links; gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    fr, he = wert(g, 'front', 60.), wert(g, 'hell', 1.); cd = N.new('ShaderNodeCameraData'); d = Kn(g, cd.outputs['View Distance']); lp = N.new('ShaderNodeLightPath'); ge = N.new('ShaderNodeNewGeometry'); y = xyz(g, ge.outputs['Position'])[1]; f = (1. - ((d - 3.2).m('MAXIMUM', 0.) / -D0).m('EXPONENT')) * Kn(g, lp.outputs['Is Camera Ray'])
    li = (fr / y.m('MAXIMUM', 1.)).ss(.0, 1.15); em = N.new('ShaderNodeEmission'); L.new(mische(g, li, (.006, .010, .016, 1.), (.365, .335, .300, 1.)), em.inputs[0]); he.an(em.inputs[1]); mx = N.new('ShaderNodeMixShader'); f.an(mx.inputs[0]); L.new(gi.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], go.inputs[0])
    for mt in bpy.data.materials:
        if mt.name in aus or not mt.use_nodes: continue
        nt = mt.node_tree; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if o is None or not o.inputs[0].links: continue
        q = o.inputs[0].links[0].from_socket; k = nt.nodes.new('ShaderNodeGroup'); k.node_tree = g; nt.links.new(q, k.inputs[0]); nt.links.new(k.outputs[0], o.inputs[0])
    return g.nodes['front'].outputs[0], g.nodes['hell'].outputs[0]
def flaechenlicht(name, loc, ziel, b, l, col, kamera=False, form='RECTANGLE', spread=None):
    """Flaechenlampe, b quer, l laengs (y); unsichtbar fuer die Kamera, in Spiegelungen sichtbar"""
    li = bpy.data.lights.new(name, 'AREA'); li.shape = form; li.size = b
    if form == 'RECTANGLE': li.size_y = l
    li.color = col; li.energy = 0.
    if spread: li.spread = spread
    o = link(bpy.data.objects.new(name, li)); o.location = loc; z = (Vector(ziel) - Vector(loc)).normalized(); y = Vector((0, 1, 0)); x = y.cross(-z).normalized(); y = (-z).cross(x); o.rotation_euler = Matrix((x, y, -z)).transposed().to_euler(); o.visible_camera = kamera; return o, li

# ---------- Technik im Gewoelbe ----------
def technik(y0, y1, tl=1.5):
    """zwei Lueftungsrohre mit Flanschen und Haengern, Kabelpritschen neben dem Scheitel; alles spiegelgleich"""
    bl_ = M('blech_d', '#a9aeb2', .30, metal=1., noise=.10, nscale=2.2); fl = M('flansch', '#7f868b', .38, metal=1.); ka = M('kabel_d', '#141619', .46, coat=.2); g = gruen(); L_ = y1 - y0; ym = (y0 + y1) / 2; x, z, r = 1.30, 3.02, .145; O = []
    for q in (-1, 1): O.append(cyl('rohr', r, L_, (q * x, ym, z), bl_, (math.pi / 2, 0, 0), 48))
    e = empty('st'); T = []
    for q in (-1, 1):
        T += [cyl('fl', r + .022, .030, (q * x, 0, z), fl, (math.pi / 2, 0, 0), 48, .004)] + [cyl('ha', .007, .42, (q * (x + d), .05, z + .24), fl, verts=8) for d in (-.10, .10)] + [box('bu', (.30, .035, .012), (q * x, .05, z - r - .008), fl, .003, 2)] + [cyl('sch', .008, .046, (q * x + (r + .010) * math.cos(a), 0, z + (r + .010) * math.sin(a)), fl, (math.pi / 2, 0, 0), 8) for a in np.arange(10) * TAU / 10]
        T += [box('pr', (.26, .030, .018), (q * .50, 0, 3.545), fl, .003, 2)] + [cyl('ph', .006, .30, (q * (.50 + d), 0, 3.68), fl, verts=8) for d in (-.12, .12)]
    me = netz(T, 'halter'); n = int(L_ / tl); O += [kopie(me, (0, y0 + tl * (i + .5), 0)) for i in range(n)]
    for q in (-1, 1): O += [cyl('ka', rr, L_, (q * (.50 + d), ym, 3.555 + rr), ka, (math.pi / 2, 0, 0), 10) for d, rr in ((-.085, .016), (-.045, .020), (.0, .014), (.036, .014), (.080, .018))]
    return O
def endwand(y, m):
    """Abschluss des Stollens: Betonwand mit gruenem Stahltor und Leuchte darueber"""
    g = gruen(); d = M('tor_dunkel', '#0e1a17', .5); box('ende', (4.4, .2, 4.3), (0, y + .1, 2.1), m); box('zarge', (1.9, .10, 2.5), (0, y - .02, 1.25), M('zarge', '#8b8477', .7), .02, 2)
    for q in (-1, 1): box('fluegel', (.82, .08, 2.3), (q * .42, y - .06, 1.16), g, .01, 2); box('riegel', (.10, .05, .05), (q * .10, y - .12, 1.15), d, .01, 2)
def schienen(y0, y1):
    """zwei buendig eingelassene Schienen mit Spurrille, dazu flache Rinnen vor den Regalen"""
    sh = M('schiene', '#b5b0a8', .20, metal=1., noise=.10, nscale=5); du = M('rille', '#0d0c0b', .7); ro = M('rost_d', '#3a3f41', .42, metal=1.); L_ = y1 - y0; ym = (y0 + y1) / 2; O = [box('schiene', (.052, L_, .024), (q * .30, ym, .000), sh, .004, 2) for q in (-1, 1)]; viele('rille', [(q * .255 - .018, q * .255 + .018, y0, y1) for q in (-1, 1)], du, .0025)
    viele('rinne', [(q * .845 - .055, q * .845 + .055, y0, y1) for q in (-1, 1)], du, .0025); st = netz([box('stab', (.098, .010, .008), (.845, .0, .004), ro, .002, 1)], 'stab'); T = []
    for q in (-1, 1): T.append((q * .845 - .058, q * .845 - .050, y0, y1)); T.append((q * .845 + .050, q * .845 + .058, y0, y1))
    viele('rand', T, ro, .006); V = [(q * .845 - .05, q * .845 + .05, y - .006, y + .006) for q in (-1, 1) for y in np.arange(y0, min(y1, 22), .032)]; viele('staebe', V, ro, .0055); return O

# ---------- Hauptfass mit Spannring, Deckel, Schwenkarm und Wagen ----------
def bogenprofil(name, P, a0, a1, n, m, cap=True):
    """Profil [(r, z), …] entlang eines Kreisbogens gezogen"""
    return loft(name, [[(r * math.cos(a), r * math.sin(a), z) for r, z in P] for a in np.linspace(a0, a1, n)], m, cap=cap)
def hauptfass(st, si):
    """offenes Fass (Boden z = 0) mit gerolltem Rand, innen matter; Schild 2165 nach −Y"""
    A_ = [(r, z) for r, z in P_FASS] + [(.279, .866), (.2822, .873), (.2826, .880), (.2805, .888), (.2755, .8925), (.2700, .8925), (.2655, .889), (.2638, .882)]; I_ = [(.2638, .882), (.2646, .868), (.2668, .860), (.2668, .620), (.2668, .480), (.2668, .333), (.2700, .327), (.2768, .316), (.2782, .309), (.2768, .302), (.2700, .291), (.2668, .285), (.2668, .040), (.262, .026), (.250, .020), (0, .020)]
    T = [lathe('aussen', A_, [st], 160), lathe('innen', I_, [si], 160), schildflaeche(.300, .150, .4615, m_schild(), .2748, 28)]; n_ = M('niet', '#aeb4b9', .25, metal=1.)
    for q in (-1, 1):
        for z in (.4015, .5215): a = -math.pi / 2 + q * .136 / .2748; T.append(cyl('niet', .0042, .003, (.2757 * math.cos(a), .2757 * math.sin(a), z), n_, (0, math.pi / 2, a), 12, .001))
    return kopie(netz(T, 'hauptfass'), name='hauptfass')
def deckel_netz(st, si):
    """Fassdeckel mit Dichtung und Nabe (z wie im geschlossenen Fass)"""
    g_ = M('gummi', '#101214', .55); d = M('dunkelstahl', '#6d757b', .30, metal=1.); T = [lathe('deckel', [(0, .902), (.055, .902), (.060, .898), (.180, .898), (.186, .904), (.206, .904), (.212, .898), (.252, .899), (.258, .905), (.262, .908), (.2790, .908), (.2812, .905), (.2812, .900), (.2790, .8975), (.262, .8975), (.2590, .894), (.2585, .880), (.255, .874), (.206, .874), (.200, .880), (.186, .880), (.180, .874), (.062, .874), (.056, .878), (0, .878)], [st, si], 160, [0] * 14 + [1] * 10)]
    T += [lathe('dichtung', [(.2620, .8978), (.2620, .8942), (.2645, .8928), (.2775, .8928), (.2795, .8942), (.2795, .8978)], [g_], 128), cyl('nabe', .042, .016, (0, 0, .910), d, verts=48, bevel=.004), cyl('nabe2', .024, .034, (0, 0, .932), d, verts=6, bevel=.003)] + [cyl('nm', .006, .008, (.033 * math.cos(a), .033 * math.sin(a), .921), d, verts=6) for a in np.arange(6) * TAU / 6]; return netz(T, 'fassdeckel')
def spannring(m, a1=-1.02, spalt=.10):
    """offener Spannring mit C-Profil; Luecke bei Winkel a1, dort sitzt das Schloss"""
    P = [(.2655, .9120), (.2680, .9180), (.2840, .9180), (.2888, .9130), (.2897, .9060), (.2897, .8700), (.2888, .8640), (.2845, .8595), (.2770, .8595), (.2765, .8620), (.2845, .8720), (.2862, .8790), (.2862, .9030), (.2840, .9075), (.2670, .9090)]; T = [bogenprofil('ring', P, a1 + spalt / 2, a1 + TAU - spalt / 2, 150, m)]
    for q in (-1, 1): a = a1 + q * (spalt / 2 + .03); T.append(box('lasche', (.018, .030, .036), (.298 * math.cos(a), .298 * math.sin(a), .891), m, .003, 2, rot=(0, 0, a)))
    return netz(T, 'spannring')
def hebel_netz(m, a1=-1.02, r=.2990, w=.52):
    """Spannhebel, liegt geschlossen am Ring an; Drehpunkt im Ursprung"""
    P = [(r, .879), (r + .0015, .877), (r + .0065, .877), (r + .008, .879), (r + .008, .903), (r + .0065, .905), (r + .0015, .905), (r, .903)]; o = bogenprofil('hebel', P, a1 - .085, a1 + w, 26, m); e = a1 + w; T = [o, cyl('ende', .0062, .030, ((r + .004) * math.cos(e), (r + .004) * math.sin(e), .891), m, verts=16, bevel=.002), cyl('bolzen', .0065, .044, ((r + .004) * math.cos(a1 - .085), (r + .004) * math.sin(a1 - .085), .891), M('niet', '#aeb4b9', .25, metal=1.), verts=16, bevel=.002)]; me = netz(T, 'hebel'); p = Vector(((r + .004) * math.cos(a1 - .085), (r + .004) * math.sin(a1 - .085), 0)); me.transform(Matrix.Translation(-p)); return me, p
YP, WP = .460, math.pi / 4                                                  # Abstand und Richtung der Schwenksaeule von der Fassachse (hinten rechts, frei neben der Blickachse)
def schwenkarm(g, d):
    """Arm mit Huelse um die Saeule (Drehpunkt im Ursprung) und Fuehrung ueber der Fassmitte bei (0, −YP)"""
    T = [cyl('huelse', .034, .15, (0, 0, 1.315), g, verts=40, bevel=.004), cyl('kragen', .040, .012, (0, 0, 1.236), d, verts=40, bevel=.003), cyl('kappe', .030, .012, (0, 0, 1.396), d, verts=40, bevel=.004), box('arm', (.030, YP - .02, .050), (0, -YP / 2, 1.345), g, .006, 3), box('strebe', (.012, .17, .020), (0, -.10, 1.292), g, .004, 2, rot=(.34, 0, 0)), cyl('fuehrung', .030, .085, (0, -YP, 1.345), g, verts=40, bevel=.005), cyl('fk', .026, .010, (0, -YP, 1.392), d, verts=40, bevel=.003)]; return netz(T, 'schwenkarm')
def spindel_netz(d):
    """Gewindespindel im Deckel, laeuft durch die Fuehrung des Arms; oben Handrad"""
    T = [lathe('gewinde', [(.0125 if i % 2 else .0148, .945 + i * .0045) for i in range(75)], [d], 20), lathe('rad', [(.060 + .0075 * math.cos(a), 1.315 + .0075 * math.sin(a)) for a in np.linspace(0, TAU, 13)], [M('handrad', '#1b1e20', .35, coat=.4)], 48), cyl('rn', .018, .022, (0, 0, 1.315), d, verts=24, bevel=.003)] + [box('sp', (.112, .008, .006), (0, 0, 1.315), d, .002, 2, rot=(0, 0, a)) for a in (0, math.pi / 3, 2 * math.pi / 3)]; return netz(T, 'spindel')
def wagen(g, d):
    """niedriger Schienenwagen, Fassachse im Ursprung, Oberkante z = 0,20"""
    gu_ = M('gummi', '#101214', .55); sh = M('radstahl', '#7d8489', .30, metal=1.); xp, yp = YP * math.cos(WP), YP * math.sin(WP); T = [box('platte', (.80, .98, .022), (0, .06, .180), g, .005, 2), box('matte', (.74, .92, .009), (0, .06, .1955), gu_, .003, 2)]
    for q in (-1, 1):
        T += [box('holm', (.045, .94, .060), (q * .212, .06, .138), g, .006, 2), box('stoss', (.05, .05, .05), (q * .20, -.43, .160), d, .006, 2), cyl('puffer', .036, .028, (q * .20, -.468, .160), gu_, (math.pi / 2, 0, 0), 32, .006)]
        for y in (-.27, .39): T += [cyl('rad', .070, .040, (q * .297, y, .082), sh, (0, math.pi / 2, 0), 48, .004), cyl('spur', .081, .012, (q * .266, y, .082), sh, (0, math.pi / 2, 0), 48, .002), cyl('nabe', .028, .054, (q * .300, y, .082), d, (0, math.pi / 2, 0), 24, .003), box('lager', (.018, .10, .07), (q * .243, y, .108), g, .004, 2)]
    kon = lathe('konus', [(.046, .214), (.030, .250), (.024, .252)], [g], 40); kon.location = (xp, yp, 0)
    for y in (-.27, .39): T.append(cyl('achse', .014, .56, (0, y, .082), sh, (0, math.pi / 2, 0), 16))
    T += [box('stirn', (.80, .020, .055), (0, -.422, .158), g, .005, 2), cyl('saeule', .024, 1.20, (xp, yp, .80), sh, verts=40), cyl('fuss', .070, .014, (xp, yp, .207), g, verts=40, bevel=.003), kon] + [cyl('b', .007, .010, (xp + .054 * math.cos(a), yp + .054 * math.sin(a), .218), sh, verts=6) for a in (math.pi / 4 + np.arange(4) * math.pi / 2)]
    for a in (math.pi / 6, 5 * math.pi / 6, 7 * math.pi / 6, 11 * math.pi / 6): T.append(box('keil', (.030, .060, .032), (.302 * math.cos(a), .302 * math.sin(a), .215), d, .006, 2, rot=(0, 0, a)))
    return kopie(netz(T, 'wagen'), name='wagen')

# ---------- Filmrolle und Filmstreifen ----------
def filmrolle(name='rolle'):
    """Spule: zwei Scheiben mit fuenf Fenstern, dazwischen der Wickel; Mitte im Ursprung, Achse z"""
    al = m_stahl('spule', '#7c848a', .22, .6); wi = bpy.data.materials.get('wickel')
    if wi is None:
        wi = bpy.data.materials.new('wickel'); nt, b = nodes(wi); x, y, z = xyz(nt, koord(nt)); r = (x * x + y * y).m('SQRT'); c = nt.nodes.new('ShaderNodeCombineXYZ'); (r * 900.).an(c.inputs[0]); n = rausch(nt, c.outputs[0], 1., 3); nt.links.new(farbe(nt, n, ((.3, '#0c0a08'), (.7, '#3a2f22'))), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .4; nt.links.new(hoecker(nt, n, .3, .0008), b.inputs['Normal'])
    K = lambda cx, cy, r, n, q=1: [(10 * (cx + r * math.cos(q * TAU * i / n)), 10 * (cy + r * math.sin(q * TAU * i / n))) for i in range(n)]; T = []
    for q in (-1, 1):
        o = shape3d('scheibe', [K(0, 0, .205, 120)] + [K(.124 * math.cos(a), .124 * math.sin(a), .046, 40, -1) for a in np.arange(5) * TAU / 5 + .3] + [K(0, 0, .013, 12, -1)], al, .1, .0009, .0004); o.rotation_euler = (0, 0, 0); o.location = (0, 0, q * .0215); T.append(o); T.append(lathe('bord', [(.2040 + .0018 * math.cos(a), q * .0215 + .0018 * math.sin(a)) for a in np.linspace(0, TAU, 9)], [al], 120))
    d = M('dunkelstahl', '#6d757b', .30, metal=1.); T += [lathe('wickel', [(.036, -.0175), (.1945, -.0175), (.195, -.017), (.195, .017), (.1945, .0175), (.036, .0175)], [wi], 128), cyl('kern', .036, .040, (0, 0, 0), M('gummi', '#101214', .55), verts=48), cyl('nabe', .028, .052, (0, 0, 0), d, verts=48, bevel=.003), cyl('kopf', .013, .036, (0, 0, .012), d, verts=6, bevel=.002)] + [cyl('st', .0045, .058, (.0205 * math.cos(a), .0205 * math.sin(a), 0), d, verts=6) for a in np.arange(3) * TAU / 3]; return netz(T, name)
RW = .195
WEG = [(.1955, 0, 0), (.1905, -.085, .001), (.150, -.185, .006), (.075, -.250, .011), (-.030, -.283, .013), (-.140, -.292, .011), (-.215, -.302, .007), (-.246, -.335, .002), (-.215, -.371, -.002), (-.145, -.392, -.005), (-.065, -.4265, -.0085), (0, -.455, -.012), (.070, -.4685, -.018), (.160, -.478, -.028), (.260, -.540, -.045), (.335, -.720, -.070), (.380, -1.05, -.10), (.395, -1.45, -.135)]
def filmweg(ds=.0035):
    """Punkte, Tangenten und Bogenlaenge des Filmwegs ab dem Ablaufpunkt am Wickel (Rollenmitte = Ursprung)"""
    from scipy.interpolate import CubicSpline
    P = np.array(WEG); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; sp = CubicSpline(c, P, bc_type=((1, (0, -1., 0)), (2, (0, 0, 0)))); f = sp(np.linspace(0, c[-1], 6000)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; s = np.linspace(0, d[-1], round(d[-1] / ds) + 1); Q = np.stack([np.interp(s, d, f[:, i]) for i in range(3)], 1); T = np.gradient(Q, s, axis=0); return s, Q, T / np.linalg.norm(T, axis=1)[:, None]
def filmstreifen(br=.035, nv=7):
    """hochkant stehender Film; UV: u = Bogenlaenge in m, v = 0 … 1 quer. Shader zeigt ihn nur bis zum freien Ende („ende“ in m), „wisch“ = Wischspur in mm, „hell“ = Durchlicht"""
    s, Q, T = filmweg(); n = len(s); N_ = np.stack([-T[:, 1], T[:, 0], np.zeros(n)], 1); N_ /= np.linalg.norm(N_, axis=1)[:, None]; H_ = np.cross(T, N_); H_ *= np.sign(H_[:, 2:3]); v = np.linspace(0, 1, nv); w = np.clip(s / .25, 0, 1) ** 2; tw = .10 * np.sin(s * 5.2 + .4) * w; quer = (v - .5) * br; bau = .0011 * (1 - (2 * v - 1) ** 2)
    def form(d): return (Q + N_ * d[:, None])[:, None] + (H_ * np.cos(tw)[:, None] + N_ * np.sin(tw)[:, None])[:, None] * quer[None, :, None] + N_[:, None] * bau[None, :, None]
    V = form(np.zeros(n)); ix = np.arange(n * nv).reshape(n, nv); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new('film'); me.from_pydata(V.reshape(-1, 3).tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); uv = me.uv_layers.new(name='UVMap'); U = np.stack([np.repeat(s, nv), np.tile(v, n)], 1); uv.data.foreach_set('uv', U[F.ravel()].ravel()); me.update(); o = link(bpy.data.objects.new('film', me)); o.shape_key_add(name='Basis'); me.materials.append(bpy.data.materials.new('film'))
    s0 = s[np.argmin(np.hypot(Q[:, 0], Q[:, 1] + .455))]; ru = w * (1 - .78 * np.exp(-((s - s0) / .12) ** 2)) * .007; K_ = []
    for k, ph in (('a', 0.), ('b', math.pi / 2)): q = o.shape_key_add(name=k); q.data.foreach_set('co', form(ru * np.sin(s * 9.5 + ph)).ravel()); q.value = 0.; q.slider_min = -2; K_.append(q)
    m = me.materials[0]; nt, b = nodes(m); N, L = nt.nodes, nt.links; us, vs, _ = xyz(nt, koord(nt, 'UV')); en, wi, he = wert(nt, 'ende', 9.), wert(nt, 'wisch', 0.), wert(nt, 'hell', 1.); u = (us - en) / FILM_L + FILM_0; c = N.new('ShaderNodeCombineXYZ'); u.an(c.inputs[0]); vs.an(c.inputs[1]); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{D}/d_film.png'); t.interpolation = 'Cubic'; t.extension = 'REPEAT'; L.new(c.outputs[0], t.inputs[0]); col, al = t.outputs[0], Kn(nt, t.outputs[1])
    im = bpy.data.images.load(f'{D}/d_wisch.png'); st = (1.5, 3., 6., 12., 25., 50.)
    for i, w_ in enumerate(st):                                             # von Stufe zu Stufe ueberblenden
        c2 = N.new('ShaderNodeCombineXYZ'); u.m('FRACT').an(c2.inputs[0]); (1. - ((1. - vs) * 455. + 8. + 472. * i) / 2832.).an(c2.inputs[1]); t2 = N.new('ShaderNodeTexImage'); t2.image = im; t2.extension = 'EXTEND'; L.new(c2.outputs[0], t2.inputs[0]); f = wi.ss(st[i - 1] * 1.05 if i else .55, w_ * 1.0); col = mische(nt, f, col, t2.outputs[0]); al = al * (1. - f) + Kn(nt, t2.outputs[1]) * f
    da = us.m('LESS_THAN', en) * al; cm = mische(nt, 1., col, (1., .845, .62, 1.), 'MULTIPLY'); L.new(cm, b.inputs['Emission Color']); he.an(b.inputs['Emission Strength']); b.inputs['Base Color'].default_value = (.012, .011, .010, 1); b.inputs['Roughness'].default_value = .22; b.inputs['Specular IOR Level'].default_value = .5; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); da.an(mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], next(q for q in N if q.type == 'OUTPUT_MATERIAL').inputs[0]); return o, K_, {k: N[k].outputs[0] for k in ('ende', 'wisch', 'hell')}
FILM_L, FILM_0 = .456, 0.
