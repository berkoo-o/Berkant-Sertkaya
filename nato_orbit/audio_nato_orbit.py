# Ton „Was wäre, wenn Deutschland aus der NATO austritt?“, Film „Aus dem Orbit“: nahtlose Schleife in Stereo (29 Takte bei 110 BPM = 63,273 s)
#   python audio_nato_orbit.py [-v]   → mix_nato_orbit_music.flac (mit Musik) und mix_nato_orbit_nomusic.flac (nur Stimme und Geräusche)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
#   --musik=ersatz mischt das Ersatzstück als Hörprobe nach mix_nato_orbit_music_ersatz.flac
# Alle Zeiten kommen beim Start aus src/zeit.js (T, FAHRT, L, S). Verschiebt sich dort etwas, wandert der Ton mit.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau wie in ../maenner45/audio_maenner45.py. Quellen: SOUNDS.md.
# Wunsch des Nutzers: Geräusche nicht allzu laut. „Dafür“ und „Dagegen“ sowie „Drinbleiben“ und „Rausgehen“ klingen genau gleich, nur die Seite wechselt.
import sys, os, re, json, glob, math, subprocess, tempfile, pathlib, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv
Q = {}
for o in ('zugewandert', 'ohnesteuern', 'neuwahl', 'steuern_popup', 'zeichen', 'urlaub2027', 'maenner45', 'nato'): Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')})          # eigene Aufnahmen gehen vor

# ==== Zeiten ====
_z = json.loads(subprocess.run(['node', '--no-warnings', '--input-type=module', '-e', f"const m=await import('{pathlib.Path(D, 'src', 'zeit.js').as_uri()}');console.log(JSON.stringify({{T:m.T,L:m.L,S:m.S,F:m.FAHRT}}))"], capture_output=True, check=True).stdout)
class Zeiten(dict): __getattr__ = dict.__getitem__
T, SATZ, FAHRT = Zeiten(_z['T']), _z['S'], _z['F']; FOLGEN = float(re.search(r'FOLGEN = \[([\d.]+)', open(f'{W}/nato/src/ov.js', encoding='utf-8').read())[1]); WORTE = [(re.sub('[.,?!:]', '', w['text']), w['a'], w['b']) for w in json.load(open(f'{W}/nato/voice/worte.json', encoding='utf-8'))]
SR = 48000; N = round(_z['L'] * SR); L = N / SR; assert N == 3037091, f'die Schleife hat {N} statt 3037091 Samples, Stimme und Musik passen nicht mehr'
dauer = lambda w: w[1] - w[0]; ss = lambda q: q * q * (3 - 2 * q); bei = lambda w, q: w[0] + dauer(w) * float(np.interp(q, ss(np.linspace(0, 1, 2001)), np.linspace(0, 1, 2001)))          # Zeitpunkt, an dem eine weiche Bewegung den Anteil q geschafft hat

# ==== Werkzeuge ====
CA = {}
def s(k):
    if k not in CA:
        if k not in Q and not os.path.exists(k): sys.exit(f'Aufnahme fehlt: {k} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs get <ID> <ordner>)')
        CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p): w = (np.asarray(p) + 1) * np.pi / 4; return x * np.stack([np.cos(w), np.sin(w)], -1) * 1.414          # Balance, fest oder als Verlauf je Sample
def glatt(y, w): n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n          # gleitendes Mittel über w Sekunden
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9))
T3 = lambda x: np.concatenate([x, x, x]); RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): unverändert, nur Pegel ====
vo = s(f'{W}/nato/voice/stimme.flac').astype(float); assert len(vo) == N, 'die Stimme ist nicht so lang wie die Schleife'; vo = vo * .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 2.; EINSTIEG = SATZ['frage'][1]; LEISER = -2.5          # nach dem Einstieg liegen alle Geräusche noch einmal um so viel tiefer (Wunsch: nicht allzu laut)
def anschlag(x, bis=.6): e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR          # Beginn des Anschlags: erste Stelle mit 45 % des Höchstwerts (3 ms)
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens „tief“ dB lauter. sitz = Stellen neben t, an denen ein Schlag sitzen muss (nur Prüfung)"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=3., nach=6.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel + (LEISER if t > EINSTIEG else 0), was, x, sitz if sitz is None or isinstance(sitz, list) else [sitz], tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, satt=0., tief=False, p=0., vor=.02, zug=None, dicht=0.):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = [(Zeit, Pegel)], auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), satt = Obertöne der Tiefe für kleine Lautsprecher, zug = (Seite am Anfang, am Ende), dicht = Spitzen auf das so Vielfache des 50-ms-Pegels runden"""
        x = s(name)[int(max(0, a) * SR):int((a + d) * SR)].astype(float); x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (32 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        x = fade(pan(x, np.clip(np.linspace(*zug, len(x)) * .5 if zug else .5 * k.x + p, -.6, .6)), fi, fo)
        if zu is not None: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
        pad = np.zeros((2400, 2)); m = lambda x: rms((lambda y: y if tief else band(y, 200, 14000))(np.concatenate([pad, x, pad])), .05).max() + 1e-9
        if dicht: g = dicht * m(x); x = np.tanh(x / g) * g
        x = x * 10 ** (db / 20) / m(x); i = int(round((VOR + at - v) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name)
    def __exit__(k, *a):
        if a[0] or not k.n: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]; g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - VOR + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(k.n)) + '`', k.p, k.was)); SITZ.extend(((k.t + q) % L, k.was) for q in k.sitz or [])

