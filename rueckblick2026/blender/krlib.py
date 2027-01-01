# Bausteine für „Für einen Krieg vorbereitet“: Kampfjet, Autos, Lkw, Leitplanken, Schilder, Bäume. 1 Einheit = 1 m, Fahrtrichtung und Nase nach −Y.
from sylib import *
TAU = 2 * math.pi

# ---------- Körper aus Ringen ----------
def loft(name, rings, m, cap=True, closed=True, sub=0, smooth=True, mi=None, mats=None):
    """rings: Liste gleich langer Punktlisten (Ringe) → Netz aus Vierecken; sub = Unterteilung"""
    n = len(rings[0]); V = [tuple(p) for R_ in rings for p in R_]; F = []; I = []
    for k in range(len(rings) - 1):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); I.append(mi(k, i) if mi else 0)
    if cap: F += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]; I += [I[0], I[-1]]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(x) for x in (mats or [m])]
    me.polygons.foreach_set('use_smooth', [smooth] * len(F)); me.polygons.foreach_set('material_index', I); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o
def sring(y, w, h, zc, xc=0., e=2.2, n=28, unten=1.):
    """Superellipse quer zur Flugrichtung; e = 2 rund, größer = kastiger; unten = Höhenfaktor der unteren Hälfte"""
    R_ = []
    for i in range(n):
        a = TAU * i / n; c, s_ = math.cos(a), math.sin(a); x = math.copysign(abs(c) ** (2 / e), c) * w / 2; z = math.copysign(abs(s_) ** (2 / e), s_) * h / 2; R_.append((xc + x, y, zc + (z if z > 0 else z * unten)))
    return R_
def fluegel(name, wurzel, spitze, dicke, m, achse='x', n=14):
    """Tragfläche zwischen Wurzel- und Spitzenprofil: ((x, y vorn, y hinten, z), …); dicke = (Wurzel, Spitze) in m"""
    def prof(x, y0, y1, z, d):
        P = []
        for i in range(n): u = i / (n - 1); t = d * 2.6 * (.2969 * math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4) / .52; P.append((u, t))
        o = [(u, t) for u, t in P] + [(u, -t * .55) for u, t in P[::-1][1:-1]]
        return [((x + 0, y0 + (y1 - y0) * u, z + t) if achse == 'x' else (x + t, y0 + (y1 - y0) * u, z)) for u, t in o]
    R_ = []; K = 7
    for k in range(K): q = k / (K - 1); a = [lerp(p, s_, q) for p, s_ in zip(wurzel, spitze)]; R_.append(prof(*a, lerp(dicke[0], dicke[1], q)))
    return loft(name, R_, m)

