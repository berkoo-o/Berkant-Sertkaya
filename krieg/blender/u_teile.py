# Bausteine für Szene U: U-Bahnhof Pankstraße als Atombunker. Bahnsteig längs +Y, Bodenhöhe z = 0, Mitte x = 0. 1 Einheit = 1 m.
from bahn_teile import *
from wege import *
from figuren import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
PB, WA, ZD = 3.5, 6.7, 4.2              # halbe Bahnsteigbreite, Gleiswand, Unterkante Decke
GX, SO, GB = 4.95, -.95, -1.28          # Gleismitte, Schienenoberkante, Gleisbett
Y0, Y1 = -9., 46.                       # Halle von … bis …
FELD = 5.                               # Achsmaß der Pfeiler und Unterzüge (y = 2,5 + 5 k)
XR, XK, XP = 2.00, 3.24, 2.62           # Leuchten, Lüftungskanäle (außen über der Bahnsteigkante), Pfeiler
ACHSEN = [2.5 + FELD * k for k in range(-2, 9) if Y0 < 2.5 + FELD * k < Y1]

# ---------- Werkzeuge ----------
def nah(nt, a, b):
    """1 nahe der Kamera, 0 in der Ferne: feine Muster laufen aus, bevor sie flimmern können"""
    c = nt.nodes.new('ShaderNodeCameraData'); m = nt.nodes.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'
    for k, v in (('From Min', a), ('From Max', b), ('To Min', 1.), ('To Max', 0.)): m.inputs[k].default_value = v
    nt.links.new(c.outputs['View Distance'], m.inputs[0]); return m.outputs[0]
def rech(nt, op, a, b=None, c=None, clamp=False):
    """Rechenknoten: a, b, c sind Zahlen oder Ausgänge"""
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if hasattr(v, 'default_value') and hasattr(v, 'links'): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]
def misch(nt, f, a, b, art='MIX'):
    """Farbmischung; a, b sind Farben (Tupel) oder Ausgänge"""
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = art
    for i, v in ((0, f), (6, a), (7, b)):
        if hasattr(v, 'links'): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[2]
def buckel(nt, b, h, st, di, davor=None):
    p = nt.nodes.new('ShaderNodeBump'); p.inputs['Distance'].default_value = di; nt.links.new(h, p.inputs['Height'])
    if hasattr(st, 'links'): nt.links.new(st, p.inputs['Strength'])
    else: p.inputs['Strength'].default_value = st
    if davor is not None: nt.links.new(davor, p.inputs['Normal'])
    nt.links.new(p.outputs[0], b.inputs['Normal']); return p.outputs[0]
def rauschen(nt, vek, sc, det=3, rough=.5):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough
    if vek is not None: nt.links.new(vek, n.inputs['Vector'])
    return n.outputs[0]
