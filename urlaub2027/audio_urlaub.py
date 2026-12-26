# Ton „Urlaub 2027: 2027 klaut dir vier Feiertage“ (Kalender-App): nahtlose Schleife in Stereo (29 Takte bei 110 BPM = 63,273 s)
#   python audio_urlaub.py [-v]   → mix_urlaub_music.flac (mit Musik) und mix_urlaub_nomusic.flac (nur Stimme und Geräusche)
#   --musik=<name> mischt ein anderes Stück aus der Tabelle MUSIK als Hörprobe nach mix_urlaub_music_<name>.flac (Vorgabe ist das erste Stück der Tabelle)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Alle Zeiten kommen beim Start aus src/zeit.js (T, L), src/lagen.js (LOS) und src/ov.js (FOLGEN). Verschiebt sich dort etwas, wandert der Ton mit.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau wie in ../zugewandert/audio_zugewandert.py. Quellen: SOUNDS.md.
import sys, os, re, json, glob, subprocess, tempfile, datetime, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv
Q = {}
for o in ('ohnesteuern', 'neuwahl', 'steuern_popup', 'zeichen', 'urlaub2027'): Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')})          # eigene Aufnahmen gehen vor

# ==== Zeiten ====
lies = lambda f: open(f'{D}/src/{f}', encoding='utf-8').read()
_z = json.loads(subprocess.run(['node', '--input-type=module', '-e', "let s='';for await(const c of process.stdin)s+=c;const m=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));console.log(JSON.stringify({T:m.T,L:m.L}))"], input=lies('zeit.js').encode(), capture_output=True, check=True).stdout)
class Zeiten(dict): __getattr__ = dict.__getitem__
T = Zeiten(_z['T']); LOS = float(re.search(r'LOS = (\.?[\d.]+)', lies('lagen.js'))[1]); FOLGEN = json.loads(re.search(r'FOLGEN: (\[.*?\])', lies('ov.js'))[1])
WORTE = [(re.sub('[.,?!:]', '', w['text']), w['a'], w['b']) for w in json.load(open(f'{D}/voice/worte.json', encoding='utf-8'))]; SATZ = json.load(open(f'{D}/voice/saetze.json', encoding='utf-8'))['satz']
TAKT = 240 / 110; SR = 48000; N = round(_z['L'] * SR); L = N / SR; TAKTE = round(L / TAKT); assert abs(TAKTE * TAKT - L) < .001, 'die Länge ist kein ganzer Takt'
def bez(x1, y1, x2, y2):
    """Bewegungskurve aus basis.js; zurück: Stelle der höchsten Geschwindigkeit (0 … 1)"""
    m = np.linspace(0, 1, 2001); x, y = (3 * m * (1 - m) ** 2 * a + 3 * m * m * (1 - m) * b + m ** 3 for a, b in ((x1, x2), (y1, y2))); v = np.gradient(y, x); return float(x[np.argmax(v)]), (x, v / v.max())
