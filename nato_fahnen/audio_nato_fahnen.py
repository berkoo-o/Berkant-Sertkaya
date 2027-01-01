# Ton „Was wäre, wenn Deutschland aus der NATO austritt?“, Film 1 „32 Fahnen im Morgenlicht“: nahtlose Schleife in Stereo (29 Takte bei 110 BPM = 63,2727 s)
#   python audio_nato_fahnen.py [-v]   → mix_nato_fahnen_music.flac (mit Musik) und mix_nato_fahnen_nomusic.flac (nur Stimme und Geräusche)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
#   --musik=king mischt das Ersatzstück als Hörprobe nach mix_nato_fahnen_music_king.flac (Vorgabe ist das erste Stück der Tabelle MUSIK)
# Alle Zeiten kommen beim Start aus src/zeit.js (T) und ../nato/src/zeit.js (L, S). Verschiebt sich dort etwas, wandert der Ton mit; nur die Musik steht fest.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau wie in ../maenner45/audio_maenner45.py. Quellen: SOUNDS.md und ../nato/musik.md.
# Wunsch des Nutzers: Geräusche nicht allzu laut. Im Einstieg rund 9 dB unter der Stimme, danach je Satz mindestens 14 dB. „Dafür“ und „Dagegen“, „Drinbleiben“ und „Rausgehen“ klingen genau gleich.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); NA = f'{W}/nato'; TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv
Q = {}
for o in ('zugewandert', 'ohnesteuern', 'steuern_popup', 'zeichen', 'urlaub2027', 'maenner45', 'neuwahl', 'nato'): Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')})          # die Aufnahmen für diesen Film gehen vor

# ==== Zeiten ====
_js = lambda f: re.sub(r"^export \{L, S\} from .*$", '', open(f, encoding='utf-8').read(), flags=re.M)
_z = json.loads(subprocess.run(['node', '--input-type=module', '-e', "let s='';for await(const c of process.stdin)s+=c;const m=await import('data:text/javascript;base64,'+Buffer.from(s).toString('base64'));console.log(JSON.stringify({T:m.T,L:m.L,S:m.S}))"], input=(_js(f'{NA}/src/zeit.js') + '\n' + _js(f'{D}/src/zeit.js')).encode(), capture_output=True, check=True).stdout)
class Zeiten(dict): __getattr__ = dict.__getitem__
T, SATZ = Zeiten(_z['T']), {k: v for k, v in _z['S'].items() if k != 'ohneusa'}; JAHR = {int(j): z for j, z in T.jahre}; WORTE = [(re.sub('[.,?!:]', '', w['text']), w['a'], w['b']) for w in json.load(open(f'{NA}/voice/worte.json', encoding='utf-8'))]
TAKT = 240 / 110; SR = 48000; N = round(_z['L'] * SR); L = N / SR; TAKTE = round(L / TAKT); assert abs(TAKTE * TAKT - L) < .001, 'die Länge ist kein ganzer Takt'
dauer = lambda w: w[1] - w[0]
# Geschwindigkeit der Bewegungen über ihre Dauer (0 … 1 → 0 … 1): weich = 3x²−2x³, sanft = die Mischung aus kern.js für Licht und Kamera, mast = Anfahren, gleichmäßig, Abbremsen wie hoch() in tuch.js
weich = lambda u: 4 * u * (1 - u)
sanft = lambda u: (3 * u * (1 - u) + 15 * u * u * (1 - u) ** 2) / (.75 + 15 / 16)
mast = lambda d, a, b: lambda u: min(1., u * d / a, (1 - u) * d / b)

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
vo = s(f'{NA}/voice/stimme.flac').astype(float); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = vo * .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 2.; DANACH = 1.5          # Stellschraube: So viele dB lauter (+) oder leiser (−) werden alle Geräusche nach dem Einstieg
def anschlag(x, bis=.6): e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR          # Beginn des Anschlags: erste Stelle mit 45 % des Höchstwerts (3 ms)
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens „tief“ dB lauter. sitz = Stellen neben t, an denen ein Schlag sitzen muss (nur Prüfung)"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=3., nach=5.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel + (DANACH if t > SATZ['frage'][1] else 0.), was, x, sitz if sitz is None or isinstance(sitz, list) else [sitz], tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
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
    def lauf(k, name, db, a, d, form, kraft=.6, **o): k.lage(name, 0., db, a, d * o.get('r', 1.), .03, .06, zu=[(u * d, form(u) ** kraft) for u in np.linspace(0, 1, 60)], **o)          # Reiben oder Rollen, das so laut ist, wie die Bewegung schnell ist
    def __exit__(k, *a):
        if a[0] or not k.n: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]; g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - VOR + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(k.n)) + '`', k.p, k.was)); SITZ.extend(((k.t + q) % L, k.was) for q in k.sitz or [])

