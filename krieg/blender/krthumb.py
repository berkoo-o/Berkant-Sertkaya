# Motiv fürs Thumbnail (Galerie A), freigestellt: krthumb.py <px> <spp> <ausgabe.png> – ein aufgeschnittenes Stück Autobahn mit landendem Jet, darunter die geheimen Räume
import sys; px, spp, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; sys.argv = sys.argv[:1]
from autobahn import *
import erde_teile as E, h_teile as H, d_teile as D
import figuren as FI
s = reset(px, px, spp); world('apartment', .50, 1.2)
area('l1', (-11, -16, 17), (0, 0, -2), 9, 5200, (1., .95, .88)); area('l2', (16, -8, 9), (0, 2, -3), 8, 1500, (.86, .93, 1.)); area('l3', (0, -22, -3), (0, 0, -5), 10, 900)
B, T, Z = 8.6, 12.4, -10.6                                            # halbe Breite, Tiefe, Unterkante
OBEN = (-4.95, -1.75); UNTEN = (-9.55, -6.05)                         # Fußboden und Decke der beiden Ebenen
rechteck = lambda x0, x1, z0, z1: (lambda X, Z_: (X > x0) & (X < x1) & (Z_ > z0) & (Z_ < z1))
L = [rechteck(-7.6, -1.25, OBEN[0] - .25, OBEN[1] + .25), rechteck(1.25, 7.6, OBEN[0] - .25, OBEN[1] + .25), rechteck(-7.6, 7.6, UNTEN[0] - .25, UNTEN[1] + .25), rechteck(-.74, .74, UNTEN[1] - .1, .2), rechteck(-99, 99, -.62, 9)]
o, tief = E.boden(-B - .42, B + .42, Z, L)
oben = [rechteck(-99, 99, -.62, 9)]; o2, _ = E.boden(-.3, T, Z, oben, seed=9); o2.location = (B - .02, 0, 0); o2.rotation_euler = (0, 0, math.pi / 2)
o3, _ = E.boden(0, T + .3, Z, oben, seed=12); o3.rotation_euler = (0, 0, -math.pi / 2); o3.location = (-B + .02, T, 0)
# Fahrbahn als dicke Platte, davor die Schnittkante aus Asphalt und Schotter
beton = beton_mat('beton_thumb', .56, .55); flaeche('fahrbahn', -B - .5, B + .5, -.42, T, .02, beton); box('platte', (2 * B + 1., T + .42, .42), (0, T / 2 - .21, -.20), M('plattenrand', '#9f978b', .75, bump=.3, bscale=9), .03); box('schotter', (2 * B + .9, T + .34, .34), (0, T / 2 - .17, -.58), M('schotter_t', '#7d756b', .9, bump=1., bscale=5), .02)
w = M('strich', '#f3f1ea', .5); [viele('strich', [(x0, x0 + 1.9, y - .075, y + .075) for x0 in (-7.9, -4.3, -.7, 2.9, 6.5)], w, .032) for y in (3.4,)]; viele('rand', [(-B - .5, B + .5, y - .11, y + .11) for y in (.42, 6.4)], w, .032)
pm = planke_netz(); K = []
for i, x in enumerate((-6.4, -2.4, 1.6, 5.6)): k = kopie(pm, (x, 7.5, 0), math.pi / 2, 1, 'planke'); K.append(k)
K[2].location = (1.7, 7.4, .95); K[2].rotation_euler = (.05, .13, math.pi / 2 + .04); K[1].location = (-2.35, 7.5, .42); K[1].rotation_euler = (-.03, -.07, math.pi / 2)
# offener Deckel über dem Schacht
br = M('schachtbeton', '#c9c1b3', .8, bump=.35, bscale=8); R0, z0_, z1_ = .62, UNTEN[1] - .3, .03; n_ = 40; W_ = [math.pi * i / n_ for i in range(n_ + 1)]
V = [(R0 * math.cos(q), .02 + R0 * math.sin(q), z) for z in (z0_, z1_) for q in W_]; o = meshob('rohr', V, [(i, i + 1, n_ + 2 + i, n_ + 1 + i) for i in range(n_)], [[(0, 0), (1, 0), (1, 1), (0, 1)]] * n_, [0] * n_, [br], True); [box('wange', (.16, .30, z1_ - z0_ - .1), (q * (R0 + .07), -.16, (z0_ + z1_) / 2 - .05), br, .03) for q in (-1, 1)]; box('rueck', (1.5, .3, z1_ - z0_), (0, .9, (z0_ + z1_) / 2 - .3), br, .0)
ei = M('steigeisen', '#8d9299', .35, metal=1.); [(box('sp', (.44, .05, .05), (0, R0 - .16, z), ei, .02), [box('sph', (.05, .20, .05), (q * .20, R0 - .08, z), ei, .02) for q in (-1, 1)]) for z in np.arange(z0_ + .5, -.2, .42)]
ri = cyl('kragen', .98, .10, (0, .35, .06), M('kragen', '#a9a296', .7, bump=.2, bscale=9), verts=96, bevel=.03); lo = cyl('loch', .64, .12, (0, .35, .062), M('schwarz_t', '#0a0a0b', .9), verts=96)
dk, sk_ = deckel(.46); sk_.parent = dk; dk.scale = (1.75,) * 3; dk.location = (.75, .15, 1.30); dk.rotation_euler = (.62, -.52, .2); lp = area('schl', (0, -1.6, -2.6), (0, .5, -2.8), .9, 60, (1., .93, .82), 3.2); lp.visible_camera = False
# Räume
beton_w = M('rahmen_t', '#ded7ca', .75, bump=.15, bscale=6)
E.raum('kh', -7.35, -1.5, *OBEN, 8., M('kh_wand', '#cfe0d6', .6), M('kh_boden', '#9fbfb0', .25, coat=.4), M('kh_decke', '#f1efe8', .7), .40, beton_w)
E.raum('st', 1.5, 7.35, *OBEN, 8., M('st_wand', '#77716a', .9, bump=.6, bscale=3), M('st_boden', '#8d877d', .35, coat=.3), M('st_decke', '#6c665f', .9, bump=.6, bscale=3), .40, beton_w)
E.raum('ub', -7.35, 7.35, *UNTEN, 9., M('ub_wand', '#e9e2d2', .5), M('ub_boden', '#cfc8ba', .30, coat=.3), M('ub_decke', '#b7b0a4', .7), .42, beton_w)
bn = H.bett_netz()
for i in range(3):
    for q in (-1, 1): k = kopie(bn, (-4.425 + q * 2.86, 1.1 + 2.05 * i, OBEN[0]), 0 if q < 0 else math.pi, 1.06, 'bett')
