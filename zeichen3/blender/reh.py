# Reh (Capreolus, Ricke im Winterfell) für Station 4: Schulterhöhe rund 70 cm. Körper als glattes Abstandsfeld aus Muskeln und Knochen, daraus ein Netz mit Farbe, Felllänge, Kämmrichtung und Gewichten für 29 lose Knochen.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --factory-startup --python zeichen3/blender/reh.py -- [grob]  ->  zeichen3/modelle/reh.glb (Netze: fell, pelz, auge)
# Maße in Metern, Nullpunkt am Boden unter der Körpermitte, Blick nach +y, rechts +x, z oben. Ruhehaltung: steht, Hals halb gehoben. Die Bewegung rechnet src/reh_modell.js.
# Eigene Punktwerte im Netz: COLOR = Fellfarbe (linear), _KAMM = Kämmrichtung, _FELL = (Felllänge in m, Nässe/Glanz, Hornanteil)
import bpy, os, sys, math, time
import numpy as np, openvdb as vdb
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'modelle'); ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; GROB = 'grob' in ARG
T0 = time.time(); F = np.float32; H = .004 if GROB else .0022; A = lambda *a: np.array(a, np.float64)
def sag(*a): print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ==================== Gelenke (y, z), Seite x ====================
G = {'widerrist': (.170, .655), 'bug': (.285, .500), 'ellbogen': (.178, .418), 'karpus': (.186, .247), 'fesselV': (.180, .086), 'hufV': (.214, .0),
     'huefte': (-.255, .578), 'knie': (-.150, .438), 'sprung': (-.330, .285), 'fesselH': (-.306, .090), 'hufH': (-.272, .0),
     'ruecken1': (-.02, .630), 'ruecken2': (-.170, .645), 'hals0': (.235, .600), 'hals1': (.300, .690), 'hals2': (.355, .780), 'kopf': (.402, .862), 'schwanz': (-.360, .650)}
KO = A(0, .402, .862); KR = math.radians(-27); E1 = A(0, math.cos(KR), math.sin(KR)); E3 = A(0, -math.sin(KR), math.cos(KR))      # Kopf: u entlang der Nase, w nach oben
def kp(x, u, w): return tuple(A(x, 0, 0) + KO + u * E1 + w * E3)

# ==================== Abstandsfeld (rechte Hälfte, gespiegelt) ====================
LO = A(H / 2, -.47, -.012); HI = A(.17, .66, 1.02); ax = [np.arange(l, u, H, dtype=F) for l, u in zip(LO, HI)]; D = np.full([len(a) for a in ax], .05, F)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * F(.25)
def block(lo, hi, rand):
    s = [slice(max(0, int((l - rand - a[0]) / H)), min(len(a), int((u + rand - a[0]) / H) + 2)) for l, u, a in zip(lo, hi, ax)]
    return tuple(s), np.meshgrid(*[a[q] for a, q in zip(ax, s)], indexing='ij', sparse=True)
def rein(s, d, k, weg=False):
    if weg: D[s] = -smin(-D[s], d, F(k))
    else: D[s] = smin(D[s], d, F(k))
def kap(a, b, r1, r2, k=.012, sx=1., weg=False):      # Kapsel mit zwei Halbmessern; sx > 1 macht sie schmaler (quer)
    a, b = A(*a), A(*b); R = max(r1, r2); s, (X, Y, Z) = block(np.minimum(a, b) - R, np.maximum(a, b) + R, k + .012); d = b - a; d2 = d * [sx, 1, 1]; L = float(d2 @ d2) or 1e-9
    h = np.clip((((X - a[0]) * sx) * d2[0] + (Y - a[1]) * d2[1] + (Z - a[2]) * d2[2]) / L, 0, 1).astype(F)
    q = np.sqrt(((X - a[0]) * sx - h * d2[0]) ** 2 + (Y - a[1] - h * d2[1]) ** 2 + (Z - a[2] - h * d2[2]) ** 2) - (r1 + (r2 - r1) * h); rein(s, q.astype(F), k, weg)
