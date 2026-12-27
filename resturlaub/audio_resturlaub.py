# Ton „Silvester will dir deinen Resturlaub klauen“ (Kalender-App): nahtlose Schleife in Stereo, genau 48,00 s (21 Takte bei 105 BPM)
#   python resturlaub/audio_resturlaub.py [-v]   → mix_resturlaub_music.flac (mit Musik) und mix_resturlaub_nomusic.flac (nur Stimme und Geräusche)
#   --musik=<name> mischt ein anderes Stück aus der Tabelle MUSIK als Hörprobe nach mix_resturlaub_music_<name>.flac (Vorgabe ist das erste Stück)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Alle Zeiten kommen beim Start aus ereignisse.json (geschrieben von ereignisse.mjs), dazu aus src/zeit.js nur die einzelnen Markerstriche und das Öffnen der Mail.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau wie in ../urlaub2027/audio_urlaub.py. Quellen: SOUNDS.md, Musikwahl: musik.md.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample, welch, firwin2, fftconvolve
from scipy.ndimage import minimum_filter1d, map_coordinates
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; SR = 48000; N = 48 * SR; L = N / SR
Q = {}
for o in ('nato', 'ohnesteuern', 'neuwahl', 'steuern_popup', 'zeichen', 'urlaub2027', 'resturlaub'): Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')})          # eigene Aufnahmen gehen vor

# ==== Zeiten ====
E = {e['was']: e for e in json.load(open(f'{D}/ereignisse.json', encoding='utf-8'))}; BENUTZT = set()
def er(was):
    """(Beginn, Dauer, Seite) eines Ereignisses; fehlt es, gibt es dafür kein Geräusch"""
    BENUTZT.add(was); e = E.get(was); print(f'Hinweis: Ereignis „{was}“ fehlt, kein Geräusch dafür') if e is None else None; return (e['t'], e['dauer'], e['x']) if e else None
T = json.loads(subprocess.run(['node', '--input-type=module', '-e', "let s='';for await(const c of process.stdin)s+=c;const m=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));console.log(JSON.stringify({...m.T,L:m.L}))"], input=open(f'{D}/src/zeit.js', encoding='utf-8').read().encode(), capture_output=True, check=True).stdout)
assert abs(T['L'] - L) < .001, 'src/zeit.js hat eine andere Länge als 48,00 s'
WORTE = [(re.sub('[.,?!:]', '', w['text']), w['a'], w['b']) for w in json.load(open(f'{D}/voice/worte.json', encoding='utf-8'))]; SATZ = json.load(open(f'{D}/voice/saetze.json', encoding='utf-8'))['satz']
def bez(x1, y1, x2, y2):
    """Bewegungskurve aus basis.js; zurück: Stelle der höchsten Geschwindigkeit (0 … 1) und der Verlauf (Zeit, Geschwindigkeit)"""
    m = np.linspace(0, 1, 2001); x, y = (3 * m * (1 - m) ** 2 * a + 3 * m * m * (1 - m) * b + m ** 3 for a, b in ((x1, x2), (y1, y2))); v = np.gradient(y, x); return float(x[np.argmax(v)]), (x, v / v.max())
EIO, EIOV = bez(.6, 0, .18, 1); EWEG, EWEGV = bez(.5, 0, .12, 1)
def fahrt(x, d, a, b):
    """wie fahrt() in teile.js: weiches Anfahren in a, Auslaufen in b Sekunden, dazwischen gleichmäßig; 0 → 1 in d Sekunden"""
    F = lambda u: u ** 3 - u ** 4 / 2; S = d - a / 2 - b / 2; x = np.clip(np.asarray(x, float), 0, d); return np.where(x < a, a * F(np.minimum(x / a, 1)), np.where(x < d - b, x - a / 2, S - b * F(np.minimum((d - x) / b, 1)))) / S