EIO, EIOV = bez(.6, 0, .18, 1); EWEG, EWEGV = bez(.5, 0, .12, 1)
tag = lambda j, m, t: (datetime.date(j, m, t) - datetime.date(2027, 1, 1)).days
lauf = lambda i: T.lauf[0] + (T.lauf[1] - T.lauf[0]) * (i - tag(2027, 5, 17)) / (tag(2028, 4, 14) - tag(2027, 5, 17))          # wie tag2zeit in lagen.js: Pfingstmontag 2027 bis Karfreitag 2028
def ort(j, m, t, m0=0): b = (j - 2027) * 12 + m - 1 - m0; return (84 + (b % 3) * 275 + 250 / 7 * (datetime.date(j, m, t).weekday() + .5)) / 540 - 1          # Seite eines Tages im Jahresraster, −1 … 1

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
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9)); lin = lambda d: 10 ** (np.asarray(d) / 20)
T3 = lambda x: np.concatenate([x, x, x]); RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): unverändert, nur Pegel ====
vo = s(f'{D}/voice/stimme.flac').astype(float); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = vo * .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 2.
def anschlag(x, bis=.6): e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR          # Beginn des Anschlags: erste Stelle mit 45 % des Höchstwerts (3 ms)
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens „tief“ dB lauter. sitz = Stellen neben t, an denen ein Schlag sitzen muss (nur Prüfung)"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=5.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel, was, x, sitz if sitz is None or isinstance(sitz, list) else [sitz], tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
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
V = {'swisch': [('swisch3', .00, .10, .32), ('swisch3', .84, .96, 1.18), ('swisch3', 1.62, 1.75, 1.98), ('swisch3', 2.44, 2.58, 2.82)], 'wisch': [('wisch1', .00, .08, .26), ('wisch1', .50, .57, .72), ('wisch1', 1.06, 1.13, 1.34), ('wisch1', 1.54, 1.65, 1.92)], 'zug': [('swisch1', .02, .35, .62), ('swisch1', 1.24, 1.59, 1.86), ('swisch1', 2.50, 2.80, 3.06)],
     'karte': [('flip1', 2.86, .20), ('flip3', .10, .20), ('flip1', 4.08, .20), ('flip2', 1.62, .18), ('flip4', .07, .16), ('flip1', 1.80, .20)], 'schub': [('blatt4', .16, .80), ('blatt2', .20, .72)], 'stift': [('filzstift1', 1.86, .62), ('filzstift1', 4.10, .60)]}; IDX = {}          # wechselt reihum: (Aufnahme, Beginn, lauteste Stelle, Ende) oder (Aufnahme, Beginn, Dauer)
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
def luft(k, sorte, spitze, db, zug=(0, 0), r=1., h=90, f=9000, **o): n, a, m, z = nimm(sorte); k.lage(n, spitze - (m - a) / r, db, a, z - a, .5 * (m - a) / r, .6 * (z - m) / r, r, zug=zug, h=h, f=f, **o)          # Luftzug, dessen lauteste Stelle auf „spitze“ sitzt (dort ist die Bewegung am schnellsten)
def wechsel(t, d, was, zug, db=-8.5, r=.9, versatz=0.):
    """Eine Ansicht gleitet in die nächste: ein weicher Wisch auf der schnellsten Stelle, kein Schlag"""
    p = versatz + EIO * d
    with Klang(t, db, was, tief=5.) as k: luft(k, 'wisch', p, 0., zug, r, f=6500); luft(k, 'zug', p, -4., zug, .85, 70, 5000, satt=.4)
def tipp(k, at, db, r=1.): k.lage('tippen1', at, db, 0., .06, .0005, .03, r, h=250, auf=True, vor=.002); k.lage('taste1', at, db - 5, (.07, 3.05)[r > 1], .16, .001, .08, r, h=90, auf=True, satt=.4, dicht=3.5)          # Fingertipp auf Glas, darunter ein echter Taster

# ==== 1 Der Klau: antippen, herausreißen, Meldung ====
HELD = [ort(2027, 5, 1), ort(2027, 10, 3), ort(2027, 12, 25), ort(2027, 12, 26)]; MARKE = 176 / 540 - 1
for i, t in enumerate(T.tipp):          # der Tag springt nach dem Tippen auf: Tipp, kurzer tiefer Körper, Blase steigt mit jedem Tag
    with Klang(t, 1., f'Tipp {i + 1}: der Feiertag springt auf', HELD[i], 0., 5.) as k: tipp(k, 0., 0., 1 + .05 * i); k.lage('zupf2', 0., -1., .05, .34, .001, .2, 1.05 + .05 * i, h=50, auf=True, vor=.004, satt=.7); k.lage('pop', .012, -5., 0., .075, .002, .012, 1.05 * 2 ** ((0, 2, 4, 7)[i] / 12), h=120); k.lage('raste1', .0, -9., 1.09, .1, .001, .05, 1.1, h=3500, auf=True, vor=.002)
with Klang(T.klaut, 2.5, '„klaut“: vier Tage reißen aus dem Kalender', .15, 0., 5.) as k:          # Papier reißt viermal dicht hintereinander, dazu ein satter Ruck
    k.lage('riss3', -.15, -16., 1.60, .17, .05, .04, 1.05, h=400, zu=[(0, .2), (.16, 1.)]); k.lage('reissen2', 0., 0., .055, .24, .002, .10, .95, h=90, auf=True, satt=.6, p=-.05, dicht=3.5); k.lage('karton1', 0., -2., .0, .45, .002, .25, 1.1, h=45, auf=True, satt=.8, tief=True)
    k.lage('reissen1', .05, -2., .03, .40, .004, .16, 1.08, h=120, auf=True, p=-.25, dicht=3.5); k.lage('kalender1', .10, -3., .57, .34, .004, .14, 1.12, h=120, auf=True, p=.25, dicht=3.5); k.lage('reissen3', .15, -5., .46, .40, .01, .18, 1.1, h=900, auf=True, p=.3, dicht=3.5)