def ell(c, r, w=0., k=.02, weg=False):      # Ellipsoid, um die Querachse gedreht (w in Grad, + = vorn hoch)
    c, r = A(*c), A(*r); R = max(r[1], r[2]); s, (X, Y, Z) = block(c - [r[0], R, R], c + [r[0], R, R], k + .012); a = math.radians(w); y, z = Y - c[1], Z - c[2]; u, v = y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
    k0 = np.sqrt(((X - c[0]) / r[0]) ** 2 + (u / r[1]) ** 2 + (v / r[2]) ** 2); k1 = np.sqrt(((X - c[0]) / r[0] ** 2) ** 2 + (u / r[1] ** 2) ** 2 + (v / r[2] ** 2) ** 2); rein(s, (k0 * (k0 - 1) / np.maximum(k1, 1e-6)).astype(F), k, weg)
def kopfell(x, u, w, r, dreh=0., k=.012, weg=False): ell(kp(x, u, w), r, -27 + dreh, k, weg)
def kopfkap(a, b, r1, r2, k=.010, sx=1., weg=False): kap(kp(*a), kp(*b), r1, r2, k, sx, weg)
def rumpf():
    ell((0, .135, .545), (.088, .165, .128), -6, .03); ell((0, -.02, .553), (.099, .20, .120), 0, .04); ell((0, -.155, .572), (.090, .17, .105), 6, .04); ell((0, -.265, .615), (.074, .125, .092), 8, .04)
    kap((0, .195, .664), (0, .05, .652), .026, .028, .04, .9); kap((0, .05, .648), (0, -.15, .664), .034, .034, .05, .8); kap((0, -.15, .664), (0, -.25, .682), .036, .040, .05, .8); kap((0, -.24, .682), (0, -.345, .640), .042, .036, .04, .9); kap((0, .262, .515), (0, .20, .445), .046, .034, .04)
    kap((0, .225, .575), (0, .300, .680), .098, .070, .05, 1.42); kap((0, .300, .680), (0, .358, .775), .070, .052, .03, 1.28); kap((0, .358, .775), (0, .400, .850), .052, .043, .03, 1.16); kap((0, .262, .560), (0, .372, .765), .040, .026, .03)
def bein_v():
    ell((.058, .215, .575), (.034, .066, .120), 25, .035); kap((.060, .180, .655), (.072, .272, .515), .022, .036, .03); ell((.066, .190, .478), (.034, .062, .062), 20, .03)
    kap((.070, .278, .502), (.064, .184, .424), .038, .034, .028); kap((.062, .178, .426), (.057, .186, .335), .033, .0205, .02); kap((.057, .186, .335), (.054, .187, .250), .0205, .0142, .014); ell((.0545, .1885, .246), (.0152, .0172, .021), 0, .008); kap((.0545, .168, .252), (.054, .172, .236), .008, .006, .008)
    kap((.0535, .1845, .235), (.0515, .1820, .096), .0112, .0098, .010); kap((.0535, .1735, .232), (.0515, .1705, .096), .0068, .0070, .006); ell((.0515, .1790, .086), (.0133, .0158, .0150), 0, .008)
    for s in (-1, 1): kap((.0515 + s * .0072, .1590, .081), (.0515 + s * .0085, .1555, .069), .0052, .0040, .004)
    kap((.0515, .181, .080), (.0512, .199, .040), .0118, .0120, .008); huf(.0512, .199, .214)
def huf(x, y0, y1):
    for s in (-1, 1): kap((x + s * .0085, y0 - .002, .030), (x + s * .0092, y0 + .004, .011), .0112, .0108, .006); kap((x + s * .0092, y0 + .004, .011), (x + s * .0078, y1 + .010, .004), .0108, .0050, .004)