def raster(d, a, b, wo): u = np.linspace(0, d, 4001); return np.interp(wo, fahrt(u, d, a, b), u)          # Zeitpunkte, an denen eine Fahrt die Stellen „wo“ (0 … 1) erreicht
MONATE = [(i + .5) / 11 for i in range(11)]; RAD = [(i + .5) / 4 for i in range(4)]          # Monatswechsel in der Mailliste (post.js: Zeile 2 bis 13, je Monat eine Mail) und auf dem Datumsrad (tag.js: fünf Stationen)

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
vo = s(f'{D}/voice/stimme.flac').astype(float); assert len(vo) == N, 'stimme.flac ist nicht genau 48,00 s lang'; vo = vo * .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 2.
def ebnen(name, h):
    """Aufnahme ohne Pfeifen: Wo das Langzeitspektrum mehr als h dB über den Median der umgebenden Oktave ragt, wird es dorthin abgesenkt"""
    if (name, h) not in CA:
        x = s(name); f, p = welch(x.mean(1), SR, nperseg=4096); p = 10 * np.log10(p + 1e-20); b = np.array([np.median(p[(f >= v / 1.41) & (f <= v * 1.41)]) if v > 150 else w for v, w in zip(f, p)]); g = -np.maximum(0, p - b - h); g = np.minimum(g, np.minimum(np.roll(g, 1), np.roll(g, -1))); g[-1] = 0
        CA[name, h] = np.stack([fftconvolve(x[:, c], firwin2(4097, f / (SR / 2), 10 ** (g / 20)), 'same') for c in (0, 1)], 1)
    return CA[name, h]
def anschlag(x, bis=.6): e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR          # Beginn des Anschlags: erste Stelle mit 45 % des Höchstwerts (3 ms)
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens „tief“ dB lauter. sitz = Stelle neben t, an der ein Schlag sitzen muss (nur Prüfung)"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=5.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel, was, x, sitz, tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, satt=0., tief=False, p=0., vor=.02, zug=None, dicht=0., lauf=None, eben=None):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, lauf = [(Zeit, Tempo)] statt festem r (d ist dann die Länge im Film), f/h = Tief-/Hochpass, zu = [(Zeit, Pegel)], auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), satt = Obertöne der Tiefe für kleine Lautsprecher, zug = (Seite am Anfang, am Ende), dicht = Spitzen auf das so Vielfache des 50-ms-Pegels runden, eben = pfeifende Linien der Aufnahme so weit absenken, dass sie höchstens so viele dB aus ihrer Umgebung ragen"""
        q = s(name) if eben is None else ebnen(name, eben)
        if lauf: n = int(d * SR); w = a * SR + np.cumsum(np.interp(np.arange(n) / SR, *zip(*lauf))); assert w[-1] < len(q), f'{name}: Aufnahme zu kurz ({w[-1] / SR:.2f} s nötig)'; x = np.stack([map_coordinates(q[:, c].astype(float), [w], order=3) for c in (0, 1)], 1)
        else: x = q[int(max(0, a) * SR):int((a + d) * SR)].astype(float); x = x if r == 1 else resample(x, int(len(x) / r), axis=0)
        x = lp(x, f) if f else x; x = hp(x, h or (32 if tief else 60), 2)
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
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(k.n)) + '`', k.p, k.was))
        if k.sitz is not None: SITZ.append(((k.t + k.sitz) % L, k.was))
V = {'wisch': [('wisch1', .00, .08, .26), ('wisch1', .50, .57, .72), ('wisch1', 1.06, 1.13, 1.34), ('wisch1', 1.54, 1.65, 1.92)], 'zug': [('swisch1', .02, .35, .62), ('swisch1', 1.24, 1.59, 1.86), ('swisch1', 2.50, 2.80, 3.06)],
     'karte': [('flip1', 2.86, .20), ('flip3', .10, .20), ('flip1', 4.08, .20), ('flip2', 1.62, .18), ('flip4', .07, .16), ('flip1', 1.80, .20)], 'marker': [('marker1', 4.02), ('marker1', 5.72), ('marker1', 7.50), ('marker1', 9.68), ('marker1', 11.88), ('marker1', 14.12)]}; IDX = {}          # wechselt reihum: (Aufnahme, Beginn, lauteste Stelle, Ende) oder (Aufnahme, Beginn, Dauer)
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
def luft(k, sorte, spitze, db, zug=(0, 0), r=1., h=90, f=9000, **o): n, a, m, z = nimm(sorte); k.lage(n, spitze - (m - a) / r, db, a, z - a, .5 * (m - a) / r, .6 * (z - m) / r, r, zug=zug, h=h, f=f, **o)          # Luftzug, dessen lauteste Stelle auf „spitze“ sitzt (dort ist die Bewegung am schnellsten)
def tempo(d, kurve=EIOV, unten=.0, hoch=.5): return [(float(q) * d, unten + (1 - unten) * float(np.interp(q, *kurve)) ** hoch) for q in np.linspace(0, 1, 60)]          # Lautstärke folgt der Geschwindigkeit der Bewegung

