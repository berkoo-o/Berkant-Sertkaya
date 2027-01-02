"""Vorschau 2027 (Zählwerk): Jahreszahl springt auf 2027, drei Zähler gehen an, Fahrt zum Rezept, 5,00 läuft auf 7,50. 1 Einheit = 10 cm."""
from st_gem import *
from A3 import trommel_mat, trommel
from scipy.interpolate import PchipInterpolator
T_JAHR, T_LICHT, T_ROLL = (.06, .50), (2.28, 2.60, 2.92), (7.85, 9.50)         # Zeiten in s, der Ton liest sie mit
ZR = (3.45, 1.30, -.85); ZJ = 5.20
KAM = [(-.6, 0, 4.25, 8.3, 9, 2.), (0, 0, 4.25, 8.2, 8.4, 2.), (1.25, 0, 4.15, 8.3, 6.5, 2.), (3.25, 0, 1.75, 14.6, 1., 3.), (3.6, 0, 1.75, 14.6, .5, 3.), (5.45, 0, 2.30, 8.0, -7, 3.), (8.2, 0, 2.33, 7.7, -2, 3.), (11., 0, 2.36, 7.45, 4, 3.), (12., 0, 2.36, 7.4, 5, 3.)]
def fahrt(K, s=.16):
    a = np.array(K, float); a[:, 3] = np.log(a[:, 3]); f = PchipInterpolator(a[:, 0], a[:, 1:]); u = np.linspace(-2.2, 2.2, 23); g = np.exp(-u * u / 2); g /= g.sum(); lo, hi = a[0, 0], a[-1, 0]
    def p(t): v = (f(np.clip(t + u * s, lo, hi)) * g[:, None]).sum(0); v[2] = math.exp(v[2]); return v
    return p