def jetlack(name='jetlack', c1='#8d969e', c2='#737d87'):
    """Mattes Grau mit Blechstößen, Wartungsklappen und leichten Laufspuren; Koordinaten = Objektkoordinaten in m"""
    m = bpy.data.materials.new(name); nt, b = nodes(m); N = nt.nodes; L = nt.links; tc = N.new('ShaderNodeTexCoord'); b.inputs['Roughness'].default_value = .46; b.inputs['Coat Weight'].default_value = .12
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .32; n1.inputs['Detail'].default_value = 2; L.new(tc.outputs['Object'], n1.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .47; r.color_ramp.elements[1].position = .53; r.color_ramp.elements[0].color = srgb(c1); r.color_ramp.elements[1].color = srgb(c2); L.new(n1.outputs[0], r.inputs[0])
    fac = None
    for sc, rot, w in (((1, 1, 1), (0, 0, 0), .010), ((1, 1, 1), (0, math.pi / 2, 0), .010)):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = rot; mp.inputs['Scale'].default_value = sc; L.new(tc.outputs['Object'], mp.inputs[0]); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.; br.inputs['Mortar Size'].default_value = w; br.inputs['Mortar Smooth'].default_value = .2; br.offset = .0; br.squash = .62; br.squash_frequency = 3
        br.inputs['Brick Width'].default_value = 1.35; br.inputs['Row Height'].default_value = .78; br.inputs['Color1'].default_value = br.inputs['Color2'].default_value = (0, 0, 0, 1); br.inputs['Mortar'].default_value = (1, 1, 1, 1); L.new(mp.outputs[0], br.inputs['Vector'])
        if fac is None: fac = br.outputs['Color']
        else: mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'LIGHTEN'; mx.inputs[0].default_value = 1; L.new(fac, mx.inputs[6]); L.new(br.outputs['Color'], mx.inputs[7]); fac = mx.outputs[2]
    d = N.new('ShaderNodeMix'); d.data_type = 'RGBA'; d.blend_type = 'MULTIPLY'; bw = N.new('ShaderNodeMath'); bw.operation = 'MULTIPLY'; bw.inputs[1].default_value = .55; L.new(fac, bw.inputs[0]); L.new(bw.outputs[0], d.inputs[0]); L.new(r.outputs[0], d.inputs[6]); d.inputs[7].default_value = (.12, .13, .15, 1); L.new(d.outputs[2], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.invert = True; bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .02; L.new(fac, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m

def jet(fahrwerk=True, bremse=0., brenner=0., lack=None):
    """zweistrahliger Kampfjet mit Doppelleitwerk (frei gestaltet, ohne Hoheitszeichen), 19 m lang, 13 m Spannweite; steht mit den Rädern auf z = 0"""
    e = empty('jet'); L = lack or jetlack(); dkl = mat('jet_dunkel', '#1c2024', .5); rad = mat('jet_radom', '#4a5158', .42, coat=.2); inn = mat('jet_schacht', '#08090a', .7); met = mat('jet_duese', '#5d564f', .32, metal=1., noise=.12, nscale=5); alu = mat('jet_alu', '#c9ced3', .35, metal=1.); gum = mat('jet_reifen', '#121315', .8); gl = glas_mat('jet_glas', '#6f7f86', .03, .75, 1.35); weiss = mat('jet_weiss', '#e8ebee', .4)
    Z = 2.02; P = []
    def add(o, loc=None): parent(o, e); P.append(o); return o
    # Rumpf vorn mit Radarnase
    S = [(-9.75, .04, .04, -.20), (-9.45, .30, .30, -.19), (-8.9, .62, .60, -.16), (-8.2, .92, .90, -.11), (-7.5, 1.14, 1.16, -.05), (-7.0, 1.26, 1.32, -.01), (-6.2, 1.42, 1.50, .02), (-5.2, 1.54, 1.62, .04), (-4.2, 1.62, 1.70, .05), (-3.0, 1.74, 1.72, .05), (-1.5, 2.1, 1.66, .06), (.5, 2.5, 1.56, .08), (2.5, 2.6, 1.42, .08), (4.5, 2.3, 1.18, .06), (6.2, 1.5, .84, .04), (7.8, .62, .46, .02), (8.6, .18, .22, .0)]
    add(loft('rumpf', [sring(y, w, h, Z + z, e=2.25) for y, w, h, z in S], L, sub=1, mats=[rad, L], mi=lambda k, i: 0 if k < 5 else 1)); add(cyl('sonde', .022, .8, (0, -10.05, Z - .20), alu, (math.pi / 2, 0, 0), 12))
    # Rückenwulst und Kanzel
    add(loft('ruecken', [sring(y, w, h, Z + z, e=2.0) for y, w, h, z in ((-3.6, .92, .5, .86), (-2.6, 1.0, .74, .78), (-1.2, 1.1, .66, .74), (.8, 1.2, .5, .74), (3.0, 1.1, .34, .66), (5.0, .6, .16, .56))], L, sub=1))
    add(loft('kanzel', [sring(y, w, h, Z + z, e=2.0) for y, w, h, z in ((-7.05, .10, .06, .60), (-6.75, .56, .46, .64), (-6.3, .82, .92, .70), (-5.6, .98, 1.26, .78), (-4.8, .99, 1.30, .80), (-4.0, .90, 1.02, .82), (-3.4, .74, .60, .86), (-3.1, .4, .3, .88))], gl, sub=1))
    for y, w, h, z in ((-6.12, .92, 1.06, .725), (-3.72, .85, .82, .845)): add(loft('buegel', [sring(y - .05, w, h, Z + z, e=2.), sring(y + .05, w * 1.02, h * 1.02, Z + z, e=2.)], L, cap=False)).modifiers.new('d', 'SOLIDIFY').thickness = .05
    add(box('sitz', (.46, .30, .95), (0, -4.55, Z + .72), dkl, .06, rot=(-.22, 0, 0))); add(cyl('helm', .16, .30, (0, -4.95, Z + 1.02), weiss, (0, 0, 0), 24, .08)); add(box('pilot', (.52, .34, .5), (0, -4.9, Z + .66), mat('jet_anzug', '#4a5136', .8), .1))
    for q in (-1, 1):
        # Lufteinläufe: Kasten mit schräger Öffnung, geht in die Triebwerksgondel über
        R_ = []
        for y, xc, w, h, zc, ex in ((-3.35, 1.36, .98, 1.62, -.10, 9), (-2.4, 1.38, 1.02, 1.66, -.10, 8), (-1., 1.38, 1.08, 1.66, -.09, 7), (1., 1.30, 1.16, 1.60, -.08, 5), (3., 1.12, 1.24, 1.50, -.06, 3.6), (5., .92, 1.28, 1.40, -.03, 2.6), (6.8, .80, 1.26, 1.30, .0, 2.1), (8.0, .76, 1.16, 1.16, .02, 2.)):
            r_ = sring(y, w, h, Z + zc, q * xc, ex); R_.append([(x, yy + (-.62 * (z - Z - zc) / h if y < -3 else 0), z) for x, yy, z in r_])
        add(loft('gondel', R_, L, cap=False)); r_ = [[(x * .0 + (x - q * 1.36) * .90 + q * 1.36, y + .02 + k * .5, (z - Z + .10) * .92 + Z - .10) for x, y, z in R_[0]] for k in range(4)]; add(loft('einlauf', r_, inn, cap=False)); add(loft('einlaufwand', [r_[-1], [(q * 1.36, r_[-1][0][1] + .4, Z - .1)] * len(r_[-1])], inn, cap=False)); add(loft('lippe', [R_[0], r_[0]], alu, cap=False))
        # Flügel, Höhen- und Seitenleitwerk
        add(fluegel('fluegel', (q * 1.72, -1.35, 5.55, Z + .34), (q * 6.52, 3.25, 5.45, Z + .26), (.42, .10), L)); add(fluegel('strake', (q * .95, -4.1, 2.0, Z + .30), (q * 1.86, -1.2, 2.0, Z + .33), (.12, .30), L))
        add(fluegel('hoehe', (q * 1.42, 5.9, 9.35, Z + .02), (q * 4.35, 8.35, 9.95, Z - .02), (.20, .06), L)); t = add(fluegel('seite', (0, 4.75, 8.75, 0), (0, 7.55, 8.95, 3.15), (.20, .07), L, 'z')); t.location = (q * 1.62, 0, Z + .30); t.rotation_euler = (0, q * .06, 0); add(cyl('spitze', .07, 1.5, (q * 1.81, 8.2, Z + 3.45), dkl, (math.pi / 2, 0, 0), 16, .03))
        add(box('ausleger', (.5, 4.6, .42), (q * 1.55, 6.6, Z + .10), L, .16))
        # Düsen mit Lamellen
        d = add(lathe('duese', [(.60, 0), (.62, .25), (.60, .55), (.54, .95), (.47, 1.30), (.44, 1.30), (.50, .9), (.54, .4), (.5, .1), (.0, .05)], [met, inn], 40, [0, 0, 0, 0, 0, 1, 1, 1, 1])); d.rotation_euler = (-math.pi / 2, 0, 0); d.location = (q * .76, 7.85, Z + .02)
        if brenner:
            fl = bpy.data.materials.new('flamme'); nt, b_ = nodes(fl); b_.inputs['Base Color'].default_value = (0, 0, 0, 1); b_.inputs['Emission Color'].default_value = srgb('#ff9a4a'); b_.inputs['Emission Strength'].default_value = 26 * brenner; add(loft('flamme', [sring(8.7 + y, w, w, Z + .02, q * .76, 2.) for y, w in ((0, .78), (.8, .72), (1.8, .52), (2.8, .26), (3.6, .04))], fl))
        # Außentank und Pylon
        add(box('pylon', (.12, 2.2, .5), (q * 3.05, 2.6, Z - .02), L, .05)); add(loft('tank', [sring(y, w, w, Z - .52, q * 3.05, 2.) for y, w in ((-1.2, .04), (-.7, .36), (.2, .60), (1.8, .66), (3.6, .62), (4.8, .34), (5.4, .05))], L, sub=1))
        if fahrwerk:
            add(cyl('bein', .10, 1.35, (q * 1.42, 1.35, 1.02), weiss, (0, q * .10, 0), 20)); add(cyl('strebe', .05, 1.2, (q * 1.25, .9, 1.15), alu, (.7, 0, 0), 14)); add(cyl('rad', .46, .32, (q * 1.62, 1.35, .46), gum, (0, math.pi / 2, 0), 40, .07)); add(cyl('felge', .24, .34, (q * 1.62, 1.35, .46), weiss, (0, math.pi / 2, 0), 28, .03)); add(box('klappe', (.05, 1.5, .8), (q * 1.95, 1.3, 1.22), weiss, .02, rot=(0, q * -.12, 0)))
    add(box('mitte', (1.5, 8.6, .9), (0, 3.2, Z - .05), L, .2)); lk = []
    if fahrwerk:
        add(cyl('bugbein', .075, 1.35, (0, -5.35, .92), weiss, (0, 0, 0), 18)); [add(cyl('bugrad', .30, .16, (q * .13, -5.35, .30), gum, (0, math.pi / 2, 0), 32, .04)) for q in (-1, 1)]; add(box('bugklappe', (.6, .05, .7), (0, -5.05, 1.05), weiss, .02))
        lm, lb = emis('landelicht', '#fff4dd', 1.); [lk.append(add(cyl('licht', .13, .08, (q * .20, -5.47, .98), lm, (math.pi / 2, 0, 0), 24, .02))) for q in (-1, 1)]; e['licht'] = 'landelicht'
    br_ = add(box('bremse', (1.05, 2.4, .05), (0, 1.2, 0), L, .02)); br_.data.transform(Matrix.Translation((0, 1.2, 0))); br_.location = (0, -1.6, Z + 1.0); br_.rotation_euler = (.75 * bremse, 0, 0); e['teile'] = len(P); return e

# ---------- Zusammenfassen: viele Teile → ein Netz (für Kopien) ----------
def netz(objs, name='netz'):
    """wertet Modifikatoren und Eltern aus und legt alles in ein Netz (Weltkoordinaten); die Vorlagen verschwinden"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []; alle = []
    def sammeln(o):
        alle.append(o); [sammeln(c) for c in o.children]
    [sammeln(o) for o in objs]
    for o in alle:
        if o.type not in ('MESH', 'CURVE', 'FONT'): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); ix = []
        for m in (me.materials or [None]):
            if m not in mats: mats.append(m)
            ix.append(mats.index(m))
        a = np.zeros(len(me.polygons), int); me.polygons.foreach_get('material_index', a); me.polygons.foreach_set('material_index', np.array(ix)[np.clip(a, 0, len(ix) - 1)]); bm.from_mesh(me); bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free(); [out.materials.append(m) for m in mats]
    for o in alle: bpy.data.objects.remove(o)
    return out
def kopie(me, loc=(0, 0, 0), rz=0., s=1., name='k'): o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (s,) * 3; return o
_M = {}
def M(name, *a, **k):
    """Material nur einmal anlegen"""
    if name not in _M or name not in bpy.data.materials: _M[name] = mat(name, *a, **k)
    return _M[name]
def leucht(name, col, st):
    if name not in _M or name not in bpy.data.materials: _M[name] = emis(name, col, st)[0]
    return _M[name]

# ---------- Autos: Nase nach −Y, Räder auf z = 0 ----------
AUTO = {   # Länge, Breite, Höhe, Haube vorn, Haube hinten, Gürtellinie, Dach (y vorn unten, vorn oben, hinten oben, hinten unten), Heckhöhe
 'limo': (4.75, 1.84, 1.45, .70, .90, .96, (-.62, .10, 1.10, 1.78), .98), 'kombi': (4.70, 1.82, 1.48, .70, .90, .96, (-.66, .06, 1.92, 2.22), .98),
 'suv': (4.55, 1.88, 1.70, .88, 1.05, 1.12, (-.72, -.12, 1.78, 2.14), 1.12), 'klein': (3.95, 1.74, 1.50, .72, .90, .96, (-.72, -.10, 1.40, 1.86), .98), 'bus': (5.10, 1.94, 1.98, .92, 1.10, 1.16, (-1.62, -1.0, 2.34, 2.46), 1.16)}
def auto(farbe, typ='limo', licht=True):
    L_, B, H, hv, hh, gu, (g0, g1, g2, g3), he = AUTO[typ]; e = empty('auto'); y0, y1 = -L_ / 2, L_ / 2
    la = M('lack' + farbe, farbe, .30, coat=1., coat_rough=.03); gl = M('scheibe', '#0d1216', .05, coat=1.); sw = M('schwarz_auto', '#0c0d0f', .55); gum = M('reifen', '#131416', .85); fel = M('felge', '#aeb4ba', .28, metal=1.); chrom = M('chrom', '#d5d9dd', .15, metal=1.)
    # Karosserie bis zur Gürtellinie
    S = [(y0, .72, .34, .52), (y0 + .06, .90, .27, .60), (y0 + .22, .97, .22, hv), (y0 + .6, 1., .20, hv + (hh - hv) * .45), (g0 - .06, 1., .19, hh), (g0 + .25, 1., .19, gu - .02), (0, 1., .19, gu), (g2, 1., .19, gu + .02), (y1 - .55, .99, .20, he), (y1 - .16, .96, .24, he - .02), (y1 - .03, .90, .32, he - .10), (y1, .78, .42, he - .22)]
    R_ = []
    for y, b, z0, z1 in S:
        w = B * b / 2; m_ = z0 + (z1 - z0) * .55; P = [(-w * .90, z0), (-w * .985, z0 + .10), (-w, m_), (-w * .985, z1 - .10), (-w * .90, z1 - .015), (-w * .55, z1 + .012), (0, z1 + .02), (w * .55, z1 + .012), (w * .90, z1 - .015), (w * .985, z1 - .10), (w, m_), (w * .985, z0 + .10), (w * .90, z0), (0, z0 - .01)]
        R_.append([(x, y, z) for x, z in P])
    k = parent(loft('karosse', R_, la, sub=2), e); rr = .335 if typ != 'suv' else .37; ax = (y0 + .92, y1 - .95)
    for y in ax:
        c = cyl('aus', rr + .055, B + .4, (0, y, rr), sw, (0, math.pi / 2, 0), 48); c.hide_render = True; c.hide_viewport = False; b = k.modifiers.new('b', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.material_mode = 'TRANSFER'; c['weg'] = 1; parent(c, e)
    # Fahrgastzelle: dunkles Glas, darauf Dach und Säulen in Wagenfarbe
    def zelle(f, d, zt): return [[(-B * .455 * f, y, z), (-B * .455 * f, y, z + .02)] for y, z in ()]
    G = []
    for u in np.linspace(0, 1, 9):
        z = gu - .04 + (H - gu + .02) * u; q = 1 - .20 * u ** 1.3; yv = lerp(g0, g1, u ** .92); yh = lerp(g3, g2, u ** .92); w = B * .462 * q; r_ = .22; P = []
        for cx, cy, a0 in ((w - r_, yh - r_, 0), (-w + r_, yh - r_, 90), (-w + r_, yv + r_, 180), (w - r_, yv + r_, 270)): P += [(cx + r_ * math.cos(math.radians(a0 + 90 * i / 6)), cy + r_ * math.sin(math.radians(a0 + 90 * i / 6)), z - (.03 * abs(cx) if u > .9 else 0)) for i in range(7)]
        G.append(P)
    parent(loft('zelle', G, gl), e); w = B * .462 * .80; da = parent(box('dach', (w * 2 + .02, g2 - g1 + .10, .07), (0, (g1 + g2) / 2, H - .015), la, .034, 4), e)
    for q in (-1, 1):
        def saeule(ya, yb, d=.075): a, b = Vector((q * B * .462, ya, gu - .03)), Vector((q * w, yb, H - .02)); o = parent(box('s', (.05, d, (b - a).length), (a + b) / 2, la, .012, 2), e); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); return o
        saeule(g0 + .16, g1 + .13); saeule((g0 + g3) / 2 - .02, (g1 + g2) / 2 - .05, .07); saeule(g3 - .20, g2 - .12, .13 if typ != 'bus' else .2)
        parent(box('spiegel', (.20, .10, .13), (q * (B / 2 + .10), g0 + .22, gu + .06), la, .04), e); parent(box('griff', (.02, .16, .022), (q * (B / 2 + .002), .55, gu - .17), chrom, .008, 2), e)
        for y in ax: parent(cyl('rad', rr, .225, (q * (B / 2 - .125), y, rr), gum, (0, math.pi / 2, 0), 40, .03), e); parent(cyl('felge', rr * .66, .235, (q * (B / 2 - .125), y, rr), fel, (0, math.pi / 2, 0), 28, .02), e); [parent(box('sp', (.24, .06, rr * 1.1), (q * (B / 2 - .124), y, rr), sw, .01, 2, rot=(math.pi * i / 5 + .2, 0, 0)), e) for i in range(5)]
        parent(box('licht', (.40, .16, .13), (q * (B / 2 - .30), y0 + .16, hv - .075), leucht('scheinwerfer', '#fff3dc', 9 if licht else .6), .045, 3, rot=(.0, 0, -q * .30)), e)
        parent(box('rueck', (.40, .12, .15), (q * (B / 2 - .27), y1 - .075, he - .16), leucht('ruecklicht', '#ff1a12', 3.2 if licht else .3), .04, 3, rot=(0, 0, q * .22)), e)
    parent(box('grill', (B * .44, .06, .15), (0, y0 + .055, hv - .13), sw, .03), e); parent(box('luft', (B * .62, .06, .10), (0, y0 + .03, .36), sw, .02), e); ke = M('kennz', '#eef0f2', .4); parent(box('kz', (.50, .02, .11), (0, y0 - .012, .47), ke, .008, 2), e); parent(box('kz', (.50, .02, .11), (0, y1 + .012, he - .30), ke, .008, 2), e); parent(box('stoss', (B * .70, .05, .16), (0, y1 - .01, .36), sw, .02), e)
    return e
def auto_netz(farbe, typ='limo', licht=True):
    e = auto(farbe, typ, licht); bpy.context.view_layer.update(); [bpy.data.objects.remove(o) for o in []]
    cut_ = [o for o in e.children if o.get('weg')]; k = next(o for o in e.children if o.name.startswith('karosse')); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(k.evaluated_get(dg)); k.modifiers.clear(); k.data = me; [bpy.data.objects.remove(o) for o in cut_]
    return netz([e], f'auto_{typ}')
def lkw_netz(plane='#e9ecef', kabine='#2d6fb0'):
    e = empty('lkw'); la = M('lkw' + kabine, kabine, .3, coat=1.); pl = M('plane' + plane, plane, .55, bump=.15, bscale=3); sw = M('schwarz_auto', '#0c0d0f', .55); gl = M('scheibe', '#0d1216', .05, coat=1.); gum = M('reifen', '#131416', .85); fel = M('felge', '#aeb4ba', .28, metal=1.)
    P = lambda o: parent(o, e); P(box('kab', (2.48, 2.1, 2.75), (0, -7.0, 2.05), la, .22, 5)); P(box('spoiler', (2.3, 1.5, .8), (0, -6.7, 3.55), la, .30, 5, rot=(.12, 0, 0))); P(box('front', (2.20, .08, .95), (0, -8.04, 2.55), gl, .06, 4)); P(box('grill', (1.9, .08, .75), (0, -8.05, 1.35), sw, .05)); P(box('stoss', (2.46, .35, .45), (0, -7.95, .62), sw, .1))
    [P(box('seit', (.05, 1.0, .8), (q * 1.235, -7.35, 2.55), gl, .03)) for q in (-1, 1)]; [P(box('licht', (.42, .1, .2), (q * .92, -8.13, .72), leucht('scheinwerfer', '#fff3dc', 9), .04)) for q in (-1, 1)]
    P(box('koffer', (2.55, 13.2, 2.75), (0, 1.35, 2.62), pl, .05)); P(box('rahmen', (1.0, 13.8, .3), (0, .8, 1.02), sw, .04)); P(box('unter', (2.45, 5.6, .5), (0, -.8, .78), M('blech', '#9aa1a8', .5), .06)); [P(box('rl', (.45, .06, .16), (q * .95, 7.98, 1.05), leucht('ruecklicht', '#ff1a12', 3.2), .03)) for q in (-1, 1)]
    for y in (-7.1, -4.4, 3.6, 4.95, 6.3):
        for q in (-1, 1): P(cyl('rad', .50, .32, (q * 1.06, y, .50), gum, (0, math.pi / 2, 0), 40, .05)); P(cyl('felge', .29, .335, (q * 1.06, y, .50), fel, (0, math.pi / 2, 0), 24, .03))
    return netz([e], 'lkw')

# ---------- Himmel, Dunst, Pflanzen ----------
def himmel(el=9., rot=-28., staerke=.32, wolken=.55, aerosol=2.2, warm=None, luft=1., sonne=1.):
    """physikalischer Himmel mit tiefer Sonne (rot = Grad gegen die +Y-Achse, positiv nach rechts) und weichen Schleierwolken"""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); k = N.new('ShaderNodeTexSky'); k.sky_type = 'MULTIPLE_SCATTERING'
    k.sun_elevation = math.radians(el); k.sun_rotation = math.radians(rot); k.sun_disc = False; k.air_density = luft
    for a, v in (('aerosol_density', aerosol), ('dust_density', aerosol)):
        if hasattr(k, a): setattr(k, a, v)
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); mz = N.new('ShaderNodeMath'); mz.operation = 'MAXIMUM'; mz.inputs[1].default_value = .06; L.new(sp.outputs[2], mz.inputs[0]); q = []
    for i in (0, 1): d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; L.new(sp.outputs[i], d.inputs[0]); L.new(mz.outputs[0], d.inputs[1]); q.append(d)
    c = N.new('ShaderNodeCombineXYZ'); L.new(q[0].outputs[0], c.inputs[0]); L.new(q[1].outputs[0], c.inputs[1]); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, .5); mp.inputs['Scale'].default_value = (.55, .20, 1); L.new(c.outputs[0], mp.inputs[0])
    no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 9; no.inputs['Roughness'].default_value = .58; no.inputs['Distortion'].default_value = .7; L.new(mp.outputs[0], no.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .48; r.color_ramp.elements[1].position = .78; r.color_ramp.elements[0].color = (0, 0, 0, 1); r.color_ramp.elements[1].color = (wolken,) * 3 + (1,); L.new(no.outputs[0], r.inputs[0])
    su = Vector((math.sin(math.radians(rot)) * math.cos(math.radians(el)), math.cos(math.radians(rot)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(tc.outputs['Generated'], dt.inputs[0]); dt.inputs[1].default_value = su; cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .55; cr.color_ramp.elements[1].position = 1.; cr.color_ramp.elements[0].color = (1.9, 1.35, 1.25, 1); cr.color_ramp.elements[1].color = (9.5, 6.2, 3.4, 1); L.new(dt.outputs['Value'], cr.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(r.outputs[0], mx.inputs[0]); L.new(k.outputs[0], mx.inputs[6]); L.new(cr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = staerke
    l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 5.2 * sonne; l.angle = math.radians(.9); l.color = warm or (1., .70, .42); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = su.to_track_quat('Z', 'Y').to_euler(); return su
def dunst(su, D0=420., c1=(.52, .60, .74), c2=(1.9, 1.15, .62), aus=()):
    """entfernungsabhängiger Dunst direkt in allen Materialien (rauscht nicht); c1 = Farbe gegen, c2 = Farbe zur Sonne"""
    g = bpy.data.node_groups.new('dunst', 'ShaderNodeTree'); g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); N, L = g.nodes, g.links; gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    cd = N.new('ShaderNodeCameraData'); a = N.new('ShaderNodeMath'); a.operation = 'DIVIDE'; a.inputs[1].default_value = -D0; L.new(cd.outputs['View Distance'], a.inputs[0]); e = N.new('ShaderNodeMath'); e.operation = 'EXPONENT'; L.new(a.outputs[0], e.inputs[0]); f = N.new('ShaderNodeMath'); f.operation = 'SUBTRACT'; f.inputs[0].default_value = 1.; L.new(e.outputs[0], f.inputs[1])
    lp = N.new('ShaderNodeLightPath'); m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L.new(f.outputs[0], m.inputs[0]); L.new(lp.outputs['Is Camera Ray'], m.inputs[1]); ge = N.new('ShaderNodeNewGeometry'); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(ge.outputs['Incoming'], d.inputs[0]); d.inputs[1].default_value = -su
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = 1.; r.color_ramp.elements[0].color = c1 + (1,); r.color_ramp.elements[1].color = c2 + (1,); L.new(d.outputs['Value'], r.inputs[0]); em = N.new('ShaderNodeEmission'); L.new(r.outputs[0], em.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(m.outputs[0], mx.inputs[0]); L.new(gi.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], go.inputs[0])
    for mt in bpy.data.materials:
        if mt.name in aus or not mt.use_nodes: continue
        nt = mt.node_tree; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if o is None or not o.inputs[0].links: continue
        q = o.inputs[0].links[0].from_socket; k = nt.nodes.new('ShaderNodeGroup'); k.node_tree = g; nt.links.new(q, k.inputs[0]); nt.links.new(k.outputs[0], o.inputs[0])
def laubmat(name, c1, c2, durch=.45):
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; oi = N.new('ShaderNodeObjectInfo'); ge = N.new('ShaderNodeNewGeometry'); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .55; L.new(ge.outputs['Random Per Island'], a.inputs[0]); h = N.new('ShaderNodeMath'); h.operation = 'MULTIPLY'; h.inputs[1].default_value = .45; L.new(oi.outputs['Random'], h.inputs[0]); L.new(h.outputs[0], a.inputs[2])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = srgb(c1); r.color_ramp.elements[1].color = srgb(c2); L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; t = N.new('ShaderNodeBsdfTranslucent'); L.new(r.outputs[0], t.inputs[0]); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = durch; o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def baum_netz(seed=1, H=11., B=7.5, blaetter=5200, bl=.34, laub=None, rinde=None, form='rund'):
    """Laubbaum (rund, schlank) oder Nadelbaum als ein Netz: Stamm, Äste und viele kleine Blattflächen"""
    R_ = np.random.default_rng(seed); laub = laub or M('laub', '#5d7f2c', .6); rinde = rinde or M('rinde', '#4a3a2c', .9, bump=.6, bscale=6); V, F, I = [], [], []
    def ast(p, q, r0, r1, k=6):
        p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); b = len(V)
        for c, r in ((p, r0), (q, r1)): V.extend([tuple(c + r * (math.cos(TAU * i / k) * u + math.sin(TAU * i / k) * v)) for i in range(k)])
        F.extend([(b + i, b + (i + 1) % k, b + k + (i + 1) % k, b + k + i) for i in range(k)]); I.extend([1] * k)
    nadel = form == 'nadel'; st = .10 if nadel else .28; ast((0, 0, -.3), (0, 0, H * (.96 if nadel else .55)), H * .022, H * (.004 if nadel else .013), 8); K = []
    if nadel:
        for i in range(blaetter):
            u = R_.random() ** .75; z = H * (st + (1 - st) * u); r = B / 2 * (1 - u) ** .85 * (.35 + .65 * R_.random() ** .4) * (1 - .28 * (math.sin(u * 46) * .5 + .5)); a = R_.random() * TAU; K.append((r * math.cos(a), r * math.sin(a), z - r * .28))
    else:
        C = []
        for i in range(15): a = TAU * i / 15 * 2.4 + R_.random(); u = i / 14; z = H * (st + .10 + (.86 - st) * u); r = B / 2 * math.sin(math.pi * (.16 + .74 * u)) * (.45 + .30 * R_.random()); c = (r * math.cos(a), r * math.sin(a), z); C.append((c, B * (.17 + .09 * R_.random()) * (1.15 - .4 * u))); ast((0, 0, H * (.22 + .30 * u)), c, H * .008, H * .003, 5)
        for i in range(blaetter): c, r = C[int(R_.random() * len(C))]; d = R_.normal(size=3); d /= np.linalg.norm(d); q = r * (.55 + .5 * R_.random() ** .5); K.append((c[0] + d[0] * q, c[1] + d[1] * q, c[2] + d[2] * q * .82))
    for p in K:
        n = R_.normal(size=3) + np.array([p[0], p[1], (p[2] - H * .6)]) * .12; n /= np.linalg.norm(n); u = np.cross(n, R_.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(n, u); s_ = bl * (.6 + .7 * R_.random()); b = len(V); p = np.array(p)
        V.extend([tuple(p + s_ * u), tuple(p + s_ * .55 * v), tuple(p - s_ * u), tuple(p - s_ * .55 * v)]); F.append((b, b + 1, b + 2, b + 3)); I.append(0)
    me = bpy.data.meshes.new(f'baum{seed}'); me.from_pydata(V, [], F); me.materials.append(laub); me.materials.append(rinde); me.polygons.foreach_set('material_index', I); me.update(); return me
def buschel_netz(seed=1, n=16, h=.30, m=None):
    """Grasbüschel aus gebogenen Halmen"""
    R_ = np.random.default_rng(seed); V, F = [], []
    for i in range(n):
        a = R_.random() * TAU; r = .10 * R_.random() ** .5; x, y = r * math.cos(a), r * math.sin(a); H = h * (.55 + .6 * R_.random()); w = .008 + .006 * R_.random(); d = R_.random() * TAU; k = .16 * R_.random() + .04; dx, dy = math.cos(d) * k, math.sin(d) * k; px, py = -math.sin(d) * w, math.cos(d) * w; b = len(V)
        V += [(x - px, y - py, 0), (x + px, y + py, 0), (x + dx * .35 - px * .8, y + dy * .35 - py * .8, H * .55), (x + dx * .35 + px * .8, y + dy * .35 + py * .8, H * .55), (x + dx, y + dy, H)]; F += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 4)]
    me = bpy.data.meshes.new(f'gras{seed}'); me.from_pydata(V, [], F); me.materials.append(m); me.update(); return me
def streuen(name, me, P):
    """viele Kopien eines Netzes auf Dreiecksflächen (Instanzen): P = Liste (x, y, z, Drehung, Größe)"""
    V, F = [], []
    for x, y, z, a, s_ in P:
        b = len(V); r = s_ * .8774; V += [(x + r * math.cos(a + TAU * i / 3), y + r * math.sin(a + TAU * i / 3), z) for i in range(3)]; F.append((b, b + 1, b + 2))
    pm = bpy.data.meshes.new(name); pm.from_pydata(V, [], F); pm.update(); o = link(bpy.data.objects.new(name, pm)); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.show_instancer_for_render = False; k = link(bpy.data.objects.new(name + '_k', me)); k.parent = o; return o
