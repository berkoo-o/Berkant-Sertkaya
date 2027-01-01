# Sieben Stationen für beide Videos. Jede Station: Wurzel (Boden z = 0, Vorderseite −Y), anim(t) stellt alles für die Zeit t ein. mov = bewegte Objekte, vals = animierte Zahlen.
from sylib import *
from zeit import *
W0 = Vector((0, 0, 0))
class St:
    def __init__(s, name): s.r = empty(name); s.mov, s.vals, s.f = [], [], []
    def add(s, o, dyn=True): parent(o, s.r); s.mov += [o] if dyn else []; return o
    def anim(s, t): [f(t) for f in s.f]
def zeig(o, k): o.scale = (max(.001, k),) * 3
def back(u, s=1.5): u = cl(u) - 1; return 1 + (s + 1) * u ** 3 + s * u * u
def auf(t, a, d=.42): return back((t - a) / d) if t > a else 0.
def weg(t, b, d=.28): return 1 - ss(b, b + d, t)
GL = {}
def glas(c='#f0202a'):
    if c not in GL: GL[c] = (glas_mat('g' + c, c, .015, .80, 1.5, .22), glas_mat('h' + c, c, .03, .85, 1.5, .10))
    return GL[c]
def glassym(kind, size, c='#f0202a', extr=.18):
    E = symbol_edel(kind, *glas(c), size, extr * size / 2.1, .024 * size / 2.1)
    if kind == 'oval': ro = bpy.data.materials.get('ovalrot') or mat('ovalrot', '#d0121f', .3, coat=.6); [(o.data.materials.clear(), o.data.materials.append(ro), o.data.materials.append(ro), setattr(o, 'scale', (1, 1, .12)), setattr(o, 'location', (0, .03, o.location.z))) for o in E.children[1:4]]; parent(shape3d('platte', [arc(0, 0, .745, 0, 360, 90, .465)[:-1]], mat('platte', '#ffffff', .3, coat=.5), size, .02, .006), E).location = (0, .05, 0)      # helles Schild, damit die Nummer lesbar ist
    return E
def flug(s, E, t0, a, b, t1, wob=1.7, d=.62):
    """Symbol löst sich bei t0 von a, steht bis t1 bei b"""
    s.add(E); a, b = Vector(a), Vector(b)
    def f(t):
        u = s5(t0, t0 + d, t); p = a.lerp(b, u); p.z += .4 * math.sin(math.pi * u); p.y -= .5 * math.sin(math.pi * u); k = lerp(.10, 1, u) * (1 + .08 * math.sin(math.pi * cl((t - t0 - d * .85) / .45))) if t > t0 - .02 else 0
        w = weg(t, t1); E.location = p + Vector((0, 0, .8 * (1 - w))); zeig(E, k * w); E.rotation_euler = (0, 0, lerp(-1.5, 0, u) + .14 * math.sin((t - t0 - d) * wob) * ss(t0 + d, t0 + d + .5, t))
    s.f.append(f); return E
MZ = None; FH = 7.5          # Fallhöhe: Kasse von außerhalb des Bildes, im Kühlschrank nur bis unter das nächste Fach (V2 setzt sie)
def muenzmat(): 
    global MZ; MZ = MZ or mat('gold', '#f0b93c', .34, .55, noise=.06, nscale=30); return MZ
def muenze(r=.30):
    e = cyl('muenze', r, .07, W0, muenzmat(), verts=64, bevel=.014); dk = mat('golddunkel', '#7a4a0c', .35, 1.); x = text3d('€', r * 1.35, dk, .02, .003, IT8); parent(x, e); x.rotation_euler = (0, 0, 0); x.location = (0, 0, .038); g = parent(shape3d('rand', [arc(0, 0, r * .90, 0, 360, 64)[:-1], arc(0, 0, r * .84, 0, 360, 64)[:-1][::-1]], dk, 1, .012, .002), e); g.rotation_euler = (0, 0, 0); g.location = (0, 0, .034); return e
def fall(s, o, t0, x, y, z, rot, h=4.2, t1=1e9, d=.42):
    s.add(o); g = math.sin(t0 * 37) 
    def f(t):
        u = cl((t - t0) / d); b = .22 * abs(math.sin((t - t0 - d) * 11)) * math.exp(-(t - t0 - d) * 6) if t > t0 + d else 0
        o.location = (x, y, z + h * (1 - u * u) + b); o.rotation_euler = (rot[0] + 4 * (1 - u) * g, rot[1] + 3 * (1 - u), rot[2]); zeig(o, (1 if t > t0 else 0) * weg(t, t1))
    s.f.append(f); return o
