# Kampfpanzer, Startfahrzeug und Schranke für „32 Fahnen“ (Fassung 2). Maße in Metern, x rechts, y vorn, z oben, Ursprung am Boden.
# Aufruf (bpy als Modul, ohne Fenster, gebacken wird auf dem Prozessor):
#   "%LOCALAPPDATA%/function-blender/Scripts/python.exe" -X utf8 nato_fahnen2/blender/panzer.py panzer|panzer_leicht|start|start_leicht|schranke|alle [ohneback | altbild]
# Ergebnis: nato_fahnen2/modelle/<name>.glb mit einem Knoten je beweglichem Teil. Eigene Eckpunktwerte:
#   _farbe = (Wurzel aus Rot, Grün, Blau; a < 0,5: feste Farbe, a >= 0,5: Tarnlack; der Rest von a ist die Grundverschattung), _extra = (Rauheit, Metall, Schlamm, Staub)
#   Bild (occlusionTexture): R = Umgebungsverschattung, G = blanke Kanten, B = Schmutzecken
import bpy, bmesh, math, sys, json, struct, os, io, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(HIER, '..', 'modelle'); PI = math.pi; TAU = 2 * PI
FEIN = True                                                    # False = leichte Fassung für den Hintergrund
#        Rot   Grün  Blau  (linear)  Tarnlack  Rauheit Metall Schlamm-Faktor
MAT = {
    'lack':   (1., 1., 1., 1, .70, 0., 1.), 'rad':    (.62, .62, .62, 1, .74, 0., 1.), 'gummi':  (.030, .029, .028, 0, .82, 0., 1.2),
    'kette':  (.150, .135, .118, 0, .50, .70, 1.), 'blank': (.30, .285, .265, 0, .38, .9, .6), 'polster': (.030, .029, .029, 0, .84, 0., 1.),
    'schwarz': (.018, .019, .020, 0, .55, 0., .6), 'dunkel': (.006, .006, .007, 0, .9, 0., 0.), 'glas': (.016, .026, .034, 0, .06, .35, 0.), 'optik': (.10, .07, .16, 0, .05, .9, 0.),
    'holz':   (.33, .20, .095, 0, .66, 0., .8), 'plane': (.105, .108, .070, 0, .94, 0., .7), 'plane2': (.150, .128, .088, 0, .95, 0., .7), 'gurt': (.050, .052, .040, 0, .9, 0., .5), 'seil': (.17, .16, .15, 0, .50, .75, .8),
    'rotglas': (.36, .012, .010, 0, .16, 0., .2), 'gelbglas': (.62, .19, .010, 0, .18, 0., .2), 'weissglas': (.30, .33, .35, 0, .07, .75, .1), 'chrom': (.62, .63, .64, 0, .16, 1., 0.),
    'grau':   (.30, .31, .31, 0, .55, 0., .8), 'hell': (.62, .62, .59, 0, .58, 0., .7), 'rot': (.52, .022, .018, 0, .46, 0., .7), 'beton': (.42, .405, .375, 0, .90, 0., 1.4), 'zink': (.44, .46, .48, 0, .42, .85, .5), 'anthrazit': (.050, .054, .058, 0, .55, 0., .5), 'warm': (.085, .062, .036, 0, .08, .2, 0.),
    'behaelter': (.92, .92, .92, 1, .66, 0., .5)}

# ---------- Körper ----------
def vek(a): return np.array(a, float)
def basis(d):
    d = vek(d) / np.linalg.norm(d); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u); return u, np.cross(d, u), d
def drehm(rot): return np.array(Matrix.Rotation(rot[2], 3, 'Z') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X'))
ACHSE = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}
class Bau:
    """sammelt Körper: V Ecken, T Dreiecke (mit eigenen Ecken je Dreieck), N Normalen, dazu Material"""
    def __init__(s, name, staub=True, ao=1.): s.name = name; s.K = []; s.staub = staub; s.ao = ao; s.M = np.eye(4)
    def add(s, V, F, mat, hart=50, mini=False, glatt=True, schlamm=None):
        V = np.array(V, float); T, FN, FA = [], [], []
        for f in F:
            P = V[list(f)]; n = np.zeros(3)
            for i in range(len(P)): n += np.cross(P[i] - P[0], P[(i + 1) % len(P)] - P[0])
            a = np.linalg.norm(n); FA.append(a / 2); FN.append(n / a if a > 1e-14 else n)
        VF = [[] for _ in V]
        for k, f in enumerate(F):
            for v in f: VF[v].append(k)
        co = math.cos(math.radians(hart)); PO, NO = [], []
        for k, f in enumerate(F):
            if FA[k] < 1e-12: continue
            E = {}
            for v in f:
                n = np.zeros(3)
                for g in VF[v]:
                    if np.dot(FN[k], FN[g]) > co: n += FN[g] * FA[g]
                l = np.linalg.norm(n); E[v] = n / l if l > 1e-14 else FN[k]
            if len(f) == 3: tri = [tuple(f)]
            elif len(f) == 4: tri = [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
            else: tri = [tuple(f[i] for i in t) for t in tessellate_polygon([[Vector(V[v]) for v in f]])]
            for t in tri:
                P = V[list(t)]; q = np.cross(P[1] - P[0], P[2] - P[0])
                if np.linalg.norm(q) < 1e-13: continue
                if np.dot(q, FN[k]) < 0: t = t[::-1]
                for v in t: PO.append(V[v]); NO.append(E[v])
        if PO: s.K.append([np.array(PO), np.array(NO), mat, mini, schlamm])
        return s
    # Marken, Spiegeln und Kopieren
    def marke(s): return len(s.K)
    def spiegeln(s, m, achse=0):
        for P, N, mat, mini, sl in s.K[m:]:
            P2, N2 = P.copy(), N.copy(); P2[:, achse] *= -1; N2[:, achse] *= -1; P2 = P2.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3); N2 = N2.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3); s.K.append([P2, N2, mat, mini, sl])
    def bewegen(s, m, ort=(0, 0, 0), rot=(0, 0, 0), kopie=False):
        R = drehm(rot); neu = [[P @ R.T + vek(ort), N @ R.T, mat, mini, sl] for P, N, mat, mini, sl in s.K[m:]]
        if kopie: s.K += neu
        else: s.K[m:] = neu
    def bmesh(s, bm, mat, **k):
        bm.verts.index_update(); s.add([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat, **k); bm.free(); return s
    # Grundkörper
    def huelle(s, P, mat, f=.012, seg=1, ang=22, rot=None, ort=(0, 0, 0), **k):
        """konvexe Hülle mit Fase"""
        P = np.array(P, float)
        if rot is not None: P = P @ drehm(rot).T
        P = P + vek(ort); bm = bmesh.new(); [bm.verts.new(p) for p in P]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.dissolve_limit(bm, angle_limit=.012, verts=bm.verts, edges=bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if f: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)], offset=f, segments=seg, affect='EDGES', profile=.5, clamp_overlap=True)
        return s.bmesh(bm, mat, **k)
    def quader(s, g, o, mat, f=.010, rot=None, oben=1., **k):
        """Quader mit Mitte o; oben < 1 = nach oben verjüngt"""
        a, b, c = [q / 2 for q in g]; P = [(x * a * (oben if z > 0 else 1), y * b * (oben if z > 0 else 1), z * c) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        if f and not (FEIN or max(g) > .5): f = 0
        return s.huelle(P, mat, min(f, min(g) * .42) if f else 0, rot=rot, ort=o, **k)
    def kasten(s, a, b, mat, f=.010, **k): return s.quader([abs(p - q) for p, q in zip(a, b)], [(p + q) / 2 for p, q in zip(a, b)], mat, f, **k)
    def prisma(s, P, a, b, mat, f=.012, achse='x', seg=1, ang=22, **k):
        """beliebiges Vieleck P, ausgezogen von a bis b; Ebene: x → (y, z), y → (x, z), z → (x, y)"""
        ein = {'x': lambda p, t: (t, p[0], p[1]), 'y': lambda p, t: (p[0], t, p[1]), 'z': lambda p, t: (p[0], p[1], t)}[achse]; bm = bmesh.new(); A = [bm.verts.new(ein(p, a)) for p in P]; B_ = [bm.verts.new(ein(p, b)) for p in P]; n = len(P); bm.faces.new(A); bm.faces.new(B_[::-1])
        for i in range(n): bm.faces.new((A[i], B_[i], B_[(i + 1) % n], A[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if f and (FEIN or abs(b - a) > .5): bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > math.radians(ang)], offset=f, segments=seg, affect='EDGES', profile=.5, clamp_overlap=True)
        return s.bmesh(bm, mat, **k)
    def dreh(s, PR, o, d, mat, n=24, **k):
        """Drehkörper: PR = [(Radius, Höhe längs d), …]"""
        d = ACHSE.get(d, d) if isinstance(d, str) else d; u, v, w = basis(d); o = vek(o); n = n if FEIN else max(6, int(n * .55)); V, F, I = [], [], []
        for r, h in PR:
            if r < 1e-6: I.append([len(V)] * n); V.append(o + w * h)
            else: I.append(list(range(len(V), len(V) + n))); V += [o + w * h + r * (math.cos(TAU * i / n) * u + math.sin(TAU * i / n) * v) for i in range(n)]
        for A, B_ in zip(I, I[1:]):
            for i in range(n):
                j = (i + 1) % n; f = [A[i], A[j], B_[j], B_[i]]; f = [q for k_, q in enumerate(f) if q != f[k_ - 1]]
                if len(f) > 2: F.append(f)
        return s.add(V, F, mat, **k)                               # Außenseite rechts vom Profil: Zylinder von unten nach oben, Deckel von außen nach innen
    def zyl(s, r, l, o, d, mat, n=20, f=.006, r2=None, offen=False, **k):
        """Zylinder, Mitte o, Länge l; offen = ohne Boden (d zeigt nach außen)"""
        r2 = r if r2 is None else r2; h = l / 2; f = min(f, r * .4, l * .3) if FEIN else 0
        PR = ([] if offen else [(0, -h)]) + ([(r - f, -h), (r, -h + f)] if f and not offen else [(r, -h)]) + ([(r2, h - f), (r2 - f, h)] if f else [(r2, h)]) + [(0, h)]; return s.dreh(PR, o, d, mat, n, **k)
    def schraube(s, o, d, r=.013, h=.010, mat='lack', n=6):
        if not FEIN: return s
        d = ACHSE.get(d, d) if isinstance(d, str) else d; w = vek(d) / np.linalg.norm(d); return s.dreh([(r, -h * .3), (r, h * .75), (r * .8, h), (0, h)] if r > .0205 else [(r, -h * .3), (r * .9, h), (0, h)], vek(o), w, mat, n, mini=True, hart=35)
    def schraeubchen(s, P, d, r=.012, h=.008, mat='lack'):
        for p in P: s.schraube(p, d, r, h, mat)
        return s
    def rohr(s, P, r, mat, n=6, zu=False, unter=0, r2=None, kappe=True, **k):
        """Rohr entlang eines Weges; unter > 0 = Zwischenpunkte (Catmull-Rom)"""
        P = [vek(p) for p in P]; n = n if FEIN else max(3, n - 3)
        if not FEIN: unter = min(unter, 2)
        if unter:
            Q = []; m = len(P)
            for i in range(m if zu else m - 1):
                a, b, c, d = (P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]) if zu else (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m - 1)])
                for j in range(unter): t = j / unter; Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            P = Q if zu else Q + [P[-1]]
        m = len(P); V, F = [], []; u = None; R = np.linspace(r, r if r2 is None else r2, m)
        for i in range(m):
            t = P[(i + 1) % m] - P[i - 1] if zu else P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; t = t / (np.linalg.norm(t) + 1e-12)
            if u is None: u, _, _ = basis(t)
            u = u - t * np.dot(u, t); u /= np.linalg.norm(u) + 1e-12; v = np.cross(t, u); V += [P[i] + R[i] * (math.cos(TAU * j / n) * u + math.sin(TAU * j / n) * v) for j in range(n)]
        for i in range(m if zu else m - 1):
            a, b = i * n, ((i + 1) % m) * n; F += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
        if kappe and not zu: F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
        return s.add(V, F, mat, hart=70, **k)
    def fertig(s):
        """alle Körper als Felder: P, N, Farbe, Extra, mini"""
        P = np.concatenate([k[0] for k in s.K]); N = np.concatenate([k[1] for k in s.K]); L = [len(k[0]) for k in s.K]; C = np.zeros((len(P), 4)); X = np.zeros((len(P), 4)); mi = np.zeros(len(P), bool); o = 0
        for (p, n, mat, mini, sl), l in zip(s.K, L):
            r, g, b, tarn, rau, met, sf = MAT[mat]; C[o:o + l] = (math.sqrt(r), math.sqrt(g), math.sqrt(b), .5 * tarn + .495 * s.ao); q = slice(o, o + l); X[q, 0] = rau; X[q, 1] = met; X[q, 2] = np.clip((s.schlamm(p, n) if sl is None else sl) * sf, 0, 1); X[q, 3] = np.clip(n[:, 2], 0, 1) ** 2 if s.staub else 0; mi[q] = mini; o += l
        return P, N, C, X, mi
    def schlamm(s, p, n): return np.clip((1.25 - p[:, 2]) / 1.0, 0, 1) ** 1.3

