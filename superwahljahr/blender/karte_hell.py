# Die Karte des alten Videos in Blender: helles Meer, cremeweiße Länder, fünf farbige Wahlländer als massive Blöcke mit einer Landschaft Ton in Ton
# 1 Einheit = Karteneinheit, x = Osten, y = Norden, z = oben. Jedes Wahlland hängt an GR[k] (Leerobjekt): GR[k].location.z = 0 ausgefahren, −HUBH[k] bündig mit der Karte.
import sys, os, json, zlib; sys.dont_write_bytecode = True; import plan; from plan import FARBE, CREME, ZF, HUBH, OBEN, HBF, SLF
from st_tafel_teile import *
from g_teile import Bau, G_, lage, _z, _map, _rau, _bump, _mal, _misch, _bereich
from krlib import *
from mathutils.geometry import delaunay_2d_cdt
from scipy.ndimage import distance_transform_edt, map_coordinates
WAHL = ('SH', 'NI', 'NW', 'SL', 'HB')
KA = json.load(open(f'{D}/karte.json')); LD = {q['iso'][3:]: q for q in KA['states']}
geo = lambda lo, la: (.4014 * (lo - 10.45), .64 * (la - 51.15))
HBC, SLC = np.array(plan.HBC), np.array(plan.SLC)
gross = lambda P, c, f: [tuple((np.array(q) - c) * f + c) for q in P]
def hexmix(a, b, f): a, b = hexrgb(a), hexrgb(b); return '#%02x%02x%02x' % tuple(round(x + (y - x) * f) for x, y in zip(a, b))
def innen(P, d):
    """Umriss um d nach innen (negativ: nach außen) versetzen"""
    P = np.array(P, float); fl = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); a, b = np.roll(P, 1, 0), np.roll(P, -1, 0); t = b - a; t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; n = np.stack([-t[:, 1], t[:, 0]], 1) * (1 if fl > 0 else -1); return P + n * d
def in_poly(P, R_):
    P = np.asarray(P, float); r = np.zeros(len(P), bool)
    for q in R_:
        q = np.asarray(q, float); a, b = q, np.roll(q, -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b):
            c = (y0 > P[:, 1]) != (y1 > P[:, 1])
            if c.any(): r ^= c & (P[:, 0] < (x1 - x0) * (P[:, 1] - y0) / ((y1 - y0) or 1e-12) + x0)
    return r
def ringe(k):
    R_ = [[list(map(tuple, r)) for r in p] for p in LD[k]['polys']]
    if k == 'HB': R_[0][0] = gross(R_[0][0], HBC, HBF)
    if k == 'NI': R_[0][1] = [tuple(q) for q in innen(gross(LD['HB']['polys'][0][0], HBC, HBF), -.006)][::-1]
    if k == 'SL': R_ = [[gross(r, SLC, SLF) for r in p] for p in R_]
    return R_