def bein_h():
    ell((.052, -.255, .625), (.046, .095, .070), 12, .035); ell((.062, -.245, .530), (.041, .078, .120), -14, .035); kap((.050, -.335, .600), (.060, -.305, .455), .042, .034, .03); kap((.062, -.205, .575), (.070, -.160, .452), .050, .032, .03)
    ell((.069, -.155, .440), (.027, .028, .032), 0, .02); kap((.060, -.145, .500), (.050, -.085, .505), .026, .018, .045)
    kap((.067, -.172, .432), (.060, -.262, .345), .037, .0235, .025); kap((.060, -.262, .345), (.056, -.326, .288), .0235, .0145, .015); kap((.061, -.285, .410), (.056, -.352, .312), .0135, .0072, .016); kap((.056, -.353, .312), (.0555, -.345, .285), .0088, .0090, .009)
    ell((.0558, -.329, .283), (.0158, .0195, .025), 8, .008); kap((.0550, -.326, .272), (.0520, -.3075, .100), .0128, .0104, .010); kap((.0550, -.3405, .272), (.0520, -.3205, .100), .0074, .0072, .006); ell((.052, -.3070, .090), (.0138, .0164, .0156), 0, .008)
    for s in (-1, 1): kap((.052 + s * .0072, -.3275, .085), (.052 + s * .0085, -.3310, .073), .0052, .0040, .004)
    kap((.052, -.3045, .083), (.0515, -.2870, .040), .0122, .0122, .008); huf(.0515, -.287, -.272)
def kopf():
    kopfell(0, .046, .012, (.0375, .052, .040), 0, .02); kopfell(0, .088, .010, (.0345, .050, .031), 6, .015); kopfkap((0, .100, .000), (0, .170, -.006), .0305, .0185, .02, 1.12); kopfkap((0, .092, .022), (0, .172, .0055), .0135, .0110, .015)
    kopfell(.019, .052, -.020, (.0185, .042, .030), 0, .015); kopfkap((.013, .060, -.030), (.0065, .160, -.0215), .0135, .0090, .012); kopfell(0, .168, -.0195, (.0125, .015, .0095), 0, .008); kopfell(0, .183, -.0015, (.0172, .0110, .0135), 10, .008)
    kopfell(.0300, .087, .0140, (.0125, .0225, .0170), 8, .010); kopfkap((.026, .004, .026), (.034, .000, .042), .0150, .0125, .014); kopfkap((.010, .020, .040), (.010, .060, .038), .012, .010, .015)
    kopfell(.0385, .0895, .0118, (.0110, .0138, .0115), 0, .003, True); kopfell(.0100, .1935, .0010, (.0036, .0052, .0034), 35, .003, True); kopfkap((.0150, .188, -.0125), (.0225, .135, -.0165), .0014, .0010, .003, 1., True); kopfkap((0, .197, -.004), (0, .190, -.0135), .0010, .0010, .002, 1., True)
rumpf(); bein_v(); bein_h(); kopf(); D = np.maximum(D, -np.broadcast_to(ax[2][None, None, :], D.shape) + F(.0004)); sag('Feld', D.shape)
if not GROB:      # ganz leicht glätten nur am Rumpf (weiche Muskelübergänge), Beine und Kopf bleiben scharf
    pass

VOLL = np.concatenate([D[::-1], D], 0); fx = np.concatenate([-ax[0][::-1], ax[0]]); g = vdb.FloatGrid(background=6 * H); g.copyFromArray(np.clip(VOLL, -6 * H, 6 * H).astype(F)); P, TR, Q = g.convertToPolygons(isovalue=0., adaptivity=0.); P = P * H + A(fx[0], ax[1][0], ax[2][0]); sag('Netz', len(P), len(Q), len(TR))
def tri(feld, p):
    q = (p - A(fx[0], ax[1][0], ax[2][0])) / H; i = np.clip(np.floor(q).astype(int), 0, np.array(feld.shape) - 2); f = q - i; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + feld[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return r
def normale(p, e=H): n = np.stack([tri(VOLL, p + e * v) - tri(VOLL, p - e * v) for v in np.eye(3)], 1); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

# ==================== Netz verkleinern (Kopf und Läufe feiner) ====================
bpy.ops.wm.read_factory_settings(use_empty=True)
def netz(name, P, faces): m = bpy.data.meshes.new(name); m.from_pydata(P.tolist(), [], faces); m.update(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def klein(o, ziel, wichtig=None):
    bpy.context.view_layer.objects.active = o; o.select_set(True); t = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); n = len(o.data.polygons); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, ziel / n)
    if wichtig is not None: vg = o.vertex_groups.new(name='w'); w = wichtig(np.array([v.co for v in o.data.vertices])); [vg.add([i], float(x), 'REPLACE') for i, x in enumerate(w)]; d.vertex_group = 'w'; d.vertex_group_factor = 1.5
    bpy.ops.object.modifier_apply(modifier='d'); o.select_set(False); m = o.data; p = np.array([v.co for v in m.vertices]); f = np.array([list(q.vertices) for q in m.polygons]); return p, f
