# Kampfjet für „32 Fahnen“: frei gestalteter zweistrahliger Jet, 19 m lang, 12,9 m Spannweite, Nase nach −Y, z oben, Meter. Der Ursprung ist der Drehpunkt im Flug.
# Aufruf:  "%LOCALAPPDATA%/function-blender/Scripts/python.exe" -X utf8 nato_fahnen2/blender/jet.py [bild | form | alles]
#   form → modelle/jet.bin (Netze, Umgebungsverschattung und Nachbrennerlicht je Ecke), bild → modelle/jet_lack.png und jet_ton.png (Blechstöße als Abstandsfeld, Nieten, Schmutz, Farbton)
import bpy, bmesh, math, sys, os, json, struct, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator as PCH
HIER = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(os.path.dirname(HIER), 'modelle'); os.makedirs(AUS, exist_ok=True)
TAU = 2 * math.pi; t0 = time.time()
def kv(P): P = np.array(P, float); return [PCH(P[:, 0], P[:, i], extrapolate=True) for i in range(1, P.shape[1])]

# ==================== Bildatlas: 4096 Pixel = 19,8 m, y läuft nach rechts ====================
PX = 4096; YA = -9.9; SK = PX / 19.8                                    # Pixel je Meter
REG = {'T': (0, 0.0, YA), 'B': (1366, 0.0, YA), 'S': (2732, -1.0, YA), 'FO': (3200, 0.25, 4.6), 'FI': (3200, 0.25, 4.6 - 4.35), 'TA': (3200, 0.0, -1.1 - 8.7), 'PY': (3200 + 230, -1.0, -0.6 - 8.7)}   # Startzeile, Querwert der Startzeile, y am linken Rand
def atlas(reg, y, b):
    z0, b0, y0 = REG[reg]; return (np.asarray(y) - y0) * SK, z0 + (np.asarray(b) - b0) * SK

# ==================== Rumpf als Abstandsfeld ====================
RF = kv([(-9.55, .012, -.20, -.225), (-9.42, .072, -.138, -.288), (-9.2, .150, -.065, -.362), (-8.9, .245, .012, -.440), (-8.4, .37, .118, -.540), (-7.8, .48, .215, -.622), (-7.1, .582, .305, -.690), (-6.3, .672, .395, -.738), (-5.5, .742, .462, -.764), (-4.5, .80, .53, -.776), (-3.5, .845, .60, -.776), (-2., .885, .67, -.765), (-1.2, .90, .69, -.745), (.5, .93, .70, -.66), (2.5, .92, .66, -.56), (4.5, .82, .55, -.46), (6., .60, .40, -.34), (7.2, .34, .25, -.22), (7.9, .18, .14, -.12)])
RU = kv([(-3.3, .400, 1.085), (-2., .415, 1.085), (0, .41, 1.03), (2., .37, .91), (4., .30, .72), (5.5, .22, .53), (6.6, .12, .34), (7.9, .05, .12)])
NA = kv([(-1.2, 1.44, .50, .57, -.22, .12), (0, 1.42, .53, .58, -.20, .17), (2., 1.32, .58, .62, -.13, .30), (4., 1.10, .62, .64, -.05, .46), (5.5, .93, .635, .64, -.01, .57), (6.6, .83, .635, .635, .01, .62), (7.75, .78, .61, .61, .02, .61), (8.2, .78, .60, .60, .02, .60)])
STEG = kv([(-1.2, .34, -.70), (.5, .42, -.58), (2., .42, -.47), (4., .36, -.40), (6., .27, -.30), (7.2, .19, -.20), (7.9, .13, -.12)])
PLA = kv([(-1.2, 1.45, .362, .040), (-.5, 1.70, .360, .100), (.5, 1.85, .355, .148), (2., 1.87, .345, .152), (3.5, 1.83, .315, .138), (5., 1.74, .235, .13), (6., 1.71, .175, .13), (7.2, 1.71, .13, .12), (7.9, 1.71, .12, .11)])  # Tragplatte zwischen Rumpf und Flügel, hinten Träger der Leitwerke
KG = kv([(-1.2, .001, .001), (-.6, .05, .04), (.8, .13, .12), (4., .17, .15), (7., .13, .12), (7.9, .09, .09)])
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def kasten2(x, z, xc, zc, a, b, r): dx = np.abs(x - xc) - a + r; dz = np.abs(z - zc) - b + r; return np.hypot(np.maximum(dx, 0), np.maximum(dz, 0)) + np.minimum(np.maximum(dx, dz), 0) - r
def feld(x, y, z, rue=True, voll=True):
    x = np.abs(x); w, zt, zb = (f(y) for f in RF); zm = (zt + zb) / 2 - .02; h = np.where(z > zm, zt - zm, zm - zb); e = 2.35
    f = ((np.abs(x / w) ** e + np.abs((z - zm) / h) ** e) ** (1 / e) - 1) * np.minimum(w, h)
    if rue: bw, bt = (g(y) for g in RU); zc = .42; f = smin(f, ((np.abs(x / bw) ** 2.3 + np.abs((z - zc) / np.maximum(bt - zc, .02)) ** 2.3) ** (1 / 2.3) - 1) * np.minimum(bw, np.maximum(bt - zc, .02)), .10)
    if voll:
        k1, k2 = (g(y) for g in KG); nx, na, nb, nz, nr = (g(y) for g in NA); zt2, zb2 = (g(y) for g in STEG); px, pz, ph = (g(y) for g in PLA)
        n = kasten2(x, z, nx, nz, na, nb, np.minimum(nr, np.minimum(na, nb))); s = kasten2(x, z, 0, (zt2 + zb2) / 2, nx, (zt2 - zb2) / 2, np.full_like(nx, .03)); p = kasten2(x, z, 0, pz, px, ph, ph * .97)
        f = smin(smin(smin(f, s, np.maximum(k1, .001)), n, np.maximum(k1, .001)), p, np.maximum(k2, .001))
    return f
def normale(P, **o):
    d = 4e-4; g = np.stack([feld(*(P + d * np.eye(3)[i]).T, **o) - feld(*(P - d * np.eye(3)[i]).T, **o) for i in range(3)], 1); g[np.abs(P[:, 0]) < 1e-6, 0] = 0; return g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
def ring(y, N, cx, cz, **o):
    """halber Umriss von oben Mitte nach unten Mitte, an Ecken dichter"""
    R = np.linspace(0, 3.2, 700)
    def strahl(a):
        X = cx + np.cos(a)[:, None] * R; Z = cz + np.sin(a)[:, None] * R; F = feld(X.ravel(), np.full(X.size, float(y)), Z.ravel(), **o).reshape(X.shape); F[X < -1e-9] = 1 if cx else F[X < -1e-9]
        i = len(R) - 1 - np.argmax((F < 0)[:, ::-1], 1); i = np.minimum(i, len(R) - 2); f0 = F[np.arange(len(a)), i]; f1 = F[np.arange(len(a)), i + 1]; r = R[i] + (R[1] - R[0]) * np.clip(f0 / (f0 - f1 + 1e-12), 0, 1)
        lo, hi = r - .004, r + .004
        for _ in range(18): m = (lo + hi) / 2; q = feld(cx + np.cos(a) * m, np.full(len(a), float(y)), cz + np.sin(a) * m, **o) < 0; lo = np.where(q, m, lo); hi = np.where(q, hi, m)
        return (lo + hi) / 2
    z = np.linspace(-2, 2, 4001); m = feld(np.zeros(4001), np.full(4001, float(y)), z, **o) < 0; zo, zu = z[m][-1] + .0005, z[m][0] - .0005
    a = np.linspace(math.atan2(zo - cz, -cx), math.atan2(zu - cz, -cx), 1200); r = strahl(a); X = cx + np.cos(a) * r; Z = cz + np.sin(a) * r; X[0] = X[-1] = 0; X = np.maximum(X, 0)
    s = np.hypot(np.diff(X), np.diff(Z)); t = np.unwrap(np.arctan2(np.diff(Z), np.diff(X))); kr = np.abs(np.gradient(t)); kr = np.convolve(kr, np.ones(9) / 9, 'same'); w = s + np.minimum(kr, .2) * .17 * max(.25, s.sum() / 3); c = np.concatenate([[0], np.cumsum(w)]); u = np.linspace(0, c[-1], N)
    x = np.interp(u, c, X); q = np.interp(u, c, Z); x[0] = x[-1] = 0; return np.stack([x, np.full(N, float(y)), q], 1)

# ==================== Teile sammeln ====================
TEILE = []      # je Teil: V (n,3), F (Liste von Drei- und Vierecken), Material, Glättwinkel, Bereich im Atlas, Gruppe
class Mat:
    def __init__(s, farbe, rau=.5, met=0., lack=0, emis=0., art=0): h = farbe.lstrip('#'); s.f = [int(h[i:i + 2], 16) for i in (0, 2, 4)]; s.rau, s.met, s.lack, s.emis, s.art = rau, met, lack, emis, art
