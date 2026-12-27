# Leichter Kontrollhubschrauber für Station 6 (frei erfunden, ohne Marke) → modelle/heli.glb. Meter, Nase +y, rechts +x, oben z, Kufen auf z = 0, Rotormast bei x = y = 0.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python zeichen3/blender/heli.py
# Der Knotenname in der GLB ist teil__werkstoff. Teile mit eigenem Drehpunkt: nabe (mit Blättern), heckrotor, strahler. Rumpf = glatte Ringhaut mit 14 mm Wandstärke, Fenster als echte Ausschnitte mit eingesetztem Glas und Dichtung.
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
AUS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'modelle'); os.makedirs(AUS, exist_ok=True); PI = math.pi; TAU = 2 * PI
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene.collection; TEILE = {}; ORT = {'nabe': (0, 0, 3.12), 'heckrotor': (.24, -7.18, 1.98), 'strahler': (.62, 2.02, .36)}
class Pc:                                                        # monotone Kurve durch Stützen
    def __init__(s, x, y):
        o = np.argsort(x); s.x = np.asarray(x, float)[o]; s.y = np.asarray(y, float)[o]; h = np.diff(s.x); d = np.diff(s.y) / h; m = np.zeros(len(s.x)); m[0], m[-1] = d[0], d[-1]
        for i in range(1, len(d)):
            if d[i - 1] * d[i] > 0: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        s.m, s.h = m, h
    def __call__(s, t): i = int(np.clip(np.searchsorted(s.x, t) - 1, 0, len(s.h) - 1)); h = s.h[i]; u = (t - s.x[i]) / h; return (2 * u ** 3 - 3 * u * u + 1) * s.y[i] + (u ** 3 - 2 * u * u + u) * h * s.m[i] + (3 * u * u - 2 * u ** 3) * s.y[i + 1] + (u ** 3 - u * u) * h * s.m[i + 1]
def netz(V, F):
    me = bpy.data.meshes.new('n'); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(f) for f in F]); o = bpy.data.objects.new('n', me); SC.objects.link(o); return o
def richten(o): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def fest(o):                                                     # Modifikatoren anwenden
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def fase(o, r, k=2, w=30): m = o.modifiers.new('f', 'BEVEL'); m.width = r; m.segments = k; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(w); m.harden_normals = False; return fest(o)
def glatt(o, w=35):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    for p in o.data.polygons: p.use_smooth = True
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(w)); o.select_set(False); return o
def nimm(o, mat, teil='rumpf', spiegel=False, winkel=35, orte=None):
    if winkel: glatt(o, winkel)
    L = [o]
    if spiegel: c = o.copy(); c.data = o.data.copy(); SC.objects.link(c); c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals(); L.append(c)
    if orte:
        N = []
        for q in L:
            for M in orte: c = q.copy(); c.data = q.data.copy(); SC.objects.link(c); c.data.transform(M); N.append(c)
            bpy.data.objects.remove(q)
        L = N
    TEILE.setdefault((teil, mat), []).extend(L)
def bool_(o, w, art='DIFFERENCE'):
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = art; m.object = w; m.solver = 'EXACT'; fest(o); return o
def weg(*l): [bpy.data.objects.remove(o) for o in l]
def loft(R, kappe=(True, True), zu=True):
    n = len(R[0]); V = [p for r in R for p in r]; F = []
    for k in range(len(R) - 1):
        for i in range(n if zu else n - 1): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if kappe[0]: F.append(tuple(range(n))[::-1])
    if kappe[1]: F.append(tuple(range((len(R) - 1) * n, len(R) * n)))
    return richten(netz(V, F))
def achsen(d): d = Vector(d).normalized(); a = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0)); u = a.cross(d).normalized(); return u, d.cross(u), d
def dreh(P, ort, achse, n=28):                                    # P = [(Radius, Weg)]
    u, w, d = achsen(achse); O = Vector(ort); V, F, ix = [], [], []
    for r, t in P:
        if r < 1e-6: ix.append([len(V)] * n); V.append(O + d * t)
        else: ix.append(list(range(len(V), len(V) + n))); V += [O + d * t + (u * math.cos(TAU * i / n) + w * math.sin(TAU * i / n)) * r for i in range(n)]
    for k in range(len(P) - 1):
        for i in range(n):
            j = (i + 1) % n; f = []
            for a in (ix[k][i], ix[k][j], ix[k + 1][j], ix[k + 1][i]):
                if a not in f: f.append(a)
            if len(f) > 2: F.append(f)
    return richten(netz(V, F))
