# Motiv für das Thumbnail (freigestellt): die Fassade mit allen zwölf leuchtenden Fenstern und 2026 auf dem Dach. python thumb.py <ausgabe.png> [breite] [spp]
import sys, os; sys.dont_write_bytecode = True; os.environ.setdefault('OHNE_PLATZ', '1'); import film; from film import *
out = os.path.abspath(sys.argv[1]); w = int(sys.argv[2]) if len(sys.argv) > 2 else 540; pose = wand(w, round(w * 1.55), int(sys.argv[3]) if len(sys.argv) > 3 else 24); pose(3.2); pose.vor(3.2); s = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith(('s1_stadt', 's1_flocke', 's1_fluegel', 's1_kleinglas', 's1_scheiben')): o.hide_render = True
cam = s.camera; p = Vector((0, -14.5, 3.5)); z = Vector((0, 0, 3.2)); blick(cam, p, z, Vector((0, 0, 1)), 58.); cam.data.dof.use_dof = False
s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get("KERNE", 2)); bpy.context.view_layer.update(); print('Bild', round(render(out), 1)); print(sorted({o.name.split('.')[0] for o in bpy.data.objects if o.name.startswith('s1_')}))