FL = [  # Flüsse (Länge, Breite) und Breite im Modell
 ([(9.65, 51.42), (9.52, 51.66), (9.45, 51.83), (9.36, 52.10), (9.10, 52.20), (8.92, 52.29), (9.02, 52.50), (9.21, 52.64), (9.16, 52.80), (9.23, 52.92), (9.05, 53.0), (8.80, 53.08), (8.62, 53.18), (8.48, 53.33), (8.49, 53.42), (8.50, 53.52), (8.43, 53.64), (8.2, 53.8)], .016),
 ([(7.45, 52.2), (7.32, 52.52), (7.25, 52.75), (7.39, 53.08), (7.3, 53.25), (7.15, 53.36), (6.95, 53.36)], .011),
 ([(9.15, 53.86), (9.22, 54.0), (9.40, 54.15), (9.66, 54.31), (9.95, 54.36), (10.16, 54.38), (10.3, 54.5)], .009),
 ([(14.3, 50.85), (14.0, 50.95), (13.74, 51.05), (13.3, 51.3), (13.0, 51.56), (12.65, 51.87), (12.2, 51.87), (11.7, 52.05), (11.64, 52.13), (11.9, 52.5), (12.0, 52.85), (11.5, 53.05), (10.95, 53.05), (10.6, 53.33), (10.2, 53.42), (9.9, 53.53), (9.5, 53.65), (9.3, 53.85), (8.9, 53.9), (8.4, 53.98)], .018),
 ([(8.6, 47.6), (7.6, 47.56), (7.55, 48.0), (7.8, 48.55), (8.3, 49.0), (8.45, 49.4), (8.35, 49.75), (8.27, 50.0), (7.9, 49.97), (7.6, 50.35), (7.25, 50.55), (7.1, 50.73), (6.96, 50.94), (6.86, 51.1), (6.77, 51.23), (6.70, 51.33), (6.75, 51.43), (6.68, 51.56), (6.6, 51.66), (6.42, 51.78), (6.1, 51.86)], .018),
 ([(8.5, 51.25), (8.06, 51.4), (7.75, 51.45), (7.47, 51.37), (7.2, 51.42), (7.0, 51.42), (6.75, 51.45)], .008),
 ([(8.2, 47.95), (8.9, 47.98), (9.5, 48.2), (10.0, 48.4), (10.9, 48.72), (11.45, 48.76), (12.1, 49.02), (12.6, 48.88), (13.45, 48.58), (13.9, 48.4)], .015),
 ([(11.45, 50.1), (10.9, 49.9), (10.2, 50.04), (9.93, 49.8), (9.6, 49.75), (9.15, 49.98), (8.7, 50.1), (8.27, 50.0)], .011),
 ([(14.7, 51.5), (14.75, 52.05), (14.55, 52.35), (14.4, 52.75), (14.15, 53.0), (14.4, 53.3)], .013),
 ([(8.45, 48.1), (9.0, 48.5), (9.2, 48.8), (9.2, 49.15), (8.7, 49.42), (8.45, 49.5)], .009)]
SAAR = [(7.05, 49.13), (7.0, 49.23), (6.85, 49.27), (6.75, 49.31), (6.70, 49.39), (6.64, 49.44), (6.59, 49.50), (6.62, 49.53), (6.52, 49.58)]
def glattzug(P, n=14):
    P = np.array(P); A = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.arange(n)[:, None] / n; R_ = [.5 * (2 * A[i] + (A[i + 1] - A[i - 1]) * t + (2 * A[i - 1] - 5 * A[i] + 4 * A[i + 1] - A[i + 2]) * t ** 2 + (3 * A[i] - A[i - 1] - 3 * A[i + 1] + A[i + 2]) * t ** 3) for i in range(1, len(A) - 2)]; return np.vstack(R_ + [P[-1:]])
FLG = [(glattzug([geo(*q) for q in P]), w) for P, w in FL] + [(glattzug(gross([geo(*q) for q in SAAR], SLC, SLF)), .012)]
ORTE = {
 'NI': [(9.73, 52.37, 1.), (10.52, 52.26, .7), (9.93, 51.53, .5), (8.05, 52.28, .7), (8.0, 53.14, .5), (10.41, 53.25, .5), (10.08, 52.62, .4), (7.21, 53.37, .4), (9.47, 53.60, .35), (7.32, 52.52, .4), (9.95, 52.15, .4), (8.62, 52.60, .3), (9.9, 53.0, .35), (7.9, 52.85, .3)],
 'NW': [(6.96, 50.94, 1.), (6.80, 51.23, .8), (7.01, 51.46, .8), (7.47, 51.51, .8), (7.63, 51.96, .6), (8.53, 52.02, .6), (6.12, 50.78, .5), (8.02, 50.88, .4), (7.1, 50.73, .5), (8.75, 51.72, .4), (6.45, 51.2, .4), (6.55, 51.65, .3), (8.9, 52.28, .3)],
 'SH': [(10.13, 54.32, .7), (10.69, 53.87, .6), (9.44, 54.78, .5), (9.05, 54.48, .3), (9.9, 54.08, .4), (9.1, 54.2, .3), (10.75, 54.2, .3)], 'SL': [(7.0, 49.24, .8), (6.75, 49.32, .4), (7.17, 49.35, .4), (7.05, 49.46, .3)], 'HB': [(8.80, 53.08, .5)],
 'BY': [(11.58, 48.14, 1.2), (11.08, 49.45, .9), (10.9, 48.37, .7), (12.1, 49.02, .5), (9.93, 49.8, .5), (13.45, 48.57, .4)], 'BW': [(9.18, 48.78, 1.), (8.4, 49.0, .6), (7.85, 48.0, .5), (10.0, 48.4, .4), (8.47, 49.49, .6)], 'HE': [(8.68, 50.11, 1.), (9.5, 51.31, .5), (8.77, 50.8, .3)],
 'RP': [(8.27, 49.99, .5), (7.6, 50.36, .5), (6.64, 49.75, .4), (7.77, 49.44, .4)], 'SN': [(12.37, 51.34, .9), (13.74, 51.05, .9), (12.92, 50.83, .5)], 'TH': [(11.03, 50.98, .6), (11.58, 50.93, .4)], 'ST': [(11.63, 52.13, .6), (11.97, 51.48, .6)], 'BB': [(13.06, 52.4, .5), (14.33, 51.76, .4)], 'BE': [(13.4, 52.52, 1.6)], 'MV': [(12.14, 54.09, .5), (11.41, 53.63, .5), (13.3, 53.55, .3)], 'HH': [(10.0, 53.55, 1.2)]}
