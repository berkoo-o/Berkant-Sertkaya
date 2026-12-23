"""Feuerwerk aus echten Flugbahnen: Jeder Funke fliegt mit Luftwiderstand und Schwerkraft, seine Spur ist ein dünner, rein additiver Leuchtschlauch.
Alles hängt nur von der Zeit ab (kein Bild braucht das vorige). wand=(x, seite): unsichtbare Wand, an der die Funken abprallen."""
from bahn_teile import *
ERDB = 9.81

def glut_mat(name='glut', st=1.):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    o = N.new('ShaderNodeOutputMaterial'); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'glut'; e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = st
    L.new(a.outputs['Color'], e.inputs[0]); t = N.new('ShaderNodeBsdfTransparent'); s = N.new('ShaderNodeAddShader'); L.new(e.outputs[0], s.inputs[0]); L.new(t.outputs[0], s.inputs[1]); L.new(s.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; return m
def punkt_mat(name='punktschein', hart=2.6):
    """Leuchtpunkt: Farbe aus dem Attribut, weicher Abfall aus den UV-Koordinaten"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    o = N.new('ShaderNodeOutputMaterial'); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'glut'; uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; g = N.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    L.new(uv.outputs[0], g.inputs[0]); p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = hart; L.new(g.outputs[1], p.inputs[0])
    e = N.new('ShaderNodeEmission'); L.new(a.outputs['Color'], e.inputs[0]); L.new(p.outputs[0], e.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); s = N.new('ShaderNodeAddShader'); L.new(e.outputs[0], s.inputs[0]); L.new(t.outputs[0], s.inputs[1]); L.new(s.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; return m

def bahn(P0, V0, K, dt, wand=None, daempf=.5, boden=None, g=ERDB, glas=None):
    """Ort nach dt Sekunden (N×Q): lineare Luftreibung K, Schwerkraft; an der Wand gespiegelt und gebremst"""
    e = np.exp(-K * dt); s = (1 - e) / K; x = P0[..., 0] + V0[..., 0] * s; y = P0[..., 1] + V0[..., 1] * s; z = P0[..., 2] + V0[..., 2] * s - g / K * (dt - s)
    if wand is not None:
        xw, seite = wand; d = (x - xw) * seite; x = xw + seite * np.where(d < 0, -d * daempf, d)
    if boden is not None: h = z - boden; z = boden + np.where(h < 0, -h * .30, h)
    if glas is not None:          # Glaskugel (Mitte, Halbmesser): Funken gleiten innen am Glas entlang
        c, R_ = glas; d = np.stack([x - c[0], y - c[1], z - c[2]], -1); l = np.linalg.norm(d, axis=-1, keepdims=True); d *= np.minimum(1, R_ / np.maximum(l, 1e-6)); x, y, z = d[..., 0] + c[0], d[..., 1] + c[1], d[..., 2] + c[2]
    return np.stack([x, y, z], -1)

class Funken:
    """N Funken mit eigener Geburt T0, Lebensdauer, Reibung, Farbe (linear, N×3), Schlauchradius und Spurlänge in Sekunden"""
    def __init__(self, name, P0, V0, T0, LEBEN, K, COL, R, SPUR, wand=None, daempf=.5, boden=None, q=12, g=ERDB, funkeln=.0, kopf=2.2, schein=11., scheinst=.05, seed=1, weiss=.35, abkling=1.6, vor=0., glas=None):
        self.skal = 1.; self.P0, self.V0 = np.asarray(P0, float)[:, None, :], np.asarray(V0, float)[:, None, :]; n = self.n = len(P0); f = lambda a: np.broadcast_to(np.asarray(a, float), (n,)).copy()
        self.T0, self.L, self.K, self.R, self.S = f(T0), f(LEBEN), f(K)[:, None], f(R), f(SPUR); self.C = np.broadcast_to(np.asarray(COL, float), (n, 3)).copy(); self.q = q; self.glas = glas; self.wand, self.daempf, self.boden, self.g = wand, daempf, boden, g
        self.vor = vor; self.funkeln, self.kopf, self.schein, self.scheinst, self.weiss, self.abkling = funkeln, kopf, schein, scheinst, weiss, abkling; r = np.random.default_rng(seed); self.ph = r.uniform(0, 100, n)
        # Schläuche: q Ringe mit je 3 Ecken
        i, j, k = np.meshgrid(np.arange(n), np.arange(q - 1), np.arange(3), indexing='ij'); a = i * q * 3 + j * 3; F = np.stack([a + k, a + (k + 1) % 3, a + 3 + (k + 1) % 3, a + 3 + k], -1).reshape(-1, 4)
        self.me = me = bpy.data.meshes.new(name); nv = n * q * 3; me.vertices.add(nv); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4)); me.update()
        me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.materials.append(glut_mat()); self.at = me.attributes.new('glut', 'FLOAT_COLOR', 'POINT'); self.o = link(bpy.data.objects.new(name, me))
        # Leuchtpunkt je Funke: Quadrat zur Kamera
        self.mp = mp = bpy.data.meshes.new(name + '_p'); mp.vertices.add(n * 4); mp.loops.add(n * 4); mp.polygons.add(n); mp.loops.foreach_set('vertex_index', np.arange(n * 4)); mp.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4)); mp.update()
        uv = mp.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.tile(np.array([-1, -1, 1, -1, 1, 1, -1, 1], float), n)); mp.materials.append(punkt_mat()); self.ap = mp.attributes.new('glut', 'FLOAT_COLOR', 'POINT'); self.p = link(bpy.data.objects.new(name + '_p', mp))
        for o in (self.o, self.p): o.visible_shadow = False; o.visible_diffuse = False
    def setze(self, t, cam):
        n, q = self.n, self.q; a = t - self.T0; lebt = (a > 0) & (a < self.L); u = np.clip(a / self.L, 0, 1); sp = np.linspace(0, 1, q)[None, :]
        dt = np.clip(a[:, None] - sp * self.S[:, None], 0, None); X = bahn(self.P0, self.V0, self.K, dt, self.wand, self.daempf, self.boden, self.g, self.glas)
        # Querrichtungen zur Blickachse, damit der Schlauch immer gleich breit wirkt
        c = np.array(cam.matrix_world.translation if cam.parent else cam.location); T = np.gradient(X, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; B = X - c; B /= np.linalg.norm(B, axis=2, keepdims=True); S1 = np.cross(T, B); l = np.linalg.norm(S1, axis=2, keepdims=True); S1 = np.where(l > 1e-3, S1 / (l + 1e-9), np.array([1., 0, 0])); S2 = np.cross(S1, T)
        rad = (self.R * self.skal * lebt)[:, None] * (1 - .80 * sp ** 1.2) * np.where(dt > 0, 1, 0.); w = np.array([0, 2 * np.pi / 3, 4 * np.pi / 3]); V = X[:, :, None, :] + rad[:, :, None, None] * (np.cos(w)[None, None, :, None] * S1[:, :, None, :] + np.sin(w)[None, None, :, None] * S2[:, :, None, :])
        self.me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        h = (1 - u) ** self.abkling * np.clip(a / .03, 0, 1) * lebt
        if self.funkeln: h = h * (1 - self.funkeln * (.5 + .5 * np.sin(a * 62 + self.ph)) * ss_(.35, .8, u))
        heiss = np.clip(self.weiss * (1 - sp) ** 5, 0, 1)[:, :, None]; C = self.C[:, None, :] * (1 - heiss) + self.C.max(1)[:, None, None] * np.array([1., .93, .82]) * heiss; I = h[:, None] * ((1 - sp) ** 1.7 * 1 + self.kopf * (1 - sp) ** 9); col = np.concatenate([C * I[:, :, None], np.ones((n, q, 1))], 2)
        self.at.data.foreach_set('color', np.repeat(col, 3, 1).astype(np.float32).ravel()); self.me.update(); self.me.update_tag()
        M_ = np.array(cam.matrix_world.to_3x3() if cam.parent else cam.rotation_quaternion.to_matrix() if cam.rotation_mode == 'QUATERNION' else cam.rotation_euler.to_matrix()); r_, u_ = M_[:, 0], M_[:, 1]; rp = (self.R * self.skal * lebt * self.schein)[:, None, None]; H = X[:, 0][:, None, :] + M_[:, 2][None, None, :] * rp * self.vor
        Q_ = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float); self.mp.vertices.foreach_set('co', (H + rp * (Q_[None, :, 0:1] * r_ + Q_[None, :, 1:2] * u_)).astype(np.float32).ravel())
        cp = np.concatenate([self.C * (h * self.scheinst * self.kopf)[:, None], np.ones((n, 1))], 1); self.ap.data.foreach_set('color', np.repeat(cp, 4, 0).astype(np.float32).ravel()); self.mp.update(); self.mp.update_tag()
def ss_(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def lin(h): return np.array(srgb(h)[:3])

def kugel(n, seed=1, streu=.06, ring=False):
    """n Richtungen gleichmäßig auf der Kugel (goldene Spirale) mit etwas Unruhe"""
    r = np.random.default_rng(seed); i = np.arange(n) + .5; z = 1 - 2 * i / n; w = np.pi * (1 + 5 ** .5) * i; s = np.sqrt(1 - z * z); D = np.stack([s * np.cos(w), s * np.sin(w), z], 1); D += r.normal(size=(n, 3)) * streu; D /= np.linalg.norm(D, axis=1, keepdims=True); return D * r.normal(1, .035, (n, 1))

class Schuss:
    """Ein Feuerwerkskörper am Himmel: Aufstieg mit goldenem Schweif, Blitz, Kugel aus Leuchtspuren, Nachglühen; mit passender Lampe für die Umgebung"""
    def __init__(self, name, start, ort, t0, radius=11., n=150, farbe='#ffb347', farbe2=None, art='chrys', leben=1.9, st=9., wand=None, steig=1.05, licht=60000., seed=1, r=.028, lampe=True, spur=.42, glas=None):
        s = np.array(start, float); o = np.array(ort, float); self.t0, self.ort, self.leben = t0, o, leben; r_ = np.random.default_rng(seed); K = {'chrys': 3.1, 'weide': 1.9, 'brokat': 2.3, 'ring': 3.1}[art]; g = {'chrys': 1., 'weide': 1.35, 'brokat': 1.2, 'ring': 1.}[art]
        D_ = kugel(n, seed); V = D_ * radius * K * 1.04; L_ = leben * r_.uniform(.82, 1.08, n) * g; C = np.repeat(lin(farbe)[None], n, 0) * st
        if farbe2: m = r_.random(n) < .36; C[m] = lin(farbe2) * st; V[m] *= .60
        self.F = [Funken(name + '_k', np.repeat(o[None], n, 0), V, t0, L_, K, C, r, {'chrys': spur, 'weide': .95, 'brokat': .70, 'ring': .3}[art], wand=wand, glas=glas, q=16 if art != 'chrys' else 12, funkeln={'chrys': .5, 'weide': .35, 'brokat': .8, 'ring': .3}[art], seed=seed, abkling={'chrys': 1.35, 'weide': 1.1, 'brokat': 1.15, 'ring': 1.3}[art])]
        if steig:       # Aufstieg: heller Kopf und herabrieselnde Funken entlang der Bahn
            m = 90; te = np.sort(r_.uniform(0, 1, m)); weg = lambda u: s + (o - s) * (1 - (1 - u[:, None]) ** 1.7); P = weg(te); vv = (o - s) / steig * 1.7 * (1 - te[:, None]) ** .7 * .10; V2 = vv + r_.normal(size=(m, 3)) * .55; self.F.append(Funken(name + '_s', P, V2, t0 - steig + te * steig, r_.uniform(.25, .7, m), 2.6, lin('#ffb868') * st * 1.1, r * .55, .10, q=6, funkeln=.6, seed=seed + 5, schein=5))
        self.licht = licht; self.lampe = None
        if lampe:
            l = bpy.data.lights.new(name + '_l', 'POINT'); l.color = tuple((lin(farbe) / lin(farbe).max() * .75 + .25)); l.shadow_soft_size = radius * .45; ob = link(bpy.data.objects.new(name + '_l', l)); ob.location = o + (np.array([radius * .35 * wand[1], 0, 0]) if wand else 0); self.lampe = l
    def staerke(self, t):
        a = t - self.t0
        if a < 0 or a > self.leben * 1.3: return 0.
        return self.licht * (min(1, a / .04) * (.95 * math.exp(-a / .16) + .55 * math.exp(-a / (self.leben * .42)))) * (1 - ss(self.leben * .9, self.leben * 1.3, a))
    def setze(self, t, cam):
        for f in self.F: f.setze(t, cam)
        if self.lampe: self.lampe.energy = self.staerke(t)