for i, an in enumerate(T.an):          # jeder Tag fliegt im Bogen in die Meldung: Luft auf der schnellsten Stelle, Klack bei der Landung
    los = T.klaut + .05 * i; p = EIO * (an - los)
    with Klang(los, -1.5 - .7 * i, f'Tag {i + 1} fliegt weg', HELD[i], None, 6.) as k: luft(k, 'zug', p + .03, 0., (HELD[i], (-.2, -.5, .3, .6)[i]), (.95, 1.08, 1.15, 1.0)[i], 80, 12000, satt=.5); luft(k, 'swisch', p, -3., (HELD[i], MARKE), 1.0 + .06 * i, 150, 11000)
    with Klang(an, .5, f'Klack {i + 1} in die Meldung', MARKE * .6, 0., 5.) as k: c = nimm('karte'); k.lage(c[0], 0., 0., c[1], c[2], .001, .08, 1. + .06 * i, h=150, auf=True, vor=.004, dicht=3.5); k.lage('zupf2', 0., -1., .05, .30, .001, .18, 1.15 + .08 * i, h=50, auf=True, vor=.004, satt=.7); k.lage('taste1', 0., -4., 4.43, .14, .001, .07, 1. + .06 * i, h=300, auf=True, vor=.003); k.lage('platte2', 0., -8., .0, .22, .001, .12, 1.3 + .08 * i, h=200, auf=True, vor=.004)
with Klang(T.undo, -2., 'Tipp auf „Rückgängig“', -.1, 0., 4.) as k: tipp(k, 0., 0.); k.lage('zupf2', 0., -5., .05, .3, .001, .18, 1., h=50, auf=True, vor=.004, satt=.5)
with Klang(T.undo + .06, -1.5, 'Abgelehnt: die Meldung schüttelt sich', 0., None, 5.) as k: k.lage('abgelehnt', 0., 0., 0., .56, .004, .10, 1., h=60, satt=.5); k.lage('karton2', 0., -7., .03, .35, .002, .2, .95, h=45, auf=True, satt=.6)
wechsel(T.wochen, .72, 'Der Kalender klappt zu drei Wochen auf', (-.4, .4), -7.)

# ==== 2 Aufs Wochenende: vier Landungen rasten ein ====
for i, t in enumerate(T.lock):
    x = 84 + 51 + (5, 6, 5, 6)[i] * 698 / 6; x = x / 540 - 1; r = (1., 1.06, 1.12, 1.19)[i]
    with Klang(t - (LOS if i else .64), -15., f'Feiertag {i + 1} gleitet in seine Woche', 0., None, 3.) as k: luft(k, 'swisch', EIO * (LOS if i else .64) + .02, 0., (-.6, x), .85, 150, 7000)
    with Klang(t, (-6., -6., -7., -6.)[i], f'Feiertag {i + 1} rastet am Wochenende ein', x, 0., 6.) as k: k.lage('raste1', 0., 0., 1.09, .12, .001, .06, r * .9, h=900, auf=True, vor=.003, dicht=4.); k.lage('platte2', 0., -2., .0, .30, .001, .16, r, h=90, auf=True, vor=.004, satt=.3); k.lage('zupf2', 0., 0., .05, .34, .001, .2, r * .95, h=45, auf=True, vor=.004, satt=.6); k.lage('tief2', 0., 3., .15, .6, .01, .4, 1.15, tief=True, satt=.3)
with Klang(T.we, -9., 'SA und SO leuchten, alle vier Tage pulsen', .3, 0., 7.) as k: k.lage('tief3', 0., 2., .15, .9, .01, .6, 1.1, tief=True, satt=.4); [k.lage('klirr1', .06 * i, -2. - i, .0, .4, .001, .28, .85 * 2 ** ((0, 3, 5, 7)[i] / 12), h=350, f=7000, auf=True, vor=.003) for i in range(4)]
wechsel(T.elf, .85, 'Zwölf Monate von Pfingsten an', (.4, -.3), -8.5, versatz=.05)

# ==== 3 Das Licht läuft durch elf Monate: je Monat ein weicher Glaston, darunter feines Rieseln, am Ende springt der Karfreitag auf ====
GT = lambda n: 2 ** ((n + .36) / 12)          # glas1 klingt bei 1025 Hz (c''' minus 36 Cent); n = Halbtöne über c'''
MONAT = [(2027, m) for m in range(6, 13)] + [(2028, m) for m in range(1, 5)]
for i, (j, m) in enumerate(MONAT):
    with Klang(lauf(tag(j, m, 1)), -19.5 + (i % 3 == 0) - .12 * i, f'Licht erreicht Monat {i + 1}', ort(j, m, 1, 4), 0., 0.) as k: a = (1.19, 2.37)[i % 2]; k.lage('glas1', 0., 0., a, .9, .001, .7, GT((-5, -2, 0, -2, 0, 2, 0, 2, 5, 2, 5)[i]), h=600, f=8000, auf=True, vor=.003)
