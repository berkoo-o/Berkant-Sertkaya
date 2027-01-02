"""Führerschein, Stil 5: Die Schilderbrücke. Autobahn im Abendlicht, über der Straße hängt ein Führerschein so groß wie ein Haus."""
from autobahn import *
from st_gem import *
from g_teile import Bau
rng = np.random.default_rng
def schild_art(px=30):
    a = Art(85.6, 54, '#e9bfc6', px)
    for i in range(46): a.line([(x, 1.2 * i + 1.7 * math.sin(x * .11 + i * .35) + .7 * math.sin(x * .31 - i * .2)) for x in np.linspace(0, 85.6, 120)], '#d9a5ae' if i % 2 else '#cdb0c8', .18)
    a.rect(0, 0, 85.6, 11, '#b23f5b'); a.text(4.5, 8.2, 'FÜHRERSCHEIN', 7.6, '#ffffff', IT8, 'ls'); a.text(81.5, 8., 'MUSTER', 4.2, '#ffffff', IT6, 'rs'); a.rect(4.5, 15, 20, 26, '#d2c0c8', .8); a.ell(14.5, 24.5, 4.8, 6.1, '#8f8192'); a.d.pieslice([5.7 * a.k, 32 * a.k, 23.3 * a.k, 56 * a.k], 180, 360, fill=hexrgb('#8f8192')); a.rect(4.5, 41, 20, 8, '#eccfd3')
    z = lambda y, n, s, g: (a.text(28.5, y, n, 3.6, '#98455c', IT6, 'ls'), mtext(a, 35.5, y, s, g, '#1d1a22', MONO, 'ls'))[1]
    z(20, '1.', 'MUSTERMANN', 4.8); z(27, '4b.', '18.01.39', 4.8); a.text(28.5, 38.6, '5.', 3.6, '#98455c', IT6, 'ls'); w = mtext(a, 34.2, 39, 'B072RRE2I', 6.9, '#1d1a22', MONO, 'ls'); z(48.5, '12.', '01.06  78  61', 4.8); a.x5 = 34.2 + w; return a
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 16; W = landschaft(s, 7.0, -27., [], sonne=1.4); su = W.su; cam = camera(50, 2.8); cam.data.clip_end = 2000; s.view_settings.exposure = .12
    pm = planke_netz(); [kopie(pm, (0, -6 + 4 * i, 0), 0, 1, 'planke') for i in range(70)]
    YB, KB_, Z0, X0 = 44., 14.6 / 85.6, 5.9, 3.4; a = schild_art(); m = print_mat('gross', a, .55, .0, .0, .10); BW, BH = 85.6 * KB_, 54 * KB_; V = [(X0 - BW / 2, YB, Z0), (X0 + BW / 2, YB, Z0), (X0 + BW / 2, YB, Z0 + BH), (X0 - BW / 2, YB, Z0 + BH)]; meshob('schild', V, [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], [0], [m])
    al = M('bruecke', '#a7adb2', .38, metal=1.); b = Bau('bruecke'); ra = M('rahm', '#d9dde0', .35, metal=.6); b.box((BW + .5, .22, .28), (X0, YB + .10, Z0 - .10), ra, .05); b.box((BW + .5, .22, .28), (X0, YB + .10, Z0 + BH + .10), ra, .05); [b.box((.28, .22, BH + .4), (X0 + q * (BW / 2 + .12), YB + .10, Z0 + BH / 2), ra, .05) for q in (-1, 1)]
    for z in (Z0 + .8, Z0 + 2.6): [b.zyl((-15.2, YB + y, z), (15.2, YB + y, z), .11, al, 12) for y in (.7, 2.1)]
    for i in range(20): x = -15.2 + i * 1.6; [b.zyl((x, YB + y, Z0 + .8), (x + 1.6 if i % 2 else x, YB + y, Z0 + 2.6), .05, al, 8) for y in (.7, 2.1)]; b.zyl((x, YB + .7, Z0 + .8), (x, YB + 2.1, Z0 + .8), .04, al, 8)
    for x in (-15.2, 15.2): [b.zyl((x, YB + y, 0), (x, YB + y, Z0 + 2.9), .20, al, 20) for y in (.7, 2.1)]; b.box((1.6, 2.6, .5), (x, YB + 1.4, .2), M('fundament', '#9c9a94', .85), .05)
    [b.zyl((X0 + x, YB + .7, Z0 + 2.6), (X0 + x, YB + .5, Z0 + BH), .08, al, 10) for x in np.linspace(-BW / 2 + 1, BW / 2 - 1, 5)]; b.fertig()
    xz = X0 - BW / 2 + a.x5 * KB_; zz = Z0 + (54 - 39) * KB_; f = text3d('5', 6.9 * KB_ * 1.9, leucht('ziffer', '#ff1206', .85), .16, .03, IT8, 'LEFT'); f.location = (xz + .02, YB - .25, zz + 6.9 * KB_ * .36)
    for x in np.linspace(-5.4, 5.4, 4): box('strahler', (.5, .35, .25), (X0 + x, YB - 1.5, Z0 - .25), al, .04)
    C = {k: auto_netz(*k) for k in (('#b4231e', 'kombi'), ('#e8ebee', 'limo'), ('#2f5f9e', 'klein'), ('#33373c', 'suv'))}; K = list(C.values())
    for k, x, y, r in ((0, 4.35, 21., 1), (1, 8.1, 34., 1), (2, 4.35, 62., 1), (3, 8.1, 84., 1), (1, 4.4, 120., 1), (3, -4.35, 30., 0), (2, -8.05, 52., 0), (1, -4.35, 75., 0), (0, -8.05, 110., 0)): kopie(K[k], (x, y, 0), math.pi if r else 0)
    area('schildlicht', (X0 - 6, YB - 16, 4), (X0, YB, Z0 + 4), 6., 5200, (1., .93, .84)); dunst(su, 560., c1=(.30, .38, .52), c2=(1.75, .92, .42), aus=[m_.name for m_ in bpy.data.materials if m_.name.startswith(('rs', 'ziffer', 'gross'))])
    def pose(t): look(cam, (2.2, -6. + 3 * t, 1.55), (3.0, 44, 7.2), focus=(3, 44, 9))
    pose.mov = [cam]; pose.vals = []; return pose