# ==== 1 Einstieg: Die Zeile wird zäh zur Seite gezogen (über die Naht hinweg), schnappt auf „klauen“ ein und federt nach ====
Z, R_ = er('zeile_zieht'), er('zeile_rastet')
if Z:
    t, d, x = Z; zs = d - .12          # Bis dahin fährt die Zeile (0,40 s Anfahren, 0,55 s zäh auslaufend), die letzten 0,12 s schnellt sie in die Raste (tag.js, zug())
    u = np.linspace(0, zs, 60); v = np.gradient(fahrt(u, zs, .40, .55), u); v = v / v.max(); vh = [(a, float(.70 * b ** .5 + .42 * (a / zs) ** 2.5)) for a, b in zip(u, np.maximum(v, 0))]          # Reibung folgt der Geschwindigkeit, zum Schluss kommt Spannung dazu
    with Klang(t, 2.5, 'Die Zeile wird zur Seite gezogen, zäh und immer straffer', x, None, 0.) as k:
        k.lage('klebe3', 0., 0., 4.34, zs, .06, .02, h=170, f=13000, eben=4., zu=vh, lauf=[(0, .86), (zs * .5, 1.02), (zs, 1.28)], zug=(x, .2), satt=.5)          # Isolierband löst sich in kleinen Rucken von der Rolle, immer dichter und höher
        k.lage('klebe2', 0., -12., .10, zs, .10, .02, h=300, f=11000, zu=vh, lauf=[(0, .70), (zs, 1.05)], zug=(x, .2)); k.lage('lade1', 0., -5., .20, zs, .15, .03, h=70, f=3000, zu=vh, lauf=[(0, .42), (zs, .62)], zug=(x, .2), satt=.7)          # Klebeband von der langen Rolle, darunter eine schwere Schublade
        luft(k, 'zug', d - .045, 1., (.5, .25), 1.9, 120, 11000, satt=.4)          # der Ruck
if R_:
    t, d, x = R_
    with Klang(t, 4.5, '„klauen“: Die Zeile rastet vor dem roten Feld ein', x, 0., 5.) as k:
        k.lage('gurt1', 0., 0., .325, .24, .001, .10, .94, h=140, auf=True, vor=.004, satt=.5, dicht=3.5); k.lage('falle1', 0., -1.5, .150, .34, .002, .18, .90, h=70, auf=True, vor=.004, satt=.6, dicht=3.5)          # Gurtschloss und Türfalle
        k.lage('karton1', 0., -2., .0, .45, .002, .25, 1.05, h=45, auf=True, vor=.004, satt=.8, tief=True); k.lage('zupf2', 0., -3., .05, .40, .001, .24, .92, h=50, auf=True, vor=.004, satt=.7); k.lage('raste1', .0, -8., 1.09, .1, .001, .05, 1.0, h=3500, auf=True, vor=.002)
        k.lage('gummi1', 0., -4., .38, .16, .002, .06, .95, h=60, auf=True, vor=.006, satt=.5); k.lage('tief2', 0., 1., .15, .6, .01, .4, 1.15, tief=True, satt=.3); [k.lage('domino1', .13 + .24 * i, -15. - 5 * i, .0, .075, .001, .03, .85, h=500, f=8000, auf=True, vor=.003) for i in range(2)]          # Die fünf Kacheln federn zweimal nach

