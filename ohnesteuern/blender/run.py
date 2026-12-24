"""Filmbilder über die gemeinsame Schnittstelle von kit/blender_pc.mjs und kit/mietrechner.sh (Aufbau und Bewegung kommen aus film.py):
    python run.py film anim   <breite> <strahlen> <ordner> <von> <bis> [<schritt>]      f0000.png …; vorhandene Bilder werden übersprungen, ZURUECK=1 rechnet von hinten
    python run.py film still  <breite> <strahlen> <ordner> <sekunde> …
    python run.py film bilder <breite> <strahlen> <ordner> <bild> …                     einzelne Bilder in dieser Reihenfolge, auch vorhandene
    python run.py film probe  <breite> <strahlen> <ordner> [<blender nebeneinander>]    ein Bild aus der Mitte jedes Abschnitts von ../render.json: Zeit je Bild, Gesamtdauer, bogen.jpg
Der Aufbau der Stadt dauert Minuten. Liegt im Ordner eine szenen.json (schreibt kit/blender_pc.mjs), rechnen deshalb alle laufenden Blender gemeinsam am ganzen Film, statt je Abschnitt neu aufzubauen: zuerst jedes vierte Bild
(FUNCTION_ZUERST, 1 = aus), dann den eigenen Abschnitt, dann alles, was sonst noch fehlt. Wer welches Bild rechnet, regeln Sperren in belegt.lock, die mit einem abgestürzten Programm von selbst verschwinden.
Auf dem gemieteten Rechner (FUNCTION_STARK) laufen mehrere Blender ohne die Sperren aus zeig.py nebeneinander; auf dem PC rechnet immer nur einer auf der Grafikkarte."""
import sys, os, json, time
if os.environ.get('FUNCTION_STARK'): os.environ.setdefault('FUNCTION_PARALLEL', '1')
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); E = os.environ
def _gehoert_dazu():
    """wird nie aufgerufen: Daran erkennt kit/blender_pc.mjs, bei welchen Dateien die Bilder neu gerendert werden müssen (film.py und stadt.py laden ihre Module erst beim Aufbau)"""
    import film, zeig, vorrat, stadt, zeit, kamera, kasse, leitungen, strasse, muellwagen, verkehr, lohn, park, guss, g_theater, g_feuerwehr, g_krankenhaus, g_schule, g_polizei, g_rathaus

class Belegt:
    """ein Byte je Bild in einer Datei, gesperrt vom Programm, das dieses Bild gerade rechnet"""
    def __init__(s, p): s.d = os.open(p, os.O_RDWR | os.O_CREAT)
    def nimm(s, f):
        try:
            try: import msvcrt; os.lseek(s.d, f, 0); msvcrt.locking(s.d, msvcrt.LK_NBLCK, 1)
            except ImportError: import fcntl; fcntl.lockf(s.d, fcntl.LOCK_EX | fcntl.LOCK_NB, 1, f)
            return True
        except OSError: return False
    def frei(s, f):
        try: import msvcrt; os.lseek(s.d, f, 0); msvcrt.locking(s.d, msvcrt.LK_UNLCK, 1)
        except ImportError: import fcntl; fcntl.lockf(s.d, fcntl.LOCK_UN, 1, f)
def speicher():
    """Arbeitsspeicher dieses Programms in GB (nur Linux, sonst 0)"""
    try: return int(open('/proc/self/statm').read().split()[1]) * os.sysconf('SC_PAGE_SIZE') / 1e9
    except (OSError, AttributeError): return 0.