faces = [list(map(int, q))[::-1] for q in Q] + [list(map(int, q))[::-1] for q in TR]; roh = netz('roh', P, faces); kpf = lambda p: np.stack([p[:, 0], (p - KO) @ E1, (p - KO) @ E3], 1)
p1, f1 = klein(roh, 30000, lambda p: np.clip(sm(-.02, .02, kpf(p)[:, 1]) * sm(.80, .84, p[:, 2] + .1 * (p[:, 1] > .3)) * .0 + .55 + .35 * sm(.34, .30, p[:, 2]) * 0, 0, 1)); sag('fell', len(p1), len(f1))
# gleiche Richtung der Flächen wie die Normalen des Feldes
def richten(p, f):
    n = normale(p, H * .8); fn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); um = (fn * n[f].sum(1)).sum(1) < 0; f[um] = f[um][:, ::-1]; return n, f
n1, f1 = richten(p1, f1)

# ==================== Lauscher (Ohren): gewölbte Schale mit Dicke ====================
def ohr(s, nu=22, nv=13):
    B = A(*kp(s * .033, .000, .040)); auf = A(s * .46, -.22, .86); auf /= np.linalg.norm(auf); vorn = A(s * .42, .86, .10); vorn -= auf * (vorn @ auf); vorn /= np.linalg.norm(vorn); quer = np.cross(auf, vorn); P, N, inn, uu = [], [], [], []; LG = .138
    def pkt(u, v, t):      # u 0 … 1 entlang, v −1 … 1 quer, t 0 innen, 1 außen
        b = .0315 * math.sin(math.pi * (.13 + .87 * u) ** .80) ** .85 * (1 - .25 * u) + .0005; b = max(b, .012 * (1 - u) ** 3); w = v * (1.95 - 1.0 * u ** .7) ; r = b / max(math.sin(min(1.5, 1.95 - 1.0 * u ** .7)), .3); d = .0032 * (1 - v * v * .75) * (1 - .6 * u) * (1 if t else -1) * .5
        return B + auf * (LG * u - .012 + .006 * (1 - v * v) * u) + quer * math.sin(w) * r * 1.0 - vorn * (math.cos(w) * (r + d) - r * .55) + quer * math.sin(w) * d + vorn * .010 * u * u
    for t in (0, 1):
        for i in range(nu):
            for j in range(nv):
                u = (i / (nu - 1)) ** .9; v = -1 + 2 * j / (nv - 1); e = 1e-3; q = pkt(u, v, t); a = pkt(min(u + e, 1), v, t) - pkt(max(u - e, 0), v, t); b = pkt(u, min(v + e, 1), t) - pkt(u, max(v - e, -1), t); n = np.cross(a, b); n /= max(np.linalg.norm(n), 1e-9); m = -vorn * math.cos(v * 1.4) + quer * math.sin(v * 1.4); n = n * np.sign(n @ m or 1) * (1 if t else -1); P.append(q); N.append(n); inn.append(1 - t); uu.append((u, v))
    f = []; o = nu * nv
    for i in range(nu - 1):
        for j in range(nv - 1): a, b, c, d = i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j; f += [(a, b, c), (a, c, d), (o + a, o + c, o + b), (o + a, o + d, o + c)]
        for j in (0, nv - 1): a, d = i * nv + j, (i + 1) * nv + j; f += [(a, d, o + d), (a, o + d, o + a)]
    P, N, f = np.array(P), np.array(N), np.array(f); fn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); um = (fn * N[f].sum(1)).sum(1) < 0; f[um] = f[um][:, ::-1]; return P, N, f, np.array(inn), np.array(uu), auf
OHR = [ohr(1), ohr(-1)]

