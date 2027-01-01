# Bekleidete, gesichtslose Menschen für den Klinikflur: Körper (Quaternius, CC0) in Haltung bringen, Kleidung darüberlegen und als Stoff fallen lassen (echte Falten),
# Haare aus einzelnen Strähnen, Schuhe, Kragen, Taschen. Ausgabe je Figur: <name>.bin + <name>.json (Lage, Normale, Ruhelage je Punkt).
# Aufruf: blender --background --python bauen.py -- name1 name2 …
import bpy, bmesh, sys, os, json, math, random
import numpy as np, time, builtins, faulthandler
if 'FH' in os.environ: faulthandler.dump_traceback_later(int(os.environ['FH']), repeat=True)
T0 = time.time()
def print(*a, **k): builtins.print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
HIER = os.path.dirname(os.path.abspath(__file__)); Q = os.path.join(HIER, '..', '..', 'figuren', 'quaternius', 'base')
A = np.array
def sm(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

# ---------- Körper laden ----------
def lade(sx):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(Q, f'Superhero_{sx}_FullBody.gltf'))
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; ob = [o for o in bpy.data.objects if o.name.lower().startswith('superhero')][0]
    B = {b.name: dict(h=A(arm.matrix_world @ b.head_local), t=A(arm.matrix_world @ b.tail_local), p=b.parent.name if b.parent else None) for b in arm.data.bones}; ord_ = []
    def geh(b):
        ord_.append(b.name)
        for c in b.children: geh(c)
    for b in arm.data.bones:
        if not b.parent: geh(b)
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); bm.verts.index_update()
    dl = bm.verts.layers.deform.active; names = [g.name for g in ob.vertex_groups]; W = np.zeros((len(bm.verts), len(ord_)))
    for v in bm.verts:
        for g, w in v[dl].items():
            if names[g] in ord_: W[v.index, ord_.index(names[g])] = w
    s = W.sum(1); W[s < 1e-6, ord_.index('Head')] = 1; W /= W.sum(1, keepdims=True); X = A([v.co[:] for v in bm.verts]); F = A([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    def schlank(P):    # Superhelden-Maße auf normale Maße bringen: schmalere Schultern, dünnere Arme und Beine, weniger Brustkorb
        P = P.copy(); ax = np.abs(P[:, 0]); m = sx == 'Male'; k = sm(.13, .28, ax) * (P[:, 2] > 1.2); d = .84 if m else .90
        P[:, 1] = P[:, 1] + (.068 - P[:, 1]) * k * (1 - d); z0 = 1.456 if m else 1.418; P[:, 2] = P[:, 2] + (z0 - P[:, 2]) * k * (1 - d)
        P[:, 0] -= np.sign(P[:, 0]) * (.030 if m else .004) * k; t = (1 - k) * sm(1.0, 1.2, P[:, 2]) * (1 - sm(1.46, 1.52, P[:, 2])); P[:, 0] *= 1 - (.07 if m else .02) * t; P[:, 1] = .02 + (P[:, 1] - .02) * (1 - (.12 if m else .10) * t)
        b = 1 - sm(.86, .98, P[:, 2]); cx = np.sign(P[:, 0]) * .108; q = .82 if m else .80; f = sm(.10, .2, P[:, 2]); P[:, 0] += (cx - P[:, 0]) * b * (1 - q) * f; P[:, 1] += (.05 - P[:, 1]) * b * (1 - q) * f; return P
    X = schlank(X)
    for b in B.values(): b['h'] = schlank(b['h'][None])[0]; b['t'] = schlank(b['t'][None])[0]
    return dict(X=X, F=F, W=W, B=B, ord=ord_, sx=sx)

# ---------- Netz-Helfer ----------
def kanten(F): E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return np.unique(E, axis=0)
def rand_kanten(F): o = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); _, i, c = np.unique(np.sort(o, 1), axis=0, return_index=True, return_counts=True); return o[i[c == 1]]
def mittel(V, E, n, a=.5, maske=None):
    V = V.copy(); g = np.bincount(E.ravel(), minlength=len(V)).astype(float)[:, None]; g[g == 0] = 1
    for _ in range(n):
        S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); D = (S / g - V) * a; V += D if maske is None else D * maske[:, None]
    return V
def normalen(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
def baum(V, F): return BVHTree.FromPolygons([Vector(v) for v in V], [tuple(int(i) for i in f) for f in F])
def raus(V, bvh, ab, nah=9.):     # Punkte mindestens ab Meter vor die Oberfläche schieben
    V = V.copy(); ab = np.broadcast_to(ab, len(V))
    for i, v in enumerate(V):
        p, n, _, w = bvh.find_nearest(Vector(v))
        if p is None or w > nah: continue
        d = (Vector(v) - p).dot(n)
        if d < ab[i]: V[i] = p + n * float(ab[i])
    return V
def feiner(V, F, extra):  # jede Kante halbieren
    E = kanten(F); idx = {(int(a), int(b)): len(V) + i for i, (a, b) in enumerate(E)}; h = lambda M: np.concatenate([M, (M[E[:, 0]] + M[E[:, 1]]) / 2]); G = []; k = lambda a, b: idx[(a, b) if a < b else (b, a)]
    for a, b, c in F.tolist(): ab, bc, ca = k(a, b), k(b, c), k(c, a); G += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    return h(V), A(G), [h(m) for m in extra]
def schnitt(V, F, f, extra):   # nur f < 0 behalten, Rand sauber auf f = 0 ziehen
    F = F[(f[F] < 0).any(1)]; E = kanten(F); ziel = {}
    for a, b in E.tolist():
        for i, j in ((a, b), (b, a)):
            if f[i] >= 0 and f[j] < 0: ziel.setdefault(i, []).append((j, f[j] / (f[j] - f[i])))
    alle = [V] + list(extra); neu_ = [m.copy() for m in alle]
    for i, L in ziel.items():
        for m, o in zip(neu_, alle): m[i] = np.mean([o[j] + (o[i] - o[j]) * t for j, t in L], 0)
    bad = np.zeros(len(V), bool); bad[[i for i in np.where(f >= 0)[0] if i not in ziel]] = True; F = F[~bad[F].any(1)]; u = np.unique(F); n = -np.ones(len(V), int); n[u] = np.arange(len(u)); return neu_[0][u], n[F], [m[u] for m in neu_[1:]], np.isin(u, list(ziel))
def objekt(name, V, F): me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in f) for f in F]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def lies(o):
    d = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(d); m = e.to_mesh(); m.calc_loop_triangles(); V = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', V); F = np.zeros(len(m.loop_triangles) * 3, dtype=np.int32); m.loop_triangles.foreach_get('vertices', F); e.to_mesh_clear(); return V.reshape(-1, 3), F.reshape(-1, 3).astype(int)

