# Stil B „Münzbahn“: Münzen rollen über eine Holzbahn an der Wand; der Mensch fährt ins Häuschen, die Münzen rollen weiter
from kzlib import *
DUR = 5.6; R = .165; TH = .055; YC = -.17; T_ = .70      # Münzradius, Dicke, Abstand zur Wand, alle T_ Sekunden eine Münze
def holz(name, hell='#e3bd86', dunkel='#c08d52', sc=(1.2, 14, 14), rough=.42, coat=.15):
    m = bpy.data.materials.new(name); nt, b = nodes(m); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; oi = nt.nodes.new('ShaderNodeObjectInfo'); ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs[0].default_value = (7, 13, 5); nt.links.new(oi.outputs['Random'], vm.inputs['Scale']); nt.links.new(tc.outputs['Object'], ad.inputs[0]); nt.links.new(vm.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], mp.inputs[0])
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 6; n.inputs['Distortion'].default_value = .6; nt.links.new(mp.outputs[0], n.inputs['Vector']); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .34; e[0].color = srgb(dunkel); e[1].position = .62; e[1].color = srgb(hell)
    nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .2
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .12; bp.inputs['Distance'].default_value = .01; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
# ---- Bahn in der Ebene (x, z): Strecken, auf denen Münzen rollen; Puffer sind senkrechte Filzkissen ----
RAMP = [((-.95, 5.42), (.72, 5.10)), ((1.28, 4.44), (-.72, 4.06)), ((-1.28, 3.40), (.72, 3.02)), ((1.28, 2.36), (.55, 2.20))]
PUFF = [((1.34, 5.35), (1.34, 4.44)), ((-1.34, 4.31), (-1.34, 3.40)), ((1.34, 3.27), (1.34, 2.36))]
KL = (-.04, 1.62)        # Drehpunkt der Weiche
def weiche(k): return 1 if k % 2 == 0 else -1       # abwechselnd nach rechts (Haus) und links (Fernseher)
def sim(k, dt=1/960, dur=7.):
    """eine Münze: Kreis gegen Strecken, rollende Reibung; Rückgabe je 1/240 s: x, z, Winkel"""
    a = .50 * weiche(k); d = (math.cos(a), -math.sin(a)); L_ = .46; seg = [(*r_, .22, .9) for r_ in RAMP] + [(*p_, .30, .2) for p_ in PUFF] + [((KL[0] - d[0] * L_, KL[1] - d[1] * L_), (KL[0] + d[0] * L_, KL[1] + d[1] * L_), .12, .9)]
    x, z = RAMP[0][0][0] + .02, RAMP[0][0][1] + R + .012; vx, vz, w, ph = .75, 0., -.75 / R, 0.; out = []; G = 13.
    for i in range(int(dur / dt)):
        vz -= G * dt; x += vx * dt; z += vz * dt; ph += w * dt
        for (p, q, e, mu) in seg:
            ex, ez = q[0] - p[0], q[1] - p[1]; l2 = ex*ex + ez*ez; u = cl(((x - p[0]) * ex + (z - p[1]) * ez) / l2); nx, nz = x - p[0] - u * ex, z - p[1] - u * ez; di = math.hypot(nx, nz)
            if di < R and di > 1e-6:
                nx /= di; nz /= di; x += nx * (R - di); z += nz * (R - di); vn = vx * nx + vz * nz
                if vn < 0:
                    ee = e if vn < -.35 else 0; j = -(1 + ee) * vn; vx += j * nx; vz += j * nz; tx, tz = -nz, nx; vt = vx * tx + vz * tz + w * R; jt = max(-mu * j - .004, min(mu * j + .004, -vt / 3)); vx += jt * tx; vz += jt * tz; w += 2 * jt / R
        if i % 4 == 0: out.append((x, z, ph))
        if z < -.6: break
    return np.array(out)
