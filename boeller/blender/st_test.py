"""Prüfstand für die Stationen: STATION=st_tafel:Sehtafel LICHT=nacht|schnee|all SEITE=<Grad> HOCH=<Grad> NAH=<Faktor> run.py st_test still 400 16 <ordner> 0 1.5 3"""
import os, importlib
from st_basis import *
def build(w, h, spp):
    mo, kl = os.environ['STATION'].split(':'); licht = os.environ.get('LICHT', 'nacht'); az, el, nah = (float(os.environ.get(k, v)) for k, v in (('SEITE', 0), ('HOCH', 7), ('NAH', 1)))
    s = reset(w, h, spp, int(os.environ.get('FPS', 25))); s.cycles.max_bounces = 7; s.cycles.transparent_max_bounces = 40; s.view_settings.exposure = .25
    S_ = getattr(importlib.import_module(mo), kl)(); B, T, H = S_.masse; ziel = Vector(S_.ziel or (0, 0, H / 2)); d = S_.abstand or max(B / .84 / .405, H / .46 / .72) + T / 2; cam = camera(50, 4.); cam.data.clip_end = 5000; cam.data.clip_start = .02
    if licht == 'nacht':
        world(color='#16244a', strength=.55); flaeche('boden', -60, 60, -40, 60, 0, nass_mat()); area('laterne', (-.7 * d, -.9 * d, 1.0 * d), ziel, .3 * d, 20 * d * d, (1., .82, .60)); area('mond', (1.0 * d, .4 * d, 1.2 * d), ziel, .5 * d, 12 * d * d, (.55, .70, 1.))
    elif licht == 'schnee':
        from SB import schnee_mat
        world(color='#33497a', strength=.9); flaeche('boden', -60, 60, -40, 60, 0, schnee_mat()); area('laterne', (-.9 * d, -.5 * d, 1.1 * d), ziel, .25 * d, 8 * d * d, (1., .84, .62)); area('mond', (1.1 * d, .5 * d, 1.2 * d), ziel, .5 * d, 11 * d * d, (.62, .76, 1.))
    else:
        world(color='#010204', strength=1.); flaeche('boden', -60, 60, -40, 60, 0, mat('karte', '#0b1426', .55, noise=.5, nscale=.6)); area('haupt', (-.8 * d, -.8 * d, 1.0 * d), ziel, .35 * d, 15 * d * d, (1., .95, .88)); area('kante', (.9 * d, .9 * d, .8 * d), ziel, .4 * d, 16 * d * d, (.45, .66, 1.))
    a, e = math.radians(az), math.radians(el); p = ziel + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * d / nah; p.z = max(p.z, .12); look(cam, p, ziel)
    def pose(t):
        S_.setze(**S_.probe(t))
        if hasattr(S_, 'zeit'): S_.zeit(t, cam)     # freiwillig: was von selbst weiterläuft (Flamme, Funken), nur abhängig von t
    pose.mov, pose.vals, pose.cam = list(S_.mov), list(S_.vals), cam; pose.netz = pose; return pose
