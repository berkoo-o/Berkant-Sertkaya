"""Stil 3 „Aus dem All“: Nachtkarte mit echten Stadtlichtern, über Deutschland funkeln tausende Feuerwerke, links der Grenze bleibt es dunkel. 1 Einheit = 10 km."""
from sa_teile import *
from feuerwerk import *
from PIL import Image as PI
RE = 637.1; LON, LAT = 6.55, 51.55; LO0, LO1, LA0, LA1 = 0., 18., 46., 60.5
def ort(lon, lat, h=0.):
    """Länge/Breite in Grad, Höhe in 10 km → Lage im Raum (x = Ost, y = Nord, z = oben, Ursprung am Bezugspunkt)"""
    a, b = np.radians(np.asarray(lon, float) - LON), np.radians(np.asarray(lat, float)); b0 = math.radians(LAT); x = np.cos(b) * np.sin(a); y = np.sin(b) * math.cos(b0) - np.cos(b) * np.cos(a) * math.sin(b0); z = np.sin(b) * math.sin(b0) + np.cos(b) * np.cos(a) * math.cos(b0); r = RE + np.asarray(h, float); return np.stack([x * r, y * r, z * r - RE], -1)
def lade(name, farbe):
    im = bpy.data.images.load(f'{D}/{name}.png'); im.colorspace_settings.name = 'sRGB' if farbe else 'Non-Color'; return im
