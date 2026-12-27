# Leichte Fassungen des Wagens aus autozeichen/modelle/wagen.glb für geparkte und fahrende Autos am Platz: blender --background --python wagen_parken.py
import bpy, os, math
H = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); Q = os.path.join(H, 'autozeichen', 'modelle', 'wagen.glb'); ZIEL = os.path.join(H, 'feuerwerk', 'modelle')
ART = {'lack': 'lack', 'glas': 'glas', 'glas_vorn': 'glas', 'glas_heck': 'glas', 'dunkel': 'dunkel', 'gummi': 'dunkel', 'schwarz': 'dunkel', 'schwarz_glanz': 'dunkel', 'innen': 'dunkel', 'chrom': 'metall', 'metall': 'metall', 'reflektor': 'metall', 'lampe': 'vorn', 'lens_klar': 'vorn', 'led_schein_l': 'vorn', 'led_schein_r': 'vorn', 'lens_rot': 'heck', 'led_rueck_l': 'heck', 'led_rueck_r': 'heck', 'schnee': 'schnee'}
def bau(name, soll):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=Q); G = {}
    for o in list(bpy.data.objects):
        if o.type != 'MESH': continue
        n = o.name.split('.')[0]; o.data.materials.clear(); a = ART.get(n)
        if not a or soll.get(a, 1) == 0: bpy.data.objects.remove(o, do_unlink=True); continue
        G.setdefault(a, []).append(o)
    for a, l in G.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in l: o.select_set(True)
        bpy.context.view_layer.objects.active = l[0]
        if len(l) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = a; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0015); bpy.ops.object.mode_set(mode='OBJECT')
        n = sum(len(p.vertices) - 2 for p in o.data.polygons); z = soll.get(a, 300)
        if n > z:
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = z / n; bpy.ops.object.modifier_apply(modifier='d')
        for p in o.data.polygons: p.use_smooth = True
        if hasattr(o.data, 'set_sharp_from_angle'): o.data.set_sharp_from_angle(angle=math.radians(42))
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        print(name, a, n, '->', sum(len(p.vertices) - 2 for p in o.data.polygons), [round(v, 2) for v in o.dimensions])
    bpy.ops.export_scene.gltf(filepath=os.path.join(ZIEL, name + '.glb'), export_format='GLB', export_materials='NONE', export_normals=True, export_texcoords=False, export_yup=True)
bau('wagen_nah', {'lack': 11000, 'glas': 1600, 'dunkel': 6000, 'metall': 900, 'vorn': 900, 'heck': 700, 'schnee': 7000})
bau('wagen_fern', {'lack': 1300, 'glas': 260, 'dunkel': 0, 'metall': 60, 'vorn': 70, 'heck': 60, 'schnee': 520})
