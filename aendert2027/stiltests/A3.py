"""2027, Stil 3: Das Zählwerk. Wie an einer alten Zapfsäule rollen die Ziffern in Stahl und Glas auf den neuen Preis."""
from st_gem import *
RT, BT = .40, .47                       # Radius und Breite der Zifferntrommel
def trommel_mat(name, hell=True, ziffern='0123456789'):
    """Zehn Ziffern rund um die Trommel"""
    c, t = ('#ece7da', '#17181b') if hell else ('#a51f2a', '#fff4ea'); a = Art(47, 2 * math.pi * 40, c, 7); H = 2 * math.pi * 40 / 10
    for i, z in enumerate(ziffern): a.text(23.5, H * (i + .5) + 8.2, z, 25, t, IT8, 'ms'); a.rect(0, H * i - .12, 47, .24, '#cfc8b6' if hell else '#861620')
    return print_mat(name, a, .48, .15, .03, bscale=60)
def trommel(x, z, wert, m, rand):
    """wert 0–10: die Ziffer steht vorn in der Mitte"""
    n = 120; V = [(sx * BT / 2 * .965, -RT * math.cos(TAU * i / n), -RT * math.sin(TAU * i / n)) for sx in (-1, 1) for i in range(n + 1)]; F, UV = [], []
    for i in range(n): F.append((i + 1, i, n + 1 + i, n + 2 + i)[::-1]); UV.append([(0, 1 - (i + 1) / n), (0, 1 - i / n), (1, 1 - i / n), (1, 1 - (i + 1) / n)][::-1])
    o = meshob('tr', V, F, UV, [0] * n, [m], smooth=True); o.location = (x, 0, z); o.rotation_euler.x = -TAU * (wert + .5) / 10
    for q in (-1, 1): c = cyl('rd', RT * .985, .012, (x + q * BT / 2 * .97, 0, z), rand, (0, math.pi / 2, 0), 72)
    return o
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .1; cam = camera(58, .9); world(color='#1a2226', strength=.25)
    lack = mat('lack', '#12343b', .24, coat=.9, coat_rough=.05, noise=.03, nscale=5, bump=.03, bscale=30); st = brushed('stahl', '#b3b9bd', .24); sw = M('sw', '#0a0b0c', .6); he, ro = trommel_mat('hell'), trommel_mat('rot', False); rd = M('rand', '#3a3d40', .35, metal=1.)
    Z = [(3.02, 'REZEPT', '€', [(0, 0), (7, 1), ('k', 0), (4.72, 1), (0, 0)], 0), (1.62, 'BRIEF', '€', [(0, 0), (1, 1), ('k', 0), (1, 1), (4.62, 1)], 1), (.19, 'TICKET', '€', [(6, 1), (6, 1), ('k', 0), (7.68, 1), (0, 0)], 2)]
    # Front als Platte mit Fenstern: aus Leisten gebaut
    W = 3.6; fw = 2.36; fh = .66; y = -.30; zs = [z for z, *_ in Z]; box('hinten', (W, .1, 6.6), (0, .62, 1.6), sw); hoch = 5.4; unten = -2.6
    for q in (-1, 1): box('seite', ((W - fw) / 2, .3, hoch - unten), (q * (fw + (W - fw) / 2) / 2, y + .02, (hoch + unten) / 2), lack, .0)
    kan = [hoch] + [v for z in zs for v in (z + fh / 2, z - fh / 2)] + [unten]
    for i in range(0, len(kan), 2): box('quer', (fw + .01, .3, kan[i] - kan[i + 1]), (0, y + .02, (kan[i] + kan[i + 1]) / 2), lack)
    for z, name, ein, D_, k in Z:
        x0 = -2 * BT
        for i, (v, hell) in enumerate(D_):
            if v == 'k': box('steg', (.10, .34, fh + .1), (x0 + i * BT - .0, -.10, z), sw); ko = text3d(',', .62, M('ko', '#ece7da', .5), .006, 0, IT8); ko.location = (x0 + i * BT, -.29, z + .02); continue
            trommel(x0 + i * BT + (.13 if i < 2 else -.13), z, v, ro if i == 4 else he, rd)
        for q in (-1, 1): box('rahm', (fw + .20, .09, .085), (0, -.47, z + q * (fh / 2 + .03)), st, .022, 4); box('rahm', (.085, .09, fh + .145), (q * (fw / 2 + .055), -.47, z), st, .022, 4)
        gl = box('glas', (fw, .012, fh), (0, -.455, z), glas_mat('glas', '#ffffff', .0)); gl.visible_shadow = False; [cyl('sr', .035, .03, (q * (fw / 2 + .30), -.452, z + p * .28), st, (math.pi / 2, 0, 0), bevel=.008) for q in (-1, 1) for p in (-1, 1)]
        t = text3d(name, .20, M('email', '#f2ecdc', .3, coat=.5), .006, 0, IT8, 'LEFT'); t.location = (-fw / 2 - .05, -.445, z + fh / 2 + .24); p = text3d({'REZEPT': 'statt 5,00 €', 'BRIEF': 'statt 0,95 €', 'TICKET': 'statt 63,00 €'}[name], .135, M('email2', '#9fb9bb', .4), .004, 0, IT6, 'RIGHT'); p.location = (fw / 2 + .05, -.445, z + fh / 2 + .235)
    br = box('bord', (3.1, .62, .07), (0, -.72, -1.36), st, .02); me = medikament(); me.scale = (.78,) * 3; me.location = (-.98, -.72, -1.325); me.rotation_euler.z = .30; b = brief(); b.scale = (.56,) * 3; b.location = (.02, -.66, -1.325); b.rotation_euler = (-.12, 0, .04); t = fahrkarte(); t.scale = (.80,) * 3; t.location = (.98, -.74, -1.325); t.rotation_euler = (-.20, 0, -.28)
    area('haupt', (-2.6, -4.2, 5.2), (0, 0, 1.6), 1.2, 260, (1., .93, .84)); area('kante', (3.6, -2.2, 1.5), (0, 0, 1.6), .9, 120, (.68, .86, 1.)); area('oben', (0, -1.6, 5.4), (0, -.3, 2.4), 2., 70, (1, .96, .9)); [area('innen', (0, -.25, z + fh / 2 - .03), (0, .2, z - .2), fw * .9, 3.2, (1, .90, .74), .05) for z in zs]
    def pose(t): look(cam, (1.05, -9.0, 1.45), (0.0, -.3, 1.20), focus=(0, -.40, 1.62))
    pose.mov = [cam]; pose.vals = []; return pose