def erde_mat():
    m = bpy.data.materials.new('erde'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; T = []
    for n, f in (('nk_licht', True), ('nk_maske', False), ('nk_grenzen', False)): t = N.new('ShaderNodeTexImage'); t.image = lade(n, f); t.interpolation = 'Cubic'; t.extension = 'CLIP'; L.new(uv.outputs[0], t.inputs[0]); T.append(t)
    ms = N.new('ShaderNodeSeparateColor'); L.new(T[1].outputs[0], ms.inputs[0]); gs = N.new('ShaderNodeSeparateColor'); L.new(T[2].outputs[0], gs.inputs[0])
    def ma(op, a, b, name=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        if name: n.name = name
        return n.outputs[0]
    # Stadtlichter: innen fast weiß, außen Natriumgelb
    r = N.new('ShaderNodeValToRGB'); L.new(T[0].outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0., (0, 0, 0, 1); e[1].position, e[1].color = 1., (1., .80, .52, 1); q = e.new(.10); q.color = (.020, .007, .0018, 1); q = e.new(.42); q.color = (.30, .115, .026, 1); q = e.new(.75); q.color = (.80, .42, .14, 1)
    li = N.new('ShaderNodeEmission'); L.new(r.outputs[0], li.inputs[0]); li.inputs[1].default_value = .95; li.name = 'lichter'
    # Grenzen: NL–DE leuchtet, die übrigen sind zart
    g1 = N.new('ShaderNodeEmission'); g1.inputs[0].default_value = (.62, .80, 1., 1); L.new(ma('MULTIPLY', gs.outputs[0], 1.5, 'grenze'), g1.inputs[1]); g2 = N.new('ShaderNodeEmission'); g2.inputs[0].default_value = (.30, .45, .75, 1); L.new(ma('MULTIPLY', gs.outputs[1], .10, 'grenzen'), g2.inputs[1])
    # Land und Meer im Mondlicht
    d = N.new('ShaderNodeBsdfDiffuse'); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(ms.outputs[2], mx.inputs[0]); mx.inputs[6].default_value = (.010, .020, .045, 1); mx.inputs[7].default_value = (.050, .060, .070, 1); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 8; L.new(uv.outputs[0], nz.inputs['Vector']); mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .55; mr.inputs['To Max'].default_value = 1.4; mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; L.new(nz.outputs[0], mr.inputs[0]); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(mx.outputs[2], sc.inputs[0]); L.new(mr.outputs[0], sc.inputs['Scale']); L.new(sc.outputs[0], d.inputs[0])
    # Länder einfärben (Stärke animierbar)
    f1 = N.new('ShaderNodeEmission'); f1.inputs[0].default_value = srgb('#ff3b2f'); L.new(ma('MULTIPLY', ms.outputs[0], 0., 'nl'), f1.inputs[1]); f2 = N.new('ShaderNodeEmission'); f2.inputs[0].default_value = srgb('#ffb04a'); L.new(ma('MULTIPLY', ms.outputs[1], 0., 'de'), f2.inputs[1]); a = d.outputs[0]
    for x in (li, g1, g2, f1, f2): s_ = N.new('ShaderNodeAddShader'); L.new(a, s_.inputs[0]); L.new(x.outputs[0], s_.inputs[1]); a = s_.outputs[0]
    L.new(a, o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def kugelstueck(name, m, lo, la, h=0., n=(200, 220), uv=True):
    U, V = np.meshgrid(np.linspace(0, 1, n[0] + 1), np.linspace(0, 1, n[1] + 1)); P = ort(lo[0] + (lo[1] - lo[0]) * U, la[0] + (la[1] - la[0]) * V, h).reshape(-1, 3); w = n[0] + 1; F = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(n[1]) for i in range(n[0])]; u, v = U.ravel(), V.ravel()
    return meshob(name, P, F, [[(u[k], v[k]) for k in f] for f in F], [0] * len(F), [m], True)
def luft_mat():
    """Lufthülle: rein additiv, hell nur im streifenden Blick (Horizont)"""
    m = bpy.data.materials.new('luft'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; r = N.new('ShaderNodeValToRGB'); L.new(lw.outputs['Facing'], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = .40, (0, 0, 0, 1); e[1].position, e[1].color = 1., (0, 0, 0, 1)
    for p_, c_ in ((.72, (.002, .006, .019, 1)), (.850, (.009, .027, .080, 1)), (.884, (.050, .135, .36, 1)), (.8955, (.22, .47, .95, 1)), (.908, (.13, .32, .80, 1)), (.930, (.030, .090, .32, 1)), (.962, (.005, .015, .070, 1))): q = e.new(p_); q.color = c_
    em = N.new('ShaderNodeEmission'); L.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.15; t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def wolken_mat():
    m = bpy.data.materials.new('wolken'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 13, 1); mp.name = 'zug'; L.new(uv.outputs[0], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 11; n.inputs['Roughness'].default_value = .62; n.inputs['Distortion'].default_value = .5; L.new(mp.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .55; r.inputs['From Max'].default_value = .80; r.inputs['To Max'].default_value = .55; L.new(n.outputs[0], r.inputs[0]); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.62, .70, .85, 1); t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(d.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def feuerwerke(n=2600, T=(-1.2, 8.), seed=5, strahlen=22, gross=1., aus=None):
    """viele kleine Feuerwerke über deutschen Orten, häufiger bei großen Städten; alles in zwei Netzen"""
    import json; r = rng(seed); S = [s for s in json.load(open(f'{D}/staedte.json')) if s[1] == 'DE' and 5.8 < s[2] < 12.5 and 49.6 < s[3] < 55.2]; g = np.array([max(s[4], 400) for s in S], float) ** .62; i = r.choice(len(S), n, p=g / g.sum()); lo = np.array([S[k][2] for k in i]) + r.normal(0, .045, n); la = np.array([S[k][3] for k in i]) + r.normal(0, .030, n)
    # Abstand zur Grenze halten, damit kein Funke hinüberfliegt
    from geo import Karte; from scipy.spatial import cKDTree
    G_nl = np.concatenate(Karte().grenze('Netherlands', 'Germany')); m = math.cos(math.radians(51.6)); T_ = cKDTree(np.concatenate([np.stack([np.interp(np.linspace(0, len(G_nl) - 1, 4000), np.arange(len(G_nl)), G_nl[:, 0]) * m, np.interp(np.linspace(0, len(G_nl) - 1, 4000), np.arange(len(G_nl)), G_nl[:, 1])], 1)])); ab = T_.query(np.stack([lo * m, la], 1))[0] * 11.1; R_ = r.uniform(.55, 1.35, n) * gross; ok = ab > R_ * 1.25 + .35; ok &= ~aus(ort(lo, la, .6)) if aus is not None else True; lo, la, R_ = lo[ok], la[ok], R_[ok]; n = len(lo)
    C0 = ort(lo, la, r.uniform(.45, .85, n)); t0 = r.uniform(*T, n); FA = np.array([lin(c) for c in ('#ffb04a', '#ffd9a0', '#ff5a3c', '#ff2f5e', '#6fb6ff', '#fff2d8', '#ffc05c', '#b98cff')]); fa = FA[r.choice(8, n, p=[.24, .16, .13, .10, .11, .14, .08, .04])]; DI = np.stack([kugel(strahlen, 100 + k, .22) for k in range(24)])[r.integers(0, 24, n)]; K = 4.2; V = DI * (R_ * K * 1.05)[:, None, None]; P0 = np.repeat(C0[:, None], strahlen, 1).reshape(-1, 3)
    F = Funken('klein', P0, V.reshape(-1, 3), np.repeat(t0, strahlen), np.repeat(r.uniform(.8, 1.35, n), strahlen) * r.uniform(.85, 1.1, n * strahlen), K, np.repeat(fa, strahlen, 0) * 10., .017, .26, q=7, g=.35, funkeln=.6, schein=5., scheinst=.05, vor=1., seed=seed, weiss=.4)
    B = Funken('blitz', C0, np.zeros((n, 3)) + 1e-6, t0, .55, 3., fa * 3.2, .030, .01, q=2, g=0., schein=46., scheinst=.20, vor=1.1, seed=seed + 1, abkling=2.4); return F, B
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.transparent_max_bounces = 64; s.view_settings.exposure = .25; world(color='#010204', strength=1.); cam = camera(33); cam.data.clip_end = 2000; cam.data.clip_start = .1
    e = erde_mat(); kugelstueck('erde', e, (LO0, LO1), (LA0, LA1)); kugelstueck('rest', mat('rest', '#04070d', .9), (-60, 70), (20, 88), -.35, (130, 90)); kugelstueck('luft', luft_mat(), (-60, 70), (20, 88), 3.5, (260, 220)); wo = wolken_mat(); wk = kugelstueck('wolken', wo, (LO0, LO1), (LA0, LA1), .32, (120, 130)); wk.visible_shadow = False
    l = bpy.data.lights.new('mond', 'SUN'); l.energy = .55; l.color = (.62, .76, 1.); l.angle = .01; o = link(bpy.data.objects.new('mond', l)); o.rotation_euler = Vector((.75, .45, -.55)).to_track_quat('-Z', 'Y').to_euler(); st = sterne(900, 4, 1500., 3.4); st.location = (0, -20, 10); F, B = feuerwerke(); gi = math.radians(-13.5); fw = Vector((-math.sin(gi), math.cos(gi), 0)); lz = wo.node_tree.nodes['zug'].inputs['Location']
    def pose(t):
        k = t / 6.5; p = Vector((-2.6, 0, 0)) + fw * (-30.5 + 6.5 * k) + Vector((0, 0, 17.5 - 1.6 * k)); look(cam, p, Vector((-2.6, 0, 0)) + fw * (24. + 6.5 * k) + Vector((0, 0, 2.6))); lz.default_value = (.004 * t, .002 * t, .02 * t)
    def netz(t): F.setze(t, cam); B.setze(t, cam)
    pose.netz = netz; pose.mov = [cam]; pose.vals = [(lz, 'default_value')]; pose.cam = cam; return pose