def regen(s, o, t0, a, b, q, d=.62):
    """Münze löst sich vor der großen Münze und fällt im Bogen aufs Band"""
    s.add(o); a, b = Vector(a), Vector(b)
    def f(t): u = cl((t - t0) / d); p = a.lerp(b, u); p.z = lerp(a.z, b.z, u * u) + .7 * math.sin(math.pi * u) * (1 - u) + (.12 * abs(math.sin((t - t0 - d) * 12)) * math.exp(-(t - t0 - d) * 7) if t > t0 + d else 0); o.location = p; o.rotation_euler = (math.pi / 2 * (1 - u) + 9 * u * (1 - u), 5 * u * (1 - u), q); zeig(o, ss(0, .22, u))
    s.f.append(f); return o
def schild(txt, bg, fg, w=1.5, h=.52):
    a = Art(w * 50, h * 50, bg, 10); q = min(15.5, fit(a, txt, w * 50 - 12)); track(a, w * 25, h * 25 + q * .36, txt, q, fg, -.02, IT8, 'ms'); return pack('schild', w, h, .07, print_mat('sch' + txt, a, .4, .3), side=mat('schs' + txt, bg, .4), bevel=.02)
def kreuz(size=1.):
    e = empty('kreuz'); m = mat('krot', '#E01E2B', .25, coat=.8)
    for q in (-1, 1): parent(box('kr', (size * 1.3, .10 + .012 * q, size * .20), W0, m, .03, 3, (0, q * math.pi / 4, 0)), e)
    return e
# ---------- Packungen ----------
def art_keks(w=110, h=130):
    a = Art(w, h, '#f7efe0'); m = 10; W = w - 2 * m; s = fit(a, 'KEKSE', W); br = '#5a2f18'; a.rect(0, h - 58, w, 58, '#d9793a'); y = 11 + s * .727; track(a, m - .5, y, 'KEKSE', s, br); a.rect(m, y + 4, W, .55, br); track(a, m, y + 10.4, 'Mit Hafer', 5.4, br, -.01, IT6); r = np.random.RandomState(5)
    for x, y0, q in ((30, h - 34, 21), (62, h - 28, 23)):
        a.ell(x, y0, q, q, '#c08440'); a.ell(x - .6, y0 - .8, q - 1.6, q - 1.8, '#d9a35c')
        for i in range(16): z, d = r.uniform(0, 6.28), r.uniform(0, q - 4); a.ell(x + d * math.cos(z), y0 + d * math.sin(z), 1.8, 1.5, '#4a2412')
    a.rect(w - 29, h - 27, 22, 22, '#ffffff', 11); a.sym('punkt', w - 18, h - 16, 17, '#0b7a3b', '#6fbf44'); return a
def art_wurst(w=130, h=95):
    a = Art(w, h, '#8f2f2a'); m = 9; a.rect(0, 0, w, 33, '#ffffff'); track(a, m, 23.5, 'WURST', 20, '#8f2f2a'); track(a, w - m, 23.5, 'Aufschnitt', 6, '#8f2f2a', -.01, IT6, 'rs'); r = np.random.RandomState(2)
    for i in range(5):
        x = 24 + i * 17; a.ell(x, 62, 21, 21, '#f2b9ac'); a.ell(x, 62, 19.5, 19.5, '#e98f82'); [a.ell(x + r.uniform(-13, 13), 62 + r.uniform(-13, 13), 1.3, 1.1, '#f6cfc6') for _ in range(14)]
    a.rect(w - 38, h - 26, 32, 21, '#ffffff', 2.6); a.sym('oval', w - 22, h - 15.5, 17.5, '#1b2230'); return a
def art_kaese2(w=130, h=95):
    a = Art(w, h, '#f6c62f'); m = 9; a.rect(0, 0, w, 33, '#ffffff'); track(a, m, 23.5, 'KÄSE', 20, '#a86a00'); track(a, w - m, 23.5, 'In Scheiben', 6, '#a86a00', -.01, IT6, 'rs'); r = np.random.RandomState(8)
    for i in range(12): x, y, q = r.uniform(8, w - 8), r.uniform(42, h - 8), r.uniform(2.5, 7); a.ell(x, y, q, q * .92, '#dfa716'); a.ell(x + q * .12, y + q * .16, q * .84, q * .74, '#eeb923')
    a.rect(w - 38, h - 26, 32, 21, '#ffffff', 2.6); a.sym('oval', w - 22, h - 15.5, 17.5, '#1b2230'); return a
def art_joghurt(w=300, h=92):
    a = Art(w, h, '#ffffff', 8); bl = '#1d5b8f'
    for c in (.25, .75): x = w * c; a.ell(x, h + 14, 88, 34, '#a9d3ee'); a.ell(x, h + 22, 88, 34, bl); track(a, x, 33, 'JOGHURT', 21, bl, -.035, IT8, 'ms'); track(a, x, 43, 'Natur, mild', 6, bl, -.01, IT6, 'ms'); track(a, x - 30, 67, '500 g', 15, bl); a.sym('e', x + 24, 61.6, 11.5, bl)
    return a
