"""Unbeschrifteter weißer Kastenwagen von der rechten Seite (Nase nach +X), die Schiebetür gleitet außen in ihrer Schiene nach hinten auf; innen schwaches warmes Licht und Kartons ohne Aufdruck.
Stellgrößen: tuer 0 zu → 1 ganz offen (die ersten 14 % heben die Tür aus der Karosserie, dann läuft sie nach hinten), innen 0 … 1 Licht im Laderaum (None = folgt der Tür), frage 0 … 1 Leuchten des Fragezeichens."""
from st_basis import *
from g_teile import _map, _rau, _bump, _mal, _misch, _bereich, _z
from mathutils.geometry import delaunay_2d_cdt
import bmesh
W2 = .965                                                       # halbe Breite
AX, ARZ, AR, RRAD = (-1.47, 1.70), .345, .425, .345             # Achsen, Achshöhe, Radhaus, Reifen
TX0, TX1, TZ0, TZ1 = -.26, .925, .425, 2.13                     # Schiebetür
WEG, RAUS = 1.215, .105                                         # Schiebeweg, Abstand der offenen Tür
SZ = 1.215                                                      # Laufschiene
def ecken(P, da=.02):
    """Vieleck [(x, z, Radius), …] mit runden Ecken, gleichmäßig unterteilt"""
    P = [np.array(p, float) for p in P]; n = len(P); O = []
    for i in range(n):
        a, b, c = P[i - 1][:2], P[i][:2], P[(i + 1) % n][:2]; r = P[i][2]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u, v = u / lu, v / lv; w = math.acos(cl(float(u @ v), -1, 1))
        if r < 1e-4 or abs(w - math.pi) < 1e-3: O.append(b); continue
        t = r / math.tan(w / 2); m = (u + v) / np.linalg.norm(u + v); z = b + m * r / math.sin(w / 2); p, q = b + u * t, b + v * t; a0 = math.atan2(*(p - z)[::-1]); d = (math.atan2(*(q - z)[::-1]) - a0 + math.pi) % TAU - math.pi; k = max(3, int(abs(d) * r / da) + 2); k = min(k, 24); O += [z + r * np.array([math.cos(a0 + d * j / k), math.sin(a0 + d * j / k)]) for j in range(k + 1)]
    return teilen(np.array(O), da)
def teilen(L, da, zu=True):
    O = []; n = len(L)
    for i in range(n if zu else n - 1):
        a, b = L[i], L[(i + 1) % n]; k = max(1, round(np.linalg.norm(b - a) / da)); O += [a + (b - a) * j / k for j in range(k)]
    if not zu: O.append(L[-1])
    O = np.array(O); d = np.linalg.norm(O - np.roll(O, 1, 0), axis=1); return O[d > .003]