# ---------- Backen und Schreiben ----------
def cycles(proben):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = proben; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8
def netz(name, P, N=None):
    me = bpy.data.meshes.new(name); n = len(P); me.vertices.add(n); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(n); me.loops.foreach_set('vertex_index', np.arange(n, dtype=np.int32)); me.polygons.add(n // 3); me.polygons.foreach_set('loop_start', np.arange(0, n, 3, dtype=np.int32)); me.update(calc_edges=True)
    if N is not None: me.polygons.foreach_set('use_smooth', [True] * (n // 3)); me.normals_split_custom_set(N.tolist())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def abwickeln(P, N, groesse, rand=3):
    """Karten je Körper: benachbarte Dreiecke mit ähnlicher Richtung, eben aufgelegt, als Rechtecke in Zeilen gepackt (überlappt nie); Ergebnis in 0 … 1"""
    T = P.reshape(-1, 3, 3); nt = len(T); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fl = np.linalg.norm(fn, axis=1); fn /= np.maximum(fl, 1e-15)[:, None]; q, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True); inv = inv.ravel().reshape(-1, 3); ka = {}
    for i in range(nt):
        for a, b in ((0, 1), (1, 2), (2, 0)): u, v = inv[i, a], inv[i, b]; ka.setdefault((min(u, v), max(u, v)), []).append(i)
    nb = [[] for _ in range(nt)]
    for l in ka.values():
        if len(l) == 2: nb[l[0]].append(l[1]); nb[l[1]].append(l[0])
    offen = np.ones(nt, bool); K = []; co = math.cos(math.radians(50))
    for i in np.argsort(-fl):
        if not offen[i]: continue
        offen[i] = False; k = [i]; st = [i]; n = fn[i]
        while st:
            for m in nb[st.pop()]:
                if offen[m] and fn[m] @ n > co: offen[m] = False; k.append(m); st.append(m)
        u, v, _ = basis(n); p = T[k].reshape(-1, 3); c = np.stack([p @ u, p @ v], 1); E = c.reshape(-1, 3, 2); E = (np.roll(E, -1, 1) - E).reshape(-1, 2); E = E[np.argsort(-(E ** 2).sum(1))[:40]]; best = None
        for w_ in np.unique(np.round(np.arctan2(E[:, 1], E[:, 0]) % (PI / 2), 3)):                     # Drehung mit dem kleinsten Rechteck
            d = np.stack([c[:, 0] * math.cos(w_) + c[:, 1] * math.sin(w_), c[:, 1] * math.cos(w_) - c[:, 0] * math.sin(w_)], 1); q_ = np.ptp(d, axis=0); f = q_[0] * q_[1]
            if best is None or f < best[0] - 1e-12: best = (f, d)
        c = best[1] - best[1].min(0); w, h = c.max(0)
        if h > w: c = np.stack([c[:, 1], w - c[:, 0]], 1); w, h = h, w
        K.append((k, c, w, h))
    K.sort(key=lambda k: -k[3]); lo, hi = 1., 4000.
    def packen(m):                                             # m = Pixel je Meter
        x = y = z = 0; O = []
        for _, _, w, h in K:
            a, b = math.ceil(w * m) + 1 + rand, math.ceil(h * m) + 1 + rand
            if a > groesse: return None
            if x + a > groesse: x = 0; y += z; z = 0
            if y + b > groesse: return None
            O.append((x, y)); x += a; z = max(z, b)
        return O
    for _ in range(26):
        m = (lo + hi) / 2
        if packen(m): lo = m
        else: hi = m
    O = packen(lo); U = np.zeros((nt, 3, 2))
    for (k, c, w, h), (x, y) in zip(K, O): U[k] = ((c * lo + (x + .5 + rand / 2, y + .5 + rand / 2)) / groesse).reshape(-1, 3, 2)
    print(f'  {len(K)} Karten, {lo:.0f} Pixel je Meter'); return U.reshape(-1, 2)
def backen(o, uv, groesse, proben, weite, fein):
    me = o.data; l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', uv.astype(np.float32).ravel()); img = bpy.data.images.new('ao', groesse, groesse, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    m = bpy.data.materials.new('back'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; ti = N.new('ShaderNodeTexImage'); ti.image = img; nt.nodes.active = ti; out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L.new(em.outputs[0], out.inputs[0]); co = N.new('ShaderNodeCombineColor')
    a = N.new('ShaderNodeAmbientOcclusion'); a.samples = 4; a.inputs['Distance'].default_value = weite; L.new(a.outputs['AO'], co.inputs[0]); b = N.new('ShaderNodeAmbientOcclusion'); b.samples = 4; b.inputs['Distance'].default_value = fein; L.new(b.outputs['AO'], co.inputs[2])
    be = N.new('ShaderNodeBevel'); be.samples = 4; be.inputs['Radius'].default_value = .020; ge = N.new('ShaderNodeNewGeometry'); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(be.outputs[0], d.inputs[0]); L.new(ge.outputs['True Normal'], d.inputs[1]); s = N.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; s.inputs[0].default_value = 1; L.new(d.outputs['Value'], s.inputs[1]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 3.; mu.use_clamp = True; L.new(s.outputs[0], mu.inputs[0]); m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(mu.outputs[0], m2.inputs[0]); L.new(b.outputs['AO'], m2.inputs[1]); L.new(m2.outputs[0], co.inputs[1]); L.new(co.outputs[0], em.inputs[0])
    me.materials.append(m); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; cycles(proben); t = time.time(); bpy.ops.object.bake(type='EMIT', margin=4, margin_type='EXTEND', use_clear=True, target='IMAGE_TEXTURES'); A = np.zeros(groesse * groesse * 4, np.float32); img.pixels.foreach_get(A); A = A.reshape(groesse, groesse, 4)[:, :, :3]; print(f'  gebacken {groesse}² in {time.time() - t:.0f} s'); return A
def glb(pfad, teile, bild, info):
    """teile = [(name, P, N, UV, C, X)], alles nicht indiziert; schreibt zusammengelegte Ecken"""
    B, bv, ac, me, kn = bytearray(), [], [], [], []
    def puffer(d, ziel):
        while len(B) % 4: B.append(0)
        bv.append({'buffer': 0, 'byteOffset': len(B), 'byteLength': len(d), **({'target': ziel} if ziel else {})}); B.extend(d); return len(bv) - 1
    ges = 0
    for name, P, N, U, C, X in teile:
        roh = np.zeros(len(P), dtype=[('p', '<f4', 3), ('n', 'i1', 4), ('u', '<u2', 2), ('c', 'u1', 4), ('x', 'u1', 4)]); roh['p'] = np.round(P, 5); roh['n'][:, :3] = np.round(np.clip(N, -1, 1) * 127); roh['u'] = np.round(np.clip(np.stack([U[:, 0], 1 - U[:, 1]], 1), 0, 1) * 65535); roh['c'] = np.round(np.clip(C, 0, 1) * 255); roh['x'] = np.round(np.clip(X, 0, 1) * 255)
        q, inv = np.unique(roh, return_inverse=True); inv = inv.ravel().reshape(-1, 3); inv = inv[(inv[:, 0] != inv[:, 1]) & (inv[:, 1] != inv[:, 2]) & (inv[:, 0] != inv[:, 2])]; ges += len(inv); at = {}
        def acc(d, ct, ty, norm, extra={}): ac.append({'bufferView': puffer(d.tobytes(), 34962), 'componentType': ct, 'count': len(q), 'type': ty, **({'normalized': True} if norm else {}), **extra}); return len(ac) - 1
        at['POSITION'] = acc(np.ascontiguousarray(q['p']), 5126, 'VEC3', False, {'min': [float(v) for v in q['p'].min(0)], 'max': [float(v) for v in q['p'].max(0)]}); n4 = np.ascontiguousarray(q['n']); bvn = puffer(n4.tobytes(), 34962); bv[bvn]['byteStride'] = 4; ac.append({'bufferView': bvn, 'componentType': 5120, 'count': len(q), 'type': 'VEC3', 'normalized': True}); at['NORMAL'] = len(ac) - 1
        at['TEXCOORD_0'] = acc(np.ascontiguousarray(q['u']), 5123, 'VEC2', True); at['_FARBE'] = acc(np.ascontiguousarray(q['c']), 5121, 'VEC4', True); at['_EXTRA'] = acc(np.ascontiguousarray(q['x']), 5121, 'VEC4', True)
        gr = len(q) > 65535; idx = inv.astype('<u4' if gr else '<u2').ravel(); ac.append({'bufferView': puffer(idx.tobytes(), 34963), 'componentType': 5125 if gr else 5123, 'count': len(idx), 'type': 'SCALAR'}); me.append({'name': name, 'primitives': [{'attributes': at, 'indices': len(ac) - 1, 'material': 0}]}); kn.append({'name': name, 'mesh': len(me) - 1}); print(f'  {name:14s} {len(inv):6d} Dreiecke {len(q):6d} Ecken  x {P[:,0].min():.2f}…{P[:,0].max():.2f}  y {P[:,1].min():.2f}…{P[:,1].max():.2f}  z {P[:,2].min():.2f}…{P[:,2].max():.2f}')
    j = {'asset': {'version': '2.0', 'generator': 'nato_fahnen2/blender/panzer.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': list(range(len(kn))), 'extras': info}], 'nodes': kn, 'meshes': me, 'accessors': ac, 'materials': [{'name': 'lack'}]}
    if bild is not None:
        b = io.BytesIO(); Image.fromarray(np.round(np.clip(bild[::-1], 0, 1) * 255).astype(np.uint8)).save(b, 'JPEG', quality=91, subsampling=0); i = puffer(b.getvalue(), None); j['images'] = [{'bufferView': i, 'mimeType': 'image/jpeg'}]; j['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]; j['textures'] = [{'source': 0, 'sampler': 0}]; j['materials'][0]['occlusionTexture'] = {'index': 0}
    while len(B) % 4: B.append(0)
    j['bufferViews'] = bv; j['buffers'] = [{'byteLength': len(B)}]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); os.makedirs(AUS, exist_ok=True)
    with open(pfad, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(t) + 8 + len(B)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
    print(f'→ {os.path.basename(pfad)}: {ges} Dreiecke, {os.path.getsize(pfad) / 1e6:.1f} MB'); return ges
ALTBILD = 'altbild' in sys.argv                                 # nur Farben oder Rauheit geändert: gebackenes Bild aus der vorhandenen Datei weiterverwenden
def altes_bild(name):
    d = open(os.path.join(AUS, name + '.glb'), 'rb').read(); l = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + l]); v = j['bufferViews'][j['images'][0]['bufferView']]; b = d[28 + l + v['byteOffset']:][:v['byteLength']]; return np.asarray(Image.open(io.BytesIO(b)), np.float32)[::-1].copy() / 255
def ausgeben(name, teile, info=None, groesse=2048, proben=24, lagen={}, decken=(), weite=.8, fein=.07, back=True):
    """teile: Liste von Bau; lagen[name] = Verschiebung beim Backen (damit bewegliche Teile einander nicht fest verschatten); decken = zusätzliche Bau-Körper, die nur Schatten geben"""
    t = time.time(); D = [(b.name, *b.fertig()) for b in teile]; UV = [np.full((len(d[1]), 2), .002) for d in D]; bild = None
    if back:
        bpy.ops.wm.read_factory_settings(use_empty=True); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; G = [~d[5] for d in D]; PA = np.concatenate([d[1][g] + vek(lagen.get(d[0], (0, 0, 0))) for d, g in zip(D, G)]); NA = np.concatenate([d[2][g] for d, g in zip(D, G)]); r = 6 / groesse; u = r + (1 - r) * abwickeln(PA, NA, groesse - 8); print(f'  {name}: {len(PA) // 3} Dreiecke abgewickelt, {time.time() - t:.0f} s')
        o = netz('ziel', PA, NA); mi = [netz(f'mini{i}', d[1][~g] + vek(lagen.get(d[0], (0, 0, 0)))) for i, (d, g) in enumerate(zip(D, G)) if (~g).any()]
        for i, (b, ort) in enumerate(decken): P = b.fertig()[0]; netz(f'decke{i}', P + vek(ort))
        bild = altes_bild(name) if ALTBILD else backen(o, u, groesse, proben, weite, fein); k = max(4, groesse // 400); bild[:k, :k] = (1, 0, 1); q = 0
        for i, g in enumerate(G): n = int(g.sum()); UV[i][g] = u[q:q + n]; q += n
    return glb(os.path.join(AUS, name + '.glb'), [(d[0], d[1], d[2], uv, d[3], d[4]) for d, uv in zip(D, UV)], bild, info or {})

# ======================================================================================================================
# A) Kampfpanzer
# ======================================================================================================================
KX, KB = 1.42, .62                                             # Kettenmitte, Kettenbreite
ROLLEN = [2.30, 1.50, .70, -.10, -.90, -1.70, -2.50]; RR = .35; ZI, ZA = .034, .052      # Laufrollen (y), Radius; Bolzenlinie bis Innen- und Außenseite der Kette
ZR = ZA + ZI + RR; LEIT = (3.12, .80, .30); TRIEB = (-3.34, .80, .32); STUETZ = [2.05, .70, -.90, -2.35]; RING = (0., .35, 1.72); ROHRZ = (0., .95, .42)       # Leitrad, Triebrad (y, z, Radius), Turmmitte, Rohrlager (im Turm)
def kettenweg():
    """Bolzenlinie der Kette als Punktliste (y, z), gegen den Uhrzeigersinn, Beginn unten in der Mitte; dieselbe Rechnung wie in panzer.js"""
    K = [(ROLLEN[-1], ZR, RR + ZI), (ROLLEN[0], ZR, RR + ZI), (LEIT[0], LEIT[1], LEIT[2] + ZI), (TRIEB[0], TRIEB[1], TRIEB[2] + ZI)]; n = len(K); W = []
    for i in range(n): a, b = K[i], K[(i + 1) % n]; d = math.hypot(b[0] - a[0], b[1] - a[1]); W.append(math.atan2(b[1] - a[1], b[0] - a[0]) + math.asin((a[2] - b[2]) / d))
    P = []
    for i in range(n):
        a, b, t0, t1 = K[i], K[(i + 1) % n], W[i], W[(i + 1) % n]
        while t1 < t0: t1 += TAU
        p = (a[0] + a[2] * math.sin(t0), a[1] - a[2] * math.cos(t0)); q = (b[0] + b[2] * math.sin(t0), b[1] - b[2] * math.cos(t0)); m = 40
        for j in range(m): u = j / m; h = -.022 * abs(math.sin(u * PI * 4.5)) if i == 2 else 0; P.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + h))
        k = max(3, int((t1 - t0) / .12))
        for j in range(k): t = t0 + (t1 - t0) * j / k; P.append((b[0] + b[2] * math.sin(t), b[1] - b[2] * math.cos(t)))
    P = np.array(P); i0 = int(np.argmin(np.where(P[:, 1] < ZA + .001, abs(P[:, 0]), 9e9))); return np.roll(P, -i0, 0)
