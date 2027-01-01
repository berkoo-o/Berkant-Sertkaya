"""Stil 2 „Schneekugel“: die Grenzstraße als Miniatur unter Glas; rechts der Grenze Feuerwerk, links fällt nur Schnee. 1 Einheit = 1 m im Modell."""
from sa_teile import *
from g_teile import _map, _rau, _bump, _mal, _misch, _z, _bereich, _tex
import os
from feuerwerk import *
from figuren import *
from PIL import Image as PI, ImageDraw as PD
RK, ZK = 19., 6.65; RB = math.sqrt(RK ** 2 - ZK ** 2); HG = 5.05; FB_ = 3.05; SK = .74; ZT = -12.6       # Kugel, Bodenkreis, Hausflucht, halbe Straße, Tischhöhe
def holz(name, hell='#e3bd86', dunkel='#c08d52', sc=(1.2, 14, 14), rough=.42, coat=.15, bd=.01):
    m = bpy.data.materials.new(name); nt, b = nodes(m); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; L.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 8; n.inputs['Distortion'].default_value = .7; L.new(mp.outputs[0], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .32; e[0].color = srgb(dunkel); e[1].position = .66; e[1].color = srgb(hell); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .15; bp.inputs['Distance'].default_value = bd; L.new(n.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
def glas_mat():
    """Kugelglas: bricht leicht (wie ein mit Wasser gefüllter Kolben), spiegelt am Rand; Schatten- und Streulicht gehen ungehindert durch"""
    m = bpy.data.materials.new('kugelglas'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); r = N.new('ShaderNodeBsdfRefraction'); r.inputs['IOR'].default_value = 1.10; r.inputs['Roughness'].default_value = 0.; g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .012; f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.42; mx = N.new('ShaderNodeMixShader'); L.new(f.outputs[0], mx.inputs[0]); L.new(r.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2])
    lp = N.new('ShaderNodeLightPath'); t = N.new('ShaderNodeBsdfTransparent'); m2 = N.new('ShaderNodeMixShader'); mxm = N.new('ShaderNodeMath'); mxm.operation = 'MAXIMUM'; L.new(lp.outputs['Is Shadow Ray'], mxm.inputs[0]); L.new(lp.outputs['Is Diffuse Ray'], mxm.inputs[1]); L.new(mxm.outputs[0], m2.inputs[0]); L.new(mx.outputs[0], m2.inputs[1]); L.new(t.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], o.inputs[0]); return m
