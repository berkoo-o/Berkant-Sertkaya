# Machbarkeitsprobe: ein dreistöckiges Amt sackt zusammen. python/blender probe1.py <ordner> <breite> <spp> <bilder…|anim a b schritt>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
from bruch import *
out, w, spp = A[0], int(A[1]), int(A[2]); os.makedirs(out, exist_ok=True); FPS = 50; NB = 170
s = reset(w, round(w * 16 / 9), spp, FPS); s.cycles.denoising_prefilter = 'FAST'; s.cycles.transparent_max_bounces = 40
nt_, bg_ = world('park', .55, 2.2)
lp = nt_.nodes.new('ShaderNodeLightPath'); b2 = nt_.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = srgb('#dfe6ea'); b2.inputs[1].default_value = .95; mxw = nt_.nodes.new('ShaderNodeMixShader')
nt_.links.new(lp.outputs['Is Camera Ray'], mxw.inputs[0]); nt_.links.new(bg_.outputs[0], mxw.inputs[1]); nt_.links.new(b2.outputs[0], mxw.inputs[2]); nt_.links.new(mxw.outputs[0], next(n for n in nt_.nodes if n.type == 'OUTPUT_WORLD').inputs[0])
putz = mat('putz', '#e7dcc6', .82, bump=.25, bscale=90); beton = mat('beton', '#a89f92', .92, bump=.5, bscale=40); ziegel = mat('ziegel', '#b4553c', .9, bump=.5, bscale=50); glas = mat('glas', '#35566b', .06, metal=.0, coat=1.); rahm = mat('rahmen', '#f4f1ea', .5)
rot = mat('rot', '#e01e2b', .4, coat=.3); asph = mat('asphalt', '#54565a', .9, bump=.3, bscale=160); geh = mat('gehweg', '#c9c4ba', .85, bump=.2, bscale=120); gras = mat('gras', '#8fae5d', .95, bump=.6, bscale=70); holz = mat('holz', '#c79a63', .5, coat=.2, noise=.1); weiss = mat('weiss', '#f3f0e8', .6)
# Platte mit Straße
platte = box('platte', (13, 13, .5), (0, 0, -.33), holz, .06); wiese = box('wiese', (12.6, 12.6, .08), (0, 0, -.04), gras, .02)
geh1 = box('gehweg', (6.4, 5.0, .05), (0, .2, .005), geh, .015); str1 = box('strasse', (12.6, 1.7, .03), (0, -3.6, .012), asph)
for i in range(-6, 7): box('strich', (.5, .05, .004), (i * .95, -3.6, .03), weiss)
bz = .03
# Gebäude: 3 Geschosse, 5 x 2 Achsen
B = Bau(3); X0, X1, Y0, Y1 = -2.1, 2.1, -1.2, 1.4; H = .95; d = .13
for g in range(3):
    z0 = bz + g * H; z1 = z0 + H - .09; ti = 3 if g == 0 else None
    B.wand((X0, Y0), (X1, Y0), z0, z1, d, 7, putz, ziegel, glas, rahm, ti); B.wand((X0, Y1), (X1, Y1), z0, z1, d, 7, putz, ziegel, glas, rahm)
    B.wand((X0, Y0 + d / 2), (X0, Y1 - d / 2), z0, z1, d, 4, putz, ziegel, glas, rahm); B.wand((X1, Y0 + d / 2), (X1, Y1 - d / 2), z0, z1, d, 4, putz, ziegel, glas, rahm)
    for xi in (-.7, .7): B.quader((xi - .04, Y0 + d, z0), (xi + .04, Y1 - d, z1), putz, ziegel, 10, 'innen')
    e = .05 if g < 2 else .12; B.decke((X0 - e, Y0 - e, z1), (X1 + e, Y1 + e, z1 + .09), putz if g < 2 else weiss, beton, 46)