# ---------- Haltung ----------
def haltung(K, P):
    B, G = K['B'], {}; rot = lambda q, p: Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p)
    for n in K['ord']:
        b = B[n]; g = G[b['p']].copy() if b['p'] else Matrix.Identity(4); h = g @ Vector(b['h']); s = 1 if n.endswith('_l') else -1
        if n in P:
            for art, w in P[n]:
                if art == 'ziel': d = (g.to_3x3() @ Vector(b['t'] - b['h'])).normalized(); g = rot(d.rotation_difference(Vector(w).normalized()), h) @ g
                elif art == 'dreh': g = rot(Quaternion(Vector(w[:3]), math.radians(w[3])), h) @ g
                elif art == 'achse': g = rot(Quaternion((g.to_3x3() @ Vector(b['t'] - b['h'])).normalized(), math.radians(w)), h) @ g
        elif 'leaf' not in n and n.split('_')[0] in ('index', 'middle', 'ring', 'pinky', 'thumb'):
            c = P.get('finger', 22) * (1.15 if n.startswith(('ring', 'pinky')) else .9); lokal = Quaternion(Vector((0, 0, 1)), math.radians(s * 9)) if n.startswith('thumb') else Quaternion(Vector((0, 1, 0)), math.radians(s * c)); M = g.to_3x3(); g = Matrix.Translation(h) @ (M @ lokal.to_matrix() @ M.inverted()).to_4x4() @ Matrix.Translation(-h) @ g
        G[n] = g
    return A([G[n] for n in K['ord']])
def haut(X, W, G): H = np.concatenate([X, np.ones((len(X), 1))], 1); return np.einsum('vb,bij,vj->vi', W, G, H, optimize=True)[:, :3]
# Richtungen: vor = Winkel nach vorn (Grad), aus = nach außen; Figur schaut nach −y, links = +x
def ri(s, vor, aus): v, a = math.radians(vor), math.radians(aus); return (s * math.sin(a), -math.sin(v) * math.cos(a), -math.cos(v) * math.cos(a))
def arm(s, vor, aus, uvor, uaus, tw=0): c = '_l' if s > 0 else '_r'; return {'clavicle' + c: [('dreh', (0, 1, 0, s * 7))], 'upperarm' + c: [('ziel', ri(s, vor, aus)), ('achse', tw)], 'lowerarm' + c: [('ziel', ri(s, uvor, uaus))]}
def bein(s, vor, aus, uvor, fuss=0, tw=0): c = '_l' if s > 0 else '_r'; return {'thigh' + c: [('achse', tw), ('ziel', ri(s, vor, aus))], 'calf' + c: [('ziel', ri(s, uvor, aus * .5))], 'foot' + c: [('dreh', (1, 0, 0, -fuss))]}
def pose(*T, **k):
    o = {}
    for t in T: o.update(t)
    o.update(k); return o
def kopf(dreh=0, nick=0, neig=0): return {'neck_01': [('dreh', (0, 0, 1, dreh * .4)), ('dreh', (1, 0, 0, nick * .4))], 'Head': [('dreh', (0, 0, 1, dreh * .6)), ('dreh', (1, 0, 0, nick * .6)), ('dreh', (0, 1, 0, neig))]}
def GEHEN(s=1, w=1.): return pose(bein(s, 23 * w, -2, 4 * w, 14 * w), bein(-s, -11 * w, -2, -36 * w, -34 * w), arm(s, -17 * w, 9, -3 * w, 5), arm(-s, 15 * w, 9, 34 * w, 2), spine_01=[('dreh', (0, 0, 1, s * 4)), ('dreh', (1, 0, 0, 2))], spine_03=[('dreh', (0, 0, 1, -s * 7))])
def STEHEN(s=1): return pose(bein(s, 1, -1, -2), bein(-s, 6, 2, -3, 0, -s * 8), arm(1, 2, 8, 12, 3), arm(-1, 0, 8, 10, 3), pelvis=[('dreh', (0, 1, 0, s * 2.5))], spine_01=[('dreh', (0, 1, 0, -s * 3.5))])