# ==================== Farbe, Felllänge, Kämmrichtung ====================
def lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def rausch(p, f, s=0):
    q = p * f + s; i = np.floor(q); w = q - i; w = w * w * (3 - 2 * w); h = lambda o: np.modf(np.abs(np.sin((i + o) @ A(127.1, 311.7, 74.7)) * 43758.5453))[0]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + h(A(a, b, c)) * (w[:, 0] if a else 1 - w[:, 0]) * (w[:, 1] if b else 1 - w[:, 1]) * (w[:, 2] if c else 1 - w[:, 2])
    return r
RUECK, FLANK, BAUCH, WEISS, HALSV, LAUF, STIRN, WANGE, SCHWARZ, HORN = map(lin, ['#463c34', '#6b5b4b', '#998975', '#efe9dc', '#93856f', '#7d6448', '#4a3d33', '#7f6d5a', '#0d0c0d', '#17130f'])
def mi(a, b, t): return a + (b - a) * np.asarray(t)[:, None]
def seg(p, a, b): a, b = A(*a), A(*b); d = b - a; h = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - h[:, None] * d, axis=1), h
def malen(p, n):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; k = kpf(p); u, w = k[:, 1], k[:, 2]; hd, ht = seg(p, (0, .235, .600), (0, .402, .862)); istK = sm(.000, .030, u) * sm(.70, .76, z + .05 * (y > .42)) * (y > .33); istH = sm(.075, .16, (y - .16) * .6 + (z - .62) * .8) * (1 - istK); lauf = sm(.44, .36, z); bein = sm(.36, .30, z)
    r = rausch(p, 16) * .6 + rausch(p, 41, 5) * .4 - .5; c = mi(FLANK[None] * 1., RUECK, sm(.605, .70, z + .05 * r + .02 * (y < -.2))); c = mi(c, BAUCH, sm(.50, .445, z + .04 * r) * (n[:, 2] < .15) * .85)
    c = mi(c, FLANK * .93, istH * .7); vk = ((p - A(0, .235, .600)) @ (A(0, .262, -.167) / .3107)); c = mi(c, HALSV, istH * sm(.02, .07, vk + .02 * r) * .75); c = mi(c, WEISS * .85, istH * np.exp(-((ht - .80) / .10) ** 2) * sm(.030, .045, vk) * sm(.030, .012, x) * .9)
    c = mi(c, LAUF, lauf * .85); c = mi(c, LAUF * .72, bein * sm(.0, .8, np.where(y > -.05, n[:, 1], n[:, 1])) * .55); c = mi(c, BAUCH, sm(.52, .40, z) * sm(.25, .8, -np.sign(p[:, 0]) * n[:, 0]) * .55)
    sp = np.exp(-((x / .062) ** 2 + ((z - .612) / .074) ** 2) ** 1.6) * sm(-.325, -.352, y + .10 * (x / .07) ** 2 * .25) * sm(.1, .45, -n[:, 1]); c = mi(c, WEISS, np.clip(sp * 1.6 + .25 * r * sp, 0, 1))      # Spiegel
    # Gesicht: dunkle Stirn, heller Ring ums Auge, schwarzer Windfang, weiße Lippe und weißes Kinn
    ko = mi(np.repeat(WANGE[None], len(p), 0), STIRN, sm(.006, .030, w + .004 * r)); ko = mi(ko, STIRN * .75, sm(.10, .135, u) * sm(-.002, .010, w) * .8); ko = mi(ko, BAUCH * 1.1, sm(-.012, -.034, w) * .8); au = np.sqrt(((u - .0895) / 1.25) ** 2 + (w - .0118) ** 2); ko = mi(ko, BAUCH, np.exp(-((au - .0185) / .0045) ** 2) * (x > .018) * .55); ko = mi(ko, SCHWARZ * 1.5, sm(.0155, .0125, au) * (x > .020))
    tr = seg(k[:, [1, 2]] @ A([1, 0, 0], [0, 1, 0]), (.100, .006, 0), (.118, -.004, 0))[0]; ko = mi(ko, SCHWARZ * 1.6, sm(.0042, .0018, tr) * (x > .015) * .7)
    ko = mi(ko, SCHWARZ * 1.8, sm(.158, .168, u) * sm(-.0165, -.0135, w) * .85); ko = mi(ko, WEISS, sm(.166, .172, u) * sm(-.0135, -.0085, w) * sm(.006, .012, x) * (w < .001) * .9); ko = mi(ko, WEISS, sm(.138, .152, u) * sm(-.0165, -.0190, w)); mund = np.abs(w + .0145 + .004 * (u < .16) * (.16 - u) * 20); ko = mi(ko, SCHWARZ, sm(.0026, .0010, mund) * sm(.130, .140, u))
    nase = sm(.1735, .1775, u + .25 * np.clip(w, -.01, .02)) * sm(-.0125, -.0095, w); ko = mi(ko, SCHWARZ, nase); c = mi(c, ko, istK)
    hf = sm(.040, .034, z + .10 * np.where(y > 0, .199 - y, -.287 - y) * -1 * .15); c = mi(c, HORN, hf); after = sm(.0, .004, np.where(y > 0, .164 - y, -.322 - y)) * (z > .060) * (z < .092); c = mi(c, HORN, after)
    lg = .0125 - .002 * sm(.60, .45, z); lg = lg + .003 * istH; lg = np.where(istK > .5, .0035 + .004 * sm(.09, .02, u), lg) * (1 - .0 * istK); lg = lg * (1 - lauf) + .0065 * lauf; lg = lg * (1 - bein) + .0028 * bein; lg = lg * (1 - sm(.02, .20, istK) * .55); lg = lg + .009 * np.clip(sp, 0, 1); lg *= (1 - hf) * (1 - after * .7) * (1 - np.clip(nase * istK, 0, 1)) * (1 - istK * sm(.022, .014, au) * (x > .015)); horn = np.clip(hf + after, 0, 1); nass = np.clip(nase * istK, 0, 1)
    # Kämmrichtung: Rumpf nach hinten unten, Hals vom Kopf zum Rumpf, Läufe abwärts, Kopf nach hinten
    d = np.stack([np.sign(p[:, 0]) * .10, np.full(len(p), -.85), np.full(len(p), -.42)], 1); d = mi(d, A(0, -.50, -.86), istH); d = mi(d, A(0, -.18, -.98), np.clip(lauf + sm(.50, .42, z), 0, 1)); d = mi(d, -E1 - .15 * E3, istK); d -= n * (d * n).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    return np.clip(c * (1 + .22 * r)[:, None], 0, 1), np.stack([np.maximum(lg, 0), nass, horn], 1), d
