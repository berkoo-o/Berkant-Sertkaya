# Stil A „Lebenslinie“: eine Neonlinie schlägt wie ein Herz, wird flach, schlägt als Konto weiter und zeichnet Haus und Fernseher
from kzlib import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
DUR = 6.2; Z0 = .62
def beat(x, h=1.25): return [(x - .42, Z0), (x - .34, Z0 + .10), (x - .25, Z0), (x - .13, Z0), (x - .07, Z0 - .16), (x, Z0 + h), (x + .08, Z0 - .38), (x + .15, Z0), (x + .27, Z0), (x + .37, Z0 + .17), (x + .47, Z0)]
HX, TX = 7.0, 10.75
PTS = [(-9., Z0)] + beat(-3.2) + beat(-1.75) + beat(-.30) + beat(1.05) + [(3.4, Z0)] + beat(4.0, 1.45) + beat(5.25, 1.45) + [(HX - .78, Z0), (HX - .78, 1.62), (HX - 1.0, 1.62), (HX, 2.52), (HX + 1.0, 1.62), (HX + .78, 1.62), (HX + .78, Z0)] + beat(8.95, 1.1) + \
      [(TX - .92, Z0), (TX - .92, 1.98), (TX + .92, 1.98), (TX + .92, Z0)] + beat(12.6, 1.45) + beat(13.9, 1.45) + [(22., Z0)]
def path():
    """Ecken leicht runden, gleichmäßig abtasten → Punkte, Bogenlänge, Bogenlänge je Eckpunkt"""
    P = np.array(PTS, float); out = [P[0]]; idx = [0.]
    for i in range(1, len(P) - 1):
        a, b, c = P[i-1], P[i], P[i+1]; la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b); r = min(.055, la * .42, lc * .42)
        p, q = b + (a - b) / la * r, b + (c - b) / lc * r
        for u in np.linspace(0, 1, 6): out.append((1-u)**2 * p + 2*u*(1-u) * b + u*u * q)
    out.append(P[-1]); O = np.array(out); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; s = np.arange(0, d[-1], .03)
    return np.stack([np.interp(s, d, O[:, 0]), np.interp(s, d, O[:, 1])], 1), s
