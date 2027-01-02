"""2027, Stil 4: Die Preistafel. Tankstelle in der Dämmerung, nasser Asphalt; auf dem Preismast steht, was 2027 kostet (rot) und was es bringt (grün)."""
from autobahn import *
from sa_teile import nass_mat
from st_gem import *
rng = np.random.default_rng
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '-': 'g', ' ': ''}
def led(text, xr, z, h, an, aus, y):
    """Siebensegment-Zahl, rechtsbündig an xr, Höhe h, leicht geneigt"""
    w, d, g = h * .50, h * .125, h * .018; VA, FA, VB, FB = [], [], [], []; neig = .07; x = xr
    def seg(P, hell): V, F = (VA, FA) if hell else (VB, FB); n = len(V); V += [(px + neig * (pz - z), y, pz) for px, pz in P]; F.append(tuple(range(n, n + len(P))))
    def hor(x0, zz, l): a, b = x0 + g + d * .5, x0 + l - g - d * .5; return [(a - d / 2, zz), (a, zz - d / 2), (b, zz - d / 2), (b + d / 2, zz), (b, zz + d / 2), (a, zz + d / 2)]
    def ver(xx, z0, l): a, b = z0 + g + d * .5, z0 + l - g - d * .5; return [(xx, a - d / 2), (xx + d / 2, a), (xx + d / 2, b), (xx, b + d / 2), (xx - d / 2, b), (xx - d / 2, a)]
    for c in text[::-1]:
        if c == ',': x -= h * .06; q = d * .62; seg([(x - q * 1.2, z - h / 2 - q * 2.6), (x - q * .1, z - h / 2 - q * 2.6), (x + q, z - h / 2 - q * .6), (x + q, z - h / 2 + q), (x - q, z - h / 2 + q), (x - q, z - h / 2 - q * .7)], True); x -= h * .22; continue
        x -= w; zb, zt = z - h / 2, z + h / 2; S = {'a': hor(x, zt, w), 'd': hor(x, zb, w), 'g': hor(x, z, w), 'f': ver(x, z, h / 2), 'b': ver(x + w, z, h / 2), 'e': ver(x, zb, h / 2), 'c': ver(x + w, zb, h / 2)}
        for k, P in S.items(): seg(P, k in SEG[c])
        x -= h * .20
    for V, F, m in ((VA, FA, an), (VB, FB, aus)):
        if F: me = bpy.data.meshes.new('led'); me.from_pydata(V, [], F); me.materials.append(m); me.update(); link(bpy.data.objects.new('led', me))
