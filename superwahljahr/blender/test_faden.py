# Testszene für faden.py: SICHT=nah|sh|a|ni|hb|total|rat, KARTE=1 echte Karte, sonst glatte Blöcke mit Platzhaltern
import plan, os
import karte_hell as KH; from karte_hell import *; import faden; from sz import licht, orb as _orb, kamera
def orb(z, d, az, el): return Vector(_orb(z, d, az, el)[:3])
def ersatz():
    b = Bau('meer'); b.box((60, 60, .2), (0, 0, -.1), M('tm', '#c3dbe3', .3)); b.fertig()
    for k in LD: [platte_('b' + k, p, -.01, OBEN[k] if k in WAHL else ZF, satin('t_' + (k if k in WAHL else 'X'), TONE(k)['c']), .004) for p in ringe(k)]
    for k in WAHL: KH.GR[k] = empty('gr' + k)
def platzhalter():
    m = M('platz', '#ffffff', .4)
    for k in plan.REIHE:
        b = Bau('p'); x, y, z = plan.WAPPEN[k]; b.box((.24, .02, .29), (x, y, z + .295), M('p' + k, FARBE[k], .3), .004); b.box((.012, .012, .15), (x, y, z + .075), m); x, y, z = plan.KALENDER[k]; b.box((.22, .08, .21), (x, y, z + .105), m, .004); x, y, z = plan.SAEULEN[k]; n = len(plan.UMFRAGE[k])
        for i, (pa, v) in enumerate(plan.UMFRAGE[k]): b.box((plan.SB, plan.SB, v * plan.KS), (x + (i - (n - 1) / 2) * plan.SA, y, z + v * plan.KS / 2), M('q' + pa, plan.PARTEI[pa], .3), .003)
        b.fertig()
def build(w, h, spp):
    s = reset(w, h, spp); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; licht()
    for k, x, y, r in faden.PLATZ: KH.FREI[k].append((x, y, r)); k == 'HB' and KH.FREI['NI'].append((x, y, r))
    KH.karte(1.) if os.environ.get('KARTE') else (raster(), ersatz()); os.environ.get('PLATZ') and platzhalter(); R = faden.bauen(); cam = camera(50, 2.4); si = os.environ.get('SICHT', 'nah')
    def pose(t):
        t0 = time.time(); R.setze(t); dt = time.time() - t0; print('setze', round(dt * 1000, 1), 'ms') if os.environ.get('ZEIT') else None; t = t
        if si == 'film': c = kamera(t); cam.data.lens = c[6]; look(cam, tuple(c[:3]), tuple(c[3:6])); return
        z, d, az, el, l, f = {'nah': ((-.02, 1.60, .44), .85, -8, 24, 50, 4), 'fuss': ((-.02, 1.60, .32), .55, -8, 30, 50, 5), 'nw': ((-.50, .262, .47), .8, 8, 26, 50, 4), 'a': ((-.15, .95, .42), 2.6, 6, 32, 50, 2.4), 'ni': ((.10, .74, .45), 1.2, -6, 28, 50, 3), 'hb': ((-.45, 1.15, .55), 1.1, 6, 27, 50, 3), 'total': ((-.4, .35, .1), 6.4, 0, 40, 50, 2), 'rat': ((.9, .75, .25), 2.2, -4, 32, 50, 2.4), 'tip': (tuple(R.hu.location), .45, -20, 25, 50, 5)}[si]; cam.data.lens = l; cam.data.dof.aperture_fstop = f; look(cam, orb(z, d, az, el), z)
    pose.mov, pose.vals = R.mov + [cam], R.vals; pose.netz = R.netz; return pose
