"""Stil 2 „77 Helme“: nasse Straße in der Silvesternacht, 7 × 11 Helme, einer für jede verletzte Einsatzkraft (71 Polizei, 5 Feuerwehr, 1 Rettungsdienst)."""
from sa_teile import *
from feuerwerk import *
from g_teile import _map, _rau, _bump, _mal, _misch, _z, _bereich, _tex
from figuren import mensch
FB, KB, HF = 3.3, .20, 5.9
RX, RY, RZ = .128, .152, .140
def pkt(a, e, k=1.): a, e = math.radians(a), math.radians(e); return (RX * k * math.sin(a) * math.cos(e), -RY * k * math.cos(a) * math.cos(e), RZ * k * math.sin(e))
def rand_(a):
    """Höhenwinkel des Helmrands: Gesicht offen, Seiten und Nacken tief"""
    b = abs((a + 180) % 360 - 180); return lerp(20., -36., float(ss(50, 84, b))) - 6 * float(ss(120, 180, b))
def gitter(name, A, EO, EU, k, m, n=18, innen=None, dicke=.006):
    V, F = [], []; W_ = len(A)
    for j in range(n + 1):
        for a, eo, eu in zip(A, EO, EU): V.append(pkt(a, lerp(eo, eu, j / n), k if not callable(k) else k(j / n)))
    F = [(j * W_ + i, (j + 1) * W_ + i, (j + 1) * W_ + i + 1, j * W_ + i + 1) for j in range(n) for i in range(W_ - 1)]; o = meshob(name, V, F, [[(0, 0)] * 4] * len(F), [0] * len(F), [m] + ([innen] if innen else []), True)
    d = o.modifiers.new('d', 'SOLIDIFY'); d.thickness = dicke; d.offset = -1; d.material_offset = 1 if innen else 0; d.material_offset_rim = 1 if innen else 0; return o