ORTG = {k: [(*(tuple((np.array(geo(lo, la)) - SLC) * SLF + SLC) if k == 'SL' else geo(lo, la)), g) for lo, la, g in v] for k, v in ORTE.items()}
FREI = {k: [] for k in LD}                                                          # Kreise (x, y, r) ohne Bäume, Häuser und Hügel; füllt die Szene vor karte()

# ===================================================================== Raster: Abstand zum Rand, Flüssen und Orten, Wald
RX0, RX1, RY0, RY1, RP = -2.0, 2.0, -2.6, 2.5, 260
RA = {}
def raster():
    W, H = round((RX1 - RX0) * RP), round((RY1 - RY0) * RP); px = lambda P: [((x - RX0) * RP, (RY1 - y) * RP) for x, y in P]; ma = Image.new('L', (W, H), 0); d = ImageDraw.Draw(ma)
    for k in sorted(LD, key=lambda k: k in WAHL):
        for p in ringe(k):
            d.polygon(px(p[0]), fill=255); d.line(px(p[0] + p[0][:1]), fill=0, width=2)
    fl = Image.new('L', (W, H), 255); d = ImageDraw.Draw(fl); [d.line(px([tuple(p) for p in P]), fill=0, width=2) for P, w in FLG]; dt = lambda im: distance_transform_edt(np.asarray(im) > 127) / RP
    ns = lambda s_, sd: (lambda q: (q - q.mean()) / q.std())(zoom(gaussian_filter(np.random.default_rng(sd).normal(size=(H // 6 + 3, W // 6 + 3)), s_), 6, order=1)[:H, :W]); RA.update(rand=dt(ma), fluss=dt(fl), wald=ns(6, 6) + .45 * ns(1.6, 4))
def lies(n, x, y): return map_coordinates(RA[n], [np.atleast_1d((RY1 - np.asarray(y, float)) * RP), np.atleast_1d((np.asarray(x, float) - RX0) * RP)], order=1, mode='nearest')
BERGE = [(10.45, 51.78, .12, .075), (9.6, 51.72, .09, .028), (8.35, 51.18, .20, .070), (7.7, 50.95, .13, .042), (8.7, 51.95, .08, .026), (6.5, 50.4, .15, .040), (9.95, 50.5, .10, .045), (10.8, 50.65, .13, .050), (13.0, 50.5, .16, .052), (8.1, 48.2, .13, .072), (9.5, 48.5, .14, .040), (12.9, 49.05, .15, .060), (8.95, 49.6, .08, .030), (10.3, 54.2, .10, .012)]
def hoehe(x, y, k):
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); h = .005 + .0035 * np.sin(x * 21 + 2 * np.sin(y * 9)) * np.sin(y * 17 + x * 5)
    if k == 'SL': h = h + .035 * np.exp(-((x + 1.27) ** 2 + (y + .95) ** 2) / .012)
    for lo, la, s_, b in BERGE: cx, cy = geo(lo, la); h = h + b * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / s_ ** 2)
    a = np.clip((-1.93 - y - .16 * (x - .2) ** 2 + .10) / .30, 0, 1) * (x > -.65); g = .5 + .5 * np.sin(x * 9 + 1.4 * np.sin(y * 7)) * np.sin(y * 11 + x * 3); h = h + a * (.03 + .07 * g)          # Alpen, sanft
    h = h * np.clip(lies('rand', x, y) / .055, 0, 1) ** .8 * np.clip(lies('fluss', x, y) / .035, 0, 1) ** 1.3
    for cx, cy, r in FREI[k]: h = h * np.clip((np.hypot(x - cx, y - cy) - r) / .08, 0, 1) ** 1.2
    return h

# ===================================================================== Materialien
def satin(name, c, rough=.42, coat=.22, korn=.05):
    """satinierter Lack mit kaum sichtbarem Korn"""
    def f(nt, b):
        L = nt.links; b.inputs['Base Color'].default_value = srgb(c); o = _map(nt, (1, 1, 1), quelle='Object'); L.new(_rau(nt, o, 14., 4, .3, .7, rough - .05, rough + .06), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .22; L.new(_bump(nt, _rau(nt, o, 420., 2, .3, .7), korn, .0015), b.inputs['Normal'])
    return G_(name, f)
def feld_mat(name, c, hell, dunkel, st=1.):
    """Landschaft Ton in Ton: Felder mit feinen Furchen, dunklere Hecken, in jeder Vergrößerung scharf"""
    def f(nt, b):
        L = nt.links; N = nt.nodes; g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9.; n.inputs['Detail'].default_value = 2; L.new(g.outputs['Position'], n.inputs['Vector']); vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; L.new(n.outputs['Color'], vm.inputs[0]); vm.inputs[1].default_value = (.030, .030, 0); L.new(g.outputs['Position'], vm.inputs[2]); fl = N.new('ShaderNodeVectorMath'); fl.operation = 'MULTIPLY'; L.new(vm.outputs[0], fl.inputs[0]); fl.inputs[1].default_value = (1, 1.25, 0)
        v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 17.; L.new(fl.outputs[0], v.inputs['Vector']); e = N.new('ShaderNodeTexVoronoi'); e.feature = 'DISTANCE_TO_EDGE'; e.inputs['Scale'].default_value = 17.; L.new(fl.outputs[0], e.inputs['Vector']); sp = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], sp.inputs[0])
        def m(op, a, q, r=None):
            x = N.new('ShaderNodeMath'); x.operation = op
            for i, w in enumerate((a, q, r)):
                if w is None: continue
                if isinstance(w, (int, float)): x.inputs[i].default_value = w
                else: L.new(w, x.inputs[i])
            return x.outputs[0]
        xy = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], xy.inputs[0]); w = m('MULTIPLY', sp.outputs[1], 3.1416); ph = m('ADD', m('MULTIPLY', xy.outputs[0], m('COSINE', w, 0.)), m('MULTIPLY', xy.outputs[1], m('SINE', w, 0.))); furche = m('SINE', m('MULTIPLY', ph, m('MULTIPLY_ADD', sp.outputs[2], 220., 520.)), 0.)
        stark = _bereich(nt, sp.outputs[0], .45, .75); fa = m('ADD', _bereich(nt, sp.outputs[2], 0, 1, .34, .66), m('MULTIPLY', m('MULTIPLY', furche, stark), .02 * st)); col = _misch(nt, fa, dunkel, hell); col = _misch(nt, m('MULTIPLY', _bereich(nt, e.outputs[0], .030, .012), .22 * st), col, hexmix(dunkel, '#000000', .16)); col = _misch(nt, .30, col, c); L.new(col, b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .78; b.inputs['Sheen Weight'].default_value = .15; L.new(_bump(nt, _rau(nt, _map(nt, (1, 1, 1)), 700., 2, .3, .7), .25, .0014), b.inputs['Normal'])
    return G_(name, f)
def wasser_mat(name, c1, c2, rough=.10, st=.16, sc=16.):
    def f(nt, b):
        L = nt.links; o = _map(nt, (1, 1.5, 1)); g = _rau(nt, _map(nt, (1, 1, 1)), 1.3, 3, .3, .7); w = _rau(nt, o, sc, 4, .25, .75, verz=.9); L.new(_misch(nt, g, c1, c2), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = .6; b.inputs['Coat Roughness'].default_value = .06; L.new(_bump(nt, w, st, .008), b.inputs['Normal'])
    return G_(name, f)
def TONE(k):
    c = FARBE.get(k, CREME)
    gelb = dict(baum=[('#c98a10', '#f2bd35'), ('#d79a18', '#ffd45c'), ('#b87a0c', '#dda322')], dach='#b9790f') if k == 'NI' else {}          # Gelb mit Schwarz gemischt wird schmutzig, deshalb eigene Töne
    if k in WAHL: return dict(c=c, hell=hexmix(c, '#ffffff', .20), dunkel=hexmix(c, '#101820', .14), baum=[(hexmix(c, '#0c1a20', .26), hexmix(c, '#ffffff', .06)), (hexmix(c, '#0c1a20', .16), hexmix(c, '#ffffff', .20)), (hexmix(c, '#0c1a20', .34), hexmix(c, '#0c1a20', .08))], wand=hexmix(c, '#ffffff', .80), dach=hexmix(c, '#101820', .30), fluss=(hexmix(c, '#d8f2f7', .80), hexmix(c, '#bfe6ee', .66))) | gelb
    return dict(c=CREME, hell='#f1ebde', dunkel='#ece4d5', baum=[('#ddd5c4', '#f3eee3'), ('#e3dccd', '#f7f3ea'), ('#d6cdba', '#ece5d7')], wand='#fbf8f1', dach='#cfc3ad', fluss=('#c4dbe1', '#b3d0d8'))

# ===================================================================== Bauteile
def platte_(name, Rl, z0, z1, m, bev=.004):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; h = (z1 - z0) / 2; cu.extrude = h - bev; cu.bevel_depth = bev; cu.bevel_resolution = 3; cu.offset = -bev; cu.materials.append(m)
    for r in Rl: sp = cu.splines.new('POLY'); sp.points.add(len(r) - 1); sp.points.foreach_set('co', [c for x, y in r for c in (x, y, 0, 1)]); sp.use_cyclic_u = True
    o = link(bpy.data.objects.new(name, cu)); o.location = (0, 0, (z0 + z1) / 2); return o
def unter_sl(v, z):
    """das vergrößerte Saarland liegt über seinen Nachbarn: dort deren Gelände wegnehmen, damit nichts durch den bündigen Block sticht"""
    S = np.array(max((p[0] for p in ringe('SL')), key=len)); d = np.array([np.hypot(*(S - q).T).min() if abs(q[0] + 1.45) < .6 and abs(q[1] + 1.15) < .5 else 1. for q in v]); return np.where(in_poly(v, [S]) | (d < .012), -.0045, z * np.clip((d - .012) / .05, 0, 1))
def gelaende(k, zt, m, rand=.007, schritt=.017):
    V, F = [], []
    for p in ringe(k):
        if np.ptp(np.array(p[0]), 0).min() < .03 or p[0] in KLEIN: continue
        R_ = [innen(r, rand if i == 0 else -rand) for i, r in enumerate(p)]; B = np.concatenate(R_); lo, hi = B.min(0), B.max(0); gx, gy = np.meshgrid(np.arange(lo[0], hi[0], schritt), np.arange(lo[1], hi[1], schritt)); G = np.stack([gx.ravel() + (np.arange(gx.shape[0]) % 2 * schritt / 2).repeat(gx.shape[1]), gy.ravel()], 1); G = G[in_poly(G, R_)]; G = G[lies('rand', G[:, 0], G[:, 1]) > rand + schritt * .45] if len(G) else G
        E_, o = [], 0
        for r in R_: n = len(r); E_ += [(o + i, o + (i + 1) % n) for i in range(n)]; o += n
        P = np.concatenate([B, G]) if len(G) else B; v, _, f, _, _, _ = delaunay_2d_cdt([Vector(q) for q in P], E_, [], 0, 1e-6); v = np.array(v); f = list(f); c = np.array([v[list(t)].mean(0) for t in f]); ok = in_poly(c, R_); z = hoehe(v[:, 0], v[:, 1], k); z = z if k in WAHL else unter_sl(v, z); b_ = len(V); V += [(x, y, zt + .0012 + h) for (x, y), h in zip(v, z)]; F += [tuple(i + b_ for i in t) for t, q in zip(f, ok) if q]
    me = bpy.data.meshes.new('land_' + k); me.from_pydata(V, [], F); me.materials.append(m); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); (me.polygons and me.polygons[0].normal.z < 0) and me.flip_normals(); return link(bpy.data.objects.new('land_' + k, me))
def haus_netz(i, wand, dach):
    b = Bau(f'haus{i}'); w, d, h, g = ((1., .72, .52, .44), (1.25, .7, .5, .46), (.85, .85, .74, .40), (1.5, .74, .56, .48), (.8, .7, .62, .52), (1.1, .8, .9, .42))[i % 6]; mw, md, mf = M('kh_w' + wand, wand, .7), M('kh_d' + dach, dach, .6, bump=.25, bscale=22), M('kh_f' + dach, hexmix(dach, '#101820', .45), .2, coat=.6)
    b.box((w, d, h + .06), (0, 0, h / 2 - .01), mw, .02); b.prisma([(-d / 2, h + .02), (d / 2, h + .02), (0, h + g)], -w / 2, w / 2, mw, 'x'); u = .09; sl = g / (d / 2)
    for s_ in (-1, 1): a = np.array((0, h + g + .015)); e = np.array((s_ * (d / 2 + u), h - u * sl + .035)); n = np.array((s_ * g, d / 2)); n = n / np.linalg.norm(n) * .06; b.prisma([tuple(a), tuple(e), tuple(e + n), tuple(a + np.array((0, .074)))][::s_], -w / 2 - u, w / 2 + u, md, 'x')
    b.box((.13, .13, .34), (w * .22, d * .18, h + g * .85), mw); nx = max(2, round(w / .36)); et = 2 if h > .7 else 1
    for s_ in (-1, 1):
        for j in range(nx):
            for e in range(et): b.box((.13, .02, .16), ((j + .5) / nx * w - w / 2, s_ * (d / 2 + .003), .30 + e * .36), mf)
    return b.netz()
def kirche_netz(wand, dach):
    b = Bau('kirche'); mw, md, mf = M('kh_w' + wand, wand, .7), M('kh_d' + dach, dach, .6, bump=.25, bscale=22), M('kh_f' + dach, hexmix(dach, '#101820', .45), .2, coat=.6); b.box((1.5, .7, .8), (.5, 0, .4), mw, .02); b.prisma([(-.42, .78), (.42, .78), (0, 1.35)], -.3, 1.3, md, 'x'); b.box((.6, .6, 1.7), (-.45, 0, .85), mw, .02); b.dreh([(.46, 1.68), (.40, 1.74), (.0, 3.1)], (-.45, 0, 0), md, 4, glatt=False, a0=math.pi / 4)
    for x in (.1, .5, .9): [b.box((.13, .02, .42), (x, s_ * .352, .42), mf) for s_ in (-1, 1)]
    return b.netz()
def band(P, b_, z):
    """Fluss als flaches, glänzendes Band"""
    P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12; N_ = np.stack([-T[:, 1], T[:, 0]], 1); n = len(P); enden = np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / 4 + .25); w = b_ * (1 + .12 * np.sin(np.arange(n) * .9)) / 2 * enden; hz = (0, .0010, .0014, .0010, 0); V = [(x, y, z + .0030 + hz[i]) for i, q in enumerate((-1, -.6, 0, .6, 1)) for x, y in P + N_ * (w * q)[:, None]]; return V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(4) for j in range(n - 1)]
