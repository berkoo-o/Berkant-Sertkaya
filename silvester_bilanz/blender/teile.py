"""Gegenstände der Silvester-Bilanz: Straße im Morgennebel, Böller mit Umfärbung, Papierreste, Löschfahrzeug, Handschellen, Grablichter, Kinderhandschuhe"""
from sa_teile import *
from bo_teile import Boeller, RBO, LBO
from g_teile import _map, _rau, _bump, _mal, _misch, _z, _bereich, _tex
import hand_teile as H_
from plan import P
SK, AB = 1.28, .335; D_ = 2 * RBO * SK
def asphalt_morgen():
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1, 1)); k = _rau(nt, o, 75, 4, .36, .66); k2 = _rau(nt, o, 210, 2, .45, .70)
        # Pfützen und Flecken wiederholen sich nach P Metern: Die y-Achse läuft auf einem Kreis
        g_ = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(g_.outputs['Position'], sp.inputs[0]); W = []
        for fn in ('SINE', 'COSINE'): a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = TAU / P; L.new(sp.outputs[1], a.inputs[0]); q = nt.nodes.new('ShaderNodeMath'); q.operation = fn; L.new(a.outputs[0], q.inputs[0]); r = nt.nodes.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = P / TAU * .5; L.new(q.outputs[0], r.inputs[0]); W.append(r.outputs[0])
        c_ = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(sp.outputs[0], c_.inputs[0]); L.new(W[0], c_.inputs[1]); L.new(W[1], c_.inputs[2])
        pf = _rau(nt, c_.outputs[0], 1.15, 5, .53, .64); g = _rau(nt, c_.outputs[0], .8, 5, .3, .7)
        c = _misch(nt, k, '#3a3c40', '#6b6c6e'); c = _misch(nt, k2, c, '#8b8a86'); c = _misch(nt, pf, c, '#232528'); L.new(_mal(nt, c, _bereich(nt, g, 0, 1, .80, 1.12)), b.inputs['Base Color']); L.new(_bereich(nt, pf, 0, 1, .80, .10), b.inputs['Roughness']); L.new(_bump(nt, k, .55, .004), b.inputs['Normal'])
    return G_('morgenasphalt', f)
