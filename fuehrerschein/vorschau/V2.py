"""Vorschau Führerschein (Karte als Stadt): Die rote 5 fällt ins Bild, die Kamera zieht auf, dann Flug zu Feld 4b. 1 Einheit = 1 m, 1 mm Karte = 1,6 m."""
from st_gem import *
from V1 import fahrt
T_AUF, T_4B, T_DAT = .32, 6.90, 8.35
K = 1.6; X = lambda x: (x - 42.8) * K; Y = lambda y: (27 - y) * K
OBEN, MITTE, UNTEN, LI, RE = 11.0, 24.6, 44.0, 26.6, 79.0
#        t    x     y    z   Abstand  Drehung  Höhe
KAM = [(-.6, 71.5, 35.5, 92, -22, 47), (0, 71.5, 35.5, 92, -22, 47), (1.35, 71., 35.2, 86, -17, 49), (3.9, 45., 24.5, 300, 20, 58), (4.9, 45., 24.5, 295, 21, 58), (7.1, 54.3, 25., 238, 9, 56), (10.2, 54.3, 24.5, 228, 4, 57), (11., 54.3, 24.5, 227, 4, 57)]
def ring(x0, y0, x1, y1, r, recht):
    """geschlossene Runde mit runden Ecken; recht=True im Uhrzeigersinn (von oben). Gibt f(s) → x, y, Richtung und die Länge"""
    x0, x1, y0, y1 = X(x0), X(x1), Y(y1), Y(y0); r *= K; P = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)): P += [(cx + r * math.cos(math.radians(a0 + 3 * i)), cy + r * math.sin(math.radians(a0 + 3 * i))) for i in range(31)]
    P = np.array(P + P[:1]); P = P[::-1] if recht else P; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = d[-1]
    def f(s): s %= L; return np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])
    def g(s, l=3.): a, b = f(s + l / 2), f(s - l / 2); m = f(s); return (a[0] + b[0] + m[0]) / 3, (a[1] + b[1] + m[1]) / 3, math.atan2(a[1] - b[1], a[0] - b[0])
    return g, L
