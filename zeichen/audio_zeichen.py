# Ton „Geheime Zeichen auf der Straße“ (Nachtfahrt im Regen): nahtlose Schleife in Stereo (29 Takte bei 110 BPM = 63,273 s)
#   python audio_zeichen.py [-v] [--ereignisse datei.json]   → mix_zeichen_music.flac (mit Musik) und mix_zeichen_nomusic.flac (nur Stimme und Geräusche)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Vorher: node ereignisse.mjs (Bewegungen der Stationen → ereignisse.json) und node fahrt.mjs (Tempo der Kamera → fahrt.json). Fehlt beides, gilt der eigene Plan aus den Wortzeiten (PLANUNG).
# Abgleich: Meldet eine Station eine Klangart, gelten ihre Zeiten, sonst der Plan; was weder Plan noch Wörterliste kennt, bleibt stumm und wird gemeldet. AUS = {…} schaltet einzelne Klänge ab.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau, Ausweichen und Lautheit wie in ../steuern_popup/audio_popup.py. Quellen: SOUNDS.md.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{D}/ereignisse.json'
Q = {os.path.basename(f)[:-8]: f for o in (f'{W}/ohnesteuern', D) for f in glob.glob(f'{o}/sfx/*.48k.wav')}          # eigene Aufnahmen gehen vor
ANLAUT = float(sys.argv[sys.argv.index('--anlaut') + 1]) if '--anlaut' in sys.argv else 0.          # Sekunden, um die nur der erste Satz später gesprochen wird (0.1: Das „D“ von „Diesen“ liegt in stimme.flac rund 90 ms vor der Naht, beim ersten Abspielen fehlt es sonst)
AUS = set()          # z. B. {(5, 'ticken'), (0, 'folgen')}: (Station, Klangart) bleibt stumm

# ==== Zeiten ====
_z = open(f'{D}/src/zeit.js', encoding='utf-8').read(); SATZ = json.loads(re.search(r'SATZ = (\{.*?\});', _z, re.S)[1]); WORTE = json.loads(re.search(r'WORTE = (\[\[.*?\]\]);', _z, re.S)[1]); FOLGEN = json.loads(re.search(r'FOLGEN = (\[.*?\]);', _z)[1])
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]; TAKT = 240 / 110; SR = 48000; N = round(29 * TAKT * SR); L = N / SR
def wort(s, nr=0): return [a for w, a, b in WORTE if re.sub('[.,?!:]', '', w) == s][nr]
GRENZEN = [(1, B('brennt') - .9, B('blitz') - .5), (2, B('blitz') - .5, B('ring') - .4), (3, B('ring') - .4, B('karte') - .5), (4, B('karte') - .5, B('knopf') - .45), (5, B('knopf') - .45, B('pfeil') - .4), (6, B('pfeil') - .4, B('seltener') - .35), (7, B('seltener') - .35, B('brennt') - .9)]
def station(t): t %= L; return next((n for n, a, b in GRENZEN if a <= t < b), 1)

# ==== Eigener Plan: (Station, Klangart, Beginn, Ende oder None, Seite −1 … 1, Stärke) ====
W5 = [8.92 + i * .37 for i in range(5)]; AUSGEHEN = [wort('viel') + i * .15 for i in range(7)]
PLANUNG = [(1, 'diesel', B('brennt') - .6, L + 2.25, 0, 1), (1, 'druckluft', .06, None, 0, 1), (1, 'bremse', 1.35, 2.25, 0, .8), (1, 'ablueften', 2.41, 3.3, 0, 1), (1, 'x', wort('Wasser'), None, 0, 1), (1, 'tropfen', wort('Wasser', 1), wort('Wasser', 1) + 1.2, 0, 1), *[(1, 'lichtpunkt', t, None, -.3 + .15 * i, 1) for i, t in enumerate(W5)],
           (2, 'laeutewerk', 12.45, 15.6, .4, 1), (2, 'schranke_zu', 12.8, 14.0, .3, 1), (2, 'lichtakzent', wort('Blitz'), None, 0, .8), (2, 'summen', wort('fünfzehntausend'), 19.5, 0, 1), (2, 'bogen', wort('überspringen') + .03, 20.0, 0, 1), (2, 'funken', 20.0, 20.6, 0, .6), (2, 'zug', 20.45, 21.9, 0, 1),
           (3, 'ring', wort('Ring'), None, 0, 1), (3, 'fragezeichen', wort('verrate'), None, 0, 1), (3, 'tipp', wort('Kommentare'), None, 0, 1),
           (4, 'lichtakzent', wort('Schatzkarte'), None, 0, .7), (4, 'massband', 33.5, 34.1, 0, 1), (4, 'deckel', 34.2, None, 0, 1),
           (5, 'ticken', B('knopf') + .5, E('fuehlen') + .2, .1, 1), (5, 'taste', 37.6, None, .1, 1), (5, 'taste', 38.3, None, .1, .8), (5, 'gruen', wort('vibriert'), None, 0, 1), (5, 'vibration', wort('vibriert'), E('fuehlen') + .15, 0, 1),
           (6, 'lichtimpuls', wort('Pfeil', 1), 48.1, 0, 1), (6, 'warnblinker', B('saeule'), 51.0, .3, 1), (6, 'taste', 51.45, None, .1, 1), (6, 'freizeichen', 51.62, E('saeule') + .1, .1, 1),
           *[(7, 'saeule_aus', t, None, -.35 + .1 * i, 1) for i, t in enumerate(AUSGEHEN)], (7, 'flackern', wort('geprüft'), 57.5, 0, 1), (7, 'ring', wort('Ring', 1), None, 0, .7), (0, 'folgen', FOLGEN[0] + .06, None, .35, 1)]