d = T.lauf[1] - T.lauf[0]
with Klang(T.lauf[0], -27., 'feines Rieseln, solange das Licht läuft', tief=-6., nach=d + 2) as k: [k.lage('rieseln1', j * 1.0 - .1, 0., 35.45, 1.25, .25, .25, 1., h=2200, f=11000, zug=(-.3 + .3 * j, .1 + .2 * j)) for j in range(int(np.ceil(d)))]
with Klang(T.mehr, -5., 'Karfreitag 2028 springt auf', ort(2028, 4, 14, 4), 0., 5.) as k: k.lage('glas2', 0., 0., 0., 1.3, .001, 1.0, 784 / 505, h=300, f=9000, auf=True, vor=.003); k.lage('raste1', 0., -4., 1.09, .12, .001, .06, 1., h=900, auf=True, vor=.003); k.lage('zupf2', 0., -1., .05, .34, .001, .2, 1.05, h=45, auf=True, vor=.004, satt=.6); k.lage('tief2', 0., 1., .15, .6, .01, .4, 1.1, tief=True, satt=.3)

# ==== 4 Zurückklauen: Meldung kommt zurück, wird angetippt, teilt sich in zehn Urlaubstage ====
with Klang(T.meldung + .35, -11., 'Die Meldung steigt wieder auf', -.1, None, 5.) as k: luft(k, 'wisch', EWEG * .7, 0., (-.2, 0.), .85, f=6000); luft(k, 'zug', EWEG * .7, -5., (0., 0.), .8, 70, 4500, satt=.4)
with Klang(T.zurueck, -5., 'Tipp: die Tage werden zurückgeklaut', -.1, 0., 4.) as k: tipp(k, 0., 0.); k.lage('zupf2', 0., -3., .05, .3, .001, .18, 1.1, h=50, auf=True, vor=.004, satt=.5); k.lage('pop', .012, -8., 0., .075, .002, .012, 1.5, h=120)
with Klang(T.zehn, -6., 'Die Karte teilt sich in zehn Urlaubstage', 0., None, 4.) as k:          # Kartenspiel fächert auf, zehn Kanten im Takt der Bewegung (0,045 s je Tag)
    k.lage('karten1', .02, 0., 2.68, .62, .02, .20, 1., h=150, zug=(-.5, .6), dicht=4.); luft(k, 'zug', .30, -5., (-.4, .5), 1., 70, 8000, satt=.4); [k.lage(c[0], .28 + .045 * i, -5. - .3 * i, c[1], c[2], .001, .07, .95 * 2 ** (i / 12), h=250, auf=True, vor=.004, p=-.4 + .09 * i) for i in range(10) for c in [nimm('karte')]]
wechsel(T.zwanzig - .25, 1., 'Aus zehn Tagen werden 22', (-.3, .3), -10.)
with Klang(T.zwanzig, -10., '„zweiundzwanzig“: Glasklang zur großen Zahl', 0., 0., 4.) as k: [k.lage('glas2', .09 * i, -1.5 * i, 0., 1.2, .001, .9, f / 505, h=300, f=8000, auf=True, vor=.003) for i, f in enumerate((587.3, 784.))]; k.lage('tief3', 0., 0., .15, .8, .01, .5, 1.1, tief=True, satt=.3)
with Klang(FOLGEN[0] + .06, -21., 'Blase „Folgen“ erscheint (sehr leise)', .7, None, 0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)

# ==== 5 und 6 Ostern und Mai: Tage umklappen, roter Rahmen ====
def klappen(t, r, x, pg, was, mit=True):          # Tipp auf t, die Karte dreht sich (hochkant bei t + 0,19 s) und legt sich bei t + 0,42 s ab
    with Klang(t, pg, was, x, 0. if mit else None, 3.) as k:
        if mit: tipp(k, 0., -3.)
        c = nimm('karte'); k.lage(c[0], .19, 0., c[1], c[2], .002, .08, r, h=220, auf=True, vor=.03, dicht=4.); k.lage('zupf2', .40, -7., .05, .24, .001, .14, r * 1.2, h=70, auf=True, vor=.004, satt=.5)