def auf_weg(P, N, vor=0.):
    Q = np.vstack([P, P[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); L = s[-1]; out = []
    for i in range(N): x = (i * L / N + vor) % L; k = min(np.searchsorted(s, x, 'right') - 1, len(P) - 1); u = (x - s[k]) / (s[k + 1] - s[k]); p = Q[k] + (Q[k + 1] - Q[k]) * u; a = (x + .05) % L; b = (x - .05) % L; f = lambda z: (lambda j: Q[j] + (Q[j + 1] - Q[j]) * ((z - s[j]) / (s[j + 1] - s[j])))(min(np.searchsorted(s, z, 'right') - 1, len(P) - 1)); d = f(a) - f(b); out.append((p, math.atan2(d[1], d[0])))
    return out, L

def glied(name='glied'):
    """ein Kettenglied: x quer, y längs, −z = Außenseite (Boden)"""
    B = Bau(name, staub=False, ao=.70); T = .1875; B.schlamm = lambda p, n: np.clip(.27 - .7 * abs(n[:, 2]), .06, 1)
    if FEIN:
        B.huelle([(x * .262, y * .080, z) for x in (-1, 1) for y in (-1, 1) for z in (-.024, .024)], 'kette', 0); B.zyl(.020, .53, (0, T / 2, 0), 'x', 'kette', 6, 0, offen=True)
        for s in (-1, 1):
            B.huelle([(s * (.158 + x * (1 if z < -.03 else 1.12)), y * (1 if z < -.03 else 1.10), z) for x in (-.084, .084) for y in (-.066, .066) for z in (-ZA, -.022)], 'polster', 0); B.huelle([(s * x, y, z) for x in (.268, .312) for y in (-.052, .112) for z in (-.034, .034)], 'kette', 0)
        B.huelle([(x * .032, y * .055, -.0) for x in (-1, 1) for y in (-1, 1)] + [(x * .014, y * .026, .105) for x in (-1, 1) for y in (-1, 1)], 'blank', 0, schlamm=.35)
    else: B.huelle([(x * .31, y * .082, z) for x in (-1, 1) for y in (-1, 1) for z in (-ZA, .024)], 'kette', 0);
    return B
def rolle():
    B = Bau('rolle', staub=False, ao=.80); n = 28; B.schlamm = lambda p, n: np.clip(.10 + 1.0 * np.hypot(p[:, 1], p[:, 2]) ** 1.5, 0, .5)
    for s, w in ((1, 1), (-1, 0)):                             # außen genau, innen einfach
        x = s * .125; B.dreh([(.262, -.066), (RR - .008, -.066), (RR, -.052), (RR, .054), (RR - .010, .068), (.268, .066)] if w else [(.262, -.066), (RR, -.060), (RR, .060)], (x, 0, 0), 'x', 'gummi', n if w else 20)
        if w: B.dreh([(.272, .064), (.258, .068), (.236, .022), (.150, .010), (.118, .034)], (x, 0, 0), 'x', 'rad', n); B.dreh([(.120, .030), (.112, .080), (.088, .098), (.064, .112), (0, .114)], (x, 0, 0), 'x', 'rad', 14)
        else: B.dreh([(0, -.040), (.110, -.040), (.236, -.022), (.266, -.064)], (x, 0, 0), 'x', 'rad', 14)
    B.zyl(.10, .16, (0, 0, 0), 'x', 'schwarz', 10, 0)
    for k in range(8): a = TAU * k / 8; B.schraube((.152, .178 * math.cos(a), .178 * math.sin(a)), 'x', .015, .016, 'rad')
    for k in range(5): a = TAU * (k + .5) / 5; B.schraube((.218, .088 * math.cos(a), .088 * math.sin(a)), 'x', .010, .012, 'rad', 4)
    return B
def triebrad():
    B = Bau('trieb', staub=False, ao=.80); B.schlamm = lambda p, n: p[:, 0] * 0 + .30; r = TRIEB[2]; Z = 12
    for s in (-1, 1):
        P = []
        for k in range(Z):
            for da, rr in ((-.42, r - .035), (-.24, r + .012), (-.12, r + .050), (.12, r + .050), (.24, r + .012), (.42, r - .035)): a = TAU * (k + da) / Z; P.append((rr * math.cos(a), rr * math.sin(a)))
        B.prisma(P, s * .245 - .016, s * .245 + .016, 'kette', 0, ang=60); B.dreh([(.205, 0), (.245, .010), (.245, .040), (.190, .052), (.120, .056), (.105, .085), (.060, .095), (0, .095)] if s > 0 else [(0, -.02), (.24, -.02)], (s * .245 + (.012 if s > 0 else 0), 0, 0), 'x', 'rad', 24)
    B.zyl(.20, .46, (0, 0, 0), 'x', 'rad', 18, 0)
    for k in range(12): a = TAU * k / 12; B.schraube((.311, .150 * math.cos(a), .150 * math.sin(a)), 'x', .014, .014, 'rad')
    return B
def leitrad():
    B = Bau('leit', staub=False, ao=.80); B.schlamm = lambda p, n: p[:, 0] * 0 + .30; r = LEIT[2]
    for s in (-1, 1): B.dreh([(.19, -.05), (r - .006, -.055), (r, -.045), (r, .045), (r - .006, .055), (.225, .055), (.205, .010), (.115, .014), (.100, .060), (.060, .078), (0, .078)] if s > 0 else [(0, -.05), (r - .006, -.055), (r, -.045), (r, .045), (.2, .05)], (s * .135, 0, 0), 'x', 'rad', 26)
    B.zyl(.09, .2, (0, 0, 0), 'x', 'schwarz', 10, 0)
    for k in range(8): a = TAU * k / 8; B.schraube((.160, .160 * math.cos(a), .160 * math.sin(a)), 'x', .014, .014, 'rad')
    return B

def luke(B, o, r, neig=0., griff=True, fein=True):
    """runde Luke mit Ring, Deckel, Scharnier, Griff"""
    x, y, z = o; B.dreh([(r + .055, -.02), (r + .055, .030), (r + .040, .045), (r + .008, .045), (r + .004, .020)], o, 'z', 'lack', 28); B.dreh([(r, .018), (r, .046), (r - .015, .060), (r * .55, .076), (0, .080)], o, 'z', 'lack', 28)
    if not FEIN: return
    B.quader((.20, .10, .035), (x, y - r - .035, z + .045), 'lack', .008); B.zyl(.016, .24, (x, y - r - .060, z + .062), 'x', 'lack', 8, .003)
    if griff: B.rohr([(x - .07, y + r * .45, z + .070), (x - .07, y + r * .45, z + .115), (x + .07, y + r * .45, z + .115), (x + .07, y + r * .45, z + .070)], .009, 'lack', 6)
    for k in range(10): a = TAU * k / 10 + .3; B.schraube((x + (r + .032) * math.cos(a), y + (r + .032) * math.sin(a), z + .044), 'z', .010, .010)
def winkelspiegel(B, o, a, b=.15, mat='lack'):
    """Winkelspiegel: a = Blickrichtung (Bogenmaß, 0 = vorn)"""
    m = B.marke(); B.huelle([(x * b / 2, -.06, 0) for x in (-1, 1)] + [(x * b / 2, .05, 0) for x in (-1, 1)] + [(x * b / 2, .035, .085) for x in (-1, 1)] + [(x * b / 2, -.05, .095) for x in (-1, 1)], mat, .007)
    B.quader((b * .80, .012, .048), (0, .046, .052), 'optik', .002, rot=(.17, 0, 0)); B.bewegen(m, o, (0, 0, a))
def kanister(B, o, rz=0.):
    m = B.marke(); B.quader((.34, .15, .44), (0, 0, .22), 'plane', .028, seg=2 if FEIN else 1); B.zyl(.024, .05, (.10, 0, .455), 'z', 'gurt', 8, .004)
    if FEIN: B.rohr([(-.12, 0, .43), (-.12, 0, .49), (.03, 0, .49), (.03, 0, .43)], .012, 'plane', 6); [B.quader((.26, .006, .012), (0, s * .076, z), 'plane', .003, mini=True) for s in (-1, 1) for z in (.10, .20, .30)]
    B.bewegen(m, o, (0, 0, rz))
def planenrolle(B, a, b, r, mat='plane2', gurte=3, saat=1):
    """zusammengerollte Plane mit Dellen und Gurten zwischen a und b"""
    R_ = np.random.default_rng(saat); a, b = vek(a), vek(b); L = np.linalg.norm(b - a); u, v, w = basis(b - a); n = 14 if FEIN else 8; m = 15 if FEIN else 4; ph = R_.random(4) * TAU; V, F = [], []
    for i in range(m):
        t = i / (m - 1); e = 1 - .30 * (abs(2 * t - 1) ** 9); g = 1 - .13 * max(math.exp(-((t - (k + 1) / (gurte + 1)) / .030) ** 2) for k in range(gurte))
        for j in range(n): q = TAU * j / n; rr = r * e * g * (1 + .055 * math.sin(3 * q + ph[0] + 2.1 * t) + .045 * math.sin(2 * q + 9 * t + ph[1]) + .03 * math.sin(5 * q - 14 * t + ph[2])); V.append(a + w * L * t + rr * (math.cos(q) * u + math.sin(q) * v * .90))
    for i in range(m - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]; B.add(V, F, mat, hart=80)
    if FEIN: [B.dreh([(r * .90, -.022), (r * .955, -.018), (r * .955, .018), (r * .90, .022)], a + w * L * (k + 1) / (gurte + 1), w, 'gurt', 14) for k in range(gurte)]
def netzsack(B, o, g, mat='plane', saat=3):
    """Tarnnetzballen: weicher, unregelmäßiger Klumpen"""
    R_ = np.random.default_rng(saat); n, m = (14, 9) if FEIN else (8, 5); V, F = [], []; ph = R_.random(6) * TAU
    for i in range(m + 1):
        t = PI * i / m
        for j in range(n): q = TAU * j / n; e = lambda x: math.copysign(abs(x) ** .62, x); k = 1 + .07 * math.sin(4 * q + ph[0] + 3 * t) + .06 * math.sin(3 * t * 2 + ph[1] + 2 * q) + .05 * math.sin(7 * q + ph[2]); V.append((o[0] + g[0] / 2 * e(math.sin(t)) * e(math.cos(q)) * k, o[1] + g[1] / 2 * e(math.sin(t)) * e(math.sin(q)) * k, o[2] - g[2] / 2 * e(math.cos(t)) * (1 + .05 * math.sin(3 * q + ph[3]))))
    for i in range(m): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    B.add(V, F, mat, hart=80)
def oese(B, o, d=(0, 1, 0), r=.055, t=.016, mat='lack'):
    """Ring aus Rundstahl, steht in der Ebene aus d und z"""
    d = vek(d); d /= np.linalg.norm(d); B.rohr([vek(o) + r * (math.cos(TAU * k / 10) * d + math.sin(TAU * k / 10) * vek((0, 0, 1))) for k in range(10)], t, mat, 6, zu=True)
def schaekel(B, o):
    """Abschlepphaken mit Schäkel am Bug oder Heck; o = Mitte am Blech, zeigt nach +y"""
    x, y, z = o; [B.huelle([(x + s * .055 + dx, y + p, z + q) for dx in (-.016, .016) for p, q in ((-.03, -.10), (.13, -.045), (.16, 0), (.13, .045), (-.03, .10))], 'lack', .006) for s in (-1, 1)]; B.zyl(.026, .19, (x, y + .105, z), 'x', 'kette', 10, .004)
    if FEIN: B.rohr([(x - .03, y + .105, z - .01), (x - .055, y + .16, z - .07), (x - .035, y + .20, z - .15), (x, y + .21, z - .175), (x + .035, y + .20, z - .15), (x + .055, y + .16, z - .07), (x + .03, y + .105, z - .01)], .017, 'kette', 7, unter=2)

def wanne(mitfahrwerk=False):
    B = Bau('wanne'); L = 'lack'
    # Wanne zwischen den Ketten und Kästen über den Ketten
    dz = lambda y: 1.68 - max(0, y - 1.75) * .2512            # Oberseite: flaches Deck, vorn schräge Bugplatte
    B.prisma([(1.75, 1.68), (3.80, dz(3.80)), (3.83, 1.10), (3.24, .47), (-3.52, .47), (-3.80, .82), (-3.84, 1.60), (-3.78, 1.68)], -1.075, 1.075, L, .014)
    for s in (-1, 1): B.prisma([(1.75, 1.679), (3.60, dz(3.60)), (3.60, dz(3.6) - .045), (3.0, 1.235), (-3.6, 1.255), (-3.80, 1.33), (-3.84, 1.60), (-3.78, 1.679)], s * 1.07, s * 1.755, L, .014)
    if FEIN:                                                   # Schweißnähte entlang der großen Kanten
        for s in (-1, 1): B.rohr([(s * 1.076, 3.62, dz(3.62) + .002), (s * 1.076, 1.75, 1.683), (s * 1.076, -3.74, 1.683)], .007, L, 4, mini=True)
        B.rohr([(-1.74, 1.752, 1.682), (1.74, 1.752, 1.682)], .008, L, 4, mini=True)
    # Zusatzpanzer auf dem Bug: zwei Platten mit Fuge, verschraubt
    n = math.atan(.2512); ny, nz = math.sin(n), math.cos(n)
    for a, b in ((2.62, 3.10), (3.125, 3.70)):
        for x0, x1 in ((-1.04, -.006), (.006, 1.04)):
            B.huelle([(x, y + ny * h, dz(y) + nz * h) for x in (x0, x1) for y in (a, b) for h in (-.01, .028)], L, .007)
            if FEIN: B.schraeubchen([(x, y + ny * .028, dz(y) + nz * .028) for x in (x0 + .06 if x0 < 0 else x0 + .06, x1 - .06) for y in (a + .06, b - .06)], (0, ny, nz), .016, .012)
    # untere Bugplatte: Schäkel, Klappe
    for s in (-1, 1): schaekel(B, (s * .72, 3.62, .86)); schaekel_m = B.marke()
    B.huelle([(x, 3.83 - (1.10 - z) * .9365 + h * .73, z - h * .68) for x in (-.36, .36) for z in (.66, .98) for h in (0, .022)], L, .006)
    if FEIN: B.schraeubchen([(x, 3.83 - (1.10 - z) * .9365 + .022 * .73, z - .022 * .68) for x in (-.31, 0, .31) for z in (.70, .94)], (0, .73, -.68), .014, .010)
    # Fahrerluke vorn rechts, Winkelspiegel davor
    m = B.marke(); B.huelle([(x, y, z) for x in (.24, .86) for y in (-.27, .27) for z in (0, .040)], L, .010); B.huelle([(x, y, .038) for x in (.28, .82) for y in (-.23, .23)] + [(x, y, .062) for x in (.31, .79) for y in (-.20, .20)], L, .006); B.zyl(.018, .30, (.55, -.285, .045), 'x', L, 8, .003); B.rohr([(.47, .06, .06), (.47, .06, .10), (.63, .06, .10), (.63, .06, .06)], .009, L); B.bewegen(m, (0, 2.27, dz(2.27) + .002), (-n, 0, 0))
    for x, a in ((.36, .30), (.55, 0), (.74, -.30)): winkelspiegel(B, (x, 2.60 - abs(a) * .12, dz(2.60) - .012), a, .15)
    # Scheinwerfergruppen auf den Kotflügeln: Gehäuse, Lampen, Schutzbügel
    for s in (-1, 1):
        x, y, z = s * 1.38, 3.26, dz(3.26); B.huelle([(x + a * .20, y - .10, z - .02) for a in (-1, 1)] + [(x + a * .20, y + .09, z - .05) for a in (-1, 1)] + [(x + a * .19, y - .08, z + .155) for a in (-1, 1)] + [(x + a * .19, y + .06, z + .150) for a in (-1, 1)], L, .010)
        for dx, r in ((-.085, .068), (.085, .058)): B.dreh([(r + .012, -.02), (r + .012, .030), (r, .034), (r - .004, .012), (r * .75, .004), (0, -.004)], (x + dx, y + .070, z + .062), (0, 1, -.10), 'schwarz', 16)
        B.quader((.075, .02, .045), (x + s * .005, y + .075, z + .135), 'gelbglas', .004)
        if FEIN:
            for dx in (-.225, .225): B.rohr([(x + dx, y - .16, z - .01), (x + dx, y - .13, z + .20), (x + dx, y + .10, z + .215), (x + dx, y + .20, z + .12), (x + dx, y + .22, z - .055)], .011, L, 6, unter=2)
            B.rohr([(x - .225, y + .10, z + .215), (x + .225, y + .10, z + .215)], .010, L, 6); B.rohr([(x - .225, y - .12, z + .200), (x + .225, y - .12, z + .200)], .010, L, 6)
        # Klappspiegel
        if FEIN: X = s * 1.66; B.rohr([(X, 2.98, dz(2.98)), (X + s * .02, 3.00, dz(2.98) + .20), (X + s * .10, 3.02, dz(2.98) + .30)], .010, 'schwarz', 6, unter=3); B.quader((.15, .035, .20), (X + s * .13, 3.02, dz(2.98) + .33), 'schwarz', .012, rot=(0, 0, s * .15)); B.quader((.125, .006, .172), (X + s * .13 - s * .002, 3.0005, dz(2.98) + .33), 'chrom', 0, rot=(0, 0, s * .15), mini=True)
    # Abschleppseile auf beiden Seitendecks, mit Kauschen und Schellen
    for s in (-1, 1):
        w = [(s * 1.30, 1.55, 1.712), (s * 1.31, 1.2, 1.706), (s * 1.33, .4, 1.704), (s * 1.31, -.4, 1.706), (s * 1.33, -1.2, 1.704), (s * 1.42, -1.62, 1.706), (s * 1.53, -1.40, 1.706), (s * 1.54, -.8, 1.704), (s * 1.53, .2, 1.706), (s * 1.54, 1.1, 1.706), (s * 1.52, 1.50, 1.712)]
        B.rohr(w, .017, 'seil', 6, unter=4)
        for p in (w[0], w[-1]): B.rohr([(p[0] + .042 * math.cos(q) , p[1] + .06 + .055 * math.sin(q), 1.712) for q in [TAU * k / 9 for k in range(9)]], .017, 'seil', 5, zu=True); B.zyl(.026, .10, (p[0], p[1] - .06, 1.712), 'y', 'kette', 8, .004)
        for y in (.75, -.85): B.quader((.31, .045, .012), (s * 1.42, y, 1.728), L, .003); [B.schraube((s * 1.42 + d, y, 1.734), 'z', .012, .010) for d in (-.13, 0, .13)]; [B.quader((.03, .045, .045), (s * 1.42 + d, y, 1.706), L, 0, mini=True) for d in (-.145, 0, .145)]
    # Werkzeug rechts hinten auf dem Seitendeck: Schaufel, Axt, Vorschlaghammer, Brechstange
    zt = 1.708
    B.rohr([(1.20, -1.95, zt), (1.20, -2.85, zt)], .017, 'holz', 8); B.huelle([(1.20 + dx, y, zt + dz_) for dx, y in ((-.10, -2.86), (.10, -2.86), (.105, -3.06), (0, -3.20), (-.105, -3.06)) for dz_ in (-.006, .006)], 'schwarz', 0); B.quader((.12, .03, .03), (1.20, -1.94, zt), 'holz', .008)
    B.rohr([(1.39, -2.0, zt), (1.39, -2.92, zt)], .018, 'holz', 8); B.huelle([(1.39 + a, -2.90 + b, zt + c) for a, b, c in ((-.05, -.04, -.02), (-.05, .04, -.02), (.05, -.05, -.02), (.05, .05, -.02), (-.05, -.04, .02), (-.05, .04, .02), (.05, -.05, .02), (.05, .05, .02), (.14, -.085, 0), (.14, .085, 0))], 'schwarz', .003)
    B.rohr([(1.60, -2.02, zt), (1.60, -2.78, zt)], .018, 'holz', 8); B.quader((.16, .075, .065), (1.60, -2.80, zt + .010), 'schwarz', .010)
    B.rohr([(1.29, -1.98, zt - .004), (1.29, -3.10, zt - .004), (1.30, -3.17, zt + .012)], .012, 'kette', 6)
    for y in (-2.22, -2.66): B.quader((.56, .035, .010), (1.40, y, zt + .026), L, .002); [B.quader((.022, .035, .050), (x, y, zt + .002), L, 0, mini=True) for x in (1.13, 1.245, 1.335, 1.50, 1.67)]
    # links hinten: Staukasten mit Deckel und Verschlüssen
    B.kasten((-1.16, -1.98, 1.675), (-1.70, -3.05, 1.80), L, .012); B.kasten((-1.150, -1.97, 1.797), (-1.71, -3.06, 1.822), L, .006)
    if FEIN: [B.quader((.05, .016, .06), (x, -1.965, 1.785), 'schwarz', .003) for x in (-1.30, -1.55)]; [B.zyl(.012, .09, (-1.145, y, 1.80), 'y', L, 8, .002) for y in (-2.2, -2.5, -2.8)]; [B.quader((.42, .014, .008), (-1.43, y, 1.825), L, 0, mini=True) for y in (-2.25, -2.50, -2.75)]
    # Motordeck: zwei runde Lüfter mit Ringen und Speichen, davor Lamellen
    for s in (-1, 1):
        o = (s * .56, -3.10, 1.68); B.dreh([(.50, -.01), (.50, .024), (.485, .034), (.455, .034), (.448, .012)], o, 'z', L, 30); B.dreh([(.45, .006), (0, .006)], o, 'z', 'dunkel', 24)
        for r in ((.40, .33, .26, .19) if FEIN else (.36, .22)): B.dreh([(r + .013, .008), (r + .009, .028), (r - .013, .008)], o, 'z', L, 26)
        B.dreh([(.12, .006), (.12, .030), (.10, .036), (0, .038)], o, 'z', L, 18)
        for k in range(8 if FEIN else 4): a = TAU * k / 8 + .2; B.quader((.36, .018, .018), (o[0] + .29 * math.cos(a), o[1] + .29 * math.sin(a), 1.710), L, 0, rot=(0, 0, a))
        for k in range(8): a = TAU * k / 8; B.schraube((o[0] + .47 * math.cos(a), o[1] + .47 * math.sin(a), 1.713), 'z', .011, .009)
        B.kasten((s * .08, -1.92, 1.675), (s * 1.02, -2.46, 1.692), 'dunkel', 0)
        for k in range(11 if FEIN else 5): y = -1.965 - k * (.045 if FEIN else .10); B.quader((.92, .030 if FEIN else .06, .008), (s * .55, y, 1.703), L, 0, rot=(.45, 0, 0), mini=True)
        for y0 in (-1.92, -2.46): B.quader((.98, .035, .035), (s * .55, y0, 1.697), L, .006)
        for x0 in (.075, 1.025): B.quader((.035, .56, .035), (s * x0, -2.19, 1.697), L, .006)
    B.kasten((-.06, -1.88, 1.675), (.06, -3.70, 1.694), L, .004); [B.schraube((0, y, 1.694), 'z', .014, .010) for y in np.linspace(-1.98, -3.6, 7)]
    if FEIN:
        for x, y in ((.30, -1.62), (-.42, -1.66)): B.dreh([(.105, -.01), (.105, .018), (.09, .028), (0, .030)], (x, y, 1.68), 'z', L, 20); B.quader((.14, .022, .020), (x, y, 1.715), L, .004)
        for s in (-1, 1): [B.schraube((s * x, 1.62, 1.682), 'z', .013, .010) for x in (.25, .55, .85, 1.25, 1.6)]
    # Heck: Auspuffgitter, Rücklichter, Kupplung, Schäkel, Ersatzkettenglieder, Kasten, Schmutzfänger
    B.kasten((-1.02, -3.835, 1.26), (1.02, -3.855, 1.60), 'dunkel', 0)
    for x0, x1 in ((-1.04, -.02), (.02, 1.04)):
        for z in (1.245, 1.612): B.kasten((x0, -3.83, z - .020), (x1, -3.895, z + .020), L, .006)
        for x in (x0, x1): B.kasten((x - .020, -3.83, 1.23), (x + .020, -3.895, 1.63), L, .006)
        for k in range(8 if FEIN else 4): z = 1.285 + k * (.042 if FEIN else .085); B.quader((x1 - x0 - .03, .040, .008), ((x0 + x1) / 2, -3.868, z), L, 0, rot=(-.6, 0, 0))
    for s in (-1, 1):
        x = s * 1.40; B.kasten((x - .15, -3.83, 1.39), (x + .15, -3.90, 1.57), L, .008)
        if FEIN: B.rohr([(x - .18, -3.84, 1.34), (x - .18, -3.96, 1.38), (x - .18, -3.96, 1.60), (x - .18, -3.84, 1.63)], .010, L, 6); B.rohr([(x + .18, -3.84, 1.34), (x + .18, -3.96, 1.38), (x + .18, -3.96, 1.60), (x + .18, -3.84, 1.63)], .010, L, 6); B.rohr([(x - .18, -3.96, 1.60), (x + .18, -3.96, 1.60)], .009, L, 6); B.rohr([(x - .18, -3.96, 1.38), (x + .18, -3.96, 1.38)], .009, L, 6)
        B.huelle([(s * x_, y, z) for x_ in (1.12, 1.74) for y, z in ((-3.80, 1.30), (-3.825, 1.30), (-3.895, .80), (-3.87, .80))], 'gummi', .004); B.quader((.62, .04, .05), (s * 1.43, -3.825, 1.285), L, .006); [B.schraube((s * x_, -3.85, 1.285), (0, -1, 0), .013, .010) for x_ in (1.2, 1.35, 1.5, 1.65)]
        m = B.marke(); schaekel(B, (s * .74, 3.76, .90)); B.bewegen(m, (0, 0, 0), (0, 0, PI));
        # Endantrieb
        B.dreh([(.25, 0), (.25, .10), (.22, .14)], (s * 1.05, TRIEB[0], TRIEB[1]), (s, 0, 0), L, 20)
    B.dreh([(.10, 0), (.10, .03), (.055, .04), (.045, .14), (.060, .16), (.060, .20), (.045, .215), (0, .215)], (0, -3.80, .86), (0, -1, 0), 'kette', 14); B.quader((.34, .03, .30), (0, -3.80, .88), L, .006); [B.schraube((sx * .13, -3.815, .88 + sz * .11), (0, -1, 0), .016, .012) for sx in (-1, 1) for sz in (-1, 1)]
    if FEIN:
        B.kasten((-.92, -3.80, 1.00), (-.46, -3.90, 1.17), L, .010); B.zyl(.055, .42, (-.69, -3.93, 1.085), 'x', 'schwarz', 14, .012); [B.quader((.03, .14, .13), (x, -3.92, 1.085), L, .004) for x in (-.80, -.58)]
        B.kasten((.42, -3.80, .98), (.92, -3.92, 1.19), L, .012); B.quader((.06, .02, .05), (.67, -3.925, 1.13), 'schwarz', .003)
        B.rohr([(1.0, -3.88, 1.20), (.55, -3.93, 1.205), (0, -3.935, 1.19), (-.5, -3.93, 1.205), (-1.0, -3.88, 1.20)], .017, 'seil', 6, unter=3)
        pass
    # vordere Schmutzfänger
    for s in (-1, 1): B.huelle([(s * x_, y, z) for x_ in (1.10, 1.74) for y, z in ((3.58, 1.21), (3.605, 1.21), (3.70, .80), (3.68, .80))], 'gummi', .004); B.quader((.64, .035, .05), (s * 1.42, 3.605, 1.195), L, .006)
    # Schürzen: vorn drei schwere Module, dahinter vier dünne Tafeln mit Gummistreifen
    for s in (-1, 1):
        X = lambda a: s * a; yk = [3.32, 2.36, 1.40, .44]
        for i in range(3):
            a, b = yk[i] - .008, yk[i + 1] + .008; P = [(a, 1.53), (b, 1.53), (b, .60), (a - (.34 if i == 0 else 0), .60)] + ([(a, .98)] if i == 0 else []); B.prisma(P, X(1.765), X(1.862), L, .016)
            if FEIN: [B.schraube((X(1.862), y, z), (s, 0, 0), .021, .014) for y in (a - .10, b + .10) for z in (1.44, 1.06 if i == 0 else .72)]; B.rohr([(X(1.86), (a + b) / 2 + .09, 1.40), (X(1.895), (a + b) / 2 + .08, 1.40), (X(1.895), (a + b) / 2 - .08, 1.40), (X(1.86), (a + b) / 2 - .09, 1.40)], .010, L, 5); B.quader((.012, .60, .34), (X(1.866), (a + b) / 2 - (.06 if i == 0 else 0), 1.10), L, .005); [B.quader((.10, .20, .022), (X(1.80), y, 1.536), L, .006) for y in (a - .20, b + .20)]; [B.schraube((X(1.825), y + d, 1.547), 'z', .014, .010) for y in (a - .20, b + .20) for d in (-.06, .06)]
        yk = [.44, -.56, -1.56, -2.56, -3.56]
        for i in range(4):
            a, b = yk[i] - .006, yk[i + 1] + .006; P = [(a, 1.52), (b, 1.52), (b, .74 if i < 3 else 1.06), (a - (0 if i < 3 else .42), .74), (a, .74)] if i == 3 else [(a, 1.52), (b, 1.52), (b, .74), (a, .74)]; P = P[:4] if i == 3 else P
            if i == 3: P = [(a, 1.52), (b, 1.52), (b, 1.10), (a - .38, .74), (a, .74)]
            B.prisma(P, X(1.782), X(1.812), L, .006)
            for z in (1.40, 1.00):
                if z > 1.2 or i < 3: B.quader((.018, a - b - .12, .045), (X(1.817), (a + b) / 2, z), L, .007)
            if i < 3: B.kasten((X(1.776), a - .01, .77), (X(1.796), b + .01, .61), 'gummi', .004); [B.schraube((X(1.812), y, .775), (s, 0, 0), .010, .008) for y in np.linspace(a - .10, b + .10, 4)]
            if FEIN: [B.schraube((X(1.812), y, z), (s, 0, 0), .015, .012) for y in (a - .07, b + .07) for z in (1.47, 1.20)]; [B.quader((.075, .14, .018), (X(1.785), y, 1.527), L, .005) for y in (a - .20, b + .20)]
        B.rohr([(X(1.765), 3.25, 1.40), (X(1.765), .5, 1.565), (X(1.765), -3.55, 1.565)], .013, L, 6)
    # Schwingarme und Stützrollen (meist verdeckt)
    for s in (-1, 1):
        for y in ROLLEN: B.huelle([(s * x, y + p * .9, ZR + q) for x in (1.06, 1.15) for p, q in ((-.06, -.06), (-.06, .06), (.36, .10), (.36, .22))], L, 0)
        for y in STUETZ: B.zyl(.085, .34, (s * KX, y, 1.045), 'x', 'gummi', 12, 0); B.zyl(.035, .3, (s * 1.18, y, 1.045), 'x', L, 8, 0)
    if FEIN: B.dreh([(.30, 0), (.30, .015), (.27, .02), (0, .02)], (0, .6, .472), (0, 0, -1), L, 16); B.dreh([(.22, 0), (.22, .015), (0, .02)], (0, -1.4, .472), (0, 0, -1), L, 14); [B.kasten((s * .55, 2.8, .475), (s * .62, -3.2, .455), L, .004) for s in (-1, 1)]
    if mitfahrwerk:
        W, _ = auf_weg(kettenweg(), 40)
        for s in (-1, 1):
            m = B.marke(); [B.huelle([(x * .31, q[0] + y * c - z * si, q[1] + y * si + z * c) for x in (-1, 1) for y in (-.17, .17) for z in (-ZA, .024)], 'kette', 0) for q, a in W for c, si in ((math.cos(a), math.sin(a)),)]; B.bewegen(m, (s * KX, 0, 0))
            for y in ROLLEN: B.dreh([(.10, -.19), (RR, -.19), (RR, .19), (.27, .19)], (s * KX, y, ZR), (s, 0, 0), 'gummi', 22); B.dreh([(.27, .185), (.24, .14), (.13, .13), (.11, .21), (0, .23)], (s * KX, y, ZR), (s, 0, 0), 'rad', 18)
            B.dreh([(LEIT[2], -.19), (LEIT[2], .19), (.2, .14), (0, .16)], (s * KX, LEIT[0], LEIT[1]), (s, 0, 0), 'rad', 18); B.dreh([(TRIEB[2], -.25), (TRIEB[2] + .02, .25), (.2, .28), (0, .33)], (s * KX, TRIEB[0], TRIEB[1]), (s, 0, 0), 'kette', 18)
    return B

def keil():
    """Kanten der vorderen Keile (rechte Seite) so, dass jede Fläche eben ist: k = Schneide, o = Oberkante, u = Unterkante"""
    k0, k1 = vek((.44, 2.20)), vek((1.38, .98)); e = (k1 - k0) / np.linalg.norm(k1 - k0); n = vek((e[1], -e[0])); q = lambda ab, x: (lambda p: (x, float(p[1] + e[1] * (x - p[0]) / e[0])))(k0 + n * ab)
    return dict(k=((*k0, .41), (*k1, .41)), o=((*q(.70, .44), .835), (*q(.70, 1.22), .835)), u=((*q(.70, .44), .095), (*q(.70, 1.22), .095)))
KEIL = keil()
def turm():
    """Turm, Ursprung = Mitte des Drehkranzes"""
    B = Bau('turm'); L = 'lack'; B.schlamm = lambda p, n: np.clip((.35 - p[:, 2]) / 1.2, 0, .22)
    B.dreh([(1.03, -.05), (1.03, .06), (1.00, .09)], (0, 0, 0), 'z', L, 48)
    # Kernkörper und Heckteil
    B.huelle([(s * x, y, z) for s in (-1, 1) for x, y, z in ((.46, .98, .07), (1.20, .02, .07), (1.24, -.42, .07), (1.24, -1.62, .07), (1.12, -1.80, .30), (.43, 1.02, .835), (1.19, .04, .835), (1.18, -1.80, .84))], L, .016)
    B.huelle([(s * x, y, z) for s in (-1, 1) for x, y, z in ((1.13, -1.70, .26), (1.10, -2.55, .30), (1.13, -1.70, .84), (1.09, -2.58, .82))], L, .016)
    # Keilmodule vorn (zwei je Seite) und an der Seite (zwei je Seite), mit Fugen, oben und unten geteilt
    v = lambda a, b, t: tuple(vek(a) + (vek(b) - vek(a)) * t)
    for s in (-1, 1):
        A = dict(k=KEIL['k'], o=KEIL['o'], u=KEIL['u'], i=((.44, .92, .5), (1.0, .02, .5)))
        for t0, t1 in ((0, .485), (.497, 1)):
            for teil in ('o', 'u'):
                e = .010 if teil == 'o' else -.010; P = []
                for t in (t0, t1): k, q, i = v(*A['k'], t), v(*A[teil], t), v(*A['i'], t); P += [(k[0], k[1], k[2] + e), q, (i[0], i[1], .41 + e)]
                B.huelle([(s * x, y, z) for x, y, z in P], L, .012)
                if FEIN:
                    a, b, c = v(*A['k'], t0), v(*A['k'], t1), v(*A[teil], (t0 + t1) / 2); n = np.cross(vek(b) - vek(a), vek(c) - vek(a)); n /= np.linalg.norm(n); n = n if (n[2] > 0) == (teil == 'o') else -n
                    for t in (t0 + .05, t1 - .05): p = vek(v(*A[teil], t)) * .86 + vek(v(*A['k'], t)) * .14; B.schraube((s * p[0], p[1], p[2] + (n[2] > 0) * .002), (s * n[0], n[1], n[2]), .021, .014)
        S = dict(k=((1.385, .955, .41), (1.47, -.42, .41)), o=((1.225, .035, .835), (1.253, -.42, .835)), u=((1.225, .035, .095), (1.253, -.42, .095)), i=((1.05, .0, .5), (1.1, -.42, .5)))
        for t0, t1 in ((0, .52), (.532, 1)):
            for teil in ('o', 'u'):
                e = .010 if teil == 'o' else -.010; P = []
                for t in (t0, t1): k, q, i = v(*S['k'], t), v(*S[teil], t), v(*S['i'], t); P += [(k[0], k[1], k[2] + e), q, (i[0], i[1], .41 + e)]
                B.huelle([(s * x, y, z) for x, y, z in P], L, .012)
        # Seitenkästen am Heck: zwei Staukästen mit Deckel, Scharnieren und Verschlüssen
        for y0, y1 in ((-1.02, -1.70), (-1.73, -2.50)):
            B.huelle([(s * x, y, z) for x in (1.12, 1.45) for y in (y0, y1) for z in (.27, .70)], L, .014); B.huelle([(s * x, y, z) for x in (1.12, 1.465) for y in (y0 + .008, y1 - .008) for z in (.70, .735)], L, .008)
            if FEIN: [B.quader((.016, .05, .085), (s * 1.468, y, .695), 'schwarz', .004) for y in (y0 - .20, y1 + .20)]; [B.quader((.010, .012, .30), (s * 1.453, y, .46), L, .003, mini=True) for y in (y0 - .10, y1 + .10)]; B.rohr([(s * 1.45, (y0 + y1) / 2 + .10, .56), (s * 1.50, (y0 + y1) / 2 + .10, .56), (s * 1.50, (y0 + y1) / 2 - .10, .56), (s * 1.45, (y0 + y1) / 2 - .10, .56)], .009, L, 6)
        # Nebelwurfbecher: Trägerplatte an der Turmseite hinter dem Keil, zwei Reihen zu vier Rohren, schräg nach vorn außen
        m = B.marke(); B.huelle([(x, y, z) for x, h in ((-.06, .50), (.02, .44)) for y in (-.275, .275) for z in (.25 - h / 2, .25 + h / 2)], L, .010); B.huelle([(x, y, z) for x, h in ((.0, .40), (.09, .30)) for y in (-.25, .25) for z in (.24 - h / 2, .24 + h / 2)], L, .010)
        for j in range(2):
            for i in range(4): w = .62 - i * .20; d = vek((math.cos(w) * .90, math.sin(w) * .90, .42)); d /= np.linalg.norm(d); o = vek((.045, .185 - i * .125, .15 + j * .165)); B.dreh([(.040, 0), (.040, .175), (.036, .185), (.032, .185)], o, d, L, 10); B.dreh([(.033, .176), (.028, .194), (0, .198)], o, d, 'gummi', 10)
        B.bewegen(m, (1.245, -.72, .30), (0, 0, 0))
        if s < 0: K_ = B.K[m:]; del B.K[m:]; m2 = B.marke(); B.K += K_; B.spiegeln(m2); del B.K[m2:m2 + len(K_)]
        # Hebeösen, Handläufe auf dem Dach
        for x, y in ((1.09, -.06), (.98, -1.55)): oese(B, (s * x, y, .85), (0, 1, 0), .055, .014)
        if FEIN: B.rohr([(s * 1.09, -.55, .835), (s * 1.09, -.55, .905), (s * 1.09, -.90, .905), (s * 1.09, -.90, .835)], .010, L, 6)
    # Dachplatten mit Fugen und Schrauben
    zd = .840
    for P in ([(-.42, 1.00), (-.012, 1.00), (-.012, .30), (-.97, .30)], [(.012, 1.00), (.42, 1.00), (.97, .30), (.012, .30)], [(-.985, .278), (.985, .278), (1.15, .05), (1.15, -.95), (-1.15, -.95), (-1.15, .05)], [(-1.15, -.972), (-.012, -.972), (-.012, -1.78), (-1.15, -1.78)], [(.012, -.972), (1.15, -.972), (1.15, -1.78), (.012, -1.78)], [(-1.06, -1.80), (1.06, -1.80), (1.03, -2.52), (-1.03, -2.52)]):
        B.prisma(P, zd - .01, zd + .014, L, .006, achse='z'); c = np.mean(np.array(P), 0); [B.schraube((c[0] + (x - c[0]) * .93, c[1] + (y - c[1]) * .90, zd + .014), 'z', .013, .009) for x, y in P]
    z = zd + .014
    luke(B, (.52, -.30, z), .31); [winkelspiegel(B, (.52 + .455 * math.sin(a), -.30 + .455 * math.cos(a), z - .012), -a, .17) for a in ((-1.25, -.62, 0, .62, 1.25, 2.2, -2.2) if FEIN else (-.6, .6))]
    luke(B, (-.52, -.42, z), .30); winkelspiegel(B, (-.52, .02, z - .012), 0, .17)
    if FEIN: B.dreh([(.435, -.01), (.435, .022), (.42, .030), (.405, .030), (.40, .010)], (-.52, -.42, z), 'z', L, 36)
    # Zielfernrohr des Richtschützen: Haube mit offener Klappe
    m = B.marke(); B.huelle([(x, y, h) for x in (.40, .84) for y, h in ((1.00, -.10), (.46, -.02), (.48, .20), (.94, .20))], L, .012); B.quader((.34, .012, .125), (.62, .974, .098), 'dunkel', 0, rot=(.20, 0, 0)); B.quader((.29, .010, .088), (.62, .982, .100), 'optik', .003, rot=(.20, 0, 0)); B.quader((.42, .055, .018), (.62, 1.000, .196), L, .004)
    if FEIN: [B.quader((.016, .10, .20), (x, 1.02, .08), L, .004) for x in (.415, .825)]; [B.schraube((x, y, .20), 'z', .012, .009) for x in (.45, .79) for y in (.54, .86)]
    B.bewegen(m, (0, -.22, z))
    # Rundblickoptik: Sockel, Drehkopf, Fenster, Wischer
    o = (.02, -.98, z); B.dreh([(.20, -.01), (.20, .035), (.17, .05), (.165, .19), (.185, .20), (.185, .235), (.16, .245)], o, 'z', L, 26); m = B.marke()
    B.huelle([(x, y, h) for x in (-.165, .165) for y, h in ((-.17, .0), (-.17, .30), (-.10, .37), (.12, .37), (.19, .31), (.19, .0))], L, .020, seg=2); B.quader((.225, .014, .20), (0, .192, .165), 'schwarz', .004); B.quader((.185, .010, .150), (0, .199, .165), 'optik', .003); B.quader((.27, .08, .018), (0, .215, .325), L, .005)
    if FEIN: B.zyl(.045, .03, (.175, -.02, .16), 'x', L, 14, .006); B.zyl(.03, .05, (-.175, .06, .12), 'x', L, 12, .005); [B.schraube((sx * .13, -.172, h), (0, -1, 0), .010, .008) for sx in (-1, 1) for h in (.05, .26)]
    B.bewegen(m, (o[0], o[1], z + .24), (0, 0, .30))
    # kleinere Dachteile: Lüfterhaube, Windmesser, Klappen, Kabel
    B.dreh([(.15, -.01), (.15, .055), (.13, .08), (0, .09)], (-.60, -1.35, z), 'z', L, 22); B.dreh([(.10, -.01), (.10, .04), (0, .05)], (.72, -1.42, z), 'z', L, 18); B.quader((.34, .24, .030), (.55, -2.12, z + .010), L, .008); B.quader((.34, .24, .030), (-.55, -2.12, z + .010), L, .008)
    B.rohr([(-.18, -2.34, z), (-.18, -2.34, z + .42)], .016, L, 8, r2=.012); B.dreh([(.028, 0), (.034, .02), (.034, .09), (.02, .11), (0, .11)], (-.18, -2.34, z + .42), 'z', 'schwarz', 10)
    if FEIN: B.rohr([(.14, -1.18, z + .02), (.30, -1.45, z + .012), (.28, -1.80, z + .012), (.10, -2.15, z + .012), (-.14, -2.30, z + .012)], .010, 'gummi', 6, unter=5); [B.quader((.05, .025, .012), p, L, .002, mini=True) for p in ((.30, -1.5, z + .022), (.20, -1.95, z + .022))]
    # Antennen: Fuß mit Feder, Stab
    for s in (-1, 1): p = vek((s * .92, -2.40, z)); B.dreh([(.055, -.01), (.055, .02), (.034, .03), (.030, .10), (.036, .11), (.036, .15), (.016, .17), (.012, .26), (0, .26)], p, 'z', 'schwarz', 12); B.rohr([p + (0, 0, .24), p + (s * .012, -.03, 1.0), p + (s * .03, -.12, 1.95)], .0075, 'schwarz', 5, r2=.0035, unter=3)
    # Heckkorb: Rohrrahmen, Gitterboden, Inhalt
    yk0, yk1, z0, z1 = -2.58, -3.02, .28, .74; X = 1.16; RO = .013
    for h in (z0, z1, .51): B.rohr([(-X, yk0 + .02, h), (-X, yk1 + .06, h), (-X + .06, yk1, h), (X - .06, yk1, h), (X, yk1 + .06, h), (X, yk0 + .02, h)], RO, L, 6)
    for x in np.linspace(-X + .06, X - .06, 9 if FEIN else 5): B.rohr([(x, yk1, z0), (x, yk1, z1)], RO * .85, L, 5)
    for s in (-1, 1): [B.rohr([(s * X, y, z0), (s * X, y, z1)], RO * .85, L, 5) for y in (yk0 - .10, yk1 + .08)]
    if FEIN: [B.rohr([(x, yk0, z0), (x, yk1, z0)], .007, L, 4, mini=True) for x in np.linspace(-X + .1, X - .1, 16)]; [B.rohr([(-X, y, z0), (X, y, z0)], .007, L, 4, mini=True) for y in np.linspace(yk0 - .08, yk1 + .08, 4)]
    planenrolle(B, (-1.06, -2.80, .72), (.28, -2.80, .72), .135, 'plane2', 4, 5); netzsack(B, (-.72, -2.80, .425), (.72, .36, .27), 'plane', 3); netzsack(B, (.02, -2.80, .425), (.60, .36, .27), 'gurt', 8); kanister(B, (.55, -2.80, .29)); kanister(B, (.93, -2.80, .29), .03); planenrolle(B, (.36, -2.80, .85), (1.10, -2.80, .83), .085, 'gurt', 2, 9)
    # seitlich am Heckkasten: Ersatzpolster
    if FEIN:
        for s in (-1, 1): [B.schraube((s * 1.112, y, h), (s, 0, 0), .013, .010) for y in (-2.50,) for h in (.36, .76)]
    return B
def rohr():
    """Rohr mit Blende, Ursprung = Lager; zeigt nach +y"""
    B = Bau('rohr'); L = 'lack'; B.schlamm = lambda p, n: p[:, 0] * 0
    B.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y, z in ((.40, .02, -.31), (.40, .02, .33), (.40, .62, .33), (.40, .62, -.31), (.27, 1.14, .20), (.27, 1.14, -.21))], L, .018); B.dreh([(.215, .0), (.215, .05), (.19, .07), (.17, .07)], (0, 1.10, 0), 'y', L, 28)
    if FEIN: [B.schraube((.185 * math.cos(a), 1.165, .185 * math.sin(a)), 'y', .014, .012) for a in [TAU * (k + .5) / 10 for k in range(10)]]; B.zyl(.030, .10, (-.20, 1.09, .10), 'y', 'dunkel', 10, .004)
    # Faltenbalg, Schutzhülle in Abschnitten, Rauchabsauger, Mündung
    PR = [(.172, 1.12)] + [(.165 - .010 * (k % 2) - k * .004, 1.16 + k * .022) for k in range(8)] + [(.118, 1.34), (.118, 1.36)]; B.dreh(PR, (0, 0, 0), 'y', 'gummi', 26)
    PR = [(.112, 1.34), (.112, 2.02), (.120, 2.03), (.120, 2.07), (.110, 2.08), (.108, 2.74), (.116, 2.75), (.116, 2.79), (.104, 2.80), (.104, 2.90), (.120, 2.93), (.146, 2.98), (.150, 3.02), (.150, 3.50), (.146, 3.54), (.118, 3.60), (.104, 3.63), (.102, 3.74), (.110, 3.75), (.110, 3.79), (.100, 3.80), (.096, 4.50), (.104, 4.51), (.104, 4.55), (.094, 4.56), (.090, 5.24), (.098, 5.25), (.098, 5.29), (.086, 5.30), (.084, 5.56), (.092, 5.575), (.092, 5.74), (.086, 5.75), (.064, 5.75), (.060, 5.735), (.060, 5.15), (0, 5.15)]
    B.dreh(PR[:-3], (0, 0, 0), 'y', L, 30); B.dreh([(.064, 5.752), (.060, 5.735), (.060, 5.05), (0, 5.05)], (0, 0, 0), 'y', 'dunkel', 22)
    if FEIN:
        for y in (2.05, 2.77, 3.77, 4.53, 5.27): B.quader((.030, .040, .034), (0, y, -.122 + (y - 2) * .005), L, .005);
        B.quader((.055, .09, .045), (0, 5.655, .108), L, .008); B.quader((.034, .004, .024), (0, 5.609, .110), 'optik', 0); [B.quader((.014, 1.0, .010), (0, y, r), L, .003, mini=True) for y, r in ((1.7, .113),)]
    return B