def kerne():
    """Zahl der wirklich zugeteilten Prozessorkerne: In einem Container meldet Linux sonst alle Kerne des großen Rechners"""
    try: q, z = open('/sys/fs/cgroup/cpu.max').read().split()[:2]; return max(1, int(q) // int(z))
    except (OSError, ValueError): return int(E.get('RUNPOD_CPU_COUNT') or os.cpu_count() or 1)

def aufbau(w, spp):
    t = time.time(); from zeig import Sperre; import film
    with Sperre('bau', 2): pose, zeit = film.aufbau(w, spp, w >= 900)
    import bpy; S = bpy.context.scene; c = S.cycles; c.denoising_use_gpu = bool(E.get('FUNCTION_OIDN_GPU'))
    if E.get('FAEDEN') or E.get('FUNCTION_STARK'): S.render.threads_mode = 'FIXED'; S.render.threads = min(1024, int(E.get('FAEDEN') or kerne()))
    if E.get('SCHNELL'): c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.adaptive_threshold = .06; c.max_bounces = min(c.max_bounces, 5)
    print('Aufbau', round(time.time() - t, 1), 's', len(bpy.data.objects), 'Objekte', f'{speicher():.1f} GB', flush=True); return pose, zeit, S
def bild(pose, zeit, S, f, out):
    """rechnet Bild f; die Datei erscheint erst, wenn sie ganz geschrieben ist. Rauschen in jedem Bild anders, damit der Zeitfilter es entfernen kann"""
    from kzlib import render; t = time.time(); S.cycles.seed = f % 97 + 1; pose(f / zeit.FPS); t1 = time.time(); p = os.path.join(out, f'_{os.getpid()}.png'); render(p); os.replace(p, os.path.join(out, f'f{f:04d}.png')); print('F', f, round(time.time() - t, 2), f'davon Lage {t1 - t:.2f}', flush=True)

def anim(w, spp, out, a, b, schritt=1):
    def da(f):
        try: return os.path.getsize(os.path.join(out, f'f{f:04d}.png')) > 5000
        except OSError: return False
    plan = os.path.join(out, 'szenen.json'); eigen = list(range(a, b, schritt)); alle, gruppen = eigen, [eigen]
    if schritt == 1 and os.path.exists(plan) and not E.get('FUNCTION_NUR'):
        alle = sorted({f for t in json.load(open(plan, encoding='utf-8')) if not t['ziel'] for f in range(t['von'], t['bis'])} | set(eigen)); k = alle.index(a); z = max(1, int(E.get('FUNCTION_ZUERST', 4))); gruppen = [[f for f in alle if f % z == 0] if z > 1 else [], eigen, alle[k:] + alle[:k]]
    if E.get('ZURUECK'): gruppen = [g[::-1] for g in gruppen]
    reihe = list(dict.fromkeys(f for g in gruppen for f in g))
    if all(map(da, alle)): print('alle Bilder sind schon da', flush=True); return
    from zeig import Sperre; platz = Sperre('platz', 3).__enter__(); pose, zeit, S = aufbau(w, spp); B = Belegt(os.path.join(out, 'belegt.lock')); n = 0; ram = 0.; assert max(alle) < zeit.N, f'der Film hat nur {zeit.N} Bilder'
    with Sperre('gpu'):
        while offen := [f for f in reihe if not da(f)]:
            neu = 0
            for f in offen:
                if da(f) or not B.nimm(f): continue
                try:
                    if not da(f): bild(pose, zeit, S, f, out); n += 1; neu += 1
                finally: B.frei(f)
                if n == 5: ram = speicher()
                if ram and n % 50 == 0 and speicher() > ram * 1.6 + 2 and all(map(da, eigen)): print(f'Speicher von {ram:.1f} auf {speicher():.1f} GB gewachsen, ein neues Programm macht weiter', flush=True); return
            if not neu: time.sleep(2)          # den Rest rechnen gerade andere; stürzt dort etwas ab, wird die Sperre frei und das Bild kommt hier dran

def probe(w, spp, out, procs=0):
    """startet mehrere Blender nebeneinander wie später beim Rendern; jedes rechnet Bilder aus der Mitte seiner Abschnitte, das erste zählt nicht mit (Aufwärmen)"""
    import re, subprocess; from PIL import Image, ImageDraw; import numpy as np; t0 = time.time(); B = json.load(open(os.path.join(HIER, '..', 'render.json'), encoding='utf-8'))['blender']; T = [(int(c[-2]), int(c[-1])) for c in B['cmds']]; M = [(a + b) // 2 for a, b in T]
    procs = min(len(M), procs or int(E.get('FUNCTION_PROCS') or B.get('stark', {}).get('procs') or B.get('procs', 1))); L = []; print(f'Probe: {len(M)} Bilder, {w} px, {spp} Strahlen, {procs} Blender nebeneinander', flush=True)
    for i in range(procs): log = open(os.path.join(out, f'probe{i}.log'), 'w'); L.append((subprocess.Popen([sys.executable, os.path.abspath(__file__), 'film', 'bilder', str(w), str(spp), out, *map(str, M[i::procs]), str(M[i] + 1)], cwd=HIER, stdout=log, stderr=log), log))
    codes = [p.wait() for p, _ in L]; txt = [open(l.name, encoding='utf-8', errors='replace').read() for _, l in L]; Z = {int(f): float(s) for t in txt for f, s in re.findall(r'^F (\d+) ([\d.]+)', t, re.M)}; auf = max([float(x) for t in txt for x in re.findall(r'^Aufbau ([\d.]+)', t, re.M)] or [0.]); s = 0.; schlecht = [c for c in codes if c]; I = []
    for k, ((a, b), m) in enumerate(zip(T, M)):
        z = Z.get(m + 1 if k < procs else m); p = os.path.join(out, f'f{m:04d}.png')
        if z is None or not os.path.exists(p): print(f'✖ Abschnitt {a}–{b}: Bild {m} fehlt'); schlecht.append(m); continue
        im = Image.open(p).convert('RGB').resize((270, 480), Image.LANCZOS); g = np.asarray(im) / 255.; I.append((m, im)); s += z * (b - a); ok = .08 < g.mean() < .92 and g.std() > .05; print('✔' if ok else '✖', f'Abschnitt {a}–{b}: {z:.1f} s je Bild, Helligkeit {g.mean():.2f}', flush=True); ok or schlecht.append(m)
    if I:
        n = 6; W = Image.new('RGB', (n * 270, -(-len(I) // n) * 480)); [(ImageDraw.Draw(im).text((6, 4), f'Bild {m}', fill='yellow'), W.paste(im, (k % n * 270, k // n * 480))) for k, (m, im) in enumerate(I)]; W.save(os.path.join(out, 'bogen.jpg'), quality=85)
    if schlecht: print('\n'.join(t[-1500:] for t in txt)); print('✖ PROBE misslungen', flush=True); sys.exit(1)
    h = (s / procs + auf) / 3600; grenze = float(E.get('FUNCTION_HOECHSTENS') or 0); print(f'PROBE: Aufbau {auf:.0f} s, der ganze Film braucht etwa {h:.1f} Stunden (dazu rund 20 Minuten für Text, Filter und Schnitt); die Probe selbst {time.time() - t0:.0f} s', flush=True)
    if grenze and h > grenze: print(f'✖ Das ist länger als die erlaubten {grenze:g} Stunden, es wird nicht gerendert', flush=True); sys.exit(1)

if __name__ == '__main__':
    assert sys.argv[1] == 'film', 'es gibt nur die Szene film'; art, w, spp, out = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), os.path.abspath(sys.argv[5]); X = sys.argv[6:]; os.makedirs(out, exist_ok=True)
    if art == 'anim': anim(w, spp, out, *map(int, X))
    elif art == 'probe': probe(w, spp, out, *map(int, X))
    else:
        from zeig import Sperre; platz = Sperre('platz', 3).__enter__(); pose, zeit, S = aufbau(w, spp)
        with Sperre('gpu'):
            for x in X:
                if art == 'bilder': bild(pose, zeit, S, int(x), out)
                else: t = float(x); pose(t); from kzlib import render; print('T', x, round(render(os.path.join(out, f't{t:05.2f}.png')), 1), flush=True)