def frei(k, q, r0=0.): return all(math.hypot(q[0] - x, q[1] - y) > r + r0 for x, y, r in FREI[k])
def haeuser(k, zt, T):
    R_ = np.random.default_rng(sum(map(ord, k))); P = [[] for _ in range(6)]; bel = []; H = [haus_netz(i, T['wand'], T['dach']) for i in range(6)]; ki = kirche_netz(T['wand'], T['dach']); aus = []
    for cx, cy, g in ORTG.get(k, []):
        c = np.array((cx, cy)); a0 = R_.random() * math.pi; Z = round(14 + 40 * g); Q_ = c + np.round(R_.normal(size=(Z * 6, 2)) * .034 * (.45 + g) / .030) * .030 + R_.normal(size=(Z * 6, 2)) * .003; ra, fl = lies('rand', Q_[:, 0], Q_[:, 1]), lies('fluss', Q_[:, 0], Q_[:, 1]); n = 0
        for q, r, f in zip(Q_, ra, fl):
            if n >= Z: break
            if r < .024 or f < .016 or not frei(k, q, .012) or (bel and min(np.hypot(*(q - e)) for e in bel) < .0275): continue
            bel.append(q); n += 1; P[R_.integers(6)].append((q[0], q[1], zt + float(hoehe(*q, k)[0]), a0 + (math.pi / 2 if R_.random() < .35 else 0) + R_.normal() * .08, .0165 * R_.uniform(.85, 1.2)))
        if g >= .5:
            for v in range(40):
                q = c + R_.normal(size=2) * .02
                if lies('rand', *q)[0] > .035 and lies('fluss', *q)[0] > .02 and frei(k, q, .03) and all(np.hypot(*(q - e)) > .034 for e in bel): bel.append(q); aus.append(kopie(ki, (*q, zt + float(hoehe(*q, k)[0])), a0, .0195, 'kirche_' + k)); break
    return aus + [streuen(f'haeuser_{k}{i}', H[i], p) for i, p in enumerate(P) if p], bel