# ---- weite Luft: ein ruhiges Stück Luftzug bekommt genau den Verlauf der Bewegung (keine Turbine, kein Grollen: Tiefpass und begrenzte Tiefe)
LUFT = {'weit': [('tiefluft1', .30, 3.4), ('tiefluft1', 4.95, 8.3), ('tiefluft1', 16.2, 18.9), ('tiefluft1', 19.95, 23.1)], 'tief': [('tiefluft2', .30, 3.2), ('tiefluft2', 12.4, 15.3), ('tiefluft2', 16.6, 19.6), ('tiefluft2', 8.7, 11.1)], 'kurz': [('tiefluft1', 10.75, 12.4), ('tiefluft1', 13.45, 15.2)]}; IDX = {}
def verlauf(d, spitze=.45, vorn=1.6, hinten=1.6): u = np.linspace(0, 1, 41); w = np.where(u < spitze, u / spitze, (1 - u) / (1 - spitze)); return [(float(a * d), float(np.sin(np.pi / 2 * b) ** (vorn if a < spitze else hinten))) for a, b in zip(u, w)]          # Glocke, die an der schnellsten Stelle am lautesten ist
def luft(k, v0, v1, db, zug=(0, 0), sorte='weit', r=1., f=2600, h=80, nr=None, **o):
    """Luftzug von v0 bis v1 (neben k.t), leicht über die Bewegung hinaus; wechselt reihum durch die Aufnahmen, nr hält eine fest"""
    IDX[sorte] = IDX.get(sorte, -1) + 1; A = LUFT[sorte]; n, a, z = A[(IDX[sorte] if nr is None else nr) % len(A)]; d = v1 - v0 + .45; dq = min(d, (z - a) / r); k.lage(n, v0 - .10, db, a, dq * r, .05, .08, r, f=f, h=h, zu=verlauf(dq), zug=zug, **o)
def boden(k, v0, v1, db, r=.8, f=900, spitze=.42, name='stein4', a=.45, zug=None): d = v1 - v0; k.lage(name, v0, db, a, d * r, .05, .10, r, f=f, h=45, zu=verlauf(d, spitze, 1.1, 1.5), satt=.35, zug=zug)          # die Platte bewegt sich: schwerer Stein, sehr weich gefiltert
# ---- Lichttöne: angeschlagene Weingläser, auf As-Dur gestimmt (die Musik steht in As-Dur: As, Es, Des)
NOTE = {n: 440 * 2 ** (i / 12) for n, i in {'Es4': -6, 'F4': -4, 'G4': -2, 'As4': -1, 'B4': 1, 'C5': 3, 'Des5': 4, 'Es5': 6, 'F5': 8, 'G5': 10, 'As5': 11, 'B5': 13, 'C6': 15, 'Des6': 16, 'Es6': 18, 'F6': 20}.items()}
KLAR, HELL = [.22, 3.28, 16.20], [.20, 3.18, 12.26, 15.33, 18.18, 21.08]
def ton(k, at, note, db, lang=1.6, nr=0, f=4200, x=None, fi=.005):
    n, a, f0 = ('glasding2', KLAR[nr % 3], 602.8) if NOTE[note] < 800 else ('glasding1', HELL[nr % 6], 958.7); r = NOTE[note] / f0; k.lage(n, at, db, a, min(2.6, lang) * r, fi, lang * .6, r, h=260, f=f, auf=True, vor=.004, p=(x or 0.) * .5)
def strich(k, v0, v1, note, db, zug, aus=.35, nr=0): d = v1 - v0 + aus; r = NOTE[note] / 795.4; k.lage('reibglas1', v0, db, (4.2, 9.2, 6.9)[nr], d * r, .12, aus, r, h=300, f=3800, zu=verlauf(d, .62, 1., 1.2), zug=zug)          # eine Lichtlinie läuft: angeriebenes Kristallglas
def schale(k, at, note, db, lang=2.2): r = NOTE[note] / 333.4; k.lage('klangschale1', at, db, .03, lang * r, .006, lang * .7, r, h=120, f=2400, auf=True, vor=.004)          # Kristallklangschale, weich angeschlagen
def stand(k, at, db, r=.9, p=0.): k.lage('dumpf1', at, db, 1.68, .42, .006, .26, r, f=900, auf=True, vor=.012, satt=.6, p=p)          # etwas Schweres steht weich

