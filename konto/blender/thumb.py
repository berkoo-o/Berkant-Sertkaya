# Motiv fürs Thumbnail (Galerie A): Block aus zwölf Schließfächern, in der Mitte das offene goldene Fach, freigestellt: thumb.py <px> <spp> <ausgabe.png>
import sys, math, random; from kzlib import *; import voll as V, bpy
from mathutils import Vector, Quaternion
px, spp, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; q = list(V.ST['konto']); q[4] = 1.95; V.ST['konto'] = tuple(q); p0 = V.build(px, px, spp); p0(4.7); bpy.context.view_layer.update(); s = bpy.context.scene; cam = p0.cam
W2, FB, FH, Z1 = V.W2, V.FB, V.FH, V.Z1; y0, y1, z0, z1 = 6 * FB, 9 * FB, Z1, Z1 + 4 * FH; yc = (y0 + y1) / 2; M = bpy.data.materials
for o in bpy.data.objects:
    if o.type not in ('MESH', 'CURVE', 'FONT'): continue
    p = o.matrix_world.translation; o.hide_render = not (.7 < p.x < 2.2 and y0 - .03 < p.y < y1 + .03 and z0 - .03 < p.z < z1 + .03) or o.name.startswith(('pf', 'wn', 'bo'))
fa = [o for o in bpy.data.objects if o.name.split('.')[0] == 'fa' and not o.hide_render]; NM = list(dict.fromkeys(o.data for o in bpy.data.objects if o.name.split('.')[0] == 'fa')); random.Random(3).shuffle(NM)      # jede Fachnummer nur einmal
for i, o in enumerate(fa): o.data = NM[i % len(NM)]
print('Fächer', len(fa), 'Nummern', len(NM))
def stk(sz, loc, m, bev=.006): bpy.context.view_layer.update(); return box('tb', sz, loc, M[m], bev)
for y in (y0 - .03, y1 + .03): stk((.70, .06, z1 - z0), (W2 + .32, y, (z0 + z1) / 2), 'rahm', .002)
stk((.72, y1 - y0 + .14, .08), (W2 + .32, yc, z1 + .02), 'rahm'); stk((.02, y1 - y0, z1 - z0), (W2 + .66, yc, (z0 + z1) / 2), 'rahm')
stk((.80, y1 - y0 + .22, .05), (W2 + .33, yc, z1 + .085), 'messing', .015); stk((.80, y1 - y0 + .20, .20), (W2 + .33, yc, z0 - .10), 'creme', .02); stk((.84, y1 - y0 + .24, .035), (W2 + .33, yc, z0 - .215), 'messing', .012)
me = next(o.data for o in bpy.data.objects if o.name.split('.')[0] == 'm'); sc = next(o.scale[0] for o in bpy.data.objects if o.name.split('.')[0] == 'm'); r = random.Random(4); zb = z0 - .2325
def mz(p, q): o = bpy.data.objects.new('mt', me); bpy.context.scene.collection.objects.link(o); o.scale = (sc,) * 3; o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
for i in range(15):                                         # Münzen im Fallen: Bogen aus dem Fach nach vorn
    u = (i + r.random() * .7) / 15; mz((W2 - .10 - .52 * u ** .8 + r.uniform(-.03, .03), yc - .05 + .20 * u + r.uniform(-.13, .13), V.ZZ(2) - .06 + .16 * math.sin(min(1, u * 3.2) * math.pi) * (u < .33) - 1.28 * max(0, u - .18) ** 1.35), Quaternion((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)), r.uniform(0, 3)))
for i in range(95):                                         # Häufchen am Boden
    a, d = r.uniform(0, 6.28), .30 * r.random() ** .75; mz((W2 - .50 + d * math.cos(a) * .60, yc - .02 + d * math.sin(a) * 1.35, zb + .008 + .13 * max(0, 1 - d / .24) * r.random() ** .6), Quaternion((r.gauss(0, 1), r.gauss(0, 1), 0), r.uniform(0, .35)))
area('tf', (W2 - 3.2, yc - 2.6, 3.6), (W2, yc, 1.1), 2.2, 150, (1, .97, .92)); area('tg', (W2 - 2.6, yc + 3.0, 1.6), (W2, yc, 1.1), 1.6, 45, (.92, 1, .96))
s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False; cam.data.dof.use_dof = False; cam.data.lens = 62; look(cam, (W2 - 4.7, yc - 1.75, 1.95), (W2 + .02, yc + .02, 1.10)); bpy.context.view_layer.update(); print(round(render(out), 1), 's')