def baeume(k, zt, T, bel, dichte=1.):
    R_ = np.random.default_rng(3 + sum(map(ord, k))); A = []; lok = {}
    for p in ringe(k):
        if p[0] in KLEIN: continue
        B = np.array(p[0]); lo, hi = B.min(0), B.max(0); n = int(9000 * (hi - lo).prod() * dichte) + 4; X = R_.uniform(lo, hi, (n, 2)); X = X[in_poly(X, p)]
        if not len(X): continue
        w, r, f = (lies(q, X[:, 0], X[:, 1]) for q in ('wald', 'rand', 'fluss')); pr = np.where(w > 1.50, .90, .0025); ok = (R_.random(len(X)) < pr) & (r > .030) & (f > .016)
        for q, ww in zip(X[ok], w[ok]):
            c = (int(q[0] / .02), int(q[1] / .02)); d0 = .023 if ww > 1.50 else .05
            if any(np.hypot(*(q - e)) < d0 for i in (-1, 0, 1) for j in (-1, 0, 1) for e in lok.get((c[0] + i, c[1] + j), ())) or not frei(k, q, .012) or (bel and min(np.hypot(*(q - e)) for e in bel) < .024): continue
            lok.setdefault(c, []).append(q); A.append(q)
    if not A: return []
    A = np.array(A); h = hoehe(A[:, 0], A[:, 1], k); nad = np.clip(h / .05, 0, 1); a = np.where(R_.random(len(A)) < .15 + .7 * nad, 3 + R_.integers(0, 2, len(A)), R_.integers(0, 3, len(A))); la = [laubmat(f'kh_laub_{"X" if k not in WAHL else k}{i}', *c, .22) for i, c in enumerate(T['baum'])]; ri = M('kh_ri' + T['dach'], T['dach'], .9); H = .042; aus = []
    for i in range(5):
        s_ = a == i
        if not s_.any(): continue
        nm = f'kh_baum{i}_{"X" if k not in WAHL else k}'; me = bpy.data.meshes.get(nm)
        if me is None: me = baum_netz(i + 1, H * (1, .9, 1.1, 1.2, 1.1)[i], (.038, .040, .034, .026, .024)[i], 1300, .0028, la[(0, 1, 0, 2, 2)[i]], ri, 'nadel' if i > 2 else 'rund'); me.name = nm
        aus.append(streuen(f'baeume_{k}{i}', me, [(x, y, zt + z - .0005, R_.random() * TAU, R_.uniform(.78, 1.25)) for (x, y), z in zip(A[s_], h[s_])]))
    return aus
