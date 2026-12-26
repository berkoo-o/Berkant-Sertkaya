# Flugplatz für „32 Fahnen“, Fassung 2: Transportflugzeug, Hubschrauber, Halle, Turm, Tankwagen → modelle/transporter.glb, heli.glb, platz.glb
# und die Blechtextur modelle/transporter_blech_n.png / _m.png. Aufruf: python flieger.py [blech] [transporter] [heli] [platz]
# 1 Einheit = 1 m, z oben, Nase nach −y (zum Betrachter), linke Seite des Flugzeugs = +x. Räder auf z = 0.
# Jede Ecke bekommt Farbe (mit gebackener Umgebungsverschattung) und zwei Zahlen: Stoff „haut“ = Lage im Blechmuster, „teile“ = (Rauheit, Metall), „bild“ = Lage im Schildatlas.
import bpy, bmesh, math, json, struct, sys, time, os, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
ZIEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'modelle'); TAU = 2 * math.pi; KACHEL = 6.4
lin = lambda h: [((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
lerp = lambda a, b, t: a + (b - a) * t

# ---------- Stoffe: Name → (Material im Film, Farbe, Rauheit, Metall) ----------
STOFF = {'haut': ('haut', '#7b8287', .5, 0), 'haut2': ('haut', '#6b7277', .5, 0), 'radom': ('haut', '#6e757a', .5, 0), 'dunkelgrau': ('teile', '#3a3f44', .55, 0), 'schwarz': ('teile', '#0b0c0e', .7, 0), 'schacht': ('teile', '#b9beba', .6, 0), 'schachtdunkel': ('teile', '#23272a', .7, 0),
 'glas': ('teile', '#06090c', .06, 0), 'rahmen': ('teile', '#2c3135', .5, 0), 'gummi': ('teile', '#141517', .82, 0), 'gummi2': ('teile', '#1d1e20', .75, 0), 'felge': ('teile', '#9ea3a6', .42, .5), 'stahl': ('teile', '#aeb4b9', .28, .9), 'chrom': ('teile', '#dfe3e6', .12, 1), 'weiss': ('teile', '#c9cecf', .45, 0), 'lippe': ('teile', '#c3c8cc', .26, .92),
 'heiss': ('teile', '#5d564e', .42, .85), 'russ': ('teile', '#1a1918', .75, .2), 'schaufel': ('teile', '#4a5057', .32, .75), 'spinner': ('teile', '#2a2e33', .4, .2), 'fuge': ('teile', '#33383c', .7, 0), 'fuge2': ('teile', '#4b5257', .65, 0), 'antirefl': ('teile', '#2f353a', .85, 0), 'innen': ('teile', '#6d7674', .6, 0), 'boden': ('teile', '#3c4144', .6, .2), 'gelb': ('teile', '#e0a412', .5, 0), 'rot': ('teile', '#b3261c', .45, 0), 'gurt': ('teile', '#54483a', .85, 0),
 'oliv': ('haut', '#666a63', .5, 0), 'oliv2': ('haut', '#4e524b', .5, 0), 'olivteil': ('teile', '#4d5148', .6, 0), 'bild': ('bild', '#ffffff', .55, 0), 'blatt': ('teile', '#1c1f20', .55, 0), 'blattspitze': ('teile', '#c9a21c', .5, 0),
 'beton': ('teile', '#a8a49b', .8, 0), 'beton2': ('teile', '#8b8881', .85, 0), 'blech': ('wand', '#8f999e', .5, .2), 'blech2': ('wand', '#6c777e', .5, .2), 'dach': ('wand', '#5d676d', .5, .3), 'innenwand': ('wand', '#b9b6ab', .7, 0), 'traeger': ('teile', '#9aa0a2', .5, .3), 'estrich': ('teile', '#8d8c88', .28, 0), 'holz': ('teile', '#a07a4e', .8, 0), 'plane': ('teile', '#4d5645', .85, 0), 'sand': ('teile', '#9a8e74', .6, 0), 'fenster': ('teile', '#0a1016', .05, 0), 'orange': ('teile', '#d9541e', .55, 0), 'kabel': ('teile', '#202326', .6, 0), 'blau': ('teile', '#2d4f74', .5, 0), 'lampe': ('teile', '#fff1d0', .4, 0)}

# ---------- Netze ----------
def mt(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def netz(V, F, m='haut', mi=None, uv=None):
    me = bpy.data.meshes.new('n'); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); [me.materials.append(mt(x)) for x in ([m] if isinstance(m, str) else m)]
    if mi is not None: me.polygons.foreach_set('material_index', mi)
    if uv is not None: u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    o = bpy.data.objects.new('n', me); bpy.context.scene.collection.objects.link(o); return o
def richten(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def loft(R, m='haut', kappe=(True, True), uv=None, mi=None, zu=True):
    """Ringe gleicher Punktzahl → Haut; uv(p, k, i) → Meter im Blechmuster, sonst: u = y, v = Bogenlänge auf dem größten Ring"""
    n = len(R[0]); R_ = [np.asarray(r, float) for r in R]; V = np.concatenate(R_); F = []; UV = []; MI = []
    if uv is None:
        gr = max(R_, key=lambda r: np.ptp(r[:, 0]) + np.ptp(r[:, 2])); s = np.linalg.norm(np.roll(gr, -1, 0) - gr, axis=1); L = s.sum(); L2 = max(1, round(L / KACHEL)) * KACHEL; cum = np.concatenate([[0], np.cumsum(s)]) / L * L2; uv = lambda p, k, i: (p[1], cum[i])
    for k in range(len(R) - 1):
        for i in range(n if zu else n - 1):
            j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); UV += [uv(R_[k][i], k, i), uv(R_[k][j], k, i + 1), uv(R_[k + 1][j], k + 1, i + 1), uv(R_[k + 1][i], k + 1, i)]; MI.append(mi(k, i) if mi else 0)
    for q, (an, k) in enumerate(zip(kappe, (0, len(R) - 1))):
        if an: f = list(range(k * n, k * n + n)); f = f[::-1] if not q else f; F.append(tuple(f)); UV += [(V[a][1] + V[a][2] * .3, V[a][0]) for a in f]; MI.append(MI[0] if not q else MI[-1])
    return richten(netz(V, F, m, MI, np.asarray(UV) / KACHEL))
def rahmen_(d):
    d = Vector(d).normalized(); a = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0)); u = a.cross(d).normalized(); return u, d.cross(u), d
def dreh(profil, ort=(0, 0, 0), achse=(0, 1, 0), n=24, m='teile', mi=None, von=0., folge=0):
    """Drehkörper: profil = [(Radius, Weg entlang der Achse)], Radius 0 schließt. folge = 1: Außenseite liegt bei wachsendem Weg außen, −1: innen (offene Schalen); 0 = selbst ausrichten"""
    u, w, d = rahmen_(achse); O = Vector(ort); V = []; F = []; MI = []; UV = []; ix = []
    for r, t in profil:
        if r <= 1e-6: ix.append([len(V)] * n); V.append(O + d * t)
        else: ix.append(list(range(len(V), len(V) + n))); V += [O + d * t + (u * math.cos(von + TAU * i / n) + w * math.sin(von + TAU * i / n)) * r for i in range(n)]
    rm = max(r for r, _ in profil); um = max(1, round(TAU * rm / KACHEL * 2)) * KACHEL / 2
    for k in range(len(profil) - 1):
        for i in range(n):
            j = (i + 1) % n; f = [ix[k][i], ix[k][j], ix[k + 1][j], ix[k + 1][i]]; q = [(profil[k][1], um * i / n), (profil[k][1], um * (i + 1) / n), (profil[k + 1][1], um * (i + 1) / n), (profil[k + 1][1], um * i / n)]; g = []; h = []
            for a, b in zip(f, q):
                if a not in g: g.append(a); h.append(b)
            if len(g) > 2: F.append(g); UV += h; MI.append(mi[k] if mi else 0)
    o = netz(V, F, m, MI, np.asarray(UV) / KACHEL)
    if folge < 0: o.data.flip_normals()
    return o if folge else richten(o)
ZF = 1.   # Anteil der Ecken an dünnen Zylindern, senkt die Dreieckszahl des großen Flugzeugs
def zyl(p0, p1, r0, r1=None, n=14, m='stahl', fase=0.):
    n = max(3, round(n * ZF))
    p0, p1 = Vector(p0), Vector(p1); l = (p1 - p0).length; r1 = r0 if r1 is None else r1; f = min(fase, l * .4, r0 * .6, r1 * .6)
    return dreh([(0, 0), (r0 - f, 0), (r0, f), (r1, l - f), (r1 - f, l), (0, l)] if f else [(0, 0), (r0, 0), (r1, l), (0, l)], p0, p1 - p0, n, m)
def kiste(b, t, h, ort, m='teile', fase=.02, seg=1, rot=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(b, t, h), verts=bm.verts)
    if fase: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(fase, min(b, t, h) * .45), segments=seg, affect='EDGES', profile=.5)
    M = Matrix.Translation(ort) @ (rot if rot is not None else Matrix()); bm.transform(M); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); me.materials.append(mt(m)); o = bpy.data.objects.new('k', me); bpy.context.scene.collection.objects.link(o); return o
rx, ry, rz = (lambda a, x=x: Matrix.Rotation(math.radians(a), 4, x) for x in 'XYZ')
def rohr(P, r, n=8, m='kabel', kappe=True):
    P = [Vector(p) for p in P]; T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]; u, w, _ = rahmen_(T[0]); R = []
    for p, t in zip(P, T): u = (u - t * u.dot(t)).normalized(); w = t.cross(u); R.append([p + (u * math.cos(TAU * i / n) + w * math.sin(TAU * i / n)) * r for i in range(n)])
    return loft(R, m, (kappe, kappe))
def bogen(P, je=6):
    """glatte Linie durch die Punkte (Catmull-Rom)"""
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for k in range(1, len(Q) - 2):
        a, b, c, d = Q[k - 1:k + 3]
        for i in range(je): t = i / je; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [P[-1]]
def prisma(poly, a0, a1, achse='z', m='schacht'):
    f = {'z': lambda p, a: (p[0], p[1], a), 'x': lambda p, a: (a, p[0], p[1]), 'y': lambda p, a: (p[0], a, p[1])}[achse]; n = len(poly)
    return richten(netz([f(p, a0) for p in poly] + [f(p, a1) for p in poly], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m))
def weg(o, *C):
    """zieht Körper ab; die Schnittflächen bekommen den Stoff des abgezogenen Körpers"""
    for c in C:
        b = o.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; b.object = c; b.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; [bpy.data.objects.remove(c) for c in C]; return o
def baum(*O):
    V, F = [], []
    for o in O: n = len(V); M = o.matrix_world; V += [M @ v.co for v in o.data.vertices]; F += [tuple(i + n for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V, F)

# ---------- Auflagen: Flächen und Bänder, die sich an eine Haut legen ----------
SEITE = {'+x': lambda q=0: (Vector((60, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0))), '-x': lambda q=0: (Vector((-60, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))), 'v': lambda q=0: (Vector((0, -60, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))), 'h': lambda q=0: (Vector((0, 60, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))),
         'o': lambda q=0: (Vector((0, 0, 60)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, -1))), 'u': lambda q=0: (Vector((0, 0, -60)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))}   # von +x, −x, vorn, hinten, oben, unten
def wurf(T, s, a, b, ab):
    O, U, W, D = SEITE[s]() if isinstance(s, str) else s; p = O + U * a + W * b; h = T.ray_cast(p, D)
    if h[0] is None:
        h = T.find_nearest(p + D * 58)
    n = h[1] if h[1].dot(D) < 0 else -h[1]; return h[0] + n * ab
def rr(cx, cy, b, h, r=.05, n=4):
    r = min(r, b / 2, h / 2); return [(cx + sx * (b / 2 - r) + r * math.cos(a0 + math.pi / 2 * i / n), cy + sy * (h / 2 - r) + r * math.sin(a0 + math.pi / 2 * i / n)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for i in range(n + 1)]
def runde(P, r=.06, n=4):
    """Vieleck mit runden Ecken"""
    o = []; P = [Vector(p) for p in P]
    for i, p in enumerate(P):
        a, c = P[i - 1], P[(i + 1) % len(P)]; u, v = (a - p), (c - p); q = min(r, u.length * .45, v.length * .45); A, C = p + u.normalized() * q, p + v.normalized() * q; o += [tuple(A * (1 - t) ** 2 + p * 2 * t * (1 - t) + C * t * t) for t in (k / n for k in range(n + 1))]
    return o
def auflage(T, s, poly, m, ab=.006, res=.3, uv=None):
    bm = bmesh.new(); bm.faces.new([bm.verts.new((a, b, 0)) for a, b in poly]); A = np.array(poly)
    for ax in (0, 1):
        a, b = A[:, ax].min(), A[:, ax].max(); k = max(1, math.ceil((b - a) / res))
        for i in range(1, k): c = [0, 0, 0]; c[ax] = a + (b - a) * i / k; nn = [0, 0, 0]; nn[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c, plane_no=nn)
    bm.verts.ensure_lookup_table(); P2 = [v.co.copy() for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]; bm.verts.index_update(); F = [[v.index for v in f.verts] for f in bm.faces]; V = [wurf(T, s, p.x, p.y, ab) for p in P2]; bm.free()
    UV = [uv(P2[i].x, P2[i].y) for f in F for i in f] if uv else None; o = netz(V, F, m, None, UV); D = (SEITE[s]() if isinstance(s, str) else s)[3]; aussen(o, D); return o
def aussen(o, D):
    """alle Flächen einheitlich nach außen (gegen die Wurfrichtung)"""
    richten(o); me = o.data; s = sum(p.normal.dot(D) * p.area for p in me.polygons)
    if s > 0: me.flip_normals()
def dicht(P, res, zu=True):
    o = []; n = len(P)
    for i in range(n if zu else n - 1):
        a, b = Vector(P[i]), Vector(P[(i + 1) % n]); k = max(1, math.ceil((b - a).length / res)); o += [a.lerp(b, j / k) for j in range(k)]
    return o if zu else o + [Vector(P[-1])]
def band(T, s, P, breite, m='fuge', ab=.006, res=.4, zu=True, hoch=0.):
    """Streifen entlang einer Linie auf der Haut; hoch > 0 = erhabener Rahmen mit Flanken"""
    P = dicht(P, res, zu); n = len(P); S = []
    for i in range(n):
        a, c = P[(i - 1) % n] if zu or i else P[0], P[(i + 1) % n] if zu or i < n - 1 else P[-1]; t = (c - a).normalized(); N = Vector((-t.y, t.x)); S.append((P[i] - N * breite / 2, P[i] + N * breite / 2))
    Z = [(0, .0), (0, hoch), (1, hoch), (1, .0)] if hoch else [(0, ab), (1, ab)]; V = [wurf(T, s, *a[k], z) for a in S for k, z in Z]; w = len(Z); F = [(i * w + k, i * w + k + 1, ((i + 1) % n) * w + k + 1, ((i + 1) % n) * w + k) for i in range(n if zu else n - 1) for k in range(w - 1)]
    o = netz(V, F, m); D = (SEITE[s]() if isinstance(s, str) else s)[3]; aussen(o, D); return o

# ---------- Einsammeln, verschatten, schreiben ----------
ALLE = []
def nimm(o, knoten='rumpf', spiegel=False, winkel=32, orte=None, lassen=False, ton=1., licht=None):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(winkel))
    n = len(me.loops); ne = len(me.polygons); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); P = co.reshape(-1, 3)[vi]; N = np.empty(n * 3); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); mi = np.empty(ne, int); me.polygons.foreach_get('material_index', mi); fn = np.empty(ne * 3); me.polygons.foreach_get('normal', fn); fn = np.repeat(fn.reshape(-1, 3), 3, 0)
    schlecht = np.linalg.norm(N, axis=1) < .5; N[schlecht] = fn[schlecht]
    UL = None
    if me.uv_layers: UL = np.empty(n * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', UL); UL = UL.reshape(-1, 2)
    na = [x.name for x in me.materials]; mm = np.repeat(mi, 3)
    for s in set(mi):
        w = mm == s; st, f, ra, me_ = STOFF[na[s]]; p, no = P[w], N[w]; fnn = np.abs(fn[w])
        if st in ('haut', 'wand') and (UL is None or not np.any(UL[w])): g = fnn.argmax(1); uv = np.where((g == 0)[:, None], p[:, [1, 2]], np.where((g == 2)[:, None], p[:, [1, 0]], p[:, [0, 2]])) / KACHEL
        elif st in ('haut', 'wand', 'bild'): uv = UL[w]
        else: uv = np.tile([ra, me_], (len(p), 1))
        c = np.tile(np.array(lin(f)) * ton, (len(p), 1)); c = np.concatenate([c, np.ones((len(p), 1))], 1)
        for M in (orte or [None]):
            p1, n1 = p, no
            if M is not None: A = np.array(M); p1 = p @ A[:3, :3].T + A[:3, 3]; n1 = no @ A[:3, :3].T
            for q in ((1, -1) if spiegel else (1,)):
                pp, nn, uu, cc = p1.copy(), n1.copy(), uv.copy(), c.copy()
                if q < 0: pp[:, 0] *= -1; nn[:, 0] *= -1; ix = np.arange(len(pp)).reshape(-1, 3)[:, ::-1].ravel(); pp, nn, uu, cc = pp[ix], nn[ix], uu[ix], cc[ix]
                ALLE.append(dict(k=knoten, s=st, P=pp, N=nn, U=uu, C=cc, L=licht))
    bpy.data.meshes.remove(me)
    if not lassen: bpy.data.objects.remove(o)
def nehmt(L, *a, **k): [nimm(o, *a, **k) for o in L]
def kugelrichtungen(n):
    i = np.arange(n) + .5; r = np.sqrt(i / n); a = i * 2.399963; return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)   # nach Kosinus verteilt
