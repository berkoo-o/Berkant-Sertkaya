# Ton „Was wäre, wenn nur Männer ab 45 gewählt hätten?“ (nur YouTube): nahtlose Schleife in Stereo (28 Takte bei 110 BPM = 61,091 s)
#   python audio_maenner45.py [-v]   → mix_maenner45_music.flac (mit Musik) und mix_maenner45_nomusic.flac (nur Stimme und Geräusche)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
#   --musik=<name> mischt ein anderes Stück aus der Tabelle MUSIK als Hörprobe nach mix_maenner45_music_<name>.flac (Vorgabe ist das erste Stück der Tabelle)
# Alle Zeiten kommen beim Start aus src/zeit.js (T, L). Verschiebt sich dort etwas, wandert der Ton mit; nur die Taktfolgen der Musik (Tabelle MUSIK) stehen fest.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau wie in ../urlaub2027/audio_urlaub.py. Quellen: SOUNDS.md.
# Alle Parteien klingen gleich: dieselben Aufnahmen, derselbe Pegel; nur die Höhe des Balkens stimmt den Landeton ein wenig.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv
Q = {}
for o in ('zugewandert', 'ohnesteuern', 'neuwahl', 'steuern_popup', 'zeichen', 'urlaub2027', 'maenner45'): Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')})          # eigene Aufnahmen gehen vor

# ==== Zeiten ====
_z = json.loads(subprocess.run(['node', '--input-type=module', '-e', "let s='';for await(const c of process.stdin)s+=c;const m=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));console.log(JSON.stringify({T:m.T,L:m.L}))"], input=open(f'{D}/src/zeit.js', encoding='utf-8').read().encode(), capture_output=True, check=True).stdout)
class Zeiten(dict): __getattr__ = dict.__getitem__
T = Zeiten(_z['T']); WORTE = [(re.sub('[.,?!:]', '', w['text']), w['a'], w['b']) for w in json.load(open(f'{D}/voice/worte.json', encoding='utf-8'))]; SATZ = json.load(open(f'{D}/voice/saetze.json', encoding='utf-8'))['satz']
TAKT = 240 / 110; SR = 48000; N = round(_z['L'] * SR); L = N / SR; TAKTE = round(L / TAKT); assert abs(TAKTE * TAKT - L) < .001, 'die Länge ist kein ganzer Takt'
class Kurve:
    """Bewegungskurve aus basis.js: spitze = Stelle der höchsten Geschwindigkeit, bei(q) = wann der Anteil q des Weges geschafft ist, tempo(u) = Geschwindigkeit 0 … 1"""
    def __init__(k, x1, y1, x2, y2): m = np.linspace(0, 1, 4001); k.x, k.y = (3 * m * (1 - m) ** 2 * a + 3 * m * m * (1 - m) * b + m ** 3 for a, b in ((x1, x2), (y1, y2))); k.v = np.gradient(k.y, k.x); k.v /= k.v.max(); k.spitze = float(k.x[np.argmax(k.v)])
    def bei(k, q): return float(np.interp(q, k.y, k.x))
    def wert(k, u): return np.interp(u, k.x, k.y)
    def tempo(k, u): return np.interp(u, k.x, k.v)
