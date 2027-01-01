"""Stadtkasten: detaillierte Gebäude, die in echte Bruchstücke zerfallen. 1 Einheit = 1 m, z = 0 ist der Gehweg, die Straße liegt vorn (−Y), die Kamera schaut nach +Y.
Alles, was fallen kann, gehört einem Haus() und ist entweder ein Bruchstück (konvex, Fugen unsichtbar: quader, konvex, wand, decke, attika)
oder ein fertiges Teil (teil: Fenster, Schild, Möbel), das als Ganzes fällt. kind() hängt etwas ohne eigene Physik an ein Stück."""
from stoffe import *

# ====================================================================== Zerbrechen
def _punkte(x0, x1, n, rng):
    """n gestreute Punkte im Quader; dünne Platten werden nur in der Fläche geteilt, Balken nur der Länge nach"""
    d = [b - a for a, b in zip(x0, x1)]; so = sorted(d); platte = so[0] < .5 * so[1]; i = d.index(so[0]); ax = [j for j in range(3) if j != i] if platte else [0, 1, 2]
    if so[1] < .35 * so[2]: ax = [d.index(so[2])]
    P = []
    for _ in range(n):
        K = []
        for _ in range(10):
            v = [x0[a] + d[a] / 2 for a in range(3)]
            for j in ax: v[j] = x0[j] + d[j] * rng.random()
            v = Vector(v); K.append((min([(v - q).length for q in P], default=0), v))
        P.append(max(K, key=lambda k: k[0] * rng.uniform(.55, 1))[1])
    return P
def zerlegen(bm0, P):
    """konvexen Körper in Voronoi-Zellen um die Punkte P teilen; Bruchflächen tragen innen = 1"""
    if bm0.faces.layers.int.get('innen') is None: bm0.faces.layers.int.new('innen')
    if len(P) < 2: return [bm0]
    out = []
    for i, p in enumerate(P):
        bm = bm0.copy(); lay = bm.faces.layers.int['innen']; r_max = 1e9
        for j, q in sorted(enumerate(P), key=lambda t: (t[1] - p).length):
            if j == i: continue
            if (q - p).length > 2 * r_max: break
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(p + q) / 2, plane_no=q - p, clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
            if e:
                for x in bmesh.ops.contextual_create(bm, geom=e)['faces']: x[lay] = 1
            r_max = max([(v.co - p).length for v in bm.verts], default=0)
        if len(bm.verts) >= 4: bmesh.ops.recalc_face_normals(bm, faces=bm.faces); out.append(bm)
        else: bm.free()
    bm0.free(); return out
def bm_quader(a, b):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector([a[k] + (v.co[k] + .5) * (b[k] - a[k]) for k in range(3)])
    return bm
