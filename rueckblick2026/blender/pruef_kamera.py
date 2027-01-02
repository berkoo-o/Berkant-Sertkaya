# pruef_kamera.py [t0 t1]: fährt die Kamera in 0,02-s-Schritten ab und meldet Sprünge (Ort, Richtung) und zu geringe Abstände zu festen Teilen
import sys; sys.path.insert(0, '.'); from film import *
w = wand(108, 192, 1); F = w.film; S = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); alt = None; mn = []; R = [Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) for a in np.linspace(0, TAU, 12, endpoint=False) for b in (-.9, 0, .9)]
t0, t1 = [float(x) for x in sys.argv[1:3]] if len(sys.argv) > 2 else (0, P.DUR); n = int(round((t1 - t0) * 50)); K = []
for i in range(n + 1):
    t = t0 + i / 50; k = F.kamera(t if t < P.DUR else t - P.DUR); K.append((t, k))
V = [((b[1][0] - a[1][0]).length * 50, math.degrees(a[1][1].angle(b[1][1])) * 50, abs(b[1][3] - a[1][3]) * 50) for a, b in zip(K, K[1:])]
print('größte Geschwindigkeit', round(max(v[0] for v in V), 2), 'größte Drehung °/s', round(max(v[1] for v in V), 1)); weich = lambda nr, t: any(abs(t - x) < .03 for x in list(P.AB.values()) + [f[0] for f in P.FLUEGE if f[2] in FOTO_IM_FENSTER])
for i in range(1, len(V)):
    d, r = abs(V[i][0] - V[i - 1][0]), abs(V[i][1] - V[i - 1][1])
    if (d > .9 or r > 14) and not weich(0, K[i][0]): print('Ruck bei', round(K[i][0], 2), 'Tempo', round(V[i - 1][0], 2), '->', round(V[i][0], 2), 'Drehung', round(V[i - 1][1], 1), '->', round(V[i][1], 1))
for a, b, A, B in P.FLUEGE:
    w((a + b) / 2); w.vor((a + b) / 2); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = (9, 0, '')
    for t in np.arange(a + .02, b, .04):
        p = F.kamera(t)[0]
        for r in R:
            ok, q, _, _, o, _ = S.ray_cast(dg, p, r, distance=.6)
            if ok and 'flocke' not in o.name and 'scheibe' not in o.name and (q - p).length < m[0]: m = ((q - p).length, t, o.name)
    print('Flug', A, '->', B, 'kleinster Abstand', round(m[0], 3), 'bei', round(m[1], 2), m[2], '· weitester Abstand zur Wand', round(-min(F.kamera(t)[0].y for t in np.arange(a, b, .05)), 2), flush=True)