SCHUB, EIO, WEG = Kurve(.34, 0, .22, 1), Kurve(.6, 0, .2, 1), Kurve(.5, 0, .16, 1); JUNG = .34          # eSchub, eIO, eWeg; Anteil der Wähler unter 45
dauer = lambda w: w[1] - w[0]
REIHEN = [T.frauen[0] + dauer(T.frauen) * SCHUB.bei((.5 * (z + .5) / 3 + .002) / .5) for z in range(3)]          # wie in video.js: Zeitpunkt, an dem die Lichtkante eine Reihe Frauen verlässt
SPALTEN = [(T.jung[0] + dauer(T.jung) * SCHUB.bei((JUNG * (i + .5) / 17 + .002) / JUNG), (92 + (i + .5) / 17 * 300) / 540 - 1) for i in (1, 4, 7, 10, 13, 16)]          # und je Dreierspalte der Jüngeren (Zeit, Seite)
RAST = .03          # so lange vor dem Ende einer Reglerfahrt rastet der Regler (dort blitzt er auf und federt)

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
vo = s(f'{D}/voice/stimme.flac').astype(float); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = vo * .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 2.
def anschlag(x, bis=.6): e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR          # Beginn des Anschlags: erste Stelle mit 45 % des Höchstwerts (3 ms)
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens „tief“ dB lauter. sitz = Stellen neben t, an denen ein Schlag sitzen muss (nur Prüfung)"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=3., nach=5.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel, was, x, sitz if sitz is None or isinstance(sitz, list) else [sitz], tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, satt=0., tief=False, p=0., vor=.02, zug=None, dicht=0., roh=None):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = [(Zeit, Pegel)], auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), satt = Obertöne der Tiefe für kleine Lautsprecher, zug = (Seite am Anfang, am Ende), dicht = Spitzen auf das so Vielfache des 50-ms-Pegels runden, roh = fertig verbogenes Stück statt des Ausschnitts"""
        x = roh if roh is not None else s(name)[int(max(0, a) * SR):int((a + d) * SR)].astype(float); x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (32 if tief else 60), 2)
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
V = {'swisch': [('swisch3', .00, .10, .32), ('swisch3', .84, .96, 1.18), ('swisch3', 1.62, 1.75, 1.98), ('swisch3', 2.44, 2.58, 2.82)], 'wisch': [('wisch1', .00, .08, .26), ('wisch1', .50, .57, .72), ('wisch1', 1.06, 1.13, 1.34), ('wisch1', 1.54, 1.65, 1.92)], 'zug': [('swisch1', .02, .35, .62), ('swisch1', 1.24, 1.59, 1.86), ('swisch1', 2.50, 2.80, 3.06)], 'papier': [('papierluft', 3.25, 3.40, 3.72), ('papierluft', 1.60, 1.84, 2.22), ('papierluft', 4.40, 4.55, 4.90)],
     'regler': [('fader1', 8.27, 9.06), ('fader1', 6.57, 7.22), ('fader1', 11.68, 12.36), ('fader1', 10.07, 10.62)]}; IDX = {}          # wechselt reihum: (Aufnahme, Beginn, lauteste Stelle, Ende) oder (Aufnahme, Beginn, Ende)
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
def luft(k, sorte, spitze, db, zug=(0, 0), r=1., h=90, f=9000, **o): n, a, m, z = nimm(sorte); k.lage(n, spitze - (m - a) / r, db, a, z - a, .5 * (m - a) / r, .6 * (z - m) / r, r, zug=zug, h=h, f=f, **o)          # Luftzug, dessen lauteste Stelle auf „spitze“ sitzt (dort ist die Bewegung am schnellsten)
def wechsel(w, was, zug, db=-13.):
    """Die Figuren gleiten in eine neue Aufstellung: ein weicher, tiefer Wisch auf der schnellsten Stelle, kein Schlag"""
    p = EIO.spitze * dauer(w)
    with Klang(w[0], db, was, tief=3.) as k: luft(k, 'wisch', p, -2., zug, .72, f=4200); luft(k, 'zug', p + .02, 0., zug, .70, 70, 3600, satt=.4)

# ==== 1 Hook: Schalter fällt, Reihe für Reihe gehen die Frauen aus, dann Spalte für Spalte die Jüngeren, zum Schluss rastet es schwer ein ====
with Klang(T.frauen[0], 1.5, 'Hook: schwerer Hebel fällt, die Lichtkante läuft los', 0., 0., 5.) as k: k.lage('hebel1', 0., 0., 2.40, .55, .001, .25, 1., h=45, auf=True, vor=.004, satt=.8); k.lage('kipp1', 0., -3., 5.93, .16, .001, .08, .95, h=70, auf=True, vor=.003, dicht=4.); k.lage('tief2', -.02, 2., .10, .55, .003, .40, 1.15, tief=True, satt=.3)
with Klang(T.frauen[0], -2., 'Lichtwelle über die Reihen der Frauen', 0., None, 5.) as k: p = SCHUB.spitze * dauer(T.frauen); luft(k, 'zug', p, 0., (-.2, .2), .62, 70, 6000, satt=.5); luft(k, 'swisch', p, -5., (.2, -.2), .70, 150, 8000)
for i, t in enumerate(REIHEN):          # je Reihe ein Hallenschalter mit Körper, jede tiefer als die vorige
    r = (1.08, 1., .90)[i]
    with Klang(t, (1.5, 2., 2.5)[i], f'Reihe {i + 1} der Frauen erlischt', (-.25, .25, 0.)[i], 0., 5.) as k: k.lage(('halle2', 'halle1')[i % 2], 0., 0., 0., .75, .001, .5, r, h=60, auf=True, vor=.004, satt=.5, dicht=4.5); k.lage('kipp1', 0., -2., (.19, 1.45, 2.77)[i], .20, .001, .10, r, h=60, auf=True, vor=.003, satt=.6, dicht=4.); k.lage('schlag1', 0., 1., (.03, .96, 1.91)[i], .30, .002, .16, r, tief=True, auf=True, vor=.006, satt=.5); k.lage('tief3', -.02, 1., .06, .5, .003, .36, 1.1 * r, tief=True, satt=.2)
