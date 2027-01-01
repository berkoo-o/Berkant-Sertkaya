"""Führerschein, Stil 3: Die Karte als Stadt. Die Zahlen stehen als Häuser auf der Karte, dazwischen fahren Autos. 1 Einheit = 1 m im Modell."""
from st_gem import *
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .0; cam = camera(60, .016); cam.data.clip_start = .1; nt, bg = world(color='#cfdcea', strength=.55)
    grund = mat('grund', '#d9c3c7', .6); ro = M('rot', R, .45, coat=.2); we = mat('haus', '#f3eeea', .6, bump=.1, bscale=3); dk = M('dunkel', '#31313c', .55); K = 1.6                       # 1 mm Karte = 1,6 m
    a = Art(85.6, 54, '#e9d3d5', 40); [a.line([(x, 1.2 * i + 1.7 * math.sin(x * .11 + i * .35) + .7 * math.sin(x * .31 - i * .2)) for x in np.linspace(0, 85.6, 160)], '#dcbcc1' if i % 2 else '#d7c4d3', .12) for i in range(46)]
    a.rect(0, 0, 85.6, 8.6, '#b9546a'); W_, H_ = 85.6 * K, 54 * K; X = lambda x: (x - 42.8) * K; Y = lambda y: (27 - y) * K
    for y in (11.0, 44.0, 31.6): a.rect(0, y, 85.6, 4.2, '#55565c'); [a.rect(i * 2.4, y + 2.0, 1.2, .16, '#f2efe8') for i in range(36)]; a.rect(0, y + .12, 85.6, .10, '#e7e3da'); a.rect(0, y + 3.98, 85.6, .10, '#e7e3da')
    for x in (26.6, 79.0): a.rect(x, 11., 4.2, 37.2, '#55565c'); [a.rect(x + 2.02, 15.6 + i * 2.4, .16, 1.2, '#f2efe8') for i in range(12)]
    for y in (11.0, 44.0, 31.6): [a.rect(x, y, 4.2, 4.2, '#55565c') for x in (26.6, 79.0)]
    m = print_mat('plan', a, .55, .1); o = sheet('karte', 85.6, 54, 3.2, None, [m, M('kr', '#f0e6e8', .4, coat=.3)], .6, 1.6); o.scale = (K * 100 / 1,) * 3; o.scale = (K * 1.0 / .01 * .01 * 100 / 100 * 1,) * 3; o.scale = (100 * K / 1 / 1,) * 3 if False else (K * 100 / 1 * .01 * 100,) * 3
    o.scale = (160 * 1.0,) * 3 if False else (K * 100,) * 3; o.location.z = 0; boden(M('tisch', '#8fa3ad', .5), -2.7, 3000)
    def wort(t, x, y, g, h_, mt, feld=None):
        o = text3d(t, g * K, mt, h_ / 2, .05, IT8, 'LEFT'); o.rotation_euler = (0, 0, 0); o.location = (X(x), Y(y), h_ / 2 + .02); return o
    wort('FÜHRERSCHEIN', 4, 4.3, 6.2, 3.2, we); wort('4b', 32.5, 22.6, 9.5, 5., dk); wort('18.01.39', 46, 22.8, 8.4, 9., we); wort('5', 32.5, 40., 8.5, 5., dk); wn = wort('B072RRE2I5', 38.8, 40.1, 6.4, 9., M('tinte', '#23273a', .5, coat=.2)); bpy.context.view_layer.update(); wn.scale = (29.6 * K / wn.dimensions.x, 1.25, 1); z = wort('5', 69.4, 40.0, 11.5, 15., ro); wort('12', 32.5, 51.2, 5.6, 5., dk); wort('01.06', 42, 51.3, 5.4, 7., we); wort('78', 61, 51.3, 5.4, 7., we)
    # Passbild als Pavillon: Büste ohne Gesicht
    box('rahmen', (20 * K, 24 * K, .5), (X(14), Y(29), .25), we, .15); cyl('kopf', 4.6 * K, 2.4, (X(14), Y(24.5), 1.6), dk, bevel=.3); pr = [(-8, -7), (8, -7)] + [(8 * math.cos(u), -7 + 8.5 * math.sin(u)) for u in np.linspace(0, math.pi, 30)][1:-1]; q = shape3d('schulter', [[(x * K, y_ * K) for x, y_ in pr]], dk, 1., .9, .15); q.rotation_euler = (0, 0, 0); q.location = (X(14), Y(33), 1.4)
    r = rng(8); AU = [auto_netz(c, t, False) for c, t in (('#c7cbd0', 'limo'), ('#26435f', 'kombi'), ('#e2dccf', 'klein'), ('#7a8f86', 'suv'), ('#3b3f45', 'limo'))]; RA = auto_netz('#d3202c', 'limo', True); LK = lkw_netz('#eef0f1', '#35506e')
    for y in (11.0, 44.0, 31.6):
        for spur, rz in ((1.05, math.pi / 2), (3.1, -math.pi / 2)):
            x = r.uniform(1, 7)
            while x < 84:
                if not (abs(x - 28.7) < 4 or abs(x - 81) < 4 or (y == 44. and spur < 2 and abs(x - 50) < 9) or (y == 31.6 and spur > 2 and abs(x - 66.5) < 4)): kopie(AU[r.randint(5)], (X(x), Y(y + spur), .03), rz)
                x += r.uniform(4.5, 14)
    kopie(RA, (X(66.5), Y(31.6 + 3.1), .03), -math.pi / 2); kopie(LK, (X(50), Y(44 + 1.05), .03), math.pi / 2, 1.)
    for x in (26.6, 79.0): [kopie(AU[r.randint(5)], (X(x + (1.05 if i % 2 else 3.1)), Y(17.5 + i * 3.7 + r.uniform(-.5, .5)), .03), 0 if i % 2 else math.pi) for i in range(4)]
    bm = [baum_netz(i, 6.5, 4.6, 900, .42) for i in (1, 2, 3)]
    for x, y in [(33 + i * 3.6, 30.2) for i in range(12)] + [(33 + i * 3.6, 16.6) for i in range(12)] + [(33 + i * 4.2, 43.0) for i in range(10)] + [(5 + i * 4.5, 42.4) for i in range(5)] + [(4 + i * 4.4, 50.5) for i in range(5)]: kopie(bm[r.randint(3)], (X(x + r.uniform(-.4, .4)), Y(y + r.uniform(-.2, .2)), 0), r.uniform(0, 6), r.uniform(.6, .95))
    l = bpy.data.lights.new('sonne', 'SUN'); l.energy = 4.6; l.color = (1., .86, .68); l.angle = math.radians(1.4); so = link(bpy.data.objects.new('sonne', l)); so.rotation_euler = (Vector((0, 0, 0)) - Vector((-2.4, .9, 1.75))).to_track_quat('-Z', 'Y').to_euler()
    def pose(t): look(cam, (X(58) + 78, Y(35) - 118, 132), (X(57.5), Y(34.5), 0), focus=(X(67), Y(39), 8))
    pose.mov = [cam]; pose.vals = []; return pose
