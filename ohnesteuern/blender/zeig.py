"""Bilder eines Gebäudes: python zeig.py <modul> <ausgabeordner> <breite> <strahlen> <zeit> [<zeit> …]
zeit = Sekunde im Einsturz; 0 = heil. Mit „nah:x,y,z,weite“ statt einer Zeit zusätzlich eine Nahaufnahme im heilen Zustand.
Das Modul (g_<name>.py) liefert: bauen() → Haus, umfeld() (Umgebung, ruft platte(…) auf), start(o, c), PHYSIK = dict(…), KAMERA = dict(…), wahlweise STAUB = dict(…).
LICHT_AUS = Sekunde, ab der die Innenlampen über LICHT_DAUER (0,4 s) verlöschen (kurz davor flackern sie), LICHT_REST = Anteil, der bleibt.
Sperren: Es läuft immer nur ein Render auf der Grafikkarte, höchstens zwei Aufbauten gleichzeitig. Der Einsturz wird je Fassung nur einmal gerechnet.
FUNCTION_PARALLEL=1 schaltet die Sperren ab: Auf dem gemieteten Rechner laufen mehrere Blender absichtlich nebeneinander."""
import sys, os, time, hashlib, importlib, vorrat; from vorrat import abdruck
try: import msvcrt; _zu = lambda f: msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1); _auf = lambda f: msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
except ImportError:
    try: import fcntl; _zu = lambda f: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); _auf = lambda f: fcntl.flock(f, fcntl.LOCK_UN)          # Linux
    except ImportError: _zu = _auf = lambda f: None
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); os.environ.setdefault('FUNCTION_GPU', 'OPTIX')
LAGER = os.path.join(HIER, '..', '..', 'pc-out', 'ohnesteuern'); os.makedirs(LAGER, exist_ok=True)
class Sperre:
    """Dateisperre; fällt von selbst weg, wenn das Programm endet"""
    def __init__(s, name, plaetze=1): s.p = [os.path.join(LAGER, f'sperre_{name}{i}') for i in range(plaetze)]
    def __enter__(s):
        t = time.time(); s.f = None
        if os.environ.get('FUNCTION_PARALLEL'): return s
        while True:
            for q in s.p:
                f = open(q, 'a+')
                try: f.seek(0); _zu(f); s.f = f; print('Sperre', os.path.basename(q), 'nach', round(time.time() - t), 's', flush=True); return s
                except OSError: f.close()
            time.sleep(1.5)
    def __exit__(s, *a):
        if s.f: s.f.seek(0); _auf(s.f); s.f.close()
if __name__ == '__main__':
    mod, out, w, spp = sys.argv[1], os.path.abspath(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); Z = sys.argv[5:]; os.makedirs(out, exist_ok=True); platz = Sperre('platz', 3).__enter__()     # höchstens drei Szenen gleichzeitig im Arbeitsspeicher
    with Sperre('bau', 2):
        from umfeld import *
        t0 = time.time(); S = reset(w, round(w * 16 / 9), spp, 50); c = S.cycles; c.denoising_prefilter = 'FAST' if w < 900 else 'ACCURATE'; c.transparent_max_bounces = 48; c.max_bounces = 7; c.diffuse_bounces = 3; c.adaptive_threshold = .03 if w < 900 else .012; c.sample_clamp_indirect = 4
        G = importlib.import_module(mod); H = G.bauen(); print('Haus', len(H.teile), 'Stücke', round(time.time() - t0, 1), 's', flush=True); licht_und_himmel(**getattr(G, 'LICHT', {})); cam = kamera(**G.KAMERA); X = None
        zeiten = [float(z) for z in Z if not z.startswith('nah:')]
        if any(z > 0 for z in zeiten):
            X = vorrat.haus(mod)
            if X is None: vorrat.nur_pc(f'lagen_{mod}_{abdruck(mod)}'); X = physik(H, G.start, **G.PHYSIK); np.savez_compressed(os.path.join(LAGER, f'lagen_{mod}_{abdruck(mod)}.npz'), x=X)
            d = np.linalg.norm(X[1, :, :3] - X[0, :, :3], axis=1).max(); print('Ruhe am Anfang:', round(float(d), 4), 'm; Endhöhe', round(float(X[-1, :, 2].max()), 2), 'm; am weitesten', round(float(np.abs(X[-1, :, :2]).max()), 1), 'm', flush=True)
        G.umfeld(); print('Umfeld', round(time.time() - t0, 1), 's', flush=True); st = Staub(H, X, **getattr(G, 'STAUB', {})) if X is not None else None; kr = Kruemel(H, X, **getattr(G, 'KRUEMEL', {})) if X is not None else None
        with Sperre('gpu'):
            for z in Z:
                if z.startswith('nah:'):
                    a = [float(v) for v in z[4:].split(',')]; k = dict(G.KAMERA); k.update(ziel=a[:3], weite=a[3], fokus=a[:3], blende=k.get('blende', .05) * 2); alt = cam; cam = kamera(**k); n = 'nah_' + '_'.join(f'{v:g}' for v in a); t = 0.
                else: t = float(z); n = f't{t:05.2f}'
                if X is not None: stellen(H, X, t * 50); st.pose(t * 50, cam); kr.pose(t * 50)
                innenlicht(H, t, getattr(G, 'LICHT_AUS', 1.), getattr(G, 'LICHT_DAUER', .4), getattr(G, 'LICHT_REST', 0.)); [setattr(o, 'hide_render', t > 0 and o.location.y > -12) for o in bpy.data.objects if o.name.startswith('mensch')]; bpy.context.view_layer.update(); p = os.path.join(out, f'{mod}_{n}.png'); print(p, round(render(p), 1), 's', flush=True)
                if z.startswith('nah:'): cam = alt; S.camera = alt
