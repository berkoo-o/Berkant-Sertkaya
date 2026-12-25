# Autobahn-Bausteine: Betonfahrbahn, Markierung, steckbare Leitplanke, Leitpfosten, blaue Tafel, Lampen, Leuchtscheine, Rauch
from krlib import *
OV = f'{D}/font_Overpass.ttf'

def beton_mat(name='beton', hell=.50, reifen=1., kachel=(30., 40.), gross=True):
    """Betonplatten mit Fugen, Flecken und dunklen Reifenspuren; Kachel in m, UV = Objektkoordinaten / Kachel"""
    pw, ph = 1500, 2000; R_ = np.random.default_rng(3); w_, h_ = kachel; x = (np.arange(pw) + .5) / pw * w_ - w_ / 2; y = (np.arange(ph) + .5) / ph * h_
    A = np.full((ph, pw), hell); no = lambda s, a: a * (lambda n: (n - n.mean()) / n.std())(gaussian_filter(R_.normal(size=(ph, pw)), s, mode='wrap')); A += no(1.6, .010) + no((70, 30), .010) + no((170, 100), .012)
    for c in (-8.0, -4.3, 4.3, 8.0):       # Rad- und Ölspuren je Fahrstreifen
        for q in (-.85, .85): A -= .030 * np.exp(-((x[None, :] - c - q) / .42) ** 2)
        A -= .022 * np.exp(-((x[None, :] - c) / .30) ** 2)
    pl = np.floor(y / 5.0).astype(int)[:, None] * 7 + np.floor((x + w_ / 2) / 3.75).astype(int)[None, :]; A += (np.random.default_rng(8).normal(size=pl.max() + 1) * .014)[pl]
    Bm = np.zeros_like(A)
    dy = np.abs((y + 2.5) % 5.0 - 2.5); Bm = np.maximum(Bm, np.exp(-(dy[:, None] / .022) ** 2)); 
    for xf in (-11.25, -6.15, -1.75, 1.75, 6.15, 11.25): Bm = np.maximum(Bm, np.exp(-((x[None, :] - xf) / .020) ** 2))
    A = A * (1 - .62 * Bm); F_ = np.stack([A * 1.015, A * .995, A * .955], 2); im = img_to_blender(np.clip(F_, 0, 1), name + '_c'); hb = np.clip(.75 - .75 * gaussian_filter(Bm, .8, mode='wrap') , 0, 1); ih = img_to_blender(hb, name + '_h', 'Non-Color')
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / w_, 1 / h_, 1); mp.inputs['Location'].default_value = (.5, 0, 0); L.new(tc.outputs['Object'], mp.inputs[0]); T = []
    for i in (im, ih): t = N.new('ShaderNodeTexImage'); t.image = i; L.new(mp.outputs[0], t.inputs[0]); T.append(t)
    col = T[0].outputs[0]
    if reifen:     # Gummiabrieb der Landungen: lange unregelmäßige Streifen in der Mitte
        sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0]); mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (2.6, .022, 1); L.new(tc.outputs['Object'], mp2.inputs[0]); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.; n2.inputs['Detail'].default_value = 4; L.new(mp2.outputs[0], n2.inputs['Vector']); r2 = N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = .50; r2.color_ramp.elements[1].position = .74; L.new(n2.outputs[0], r2.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .34 * reifen; L.new(r2.outputs[0], ml.inputs[0]); L.new(ml.outputs[0], mx.inputs[0]); L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (.035, .035, .038, 1); col = mx.outputs[2]
    kn = N.new('ShaderNodeTexNoise'); kn.inputs['Scale'].default_value = 130.; kn.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], kn.inputs['Vector']); kr = N.new('ShaderNodeMapRange'); kr.inputs['From Min'].default_value = .30; kr.inputs['From Max'].default_value = .70; kr.inputs['To Min'].default_value = .72; kr.inputs['To Max'].default_value = 1.22; L.new(kn.outputs[0], kr.inputs[0]); km = N.new('ShaderNodeVectorMath'); km.operation = 'SCALE'; L.new(col, km.inputs[0]); L.new(kr.outputs[0], km.inputs['Scale']); col = km.outputs[0]
    L.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .012; L.new(T[1].outputs[0], bp.inputs['Height']); vor = bp
    for sc, sk, st, di in (((1, 1, 1), 210., .55, .0022), ((1, 1, 1), 26., .35, .004), ((1.2, 95., 1), 1.6, .30, .003)):      # Korn, Buckel, Besenstrich quer zur Fahrt
        m3 = N.new('ShaderNodeMapping'); m3.inputs['Scale'].default_value = sc; L.new(tc.outputs['Object'], m3.inputs[0]); n3 = N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = sk; n3.inputs['Detail'].default_value = 5; L.new(m3.outputs[0], n3.inputs['Vector']); b3 = N.new('ShaderNodeBump'); b3.inputs['Strength'].default_value = st; b3.inputs['Distance'].default_value = di; L.new(n3.outputs[0], b3.inputs['Height']); L.new(vor.outputs[0], b3.inputs['Normal']); vor = b3
    L.new(vor.outputs[0], b.inputs['Normal']); return m