LACK = Mat('#ffffff', .5, 0, 1); DUNKEL = Mat('#1d2023', .62); GRAU = Mat('#6d757d', .5); ALU = Mat('#b9bec3', .34, 1.); STAHL = Mat('#8b8a88', .36, 1.); GUMMI = Mat('#151617', .82); WEISS = Mat('#dfe2e4', .5); SCHACHT = Mat('#cfd2d3', .62); KAMMER = Mat('#0c0d0e', .8)
def teil(V, F, m, winkel=40, reg=None, grup='rumpf', N=None, glatt=True, spiegel=False, farbe=None, flach=None):
    """N = vorgegebene Normalen je Punkt, flach = Flächen, die trotzdem ihre eigene Normale behalten; spiegel = zusätzlich an x = 0 gespiegelt"""
    V = np.asarray(V, float); F = [list(f) for f in F]; TEILE.append(dict(V=V, F=F, m=m, w=winkel, reg=reg, g=grup, N=None if N is None else np.asarray(N, float), farbe=farbe, flach=flach))
    if spiegel:
        W = V * [-1, 1, 1]; g = grup.replace('_L', '_R'); TEILE.append(dict(V=W, F=[f[::-1] for f in F], m=m, w=winkel, reg=reg, g=g, N=None if N is None else np.asarray(N, float) * [-1, 1, 1], farbe=farbe, flach=flach))
def loft(R, zu=True, auf=False, deckel=(True, True)):
    """Ringe → (V, F); zu = Ring geschlossen; Reihenfolge der Ringe so, dass außen vorn ist, wird später an der Lage geprüft"""
    n = len(R[0]); V = np.concatenate(R); F = []
    for k in range(len(R) - 1):
        for i in range(n if zu else n - 1): j = (i + 1) % n; F.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i])
    if zu:
        for d, k in zip(deckel, (0, len(R) - 1)):
            if d: V = np.vstack([V, V[k * n:k * n + n].mean(0)]); c = len(V) - 1; F += [[k * n + (i + 1) % n, k * n + i, c][::1 if k == 0 else -1] for i in range(n)]
    return V, F
def aussen(V, F):
    """dreht alle Flächen um, wenn das Volumen negativ ist"""
    v = 0.
    for f in F:
        for i in range(1, len(f) - 1): v += np.dot(V[f[0]], np.cross(V[f[i]], V[f[i + 1]]))
    return F if v > 0 else [f[::-1] for f in F]
def kasten(a, b, c, x=0, y=0, z=0, fase=.01, R=None):
    H = np.array([a, b, c]) / 2; V = []; ix = {}; f = min(fase, H.min() * .98)
    for s in np.ndindex(2, 2, 2):
        sg = np.array(s) * 2 - 1
        for ax in range(3): p = sg * H - sg * f; p[ax] = sg[ax] * H[ax]; ix[s + (ax,)] = len(V); V.append(p)
    F = []
    for ax in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][ax]
        for q in (0, 1):
            s = [0, 0, 0]; s[ax] = q; e = []
            for a1, b1 in ((0, 0), (1, 0), (1, 1), (0, 1)): t = list(s); t[u] = a1; t[v] = b1; e.append(ix[tuple(t) + (ax,)])
            F.append(e if q else e[::-1])
    for ax in range(3):      # Fasen entlang der Achse ax
        u, v = [(1, 2), (2, 0), (0, 1)][ax]
        for a1, b1 in ((0, 0), (1, 0), (1, 1), (0, 1)):
            s0 = [0] * 3; s0[u] = a1; s0[v] = b1; s1 = list(s0); s1[ax] = 1; F.append([ix[tuple(s0) + (u,)], ix[tuple(s1) + (u,)], ix[tuple(s1) + (v,)], ix[tuple(s0) + (v,)]])
    for s in np.ndindex(2, 2, 2): F.append([ix[s + (0,)], ix[s + (1,)], ix[s + (2,)]])
    V = np.array(V); G = []
    for f_ in F: c_ = V[f_].mean(0); n_ = np.cross(V[f_[1]] - V[f_[0]], V[f_[2]] - V[f_[1]]); G.append(f_ if np.dot(n_, c_) > 0 else f_[::-1])
    if R is not None: V = V @ np.array(R).T
    return V + [x, y, z], G
def dreh(P, n=24, achse='y', um=(0, 0, 0)):
    """Drehkörper aus [(Radius, Lage auf der Achse)]"""
    R = []
    for r, h in P: a = np.arange(n) * TAU / n; c, s = np.cos(a) * r, np.sin(a) * r; o = np.full(n, float(h)); R.append(np.stack({'y': [c, o, s], 'z': [c, s, o], 'x': [o, c, s]}[achse], 1) + um)
    return R
def stab(p0, p1, r0, r1=None, n=12, fase=0.):
    p0, p1 = np.array(p0, float), np.array(p1, float); r1 = r0 if r1 is None else r1; d = p1 - p0; L = np.linalg.norm(d); d /= L; u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.arange(n) * TAU / n; k = np.outer(np.cos(a), u) + np.outer(np.sin(a), v)
    S = [(0, r0), (L, r1)] if not fase else [(0, r0 - fase), (fase, r0), (L - fase, r1), (L, r1 - fase)]; V, F = loft([p0 + d * h + k * r for h, r in S]); return V, aussen(V - V.mean(0), F)
def schlauch(P, r, n=10):
    P = np.array(P, float); r = np.full(len(P), r) if np.isscalar(r) else np.array(r); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [.3, .2, 1.]); R = []; a = np.arange(n) * TAU / n
    for p, t, q in zip(P, T, r): u = u - t * np.dot(u, t); u /= np.linalg.norm(u); v = np.cross(t, u); R.append(p + q * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v)))
    V, F = loft(R); return V, aussen(V - V.mean(0), F)
def sring(y, w, h, xc, zc, e=2.2, n=24, unten=1.):
    a = np.arange(n) * TAU / n + 1e-9; c, s = np.cos(a), np.sin(a); x = np.sign(c) * np.abs(c) ** (2 / e) * w / 2; z = np.sign(s) * np.abs(s) ** (2 / e) * h / 2; return np.stack([xc + x, np.full(n, float(y)), zc + np.where(z < 0, z * unten, z)], 1)
def richte(V, F, d):
    """offene Flächen so drehen, dass sie im Mittel in Richtung d schauen"""
    n = np.zeros(3)
    for f in F: n += np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    return F if np.dot(n, d) > 0 else [f[::-1] for f in F]
def box(m, *a, reg=None, grup='rumpf', spiegel=False, **k): V, F = kasten(*a, **k); teil(V, F, m, 50, reg, grup, spiegel=spiegel)
def st(m, *a, grup='rumpf', spiegel=False, reg=None, **k): V, F = stab(*a, **k); teil(V, F, m, 50, reg, grup, spiegel=spiegel)
def ro(m, *a, grup='rumpf', spiegel=False, **k): V, F = schlauch(*a, **k); teil(V, F, m, 60, None, grup, spiegel=spiegel)
def rx(a): c, s = math.cos(a), math.sin(a); return [[1, 0, 0], [0, c, -s], [0, s, c]]
def ry(a): c, s = math.cos(a), math.sin(a); return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
def rz(a): c, s = math.cos(a), math.sin(a); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]

# Kanzel: halbe Breite am Rahmen und Höhe
KW = kv([(-6.98, .0, .0), (-6.85, .125, .052), (-6.6, .222, .172), (-6.2, .315, .345), (-5.7, .385, .505), (-5.1, .428, .618), (-4.5, .440, .655), (-3.9, .432, .632), (-3.45, .415, .590), (-3.2, .402, .560)])
def oben_z(x, y, **o):
    z = np.linspace(1.3, -.2, 3001); f = feld(np.full(3001, x), np.full(3001, y), z, rue=False, voll=False); return z[np.argmax(f < 0)]

