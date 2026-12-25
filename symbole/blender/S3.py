# Stil 3 „Verpackungsstadt“: Packungen stehen wie Hochhäuser an einer Straße, die Symbole sind Leuchtschilder, darunter winzige Fußgänger
from sylib import *
DUR = 4.4
SCH = [('dreieck', '#ff9d00', None, 3.75, 8.6, 2.2 * 3.6 + .85, 1.7, -.30)]
def figur(name, col, hose, haut):
    e = empty(name); parent(lathe('m', [(.0, .155), (.062, .16), (.066, .21), (.052, .27), (.060, .325), (.045, .345), (.018, .352), (.018, .366)], [col], 20), e); k = lathe('k', [(0, .362), (.022, .370), (.031, .392), (.029, .415), (.016, .430), (0, .434)], [haut], 16); parent(k, e); L = []
    for q in (-1, 1): p = parent(empty('h', (q * .026, 0, .175)), e); parent(cyl('b', .021, .17, (0, 0, -.085), hose, verts=12), p); parent(box('s', (.034, .066, .02), (0, -.012, -.166), hose, .006, 2), p); L.append(p)
    for q in (-1, 1): p = parent(empty('a', (q * .066, 0, .325)), e); parent(cyl('ar', .015, .15, (0, 0, -.075), col, verts=12), p); L.append(p)
    return e, L
def auto(name, col, gl, reifen, vl, hl):
    e = empty(name); parent(box('u', (.42, .98, .15), (0, 0, .135), col, .05), e); parent(box('d', (.36, .54, .14), (0, .05, .265), gl, .055), e); parent(box('da', (.31, .36, .02), (0, .05, .335), col, .01), e)
    for x in (-.19, .19):
        for y in (-.31, .31): parent(cyl('r', .078, .06, (x, y, .078), reifen, (0, math.pi / 2, 0), 24, .012), e)
        parent(box('v', (.09, .02, .04), (x * .75, -.49, .15), vl, .008, 2), e); parent(box('h', (.09, .02, .035), (x * .75, .49, .16), hl, .008, 2), e)
    return e
