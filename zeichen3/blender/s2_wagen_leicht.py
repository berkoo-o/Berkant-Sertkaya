# Leichte Fassung des Wagens für die Nebelstation (dort fährt er schnell vorbei): autozeichen/modelle/wagen.glb → zeichen3/modelle/s2_wagen_leicht.glb, gleiche Knotennamen und Maße.
# Verschmelzen, Dreiecke verringern, Normalen vom Original zurückholen. Aufruf: blender --background --python zeichen3/blender/s2_wagen_leicht.py
import bpy, os
HIER = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(HIER, '..', 'modelle', 's2_wagen_leicht.glb'); QUELLE = os.path.join(HIER, '..', '..', 'autozeichen', 'modelle', 'wagen.glb')
ANTEIL = {'lack': .34, 'schwarz_glanz': .36, 'dunkel': .32, 'gummi': .32, 'glas': .5, 'lens_rot': .55, 'metall': .5, 'sitz': .45, 'heizdraht': .5}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=QUELLE)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    if o.name == 'schnee': bpy.data.objects.remove(o); continue
    r = ANTEIL.get(o.name)
    if not r: continue
    vor = len(o.data.polygons); q = o.copy(); q.data = o.data.copy(); q.name = 'quelle_' + o.name; bpy.context.collection.objects.link(q)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = r; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
    m = o.modifiers.new('n', 'DATA_TRANSFER'); m.object = q; m.use_loop_data = True; m.data_types_loops = {'CUSTOM_NORMAL'}; m.loop_mapping = 'NEAREST_POLYNOR'; bpy.ops.object.modifier_apply(modifier='n')
    bpy.data.objects.remove(q); print('LEICHT', o.name, vor, '->', len(o.data.polygons))
print('LEICHT gesamt', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), [o.name for o in bpy.data.objects])
bpy.ops.export_scene.gltf(filepath=AUS, export_format='GLB', export_yup=True, export_texcoords=False, export_normals=True, export_tangents=False, export_materials='NONE', export_animations=False)