with Klang(T.frauen[1] - RAST, -.5, 'Regler rastet: nur noch Männer', 0., 0., 5.) as k: k.lage('hebel1', 0., 0., .30, .30, .001, .16, 1.1, h=60, auf=True, vor=.004, satt=.6); k.lage('raste2', 0., -4., 4.50, .16, .001, .08, .85, h=300, auf=True, vor=.003); k.lage('zupf2', 0., -1., .05, .34, .001, .2, .95, h=45, auf=True, vor=.004, satt=.6)
with Klang(T.jung[0], -3.5, 'Lichtkante läuft nach rechts über die Jüngeren', 0., None, 4.) as k: p = SCHUB.spitze * dauer(T.jung); luft(k, 'zug', p, 0., (-.9, .1), .75, 80, 7000, satt=.4); luft(k, 'wisch', p, -4., (-.9, .1), .8, f=8000)
for i, (t, x) in enumerate(SPALTEN):          # leichtere Schalter, immer höher und enger, sie laufen mit der Kante nach rechts
    n, a = (('schalt6', .02), ('schaltaus1', 0.), ('schalt6', 1.19), ('kipp1', 4.02), ('schalt6', 3.48), ('kipp1', 5.60))[i]; r = .92 * 2 ** (i / 12)
    with Klang(t, -.5 + .2 * i, f'Spalte {i + 1} der Jüngeren erlischt', x, 0., 4.) as k: k.lage(n, 0., 0., a, .16, .001, .07, r, h=150, auf=True, vor=.003, dicht=4.); k.lage('zupf2', 0., -3., .05, .26, .001, .15, 1.1 * r, h=50, auf=True, vor=.004, satt=.6); k.lage('halle1', 0., -7., 0., .40, .001, .28, 1.25 * r, h=250, auf=True, vor=.004)
with Klang(T.jung[1] - RAST, 3., 'Schweres Einrasten: Männer ab 45', 0., 0., 6.) as k: k.lage('hebel1', 0., 0., 3.66, .60, .001, .30, .88, h=42, auf=True, vor=.004, satt=.8); k.lage('raste2', 0., -5., 6.36, .18, .001, .09, .75, h=250, auf=True, vor=.003); k.lage('halle2', 0., -3., 0., 1.1, .001, .8, .80, h=60, auf=True, vor=.004, satt=.4); k.lage('schlag1', 0., 2., 2.00, .45, .002, .25, .92, tief=True, auf=True, vor=.006, satt=.5); k.lage('tief3', -.02, 3., .06, .9, .003, .65, 1., tief=True, satt=.3)

# ==== 2 Stimmzettel: wächst aus einer Figur, zwei Kreuze, zwei rote Striche, fällt in den Schlitz ====
p = EIO.spitze * dauer(T.zettel)
with Klang(T.zettel[0], -10., 'Ein Stimmzettel wächst aus einer Figur', 0., None, 0.) as k: k.lage('bogenpapier2', p - .30, 0., .12, .72, .03, .25, 1., h=180, dicht=4.); luft(k, 'papier', p, 0., (.3, 0.), .85, 120, 9000)
for j, t0 in enumerate((T.kreuz - .6, T.kreuz)):          # kr() in video.js: erster Strich 0 … 0,16 s, zweiter 0,24 … 0,40 s
    with Klang(t0, -10.5, f'Kreuz {j + 1}: zwei Striche mit dem Stift', (.0, .5)[j], 0., 0.) as k: [k.lage('kuli1', .24 * i - .01, -1. * i, m - .10, .22, .012, .05, 1.08 - .06 * i, h=180, f=9000) for i, m in enumerate(((1.52, .79), (2.23, 2.98))[j])]
def marker(w, a, was, zug, db):          # der Marker ist dort am lautesten, wo er am schnellsten zieht
    d = dauer(w); laut = [(float(u) * d, float(WEG.tempo(u)) ** .5) for u in np.linspace(0, 1, 40)]
    with Klang(w[0], db, was, 0., None, 0.) as k: k.lage('marker1', 0., 0., a, d + .02, .02, .10, 1., h=250, f=9000, zu=laut, zug=zug); k.lage('filzstift1', 0., -5., 1.86, .62, .03, .12, .62 / d * 1.05, h=250, f=7000, zu=laut, zug=zug)