def boeller_netz():
    """abgebrannter Böller als ein Netz; die rote Farbe des Wickels lässt sich je Objekt umfärben: object.color = (r, g, b, Anteil)"""
    bo = Boeller(s=1., anhaenger=False); T = [o for o in bo.wurzel.children if not o.name.startswith('lunte')]; LU = [o for o in bo.wurzel.children if o.name.startswith('lunte')]
    for o in list(bo.wurzel.children): o.parent = None
    LN = zusammen('lunte_netz', LU[0], LU[1:]) if len(LU) > 1 else LU[0].data
    m = bpy.data.materials['wickel']; nt = m.node_tree; L = nt.links; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); q = b.inputs['Base Color'].links[0].from_socket; sc = nt.nodes.new('ShaderNodeSeparateColor'); L.new(q, sc.inputs[0]); d = nt.nodes.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; L.new(sc.outputs[0], d.inputs[0]); L.new(sc.outputs[1], d.inputs[1]); ma = _bereich(nt, d.outputs[0], .33, .45)
    oi = nt.nodes.new('ShaderNodeObjectInfo'); f = nt.nodes.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; L.new(ma, f.inputs[0]); L.new(oi.outputs['Alpha'], f.inputs[1]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(f.outputs[0], mx.inputs[0]); L.new(q, mx.inputs[6]); L.new(oi.outputs['Color'], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
    return zusammen('boeller_netz', T[0], T[1:]), LN
def lage_q(yaw, spin): return (Euler((0, 0, yaw)).to_quaternion() @ Euler((0, math.pi / 2, 0)).to_quaternion() @ Euler((0, 0, spin)).to_quaternion())
def liegt(me, loc, yaw=0., spin=0., s=SK, name='b'):
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = lage_q(yaw, spin); o.scale = (s,) * 3; o.color = (0, 0, 0, 0); return o
def fetzen(name, X, Y, seed):
    """Papierfetzen an den Orten (X, Y): kleine gebogene Stücke, rot und hell, liegen auf dem Boden"""
    r = rng(seed); M_ = [M('fetz_rot', '#b3141c', .8), M('fetz_rot2', '#8c1016', .85), M('fetz_hell', '#d9cba6', .85), M('fetz_grau', '#8d8578', .9)]; n = len(X); a = r.uniform(0, TAU, n); l, b_, bg = r.uniform(.006, .026, n), r.uniform(.004, .013, n), r.uniform(0, .010, n); V = []
    for i in range(4):
        u = i / 3 - .5
        for v in (-.5, .5): dx, dy = u * l, v * b_ * (1 - .35 * abs(u) * r.uniform(0, 2, n)); V.append(np.stack([X + dx * np.cos(a) - dy * np.sin(a), Y + dx * np.sin(a) + dy * np.cos(a), .0016 + bg * 4 * u * u + r.uniform(0, .0012, n)], 1))
    V = np.stack(V, 1).reshape(-1, 3); k = np.arange(n)[:, None] * 8; F = np.stack([np.concatenate([k + 2 * i, k + 2 * i + 2, k + 2 * i + 3, k + 2 * i + 1], 1) for i in range(3)], 1).reshape(-1, 4); I = np.repeat(r.choice(4, n, p=[.50, .22, .18, .10]), 3)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); [me.materials.append(m) for m in M_]; me.polygons.foreach_set('material_index', I.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); return me
def rakete(b, p, a, l=.42, farbe=0):
    st = M('stab', '#b08d5c', .8); c = [M('rak_blau', '#274a86', .6), M('rak_gold', '#a8822f', .5, metal=.3), M('rak_gruen', '#2b6a45', .6), M('rak_rot', '#c4121b', .5)][farbe]; d = np.array([math.cos(a), math.sin(a), 0]); p = np.array(p, float); b.zyl(p, p + d * l, .0028, st, 8); q = p + d * l * .74 + np.array([-d[1], d[0], 0]) * .013 + np.array([0, 0, .008]); b.zyl(q, q + d * .095, .0115, c, 18); b.zyl(q + d * .095, q + d * .105, .0118, M('russ', '#1a1817', .9), 18); b.zyl(q - d * .004, q, .0100, M('russ', '#1a1817', .9), 18)
FL = [(0, 0), (.040, .002), (.043, .02), (.043, .17), (.034, .215), (.017, .25), (.0145, .30), (.018, .302), (.018, .315), (.012, .316)]
def loeschwagen():
    """Löschfahrzeug von vorn, Front nach −Y, Räder auf z = 0; ohne Wappen und Ortsnamen. Rückgabe (Netz, Blaulichtnetze links und rechts)"""
    b = Bau('loeschwagen'); ro = M('fw_rot', '#c01218', .28, coat=.8); we = M('fw_weiss', '#e9e9e6', .35, coat=.5); dk = M('fw_dunkel', '#14161a', .5); gl = M('fw_glas', '#0b1218', .05, coat=.6); al = M('fw_alu', '#a9aeb2', .35, metal=.8); ge = M('fw_gelb', '#d6df2a', .4, emit=.12); gu = M('fw_reifen', '#131315', .85)
    b.prisma([(0., .55), (-.06, 1.15), (.02, 1.45), (.22, 2.52), (.36, 2.70), (2.35, 2.78), (2.35, .55)], -1.20, 1.20, ro, 'x'); b.box((2.44, 5.3, 2.25), (0, 5.05, 1.82), ro, .03); b.box((2.30, 7.2, .22), (0, 3.9, .62), dk, .02)          # Kabine, Aufbau, Rahmen
    b.flach([(-1.06, -.012, 1.50), (1.06, -.012, 1.50), (.98, .178, 2.42), (-.98, .178, 2.42)], gl)
    for x in (-.36, .40): b.zug([(x, -.03, 1.47), (x + .34, .07, 1.95)], .010, dk, 6)                                            # Scheibenwischer
    b.box((2.42, .22, .40), (0, -.10, .60), we, .05); b.box((1.5, .05, .30), (0, -.075, 1.08), dk, .03); [b.box((1.44, .02, .025), (0, -.105, z), al, .005) for z in (1.00, 1.08, 1.16)]; b.box((2.40, .02, .09), (0, -.218, .60), ge, .002)
    for q in (-1, 1):
        b.box((.34, .05, .20), (q * .94, -.075, 1.02), dk, .03); b.zyl((q * .94, -.11, 1.02), (q * .94, -.095, 1.02), .078, M('fw_lampe', '#fff6e0', .2, emit=14.), 24); b.box((.05, .18, .46), (q * 1.36, .22, 1.95), dk, .03); b.zug([(q * 1.19, .2, 2.2), (q * 1.36, .22, 2.19)], .014, dk, 6)
        b.box((.012, 4.6, 1.45), (q * 1.222, 5.05, 2.02), al, .004); [b.box((.016, 4.56, .008), (q * 1.226, 5.05, 1.36 + .075 * i), dk, 0) for i in range(18)]; b.box((.012, 7.2, .10), (q * 1.221, 3.9, 1.18), ge, .002); b.box((.015, 1.05, .62), (q * 1.20, 1.15, 2.08), gl, .03); [b.box((.02, .05, 1.5), (q * 1.226, 5.05 + d, 2.02), ro, .004) for d in (-2.3, -.77, .77, 2.3)]
        for y in (1.05, 5.9): b.zyl((q * .88, y, .50), (q * 1.20, y, .50), .50, gu, 40); b.zyl((q * 1.20, y, .50), (q * 1.212, y, .50), .30, al, 32); b.zyl((q * 1.212, y, .50), (q * 1.235, y, .50), .10, dk, 20)
    b.box((1.9, .34, .07), (0, .85, 2.81), dk, .02)
    for x in (-.42, .42): b.zug([(x, 2.3, 3.02), (x, 7.4, 3.02)], .028, al, 8)
    [b.zug([(-.42, 2.5 + .32 * i, 3.02), (.42, 2.5 + .32 * i, 3.02)], .016, al, 6) for i in range(15)]; o = b.fertig(); T = []
    for s_, z, g, y in (('FEUERWEHR', 1.315, .205, -.062), ('112', .605, .12, -.235)): t = text3d(s_, g, M('fw_schrift', '#f4f4f1', .4) if s_ != '112' else ro, .002, 0, IT8); t.location = (0, y - .01, z); T.append(t)
    for t in T: bpy.context.view_layer.objects.active = t
    A = [x for x in T]; W = []
    for t in A:
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); x = link(bpy.data.objects.new('t', me)); x.matrix_world = t.matrix_basis.copy(); bpy.data.objects.remove(t); W.append(x)
    bpy.context.view_layer.update(); NW = zusammen('loeschwagen', o, W); LI = []
    for q in (-1, 1): b = Bau('blaulicht'); b.box((.62, .26, .15), (q * .58, .85, 2.92), leucht('blau%d' % (q > 0), '#2f6bff', 30.), .05); LI.append(b.netz())
    return NW, LI
