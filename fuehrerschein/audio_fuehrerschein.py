# Ton „Dein Führerschein verpetzt dich“ (Quiz, 2D-Motion): nahtlose Schleife in Stereo, genau 52,36 s (2.513.280 Samples bei 48 kHz)
#   node fuehrerschein/ereignisse.mjs            holt die Ereignisse aus dem Film (nach jeder Änderung an einer Szene)
#   python fuehrerschein/audio_fuehrerschein.py [-v]   → mix_fuehrerschein_music.flac und mix_fuehrerschein_nomusic.flac (nur Stimme und Geräusche)
#   -v druckt alle Prüfwerte und schreibt den Ablaufplan (Zeit, Bild, Dateien, Pegel) nach mix_plan.tsv; --spuren=<datei.npz> legt die Einzelspuren ab
# Jeder Ereignisname hat unten ein Rezept (@zu('name', …)). Unbekannte Namen gehen nie still verloren: Passt ein Stichwort, gilt dessen Rezept und wird gemeldet, sonst steht der Name am Ende unter „OHNE TON“.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau wie ../resturlaub/audio_resturlaub.py. Quellen: SOUNDS.md, Musik: musik.md und musik_schnitt.py.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from types import SimpleNamespace
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d, map_coordinates
D = os.path.dirname(os.path.abspath(__file__)); WZ = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; SR = 48000; N = 2618 * SR // 50; L = N / SR
Q = {}
for o in ('neuwahl', 'ohnesteuern', 'steuern_popup', 'maenner45', 'nato', 'autozeichen', 'urlaub2027', 'resturlaub'): Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{WZ}/{o}/sfx/*.48k.wav')})
Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{D}/sfx/roh/mix/*.48k.wav')}); Q.update({os.path.basename(f)[3:-8]: f for f in glob.glob(f'{D}/sfx/fs_*.48k.wav')})          # eigene Aufnahmen gehen vor
NR = {          # Aufnahmen, die nicht in SOUNDS.md stehen: Nummer bei Epidemic Sound. Die ersten vierzehn wurden für die Mischung neu geladen (fuehrerschein/sfx/roh/mix), der Rest liegt bei dem genannten Video
    'puzzle': 'f3daaf58-b521-43fb-82c0-75bf0da9565f',       # Toys, Puzzle, Toddlers, Wooden Piece, Place Onto Board
    'sticker1': '5760653e-e043-4d8f-b840-9ad73379a1c3',     # Sticker, Security, Rip Fast From Cardboard Box
    'etikett1': '4c829109-caed-4ba8-9e0e-b55d9b71b87b',     # Tape, Label, Peel Quickly, Hard, From Surface
    'faust3': '97809131-7892-415d-be3f-cb5d98cc9d08',       # Wood Floor, Fist Hit, Thud 03
    'schub1': '4a018eba-b422-4bc8-891d-5a32b290e17c',       # Playing Card, Single, Slide, Pass On Table
    'busnah1': '82bc1d72-46cd-48d1-a990-250b93cc5030',      # Vehicles, Bus, Exterior, Copenhagen City Bus, Door, Open, Close, Drive Away, Beep (nur die Stelle ohne Piepsen)
    'busgas1': 'a19b863a-e09e-4f35-b099-15a60cc056c4',      # Vehicles, Bus, Arrive, Pass, By, Brake, Screech, Creak, Medium Distance (nur das Anfahren)
    'luft2': 'cf788a9b-9f7e-40f2-8cc9-227f9008b149',        # Air, Burst, Bus, Air Burst, Exterior, Slapback
    'brille3': 'd068b66c-1f4e-413d-8728-c9dc67edb65a',      # Objects, Fashion, Glasses, Put On Table
    'brille4': '2822e25c-149e-4524-b05f-2cb750387c45',      # Glasses, Put On Table 02
    'lade3': 'a3fd6b82-2df7-464a-bea1-a8481ce6b84d',        # Office Supplies, Paper Drawer Tray, Plastic, Slide Open 01
    'riss1': '336e466e-c4b2-492c-b77f-2b50776db71f',        # Paper, Rip, Paper Sheets, Single 01
    'schreib1': 'e2448814-bcdd-4c95-a2ee-776cbd2e18b4',     # Communications, Typewriter, Olympia, Single Key
    'kreuz1': '8092a233-8b9e-47ed-829c-b06f39ff0aca',       # Objects, Writing, Pen On Paper, Letter X
    'magnet1': '9cfff36c-b1e2-4fe8-b160-5b452037b39d',      # Magnet, Stick On Refrigerator Door 02, liegt bei resturlaub
    'brief1': 'cda39aae-673d-4bae-a99c-d47d84d646fe', 'zupf2': '3286266d-0c20-443a-a04a-915f05af30b2',          # neuwahl
    'dumpf1': '592c2c17-b7b9-4352-9a26-e3cc3e89e9e7',          # maenner45
    'kamera1': 'a34c1033-3997-4d96-a5db-e3c36e4f8c3c', 'karteschub1': '604c921e-5e19-429e-88a7-6319719f8423', 'klebe2': '38dd5a21-3b1f-4214-9329-30929084331c', 'kloetze1': '48629ad9-2a10-49a0-ac52-cdf724b4a8b6',          # resturlaub
    'karton1': 'd68ab8e5-502c-4871-a7c5-f01bcc554e2d', 'platteschub2': '297b7435-938f-4dee-a9ee-5f39cf00d7df', 'tiefluft2': '6343510c-8ce2-404b-b499-31785f8e9b21',          # steuern_popup, nato
    'swisch1': '0b66a972-0aa7-4886-a1ae-f06cf284d626', 'wisch1': '3f1dd139-e30d-4d23-b7af-446f763a33f4'}          # urlaub2027

# ==== Zeiten ====
WORTE = [(re.sub('[.,?!:]', '', w['text']), w['a'], w['b']) for w in json.load(open(f'{D}/voice/worte.json', encoding='utf-8'))]; SATZ = json.load(open(f'{D}/voice/saetze.json', encoding='utf-8'))['satz']
W = lambda wort, ab=0.: next(a for w, a, b in WORTE if a >= ab - .001 and w.lower() == wort.lower())
ER = [SimpleNamespace(i=0, n=1, k=0, rest=9., **{'zahl': None, 'szene': 0, **e}) for e in json.load(open(f'{D}/ereignisse.json', encoding='utf-8'))]; ER.sort(key=lambda e: e.t)
for w in {e.was for e in ER}:          # gleiche Ereignisse kurz hintereinander zählen als Reihe: i = Nummer in der Reihe, n = Länge der Reihe, rest = Abstand zum nächsten
    g = [e for e in ER if e.was == w]; r = []
    for j, e in enumerate(g): e.k = j
    for e, f in zip(g, g[1:] + [None]):
        r.append(e)
        if f is None or f.t - e.t > 1.:
            for i, q in enumerate(r): q.i, q.n = i, len(r)
            r = []
        else: e.rest = f.t - e.t

# ==== Werkzeuge ====
CA = {}
def s(k):
    if k not in CA:
        if k not in Q and not os.path.exists(k): sys.exit(f'Aufnahme fehlt: {k} (Nummer {NR.get(k, 'in SOUNDS.md')}, laden mit node kit/epidemic.mjs get <ID> <ordner>)')
        CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p): w = (np.asarray(p) + 1) * np.pi / 4; return x * np.stack([np.cos(w), np.sin(w)], -1) * 1.414          # Balance, fest oder als Verlauf je Sample
def glatt(y, w): n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n          # gleitendes Mittel über w Sekunden
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9)); lin = lambda d: 10 ** (np.asarray(d) / 20)
RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen
KL = lambda t, n=2: f'{t:.{n}f}'.replace('.', ',')

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): unverändert, nur Pegel; der Überstand hinter der Naht wird in den Anfang hineingeblendet ====
v = s(f'{D}/voice/stimme.flac').astype(float); assert len(v) >= N, 'stimme.flac ist kürzer als 52,36 s'; u = v[N:N + 960]; vo = v[:N].copy(); k = np.linspace(0, 1, len(u) + 2)[1:-1, None]; vo[:len(u)] = vo[:len(u)] * k + u * (1 - k); vo = vo * .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); bett = np.zeros((N, 2)); PLAN = []; SITZ = []; KRAFT = []; VOR = 2.
def anschlag(x, bis=.6): e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR          # Beginn des Anschlags: erste Stelle mit 45 % des Höchstwerts (3 ms)
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens „tief“ dB lauter. sitz = Stelle neben t, an der ein Schlag sitzen muss (nur Prüfung). kraft = so viel dB näher als sonst darf der Schlag der Stimme kommen. dauer = Dauerklang (Motor): kommt auf eine eigene Spur, die der Stimme nur langsam ausweicht und deshalb nicht im Takt der Wörter pumpt"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=7., kraft=0., dauer=False): k.t, k.p, k.was, k.x, k.sitz, k.tief, k.kraft, k.dauer = t, pegel, was, x, sitz, tief, kraft, dauer; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, satt=0., tief=False, p=0., vor=.02, zug=None, dicht=0., lauf=None, rueck=False):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, lauf = [(Zeit, Tempo)] statt festem r (d ist dann die Länge im Film), f/h = Tief-/Hochpass, zu = [(Zeit, Pegel 0 … 1)], auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), satt = Obertöne der Tiefe für kleine Lautsprecher, zug = (Seite am Anfang, am Ende), dicht = Spitzen auf das so Vielfache des 50-ms-Pegels runden"""
        q = s(name)
        if lauf: n = int(d * SR); w = a * SR + np.cumsum(np.interp(np.arange(n) / SR, *zip(*lauf))); w = w[w < len(q) - 2]; len(w) < n and print(f'!! {name}: Aufnahme zu kurz, endet {(n - len(w)) / SR:.2f} s früher'); x = np.stack([map_coordinates(q[:, c].astype(float), [w], order=3) for c in (0, 1)], 1)
        else: x = q[int(max(0, a) * SR):int((a + d) * SR)].astype(float); x = x if r == 1 else resample(x, int(len(x) / r), axis=0)
        x = lp(x, f) if f else x; x = hp(x, h or (32 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        x = fade(pan(x, np.clip(np.linspace(*zug, len(x)) * .65 if zug else .65 * k.x + p, -.7, .7)), fi, fo)
        if zu is not None: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
        pad = np.zeros((2400, 2)); m = lambda x: rms((lambda y: y if tief else band(y, 200, 14000))(np.concatenate([pad, x, pad])), .05).max() + 1e-9
        if dicht: g = dicht * m(x); x = np.tanh(x / g) * g
        x = x * 10 ** (db / 20) / m(x); i = int(round((VOR + at - v) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name)
    def einzeln(k, *a, **o):
        with k: k.lage(*a, **o)
    def __exit__(k, *a):
        if a[0] or not k.n: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]; g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(bett if k.dauer else fx, y, k.t - VOR + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(k.n)) + '`', k.p, k.was))
        if k.sitz is not None: SITZ.append(((k.t + k.sitz) % L, k.was))
        if k.kraft: KRAFT.append((k.t % L, k.kraft))
V = {'wisch': [('wisch1', .00, .08, .26), ('wisch1', .50, .57, .72), ('wisch1', 1.06, 1.13, 1.34), ('wisch1', 1.54, 1.65, 1.92)], 'schwung': [('swisch1', .02, .35, .62), ('swisch1', 1.24, 1.59, 1.86), ('swisch1', 2.50, 2.80, 3.06)], 'tuch': [('zug1', .0, .06, .30), ('zug2', .06, .14, .62)],
     'marker': [('marker1', .02, .36), ('marker2', .10, .36), ('marker1', .50, .52), ('marker2', .44, .60)], 'rast': ['rast1', 'rast2', 'rast3'], 'klack': ['anschlag1', 'anschlag2', 'magnet1'], 'karte': ['karte1', 'karte2', 'karte3', 'karte4', 'karte5'], 'ablage': ['ablage1', 'ablage2', 'ablage3'], 'schub': [('schub1', .02, .25), ('karteschub1', .05, .36)], 'loesen': ['loesen1', 'loesen2'],
     'strich': [('balken7', .00, .14), ('balken1', .15, .15), ('balken5', .17, .16), ('balken3', .15, .16), ('balken8', .03, .15), ('balken2', .07, .15), ('balken7', .20, .14), ('balken4', .0, .10)]}; IDX = {}          # wechselt reihum: (Aufnahme, Beginn, lauteste Stelle, Ende), (Aufnahme, Beginn, Dauer) oder nur die Aufnahme
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
def luft(k, sorte, spitze, db, zug=(0, 0), r=1., h=90, f=9000, **o): n, a, m, z = nimm(sorte); k.lage(n, spitze - (m - a) / r, db, a, z - a, .5 * (m - a) / r, .6 * (z - m) / r, r, zug=zug, h=h, f=f, **o)          # Luftzug, dessen lauteste Stelle auf „spitze“ sitzt (dort ist die Bewegung am schnellsten)
def gleit(u, ein, aus): F = lambda x: x ** 3 - x ** 4 / 2; u = np.clip(u, 0, 1); w = 1 / (1 - ein / 2 - aus / 2); return w * np.where(u < ein, ein * F(u / ein), np.where(u < 1 - aus, u - ein / 2, 1 / w - aus * F((1 - u) / aus)))          # dieselbe Fahrt wie in bewegung.js
def tempo(d, ein=.3, aus=.45, unten=.0, hoch=.6): u = np.linspace(0, 1, 60); w = np.gradient(gleit(u, ein, aus), u); w = w / w.max(); return [(float(q) * d, unten + (1 - unten) * float(z) ** hoch) for q, z in zip(u, w)]          # Lautstärke folgt der Geschwindigkeit der Bewegung
def koerper(k, at, db, r=1., satt=.6, art='faust3', d=.30): k.lage(art, at, db, 0., d, .002, .6 * d, r, h=45, auf=True, vor=.004, satt=satt)          # gepolsterte Tiefe unter einem Schlag
def klack(k, at, db, r=1., f=9000, h=180, p=0.): k.lage(nimm('klack'), at, db, 0., .2, .001, .10, r, h=h, f=f, auf=True, vor=.004, dicht=4., p=p)

# ==== Rezepte: ein Ereignisname, ein Klang. e.t Beginn, e.dauer, e.x Seite, e.szene, e.i/e.n Platz in der Reihe, e.k laufende Nummer im ganzen Film ====
REZEPT = {}; STICH = []; STILL = {'lichtzug': 'nur Licht, keine Bewegung', 'folgen': 'die Folgen-Blase bleibt ohne Ton'}
def zu(*namen, wort=None):
    """Rezept für diese Ereignisnamen; wort = Stichwort (regulärer Ausdruck), das auch für unbekannte Namen gilt"""
    def f(g): [REZEPT.__setitem__(n, g) for n in namen]; wort and STICH.append((re.compile(wort), g, namen[0])); return g
    return f
bald = lambda t, *namen, tol=.16: any(e.was in namen and abs(e.t - t) < tol for e in ER)          # meldet die Szene dort selbst einen Schlag? Dann macht ihn dieses Rezept nicht noch einmal
def wucht(k, art='tief1', db=3., r=1.15, d=1.1): k.lage(art, 0., db, 0., d, .002, .6 * d, r, tief=True, auf=True, vor=.004, satt=.5)          # ganz tiefer Nachdruck, nur für die großen Schläge

# ---- Balken ----
@zu('balken', wort='schwaerz|schwärz|zensur|balken')
def balken(e):          # Aktenbalken streicht eine Zeile durch: 0,105 s Filzstift oder Klebeband, das auf dem Anschlag abreißt. Jeder zweite mit trockenem Klack, die Reihe wird lauter
    schwer = e.i % 2 == 0; hook = e.t < 3
    if e.i and ER[ER.index(e) - 1].was == 'balken' and e.t - ER[ER.index(e) - 1].t < .06: return          # schlägt praktisch zugleich mit dem vorigen auf: ein Klang genügt
    with Klang(e.t, (-1.8 + .28 * e.i if hook else -8.5) + (1.2 if schwer else 0.), 'Ein schwarzer Balken schießt über die Zeile', e.x, 0., 5., kraft=2.5 if hook else 0.) as k:
        n, a, d = nimm('strich'); k.lage(n, -.108, -1., a, d, .006, .03, 1., h=250, f=12000, zu=[(0, .30), (.085, 1.), (.115, 1.), (.16, .0)], zug=(e.x - .5, e.x + .3))
        koerper(k, 0., 0. if schwer else -1.5, 1.08 - .012 * e.i if schwer else 1.25, .8, 'faust3', .20 if schwer else .14); klack(k, 0., -3. if schwer else -9., .88 + .02 * e.i, 8000 if schwer else 5000)
@zu('balken_schwer')
def balken_schwer(e):          # die wichtigsten schlagen von oben auf; der über der 174 ist nach dem Knall im Einstieg der schwerste Schlag des Films
    gross = e.dauer > .3; p = 1.5 if e.t < 0 else 4. if e.t < 3 else 5. if gross else -6.
    with Klang(e.t, p, 'Der schwarze Balken knallt über die Antwort auf die 174' if gross else 'Ein schwerer Balken schlägt auf', e.x, 0., 7. if gross else 6., kraft=5. if gross else 3. if e.t < 3 else 0.) as k:
        k.lage('wucht2', 0., 0., .02, .7 if gross else .42, .002, .4 if gross else .25, .95 if gross else 1.05, h=50, auf=True, vor=.004, satt=.5, dicht=4.); koerper(k, 0., 1., .84 if gross else .92, .9); k.lage('karton1', 0., -2., .0, .34, .002, .2, .95, h=45, auf=True, vor=.004, satt=.6); klack(k, .004, -5., .80, 7000); luft(k, 'wisch', -.06, -8., (e.x - .4, e.x), 1.15, 200, 8000)
        if gross: k.lage('anschlag3', .002, -3., 0., .45, .001, .25, .76, h=90, f=8000, auf=True, vor=.004, dicht=4.); k.lage('wucht1', 0., -2., 0., .8, .001, .45, .88, h=45, auf=True, vor=.004); wucht(k)
    if gross: n, a, d = V['strich'][0]; Klang(e.t, -5., 'Filzstift im Anflug', e.x, None, 2.) .einzeln(n, -.14, 0., a, .15, .01, .03, 1., h=200, f=10000, zug=(-.5, .3))
@zu('balken_weg', wort='weg_balken|balken_auf|aufdecken')
def balken_weg(e):          # der Balken über der Nummer zieht sich auf: Klebeband geht ab, am Ende schnappt es
    d = e.dauer
    with Klang(e.t, -8., 'Der Balken über der Nummer zieht sich auf', e.x, None, 3.) as k: k.lage('klebe2', 0., 0., 2.60, d, .04, .03, h=250, f=10000, zu=tempo(d, .3, .2, .15), lauf=[(0, 1.2), (d, 1.7)], zug=(-.4, .5)); k.lage('balken3', d - .17, -2., .10, .21, .02, .05, 1.05, h=300, f=11000, zug=(.2, .5))

# ---- die Ziffer ----
@zu('losreissen', wort='reiss|reiß')
def losreissen(e):          # reißt ab und rast auf den Zuschauer zu, wird bis zum Aufprall lauter
    d = e.dauer; hook = e.t < 3
    with Klang(e.t, 1.5 if hook else -3.5, 'Die Zahl reißt sich los', e.x, None, 2., kraft=3. if hook else 1.) as k:
        k.lage('abriss2', -.02, -2., .02, min(.3, d * .8), .003, .03, 1., h=250, f=11000, zu=[(0, .6), (d, 1.)]); k.lage('etikett1', max(0., d - .26), 0., max(.26, .52 - d), min(d, .26) + .01, .01, .02, 1., h=150, f=11000, zu=[(0, .5), (.2, 1.)]); k.lage('abriss1', 0., -1., .07, min(d, .25) + .03, .003, .04, 1.05 if hook else .9, h=80, satt=.5); luft(k, 'schwung', d - .03, -2. if hook else 0., (.1, 0), 1.6 if hook else 1., 70, 7000, satt=.4)
@zu('knall', wort='knall|aufprall|einschlag')
def knall(e):          # lautestes Geräusch des Films: Faust auf den Tisch, schweres Buch, darunter ein tiefer Schlag
    with Klang(e.t, 7.5, 'Die 5 knallt dem Zuschauer entgegen', e.x, 0., 7., kraft=6.) as k:
        k.lage('wucht1', 0., 0., 0., .95, .001, .5, .94, h=45, auf=True, vor=.003, satt=.5, dicht=4.); k.lage('wucht2', .004, -2., .03, .80, .001, .4, .88, h=60, auf=True, vor=.003, satt=.3, dicht=4.); koerper(k, 0., 0., .78, 1.); k.lage('wucht3', .012, -4., 0., .9, .001, .5, .9, h=60, auf=True, vor=.003); wucht(k, db=4., r=1.12, d=1.2)
@zu('gross', wort='gross|größer|waechst')
def gross(e):          # die 174 steht vor dem Zuschauer: tief und weich, das Harte gehört dem Balken danach
    with Klang(e.t, -1., 'Die 174 steht groß im Raum', e.x, 0., 8., kraft=3.) as k: koerper(k, 0., 0., .78, 1.); k.lage('karton1', 0., 0., 0., .5, .002, .3, .85, h=42, auf=True, vor=.004, satt=.8); k.lage('wucht1', 0., -4., 0., .6, .002, .4, .80, h=45, f=3500, auf=True, vor=.004); wucht(k, r=1.05, d=1.3)
@zu('raum_dunkel', wort='dunkel|enge|schatten')
def raum_dunkel(e):          # tiefes Luftholen, während sich der Raum zusammenzieht
    d = e.dauer
    with Klang(e.t, -12., 'Der Raum zieht sich um die Zahl zusammen', e.x, None, 9.) as k: k.lage('tiefluft2', d * .5 - .6, 0., 8., 1.3, .4, .55, .95, h=38, f=1200, tief=True, satt=.9); luft(k, 'schwung', d * .4, -2., (-.2, .1), .6, 60, 2500, satt=.4)
@zu('pochen', wort='poch|puls|schlaegt|herz')
def pochen(e):          # Herzschlag: Klopfen auf die Brust, der zweite Schlag weicher
    with Klang(e.t, -2.5, 'Die 5 pocht wie ein Herz', e.x, .01, 7., kraft=3.) as k:
        for q, g, r in ((.01, 0., 1.), (.19, -6., .90)): k.lage('dumpf1', q, g, 0., .30, .002, .2, 1.1 * r, h=40, f=3500, auf=True, vor=.004, satt=1.); koerper(k, q, g - 1., .82 * r, 1.); k.lage('zupf2', q, g - 4., .05, .3, .001, .2, .85 * r, h=45, f=2500, auf=True, vor=.004, satt=.8)
@zu('abheben', 'hebt', wort='heb|hebt|loes|lös|abzug')
def abheben(e):          # Abzug löst sich von der Karte: Etikett, dazu Klebeknete
    d = max(.18, min(e.dauer or .3, .6)); j = e.k % 2
    with Klang(e.t, -9.5 if e.t > 0 else -13., 'Die gelbe Zahl hebt sich ab', e.x, None, 3.) as k:
        k.lage(nimm('loesen'), .01, -3., 0., .2, .002, .08, .90, h=150, f=9000, auf=True, vor=.01); n, e_ = (('etikett1', .52), ('sticker1', .42))[j]; k.lage(n, 0., 0., max(.05, e_ - d * .8), d, .05, .10, .92, h=200, f=8500, zu=[(0, .25), (d * .6, 1.), (d * 1.1, .35)], zug=(e.x, e.x - .1)); luft(k, 'tuch', d * .55, -5., (e.x, e.x - .2), .95, 120, 5000)
@zu('einrasten', 'rasten', wort='rast|schnapp|sitzt')
def einrasten(e):          # Holzpuzzle und Magnet: sitzt genau in der Lücke. Szene 4: ein echter Automatikhebel. In der Zahlenwalze nur ein kleiner Raster
    if e.szene == 4:
        with Klang(e.t, -.5, 'Der Wählhebel rastet auf D ein', e.x, 0., 7., kraft=3.) as k: k.lage('hebel2', 0., 0., .44, .35, .002, .18, .95, h=60, auf=True, vor=.01, satt=.6, dicht=4.); k.lage('hebel3', 0., -3., .02, .3, .001, .15, .9, h=120, f=8000, auf=True, vor=.004); koerper(k, 0., -5., .9, .7)
    elif e.szene == 5:          # die 171 fällt und sitzt in der Zielanzeige des Busses
        with Klang(e.t, -5., 'Die 171 fällt in die Anzeige des Busses', e.x, 0., 6., kraft=1.) as k: luft(k, 'schwung', -.16, -5., (0, e.x), 1.05, 80, 6500, satt=.3); k.lage('puzzle', 0., -3., .03, .22, .001, .10, .8, h=140, f=8000, auf=True, vor=.004, dicht=4.); k.lage('anschlag3', 0., 0., .0, .30, .001, .18, .82, h=90, f=8000, auf=True, vor=.004, satt=.4, dicht=4.); koerper(k, 0., 0., .9, .8)
    elif e.was == 'rasten':
        with Klang(e.t, -7. + .5 * e.k, 'Die Jahreszahl rastet ein', e.x, 0., 6., kraft=1.) as k: k.lage(nimm('rast'), 0., -3., 0., .12, .001, .07, .72, h=300, f=6500, auf=True, vor=.004, dicht=4.); k.lage('puzzle', 0., -4., .03, .16, .001, .08, .8, h=200, f=6000, auf=True, vor=.004); k.lage('zupf2', 0., 0., .05, .26, .001, .16, 1.05, h=45, f=4000, auf=True, vor=.004, satt=.6); koerper(k, 0., -1., 1.05, .7)
    else:
        with Klang(e.t, -1.5 if e.t < 3 else -5.5, 'Die 5 sitzt wieder in der Nummer' if e.t < 3 else 'Es rastet ein', e.x, 0., 6., kraft=2.) as k:
            k.lage('puzzle', 0., -1., .03, .22, .001, .10, .90, h=140, f=9500, auf=True, vor=.004, dicht=4.); k.lage('anschlag3', 0., 0., .0, .30, .001, .18, .88, h=90, f=9000, auf=True, vor=.004, satt=.4, dicht=4.); koerper(k, 0., 0., .95, .8); k.lage('zupf2', 0., -3., .05, .32, .001, .2, 1., h=45, auf=True, vor=.004, satt=.6)
@zu('leuchten', wort='leucht|blitz|blink|glueh')
def leuchten(e):          # die Ziffer wächst kurz und leuchtet: nur ein weicher, tiefer Tupfer
    with Klang(e.t, -13., 'Die Ziffer leuchtet und wächst kurz', e.x, None, 6.) as k: k.lage('dumpf1', .05, 0., 0., .30, .01, .2, 1.15, h=45, f=2500, auf=True, vor=.01, satt=.8); luft(k, 'tuch', .09, -4., (e.x, e.x), 1.05, 150, 4500)
@zu('sprung', wort='sprung|springt_ab|huepf')
def sprung(e):
    with Klang(e.t, -9., 'Die 5 holt Schwung', e.x, None, 3.) as k: luft(k, 'wisch', e.dauer * .72, 0., (e.x, e.x - .1), 1.1, 150, 8000); luft(k, 'tuch', e.dauer * .6, -3., (e.x, e.x), 1.1)
@zu('setzen', wort='setzt')
def setzen(e):          # letzte Stufe der Treppe: die Auflösung, deutlich schwerer als die Karten davor
    with Klang(e.t, 1., 'Die 5 setzt sich als fünfte Stufe auf die Treppe', e.x, 0., 7., kraft=4.) as k:
        k.lage('anschlag3', 0., 0., .0, .45, .001, .25, .85, h=80, f=10000, auf=True, vor=.004, satt=.5, dicht=4.); k.lage('ablage2', .0, -4., .02, .4, .001, .2, .95, h=100, auf=True, vor=.004); koerper(k, 0., 1., .85, .9); k.lage('karton1', 0., -1., 0., .45, .002, .25, .95, h=42, auf=True, vor=.004, satt=.8); wucht(k, db=0., r=1.3, d=.8)

# ---- Ansicht ----
@zu('eintauchen', wort='tauch|sink|zoom|stuerz|runter|hinunter')
def eintauchen(e):          # lange Fahrt in die Karte hinein; im Einstieg, in Toms Pause, kräftig
    d = e.dauer
    with Klang(e.t, -4. if e.t < 3 else -8., 'Die Ansicht fährt in die Karte hinein', e.x, None, 6.) as k:
        luft(k, 'schwung', d * .45, 0., (-.1, e.x), .70, 60, 6000, satt=.5); k.lage('zug2', d * .45 - .20, -3., .17, .56, .14, .28, .85, h=70, f=5000, zug=(0, .5), satt=.4)
        if e.t < 3: k.lage('tiefluft2', d * .5 - .55, -1., 8.0, 1.1, .35, .45, 1.15, h=40, f=1500, tief=True, satt=.8)
@zu('aufziehen', wort='ansicht|zieht_auf|totale|kamera|hinauf|rauf')
def aufziehen(e):          # Ansicht geht auf
    d = e.dauer
    with Klang(e.t, -10., 'Die Ansicht geht auf', e.x, None, 5.) as k: luft(k, 'schwung', d * .42, 0., (.3, -.1), .78, 70, 5000, satt=.4); luft(k, 'tuch', d * .40, -2., (.3, -.2), .85, 90, 5000)

# ---- Karten und Kacheln ----
@zu('karte_schnellt', wort='schnellt|hervor')
def karte_schnellt(e):          # eine Spielkarte wird geschnippt und liegt auf; von Karte zu Karte etwas höher und fester, damit man mitzählt
    n = ('karte1', 'karte3', 'karte2', 'karte4', 'karte5')[e.i % 5]
    with Klang(e.t, -3.5 + .5 * e.i, f'Frühere Karte {e.i + 1} schnellt hervor', e.x, 0., 5., kraft=3.) as k:
        k.lage(n, 0., 0., 0., .30, .002, .12, .94 + .04 * e.i, h=90, f=10000, auf=True, vor=.01, dicht=4.); luft(k, 'wisch', -.03, -5., (e.x - .2, e.x), 1.15, 250, 9000); koerper(k, .02, -11., 1.0 + .05 * e.i, .4, 'faust3', .2)
@zu('reiter', wort='reiter|lasche')
def reiter(e):          # der gelbe Reiter klappt auf: nur ein Hauch
    with Klang(e.t, -14. + .5 * e.i, f'Reiter {e.i + 1} klappt auf', e.x, 0., 2.) as k: k.lage('ablage1', .0, 0., 0., .12, .001, .06, 1.02 + .04 * e.i, h=300, f=6000, auf=True, vor=.004, dicht=4.)
def holz(k, r, db=0., h=130): k.lage('kloetze1', 0., db, .275, .18, .001, .10, r, h=h, f=6000, auf=True, vor=.004, satt=.4, dicht=4.)          # ein Holzklotz stößt an
@zu('zaehlen', wort='zaehl|zähl')
def zaehlen(e):          # 1, 2, 3, 4 leuchten nacheinander auf
    with Klang(e.t, -13.5 + .8 * e.i, f'Reiter {e.i + 1} zählt mit', e.x, .0, 5.) as k: holz(k, .92 + .06 * e.i); k.lage('zupf2', 0., -2., .05, .2, .001, .12, 1. + .06 * e.i, h=50, f=3000, auf=True, vor=.004, satt=.6)
@zu('kachel', wort='kachel')
def kachel(e):          # Zählreihe: Kacheln rücken nebeneinander, jede etwas höher, die letzte mit Gewicht
    letzte = e.n > 1 and e.i == e.n - 1
    with Klang(e.t, -8. + .5 * e.i + (.5 if letzte else 0.), f'Kachel {e.i + 1} rückt an ihren Platz', e.x, 0., 6., kraft=1.) as k: holz(k, .80 + .05 * e.i); k.lage('zupf2', 0., -1., .05, .28, .001, .18, .90 + .05 * e.i, h=45, f=4000, auf=True, vor=.004, satt=.6); letzte and koerper(k, 0., -1., .95, .8)
@zu('klappen', wort='klapp|fragezeichen')
def klappen(e):          # Kacheln klappen zu Fragezeichen um: weiches Kartenblatt, von links nach rechts
    with Klang(e.t, -8.5 + .5 * e.i, f'Kachel {e.i + 1} klappt zum Fragezeichen um', e.x, None, 4., kraft=1.) as k: k.lage(('karte5', 'karte2', 'karte5', 'karte3', 'karte5')[e.i % 5], 0., 0., 0., .24, .004, .12, (.86, .96, .93, 1.04, 1.0)[e.i % 5], h=110, f=6500, auf=True, vor=.01, satt=.3); luft(k, 'wisch', .0, -5., (e.x - .1, e.x + .1), 1.1, 200, 6000)
@zu('zusammenschieben', wort='zusammen|ordnen')
def zusammenschieben(e):          # die drei Jahreszahlen schieben sich wieder auf die Karte
    d = e.dauer
    with Klang(e.t, -10., 'Die Jahreszahlen schieben sich zusammen', e.x, None, 4.) as k: k.lage('karteschub1', 0., 0., .05, d * .9, .05, .10, .85, h=250, f=7000, zu=tempo(d), zug=(e.x - .2, e.x)); luft(k, 'tuch', d * .45, -2., (e.x, e.x), .9, 90, 5000)
@zu('fahrt', 'karte_schiebt', 'karte_kommt', wort='fahrt|gleit|schieb|kommt|herein')
def fahrt(e):          # neue Karte schiebt sich herein und bleibt liegen. Kommt sie gleich nach einem Schwungholen (Schluss), nur leise
    d = max(.3, e.dauer); z = -1 if e.x < 0 else 1; kurz = e.szene == 6
    with Klang(e.t, -12. if kurz else -6., 'Die Karte holt Schwung' if kurz else 'Die nächste Karte schiebt sich herein', e.x, None, 5.) as k: k.lage('schub1', d * .40 - .12, 0., .03, .52, .06, .20, .85, h=130, f=8000, zu=tempo(.6, .25, .5), zug=(.8 * z, 0)); luft(k, 'schwung', d * .42, -1., (.8 * z, 0), .9, 70, 5500, satt=.4)
    if not kurz and not bald(e.t + d, 'karte_landet', 'umdrehen', tol=.25):
        with Klang(e.t + d * 1.02, -12., 'und liegt still', 0., None, 6.) as k: k.lage('ablage1', 0., -4., 0., .2, .001, .12, .85, h=150, f=5000, auf=True, vor=.004); koerper(k, 0., 0., 1., .7, 'karton2')
@zu('karte_landet', wort='landet|liegt|auflegen|aufsetz')
def karte_landet(e):          # Plastikkarte auf dem Tisch, mit etwas Gewicht; nach den großen Drehungen schwerer
    gross = e.dauer >= .25
    with Klang(e.t, -4. if gross else -6.5, 'Die Karte landet auf dem Tisch', e.x, 0., 6., kraft=2. if gross else 0.) as k:
        n = nimm('ablage'); k.lage(n, 0., -1., 0., .24, .001, .12, .90, h=150, f=8500, auf=True, vor=.004, dicht=4.); k.lage('karte4', 0., 0., 0., .24, .002, .12, .88, h=60, f=8000, auf=True, vor=.004, satt=.4); koerper(k, 0., -1. if gross else -6., 1., .7)
        if gross: k.lage('anschlag3', 0., -2., 0., .35, .001, .2, .85, h=80, f=8000, auf=True, vor=.004, satt=.3); k.lage('wucht1', .0, -5., 0., .4, .002, .25, 1.05, h=50, f=5000, auf=True, vor=.004)
@zu('umdrehen', 'wenden', wort='dreh|wend')
def umdrehen(e):          # Karte dreht sich um: Luftzug auf der schnellsten Stelle, dazu das Blatt
    d = max(.3, e.dauer); gross = d > .65
    with Klang(e.t, -5. if gross else -7., 'Die Karte dreht sich um', e.x, None, 5., kraft=1.) as k:
        luft(k, 'schwung', d * .46, 0., (e.x + .3, e.x - .3), .85 if gross else 1.15, 80, 6500, satt=.4); luft(k, 'wisch', d * .5, -3., (e.x + .2, e.x - .3), .95, 150, 8000); k.lage('karte5', d * .46, -7., 0., .24, .004, .12, .95, h=250, f=8000, auf=True, vor=.01)
@zu('faellt', wort='faellt|fällt|trudel|rutscht')
def faellt(e):          # „Verloren“: wackelnde Plastikkarte, fällt weg und wird dabei leiser
    with Klang(e.t, -5., 'Die erste Karte trudelt davon', e.x, None, 4., kraft=1.) as k: a = nimm('schub'); k.lage(a[0], -.02, -3., a[1], .2, .01, .08, .9, h=250, f=8000); k.lage('trudel1', .04, 0., .36, .70, .04, .35, 1.0, h=90, f=6000, zu=[(0, .6), (.12, 1.), (.45, .8), (.70, .2)], zug=(-.4, -.9)); luft(k, 'schwung', .26, -3., (-.3, -.9), 1.0, 80, 6000, satt=.3)
@zu('weggezogen', wort='geklaut|weggezogen|klau|weg')
def weggezogen(e):          # „geklaut“: Griff, dann ist sie weg. Später fegt dieselbe Bewegung nur Altes aus dem Bild
    d = e.dauer; klau = e.szene == 1
    with Klang(e.t, -1. if klau else -6., 'Die zweite Karte wird weggerissen' if klau else 'Das Alte wird aus dem Bild gefegt', e.x, None, 4., kraft=3. if klau else 1.) as k:
        if klau: k.lage('klau1', -.06, -2., .02, .25, .003, .08, 1., h=150, f=10000); k.lage('klau2', d * .55, 0., 0., .2, .004, .08, 1., h=80, auf=True, vor=.03, satt=.4, zug=(.0, .9))
        luft(k, 'wisch', d * .6, -2., (.0, .9), 1.25, 150, 10000); luft(k, 'schwung', d * .65, -2., (.0, .9), 1.3, 80, 8000, satt=.3); k.lage('schub1', d * .1, -5., .05, .2, .01, .05, 1.2, h=400, f=11000, zug=(0., .9))

# ---- Szene 2: Datum ----
@zu('marker', wort='marker|markier|strich')
def marker(e):          # Textmarker, so lang wie der Strich
    d = max(.18, e.dauer); n, a, m = nimm('marker'); r = m / d
    with Klang(e.t, -8.5, 'Der Textmarker zieht über die Stelle', e.x, None, 2.) as k: k.lage(n, 0., 0., a, d, .02, .05, h=280, f=9000, zu=tempo(d, .2, .35, .3), lauf=[(0, max(.75, min(1.1, r))), (d, max(.7, min(1.05, r)))], zug=(e.x - .3, e.x + .3)); k.lage('balken8', 0., -5., .03, min(.28, d * .85), .03, .08, .85, h=120, f=4000)
@zu('walze', wort='walze|roll|jahr')
def walze(e):          # Zahlenwalze eines alten Rechenwerks läuft weiter; den Raster meldet die Szene selbst
    d = max(.15, min(e.dauer or .3, .7)); a = (.0, .45, .78)[e.k % 3]
    with Klang(e.t, -8., 'Die Jahreszahl rollt weiter', e.x, None, 3.) as k: k.lage('walze1', 0., 0., a, min(d, 1.5 - a), .01, .06, .86, h=220, f=7000, zu=[(0, .6), (d * .4, 1.), (d, .8)]); luft(k, 'tuch', d * .45, -4., (e.x, e.x), 1., 120, 5000)
    if not bald(e.t + d, 'rasten', 'einrasten'): einrasten(SimpleNamespace(**{**vars(e), 't': e.t + d, 'was': 'rasten'}))
@zu('kalender_landet', 'kalender', wort='kalender|blatt')
def kalender(e):          # Kalenderblatt flattert heran und klatscht auf die Karte
    with Klang(e.t, -3., 'Das Kalenderblatt landet auf der Karte', e.x, 0., 6., kraft=3.) as k: luft(k, 'schwung', -.10, -4., (e.x + .2, e.x), 1.1, 90, 7000); k.lage('kalender2', 0., 0., .02, .6, .004, .3, 1., h=60, auf=True, vor=.03, satt=.4); k.lage('brief1', 0., -4., .16, .2, .002, .1, .9, h=150, auf=True, vor=.004); koerper(k, 0., -1., .95, .8); k.lage('karton1', 0., -2., 0., .4, .002, .2, 1., h=42, auf=True, vor=.004, satt=.7)
@zu('kalender_abgerissen', wort='abgerissen|abreissen')
def kalender_ab(e):          # ein Blatt vom Abreißkalender
    d = max(.3, e.dauer)
    with Klang(e.t, -5.5, 'Das Kalenderblatt wird abgerissen', e.x, None, 4.) as k: k.lage('riss1', -.02, 0., .44, .40, .02, .08, 1.04, h=140, f=11000, zug=(.1, e.x)); k.lage('kalender1', -.06, -5., .08, .52, .02, .12, 1., h=110, zug=(.1, e.x)); luft(k, 'schwung', d * .8, -3., (0, e.x), 1.2, 90, 7000)
@zu('stempel', wort='stempel|ungueltig|ungültig')
def stempel(e):          # roter Stempel: echter Stempel, darunter der Schlag auf den Schreibtisch
    with Klang(e.t, 5.5, 'Der rote Stempel UNGÜLTIG knallt auf die Karte', e.x, 0., 7., kraft=6.) as k:
        luft(k, 'schwung', -.07, -9., (0, 0), 1.3, 90, 6000); k.lage('stempel1', 0., 0., .04, .48, .001, .2, .90, h=90, auf=True, vor=.004, satt=.5, dicht=4.); k.lage('wucht3', 0., 0., 0., .9, .001, .5, .92, h=45, auf=True, vor=.004, satt=.5, dicht=4.); koerper(k, 0., 0., .80, 1.); k.lage('wucht1', .0, -4., 0., .6, .001, .35, .85, h=45, auf=True, vor=.004); wucht(k, r=1.2, d=1.)
@zu('stempel_hebt')
def stempel_hebt(e):          # das Gummi löst sich vom Plastik
    with Klang(e.t, -11., 'Der Stempel hebt wieder ab', e.x, None, 3.) as k: k.lage('stempel1', .03, 0., .13, .16, .01, .08, 1., h=150, f=7000); k.lage('loesen1', .02, -2., 0., .2, .004, .08, .8, h=150, f=7000); luft(k, 'tuch', e.dauer * .6, -2., (0, 0), .95, 100, 5000)

# ---- Szene 3: Brille ----
@zu('unscharf', wort='unscharf|verschwimm')
def unscharf(e):          # Kameraobjektiv fährt aus dem Fokus
    with Klang(e.t, -9.5, 'Das Bild verschwimmt', e.x, None, 3.) as k: k.lage('fokus2', 0., 0., .05, max(.30, min(.46, e.dauer + .1)), .01, .12, .82, h=250, f=6500)
@zu('scharf', wort='scharf|fokus')
def scharf(e):
    with Klang(e.t, -6., 'Das Bild klappt scharf', e.x, None, 3., kraft=1.) as k: k.lage('fokus1', -.03, 0., .0, min(.6, e.dauer + .05), .02, .12, .98, h=250, f=9000); k.lage('kamera1', e.dauer * .8, -3., .06, .2, .003, .1, .9, h=200, f=7500); luft(k, 'tuch', e.dauer * .5, -4., (0, 0), 1., 90, 6000)
@zu('brille_kommt', 'brille', wort='brille|buegel')
def brille(e):          # Bügel klappen auf, die Brille gleitet heran
    d = max(.3, e.dauer)
    with Klang(e.t, -7.5, 'Die Brille gleitet heran, die Bügel klappen auf', e.x, None, 4.) as k: k.lage('brille3', d * .30, 0., .10, .22, .002, .06, .95, h=250, f=11000, auf=True, vor=.01); k.lage('buegel1', d * .62, -2., .08, .30, .004, .10, .92, h=250, f=9000, auf=True, vor=.02); luft(k, 'tuch', d * .4, -3., (e.x + .3, 0), .9, 90, 6000)
    if not bald(e.t + d, 'brille_sitzt'): brille_sitzt(SimpleNamespace(**{**vars(e), 't': e.t + d, 'x': 0.}))
@zu('brille_sitzt', wort='aufsetzen')
def brille_sitzt(e):          # Lesebrille wird abgelegt
    with Klang(e.t, -3.5, 'Die Brille sitzt', e.x, 0., 6., kraft=2.) as k: k.lage('brille3', 0., 0., 1.56, .32, .001, .10, .95, h=120, f=11000, auf=True, vor=.004, satt=.3, dicht=4.); k.lage('brille1', 0., -9., .02, .35, .002, .18, .92, h=100, f=6000, auf=True, vor=.01, dicht=4.)
@zu('brille_ab')
def brille_ab(e):
    with Klang(e.t, -7.5, 'Die Brille geht wieder', e.x, .03, 3.) as k: k.lage('brille4', .03, 0., 1.50, .24, .001, .08, 1.06, h=200, f=10000, auf=True, vor=.004, dicht=4.); k.lage('buegel3', .03, -5., 0., .18, .002, .08, .92, h=250, f=8500, auf=True, vor=.02)
@zu('luftzug', wort='luft|wind|wisch')
def luftzug(e):          # sie zischt aus dem Bild
    with Klang(e.t, -7., 'und zischt aus dem Bild', e.x, None, 4.) as k: luft(k, 'schwung', e.dauer * .7, 0., (0, e.x), 1.3, 80, 8000, satt=.3); luft(k, 'wisch', e.dauer * .7, -2., (0, e.x), 1.2, 150, 9000)
@zu('zettel_klatscht', wort='zettel|klatsch|bussgeld|euro|geld')
def zettel(e):          # der Verwarnungszettel klatscht auf die Karte
    with Klang(e.t, 1., 'Der Zettel über 25 Euro klatscht auf die Karte', e.x, 0., 6., kraft=4.) as k: luft(k, 'wisch', -.07, -7., (-.7, 0), 1.2, 150, 9000); k.lage('wucht2', 0., 0., .03, .5, .001, .3, 1.1, h=70, auf=True, vor=.004, satt=.4, dicht=4.); k.lage('kalender2', 0., -1., .02, .5, .004, .25, 1.05, h=80, auf=True, vor=.01); k.lage('brief1', 0., -3., .16, .2, .001, .1, .85, h=150, auf=True, vor=.004); koerper(k, 0., 0., .95, .8)
@zu('kreuz', wort='kreuz|haken|ankreuz')
def kreuz(e):          # zwei Striche mit dem Kugelschreiber
    with Klang(e.t, -9., 'Ein Kreuz mit dem Kugelschreiber', e.x, None, 2.) as k: [k.lage('kreuz1', .17 * i - .01, -i, (.945, 1.255)[i], .19, .004, .04, 1.08 - .04 * i, h=150, f=10000) for i in (0, 1)]

# ---- Szene 4: Automatik ----
@zu('platte_schlaegt_auf', wort='platte')
def platte(e):          # die Schaltkulisse fällt schwer auf die Karte
    with Klang(e.t, -2., 'Die Schaltkulisse schlägt auf die Karte', e.x, 0., 7., kraft=3.) as k: luft(k, 'schwung', -.08, -7., (e.x, e.x), 1.1, 80, 6000); k.lage('hebel3', 0., -1., .02, .5, .002, .25, .85, h=70, auf=True, vor=.004, satt=.5, dicht=4.); k.lage('anschlag3', 0., -1., 0., .45, .001, .25, .78, h=80, f=9000, auf=True, vor=.004, dicht=4.); k.lage('wucht3', 0., -2., 0., .7, .001, .4, 1., h=50, auf=True, vor=.004, satt=.4); koerper(k, 0., 0., .85, .9)
@zu('gassen', wort='gasse|kulisse|schalt')
def gassen(e):          # Schalthebel in der Gasse, dazu Metall, das zusammenfährt
    d = max(.3, e.dauer)
    with Klang(e.t, -6., 'Die Gassen fahren zur geraden Gasse zusammen', e.x, None, 5., kraft=1.) as k: k.lage('gasse1', d * .46, -1., .28, .5, .02, .2, 1., h=60, auf=True, vor=.15, satt=.6); k.lage('platteschub2', 0., -7., .30, d, .08, .12, 1.1, h=120, f=6000, zu=tempo(d, .2, .35), zug=(e.x + .1, e.x)); k.lage('hebel1', d * .42, -3., .40, .3, .01, .12, 1.05, h=90, auf=True, vor=.05)
@zu('hebel', wort='knauf|hebel|gang')
def hebel(e):          # der Wählhebel gleitet durch die Gasse, den Raster meldet die Szene
    d = e.dauer
    with Klang(e.t, -8., 'Der Wählhebel gleitet durch die Gasse', e.x, None, 4.) as k: k.lage('hebel2', d * .5 - .12, 0., .05, .28, .02, .1, 1., h=80, f=6000, satt=.4)
    if not bald(e.t + d, 'einrasten'): einrasten(SimpleNamespace(**{**vars(e), 't': e.t + d, 'was': 'einrasten', 'szene': 4}))

# ---- Szene 5: Bus ----
@zu('bus_kommt', 'bus', wort='bus|faehrt|fährt')
def bus(e):          # kommt angefahren
    d = max(.6, e.dauer); gas = float(np.clip(next((q.t for q in ER if q.was in ('bus_gas', 'bus_vorbei') and q.t > e.t), e.t + d + .7) - e.t, d, d + 2.))          # bis zum Gasgeben brummt er im Leerlauf weiter
    with Klang(e.t, -4.5, 'Der Bus kommt angefahren und bremst', e.x, None, 9., dauer=True) as k: k.lage('busnah1', -.30, 0., 10.3, gas + .65, .40, .35, h=45, f=9000, satt=.2, lauf=[(0, 1.10), (.30 + d * .35, 1.08), (.30 + d, .74), (gas + .65, .70)], zu=[(0, .5), (.30 + d * .45, 1.), (.30 + d, .42), (gas + .65, .36)], zug=(-.9, .15))
    with Klang(e.t, -12., 'Fahrtwind des Busses', e.x, None, 4.) as k: luft(k, 'schwung', .25, 0., (-.8, 0), .85, 70, 5000)
@zu('bus_gas', 'bus_vorbei', wort='vorbei|gas|anfahr')
def vorbei(e):          # gibt Gas und zieht vorbei, lauteste Stelle auf der Mitte der Bewegung
    d = max(.6, e.dauer)
    with Klang(e.t, -4., 'Der leere Bus gibt Gas und fährt vorbei', e.x, None, 9., dauer=True) as k: k.lage('busgas1', -.12, 0., 29.1, d + .62, .15, .42, h=45, f=9000, satt=.25, lauf=[(0, .92), (d * .7, 1.16), (d + .62, 1.05)], zu=[(0, .45), (.12 + d * .65, 1.), (.12 + d, .62), (d + .62, .15)], zug=(-.1, .9)); k.lage('busnah1', d * .3, -4., 11.3, d * .7 + .5, .3, .4, 1., h=60, f=8000, zug=(.1, .9))
@zu('bremse', wort='tuer|tür|brems|druckluft|haelt')
def bremse(e):
    with Klang(e.t, -6., 'Druckluft an der Haltestelle', e.x, None, 3.) as k: k.lage('luft2', -.02, 0., .05, .62, .02, .30, 1., h=300, f=10000)
@zu('anzeige', wort='anzeige|leerfahrt|linie|umspring')
def anzeige(e):          # Klappanzeige
    d = max(.3, min(.8, e.dauer or .6))
    with Klang(e.t, -7., 'Die Anzeige klappt auf LEERFAHRT', e.x, None, 4., kraft=1.) as k: k.lage('anzeige1', 0., 0., .0, d, .003, .06, .72, h=180, f=6500, satt=.3); k.lage('walze2', 0., -4., 0., min(.37, d), .002, .1, .8, h=150, f=5000)
@zu('arme', wort='arm|winkt|leute|hand')
def arme(e):
    with Klang(e.t, -13., 'Die Wartenden bewegen die Arme', e.x, None, 4.) as k: luft(k, 'tuch', max(.1, e.dauer * .4), 0., (e.x, e.x), .9, 120, 5000)

# ---- Szene 6: offene Frage ----
@zu('zeile_heraus', wort='zeile')
def zeile(e):          # eine Lade fährt unter der 174 heraus
    d = e.dauer
    with Klang(e.t, -8., 'Die Antwortzeile fährt heraus', e.x, None, 5.) as k: k.lage('lade3', d * .42 - .18, 0., .04, .44, .03, .12, .95, h=70, f=8000, satt=.4); luft(k, 'tuch', d * .4, -6., (e.x, e.x), .9, 90, 5000)
@zu('laser', wort='laser|brenn|graviert')
def laser(e):          # jeder Buchstabe schlägt einzeln auf wie bei einer Schreibmaschine
    with Klang(e.t, -9.5 + (e.i % 2), f'Buchstabe {e.i + 1} schlägt auf', e.x, 0., 4.) as k: k.lage('schreib1', 0., 0., (.36, 1.16, 3.05, 3.80)[e.i % 4], .17, .001, .08, 1.04 - .03 * (e.i % 3), h=120, f=9000, auf=True, vor=.003, dicht=4.)
@zu('kopfschuetteln', wort='schuettel|wackel|nein')
def kopfschuetteln(e):          # die Zeile schüttelt den Kopf
    with Klang(e.t, -10., 'Die Zeile schüttelt den Kopf', e.x, None, 4.) as k: [luft(k, 'tuch', .05 + .14 * i, -2. * i, (e.x + .15 * (-1) ** i, e.x - .15 * (-1) ** i), 1.1 - .05 * i, 110, 5000) for i in (0, 1, 2)]; k.lage('ablage1', .05, -5., 0., .12, .002, .08, .85, h=200, f=5000, auf=True, vor=.004)
@zu('kommentar', wort='komment|feld|blase')
def kommentar(e):          # Plopp mit dem Mund, tiefer gestimmt, dazu ein weicher Aufsetzer
    with Klang(e.t, -5., 'Das Kommentarfeld springt auf', e.x, .0, 6., kraft=1.) as k: k.lage('kommentar2', 0., 0., 0., .20, .001, .10, .92, h=90, f=9000, auf=True, vor=.003); k.lage('kommentar1', .004, -5., 0., .25, .001, .12, .85, h=90, f=8000, auf=True, vor=.003); luft(k, 'tuch', .06, -12., (0, 0), 1.1)
TIPP = [.0, .15, .55, .71, 1.11, 1.50, 1.56, 1.79, 1.97, 2.37]          # Anschläge in der Aufnahme
@zu('tippen', wort='tipp|taste|buchstab|zeichen')
def tippen(e):          # ein Ereignis je Zeichen, oder eines mit Dauer: dann fünf Anschläge („174 =“)
    for i, q in enumerate([0.] if e.dauer < .3 else np.linspace(0, e.dauer, 6)[:-1]):
        with Klang(e.t + q, -10.5 + (i + e.i) % 2, 'Ein Zeichen wird getippt', e.x, 0., 4.) as k: k.lage('tippen1', 0., 0., TIPP[(i + e.i) % 10], .13, .001, .06, .95, h=150, f=6000, auf=True, vor=.004, dicht=4.)
@zu('knopf', wort='knopf|senden|druck')
def knopf(e):          # Senden: ein weicher Druckknopf
    with Klang(e.t, -7.5, 'Der Knopf zum Senden wird gedrückt', e.x, .02, 5.) as k: k.lage('hebel3', .02, 0., .02, .2, .001, .1, 1.15, h=150, f=7000, auf=True, vor=.004, satt=.3, dicht=4.); koerper(k, .02, -2., 1.15, .6)

# ==== Ereignisse abspielen ====
OHNE = {}; GERATEN = {}
for e in ER:
    g = REZEPT.get(e.was)
    if g is None and e.was in STILL: continue
    if g is None:
        t = next(((g_, n) for q, g_, n in STICH if q.search(e.was.lower())), None)
        if t is None: OHNE.setdefault(e.was, []).append(e.t); continue
        g, n = t; GERATEN.setdefault(f'{e.was} → {n}', []).append(e.t)
    g(e)
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): rund 0,5 s, 19 dB leiser
R = np.random.default_rng(7); n = int(.7 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .085)[:, None]; h[:int(.012 * SR)] = 0; h = band(h, 250, 6000); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-19 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Ausweichen vorbereiten: wirkliche Wortgrenzen, Sprachband ====
SP = (500, 4000); sb = lambda x: rund(lambda q: band(q, *SP), x); vq = glatt(np.concatenate([(sb(vo) ** 2).mean(1)] * 2), .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for j in range(1, len(WA)):          # wirklicher Wortanfang: Die Wortliste hinkt der Stimme oft 60 bis 200 ms hinterher, also zurückgehen, solange Tom schon klingt
    k, ab = int(WA[j] * SR), int(WORTE[j - 1][2] * SR)
    while k - 48 > ab and vq[k - 48] > laut * 10 ** -2: k -= 48
    WA[j] = k / SR
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):max(int(n * SR), int(w[2] * SR) + 1)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = SATZ['hook'][1] + .1
SPRICHT = np.zeros(N, bool); SPRICHT[np.concatenate(IX)] = True; SPRICHT &= vq[:N] > laut * .01

# ==== Musik: „Special Delivery“, fertig geschnitten von musik_schnitt.py ====
SCHUB = .145          # Die Schleife liegt so viel später als in musik.md: Dann fällt der dritte Schlag genau auf den Aufprall der 5 (1,19 s), und der letzte Schlag vor der Atempause (44,13 s) endet vor „Und die Hundertvierundsiebzig?“. Die Musik läuft im Kreis, deshalb kostet das Verschieben keinen Schnitt
MF = f'{D}/sfx/musik_delivery.48k.wav'
if not os.path.exists(MF) or os.path.getmtime(MF) < os.path.getmtime(f'{D}/musik_schnitt.py') - 86400: subprocess.run([sys.executable, f'{D}/musik_schnitt.py', 'delivery'], check=True)
mus = np.roll(s(MF).astype(float), int(SCHUB * SR), axis=0); assert len(mus) == N, 'Musikschleife hat nicht genau 52,36 s'; TAKT = L / 25; CA.clear()
mus = mus - (1 - lin(-8.)) * rund(lambda q: lp(q, 110), mus); mus = mus - (1 - lin(-4.)) * rund(lambda q: band(q, 700, 3200), mus)          # Sub-Bass 8 dB leiser, Platz für die Stimme
mi = mus.mean(1, keepdims=True); mus = mi + 1.5 * rund(lambda q: hp(q, 150), mus - mi) + rund(lambda q: lp(q, 150), mus - mi)          # über Kopfhörer etwas breiter, damit die Mitte der Stimme gehört; auf dem Handy bleibt alles gleich
ve = rund(lambda q: rms(q, .15)[:, None], vo)[:, 0]; sp = np.clip((dB(ve) - dB(ve.max()) + 34) / 12, 0, 1); DUCK = 5.; duck = rund(lambda q: lp(q, 3.2), sp[:, None]).clip(0, 1); mus = mus * lin(-DUCK * duck)          # weicht sanft um bis zu 5 dB, kommt in Pausen zurück
UNSCH = next(((a.t, b.t + max(.1, b.dauer)) for a in ER if re.search('unscharf|verschwimm', a.was) for b in ER if re.search('(^|_)scharf', b.was) and b.t > a.t), None)          # Solange das Bild hinter der Brille unscharf ist, klingt auch die Musik dumpf und geht mit dem Scharfstellen wieder auf
if UNSCH: dumpf = rund(lambda q: lp(q, 650), mus); z = np.interp(np.arange(N) / SR, [UNSCH[0], UNSCH[0] + .35, UNSCH[1] - .25, UNSCH[1]], [0, 1, 1, 0])[:, None]; mus = mus * (1 - z) + dumpf * 1.15 * z
ABS = [(n, a, b) for n, (a, b) in SATZ.items()]; PAUSE = ('offen', 'verrate'); ZIEL = 20.          # Abschnitte = Sätze. Die Atempause bleibt leise und wird nicht angehoben
teil = lambda a, b: np.where(SPRICHT & (np.arange(N) >= a * SR) & (np.arange(N) < (b + .2) * SR))[0]; TE = {n: teil(a, b) for n, a, b in ABS}; STU = {n: 0. for n in TE}; WM = np.zeros(len(WORTE))
def musikstufe():
    """Pegel der Musik in dB: je Abschnitt ein Wert mit weichem Übergang, dazu einzelne Wörter, unter denen sie weiter zurückgeht"""
    g = np.zeros(N); w = np.zeros(N)
    for j, (n, a, _) in enumerate(ABS): g[int(a * SR):int((ABS[j + 1][1] if j + 1 < len(ABS) else L) * SR)] = STU[n]
    g[:int(ABS[0][1] * SR)] = STU[ABS[-1][0]]
    for a, b, q in zip(WA, WB, WM): i = np.arange(int((a - .06) * SR), int((b + .04) * SR)) % N; w[i] = np.maximum(w[i], q)
    return rund(lambda q: lp(q, 1.2, 1), g[:, None]) - rund(lambda q: lp(q, 3.2, 1), w[:, None]).clip(0)
for _ in range(7):          # gemeinsam einmessen: Abschnitte auf ZIEL, leise Wörter mindestens 11 dB über der Musik
    mq = (sb(mus * lin(musikstufe())) ** 2).mean(1)
    for n, i in TE.items(): STU[n] = float(np.clip(STU[n] + 10 * np.log10(vq[i].mean() / mq[i].mean()) - ZIEL, -60, 60))
    grund = np.median([STU[n] for n in TE if n not in PAUSE])
    for n in TE: STU[n] = float(np.clip(STU[n], grund - 10, grund + (0. if n in PAUSE else 4.5)))
    WM = np.clip(WM + .8 * (11. - 10 * np.log10(VQ / np.array([mq[i].mean() for i in IX]))), 0, 8)
mus = mus * lin(musikstufe())

# ==== Mischung auf dem Ring ====
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht. Die Schläge mit „kraft“ dürfen der Stimme näher kommen
fx = np.tanh(fx / .70) * .70; fxroh = fx; u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; SU, SM, SO = sb(u), sb(m), sb(o)
SOLL = np.where(WA < EIN, 11., 12.5); NAH = np.zeros(len(WA))
for t, kr in KRAFT: NAH = np.maximum(NAH, np.where((WA < t + .30) & (WB > t - .05), kr, 0.)); NAH = np.maximum(NAH, np.where((WA < t - L + .30) & (WB > t - L - .05), kr, 0.))
SOLL = SOLL - NAH * .8; GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .015, .04); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, EIN, EIN + .4, L - .4, L - .3, L), (1, 1, 0, 0, 1, 1))[:, None]
def kurve():
    """Verlauf in dB, 1 ms Raster: je Wort sein Wert, in kurzen Lücken dazwischen ein gerader Übergang, in Pausen 0"""
    n = len(tm); g = np.zeros(n + 6000)
    for i in range(len(WA)):
        for j in (-1, 0, 1):
            p, q = (round((v + j * L) * 1000) + 3000 for v in (WA[i] - VORL[i], WB[i] + .005)); k = (i + 1) % len(WA); r = round((WA[k] - VORL[k] + (j + (k == 0)) * L) * 1000) + 3000
            if 0 < r - q < (90 if WA[i] < EIN else 280) and q > 0 and r < len(g): g[q:r] = np.minimum(g[q:r], np.linspace(GW[i], GW[k], r - q))
            if q > 0 and p < len(g): g[max(0, p):q] = np.minimum(g[max(0, p):q], GW[i])
    return sosfiltfilt(butter(2, 9, 'low', fs=1000, output='sos'), minimum_filter1d(g, 61))[3000:3000 + n]
def weichen(g): q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; return q(.45 - .15 * an[:, 0]), q(1.), q(.60 - .40 * an[:, 0])
for _ in range(14):
    g = kurve(); ku, km, ko_ = weichen(g); z = SU * ku + SM * km + SO * ko_; zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -24, 0)
# Der erste Augenblick der großen Schläge (rund 80 ms) kommt auch unter einem Wort fast ungedämpft durch, erst der Nachklang weicht aus: So behalten sie Kraft. Tiefe und Glanz immer, das Sprachband nur so weit, dass jedes Wort mindestens 5 dB (Sternstellen) oder 7 dB über dem Geräusch bleibt
g = kurve(); AUF = np.zeros((len(tm), 2)); G_ = [(t, kr) for t, kr in KRAFT if kr >= 2.5]; OFF = np.array([min(.75, .11 * kr + .1) for _, kr in G_]); FEN = np.array([np.interp((tm - t + L / 2) % L - L / 2, (-.012, -.004, .045, .11), (0, 1, 1, 0)) for t, _ in G_]); AUF[:, 1] = (OFF[:, None] * FEN).max(0)
TR = [[j for j in range(len(WA)) if any(WA[j] < t + o_ + .09 and WB[j] > t + o_ for o_ in (-L, 0, L))] for t, _ in G_]
for _ in range(6):
    AUF[:, 0] = (OFF[:, None] * FEN).max(0); ku, _, ko_ = weichen(g * (1 - AUF[:, 1])); km = weichen(g * (1 - AUF[:, 0]))[1]; zq = ((SU * ku + SM * km + SO * ko_) ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX]))
    for h_, (t, kr) in enumerate(G_):
        if TR[h_] and (w_ := min(ab[j] for j in TR[h_])) < (5 if kr >= 5 else 7) - .2: OFF[h_] = max(0., OFF[h_] - .06 * min(3., (5 if kr >= 5 else 7) - w_))
fxn = u * ku + m * km + o * ko_
# Dauerklänge (Motor des Busses): eigene Spur, weicht der Stimme langsam und gleichmäßig aus, damit sie nicht im Takt der Wörter pumpt. Im Sprachband im Mittel BETT dB unter der Stimme
BETT = 13.5; bq = (sb(bett) ** 2).mean(1); an_ = SPRICHT & (rms(bett, .1) > 1e-3)
if an_.any():
    bu, bo = rund(lambda q: lp(q, 300), bett), rund(lambda q: hp(q, 4600), bett); bm = bett - bu - bo; tb = rund(lambda q: lp(q, 1.6), sp[:, None]).clip(0, 1); BD = 0.
    for _ in range(12): BD = float(np.clip(BD + BETT - 10 * np.log10(vq[:N][an_].mean() / (sb(bu * lin(-.8 * BD * tb) + bm * lin(-BD * tb) + bo * lin(-.7 * BD * tb)) ** 2).mean(1)[an_].mean()), 0, 16))
    fxn = fxn + bu * lin(-.8 * BD * tb) + bm * lin(-BD * tb) + bo * lin(-.7 * BD * tb); fxroh = fxroh + bett
del u, m, o, z, zq, ku, km, ko_, SU, SM, SO, FEN
G = 8.; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
def ebu(datei_oder_kette): r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *datei_oder_kette, '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; return float(r[r.rindex('I:') + 2:].split()[0]), float(r[r.rindex('Peak:') + 5:].split()[0]), r
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/fuehrerschein_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{D}/mix_fuehrerschein_{kind}.flac'
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={VL}:end_sample={VL + N},asetpts=PTS-STARTPTS'
    for _ in range(8):                                      # Lautheit −14 LUFS einmessen (nur der Umlauf selbst)
        lu, tp, _r = ebu(['-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true'])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(f'mix_fuehrerschein_{kind}.flac: {lu:.1f} LUFS, Spitze {tp:.1f} dBTP, Verstärkung {G:.1f} dB')

# ==== Messwerte (immer) ====
fertig = {k: s(f'{D}/mix_fuehrerschein_{k}.flac') for k in ('music', 'nomusic')}
for k, x in fertig.items(): assert len(x) == N, f'{k}: {len(x)} statt {N} Samples'
fq = (sb(fxn) ** 2).mean(1); mq = (sb(mus) ** 2).mean(1); ges = lambda q, i=SPRICHT: 10 * np.log10(vq[:N][i].mean() / q[i].mean())
print(f'Länge {N} Samples = {KL(L)} s. Abstand zur Stimme im Sprachband, während Tom spricht: Musik {ges(mq):.1f} dB, Geräusche {ges(fq):.1f} dB')
print('je Abschnitt (Musik/Geräusche, dB unter der Stimme):'); zeile = []
for n, a, b in ABS: i = SPRICHT & (np.arange(N) >= a * SR) & (np.arange(N) < (b + .2) * SR); zeile.append(f'{n} {KL(a, 1)} s: {ges(mq, i):.1f}/{min(99, ges(fq, i)):.1f}')
print('  ' + ' · '.join(zeile)); pm = lambda a, b: 10 * np.log10(mq[int(a * SR):int(b * SR)].mean()); hm = lambda a, b: 10 * np.log10((rund(lambda q: hp(q, 60), mus)[int(a * SR):int(b * SR)] ** 2).mean())
print(f'Atempause der Musik: 44,15 bis 46,15 s {hm(44.15, 46.15) - hm(0, L):+.1f} dB gegen das Mittel des Films (Sprachband {pm(44.15, 46.15) - pm(0, L):+.1f} dB), danach 48,3 bis 52,3 s {hm(48.3, 52.3) - hm(0, L):+.1f} dB')
je = [(w[0], w[1], 10 * np.log10(VQ[j] / (fq[IX[j]].mean() + 1e-15)), 10 * np.log10(VQ[j] / (mq[IX[j]].mean() + 1e-15)), 10 * np.log10(VQ[j] / ((fq + mq)[IX[j]].mean() + 1e-15))) for j, w in enumerate(WORTE)]
print('Verdeckung je Wort (Stimme gegen Geräusche / Musik / beides, dB), die knappsten zwölf:'); print('  ' + ' · '.join(f'{w} {KL(a)}: {f:.0f}/{m:.0f}/{b:.0f}' for w, a, f, m, b in sorted(je, key=lambda q: q[4])[:12])); print('  Einstieg: ' + ' · '.join(f'{w} {f:.0f}/{m:.0f}/{b:.0f}' for w, a, f, m, b in je[:5]), f'| unter 8 dB: {sum(q[4] < 8 for q in je)} von {len(je)} Wörtern')
for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblicher Schritt im Umkreis von 0,1 s {st.mean():.5f}, größter {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, daneben höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')

# ==== Ausführliche Prüfung und Ablaufplan ====
if SCH:
    breit = rund(lambda q: rms(band(q, 200, 8000), .05)[:, None], fxn)[::480, 0] / VREF; T3 = lambda x: np.concatenate([x, x, x])
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(16 * SR), int(18 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):'); zl = []
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .06) * SR), int((t + .06) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); zl.append(f'{KL(t)} {FEHL[-1]:+.0f} ms {st[j] * 8.69:.0f} dB')
    print('  ' + ' · '.join(zl)); print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms'); print('Geräusche je halbe Sekunde (lautestes 50-ms-Stück, dB gegen das laute Zehntel der Stimme):', ' '.join(f'{KL(j / 2, 1)}:{dB(breit[j * 50:(j + 1) * 50].max()):.0f}' for j in range(int(L * 2))))
    sv = lambda x: rms(band(x, 200, 8000), .05)[::480]; ref = sv(vo); q = dB(sv(fertig['music']) / sv(vo + mus + fxn)); on = ref > np.percentile(ref, 90) * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    r = ebu(['-i', f'{D}/mix_fuehrerschein_music.flac', '-af', 'ebur128=peak=true']); print('fertige Datei:', ' '.join(r[2][r[2].rindex('Summary:'):].split())); mo = {round(float(t)): float(m_) for t, m_ in re.findall(r't: *([\d.]+) .*?M: *(-?[\d.]+)', r[2]) if abs(float(t) - round(float(t))) < .03}; print('  Lautheitsverlauf je Sekunde (LUFS, 400 ms):', ' '.join(f'{k}:{v:.0f}' for k, v in mo.items()))
    print('Musik je Takt über 250 Hz (dB gegen das Mittel):', ' '.join(f'{KL((j * TAKT + SCHUB) % L, 1)}:{10 * np.log10((h2[(np.arange(int(j * TAKT * SR), int((j + 1) * TAKT * SR)) + int(SCHUB * SR)) % N] ** 2).mean() / (h2 ** 2).mean()):+.0f}' for h2 in (rund(lambda q: hp(q, 250), mus),) for j in range(25)))
    open(f'{D}/mix_plan.tsv', 'w', encoding='utf-8', newline='\n').write('Zeit (s)\tBild\tDateien\tPegel (dB gegen die Stimme)\n' + ''.join(f'{KL(z[0])}\t{z[3]}\t{z[1].replace(chr(96), "")}\t{KL(z[2], 1)}\n' for z in sorted(PLAN, key=lambda z: z[0])))
if (z := next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--spuren=')), None)): np.savez(z, vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fxroh.astype(np.float32)); json.dump([(z_[0], z_[3], z_[2]) for z_ in sorted(PLAN, key=lambda z: z[0])], open(z[:-4] + '_plan.json', 'w', encoding='utf-8'), ensure_ascii=False)
if any(os.path.getmtime(f) > os.path.getmtime(f'{D}/ereignisse.json') for f in glob.glob(f'{D}/src/*.js')): print('!! Eine Szene ist neuer als ereignisse.json: node fuehrerschein/ereignisse.mjs noch einmal laufen lassen, dann neu mischen')
print(f'{len(ER)} Ereignisse, {len(PLAN)} Klänge; je Szene:', ', '.join(f'{k}: {sum(e.szene == k for e in ER)}' for k in range(1, 7)))
if GERATEN: print('ÜBER EIN STICHWORT ZUGEORDNET (bitte ein eigenes Rezept oder den Namen eintragen):', ' · '.join(f'{k} bei {", ".join(KL(t) for t in v)}' for k, v in GERATEN.items()))
if OHNE: print('!!! OHNE TON, unbekannte Ereignisnamen:', ' · '.join(f'{k} bei {", ".join(KL(t) for t in v)}' for k, v in OHNE.items()))
