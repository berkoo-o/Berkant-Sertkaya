"""Stil 4 „Der Morgen danach“: Neujahrsmorgen im Nebel, auf der Straße liegen Papierreste, abgebrannte Böller sind zu einem Balkendiagramm gestapelt. Jeder Böller steht für eine verletzte Einsatzkraft."""
from sa_teile import *
from bo_teile import Boeller, RBO, LBO
from g_teile import _map, _rau, _bump, _mal, _misch, _z, _bereich, _tex
W4 = [('Leipzig', 6), ('Hamburg', 6), ('Hannover', 13), ('NRW', 24), ('Berlin', 28)]
SK, AB = 1.28, .335          # Maßstab der Böller, Abstand der Balken
def asphalt_morgen():
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _rau(nt, o, 75, 4, .36, .66); k2 = _rau(nt, o, 210, 2, .45, .70); pf = _rau(nt, _map(nt, (.9, .5, 1)), 1.3, 5, .50, .62); g = _rau(nt, o, .8, 5, .3, .7)
        c = _misch(nt, k, '#3a3c40', '#6b6c6e'); c = _misch(nt, k2, c, '#8b8a86'); c = _misch(nt, pf, c, '#232528'); L.new(_mal(nt, c, _bereich(nt, g, 0, 1, .80, 1.12)), b.inputs['Base Color']); L.new(_bereich(nt, pf, 0, 1, .80, .10), b.inputs['Roughness']); L.new(_bump(nt, k, .55, .004), b.inputs['Normal'])
    return G_('morgenasphalt', f)
def ring_boeller():
    """abgebrannter Böller als ein Netz: Wickel, Kappen, Brandloch"""
    bo = Boeller(s=1., anhaenger=False); T = [o for o in bo.wurzel.children if not o.name.startswith('lunte')]; [bpy.data.objects.remove(o) for o in list(bo.wurzel.children) if o.name.startswith('lunte')]
    for o in T: o.parent = None
    return zusammen('boeller_netz', T[0], T[1:])
def fetzen(n, seed, xr, yr, frei):
    """Papierfetzen: kleine gebogene Stücke, rot und hell, liegen auf dem Boden"""
    r = rng(seed); M_ = [M('fetz_rot', '#b3141c', .8), M('fetz_rot2', '#8c1016', .85), M('fetz_hell', '#d9cba6', .85), M('fetz_grau', '#8d8578', .9)]; V, F, I = [], [], []
    for _ in range(n):
        x, y = r.uniform(*xr), r.uniform(*yr)
        if frei(x, y): continue
        a = r.uniform(0, TAU); l, b_ = r.uniform(.006, .026), r.uniform(.004, .013); bg = r.uniform(.0, .010); k = len(V)
        for i in range(4):
            u = i / 3 - .5
            for v in (-.5, .5): dx, dy = u * l, v * b_ * (1 - .35 * abs(u) * r.uniform(0, 2)); V.append((x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a), .0016 + bg * (4 * u * u) + r.uniform(0, .0012)))
        F += [(k + 2 * i, k + 2 * i + 2, k + 2 * i + 3, k + 2 * i + 1) for i in range(3)]; I += [int(r.choice(4, p=[.50, .22, .18, .10]))] * 3
    return meshob('fetzen', V, F, [[(0, 0)] * 4] * len(F), I, M_, True)