def zyl(a, b, r, r2=None, n=20, f=0.):
    a, b = Vector(a), Vector(b); l = (b - a).length; r2 = r if r2 is None else r2; P = [(0, 0), (r - f, 0), (r, f), (r2, l - f), (r2 - f, l), (0, l)] if f else [(0, 0), (r, 0), (r2, l), (0, l)]; return dreh(P, a, b - a, n)
def kiste(s, p, f=.01, rot=(0, 0, 0), k=2):
    h = [q / 2 for q in s]; V = [(x * h[0], y * h[1], z * h[2]) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = netz(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    if f: fase(o, min(f, min(h) * .95), k)
    o.data.transform(Matrix.Translation(p) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X')); return o
def spline(P, n):                                                # Catmull-Rom
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; A = []
    for i in range(1, len(Q) - 2):
        for j in range(n): t = j / n; a, b, c, d = Q[i - 1:i + 3]; A.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return A + [P[-1]]
def rohr(P, r, n=12, k=6, flach=1.):                              # flach < 1: in Flugrichtung länger als hoch
    P = spline(P, k) if k else [Vector(p) for p in P]; R = []; u = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = (Vector((0, 1, 0)) if u is None else u); u = (u - t * u.dot(t)); u = u.normalized() if u.length > 1e-4 else achsen(t)[0]; v = t.cross(u); q = r(i / (len(P) - 1)) if callable(r) else r; R.append([p + u * math.cos(TAU * j / n) * q + v * math.sin(TAU * j / n) * q * flach for j in range(n)])
    return loft(R)
def runde(P, r, k=5):                                            # Ecken eines Vielecks runden
    P = [np.asarray(p, float) for p in P]; Q = []; n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; u = (a - b) / np.linalg.norm(a - b); v = (c - b) / np.linalg.norm(c - b); q = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b))
        for j in range(k + 1): t = j / k; Q.append((1 - t) ** 2 * (b + u * q) + 2 * t * (1 - t) * b + t * t * (b + v * q))
    return Q
def weiter(P, d):                                                # Umriss um d nach außen (d < 0 nach innen)
    P = [np.asarray(p, float) for p in P]; n = len(P); A = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); s = 1 if A > 0 else -1; Q = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; e = lambda p, q: (lambda w: np.array([w[1], -w[0]]) * s / max(np.linalg.norm(w), 1e-9))(q - p); m = e(a, b) + e(b, c); m /= max(np.linalg.norm(m), 1e-6); Q.append(b + m * d / max(.5, m @ e(a, b)))
    return Q
def prisma(P, a, b, achse='x'):
    f = {'x': lambda p, t: (t, p[0], p[1]), 'z': lambda p, t: (p[0], p[1], t), 'y': lambda p, t: (p[0], t, p[1])}[achse]; n = len(P); V = [f(p, t) for t in (a, b) for p in P]; return richten(netz(V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]))
