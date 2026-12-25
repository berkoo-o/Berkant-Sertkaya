# Bausteine für den Erdschnitt: Bodenschichten mit Relief, Räume mit Betonrahmen, U-Bahn, Betten, Figuren, Bäume und Häuser im klaren Modell-Look
from bahn_teile import *
def verlauf_welt(oben, mitte, unten, st=1.):
    """Hintergrund als senkrechter Verlauf (Blickrichtung), Licht gleichmäßig weich"""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .24; L.new(sp.outputs[2], mr.inputs[0]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = srgb(unten); e[1].color = srgb(oben); k = e.new(.45); k.color = srgb(mitte); L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = st; return bg
SCHICHT = [(0, '#5a3a22'), (-.9, '#7a4a28'), (-2.6, '#b06a35'), (-5.2, '#c9863f'), (-8.5, '#b5562f'), (-13., '#9c4227'), (-18., '#7d3526'), (-24., '#6a3a3a'), (-31., '#4f3d4c'), (-40., '#3f4159'), (-55., '#33405c'), (-75., '#2a3a55')]
def boden(x0, x1, z1, loecher, res=.14, seed=5):
    """Schnittfläche bei y = 0 als Relief: Schichten springen unterschiedlich weit vor; loecher = [f(x, z) -> bool]"""
    R_ = np.random.default_rng(seed); nx, nz = round((x1 - x0) / res) + 1, round(-z1 / res) + 1; X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(0, z1, nz)); no = lambda s, a: a * (lambda n: (n - n.mean()) / n.std())(gaussian_filter(R_.normal(size=X.shape), s))
    W = no((9, 60), .34) + no((4, 22), .13); Zw = Z + W * np.clip(-Z / 1.5, 0, 1); tz = np.array([s[0] for s in SCHICHT]); idx = np.clip(np.searchsorted(-tz, -Zw, 'right') - 1, 0, len(tz) - 1); sub = np.floor(-Zw / .62).astype(int); vor = R_.uniform(0, .30, 400)[np.clip(sub, 0, 399)] + R_.uniform(0, .22, 40)[idx]; Y = -gaussian_filter(vor, (.9, .6)) - no(2.2, .045) - no(6, .05)
    C = np.array([[c ** 1 for c in srgb(s[1])[:3]] for s in SCHICHT])[idx]; hell = R_.uniform(.80, 1.20, 400)[np.clip(sub, 0, 399)][..., None]; C = gaussian_filter(C * hell, (.8, .8, 0)) * (1 + no(1.2, .06) + no(5, .05))[..., None]
    H = np.zeros_like(X, bool); [H.__ior__(f(X, Z)) for f in loecher]; ix = np.arange(nx * nz).reshape(nz, nx); ok = ~(H[:-1, :-1] & H[:-1, 1:] & H[1:, :-1] & H[1:, 1:]); F = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1)[ok]
    me = bpy.data.meshes.new('boden'); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], F.tolist()); at = me.color_attributes.new('farbe', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), np.ones_like(C[..., :1])], -1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(F)); m = mat('erdreich', '#ffffff', .92, bump=.35, bscale=9); nt, b = nodes(m); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'farbe'; nt.links.new(a.outputs[0], b.inputs['Base Color']); me.materials.append(m); me.update(); o = link(bpy.data.objects.new('boden', me))
    tief = lambda x, z: float(Y[min(nz - 1, max(0, round(-z / res))), min(nx - 1, max(0, round((x - x0) / res)))]); return o, tief
