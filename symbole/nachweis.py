# Nachweisbilder aus dem Blender-Projekt: dieselbe Kamera als Gittermodell und als graues Modell, dazu die .blend-Datei. (im Ordner symbole/blender starten) nachweis.py <Szene> <ausgabe> t1 t2 …
import sys, os, importlib; sys.path.insert(0, '.'); from kzlib import *
sc = importlib.import_module(sys.argv[1]); out = sys.argv[2]; T = [float(t) for t in sys.argv[3:]]; W = 720; pose = sc.build(W, round(W * 16 / 9), 24); S = bpy.context.scene; vl = S.view_layers[0]
D = bpy.data; print('Objekte', len(D.objects), '| Netze', len(D.meshes), '| Flächen', sum(len(o.data.polygons) for o in D.objects if o.type == 'MESH'), '| Materialien', len(D.materials), '| Lichter', len(D.lights), '| Blender', bpy.app.version_string, flush=True)
def mat(name, gitter):
    m = D.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); a = n.nodes.new('ShaderNodeOutputMaterial'); d = n.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.62, .62, .62, 1)
    if not gitter: n.links.new(d.outputs[0], a.inputs[0]); return m
    d.inputs[0].default_value = (.045, .055, .075, 1); w = n.nodes.new('ShaderNodeWireframe'); w.use_pixel_size = True; w.inputs[0].default_value = .8; e = n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.35, .75, 1, 1); e.inputs[1].default_value = .9; x = n.nodes.new('ShaderNodeMixShader'); n.links.new(w.outputs[0], x.inputs[0]); n.links.new(d.outputs[0], x.inputs[1]); n.links.new(e.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], a.inputs[0]); return m
G, K = mat('Nachweis_Gitter', True), mat('Nachweis_Grau', False)
for t in T:
    pose(t); vl.update()
    if t == T[0]: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{out}/Kassenband.blend'), compress=True, copy=True); print('blend', round(os.path.getsize(f'{out}/Kassenband.blend') / 1e6, 1), 'MB', flush=True)
    dof = S.camera.data.dof.use_dof; S.camera.data.dof.use_dof = False
    for m, k in ((G, 'gitter'), (K, 'grau')): vl.material_override = m; print(t, k, round(render(f'{out}/{k}_{t:05.2f}.png'), 1), 's', flush=True)
    vl.material_override = None; S.camera.data.dof.use_dof = dof
