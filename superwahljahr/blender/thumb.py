# Motiv für das Thumbnail (freigestellt): Deutschlandplatte mit den fünf hochgefahrenen Ländern und ihren Wappen. python thumb.py <ausgabe.png> [breite] [spp]
import sys, os; sys.dont_write_bytecode = True; os.environ['TEILE'] = 'schilder'; import schilder; schilder.GW = 1.75; import sz; from sz import *
out = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 540; pose = sz.build(w, round(w * 1.25), int(sys.argv[3]) if len(sys.argv) > 3 else 24); pose(4.0); s = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith(('meer', 'nachbar', 'krume')): bpy.data.objects.remove(o)
cam = s.camera; c = orb((-.02, -.02, .12), 14.6, 10, 47, 85.); look(cam, tuple(c[:3]), tuple(c[3:6])); cam.data.lens = 85; cam.data.dof.use_dof = False; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.render.use_motion_blur = False; bpy.context.view_layer.update(); print(round(render(out), 1), 's')
