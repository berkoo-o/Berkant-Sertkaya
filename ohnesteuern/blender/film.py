"""Bilder des ganzen Films:  python film.py <ordner> <breite> <strahlen> <von> <bis> [<schritt>]
von, bis, schritt in Bildern (50 je Sekunde, bis ausgeschlossen); vorhandene Bilder werden übersprungen, deshalb lässt sich jeder Lauf fortsetzen. Dateien f0000.png …
Nimmt alle Bausteine, die es gibt (kasse, leitungen, strasse, verkehr, lohn); mit OHNE=lohn,verkehr lassen sich welche weglassen."""
import sys, os, time, importlib; from zeig import Sperre
BAUSTEINE = ('kasse', 'leitungen', 'strasse', 'verkehr', 'lohn')
def aufbau(w, spp, fein=False):
    from stadt import *; import zeit
    s_ = reset(w, round(w * 16 / 9), spp, 50); c = s_.cycles; c.denoising_prefilter = 'ACCURATE' if fein else 'FAST'; c.transparent_max_bounces = 48; c.max_bounces = 7; c.adaptive_threshold = .012 if fein else .03; c.sample_clamp_indirect = 4
    H = os.path.dirname(os.path.abspath(__file__)); mods = [m for m in BAUSTEINE if os.path.exists(f'{H}/{m}.py') and m not in os.environ.get('OHNE', '').split(',')]
    S = Stadt(loch='strasse' in mods); T = [importlib.import_module(m).Teil(S) for m in mods]; licht_und_himmel(); cam = kamera(blende=.05); K = importlib.import_module('kamera')
    def pose(t): K.stelle(cam, t); S.pose(t, cam); [x.pose(t, cam) for x in T]; bpy.context.view_layer.update()
    return pose, zeit
if __name__ == '__main__':
    out, w, spp, von, bis = os.path.abspath(sys.argv[1]), *map(int, sys.argv[2:6]); step = int(sys.argv[6]) if len(sys.argv) > 6 else 1; os.makedirs(out, exist_ok=True); platz = Sperre('platz', 3).__enter__(); t0 = time.time()
    with Sperre('bau', 2): pose, zeit = aufbau(w, spp, w >= 900)
    from stadt import render
    print('Aufbau', round(time.time() - t0, 1), 's', flush=True)
    with Sperre('gpu'):
        for f in range(von, min(bis, zeit.N), step):
            p = os.path.join(out, f'f{f:04d}.png')
            if os.path.exists(p): continue
            t1 = time.time(); pose(f / 50); t2 = time.time(); r = render(p); print(f, round(t2 - t1, 2), '+', round(r, 2), 's', flush=True)