def flaeche_(L): x, y = L[:, 0], L[:, 1]; return .5 * np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))
def normal(L):
    """nach außen"""
    t = np.roll(L, -1, 0) - np.roll(L, 1, 0); n = np.stack([t[:, 1], -t[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; return n * (1 if flaeche_(L) > 0 else -1)
def drin(L, P):
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool); a, b = L, np.roll(L, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b): c = (y0 > y) != (y1 > y); r ^= c & (x < (x1 - x0) * (y - y0) / ((y1 - y0) if abs(y1 - y0) > 1e-12 else 1e-12) + x0)
    return r
def ysei(P):
    """Seitenwand (sichtbare Seite, negativ = nach außen): oben leicht eingezogen, vorn und hinten im Grundriss gerundet, feine Sicke auf Höhe der Laufschiene"""
    x, z = np.asarray(P)[..., 0], np.asarray(P)[..., 1]; h = np.clip((z - 1.05) / 1.3, 0, 1); lo = np.clip((.95 - z) / .7, 0, 1); f = np.clip((x - 1.25) / 1.35, 0, 1); q = np.clip((-1.86 - x) / .55, 0, 1); si = .010 * np.exp(-((z - 1.06) / .035) ** 2) * (x < 2.0); return -W2 + .085 * h ** 1.7 + .025 * lo ** 2 + .13 * f ** 2.2 + .030 * q ** 2 + si
def flaechennormalen(me):
    """Eckpunktnormalen nach Fläche gewichten, damit schmale Splitterdreiecke am Rand keine Glanzpunkte erzeugen."""
    n = len(me.vertices); nl = len(me.loops); lv = np.zeros(nl, int); me.loops.foreach_get('vertex_index', lv); nf = len(me.polygons); fn = np.zeros(nf * 3); me.polygons.foreach_get('normal', fn); ar = np.zeros(nf); me.polygons.foreach_get('area', ar); lt = np.zeros(nf, int); me.polygons.foreach_get('loop_total', lt)
    N = np.zeros((n, 3)); np.add.at(N, lv, np.repeat(fn.reshape(-1, 3) * ar[:, None], lt, axis=0)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-20; me.normals_split_custom_set_from_vertices(N.tolist())
class Netz_:
    """sammelt Teilnetze mit Werkstoff je Fläche"""
    def __init__(s): s.V, s.F, s.I, s.n = [], [], [], 0
    def add(s, V, F, I): V = np.asarray(V, float); s.V.append(V); s.F += [tuple(int(i) + s.n for i in f) for f in F]; s.I += list(I) if hasattr(I, '__len__') else [I] * len(F); s.n += len(V)
    def ob(s, name, mats, naht=0., glatt=True):
        me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', s.I); me.polygons.foreach_set('use_smooth', [glatt] * len(s.F)); me.update()
        if naht: b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=naht); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); flaechennormalen(me)
        return link(bpy.data.objects.new(name, me))
def haut(N, aussen, loecher=(), linien=(), wahl=None, y=ysei, da=.035, dy=0., mi=0):
    """Blechfläche innerhalb von aussen ohne die loecher; linien = zusätzliche Kanten im Netz; wahl(P) liefert den Werkstoff je Flächenmitte"""
    V, E = [], []
    for L, zu in [(aussen, 1)] + [(l, 1) for l in loecher] + [(l, 0) for l in linien]: b = len(V); V += [tuple(p) for p in L]; n = len(L); E += [(b + i, b + (i + 1) % n) for i in range(n if zu else n - 1)]
    A = np.array(V); x0, z0 = A.min(0); x1, z1 = A.max(0); G = np.stack(np.meshgrid(np.arange(x0 + da / 2, x1, da), np.arange(z0 + da / 2, z1, da)), -1).reshape(-1, 2); G[:, 0] += (np.round((G[:, 1] - z0) / da) % 2) * da * .25; ok = drin(aussen, G)
    for l in loecher: ok &= ~drin(l, G)
    G = G[ok]; from scipy.spatial import cKDTree; G = G[cKDTree(A).query(G)[0] > da * .45]; R = delaunay_2d_cdt([Vector(p) for p in V] + [Vector(p) for p in G], E, [], 0, 1e-6); P = np.array([tuple(p) for p in R[0]]); F = np.array([f for f in R[2] if len(f) == 3]); C = P[F].mean(1); ok = drin(aussen, C)
    for l in loecher: ok &= ~drin(l, C)
    a = P[F]; u, v = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; ok |= (abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) < 4e-7) & (cKDTree(A).query(C)[0] < .03)     # hauchdünne Dreiecke auf geraden Rändern behalten, sonst blitzt ein Spalt auf
    F, C = F[ok], C[ok]; a = P[F]; u, v = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; s_ = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; F[s_ < 0] = F[s_ < 0][:, ::-1]; Y = y(P) + dy if callable(y) else np.full(len(P), y + dy); N.add(np.stack([P[:, 0], Y, P[:, 1]], 1), F, wahl(C) if wahl else mi)
def bord(N, L, tief, mi=0, innen=False, f=.005, y=ysei, dy=0.):
    """umgelegte Kante an einem Umriss: rollt auf f Metern nach hinten und läuft tief weiter; innen = Rand eines Lochs"""
    n = normal(L) * (-1 if innen else 1); R = [(f, 0.), (f * .55, f * .10), (f * .2, f * .4), (0, f), (0, tief)]; V = []
    for a, d in R: P = L - n * a; Y = (y(L - n * f) if callable(y) else np.full(len(L), y)) + dy + d; V.append(np.stack([P[:, 0], Y, P[:, 1]], 1))
    m = len(L); N.add(np.concatenate(V), [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for k in range(len(R) - 1) for i in range(m)], mi)