def handschellen():
    """ein Paar Handschellen, flach auf dem Boden, Länge entlang Y, Ursprung am Boden"""
    b = Bau('schellen'); st = M('schellenstahl', '#b9bec3', .24, metal=1.); z = .008
    for q in (-1, 1):
        c = (0, q * .078); Pk = [(c[0] + .043 * math.cos(a), c[1] + .043 * math.sin(a), z) for a in np.linspace(0, TAU, 40, endpoint=False)]; b.zug(Pk, .0058, st, 8, True); b.box((.046, .030, .013), (0, q * .037, z), st, .004); b.box((.020, .020, .010), (.030, q * .050, z), st, .003); b.zyl((0, q * .037, z + .006), (0, q * .037, z + .0075), .006, M('schloss', '#3a3d40', .5, metal=.6), 12)
    for i in range(3): y = (i - 1) * .0135; b.zug([(.0052 * math.cos(a) * (1 if i % 2 == 0 else .3), y + .0105 * math.sin(a), z + .0052 * math.cos(a) * (0 if i % 2 == 0 else 1)) for a in np.linspace(0, TAU, 14, endpoint=False)], .0019, st, 6, True)
    return b.netz()
def grablicht(k=0):
    """rotes Grablicht mit goldenem Deckel; Rückgabe (Netz, Flammennetz)"""
    b = Bau('grablicht'); g = bpy.data.materials.new('rotglas%d' % k); nt, q = nodes(g); q.inputs['Base Color'].default_value = srgb('#b00d16'); q.inputs['Roughness'].default_value = .14; q.inputs['Coat Weight'].default_value = .8; q.inputs['Emission Color'].default_value = srgb('#ff1408'); sz = nt.nodes.new('ShaderNodeSeparateXYZ'); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], sz.inputs[0]); w = nt.nodes.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.name = 'glut'; w.inputs[1].default_value = 1.; r = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.; mr.inputs[2].default_value = .19; nt.links.new(sz.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; r.color_ramp.interpolation = 'EASE'; e[0].position, e[0].color = 0., (.10, .10, .10, 1); e[1].position, e[1].color = 1., (.16, .16, .16, 1); x = e.new(.50); x.color = (1., 1., 1., 1); nt.links.new(r.outputs[0], w.inputs[0]); nt.links.new(w.outputs[0], q.inputs['Emission Strength']); g.cycles.emission_sampling = 'NONE'
    go = M('lichtgold', '#b98c3a', .30, metal=1.); b.dreh([(0, 0), (.040, 0), (.043, .004), (.046, .05), (.046, .13), (.043, .165), (.038, .185)], (0, 0, 0), g, 48); b.dreh([(.041, .180), (.047, .184), (.047, .196), (.038, .204), (.030, .222), (.012, .232), (.012, .240), (0, .242)], (0, 0, 0), go, 48); b.dreh([(.041, 0), (.049, .001), (.049, .010), (.044, .013)], (0, 0, 0), go, 48)
    return b.netz(), g
def handschuh(name, c, c2, c3, c4, kind=.74, seed=1, brand=.088):
    """Kinderhandschuh, leer, mit Brandspuren an der Innenseite; Griffmitte im Ursprung, Achse des Griffs = Z"""
    e = H_.hand(); 
    for o in list(e.children):
        if o.name.startswith('aermel'): bpy.data.objects.remove(o)
    hs, bu = [next(o for o in e.children if o.name.startswith(n)) for n in ('handschuh', 'buendchen')]; m1 = H_.strick_mat('strick_' + name, c, c2, .8); m2 = H_.strick_mat('strickb_' + name, c3, c4, .8)
    for m in (m1, m2):
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); q = b.inputs['Base Color'].links[0].from_socket; tc = nt.nodes.new('ShaderNodeTexCoord'); vl = nt.nodes.new('ShaderNodeVectorMath'); vl.operation = 'LENGTH'; sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = (1, 1, .75); nt.links.new(tc.outputs['Object'], sc.inputs[0]); nt.links.new(sc.outputs[0], vl.inputs[0])
        no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 60; no.inputs['Detail'].default_value = 6; nt.links.new(tc.outputs['Object'], no.inputs['Vector']); a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .050; nt.links.new(no.outputs[0], a.inputs[0]); nt.links.new(vl.outputs['Value'], a.inputs[2]); ru = _bereich(nt, a.outputs[0], brand, brand - .028); nt.links.new(_misch(nt, ru, q, '#0e0c0b'), b.inputs['Base Color'])
    hs.data = hs.data.copy(); hs.data.materials.clear(); hs.data.materials.append(m1); bu.data.materials.clear(); bu.data.materials.append(m2)
    d = Vector(H_.DA); b = Bau('handschuhloch'); w = np.array(H_.WR); b.zyl(w + H_.DA * .020, w + H_.DA * .034, .0285, M('loch', '#050505', 1.), 40); parent(b.fertig(), e); e.scale = (kind,) * 3; return e
