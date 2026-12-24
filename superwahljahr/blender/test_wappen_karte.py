# Wappen und Kalender in der ganzen Szene (sz.py) mit den vorgeschlagenen Orten: ORTE=neu|alt; Kamera je Land, wechselt nach der Zeit; KAM=szene nimmt die echte Kamerafahrt
import os, plan
if os.environ.get('ORTE', 'neu') == 'neu':
    plan.WAPPEN.update(SH=(-.21, 1.94, .264), SL=(-1.565, -1.01, .264), HB=(-.655, 1.29, .384), NI=(-.34, .93, .264)); plan.KALENDER.update(SL=(-.98, -1.07, .050), NI=(-.28, .60, .264)); plan.WZ['musikanten'] = (-.70, 1.185, 'HB')
from karte_hell import *; import sz; from look1 import orb
def build(w, h, spp):
    P = sz.build(w, h, spp); cam = P.cam
    def pose(t):
        P(t)
        if os.environ.get('KAM') == 'szene': return
        k = max((q for q in plan.REIHE if plan.AN[q] <= t + .5), key=lambda q: plan.AN[q], default='SH'); a, b = Vector(plan.WAPPEN[k]), Vector(plan.KALENDER[k]); z = (a + b) / 2 + Vector((.10, 0, .13)); cam.data.lens = 50; look(cam, orb(z, 1.9 if k != 'SL' else 2.1, -8, 31), z); cam.data.dof.aperture_fstop = 5.6
    pose.mov, pose.vals = P.mov, P.vals; return pose