def bild_mat(name, arr, rough=.3, coat=0., emit=0., uv=True, inter='Linear', spec=.5):
    """Material aus einem gezeichneten Bild (UV-Koordinaten 0 … 1)"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(arr, name); t.interpolation = inter; t.extension = 'EXTEND'
    nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08; b.inputs['Specular IOR Level'].default_value = spec
    if emit: nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
def kaesten(name, K, m):
    """viele Quader (Mitte x, y, z, Maße x, y, z) in einem Netz"""
    V, F = [], []
    for x, y, z, a, b, c in K:
        n = len(V); a, b, c = a / 2, b / 2, c / 2; V += [(x - a, y - b, z - c), (x + a, y - b, z - c), (x + a, y + b, z - c), (x - a, y + b, z - c), (x - a, y - b, z + c), (x + a, y - b, z + c), (x + a, y + b, z + c), (x - a, y + b, z + c)]
        F += [tuple(n + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); me.update(); return link(bpy.data.objects.new(name, me))
def stab(p, q, r, m, n=12):
    """Rundstab zwischen zwei Punkten"""
    p, q = Vector(p), Vector(q); v = q - p; u = v.orthogonal().normalized(); w = v.cross(u).normalized(); R_ = [[tuple(c + r * (math.cos(TAU * i / n) * u + math.sin(TAU * i / n) * w)) for i in range(n)] for c in (p, q)]; return loft('stab', R_, m)
def rohrzug(name, P, r, m, n=14):
    """Rohr entlang einer Punktfolge (glatt genug vorgeben)"""
    P = [Vector(p) for p in P]; R_ = []; u = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = (t.orthogonal() if u is None else u - t * u.dot(t)).normalized(); w = t.cross(u); R_.append([tuple(p + r * (math.cos(TAU * k / n) * u + math.sin(TAU * k / n) * w)) for k in range(n)])
    return loft(name, R_, m)
def rahmenring(w, h, r, n=6): return rrect_poly(w, h, r, n)
def tafelflaeche(name, b, h, m, loc=(0, 0, 0), rz=0.):
    """stehendes Rechteck mit UV 0 … 1, Vorderseite nach −Y, Mitte in loc"""
    o = meshob(name, [(-b / 2, 0, -h / 2), (b / 2, 0, -h / 2), (b / 2, 0, h / 2), (-b / 2, 0, h / 2)], [(0, 1, 2, 3)], [Q], [0], [m]); o.location = loc; o.rotation_euler = (0, 0, rz); return o
def schrift(d, xy, t, datei, px, fill, anchor='mm'): d.text(xy, t, font=ImageFont.truetype(f'{D}/{datei}', round(px)), fill=fill, anchor=anchor)

# ---------- Oberflächen ----------
def terrazzo_mat():
    """geschliffener Terrazzo: zwei Körnungen, dünne Plattenfugen, leichte Laufspuren"""
    m = bpy.data.materials.new('u_terrazzo'); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord').outputs['Object']; fein = nah(nt, 1.8, 6.5); col = srgb('#b7aea0'); so = N.new('ShaderNodeSeparateXYZ'); L.new(tc, so.inputs[0]); rr = rech(nt, 'SQRT', rech(nt, 'MULTIPLY_ADD', so.outputs[0], so.outputs[0], rech(nt, 'MULTIPLY', so.outputs[1], so.outputs[1])))
    def stufe(r0, w=.003):
        q = N.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; L.new(rr, q.inputs[0]); q.inputs['From Min'].default_value = r0 - w; q.inputs['From Max'].default_value = r0 + w; return q.outputs[0]
    # eingelegter Ring unter der Deckenöffnung in den Farben der Pfeiler: Braun, Orange, Ocker, dazwischen Messingfugen
    RI = (.74, .85, 1.07, 1.18); RF = ('#5c3724', '#b95a2b', '#c9943f'); st_ = [stufe(r) for r in RI]
    for i, c in enumerate(RF): col = misch(nt, rech(nt, 'SUBTRACT', st_[i], st_[i + 1]), col, srgb(c))
    ring = rech(nt, 'SUBTRACT', st_[0], st_[3]); fein = rech(nt, 'MULTIPLY', fein, rech(nt, 'MULTIPLY_ADD', ring, -.45, 1.))
    for sc, sch, ram in ((58., .40, ('#efe9dd', '#8d8478', '#5f564c', '#c89a6c', '#e2dacb', '#a29889')), (150., .36, ('#f3eee4', '#6b6257', '#a07a58', '#d8d0c2', '#80766a', '#efe9dd'))):
        v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; L.new(tc, v.inputs['Vector']); sp = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; e[0].color = srgb(ram[0]); e[1].position = 1 / 6; e[1].color = srgb(ram[1])
        for i in range(2, 6): q = e.new(i / 6); q.color = srgb(ram[i])
        L.new(sp.outputs[0], r.inputs[0]); gr = rech(nt, 'MULTIPLY_ADD', sp.outputs[1], .30, sch - .12); ma = N.new('ShaderNodeMapRange'); ma.interpolation_type = 'SMOOTHSTEP'; L.new(rech(nt, 'SUBTRACT', gr, v.outputs['Distance']), ma.inputs[0]); ma.inputs['From Min'].default_value = -.03; ma.inputs['From Max'].default_value = .05; col = misch(nt, rech(nt, 'MULTIPLY', ma.outputs[0], fein), col, r.outputs[0])
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc, sp.inputs[0]); fu = None
    for k, a in ((0, 1.), (1, 1.)):
        d = rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', rech(nt, 'FRACT', rech(nt, 'MULTIPLY_ADD', sp.outputs[k], 1 / a, 100.5)), .5)); q = N.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; L.new(d, q.inputs[0]); q.inputs['From Min'].default_value = .0022; q.inputs['From Max'].default_value = .0050; q.inputs['To Min'].default_value = 1.; q.inputs['To Max'].default_value = 0.; fu = q.outputs[0] if fu is None else rech(nt, 'MAXIMUM', fu, q.outputs[0])
    fu = rech(nt, 'MULTIPLY', fu, nah(nt, 5., 17.)); col = misch(nt, rech(nt, 'MULTIPLY', fu, .62), col, srgb('#4a4138'));
    for r in RI: col = misch(nt, rech(nt, 'SUBTRACT', stufe(r - .005, .002), stufe(r + .005, .002)), col, srgb('#a98a52'))
    fl = rauschen(nt, tc, .55, 4); col = misch(nt, 1., col, misch(nt, fl, (.80, .79, .77, 1), (1.12, 1.12, 1.12, 1)), 'MULTIPLY'); L.new(col, b.inputs['Base Color'])
    r1 = rauschen(nt, tc, 1.3, 5); L.new(rech(nt, 'MULTIPLY_ADD', r1, .22, .10), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .55; return m
def wandbild(px=80, k=.10):
    """Mosaik der Gleiswand: cremefarbene Kacheln, ein Band in Braun, Orange und Ocker schwingt auf und ab (Bild: y Y0 … Y1, z GB … ZD)"""
    ny, nz = round((Y1 - Y0) / k), round((ZD - GB) / k); y = Y0 + (np.arange(ny) + .5) * k; z = ZD - (np.arange(nz) + .5) * k; Y, Z = np.meshgrid(y, z); R_ = np.random.default_rng(4)
    u = (Y - 20.5) / 10.; w = np.tanh(3.4 * np.cos(TAU * u)) ; z0 = 1.92 + .98 * w; st = np.gradient(z0, k, axis=1); s = (Z - z0) / np.sqrt(1 + st * st)
    C = np.array([hexrgb(c) for c in ('#e9dcc1', '#6a3a22', '#d8692a', '#e3a13a', '#5b4334')], float) / 255; I = np.zeros(Y.shape, int); I[(s > -.60) & (s <= -.40)] = 1; I[(s > -.40) & (s <= .10)] = 2; I[(s > .10) & (s <= .40)] = 3; I[Z < .02] = 4
    A = C[I] * (1 + R_.normal(size=Y.shape + (1,)) * .035) * (1 + R_.normal(size=Y.shape + (3,)) * .010); q = round(k * px); A = np.repeat(np.repeat(A, q, 0), q, 1); f = np.ones(A.shape[:2]); f[::q] = f[:, ::q] = .72; return np.clip(A * f[..., None], 0, 1)
def pfeilerbild(px=200):
    """Verkleidung der Pfeiler: schmale stehende Riemchen, creme, mit braun-orangem Band; Breite 1,5 m Umfang, Höhe 3,9 m"""
    a, h = .05, .15; nx, nz = 30, 26; R_ = np.random.default_rng(6); C = np.array([hexrgb(c) for c in ('#eee3cc', '#6a3a22', '#d8692a', '#e3a13a')], float) / 255; I = np.zeros((nz, nx), int); I[13] = 3; I[14] = 2; I[15] = 2; I[16] = 1      # Zeile 0 = oben
    A = C[I] * (1 + R_.normal(size=(nz, nx, 1)) * .04); qx, qz = round(a * px), round(h * px); A = np.repeat(np.repeat(A, qz, 0), qx, 1); f = np.ones(A.shape[:2]); f[::qz] = f[1::qz] = .66; f[:, ::qx] = .72; return np.clip(A * f[..., None], 0, 1)
def blech_mat(name='u_blech', c='#c3c8cc', rough=.27):
    """verzinktes Wickelfalzrohr; Objektkoordinaten: Achse = Y, Ursprung auf der Achse"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord').outputs['Object']; b.inputs['Metallic'].default_value = 1.; sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc, sp.inputs[0]); a = rech(nt, 'DIVIDE', rech(nt, 'ARCTAN2', sp.outputs[2], sp.outputs[0]), TAU); f = rech(nt, 'FRACT', rech(nt, 'ADD', rech(nt, 'MULTIPLY_ADD', sp.outputs[1], 1 / .15, 200.), a)); d = rech(nt, 'ABSOLUTE', rech(nt, 'SUBTRACT', f, .5)); s = N.new('ShaderNodeMapRange'); s.interpolation_type = 'SMOOTHSTEP'; L.new(d, s.inputs[0]); s.inputs['From Min'].default_value = .0; s.inputs['From Max'].default_value = .055; s.inputs['To Min'].default_value = 1.; s.inputs['To Max'].default_value = 0.
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 26.; L.new(tc, v.inputs['Vector']); sc = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sc.inputs[0]); n = nah(nt, 3., 11.); fl = rauschen(nt, tc, 2.1, 4); L.new(rech(nt, 'ADD', rech(nt, 'MULTIPLY_ADD', fl, .22, rough - .11), rech(nt, 'MULTIPLY', rech(nt, 'MULTIPLY_ADD', sc.outputs[0], .10, -.05), n)), b.inputs['Roughness']); L.new(misch(nt, fl, srgb(c), srgb('#989fa5')), b.inputs['Base Color']); buckel(nt, b, s.outputs[0], rech(nt, 'MULTIPLY', n, .55), .006); return m
def beton_u(name, c, gross=.35):
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord').outputs['Object']; f = rauschen(nt, tc, gross, 6, .6); k = srgb(c); L.new(misch(nt, f, tuple(v * .70 for v in k[:3]) + (1,), tuple(min(1, v * 1.25) for v in k[:3]) + (1,)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; buckel(nt, b, rauschen(nt, tc, 22., 5), rech(nt, 'MULTIPLY', nah(nt, 3., 12.), .35), .012); return m