def rahmen(t, was):          # roter Stift zieht den Rahmen in 1,15 s, am Ende rastet er zu
    n, a, d = nimm('stift'); vx, vv = EIOV; laut = [(float(q) * 1.15, float(np.interp(q, vx, vv)) ** .45) for q in np.linspace(0, 1, 40)]
    with Klang(t, -11., was, 0., None, 2.) as k: [k.lage(n, .52 * j, 0. - j, a, d, .06, .10, 1. - .06 * j, h=250, f=9000, zu=[(max(0., q - .52 * j), v) for q, v in laut if q >= .52 * j - .03], zug=((-.6, .6), (.6, -.4))[j]) for j in range(2)]; k.lage('raste2', 1.10, -3., 4.50, .16, .001, .08, .95, h=300, auf=True, vor=.003); k.lage('platte2', 1.10, -5., .0, .26, .001, .14, 1.2, h=120, auf=True, vor=.004)
G5 = lambda nr: (84 + 74 + (nr % 5) * 652 / 4) / 540 - 1; G6 = lambda nr: (84 + 60 + (nr % 6) * 679 / 5) / 540 - 1; HT = lambda n: 2 ** (n / 12)
wechsel(T.ostern, .85, 'Fahrt zu Ostern', (.3, -.3), -8.5)
for i, t in enumerate(T.o): klappen(t, .92 * HT((0, 2, 4, 7)[i]), G5(i + 4), -8., f'Urlaubstag {i + 1} klappt um')
rahmen(T.oRahmen, 'Roter Rahmen um zehn freie Tage')
wechsel(T.mai, .85, 'Fahrt zum Mai', (-.3, .3), -8.5)
for i, t in enumerate(T.m): klappen(t, .92 * HT((0, 2, 4, 5, 7, 9)[i]), G6((1, 4, 5, 6, 7, 8)[i]), (-8., -8., -10., -10.5, -10.5, -9.)[i], f'Urlaubstag {i + 5} klappt um', i < 2)
rahmen(T.mRahmen, 'Roter Rahmen um zwölf freie Tage')

# ==== 7 Einreichen ====
wechsel(T.plan, .85, 'Alle zehn Tage im Überblick', (.3, -.3), -8.5)
with Klang(T.ein, -2.5, 'Stempel: „Eingereicht“', .1, 0., 6.) as k: k.lage('stempel1', 0., 0., 0., .21, .001, .10, .85, h=60, auf=True, vor=.004, satt=.6); k.lage('stempel2', 0., -2., 2.24, .30, .002, .15, .9, h=70, auf=True, vor=.01, satt=.5); k.lage('karton2', 0., 0., .03, .36, .002, .22, 1., h=45, auf=True, vor=.005, satt=.8); k.lage('tief2', 0., 1., .15, .5, .01, .35, 1.2, tief=True, satt=.3)
with Klang(T.ein + .3, -15., 'Haken auf dem Knopf', 0., None, 0.) as k: k.lage('filzstift1', 0., 0., 1.92, .14, .02, .05, 1.25, h=500, f=9000); k.lage('filzstift1', .15, 1., 2.28, .22, .02, .10, 1.15, h=500, f=9000)

# ==== 8 Großbritannien und Deutschland ====
wechsel(T.insel, .80, 'Zwei Länder im Dezember', (-.3, .3), -8.5)
X1 = lambda j: (104 + 152 * (j + .5)) / 540 - 1
for i, a in ((1, T.nachholen), (0, T.nachholen + .42)):          # ersatz() in lagen.js: erst der zweite, dann der erste Feiertag, je 0,95 s
    with Klang(a, -12., f'{2 - i}. Ersatztag gleitet weiter', 0., None, 3.) as k: q = nimm('schub'); k.lage(q[0], .95 * EIO - .16, 0., q[1], q[2] - q[1], .12, .25, .8, h=200, f=8000, zug=(X1(i), X1(i + 2)), dicht=4.); luft(k, 'wisch', .95 * EIO, -3., (X1(i), X1(i + 2)), .9, f=6000)
    with Klang(a + .95, -7. - 1. * i, f'{2 - i}. Ersatztag rastet am {("Montag", "Dienstag")[i]} ein', X1(i + 2), 0., 5.) as k: r = (1., 1.12)[i]; k.lage('raste1', 0., 0., 1.09, .12, .001, .06, r, h=900, auf=True, vor=.003, dicht=4.); k.lage('platte2', 0., -2., .0, .30, .001, .16, r, h=90, auf=True, vor=.004, satt=.3); k.lage('zupf2', 0., -1., .05, .34, .001, .2, r, h=45, auf=True, vor=.004, satt=.6)