c1, a1, d1 = malen(p1, n1)
def ohrmalen(o):
    P, N, f, inn, uu, auf = o; u, v = uu[:, 0], np.abs(uu[:, 1]); c = mi(np.repeat(FLANK[None] * .85, len(P), 0), SCHWARZ * 2.2, np.clip(sm(.80, .97, v) * sm(.25, .6, u) + sm(.86, .98, u), 0, 1) * .85); ci = mi(np.repeat(BAUCH[None] * 1.15, len(P), 0), lin('#6d5048'), sm(.45, .05, v) * sm(.75, .25, u) * .55); ci = mi(ci, SCHWARZ * 2.5, np.clip(sm(.90, 1, v) * sm(.3, .6, u), 0, 1) * .8); c = np.where(inn[:, None] > .5, ci, c)
    lg = np.where(inn > .5, .006 * sm(1, .5, v) * sm(1, .7, u), .003); d = np.repeat(auf[None], len(P), 0); d = d - N * (d * N).sum(1, keepdims=True); return c, np.stack([lg, 0 * lg, 0 * lg], 1), d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)

# ==================== Knochen und Gewichte ====================
def J(n, x=0): return A(x, *G[n])
KN = {}      # name: (Kopf, Ende, Halbmesser der Haut darum, Weichheit)
KN['becken'] = (J('ruecken2'), A(0, -.350, .610), .082, .016); KN['lende'] = (J('ruecken1'), J('ruecken2'), .108, .018); KN['brust'] = (J('ruecken1'), A(0, .225, .570), .112, .018); KN['hals0'] = (J('hals0'), J('hals1'), .070, .016); KN['hals1'] = (J('hals1'), J('hals2'), .055, .013); KN['hals2'] = (J('hals2'), J('kopf'), .042, .011); KN['kopf'] = (J('kopf'), A(*kp(0, .185, 0)), .036, .008); KN['schwanz'] = (J('schwanz'), A(0, -.385, .610), .018, .008)
for s, S in ((1, 'R'), (-1, 'L')):
    KN['blatt' + S] = (J('widerrist', s * .055), J('bug', s * .070), .040, .014); KN['oberarm' + S] = (J('bug', s * .070), J('ellbogen', s * .063), .040, .010); KN['unterarm' + S] = (J('ellbogen', s * .063), J('karpus', s * .0545), .022, .006); KN['roehreV' + S] = (J('karpus', s * .0545), J('fesselV', s * .0515), .013, .0035); KN['hufV' + S] = (J('fesselV', s * .0515), A(s * .051, .210, .012), .014, .0030)
    KN['schenkel' + S] = (J('huefte', s * .060), J('knie', s * .069), .055, .014); KN['unterschenkel' + S] = (J('knie', s * .069), J('sprung', s * .0558), .025, .007); KN['roehreH' + S] = (J('sprung', s * .0558), J('fesselH', s * .052), .014, .0035); KN['hufH' + S] = (J('fesselH', s * .052), A(s * .0515, -.276, .012), .014, .0030); KN['ohr' + S] = (A(*kp(s * .033, .0, .036)), OHR[0 if s > 0 else 1][0][-7], .02, .004)