if q := er('zeile_spannt'):          # Toms Pause: Silvester zieht noch einmal an, die Zeile schnellt zurück
    t, d, x = q
    with Klang(t, -4., 'Die Zeile spannt sich noch einmal und federt zurück', x, d, 4.) as k:
        k.lage('klebe3', 0., -5., 6.60, d, .08, .02, h=170, f=11000, eben=4., zu=[(0, .15), (d * .5, .55), (d, 1.)], lauf=[(0, .80), (d, 1.12)], zug=(.2, x), satt=.5); k.lage('lade1', 0., -9., .90, d, .12, .03, h=70, f=2500, zu=[(0, .2), (d, 1.)], lauf=[(0, .45), (d, .55)], satt=.7)
        k.lage('gummi1', d, 0., .38, .16, .002, .06, .90, h=60, auf=True, vor=.006, satt=.5); k.lage('falle1', d, -5., .150, .30, .002, .16, .80, h=70, f=7000, auf=True, vor=.004, satt=.6)
for i in (1, 2):          # die Sekundenuhr springt auf 58 und 59: zwei trockene Schläge einer alten Wanduhr
    if q := er(f'uhr_tickt_{i}'):
        with Klang(q[0], -5., f'Die Uhr springt auf 23:59:5{7 + i}', q[2], 0., 4.) as k: k.lage('uhrwerk1', 0., 0., (11.33, 11.82)[i - 1], .20, .001, .10, .92, h=140, f=9000, auf=True, vor=.004, satt=.4, dicht=4.); k.lage('zupf2', 0., -7., .05, .24, .001, .16, 1.25, h=50, auf=True, vor=.004, satt=.5)

# ==== 2 „behältst“: Die Zeile gleitet zurück und legt sich hin; danach öffnet sich die Mustermail ====
if q := er('zeile_zurueck'):
    t, d, x = q
    with Klang(t, -9., 'Die Zeile gleitet zurück', x, None, 5.) as k: k.lage('schiebe1', 0., 0., 2.02, d, .06, .10, h=80, f=7000, zu=tempo(d), lauf=[(0, .72), (d, .72)], zug=(x, -.1), satt=.4); k.lage('kuvert1', 0., -4., .10, d, .06, .20, h=250, f=9000, zu=tempo(d), lauf=[(0, .55), (d, .55)], zug=(x, -.1))
    with Klang(t + d - .16, -9.5, 'und deckt das rote Feld zu', -.05, 0., 5.) as k: k.lage('dose1', 0., -2., .17, .20, .001, .12, .72, h=120, f=6000, auf=True, vor=.004, satt=.4); k.lage('zupf2', 0., 0., .05, .32, .001, .2, .95, h=45, auf=True, vor=.004, satt=.6); k.lage('karton2', 0., -3., .03, .33, .002, .2, .95, h=45, f=5000, auf=True, vor=.004, satt=.4)
t, d = T['mail'][0], T['mail'][1] - T['mail'][0]
with Klang(t, -11., 'Die Mustermail klappt auf', -.1, None, 4.) as k: k.lage('seite2', .5 * EIO * d - .05, 0., .02, .62, .06, .22, .88, h=140, f=9000, zug=(-.3, .1)); luft(k, 'wisch', EIO * d, -5., (-.2, .1), .85, f=6000)

# ==== 3 Textmarker: sechs Striche, der letzte Punkt in Rot etwas kräftiger ====
for i, n in enumerate(('marker_1', 'marker_2', 'marker_3_rot')):
    if q := er(n):
        t, d, x = q; m = T['m'][i] if abs(T['m'][i][0] - t) < .02 else (t, t + .45 * d, t + .55 * d, t + d)          # die beiden Zeilen je Punkt
        for j in (0, 1):
            a, b = m[2 * j], m[2 * j + 1]; c = nimm('marker')
            with Klang(a, (-15., -15., -12.)[i] - .5 * j, f'Markerstrich {i + 1}, Zeile {j + 1}' + (' (rot)' if i == 2 else ''), x, None, 2.) as k:
                k.lage(c[0], 0., 0., c[1], b - a, .035, .07, 1., h=300, f=9500, zu=tempo(b - a, unten=.35), zug=(-.6, .15))
                if i == 2: k.lage('marker3', 0., -3., (.04, .97)[j], b - a, .03, .07, 1., h=200, f=8000, zu=tempo(b - a, unten=.35), zug=(-.6, .15))