# ==== Wörter der Stationen → Klangart (Umlaute aufgelöst, erste passende Zeile zählt; Stationen None = alle) ====
WOERTER = [(None, r'tropfen faellt|regen|rinne|aermel|stoff|jacke', 'stumm'), (None, r'kamera|schwenk|^fahrt', 'wischen'),
           ((1,), r'lichthupe', 'lichthupe'), ((1,), r'^x\b|tafel|x (spring|vor)|springt|schlag|klack', 'x'), ((1,), r'druckluft|luft', 'ablueften'), ((1,), r'brems', 'bremse'), ((1,), r'tankwand|oeffnet|fenster', 'tankwand'), ((1,), r'strahlrohr|schlauch|feuerwehr', 'strahlrohr'), ((1,), r'tropf|zisch|dampf|verpuff', 'tropfen'), ((1,), r'diesel|motor|laster|roll|anfahr|heran', 'diesel'), ((1,), r'punkt|klick|zeichen|licht', 'lichtpunkt'),
           ((2,), r'laeut|glock|bimmel', 'laeutewerk'), ((2,), r'schranke.*(oeff|auf|heb|hoch)', 'schranke_auf'), ((2,), r'schranke|baum', 'schranke_zu'), ((2,), r'lichtbogen|knall|ueberschlag|ueberspring', 'bogen'), (None, r'funk|knister|sprueh', 'funken'), ((2,), r'summ|brumm|spannung', 'summen'), ((2,), r'\bzug|wagen|lok', 'zug'),
           ((3,), r'blase|tipp|kommentar|schreib|taste|klick', 'tipp'), (None, r'fragez|glas|kling', 'fragezeichen'), ((7,), r'licht aus|erlisch|erloesch|relais|geht aus|saeule', 'saeule_aus'), ((3, 7), r'ring|scheinwerfer|aufleucht|licht', 'ring'),
           (None, r'wasser', 'rohrwasser'), ((4,), r'mass|mess|ratter|band', 'massband'), ((4,), r'deckel|hydrant|eisen', 'deckel'),
           ((5,), r'gruen|umspring', 'gruen'), ((5,), r'vibr|brumm|ruettel', 'vibration'), (None, r'blinker|warnblink', 'warnblinker'), ((5,), r'tick|ampelton|taktgeber|klopf', 'ticken'), (None, r'langstock|stock|taster', 'stock'), (None, r'zurueck', 'taste_zurueck'),
           (None, r'freiz|freiton|telefon|\bruf|waehl', 'freizeichen'), (None, r'klappe|tuer', 'klappe'), (None, r'taste|drueck|druck|knopf', 'taste'), ((5, 6), r'impuls|streif|komet|welle|lauflicht', 'lichtimpuls'),
           (None, r'flack', 'flackern'), (None, r'schritt|\bgeh|laeuft', 'schritt'), (None, r'\bauto|pkw|vorbei|wagen|transporter', 'auto'), (None, r'licht an$|klick|schalt|relais|\btick', 'klick'),
           (None, r'licht|leucht|blitz|strahl|glanz|schein|impuls', 'lichtakzent'), (None, r'rohr|metall|schild|kette|haken|helm', 'metall')]
glattwort = lambda s: s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
def lesen():
    try: roh = json.load(open(EDAT, encoding='utf-8'))
    except Exception as f: print('Ereignisse noch nicht lesbar, es gilt der eigene Plan:', EDAT, '–', type(f).__name__); return []
    out = []
    for e in roh:
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        z = lambda k, v: float(e[k]) if isinstance(e.get(k), (int, float)) and np.isfinite(e[k]) else v
        bis = z('bis', None); bis = (bis + L if bis is not None and bis < t - L / 2 else bis); bis = bis if bis is not None and bis > t + .02 else None; w = glattwort(f"{e.get('art', '')} {e.get('was', '')}").strip(); st = int(e.get('station') or station(t)); art = next((k for s, r, k in WOERTER if (s is None or st in s) and re.search(r, w)), None)
        if art == 'stumm': continue          # Regen liegt als Bett darunter, Kleines bleibt bewusst ohne Klang
        if art is None: print(f"kein Klang für „{e.get('art')}“ (Station {st}, {t:.2f} s), bleibt stumm"); continue
        out.append(dict(st=st, art=art, t=t, bis=bis, x=float(np.clip(z('x', 0.), -1, 1)), k=float(np.clip(z('staerke', 1.), .1, 1.5)), wort=str(e.get('art', '')), plan=False))
    return out
def abgleich(roh):
    """Meldet die Station eine Klangart, ersetzt sie die geplanten Einträge dieser Art; sonst bleibt der Plan"""
    gemeldet = {(e['st'], e['art']) for e in roh}; stationen = {e['st'] for e in roh}; ev = [dict(e) for e in roh if (e['st'], e['art']) not in AUS]
    for st, art, t, bis, x, k in PLANUNG:
        if (st, art) in gemeldet or (st, art) in AUS: continue
        if st in stationen and SCH: print(f'nur aus dem Plan (Station {st} meldet es nicht): {art} bei {t:.2f} s')
        ev.append(dict(st=st, art=art, t=t, bis=bis, x=x, k=k, wort=art, plan=True))
    for e in ev:          # das Freizeichen folgt der Taste derselben Station
        q = [f['t'] for f in ev if f['st'] == e['st'] and f['art'] == 'taste'] if e['art'] == 'freizeichen' and e['plan'] else []
        if q: e['t'] = max(q) + .18; e['bis'] = max(e['t'] + .5, e['bis'])
    for e in ev: e['t'], e['bis'] = (e['t'], e['bis']) if e['art'] == 'diesel' else (e['t'] % L, e['bis'] and e['t'] % L + e['bis'] - e['t'])
    return sorted(ev, key=lambda e: e['t'])
EV = abgleich(lesen())

# ==== Werkzeuge ====
CA = {}
def s(k):
    if k not in CA:
        if k not in Q and not os.path.exists(k): sys.exit(f'Aufnahme fehlt: {k} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs get <ID> <ordner>)')
        CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p): w = (p + 1) * np.pi / 4; return x * np.array([np.cos(w), np.sin(w)]) * 1.414          # Balance, die Breite der Aufnahme bleibt
def glatt(y, w):                                              # gleitendes Mittel über w Sekunden
    n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9)); lin = lambda d: 10 ** (np.asarray(d) / 20); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
T3 = lambda x: np.concatenate([x, x, x]); mid = lambda x: x[N:2 * N]; RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): nur Pegel und eine leichte Entzerrung ====
vo = s(f'{D}/voice/stimme.flac').copy(); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = rund(lambda q: hp(q, 65), vo); vo = vo - .16 * rund(lambda q: band(q, 180, 380), vo) + .13 * rund(lambda q: band(q, 2600, 5200), vo); vo *= .9 / np.abs(vo).max()
if ANLAUT:          # Satz eins liegt zwischen zwei Sprechpausen (Mitte der Pause vor der Naht und nach „löschen.“) und rückt als Ganzes
    a = round((E('brennt') + .20) * SR); b = N + round((E('laster') + .35) * SR); j = np.arange(a, b) % N; y = vo[j].copy(); r = int(.01 * SR); y[:r] *= np.linspace(0, 1, r)[:, None]; y[-r:] *= np.linspace(1, 0, r)[:, None]; vo[j] = 0; i = (np.arange(a, b) + round(ANLAUT * SR)) % N; vo[i] += y; WORTE = [[w, p + ANLAUT, q + ANLAUT] if p < E('laster') else [w, p, q] for w, p, q in WORTE]
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 3.5
def anschlag(x, bis=.6):
    """Beginn des Anschlags: erste Stelle, an der der Pegel (3 ms) 45 % des Höchstwerts erreicht"""
    e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens tief dB lauter"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=6.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel, was, x, sitz, tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, rueck=False, satt=0., tief=False, p=0., vor=.02):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf, auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), rueck = rückwärts, satt = Obertöne der Tiefe für kleine Lautsprecher, p = zusätzliche Seitenlage"""
        x = name if isinstance(name, np.ndarray) else s(name)[int(max(0, a) * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (38 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        if rueck: x = x[::-1]; v = len(x) / SR - v if auf else 0.
        x = fade(pan(x, float(np.clip(.42 * k.x + p, -.6, .6))), fi, fo)
        if zu is not None: x = x * (np.interp(np.arange(len(x)) / SR, *zip(*zu)) if isinstance(zu, list) else zu[:len(x)])[:, None]
        pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 14000), .05).max() + 1e-9); i = int(round((VOR + at - v) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name if isinstance(name, str) else getattr(k, 'quelle', '…'))
    def __exit__(k, *a):
        global fx
        if not k.n or a[0]: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]          # nur der benutzte Teil
        g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - VOR + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(q for n in k.n for q in n.split('|')[0].split('+'))) + '`', k.p, k.was)); k.sitz is not None and SITZ.append(((k.t + k.sitz) % L, k.was))
