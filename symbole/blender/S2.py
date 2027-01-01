# Stil 2 „Kühlschrank von innen“: Die Kamera steht hinten zwischen den Packungen, die Tür geht auf, das Licht springt an, auf den Rückseiten leuchten die Symbole
from sylib import *
DUR = 4.4
def art_senf(w=110, h=60): a = Art(w, h, '#f4c21b'); a.rect(0, h - 13, w, 13, '#1f5a3a'); [a.text(w * q, 27, 'Senf', 19, '#1f5a3a', PAC, 'mm') for q in (.25, .75)]; [a.text(w * q, h - 6.5, 'MITTELSCHARF', 5, '#f4c21b', IT8, 'mm') for q in (.25, .75)]; return a
def art_kaese_r(w=150, h=110):
    a = Art(w, h, '#ffd23f', 7); a.rect(0, 0, w, 16, '#c8332a'); a.text(w / 2, 8.4, 'KÄSE IN SCHEIBEN', 7, '#ffffff', IT8, 'mm'); a.lines(8, 24, 66, 9, '#8a6a10', 1.5, 3.4); a.bars(12, 66, 42, 26, 9, '#ffffff'); a.rect(84, 24, 58, 42, '#ffffff', 4); a.sym('oval', 113, 45, 34, '#1b2230'); a.sym('dreieck', 96, 86, 17, '#8a6a10'); a.sym('punkt', 126, 87, 19, '#0b7a3b', '#6fbf44'); return a