# Tragflächen: Vorder- und Hinterkante, Höhe, Dicke über x
FL = dict(vk=lambda x: -1.0 + (x - 1.9) * 1.0, hk=lambda x: 4.95 - (x - 1.9) * .045, z=lambda x: .355 - (x - 1.9) * .026, d=lambda x: np.interp(x, [1.9, 6.3], [.30, .075]))
HOL = dict(vk=lambda x: 6.25 + (x - 1.7) * .76, hk=lambda x: 8.72 + (x - 1.7) * .22, z=lambda x: .10 - (x - 1.7) * .03, d=lambda x: np.interp(x, [1.7, 4.25], [.17, .05]))
FIN = dict(vk=lambda h: 4.95 + h * .84, hk=lambda h: 8.12 + h * .165, d=lambda h: np.interp(h, [0, 2.75], [.17, .06])); FINX, FINZ, FINK = 1.43, .28, math.radians(14)   # h = Höhe entlang der gekippten Fläche
def dicke(u): return 5 * (.2969 * np.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4)      # halbe Dicke / Dicke
def flaeche(T, S, c0, c1, nc=10, mehr=None, nase=False, vor=None):
    """Tragflächenstück zwischen den Tiefenanteilen c0 und c1 über die Stationen S (Spannweite); liefert Ringe in (spann, y, dick). nase = runde Vorderkante für Klappen"""
    R = []
    for x in S:
        v, h, d = T['vk'](x), T['hk'](x), float(T['d'](x)); q = mehr(x) if mehr else 0.; a0 = c0(x) if callable(c0) else c0; a1 = c1(x) if callable(c1) else c1
        if vor: v = v - vor(x)
        b = (1 - np.cos(np.linspace(0, math.pi, nc))) / 2 if (a0 == 0 and a1 == 1) else 1 - np.cos(np.linspace(0, math.pi / 2, nc)) if a0 == 0 else np.linspace(0, 1, nc); u = a0 + (a1 - a0) * b; y = v + (h - v) * u; t = dicke(np.maximum(u, 0)) * (d + 2 * q); t = np.maximum(t, .0035)
        if nase: k = float(t[0]); y0 = y.copy(); y = np.concatenate([[y0[0] - k * .75, y0[0] - k * .55], y0]); t = np.concatenate([[k * .35, k * .80], t])
        elif a0 == 0: t[0] = 0
        if a0 == 0: R.append(np.concatenate([np.stack([np.full(len(y), x), y, t], 1), np.stack([np.full(len(y) - 1, x), y[:0:-1], -t[:0:-1]], 1)]))
        else: R.append(np.concatenate([np.stack([np.full(len(y), x), y, t], 1), np.stack([np.full(len(y), x), y[::-1], -t[::-1]], 1)]))
    return R

