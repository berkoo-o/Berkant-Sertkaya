"""Stil 2, so geht es weiter: Die Kugel bleibt stehen, das Schneegestöber verdeckt den Umbau, und die nächste Station steht darin. STATION=st_x:Klasse wählt sie."""
import os, SB2, importlib
from SB2 import *
_schild = SB2.schild
def schild1(name, B, H, l, r):
    """Messingschild mit einem einzigen Wort in der Mitte (statt zweier Länder)"""
    t = os.environ.get('SCHILD', 'ÖSTERREICH'); alt = PD.Draw
    class E:                                  # zeichnet Trennstrich und zweites Wort nicht
        def __init__(s, im): s.d = alt(im)
        def rounded_rectangle(s, *a, **k): s.d.rounded_rectangle(*a, **k)
        def line(s, *a, **k): pass
        def text(s, xy, w, **k):
            if w == l: s.d.text((800, xy[1]), t, **k)
    class P_: Draw = E
    SB_ = __import__('SB'); q = SB_.PD; SB_.PD = P_
    try: return _schild(name, B, H, l, r)
    finally: SB_.PD = q
SB2.schild = schild1
def build(w, h, spp):
    po = SB2.build(w, h, spp); cam = po.cam; weg = ('haus', 'sd', 'gfenster', 'giebelfenster', 'laterne', 'schein', 'fahne', 'mensch', 'grenze', 'bord', 'fahrbahn', 'traeger', 'figur', 'schneedach', 'schnee')
    for q in list(bpy.data.objects):
        n = q.name.split('.')[0].lower()
        if n.startswith(weg) and n not in ('schneerand',): q.hide_render = True
        if q.type == 'LIGHT' and n in ('laterne', 'figurlicht'): q.hide_render = True
        if n.startswith('tanne') and math.hypot(q.location.x, q.location.y) < 11.5: q.hide_render = True
    for q in po.mov[1:5]: q.hide_render = True; [setattr(c, 'hide_render', True) for c in q.children_recursive]
    # neuer Schneeboden als flache Kuppe
    n = 90; r = rng(8); X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); k = np.sqrt(np.maximum(X ** 2 + Y ** 2, 1e-9)); mx = np.maximum(abs(X), abs(Y)); X, Y = X * mx / k * (RB - .05), Y * mx / k * (RB - .05); from scipy.ndimage import gaussian_filter as gf
    hu = gf(r.normal(size=X.shape), 4.); hu /= abs(hu).max(); d = np.hypot(X, Y); Z = .16 + .32 * hu * np.clip((d - 6) / 5, 0, 1) + .25 * np.clip((d - 9) / 6, 0, 1); meshob('neuschnee', np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], [[(0, 0)] * 4] * (n - 1) ** 2, [0] * (n - 1) ** 2, [schnee_mat()], True)
    mod, kl = os.environ.get('STATION', 'st_ort:OrtsschildAT').split(':'); K = getattr(importlib.import_module(mod), kl); B_, _, H_ = K.masse; g = min(21. / B_, 17. / H_, 6.); st = K((0, float(os.environ.get('YS', -1.5)), .12), 0., g, licht=1.)
    l = bpy.data.lights.new('stationslicht', 'AREA'); l.size = 7; l.energy = 3400; l.color = (1., .94, .86); o = link(bpy.data.objects.new('stationslicht', l)); o.location = (-7.5, -13.5, 13.); o.rotation_euler = (Vector((0, 0, 5)) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = o.visible_camera = o.visible_transmission = False
    def pose(t):
        po(6.0); st.setze(**st.probe(t))
    pose.netz = lambda t: po.netz(6.0 + .3 * t); pose.mov, pose.vals, pose.cam = [], [], cam; return pose