def art_milch_edel(w=74, h=138):
    a = Art(w, h, '#0f2d24'); m = 8; W = w - 2 * m; g = '#e3c27a'; s = fit(a, 'MILCH', W); y = 12 + s * .727; track(a, m - .5, y, 'MILCH', s, g); a.rect(m, y + 4, W, .5, g); track(a, m, y + 10, 'Vom Berghof', 5, g, -.01, IT6); a.poly([(0, 108), (20, 80), (34, 98), (50, 74), (74, 104), (74, h), (0, h)], '#1d4a3a'); a.poly([(0, 122), (26, 100), (48, 120), (74, 108), (74, h), (0, h)], '#2f6b53'); a.rect(w - m - 27, h - 27, 27, 19, '#ffffff', 2.6); a.sym('oval', w - m - 13.5, h - 17.5, 15.2, '#1b2230'); return a
def milchkarton(edel=False):
    if edel: s = print_mat('mes', art_seite2(74, 138, '#0f2d24', '#e3c27a', 7)); return carton('milche', 1.48, 2.75, 1.48, print_mat('mef', art_milch_edel(), .4, .2), s, s, mat('mer', '#0f2d24', .4, coat=.2), mat('mek', '#e3c27a', .3, coat=.4))
    s = print_mat('mis', art_seite2(74, 138, '#fbfcfd', '#1546a0', 5)); return carton('milch', 1.48, 2.75, 1.48, print_mat('mif', art_milch2(), .4, .15), s, s, mat('mir', '#fbfcfd', .4, coat=.15), mat('mik', '#1546a0', .3, coat=.4))
def tube_steht(farbe, strich, name):
    """Tube steht auf der Kappe, Falz oben, Strich vorn am Falz"""
    a = Art(150, 60, '#ffffff', 8); a.poly([(0, 0), (30, 0), (30, 60), (0, 60)], farbe); a.rect(33, 0, 2.2, 60, farbe); a.text(84, 27, 'ZAHNPASTA', 12.6, farbe, IT8, 'mm'); a.text(84, 39.5, 'Minze', 6, '#6d7c82', IT6, 'mm'); a.rect(136, 21, 12, 18, strich)
    e = empty(name); o = tubus(name + '_t', 2.7, .42, print_mat(name, a, .28, .5), mat(name + 'k', farbe, .3, coat=.5), achse=True); parent(o, e); o.rotation_euler = (0, -math.pi / 2, 0); o.location = (.42, 0, 1.85); q = parent(empty('dreh'), e); o.parent = q; q.rotation_euler = (0, 0, -math.pi / 2); return e, q
# ---------- Stationen ----------
def st_nudeln():
    s = St('s0'); P = s.add(nudelpack2()); E = glassym('e', 2.15); flug(s, E, .92, (.05, -.46, .52), (.74, -.35, 4.12), 5.0); FU = nudelpack2.fuell; s.mov.append(FU); RI = ring_e(P, (.606, -.435, .508), .185)
    PN = [link(bpy.data.objects.new('raus', bpy.data.meshes[f'pn{i % 3}'])) for i in range(11)]; rn = np.random.RandomState(4); ZI = [(.95 + rn.uniform(-.34, .5), -1.00 + rn.uniform(-.34, .24), .08 + .10 * (i > 6), rn.uniform(0, 6.28)) for i in range(11)]
    for i, o in enumerate(PN):
        s.add(o); x, y, z, q = ZI[i]; st = Vector((-.6 + rn.uniform(-.4, .4), -.40, 1.75 + rn.uniform(-.4, .4)))
        def f(t, o=o, i=i, st=st, zi=Vector((x, y, z)), q=q):
            u = cl((t - (2.98 + .16 * i if i < 3 else 5.95 + .05 * i)) / .52); p = st.lerp(zi, u); p.z += 1.5 * math.sin(math.pi * u) * (1 - .3 * u); p.y -= .5 * math.sin(math.pi * u); o.location = p; o.rotation_euler = (math.pi / 2 + 5 * (1 - u), 6 * (1 - u), q); zeig(o, 1 if u > 0 else 0)
        s.f.append(f)
    durchschnitt(s, 7.45, 1.18, -.50)
    def f(t):                                      # fällt von oben, schlägt bei 0,30 s auf
        q = t if t < T - 5 else t - T; u = cl((q + .28) / .58); z = 8.2 * (1 - u ** 1.9) if q < .30 else .15 * abs(math.sin((q - .30) * 15)) * math.exp(-(q - .30) * 9); P.location = (-.60, 0, z); P.rotation_euler = (.10 * (1 - u) if q < .3 else .05 * math.sin((q - .3) * 22) * math.exp(-(q - .3) * 8), 0, .12); zeig(P, 1 if q > -.28 else 0); FU.scale = (1, 1, 1 - .05 * ss(3.0, 3.7, t) - .13 * ss(6.0, 7.0, t)); k = auf(t, .46, .30) * (1 - ss(1.25, 1.5, t)); zeig(RI, k * (1 + .10 * math.sin((t - .5) * 16)))
    s.f.append(f); return s