def schluessel(st):
    k = empty('schl'); fo = M('fob', '#15171a', .32, coat=.35); parent(box('fob', (.40, .225, .07), (0, 0, 0), fo, .034, 6), k); parent(box('naht', (.405, .23, .006), (0, 0, 0), M('naht', '#9da2a7', .25, metal=1.), .003), k)
    for i, c in enumerate(('#d9dcdf', '#d9dcdf', R)): parent(cyl('kn', .036, .012, (-.11 + i * .105, 0, .036), M('kn', '#26292d', .5), bevel=.005), k); parent(cyl('kp', .010, .004, (-.11 + i * .105, 0, .0435), M('kp' + c, c, .4)), k)
    parent(box('bart', (.36, .062, .018), (.36, 0, 0), st, .006), k); [parent(box('z', (.022, .016, .02), (.30 + i * .05, .026, 0), M('sw2', '#0c0d0e', .6)), k) for i in range(5)]
    bpy.ops.mesh.primitive_torus_add(major_radius=.105, minor_radius=.009, location=(-.28, .03, -.02), major_segments=72); to = bpy.context.object; to.data.materials.append(st); parent(to, k); return k
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .0; cam = camera(60, .016); cam.data.clip_start = .5; cam.data.clip_end = 3000; world(color='#cfdcea', strength=.55)
    ro = M('rot', R, .45, coat=.2); we = mat('haus', '#f3eeea', .6, bump=.1, bscale=3); dk = M('dunkel', '#31313c', .55); ti = M('tinte', '#23273a', .5, coat=.2)
    a = Art(85.6, 54, '#e9d3d5', 40); [a.line([(x, 1.2 * i + 1.7 * math.sin(x * .11 + i * .35) + .7 * math.sin(x * .31 - i * .2)) for x in np.linspace(0, 85.6, 160)], '#dcbcc1' if i % 2 else '#d7c4d3', .12) for i in range(46)]
    a.rect(0, 0, 85.6, 8.6, '#b9546a'); As, Li = '#55565c', '#e7e3da'; r_ = 1.4
    a.rect(LI, OBEN, RE + 4.2 - LI, UNTEN + 4.2 - OBEN, As, r_ * 1.6); a.rect(LI + .10, OBEN + .10, RE + 4.0 - LI, UNTEN + 4.0 - OBEN, Li, r_ * 1.5); a.rect(LI + .2, OBEN + .2, RE + 3.8 - LI, UNTEN + 3.8 - OBEN, As, r_ * 1.4)
    for y0, y1 in ((OBEN + 4.2, MITTE), (MITTE + 4.2, UNTEN)):                                             # zwei Grundstücke mit Bordstein
        a.rect(LI + 4.0, y0 - .2, RE - LI - 3.8, y1 - y0 + .4, Li, r_); a.rect(LI + 4.1, y0 - .1, RE - LI - 4.0, y1 - y0 + .2, As, r_); a.rect(LI + 4.2, y0, RE - LI - 4.2, y1 - y0, '#ead6d7', r_)
    for y in (OBEN, MITTE, UNTEN): [a.rect(x, y + 2.02, 1.2, .16, '#f2efe8') for x in np.arange(LI + 5.4, RE - 2., 2.4)]
    for x in (LI, RE): [a.rect(x + 2.02, y, .16, 1.2, '#f2efe8') for y in list(np.arange(OBEN + 5.4, MITTE - 1.6, 2.4)) + list(np.arange(MITTE + 5.4, UNTEN - 1.6, 2.4))]
    m = print_mat('plan', a, .55, .1); o = sheet('karte', 85.6, 54, 3.2, None, [m, M('kr', '#f0e6e8', .4, coat=.3)], .6, 1.6); o.scale = (K * 100,) * 3; boden(mat('tisch', '#7f949f', .5, noise=.04, nscale=.02), -2.7, 3000)
    def wort(t, x, y, g, h_, mt): o = text3d(t, g * K, mt, h_ / 2, .05, IT8, 'LEFT'); o.rotation_euler = (0, 0, 0); o.location = (X(x), Y(y), h_ / 2 + .02); return o
    wort('FÜHRERSCHEIN', 4, 4.3, 6.2, 3.2, we); vb = wort('4b', 32.8, 19.9, 9.0, 5., dk); wort('5', 32.5, 37.4, 8.0, 5., dk); wn = wort('B072RRE2I5', 38.8, 37.5, 6.4, 9., ti); bpy.context.view_layer.update(); wn.scale = (29.6 * K / wn.dimensions.x, 1.25, 1)
    z = wort('5', 69.4, 37.0, 11.0, 15., ro); wort('12', 32.5, 51.2, 5.6, 5., dk); wort('01.06', 42, 51.3, 5.4, 7., we); wort('78', 61, 51.3, 5.4, 7., we); DA = []; f = ImageFont.truetype(IT8 if os.path.exists(IT8) else f'{D}/{IT8}', 1000); pr = wort('18.01.39', 46, 20., 8.0, 9., we); bpy.context.view_layer.update(); q = pr.dimensions.x / f.getlength('18.01.39'); bpy.data.objects.remove(pr)
    for i, c in enumerate('18.01.39'): o = wort(c, 46.5, 20., 8.0, 9., we); o.location.x += f.getlength('18.01.39'[:i]) * q; DA.append(o)
    box('rahmen', (20 * K, 24 * K, .5), (X(14), Y(29), .25), we, .15); cyl('kopf', 4.6 * K, 2.4, (X(14), Y(24.5), 1.6), dk, bevel=.3); pr = [(-8, -7), (8, -7)] + [(8 * math.cos(u), -7 + 8.5 * math.sin(u)) for u in np.linspace(0, math.pi, 30)][1:-1]; q = shape3d('schulter', [[(x * K, y_ * K) for x, y_ in pr]], dk, 1., .9, .15); q.rotation_euler = (0, 0, 0); q.location = (X(14), Y(33), 1.4)
    r = rng(8); AU = [auto_netz(c, t, False) for c, t in (('#c7cbd0', 'limo'), ('#26435f', 'kombi'), ('#e2dccf', 'klein'), ('#7a8f86', 'suv'), ('#3b3f45', 'limo'))]; RA = auto_netz('#d3202c', 'limo', True); LK = lkw_netz('#eef0f1', '#35506e')
    RI = [(ring(LI + 3.1, OBEN + 3.1, RE + 1.05, MITTE + 1.05, 2.1, True), 6.5, 11), (ring(LI + 3.1, MITTE + 3.1, RE + 1.05, UNTEN + 1.05, 2.1, True), 7.5, 13), (ring(LI + 1.05, OBEN + 1.05, RE + 3.1, UNTEN + 3.1, 3.4, False), 7.0, 17)]; FA = []
    for j, ((g, L), v, n) in enumerate(RI):
        for i in range(n): s_ = 154 - 5 * L / n if j == 2 else 0; FA.append((kopie(RA if (j, i) == (1, 3) else LK if (j, i) == (2, 5) else AU[r.randint(5)]), g, L * i / n + r.uniform(-.12, .12) * L / n * (0 if (j, i) in ((2, 4), (2, 5), (2, 6)) else 1) + s_, v, 15. if (j, i) == (2, 5) else 3.))
    bm = [baum_netz(i, 6.5, 4.6, 900, .42) for i in (1, 2, 3)]
    for x, y in [(33 + i * 3.6, 30.6) for i in range(10)] + [(33 + i * 3.6, 16.3) for i in range(12)] + [(33 + i * 4.2, 42.4) for i in range(11)] + [(5 + i * 4.5, 43.4) for i in range(5)] + [(4 + i * 4.4, 50.5) for i in range(5)]: kopie(bm[r.randint(3)], (X(x + r.uniform(-.4, .4)), Y(y + r.uniform(-.2, .2)), 0), r.uniform(0, 6), r.uniform(.55, .85))
    k = schluessel(brushed('stahl', '#c9cdd1', .2)); k.scale = (160,) * 3; k.location = (X(56), Y(-33), 4.); k.rotation_euler.z = -.30
    l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 4.6; l.color = (1., .86, .68); l.angle = math.radians(1.4); so = link(bpy.data.objects.new('sonne', l)); so.rotation_euler = (Vector((0, 0, 0)) - Vector((-2.4, .9, 1.75))).to_track_quat('-Z', 'Y').to_euler()
    kam = fahrt([(t, x, y, d, az, el) for t, x, y, d, az, el in KAM], .20); z0, v0, d0 = z.location.z, vb.location.z, DA[0].location.z; M5 = np.array([X(73), Y(33.5)])
    def huepf(t, t0, h_, d=.34): u = (t - t0) / d; return h_ * 4 * u * (1 - u) if 0 < u < 1 else (h_ * .16 * 4 * (u - 1) / .5 * (1 - (u - 1) / .5) if 1 <= u < 1.5 else 0)
    def pose(t):
        z.location.z = z0 + (17 * (1 - (max(0, t + .10) / (T_AUF + .10)) ** 2) if t < T_AUF else 0); vb.location.z = v0 + huepf(t, T_4B - .12, 4.5)
        for i, o in enumerate(DA): o.location.z = d0 + huepf(t, T_DAT + i * .07, 4.5)
        for o, g, s0, v, l in FA: x, y, a_ = g(s0 + v * t, l); q = math.hypot(x - M5[0], y - M5[1]); o.location = (x, y, .03 + (huepf(t, T_AUF + q / 260, 1.9 * cl(1.25 - q / 48), .36))); o.rotation_euler = (0, 0, a_ + math.pi / 2)
        x, y, d, az, el = kam(t); az, el = math.radians(az), math.radians(el); w_ = math.exp(-(t - T_AUF) * 6.5) * math.sin((t - T_AUF) * 58) if t > T_AUF else 0; T = Vector((X(x), Y(y), 4 + 1.0 * w_))
        look(cam, T + Vector((d * math.sin(az) * math.cos(el), -d * math.cos(az) * math.cos(el), d * math.sin(el) + .9 * w_)), T, focus=T + Vector((0, 0, 4))); cam.data.dof.aperture_fstop = .018 * (190 / d) ** .9
    pose.mov = [cam, z, vb] + DA + [f_[0] for f_ in FA]; pose.vals = [(cam.data.dof, 'focus_distance'), (cam.data.dof, 'aperture_fstop')]; return pose