def ringprisma(P, aus, inn, a, b):
    A, B = weiter(P, aus), weiter(P, inn); n = len(P); V = [(t, *p) for t in (a, b) for q in (A, B) for p in q]; F = []
    for i in range(n): j = (i + 1) % n; F += [(i, j, n + j, n + i), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    return richten(netz(V, F))

# ==================== Rumpf ====================
Y_ = [1.6, 1.0, .3, -.4, -1.0, -1.5, -2.0, -2.5, -3.0, -3.8, -5.2, -6.8, -7.42]
fw = Pc(Y_, [.92, .945, .945, .92, .86, .74, .565, .395, .285, .222, .178, .135, .10]); fo = Pc(Y_, [2.42, 2.50, 2.51, 2.50, 2.47, 2.43, 2.36, 2.26, 2.17, 2.10, 2.07, 2.05, 2.03]); fu = Pc(Y_, [.585, .555, .55, .57, .63, .79, 1.06, 1.35, 1.55, 1.66, 1.73, 1.80, 1.84]); fn = Pc(Y_, [2.75, 2.85, 2.85, 2.8, 2.7, 2.55, 2.4, 2.25, 2.1, 2.05, 2, 2, 2])
NASE, ZN = 3.30, 1.16
def mass(y):
    if y <= 1.6: return fw(y), fo(y), fu(y), fn(y)
    t = min(1, (y - 1.6) / (NASE - 1.6)); return .92 * (1 - t ** 2.5) ** (1 / 1.9), ZN + (2.42 - ZN) * (1 - t ** 1.62) ** (1 / 1.38), ZN - (ZN - .585) * (1 - t ** 2.7) ** (1 / 1.9), 2.75 - .55 * t
def ring(y, n, d=0.):
    w, o, u, e = mass(y); m = u + (o - u) * .44; w, o, u = w + d, o + d, u - d; R = []
    for i in range(n): a = TAU * i / n; s, c = math.sin(a), math.cos(a); R.append((w * abs(s) ** (2 / e) * (1 if s >= 0 else -1), y, m + (o - m if c >= 0 else m - u) * abs(c) ** (2 / e) * (1 if c >= 0 else -1)))
    return R
YR = [NASE - .0015 - 1.70 * (1 - math.cos(a)) for a in np.linspace(.06, PI / 2, 26)] + list(np.linspace(1.5, -3.0, 34)) + list(np.linspace(-3.25, -7.42, 18))
def haut(d=0., n=72, y0=9, y1=-9): return loft([ring(y, n, d) for y in YR if y1 <= y <= y0])
def schale(d, dicke, **k): o = haut(d, **k); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = dicke; m.offset = -1; return fest(o)
voll = glatt(haut(), 60)                                          # Vorlage für die Normalen
def normalen(o):                                                 # nach dem Ausschneiden: Normalen der ungeschnittenen Haut übernehmen
    glatt(o, 40); m = o.modifiers.new('d', 'DATA_TRANSFER'); m.object = voll; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'POLYINTERP_LNORPROJ'; return fest(o)
# Fenster in der Seitenansicht (y, z)
FRONT = runde([(3.6, 1.40), (2.42, 1.325), (2.10, 1.36), (1.60, 2.20), (1.44, 2.36), (1.42, 2.9), (3.6, 2.9)], .07)
KINN = runde([(3.6, 1.22), (2.86, 1.16), (2.40, .92), (2.36, .74), (2.62, .3), (3.6, .3)], .06)
TUER1 = runde([(1.92, 1.34), (1.46, 2.18), (1.30, 2.30), (.80, 2.32), (.80, 1.30)], .08); TUER2 = runde([(.62, 1.30), (.62, 2.32), (-.22, 2.29), (-.42, 1.32)], .09); HINTEN = runde([(-.60, 1.36), (-.42, 2.24), (-.92, 2.20), (-1.12, 1.50)], .09)
rumpf = schale(0, .014)
def schneide(o, art): return o
L_ = [prisma(FRONT, -1.2, 1.2)] + [prisma(P, *x) for P in (TUER1, TUER2, HINTEN) for x in ((.3, 1.2), (-1.2, -.3))] + [prisma(KINN, *x) for x in ((.05, 1.2), (-1.2, -.05))]
glas = None
for w in L_: bool_(rumpf, w)
nimm(normalen(rumpf), 'lack', winkel=0)
for w in L_: g = schale(-.004, .006, y1=-1.6); bool_(g, w, 'INTERSECT'); nimm(normalen(g), 'glas', winkel=0)
weg(*L_)
def auf(w, d, mat, y0=9, y1=-9, dicke=.012, norm=True):            # Streifen, der auf der Haut liegt: Haut um d nach außen ∩ Werkzeug
    g = schale(d, dicke, y0=y0, y1=y1); bool_(g, w, 'INTERSECT'); weg(w); nimm(normalen(g) if norm else g, mat, winkel=0 if norm else 35)
auf(ringprisma(FRONT, .028, -.012, -1.2, 1.2), .006, 'dichtung', y1=.8)
for P in (TUER1, TUER2, HINTEN): [auf(ringprisma(P, .020, -.012, *x), .006, 'dichtung', y1=-1.6) for x in ((.3, 1.2), (-1.2, -.3))]
for x in ((.05, 1.2), (-1.2, -.05)): auf(ringprisma(KINN, .020, -.012, *x), .006, 'dichtung', y1=1.4)
auf(kiste((.055, 3, 1.4), (0, 2.6, 2.02), 0), .008, 'dichtung', y1=.9)                 # Mittelpfosten der Frontscheibe
# Türfugen, Klappen, Tankdeckel
T1 = runde([(2.06, .98), (2.02, 1.30), (1.50, 2.24), (1.32, 2.40), (.71, 2.42), (.71, .66), (1.72, .66)], .10); T2 = runde([(.71, .66), (.71, 2.42), (-.30, 2.38), (-.53, 1.30), (-.40, .72)], .12)
for P in (T1, T2, runde([(-1.05, 1.0), (-1.05, 1.40), (-1.55, 1.44), (-1.55, 1.14)], .05), runde([(-1.75, 1.50), (-1.75, 1.95), (-2.30, 1.95), (-2.30, 1.62)], .05)): [auf(ringprisma(P, .006, -.006, *x), .0025, 'fuge', y1=-2.6) for x in ((.15, 1.2), (-1.2, -.15))]
for s in (1, -1): nimm(kiste((.03, .13, .028), (s * .955, .86, 1.16), .008), 'dichtung'); nimm(kiste((.03, .13, .028), (s * .95, -.18, 1.18), .008), 'dichtung')
nimm(zyl((-.80, -1.02, 1.62), (-.862, -1.03, 1.63), .06, n=20, f=.006), 'metall')
# Helle Bauchlinie: breites Band, das unter den Fenstern beginnt und in den Heckausleger ausläuft, darunter eine feine zweite Linie
def linie(a, b): O = [(2.26, 1.09), (1.9, 1.12), (1.2, 1.12), (0, 1.12), (-1.0, 1.22), (-2.0, 1.56), (-3.0, 1.78), (-4.6, 1.88), (-6.55, 1.92)]; f = Pc([p[0] for p in O], [p[1] for p in O]); X = np.linspace(2.26, -6.55, 40); k = lambda y: min(1, (y + 6.75) / 4.2) * min(1, (2.34 - y) / .9); return [(y, f(y) + a * k(y)) for y in X] + [(y, f(y) + b * k(y)) for y in X[::-1]]
for x in ((.0005, 1.2), (-1.2, -.0005)): auf(prisma(linie(.0, -.20), *x), .0018, 'hell', dicke=.004); auf(prisma(linie(-.235, -.265), *x), .0018, 'hell', dicke=.004)

# ==================== Verkleidung über Triebwerk und Getriebe ====================
yh = [1.25, .95, .5, 0, -.6, -1.2, -1.8, -2.4, -2.85]; hw = Pc(yh, [.10, .30, .43, .48, .49, .47, .41, .31, .20]); ho = Pc(yh, [2.44, 2.62, 2.83, 2.94, 2.95, 2.90, 2.78, 2.58, 2.36])
def hring(y, n=40, d=0.): w, o = hw(y) + d, ho(y) + d; return [(w * abs(math.sin(a)) ** .72 * (1 if math.sin(a) >= 0 else -1), y, 2.10 + (o - 2.10 if math.cos(a) >= 0 else .1) * abs(math.cos(a)) ** .72 * (1 if math.cos(a) >= 0 else -1)) for a in (TAU * i / n for i in range(n))]
nimm(loft([hring(y) for y in list(np.linspace(1.25, .5, 9)) + list(np.linspace(.3, -2.85, 20))]), 'lack', winkel=50)
def hauf(w, d, mat): g = loft([hring(y, 40, d) for y in np.linspace(1.2, -2.8, 40)]); bool_(g, w, 'INTERSECT'); weg(w); bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < .12 and abs(f.normal.x) > .95], context='FACES'); bm.to_mesh(g.data); bm.free(); nimm(g, mat, winkel=40)
for x in ((.15, .8), (-.8, -.15)):
    hauf(prisma(runde([(.55, 2.52), (.50, 2.74), (.02, 2.80), (.02, 2.52)], .05), *x), .006, 'dunkel'); hauf(ringprisma(runde([(-.25, 2.50), (-.25, 2.82), (-1.55, 2.76), (-1.55, 2.46)], .06), .006, -.006, *x), .003, 'fuge')
