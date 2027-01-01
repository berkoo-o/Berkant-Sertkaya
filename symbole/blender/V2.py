# Video 2 „Kühlschrank“ in voller Länge: Die Kamera steht im Kühlschrank und fährt von Fach zu Fach, am Ende geht die Tür zu und beim Loop wieder auf.
from stationen import *
import stationen; stationen.FH = 5.6
DUR = T; HO = 6.4; B, TI = 6.2, 5.2          # Fachhöhe, Breite, Tiefe
FA = [0, -1, -2, -3, -4, -5, -6]             # Fach je Station (jede Station hat ihr eigenes)
def kuehl(r):
    nt, bg = world('apartment', .85, 2.5); weiss = mat('innen', '#eef2f4', .32, coat=.35); kante = mat('kante', '#cfd6da', .3, coat=.4); alu = brushed('alu', '#c9ced3', .24, 0, .05); gl = glas_mat('glas', '#e2f4ee', .22, 1., 1.3)
    zo, zu = 1.35 * HO, -6 * HO - 1.6; zm, zh = (zo + zu) / 2, zo - zu
    for q in (-1, 1): box('wand', (.3, TI, zh), (q * (B / 2 + .15), TI / 2 - 1.4, zm), weiss, .06)
    box('decke', (B, TI, .3), (0, TI / 2 - 1.4, zo), weiss, .05); box('unten', (B, TI, .3), (0, TI / 2 - 1.4, zu), weiss, .05)
    led, lb = emis('led', '#f3fbff', 0.); [box('led', (.10, .10, zh - 1), (q * (B / 2 - .06), 3.05, zm), led, .03) for q in (-1, 1)]
    for k in range(8):
        z = HO - HO * k
        box('boden', (B - .1, TI - .7, .07), (0, TI / 2 - 1.5, z - .035), gl, .015); box('profil', (B - .08, .10, .18), (0, TI - 1.88, z - .05), alu, .03); box('profil2', (B - .08, .08, .12), (0, -1.16, z - .045), alu, .03)
        for q in (-1, 1): box('auflage', (.12, TI - .6, .10), (q * (B / 2 - .05), TI / 2 - 1.5, z - .13), kante, .03)
    LA = []
    for q in (-1, 1): a = area('ledl', (q * (B / 2 - .16), 2.9, 2.2), (0, .4, 1.6), .25, 0, (.92, .98, 1.), 6.6); a.visible_glossy = False; LA.append(a)
    a = area('topl', (0, -.2, 5.7), (0, .4, 0), 3.4, 0, (.95, .98, 1.), 2.4); a.visible_glossy = False; LA.append(a); a = area('vorn', (.8, -8.5, 3.6), (0, 0, 1.8), 3.5, 0, (1, .98, .95)); a.visible_glossy = False; LA.append(a)
    # Tür rechts angeschlagen, ein Türfach mit Flaschen je Etage
    T0 = empty('tuer', (B / 2 + .2, TI - 1.35, 0)); tr = mat('tuer', '#e9eef0', .32, coat=.35); parent(box('tb', (B + .5, .55, zh), (-(B + .5) / 2, .30, zm), tr, .10), T0); parent(box('dicht', (B + .2, .10, zh - .3), (-(B + .5) / 2, -.02, zm), mat('dicht', '#9aa3a8', .6), .04), T0)
    klar = mat('fach', '#dff1f7', .08, coat=.8); nodes(klar)[1].inputs['Alpha'].default_value = .30; FC = ['#b3261e', '#2f7d3b', '#e7a21a', '#8a4b22', '#1f5fae', '#d9642b', '#f2efe6']; FM = [mat(f'fl{i}', c, .22, coat=.7) for i, c in enumerate(FC)]; et = [('KETCHUP', '#b3261e'), ('SAFT', '#d9642b'), ('SOSSE', '#8a4b22'), ('DRESSING', '#2f7d3b')]; EM = []
    for t, c in et: a = Art(140, 34, '#fbf6ea', 5); [track(a, 140 * q, 21, t, 11, c, -.03, IT8, 'ms') for q in (.25, .75)]; EM.append(print_mat('et' + t, a, .45, .15))
    for k in range(-1, 7):
        for dz in (.7, 3.9):
            z = -HO * k + dz; parent(box('fach', (B - .5, .06, .75), (-(B + .5) / 2, -1.0, z + .38), klar, .02), T0); parent(box('fachb', (B - .5, 1.0, .07), (-(B + .5) / 2, -.5, z), klar, .02), T0); x = -.75
            while x > -(B - .9):
                q = r.uniform(.26, .38); hh = r.uniform(1.5, 2.2); i = r.randint(7); o = lathe('fl', [(0, 0), (q * .94, .0), (q, .05), (q, hh * .60), (q * .85, hh * .70), (q * .42, hh * .84), (q * .40, hh)], [FM[i]], 36); o.location = (x - q, -.5, z + .04); parent(o, T0); parent(cyl('k', q * .5, .24, (x - q, -.5, z + hh + .10), FM[(i + 2) % 7], bevel=.03), T0); e = parent(lathe('eti', [(q * 1.012, hh * .16), (q * 1.012, hh * .50)], [EM[r.randint(4)]], 36), o); e.rotation_euler = (0, 0, r.uniform(-.4, .4)); x -= 2 * q + r.uniform(.08, .25)
    # Küche draußen: warm und unscharf, folgt der Kamera in der Höhe
    KU = empty('kueche'); g = lambda *a, **k: parent(box(*a, **k), KU); g('kw', (40, .3, 40), (0, 22, 4), mat('kueche', '#caa27a', .6)); g('kb', (40, 24, .2), (0, 12, -9), mat('kb', '#7a5636', .35, coat=.3)); hz, h2 = mat('hz', '#f0e8da', .4), mat('hz2', '#38594f', .4); gm = mat('griff', '#c9a25a', .3, 1.)
    for i in range(8): g('ks', (2.7, 1.2, 3.8), (-10 + 2.8 * i, 21, 9), hz, .06); g('ku', (2.7, 1.6, 6.4), (-10 + 2.8 * i, 20.8, -2.2), h2, .06); g('gr', (.12, .12, .9), (-9.1 + 2.8 * i, 19.9, .1), gm, .04)
    g('kp', (24, 1.8, .3), (0, 20.6, 1.2), mat('kp', '#5a3b25', .3, coat=.4), .05); parent(cyl('topf', .8, 1.1, (-3.4, 20.3, 1.95), mat('topf', '#b3422f', .25, coat=.6), bevel=.06), KU); parent(cyl('vase', .35, 1.5, (4.2, 20.3, 2.1), mat('vase', '#e9dfcf', .4), bevel=.05), KU); [parent(cyl('dose', .42, .9 + .25 * i, (1.0 + 1.0 * i, 20.4, 1.8 + .12 * i), mat(f'ds{i}', ('#e0a020', '#d9d2c4', '#39664f')[i], .4, coat=.3), bevel=.04), KU) for i in range(3)]
    wl, _ = emis('lampe', '#ffc270', 14)
    for x in (-5.5, -1.2, 3.1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.55, location=(x, 15, 9.6)); o = bpy.context.object; o.data.materials.append(wl); parent(o, KU); g('kabel', (.04, .04, 8), (x, 15, 14.1), mat('kabel', '#222', .5) if False else gm)
    for nm, lo, zi, gr, en, c in (('kl', (-2, 12, 11), (0, 16, 2), 6, 2200, (1, .72, .42)), ('kf', (-3, 10, 5), (0, 1, 1), 3, 420, (1, .74, .46))): parent(area(nm, lo, zi, gr, en, c), KU)
    return T0, lb, LA, KU