st = D.m_stahl(); nr = D.m_nummer(); f1 = D.fass_netz(st, nr); rg = D.regal_netz(D.gruen(), 1.32, .97, .60, 2.42, .16, 1.24); n = 0
for i in range(5):
    for q in (-1, 1):
        k = kopie(rg, (4.425, .55 + 1.36 * i, OBEN[0]), 0, 1.12, 'regal'); k.scale = (1.12 * q, 1.12, 1.12)
        for zz in (.16, 1.24):
            for dy in (-.31, .31): f = kopie(f1, (4.425 + q * 1.12 * 1.27, .55 + 1.36 * i + dy * 1.12, OBEN[0] + zz * 1.12), -q * math.pi / 2, 1.12, 'fass'); f.pass_index = 100 + n; n += 1
f = kopie(f1, (4.425, .55, OBEN[0]), 0, 1.35, 'fass'); f.pass_index = 265
u = E.ubahn(8.0); u.location = (0, .75, UNTEN[0] - .12); u.scale = (1., 1., .96)
lic = leucht('roehre', '#fff3dc', 9.); [box('r', (.10, 5.6, .06), (x, 3.2, z), lic, .02) for x, z in ((-4.425, OBEN[1] - .08), (4.425, OBEN[1] - .08), (-4.6, UNTEN[1] - .08), (4.6, UNTEN[1] - .08))]
for x, z, e in ((-4.425, OBEN[1] - .2, 240), (4.425, OBEN[1] - .2, 260), (-4.6, UNTEN[1] - .2, 260), (4.6, UNTEN[1] - .2, 260)): a = area('rl', (x, 2.6, z), (x, 2.6, z - 2), 1.2, e, (1., .93, .80), 5.); a.visible_camera = False
# Wartende auf dem Bahnsteig, dieselben Figuren wie im Video
for wer, lage, x, y, rz, g in (('p0', 'steht', -3.0, .9, .3, 1.), ('p4', 'steht', -4.3, 1.5, .1, 1.), ('p5', 'steht', -5.5, .8, -.2, 1.), ('p2', 'steht', -6.6, 1.7, .2, 1.), ('p6', 'steht', -3.6, 2.6, .0, 1.), ('p3', 'steht', 3.0, 1.0, -.3, 1.), ('p7', 'steht', 4.2, 1.7, -.1, 1.), ('p1', 'steht', 5.4, .9, .2, 1.), ('p8', 'steht', 6.6, 1.6, -.2, 1.), ('p9', 'steht', 3.7, 2.8, 0., 1.)):
    FI.mensch(wer, lage, (x, y, UNTEN[0]), rz, g * 1.12)
# Jet im Landeanflug
J = jet(bremse=0., brenner=0.); J.scale = (.66,) * 3; J.location = (.2, 5.0, 3.0); J.rotation_euler = (.13, .02, math.pi / 2 + .32 + math.pi)
cam = camera(85, .0); cam.data.dof.use_dof = False; look(cam, (13.5, -48, 15.0), (0, 3.0, -2.75)); s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False
s.view_settings.exposure = .0; c = s.cycles; c.denoising_use_gpu = False; bpy.context.view_layer.update(); print(round(render(out), 1), 's')