marker(T.marke, 11.80, 'Roter Marker über der Altersgruppe', (-.5, .5), -12.); marker(T.datum, 14.25, 'Roter Marker unter dem Datum', (-.5, .1), -13.)
d = dauer(T.einwurf)          # der Zettel erreicht den Schlitz bei etwa zwei Dritteln und ist am Ende ganz darin
with Klang(T.einwurf[0], -10., 'Der Zettel fällt in den Schlitz der Urne', -.1, d, 4.) as k: luft(k, 'papier', .62 * d, -5., (0., -.1), .9, 120, 8000); k.lage('zieh3', .66 * d - .02, -4., .42, .36, .04, .06, 1.1, h=250, f=9000); k.lage('einwurf1', d, 0., .04, .50, .001, .2, .9, h=90, auf=True, vor=.005, dicht=4.); k.lage('karton2', d, 0., .03, .36, .002, .2, .9, h=45, auf=True, vor=.005, satt=.6)

# ==== 3 bis 6 Balken und Regler ====
def landung(t, was, v, x, db=-11.5, gross=1.):          # weich und tief: Karton mit Körper, darunter ein gepolsterter Schlag; höhere Balken klingen etwas tiefer, sonst für alle Parteien gleich
    r = float(np.clip((20 / v) ** .18, .86, 1.3))
    with Klang(t, db, was, x, 0., 3.) as k: k.lage('karton2', 0., 0., .03, .36, .002, .20, r, h=45, f=1500, auf=True, vor=.006, satt=.7); k.lage('platte2', 0., -7., .0, .26, .001, .14, r, h=120, f=2600, auf=True, vor=.004); k.lage('dumpf1', 0., 2. * gross, 1.68, .40, .004, .25, r, tief=True, auf=True, vor=.01, satt=.4)
BX = lambda i: (84 + i * 115 + 46) / 540 - 1; AN = EIO.bei(.955)          # Mitte des Balkens; dort ist er sichtbar angekommen
P = ['Union', 'AfD', 'SPD', 'Grüne', 'Linke', 'BSW', 'FDP']; E = dict(m2=[34.05, 23.40, 17.49, 9.20, 4.75, 4.04, 4.32], m1=28.30, w1=19.33, w2=33.62)          # aus daten.js, nur für die Tonhöhe
def wachsen(t, d, x, db=-20.):
    with Klang(t, db, '', x, None, 0.) as k: luft(k, 'zug', EIO.spitze * d, 0., (x, x), .7, 90, 2600)
for i, t in enumerate(T.drei): wachsen(t, .92, BX(i)); landung(t + .92 * AN, f'Balken {P[i]} landet', E['m2'][i], BX(i), -11.5 if i < 3 else -13.)
for i, t in enumerate(T.unter): landung(t + .72 * AN, f'Balken {P[4 + i]} landet unter der Linie', 6., BX(4 + i), -14., .5)
with Klang(T.fuenf[0] + .06, -18., 'Die 5-Prozent-Linie leuchtet auf', 0., 0., 0.) as k: k.lage('schaltaus1', 0., -6., 0., .12, .001, .06, .9, h=250, f=5000, auf=True, vor=.003); k.lage('glas1', 0., 0., 1.19, .9, .002, .7, 392 / 1024.3, h=250, f=5000, auf=True, vor=.004)
def fallen(t, db): 
  with Klang(t, db, 'Die Balken fallen', 0., None, 3.) as k: p = .09 + EIO.spitze * .55; luft(k, 'zug', p, 0., (-.2, .2), .68, 70, 3600, satt=.4); k.lage('karton2', .09 + .55 * AN, -1., .03, .36, .002, .2, .92, h=45, f=1300, auf=True, vor=.006, satt=.6); k.lage('dumpf1', .09 + .55 * AN, 1., 1.68, .40, .004, .25, .95, tief=True, auf=True, vor=.01, satt=.3)