# ==== Wiederkehrende Klänge ====
def schlag(t, was, a=.28, d=.45, db=-12., x=0., r=1., name='flagge6', sitz=None):          # die Flagge schlägt um: schweres Tuch
    with Klang(t, db, was, x, sitz, 3.) as k: k.lage(name, 0., 0., a, d, .03, .22, r, h=80, f=7000, auf=True, vor=.10)
def leine(t, was, db=-15., x=0., r=1., a=6.51, d=.42, sitz=0.):          # Karabiner und Leine schlagen leicht an den Mast
    with Klang(t, db, was, x, sitz, 0.) as k: k.lage('mastseil1', 0., 0., a, d, .002, .25, r, h=350, f=7500, auf=True, vor=.004)
def licht(t, was, db=-14., x=0., r=1., n=0, ton=None):          # weicher Schalter mit Körper, auf Wunsch mit einem leisen Glaston (gestimmt auf die Musik)
    with Klang(t, db, was, x, 0., 2.) as k:
        k.lage('lampe1', 0., 0., (3.80, 4.51, 5.51, 6.87, 8.16)[n] - .03, .42, .002, .25, r, h=110, f=6000, auf=True, vor=.004)
        for q, (f0, l) in enumerate(ton or ()): k.lage('glas1', .012 * q, l, 1.19, .95, .003, .75, f0 / 1024.8, h=400, f=5000, auf=True, vor=.004)
def leuchten(w, was, db=-22., zug=(0, 0), f0=784., nach=.7):          # Licht breitet sich aus: angeriebenes Glas schwillt mit der Bewegung an und verklingt
    d = dauer(w)
    with Klang(w[0], db, was, 0., None, 0.) as k: [k.lage('glas3', 0., l, a, (d + nach) * f / 900., .10, .4, f / 900., h=200, f=3500, zug=zug, zu=[(0, .05), (.35 * d, .55), (.75 * d, 1.), (d, .85), (d + nach, 0.)]) for f, l, a in ((f0, -3., .25), (f0 / 2, 0., .85))]
def tafel(w, was, x=0., db=-14.):          # Messingtafel steigt aus dem Stein und rastet weich ein
    d = dauer(w)
    with Klang(w[0], db - 1., was + ' (steigt)', x, None, 3.) as k: k.lauf('stein7', 0., .5, d, weich, h=70, f=2200); k.lauf('schiene1', -5., 2.95, d, weich, r=.85, h=200, f=5000)
    with Klang(w[1] - .02, db + 1., was + ' (steht)', x, 0., 3.) as k: k.lage('metallauf1', 0., 0., .03, .34, .002, .24, .80, h=80, f=4200, auf=True, vor=.004, dicht=4.); k.lage('dumpf1', 0., 0., 1.68, .40, .004, .25, 1., tief=True, auf=True, vor=.01, satt=.4)
def tafelweg(w, was, x=0., db=-18.):
    with Klang(w[0], db, was, x, None, 3.) as k: k.lauf('stein7', 0., 1.4, dauer(w), weich, h=70, f=1800); k.lage('dumpf1', dauer(w) - .02, -3., 3.08, .35, .004, .22, .9, tief=True, auf=True, vor=.01, satt=.3)
def vorbei(t, was, db=-15., zug=(-.5, .5), n=0, r=.9):          # Flaggen streichen dicht an der Kamera vorbei
    na, a, m, z = (('stoff8', .02, .52, 1.15), ('stoff8', 1.95, 2.42, 3.10), ('stoff9', 1.98, 2.55, 3.25), ('stoff9', .82, 1.20, 1.70))[n]
    with Klang(t, db, was, 0., None, 2.) as k: k.lage(na, -(m - a) / r, 0., a, z - a, .25, .3, r, h=90, f=6500, zug=zug)

