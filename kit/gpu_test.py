# Prüft, ob Blender (Cycles) mit der Grafikkarte ein richtiges Bild liefert: gpu_test.py CUDA|OPTIX   → „GPU-OK <Name>“
import sys, os, tempfile, time, bpy, numpy as np
typ = sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = typ; P.refresh_devices(); D = [d for d in P.devices if d.type == typ]
if not D: sys.exit('keine Karte')
for d in P.devices: d.use = d.type == typ
if hasattr(P, 'has_active_device') and not P.has_active_device(): sys.exit('Die Karte lässt sich in Blender nicht einschalten')   # sonst rechnet Cycles still mit dem Prozessor
s.cycles.device = 'GPU'; s.cycles.samples = 16; s.render.resolution_x = s.render.resolution_y = 256; bpy.ops.mesh.primitive_uv_sphere_add(); L = bpy.data.lights.new('l', 'SUN'); L.energy = 3; o = bpy.data.objects.new('l', L); s.collection.objects.link(o); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); c.location = (0, 0, 5); s.camera = c
p = os.path.join(tempfile.gettempdir(), 'function_gpu.png'); s.render.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); a = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]; m = float(a.mean()); ok = np.isfinite(m) and .02 < m < .98 and a.std() > .02
print('GPU-OK' if ok else 'GPU-FEHLER', D[0].name, flush=True); os.remove(p)