def steine(n, x0, x1, z0, z1, tief, frei, seed=2, cols=('#d9b48a', '#8d6a54', '#c7c0b4', '#6b5a57')):
    R_ = np.random.default_rng(seed); K = []
    for i, c in enumerate(cols):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; me = o.data; P = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); q = R_.normal(size=(5, 3)); P *= (1 + .10 * np.sin(P @ q.T * 1.6 + R_.random(5) * 6).sum(1) / 2)[:, None]; me.vertices.foreach_set('co', P.ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat(f'stein{i}', c, .7, bump=.2, bscale=5)); bpy.data.objects.remove(o); K.append(me)
    for i in range(n):
        x, z = R_.uniform(x0, x1), R_.uniform(z1, z0); s_ = R_.uniform(.10, .42) * (1 if R_.random() < .85 else 1.8)
        if not frei(x, z, s_ + .35): continue
        o = kopie(K[i % len(K)], (x, tief(x, z) + s_ * .15, z), 0, s_, 'stein'); o.rotation_euler = tuple(R_.uniform(0, 6, 3)); o.scale = (s_, s_ * .8, s_ * R_.uniform(.55, .9))
def raum(name, x0, x1, z0, z1, tiefe, wand, boden_m, decke, d=.55, m=None):
    """offener Raum hinter der Schnittfläche mit Betonrahmen, der vorn etwas übersteht"""
    m = m or M('rahmenbeton', '#d9d2c5', .75, bump=.15, bscale=6); b, h = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; v = -.62; T = tiefe - v; yc = (tiefe + v) / 2
    box(name + '_u', (b + 2 * d, T, d), (cx, yc, z0 - d / 2), m, .06); box(name + '_o', (b + 2 * d, T, d), (cx, yc, z1 + d / 2), m, .06); [box(name + '_s', (d, T, h), (x, yc, cz), m, .0) for x in (x0 - d / 2, x1 + d / 2)]
    flaeche(name + '_b', x0, x1, v + .1, tiefe, z0 + .012, boden_m); o = flaeche(name + '_d', x0, x1, v + .1, tiefe, z1 - .012, decke); W = lambda V: meshob(name + '_w', V, [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], [0], [wand])
    W([(x0, tiefe, z0), (x1, tiefe, z0), (x1, tiefe, z1), (x0, tiefe, z1)]); W([(x0 + .012, v + .1, z0), (x0 + .012, tiefe, z0), (x0 + .012, tiefe, z1), (x0 + .012, v + .1, z1)]); W([(x1 - .012, tiefe, z0), (x1 - .012, v + .1, z0), (x1 - .012, v + .1, z1), (x1 - .012, tiefe, z1)])
def ubahn(laenge=26.):
    """gelber Zug (Großprofil), Front bei y = 0 Richtung −Y, Schienenoberkante z = 0"""
    e = empty('ubahn'); g = M('bvg', '#f2b705', .32, coat=.8); d = M('ub_dunkel', '#1b1e22', .4); gl = M('ub_glas', '#0e1418', .06, coat=1.); w = M('ub_innen', '#f4efe2', .5); P = lambda o: parent(o, e); B, H = 2.65, 3.35
    q = [sring(y, B * f, H * f2, .42 + H / 2, 0, 7.5, 40) for y, f, f2 in ((0, .90, .93), (.10, .965, .975), (.35, 1, 1), (laenge, 1, 1))]; P(loft('kasten', q, g, sub=0))
    P(box('scheibe', (B * .80, .10, 1.12), (0, -.01, 2.42), gl, .10)); P(box('band', (B * .80, .08, .26), (0, .0, 3.24), d, .05)); P(box('ziel', (.95, .04, .17), (0, -.05, 3.24), leucht('ub_ziel', '#ffb52e', 4.), .02)); P(box('schuerze', (B * .92, .5, .42), (0, .35, .32), d, .06)); [P(box('licht', (.30, .08, .16), (s_ * .86, .0, 1.28), leucht('ub_licht', '#fff4de', 14.), .05)) for s_ in (-1, 1)]; [P(box('rot', (.13, .08, .16), (s_ * .60, .0, 1.28), leucht('ub_rot', '#ff2a1a', 1.2), .04)) for s_ in (-1, 1)]; P(box('kuppl', (.34, .4, .3), (0, -.12, .62), d, .06)); P(box('naht', (.03, .05, 1.5), (0, -.04, 1.05), d, .0))
    for s_ in (-1, 1):
        y = 1.3
        while y < laenge - 2: P(box('fenster', (.03, 1.55, .92), (s_ * (B / 2 + .003), y + .8, 2.36), leucht('ub_fenster', '#ffe7b8', 1.6), .02)); P(box('tuer', (.035, 1.25, 1.95), (s_ * (B / 2 + .004), y + 2.45, 1.75), d, .02)); [P(box('tf', (.045, .48, .95), (s_ * (B / 2 + .004), y + 2.45 + k * .29, 2.18), leucht('ub_fenster', '#ffe7b8', 1.6), .02)) for k in (-1, 1)]; y += 3.55
    return e