# ==== Raumton: Stille auf einem Berggipfel, sehr leise und durchgehend, in sich nahtlos ====
def raumton(a, pegel, x=3.): n = int(x * SR); y = s('bergluft1')[int(a * SR):int(a * SR) + N + n].astype(float); q = np.linspace(0, np.pi / 2, n)[:, None]; y[:n] = y[:n] * np.sin(q) + y[N:N + n] * np.cos(q); y = rund(lambda q: hp(q, 110), y[:N]); return y * VREF * 10 ** (pegel / 20) / np.sqrt((rund(lambda q: band(q, 200, 8000), y) ** 2).mean())
BETT = raumton(62., -35.)

# ==== Kamerafahrten: Luft, deren Stärke dem Höhenwechsel folgt (aus FAHRT); mehrere laufen unten in den Szenen mit ====
EIGEN = [T.heben[0], T.dafuer[0], T.dagegen[0]]          # diese Züge bekommen unten einen eigenen Klang
for a, b in zip(FAHRT, FAHRT[1:]):
    h = math.log(b[4] / a[4]); quer = (b[2] - a[2]); d = b[0] - a[0]
    if abs(h) < .55 and abs(quer) < 55 or d > 3 or any(a[0] - .3 < e < b[0] - .2 for e in EIGEN): continue
    p = -18.5 + 1. * min(3.2, abs(h)) - (1.5 if a[0] < 3.4 else 0); z = float(np.clip(-quer / 60, -.7, .7)); auf = h > 0; hoch, tiefe = max(a[4], b[4]), min(a[4], b[4])
    with Klang(a[0], p, f'Kamera {"steigt" if auf else "sinkt"} von {a[4] * 1000:.0f} auf {b[4] * 1000:.0f} km Höhe' if abs(h) >= .55 else 'Kamera schwenkt über den Atlantik', 0., None, 2.) as k: luft(k, 0., d, 0., (-z, z), 'weit' if auf else 'kurz' if d < 1.35 else 'weit', .85 if auf else 1., 2400 if auf else 3000); luft(k, 0., d, -4., (z, -z), 'tief', .95, 900)

# ==== 1 Hook: Die goldene Platte löst sich, das Licht läuft darüber, die Fäden reißen sanft ab ====
def heben(t0, t1, db, was, zug=(-.15, .15), start=True):
    d = t1 - t0
    with Klang(t0, db, was, 0., 0. if start else None, 4.) as k:
        boden(k, 0., d + .25, 0., .82, 1100, .36, 'stein4', .45, zug); boden(k, 0., d, -5., 1.1, 2400, .30, 'steinplatte1', .12, zug); luft(k, -.05, d, -2., zug, 'weit', .9, 2200, nr=1)
        if start: stand(k, .02, 1., 1.0); k.lage('tief2', 0., -1., .10, .7, .006, .5, 1., tief=True, satt=.25)
heben(T.heben[0], T.heben[1], -8.5, 'Hook: Deutschland löst sich aus der Fläche und steigt')
with Klang(T.gold[0], -12.5, 'Hook: goldenes Licht läuft über die Platte', 0., None, 0.) as k: strich(k, 0., dauer(T.gold), 'As5', 0., (.5, -.4), .8); strich(k, .15, dauer(T.gold), 'Es5', -3., (.3, -.3), .8, 1); k.lage('glasflirren1', 0., -8., .15, 1.3, .3, .7, .6, h=1200, f=6000, zug=(.6, -.5))
def faeden(w, noten, db, was, seiten=(-.7, .6, -.3, .7), zeiten=None):          # Glastöne, während sich die Fäden lösen oder zurückkommen; zeiten = feste Stellen statt gleichmäßig über w verteilt
    for i, (n, x) in enumerate(zip(noten, seiten)):
        with Klang(zeiten[i] if zeiten else bei(w, .14 + .18 * i), db, was + f' ({i + 1} von {len(noten)})', x, 0., 0.) as k: ton(k, 0., n, 0., 1.5, i); k.lage('zupf2', 0., -7., .05, .26, .002, .16, NOTE[n] / 415.3, h=120, f=2600, auf=True, vor=.004)