def build(w, h, spp):
    s = reset(w, h, spp); r = np.random.RandomState(2); s.cycles.max_bounces = 8; s.cycles.transmission_bounces = 8
    nt, bg = world('apartment', .9, 2.5)
    weiss = mat('innen', '#eef2f4', .32, coat=.35); kante = mat('kante', '#cfd6da', .3, coat=.4); alu = brushed('alu', '#c9ced3', .24, 0, .05); gl = glas_mat('glas', '#e6f6f1', .02)
    # ---- Innenraum: Kamera schaut nach +Y zur Tür; Rückwand hinter der Kamera ----
    B, H, T = 5.8, 13., 5.2
    for q in (-1, 1): box('wand', (.3, T, H), (q * (B / 2 + .15), T / 2 - 1.4, H / 2 - 3.6), weiss, .06)
    box('rueck', (B, .3, H), (0, -1.55, H / 2 - 3.6), weiss); box('decke', (B, T, .3), (0, T / 2 - 1.4, 7.4), weiss, .05); box('unten', (B, T, .3), (0, T / 2 - 1.4, -3.4), weiss, .05)
    for q in (-1, 1):
        for z in (-.22, 6.0): box('auflage', (.12, T - .6, .10), (q * (B / 2 - .05), T / 2 - 1.5, z - .10), kante, .03)
    for z in (0, 6.2): box('boden', (B - .1, T - .7, .06), (0, T / 2 - 1.5, z - .03), gl, .015); box('profil', (B - .08, .10, .16), (0, T - 1.88, z - .04), alu, .03)
    led, lb = emis('led', '#f3fbff', 0.); LS = [box('led', (.10, .10, 7.2), (q * (B / 2 - .06), 3.05, 1.7), led, .03) for q in (-1, 1)]
    LA = []
    for q in (-1, 1): a = area('ledl', (q * (B / 2 - .16), 2.9, 1.7), (0, .4, 1.4), .25, 0, (.92, .98, 1.), 7.0); a.visible_glossy = False; LA.append(a.data)
    top = area('topl', (0, .6, 5.0), (0, .8, 0), 3.2, 0, (.93, .98, 1.), 2.6); top.visible_glossy = False; LA.append(top.data)
    # ---- Tür rechts angeschlagen, mit Fächern und Flaschen ----
    T0 = empty('tuer', (B / 2 + .2, T - 1.35, 0)); tr = mat('tuer', '#e9eef0', .32, coat=.35); parent(box('tb', (B + .5, .55, H), (-(B + .5) / 2, .30, H / 2 - 3.6), tr, .10), T0); parent(box('dicht', (B + .2, .10, H - .3), (-(B + .5) / 2, -.02, H / 2 - 3.6), mat('dicht', '#9aa3a8', .6), .04), T0)
    klar = glas_mat('fach', '#d9eef5', .06)
    for z in (-1.7, 1.2, 4.1): parent(box('fach', (B - .5, .06, .75), (-(B + .5) / 2, -1.0, z + .38), klar, .02), T0); parent(box('fachb', (B - .5, 1.0, .07), (-(B + .5) / 2, -.5, z), klar, .02), T0)
    FC = ['#b3261e', '#2f7d3b', '#e7a21a', '#6b3fa0', '#1f5fae', '#d9642b', '#f2efe6']
    for z in (-1.7, 1.2, 4.1):
        x = -.75
        while x > -(B - .2): q = r.uniform(.24, .36); hh = r.uniform(1.4, 2.1); c = FC[r.randint(7)]; o = lathe('fl', [(0, 0), (q, .02), (q, hh * .62), (q * .42, hh * .82), (q * .42, hh)], [mat('fl', c, .25, coat=.6)], 40); o.location = (x - q, -.5, z + .04); parent(o, T0); k = cyl('k', q * .5, .22, (x - q, -.5, z + hh + .1), mat('k', FC[r.randint(7)], .35), bevel=.03); parent(k, T0); x -= 2 * q + r.uniform(.05, .16)
    # ---- Packungen: Rückseiten zur Kamera (Vorderseite −Y zeigt zu uns) ----
    mil = carton('milch', 1.48, 2.75, 1.48, print_mat('mil_b', art_milch(back=True)), print_mat('mil_f', art_milch()), print_mat('mil_s', art_flaeche(74, 140, '#f6f8fb', '#5f7fa6', 5)), mat('mil_r', '#f6f8fb', .38, coat=.25), mat('kappe', '#1c5dab', .3, coat=.4)); mil.location = (-1.18, 1.35, 0); mil.rotation_euler = (0, 0, .20)
    kae = pack('kaese', 2.5, 1.83, .34, print_mat('kae', art_kaese_r(), .24, .8, .10, bscale=3), side=mat('kae_s', '#ffd23f', .3, coat=.6), bevel=.07); kae.scale = (.80,) * 3; kae.location = (.86, 1.15, .02); kae.rotation_euler = (-.16, 0, -.16)
    sen = lathe('senf', [(0, .03), (.40, .03), (.46, .10), (.46, .90), (.42, 1.0), (.42, 1.06)], [glas_mat('sg', '#ffffff', .03)], 72); inh = lathe('senf_i', [(0, .06), (.42, .06), (.435, .12), (.435, .84), (0, .85)], [mat('si', '#d9a514', .5)]); et = lathe('senf_e', [(.463, .16), (.463, .78)], [print_mat('se', art_senf(), .35, .4)]); de = cyl('senf_d', .47, .22, (0, 0, 1.15), mat('sd', '#1f5a3a', .3, metal=.0, coat=.6), bevel=.03); [parent(o, sen) for o in (inh, et, de)]; sen.location = (.10, 2.25, 0); sen.rotation_euler = (0, 0, 2.4)
    zi = mat('zitrone', '#f6cf1c', .42, coat=.3, bump=.35, bscale=26)
    for x, y, q in ((2.3, 2.2, .3), (1.62, 2.55, 1.4)): o = lathe('zitrone', [(0, -.52), (.07, -.50), (.12, -.43), (.27, -.32), (.36, -.12), (.37, .06), (.30, .27), (.15, .40), (.08, .46), (0, .48)], [zi], 48); o.location = (x, y, .37); o.rotation_euler = (math.pi / 2, .2, q)
    sal = mat('salat', '#4f9a35', .55, bump=.7, bscale=6); o = bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=.62, location=(1.4, 1.9, 6.85)); o = bpy.context.object; o.data.materials.append(sal); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; tx = bpy.data.textures.new('sw', 'CLOUDS'); tx.noise_scale = .35; md = o.modifiers.new('d', 'DISPLACE'); md.texture = tx; md.strength = .30
    # ---- Küche draußen: warm, unscharf ----
    kw = mat('kueche', '#caa27a', .6); box('kw', (40, .3, 26), (0, 22, 4), kw); box('kb', (40, 24, .2), (0, 12, -7), mat('kb', '#7a5636', .35, coat=.3)); hz = mat('hz', '#f0e8da', .4); [box('ks', (2.7, 1.2, 3.8), (-10 + 2.8 * i, 21, 9), hz, .06) for i in range(8)]; box('kp', (24, 1.8, .3), (0, 20.6, 2.2), mat('kp', '#5a3b25', .3, coat=.4), .05); [box('ku', (2.7, 1.6, 5.0), (-10 + 2.8 * i, 20.8, -.5), mat('hz2', '#38594f', .4), .06) for i in range(8)]
    wl, _ = emis('lampe', '#ffc270', 22)
    for x in (-5.5, -1.2, 3.1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.55, location=(x, 15, 10.2)); bpy.context.object.data.materials.append(wl)
    area('kl', (-2, 12, 11), (0, 16, 2), 6, 2200, (1, .72, .42)); area('kf', (-3, 10, 5), (0, 1, 1), 3, 420, (1, .74, .46))
    # ---- Symbol springt vom Milchkarton ----
    lack = mat('lack', '#E01E2B', .18, coat=1.); E = symbol('oval', lack, 1.4, .055, .02)
    cam = camera(26.5, .21); EX = -.16
    def pose(t):
        a = s5(.30, 1.55, t); T0.rotation_euler = (0, 0, -1.52 * a + .03 * math.sin((t - 1.5) * 7) * ss(1.45, 1.6, t) * math.exp(-max(0, t - 1.5) * 4))
        on = ss(.42, .47, t) * (1 - .55 * ss(.50, .53, t) * (1 - ss(.57, .60, t))); lb.inputs['Emission Strength'].default_value = 7 * on; LA[0].energy = LA[1].energy = 105 * on; LA[2].energy = 120 * on
        u = s5(1.75, 2.45, t); n = Matrix.Rotation(.20, 4, 'Z'); st = Vector((-1.18, 1.35, 0)) + n @ Vector((0, -.80, 1.62)); zi_ = Vector((.30, .55, 3.66)); p = st.lerp(zi_, u); p.y -= .35 * math.sin(math.pi * u)
        E.location = p; ov = 1 + .10 * math.sin(cl((t - 2.35) / .5) * math.pi); E.scale = (max(.001, lerp(.30, 1., u) * ov if t > 1.72 else .001),) * 3; E.rotation_euler = (0, 0, lerp(.20, 0, u) + .14 * math.sin((t - 2.4) * 1.7) * ss(2.4, 2.9, t))
        k = s5(.2, 2.4, t); pos = Vector((lerp(.5, .12, k), lerp(-1.30, -1.36, k) - 4.0, lerp(1.9, 2.55, k))); look(cam, pos, (lerp(-.35, -.08, k), 2.0, lerp(1.75, 1.85, k)), 0, st.lerp(p, u))
    pose.mov = [T0, E, cam]; pose.vals = [(lb.inputs['Emission Strength'], 'default_value'), (LA[0], 'energy'), (LA[1], 'energy'), (LA[2], 'energy'), (cam.data.dof, 'focus_distance')]; pose.cam = cam
    next(o for o in bpy.data.objects if o.name == 'rueck').hide_render = True      # Kamera steht hinter der Rückwand
    for o in bpy.data.objects:
        if o.name.startswith('wand') or o.name in ('decke', 'unten'): pass
    return pose