for s in (1, -1):
    for i in range(6): nimm(kiste((.022, .50, .012), (s * (hw(.28) * .985 + .004), .28, 2.545 + i * .042), .003, (0, s * .5, 0)), 'lack')
    for i in range(5): nimm(kiste((.02, .055, .012), (s * (hw(-1.95) * .97 + .006), -1.86 - i * .075, 2.52 - i * .012), .004), 'dunkel')
nimm(dreh([(.115, 0), (.135, .02), (.15, .34), (.158, .44), (.146, .44), (.13, .30), (.10, .05), (0, .05)], (.0, -2.05, 2.62), (0, -.86, .5), 28), 'heiss')                    # Auspuff
nimm(dreh([(.17, -.02), (.185, .0), (.17, .05), (.14, .05)], (.0, -2.05, 2.62), (0, -.86, .5), 28), 'metall')

# ==================== Heck: Seitenleitwerk, Höhenleitwerk, Heckrotor, Sporn ====================
def profil(t, n=9): u = [.5 * (1 - math.cos(PI * i / n)) for i in range(n + 1)]; f = lambda x: 5 * t * (.2969 * math.sqrt(x) - .126 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4); return [(x, f(x)) for x in u] + [(x, -f(x)) for x in u[-2:0:-1]]
def fluegel(S, t, quer='x'): return loft([[(px + w * c, py - u * c, pz) if quer == 'x' else (px, py - u * c, pz + w * c) for u, w in profil(t)] for (px, py, pz, c) in S])
oben = [(0, -6.62, 1.95, 1.06), (0, -6.86, 2.25, .88), (0, -7.12, 2.62, .74), (0, -7.38, 3.02, .60), (0, -7.45, 3.12, .52), (0, -7.55, 3.16, .36)]; unten = [(0, -6.70, 1.95, .92), (0, -6.85, 1.62, .76), (0, -7.05, 1.24, .58), (0, -7.14, 1.10, .48), (0, -7.24, 1.05, .32)]
nimm(fluegel(oben, .12), 'lack', winkel=40); nimm(fluegel(unten, .13), 'lack', winkel=40)
nimm(loft([[(w * c * 1.02, y - u * c * 1.0 + .003, z) for u, w in profil(.122)] for y, z, c in ((-7.02, 2.48, .79), (-7.215, 2.77, .69))], (False, False)), 'hell', winkel=40)
nimm(fluegel([(x, -5.42 - .05 * x, 1.93, .46 - .06 * x) for x in (0, .3, .7, 1.1, 1.24, 1.28)], .13, 'z'), 'lack', spiegel=True, winkel=40)
nimm(loft([[(1.27 + w * .5, y - u * c, z) for u, w in profil(.05)] for y, z, c in ((-5.40, 1.66, .34), (-5.36, 1.80, .46), (-5.36, 2.06, .50), (-5.48, 2.26, .36))]), 'hell', spiegel=True, winkel=40)
nimm(rohr([(0, -6.98, 1.20), (0, -7.22, .84), (0, -7.52, .74), (0, -7.74, .84)], .017, 10), 'metall')
nimm(zyl((0, -7.18, 1.98), (.24, -7.18, 1.98), .085, .06, 18, .01), 'lack'); nimm(dreh([(0, -.16), (.08, -.13), (.125, 0), (.08, .13), (0, .16)], (0, -7.18, 1.98), (1, 0, 0), 18), 'lack')
nimm(rohr([(0, y, fo(y) + .025) for y in (-2.6, -3.2, -4.2, -5.4, -6.6)], .042, 10, 3), 'dunkel')                                                             # Wellenabdeckung
for y in (-3.1, -3.9, -4.7, -5.5, -6.3): nimm(kiste((.12, .05, .035), (0, y, fo(y) + .035), .01), 'lack')
nimm(dreh([(0, -.05), (.05, -.045), (.065, 0), (.05, .06), (0, .07)], (.24, -7.18, 1.98), (1, 0, 0), 16), 'metall', 'heckrotor')
for k in range(2):
    M = Matrix.Translation((.27, -7.18, 1.98)) @ Matrix.Rotation(k * PI, 4, 'X'); R = []
    for r in (.06, .16, .24, .5, .8, .93): c = .07 if r < .2 else .165; tw = math.radians(14 - 7 * r); R.append([((w * c * (1 if r > .2 else 3)) * math.cos(tw) + (u - .3) * c * math.sin(tw), (u - .3) * c * math.cos(tw) - w * c * math.sin(tw), r) for u, w in profil(.13, 6)])
    nimm(loft(R), 'blatt', 'heckrotor', orte=[M], winkel=40)