def bm_konvex(V):
    """konvexe Hülle einer Punktliste (Giebel, Schrägen, Bogensteine, Säulentrommeln)"""
    me = bpy.data.meshes.new('t'); bm = bmesh.new(); [bm.verts.new(v) for v in V]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); lose = [v for v in bm.verts if not v.link_faces]
    if lose: bmesh.ops.delete(bm, geom=lose, context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.004, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bpy.data.meshes.remove(me); return bm

class Flaeche:
    """Außenfläche einer Wand: u entlang der Wand (Weltkoordinate), t nach außen (0 = Putz), z nach oben"""
    def __init__(s, achse, q, aussen): s.achse, s.q, s.aus = achse, q, aussen; s.rechts = (1 if aussen < 0 else -1) if achse == 'x' else (-1 if aussen < 0 else 1)   # Leserichtung von außen
    def p(s, u, t, z): return (u, s.q + s.aus * t, z) if s.achse == 'x' else (s.q + s.aus * t, u, z)
    def kiste(s, n, u0, u1, t0, t1, z0, z1, m, b=0.):
        """Quader im Netz n, Maße an der Wand"""
        A, B = s.p(u0, t0, z0), s.p(u1, t1, z1); n.box([abs(q - p) for p, q in zip(A, B)], [(p + q) / 2 for p, q in zip(A, B)], m, b); return n
    def stab(s, n, u, z0, z1, t, r, m):
        """senkrechter Griff"""
        n.zyl(s.p(u, t, z0), s.p(u, t, z1), r, m, 10); [n.zyl(s.p(u, t - .06, z), s.p(u, t, z), r * .8, m, 8) for z in (z0 + .03, z1 - .03)]; return n
    def feld(s, u0, u1, z0, z1, t, m):
        """bedrucktes Rechteck, von außen richtig herum lesbar (UV 0–1)"""
        a, b = (u0, u1) if s.rechts > 0 else (u1, u0); me = bpy.data.meshes.new('feld'); me.from_pydata([s.p(a, t, z0), s.p(b, t, z0), s.p(b, t, z1), s.p(a, t, z1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
        for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
        me.materials.append(m); me.update(); return me
def of(u0, u1, z0, z1, art='fenster', nx=2, nz=1, rahmen=None, **k):
    """Öffnung für wand(). art = fenster | schaufenster | tuer | tor | loch.
    Fenster: nx, nz = Teilung, kaempfer = Höhe des Querholzes (0–1, nur bei nz=2), rollo = 0…1, stoff = Farbe, bank = True/False, bankmat, gewaende = Material der Einfassung.
    Tür: nx = Flügel, blatt = Material, glasanteil = 0…1, oberlicht = Höhe in m. Tor: blatt, lamellen, fenster = True (Sichtfenster)."""
    if art in ('tuer', 'tor'): k.setdefault('blatt', farbe('#4b5a4e', .4, 0, .3))
    return dict(u0=min(u0, u1), u1=max(u0, u1), z0=z0, z1=z1, art=art, nx=nx, nz=nz, rahmen=rahmen or farbe('#f3f1ea', .4, 0, .2), **k)
def reihe(a, b, n, breite, z0, z1, **k):
    """n gleich verteilte Öffnungen zwischen a und b"""
    w = (b - a) / n; return [of(a + (i + .5) * w - breite / 2, a + (i + .5) * w + breite / 2, z0, z1, **k) for i in range(n)]

class Haus:
    """sammelt Bruchstücke und Teile; fein = Faktor für die Zahl der Bruchstücke"""
    def __init__(s, seed=1, fein=1.): s.rng = random.Random(seed); s.fein = fein; s.teile, s.kinder, s.lampen = [], [], []
    # ---------- Bruchstücke
    def _stueck(s, bm, m, kern, seiten, gruppe, dichte):
        lay = bm.faces.layers.int['innen']; ms = [m, kern] + [x for x in dict.fromkeys(seiten.values()) if x not in (m, kern)]; I = []
        for f in bm.faces:
            if f[lay]: I.append(1); continue
            n = f.normal; a = max(range(3), key=lambda k: abs(n[k])); w = seiten.get(('-' if n[a] < 0 else '+') + 'xyz'[a]) if abs(n[a]) > .7 else None; I.append(ms.index(w) if w else 0)
        c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); me = bpy.data.meshes.new(gruppe); bm.to_mesh(me); vol = abs(bm.calc_volume()); bm.free(); setort(me); me.transform(Matrix.Translation(-c)); [me.materials.append(x) for x in ms]; me.polygons.foreach_set('material_index', I); me.update()
        o = link(bpy.data.objects.new(gruppe, me)); o.location = c; o['g'] = gruppe; o['heim'] = c; o['kg'] = max(.05, vol * 2000 * dichte); s.teile.append(o); return o
    def konvex(s, bm, m, kern=None, n=1, seiten=None, gruppe='wand', dichte=1.):
        """beliebiger konvexer Körper (bm_quader, bm_konvex) in rund n Bruchstücke. m = Oberfläche, kern = Bruchfläche, seiten = {'-y': Material, '+z': …} für einzelne Seiten"""
        V = [v.co for v in bm.verts]; a = [min(v[k] for v in V) for k in range(3)]; b = [max(v[k] for v in V) for k in range(3)]; n = max(1, round(n * s.fein)) if n > 1 else 1
        return [s._stueck(q, m, kern or bruchziegel(), seiten or {}, gruppe, dichte) for q in zerlegen(bm, _punkte(a, b, n, s.rng) if n > 1 else [])]
    def quader(s, a, b, m, kern=None, n=1, seiten=None, gruppe='wand', dichte=1.):
        a, b = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]; return s.konvex(bm_quader(a, b), m, kern, n, seiten, gruppe, dichte)
    def teil(s, x, gruppe='teil', kg=None):
        """fertiges Teil (Netz()-Sammler oder Mesh, Maße in Hauskoordinaten); fällt als Ganzes, stößt mit seiner konvexen Hülle an"""
        me = x.netz() if isinstance(x, Netz) else x; setort(me); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); c = Vector((lo + hi) / 2); me.transform(Matrix.Translation(-c)); me.update()
        o = link(bpy.data.objects.new(gruppe, me)); o.location = c; o['g'] = gruppe; o['heim'] = c; o['kg'] = kg or max(.4, float(np.prod(np.maximum(hi - lo, .03))) * 260); s.teile.append(o); return o
    def kind(s, eltern, x):
        """Anhängsel ohne eigene Physik (Bewehrung, Kabel, Lampe unter der Decke): Netz() oder Mesh in Hauskoordinaten, folgt dem Stück eltern"""
        me = x.netz() if isinstance(x, Netz) else x; setort(me); me.transform(Matrix.Translation(-Vector(eltern['heim']))); me.update(); o = link(bpy.data.objects.new('kind', me)); o.parent = eltern; s.kinder.append(o); return o
    # ---------- Wand mit Öffnungen
    def wand(s, achse, a, b, q, z0, z1, m, oeff=(), d=.36, aussen=-1, kern=None, innen=None, dicht=1.15, gruppe='wand', reveal=.15):
        """Wand entlang achse ('x' oder 'y') von a bis b, Mittellinie q, Außenseite in Richtung aussen (−1/+1) der anderen Achse. oeff = Liste aus of(…).
        Rahmen, Glas und Fensterbank kommen von selbst dazu. dicht = Bruchstücke je m². Rückgabe: Flaeche für Schilder, Gesimse, Lampen."""
        kern = kern or bruchziegel(); innen = innen or farbe('#efe9dc', .85); oeff = list(oeff); U = sorted({round(v, 4) for v in [a, b] + [o[k] for o in oeff for k in ('u0', 'u1')]}); nr = {'x': 'y', 'y': 'x'}[achse]; se = {('-' if aussen > 0 else '+') + nr: innen}
        def K(u0, u1, v0, v1): return ((u0, q - d / 2, v0), (u1, q + d / 2, v1)) if achse == 'x' else ((q - d / 2, u0, v0), (q + d / 2, u1, v1))
        for u0, u1 in zip(U, U[1:]):
            z = z0
            for o in sorted([o for o in oeff if o['u0'] < u0 + 1e-3 and o['u1'] > u1 - 1e-3], key=lambda o: o['z0']) + [None]:
                e = z1 if o is None else o['z0']
                if e > z + 1e-3: A, B = K(u0, u1, z, e); s.quader(A, B, m, kern, max(1, round((u1 - u0) * (e - z) * dicht + .3)), se, gruppe)
                if o is not None: z = o['z1']
        F = Flaeche(achse, q + aussen * d / 2, aussen)
        for o in oeff:
            if o['art'] != 'loch': s.oeffnung(F, o, reveal)
        return F
    def oeffnung(s, F, o, reveal=.15):
        """Rahmen, Glas, Fensterbank, Rollo; Tür mit Blatt und Griff; Rolltor"""
        u0, u1, z0, z1 = (o[k] for k in ('u0', 'u1', 'z0', 'z1')); ra = o['rahmen']; gl = glas(); w = .065; t = -reveal; art = o['art']
        def rahmen(u0, u1, z0, z1, nx, nz, w, tief=.07, kaempfer=None):
            n = Netz('rahmen'); [F.kiste(n, x, x + w, t - tief, t, z0, z1, ra, .008) for x in (u0, u1 - w)]; [F.kiste(n, u0 + w, u1 - w, t - tief, t, z, z + w, ra, .008) for z in (z0, z1 - w)]
            for i in range(1, nx): x = u0 + (u1 - u0) * i / nx; F.kiste(n, x - w * .55, x + w * .55, t - tief, t, z0 + w, z1 - w, ra, .008)
            for j in range(1, nz): z = z0 + (z1 - z0) * (kaempfer if kaempfer and nz == 2 else j / nz); F.kiste(n, u0 + w, u1 - w, t - tief * .8, t - .01, z - w * .4, z + w * .4, ra, .006)
            return n
        def scheibe(u0, u1, z0, z1, n):
            for q in s.quader(F.p(u0, t - .045, z0), F.p(u1, t - .031, z1), gl, gl, n, None, 'glas', .8): q.visible_shadow = False
        if art in ('fenster', 'schaufenster'):
            n = rahmen(u0, u1, z0, z1, o['nx'], o['nz'], w, kaempfer=o.get('kaempfer')); ro = o.get('rollo', 0.)
            if ro: F.kiste(n, u0 + w, u1 - w, t - .115, t - .10, z1 - w - (z1 - z0 - 2 * w) * ro, z1 - w, farbe(o.get('stoff', '#e9e2d2'), .9))
            s.teil(n, 'rahmen', 14); scheibe(u0 + w * .6, u1 - w * .6, z0 + w * .6, z1 - w * .6, max(2, round((u1 - u0) * (z1 - z0) * 2.2)))
            if o.get('bank', True): n = Netz('bank'); F.kiste(n, u0 - .05, u1 + .05, .004, .06, z0 - .045, z0 - .002, o.get('bankmat') or farbe('#b9bcbd', .4, .6), .006); F.kiste(n, u0 + .004, u1 - .004, -reveal, .004, z0 + .002, z0 + .012, o.get('bankmat') or farbe('#b9bcbd', .4, .6)); s.teil(n, 'bank', 6)
            g = o.get('gewaende')
            if g:
                n = Netz('gewaende'); r = .13; [F.kiste(n, x0, x1, .003, .035, zz0, zz1, g, .008) for x0, x1, zz0, zz1 in ((u0 - r, u0, z0, z1), (u1, u1 + r, z0, z1), (u0 - r - .03, u1 + r + .03, z1, z1 + r + .02))]; s.teil(n, 'gewaende', 30)
        elif art == 'tuer':
            bl = o['blatt']; nx = o['nx']; n = rahmen(u0, u1, z0, z1, 1, 1, .08); ob = o.get('oberlicht', .0); zt = z1 - .08 - ob; br = (u1 - u0 - .16) / nx; griff = farbe('#c9ccce', .25, 1.)
            if ob: F.kiste(n, u0 + .08, u1 - .08, t - .06, t, zt, zt + .06, ra, .006); scheibe(u0 + .08, u1 - .08, zt + .06, z1 - .08, 3)
            s.teil(n, 'rahmen', 25)
            for i in range(nx):
                x0 = u0 + .08 + i * br + .006; x1 = x0 + br - .012; n = Netz('tuer'); gv = o.get('glasanteil', .6)
                if gv:
                    zg = zt - .14 - (zt - z0) * gv; [F.kiste(n, p, q, t - .055, t - .005, z0 + .01, zt - .005, bl, .006) for p, q in ((x0, x0 + .11), (x1 - .11, x1))]; F.kiste(n, x0 + .11, x1 - .11, t - .055, t - .005, z0 + .01, zg, bl, .006); F.kiste(n, x0 + .11, x1 - .11, t - .055, t - .005, zt - .13, zt - .005, bl, .006); scheibe(x0 + .11, x1 - .11, zg, zt - .13, 3)
                else: F.kiste(n, x0, x1, t - .055, t - .005, z0 + .01, zt - .005, bl, .006); [F.kiste(n, x0 + .12, x1 - .12, t - .008, t + .008, a_, b_, bl, .006) for a_, b_ in ((z0 + .25, z0 + .95), (z0 + 1.15, zt - .2))]
                F.stab(n, x1 - .06 if i == 0 and nx == 2 else x0 + .06, z0 + .85, z0 + 1.35, t + .05, .014, griff); s.teil(n, 'tuer', 35)
        elif art == 'tor':
            n = Netz('tor'); k = o.get('lamellen', 9); h = (z1 - z0) / k; fb = o['blatt']; dk = farbe('#20282d', .1, 0, 1.); fz = {k - 3, k - 4} if o.get('fenster') else set(); m_ = max(3, round((u1 - u0) / .75))
            for i in range(k):
                F.kiste(n, u0 + .03, u1 - .03, t - .06, t, z0 + i * h + .012, z0 + (i + 1) * h - .012, fb, .014)
                if i in fz: [F.kiste(n, u0 + (u1 - u0) * (j + .18) / m_, u0 + (u1 - u0) * (j + .82) / m_, t - .01, t + .006, z0 + i * h + .06, z0 + (i + 1) * h - .06, dk, .004) for j in range(m_)]
            s.teil(n, 'tor', 120); n = Netz('zarge'); [F.kiste(n, x, x + .09, -.10, .02, z0, z1, ra, .01) for x in (u0, u1 - .09)]; F.kiste(n, u0, u1, -.10, .02, z1 - .10, z1, ra, .01); s.teil(n, 'rahmen', 40)
    def geschoss(s, x0, x1, y0, y1, z0, z1, m, vorn=(), hinten=(), links=(), rechts=(), d=.36, **k):
        """vier Außenwände eines Geschosses mit sauberen Ecken; Öffnungen je Seite in Weltkoordinaten. Rückgabe: Flächen (vorn, hinten, links, rechts)"""
        return (s.wand('x', x0, x1, y0 + d / 2, z0, z1, m, vorn, d, -1, **k), s.wand('x', x0, x1, y1 - d / 2, z0, z1, m, hinten, d, 1, **k), s.wand('y', y0 + d, y1 - d, x0 + d / 2, z0, z1, m, links, d, -1, **k), s.wand('y', y0 + d, y1 - d, x1 - d / 2, z0, z1, m, rechts, d, 1, **k))
    def trennwand(s, achse, a, b, q, z0, z1, m=None, tueren=(), d=.14, dicht=.8):
        """Innenwand, tueren = Mitten von Türöffnungen (1 m breit, 2,1 m hoch)"""
        m = m or farbe('#efe9dc', .85); s.wand(achse, a, b, q, z0, z1, m, [of(t - .5, t + .5, z0, z0 + 2.1, 'loch') for t in tueren], d, -1, None, m, dicht, 'wand')
    # ---------- Decken, Dächer
    def decke(s, x0, x1, y0, y1, z0, z1, boden=None, unten=None, rand=None, kern=None, n=None, eisen=True):
        """Stahlbetondecke; boden = Belag oben, unten = Deckenputz, rand = Stirnseite (Fassadenmaterial, dann ist sie außen unsichtbar). Aus Bruchkanten ragt Bewehrung"""
        S_ = s.quader((x0, y0, z0), (x1, y1, z1), rand or beton(), kern or bruchbeton(), n or max(2, round((x1 - x0) * (y1 - y0) * .38)), {'+z': boden or platten('#c9bfa9', '#a79d88', .6, .6, 0, .45), '-z': unten or farbe('#ece8de', .9)}, 'decke'); st = farbe('#7a5540', .7, .5)
        if eisen and len(S_) > 1:
            for o in S_:
                v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) + np.array(o['heim'][:]); lo, hi = v.min(0), v.max(0); n_ = Netz('eisen')
                for a, l0, l1, g0, g1 in ((0, lo[0], hi[0], x0, x1), (1, lo[1], hi[1], y0, y1)):
                    for _ in range(2):
                        c = o['heim'][1 - a] + s.rng.uniform(-.25, .25) * (hi[1 - a] - lo[1 - a]); e0, e1 = max(g0 + .06, l0 - s.rng.uniform(.10, .45)), min(g1 - .06, l1 + s.rng.uniform(.10, .45)); zz = z0 + (z1 - z0) * s.rng.uniform(.3, .7); n_.zyl(*([(e0, c, zz), (e1, c, zz)] if a == 0 else [(c, e0, zz), (c, e1, zz)]), .011, st, 6)
                s.kind(o, n_)
        return S_
    def ziegelfeld(s, O, U, V, b, l, ton=None, bw=.24, rl=.34, feld=(1.25, 1.35)):
        """Dachfläche aus echten Hohlziegeln: O = Ecke an der Traufe, U = Richtung der Traufe, V = Richtung zum First (Einheitsvektoren), b × l m; fällt in kleinen Feldern"""
        O, U, V = Vector(O), Vector(U).normalized(), Vector(V).normalized(); W = U.cross(V); um = W.z < 0; W = -W if um else W; ton = ton or ziegelton(); nb, nl = max(1, round(b / bw)), max(1, round(l / rl)); bw, rl = b / nb, l / nl; pb, pl = max(1, round(feld[0] / bw)), max(1, round(feld[1] / rl)); prof = [(-.5, .012), (-.34, .012), (-.18, .045), (.0, .066), (.18, .045), (.34, .012), (.46, .012)]; q = len(prof)
        for i0 in range(0, nb, pb):
            for j0 in range(0, nl, pl):
                P, F = [], []
                for i in range(i0, min(nb, i0 + pb)):
                    for j in range(j0, min(nl, j0 + pl)):
                        k = len(P); dz = s.rng.uniform(-.004, .004)
                        for yy, faktor, hh in ((0, 1., .036), (0, 1., .002), (1.10 if j + 1 < min(nl, j0 + pl) else 1.01, 1., .0)):
                            for u, h in prof: P.append(O + U * ((i + .5 + u) * bw) + V * ((j + yy) * rl) + W * (h * faktor + hh + dz))
                        G = [(k + a, k + a + 1, k + 2 * q + a + 1, k + 2 * q + a) for a in range(q - 1)] + [(k + q + a, k + q + a + 1, k + a + 1, k + a) for a in range(q - 1)]; F += [g[::-1] for g in G] if um else G
                me = bpy.data.meshes.new('ziegel'); me.from_pydata(P, [], F); me.materials.append(ton); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); s.teil(me, 'ziegel', 45)
    def satteldach(s, x0, x1, y0, y1, z, h, ueb=.45, ton=None, giebel=None, kern=None, d=.36, rinne=True):
        """Satteldach mit First entlang x über dem Grundriss (Unterkante z, Höhe h): Giebelwände, Sparren, Ziegel, Firstziegel, Rinnen und Fallrohre"""
        ym = (y0 + y1) / 2; ton = ton or ziegelton(); hz = holz('#9c7248', '#6f4d2d', 1); hy = (y1 - y0) / 2; n_ = math.hypot(hy, h); c_ = hy / n_; s_ = h / n_; zi = farbe('#8f979b', .4, .7); hoch = .15
        if giebel:
            for xa in (x0, x1 - d): s.konvex(bm_konvex([(xx, yy, zz) for xx in (xa, xa + d) for yy, zz in ((y0 + .02, z), (y1 - .02, z), (ym, z + h - .02))]), giebel, kern, max(3, round(hy * h * 1.1)), None, 'wand')
        k = max(2, round((x1 - x0 - 2 * d) / .95)); xa, xb = x0 + d + .08, x1 - d - .08
        for i in range(k + 1):
            x = xa + (xb - xa) * i / k
            for sg in (-1, 1): n = Netz('sparren'); a = Vector((x, ym + sg * (hy + ueb * .8), z - h / hy * ueb * .8 + hoch * .55)); b = Vector((x, ym + sg * .10, z + h * (1 - .10 / hy) + hoch * .55)); n.box((.09, (b - a).length, .14), (a + b) / 2, hz, .008, (math.atan2(b.z - a.z, b.y - a.y), 0, 0)); s.teil(n, 'sparren', 30)
        for sg in (-1, 1): V = Vector((0, -sg * c_, s_)); s.ziegelfeld(Vector((x0 - ueb * .6, ym + sg * hy, z + hoch * 1.25)) - V * ueb, (1, 0, 0), V, x1 - x0 + ueb * 1.2, n_ + ueb, ton)
        x = x0 - ueb * .6; xe = x1 + ueb * .6
        while x < xe - .1:
            n = Netz('first'); l = min(1.1, xe - x); [n.zyl((x + q * .37, ym, z + h + hoch * 1.2 + .03), (min(xe, x + q * .37 + .40), ym, z + h + hoch * 1.2 + .045), .13, ton, 14) for q in range(3) if q * .37 < l - .05]; s.teil(n, 'first', 12); x += 1.1
        if rinne:
            for sg in (-1, 1):
                yy = ym + sg * (hy + ueb * c_ + .06); zz = z - ueb * s_ + hoch * 1.1; x = x0 - ueb * .6
                while x < xe - .1:
                    l = min(2.4, xe - x); n = Netz('rinne'); A = [(yy + .08 * math.cos(a), zz + .08 * math.sin(a)) for a in np.linspace(math.pi, TAU, 9)]; B = [(yy + .07 * math.cos(a), zz + .07 * math.sin(a)) for a in np.linspace(TAU, math.pi, 9)]
                    for (p0, p1, p2, p3) in zip(A, A[1:], B[::-1][1:], B[::-1]): n.prisma([p0, p1, p2, p3], x, x + l - .004, zi, 'x')
                    s.teil(n, 'rinne', 5); x += l
                for xx in (x0 + .14, x1 - .14): ya = ym + sg * (hy + .09); n = Netz('rohr'); n.zug([(xx, yy, zz - .07), (xx, yy, zz - .18), (xx, ya, zz - .48), (xx, ya, .28), (xx, ya + sg * .10, .14)], .045, zi, 10); [n.box((.13, .06, .03), (xx, ya - sg * .03, q), zi) for q in np.arange(1., zz - .6, 1.6)]; s.teil(n, 'rohr', 9)
    def attika(s, x0, x1, y0, y1, z, h, m, d=.25, kern=None, blech=None, dicht=1.4):
        """Dachrand eines Flachdachs mit Blechabdeckung"""
        bl = blech or farbe('#9aa1a5', .35, .7)
        for A, B, ax in (((x0, y0), (x1, y0 + d), 0), ((x0, y1 - d), (x1, y1), 0), ((x0, y0 + d), (x0 + d, y1 - d), 1), ((x1 - d, y0 + d), (x1, y1 - d), 1)):
            l = B[ax] - A[ax]; s.quader((*A, z), (*B, z + h), m, kern, max(2, round(l * h * dicht + l * .45)), None, 'attika'); k = max(1, round(l / 1.8))
            for i in range(k): n = Netz('blech'); lo, hi = list(A), list(B); lo[ax], hi[ax] = A[ax] + l * i / k, A[ax] + l * (i + 1) / k - .006; e = [.03, .03]; e[ax] = 0; n.box((hi[0] - lo[0] + 2 * e[0], hi[1] - lo[1] + 2 * e[1], .035), ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, z + h + .018), bl, .008); s.teil(n, 'blech', 6)
    def gesims(s, F, u0, u1, z, m, prof=((0, .06), (.05, .10), (.11, .07)), stueck=1.6):
        """waagerechtes Gesims: prof = [(Vorsprung unten …, Höhe)] Schichten von unten nach oben (Vorsprung in m, Schichthöhe in m); fällt in Stücken"""
        k = max(1, round((u1 - u0) / stueck))
        for i in range(k):
            n = Netz('gesims'); a, b = u0 + (u1 - u0) * i / k, u0 + (u1 - u0) * (i + 1) / k; zz = z
            for v, h in prof: F.kiste(n, a, b, .003, max(.02, v + .03), zz, zz + h, m, .006 if h > .02 else 0); zz += h
            s.teil(n, 'gesims', 60)
    # ---------- Licht, Schilder, Buchstaben
    def lampe(s, x, y, z, b=3., t=2., watt=60, c=(1., .80, .55)):
        """unsichtbares Flächenlicht unter einer Decke"""
        l = area('raumlicht', (x, y, z), (x, y, z - 1), b, watt, c, t); l.visible_camera = False; s.lampen.append(l); return l
    def schild(s, F, u, z, b, h, text=None, im=None, t=.06, bg='#1f3a5f', fg='#ffffff', glut=0., rahmen=None, t0=.005, **k):
        """Schild flach an der Wandfläche F, Mitte (u, z), b × h m; im = eigenes PIL-Bild statt Text"""
        im = im or schriftbild(text, b, h, bg, fg, **k); m = bildmat('schild' + hashlib.md5(np.asarray(im).tobytes()).hexdigest()[:8], im, glut=glut); n = Netz('schild'); F.kiste(n, u - b / 2 - .02, u + b / 2 + .02, t0, t0 + t, z - h / 2 - .02, z + h / 2 + .02, rahmen or farbe('#d5d8da', .4, .3), .01); o = s.teil(n, 'schild', 20); s.kind(o, F.feld(u - b / 2, u + b / 2, z - h / 2, z + h / 2, t0 + t + .003, m)); return o
    def buchstaben(s, F, text, u, z, h, m, tief=.08, datei='font_IT800.ttf', luft=.13, t=.03):
        """aufgesetzte Einzelbuchstaben, mittig um u, Versalhöhe h m; jeder fällt einzeln"""
        fo = bpy.data.fonts.load(f'{D}/{datei}', check_existing=True); O = []; x = 0.
        for ch in text:
            if ch == ' ': x += h * .36; continue
            c = bpy.data.curves.new('b', 'FONT'); c.body = ch; c.font = fo; c.size = h / .73; c.extrude = tief / 2; c.resolution_u = 4; q = link(bpy.data.objects.new('b', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
            v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); l0, l1 = v[:, 0].min(), v[:, 0].max(); O.append((me, v, x - l0)); x += (l1 - l0) + h * luft
        w = x - h * luft
        for me, v, dx in O:
            me.vertices.foreach_set('co', np.array([F.p(u + F.rechts * (p[0] + dx - w / 2), t + tief / 2 + p[2], z - h / 2 + p[1]) for p in v], np.float32).ravel()); me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update(); s.teil(me, 'buchstabe', 3)
        return w

# ====================================================================== Möbel und Kleinteile (Hauskoordinaten, fallen als Ganzes)
def tisch(H, x, y, z, b=1.4, t=.7, h=.74, m=None, bein=None):
    n = Netz('tisch'); m = m or holz('#c9a06b', '#a87c48'); bein = bein or farbe('#5b6166', .4, .7); n.box((b, t, .035), (x, y, z + h - .018), m, .008); [n.box((.04, .04, h - .036), (x + p * (b / 2 - .05), y + q * (t / 2 - .05), z + (h - .036) / 2 + .002), bein) for p in (-1, 1) for q in (-1, 1)]; return H.teil(n, 'moebel', 18)
def stuhl(H, x, y, z, rz=0., c='#3f6f8f'):
    """Lehne nach +y vor der Drehung"""
    n = Netz('stuhl'); n.X = lage((x, y, z + .002), (0, 0, rz)); m = farbe(c, .5); b = farbe('#777d82', .35, .8); n.box((.42, .42, .03), (0, 0, .45), m, .01); n.box((.42, .03, .34), (0, .20, .72), m, .01); [n.zyl((p * .18, q * .18, 0), (p * .18, q * .18, .44), .012, b, 6) for p in (-1, 1) for q in (-1, 1)]; [n.zyl((p * .18, .20, .44), (p * .18, .20, .86), .012, b, 6) for p in (-1, 1)]; return H.teil(n, 'moebel', 5)
def regal(H, x, y, z, b=1.2, t=.35, h=1.9, rz=0., m=None, voll=.85, seed=1):
    """Regal mit Büchern oder Ordnern, offene Seite nach −y vor der Drehung"""
    r = random.Random(seed); n = Netz('regal'); n.X = lage((x, y, z + .002), (0, 0, rz)); m = m or holz('#c8a878', '#a5814f'); [n.box((.03, t, h), (p * (b / 2 - .015), 0, h / 2), m) for p in (-1, 1)]; n.box((b, .012, h), (0, t / 2 - .006, h / 2), m); k = max(2, round(h / .38)); F_ = ['#8c2f2b', '#2f4f7a', '#d9c9a3', '#3f6b4a', '#c98a3a', '#5a5f66', '#e6e1d4', '#7a4a6a']; [n.box((b - .06, t - .02, .025), (0, 0, .012 + i * (h - .025) / k), m) for i in range(k + 1)]
    for i in range(k):
        u = -b / 2 + .05
        while u < b / 2 - .08:
            w = r.uniform(.025, .07); hh = r.uniform(.20, .30)
            if r.random() < voll: n.box((w * .94, t * .7, hh), (u + w / 2, .02, .03 + i * (h - .025) / k + hh / 2), farbe(r.choice(F_), .7))
            u += w
    return H.teil(n, 'moebel', 45)
def schreibtisch(H, x, y, z, rz=0., c='#c9a06b'):
    """Schreibtisch mit Bildschirm, Tastatur und Papier; Sitzseite −y vor der Drehung"""
    n = Netz('schreibtisch'); n.X = lage((x, y, z + .002), (0, 0, rz)); m = holz(c, dunkler(c, .8)); g = farbe('#e8e6e0', .5); sw = farbe('#1d2023', .3, 0, .4); me = farbe('#868c91', .35, .8); n.box((1.5, .75, .03), (0, 0, .735), m, .006); n.box((.42, .6, .6), (.48, 0, .40), g, .01); [n.box((.38, .012, .17), (.48, -.306, .22 + i * .19), farbe('#d8d5cc', .5), .004) for i in range(3)]; n.box((.04, .65, .72), (-.70, 0, .36), me)
    n.box((.55, .03, .33), (-.1, .12, 1.0), sw, .008); n.box((.05, .05, .12), (-.1, .13, .80), me); n.box((.22, .16, .012), (-.1, .13, .757), me); n.box((.42, .14, .015), (-.1, -.15, .758), farbe('#33373b', .5), .004); n.box((.21, .30, .02), (.42, -.05, .761), farbe('#f6f4ee', .8)); return H.teil(n, 'moebel', 40)
def bett(H, x, y, z, rz=0., decke='#8fb4c8'):
    n = Netz('bett'); n.X = lage((x, y, z + .002), (0, 0, rz)); g = farbe('#dfe3e5', .35, .3); w = farbe('#f5f4ef', .85); n.box((.92, 2.05, .07), (0, 0, .42), g, .01); n.box((.88, 1.98, .15), (0, 0, .53), w, .05); n.box((.90, 1.25, .06), (0, -.34, .63), farbe(decke, .9), .03); n.box((.6, .36, .10), (0, .76, .65), w, .045); [n.box((.92, .04, .75), (0, q * 1.03, .48), g, .015) for q in (-1, 1)]; [n.zyl((p * .4, q * .95, 0), (p * .4, q * .95, .4), .02, farbe('#8a9095', .3, .8), 8) for p in (-1, 1) for q in (-1, 1)]; return H.teil(n, 'moebel', 55)
def klimageraet(H, x, y, z, b=1.6, t=1.1, h=1.0):
    n = Netz('klima'); g = farbe('#cfd3d4', .45, .4); dk = farbe('#3a3f43', .6); n.box((b, t, h), (x, y, z + h / 2 + .08), g, .02); [n.box((.08, t, .078), (x + q * b * .35, y, z + .041), dk) for q in (-1, 1)]; [n.box((b * .8, .01, .02), (x, y - t / 2 - .004, z + .25 + i * .09), dk) for i in range(int((h - .3) / .09))]; n.ring(min(b, t) * .33, (x, y, z + h + .085), g, .025, 28, 6, (0, 0, 1)); n.dreh([(0, 0), (min(b, t) * .31, 0)], (x, y, z + h + .083), dk, 24); [n.box((min(b, t) * .58, .06, .012), (x, y, z + h + .092), g, 0, (0, .2, a)) for a in (0, math.pi / 3, 2 * math.pi / 3)]; return H.teil(n, 'dach', 90)
def schornstein(H, x, y, z0, z1, b=.6, t=.6, m=None): H.quader((x - b / 2, y - t / 2, z0), (x + b / 2, y + t / 2, z1), m or klinker(), None, max(2, round((z1 - z0) * 3)), None, 'dach'); n = Netz('kappe'); n.box((b + .14, t + .14, .07), (x, y, z1 + .036), beton('#a8a49a', False), .01); n.zyl((x, y, z1 + .07), (x, y, z1 + .35), .11, farbe('#a5563c', .8), 14); return H.teil(n, 'dach', 40)
def deckenleuchte(H, x, y, z, b=1.2, st=5.): """Leuchte unter der Decke bei z"""; n = Netz('leuchte'); n.box((b, .22, .05), (x, y, z - .028), farbe('#e4e6e6', .4), .008); n.box((b - .06, .17, .006), (x, y, z - .057), licht('#fff0d2', st)); return H.teil(n, 'leuchte', 4)

# ====================================================================== Physik
TRAGEND = ('wand', 'decke', 'attika', 'dach', 'saeule', 'giebel')
# Wer mit wem zusammenstößt (gemeinsame Nummer = Stoß). Ineinandergreifende Teile (Glas im Rahmen, Firstziegel auf Ziegeln, Fensterbank in der Laibung) dürfen sich nicht treffen, sonst schießen sie beim Losbrechen davon.
STOSS = {'ziegel': (1,), 'giebel': (0, 3), 'glas': (2,), 'rahmen': (3,), 'gewaende': (3,), 'gesims': (3,), 'schild': (3,), 'buchstabe': (3,), 'uhr': (3,), 'tuer': (4,), 'tor': (4,), 'sparren': (0, 1), 'decke': (0, 1, 2, 3, 4, 5), 'moebel': (0, 3, 4)}
for _g in ('bank', 'first', 'rinne', 'rohr', 'lampe', 'leuchte', 'blech'): STOSS[_g] = (5,)
def _kurven(o): return [fc for l in o.animation_data.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
def physik(H, start, bilder=150, fps=50, kleber=.5, halt=1.2, schwach=0., sub=10, it=16, reib=.8, feder=.05, stoesse=(), hilfe=None, trenn=None, kisten=(((-11.9, -8.6, 0), (-7.1, -6.7, 1.35)), ((5.7, -8.6, 0), (9.9, -6.7, 1.4)), ((-13.6, -5.5, 0), (-13.4, -5.3, 5)), ((13.4, -5.5, 0), (13.6, -5.3, 5)))):
    """Sturz ausrechnen. start(o, c) → Sekunde, ab der das Stück fallen darf (None = bleibt für immer stehen); c = Mitte im heilen Haus, o['g'] = Gruppe.
    kleber = Anteil der Nachbarn, die verklebt sind; halt = Bruchfestigkeit (0,4 bröselt, 1,2 fällt in Brocken, 3 hält fast alles); schwach = Höhe in m, unter der kaum geklebt wird.
    kisten = feste Hindernisse (Ecke, Ecke), an denen Trümmer abprallen; voreingestellt sind die zwei parkenden Autos und die Laternen aus platte().
    trenn(o1, o2) → True: diese zwei Nachbarn werden nicht verklebt (z. B. Vorderwand gegen Decken, damit die Wand als Ganzes nach vorn fällt).
    stoesse = [((x, y, z), Kraft, t0, Dauer), …] kurze Druckwellen (Kraft um 2000, Vorzeichen −: Sog); hilfe(add) darf bewegte Hindernisse anlegen und gibt sie als Liste zurück.
    Ergebnis: Lagen [Bild, Stück, 7]"""
    from scipy.spatial import cKDTree
    S = bpy.context.scene; S.render.fps = fps; S.frame_start = 1; S.frame_end = bilder; bpy.ops.rigidbody.world_add(); W = S.rigidbody_world; W.substeps_per_frame = sub; W.solver_iterations = it; W.point_cache.frame_start = 1; W.point_cache.frame_end = bilder; W.collection = bpy.data.collections.new('koerper'); W.constraints = bpy.data.collections.new('kleber'); weg = []
    def add(o, typ, form='CONVEX_HULL'):
        if o.rigid_body is None: W.collection.objects.link(o)
        r = o.rigid_body; r.type = typ; r.collision_shape = form; r.friction = reib; r.restitution = feder; r.use_margin = True; r.collision_margin = .002; g = STOSS.get(o.get('g', ''), (0, 1, 2, 3, 4)); r.collision_collections = [True] * 20 if typ == 'PASSIVE' else [i in g for i in range(20)]; return r
    b = box('boden_phys', (300, 300, 2), (0, 0, -1), beton()); b.hide_render = True; add(b, 'PASSIVE', 'BOX'); weg.append(b); T0 = []
    for a_, b_ in kisten: b = box('kiste', [abs(q - p) for p, q in zip(a_, b_)], [(p + q) / 2 for p, q in zip(a_, b_)], beton()); b.hide_render = True; add(b, 'PASSIVE', 'BOX'); weg.append(b)
    for o in H.teile:
        r = add(o, 'ACTIVE'); r.mass = o['kg']; r.linear_damping = .03; r.angular_damping = .12; t = start(o, Vector(o['heim'])); T0.append(t); r.kinematic = True; r.keyframe_insert('kinematic', frame=1)
        if t is not None:
            r.kinematic = False; r.keyframe_insert('kinematic', frame=max(2, round(t * fps)))
            for fc in _kurven(o): [setattr(k, 'interpolation', 'CONSTANT') for k in fc.keyframe_points]
    if kleber:
        bpy.context.view_layer.update(); C = np.array([o['heim'][:] for o in H.teile]).reshape(-1, 3); Dm = np.array([list(o.dimensions) for o in H.teile]).reshape(-1, 3); G = [o['g'] for o in H.teile]; rg = random.Random(9); n = 0
        def kleb(i, j, kraft):
            e = bpy.data.objects.new('kleber', None); e.location = (C[i] + C[j]) / 2; W.constraints.objects.link(e); c = e.rigid_body_constraint; c.type = 'FIXED'; c.object1 = H.teile[i]; c.object2 = H.teile[j]; c.use_breaking = True; c.breaking_threshold = kraft; weg.append(e)
        ix = [i for i, g in enumerate(G) if g in TRAGEND]; A = cKDTree(C[ix]) if ix else None
        for a, b_ in (A.query_pairs(3.4) if A else ()):
            i, j = ix[a], ix[b_]
            if (T0[i] is None and T0[j] is None) or np.any(np.abs(C[i] - C[j]) > .5 * (Dm[i] + Dm[j]) + .03) or rg.random() > kleber * (.2 if min(C[i][2], C[j][2]) < schwach else 1): continue
            if trenn and trenn(H.teile[i], H.teile[j]): continue
            kleb(i, j, halt * min(H.teile[i]['kg'], H.teile[j]['kg']) * rg.uniform(.4, 1.8)); n += 1
        # Anbauteile (Rahmen, Schilder, Ziegel …) hängen locker am nächsten tragenden Stück oder Sparren
        sp = [i for i, g in enumerate(G) if g == 'sparren']; B = cKDTree(C[sp]) if sp else None; m = 0
        for i, g in enumerate(G):
            if T0[i] is None or g in TRAGEND or g in ('glas', 'moebel', 'kugel', 'frei'): continue
            bm_, ii = (B, sp) if g in ('ziegel', 'first') and B else (A, ix)
            if bm_ is None: continue
            for q in np.atleast_1d(bm_.query(C[i], min(2, len(ii)))[1]): kleb(i, ii[int(q)], .8 * H.teile[i]['kg'] * rg.uniform(.6, 2.)); m += 1
        print('Klebestellen', n, '+', m, 'Anbauteile', flush=True)
    for (p, k, t0, dau) in stoesse:
        bpy.ops.object.select_all(action='DESELECT'); bpy.ops.object.effector_add(type='FORCE', location=p); e = bpy.context.object; f = e.field; f.falloff_power = 1.; weg.append(e)
        for fr, v in ((1, 0), (max(2, t0 * fps - 1), 0), (t0 * fps, k), (t0 * fps + dau * fps, k), (t0 * fps + dau * fps + 1, 0)): f.strength = v; f.keyframe_insert('strength', frame=round(fr))
    if hilfe: weg += hilfe(add) or []
    REST = [o.name for o in weg if not o.name.startswith('kleber')]; t0 = time.time(); X = np.zeros((bilder, len(H.teile), 7), np.float32)
    for f in range(1, bilder + 1):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(H.teile): m = o.evaluated_get(dg).matrix_world; X[f - 1, i, :3] = m.translation; X[f - 1, i, 3:] = m.to_quaternion()
    print('Physik', len(H.teile), 'Stücke,', bilder, 'Bilder,', round(time.time() - t0, 1), 's', flush=True)
    # Ausreißer: Teile, die durch Überschneidungen davongeschossen sind, verschwinden ab dem Augenblick des Schusses; die Meldung nennt die Gruppe, damit man die Ursache beheben kann
    V = np.linalg.norm(np.diff(X[:, :, :3], axis=0), axis=2) * fps; hz = X[0, :, 2].max(); weit = np.linalg.norm(X[:, :, :2] - X[:1, :, :2], axis=2).max(0); schlimm = [i for i in range(X.shape[1]) if X[:, i, 2].max() > X[0, i, 2] + 3.5 or weit[i] > 16. or V[:, i].max() > 24.]
    for i in schlimm: f0 = int(np.argmax(V[:, i] > .45 * V[:, i].max())); X[f0:, i, 2] = -80.
    if schlimm: z = {}; [z.__setitem__(H.teile[i]['g'], z.get(H.teile[i]['g'], 0) + 1) for i in schlimm]; print('AUSREISSER ausgeblendet:', z, '| Heimatlage:', [tuple(round(v, 1) for v in H.teile[i]['heim']) for i in schlimm[:6]], flush=True)
    for o in H.teile: o.animation_data_clear()
    S.frame_set(1); [bpy.data.objects.remove(o) for o in weg if o.name.startswith('kleber')]; bpy.ops.rigidbody.world_remove(); [bpy.data.objects.remove(bpy.data.objects[n]) for n in REST if n in bpy.data.objects]; return X
def schieber(add, a, b, weg, t0, dauer, fps=50):
    """unsichtbare Platte (Ecken a, b), die sich in dauer Sekunden um weg = (x, y, z) verschiebt und dann verschwindet: drückt eine Wand gleichmäßig um. In PHYSIK: hilfe=lambda add: [schieber(add, …)]"""
    o = box('schieber', [abs(q - p) for p, q in zip(a, b)], [(p + q) / 2 for p, q in zip(a, b)], beton()); o.hide_render = True; r = add(o, 'PASSIVE', 'BOX'); r.kinematic = True; r.collision_collections = [i in (0, 3, 4) for i in range(20)]; p = Vector(o.location)
    for f, q in ((1, p + Vector((0, 0, -60))), (round(t0 * fps) - 1, p + Vector((0, 0, -60))), (round(t0 * fps), p), (round((t0 + dauer) * fps), p + Vector(weg)), (round((t0 + dauer) * fps) + 1, p + Vector((0, 0, -60)))): o.location = q; o.keyframe_insert('location', frame=f)
    for fc in _kurven(o): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    return o
def stellen(H, X, f):
    """Haus in die Lage von Bild f (auch zwischen zwei Bildern) bringen"""
    f = max(0., min(len(X) - 1., f)); i = min(int(f), len(X) - 2); q = f - i; A, B = X[i], X[i + 1]
    for k, o in enumerate(H.teile):
        o.rotation_mode = 'QUATERNION'; o.location = A[k, :3] * (1 - q) + B[k, :3] * q; b = B[k, 3:]; a = A[k, 3:]; b = b if a @ b >= 0 else -b; r = a * (1 - q) + b * q; o.rotation_quaternion = r / np.linalg.norm(r)

# ---------- Staub und Krümel: folgen allein aus den Lagen, jedes Bild einzeln berechenbar ----------
def staub_mat(c='#cdc0ab'):
    m = bpy.data.materials.new('staub'); nt, b = nodes(m); N, L = nt.nodes, nt.links; b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; tc = N.new('ShaderNodeTexCoord'); oi = N.new('ShaderNodeObjectInfo'); no = N.new('ShaderNodeTexNoise'); no.noise_dimensions = '4D'; no.inputs['Scale'].default_value = 1.6; no.inputs['Detail'].default_value = 7; no.inputs['Roughness'].default_value = .58
    L.new(tc.outputs['Object'], no.inputs['Vector']); L.new(rech(nt, 'MULTIPLY', oi.outputs['Random'], 40.), no.inputs['W']); le = N.new('ShaderNodeVectorMath'); le.operation = 'LENGTH'; L.new(tc.outputs['Object'], le.inputs[0]); a = rech(nt, 'MULTIPLY', _bereich(nt, le.outputs['Value'], .98, .05), _bereich(nt, no.outputs[0], .34, .70)); L.new(rech(nt, 'MULTIPLY', a, oi.outputs['Alpha']), b.inputs['Alpha']); return m
def _beginn(X): return np.argmax(np.linalg.norm(X[:, :, :3] - X[:1, :, :3], axis=2) > .03, axis=0)     # Bild, in dem ein Stück sich zu bewegen beginnt (0 = nie)
class Staub:
    def __init__(s, H, X, fps=50, anzahl=230, gr=1., kraft=.40, ton='#cdc0ab', seed=5):
        r = random.Random(seed); m = staub_mat(ton); me = bpy.data.meshes.new('puff'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); s.P = []; s.fps = fps; s.kraft = kraft; v = np.zeros(X.shape[:2]); v[1:] = np.linalg.norm(np.diff(X[:, :, :3], axis=0), axis=2) * fps; kg = np.array([o['kg'] for o in H.teile]); c0 = X[0, :, :3].mean(0)
        hit = [(f, i) for i in range(X.shape[1]) if kg[i] > 25 for f in range(2, len(X) - 1) if v[f, i] > 3.2 and v[f + 1, i] < .6 * v[f, i]]; r.shuffle(hit); on = _beginn(X); ris = [(int(on[i]), i) for i in range(X.shape[1]) if on[i] > 0 and H.teile[i]['g'] in ('wand', 'decke')]; r.shuffle(ris)
        for f, i in hit[:round(anzahl * .75)] + ris[:round(anzahl * .25)]:
            p = Vector(X[f, i, :3]); a = Vector((p[0] - c0[0], p[1] - c0[1], 0)); a = a.normalized() if a.length > .1 else Vector((0, -1, 0)); o = link(bpy.data.objects.new('puff', me)); o.visible_shadow = False; s.P.append((o, f, p, a * r.uniform(1.2, 4.2), gr * r.uniform(.8, 1.9), r.random() * TAU, r.uniform(1.2, 2.8)))
    def pose(s, f, cam):
        for o, f0, p, v, r, ro, dau in s.P:
            u = (f - f0) / s.fps; k = u / dau; o.hide_render = u < 0 or k >= 1
            if o.hide_render: continue
            q = 1 - math.exp(-1.9 * u); o.location = p + v * q + Vector((0, 0, .2 + 1.7 * q)); g = r * (.55 + 1.9 * q); o.scale = (g, g, g); o.color = (1, 1, 1, s.kraft * ss(0, .12, u) * (1 - ss(.25, 1, k))); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = cam.rotation_quaternion @ Euler((0, 0, ro + .25 * u)).to_quaternion()
class Kruemel:
    """tausende kleine Brocken auf Wurfbahnen, die am Boden liegen bleiben (ein einziges Netz)"""
    def __init__(s, H, X, n=9000, fps=50, seed=7, mats=None):
        r = np.random.default_rng(seed); on = _beginn(X); ix = np.array([i for i, o in enumerate(H.teile) if on[i] > 0 and o['g'] in TRAGEND] or [0]); w = np.array([H.teile[i]['kg'] for i in ix]) ** .5; k = r.choice(ix, n, p=w / w.sum()); t0 = on[k] + r.exponential(14, n); f = np.clip(t0.astype(int), 0, len(X) - 2); s.t0 = t0 / fps; bpy.context.view_layer.update(); dim = np.array([list(o.dimensions) for o in H.teile])[k]
        s.p = X[f, k, :3] + (r.random((n, 3)) - .5) * dim * .9; s.v = (X[f + 1, k, :3] - X[f, k, :3]) * fps * .6 + r.normal(size=(n, 3)) * (1.1, 1.1, .8) + (0, 0, .7); s.g = .012 + .055 * r.random(n) ** 3.2; s.rv = r.normal(size=(n, 3)) * 6
        q = np.array([(-1, -1, -1), (1, -1, -.7), (.9, 1, -1), (-1, .8, -.8), (-.8, -1, .9), (1, -.8, .7), (.7, .9, 1), (-1, 1, .8)], float); s.B = q[None] * r.uniform(.45, 1.1, (n, 8, 3)); F = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me = bpy.data.meshes.new('kruemel'); me.from_pydata(np.zeros((n * 8, 3)).tolist(), [], (F[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 4).tolist())
        for m in (mats or [farbe('#b9ad99', .95), farbe('#a35a42', .95), farbe('#8f897e', .95)]): me.materials.append(m)
        me.polygons.foreach_set('material_index', np.repeat(r.choice(len(me.materials), n), 6)); s.me = me; s.o = link(bpy.data.objects.new('kruemel', me))
    def pose(s, f, fps=50):
        t = f / fps - s.t0; an = t > 0; t = np.maximum(t, 0); vz = s.v[:, 2]; bod = s.g * .6; tb = (vz + np.sqrt(np.maximum(vz ** 2 + 2 * 9.81 * np.maximum(s.p[:, 2] - bod, 0), 0))) / 9.81; tb = np.maximum(tb, 1e-3); u = np.minimum(t, tb); rut = .35 * (1 - np.exp(-3.5 * np.maximum(t - tb, 0)))
        P = s.p + s.v * u[:, None]; P[:, 2] = np.maximum(s.p[:, 2] + vz * u - 4.905 * u * u, bod); P[:, :2] += s.v[:, :2] * rut[:, None]; a = s.rv * (u + rut)[:, None]; w = np.linalg.norm(a, axis=1) + 1e-9; E = np.broadcast_to((a / w[:, None])[:, None], s.B.shape); V = s.B * s.g[:, None, None]; c, si = np.cos(w)[:, None, None], np.sin(w)[:, None, None]
        V = V * c + np.cross(E, V) * si + E * (V * E).sum(2, keepdims=True) * (1 - c); V = V * an[:, None, None] + P[:, None]; s.me.vertices.foreach_set('co', V.astype(np.float32).ravel()); s.me.update()
__all__ = [n for n in globals() if not n.startswith('__')]