# ==== 4 Postfach: Mail wird Zeile, die Liste rollt zurück bis Januar ====
if q := er('mail_schrumpft'):
    t, d, x = q
    with Klang(t, -10.5, 'Die Mail schrumpft zu einer Zeile im Postfach', x, None, 5.) as k: k.lage('kuvert1', 0., 0., .06, .80, .06, .12, .80 / d, h=120, f=9000, zug=(.1, -.2), satt=.3); luft(k, 'wisch', EIO * d, -2., (.1, -.2), .9, f=6500); luft(k, 'zug', EIO * d, -7., (.1, -.1), .85, 70, 5000, satt=.4)
def rollen(q, wo, pg, was, ab, an, tick, rad=True):
    """Fahrt mit mehreren Wechseln: ein frei laufendes Mausrad, dessen Drehzahl der Bewegung folgt, dazu je Wechsel eine leise Karteikarte"""
    t, d, x = q; u = np.linspace(0, d, 60); v = np.gradient(fahrt(u, d, ab, an), u); v = v / v.max()
    with Klang(t, pg, was, x, None, 2.) as k:
        if rad: k.lage('rad1', 0., 0., .25, d, .10, .18, h=180, f=6500, eben=1., zu=[(a, .12 + .88 * b ** .7) for a, b in zip(u, v)], lauf=[(a, .75 + .40 * b) for a, b in zip(u, v)])
        for i, a in enumerate(raster(d, ab, an, wo)): c = nimm('karte'); w = float(np.interp(a, u, v)); k.lage(c[0], float(a), tick - 3. * w, c[1], c[2], .001, .07, .92 + .22 * w, h=260, f=8000, auf=True, vor=.004, p=.06 * (-1) ** i)
def halt(t, x, pg, was, r=1.):
    with Klang(t, pg, was, x, 0., 5.) as k: k.lage('raste1', 0., -1., 1.09, .12, .001, .06, .86 * r, h=700, f=9000, auf=True, vor=.003, dicht=4.); k.lage('dose2', 0., -1., .11, .13, .001, .08, .74 * r, h=150, f=7000, auf=True, vor=.004, satt=.4); k.lage('zupf2', 0., 0., .05, .32, .001, .2, r, h=45, auf=True, vor=.004, satt=.6); k.lage('platte2', 0., -4., .0, .26, .001, .14, 1.05 * r, h=90, auf=True, vor=.004)
if q := er('liste_rollt_start'): rollen(q, MONATE, -13., 'Die Liste rollt von Dezember zurück', .5, .95, -1.)
if q := er('liste_haelt'): halt(q[0], q[2], -8., '„Januar“: Die Liste steht')

# ==== 5 Beweislast: 0 Treffer, der Namenschip wandert zum Arbeitgeber ====
if q := er('null_treffer'):
    with Klang(q[0], -13., '„0 Treffer“ steht da', q[2], 0., 5.) as k: k.lage('karton2', 0., 0., .03, .30, .002, .18, .92, h=50, f=5000, auf=True, vor=.004, satt=.6); k.lage('taste1', 0., -4., .07, .16, .001, .08, .85, h=200, f=7000, auf=True, vor=.003)
G, C = er('chip_gleitet'), er('chip_rastet')
if G:
    t, d, x = G; x2 = C[2] if C else x + .3
    with Klang(t, -12.5, 'Der Namenschip gleitet zu „Arbeitgeber“', x, None, 3.) as k: k.lage('karteschub1', 0., 0., .045, d, .05, .08, h=160, f=9000, zu=tempo(d), lauf=[(0, .60), (d, .42)], zug=(x, x2)); luft(k, 'wisch', EIO * d, -4., (x, x2), 1., f=6500)