faeden(None, ('As4', 'C5', 'Es5', 'C5', 'As5'), -10., 'Hook: Lichtfäden reißen einzeln ab', (.5, -.6, .3, -.5, .6), [T.faedenAb[i] + .10 for i in (0, 2, 4, 5, 6)])
with Klang(T.heben[1] - .10, -12., 'Hook: Die Platte schwebt ruhig', 0., 0., 4.) as k: schale(k, 0., 'As4', 0., 2.4); schale(k, .01, 'Es4', -2., 2.4); stand(k, 0., -2., .8)

# ==== 2 Schreiben: Blatt erscheint, fliegt über den Atlantik, kommt in Washington an ====
def blatt(da, flug, db, noten):
    with Klang(da, db, 'Das Schreiben erscheint über Berlin', .5, None, 0.) as k: k.lage('rascheln1', 0., 0., .92, .42, .04, .14, 1.05, h=220, f=6500, dicht=4.)
    d = dauer(flug)
    with Klang(flug[0], db - 3.5, 'Das Schreiben fliegt nach Washington', 0., None, 0.) as k: luft(k, .05, d, 0., (.6, -.7), 'weit', 1.15, 3600, 160); k.lage('papierluft', .42 * d - .20, -3., 1.55, .72, .16, .30, .8, h=200, f=5000, zug=(.2, -.2))
    with Klang(flug[1] - .03, db - 2.5, 'Das Schreiben kommt in Washington an', -.6, 0., 2.) as k: k.lage('umschlag2', 0., -1., 6.72, .30, .003, .16, .95, h=140, f=5500, auf=True, vor=.006, dicht=4.); ton(k, 0., noten[0], 0., 1.8, 0); ton(k, .09, noten[1], -3., 1.8, 1)
blatt(T.blattDa, T.brief, -14.5, ('Es5', 'B5'))

# ==== 3 Reichstag wächst aus der Platte und sinkt zurück, Deutschland senkt sich ====
with Klang(T.haus[0], -16.5, 'Der Reichstag wächst aus der Platte', 0., None, 3.) as k: boden(k, 0., dauer(T.haus) + .1, 0., 1.05, 1700, .40); k.lage('staub1', .05, -7., 1.1, 1., .2, .5, 1., h=900, f=6000)
with Klang(T.haus[1] - .06, -15.5, 'Der Reichstag steht', 0., 0., 3.) as k: stand(k, 0., 0., 1.); k.lage('steinauf1', 0., -5., .02, .30, .002, .18, .95, h=80, f=2600, auf=True, vor=.004); schale(k, .02, 'Es4', -5., 1.6)
with Klang(T.hausWeg[0], -15.5, 'Reichstag und Platte sinken zurück', 0., None, 3.) as k: boden(k, 0., T.senken[1] - T.hausWeg[0] + .1, 0., .85, 1100, .45); luft(k, 0., T.senken[1] - T.hausWeg[0], -3., (.1, -.1), 'tief', 1., 1200)
with Klang(T.senken[1] - .10, -18., 'Die Platte liegt wieder', 0., 0., 3.) as k: stand(k, 0., 0., .82)

# ==== 4 Beitritte: nur die Schlüsselstellen 1949, 1955 (Deutschland), 1999, 2004 und 2024 ====
for i, n, x, j in ((0, 'Des5', -.5, 1949), (2, 'F5', 0., 1955), (4, 'As5', .3, 1999), (5, 'Des6', .5, 2004), (10, 'F6', .1, 2024)):
    with Klang(T.beitritt[i] + .06, -16.5, f'Länder leuchten auf: {j}', x, 0., 0.) as k: ton(k, 0., n, 0., 1.7, i); (j in (1949, 2024)) and schale(k, 0., 'F4' if j == 2024 else 'As4', -4., 2.)

# ==== 5 Noch ein Jahr: Der Lichtring läuft einmal herum, Schnee kommt und geht ====
with Klang(T.jahr[0], -18., 'Der Jahresring läuft einmal herum', 0., None, 0., 7.) as k: d = dauer(T.jahr); strich(k, -.1, d, 'As5', 0., (-.6, .6), .5, 1); strich(k, .3, d, 'As4', -4., (.5, -.5), .5, 2)
with Klang(T.schnee[0], -18.5, 'Schnee legt sich über Europa und taut', 0., None, 0.) as k: luft(k, 0., T.schnee[3] - T.schnee[0], 0., (-.4, .4), 'weit', 1.3, 5200, 500)
with Klang(T.jahr[1], -17., 'Das Jahr ist um', 0., 0., 0.) as k: ton(k, 0., 'Es5', 0., 1.8, 2); ton(k, .02, 'As5', -4., 1.8, 1)