def deko(r):
    """Kleinigkeiten in jedem Fach, hinten und am Rand, nie vor den Stationen"""
    zi = mat('zitrone', '#f6cf1c', .42, coat=.3, bump=.35, bscale=26); pr = [(0, -.52), (.07, -.50), (.12, -.43), (.27, -.32), (.36, -.12), (.37, .06), (.30, .27), (.15, .40), (.08, .46), (0, .48)]; pap = mat('paprika', '#c62a1c', .18, coat=.9); gu = mat('gurke', '#2f6b2f', .45, coat=.3, bump=.3, bscale=18); glm = mat('glasd', '#eef7fa', .05, coat=.9); nodes(glm)[1].inputs['Alpha'].default_value = .22; dm = mat('deckelr', '#b3261e', .3, coat=.5); mm = [mat('marm', '#8e1f3a', .25, coat=.5), mat('honig', '#d98a1a', .2, coat=.6), mat('oliv', '#6b7a2a', .4)]
    def glas_(x, y, z, i): parent_ = lathe('g', [(0, .02), (.36, .02), (.42, .08), (.42, 1.0), (.36, 1.1), (.36, 1.16)], [glm], 48); parent_.location = (x, y, z); q = lathe('gi', [(0, .05), (.36, .06), (.395, .12), (.395, .92), (0, .93)], [mm[i]], 48); q.location = (x, y, z); cyl('gd', .41, .20, (x, y, z + 1.24), dm, bevel=.03)
    def zit(x, y, z, a): o = lathe('zi', pr, [zi], 40); o.location = (x, y, z + .37); o.rotation_euler = (math.pi / 2, .2, a)
    ei = mat('ei', '#d9a77d', .55, bump=.06, bscale=90); pa = mat('pappe', '#8d9296', .9, bump=.3, bscale=40)
    for k, z in enumerate([-HO * i for i in range(7)]):
        glas_(-2.35, 2.45, z, k % 3); glas_(2.45, 2.55, z, (k + 1) % 3) if k % 2 else [zit(2.3, 2.3, z, .3), zit(1.75, 2.7, z, 1.5)]
        if k in (1, 4):
            box('eib', (1.9, 1.25, .30), (1.55 if k == 1 else -1.0, 2.5, z + .16), pa, .08)
            for i in range(6): o = lathe('ei', [(0, 0), (.15, .03), (.24, .16), (.25, .30), (.19, .48), (.09, .58), (0, .60)], [ei], 32); o.location = ((1.55 if k == 1 else -1.0) - .6 + .6 * (i % 3), 2.2 + .58 * (i // 3), z + .22)
        if k in (2, 5):
            o = bpy.ops.mesh.primitive_uv_sphere_add(radius=.52, location=(2.35, 1.9, z + .46), segments=48, ring_count=24); o = bpy.context.object; o.scale = (1, 1, .9); o.data.materials.append(pap); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; cyl('pst', .06, .3, (2.35, 1.9, z + 1.0), gu, (.2, .1, 0), 16, .02)
        if k in (0, 3): o = cyl('gurke', .22, 2.2, (-1.2, 2.95, z + .23), gu, (0, math.pi / 2, .12), 40, .12)
def build(w, h, spp):
    s = reset(w, h, spp); s.cycles.max_bounces = 7; s.cycles.transmission_bounces = 7; r = np.random.RandomState(2); T0, lb, LA, KU = kuehl(r); deko(r); S = [st_joghurt(), st_punkt(), st_dreieck('#1f7fc4', .34), st_strich(), st_glas(), st_oval(), st_frage()]; cam = camera(30, .20); LZ = [l.location.z for l in LA]
    for k, q in enumerate(S): q.r.location = (0, .55, FA[k] * HO)
    # Kamera je Station: (Ort Anfang, Ziel Anfang, Ort Ende, Ziel Ende), Höhen im Fach
    KA = [((.5, -7.9, 2.9), (.12, .5, 2.30), (.15, -7.2, 2.75), (.20, .5, 2.28)), ((-.6, -7.9, 2.8), (.10, .5, 2.13), (-.1, -7.2, 2.7), (.16, .5, 2.11)), ((.7, -8.0, 2.7), (.04, .5, 2.32), (.2, -7.3, 2.65), (.06, .5, 2.28)), ((-.6, -7.9, 2.9), (0, .5, 2.32), (.3, -7.2, 2.8), (0, .5, 2.30)), ((.7, -7.8, 3.3), (0, .5, 2.28), (.2, -7.3, 3.3), (0, .5, 2.26)), ((-.6, -8.0, 2.8), (.10, .5, 2.27), (.25, -7.4, 2.7), (.05, .5, 2.14)), ((.3, -8.1, 2.8), (0, .5, 2.55), (.5, -7.8, 2.8), (0, .5, 2.5))]
    NAH = [(5.30, 8.75, (.7, -6.5, 2.7), (.40, .5, 1.76)), (28.35, 31.62, (-.35, -6.1, 3.3), (0, .5, 1.92)), (46.35, 48.75, (-.6, -6.5, 2.6), (-.22, 0, 2.02))]; HB = T - 2.05, T - .55       # Fahrt zurück nach oben
    def kam(t):
        def p(k): a, b, c, d = [Vector(v) for v in KA[k]]; e = ST[k + 1] if k < 6 else T; u = cl((t - ST[k]) / (e - ST[k]), -.2, 1.2); z = Vector((0, 0, FA[k] * HO)); return a.lerp(c, u) + z, b.lerp(d, u) + z + Vector((0, 0, .22))
        k = max(i for i in range(7) if t >= ST[i]); P, Z = p(k); W = 1.0
        if k < 6: u = s5(ST[k + 1] - W, ST[k + 1] + .10, t); P2, Z2 = p(k + 1); P, Z = P.lerp(P2, u), Z.lerp(Z2, u)
        if k > 0: u = 1 - s5(ST[k] - W, ST[k] + .10, t); P2, Z2 = p(k - 1); P, Z = P.lerp(P2, u), Z.lerp(Z2, u)
        for a, b, p_, z_ in NAH: o = Vector((0, 0, FA[k] * HO)); u = s5(a, a + .75, t) * (1 - s5(b, b + .8, t)); P, Z = P.lerp(Vector(p_) + o + Vector((.10, .22, 0)) * (t - a), u), Z.lerp(Vector(z_) + o, u)
        A, B_ = Vector((.75, -8.0, 2.75)), Vector((-.1, .5, 2.42))
        if k == 6: u = s5(*HB, t); P, Z = P.lerp(A, u), Z.lerp(B_, u)
        if t < 1.6: u = s5(0, 1.6, t); P, Z = A.lerp(P, u), B_.lerp(Z, u)
        return P, Z
    def pose(t):
        t = t % T
        for k, q in enumerate(S): q.anim(t - T if k < 6 and t > ST[k + 1] + .9 else t); zeig(q.r, 1 if (abs(kam(t)[0].z - 2.8 - FA[k] * HO) < HO * 1.3 or k == 0) else 0)
        a = s5(.02, 1.15, t) * (1 - s5(T - .95, T - .10, t)); T0.rotation_euler = (0, 0, -1.52 * a + .03 * math.sin((t - 1.1) * 7) * ss(1.05, 1.2, t) * math.exp(-max(0, t - 1.1) * 4))
        on = ss(.12, .17, t) * (1 - .55 * ss(.20, .23, t) * (1 - ss(.27, .30, t))) * (1 - ss(T - .30, T - .16, t)); lb.inputs['Emission Strength'].default_value = 5.5 * on
        P, Z = kam(t)
        for l, z, e in zip(LA, LZ, (105, 105, 150, 120)): l.data.energy = e * on; l.location.z = z + P.z - 2.8
        KU.location = (0, 0, (P.z - 2.8) * .86); look(cam, P, Z, 0, (0, .1, P.z - .6))
    pose.mov = [o for q in S for o in [q.r] + q.mov] + LA + [T0, KU, cam]; pose.vals = [(lb.inputs['Emission Strength'], 'default_value'), (cam.data.dof, 'focus_distance')] + [(l.data, 'energy') for l in LA]; pose.cam = cam; return pose