# ==== 1 Einstieg: Die Leine löst sich, die deutsche Flagge gleitet am Mast hinunter; schweres Tuch schlägt dort um, wo es im Bild am schnellsten ausschlägt ====
d = dauer(T.flaggeHinab); ab = mast(d, .30, .55)
with Klang(T.flaggeHinab[0] - .02, -4.5, 'Einstieg: Der Karabiner löst sich und schlägt an den Mast', -.25, 0., 3.) as k: k.lage('karabiner1', 0., -6., .72, .20, .001, .10, .75, h=200, f=5000, auf=True, vor=.003, dicht=2.2); k.lage('mastseil1', .012, 0., 9.81, .75, .002, .45, 1., h=220, f=6500, auf=True, vor=.004, dicht=3.); k.lage('mastton1', .012, -6., 2.31, 1.0, .002, .8, 1046.5 / 1071.5, h=300, f=4000, auf=True, vor=.004); k.lage('dumpf1', .012, -2., 1.68, .45, .004, .3, 1., tief=True, auf=True, vor=.01, satt=.4)
with Klang(T.flaggeHinab[0], -7., 'Die Leine läuft durch die Rolle, die Flagge gleitet hinab', 0., None, 3.) as k: k.lauf('segelseil3', 0., 5.25, d, ab, h=330, f=6500, zug=(-.2, .1)); k.lauf('rolle2', -4., 7.75, min(d, 2.15), ab, h=200, f=5000, zug=(-.3, -.1))
with Klang(T.flaggeHinab[0] + .27, -2.5, 'Das schwere Tuch schlägt um', .3, 0., 4.) as k: k.lage('decke1', 0., 0., .70, .60, .05, .35, .92, h=60, f=6500, auf=True, vor=.09, satt=.3); k.lage('flagge6', .02, -3., .30, .34, .03, .2, .95, h=90, f=7000, auf=True, vor=.08)
schlag(.64, 'Die Flagge flattert im Sinken', .52, .40, -7., .35, .95); schlag(1.27, 'Die Flagge schlägt noch einmal um', 1.36, .50, -4., .3, .92, sitz=0.); schlag(1.82, 'Die Flagge schwingt aus', 2.22, .40, -7.5, .25, .9)
leine(T.flaggeHinab[1] - .03, 'Die Flagge kommt unten an, die Leine schlägt noch einmal an', -10., -.1, .92, 5.79, .40)
def luft(t, was, db, zug, n=0, r=.7):          # weicher Luftzug an der schnellsten Stelle einer Kamerafahrt
    a, m, z = ((.02, .35, .62), (1.24, 1.59, 1.86))[n]
    with Klang(t, db, was, 0., None, 3.) as k: k.lage('swisch1', -(m - a) / r, 0., a, z - a, .2, .2, r, h=70, f=3000, zug=zug, satt=.3)
vorbei(3.52, 'Die Kamera fährt dicht an die Flagge heran', -14., (.2, .7), 0, .85)

# ==== 2 Das Schreiben hebt ab, fliegt nach Washington und landet auf dem Stein ====
b0, b1 = T.brief
with Klang(b0, -15., 'Das Schreiben löst sich vom Sockel', 0., None, 0.) as k: k.lage('kuvert2', 0., 0., 1.16, .32, .02, .12, .95, h=200, f=8000)
with Klang(b0 + .35, -18., 'Das Schreiben fliegt', 0., None, 0.) as k: d = b1 - b0 - .35; k.lage('papierluft', .5 * d - .5, 0., 4.33, .55, .18, .25, .55, h=140, f=5500, zug=(-.3, .3)); k.lage('kuvert3', 0., -3., 2.2, d, .3, .4, 1., h=250, f=4500, zug=(-.3, .2), zu=[(u * d, sanft(u) ** .7) for u in np.linspace(0, 1, 30)])
with Klang(T.briefLandet, -11., 'Das Schreiben landet in Washington', .05, 0., 3.) as k: k.lage('umschlag2', 0., 0., 2.33, .45, .003, .25, .92, h=90, f=8000, auf=True, vor=.004); k.lage('dumpf1', 0., -4., 1.68, .30, .004, .2, 1.15, tief=True, auf=True, vor=.01, satt=.4)

vorbei(sum(T.kamera[2]) / 2 + .12, 'Schwenk vom Reichstagsgebäude zu den Flaggen', -18., (.4, 0.), 1, .8)

