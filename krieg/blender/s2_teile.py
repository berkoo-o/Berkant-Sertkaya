# Teile für S2: Panzer in der Ferne, Bruchstücke der Fahrbahn, Krater, Staub, leuchtende Ringe der Sperren
from autobahn import *
from wege import Abstieg, RR, TIEF, REST, VF, LIN, BL, kopflampe
import json
from mathutils import Quaternion
def panzer_netz():
    """schlichter Kampfpanzer ohne Hoheitszeichen, Rohr nach −Y"""
    e = empty('panzer'); P = lambda o: parent(o, e); ol = M('panzer_oliv', '#565d3a', .6, bump=.15, bscale=6); du = M('panzer_dunkel', '#1c1e19', .75)
    P(loft('wanne', [[(x, y, z) for x, z in ((-1.55, .55), (1.55, .55), (1.72, 1.15), (1.72, z1), (-1.72, z1), (-1.72, 1.15))] for y, z1 in ((-3.7, 1.18), (-2.2, 1.62), (3.3, 1.66), (3.6, 1.3))], ol, smooth=False))
    for q in (-1, 1): P(box('kette', (.62, 7.0, .96), (q * 1.42, 0, .52), du, .30, 5)); P(box('schuerze', (.06, 5.8, .55), (q * 1.76, .1, .98), ol, .02)); [P(cyl('rolle', .33, .1, (q * 1.76, y, .40), du, (0, math.pi / 2, 0), 24, .02)) for y in np.linspace(-2.6, 2.6, 7)]; P(box('licht', (.2, .06, .14), (q * 1.1, -3.55, 1.28), leucht('scheinwerfer', '#fff3dc', 9), .02))
    P(loft('turm', [[(x * w, y, z) for x, z in ((-1.2, 1.66), (1.2, 1.66), (.95, 2.42), (-.95, 2.42))] for y, w in ((-1.9, .55), (-.9, 1.05), (1.3, 1.1), (2.1, .9))], ol, smooth=False)); P(cyl('rohr', .075, 5.2, (0, -4.2, 2.06), ol, (math.pi / 2, 0, 0), 20)); P(cyl('blende', .26, .6, (0, -1.9, 2.06), ol, (math.pi / 2, 0, 0), 24, .05)); P(cyl('luke', .34, .16, (.4, .4, 2.5), ol, verts=24, bevel=.03)); P(cyl('antenne', .012, 2.2, (-.7, 1.7, 3.5), du, verts=6)); return netz([e], 'panzer')