# ---------- Stoff ----------
def fallen(V, F, koerper, schritte=150, wachs=.05, biege=.06, pin=None, abst=.004, extra=(), fein=1, schwer=1., frei=.028):
    # Eigener Stoffrechner (Punkte mit Abstandsregeln): Längen halten, Biegung schwach, Schwerkraft, Haftung am Körper; erst grob, dann mit halbierter Maschenweite für feine Falten
    V = V.copy(); V0 = V.copy(); ext = list(extra); BV = [baum(*k) for k in koerper]
    for stufe in range(fein + 1):
        if stufe: V, F, r = feiner(V, F, ext + [V0] + ([pin[:, None]] if pin is not None else [])); ext = r[:len(ext)]; V0 = r[len(ext)]; pin = r[-1][:, 0] if pin is not None else None
        E = kanten(F); n = len(V); ek = {}
        for f in F.tolist():
            for i in range(3): x, y, z = f[i], f[(i + 1) % 3], f[(i + 2) % 3]; ek.setdefault((x, y) if x < y else (y, x), []).append(z)
        Bg = A([v for v in ek.values() if len(v) == 2]); lang = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1) * (1 + wachs); lb = np.linalg.norm(V0[Bg[:, 0]] - V0[Bg[:, 1]], axis=1) * (1 + wachs); P = V.copy(); alt = P.copy(); al = np.concatenate([E[:, 0], E[:, 1]]); bl = np.concatenate([Bg[:, 0], Bg[:, 1]]); zahl = np.maximum(np.bincount(al, minlength=n), 1)[:, None]; zb = np.maximum(np.bincount(bl, minlength=n), 1)[:, None]; g = .9e-4 * schwer / (1 + stufe); fr = frei(V0) if callable(frei) else np.full(n, frei)
        def regel(P, K, L, idx, z, zug, druck):
            d = P[K[:, 1]] - P[K[:, 0]]; l = np.maximum(np.linalg.norm(d, axis=1), 1e-7); k = (l - L) / l * .5; k = np.where(k > 0, k * zug, k * druck)[:, None] * d; k = np.concatenate([k, -k]); return P + np.column_stack([np.bincount(idx, k[:, i], minlength=n) for i in range(3)]) / z * 1.7
        N = schritte if not stufe else int(schritte * .55)
        for s in range(N):
            if s % 8 == 0:
                EB = []
                for b in BV: q = [b.find_nearest(Vector(v)) for v in P]; EB.append((A([x[0][:] for x in q]), A([x[1][:] for x in q]), A([x[3] for x in q]) < (9 if b is BV[0] else .035)))
            v = (P - alt) * .93; alt = P.copy(); P = P + v; P[:, 2] -= g
            for _ in range(4): P = regel(P, E, lang, al, zahl, 1., .55); P = regel(P, Bg, lb, bl, zb, biege, biege)
            for q, nn, nb in EB: d = ((P - q) * nn).sum(1); m = (d < abst) & nb; P[m] += nn[m] * (abst - d[m])[:, None]; alt[m] = alt[m] * .4 + P[m] * .6
            d = P - V0; l = np.linalg.norm(d, axis=1); P = V0 + d * np.minimum(1, fr / np.maximum(l, 1e-9))[:, None]
            if pin is not None: P = P + (V0 - P) * pin[:, None]
        V = P
    for b in BV: V = raus(V, b, abst * .8, 9. if b is BV[0] else .03)
    V = mittel(V, kanten(F), 1, .4); print('  Stoff', len(V), 'Kante', round(float(lang.mean()), 4), 'Weg', round(float(np.linalg.norm(V - V0, axis=1).mean()), 4)); return V, F, ext

def kurve(P, n):
    P = A(P, float); P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); s = np.linspace(0, len(P) - 3 - 1e-6, n); i = s.astype(int); t = (s - i)[:, None]; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)

