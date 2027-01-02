# Motiv für das Thumbnail (freigestellt): WM-Pokal, Wal, Kapitol und Thermometer aus dem Video auf einer runden Steinplatte. python thumb_gruppe.py <ausgabe.png> [breite] [spp]
import sys, os; sys.dont_write_bytecode = True; os.environ.setdefault('OHNE_PLATZ', '1'); from film import *; import importlib
out = os.path.abspath(sys.argv[1]); w = int(sys.argv[2]) if len(sys.argv) > 2 else 400; h = round(w * 1.3); s = reset(w, h, int(sys.argv[3]) if len(sys.argv) > 3 else 24, 50); world(None, .34, color='#eef1f6')
HELD = {'m11_november': ('m11_kapitol', 'm11_fenster'), 'm06_juni': ('m06_beschlag', 'm06_brett', 'm06_email', 'm06_kugel', 'm06_kuppe', 'm06_roehre', 'm06_saeule', 'm06_skala'), 'm07_juli': ('m07_pokal',), 'm03_maerz': ('m03_wal',)}
ORT = {'m11_november': ((-.235, .10, -.010), .64, 10), 'm06_juni': ((.20, -.06, -.005), .98, 0), 'm07_juli': ((-.01, -.63, -.131), 1.46, 0), 'm03_maerz': ((.035, -1.02, -.095), .92, 0)}
for name, held in HELD.items():
    vor = set(bpy.data.objects); m = importlib.import_module(name).bau(); m.pose({'m06_juni': 3.5, 'm11_november': .3}.get(name, 1.)); m.licht(0.); bpy.context.view_layer.update(); neu = [o for o in bpy.data.objects if o not in vor]
    for o in neu: o.hide_render = not (o.name in held)
    e = bpy.data.objects[name.split('_')[0]]; (x, y, z), g, d = ORT[name]; e.location = (x, y, z); e.scale = (g,) * 3; e.rotation_euler = (0, 0, math.radians(d))
stein = bpy.data.materials.new('platte'); stein.use_nodes = True; b = stein.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .58, .54, 1); b.inputs['Roughness'].default_value = .5
for r, z0, z1 in ((.71, -.05, 0.), (.745, -.09, -.05)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=r, depth=z1 - z0, location=(0, .17, (z0 + z1) / 2)); o = bpy.context.object; o.data.materials.append(stein); q = o.modifiers.new('b', 'BEVEL'); q.width = .008; q.segments = 4; q.limit_method = 'ANGLE'
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
def licht(ort_, ziel, gr, watt, farbe):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = gr; l.energy = watt; l.color = farbe; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = ort_; o.rotation_euler = (Vector(ziel) - Vector(ort_)).to_track_quat('-Z', 'Y').to_euler()
licht((-1.9, -1.7, 2.3), (0, .1, .3), (1.5, 1.5), 88, (1, .94, .85)); licht((2.1, -.6, 1.2), (0, .1, .35), (.7, 1.8), 34, (.80, .90, 1)); licht((.3, 2.2, 1.9), (0, .1, .4), (1.8, .8), 62, (1, .98, .94))
cam = camera(70., 20.); blick(cam, Vector((0, -3.6, .98)), Vector((0, .1, .36)), Vector((0, 0, 1)), 90.); cam.data.dof.use_dof = False; cam.data.sensor_fit = 'HORIZONTAL'
s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('KERNE', 3)); bpy.context.view_layer.update(); print('fertig', round(render(out), 1))