def ring_e(P, ort, r):
    """roter Kreis um das aufgedruckte Zeichen"""
    q = parent(empty('ring', ort), P); parent(shape3d('ringk', [arc(0, 0, r, 0, 360, 60)[:-1], arc(0, 0, r * .84, 0, 360, 60)[:-1][::-1]], emis('ringrot', '#ff0a14', 1.1)[0], 1, .008, .003), q); return q
def durchschnitt(s, t0, x0, y0, farbe='#f0a81c'):
    """drei Balken in der Farbe der Packung, unterschiedlich hoch, rote Linie mit Ø in der Mitte"""
    bm_ = mat('balkenm', farbe, .38, coat=.35); DS = s.add(text3d('Ø', .58, emis('mlinie2', '#ff0a14', 1.1)[0], .02, .004, IT8))
    for i, h in enumerate((1.05, 1.95, 1.50)):
        b = s.add(box('balken', (.34, .34, 1.), (0, 0, .5), bm_, .03)); b.data.transform(Matrix.Translation((0, 0, .5)))
        def f(t, b=b, i=i, h=h): k = auf(t, t0 + .13 * i, .5); b.location = (x0 - .46 + .46 * i, y0, 0); b.scale = (max(.001, cl(k)), max(.001, cl(k)), max(.001, h * k))
        s.f.append(f)
    L = s.add(box('mittel', (1.44, .05, .05), W0, emis('mlinie', '#ff0a14', 1.3)[0], .015))
    def f(t): u = s5(t0 + .45, t0 + .80, t); L.location = (x0 - .72 * (1 - u), y0 - .24, 1.5); L.scale = (max(.001, u),) + (1 if u > 0 else .001,) * 2; DS.location = (x0 + .92, y0 - .24, 1.5); zeig(DS, auf(t, t0 + .78, .3))
    s.f.append(f)
def st_joghurt():
    s = St('s0'); P = s.add(empty('jog')); b = lathe('becher', [(0, .02), (.62, .02), (.66, .08), (.84, 1.86), (.90, 1.88), (.90, 1.95), (.82, 1.95), (.80, 1.70)], [print_mat('jm', art_joghurt(), .35, .3)], 96); parent(b, P); b.rotation_euler = (0, 0, math.pi + .13)
    # nur die Wand trägt das Bild (V läuft über alle Ringe): Streckung auf den Wandring
    for l in b.data.uv_layers[0].data: l.uv.y = cl((l.uv.y - 2 / 7) * 7)
    ob = JI = parent(lathe('jogi', [(0, 1.76), (.45, 1.74), (.70, 1.70), (.80, 1.68)], [mat('jogw', '#fdfbf5', .35, coat=.5, bump=.25, bscale=5)], 64), P); loe = s.add(empty('loeffel')); sm = brushed('loef', '#d5d9dd', .16, 0, .03)
    lf = lathe('lk', [(0, -.10), (.10, -.085), (.17, -.04), (.20, .02), (.185, .02), (.10, -.06), (0, -.075)], [sm], 40); lf.scale = (1.0, 1.4, 1); parent(lf, loe); parent(box('stiel', (.075, 1.7, .035), (0, 1.08, .12), sm, .015, 3, (.13, 0, 0)), loe); s.mov.append(JI); kl = parent(lathe('kl', [(0, -.06), (.12, -.03), (.19, .05), (.15, .16), (.06, .22), (0, .23)], [mat('jogk', '#fffdf8', .35, coat=.5)], 40), loe); s.mov.append(kl)
    E = glassym('e', 1.9); flug(s, E, .95, (.55, -.9, 1.05), (.15, -.2, 3.75), 5.0)
    def f(t):
        P.location = (-.35, 0, 0); n2 = t > 5.2; a, b_, c = (s5(5.75, 6.25, t), s5(6.35, 6.95, t), 1 - s5(9.0, 9.4, t)) if n2 else (s5(2.55, 3.00, t), s5(3.08, 3.65, t), 1 - s5(4.55, 4.9, t)); q_ = ss(3.0, 3.3, t) * .07 + ss(6.3, 6.7, t) * .11; JI.location = (0, 0, -q_); JI.scale = (1 - .22 * q_, 1 - .22 * q_, 1); p = Vector((1.9, .2, 4.2)).lerp(Vector((-.25, -.05, 1.72)), a).lerp(Vector((.80, -.75, 2.75)), b_); loe.location = p; loe.rotation_euler = (.95 * (a - b_ * .85), 0, -.9); zeig(loe, (ss(5.7, 5.8, t) if n2 else ss(2.5, 2.6, t)) * c); zeig(kl, 1 if t > 6.32 or 3.05 < t < 5.2 else .001)
    s.f.append(f); durchschnitt(s, 7.45, 1.24, .35, '#2f86c9'); return s