# ==== 6 Artikel 5: Fäden lösen sich, die Platte hebt sich, ein Mitglied leuchtet, dann alle ====
faeden(T.los, ('Es5', 'C5', 'As4', 'Es4'), -15.5, 'Artikel 5: Lichtfäden lösen sich')
heben(T.heben2[0], T.heben2[1], -15., 'Deutschland hebt sich wieder heraus', start=False)
with Klang(T.einer[0] + .08, -15.5, 'Ein Mitglied leuchtet auf', -.6, 0., 0.) as k: ton(k, 0., 'Es5', 0., 1.8, 0)
with Klang(T.alle[0], -15., 'Alle Mitglieder leuchten auf, von West nach Ost', 0., [.08], 0.) as k:
    luft(k, 0., dauer(T.alle), -5., (-.8, .8), 'weit', 1.2, 4500, 250); k.lage('glasflirren1', 0., -9., .3, 1.2, .25, .8, .6, h=1200, f=6000, zug=(-.7, .7))
    for i, (n, x) in enumerate((('Es5', -.7), ('G5', -.1), ('B5', .4), ('Es6', .7))): ton(k, .08 + i * dauer(T.alle) / 3.6, n, -1. - .7 * i, 2., i, x=x)

# ==== 7 Die goldene Linie um die 27, dann die USA auf der anderen Seite ====
with Klang(T.euLinie[0], -17., 'Die goldene Linie läuft um die EU', 0., None, 0., 7.) as k: d = dauer(T.euLinie); strich(k, 0., d, 'Es5', 0., (-.6, .6), .5); strich(k, .35, d, 'B4', -4., (-.4, .5), .5, 1)
with Klang(T.euLinie[1], -16., 'Die goldene Linie schließt sich', .4, 0., 0.) as k: ton(k, 0., 'B5', 0., 1.8, 3); ton(k, .02, 'Es5', -3., 1.8, 1)
with Klang(T.usa, -17., 'Die USA liegen weit entfernt', -.6, 0., 0.) as k: schale(k, 0., 'Es4', 0., 2.); ton(k, 0., 'G4', -6., 1.6, 2)

# ==== 8 Stützpunkte: fünf Lichtpunkte, dann zwei Fristen ====
with Klang(T.basen[0], -16.5, 'Fünf Stützpunkte leuchten auf', 0., [t - T.basen[0] + .05 for t in T.basen], 0.) as k:
    for i, (t, n, x) in enumerate(zip(T.basen, ('Des5', 'F5', 'As5', 'F5', 'Des6'), (-.5, -.2, .1, -.4, .3))): ton(k, t - T.basen[0] + .05, n, -.6 * i, 1.3, i, x=x)
with Klang(T.frist1[0], -20., 'Zwei Fristen laufen', 0., None, 0.) as k: strich(k, 0., dauer(T.frist2), 'Es5', 0., (-.5, .3), .4, 2)
for w, n, m, x, q in ((T.frist1, 'C5', 'Es5', -.2, 'Ein Jahr NATO ist um'), (T.frist2, 'Es5', 'As5', .2, 'Zwei Jahre Stützpunkte sind um')):
    with Klang(w[1], -16., q, x, 0., 0.) as k: ton(k, 0., n, 0., 1.7, 1); ton(k, .02, m, -4., 1.7, 2)
with Klang(FOLGEN + .04, -19.5, 'Blase „Folgen“', .6, None, 0.) as k: k.lage('pop', 0., 0., 0., .16, .004, .04, .8, h=150, f=4500)

# ==== 9 Münzen: zehn einzelne, dann 1.700 ====
CLICK = (.0, .448, .905, 1.238, 1.490, 1.735, 1.936, 2.147, 2.852, 2.525)          # einzelne Münzen der Aufnahme „Coins, Stack, Slow“
for i, t in enumerate(T.muenzen):
    letzte = i == len(T.muenzen) - 1; r = 1. + .012 * i
    with Klang(t, -13.5 if letzte else -15.5 if i else -14.5, f'Münze {i + 1} von 10 legt sich auf den Stapel', -.15, 0., 2.) as k:
        k.lage('muenzleg1' if not i else 'muenzreihe1', 0., 0., .035 if not i else CLICK[i], .15 if not i else .17, .001, .08, r, h=300, f=7000, auf=True, vor=.004, dicht=3.5); stand(k, 0., -5. if i else -1., 1.15 + .02 * i)
        if letzte: ton(k, .01, 'Es5', -3., 1.8, 0)