# ---------- Figur ----------
def figur(name, S):
    random.seed(S.get('saat', 1)); np.random.seed(S.get('saat', 1)); K = lade(S['sx']); X, F, W, B = K['X'], K['F'], K['W'], K['B']; ix = {n: i for i, n in enumerate(K['ord'])}; m = S['sx'] == 'Male'; TE = []
    E = kanten(F); hz = B['Head']['h'][2]; top = X[:, 2].max(); hh = top - hz     # Gesicht glätten
    vorn = sm(.005, -.05, X[:, 1]) * sm(hz + .0 * hh, hz + .10 * hh, X[:, 2]) * (1 - sm(hz + .80 * hh, hz + .95 * hh, X[:, 2])) * (1 - sm(.068, .076, np.abs(X[:, 0]))); X = mittel(X, E, 170, .6, vorn); X[:, 1] -= vorn * .006
    G = haltung(K, S['pose']); Xp = haut(X, W, G)
    armx = lambda R: np.abs(R[:, 0]); hals0 = B['neck_01']['h'][2]
    def hals(R, r=.078, v=.13, b=.62):
        f1 = r - np.sqrt(R[:, 0] ** 2 + (R[:, 1] - .02) ** 2 + ((R[:, 2] - hals0 - .045) / 1.55) ** 2); f2 = np.minimum((R[:, 2] - hals0 + v) * b - np.abs(R[:, 0]), -R[:, 1]); return np.maximum.reduce([f1, f2, R[:, 2] - hals0 - .035 - .5 * np.maximum(np.abs(R[:, 0]) - .10, 0)])
    def stueck(f, off, glatt=14, weit=None):       # Kleidungsstück aus der Körperhülle
        u = np.unique(F[(f(X)[F] < .06).any(1)]); fa = F[np.isin(F, u).all(1)]; u = np.unique(fa); n = -np.ones(len(X), int); n[u] = np.arange(len(u)); V, Fg, (w,) = feiner(X[u], n[fa], [W[u]])
        E = kanten(Fg); R = V.copy(); bv = baum(X, F); o = np.full(len(V), off) if weit is None else off + weit(R)
        V = raus(mittel(V, E, glatt, .5), bv, o); V = raus(mittel(V, E, glatt // 2, .5), bv, o); V = mittel(V, E, 3, .5); w = mittel(w, E, 10, .5)
        V, Fg, (w, R), rand = schnitt(V, Fg, f(R), [w, R]); return V, Fg, w, R, rand
    def ab(V, F, art, farbe, R=None, dick=0): TE.append(dict(V=A(V), F=A(F), art=art, farbe=farbe, R=A(V) if R is None else R, dick=dick)); return TE[-1]
    leib = (Xp, F)
    # Hose
    bund = 1.03 if m else 1.02; saum = S.get('saum', .055)
    fh = lambda R: np.maximum.reduce([R[:, 2] - bund, saum - R[:, 2], armx(R) - .3]); V, Fh, w, R, _ = stueck(fh, .010, 18, lambda R: S.get('hweit', .010) * (1 - sm(.35, .85, R[:, 2])) + .004); V = raus(haut(V, w, G), baum(*leib), .006)
    V, Fh, (R,) = fallen(V, Fh, [leib], 90, S.get('hfalten', .05), .05, sm(bund - .10, bund - .02, R[:, 2]), .004, [R]); HO = (V, Fh, R); ab(V, Fh, 'stoff', S['hose'], R, dick=.0016)
    def schoss(V, Fk, R, rand, zs, nr, zu):     # Ringe unter dem Saum bei Höhe zs, weit genug für beide Beine
        sa = np.where(rand & (np.abs(R[:, 2] - zs) < .004) & (armx(R) < .3))[0]; c = A([V[sa, 0].mean(), V[sa, 1].mean()]); th = np.arctan2(V[sa, 0] - c[0], -(V[sa, 1] - c[1])); sa = sa[np.argsort(np.mod(th, 2 * math.pi))]; P = V[sa]; dv = P[:, :2] - c; r = np.linalg.norm(dv, axis=1); u = dv / r[:, None]
        bl = np.concatenate([Xp[Xp[:, 2] < P[:, 2].mean() + .02], HO[0]]); bl = bl[np.hypot(bl[:, 0] - c[0], bl[:, 1] - c[1]) < .60]
        for h_ in [G[ix[n]] @ A([*B[n]['h'], 1]) for n in ('hand_l', 'hand_r')]: bl = bl[np.linalg.norm(bl - h_[:3], axis=1) > .24]
        VV, RR, FF = [V], [R], []; vor = sa; n0 = len(V); zm = P[:, 2].mean(); m_ = len(sa); gl = lambda h: np.convolve(np.pad(h, 4, 'wrap' if zu else 'edge'), np.ones(9) / 9, 'valid')
        for k in range(1, nr + 1):
            z = zm - k * .0195; zz = P[:, 2] - k * .0195 + (zm - P[:, 2]) * min(1, k / 8); b = bl[np.abs(bl[:, 2] - z) < .05]; h = gl(((b[:, :2] - c) @ u.T).max(0) + .018) if len(b) else r; r = np.maximum(r + .0008, np.minimum(h, r + .02)); neu = np.arange(m_) + n0; n0 += m_; VV.append(np.column_stack([c + u * r[:, None], zz])); RR.append(np.column_stack([R[sa][:, :2], np.full(m_, zs - k * .0195)]))
            FF.append(A([t for i in range(m_ if zu else m_ - 1) for t in ((vor[i], vor[(i + 1) % m_], neu[i]), (vor[(i + 1) % m_], neu[(i + 1) % m_], neu[i]))])); vor = neu
        V, R = np.concatenate(VV), np.concatenate(RR); t0 = FF[0][len(FF[0]) // 2]; nn = np.cross(V[t0[1]] - V[t0[0]], V[t0[2]] - V[t0[0]])
        if np.dot(nn[:2], V[t0[0]][:2] - c) < 0: FF = [f[:, ::-1] for f in FF]
        return V, np.concatenate([Fk] + FF), R
    # Oberteil
    aerm = {'kurz': B['lowerarm_l']['h'][0] - .055, 'lang': B['hand_l']['h'][0] - .012}[S.get('aermel', 'kurz')]; tief = .955 if S.get('kasack', True) else .93; vau = S.get('hals', 'v') == 'v'
    hf = (lambda R: hals(R, .080, .135, .60)) if vau else (lambda R: hals(R, .066, -.2)); fo = lambda R: np.maximum.reduce([tief - R[:, 2] - (armx(R) > .3) * 9, armx(R) - aerm, hf(R)])
    V, Fo, w, R, rand = stueck(fo, .011, 20, lambda R: .012 * (1 - sm(1.0, 1.25, R[:, 2])) + .008 * sm(.2, .34, armx(R))); V = haut(V, w, G)
    V = raus(V, baum(*leib), .008); V = raus(V, baum(HO[0], HO[1]), .006, .03)
    if S.get('kasack', True): V, Fo, R = schoss(V, Fo, R, rand, tief, 6, True)
    V, Fo, (R,) = fallen(V, Fo, [leib, HO[:2]], 95, S.get('falten', .06), .05, None, .005, [R]); OB = (V, Fo, R)
    kittel = S.get('kittel'); ab(V, Fo, 'stoff', S['top'], R, dick=.002)
    def rohr(P, r, farbe, art='stoff', zu=False, Nn=None, seg=7):
        P = A(P, float); n = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); U = Nn if Nn is not None else np.tile(A([0.03, -1., .2]), (n, 1)); U = U - T * (U * T).sum(1, keepdims=True); U /= np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-9); Qv = np.cross(T, U); rr = np.broadcast_to(r, n)
        a = np.arange(seg) / seg * 2 * math.pi; V = (P[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * Qv[:, None])).reshape(-1, 3); f = []
        for i in range(n if zu else n - 1):
            for j in range(seg): p, q, s, t = i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + j, ((i + 1) % n) * seg + (j + 1) % seg; f += [(p, q, s), (q, t, s)]
        return ab(V, f, art, farbe)
    def paspel(V, F, R, wo, farbe, r=.0042):   # Saumband an offenen Rändern
        N = normalen(V, F); L = {}; w = wo(R)
        for a, b in rand_kanten(F).tolist():
            if w[a] and w[b]: L.setdefault(a, []).append(b); L.setdefault(b, []).append(a)
        auf = set(L)
        while auf:
            s = next((i for i in auf if len(L[i]) == 1), None); s = next(iter(auf)) if s is None else s; K_ = [s]; auf.discard(s)
            while True:
                n = [j for j in L[K_[-1]] if j in auf]
                if not n: break
                K_.append(n[0]); auf.discard(n[0])
            if len(K_) < 6: continue
            P = V[K_] + N[K_] * .0015; P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; rohr(P, r, farbe, 'stoff', K_[0] in L[K_[-1]], N[K_])
    paspel(*OB, (lambda R: hals(R, .080, .135, .60) > -.02) if vau else (lambda R: hals(R, .066, -.2) > -.02), S.get('kante', S['top']), .0045 if vau else .008)
    def tasche(V, F, R, x0, x1, z0, z1, farbe, hoch=.0035, vorn=True):
        f = np.maximum.reduce([x0 - R[:, 0], R[:, 0] - x1, z0 - R[:, 2], R[:, 2] - z1, (R[:, 1] - .02) * (1 if vorn else -1)])
        if (f < 0).sum() < 4: return
        v, g, (r, n), _ = schnitt(V, F, f, [R, normalen(V, F)]); ab(v + n * hoch, g, 'stoff', farbe, r, dick=.003)
    if not kittel and S.get('kasack', True): tasche(*OB, .045, .125, 1.24, 1.345, S['top']); tasche(*OB, .05, .165, .865, .99, S['top']); tasche(*OB, -.165, -.05, .865, .99, S['top'])
    auss = [OB]
    if kittel:     # Kittel: Rumpf und Ärmel aus der Hülle, Schoß als Ringe um beide Beine, dann fallen lassen
        zs = .95; offen = lambda R: np.minimum(.022 + .60 * np.maximum(R[:, 2] - 1.16, 0) - np.abs(R[:, 0]), -R[:, 1]); al = B['hand_l']['h'][0] - .02
        fk = lambda R: np.maximum.reduce([zs - R[:, 2] - (armx(R) > .3) * 9, armx(R) - al, hals(R, .083, -.2), offen(R)]); V, Fk, w, R, rand = stueck(fk, .024, 22, lambda R: .010 * sm(.2, .34, armx(R))); V = haut(V, w, G)
        V = raus(V, baum(*leib), .018); V = raus(V, baum(OB[0], OB[1]), .009, .04)
        V, Fk, R = schoss(V, Fk, R, rand, zs, S.get('schoss', 26), False); V = raus(V, baum(HO[0], HO[1]), .007, .03); V, Fk, (R,) = fallen(V, Fk, [leib, HO[:2], OB[:2]], 110, S.get('kfalten', .035), .14, None, .006, [R], frei=lambda P: .024 + .05 * (1 - sm(.70, .98, P[:, 2]))); KI = (V, Fk, R); ab(V, Fk, 'stoff', kittel, R, dick=.0028); auss.append(KI)
        N = normalen(V, Fk); bk = baum(V, Fk); ra = np.unique(rand_kanten(Fk)); ra = ra[(R[ra, 2] > 1.19) & (armx(R[ra]) < .16)]; ym = Xp[:, 1].mean()      # Revers und Kragen
        for s in (1, -1):
            q = ra[(R[ra, 0] * s > -.002)]; q = q[np.argsort(R[q, 2] + 1.6 * np.maximum(R[q, 1] + .02, 0))]
            if len(q) < 8: continue
            P = mittel(V[q], np.column_stack([np.arange(len(q) - 1), np.arange(1, len(q))]), 6); t = np.linspace(0, 1, len(q)); br = np.where(t < .70, .080 * np.maximum(np.sin(np.pi * np.clip(t * 1.05, 0, 1) ** 1.1), 0) ** .75, .055); sp = 7; pts = []
            for i in range(len(q)):
                rr = Vector(P[i]); Tn = Vector(P[min(i + 2, len(q) - 1)] - P[max(i - 2, 0)]).normalized(); Nn = Vector(N[q[i]]); d = Nn.cross(Tn).normalized(); inn = Vector((s, 0, -.15)) if t[i] < .7 else Vector((s * .6, .6 if P[i][1] > ym else 0, -1)); d = d if d.dot(inn) > 0 else -d
                for j in range(sp): a = j / (sp - 1); p, nq, _, _ = bk.find_nearest(rr + d * float(br[i]) * a); pts.append(list(p + nq * (.004 + .009 * math.sin(math.pi * min(1, a * 1.3)) * (1 - a * .6)) if j else rr + Nn * .006))
            f = [t_ for i in range(len(q) - 1) for j in range(sp - 1) for t_ in ((i * sp + j, i * sp + j + 1, (i + 1) * sp + j), ((i + 1) * sp + j, i * sp + j + 1, (i + 1) * sp + j + 1))]; f = A(f); ab(pts, f if s > 0 else f[:, ::-1], 'stoff', kittel, None, dick=.0028)
        for x0, x1 in ((.055, .175), (-.175, -.055)): tasche(V, Fk, R, x0, x1, .78, .93, kittel, .005)
        tasche(V, Fk, R, .07, .15, 1.20, 1.30, kittel, .004)
    def punkt(x, z):    # Stelle vorn auf der äußeren Kleidung über die Ruhelage finden
        best = None
        for V, F_, R in auss:
            d = np.where(R[:, 1] < .02, (R[:, 0] - x) ** 2 + (R[:, 2] - z) ** 2, 9); i = d.argmin()
            if best is None or d[i] < best[2] + 2e-4: best = (V[i], normalen(V, F_)[i], d[i])
        return best
    def kiste(p, n, w, h, d, farbe, art='glatt', oben=(0, 0, 1)):
        n = n / np.linalg.norm(n); o = A(oben) - n * np.dot(oben, n); o /= np.linalg.norm(o); x = np.cross(o, n); V = A([p + x * a * w / 2 + o * b * h / 2 + n * (c * d) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); f = A([(4, 5, 6), (4, 6, 7), (0, 2, 1), (0, 3, 2), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]); ab(V[f.ravel()], np.arange(36).reshape(-1, 3), art, farbe)
    if S.get('schild'): p, n, _ = punkt(-.095, 1.275); kiste(p + n * .003, n, .058, .036, .003, '#f2f4f5'); kiste(p + n * .0062 + A([0, 0, .011]), n, .058, .010, .0006, S['schild']); kiste(p + n * .0062 - A([0, 0, .004]), n, .040, .004, .0005, '#4a5258')
    if S.get('stetho'):
        L = [(.105, 1.17), (.10, 1.26), (.098, 1.34), (.090, 1.42)]; vo = [punkt(x, z) for x, z in L]; hi = []
        for x, y, z in ((.078, .035, .012), (.05, .10, .022), (0, .122, .026), (-.05, .10, .022), (-.078, .035, .012)): j = np.argmin(((X - A([x, y, hals0])) ** 2).sum(1)); hi.append(haut(A([[x, y, hals0 + z]]), W[[j]], G)[0])
        vr = [punkt(-x, z) for x, z in L[::-1]]; P = kurve([p + n * .010 for p, n, _ in vo] + hi + [p + n * .010 for p, n, _ in vr], 90); rohr(P, .0052, '#1d2226', 'gummi'); e = P[0]; rohr(kurve([e, e + A([.004, -.004, -.05]), e + A([.0, -.004, -.10])], 14), .0036, '#c9d0d4', 'metall'); q = P[-1]; n = vr[-1][1]; rohr([q, q + n * .012, q + n * .0122, q + n * .0123], A([.021, .021, .02, .0005]), '#c9d0d4', 'metall', seg=22)
    # Schuhe
    for s in (1, -1):
        u = (X[:, 2] < .10) & (X[:, 0] * s > 0); fa = F[u[F].all(1)]; ui = np.unique(fa); n = -np.ones(len(X), int); n[ui] = np.arange(len(ui)); V, fa = X[ui].copy(), n[fa]; V += normalen(V, fa) * .006; o = objekt('schuh', V, fa); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free()
        md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .0065; V, fa = lies(o); bpy.data.objects.remove(o); E_ = kanten(fa); V = mittel(V, E_, 22, .5); V += normalen(V, fa) * .003; bod = V[:, 2].min(); sohle = 1 - sm(.020, .024, V[:, 2] - bod); V[:, 2] = np.where(V[:, 2] - bod < .010, bod, V[:, 2]); N = normalen(V, fa); N[:, 2] = 0; V += N * (sohle * .004)[:, None]; w = mittel(W[[np.argmin(((X - v) ** 2).sum(1)) for v in V]], E_, 6); ab(haut(V, w, G), fa, 'schuh', S.get('schuh', '#e9ebec'), np.column_stack([V[:, 0], V[:, 1], V[:, 2] - bod]))
    # sichtbare Haut
    zeig = (fo(X) > -.018) & (X[:, 2] > .5)
    if kittel: zeig &= ((armx(X) > B['hand_l']['h'][0] - .06) | (armx(X) < .25)) & (X[:, 2] > .9)
    fa = F[zeig[F].any(1)]; u = np.unique(fa); n = -np.ones(len(X), int); n[u] = np.arange(len(u)); V2, F2, (r2,) = feiner(Xp[u], n[fa], [X[u]]); ab(mittel(V2, kanten(F2), 2, .4), F2, 'haut', S['haut'], r2)
    haare(S, X, F, A(G[ix['Head']]), ab, hz, top)
    # Boden, Ausgabe
    zmin = min(t['V'][:, 2].min() for t in TE if t['art'] == 'schuh'); gel = {n: (A(G[ix[n]]) @ A([*B[n]['h'], 1])).tolist()[:3] for n in ('hand_l', 'hand_r', 'middle_01_l', 'middle_01_r', 'middle_02_l', 'middle_02_r', 'Head', 'pelvis')}
    for g in gel.values(): g[2] -= zmin
    if S.get('glas'):       # alles zu einer geschlossenen Hülle verschmelzen
        VV, FF, n = [], [], 0
        for t in TE:
            if t.get('straehne'): continue
            V, f = t['V'], t['F']; VV.append(V); FF.append(f + n); n += len(V)
            if t['dick']: VV.append(V - normalen(V, f) * .014); FF.append(f[:, ::-1] + n); n += len(V); e = rand_kanten(f); k = len(V); FF.append(A([(a, a + k, b) for a, b in e] + [(b, a + k, b + k) for a, b in e]).reshape(-1, 3) + n - 2 * k + 0)
        VV.append(Xp - normalen(Xp, F) * .002); FF.append(F + n); o = objekt('glas', np.concatenate(VV), np.concatenate(FF)); md = o.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .0062; V, f = lies(o); V = mittel(V, kanten(f), 9, .5); TE = [dict(V=V, F=f, art='glas', farbe='#ffffff', R=V, dick=0)]
    aus, off, dat = [], 0, []
    for t in TE:
        V, f, R = t['V'] - A([0, 0, zmin]), t['F'], t['R']; N = t['N'] if 'N' in t else normalen(V, f)
        if t['dick']:      # Stoffstärke mit sichtbarer Kante
            ra = rand_kanten(f); k = len(V); f = np.concatenate([f, f[:, ::-1] + k, A([(a, a + k, b) for a, b in ra] + [(b, a + k, b + k) for a, b in ra]).reshape(-1, 3)]); V = np.concatenate([V, V - N * t['dick']]); N = np.concatenate([N, -N]); R = np.concatenate([R, R])
        aus.append(dict(art=t['art'], farbe=t['farbe'], v=len(V), f=len(f), ab=off, ton='C' in t)); b = V.astype('<f4').tobytes() + N.astype('<f4').tobytes() + R.astype('<f4').tobytes() + (t['C'].astype('<f4').tobytes() if 'C' in t else b'') + f.astype('<u4').tobytes(); dat.append(b); off += len(b)
    open(os.path.join(HIER, name + '.bin'), 'wb').write(b''.join(dat)); json.dump(dict(teile=aus, gelenke=gel), open(os.path.join(HIER, name + '.json'), 'w')); print('FERTIG', name, off // 1024, 'KB', sum(a['f'] for a in aus), 'Dreiecke')

# ---------- Haare: Kappe und Strähnen in der Ruhelage des Kopfes ----------
def haare(S, X, F, GH, ab, hz, top):
    art = S.get('haar', 'kurz'); fb = S.get('haarfarbe', '#2a2019'); k = F[(X[:, 2] > hz - .06)[F].all(1)]; u = np.unique(k); n = -np.ones(len(X), int); n[u] = np.arange(len(u)); V, Fk, _ = feiner(X[u], n[k], []); hh = top - hz; c = A([0, X[(X[:, 2] > hz + .6 * hh)][:, 1].mean(), hz + .62 * hh])
    def fl(R):    # Haaransatz: > 0 heißt Haar
        y, z = R[:, 1] - c[1], (R[:, 2] - hz) / hh; return (z - np.interp(y, [-.10, -.07, -.03, .0, .02, .05, .09], [.80, .78, .60, .50, .22, .08, .02])) * hh
    f = fl(V); f = np.where((np.abs(V[:, 0]) > .073) & (V[:, 2] < hz + .62 * hh), -.02, f); Vg = mittel(V, kanten(Fk), 12, .5); N = normalen(Vg, Fk); dicke = {'kurz': .0035, 'kurz2': .003, 'haube': .016}.get(art, .009); v, g, (nn,), rand = schnitt(Vg, Fk, -f, [N]); v = v + nn * (dicke * sm(0, .03, np.where(rand, 0, fl(v))) + .0015)[:, None]
    H = lambda P: (np.concatenate([P, np.ones((len(P), 1))], 1) @ GH.T)[:, :3]
    if art == 'haube': ab(H(mittel(v, kanten(g), 3)), g, 'stoff', S.get('haubenfarbe', '#3f7f88'), v, dick=.0015); return
    ab(H(v), g, 'haar', fb, v)
    ar = np.linalg.norm(np.cross(v[g[:, 1]] - v[g[:, 0]], v[g[:, 2]] - v[g[:, 0]]), axis=1); m = S.get('straehnen', 9000 if art.startswith('kurz') else 5200); fi = np.random.choice(len(g), m, p=ar / ar.sum()); a = np.random.rand(m, 2); a = np.where(a.sum(1, keepdims=True) > 1, 1 - a, a); P0 = v[g[fi, 0]] + (v[g[fi, 1]] - v[g[fi, 0]]) * a[:, :1] + (v[g[fi, 2]] - v[g[fi, 0]]) * a[:, 1:]; N0 = nn[g[fi, 0]]; P0[:, 2] -= (fl(P0) < .014) * np.random.rand(m) ** 1.5 * .011; wirbel = A([.012, c[1] + .045, top]); seg = 6; L = []; jit = np.random.normal(0, 1, (m, 3))
    def bahn(P, D, lg, lift):
        pts = [P]; cur = P.copy(); schritt = (lg / seg)[:, None]
        for i in range(seg): r = cur - c; r[:, 2] *= .85; nr = r / np.linalg.norm(r, axis=1, keepdims=True); d = D - nr * (D * nr).sum(1, keepdims=True) + nr * lift * (1 - i / seg * 1.3); d /= np.linalg.norm(d, axis=1, keepdims=True); cur = cur + d * schritt; pts.append(cur)
        return np.stack(pts, 1)
    if art in ('kurz', 'kurz2'):
        D = P0 - wirbel; D /= np.linalg.norm(D, axis=1, keepdims=True); vo = sm(.03, -.06, P0[:, 1] - c[1]) * sm(hz + .62 * hh, hz + .8 * hh, P0[:, 2]); D = D * (1 - vo)[:, None] + A([.75 * S.get('scheitel', 1), .75, .35]) * vo[:, None]; z = (P0[:, 2] - hz) / hh; L.append((bahn(P0, D + jit * .28, (.016 + .026 * sm(.35, .9, z)) * np.random.uniform(.6, 1.2, m) * S.get('laenge', 1), .16), N0))
    else:
        kn = A([0, c[1] + .105, hz + .60 * hh]) if art == 'dutt' else A([0, c[1] + .108, hz + .50 * hh]); s = np.linspace(0, 1, seg + 1)[None, :, None]; Pf = P0[:, None] * (1 - s) + (kn + jit * .006)[:, None] * s
        Pf = raus(Pf.reshape(-1, 3), baum(Vg, Fk), .010 + .003 * np.random.rand(m * (seg + 1))).reshape(m, seg + 1, 3); Pf[:, 1:-1] = (Pf[:, :-2] + 2 * Pf[:, 1:-1] + Pf[:, 2:]) / 4; L.append((Pf, N0)); mm = 2600
        if art == 'dutt':
            z = kn + A([0, .022, .006]); u = np.random.normal(0, 1, (mm, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); ach = A([.1, 1, .25]); ach /= np.linalg.norm(ach); t = np.cross(np.tile(ach, (mm, 1)), u) + np.random.normal(0, .18, (mm, 3)); t /= np.linalg.norm(t, axis=1, keepdims=True); w = np.linspace(-.8, .8, seg + 1)[None, :, None]; R_ = A([.040, .032, .036]) * np.random.uniform(.80, 1.05, (mm, 1)); L.append(((u[:, None] * np.cos(w) + t[:, None] * np.sin(w)) * R_[:, None] + z, u))
        else:
            z = kn + A([0, .012, 0]); s1 = np.linspace(0, 1, seg + 1)[None, :, None]; ln = np.random.uniform(.20, .27, (mm, 1, 1)) * S.get('laenge', 1); q = z + np.random.normal(0, .008, (mm, 1, 3)) + np.concatenate([np.random.normal(0, .017, (mm, 1, 1)) * np.sin(s1 * 2.2), .050 * np.sin(np.minimum(s1 * 2.4, 1.9)) + np.random.normal(0, .010, (mm, 1, 1)) * s1, -ln * s1 ** 1.25], 2); L.append((q, np.tile(A([0, 1., .3]), (mm, 1))))
    for Pf, N0 in L:       # Bänder: Breite quer zu Strähne und Normale, Normale leicht gerundet
        n, k, _ = Pf.shape; T = np.gradient(Pf, axis=1); T /= np.maximum(np.linalg.norm(T, axis=2, keepdims=True), 1e-9); No = np.repeat(N0[:, None], k, 1); Bq = np.cross(T, No); Bq /= np.maximum(np.linalg.norm(Bq, axis=2, keepdims=True), 1e-9); No = np.cross(Bq, T); br = S.get('breite', .0011) * np.interp(np.linspace(0, 1, k), [0, .6, 1], [1, .9, .25])[None, :, None] * np.random.uniform(.7, 1.3, (n, 1, 1)); V = np.stack([Pf - Bq * br, Pf + Bq * br], 2).reshape(-1, 3); Nv = np.stack([No - Bq * .45, No + Bq * .45], 2).reshape(-1, 3); Nv /= np.linalg.norm(Nv, axis=1, keepdims=True)
        i = (np.arange(n)[:, None] * k + np.arange(k - 1)[None]).ravel() * 2; t = ab(H(V), np.concatenate([np.column_stack([i, i + 1, i + 2]), np.column_stack([i + 1, i + 3, i + 2])]), 'haar', fb, V); t['N'] = Nv @ GH[:3, :3].T; t['C'] = np.repeat(np.random.uniform(.70, 1.45, n), k * 2); t['straehne'] = True

# ---------- Besetzung ----------
PETROL, PETROL2, WEISS, GRAU = '#1f5a63', '#2c6e77', '#eef0ef', '#5b6469'
HALT = lambda s, h=78: arm(s, 18, 6, h, -28)
SPEZ = {
 'aerztin_glas': dict(sx='Female', glas=True, schoss=24, pose=pose(GEHEN(1, .85), arm(-1, 24, 9, 84, -30), kopf(8, 2)), top=PETROL, hose=PETROL, kittel=WEISS, haar='dutt', haut='#c99a7a', stetho=True),
 'reinigung_glas': dict(sx='Male', glas=True, pose=pose(STEHEN(1), arm(1, 38, 14, 62, -22), arm(-1, 22, 14, 78, -18), kopf(20, 16), spine_01=[('dreh', (1, 0, 0, 7))], finger=58), top=GRAU, hose=GRAU, haar='kurz', haut='#c99a7a'),
 'pfleger': dict(sx='Male', saat=3, pose=pose(STEHEN(-1), HALT(1, 84), arm(-1, 14, 10, 70, -24), kopf(-22, 14), finger=34), top=PETROL, hose=PETROL, haar='kurz', haarfarbe='#33261c', haut='#c8977a', schild='#1f5a63'),
 'aerztin': dict(sx='Female', saat=4, pose=pose(GEHEN(-1, .9), kopf(12, 0)), top='#7d97a6', hose='#38424b', kittel=WEISS, haar='zopf', haarfarbe='#3a2519', haut='#a9775a', schuh='#24282c'),
 'technik': dict(sx='Male', saat=5, pose=pose(STEHEN(1), arm(1, 60, 20, 128, 4), arm(-1, 52, 18, 120, 0), kopf(0, -22), finger=48), top='#3f474d', hose='#33393e', aermel='lang', hals='rund', kasack=False, haar='kurz2', haarfarbe='#8a8177', haut='#d9ae92', schuh='#2b2a28', hweit=.024),
 'besuch': dict(sx='Female', saat=6, pose=pose(GEHEN(1, .8), kopf(-10, 3)), top='#a8a196', hose='#3a4048', kittel='#6d6459', haar='dutt', haarfarbe='#77604a', haut='#dcb39a', schuh='#33302d', schoss=30),
 'empfang': dict(sx='Male', saat=7, pose=pose(STEHEN(-1), arm(1, 30, 12, 82, -10), arm(-1, 26, 12, 80, -14), kopf(-14, 10)), top='#d9dcdc', hose='#363c42', aermel='lang', hals='rund', kasack=False, haar='kurz', haarfarbe='#1c1614', haut='#8d5f45'),
 'pflegerin': dict(sx='Female', saat=8, pose=pose(GEHEN(-1, .75), arm(1, 42, 10, 74, 2), arm(-1, 42, 10, 74, 2), kopf(6, 4), finger=46), top=PETROL, hose=PETROL, haar='zopf', haarfarbe='#1d1613', haut='#8f6248'),
 'arzt': dict(sx='Male', saat=9, pose=pose(STEHEN(1), arm(1, 12, 9, 74, -20), kopf(24, 4)), top='#7d97a6', hose='#3b444c', kittel=WEISS, haar='kurz', haarfarbe='#5a4634', haut='#d7ab8f', schuh='#2a2d30'),
 'op': dict(sx='Female', saat=10, pose=pose(GEHEN(1, .95), kopf(-4, 4)), top=PETROL2, hose=PETROL2, haar='haube', haubenfarbe='#2f7a84', haut='#d2a183'),
}
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]: figur(n, SPEZ[n])
