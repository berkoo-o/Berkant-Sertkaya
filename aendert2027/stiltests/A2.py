"""2027, Stil 2: Die Waage. Links liegt, was teurer wird, rechts, was dir mehr bringt. Messing und Marmor im Studiolicht."""
from st_gem import *
def build(w, h, spp):
    s = reset(w, h, spp, 25); s.view_settings.exposure = .15; cam = camera(66, .8); world(color='#14202a', strength=.22)
    ms = mat('messing', '#b58a3c', .2, metal=1., noise=.07, nscale=9); md = mat('messing_d', '#8d6a2c', .3, metal=1.); ma = mat('marmor', '#1d2327', .14, coat=.6, noise=.04, nscale=3); wa = mat('wand', '#213c48', .85, bump=.15, bscale=40); boden(mat('tisch', '#1a2a31', .25, coat=.45, noise=.05, nscale=3)); wd = boden(wa); wd.rotation_euler.x = math.pi / 2; wd.location.y = 3.6
    box('sockel', (1.5, .82, .16), (0, 0, .08), ma, .03, 5); lathe('fuss', [(.34, .16), (.34, .19), (.30, .215), (.14, .25), (.075, .32), (.06, .42), (.085, .46), (.085, .49), (.05, .53), (.042, 1.4), (.036, 2.35), (.06, 2.39), (.06, 2.43), (.036, 2.47), (.03, 2.58), (.05, 2.62), (.055, 2.67), (.035, 2.72), (0, 2.74)], [ms], 64)
    ba = empty('balken', (0, 0, 2.52)); k = -.115                                     # Neigung: die teure Seite sinkt
    pr = [(-.90, .0), (-.7, .035), (-.4, .085), (0, .115), (.4, .085), (.7, .035), (.90, .0), (.7, -.03), (.4, -.045), (0, -.07), (-.4, -.045), (-.7, -.03)]; b = shape3d('bl', [pr, arc(.34, .015, .032, 0, 360, 24)[:-1][::-1], arc(-.34, .015, .032, 0, 360, 24)[:-1][::-1]], ms, 1., .018, .01); parent(b, ba); parent(cyl('achse', .05, .16, (0, 0, .0), md, (math.pi / 2, 0, 0), bevel=.01), ba); z = parent(box('zeiger', (.016, .012, .78), (0, -.055, -.46), md, .004), ba); parent(cyl('zk', .03, .012, (0, -.055, -.84), ms, (math.pi / 2, 0, 0), bevel=.003), ba); ba.rotation_euler.y = k
    sk = box('skala', (.44, .012, .12), (0, -.045, 1.64), M('skala', '#e9e2d0', .5), .01); [box('st', (.005, .004, .05 if i % 5 else .08), (i * .038, -.053, 1.64), M('sw', '#15171a', .6)) for i in range(-5, 6)]
    def schale(x):
        zz = 2.52 - x * math.sin(k) * 1.; xx = x * math.cos(k); u = zz - 1.70; lathe('sch', [(0, u), (.30, u + .01), (.46, u + .035), (.545, u + .085), (.56, u + .10), (.548, u + .104), (.52, u + .088), (.44, u + .05), (.30, u + .027), (0, u + .018)], [ms], 96).location = (xx, 0, 0); cyl('ring', .035, .012, (xx, 0, zz - .03), md, (math.pi / 2, 0, 0), bevel=.004)
        for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
            p, q = Vector((xx, 0, zz - .05)), Vector((xx + .545 * math.cos(a), .545 * math.sin(a), u + .10)); n = 46; d = q - p
            for i in range(n): c = p + d * ((i + .5) / n); bpy.ops.mesh.primitive_torus_add(major_radius=.0135, minor_radius=.0036, major_segments=12, minor_segments=6, location=c); o = bpy.context.object; o.data.materials.append(ms); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('X', 'Z') @ Euler((i % 2 * math.pi / 2, 0, 0)).to_quaternion(); o.scale = (1.35, 1, 1)
        return xx, u + .028
    xl, zl = schale(-.90); xr, zr = schale(.90)
    me = medikament(); me.scale = (.74,) * 3; me.location = (xl - .16, .06, zl); me.rotation_euler.z = .30; b = brief(); b.scale = (.46,) * 3; b.location = (xl + .12, .22, zl + .02); b.rotation_euler = (-.10, 0, -.12); t = fahrkarte(); t.scale = (.64,) * 3; t.location = (xl + .17, -.16, zl + .01); t.rotation_euler = (-.28, 0, -.24)
    mz = muenze(.115, .021); r = rng(4); [kopie(mz, (xr + dx + r.normal(0, .003), dy + r.normal(0, .003), zr + i * .0228), r.uniform(0, 6)) for dx, dy, n in ((-.24, -.06, 9), (-.06, -.24, 5), (-.10, .18, 13)) for i in range(n)]; g = gluehbirne(); g.scale = (.66,) * 3; g.location = (xr + .20, .02, zr)
    area('haupt', (-2.8, -3.0, 4.6), (0, 0, 1.6), 1.5, 330, (1., .92, .82)); area('kante', (3.2, 2.2, 3.4), (0, 0, 1.6), 1., 190, (.70, .86, 1.)); area('streif', (0, -4.5, 1.), (0, 0, 1.4), 2.6, 40, (1, .95, .9)); area('wandlicht', (0, 2.2, 5.2), (0, 3.6, 2.0), 1.2, 130, (.75, .92, 1.))
    def pose(t): look(cam, (.25, -8.6 + .03 * t, 1.75), (0, 0, 1.30), focus=(0, -.2, 1.0))
    pose.mov = [cam]; pose.vals = []; return pose