def schnee_mat():
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _rau(nt, o, 9, 4, .3, .7); L.new(_misch(nt, k, '#c9d4e6', '#eef3fa'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Subsurface Weight'].default_value = 0.; b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Sheen Weight'].default_value = .25; L.new(_bump(nt, _rau(nt, o, 26, 3, .3, .7), .35, .03, _bump(nt, k, .5, .08)), b.inputs['Normal'])
    return G_('schnee', f)
def tanne_netz(seed=1, H=7.2, B=3.0):
    """Flaschenbürsten-Tanne wie im Modellbau: Büschel aus Nadeln, Spitzen beschneit"""
    r = rng(seed); n = 5200; u = r.random(n) ** .62; z = H * (.10 + .90 * (1 - u)); rad = B / 2 * u * (1 + .10 * np.sin(z * 9)); w = r.uniform(0, 2 * np.pi, n); l = (.30 + .34 * u) * r.uniform(.7, 1.2, n); D_ = np.stack([np.cos(w), np.sin(w), r.uniform(-.45, .10, n)], 1); D_ /= np.linalg.norm(D_, axis=1, keepdims=True); S = np.stack([np.cos(w) * (rad - l * .7), np.sin(w) * (rad - l * .7), z], 1); T = S + D_ * l[:, None]; q = np.cross(D_, r.normal(size=(n, 3))); q /= np.linalg.norm(q, axis=1, keepdims=True); br = .052
    V = np.stack([S - q * br, S + q * br, T + q * br * .35, T - q * br * .35], 1).reshape(-1, 3); F = [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]; me = bpy.data.meshes.new(f'tanne{seed}'); me.from_pydata([tuple(v) for v in V], [], F); a = me.attributes.new('weiss', 'FLOAT', 'POINT'); sn = (r.random(n) < .42) * r.uniform(.5, 1., n); a.data.foreach_set('value', np.repeat(np.stack([sn * .2, sn * .2, sn, sn], 1).ravel()[None], 1, 0).ravel().astype(np.float32))
    def f(nt, b): t = nt.nodes.new('ShaderNodeAttribute'); t.attribute_name = 'weiss'; nt.links.new(_misch(nt, t.outputs['Fac'], '#16331f', '#e9f0f8'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    me.materials.append(G_('nadeln', f)); me.update(); return me
class Flocken:
    """Schneeflocken: kreisen langsam mit dem Wasser und sinken; oben am Glas wachsen sie herein, am Boden schmelzen sie weg"""
    def __init__(s, n=1100, seed=3):
        r = rng(seed); s.n = n; s.rh = 17.6 * np.sqrt(r.random(n)); s.w0 = r.uniform(0, 2 * np.pi, n); s.om = r.uniform(.05, .16, n); s.v = r.uniform(.9, 1.9, n); s.p = r.random(n); s.g = r.uniform(.055, .115, n); s.ph = r.uniform(0, 6.3, (n, 2)); O = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); s.O = O; Fq = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); F = (Fq[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3); me = s.me = bpy.data.meshes.new('flocken'); me.from_pydata([(0, 0, 0)] * (6 * n), [], [tuple(x) for x in F]); m = mat('flocke', '#f4f8ff', .5); nt, b = nodes(m) if False else (m.node_tree, m.node_tree.nodes['Principled BSDF']); b.inputs['Emission Color'].default_value = (.62, .78, 1., 1); b.inputs['Emission Strength'].default_value = .16; me.materials.append(m); s.o = link(bpy.data.objects.new('flocken', me)); s.o.visible_shadow = False; s.setze(0)
    def setze(s, t, c=None):
        H = np.sqrt(np.maximum(18.5 ** 2 - s.rh ** 2, 1)) + ZK - .2; k = (s.p + s.v * t / H) % 1; z = H * (1 - k) + .1; w = s.w0 + s.om * t; x = s.rh * np.cos(w) + .22 * np.sin(1.1 * t + s.ph[:, 0]); y = s.rh * np.sin(w) + .22 * np.sin(.9 * t + s.ph[:, 1]); g = s.g * np.clip(k / .05, 0, 1) * np.clip((1 - k) / .03, 0, 1); Q3 = np.stack([x, y, z], 1); d = np.linalg.norm(Q3 - np.array(c), axis=1) if c is not None else None; g = g if c is None else np.minimum(g, .0048 * d) * np.clip((d - 1.6) / .8, 0, 1); P = Q3[:, None] + g[:, None, None] * s.O[None]; s.me.vertices.foreach_set('co', P.astype(np.float32).ravel()); s.me.update(); s.me.update_tag()
def schild(name, B, H, links, rechts):
    """Messingschild: graviert, dunkel ausgelegt"""
    W, Hh = 1600, round(1600 * H / B); im = PI.new('L', (W, Hh), 0); d = PD.Draw(im); f = font(SCHRIFT, round(Hh * .24)); m_ = 40; mx_ = 84; d.rounded_rectangle((mx_, m_, W - mx_, Hh - m_), 30, outline=255, width=6); d.line((W / 2, Hh * .24, W / 2, Hh * .76), fill=255, width=7); d.text((W * .279, Hh / 2), links, font=f, fill=255, anchor='mm'); d.text((W * .721, Hh / 2), rechts, font=f, fill=255, anchor='mm'); A = np.asarray(im, np.float32) / 255
    m = bpy.data.materials.new(name); nt, b = nodes(m); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img_to_blender(np.repeat(A[..., None], 3, 2), name, 'Non-Color'); L = nt.links; L.new(_misch(nt, t.outputs[0], '#c79a4e', '#1c140a'), b.inputs['Base Color']); L.new(_bereich(nt, t.outputs[0], 0, 1, 1., 0.), b.inputs['Metallic']); L.new(_bereich(nt, t.outputs[0], 0, 1, .27, .7), b.inputs['Roughness']); iv = nt.nodes.new('ShaderNodeInvert'); L.new(t.outputs[0], iv.inputs[1]); L.new(_bump(nt, iv.outputs[0], .8, .05), b.inputs['Normal']); L.new(_misch(nt, t.outputs[0], '#a87a36', '#0a0704'), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .16; m.cycles.emission_sampling = 'NONE'; return m
SCHRIFT = 'font_IT800.ttf'
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.transparent_max_bounces = 80; s.cycles.max_bounces = 10; s.cycles.transmission_bounces = 6; s.view_settings.exposure = .45; world(color='#070a14', strength=.55); cam = camera(500, .19, 360); cam.data.clip_end = 3000; cam.data.clip_start = 1.
    # ---- Miniatur: Straße, Grenzkreuze, Gehwege, verschneiter Boden
    flaeche('fahrbahn', -FB_, FB_, -17.55, 17.55, .02, nass_mat()); kr = []; y = -16.4
    while y < 16.8: kr += [(-.46, .46, y - .08, y + .08), (-.08, .08, y - .46, y - .08), (-.08, .08, y + .08, y + .46)]; y += 1.85
    viele('grenze', kr, mat('grenzfarbe', '#f2f1ea', .4, emit=.22), .035); b = Bau('bord'); gr = M('granit', '#7d7f84', .55, bump=.35, bscale=26)
    for q in (-1, 1):
        for y_ in np.arange(-17, 17.2, 1.): 
            if math.hypot(FB_ + .3, y_) < RB - .3: b.box((.22, .98, .26), (q * (FB_ + .11), y_, .05), gr, .03)
    b.fertig(); n = 120; V, F = [], []; R0 = rng(4); wx = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(wx, wx); k = np.sqrt(np.maximum(X ** 2 + Y ** 2, 1e-9)); mx = np.maximum(abs(X), abs(Y)); X, Y = X * mx / k * (RB - .05), Y * mx / k * (RB - .05); from scipy.ndimage import gaussian_filter as gf
    hu = gf(R0.normal(size=X.shape), 3.2); hu /= abs(hu).max(); az = np.clip((abs(X) - FB_ - .22) / .5, 0, 1); hoch = np.clip((abs(X) - HG + .5) / 2., 0, 1); Z = -.25 + az * (.42 + .10 * hu) + hoch * (.25 + .45 * np.maximum(hu, -.2)); me = bpy.data.meshes.new('schnee'); me.from_pydata([tuple(p) for p in np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)], [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(schnee_mat()); link(bpy.data.objects.new('schnee', me))
    # ---- Häuser mit Schneedächern
    sm = schnee_mat()
    def schneedach(B, HE, T_, W, seed):
        b = Bau(f'sd{seed}'); t = math.tan(math.radians(W)); c_ = math.cos(math.radians(W)); L_ = (T_ / 2 + .3) / c_
        for q, y0 in ((1, -.30), (-1, T_ + .30)): X0 = b.X; b.X = Matrix.Translation((0, y0, HE - .3 * t)) @ Matrix.Rotation(q * math.radians(W), 4, 'X'); b.box((B - .10, L_ * .93, .24), (0, q * L_ * .545, .21), sm, .10); b.X = X0
        b.box((B - .06, .75, .30), (0, T_ / 2, HE + T_ / 2 * t + .22), sm, .13); return b.netz()
    NL = [haus_nl(1, hell=(1, 0, 1)), haus_nl(2, ('#6d372c', '#83493a'), '#7a1f1c', (0, 1, 0)), haus_nl(3, ('#7a5a44', '#8d6a50'), '#16283f', (1, 1, 0)), haus_nl(4, ('#64352a', '#7c4a38'), '#224a2a', (0, 0, 1))]; DE = [haus_de(1), haus_de(2, ('#b9c0b6', '#a5ada2'), '#2d3a33', (1, 0, 0, 1)), haus_de(3, ('#cfae9a', '#bd9a86'), '#4a2a1c', (1, 1, 0, 0)), haus_de(4, ('#c8ccd2', '#b2b7bf'), '#30353d', (0, 1, 1, 1))]; sn, sd = schneedach(5.4, 5.7, 8.4, 44, 1), schneedach(6.2, 5.9, 8.8, 40, 2)
    for i in range(4): y = (i - 1.5) * 5.42 * SK; kopie(NL[i], (-HG, y, .12), math.pi / 2, SK, 'haus'); kopie(sn, (-HG, y, .12), math.pi / 2, SK, 'sd')
    for i in range(4): y = (i - 1.5) * 5.42 * SK; o = kopie(DE[i], (HG, y, .12), -math.pi / 2, SK, 'haus'); o.scale[0] = SK * 5.42 / 6.2; o = kopie(sd, (HG, y, .12), -math.pi / 2, SK, 'sd'); o.scale[0] = SK * 5.42 / 6.2
    # Fenster in den Giebeln, die zur Kamera zeigen
    yv = -2 * 5.42 * SK; fw_ = uvmat('fenster_warm', 'fenster_c', .10, .10, 1.25); fw_.cycles.emission_sampling = 'NONE'; dk = matt_glas(M('fensterdunkel', '#0b1019', .06, coat=.4)); b = Bau('giebelfenster'); w_ = M('nl_weiss', '#e4e2da', .35, coat=.3); sg = M('nl_stein', '#a7a49a', .75)
    for q, L_ in ((-1, ((2.0, 1.05, 1.0, 1.35, 1), (4.3, 1.05, 1.0, 1.35, 0), (2.0, 3.15, 1.0, 1.25, 0), (4.3, 3.15, 1.0, 1.25, 1), (3.15, 5.15, .85, 1.0, 1))), (1, ((2.1, 1.05, 1.0, 1.35, 0), (4.4, 1.05, 1.0, 1.35, 1), (2.1, 3.25, 1.0, 1.25, 1), (4.4, 3.25, 1.0, 1.25, 0), (3.25, 5.15, .85, 1.0, 1)))):
        for x_, z_, B_, H_, an in L_:
            xm = q * (HG + x_); b.box((B_ + .22, .10, .10), (xm, yv - .08, z_ - .03), sg, .02); b.box((B_ + .16, .22, .09), (xm, yv - .10, z_ + .06), sm, .04)
            for k_ in (-1, 0, 1): b.box((.075, .07, H_), (xm + k_ * (B_ / 2 - .03), yv - .05, z_ + H_ / 2), w_, .012)
            for k_ in (0, .62, 1): b.box((B_, .07, .075), (xm, yv - .05, z_ + k_ * H_), w_, .012)
            uvflaeche('gfenster', [(xm - B_ / 2, yv - .025, z_), (xm + B_ / 2, yv - .025, z_), (xm + B_ / 2, yv - .025, z_ + H_), (xm - B_ / 2, yv - .025, z_ + H_)], fw_ if an else dk, ((.1, .03), (.75, .03), (.75, .97), (.1, .97)))
    b.fertig()
    T1, T2, T3 = tanne_netz(1), tanne_netz(2, 5.4, 2.5), tanne_netz(3, 8.6, 3.5)
    for x, y, m_, g in ((-10.6, -11.2, T2, .62), (-12.6, -9.0, T1, .62), (-13.4, -5.6, T2, .7), (10.6, -11.2, T1, .55), (12.6, -9.0, T2, .72), (13.4, -5.6, T1, .6), (7.6, 11.6, T3, .85), (10.6, 9.8, T1, .9), (13.4, 6.2, T2, .9), (-7.6, 11.6, T1, .9), (-10.6, 9.8, T3, .8), (-13.4, 6.2, T2, .9), (4.8, 14.8, T2, .8), (-4.8, 14.8, T2, .8), (13.9, .4, T2, .8), (-13.9, .4, T1, .7)): kopie(m_, (x, y, .25), x, g, 'tanne')
    la = laterne_netz(); sl, _ = schein_mat('laternenschein', '#ffcf94', .22, 3.0); KA = []
    for q in (-1, 1):
        for y_ in (-9.4, -2.4, 4.6, 11.6):
            kopie(la, (q * 3.62, y_, .12), -q * math.pi / 2, .72, 'laterne'); p = Vector((q * (3.62 - .92), y_, 4.22)); KA.append((karte('schein', sl), p)); l = bpy.data.lights.new('laterne', 'SPOT'); l.energy = 520; l.color = (1., .76, .48); l.spot_size = 2.5; l.spot_blend = .8; l.shadow_soft_size = .14; o = link(bpy.data.objects.new('laterne', l)); o.location = p - Vector((0, 0, .1)); o.visible_glossy = False
    FL = [Flagge('fahne_nl', ('#ae1c28', '#f4f4f2', '#21468b'), (-6.6, -12.6, .2), 6.2, 2.4, 1.6), Flagge('fahne_de', ('#101012', '#d00d12', '#ffce00'), (4.9, -12.6, .2), 6.2, 2.4, 1.6)]
    for wer, x, y_, rz, lg in (('p6', -4.0, -7.0, 140, 'schaut'), ('k1', -3.75, -6.4, 150, 'schaut'), ('p1', -4.2, -3.6, 150, 'schaut'), ('p4', -3.9, 1.4, 160, 'schaut'), ('p3', -4.1, 6.6, 160, 'schaut'), ('p7', 4.0, -7.2, 200, 'arme'), ('k0', 3.75, -6.6, 200, 'schaut'), ('p5', 4.25, -6.2, 215, 'schaut'), ('p2', 3.9, -3.2, 200, 'schaut'), ('p9', 4.2, 1.2, 205, 'arme'), ('p8', 3.9, 6.4, 200, 'schaut')): mensch(wer, lg, (x, y_, .2), math.radians(rz), .86)
    # ---- Kugel, Sockel, Schild, Tisch
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=RK, location=(0, 0, ZK)); ku = bpy.context.object; ku.name = 'kugel'; bpy.ops.object.shade_smooth(); ku.data.materials.append(glas_mat()); ku.visible_shadow = False
    b = Bau('sockel'); nuss = holz('nuss', '#5e3620', '#2e180d', (.10, .10, 1.6), .30, .8, .06); me_ = M('messing2', '#c79a4e', .22, metal=1.); b.dreh([(0, -1.2), (RB + .1, -1.2), (RB + .25, -.55), (RB + .9, -.35), (RB + 1.45, -.75), (RB + 1.55, -1.5)], (0, 0, 0), me_, 200); b.dreh([(RB + 1.5, -1.45), (RB + 2.0, -1.7), (RB + 2.25, -2.6), (RB + 1.75, -3.6), (RB + 1.9, -4.2), (RB + 3.3, -8.6), (RB + 4.1, -9.4), (RB + 4.35, -10.4), (RB + 4.15, -11.6), (RB + 3.9, ZT), (0, ZT)], (0, 0, 0), nuss, 200); b.fertig()
    PB, PH = 17.0, 3.55; nx = math.atan2(4.4, 1.4); r_ = RB + 2.62; yk = -math.sqrt(r_ ** 2) - .55; uvflaeche('schild', [(-PB / 2, yk - .05, -6.55 - PH / 2), (PB / 2, yk - .05, -6.55 - PH / 2), (PB / 2, yk + .85, -6.55 + PH / 2), (-PB / 2, yk + .85, -6.55 + PH / 2)], schild('schild', PB, PH, 'NIEUWSTRAAT', 'NEUSTRASSE')); b = Bau('schildkante'); X0 = b.X; nq = math.atan2(.9, PH); b.X = Matrix.Translation((0, yk + .40, -6.55)) @ Matrix.Rotation(-nq, 4, 'X'); b.box((PB + .36, .30, PH + .36), (0, .17, 0), M('messing2', '#c79a4e', .22, metal=1.), .10); [b.dreh([(0, .10), (.16, .08), (.24, 0)], (x_, .0, 0), M('messing2', '#c79a4e', .22, metal=1.), 20, (0, -1, 0)) for x_ in (-PB / 2 + .42, PB / 2 - .42)]; b.X = X0; b.fertig()
    tisch = holz('tisch', '#4a2c1b', '#23130a', (.012, .16, .16), .26, .9, .05); flaeche('tisch', -400, 400, -160, 260, ZT, tisch)
    # ---- Hintergrund: Lichterkette als unscharfe Lichtpunkte
    r = rng(11); V, F, UV, C = [], [], [], []
    for i in range(46): x_, z_ = r.uniform(-95, 95), r.uniform(-4, 118); y_ = r.uniform(230, 420); q = r.uniform(.8, 1.5); n0 = len(V); c = np.array(lin(r.choice(['#ffb454', '#ffb454', '#ffd9a0', '#ff8a4a', '#7fb0ff']))) * r.uniform(5, 13) * (.35 if x_ < 25 and z_ > 48 else 1.); V += [(x_ + q * a, y_, z_ + q * b_) for a, b_ in Q_]; F.append((n0, n0 + 1, n0 + 2, n0 + 3)); UV.append(Q_); C += [tuple(c) + (1,)] * 4
    o = meshob('lichterkette', V, F, UV, [0] * len(F), [punkt_mat('bokeh', .6)]); a = o.data.attributes.new('glut', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(C, np.float32).ravel()); o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
    # ---- Licht: kühles Fenster links (spiegelt sich im Glas), warmes Zimmerlicht rechts
    for nme, en, col, ri, wi in (('fensterlicht', .85, (.60, .76, 1.), (.62, .50, -.62), .22), ('zimmer', .30, (1., .78, .54), (-.72, .35, -.55), .25)): l = bpy.data.lights.new(nme, 'SUN'); l.energy = en; l.color = col; l.angle = wi; o = link(bpy.data.objects.new(nme, l)); o.rotation_euler = Vector(ri).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = False
    em = bpy.data.materials.new('fensterbild'); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value = (.55, .74, 1., 1); e_.inputs[1].default_value = 5.; nt.links.new(e_.outputs[0], o_.inputs[0]); em.cycles.emission_sampling = 'NONE'
    for i in range(2):
        for j in range(3): o = uvflaeche('fenster', [(-92 + i * 15, -62, 34 + j * 15), (-78.5 + i * 15, -72, 34 + j * 15), (-78.5 + i * 15, -72, 47.5 + j * 15), (-92 + i * 15, -62, 47.5 + j * 15)], em); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    # sanftes Licht von vorn oben: Schild, Messingring und Sockel bekommen einen Glanzstreifen
    l = bpy.data.lights.new('glanz', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = 70, 16; l.energy = 26000; l.color = (1., .84, .62); o = link(bpy.data.objects.new('glanz', l)); o.location = (0, -96, 16); o.rotation_euler = (Vector((0, -20, -8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    # ---- Feuerwerk, an der Grenze gespiegelt und vom Glas gehalten
    WA, GL = (0., 1), ((0, 0, ZK), RK - .35); G = dict(wand=WA, glas=GL)
    S = [Schuss('a', (1.4, 3, .2), (4.6, 2.0, 17.6), -.34, 7.4, 220, '#ff8a2a', '#ffe7b0', steig=0, licht=9000, st=6., r=.026, **G), Schuss('b', (1.2, 4, .2), (8.8, 4., 15.6), .62, 5.0, 130, '#2f8bff', '#cfeaff', seed=4, licht=6500, st=6., r=.024, **G), Schuss('c', (1.5, 2, .2), (4.2, 1., 13.2), 1.35, 4.6, 130, '#ff1f4b', '#ffb03a', seed=9, licht=6000, st=6., r=.022, **G), Schuss('d', (1.0, 3, .2), (3.6, 2.5, 18.2), 2.25, 8.2, 210, '#ffb04a', art='weide', seed=12, licht=10000, st=6., r=.026, **G), Schuss('e', (1.6, 5, .2), (9.2, 3., 14.6), 3.3, 5.2, 140, '#ff3b2f', '#fff1d0', seed=21, licht=6500, st=6., r=.024, **G), Schuss('f', (1.3, 2, .2), (4.8, 1.5, 16.8), 4.1, 7.0, 200, '#ffd27a', '#7fd0ff', seed=31, licht=9000, st=6., r=.026, **G), Schuss('g', (1.1, 4, .2), (7.4, 3., 17.2), 5.0, 6.2, 180, '#ff7a1f', '#ffe7b0', seed=37, licht=8000, st=6., r=.025, **G)]
    for x in S: x.lampe.id_data.shadow_soft_size = 1.2
    for o_ in bpy.data.objects:
        if o_.type == 'LIGHT': o_.visible_glossy = o_.visible_transmission = o_.visible_camera = False
    FK = Flocken()
    def pose(t):
        k = t / 6.5; w_ = math.radians(-5.5 + 7.5 * k); e_ = math.radians(20.5 - 2.5 * k); d_ = 116 - 12 * k; z_ = Vector((0, 0, 6.6)); look(cam, z_ + Vector((math.sin(w_) * math.cos(e_), -math.cos(w_) * math.cos(e_), math.sin(e_))) * d_, z_ + Vector((0, 0, -.4))); cam.data.dof.focus_distance = d_ - 9.
        for o, p in KA: zur_kamera(o, p, cam, .9)
    def netz(t): [x.setze(t, cam) for x in S]; [f.setze(t) for f in FL]; FK.setze(t)
    pose.netz = netz; pose.mov = [cam] + [o for o, p in KA]; pose.vals = [(cam.data.dof, 'focus_distance')]; pose.cam = cam; return pose