def regler(w, was, zug, x=0., db=-10.5, r=1.):          # ein echter Studioregler gleitet mit dem Tempo der Bewegung, am Ende rastet er satt ein
    d = dauer(w); n, a, z = nimm('regler'); d1 = min(z - a, d * .92); laut = [(float(u) * d, float(SCHUB.tempo(u)) ** .55) for u in np.linspace(0, 1, 40)]
    with Klang(w[0], db - 4.5, was + ' (gleitet)', 0., None, 0.) as k: k.lage(n, 0., 0., a, d1, .03, .12, r, h=140, f=8000, zu=laut, zug=zug); luft(k, 'zug', SCHUB.spitze * d, -5., zug, .8, 90, 3500)
    with Klang(w[1] - RAST, db, was + ' (rastet)', x, 0., 3.) as k: k.lage('kipp1', 0., 0., 5.93, .16, .001, .08, .9 * r, h=70, auf=True, vor=.003, dicht=4.); k.lage('raste2', 0., -7., 4.50, .16, .001, .08, .85 * r, h=300, f=9000, auf=True, vor=.003); k.lage('zupf2', 0., -1., .05, .34, .001, .2, r, h=45, auf=True, vor=.004, satt=.6)
fallen(T.leer, -11.5); fallen(T.zuFrauen[0], -15.); fallen(T.ab45[0], -15.); fallen(T.gross[0], -15.)
regler(T.unter45, 'Regler Alter: unter 45', (.6, -.4), -.3)
wachsen(T.afd, 1., 0.); landung(T.afd + AN, 'Neue Balken landen: Männer unter 45', E['m1'], BX(1), -11.5)
regler(T.zuFrauen, 'Regler Geschlecht: Frauen', (-.5, -.5), -.5, r=1.06)
wachsen(T.linke, 1., 0.); landung(T.linke + .16 + AN, 'Neue Balken landen: Frauen unter 45', E['w1'], BX(4), -11.5)
regler(T.ab45, 'Regler Alter: ab 45', (-.4, .6), .3)
wachsen(T.union, 1., 0.); landung(T.union + AN, 'Neue Balken landen: Frauen ab 45', E['w2'], BX(0), -11.5)

# ==== 7 Vier Felder leuchten nacheinander auf: vier abgestufte Lichttöne (G, B, D, G), je mit einem weichen Schalter ====
TON = (392., 466.2, 587.3, 784.); FX = [(84 + 153) / 540 - 1, (402 + 297) / 540 - 1] * 2          # Seite der Felder
def felder(zeiten, db, was, lang=1.2):
    for i, t in enumerate(zeiten):
        with Klang(t + .02, db, f'{was} {i + 1} leuchtet auf', FX[i], 0., 3.) as k: k.lage('glas2', 0., 0., 0., lang, .001, lang * .75, TON[i] / 505, h=250, f=6500, auf=True, vor=.003); k.lage('schaltaus1', 0., -5., 0., .16, .001, .08, .95 + .05 * i, h=120, f=6000, auf=True, vor=.003); k.lage('zupf2', 0., -5., .05, .30, .001, .18, 1. + .06 * i, h=50, auf=True, vor=.004, satt=.5)
wechsel(T.gross, 'Vier Felder schieben sich auf', (-.2, .2)); felder(T.sieger, -10.5, 'Feld')

# ==== 8 und 9 Männer ab 45 im Detail, dann geht die Schere auf ====
with Klang(T.nurwir[0] + .08, -12., 'Drei Felder gehen aus', -.2, 0., 3.) as k: k.lage('halle1', 0., 0., 0., .55, .001, .4, .85, h=60, f=5000, auf=True, vor=.004, satt=.4); k.lage('schaltaus1', 0., -3., 0., .16, .001, .08, .85, h=120, auf=True, vor=.003)
wechsel(T.detail, 'Die Männer ab 45 rücken zusammen', (.2, -.3), -14.)
regler(T.stufe1, 'Auswahl: 45 bis 59', (.5, -.5), -.4, -11.)
for i, t in enumerate(T.punkte): x = (316, 170)[i] / 540 - 1; wachsen(t - .30, .85, x); landung(t - .30 + .85 * AN, f'Säule {("AfD", "Union")[i]} landet bei 30', 30., x, -11.)          # beide Säulen sind fast gleich hoch, also derselbe Klang
with Klang(T.dreissig + .62, -15., 'Fragezeichen in der Spalte „ab 70“', .4, 0., 0.) as k: k.lage('glas2', 0., 0., 0., 1., .001, .8, 587.3 / 505, h=250, f=5000, auf=True, vor=.003); k.lage('zupf2', 0., -4., .05, .30, .001, .18, 1.1, h=50, auf=True, vor=.004, satt=.5)
regler(T.stufe3, 'Auswahl: ab 70', (-.4, .5), .4, -11.)
F0 = {'geige1': ((5.95, 92.75), (6.45, 92.9), (6.95, 93.5), (7.45, 94.5), (7.75, 96.5), (9.95, 91.25), (10.45, 92.6), (10.95, 93.75), (11.45, 96.75), (11.95, 99.), (12.20, 101.75), (12.48, 104.25)), 'glasig1': ((0, 672.), (14, 672.))}          # gemessene Tonhöhe der Aufnahmen
def gebogen(name, a, ziel, d):
    """Stück ab a so verbiegen, dass es in d Sekunden genau dem Tonverlauf ziel(t) folgt"""
    n = int(d * SR); m = np.arange(0, n + 48, 48); pos = np.empty(len(m)); q = a
    for i, j in enumerate(m): pos[i] = q; q += .001 * ziel(j / SR) / float(np.interp(q, *zip(*F0[name])))
    p = np.interp(np.arange(n), m, pos) * SR; x = s(name); j = np.clip(p.astype(int), 0, len(x) - 2); g = (p - j)[:, None]; return x[j] * (1 - g) + x[j + 1] * g