# ---------- Dunst, der mit dem Licht an- und ausgeht ----------
def hallendunst(D0, aus=()):
    """leichter Dunst nach Entfernung in allen Materialien (rauscht nicht); liefert den Farbeingang (schwarz = aus)"""
    g = bpy.data.node_groups.new('u_dunst', 'ShaderNodeTree'); g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); N, L = g.nodes, g.links; gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); cd = N.new('ShaderNodeCameraData'); lp = N.new('ShaderNodeLightPath')
    f = rech(g, 'SUBTRACT', 1., rech(g, 'EXPONENT', rech(g, 'DIVIDE', rech(g, 'MAXIMUM', rech(g, 'SUBTRACT', cd.outputs['View Distance'], 4.), 0.), -D0))); f = rech(g, 'MULTIPLY', f, lp.outputs['Is Camera Ray']); em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.; mx = N.new('ShaderNodeMixShader'); L.new(f, mx.inputs[0]); L.new(gi.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], go.inputs[0])
    for mt in bpy.data.materials:
        if mt.name.startswith(tuple(aus)) or not mt.use_nodes: continue
        nt = mt.node_tree; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if o is None or not o.inputs[0].links: continue
        q = o.inputs[0].links[0].from_socket; k = nt.nodes.new('ShaderNodeGroup'); k.node_tree = g; nt.links.new(q, k.inputs[0]); nt.links.new(k.outputs[0], o.inputs[0])
    return em.inputs[0]

