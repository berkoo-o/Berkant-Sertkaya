# Januar, zweite Szene: verschneite Berliner Wohnstraße in der Winternacht. Bis t = 1,0 brennt alles, dann fällt der Strom Haus für Haus von hinten nach vorn aus (bis t = 3,2); es bleiben Mondlicht auf dem Schnee, Dunst und eine Kerze.
# Gebaut in echten Metern (X rechts, Y Tiefe, Z hoch), karte() staucht die Straße perspektivisch ins Fach (Geraden bleiben gerade). Mittelpunkt der Stauchung = Standort der Kamera 'nah', von dort sieht alles unverzerrt aus.
# Straßenkoordinaten: s = Weg entlang der Mittellinie, q = seitlich (rechts positiv). Hausfront örtlich: u entlang der Front, v nach vorn zur Straße, z hoch.
from rb import *
from netzbau import *
from mathutils.bvhtree import BVHTree
from scipy.ndimage import distance_transform_edt, map_coordinates
N_ = 'm01b_'
A_, B0, C0, KM = 1.35, 32., np.array((0., 0., .36)), np.array((.7, 0., 7.6))
def karte(P): R = np.asarray(P, float).reshape(-1, 3) - KM; l = A_ / (np.maximum(R[:, 1], 0.) + B0); R[:, 1] = np.maximum(R[:, 1], 0.); return C0 + R * l[:, None]
_LI = {}
def lin(h):
    if not isinstance(h, str): return np.asarray(h, float)
    if h not in _LI: _LI[h] = np.array(srgb(h)[:3])
    return _LI[h]
# ---------- Verlauf der Straße: vorn gerade, hinten Linksbogen, damit die rechte Zeile der Kamera ihre Fronten zeigt ----------
HB = 9.                                                                     # halbe Breite zwischen den Fronten
_S = np.arange(0, 260.1, .5); _PHI = math.radians(47) * (lambda u: u * u * (3 - 2 * u))(np.clip((_S - 40) / 95, 0, 1)); _X = np.concatenate([[0], np.cumsum(-np.sin(_PHI[:-1]) * .5)]); _Y = np.concatenate([[0], np.cumsum(np.cos(_PHI[:-1]) * .5)])
def ps(q, s): q, s = np.asarray(q, float), np.asarray(s, float); f = np.interp(s, _S, _PHI); return np.stack([np.interp(s, _S, _X) + q * np.cos(f), np.interp(s, _S, _Y) + q * np.sin(f)], -1)
def richt(s): return float(np.interp(s, _S, _PHI))

# ---------- Sammler: alles in Metern, Farbe je Ecke, Lage 'ort' für die Muster, Entfernung 'fern' für den Dunst ----------
_KE = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]); _KF = np.array(_BF)
class Sam:
    def __init__(s, name): s.name, s.M, s.V, s.C, s.O, s.U, s.L, s.G, s.I, s.W, s.n = name, [], [], [], [], [], [], [], [], [], 0; s.frei()
    def frei(s): s.o = np.zeros(3); s.R = np.eye(3); s.vers = 0.
    def setz(s, o, eu, n): s.o = np.array((o[0], o[1], o[2] if len(o) > 2 else 0.), float); s.R = np.stack([(*eu, 0.), (*n, 0.), (0, 0, 1.)]); return s
    def unter(s, u, v, w):
        """örtliches Unterfeld: Ursprung (u, v), um w gedreht (Erkerseiten); gibt die alte Lage zum Zurücksetzen"""
        alt = (s.o, s.R); c, q = math.cos(w), math.sin(w); s.o = s.o + u * s.R[0] + v * s.R[1]; s.R = np.stack([c * s.R[0] + q * s.R[1], -q * s.R[0] + c * s.R[1], s.R[2]]); return alt
    def roh(s, V, F, m, col='#ffffff', glatt=False, uv=None, ort=None):
        V = np.asarray(V, float).reshape(-1, 3); n = len(V); s.V.append(V @ s.R + s.o); c = lin(col); s.C.append(np.broadcast_to(c, (n, 3)) if c.ndim == 1 else c.reshape(-1, 3)); s.O.append(V + (s.vers, 0, 0) if ort is None else ort); s.U.append(np.zeros((n, 2)) if uv is None else np.asarray(uv, float).reshape(-1, 2))
        if m not in s.M: s.M.append(m)
        if isinstance(F, np.ndarray): s.L.append(F.ravel() + s.n); g = np.full(len(F), F.shape[1])
        else: s.L.append(np.array([i for f in F for i in f]) + s.n); g = np.array([len(f) for f in F])
        s.G.append(g); s.I.append(np.full(len(g), s.M.index(m))); s.W.append(np.full(len(g), glatt)); s.n += n; return s
    def q(s, P, m, col='#ffffff', uv=None, ort=None): P = np.asarray(P, float).reshape(-1, 4, 3); return s.roh(P.reshape(-1, 3), np.arange(len(P) * 4).reshape(-1, 4), m, col if isinstance(col, str) or np.ndim(col) == 1 else np.repeat(np.asarray(col), 4, 0), False, uv, ort)
    def k(s, B, m, col='#ffffff'):
        """Kästen (u0, u1, v0, v1, z0, z1), beliebig viele auf einmal"""
        B = np.asarray(B, float).reshape(-1, 6); lo, hi = B[:, None, ::2], B[:, None, 1::2]; V = lo + (hi - lo) * _KE[None]; P = V[:, _KF].reshape(-1, 4, 3); return s.q(P, m, col)
    def zyl(s, p, q, r, m, col, n=8, r2=None): t = Netz('x').zyl(p, q, r, 0, n, r2); return s.netz(t, m, col)
    def netz(s, t, m, col):
        k = 0
        for V, sm in zip(t.V, [None] * len(t.V)): pass
        return s.roh(np.concatenate(t.V), t.F, m, col, bool(np.mean(t.S) > .5))
    def wulst(s, u0, u1, v0, v1, z, h, r, m, nu=0, seg=5):
        """Schneeleiste mit runder Oberkante auf einem Sims, Höhe schwankt"""
        n = nu or max(1, int((u1 - u0) / .9)); U = np.linspace(u0, u1, n + 1); a = np.linspace(0, math.pi, seg + 1); hh = h * (.72 + .5 * r.random(n + 1)); hh[[0, -1]] *= .55
        V = np.stack([np.repeat(U, seg + 1), np.tile((v0 + v1) / 2 - np.cos(a) * (v1 - v0) / 2, n + 1), z + np.outer(hh, np.sin(a) ** .6).ravel()], 1); i = np.arange(n)[:, None] * (seg + 1) + np.arange(seg)[None]; i = i.ravel(); return s.roh(V, np.stack([i, i + 1, i + seg + 2, i + seg + 1], 1), m, '#ffffff', True)
    def wand(s, u0, u1, z0, z1, L, m, col, v=0., tiefe=.115):
        """Wand mit echten Öffnungen L = [(u0, u1, z0, z1)], dazu Laibungen"""
        X = np.array(sorted({u0, u1, *[x for l in L for x in l[:2]]})); Z = np.array(sorted({z0, z1, *[x for l in L for x in l[2:4]]})); a, c = [g.ravel() for g in np.meshgrid(X[:-1], Z[:-1])]; b, d = [g.ravel() for g in np.meshgrid(X[1:], Z[1:])]; k = np.ones(len(a), bool)
        for l in L: k &= ~((a > l[0] - 1e-6) & (b < l[1] + 1e-6) & (c > l[2] - 1e-6) & (d < l[3] + 1e-6))
        a, b, c, d = a[k], b[k], c[k], d[k]; e = np.full_like(a, v); P = [np.stack([np.stack([a, e, c], 1), np.stack([b, e, c], 1), np.stack([b, e, d], 1), np.stack([a, e, d], 1)], 1)]; w = v - tiefe
        for l in L: x, y, p, q = l[:4]; P.append(np.array([[(x, v, p), (x, w, p), (x, w, q), (x, v, q)], [(y, v, p), (y, w, p), (y, w, q), (y, v, q)], [(x, v, q), (y, v, q), (y, w, q), (x, w, q)], [(x, v, p), (y, v, p), (y, w, p), (x, w, p)]], float))
        return s.q(np.concatenate(P), m, col)
    def fertig(s, mini, x=.4965):
        W_ = np.concatenate(s.V); P = karte(W_); P[:, 0] = np.clip(P[:, 0], -x, x); P[:, 1] = np.minimum(P[:, 1], 1.185); me = bpy.data.meshes.new(s.name); n = len(P); L = np.concatenate(s.L).astype(np.int32); G = np.concatenate(s.G).astype(np.int32)
        me.vertices.add(n); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); me.polygons.add(len(G)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(G)[:-1]]).astype(np.int32)); [me.materials.append(m) for m in s.M]
        me.polygons.foreach_set('material_index', np.concatenate(s.I).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.concatenate(s.W)); C = np.concatenate([np.concatenate(s.C), np.ones((n, 1))], 1).astype(np.float32)
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.ravel()); a = me.attributes.new('ort', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate(s.O).astype(np.float32).ravel()); a = me.attributes.new('fern', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.linalg.norm(W_ - KM, axis=1).astype(np.float32))
        u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.concatenate(s.U)[L].astype(np.float32).ravel()); me.update(); me.validate(); return mini.an(link(bpy.data.objects.new(s.name, me)))

