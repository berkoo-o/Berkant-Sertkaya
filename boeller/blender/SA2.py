"""Stil 1 „Grenzstraße“: Der Zuschauer selbst tritt mit einem Böller über die Grenze. Rechts prallt das Feuerwerk an einer unsichtbaren Wand ab, links gilt das Verbot."""
from sa_teile import *
from feuerwerk import *
from figuren import *
from hand_teile import hand
from bo_teile import Boeller, RBO, LBO
from mathutils import Quaternion
T_AUF = .95                          # der Fuß setzt auf
T_GRENZE = .62                       # die Kamera geht durch den Lichtvorhang
FPS_ = 25
# ---------- Bewegungen vorab rechnen (Federn und Pendel), damit jedes Bild nur von der Zeit abhängt ----------
class Lauf:
    dt = 1 / 500
    def __init__(s, T=9., vor=1.2):
        s.t0 = -vor; n = int((T + vor) / s.dt); s.t = s.t0 + np.arange(n) * s.dt; t = s.t
        s5v = lambda a, b: (lambda x: x ** 3 * (x * (x * 6 - 15) + 10))(np.clip((t - a) / (b - a), 0, 1))
        k = s5v(.20, T_AUF + .04); ab = np.clip(t - T_AUF, 0, None); stoss = -np.exp(-ab * 7.5) * np.sin(ab * 17.) * (t > T_AUF); heb = np.sin(np.pi * np.clip((t - .20) / (T_AUF - .20), 0, 1)) ** 2
        s.C = np.stack([.62 - 1.10 * k, -2.25 + .50 * k + .075 * np.clip(t - .2, 0, None), 1.60 + .030 * heb + .030 * stoss + .004 * np.sin(1.1 * t)], 1); s.roll = -1.3 * heb + .5 * stoss + .22 * np.sin(.8 * t + .4); s.nick = -.9 * heb + 1.1 * stoss * .6 + .18 * np.sin(.9 * t)
        # Hand folgt dem Kopf als gedämpfte Feder und kommt beim Hinsehen näher
        nah = s5v(1.05, 2.05); an = s5v(4.25, 5.1); off = np.stack([.034 + .004 * nah, .52 - .100 * nah - .010 * an, .040 - .002 * nah + .010 * an], 1); Z = s.C + off; X = Z[0].copy(); V = np.zeros(3); s.H = np.zeros_like(Z); w = np.array([13., 13., 10.])
        for i in range(n): A = w * w * (Z[i] - X) - 2 * .62 * w * V + (0 if i == 0 else 1.) * 2 * .62 * w * .72 * ((Z[i] - Z[i - 1]) / s.dt if i else 0); V = V + A * s.dt; X = X + V * s.dt; s.H[i] = X
        s.H[:, 2] += .0022 * np.sin(1.7 * t + .3); s.H[:, 0] += .0022 * np.sin(1.25 * t)
        s.kipp = -48 + 3.5 * nah + 8. * an + .7 * np.sin(1.4 * t); s.dreh = 26 * an
        # Anhänger: Pendel in zwei Richtungen, dazu Drehung um die Schnur (federt auf die neue Seite)
        a = np.gradient(np.gradient(s.H, s.dt, axis=0), s.dt, axis=0); L_ = .155; p = np.zeros(2); v = np.zeros(2); s.P = np.zeros((n, 2)); th, om = .10, 0.; s.TH = np.zeros(n)
        for i in range(n):
            g_ = 9.81 + .5 * a[i, 2]; q = np.array([a[i, 0], a[i, 1]]) * .26; v = v + (-(g_ / L_) * np.sin(p) - q / L_ * np.cos(p) - 2.4 * v - np.array([900. * max(0., p[0] - .10), 0.])) * s.dt; p = p + v * s.dt; s.P[i] = p      # rechts bremst die Luft früher (dort ist der Ärmel)
            ziel = .0 if t[i] < T_AUF - .06 else math.pi; om += (62. * (ziel - th) - 7.2 * om) * s.dt; th += om * s.dt; s.TH[i] = th + .035 * math.sin(1.9 * t[i])
    def __call__(s, A, t): x = (t - s.t0) / s.dt; i = max(0, min(len(s.t) - 2, int(x))); q = x - i; return A[i] * (1 - q) + A[i + 1] * q