with Klang(T.anspruch, -13., 'Arbeitstage bleiben stehen und schütteln sich', .1, 0., 5.) as k: k.lage('karton2', 0., 0., .03, .36, .002, .2, .9, h=50, auf=True, vor=.005, satt=.6); k.lage('abgelehnt', .02, -3., 0., .40, .01, .16, .8, h=60, f=1200)

# ==== 9 Abstimmung ====
wechsel(T.frage + .15, .9, 'Zwei Antworten gleiten herein', (-.2, .2), -9.5, 1.)
for i, t in enumerate((T.ja, T.nein)):
    with Klang(t, -5., f'Tipper bei der Abstimmung: „{("Nachholen", "So lassen")[i]}“', .3, 0., 5.) as k: tipp(k, 0., 0., (1., 1.1)[i]); k.lage('zupf2', 0., -2., .05, .3, .001, .18, (1.1, .98)[i], h=50, auf=True, vor=.004, satt=.5); k.lage('pop', .012, -7., 0., .075, .002, .012, (1.35, 1.1)[i], h=120)

# ==== 10 Genehmigt, dann zurück ins Jahr: das Ende rieselt über die Naht in den Anfang ====
with Klang(T.genehmigt + .10, -8., 'Neue Meldung (Marimba)', -.2, 0., 2.) as k: k.lage('marimba2', 0., 0., 0., 1.6, .002, .9, 2 ** (7 / 12), h=150, f=9000); luft(k, 'wisch', EWEG * .7 - .1, -7., (-.2, 0.), .9, f=6500)
with Klang(T.haken, -4.5, 'Haken: „Urlaub genehmigt“', MARKE * .6, 0., 5.) as k: k.lage('raste1', 0., -2., 1.09, .12, .001, .06, 1.05, h=900, auf=True, vor=.003, dicht=4.); k.lage('zupf2', 0., -1., .05, .34, .001, .2, 1.1, h=45, auf=True, vor=.004, satt=.6); [k.lage('glas2', .10 * i, -1. * i, 0., 1.3, .001, 1., f / 505, h=300, f=9000, auf=True, vor=.003) for i, f in enumerate((784., 1174.7))]
with Klang(T.weg, -15., 'Die Meldung gleitet weg', 0., None, 3.) as k: luft(k, 'wisch', .28, 0., (0., .2), 1.05, f=7000)
with Klang(T.jahr, -21., 'Das Jahr füllt sich Monat für Monat', 0., None, 0.) as k: k.lage('flick3', .22, 0., .10, 1.02, .25, .35, 1.1, h=700, f=9000, zug=(-.5, .5))
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): rund 0,5 s, 19 dB leiser
R = np.random.default_rng(7); n = int(.7 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .085)[:, None]; h[:int(.012 * SR)] = 0; h = band(h, 250, 6000); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-19 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Musik, taktgenau aus der Aufnahme gesetzt ====
# datei · bpm = gemessenes Tempo · null = Zeitpunkt der ersten Eins in der Aufnahme (s) · takte = Takte je Schleife (das Tempo wird dafür leicht gezogen) · halb = Halbtöne nach oben · laut = Anteil über 250 Hz gegen die Stimme (dB) · folge = Takte der Aufnahme (ab 0) in der Reihenfolge des Films · zug = [(von, bis, dB)] Pegel einzelner Filmtakte
MUSIK = {
    # Tropical und Soft House, warm und sonnig. 44–47 mit Schlag ab dem ersten Bild · 20–23 ohne Bassschlag ab 9,04 s unter den elf leeren Monaten, 23 ist die Atempause · 24–31 voller Schlag ab 18,08 s genau auf „zurück“ · 12–15 ab 36,15 s ohne Oberstimme · 36–39 ohne Bassschlag ab 45,19 s für Großbritannien · 40–43 wieder voll ab 54,23 s vor der Schlussfrage; 43 führt ohne Schnitt in 44
    'lucid': dict(datei='ES_Lucid - Ballpoint', bpm=105., null=0., takte=28, halb=0, laut=-21., zug=[(4, 7, -2.), (8, 16, -1.2)], folge=[*range(44, 48), *range(20, 32), *range(12, 16), *range(36, 44)]),
    # Nu-Disco-Funk mit federndem Bass, zwei Halbtöne tiefer in g-Moll. 28–31 Riff · 76–79 ohne Bass ab 9,04 s · 8–15 Akkordteil ab 18,08 s · 32–35 Riff ab 36,15 s · 36–39 Flächen ab 45,19 s · 24–27 Riff ab 54,23 s
    'midnight': dict(datei='ES_Midnight Specials - Ash Nino', bpm=105., null=0., takte=28, halb=-2, laut=-22., zug=[(8, 16, -2.)], folge=[*range(28, 32), *range(76, 80), *range(8, 16), *range(32, 40), *range(24, 28)]),
    # Tropical House mit mehr Schwung. 44–47 voll · 20–23 leichter ab 7,91 s · 24–39 am Stück ab 15,82 s · 48, 49, 54, 55 leichter ab 47,45 s · 40–43 voll ab 55,36 s auf „Sollten wir“
    'solidago': dict(datei='ES_Solidago - Dye O', bpm=120., null=0., takte=32, halb=0, laut=-22.5, folge=[*range(44, 48), *range(20, 40), 48, 49, 54, 55, *range(40, 44)]),
    # 20–23 ohne Bassschlag unter Einstieg und Wochenende · 12–14 fast nur Fläche unter den elf leeren Monaten, 23 als Anlauf · 24–36 mit Schlag ab 17,45 s („klaust du dir jetzt zurück“) · 17–19 ohne Schlag für Großbritannien · 40–43 mit Schlag ab „Bei uns …“ · 19 führt ohne Schnitt in 20
    'displaced': dict(datei='musik', bpm=110, null=0., takte=29, halb=0, laut=-21.5, folge=[20, 21, 22, 23, 12, 13, 14, 23, *range(24, 37), 17, 18, 19, 40, 41, 42, 43, 19]),
}
VORGABE = next(iter(MUSIK)); STUECK = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--musik=')), VORGABE); MU = MUSIK.get(STUECK) or sys.exit(f'unbekanntes Stück {STUECK}, möglich: ' + ', '.join(MUSIK)); NACH = '' if STUECK == VORGABE else '_' + STUECK
FOLGE, MT = MU['folge'], MU['takte']; MTAKT = L / MT; ZUG = 240 / MU['bpm'] / MTAKT; assert len(FOLGE) == MT and abs(ZUG - 1) < .02, 'Taktfolge zu kurz oder mehr als 2 % Tempoänderung'          # MTAKT = ein Takt im Film (s), ZUG = Tempo im Film gegen die Aufnahme
def aufnahme(m):
    """Musikstück im Tempo des Films und um „halb“ Halbtöne verschoben (rubberband, Tempo und Tonhöhe unabhängig voneinander); ohne Änderung die Aufnahme selbst"""
    if abs(ZUG - 1) < 1e-6 and not m['halb']: return s(m['datei'])
    f = f"{D}/sfx/{m['datei']}.wav"; os.path.exists(f) or sys.exit(f'Musik fehlt: {f} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs music <ID> urlaub2027/sfx)')
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-t', f"{(max(FOLGE) + 3) * 240 / m['bpm'] + m['null']:.3f}", '-i', f, '-af', f"aresample={SR},rubberband=tempo={ZUG:.8f}:pitch={2 ** (m['halb'] / 12):.8f}:pitchq=quality:channels=together", '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
mu = aufnahme(MU); X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * MTAKT * SR); qk = lambda m: round((m * MTAKT + MU['null'] / ZUG) * SR); mus = np.zeros((N, 2)); q = 0
for i, m in enumerate(FOLGE):
    a, b = tk(i), tk(i + 1) if i < MT - 1 else N; q = q if i and FOLGE[i - 1] == m - 1 else qk(m); mus[a:b] = mu[q:q + b - a]; q += b - a; nx = FOLGE[(i + 1) % MT]          # q = Stelle in der Aufnahme; folgen Takte aufeinander, läuft sie einfach weiter
    if nx != m + 1:
        z = mu[max(0, qk(nx) - X):qk(nx)]; z = np.concatenate([np.zeros((X - len(z), 2)), z]); mus[b - X:b] = mus[b - X:b] * np.cos(ko) + z * np.sin(ko)          # Schnitt genau auf der Eins, 45 ms davor überblendet