def platten(fb, dp, seed=4):
    """schneidet das Kraterfeld aus der Fahrbahn und füllt es mit passenden Bruchstücken; Koordinaten der Vorlage: Schacht bei (0, 2)"""
    J_ = json.load(open(f'{D}/s2_platten.json')); ox, oy = dp[0], dp[1] - 2.; be = fb.data.materials[0]; br = mat('bruch', '#a39c91', .9, noise=.22, nscale=5, bump=.9, bscale=22); mk = bpy.data.materials['markierung']; R1 = np.random.default_rng(seed); G = J_['region']; n = len(G)
    me = bpy.data.meshes.new('region'); me.from_pydata([(x + ox, y + oy, z) for z in (-1, 1) for x, y in G], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(be); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); rg = link(bpy.data.objects.new('region', me)); rg.hide_render = True; rg.visible_camera = False; b = fb.modifiers.new('r', 'BOOLEAN'); b.object = rg; b.solver = 'EXACT'; b.operation = 'DIFFERENCE'
    alt = bpy.data.objects['markierung']; bpy.data.objects.remove(alt); V, F = [], []
    for p in J_['linien']: k = len(V); V += [(x + ox, y + oy, .004) for x, y in p]; F.append(tuple(range(k, k + len(p))))
    m2 = bpy.data.meshes.new('markierung'); m2.from_pydata(V, [], F); m2.materials.append(mk); m2.update(); link(bpy.data.objects.new('markierung', m2)); O = []
    for q in J_['platten']:
        p = q['p']; k = len(p); V = [(x + ox, y + oy, 0.) for x, y in p] + [(x + ox, y + oy, -.30) for x, y in p]; F = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)]; I = [0] + [1] * (k + 1)
        for r in q['m']: a = len(V); V += [(x + ox, y + oy, .004) for x, y in r]; F.append(tuple(range(a, a + len(r)))); I.append(2)
        me = bpy.data.meshes.new('platte'); me.from_pydata(V, [], F); [me.materials.append(x) for x in (be, br, mk)]; me.polygons.foreach_set('material_index', I); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index < 2]); bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new('platte', me)); c = Vector((q['c'][0] + ox, q['c'][1] + oy, -.15)); d = Vector((c.x - dp[0], c.y - dp[1], 0)); rho = d.length; u = d.normalized(); f = 1 / (1 + .35 * q['a']); O.append(dict(o=o, c=c, rho=rho, vz=(8.6 * math.exp(-(rho / 3.3) ** 2) + 1.5) * R1.uniform(.72, 1.22), vh=u * (3.4 * math.exp(-(rho / 4.2) ** 2) + .25) * R1.uniform(.7, 1.3), ax=(u.cross(Vector((0, 0, 1))) + Vector((R1.normal(0, .25), R1.normal(0, .25), R1.normal(0, .12)))).normalized(), w=-(1.1 + 3.4 * math.exp(-(rho / 3.6) ** 2)) * R1.uniform(.6, 1.35) * (f + .35), dt=rho / 70.))
    return O
def platte_stellen(q, tau):
    """Lage eines Bruchstücks zur Zeit tau nach der Zündung (0 = unversehrte Straße)"""
    t = max(0., tau - q['dt']); o = q['o']; d = q['vh'] * t + Vector((0, 0, q['vz'] * t - 4.905 * t * t)); d.z = max(d.z, -.9 * min(1, t * 1.6)); R_ = Matrix.Rotation(q['w'] * t, 3, q['ax']); o.location = q['c'] + d - R_ @ q['c']; o.rotation_mode = 'QUATERNION'; r = R_.to_quaternion(); o.rotation_quaternion = r
def krater(dp, r=6.6, tief=1.7, seed=3):
    """Erdtrichter unter der Straße, bei unversehrter Fahrbahn unsichtbar"""
    R1 = np.random.default_rng(seed); m = mat('erde', '#5b4433', .95, noise=.35, nscale=2.4, bump=1., bscale=3.2); V, F = [(dp[0], dp[1], -.42 - tief)], []; n, k = 72, 16
    for i in range(1, k + 1):
        for j in range(n): a = TAU * j / n; q = r * i / k; z = -.42 - tief * (1 - (i / k) ** 1.7) + R1.normal(0, .07) * (1 - i / k + .15); V.append((dp[0] + q * math.cos(a), dp[1] + q * math.sin(a), min(z, -.36)))
    F += [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + (i - 1) * n + j, 1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i - 1) * n + (j + 1) % n) for i in range(1, k) for j in range(n)]; me = bpy.data.meshes.new('krater'); me.from_pydata(V, [], F); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); return link(bpy.data.objects.new('krater', me))
def brocken_netze(seed=9):
    R1 = np.random.default_rng(seed); m = bpy.data.materials['bruch']; O = []
    for k in range(3):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.5); [setattr(v, 'co', Vector((v.co.x * R1.uniform(.6, 1.2), v.co.y * R1.uniform(.6, 1.2), v.co.z * R1.uniform(.45, .9)))) for v in bm.verts]; me = bpy.data.meshes.new('brocken'); bm.to_mesh(me); bm.free(); me.materials.append(m); O.append(me)
    return O