class Schneeluft:
    """feine Flocken in der Luft über der Straße"""
    def __init__(s, n=420, seed=5):
        r = rng(seed); s.X = np.stack([r.uniform(-3.4, 3.4, n), r.uniform(-1.6, 15., n), r.uniform(0, 5.2, n)], 1); s.v = r.uniform(.45, .85, n); s.g = r.uniform(.0016, .0034, n); s.ph = r.uniform(0, 6.3, (n, 2)); O = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); s.O = O; Fq = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); F = (Fq[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3)
        me = s.me = bpy.data.meshes.new('flocken'); me.from_pydata([(0, 0, 0)] * (6 * n), [], [tuple(x) for x in F]); m = mat('flocke', '#f4f8ff', .5); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.62, .78, 1., 1); b.inputs['Emission Strength'].default_value = .20; m.cycles.emission_sampling = 'NONE'; me.materials.append(m); s.o = link(bpy.data.objects.new('flocken', me)); s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False
    def setze(s, t, c):
        X = s.X.copy(); X[:, 2] = (X[:, 2] - s.v * t) % 5.2; X[:, 0] += .10 * np.sin(1.3 * t + s.ph[:, 0]) - .12 * t; X[:, 1] += .10 * np.sin(1.1 * t + s.ph[:, 1]); d = np.linalg.norm(X - np.array(c), axis=1); g = s.g * np.clip((d - .75) / .4, 0, 1); s.me.vertices.foreach_set('co', (X[:, None] + g[:, None, None] * s.O[None]).astype(np.float32).ravel()); s.me.update(); s.me.update_tag()