NAM = list(KN); KI = {n: i for i, n in enumerate(NAM)}
def gewichte(p, f, glatt=14):
    W = np.zeros((len(p), len(NAM)))
    for n, (a, b, r, w) in KN.items():
        if n.startswith('ohr'): continue
        d, _ = seg(p, a, b); v = np.exp(-np.maximum(d - r, -.35 * r) / w)
        if n[-1] in 'RL': v = v * sm(-.012, .006, p[:, 0] * (1 if n[-1] == 'R' else -1)) * (1 if n[:4] not in ('blat', 'sche') else 1)
        if n == 'schwanz': v = v * .5
        if n.startswith(('unterarm', 'roehre', 'huf', 'unterschenkel')): v = v * sm(.52, .47, p[:, 2])
        if n in ('brust', 'lende', 'becken'): v = v * sm(.36, .43, p[:, 2])
        if n == 'kopf': v = v * sm(-.03, .02, kpf(p)[:, 1])
        W[:, KI[n]] = v
    W /= W.sum(1, keepdims=True) + 1e-30; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.unique(np.sort(e, 1), axis=0); gr = np.bincount(e.ravel(), minlength=len(p)); weich = (sm(.30, .50, p[:, 2]) * .85 + .15) * (1 - .6 * sm(.02, .06, kpf(p)[:, 1]) * (p[:, 1] > .38))
    for _ in range(glatt): S = np.zeros_like(W); np.add.at(S, e[:, 0], W[e[:, 1]]); np.add.at(S, e[:, 1], W[e[:, 0]]); S /= np.maximum(gr, 1)[:, None]; W = W + (S - W) * weich[:, None] * .6
    return vier(W)
def vier(W): i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w[w < .004] = 0; return i, w / w.sum(1, keepdims=True)
i1, w1 = gewichte(p1, f1)
def ohrgew(o, s):
    u = o[4][:, 0]; k = sm(.03, .16, u); W = np.zeros((len(u), len(NAM))); W[:, KI['ohr' + s]] = k; W[:, KI['kopf']] = 1 - k; return vier(W)

# Pelz: gröberes Netz nur dort, wo das Fell lang ist (Rumpf, Hals, Keulen); src/reh_modell.js legt daraus mehrere Haarschichten übereinander
p2, f2 = klein(netz('roh2', P, faces), 15000 if not GROB else 8000); n2_, f2 = richten(p2, f2); c2, a2, d2 = malen(p2, n2_); i2, w2 = gewichte(p2, f2, 8); behalten = (a2[f2, 0] > .0045).any(1); f2 = f2[behalten]; nutz, inv = np.unique(f2, return_inverse=True); f2 = inv.reshape(-1, 3); p2, n2_, c2, a2, d2, i2, w2 = [q[nutz] for q in (p2, n2_, c2, a2, d2, i2, w2)]; sag('pelz', len(p2), len(f2))