def lang(name, a, d, n, X=.12):
    """Ausschnitt so oft überblendet aneinandersetzen, bis n Sekunden voll sind; legt ihn als eigene Aufnahme ab"""
    k = f'{name}|{a}|{d}|{n:.2f}'
    if k not in CA:
        x = s(name)[int(a * SR):int((a + d) * SR)]; j = int(X * SR); b = np.linspace(0, 1, j)[:, None] ** .5; y = x
        while len(y) < n * SR: y = np.concatenate([y[:-j], y[-j:] * b[::-1] + x[:j] * b, x[j:]])
        CA[k] = y[:int(n * SR)]
    return k
def gleit(name, a, r):
    """Aufnahme ab a mit veränderlichem Tempo r (ein Wert je Sample) abspielen"""
    q = s(name); p = a * SR + np.concatenate([[0], np.cumsum(r)[:-1]]); i = np.arange(len(q)); return np.stack([np.interp(p, i, q[:, c]) for c in (0, 1)], 1)
def eben(x, w=.4): m = np.sqrt(glatt((x ** 2).mean(1), w) + 1e-12); return x / (m + .05 * m.max())[:, None]          # Pegelverlauf der Aufnahme herausrechnen, damit nur der eigene Verlauf gilt

# Vorrat je Geräusch: (Aufnahme, Beginn, Dauer); wechselt reihum, damit sich nichts hörbar wiederholt
V = {'lichtpunkt': [('schalt6', 2.36, .22), ('schalt6', 3.46, .24), ('schalt2', 1.03, .18), ('schalt1', .39, .26), ('schalt1', 1.66, .26)], 'relais': [('schalt5', .20, .16), ('schalt5', 1.03, .20), ('schalt5', 2.76, .22), ('schalt5', 4.72, .22), ('schalt5', 5.70, .18), ('schalt5', 7.08, .16)],
     'taste': [('taste1', .06, .30), ('taste1', 1.46, .32), ('taste1', 3.03, .28), ('taste1', 4.43, .32)], 'vorbei': [('vorbei5', 40.05), ('vorbei7', 60.90), ('vorbei5', 9.10), ('vorbei7', 71.60), ('vorbei5', 44.25), ('vorbei7', 70.15), ('vorbei5', 36.40), ('vorbei7', 67.70)],
     'stock': [('stock1', a, .22) for a in (4.75, 5.24, 7.40, 8.45, 10.05)]}
IDX = {}
glocke_ = lambda n, e=.45: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** e) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Bewegung: in der Mitte am schnellsten, dort am lautesten
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]

# ==== Tempo der Kamera: aus fahrt.json (node fahrt.mjs), sonst aus den Satzlücken ====
LUECKEN = [('fuenf', 'blitz', 1), ('volt', 'ring', 1), ('ring', 'karte', .5), ('karte', 'knopf', 1), ('fuehlen', 'pfeil', 1), ('saeule', 'seltener', 1), ('frage', 'brennt', 1)]; TA = np.arange(0, L, .02)
try: _f = json.load(open(f'{D}/fahrt.json', encoding='utf-8')); TEMPO = np.interp(TA, np.arange(len(_f['v'])) * _f['dt'], _f['v']); alt = [os.path.basename(p) for p in glob.glob(f'{D}/src/s*.js') if os.path.getmtime(p) > os.path.getmtime(f'{D}/fahrt.json')]; alt and print('Hinweis: fahrt.json ist älter als', ', '.join(alt), '→ node fahrt.mjs neu starten')
except Exception as f: print('fahrt.json fehlt, das Vorbeifahr-Rauschen richtet sich nach den Satzlücken'); TEMPO = np.zeros(len(TA)); [np.maximum(TEMPO, 45 * k * np.exp(-((TA - (E(a) + B(b)) / 2) / (.30 * (B(b) - E(a)) + .12)) ** 2), out=TEMPO) for a, b, k in LUECKEN]
def fahrten():
    """je Satzlücke die schnellste Stelle: (Zeit, Beginn, Ende, Tempo)"""
    q = np.convolve(np.r_[TEMPO[-8:], TEMPO, TEMPO[:8]], np.hanning(17) / 8, 'valid'); out = []
    for a, b, _ in LUECKEN:
        m = np.where((TA > E(a) - .55) & (TA < B(b) + .45))[0]; i = m[np.argmax(q[m])]; g = q > .35 * q[i]; l = r = i
        while l > m[0] and g[l - 1]: l -= 1
        while r < m[-1] and g[r + 1]: r += 1
        c = float((q[l:r + 1] * TA[l:r + 1]).sum() / q[l:r + 1].sum()); out.append((c, TA[l], TA[r], float(q[i])))
    return out
FAHRT = fahrten()

# ==== Das Vorbeifahr-Rauschen: Leitgeräusch zwischen den Stationen ====
for i, (t, a, b, v) in enumerate(FAHRT):
    if v < 6 or (0, 'fahrt') in AUS: print(f'langsames Stück bei {t:.2f} s ({v:.0f} m/s), kein Vorbeifahr-Rauschen'); continue
    n = float(np.clip((b - a) / 2, .28, .75)); q = nimm('vorbei'); r = 1.22 - .05 * (i % 3); pg = -9.5 + float(np.clip(10 * np.log10(v / 45), -7, 1)); sei = (-1) ** i
    with Klang(t, pg, f'Schnelles Stück zur nächsten Station: Reifen rauschen vorbei ({v:.0f} m/s)', tief=5.) as k:
        k.lage(q[0], -1.5 * n - .12, 0., q[1] - (1.5 * n + .12) * r, (3.4 * n + .24) * r, .02, .02, r, h=70, satt=.3, zu=[(0, 0), (.55 * n, .10), (1.5 * n + .12, 1.), (2.2 * n + .12, .45), (3.4 * n + .24, 0)])
        k.lage(lang('fahrt3', 8. + 6 * i, 5., 2.6 * n + .4), -1.3 * n - .2, -5., 0., 2.6 * n + .4, .02, .02, 1., h=140, f=7000, zu=[(0, 0), (1.3 * n + .2, 1.), (2.6 * n + .4, 0)], p=.12 * sei); k.lage('whoosh', -.30, -8., 0., .85, .05, .3, .9, h=50, satt=.6, p=-.15 * sei)

