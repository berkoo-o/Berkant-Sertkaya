"""Motiv fürs Thumbnail (Galerie A), freigestellt: thumb.py <px> <spp> <ausgabe.png> [sekunde] – das Rathaus mitten im Einsturz auf einer kleinen Platte, ohne Nachbarschaft"""
import sys, os, importlib, vorrat
if __name__ == '__main__':
    px, spp, out = int(sys.argv[1]), int(sys.argv[2]), os.path.abspath(sys.argv[3]); t = float(sys.argv[4]) if len(sys.argv) > 4 else 1.30
    from umfeld import *
    S = reset(px, px, spp, 50); c = S.cycles; c.denoising_prefilter = 'ACCURATE'; c.transparent_max_bounces = 48; c.max_bounces = 7; c.diffuse_bounces = 3; c.adaptive_threshold = .012; c.sample_clamp_indirect = 4
    G = importlib.import_module('g_rathaus'); H = G.bauen(); licht_und_himmel(); X = vorrat.haus('g_rathaus'); assert X is not None, 'Einsturz fehlt'
    x0, x1, y0, y1 = G.X0 - 1.85, G.X1 + 2.15, -8.3, G.Y1 + 1.4          # die Platte reicht vorn etwas weiter, damit der Schutt darauf liegt
    def eigene_platte(pf, *a, **k): flaeche(x0, x1, y0, y1, -.12, .002, pf); flaeche(x0 - .3, x1 + .3, y0 - .3, y1 + .3, -1.0, -.10, holz('#b98d5c', '#93683c', 0, .4, .25), .06)
    G.platte = eigene_platte; G.umfeld(); st = Staub(H, X, **G.STAUB); kr = Kruemel(H, X, **getattr(G, 'KRUEMEL', {}))
    cam = kamera(ziel=(.15, .6, 5.6), azimut=-30, hoehe=23, weite=30., blende=.01); cam.data.dof.use_dof = False; cam.data.lens *= 16 / 9          # quadratisches Bild: gleiche Weite wie im Hochformat
    S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.use_motion_blur = False
    stellen(H, X, t * 50); st.pose(t * 50, cam); kr.pose(t * 50); innenlicht(H, t, G.LICHT_AUS); bpy.context.view_layer.update(); n = 0
    for o in H.teile:          # Stücke, die über den Rand der kleinen Platte ragen, weglassen
        q = o.matrix_world.translation
        if not (x0 + .8 < q.x < x1 - .8 and y0 + 1.7 < q.y < y1 - .3): n += 1; [setattr(k, 'hide_render', True) for k in (o, *o.children_recursive)]
    print(n, 'Stücke am Rand weggelassen'); print(round(render(out), 1), 's')