def bett4(m_r=None, m_t=None):
    """Vierstockbett aus Alurohr, 1,95 m lang (y), 0,7 m breit"""
    r = m_r or M('alu_bett', '#c4cace', .32, metal=1.); t = m_t or M('stoff_bett', '#d9cfb4', .9, sheen=.4); e = empty('bett'); P = lambda o: parent(o, e); [P(cyl('p', .028, 2.55, (x, y, 1.275), r, verts=12)) for x in (-.35, .35) for y in (-.95, .95)]
    for i in range(4): z = .28 + .62 * i; P(box('liege', (.66, 1.86, .045), (0, 0, z), t, .018)); [P(cyl('h', .022, 1.9, (x, 0, z + .01), r, (math.pi / 2, 0, 0), 10)) for x in (-.35, .35)]; P(box('kissen', (.46, .30, .09), (0, .74, z + .06), M('kissen', '#f3efe6', .9, sheen=.4), .035))
    return netz([e], 'bett4')
def figur(c1, c2, haut='#d9a27c', haar='#3a2a20', sitzt=False, liegt=False):
    """schlichte gesichtslose Modellfigur, 1,72 m; Blick nach −Y"""
    e = empty('fig'); P = lambda o: parent(o, e); a, b, h_, k = M('kl' + c1, c1, .8, sheen=.3), M('kl' + c2, c2, .8, sheen=.3), M('haut' + haut, haut, .6), M('haar' + haar, haar, .8); sch = M('schuh', '#22242a', .6)
    def glied(p, q, r0, r1, m): v = Vector(q) - Vector(p); o = loft('g', [[(r * math.cos(TAU * i / 14), r * math.sin(TAU * i / 14), z) for i in range(14)] for r, z in ((r0 * .55, -r0 * .5), (r0 * .92, -r0 * .2), (r0, r0 * .3), (r1, v.length - r1 * .3), (r1 * .9, v.length + r1 * .25), (r1 * .5, v.length + r1 * .5))], m); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = v.to_track_quat('Z', 'Y'); return P(o)
    H = .50 if sitzt else .88; [glied((q * .09, 0, H), (q * .10, -.42 if sitzt else 0, .50 if sitzt else .10), .085, .062, b) for q in (-1, 1)]
    if sitzt: [glied((q * .10, -.42, .50), (q * .10, -.40, .10), .064, .05, b) for q in (-1, 1)]
    [P(box('schuh', (.10, .26, .09), (q * .10, (-.44 if sitzt else -.04), .045), sch, .035)) for q in (-1, 1)]; P(loft('rumpf', [sring(0, w, t_, 0, 0, 2.6, 24) for w, t_ in ((1, 1),)] * 2, a)) if False else None
    ru = loft('rumpf', [[(w / 2 * math.copysign(abs(math.cos(TAU * i / 24)) ** .8, math.cos(TAU * i / 24)), t_ / 2 * math.copysign(abs(math.sin(TAU * i / 24)) ** .8, math.sin(TAU * i / 24)), H + z) for i in range(24)] for z, w, t_ in ((-.04, .26, .20), (.04, .33, .23), (.22, .33, .22), (.42, .40, .24), (.52, .37, .21), (.575, .20, .15), (.60, .11, .11))], a); P(ru); P(cyl('hals', .05, .10, (0, 0, H + .63), h_, verts=16)); bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=28, ring_count=18); o = bpy.context.object; o.data.materials.append(h_); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.scale = (.098, .112, .13); o.location = (0, -.005, H + .77); P(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=28, ring_count=18); o = bpy.context.object; o.data.materials.append(k); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.scale = (.106, .112, .118); o.location = (0, .022, H + .800); P(o)
    for q in (-1, 1): glied((q * .19, 0, H + .50), (q * .235, -.02, H + .24), .052, .043, a); glied((q * .235, -.02, H + .24), (q * .20, -.14 if not sitzt else -.26, H + .03), .043, .036, a); P(cyl('hand', .036, .08, (q * .20, -.16 if not sitzt else -.29, H + .0), h_, verts=14, bevel=.02))
    return netz([e], 'figur')