# ---------- Halle ----------
def leuchten():
    """zwei durchlaufende Lichtbänder; je Feld ein eigenes Leuchtmaterial. Liefert [(y Mitte, Schalter, Farbe)]"""
    ws = M('u_leuchte', '#d9dad6', .4); al = M('u_alu', '#aab0b5', .35, metal=1.); e = empty('leuchte'); P = lambda o: parent(o, e); P(box('kanal', (.13, 2.34, .055), (0, 0, .055), ws, .012, 3)); [P(box('fassung', (.05, .035, .075), (0, q * 1.145, .0), ws, .008, 2)) for q in (-1, 1)]; st_ = M('u_haenger', '#4c4741', .8); [P(stab((0, q * .8, .08), (0, q * .8, ZD - 3.36), .009, st_, 8)) for q in (-1, 1)]; ln = netz([e], 'leuchte'); F_ = []
    n = 6; y = Y0 + 1.5
    while y < Y1 - .5:
        ym = y + FELD / 2
        if y >= Y1 - 1: break
        m = bpy.data.materials.new(f'u_roehre{len(F_)}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); lp = nt.nodes.new('ShaderNodeLightPath'); st = nt.nodes.new('ShaderNodeMapRange'); st.name = 'staerken'; nt.links.new(lp.outputs['Is Camera Ray'], st.inputs[0]); st.inputs['To Min'].default_value = 150.; st.inputs['To Max'].default_value = 16.; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1.; nt.links.new(st.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], em.inputs[1]); nt.links.new(em.outputs[0], o.inputs[0]); V, F = [], []
        for q in (-1, 1):
            for j in (0, 1):
                yy = y + 1.25 + 2.5 * j
                if yy > Y1 - 1.3: continue
                kopie(ln, (q * XR, yy, 3.36), 0, 1, 'leuchte'); b = len(V); V += [(q * XR + .019 * math.cos(TAU * i / n), yy + s * 1.13, 3.36 + .0 + .019 * math.sin(TAU * i / n)) for s in (-1, 1) for i in range(n)]; F += [(b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)]
        me = bpy.data.meshes.new('roehren'); me.from_pydata(V, [], F); me.materials.append(m); me.update(); link(bpy.data.objects.new('roehren', me)); F_.append((ym, mu.inputs[1], em.inputs[0], st)); y += FELD
    return F_
def kanaele():
    """blanke Wickelfalzrohre unter der Decke mit Flanschen, Schellen und Auslassgittern"""
    b = blech_mat(); fl = M('u_flansch', '#9aa1a7', .34, metal=1.); dk = M('u_gitter', '#23262a', .6); r = .38; n = 64; e = empty('schelle'); parent(loft('ring', [[(rr * math.cos(TAU * i / 40), y, rr * math.sin(TAU * i / 40)) for i in range(40)] for y, rr in ((-.030, r), (-.030, r + .022), (.030, r + .022), (.030, r))], fl, cap=False, smooth=False), e); sch = netz([e], 'schelle')
    e = empty('haenger'); [parent(stab((q * .30, 0, .24), (q * .30, 0, ZD - 3.45), .009, M('u_haenger', '#4c4741', .8), 8), e) for q in (-1, 1)]; ha = netz([e], 'haenger'); e = empty('auslass'); P = lambda o: parent(o, e); P(box('kragen', (.34, .78, .16), (0, 0, -r - .02), b, .012, 2)); P(box('loch', (.29, .73, .02), (0, 0, -r - .097), dk)); [P(box('lam', (.29, .010, .030), (0, -.33 + .066 * i, -r - .104), fl, rot=(.7, 0, 0))) for i in range(11)]; au = netz([e], 'auslass')
    for q in (-1, 1):
        o = loft('kanal', [[(r * math.cos(TAU * i / n), y, r * math.sin(TAU * i / n)) for i in range(n)] for y in (Y0, Y1)], b, cap=False); o.location = (q * XK, 0, 3.45); y = Y0 + 1.25
        while y < Y1: kopie(sch, (q * XK, y, 3.45)); kopie(ha, (q * XK, y + .16, 3.45)); y += 2.5
        for y in ACHSEN: kopie(au, (q * XK, y + 2.5, 3.45), 0, 1, 'auslass') if y + 3 < Y1 else None
def pfeiler_netz():
    """schlanker Pfeiler 0,40 × 0,40 m mit runden Kanten, Riemchen, dunklem Sockel und Edelstahlkanten"""
    m = bild_mat('u_riemchen', pfeilerbild(), .16, .6); so = M('u_sockel', '#4a382d', .3, coat=.5); ed = M('u_edel', '#c8ccd0', .22, metal=1.); e = empty('pfeiler'); P_ = rrect_poly(.40, .40, .07, 5); n = len(P_); L_ = [0.]
    for i in range(n): L_.append(L_[-1] + math.dist(P_[i], P_[(i + 1) % n]))
    V = [(x, y, z) for z in (.14, 3.9) for x, y in P_]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; U = [[(L_[i] / L_[n], 0), (L_[i + 1] / L_[n], 0), (L_[i + 1] / L_[n], 1), (L_[i] / L_[n], 1)] for i in range(n)]; parent(meshob('schaft', V, F, U, [0] * n, [m], smooth=True), e)
    parent(loft('sockel', [[(x * f, y * f, z) for x, y in P_] for z, f in ((0, 1.05), (.125, 1.05), (.14, 1.0))], so), e); return netz([e], 'pfeiler')
def bank_netz():
    """Sitzbank: Holzlatten auf Stahlbügeln, längs Y, 1,9 m"""
    ho = M('u_holz', '#8a5a33', .42, coat=.35, noise=.12, nscale=7); st = M('u_stahl_d', '#2b2e31', .45, metal=.6); e = empty('bank'); P = lambda o: parent(o, e); [P(box('latte', (.085, 1.9, .032), (-.17 + .115 * i, 0, .405), ho, .010, 3)) for i in range(4)]
    for y in (-.68, .68): P(box('traeger', (.46, .05, .035), (0, y, .371), st, .008, 2)); P(box('fuss', (.05, .05, .36), (0, y, .18), st, .008, 2)); P(box('platte', (.24, .16, .014), (0, y, .007), st, .004, 2))
    return netz([e], 'bank')
def korb_netz():
    """Papierkorb aus Edelstahl mit dunkler Öffnung"""
    ed = bpy.data.materials.get('u_korb') or brushed('u_korb', '#b4babf', .30, 2, .07); dk = M('u_gitter', '#23262a', .6); e = empty('korb'); P = lambda o: parent(o, e); P(lathe('mantel', [(.0, .05), (.185, .05), (.19, .06), (.19, .70), (.185, .715), (.175, .715), (.165, .66), (.0, .66)], [ed, dk], 48, [0, 0, 0, 0, 0, 1, 1])); P(lathe('haube', [(.0, .86), (.12, .855), (.19, .82), (.19, .805), (.0, .80)], [ed], 48)); [P(box('steg', (.02, .03, .13), (q * .178, 0, .755), ed, .004, 2)) for q in (-1, 1)]; P(cyl('fuss', .14, .05, (0, 0, .025), dk, verts=32)); return netz([e], 'korb')
def schild_mat(text, b, h, name, px=220, bg='#0c4396', st=.0):
    W, H = round(b * px), round(h * px); im = Image.new('RGB', (W * 2, H * 2), bg); d = ImageDraw.Draw(im); q = H * .075; d.rounded_rectangle((q, q, W * 2 - q, H * 2 - q), radius=H * .16, outline='#f5f7fa', width=round(H * .045)); schrift(d, (W, H * .985), text, IT6, H * 2 * .60, '#f7f9fb'); a = np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255; return bild_mat(name, a, .14, .7, st)
def halle(loecher):
    """feste Teile der Halle; loecher = [(x, y)] im Bahnsteig"""
    te = terrazzo_mat(); be = beton_u('u_decke', '#5d564e'); bd = beton_u('u_gleisbett', '#3d3a37', .8); ks = beton_u('u_kante', '#b9b3a8', 1.2); wm = bild_mat('u_wand', wandbild(), .17, .5); ws = M('u_linie', '#efeee9', .42)
    bo = box('bahnsteig', (2 * PB - .70, Y1 - Y0, .30), (0, (Y0 + Y1) / 2, -.15), te); bo.data.transform(Matrix.Translation(bo.location)); bo.location = (0, 0, 0)
    for x, y in loecher: stanzen(bo, x, y, 0, r=.50, dicke=.3)
    K = [(q * (PB - .175), y + .5, -.15, .346, .994, .30) for q in (-1, 1) for y in np.arange(Y0, Y1)]; kaesten('kante', K, ks); kaesten('unterbau', [(q * (PB - .55), (Y0 + Y1) / 2, (GB - .3) / 2, .2, Y1 - Y0, -GB - .3) for q in (-1, 1)], bd)
    # weiße Sicherheitslinie und Rillenplatten davor
    viele('linie', [(min(q * 3.02, q * 3.12), max(q * 3.02, q * 3.12), Y0, Y1) for q in (-1, 1)], ws, .0025)
    # Gleisbett, Schwellen, Schienen, Stromschiene
    [flaeche('gleisbett', min(q * (PB - .5), q * WA), max(q * (PB - .5), q * WA), Y0, Y1 + 34, GB, bd) for q in (-1, 1)]; kaesten('schwellen', [(q * GX, y, GB + .05, 2.3, .24, .12) for q in (-1, 1) for y in np.arange(Y0 + .3, Y1 + 30, .66)], beton_u('u_schwelle', '#57524c', 1.1)); sr = M('u_schiene', '#6b5b50', .5, metal=.8); sk = M('u_schienenkopf', '#d7dadd', .20, metal=1.)
    for q in (-1, 1):
        for d in (-.7525, .7525): x = q * GX + d; kaesten('schiene', [(x, (Y0 + Y1 + 34) / 2, SO - .10, .035, Y1 + 34 - Y0, .16), (x, (Y0 + Y1 + 34) / 2, SO - .185, .13, Y1 + 34 - Y0, .02), (x, (Y0 + Y1 + 34) / 2, SO - .022, .066, Y1 + 34 - Y0, .036)], sr); viele('kopf', [(x - .030, x + .030, Y0, Y1 + 34)], sk, SO)
        kaesten('stromschiene', [(q * 6.42, (Y0 + Y1) / 2, SO + .10, .14, Y1 - Y0, .06), (q * 6.42, (Y0 + Y1) / 2, SO + .02, .06, Y1 - Y0, .10)], M('u_strom', '#c9b27a', .5)); kaesten('kabelbahn', [(q * (WA - .06), (Y0 + Y1) / 2, -.42 - .13 * i, .05, Y1 - Y0, .045) for i in range(3)], M('u_kabel', '#1c1e20', .5))
    # Wände mit Mosaik
    for q in (-1, 1): V = [(q * WA, Y0, GB), (q * WA, Y1, GB), (q * WA, Y1, ZD), (q * WA, Y0, ZD)]; meshob('wand', V, [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], [0], [wm])
    # Decke mit Loch für die Ankunft, Unterzüge
    de = flaeche('decke', -WA, WA, Y0, Y1, ZD, be); stanzen(de, 0, 0, ZD, r=RR, dicke=0); [box('unterzug', (2 * WA, .36, .28), (0, y, ZD - .14), be, .015, 2) for y in ACHSEN]; pf = pfeiler_netz(); [kopie(pf, (q * XP, y, 0), 0 if q > 0 else math.pi, 1, 'pfeiler') for q in (-1, 1) for y in ACHSEN]
    # Rückwand
    meshob('rueckwand', [(-WA, Y0, GB), (WA, Y0, GB), (WA, Y0, ZD), (-WA, Y0, ZD)], [(0, 1, 2, 3)], [Q], [0], [be])
    kanaele(); bk, ko = bank_netz(), korb_netz(); BA = [(q, y) for q in (-1, 1) for y in (10., 20., 35.)]; [kopie(bk, (q * XP, y, 0), 0, 1, 'bank') for q, y in BA]; [kopie(ko, (q * XP, y - 1.42, 0), 0, 1, 'korb') for q, y in BA]
    sm = schild_mat('Pankstraße', 5.4, .95, 'u_schild'); ra = M('u_schildrand', '#dfe3e6', .3, metal=1.)
    for q in (-1, 1): o = tafelflaeche('schild', 5.4, .95, sm, (q * (WA - .075), 20.5, 1.42), -q * math.pi / 2); box('schildrueck', (.05, 5.46, 1.01), (q * (WA - .045), 20.5, 1.42), ra, .01, 2)
    return bo

def stirnwand():
    """Ende der Halle: zwei Tunnelmünder, in der Mitte die Treppe nach oben"""
    be = bpy.data.materials['u_decke']; dk = M('u_tunnel', '#1a1917', .9); fl = M('u_stirnfliese', '#e4d7bd', .2, coat=.4); br = M('u_stirnbraun', '#6a3a22', .2, coat=.4); T0, T1, TH = 3.3, 6.55, 2.95
    kaesten('stirn', [(0, Y1 + .2, (2.7 + ZD) / 2, 2 * T0, .4, ZD - 2.7)] + [(q * (.5 * (1.7 + T0)), Y1 + .2, (GB + 2.7) / 2 - .0, T0 - 1.7, .4, 2.7 - GB) for q in (-1, 1)] + [(q * (T0 + WA) / 2, Y1 + .2, (TH + ZD) / 2, WA - T0, .4, ZD - TH) for q in (-1, 1)] + [(q * (T1 + WA) / 2, Y1 + .2, (GB + TH) / 2, WA - T1, .4, TH - GB) for q in (-1, 1)], fl); kaesten('stirnband', [(0, Y1 - .012, 3.0, 2 * T0, .03, .20)], br)
    for q in (-1, 1): V = [(q * T0, Y1 + .4, GB), (q * T0, Y1 + .4, TH), (q * T1, Y1 + .4, TH), (q * T1, Y1 + .4, GB)]; V += [(x, Y1 + 34, z) for x, _, z in V]; meshob('tunnel', V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (4, 5, 6, 7)], [Q] * 4, [0] * 4, [dk])
    # Treppe
    st = beton_u('u_stufe', '#a9a297', 1.5); kaesten('stufen', [(0, Y1 + .55 + .30 * i, .08 + .16 * i, 3.4, .32, .17) for i in range(16)], st); kaesten('treppenwand', [(q * 1.8, Y1 + 3.2, 2.0, .2, 6., 5.0) for q in (-1, 1)] + [(0, Y1 + 6.3, 3.4, 3.8, .2, 6.)], fl); hl = M('u_edel', '#c8ccd0', .22, metal=1.); [stab((q * 1.62, Y1 + .4, 1.0), (q * 1.62, Y1 + 5.2, 3.56), .022, hl, 10) for q in (-1, 1)]; tm, tb = emis('u_tageslicht', '#dcebff', 7.); o = flaeche('tageslicht', -1.7, 1.7, Y1 + 1.2, Y1 + 6.2, 5.6, tm); return tb.inputs['Emission Strength']