d = dauer(T.turm)          # der Stapel wächst erst schnell, dann immer langsamer; die Münzen werden dichter und feiner
with Klang(T.turm[0], -14.5, 'Der Stapel wächst auf 1.700 Münzen', .1, None, 2., 7.) as k:
    k.lage('muenzreihe1', 0., 0., 1.93, d * 1.05, .02, .30, 1.05, h=350, f=6500, zu=[(0, 1.), (.35 * d, .9), (.75 * d, .55), (d, .15)], dicht=3.5); k.lage('muenzhand1', .05, -2., .07, 1.68, .15, .5, 1., h=500, f=6000, zu=[(0, .4), (.30 * d, 1.), (.7 * d, .7), (d, .2)], dicht=3.)
    luft(k, 0., d, -5., (0, 0), 'weit', 1.1, 2600)
with Klang(T.turm[1] - .05, -16., 'Der Stapel ist 170-mal so hoch', .1, 0., 0.) as k: ton(k, 0., 'B5', 0., 2., 4); ton(k, .02, 'Es5', -2., 2., 1); schale(k, 0., 'Es4', -5., 2.4)
with Klang(T.muenzenWeg[0], -18., 'Die Münzen sinken ein', .1, None, 2.) as k: k.lage('muenzhaufen', 0., 0., 3.02, .75, .10, .35, .9, h=350, f=5200, zu=verlauf(.83, .35), dicht=3.)

# ==== 10 Hinaus mit einem Schreiben, zurück nur mit 31-mal Ja ====
blatt(T.hinaus[0] - .35, T.hinaus, -16., ('Des5', 'As5'))
JA = [T.ja[0] + dauer(T.ja) * i / 29 for i in range(30)]          # wie in video.js: 30 Hauptstädte von West nach Ost
with Klang(JA[0], -20., 'Dreißig Hauptstädte sagen nacheinander Ja', 0., None, 0., 7.) as k: k.lage('glasflirren2', 0., 0., .3, dauer(T.ja) * .8 + .5, .4, .6, .8, h=1200, f=7000, zug=(-.7, .7))
for i, n in ((0, 'Des5'), (5, 'F5'), (12, 'As5'), (18, 'Des6'), (23, 'C6'), (29, 'Es6')):          # nur sechs der dreißig bekommen einen eigenen Ton
    with Klang(JA[i] + .05, -17.5, f'Ja Nummer {i + 1}', -.7 + 1.4 * i / 29, 0., 0.) as k: ton(k, 0., n, 0., 1.4, i // 5)
with Klang(T.ja31, -14.5, 'Das einunddreißigste Ja', 0., 0., 0.) as k: ton(k, 0., 'As5', 0., 2.4, 0); ton(k, .015, 'Es5', -1., 1.8, 0); schale(k, 0., 'As4', -3., 1.6)
with Klang(T.zurueck[1] - .04, -17.5, 'Alle Fäden kommen in Deutschland an', 0., 0., 3.) as k: schale(k, 0., 'Es4', 0., 1.1); stand(k, 0., -1., .9); ton(k, 0., 'C6', -5., 1.1, 2)

# ==== 11 Dafür und Dagegen: genau derselbe Klang, gespiegelt ====
def seite(t, was, z):
    with Klang(t, -14.5, f'{was}: Die Kamera gleitet an die Platte', 0., None, 2.) as k: luft(k, 0., 1.1, 0., (-.6 * z, .6 * z), 'weit', 1., 2800, nr=0); luft(k, 0., 1.1, -4., (.4 * z, -.4 * z), 'tief', 1., 900, nr=0)
def linie(t, was, z):
    with Klang(t, -17., was, 0., None, 0.) as k: strich(k, 0., 1.1, 'Es5', 0., (-.6 * z, .6 * z), .5); strich(k, .1, 1.1, 'B5', -6., (-.4 * z, .4 * z), .5, 1)
    with Klang(t + 1.08, -18., was + ' (vollständig)', .4 * z, 0., 0.) as k: ton(k, 0., 'Es5', 0., 1.8, 0); ton(k, .015, 'B5', -4., 1.8, 3)
seite(T.dafuer[0], 'Dafür', 1); seite(T.dagegen[0] + .05, 'Dagegen', -1); linie(T.kompass[0], 'Dafür: Der Kompassring legt sich um Deutschland', 1); linie(T.schutz[0], 'Dagegen: Der blaue Ring um Deutschland öffnet sich', -1)

# ==== 12 Zwei gleiche Rahmen ====
with Klang(T.rahmen[0], -18., 'Zwei gleich große Rahmen öffnen sich', 0., None, 0.) as k: d = dauer(T.rahmen); luft(k, -.1, d + .1, 0., (-.2, .2), 'kurz', 1.2, 4000, 200); strich(k, 0., d, 'Es5', -5., (-.4, .4), .3)
for t, n, x in ((T.drin, 'Drinbleiben', -.7), (T.raus, 'Rausgehen', .7)):
    with Klang(t + .04, -16., f'„{n}“ leuchtet auf', x, 0., 2.) as k: ton(k, 0., 'Es5', 0., 1.4, 0); ton(k, .01, 'G5', -5., 1.4, 1); stand(k, 0., -5., 1.2)

# ==== 13 Zurück ins erste Bild: Deutschland senkt sich, die Fäden kommen wieder ====
with Klang(T.senken3[0], -15.5, 'Deutschland sinkt in die Fläche zurück', 0., None, 3.) as k: d = dauer(T.senken3); boden(k, 0., d + .1, 0., .85, 1100, .5); luft(k, 0., d, -2., (.2, -.2), 'weit', .9, 2000)
with Klang(T.senken3[1] - .08, -15.5, 'Deutschland liegt wieder in der Fläche', 0., 0., 3.) as k: stand(k, 0., 0., .85); schale(k, 0., 'As4', -3., 1.8)
faeden(T.faedenDa, ('Des5', 'F5', 'As5', 'C6'), -15., 'Lichtfäden kommen zurück', (.7, -.4, .5, -.6))
# weiter Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): rund 1,7 s Nachhall, 17 dB leiser
R = np.random.default_rng(7); n = int(2.2 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .25)[:, None] * np.clip(np.arange(n) / SR / .03, 0, 1)[:, None]; h = band(h, 280, 5000); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-17 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Musik: fertige, in sich nahtlose Schleifen (geschnitten und gestreckt, siehe ../nato/musik.md), ab t = 0 unverändert ====
MUSIK = {'soaring': dict(datei='schleife_orbit', laut=-20.5), 'ersatz': dict(datei='schleife_orbit_ersatz', laut=-21.5)}          # laut = Anteil über 250 Hz gegen die Stimme (dB)
VORGABE = next(iter(MUSIK)); STUECK = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--musik=')), VORGABE); MU = MUSIK.get(STUECK) or sys.exit(f'unbekanntes Stück {STUECK}, möglich: ' + ', '.join(MUSIK))
mus = s(MU['datei']).astype(float); assert len(mus) == N, 'die Musikschleife ist nicht so lang wie der Film'
CA.clear(); ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]          # weicht der Stimme sanft um bis zu 5 dB
msh = mus - .6 * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck; mus = mus * v_hi / np.sqrt(np.mean(hoch(mus) ** 2)) * 10 ** (MU['laut'] / 20)

