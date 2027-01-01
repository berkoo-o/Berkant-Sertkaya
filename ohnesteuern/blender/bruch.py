# Bruch-Bausteine: Gebäude aus lauter konvexen Bruchstücken, die ohne sichtbare Fuge aneinanderliegen, dazu Starrkörper-Physik
# und das Mitschreiben der Lagen (npz), damit jedes Bild später nur von der Zeit abhängt.
from kzlib import *
import bmesh, random

def scherben(x0, x1, n, rng, jitter=.42):
    """Quader (x0..x1) in rund n konvexe Stücke teilen: Voronoi-Zellen aus gestreuten Rasterpunkten"""
    d = [b - a for a, b in zip(x0, x1)]; k = (n / max(1e-9, d[0] * d[1] * d[2])) ** (1 / 3)
    g = [max(1, round(v * k)) for v in d]
    if min(d) < .35 * max(d):                                   # Platte: nur in den zwei langen Richtungen teilen
        i = d.index(min(d)); f = [v for j, v in enumerate(d) if j != i]; k = math.sqrt(n / (f[0] * f[1])); g = [1 if j == i else max(1, round(d[j] * k)) for j in range(3)]
    if min(d) < .35 * max(d) and n > 1:
        i = d.index(min(d)); ax = [j for j in range(3) if j != i]; P = []
        for _ in range(n):
            K = []
            for _ in range(14):
                v = Vector((0, 0, 0)); v[i] = x0[i] + d[i] / 2
                for j in ax: v[j] = x0[j] + d[j] * rng.random()
                K.append((min([(v - q).length for q in P], default=0), v))
            P.append(max(K, key=lambda k: k[0] * rng.uniform(.55, 1))[1])
        weit = 1e9
    else:
        P = None; weit = 2.6 * max(d[a] / g[a] for a in range(3)) + 1e-6
    if P is None: P = [Vector([x0[a] + d[a] * (q[a] + .5 + (rng.random() - .5) * 2 * jitter * (g[a] > 1)) / g[a] for a in range(3)]) for q in [(i, j, l) for i in range(g[0]) for j in range(g[1]) for l in range(g[2])]]
    out = []
    for i, p in enumerate(P):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector([x0[a] + (v.co[a] + .5) * d[a] for a in range(3)])
        lay = bm.faces.layers.int.new('innen')
        for j, q in sorted(enumerate(P), key=lambda t: (t[1] - p).length):
            if j == i: continue
            n_ = q - p
            if n_.length > weit: break
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(p + q) / 2, plane_no=n_, clear_outer=True)
            e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
            if e:
                f = bmesh.ops.contextual_create(bm, geom=e)['faces']
                for x in f: x[lay] = 1
        if len(bm.verts) >= 4: bmesh.ops.recalc_face_normals(bm, faces=bm.faces); out.append((bm, lay))
        else: bm.free()
    return out

class Bau:
    """Sammelt Bruchstücke; jedes ist ein eigenes Objekt mit Ursprung im Schwerpunkt"""
    def __init__(s, seed=1): s.rng = random.Random(seed); s.teile = []; s.fest = []
    def quader(s, a, b, m, innen=None, n=1, gruppe='wand', dichte=1.):
        a, b = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]
        for bm, lay in scherben(a, b, n, s.rng):
            c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); L = [f[lay] for f in bm.faces]
            for v in bm.verts: v.co -= c
            me = bpy.data.meshes.new(gruppe); bm.to_mesh(me); vol = abs(bm.calc_volume()); bm.free()
            me.materials.append(m); me.materials.append(innen or m); me.polygons.foreach_set('material_index', L); me.update()
            o = link(bpy.data.objects.new(gruppe, me)); o.location = c; o['heim'] = c; o['g'] = gruppe; o['vol'] = max(1e-5, vol * dichte); s.teile.append(o)
    def wand(s, p0, p1, z0, z1, dicke, felder, m, innen, glas, rahmen, tuer=None, f_b=.62, f_u=.26, f_o=.80, n=(2, 2, 2)):
        """Wand von p0 nach p1 (x- oder y-parallel) mit Fensterfeldern: Pfeiler, Brüstung, Sturz und Glas als eigene konvexe Teile"""
        ax = 0 if abs(p1[0] - p0[0]) > abs(p1[1] - p0[1]) else 1; L = p1[ax] - p0[ax]; w = L / felder; h = z1 - z0; q = p0[1 - ax]
        def kasten(u0, u1, a, b, d0, d1, mm, ii, k, g, dd=1.):
            A = [0, 0, a]; B = [0, 0, b]; A[ax] = u0; B[ax] = u1; A[1 - ax] = q + d0; B[1 - ax] = q + d1; s.quader(A, B, mm, ii, k, g, dd)
        for i in range(felder):
            u = p0[ax] + i * w; r = abs(w) * (1 - f_b) / 2 * (1 if w > 0 else -1); zu, zo = z0 + h * f_u, z0 + h * f_o
            if tuer == i: zu = z0
            kasten(u, u + r, z0, z1, -dicke / 2, dicke / 2, m, innen, n[0], 'wand'); kasten(u + w - r, u + w, z0, z1, -dicke / 2, dicke / 2, m, innen, n[0], 'wand')
            if zu > z0: kasten(u + r, u + w - r, z0, zu, -dicke / 2, dicke / 2, m, innen, n[1], 'wand')
            kasten(u + r, u + w - r, zo, z1, -dicke / 2, dicke / 2, m, innen, n[2], 'wand')
            e = .018; kasten(u + r, u + w - r, zu, zo, -.008, .008, glas, glas, 4, 'glas', .6)
            um = u + w / 2; kasten(um - e / 2, um + e / 2, zu, zo, -.022, .022, rahmen, rahmen, 1, 'rahmen', .4)
    def decke(s, a, b, m, innen, n): s.quader(a, b, m, innen, n, 'decke')

