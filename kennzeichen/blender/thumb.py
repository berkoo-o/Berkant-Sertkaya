# Motiv fürs Thumbnail (Galerie A): BLANK-Stein mit Strafzetteln und rotem Auto, freigestellt: thumb.py <px> <spp> <ausgabe.png>
import sys, math, random; from kzlib import *; import C, bpy
from mathutils import Vector, Euler
px, spp, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; p0 = C.build(px, px, spp); p0(4.6); E = p0.env; s = bpy.context.scene; cam = E['cam']; b = E['B'][-1]; car = E['car']; lx, ly, la = E['lx'], E['ly'], E['la']; ca, sa = math.cos(la), math.sin(la); LW = lambda a, f, z: Vector((lx + a * ca + f * sa, ly - a * sa + f * ca, z))
def tree(o): return [o] + [q for c in o.children for q in tree(c)]
Z = [z[0] for z in E['ZT']]; keep = set(tree(b)) | set(tree(car)) | set(Z)
for o in bpy.data.objects: o.hide_render = o.type in ('MESH', 'CURVE', 'FONT') and o not in keep
r = random.Random(5); P = [(-1.75, .35, 2.75, -.5), (-.95, .55, 3.35, .35), (.05, .45, 3.0, -.2), (.95, .6, 3.5, .5), (1.75, .3, 2.85, -.35), (-2.35, .2, 1.75, .3), (2.35, .25, 1.75, -.55), (-1.35, .9, 4.05, .7), (.35, .8, 4.15, -.6), (1.7, .8, 4.0, .25), (-2.45, -.1, .75, -.4), (2.5, -.05, .8, .5), (-.5, .7, 3.9, .1)]
for o in Z[len(P):]: o.hide_render = True
for o, (a, f, z, rl) in zip(Z, P): o.scale = (1.35,) * 3; o.location = LW(a, f, z); o.rotation_mode = 'XYZ'; o.rotation_euler = (math.pi / 2 + r.uniform(-.45, .25), rl, -la + r.uniform(-.4, .4))
car.location = LW(-.75, -3.5, .035); car.rotation_euler = (0, 0, -la + 2.05); car.scale = (.86,) * 3
s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False; cam.data.dof.use_dof = False; cam.data.lens = 60; look(cam, LW(-3.0, -12.4, 4.6), LW(.05, 0, 1.5)); bpy.context.view_layer.update(); print(round(render(out), 1), 's')