if C:
    with Klang(C[0], -5.5, 'Der Namenschip rastet ein', C[2], 0., 5.) as k: k.lage('magnet2', 0., 0., .115, .20, .001, .11, .80, h=160, f=11000, auf=True, vor=.004, satt=.4, dicht=4.); k.lage('zupf2', 0., -1., .05, .34, .001, .2, 1.05, h=45, auf=True, vor=.004, satt=.6); k.lage('platte2', 0., -3., .0, .28, .001, .15, 1.15, h=90, auf=True, vor=.004, satt=.3); k.lage('tief2', 0., -1., .15, .45, .01, .3, 1.25, tief=True, satt=.3)

# ==== 6 Urlaubskonto: Leiste geht auf, zehn Extratage schieben sich heraus ====
if q := er('konto_auf'):
    t, d, x = q
    with Klang(t, -9.5, 'Das Urlaubskonto geht auf', x, None, 5.) as k: luft(k, 'wisch', EIO * d, 0., (-.3, .2), .85, f=6500); luft(k, 'zug', EIO * d, -4., (-.3, .2), .85, 70, 5000, satt=.4); k.lage('seite1', EIO * d - .42, -4., .10, .82, .15, .30, .92, h=200, f=8000, zug=(-.3, .1))
if q := er('extra_schiebt'):
    t, d, x = q
    with Klang(t, -10., '„Weitere“: Zehn blasse Extratage schieben sich heraus', x, None, 4.) as k: k.lage('karten1', 0., 0., 6.36, d - .04, .04, .10, h=200, f=8500, zu=tempo(d - .04, unten=.3), lauf=[(0, 1.05), (d, .86)], zug=(x, .3), dicht=4.); k.lage('blatt4', 0., -3., .20, d, .10, .16, h=150, f=6500, zu=tempo(d), lauf=[(0, .8), (d, .8)], zug=(x, .3), satt=.3)
    with Klang(t + .84 * d, -12., 'und liegen an', .25, 0., 4.) as k: k.lage('kloetze1', 0., 0., .275, .20, .001, .12, .85, h=120, f=6000, auf=True, vor=.004, satt=.4); k.lage('zupf2', 0., -3., .05, .26, .001, .16, 1.1, h=50, auf=True, vor=.004, satt=.5)

# ==== 7 Foto: Der Rahmen zieht sich zu (rastender Blendenring), dann löst eine echte Kamera weich aus ====
if q := er('rahmen_zieht'):
    t, d, x = q
    with Klang(t, -15., 'Der Kamerarahmen zieht sich zusammen', x, None, 2.) as k: k.lage('blende1', 0., 0., 1.18, d, .03, .06, h=350, f=8000, zu=tempo(d, unten=.35), lauf=[(0, 1.15), (d * .4, 1.3), (d, .8)], zug=(-.3, .1)); luft(k, 'wisch', EIO * d, -2., (-.2, .1), 1., f=6000)
if q := er('foto'):
    with Klang(q[0], -3., 'Die Kamera löst aus', q[2], 0., 5.) as k: k.lage('kamera1', 0., 0., .0, .55, .001, .25, .94, h=80, f=9500, auf=True, vor=.004, satt=.4, dicht=4.); k.lage('kamera3', .125, -5., .14, .16, .003, .08, .92, h=120, f=8000, satt=.3); k.lage('karton2', 0., -6., .03, .30, .002, .18, 1., h=45, f=3000, auf=True, vor=.004, satt=.5)

# ==== 8 Urlaubs-Check: Die Karte fährt von unten herein ====
if q := er('karte_faehrt'):
    t, d, x = q
    with Klang(t, -10., 'Die Karte „Urlaubs-Check“ fährt herein', x, None, 5.) as k: k.lage('blatt6', 0., 0., 1.30, d, .10, .25, h=130, f=7500, zu=tempo(d), lauf=[(0, .70), (d, .62)], satt=.3); luft(k, 'wisch', EIO * d, -1., (0., 0.), .85, f=6000)
    with Klang(t + .82 * d, -12., 'und liegt still', x, 0., 5.) as k: k.lage('dose1', 0., -3., .17, .20, .001, .12, .70, h=120, f=5000, auf=True, vor=.004, satt=.4); k.lage('karton2', 0., 0., .03, .33, .002, .2, .95, h=45, f=4000, auf=True, vor=.004, satt=.5)