def tube(name, C, s, r, m, n=10, y=0.):
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); a = np.linspace(0, 2*np.pi, n, endpoint=False); K = len(C)
    v = np.zeros((K, n, 3)); v[:, :, 0] = C[:, :1] + r * np.cos(a) * N[:, :1]; v[:, :, 2] = C[:, 1:] + r * np.cos(a) * N[:, 1:]; v[:, :, 1] = y + r * np.sin(a)
    i = np.arange(K - 1)[:, None] * n; j = np.arange(n); f = np.stack([i + j, i + (j+1) % n, i + n + (j+1) % n, i + n + j], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.from_pydata(v.reshape(-1, 3).tolist(), [], f.tolist()); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    at = me.attributes.new('s', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat(s, n).astype(np.float32)); return link(bpy.data.objects.new(name, me))
def text3d(body, size, loc, m, extr=.02, align='CENTER', rot=(math.pi/2, 0, 0)):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(f'{D}/font_IT800.ttf', check_existing=True); cu.size = size; cu.extrude = extr; cu.bevel_depth = .004; cu.align_x = align; cu.materials.append(m)
    o = link(bpy.data.objects.new('t', cu)); o.location = loc; o.rotation_euler = rot; return o
def emis(name, col, st=0.):
    m = bpy.data.materials.new(name); nt, b = nodes(m); b.inputs['Base Color'].default_value = (.01, .01, .012, 1); b.inputs['Roughness'].default_value = .4; b.inputs['Emission Color'].default_value = srgb(col); b.inputs['Emission Strength'].default_value = st; return m, b
def build(w, h, spp):
    s = reset(w, h, spp); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 2; r = np.random.RandomState(5)
    nt0, bg0 = world(None, 1.); tc0 = nt0.nodes.new('ShaderNodeTexCoord'); se0 = nt0.nodes.new('ShaderNodeSeparateXYZ'); rr = nt0.nodes.new('ShaderNodeValToRGB'); ee = rr.color_ramp.elements   # Abendhimmel: Glut am Horizont → Nachtblau
    ee[0].position = 0; ee[0].color = srgb('#4a5fb8'); ee[1].position = 1; ee[1].color = srgb('#070b1e')
    for p, cc in ((.10, '#2c3f8c'), (.30, '#121c48')): q = ee.new(p); q.color = srgb(cc)
    nt0.links.new(tc0.outputs['Generated'], se0.inputs[0]); nt0.links.new(se0.outputs[2], rr.inputs[0]); nt0.links.new(rr.outputs[0], bg0.inputs[0]); bg0.inputs[1].default_value = .8; C, sl = path()
    # ---- Linie: leuchtet bis zum Kopf, Farbe nach Strecke (Rot = Herz, Weiß = Nulllinie, Grün = Konto) ----
    m = bpy.data.materials.new('linie'); nt, b = nodes(m); b.inputs['Base Color'].default_value = (.02, .02, .025, 1); b.inputs['Roughness'].default_value = .2
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 's'; hd = nt.nodes.new('ShaderNodeValue'); hd.name = 'KOPF'
    df = nt.nodes.new('ShaderNodeMath'); df.operation = 'SUBTRACT'; nt.links.new(hd.outputs[0], df.inputs[0]); nt.links.new(at.outputs['Fac'], df.inputs[1])
    ra = nt.nodes.new('ShaderNodeValToRGB'); e = ra.color_ramp.elements; e[0].position = 0; e[0].color = (0, 0, 0, 1); e[1].position = .002; e[1].color = (1, 1, 1, 1)
    for p, v in ((.05, .72), (.35, .50), (1., .36)): q = e.new(p); q.color = (v, v, v, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 16.; nt.links.new(df.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs[0], ra.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 2.6; nt.links.new(ra.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
    sx = lambda x: float(np.interp(x, np.maximum.accumulate(C[:, 0]) + np.arange(len(C)) * 1e-7, sl)); x0, x1, x2, x3 = sx(1.55), sx(2.1), sx(3.35), sx(3.75); L = sl[-1]
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = x0 / L; e[0].color = srgb('#ff0a24'); e[1].position = x1 / L; e[1].color = srgb('#cfe2ff')
    for p, cc in ((x2 / L, '#cfe2ff'), (x3 / L, '#00f07a')): q = e.new(p); q.color = srgb(cc)
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = L; nt.links.new(at.outputs['Fac'], dv.inputs[0]); nt.links.new(dv.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Emission Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0; ou = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL')
    nt.links.new(df.outputs[0], gt.inputs[0]); nt.links.new(gt.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
    tube('linie', C, sl, .036, m)
    # ---- Boden: schwarzer Lack mit leuchtendem EKG-Raster ----
    S = 1024; g = np.zeros((S, S, 3)); k = S // 10
    for i in range(10): g[i*k:i*k+2] = .22; g[:, i*k:i*k+2] = .22
    for i in (0, 5): g[i*k:i*k+4] = .8; g[:, i*k:i*k+4] = .8
    fl = bpy.data.materials.new('boden'); nt2, b2 = nodes(fl); b2.inputs['Base Color'].default_value = srgb('#0a0f1c'); b2.inputs['Roughness'].default_value = .16; b2.inputs['Coat Weight'].default_value = .6; b2.inputs['Coat Roughness'].default_value = .04
    ti = nt2.nodes.new('ShaderNodeTexImage'); ti.image = img_to_blender(g, 'raster', 'Non-Color'); uv = nt2.nodes.new('ShaderNodeTexCoord'); mp = nt2.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.5, .5, .5); nt2.links.new(uv.outputs['Object'], mp.inputs[0]); nt2.links.new(mp.outputs[0], ti.inputs[0])
    mm = nt2.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = .55; nt2.links.new(ti.outputs[0], mm.inputs[0]); nt2.links.new(mm.outputs[0], b2.inputs['Emission Strength']); b2.inputs['Emission Color'].default_value = srgb('#2b63d9')
    me = bpy.data.meshes.new('boden'); me.from_pydata([(-40, -14, 0), (60, -14, 0), (60, 60, 0), (-40, 60, 0)], [], [(0, 1, 2, 3)]); me.materials.append(fl); link(bpy.data.objects.new('boden', me))
    # ---- Haus (Miete) und Fernseher (Streaming), direkt hinter der Linie ----
    ton = mat('ton', '#33406b', .55, coat=.15); ton2 = mat('ton2', '#1d2747', .5, coat=.2); rahm = mat('rahm', '#0a0d15', .3, coat=.6)
    def haus(x, y, wd, hz, rz, tiefe, fen, m1, m2):
        box('hw', (wd, tiefe, hz), (x, y + tiefe/2, hz/2), m1, .012); v = [(-wd/2 - .10, 0, hz - .02), (wd/2 + .10, 0, hz - .02), (0, 0, rz), (-wd/2 - .10, tiefe, hz - .02), (wd/2 + .10, tiefe, hz - .02), (0, tiefe, rz)]
        me = bpy.data.meshes.new('da'); me.from_pydata(v, [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]); me.materials.append(m2); o = link(bpy.data.objects.new('da', me)); o.location = (x, y - .02, 0)
        for (fx, fz, fw, fh, fm) in fen:
            box('fr', (fw + .07, .03, fh + .07), (x + fx, y - .008, fz), rahm, .008); box('gl', (fw, .02, fh), (x + fx, y - .018, fz), fm); box('sp', (.018, .012, fh), (x + fx, y - .032, fz), rahm); box('sp', (fw, .012, .018), (x + fx, y - .032, fz), rahm)
    WF = [emis(f'wf{i}', '#ffc46b') for i in range(5)]
    haus(HX, .10, 1.52, 1.60, 2.44, 1.7, [(-.40, 1.17, .34, .38, WF[0][0]), (.40, 1.17, .34, .38, WF[1][0]), (-.40, .52, .34, .38, WF[2][0]), (0, 1.86, .24, .24, WF[3][0])], ton, ton2)
    box('tuer', (.36, .04, .74), (HX + .38, .09, .37), mat('tuer', '#7a1f2c', .4, coat=.6), .01); cyl('kn', .018, .03, (HX + .26, .06, .37), mat('ms', '#d9a441', .25, 1.), rot=(math.pi/2, 0, 0)); box('ka', (.20, .20, .5), (HX - .42, .9, 2.3), ton2, .01)
    tv_m, tv_b = emis('tvs', '#6a35ff'); box('tv', (1.76, .09, 1.02), (TX, .14, 1.42), rahm, .03); box('tvs', (1.66, .02, .92), (TX, .088, 1.42), tv_m); pl_m, pl_b = emis('play', '#ffffff'); me = bpy.data.meshes.new('pl'); me.from_pydata([(-.13, 0, -.18), (.21, 0, 0), (-.13, 0, .18)], [], [(0, 1, 2)]); me.materials.append(pl_m); link(bpy.data.objects.new('pl', me)).location = (TX, .07, 1.42)
    box('kom', (2.1, .5, .46), (TX, .36, .33), ton, .02); [box('fu', (.05, .4, .11), (TX + q, .36, .055), rahm) for q in (-.9, .9)]; [box('sl', (.98, .02, .36), (TX + q, .10, .33), ton2, .01) for q in (-.51, .51)]; box('st', (.5, .2, .05), (TX, .3, .88 - .30), rahm, .01); box('st', (.08, .08, .4), (TX, .3, .76), rahm)
    # ---- Zahlenschilder ----
    tm, tb = emis('txt1', '#eafff5'); t1 = text3d('−850 €', .52, (HX, .0, 2.78), tm); tm2, tb2 = emis('txt2', '#eafff5'); t2 = text3d('−12,99 €', .46, (TX, .0, 2.26), tm2)
    # ---- Stadt im Hintergrund: dunkle Häuser mit wenigen Lichtern ----
    warm = [emis(f'fw{i}', cc, 2.2)[0] for i, cc in enumerate(('#ffb765', '#ffd59a', '#8fb8ff'))]; dun = mat('dun', '#16203c', .45, coat=.3)
    for i in range(150):
        x = r.uniform(-14, 34); y = r.uniform(4.2, 26); wd = r.uniform(.8, 1.7); hz = r.uniform(.9, 2.2) + (y > 12) * r.uniform(0, 3.8); haus(x, y, wd, hz, hz + (wd * .42 if y < 13 else .06), r.uniform(.9, 1.6), [], ton2, dun)
        for q in range(r.randint(1, 5)): box('fw', (.13, .02, .17), (x + r.choice([-.3, 0, .3]) * wd, y - .012, r.uniform(.3, hz - .25)), warm[r.randint(3)])
    # ---- Licht: kühle Kante von hinten, sanft von vorn, Kopf der Linie leuchtet den Boden aus ----
    [setattr(area('kante', (6, 16, 12), (6, 2, .5), 26, 5200, (.45, .60, 1.), size_y=6), 'visible_glossy', False), setattr(area('vorn', (4, -9, 7), (7, 0, 1), 9, 420, (.70, .80, 1.)), 'visible_glossy', False)]
    pl = bpy.data.lights.new('kopf', 'POINT'); pl.shadow_soft_size = .07; po = link(bpy.data.objects.new('kopf', pl)); po.visible_glossy = False; km, kb = emis('km', '#ffffff', 14); bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, segments=24, ring_count=12); ko = bpy.context.object; ko.data.materials.append(km); ko.visible_shadow = False
    wl = bpy.data.lights.new('hl', 'POINT'); wl.color = (1, .72, .38); wl.shadow_soft_size = .3; ho_ = link(bpy.data.objects.new('hl', wl)); ho_.location = (HX, -.8, .9); ho_.visible_glossy = False; tl = bpy.data.lights.new('tl', 'POINT'); tl.color = (.45, .25, 1); tl.shadow_soft_size = .4; to_ = link(bpy.data.objects.new('tl', tl)); to_.location = (TX, -.8, 1.4); to_.visible_glossy = False
    cam = camera(34, 2.2)
    # ---- Zeitplan: Kopf erreicht Schläge auf den Wörtern ----
    def su(x, z=None):
        i = np.where(np.abs(C[:, 0] - x) < .03)[0]; return float(sl[i[np.argmin(np.abs(C[i, 1] - z))]] if z is not None else sl[i[0]])
    KT = [(-.4, su(-1.1)), (.10, su(-.30, Z0 + 1.25)), (.52, su(1.05, Z0 + 1.25)), (.78, su(1.55)), (1.42, su(3.05)), (1.95, su(4.0, Z0 + 1.45)), (2.62, su(5.25, Z0 + 1.45)), (3.18, su(HX - .82, Z0)), (3.92, su(HX + .74, Z0)), (4.45, su(8.95, Z0 + 1.1)), (4.86, su(TX - .96, Z0)), (5.42, su(TX + .96, Z0)), (5.95, su(12.6, Z0 + 1.45)), (6.6, su(13.9, Z0 + 1.45))]
    pc = PchipInterpolator([k for k, _ in KT], [v for _, v in KT]); tt = np.arange(-.4, 6.6, 1/120); hx = np.interp(pc(tt), sl, C[:, 0]); hxs = gaussian_filter1d(hx, 34)
    def pose(t):
        sh = float(pc(t)); hd.outputs[0].default_value = sh; x, z = float(np.interp(sh, sl, C[:, 0])), float(np.interp(sh, sl, C[:, 1])); ko.location = (x, -.02, z); po.location = (x, -.30, z + .05)
        fl_ = ss(.80, 1.0, t) * (1 - ss(1.75, 1.92, t)); w1, w2 = ss(.70, .90, t), ss(1.74, 1.90, t); col = tuple(lerp(lerp(p, q, w1), u, w2) for p, q, u in zip((1, .12, .2), (.8, .88, 1), (.1, 1, .6))); pl.color = col; pl.energy = 34 * (1 - .75 * fl_); kb.inputs['Emission Color'].default_value = (*col, 1); ko.scale = (1 - .3 * fl_,) * 3
        for i, (_, bb) in enumerate(WF[:4]): bb.inputs['Emission Strength'].default_value = 3.2 * ss(3.62 + .10 * i, 3.74 + .10 * i, t)
        wl.energy = 26 * ss(3.65, 4.0, t); q = ss(5.08, 5.2, t) * (1 + .5 * math.exp(-max(0, t - 5.2) * 9)); tv_b.inputs['Emission Strength'].default_value = .75 * q; pl_b.inputs['Emission Strength'].default_value = 2.4 * q; tl.energy = 26 * q
        for o, bb, a in ((t1, tb, 3.70), (t2, tb2, 5.12)): u = ss(a, a + .16, t); bb.inputs['Emission Strength'].default_value = 2.2 * u; o.location.z = (2.78 if o is t1 else 2.26) - .25 * (1 - s5(a, a + .35, t)); o.scale = (max(.001, .6 + .4 * s5(a, a + .3, t) if u > 0 else .001),) * 3
        xc = float(np.interp(t, tt, hxs)); fa = s5(2.6, 3.6, t); yaw = lerp(.62, .34, fa); d = lerp(4.6, 7.2, fa) - .5 * s5(.75, 1.6, t) * (1 - s5(1.7, 2.6, t)); ho = lerp(1.05, 1.75, fa)
        tg = Vector((xc + lerp(.35, .15, fa), 0, lerp(.98, 1.42, fa))); look(cam, (tg.x - d * math.sin(yaw), -d * math.cos(yaw), ho), tg, -.02 * (1 - fa), (x, 0, z))
    pose.mov = [ko, po, t1, t2, cam]
    pose.vals = [(hd.outputs[0], 'default_value'), (pl, 'color'), (kb.inputs['Emission Color'], 'default_value'), (pl, 'energy'), (wl, 'energy'), (tl, 'energy')] + [(bb.inputs['Emission Strength'], 'default_value') for _, bb in WF[:4]] + [(q.inputs['Emission Strength'], 'default_value') for q in (tv_b, pl_b, tb, tb2)] + [(cam.data.dof, 'focus_distance')]
    pose.pre = lambda t: None; pose.cam = cam; return pose