def innen_(L, f=.005): return L - normal(L) * f                 # Blechrand vor der Rolle (Außenumriss)
def aussen_(L, f=.005): return L + normal(L) * f                # dasselbe für ein Loch
def lack():
    def f(nt, b):
        L = nt.links; z = _z(nt)[2]; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0]); z = sp.outputs[2]; o = _map(nt, (1, 1, 1)); n = _rau(nt, _map(nt, (1.2, 1, 3.2)), 2.6, 6, .30, .70); fe = _rau(nt, o, 42, 4, .42, .72); kante = _bereich(nt, z, .92, .34, 0, 1); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L.new(kante, m.inputs[0]); L.new(_bereich(nt, n, 0, 1, .08, .55), m.inputs[1]); a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(fe, a.inputs[0]); L.new(_mul(nt, kante, .16), a.inputs[1]); L.new(m.outputs[0], a.inputs[2]); a.use_clamp = True
        L.new(_misch(nt, a.outputs[0], '#e6e9ea', '#7d7668'), b.inputs['Base Color']); L.new(_bereich(nt, a.outputs[0], 0, .7, .30, .70), b.inputs['Roughness']); L.new(_bereich(nt, a.outputs[0], 0, .6, .8, .05), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .05
    return G_('wagenlack', f)
def _mul(nt, a, k): m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = k; nt.links.new(a, m.inputs[0]); return m.outputs[0]
def umriss():
    """Seitenriss gegen den Uhrzeigersinn ab hinten unten: Punkte, Kantenradius der Rundung zur Seite und Abschnitt (0 unten/Radhaus, 1 vorn, 2 Frontscheibe, 3 Dach, 4 Heck)"""
    zu = .315; S = []
    for ax in AX: w = math.asin((ARZ - zu) / AR); S += [(ax + AR * math.cos(a), ARZ + AR * math.sin(a), 0) for a in np.linspace(math.pi + w, -w, 40)]
    P = [(-2.36, zu + .02, .05)] + S + [(2.50, zu, .09), (2.625, .62, .16), (2.575, .93, .16), (2.44, 1.135, .17), (2.04, 1.325, .30), (1.05, 2.335, .34), (-.7, 2.425, 5.), (-2.285, 2.345, .15), (-2.365, 1.15, 2.)]
    L = ecken(P, .022); sg = np.zeros(len(L), int); x, z = L[:, 0], L[:, 1]; arch = np.min([np.hypot(x - a, z - ARZ) for a in AX], 0) < AR + .012; unten = (z < zu + .03) | arch
    k = (z - 2.335) / (1.325 - 2.335); vorn = x > 1.05; sg[~unten & vorn] = 1; sg[~unten & vorn & (z < 2.215) & (z > 1.44)] = 2; sg[~unten & ~vorn] = 3; sg[~unten & (x < -2.06) & (z < 2.25)] = 4
    r = np.where(unten, .012, .105); r[(sg == 1)] = .125; r[(sg == 1) & (z < .55)] = .07; m = len(r); w = np.exp(-(np.arange(-12, 13) / 5.) ** 2); w /= w.sum(); r2 = np.convolve(np.concatenate([r, r, r]), w, 'same')[m:2 * m]; r2 = np.where(unten, np.minimum(r2, .03), r2); r2 = np.where(arch, .012, r2); return L, r2, sg
BOX = lambda x0, x1, z0, z1, r=.03: [(x0, z0, r), (x1, z0, r), (x1, z1, r), (x0, z1, r)]
def region(P, zonen):
    I = np.zeros(len(P), int)
    for k, L in zonen: I[drin(np.asarray(L), P)] = k
    return I

XM = .13
class Lieferwagen(Station):
    masse = (5.0, 2.6, 4.60); ziel = (0, 0, 2.30); WERTE = {'tuer': 0., 'frage': 0., 'innen': None}; dauer = 3.
    def an(s, *O):
        for o in O: o.parent = o.parent or s.mitte
        return O[0] if len(O) == 1 else O
    def bau(s):
        s.mitte = empty('wagen_mitte', (-XM, 0, 0)); s.mitte.parent = s.wurzel
        la, ku = lack(), G_('wagen_kunst', lambda nt, b: (nt.links.new(_misch(nt, _rau(nt, _map(nt, (1, 1, 2)), 5, 5, .4, .75), '#24262a', '#4b4741'), b.inputs['Base Color']), b.inputs['Roughness'].__setattr__('default_value', .62))); sw = M('wagen_schwarz', '#08090a', .7); gl = matt_glas(M('wagen_glas', '#0a0f14', .05, coat=.6)); gu = M('wagen_gummi', '#101113', .7); alu = M('wagen_alu', '#b4b9bd', .32, metal=1.)
        kl = G_('wagen_klar', lambda nt, b: (nt.links.new(_misch(nt, _rau(nt, _map(nt, (26, 1, 6)), 1., 1, .42, .58), '#c3ccd2', '#9aa5ad'), b.inputs['Base Color']), b.inputs['Roughness'].__setattr__('default_value', .12), b.inputs['Coat Weight'].__setattr__('default_value', 1.), b.inputs['Metallic'].__setattr__('default_value', .6))); ro = M('wagen_rot', '#8c0a10', .15, coat=1.); og = M('wagen_orange', '#c25a08', .2, coat=1.); MATS = [la, ku, gl, kl, ro, gu, sw]
        L, r, sg = umriss(); n = normal(L); S0 = L - n * r[:, None]
        # Zonen auf der Seitenwand (Streifen, Leuchten, Stoßfänger)
        lv = ecken([(2.13, 1.005, .02), (2.335, .885, .04), (2.70, .870, .02), (2.70, 1.045, .02), (2.42, 1.085, .02)], .015); lh = ecken([(-2.50, 1.02, .01), (-2.235, 1.02, .02), (-2.235, 1.72, .03), (-2.50, 1.72, .01)], .015); sv = ecken([(2.10, .2, .0), (2.8, .2, 0), (2.8, .660, 0), (2.17, .660, .06), (2.10, .60, .03)], .02); sh = ecken([(-2.8, .2, 0), (-1.87, .2, 0), (-1.87, .58, .03), (-1.94, .640, .06), (-2.8, .640, 0)], .02); st_ = [ecken(BOX(a, b, .665, .755, .012), .02) for a, b in ((-.985, 1.215), (-2.8, -1.955))]; sw_ = ecken(BOX(-3, 3, .2, .392, 0), .03); Z = [(1, sw_)] + [(1, q) for q in st_] + [(1, sv), (1, sh), (3, lv), (4, lh)]; wahl = lambda P: region(P, Z)
        def linien(a, loch=()):
            """Zonenränder, soweit sie auf dem Blech liegen (sonst zackt die Farbkante)"""
            O = []
            for _, q in Z:
                ok = drin(a, q)
                for l in loch: ok &= ~drin(l, q)
                from scipy.spatial import cKDTree; ok &= cKDTree(np.concatenate([a, *loch])).query(q)[0] > .004; i = 0; m = len(q)
                if ok.all(): O.append(np.concatenate([q, q[:1]])); continue
                q, ok = np.roll(q, -int(np.argmin(ok)), 0), np.roll(ok, -int(np.argmin(ok)))
                while i < m:
                    j = i
                    while j < m and ok[j]: j += 1
                    if j - i > 1: O.append(q[i:j])
                    i = j + 1
            return O
        T = ecken(BOX(TX0, TX1, TZ0, TZ1, .085)); g = .0045                                   # Öffnung der Schiebetür
        bo = [(AX[1] + .485 * math.cos(a), ARZ + .485 * math.sin(a), 0) for a in np.linspace(math.radians(171), math.radians(60), 26)]; K = ecken([(.960, TZ0, .05), (bo[0][0], TZ0, .0)] + bo + [(1.955, .93, .05), (1.870, 1.275, .06), (1.090, 2.066, .09), (.960, 2.095, .06)]); KF = ecken([(1.035, 1.330, .045), (1.715, 1.330, .055), (1.112, 1.942, .06), (1.035, 1.965, .045)])
        TK = ecken(BOX(-2.03, -1.85, 1.40, 1.58, .025), .012); SR = ecken(BOX(-1.63, TX0 - .012, SZ - .024, SZ + .024, .012), .012); LO = [T, K, TK, SR]
        N = Netz_(); lo = [aussen_(q) for q in LO]; haut(N, S0, lo, linien(S0, lo), wahl); k = 9; m = len(L)
        # Rundung zur Seite, Dach, Front, Heck und Unterboden als ein Band bis zur anderen Seite
        def lagen(sei):
            O = []
            for j in range(k + 1): a = math.pi / 2 * j / k; P = L - n * (r * (1 - math.sin(a)))[:, None]; O.append(np.stack([P[:, 0], sei * -(ysei(S0) + r * (1 - math.cos(a))), P[:, 1]], 1))
            return O
        A, B = lagen(-1), lagen(1)[::-1]; A = [np.stack([q[:, 0], -abs(q[:, 1]), q[:, 2]], 1) for q in A]; B = [np.stack([q[:, 0], abs(q[:, 1]), q[:, 2]], 1) for q in B]; ny = 16; Q = A + [A[-1] + (B[0] - A[-1]) * i / ny for i in range(1, ny)] + B; Q = [q.copy() for q in Q]
        for q in Q: q[:, 0] += np.where(L[:, 0] > 1.9, .06, 0) * np.clip(1 - (q[:, 1] / W2) ** 2, 0, 1) * np.clip((L[:, 0] - 1.9) / .5, 0, 1)
        F, I = [], []
        for j in range(len(Q) - 1):
            C = (Q[j] + np.roll(Q[j], -1, 0) + Q[j + 1] + np.roll(Q[j + 1], -1, 0)) / 4; w = region(C[:, [0, 2]], Z); sy = abs(C[:, 1]); sg2 = np.minimum(sg, np.roll(sg, -1)) if 0 else sg; w[(w >= 3) & (sy < W2 - .36)] = 0; w[(sg2 == 2) & (sy < W2 - .15)] = 2; w[(sg2 == 0) & (sy < W2 - .02)] = 6; w[(sg2 == 4) & (C[:, 2] > 1.45) & (C[:, 2] < 2.05) & (sy < .62) & (sy > .05)] = 2
            F += [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)]; I += list(w)
        N.add(np.concatenate(Q), F, I); s.an(N.ob('karosserie', MATS, 2e-5)); N = Netz_(); haut(N, S0, (), linien(S0), wahl); o = s.an(N.ob('karosserie_hinten', MATS)); o.scale = (1, -1, 1)
        # Kanten der Öffnungen, Fahrertür, Tankklappe, Schiene
        N = Netz_(); bord(N, T, .075, 0, True); [bord(N, q, .032, 0, True) for q in (K, TK)]; bord(N, SR, .034, 5, True, .003); kt, tk = K - normal(K) * g, TK - normal(TK) * g; bord(N, kt, .03); bord(N, tk, .03); kf = aussen_(KF); haut(N, innen_(kt), [kf], linien(innen_(kt), [kf]), wahl); haut(N, innen_(tk)); bord(N, KF, .014, 5, True, .006); haut(N, K, mi=6, dy=.032, da=.08); haut(N, TK, mi=6, dy=.032, da=.08); haut(N, KF, mi=2, dy=.0125, da=.06); haut(N, SR, mi=6, dy=.034, da=.05); s.an(N.ob('kanten', MATS))
        # Schiebetür (Ursprung = geschlossene Lage)
        d = s.tuer_ = s.an(empty('schiebetuer')); N = Netz_(); tt = T - normal(T) * g; bord(N, tt, .046); a = innen_(tt); f1, f2 = ecken(BOX(TX0 + .13, TX1 - .13, 1.33, 2.00, .07), .02), ecken(BOX(TX0 + .148, TX1 - .148, 1.348, 1.982, .055), .02)
        f2_ = aussen_(f2, .003)
        def ytuer(P): y_ = ysei(P); i2 = drin(f2_, np.asarray(P)); return y_ + np.where(i2, .009, 0)
        haut(N, a, (), linien(a) + [np.concatenate([f1, f1[:1]]), np.concatenate([f2, f2[:1]])], wahl, y=ytuer); haut(N, tt, mi=0, dy=.046, da=.1); parent(N.ob('tuerblatt', MATS), d)
        def griff(b, x, z, sei=1):
            y = float(ysei(np.array([x, z]))); b.box((.205, .012, .062), (x, y - .003, z), ku, .010); b.zug([(x - .078, y - .004, z), (x - .066, y - .030, z), (x - .03, y - .036, z), (x + .03, y - .036, z), (x + .066, y - .030, z), (x + .078, y - .004, z)], .011, ku, 12)
        b = Bau('tuergriff'); griff(b, TX1 - .17, 1.155); b.box((.07, .11, .030), (TX0 + .055, -W2 + .062, SZ), alu, .004); b.zyl((TX0 + .045, -W2 + .135, SZ - .014), (TX0 + .045, -W2 + .135, SZ + .014), .017, gu, 16); parent(b.fertig(), d) if 0 else None
        b = Bau('tuergriff'); griff(b, TX1 - .17, 1.155); parent(b.fertig(), d)
        # Anbauteile
        b = Bau('anbau'); griff(b, 1.085, 1.155); xs = lambda x, z: float(ysei(np.array([x, z])))
        b.box((1.38, .010, .012), (-.93, xs(-1, SZ) + .026, SZ), alu, .002); b.box((.075, .016, .034), (2.105, xs(2.10, .84) - .002, .845), og, .006); b.box((.075, .010, .026), (-2.06, xs(-2.06, .71) - .003, .71), og, .004)
        y = -W2 + .035; b.box((.125, .175, .285), (1.775, y - .150, 1.475), ku, .045); b.box((.06, .10, .05), (1.80, y - .030, 1.390), ku, .015); b.box((.006, .145, .24), (1.7105, y - .150, 1.475), M('wagen_spiegel', '#9fb0ba', .03, metal=1.), .002)
        b.zyl((.85, 0, 2.36), (.62, 0, 2.62), .004, gu, 8, .0025); b.box((.03, .50, .11), (2.675, 0, .52), M('wagen_kzfeld', '#e8e8e4', .4), .004); b.box((.022, .52, .125), (2.668, 0, .52), sw, .004); b.box((.022, .52, .12), (-2.372, 0, .80), sw, .004); b.box((.03, .50, .105), (-2.375, 0, .80), M('wagen_kzfeld', '#e8e8e4', .4), .004)
        [b.box((.02, .9 - i * .02, .016), (2.655 - .008 * i, 0, .74 + .035 * i), sw, .004) for i in range(4)]; b.zyl((-2.21, .5, .30), (-2.40, .5, .285), .032, alu, 16); s.an(b.fertig())
        # Laderaum: Verkleidung, Boden, Licht, Kartons
        N = Netz_(); io = T; X0, X1, Z0, Z1, YV, YH = -2.14, .955, TZ0 - .02, 2.20, -W2 + .165, .84; wand_ = np.array([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], float); haut(N, teilen(wand_, .1), [io], y=YV, da=.12); m = len(io); y_ = ysei(aussen_(io)) + .075; N.add(np.concatenate([np.stack([io[:, 0], y_, io[:, 1]], 1), np.stack([io[:, 0], np.full(m, YV), io[:, 1]], 1)]), [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], 1); s.an(N.ob('verkleidung', [M('wagen_innen', '#8f9290', .6), gu]))
        b = Bau('laderaum'); wi = M('wagen_innen', '#8f9290', .6); ho = G_('wagen_sperrholz', lambda nt, b_: (nt.links.new(_misch(nt, _rau(nt, _map(nt, (1.2, 14, 14)), 1.5, 5, .3, .7), '#8f6b43', '#6b4c2c'), b_.inputs['Base Color']), b_.inputs['Roughness'].__setattr__('default_value', .55)))
        zf = .505; b.box((X1 - X0, YH - YV, .05), ((X0 + X1) / 2, (YV + YH) / 2, zf - .025), ho); b.box((X1 - X0, .02, Z1 - Z0), ((X0 + X1) / 2, YH, (Z0 + Z1) / 2), wi); b.box((X1 - X0, .015, .95), ((X0 + X1) / 2, YH - .02, zf + .49), ho, .003); b.box((X1 - X0, YH - YV, .02), ((X0 + X1) / 2, (YV + YH) / 2, Z1), wi); [b.box((.02, YH - YV, Z1 - Z0), (x, (YV + YH) / 2, (Z0 + Z1) / 2), wi) for x in (X0, X1)]
        [b.box((.05, .03, Z1 - zf - .02), (x, YH - .025, (Z1 + zf) / 2), wi, .008) for x in (-1.6, -.95, -.3, .4)]; b.box((TX1 - TX0 - .06, .085, .014), ((TX0 + TX1) / 2, YV - .035, zf - .004), alu, .003); b.box((TX1 - TX0 - .06, .05, .025), ((TX0 + TX1) / 2, YV + .02, 2.10), alu, .004); s.an(b.fertig())
        s.an(s.kartons(zf, YV)); li = s.lampe('AREA', (.33, YV + .035, Z1 - .07), (.33, YV + .30, .5), 15, (1., .68, .38), .60)[1]; li.size_y = .07; li2 = s.lampe('AREA', (.33, .05, Z1 - .04), (.33, .2, .5), 7, (1., .66, .36), .6)[1]; s.licht_innen = [li, li2]; [(setattr(o_, 'visible_camera', False), setattr(o_, 'visible_glossy', False)) for o_ in bpy.data.objects if o_.type == 'LIGHT' and o_.parent == s.mitte]
        # Räder, Unterboden
        rn = s.rad()
        for ax in AX:
            for q in (-1, 1): o = s.an(link(bpy.data.objects.new('rad', rn))); o.location = (ax, q * (W2 - .045), ARZ); o.rotation_euler = (0, .4 * ax, 0 if q < 0 else math.pi)
        b = Bau('unterboden'); b.box((2.2, 1.5, .14), (.115, 0, .34), sw, .03); [b.zyl((ax, -.8, ARZ), (ax, .8, ARZ), .05, sw, 12) for ax in AX]; b.box((.9, .5, .16), (.1, .4, .27), sw, .04); s.an(b.fertig())
        s.zeichen(); s.mov = [d]; s.vals = [(l_, 'energy') for l_ in s.licht_innen] + [(s.glut[0], 'default_value'), (s.glut[1], 'energy')]; s.e0 = [[l_.energy for l_ in s.licht_innen], s.glut[1].energy]
    def rad(s):
        b = Bau('rad'); gu = G_('wagen_reifen', lambda nt, b_: (nt.links.new(_misch(nt, _rau(nt, _map(nt, (1, 1, 1)), 9, 5, .40, .75), '#17181a', '#3a3732'), b_.inputs['Base Color']), b_.inputs['Roughness'].__setattr__('default_value', .82))); st = G_('wagen_felge', lambda nt, b_: (b_.inputs['Metallic'].__setattr__('default_value', .85), nt.links.new(_misch(nt, _rau(nt, _map(nt, (1, 1, 1)), 7, 5, .42, .75), '#b7bcc0', '#6d6a63'), b_.inputs['Base Color']), b_.inputs['Roughness'].__setattr__('default_value', .36))); sw = M('wagen_schwarz', '#08090a', .7); R = RRAD
        # Drehachse Y, Außenseite nach −Y (t nach außen)
        P = [(.205, .100), (.215, .112), (.235, .117), (.262, .1195), (.264, .1165), (.268, .1165), (.270, .120), (.300, .117), (.320, .108), (.334, .096), (R - .004, .083)]
        for g_ in (.060, .022, -.022, -.060): P += [(R, g_ + .006), (R - .010, g_ + .004), (R - .010, g_ - .004), (R, g_ - .006)]
        P += [(R - .004, -.083), (.320, -.108), (.262, -.118), (.205, -.100)]; b.dreh(P, (0, 0, 0), gu, 72, (0, -1, 0))
        b.dreh([(.216, .098), (.218, .108), (.210, .111), (.204, .104), (.198, .060), (.190, .052), (.172, .060), (.120, .083), (.098, .086), (.092, .078), (.070, .074), (.062, .080), (.060, .098), (.050, .104), (0, .105)], (0, 0, 0), st, 72, (0, -1, 0)); b.dreh([(.205, .09), (.205, -.10)], (0, 0, 0), sw, 48, (0, -1, 0))
        for i in range(10):          # Lüftungslöcher auf dem Kegel der Schüssel
            a = i * TAU / 10; c = np.array([.146 * math.cos(a), -.0716, .146 * math.sin(a)]); n = Vector((-.40 * -math.cos(a) * 1., -1, -.40 * -math.sin(a) * 1.)).normalized(); b.dreh([(.0170, -.001), (.0165, .0012), (.0140, .0016), (.0135, .0004), (0, .0004)], tuple(c + np.array(n) * .001), sw, 20, tuple(n))
        for i in range(5): a = i * TAU / 5 + .3; b.dreh([(.0095, 0), (.0095, .012), (.007, .015), (0, .015)], (.081 * math.cos(a), -.074, .081 * math.sin(a)), M('wagen_alu', '#b4b9bd', .32, metal=1.), 6, (0, -1, 0), False)
        return b.netz()
    def kartons(s, zf, yv):
        """Stapel hinter der Öffnung, Reihen bündig zueinander versetzt, mit Klebeband und Deckelfuge; nichts ist bedruckt"""
        r = np.random.default_rng(14); b = Bau('kartons'); P = [pappe_mat(f'wagen_pappe{i}', c) for i, c in enumerate(('#a67a4e', '#96693f', '#b38658'))]; kb = M('wagen_band', '#c9a56b', .22, coat=.6); fu = M('wagen_fuge', '#4d3118', .9)
        def karton(x, y, z, B_, T_, H, dr):
            X0 = b.X; b.X = lage((x, y, z), (0, 0, dr)); p = P[int(r.integers(3))]; b.box((B_, T_, H), (0, 0, H / 2), p, .006); b.box((B_ * .985, .0025, .0025), (0, -T_ / 2, H - .010), fu); b.box((.052, .0016, .095), (0, -T_ / 2 - .0004, H - .050), kb); b.box((.052, T_ * .985, .0016), (0, 0, H + .0004), kb); b.box((.052, .0016, .07), (0, -T_ / 2 - .0004, .036), kb); b.X = X0
        for sp, (x, B_, HH) in enumerate(((-.062, .385, (.36, .30, .34)), (.332, .385, (.42, .36, .40)), (.726, .385, (.36, .34, .30)))):
            z = zf + .001
            for h in HH: karton(x + r.uniform(-.004, .004), yv + .085 + .20 + (.0 if sp == 1 else .025) + r.uniform(0, .02), z, B_ - .012, .40, h, r.uniform(-.022, .022)); z += h + .002
        for x in (-.62, -1.05, -1.48, -1.90, -.06, .35, .76):
            z = zf + .001
            for h in (.42, .40, .38): karton(x, .45, z, .39, .46, h, r.uniform(-.02, .02)); z += h + .002
        return b.fertig()
    def zeichen(s):
        """Fragezeichen als Leuchtbuchstabe: Zarge aus dunklem Messing, davor die satinierte Leuchtfläche"""
        za = M('wagen_zarge', '#6b4a14', .34, metal=.9); m = bpy.data.materials.new('wagen_frage'); nt, b = nodes(m); L = nt.links; b.inputs['Base Color'].default_value = srgb('#8f6c1a'); b.inputs['Roughness'].default_value = .30; b.inputs['Coat Weight'].default_value = .4; w = nt.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; e = nt.nodes.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; L.new(_bereich(nt, w.outputs[1], 0, .9, 1.12, .42), e.inputs[0]); e.inputs[1].default_value = 0.; b.inputs['Emission Color'].default_value = srgb('#ffc800'); L.new(e.outputs[0], b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'
        gr = 2.62; k = s.fz = s.an(empty('frage', (XM, -.15, 3.61))); a = parent(text3d('?', gr, za, .17, .018), k); f = parent(text3d('?', gr, m, .004, .022), k); bpy.context.view_layer.update(); X = [Vector(c) for c in a.bound_box]; mx = (min(c.x for c in X) + max(c.x for c in X)) / 2; my = (min(c.y for c in X) + max(c.y for c in X)) / 2
        for o, y in ((a, 0), (f, -.182)): o.location = (-mx, y, -my)
        s.f_h = (max(c.y for c in X) - min(c.y for c in X)); l = s.lampe('AREA', (XM, -.15, 2.58), (XM, -.15, 0), 34, (1., .66, .22), .7); l[0].visible_camera = l[0].visible_glossy = False; s.glut = (e.inputs[1], l[1])
    def stell(s, tuer, frage, innen):
        a, k = s5(0, .16, tuer), cl((tuer - .10) / .90); s.tuer_.location = (-WEG * k, -RAUS * a, 0); i = ss(.0, .35, tuer) if innen is None else innen
        if hasattr(s, 'e0'): 
            for l_, e_ in zip(s.licht_innen, s.e0[0]): l_.energy = e_ * i
            s.glut[1].energy = s.e0[1] * frage
        s.glut[0].default_value = .015 + .56 * frage
    def probe(s, t):
        """anfahren, gleiten, am Anschlag kurz nachfedern"""
        k = cl((t - .85) / 1.12); u = k * k * (3 - 2 * k) if k < 1 else 1; u = .55 * u + .45 * s5(0, 1, k); f = t - 1.97; u -= .016 * math.sin(f * 17) * math.exp(-f * 7) if f > 0 else 0; return {'tuer': u, 'frage': s5(1.15, 2.25, t)}