ZEI = [('REZEPT', '7,50', 0), ('TICKET', '66,80', 0), ('BRIEF', '1,15', 0), ('LOHN', '14,60', 1)]
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.cycles.max_bounces = 6; su = himmel(el=2.6, rot=-24, staerke=.16, wolken=1., aerosol=2.0, sonne=.35, warm=(1., .55, .30)); cam = camera(46, 2.0); cam.data.clip_end = 2000; s.view_settings.exposure = .25
    flaeche('boden', -60, 60, -25, 60, 0, nass_mat()); flaeche('weit', -400, 400, 60, 900, -.02, mat('wiese', '#3b4226', .95))
    gra = mat('mast', '#15181c', .30, coat=.6, noise=.03, nscale=4); al = brushed('alu', '#aeb4b9', .28); sw = M('feld', '#050506', .25, coat=.8); we = leucht('weiss_l', '#fff6ea', 2.6); ro = leucht('led_rot', '#ff0e04', 1.9); gr = leucht('led_gruen', '#06ff3a', 1.15); aus = M('led_aus', '#0e0c0c', .5)
    B, H = 3.5, 6.4; box('mast', (B, .50, H), (0, 0, .25 + H / 2), gra, .09, 5); box('sockel', (B + .5, 1.1, .25), (0, 0, .125), M('beton_s', '#8b8a86', .8, bump=.3, bscale=14), .04); [box('kante', (.05, .54, H - .2), (q * (B / 2 - .03), 0, .25 + H / 2), al, .015) for q in (-1, 1)]
    ko = box('kopf', (B - .22, .06, 1.12), (0, -.25, 5.98), leucht('kopf_rot', R, 1.15), .05); t = text3d('2027', .98, leucht('kopf_w', '#ffffff', 2.2), .02, 0, IT8); t.location = (0, -.30, 5.98)
    for i, (n, p, g) in enumerate(ZEI):
        z = 4.86 - i * 1.02; box('feld', (B - .22, .05, .94), (0, -.25, z), sw, .04); t = text3d(n, .25, we, .002, 0, IT8, 'LEFT'); t.location = (-B / 2 + .24, -.285, z); led(p, B / 2 - .26, z, .58, gr if g else ro, aus, -.285)
    # Dach, Säulen, Zapfsäulen, Laden
    X0, Y0 = 6.2, 15.; box('dach', (13, 9, .75), (X0 + 1.2, Y0, 5.3), M('dachw', '#dfe3e6', .35, coat=.3), .06); box('dachband', (13.06, 9.06, .20), (X0 + 1.2, Y0, 5.18), leucht('band', R, 2.4), .02); [box('sl', (.35, .35, 5), (X0 + x, Y0 + y, 2.5), al, .03) for x in (-3, 4.5) for y in (-2, 2)]
    for x in (-3.2, 0, 3.2, 6): [box('dl', (.9, .9, .03), (X0 + x, Y0 + y, 4.91), leucht('dachlicht', '#fff1d8', 26), .0) for y in (-2.6, 0, 2.6)]
    for x in (-3, .8, 4.5): box('insel', (1.0, 4.6, .16), (X0 + x, Y0, .08), M('beton_s', '#8b8a86', .8), .03); [(box('zs', (.55, .95, 1.75), (X0 + x, Y0 + y, 1.03), M('zapf', '#e9ecee', .35, coat=.5), .05), box('zsk', (.57, .97, .38), (X0 + x, Y0 + y, 1.72), leucht('zapfkopf', R, 1.4), .04), box('zsd', (.38, .02, .22), (X0 + x, Y0 + y - .49, 1.35), leucht('anz', '#cfe6ff', 2.2), .0)) for y in (-1.3, 1.3)]
    box('laden', (16, 6, 3.6), (X0 + 3, Y0 + 13, 1.8), M('ladenw', '#c9ccd0', .5), .05); box('glasf', (14, .05, 2.5), (X0 + 3, Y0 + 9.96, 1.55), leucht('schaufenster', '#ffdca8', 3.6), .0); [box('pf', (.10, .12, 2.6), (X0 - 4 + i * 1.55, Y0 + 9.9, 1.55), gra, .01) for i in range(10)]; r = rng(3); [box('reg', (.9, .05, r.uniform(.6, 1.7)), (X0 - 3.2 + i * 1.55, Y0 + 9.92, .9), M('regal', '#3a2c1f', .8), .0) for i in range(9)]
    C = {k: auto_netz(*k) for k in (('#1c2f4a', 'kombi'), ('#d9dcdf', 'limo'), ('#8d1d22', 'klein'), ('#2b2e33', 'suv'))}; K_ = list(C.values()); V = [(K_[1], (X0 - 4.6, Y0 - .4, 0), 0.), (K_[2], (X0 + 2.5, Y0 + .8, 0), math.pi), (K_[0], (-6.0, 20, 0), .0), (K_[3], (-9.6, 31, 0), .0), (K_[1], (-9.5, 52, 0), 0.), (K_[2], (-6., 44, 0), 0.)]
    for m, p, a in V: kopie(m, p, a)
    L1, L2 = laubmat('laub', '#33411d', '#5a6128'), laubmat('laub2', '#1f2f1c', '#36492a', .2); BN = [baum_netz(i, laub=L1, H=11, B=8) for i in (1, 2)] + [baum_netz(9, H=15, B=5.5, laub=L2, form='nadel', bl=.27, blaetter=6000)]; Q = [[] for _ in BN]; [Q[int(r.integers(3))].append((r.uniform(-90, 90), r.uniform(62, 150), 0, r.uniform(0, 6), r.uniform(.7, 1.25))) for _ in range(150)]; [Q[int(r.integers(3))].append((r.uniform(-34, -14), r.uniform(18, 60), 0, r.uniform(0, 6), r.uniform(.7, 1.))) for _ in range(26)]; [streuen(f'bm{i}', b, p) for i, (b, p) in enumerate(zip(BN, Q))]
    viele('linien', [(-7.9, -7.75, y, y + 3) for y in range(-20, 60, 7)] + [(-4.1, -3.98, -25, 60)], bpy.data.materials.get('markierung') or mat('markierung', '#e9e8e2', .5), .004)
    area('kalt', (-6, -9, 7), (0, 0, 3.6), 3., 420, (.55, .72, 1.)); dunst(su, 120., c1=(.16, .20, .30), c2=(1.15, .58, .34), aus=[m.name for m in bpy.data.materials if m.name.startswith(('led', 'kopf', 'weiss_l'))])
    def pose(t): look(cam, (-2.42 + .12 * t, -14.1, 1.25), (.44, 0, 3.56), focus=(0, -.3, 4.))
    pose.mov = [cam]; pose.vals = []; return pose