zg = np.zeros(N)
for v, b, d in MU.get('zug', []): zg[tk(v):tk(b)] = d
mus = mus * 10 ** (rund(lambda q: lp(q, 5), zg[:, None]) / 20)
print(f"Musik „{STUECK}“: {MT} Takte, {240 / MTAKT:.3f} BPM im Film ({100 * (ZUG - 1):+.2f} %), {MU['halb']:+d} Halbtöne")
CA.clear(); ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]          # weicht der Stimme sanft um bis zu 5 dB
msh = mus - .6 * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck; mus = mus * v_hi / np.sqrt(np.mean(hoch(mus) ** 2)) * 10 ** (MU['laut'] / 20)

# ==== Mischung auf dem Ring ====
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht
SP = (500, 4000); fx = np.tanh(fx / .62) * .62; u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO = sb(u), sb(m), sb(o); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = SATZ['klau'][1] + .1
SOLL = np.where(WA < EIN, 10.3, 11.5); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .015, .04); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, EIN, EIN + .4, L - .3, L), (1, 1, 0, 0, 1))[:, None]
def kurve():
    """Verlauf in dB, 1 ms Raster: je Wort sein Wert, in kurzen Lücken dazwischen ein gerader Übergang, in Pausen 0"""
    n = len(tm); g = np.zeros(n + 6000)
    for i in range(len(WA)):
        for j in (-1, 0, 1):
            p, q = (round((v + j * L) * 1000) + 3000 for v in (WA[i] - VORL[i], WB[i] + .005)); k = (i + 1) % len(WA); r = round((WA[k] - VORL[k] + (j + (k == 0)) * L) * 1000) + 3000
            if 0 < r - q < (90 if WA[i] < EIN else 280) and q > 0 and r < len(g): g[q:r] = np.minimum(g[q:r], np.linspace(GW[i], GW[k], r - q))
            if q > 0 and p < len(g): g[max(0, p):q] = np.minimum(g[max(0, p):q], GW[i])
    return sosfiltfilt(butter(2, 9, 'low', fs=1000, output='sos'), minimum_filter1d(g, 61))[3000:3000 + n]