# ==== Ereignisse ====
PEGEL = dict(diesel=-3.5, gruen=-20., druckluft=-8., bremse=-10., ablueften=-8., lichthupe=-8., strahlrohr=-8., tankwand=-14., rohrwasser=-20., taste_zurueck=-20., wischen=-19., x=0., tropfen=-12., lichtpunkt=-18., laeutewerk=-15., schranke_zu=-12., schranke_auf=-20., summen=-18., bogen=-1.5, funken=-19., zug=-7., lichtakzent=-20., ring=-17., fragezeichen=-17., tipp=-18., massband=-12., deckel=-6., taste=-12., ticken=-24., vibration=-13., lichtimpuls=-17., warnblinker=-24., klappe=-17., freizeichen=-21., saeule_aus=-20., flackern=-21., auto=-20., schritt=-26., stock=-21., metall=-18., klick=-20., folgen=-20.)
NAME = dict(druckluft='Druckluftbremse zischt: Der Laster bremst', bremse='… Bremsen reiben, bis er steht', ablueften='… steht: Bremse lüftet ab', lichthupe='Lichthupe: zweimal Relais', strahlrohr='Feuerwehrfigur hebt das Strahlrohr', tankwand='Tankwand öffnet sich', rohrwasser='Wasser rauscht im Rohr', taste_zurueck='… Taste springt zurück', wischen='Kamera gleitet: Hauch Luft', x='Das X springt vor: Klacken und tiefer Schlag', tropfen='Tropfen zischt auf dem Metall', lichtpunkt='Lichtklick, Zeichen der Leiste', laeutewerk='Läutewerk', schranke_zu='Schranke senkt sich und liegt auf', schranke_auf='Schranke öffnet', summen='Oberleitung summt', bogen='Lichtbogen springt über: Knall', funken='Funken knistern nach', zug='Zug fährt durch', lichtakzent='Schild leuchtet auf', ring='Scheinwerfer trifft den Ring (Klang bleibt offen)', fragezeichen='Fragezeichen: Glasklingen', tipp='Tipp-Klick „Kommentare“', massband='Maßband rattert', deckel='Schwerer Eisendeckel', taste='Tastendruck', ticken='Ampel tickt, bei Grün schneller', vibration='Pfeil vibriert', lichtimpuls='Licht läuft entlang', warnblinker='Warnblinker', klappe='Klappe', freizeichen='Freizeichen (425 Hz wie in Deutschland)', saeule_aus='Säulenlicht geht aus: Relais', flackern='Lichter flackern', auto='Auto fährt vorbei', schritt='Schritte', stock='Langstock', metall='Metall', klick='Klick', folgen='Blase „Folgen“ erscheint (sehr leise)')
STAERKE = lambda k: float(np.clip(10 * np.log10(max(k, .1)), -7, 1.5))
def dichte(EV):
    """Weniger ist mehr: höchstens so viele gleiche Klänge, wie man einzeln wahrnimmt; Wiederholungen werden leiser. Bei ausgehenden Säulen zählen der erste, der letzte und dazwischen nur jeder mit genug Abstand."""
    MIN = dict(saeule_aus=.15, lichtpunkt=.12, lichtakzent=.6, klick=.25, metall=.4, funken=.3, schritt=.3, stock=.4, auto=.8, taste=.15, ring=.8, flackern=.12, wischen=.8); gut = []
    for e in EV:
        if e['art'] == 'klick' and any(abs(q['t'] - e['t']) < .12 for q in EV if q['art'] in ('taste', 'klappe', 'deckel', 'x', 'tipp')): continue          # das kräftigere Geräusch gehört schon zu dieser Bewegung
        g = [q for q in gut if q['art'] == e['art'] and q['st'] == e['st']]; letzter = not any(q['art'] == e['art'] and q['st'] == e['st'] and q['t'] > e['t'] for q in EV)
        if g and e['t'] - g[-1]['t'] < MIN.get(e['art'], 0):
            if e['art'] == 'saeule_aus' and letzter: gut.remove(g[-1])
            else: SCH and print(f"weggelassen (zu dicht): {e['t']:.2f} {e['wort']}"); continue
        e['nr'] = len(g); e['letzter'] = letzter; e['db'] = PEGEL.get(e['art'], -20.) + STAERKE(e['k']) - (2.5 if e['art'] == 'saeule_aus' and g and not letzter else 0) - (1. * min(4, len(g)) if e['art'] in ('lichtakzent', 'klick', 'metall', 'schritt', 'stock', 'auto') else 0); gut.append(e)
    return gut
def diesel(alle):
    """Der Tanklaster rollt heran und bremst: Motor und Reifen über die Naht hinweg, die Drehzahl sinkt bis zum Stillstand, danach Leerlauf, solange er im Bild ist"""
    kommt = [e['t'] - L for e in alle if e['t'] > L / 2]; steht = [e['bis'] % L for e in alle if e['bis'] and 1.2 < e['bis'] % L < 6]; halt = min(steht, default=2.25); t0 = float(np.clip(min(kommt, default=-2.3), -3.2, -1.4)); xs = alle[0]['x']
    t = np.arange(t0, halt + .35, 1 / SR); br = ss(0, halt, t); r = 1.04 - .32 * br; nah = ss(t0, -.05, t); laut = lin(-23 * (1 - nah) ** 1.25 - 2. * ss(.35, halt * .7, t) - 6. * ss(halt * .65, halt + .3, t))
    x = eben(gleit('laster3', 6.9, r)); y = eben(gleit('laster2', 12.7, r)); z = eben(gleit('laster6', 2.4, 1.05 - .35 * br), .8); w = ss(-1.9, -.1, t)[:, None]; roll = np.clip(1 - np.maximum(t, 0) / halt, 0, 1) ** .8
    M = lambda q: q / (rms(band(q, 200, 14000), .05).max() + 1e-9); x, y, z = M(x), M(y), M(z); q = x + .75 * y; q = lp(q, 700) * (1 - w) * 1.2 + q * w; x = q * laut[:, None] + .85 * z * (laut * roll)[:, None]
    with Klang(0., -3.5, 'Schwerer Diesel rollt heran und bremst, über die Naht hinweg', xs, None, 5., halt + 2) as k: k.quelle = 'laster3+laster2+laster6'; k.lage(x, t0, 0., fi=.5, fo=.45, tief=True, satt=.8)
    ende = min((q[1] for q in FAHRT if q[1] > halt + 2), default=10.) - .4; ende = min(ende, E('fuenf') - 1.2); n = ende - halt + .4
    with Klang(halt - .35, -22., '… Leerlauf, solange der Laster im Bild steht', xs, None, 7., n + 1) as k: k.lage(lang('laster4', 53.4, 8., n, .6), 0., 0., 0., n, .5, 2.2, .96, h=45, satt=.6)
