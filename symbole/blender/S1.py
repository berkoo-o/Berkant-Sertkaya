# Stil 1 „Kassenband“: Packungen fahren auf dem Band heran, die rote Scannerlinie streift das Symbol, es springt groß heraus
from sylib import *
DUR = 4.4; V = .62          # Bandtempo (Einheiten/s)
def gurt_mat():
    m = mat('gurt', '#17181b', .55, noise=.10, nscale=9, bump=.12, bscale=160); nt, b = nodes(m); return m
def build(w, h, spp):
    s = reset(w, h, spp); r = np.random.RandomState(3); world('lobby', .22, 1.2)
    # ---- Kasse: Band, Edelstahlwangen, Theke ----
    gurt = gurt_mat(); band = box('band', (4.5, 40, .12), (0, 12, -.06), gurt, .02); naht = mat('naht', '#2a2c31', .5); NA = [box('naht', (4.48, .05, .012), (0, 0, .004), naht) for _ in range(8)]
    stahl = brushed('stahl', '#b9bec4', .26, 1, .06); dunkel = mat('dunkel', '#22262d', .4, coat=.3); hell = mat('theke', '#e9e6df', .35, coat=.4)
    for q in (-1, 1): box('wange', (.34, 40, .34), (q * 2.43, 12, .06), stahl, .05); box('theke', (3.2, 40, .2), (q * 4.2, 12, -.02), hell, .05); box('lippe', (.05, 40, .05), (q * 2.24, 12, .22), dunkel, .01)
    # ---- Scannerbügel mit roter Linie ----
    rot, rb = emis('rotlicht', '#ff1420', 26); box('buegel', (5.6, .34, .30), (0, .9, 7.55), dunkel, .08); box('led', (4.6, .05, .06), (0, .72, 7.40), rot)
    for q in (-1, 1): box('stiel', (.26, .30, 7.6), (q * 2.72, .9, 3.7), dunkel, .07)
    las = bpy.data.lights.new('las', 'AREA'); las.shape = 'RECTANGLE'; las.size = 4.6; las.size_y = .014; las.spread = math.radians(1.2); las.color = (1, .02, .03); las.energy = 0; lo = link(bpy.data.objects.new('las', las)); lo.visible_glossy = False
    # ---- Regal im Hintergrund, unscharf ----
    cols = ['#d8432f', '#f1b52a', '#2d7fc4', '#3a9a5b', '#f3efe6', '#7a4fa3', '#ee7d2b', '#1f3e6e', '#e98fa9', '#8cc152']; RM = [mat(f'r{i}', '#%02x%02x%02x' % tuple(int(v * .62 + 14) for v in hexrgb(c)), .5) for i, c in enumerate(cols)]; li, _ = emis('regallicht', '#ffd9a0', 1.5); rw = mat('regal', '#6d655b', .5)
    for k in range(5):
        z = -1.2 + k * 2.5; box('boden', (22, 1.8, .12), (0, 17.2, z), rw, .02); box('leiste', (22, .06, .07), (0, 16.25, z + 2.28), li); x = -10.8
        while x < 10.8: bw, bh = r.uniform(.5, 1.3), r.uniform(.9, 2.0); box('ware', (bw * .94, .9, bh), (x + bw / 2, 16.9, z + .06 + bh / 2), RM[r.randint(len(RM))], .03, 2); x += bw
    box('rueck', (24, .2, 16), (0, 18.3, 4), rw); box('fussboden', (60, 60, .1), (0, 20, -4), mat('fb', '#8d8a84', .25, coat=.5))
    dl, _ = emis('decke', '#fff0d8', 3)
    for i in range(3): box('decke', (5, .5, .08), (-6 + 6 * i, 13, 12.5), dl)
    # ---- Packungen (Startlage y0 bei t = 0) ----
    nud = nudelpack2(); mw = mat('kappe', '#1546a0', .3, coat=.4); ms = print_mat('mil_s', art_seite2(74, 138, '#fbfcfd', '#1546a0', 5)); mil = carton('milch', 1.48, 2.75, 1.48, print_mat('mil_f', art_milch2(), .4, .15), ms, ms, mat('mil_r', '#fbfcfd', .4, coat=.15), mw)
    tub = tubus('tube', 2.9, .40, print_mat('tub', art_tube(), .3, .5), mat('tk', '#f2f4f5', .3, coat=.4)); kae = pack('kaese', 2.6, 1.9, .32, print_mat('kae', art_kaese(), .22, .8, .10, bscale=3), side=mat('kae_s', '#ffd23f', .3, coat=.6), bevel=.07)
    klar = glas_mat('pet', '#e4f3fb', .04); etk = mat('etk', '#2d9fd6', .3, coat=.5); fl = lathe('flasche', [(.0, 0), (.40, .0), (.47, .06), (.47, .5), (.43, .58), (.47, .66), (.47, 1.0), (.475, 1.02), (.475, 1.75), (.47, 1.77), (.46, 2.05), (.30, 2.5), (.17, 2.78), (.17, 3.0)], [klar, etk], mi=[0] * 7 + [1] + [0] * 5); dk = cyl('fl_k', .20, .24, (0, 0, 3.02), mat('fk', '#1f5fae', .35, coat=.3), bevel=.03); parent(dk, fl)
    dos = box('dose', (1.9, 1.5, .8), (0, 0, .42), glas_mat('dose', '#bfe3f2', .22), .16); deck = parent(box('deckel', (2.02, 1.62, .16), (0, 0, .48), mat('deckel', '#2f9e8f', .32, coat=.4), .06), dos)
    WA = [(nud, -.60, .2, .12, 0), (mil, 1.30, 2.8, -.24, 0), (kae, -1.0, 5.2, .16, .10), (tub, .9, 6.6, .45, 0), (fl, -.2, 8.6, 0, 0), (dos, 1.1, 10.4, .2, .42)]
    # ---- Symbol, das herausspringt ----
    VV = os.environ.get('SYMV', 'C')
    if VV == 'A': E = symbol_edel('e', mat('ef', '#f4f1ea', .35, coat=.5, coat_rough=.15), emis('es', '#ff1a24', 3.0)[0], 2.05, .11, .016)          # Leuchtschild: helle Front, rot leuchtende Flanke
    if VV == 'B': E = symbol_edel('e', brushed('ef', '#c9ced4', .24, 0, .05), mat('es', '#c5161f', .16, coat=1.), 2.05, .15, .022)                  # gefräster Stahl, rote Lackflanke
    if VV == 'C': E = symbol_edel('e', glas_mat('ef', '#f0202a', .015, .86, 1.5), glas_mat('es', '#ff3a40', .03, .9, 1.5), 2.15, .20, .024)          # massives rotes Glas
    # ---- Licht ----
    a1 = area('fenster', (-6.5, -5, 7), (0, 1, 1.2), 4, 1250, (1., .93, .82)); a2 = area('kante', (6, 6, 6.5), (0, 1, 1.2), 4, 900, (.70, .84, 1.)); a3 = area('vorn', (2.5, -9, 3), (0, 0, 1.6), 5, 170, (1, .97, .92)); [setattr(a, 'visible_glossy', a is not a3) for a in (a1, a2, a3)]
    cam = camera(38, .18)
    def pose(t):
        for i, (o, x, y0, rz, z) in enumerate(WA):
            y = y0 - V * t; dz = 0; rx = 0
            if o is nud:                                        # schlägt bei 0,30 s auf, kippelt kurz nach
                f = cl(t / .30); dz = 3.4 * (1 - f * f) if t < .30 else .16 * abs(math.sin((t - .30) * 15)) * math.exp(-(t - .30) * 9); rx = .10 * (1 - f) if t < .3 else .05 * math.sin((t - .3) * 22) * math.exp(-(t - .3) * 8)
            o.location = (x, y, z + dz)
            if o is kae: o.rotation_euler = (-.30, 0, rz)       # Käse lehnt schräg am Karton
            else: o.rotation_euler = (rx, 0, rz)
        for i, n in enumerate(NA): n.location.y = (i * 4.2 - V * t) % 33.6 - 6
        k = s5(.75, 1.45, t); yN = .2 - V * t - .42; z = lerp(3.05, .10, k); on = ss(.55, .72, t) * (1 - ss(1.55, 1.8, t)); las.energy = 11 * on    # Linie wandert auf der Vorderseite von oben nach unten
        lo.location = (0, yN - 5.2, z + 1.25); lo.rotation_euler = (Vector((0, yN, z)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        u = s5(1.32, 1.95, t); ov = 1 + .10 * math.sin(cl((t - 1.85) / .5) * math.pi) * (1 - cl((t - 1.85) / .5)); start = Vector((-.23, yN - .05, .44)); ziel = Vector((.12, yN - .3, 4.36)); p = start.lerp(ziel, u); p.z += .5 * math.sin(math.pi * u)
        E.location = p; E.scale = (max(.001, lerp(.10, 1.0, u) * ov if t > 1.30 else .001),) * 3; E.rotation_euler = (0, 0, lerp(-1.5, 0, u) + .16 * math.sin((t - 1.9) * 1.6) * ss(1.9, 2.4, t))
        kf = s5(.0, 1.5, t); pos = Vector((lerp(1.9, .9, kf), lerp(-9.6, -10.6, kf) - .3 * t, lerp(2.6, 5.0, kf))); tg = Vector((lerp(-.1, .15, kf), .4 - V * t * .6, lerp(1.7, 2.35, kf))); look(cam, pos, tg, 0, (0, yN - .6 * u, 1.8))
    pose.mov = [o for o, *_ in WA] + NA + [lo, E, cam]; pose.vals = [(las, 'energy'), (cam.data.dof, 'focus_distance')]; pose.cam = cam; return pose
