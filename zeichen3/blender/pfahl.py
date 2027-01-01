# Gelber Pfahl der Gasleitung mit dachförmiger Haube (Station 6) → modelle/pfahl.glb. Meter, oben z, Pfahlachse x = y = 0, Boden z = 0. First der Haube entlang x (Leitungsrichtung), Tafel schaut nach −y.
# Aufruf: "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python zeichen3/blender/pfahl.py
# Knotenname = teil__werkstoff: haube__gfk, haube__metall, haube__innen, pfahl__rohr, tafel__blech, tafel__metall. Helfer aus heli.py.
import os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'heli.py'), encoding='utf-8').read().split('# ==================== Rumpf')[0], 'helfer', 'exec'))
LG, BR, ZT, ZS, ZF = .60, .33, 2.255, 2.294, 2.428                 # Länge, Breite, Traufe unten, Beginn der Schräge, First
# ---------- Haube: Körper mit gerundeten Kanten, unten offen, 5 mm Wand, umlaufende Kante ----------
b = BR / 2; o = prisma([(-b, ZT), (b, ZT), (b, ZS), (0, ZF), (-b, ZS)], -LG / 2, LG / 2); bm = bmesh.new(); bm.from_mesh(o.data)
E = [e for e in bm.edges if not all(v.co.z < ZT + .001 for v in e.verts)]; bmesh.ops.bevel(bm, geom=E, offset=.016, segments=6, profile=.5, affect='EDGES', clamp_overlap=True)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < ZT + .001 for v in f.verts)], context='FACES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
if sum((f.normal.z for f in bm.faces)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(o.data); bm.free(); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .005; m.offset = -1; m.use_rim = True; fest(o); nimm(o, 'gfk', 'haube', winkel=32)
def eckig(l, w, r, k=8): return [(sx * (l / 2 - r) + r * math.cos(a), sy * (w / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 1.5 * PI)) for a in (a0 + PI / 2 * i / k for i in range(k + 1))]
def ringz(P, aus, inn, z0, z1, f=.0015):                         # liegender Ring mit gebrochenen Kanten
    n = len(P); K = [(weiter(P, inn), z0), (weiter(P, aus - f), z0), (weiter(P, aus), z0 + f), (weiter(P, aus), z1 - f), (weiter(P, aus - f), z1), (weiter(P, inn), z1)]; V = [(p[0], p[1], z) for q, z in K for p in q]; F = [(k * n + i, k * n + (i + 1) % n, ((k + 1) % 6) * n + (i + 1) % n, ((k + 1) % 6) * n + i) for k in range(6) for i in range(n)]; return richten(netz(V, F))
nimm(ringz(eckig(LG, BR, .016), .009, -.003, ZT - .004, ZT + .003), 'gfk', 'haube', winkel=30)
al = math.atan2(ZF - ZS, b); hang = lambda x, s, q, h: (x, s * (b * (1 - q) - 0) + s * math.sin(al) * h, ZS + (ZF - ZS) * q + math.cos(al) * h)      # Punkt auf der Schräge: q 0 Traufe … 1 First, h über der Fläche
for s in (1, -1):
    for x in (-.20, .20): nimm(rohr([hang(x, s, q, .0005) for q in (.10, .35, .60, .84)], .0055, 10, 3), 'gfk', 'haube', winkel=60)                    # eingeformte Sicken
    for x in (-.095, .095): P0, P1 = Vector(hang(x, s, .50, -.001)), Vector(hang(x, s, .50, .0022)); N_ = (P1 - P0).normalized(); nimm(zyl(P0, P0 + N_ * .0032, .0105, n=22, f=.0008), 'metall', 'haube', winkel=25); nimm(zyl(P0 + N_ * .003, P0 + N_ * .0095, .0066, n=6, f=.0012), 'metall', 'haube', winkel=20); nimm(zyl(P0 + N_ * .009, P0 + N_ * .013, .0040, n=12, f=.0008), 'metall', 'haube', winkel=25)
# Stutzen, der auf dem Rohr sitzt, mit Querträgern und zwei Klemmschrauben
nimm(dreh([(.0535, 2.205), (.0600, 2.205), (.0615, 2.2065), (.0615, 2.212), (.0588, 2.214), (.0588, 2.36), (.0535, 2.36)], (0, 0, 0), (0, 0, 1), 40), 'gfk', 'haube', winkel=30)
for x in (-.095, .095): nimm(kiste((.030, .235, .006), (x, 0, 2.325), .002), 'innen', 'haube')
nimm(kiste((.22, .040, .005), (0, 0, 2.331), .002), 'innen', 'haube')
for a in (.6, .6 + PI): d = Vector((math.cos(a), math.sin(a), 0)); nimm(zyl(d * .058 + Vector((0, 0, 2.232)), d * .064 + Vector((0, 0, 2.232)), .0075, n=20, f=.0008), 'metall', 'haube', winkel=25); nimm(zyl(d * .0635 + Vector((0, 0, 2.232)), d * .070 + Vector((0, 0, 2.232)), .0052, n=6, f=.001), 'metall', 'haube', winkel=20)
# ---------- Rohr ----------
nimm(dreh([(.0478, 2.34), (.0478, 2.345), (.0525, 2.345), (.0530, 2.3445)] + [(.0530, z) for z in np.linspace(2.30, -.12, 30)] + [(.0, -.12)], (0, 0, 0), (0, 0, 1), 56), 'rohr', 'pfahl', winkel=30)
# ---------- Tafel 14 × 20 cm auf zwei Schellen ----------
def platte(w, h, r, y0, y1, zm, f=.0008):
    P = eckig(w, h, r, 6); n = len(P); K = [(weiter(P, -f), y1), (P, y1 - f * (1 if y1 > y0 else -1)), (P, y0 + f), (weiter(P, -f), y0)]; V = [(p[0], y, zm + p[1]) for q, y in K for p in q]; return richten(netz(V, [tuple(range(n)), tuple(range(3 * n, 4 * n))[::-1]] + [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)]))