def nebel(mats, D0=25., ab=5.2):
    """Morgennebel nach Entfernung in allen Materialien: unten warm und dicht, oben dünner und kühler"""
    for mt in mats:
        if not mt.use_nodes: continue
        nt = mt.node_tree; N, L = nt.nodes, nt.links; o = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
        if o is None or not o.inputs[0].links: continue
        def R(op, a, b=None):
            n = N.new('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b)):
                if v is None: continue
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: L.new(v, n.inputs[i])
            return n.outputs[0]
        q = o.inputs[0].links[0].from_socket; cd = N.new('ShaderNodeCameraData'); g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); ho = _bereich(nt, s.outputs[2], 1., 9., 1., .62); w = R('MULTIPLY', R('MAXIMUM', R('SUBTRACT', cd.outputs['View Distance'], ab), 0.), ho); f = R('SUBTRACT', 1., R('EXPONENT', R('DIVIDE', w, -D0))); lp = N.new('ShaderNodeLightPath'); f = R('MULTIPLY', f, lp.outputs['Is Camera Ray'])
        em = N.new('ShaderNodeEmission'); L.new(_misch(nt, _bereich(nt, s.outputs[2], .5, 9.), '#e9c8a6', '#b8aab0'), em.inputs[0]); mx = N.new('ShaderNodeMixShader'); L.new(f, mx.inputs[0]); L.new(q, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); mt.cycles.emission_sampling = 'NONE' if mt.cycles.emission_sampling == 'AUTO' else mt.cycles.emission_sampling
