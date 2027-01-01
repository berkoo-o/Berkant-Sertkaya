"""Stil 3 „Aus dem All“ mit Riesenböller: Er steht wie eine Spielfigur neben der leuchtenden Grenze, hüpft auf „Schritt“ hinüber, und der Anhänger klappt auf die Strafe um."""
from SC import *
from bo_teile import Boeller, RBO, LBO
T_AUF, T_AB = .95, .20; SBO = 82.; GI = math.radians(-13.5); FW, RE_ = Vector((-math.sin(GI), math.cos(GI), 0)), Vector((math.cos(GI), math.sin(GI), 0)); O_ = Vector((-2.6, 0, 0))      # vorwärts, rechts im Bild
R0, R1, HU = 4.7, -2.9, 4.4               # Standplatz rechts und links der Grenze, Sprunghöhe (1 Einheit = 10 km)
def ringmat():
    """Stoßring beim Aufsetzen, rein additiv"""
    m = bpy.data.materials.new('stossring'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
    def ma(op, a, b=0., c=0.):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n
    r = N.new('ShaderNodeValue'); r.name = 'radius'; st = N.new('ShaderNodeValue'); st.name = 'staerke'; d = ma('SUBTRACT', ln.outputs['Value'], r.outputs[0]); q = ma('DIVIDE', d.outputs[0], ma('MULTIPLY_ADD', r.outputs[0], .10, .16).outputs[0]); g = ma('EXPONENT', ma('MULTIPLY', ma('MULTIPLY', q.outputs[0], q.outputs[0]).outputs[0], -1.).outputs[0]); inn = N.new('ShaderNodeMapRange'); L.new(ma('DIVIDE', ln.outputs['Value'], r.outputs[0]).outputs[0], inn.inputs[0]); inn.inputs[1].default_value = .1; inn.inputs[2].default_value = 1.; inn.inputs[3].default_value = 0.; inn.inputs[4].default_value = .16; kl = ma('LESS_THAN', ln.outputs['Value'], r.outputs[0]); s_ = ma('ADD', g.outputs[0], ma('MULTIPLY', inn.outputs[0], kl.outputs[0]).outputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = srgb('#ff4a38'); L.new(ma('MULTIPLY', s_.outputs[0], st.outputs[0]).outputs[0], em.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); o = N.new('ShaderNodeOutputMaterial'); L.new(a.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def schattenmat():
    m = bpy.data.materials.new('standschatten'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0]); r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHERSTEP'; L.new(ln.outputs['Value'], r.inputs[0]); r.inputs[1].default_value = 1.; r.inputs[2].default_value = .34; r.inputs[4].default_value = .92; r.name = 'deckung'; d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.004, .005, .008, 1); t = N.new('ShaderNodeBsdfTransparent'); mi = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], mi.inputs[0]); L.new(t.outputs[0], mi.inputs[1]); L.new(d.outputs[0], mi.inputs[2]); o = N.new('ShaderNodeOutputMaterial'); L.new(mi.outputs[0], o.inputs[0]); return m
def scheibe(name, m, n=96): a = np.linspace(0, 2 * math.pi, n, endpoint=False); o = meshob(name, [(math.cos(x), math.sin(x), 0) for x in a], [tuple(range(n))], [[(0, 0)] * n], [0], [m]); o.visible_shadow = False; return o
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.transparent_max_bounces = 64; s.view_settings.exposure = .25; world(color='#010204', strength=1.); cam = camera(33, 5.6); cam.data.clip_end = 2000; cam.data.clip_start = .1; cam.data.dof.use_dof = False
    e = erde_mat(); kugelstueck('erde', e, (LO0, LO1), (LA0, LA1)); kugelstueck('rest', mat('rest', '#04070d', .9), (-60, 70), (20, 88), -.35, (130, 90)); kugelstueck('luft', luft_mat(), (-60, 70), (20, 88), 3.5, (260, 220)); wo = wolken_mat(); wk = kugelstueck('wolken', wo, (LO0, LO1), (LA0, LA1), .32, (120, 130)); wk.visible_shadow = False; NL = e.node_tree.nodes['nl']; GR = e.node_tree.nodes['grenze']; j = [i for i in range(2) if not NL.inputs[i].is_linked][0]; jg = [i for i in range(2) if not GR.inputs[i].is_linked][0]
    l = bpy.data.lights.new('mond', 'SUN'); l.energy = .55; l.color = (.62, .76, 1.); l.angle = .01; o = link(bpy.data.objects.new('mond', l)); o.rotation_euler = Vector((.75, .45, -.55)).to_track_quat('-Z', 'Y').to_euler(); st = sterne(2100, 4, 1500., 3.0, -.235); st.location = (0, -20, 10); rf = lambda C: ((C - np.array(tuple(O_))) @ np.array(tuple(RE_)), (C - np.array(tuple(O_))) @ np.array(tuple(FW))); F, B = feuerwerke(2900, gross=1.12, aus=lambda C: (lambda r_, f_: (np.abs(r_ - R0) < 4.6) & (f_ > -17) & (f_ < 2.2))(*rf(C))); lz = wo.node_tree.nodes['zug'].inputs['Location']
    bo = Boeller(s=SBO, y0_=9, hl=52, schnur=.060, tag=.77); bo.schnur.parent = None; bo.schnur.scale = (SBO,) * 3; bo.wurzel.rotation_mode = 'QUATERNION'; bo.schnur.rotation_mode = 'QUATERNION'; ku = scheibe('standschatten', schattenmat()); rm = ringmat(); ri = scheibe('stossring', rm); rr, rs = rm.node_tree.nodes['radius'].outputs[0], rm.node_tree.nodes['staerke'].outputs[0]
    FL = []
    for name, fa, r_, k in (('fl_nl', ('#ae1c28', '#f4f4f2', '#21468b'), -12.5, 2.15), ('fl_de', ('#101012', '#d00d12', '#ffce00'), 5.6, 2.15)):
        vor = set(bpy.data.objects); f = Flagge(name, fa, (0, 0, 0), 7.2, 3.15, 2.05)
        for q in set(bpy.data.objects) - vor: q.location = O_ + RE_ * r_ + FW * 16.5 + Vector((0, 0, -.2)); q.rotation_euler = (0, 0, GI); q.scale = (k,) * 3
        FL.append((f, [q for q in set(bpy.data.objects) - vor]))
    # eigenes Licht nur für Böller und Fahnen: kühl von links, warmes Feuerwerkslicht von rechts hinten, weiche Aufhellung von vorn
    ko = bpy.data.collections.new('nur_objekte'); [ko.objects.link(q) for q in list(bo.wurzel.children_recursive) + list(bo.schnur.children_recursive) if q.type == 'MESH']; kf = bpy.data.collections.new('nur_fahnen'); [kf.objects.link(q) for _, x in FL for q in x if q.type == 'MESH']
    def lampe(nme, p, z, gr, en, col, kl): l = bpy.data.lights.new(nme, 'AREA'); l.size = gr; l.energy = en; l.color = col; o = link(bpy.data.objects.new(nme, l)); o.location = p; o.rotation_euler = (Vector(z) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.light_linking.receiver_collection = kl; o.visible_camera = False; return o
    M_ = O_ + Vector((0, 0, 6)); lampe('vorn', O_ + FW * -34 - RE_ * 9 + Vector((0, 0, 25)), M_, 16, 17000, (1., .95, .88), ko); lampe('links', O_ - RE_ * 26 + FW * 6 + Vector((0, 0, 17)), M_, 10, 11000, (.46, .66, 1.), ko); W1 = lampe('rechts', O_ + RE_ * 22 + FW * 13 + Vector((0, 0, 12)), M_, 9, 17000, (1., .60, .26), ko); lampe('fahnen', O_ + FW * -20 + Vector((0, 0, 30)), O_ + FW * 16 + Vector((0, 0, 9)), 18, 26000, (.94, .95, 1.), kf); W2 = lampe('fahnen2', O_ + RE_ * 20 + FW * 30 + Vector((0, 0, 9)), O_ + FW * 16 + Vector((0, 0, 9)), 9, 12000, (1., .62, .28), kf)
    # Bewegung vorab: Sprung, Nachwippen, Pendel, Umklappen
    L2, RB_ = LBO / 2 * SBO, RBO * SBO * .93
    def lage(t):
        """Fußpunkt (rechts, hoch), Neigung und Drehkante des Böllers"""
        if t < T_AB: u = cl((t + .18) / (T_AB + .18)); return R0, 0., math.radians(6.5) * math.sin(math.pi * u) * u, True
        if t < T_AUF: u = (t - T_AB) / (T_AUF - T_AB); q = u - .045 * math.sin(2 * math.pi * u); return lerp(R0, R1, q), 4 * HU * u * (1 - u), -math.radians(12.5) * math.sin(2 * math.pi * u) * (1 - .25 * u), False
        d = t - T_AUF; return R1, 0., -math.radians(7.2) * math.exp(-3.9 * d) * math.sin(2 * math.pi * 1.75 * d), True
    def boeller(t):
        r_, hz, ph, boden = lage(t); Q = Matrix.Rotation(GI, 3, 'Z') @ Matrix.Rotation(ph, 3, 'Y'); p = Vector((math.copysign(RB_, ph) if boden else 0., 0, 0)); z0 = -(r_ ** 2) / 2 / RE; C = O_ + RE_ * r_ + Vector((0, 0, hz + z0)) + Matrix.Rotation(GI, 3, 'Z') @ (p + Matrix.Rotation(ph, 3, 'Y') @ (Vector((0, 0, L2)) - p)); return C, Q, r_, hz
    AN = Vector((0, -RBO - .0022, LBO / 2 - .0072)) * SBO; dt = 1 / 500; TT = -1. + np.arange(int(9 / dt)) * dt; AP = []
    for t_ in TT: C, Q, r_, hz = boeller(t_); AP.append(C + Q @ AN)
    AP = np.array([tuple(x) for x in AP]); ar = np.gradient(np.gradient(AP @ np.array(tuple(RE_)), dt), dt); az_ = np.gradient(np.gradient(AP[:, 2], dt), dt); ar, az_ = np.clip(ar, -160, 160), np.clip(az_, -160, 160); GS = 8 * HU / (T_AUF - T_AB) ** 2; LP = (.060 + .054 * .8) * SBO; PE, TH = np.zeros(len(TT)), np.zeros(len(TT)); p = v = 0.; th, om = .05, 0.; T_UM = T_AB + .46 * (T_AUF - T_AB)
    for i, t_ in enumerate(TT):
        v += (-(max(GS + az_[i], .06 * GS) * math.sin(p) + .55 * ar[i] * math.cos(p)) / LP - 2.6 * v) * dt; p = cl(p + v * dt, -.60, .60); PE[i] = p; om += (62. * ((0. if t_ < T_UM else math.pi) - th) - 10.8 * om) * dt; th += om * dt; TH[i] = th + .045 * math.sin(1.7 * t_)
    W_ = lambda A, t: float(np.interp(t, TT, A))
    def pose(t):
        k = float(ss(.1, 7.4, t)); r_ = lage(t)[0]; kr = float(ss(.05, 1.7, t)); a = lerp(1.0, -.4, kr) + 3.2 * float(ss(1.4, 8.2, t)); p = O_ + RE_ * a + FW * lerp(-31., -29.6, k) + Vector((0, 0, lerp(17.8, 16.4, k))); look(cam, p, O_ + RE_ * (lerp(.75, -.35, kr) - .10 * a) + FW * 24. + Vector((0, 0, lerp(1.1, 1.3, k)))); lz.default_value = (.004 * t, .002 * t, .02 * t)
        C, Q, r_, hz = boeller(t); bo.wurzel.location = C; bo.wurzel.rotation_quaternion = Q.to_quaternion(); th = W_(TH, t); ch = math.asin(min(.62, .037 * math.sqrt(math.sin(th) ** 2 + .0016) / .060 * 1.12)); bo.schnur.location = C + Q @ AN; bo.schnur.rotation_quaternion = (Matrix.Rotation(GI, 3, 'Z') @ Matrix.Rotation(-W_(PE, t), 3, 'Y') @ Matrix.Rotation(-ch, 3, 'X')).to_quaternion(); bo.dreh.rotation_euler = (0, 0, th)
        ku.location = O_ + RE_ * r_ + Vector((0, 0, .36)); g = RBO * SBO * lerp(1.62, 2.6, cl(hz / HU)); ku.scale = (g, g, 1); d = max(0., t - T_AUF); ri.location = O_ + RE_ * R1 + Vector((0, 0, .40)); ri.scale = (1, 1, 1); rr.default_value = 1.2 + 12.5 * (1 - math.exp(-1.9 * d)); rs.default_value = 1.25 * math.exp(-2.4 * d) * float(t >= T_AUF); NL.inputs[j].default_value = .085 * float(ss(T_AUF, T_AUF + .12, t)) * (.42 + .58 * math.exp(-1.7 * d)); GR.inputs[jg].default_value = 1.5 + 2.2 * math.exp(-3. * d) * float(t >= T_AUF)
        fl = .82 + .12 * math.sin(9.1 * t) * math.sin(5.3 * t + 1) + .10 * math.sin(3.7 * t); W1.data.energy = 17000 * fl; W2.data.energy = 12000 * fl
    def netz(t): F.setze(t, cam); B.setze(t, cam); [f.setze(t * .8) for f, _ in FL]
    pose.netz = netz; pose.mov = [cam, bo.wurzel, bo.schnur, bo.dreh, ku, ri]; pose.vals = [(lz, 'default_value'), (rr, 'default_value'), (rs, 'default_value'), (NL.inputs[j], 'default_value'), (GR.inputs[jg], 'default_value'), (W1.data, 'energy'), (W2.data, 'energy')]; pose.cam = cam; return pose