def build(w, h, spp):
    s = reset(w, h, spp); r = np.random.RandomState(6)
    nt, bg = world(None, .85); tc = nt.nodes.new('ShaderNodeTexCoord'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); rr = nt.nodes.new('ShaderNodeValToRGB'); ee = rr.color_ramp.elements; ee[0].position = 0; ee[0].color = srgb('#ff9a5a'); ee[1].position = 1; ee[1].color = srgb('#16235c')
    for p, c in ((.10, '#f0708a'), (.26, '#7a5bb5'), (.50, '#31429a')): q = ee.new(p); q.color = srgb(c)
    nt.links.new(tc.outputs['Generated'], se.inputs[0]); nt.links.new(se.outputs[2], rr.inputs[0]); nt.links.new(rr.outputs[0], bg.inputs[0])
    # ---- Straße, nass ----
    asp = mat('asphalt', '#1d2028', .22, noise=.16, nscale=1.6, bump=.10, bscale=60); box('strasse', (3.2, 60, .1), (0, 20, -.05), asp); geh = mat('gehweg', '#8c8791', .55, noise=.12, nscale=4); st = mat('strich', '#e8e6e0', .5); fuge = mat('fuge', '#6f6b75', .7)
    for q in (-1, 1): box('gehweg', (1.5, 60, .14), (q * 2.35, 20, .0), geh, .03); [box('fuge', (1.44, .014, .004), (q * 2.35, -8 + .62 * i, .071), fuge) for i in range(70)]
    for i in range(24): box('mittel', (.07, .62, .006), (0, -7 + 1.35 * i, .003), st)
    for i in range(7): box('zebra', (.26, .95, .006), (-1.32 + .44 * i, 5.2, .0035), st)
    box('platz', (60, 60, .08), (0, 20, -.10), mat('boden', '#3a3a48', .6))
    # ---- Türme ----
    warm, _ = emis('warm', '#ffc878', 5.); rahmen = mat('rahmen', '#20242e', .4, coat=.3); mk = ['#c8332a', '#1a7f6c', '#e0a020', '#2b5ca8', '#d8d2c4']; MA = [mat(f'mk{i}', c, .55) for i, c in enumerate(mk)]
    def laden(p, bw, y, col):
        """Schaufenster, Tür und Markise am Fuß; Vorderseite −Y des Turms"""
        n = max(2, round(bw / .8)); g = bw / n
        for i in range(n): x = -bw / 2 + g * (i + .5); parent(box('rf', (g * .86, .05, .60), (x, y, .36), rahmen, .01, 2), p); parent(box('sf', (g * .76, .05, .50), (x, y - .012, .36), warm, .005, 2), p)
        parent(box('mar', (bw * .96, .34, .035), (0, y - .15, .74), col, .012, 2, (.32, 0, 0)), p)
    def turm(o, x, y, rz, sc, bw, d, k): e = empty('t', (x, y, .07)); e.rotation_euler = (0, 0, rz); o.parent = e; o.scale = (sc,) * 3; o.location = (0, 0, .82); parent(box('sockel', (bw * sc * .985, d * sc * .97, .82), (0, 0, .41), rahmen, .03), e); laden(e, bw * sc, -d * sc / 2 - .01, MA[k]); return e
    nud = pack('nudeln', 1.9, 3.3, .84, print_mat('nf', art_nudeln()), side=print_mat('ns', art_flaeche(42, 165, '#f4b51e', '#17325c', 2)), top=mat('nt', '#17325c', .4, coat=.25), bevel=.03)
    mil = carton('milch', 1.48, 2.75, 1.48, print_mat('mf', art_milch()), print_mat('mb', art_milch(back=True)), print_mat('ms', art_flaeche(74, 140, '#f6f8fb', '#5f7fa6', 5)), mat('mr', '#f6f8fb', .38, coat=.25), mat('kappe', '#1c5dab', .3, coat=.4))
    tf = art_tube(150, 60, '#1aa08c', '#2f9e44'); ta = np.rot90(tf.arr(), 1).copy(); tub = pack('tubenbox', 1.3, 3.6, 1.0, print_mat('tf', ta), side=mat('tubs', '#1aa08c', .35, coat=.3), bevel=.03)
    kae = pack('kaese', 2.6, 1.9, .8, print_mat('kf', art_kaese(), .25, .6), side=mat('ks', '#ffd23f', .35, coat=.4), bevel=.06)
    a = Art(120, 150, '#6a3fa0', 7); a.rect(0, 0, 120, 58, '#4d2b7d'); a.text(60, 32, 'Müsli', 27, '#ffffff', PAC, 'mm'); rr_ = np.random.RandomState(3)
    a.ell(60, 100, 46, 30, '#ffffff'); a.ell(60, 97, 41, 24, '#f2dcb0'); [a.ell(60 + 34 * q * math.cos(z), 97 + 18 * q * math.sin(z), 3.6, 2.6, c) for q, z, c in zip(rr_.uniform(.1, 1, 60) ** .5, rr_.uniform(0, 6.28, 60), ['#c98a3a', '#e8b765', '#b3261e', '#7a4a1e'] * 15)]; a.text(12, 142, '750 g', 10, '#ffffff', IT8, 'ls'); a.sym('e', 100, 138, 8, '#ffffff')
    mus = pack('muesli', 2.4, 3.0, .8, print_mat('mu', a), side=mat('mus', '#6a3fa0', .35, coat=.3), bevel=.03)
    b = Art(110, 130, '#e9f3ef', 7); b.rect(0, 84, 110, 46, '#1f7a5c'); b.text(55, 34, 'Dose', 27, '#1f7a5c', PAC, 'mm'); b.text(55, 60, 'FÜR LEBENSMITTEL', 7, '#1f7a5c', IT8, 'mm'); b.sym('glas', 55, 107, 36, '#ffffff'); dos = pack('dosenbox', 2.2, 2.6, 1.1, print_mat('do', b), side=mat('dos', '#1f7a5c', .35, coat=.3), bevel=.04)
    turm(nud, 0.0, 15.5, 0, 2.6, 1.9, .84, 3); turm(mil, -4.25, 8.4, .80, 2.35, 1.48, 1.48, 0); turm(tub, 4.45, 8.6, -.95, 2.2, 1.3, 1.0, 1); turm(kae, 9.5, 19, -.5, 2.6, 2.6, .8, 2); turm(mus, -9.5, 20, .5, 2.7, 2.4, .8, 4); turm(dos, -5.3, 14.2, .55, 2.3, 2.2, 1.1, 1)
    for x, y, hh, k, c in ((-4.75, 1.2, 4.4, 0, '#c8332a'), (4.9, 2.4, 5.6, 2, '#5b3a8e'), (-4.9, -3.2, 6, 2, '#1f5a3a'), (4.9, -2.4, 4.6, 0, '#2b5ca8')): e = empty('neb', (x, y, .07)); e.rotation_euler = (0, 0, math.pi / 2 if x < 0 else -math.pi / 2); parent(box('nb', (3.2, 2.6, hh), (0, .6, .82 + hh / 2), mat('nbm', c, .4, coat=.3), .05), e); parent(box('nl', (3.21, 2.61, .5), (0, .6, .82 + hh * .72), MA[4], .05), e); parent(box('so', (3.15, 2.5, .82), (0, .6, .41), rahmen, .03), e); laden(e, 3.15, -.66, MA[k])
    for i in range(26):   # ferne Packungen als Silhouette
        x = r.uniform(-24, 24); y = r.uniform(21, 38); box('fern', (r.uniform(2, 4), r.uniform(1.5, 3), 2 * r.uniform(4, 9)), (x, y, 0), MA[r.randint(5)], .06, 2)
    # ---- Leuchtschilder ----
    neo, nb = emis('neon', '#ff0a14', 0.); E = symbol('e', neo, 3.7, .16, .05); E.location = (0, 15.2, 2.6 * 3.3 + .8 + 2.05); SG = []; box('traeger', (3.6, .08, .08), (0, 15.4, 2.6 * 3.3 + .92), rahmen, .02); [box('stuetze', (.07, .07, .9), (x, 15.5, 2.6 * 3.3 + 1.2), rahmen, .01, 2) for x in (-.9, .9)]
    for kind, c, c2, x, y, z, sz, rz in SCH:       # Dachschilder: stehen frei im Himmel, nie vor der Schrift einer Packung
        m, mb = emis('n' + kind, c, .95); m2 = emis('n2', c2, 1.7)[0] if c2 else None; o = symbol(kind, m, sz, .07, .02, m2); o.location = (x, y, z + sz * .62); o.rotation_euler = (0, 0, rz)
        for q in (-.22, .22): box('st', (.05, .05, .5), (x + q * sz, y + .05, z + .1), rahmen, .01, 2)
        l = bpy.data.lights.new('nl', 'POINT'); l.color = srgb(c)[:3]; l.energy = 40; l.shadow_soft_size = .4; lo = link(bpy.data.objects.new('nl', l)); lo.location = (x, y - .7, z + .5); lo.visible_glossy = False
    rl = bpy.data.lights.new('rl', 'POINT'); rl.color = (1, .06, .08); rl.shadow_soft_size = .9; ro = link(bpy.data.objects.new('rl', rl)); ro.location = (0, 13.4, 10.6); ro.visible_glossy = False
    # ---- Laternen, Bäume, Bänke ----
    lm, _ = emis('lk', '#ffd08a', 16); gr = [mat(f'g{i}', c, .7, bump=.5, bscale=9) for i, c in enumerate(('#3f7d3a', '#5a9a45', '#2f6b45'))]; sta = mat('stamm', '#4a3426', .8)
    for i in range(7):
        for q in (-1, 1): x, y = q * 1.74, -3.6 + 3.1 * i; cyl('mast', .022, 1.5, (x, y, .80), rahmen, verts=16); box('ausl', (.34, .03, .03), (x - q * .15, y, 1.55), rahmen, .008, 2); box('lk', (.20, .07, .03), (x - q * .26, y, 1.53), lm, .01, 2); l = bpy.data.lights.new('l', 'SPOT'); l.energy = 34; l.color = (1, .78, .48); l.spot_size = 2.3; l.spot_blend = .7; l.shadow_soft_size = .06; o = link(bpy.data.objects.new('l', l)); o.location = (x - q * .26, y, 1.49)
        for q in (-1, 1):
            x, y = q * 2.0, -2.0 + 3.1 * i; cyl('st', .035, .55, (x, y, .34), sta, verts=12); o = bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.34, location=(x, y, .86)); o = bpy.context.object; o.data.materials.append(gr[r.randint(3)]); o.scale = (1, 1, 1.15); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    # ---- Fußgänger und Autos ----
    jc = [mat(f'j{i}', c, .7) for i, c in enumerate(('#d9d2c5', '#c8332a', '#24406e', '#e0a020', '#39664f', '#7c5a86', '#1f2229'))]; ho = [mat(f'ho{i}', c, .75) for i, c in enumerate(('#23262e', '#3b4a63', '#5b4a3c'))]; ha = [mat(f'ha{i}', c, .55) for i, c in enumerate(('#e6bd9c', '#b98058', '#7a4d33'))]; FG = []
    for i in range(16): q = -1 if i % 2 else 1; e, L = figur('f', jc[r.randint(7)], ho[r.randint(3)], ha[r.randint(3)]); d = r.choice([-1, 1]); e.scale = (1.12,) * 3; FG.append((e, L, q * r.uniform(2.30, 2.62), -2.6 + 1.05 * i + r.uniform(-.2, .2), d, r.uniform(.42, .56), r.uniform(0, 6)))
    fg_, bg_ = emis('vl', '#fff2d0', 14)[0], emis('hl', '#ff2a1a', 7)[0]; cg = mat('cg', '#0d1016', .08, coat=1.); rf = mat('rf', '#111215', .8); AU = []
    for x, y, c, d in ((-.78, 7.5, '#e9e4da', -1), (-.78, 12.6, '#2b5ca8', -1), (.78, .4, '#e0a020', 1), (.78, 5.9, '#39664f', 1)): e = auto('auto', mat('al', c, .22, coat=1.), cg, rf, fg_, bg_); e.rotation_euler = (0, 0, 0 if d < 0 else math.pi); AU.append((e, x, y, d))
    k1 = area('abend', (-9, -6, 9), (0, 9, 4), 7, 2600, (1., .70, .52)); k2 = area('kuehl', (9, -4, 12), (0, 9, 4), 8, 1400, (.55, .66, 1.)); k1.visible_glossy = k2.visible_glossy = False
    cam = camera(23.5, .30)
    def pose(t):
        for e, L, x, y, d, v, p in FG:
            e.location = (x, y + d * v * t, .07); e.rotation_euler = (0, 0, 0 if d < 0 else math.pi); a = math.sin(t * v * 15 + p)
            for q, l in zip((1, -1, -.8, .8), L): l.rotation_euler = (.50 * a * q, 0, 0)
        for e, x, y, d in AU: e.location = (x, y + d * 1.5 * t, .0)
        f = 0. if t < .55 else 1. if t < .62 else .15 if t < .74 else .9 if t < .80 else .3 if t < .92 else 1.; f *= 1 + .5 * math.exp(-max(0, t - .92) * 5); nb.inputs['Emission Strength'].default_value = 1.05 * f; rl.energy = 520 * f
        k = s5(0, 3.2, t); look(cam, (lerp(.55, .10, k), lerp(-6.8, -5.1, k) + .25 * t, lerp(.62, 1.55, k)), (0, 14, lerp(6.7, 6.5, k)), 0, (0, lerp(9, 13, k), 3))
    pose.mov = [e for e, *_ in FG] + [l for _, L, *_ in FG for l in L] + [e for e, *_ in AU] + [cam]; pose.vals = [(nb.inputs['Emission Strength'], 'default_value'), (rl, 'energy'), (cam.data.dof, 'focus_distance')]; pose.cam = cam; return pose
