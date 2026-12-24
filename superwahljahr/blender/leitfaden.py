# Roter Faden: eine rote Kugel zieht beim Flug von Platz zu Platz einen roten Bogen hinter sich her, landet genau vor dem nächsten Wappen, das im selben Moment aufspringt, und der Bogen läuft ihr nach und verschwindet. Nichts bleibt liegen. bauen() → R (setze, mov, vals)
import sys, types; sys.dont_write_bytecode = True; import plan
from karte_hell import *
from plan import L, STATION, WAPPEN, AN, LAND, WEG, REIHE, OBEN, ZF
RF, RK = .0105, .0300                                               # Radius von Faden und Kugel
def fuss(k): x, y, z = WAPPEN[k]; return (x + .040, y - (.074 if k == 'SL' else .086), z + .004)          # vor dem Fuß des Wappens
START = (-.30, -.98, ZF + .004); RAT_ = (plan.RATM[0] - .60, plan.RATM[1] + .10, ZF + .02)
# (von, nach, Beginn, Landung, Bogenhöhe, seitlicher Schwung)
LEG = [(START, fuss('SH'), 13.75, AN['SH'] + .62, .62, .16)] + [(fuss(a), fuss(b), WEG[a] + .02, plan.WTAB[b][-2][0] + .02, h, s) for (a, b), h, s in zip(zip(REIHE[:-1], REIHE[1:]), (.42, .40, .50, .20), (.10, -.12, .14, .05))] + [(fuss('HB'), RAT_, plan.WOANDERS + .02, plan.RAT - .95, .46, .12)]
def bahn(a, b, h, s, n=161):
    a, b = np.array(a), np.array(b); u = np.linspace(0, 1, n)[:, None]; d = b - a; q = np.array((-d[1], d[0], 0)) / np.hypot(*d[:2]); return a + d * u + np.array((0, 0, 1.)) * h * (4 * u * (1 - u)) ** .85 + q * s * np.sin(math.pi * u)
def bauen():
    R = types.SimpleNamespace(mov=[], vals=[]); m = satin('lf_rot', plan.ROT, .30, .6, .0); O = []; b = Bau('lf_kugel'); n = 28; b.dreh([(RK * math.sin(math.pi * i / n), -RK * math.cos(math.pi * i / n)) for i in range(n + 1)], (0, 0, 0), m, 48); ku = b.fertig(); R.mov.append(ku)
    for i, (a, z, t0, t1, h, s) in enumerate(LEG):
        P = bahn(a, z, h, s); S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; cu = bpy.data.curves.new(f'lf{i}', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = RF; cu.bevel_resolution = 5; cu.use_fill_caps = True; cu.materials.append(m); sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1); sp.points.foreach_set('co', np.c_[P, np.ones(len(P))].ravel()); sp.use_smooth = True
        cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = 'SPLINE'; o = link(bpy.data.objects.new(f'lf{i}', cu)); O.append((o, cu, P, S / S[-1], t0, t1)); R.mov.append(o); R.vals += [(cu, 'bevel_factor_start'), (cu, 'bevel_factor_end')]
    def lauf(x): x = cl(x); return x * x * x * (x * (6 * x - 15) + 10)
    def setze(t):
        t = t % L; ku.location = (0, 0, -9.); ku.scale = (1,) * 3
        for o, cu, P, S, t0, t1 in O:
            kopf, ende = lauf((t - t0) / (t1 - t0)), lauf((t - t0 - .42) / (t1 - t0 + .10)); an = t0 < t < t1 + .52 and kopf > .002; o.location = (0, 0, 0 if an else -9.); cu.bevel_factor_start = min(ende, .999); cu.bevel_factor_end = max(kopf, .001)
            if t0 < t < t1 + .30:
                p = np.array([np.interp(kopf, S, P[:, j]) for j in range(3)]); g = ss(t0, t0 + .12, t) * (1 - ss(t1 + .02, t1 + .22, t)); ku.location = (p[0], p[1], p[2] + RK * .8 * g); ku.scale = (max(g, .001),) * 3
    R.setze = setze; setze(0.); return R
