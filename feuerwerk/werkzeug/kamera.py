# Kameratempo je Bild für den Ton (feuerwerk/fahrt.json) und eine Übersicht zu Tempo, Beschleunigung und Drehung: python feuerwerk/werkzeug/kamera.py <kam.json aus kamera.mjs>, im Hauptordner starten. Der Film ist eine geschlossene Schleife (Bild N = Bild 0).
import json, sys, numpy as np
o = np.array(json.load(open(sys.argv[1]))); n = len(o); r = np.concatenate([o[-50:], o, o[:50]]); r[:, 3] = np.unwrap(r[:, 3], period=360); ab = lambda x: np.gradient(x, 1 / 50, axis=0)
v = ab(r); a = ab(v)[50:50 + n]; v = v[50:50 + n]; sp = np.linalg.norm(v[:, :3], axis=1); ac = np.linalg.norm(a[:, :3], axis=1); dr = np.hypot(v[:, 3], v[:, 4])
json.dump({'dt': .02, 'v': [round(float(x), 3) for x in sp]}, open('feuerwerk/fahrt.json', 'w'))
for i in range(0, n, 25): j = slice(i, i + 25); print(f'{i / 50:5.1f} x {o[i, 0]:6.1f} y {o[i, 1]:6.1f} z {o[i, 2]:5.1f} | v {sp[j].mean():5.1f} (max {sp[j].max():5.1f}) a {ac[j].max():6.1f} | Drehung {dr[j].max():5.1f}°/s')