def vorhang():
    """Lichtvorhang auf der Grenze: hauchdünn, von der Seite gesehen kaum sichtbar, streifend gesehen hell; Stärke am zurückgegebenen Wert"""
    m = bpy.data.materials.new('vorhang'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); R = lambda op, a, b=None: (lambda n: ([setattr(n, 'operation', op)], [L.new(x, n.inputs[i]) if hasattr(x, 'node') else n.inputs[i].__setattr__('default_value', x) for i, x in enumerate((a, b)) if x is not None], n.outputs[0])[-1])(N.new('ShaderNodeMath'))
    ge = N.new('ShaderNodeNewGeometry'); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(ge.outputs['Incoming'], dt.inputs[0]); dt.inputs[1].default_value = (1, 0, 0); dick = R('DIVIDE', 1., R('ADD', R('ABSOLUTE', dt.outputs['Value']), .035)); xy = N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Position'], xy.inputs[0]); z, y = xy.outputs[2], xy.outputs[1]
    mp = N.new('ShaderNodeMapping'); L.new(ge.outputs['Position'], mp.inputs[0]); mp.inputs['Scale'].default_value = (0, 1, .035); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.6; no.inputs['Detail'].default_value = 6; no.inputs['Roughness'].default_value = .78; L.new(mp.outputs[0], no.inputs['Vector']); st = R('MULTIPLY', R('POWER', no.outputs[0], 5.5), 9.)
    fall = R('MULTIPLY', R('EXPONENT', R('MULTIPLY', z, -.115)), R('ADD', .35, R('EXPONENT', R('MULTIPLY', z, -2.6)))); v = N.new('ShaderNodeValue'); v.outputs[0].default_value = .02; g = R('MULTIPLY', R('MULTIPLY', R('MULTIPLY', dick, st), fall), v.outputs[0]); g = R('MINIMUM', g, .55); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.50, .78, 1., 1); L.new(g, em.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); o = N.new('ShaderNodeOutputMaterial'); L.new(a.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    p = meshob('vorhang', [(0, -5, .0), (0, 60, .0), (0, 60, 34), (0, -5, 34)], [(0, 1, 2, 3)], [[(0, 0)] * 4], [0], [m]); p.visible_shadow = p.visible_diffuse = False; return v.outputs[0]
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.transparent_max_bounces = 80; s.view_settings.exposure = .55; cam = camera(24, 11.); cam.data.clip_end = 900; cam.data.clip_start = .02
    nt, bg = world(color='#060912', strength=1.); N, L = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); r = N.new('ShaderNodeValToRGB'); L.new(sx.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0., srgb('#27304a'); e[1].position, e[1].color = .85, srgb('#04060d'); q = e.new(.22); q.color = srgb('#111a30'); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55
    sterne()
    flaeche('fahrbahn', -FB, FB, -8, 160, 0, nass_mat()); kr = [(q * .115 - .035, q * .115 + .035, -8., 130.) for q in (-1, 1)]      # durchgehende Grenzlinie, in der Mitte das Lichtband, aus dem der Vorhang steigt (Kreuze sähen nach Baarle aus)
    viele('grenzlicht', [(-.030, .030, -8., 130.)], mat('grenzlicht', '#bfdcff', .4, emit=2.6), .0065)
    lm = mat('grenzfarbe', '#d9d8d2', .45, bump=.25, bscale=14, noise=.12, nscale=8); viele('grenze', kr, lm, .006)
    gr = M('granit', '#6d6f73', .55, bump=.35, bscale=26); b = Bau('bord')
    for q in (-1, 1): [b.box((KB, .98, .26), (q * (FB + KB / 2), y_, -.01), gr, .014) for y_ in np.arange(-7.5, 130, 1.0)]; [b.box((.30, .99, .02), (q * (FB - .15), y_, .002), M('rinnstein', '#3a3c40', .4), .004) for y_ in np.arange(-7.5, 90, 1.0)]
    b.fertig()
    for q in (-1, 1): a, c = sorted((q * (FB + KB), q * (HF + 9.))); flaeche('gehweg', a, c, -8, 160, .12, pflaster_mat())
    NL = [haus_nl(1, hell=(1, 0, 1)), haus_nl(2, ('#5b3027', '#70402f'), '#7a1f1c', (0, 1, 0)), haus_nl(3, ('#7a5a44', '#8d6a50'), '#16283f', (1, 1, 0)), haus_nl(4, ('#64352a', '#7c4a38'), '#224a2a', (0, 0, 1))]
    DE = [haus_de(1), haus_de(2, ('#b9c0b6', '#a5ada2'), '#2d3a33', (1, 0, 0, 1)), haus_de(3, ('#cfae9a', '#bd9a86'), '#4a2a1c', (1, 1, 0, 0)), haus_de(4, ('#c8ccd2', '#b2b7bf'), '#30353d', (0, 1, 1, 1))]
    y = 5.0; i = 0
    while y < 120: kopie(NL[i % 4], (-HF, y + 2.7, .12), math.pi / 2, 1., 'haus'); y += 5.42; i += 1
    y = 4.2; i = 0
    while y < 120: kopie(DE[i % 4], (HF, y + 3.1, .12), -math.pi / 2, 1., 'haus'); y += 6.22; i += 1
    la = laterne_netz(); sm = schein_mat('laternenschein', '#ffcf94', .30, 3.0)[0]; KA = []
    for q in (-1, 1):
        for y_ in range(11, 110, 16):
            kopie(la, (q * 4.05, y_, .12), -q * math.pi / 2, 1., 'laterne'); p = Vector((q * (4.05 - 1.28), y_, 5.80)); KA.append((karte('schein', sm), p))
            if y_ < 60: l = bpy.data.lights.new('laterne', 'SPOT'); l.energy = 330 * 2.2; l.color = (1., .74, .46) if q > 0 else (.86, .92, 1.); l.spot_size = 2.5; l.spot_blend = .8; l.shadow_soft_size = .16; o = link(bpy.data.objects.new('laterne', l)); o.location = p - Vector((0, 0, .1))
    FL = [Flagge('fahne_nl', ('#ae1c28', '#f4f4f2', '#21468b'), (-5.92, 17.0, .12)), Flagge('fahne_de', ('#101012', '#d00d12', '#ffce00'), (3.92, 17.0, .12))]
    R_ = rng(5)
    for wer, x, y_, rz, lg in (('p6', -4.55, 12.4, 156, 'schaut'), ('k1', -4.15, 12.9, 160, 'schaut'), ('p1', -5.1, 13.3, 150, 'schaut'), ('p3', -4.45, 18.8, 163, 'handy'), ('p8', -5.0, 19.4, 152, 'schaut'), ('p4', -4.4, 25.5, 160, 'schaut'), ('k3', -4.9, 25.9, 155, 'schaut'), ('p2', -4.5, 32.2, 158, 'schaut'), ('p9', -4.3, 39.0, 160, 'schaut'),
        ('p7', 4.55, 12.4, 204, 'schaut'), ('k0', 4.15, 12.9, 200, 'schaut'), ('p5', 5.1, 13.3, 210, 'schaut'), ('p9', 4.45, 18.8, 197, 'handy'), ('p2', 5.0, 19.4, 208, 'schaut'), ('p1', 4.4, 25.5, 200, 'schaut'), ('p4', 4.95, 26.0, 205, 'arme'), ('k2', 4.3, 32.0, 200, 'schaut'), ('p6', 4.5, 38.6, 200, 'schaut')): mensch(wer, lg, (x, y_, .12), math.radians(rz), R_.uniform(.97, 1.03))
    WA = (0., 1); S = [Schuss('a', (2.2, 46, 0), (4.6, 46, 22.5), -.34, 14, 230, '#ff8a2a', '#ffe7b0', wand=WA, licht=52000, steig=0, r=.034), Schuss('b', (3.0, 50, 0), (8.6, 50, 31), .62, 10, 150, '#2f8bff', '#cfeaff', wand=WA, seed=4, licht=34000, r=.034), Schuss('c', (2.6, 44, 0), (6.2, 44, 17), 1.35, 8.5, 140, '#ff1f4b', '#ffb03a', wand=WA, seed=9, licht=30000, r=.030), Schuss('d', (9., 47, 0), (12.2, 47, 24.5), 2.25, 11, 200, '#ffb04a', art='weide', wand=WA, seed=12, licht=48000, st=6.5, r=.032), Schuss('e', (10., 52, 0), (14.4, 52, 19.5), 3.3, 8.5, 150, '#ff3b2f', '#fff1d0', wand=WA, seed=21, licht=34000, r=.034), Schuss('f', (8., 45, 0), (11.4, 45, 25.5), 4.1, 10.5, 200, '#ffd27a', '#7fd0ff', wand=WA, seed=31, licht=50000, r=.032), Schuss('g', (10., 49, 0), (13.4, 49, 21), 5.0, 10., 180, '#ff7a1f', '#ffe7b0', wand=WA, seed=37, licht=46000, r=.034)]
    for x_ in (-4.92, 4.92):
        l = bpy.data.lights.new('fahnenlicht', 'SPOT'); l.energy = 420; l.color = (1., .93, .84); l.spot_size = .62; l.spot_blend = .6; l.shadow_soft_size = .1; o = link(bpy.data.objects.new('fahnenlicht', l)); o.location = (x_, 10.4, .4); o.rotation_euler = (Vector((x_, 17.0, 5.8)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    DU = []
    for x in S:
        m_, st_ = schein_mat('dunst', '#ffffff', 0., 1.7); m_.node_tree.nodes[[n.name for n in m_.node_tree.nodes if n.type == 'EMISSION'][0]].inputs[0].default_value = (*x.lampe.color, 1); DU.append((x, karte('dunst', m_), st_))
    RA = []
    for i, (x_, y_, z_, g_) in enumerate(((7.5, 49, 20, 6.5), (12, 52, 27, 8.), (6.5, 47, 13, 5.), (15, 55, 17, 8.), (9, 50, 31, 6.))): m_ = rauch_mat(f'rauch{i}', '#8f8b88', i * 3.7)[0]; m_.node_tree.nodes['deck'].inputs[1].default_value = .34; RA.append((karte('rauch', m_), Vector((x_, y_, z_)), g_, m_.node_tree.nodes['fluss'].inputs['Location'], i))
    VO = vorhang(); SL = Schneeluft(); LA = Lauf()
    # ---------- Hand mit Böller; das Licht dafür wandert mit dem Betrachter mit ----------
    GR = empty('griff'); ha = parent(hand(), GR); bo = Boeller(y0_=19, hl=43, schnur=.084, tag=1.24); parent(bo.wurzel, GR); bo.wurzel.location = (0, 0, .030); bo.schnur.parent = None
    ho = [ha] + list(ha.children) + [o for o in bpy.data.objects if o.name.split('.')[0] in ('wickel', 'ende', 'lunte', 'garnring', 'faden', 'tag', 'tagkante', 'oese')]; ko = bpy.data.collections.new('nah'); [ko.objects.link(o) for o in ho if o.type == 'MESH']
    def mitlicht(name, form, b_, h_, col):
        l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = b_, h_; l.color = col; o = link(bpy.data.objects.new(name, l)); o.light_linking.receiver_collection = ko; return o
    LW, LK, LV = mitlicht('warm', 0, .5, .5, (1., .80, .60)), mitlicht('kalt', 0, .5, .6, (.66, .82, 1.)), mitlicht('vorhanglicht', 0, .05, .9, (.55, .82, 1.)); LF = mitlicht('blitz', 0, .5, .5, (1., .8, .6))
    for o_ in bpy.data.objects:
        if o_.type == 'LIGHT' and o_ not in (LW, LK, LV, LF): o_.visible_glossy = False
    def ziel(o, p, z): o.location = p; o.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    def pose(t):
        C = Vector(LA(LA.C, t)); H = Vector(LA(LA.H, t)); cam.location = C; ri = Vector((0, 40, 3.2)) - Vector((C.x * .55, C.y, C.z)); q = ri.to_track_quat('-Z', 'Y'); q = q @ Quaternion((1, 0, 0), math.radians(float(LA(LA.nick, t)))) @ Quaternion((0, 0, 1), math.radians(float(LA(LA.roll, t)))); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
        k = s5(1.0, 1.55, t); cam.data.dof.focus_distance = math.exp(lerp(math.log(22.), math.log(max(.30, (H - C).length + .01)), k)); cam.data.dof.aperture_fstop = lerp(14., 9.5, k)
        W_ = Matrix.Translation(H) @ Matrix.Rotation(math.radians(float(LA(LA.kipp, t))), 4, 'Y'); GR.matrix_world = W_; GR.rotation_mode = 'QUATERNION'; GR.location = H; GR.rotation_quaternion = W_.to_quaternion(); bo.wurzel.rotation_euler = (0, 0, math.radians(float(LA(LA.dreh, t))))
        ax = W_.to_3x3() @ Vector((0, 0, 1)); un = (Vector((0, 0, -1)) + ax * ax.z).normalized(); bo.schnur.location = H + ax * (.030 + LBO / 2 - .0072) + un * (RBO + .0016) + Vector((0, -.012, 0)); p = LA(LA.P, t); bo.schnur.rotation_euler = (float(p[1]), -float(p[0]), 0); bo.dreh.rotation_euler = (0, 0, float(LA(LA.TH, t)))
        d = 1 - float(ss(.45, .85, t)); f_ = sum(x.staerke(t) for x in S); ziel(LW, H + Vector((.55, -.62, .55)), H + Vector((-.03, 0, -.03))); LW.data.energy = 6.6 * d + .5; ziel(LK, H + Vector((-.55, -.66, .42)), H + Vector((-.04, 0, -.05))); LK.data.energy = 1.3 + 4.6 * (1 - d)
        ziel(LF, H + Vector((.55, .55, .55)), H); LF.data.energy = .8 + 7.5 * f_ / 60000; dx = -C.x; ziel(LV, Vector((max(-.6, min(.6, dx * .9)) + H.x, H.y - .38, H.z + .1)), H); LV.data.energy = 2.6 * math.exp(-(dx / .17) ** 2)
        VO.default_value = .024 + .022 * f_ / 60000 + .045 * math.exp(-((t - T_GRENZE) / .11) ** 2)
        for o, p, g_, fl, i in RA: zur_kamera(o, p + Vector((.35 * t, 0, .22 * t)), cam, g_ * (1 + .03 * t), i * 1.3); fl.default_value = (i * 3.7 + .035 * t, i * 1.7 - .05 * t, .04 * t)
        for o, p in KA: zur_kamera(o, p, cam, 1.1)
        for x, o, st_ in DU: zur_kamera(o, Vector(x.ort) + Vector((5.5, 6, -1)), cam, 21.); st_.inputs[1].default_value = .085 * x.staerke(t) / 50000
    def netz(t): [x.setze(t, cam) for x in S]; [f.setze(t) for f in FL]; SL.setze(t, LA(LA.C, t))
    pose.netz = netz; pose.mov = [cam, GR, bo.wurzel, bo.schnur, bo.dreh, LW, LK, LV, LF] + [o for o, p in KA] + [o for x, o, st_ in DU] + [r_[0] for r_ in RA]
    pose.vals = [(cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop'), (VO, 'default_value')] + [(l.data, 'energy') for l in (LW, LK, LV, LF)] + [(st_.inputs[1], 'default_value') for x, o, st_ in DU] + [(r_[3], 'default_value') for r_ in RA]; pose.cam = cam; return pose
