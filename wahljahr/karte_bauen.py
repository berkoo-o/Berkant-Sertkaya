# Erzeugt wahljahr/karte.json aus Natural Earth 10m admin_1 (16 Länder, vorher als de_states_ne.json herausgezogen) und den Nachbarländern aus dexit/europe.json (gefiltert). Braucht shapely.
# Länder (Natural Earth 10m) und Nachbarländer (Natural Earth 50m) in Formkoordinaten x = 0,4014·(Länge − 10,45), y = 0,64·(Breite − 51,15),
# jedes Gebiet um GAP eingerückt (feine Fuge) und geöffnet (Zacken und dünne Spitzen weg), damit Extrusion mit Fase sauber bleibt.
import json, sys
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
src_states, src_nb, out = sys.argv[1:4]
GAP, R = 0.005, 0.006
def proj(ring): return [(0.4014 * (lo - 10.45), 0.64 * (la - 51.15)) for lo, la in ring]
def clean(geom, min_area):
    g = geom.buffer(-(GAP + R), join_style='round').buffer(R, join_style='round').simplify(0.0012)
    parts = list(g.geoms) if isinstance(g, MultiPolygon) else [g]
    res = []
    for p in parts:
        if p.is_empty or p.area < min_area: continue
        p = p.buffer(0)
        rings = [list(p.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in p.interiors if Polygon(h).area > 0.0004]
        res.append([[[round(x, 4), round(y, 4)] for x, y in r] for r in rings])
    return res
S = json.load(open(src_states)); states = []; ger = []
for f in S['features']:
    gm = f['geometry']; polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
    geom = unary_union([Polygon(proj(p[0]), [proj(h) for h in p[1:]]).buffer(0) for p in polys]); ger.append(geom)
    states.append({'iso': f['properties']['iso'], 'name': f['properties']['name'], 'polys': clean(geom, 0.0004)})
G = unary_union(ger).buffer(0.002)
N = json.load(open(src_nb)); nbs = []
for c in N['countries']:
    geom = unary_union([Polygon([(x, -z) for x, z in r]).buffer(0) for r in c['polys']]).difference(G)
    p = clean(geom, 0.004)
    if p: nbs.append({'name': c['name'], 'polys': p})
json.dump({'source': 'Natural Earth 10m admin_1 (Länder) und 1:50m (Nachbarn), gemeinfrei; Formkoordinaten x = 0,4014·(Länge − 10,45), y = 0,64·(Breite − 51,15), eingerückt und geglättet',
           'states': states, 'neighbors': nbs}, open(out, 'w'), separators=(',', ':'))
for s in states: print(s['iso'], len(s['polys']), sum(len(r) for p in s['polys'] for r in p))
print('nb', len(nbs), sum(len(r) for c in nbs for p in c['polys'] for r in p))
