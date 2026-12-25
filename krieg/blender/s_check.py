import sys, bpy
m = __import__(sys.argv[1]); pose = m.build(90, 160, 1)
S = {}
for f in eval(sys.argv[2]):
    pose(f / 50)
    for i, o in enumerate(pose.mov): S.setdefault(('mov', i, o.name), {}).setdefault(o.rotation_mode, []).append(f)
    for j, (d, p) in enumerate(pose.vals):
        v = d.path_resolve(p); S.setdefault(('val', j, d.id_data.name + '.' + p), {}).setdefault(len(v) if hasattr(v, '__len__') else 0, []).append(f)
for k, v in S.items():
    if len(v) > 1: print(k, {a: (b[0], b[-1], len(b)) for a, b in v.items()})
print('geprüft', len(S))