for _ in range(14):
    g = kurve(); q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; ku, km, ko_ = q(.45 - .12 * an[:, 0]), q(1.), q(.60 - .40 * an[:, 0]); z = SU * ku + SM * km + SO * ko_; zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -26, 0)
fxn = u * ku + m * km + o * ko_; del u, m, o, z, zq, ku, km, ko_, SU, SM, SO
G = 8.; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/urlaub_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{D}/mix_urlaub_{kind}{NACH if kind == "music" else ""}.flac'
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
    fertig = {k: s(f'{D}/mix_urlaub_{k}{NACH if k == "music" else ""}.flac') for k in ('music', 'nomusic')}; print('Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N, '=', round(L, 4), 's')
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(41 * SR), int(43 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz)
    fq = (sb(fxn) ** 2).mean(1); mq = (sb(mus) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; alle = np.concatenate(IX); spr = alle[vq[alle] > laut * .01]
    pegel = lambda x: 10 * np.log10(vq[spr].mean() / x[spr].mean()); print(f'Abstand im Sprachband, während Tom spricht: Geräusche {pegel(fq):.1f} dB, Musik {pegel(mq):.1f} dB unter der Stimme'); i = np.concatenate([IX[k] for k in np.where(WA < EIN)[0]]); i = i[vq[i] > laut * .01]; print(f'Einstieg bis {KL(EIN)} s: Geräusche {10 * np.log10(vq[i].mean() / fq[i].mean()):.1f} dB unter der Stimme')
    print('je Wort im Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:10]), '| unter 10 dB:', sum(d < 10 for _, d, t in WL), 'von', len(WL), '| stärkstes Ausweichen', round(float(g.min()), 1), 'dB')
    # 3. Verlauf
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; je Takt:', ' '.join(f'{m}:{20 * np.log10(np.sqrt(np.mean(hoch(mus)[tk(i):tk(i + 1)] ** 2)) / v_hi):.0f}' for i, m in enumerate(FOLGE)))
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % MT]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % MT] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    print('Geräusche je Sekunde (lautestes 50-ms-Stück, dB gegen das laute Zehntel der Stimme):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{D}/mix_urlaub_music{NACH}.flac', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; mo = {round(float(t)): float(m_) for t, m_ in re.findall(r't: *([\d.]+) .*?M: *(-?[\d.]+)', r) if abs(float(t) - round(float(t))) < .03}; print('fertige Datei:', ' '.join(r[r.rindex('Summary:'):].split())); print('Lautheitsverlauf je Sekunde (LUFS, 400 ms):', ' '.join(f'{k}:{v:.0f}' for k, v in mo.items()))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/urlaub_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32)); json.dump([(z[0], z[3], z[2]) for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/urlaub_plan.json', 'w', encoding='utf-8'))