# ==================== Kufen ====================
nimm(rohr([(1.10, -1.55, .055), (1.10, -.4, .05), (1.10, 1.0, .05), (1.10, 2.0, .05), (1.10, 2.42, .10), (1.10, 2.70, .26), (1.10, 2.86, .46)], .043, 14, 7), 'dunkel', spiegel=True); nimm(kiste((.05, 1.9, .02), (1.10, .35, .012), .006), 'metall', spiegel=True)
for y in (1.22, -.82): nimm(rohr([(-1.10, y, .07), (-1.03, y, .22), (-.86, y, .44), (-.58, y, .565), (0, y, .60), (.58, y, .565), (.86, y, .44), (1.03, y, .22), (1.10, y, .07)], .046, 14, 7, .62), 'dunkel'); [nimm(kiste((.12, .16, .07), (s * 1.10, y, .075), .025), 'metall') for s in (1, -1)]; [nimm(kiste((.17, .14, .10), (s * .50, y, .575), .03), 'dunkel') for s in (1, -1)]
nimm(kiste((.20, 1.75, .028), (1.02, .22, .355), .01), 'dunkel', spiegel=True)                                                                                  # Trittbrett
for y in (1.02, -.60): nimm(zyl((1.03, y, .34), (1.03, y + .16 * (1 if y > 0 else -1), .22), .016, n=8), 'dunkel', spiegel=True)