kreis = np.arange(40) * TAU / 40
def bauen():
    # ---------- Vorderrumpf mit ausgeschnittener Kanzelwanne ----------
    N = 42; Y = np.concatenate([[-9.55, -9.5, -9.42, -9.32, -9.2, -9.05, -8.85, -8.6, -8.35], np.arange(-8.0, -3.3, .36), [-3.2]]); R = [ring(y, N, 0, -.12, rue=False, voll=False) for y in Y]
    schliess = lambda A: [np.concatenate([r, r[-2:0:-1] * [-1, 1, 1]]) for r in A]; V, F = loft(schliess(R)); F = aussen(V - V.mean(0), F)
    me = bpy.data.meshes.new('r'); me.from_pydata(V.tolist(), [], F); ob = bpy.data.objects.new('r', me); bpy.context.collection.objects.link(ob)
    yk = np.concatenate([[-6.90], np.linspace(-6.75, -3.24, 26)]); w = KW[0](yk) - .012; P = np.concatenate([np.stack([w, yk], 1), np.stack([-w[::-1], yk[::-1]], 1)]); m = len(P); CV = [(x, y, -.42) for x, y in P] + [(x, y, 1.6) for x, y in P]; CF = [list(range(m)), list(range(m, 2 * m))[::-1]] + [[i, i + m, (i + 1) % m + m, (i + 1) % m] for i in range(m)]
    cv = np.array(CV); CF = aussen(cv - cv.mean(0), CF); mc = bpy.data.meshes.new('c'); mc.from_pydata(CV, [], CF); oc = bpy.data.objects.new('c', mc); bpy.context.collection.objects.link(oc)
    md = ob.modifiers.new('b', 'BOOLEAN'); md.object = oc; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; dg = bpy.context.evaluated_depsgraph_get(); m2 = ob.evaluated_get(dg).to_mesh(); bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); bm.verts.ensure_lookup_table()
    V = np.array([v.co for v in bm.verts]); FA, FW = [], []
    for f in bm.faces:
        ix = [v.index for v in f.verts]; c = V[ix].mean(0); d = np.abs(feld(*V[ix].T, rue=False, voll=False)).max()
        if abs(f.normal.y) > .98 and c[1] > -3.21: continue
        (FA if d < .003 else FW).append(ix)
    bm.free(); print('Vorderrumpf', len(FA), 'Wanne', len(FW)); teil(V, FA, LACK, 40, 'auto', N=normale(V, rue=False, voll=False)); teil(V, FW, Mat('#4c5359', .72), 30)
    R2 = [ring(y, N, 0, -.05, rue=True, voll=False) for y in (-3.2, -2.9, -2.5, -2.1, -1.65, -1.2)]; R2.append(R2[-1] * [.975, 1, .975] + [0, .05, 0]); V, F = loft(schliess(R2), deckel=(True, False)); F = aussen(V - V.mean(0), F); n = 2 * N - 2
    teil(V, [f for f in F if len(f) == 4], LACK, 40, 'auto', N=normale(V, rue=True, voll=False)); teil(V, [f for f in F if len(f) == 3], Mat('#30353a', .7), 30)
    # ---------- Hauptrumpf mit Triebwerksgondeln ----------
    Y = np.concatenate([[-1.2, -1.05, -.85, -.6], np.arange(-.25, 7.2, .4), [7.25, 7.5, 7.68, 7.75]]); cx, cz = (np.interp(Y, [-1.2, 1, 5, 7.75], q) for q in ([.60, .62, .62, .45], [-.25, -.2, -.05, -.03])); N2 = 50; R = [ring(y, N2, c, d) for y, c, d in zip(Y, cx, cz)]      # Strahlen von einem Punkt aus, der den ganzen Umriss sieht
    ganz = [np.concatenate([r, r[-2:0:-1] * [-1, 1, 1]]) for r in R]; V, F = loft(ganz, deckel=(False, False)); g = aussen(np.vstack([V, V.mean(0)]) - V.mean(0), F); No = normale(V); teil(V, g, LACK, 40, 'auto', N=No)
    g0 = ganz[0]; i0 = g0.copy(); q_ = normale(g0); o_ = np.where((np.abs(g0[:, 0]) < 1.02) & (g0[:, 2] > .36), .025, .008)[:, None]; i0 -= q_ * [1, 0, 1] * o_; i0[:, 1] += .002; V = np.concatenate([g0 + [0, .001, 0], i0]); n = len(g0); teil(V, richte(V, [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], [0, -1, 0]), Mat('#8d969e', .5), 30)      # Kragen: schließt die Stirn des Hauptrumpfs
    r = R[-1]; c = np.array([.78, 7.75, .02]); a = kreis; # hintere Wand um die Düsen
    V = np.concatenate([ganz[-1], [[0, 7.75, .02]]]); n = len(ganz[-1]); teil(V, richte(V, [[(i + 1) % n, i, n] for i in range(n)], [0, 1, 0]), Mat('#3a3d40', .55, .6), 30)
    # ---------- Lufteinläufe ----------
    def rkasten(xc, zc, a, b, r, n=9):
        P = []
        for q, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for t in np.linspace(0, math.pi / 2, n // 2 + 1): an = q * math.pi / 2 + t; P.append((xc + sx * (a - r) + r * math.cos(an), zc + sz * (b - r) + r * math.sin(an)))
        P2 = []      # lange Seiten unterteilen
        for i, p in enumerate(P):
            P2.append(p); q = P[(i + 1) % len(P)]; L = math.hypot(q[0] - p[0], q[1] - p[1])
            P2 += [(p[0] + (q[0] - p[0]) * k / 4, p[1] + (q[1] - p[1]) * k / 4) for k in (1, 2, 3)]
        return np.array(P2)
    na = [float(f(-1.2)) for f in NA]; vorn = (1.52, -.235, .475, .545, .085)
    lippe = lambda x, z: -3.05 - .62 * (z + .235) - .26 * (vorn[0] - x)      # oben und innen weiter vorn
    RA = []
    for s in (0, .015, .05, .14, .30, .5, .72, .9, 1.02):
        k = min(1, s); P = rkasten(vorn[0] + (na[0] - vorn[0]) * k, vorn[1] + (na[3] - vorn[1]) * k, vorn[2] + (na[1] - vorn[2]) * k - (.012 if s == 0 else 0) - (.004 if s > 1 else 0), vorn[3] + (na[2] - vorn[3]) * k - (.012 if s == 0 else 0) - (.004 if s > 1 else 0), vorn[4] + (na[4] - vorn[4]) * k); y0 = lippe(P[:, 0], P[:, 1]); RA.append(np.stack([P[:, 0], y0 + s * (-1.2 - y0), P[:, 1]], 1))
    V, F = loft(RA, deckel=(False, False)); F = aussen(np.vstack([V, V.mean(0)]) - V.mean(0), F); teil(V, F, LACK, 38, 'auto', spiegel=True)
    RI = []
    for y_, k, w_, h_, r_, x_, zz in ((None, 0, .463, .533, .08, 1.52, -.235), (None, .03, .445, .515, .075, 1.52, -.235), (None, .35, .42, .49, .10, 1.515, -.232), (-1.6, 0, .42, .48, .18, 1.49, -.22), (-.8, 0, .43, .47, .30, 1.45, -.205), (0, 0, .44, .455, .42, 1.41, -.18), (.8, 0, .445, .445, .444, 1.37, -.16)):
        P = rkasten(x_, zz, w_, h_, r_); y0 = lippe(P[:, 0], P[:, 1]); y = y0 + k * (-1.9 - y0) if y_ is None else np.full(len(P), y_); RI.append(np.stack([P[:, 0], y, P[:, 1]], 1))
    V, F = loft(RI, deckel=(False, False)); F = [f[::-1] for f in aussen(np.vstack([V, V.mean(0)]) - V.mean(0), F)]; teil(V, F, SCHACHT, 45, spiegel=True)
    n = len(RA[0]); V = np.concatenate([RA[0], RI[0]]); teil(V, richte(V, [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)], [0, -1, 0]), Mat('#8f979e', .42, .5), 60, spiegel=True)
    # Verdichterscheibe tief im Schacht
    V, F = loft([np.stack([1.37 + .445 * np.cos(a), np.full(40, .8), -.16 + .445 * np.sin(a)], 1), np.stack([1.37 + .12 * np.cos(a), np.full(40, .74), -.16 + .12 * np.sin(a)], 1), np.stack([1.37 + .01 * np.cos(a), np.full(40, .52), -.16 + .01 * np.sin(a)], 1)], deckel=(False, False)); teil(V, richte(V, F, [0, -1, 0]), Mat('#3b3e42', .4, .8), 60, spiegel=True)
    for k in range(22):
        b = k * TAU / 22; u = np.array([math.cos(b), 0, math.sin(b)]); v = np.array([-math.sin(b), 0, math.cos(b)]); o = np.array([1.37, 0, -.16]); teil([o + u * .12 + v * .012 + [0, .70, 0], o + u * .44 + v * .05 + [0, .69, 0], o + u * .44 - v * .035 + [0, .79, 0], o + u * .12 - v * .010 + [0, .77, 0]], [[0, 1, 2, 3], [3, 2, 1, 0]], Mat('#8e9398', .35, .9), 30, spiegel=True)
    # Grenzschichtkeil zwischen Rumpf und Einlauf, Abschluss oben und unten
    K = np.array([(.78, -2.55), (1.06, -1.17), (.60, -1.17)]); V = np.array([(x, y, z) for z in (-.66, .30) for x, y in K]); teil(V, aussen(V - V.mean(0), [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]]), Mat('#6f777e', .6), 20, spiegel=True)
    V = np.array([(.55, -1.185, -.70), (1.80, -1.185, -.70), (1.80, -1.185, .42), (.55, -1.185, .42)]); V[1:3, 0] = 1.0; W = np.array([(.55, -1.18, .325), (1.44, -1.18, .325), (1.44, -1.18, .40), (.55, -1.18, .43)]); teil(W, richte(W, [[0, 1, 2, 3]], [0, -1, 0]), Mat('#5b636a', .6), 20, spiegel=True); teil(V, richte(V, [[0, 1, 2, 3]], [0, -1, 0]), Mat('#5b636a', .6), 20, spiegel=True)
    # ---------- Vorflügel an der Wurzel ----------
    xe = PCH([-4.95, -4.6, -4.1, -3.4, -2.6, -1.8, -1.2, -.85, -.5], [.66, .80, .945, 1.13, 1.36, 1.615, 1.83, 1.965, 2.06]); RS = []
    for y in (-4.95, -4.75, -4.5, -4.2, -3.8, -3.3, -2.8, -2.3, -1.8, -1.4, -1.0, -.6, -.2, .3):
        X = float(xe(max(-4.95, min(-.5, y)))); xi = .50; d = float(np.interp(y, [-4.95, -4, -2, -.6, .3], [.022, .055, .088, .125, .135])); u = np.array([0, .35, .62, .80, .92, 1.]); tt = np.array([1, .98, .86, .62, .33, 0.]) * d; x = xi + (X - xi) * u; z0 = .372 + .02 * np.interp(y, [-5, -1], [0, 0]); RS.append(np.concatenate([np.stack([x, np.full(6, y), z0 + tt], 1), np.stack([x[4::-1], np.full(5, y), z0 - tt[4::-1]], 1)]))
    V, F = loft(RS); teil(V, aussen(V - V.mean(0), F), LACK, 50, 'auto', spiegel=True)
    # ---------- Flügel ----------
    zf = lambda R: [np.stack([r[:, 0], r[:, 1], FL['z'](r[:, 0]) + r[:, 2]], 1) for r in R]; HG = .765
    mehr = lambda x: .035 * max(0, (2.12 - x) / .35) ** 2; S = [1.72, 1.80, 1.90, 2.02, 2.2, 2.5, 2.95, 3.4, 3.85, 4.4, 4.95, 5.5, 5.95, 6.25]; V, F = loft(zf(flaeche(FL, S, 0, HG, 12, mehr))); teil(V, aussen(V - V.mean(0), F), LACK, 42, 'auto', spiegel=True)
    kl = lambda a, b, g, n=5: (lambda VF: teil(VF[0], aussen(VF[0] - VF[0].mean(0), VF[1]), LACK, 42, 'auto', g, spiegel=True))(loft(zf(flaeche(FL, np.linspace(a, b, n), lambda x: HG + (.75 * float(dicke(HG)) * (float(FL['d'](x)) + (2 * mehr(x) if a < 2.2 else 0)) + .010) / (FL['hk'](x) - FL['vk'](x)), 1, 5, mehr if a < 2.2 else None, nase=True))))
    kl(1.74, 2.085, 'rumpf', 4); kl(2.10, 3.82, 'rumpf', 6); kl(3.835, 5.70, 'quer_L', 6); kl(5.715, 6.25, 'rumpf', 3)
    # Randbogen: schlanker Körper mit Positionslicht
    ye = lambda y, r: sring(y, r * 2, r * 2.3, 6.30, float(FL['z'](6.3)), 2., 14); V, F = loft([ye(y, r) for y, r in ((2.95, .008), (3.08, .030), (3.35, .050), (3.8, .058), (4.6, .058), (5.05, .046), (5.35, .018), (5.42, .004))]); teil(V, aussen(V - V.mean(0), F), LACK, 50, 'auto', spiegel=True)
    for s, f in ((1, '#ff2a18'), (-1, '#18ff62')): V, F = loft([sring(y, w, w * .9, s * 6.352, float(FL['z'](6.3)), 2., 10) for y, w in ((3.36, .012), (3.42, .050), (3.54, .058), (3.68, .044), (3.76, .010))]); teil(V, aussen(V - V.mean(0), F), Mat(f, .15, 0, 0, 1., 3), 60)
    V, F = loft([sring(y, w, w * .8, 2.03, .352, 2., 12) for y, w in ((-.955, .012), (-.945, .062), (-.915, .098), (-.84, .112), (-.70, .06))]); teil(V, aussen(V - V.mean(0), F), Mat('#fff1da', .08, 0, 0, 1., 9), 60, spiegel=True)      # Landescheinwerfer in der Flügelwurzel
    # Klappenführungen unter dem Flügel
    for x in (2.62, 3.42, 4.35, 5.25):
        zu = float(FL['z'](x)); hy = FL['vk'](x) + (FL['hk'](x) - FL['vk'](x)) * HG; k = 1 - (x - 2.6) * .13; V, F = loft([sring(hy + y * k, w * k, h * k, x, zu - z * k, 2.4, 10) for y, w, h, z in ((-.62, .01, .01, .105), (-.45, .07, .07, .115), (-.1, .10, .14, .115), (.22, .09, .12, .085), (.50, .05, .06, .05), (.62, .01, .01, .035))]); teil(V, aussen(V - V.mean(0), F), LACK, 50, 'auto', spiegel=True)
    for x in (4.1, 4.5, 4.9, 5.3, 5.62, 5.95, 6.15): yh = FL['hk'](x); st(DUNKEL, (x, yh - .01, FL['z'](x)), (x, yh + .14, FL['z'](x) - .004), .004, .0015, 4, grup='quer_L' if x < 5.7 else 'rumpf', spiegel=True)      # Ableiter
    # ---------- Höhenleitwerk (Pendelruder) ----------
    V, F = loft([np.stack([r[:, 0], r[:, 1], HOL['z'](r[:, 0]) + r[:, 2]], 1) for r in flaeche(HOL, [1.735, 1.76, 1.9, 2.3, 2.8, 3.3, 3.8, 4.15, 4.25], 0, 1, 12)]); teil(V, aussen(V - V.mean(0), F), LACK, 42, 'auto', 'hoehe_L', spiegel=True)
    # ---------- Seitenleitwerk mit Ruder ----------
    ck, sk = math.cos(FINK), math.sin(FINK); fz = lambda R: [np.stack([FINX + r[:, 0] * sk + r[:, 2] * ck, r[:, 1], FINZ + r[:, 0] * ck - r[:, 2] * sk], 1) for r in R]; HF = .69
    fm = lambda h: .10 * max(0, (.30 - h) / .36) ** 2
    fv = lambda R: loft([np.stack([r[:, 0], r[:, 1], r[:, 2]], 1) for r in R])
    for S, c0, c1, g, nase in (([-.06, .0, .08, .2, .45, .8, 1.3, 1.8, 2.3, 2.62, 2.75], 0, HF, 'rumpf', False), ([-.06, .02, .10, .215], HF, 1, 'rumpf', False), ([.23, .6, 1.1, 1.6, 2.16], lambda h: HF + (.75 * float(dicke(HF)) * float(FIN['d'](h)) + .008) / (FIN['hk'](h) - FIN['vk'](h)), 1, 'seite_L', True), ([2.175, 2.45, 2.75], HF, 1, 'rumpf', False)):
        V, F = loft(fz(flaeche(FIN, S, c0, c1, 11 if c0 == 0 else 5, fm, nase=nase))); teil(V, aussen(V - V.mean(0), F), LACK, 42, 'fin', g, spiegel=True)
    # Kappe und Antennen am Leitwerk
    P = lambda h, y: np.array([FINX + h * sk, y, FINZ + h * ck]); KA = []
    for h, q, e in ((2.752, 1., 0), (2.785, .82, .02), (2.808, .45, .06), (2.815, .02, .10)): r_ = flaeche(FIN, [2.75], 0, 1, 11)[0]; ym = (r_[:, 1].min() + r_[:, 1].max()) / 2; r_[:, 1] = ym + (r_[:, 1] - ym) * (1 - e); r_[:, 2] *= q; r_[:, 0] = h; KA.append(r_)
    V, F = loft(fz(KA)); teil(V, aussen(V - V.mean(0), F), Mat('#4d565e', .45), 50, spiegel=True)
    V, F = loft([sring(y, w, w * 1.1, *P(2.60, 0)[[0, 2]], 2.1, 12) for y, w in ((8.38, .03), (8.50, .085), (8.66, .085), (8.76, .012))]); teil(V, aussen(V - V.mean(0), F), Mat('#4d565e', .45), 50, spiegel=True)
    V, F = loft([sring(y, w, w, *P(.62, 0)[[0, 2]], 2.1, 12) for y, w in ((8.10, .10), (8.3, .115), (8.52, .10), (8.60, .02))]); teil(V, aussen(V - V.mean(0), F), Mat('#59626a', .45), 50, spiegel=True)
    V, F = loft([sring(y, w, w, *P(.62, 0)[[0, 2]], 2., 10) for y, w in ((8.60, .055), (8.64, .05), (8.67, .01))]); teil(V, aussen(V - V.mean(0), F), Mat('#ffffff', .15, 0, 0, 1., 4), 60, spiegel=True)
    # Träger neben den Düsen
    V, F = loft([sring(y, w, h, x, z, 2.8, 18) for y, w, h, x, z in ((7.5, .36, .235, 1.525, .13), (7.9, .355, .23, 1.53, .125), (8.4, .30, .20, 1.545, .12), (8.75, .20, .15, 1.555, .115), (8.95, .05, .05, 1.56, .11))]); teil(V, aussen(V - V.mean(0), F), LACK, 50, 'auto', spiegel=True)
    st(STAHL, (1.60, 7.75, .10), (1.80, 7.75, .10), .13, .13, 20, spiegel=True)      # Lager des Pendelruders
    # ---------- Düsen ----------
    X0, Z0 = .78, .02; NP = 18
    def lam(r, y, aus, tief):      # Ring aus Lamellen: breite Platten, dazwischen schmale zurückgesetzte
        P = []
        for k in range(NP):
            for d, q in ((.03, 0), (.36, 0), (.64, 0), (.70, 1), (.97, 1)): an = (k + d) * TAU / NP; rr = r - tief * q; P.append((X0 + rr * math.cos(an), y, Z0 + rr * math.sin(an)))
        return np.array(P)
    AUS = [(.598, 7.70, 0), (.605, 7.80, .006), (.603, 8.05, .010), (.585, 8.35, .012), (.555, 8.65, .014), (.515, 8.95, .016), (.492, 9.10, .016)]; V, F = loft([lam(r, y, 0, t) for r, y, t in AUS], deckel=(False, False)); F = aussen(V - V.mean(0), F); hz = np.clip((V[:, 1] - 7.7) / 1.4, 0, 1)[:, None]; fa = np.array([118, 116, 114]) * (1 - hz) + np.array([92, 76, 66]) * hz; teil(V, F, Mat('#77706a', .40, .85, 0, 0, 5), 28, farbe=fa, spiegel=True)
    INN = [(.492, 9.10, .016), (.478, 9.10, .010), (.445, 8.85, .010), (.400, 8.55, .008), (.375, 8.36, .004), (.40, 8.15, .003), (.47, 7.75, 0), (.49, 7.2, 0), (.49, 6.5, 0)]; V, F = loft([lam(r, y, 0, t) for r, y, t in INN], deckel=(False, False)); F = [f[::-1] for f in aussen(V - V.mean(0), F)]; hz = np.clip((V[:, 1] - 7.2) / 1.9, 0, 1)[:, None]; fa = np.array([48, 45, 44]) * (1 - hz) + np.array([150, 138, 126]) * hz; teil(V, F, Mat('#8d857d', .6, .35, 0, 1., 5), 28, farbe=fa, spiegel=True)
    rg = lambda r, y, n=36: np.stack([X0 + r * np.cos(np.arange(n) * TAU / n), np.full(n, y), Z0 + r * np.sin(np.arange(n) * TAU / n)], 1)
    V = np.concatenate([rg(.49, 6.5), [[X0, 6.5, Z0]]]); teil(V, richte(V, [[(i + 1) % 36, i, 36] for i in range(36)], [0, 1, 0]), Mat('#1a1918', .8, 0, 0, 1., 5), 30, spiegel=True)
    for r in (.17, .32, .44): V, F = loft([rg(r - .012, 6.95), rg(r, 6.90), rg(r + .012, 6.95)], deckel=(False, False)); teil(V, F + [f[::-1] for f in F], Mat('#4a4541', .5, .7, 0, 1., 5), 40, spiegel=True)
    V, F = loft([rg(.16, 6.5, 20), rg(.15, 6.9, 20), rg(.09, 7.3, 20), rg(.01, 7.5, 20)]); teil(V, aussen(V - V.mean(0), F), Mat('#4a4541', .5, .7, 0, 1., 5), 50, spiegel=True)
    for k in range(12): b = k * TAU / 12; u = np.array([math.cos(b), 0, math.sin(b)]); st(Mat('#4a4541', .5, .7, 0, 1., 5), np.array([X0, 6.93, Z0]) + u * .13, np.array([X0, 6.93, Z0]) + u * .47, .010, n=4, spiegel=True)
    # ---------- Außentanks ----------
    TX, TZ = 3.05, -.52; V, F = loft([sring(y, r * 2, r * 2, TX, TZ, 2., 24) for y, r in ((-1.0, .004), (-.93, .045), (-.75, .105), (-.4, .182), (.1, .24), (.7, .268), (1.6, .275), (2.7, .272), (3.4, .245), (4.0, .185), (4.45, .110), (4.75, .040), (4.8, .004))]); teil(V, aussen(V - V.mean(0), F), LACK, 60, 'tank', spiegel=True)
    for s in (-1, 1): V = np.array([(TX, 4.0, TZ), (TX, 4.72, TZ), (TX + s * .42, 4.82, TZ - .10), (TX + s * .42, 4.5, TZ - .10)]); W = np.concatenate([V + [0, 0, .011], V - [0, 0, .011]]); teil(W, aussen(W - W.mean(0), [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]), GRAU, 20, spiegel=True)
    pr = lambda y0, y1, b, z: np.array([(TX + b * q, y0 + (y1 - y0) * u, z) for u, q in ((0, 0), (.05, .55), (.16, 1), (.75, 1), (.92, .5), (1, 0), (.92, -.5), (.75, -1), (.16, -1), (.05, -.55))]); zt = float(FL['z'](TX)); V, F = loft([pr(.15, 3.05, .055, TZ + .2), pr(.05, 3.25, .065, TZ + .45), pr(.0, 3.5, .075, zt - .02)]); teil(V, aussen(V - V.mean(0), F), LACK, 40, 'pylon', spiegel=True)
    # ---------- Kanzel: Glas, Rahmen ----------
    yk = np.concatenate([[-6.965, -6.90, -6.80], np.linspace(-6.65, -3.21, 24)]); M = 11; RG = []; ZS = []
    for y in yk:
        w = float(KW[0](y)); h = float(KW[1](y)); zs = oben_z(w, y) - .004; ZS.append(zs); zo = oben_z(0, y) - .004; a = np.linspace(0, math.pi / 2, M); e = 2.15; x = np.cos(a) ** (2 / e) * w; top = max(zo + h * .985, zs + .004); z = zs + np.sin(a) ** (2 / e) * (top - zs); q = np.stack([x, np.full(M, y), z], 1); RG.append(np.concatenate([q, q[-2::-1] * [-1, 1, 1]]))
    V, F = loft(RG, zu=False); teil(V, richte(V, F, [0, 0, 1]), Mat('#20262a', .04), 80, grup='glas')
    zi = lambda y: float(np.interp(y, yk, ZS))
    def bogen(y, b, dick, aus=.007):      # Rahmenbogen quer über die Kanzel
        i = lambda q: np.array([[np.interp(q, yk, [r[k][j] for r in RG]) for j in range(3)] for k in range(2 * M - 1)]); mitte = np.array([0, y, zi(y) + .1]); A = []
        for q, s in ((y - b, -.01), (y - b, aus), (y + b, aus), (y + b, -.01)): p = i(q); d = p - mitte; d[:, 1] = 0; d /= np.linalg.norm(d, axis=1)[:, None]; A.append(p + d * s)
        V, F = loft(A, zu=False); teil(V, richte(V, F, [0, 0, 1]), Mat('#7b848c', .5), 40)
    bogen(-5.98, .030, 0); bogen(-3.26, .055, 0, .009)
    P = np.array([(float(KW[0](y)), y, zi(y)) for y in yk]); P = np.concatenate([P[::-1], (P * [-1, 1, 1])[1:]]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Q = np.cross(T, [0, 0, 1.]); Q *= np.where((Q[:, 0] * P[:, 0] + Q[:, 1] * (P[:, 1] + 5)) > 0, 1, -1)[:, None]; Q /= np.linalg.norm(Q, axis=1)[:, None]      # Rahmen unten
    A = [P + Q * a + [0, 0, b] for a, b in ((-.020, -.03), (-.016, .022), (.004, .026), (.024, .010), (.032, -.03))]; V, F = loft(A, zu=False); teil(V, richte(V, F, [0, 0, 1]), Mat('#7b848c', .5), 40)
    # ---------- Cockpit ----------
    I = Mat('#41474d', .7); I2 = Mat('#5b636a', .62); box(I, .72, 3.0, .06, 0, -4.75, -.36); [box(I2, .15, 2.0, .34, s * .335, -5.0, -.02, fase=.02) for s in (-1, 1)]
    box(I, .66, .10, .52, 0, -5.98, .14, fase=.02, R=rx(-.12)); [box(Mat('#0b2018', .2, 0, 0, .55, 6), .175, .012, .175, x, -5.925, z, fase=.003, R=rx(-.12)) for x, z in ((-.19, .20), (.19, .20), (0, .05))]
    V, F = loft([sring(y, w, h, 0, z, 2.6, 18, .3) for y, w, h, z in ((-6.62, .20, .04, .36), (-6.45, .36, .12, .37), (-6.2, .52, .16, .385), (-5.95, .62, .17, .40), (-5.86, .62, .15, .395))]); teil(V, aussen(V - V.mean(0), F), Mat('#17191b', .9), 50)
    box(I, .15, .22, .10, 0, -6.02, .50, fase=.02); [st(I2, (s * .085, -6.10, .50), (s * .085, -6.02, .70), .007, n=6) for s in (-1, 1)]; V, F = kasten(.165, .006, .21, 0, -6.055, .665, .002, rx(-.35)); teil(V, F, Mat('#5f8a78', .05), 30, grup='glas')
    # Schleudersitz
    box(I, .46, .50, .16, 0, -4.86, -.14, fase=.03); box(I2, .44, .13, .80, 0, -4.52, .22, fase=.03, R=rx(-.22)); box(Mat('#3d4236', .8), .38, .06, .62, 0, -4.605, .16, fase=.025, R=rx(-.22)); box(I, .36, .20, .24, 0, -4.36, .70, fase=.04, R=rx(-.22)); box(Mat('#2e3330', .85), .27, .07, .20, 0, -4.475, .665, fase=.03, R=rx(-.22)); [st(I2, (s * .205, -4.60, -.2), (s * .205, -4.38, .74), .020, n=8) for s in (-1, 1)]; ro(Mat('#c9a21c', .6), [(-.05, -5.10, -.03), (-.04, -5.13, .03), (.04, -5.13, .03), (.05, -5.10, -.03)], .008, 6)
    # Gerätedeck hinter dem Sitz: schräg ansteigend, mit Rippen und Kästen
    V, F = loft([sring(y, w, h, 0, z, 3.2, 18) for y, w, h, z in ((-4.22, .62, .10, .33), (-4.12, .66, .16, .36), (-3.70, .68, .42, .42), (-3.40, .67, .66, .50), (-3.205, .66, .80, .53))]); teil(V, aussen(V - V.mean(0), F), I2, 40)
    for k in range(4): y = -4.02 + k * .19; z = .36 + .08 + (y + 4.12) * .52; box(I, .60 - k * .03, .035, .05, 0, y, z + .035, fase=.012, R=rx(.45))
    [box(I, .13, .30, .09, s * .20, -3.78, .665, fase=.02, R=rx(.42)) for s in (-1, 1)]
    # Pilotin oder Pilot: Fliegerkombi, Gurte, Helm mit Visier und Maske
    a = kreis; KO = Mat('#4d5443', .85); WE = Mat('#383d33', .85); HA = Mat('#2a2c2b', .7); V, F = loft([np.stack([x_ * np.cos(a), y_ * np.sin(a) + y0, np.full(40, z)], 1) for z, x_, y_, y0 in ((-.05, .17, .13, -4.84), (.06, .175, .14, -4.83), (.2, .185, .135, -4.80), (.34, .205, .13, -4.765), (.43, .20, .115, -4.74), (.50, .13, .09, -4.73), (.53, .065, .07, -4.735))]); teil(V[:], aussen(V - V.mean(0), F), KO, 60)
    V, F = loft([np.stack([x_ * np.cos(a[::2]), y_ * np.sin(a[::2]) + y0, np.full(20, z)], 1) for z, x_, y_, y0 in ((.08, .185, .15, -4.835), (.2, .195, .15, -4.805), (.32, .20, .145, -4.775), (.40, .16, .13, -4.76))]); teil(V, aussen(V - V.mean(0), F), WE, 60)
    for s in (-1, 1):
        ro(KO, [(s * .20, -4.75, .42), (s * .265, -4.80, .30), (s * .28, -4.90, .17), (s * .275, -5.02, .115), (s * .25, -5.20, .10), (s * .235, -5.30, .115)], [.062, .066, .056, .050, .042, .036], 10); box(HA, .075, .11, .075, s * .232, -5.355, .125, fase=.028)
        ro(KO, [(s * .10, -4.85, .0), (s * .13, -5.10, .055), (s * .15, -5.35, .07), (s * .155, -5.48, .0), (s * .15, -5.56, -.18)], [.088, .085, .074, .066, .056], 10); ro(Mat('#6c6a55', .8), [(s * .09, -4.70, .515), (s * .10, -4.86, .44), (s * .095, -4.945, .28), (s * .07, -4.99, .08)], .017, 6)
    st(I, (.232, -5.37, -.05), (.232, -5.36, .17), .014, n=8); box(I, .06, .13, .06, -.24, -5.36, .10, fase=.015)
    KP = np.array([0, -4.80, .70]); el = lambda rx_, ry_, rz_, p0, p1, n=20, k=12, um=(0, 0, 0), a0=0, a1=TAU: [np.stack([um[0] + rx_ * math.sin(p) * np.cos(np.linspace(a0, a1, n, endpoint=a1 - a0 < TAU - .01)), um[1] + ry_ * math.sin(p) * np.sin(np.linspace(a0, a1, n, endpoint=a1 - a0 < TAU - .01)), np.full(n, um[2] + rz_ * math.cos(p))], 1) for p in np.linspace(p0, p1, k)]
    V, F = loft(el(.128, .155, .150, .02, 2.25, 22, 13, KP + [0, .012, .0])); teil(V, aussen(V - V.mean(0), F), Mat('#a4a9a8', .38), 60, grup='kopf'); V, F = loft(el(.134, .163, .152, .72, 1.92, 16, 8, KP + [0, .004, .004], math.pi * 1.10, math.pi * 1.90), zu=False); teil(V, richte(V, F, [0, -1, 0]), Mat('#0d0f12', .07, .25), 70, grup='kopf')
    V, F = loft([sring(-4.80 - y, w, h, 0, z, 2.3, 14) for y, w, h, z in ((.09, .15, .13, .615), (.15, .13, .12, .605), (.195, .095, .095, .595), (.215, .05, .05, .59))]); teil(V, aussen(V - V.mean(0), F), Mat('#3b4041', .6), 60, grup='kopf'); ro(Mat('#33383a', .7), [(0, -4.995, .575), (.03, -5.02, .50), (.08, -4.99, .40), (.13, -4.93, .28), (.17, -4.88, .12)], .017, 8)
    [st(Mat('#3b4041', .6), (s * .126, -4.79, .70), (s * .142, -4.79, .70), .045, n=12, grup='kopf') for s in (-1, 1)]
    # ---------- Kleinteile außen ----------
    st(ALU, (0, -10.28, -.215), (0, -9.50, -.213), .009, .022, 10); st(Mat('#5d646b', .4), (0, -9.86, -.215), (0, -9.52, -.213), .020, .030, 12)      # Staurohr
    blatt = lambda x, y, z, L, h, d, m=GRAU, nei=.35, sp=False: teil(*(lambda V: (V, aussen(V - V.mean(0), [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]])))(np.array([(x - d, y, z), (x, y - L / 2, z), (x + d, y, z), (x, y + L / 2, z), (x - d * .3, y + h * nei, z + h), (x, y - L * .22 + h * nei, z + h), (x + d * .3, y + h * nei, z + h), (x, y + L * .30 + h * nei, z + h)])), m, 20, spiegel=sp)
    blatt(0, -1.75, 1.03, .34, .24, .018); blatt(0, 3.4, .76, .30, .20, .016); blatt(0, -7.35, -.655, .30, -.17, .016); blatt(0, -3.4, -.765, .34, -.20, .018); blatt(.32, .5, -.60, .26, -.16, .014, sp=True)
    V, F = loft([sring(y, w, h, 0, z, 2.2, 14) for y, w, h, z in ((-1.55, .02, .02, .0), (-1.45, .10, .05, .0), (-1.2, .12, .06, .0), (-1.0, .02, .02, .0))]); V = V + [0, .9, 1.055]; teil(V, aussen(V - V.mean(0), F), GRAU, 50)
    [st(ALU, (s * .565, -7.45, -.12), (s * .625, -7.52, -.12), .008, .004, 6) for s in (-1, 1)]; [box(ALU, .012, .10, .030, s * .60, -7.18, .02, fase=.004) for s in (-1, 1)]
    # Lichtstreifen für den Verbandsflug (mattes Grüngelb) und Blitzlichter
    EL = Mat('#98a288', .5, 0, 0, .10, 7); XN = lambda y, z: max((x for x in np.linspace(.2, 1.2, 1001) if feld(np.array([x]), np.array([y]), np.array([z]), rue=False, voll=False)[0] < 0), default=.5)
    q = [(XN(y, z) + .003, y, z) for y in (-8.05, -7.80, -7.55) for z in (-.005, .040)]; teil(q, richte(np.array(q), [[0, 2, 3, 1], [2, 4, 5, 3]], [1, 0, 0]), EL, 50, spiegel=True)
    q = [np.array([FINX + h * sk + (dicke(np.array([.45]))[0] * float(FIN['d'](h)) + .003) * ck, FIN['vk'](h) + .45 * (FIN['hk'](h) - FIN['vk'](h)) + dy - .15, FINZ + h * ck - (dicke(np.array([.45]))[0] * float(FIN['d'](h)) + .003) * sk]) for h in (.20, .58) for dy in (-.035, .035)]; teil(q, richte(np.array(q), [[0, 1, 3, 2]], [1, 0, 0]), EL, 50, spiegel=True)
    for z, y in ((1.045, .9), (-.60, 1.2)): V, F = loft([np.stack([.05 * r * np.cos(kreis[::3]), y + .08 * r * np.sin(kreis[::3]), np.full(14, z + np.sign(z) * h)], 1) for r, h in ((1, 0), (.95, .02), (.6, .042), (.1, .05))]); teil(V, aussen(V - V.mean(0), F), Mat('#ff3020', .15, 0, 0, 1., 4), 60)
    # Ablass- und Kühlöffnungen seitlich hinter dem Einlauf: Lamellen
    for k in range(5): box(Mat('#4b5258', .5), .010, .035, .20, 1.952, -.62 + k * .07, -.06, fase=.003, R=rz(.5), spiegel=True)
    # ---------- Fahrwerk (eigene Gruppe), Boden bei z = −1,95 ----------
    g = 'fahrwerk'; RW, ZR = .40, -1.95
    for s in (1,):
        X = 1.62; st(WEISS, (1.50, 1.25, -.55), (1.50, 1.25, -1.35), .085, n=18, fase=.01, grup=g, spiegel=True); st(ALU, (1.50, 1.25, -1.33), (1.50, 1.25, -1.60), .055, n=16, grup=g, spiegel=True); st(WEISS, (1.44, 1.25, ZR + RW), (1.60, 1.25, ZR + RW), .070, n=16, fase=.008, grup=g, spiegel=True); st(WEISS, (1.30, .45, -.60), (1.49, 1.20, -1.16), .038, n=12, grup=g, spiegel=True); st(ALU, (1.10, 1.30, -.62), (1.47, 1.26, -1.05), .030, n=10, grup=g, spiegel=True)
        box(WEISS, .05, .10, .20, 1.50, 1.36, -1.36, fase=.012, R=rx(.6), grup=g, spiegel=True); box(WEISS, .05, .10, .20, 1.50, 1.37, -1.49, fase=.012, R=rx(-.6), grup=g, spiegel=True); ro(DUNKEL, [(1.44, 1.18, -.6), (1.43, 1.15, -.95), (1.44, 1.17, -1.3), (1.55, 1.2, -1.5)], .010, 6, grup=g, spiegel=True)
        def rad(x, y, r, b, grup, m=28):
            V, F = loft(dreh([(r * .56, -b * .40), (r * .60, -b * .5), (r * .90, -b * .5), (r * .985, -b * .36), (r, -b * .15), (r, b * .15), (r * .985, b * .36), (r * .90, b * .5), (r * .60, b * .5), (r * .56, b * .40)], m, 'x', (x, y, ZR + r)), deckel=(False, False)); teil(V, aussen(V - V.mean(0), F), GUMMI, 40, grup=grup, spiegel=x != 0)
            V, F = loft(dreh([(.02, -b * .30), (r * .22, -b * .34), (r * .26, -b * .22), (r * .46, -b * .20), (r * .52, -b * .44), (r * .575, -b * .46), (r * .575, b * .46), (r * .52, b * .44), (r * .46, b * .20), (r * .26, b * .22), (r * .22, b * .34), (.02, b * .30)], 20, 'x', (x, y, ZR + r))); teil(V, aussen(V - V.mean(0), F), WEISS, 35, grup=grup, spiegel=x != 0)
        rad(1.74, 1.25, RW, .27, g); box(LACK, .035, 1.55, .62, 1.99, 1.20, -1.02, fase=.012, R=ry(.10), grup=g, reg='auto', spiegel=True); box(LACK, .035, 1.55, .42, 1.02, 1.20, -.96, fase=.012, R=ry(-.06), grup=g, reg='auto', spiegel=True); box(KAMMER, .82, 1.60, .02, 1.50, 1.20, -.795, fase=.004, grup=g, spiegel=True)
    st(WEISS, (0, -5.05, -.60), (0, -5.18, -1.42), .062, n=16, grup=g); st(ALU, (0, -5.175, -1.40), (0, -5.21, -1.66), .040, n=14, grup=g); st(WEISS, (0, -4.25, -.70), (0, -5.10, -1.10), .030, n=10, grup=g); st(WEISS, (-.20, -5.21, ZR + .275), (.20, -5.21, ZR + .275), .035, n=12, grup=g); rad(.135, -5.21, .275, .15, g, 24); box(KAMMER, .56, 1.75, .02, 0, -5.10, -.775, fase=.004, grup=g); [box(LACK, .03, 1.70, .42, s * .31, -5.10, -.97, fase=.01, R=ry(-s * .10), grup=g, reg='auto') for s in (-1, 1)]
    box(WEISS, .36, .05, .13, 0, -5.24, -1.20, fase=.015, grup=g)
    for s in (-1, 1): V, F = loft(dreh([(.055, -.06), (.062, 0)], 18, 'y', (s * .11, -5.27, -1.20))); teil(V, aussen(V - V.mean(0), F), Mat('#fff3df', .1, 0, 0, 1., 8), 40, grup=g)
    # Bugklappen, wenn das Fahrwerk drin ist: nur Fugen im Lack