def spiel(e):
    t, bis, x, art, k_, db, nr = (e[q] for q in ('t', 'bis', 'x', 'art', 'k', 'db', 'nr')); d = bis - t if bis else None; S = lambda sitz=None, tief=4., pl=0., was=None, nach=6., t_=None: Klang(t if t_ is None else t_, db + pl, was or NAME.get(art, art) + (f' („{e["wort"]}“)' if not e['plan'] and art in ('lichtakzent', 'lichtimpuls', 'klick', 'wischen', 'metall', 'auto', 'stock') else ''), x, sitz, tief, nach)
    if art == 'diesel':
        if nr == 0: diesel([q for q in EV if q['art'] == 'diesel'])
    elif art == 'druckluft':          # Bremse greift
        with S(0. if t > .02 else None) as k: k.lage('luft1', 0., 0., .02, 1.35, .003, .5, 1., h=90, auf=True, zu=[(0, 1.), (.25, .7), (1.3, .25)]); k.lage('luftbremse2', .02, -6., .13, .5, .003, .2, .95, h=80, auf=True, satt=.3); k.lage('schlag2', 0., -8., 1.90, .4, .002, .2, .85, auf=True, satt=.5)
    elif art == 'bremse':
        n = min(max(d or .9, .5), 1.4)
        with S(None) as k: k.lage(lang('luftbremse2', .84, 1.0, n + .15, .1), -.05, 0., 0., n + .15, .15, .2, .95, h=200, zu=[(0, .4), (.75 * n, 1.), (n + .1, .5)])
    elif art == 'ablueften':          # setzt unter dem X an und zischt erst in der Sprechpause richtig
        n = max(E('laster') - t, .1)
        with S(None) as k: k.lage('luft2', 0., -1., 2.93, 1.0 + n, .003, .3, .97, h=110, f=12000, auf=True, zu=[(0, .5), (n, .6), (1. + n, .2)]); k.lage('luft1', n, 0., .02, 1.0, .02, .5, 1.05, h=150, f=12000); k.lage('schlag2', n, -9., 3.85, .4, .002, .2, .9, auf=True, satt=.5)
    elif art == 'lichthupe':          # zweimal aufblenden
        with S(None, 0.) as k: [(k.lage('schalt5', q, -1. * j, (.20, 1.03)[j], .14, .001, .06, .8, auf=True, h=150, f=8000), k.lage('licht1', q, -4. - j, 9.72, .4, .002, .25, 1.1, auf=True, h=90, f=3000, satt=.4)) for j, q in enumerate((0., .34))]
    elif art == 'strahlrohr':
        with S(None, 4.) as k: k.lage('klappe2', .0, 0., .02, .42, .01, .2, .8, h=120, satt=.3); k.lage('stock1', .12, -4., 10.80, .4, .05, .2, .8, h=200, f=6000); k.lage('klappe1', .36, -3., 2.18, .32, .01, .15, .9, auf=True, h=150)
    elif art == 'tankwand':
        n = min(max(d or .6, .4), 1.2)
        with S(None, 4.) as k: k.lage('deckel2', 0., 0., 5.15, .75, .05, .2, max(.75, min(1.3, .75 / n)), h=110, satt=.3); k.lage('tor1', n * .85, -2., 1.10, .7, .002, .5, .8, auf=True, h=90)
    elif art == 'x':
        m = -STAERKE(k_) if nr == 0 else -7.
        with S(0., 6., pl=m if nr == 0 else m - STAERKE(k_)) as k:
            k.lage('gatter', 0., 0., .04, .85, .001, .5, 1.05, h=90, auf=True); k.lage('schlag1', 0., 1., 4.83, .75, .001, .4, .86, tief=True, auf=True, satt=.9); k.lage('schalt3', 0., -3., .02, .5, .001, .3, .8, auf=True, h=150); k.lage('licht1', .004, -5., 3.40, 1.6, .002, 1.1, .92, h=70, auf=True, satt=.4)
            if nr == 0: k.lage('whoosh', -.36, -9., 0., .42, .08, .03, 1., h=60, satt=.5)
    elif art == 'tropfen':
        n = min(max(d or 1., .7), 1.6)
        with S(0.) as k: k.lage('zisch7', 0., 0., .02, .36, .002, .15, 1., auf=True, h=200, f=12000); k.lage('zisch5', .03, -2.5, .10, n, .02, n * .65, 1.08, h=400, f=13000, zu=[(0, 1.), (.35 * n, .55), (n, .12)]); k.lage('taste2', 0., -9., .22, .12, .001, .06, 1.5, auf=True)
    elif art == 'lichtpunkt':
        v = nimm('lichtpunkt'); r = 1. + .06 * nr
        with S(0., 0., pl=2. * e['letzter']) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .12, r, auf=True, h=250, f=9000); k.lage('glas1', 0., -7., 1.19, .8, .004, .45, (1.146, 1.363, 1.530, 1.819, 2.292)[nr % 5], h=700, f=7000, auf=True)
    elif art == 'laeutewerk':          # meldet den Bahnübergang und tritt dann hinter die Stimme zurück, statt bis zum Zug durchzuläuten
        n = min(d or 3., 3.4); g = [(0, .5), (.35, 1.), (1.5, .8), (n, .0)]
        with S(None, 0., nach=n + 1) as k: k.lage('laeut5', 0., 0., 2.9, n, .12, .8, .97, h=500, f=7500, zu=g)
    elif art == 'schranke_zu':
        n = d or 1.1
        with S(n, 5., nach=n + 3) as k: k.lage(lang('motor1', .05, 1.5, n * .55, .2), 0., -8., 0., n * .55, .12, .15, .55, h=110, f=1800); k.lage('tor1', n, 0., 1.10, 1.1, .003, .7, .92, auf=True, h=80, satt=.4); k.lage('schlag2', n, -3., 5.05, .45, .002, .25, .95, auf=True, tief=True, satt=.6)
    elif art == 'schranke_auf':
        n = min(d or .6, 1.2)
        with S(None) as k: k.lage('tor1', 0., 0., .72, .35, .01, .2, 1.05, auf=True, h=100); k.lage(lang('motor1', .05, 1.5, n * .6, .2), .05, -7., 0., n * .6, .08, .2, .6, h=110, f=1800)
    elif art == 'summen':
        n = min(max(d or 1.5, .5), 5.)
        with S(None, 3., nach=n + 2) as k: k.lage(lang('summ2', 74., 20., n), 0., 0., 0., n, min(.5, n / 3), .06, 1., h=80, f=5000, satt=.5, zu=[(0, .25), (.6 * n, .6), (n, 1.)]); k.lage(lang('bogen5', 13.5, 4.5, n), 0., -7., 0., n, .3, .04, 1., h=900, zu=[(0, .15), (.7 * n, .5), (n, 1.)])
    elif art == 'bogen':
        n = min(max(d or .5, .35), 1.)
        with S(0., 5.) as k: k.lage('knall2', 0., 0., .47, .75, .001, .35, 1.02, auf=True, h=70, satt=.5, vor=.004); k.lage('kristall', 0., -7., .02, .12, .001, .06, 1.3, auf=True, h=1500, vor=.004); k.lage('schlag1', 0., -1., 2.85, .6, .001, .35, .95, tief=True, auf=True, satt=.7, vor=.004); k.lage('bogen4', 0., -5., .08, n + .3, .002, .3, 1., auf=True, h=60, zu=[(0, 1.), (n * .7, .6), (n + .3, 0)]); k.lage('knall4', .16, -5., .31, .5, .01, .3, 1.1, h=300)
    elif art == 'funken':
        n = min(max(d or .5, .25), 1.6)
        with S(None) as k: k.lage('bogen5', 0., 0., 3.98, n, .01, n * .7, 1., h=700, zu=[(0, 1.), (n, .15)]); k.lage('bogen5', .05, -4., 8.3, n, .02, n * .5, 1.1, h=900)
    elif art == 'zug':
        a, z = t, bis or t + 1.6; z = min(max(z, a + 1.1), a + 3.); n = z - a; h0 = min(.55, .35 * n)          # an: Zug schießt ins Bild, ab: letzter Wagen vorbei
        with S(None, 6., nach=n + 3) as k: k.lage('zug1', h0 - .75, 0., 7.65, n - h0 + .95, .25, .3, 1.06, h=45, satt=.5, zu=[(0, .05), (.45, .35), (.75, 1.), (n - h0 + .85, 1.)]); k.lage('zug1', n - .30, -.5, 13.45, 1.6, .25, .9, 1., h=45, satt=.4, zu=[(0, 1.), (.4, .8), (.8, .25), (1.6, 0)]); k.lage('zug3', h0 - .4, -3., 6.0, n + .3, .3, .7, 1.05, h=40, f=3000, tief=True, satt=.6)
    elif art in ('ring', 'lichtakzent'):          # weiches Anschwellen, wenn der Scheinwerfer trifft; beim Ring zusätzlich ein angeriebenes Glas, das offen stehen bleibt
        with S(None, 2.) as k:
            k.lage('licht1', -.02, -3. if art == 'ring' else 0., 6.42, 1.3, .03, 1.0, 1.12, h=140, f=3500, auf=True); k.lage('fahrt3', -.22, -6., 30., .6, .18, .35, 1., h=1800, f=9000)
            if art == 'ring': k.lage('glas3', -.12, 0., .95, 1.55, .30, 1.0, .872, h=300, zu=[(0, .3), (.4, 1.), (1.7, .2)]); k.lage('glas3', -.05, -7., 2.0, 1.4, .35, .9, 1.307, h=300, p=.25)
    elif art == 'fragezeichen':
        with S(0., 0.) as k: k.lage('glas1', 0., 0., 1.19, 1.15, .001, .9, 1.146, auf=True, h=500, f=9000); k.lage('glas2', 0., -5., .01, 1.5, .002, 1.2, 1.163, auf=True, h=400, f=8000, p=-.15); k.lage('glas1', .17, -4., 2.37, 1.1, .001, .85, 1.53, auf=True, h=600, f=10000, p=.22)
    elif art == 'tipp':
        d = d if re.search('tipp|schreib', glattwort(e['wort'])) and d else 0; m = int(np.clip(round(d / .14), 1, 5))          # ein Klick; nur wenn die Station Tippen meldet, mehrere
        with S(0., 0.) as k: [k.lage('clicks', q, -1.5 * (j % 2), (0., .57)[j % 2], .055, .001, .02, .9 + .05 * (j % 3), auf=True, h=200, f=8000) for j, q in enumerate(np.linspace(0, d or 0, m))]
    elif art == 'massband':
        n = min(max(d or .6, .35), 2.)
        with S(None, 2.) as k: k.lage(lang('mass1', 4.62, .62, n, .05), 0., 0., 0., n, .02, .04, 1.05, h=180); k.lage('mass5', 0., -4., .10, min(.55, n), .03, .1, 1., h=200); k.lage('mass6', n - .02, 1., .10, .10, .002, .06, .9, auf=True, satt=.3)
    elif art == 'deckel':          # hebt sich mit einem Klang aus dem Rahmen und schlägt satt auf; mit bis = Klappweg sitzt der Schlag am Ende
        if nr > 0: db -= 5.
        n = d if d and d < .9 else 0.
        with Klang(t + n, db, NAME[art], x, 0., 6.) as k:
            k.lage('deckel3', 0., 0., 0., .75, .001, .45, .90, auf=True, h=70, satt=.4); k.lage('deckel2', 0., -2., 5.98, .5, .001, .3, .85, auf=True, tief=True, satt=.6); k.lage('schlag1', 0., -3., 3.84, .5, .001, .3, .9, tief=True, auf=True, satt=.6)
            if n: k.lage('deckel4', -n, -5., 1.82, .4, .002, .2, 1.05, auf=True, h=90); k.lage('deckel2', -n, -10., 5.30, n, .05, .05, 1., h=150)
    elif art == 'rohrwasser':
        n = min(max(d or .8, .4), 1.5)
        with S(None, 4.) as k: k.lage(lang('wasserdruck', .5, 1.2, n + .3, .2), 0., 0., 0., n + .3, .2, .4, .8, h=120, f=2500, satt=.3)
    elif art == 'taste':
        v = nimm('taste')
        with S(0., 3.) as k: k.lage(v[0], 0., 0., v[1], v[2], .001, .12, .82, auf=True, h=80, satt=.4); k.lage('schlag2', 0., -10., 7.80, .2, .001, .12, 1.5, auf=True, satt=.3)
    elif art == 'taste_zurueck':
        with S(0., 0.) as k: k.lage('taste1', 0., 0., 1.62, .10, .001, .05, .95, auf=True, h=200)
    elif art == 'wischen':          # ruhige Kamerabewegung: nur ein Hauch Luft
        n = min(max(d or .8, .5), 2.4)
        with S(None, 2., nach=n + 2) as k: k.lage(lang('fahrt3', 20. + 5 * nr, 5., n + .2), -.05, 0., 0., n + .2, .05, .05, 1., h=350, f=5000, zu=glocke_(n + .2)); k.lage('whoosh', .5 * n - .35, -3., 0., .85, .05, .3, 1., h=70, satt=.4)
    elif art == 'ticken':          # langsam bei Rot, schnell ab Grün
        gr = next((q['t'] for q in EV if q['st'] == e['st'] and q['art'] == 'gruen'), next((q['t'] for q in EV if q['st'] == e['st'] and q['art'] == 'vibration'), None)); z = min(bis or t + 8., E('fuehlen') + .3); q = list(np.arange(t, (gr or z) - .2, 1.)); g = list(np.arange(gr, z, .22)) if gr else []; n = z - t
        for w, l, m in ((q, 0., 'Ampel tickt langsam (Rot)'), (g, 4., 'Ampel tickt schnell (Grün)')):
            if not w: continue
            with Klang(w[0], db + l, m, x, 0., 0., w[-1] - w[0] + 1) as k: [k.lage('ampel1', a - w[0], -1. * (j % 2) - (2.5 if l == 0 and j > 3 else 0) - 7 * (a > z - .3), (1., 7.02, 9.02, 13.02)[j % 4] - .03, .16, .001, .08, 1., auf=True, h=300, f=6000) for j, a in enumerate(w)]
    elif art == 'gruen': pass          # steuert nur das Ticken
    elif art == 'vibration':
        n = min(max(d or .8, .3), 1.6)
        with S(None, 6.) as k: k.lage(lang('vib2', .80, .85, n, .05), 0., 0., 0., n, .02, .06, 1., h=70, f=4000, satt=.5); k.lage(lang('vib3', .35, .8, n, .08), 0., -6., 0., n, .03, .08, .9, h=150, f=6000)
    elif art == 'lichtimpuls':
        n = min(max(d or .9, .4), 2.4)
        with S(None, 2., nach=n + 2) as k: k.lage('licht1', 0., -3., 9.72, .9, .01, .7, 1.25, h=160, f=4000, auf=True); k.lage(lang('fahrt3', 40., 6., n + .3), -.05, 0., 0., n + .3, .15, .3, 1., h=1200, f=8000, zu=[(0, .3), (.3 * n, 1.), (n + .3, .1)]); k.lage('whoosh', 0., -3., 1.5, .85, .05, .3, max(.6, .85 / n), h=80, satt=.4)
    elif art == 'warnblinker':
        n = min(max(d or .3, .3), 4.)          # ohne bis: ein einzelnes Blinken (an, aus)
        with S(None, 0., nach=n + 1) as k: k.lage(lang('blink2', 1.96, 2.92, n, .02), 0., 0., 0., n, .01, .5, 1., h=250, f=6500, zu=[(0, 1.), (1.2, .7), (n, .4)])
    elif art == 'klappe':
        with S(0., 3.) as k: k.lage('klappe2', 0., 0., .02, .4, .003, .2, .9, auf=True, h=120, satt=.3); k.lage('klappe1', 0., -4., .78, .3, .003, .2, 1., auf=True, h=200)
    elif art == 'freizeichen':
        n = min(max(d or .8, .3), 1.)          # deutscher Freiton: eine Sekunde an, vier Sekunden Pause
        with S(None, 0.) as k: k.lage(lang('frei1', .74, .5, n, .05), 0., 0., 0., n, .012, .02, 1., h=300, f=3400)
    elif art == 'saeule_aus':
        v = nimm('relais')
        with S(0., 2.) as k:
            k.lage(v[0], 0., 0., v[1], v[2], .001, .08, 1. - .035 * min(nr, 7), auf=True, h=160, f=7000)
            if nr == 0 or e['letzter']: k.lage('schalt4', 0., -5., .05, .9, .002, .7, .85, auf=True, h=120, f=3500)
    elif art == 'flackern':
        n = min(max(d or .24, .2), 2.2); a = 5.6 if d else (1.62, 3.40, 5.88, 6.60, 9.05, 10.52, 13.10)[nr % 7]          # ohne bis: ein kurzes Zucken
        with S(None, 2., nach=n + 1) as k: k.lage(lang('flack1', a, 2.4, n), 0., 0., 0., n, .02 if not d else .08, .08 if not d else .25, 1., h=220, f=6500)
    elif art == 'auto':
        with S(None, 3.) as k: q = nimm('vorbei'); n = min(max(d or 1.6, .8), 3.); k.lage(q[0], 0., 0., q[1] - n / 2, n, n * .4, n * .5, 1., h=100, f=6000)
    elif art == 'schritt':
        n = min(d or .4, 3.); w = np.arange(0, max(n, .1), .55)
        with S(None, 2., nach=n + 1) as k: [k.lage('schlag2', a, -1.5 * (j % 2), (.68, 2.52)[j % 2], .16, .002, .1, 1.7, auf=True, h=120, f=2500) for j, a in enumerate(w)]
    elif art == 'stock':
        w = np.arange(0, max(min(d or .1, 3.), .1), .62)
        with S(None, 0., nach=4) as k: [k.lage(v[0], a, -1.5 * (j % 2), v[1], v[2], .001, .1, 1.1, auf=True, h=300, f=7000) for j, a in enumerate(w) for v in (nimm('stock'),)]; 'schritt' in e['wort'] and [k.lage('schlag2', a + .3, -6., (.68, 2.52)[j % 2], .16, .002, .1, 1.7, auf=True, h=120, f=2500) for j, a in enumerate(w)]
    elif art == 'metall':
        with S(0., 3.) as k: k.lage('klappe2', 0., 0., .02, .3, .002, .2, .8, auf=True, h=150)
    elif art == 'folgen':
        with S(None, 0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)
    else:
        v = nimm('lichtpunkt')
        with S(0., 0.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .1, .95, auf=True, h=200, f=8000)