def dunst(m, y0=2.55, y1=5.2, c='#dfe9ee'):
    """mischt die Farbe eines Materials nach Norden hin in hellen Dunst"""
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs['Base Color']; g = nt.nodes.new('ShaderNodeNewGeometry'); s_ = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], s_.inputs[0]); alt = i.links[0].from_socket if i.links else '#%02x%02x%02x' % tuple(round(255 * (v * 12.92 if v < .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in i.default_value[:3]); nt.links.new(_misch(nt, _bereich(nt, s_.outputs[1], y0, y1), alt, c), i); return m
GR = {}; KLEIN = []                                                               # KLEIN: kleine Inseln, sie stehen niedriger
def karte(detail=1.):
    raster(); meer = dunst(wasser_mat('kh_meer', '#c3dbe3', '#b2d0da')); b = Bau('meer'); b.box((60, 60, .2), (0, 0, -.1), meer); b.fertig(); nb = dunst(satin('kh_nachbar', '#e2dccf', .6, .05))
    for s in KA['neighbors']:
        for i, p in enumerate(s['polys']):
            q = np.array(p[0])
            if len(q) > 3 and np.ptp(q, 0).max() > (.02 if q[:, 1].mean() < 2.6 else .22) and q[:, 0].min() < 6 and q[:, 0].max() > -6 and q[:, 1].min() < 6 and q[:, 1].max() > -6: platte_('nachbar', [[tuple(v) for v in r] for r in p], -.01, .026, nb, .003)
    for k in LD:
        T = TONE(k); w = k in WAHL; zt = OBEN[k] if w else ZF; g = []; m = satin('kh_block_' + (k if w else 'X'), T['c'])
        for p in ringe(k): kl = w and np.ptp(np.array(p[0]), 0).max() < (.20 if k != 'HB' else .17); zo = zt - .13 if kl else zt; g.append(platte_('block_' + k, p, zo - .40 if w else -.01, zo, m, .006 if w else .004)); KLEIN.append(p[0]) if kl else None
        g.append(gelaende(k, zt, feld_mat('kh_feld_' + (k if w else 'X'), T['c'], T['hell'], T['dunkel'], 1. if w else .0), schritt=.017 if w else .022))
        fm = wasser_mat('kh_fluss_' + (k if w else 'X'), *T['fluss'], .08, .10, 60.); R_ = [r for p in ringe(k) for r in p]
        for P, br in FLG if k != 'HB' else ():                       # in Bremen kein Fluss: er käme unter den Säulen hervor
            ok = in_poly(P, R_) & (lies('rand', P[:, 0], P[:, 1]) > .004) & (True if w else ~in_poly(P, [max((p[0] for p in ringe('SL')), key=len)])); i = 0
            while i < len(P):
                if not ok[i]: i += 1; continue
                j = i
                while j < len(P) and ok[j]: j += 1
                if j - i > 4: V, F = band(P[i:j], br, zt); me = bpy.data.meshes.new('fluss'); me.from_pydata(V, [], F); me.materials.append(fm); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(); (me.polygons[0].normal.z < 0) and me.flip_normals(); g.append(link(bpy.data.objects.new('fluss_' + k, me)))
                i = j
        if w and detail: g += baeume(k, zt, T, [], detail)                                 # ruhige Karte: nur wenige Baumgruppen auf den Wahlländern, keine Häuser, das helle Land bleibt glatt
        if w:
            e = empty('land_ort_' + k); GR[k] = e
            for o in g: o.parent = e
    return GR
