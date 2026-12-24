# Testszene der Umfrage-Säulen auf einfachen Blöcken: run.py test_saeulen still <breite> <proben> <ordner> t1 t2 …   |   LAND=SH|NW|SL|NI|HB, NAH=1 nah, AUSSCHNITT=1 ganz nah, KARTE=1 echte Karte
from look1 import *; import saeulen as SZ, plan; K_ = os.environ.get('LAND', 'SH')
def build(w, h, spp):
    s = reset(w, h, spp); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; licht(); l = SZ.LAND[K_]
    if os.environ.get('KARTE'):
        for k, v in SZ.FREIRAUM.items(): KH.FREI[k] += v
        KH.karte(float(os.environ.get('DETAIL', 1)))
    else:
        KH.raster(); wasser_mat('kh_meer', '#c3dbe3', '#b2d0da'); b = Bau('meer'); b.box((60, 60, .2), (0, 0, -.1), satin('kh_block_X', CREME)); b.fertig()
        for k in KH.WAHL:
            KH.GR[k] = empty('ort_' + k)
            if k != l: continue
            for p in ringe(k):
                if np.ptp(np.array(p[0]), 0).min() > .1: platte_('block', p, OBEN[k] - .4, OBEN[k], satin('kh_block_' + k, FARBE[k]), .006).parent = KH.GR[k]
    R = SZ.bauen(); cam = camera(50, 4.); x, y, z = SZ.ORT[K_]; nah = int(os.environ.get('NAH', 0)); d, el, az, dz = ((1.75, 27, -5, .17), (1.15, 25, -7, .19), (.62, 26, -9, .25), (.80, 27, -8, .09))[nah]
    def pose(t): R.setze(t); q = (x + float(os.environ.get('DX', 0)), y - (.1 if K_ == 'HB' and nah == 3 else 0), z + dz); cam.data.lens = 50; look(cam, orb(q, d, az, el), q)
    pose.mov, pose.vals, pose.R = R.mov + [cam], R.vals, R; return pose