def lampen_panzer(B=None):
    """leuchtende Teile, Knoten 'lampen': weiß vorn, rot hinten"""
    B = Bau('lampen', staub=False); dz = lambda y: 1.68 - max(0, y - 1.75) * .2512
    for s in (-1, 1):
        x, y, z = s * 1.38, 3.26, dz(3.26)
        for dx, r in ((-.085, .063), (.085, .053)): B.dreh([(r, .014), (r * .8, .026), (r * .4, .033), (0, .035)], (x + dx, y + .070, z + .062), (0, 1, -.10), 'weissglas', 14, schlamm=0)
        x = s * 1.40; [B.dreh([(.036, 0), (.036, .012), (.028, .020), (0, .022)], (x + dx, -3.90, 1.505), (0, -1, 0), 'rotglas', 12, schlamm=0) for dx in (-.09, 0)]; B.dreh([(.036, 0), (.036, .012), (.028, .020), (0, .022)], (x + .09, -3.90, 1.505), (0, -1, 0), 'gelbglas', 12, schlamm=0); B.quader((.24, .014, .045), (x, -3.903, 1.432), 'rotglas', .004, schlamm=0)
    return B
def bau_panzer(back):
    global FEIN; FEIN = True; w, t, r, l = wanne(), turm(), rohr(), lampen_panzer(); ro, tr, le, gl = rolle(), triebrad(), leitrad(), glied()
    # Verdecker beim Backen: Turm als niedriger Zylinder, Fahrwerk als Block
    d = Bau('d'); d.zyl(1.02, .1, (RING[0], RING[1], RING[2] + .04), 'z', 'lack', 24, 0); [d.kasten((s * 1.12, 3.45, .02), (s * 1.72, -3.65, 1.16), 'lack', 0) for s in (-1, 1)]; r_d = Bau('d2'); r_d.kasten((-.42, .9, .1), (.42, 1.9, .75), 'lack', 0)
    ausgeben('panzer', [w, t, r, l, ro, tr, le, gl], dict(kx=KX, rollen=ROLLEN, rr=RR, zr=ZR, zi=ZI, za=ZA, leit=LEIT, trieb=TRIEB, ring=RING, rohr=ROHRZ, keil={k: [list(map(float, q)) for q in v] for k, v in KEIL.items()}), 2048, 24, {'turm': (20, 0, 5), 'rohr': (30, 0, 5), 'lampen': (40, 0, 5), 'rolle': (50, 0, 5), 'trieb': (52, 0, 5), 'leit': (54, 0, 5), 'glied': (56, 0, 5)}, [(d, (0, 0, 0)), (r_d, (20, 0, 5))], back=back)