# ==== 3 Beitritte im Zeitraffer: Nur vier Ankünfte bekommen einen Klang, der Rest ist ein gemeinsames leises Flattern ====
an = lambda j: JAHR[j] - T.hissenVor + T.hissen * .90; d = an(2024) - JAHR[1952] + T.hissenVor + .5
with Klang(JAHR[1952] - T.hissenVor, -19., 'Zwanzig Flaggen gehen hoch', 0., None, 0.) as k: k.lage('flagge1', 0., 0., 7.4, d, .4, .5, 1., h=160, f=6000, zug=(-.4, .4), zu=[(0, .4), (.5 * d, 1.), (.8 * d, .9), (d, .2)])
schlag(JAHR[1955] - T.hissenVor + .42, '1955: Die deutsche Flagge entrollt sich', 1.36, .45, -14., .1, 1.)
for j, x, r in ((1955, .0, 1.), (1999, .5, 1.09), (2004, -.5, .94), (2024, .5, 1.04)): leine(an(j), f'{j}: {dict([(1955, "Die deutsche Flagge ist"), (1999, "Drei Flaggen sind"), (2004, "Sieben Flaggen sind"), (2024, "Die letzte Flagge ist")])[j]} oben', -14.5, x, r, (5.79, 6.51)[j in (1999, 2024)], .40)

vorbei(sum(T.kamera[3]) / 2 - .02, 'Die Kamera zieht seitlich an den Flaggen entlang', -17., (-.5, .3), 3, .75)