# ==================== Rotorkopf und Blätter ====================
Z = 3.12
nimm(dreh([(.16, 2.86), (.13, 2.90), (.115, 2.98), (0, 2.98)], (0, 0, 0), (0, 0, 1), 24), 'dunkel'); nimm(zyl((0, 0, 2.6), (0, 0, 3.02), .062, n=20), 'metall', 'nabe')
nimm(dreh([(0, -.075), (.22, -.075), (.245, -.06), (.245, -.035), (.10, -.03), (.10, .0)], (0, 0, Z - .02), (0, 0, 1), 28), 'metall', 'nabe'); nimm(dreh([(0, -.03), (.15, -.03), (.175, 0), (.14, .06), (.07, .095), (0, .105)], (0, 0, Z + .02), (0, 0, 1), 26), 'dunkel', 'nabe')
KO = math.radians(3.2)                                            # Konuswinkel im Flug
for k in range(3):
    M = Matrix.Rotation(k * TAU / 3, 4, 'Z') @ Matrix.Translation((0, 0, Z)) @ Matrix.Rotation(-KO, 4, 'Y') @ Matrix.Translation((0, 0, -Z)); D = Matrix.Rotation(k * TAU / 3, 4, 'Z')
    nimm(prisma(runde([(.08, -.13), (.42, -.055), (.50, -.05), (.50, .05), (.42, .055), (.08, .13)], .02), Z - .02, Z + .012, 'z'), 'metall', 'nabe', orte=[D]); nimm(kiste((.40, .13, .055), (.58, 0, Z + .045), .016), 'dunkel', 'nabe', orte=[M]); nimm(kiste((.40, .13, .05), (.58, 0, Z - .055), .016), 'dunkel', 'nabe', orte=[M]); nimm(zyl((.44, 0, Z - .07), (.44, 0, Z + .07), .05, n=14, f=.008), 'metall', 'nabe', orte=[M])
    nimm(zyl((.30, .15, Z + .0), (.70, .115, Z + .0), .026, n=10, f=.004), 'metall', 'nabe', orte=[M]); nimm(zyl((.20, .17, 2.93), (.36, .20, Z - .05), .012, n=8), 'metall', 'nabe', orte=[D]); [nimm(zyl((x, 0, Z - .085), (x, 0, Z + .085), .016, n=8), 'metall', 'nabe', orte=[M]) for x in (.66, .74)]
    R = []; S = [.60, .74, .92, 1.12, 1.5, 2.2, 3.0, 3.8, 4.6, 5.02, 5.10, 5.26, 5.33, 5.36]
    for x in S: c = .35 * min(1, .40 + .60 * max(0, min(1, (x - .74) / .38))) * (1 if x < 5.25 else .80 if x < 5.35 else .55); tw = math.radians(9 - 11 * x / 5.36); d = .115 if x > .95 else .22; R.append([(x, (u - .27) * c * math.cos(tw) + w * c * math.sin(tw), Z - (u - .27) * c * math.sin(tw) + w * c * math.cos(tw)) for u, w in profil(d, 7)])
    nimm(loft(R[:10], (True, False)), 'blatt', 'nabe', orte=[M], winkel=40); nimm(loft(R[9:11], (False, False)), 'hell', 'nabe', orte=[M], winkel=40); nimm(loft(R[10:], (False, True)), 'blatt', 'nabe', orte=[M], winkel=40)
