# Bildlage der Fototafeln beim Rückzug aus den Fenstern (nur nötig, wenn sich die Flüge ändern): python ecken_rechnen.py → ecken.json
import sys, json; sys.path.insert(0, '.'); from film import *
S = reset(108, 192, 1, P.FPS); F = Film([]); F.innen = lambda n, t: _I(F, n, t); T, E = [], []
def _I(F, n, t):
    if n not in F.G: m = laden(MODULE.index(n) + 1); m.wurzel.location = ort(P.M[n][0]); bpy.context.view_layer.update(); F.G[n] = m
    return Film.innen(F, n, t)
for a, b, A, B in P.FLUEGE:
    if A in FOTO_IM_FENSTER:
        for i in range(int(round((b - a) * 100)) + 1):
            t = min(a + i / 100, b - 1e-4); T.append(round(t, 4)); E.append([[round(float(v), 6) for v in q] for q in F.ecken(t)])
json.dump({'t': T, 'e': E}, open('ecken.json', 'w')); print(len(T), 'Zeitpunkte', [k for k in F.G]); print(E[0], E[-1])