d = dauer(T.schere); D1 = d + .45; stand = lambda t, w: 2 ** (np.interp(WEG.wert(min(1., t / d)) * 2, (0, 1, 2), w) / 12)          # Halbtöne wie die Linien im Bild: Start fast gleich (G), nach oben zum C (29,6 → 32,4 → 41,3), nach unten zum C darunter (30,4 → 24,5 → 13,7)
with Klang(T.schere[0], -13., 'Die Schere geht auf: ein Saitenton teilt sich, einer steigt, einer sinkt', 0., None, 0., D1 + 2) as k:
    zu = [(0, 0), (.25, .55), (.45 * d, 1.), (d, .8), (D1, 0.)]
    for w, a, b, zug in (((0, 1.2, 5.), 9.95, 2.3, (-.5, .7)), ((0, -2.6, -7.), 5.95, 2.3, (-.5, .1))): k.lage('geige1', 0., 0., fi=.12, fo=.4, h=150, f=2600, zu=zu, zug=zug, roh=gebogen('geige1', a, lambda t: 98. * stand(t, w), min(D1, 2.3))); k.lage('glasig1', 0., -5., fi=.2, fo=.5, h=350, f=4000, zu=zu, zug=zug, roh=gebogen('glasig1', b, lambda t: 784. * stand(t, w), D1))
for i, (t, v) in enumerate(zip(T.enden, ('41', '14'))):          # beide Zahlen landen gleich satt
    with Klang(t + .02, -10.2, f'„{v}“ landet', .45, 0., 4.) as k: k.lage('karton2', 0., 0., .03, .36, .002, .22, .92, h=45, auf=True, vor=.005, satt=.8); k.lage('kipp1', 0., -5., 2.77, .18, .001, .09, .85, h=80, auf=True, vor=.003, dicht=4.); k.lage('steinauf1', 0., -5., .02, .30, .001, .16, .95, h=80, f=4000, auf=True, vor=.004); k.lage('tief2', -.02, 2., .10, .6, .003, .42, 1.15, tief=True, satt=.3)

