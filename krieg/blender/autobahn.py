# Gemeinsame Welt für S1 und S2: Autobahn-Landeplatz in echter Größe im Abendlicht
from bahn_teile import *
from zeiten import *
def blick(cam, pos, wink, gier=0., roll=0.):
    """Kamera schaut in die Richtung Gier (0 = +Y, links positiv) und Neigung (0 = waagerecht, 90 = senkrecht nach oben, -90 = nach unten); ohne Sprung am Zenit"""
    a, g = math.radians(wink), math.radians(gier); f = Vector((-math.sin(g) * math.cos(a), math.cos(g) * math.cos(a), math.sin(a))); u = Vector((math.sin(g) * math.sin(a), -math.cos(g) * math.sin(a), math.cos(a))); r = f.cross(u); m = Matrix((r, u, -f)).transposed(); q = m.to_quaternion() @ Euler((0, 0, roll)).to_quaternion()
    if cam.rotation_mode == 'QUATERNION' and q.dot(cam.rotation_quaternion) < 0: q.negate()
    cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q; cam.location = pos
def kurve(keys, t):
    """weiche Zahlenkurve durch [(t, wert), …]"""
    return spline([(a, (b, 0, 0)) for a, b in keys], t).x
def landschaft(s, el, rot, dp, sonne=1.55, park=None, y0=-30, tiefe=5.2, ri=.30, wald=True, korridor=True, seed=11):
    R1 = np.random.default_rng(seed); su = himmel(el=el, rot=rot, staerke=.20, wolken=.8, aerosol=1.5, sonne=sonne, warm=(1., .60, .30)); W = type('W', (), {})(); W.su = su; W.R1 = R1
    gr = laubmat('gras', '#6d8a2d', '#a8ac4e'); L1 = laubmat('laub', '#4a6a21', '#8f9f3a'); L2 = laubmat('laub2', '#2c4724', '#4b6a33', .2); L3 = laubmat('laub3', '#7d7a26', '#b08a2c')
    fb = fahrbahn(y0, 700); fb.modifiers.new('s', 'SOLIDIFY').thickness = .3; bo = mat('boden', '#66702f', .95, bump=.3, bscale=.6); W.D = []
    lo = [cyl(f'loch{i}', .585, .8, d, fb.data.materials[0], verts=96) for i, d in enumerate(dp)]
    for o in lo: o.hide_render = True; o.hide_viewport = False; bm_ = fb.modifiers.new('b', 'BOOLEAN'); bm_.object = o; bm_.solver = 'EXACT'; bm_.operation = 'DIFFERENCE'
    for i, d in enumerate(dp): dk, sk = deckel(); dk.location = d; schacht(d, tiefe if i == 0 else 1.6, ri if i == 0 else .30); W.D.append((dk, sk))
    if park:
        a, b = park; asp = mat('asphalt', '#6e6b67', .85, noise=.10, nscale=.4, bump=.4, bscale=60); [flaeche('wiese', min(q * 15, q * 400), max(q * 15, q * 400), y0, a, -.03, bo) for q in (-1, 1)]; [flaeche('wieseb', min(q * 15, q * 400), max(q * 15, q * 400), b, 900, -.03, bo) for q in (-1, 1)]; [flaeche('wiesec', min(q * 47, q * 400), max(q * 47, q * 400), a, b, -.03, bo) for q in (-1, 1)]; [flaeche('park', min(q * 15, q * 47), max(q * 15, q * 47), a, b, -.004, asp) for q in (-1, 1)]
        viele('rollstreifen', [(min(q * 16, q * 46.6), max(q * 16, q * 46.6), y - .09, y + .09) for q in (-1, 1) for y in (a + .4, b - .4)], bpy.data.materials['markierung'], .003)
    else: [flaeche('wiese', min(q * 15, q * 400), max(q * 15, q * 400), y0, 900, -.03, bo) for q in (-1, 1)]
    flaeche('hinten', -15, 15, 700, 900, -.03, bo); g = [buschel_netz(i, m=gr, h=.26 + .08 * i) for i in (1, 2)]; P = [[], []]
    for i in range(26000):
        q = 1 if i % 2 else -1; y = -8 + 150 * R1.random() ** 1.7; x = 15.05 + 14 * R1.random() ** 1.5; r_, sc = R1.random() * 6.3, R1.uniform(.7, 1.5) * (1 + y / 160)
        if park and park[0] - .4 < y < park[1] + .4: x += 32.2
        P[i % 4 // 2].append((q * x, y, -.03, r_, sc))
    [streuen(f'rasen{i}', g[i], P[i]) for i in (0, 1)]
    B = [baum_netz(i, laub=(L1, L1, L3)[i - 1], H=12, B=8.4) for i in (1, 2, 3)] + [baum_netz(9, H=16, B=5.8, laub=L2, form='nadel', bl=.27, blaetter=6500)]; Q = [[] for _ in B]; dx = lambda y: 31 if park and park[0] - 8 < y < park[1] + 8 else 0
    for q in (-1, 1):
        for i in range(34): k_ = int(R1.random() * 3); y = 14 + i * 16 + R1.uniform(-3, 3); Q[k_].append((q * (25 + dx(y) + 5 * R1.random()), y, 0, R1.random() * 6.3, R1.uniform(.75, 1.15)))
        for i in range(330): k_ = int(R1.random() * 4); x = 38 + 70 * R1.random(); y = 30 + 620 * R1.random(); Q[k_].append((q * (x + dx(y)), y, 0, R1.random() * 6.3, R1.uniform(.8, 1.35)))
    for i in range(110): Q[int(R1.random() * 4)].append((R1.uniform(-90, 90), 720 + 60 * R1.random(), 0, R1.random() * 6.3, R1.uniform(.9, 1.4)))
    if korridor: sx, sy = su.x / math.hypot(su.x, su.y), su.y / math.hypot(su.x, su.y); frei = lambda x, y: abs((x + .9) * sy - (y - 7) * sx) > 13 or (x + .9) * sx + (y - 7) * sy < 8 or (x + .9) * sx + (y - 7) * sy > 175; Q = [[q for q in p if frei(q[0], q[1])] for p in Q]
    [streuen(f'baeume{i}', b, p) for i, (b, p) in enumerate(zip(B, Q))]; W.B = B
    lp = leitpfosten_netz(); [kopie(lp, (q * 14.2, y, 0)) for q in (-1, 1) for y in range(0, 500, 25) if not (park and park[0] < y < park[1])]; W.LA = []; lk = M('lampe', '#d8a21e', .5)
    for q in (-1, 1):
        for i in range(24): y = 8 + 14 * i; box('fuss', (.34, .34, .10), (q * 12.4, y, .05), lk, .03); m_, v_ = emis(f'rf{q}{i}', '#ffe2ae', 0.); cyl('glas', .10, .16, (q * 12.4, y, .18), m_, verts=20, bevel=.03); sm, sv = schein_mat(f'rs{q}{i}', '#ffcf86', 0., 2.6); W.LA.append((y, v_, sv, karte('schein', sm), (q * 12.4, y, .2)))
    return W
def lampen(W, t, cam, an):
    """Randfeuer: an(y) = Einschaltzeit"""
    for y, v_, sv, k_, p_ in W.LA: u = t - an(y); fl = ss(0, .10, u) * (1 + .6 * math.exp(-max(0, u) * 7)); v_.inputs['Emission Strength'].default_value = 14 * fl; sv.inputs[1].default_value = 2.6 * fl; zur_kamera(k_, p_, cam, .95 + y * .006)
def lampen_werte(W): return [k[3] for k in W.LA], [(l[2].inputs[1], 'default_value') for l in W.LA] + [(l[1].inputs['Emission Strength'], 'default_value') for l in W.LA]
def deckel_bewegung(dk, sk, dp, t, z0, z1, zu=None):
    """Schraube dreht sich heraus, Platte hebt sich und gleitet zur Seite (z0 … z1); mit zu=(a, b) geht es rückwärts"""
    if zu: t = z1 + .1 - (t - zu[0]) * (z1 + .1 - z0 + .55) / (zu[1] - zu[0]) if t >= zu[0] else z1 + 9
    d = z1 - z0; u = s5(z0 - .55, z0 + .10, t); sk.rotation_euler = (0, 0, -u * 4.2); h_ = s5(z0, z0 + .42 * d, t); w_ = s5(z0 + .25 * d, z1, t); dk.location = (dp[0] + 1.20 * w_, dp[1] + .10 * w_, dp[2] + .30 * h_ * (1 - .62 * s5(z0 + .62 * d, z1 + .05, t)) + .02 * h_); dk.rotation_euler = (.10 * h_ * (1 - w_), .16 * math.sin(math.pi * w_), .5 * w_)
def tower_netz():
    """mobiler Kontrollturm: olivgrüner Lastwagen mit verglaster Kabine und Antennen"""
    e = empty('tower'); P = lambda o: parent(o, e); ol = M('oliv', '#59603a', .55, bump=.1, bscale=8); du = M('oliv_d', '#33372a', .6); gl = M('scheibe_t', '#8fb0b4', .06, coat=1.); gum = M('reifen', '#131416', .85); al = M('alu_t', '#9aa1a7', .4, metal=1.)
    P(box('rahmen', (2.3, 8.0, .35), (0, 0, 1.05), du, .04)); P(box('kab', (2.4, 1.9, 2.0), (0, -3.6, 2.1), ol, .18)); P(box('front', (2.1, .06, .8), (0, -4.56, 2.5), gl, .05)); P(box('aufbau', (2.4, 5.2, 2.2), (0, .9, 2.35), ol, .08)); P(box('sockel', (2.0, 2.4, .9), (0, .6, 3.85), ol, .06)); P(box('glaskabine', (2.5, 2.9, 1.25), (0, .6, 4.9), gl, .06)); P(box('dach', (2.8, 3.2, .16), (0, .6, 5.62), ol, .05))
    [P(box('pf', (.09, .09, 1.3), (x * 1.24, .6 + y * 1.44, 4.9), ol, .01)) for x in (-1, 1) for y in (-1, 0, 1)]; [P(cyl('ant', .025, 3.2, (x, y, 7.2), al, verts=10)) for x, y in ((-1.1, 1.8), (1.0, -.6))]; P(cyl('leuchte', .14, .2, (0, .6, 5.8), leucht('rundum', '#ff8a1e', 14.), verts=20, bevel=.05)); [P(box('licht', (.28, .06, .18), (q * .85, -4.58, 1.45), leucht('scheinwerfer', '#fff3dc', 9), .03)) for q in (-1, 1)]
    for y in (-3.3, 1.6, 2.9): [P(cyl('rad', .52, .34, (q * 1.02, y, .52), gum, (0, math.pi / 2, 0), 36, .05)) for q in (-1, 1)]
    return netz([e], 'tower')
def licht_jet(J, name='landelicht', kraft=5200, kam=260.):
    """Landescheinwerfer: nur für die Kamera grell, die Straße beleuchtet ein eigener Strahler"""
    lm = bpy.data.materials[name]; lb = next(n_ for n_ in lm.node_tree.nodes if n_.type in ('EMISSION', 'BSDF_PRINCIPLED')); LV = lb.inputs['Strength'] if lb.type == 'EMISSION' else lb.inputs['Emission Strength']; LV.default_value = 0.; nl = lm.node_tree; lpk = nl.nodes.new('ShaderNodeLightPath'); mk = nl.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; mk.inputs[1].default_value = kam; nl.links.new(lpk.outputs['Is Camera Ray'], mk.inputs[0]); nl.links.new(mk.outputs[0], LV)
    if kraft: sl = bpy.data.lights.new('strahler', 'SPOT'); sl.energy = kraft; sl.color = (1., .90, .74); sl.spot_size = 1.1; sl.spot_blend = .9; sl.shadow_soft_size = .15; so = link(bpy.data.objects.new('strahler', sl)); so.parent = J; so.location = (0, -5.7, 1.0); so.rotation_euler = (math.radians(74), 0, math.pi)
