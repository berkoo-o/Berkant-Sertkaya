"""Führerschein, Stil 2: Die Kontrolle bei Nacht. Karte auf der nassen Motorhaube, Taschenlampe, Blaulicht im Hintergrund."""
from st_gem import *
def tropfen(n, seed, X, Y, frei, zf):
    r = rng(seed); V, F = [], []; nu, nv = 10, 4
    for _ in range(n):
        x, y = r.uniform(*X), r.uniform(*Y)
        if frei(x, y): continue
        R_ = .0035 + .011 * r.rand() ** 3; k = len(V); hz = .55 * R_; e = r.uniform(.85, 1.2)
        for j in range(nv): a = j / nv * math.pi / 2; V += [(x + R_ * e * math.cos(a) * math.cos(TAU * i / nu), y + R_ * math.cos(a) * math.sin(TAU * i / nu), zf(x, y) + hz * math.sin(a)) for i in range(nu)]
        V.append((x, y, zf(x, y) + hz))
        for j in range(nv - 1): F += [(k + j * nu + i, k + j * nu + (i + 1) % nu, k + (j + 1) * nu + (i + 1) % nu, k + (j + 1) * nu + i) for i in range(nu)]
        F += [(k + (nv - 1) * nu + i, k + (nv - 1) * nu + (i + 1) % nu, k + nv * nu) for i in range(nu)]
    me = bpy.data.meshes.new('tropfen'); me.from_pydata(V, [], F); m = glas_mat('wasser', '#ffffff', 0., 1., 1.33); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = link(bpy.data.objects.new('tropfen', me)); o.visible_shadow = False; return o
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .75; cam = camera(50, .22); world(color='#0a1020', strength=.35)
    zf = lambda x, y: -.030 * x * x - .016 * max(0, y - .6) ** 2 - .05 * max(0, -y - .8) ** 2; N_ = 90; X = np.linspace(-5, 5, N_); Y = np.linspace(-2.2, 5.5, N_); V = [(x, y, zf(x, y) + (-.014 * math.exp(-((abs(x) - 1.5 - .06 * y) / .05) ** 2))) for y in Y for x in X]; F = [(j * N_ + i, j * N_ + i + 1, (j + 1) * N_ + i + 1, (j + 1) * N_ + i) for j in range(N_ - 1) for i in range(N_ - 1)]
    meshob('haube', V, F, [Q] * len(F), [0] * len(F), [mat('lack', '#0b1a2e', .22, metal=.35, coat=1., coat_rough=.02)], smooth=True)
    o, a = karte(32); o.scale = (1.35,) * 3; o.location = (-.02, .22, .215); o.rotation_euler = (.80, .0, -.10); kx = M('etui', '#15171a', .5, bump=.3, bscale=120); e = box('etui', (1.26, .84, .045), (-.02, .245, .185), kx, .02, 4, (.80, 0, -.10)); st2 = box('st', (.5, .05, .44), (.03, .50, .16), kx, .01, 3, (-.35, 0, -.10))
    tl = M('lampe', '#1b1d20', .3, metal=.8); gr = M('lampe2', '#0e0f11', .6, metal=.3); f = empty('tl', (.66, -1.62, .11)); T = lathe('tl', [(0, 0), (.10, 0), (.105, .02), (.105, .12), (.092, .14), (.092, .92), (.10, .96), (.14, 1.10), (.145, 1.24), (.135, 1.25), (.125, 1.24), (.118, 1.18), (.03, 1.10), (0, 1.10)], [tl], 64); [parent(lathe('ri', [(.092, .2 + i * .045), (.098, .208 + i * .045), (.098, .228 + i * .045), (.092, .236 + i * .045)], [gr], 64), T) for i in range(15)]
    li = cyl('led', .115, .01, (0, 0, 1.20), leucht('tlicht', '#fff3dc', 9)); li.parent = T; T.location = f.location; d = Vector((-.02, .15, .25)) - Vector(f.location); T.rotation_mode = 'QUATERNION'; T.rotation_quaternion = Vector((-.40, .90, .03)).to_track_quat('Z', 'Y')
    k = Vector((-.86, .62, .03)).normalized() * 1.3 + Vector(f.location)
    sp = bpy.data.lights.new('kegel', 'SPOT'); sp.energy = 40; sp.color = (1., .93, .80); sp.spot_size = math.radians(42); sp.spot_blend = .7; sp.shadow_soft_size = .05; so = link(bpy.data.objects.new('kegel', sp)); so.location = (.30, -1.35, .55); so.rotation_euler = (Vector((-.02, .2, .22)) - Vector(so.location)).to_track_quat('-Z', 'Y').to_euler()
    tropfen(3600, 3, (-1.5, 1.6), (-1.0, 2.4), lambda x, y: abs(x + .02) < .68 and -.15 < y < .72, zf)
    punkte(70, 2, (-4.6, 4.6), (13, 26), (.2, 8.5), (.07, .15), [('#1650ff', 7), ('#ff9a3c', 4), ('#2a62ff', 6), ('#ff2a1c', 4), ('#ffe2b0', 3)])
    for x in (-1.35, -.55, .45, 1.25): bpy.ops.mesh.primitive_uv_sphere_add(radius=.20, location=(x, 13., 3.05)); bpy.context.object.data.materials.append(leucht('blau', '#0f45ff', 11))
    for x in (-1.15, 1.05): bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=(x, 12.6, 1.35)); bpy.context.object.data.materials.append(leucht('weiss', '#fff0d8', 8))
    area('blau', (-3.2, 3.0, 2.0), (0, .2, .2), 1.4, 190, (.14, .36, 1.)); area('blau2', (3.0, 3.6, 2.4), (0, .4, .2), 1.4, 130, (.14, .36, 1.)); area('fuell', (-.5, -3, 2.5), (0, .2, .2), 2., 10, (.8, .88, 1)); area('rand', (1.9, -.9, .9), (.45, -1.0, .1), .4, 9, (.5, .7, 1.))
    def pose(t): look(cam, (.0, -2.85, 1.62), (0, .24, .36), focus=(0, .14, .22))
    pose.mov = [cam]; pose.vals = []; return pose