nimm(dreh([(.20, 0), (.235, .015), (.235, .04), (.20, .05), (.07, .05)], (0, 0, 2.90), (0, 0, 1), 24), 'metall', 'nabe')

# ==================== Suchscheinwerfer (Nullpunkt im Gelenk, strahlt nach −z), Kamerakugel, Antennen ====================
x, y, z = ORT['strahler']
nimm(zyl((x, y, z + .34), (x, y, z + .16), .045, n=14, f=.006), 'dunkel'); nimm(kiste((.34, .10, .035), (x, y, z + .165), .012), 'dunkel'); [nimm(kiste((.022, .08, .20), (x + s * .165, y, z + .075), .008), 'dunkel') for s in (1, -1)]
nimm(dreh([(0, .165), (.07, .16), (.115, .12), (.135, .04), (.142, -.10), (.150, -.12), (.150, -.145), (.140, -.145), (.128, -.11)], (x, y, z), (0, 0, 1), 30), 'dunkel', 'strahler', winkel=30); [nimm(dreh([(.139 - i * .006, .06 + i * .024 - .006), (.152 - i * .007, .06 + i * .024), (.139 - i * .006, .06 + i * .024 + .006)], (x, y, z), (0, 0, 1), 30), 'metall', 'strahler') for i in range(3)]; nimm(dreh([(.128, -.112), (.09, -.120), (0, -.124)], (x, y, z), (0, 0, 1), 30), 'linse', 'strahler')
nimm(zyl((-.45, 2.02, .72), (-.45, 2.02, .50), .06, n=16, f=.006), 'dunkel'); nimm(dreh([(0, -.13)] + [(.13 * math.sin(a), -.13 * math.cos(a)) for a in np.linspace(.2, PI - .25, 14)] + [(0, .127)], (-.45, 2.02, .42), (0, 0, 1), 26), 'lack', winkel=60); nimm(zyl((-.45, 2.10, .40), (-.45, 2.155, .385), .045, n=18, f=.004), 'glas')
nimm(prisma([(-1.0, .60), (-1.16, .60), (-1.20, .36), (-1.12, .36)], -.008, .008), 'dunkel', winkel=20); nimm(prisma([(-3.6, 2.08), (-3.85, 2.08), (-3.92, 2.40), (-3.82, 2.40)], -.009, .009), 'dunkel', winkel=20); nimm(zyl((.0, -4.6, 1.74), (.0, -4.9, 1.30), .009, .004, 8), 'dunkel'); nimm(dreh([(0, 0), (.08, 0), (.07, .035), (0, .05)], (.22, 1.10, 2.49), (0, 0, 1), 18), 'hell')
nimm(rohr([(.04, 3.31, 1.10), (.04, 3.52, 1.08)], .010, 8, 1), 'metall'); [nimm(rohr([(s * .12, 2.60, 1.42), (s * .20, 2.42, 1.72), (s * .28, 2.22, 1.98)], .009, 6, 3), 'dichtung') for s in (1, -1)]
# Lampen: rot links, grün rechts an den Enden des Höhenleitwerks, weiß am Heck, rotes Rundumlicht unten und oben
for q, m, p, d in ((1, 'rot', (-1.31, -5.46, 1.95), (-1, .2, 0)), (1, 'gruen', (1.31, -5.46, 1.95), (1, .2, 0)), (1, 'weiss', (0, -7.93, 3.05), (0, -1, 0)), (1.4, 'blitz', (0, -.35, .565), (0, 0, -1)), (1.2, 'blitz', (0, -7.60, 3.16), (0, 0, 1))): nimm(dreh([(0, -.02), (.032 * q, -.02), (.032 * q, .015), (.022 * q, .04), (0, .05)], p, d, 14), m, winkel=50)

