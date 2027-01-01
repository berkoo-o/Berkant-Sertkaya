"""Kollisionsprüfung: STATION=mod:Klasse python st_tafel_pruef.py t0 t1 schritt nameA,nameB – schneidet A (bewegt) irgendwo B? Ausgabe: Zeiten mit Treffern"""
import sys, os, importlib; from st_basis import *; from mathutils.bvhtree import BVHTree
reset(100, 178, 1); mo, kl = os.environ['STATION'].split(':'); S = getattr(importlib.import_module(mo), kl)(); t0, t1, dt = map(float, sys.argv[1:4]); P = [x.split('+') for x in sys.argv[4].split(',')]
def baum(n):
    o = bpy.data.objects[n]; M = o.matrix_world; return BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
for a, b in P:
    T = []
    for t in np.arange(t0, t1 + 1e-6, dt):
        S.setze(**S.probe(t)); bpy.context.view_layer.update(); n = len(baum(a).overlap(baum(b)))
        if n: T.append((round(float(t), 2), n))
    print(a, b, 'Treffer:', T[:12], len(T))