def rakete(b, p, a, l=.42, farbe=0):
    st = M('stab', '#b08d5c', .8); c = [M('rak_blau', '#274a86', .6), M('rak_gold', '#a8822f', .5, metal=.3), M('rak_gruen', '#2b6a45', .6)][farbe]; d = np.array([math.cos(a), math.sin(a), 0]); p = np.array(p, float); b.zyl(p, p + d * l, .0028, st, 8); q = p + d * l * .74 + np.array([-d[1], d[0], 0]) * .013 + np.array([0, 0, .008]); b.zyl(q, q + d * .095, .0115, c, 18); b.zyl(q + d * .095, q + d * .105, .0118, M('russ', '#151312', .95), 18)
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .15; cam = camera(42, 3.4); cam.data.clip_end = 900; cam.data.clip_start = .02
    nt, bg = world(color='#e7d8c8', strength=1.); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); r = N.new('ShaderNodeValToRGB'); L.new(sx.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0., srgb('#f3cfa6'); e[1].position, e[1].color = .75, srgb('#7f9cb8'); q = e.new(.10); q.color = srgb('#ecc7a8'); q = e.new(.30); q.color = srgb('#b9bfc8'); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .85
    flaeche('fahrbahn', -3.4, 3.4, -6, 120, 0, asphalt_morgen()); gr = M('granit', '#8b8d90', .7, bump=.35, bscale=26); b = Bau('bord')
    for q in (-1, 1): [b.box((.20, .98, .26), (q * 3.5, y_, -.01), gr, .014) for y_ in np.arange(-5.5, 60, 1.0)]; a, c = sorted((q * 3.6, q * 15)); flaeche('gehweg', a, c, -6, 120, .12, pflaster_mat())
    b.fertig(); DE = [haus_de(1, hell=(0, 0, 0, 0)), haus_de(2, ('#b9c0b6', '#a5ada2'), '#2d3a33', (0, 0, 0, 1)), haus_de(3, ('#cfae9a', '#bd9a86'), '#4a2a1c', (0, 0, 0, 0)), haus_de(4, ('#c8ccd2', '#b2b7bf'), '#30353d', (0, 1, 0, 0))]
    for q in (-1, 1):
        y = 3.; i = 0 if q > 0 else 2
        while y < 90: kopie(DE[i % 4], (q * 6.0, y + 3.1, .12), -q * math.pi / 2, 1., 'haus'); y += 6.22; i += 1
    la = laterne_netz(); [kopie(la, (q * 3.95, y_, .12), -q * math.pi / 2, 1., 'laterne') for q in (-1, 1) for y_ in range(17, 80, 16)]
    # Nebelschichten: von Ebene zu Ebene dichter
    for i, (y_, d) in enumerate(((5., .10), (9., .16), (14., .22), (21., .28), (30., .34), (44., .42), (62., .6))):
        m = bpy.data.materials.new(f'nebel{i}'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); se = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], se.inputs[0]); mr = N.new('ShaderNodeMapRange'); L.new(se.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = 0.; mr.inputs[2].default_value = 16.; mr.inputs[3].default_value = d; mr.inputs[4].default_value = d * .35; em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb('#f0cfae'); em.inputs[1].default_value = .95; t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(mr.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
        o = uvflaeche(f'nebel{i}', [(-40, y_, 0), (40, y_, 0), (40, y_, 40), (-40, y_, 40)], m); nurk = o; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    # Balken aus Böllern
    bn = ring_boeller(); R_ = rng(4); D_ = 2 * RBO * SK; n = 0; stahl = M('halter', '#2a2d31', .35, metal=.8); sb = Bau('halter'); we = M('schrift_weiss', '#eceae2', .75, bump=.3, bscale=300); schild = M('zahlkarte', '#f4f1e8', .7); tx = M('zahl_dunkel', '#1b1c1f', .6)
    for k, (name, z) in enumerate(W4):
        x = (k - 2) * AB; sb.box((LBO * SK + .030, .075, .012), (x, 0, .006), stahl, .003)
        for q in (-1, 1): sb.zyl((x + q * LBO * SK * .30, RBO * SK + .005, .006), (x + q * LBO * SK * .30, RBO * SK + .005, .012 + z * D_ + .20), .0032, stahl, 12)
        for i in range(z): o = kopie(bn, (x + R_.normal(0, .0016), 0, .012 + D_ * (i + .5)), 0., SK, 'b'); o.rotation_euler = (R_.normal(0, .16), math.pi / 2, 0); n += 1
        zt = .012 + z * D_; box('karte', (.286, .004, .205), (x, RBO * SK - .002, zt + .112), schild, .003); t = text3d(str(z), .150, tx, .0008, 0, IT8); t.location = (x, RBO * SK - .0052, zt + .142); t = text3d(name, .060, tx, .0008, 0, IT6); t.location = (x, RBO * SK - .0052, zt + .046)
    print('Böller', n); sb.fertig()
    frei = lambda x, y: (abs(x) < .90 and -.20 < y < .06); fetzen(7600, 2, (-1.9, 1.9), (-2.9, 3.6), frei); fetzen(2600, 3, (-3.3, 3.3), (1.5, 9.), frei)
    b = Bau('raketen'); [rakete(b, (x, y, .006), a, l, f_) for x, y, a, l, f_ in ((-1.02, .75, .5, .42, 0), (.55, .75, 2.3, .40, 1), (.95, -.25, 1.1, .36, 2), (-.78, -.62, -.35, .44, 1), (-1.3, 1.5, 2.0, .42, 2), (1.15, 1.6, .2, .42, 0), (.15, 1.25, 2.9, .4, 0), (.62, -.66, .25, .40, 0))]
    gl = M('flasche', '#1d3a22', .08, coat=1.); [b.dreh([(0, 0), (.040, .002), (.043, .02), (.043, .17), (.034, .215), (.017, .25), (.0145, .30), (.018, .302), (.018, .315), (.012, .316)], p, gl, 32, ac) for p, ac in (((-1.02, .16, 0), (0, 0, 1)), ((1.05, .45, .044), (-.75, .6, 0)))]; b.zyl((-1.02, .16, .20), (-.98, .18, .62), .003, M('stab', '#b08d5c', .8), 8); b.zyl((-1.002, .169, .50), (-.994, .173, .60), .012, M('rak_gold', '#a8822f', .5, metal=.3), 18); b.fertig()
    for i in range(16):
        x, y = R_.uniform(-1.4, 1.4), R_.uniform(-.9, 2.6)
        if abs(x) > .94 or y > .25 or y < -.35: o = kopie(bn, (x, y, RBO * .8), 0., .8, 'lose'); o.rotation_euler = (math.pi / 2 * 0 + R_.uniform(0, 6), math.pi / 2, R_.uniform(0, 6))
    l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 4.2; l.color = (1., .78, .54); l.angle = math.radians(2.2); o = link(bpy.data.objects.new('sonne', l)); o.rotation_euler = (Vector((0, 0, 0)) - Vector((-2.4, -1.5, 1.35))).to_track_quat('-Z', 'Y').to_euler()
    def pose(t): look(cam, (.0 + .05 * t, -4.25, .74), (0, .2, .585), focus=(0, -RBO * SK, .7))
    pose.mov = [cam]; pose.vals = []; pose.cam = cam; return pose