def polycarbonat():
    m = bpy.data.materials.new('visier'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03; t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.80, .86, .88, 1); f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.6; mx = N.new('ShaderNodeMixShader'); L.new(f.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m
def lack(name, c, c2): 
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); r = _rau(nt, _map(nt, (1, 1, .25)), 60, 5, .60, .70); q = _rau(nt, o, 9, 5, .52, .75); L.new(_misch(nt, q, _misch(nt, r, c, c2), '#1b1a18'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .8; L.new(_bereich(nt, q, 0, 1, .05, .35), b.inputs['Coat Roughness'])
    return G_(name, f)
def helm(art):
    """ein Helm als ein Netz; Ursprung auf dem Boden unter der Mitte, Gesicht nach −Y"""
    c, c2 = {'polizei': ('#2c4675', '#7d93bb'), 'feuer': ('#c8d41c', '#eef08a'), 'rettung': ('#d8dade', '#9a9da2')}[art]; la = lack('lack_' + art, c, c2); inn = M('helm_innen', '#0c0d0f', .95); gu = M('helm_gummi', '#0b0b0c', .55); re = M('helm_reflex', '#dfe6e6' if art != 'rettung' else '#d3141c', .25, coat=.5, emit=.05); O = []
    A = np.linspace(-180, 180, 97); R_ = [rand_(a) for a in A]; O.append(gitter('schale', A, [89.5] * 97, R_, 1., la, 26, inn)); b = Bau('teile'); b.zug([pkt(a, e, .995) for a, e in zip(A[:-1], R_[:-1])], .0055, gu, 8, True)
    # Reflexband rundum über dem Rand, seitlich und hinten
    B_ = [a for a in np.linspace(62, 298, 60)]; O.append(gitter('band', B_, [-4 + 0 * a for a in B_], [-13 + 0 * a for a in B_], 1.012, re, 2, None, .002))
    # Nackenschutz
    B_ = np.linspace(98, 262, 40); O.append(gitter('nacken', B_, [-37] * 40, [-37 - 20 * math.sin(math.radians((a - 98) / 164 * 180)) ** .5 for a in B_], lambda j: 1.0 + .10 * j, M('helm_leder', '#17181b', .6), 6, None, .006))
    for q in (-1, 1): p = np.array(pkt(q * 86, 2, 1.0)); b.zyl(p, p + (q * .016, 0, 0), .026, gu, 28); b.zyl(p + (q * .016, 0, 0), p + (q * .020, 0, 0), .012, M('helm_stahl', '#9aa1a8', .3, metal=1.), 20)
    if art == 'polizei': B_ = np.linspace(-80, 80, 44); O.append(gitter('visier', B_, [27 - 9 * (abs(a) / 80) ** 2 for a in B_], [-41 + 16 * (abs(a) / 80) ** 2.2 for a in B_], 1.11, polycarbonat() if 'visier' not in bpy.data.materials else bpy.data.materials['visier'], 16, None, .0025)); b.zug([pkt(a, 27 - 9 * (abs(a) / 80) ** 2, 1.112) for a in B_], .0055, gu, 8); b.zug([pkt(a, -41 + 16 * (abs(a) / 80) ** 2.2, 1.11) for a in B_], .0028, gu, 6)
    else:
        gk = la; P = [pkt(0 if q < 90 else 180, q if q < 90 else 180 - q, 1.035) for q in np.linspace(24, 165, 26)]; b.zug(P, [.004 + .012 * math.sin(math.pi * i / 25) ** .5 for i in range(26)], gk, 10)
        B_ = np.linspace(-74, 74, 40); gv = M('goldvisier', '#8f6a1e' if art == 'feuer' else '#20262c', .12, metal=1. if art == 'feuer' else 0., coat=.6); O.append(gitter('visier_auf', B_, [52 - 12 * (abs(a) / 74) ** 2 for a in B_], [19 - 2 * (abs(a) / 74) ** 2 for a in B_], 1.06, gv, 10, None, .003))
    b.zug([pkt(q, -34 - 0 * q, .96) if abs(q) > 60 else (RX * .9 * math.sin(math.radians(q)), -.03 - .03 * math.cos(math.radians(q)), -RZ * .68 - .018 * math.cos(math.radians(q))) for q in np.linspace(-84, 84, 15)], .006, gu, 6)
    o = b.fertig()
    for x in O:
        bpy.context.view_layer.objects.active = x; x.select_set(True)
        for md in list(x.modifiers):
            with bpy.context.temp_override(object=x, active_object=x): bpy.ops.object.modifier_apply(modifier=md.name)
        x.select_set(False)
    me = zusammen('helm_' + art, o, O); z = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', z); z = z.reshape(-1, 3); z[:, 2] -= z[:, 2].min(); me.vertices.foreach_set('co', z.ravel()); me.update(); return me
def streifenwagen():
    """Transporter mit Blaulicht, von vorn, ohne Hoheitszeichen"""
    b = Bau('wagen'); w = M('w_lack', '#59616a', .3, coat=.6); bl = M('w_blau', '#123a86', .3, coat=.8); dk = M('w_dunkel', '#0c0e11', .4); gl = M('w_glas', '#0a1016', .06, coat=.5); b.prisma([(-2.6, .35), (-2.6, 1.05), (-2.35, 1.22), (-1.55, 2.25), (-1.3, 2.38), (2.6, 2.38), (2.6, .35)], -.98, .98, w, 'x'); b.box((1.99, 5.1, .22), (0, 0, .92), bl, .01); b.box((2.0, .2, .42), (0, -2.58, .50), dk, .04); b.box((1.2, .06, .20), (0, -2.66, .82), dk, .02)
    b.flach([(-.86, -2.30, 1.30), (.86, -2.30, 1.30), (.80, -1.58, 2.24), (-.80, -1.58, 2.24)], gl); [b.zyl((q * .93, y, .36), (q * 1.0, y, .36), .36, dk, 28) for q in (-1, 1) for y in (-1.7, 1.6)]; b.box((1.5, .32, .10), (0, -1.1, 2.44), dk, .03); b.box((1.96, .10, .16), (0, -2.64, .36), M('w_stoss', '#2a2e33', .5), .03); [b.box((1.1, .03, .025), (0, -2.70, .76 + .05 * i), M('w_chrom', '#8a9096', .3, metal=1.), .004) for i in range(3)]; [b.box((.05, .20, .30), (q * 1.14, -1.75, 1.50), dk, .03) for q in (-1, 1)]; b.box((1.5, .02, .12), (0, -2.44, 1.16), bl, .004, (-.55, 0, 0)); o = b.fertig(); O = []
    for q in (-1, 1): O.append(uvflaeche('scheinwerfer', [(q * .80 - .17, -2.69, .80), (q * .80 + .17, -2.69, .80), (q * .80 + .15, -2.60, 1.00), (q * .80 - .15, -2.60, 1.00)], mat('w_licht', '#f4f8ff', .3, emit=26.) if 'w_licht' not in bpy.data.materials else bpy.data.materials['w_licht']))
    return zusammen('wagen', o, O)
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.transparent_max_bounces = 80; s.view_settings.exposure = .55; cam = camera(30, 2.2); cam.data.clip_end = 900; cam.data.clip_start = .02
    nt, bg = world(color='#060912', strength=1.); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); r = N.new('ShaderNodeValToRGB'); L.new(sx.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0., srgb('#27304a'); e[1].position, e[1].color = .85, srgb('#04060d'); q = e.new(.22); q.color = srgb('#111a30'); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55; sterne()
    flaeche('fahrbahn', -FB, FB, -8, 160, 0, nass_mat()); gr = M('granit', '#6d6f73', .55, bump=.35, bscale=26); b = Bau('bord')
    for q in (-1, 1): [b.box((KB, .98, .26), (q * (FB + KB / 2), y_, -.01), gr, .014) for y_ in np.arange(-7.5, 100, 1.0)]; a, c = sorted((q * (FB + KB), q * (HF + 9.))); flaeche('gehweg', a, c, -8, 160, .12, pflaster_mat())
    b.fertig(); DE = [haus_de(1), haus_de(2, ('#b9c0b6', '#a5ada2'), '#2d3a33', (1, 0, 0, 1)), haus_de(3, ('#cfae9a', '#bd9a86'), '#4a2a1c', (1, 1, 0, 0)), haus_de(4, ('#c8ccd2', '#b2b7bf'), '#30353d', (0, 1, 1, 1))]
    for q in (-1, 1):
        y = 2.; i = 0 if q > 0 else 2
        while y < 110: kopie(DE[i % 4], (q * HF, y + 3.1, .12), -q * math.pi / 2, 1., 'haus'); y += 6.22; i += 1
    la = laterne_netz(); sm = schein_mat('laternenschein', '#ffcf94', .30, 3.0)[0]; KA = []
    for q in (-1, 1):
        for y_ in range(15, 100, 16):
            kopie(la, (q * 3.85, y_, .12), -q * math.pi / 2, 1., 'laterne'); p = Vector((q * 2.57, y_, 5.80)); KA.append((karte('schein', sm), p))
            if y_ < 50: l = bpy.data.lights.new('laterne', 'SPOT'); l.energy = 520; l.color = (1., .74, .46); l.spot_size = 2.5; l.spot_blend = .8; l.shadow_soft_size = .16; o = link(bpy.data.objects.new('laterne', l)); o.location = p - Vector((0, 0, .1)); o.visible_glossy = False
    # 77 Helme: 7 Reihen nebeneinander, 11 hintereinander
    H = {a: helm(a) for a in ('polizei', 'feuer', 'rettung')}; R_ = rng(11); sonder = {(4, 1): 'feuer', (1, 3): 'feuer', (5, 4): 'feuer', (2, 6): 'feuer', (4, 8): 'feuer', (3, 2): 'rettung'}; n = 0
    for j in range(11):
        for i in range(7): kopie(H[sonder.get((i, j), 'polizei')], ((i - 3) * .46 + R_.normal(0, .012), j * .70 + R_.normal(0, .015), 0), R_.normal(0, .07), 1., 'helm'); n += 1
    print('Helme', n, len(sonder))
    # Einsatzfahrzeuge mit Blaulicht im Hintergrund
    wg = streifenwagen(); bls = schein_mat('blauschein', '#2f6bff', 1.5, 2.4)[0]; BL = []
    for x, y, rz in ((-1.45, 17.5, .10), (1.55, 21.5, -.06)):
        kopie(wg, (x, y, 0), rz, 1., 'wagen')
        for q in (-.55, .55):
            p = Vector((x + q, y - 1.1, 2.56)); BL.append((karte('blau', bls), p)); box('blaukopf', (.30, .24, .14), tuple(p), mat('blaukopf', '#2a62ff', .3, emit=14.) if 'blaukopf' not in bpy.data.materials else bpy.data.materials['blaukopf'], .04)
        l = bpy.data.lights.new('blaulicht', 'POINT'); l.energy = 700; l.color = (.10, .28, 1.); l.shadow_soft_size = .25; o = link(bpy.data.objects.new('blaulicht', l)); o.location = (x, y - 1.2, 2.9); o.visible_glossy = False
    S = [Schuss('a', (1, 60, 0), (2.6, 60, 26.5), .28, 13.5, 260, '#ff8a2a', '#ffe7b0', licht=90000, steig=0, r=.045), Schuss('b', (-8, 64, 0), (-7.5, 64, 33), -.25, 10, 170, '#2f8bff', '#cfeaff', seed=4, licht=40000, r=.042, steig=0), Schuss('c', (8, 58, 0), (8.5, 58, 17.5), -.1, 8.0, 150, '#ff1f4b', '#ffb03a', seed=9, licht=36000, r=.040, steig=0)]
    DU = []
    for x in S: m_, st_ = schein_mat('dunst', '#ffffff', 0., 1.7); m_.node_tree.nodes[[n_.name for n_ in m_.node_tree.nodes if n_.type == 'EMISSION'][0]].inputs[0].default_value = (*x.lampe.color, 1); DU.append((x, karte('dunst', m_), st_))
    KH = bpy.data.collections.new('nur_helme'); [KH.objects.link(o) for o in bpy.data.objects if o.name.split('.')[0] == 'helm']
    def fl(name, p, z, gr_, en, col): l = bpy.data.lights.new(name, 'AREA'); l.size = gr_; l.energy = en; l.color = col; o = link(bpy.data.objects.new(name, l)); o.location = p; o.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.light_linking.receiver_collection = KH; return o
    fl('vorn', (-2.6, -4.6, 3.6), (0, 2, 0), 1.8, 330, (1., .82, .62)); fl('kante', (3.3, 9.5, 3.6), (0, 3.5, 0), 1.4, 300, (.30, .48, 1.)); fl('kante2', (-3.3, 9.5, 3.6), (0, 3.5, 0), 1.4, 260, (1., .52, .22))
    def pose(t): look(cam, (0, -5.0 + .12 * t, 2.3), (0, 5., .26), focus=(0, 1.6, .15))
    def netz(t):
        for x in S: x.setze(t, cam)
        for o, p in KA: zur_kamera(o, p, cam, .62)
        for o, p in BL: zur_kamera(o, p + (cam.location - p).normalized() * .3, cam, 1.15)
        for x, o, st_ in DU:
            zur_kamera(o, Vector(tuple(x.ort)) + Vector((0, 4, 0)), cam, 17.)
            try: st_.default_value = .05 * x.staerke(t) / x.licht
            except AttributeError: st_.outputs[0].default_value = .05 * x.staerke(t) / x.licht
    pose.netz = netz; pose.mov = [cam]; pose.vals = []; pose.cam = cam; return pose
