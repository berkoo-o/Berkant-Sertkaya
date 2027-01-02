"""2027, Stil 1: Der Kassenbon. Ein endloser Bon läuft über die dunkle Theke, jede Änderung ist ein Posten, das Ding dazu steht daneben."""
from st_gem import *
def bon():
    a = Art(80, 345, '#f6f4ee', 12); c = '#1c1c1f'; mi = lambda y, t, s, f=IT8, k=c: a.text(40, y, t, s, k, f, 'ms'); mi(34, '2027', 21); mi(42, 'Deine neue Rechnung', 5.2, IT6)
    st = lambda y: [a.rect(4 + i * 3, y, 1.8, .55, '#55555a') for i in range(24)]; st(47); y = 59
    for n, alt, neu, f in (('Medikament', 'statt 5,00', 'ab 7,50', R), ('Deutschlandticket', 'statt 63,00', '66,80', R), ('Standardbrief', 'statt 0,95', '1,15', R), ('Mindestlohn', 'statt 13,90', '14,60', '#16724a'), ('Stromsteuer', 'statt 2,05', '0,1 ct', '#16724a'), ('Spritpreis', 'ab 6.1.', 'Deckel', c)):
        a.text(4.5, y, n, 7.4, c, IT8, 'ls'); a.text(4.5, y + 14.5, alt, 5.7, '#3c3c41', IT6, 'ls'); a.text(75.5, y + 15.2, neu, 11.8, f, IT8, 'rs'); st(y + 20.5); y += 32.5
    a.bars(16, y + 4, 48, 15, 5, '#f6f4ee'); return a
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .1; cam = camera(43, .6); world(color='#1b2420', strength=.25)
    boden(mat('theke', '#16241f', .22, coat=.55, noise=.06, nscale=4)); m = print_mat('bon', bon(), .62, 0, .05, bscale=40)
    P = [(2.62, 1.02), (2.50, 1.06), (2.36, 1.02)]; P += [(2.36 - 1.0 * math.sin(u) * .9, 1.02 * (math.cos(u) * .5 + .5) ** 1.15 + .008) for u in np.linspace(.15, math.pi / 2 + 1.2, 26)][0:22]; y0 = P[-1][0]
    P = [(2.55, .93), (2.44, .97), (2.30, .93), (2.14, .80), (1.98, .60), (1.82, .38), (1.66, .20), (1.48, .09), (1.28, .035), (1.05, .012)] + [(1.05 - i * .05, .010 + .012 * math.sin(i * .17) ** 2) for i in range(1, 52)]
    o = band('bon', P, .8, m); o.location.x = 0
    # Drucker
    dk = M('druck', '#25282b', .38, coat=.25, bump=.1, bscale=300); al = M('alu', '#9ba1a6', .3, metal=1.); box('dr', (1.35, 1.35, .98), (0, 3.14, .49), dk, .09, 6); box('schlitz', (.92, .10, .035), (0, 2.53, .955), M('sw', '#060607', .5), .01); box('messer', (.94, .02, .05), (0, 2.475, .965), al, .004); cyl('led', .022, .02, (.50, 2.462, .80), leucht('led', '#37e08a', 9), (math.pi / 2, 0, 0)); box('blende', (1.1, .02, .05), (0, 2.462, .25), al, .006)
    # Gegenstände an ihren Zeilen
    me = medikament(); me.scale = (.86,) * 3; me.location = (-.76, .74, 0); me.rotation_euler.z = .38; b = brief(); b.scale = (.50,) * 3; b.location = (.84, .50, 0); b.rotation_euler = (-.16, 0, -.16); t = fahrkarte(); t.scale = (.86,) * 3; t.location = (.80, 1.16, .0); t.rotation_euler = (-.20, 0, -.16)
    mz = muenze(); r = rng(5); [setattr(kopie(mz, (-.58 + dx + r.normal(0, .004), y_ + r.normal(0, .004), i * .0256), r.uniform(0, 6)), 'name', 'mz') for dx, y_, n in ((0, .06, 11), (-.29, .12, 7), (-.10, -.24, 4)) for i in range(n)]
    g = gluehbirne(); g.scale = (.72,) * 3; g.location = (.50, -.62, .10); g.rotation_euler = (0, math.pi / 2 * .98, .9); g.location.z = .215
    area('haupt', (-2.6, 1.6, 4.2), (0, .6, 0), 1.6, 210, (1., .93, .84)); area('kante', (3.2, 3.2, 2.2), (0, .8, .2), 1.2, 110, (.72, .88, 1.)); area('front', (.6, -3.5, 3.2), (0, .3, 0), 2.5, 45, (1, .97, .93))
    def pose(t): look(cam, (.0, -2.75 - .03 * t, 3.05), (0, .52, .12), focus=(0, .45, .02))
    pose.mov = [cam]; pose.vals = []; return pose