def raeder(c):
    """Cent-Betrag → Stellung der vier Trommeln mit Übertrag wie an einem echten Zähler"""
    w = []; x = c
    for i in range(4):
        n = math.floor(x / 10 ** i); f = (x / 10 ** i) - n if i == 0 else max(0., w[-1] % 10 - 9)
        w.append(n % 10 + f + (0 if i else 0))
    return w
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .1; cam = camera(58, .9); world(color='#1a2226', strength=.22)
    lack = mat('lack', '#12343b', .24, coat=.9, coat_rough=.05, noise=.03, nscale=5, bump=.03, bscale=30); st = brushed('stahl', '#b3b9bd', .24); sw = M('sw', '#0a0b0c', .6); he, ro = trommel_mat('hell'), trommel_mat('rot', False); rd = M('rand', '#3a3d40', .35, metal=1.); nis = M('nische', '#d8cfbf', .55)
    W, fw, y = 3.8, 2.36, -.30; hoch, unten = 6.15, -2.75; fe = [(ZJ, .96, 'j')] + [v for z in ZR for v in ((z, .66, 'f'), (z - .98, .78, 'n'))]
    box('hinten', (W, .1, hoch - unten), (0, .62, (hoch + unten) / 2), sw)
    for q in (-1, 1): box('seite', ((W - fw) / 2, .3, hoch - unten), (q * (fw + (W - fw) / 2) / 2, y + .02, (hoch + unten) / 2), lack); box('wange', (.06, .8, hoch - unten), (q * (fw / 2 + .22), .2, (hoch + unten) / 2), sw)
    kan = [hoch] + [v for z, H, _ in fe for v in (z + H / 2, z - H / 2)] + [unten]
    for i in range(0, len(kan), 2): box('quer', (fw + .01, .3, kan[i] - kan[i + 1]), (0, y + .02, (kan[i] + kan[i + 1]) / 2), lack)
    wand = mat('wand', '#1b2a30', .7, noise=.05, nscale=1.5); b_ = boden(wand, 0, 30); b_.rotation_euler.x = math.pi / 2; b_.location.y = 2.2
    J = []; TR = []
    for i, d in enumerate((2, 0, 2, 7)):                                                                 # Jahr: größere Trommeln
        o = trommel((i - 1.5) * .60 / 1.27, 0, d, ro if i == 3 else he, rd); o.scale = (1.27,) * 3; o.location = ((i - 1.5) * .60, .11, ZJ); J.append(o)
    for c in [o for o in bpy.data.objects if o.name.startswith('rd')]: c.location = (c.location.x * 1.27, .11, ZJ); c.scale = (1.27,) * 3
    def rahmen(z, H, glas=True):
        for q in (-1, 1): box('rahm', (fw + .20, .09, .085), (0, -.47, z + q * (H / 2 + .03)), st, .022, 4); box('rahm', (.085, .09, H + .145), (q * (fw / 2 + .055), -.47, z), st, .022, 4)
        if glas: gl = box('glas', (fw, .012, H), (0, -.455, z), glas_mat('glas', '#ffffff', .0)); gl.visible_shadow = False
        [cyl('sr', .035, .03, (q * (fw / 2 + .33), -.452, z + p * (H / 2 - .05)), st, (math.pi / 2, 0, 0), bevel=.008) for q in (-1, 1) for p in (-1, 1)]
    rahmen(ZJ, .96); LJ = area('jahr', (0, -.25, ZJ + .46), (0, .2, ZJ - .2), fw * .9, 5.5, (1, .90, .74), .05); LF, LN = [], []
    D_ = [('REZEPT', 'bisher 5,00 €', 500, 750), ('BRIEF', 'bisher 0,95 €', 95, 115), ('TICKET', 'bisher 63,00 €', 6300, 6680)]
    for (name, alt, c0, c1), z in zip(D_, ZR):
        rahmen(z, .66); rahmen(z - .98, .78, False); R4 = []
        for i in range(4): R4.append(trommel(-2 * BT_ + (i if i < 2 else i + 1) * BT_ + (.13 if i < 2 else -.13), z, 0, ro if i == 3 else he, rd))
        box('steg', (.10, .34, .74), (0, -.10, z), sw); ko = text3d(',', .62, M('ko', '#ece7da', .5), .006, 0, IT8); ko.location = (0, -.29, z + .02); TR.append((R4, c0, c1))
        t = text3d(name, .20, M('email', '#f2ecdc', .3, coat=.5), .006, 0, IT8, 'LEFT'); t.location = (-fw / 2 - .05, -.445, z + .58); p = text3d(alt, .135, M('email2', '#a9c3c5', .4), .004, 0, IT6, 'RIGHT'); p.location = (fw / 2 + .05, -.445, z + .575)
        box('trenn', (fw + .38, .68, .07), (0, .22, z - .50), sw); box('nboden', (fw + .38, .68, .10), (0, .22, z - .98 - .44), nis); box('nrueck', (fw + .38, .04, .86), (0, .55, z - .98), nis)
        LF.append(area('innen', (0, -.25, z + .30), (0, .2, z - .2), fw * .9, 3.2, (1, .90, .74), .05)); LN.append(area('nische', (0, -.02, z - .61), (0, .05, z - 1.4), fw * .8, 7., (1, .88, .70), .25))
    zb = [z - 1.37 for z in ZR]; dr = empty('dreh', (-.36, .06, zb[0])); m1 = medikament(); m1.scale = (.70,) * 3; parent(m1, dr); m2 = medikament(); m2.scale = (.60,) * 3; m2.location = (.42, .16, zb[0]); m2.rotation_euler.z = -.5
    b = brief(); b.scale = (.52,) * 3; b.location = (0, .05, zb[1]); b.rotation_euler = (-.10, 0, .08); k = fahrkarte(); k.scale = (1.05,) * 3; k.location = (0, .02, zb[2]); k.rotation_euler = (-.22, 0, -.12)
    area('haupt', (-2.8, -4.6, 7.0), (0, 0, 2.6), 1.4, 300, (1., .93, .84)); area('kante', (4.2, -2.4, 2.5), (0, 0, 2.4), 1.2, 170, (.62, .84, 1.)); area('oben', (0, -1.8, 8.4), (0, -.3, 4.), 2., 120, (1, .96, .9)); area('wandlicht', (0, .9, 7.5), (0, 2.2, 3.), 3., 90, (.45, .75, .9))
    eJ, eF, eN = LJ.data.energy, LF[0].data.energy, LN[0].data.energy; kam = fahrt(KAM)
    def pose(t):
        a, e = T_JAHR; u = cl((t - a + .10) / (e - a + .10)); v = 6 + 1.0 * (u ** 1.7)                     # schwer anlaufen, hart einrasten, kurz nachfedern
        if t > e: v = 7 + .055 * math.exp(-(t - e) * 11) * math.sin((t - e) * 46)
        J[3].rotation_euler.x = -TAU * (v + .5) / 10
        for i in range(3): J[i].rotation_euler.x = -TAU * ((2, 0, 2)[i] + .5 + (.012 * math.exp(-(t - e) * 12) * math.sin((t - e) * 50 + i) if t > e else 0)) / 10
        for j, (R4, c0, c1) in enumerate(TR):
            c = c0
            if j == 0: c = c0 + (c1 - c0) * (lambda q: q * q * (3 - 2 * q))(cl((t - T_ROLL[0]) / (T_ROLL[1] - T_ROLL[0])))
            w_ = raeder(c); z_ = T_LICHT[j]; zu = .05 * math.exp(-(t - z_) * 12) * math.sin((t - z_) * 48) if t > z_ else 0; en = .05 * math.exp(-(t - T_ROLL[1]) * 11) * math.sin((t - T_ROLL[1]) * 46) if j == 0 and t > T_ROLL[1] else 0
            for i, o in enumerate(R4):
                v = w_[3 - i]; n = 10 ** (3 - i); voll = math.floor(c / (n * 10))                            # volle Umdrehungen mitzählen, damit die Trommel nie zurückspringt
                o.rotation_euler.x = -TAU * (voll * 10 + v + .5 + zu + en) / 10
            an = ss(z_, z_ + .10, t) * (1 + .5 * math.exp(-max(0, t - z_) * 7)); ab = 1 - .86 * ss(3.6, 5.0, t) if j else 1.
            LF[j].data.energy = eF * (.05 + .95 * an * ab); LN[j].data.energy = eN * (.0 + 1. * an * ab)
        LJ.data.energy = eJ * (1 + .9 * (math.exp(-(t - e) * 6) if t > e else 0)) * (1 - .55 * ss(3.6, 5.0, t))
        dr.rotation_euler.z = .55 - .55 * ss(2.5, 10.5, t) - .10; x, zt, d, az, el = kam(t)
        k_ = (.030 * math.exp(-(t - e) * 7) * math.sin((t - e) * 62) if t > e else 0) + (.012 * math.exp(-(t - T_ROLL[1]) * 8) * math.sin((t - T_ROLL[1]) * 60) if t > T_ROLL[1] else 0); az, el = math.radians(az), math.radians(el)
        P = Vector((x + d * math.sin(az) * math.cos(el), -.45 - d * math.cos(az) * math.cos(el), zt + d * math.sin(el))); look(cam, P + Vector((0, 0, k_)), (x, -.45, zt + k_ * .4), focus=(x, -.40, zt))
    pose.mov = [cam, dr] + J + [o for R4, *_ in TR for o in R4]; pose.vals = [(cam.data.dof, 'focus_distance')] + [(l.data, 'energy') for l in [LJ] + LF + LN]; return pose
BT_ = .47