# ==================== Export ====================
def region(teil_, V, F, N):
    """Lage im Atlas je Ecke; Rumpf: oben, unten oder Seite nach der Flächennormale"""
    reg = teil_['reg']; out = []
    ck, sk = math.cos(FINK), math.sin(FINK)
    for f, n in zip(F, N):
        P = V[f]; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        if reg == 'auto': r = 'T' if n[2] > .60 else 'B' if n[2] < -.60 else 'S'; u, v = atlas(r, y, x if r != 'S' else z)
        elif reg == 'fin': h = ((x - FINX) * sk + (z - FINZ) * ck); r = 'FO' if n[0] * np.sign(P[:, 0].mean()) > 0 else 'FI'; u, v = atlas(r, y, h + .32)
        elif reg == 'tank': w = np.arctan2(np.abs(x - 3.05), z + .52); u, v = atlas('TA', y, w * .27)
        elif reg == 'pylon': u, v = atlas('PY', y, z)
        else: u, v = np.zeros(len(P)), np.zeros(len(P))
        out.append(np.stack([u, v], 1))
    return out
def export():
    GR = {}; alleV, alleF, o = [], [], 0
    for T in TEILE:
        V, F = T['V'], [f for f in T['F'] if len(set(f)) > 2]; FN = []; FL_ = []
        for f in F:
            P = V[f]; n = np.zeros(3)
            for i in range(len(f)): a, b = P[i], P[(i + 1) % len(f)]; n += np.cross(a, b)
            L = np.linalg.norm(n); FL_.append(L / 2); FN.append(n / L if L > 1e-12 else n)
        ok = [i for i, a in enumerate(FL_) if a > 1e-9]; T['F'] = F = [F[i] for i in ok]; FN = np.array([FN[i] for i in ok]); FL_ = np.array([FL_[i] for i in ok]); T['FN'] = FN
        an = [[] for _ in V]
        for i, f in enumerate(F):
            for v in f: an[v].append(i)
        c = math.cos(math.radians(T['w'])); CN = []
        for i, f in enumerate(F):
            for v in f:
                if T['N'] is not None and np.dot(T['N'][v], FN[i]) > .55: CN.append(T['N'][v]); continue
                j = [q for q in an[v] if np.dot(FN[q], FN[i]) > c]; n = (FN[j] * FL_[j][:, None]).sum(0); l = np.linalg.norm(n); CN.append(n / l if l > 1e-12 else FN[i])
        T['CN'] = np.array(CN); UV = region(T, V, F, FN); T['UV'] = np.concatenate(UV)
        if T['g'] != 'fahrwerk' and T['g'] != 'glas': alleV.append(V); alleF += [[v + o for v in f] for f in F]; o += len(V)
    bvh = BVHTree.FromPolygons(np.concatenate(alleV).tolist(), alleF); K = 40; i = np.arange(K) + .5; cz = 1 - i / K; rr = np.sqrt(1 - cz * cz); fi = i * 2.399963; HK = np.stack([rr * np.cos(fi), rr * np.sin(fi), cz], 1); FLM = [(s * .78, y, .02, g) for s in (-1, 1) for y, g in ((9.3, 1.2), (9.9, 1.), (10.8, .8), (12., .5))]
    ec = 0
    for T in TEILE:
        V, F, CN = T['V'], T['F'], T['CN']; m = T['m']; ix = [v for f in F for v in f]; key = {}; vi = []; idx = []
        P = V[ix]; q = np.round(np.concatenate([P * 1e5, CN * 200, T['UV'] * 16], 1)).astype(np.int64); uq, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        P, N, UV = P[first], CN[first], T['UV'][first]; FA = np.tile(np.array(m.f, float), (len(P), 1)) if T['farbe'] is None else np.asarray(T['farbe'], float)[np.array(ix)[first]]
        ao = np.ones(len(P)); gl = np.zeros(len(P))
        for k in range(len(P)):
            n = N[k]; p = P[k] + n * .012; t = np.cross(n, [0, 0, 1.] if abs(n[2]) < .9 else [1., 0, 0]); t /= np.linalg.norm(t); b = np.cross(n, t); D = HK[:, :1] * t + HK[:, 1:2] * b + HK[:, 2:] * n; s = 0; pv = Vector(p)
            for d in D:
                h = bvh.ray_cast(pv, Vector(d), 3.); s += 1 if h[3] is None else min(1, h[3] / 3.) ** 1.5
            ao[k] = s / K
            if p[1] > 1.5:
                for fx, fy, fz, g in FLM:
                    d = np.array([fx, fy, fz]) - p; L = np.linalg.norm(d); d /= L; co = np.dot(d, n)
                    if co > 0 and bvh.ray_cast(pv, Vector(d), L - .05)[3] is None: gl[k] += g * co / (L * L + .15)
        G = GR.setdefault(T['g'], dict(P=[], N=[], UV=[], C=[], M=[], X=[], I=[], n=0)); tri = []; e = 0
        for f in F:
            a = [inv[e + j] for j in range(len(f))]; e += len(f)
            if len(a) == 4:      # Viereck über die kürzere Diagonale teilen
                if np.linalg.norm(P[a[0]] - P[a[2]]) <= np.linalg.norm(P[a[1]] - P[a[3]]): tri += [(a[0], a[1], a[2]), (a[0], a[2], a[3])]
                else: tri += [(a[0], a[1], a[3]), (a[1], a[2], a[3])]
            else: tri += [(a[0], a[j], a[j + 1]) for j in range(1, len(a) - 1)]
        G['P'].append(P); G['N'].append(N); G['UV'].append(UV); G['C'].append(FA); art = m.art
        ar = np.full(len(P), art)
        if T['reg'] == 'fin': ar[:] = 1
        if T['g'].startswith('hoehe'): ar[:] = 2
        G['M'].append(np.stack([np.full(len(P), m.rau * 255), np.full(len(P), m.met * 255), np.full(len(P), m.lack * 255), ar], 1)); G['X'].append(np.stack([ao * 255, np.sqrt(np.clip(gl / 2., 0, 1)) * 255, np.full(len(P), m.emis * 255), np.zeros(len(P))], 1)); G['I'].append(np.array(tri) + G['n']); G['n'] += len(P); ec += len(tri)
    PIV = {'quer_L': (3.835, FL['vk'](3.835) + .765 * (FL['hk'](3.835) - FL['vk'](3.835)), FL['z'](3.835), 5.70, FL['vk'](5.70) + .765 * (FL['hk'](5.70) - FL['vk'](5.70)), FL['z'](5.70)), 'hoehe_L': (1.7, 7.75, .10, 2.7, 7.75, .07)}
    ck, sk = math.cos(FINK), math.sin(FINK); hy = lambda h: FIN['vk'](h) + .698 * (FIN['hk'](h) - FIN['vk'](h)); PIV['seite_L'] = (FINX + .23 * sk, hy(.23), FINZ + .23 * ck, FINX + 2.16 * sk, hy(2.16), FINZ + 2.16 * ck)
    for k in list(PIV): a = PIV[k]; PIV[k.replace('_L', '_R')] = (-a[0], a[1], a[2], -a[3], a[4], a[5])
    kopf = {'gruppen': {}, 'px': PX}; daten = bytearray()
    for g, G in GR.items():
        P, N, UV, C_, M, X, I = (np.concatenate(G[k]) for k in ('P', 'N', 'UV', 'C', 'M', 'X', 'I')); e = {'ecken': len(P), 'dreiecke': len(I)}
        if g in PIV: e['achse'] = [float(x) for x in PIV[g]]
        if g == 'kopf': e['achse'] = [0, -4.79, .55, 0, -4.79, 1.55]
        big = len(P) > 65535
        for name, a, ty in (('P', P, '<f4'), ('N', np.clip(np.round(np.pad(N, ((0, 0), (0, 1))) * 127), -127, 127), 'i1'), ('U', np.clip(np.round(UV / PX * 65535), 0, 65535), '<u2'), ('C', np.pad(np.clip(np.round(C_), 0, 255), ((0, 0), (0, 1))), 'u1'), ('M', np.clip(np.round(M), 0, 255), 'u1'), ('X', np.clip(np.round(X), 0, 255), 'u1'), ('I', I, '<u4' if big else '<u2')):
            b = a.astype(ty).tobytes(); daten += b'\0' * (-len(daten) % 4); e[name] = [len(daten), len(b)]; daten += b
        e['gross'] = big; kopf['gruppen'][g] = e
    k = json.dumps(kopf).encode(); k += b' ' * (-len(k) % 4); open(os.path.join(AUS, 'jet.bin'), 'wb').write(struct.pack('<I', len(k)) + k + bytes(daten))
    print('jet.bin', round((len(k) + len(daten)) / 1e6, 2), 'MB, Dreiecke gesamt', ec, {g: e['dreiecke'] for g, e in kopf['gruppen'].items()}, round(time.time() - t0, 1), 's')

if __name__ == '__main__':
    was = sys.argv[-1] if sys.argv[-1] in ('bild', 'form', 'alles') else 'alles'; bpy.ops.wm.read_factory_settings(use_empty=True)
    if was in ('form', 'alles'): bauen(); print('gebaut', round(time.time() - t0, 1), 's'); export()
    if was in ('bild', 'alles'): from jet_lack import malen; malen()