def bau_panzer_leicht(back):
    global FEIN; FEIN = False; w, t, r, l = wanne(True), turm(), rohr(), lampen_panzer(); FEIN = True; d = Bau('d'); d.zyl(1.02, .1, (RING[0], RING[1], RING[2] + .04), 'z', 'lack', 24, 0)
    ausgeben('panzer_leicht', [w, t, r, l], dict(ring=RING, rohr=ROHRZ), 1024, 24, {'turm': (20, 0, 5), 'rohr': (30, 0, 5), 'lampen': (40, 0, 5)}, [(d, (0, 0, 0))], back=back)

# ======================================================================================================================
# B) Startfahrzeug: Vierachser mit aufrichtbarem Behälterblock und drehbarer Antenne
# ======================================================================================================================
AX, AR = [3.55, 1.95, -2.05, -3.55], .64; AXX = 1.03; BLOCK = (0., -4.62, 1.62); RADAR = (0., .80, 3.02); ZYL0, ZYL1 = (.62, .10, 1.50), (.62, 1.90, .06); STUETZEN = [(1.12, 2.66), (1.12, -4.62)]
def fahrgestell():
    B = Bau('fahrgestell'); L = 'lack'; B.schlamm = lambda p, n: np.clip((1.45 - p[:, 2]) / 1.1, 0, 1) ** 1.4
    # Rahmen, Achsen, Antrieb
    for s in (-1, 1): B.kasten((s * .38, 4.70, .98), (s * .46, -4.98, 1.24), 'anthrazit', .006)
    for y in (4.3, 2.75, .9, -.6, -2.8, -4.4): B.kasten((-.40, y - .05, 1.02), (.40, y + .05, 1.18), 'anthrazit', .006)
    for y in AX:
        B.zyl(.085, 1.7, (0, y, AR), 'x', 'anthrazit', 12, 0); B.dreh([(0, -.19), (.13, -.16), (.20, -.05), (.20, .05), (.13, .16), (0, .19)], (0, y, AR), 'y', 'anthrazit', 14)
        for s in (-1, 1): B.huelle([(s * x, y + a, z) for x in (.50, .62) for a, z in ((-.55, .93), (.55, .93), (.50, .86), (.12, .74), (-.12, .74), (-.50, .86))], 'anthrazit', .005); B.zyl(.045, .5, (s * .72, y + .22, .98), 'z', 'schwarz', 8, 0)
    B.rohr([(0, 4.2, .80), (0, -3.5, .70)], .05, 'anthrazit', 8)
    # Fahrerhaus
    F_ = [(4.90, 1.42), (4.95, 1.95), (4.68, 2.96), (4.56, 3.04), (3.02, 3.04), (2.93, 2.95), (2.93, 1.56), (3.02, 1.47), (4.30, 1.47), (4.46, 1.42)]; B.prisma(F_, -1.17, 1.17, L, .030, seg=2)
    B.prisma([(4.90, 1.44), (4.93, 1.93), (4.62, 2.05), (2.96, 2.05), (2.96, 1.60), (3.04, 1.50), (4.30, 1.50), (4.46, 1.44)], -1.235, 1.235, L, .022)
    n = vek((0, 1.01, .27)); n /= np.linalg.norm(n); ys = lambda z: 4.95 - (z - 1.95) * .2673
    for s in (-1, 1):
        B.huelle([(s * x, ys(z) + n[1] * h, z + n[2] * h) for x, z in ((.045, 2.08), (1.07, 2.10), (1.02, 2.82), (.045, 2.84)) for h in (-.01, .012)], 'glas', .004)
        B.huelle([(s * x, ys(z) + n[1] * h, z + n[2] * h) for x, z in ((.02, 2.05), (1.10, 2.07), (1.05, 2.85), (.02, 2.87)) for h in (-.01, .006)], 'schwarz', .003)
        B.rohr([(s * .30, ys(2.09) + .03, 2.10), (s * .60, ys(2.40) + .028, 2.40), (s * .66, ys(2.72) + .026, 2.72)], .008, 'schwarz', 5)
        # Türen mit Fenster, Griff, Scharnieren, Trittstufen
        X = s * 1.236; B.huelle([(X + s * h, y, z) for h in (-.02, .010) for y, z in ((4.42, 1.56), (4.42, 2.02), (3.34, 2.02), (3.34, 1.56))], L, .006); B.huelle([(s * (1.172 + h), y, z) for h in (-.02, .012) for y, z in ((4.40, 2.08), (4.22, 2.84), (3.36, 2.84), (3.36, 2.08))], 'schwarz', .004); B.huelle([(s * (1.172 + h), y, z) for h in (-.02, .018) for y, z in ((4.34, 2.12), (4.18, 2.79), (3.42, 2.79), (3.42, 2.12))], 'glas', .004)
        B.quader((.022, .16, .035), (X + s * .020, 3.50, 1.90), 'schwarz', .006); [B.zyl(.016, .10, (X + s * .012, 4.44, z), 'z', L, 8, .003) for z in (1.66, 1.94)]
        for k, z in enumerate((1.16, .82)): B.kasten((s * 1.02, 4.36, z), (s * 1.24, 4.72, z + .035), 'anthrazit', .006)
        B.kasten((s * 1.00, 4.34, .80), (s * 1.05, 4.74, 1.46), 'anthrazit', .006)
        # Spiegel
        B.rohr([(s * 1.16, 4.70, 2.75), (s * 1.42, 4.86, 2.80), (s * 1.44, 4.86, 2.20), (s * 1.18, 4.80, 2.15)], .014, 'schwarz', 6); B.quader((.20, .07, .42), (s * 1.47, 4.86, 2.50), 'schwarz', .025); B.quader((.165, .006, .36), (s * 1.47, 4.823, 2.50), 'chrom', 0, mini=True); B.quader((.18, .07, .16), (s * 1.47, 4.86, 2.17), 'schwarz', .02)
        # Stoßfänger außen, Lampentöpfe
        B.dreh([(.105, -.03), (.105, .012), (.090, .016), (.085, .0), (.05, -.012), (0, -.016)], (s * .98, 5.06, 1.00), 'y', 'schwarz', 18); B.dreh([(.075, -.03), (.075, .012), (.063, .014), (.06, 0), (0, -.01)], (s * .75, 5.06, 1.00), 'y', 'schwarz', 16)
        B.quader((.12, .02, .05), (s * 1.10, 5.055, 1.15), 'gelbglas', .005)
        if FEIN: [B.rohr([(s * (.98 + dx), 5.05, .86), (s * (.98 + dx), 5.13, .92), (s * (.98 + dx), 5.13, 1.08), (s * (.98 + dx), 5.05, 1.14)], .010, 'anthrazit', 5) for dx in (-.08, .08)]
    B.huelle([(sx * x, y, z) for sx in (-1, 1) for x, y in ((1.24, 4.70), (1.24, 4.92), (1.08, 5.06)) for z in (.66, 1.20)], L, .018); B.kasten((-.62, 5.05, .74), (.62, 5.085, .92), 'dunkel', .01); [B.quader((1.20, .03, .018), (0, 5.088, z), 'anthrazit', .004) for z in (.78, .83, .88)]
    for s in (-1, 1): B.kasten((s * .30, 5.03, .98), (s * .44, 5.14, 1.12), 'kette', .010); B.zyl(.02, .20, (s * .37, 5.12, 1.05), 'x', 'blank', 8, .003)
    # Kühlergrill
    B.huelle([(sx * .86, y, z) for sx in (-1, 1) for y, z in ((4.90, 1.36), (4.965, 1.36), (4.972, 1.72), (4.92, 1.72))], 'dunkel', .006); [B.quader((1.68, .035, .022), (0, 4.976 + k * .001, 1.40 + k * .049), L, .005, rot=(.5, 0, 0)) for k in range(7)]; [B.kasten((x - .02, 4.95, 1.34), (x + .02, 5.0, 1.74), L, .005) for x in (-.86, 0, .86)]
    B.huelle([(sx * 1.20, y, z) for sx in (-1, 1) for y, z in ((4.60, 1.16), (4.95, 1.16), (4.93, 1.46), (4.60, 1.46))], L, .014)
    for s in (-1, 1):                                          # Radlauf unter dem Fahrerhaus
        P = [(3.55 + .76 * math.cos(q), AR + .76 * math.sin(q)) for q in np.linspace(math.radians(28), math.radians(152), 11)]; A = P + [(3.55 + .80 * math.cos(q), AR + .80 * math.sin(q)) for q in np.linspace(math.radians(152), math.radians(28), 11)]; B.prisma(A, s * .80, s * 1.262, 'schwarz', 0)
        B.prisma([(4.30, 1.03), (4.62, 1.16), (4.62, 1.48), (3.55, 1.48), (3.55, 1.435)] + [(3.55 + .80 * math.cos(q), AR + .80 * math.sin(q)) for q in np.linspace(math.radians(80), math.radians(32), 6)], s * 1.10, s * 1.235, L, .006); B.prisma([(3.55, 1.435), (3.55, 1.52), (2.95, 1.62), (2.86, 1.20)] + [(3.55 + .80 * math.cos(q), AR + .80 * math.sin(q)) for q in np.linspace(math.radians(148), math.radians(100), 6)], s * 1.10, s * 1.235, L, .006)
    # Dach: Luke, Leisten, Klimagerät, Rundum-Handläufe
    luke(B, (.45, 3.95, 3.035), .30); B.huelle([(x, y, z) for x in (-.95, -.15) for y in (3.35, 4.35) for z in (3.02, 3.14)], L, .02); [B.quader((.62, .02, .012), (-.55, y, 3.146), 'dunkel', 0) for y in (3.55, 3.65, 3.75, 3.85)]
    B.zyl(.02, .25, (1.0, 3.1, 3.1), 'z', 'schwarz', 8, .004); B.rohr([(1.0, 3.1, 3.2), (1.0, 3.02, 4.0), (1.0, 2.9, 4.6)], .007, 'schwarz', 5, r2=.003)
    # Auspuff und Ansaugung hinter dem Fahrerhaus, Reserverad
    B.zyl(.10, 1.30, (1.05, 2.80, 2.15), 'z', 'anthrazit', 16, .01); B.zyl(.055, .35, (1.05, 2.80, 2.92), 'z', 'kette', 12, .004); B.zyl(.17, .62, (-.95, 2.76, 2.25), 'z', L, 18, .02); B.dreh([(.12, 0), (.22, .04), (.22, .10), (.10, .16), (0, .17)], (-.95, 2.76, 2.58), 'z', 'schwarz', 18)
    # Plattform mit Zurrleiste
    B.kasten((-1.24, 2.55, 1.33), (1.24, -4.95, 1.42), L, .010); [B.kasten((s * 1.21, 2.55, 1.28), (s * 1.255, -4.95, 1.44), L, .006) for s in (-1, 1)]
    if FEIN: [B.rohr([(s * 1.255, y - .05, 1.38), (s * 1.285, y - .05, 1.36), (s * 1.285, y + .05, 1.36), (s * 1.255, y + .05, 1.38)], .008, 'blank', 5, mini=True) for s in (-1, 1) for y in np.arange(-4.6, 2.5, .8)]
    # Technikmodul
    B.kasten((-1.20, 1.18, 1.42), (1.20, 2.52, 2.72), L, .022, seg=2); B.kasten((-1.08, 1.30, 2.70), (1.08, 2.40, 2.76), L, .012)
    for s in (-1, 1):
        for y0, y1 in ((1.26, 1.82), (1.88, 2.44)): B.huelle([(s * (1.20 + h), y, z) for h in (-.02, .014) for y in (y0, y1) for z in (1.50, 2.64)], L, .006); B.quader((.02, .035, .12), (s * 1.222, y1 - .06, 2.05), 'schwarz', .005)
        B.kasten((s * 1.205, 1.34, 2.16), (s * 1.218, 1.74, 2.52), 'dunkel', 0); [B.quader((.028, .40, .014), (s * 1.222, 1.54, 2.19 + k * .045), L, .003, rot=(0, s * .6, 0)) for k in range(8)]
        B.quader((.012, .22, .16), (s * 1.216, 2.16, 1.70), 'grau', .003)
    B.kasten((-.70, 2.52, 1.55), (.70, 2.60, 2.45), 'dunkel', .01); [B.quader((1.36, .03, .02), (0, 2.605, 1.62 + k * .075), L, .004, rot=(.5, 0, 0)) for k in range(11)]
    for x in (-.55, .1, .6): B.dreh([(.12, 0), (.12, .05), (.10, .07), (0, .08)], (x, 1.85, 2.755), 'z', L, 16)
    # Mast der Antenne
    B.kasten((-.30, .52, 1.42), (.30, 1.08, 1.75), L, .015); B.kasten((-.19, .61, 1.75), (.19, .99, 2.80), L, .015); [B.kasten((s * .19, .70, 1.72), (s * .27, .90, 2.2), L, .01) for s in (-1, 1)]; B.dreh([(.23, 0), (.23, .06), (.20, .08), (.20, .20), (.17, .22)], RADAR[:2] + (2.80,), 'z', 'anthrazit', 24)
    # Kästen und Tank zwischen den Achsen
    B.huelle([(.58 + x, y, z) for x, z in ((0, .62), (0, 1.22), (.62, 1.22), (.66, 1.12), (.66, .74), (.58, .62)) for y in (-1.15, .10)], L, .03, seg=2); [B.quader((.70, .05, .012), (.90, y, 1.224), 'anthrazit', .003) for y in (-.85, -.2)]; B.zyl(.07, .04, (1.0, -.5, 1.24), 'z', 'schwarz', 14, .006)
    for y0, y1 in ((-1.15, -.42), (-.38, .10)): B.kasten((-.56, y0, .64), (-1.235, y1, 1.24), L, .016); B.quader((.018, .06, .09), (-1.24, (y0 + y1) / 2, 1.16), 'schwarz', .004)
    B.zyl(.15, 1.0, (.82, .72, .98), 'y', L, 18, .03); B.zyl(.15, 1.0, (-.82, .72, .98), 'y', L, 18, .03)
    # Kotflügel mit Gummilappen
    for s in (-1, 1):
        for P in ([(1.30, 1.02), (1.42, 1.30), (2.40, 1.30), (2.40, 1.33), (1.40, 1.33), (1.27, 1.03)], [(-1.24, 1.02), (-1.36, 1.29), (-4.22, 1.29), (-4.38, 1.02), (-4.41, 1.03), (-4.24, 1.32), (-1.34, 1.32), (-1.21, 1.03)]): B.prisma(P, s * .80, s * 1.265, L, .004)
        B.huelle([(s * x, y, z) for x in (.80, 1.26) for y, z in ((-4.39, 1.05), (-4.42, 1.05), (-4.45, .48), (-4.43, .48))], 'gummi', .003)
        # Stützen: feste Hülse
        for x, y in STUETZEN: B.kasten((s * (x - .085), y - .085, .72), (s * (x + .085), y + .085, 1.62 if y > 0 else 1.33), 'anthrazit', .010); B.kasten((s * .46, y - .06, 1.02), (s * x, y + .06, 1.20), 'anthrazit', .008)
        # Rücklichter
        B.kasten((s * .86, -4.94, 1.06), (s * 1.24, -5.02, 1.24), 'schwarz', .008); B.quader((.10, .02, .10), (s * .72, -5.0, 1.15), 'schwarz', .008)
    B.kasten((-1.24, -4.93, 1.02), (1.24, -4.99, 1.10), 'anthrazit', .008); B.quader((.52, .012, .12), (0, -5.0, 1.17), 'hell', .003, mini=True); B.dreh([(.07, 0), (.07, .02), (.04, .03), (.04, .13), (.055, .15), (0, .16)], (0, -4.97, .92), (0, -1, 0), 'kette', 12)
    # Lager des Blocks, vordere Auflage, Steuerkästen und Leitungen
    for s in (-1, 1): B.huelle([(s * x, BLOCK[1] + a, z) for x in (.72, .80) for a, z in ((-.20, 1.42), (.24, 1.42), (.09, BLOCK[2] + .09), (-.09, BLOCK[2] + .09))], L, .008); B.huelle([(s * x, a, z) for x in (.70, .90) for a, z in ((-.05, 1.42), (-.30, 1.42), (-.10, 1.655), (-.25, 1.655))], L, .008); B.huelle([(s * x, ZYL0[1] + a, z) for x in (.52, .72) for a, z in ((-.10, 1.42), (.14, 1.42), (.10, 1.47), (-.04, 1.47))], 'anthrazit', .006)
    B.zyl(.05, 1.6, BLOCK, 'x', 'blank', 14, .006); B.kasten((-.35, -.02, 1.42), (.35, .32, 1.66), L, .015); [B.rohr([(x, .10, 1.45), (x + .02, -1.6, 1.44), (x - .03, -3.6, 1.445), (x * .6, -4.45, 1.52)], .016, 'gummi', 6, unter=4) for x in (-.18, -.10, .16)]
    return B
