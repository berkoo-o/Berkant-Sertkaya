# Video 1 „Kassenband“ in voller Länge: Die Stationen fahren auf dem Band vor, die rote Linie liest das Symbol, danach räumt das Band sie nach links ab.
from stationen import *
DUR = T; AB = 5.6
def phase(t): return sum(s5(ST[k] - WEG, ST[k], t) for k in range(1, 7)) + s5(T - 1.15, T - .30, t)
def fest(o):
    """Objekt mit Modifikatoren zu einem einfachen Netz machen (für viele Kopien)"""
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); [bpy.data.objects.remove(c) for c in list(o.children)]; bpy.data.objects.remove(o); return me
def ware():
    """zwölf erfundene Produkte fürs Regal: (Netz, Breite)"""
    L = []; D_ = [('TEE', '#1f6f54', '#f3ead6'), ('REIS', '#efe6d2', '#8a2f1f'), ('KAKAO', '#4a2a1c', '#f1c27a'), ('MEHL', '#e8eef4', '#1f4f8f'), ('SALZ', '#1d5fa8', '#ffffff'), ('LINSEN', '#b9562b', '#fff2dc'), ('KAFFEE', '#1c1c20', '#d9a14a'), ('ZUCKER', '#f3b7c4', '#8a1f45')]
    for i, (t, bg, fg) in enumerate(D_):
        w, h = [(48, 62), (44, 78), (50, 70), (52, 74), (34, 66), (46, 60), (50, 84), (48, 56)][i]; a = Art(w, h, bg, 5); W = w - 8; s = min(fit(a, t, W), 17); track(a, 4, 9 + s * .72, t, s, fg); a.rect(4, 12 + s * .72, W, .7, fg); a.ell(w / 2, h * .66, w * .30, w * .30, fg); a.ell(w / 2, h * .66, w * .22, w * .22, bg)
        L.append((fest(pack('w', w / 50, h / 50, .8, print_mat('w' + t, a, .45, .15), side=mat('ws' + t, bg, .45), bevel=.02)), w / 50))
    for t, bg, fg in (('TOMATEN', '#c5281f', '#ffffff'), ('ERBSEN', '#3b8a3f', '#ffffff'), ('MAIS', '#f0b51f', '#5a3a00')):
        a = Art(160, 56, bg, 5); [track(a, 160 * q, 32, t, 13, fg, -.03, IT8, 'ms') for q in (.25, .75)]; m = print_mat('d' + t, a, .4, .3); bl = brushed('dd' + t, '#c9cdd2', .3, 0, .05); o = lathe('do', [(0, 0), (.36, 0), (.38, .03), (.38, 1.12), (.36, 1.15), (0, 1.13)], [bl, m], 40, [0, 0, 1, 0, 0])
        for l in o.data.uv_layers[0].data: l.uv.y = cl((l.uv.y - .4) * 5)
        o.rotation_euler = (0, 0, math.pi); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); L.append((fest(o) if False else o.data, .78)); bpy.data.objects.remove(o)
    return L