# ==== 9 Das Datumsrad läuft durch 2027 und hält auf dem 31. Dezember; dann beginnt der Zug von vorn (siehe 1) ====
if q := er('blatt_laeuft_start'):
    rollen(q, RAD, -10.5, 'Das Datumsrad klappt viermal weiter bis Ende 2027', .4, .6, 0., False)
if q := er('blatt_haelt'): halt(q[0], q[2], -8., '„wieder“: Das Rad steht auf dem 31. Dezember', 1.06)
for w in sorted(set(E) - BENUTZT): print(f'Hinweis: Für das Ereignis „{w}“ ({E[w]["t"]} s) ist kein Geräusch vorgesehen')
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): rund 0,5 s, 19 dB leiser
R = np.random.default_rng(7); n = int(.7 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .085)[:, None]; h[:int(.012 * SR)] = 0; h = band(h, 250, 6000); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-19 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Musik, taktgenau aus der Aufnahme gesetzt ====
# datei · bpm = gemessenes Tempo · null = Zeitpunkt der ersten Eins in der Aufnahme (s) · takte = Takte je Schleife (das Tempo wird dafür nötigenfalls leicht gezogen) · halb = Halbtöne nach oben · laut = Anteil über 250 Hz gegen die Stimme (dB) · folge = Takte der Aufnahme (ab 0) in der Reihenfolge des Films · zug = [(von, bis, dB)] Pegel einzelner Filmtakte
MUSIK = {
    # Nu-Disco von derselben Hand wie „Midnight Specials“. 33–36 Refrain ab dem ersten Bild · 16–19 Strophe ohne Bass ab 9,14 s („Klar ist die Warnung“) · 24–27 lockerer Bass ab 18,29 s · 37–40 Refrain ab 27,43 s genau auf „Zähl“ · 28–31 lockerer Bass ab 36,57 s, danach 32 = Atempause mit Anlauf ab 45,71 s, die in der Aufnahme ohne Schnitt in 33 führt, also genau über die Naht
    'voodoo': dict(datei="ES_It's Voodoo - Ash Nino", bpm=105., null=0., takte=21, halb=0, laut=-22., folge=[*range(33, 37), *range(16, 20), *range(24, 28), *range(37, 41), *range(28, 33)],
                   zug=[(3, 4, -1.5), (4, 8, 1.5), (11, 12, -3.), (13, 14, -2.), (15, 16, -1.5)]),          # Pegel der Takte ausgeglichen; leiser bei „er dich gewarnt hat“ und „sind“, wo Tom leise spricht und die Melodie hell ist
    # Nu-Disco mit mehr Druck. 32–35 mit Schlag · 24–27 ohne Schlag · 48–51 leichter · 40–43 mit Schlag · 52–55 leichter · 29–31 Anlauf, führt ohne Schnitt in 32
    'spark': dict(datei='ES_Spark - AGST', bpm=115., null=0., takte=23, halb=0, laut=-22.5, folge=[*range(32, 36), *range(24, 28), *range(48, 52), *range(40, 44), *range(52, 56), 29, 30, 31]),
    # das Stück aus dem Urlaubs-Video (vom Nutzer gewählt), gleiche Tonhöhe wie dort, falls es doch dasselbe sein soll
    'midnight': dict(datei='../../urlaub2027/sfx/ES_Midnight Specials - Ash Nino', bpm=105., null=0., takte=21, halb=-2, laut=-22., folge=[*range(28, 32), *range(76, 80), *range(8, 12), *range(32, 36), *range(23, 28)]),
}
VORGABE = next(iter(MUSIK)); STUECK = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--musik=')), VORGABE); MU = MUSIK.get(STUECK) or sys.exit(f'unbekanntes Stück {STUECK}, möglich: ' + ', '.join(MUSIK)); NACH = '' if STUECK == VORGABE else '_' + STUECK
FOLGE, MT = MU['folge'], MU['takte']; MTAKT = L / MT; ZUG = 240 / MU['bpm'] / MTAKT; assert len(FOLGE) == MT and abs(ZUG - 1) < .03, 'Taktfolge zu kurz oder mehr als 3 % Tempoänderung'          # MTAKT = ein Takt im Film (s), ZUG = Tempo im Film gegen die Aufnahme
def aufnahme(m):
    """Musikstück im Tempo des Films und um „halb“ Halbtöne verschoben (rubberband, Tempo und Tonhöhe unabhängig voneinander); ohne Änderung die Aufnahme selbst"""
    f = f"{D}/sfx/{m['datei']}.wav"; os.path.exists(f) or sys.exit(f'Musik fehlt: {f} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs music <ID> resturlaub/sfx)')
    if abs(ZUG - 1) < 1e-6 and not m['halb']: return s(f)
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
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = SATZ['hook'][1] + .1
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
    tmp = f'{TMP}/resturlaub_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{D}/mix_resturlaub_{kind}{NACH if kind == "music" else ""}.flac'
    if kind == 'nomusic' and NACH: os.remove(tmp); continue
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={VL}:end_sample={VL + N},asetpts=PTS-STARTPTS'
    for _ in range(8):                                      # Lautheit −14 LUFS einmessen (nur der Umlauf selbst)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH and not NACH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rund(lambda q: rms(band(q, *SP), .05)[:, None], x)[::480, 0]; a = sp(vo); ref = np.percentile(a, 90); breit = rund(lambda q: rms(band(q, 200, 8000), .05)[:, None], fxn)[::480, 0] / VREF
    fertig = {k: s(f'{D}/mix_resturlaub_{k}.flac') for k in ('music', 'nomusic')}; print('Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N, '=', round(L, 4), 's')
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(24 * SR), int(26 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz)
    fq = (sb(fxn) ** 2).mean(1); mq = (sb(mus) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; ML = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / mq[i].mean())) for w, v, i in zip(WORTE, VQ, IX)]; alle = np.concatenate(IX); spr = alle[vq[alle] > laut * .01]
    pegel = lambda x: 10 * np.log10(vq[spr].mean() / x[spr].mean()); print(f'Abstand im Sprachband, während Tom spricht: Geräusche {pegel(fq):.1f} dB, Musik {pegel(mq):.1f} dB unter der Stimme'); i = np.concatenate([IX[k] for k in np.where(WA < EIN)[0]]); i = i[vq[i] > laut * .01]; print(f'Einstieg bis {KL(EIN)} s: Geräusche {10 * np.log10(vq[i].mean() / fq[i].mean()):.1f} dB unter der Stimme')
    print('je Wort im Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:10]), '| unter 10 dB:', sum(d < 10 for _, d, t in WL), 'von', len(WL), '| stärkstes Ausweichen', round(float(g.min()), 1), 'dB')
    print('  Musik, knappste Wörter:', ', '.join(f'{w} {d:.1f}' for w, d in sorted(ML, key=lambda q: q[1])[:8]))
    # 3. Verlauf
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; je Takt:', ' '.join(f'{m}:{20 * np.log10(np.sqrt(np.mean(hoch(mus)[tk(i):tk(i + 1)] ** 2)) / v_hi):.0f}' for i, m in enumerate(FOLGE)))
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % MT]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % MT] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    print('Geräusche je Sekunde (lautestes 50-ms-Stück, dB gegen das laute Zehntel der Stimme):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    for k in fertig: r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{D}/mix_resturlaub_{k}.flac', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; print(f'fertige Datei {k}:', ' '.join(r[r.rindex('Summary:'):].split())); mo = {round(float(t)): float(m_) for t, m_ in re.findall(r't: *([\d.]+) .*?M: *(-?[\d.]+)', r) if abs(float(t) - round(float(t))) < .03}; print('  Lautheitsverlauf je Sekunde (LUFS, 400 ms):', ' '.join(f'{k}:{v:.0f}' for k, v in mo.items()))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |'.replace('.0 |', ',0 |').replace('.5 |', ',5 |') for z in sorted(PLAN, key=lambda z: z[0])]; f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    if (z := next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--spuren=')), None)): np.savez(z, vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32)); json.dump([(z_[0], z_[3], z_[2]) for z_ in sorted(PLAN, key=lambda z: z[0])], open(z[:-4] + '_plan.json', 'w', encoding='utf-8'))