# ==== 10 bis 12 Zwei von drei, Schlussfrage, zurück ins erste Bild ====
wechsel(T.zurueck, 'Zurück zu hundert Figuren', (.3, -.2)); regler(T.zweidrittel, '66 von 100 leuchten', (.4, -.3), 0., -11., .95)
with Klang(T.welle, -17., 'Eine Welle läuft durch die 66 Figuren', 0., None, 0.) as k: luft(k, 'zug', .30, 0., (-.3, .7), .8, 100, 4500)
wechsel(T.frage, 'Wieder die vier Felder', (-.3, .3), -12.); felder([T.alleSieger + .10 * i for i in range(4)], -14., 'Schlussfrage: Feld', .9)
wechsel(T.anfang, 'Zurück ins erste Bild', (.3, -.3), -13.)
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): rund 0,5 s, 19 dB leiser
R = np.random.default_rng(7); n = int(.7 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .085)[:, None]; h[:int(.012 * SR)] = 0; h = band(h, 250, 6000); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-19 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Musik, taktgenau aus der Aufnahme gesetzt ====
# datei · bpm = gemessenes Tempo · null = Zeitpunkt der ersten Eins in der Aufnahme (s) · takte = Takte je Schleife (das Tempo wird dafür um höchstens 1 % gezogen) · halb = Halbtöne nach oben · laut = Anteil über 250 Hz gegen die Stimme (dB) · folge = Takte der Aufnahme (ab 0) in der Reihenfolge des Films
MUSIK = {
    # Phrasen von 8 Takten: Jeder Schnitt springt auf dieselbe Stelle der Phrase, die Tonfolge läuft also ungestört durch. Einen Halbton höher steht das Stück in B-Dur, darin liegen die Lichttöne G, B, D und der Saitenton von G nach C.
    # 6–11 ohne Schlag unter Hook und Stimmzettel · 20–23 mit weichem Schlag ab 11,45 s (der Balken der Union landet) · 8–9 ohne Schlag ab 19,09 s (Frage „Und wer lag bei Männern unter 45 vorn?“) · 26–33 ab 22,91 s (der Regler ist eingerastet) · 10–11 ohne Schlag ab 38,18 s (drei Felder gehen aus) · 20–27 ab 42,00 s („45 bis 59“ rastet ein) durch die Schere · 4–5 ohne Schlag ab 57,27 s; 5 führt ohne Schnitt in 6, die Naht ist also gar kein Schnitt
    'star': dict(datei='ES_Star Voyage - Out To The World', bpm=126.005, null=0., takte=32, halb=1, laut=-22., folge=[*range(6, 12), *range(20, 24), 8, 9, *range(26, 34), 10, 11, *range(20, 28), 4, 5]),
    # Phrasen von 4 Takten, ein Stück am Stück; einen Halbton tiefer in F-Dur (G, B, C und D liegen darin)
    'hyper': dict(datei='ES_Hyperthymesia - Frank Jonsson', bpm=94.995, null=.309, takte=24, halb=-1, laut=-22., folge=[*range(20, 44)]),
    # Phrasen von 2 Takten; zwei Halbtöne höher in B-Dur wie „star“
    'signal': dict(datei='ES_Signal Containment - Out To The World', bpm=126., null=0., takte=32, halb=2, laut=-22., folge=[*range(8, 32), *range(40, 48)]),
    # 19–23 ohne Bassschlag unter Hook und Stimmzettel · 24–27 mit Schlag ab 10,91 s („Die Union käme …“) · 22–23 Atempause zur Frage „Und wer lag bei Männern unter 45 vorn?“ · 28–34 mit Schlag ab 24,0 s · 39 Atempause vor „Bis 59 …“ · 40–46 mit Schlag durch die Schere bis 56,73 s · 17–18 ohne Schlag zur Schlussfrage; 18 führt ohne Schnitt in 19
    'displaced': dict(datei='musik', bpm=110, null=0., takte=28, halb=0, laut=-21.5, folge=[*range(19, 28), 22, 23, *range(28, 35), *range(39, 47), 17, 18]),
}
VORGABE = next(iter(MUSIK)); STUECK = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--musik=')), VORGABE); MU = MUSIK.get(STUECK) or sys.exit(f'unbekanntes Stück {STUECK}, möglich: ' + ', '.join(MUSIK))
FOLGE, MT = MU['folge'], MU['takte']; MTAKT = L / MT; ZUG = 240 / MU['bpm'] / MTAKT; assert len(FOLGE) == MT and abs(ZUG - 1) < .0101, 'Taktfolge zu kurz oder mehr als 1 % Tempoänderung'          # MTAKT = ein Takt im Film (s), ZUG = Tempo im Film gegen die Aufnahme
def aufnahme(m):
    """Musikstück im Tempo des Films und um „halb“ Halbtöne verschoben (rubberband, Tempo und Tonhöhe unabhängig voneinander); ohne Änderung die Aufnahme selbst"""
    if abs(ZUG - 1) < 1e-6 and not m['halb']: return s(m['datei'])
    f = f"{D}/sfx/{m['datei']}.wav"; os.path.exists(f) or sys.exit(f'Musik fehlt: {f} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs music <ID> maenner45/sfx)')
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-t', f"{(max(FOLGE) + 3) * 240 / m['bpm']:.3f}", '-i', f, '-af', f"aresample={SR},rubberband=tempo={ZUG:.8f}:pitch={2 ** (m['halb'] / 12):.8f}:pitchq=quality:channels=together", '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
mu = aufnahme(MU); X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * MTAKT * SR); qk = lambda m: round((m * MTAKT + MU['null'] / ZUG) * SR); mus = np.zeros((N, 2)); q = 0
for i, m in enumerate(FOLGE):
    a, b = tk(i), tk(i + 1) if i < MT - 1 else N; q = q if i and FOLGE[i - 1] == m - 1 else qk(m); mus[a:b] = mu[q:q + b - a]; q += b - a; nx = FOLGE[(i + 1) % MT]          # q = Stelle in der Aufnahme; folgen Takte aufeinander, läuft sie einfach weiter
    if nx != m + 1: mus[b - X:b] = mus[b - X:b] * np.cos(ko) + mu[qk(nx) - X:qk(nx)] * np.sin(ko)          # Schnitt genau auf der Eins, 45 ms davor überblendet