def block():
    """Behälterblock, Ursprung = Drehachse am Heck, liegt nach +y"""
    B = Bau('block'); L = 'behaelter'; B.schlamm = lambda p, n: p[:, 0] * 0 + .05; y0, y1 = .14, 4.90; cx = [-.765, -.255, .255, .765]; cz = [.385, .885]
    for x in cx:
        for z in cz:
            w, h = .235, .225; ecke = .055; P = [(x + sx * a, z + sz * b) for sx, sz, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 0), (1, -1, 1)) for a, b in (((w, h - ecke), (w - ecke, h)) if not q else ((w - ecke, h), (w, h - ecke)))]
            B.prisma(P, y0, y1, L, .010, achse='y'); Q_ = lambda k: [(x + (a - x) * k, z + (b - z) * k) for a, b in P]
            for y in ((.55, 1.35, 2.15, 3.45, 4.35) if FEIN else (1.35, 3.45)): B.prisma(Q_(1.035), y - .022, y + .022, L, .006, achse='y')
            B.prisma(Q_(1.045), y1 - .05, y1 + .035, L, .012, achse='y'); B.prisma(Q_(.86), y1 + .02, y1 + .055, 'anthrazit', .012, achse='y'); B.prisma(Q_(1.03), y0 - .03, y0 + .06, L, .010, achse='y')
            [B.schraube((x + a * .19, y1 + .036, z + b * .18), 'y', .013, .010) for a in (-1, 1) for b in (-1, 1)]
            B.zyl(.05, .04, (x, y0 - .045, z - .05), 'y', 'schwarz', 12, .004)
    # Tragrahmen
    for s in (-1, 1): B.kasten((s * .55, -.02, .045), (s * .69, 4.70, .150), 'lack', .010); B.kasten((s * .73, -.13, -.09), (s * .71, .30, .13), 'lack', .006); B.dreh([(.10, -.05), (.10, .05), (.06, .055)], (s * .70, 0, 0), 'x', 'lack', 18)
    for y in (.30, 1.75, 2.85, 4.55):
        B.kasten((-1.06, y - .05, .05), (1.06, y + .05, .145), 'lack', .010); B.kasten((-1.06, y - .04, 1.125), (1.06, y + .04, 1.175), 'lack', .010)
        for s in (-1, 1): B.kasten((s * 1.015, y - .04, .07), (s * 1.065, y + .04, 1.17), 'lack', .008); [B.schraube((s * 1.065, y, z), (s, 0, 0), .016, .012) for z in (.2, .635, 1.07)]
        if FEIN: oese(B, (.95, y, 1.18), (0, 1, 0), .045, .012); oese(B, (-.95, y, 1.18), (0, 1, 0), .045, .012)
    for s in (-1, 1):
        if FEIN: B.rohr([(s * 1.05, .34, .16), (s * 1.05, 1.71, 1.10)], .018, 'lack', 6); B.rohr([(s * 1.05, 2.89, 1.10), (s * 1.05, 4.51, .16)], .018, 'lack', 6)
        B.kasten((s * (ZYL1[0] - .05), ZYL1[1] - .08, -.02), (s * (ZYL1[0] + .05), ZYL1[1] + .08, .08), 'lack', .008)
    B.kasten((-.50, .06, .02), (.50, .13, .16), 'lack', .008)
    if FEIN: [B.rohr([(x, y0 - .06, z - .05), (x + .02, y0 - .12, z - .12), (x * .8, y0 - .10, .15), (x * .5, .0, .04)], .012, 'gummi', 5, unter=3) for x in cx for z in cz]
    return B