# ---------- Anzeige aus Leuchtpunkten ----------
NXL, NYL = 200, 38
def led_text(art):
    """Inhalt der Anzeige als 200 × 38 Leuchtpunkte (0/1)"""
    k = 12; im = Image.new('L', (NXL * k, NYL * k), 0); d = ImageDraw.Draw(im); f = lambda s, t=IT6: ImageFont.truetype(f'{D}/{t}', round(s * k))
    if art == 'zug':
        d.text((47 * k, 26.6 * k), 'Wittenau', font=f(20.), fill=255, anchor='ls'); d.text((195 * k, 26.6 * k), '3 Min', font=f(20.), fill=255, anchor='rs')
    else: d.text((NXL * k / 2, 32.0 * k), '14 Tage', font=f(36., IT8), fill=255, anchor='ms')
    a = (np.asarray(im, float).reshape(NYL, k, NXL, k).mean((1, 3)) / 255 > .46).astype(float)
    if art == 'zug':          # Linienzeichen „U8“ Punkt für Punkt, damit das U ein U bleibt
        U_ = ['1111...1111'] * 11 + ['11111.11111', '11111111111', '11111111111', '.111111111.', '..1111111..']; A_ = ['...11111...', '.111111111.', '.1111.1111.', '1111...1111', '1111...1111', '.1111.1111.', '..1111111..', '..1111111..', '.1111.1111.', '1111...1111', '1111...1111', '1111...1111', '1111...1111', '.1111.1111.', '.111111111.', '...11111...']; B_ = np.ones((24, 33)); B_[[0, 0, 1, 0, 0, 1, -1, -1, -2, -1, -1, -2], [0, 1, 0, -1, -2, -1, 0, 1, 0, -1, -2, -1]] = 0
        for x, G in ((4, U_), (18, A_)): g = np.array([[c == '1' for c in z] for z in G], float); B_[4:20, x:x + 11] -= g
        a[7:31, 5:38] = B_
    return a
