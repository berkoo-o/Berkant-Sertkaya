# Motiv für das Thumbnail (freigestellt): die fünf Säulen aus 77 Böllern mit ihren Zahlkarten. python thumb.py <ausgabe.png> [breite] [spp]
import sys, os; sys.dont_write_bytecode = True; import film; from film import *
out = os.path.abspath(sys.argv[1]); w = int(sys.argv[2]) if len(sys.argv) > 2 else 540; pose = film.build(w, round(w * 1.36), int(sys.argv[3]) if len(sys.argv) > 3 else 24); pose(14.2); bpy.context.view_layer.update(); s = bpy.context.scene
WEG = ('fetzen', 'reste', 'bord', 'blumen', 'halter_v', 'fahrbahn', 'gehweg', 'grund', 'ferne', 'haus', 'laterne', 'schatten', 'hs', 'wagen', 'grablicht', 'verbrannt', 'lose', 'frage')
for o in bpy.data.objects:
    if o.type == 'LIGHT': o.hide_render = o.data.type != 'SUN'; continue
    p = o.matrix_world.translation; o.hide_render = o.type in ('MESH', 'FONT', 'CURVE') and (o.name.startswith(WEG) or abs(p.x) > 1.2 or not -.6 < p.y < .3)
cam = s.camera; look(cam, (-1.05, -4.6, 1.30), (.02, 0., .80), 0., (0, 0, .8)); cam.data.dof.use_dof = False; cam.data.lens = 58
s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('KERNE', 2)); print('Bild', round(render(out), 1))