def verschatten(weite=5., strahlen=40, staerke=.85, ohne=()):
    """Umgebungsverschattung je Ecke; Teile aus ohne stehen für sich und verschatten nur sich selbst"""
    D = kugelrichtungen(strahlen)
    for g in [None, *ohne]:
        L = [t for t in ALLE if (t['k'] == g if g else t['k'] not in ohne)]
        if not L: continue
        V = np.concatenate([t['P'] for t in L if t['s'] != 'bild']); T = BVHTree.FromPolygons(V.tolist(), np.arange(len(V)).reshape(-1, 3).tolist())
        for t in L:
            K = np.round(np.concatenate([t['P'], t['N'] * 5], 1), 3); _, ei, zu = np.unique(K, axis=0, return_index=True, return_inverse=True); A = np.empty(len(ei))
            for j, e in enumerate(ei):
                n = Vector(t['N'][e]); u, w, d = rahmen_(n); o = Vector(t['P'][e]) + n * .025; s = 0.
                for x, y, z in D:
                    h = T.ray_cast(o, u * x + w * y + d * z, weite)[3]
                    if h is not None: s += (1 - h / weite) ** 1.3
                A[j] = 1 - staerke * s / strahlen
            t['A'] = A[zu.ravel()]; t['C'][:, :3] *= t['A'][:, None]
def schreibe(datei, drehpunkt={}, extras={}):
    G = {}
    for t in ALLE: G.setdefault((t['k'], t['s']), []).append(t)
    puffer = bytearray(); acc, views, meshes, nodes = [], [], [], []; zahl = {}
    def lege(a, typ, ziel, ct, norm=False, mm=False):
        while len(puffer) % 4: puffer.append(0)
        views.append(dict(buffer=0, byteOffset=len(puffer), byteLength=a.nbytes, target=ziel)); puffer.extend(a.tobytes()); d = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1
    for (k, s), L in G.items():
        P, N, U, C = (np.concatenate([t[x] for t in L]) for x in 'PNUC'); O = np.array(drehpunkt.get(k, (0, 0, 0)), float); P = P - O; Q = [np.round(P * 4000), np.round(N * 90), np.round(U * 4000), np.round(C * 2000)]; li = any(t.get('L') is not None for t in L)
        if li: E = np.concatenate([t['L'] if t.get('L') is not None else np.zeros((len(t['P']), 3)) for t in L]); Q.append(np.round(E * 500))
        _, ei, zu = np.unique(np.concatenate(Q, 1).astype(np.int64), axis=0, return_index=True, return_inverse=True); zu = zu.ravel(); tri = zu.reshape(-1, 3); tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
        n = N[ei]; n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
        at = dict(POSITION=lege(P[ei].astype(np.float32), 'VEC3', 34962, 5126, mm=True), NORMAL=lege(n.astype(np.float32), 'VEC3', 34962, 5126), TEXCOORD_0=lege(U[ei].astype(np.float32), 'VEC2', 34962, 5126), COLOR_0=lege(np.round(np.clip(C[ei], 0, 1) * 65535).astype(np.uint16), 'VEC4', 34962, 5123, True))
        if li: at['_LICHT'] = lege(E[ei].astype(np.float32), 'VEC3', 34962, 5126)
        ii = lege(tri.astype(np.uint32).ravel(), 'SCALAR', 34963, 5125); meshes.append(dict(primitives=[dict(attributes=at, indices=ii)])); nodes.append(dict(mesh=len(meshes) - 1, name=f'{k}__{s}', translation=O.tolist())); zahl[f'{k}__{s}'] = len(tri)
    while len(puffer) % 4: puffer.append(0)
    J = json.dumps(dict(asset=dict(version='2.0', generator='flieger.py'), scene=0, scenes=[dict(nodes=list(range(len(nodes))), extras=extras)], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(puffer))])).encode(); J += b' ' * (-len(J) % 4)
    with open(os.path.join(ZIEL, datei), 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(puffer)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(puffer), 0x004E4942) + bytes(puffer))
    print(datei, round(os.path.getsize(os.path.join(ZIEL, datei)) / 1e6, 2), 'MB', zahl, 'Dreiecke', sum(zahl.values())); return zahl
def leeren():
    ALLE.clear(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes)]