def led_mat(name, b, h, texte=('zug', 'tage'), farbe='#ffa21a'):
    """Punktraster steht fest, der Text läuft darüber: rolle 0 = erster Text, 1 = zweiter Text. Liefert (Material, Rolle, Stärke)"""
    A = np.concatenate([led_text(t) for t in texte] , 0); n = len(texte); m = bpy.data.materials.new(name); nt, bs = nodes(m); N, L = nt.nodes, nt.links; uv = N.new('ShaderNodeUVMap'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], sp.inputs[0]); U = rech(nt, 'MULTIPLY', sp.outputs[0], NXL); W_ = rech(nt, 'MULTIPLY', rech(nt, 'SUBTRACT', 1., sp.outputs[1]), NYL); ro = rech(nt, 'MULTIPLY', 0., NYL * (n - 1)); rv = ro.node.inputs[0]
    zu = rech(nt, 'ADD', rech(nt, 'FLOOR', U), .5); zv = rech(nt, 'ADD', rech(nt, 'ADD', rech(nt, 'FLOOR', W_), .5), rech(nt, 'FLOOR', rech(nt, 'ADD', ro, .001))); co = N.new('ShaderNodeCombineXYZ'); L.new(rech(nt, 'DIVIDE', zu, NXL), co.inputs[0]); L.new(rech(nt, 'SUBTRACT', 1., rech(nt, 'DIVIDE', zv, NYL * n)), co.inputs[1]); t = N.new('ShaderNodeTexImage'); t.image = img_to_blender(A, name, 'Non-Color'); t.interpolation = 'Closest'; t.extension = 'EXTEND'; L.new(co.outputs[0], t.inputs[0])
    dx = rech(nt, 'SUBTRACT', rech(nt, 'FRACT', U), .5); dy = rech(nt, 'SUBTRACT', rech(nt, 'FRACT', W_), .5); r = rech(nt, 'SQRT', rech(nt, 'ADD', rech(nt, 'MULTIPLY', dx, dx), rech(nt, 'MULTIPLY', dy, dy))); p = N.new('ShaderNodeMapRange'); p.interpolation_type = 'SMOOTHSTEP'; L.new(r, p.inputs[0]); p.inputs['From Min'].default_value = .34; p.inputs['From Max'].default_value = .47; p.inputs['To Min'].default_value = 1.; p.inputs['To Max'].default_value = .0
    pn = rech(nt, 'ADD', rech(nt, 'MULTIPLY', p.outputs[0], nah(nt, 5., 9.)), rech(nt, 'MULTIPLY', rech(nt, 'SUBTRACT', 1., nah(nt, 5., 9.)), .52)); hell = rech(nt, 'MULTIPLY', pn, rech(nt, 'ADD', rech(nt, 'MULTIPLY', t.outputs[0], 1.), .006)); st = rech(nt, 'MULTIPLY', hell, 1.5); bs.inputs['Base Color'].default_value = (.004, .004, .005, 1); bs.inputs['Roughness'].default_value = .55; bs.inputs['Specular IOR Level'].default_value = .12; bs.inputs['Emission Color'].default_value = srgb(farbe); L.new(st, bs.inputs['Emission Strength']); return m, rv, st.node.inputs[1]