# ==== 4 Sonnenuhr: Der Schatten läuft über zwölf Marken, zu hören ist nur jede dritte ====
u0, d = T.sonnenuhr[0], dauer(T.sonnenuhr); wo = lambda p: float(np.interp(p, *(lambda u: (u * u * (3 - 2 * u), u))(np.linspace(0, 1, 2001))))          # smoothstep rückwärts
for m, a in ((3, .435), (6, 1.27), (9, 2.15), (12, .435)):
    with Klang(u0 + d * min(.985, wo(m / 12)), -12.5 if m == 12 else -16.5, f'Der Schatten erreicht Marke {m}', (0, .4, 0, -.4, 0)[m // 3], 0., 2.) as k: k.lage('uhrwerk1', 0., 0., a, .15 if m < 12 else .30, .003, .08 if m < 12 else .18, .80, h=130, f=3800, auf=True, vor=.004, dicht=4.)

# ==== 5 Artikel 5: Das Band leuchtet auf, am deutschen Mast geht es aus, dann einer und alle ====
licht(T.natoBand[0] + .02, 'Das Lichtband der NATO geht an', -15., 0., .95, 0); leuchten(T.natoBand, 'Das Licht läuft über alle Masten', -23., (0, 0), 784.)
licht(T.natoWeg[0] + .08, 'Am deutschen Mast geht das Licht aus („weg“)', -12., 0., .72, 4)
licht(T.aufEinen, 'Ein Mast leuchtet auf („auf einen“)', -13., .35, 1.05, 1, [(1046.5, -9.)])
d = dauer(T.aufAlle); leuchten(T.aufAlle, 'Das Licht läuft zu allen Masten („auf alle“)', -21., (.3, -.3), 1046.5, .5)
for i, (q, x) in enumerate(((.30, .4), (.55, -.3), (.90, .5))): licht(T.aufAlle[0] + q * d, 'Masten leuchten der Reihe nach auf', -16., x, (1., .94, 1.06)[i], i)
licht(T.natoAus[0] + .12, 'Das Lichtband geht aus', -15., 0., .75, 3)

# ==== 6 EU: Der Europamast fährt hoch, die Europaflagge entrollt sich, blaues Licht läuft über den Platz ====
with Klang(T.euMast[0], -14.5, 'Der Europamast fährt aus dem Boden', .3, None, 2.) as k: d = dauer(T.euMast); k.lauf('schiene1', 0., 2.95, d, sanft, h=130, f=5500, r=.9); k.lauf('stein7', -5., .5, d, sanft, h=80, f=1500)
with Klang(T.euMast[1] - .05, -14., 'Der Europamast steht', .3, 0., 2.) as k: k.lage('metallauf1', 0., 0., .03, .40, .002, .28, .9, h=90, f=4500, auf=True, vor=.004, dicht=4.)
schlag(T.euFlagge[0] + .45, 'Die Europaflagge entrollt sich', .70, .60, -13., .35, 1.05, 'decke1')
leuchten(T.euBand, 'Das blaue Band läuft über den Platz', -22., (0, 0), 784.)
vorbei(sum(T.kamera[6]) / 2, 'Fahrt an den Flaggen entlang zur US-Flagge', -17., (.5, -.4), 2, .8)

# ==== 7 US-Stützpunkte: Der Mast leuchtet, die Vertragstafel steigt auf, zwei Fristen laufen ====
licht(29.37, 'Der US-Mast leuchtet auf („nicht automatisch weg“)', -14.5, -.05, 1., 1); tafel(T.schildHoch[:2], 'Tafel „Eigener Vertrag“', 0., -14.); vorbei(sum(T.kamera[8]) / 2, 'Die Kamera senkt sich, Flaggen ziehen vorbei', -16., (-.3, .4), 1, .9)
licht(T.vertragsschild, 'Die Vertragstafel leuchtet auf', -16.5, 0., 1.05, 0)
for w, f0, x, was in ((T.fristNato, 1046.5, .3, 'Die Frist der NATO ist abgelaufen: ein Jahr'), (T.fristUS, 784., .3, 'Die Frist der Stützpunkte ist abgelaufen: zwei Jahre')): licht(w[1], was, -14.5, x, 1.1, 0, [(f0, -2.)])
tafelweg(T.schildHoch[2:], 'Die Vertragstafel sinkt zurück')

# ==== 8 Zehn Münzen, dann die Fahrt zu den 1.700 ====
AM = (.445, .90, 1.23, 1.49, 1.73, 1.94, 2.15, 2.87, .90, 1.23)          # zehn verschiedene Stellen aus zwei Aufnahmen, die Tonhöhe steigt mit dem Stapel ein wenig
for i, t in enumerate(T.muenzen):
    with Klang(t, -10.5 if i == 9 else -13.5 + .15 * i, f'Münze {i + 1} setzt auf', 0., 0., 2.) as k:
        k.lage('euro2', 0., 0., AM[i] - .02, .17 if i < 9 else .16, .001, .07, .80 + .012 * i, h=180, f=8500, auf=True, vor=.003, dicht=3.5); k.lage('muenzstapel', .002, -5., (1.88, 2.36, 2.83, 3.27)[i % 4], .16, .001, .08, .85 + .01 * i, h=250, f=7000, auf=True, vor=.003, dicht=4.)
        if i in (0, 9): k.lage('euro1' if i == 0 else 'muenzpapier', 0., -3., .03 if i == 0 else 0., .12, .002, .06, .85, h=90, f=5000, auf=True, vor=.003)

luft(sum(T.kamera[10]) / 2 - .02, 'Die Kamera fährt an den Stapeln zurück, 1.700 Münzen kommen ins Bild', -17., (.5, .1)); luft(sum(T.kamera[11]) / 2 - .10, 'Die Kamera fährt zum Schreiben', -19., (0., -.3), 1)

# ==== 9 Zurück nur mit 31-mal Ja: 30 Lampen als Welle (nur jede sechste klickt), die letzte auf „Ja“ ====
la = T.lampen; leuchten([la[0], la[29]], 'Dreißig Lampen gehen an, einmal um den Platz', -22., (.4, -.4), 784., .5); vorbei(sum(T.kamera[12]) / 2 - .05, 'Die Kamera steigt auf, Flaggen ziehen vorbei', -17., (-.4, .4), 1, .85)
for i, (q, x) in enumerate(((0, .40), (6, .45), (12, .30), (18, -.15), (24, -.35), (29, -.45))): licht(la[q], f'Lampe {q + 1} von 31', -19. + .8 * i, x, .92 + .03 * i, i % 3)
licht(la[30], 'Die 31. Lampe geht an („Ja“)', -9.5, -.3, 1., 4, [(1046.5, -5.), (1568., -10.)])
licht(T.lampenAus[0] + .10, 'Die Lampen gehen aus', -17., 0., .75, 3)

# ==== 10 Dafür und Dagegen, Drinbleiben und Rausgehen: jeweils dieselben Aufnahmen, dieselben Pegel, nur gespiegelt ====
for w, t, was in ((T.tafelDafuer, T.dafuer, 'Dafür'), (T.tafelDagegen, T.dagegen, 'Dagegen')): tafel(w[:2], f'Tafel „{was}“', 0., -14.); licht(t + .05, f'„{was}“ leuchtet auf', -14.5, 0., 1., 1, [(784., -9.)]); tafelweg(w[2:], f'Tafel „{was}“ sinkt zurück')
for w, was, zug in ((T.freier, 'Dafür: Drei Lichtlinien laufen in offene Richtungen („freier“)', (.1, -.4)), (T.schutz, 'Dagegen: Das Licht der 31 schließt sich am deutschen Mast vorbei („Schutz“)', (-.4, .1))): leuchten(w, was, -22., zug, 784., .5)
tafel(T.tafelnWahl[:2], 'Tafeln „Drinbleiben“ und „Rausgehen“', 0., -14.); tafelweg(T.tafelnWahl[2:], 'Beide Tafeln sinken zurück')
for t, x, was in ((T.drinbleiben, -.5, 'Drinbleiben'), (T.rausgehen, .5, 'Rausgehen')): licht(t + .05, f'„{was}“ leuchtet auf', -12.5, x, 1., 1, [(784., -9.)])

# ==== 11 Die Flagge steigt wieder, oben beginnt der Film von vorn ====
vorbei(sum(T.kamera[16]) / 2, 'Die Kamera steigt am Mast hoch, dicht an der Flagge vorbei', -14.5, (-.6, -.1), 0, .85)
d = dauer(T.flaggeHinauf)
with Klang(T.flaggeHinauf[0], -13.5, 'Die Leine läuft, die deutsche Flagge steigt', 0., None, 3.) as k: k.lauf('segelseil3', 0., 5.05, d, mast(d, .35, .55), h=330, f=6500, zug=(-.2, .05)); k.lauf('rolle2', -5., 7.72, min(d, 2.2), mast(d, .35, .55), h=200, f=5000, zug=(-.3, -.1))
schlag(L - 1.10, 'Die Flagge kommt ins Bild und schlägt um', 1.36, .50, -11., .35, .95); schlag(L - .45, 'Die Flagge fängt oben den Wind', .28, .40, -9.5, .3, .95)

# ==== Raumton: Wind auf dem weiten Platz und fernes Flaggentuch, kaum hörbar; nur wo die Kamera fährt, schwillt er etwas an ====
def bett(name, a, stuecke, db, h, f, ueb=1.5):
    """Aufnahme nahtlos auf den Ring legen: „stuecke“ Abschnitte mit gleich lauter Überblendung"""
    y = np.zeros((N, 2)); n = N // stuecke; v = int(ueb * SR); q = hp(lp(s(name).astype(float), f), h)
    for i in range(stuecke): m = n + (N - n * stuecke if i == stuecke - 1 else 0); j = int((a + i * 1.7 * (stuecke > 1)) * SR); x = q[j:j + m + v].copy(); assert len(x) == m + v, 'Aufnahme zu kurz'; r = np.linspace(0, np.pi / 2, v)[:, None]; x[:v] *= np.sin(r); x[-v:] *= np.cos(r); ring(y, x, i * n / SR)
    return y * VREF * 10 ** (db / 20) / np.sqrt((band(y, 200, 14000) ** 2).mean())
tb = np.arange(0, N, 480) / SR; auf_ring = lambda g: np.interp(np.arange(N), np.arange(len(tb) + 1) * 480, np.r_[g, g[0]])[:, None]
boe = np.zeros(len(tb)); STARK = (5, 9, 7, 6, 5, 4, 8, 4, 7, 8, 8, 6, 9, 7, 7, 7, 7, 3)          # so viele dB schwillt der Wind in jeder Kamerafahrt an (T.kamera), bei Dafür und Dagegen gleich
for w, g in zip(T.kamera, STARK): u = np.clip((tb - w[0]) / dauer(w), 0, 1); boe += g * np.array([sanft(x) for x in u]) ** .7
nah = lambda P: np.interp(tb, *zip(*P))
flaggen = nah([(0, 0), (3.2, 0), (4.6, -5), (6.4, -8), (7.4, -22), (9.6, -22), (10.5, -2), (30.4, -1), (31.4, -12), (34.8, -14), (35.8, -30), (43.0, -30), (44.0, -14), (45.4, -12), (46.4, 0), (L, 0)]); klein = nah([(0, 0), (34.6, 0), (35.8, -8), (42.9, -8), (44., -3), (45.4, -2), (46.4, 0), (L, 0)])          # im Bild sind Flaggen oder nicht; bei den Münzen ist die Kamera ganz nah und der Platz fern
fx += bett('feldwind1', 2., 1, -37., 110, 3500) * 10 ** (auf_ring(boe + klein) / 20) + bett('flagge5', 1., 3, -38., 260, 5000) * 10 ** (auf_ring(boe * .4 + flaggen) / 20)
PLAN.append((0., '`feldwind1` `flagge5`', -37., 'Raumton über den ganzen Film: Wind und fernes Flaggentuch, in Kamerafahrten bis zu 9 dB lauter'))
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): offener Platz, kurz und 21 dB leiser
R = np.random.default_rng(7); n = int(.7 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .10)[:, None]; h[:int(.022 * SR)] = 0; h = band(h, 250, 4500); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-21 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Musik: fertige, in sich nahtlose Schleife ab t = 0 ====
# schleife = Datei in ../nato/sfx/ · laut = Anteil über 250 Hz gegen die Stimme (dB) · atem = [(Zeit, dB)] hebt die Stelle an, an der das Zupfmuster aussetzt · der Rest dient nur dazu, die Schleife neu zu schneiden, falls sie fehlt: Aufnahme, Tempo, erste Eins (s), Takte je Schleife, Taktfolge, Anhebung je Takt (dB)
MUSIK = {
    # F-Dur-Lage mit G als gemeinsamem Ton, darin liegen alle Glastöne (G und C). Ab 18,08 s („Dann fiele Artikel fünf weg“) läuft alle 9,04 s F–Am–C–G: 27,12 „Und die US-Stützpunkte?“ · 36,16 die Münzen · 45,19 „Zurück ginge es nur …“ · 54,23
    'giza': dict(schleife='schleife_fahnen', laut=-22.5, atem=[(14.3, 0), (14.9, 3), (16.6, 3), (17.6, 0)], datei='ES_Giza - Ebb & Flod', bpm=106., null=0., takte=28, folge=[*range(16, 36), *range(28, 36)], heben={16: 2, 17: 2, 18: 2, 19: 2, 20: 2, 21: 2, 22: 2.5}),
    'king': dict(schleife='schleife_fahnen_ersatz', laut=-21.5, datei="ES_King of Forest Green - Isobel O'Connor", bpm=106., null=.02, takte=28, folge=[*range(28, 40), *range(32, 40), *range(32, 40)], heben={}),
}
VORGABE = next(iter(MUSIK)); STUECK = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--musik=')), VORGABE); MU = MUSIK.get(STUECK) or sys.exit(f'unbekanntes Stück {STUECK}, möglich: ' + ', '.join(MUSIK))
MT = MU['takte']; tk = lambda i: round(i * L / MT * SR)
def schneiden(m):
    """Schleife aus der Aufnahme: im Tempo des Films (rubberband), Schnitte genau auf der Eins, 45 ms davor überblendet"""
    z = 240 / m['bpm'] / (L / MT); f = f"{NA}/sfx/{m['datei']}.wav"; os.path.exists(f) or sys.exit(f'Musik fehlt: {f} (Nummer in nato/musik.md, laden mit node kit/epidemic.mjs music <ID> nato/sfx)'); F = m['folge']
    mu = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-t', f"{(max(F) + 3) * 240 / m['bpm']:.3f}", '-i', f, '-af', f'aresample={SR},rubberband=tempo={z:.8f}:pitch=1:pitchq=quality:channels=together', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; qk = lambda t: round((t * L / MT + m['null'] / z) * SR); y = np.zeros((N, 2)); q = 0
    for i, t in enumerate(F):
        a, b = tk(i), tk(i + 1) if i < MT - 1 else N; q = q if i and F[i - 1] == t - 1 else qk(t); y[a:b] = mu[q:q + b - a]; q += b - a; nx = F[(i + 1) % MT]
        if nx != t + 1: y[b - X:b] = y[b - X:b] * np.cos(ko) + mu[qk(nx) - X:qk(nx)] * np.sin(ko)
    h = np.interp((np.arange(N) / SR / (L / MT)) % MT, np.arange(MT) + .5, [m['heben'].get(t, 0) if i < 8 else 0 for i, t in enumerate(F)], period=MT); return y * 10 ** (h[:, None] / 20)
SF = f"{NA}/sfx/{MU['schleife']}.48k.wav"; mus = (s(SF) if os.path.exists(SF) else schneiden(MU)).astype(float); assert len(mus) == N, 'Musikschleife hat die falsche Länge'; print(f'Musik „{STUECK}“: {MT} Takte, {240 * MT / L:.3f} BPM im Film')
CA.clear(); ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]          # weicht der Stimme sanft um bis zu 5 dB
mus = mus * 10 ** (np.interp(np.arange(N) / SR, *zip(*MU['atem']))[:, None] / 20) if 'atem' in MU else mus; msh = mus - .6 * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck; mus = mus * v_hi / np.sqrt(np.mean(hoch(mus) ** 2)) * 10 ** (MU['laut'] / 20)

