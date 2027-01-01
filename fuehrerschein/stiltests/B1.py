"""Führerschein, Stil 1: Unter der Lupe. Extreme Nähe, streifendes Licht, die Karte schillert, die Lupe gleitet von Zahl zu Zahl."""
from st_gem import *
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .1; cam = camera(82, .36); world(color='#12161c', strength=.3); boden(mat('tisch', '#101418', .32, coat=.35, bump=.25, bscale=60, noise=.06, nscale=8))
    o, a = karte(40); o.location = (0, 0, .03); o.rotation_euler = (0, 0, .0); x5 = a.x5 / 100 - .428; y5 = .27 - .388
    st = brushed('lupenstahl', '#c9cdd1', .2); sw = M('griff', '#121416', .35, coat=.5); e = empty('lupe', (x5 - .030, y5 - .01, .165)); rl = .150
    lathe('fassung', [(rl, -.030), (rl + .012, -.034), (rl + .024, -.024), (rl + .026, 0), (rl + .024, .024), (rl + .012, .034), (rl, .030), (rl - .004, 0), (rl, -.030)], [st], 128).parent = e
    R_ = .95; n = 24; top = [(rl * i / n, math.sqrt(R_ ** 2 - (rl * i / n) ** 2) - math.sqrt(R_ ** 2 - rl ** 2) + .004) for i in range(n + 1)]; gl = glas_mat('linse', '#ffffff', 0., 1., 1.52); li = lathe('linse', top[::1] + [(r, -z) for r, z in top[::-1]], [gl], 128); aussen(li); li.parent = e; li.visible_shadow = False
    d = math.radians(-62); g = [((rl + .03) * math.cos(d), (rl + .03) * math.sin(d), 0), ((rl + .75) * math.cos(d), (rl + .75) * math.sin(d), 0)]; A, B = map(Vector, g); q = (B - A).to_track_quat('Z', 'Y')
    for r0, l0, l1, m in ((.020, 0, .12, st), (.034, .11, .72, sw), (.036, .11, .135, st)):
        c = cyl('gr', r0, (l1 - l0), A + (B - A).normalized() * (l0 + l1) / 2, m, bevel=.006); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = q; c.parent = e
    area('streif', (-1.9, .9, .62), (0, 0, 0), .5, 26, (1., .90, .78)); area('haupt', (.6, 1.6, 2.2), (0, 0, 0), 1.1, 30, (.86, .93, 1.)); area('farbe', (1.8, -.2, .9), (.1, -.1, 0), .6, 11, (.55, .75, 1.)); area('schiller', (-.2, 1.9, 1.15), (0, 0, 0), 1.6, 10, (1, 1, 1), .2)
    fo = M('fob', '#15171a', .32, coat=.35); k = empty('schl', (-.17, .52, .045)); parent(box('fob', (.40, .225, .07), (0, 0, 0), fo, .034, 6), k); parent(box('naht', (.405, .23, .006), (0, 0, 0), M('naht', '#9da2a7', .25, metal=1.), .003), k)
    for i, c in enumerate(('#d9dcdf', '#d9dcdf', R)): parent(cyl('kn', .036, .012, (-.11 + i * .105, 0, .036), M('kn', '#26292d', .5), bevel=.005), k); parent(cyl('kp', .010, .004, (-.11 + i * .105, 0, .0435), M('kp' + c, c, .4)), k)
    parent(box('bart', (.36, .062, .018), (.36, 0, 0), st, .006), k); [parent(box('z', (.022, .016, .02), (.30 + i * .05, .026, 0), M('sw2', '#0c0d0e', .6)), k) for i in range(5)]; k.rotation_euler.z = -.42; bpy.ops.mesh.primitive_torus_add(major_radius=.105, minor_radius=.009, location=(-.28, .03, -.02), major_segments=72); to = bpy.context.object; to.data.materials.append(st); parent(to, k)
    def pose(t): look(cam, (.13, -1.05, 2.35), (.10, .02, .03), .16, focus=(x5, y5 - .01, .05))
    pose.mov = [cam]; pose.vals = []; return pose