# ==================== Innenraum ====================
for w in (kiste((3, 3.9, .04), (0, .85, .80), 0), kiste((3, .04, 3), (0, -1.16, 1.6), 0)): h = haut(-.03); bool_(w, h, 'INTERSECT'); weg(h); nimm(w, 'innen')
def sitz(x, y): nimm(kiste((.46, .46, .12), (x, y, 1.06), .04), 'sitz'); nimm(kiste((.44, .10, .66), (x, y - .25, 1.40), .04, (.16, 0, 0)), 'sitz'); nimm(kiste((.24, .08, .18), (x, y - .33, 1.86), .035, (.16, 0, 0)), 'sitz'); nimm(kiste((.40, .36, .20), (x, y, .92), .02), 'innen')
for x in (-.42, .42): sitz(x, 1.28)
for x in (-.56, 0, .56): sitz(x, -.30)
nimm(kiste((1.20, .26, .30), (0, 2.42, 1.16), .05, (-.35, 0, 0)), 'innen'); [nimm(kiste((.26, .012, .15), (x, 2.30, 1.23), .004, (-.35, 0, 0)), 'schirm') for x in (-.42, -.13, .16, .45)]; nimm(kiste((.26, .9, .16), (0, 1.85, .92), .04), 'innen')
def mensch(x, y): nimm(dreh([(0, 0), (.15, .02), (.19, .16), (.21, .40), (.17, .52), (.07, .58), (.065, .64), (0, .66)], (x, y - .06, 1.12), (0, -.10, 1), 18), 'person', winkel=60); nimm(dreh([(0, -.135), (.09, -.11), (.135, 0), (.125, .07), (.075, .125), (0, .14)], (x, y - .10, 1.90), (0, 0, 1), 20), 'person', winkel=60); [nimm(rohr([(x + s * .20, y - .08, 1.58), (x + s * .27, y + .10, 1.36), (x + s * .10, y + .40, 1.24)], .05, 8, 3), 'person', winkel=60) for s in (1, -1)]; [nimm(rohr([(x + s * .10, y + .02, 1.18), (x + s * .13, y + .46, 1.16), (x + s * .13, y + .62, .84)], .075, 8, 3), 'person', winkel=60) for s in (1, -1)]
mensch(-.42, 1.28); mensch(.42, 1.28)

# ==================== Zusammenfassen, Verschattung je Ecke, Ausgabe ====================
weg(voll); FERTIG = []
for (teil, mat), L in TEILE.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; L[0].name = f'{teil}__{mat}'; L[0].data.materials.clear()
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.data.materials.clear(); m = o.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; fest(o); FERTIG.append((teil, mat, o))
alleV, alleF = [], []
for teil, mat, o in FERTIG:
    if teil in ('nabe', 'heckrotor') or mat in ('glas', 'linse', 'rot', 'gruen', 'weiss', 'blitz'): continue
    n = len(alleV); alleV += [v.co.copy() for v in o.data.vertices]; alleF += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
B = BVHTree.FromPolygons(alleV, alleF); rng = np.random.default_rng(3); K = 26; G = [(lambda z, a: Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)))(math.sqrt((i + .5) / K), TAU * i * .61803) for i in range(K)]; summe = 0
for teil, mat, o in FERTIG:
    me = o.data; c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); W = np.ones((len(me.vertices), 4))
    if teil == 'rumpf' and mat not in ('glas', 'rot', 'gruen', 'weiss', 'blitz', 'schirm'):
        for i, v in enumerate(me.vertices):
            n = v.normal; u, w, d = achsen(n); p = v.co + n * .012; s = sum(1 for g in G if B.ray_cast(p, u * g.x + w * g.y + d * g.z, 1.1)[0] is not None); W[i, :3] = (1 - s / K) ** 1.15
    c.data.foreach_set('color', W.ravel().astype(np.float32)); me.color_attributes.active_color = c; q = Vector(ORT.get(teil, (0, 0, 0))); me.transform(Matrix.Translation(-q)); o.location = q; summe += len(me.polygons); print(f'{teil}__{mat}', len(me.polygons))
bpy.ops.object.select_all(action='SELECT'); p = os.path.join(AUS, 'heli.glb')
bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', export_yup=False, export_texcoords=False, export_normals=True, export_tangents=False, export_materials='NONE', export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('heli.glb', summe, 'Dreiecke', round(os.path.getsize(p) / 1e6, 2), 'MB')
