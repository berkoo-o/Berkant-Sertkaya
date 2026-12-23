"""Stil 2 „Schneekugel am Neujahrsmorgen“: Eine Figur trägt einen Riesenböller über die Grenze; dann fährt die Kamera durchs Glas zurück, und die Nacht entpuppt sich als Schneekugel im hellen Zimmer."""
from SB import *
from lauf_teile import Traeger
from bo_teile import Boeller, RBO, LBO
T_AUF, T0, T1 = .95, 1.42, 2.95           # Fuß setzt auf; Rückfahrt von … bis …
YF = -6.9                                 # auf dieser Höhe der Straße geht die Figur
def nachthimmel():
    """Hülle innen am Glas: nur von innen sichtbar (von außen schaut man durch die Vorderseite hinein); Horizontschein, Hügelkette, Sterne"""
    m = bpy.data.materials.new('nachthimmel'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); g = N.new('ShaderNodeNewGeometry'); tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sx.inputs[0]); r = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange'); L.new(sx.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = 0.; mr.inputs[2].default_value = 25.; L.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = .0, srgb('#4a628f'); e[1].position, e[1].color = 1., srgb('#050915')
    for p_, c_ in ((.10, '#33497a'), (.28, '#17274b'), (.55, '#0a1430')): q = e.new(p_); q.color = srgb(c_)
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1.15; L.new(tc.outputs['Object'], v.inputs['Vector']); st = N.new('ShaderNodeMapRange'); L.new(v.outputs['Distance'], st.inputs[0]); st.inputs[1].default_value = .085; st.inputs[2].default_value = .03; st.inputs[3].default_value = 0.; st.inputs[4].default_value = 1.; wn = N.new('ShaderNodeTexWhiteNoise'); L.new(v.outputs['Position'], wn.inputs['Vector']); pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; L.new(wn.outputs['Value'], pw.inputs[0]); pw.inputs[1].default_value = 5.; hh = N.new('ShaderNodeMapRange'); L.new(sx.outputs[2], hh.inputs[0]); hh.inputs[1].default_value = 5.; hh.inputs[2].default_value = 11.; ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; L.new(st.outputs[0], ml.inputs[0]); L.new(pw.outputs[0], ml.inputs[1]); m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(ml.outputs[0], m2.inputs[0]); L.new(hh.outputs[0], m2.inputs[1])
    no = N.new('ShaderNodeTexNoise'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 0); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value = .22; no.inputs['Detail'].default_value = 6.; no.inputs['Roughness'].default_value = .62; hu = N.new('ShaderNodeMapRange'); L.new(no.outputs[0], hu.inputs[0]); hu.inputs[1].default_value = .30; hu.inputs[2].default_value = .70; hu.inputs[3].default_value = .8; hu.inputs[4].default_value = 3.9; cmp = N.new('ShaderNodeMath'); cmp.operation = 'SUBTRACT'; L.new(sx.outputs[2], cmp.inputs[0]); L.new(hu.outputs[0], cmp.inputs[1]); k = N.new('ShaderNodeMapRange'); L.new(cmp.outputs[0], k.inputs[0]); k.inputs[1].default_value = -.10; k.inputs[2].default_value = .10
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(k.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = srgb('#101a33'); L.new(r.outputs[0], mx.inputs[7]); em = N.new('ShaderNodeEmission'); L.new(mx.outputs[2], em.inputs[0]); em.inputs[1].default_value = .80; e2 = N.new('ShaderNodeEmission'); e2.inputs[0].default_value = (.85, .92, 1., 1); L.new(m2.outputs[0], e2.inputs[1]); ad = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], ad.inputs[0]); L.new(e2.outputs[0], ad.inputs[1])
    t = N.new('ShaderNodeBsdfTransparent'); mi = N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'], mi.inputs[0]); L.new(t.outputs[0], mi.inputs[1]); L.new(ad.outputs[0], mi.inputs[2]); o = N.new('ShaderNodeOutputMaterial'); L.new(mi.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=96, radius=RK - .42, location=(0, 0, ZK)); q = bpy.context.object; q.name = 'nachthuelle'; bpy.ops.object.shade_smooth(); q.data.materials.append(m); return q