# ==== Mischung auf dem Ring ====
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger
SP = (500, 4000); fx = rund(lambda q: lp(q, 9500), fx); fx = np.tanh(fx / .62) * .62; u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO = sb(u), sb(m), sb(o); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = SATZ['frage'][1] + .1
SOLL = np.where(WA < EIN, 9.3, 12.3); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .02, .05); tm = np.arange(0, N, 48) / SR
def kurve():
    """Verlauf in dB, 1 ms Raster: je Wort sein Wert, in kurzen Lücken dazwischen ein gerader Übergang, in Pausen 0"""
    n = len(tm); g = np.zeros(n + 6000)
    for i in range(len(WA)):
        for j in (-1, 0, 1):
            p, q = (round((v + j * L) * 1000) + 3000 for v in (WA[i] - VORL[i], WB[i] + .005)); k = (i + 1) % len(WA); r = round((WA[k] - VORL[k] + (j + (k == 0)) * L) * 1000) + 3000
            if 0 < r - q < (90 if WA[i] < EIN else 280) and q > 0 and r < len(g): g[q:r] = np.minimum(g[q:r], np.linspace(GW[i], GW[k], r - q))
            if q > 0 and p < len(g): g[max(0, p):q] = np.minimum(g[max(0, p):q], GW[i])
    return sosfiltfilt(butter(2, 5, 'low', fs=1000, output='sos'), minimum_filter1d(g, 61))[3000:3000 + n]
for _ in range(14):
    g = kurve(); q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; ku, km, ko_ = q(.55), q(1.), q(.7); z = SU * ku + SM * km + SO * ko_; zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -26, 0)