zt = bz + 3 * H
for a, b in (((X0 - .12, Y0 - .12, zt), (X1 + .12, Y0 - .02, zt + .16)), ((X0 - .12, Y1 + .02, zt), (X1 + .12, Y1 + .12, zt + .16)), ((X0 - .12, Y0 - .02, zt), (X0 - .02, Y1 + .02, zt + .16)), ((X1 + .02, Y0 - .02, zt), (X1 + .12, Y1 + .02, zt + .16))): B.quader(a, b, putz, ziegel, 9, 'attika')
for x in (-1.2, .3, 1.3): B.quader((x - .2, .2, zt), (x + .2, .6, zt + .24), weiss, beton, 3, 'dach')
print('Teile', len(B.teile), flush=True)
# Nachbarschaft: Häuser, Bäume, Laternen, Autos (nur Kulisse für die Probe)
rg = random.Random(4); FARB = ['#d98f6c', '#8fb0b8', '#e3c27a', '#b9c7a0', '#c98a86', '#dcd3c2']; dach = mat('dachz', '#9a4b3a', .8, bump=.6, bscale=30); dach2 = mat('dachg', '#5b6470', .7, bump=.4, bscale=30); laub = [mat('laub%d' % i, c, .95, bump=1., bscale=14) for i, c in enumerate(('#6f9a4a', '#86a84f', '#5d8a4e'))]; stamm = mat('stamm', '#6b4f39', .9); metall = mat('metall', '#3b4046', .4, metal=.6)
def haus(x, y, bx, by, h, k, dreh=0):
    m = mat('fassade%d' % k, FARB[k % 6], .85, bump=.2, bscale=80); box('haus', (bx, by, h), (x, y, h / 2), m, .015)
    me_ = bpy.data.meshes.new('dach'); u, v, hh = bx / 2 + .08, by / 2 + .08, .55; me_.from_pydata([(-u, -v, 0), (u, -v, 0), (u, v, 0), (-u, v, 0), (-u, 0, hh), (u, 0, hh)], [], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]); me_.materials.append(dach if k % 2 else dach2); link(bpy.data.objects.new('dach', me_)).location = (x, y, h)
    n = max(2, round(bx / .55))
    for g_ in range(int(h / .8)):
        for i in range(n):
            for sy in (-1, 1): X_ = x - bx / 2 + (i + .5) * bx / n; box('f', (.26, .03, .36), (X_, y + sy * by / 2, .45 + g_ * .8), rahm); box('f', (.21, .036, .31), (X_, y + sy * by / 2, .45 + g_ * .8), glas)
for i, (x, y, bx, by, h) in enumerate(((-4.7, 1.0, 1.5, 1.8, 1.7), (-4.6, 4.6, 1.8, 1.6, 2.4), (-1.9, 4.9, 1.9, 1.5, 1.7), (.9, 4.8, 1.7, 1.6, 2.5), (3.9, 4.7, 2.0, 1.6, 1.7), (4.8, 1.2, 1.5, 2.0, 2.5))): haus(x, y, bx, by, h, i)
def baum(x, y, g):
    cyl('stamm', .05 * g, .6 * g, (x, y, .3 * g), stamm, verts=12)
    for _ in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=.34 * g * rg.uniform(.7, 1.1), subdivisions=3, location=(x + rg.uniform(-.2, .2) * g, y + rg.uniform(-.2, .2) * g, (.75 + rg.uniform(0, .35)) * g)); o_ = bpy.context.object; o_.data.materials.append(laub[rg.randrange(3)])
        for v_ in o_.data.vertices: v_.co *= rg.uniform(.9, 1.1)
for x, y, g in ((-5.6, -1.6, 1.1), (-3.6, -2.1, .8), (3.6, -2.2, .9), (5.4, -1.5, 1.2), (-5.4, -5.4, 1.1), (-2.7, -5.6, .9), (.4, -5.5, 1.1), (3.1, -5.3, .85), (5.5, -5.6, 1.1), (-3.2, 3.0, 1.), (2.6, 3.1, .9), (5.7, 3.1, 1.)): baum(x, y, g)
for x in (-4.4, -1.4, 1.6, 4.6): cyl('mast', .022, 1.5, (x, -2.62, .75), metall, verts=12); box('arm', (.03, .36, .03), (x, -2.78, 1.5), metall); box('kopf', (.07, .16, .035), (x, -2.95, 1.48), weiss)
def auto(x, y, c, r):
    m = mat('lack' + c, c, .25, coat=1.); e = [box('a1', (.98, .42, .17), (0, 0, .18), m, .05), box('a2', (.54, .37, .17), (-.03, 0, .33), glas, .05), box('a3', (.46, .36, .02), (-.03, 0, .42), m, .008)] + [cyl('rad', .085, .06, (sx * .3, sy * .2, .085), asph, (math.pi / 2, 0, 0), 20) for sx in (-1, 1) for sy in (-1, 1)]
    for o_ in e: o_.location = Vector((x + o_.location.x * r, y + o_.location.y, o_.location.z + .025))
auto(-3.1, -4.02, '#d8dadd', 1); auto(1.0, -3.18, '#2f6f9f', -1); auto(4.2, -4.02, '#e0b23c', 1)
# Einsturz: das Erdgeschoss gibt von links nach rechts nach, die oberen Stockwerke folgen kurz danach
def start(o):
    c = Vector(o['heim']); stock = int((c.z - bz) / H); return .30 + (c.x - X0) / 4.2 * .34 + stock * .10 + (0 if o['g'] != 'dach' else .05)