def kugelbaum(c, seed=1, H=6.2, kiefer=False):
    R_ = np.random.default_rng(seed); e = empty('kb'); m = M('laub' + c, c, .85, sheen=.5); st = M('stamm_m', '#7a5a42', .85); parent(cyl('st', H * .028, H * .5, (0, 0, H * .24), st, verts=16), e)
    if kiefer:
        for i in range(4): r = H * (.24 - .045 * i); parent(lathe('k', [(0, 0), (r, 0), (r * 1.02, .05), (r * .30, H * .30), (0, H * .33)], [m], 28), e).location = (0, 0, H * (.20 + .19 * i))
    else:
        for i in range(9):
            a = TAU * i / 8 + R_.random(); r = H * (.15 if i < 8 else 0); z = H * (.52 + .12 * (i % 3)) if i < 8 else H * .80; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=H * R_.uniform(.15, .20)); o = bpy.context.object; o.location = (r * math.cos(a), r * math.sin(a), z); o.data.materials.append(m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; parent(o, e)
    return netz([e], 'kbaum')
def haus(b=8., t=7., h=5.4, wand='#f3d9b0', dach='#b5482f', seed=1):
    e = empty('haus'); P = lambda o: parent(o, e); w = M('hw' + wand, wand, .8, bump=.08, bscale=20); da = M('hd' + dach, dach, .7); fr = M('rahmen_w', '#fbf8f0', .5); gl = leucht('hausfenster', '#ffdf9e', .9); P(box('korpus', (b, t, h), (0, 0, h / 2), w, .04)); hd = b * .36; V = [(-b / 2 - .35, -t / 2 - .4, h - .1), (b / 2 + .35, -t / 2 - .4, h - .1), (0, -t / 2 - .4, h + hd), (-b / 2 - .35, t / 2 + .4, h - .1), (b / 2 + .35, t / 2 + .4, h - .1), (0, t / 2 + .4, h + hd)]
    o = meshob('dach', V, [(0, 2, 5, 3), (1, 4, 5, 2)], [[(0, 0), (1, 0), (1, 1), (0, 1)]] * 2, [0, 0], [da]); o.modifiers.new('d', 'SOLIDIFY').thickness = .28; P(o); P(meshob('giebel', [(-b / 2, -t / 2, h - .05), (b / 2, -t / 2, h - .05), (0, -t / 2, h + hd - .35)], [(0, 1, 2)], [[(0, 0), (1, 0), (.5, 1)]], [0], [w]))
    for z in (1.6, 4.1):
        for x in (-b * .28, 0, b * .28):
            if z < 2 and x == 0: P(box('tuer', (1.1, .10, 2.2), (0, -t / 2 - .02, 1.1), M('tuer_m', '#2f6b5e', .5), .03)); continue
            P(box('fr', (1.35, .12, 1.45), (x, -t / 2 - .01, z + .15), fr, .03)); P(box('gl', (1.10, .14, 1.20), (x, -t / 2 - .02, z + .15), gl, .02)); P(box('sp', (.06, .17, 1.2), (x, -t / 2 - .02, z + .15), fr, .0)); P(box('sims', (1.55, .26, .10), (x, -t / 2 - .06, z - .62), fr, .03))
    P(box('kamin', (.7, .7, 1.7), (b * .24, .6, h + hd * .62), M('kamin', '#8d4a3a', .8), .03)); return netz([e], 'haus')