def fensterbild(W=900, H=1300):
    """Winterlandschaft vor dem Fenster, wird von der Kamera unscharf gesehen: Himmel, Sonnenschein, verschneite Bäume"""
    from scipy.ndimage import gaussian_filter as gf
    y, x = np.mgrid[0:H, 0:W]; v = 1 - y / H; A = np.zeros((H, W, 3), np.float32); o, u = np.array([.50, .66, .86]), np.array([1., .90, .78]); k = np.clip((v - .28) / .72, 0, 1)[..., None] ** .8; A[:] = u * (1 - k) + o * k; d = np.hypot((x / W - .24), (v - .44) * H / W); A += np.exp(-(d / .22) ** 2)[..., None] * np.array([1.5, 1.15, .75]) * .8; r = rng(7)
    for i in range(38):
        cx, hh, b_ = r.uniform(-.05, 1.05), r.uniform(.30, .56), r.uniform(.05, .11); t = np.clip((hh - v) / hh, 0, 1); ma = (np.abs(x / W - cx) < b_ * t ** .8 * (1 + .25 * np.sin(v * 90 + i))) & (v < hh); c = np.array([.22, .33, .40]) * r.uniform(.7, 1.25) + .16 * (r.random() < .35); A[ma] = A[ma] * .15 + c * .85
    s_ = np.clip((.20 + .03 * np.sin(x / W * 7) - v) / .02, 0, 1)[..., None]; A = A * (1 - s_) + np.array([.93, .95, 1.]) * s_; return gf(A, (5, 5, 0))
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.transparent_max_bounces = 80; s.cycles.max_bounces = 10; s.cycles.transmission_bounces = 6; s.view_settings.exposure = .30; world(color='#dfe7f2', strength=.62); cam = camera(500, .19, 360); cam.data.clip_end = 3000; cam.data.clip_start = .05
    # ---- Miniatur (wie in SB)
    flaeche('fahrbahn', -FB_, FB_, -17.55, 17.55, .02, nass_mat()); kr = [(q * .15 - .045, q * .15 + .045, -17.4, 17.4) for q in (-1, 1)]      # durchgehende Grenzlinie mit Lichtband
    viele('grenzlicht', [(-.045, .045, -17.4, 17.4)], mat('grenzlicht', '#bfdcff', .4, emit=2.2), .031)
    viele('grenze', kr, mat('grenzfarbe', '#f2f1ea', .4, emit=.16), .03); b = Bau('bord'); gr = M('granit', '#7d7f84', .55, bump=.35, bscale=26)
    for q in (-1, 1):
        for y_ in np.arange(-17, 17.2, 1.):
            if math.hypot(FB_ + .3, y_) < RB - .3: b.box((.22, .98, .26), (q * (FB_ + .11), y_, .05), gr, .03)
    b.fertig(); n = 120; R0 = rng(4); wx = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(wx, wx); k = np.sqrt(np.maximum(X ** 2 + Y ** 2, 1e-9)); mx = np.maximum(abs(X), abs(Y)); X, Y = X * mx / k * (RB - .05), Y * mx / k * (RB - .05); from scipy.ndimage import gaussian_filter as gf
    hu = gf(R0.normal(size=X.shape), 3.2); hu /= abs(hu).max(); az = np.clip((abs(X) - FB_ - .22) / .5, 0, 1); hoch = np.clip((abs(X) - HG + .5) / 2., 0, 1); Z = -.25 + az * (.42 + .10 * hu) + hoch * (.25 + .45 * np.maximum(hu, -.2)); me = bpy.data.meshes.new('schnee'); me.from_pydata([tuple(p) for p in np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)], [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(schnee_mat()); link(bpy.data.objects.new('schnee', me))
    sm = schnee_mat()
    def schneedach(B, HE, T_, W, seed):
        b = Bau(f'sd{seed}'); t = math.tan(math.radians(W)); c_ = math.cos(math.radians(W)); L_ = (T_ / 2 + .3) / c_
        for q, y0 in ((1, -.30), (-1, T_ + .30)): X0 = b.X; b.X = Matrix.Translation((0, y0, HE - .3 * t)) @ Matrix.Rotation(q * math.radians(W), 4, 'X'); b.box((B - .10, L_ * .93, .24), (0, q * L_ * .545, .21), sm, .10); b.X = X0
        b.box((B - .06, .75, .30), (0, T_ / 2, HE + T_ / 2 * t + .22), sm, .13); return b.netz()
    NL = [haus_nl(1, hell=(1, 0, 1)), haus_nl(2, ('#6d372c', '#83493a'), '#7a1f1c', (0, 1, 0)), haus_nl(3, ('#7a5a44', '#8d6a50'), '#16283f', (1, 1, 0)), haus_nl(4, ('#64352a', '#7c4a38'), '#224a2a', (0, 0, 1))]; DE = [haus_de(1), haus_de(2, ('#b9c0b6', '#a5ada2'), '#2d3a33', (1, 0, 0, 1)), haus_de(3, ('#cfae9a', '#bd9a86'), '#4a2a1c', (1, 1, 0, 0)), haus_de(4, ('#c8ccd2', '#b2b7bf'), '#30353d', (0, 1, 1, 1))]; sn, sd = schneedach(5.4, 5.7, 8.4, 44, 1), schneedach(6.2, 5.9, 8.8, 40, 2)
    for i in range(4): y = (i - 1.5) * 5.42 * SK; kopie(NL[i], (-HG, y, .12), math.pi / 2, SK, 'haus'); kopie(sn, (-HG, y, .12), math.pi / 2, SK, 'sd')
    for i in range(4): y = (i - 1.5) * 5.42 * SK; o = kopie(DE[i], (HG, y, .12), -math.pi / 2, SK, 'haus'); o.scale[0] = SK * 5.42 / 6.2; o = kopie(sd, (HG, y, .12), -math.pi / 2, SK, 'sd'); o.scale[0] = SK * 5.42 / 6.2
    yv = -2 * 5.42 * SK; fw_ = uvmat('fenster_warm', 'fenster_c', .10, .10, 1.25); fw_.cycles.emission_sampling = 'NONE'; dk = matt_glas(M('fensterdunkel', '#0b1019', .06, coat=.4)); b = Bau('giebelfenster'); w_ = M('nl_weiss', '#e4e2da', .35, coat=.3); sg = M('nl_stein', '#a7a49a', .75)
    for q, L_ in ((-1, ((2.0, 1.05, 1.0, 1.35, 1), (4.3, 1.05, 1.0, 1.35, 0), (2.0, 3.15, 1.0, 1.25, 0), (4.3, 3.15, 1.0, 1.25, 1), (3.15, 5.15, .85, 1.0, 1))), (1, ((2.1, 1.05, 1.0, 1.35, 0), (4.4, 1.05, 1.0, 1.35, 1), (2.1, 3.25, 1.0, 1.25, 1), (4.4, 3.25, 1.0, 1.25, 0), (3.25, 5.15, .85, 1.0, 1)))):
        for x_, z_, B_, H_, an in L_:
            xm = q * (HG + x_); b.box((B_ + .22, .10, .10), (xm, yv - .08, z_ - .03), sg, .02); b.box((B_ + .16, .22, .09), (xm, yv - .10, z_ + .06), sm, .04)
            for k_ in (-1, 0, 1): b.box((.075, .07, H_), (xm + k_ * (B_ / 2 - .03), yv - .05, z_ + H_ / 2), w_, .012)
            for k_ in (0, .62, 1): b.box((B_, .07, .075), (xm, yv - .05, z_ + k_ * H_), w_, .012)
            uvflaeche('gfenster', [(xm - B_ / 2, yv - .025, z_), (xm + B_ / 2, yv - .025, z_), (xm + B_ / 2, yv - .025, z_ + H_), (xm - B_ / 2, yv - .025, z_ + H_)], fw_ if an else dk, ((.1, .03), (.75, .03), (.75, .97), (.1, .97)))
    b.fertig()
    T1_, T2_, T3_ = tanne_netz(1), tanne_netz(2, 5.4, 2.5), tanne_netz(3, 8.6, 3.5)
    for x, y, m_, g in ((-10.6, -11.2, T2_, .62), (-12.6, -9.0, T1_, .62), (-13.4, -5.6, T2_, .7), (10.6, -11.2, T1_, .55), (12.6, -9.0, T2_, .72), (13.4, -5.6, T1_, .6), (7.6, 11.6, T3_, .85), (10.6, 9.8, T1_, .9), (13.4, 6.2, T2_, .9), (-7.6, 11.6, T1_, .9), (-10.6, 9.8, T3_, .8), (-13.4, 6.2, T2_, .9), (4.8, 13.9, T2_, .8), (-4.8, 13.9, T2_, .8), (13.9, .4, T2_, .8), (-13.9, .4, T1_, .7)): kopie(m_, (x, y, .25), x, g, 'tanne')
    la = laterne_netz(); sl, _ = schein_mat('laternenschein', '#ffcf94', .22, 3.0); KA = []
    for q in (-1, 1):
        for y_ in (-9.4, -2.4, 4.6, 11.6):
            kopie(la, (q * 3.62, y_, .12), -q * math.pi / 2, .72, 'laterne'); p = Vector((q * (3.62 - .92), y_, 4.22)); KA.append((karte('schein', sl), p)); l = bpy.data.lights.new('laterne', 'SPOT'); l.energy = 520; l.color = (1., .76, .48) if q > 0 else (.88, .92, 1.); l.spot_size = 2.5; l.spot_blend = .8; l.shadow_soft_size = .14; o = link(bpy.data.objects.new('laterne', l)); o.location = p - Vector((0, 0, .1))
    FN, FD = ('#ae1c28', '#f4f4f2', '#21468b'), ('#101012', '#d00d12', '#ffce00'); FL = [Flagge('fahne_nl', FN, (-6.6, -12.6, .2), 6.2, 2.4, 1.6), Flagge('fahne_de', FD, (4.9, -12.6, .2), 6.2, 2.4, 1.6), Flagge('fahne_nl2', FN, (-4.32, 2.1, .2), 4.3, 1.5, 1.0), Flagge('fahne_de2', FD, (2.72, 2.1, .2), 4.3, 1.5, 1.0)]
    for wer, x, y_, rz, lg in (('p6', -4.0, -3.4, 150, 'schaut'), ('k1', -3.75, -2.8, 150, 'schaut'), ('p1', -4.2, .6, 150, 'schaut'), ('p0', -3.9, 4.4, 160, 'schaut'), ('p3', -4.1, 7.6, 160, 'schaut'), ('p7', 4.0, -3.2, 200, 'arme'), ('k0', 3.75, -2.6, 200, 'schaut'), ('p5', 4.25, -2.2, 215, 'schaut'), ('p2', 3.9, .8, 200, 'schaut'), ('p9', 4.2, 4.2, 205, 'arme'), ('p8', 3.9, 7.4, 200, 'schaut')): mensch(wer, lg, (x, y_, .2), math.radians(rz), .86)
    # ---- Figur mit Riesenböller
    TR = Traeger('p4', 3.2, .86); TR.o.rotation_euler = (0, 0, -math.pi / 2); BS = .86 * 6.0; bo = Boeller(s=BS, y0_=19, hl=61, schnur=.030, tag=1.02); bo.schnur.parent = None; bo.schnur.scale = (BS,) * 3
    dt = 1 / 500; TT = -1. + np.arange(int(9 / dt)) * dt; s5v = lambda a, b: (lambda x: x ** 3 * (x * (x * 6 - 15) + 10))(np.clip((TT - a) / (b - a), 0, 1)); V0 = 1.23 / 1.0; vt = V0 * (1 - s5v(1.08, 1.62)); XK = -.03 - np.cumsum(vt) * dt; XK += -.03 - XK[int((T_AUF + 1.) / dt)]; WEG = np.cumsum(vt) * dt; WEG -= WEG[int((T_AUF + 1.) / dt)]; GEH = 1 - s5v(1.25, 1.75)
    a_ = np.gradient(np.gradient(XK, dt), dt); PE = np.zeros(len(TT)); TH = np.zeros(len(TT)); p = v = 0.; th, om = .06, 0.
    for i, t_ in enumerate(TT):
        v += (-(9.81 / .62) * math.sin(p) - a_[i] * .5 / .62 - 1.6 * v + 5.5 * math.sin(2 * math.pi * (t_ - .2) / .5) * GEH[i] * .55) * dt; p += v * dt; PE[i] = p; z_ = 0. if t_ < T_AUF - .04 else math.pi; om += (58. * (z_ - th) - 6.6 * om) * dt; th += om * dt; TH[i] = th + .05 * math.sin(1.7 * t_)
    W_ = lambda A, t: float(np.interp(t, TT, A))
    # ---- Kugel, Sockel, Schild, Tisch
    bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=RK, location=(0, 0, ZK)); ku = bpy.context.object; ku.name = 'kugel'; bpy.ops.object.shade_smooth(); ku.data.materials.append(glas_mat()); ku.visible_shadow = False; nachthimmel()
    b = Bau('sockel'); nuss = holz('nuss', '#7a4a2c', '#4a2a17', (.10, .10, 1.6), .30, .7, .06); me_ = M('messing2', '#c79a4e', .22, metal=1.); b.dreh([(0, -1.2), (RB + .1, -1.2), (RB + .25, -.55), (RB + .9, -.35), (RB + 1.45, -.75), (RB + 1.55, -1.5)], (0, 0, 0), me_, 200); b.dreh([(RB + 1.5, -1.45), (RB + 2.0, -1.7), (RB + 2.25, -2.6), (RB + 1.75, -3.6), (RB + 1.9, -4.2), (RB + 3.3, -8.6), (RB + 4.1, -9.4), (RB + 4.35, -10.4), (RB + 4.15, -11.6), (RB + 3.9, ZT), (0, ZT)], (0, 0, 0), nuss, 200); b.fertig()
    PB, PH = 19.0, 3.55; r_ = RB + 2.62; yk = -math.sqrt(r_ ** 2) - .55; sc_ = schild('schild', PB, PH, 'NEDERLAND', 'DEUTSCHLAND'); uvflaeche('schild', [(-PB / 2, yk - .05, -6.55 - PH / 2), (PB / 2, yk - .05, -6.55 - PH / 2), (PB / 2, yk + .85, -6.55 + PH / 2), (-PB / 2, yk + .85, -6.55 + PH / 2)], sc_); sc_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.; b = Bau('schildkante'); X0 = b.X; nq = math.atan2(.9, PH); b.X = Matrix.Translation((0, yk + .40, -6.55)) @ Matrix.Rotation(-nq, 4, 'X'); b.box((PB + .36, .30, PH + .36), (0, .17, 0), M('messing2', '#c79a4e', .22, metal=1.), .10); [b.dreh([(0, .10), (.16, .08), (.24, 0)], (x_, .0, 0), M('messing2', '#c79a4e', .22, metal=1.), 20, (0, -1, 0)) for x_ in (-PB / 2 + .42, PB / 2 - .42)]; b.X = X0; b.fertig()
    flaeche('tisch', -400, 400, -160, 150, ZT, holz('tisch', '#e6d5bb', '#cdb592', (.012, .16, .16), .34, .35, .05))
    b = Bau('schneerand'); b.dreh([(RB - 2.0, -.30), (RB - 1.55, .02), (RB - 1.1, .16), (RB - .75, .06), (RB - .62, -.35), (RB - .62, -1.15)], (0, 0, 0), sm, 200); b.fertig()
    # ---- Fenster im Hintergrund, Reste der Feier
    fb = print_mat('landschaft', np.clip(fensterbild(), 0, 1), .9, 0., 0., 1.12, 9); fb.cycles.emission_sampling = 'NONE'; o = uvflaeche('landschaft', [(-190, 330, -70), (190, 330, -70), (190, 330, 330), (-190, 330, 330)], fb); o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    b = Bau('fensterrahmen'); wr = mat('fensterweiss', '#f4f2ee', .5); [b.box((10, 9.4, 420), (x_, 168, 120), wr, 1.2) for x_ in (-96, 0, 96)]; [b.box((300, 7.4, 8), (0, 168, z_), wr, 1.) for z_ in (22, 118)]; b.box((320, 44, 6), (0, 172, ZT + 3), wr, 1.); b.fertig()
    r = rng(21); FA = ('#e4572e', '#f3b61f', '#2e86ab', '#f28ca0', '#5fb49c', '#ffffff'); b = Bau('konfetti')
    for i in range(170):
        a, d_ = r.uniform(0, 2 * math.pi), r.uniform(25.5, 78); x_, y_ = d_ * math.cos(a), d_ * math.sin(a)
        if y_ < -46: continue
        X0 = b.X; b.X = Matrix.Translation((x_, y_, ZT + .16)) @ Euler((r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(0, 6))).to_matrix().to_4x4(); b.dreh([(0, 0), (.62, 0), (.62, .07), (0, .07)], (0, 0, 0), mat_('konfetti' + str(i % 6), FA[i % 6]), 14); b.X = X0
    b.fertig()
    for i, (x_, y_, rz, c_) in enumerate(((-21, -25, .4, FA[1]), (24, -21, -.5, FA[2]), (30, 26, .9, FA[3]), (-33, 20, 2.2, FA[4]))):          # Luftschlangen
        q = np.linspace(0, 1, 260); a = q * 2 * math.pi * 6.5; P = np.stack([(q - .5) * 21 + 1.5 * np.cos(a), 2.1 * np.sin(a) * (1 - .3 * q), 2.05 + 1.95 * np.cos(a + 1.2)], 1); V, F = [], []
        for j, p_ in enumerate(P): V += [tuple(p_ + (-.42, 0, 0)), tuple(p_ + (.42, 0, 0))]
        F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(P) - 1)]; o = meshob('luftschlange', V, F, [[(0, 0)] * 4] * len(F), [0] * len(F), [mat_('papier' + str(i), c_)], True); o.location = (x_, y_, ZT); o.rotation_euler = (0, 0, rz)
    b = Bau('korken'); b.dreh([(0, 0), (2.7, 0), (2.8, .3), (2.55, 3.6), (3.5, 4.6), (3.6, 6.2), (2.6, 7.3), (0, 7.5)], (17.5, -30.5, ZT + 3.0), mat('kork', '#c89a68', .85, noise=.35, nscale=1.4, bump=.5, bscale=3), 40, (.86, .5, .10)); b.fertig()
    # ---- Licht: Zimmer hell und weich, in der Kugel bleibt es Nacht (die Hülle hält das Tageslicht draußen)
    def sonne(nme, en, col, ri, wi): l = bpy.data.lights.new(nme, 'SUN'); l.energy = en; l.color = col; l.angle = wi; o = link(bpy.data.objects.new(nme, l)); o.rotation_euler = Vector(ri).to_track_quat('-Z', 'Y').to_euler(); return o
    sonne('morgen', 2.6, (1., .87, .70), (.62, -.60, -.50), .10); sonne('zimmer', .55, (.80, .88, 1.), (-.35, .62, -.70), .8)
    em = bpy.data.materials.new('fensterspiegel'); em.use_nodes = True; nt = em.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value = (.92, .96, 1., 1); e_.inputs[1].default_value = 15.; nt.links.new(e_.outputs[0], o_.inputs[0]); em.cycles.emission_sampling = 'NONE'
    r_f = Vector((-.76, .10, .64)).normalized(); u_f = r_f.cross(Vector((0, 0, 1))).normalized(); w_f = u_f.cross(r_f); m_f = Vector((0, 0, ZK)) + r_f * 118          # Fensterkreuz spiegelt sich links oben im Glas
    for i in range(2):
        for j in range(2):
            p_ = lambda a_, b_: tuple(m_f + u_f * ((i - .5) * 21 + a_ * 9.2) + w_f * ((j - .5) * 27 + b_ * 12.2)); o = uvflaeche('fenster', [p_(-1, -1), p_(1, -1), p_(1, 1), p_(-1, 1)], em); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    def innen(nme, p, z, gr_, en, col): l = bpy.data.lights.new(nme, 'AREA'); l.size = gr_; l.energy = en; l.color = col; o = link(bpy.data.objects.new(nme, l)); o.location = p; o.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); return o
    innen('mond', (-7, -5, 21), (0, 0, 0), 5., 2600, (.55, .70, 1.)); innen('mond2', (3, -15.5, 11), (0, 0, 2), 4., 1100, (.62, .75, 1.)); GF = innen('figurlicht', (-1.6, -10.6, 3.4), (0, YF, 1.1), 1.2, 60, (1., .90, .78))
    WA, GL = (0., 1), ((0, 0, ZK), RK - .75); G = dict(glas=GL)
    S = [Schuss('a', (2.4, 9, .2), (4.3, 9.6, 12.6), -.34, 4.7, 200, '#ff8a2a', '#ffe7b0', steig=0, licht=9000, st=6., r=.022, **G), Schuss('b', (2.2, 8, .2), (7.6, 8.6, 13.4), .62, 4.2, 130, '#2f8bff', '#cfeaff', seed=4, licht=6500, st=6., r=.021, **G), Schuss('c', (2.5, 7, .2), (4.4, 7.5, 9.8), 1.30, 3.7, 130, '#ff1f4b', '#ffb03a', seed=9, licht=6000, st=5., r=.020, **G), Schuss('d', (2.0, 5, .2), (5.0, 5.5, 14.6), 2.62, 4.9, 170, '#ffb04a', '#fff1d0', seed=12, licht=9000, st=4.6, r=.023, **G), Schuss('e', (2.6, 5, .2), (8.4, 4.5, 13.0), 3.45, 4.2, 140, '#ff3b2f', '#fff1d0', seed=21, licht=6500, st=5., r=.022, **G), Schuss('f', (2.3, 4, .2), (4.8, 4.5, 15.0), 4.2, 5.0, 180, '#ffd27a', '#7fd0ff', seed=31, licht=9000, st=4.6, r=.023, **G), Schuss('g', (2.1, 4, .2), (7.6, 4., 14.2), 5.05, 4.6, 160, '#ff7a1f', '#ffe7b0', seed=37, licht=8000, st=4.8, r=.023, **G), Schuss('h', (2.1, 4, .2), (4.8, 4.5, 14.4), 5.85, 4.8, 180, '#2f8bff', '#fff1d0', seed=41, licht=8000, st=4.8, r=.023, **G)]
    for x in S: x.lampe.id_data.shadow_soft_size = 1.2
    for o_ in bpy.data.objects:
        if o_.type == 'LIGHT': o_.visible_glossy = o_.visible_transmission = o_.visible_camera = False
    FK = Flocken()
    def pose(t):
        e = s5(T0, T1, t); k = cl((t - T1) / 4., 0, 2); xk = W_(XK, t); F0 = Vector((lerp(.66, -.46, s5(-.45, 1.75, t)), YF, 1.42)); A0 = Vector((0, 0, 3.4)); A = F0.lerp(A0, float(ss(0, .75, e)))
        d = 2.95 * (135. / 2.95) ** (e ** .92) * (1 - .045 * k) if e > 0 else 2.95; el = math.radians(lerp(-3.5, 18.5, float(ss(.0, .85, e))) - 1.6 * k); az = math.radians(lerp(3.0, -3.6, e) + 4.5 * float(ss(0, 1.15, k)) - 1.5 * t * (1 - e)); po = A + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d; zi = A + Vector((0, 0, lerp(.42, -.95, e))); look(cam, po, zi)
        cam.data.lens = 260 * (500 / 260) ** e; cam.data.dof.focus_distance = max(.5, d - 9. * e); cam.data.dof.aperture_fstop = 11. * (.23 / 11.) ** e
        for o, p in KA: zur_kamera(o, p, cam, .9)
        i_ = W_(WEG, t); z_ = Vector((xk, YF, .02)); TR.o.location = z_; bo.wurzel.rotation_euler = (0, math.radians(-90 + 1.6 * math.sin(2 * math.pi * i_ / .615)), 0); hz = .012 * math.cos(2 * math.pi * i_ / .3075) * W_(GEH, t); bo.wurzel.location = z_ + Vector((-.09, .235 * .86, 1.575 * .86 + hz)); an = bo.wurzel.location + Vector((-(LBO / 2 - .0072) * BS, -.012, -(RBO + .0012) * BS)); bo.schnur.location = an; bo.schnur.rotation_euler = (0, -W_(PE, t), 0); bo.dreh.rotation_euler = (0, 0, W_(TH, t)); GF.data.energy = 60 * (1 - .4 * e)
    def netz(t):
        e = s5(T0, T1, t); q_ = lerp(.40, 1.05, float(ss(0, .8, e)))
        for x in S:
            for f_ in x.F: f_.skal = q_
            x.setze(t, cam)
        [f.setze(t) for f in FL]; FK.setze(t, cam.location); TR.stell((W_(WEG, t) / (1.43 * .86) * 8 + PH0) % 8, W_(GEH, t))
    pose.netz = netz; pose.mov = [cam, TR.o, bo.wurzel, bo.schnur, bo.dreh] + [o for o, p in KA]; pose.vals = [(cam.data, 'lens'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop'), (GF.data, 'energy')]; pose.cam = cam; return pose
PH0 = 1.
def mat_(name, c): return bpy.data.materials.get(name) or mat(name, c, .55)