boden = [box('b0', (12.6, 12.6, .4), (0, 0, -.17), geh)]; boden[0].hide_render = True
for o in B.teile: o['t0'] = start(o)
cache = f'{out}/lagen.npz'
if os.path.exists(cache): XX = np.load(cache)['x']
else: XX = physik(B, boden, start, FPS, NB, kleber=(.55, float(os.environ.get('KLEB', '3')), .95)); np.savez_compressed(cache, x=XX)
ablegen(B, XX)
# Staub: Kameraflächen mit weichem Rauschen, entstehen dort, wo Stücke aufschlagen
sm = bpy.data.materials.new('staub'); nt, b = nodes(sm); N = nt.nodes; L = nt.links; b.inputs['Base Color'].default_value = srgb('#cdbfa8'); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
tc = N.new('ShaderNodeTexCoord'); oi = N.new('ShaderNodeObjectInfo'); no = N.new('ShaderNodeTexNoise'); no.noise_dimensions = '4D'; no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], no.inputs['Vector']); mw = N.new('ShaderNodeMath'); mw.operation = 'MULTIPLY'; mw.inputs[1].default_value = 40; L.new(oi.outputs['Random'], mw.inputs[0]); L.new(mw.outputs[0], no.inputs['W'])
le = N.new('ShaderNodeVectorMath'); le.operation = 'LENGTH'; L.new(tc.outputs['Object'], le.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs['From Min'].default_value = 1; mr.inputs['From Max'].default_value = .1; L.new(le.outputs['Value'], mr.inputs['Value'])
mn = N.new('ShaderNodeMapRange'); mn.inputs['From Min'].default_value = .36; mn.inputs['From Max'].default_value = .68; L.new(no.outputs[0], mn.inputs['Value']); m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(mr.outputs[0], m1.inputs[0]); L.new(mn.outputs[0], m1.inputs[1]); m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(m1.outputs[0], m2.inputs[0]); L.new(oi.outputs['Alpha'], m2.inputs[1]); L.new(m2.outputs[0], b.inputs['Alpha'])
rng = random.Random(5); PUFF = []; me = bpy.data.meshes.new('puff'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(sm)
Vv = np.zeros(XX.shape[:2]); Vv[1:] = np.linalg.norm(np.diff(XX[:, :, :3], axis=0), axis=2) * FPS; hits = [(f, i) for i in range(XX.shape[1]) for f in range(2, NB - 1) if Vv[f, i] > 2.2 and Vv[f + 1, i] < .55 * Vv[f, i]]; rng.shuffle(hits)
riss = [(max(2, round(o['t0'] * FPS)) + 2, i) for i, o in enumerate(B.teile) if o['g'] in ('wand', 'decke') and XX[0, i, 1] < .4]; rng.shuffle(riss)
for f, i in hits[:190] + riss[:40]:
    p = XX[f, i, :3]; o = link(bpy.data.objects.new('puff', me)); o.visible_shadow = False; a = Vector((p[0], p[1] - .1, 0)); r = a.normalized() if a.length > .1 else Vector((0, -1, 0))
    PUFF.append((o, f, Vector(p), r * rng.uniform(.5, 1.6), rng.uniform(.30, .72), rng.random() * 6, rng.uniform(1.1, 2.3)))
print('Aufschläge', len(hits), flush=True)
# Licht und Kamera
sun = bpy.data.lights.new('sonne', 'SUN'); sun.energy = 3.4; sun.angle = .03; sun.color = (1, .90, .76); so = link(bpy.data.objects.new('sonne', sun)); so.rotation_euler = (math.radians(52), 0, math.radians(-38))
cam = camera(50, 1.0)
def pose(f):
    t = f / FPS; k = ss(0, 3.4, t); look(cam, (lerp(-6.4, -4.6, k), lerp(-14.2, -12.6, k), lerp(6.2, 4.6, k)), (-.15, -.2, lerp(1.0, .75, k)), focus=(0, -1.2, .9))
    for o, f0, p, v, r, ro, le_ in PUFF:
        u = (f - f0) / FPS; k = cl(u / le_); o.hide_render = u < 0 or k >= 1; q = 1 - math.exp(-2.2 * max(0, u)); o.location = p + v * q * .9 + Vector((0, 0, .05 + .55 * q)); s_ = r * (.5 + 1.9 * q); o.scale = (s_, s_, s_); o.color = (1, 1, 1, .34 * ss(0, .10, u) * (1 - ss(.25, 1, k)))
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = cam.rotation_quaternion @ Euler((0, 0, ro + .3 * u)).to_quaternion()
if A[3] == 'anim': F = list(range(int(A[4]), int(A[5]), int(A[6])))
else: F = [int(x) for x in A[3:]]
for f in F:
    p = f'{out}/f{f:04d}.png'
    if os.path.exists(p): continue
    s.frame_set(f + 1); pose(f); print('F', f, round(render(p), 1), flush=True)