def physik(bau, boden, start, fps=50, bilder=150, extra=None, sub=12, it=20, reib=.75, feder=.08, kleber=None):
    """start(o) → Zeit in s, ab der das Stück fallen darf (None = nie). Gibt Lagen [Bild, Stück, 7] zurück und legt sie als Schlüsselbilder ab."""
    S = bpy.context.scene; S.render.fps = fps; S.frame_start = 1; S.frame_end = bilder
    bpy.ops.rigidbody.world_add(); W = S.rigidbody_world; W.substeps_per_frame = sub; W.solver_iterations = it; W.point_cache.frame_start = 1; W.point_cache.frame_end = bilder
    if W.collection is None: W.collection = bpy.data.collections.new('koerper')
    def add(o, typ, form='CONVEX_HULL'):
        if o.rigid_body is None: W.collection.objects.link(o)
        r = o.rigid_body; r.type = typ; r.collision_shape = form; r.friction = reib; r.restitution = feder; r.use_margin = True; r.collision_margin = .001; return r
    for o in boden: add(o, 'PASSIVE', 'BOX')
    for o in bau.teile:
        r = add(o, 'ACTIVE'); r.mass = max(.01, o['vol'] * 2000); r.linear_damping = .02; r.angular_damping = .08; t = start(o); o['t0'] = -1 if t is None else t
        r.kinematic = True; r.keyframe_insert('kinematic', frame=1)
        if t is not None:
            r.kinematic = False; r.keyframe_insert('kinematic', frame=max(2, round(t * fps)))
            for fc in kurven(o): [setattr(k, 'interpolation', 'CONSTANT') for k in fc.keyframe_points]
    if kleber:
        from scipy.spatial import cKDTree
        if W.constraints is None: W.constraints = bpy.data.collections.new('kleber')
        T = [o for o in bau.teile if o['g'] not in ('glas', 'rahmen')]; C = np.array([o['heim'][:] for o in T]); R = np.array([max(o.dimensions) for o in T]); rg = random.Random(9); n = 0
        for i, j in cKDTree(C).query_pairs(R.max()):
            if (C[i] - C[j] @ np.eye(3) if 0 else np.linalg.norm(C[i] - C[j])) > .62 * (R[i] + R[j]) or rg.random() > kleber[0] * (.25 if min(C[i][2], C[j][2]) < kleber[2] else 1): continue
            e = bpy.data.objects.new('kleber', None); e.location = (C[i] + C[j]) / 2; W.constraints.objects.link(e); c = e.rigid_body_constraint; c.type = 'FIXED'; c.object1 = T[i]; c.object2 = T[j]; c.disable_collisions = False
            c.use_breaking = True; c.breaking_threshold = kleber[1] * min(T[i].rigid_body.mass, T[j].rigid_body.mass) * rg.uniform(.4, 1.8); n += 1
        print('Klebestellen', n, flush=True)
    if extra: extra(add)
    t0 = time.time(); X = np.zeros((bilder, len(bau.teile), 7), np.float32)
    for f in range(1, bilder + 1):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(bau.teile):
            m = o.evaluated_get(dg).matrix_world; X[f - 1, i, :3] = m.translation; X[f - 1, i, 3:] = m.to_quaternion()
    print('Physik', len(bau.teile), 'Stücke', bilder, 'Bilder', round(time.time() - t0, 1), 's', flush=True)
    for o in list(W.collection.objects): 
        if o.animation_data: o.animation_data_clear()
    for e in [o for o in bpy.data.objects if o.name.startswith('kleber')]: bpy.data.objects.remove(e)
    bpy.ops.rigidbody.world_remove(); S.frame_set(1); return X

def kurven(o):
    a = o.animation_data.action; out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

def ablegen(bau, X, f0=1):
    """Lagen als lineare Schlüsselbilder, Drehung ohne Vorzeichensprung"""
    N = X.shape[0]; F = np.arange(f0, f0 + N, dtype=np.float32)
    for i, o in enumerate(bau.teile):
        q = X[:, i, 3:].copy()
        for k in range(1, N):
            if (q[k] * q[k - 1]).sum() < 0: q[k] *= -1
        o.rotation_mode = 'QUATERNION'; o.location = X[0, i, :3]; o.rotation_quaternion = q[0]
        for path, arr in (('location', X[:, i, :3]), ('rotation_quaternion', q)):
            for c in range(arr.shape[1]):
                if np.ptp(arr[:, c]) < 1e-6: continue
                if o.animation_data is None: o.animation_data_create()
                if o.animation_data.action is None: o.animation_data.action = bpy.data.actions.new('b')
                fc = o.animation_data.action.fcurve_ensure_for_datablock(o, path, index=c); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([F, arr[:, c]], 1).ravel())
                fc.keyframe_points.foreach_set('interpolation', np.ones(N, np.int32)); fc.update()