GUT = dichte(EV)
for e in GUT:
    try: spiel(e)
    except Exception as f: print(f"ACHTUNG: {e['t']:.2f} {e['art']} ließ sich nicht vertonen: {f!r}")
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): 0,5 s, 19 dB leiser, wie der Nachhall einer nassen Straße
R = np.random.default_rng(7); n = int(.6 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .11)[:, None]; h[:int(.018 * SR)] = 0; h = band(h, 160, 3600); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-19 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Bett: leiser Regen und Reifen auf nasser Straße, durchgehend und über die Naht hinweg; das Rollen folgt dem Tempo der Kamera ====
def schleife(name, a, X=1.5): q = s(name)[int(a * SR):]; j = int(X * SR); y = q[j:j + N].copy(); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); return y          # das Ende läuft in den Vorlauf des Anfangs über
PB = lambda x, d: x * VREF * lin(d) / np.sqrt((band(x, 200, 14000) ** 2).mean()); tt = np.arange(N) / SR; gang = np.interp(tt, TA, np.convolve(np.r_[TEMPO[-15:], TEMPO, TEMPO[:15]], np.hanning(31) / 15, 'valid'), period=L)
REGEN = PB(rund(lambda q: hp(q, 180), schleife('regen1', 12.)), -29.); REIFEN = PB(rund(lambda q: lp(hp(q, 110), 7000), schleife('fahrt1', 4.)), -33.) * lin(9 * np.clip(gang / 40, 0, 1) ** .7)[:, None]; ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]; bett = (REGEN + REIFEN) * duck          # Bett und Musik weichen der Stimme sanft um bis zu 5 dB