ZP = 1.90; nimm(platte(.14, .20, .009, -.0750, -.0720, ZP), 'blech', 'tafel', winkel=25)
for z in (ZP - .084, ZP + .084):
    nimm(dreh([(.0530, -.0065), (.0545, -.0065), (.0545, .0065), (.0530, .0065)], (0, 0, z), (0, 0, 1), 48), 'metall', 'tafel', winkel=25); nimm(kiste((.034, .020, .016), (0, -.0615, z), .0025), 'metall', 'tafel'); nimm(kiste((.018, .016, .017), (0, .060, z), .002), 'metall', 'tafel'); nimm(zyl((-.016, .062, z), (.016, .062, z), .0032, n=10, f=.0006), 'metall', 'tafel')
    nimm(zyl((0, -.0748, z), (0, -.0778, z), .0062, .0050, 18, .0008), 'metall', 'tafel', winkel=25)
# ---------- Verschattung je Ecke (feiner als beim Hubschrauber), Ausgabe ----------
FERTIG = []
for (teil, mat), L in TEILE.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; L[0].name = f'{teil}__{mat}'
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.data.materials.clear(); m = o.modifiers.new('t', 'TRIANGULATE'); m.keep_custom_normals = True; fest(o); FERTIG.append((teil, mat, o))
alleV, alleF = [], []
for teil, mat, o in FERTIG: n = len(alleV); alleV += [v.co.copy() for v in o.data.vertices]; alleF += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
B = BVHTree.FromPolygons(alleV, alleF); K = 60; G = [(lambda z, a: Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)))(math.sqrt((i + .5) / K), TAU * i * .61803) for i in range(K)]; su = 0
for teil, mat, o in FERTIG:
    me = o.data; c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); W = np.ones((len(me.vertices), 4))
    for i, v in enumerate(me.vertices): u, w, d = achsen(v.normal); p = v.co + v.normal * .0012; s = sum(1 for g in G if B.ray_cast(p, u * g.x + w * g.y + d * g.z, .30)[0] is not None); W[i, :3] = max(.06, 1 - s / K) ** 1.1
    c.data.foreach_set('color', W.ravel().astype(np.float32)); me.color_attributes.active_color = c; su += len(me.polygons); print(o.name, len(me.polygons))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=os.path.join(AUS, 'pfahl.glb'), export_format='GLB', export_yup=False, export_texcoords=False, export_normals=True, export_materials='NONE', export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('pfahl.glb', su, 'Dreiecke')