def anzeige(y, led, kopf, z=3.0, b=2.10):
    """hängende Zugzielanzeige quer über dem Bahnsteig, Vorderseite nach −Y"""
    ge = M('u_gehaeuse', '#2a2e33', .38, metal=.7); al = M('u_alu', '#aab0b5', .35, metal=1.); h = .40 * b / 2.1 ; O = [box('gehaeuse', (b + .10, .17, h + .10), (0, y, z), ge, .022, 4)]; O.append(tafelflaeche('led', b, h, led, (0, y - .0875, z))); O.append(tafelflaeche('led', b, h, led, (0, y + .0875, z), math.pi)); O += [stab((q * .72, y, z + h / 2 + .04), (q * .72, y, ZD), .016, al, 10) for q in (-1, 1)]; return O

# ---------- Zug ----------
def yf(z): return .085 * max(0., z - 1.45) ** 1.7          # leicht nach hinten geneigte Stirn
def stirnplatte(name, w, h, r, xc, zc, vor, m, uv=False, n=6):
    """gewölbte Platte auf der Stirnseite: Rand läuft auf das Blech, Fläche steht um vor heraus"""
    P_ = rrect_poly(w, h, r, n); N_ = len(P_); V, F, U = [], [], []
    for f, d in ((1., 0.), (1., vor), (.985, vor + .004), (.80, vor + .004), (.55, vor + .004), (.28, vor + .004), (.02, vor + .004)): V += [(xc + x * f, yf(zc + y * f) - d, zc + y * f) for x, y in P_]
    for k in range(6):
        for i in range(N_): j = (i + 1) % N_; q = (k * N_ + i, k * N_ + j, (k + 1) * N_ + j, (k + 1) * N_ + i); F.append(q); U.append([((V[a][0] - xc) / w + .5, (V[a][2] - zc) / h + .5) for a in q])
    return meshob(name, V, F, U, [0] * len(F), [m], smooth=True)
def innenbild(L_=16.4, px=70):
    """Blick in den hellen Wagen: Wand, Lichtband, Haltestangen, Sitze, Fahrgäste als weiche Umrisse"""
    W, H = round(L_ * px), round(1.0 * px); im = Image.new('RGB', (W * 2, H * 2), '#e9dcc0'); d = ImageDraw.Draw(im); R_ = np.random.default_rng(3); p = 2 * px; d.rectangle((0, 0, W * 2, .16 * p), fill='#fffaf0'); d.rectangle((0, .80 * p, W * 2, H * 2), fill='#7d5a3a'); C = ('#8a3a2c', '#2f4a68', '#3c3c42', '#6b5a44', '#4f6a4a', '#93562f')
    for i in range(int(L_ / 1.1)):
        x = (.6 + i * 1.1) * p; d.rectangle((x - .02 * p, 0, x + .02 * p, H * 2), fill='#f3b41d')
        if R_.random() < .72: x += .5 * p + R_.uniform(-.12, .12) * p; z = R_.uniform(.30, .52) * p; d.ellipse((x - .105 * p, z - .13 * p, x + .105 * p, z + .13 * p), fill='#4a372c'); d.rounded_rectangle((x - .24 * p, z + .15 * p, x + .24 * p, H * 2.4), radius=.12 * p, fill=C[int(R_.random() * 6)])
    return np.asarray(im.filter(ImageFilter.GaussianBlur(3.5)).resize((W, H), Image.LANCZOS), float) / 255