# ==== Mischung auf dem Ring ====
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg am wenigsten
SP = (500, 4000); fx = rund(lambda q: lp(q, 10500), fx); fx = np.tanh(fx / .62) * .62; u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO = sb(u), sb(m), sb(o); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = SATZ['frage'][1] + .02
SOLL = np.where(WA < EIN, 6.6, 12.5); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .015, .04); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, EIN, EIN + .4, L - .3, L), (1, 1, 0, 0, 1))[:, None]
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
    g = kurve(); q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; ku, km, ko_ = q(.55 - .25 * an[:, 0]), q(1.), q(.70 - .40 * an[:, 0]); z = SU * ku + SM * km + SO * ko_; zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -26, 0)
fxn = u * ku + m * km + o * ko_; del u, m, o, z, zq, ku, km, ko_, SU, SM, SO
ZIEL = {'music': f'{D}/mix_nato_fahnen_music' + (f'_{STUECK}' if STUECK != VORGABE else '') + '.flac', 'nomusic': f'{D}/mix_nato_fahnen_nomusic.flac'}; G = 8.; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn))[:2 if STUECK == VORGABE else 1]:
    tmp = f'{TMP}/nato_fahnen_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = ZIEL[kind]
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
    fq = (sb(fxn) ** 2).mean(1); mq = (sb(mus) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; WM = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / (fq[i] + mq[i]).mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; alle = np.concatenate(IX); spr = alle[vq[alle] > laut * .01]
    pegel = lambda x: 10 * np.log10(vq[spr].mean() / x[spr].mean()); print(f'Abstand im Sprachband, während Tom spricht: Geräusche {pegel(fq):.1f} dB, Musik {pegel(mq):.1f} dB unter der Stimme')
    b2 = lambda x: rund(lambda q: band(q, 200, 8000), x); vb, fb, mb = ((b2(x) ** 2).mean(1) for x in (vo, fxn, mus)); print('je Satz (200–8000 Hz): Stimme über Geräuschen im Mittel | lautestes 50-ms-Stück der Geräusche gegen das laute Zehntel der Stimme | knappstes Wort im Sprachband'); SA = {}
    for n, (a0, a1) in sorted(SATZ.items(), key=lambda q: q[1][0]): i = np.arange(int(a0 * SR), int(a1 * SR)) % N; j = i[vq[i] > laut * .01]; w = min((q for q in WL if a0 - .01 <= q[2] < a1), key=lambda q: q[1]); SA[n] = 10 * np.log10(vb[j].mean() / (fb[j].mean() + 1e-15)); print(f'  {KL(a0):>6}–{KL(a1):<6} {n:11s} {SA[n]:5.1f} dB | {dB(breit[int(a0 * 100):int(a1 * 100)].max()):6.1f} dB | {w[0]}: {w[1]:.1f} dB')
    print(f'Einstieg {SA["frage"]:.1f} dB, danach knappster Satz {min(v for k, v in SA.items() if k != "frage"):.1f} dB; Dafür {SA["dafuer"]:.1f} dB, Dagegen {SA["dagegen"]:.1f} dB')
    print('je Wort im Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:10]), '| unter 14 dB nach dem Einstieg:', sum(d < 14 and t >= EIN for _, d, t in WL), 'von', len(WL), '| stärkstes Ausweichen', round(float(g.min()), 1), 'dB')
    print('Musik und Geräusche zusammen, knappste Wörter nach dem Einstieg:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WM if q[2] >= EIN), key=lambda q: q[1])[:8]))
    # 3. Verlauf
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; je Takt:', ' '.join(f'{20 * np.log10(np.sqrt(np.mean(hoch(mus)[tk(i):tk(i + 1)] ** 2)) / v_hi):.0f}' for i in range(MT)))
    print('Geräusche je Sekunde (lautestes 50-ms-Stück, dB gegen das laute Zehntel der Stimme):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', ZIEL['music'], '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; mo = {round(float(t)): float(m_) for t, m_ in re.findall(r't: *([\d.]+) .*?M: *(-?[\d.]+)', r) if abs(float(t) - round(float(t))) < .03}; print('fertige Datei:', ' '.join(r[r.rindex('Summary:'):].split())); print('Lautheitsverlauf je Sekunde (LUFS, 400 ms):', ' '.join(f'{k}:{v:.0f}' for k, v in mo.items()))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P_ = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P_(x[-24000:])}  |  erste 0,5 s: {P_(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/nato_fahnen_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32)); json.dump([(z[0], z[3], z[2]) for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/nato_fahnen_plan.json', 'w', encoding='utf-8'))