def flaeche(name, x0, x1, y0, y1, z, m, nx=1, ny=1):
    X, Y = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); V = [(a, b, z) for b in Y for a in X]; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); me.update(); return link(bpy.data.objects.new(name, me))
def viele(name, R_, m, z=.004):
    """viele Rechtecke (x0, x1, y0, y1) in einem Netz"""
    V, F = [], []
    for a, b, c, d in R_: n = len(V); V += [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]; F.append((n, n + 1, n + 2, n + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); me.update(); return link(bpy.data.objects.new(name, me))
def fahrbahn(y0, y1, halb=15., reifen=1., m=None):
    m = m or beton_mat(reifen=reifen); f = flaeche('fahrbahn', -halb, halb, y0, y1, 0, m); w = mat('markierung', '#e9e8e2', .5, bump=.25, bscale=9); R_ = []
    for x in (-10.05, 10.05): R_.append((x - .15, x + .15, y0, y1))
    for x in (-2.45, 2.45): R_.append((x - .075, x + .075, y0, y1))
    y = math.ceil(y0 / 18) * 18
    while y < y1: R_ += [(q * 6.15 - .075, q * 6.15 + .075, y, y + 6) for q in (-1, 1)]; y += 18
    viele('markierung', R_, w); return f
def planke_netz(L_=4.0):
    """Leitplanken-Element, beidseitig, mit zwei Pfosten samt Steckzapfen; Mitte unten = Ursprung"""
    st = M('zink', '#b9c0c6', .36, metal=1., noise=.10, nscale=3); dk = M('zapfen', '#565c61', .5, metal=1.); e = empty('planke'); W = [(0, 0), (.02, .035), (.075, .055), (.085, .105), (.03, .155), (.085, .205), (.075, .255), (.02, .275), (0, .31)]
    for q in (-1, 1):
        r = [[(q * (.20 + a), y, .46 + z) for a, z in W] + [(q * (.20 + a - .008), y, .46 + z) for a, z in W[::-1]] for y in (-L_ / 2 - .12, L_ / 2 + .12)]; parent(loft('welle', r, st, smooth=False), e); [parent(cyl('bolzen', .028, .02, (q * .245, y + d, .615), dk, (0, math.pi / 2, 0), 10), e) for y in (-L_ / 2, L_ / 2) for d in (-.08, .08)]
    for y in (-L_ / 4, L_ / 4): parent(box('pfosten', (.10, .055, .78), (0, y, .39), st, .008, 2), e); parent(box('arm', (.44, .06, .10), (0, y, .62), st, .008, 2), e); parent(box('zapfen', (.085, .045, .42), (0, y, -.21), dk, .006, 2), e)
    return netz([e], 'planke')
def huelsen(ys, x=0.): m = M('huelse', '#0b0c0d', .8); r = M('huelsenrand', '#6c7277', .45, metal=1.); viele('huelsen', [(x - .075, x + .075, y - .05, y + .05) for y in ys], m, .007); viele('huelsenrand', [(x - .115, x + .115, y - .09, y + .09) for y in ys], r, .005)
def leitpfosten_netz():
    w = M('lp_weiss', '#f1f1ec', .45); s_ = M('lp_schwarz', '#141414', .5); o = M('lp_refl', '#e9edf0', .15, coat=1.); e = empty('lp'); parent(box('p', (.12, .10, 1.0), (0, 0, .5), w, .03, 3), e); parent(box('b', (.124, .104, .23), (0, 0, .80), s_, .03, 3, rot=(0, .0, 0)), e); parent(box('r', (.045, .11, .16), (0, 0, .80), o, .006, 2), e); return netz([e], 'leitpfosten')
def tafel(text, b, h, groesse, zeilen=None):
    """blaue Autobahntafel mit weißem Rand; steht mit den Pfosten auf z = 0, Vorderseite zeigt nach −Y"""
    PXM = 180; W, H = round(b * PXM), round(h * PXM); im = Image.new('RGB', (W, H), '#0a3f96'); d = ImageDraw.Draw(im); q = round(.05 * PXM); d.rounded_rectangle((q, q, W - q, H - q), radius=round(.16 * PXM), outline='#f4f6f8', width=round(.055 * PXM))
    for (t, x, y, s_) in text: d.text((x * PXM, y * PXM), t, font=ImageFont.truetype(OV, round(s_ * PXM)), fill='#f7f8f9', anchor='lm')
    bl = img_to_blender(np.asarray(im, float) / 255, 'tafel'); m = bpy.data.materials.new('tafel'); nt, bs = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bl; nt.links.new(t.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .38; nt.links.new(t.outputs[0], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = .10
    e = empty('tafel'); parent(meshob('blatt', [(-b / 2, 0, 1.6), (b / 2, 0, 1.6), (b / 2, 0, 1.6 + h), (-b / 2, 0, 1.6 + h)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], [0], [m]), e); al = M('alu_tafel', '#9aa1a7', .4, metal=1.); parent(box('rueck', (b, .05, h), (0, .03, 1.6 + h / 2), al, .02), e); [parent(cyl('mast', .07, 1.6 + h, (x, .12, (1.6 + h) / 2), al, verts=20), e) for x in (-b * .32, b * .32)]; return e
def schein_mat(name, col, st=1., hart=2.2):
    """Leuchtschein: Fläche mit weichem Abfall zur Mitte, sonst durchsichtig; Stärke über den Wert „staerke“"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], g.inputs[0]); p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = hart; L.new(g.outputs[1], p.inputs[0]); ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.name = 'staerke'; ml.inputs[1].default_value = st; L.new(p.outputs[0], ml.inputs[0]); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb(col); L.new(ml.outputs[0], e.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(e.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1])
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t2 = N.new('ShaderNodeBsdfTransparent'); L.new(t2.outputs[0], mx.inputs[1]); L.new(a.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m, ml
def karte(name, m): me = bpy.data.meshes.new(name); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); me.update(); o = link(bpy.data.objects.new(name, me)); o.visible_shadow = False; return o
def zur_kamera(o, p, cam, s_, roll=0.): o.location = p; o.rotation_mode = 'QUATERNION'; d = (cam.location - Vector(p)); o.rotation_quaternion = d.to_track_quat('Z', 'Y') @ Euler((0, 0, roll)).to_quaternion(); o.scale = (s_,) * 3
def rauch_mat(name, col='#e9e4dd', seed=0.):
    """weiche Rauchkarte: Kreisabfall mal Rauschen; Deckkraft über „deck“, Rauschlage über „fluss“"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; L.new(tc.outputs['Object'], g.inputs[0]); mp = N.new('ShaderNodeMapping'); mp.name = 'fluss'; mp.inputs['Location'].default_value = (seed, seed * 1.7, 0); L.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.1; n.inputs['Detail'].default_value = 7; n.inputs['Distortion'].default_value = .6; L.new(mp.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .30; r.inputs['From Max'].default_value = .72; L.new(n.outputs[0], r.inputs[0])
    p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.25; L.new(g.outputs[1], p.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(p.outputs[0], a.inputs[0]); L.new(r.outputs[0], a.inputs[1]); d = N.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; d.name = 'deck'; d.use_clamp = True; d.inputs[1].default_value = 1.; L.new(a.outputs[0], d.inputs[0]); df = N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = srgb(col); tl = N.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = srgb(col); m1 = N.new('ShaderNodeMixShader'); m1.inputs[0].default_value = .6; L.new(df.outputs[0], m1.inputs[1]); L.new(tl.outputs[0], m1.inputs[2]); eg = N.new('ShaderNodeEmission'); eg.inputs[0].default_value = srgb('#ffd3a0'); eg.inputs[1].default_value = .22; ae = N.new('ShaderNodeAddShader'); L.new(m1.outputs[0], ae.inputs[0]); L.new(eg.outputs[0], ae.inputs[1]); m1 = ae; t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(d.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(m1.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m, d, mp

def deckel(rad=.46, m_ring=None):
    """Sprengschacht-Deckel: gusseiserne Platte mit Sechskantschraube in der Mitte, liegt bündig (Oberkante z = 0) in einem Betonring; Drehpunkt in der Mitte"""
    e = empty('deckel'); g = bpy.data.materials.get('guss') or mat('guss', '#4b4642', .40, metal=.85, noise=.16, nscale=7, bump=.16, bscale=70); ro = M('rost', '#6d4a33', .7, metal=.3, noise=.15, nscale=9, bump=.5, bscale=30); bl_ = M('schraube', '#8d9094', .30, metal=1., noise=.08, nscale=9)
    P = [(0, -.12), (rad - .012, -.12), (rad - .004, -.03), (rad - .010, -.006), (rad - .03, 0), (rad - .075, 0), (rad - .085, -.010), (rad - .105, -.010), (rad - .115, 0), (.205, 0), (.192, -.062), (.0, -.062)]; o = parent(lathe('platte', P, [g, ro], 96), e)
    for i in range(24): a = TAU * i / 24; r_ = .28 if i % 2 else .325; parent(box('noppe', (.052, .020, .010), (r_ * math.cos(a), r_ * math.sin(a), .001), g, .004, 2, rot=(0, 0, a + (math.pi / 4 if i % 2 else -math.pi / 4))), e)
    b = cyl('kopf', .092, .058, (0, 0, -.034), bl_, verts=6, bevel=.008); parent(b, e); parent(cyl('scheibe', .125, .014, (0, 0, -.056), bl_, verts=48, bevel=.004), e); parent(cyl('zapfen', .03, .012, (0, 0, -.003), bl_, verts=24, bevel=.004), e)
    for o_ in e.children: 
        if o_.name.startswith('platte'):
            for p_ in o_.data.polygons: p_.use_smooth = False
    return e, b
def schacht(loc, tiefe=5.2, ri=.30, rad=.46):
    """Betonring in der Fahrbahn und Röhre aus Betonringen nach unten"""
    be = bpy.data.materials.get('ringbeton') or mat('ringbeton', '#8f8a82', .8, bump=.5, bscale=14); dk = M('schachtbeton', '#77726a', .85, bump=.6, bscale=10); x, y, z = loc
    r1 = lathe('ring', [(rad + .004, -.12), (rad + .004, -.002), (rad + .012, .004), (rad + .115, .004), (rad + .125, -.004), (rad + .125, -.12)], [be], 96); r1.location = loc; r2 = lathe('sitz', [(rad + .004, -.12), (ri + .02, -.12), (ri, -.14)], [be], 96); r2.location = loc; n = round(tiefe / .75)
    for i in range(n): a = -.14 - i * .75; k = lathe('rohr', [(ri, a), (ri, a - .72), (ri + .022, a - .735), (ri, a - .75)], [dk], 96); k.location = loc
    b = cyl('boden', ri, .1, (x, y, z - .14 - n * .75), dk, verts=64); return [r1, r2, b]