# ==== Musik „Displaced“, taktgenau aus der Aufnahme gesetzt (Takte ab 0): 20–23 ohne Bassschlag unter dem Laster, ab 24 (8,73 s, „Fünf Zeichen kommen noch“) mit Schlag, die Atempause 39 zweimal von 24,0 bis 28,4 s unter „Das verrate ich dir nicht …“, danach 40–55 ====
mu = s('musik'); FOLGE = [20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 39, 39, *range(40, 56)]; assert len(FOLGE) == 29; X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * TAKT * SR); mus = np.zeros((N, 2))
for i, m in enumerate(FOLGE):
    a, b = tk(i), tk(i + 1) if i < 28 else N; mus[a:b] = mu[tk(m):tk(m) + b - a]; nx = FOLGE[(i + 1) % 29]
    if nx != m + 1: mus[b - X:b] = mus[b - X:b] * np.cos(ko) + mu[tk(nx) - X:tk(nx)] * np.sin(ko)          # Schnitt genau auf der Eins, 45 ms davor überblendet

# ==== Mischung auf dem Ring ====
SP = (500, 4000); fx = np.tanh(fx / .62) * .62          # sanft gesättigt, damit einzelne Spitzen den Begrenzer nicht auf die Stimme drücken
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht
u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO, SBT = sb(u), sb(m), sb(o), sb(bett); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = E('laster') + .1; VQ = np.where(WA < EIN, VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ); SOLL = np.where(WA < 1.2, 6., np.where(WA < EIN, 6.5, 10.5)); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, E('laster'), E('laster') + .4, L - .3, L), (1, 1, 0, 0, 1))[:, None]
def kurve():
    """Verlauf in dB, 1 ms Raster: je Wort sein Wert, in kurzen Lücken dazwischen ein gerader Übergang, in Pausen 0"""
    n = len(tm); g = np.zeros(n + 6000)
    for i in range(len(WA)):
        for j in (-1, 0, 1):
            p, q = (round((v + j * L) * 1000) + 3000 for v in (WA[i] - VORL[i], WB[i] + .005)); k = (i + 1) % len(WA); r = round((WA[k] - VORL[k] + (j + (k == 0)) * L) * 1000) + 3000
            if 0 < r - q < 280 and q > 0 and r < len(g): g[q:r] = np.minimum(g[q:r], np.linspace(GW[i], GW[k], r - q))
            if q > 0 and p < len(g): g[max(0, p):q] = np.minimum(g[max(0, p):q], GW[i])
    return sosfiltfilt(butter(2, 9, 'low', fs=1000, output='sos'), minimum_filter1d(g, 61))[3000:3000 + n]
