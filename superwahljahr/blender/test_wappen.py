# Testszene Wappen und Kalender: SZENE=block (schlichte Blöcke, schnell) oder karte (echte Karte); LAND=SH, SICHT=wappen|kalender|spirale|beide|hinten
from karte_hell import *; import karte_hell as KH, wappen as WP, plan
from look1 import licht, orb
def build(w, h, spp):
    s = reset(w, h, spp); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; licht(); k = os.environ.get('LAND', 'SH'); WP.freihalten()
    if os.environ.get('SZENE', 'block') == 'karte': KH.karte(float(os.environ.get('DETAIL', .6)))
    else:
        raster(); b = Bau('boden'); b.box((6, 6, .05), (0, 0, .025), satin('t_boden', CREME)); b.fertig()
        for q in WAHL: x, y, z = plan.WAPPEN[q]; kx, ky, kz = plan.KALENDER[q]; GR[q] = empty('gr' + q); b = Bau('block' + q); T = TONE(q); b.box((.40, .30, z - .05), (x, y + .06, z / 2 + .025), satin('t_b' + q, T['c']), .008); kz > .06 and WP.KALLAND[q] == q and b.box((.36, .30, kz - .05), (kx, ky, kz / 2 + .025), satin('t_b' + q, T['c']), .008); b.fertig().parent = GR[q]
        kx, ky, kz = plan.KALENDER['HB']; b = Bau('blockn'); b.box((.36, .34, kz - .05), (kx, ky, kz / 2 + .025), satin('t_bNI', TONE('NI')['c']), .008); b.fertig()
    R = WP.bauen(); cam = camera(50, 5.6)
    def pose(t):
        K_ = [q for q in os.environ.get('LAND', 'SH').split(',')]; k = K_[int(t) % len(K_)] if len(K_) > 1 else K_[0]; sicht = os.environ.get('SICHT', 'beide'); a, b = Vector(plan.WAPPEN[k]), Vector(plan.KALENDER[k]); R.setze(t + (plan.DATUM[k] if os.environ.get('REL') else 0))
        z, d, az, el = {'wappen': (a + Vector((0, 0, .27)), .95, -10, 27), 'kalender': (b + Vector((0, 0, .09)), .72, -8, 30), 'spirale': (b + Vector((-.05, 0, .19)), .30, -25, 30), 'beide': ((a + b) / 2 + Vector((0, 0, .17)), 1.7, -10, 30), 'hinten': (b + Vector((0, 0, .1)), .9, 150, 28), 'seite': (b + Vector((0, 0, .1)), .8, -80, 12)}[sicht]; look(cam, orb(z, d, az, el), z)
    pose.mov, pose.vals = R.mov + [cam], R.vals; pose.R = R; return pose
