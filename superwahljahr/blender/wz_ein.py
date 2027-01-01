# stellt die Wahrzeichen (wz.py) auf die Karte und bewegt Mühlenflügel, Leuchtfeuer, Seilscheiben und den Krabbenkutter
import plan, math; from karte_hell import *; import wz
from plan import L
DREH = {'leuchtturm': 0., 'holstentor': 8., 'dom': 14., 'foerderturm': -12., 'muehle': -10., 'musikanten': -4.}      # Grad um die Hochachse
def ruhig(o, k):
    """macht ein Wahrzeichen ruhiger: alle Farben zur Hälfte in helles Creme, Rasen und Hügel in die Landesfarbe"""
    for q in [o, *o.children_recursive]:
        for sl in getattr(q, 'material_slots', ()):
            m = sl.material
            if m is None or m.name.startswith('ruhig_') or not m.use_nodes: continue
            gr = any(w in m.name for w in ('rasen', 'halm', 'gras', 'laub', 'busch')); nm = 'ruhig_' + (k if gr else '') + m.name; n = bpy.data.materials.get(nm)
            if n is None:
                n = m.copy(); n.name = nm; nt = n.node_tree
                for b in [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED']:
                    i = b.inputs['Base Color']; alt = i.links[0].from_socket if i.links else i.default_value[:]; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = .93 if gr else .40; mx.inputs[7].default_value = srgb(FARBE[k] if gr and k else '#f2e9d8')
                    if i.links: nt.links.new(alt, mx.inputs[6])
                    else: mx.inputs[6].default_value = alt
                    nt.links.new(mx.outputs[2], i)
            sl.material = n
def stellen(mov, vals):
    A, F = {}, []
    for n in ('leuchtturm', 'holstentor', 'dom', 'foerderturm', 'muehle', 'musikanten', 'kutter'):
        f = getattr(wz, {'musikanten': 'stadtmusikanten'}.get(n, n), None)
        if f is None: print('fehlt noch:', n); continue
        if n not in plan.WZ: continue
        r = f(); o, teil = r if isinstance(r, tuple) else (r, None); x, y, k = plan.WZ[n]; o.location = (x, y, .0035 if k is None else OBEN[k] + .0062); k and setattr(o, 'parent', GR[k]); k and ruhig(o, k); o.rotation_euler = (0, 0, math.radians(DREH.get(n, 0))); o.scale = (plan.WZG[n],) * 3; A[n] = (o, teil)
    um = lambda n_: TAU * n_ / L                                   # n_ ganze Umdrehungen je Schleife
    if 'muehle' in A: fl = A['muehle'][1]; a0 = tuple(fl.rotation_euler); mov.append(fl); F.append(lambda t: setattr(fl, 'rotation_euler', (a0[0], a0[1] - um(4) * t, a0[2])))          # vier gleiche Flügel: 4 ganze Drehungen
    if 'leuchtturm' in A and A['leuchtturm'][1] is not None: li = A['leuchtturm'][1]; mov.append(li); F.append(lambda t: setattr(li, 'rotation_euler', (0, 0, um(10) * t)))
    if 'foerderturm' in A and A['foerderturm'][1]:
        sch = list(A['foerderturm'][1]); r0 = [tuple(q.rotation_euler) for q in sch]; ax = getattr(wz, 'SCHEIBENACHSE', 'y'); mov.extend(sch)
        def dreh(t):
            for q, r in zip(sch, r0): v = list(r); v['xyz'.index(ax)] += um(7) * t; q.rotation_euler = v
        F.append(dreh)
    if 'kutter' in A:
        ku = A['kutter'][0]; mov.append(ku); cx, cy = plan.WZ['kutter'][:2]
        def fahrt(t): a = um(1) * t; ku.location = (cx + .30 * math.cos(a), cy + .16 * math.sin(a), .0035 + .0008 * math.sin(um(40) * t)); ku.rotation_euler = (math.radians(1.6) * math.sin(um(31) * t), math.radians(1.2) * math.sin(um(23) * t), math.atan2(.16 * math.cos(a), -.30 * math.sin(a)) + getattr(wz, 'KUTTER_BUG', 0.))
        F.append(fahrt)
    def setze(t): [f(t) for f in F]
    return setze