def mono(K, t):
    """weiche Zahlenkurve ohne Überschwingen (Fritsch-Carlson) durch [(t, wert), …]"""
    if t <= K[0][0]: return K[0][1]
    if t >= K[-1][0]: return K[-1][1]
    n = len(K); d = [(K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0]) for i in range(n - 1)]; i = max(k for k in range(n - 1) if K[k][0] <= t)
    def m(j):
        if j in (0, n - 1): return 0.
        a, b = d[j - 1], d[j]
        if a * b <= 0: return 0.
        h0, h1 = K[j][0] - K[j - 1][0], K[j + 1][0] - K[j][0]; w0, w1 = 2 * h1 + h0, h1 + 2 * h0; return (w0 + w1) / (w0 / a + w1 / b)
    h = K[i + 1][0] - K[i][0]; x = (t - K[i][0]) / h; return K[i][1] * (2*x**3 - 3*x**2 + 1) + m(i) * h * (x**3 - 2*x**2 + x) + K[i + 1][1] * (-2*x**3 + 3*x**2) + m(i + 1) * h * (x**3 - x**2)
def rotschein(name, st=.95, deck=.8, hart=1.5, loch=.30):
    """roter Schein auf der Straße: deckt ab, statt nur aufzuhellen (bleibt satt rot); Deckkraft über „deck“"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.cycles.emission_sampling = 'NONE'; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; L.new(tc.outputs['Object'], g.inputs[0]); p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = hart; L.new(g.outputs[1], p.inputs[0]); lo = N.new('ShaderNodeMath'); lo.operation = 'LESS_THAN'; lo.inputs[1].default_value = 1 - loch; L.new(g.outputs[1], lo.inputs[0]); lm = N.new('ShaderNodeMath'); lm.operation = 'MULTIPLY'; L.new(p.outputs[0], lm.inputs[0]); L.new(lo.outputs[0], lm.inputs[1]); d = N.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; d.name = 'deck'; d.inputs[1].default_value = deck; L.new(lm.outputs[0], d.inputs[0]); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb('#ff0c05'); e.inputs[1].default_value = st; t = N.new('ShaderNodeBsdfTransparent'); lp = N.new('ShaderNodeLightPath'); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L.new(d.outputs[0], q.inputs[0]); L.new(lp.outputs['Is Camera Ray'], q.inputs[1]); mx = N.new('ShaderNodeMixShader'); L.new(q.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0]); return m, d
def ring_netz(r0=.60, r1=.72, n=72, z=.014):
    m, v = emis('sperring', '#ff0c05', 1.05); m.cycles.emission_sampling = 'NONE'; V = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for r in (r0, r1) for i in range(n)]; me = bpy.data.meshes.new('sperring'); me.from_pydata(V, [], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]); me.materials.append(m); me.update(); return me, v
def strahl_netz(r=.60, h=2.7, n=48):
    """senkrechter roter Lichtmantel über einem Schacht, nach oben auslaufend (nur für die Kamera, beleuchtet nichts)"""
    m = bpy.data.materials.new('sperrstrahl'); m.use_nodes = True; m.cycles.emission_sampling = 'NONE'; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0]); r_ = N.new('ShaderNodeMapRange'); r_.inputs['From Min'].default_value = 0.; r_.inputs['From Max'].default_value = h; r_.inputs['To Min'].default_value = 1.; r_.inputs['To Max'].default_value = 0.; L.new(sp.outputs[2], r_.inputs[0]); p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.8; L.new(r_.outputs[0], p.inputs[0]); d = N.new('ShaderNodeMath'); d.operation = 'MULTIPLY'; d.inputs[1].default_value = .50; L.new(p.outputs[0], d.inputs[0]); lp = N.new('ShaderNodeLightPath'); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L.new(d.outputs[0], q.inputs[0]); L.new(lp.outputs['Is Camera Ray'], q.inputs[1]); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = srgb('#ff0c05'); e.inputs[1].default_value = 1.0; t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(q.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    V = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for z in (.02, h) for i in range(n)]; me = bpy.data.meshes.new('sperrstrahl'); me.from_pydata(V, [], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * n); me.update(); return me