# ---------- Blechmuster: Stöße, Nieten, Klappen, Schmutz (kachelbar, 6,4 × 6,4 m) ----------
def blech(N=2048):
    from PIL import Image, ImageDraw
    R = np.random.default_rng(7); k = 2; S = N * k; px = S / KACHEL; hoehe = np.zeros((S, S), np.float32); li = Image.new('L', (S, S), 0); d = ImageDraw.Draw(li); ni = Image.new('L', (S, S), 0); dn = ImageDraw.Draw(ni)
    X = [0, 1.15, 2.05, 3.35, 4.3, 5.35, KACHEL]; Y = [0, .95, 1.75, 2.9, 3.7, 4.95, KACHEL]; L = []   # Stöße: ein Teil der Stücke fehlt, damit größere Bleche entstehen
    for i, x in enumerate(X[:-1]):
        for j in range(len(Y) - 1):
            if i == 0 or R.random() < .74: L.append((x, Y[j], x, Y[j + 1]))
    for j, y in enumerate(Y[:-1]):
        for i in range(len(X) - 1):
            if j == 0 or R.random() < .70: L.append((X[i], y, X[i + 1], y))
    def linie(D, a, b, c, e, w, f):
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): D.line([a * px + ox, b * px + oy, c * px + ox, e * px + oy], fill=f, width=max(1, round(w * px)))
    def punkt(x, y, r, f):
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): dn.ellipse([(x - r) * px + ox, (y - r) * px + oy, (x + r) * px + ox, (y + r) * px + oy], fill=f)
    for a, b, c, e in L:
        linie(d, a, b, c, e, .0062, 255); l = math.hypot(c - a, e - b); t = ((c - a) / l, (e - b) / l)
        for q in (-1, 1):
            for z in np.arange(.03, l, .062): punkt(a + t[0] * z - t[1] * q * .026, b + t[1] * z + t[0] * q * .026, .0052, 200)
    for x in np.arange(.55, KACHEL, .64):   # innere Spanten: nur Nietenreihen
        if min(abs(x - q) for q in X) > .12: [punkt(x, z, .0045, 120) for z in np.arange(.02, KACHEL, .064)]
    K = []
    for _ in range(15):   # Wartungsklappen
        b, h = R.choice([.22, .30, .42, .55]), R.choice([.16, .22, .30]); x, y = R.uniform(.3, KACHEL - .9), R.uniform(.3, KACHEL - .7)
        if any(abs(x - a) < .8 and abs(y - c) < .5 for a, c in K) or any(x - .06 < q < x + b + .06 for q in X) or any(y - .06 < q < y + h + .06 for q in Y): continue
        K.append((x, y)); d.rounded_rectangle([x * px, y * px, (x + b) * px, (y + h) * px], .035 * px, outline=235, width=round(.005 * px))
        for u in np.arange(.03, b, .075): [punkt(x + u, y + v, .006, 235) for v in (.022, h - .022)]
    for _ in range(9): x, y = R.uniform(.2, 6.2, 2); d.ellipse([(x - .055) * px, (y - .055) * px, (x + .055) * px, (y + .055) * px], outline=230, width=round(.005 * px))
    li = np.asarray(li, np.float32) / 255; ni = np.asarray(ni, np.float32) / 255; w = lambda a, s: gaussian_filter(a, s, mode='wrap')
    rau = lambda s: (lambda n: n / n.std())(w(R.normal(size=(S // 4, S // 4)).astype(np.float32), s)).repeat(4, 0).repeat(4, 1)
    beule = np.zeros((S, S), np.float32); xs = np.arange(S) / px; fx = np.interp(xs, X, range(len(X))) % 1; fy = np.interp(xs, Y, range(len(Y))) % 1; beule = np.outer(np.sin(np.pi * fy), np.sin(np.pi * fx)); gx = (xs / .64) % 1; beule = beule * .0050 + np.outer(np.ones(S), np.sin(np.pi * gx)) * .0010 + w(rau(26), 8) * .0010
    H = beule - w(li, 1.1) * .0042 + w(ni, 1.3) * .0011; H = H.reshape(N, k, N, k).mean((1, 3)); pm = KACHEL / N; dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * pm); dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * pm)
    n = np.stack([-dx, dy, np.ones_like(dx)], 2); n /= np.linalg.norm(n, axis=2)[..., None]; Image.fromarray(np.round((n * .5 + .5) * 255 + R.uniform(-.5, .5, n.shape)).clip(0, 255).astype(np.uint8)).save(f'{ZIEL}/transporter_blech_n.png')   # Bildzeilen laufen nach unten, uv nach oben
    v = lambda a: a.reshape(N, k, N, k).mean((1, 3)); dunkel = np.clip(1 - v(w(li, .8)) * .50 - v(w(ni, 1.)) * .14, 0, 1); rahmen = v(w(li, 9)) * 6; schl = v(w(li * np.clip(rau(5) * .5 + .4, 0, 1.5), (3, 120))) * 14   # Schlieren laufen in Flugrichtung (waagerecht im Muster)
    fl = v(rau(9)) * .10 + v(rau(40)) * .12; dunkel = dunkel * np.clip(1 - .16 * rahmen - .20 * schl + .10 * fl, .3, 1.15); ro = np.clip(.52 + .10 * fl + .14 * rahmen - .10 * schl, .2, .95); wert = np.clip(schl * .8 + rahmen * .5 + fl * .2, 0, 1)
    Image.fromarray(np.round(np.stack([np.clip(dunkel / 1.15, 0, 1), ro, wert], 2) * 255).astype(np.uint8)).save(f'{ZIEL}/transporter_blech_m.png'); print('blech', [round(os.path.getsize(f'{ZIEL}/transporter_blech_{q}.png') / 1e6, 1) for q in 'nm'], 'MB')

def ruhig(b=.26):
    """Mitte eines Feldes ohne Fugen und Nieten im Blechmuster (Meter), für glatte Teile wie die Radarnase"""
    from PIL import Image
    from scipy.ndimage import minimum_filter
    a = np.asarray(Image.open(f'{ZIEL}/transporter_blech_m.png'))[..., 0].astype(float)[::8, ::8]; k = int(b / KACHEL * len(a)); m = minimum_filter(a, 2 * k + 1, mode='constant', cval=0); j, i = np.unravel_index(m.argmax(), m.shape); return (i + .5) / len(a) * KACHEL, (1 - (j + .5) / len(a)) * KACHEL
def glatt(o, wo, m=None):
    """Flächen, für die wo(Mittelpunkt) gilt, bekommen das ruhige Feld (und auf Wunsch einen anderen Stoff)"""
    u0, v0 = ruhig(); me = o.data; U = me.uv_layers[0].data
    if m: me.materials.append(mt(m))
    for p in me.polygons:
        if wo(p.center):
            if m: p.material_index = len(me.materials) - 1
            for l in p.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; U[l].uv = ((u0 + .2 * math.sin(c.x * .33)) / KACHEL, (v0 + .2 * math.sin((c.z - 3) * .33)) / KACHEL)

# ---------- Rumpf als Funktion ----------
class Rumpf:
    def __init__(s, tab, e=2.25): Y = [t[0] for t in tab]; s.w, s.o, s.u = (PchipInterpolator(Y, [t[k] for t in tab]) for k in (1, 2, 3)); s.eo = PchipInterpolator(Y, [t[4] if len(t) > 4 else e for t in tab]); s.eu = PchipInterpolator(Y, [t[5] if len(t) > 5 else e for t in tab]); s.zm = PchipInterpolator(Y, [t[6] if len(t) > 6 else (t[2] + t[3]) / 2 for t in tab])
    def ring(s, y, n):
        w, o, u, eo, eu, zm = (float(f(y)) for f in (s.w, s.o, s.u, s.eo, s.eu, s.zm)); P = []
        for i in range(n):
            a = TAU * (i + .5) / n - math.pi / 2; c, z = math.cos(a), math.sin(a); e = eo if z > 0 else eu; P.append((math.copysign(abs(c) ** (2 / e), c) * w, y, zm + (o - zm) * abs(z) ** (2 / e) if z > 0 else zm - (zm - u) * abs(z) ** (2 / e)))
        return P
def profil(n=14, t=.12, woelb=.012):
    """Tragflächenprofil als Umlauf: Oberseite hinten → vorn, Unterseite vorn → hinten; (u, z) je Tiefe 1"""
    f = lambda u: t / .2 * (.2969 * math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4); U = [(1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]; k = lambda u: woelb * 4 * u * (1 - u)
    return [(u, f(u) * 1.05 + k(u) + .0015) for u in U[::-1]] + [(u, -f(u) * .92 + k(u) - .0015) for u in U[1:]]

# ====================================================================================================
# A) Transportflugzeug: 50,6 m lang, 50 m Spannweite, 15,6 m hoch, Ursprung am Boden unter dem Hauptfahrwerk
# ====================================================================================================
def transporter():
    global ZF
    ZF = .72; E = {}   # Zahlen für den Film
    Rf = Rumpf([(-26.5, .03, 2.98, 2.90), (-26.42, .36, 3.27, 2.60), (-26.2, .68, 3.56, 2.33), (-25.7, 1.12, 3.95, 1.97), (-25.0, 1.56, 4.32, 1.65), (-24.2, 1.96, 4.68, 1.41), (-23.5, 2.26, 5.10, 1.27), (-22.6, 2.58, 5.92, 1.13), (-21.6, 2.85, 6.60, 1.04), (-20.0, 3.08, 7.10, .97), (-17.5, 3.15, 7.30, .95), (-8, 3.15, 7.30, .95), (5.3, 3.15, 7.30, .95), (7, 3.13, 7.30, 1.16), (9, 3.03, 7.30, 1.78), (12, 2.62, 7.28, 2.98), (15, 1.98, 7.20, 4.12), (18, 1.22, 7.00, 5.08), (20.2, .56, 6.60, 5.60), (20.8, .30, 6.36, 5.74), (21.1, .05, 6.10, 5.98)])
    Rf.eu = PchipInterpolator([-26.5, -18, 5, 8, 13, 21.1], [2.1, 2.3, 2.3, 3.0, 3.0, 2.1])
    Y = np.concatenate([-26.5 + .02 + 7.3 * (1 - np.cos(np.linspace(0, math.pi / 2, 20))), np.linspace(-18.2, 5, 17), np.linspace(5.9, 20.4, 20), [20.75, 20.95, 21.05, 21.095]])
    rumpf = loft([Rf.ring(y, 60) for y in Y], 'haut'); glatt(rumpf, lambda c: c.y < -24.45, 'radom'); GL = baum(rumpf)   # GL = glatte Haut vor den Ausschnitten, darauf liegen alle Auflagen
    lade = kiste(3.5, 23.4, 3.35, (0, 1.75, 3.22), 'innen', 0); schacht = prisma([(-21.9, 0), (-18.9, 0), (-18.9, 2.3), (-21.9, 2.15)], -.62, .62, 'x', 'schacht')
    rad_b = [prisma([(-2.95, 0), (2.95, 0), (2.95, 1.95), (-2.95, 1.95)], q * 2.16, q * 4.2, 'x', 'schacht') for q in (-1, 1)]
    weg(rumpf, lade, schacht, *rad_b); nimm(rumpf, 'rumpf', winkel=38)
    # Laderaum: Boden mit Rollenbahnen, Spanten, Licht
    nimm(kiste(3.3, 17.5, .06, (0, -1.2, 1.60), 'boden', .0)); [nimm(kiste(.16, 17.2, .05, (x, -1.2, 1.65), 'stahl', .01)) for x in (-1.2, -.45, .45, 1.2)]
    for y in np.arange(-9.5, 9, 1.5): nimm(kiste(.10, .10, 3.1, (1.69, y, 3.2), 'weiss', .0), spiegel=True); nimm(kiste(3.3, .10, .10, (0, y, 4.82), 'weiss', .0))
    # Rückenverkleidung über dem Flügelkasten
    hu = Rumpf([(-10.4, .06, 7.22, 7.05), (-9.8, 1.1, 7.42, 6.6), (-8.6, 2.1, 7.80, 6.4), (-6.8, 2.75, 8.12, 6.3), (-4, 3.0, 8.22, 6.3), (-1, 3.0, 8.16, 6.3), (1.5, 2.85, 7.98, 6.3), (4, 2.3, 7.68, 6.4), (6.4, 1.3, 7.42, 6.7), (8.2, .1, 7.27, 7.1)], 2.6); hump = loft([hu.ring(y, 28) for y in -10.4 + 18.6 * (1 - np.cos(np.linspace(.02, math.pi - .02, 20))) / 2], 'haut'); GH = baum(hump); nimm(hump, winkel=50)

    # ---- Tragfläche (nur +x, wird gespiegelt) ----
    vk = lambda x: -7.3 + .5 * x + (.9 * max(0, 1 - x / 4.2) ** 2 * -1); tf = lambda x: float(np.interp(x, [0, 9, 24.4], [9.4, 6.25, 2.6])); zf = lambda x: 7.48 - .052 * x - .00035 * x * x; dk = lambda x: float(np.interp(x, [0, 9, 24.4], [.135, .115, .10])); ei = lambda x: math.radians(float(np.interp(x, [0, 12, 24.4], [3.2, 1.6, -.6])))
    PR = {}
    def schnitt(x, n=18, y0=None, t=None, z0=0., sch=1., d=None):
        c = t or tf(x); a = ei(x) + math.radians(d or 0); o = []
        for u, z in profil(n, dk(x) * sch): Y_, Z_ = (u - .3) * c, z * c; o.append((x, (vk(x) if y0 is None else y0) + .3 * c + Y_ * math.cos(a) + Z_ * math.sin(a), zf(x) + z0 - Y_ * math.sin(a) + Z_ * math.cos(a)))
        return o
    XS = [0, 1.5, 2.6, 3.6, 5, 6.5, 8, 9, 10.5, 12, 13.5, 15, 16.5, 18, 19.5, 21, 22.5, 23.6, 24.4]; uvw = lambda p, k, i: (p[1], p[0] + 1.3)
    fl = loft([schnitt(x) for x in XS], 'haut', (False, True), uvw); hk = lambda x: vk(x) + .745 * tf(x); hx = lambda x: vk(x) + tf(x)
    KL = [(3.55, 8.85), (9.05, 16.7)]; GW = baum(fl); weg(fl, *[prisma([(a, hk(a)), (b, hk(b)), (b, hx(b) + 1), (a, hx(a) + 1)], 0, 12, 'z', 'schachtdunkel') for a, b in KL])
    nimm(fl, spiegel=True, winkel=34)
    for a, b in KL:   # ausgefahrene Landeklappen, zwei je Seite, 24 Grad
        R1, R2 = [], []
        for x in np.linspace(a + .05, b - .05, 6):
            c = tf(x) * .235; al = math.radians(24); zz = zf(x) - (hk(x) - vk(x) - .3 * tf(x)) * math.sin(ei(x)) - .10; P = [(x, hk(x) + .02 * tf(x) + (u * c) * math.cos(al) + z * c * math.sin(al), zz - (u * c) * math.sin(al) + z * c * math.cos(al)) for u, z in profil(9, .15, .03)]; R1.append(P)
        nimm(loft(R1, 'haut', uv=uvw), spiegel=True, winkel=34)
    for x in (5.4, 11.2, 15.9):   # Verkleidungen der Klappenführung
        c = tf(x); y0, y1 = vk(x) + .48 * c, hx(x) + .75; r = .30 if x < 12 else .24; zu = lambda y: zf(x) - (y - vk(x) - .3 * c) * math.sin(ei(x)) - .05 * c * max(.25, 1 - (y - vk(x)) / c) - .16; K = 11
        nimm(loft([[(x + r * .62 * s * math.cos(TAU * i / 12), y, zu(y) - .30 * max(0, (k / K - .55)) ** 1.0 * 1.6 + r * s * 1.15 * math.sin(TAU * i / 12)) for i in range(12)] for k in range(K + 1) for y in [lerp(y0, y1, k / K)] for s in [max(.05, math.sin(math.pi * min(1, .06 + .92 * k / K) ** .8) ** .55)]], 'haut'), spiegel=True, winkel=50)
    # Fugen: Vorflügel, Querruder, Störklappen, Beplankung
    lo = lambda f, x: (x, vk(x) + f * tf(x)); XX = lambda a, b, n=9: np.linspace(a, b, n)
    for s in 'ou':
        nimm(band(GW, s, [lo(.135, x) for x in XX(3.4, 24.0)], .035, 'fuge', .007, 1.2, False), spiegel=True)
        for x in (3.4, 7.4, 11.4, 15.6, 19.8, 24.0): nimm(band(GW, s, [lo(.0135, x), lo(.07, x), lo(.135, x)], .03, 'fuge', .007, .3, False), spiegel=True)
        nimm(band(GW, s, [lo(.76, x) for x in XX(17.0, 23.4, 6)] + [lo(.985, 23.4)], .035, 'fuge', .007, 1., False), spiegel=True); nimm(band(GW, s, [lo(.76, 17.0), lo(.985, 17.0)], .035, 'fuge', .007, .5, False), spiegel=True); nimm(band(GW, s, [lo(.76, 20.2), lo(.985, 20.2)], .03, 'fuge', .007, .5, False), spiegel=True)
        for f in (.33, .55): nimm(band(GW, s, [lo(f, x) for x in XX(3.4, 24.0, 7)], .014, 'fuge2', .005, 2.4, False), spiegel=True)
    for a, b in ((3.9, 6.2), (6.3, 8.6), (9.3, 11.6), (11.7, 14.0), (14.1, 16.4)): nimm(band(GW, 'o', [lo(.60, a), lo(.60, b), lo(.735, b), lo(.735, a)], .03, 'fuge', .007, .8), spiegel=True); [nimm(kiste(.05, .16, .03, wurf(GW, 'o', *lo(.61, x), .0), 'dunkelgrau', 0), spiegel=True) for x in (lerp(a, b, .2), lerp(a, b, .8))]
    for x in np.arange(17.4, 24.3, .75): p = Vector(schnitt(x)[0]); nimm(zyl(p, p + Vector((0, .22, -.01)), .008, .003, 3, 'schwarz'), spiegel=True)   # Ableiter
    # Winglet
    P0 = [Vector(p) for p in schnitt(24.4)]; R = []; M = Vector((24.4, vk(24.4) + .3 * 2.6, zf(24.4)))
    for t in np.linspace(0, 1, 9): k = math.radians(76) * min(1, t * 3.2) ** .8; s = lerp(1, .36, t); h = 2.55 * t; off = Vector((.26 * math.sin(min(1, t * 2) * math.pi / 2) + .22 * t, 1.62 * t, h)); rot = Matrix.Rotation(-k, 3, 'Y'); R.append([M + off + rot @ ((p - M) * s) for p in P0])
    nimm(loft(R, 'haut', (False, True), lambda p, k, i: (p[1], p[2])), spiegel=True, winkel=40)

    # ---- Triebwerke ----
    trieb = [(8.3, 4.72), (14.9, 4.42)]; MA = []; E['fan'] = []
    for x, z in trieb: y = vk(x) - 3.15; MA.append(Matrix.Translation((x, y, z)))
    for q in (1, -1): E['fan'] += [[q * x, vk(x) - 3.15 + 1.12, z] for x, z in trieb]
    n = 36; aus = [(1.02, 0), (1.075, .035), (1.13, .13), (1.185, .32), (1.235, .62), (1.265, 1.1), (1.27, 1.7), (1.245, 2.4), (1.18, 3.0), (1.09, 3.55), (1.02, 3.86)]
    g = dreh(aus, n=n, m=['lippe', 'haut'], mi=[0, 0, 0] + [1] * 7, folge=1); GT = baum(g); L = [g, dreh([(1.02, 0), (.975, .03), (.945, .10), (.93, .22), (.93, .45), (.95, .8), (.965, 1.12), (.965, 1.75), (.0, 1.78)], n=n, m=['lippe', 'dunkelgrau', 'schwarz'], mi=[0, 0, 0, 1, 1, 1, 2, 2], folge=-1)]
    L += [dreh([(1.02, 3.86), (.985, 3.84), (.97, 3.2), (.90, 2.9), (.80, 3.0), (.80, 3.6), (.745, 4.2), (.63, 4.75), (.60, 4.76), (.57, 4.5), (.36, 4.35)], n=28, m=['stahl', 'schwarz', 'heiss'], mi=[0, 1, 1, 1, 2, 2, 2, 2, 1, 1], folge=1), dreh([(.36, 4.35), (.33, 4.7), (.20, 5.2), (.05, 5.5), (0, 5.52)], n=18, m='heiss')]
    nehmt(L, spiegel=True, orte=MA, winkel=40)
    for y_, b_ in ((.62, .012), (1.85, .03), (2.62, .012)): nimm(dreh([(float(np.interp(y_ - b_, [p[1] for p in aus], [p[0] for p in aus])) + .004, y_ - b_), (float(np.interp(y_ + b_, [p[1] for p in aus], [p[0] for p in aus])) + .004, y_ + b_)], n=n, m='fuge', folge=1), spiegel=True, orte=MA)
    nehmt([band(GT, 'u', [(.0, .66), (.0, 1.8)], .02, 'fuge', .006, .4, False), band(GT, '+x', rr(1.25, .12, .55, .4, .06), .018, 'fuge', .006, .2), band(GT, '+x', rr(2.2, -.2, .38, .3, .05), .018, 'fuge', .006, .2), auflage(GT, '+x', rr(2.95, .05, .26, .16, .03), 'schwarz', .008, .2)], spiegel=True, orte=MA)
    nimm(prisma([(.55, .0), (1.75, .0), (1.55, .34), (.95, .30)], -.012, .012, 'x', 'haut'), orte=[M @ Matrix.Rotation(math.radians(48), 4, 'Y') @ Matrix.Translation((0, 0, 1.2)) for M in MA], spiegel=True)
    for (x, z), M in zip(trieb, MA):   # Aufhängung
        yi = vk(x) - 3.15; R = []
        for t in np.linspace(0, 1, 6): zz = lerp(z + .95, zf(x) - .02, t); a = lerp(yi + 1.15, vk(x) + .18, t ** .8); b = lerp(yi + 5.0, vk(x) + .62 * tf(x), t ** 1.4); R.append([(x + w * (.42 / .12), lerp(a, b, u), zz) for u, w in profil(8, .12, 0)])
        nimm(loft(R, 'haut', (True, False), lambda p, k, i: (p[1], p[2])), spiegel=True, winkel=50)
    # Bläser: 22 breite, verwundene Schaufeln und Nabe (eigenes Teil, dreht um y)
    V, F = [], []; nb = 22
    for b in range(nb):
        a0 = TAU * b / nb; o = len(V); K = 4
        for k in range(K + 1):
            r = lerp(.27, .955, k / K); tw = math.radians(lerp(18, 62, (k / K) ** .8)); c = lerp(.20, .30, min(1, k / K * 1.6)) * (1 - .22 * max(0, k / K - .72) / .28); pf = .10 * math.sin(math.pi * k / K) - .06 * (k / K)
            for u, d in ((-.5, 0), (-.17, .012), (.17, .012), (.5, 0), (.17, -.008), (-.17, -.008)): s = u * c; q = s * math.sin(tw) + d * math.cos(tw); y_ = s * math.cos(tw) - d * math.sin(tw) + pf; a = a0 + q / r; V.append((r * math.cos(a), y_, r * math.sin(a)))
        for k in range(K): F += [(o + k * 6 + i, o + k * 6 + (i + 1) % 6, o + (k + 1) * 6 + (i + 1) % 6, o + (k + 1) * 6 + i) for i in range(6)]
        F.append(tuple(o + K * 6 + i for i in range(6)))
    nimm(richten(netz(V, F, 'schaufel')), 'blaeser', winkel=50); sp = dreh([(0, -.50), (.06, -.485), (.15, -.40), (.235, -.24), (.285, -.05), (.29, .12)], n=20, m='spinner'); GS = baum(sp); nimm(sp, 'blaeser', winkel=50)
    nimm(band(GS, (Vector((0, -5, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))), [(.035 * k ** .5 * 1.0 * math.cos(k * .42), .035 * k ** .5 * 1.55 * math.sin(k * .42)) for k in range(2, 17)], .034, 'weiss', .003, .03, False), 'blaeser')

    # ---- Leitwerk ----
    sv = lambda t: (lerp(12.4, 17.1, t), lerp(20.2, 22.0, t), lerp(6.9, 14.75, t)); R = []
    for t in np.linspace(0, 1, 13):
        a, b, z = sv(t); a -= 2.6 * max(0, 1 - t / .16) ** 1.7; R.append([(w * (b - a), lerp(a, b, u), z) for u, w in profil(14, lerp(.10, .115, t), 0)])
    fin = loft(R, 'haut', (False, True), lambda p, k, i: (p[1], p[2])); GF = baum(fin); nimm(fin, winkel=36)
    hv = lambda x: 17.4 + .52 * x; ht = lambda x: lerp(5.3, 2.15, x / 9.2); hz = lambda x: 14.95 - .035 * x; hr = loft([[(x, hv(x) + u * ht(x), hz(x) + w * ht(x)) for u, w in profil(12, .105, 0)] for x in (0, .6, 1.5, 3, 4.5, 6, 7.5, 8.7, 9.05, 9.2)], 'haut', (False, True), lambda p, k, i: (p[1], p[0])); GR = baum(hr); nimm(hr, spiegel=True, winkel=36)
    bu = Rumpf([(15.6, .03, 14.92, 14.86), (16.0, .24, 15.12, 14.62), (17, .42, 15.32, 14.45), (19, .50, 15.42, 14.40), (21.5, .42, 15.34, 14.5), (23.4, .20, 15.14, 14.72), (24.3, .04, 14.96, 14.88)], 2); nimm(loft([bu.ring(y, 20) for y in np.linspace(15.6, 24.3, 18)], 'haut'), winkel=50)
    for s in ('+x', '-x'):
        nimm(band(GF, s, [(lerp(*sv(t)[:2], .70), sv(t)[2]) for t in (.06, .3, .6, .93)], .035, 'fuge', .007, .9, False)); nimm(band(GF, s, [(lerp(*sv(.49)[:2], f), sv(.49)[2]) for f in (.70, .985)], .03, 'fuge', .007, .5, False)); nimm(band(GF, s, [(lerp(*sv(t)[:2], .10), sv(t)[2]) for t in (.18, .5, .95)], .02, 'fuge2', .005, 1.2, False))
    for s in 'ou': nimm(band(GR, s, [(x, hv(x) + .70 * ht(x)) for x in (.7, 4.5, 8.9)] + [(8.9, hv(8.9) + .985 * ht(8.9))], .03, 'fuge', .006, 1., False), spiegel=True)
    # Landesflagge am Leitwerk: 2,7 × 1,8 m, Oberecke mit den Sternen vorn
    y0, z0, fb, fh = 15.9, 11.15, 2.75, 1.83
    for s in ('+x', '-x'): nimm(auflage(GF, s, [(y0, z0), (y0 + fb, z0), (y0 + fb, z0 + fh), (y0, z0 + fh)], 'bild', .012, .4, lambda a, b: ((a - y0) / fb * .75, .5 + (b - z0) / fh * .5)))
    E['heckzahl'] = [y0, z0]

    # ---- Cockpit ----
    sch = [[(.045, 5.20), (.93, 5.13), (.99, 5.92), (.045, 6.02)], [(1.06, 5.10), (1.74, 4.92), (1.86, 5.60), (1.12, 5.89)]]; sei = [[(-22.82, 4.92), (-22.02, 4.90), (-21.72, 5.66), (-22.36, 5.70)], [(-21.90, 4.90), (-21.12, 4.90), (-21.06, 5.52), (-21.60, 5.64)]]
    nimm(auflage(GL, 'v', runde([(-1.10, 5.14), (-.92, 4.42), (.92, 4.42), (1.10, 5.14)], .25), 'antirefl', .014, .18))
    for q in (1, -1):
        for P in sch: Q = runde([(q * a, b) for a, b in P][::q], .09); nimm(auflage(GL, 'v', Q, 'glas', .010, .22), winkel=50); nimm(band(GL, 'v', Q, .065, 'rahmen', 0, .36, hoch=.024), winkel=50)
        for P in sei: Q = runde(P, .10); s = '+x' if q > 0 else '-x'; nimm(auflage(GL, s, Q, 'glas', .010, .22), winkel=50); nimm(band(GL, s, Q, .06, 'rahmen', 0, .36, hoch=.022), winkel=50)
        a, b = wurf(GL, 'v', q * .10, 5.02, .03), wurf(GL, 'v', q * .72, 5.62, .035); nimm(zyl(a, b, .012, .010, 6, 'schwarz')); nimm(zyl(wurf(GL, 'v', q * .10, 5.0, 0), a, .03, .02, 8, 'dunkelgrau'))
        for k, (y, z) in enumerate(((-24.3, 3.35), (-24.0, 3.0), (-23.55, 3.55))): p = wurf(GL, '+x' if q > 0 else '-x', y, z, .0); d = Vector((q * .16, 0, 0)); nehmt([zyl(p, p + d, .022, .018, 8, 'stahl'), zyl(p + d + Vector((0, .05, 0)), p + d + Vector((0, -.24, 0)), .014, .008, 8, 'stahl')])
    nimm(band(GL, 'v', [(1.70 * math.cos(a), 3.0 + 1.55 * math.sin(a)) for a in np.linspace(0, TAU, 49)[:-1]], .02, 'fuge', .006, .3))   # Rand der Radarnase
    # Türen, Notausstiege, Klappen
    for s, q in (('+x', 1), ('-x', -1)):
        for c, b, h, r in (((-17.4, 2.55), .92, 1.95, .14),) if q > 0 else (): nimm(band(GL, s, rr(*c, b, h, r), .03, 'fuge', .007, .25)); nimm(auflage(GL, s, rr(c[0], c[1] + .55, .22, .22, .11, 6), 'glas', .008, .3)); nimm(auflage(GL, s, rr(c[0] + .28, c[1] - .05, .16, .07, .02), 'dunkelgrau', .012, .3))
        nimm(band(GL, s, rr(3.9 + 3.4, 3.3, .98, 1.95, .14), .03, 'fuge', .007, .25)); nimm(auflage(GL, s, rr(7.3, 3.85, .22, .22, .11, 6), 'glas', .008, .3))
        for y, z, b, h in ((-15.2, 5.2, .75, .55), (-12.6, 1.75, .6, .4), (-14.4, 1.7, .4, .3), (-10.4, 3.1, 1.0, .5), (9.8, 5.2, .7, .5), (11.6, 4.6, .4, .3), (-20.6, 2.3, .55, .4), (-23.2, 2.5, .45, .3)): nimm(band(GL, s, rr(y, z, b, h, .06), .018, 'fuge', .006, .3)); [nimm(auflage(GL, s, rr(y + u * (b / 2 - .06), z + v * (h / 2 - .06), .03, .03, .015, 1), 'dunkelgrau', .009, .3)) for u in (-1, 1) for v in (-1, 1)]
        for y in (-13.2, -11.6): nimm(auflage(GL, s, rr(y, 4.25, .26, .34, .10, 5), 'glas', .008, .3)); nimm(band(GL, s, rr(y, 4.25, .30, .38, .12, 5), .03, 'fuge2', .009, .3))
        for y, z, t in ((-16.55, 3.75, 0), (6.45, 4.45, 0)): nimm(auflage(GL, s, [(y - .4, z - .1), (y + .4, z - .1), (y + .4, z + .1), (y - .4, z + .1)], 'bild', .010, .4, lambda a, b, y=y, z=z, q=q: (.0 + (.5 + q * (a - y) / .8) * .375, .375 + (b - z + .1) / .2 * .125 * .75)))
    # Antennen, Höcker, Tankaufnahme, Beleuchtung
    def finne(ort, h, c, m='haut2', b=.035, um=1): nimm(loft([[(ort[0] + w * c * b / .035 * .5, ort[1] + lerp(.0, .45, t) * c + u * c * lerp(1, .55, t), ort[2] + um * h * t) for u, w in profil(5, .10, 0)] for t in (0, .5, 1)], m, (False, True), lambda p, k, i: (p[1], p[2])), winkel=50)
    finne((0, -15.5, 7.27), .42, .42); finne((0, -12.4, 7.27), .34, .36); finne((.5, -17.8, 7.2), .25, .3); finne((0, 9.5, 7.27), .40, .42); finne((0, -16.2, .98), .32, .36, um=-1); finne((.35, -13.4, .98), .26, .3, um=-1); finne((-.4, -9.5, .98), .24, .3, um=-1)
    nimm(auflage(GL, 'o', rr(0, -19.6, .9, 1.5, .2), 'antirefl', .006, .25)); nimm(band(GL, 'o', rr(0, -19.6, .9, 1.5, .2), .05, 'weiss', .009, .25)); nimm(auflage(GL, 'o', rr(0, -19.6, .22, .22, .11, 6), 'schwarz', .012, .3))
    for y in (-8.2, -6.6, 5.6): nimm(dreh([(0, 0), (.09, 0), (.085, .06), (.04, .11), (0, .12)], (0, y, float(hu.o(y)) if -10 < y < 8 else 7.3), (0, 0, 1), 12, 'rot'))
    # Heckrampe und Heckklappe (eigene Teile), Fugen
    for nm, a, b, dr in (('rampe', 5.62, 10.4, None), ('klappe', 10.5, 13.35, None)):
        P = [(-1.74, a), (1.74, a), (1.74, b), (-1.74, b)]; o = auflage(GL, 'u', P, 'haut', .0, .45); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .16; so.offset = -1; nimm(o, nm, winkel=30)
    for x in (-1.1, 1.1): nimm(kiste(.5, .28, .05, (x, 5.72, float(Rf.u(5.72)) - .03), 'dunkelgrau', .012), 'rampe')
    E['rampe'] = [0, 5.62, float(Rf.u(5.62))]; E['klappe'] = [0, 13.35, float(Rf.u(13.35))]; E['rampe_ende'] = [0, 10.4, float(Rf.u(10.4))]

    # ---- Seitenwülste mit Fahrwerkschacht ----
    wu = lambda y: [float(f(y)) for f in WU]; Yw = [-7.6, -7.2, -6.2, -4.6, -3, 0, 3, 4.8, 6.4, 7.8, 8.6]; WU = [PchipInterpolator(Yw, v) for v in ([.05, .42, .82, 1.12, 1.22, 1.24, 1.22, 1.12, .82, .4, .05], [2.35, 2.72, 3.05, 3.26, 3.34, 3.36, 3.34, 3.26, 3.0, 2.68, 2.4], [2.2, 1.62, 1.16, .88, .82, .81, .82, .88, 1.16, 1.66, 2.3])]
    def wr(y): w, o, u = wu(y); return [(3.14 + math.copysign(abs(math.cos(a)) ** (2 / 2.9), math.cos(a)) * w, y, (o + u) / 2 + math.copysign(abs(math.sin(a)) ** (2 / 2.9), math.sin(a)) * (o - u) / 2) for a in (TAU * (i + .5) / 40 for i in range(40))]
    wul = loft([wr(y) for y in np.concatenate([[-7.6, -7.4, -7.0, -6.3], np.linspace(-5.4, 6.2, 12), [7.0, 7.8, 8.35, 8.6]])], 'haut'); GU = baum(wul); weg(wul, prisma([(-2.95, 0), (2.95, 0), (2.95, 1.95), (-2.95, 1.95)], 2.1, 4.62, 'x', 'schacht')); nimm(wul, spiegel=True, winkel=36)
    nehmt([band(GU, '+x', [(-2.98, .9), (-2.98, 1.98), (2.98, 1.98), (2.98, .9)], .035, 'fuge', .007, .4, False)] + [band(GU, '+x', rr(y, 2.1, b, h, .06), .018, 'fuge', .006, .3) for y, b, h in ((-4.3, .8, .7), (4.4, .9, .6), (5.6, .5, .5))] + [auflage(GU, '+x', rr(-5.5, 2.15, .7, .42, .08), 'schwarz', .006, .3), band(GU, '+x', rr(-5.5, 2.15, .74, .46, .1), .04, 'haut2', 0, .3, hoch=.04)] + [auflage(GU, '+x', rr(3.55, 1.3, .3, .3, .15, 6), 'heiss', .008, .3)], spiegel=True)
    for z in np.arange(1.99, 2.33, .075): nimm(zyl(wurf(GU, '+x', -5.81, z, .004), wurf(GU, '+x', -5.19, z, .004), .016, None, 5, 'dunkelgrau'), spiegel=True)
    # Klappen des Hauptfahrwerks: außen senkrecht hängend, unten innen flach
    for a, b in ((-2.9, -.05), (.05, 2.9)): nimm(kiste(.05, b - a, .62, (4.46, (a + b) / 2, .98), 'haut', .015, rot=ry(-7)), spiegel=True); nimm(kiste(.05, b - a - .1, .5, (4.41, (a + b) / 2, 1.0), 'schacht', .01, rot=ry(-7)), spiegel=True); [nimm(zyl((4.38, y, 1.12), (3.95, y, 1.7), .022, None, 7, 'stahl'), spiegel=True) for y in (lerp(a, b, .2), lerp(a, b, .8))]
    # ---- Hauptfahrwerk: je Seite zwei Beine mit drei Rädern nebeneinander ----
    RX = [2.62, 3.28, 3.94]; RY = [-1.55, 1.55]; r = .625; E['raeder'] = [[q * x, y, r] for q in (1, -1) for y in RY for x in RX]; E['radius'] = r
    for y in RY:
        x = 2.95; k = 1 if y > 0 else -1
        nehmt([zyl((x, y - .16 * k, 2.0), (x, y - .10 * k, 1.12), .135, None, 18, 'weiss', .02), zyl((x, y - .11 * k, 1.16), (x, y - .10 * k, 1.09), .155, None, 18, 'dunkelgrau', .01), zyl((x, y - 1.0 * k, 1.92), (x, y - .14 * k, 1.28), .06, None, 12, 'weiss', .01), zyl((x + .55, y - .2 * k, 1.92), (x + .08, y - .14 * k, 1.35), .05, None, 12, 'weiss', .01), kiste(.36, .16, .16, (x + .06, y - .12 * k, 1.36), 'weiss', .03)] + [rohr(bogen([(x + dx, y + .02 * k, 1.9), (x + dx + .03, y + .07 * k, 1.5), (x + dx - .02, y + .02 * k, 1.1), (x + dx + .02, y + .03 * k, .75)], 4), .012, 5, 'schwarz') for dx in (-.13, .13)], spiegel=True)
        nehmt([zyl((x, y - .10 * k, 1.3), (x, y - .03 * k, .72), .095, None, 18, 'chrom', .01), kiste(.26, .28, .26, (x, y - .01 * k, r + .02), 'weiss', .06, 2), zyl((2.40, y, r), (4.16, y, r), .075, None, 14, 'weiss', .01)] + [zyl((xx + s * .15 - .05, y, r), (xx + s * .15 + .05, y, r), .23, None, 18, 'heiss', .02) for xx in RX[1:2] for s in (-1, 1)] + [prisma([(y - .13 * k, 1.12), (y - .42 * k, .92), (y - .40 * k, .88), (y - .13 * k, 1.04)], x - .06, x + .06, 'x', 'weiss'), prisma([(y - .13 * k, .64), (y - .42 * k, .92), (y - .40 * k, .96), (y - .10 * k, .74)], x - .05, x + .05, 'x', 'weiss')], 'fahrwerk', spiegel=True)
    # Rad: Reifen mit Rillen, Felge mit Löchern und Bolzen, Achse = x
    def rad(rr_, b, kn, n=18):
        f = .56 * rr_; h = b / 2; pr = [(f * .35, -h * .30), (f * .93, -h * .74), (f, -h * .78), (rr_ * .82, -h), (rr_ * .95, -h * .84), (rr_, -h * .44), (rr_ * .974, -h * .38), (rr_ * .974, -h * .28), (rr_, -h * .22)]; pr = pr + [(a, -t) for a, t in pr[::-1]]
        mk = [0, 0, 1, 1, 1, 2, 2, 2, 1, 2, 2, 2, 1, 1, 1, 0, 0]; nimm(dreh(pr, achse=(1, 0, 0), n=n, m=['felge', 'gummi', 'schwarz'], mi=mk), kn, winkel=40)
        for s in (1, -1):
            nimm(dreh([(0, 0), (f * .24, -.01), (f * .36, -h * .36)], (s * h * .66, 0, 0), (s, 0, 0), 10, 'dunkelgrau', folge=-1), kn, winkel=40)
            for i in range(8): aa = TAU * i / 8; nimm(dreh([(0, 0), (f * .10, 0)], (s * (h * .555 + .012), f * .66 * math.cos(aa), f * .66 * math.sin(aa)), (s, -.62 * math.cos(aa), -.62 * math.sin(aa)), 6, 'schwarz', folge=-1), kn)
    rad(r, .46, 'rad')
    # ---- Bugfahrwerk ----
    yb = -20.1; rb = .50; E['bugraeder'] = [[-.30, yb, rb], [.30, yb, rb]]; E['bugradius'] = rb
    nehmt([zyl((0, yb + .12, 2.2), (0, yb + .05, 1.12), .115, None, 18, 'weiss', .02), zyl((0, yb + .06, 1.17), (0, yb + .05, 1.09), .135, None, 18, 'dunkelgrau', .01), zyl((.0, yb + 1.05, 2.1), (0, yb + .10, 1.38), .055, None, 12, 'weiss', .01), kiste(.44, .13, .12, (0, yb - .02, 1.44), 'weiss', .025), kiste(.16, .12, .22, (.0, yb - .08, 1.72), 'dunkelgrau', .02)] + [zyl((q * .17, yb + .1, 2.1), (q * .17, yb - .02, 1.46), .028, None, 8, 'stahl') for q in (-1, 1)] + [rohr(bogen([(q * .10, yb + .16, 2.1), (q * .14, yb + .20, 1.6), (q * .12, yb + .13, 1.12), (q * .07, yb + .10, .85)], 4), .011, 5, 'schwarz') for q in (-1, 1)])
    [nimm(kiste(.045, 2.3, .56, (q * .70, -20.45, .92), 'haut', .015, rot=ry(q * 7))) for q in (-1, 1)]; [nimm(kiste(.03, 2.2, .46, (q * .665, -20.45, .93), 'schacht', .01, rot=ry(q * 7))) for q in (-1, 1)]
    nehmt([zyl((0, yb + .05, 1.25), (0, yb, .62), .082, None, 18, 'chrom', .01), zyl((-.40, yb, rb), (.40, yb, rb), .06, None, 12, 'weiss', .01), kiste(.20, .20, .22, (0, yb, rb + .05), 'weiss', .05, 2), prisma([(yb + .09, 1.06), (yb + .34, .88), (yb + .32, .84), (yb + .09, .98)], -.05, .05, 'x', 'weiss'), prisma([(yb + .06, .56), (yb + .34, .86), (yb + .32, .90), (yb + .08, .66)], -.045, .045, 'x', 'weiss')], 'bugfahrwerk'); rad(rb, .34, 'bugrad', 18)
    # Scheinwerfer: Gehäuse, die Linsen macht der Film
    LA = []
    for q in (-1, 1):
        p = Vector((q * .27, yb - .14, 1.46)); nimm(dreh([(0, .10), (.06, .09), (.115, .0), (.125, -.06), (.115, -.06), (.10, -.01)], p, (0, 1, 0), 18, ['dunkelgrau', 'chrom'], [0, 0, 0, 0, 1], folge=-1)); LA.append(['land', *(p + Vector((0, -.05, 0))), 0, -1, -.06, .10])
        x = 3.75; p = wurf(GW, (Vector((0, -60, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))), q * x if q > 0 else x, zf(x) - .02, 0); p = Vector((q * abs(p.x), p.y, p.z)); nimm(dreh([(0, .02), (.19, .02), (.21, -.03), (.185, -.05), (.17, .0)], p, (0, 1, 0), 20, ['dunkelgrau', 'chrom'], [0, 0, 0, 1], folge=-1)); LA.append(['land', p.x, p.y - .03, p.z, 0, -1, -.10, .16])
        t = Vector((q * 25.02, vk(24.4) + 1.35, zf(24.4) + 1.2)); LA.append(['rot' if q > 0 else 'gruen', q * 24.86, vk(24.4) + .45, zf(24.4) + .42, q * .7, -.7, 0, .06]); LA.append(['blitz', q * 24.9, hx(24.4) + 1.35, zf(24.4) + 1.9, q * .5, .5, .2, .05])
    LA += [['blitz', 0, -6.6, 8.24, 0, 0, 1, .06], ['blitz', 0, -9.0, .82, 0, 0, -1, .06], ['weiss', 0, 24.32, 14.92, 0, 1, 0, .05], ['innen', 0, 2, 4.7, 0, 0, -1, .1]]; E['lampen'] = LA
    # Bremsklötze: Paar vor und hinter dem Rad mit Seil (Ursprung = Radmitte am Boden)
    for s in (-1, 1): nimm(prisma([(s * .50, .0), (s * .78, .0), (s * .76, .07), (s * .60, .23), (s * .56, .23)], -.36, .36, 'x', 'gelb'), 'klotz'); nimm(kiste(.70, .20, .02, (0, s * .655, .01), 'gummi', 0), 'klotz')
    nimm(rohr(bogen([(.36, -.64, .06), (.55, -.4, .02), (.60, 0, .02), (.55, .4, .02), (.36, .64, .06)], 3), .014, 4, 'gurt'), 'klotz'); E['klotz'] = [[0, yb, 0]] + [[q * RX[2], y, 0] for q in (1, -1) for y in RY]
    verschatten(ohne=('klotz', 'rad', 'bugrad', 'blaeser')); schreibe('transporter.glb', dict(rampe=E['rampe'], klappe=E['klappe']), E); ZF = 1.
# ====================================================================================================
# B) Transporthubschrauber: Rumpf 16,3 m, Rotor 16,2 m, Ursprung am Boden unter dem Rotormast
# ====================================================================================================
def heli():
    global KACHEL
    K0 = KACHEL; KACHEL = 3.4; E = {}   # kleinere Bleche als beim großen Flugzeug
    Rf = Rumpf([(-5.75, .03, 1.34, 1.24), (-5.68, .26, 1.52, 1.06), (-5.5, .47, 1.64, .90), (-5.15, .69, 1.76, .76), (-4.75, .86, 1.90, .67), (-4.35, .98, 2.20, .61), (-3.8, 1.08, 2.60, .57), (-3.2, 1.14, 2.80, .55), (-2.4, 1.18, 2.88, .55), (-.8, 1.18, 2.90, .55), (1.6, 1.18, 2.90, .55), (2.6, 1.15, 2.88, .60), (3.4, 1.04, 2.82, .86), (4.4, .80, 2.72, 1.24), (5.6, .56, 2.62, 1.52), (7.2, .40, 2.54, 1.72), (8.8, .28, 2.46, 1.84), (9.6, .16, 2.36, 1.94), (9.9, .04, 2.2, 2.1)], 3.0)
    Rf.eo = PchipInterpolator([-5.75, -4.9, -3.5, 2.5, 5, 9.9], [2.1, 2.3, 3.1, 3.2, 2.4, 2.1]); Rf.eu = PchipInterpolator([-5.75, -4.9, -3.5, 2.5, 5, 9.9], [2.1, 2.4, 3.6, 3.6, 2.6, 2.1])
    Y = np.concatenate([-5.75 + .012 + 2.6 * (1 - np.cos(np.linspace(0, math.pi / 2, 20))), np.linspace(-2.8, 3.0, 13), np.linspace(3.5, 9.88, 16)]); S = 'oliv'
    ru = loft([Rf.ring(y, 56) for y in Y], S); GL = baum(ru)
    kab = kiste(2.06, 3.7, 1.72, (0, .35, 1.62), 'innen', 0); tur = prisma(rr(.55, 1.62, 1.72, 1.50, .10), .9, 1.6, 'x', 'innen'); tur2 = prisma(rr(.55, 1.62, 1.72, 1.50, .10), -1.6, -.9, 'x', 'innen'); weg(ru, kab, tur, tur2); nimm(ru, 'rumpf', winkel=40)
    # Kabine: Boden, Sitzbänke mit Gurten, Lampen
    nimm(kiste(2.0, 3.6, .03, (0, .35, .78), 'boden', 0))
    for y, d in ((-1.18, 1), (1.98, -1)): nehmt([kiste(1.9, .42, .05, (0, y + d * .22, 1.18), 'gurt', .015), kiste(1.9, .05, .62, (0, y, 1.55), 'gurt', .015)] + [kiste(.04, .40, .38, (x, y + d * .22, .98), 'stahl', 0) for x in (-.9, -.3, .3, .9)] + [kiste(.05, .012, .6, (x, y + d * .034, 1.55), 'schwarz', 0) for x in (-.72, -.48, -.12, .12, .48, .72)])
    # ---- Aufbau: Getriebeverkleidung, zwei Triebwerke mit Einlauf und Auspuff ----
    au = Rumpf([(-3.35, .06, 2.86, 2.70), (-3.0, .42, 3.06, 2.6), (-2.2, .66, 3.42, 2.6), (-1.2, .74, 3.62, 2.6), (0, .76, 3.66, 2.6), (1.2, .70, 3.54, 2.6), (2.4, .56, 3.28, 2.6), (3.6, .38, 3.02, 2.6), (4.8, .18, 2.80, 2.6), (5.2, .04, 2.68, 2.6)], 2.7); a = loft([au.ring(y, 32) for y in -3.35 + 8.55 * (1 - np.cos(np.linspace(.03, math.pi - .03, 24))) / 2], S); GA = baum(a); nimm(a, winkel=50)
    for y in (-2.55, -2.35, -2.15): nimm(auflage(GA, 'v', rr(0, float(au.o(y)) - .12, .5, .06, .02), 'schwarz', .008, .2))
    tr = Rumpf([(-1.55, .27, 3.38, 2.84), (-1.3, .33, 3.44, 2.78), (-.6, .37, 3.48, 2.74), (.6, .38, 3.48, 2.74), (1.5, .36, 3.44, 2.76), (2.1, .31, 3.38, 2.82)], 2.4); tr.w = (lambda f: lambda y: f(y))(tr.w); R = [[(x + .86, y, z) for x, y, z in tr.ring(y, 28)] for y in (-1.55, -1.45, -1.3, -.9, -.4, .3, .9, 1.5, 1.85, 2.1)]; g = loft(R, S, (False, False)); GN = baum(g); nimm(g, spiegel=True, winkel=50)
    M = Matrix.Translation((.86, 0, 3.11)); nehmt([dreh([(.27, -1.55), (.262, -1.60), (.235, -1.60), (.21, -1.5), (.20, -1.15), (0, -1.1)], n=24, m=['stahl', 'schwarz'], mi=[0, 0, 0, 1, 1], folge=-1), dreh([(0, -1.62), (.07, -1.56), (.10, -1.40), (.10, -1.1)], n=16, m='dunkelgrau', folge=1)], spiegel=True, orte=[M], winkel=50); nimm(loft([[(.86 + (x - .86) * f, y, 3.11 + (z - 3.11) * f) for x, _, z in R[0]] for y, f in ((-1.55, 1), (-1.56, .95), (-1.50, .80))], 'dunkelgrau', (False, False)), spiegel=True)
    aus = [(.86, 2.1, 3.10), (.93, 2.45, 3.12), (1.06, 2.75, 3.15), (1.22, 2.98, 3.18)]; nimm(loft([[(x + r * math.cos(TAU * i / 20) * (1 - .4 * k / 3), y + r * .45 * math.cos(TAU * i / 20) * -k / 3, z + r * math.sin(TAU * i / 20)) for i in range(20)] for k, ((x, y, z), r) in enumerate(zip(aus, (.28, .27, .25, .24)))] + [[(x + r * math.cos(TAU * i / 20) * (1 - .4 * k / 3), y + r * .45 * math.cos(TAU * i / 20) * -k / 3, z + r * math.sin(TAU * i / 20)) for i in range(20)] for k, ((x, y, z), r) in reversed(list(enumerate(zip(aus, (.0, .21, .22, .222)))))], ['heiss', 'russ'], (False, False), mi=lambda k, i: 0 if k < 3 else 1), spiegel=True, winkel=50)
    nehmt([band(GN, '+x', rr(-.1, 3.12, 1.3, .44, .06), .014, 'fuge', .005, .25), band(GN, '+x', rr(1.35, 3.12, .7, .4, .05), .012, 'fuge', .005, .25)], spiegel=True); [nimm(auflage(GA, s, rr(y, 3.25, .30, .16, .03), 'schwarz', .006, .2)) for s in ('+x', '-x') for y in (2.5, 2.9)]
    # ---- Seitenleitwerk, Höhenleitwerk ----
    fv = lambda t: (lerp(7.7, 9.45, t), lerp(9.75, 10.30, t), lerp(2.15, 4.55, t)); fin = loft([[(w * (b - a), lerp(a, b, u), z) for u, w in profil(10, lerp(.17, .18, t), 0)] for t in np.linspace(0, 1, 8) for a, b, z in [fv(t)]], S, (False, True), lambda p, k, i: (p[1], p[2])); GF = baum(fin); nimm(fin, winkel=40)
    for s in ('+x', '-x'): nimm(band(GF, s, [(lerp(*fv(t)[:2], .72), fv(t)[2]) for t in (.25, .6, .97)], .02, 'fuge', .005, .4, False)); nimm(auflage(GF, s, [(8.86, 3.13), (9.54, 3.13), (9.54, 3.583), (8.86, 3.583)], 'bild', .010, .2, lambda a, b: ((a - 8.86) / .68 * .75, .5 + (b - 3.13) / .453 * .5)))
    nimm(loft([[(x, 8.75 + .06 * x + u * lerp(1.15, .85, x / 2.15), 2.02 + w * lerp(1.15, .85, x / 2.15)) for u, w in profil(9, .13, 0)] for x in (0, .3, .8, 1.4, 1.9, 2.1, 2.15)], S, (False, True), lambda p, k, i: (p[1], p[0])), spiegel=True, winkel=40)
    E['heck'] = [-.52, 9.98, 4.32]; nehmt([zyl((0, 9.98, 4.32), (-.46, 9.98, 4.32), .13, .10, 16, S, .02), dreh([(0, -.24), (.14, -.22), (.21, -.10), (.21, .10), (.14, .22), (0, .24)], (0, 9.98, 4.32), (1, 0, 0), 18, S)])
    # ---- Cockpit: Frontscheiben, Seitenfenster, Türen ----
    vo = [[(.05, 2.02), (.62, 1.98), (.70, 2.56), (.05, 2.62)]]; un = [[(.16, 1.02), (.50, 1.08), (.56, 1.44), (.18, 1.40)]]
    for q in (1, -1):
        for P, r in ((vo[0], .06), (un[0], .08)): Q = runde([(q * a, b) for a, b in P][::q], r); nimm(auflage(GL, 'v', Q, 'glas', .008, .12), winkel=50); nimm(band(GL, 'v', Q, .035, 'dunkelgrau', 0, .12, hoch=.014), winkel=50)
        s = '+x' if q > 0 else '-x'
        for P in ([(-4.32, 1.92), (-3.92, 1.90), (-3.72, 2.42), (-3.98, 2.38)], [(-3.62, 1.52), (-2.72, 1.52), (-2.72, 2.44), (-3.42, 2.44)], [(-4.45, 1.05), (-3.95, 1.0), (-3.95, 1.36), (-4.40, 1.40)]): Q = runde(P, .07); nimm(auflage(GL, s, Q, 'glas', .008, .14), winkel=50); nimm(band(GL, s, Q, .032, 'dunkelgrau', 0, .14, hoch=.012), winkel=50)
        nimm(band(GL, s, runde([(-3.72, .86), (-2.58, .86), (-2.58, 2.56), (-3.50, 2.56), (-3.72, 1.6)], .10), .02, 'fuge', .006, .2)); nimm(auflage(GL, s, rr(-2.74, 1.30, .14, .04, .01), 'schwarz', .012, .2))
        nimm(band(GL, s, [(-.45, 2.47), (2.95, 2.47)], .05, 'dunkelgrau', 0, .3, False, hoch=.035)); nimm(band(GL, s, [(-.45, .80), (2.95, .80)], .05, 'dunkelgrau', 0, .3, False, hoch=.035)); nimm(band(GL, s, rr(.55, 1.62, 1.80, 1.58, .13), .045, 'dunkelgrau', 0, .3, hoch=.016))
        nimm(auflage(GL, s, rr(-1.62, 1.98, .62, .62, .08), 'glas', .008, .2)); nimm(band(GL, s, rr(-1.62, 1.98, .66, .66, .10), .035, 'dunkelgrau', 0, .2, hoch=.014))
        for y, z, b, h in ((3.6, 2.2, .5, .36), (4.7, 2.15, .5, .3), (6.3, 2.15, .6, .26), (-2.2, 1.1, .4, .3), (3.4, 1.35, .4, .3), (-5.15, 1.45, .4, .34)): nimm(band(GL, s, rr(y, z, b, h, .04), .012, 'fuge', .005, .2)); [nimm(auflage(GL, s, rr(y + u * (b / 2 - .04), z + v * (h / 2 - .04), .022, .022, .011, 2), 'dunkelgrau', .007, .2)) for u in (-1, 1) for v in (-1, 1)]
        nimm(auflage(GL, s, [(3.15, 1.70), (3.71, 1.70), (3.71, 1.84), (3.15, 1.84)], 'bild', .009, .3, lambda a, b, q=q: ((.5 + q * (a - 3.43) / .56) * .375, .375 + (b - 1.70) / .14 * .094)))
        a_ = wurf(GL, 'v', q * .30, 1.93, .01); b_ = wurf(GL, 'v', q * .46, 2.40, .025); nimm(zyl(a_, b_, .010, .007, 6, 'schwarz'))
    nimm(kiste(.30, .20, .26, (0, -5.50, 1.0), 'dunkelgrau', .06, 2)); nimm(dreh([(0, -.16), (.10, -.13), (.15, 0), (.10, .13), (0, .15)], (0, -5.55, .84), (0, 0, 1), 16, 'schwarz'), winkel=60)   # Sensorkugel
    # Schiebetüren (je Seite ein eigenes Teil, gleiten nach hinten)
    for s, q, nm in (('+x', 1, 'tuer_l'), ('-x', -1, 'tuer_r')):
        o = auflage(GL, s, rr(.55, 1.62, 1.76, 1.54, .11), S, .030, .25); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .035; m.offset = -1; nimm(o, nm, winkel=40)
        for y in (.12, .98): nimm(auflage(GL, s, rr(y, 1.86, .66, .66, .09), 'glas', .036, .2), nm); nimm(band(GL, s, rr(y, 1.86, .70, .70, .11), .035, 'dunkelgrau', .0, .2, hoch=.044), nm)
        nimm(auflage(GL, s, rr(-.18, 1.36, .05, .22, .02), 'schwarz', .05, .2), nm)
    # ---- Fahrwerk ----
    E['raeder'] = [[1.36, -.95, .33], [-1.36, -.95, .33], [0, 7.05, .28]]
    nehmt([zyl((1.06, -.95, 1.50), (1.34, -.95, .94), .075, None, 14, S, .01), zyl((1.32, -.95, 1.02), (1.355, -.95, .92), .085, None, 14, 'dunkelgrau', .01), zyl((1.335, -.95, .96), (1.36, -.95, .36), .05, None, 14, 'chrom', .01), zyl((1.04, .55, .62), (1.34, -.90, .36), .06, .05, 12, S, .01), zyl((1.18, -.95, .33), (1.50, -.95, .33), .04, None, 10, 'stahl'), kiste(.14, .30, .10, (1.05, .60, .62), S, .03), prisma([(-1.30, 1.26), (-.60, 1.26), (-.70, 1.52), (-1.20, 1.52)], 1.0, 1.25, 'x', S)], spiegel=True)
    def rad(r, b, ort): f = .52 * r; h = b / 2; pr = [(f * .3, -h * .4), (f * .95, -h * .7), (f, -h * .78), (r * .82, -h), (r * .95, -h * .8), (r, -h * .36), (r * .975, -h * .30), (r * .975, h * .30), (r, h * .36), (r * .95, h * .8), (r * .82, h), (f, h * .78), (f * .95, h * .7), (f * .3, h * .4), (0, h * .4)]; o = dreh([(0, -h * .4)] + pr, ort, (1, 0, 0), 22, ['felge', 'gummi', 'gummi2'], [0, 0, 0, 1, 1, 1, 2, 2, 2, 1, 1, 1, 0, 0, 0]); nimm(o, winkel=40)
    for p in E['raeder']: rad(p[2], .24 if p[2] > .3 else .17, p)
    nehmt([zyl((0, 6.35, 1.62), (0, 7.03, .36), .075, .06, 12, S, .01), zyl((0, 7.10, 1.70), (0, 7.05, .46), .06, None, 12, 'chrom'), kiste(.10, .16, .30, (0, 7.05, .36), 'dunkelgrau', .03)])
    # Trittstufen, Antennen, Drahtschneider, Seilwinde, Haken
    nehmt([kiste(.22, .30, .03, (1.26, -2.95, .66), 'dunkelgrau', .01), kiste(.05, .05, .25, (1.18, -2.85, .74), 'dunkelgrau', .01)], spiegel=True); nehmt([zyl((0, 4.2, 2.72), (0, 4.45, 3.12), .02, .008, 8, 'dunkelgrau'), zyl((.25, 6.6, 1.68), (.25, 6.9, 1.25), .018, .008, 8, 'dunkelgrau'), kiste(.03, .30, .26, (0, 5.7, 2.72), S, .012), kiste(.03, .26, .22, (.3, -2.0, .47), S, .012), prisma([(-3.75, 2.62), (-3.35, 2.80), (-3.62, 3.10)], -.015, .015, 'x', 'dunkelgrau'), prisma([(-5.1, .82), (-4.7, .70), (-5.0, .42)], -.015, .015, 'x', 'dunkelgrau')])
    nehmt([zyl((1.30, -.15, 2.98), (1.30, .35, 2.98), .12, None, 16, 'olivteil', .03), zyl((.95, .10, 3.0), (1.34, .10, 3.0), .05, None, 10, 'olivteil'), zyl((1.30, -.18, 2.92), (1.30, -.18, 2.62), .008, None, 5, 'stahl')])
    # ---- Rotorkopf und Blätter (Teil „nabe“ und „blattrotor“ um die Hochachse) ----
    z = 4.02; E['rotor'] = [0, 0, z]; nehmt([zyl((0, 0, 3.5), (0, 0, 3.78), .20, .17, 18, 'dunkelgrau', .02)]); nehmt([zyl((0, 0, 3.55), (0, 0, z + .12), .085, None, 16, 'stahl'), dreh([(.0, -.04), (.30, -.04), (.33, -.01), (.33, .02), (.0, .02)], (0, 0, 3.72), (0, 0, 1), 24, 'stahl'), dreh([(0, -.09), (.20, -.09), (.24, -.05), (.24, .06), (.16, .12), (0, .14)], (0, 0, z), (0, 0, 1), 20, 'dunkelgrau')], 'nabe')
    for k in range(4):
        R4 = Matrix.Rotation(k * math.pi / 2, 4, 'Z'); nimm(kiste(.62, .20, .11, (.46, 0, z), 'dunkelgrau', .03), 'nabe', orte=[R4]); nimm(zyl((.30, .10, 3.74), (.52, .20, z - .03), .018, None, 8, 'stahl'), 'nabe', orte=[R4]); nimm(zyl((.22, -.20, z + .02), (.74, -.17, z + .02), .045, None, 10, 'stahl', .01), 'nabe', orte=[R4]); nimm(kiste(.16, .22, .13, (.78, 0, z), 'stahl', .03), 'nabe', orte=[R4])
    # Blatt: x nach außen, Gelenk bei x = 0,45, Pfeilung an der Spitze, 12 Grad Verwindung
    X = [.42, .62, .82, 1.05, 1.35, 2.2, 3.2, 4.2, 5.2, 6.2, 7.0, 7.2, 7.45, 7.62]; R = []
    for x in X:
        r = x + .45; c = .54 if x > 1.2 else lerp(.16, .54, max(0, (x - .62) / .73)); sp = max(0, x - 7.0) * .55; tw = math.radians(10 - 12 * r / 8.1); dc = .10 if x > 1 else .32 - .22 * max(0, (x - .62)) / .5; R.append([(x, sp + (u - .27) * c * math.cos(tw) + w * c * math.sin(tw), -(u - .27) * c * math.sin(tw) + w * c * math.cos(tw)) for u, w in profil(7, dc, .01)])
    nimm(loft(R, ['blatt', 'blattspitze'], mi=lambda k, i: 1 if k > 10 else 0), 'blatt', winkel=50); E['gelenk'] = .45; E['radius'] = 8.07
    # Heckrotor: dreht um x, vier Blätter
    nimm(dreh([(0, -.10), (.10, -.10), (.12, -.04), (.12, .06), (0, .09)], (0, 0, 0), (-1, 0, 0), 14, 'dunkelgrau'), 'heckrotor')
    for k in range(4):
        P = []
        for r in (.10, .30, .42, .8, 1.2, 1.55, 1.64): c = .10 if r < .35 else .25; tw = math.radians(12 - 6 * r); P.append([(-(w * c * math.cos(tw) + (u - .3) * c * math.sin(tw)), (u - .3) * c * math.cos(tw) - w * c * math.sin(tw), r) for u, w in profil(5, .13 if r > .35 else .5, 0)])
        nimm(loft(P, ['blatt', 'blattspitze'], mi=lambda k, i: 1 if k > 4 else 0), 'heckrotor', orte=[Matrix.Rotation(k * math.pi / 2, 4, 'X')], winkel=50)
    E['lampen'] = [['land', .35, -4.55, .60, 0, -1, -.28, .10], ['rot', 1.27, -.95, 1.40, .8, -.6, 0, .035], ['gruen', -1.27, -.95, 1.40, -.8, -.6, 0, .035], ['weiss', 0, 10.32, 4.5, 0, 1, 0, .035], ['blitz', 0, 4.9, 2.85, 0, .2, 1, .045], ['blitz', 0, 2.4, .57, 0, 0, -1, .045], ['innen', 0, .4, 2.42, 0, 0, -1, .07]]
    nimm(dreh([(0, .06), (.08, .05), (.115, 0), (.12, -.05), (.105, -.05), (.10, -.01)], (.35, -4.50, .60), (0, 1, .28), 16, ['dunkelgrau', 'chrom'], [0, 0, 0, 0, 1], folge=-1)); [nimm(dreh([(0, 0), (.055, 0), (.05, .05), (0, .07)], p, d, 10, 'rot')) for p, d in (((0, 4.9, 2.68), (0, 0, 1)), ((0, 2.4, .60), (0, 0, -1)))]
    verschatten(weite=2.2, ohne=('blatt', 'nabe', 'heckrotor')); schreibe('heli.glb', {}, E); KACHEL = K0
# ====================================================================================================
# C) Flugplatz: Halle mit gebackenem Innenlicht, Kontrollturm, Fluchtlichtmast, Randlampe, Zaun, Tankwagen, Beiwerk
#    Örtliche Lage: Bahn entlang y mit Mitte x = 0; Halle links mit Tor nach +x, Turm rechts
# ====================================================================================================
def gitter(a, b, c, nu, nv, m, uv=None):
    """ebenes Netz: Ecke a, Kanten b und c, nu × nv Felder"""
    a, b, c = Vector(a), Vector(b), Vector(c); V = [a + b * (i / nu) + c * (j / nv) for j in range(nv + 1) for i in range(nu + 1)]; F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    U = [uv(V[i]) for f in F for i in f] if uv else None; return netz(V, F, m, None, U)
def stab(p0, p1, b, h=None, m='traeger'):
    """Vierkant zwischen zwei Punkten, 12 Dreiecke"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; u, w, _ = rahmen_(d); h = h or b; V = [p + u * x * b / 2 + w * y * h / 2 for p in (p0, p1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return richten(netz(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m))
def beleuchten(lampen, k, knoten, farbe=(1., .74, .46), grund=.35, weite=14.):
    """Innenlicht je Ecke: Summe der Lampen mit Sichtprüfung, dazu weiches Streulicht aus der Öffnung des Raums"""
    L = [t for t in ALLE if t['k'] == knoten]; V = np.concatenate([t['P'] for t in L]); T = BVHTree.FromPolygons(V.tolist(), np.arange(len(V)).reshape(-1, 3).tolist()); La = [Vector(l) for l in lampen]
    for t in L:
        K = np.round(np.concatenate([t['P'], t['N'] * 5], 1), 3); _, ei, zu = np.unique(K, axis=0, return_index=True, return_inverse=True); A = np.zeros(len(ei))
        for j, e in enumerate(ei):
            n = Vector(t['N'][e]); o = Vector(t['P'][e]) + n * .05; s = q = 0.
            for l in La:
                d = l - o; r = d.length; d /= r; c = d.dot(n)
                sicht = T.ray_cast(o, d, r - .35)[0] is None
                if sicht: s += max(c, 0) * max(d.z, .12) / (r * r); q += 1 / (r * r + 30)
            A[j] = k * (s + grund * q)
        t['L'] = A[zu.ravel()][:, None] * np.array(farbe)
def kiste0(b, t, h, ort, m, rot=None): return kiste(b, t, h, ort, m, 0, 1, rot)

def platz():
    E = {}
    # ---------- Halle: x −120 … −80, y 32 … 92, Traufe 15 m, First 19 m, Tor 54 × 13 m nach +x ----------
    X0, X1, Y0, Y1, TR, FI = -120., -80., 32., 92., 15., 19.; YM = (Y0 + Y1) / 2; dachz = lambda y: FI - (FI - TR) * abs(y - YM) / ((Y1 - Y0) / 2); TA, TB, TH = 35., 89., 13.; H = 'halle'; ha = lambda o, **k: nimm(o, H, **k)
    for y, s in ((Y0, -1), (Y1, 1)): ha(gitter((X0, y, 0), (X1 - X0, 0, 0), (0, 0, TR), 10, 4, 'blech') if s < 0 else gitter((X1, y, 0), (X0 - X1, 0, 0), (0, 0, TR), 10, 4, 'blech')) ; ha(gitter((X1 - .2, y - s * .35, 0), (X0 - X1 + .4, 0, 0), (0, 0, TR - .2), 14, 6, 'innenwand') if s < 0 else gitter((X0 + .2, y - s * .35, 0), (X1 - X0 - .4, 0, 0), (0, 0, TR - .2), 14, 6, 'innenwand')); [ha(stab((x, y - s * .55, 0), (x, y - s * .55, TR), .35, .5)) for x in np.arange(X0 + .4, X1 + .1, 7.92)]; ha(kiste0(X1 - X0 + .2, .12, .5, ((X0 + X1) / 2, y + s * .06, .25), 'beton2')); [ha(kiste0(5., .08, 1.5, (x, y + s * .06, 11.6), 'fenster')) for x in np.arange(X0 + 6, X1 - 2, 7.92)]
    for q, x, st, u in ((-1, X0, 'blech', 1), (1, X0 + .35, 'innenwand', -1)):   # Rückwand außen und innen als Giebel
        n = 20; ys = np.linspace(Y0, Y1, n + 1); V = [(x, y, z * dachz(y)) for z in np.linspace(0, 1, 8) for y in ys]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(7) for i in range(n)]; o = netz(V, F, st); D = Vector((q, 0, 0))
        if o.data.polygons[0].normal.dot(D) < 0: o.data.flip_normals()
        ha(o)
    for q, zz in ((1, .18), (-1, 0)):   # Dach außen und innen
        for a, b in ((Y0 - .6, YM), (YM, Y1 + .6)):
            o = gitter((X0 - .4, a, dachz(a) + zz), (X1 - X0 + .9, 0, 0), (0, b - a, dachz(b) - dachz(a)), 10, 6, 'dach' if q > 0 else 'innenwand', lambda p: (p.x / KACHEL, p.y / KACHEL))
            if o.data.polygons[0].normal.z * q < 0: o.data.flip_normals()
            ha(o)
        for x in np.arange(X0 + 5, X1 - 2, 6.6) if q > 0 else (): [ha(kiste0(1.3, 7., .10, (x, YM + s * 15, dachz(YM + 15) + .26), 'fenster', Matrix.Rotation(-s * math.atan2(FI - TR, 30), 4, 'X'))) for s in (-1, 1)]
    # Giebel über dem Tor, Torpfosten, Traufe
    ys = [Y0, TA, *np.linspace(TA, TB, 13)[1:-1], TB, Y1]
    for x, q, st in ((X1, 1, 'blech'), (X1 - .4, -1, 'innenwand')):
        V = [(x, y, z) for y in ys for z in (TH, dachz(y))] + [(x, y, z) for y in (Y0, TA, TB, Y1) for z in (0, TH)]; n = len(ys) * 2; F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(ys) - 1)] + [(n, n + 2, n + 3, n + 1), (n + 4, n + 6, n + 7, n + 5)]; o = netz(V, F, st)
        for p in o.data.polygons:
            if p.normal.x * q < 0: p.flip()
        ha(o)
    ha(kiste0(.5, TB - TA + .4, .5, (X1 - .2, YM, TH - .15), 'dunkelgrau')); [ha(kiste0(.5, .5, TH, (X1 - .2, y, TH / 2), 'dunkelgrau')) for y in (TA, TB)]; [ha(kiste0(.52, .52, .35, (X1 - .2, y, z), 'gelb')) for y in (TA, TB) for z in (.3, 1.0, 1.7)]
    ha(stab((X1 + .9, Y0 - 9.6, TH + .35), (X1 + .9, Y1 + 9.6, TH + .35), 1.9, .5, 'blech2')); [ha(stab((X1 + .9, y, 0), (X1 + .9, y, TH + .1), .3, .3)) for y in (Y0 - 9.4, Y1 + 9.4)]
    for s, ye in ((-1, Y0), (1, Y1)):   # aufgeschobene Torblätter, je drei hintereinander
        for k in range(3):
            x = X1 + .35 + .52 * k; yc = ye + s * (4.2 - 1.3 * k) - s * 1.; ha(kiste0(.22, 9., TH - .15, (x, yc, TH / 2), 'blech2')); [ha(kiste0(.05, 1.6, 1.1, (x + .12, yc + d, 6.5), 'fenster')) for d in (-2.9, 0, 2.9)] if k == 2 else None; [ha(kiste0(.05, 9., .10, (x + .13, yc, z), 'dunkelgrau')) for z in (.3, 4.3, 8.6, 12.6)] if k == 2 else None
    # Tragwerk: Binder quer (entlang y), Pfetten, Lampen
    for x in np.arange(X0 + 4, X1 - .5, 7.4):
        n = 20; Yb = np.linspace(Y0 + .5, Y1 - .5, n + 1); ha(stab((x, Y0 + .5, TR - 1.1), (x, Y1 - .5, TR - 1.1), .22, .22)); [ha(stab((x, a, dachz(a) - .35), (x, b, dachz(b) - .35), .22, .22)) for a, b in ((Y0 + .5, YM), (YM, Y1 - .5))]
        for i in range(n): a, b = Yb[i], Yb[i + 1]; ha(stab((x, a, TR - 1.1 if i % 2 else dachz(a) - .35), (x, b, dachz(b) - .35 if i % 2 else TR - 1.1), .11))
    for y in np.linspace(Y0 + 4, Y1 - 4, 9): ha(stab((X0 + .4, y, dachz(y) - .2), (X1 - .4, y, dachz(y) - .2), .14, .2))
    LP = [(x, y, 13.3) for x in np.arange(X0 + 5, X1 - 2, 7.6) for y in np.arange(Y0 + 5, Y1, 8.33)]; E['hallenlampen'] = [list(map(float, p)) for p in LP]
    for x, y, z in LP: ha(dreh([(0, .55), (.12, .5), (.16, .25), (.42, 0), (.40, 0), (.14, .22)], (x, y, z), (0, 0, 1), 10, 'dunkelgrau', folge=-1)); ha(stab((x, y, z + .5), (x, y, 14.1 if abs(y - YM) > 25 else 15.4), .03, None, 'kabel'))
    ha(gitter((X0 + .2, Y0 + .2, .03), (X1 - X0 + .2, 0, 0), (0, Y1 - Y0 - .4, 0), 20, 30, 'estrich'))
    for y in (YM - .08, YM - 14, YM + 14): ha(gitter((X0 + 3, y, .038), (X1 - X0 - 3.5, 0, 0), (0, .16, 0), 12, 1, 'gelb'))
    # US-Flagge an der Rückwand, Büros auf zwei Ebenen, Regale, Werkbänke, Arbeitsbühne, Wagen, Kisten
    fy, fz, fb, fh = 53.5, 5.2, 13.5, 7.1; ha(gitter((X0 + .55, fy, fz), (0, fb, 0), (0, 0, fh), 14, 8, 'bild', lambda p: ((p.y - fy) / fb * .75, .5 + (p.z - fz) / fh * .5))); ha(stab((X0 + .52, fy - .3, fz + fh + .05), (X0 + .52, fy + fb + .3, fz + fh + .05), .08, None, 'stahl'))
    ha(kiste0(5., 13., 6.2, (X0 + 3., Y1 - 7.2, 3.1), 'innenwand')); ha(kiste0(5.3, 13.3, .2, (X0 + 3., Y1 - 7.2, 6.3), 'traeger')); [ha(kiste0(.06, 1.8, 1.1, (X0 + 5.52, Y1 - 12 + 2.4 * i, z), 'fenster')) for i in range(5) for z in (1.7, 4.7)]; [ha(stab((X0 + 5.5, y, 6.4), (X0 + 5.5, y, 7.4), .05, None, 'gelb')) for y in np.arange(Y1 - 13.7, Y1 - .5, 1.6)]; ha(stab((X0 + 5.5, Y1 - 13.7, 7.4), (X0 + 5.5, Y1 - .7, 7.4), .06, None, 'gelb'))
    R = np.random.default_rng(4)
    for k in range(5):
        y = Y0 + 2.6 + k * 3.1; [ha(stab((X0 + .8 + d, y + e, 0), (X0 + .8 + d, y + e, 3.6), .08, None, 'blau')) for d in (0, 1.) for e in (-1.4, 1.4)]
        for z in (.25, 1.4, 2.55): ha(kiste0(1.05, 2.8, .06, (X0 + 1.3, y, z), 'traeger')); [ha(kiste0(.8, .7, h, (X0 + 1.3, y + d, z + .03 + h / 2), R.choice(['holz', 'olivteil', 'dunkelgrau', 'plane']))) for d in (-.9, 0, .9) for h in [R.uniform(.4, .95)] if R.random() < .85]
    for x in (X0 + 9, X0 + 14, X0 + 19): ha(kiste0(3.6, .9, .08, (x, Y0 + 1.6, .95), 'holz')); [ha(kiste0(.8, .8, .8, (x + d, Y0 + 1.6, .45), 'blau')) for d in (-1.2, 1.2)]; ha(kiste0(3.6, .05, 1.2, (x, Y0 + 1.1, 1.7), 'dunkelgrau'))
    for x, y, m in ((-97, 41, 'rot'), (-93, 84, 'rot'), (-101, 80, 'blau'), (-90, 38, 'gelb')): ha(kiste(1.3, .65, .95, (x, y, .62), m, .03)); [ha(zyl((x + a, y + b - .04, .09), (x + a, y + b + .04, .09), .09, None, 8, 'gummi')) for a in (-.5, .5) for b in (-.25, .25)]; [ha(kiste0(1.2, .02, .02, (x, y - .335, z), 'chrom')) for z in (.4, .6, .8, .98)]
    for q in (0, 1):   # fahrbare Arbeitsbühnen mit Treppe
        x, y = (-101, 50) if q else (-99, 73); [ha(stab((x + a, y + b, 0), (x + a, y + b, 4.4), .08, None, 'gelb')) for a in (-1.4, 1.4) for b in (-1, 1)]; ha(kiste0(3., 2.2, .08, (x, y, 3.4), 'traeger')); [ha(stab((x - 1.4, y + b, z), (x + 1.4, y + b, z), .05, None, 'gelb')) for b in (-1, 1) for z in (3.9, 4.4, 1.7)]; [ha(kiste0(.28, .9, .04, (x + 1.6 + .28 * i, y, 3.2 - .34 * i), 'traeger')) for i in range(9)]; [ha(stab((x + 1.45, y + b, 3.4), (x + 4.2, y + b, .1), .10, .05, 'gelb')) for b in (-.48, .48)]; [ha(stab((x + 1.45, y + b, 4.3), (x + 4.2, y + b, 1.0), .05, None, 'gelb')) for b in (-.48, .48)]
    ha(auflage(BVHTree.FromPolygons([(X1 + .0, Y0, TH), (X1, Y1, TH), (X1, Y1, 20), (X1, Y0, 20)], [(0, 1, 2, 3)]), '+x', [(YM - 6, 14.6), (YM + 6, 14.6), (YM + 6, 16.47), (YM - 6, 16.47)], 'bild', .03, 2., lambda a, b: ((a - YM + 6) / 12, .160 + (b - 14.6) / 1.87 * .156)))
    [ha(kiste(.4, .9, .5, (X1 + .3, y, TH + 1.35), 'dunkelgrau', .05)) for y in np.linspace(TA + 4, TB - 4, 5)]; E['torlampen'] = [[X1 + .55, float(y), TH + 1.3] for y in np.linspace(TA + 4, TB - 4, 5)]

    # ---------- Kontrollturm bei (62, 40) ----------
    tx, ty = 62., 40.; t_ = lambda o, **k: nimm(o, 'turm', **k)
    t_(kiste(6.2, 6.2, 22, (tx, ty, 11), 'beton', .12)); [t_(kiste0(.35, 2.2, 21, (tx + s * 3.12, ty, 10.6), 'beton2')) for s in (-1, 1)]; [t_(kiste0(2.2, .35, 21, (tx, ty + s * 3.12, 10.6), 'beton2')) for s in (-1, 1)]; [t_(kiste0(6.28, 6.28, .06, (tx, ty, z), 'beton2')) for z in np.arange(2.75, 22, 2.75)]; [t_(kiste0(.1, 1.1, 1.3, (tx + s * 3.32, ty, z), 'fenster')) for s in (-1, 1) for z in (5.2, 9.0, 12.8, 16.6)]
    okt = lambda r, z, d=22.5: [(tx + r * math.cos(math.radians(d + 45 * i)), ty + r * math.sin(math.radians(d + 45 * i)), z) for i in range(8)]
    t_(loft([okt(3.3, 20.4), okt(5.6, 22.0), okt(5.9, 22.05), okt(5.9, 22.35), okt(3.9, 22.36)], 'beton'), winkel=20); t_(loft([okt(4.05, 22.35), okt(4.15, 23.35), okt(4.22, 23.36)], 'blech2', (False, False)), winkel=20)
    t_(loft([okt(4.12, 23.35), okt(4.95, 26.3)], 'fenster', (False, False)), winkel=20); [t_(stab(a, b, .13, .16, 'dunkelgrau')) for a, b in zip(okt(4.16, 23.35), okt(4.99, 26.3))]; [t_(stab(Vector(a).lerp(Vector(a2), .5), Vector(b).lerp(Vector(b2), .5), .06, .10, 'dunkelgrau')) for a, a2, b, b2 in zip(okt(4.15, 23.35), okt(4.15, 23.35)[1:] + okt(4.15, 23.35)[:1], okt(4.98, 26.3), okt(4.98, 26.3)[1:] + okt(4.98, 26.3)[:1])]
    t_(loft([okt(4.9, 26.25), okt(5.75, 26.4), okt(5.85, 26.75), okt(5.7, 26.95), okt(1., 27.2)], 'blech2', (True, True)), winkel=20)
    for z in (22.9, 23.4): O = okt(5.75, z); [t_(stab(O[i], O[(i + 1) % 8], .05, None, 'stahl')) for i in range(8)]
    for i in range(24): a = math.radians(22.5 + 15 * i); r = 5.75 * math.cos(math.radians(22.5)) / math.cos(math.radians((15 * i) % 45 - 22.5)); t_(stab((tx + r * math.cos(a), ty + r * math.sin(a), 22.35), (tx + r * math.cos(a), ty + r * math.sin(a), 23.4), .04, None, 'stahl'))
    t_(dreh([(0, 0), (.5, 0), (.5, .7), (.78, 1.0), (.95, 1.5), (.85, 2.05), (.5, 2.4), (0, 2.5)], (tx + 1.6, ty + .8, 27.1), (0, 0, 1), 20, 'weiss'), winkel=50); [t_(zyl((tx + a, ty + b, 27), (tx + a, ty + b, 27 + h), .04, .015, 6, 'stahl')) for a, b, h in ((-2.2, 1.4, 4.2), (-1.6, -1.8, 3.1), (.6, -2.4, 5.2), (2.6, -1.4, 2.6), (-3, -.4, 2.2))]; t_(dreh([(0, 0), (.14, 0), (.13, .22), (0, .28)], (tx - .2, ty, 27.2), (0, 0, 1), 10, 'rot')); E['turmlampe'] = [tx - .2, ty, 27.45]
    t_(kiste(17, 12, 6.6, (tx + 6.5, ty + 7, 3.3), 'beton', .1)); t_(kiste0(17.5, 12.5, .35, (tx + 6.5, ty + 7, 6.75), 'blech2')); [t_(kiste0(1.6, .1, 1.35, (tx + x, ty + .98, z), 'fenster')) for x in (.4, 3.2, 6, 8.8, 11.6, 14) for z in (1.9, 5.0) if not (x == .4)]; [t_(kiste0(.1, 1.6, 1.35, (tx - 2.02, ty + y, z), 'fenster')) for y in (4.6, 7.2, 9.8) for z in (1.9, 5.0)]; [t_(kiste(2.2, 1.6, 1.1, (tx + x, ty + 8, 7.45), 'traeger', .05)) for x in (3, 8, 12)]
    # ---------- Fluchtlichtmast (22 m), Randlampe, Zaunfeld (12 m) ----------
    m_ = lambda o, **k: nimm(o, 'mast', **k); m_(zyl((0, 0, 0), (0, 0, 21.6), .24, .10, 12, 'traeger')); m_(kiste(.9, .9, .5, (0, 0, .25), 'beton2', .06)); m_(kiste(.28, .16, .5, (0, -.24, 1.4), 'dunkelgrau', .02)); m_(stab((0, -1.9, 21.5), (0, 1.9, 21.5), .10)); m_(stab((0, -1.9, 20.7), (0, 1.9, 20.7), .10))
    E['mastlampen'] = []
    for z in (21.5, 20.7):
        for y in (-1.5, -.5, .5, 1.5): m_(kiste(.24, .56, .44, (.22, y, z), 'dunkelgrau', .05, 1, ry(38))); m_(kiste(.03, .46, .34, (.33, y, z - .085), 'chrom', 0, 1, ry(38))); E['mastlampen'].append([.36, y, z - .10])
    l_ = lambda o, **k: nimm(o, 'randlampe', **k); l_(dreh([(0, 0), (.16, 0), (.15, .03), (.05, .05), (.035, .06), (.035, .22), (.075, .24), (.085, .27), (.085, .30), (0, .30)], n=12, achse=(0, 0, 1), m=['gelb', 'dunkelgrau'], mi=[0, 0, 0, 0, 0, 1, 1, 1, 1])); l_(dreh([(.07, .30), (.078, .33), (.07, .39), (.045, .43), (0, .44)], n=12, achse=(0, 0, 1), m='chrom', folge=1))
    z_ = lambda o, **k: nimm(o, 'zaun', **k)
    for x in (0, 3, 6, 9): z_(stab((x, 0, 0), (x, 0, 2.5), .065, None, 'traeger')); z_(stab((x, 0, 2.48), (x, -.34, 2.86), .05, None, 'traeger'))
    for t in (.05, .5, .95): z_(stab((0, -.34 * t, 2.5 + .36 * t), (12, -.34 * t, 2.5 + .36 * t), .016, None, 'stahl'))
    z_(stab((0, 0, 2.42), (12, 0, 2.42), .045, None, 'traeger')); z_(stab((0, 0, 1.7), (3, 0, .2), .03, None, 'traeger'))

    # ---------- Tankwagen: 10,6 m lang, Front nach −y, Ursprung in der Mitte am Boden ----------
    w = lambda o, **k: nimm(o, 'tankwagen', **k); OL = 'olivteil'
    kab = prisma([(-5.1, .75), (-5.18, 1.55), (-4.86, 2.72), (-4.62, 2.92), (-3.45, 2.95), (-3.38, .75)], -1.2, 1.2, 'x', OL); b = kab.modifiers.new('b', 'BEVEL'); b.width = .07; b.segments = 2; b.limit_method = 'ANGLE'; w(kab, winkel=30)
    q = Vector((0, -5.18 + (2.12 - 1.55) * .244 - .012, 2.13)); w(kiste(2.02, .02, .92, q, 'glas', 0, 1, Matrix.Rotation(-.267, 4, 'X'))); [w(kiste(.02, 1.0, .72, (s * 1.205, -4.12, 2.16), 'glas', 0)) for s in (-1, 1)]; [w(kiste(.05, .16, .04, (s * 1.225, -3.72, 1.62), 'schwarz', .01)) for s in (-1, 1)]
    w(kiste(1.5, .06, .62, (0, -5.17, 1.16), 'dunkelgrau', .02)); [w(kiste(1.42, .03, .05, (0, -5.21, z), 'schwarz', 0)) for z in (.95, 1.06, 1.17, 1.28, 1.39)]; w(kiste(2.44, .28, .36, (0, -5.22, .66), 'dunkelgrau', .05)); [w(kiste(.30, .06, .20, (s * .95, -5.36, .70), 'chrom', .02)) for s in (-1, 1)]; [w(kiste(.12, .10, .46, (s * 1.42, -4.92, 2.18), 'schwarz', .03)) for s in (-1, 1)]; [w(stab((s * 1.18, -4.88, 2.5), (s * 1.42, -4.92, 2.36), .03, None, 'schwarz')) for s in (-1, 1)]; w(kiste(1.6, .3, .10, (0, -4.3, 3.0), 'dunkelgrau', .03)); E['wagenlampen'] = [['land', s * .95, -5.40, .70, 0, -1, -.05, .09] for s in (-1, 1)] + [['blitz', 0, -4.3, 3.12, 0, 0, 1, .06]]; w(dreh([(0, 0), (.09, 0), (.08, .12), (0, .15)], (0, -4.3, 3.05), (0, 0, 1), 10, 'gelb'))
    [w(kiste(.12, 8.3, .26, (s * .45, .9, .92), 'dunkelgrau', .02)) for s in (-1, 1)]
    tk = loft([[(1.18 * f * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), y, 2.02 + .92 * f * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in (TAU * (i + .5) / 32 for i in range(32))] for y, f in ((-3.05, .02), (-3.05, .80), (-3.0, .93), (-2.88, 1), (-1.1, 1), (.9, 1), (2.9, 1), (4.45, 1), (4.57, .93), (4.62, .80), (4.62, .02))], OL, (False, False)); GTk = baum(tk); w(tk, winkel=50); [w(loft([[(1.205 * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), y + d, 2.02 + .945 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in (TAU * (i + .5) / 32 for i in range(32))] for d in (-.04, .04)], 'dunkelgrau', (False, False))) for y in (-1.6, .8, 3.2)]
    w(kiste(.8, 6.6, .06, (0, .8, 3.0), 'traeger', 0)); [w(stab((s * .42, -2.5, 3.4), (s * .42, 4.1, 3.4), .035, None, 'gelb')) for s in (-1, 1)]; [w(stab((s * .42, y, 3.0), (s * .42, y, 3.4), .035, None, 'gelb')) for s in (-1, 1) for y in (-2.5, -.3, 1.9, 4.1)]; [w(dreh([(.0, .16), (.24, .16), (.26, .10), (.26, 0)], (0, y, 3.0), (0, 0, 1), 14, 'stahl')) for y in (-1.4, 1., 3.2)]; [w(stab((s * .2, 4.72, .7), (s * .2, 4.72, 3.0), .035, None, 'stahl')) for s in (-1, 1)]; [w(stab((-.2, 4.72, z), (.2, 4.72, z), .03, None, 'stahl')) for z in np.arange(.8, 3, .32)]
    [w(kiste(.52, 2.0, .86, (s * 1.0, -.6, .92), OL, .04)) for s in (-1, 1)]; [w(kiste(.02, .92, .72, (s * 1.265, -.6 + d, .92), 'dunkelgrau', .01)) for s in (-1, 1) for d in (-.49, .49)]
    def lkwrad(x, y, zw=False):
        for d in ((-.17, .17) if zw else (0,)): h = .15; r = .53; pr = [(0, -h * .2), (.14, -h * .25), (.17, -h * .6), (.27, -h * .5), (.30, -h * .85), (.42, -h), (.50, -h * .9), (r, -h * .6), (r, h * .6), (.50, h * .9), (.42, h), (.30, h * .85), (.27, h * .5), (.17, h * .6), (.14, h * .25), (0, h * .2)]; w(dreh(pr, (x + d, y, r), (1, 0, 0), 20, ['weiss', 'gummi'], [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0]), winkel=40)
    [lkwrad(s * 1.02, -4.05) for s in (-1, 1)]; [lkwrad(s * .92, y, True) for s in (-1, 1) for y in (2.35, 3.65)]; [w(kiste(.62, 2.7, .05, (s * .93, 3.0, 1.18), 'dunkelgrau', .02)) for s in (-1, 1)]
    for s in (-1, 1): w(loft([[(s * 1.0 + a, -4.05 + r * math.cos(t), .53 + r * math.sin(t)) for a, r in ((-.24, .66), (.24, .66), (.24, .62), (-.24, .62))] for t in np.linspace(.25, math.pi - .1, 9)], 'dunkelgrau'))
    w(kiste(2.3, .12, .3, (0, 4.86, .72), 'dunkelgrau', .03)); [w(kiste(.32, .05, .14, (s * .9, 4.94, .74), 'rot', .01)) for s in (-1, 1)]
    w(rohr(bogen([(1.18, .75, 1.1), (1.45, 1.0, .7), (1.40, 1.5, .25), (1.36, 2.0, .06)], 5), .045, 8, 'gummi'))

    # ---------- Beiwerk auf dem Vorfeld ----------
    v = lambda o, **k: nimm(o, 'beiwerk', **k)
    for x, y, a, m in ((-74, 14, 0, 'olivteil'), (-74, 7.4, 0, 'sand'), (-66, 9.5, 90, 'dunkelgrau'), (-74, 14, 1, 'plane')):   # Container
        z = 1.3 + (2.6 if a == 1 else 0); M_ = Matrix.Translation((x, y, z)) @ rz(a if a > 1 else 0); L = [kiste(2.44, 6.06, 2.59, (0, 0, 0), m, .03)] + [kiste0(.03, .10, 2.25, (s * 1.225, d, 0), m) for s in (-1, 1) for d in np.arange(-2.7, 2.8, .30)] + [kiste0(.05, .05, 2.3, (d, -3.05, 0), 'stahl') for d in (-.85, -.35, .35, .85)]; [v(o, orte=[M_]) for o in L]
    for x, y, h in ((-69, 21, 1.5), (-66.4, 21, 1.1), (-69, 24, 1.8), (-66.4, 24, 1.4)): v(kiste(2.2, 2.7, .10, (x, y, .08), 'stahl', .02)); v(kiste(1.95, 2.4, h, (x, y, .14 + h / 2), 'plane', .12, 2)); [v(kiste0(.05, 2.44, .05, (x + d, y, .15 + h), 'sand')) for d in (-.6, 0, .6)]; [v(kiste0(2.0, .05, .05, (x, y + d, .15 + h), 'sand')) for d in (-.8, 0, .8)]
    # Bodenstromwagen bei (-71, 36) und Flugzeugschlepper bei (-70, 88), Nase nach −y
    M_ = Matrix.Translation((-71, 36, 0)) @ rz(24); L = [kiste(1.62, 2.9, .98, (0, 0, 1.02), 'gelb', .06, 2), kiste(1.50, 2.6, .10, (0, 0, 1.55), 'dunkelgrau', .03), kiste(1.3, 2.7, .16, (0, 0, .44), 'schwarz', .02), zyl((.4, .7, 1.55), (.4, .7, 1.95), .06, None, 10, 'russ'), stab((-.3, -1.4, .5), (0, -2.9, .42), .07, None, 'dunkelgrau'), stab((.3, -1.4, .5), (0, -2.9, .42), .07, None, 'dunkelgrau'), kiste(.62, .03, .5, (.35, -1.46, 1.12), 'dunkelgrau', .02), kiste(.40, .03, .28, (.35, -1.475, 1.16), 'glas', 0)]
    for s in (-1, 1): L += [kiste(.03, .9, .55, (s * .815, d, 1.08), 'schwarz', .01) for d in (-.75, .55)] + [kiste(.035, .86, .03, (s * .825, d, z), 'gelb', 0) for d in (-.75, .55) for z in (.92, 1.02, 1.12, 1.22)]
    for s in (-1, 1): L += [dreh([(0, -.08), (.15, -.08), (.16, -.12), (.27, -.12), (.30, -.06), (.30, .06), (.27, .12), (.16, .12), (.15, .08), (0, .08)], (s * .70, d, .30), (1, 0, 0), 16, ['weiss', 'gummi'], [0, 0, 1, 1, 1, 1, 1, 0, 0]) for d in (-.95, .95)]
    [v(o, orte=[M_], winkel=36) for o in L]
    M_ = Matrix.Translation((-70, 88, 0)) @ rz(200); L = [kiste(2.4, 5.4, .62, (0, 0, .84), 'sand', .08, 2), kiste(2.2, 2.0, .34, (0, 1.55, 1.30), 'sand', .08, 2), kiste(1.9, 1.5, .10, (0, -1.35, 1.18), 'schwarz', .02), kiste(.62, .6, .16, (-.45, -.75, 1.30), 'schwarz', .05), kiste(.62, .14, .62, (-.45, -.42, 1.62), 'schwarz', .05), kiste(2.0, .5, .50, (0, -2.25, 1.32), 'sand', .06, 2), rohr([(-.45, -1.95, 1.5), (-.45, -1.55, 1.75)], .025, 6, 'schwarz'), dreh([(.17, 0), (.20, .02), (.17, .04), (.15, .02), (.17, 0)], (-.45, -1.53, 1.76), (0, .75, .65), 14, 'schwarz'), stab((-1.0, -2.0, 1.55), (-1.0, -1.9, 2.55), .06, None, 'dunkelgrau'), stab((1.0, -2.0, 1.55), (1.0, -1.9, 2.55), .06, None, 'dunkelgrau'), stab((-1.0, -.2, 1.45), (-1.0, -.25, 2.55), .06, None, 'dunkelgrau'), stab((1.0, -.2, 1.45), (1.0, -.25, 2.55), .06, None, 'dunkelgrau'), kiste(2.2, 2.0, .06, (0, -1.08, 2.58), 'sand', .02), kiste(2.46, .22, .30, (0, -2.75, .72), 'schwarz', .04), kiste(2.46, .22, .30, (0, 2.75, .72), 'schwarz', .04), zyl((.7, 1.2, 1.4), (.7, 1.2, 2.0), .05, None, 10, 'russ'), dreh([(0, 0), (.08, 0), (.07, .12), (0, .14)], (.6, -1.1, 2.61), (0, 0, 1), 10, 'orange')]
    for s in (-1, 1): L += [kiste(.24, .05, .16, (s * .85, -2.52, 1.36), 'chrom', .02)] + [dreh([(0, -.14), (.24, -.14), (.27, -.20), (.44, -.21), (.52, -.14), (.52, .14), (.44, .21), (.27, .20), (.24, .14), (0, .14)], (s * 1.06, d, .52), (1, 0, 0), 20, ['weiss', 'gummi'], [0, 0, 1, 1, 1, 1, 1, 0, 0]) for d in (-1.75, 1.75)] + [kiste(.46, 1.3, .05, (s * 1.05, d, 1.18), 'sand', .02) for d in (-1.75, 1.75)]
    [v(o, orte=[M_], winkel=36) for o in L]
    for x, y in ((-26, -4), (-29, -4), (-32, -4), (-26, 34), (-29, 34), (-60, 30), (-60, 94), (-56, 94)): v(dreh([(.0, 0), (.24, 0), (.24, .03), (.17, .03), (.14, .24), (.11, .40), (.05, .72), (0, .72)], (x, y, 0), (0, 0, 1), 12, ['schwarz', 'orange', 'weiss'], [0, 0, 0, 1, 2, 1, 1]))
    for x, y in ((-61, 28.5), (-61, 95.5)): v(zyl((x, y, .35), (x, y, 1.45), .24, None, 14, 'rot', .08)); v(zyl((x - .3, y, .22), (x + .3, y, .22), .2, None, 12, 'gummi'))
    verschatten(weite=6, strahlen=32, ohne=('turm', 'mast', 'randlampe', 'zaun', 'tankwagen', 'beiwerk')); beleuchten(LP, 26., 'halle')
    for t in ALLE:   # Fenster: Turmkanzel und Büros leuchten von innen
        if t['k'] in ('turm', 'halle') and t['s'] == 'teile':
            w_ = np.abs(t['U'][:, 0] - .05) < 1e-4
            if w_.any(): L = t['L'] if t['L'] is not None else np.zeros((len(t['P']), 3)); L[w_] = np.array([1., .70, .40]) * (22 if t['k'] == 'turm' else 14); t['L'] = L
    schreibe('platz.glb', {}, E)
if __name__ == '__main__':
    W = sys.argv[1:] or ['blech', 'transporter', 'heli', 'platz']; os.makedirs(ZIEL, exist_ok=True)
    for n, f in dict(blech=blech, transporter=transporter, heli=heli, platz=platz).items():
        if n in W: t0 = time.time(); leeren(); f(); print(n, round(time.time() - t0, 1), 's')