# ---------- Shader ----------
def _r(nt, op, a, b=None, c=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def _att(nt, name): a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = name; return a
def _ort(nt, sc=(1, 1, 1)): m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = sc; nt.links.new(_att(nt, 'ort').outputs['Vector'], m.inputs[0]); return m.outputs[0]
def _hoch(nt): t = nt.nodes.new('ShaderNodeTexCoord'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(t.outputs['Normal'], x.inputs[0]); return x.outputs[2]
def _uv(nt): u = nt.nodes.new('ShaderNodeUVMap'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(u.outputs[0], x.inputs[0]); return x.outputs
class Stoffe:
    """alle Oberflächen; jede bekommt am Ende den Dunst (nur für die Kamera sichtbar, Stärke nach Entfernung 'fern')"""
    def __init__(s, m):
        s.m = m; g = bpy.data.node_groups.new(N_ + 'dunst', 'ShaderNodeTree'); g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); N, L = g.nodes, g.links; gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
        f = _r(g, 'SUBTRACT', 1., _r(g, 'EXPONENT', _r(g, 'DIVIDE', _r(g, 'MAXIMUM', _r(g, 'SUBTRACT', _att(g, 'fern').outputs['Fac'], 14.), 0.), -150.))); lp = N.new('ShaderNodeLightPath'); f = _r(g, 'MULTIPLY', f, lp.outputs['Is Camera Ray'])
        s.kalt, s.warm = N.new('ShaderNodeEmission'), N.new('ShaderNodeEmission'); s.kalt.inputs[0].default_value = srgb('#4a78b8'); s.warm.inputs[0].default_value = srgb('#ff9d55'); s.kalt.inputs[1].default_value = .17; s.warm.inputs[1].default_value = .10
        ad = N.new('ShaderNodeAddShader'); L.new(s.kalt.outputs[0], ad.inputs[0]); L.new(s.warm.outputs[0], ad.inputs[1]); mx = N.new('ShaderNodeMixShader'); L.new(f, mx.inputs[0]); L.new(gi.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], go.inputs[0]); s.g = g
        s.wand = s.neu('wand', s._wand); s.dach = s.neu('dach', s._dach); s.schnee = s.neu('schnee', s._schnee); s.eisen = s.neu('eisen', lambda nt, b: s._glatt(nt, b, .42, .55, True)); s.lack = s.neu('lack', lambda nt, b: s._glatt(nt, b, .28, 0., True, 1.)); s.glas = s.neu('glas', lambda nt, b: s._glatt(nt, b, .06, 0., False, 1.)); s.matt = s.neu('matt', lambda nt, b: s._glatt(nt, b, .8, 0., False)); s.rinde = s.neu('rinde', s._rinde); s.brand = s.neu('brand', s._brand)
    def anmelden(s, k): g = [k, k.default_value]; s.m._glut.append(g); s.m.vals.append((k, 'default_value')); return g
    def neu(s, name, f, licht=False):
        m = bpy.data.materials.new(N_ + name); nt, b = nodes(m); f(nt, b); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); k = nt.nodes.new('ShaderNodeGroup'); k.node_tree = s.g; nt.links.new(o.inputs[0].links[0].from_socket, k.inputs[0]); nt.links.new(k.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'AUTO' if licht else 'NONE'; return m
    def _oben(s, nt, b, col, rau, a=.42, z=.72, sc=2.2):
        """Schnee auf allem, was nach oben zeigt"""
        h = _r(nt, 'ADD', _hoch(nt), _r(nt, 'MULTIPLY', _r(nt, 'SUBTRACT', _rau(nt, _ort(nt), sc, 4, .25, .75), .5), .42)); f = _bereich(nt, h, a, z); nt.links.new(_misch(nt, f, col, '#dfe8f4'), b.inputs['Base Color']); nt.links.new(_r(nt, 'ADD', _r(nt, 'MULTIPLY', f, .75 - rau), rau), b.inputs['Roughness']); return f
    def _wand(s, nt, b):
        o = _ort(nt); k = _att(nt, 'Col').outputs['Color']; k = _mal(nt, k, _rau(nt, o, .55, 5, .28, .74, .72, 1.12)); k = _mal(nt, k, _rau(nt, _ort(nt, (3.2, 3.2, .22)), 1., 4, .42, .78, 1.03, .66)); s._oben(nt, b, k, .86); b.inputs['Specular IOR Level'].default_value = .3; nt.links.new(_bump(nt, _rau(nt, o, 14, 5, .3, .7), .25, .0012), b.inputs['Normal'])
    def _brand(s, nt, b):
        """alte Brandmauer: dunkler, fleckiger Putz mit Wasserläufen, wo er abgefallen ist, liegt Ziegel frei"""
        o = _ort(nt); x = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(o, x.inputs[0]); c = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(x.outputs[0], c.inputs[0]); nt.links.new(x.outputs[2], c.inputs[1])
        t = nt.nodes.new('ShaderNodeTexBrick'); t.offset = .5; [setattr(t.inputs[n], 'default_value', v) for n, v in (('Scale', 1.), ('Brick Width', .46), ('Row Height', .165), ('Mortar Size', .016), ('Mortar Smooth', .3), ('Color1', srgb('#45332d')), ('Color2', srgb('#5a453c')), ('Mortar', srgb('#37322f')))]; nt.links.new(c.outputs[0], t.inputs['Vector'])
        f = _bereich(nt, _rau(nt, o, .34, 7, .2, .8), .47, .53); k = _misch(nt, f, _misch(nt, _rau(nt, o, .9, 5, .3, .7), '#45413e', '#5f5953'), t.outputs['Color']); k = _mal(nt, k, _rau(nt, _ort(nt, (2.4, 2.4, .16)), 1., 5, .36, .76, 1.12, .55)); k = _mal(nt, k, _rau(nt, o, .22, 3, .3, .7, .78, 1.15))
        s._oben(nt, b, k, .9); b.inputs['Specular IOR Level'].default_value = .2; nt.links.new(_bump(nt, _r(nt, 'ADD', _r(nt, 'MULTIPLY', f, -.8), _r(nt, 'MULTIPLY', _r(nt, 'MULTIPLY', t.outputs['Fac'], f), -.5)), .5, .0010, _bump(nt, _rau(nt, o, 14, 5, .3, .7), .25, .0010)), b.inputs['Normal'])
    def _dach(s, nt, b):
        t = nt.nodes.new('ShaderNodeTexBrick'); t.offset = .5; [setattr(t.inputs[n], 'default_value', v) for n, v in (('Scale', 1.), ('Brick Width', .30), ('Row Height', .22), ('Mortar Size', .018), ('Mortar Smooth', .3), ('Color1', (.75, .75, .75, 1)), ('Color2', (1.15, 1.15, 1.15, 1)), ('Mortar', (.3, .3, .3, 1)))]; nt.links.new(_uvv(nt), t.inputs['Vector'])
        v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; nt.links.new(_att(nt, 'Col').outputs['Color'], v.inputs[0]); nt.links.new(t.outputs['Color'], v.inputs[1]); u = _uv(nt)
        # Schneefelder: unten an der Traufe geschlossen, nach oben ausgedünnt
        f = _bereich(nt, _r(nt, 'ADD', _rau(nt, _ort(nt, (1, 1, .55)), .75, 6, .2, .8), _bereich(nt, u[1], 3.0, .0, -.10, .42)), .52, .70); f = _r(nt, 'MAXIMUM', f, _bereich(nt, _hoch(nt), .55, .75)); nt.links.new(_misch(nt, f, v.outputs[0], '#dfe8f4'), b.inputs['Base Color']); nt.links.new(_r(nt, 'ADD', _r(nt, 'MULTIPLY', f, .34), .42), b.inputs['Roughness'])
        nt.links.new(_bump(nt, _r(nt, 'ADD', _r(nt, 'MULTIPLY', f, 2.), _r(nt, 'MULTIPLY', _r(nt, 'SUBTRACT', 1., t.outputs['Fac']), .5)), .7, .0012), b.inputs['Normal'])
    def _schnee(s, nt, b):
        o = _ort(nt); nt.links.new(_mal(nt, _misch(nt, _rau(nt, o, .8, 4, .3, .7), '#d5e0ee', '#eaf0f8'), _rau(nt, o, 9, 3, .3, .7, .94, 1.03)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .72; b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Sheen Weight'].default_value = .25; nt.links.new(_bump(nt, _rau(nt, o, 7, 6, .2, .8), .5, .0016), b.inputs['Normal'])
    def _glatt(s, nt, b, rau, metall, oben, lack=0.):
        k = _att(nt, 'Col').outputs['Color']; b.inputs['Metallic'].default_value = metall; b.inputs['Coat Weight'].default_value = lack; b.inputs['Coat Roughness'].default_value = .05
        if oben: s._oben(nt, b, k, rau, .60, .85, 5.)
        else: nt.links.new(k, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rau
    def _rinde(s, nt, b): s._oben(nt, b, _mal(nt, _misch(nt, .5, '#3a3129', '#4a4036'), _rau(nt, _ort(nt, (6, 6, 1.5)), 2., 4, .3, .7, .55, 1.2)), .9, .30, .62, 6.); b.inputs['Specular IOR Level'].default_value = .2
    def fenster(s, name, bild, st):
        """Scheiben eines Hauses: dunkles, spiegelndes Glas, dahinter das Zimmerbild als Licht. Gibt (Material, Stellglied) zurück"""
        def f(nt, b):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bild; v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; nt.links.new(t.outputs[0], v.inputs[0]); nt.links.new(_att(nt, 'Col').outputs['Color'], v.inputs[1]); nt.links.new(v.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = st; nt.links.new(_mal(nt, t.outputs[0], _wert(nt, .16)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .07; b.inputs['Specular IOR Level'].default_value = .55
        m = s.neu(name, f, True); return m, s.anmelden(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'])
    def leuchte(s, name, farbe, st):
        def f(nt, b): b.inputs['Base Color'].default_value = srgb('#20242a'); b.inputs['Roughness'].default_value = .2; b.inputs['Emission Color'].default_value = srgb(farbe); b.inputs['Emission Strength'].default_value = st
        m = s.neu(name, f, True); return m, s.anmelden(next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'])
    def zusatz(s, name, farbe, st, bau_):
        """durchsichtiger Leuchtstoff (Lichthof, Nebel, Flocken), Verlauf aus bau_(nt)"""
        m = bpy.data.materials.new(N_ + name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); a = N.new('ShaderNodeAddShader')
        L.new(_mal(nt, _rgb(nt, farbe), bau_(nt)), e.inputs['Color']); e.inputs['Strength'].default_value = st; L.new(t.outputs[0], a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(a.outputs[0], o.inputs['Surface']); m.cycles.emission_sampling = 'NONE'; return m, s.anmelden(e.inputs['Strength'])
def _rgb(nt, h): r = nt.nodes.new('ShaderNodeRGB'); r.outputs[0].default_value = srgb(h); return r.outputs[0]
def _wert(nt, x): v = nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = x; return v.outputs[0]
def _uvv(nt): return nt.nodes.new('ShaderNodeUVMap').outputs[0]
def himmel(name):
    """Winternacht: Verlauf, dünne mondbeschienene Wolken, Sterne; zweite Quelle = Lichtglocke der Stadt über den Dächern (geht mit aus)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], x.inputs[0]); c = N.new('ShaderNodeValToRGB'); c.color_ramp.interpolation = 'EASE'; e = c.color_ramp.elements; F = [(.30, '#5f87b8'), (.48, '#33557f'), (.70, '#1b3357'), (1., '#0c1a33')]
    while len(e) < len(F): e.new(.5)
    for i, (p, f) in enumerate(F): e[i].position = p; e[i].color = srgb(f)
    L.new(_r(nt, 'DIVIDE', x.outputs[2], H), c.inputs[0]); k = c.outputs[0]; d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0, 1); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], d.inputs[0]); d.inputs[1].default_value = (-.30, 0, 1.12); gl = _bereich(nt, d.outputs['Value'], .75, .0, 0., 1.)
    w = _r(nt, 'MULTIPLY', _rau(nt, _map(nt, (1.6, 1.6, 5.5), (.3, 0, .2), rot=(0, .12, 0)), 1.7, 9, .42, .76, 0., .75, .28), _r(nt, 'ADD', _r(nt, 'MULTIPLY', gl, .8), .22)); k = _misch(nt, w, k, '#8fb0d8'); k = _misch(nt, _r(nt, 'MULTIPLY', _r(nt, 'POWER', gl, 2.), .35), k, '#7fa6d6')
    v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 34; L.new(tc.outputs['Object'], v.inputs['Vector']); st = _r(nt, 'MULTIPLY', _bereich(nt, v.outputs['Distance'], .045, .0), _r(nt, 'MULTIPLY', _bereich(nt, _r(nt, 'POWER', _r(nt, 'FRACT', _r(nt, 'MULTIPLY', v.outputs['Color'], 7.3)), 3.), .2, 1.), _r(nt, 'SUBTRACT', 1., w))); k = _misch(nt, _r(nt, 'MULTIPLY', st, .8), k, '#e8f0ff')
    a = N.new('ShaderNodeEmission'); L.new(k, a.inputs[0]); a.inputs[1].default_value = .42; b = N.new('ShaderNodeEmission'); L.new(_mal(nt, _rgb(nt, '#ff9a5a'), _bereich(nt, x.outputs[2], .82, .36, 0., 1.)), b.inputs[0]); b.inputs[1].default_value = .16; ad = N.new('ShaderNodeAddShader'); L.new(a.outputs[0], ad.inputs[0]); L.new(b.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m, a.inputs[1], b.inputs[1]

# ---------- Zimmer hinter den Fenstern: 5 × 3 Bilder in einer Tafel ----------
ZW, ZH, ZN = 204, 341, 15
def zimmertafel():
    from PIL import ImageDraw as ID
    T_ = Image.new('RGB', (1024, 1024), (0, 0, 0)); r = np.random.default_rng(5); q = 2; w, h = ZW * q, ZH * q
    def grund(o, u, hell=(.5, .30), rad=.7):
        y, x = np.mgrid[0:h, 0:w]; d = np.hypot((x / w - hell[0]), (y / h - hell[1]) * 1.5); g = np.clip(1.12 - d / rad * .55, .30, 1.1)[..., None]; k = (np.array(hexrgb(o)) * (1 - y / h)[..., None] + np.array(hexrgb(u)) * (y / h)[..., None]) * g; return Image.fromarray(np.clip(k, 0, 255).astype(np.uint8))
    def vorhang(im, x0, x1, c, falten=9, durch=.55):
        a = np.asarray(im).astype(float); x = np.arange(int(x0), int(x1)); f = .62 + .38 * np.sin(np.linspace(0, falten * TAU, len(x)) + np.sin(np.linspace(0, 9, len(x)))) ** 2; b = a[:, x]; a[:, x] = b * (1 - durch) * .8 + np.array(hexrgb(c)) * f[None, :, None] * durch * (b.mean(2, keepdims=True) / 190 * .6 + .4); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    def lampe(im, x, y, b, schirm='#fff6e0', kabel=True):
        g = Image.new('L', im.size, 0); ID.Draw(g).ellipse([x - b * 2.6, y - b * 2.2, x + b * 2.6, y + b * 2.2], fill=150); g = g.filter(ImageFilter.GaussianBlur(b)); im = Image.composite(Image.new('RGB', im.size, (255, 238, 205)), im, g); d = ID.Draw(im)
        if kabel: d.line([x, 0, x, y], fill=(96, 70, 44), width=4)
        d.polygon([(x - b * .45, y - b * .5), (x + b * .45, y - b * .5), (x + b, y + b * .45), (x - b, y + b * .45)], fill=schirm); return im
    def regal(im, x0, x1, y0, y1, n=5):
        d = ID.Draw(im); d.rectangle([x0, y0, x1, y1], fill=(88, 56, 34)); zh = (y1 - y0) / n
        for i in range(n):
            x = x0 + 6
            while x < x1 - 14: b = int(r.integers(7, 17)); hh = zh * r.uniform(.55, .85); c = [(150, 62, 44), (190, 150, 96), (74, 92, 104), (214, 190, 150), (110, 120, 78), (60, 48, 44)][int(r.integers(6))]; d.rectangle([x, y0 + (i + 1) * zh - 6 - hh, x + b - 2, y0 + (i + 1) * zh - 6], fill=c); x += b
            d.rectangle([x0, y0 + (i + 1) * zh - 6, x1, y0 + (i + 1) * zh], fill=(120, 78, 46))
        return im
    def pflanzen(im, y, n=3):
        d = ID.Draw(im)
        for i in range(n):
            x = w * (i + .5 + r.uniform(-.2, .2)) / n; b = r.uniform(26, 40); d.polygon([(x - b * .7, y - b * 1.1), (x + b * .7, y - b * 1.1), (x + b * .5, y), (x - b * .5, y)], fill=(70, 40, 28))
            for j in range(13): a = -math.pi / 2 + r.uniform(-1.15, 1.15); L_ = r.uniform(60, 150); ex, ey = x + math.cos(a) * L_, y - b + math.sin(a) * L_; mx, my = (x + ex) / 2 + 9 * math.sin(j), (y - b + ey) / 2 - 10; k = r.uniform(5, 11); d.polygon([(x, y - b), (mx - k, my + k * .4), (ex, ey), (mx + k, my - k * .4)], fill=(38, int(r.integers(46, 74)), 30))
        return im
    Z = []
    im = lampe(grund('#f0c890', '#b87c46'), w * .52, h * .30, 44); d = ID.Draw(im); d.rectangle([w * .1, h * .74, w * .9, h], fill=(112, 72, 44)); Z.append(im)
    Z.append(vorhang(grund('#ffdca8', '#e2a868', (.5, .45), .9), 0, w, '#ffd9a0', 11, .8))
    im = lampe(grund('#eec08a', '#a8703e', (.6, .4)), w * .62, h * .40, 38); d = ID.Draw(im); d.rectangle([w * .30, h * .30, w * .46, h * .46], fill=(120, 84, 58), outline=(70, 44, 26), width=5); Z.append(vorhang(vorhang(im, 0, w * .26, '#e8b478', 4, .85), w * .78, w, '#e8b478', 3, .85))
    Z.append(pflanzen(grund('#f6d09a', '#c48a50', (.45, .35), .8), h * .97))
    Z.append(lampe(regal(grund('#eac694', '#9a6a3e'), w * .06, w * .62, h * .16, h * .92, 6), w * .80, h * .34, 34))
    im = lampe(grund('#f8e2b8', '#d8ae78', (.5, .3), .9), w * .38, h * .26, 34); d = ID.Draw(im); d.rectangle([w * .52, h * .16, w, h * .42], fill=(206, 176, 134)); [d.line([w * (.52 + .16 * i), h * .16, w * (.52 + .16 * i), h * .42], fill=(140, 108, 74), width=4) for i in range(4)]; d.rectangle([0, h * .70, w, h], fill=(170, 128, 86)); Z.append(im)
    im = grund('#f4cd94', '#b87e48'); d = ID.Draw(im); [d.rectangle([0, y, w, y + 12], fill=(232, 206, 160)) or d.rectangle([0, y + 12, w, y + 15], fill=(120, 82, 50)) for y in range(0, int(h * .62), 17)]; Z.append(im)
    im = lampe(grund('#d99a5a', '#6a3f24', (.30, .52), .55), w * .30, h * .55, 50, kabel=False); d = ID.Draw(im); d.line([w * .30, h * .60, w * .30, h], fill=(60, 38, 24), width=7); Z.append(vorhang(im, w * .72, w, '#c88a50', 4, .8))
    im = grund('#b87840', '#5a341e', (.5, .8), .55); d = ID.Draw(im); d.arc([w * .10, h * .66, w * .90, h * 1.12], 180, 360, fill=(54, 32, 20), width=16); d.rectangle([w * .06, h * .90, w * .94, h * .96], fill=(48, 28, 18))   # Lichterbogen
    for i in range(7): a = math.pi * (1 + i / 6); x, y = w / 2 + math.cos(a) * w * .385, h * .89 + math.sin(a) * h * .225; d.line([x, y, x, y - 22], fill=(240, 220, 180), width=7); d.ellipse([x - 9, y - 44, x + 9, y - 18], fill=(255, 246, 214))
    Z.append(im)
    im = grund('#d2935a', '#7a4a2a', (.5, .4), .6); d = ID.Draw(im); P = [(w / 2 + math.cos(TAU * i / 16 - math.pi / 2) * (78 if i % 2 == 0 else 34), h * .42 + math.sin(TAU * i / 16 - math.pi / 2) * (78 if i % 2 == 0 else 34)) for i in range(16)]; d.line([w / 2, 0, w / 2, h * .34], fill=(60, 40, 26), width=4); d.polygon(P, fill=(255, 226, 150)); [d.line([w / 2, h * .42, *p], fill=(236, 170, 84), width=3) for p in P[::2]]; Z.append(im)
    im = grund('#ffe6bc', '#d8a468', (.5, .2), 1.); d = ID.Draw(im); d.rectangle([w * .56, h * .30, w * .88, h], fill=(150, 100, 60)); d.rectangle([w * .60, h * .33, w * .84, h], fill=(222, 160, 96)); Z.append(im)
    Z.append(vorhang(lampe(grund('#f2c88c', '#ae7440'), w * .3, h * .34, 40), w * .48, w, '#f0c48a', 7, .8))
    Z.append(vorhang(vorhang(grund('#ffe0b0', '#d49a5c', (.5, .4), .9), 0, w * .47, '#ffdca6', 6, .7), w * .53, w, '#ffdca6', 6, .7))
    im = grund('#c88a50', '#5c3820', (.7, .3), .6); Z.append(pflanzen(lampe(im, w * .70, h * .28, 30), h * .97, 2))
    im = grund('#dfe6e6', '#a8b0ac', (.5, .2), .9); d = ID.Draw(im); [d.line([0, h * (.30 + .1 * i), w, h * (.10 + .1 * i)], fill=(120, 126, 124), width=6) for i in range(9)]; Z.append(im)   # Treppenhaus
    for i, im in enumerate(Z): T_.paste(im.resize((ZW, ZH), Image.LANCZOS), ((i % 5) * ZW, (i // 5) * ZH))
    return img_to_blender(np.asarray(T_).astype(np.float32) / 255, N_ + 'zimmer')
def zuv(i, spiegel=False):
    """UV-Ecken (links unten, rechts unten, rechts oben, links oben) eines Zimmerbilds"""
    x0, y0 = (i % 5) * ZW + 2, (i // 5) * ZH + 2; x1, y1 = x0 + ZW - 4, y0 + ZH - 4; a, b, c, d = x0 / 1024, x1 / 1024, 1 - y1 / 1024, 1 - y0 / 1024
    if spiegel: a, b = b, a
    return [(a, c), (b, c), (b, d), (a, d)]
WARM = ['#ffb565', '#ffc27c', '#ffa552', '#ffd29c', '#ffba70', '#ffe0b8', '#ff9c4a']

# ---------- Häuser ----------
STUCK = '#cfc8ba'; RAHMEN = '#d6d2c6'; EISEN = '#15171a'
class Haus:
    """eine Hausfront samt Dach im örtlichen Feld des Sammlers S (Ursprung = Hausecke vorn, u entlang der Front)"""
    def __init__(h, S, T_, r, b, farbe, glas, an=.90, stuck=None, fein=True): h.S, h.T, h.r, h.b, h.f, h.g, h.an, h.st, h.fein = S, T_, r, b, farbe, glas, an, stuck or misch_(farbe, STUCK, .55), fein; h.kerze = None; h.kamin = []
    def scheibe(h, u0, u1, z0, z1, v, hoehe=None, bild=None, hell=None):
        r = h.r; an = r.random() < h.an if hell is None else hell > 0; i = int(r.integers(ZN)) if bild is None else bild
        if i == 14 and r.random() < .6: i = int(r.integers(14))
        c = lin(WARM[int(r.integers(len(WARM)))]) * (hell or min(2.0, .95 * math.exp(r.normal() * .40))) if an else lin('#ffd9a8') * .012
        if i == 14: c = lin('#ffe9cc') * .7
        h.S.q([[(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1)]], h.g, np.array([c]), zuv(i, r.random() < .5))
    def fenster(h, u, z, b, hh, sturz=.64, v=0., tiefe=.115, bild=None, hell=None, teile=2):
        """Scheibe und weißer Rahmen mit Kämpfer in einer Öffnung"""
        S, T = h.S, h.T; w = v - tiefe; h.scheibe(u - b / 2, u + b / 2, z, z + hh, w + .004, bild=bild, hell=hell); f, d = .065, .05; B = [(u - b / 2, u - b / 2 + f, w, w + d, z, z + hh), (u + b / 2 - f, u + b / 2, w, w + d, z, z + hh), (u - b / 2, u + b / 2, w, w + d, z, z + f), (u - b / 2, u + b / 2, w, w + d, z + hh - f, z + hh)]
        for i in range(1, teile): x = u - b / 2 + b * i / teile; B.append((x - .04, x + .04, w, w + d + .015, z, z + hh))
        if sturz: B.append((u - b / 2, u + b / 2, w, w + d + .03, z + hh * sturz - .045, z + hh * sturz + .045))
        S.k(B, T.wand, RAHMEN)
    def fassung(h, u, z, b, hh, art, v=0.):
        """Sohlbank mit Schnee, Faschen und Verdachung"""
        S, T, st = h.S, h.T, h.st; B = [(u - b / 2 - .17, u - b / 2, v, v + .055, z, z + hh + .17), (u + b / 2, u + b / 2 + .17, v, v + .055, z, z + hh + .17), (u - b / 2, u + b / 2, v, v + .055, z + hh, z + hh + .17), (u - b / 2 - .24, u + b / 2 + .24, v, v + .17, z - .13, z - .02)]; o = z + hh + .17
        if art >= 1: B += [(u - b / 2 - .26, u + b / 2 + .26, v, v + .20, o + .13, o + .23), (u - b / 2 - .20, u + b / 2 + .20, v, v + .11, o + .05, o + .13)]
        if art >= 2: B += [(u + q * (b / 2 + .10) - .06, u + q * (b / 2 + .10) + .06, v, v + .15, o - .30, o + .05) for q in (-1, 1)]
        S.k(B, T.wand, st); l = b / 2 + .28
        if art == 3:                                                                                   # Dreiecksgiebel
            for a, m_ in ((0, st),): S.roh([(u - l, v, o + .23), (u + l, v, o + .23), (u, v, o + .56), (u - l, v + .13, o + .23), (u + l, v + .13, o + .23), (u, v + .13, o + .56)], [(3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4)], T.wand, m_)
            for q in (-1, 1): S.roh([(u + q * l, v, o + .23), (u + q * l, v + .22, o + .23), (u, v + .22, o + .56), (u, v, o + .56), (u + q * l, v, o + .31), (u + q * l, v + .22, o + .31), (u, v + .22, o + .65), (u, v, o + .65)], [(0, 1, 2, 3), (4, 5, 6, 7), (1, 2, 6, 5), (0, 1, 5, 4)], T.wand, st)
        elif art >= 1 and h.fein: S.wulst(u - l + .03, u + l - .03, v + .01, v + .19, o + .228, .085, h.r, T.schnee, 2, 4)
        if h.fein: S.wulst(u - b / 2 - .22, u + b / 2 + .22, v + .01, v + .165, z - .022, .09, h.r, T.schnee, 3, 4)
    def gelaender(h, u0, u1, v0, v1, z, hoch=.95):
        S, T = h.S, h.T; B = []
        for x0, y0, x1, y1 in ((u0, v1, u1, v1), (u0, v0, u0, v1), (u1, v0, u1, v1)):
            l = abs(x1 - x0) + abs(y1 - y0); n = max(2, int(l / (.135 if h.fein else .24))); k = np.linspace(0, 1, n + 1); X, Y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k; B += [(x - .010, x + .010, y - .010, y + .010, z, z + hoch) for x, y in zip(X, Y)]; e = .022
            B += [(min(x0, x1) - e, max(x0, x1) + e, min(y0, y1) - e, max(y0, y1) + e, z + a, z + a + .045) for a in (hoch - .03, .10, .74 * hoch)]
        S.k(B, T.eisen, EISEN); S.wulst(u0, u1, v1 - .035, v1 + .035, z + hoch + .012, .06, h.r, T.schnee, 0, 4)
    def balkon(h, u, z, b=2.0, d=1.05):
        S, T = h.S, h.T; S.k([(u - b / 2, u + b / 2, 0, d, z - .16, z), (u - b / 2 + .2, u - b / 2 + .38, 0, d * .8, z - .42, z - .16), (u + b / 2 - .38, u + b / 2 - .2, 0, d * .8, z - .42, z - .16)], T.wand, h.st); h.gelaender(u - b / 2 + .04, u + b / 2 - .04, .02, d - .05, z)
        n = 6; S.wulst(u - b / 2 + .08, u + b / 2 - .08, .05, d - .10, z, .12, h.r, T.schnee, 5, 5)
    def altbau(h, stock=4, erker=None, balkone=(), laden=(), tuer=None, dach='mansarde', kerze=False, giebel=True):
        S, T, r, b = h.S, h.T, h.r, h.b; eg = 4.5; hs = [3.95, 3.8, 3.5, 3.15][:stock]; Z = [eg]; [Z.append(Z[-1] + x) for x in hs]; H_ = Z[-1] + .45; ew = 2.05; pitch = 2.45
        seg = [(0., b)] if erker is None else [(0., erker - ew), (erker + ew, b)]; ax = []
        for a, e in seg:
            n = max(0, round((e - a) / pitch)); ax += [a + (e - a) * (i + .5) / n for i in range(n)]
        alle = sorted(ax + ([erker] if erker else [])); bf = 1.16; tu = alle[tuer if tuer is not None else len(alle) // 2]
        # Erdgeschoss mit Bossen
        L = []
        for i, u in enumerate(alle):
            if u == tu: L.append((u - .85, u + .85, .02, 3.45)); S.k([(u - .85, u + .85, -.30, -.24, .02, 2.62), (u - .85, u + .85, -.30, -.14, 2.62, 2.76), (u - .03, u + .03, -.25, -.21, .02, 2.62)], T.wand, '#4a3526'); S.k([(u + q * .43 - .28, u + q * .43 + .28, -.245, -.225, z0, z1) for q in (-1, 1) for z0, z1 in ((.25, 1.05), (1.25, 2.45))], T.wand, '#5d4431'); h.scheibe(u - .85, u + .85, 2.76, 3.45, -.25, bild=10, hell=1.); continue
            if i in laden: L.append((u - .98, u + .98, .55, 3.45)); h.fenster(u, .55, 1.96, 2.90, .80, bild=int(r.choice([0, 4, 5, 10])), hell=1.25, teile=2)
            else: L.append((u - .60, u + .60, 1.25, 3.35)); h.fenster(u, 1.25, 1.20, 2.10)
        S.wand(0, b, 0, eg, L, T.wand, h.f, tiefe=.30); S.k([(0, b, 0, .09, 0, .52)], T.wand, misch_(h.f, '#6c675f', .7)) if not laden else None; B = []
        for z in np.arange(.56, eg - .55, .43):
            X = [0.] + [x for l in sorted(L) if l[2] < z + .37 and l[3] > z for x in l[:2]] + [b]; B += [(X[i] + (.0 if i else 0), X[i + 1], 0, .055, z, z + .37) for i in range(0, len(X), 2) if X[i + 1] - X[i] > .05]
        S.k(B, T.wand, misch_(h.f, h.st, .35)); S.k([(0, b, 0, .30, eg - .20, eg), (0, b, 0, .18, eg - .34, eg - .20)], T.wand, h.st); S.wulst(0, b, .03, .29, eg, .13, r, T.schnee)
        # Obergeschosse
        for j in range(stock):
            z0, hh = Z[j], hs[j]; fz, fh = z0 + .78, hh - (1.42 if j else 1.64); L = []; bel = erker is not None and j < min(3, stock - 1)
            for i, u in enumerate(ax + ([erker] if erker and not bel else [])):
                bk = (i, j) in balkone or (erker is not None and not bel and u == erker and j == min(3, stock - 1)); q0, qh = (z0 + .12, fh + .66) if bk else (fz, fh); L.append((u - bf / 2, u + bf / 2, q0, q0 + qh)); h.fenster(u, q0, bf, qh, .70 if bk else .64); art = [3 if giebel and i % 2 == 0 else 2, 2, 1, 0][j]; h.fassung(u, q0, bf, qh, art)
                if bk and u != erker: h.balkon(u, z0 + .10)
            S.wand(0, b, z0, z0 + hh + (.45 if j == stock - 1 else 0), L, T.wand, h.f)
            if j: S.k([(0, b, 0, .12, z0 - .06, z0 + .10), (0, b, 0, .07, z0 + .10, z0 + .20)], T.wand, h.st); S.wulst(0, b, .01, .115, z0 + .20, .05, r, T.schnee, 0, 3) if h.fein else None
        if erker is not None: h.erker(erker, Z, hs, min(3, stock - 1), kerze)
        # Hauptgesims mit Konsolen
        S.k([(0, b, 0, .28, H_ - .42, H_ - .22), (0, b, 0, .62, H_ - .22, H_ - .06), (0, b, 0, .72, H_ - .06, H_ + .06)], T.wand, h.st); n = int(b / .52); S.k([(b * (i + .5) / n - .075, b * (i + .5) / n + .075, .0, .50, H_ - .44, H_ - .22) for i in range(n)], T.wand, h.st); S.wulst(.0, b, .10, .70, H_ + .06, .20, r, T.schnee, 0, 6); h.dach(H_ + .04, dach, alle)
        S.k([(b - .06, b + .06, .06, .18, .3, H_ - .5)], T.eisen, '#3a3f44'); return H_
    def erker(h, u, Z, hs, bis, kerze):
        """dreiseitiger Erker über den ersten Obergeschossen, oben Balkon"""
        S, T, r = h.S, h.T, h.r; d, e, w = 1.05, 1.0, 1.95; z0, z1 = Z[0] + .10, Z[bis]; P = [(u - w, 0.), (u - w + e, d), (u + w - e, d), (u + w, 0.)]
        def platte(z, a, c, o=0.): Q = [(u - w - o, 0.), (u - w + e - o * .4, d + o), (u + w - e + o * .4, d + o), (u + w + o, 0.)]; S.roh([(x, y, k) for k in (a, c) for x, y in Q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 2, 1, 0), (4, 5, 6, 7)], T.wand, h.st)
        for k, f in enumerate((1., .72, .40)): Q = [(u - w * f, 0.), (u - (w - e) * f, d * f), (u + (w - e) * f, d * f), (u + w * f, 0.)]; S.roh([(x, y, z) for z in (z0 - .30 * (k + 1), z0 - .30 * k) for x, y in Q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 2, 1, 0), (4, 5, 6, 7)], T.wand, h.st)
        for i in range(3):
            (xa, ya), (xb, yb) = P[i], P[i + 1]; l = math.hypot(xb - xa, yb - ya); alt = S.unter(xa, ya, math.atan2(yb - ya, xb - xa)); fb = 1.30 if i == 1 else .86
            for j in range(bis):
                fz, fh = Z[j] + .78, hs[j] - (1.42 if j else 1.64); ki = kerze and i == 0 and j == 2; lo = [(l / 2 - fb / 2, l / 2 + fb / 2, fz, fz + fh)]; S.wand(0, l, z0 if j == 0 else Z[j], Z[j + 1], lo, T.wand, h.f, tiefe=.115 if not ki else .20)
                if ki: h.kerzenfenster(l / 2, fz, fb, fh)
                else: h.fenster(l / 2, fz, fb, fh, teile=2 if i == 1 else 1)
                h.fassung(l / 2, fz, fb - .02, fh, 1 if j else 2); S.k([(.0, l, 0, .06, Z[j] + .16, Z[j] + .24), (l / 2 - fb / 2, l / 2 + fb / 2, 0, .035, Z[j] + .32, fz - .22)], T.wand, h.st)
            S.o, S.R = alt
        for j in range(1, bis): platte(0, Z[j] - .06, Z[j] + .10, .10)
        platte(0, z1 - .10, z1 + .10, .16); S.wulst(u - w + .55, u + w - .55, .10, d + .02, z1 + .10, .13, r, T.schnee, 5, 6); S.wulst(u - w + e - .05, u + w - e + .05, d - .02, d + .15, z1 + .10, .09, r, T.schnee, 4, 4); h.gelaender(u - w + .75, u + w - .75, .02, d - .05, z1 + .12)
    def kerzenfenster(h, u, z, b, hh):
        """richtige Nische statt Zimmerbild: Rückwand = Zimmerlicht des Hauses, auf der Fensterbank eine Kerze"""
        S, T = h.S, h.T; w, t = -.20, -1.0; a, e = u - b / 2, u + b / 2; o = z + hh; h.scheibe(a - .5, e + .5, z - .1, o + .1, t, bild=11, hell=1.05); k = '#c9a883'; S.q([[(a, w, z), (a - .5, t, z), (a - .5, t, o), (a, w, o)], [(e, w, z), (e + .5, t, z), (e + .5, t, o), (e, w, o)], [(a, w, o), (e, w, o), (e + .5, t, o), (a - .5, t, o)]], T.matt, k); S.k([(a - .3, e + .3, -.62, w - .002, z - .05, z + .012)], T.matt, '#d9d0c0')
        for q, x0 in ((-1, a), (1, e)):                                                                 # Vorhänge
            x = np.linspace(0, .20, 9); V = [(x0 - q * i, w - .10 + .022 * math.sin(i * 190), zz) for zz in (z + .02, o) for i in x]; S.roh(V, np.array([(i, i + 1, i + 10, i + 9) for i in range(8)]), T.matt, '#d8c3a2', True)
        f, d = .06, .05; S.k([(a, a + f, w, w + d, z, o), (e - f, e, w, w + d, z, o), (a, e, w, w + d, z, z + f), (a, e, w, w + d, o - f, o), (a, e, w, w + d + .02, z + hh * .70 - .04, z + hh * .70 + .04)], T.wand, RAHMEN)
        p = np.array((u + .02, w - .20, z + .012)); S.zyl(tuple(p), tuple(p + (0, 0, .02)), .10, T.matt, '#8d8a84', 14); S.zyl(tuple(p + (0, 0, .02)), tuple(p + (0, 0, .26)), .040, T.matt, '#efe6d2', 12); h.kerze = (p + (0, 0, .36)) @ S.R + S.o
    def dach(h, z, art, ax):
        S, T, r, b = h.S, h.T, h.r, h.b; c = ['#3b3f47', '#4a3a38', '#43444a'][int(r.integers(3))]; t1, t2, z1, z2 = (-.05, -1.55, z, z + 3.1) if art == 'mansarde' else (.10, -5.2, z, z + 3.4); l = math.hypot(t1 - t2, z2 - z1); S.q([[(0, t1, z1), (b, t1, z1), (b, t2, z2), (0, t2, z2)]], T.dach, c, [(0, 0), (b, 0), (b, l), (0, l)])
        if art == 'mansarde':
            S.q([[(0, t2, z2), (b, t2, z2), (b, -5.6, z2 + .9), (0, -5.6, z2 + .9)]], T.schnee); S.k([(0, b, t2 - .08, t2 + .10, z2 - .10, z2 + .04)], T.eisen, '#4a5054'); S.wulst(0, b, t2 - .5, t2 + .09, z2 + .02, .17, r, T.schnee, 0, 5); G = ax[::2] if len(ax) > 4 else ax
            for u in G:                                                                                  # Gauben
                gb, gz = 1.45, z + .42; S.k([(u - gb / 2, u - gb / 2 + .2, -1.5, -.12, gz, gz + 1.75), (u + gb / 2 - .2, u + gb / 2, -1.5, -.12, gz, gz + 1.75), (u - gb / 2, u + gb / 2, -1.5, -.12, gz - .22, gz), (u - gb / 2, u + gb / 2, -1.5, -.12, gz + 1.55, gz + 1.75)], T.wand, misch_(c, h.st, .55)); h.fenster(u, gz, gb - .4, 1.55, .0, v=-.18, tiefe=.12); a = np.linspace(0, math.pi, 7)
                S.k([(u - gb / 2 - .14, u + gb / 2 + .14, -1.7, .04, gz + 1.75, gz + 1.84)], T.wand, h.st); V = [(u - math.cos(x) * (gb / 2 + .13), y, gz + 1.84 + math.sin(x) * (.46 if y < 0 else .40)) for y in (.03, -2.0) for x in a]; S.roh(V, np.array([(i, i + 1, i + 8, i + 7) for i in range(6)]), T.schnee, '#ffffff', True); S.roh(V[:7], [tuple(range(7))], T.wand, h.st)
        else:
            S.k([(b * f - .4, b * f + .4, -2.75, -2.65, z + 1.72, z + 2.0) for f in (.25, .6)], T.eisen, '#2a2d31')
        for u in (0., b):                                                                                # Brandmauern
            Q = [(.0, z - .1), (.0, z + .30), (-1.45, z + 3.5), (-5.6, z + 4.3), (-5.6, z - .1)] if art == 'mansarde' else [(.10, z - .1), (.10, z + .28), (-5.2, z + 3.72), (-5.2, z - .1)]; n = len(Q); S.roh([(u + x, y, k) for x in (-.15, .15) for y, k in Q], [tuple(range(n)), tuple(range(n, 2 * n)), *[(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]], T.wand, '#8a7f74')
        for u in ([b * .06 + .3, b * .55] if b > 12 else [b * .5]):                                       # Schornsteine
            y = -3.4; zt = z2 + 1.9 + r.random() * .5; S.k([(u - .55, u + .55, y - .32, y + .32, z2 - 1., zt)], T.wand, '#7a4c3c'); S.k([(u - .63, u + .63, y - .40, y + .40, zt, zt + .11)], T.wand, '#8d857b'); [S.zyl((u + q, y, zt + .1), (u + q, y, zt + .45), .10, T.wand, '#8a4f39', 8) for q in (-.3, .02, .34)]; S.wulst(u - .60, u + .60, y - .37, y + .37, zt + .11, .12, r, T.schnee, 4, 5); h.kamin.append(np.array((u + .34, y, zt + .45)) @ S.R + S.o)
        if h.fein: u = b * r.uniform(.3, .8); S.k([(u - .02, u + .02, -3.02, -2.98, z2 + .3, z2 + 2.6)] + [(u - .5 + .08 * i, u + .5 - .08 * i, -3.012, -2.988, z2 + 1.7 + .22 * i, z2 + 1.72 + .22 * i) for i in range(4)], T.eisen, '#6a7076')
        S.q([[(0, 0, 0), (0, -6, 0), (0, -6, z), (0, 0, z)], [(b, 0, 0), (b, -6, 0), (b, -6, z), (b, 0, z)]], T.wand, '#8a7f74')
    def neubau(h, stock=6, loggia=(1, 4), putz2='#b9b2a2'):
        """Nachkriegshaus: glatter Putz, breite zweiteilige Fenster, Balkonstapel mit geschlossener Brüstung"""
        S, T, r, b = h.S, h.T, h.r, h.b; sh = 2.9; n = round(b / 2.85); a = b / n; ax = [a * (i + .5) for i in range(n)]; H_ = .9 + stock * sh + .3
        for j in range(stock):
            z0 = .9 + j * sh; L = []
            for i, u in enumerate(ax):
                if i in loggia and j > 0:
                    L.append((u - 1.15, u + 1.15, z0 + .08, z0 + 2.35)); h.fenster(u - .45, z0 + .08, 1.40, 2.27, 0, teile=1); h.fenster(u + .70, z0 + .85, .90, 1.50, 0, teile=1); S.k([(u + .25, u + 1.15, -.17, -.12, z0 + .08, z0 + .85)], T.wand, RAHMEN); S.k([(u - 1.3, u + 1.3, 0, 1.15, z0 - .12, z0 + .03), (u - 1.3, u + 1.3, 1.07, 1.15, z0 + .03, z0 + .95), (u - 1.3, u - 1.24, .02, 1.07, z0 + .03, z0 + .95), (u + 1.24, u + 1.3, .02, 1.07, z0 + .03, z0 + .95)], T.wand, putz2); S.k([(u - 1.33, u + 1.33, 1.05, 1.17, z0 + .95, z0 + .99)], T.eisen, '#5a6066'); S.wulst(u - 1.3, u + 1.3, 1.045, 1.175, z0 + .99, .10, r, T.schnee, 5, 4)
                elif j == 0 and i == n // 2: L.append((u - .8, u + .8, -.8, 1.75)); S.k([(u - .8, u + .8, -.26, -.20, .02, 1.75)], T.eisen, '#4d5458'); h.scheibe(u - .62, u + .62, .35, 1.6, -.195, bild=14, hell=.9); S.k([(u - 1.4, u + 1.4, 0, 1.2, 1.95, 2.07)], T.wand, '#c9c5bb'); S.wulst(u - 1.38, u + 1.38, .02, 1.18, 2.07, .16, r, T.schnee, 4, 6)
                else: L.append((u - .85, u + .85, z0 + .82, z0 + 2.27)); h.fenster(u, z0 + .82, 1.70, 1.45, 0, teile=2); S.k([(u - .95, u + .95, 0, .09, z0 + .74, z0 + .80)], T.wand, '#a9a69d'); S.wulst(u - .93, u + .93, .0, .088, z0 + .80, .065, r, T.schnee, 3, 3); S.k([(u - .97, u - .85, 0, .025, z0 + .80, z0 + 2.37), (u + .85, u + .97, 0, .025, z0 + .80, z0 + 2.37), (u - .85, u + .85, 0, .025, z0 + 2.27, z0 + 2.37)], T.wand, '#d8d3c6')
            S.wand(0, b, z0 if j else 0, z0 + sh + (.3 if j == stock - 1 else 0), [(l[0], l[1], max(0., l[2]), l[3]) for l in L], T.wand, h.f)
        S.k([(0, b, 0, .06, 0, .85)], T.wand, '#7d7a74'); S.k([(-.05, b + .05, -.3, .55, H_, H_ + .16)], T.wand, '#cbc6ba'); S.k([(0, b, .55, .67, H_ + .02, H_ + .15)], T.eisen, '#6b7277'); S.wulst(0, b, .0, .64, H_ + .15, .18, r, T.schnee, 0, 6); z = H_ + .15; S.q([[(0, .3, z), (b, .3, z), (b, -6, z + 2.6), (0, -6, z + 2.6)]], T.schnee)
        S.q([[(0, 0, 0), (0, -6, 0), (0, -6, z + 2.4), (0, 0, z)], [(b, 0, 0), (b, -6, 0), (b, -6, z + 2.4), (b, 0, z)]], T.wand, '#8f887c'); u = b * .35; S.k([(u - .7, u + .7, -3.5, -2.8, z, z + 2.9)], T.wand, '#8b8378'); S.wulst(u - .7, u + .7, -3.5, -2.8, z + 2.9, .14, r, T.schnee, 4, 5); return H_
def brandmauer(S, T, p, e, n, z, art, tief, F, saat):
    """freie Seitenwand am vorderen Ende einer Zeile (nur von draußen, beim An- und Abflug, zu sehen): reicht bis an die Fachwand; w = Weg von der Straße nach hinten, F = kleine Fenster (w, z, Breite, Höhe)"""
    r = np.random.default_rng(saat); S.frei(); S.setz(p - e * .20, -n, -e); S.vers = 60. * saat; c = '#ffffff'; O = [(0., z + .34), (1.45, z + 3.54), (5.6, z + 4.34), (tief, z + 4.34)] if art == 'alt' else [(0., z + .12), (6., z + 2.80), (tief, z + 2.80)]; z0 = O[0][1]
    S.wand(0, tief, 0, z0, [(w - b / 2, w + b / 2, h, h + hh) for w, h, b, hh in F], T.brand, c, tiefe=.17); S.roh([(tief, 0, z0), *[(w, 0, h) for w, h in O[::-1]]], [tuple(range(len(O) + 1))], T.brand, c); S.q([[(0, 0, 0), (0, -.24, 0), (0, -.24, z0), (0, 0, z0)]], T.brand, c)
    for w, h, b, hh in F:
        a, d = w - b / 2, w + b / 2; S.q([[(a, -.16, h), (d, -.16, h), (d, -.16, h + hh), (a, -.16, h + hh)]], T.glas, '#0b1016'); S.k([(a, a + .06, -.16, -.11, h, h + hh), (d - .06, d, -.16, -.11, h, h + hh), (a, d, -.16, -.11, h, h + .06), (a, d, -.16, -.11, h + hh - .06, h + hh), (w - .025, w + .025, -.16, -.115, h, h + hh)], T.matt, '#6d6a64'); S.k([(a - .08, d + .08, -.10, .09, h - .09, h)], T.matt, '#4d4945'); S.wulst(a - .07, d + .07, -.10, .085, h, .09, r, T.schnee, 3, 4)
    X = np.unique(np.concatenate([np.linspace(0, tief, 30), [w for w, _ in O]])); Z = np.interp(X, *np.array(O).T); g = np.linspace(0, math.pi, 7); hh = (.20 + .07 * r.random(len(X))) * (1 - .45 * (np.gradient(Z, X) > 1.)); V = np.stack([np.repeat(X, 7), np.tile(-.16 + .27 * np.cos(g), len(X)), (Z[:, None] - .03 + hh[:, None] * np.sin(g)[None] ** .6).ravel()], 1); i = (np.arange(len(X) - 1)[:, None] * 7 + np.arange(6)[None]).ravel(); S.roh(V, np.stack([i, i + 1, i + 8, i + 7], 1), T.schnee, '#ffffff', True)
    S.roh(V[:7], [tuple(range(7))], T.schnee); S.wulst(-.1, tief, -.30, .80, .10, .34, r, T.schnee, 10, 6); S.frei()
def misch_(a, b, k): p, q = hexrgb(a), hexrgb(b); return '#%02x%02x%02x' % tuple(round(x + (y - x) * k) for x, y in zip(p, q))

# ---------- Fahrbahn: Höhenbild mit Reifenspuren und Fußstapfen ----------
S0, S1, QM = 6., 74., 9.2
def strassenbild():
    """(Höhe, Nässe) als Felder 1024 × 1024 über q (quer) und s (längs)"""
    n = 1024; q = np.linspace(-QM, QM, n)[None].repeat(n, 0); s = np.linspace(S0, S1, n)[:, None].repeat(n, 1); r = np.random.default_rng(11)
    def fl(sx, sy, k): return gaussian_filter(r.standard_normal((n, n)), (sy, sx), mode='wrap') * k
    def norm(a): return a / a.std()
    g, f, fk = norm(fl(40, 14, 1)), norm(fl(7, 3, 1)), norm(fl(2.2, 1.2, 1)); h = .085 + .010 * g + .006 * f; nass = np.zeros((n, n)); w1 = np.convolve(r.standard_normal(n), np.exp(-(np.arange(-160, 161) / 70.) ** 2), 'same'); w1 = w1 / np.abs(w1).max(); w2 = np.roll(w1[::-1], 200)
    def spur(m, b, tief, na, haft=1.):
        nonlocal h, nass
        d = np.abs(q - m[:, None]) / (b / 2); k = np.clip(1.25 - d, 0, 1); k = k * k * (3 - 2 * k) * haft; wall = np.exp(-((d - 1.55) / .35) ** 2) * .022 * haft; h = h * (1 - k * tief) + wall; nass = np.maximum(nass, k * na)
    lauf = s[:, 0]
    for m, w_ in ((-2.05, w1), (1.95, w2)):                                   # zwei ausgefahrene Fahrstreifen, dazu einzelne abweichende Spuren
        for dm, dw, na, br, ro in ((0., .22, .74, .30, 0), (.20, .30, .50, .24, 130), (-.26, .34, .42, .24, 420), (.46, .42, .26, .20, 650)):
            for e in (-.75, .75): spur(m + dm + e + dw * np.roll(w_, ro), br, .55 + .4 * na, na)
    k = np.clip((lauf - 17) / 13, 0, 1); k = k * k * (3 - 2 * k)
    for e in (-.74, .74): spur(1.9 + e - 5.2 * k * 1. + 1.2 * k, .19, .70, .25)     # jemand hat gewendet
    for e in (-.74, .74): spur(-.2 + e + .5 * w1 + .6 * np.roll(w1, 300), .18, .55, .15)
    breit = gaussian_filter(nass, (6, 26)); nass = np.clip(nass * (1.02 + .34 * g + .26 * f + .10 * fk) - .10 + .35 * breit, 0, 1)
    geh = np.clip(1 - np.abs(np.abs(q) - 7.75) / .62, 0, 1); geh = np.clip(geh * 2.2, 0, 1); h = h * (1 - .72 * geh) + .02 * fk * geh * .3; nass = np.maximum(nass, np.clip(geh * (.42 + .35 * g + .25 * f), 0, 1) * .75)      # geräumter Gehwegstreifen
    def fuss(P, abst=.68):
        nonlocal h, nass
        P = np.array(P, float); D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        for i, a in enumerate(np.arange(0, D[-1], abst)):
            c = np.array([np.interp(a, D, P[:, k]) for k in (0, 1)]); t = np.array([np.interp(a + .3, D, P[:, k]) for k in (0, 1)]) - np.array([np.interp(a - .3, D, P[:, k]) for k in (0, 1)]); t /= np.linalg.norm(t) + 1e-9; nn = np.array((t[1], -t[0])); c = c + nn * (.12 if i % 2 else -.12); i0 = int((c[1] - S0) / (S1 - S0) * n); j0 = int((c[0] + QM) / (2 * QM) * n)
            y0, y1, x0, x1 = max(0, i0 - 8), min(n, i0 + 9), max(0, j0 - 26), min(n, j0 + 27)
            if y1 <= y0 or x1 <= x0: continue
            dq, ds = q[y0:y1, x0:x1] - c[0], s[y0:y1, x0:x1] - c[1]; u, v = dq * t[0] + ds * t[1], dq * nn[0] + ds * nn[1]; e = (u / .20) ** 2 + (v / .095) ** 2; k = np.clip(1.5 - e, 0, 1); h[y0:y1, x0:x1] = h[y0:y1, x0:x1] * (1 - .75 * k) + .014 * np.exp(-((e - 2.) / .8) ** 2)
    fuss([(-6.9, 15), (-4.6, 19.5), (-1.2, 22.5), (2.4, 25), (6.6, 28.5)]); fuss([(5.0, 13), (3.4, 20), (3.6, 30), (4.0, 41), (6.8, 47)]); fuss([(-6.6, 33), (-3.0, 38), (1.0, 44), (4.0, 52), (6.8, 57)]); return h, nass
def grundhoehe(q, s):
    """Gelände ohne Feinspuren: Gehweg höher, Schneewall am Fahrbahnrand und am Bordstein"""
    a = np.abs(q); z = .13 * (lambda u: u * u * (3 - 2 * u))(np.clip((a - 6.15) / .25, 0, 1)); w = np.sin(s * 1.7 + q) * .3 + np.sin(s * .63 + 2 * np.sign(q)) * .4 + np.sin(s * 4.1) * .16 + .9; z += .17 * np.clip(w, .15, 2.) * np.exp(-((a - 4.05) / .26) ** 2); z += .16 * np.clip(np.sin(s * 1.1 + 4 * np.sign(q)) * .4 + np.sin(s * 2.9) * .25 + .8, .1, 2.) * np.exp(-((a - 6.75) / .24) ** 2); return z + .05 * np.exp(-((a - 9.) / .35) ** 2)

# ---------- Autos ----------
def wagen(typ):
    """Wagen aus krlib mit aufgelegter Schneedecke; gibt (Ecken, Flächen je Stoff, Decke) in Metern zurück, Nase nach −y"""
    vor, alt = set(bpy.data.materials), set(bpy.data.meshes); me = auto_netz('#777777', typ, False); V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); F = [tuple(p.vertices) for p in me.polygons]; mi = [me.materials[p.material_index].name.split('.')[0] for p in me.polygons]; W_ = [p.use_smooth for p in me.polygons]
    G = {}
    for f, a in zip(F, mi): G.setdefault('lack' if a.startswith('lack') else a, []).append(f)
    bv = BVHTree.FromPolygons([tuple(v) for v in V], F); [bpy.data.meshes.remove(x) for x in set(bpy.data.meshes) - alt if x.users == 0]; [bpy.data.materials.remove(x) for x in set(bpy.data.materials) - vor if x.users == 0]; st = .07; X = np.arange(-.90, .901, st); Y = np.arange(V[:, 1].min() + .05, V[:, 1].max() - .03, st); Z = np.full((len(Y), len(X)), np.nan)
    for i, y in enumerate(Y):
        for j, x in enumerate(X):
            h = bv.ray_cast(Vector((x, y, 4.)), Vector((0, 0, -1)))
            if h[0]: Z[i, j] = h[0].z
    f = np.where(np.isnan(Z), .3, Z); gy, gx = np.gradient(f, st); ok = (~np.isnan(Z)) & (np.hypot(gx, gy) < 1.15) & (f > .62); d = distance_transform_edt(np.pad(ok, 1))[1:-1, 1:-1] * st; r = np.random.default_rng(len(typ)); un = gaussian_filter(r.standard_normal(f.shape), 3); un /= un.std(); dick = (.15 + .018 * un) * np.sqrt(np.clip(d / .22, 0, 1)); g = np.where(ok, f, 0); wt = gaussian_filter(ok.astype(float), 1.6) + 1e-6; g = gaussian_filter(g, 1.6) / wt; z = np.maximum(f + .012, g + dick); idx = -np.ones(f.shape, int); idx[ok] = np.arange(ok.sum()); a, b, c, e = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]; k = (a >= 0) & (b >= 0) & (c >= 0) & (e >= 0); XX, YY = np.meshgrid(X, Y)
    return V, G, np.stack([XX[ok], YY[ok], z[ok]], 1), np.stack([a[k], b[k], c[k], e[k]], 1)
def baum(r, H_=7.6, eng=1.):
    """kahler Straßenbaum als Rohre (Ecken, Flächen)"""
    V, F = [], []; n = 0
    def rohr(P, r0, r1, k):
        nonlocal n
        P = np.array(P); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; u = np.cross(T_[0], (1., .2, 0.)); u /= np.linalg.norm(u); a = np.arange(k) / k * TAU
        for i in range(len(P)): u = u - T_[i] * (u @ T_[i]); u /= np.linalg.norm(u); v = np.cross(T_[i], u); V.append(P[i] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) * (r0 + (r1 - r0) * i / (len(P) - 1)))
        for j in range(len(P) - 1): F.extend([(n + j * k + i, n + j * k + (i + 1) % k, n + (j + 1) * k + (i + 1) % k, n + (j + 1) * k + i) for i in range(k)])
        n += len(P) * k
    def ast(p, d, l, rd, e):
        m = [6, 5, 4, 3][e]; P = [p]; k = d / np.linalg.norm(d)
        for i in range(m): k = k + r.normal(size=3) * (.10, .16, .22, .26)[e] + np.array((0, 0, (.10, .07, .03, .0)[e])); k[:2] *= np.array((.96 * eng, .98)); k /= np.linalg.norm(k); P.append(P[-1] + k * l / m)
        rohr(P, rd, rd * (.62 if e < 1 else .35), [8, 6, 4, 3][e])
        if e == 3: return
        for i in range((5, 6, 5)[e]):
            u = (.62 + .38 * i / 4 if e == 0 else .25 + .75 * (i + r.random() * .5) / 6) * m; j = min(m - 1, int(u)); q = P[j] + (P[j + 1] - P[j]) * min(1., u - j); a = r.random() * TAU + i * 2.4; b = (.62, .72, .80)[e]; t = P[j + 1] - P[j]; t /= np.linalg.norm(t); x = np.cross(t, (0., .1, 1.) if abs(t[2]) < .95 else (1., 0, 0)); x /= np.linalg.norm(x); y = np.cross(t, x); ast(q, t * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b), l * (.72, .55, .50)[e] * r.uniform(.75, 1.15), rd * (.50, .45, .5)[e], e + 1)
    ast(np.array((0., 0., -.05)), np.array((.02, .02, 1.)), H_ * .46, .125, 0); return np.concatenate(V), np.array(F)

# ---------- Zusammenbau ----------
def faktor(t, T_):
    """Lampen eines Hauses um den Ausfall T_: winziges Zucken, dann aus, der Glühfaden glimmt kurz nach"""
    return float(np.interp(t - T_, [-.24, -.20, -.14, -.06, -.02, .02, .07, .13, .40], [1., .42, 1.04, .97, .45, .62, .10, .035, 0.]))
def bau():
    m = Mini(13); hm, hk, hw = himmel(N_ + 'himmel'); huelle(m, hm, M(N_ + 'boden', '#0c121c', .9)); stadt = next(g for g in m._glut if g[0] == hw); T = Stoffe(m); dk, dw = T.anmelden(T.kalt.inputs[1]), T.anmelden(T.warm.inputs[1]); bild = zimmertafel(); AUS = []   # AUS: (Stellglied, Grundwert, Zeitpunkt)
    def bogen(q): P = ps(np.full(len(_S), q), _S); return P, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    PLAN = {1: (11., [(16.5, 'neu', '#b9ad93', dict(stock=6, loggia=(1, 4))), (19.4, 'alt', '#b0a692', dict(erker=9.4, balkone=(), kerze=True, laden=(0, 1), tuer=4)), (16.2, 'alt', '#a9b3a4', dict(balkone=((1, 1), (1, 2), (4, 1), (4, 2)), laden=(5,))), (17.6, 'neu', '#a7aca9', dict(stock=6, loggia=(0, 5))), (18.2, 'alt', '#cbb7a0', dict(erker=5.2, balkone=((3, 1), (3, 2)), dach='sattel')), (16., 'alt', '#b58f78', dict(balkone=((2, 1), (3, 1)))), (17.5, 'alt', '#c9bf9e', dict(erker=8.7)), (16.5, 'alt', '#a3a8b2', dict(balkone=((1, 1), (4, 1)))), (17., 'alt', '#c2a98c', dict(erker=8.5)), (16., 'alt', '#b0a592', dict())]),
            -1: (15., [(17.4, 'alt', '#b7a08a', dict(erker=8.7, tuer=1, laden=(4,))), (15.6, 'alt', '#c9bb98', dict(balkone=((1, 1), (1, 2), (4, 1), (4, 2)), dach='sattel')), (16.8, 'neu', '#aeb0a0', dict(stock=6, loggia=(1, 4))), (17., 'alt', '#a88f86', dict(erker=8.5)), (16., 'alt', '#bdb39a', dict())])}
    HAUS = []
    for se, (a0, L) in PLAN.items():
        P, W_ = bogen(se * HB); a = a0
        for i, (b, art, f, o) in enumerate(L):
            p, q = [np.array([np.interp(x, W_, P[:, k]) for k in (0, 1)]) for x in (a, a + b)]; HAUS.append([se, i, p, q, art, f, o, (p + q) / 2]); a += b
    rang = sorted(range(len(HAUS)), key=lambda i: -HAUS[i][7][1] - (2. if HAUS[i][0] > 0 else 0.)); kerze = None; KAMIN = []
    for k, i in enumerate(rang): HAUS[i].append(1.16 + 1.94 * (k / (len(rang) - 1)) ** .92)
    S = Sam(N_ + 'haeuser')
    for se, i, p, q, art, f, o, mi, zeit in HAUS:
        r = np.random.default_rng(100 + 17 * i + (5 if se > 0 else 0)); e = (q - p) / np.linalg.norm(q - p); n = np.array((-e[1], e[0])) * se; g, st = T.fenster(f'fenster{"r" if se > 0 else "l"}{i}', bild, 6.); AUS.append((st, 6., zeit)); S.frei(); S.setz(p, e, n); S.vers = 37. * i + 11 * se; h = Haus(S, T, r, float(np.linalg.norm(q - p)), f, g, fein=mi[1] < 78)
        if art == 'alt': hoch = h.altbau(**o) + .04; kerze = h.kerze if h.kerze is not None else kerze; KAMIN += h.kamin[-1:] if se > 0 and i in (4, 6) else []
        else: hoch = h.neubau(**o) + .15
        if i == 0: brandmauer(S, T, p, e, n, hoch, art, *((7.7, [(1.9, 4.3, .75, 1.15), (4.6, 7.2, .95, 1.15), (1.9, 10.1, .75, 1.15), (4.4, 13.0, .60, .80)], 3) if se > 0 else (8.0, [(2.4, 5.9, .75, 1.25), (5.0, 9.6, .75, 1.25), (2.4, 13.3, .60, .85)], 4)))
    S.frei(); S.fertig(m)
    def ausfall(y): return float(np.interp(y, *np.array(sorted((h[7][1], h[8]) for h in HAUS)).T))
    # Boden
    hb, nb = strassenbild(); q = np.unique(np.round(np.concatenate([np.linspace(-17, -9.1, 8), np.linspace(-9.1, 9.1, 131), np.linspace(9.1, 20, 8)]), 4)); s = np.concatenate([np.linspace(-2, 6, 8, False), np.linspace(6, 74, 330, False), np.linspace(74, 175, 100)]); Q, SS = np.meshgrid(q, s); XY = ps(Q, SS); w = map_coordinates(gaussian_filter(hb, (1.5, 3)), [np.clip(1 - np.abs(1 - (SS - S0) / (S1 - S0)), 0, 1) * 1023, np.clip((Q + QM) / (2 * QM), 0, 1) * 1023], order=1); Z = grundhoehe(Q, SS) + w; ns, nq = Q.shape; ix = np.arange(ns * nq).reshape(ns, nq); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    im = np.stack([np.clip(hb / .16, 0, 1), nb, nb * 0], -1); bi = img_to_blender(im, N_ + 'strasse_bild', 'Non-Color')
    def weg(nt, b):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bi; t.extension = 'MIRROR'; t.interpolation = 'Cubic'; x = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], x.inputs[0]); o = _ort(nt); f = _bereich(nt, _r(nt, 'ADD', x.outputs[1], _r(nt, 'MULTIPLY', _r(nt, 'SUBTRACT', _rau(nt, o, 5, 5, .25, .75), .5), .55)),   .44, .92); sn = _misch(nt, _rau(nt, o, .5, 4, .3, .7), '#d3deec', '#e9eff7'); sn = _misch(nt, _bereich(nt, x.outputs[1], .08, .5, 0., .45), sn, '#a2a5ab'); nt.links.new(_misch(nt, f, sn, '#262a30'), b.inputs['Base Color']); nt.links.new(_r(nt, 'SUBTRACT', .74, _r(nt, 'MULTIPLY', f, _rau(nt, o, 1.6, 4, .3, .7, .34, .58))), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5
        nt.links.new(_bump(nt, x.outputs[0], .9, .0045, _bump(nt, _rau(nt, o, 6, 7, .2, .8), .45, .0016)), b.inputs['Normal'])
    G = Sam(N_ + 'strasse'); G.roh(np.stack([XY[..., 0], XY[..., 1], Z], -1), F, T.neu('fahrbahn', weg), '#ffffff', True, np.stack([(Q + QM) / (2 * QM), (SS - S0) / (S1 - S0)], -1)); G.fertig(m)
    # Autos unter Schnee
    typen = {k: wagen(k) for k in ('klein', 'kombi', 'suv')}; A = Sam(N_ + 'autos'); stoff = {'lack': (T.lack, None), 'felge': (T.eisen, '#7d838a'), 'chrom': (T.eisen, '#9aa0a6'), 'schwarz_auto': (T.matt, '#0f1114'), 'kennz': (T.matt, '#c9ccd0'), 'scheinwerfer': (T.glas, '#9aa3ad'), 'reifen': (T.matt, '#121316'), 'ruecklicht': (T.glas, '#5a0f0c'), 'scheibe': (T.glas, '#0d1218')}
    for x, st, typ, c, d in ((5.15, 15.2, 'kombi', '#2c3f5e', 0), (5.2, 20.9, 'klein', '#7a1f22', 0), (5.1, 26.1, 'suv', '#2b2e33', 1), (5.2, 37.6, 'klein', '#5d7f86', 0), (5.1, 42.8, 'kombi', '#8d9094', 0), (5.2, 54., 'suv', '#33473c', 0), (5.15, 60, 'klein', '#b9b2a3', 1), (5.2, 71., 'kombi', '#3a3d45', 0), (-5.2, 18.6, 'suv', '#4a4f57', 1), (-5.1, 24.2, 'klein', '#c4b48a', 1), (-5.2, 29.8, 'kombi', '#24324a', 1), (-5.15, 41.4, 'klein', '#6a2a24', 1), (-5.2, 47., 'kombi', '#7f858b', 0)):
        V, G_f, dv, df = typen[typ]; p = ps(x, st); a = richt(st) + math.pi * d + (.02 if d else -.015) + math.sin(st) * .012; A.setz((p[0], p[1], .045), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))); A.vers = st * 3
        for name, fl in G_f.items(): mt, fa = stoff.get(name, (T.matt, '#15171a')); A.roh(V, fl, mt, fa or c, name in ('lack', 'scheibe', 'reifen'))
        A.roh(dv, df, T.schnee, '#ffffff', True)
    A.frei(); A.fertig(m)
    # Bäume und Laternen
    Bm = Sam(N_ + 'baeume'); rb_ = np.random.default_rng(3)
    for x, st, h, e in ((6.75, 46.9, 9.6, .93), (6.75, 66., 9., .93), (6.75, 87., 8.4, .93), (6.75, 108., 8., .93), (-6.75, 35.2, 9.8, .93), (-6.75, 52.5, 9.2, .93), (-6.75, 70., 8., .93)):
        V, F = baum(rb_, h, e); p = ps(x, st); Bm.setz((p[0], p[1], .13), (1., 0.), (0., 1.)); Bm.vers = st; Bm.roh(V, F, T.rinde, '#ffffff', True); Bm.wulst(-.5, .5, -.5, .5, -.02, .10, rb_, T.schnee, 5, 5)
    Bm.frei(); Bm.fertig(m); La = Sam(N_ + 'laternen'); HOEFE = []
    for i, (x, st) in enumerate(((6.62, 32.2), (-6.62, 27.), (6.62, 57.), (-6.62, 60.5), (6.62, 78.), (6.62, 99.), (6.62, 121.))):
        p = ps(x, st); La.setz((p[0], p[1], .13), (1., 0.), (0., 1.)); zeit = ausfall(p[1]) + .05; lm, g = T.leuchte(f'laterne{i}', '#ffb873', 200.); AUS.append((g, 200., zeit)); D_ = lambda P, mt, c, n=12: La.netz(Netz('x').dreh(P, (0, 0, 0), 0, n), mt, c)
        D_([(.17, 0), (.17, .30), (.12, .36), (.10, .95), (.115, .98), (.115, 1.04), (.075, 1.10), (.055, 3.55), (.085, 3.60), (.085, 3.66), (.03, 3.72), (.03, 3.86)], T.eisen, '#1c2422'); D_([(.03, 3.86), (.15, 3.90), (.16, 3.94), (.0, 3.942)], T.eisen, '#1c2422', 6); D_([(.135, 3.95), (.215, 4.42)], lm, '#ffffff', 6); D_([(.28, 4.42), (.285, 4.46), (.16, 4.62), (.07, 4.70), (.07, 4.78), (.0, 4.84)], T.eisen, '#1c2422', 6); La.netz(Netz('x').dreh([(.27, 4.475), (.235, 4.56), (.12, 4.70), (.0, 4.90)], (0, 0, 0), 0, 12), T.schnee, '#ffffff'); La.k([(-.30, .30, -.012, .012, 3.40, 3.424)], T.eisen, '#1c2422')
        for w_ in range(6): c, u = math.cos(TAU * w_ / 6), math.sin(TAU * w_ / 6); La.zyl((c * .142, u * .142, 3.94), (c * .222, u * .222, 4.43), .011, T.eisen, '#1c2422', 4)
        HOEFE.append((np.array((p[0], p[1], .13 + 4.2)), zeit))
    La.frei(); La.fertig(m)
    # Lichthöfe, Nebel, Flocken, Turm
    def hof(nt): u = _uv(nt); d = _r(nt, 'SQRT', _r(nt, 'ADD', _r(nt, 'POWER', _r(nt, 'ABSOLUTE', _r(nt, 'SUBTRACT', u[0], .5)), 2.), _r(nt, 'POWER', _r(nt, 'ABSOLUTE', _r(nt, 'SUBTRACT', u[1], .5)), 2.))); return _r(nt, 'ADD', _r(nt, 'MULTIPLY', _r(nt, 'POWER', _bereich(nt, d, .5, .0), 2.6), .30), _r(nt, 'POWER', _bereich(nt, d, .22, .0), 4.))
    def tafel(name, mt, x, y, z, b, h): o = m.an(meshob(N_ + name, [(x - b / 2, y, z - h / 2), (x + b / 2, y, z - h / 2), (x + b / 2, y, z + h / 2), (x - b / 2, y, z + h / 2)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], [0], [mt])); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
    for i, (p, zeit) in enumerate(HOEFE): mt, g = T.zusatz(f'hof{i}', '#ffab5c', .9, hof); AUS.append((g, .9, zeit)); c = karte(p - (0, .5, 0))[0]; w = 3.9 * A_ / (p[1] - KM[1] + B0); tafel(f'hof{i}', mt, *c, w, w)
    kp = karte(kerze)[0]; ks = A_ / (kerze[1] + B0); rich = (np.array((0., 0., .36)) - kp); rich /= np.linalg.norm(rich); kh, khg = T.zusatz('kerzenhof', '#ff9a45', 1.1, hof); tafel('kerzenhof', kh, *(kp + rich * 1.5 * ks), 3.4 * ks, 3.4 * ks)
    fl_m, flg = T.leuchte('flamme', '#ffb75e', 42.); fo = m.an(link(bpy.data.objects.new(N_ + 'flamme', Netz('x').dreh([(0, -.05), (.018, -.03), (.024, .0), (.016, .045), (.006, .085), (0, .10)], (0, 0, 0), fl_m, 10).netz())), bewegt=True); fo.location = kp; fo.scale = (ks * 1.5,) * 3
    # Nebel und Flocken: höchstens sechs durchsichtige Schichten je Blickstrahl (transparent_max_bounces), sonst werden Stellen schwarz; deshalb liegt der vordere Nebel mit den hinteren Flocken auf einer Tafel
    NEB, FLO = [], []
    def neb(nt, sc, i, y, h):
        z0 = .36 - 8 * (A_ - y) / B0 - h * .08; tc = nt.nodes.new('ShaderNodeTexCoord'); x = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], x.inputs[0]); z = x.outputs[2]; n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 4; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1., 1., 3.); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector']); NEB.append((n.inputs['W'], mp.inputs['Location'], i))
        return _r(nt, 'MULTIPLY', _r(nt, 'MULTIPLY', _bereich(nt, z, z0 + h, z0 + h * .30), _bereich(nt, z, z0, z0 + h * .22)), _bereich(nt, n.outputs[0], .30, .72, .15, 1.))
    def flo(nt, sc, gr, v, i):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs[0]); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); a = nt.nodes.new('ShaderNodeTexVoronoi'); a.voronoi_dimensions = '2D'; a.inputs['Scale'].default_value = sc; nt.links.new(mp.outputs[0], a.inputs['Vector']); FLO.append((mp.inputs['Location'], v, i)); x = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(a.outputs['Color'], x.inputs[0]); return _r(nt, 'MULTIPLY', _bereich(nt, a.outputs['Distance'], gr, gr * .25), _bereich(nt, x.outputs[0], .45, .95))
    mt, g = T.zusatz('flocken0', '#cfe0f8', .50, lambda nt: flo(nt, 30., .055, .055, 0)); tafel('flocken0', mt, 0, .34, .62, .99, 1.2)
    mt, g = T.zusatz('flocken1', '#a9c8f0', .40, lambda nt: _r(nt, 'ADD', flo(nt, 34., .050, .040, 1), _r(nt, 'MULTIPLY', neb(nt, 3.2, 0, .60, .26), .125))); tafel('flocken1', mt, 0, .60, .62, .99, 1.2)
    mt, g = T.zusatz('nebel', '#7fa9e0', .085, lambda nt: neb(nt, 4., 1, .93, .30)); tafel('nebel', mt, .0, .93, .36 - 8 * (A_ - .93) / B0 + .30 * .42, .99, .30)
    RAU = []
    for i, p in enumerate(KAMIN):
        def rauch(nt, i=i):
            u = _uv(nt); n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 5.; n.inputs['Detail'].default_value = 5; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, .75, 1.); nt.links.new(_uvv(nt), mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector']); RAU.append((n.inputs['W'], mp.inputs['Location'], i))
            a = _r(nt, 'ADD', _r(nt, 'ADD', .16, _r(nt, 'MULTIPLY', _r(nt, 'POWER', _r(nt, 'MAXIMUM', u[1], 0.), .75), .52)), _r(nt, 'MULTIPLY', _r(nt, 'SUBTRACT', n.outputs[0], .5), _r(nt, 'MULTIPLY', u[1], .75))); b = _r(nt, 'ADD', .022, _r(nt, 'MULTIPLY', u[1], .15)); d = _r(nt, 'DIVIDE', _r(nt, 'ABSOLUTE', _r(nt, 'SUBTRACT', u[0], a)), b)
            return _r(nt, 'MULTIPLY', _r(nt, 'MULTIPLY', _bereich(nt, d, 1.25, .0), _bereich(nt, n.outputs[0], .32, .68, .30, 1.)), _r(nt, 'POWER', _r(nt, 'SUBTRACT', 1., u[1]), 1.5))
        mt, g = T.zusatz(f'rauch{i}', '#9dbbe4', .30, rauch); c = karte(p)[0]; w = 9. * A_ / (p[1] - KM[1] + B0); tafel(f'rauch{i}', mt, c[0] + .34 * w, c[1], c[2] + w * .5, w, w)
    t_ = Netz(N_ + 'turm'); si = M(N_ + 'turm', '#2b3444', .9); x, z = -.135, .36; t_.dreh([(.0130, .0), (.0078, .10), (.0056, .235), (.0052, .238)], (x, 1.145, z), si, 16); t_.dreh([(.0, .222), (.0125, .226), (.0205, .238), (.0225, .249), (.0205, .259), (.0130, .268), (.0050, .273), (.0036, .283), (.0030, .300), (.0016, .302), (.0012, .335), (.0004, .372)], (x, 1.145, z), si, 20); m.an(t_.fertig()); tb, tg = T.leuchte('turmlicht', '#ffd29a', 1.5); t2 = Netz(N_ + 'turmband'); t2.dreh([(.02262, .2465), (.02262, .2515)], (x, 1.145, z), tb, 20); m.an(t2.fertig()); AUS.append((tg, 1.5, 1.08))
    # Licht: Mond von links vorn oben, Himmel, Streiflicht von hinten, warmes Licht der Zeile (geht mit aus), Kerze
    mond = m.lampe((-.40, .06, 1.19), (.16, .62, .30), .05, 15., '#7faaff'); decke = m.lampe((.0, .62, 1.235), (0, .62, 0), .9, 2.6, '#7ea6e0', .9); rueck = m.lampe((-.36, 1.02, 1.12), (.10, .30, .15), .16, 5., '#9dc0ff')
    w1 = m.lampe((.02, .36, .30), (.02, .36, 0), .22, .55, '#ffad66', .30); w2 = m.lampe((.0, .74, .42), (.0, .74, 0), .22, .30, '#ffad66', .34); kl_ = m.lampe(tuple(kp + np.array((0, 0, .02 * ks))), (0, .3, .3), .035 * ks, .0042, '#ff9a48', art='POINT')
    T1, T2 = ausfall(30.), ausfall(95.)
    def bewegung(t):
        for g, w, zeit in AUS: g[1] = w * faktor(t, zeit); g[0].default_value = g[1] * m.hell
        rest = np.mean([faktor(t, h[8]) for h in HAUS]); auge = ss(2.4, 4.6, t)                         # auge: das Auge gewöhnt sich an die Dunkelheit
        for g, w in ((dw, .10 * rest), (stadt, .012 + .13 * rest), (dk, .15 + .05 * auge)): g[1] = w; g[0].default_value = w * m.hell
        m.lampe_setzen(w1, .30 * (.8 * faktor(t, T1) + .2 * rest)); m.lampe_setzen(w2, .22 * (.8 * faktor(t, T2) + .2 * rest)); m.lampe_setzen(mond, 21. * (.24 + .76 * auge)); m.lampe_setzen(decke, 1.4 * (.55 + .45 * auge))
        k = .90 + .055 * math.sin(t * 5.3 + 1.) + .035 * math.sin(t * 11.9) + .03 * math.sin(t * 2.1); m.lampe_setzen(kl_, .045 * k); khg[1] = 1.5 * k * (.35 + .65 * (1 - rest)); khg[0].default_value = khg[1] * m.hell; flg[1] = 42. * k; flg[0].default_value = flg[1] * m.hell
        fo.scale = (ks * 1.5 * (1 - .05 * math.sin(t * 5.3)), ks * 1.5, ks * 1.5 * (.95 + .10 * k + .05 * math.sin(t * 7.7))); fo.rotation_euler = (.05 * math.sin(t * 3.1), .09 * math.sin(t * 2.3 + .5), 0)
        for w_, lo, i in NEB: w_.default_value = t * .07 + i * 3.; lo.default_value = (-t * (.010 + .004 * i), 0, 0)
        for w_, lo, i in RAU: w_.default_value = t * .22 + 5. * i; lo.default_value = (0., -t * .16, 0.)
        for lo, v, i in FLO: lo.default_value = (-t * .009 + i * .37, -t * v + i * .21, 0.)      # Muster liegt gespiegelt (−z), minus = die Flocken fallen
    for w_, lo, i in NEB: m.vals += [(w_, 'default_value'), (lo, 'default_value')]
    for w_, lo, i in RAU: m.vals += [(w_, 'default_value'), (lo, 'default_value')]
    for lo, v, i in FLO: m.vals.append((lo, 'default_value'))
    m.bewegung = bewegung
    def weich(t): return t if 0 <= t <= 6 else (-1.6 * math.tanh(-t / 1.6) if t < 0 else 6 + 1.6 * math.tanh((t - 6) / 1.6))
    def nah(t): u = weich(t); p = (.004 - .004 * u, .055 + .021 * u, .360 + .0016 * u); return p, (p[0] + .078 - .001 * u, p[1] + 1., p[2] + .050 + .002 * u), 28.
    m.kam['nah'] = nah; m.kam['innen'] = lambda t: ((0, .02, .37), (.05, 1.02, .42), 34.); m.kam['kerze'] = lambda t: (tuple(kp + rich * .36), tuple(kp), 43.5); m.pose(0.); return m