fxn = u * ku + m * km + o * ko_ + BETT; del u, m, o, z, zq, ku, km, ko_, SU, SM, SO
ZIEL = {'music': f'{D}/mix_nato_orbit_music' + (f'_{STUECK}' if STUECK != VORGABE else '') + '.flac', 'nomusic': f'{D}/mix_nato_orbit_nomusic.flac'}; G = 8.; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn))[:2 if STUECK == VORGABE else 1]:
    tmp = f'{TMP}/nato_orbit_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = ZIEL[kind]
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={VL}:end_sample={VL + N},asetpts=PTS-STARTPTS'
    for _ in range(8):                                      # Lautheit −14 LUFS einmessen (nur der Umlauf selbst)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rund(lambda q: rms(band(q, *SP), .05)[:, None], x)[::480, 0]; a = sp(vo); ref = np.percentile(a, 90); breit = rund(lambda q: rms(band(q, 200, 8000), .05)[:, None], fxn)[::480, 0] / VREF
    fertig = {k: s(v) for k, v in ZIEL.items()}; print('Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N, '=', round(L, 4), 's')
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(43 * SR), int(45 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz) und Abstand je Satz (200–8000 Hz, solange Tom spricht)
    fq = (sb(fxn) ** 2).mean(1); mq = (sb(mus) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; alle = np.concatenate(IX); spr = alle[vq[alle] > laut * .01]
    pegel = lambda x: 10 * np.log10(vq[spr].mean() / x[spr].mean()); print(f'Abstand im Sprachband, während Tom spricht: Geräusche {pegel(fq):.1f} dB, Musik {pegel(mq):.1f} dB, zusammen {pegel(fq + mq):.1f} dB unter der Stimme')
    b2 = lambda x: rund(lambda q: band(q, 200, 8000), x); vb, fb, mb = ((b2(x) ** 2).mean(1) for x in (vo, fxn, mus)); print('je Satz (200–8000 Hz): Stimme über Geräuschen im Mittel | lautestes 50-ms-Stück der Geräusche gegen das laute Zehntel der Stimme | knappstes Wort im Sprachband')
    for n, (a0, a1) in sorted(SATZ.items(), key=lambda q: q[1][0]): i = np.arange(int(a0 * SR), int(a1 * SR)) % N; j = i[vq[i] > laut * .01]; w = min((q for q in WL if a0 - .01 <= q[2] < a1), key=lambda q: q[1]); print(f'  {KL(a0):>6}–{KL(a1):<6} {n:11s} {10 * np.log10(vb[j].mean() / (fb[j].mean() + 1e-15)):5.1f} dB | {dB(breit[int(a0 * 100):int(a1 * 100)].max()):6.1f} dB | {w[0]}: {w[1]:.1f} dB')
    print('je Wort im Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:10]), '| unter 14 dB nach dem Einstieg:', sum(d < 14 and t >= EIN for _, d, t in WL), 'von', len(WL), '| stärkstes Ausweichen', round(float(g.min()), 1), 'dB, je Wort im Mittel', round(float(GW.mean()), 1), 'dB; am stärksten:', ', '.join(f'{WORTE[i][0]} {KL(WORTE[i][1])} {GW[i]:.0f}' for i in np.argsort(GW)[:14]))
    i = np.r_[0:round(EIN * 100)]; print(f'lautestes 50-ms-Stück der Geräusche: im Einstieg {dB(breit[i].max()):.1f} dB, danach {dB(np.delete(breit, i).max()):.1f} dB bei {KL((np.delete(breit, i).argmax() + len(i)) / 100)} s; Raumton allein {dB(np.sqrt((b2(BETT) ** 2).mean()) / VREF):.1f} dB')
    # 3. Verlauf
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; je 2 s:', ' '.join(f'{20 * np.log10(np.sqrt(np.mean(hoch(mus)[j * 2 * SR:(j + 1) * 2 * SR] ** 2)) / v_hi):.0f}' for j in range(int(L / 2))))
    print('Geräusche je Sekunde (lautestes 50-ms-Stück, dB gegen das laute Zehntel der Stimme):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(math.ceil(L)))); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    for k, f in ZIEL.items(): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; print(f'fertige Datei {k}:', ' '.join(r[r.rindex('Summary:'):].split())); k == 'music' and print('Lautheitsverlauf je Sekunde (LUFS, 400 ms):', ' '.join(f'{round(float(t))}:{float(m_):.0f}' for t, m_ in re.findall(r't: *([\d.]+) .*?M: *(-?[\d.]+)', r) if abs(float(t) - round(float(t))) < .03))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P_ = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P_(x[-24000:])}  |  erste 0,5 s: {P_(x[:24000])}  (dB je 0,1 s)')
    # 5. „Dafür“ und „Dagegen“: dieselbe Lautstärke der Geräusche (vor dem Ausweichen)
    q = lambda a, b: dB(np.sqrt((band(fx[int(a * SR):int(b * SR)], 200, 8000) ** 2).mean()) / VREF); print(f'Dafür {q(T.dafuer[0] + .3, T.dafuer[0] + 3.3):.1f} dB, Dagegen {q(T.dagegen[0] + .35, T.dagegen[0] + 3.35):.1f} dB; Drinbleiben {q(T.drin, T.drin + .6):.1f} dB, Rausgehen {q(T.raus, T.raus + .6):.1f} dB')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {KL(z[2])} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/nato_orbit_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32)); json.dump([(z[0], z[3], z[2]) for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/nato_orbit_plan.json', 'w', encoding='utf-8'))