def antenne():
    """flache Antenne, Ursprung = Drehachse, blickt nach +y"""
    B = Bau('antenne', staub=False); L = 'lack'; B.schlamm = lambda p, n: p[:, 0] * 0; B.dreh([(.19, 0), (.19, .05), (.15, .07), (.15, .14), (0, .15)], (0, 0, 0), 'z', L, 22); m = B.marke()
    B.quader((1.50, .11, .66), (0, 0, .33), L, .030, seg=2); B.quader((1.40, .02, .57), (0, .062, .33), 'anthrazit', .010); [B.quader((.012, .006, .54), (x, .074, .33), 'grau', 0, mini=True) for x in np.linspace(-.6, .6, 9)]; B.quader((1.36, .06, .04), (0, .05, .72), L, .010)
    for s in (-1, 1): B.huelle([(s * x, y, z) for x in (.30, .35) for y, z in ((-.05, .10), (-.05, .56), (-.22, .30), (-.22, .10))], L, .006)
    B.quader((1.0, .05, .36), (0, -.075, .32), L, .012); [B.quader((.92, .02, .012), (0, -.108, .20 + k * .05), 'anthrazit', 0, mini=True) for k in range(6)]
    B.bewegen(m, (0, .04, .11), (.17, 0, 0)); B.kasten((-.26, -.22, .10), (.26, .06, .30), L, .015); return B
def lkwrad():
    B = Bau('lkwrad', staub=False, ao=.88); n = 28; R_ = AR; w = .19; ab = .035 if FEIN else .010; B.schlamm = lambda p, n: np.clip(np.hypot(p[:, 1], p[:, 2]) * .62 - .02, 0, .40)
    B.dreh([(.30, -w * .86), (.44, -w * 1.02), (.57, -w), (R_ - ab, -w * .88), (R_ - ab + .007, 0), (R_ - ab, w * .88), (.57, w), (.44, w * 1.02), (.30, w * .86)], (0, 0, 0), 'x', 'gummi', n)
    if FEIN:                                                   # Stollen
        for k in range(24):
            a = TAU * k / 24
            for s in (-1, 1): m = B.marke(); B.huelle([(s * x, y + (x - .1) * .22, z) for x in (.015, .172) for y in (-.045, .045) for z in (R_ - .05, R_ if x < .1 else R_ - .012)], 'gummi', 0); B.bewegen(m, (0, 0, 0), (a + (s > 0) * TAU / 48, 0, 0))
    B.dreh([(.315, .162), (.300, .180), (.285, .165), (.270, .100), (.190, .060), (.165, .095), (.110, .110), (.095, .165), (.060, .178), (0, .180)], (0, 0, 0), 'x', 'rad', 24); B.dreh([(0, -.02), (.25, -.03), (.30, -.16)], (0, 0, 0), 'x', 'rad', 16)
    for k in range(10): a = TAU * k / 10; B.schraube((.078, .225 * math.cos(a), .225 * math.sin(a)), 'x', .017, .030, 'blank')
    return B
def stuetze():
    """Stützbein, Ursprung = Unterseite der Fußplatte"""
    B = Bau('stuetze'); B.kasten((-.055, -.055, .05), (.055, .055, 1.05), 'blank', .006); B.dreh([(.21, 0), (.21, .025), (.12, .05), (.07, .10), (0, .10)], (0, 0, 0), 'z', 'anthrazit', 18); return B
def zylrohr(): B = Bau('zylrohr', staub=False); B.zyl(.068, 2.50, (0, 1.29, 0), 'y', 'anthrazit', 14, .006); B.zyl(.078, .08, (0, 2.50, 0), 'y', 'anthrazit', 14, .006); B.zyl(.05, .20, (0, 0, 0), 'x', 'anthrazit', 12, .006); return B
def kolben(): B = Bau('kolben', staub=False); B.zyl(.042, 2.64, (0, -1.32, 0), 'y', 'chrom', 12, 0); B.zyl(.05, .16, (0, 0, 0), 'x', 'anthrazit', 12, .006); return B
def lampen_start():
    B = Bau('lampen', staub=False)
    for s in (-1, 1):
        B.dreh([(.086, -.004), (.07, .010), (.035, .018), (0, .020)], (s * .98, 5.062, 1.00), 'y', 'weissglas', 18, schlamm=0); B.dreh([(.061, -.004), (.05, .008), (0, .014)], (s * .75, 5.062, 1.00), 'y', 'weissglas', 14, schlamm=0)
        for x, c in ((.94, 'rotglas'), (1.05, 'rotglas'), (1.16, 'gelbglas')): B.dreh([(.042, 0), (.042, .008), (.03, .018), (0, .020)], (s * x, -5.02, 1.15), (0, -1, 0), c, 12, schlamm=0)
    return B
def bau_start(back, name='start', fein=True):
    global FEIN; FEIN = fein; T = [fahrgestell(), block(), antenne(), lkwrad(), stuetze(), zylrohr(), kolben(), lampen_start()]; FEIN = True
    d = Bau('d'); [d.zyl(AR, .38, (s * AXX, y, AR), 'x', 'gummi', 18, 0) for s in (-1, 1) for y in AX]; d.kasten((-1.0, -4.4, 1.74), (1.0, .28, 2.7), 'lack', 0)
    ausgeben(name, T, dict(ax=AX, ar=AR, axx=AXX, block=BLOCK, radar=RADAR, zyl0=ZYL0, zyl1=ZYL1, stuetzen=STUETZEN), 2048 if fein else 1024, 24, {b.name: (20 + 10 * i, 0, 6) for i, b in enumerate(T[1:])}, [(d, (0, 0, 0))], back=back)