print(f"Musik „{STUECK}“: {MT} Takte, {240 / MTAKT:.3f} BPM im Film ({100 * (ZUG - 1):+.2f} %), {MU['halb']:+d} Halbtöne")
CA.clear(); ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]          # weicht der Stimme sanft um bis zu 5 dB
msh = mus - .6 * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck; mus = mus * v_hi / np.sqrt(np.mean(hoch(mus) ** 2)) * 10 ** (MU['laut'] / 20)

# ==== Mischung auf dem Ring ====
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht
SP = (500, 4000); fx = rund(lambda q: lp(q, 10500), fx); fx = np.tanh(fx / .62) * .62; u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO = sb(u), sb(m), sb(o); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = T.jung[1] + .10
SOLL = np.where(WA < EIN, 5., 11.); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .015, .04); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, EIN, EIN + .4, L - .3, L), (1, 1, 0, 0, 1))[:, None]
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
ZIEL = {'music': f'{D}/mix_maenner45_music' + (f'_{STUECK}' if STUECK != VORGABE else '') + '.flac', 'nomusic': f'{D}/mix_maenner45_nomusic.flac'}; G = 8.; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn))[:2 if STUECK == VORGABE else 1]:
    tmp = f'{TMP}/maenner45_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = ZIEL[kind]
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
    pegel = lambda x: 10 * np.log10(vq[spr].mean() / x[spr].mean()); print(f'Abstand im Sprachband, während Tom spricht: Geräusche {pegel(fq):.1f} dB, Musik {pegel(mq):.1f} dB unter der Stimme')
    b2 = lambda x: rund(lambda q: band(q, 200, 8000), x); vb, fb, mb = ((b2(x) ** 2).mean(1) for x in (vo, fxn, mus)); print('je Satz (200–8000 Hz): Stimme über Geräuschen im Mittel | lautestes 50-ms-Stück der Geräusche gegen das laute Zehntel der Stimme | knappstes Wort im Sprachband')
    ENDE = {**SATZ, 'wahl': [SATZ['wahl'][0], EIN], 'wahl, Rest': [EIN, SATZ['wahl'][1]]}
    for n, (a0, a1) in sorted(ENDE.items(), key=lambda q: q[1][0]): i = np.arange(int(a0 * SR), int(a1 * SR)) % N; j = i[vq[i] > laut * .01]; w = min((q for q in WL if a0 - .01 <= q[2] < a1), key=lambda q: q[1]); print(f'  {KL(a0):>6}–{KL(a1):<6} {n:11s} {10 * np.log10(vb[j].mean() / (fb[j].mean() + 1e-15)):5.1f} dB | {dB(breit[int(a0 * 100):int(a1 * 100)].max()):6.1f} dB | {w[0]}: {w[1]:.1f} dB')
    print('je Wort im Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:10]), '| unter 10 dB nach dem Einstieg:', sum(d < 10 and t >= EIN for _, d, t in WL), 'von', len(WL), '| stärkstes Ausweichen', round(float(g.min()), 1), 'dB')
    # 3. Verlauf
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; je Takt:', ' '.join(f'{m}:{20 * np.log10(np.sqrt(np.mean(hoch(mus)[tk(i):tk(i + 1)] ** 2)) / v_hi):.0f}' for i, m in enumerate(FOLGE)))
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % MT]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % MT] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    print('Geräusche je Sekunde (lautestes 50-ms-Stück, dB gegen das laute Zehntel der Stimme):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', ZIEL['music'], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; mo = {round(float(t)): float(m_) for t, m_ in re.findall(r't: *([\d.]+) .*?M: *(-?[\d.]+)', r) if abs(float(t) - round(float(t))) < .03}; print('fertige Datei:', ' '.join(r[r.rindex('Summary:'):].split())); print('Lautheitsverlauf je Sekunde (LUFS, 400 ms):', ' '.join(f'{k}:{v:.0f}' for k, v in mo.items()))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P_ = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P_(x[-24000:])}  |  erste 0,5 s: {P_(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/maenner45_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32)); json.dump([(z[0], z[3], z[2]) for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/maenner45_plan.json', 'w', encoding='utf-8'))
