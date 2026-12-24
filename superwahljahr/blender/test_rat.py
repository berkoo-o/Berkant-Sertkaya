# Testszene für rat.py: KARTE=0 einfacher Block, sonst die echte Karte mit DETAIL; KAM = Blickwinkel
import karte_hell as KH, rat; from look1 import *
def build(w, h, spp):
    s = reset(w, h, spp); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.look = 'None'; licht()
    if os.environ.get('KARTE', '1') == '1':
        for k in rat.FREI_LAND: KH.FREI[k].append(rat.FREI_KREIS)
        KH.karte(float(os.environ.get('DETAIL', .5)))
    else: box('meer', (60, 60, .2), (0, 0, -.1), KH.wasser_mat('kh_meer', '#c3dbe3', '#b2d0da')); box('block_BB', (2.4, 2.4, .06), (1.2, .7, .02), KH.satin('kh_block_X', plan.CREME), .004)
    R = rat.bauen(); cam = camera(50, float(os.environ.get('BL', 4.))); g = R.gestoppt_ort(); m = Vector(plan.RATM); wahl = os.environ.get('KAM', 'mod'); print('gestoppt', g, 'geld', R.geld_ort())
    def pose(t):
        R.setze(t); z, d, az, el, l = {'mod': (m + Vector((0, .12, .05)), 2.1, 0, 32, 50), 'nah': (m + Vector((0, -.25, .1)), 1.25, 0, 32, 50), 'halb': (m + Vector((0, .05, .1)), 1.35, -22, 28, 50), 'weit': (Vector((-.1, .5, .2)), 4.2, 6, 38, 50), 'sitz': (m + Vector((0, .3, .12)), .85, 0, 30, 50)}[wahl]; cam.data.lens = l; look(cam, orb(z, d, az, el), z)
    pose.mov = [cam] + R.mov; pose.vals = R.vals; pose.R = R; return pose