# Augen: Kugel mit leichter Hornhaut
def auge(s, nu=14, nv=20):
    c = A(*kp(s * .0268, .0895, .0118)); r = .0150; P, N, f = [], [], []; a = A(s * .93, .30, .10); a /= np.linalg.norm(a); b = np.cross(a, A(0, 0, 1)); b /= np.linalg.norm(b); d = np.cross(b, a)
    for i in range(nu):
        for j in range(nv): t = math.pi * .62 * i / (nu - 1); q = 2 * math.pi * j / nv; n = a * math.cos(t) + (b * math.cos(q) + d * math.sin(q)) * math.sin(t); P.append(c + n * r); N.append(n)
    for i in range(nu - 1):
        for j in range(nv): k, l = i * nv + j, i * nv + (j + 1) % nv; f += [(k, l, l + nv), (k, l + nv, k + nv)]
    P, N, f = np.array(P), np.array(N), np.array(f); fn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); um = (fn * N[f].sum(1)).sum(1) < 0; f[um] = f[um][:, ::-1]; return P, N, f

# ==================== Ausgabe ====================
arm = bpy.data.armatures.new('knochen'); ao = bpy.data.objects.new('knochen', arm); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
for n in NAM: e = arm.edit_bones.new(n); e.head = KN[n][0].tolist(); e.tail = KN[n][1].tolist()
bpy.ops.object.mode_set(mode='OBJECT')
def fertig(name, teile):      # teile: Liste (P, N, F, Farbe, Werte, Kamm, (Knochen, Gewicht))
    o0 = 0; Ps, Ns, Fs, Cs, As, Ds, Is, Ws = [], [], [], [], [], [], [], []
    for P, N, f, c, a, d, (i, w) in teile: Ps.append(P); Ns.append(N); Fs.append(f + o0); Cs.append(c); As.append(a); Ds.append(d); Is.append(i); Ws.append(w); o0 += len(P)
    P, N, f, C, Aw, Dk, I, Wg = [np.concatenate(q) for q in (Ps, Ns, Fs, Cs, As, Ds, Is, Ws)]; o = netz(name, P, f.tolist()); m = o.data; m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.normals_split_custom_set_from_vertices(N.tolist())
    col = m.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); col.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(F).ravel()); m.color_attributes.active_color = col
    for nm, v in (('_KAMM', Dk), ('_FELL', Aw)): at = m.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', v.astype(F).ravel())
    for n in NAM: o.vertex_groups.new(name=n)
    for j in range(4):
        for v in np.nonzero(Wg[:, j] > 0)[0]: o.vertex_groups[int(I[v, j])].add([int(v)], float(Wg[v, j]), 'REPLACE')
    o.parent = ao; md = o.modifiers.new('k', 'ARMATURE'); md.object = ao; return o
fertig('fell', [(p1, n1, f1, c1, a1, d1, (i1, w1))] + [(o[0], o[1], o[2], *ohrmalen(o), ohrgew(o, s)) for o, s in zip(OHR, 'RL')]); fertig('pelz', [(p2, n2_, f2, c2, a2, d2, (i2, w2))])
au = [auge(1), auge(-1)]; fertig('auge', [(P, N, f, np.tile(SCHWARZ, (len(P), 1)), np.zeros((len(P), 3)), np.tile(A(0, 1, 0), (len(P), 1)), (np.tile([KI['kopf'], 0, 0, 0], (len(P), 1)), np.tile([1., 0, 0, 0], (len(P), 1)))) for P, N, f in au])
for n in ('roh', 'roh2'): bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
os.makedirs(ZIEL, exist_ok=True); out = os.path.join(ZIEL, 'reh.glb'); bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=False, export_texcoords=False, export_normals=True, export_tangents=False, export_materials='NONE', export_animations=False, export_skins=True, export_attributes=True, export_vertex_color='ACTIVE', export_all_influences=False); sag('reh.glb', round(os.path.getsize(out) / 1e6, 2), 'MB')