def st_punkt():
    s = St('s1'); t0 = ST[1]; k = print_mat('ks2', art_seite2(40, 130, '#f7efe0', '#5a2f18', 6)); P = s.add(pack('kekse', 2.2, 2.6, .8, print_mat('kf2', art_keks(), .42, .15), side=k, top=mat('kt', '#f7efe0', .42), bevel=.015), False); P.location = (-.35, .1, 0); P.rotation_euler = (0, 0, .10)
    E = empty('punkt'); V = symbol_edel('punkt', *glas('#12a150'), 1.95, .13, .02); parent(V, E); V.children[1].data.materials[0] = glas('#8fe36a')[0]; V.children[1].data.materials[1] = glas('#8fe36a')[1]; R_ = muenze(.98); parent(R_, E); R_.rotation_euler = (math.pi / 2, 0, math.pi); R_.location = (0, .17, 0); s.add(E); a, b = Vector((.42, -.45, .45)), Vector((.05, -.35, 3.74))
    def f(t):
        u = s5(t0 + .15, t0 + .78, t); p = a.lerp(b, u); p.z += .35 * math.sin(math.pi * u); p.y -= .5 * math.sin(math.pi * u); p.x -= .32 * s5(12.95, 13.75, t); w = weg(t, ST[2] - .62); E.location = p + Vector((0, 0, .6 * (1 - w))); zeig(E, (lerp(.12, 1, u) if t > t0 + .13 else 0) * w); E.rotation_euler = (0, 0, lerp(-1.4, 0, u) + .13 * math.sin((t - t0) * 1.8) * ss(t0 + .9, t0 + 1.3, t) + math.pi * s5(12.95, 13.75, t))
    s.f.append(f); r = np.random.RandomState(3)
    for i in range(9): regen(s, muenze(.27), 13.70 + .10 * i, (r.uniform(-.7, .4), -.95, 3.5 + r.uniform(-.4, .4)), (1.42 + (.50 * (i % 3) - .50) * (1 if i < 6 else .5), -.36 + .5 * (i // 3 % 2) + r.uniform(-.05, .05), .04 + .075 * (i // 6)), r.uniform(0, 6))
    return s
def st_dreieck(pet='#ffffff', hoch=0):
    s = St('s2'); t0 = ST[2]; klar = glas_mat('pet', '#dff1fb', .03, 1., 1.33); a = Art(300, 60, '#1f86c9', 6)
    for c in (.25, .75): a.text(300 * c, 24, 'WASSER', 21, '#ffffff', IT8, 'mm'); a.text(300 * c, 44, 'Still', 8, '#ffffff', IT6, 'mm'); a.rect(300 * c - 60, 52, 120, 1, '#ffffff')
    B = s.add(empty('flasche'), False); pr = [(0, .10), (.20, .02), (.44, .0), (.52, .07), (.52, .55), (.48, .62), (.52, .70), (.52, .95), (.52, 2.05), (.48, 2.12), (.52, 2.22), (.50, 2.55), (.36, 2.95), (.19, 3.22), (.19, 3.42)]; parent(lathe('fl', pr, [klar], 80), B); parent(lathe('wa', [(0, .08), (.45, .06), (.49, .12), (.49, 2.5), (.35, 2.88), (0, 2.88)], [glas_mat('wasser', '#c4e6f8', .0, 1., 1.33)], 64), B); e = parent(lathe('et', [(.527, .98), (.527, 2.02)], [print_mat('etk2', a, .3, .5)], 80), B); e.rotation_euler = (0, 0, math.pi); parent(cyl('kap', .225, .26, (0, 0, 3.46), mat('fk', '#1f5fae', .35, coat=.3), bevel=.03), B); B.location = (-.85, .1, 0)
    E = glassym('dreieck', 2.0); flug(s, E, t0 + .30, (-.85, -.6, .4), (.46, -.35, 3.74), ST[3] - .62)
    X = s.add(text3d('PET', 1.25, mat('petm', pet, .25, coat=.8), .13, .02, IT8, 'CENTER', .98))
    def f(t): k = auf(t, 19.72, .45) * weg(t, ST[3] - .62); X.location = (.78, -.50, .50 * k + hoch * k); zeig(X, k); X.rotation_euler = (math.pi / 2, 0, -.10)
    s.f.append(f); return s
def strichplatte(c, k=1.):
    """der Farbstrich als Schild mit weißem Rand"""
    e = empty('strichp'); parent(box('spw', (.86 * k, .10, 1.10 * k), W0, mat('spweiss', '#ffffff', .3, coat=.5), .05), e); parent(box('spf', (.62 * k, .06, .86 * k), (0, -.05, 0), mat('spf' + c, c, .25, coat=.8), .03), e); return e
def st_strich():
    s = St('s3'); t0 = ST[3]; A, qa = tube_steht('#16a085', '#1fa24a', 'tg'); B, qb = tube_steht('#2f6fd0', '#101114', 'ts'); s.add(A); s.add(B); s.mov += [qa, qb]; na, nb = s.add(schild('NATUR', '#1fa24a', '#ffffff')), s.add(schild('CHEMIE', '#15161a', '#ffffff', 1.7)); X = s.add(kreuz(1.25)); st = brushed('backe', '#c3c8ce', .22, 0, .05); BK = [s.add(box('backe', (1.35, .34, .34), W0, st, .05)) for _ in range(4)]; SL = s.add(box('scan', (3.9, .03, .045), W0, emis('scanrot', '#ff0a14', 4)[0], .01))
    for x, c, a, b in ((-.88, '#1fa24a', 21.80, 24.86), (.88, '#101114', 22.02, 26.08)): flug(s, strichplatte(c), a, (x, -.28, 3.06), (x * 1.05, -.62, 4.12), b)
    def f(t):
        d = 2 * math.pi * s5(29.50, 30.55, t); u = cl((t - 28.95) / .55); SL.location = (0, -.62, lerp(3.62, 2.62, s5(0, 1, u))); SL.scale = (max(.001, ss(0, .12, u) * (1 - ss(.88, 1, u))),) + (1 if 0 < u < 1 else .001,) * 2
        for o, q, x in ((A, qa, -.88), (B, qb, .88)): o.location = (x, 0, 0); q.rotation_euler = (0, 0, -math.pi / 2 + d + .10 * (1 if x < 0 else -1) * (1 - ss(29.2, 29.4, t) * (1 - ss(30.4, 30.7, t))))
        for o, x, a in ((na, -.92, 24.93), (nb, .92, 26.15)): k = auf(t, a); u = cl((t - 27.80) / .42); o.location = (x * (1 + .9 * u), -.75 - 2.2 * u, 4.05 - 4.2 * u * u + .5 * math.sin(math.pi * u)); o.rotation_euler = (1.8 * u, 2.6 * u * (1 if x > 0 else -1), .06 * math.sin(t * 2)); zeig(o, k * (1 - ss(.75, 1, u)))
        k = auf(t, 27.66, .22) * weg(t, 28.45, .2); X.location = (0, -1.15, 3.75); zeig(X, k * 1.12)
        z = s5(29.85, 30.55, t) * (1 - s5(32.0, 32.4, t)); c = s5(30.72, 30.98, t) * (1 - s5(31.75, 32.0, t))
        for i, o in enumerate(BK): x = -.88 if i < 2 else .88; q = -1 if i % 2 else 1; o.location = (x, q * lerp(lerp(4.6, .95, z), .195, c), lerp(4.6, 3.46, z) - .17 * c); zeig(o, 1 if z > .001 else 0)
    s.f.append(f); return s
def st_glas():
    s = St('s4'); t0 = ST[4]; kl = mat('dose2', '#eef8fc', .12, coat=.6); nodes(kl)[1].inputs['Alpha'].default_value = .17; D_ = s.add(empty('dose'), False); D_.location = (-.15, .1, 0); gr = mat('deckel2', '#2f9e8f', .32, coat=.4)
    for x, y, a, b in ((0, -.75, 2.3, .06), (0, .75, 2.3, .06), (-1.12, 0, .06, 1.44), (1.12, 0, .06, 1.44)): parent(box('wand', (a, b, 1.25), (x, y, .68), kl, .02, 3), D_)
    parent(box('bod', (2.3, 1.56, .07), (0, 0, .05), kl, .02, 3), D_); parent(box('rand', (2.38, .09, .10), (0, -.77, 1.30), gr, .03), D_); parent(box('rand', (2.38, .09, .10), (0, .77, 1.30), gr, .03), D_); [parent(box('rand', (.09, 1.6, .10), (x, 0, 1.30), gr, .03), D_) for x in (-1.15, 1.15)]
    d = s.add(empty('deck')); parent(box('dk', (2.44, 1.70, .13), W0, gr, .05), d); w = mat('pr', '#ffffff', .4); q = parent(shape3d('dg', sym_glas(), w, 1.15, .004, 0), d); q.rotation_euler = (0, 0, 0); q.location = (0, 0, .072)
    E = glassym('glas', 1.52); flug(s, E, t0 + .22, (-.15, -1.0, 1.6), (.0, -1.0, 4.07), 37.55)
    def f(t): u = s5(34.95, 35.45, t); d.location = (-.15 + 0 * u, .1 + 1.35 * u, 1.42 + .55 * u); d.rotation_euler = (lerp(.0, 1.32, u), 0, 0)
    s.f.append(f); rt = mat('tomate', '#d3241c', .18, coat=.8); gn = mat('stielg', '#3f7d2c', .6); r = np.random.RandomState(9)
    for i, (x, y, z) in enumerate(((-.70, -.30, .42), (.02, -.35, .42), (.62, -.25, .42), (-.35, .30, .42), (.40, .32, .42), (-.20, -.08, 1.0), (.48, -.02, 1.02))):
        o = empty('tom'); bpy.ops.mesh.primitive_uv_sphere_add(radius=.34, segments=40, ring_count=24); b = bpy.context.object; b.scale = (1, 1, .88); b.data.materials.append(rt); [setattr(p, 'use_smooth', True) for p in b.data.polygons]; parent(b, o)
        for k in range(5): parent(box('bl', (.05, .20, .02), (.09 * math.sin(k * 1.257), .09 * math.cos(k * 1.257), .305), gn, .008, 2, (-.25, 0, -k * 1.257)), o)
        fall(s, o, 35.62 + .13 * i, x - .15, y + .1, z, (r.uniform(-.4, .4), r.uniform(-.3, .3), r.uniform(0, 6)), FH - z)
    sp = s.add(empty('spuel')); we = mat('spw', '#f6f8fa', .3, coat=.4); bl = mat('spb', '#2f86d6', .25, coat=.5); parent(box('sk', (1.95, .14, 1.95), W0, we, .10), sp); parent(shape3d('teller', [arc(0, -.16, .56, 0, 360, 60)[:-1], arc(0, -.16, .44, 0, 360, 60)[:-1][::-1]], bl, 1, .02, .006), sp).location = (0, -.09, 0); parent(shape3d('teller2', [arc(0, -.16, .26, 0, 360, 50)[:-1]], bl, 1, .02, .006), sp).location = (0, -.09, 0)
    for x in (-.55, -.18, .18, .55): parent(shape3d('tr', [arc(x, .60, .075, 180, 360, 14) + [(x, .84)]], bl, 1, .02, .006), sp).location = (0, -.09, 0)
    K = parent(box('strich', (2.75, .12, .20), (0, -.20, 0), mat('krot2', '#E01E2B', .25, coat=.8), .03, 3, (0, math.pi / 4, 0)), sp); s.mov.append(K)
    def f(t): k = auf(t, 37.80) ; sp.location = (.05, -.95, 3.88); zeig(sp, .85 * k); sp.rotation_euler = (0, 0, .10 * math.sin((t - 37.8) * 2)); K.scale = (max(.001, s5(38.35, 38.60, t)),) + (1 if t > 38.35 else .001,) * 2
    s.f.append(f); return s
def art_app(w, h, stufe):
    a = Art(w, h, '#eef2f7', 14); a.rect(0, 0, w, 20, '#12395f'); a.text(w / 2, 11.6, 'Betriebssuche', 7.8, '#ffffff', IT8, 'mm'); a.text(4, 29.7, 'Nummer im Oval', 6, '#2f3a46', IT6, 'ls'); a.rect(4, 32.5, w - 8, 15, '#b9c3cf', 3); a.rect(4.6, 33.1, w - 9.2, 13.8, '#ffffff', 2.6)
    if stufe > 0: a.text(8, 40.2, 'BY 12345', 9.4, '#12171e', IT8, 'lm')
    a.rect(4, 52, w - 8, 14, '#E01E2B' if stufe else '#aab4bf', 3); a.text(w / 2, 59.2, 'Suchen', 8.4, '#ffffff', IT8, 'mm')
    if stufe > 1:
        a.rect(4, 71, w - 8, 54, '#ffffff', 4); X, Y = 14, 104; a.poly([(X, Y), (X, Y - 14), (X + 9, Y - 21), (X + 9, Y - 14), (X + 18, Y - 21), (X + 18, Y - 14), (X + 27, Y - 21), (X + 27, Y - 27), (X + 34, Y - 27), (X + 34, Y)], '#12395f'); [a.rect(X + 3 + 7.6 * i, Y - 9, 4.6, 5, '#ffd873') for i in range(4)]; a.text(w / 2, 114.5, 'Molkerei', 8.4, '#12171e', IT8, 'mm'); a.text(w / 2, 121.3, 'Beispiel', 4.4, '#6b7785', IT6, 'mm')
    return a
def st_oval():
    s = St('s5'); t0 = ST[5]; M = s.add(milchkarton()); me = s.add(milchkarton(True)); K = s.add(pack('kaese2', 2.05, 1.5, .28, print_mat('kk2', art_kaese2(), .26, .6), side=mat('kks', '#f6c62f', .3, coat=.5), bevel=.05)); Wu = s.add(pack('wurst', 2.05, 1.5, .28, print_mat('wu2', art_wurst(), .26, .6), side=mat('wus', '#8f2f2a', .3, coat=.5), bevel=.05))
    KB = s.add(box('klotz', (1.85, .6, 1.32), W0, mat('klotz', '#8a5d36', .6, bump=.15, bscale=12), .03)); E = glassym('oval', 1.72, extr=.15); flug(s, E, t0 + .35, (-.62, -.9, .55), (.10, -.55, 4.28), 1e9)
    def f(t): u = s5(46.38, 46.96, t); E.location = E.location.lerp(Vector((.48, -1.22, 2.46)), u); E.location.y -= .5 * math.sin(math.pi * u); zeig(E, E.scale.x * lerp(1, .30, u) * (1 - ss(46.94, 47.02, t)))
    s.f.append(f); BS, MS = s.add(schild('BILLIGMARKE', '#ffffff', '#1546a0', 1.56, .42)), s.add(schild('MARKE', '#0f2d24', '#e3c27a', 1.10, .42)); RO = []
    for o in (M, me): q = parent(empty('ro', (.31, -.752, .35)), o); parent(shape3d('rok', sym_oval(.78, .5, .10), emis('ringrot', '#ff0a14', 1.1)[0], .44, .008, .003), q); RO.append(q); s.mov.append(q)
    H_ = s.add(empty('handy')); parent(box('hk', (1.42, .13, 2.75), W0, mat('hk', '#15171b', .22, .6, coat=.6), .11, 5), H_); SC = []
    for i in range(3): o = parent(pack('sc', 1.28, 2.58, .01, print_mat(f'app{i}', art_app(64, 129, i), .12, .5, emit=.28), side=mat('scs', '#000000', .5), bevel=0), H_); o.location = (0, -.072 - .004 * i, -1.29); SC.append(o); s.mov.append(o)
    def f(t):
        h = lambda a: .42 * math.sin(math.pi * cl((t - a) / .38)); u = s5(46.05, 46.65, t); v = s5(49.0, 49.7, t); M.location = (lerp(-1.02, -1.48, u), .35, h(42.72)); KB.location = (.86 + 4.6 * s5(46.0, 46.7, t), .45, .66 + .30 * s5(46.0, 46.2, t)); zeig(KB, 1 if t < 46.75 else 0); M.rotation_euler = (0, 0, .16)
        for o, x, y, a, rz in ((K, .84, .42, 43.22, -.08), (Wu, .98, -.50, 43.76, -.14)): o.location = (x + 4.6 * s5(46.0, 46.7, t), y, h(a) + (1.34 if o is K else .01) + .30 * s5(46.0, 46.2, t)); zeig(o, 1 if t < 46.75 else 0); o.rotation_euler = (-.14, 0, rz)
        k = u * (1 - s5(ST[6] - .8, ST[6] - .3, t) * 0); H_.location = (lerp(lerp(6.0, .48, back(u, .7)), .0, v), lerp(-1.6, -.9, s5(46.5, 47.0, t)), 1.95); H_.rotation_euler = (-.10, 0, .10 * math.sin((t - 46) * 1.3) - .06); zeig(H_, 1 if u > 0 else 0)
        zeig(SC[1], 1 if t > 46.96 else 0); zeig(SC[2], 1 if t > 48.55 else 0); me.location = (lerp(-1.40, 1.50, v), lerp(1.95, .32, s5(.5, 1., v)), 0); me.rotation_euler = (0, 0, lerp(.16, -.16, v)); zeig(me, ss(48.95, 49.05, t))
        for o, x, a in ((BS, -1.44, 50.55), (MS, 1.50, 49.95)): o.location = (x, -.30, 3.62 + .03 * math.sin(t * 2 + x)); zeig(o, auf(t, a))
        for o in RO: zeig(o, auf(t, 50.95, .35) * (1 + .06 * math.sin((t - 51) * 9)))
    s.f.append(f); return s
def st_frage(ordnung=((-.95, 4.55), (.98, 4.60), (-1.0, 2.75), (1.0, 2.80), (1.0, 1.18), (-1.0, 1.22))):
    s = St('s6')
    for i, ((k, c, z), (x, h)) in enumerate(zip((('e', '#f0202a', 1.35), ('dreieck', '#f0202a', 1.35), ('punkt', '#12a150', 1.35), ('glas', '#f0202a', 1.5), ('oval', '#f0202a', 1.15), ('strich', '#1fa24a', .92)), ordnung)):
        E = s.add(glassym(k, z, c, .16) if k != 'strich' else strichplatte(c, z)); 
        if k == 'punkt': E.children[1].data.materials[0] = glas('#8fe36a')[0]; E.children[1].data.materials[1] = glas('#8fe36a')[1]
        def f(t, E=E, i=i, x=x, h=h): a = ST[6] - .25 + .16 * i; k = auf(t, a) * weg(t, 55.0 + .10 * i, .35); E.location = (x, -.5, h + .10 * math.sin(t * 1.9 + i * 1.3) + 1.2 * ss(55.0 + .1 * i, 55.4 + .1 * i, t)); zeig(E, k); E.rotation_euler = (0, 0, (.12 if k in ('oval', 'dreieck') else .30) * math.sin(t * 1.5 + i))
        s.f.append(f)
    return s