def kasse(r):
    world('lobby', .22, 1.2); gurt = mat('gurt', '#17181b', .55, noise=.10, nscale=9, bump=.12, bscale=160); box('band', (4.5, 32, .12), (0, 7, -.06), gurt, .02); naht = mat('naht', '#2a2c31', .5); NA = [box('naht', (4.48, .05, .012), (0, 0, .004), naht) for _ in range(6)]
    stahl = brushed('stahl', '#b9bec4', .26, 1, .06); dunkel = mat('dunkel', '#22262d', .4, coat=.3); hell = mat('theke', '#cfc9be', .35, coat=.4)
    for q in (-1, 1): box('wange', (.34, 32, .34), (q * 2.43, 7, .06), stahl, .05); box('lippe', (.05, 32, .05), (q * 2.24, 7, .22), dunkel, .01)
    box('theke', (6, 32, .2), (5.6, 7, -.02), hell, .05); box('theke', (6, 26, .2), (-5.6, 10, -.02), hell, .05)
    rot, _ = emis('rotlicht', '#ff1420', 20); box('buegel', (5.6, .34, .30), (0, .9, 7.55), dunkel, .08); box('led', (4.6, .05, .06), (0, .72, 7.40), rot); [box('stiel', (.26, .30, 7.6), (q * 2.72, .9, 3.7), dunkel, .07) for q in (-1, 1)]
    # Kartenleser, Warentrenner, Kleinkram neben dem Band
    te = empty('leser', (3.75, 1.0, .1)); te.rotation_euler = (0, 0, -.35); parent(box('fuss', (.14, .14, 1.0), (0, .1, .5), dunkel, .03), te); parent(box('ge', (.82, .16, 1.35), (0, 0, 1.45), dunkel, .07, 4, (-.45, 0, 0)), te); parent(box('di', (.62, .02, .45), (0, -.27, 1.72), emis('disp', '#8fd3ff', .9)[0], .01, 2, (-.45, 0, 0)), te)
    for i in range(12): parent(box('ta', (.15, .04, .09), (-.2 + .2 * (i % 3), -.115 + .062 * (i // 3) * -1 + .06, 1.40 - .13 * (i // 3)), mat('ta', '#e9ecef', .5) if i < 9 else mat('tr', ('#E01E2B', '#f1b52a', '#2f9e4f')[i - 9], .4), .015, 2, (-.45, 0, 0)), te)
    kb = ['#d8432f', '#f1b52a', '#2d7fc4', '#3a9a5b', '#7a4fa3']; hb = mat('kiste', '#8a5d36', .6, bump=.15, bscale=12)
    for j in range(3):
        x, y = -3.75, 1.9 + 2.0 * j; box('kiste', (1.5, 1.6, .55), (x, y, .36), hb, .04)
        for i in range(12): box('rie', (.42, .16, .85), (x - .5 + .48 * (i % 3), y - .55 + .36 * (i // 3), .78), mat(f'ri{j}{i}', kb[(i // 3 + j) % 5], .3, coat=.5), .03, 2, (-.18, 0, r.uniform(-.06, .06)))
    # Regalwand mit echten Packungen, Preisschienen und dunkler Durchfahrt fürs Band
    li, _ = emis('regallicht', '#ffd9a0', 1.7); rw = mat('regal', '#6d655b', .5); ps = mat('schiene', '#e9e4d8', .5); WL = ware(); pz = [mat('pz1', '#ffffff', .5), mat('pz2', '#ffd84a', .5)]
    for k in range(6):
        z = -1.2 + k * 2.5; tief = k < 2; X = [(-11, -3.1), (3.1, 11)] if tief else [(-11, 11)]
        for xa, xb in X:
            box('boden', (xb - xa, 1.8, .10), ((xa + xb) / 2, 17.2, z), rw, .02); box('leiste', (xb - xa, .06, .05), ((xa + xb) / 2, 16.33, z + 2.32), li); box('schiene', (xb - xa, .05, .22), ((xa + xb) / 2, 16.27, z - .02), ps, .01); x = xa + .1
            while x < xb - 1.1:
                me, bw = WL[r.randint(len(WL))]; n = r.randint(2, 4)
                for _ in range(n):
                    if x + bw > xb: break
                    o = link(bpy.data.objects.new('ware', me)); o.location = (x + bw / 2, 16.85, z + .05); o.rotation_euler = (0, 0, r.uniform(-.05, .05)); x += bw + .03
                box('preis', (.34, .02, .16), (x - bw, 16.235, z - .02), pz[r.randint(4) == 0], .005, 2); x += .06
    box('rueck', (24, .2, 18), (0, 18.3, 5), rw); [box('pf', (.4, 1.9, 5), (q * 3.05, 17.1, 1.3), dunkel, .05) for q in (-1, 1)]; box('sturz', (6.5, 1.9, .4), (0, 17.1, 3.95), dunkel, .05); box('innen', (6, .1, 5), (0, 17.6, 1.5), mat('schwarz', '#050506', .9)); box('fussboden', (60, 60, .1), (0, 20, -4), mat('fb', '#5e5b56', .25, coat=.5)); dl, _ = emis('decke', '#fff0d8', 3)
    for i in range(3): box('decke', (5, .5, .08), (-6 + 6 * i, 13, 14.5), dl)
    las = bpy.data.lights.new('las', 'AREA'); las.shape = 'RECTANGLE'; las.size = 4.6; las.size_y = .014; las.spread = math.radians(1.2); las.color = (1, .02, .03); las.energy = 0; lo = link(bpy.data.objects.new('las', las)); lo.visible_glossy = False
    a1 = area('fenster', (-6.5, -5, 8), (0, 1, 1.6), 4, 2000, (1., .93, .82)); a2 = area('kante', (6, 6, 7.5), (0, 1, 1.4), 4, 1050, (.70, .84, 1.)); a3 = area('vorn', (2.5, -9, 3), (0, 0, 1.6), 5, 420, (1, .97, .92)); a3.visible_glossy = False; return NA, las, lo
#        Kamera: (Ort Anfang, Ziel Anfang, Ort Ende, Ziel Ende) je Station; Bild bleibt langsam in Bewegung
KA = [((.55, -10.9, 4.7), (.18, 0, 2.42), (.35, -10.1, 4.2), (.22, 0, 2.36)), ((-.7, -10.6, 4.0), (.12, 0, 2.30), (-.25, -9.7, 3.8), (.18, 0, 2.28)), ((.9, -10.9, 3.7), (.05, 0, 2.50), (.45, -10.1, 3.6), (.08, 0, 2.46)), ((-.6, -10.7, 4.3), (0, 0, 2.40), (.35, -9.9, 4.1), (0, 0, 2.36)), ((.9, -10.4, 5.0), (0, 0, 2.30), (.35, -9.9, 5.0), (0, 0, 2.30)), ((-.8, -10.9, 4.1), (.12, 0, 2.36), (.3, -10.2, 3.8), (.05, 0, 2.36)), ((.5, -11.2, 4.0), (0, 0, 2.62), (.8, -10.8, 4.0), (0, 0, 2.5))]
NAH = [(5.30, 8.75, (1.15, -8.9, 3.3), (.30, 0, 1.42)), (28.35, 31.62, (-.35, -8.3, 4.5), (0, 0, 2.08)), (46.35, 48.75, (-.95, -9.1, 3.2), (-.38, -1, 2.0))]      # Nahaufnahmen: von, bis, Ort, Ziel
START = ((1.9, -10.2, 2.9), (-.10, 0, 1.95))
def kamera(cam, t):
    def p(k, q): a, b, c, d = [Vector(v) for v in KA[k]]; e = (ST[k + 1] if k < 6 else T); u = cl((t - ST[k]) / (e - ST[k]), -.2, 1.2) if q is None else q; return a.lerp(c, u), b.lerp(d, u)
    k = max(i for i in range(7) if t >= ST[i]); P, Z = p(k, None); A, B = Vector(START[0]), Vector(START[1])
    if k == 0: u = s5(0, 1.6, t); P, Z = A.lerp(P, u), B.lerp(Z, u)
    if k < 6: u = s5(ST[k + 1] - WEG - .1, ST[k + 1] + .12, t); P2, Z2 = p(k + 1, None); P, Z = P.lerp(P2, u), Z.lerp(Z2, u)
    if k > 0: u = 1 - s5(ST[k] - WEG - .1, ST[k] + .12, t); P2, Z2 = p(k - 1, None); P, Z = P.lerp(P2, u), Z.lerp(Z2, u)
    if k == 6: u = s5(T - 1.7, T, t); P, Z = P.lerp(A, u), Z.lerp(B, u)
    for a, b, p_, z_ in NAH:
        u = s5(a, a + .75, t) * (1 - s5(b, b + .8, t)); P, Z = P.lerp(Vector(p_) + Vector((.10, .22, 0)) * (t - a), u), Z.lerp(Vector(z_), u)
    look(cam, P, Z, 0, (0, -.45, 2.2))
def build(w, h, spp):
    s = reset(w, h, spp); r = np.random.RandomState(3); NA, las, lo = kasse(r); S = [st_nudeln(), st_punkt(), st_dreieck(), st_strich(), st_glas(), st_oval(), st_frage()]; cam = camera(38, .20)
    def pose(t):
        t = t % T; ph = phase(t)
        for k, q in enumerate(S):
            e = ST[k + 1] if k < 6 else T; q.anim(t - T if (t > e + .9 and k < 6) else t)
            if k in (0, 6): u = s5(ST[1] - WEG, ST[1], t) if k == 0 else 0; q.r.location = (-9 * u, -1.8 * s5(0, .28, u), .32 * ss(0, .12, u)); q.r.rotation_euler = (0, 0, .35 * u); continue
            d = (k - ph) % 7; u = cl(7 - d); weg_ = d > 6
            if weg_: q.r.location = (-9 * u, -1.8 * s5(0, .28, u), .32 * ss(0, .12, u)); q.r.rotation_euler = (0, 0, .35 * u); zeig(q.r, 1 if u < .999 else 0)
            else: q.r.location = (0, AB * d, 0); q.r.rotation_euler = (0, 0, 0); zeig(q.r, 1 if AB * d < 16.4 else 0)
        zeig(S[0].r, 1 if t < ST[1] + .05 or t > T - 1 else 0)
        if t > T - 1: S[0].r.location = (0, 0, 0); S[0].r.rotation_euler = (0, 0, 0)
        for i, n in enumerate(NA): n.location.y = (i * AB - ph * AB + 1.6) % 33.6 - 8.6
        en = 0; z = 3
        for k in range(6):
            a = .42 if k == 0 else ST[k] - .22; u = cl((t - a) / .60)
            if 0 < u < 1: en = 15 * math.sin(math.pi * u) ** .5; z = lerp(3.1, .15, s5(0, 1, u))
        las.energy = en; lo.location = (0, -5.6, z + 1.25); lo.rotation_euler = (Vector((0, -.45, z)) - lo.location).to_track_quat('-Z', 'Y').to_euler(); kamera(cam, t)
    pose.mov = [o for q in S for o in [q.r] + q.mov] + NA + [lo, cam]; pose.vals = [(las, 'energy'), (cam.data.dof, 'focus_distance')]; pose.cam = cam; return pose
