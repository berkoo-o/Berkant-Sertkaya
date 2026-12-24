"""Prüfbilder der ganzen Stadt oder einzelner Bausteine zur Videozeit t:
    python probe.py <module> <gebäude> <ordner> <breite> <strahlen> <bild> …
    module   = kasse,leitungen,strasse,verkehr,lohn (Komma, oder – für keins); jedes Modul hat eine Klasse Teil(S) mit pose(t, cam)
    gebäude  = theater,feuerwehr,… | alle | – (nur Straßen und Boden, baut in Sekunden)
    bild     = t@x,y,z,azimut,hoehe,weite,abstand   (Blick in Stadtkoordinaten; Abstand 110 = Tele wie in den Einzelbildern, 40 … 60 = Weitwinkel)   oder nur t = Kamera aus kamera.py"""
import sys, os, importlib; from zeig import Sperre
if __name__ == '__main__':
    mods = [m for m in sys.argv[1].replace('–', '-').split(',') if m != '-']; ge = sys.argv[2].replace('–', '-'); out, w, spp = os.path.abspath(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); os.makedirs(out, exist_ok=True)
    platz = Sperre('platz', 3).__enter__()
    with Sperre('bau', 2):
        from stadt import *; import zeit
        s_ = reset(w, round(w * 16 / 9), spp, 50); c = s_.cycles; c.denoising_prefilter = 'FAST'; c.transparent_max_bounces = 48; c.max_bounces = 7; c.adaptive_threshold = .03; c.sample_clamp_indirect = 4
        wer = () if ge == '-' else tuple(PLATZ) if ge == 'alle' else tuple(ge.split(',')); S = Stadt(wer, loch='strasse' in mods); T = [importlib.import_module(m).Teil(S) for m in mods]; licht_und_himmel(); cam = kamera(blende=.05)
    with Sperre('gpu'):
        for v in sys.argv[6:]:
            t, _, a = v.partition('@'); t = float(t)
            if a: a = [float(q) for q in a.split(',')]; blick(cam, a[:3], *a[3:7], blende=.05 if a[6] > 60 else .4)
            else: importlib.import_module('kamera').stelle(cam, t)
            S.pose(t, cam); [x.pose(t, cam) for x in T]; bpy.context.view_layer.update(); p = os.path.join(out, f't{t:06.2f}' + ('_' + '_'.join(f'{q:g}' for q in a) if a else '') + '.png'); print(p, round(render(p), 1), 's', flush=True)