def build(w, h, spp):
    s = reset(w, h, spp); s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; r = np.random.RandomState(3); s.view_settings.look = 'AgX - Medium High Contrast'
    birke = holz('birke'); nuss = holz('nuss', '#9a6236', '#6d3f1f'); wand = mat('wand', '#1f6a70', .8, bump=.10, bscale=14); filz = mat('filz', '#e0422f', .95, sheen=.6, bump=.3, bscale=160); gold = mat('gold', '#f2b433', .24, 1., coat=.3); gold2 = mat('gold2', '#d8942a', .34, 1.); petrol = mat('petrol', '#f4e6cc', .45, coat=.3); senf = mat('senf', '#f0b43c', .45, coat=.3); koralle = mat('koralle', '#ef6a4c', .45, coat=.3); creme = mat('creme', '#fff6e6', .5, coat=.2); dun = mat('dun', '#2b2a33', .4, coat=.4); messing = mat('messing', '#c89a45', .28, 1.); minze = mat('minze', '#8fc9b4', .5, coat=.25)
    box('wand', (14, .2, 16), (0, .1, 3), wand); box('sockel', (14, .06, .5), (0, -.03, -2.35), creme, .01); box('boden', (14, 8, .1), (0, -4, -2.62), holz('boden', '#c99c66', '#a87a45', (6, 1., 6), .35, .4))
    # ---- Bahn ----
    for (a, b_) in RAMP:
        a, b_ = Vector((a[0], 0, a[1])), Vector((b_[0], 0, b_[1])); d = b_ - a; an = -math.atan2(d.z, d.x); mi = (a + b_) / 2; L_ = d.length; n = Vector((-d.z, 0, d.x)).normalized(); n = n if n.z > 0 else -n
        box('bahn', (L_ + .04, .30, .07), mi - n * .035 + Vector((0, -.15, 0)), birke, .012, rot=(0, an, 0)); box('lippe', (L_ + .04, .035, .15), mi + n * .02 + Vector((0, -.305, 0)), nuss, .012, rot=(0, an, 0))
        for q in (.18, .82): p = a.lerp(b_, q); cyl('duebel', .045, .05, (p.x, -.335, p.z - .015), messing, rot=(math.pi/2, 0, 0), bevel=.01)
    for (a, b_) in PUFF:
        sg = 1 if a[0] > 0 else -1; box('puffer', (.10, .30, a[1] - b_[1] + .16), (a[0] + sg * .05, -.15, (a[1] + b_[1]) / 2), filz, .03); box('brett', (.06, .34, a[1] - b_[1] + .28), (a[0] + sg * .13, -.17, (a[1] + b_[1]) / 2), birke, .015)
    kl = box('weiche', (.92, .30, .06), (KL[0], -.15, KL[1]), koralle, .015); cyl('achse', .07, .10, (KL[0], -.33, KL[1] - .03), messing, rot=(math.pi/2, 0, 0), bevel=.015)
    # ---- Kasten KONTO oben links, aus dem die Münzen kommen ----
    kx = -1.34; box('kasten', (.78, .46, .92), (kx, -.23, 5.80), petrol, .05); box('schlitz', (.05, .22, .42), (kx + .385, -.20, 5.62), dun, .01); box('rahmen', (.03, .30, .52), (kx + .38, -.20, 5.62), messing, .012); box('deckel', (.88, .54, .08), (kx, -.24, 6.28), nuss, .02)
    def text3d(body, size, loc, m, extr=.012, wght='font_IT800.ttf'):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(f'{D}/{wght}', check_existing=True); cu.size = size; cu.extrude = extr; cu.bevel_depth = .002; cu.align_x = 'CENTER'; cu.materials.append(m); o = link(bpy.data.objects.new('t', cu)); o.location = loc; o.rotation_euler = (math.pi/2, 0, 0); return o
    text3d('KONTO', .175, (kx - .02, -.475, 5.92), koralle); cyl('drehknopf', .13, .07, (kx - .02, -.49, 5.62), messing, rot=(math.pi/2, 0, 0), bevel=.015); [box('speiche', (.24, .03, .03), (kx - .02, -.54, 5.62), nuss, .008, rot=(0, q, 0)) for q in (0, math.pi/3, -math.pi/3)]
    # ---- Wetterhäuschen: Figur gleitet hinein, Tür schließt ----
    hx, hz, HD = .62, 5.64, .52; tor = mat('tor', '#120f16', .9)
    box('hr', (.94, .03, .98), (hx, -.02, hz + .49), tor); [box('hs', (.21, HD, .98), (hx + q * .365, -HD/2, hz + .49), birke, .012) for q in (-1, 1)]; box('ho', (.54, HD, .22), (hx, -HD/2, hz + .87), birke, .012); box('pl', (1.10, 1.02, .06), (hx, -.51, hz - .03), nuss, .015); box('rille', (.03, .92, .012), (hx, -.50, hz + .002), tor)
    me = bpy.data.meshes.new('da'); me.from_pydata([(-.62, -.62, 0), (.62, -.62, 0), (0, -.62, .46), (-.62, 0, 0), (.62, 0, 0), (0, 0, .46)], [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]); me.materials.append(koralle); do_ = link(bpy.data.objects.new('da', me)); do_.location = (hx, 0, hz + .97); so = do_.modifiers.new('s', 'BEVEL'); so.width = .02; so.segments = 3
    cyl('herz', .09, .03, (hx, -.63, hz + 1.13), creme, rot=(math.pi/2, 0, 0), bevel=.008)
    tuer = link(bpy.data.objects.new('tuer', None)); tuer.location = (hx - .26, -HD - .02, hz + .385); q = box('tb', (.515, .035, .735), (.2595, 0, 0), petrol, .012); q.parent = tuer; q = cyl('tk', .025, .04, (.44, -.035, 0), messing, rot=(math.pi/2, 0, 0), bevel=.006); q.parent = tuer
    for z_ in (-.18, .18): q = box('tl', (.40, .012, .28), (.2595, -.020, z_), senf, .006); q.parent = tuer
    fig = link(bpy.data.objects.new('fig', None)); bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.145, radius2=.075, depth=.36, location=(0, 0, .20)); k_ = bpy.context.object; k_.data.materials.append(senf); k_.parent = fig; bv = k_.modifiers.new('b', 'BEVEL'); bv.width = .02; bv.segments = 4; [setattr(p, 'use_smooth', True) for p in k_.data.polygons]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.112, segments=48, ring_count=24, location=(0, 0, .47)); k_ = bpy.context.object; k_.data.materials.append(birke); k_.parent = fig; [setattr(p, 'use_smooth', True) for p in k_.data.polygons]
    q = cyl('hut', .125, .025, (0, 0, .545), koralle, bevel=.008); q.parent = fig; q = cyl('hut', .08, .08, (0, 0, .59), koralle, bevel=.012); q.parent = fig; q = cyl('teller', .17, .025, (0, 0, .013), messing, bevel=.006); q.parent = fig
    # ---- Ziele: Taschen an der Wand, vorn Haus (Miete) und Fernseher (Streaming) ----
    def glueh(n, c): m = bpy.data.materials.new(n); _, b = nodes(m); b.inputs['Base Color'].default_value = srgb('#3a3540'); b.inputs['Roughness'].default_value = .25; b.inputs['Emission Color'].default_value = srgb(c); return m, b
    X1, X2, Z0 = .96, -.96, .42; gh, gb = glueh('fen', '#ffb84d'); gt, tb = glueh('scr', '#ff5a4a'); gp, pb = glueh('ply', '#ffffff'); pb.inputs['Base Color'].default_value = srgb('#ffffff')
    def tasche(x, wd, hh, m): box('tr', (wd, .02, hh), (x, -.012, Z0 + hh/2), tor); [box('ts', (.04, .40, hh), (x + q * (wd/2 - .02), -.20, Z0 + hh/2), m, .008) for q in (-1, 1)]; box('tb', (wd, .40, .04), (x, -.20, Z0 + .02), m, .008)
    tasche(X1, .96, .62, creme); tasche(X2, .98, .58, nuss)
    me = bpy.data.meshes.new('hf'); me.from_pydata([(-.48, 0, 0), (.48, 0, 0), (.48, 0, .66), (0, 0, 1.0), (-.48, 0, .66)], [], [(0, 1, 2, 3, 4)]); me.materials.append(creme); o = link(bpy.data.objects.new('hf', me)); o.location = (X1, -.40, Z0); sm = o.modifiers.new('s', 'SOLIDIFY'); sm.thickness = .04; sm.offset = 1; bv = o.modifiers.new('b', 'BEVEL'); bv.width = .008; bv.segments = 3
    for q in (-1, 1): a_ = math.atan2(.34, .48); box('hd', (.66, .16, .06), (X1 + q * .27, -.42, Z0 + .86), koralle, .012, rot=(0, q * a_, 0))
    for (fx, fz) in ((-.25, .52), (.25, .52), (-.25, .22)): box('ff', (.23, .03, .23), (X1 + fx, -.445, Z0 + fz), nuss, .006); box('fg', (.18, .02, .18), (X1 + fx, -.458, Z0 + fz), gh); box('fs', (.014, .012, .18), (X1 + fx, -.470, Z0 + fz), nuss); box('fs', (.18, .012, .014), (X1 + fx, -.470, Z0 + fz), nuss)
    box('ft', (.20, .03, .36), (X1 + .25, -.445, Z0 + .18), petrol if False else koralle, .008); cyl('fk', .012, .02, (X1 + .19, -.468, Z0 + .18), messing, rot=(math.pi/2, 0, 0))
    box('tvf', (1.02, .05, .70), (X2, -.415, Z0 + .36), dun, .04); box('tvs', (.88, .02, .54), (X2, -.440, Z0 + .37), gt, .02); me = bpy.data.meshes.new('pl'); me.from_pydata([(-.09, 0, -.12), (.14, 0, 0), (-.09, 0, .12)], [], [(0, 1, 2)]); me.materials.append(gp); link(bpy.data.objects.new('pl', me)).location = (X2, -.456, Z0 + .37); [box('tf', (.05, .10, .10), (X2 + q * .3, -.41, Z0 - .03), dun, .01) for q in (-1, 1)]
    for x, tx in ((X1, 'MIETE'), (X2, 'STREAMING')): box('sch', (.98, .03, .20), (x, -.42, Z0 - .20), nuss, .012); text3d(tx, .115, (x, -.442, Z0 - .24), creme)
    # ---- Münze: Rand, Relief mit Eurozeichen auf beiden Seiten ----
    S = 512; im = Image.new('L', (S, S), 0); d_ = ImageDraw.Draw(im); d_.ellipse([14, 14, S-14, S-14], fill=255); d_.ellipse([52, 52, S-52, S-52], fill=0); d_.text((S/2 - 6, S/2 - 6), '€', font=font('font_IT800.ttf', 330), fill=255, anchor='mm')
    for q in range(12): a_ = q * math.pi / 6; d_.ellipse([S/2 + 176*math.cos(a_) - 6, S/2 + 176*math.sin(a_) - 6, S/2 + 176*math.cos(a_) + 6, S/2 + 176*math.sin(a_) + 6], fill=200)
    hm = gaussian_filter(np.asarray(im, np.float32) / 255, 3); fs = sheet('mz', 200, 200, 99.9, hm * 3.2, [gold, gold], res=1.6, thick=.5); fs.location = (0, 0, -50); mzm = fs.data
    kern = cyl('kern', R * .985, TH, (0, 0, -52), gold2, verts=96, bevel=.012); ring = kern.data
    for md in list(kern.modifiers): dg = bpy.context.evaluated_depsgraph_get(); ring = bpy.data.meshes.new_from_object(kern.evaluated_get(dg)); break
    def coin(i):
        e = link(bpy.data.objects.new('muenze', None)); a = link(bpy.data.objects.new('mk', ring)); a.rotation_euler = (math.pi/2, 0, 0); a.parent = e
        for sg in (-1, 1): f = link(bpy.data.objects.new('mf', mzm)); f.scale = (R * .97,) * 3; f.location = (0, sg * (TH/2 + .001), 0); f.rotation_euler = (math.pi/2, 0, 0 if sg < 0 else math.pi); f.parent = e
        return e
    SM = {q: sim(q) for q in (0, 1)}; hit = {}
    for q in (0, 1): P = SM[q]; ii = np.where((P[:, 1] < KL[1] + R + .12) & (np.abs(P[:, 0]) < .45))[0]; hit[q] = ii[0] / 240
    def at(k, t):
        P = SM[k % 2]; u = t * 240
        if u <= 0: return P[0, 0] + .75 * t, P[0, 1] - .012, -.75 * t / R * 0 + (-.75 / R) * t
        i = min(int(u), len(P) - 2); f = min(1., u - i); a = P[i] * (1 - f) + P[i + 1] * f; return a[0], a[1], a[2]
    K0, K1 = -9, 9; T0 = -.05; coins = {k: coin(k) for k in range(K0, K1)}; TK = {k: T0 + .72 * k for k in coins}
    def klappe(t):
        a = weiche(K0) * .50
        for k in range(K0, K1): u = TK[k] + hit[k % 2] - .20; a = lerp(a, weiche(k) * .50, s5(u - .10, u + .07, t))
        return a
    ein = {q: [TK[k] + len(SM[q]) / 240 * 0 + next(i for i, p in enumerate(SM[q]) if p[1] < Z0 + .55 and i > hit[q] * 240) / 240 for k in coins if k % 2 == q] for q in (0, 1)}
    puls = lambda q, t: sum(math.exp(-(t - e) * 2.6) * ss(e, e + .06, t) for e in ein[q] if t > e)
    sun = bpy.data.lights.new('sonne', 'SUN'); sun.energy = 4.6; sun.angle = .035; sun.color = (1, .90, .76); so = link(bpy.data.objects.new('sonne', sun)); so.rotation_euler = Vector((.62, .72, -.80)).to_track_quat('-Z', 'Y').to_euler()
    world('apartment', .55); area('fuell', (3.5, -6, 4), (0, 0, 3), 5, 160, (.80, .90, 1.)); area('warm', (-3, -5, 7), (0, 0, 5), 3, 60, (1, .85, .65))
    cam = camera(40, 2.0)
    def pose(t):
        for k, o in coins.items():
            x, z, ph = at(k, t - TK[k]); o.location = (x, YC, z); o.rotation_euler = (0, -ph, 0); o.scale = (1,) * 3 if z > Z0 + .02 else (.0001,) * 3
        kl.rotation_euler = (0, klappe(t), 0)
        g = s5(.10, 1.22, t); fig.location = (hx, lerp(-.80, -.25, g), hz + .004); fig.rotation_euler = (0, .035 * math.sin(t * 13) * (1 - g) * ss(0, .2, t), 0); d = ss(1.12, 1.60, t) ** 1.6; tuer.rotation_euler = (0, 0, -1.95 * (1 - d) - .10 * math.sin(max(0, t - 1.60) * 26) * math.exp(-max(0, t - 1.60) * 9) * (t > 1.6))
        gb.inputs['Emission Strength'].default_value = .35 + 4.5 * min(1.2, puls(0, t)); tb.inputs['Emission Strength'].default_value = .15 + 1.6 * min(1.2, puls(1, t)); pb.inputs['Emission Strength'].default_value = .5 + 2.2 * min(1.2, puls(1, t))
        a = s5(2.15, 5.0, t); z0 = 6.12 + .05 * t; tz = lerp(z0, 1.72, a); tx = lerp(.40, -.17, s5(1.2, 2.8, t)) + .17 * s5(3.0, 4.9, t); d_ = lerp(3.75 - .28 * ss(0, 1.7, t), 6.5, s5(1.55, 3.3, t)); yaw = lerp(-.30, .16, s5(.3, 4.9, t)) ; el = lerp(.05, .10, a)
        look(cam, (tx + d_ * math.sin(yaw), -d_ * math.cos(yaw), tz + d_ * el), (tx, -.15, tz), 0., (tx, lerp(-.6, -.25, ss(.5, 2.2, t)), tz)); cam.data.dof.aperture_fstop = lerp(1.2, 2.4, s5(1.7, 3.0, t))
    pose.mov = list(coins.values()) + [kl, fig, tuer, cam]; pose.vals = [(gb.inputs['Emission Strength'], 'default_value'), (tb.inputs['Emission Strength'], 'default_value'), (pb.inputs['Emission Strength'], 'default_value'), (cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')]
    pose.info = dict(TK=TK, hit=hit, ein=ein); pose.cam = cam; return pose