for _ in range(12):
    g = kurve(); q = lambda e: np.interp(np.arange(N), np.arange(len(tm)) * 48, 10 ** (g * e / 20))[:, None]; ku, km, ko_ = q(.45 * (1 - an[:, 0])), q(1.), q(.60 - .3 * an[:, 0]); z = SU * ku + SM * km + SO * ko_ + SBT; zq = (z ** 2).mean(1); ab = 10 * np.log10(VQ / np.array([zq[i].mean() + 1e-15 for i in IX])); fehlt = SOLL - ab; GW = np.clip(GW - np.where(fehlt > -.3, (fehlt + .4) * 1.15, np.where(fehlt < -1.5, .6 * (fehlt + 1.), 0.)), -26, 0)
fxn = u * ku + m * km + o * ko_ + bett
msh = mus - .6 * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
m_hi = np.sqrt(np.mean((hoch(msh) * duck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck * v_hi / m_hi * 10 ** (-22 / 20)
G = 8.7; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/zeichen_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{D}/mix_zeichen_{kind}.flac'
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={VL}:end_sample={VL + N},asetpts=PTS-STARTPTS'
    for _ in range(6):                                      # Lautheit −14 LUFS einmessen (nur der Umlauf selbst)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rund(lambda q: rms(band(q, *SP), .05)[:, None], x)[::480, 0]; a, f_, u = sp(vo), sp(fxn), sp(mus); ref = np.percentile(a, 90); breit = rund(lambda q: rms(band(q, 200, 8000), .05)[:, None], fxn)[::480, 0] / VREF
    fertig = {k: s(f'{D}/mix_zeichen_{k}.flac') for k in ('music', 'nomusic')}; print(sum(not e['plan'] for e in EV), 'Ereignisse aus dem Bild,', sum(e['plan'] for e in EV), 'aus dem Plan,', len(GUT), 'gespielt; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N); print('Schnelle Stücke:', ', '.join(f'{KL(t)} s ({v:.0f} m/s)' for t, _, _, v in FAHRT))
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(41 * SR), int(43 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    if FEHL: print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz)
    fq = (sb(fxn) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]
    i = np.concatenate([IX[k] for k in np.where(WA < EIN)[0]]); i = i[vq[i] > laut * .01]; print('Erste 3 s: Geräusche', round(float(10 * np.log10(vq[i].mean() / fq[i].mean())), 1), 'dB unter der Stimme (500–4000 Hz, nur gesprochene Stellen)'); print('Abstand Stimme zu Geräuschen je Wort (dB), erste 3 s:', ', '.join(f'{w} {d:.0f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:12]), '| unter 9 dB:', sum(d < 9 for _, d, t in WL if t >= EIN), '| unter 5 dB am Anfang:', sum(d < 5 for _, d, t in WL if t < EIN))
    # 3. Verlauf
    top = []; b2 = breit.copy()
    for _ in range(9): j = int(np.argmax(b2)); top.append((j / 100, dB(breit[j]))); b2[max(0, j - 40):j + 40] = 0
    print('Lauteste Stellen der Geräusche (dB gegen das laute Zehntel der Stimme):', ', '.join(f'{KL(t)} s {v:+.1f}' for t, v in top)); print('Geräusche je Sekunde (lautestes 50-ms-Stück):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); print('Stärkste Ausweichbewegung im Sprachband:', round(float(g.min()), 1), 'dB; Bett allein (Median, 200–8000 Hz):', round(float(np.median(dB(rms(band(bett, 200, 8000), .05)[::480] / VREF))), 1), 'dB')
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB'); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % 29]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % 29] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; print('\n'.join(zeilen)); f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/zeichen_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), bett=bett.astype(np.float32))
