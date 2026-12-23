"""Stil 1, so geht es weiter: ein paar Schritte die Straße hinunter, der Blick wandert zum Laden am Straßenrand, der Böller bleibt in der Hand.
STATION=st_x:Klasse, SEITE=-1 (links, Niederlande) oder 1 (rechts, Deutschland)"""
import os, importlib, SA2
from SA2 import *
def build(w, h, spp):
    po = SA2.build(w, h, spp); cam, GR, wu, sn, dr, LW, LK, LV, LF = po.mov[:9]; q_ = int(os.environ.get('SEITE', -1)); YS = 13.12 if q_ < 0 else 13.52
    for q in list(bpy.data.objects):        # Haus an der Stelle der Station, Zuschauer davor und die nächste Laterne räumen
        n = q.name.split('.')[0]; nah = q.location.x * q_ > 0
        if n == 'haus' and nah and abs(q.location.y - YS) < 3.: q.hide_render = True
        if n == 'mensch' and nah and abs(q.location.y - YS) < 4.2: q.hide_render = True
        if n == 'laterne' and nah and abs(q.location.y - 11) < 1.6: q.hide_render = True
    mod, kl = os.environ.get('STATION', 'st_nl:LadenNL').split(':'); K = getattr(importlib.import_module(mod), kl); st = K((q_ * (HF - .1), YS, .12), -q_ * math.pi / 2, (5.4 if q_ < 0 else 6.1) / K.masse[0])
    rig = empty('rig'); [setattr(q, 'parent', rig) for q in (GR, sn, LW, LK, LV, LF)]; F = math.radians(74 if q_ < 0 else -68); C = Vector((-q_ * 1.75, YS - 1.75, 1.62)); R_ = Matrix.Rotation(F, 3, 'Z'); tag = float(os.environ.get('TAG', 3.4 if q_ < 0 else .1))
    def pose(t):
        po(tag); c = cam.location.copy(); rig.rotation_euler = (0, 0, F); rig.location = C - R_ @ c + R_ @ Vector((.120 if tag > 1 else .100, .05, -.078)); look(cam, C, (q_ * HF, YS + .15, 1.60)); cam.data.dof.focus_distance = 5.8; cam.data.dof.aperture_fstop = 9.; cam.data.lens = 21; st.setze(**st.probe(t))
        if q_ > 0: dr.rotation_euler = (0, 0, math.pi / 2)      # am deutschen Laden zeigt der Anhänger nur die Kante
        for o in bpy.data.objects:
            if o.name.startswith(('schein', 'dunst', 'rauch')): o.hide_render = True
    pose.netz = lambda t: po.netz(tag); pose.mov, pose.vals, pose.cam = [], [], cam; return pose