def bau_start_leicht(back): bau_start(back, 'start_leicht', False)

# ======================================================================================================================
# C) Schranke
# ======================================================================================================================
BL = 7.5; DREH = (-3.75, 0., 1.10); N_L = 31; LX0, LX1 = .42, 6.96
def hoehe(x): return .20 - .07 * x / BL
def balken():
    """Schlagbaum, Ursprung = Drehachse, zeigt nach +x"""
    B = Bau('balken'); B.schlamm = lambda p, n: p[:, 0] * 0 + .10; tief = lambda x: .15 - .045 * x / BL; k = 15; X = np.linspace(.20, BL, k + 1)
    for i in range(k): a, b = X[i], X[i + 1]; B.huelle([(x, sy * tief(x) / 2, sz * hoehe(x) / 2) for x in (a, b) for sy in (-1, 1) for sz in (-1, 1)], 'rot' if i % 2 == (k - 1) % 2 else 'hell', .008)
    B.dreh([(hoehe(BL) * .42, 0), (hoehe(BL) * .42, .02), (.03, .03), (0, .03)], (BL, 0, 0), 'x', 'gummi', 14)
    B.huelle([(x, sy * y, z) for sy in (-1, 1) for x, y, z in ((-.16, .13, -.13), (-.16, .13, .13), (.16, .13, .13), (.16, .13, -.13), (.52, .085, .108), (.52, .085, -.108))], 'anthrazit', .012); B.zyl(.10, .50, (0, 0, 0), 'y', 'anthrazit', 20, .008)
    for s in (-1, 1): [B.schraube((x, s * (.13 - max(0, x - .16) * .125), z), (0, s, 0), .018, .012, 'blank') for x, z in ((-.10, .08), (-.10, -.08), (.12, .09), (.12, -.09), (.42, .06), (.42, -.06))]
    # Gegengewicht zwischen den Lagerplatten
    [B.kasten((-.12, s * .085, -.06), (-.44, s * .125, .06), 'anthrazit', .006) for s in (-1, 1)]; [B.kasten((-.42 - i * .125, -.225, -.25), (-.535 - i * .125, .225, .25), 'anthrazit', .012) for i in range(4)]; [B.zyl(.018, .54, (-.665, y, z), 'x', 'blank', 8, .003) for y in (-.16, .16) for z in (-.18, .18)]; oese(B, (-.665, 0, .27), (1, 0, 0), .05, .012)
    # Lampenleiste und Scheibe
    P = [(x, z + hoehe(x) / 2) for x in (LX0 - .08, LX1 + .08) for z in (0,)]; B.huelle([(x, sy * .030, z + h) for x, z in P for sy in (-1, 1) for h in (-.004, .034)], 'schwarz', .004)
    B.rohr([(.18, .05, .115), (.30, .035, .125), (.36, .02, .125)], .010, 'gummi', 6)
    m = B.marke(); B.dreh([(.30, 0), (.30, .010), (.292, .014), (.225, .014)], (0, 0, 0), 'y', 'rot', 40); B.dreh([(.228, .0135), (0, .0135)], (0, 0, 0), 'y', 'hell', 40); B.dreh([(0, 0), (.30, 0)], (0, 0, 0), 'y', 'zink', 40)
    B.bewegen(m, (3.75, -.088, -.235), (0, 0, PI)); [B.schraube((3.75 + x, -.103, z), (0, -1, 0), .012, .008, 'zink') for x in (-.10, .10) for z in (-.03, -.40)]; [B.kasten((3.75 + x - .02, -.086, -.44), (3.75 + x + .02, -.066, .05), 'zink', .003) for x in (-.10, .10)]; return B
def leuchte():
    """eine Lampe der Leiste: Gehäuse mit Linsen nach vorn (−y) und hinten; Ursprung = Fuß"""
    B = Bau('leuchte', staub=False); r = .070; z = .092; B.zyl(.020, .04, (0, 0, .012), 'z', 'schwarz', 8, 0); B.dreh([(r + .010, -.030), (r + .010, .030)], (0, 0, z), "y", "schwarz", 14)
    for s in (-1, 1): B.dreh([(r + .010, .030), (r + .002, .037), (r - .002, .024)], (0, 0, z), (0, s, 0), "schwarz", 14); B.dreh([(r - .001, .025), (r * .60, .036), (0, .040)], (0, 0, z), (0, s, 0), "weissglas", 14)
    return B
def steher():
    """feste Teile der Schranke; Ursprung = Mitte der Fahrbahn am Boden"""
    B = Bau('steher'); x0 = DREH[0]; B.schlamm = lambda p, n: np.clip((.55 - p[:, 2]) / .7, 0, 1); B.kasten((x0 - .62, -.52, -.02), (x0 + .48, .62, .12), 'beton', .015)
    for s in (-1, 1): B.huelle([(x0 + x, s * y, z) for y in (.285, .315) for x, z in ((-.34, .12), (.34, .12), (.16, 1.26), (.08, 1.34), (-.08, 1.34), (-.16, 1.26))], 'zink', .006); B.dreh([(.15, 0), (.15, .02), (.12, .035), (.055, .04), (.05, .06), (0, .062)], (x0, s * .315, DREH[2]), (0, s, 0), 'anthrazit', 22); [B.schraube((x0 + .115 * math.cos(a), s * .345, DREH[2] + .115 * math.sin(a)), (0, s, 0), .013, .010, 'blank') for a in [TAU * k / 6 for k in range(6)]]; [B.quader((.10, .10, .012), (x0 + x, s * .36, .126), 'zink', .003) for x in (-.26, .26)]; [B.schraube((x0 + x, s * .365, .134), 'z', .016, .020, 'blank') for x in (-.26, .26)]
    B.kasten((x0 - .33, -.285, .12), (x0 - .30, .285, .15), 'zink', .004); B.kasten((x0 + .25, -.285, .12), (x0 + .31, .285, .60), 'zink', .006); B.zyl(.045, .05, (x0 + .22, 0, .96), 'z', 'gummi', 12, .008); B.kasten((x0 + .17, -.285, .88), (x0 + .27, .285, .94), 'zink', .005)
    B.kasten((x0 - .20, .36, .12), (x0 + .20, .60, 1.02), 'grau', .016); B.kasten((x0 - .21, .35, 1.02), (x0 + .21, .61, 1.05), 'anthrazit', .008); B.quader((.02, .10, .14), (x0 + .205, .48, .80), 'schwarz', .005); B.kasten((x0 - .16, .602, .20), (x0 + .16, .612, .94), 'grau', .006); B.zyl(.012, .02, (x0 + .12, .62, .60), 'y', 'schwarz', 8, .002)
    # Auflagegabel
    x1 = DREH[0] + 7.30; B.kasten((x1 - .30, -.30, -.02), (x1 + .30, .30, .08), 'beton', .015); B.kasten((x1 - .07, -.07, .08), (x1 + .07, .07, .98), 'zink', .010); B.kasten((x1 - .13, -.13, .08), (x1 + .13, .13, .10), 'zink', .003); [B.schraube((x1 + a * .10, b * .10, .10), 'z', .014, .018, 'blank') for a in (-1, 1) for b in (-1, 1)]
    B.kasten((x1 - .06, -.13, .97), (x1 + .06, .13, .995), 'zink', .004); [B.huelle([(x1 + x, s * y, z) for x in (-.06, .06) for y, z in ((.085, .99), (.11, .99), (.15, 1.24), (.128, 1.24))], 'zink', .004) for s in (-1, 1)]; B.kasten((x1 - .055, -.075, .995), (x1 + .055, .075, 1.030), 'gummi', .006); [B.kasten((x1 - .075, -.075, z), (x1 + .075, .075, z + .10), c, .006) for z, c in ((.30, 'rot'), (.40, 'hell'), (.50, 'rot'), (.60, 'hell'))]
    return B
def haus():
    """Postenhaus 1,7 × 1,9 × 2,6 m, Ursprung = Mitte am Boden; Schalter nach +x, Tür nach +y"""
    B = Bau('haus'); B.schlamm = lambda p, n: np.clip((.55 - p[:, 2]) / .7, 0, 1); a, b = .85, .95; B.kasten((-a - .10, -b - .10, -.02), (a + .10, b + .10, .12), 'beton', .015); H = 2.42; W = 'hell'
    for sx in (-1, 1):
        for sy in (-1, 1): B.kasten((sx * (a - .09), sy * (b - .09), .12), (sx * a, sy * b, H), 'anthrazit', .010)
    B.kasten((-a + .02, -b + .02, .12), (a - .02, b - .02, 1.02), W, .006); B.kasten((-a + .02, -b + .02, 2.10), (a - .02, b - .02, H), W, .006)
    for s in (-1, 1): [B.quader((.014, .012, .86), (s * (a - .018), y, .57), 'grau', .003) for y in (-.45, 0, .45)]; [B.quader((.012, .014, .86), (x, s * (b - .018), .57), 'grau', .003) for x in (-.4, 0, .4)]
    for z in (1.035, 2.085): B.kasten((-a - .005, -b - .005, z - .022), (a + .005, b + .005, z + .022), 'anthrazit', .006)
    # Umrisse hinter der Scheibe: Pult, Bildschirm, Regal, Jalousie (liegen 2 mm vor dem schwach leuchtenden Glas aus hauslicht)
    for s in (-1, 1):
        B.kasten((-a + .06, s * (b - .050), 1.05), (a - .06, s * (b - .047), 1.24), 'dunkel', 0); B.kasten((s * (a - .050), -b + .06, 1.05), (s * (a - .047), b - .06, 1.24), 'dunkel', 0); [B.kasten((-a + .06, s * (b - .050), z), (a - .06, s * (b - .047), z + .030), 'dunkel', 0) for z in (1.80, 1.86, 1.92, 1.98, 2.04)]; [B.kasten((s * (a - .050), -b + .06, z), (s * (a - .047), b - .06, z + .030), 'dunkel', 0) for z in (1.86, 1.92, 1.98, 2.04)]
        B.kasten((.18, s * (b - .050), 1.30), (.60, s * (b - .047), 1.58), 'dunkel', 0); B.kasten((.36, s * (b - .050), 1.2), (.42, s * (b - .047), 1.32), 'dunkel', 0); B.kasten((-.62, s * (b - .050), 1.2), (-.34, s * (b - .047), 1.44), 'dunkel', 0); B.kasten((s * (a - .050), -.70, 1.28), (s * (a - .047), -.30, 1.54), 'dunkel', 0)
    for s in (-1, 1): B.kasten((s * (a - .055), -.03, 1.04), (s * (a - .01), .03, 2.08), 'anthrazit', .005); B.kasten((-.03, s * (b - .055), 1.04), (.03, s * (b - .01), 2.08), 'anthrazit', .005)
    B.kasten((a - .01, .06, 1.02), (a + .24, .78, 1.055), 'zink', .006); [B.huelle([(a + x, y + d, z) for d in (-.012, .012) for x, z in ((-.01, 1.02), (.20, 1.02), (-.01, .86))], 'zink', 0) for y in (.16, .68)]; B.kasten((a - .045, .08, 1.06), (a - .015, .76, 1.46), 'glas', .003); B.kasten((a - .03, .06, 1.45), (a + .004, .78, 1.49), 'anthrazit', .004)
    B.kasten((-a - .20, -b - .20, H), (a + .30, b + .20, H + .13), 'anthrazit', .015); B.kasten((-a - .14, -b - .14, H + .12), (a + .24, b + .14, H + .15), 'grau', .010); B.kasten((-.55, -.4, H + .14), (.15, .3, H + .42), 'grau', .025); [B.quader((.008, .62, .010), (.153, -.05, H + .20 + k * .04), 'dunkel', 0) for k in range(5)]
    B.rohr([(-a - .05, b + .05, H), (-a - .05, b + .05, .12)], .035, 'zink', 8); B.quader((.10, .05, .30), (a + .02, -b + .30, 1.80), 'schwarz', .012); B.zyl(.05, .16, (a + .22, -b - .10, H - .06), (.6, -.8, -.25), 'hell', 12, .01)
    B.kasten((-.40, b - .01, .12), (.42, b + .015, 2.10), 'grau', .008); B.quader((.10, .06, .02), (.30, b + .045, 1.08), 'zink', .006); return B
def hauslicht():
    B = Bau('hauslicht', staub=False); B.quader((.06, 1.30, .025), (1.02, 0, 2.405), 'weissglas', .006); B.quader((1.0, .06, .025), (0, -1.05, 2.405), 'weissglas', .006); B.kasten((-.80, -.90, 1.03), (.80, .90, 2.09), 'warm', 0); return B
def barriere():
    """Betonleitwand, 2,4 m lang (y), Ursprung = Mitte am Boden"""
    B = Bau('barriere'); B.schlamm = lambda p, n: np.clip((.5 - p[:, 2]) / .6, 0, 1); P = [(.30, 0), (.30, .08), (.17, .30), (.095, .88), (.075, .90)]; P = [(-x, z) for x, z in P] + P[::-1]; B.prisma(P, -1.2, 1.2, 'beton', .014, achse='y')
    [B.kasten((s_ * .20, y - .15, 0), (s_ * .31, y + .15, .07), 'dunkel', 0) for s_ in (-1, 1) for y in (-.6, .6)]; [B.rohr([(x, y, .905), (x, y, .945), (x, y + .12, .945), (x, y + .12, .905)], .012, 'kette', 6) for x, y in ((0, -.66), (0, .54))]
    for s in (-1, 1): [B.quader((.010, .10, .055), (s * .135, y, .60), 'hell' if k % 2 else 'rot', .003, rot=(0, s * -.13, 0)) for k, y in enumerate(np.linspace(-.9, .9, 4))]; B.kasten((-.03, s * 1.19, .22), (.03, s * 1.235, .74), 'kette', .006)
    return B
def bau_schranke(back):
    T = [steher(), haus(), balken(), leuchte(), barriere(), hauslicht()]; ausgeben('schranke', T, dict(drehpunkt=DREH, laenge=BL, n=N_L, lx=[LX0, LX1], h=[.20, .13]), 2048, 24, {b.name: (0 if i == 0 else 12 * i, 0, 0 if i in (0, 1, 4) else 6) for i, b in enumerate(T)}, back=back)

# ======================================================================================================================
if __name__ == '__main__':
    A = sys.argv[1:]; W = {'panzer': bau_panzer, 'panzer_leicht': bau_panzer_leicht}; W.update({k[4:]: v for k, v in list(globals().items()) if k.startswith('bau_') and callable(v)}); t0 = time.time()
    for k in (W if not A or A[0] == 'alle' else [a for a in A if a not in ('ohneback', 'altbild')]): t = time.time(); W[k]('ohneback' not in A); print(f'{k}: {time.time() - t:.0f} s')