def zug_netz(wagen=2, LW=16.0):
    """gelber Großprofilzug, frei gestaltet, ohne Logo: Stirn bei y = 0 nach −Y, Schienenoberkante z = 0. Liefert (Netz, Lichtstärken)"""
    ge = mat('u_zuggelb', '#f3b90f', .30, coat=1., coat_rough=.04); du = M('u_zug_dunkel', '#1c1f22', .45); gu = M('u_zug_gummi', '#141517', .7); ma = M('u_zug_maske', '#0c0e10', .18, coat=1.); gl = M('u_zug_glas', '#172026', .04, coat=1.); ch = M('u_zug_chrom', '#d4d8dc', .14, metal=1.); da = M('u_zug_dach', '#8f9397', .6); nah_ = M('u_zug_naht', '#7a5a05', .5); ro = M('u_zug_rot', '#5a0d0a', .15, coat=1.); W_ = []
    fe = bild_mat('u_zug_fenster', innenbild(), .06, 1., 1.6); W_.append((bpy.data.materials['u_zug_fenster'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 1.6)); im = Image.new('L', (150, 22), 0); ImageDraw.Draw(im).text((75, 19), 'U8 Hermannstr.', font=ImageFont.truetype(f'{D}/{BC}', 24), fill=255, anchor='ms'); z_ = np.repeat(np.repeat((np.asarray(im, float) > 120).astype(float), 5, 0), 5, 1); zi = bild_mat('u_zug_ziel', z_[..., None] * np.array([1., .55, .08]) + .004, .3, 0, 5.); W_.append((zi.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 5.)); li, lb = emis('u_zug_licht', '#fff1d6', 40.); W_.append((lb.inputs['Emission Strength'], 40.))
    e = empty('zug'); P = lambda o: parent(o, e); B, H, ZC = 2.65, 3.0, 1.92
    # Wagenkästen
    rg = lambda y, f, g, sch: [(x, y + sch * yf(z), z) for x, _, z in sring(y, B * f, H * g, ZC, 0, 8., 56)]
    R_ = [rg(0, f, g, 1.) for f, g in ((.02, .02), (.25, .25), (.5, .5), (.72, .72), (.88, .88), (.93, .94), (.955, .962))] + [rg(.02, .975, .98, 1.), rg(.06, .988, .990, 1.), rg(.13, .997, .998, 1.), rg(.24, 1., 1., 1.), rg(1.6, 1., 1., 0.), rg(LW, 1., 1., 0.)]; P(loft('kasten', R_, ge))
    for k in range(1, wagen): y0 = k * (LW + .45); P(loft('kasten', [rg(y0, .96, .97, 0.), rg(y0 + .08, 1., 1., 0.), rg(y0 + LW, 1., 1., 0.)], ge)); P(loft('balg', [rg(y0 - .47, .84, .88, 0.), rg(y0 + .02, .84, .88, 0.)], gu, cap=False))
    # Stirn: Maske, Scheiben, Zielanzeige, Lampen, Stoßleiste, Schürze, Kupplung, Wischer
    P(stirnplatte('maske', 2.30, 1.24, .17, 0, 2.52, .010, ma)); [P(stirnplatte('scheibe', 1.05, .84, .10, q * .565, 2.37, .018, gl)) for q in (-1, 1)]; P(stirnplatte('ziel', 1.16, .17, .02, 0, 2.985, .018, zi)); P(stirnplatte('leiste', 2.36, .075, .03, 0, .93, .030, gu)); P(stirnplatte('fuge', .012, .80, .004, 0, 1.36, .001, nah_))
    for q in (-1, 1):
        for r, x, m_ in ((.125, .86, li), (.062, .60, ro)):
            a = P(lathe('ring', [(r, 0), (r + .004, .035), (r + .022, .040), (r + .032, .030), (r + .034, -.02)], [ch], 48)); a.rotation_euler = (math.pi / 2, 0, 0); a.location = (q * x, yf(1.28), 1.28); b = P(lathe('glas', [(0, .034), (r * .6, .030), (r, .014)], [m_], 40)); b.rotation_euler = (math.pi / 2, 0, 0); b.location = (q * x, yf(1.28), 1.28)
        wi = P(box('wischer', (.016, .014, .62), (q * .50, yf(2.2) - .040, 2.20), gu, .004, 2, rot=(-math.atan(yf(2.5) - yf(2.0)) * 2, q * .42, 0))); P(rohrzug('griff', [(q * 1.20, yf(1.5) - .01, 1.45), (q * 1.20, -.06, 1.48), (q * 1.20, -.06, 1.86), (q * 1.20, yf(1.9) - .01, 1.89)], .012, ch, 10))
    P(box('schuerze', (2.36, .9, .34), (0, .52, .33), du, .07)); P(box('kuppl', (.30, .50, .24), (0, -.06, .56), du, .05)); P(cyl('kopf', .15, .10, (0, -.33, .56), ch, (math.pi / 2, 0, 0), 32, .02)); n1 = P(text3d('2718', .15, M('u_zug_zahl', '#1a1a1a', .5), .001, 0)); n1.data.offset = 0; n1.location = (0, -.006, 1.17)
    # Seiten: Fenster, Doppeltüren, Fugen
    U = lambda y, a, z, h_: [((y - a / 2) / LW, (z - h_ / 2 - 1.70) / 1.0), ((y + a / 2) / LW, (z - h_ / 2 - 1.70) / 1.0), ((y + a / 2) / LW, (z + h_ / 2 - 1.70) / 1.0), ((y - a / 2) / LW, (z + h_ / 2 - 1.70) / 1.0)]
    def seite(yk, y, a, z, h_, x, m_, q, rr=.07):
        p = rrect_poly(a, h_, rr, 5); V = [(q * x, yk + y + u, z + v) for u, v in p]; f = tuple(range(len(V))) if q > 0 else tuple(range(len(V)))[::-1]; uv = [((y + p[i][0]) / LW, (z + p[i][1] - 1.70) / 1.0) for i in f]; return P(meshob('s', V, [f], [uv], [0], [m_]))
    for k in range(wagen):
        yk = k * (LW + .45)
        for q in (-1, 1):
            for yt in (3.0, 8.0, 13.0):
                [P(box('tuerfuge', (.012, .014, 1.98), (q * 1.327, yk + yt + d, 1.62), nah_, 0)) for d in (-.66, 0, .66)]; P(box('tuerfuge', (.012, 1.33, .014), (q * 1.323, yk + yt, 2.61), nah_, 0))
                for d in (-.33, .33): seite(yk, yt + d, .50, 2.12, .84, 1.331, ma, q); seite(yk, yt + d, .43, 2.12, .77, 1.334, fe, q, .05)
            for yt, a in ((1.55, .95), (5.5, 2.9), (10.5, 2.9), (14.8, 1.55)): seite(yk, yt, a + .08, 2.12, .92, 1.331, ma, q); seite(yk, yt, a, 2.12, .84, 1.334, fe, q, .05)
            P(box('sockel', (.02, LW - .5, .10), (q * 1.318, yk + LW / 2, .80), gu, .004, 2)); P(box('trittkante', (.05, LW - .9, .30), (q * 1.20, yk + LW / 2 + .2, .40), du, .02))
        P(box('dachgeraet', (1.3, 3.0, .16), (0, yk + 5, 3.44), da, .05)); P(box('dachgeraet', (1.3, 3.0, .16), (0, yk + 11.5, 3.44), da, .05))
        for y in (2.6, 4.7, 11.6, 13.7):
            for q in (-1, 1): P(cyl('rad', .42, .12, (q * .7525, yk + y, .42), du, (0, math.pi / 2, 0), 32, .02))
        [P(box('gestell', (2.1, 3.0, .28), (0, yk + y, .48), du, .06)) for y in (3.65, 12.65)]
    return netz([e], 'zug'), W_
