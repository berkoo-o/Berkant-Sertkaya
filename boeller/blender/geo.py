"""Länder, Küsten und Grenzen aus world-atlas (Natural Earth 1:10 Mio., gemeinfrei) als Punktfolgen in Grad"""
import json, numpy as np
P_ = '/tmp/claude-0/s/292135342584/scratchpad/bo/npm/x_world-atlas-2.0.2/package/countries-10m.json'
class Karte:
    def __init__(s, pfad=P_):
        T = json.load(open(pfad)); k, v = T['transform']['scale'], T['transform']['translate']; s.A = []
        for a in T['arcs']: q = np.cumsum(np.array(a, float), 0); s.A.append(q * k + v)
        s.L = {}
        for g in T['objects']['countries']['geometries']: s.L[g['properties']['name']] = g
    def _ring(s, r):
        O = []
        for i, a in enumerate(r): p = s.A[a] if a >= 0 else s.A[~a][::-1]; O.append(p if i == 0 else p[1:])
        return np.concatenate(O)
    def ringe(s, name):
        """äußere und innere Ringe eines Landes (N×2, Länge/Breite)"""
        g = s.L[name]; P = [g['arcs']] if g['type'] == 'Polygon' else g['arcs']; return [[s._ring(r) for r in p] for p in P]
    def boegen(s, name):
        g = s.L[name]; P = [g['arcs']] if g['type'] == 'Polygon' else g['arcs']; return {(a if a >= 0 else ~a) for p in P for r in p for a in r}
    def grenze(s, a, b):
        """gemeinsame Grenzlinien zweier Länder"""
        return [s.A[i] for i in sorted(s.boegen(a) & s.boegen(b))]
if __name__ == '__main__':
    K = Karte(); G = K.grenze('Netherlands', 'Germany'); print(len(G), [len(g) for g in G], [g[[0, -1]].round(2).tolist() for g in G]); print([n for n in K.L if n[:3] in ('Net', 'Ger', 'Bel', 'Swi', 'Aus', 'Ire', 'Lux', 'Den', 'Cze', 'Pol', 'Fra')])
