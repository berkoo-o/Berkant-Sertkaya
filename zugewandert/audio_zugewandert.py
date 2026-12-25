# Ton „Deutschland ohne Zugewanderte“ (Leere Garderobe): nahtlose Schleife in Stereo (28 Takte bei 110 BPM = 61,091 s)
#   python audio_zugewandert.py [-v] [--ereignisse datei.json]   → mix_zugewandert_music.flac (mit Musik) und mix_zugewandert_nomusic.flac (nur Stimme und Geräusche)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Vorher: node zugewandert/ereignisse.mjs (Bewegungen der Abschnitte → ereignisse.json) und node zugewandert/fahrt.mjs (jedes einzelne Stück und das Tempo der Kamera → fahrt.json). Fehlt beides, gilt der eigene Plan (PLANUNG, TEILE).
# Abgleich: Meldet ein Abschnitt eine Klangart, gelten seine Zeiten, sonst der Plan. Jedes sichtbar gleitende Stück bekommt Haken und Stoff nach fahrt.json, auch wenn es kein Ereignis dazu gibt. Unbekanntes bleibt stumm und wird gemeldet. AUS = {…} schaltet Klänge ab.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau, Ausweichen und Lautheit wie in ../zeichen/audio_zeichen.py. Quellen: SOUNDS.md.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{D}/ereignisse.json'
Q = {os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/ohnesteuern/sfx/*.48k.wav')}; Q.update({'z_' + os.path.basename(f)[:-8]: f for f in glob.glob(f'{W}/zeichen/sfx/*.48k.wav')}); Q.update({os.path.basename(f)[:-8]: f for f in glob.glob(f'{D}/sfx/*.48k.wav')})          # eigene Aufnahmen gehen vor, z_… kommt aus zeichen/sfx
if 'musik' not in Q: Q['musik'] = next(iter(glob.glob(f'{W}/gruene/sfx/music_displaced.48k.wav')), '')
AUS = set()          # z. B. {(9, 'waage'), (0, 'folgen')}: (Abschnitt, Klangart) bleibt stumm

# ==== Zeiten ====
_z = open(f'{D}/src/zeit.js', encoding='utf-8').read(); SATZ = json.loads(re.search(r'SATZ = (\{.*?\});', _z, re.S)[1]); WORTE = json.loads(re.search(r'WORTE = (\[\[.*?\]\]);', _z, re.S)[1]); FOLGEN = json.loads(re.search(r'FOLGEN = (\[.*?\]);', _z)[1])
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]; TAKT = 240 / 110; SR = 48000; N = round(28 * TAKT * SR); L = N / SR
def wort(s, nr=0): return [a for w, a, b in WORTE if re.sub('[.,?!:]', '', w) == s][nr]
GRENZEN = [(1, B('loop') - 2., B('klinik') + 2.), (2, B('klinik') + 2., E('fuenfte') + .2), (3, E('fuenfte') + .2, E('aerzte') + .3), (4, E('aerzte') + .3, E('reinigung') + .3), (5, E('reinigung') + .3, E('strasse') + .3), (6, E('strasse') + .3, E('kunden') + .3), (7, E('kunden') + .3, E('wohnungen') + .3), (8, E('wohnungen') + .3, E('beitraege') + .4), (9, E('beitraege') + .4, B('loop') - 2.)]
def station(t): t %= L; return next((n for n, a, b in GRENZEN if a <= t < b), 1)

# ==== Eigener Plan: (Abschnitt, Klangart, Beginn, Ende oder None, Seite −1 … 1, Stärke) ====
PLANUNG = [(1, 'kamera', 3.4, 4.2, .3, .5), (1, 'stethoskop', 3.55, None, .3, 1), (2, 'heft', wort('deutschem') - .12, wort('deutschem') + .68, 0, .8), (3, 'schiebetuer', wort('gehen') - .22, wort('auf') + .42, 0, 1), (4, 'lampe', B('op') + .12, B('op') + .62, -.2, .8), (4, 'mopp', wort('dann', 1) + .5, None, .3, .6), (5, 'tacho', wort('stehen') - .22, wort('stehen') + .5, 0, .9), (6, 'beben', wort('zusammen') + .05, wort('zusammen') + 1.8, 0, .9),
           *[(7, 'schluessel_haken', t, None, x, .8) for t, x in ((33.546, -.31), (33.966, .31), (34.286, 0), (34.526, .31))], (7, 'schluessel_vor', wort('viel') - .22, wort('viel') + .78, 0, .8), (8, 'muenzen', wort('Milliarden') - .05, wort('Milliarden') + 1.3, -.4, .8), (8, 'muenzen', wort('verliert') - .05, wort('verliert') + 1.3, 0, .8),
           (9, 'waage', B('bilanz'), E('oekonomen'), 0, .3), *[(9, 'papier', wort(w) + .02, None, x, .8) for w, x in (('Geld', -.4), ('bringt', .4), ('streiten', -.4), ('streiten', .4))], (1, 'haken', L - .17, None, 0, .8), (0, 'folgen', FOLGEN[0] + .06, None, .35, 1)]
# gleitende Stücke, falls fahrt.json fehlt: (Abschnitt, Stoff, Beginn, Dauer, Zahl, Abstand, Seite von, Seite bis)
TEILE = [(1, 'w1_1', .1, 1., 5, .035, 0, .6), (2, 'mantel', wort('Fünfte') - .06, 1.25, 2, .1, .2, 1), (3, 'kittel', wort('vierte') - .1, 1.15, 1, 0, .55, 1), (4, 'kasack', wort('sechs') - .12, 1.05, 6, .055, 0, .5), (5, 'jacke', wort('Fahrer') - .08, 1.15, 4, .07, .4, 1), (6, 'hemd', wort('Patienten') - .1, 1.05, 1, 0, -.6, -1), (6, 'tasche', wort('Kunden') - .06, 1.1, 1, 0, -.15, -1), (6, 'schluessel', wort('Mieter') - .06, 1., 1, 0, .3, -1), (8, 'mantel', wort('Zweite') - .06, 1.35, 1, 0, .1, 1), (8, 'w8_1', wort('neun') - .1, .95, 9, .14, 0, .4)]

# ==== Wörter der Abschnitte → Klangart (Umlaute aufgelöst, erste passende Zeile zählt) ====
WOERTER = [(r'stumm', 'stumm'), (r'gleit|abgleit|stueck|kleid', 'gleiten'), (r'schluessel_?(vor|nach)', 'schluessel_vor'), (r'schluessel.*(haken|haeng|zurueck)', 'schluessel_haken'), (r'schluessel', 'gleiten'), (r'beben|klirr|zitter', 'beben'), (r'haken|buegel', 'haken'), (r'fahrt|kamera|schwenk', 'kamera'), (r'stethos', 'stethoskop'), (r'heft|\bpass|reisepass', 'heft'),
           (r'schiebetuer|\btuer', 'schiebetuer'), (r'lampe|leuchte|\blicht', 'lampe'), (r'mopp|wisch|stiel', 'mopp'), (r'tacho|nadel|motor', 'tacho'), (r'muenz|geld', 'muenzen'), (r'papier|buendel', 'papier'), (r'waage|pendel', 'waage'), (r'blase|folgen', 'folgen'), (r'schild|tafel|klapp', 'schild'), (r'klick|schalt|taste|spender', 'klick')]
glattwort = lambda s: s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss').replace(' ', '_')
def lesen():
    try: roh = json.load(open(EDAT, encoding='utf-8'))
    except Exception as f: print('Ereignisse noch nicht lesbar, es gilt der eigene Plan:', EDAT, '–', type(f).__name__); return []
    out = []
    for e in roh:
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        z = lambda k, v: float(e[k]) if isinstance(e.get(k), (int, float)) and np.isfinite(e[k]) else v
        bis = z('bis', None); bis = (bis + L if bis is not None and bis < t - L / 2 else bis); bis = bis if bis is not None and bis > t + .02 else None; w = glattwort(str(e.get('art', ''))); st = int(e.get('station') or station(t)); art = next((k for r, k in WOERTER if re.search(r, w)), None)
        if art == 'stumm': continue
        if art is None: print(f"kein Klang für „{e.get('art')}“ (Abschnitt {st}, {t:.2f} s), bleibt stumm"); continue
        out.append(dict(st=st, art=art, t=t % L, bis=bis and t % L + bis - t, x=float(np.clip(z('x', 0.), -1, 1)), k=float(np.clip(z('staerke', 1.), .1, 1.5)), wort=w, plan=False))
    return out
def abgleich(roh):
    """Meldet der Abschnitt eine Klangart, ersetzt sie die geplanten Einträge dieser Art; sonst bleibt der Plan"""
    gemeldet = {(e['st'], e['art']) for e in roh}; stationen = {e['st'] for e in roh}; ev = [dict(e) for e in roh if (e['st'], e['art']) not in AUS]
    for st, art, t, bis, x, k in PLANUNG:
        if (st, art) in gemeldet or (st, art) in AUS: continue
        if st in stationen and SCH: print(f'nur aus dem Plan (Abschnitt {st} meldet es nicht): {art} bei {t:.2f} s')
        ev.append(dict(st=st, art=art, t=t % L, bis=bis and t % L + bis - t, x=x, k=k, wort=art, plan=True))
    return sorted(ev, key=lambda e: e['t'])
EV = abgleich(lesen())
try:
    FA = json.load(open(f'{D}/fahrt.json', encoding='utf-8')); alt = [os.path.basename(p) for p in glob.glob(f'{D}/src/*.js') if os.path.basename(p) != 'ov.js' and os.path.getmtime(p) > os.path.getmtime(f'{D}/fahrt.json')]; alt and print('Hinweis: fahrt.json ist älter als', ', '.join(alt), '→ node zugewandert/fahrt.mjs neu starten')
    STUECKE = [dict(q, x=q['x'] or 0., x1=q['x1'] or 0.) for q in FA['stuecke'] if q['sicht'] and q['los'] is not None]; STOSS = [q for q in FA['stoss'] if q['sicht']]; TEMPO = (np.arange(len(FA['v'])) * FA['dt'], np.array(FA['v']))
except Exception as f:
    print('fahrt.json fehlt (', type(f).__name__, '), Stücke und Fahrten kommen aus dem Plan'); STUECKE = [dict(station=st, name=n, art='ab', t=t + i * ab, d=d, x=x, x1=x1, los=t + i * ab + .117 * d, aus=t + i * ab + .78 * d, ein=None) for st, n, t, d, z, ab, x, x1 in TEILE for i in range(z)] + [dict(station=1, name='w1_1', art='zu', t=wort('stell') - .06 + i * .03, d=.577, x=.4 - .2 * i, x1=1., los=0, aus=None, ein=wort('stell') + .03 * i) for i in range(5)]
    STOSS = []; TA = np.arange(0, L, .02); TEMPO = (TA, sum(2.5 * np.exp(-((TA - t) / .22) ** 2) for t in (4.94, 10.70, 16.06, 21.46, 24.16, 32.34, 37.18, 49.28)))

# ==== Werkzeuge ====
CA = {}
def s(k):
    if k not in CA:
        if k not in Q and not os.path.exists(k): sys.exit(f'Aufnahme fehlt: {k} (Nummer in SOUNDS.md, laden mit node kit/epidemic.mjs get <ID> <ordner>)')
        CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)          # float32 spart Speicher, gerechnet wird mit Ausschnitten in float64
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p): w = (np.asarray(p) + 1) * np.pi / 4; return x * np.stack([np.cos(w), np.sin(w)], -1) * 1.414          # Balance, fest oder als Verlauf je Sample
def glatt(y, w):                                              # gleitendes Mittel über w Sekunden
    n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9)); lin = lambda d: 10 ** (np.asarray(d) / 20); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
T3 = lambda x: np.concatenate([x, x, x]); RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): nur Pegel und eine leichte Entzerrung ====
vo = s(f'{D}/voice/stimme.flac').astype(float); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = rund(lambda q: hp(q, 65), vo); vo = vo - .16 * rund(lambda q: band(q, 180, 380), vo) + .13 * rund(lambda q: band(q, 2600, 5200), vo); vo *= .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 3.5
def anschlag(x, bis=.6):
    """Beginn des Anschlags: erste Stelle, an der der Pegel (3 ms) 45 % des Höchstwerts erreicht"""
    e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens tief dB lauter"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=6.): k.t, k.p, k.was, k.x, k.sitz, k.tief = t, pegel, was, x, sitz if sitz is None or isinstance(sitz, list) else [sitz], tief; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, satt=0., tief=False, p=0., vor=.02, zug=None, dicht=0.):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf, auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), satt = Obertöne der Tiefe für kleine Lautsprecher, p = zusätzliche Seitenlage, zug = (Seite am Anfang, am Ende), dicht = Spitzen auf das so Vielfache des 50-ms-Pegels runden"""
        x = name if isinstance(name, np.ndarray) else s(name)[int(max(0, a) * SR):int((a + d) * SR)].astype(float); x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (38 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        x = fade(pan(x, np.clip(np.linspace(*zug, len(x)) * .5 if zug else .42 * k.x + p, -.6, .6)), fi, fo)
        if zu is not None: x = x * (np.interp(np.arange(len(x)) / SR, *zip(*zu)) if isinstance(zu, list) else zu[:len(x)])[:, None]
        pad = np.zeros((2400, 2)); m = lambda x: rms((lambda y: y if tief else band(y, 200, 14000))(np.concatenate([pad, x, pad])), .05).max() + 1e-9
        if dicht: g = dicht * m(x); x = np.tanh(x / g) * g
        x = x * 10 ** (db / 20) / m(x); i = int(round((VOR + at - v) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name if isinstance(name, str) else getattr(k, 'quelle', '…'))
    def __exit__(k, *a):
        global fx
        if not k.n or a[0]: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]          # nur der benutzte Teil
        g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - VOR + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(q for n in k.n for q in n.split('|')[0].split('+'))) + '`', k.p, k.was)); SITZ.extend(((k.t + q) % L, k.was) for q in k.sitz or [])
def lang(name, a, d, n, X=.12, flach=0.):
    """Ausschnitt so oft überblendet aneinandersetzen, bis n Sekunden voll sind (flach = Pegelverlauf der Aufnahme über so viele Sekunden einebnen); legt ihn als eigene Aufnahme ab"""
    k = f'{name}|{a}|{d}|{n:.2f}|{flach}'
    if k not in CA:
        x = s(name)[int(a * SR):int((a + d) * SR)].astype(float); x = eben(x, flach) if flach else x; j = int(X * SR); b = np.linspace(0, 1, j)[:, None] ** .5; y = x
        while len(y) < n * SR: y = np.concatenate([y[:-j], y[-j:] * b[::-1] + x[:j] * b, x[j:]])
        CA[k] = y[:int(n * SR)]
    return k
def gleit(name, a, r):
    """Aufnahme ab a mit veränderlichem Tempo r (ein Wert je Sample) abspielen"""
    q = s(name); p = a * SR + np.concatenate([[0], np.cumsum(r)[:-1]]); i = np.arange(len(q)); return np.stack([np.interp(p, i, q[:, c]) for c in (0, 1)], 1)
def eben(x, w=.4): m = np.sqrt(glatt((x ** 2).mean(1), w) + 1e-12); return x / (m + .05 * m.max())[:, None]          # Pegelverlauf der Aufnahme herausrechnen, damit nur der eigene Verlauf gilt
glocke_ = lambda n, e=.45: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** e) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Bewegung: in der Mitte am schnellsten, dort am lautesten

# Vorrat, wechselt reihum, damit sich nichts hörbar wiederholt. Haken: (Aufnahme, Beginn, Dauer, Tonhöhe) · Stoff: (Aufnahme, Beginn, lauteste Stelle, Ende)
V = {'haken_kraeftig': [('buegel9', .53, .22, .86), ('buegel6', .94, .20, .92), ('buegel10', .03, .40, .84), ('buegel5', 1.13, .20, .80), ('buegel9', .97, .16, .90)], 'haken': [('buegel5', 2.70, .16, .92), ('buegel11', .51, .20, .92), ('buegel9', 4.82, .16, .96), ('buegel6', .94, .18, 1.0), ('buegel5', 3.00, .20, 1.0), ('buegel8', 2.69, .14, .84), ('buegel9', 3.52, .18, .94), ('buegel5', .88, .18, .96), ('buegel9', .26, .20, 1.0), ('buegel10', .03, .30, .94)],
     'haken_zu': [('buegel6', .94, .20, .84), ('buegel9', .53, .22, .80), ('buegel11', .51, .20, .82), ('buegel5', 1.13, .20, .76), ('buegel10', .03, .50, .80)], 'schleifen': [('buegel12', .02, .42), ('buegel3', .30, .42), ('buegel4', 1.10, .42), ('buegel3', .72, .42)],
     'schwer': [('vorhang1', .18, .54, .98), ('mantel1', 1.05, 1.43, 1.62), ('jacke1', 3.55, 4.00, 4.25), ('stoff3', .80, 1.13, 1.45), ('jacke1', 1.05, 1.32, 1.55), ('stoff2', .90, 1.30, 1.52)], 'leicht': [('vorhang2', .08, .49, .70), ('stoff6', .05, .52, .66), ('stoff7', 1.62, 1.95, 2.60), ('stoff6', 1.58, 2.10, 2.36), ('stoff12', .05, .52, .76), ('stoff6', 3.10, 3.64, 3.86), ('stoff5', 1.55, 2.27, 2.55), ('stoff7', 3.36, 3.90, 4.45)],
     'luft': [('stoff8', 4.75, 5.28, 5.50), ('stoff11', 1.35, 1.60, 1.90), ('stoff11', .20, .52, .85), ('stoff8', 6.30, 6.66, 7.05), ('stoff11', 5.10, 5.38, 5.70), ('stoff11', 3.25, 3.50, 3.80)], 'schluessel_haken': [('schluessel1', 1.38, .36), ('schluessel4', .0, .34), ('schluessel1', .84, .24), ('schluessel3', .0, .45)], 'papier': [('papier2', .10, .40), ('papier1', .11, .42)]}
IDX = {}
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
STAERKE = lambda k: float(np.clip(10 * np.log10(max(k, .1)), -7, 1.5))
def stoff(k, sorte, an, spitze, ab, db, zug, h=130, f=None, satt=0.):
    """Stoffrauschen, dessen lauteste Stelle auf „spitze“ sitzt (dort ist das Stück am schnellsten); alle Zeiten neben k.t"""
    n, a, m, z = nimm(sorte); r = float(np.clip((m - a) / max(.08, spitze - an), .72, 1.3)); v = min(m - a, (spitze - an) * r); d = min(z, m + max(.12, ab - spitze) * r) - m + v; k.lage(n, spitze - v / r, db, m - v, d, min(.12, .5 * v / r), min(.22, .6 * (d - v) / r), r, zug=zug, h=h, f=f, satt=satt)

# ==== Luft bei den schnellen Fahrten von Abschnitt zu Abschnitt ====
def fahrten():
    """zusammenhängende schnelle Stücke der Kamerafahrt: (Zeit der Mitte, Beginn, Ende, höchstes Tempo in Bildbreiten je Sekunde)"""
    ta, v = TEMPO; q = np.r_[0, (v > .6).astype(int), 0]; j = np.where(np.diff(q))[0].reshape(-1, 2); return [(float((v[a:b] ** 2 * ta[a:b]).sum() / (v[a:b] ** 2).sum()), float(ta[a]), float(ta[b - 1]), float(v[a:b].max())) for a, b in j if v[a:b].max() > 1.2]
FAHRT = fahrten()
for i, (t, a, b, v) in enumerate(FAHRT):
    if (0, 'fahrt') in AUS: break
    n = float(np.clip(b - a, .5, 1.1)); sei = (-1) ** i
    with Klang(t, -19. + float(np.clip(12 * np.log10(v / 2.5), -5, 1)), f'Fahrt zum nächsten Bild: Hauch Luft ({v:.1f} Bildbreiten/s)', tief=5.) as k:
        k.lage('z_whoosh', -.30 / .8, 0., (0., 1.50)[i % 2], .9, .06, .35, .8, h=60, f=5000, satt=.5, zug=(.5 * sei, -.5 * sei)); q = V['luft'][(i * 2 + 1) % 6]; k.lage(q[0], -(q[2] - q[1]) / .8, -4., q[1], q[3] - q[1], .1, .2, .8, h=150, f=6000, zug=(.7 * sei, -.7 * sei))

# ==== Gleitende Stücke: Haken schabt und klickt, Stoff rauscht am lautesten, wo das Stück am schnellsten ist ====
def gruppen():
    """Stücke eines Abschnitts, die dicht aufeinander folgen, bilden zusammen eine Bewegung"""
    g = []
    for q in sorted((q for q in STUECKE if (q['station'], 'gleiten') not in AUS), key=lambda q: q['t']):
        if g and g[-1][-1]['station'] == q['station'] and g[-1][-1]['art'] == q['art'] and q['t'] - g[-1][-1]['t'] < .3 and not re.search('hemd|tasche|schluessel', q['name']): g[-1].append(q)
        else: g.append([q])
    return g
def sorte_von(q): n = q['name']; return 'schwer' if re.search(r'mantel|jacke|blouson|werk|sakko|robe|braun|beige|w1_(11|33|20)|w8_[1346]$', n) else 'leicht'
def gleiten(g):
    st, zu, m = g[0]['station'], g[0]['art'] == 'zu', len(g); ev = next((e for e in EV if e['art'] == 'gleiten' and e['st'] == st and abs(e['t'] - g[0]['t']) < .6), None); staerke = STAERKE(ev['k']) if ev else -1.
    if zu:          # zurück an den Haken: Stoff schwingt herein, dann setzen die Bügel auf
        t0 = g[0]['t']; auf = [q['t'] + .95 * q['d'] - t0 for q in g]
        with Klang(t0, -6.5 + staerke, f'{m} Stücke kehren zurück und hängen sich an ihre Haken', 0., auf[:1] + auf[-1:], 2.) as k:
            for i, (q, a) in enumerate(zip(g, auf)):
                x = q['x']; c = nimm('haken_zu'); ein = (q['ein'] or q['t']) - t0; stoff(k, sorte_von(q), ein - .05, ein + .16, a, -8. - (i % 2), (q['x1'], x)); k.lage(c[0], a, -1. * (i % 2), c[1], c[2], .002, .10, c[3], h=120, auf=True, p=.45 * x, dicht=3.2, satt=.3)
            k.lage('schrank1', auf[-1] + .02, -7., .50, .26, .002, .14, .74, h=120, auf=True, dicht=3.); k.lage('holzbuegel2', auf[-1] + .06, -15., 2.60, .70, .05, .5, .9, h=250)          # die Bügel schwingen über die Naht nach
        return
    t0 = g[0]['los']
    if st == 1 and m >= 4:          # Einstieg: jedes Stück einzeln, kräftig
        kl = [q['los'] - t0 for q in g]
        with Klang(t0, .5 + staerke, f'{m} Stücke gleiten von den Haken: Bügel schaben und klicken, Stoff rauscht', 0., [kl[0], kl[-1]], 1.5) as k:
            for i, (q, a) in enumerate(zip(g, kl)):
                c = nimm('haken_kraeftig'); x = q['x']; f = nimm('schleifen'); aus = (q['aus'] or q['t'] + .8 * q['d']) - t0
                k.lage(f[0], q['t'] - t0, -10., f[1], q['los'] - q['t'] + .05, .01, .03, 1., h=300, p=.45 * x, dicht=3.); k.lage(c[0], a, -.5 * i, c[1], c[2], .001, .12, c[3], h=90, auf=True, p=.45 * x, dicht=3., satt=.5)
                stoff(k, sorte_von(q), a + .04, a + .62 * (aus - a), aus + .15, -8. - .5 * i, (x, q['x1']), 130)
            k.lage('mantel2', .06, -9., .02, .32, .01, .12, .9, h=120); stoff(k, 'luft', .12, .52, .95, -11., (0., .3), 110, 5000); [k.lage('schrank1', a, -4., b, .2, .001, .1, .8, h=90, auf=True, dicht=3., satt=.5) for a, b in ((kl[0], .13), (kl[-1], .50))]
            k.lage('holzbuegel1', .36, -15., 1.95, 1.0, .10, .6, .9, h=250)          # die Nachbarn schwingen kurz nach
        return
    name = g[0]['name']; kl = []
    for q in g:          # schnelle Folge: nur Klicks mit genug Abstand, der letzte zählt immer
        a = q['los'] - t0; (not kl or a - kl[-1][0] >= (.10 if m < 9 else .25)) and kl.append((a, q))
    pg = (-13.5 if m == 1 else -12.5 if m < 9 else -13.5) + staerke; was = {'hemd': 'Patientenhemd gleitet ab', 'tasche': 'Einkaufstasche gleitet vom Haken', 'schluessel': 'Schlüsselbund gleitet klimpernd ab'}.get(next((w for w in ('hemd', 'tasche', 'schluessel') if w in name), ''), f'{m} Stücke gleiten in schneller Folge ab' if m > 2 else 'zwei Stücke gleiten ab' if m == 2 else 'ein Stück gleitet ab')
    aus = [(q['aus'] or q['t'] + .8 * q['d']) - t0 for q in g]
    with Klang(t0, pg, was, 0., 0., 2., 8.) as k:
        if 'schluessel' in name:
            q = g[0]; n = aus[0] + .15; k.lage('schluessel6', 0., 0., .05, .36, .002, .2, .95, h=300, f=11000, auf=True, zug=(q['x'], .5 * q['x'])); k.lage('schluessel5', .05, -2., 7.05, n, .06, .3, 1., h=300, f=11000, zu=glocke_(n), zug=(q['x'], q['x1'])); return
        for i, (a, q) in enumerate(kl): c = nimm('haken'); k.lage(c[0], a, -1.5 * (i % 2) - (2.5 if m > 2 and 0 < i < len(kl) - 1 else 0), c[1], c[2], .001, .10, c[3], h=140, auf=True, p=.45 * q['x'], dicht=3.2, satt=.3)
        f = nimm('schleifen'); k.lage(f[0], g[0]['t'] - t0, -11., f[1], .16, .02, .04, .95, h=300, p=.45 * g[0]['x'])
        if 'tasche' in name: q = g[0]; k.lage('tasche2', -.05, 0., 4.28, 1.0, .1, .3, 1., h=150, f=9000, zug=(q['x'], q['x1'])); k.lage('haken2', 0., -4., .02, .3, .002, .15, 1., h=100, auf=True, p=.45 * q['x']); return
        w = g if m <= 2 else g[::2] if m < 9 else [g[j] for j in (0, 2, 4, 6, 8)]          # einige Stoffbahnen tragen die ganze Folge
        for i, q in enumerate(w): a, z = q['los'] - t0, (q['aus'] or q['t'] + .8 * q['d']) - t0; stoff(k, sorte_von(q), a + .02, a + .62 * (z - a), z + .15, -3. - .8 * (i % 3), (q['x'], q['x1']))
        q = g[len(g) // 2]; stoff(k, 'luft', .05, .6 * max(aus), max(aus) + .2, -9., (q['x'], q['x1']), 110, 5000)
def ausfuehren(fn, e, was):
    try: fn(e)
    except Exception as f: print(f'ACHTUNG: {was} ließ sich nicht vertonen: {f!r}')
GR = gruppen()
for g in GR: ausfuehren(gleiten, g, f"{g[0]['t']:.2f} {g[0]['name']}")
for e in EV:          # gemeldetes Gleiten ohne gemessenes Stück (zum Beispiel neue Teile, die keine „Stuecke“ sind): ein ruhiges Stück nach der Meldung
    if e['art'] == 'gleiten' and not any(q['station'] == e['st'] and e['t'] - .6 < q['t'] < (e['bis'] or e['t']) + .1 for g in GR for q in g):
        d = max(.5, (e['bis'] or e['t'] + 1.) - e['t']); print(f"„{e['wort']}“ bei {e['t']:.2f} s hat kein gemessenes Stück, ein einzelnes Gleiten nach der Meldung"); ausfuehren(gleiten, [dict(station=e['st'], name=e['wort'], art='ab', t=e['t'], d=d, x=e['x'], x1=np.sign(e['x'] or 1), los=e['t'] + .117 * d, aus=e['t'] + .8 * d, ein=None)], e['wort'])

# ==== Übrige Ereignisse ====
PEGEL = dict(kamera=-23., stethoskop=-18., heft=-13., schiebetuer=-11., lampe=-11.5, mopp=-9.5, tacho=-11., beben=-8.5, haken=-14., schluessel_haken=-13., schluessel_vor=-15., muenzen=-12.5, waage=-21., papier=-10.5, folgen=-21., schild=-18., klick=-19.)
NAME = dict(kamera='Kamera gleitet zum Kittel: Hauch Luft', stethoskop='Stethoskop schwingt gegen den Kittel', heft='Zwei Hefte schieben sich aus den Messingfächern', schiebetuer='Glasschiebetür öffnet', lampe='OP-Leuchte schaltet ein', mopp='Mopp kippt gegen den Edelstahltisch', tacho='Motor läuft aus, die Nadel fällt auf 0', beben='Alle Bügel klirren fein', haken='Bügel setzt auf', schluessel_haken='Schlüssel hängt sich an den Haken', schluessel_vor='Schlüssel kommt nach vorn', muenzen='Münzen rieseln', waage='Waage knarzt ganz leise', papier='Papierbündel landet auf der Messingschale', folgen='Blase „Folgen“ erscheint (sehr leise)', schild='Schild klappt', klick='Klick')
def spiel(e):
    t, bis, x, art, nr = (e[q] for q in ('t', 'bis', 'x', 'art', 'nr')); d = bis - t if bis else None; db = PEGEL[art] + STAERKE(e['k']); S = lambda sitz=None, tief=4., pl=0., was=None, nach=6., x_=x: Klang(t, db + pl, was or NAME[art], x_, sitz, tief, nach)
    if art == 'kamera':
        if any(a - .3 < t + (d or .6) / 2 < b + .3 for _, a, b, _ in FAHRT): return          # die Fahrt hat ihre Luft schon
        n = min(max(d or .8, .5), 2.)
        with S(None, 4.) as k: k.lage('z_whoosh', .5 * n - .38, 0., 0., .9, .08, .3, .78, h=60, f=4500, satt=.5); k.lage('stoff9', .5 * n - .35, -4., .85, .75, .15, .3, .9, h=150, f=6000)
    elif art == 'stethoskop':          # das Bruststück schwingt aus und tippt weich gegen den Stoff, sobald es ganz außen ist
        q = next((q for q in STOSS if q['station'] == e['st'] and q['pendel'] > .05 and abs(q['t'] - t) < 1), None); v = .25 / (.82 * q['f']) if q else .435; x = q['x'] if q else x
        with S(v, 2., x_=x) as k: k.lage('steth2', v, 0., 15.38, .16, .002, .08, 1.0, h=120, f=7000, auf=True, dicht=3., satt=.3); k.lage('steth2', v + .02, -6., 6.60, .30, .02, .15, 1., h=150, f=6000); k.lage('stoff5', .02, -5., .12, .55, .12, .2, .9, h=150, f=6000)
    elif art == 'heft':
        n = max(.5, min(d or .8, 1.2))
        with S(None, 3.) as k:
            for i, (q, a, l) in enumerate((('zieh4', .04, .78), ('zieh3', .15, .57))): k.lage(q, .12 * i, -1. * i, a, l, .06, .10, l / (.82 * n), h=150, p=(-.15, .15)[i], dicht=3.5)
            k.lage('schlitz2', .10, -5., .24, .16, .01, .06, .95, h=150, auf=True, dicht=3.); k.lage('ping1', .10 + .8 * n, -11., .01, .6, .002, .4, .71, h=400, f=6000, auf=True)          # Messing: der Umschlag löst sich, das Heft liegt an (Ton D)
    elif art == 'schiebetuer':
        n = max(.7, min(d or 1.2, 2.5)); r = float(np.clip(.95 / (.65 * n), .75, 1.35))          # der Lauf ist in der Aufnahme 0,95 s nach dem Entriegeln am lautesten, hier in der Mitte der Bewegung
        with S(0., 5., nach=n + 3) as k: k.lage('glastuer4', 0., 0., 9.88, (n + .35) * r, .004, .35, r, h=80, f=9000, auf=True, satt=.5, zu=[(0, 1.), (.08, .8), (.6 * n, 1.1), (n, .5), (n + .3, .15)]); k.lage('glastuer5', 0., -4., 18.70, .25, .002, .15, .95, h=80, auf=True, satt=.4); k.lage('glastuer5', n - .06, -5., 18.70, .30, .002, .2, .80, h=70, f=3500, auf=True, satt=.5)
    elif art == 'lampe':          # flackert einmal kurz an, dann gehen die Felder auf
        with S(0., 3.) as k: k.lage('z_schalt1', 0., -4., .39, .26, .001, .1, 1.05, h=200, auf=True, dicht=3.2); k.lage('licht4', .14, -1., .40, .30, .001, .15, .85, h=120, auf=True, dicht=3.2, satt=.4); k.lage('z_licht1', .14, 0., 6.42, 1.3, .002, 1.0, 1.08, h=70, f=5000, auf=True, satt=.5); k.lage('neonan', .16, -9., 9.9, 1.4, .1, .9, 1., h=150, f=5000)
    elif art == 'mopp':          # Holzstiel trifft die Metallkante und prellt zweimal nach
        with S(.03, 5.) as k: [k.lage('mopp3', .03 + a, -l, (4.59, 9.05, 14.17)[j], .40 - .08 * j, .001, .22, 1. + .03 * j, h=80, auf=True, dicht=3.5, satt=.4) for j, (a, l) in enumerate(((0., 0.), (.175, 10.), (.35, 17.)))]; k.lage('mopp1', .03, -5., .0, .3, .001, .15, .95, h=80, auf=True, satt=.4)
    elif art == 'tacho':          # solange die Nadel zittert, fährt es; dann fällt mit ihr die Drehzahl, der Motor schüttelt aus
        n = max(.5, min(d or .72, 1.6)); vorher = [b for _, a, b, _ in FAHRT if b < t]; a0 = max(-2.6, min(-1., (max(vorher) if vorher else t - 1.6) - .15 - t)); tt = np.arange(a0, n + 1.3, 1 / SR); fall = ss(0, n, tt); r = 1.08 - .80 * fall; y = eben(gleit('lkw1', 27., r), .5); laut = lin(-9. * (1 - ss(a0, -.2, tt)) - 5. * (1 - ss(-.7, -.05, tt)) - 3. * fall - 30 * ss(n * .8, n + 1.2, tt)); m = lambda q: q / (rms(band(q, 200, 14000), .05).max() + 1e-9)
        with S(None, 4., nach=n + 4) as k: k.quelle = 'lkw1'; k.lage(m(y) * laut[:, None], a0, 0., fi=.6, fo=.3, h=45, satt=.9); k.lage('bus1', .0, -4., .85, n + 1.6, .25, 1.1, .92, h=45, f=6000, satt=.6); k.lage('z_taste2', n - .02, -7., .20, .14, .001, .07, .9, h=200, f=6000, auf=True)          # die Nadel liegt am Anschlag
    elif art == 'beben':          # die leeren Bügel schwingen gegenläufig auf der Messingstange, von links nach rechts, und kommen zur Ruhe
        n = max(1., min(d or 1.75, 2.4)); u = np.arange(0, n + .4, 1 / SR); h = np.exp(-1.35 * u) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 1.75 * u + .3))) * ss(0, .12, u) * (1 - ss(n, n + .4, u))
        with S(None, 3., nach=n + 2) as k:
            for q, a, r, l, p in (('holzbuegel2', 4.18, .95, 0., .15), ('holzbuegel1', 1.70, .9, -2., -.2), ('klirr5', 2.85, .92, -3., .3)): k.lage(lang(q, a, 1.45, (n + .4) * r, flach=.18), .05, l, 0., (n + .4) * r, .02, .2, r, h=180, f=11000, zu=h, p=p, dicht=4.)
            k.lage('klirr4', .02, -5., 45.72, 1.2, .05, .4, .9, h=250, zug=(-.6, .7), dicht=4.)
    elif art == 'haken':
        if any(g[0]['art'] == 'zu' and g[0]['t'] - .1 < t < g[-1]['t'] + g[-1]['d'] + .3 for g in GR): return          # gehört schon zum Zurückkehren der Stücke
        c = nimm('haken_zu')
        with S(0., 3.) as k: k.lage(c[0], 0., 0., c[1], c[2], .002, .1, c[3], h=120, auf=True, dicht=3.2, satt=.3)
    elif art == 'schluessel_haken':          # fliegt klimpernd heran, der Ring schlägt an den Haken
        v = nimm('schluessel_haken')
        with S(0., 2., pl=-1.5 * (nr > 0)) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .18, (.95, 1.02, .98, 1.)[nr % 4], h=200, f=11000, auf=True, dicht=3.5); k.lage('schluessel5', -.34, -9., (.4, 1.6, 7.7, 8.5)[nr % 4], .5, .15, .12, 1., h=500, f=10000); k.lage('buegel10', 0., -8., .03, .4, .001, .3, (1., 1.07, .94, 1.12)[nr % 4], h=500, f=7000, auf=True)
    elif art == 'schluessel_vor':
        n = max(.6, min(d or 1., 1.6))
        with S(None, 2.) as k: k.lage('schluessel1', .06, -3., .03, .26, .002, .12, 1., h=250, f=11000, auf=True, dicht=3.5); k.lage('schluessel2', .08, 0., 3.17, n + .3, .08, .35, 1., h=300, f=8500, zu=glocke_(n + .3, .6)); stoff(k, 'luft', .05, .45 * n, n, -9., (0., 0.), 160, 4000)
    elif art == 'muenzen':          # beide Röhren klingen genau gleich: dieselben Ausschnitte, derselbe Pegel
        n = max(.8, min(d or 1.35, 2.5)); g = glocke_(n + .15, .5)
        with S(None, 2., nach=n + 2) as k: k.lage(lang('muenzjar1', .34, 1.35, n + .15, .15), 0., 0., 0., n + .15, .05, .15, .9, h=250, f=8500, zu=g, dicht=3.5); k.lage(lang('muenzglasroll2', 5.2, 2.0, n + .15, .15), 0., -2., 0., n + .15, .05, .2, .85, h=200, f=8000, zu=g, dicht=3.5); k.lage('muenzhand2', .78 * n, -8., .30, .5, .02, .3, .9, h=300, f=8000)
    elif art == 'waage':          # höchstens ein leises Knarzen je Schwingung und nie unter einem landenden Bündel
        z = bis or t + 6; pa = [q['t'] for q in EV if q['art'] == 'papier']; at = [a for a in np.arange(t + .95, z + .1, 60 / 27.6) if all(abs(a - q) > .45 for q in pa)][:4]
        if at:
            with Klang(at[0], db, NAME[art], x, None, 2., at[-1] - at[0] + 3) as k: [k.lage('quietsch1', a - at[0], -1.5 * (j % 2), (.06, 1.62, .42)[j % 3], .55, .12, .25, .72, h=200, f=5000) for j, a in enumerate(at)]
    elif art == 'papier':          # links und rechts gleich laut
        v = V['papier'][nr % 2]; doppelt = any(q is not e and q['art'] == 'papier' and abs(q['t'] - t) < .1 for q in EV)
        with S(0., 5., pl=-4. * doppelt) as k: k.lage(v[0], 0., 0., v[1], v[2], .003, .15, .92, h=70, auf=True, dicht=3., satt=.6); k.lage('papier5', 0., -4., .36, .3, .003, .15, .95, h=70, auf=True, satt=.5); k.lage('schale1', .004, -5., .03, 1.7, .001, 1.3, .755, h=150, f=6000, auf=True); k.lage('kette1', .02, -14., .26, .5, .005, .3, .9, h=600, f=8000, auf=True)
    elif art == 'folgen':
        with S(None, 0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)
    elif art == 'schild':
        with S(0., 2.) as k: k.lage('schrank1', 0., 0., .13, .2, .002, .12, 1.1, h=200, f=8000, auf=True, dicht=3.); k.lage('ping1', 0., -10., .01, .5, .001, .35, .9, h=500, f=6000, auf=True)
    elif art == 'klick':
        with S(0., 1.) as k: k.lage('z_schalt2', 0., 0., 1.01, .2, .001, .1, .95, h=200, f=8000, auf=True, dicht=3.2)
ZAHL = {}
for e in EV:
    if e['art'] == 'gleiten': continue
    e['nr'] = ZAHL.get(e['art'], 0); ZAHL[e['art']] = e['nr'] + 1; ausfuehren(spiel, e, f"{e['t']:.2f} {e['art']}")
# der Raum vor der Wand um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): rund 0,9 s, 17 dB leiser
R = np.random.default_rng(7); n = int(1.1 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .15)[:, None]; h[:int(.016 * SR)] = 0; h = band(h, 180, 4200); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-17 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Bett: leiser Raumton, durchgehend und über die Naht hinweg; er folgt ganz leicht der Fahrt ====
def schleife(name, a, X=1.5): q = s(name)[int(a * SR):]; j = int(X * SR); y = q[j:j + N].astype(float); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); return y          # das Ende läuft in den Vorlauf des Anfangs über
PB = lambda x, d: x * VREF * lin(d) / np.sqrt((band(x, 200, 14000) ** 2).mean()); tt = np.arange(N) / SR
RAUM = rund(lambda q: lp(hp(q, 90), 9000), schleife('raum3', 3.)); _e = rms(rund(lambda q: hp(q, 600), RAUM), .02); RAUM = PB(RAUM * np.clip(glatt(np.minimum(1, 1.25 * np.median(_e) / (_e + 1e-12)), .03), 0, 1)[:, None], -35.); ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]; bett = RAUM; CA.clear()          # die Musik weicht der Stimme sanft um bis zu 5 dB

# ==== Musik „Displaced“, taktgenau aus der Aufnahme gesetzt (Takte ab 0): 19–23 ohne Bassschlag unter Einstieg und Gedankenspiel (vor der Naht läuft Takt 18, die Naht selbst ist damit gar kein Schnitt), Schlag ab 10,91 s („Die Kliniktüren …“) mit 24–30, ====
# ==== fast nur Fläche ab 26,18 s („Bricht also alles zusammen?“) mit 13–15, Schlag ab 32,73 s („Plötzlich stehen Millionen Wohnungen leer“) mit 28–38, Atempause 39 ab 56,73 s unter der Schlussfrage, dann 18 ====
mu = s('musik'); FOLGE = [19, 20, 21, 22, 23, *range(24, 31), 13, 14, 15, *range(28, 40), 18]; assert len(FOLGE) == 28; X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * TAKT * SR); mus = np.zeros((N, 2))
for i, m in enumerate(FOLGE):
    a, b = tk(i), tk(i + 1) if i < 27 else N; mus[a:b] = mu[tk(m):tk(m) + b - a]; nx = FOLGE[(i + 1) % 28]
    if nx != m + 1: mus[b - X:b] = mus[b - X:b] * np.cos(ko) + mu[tk(nx) - X:tk(nx)] * np.sin(ko)          # Schnitt genau auf der Eins, 45 ms davor überblendet

# ==== Mischung auf dem Ring ====
SP = (500, 4000); fx = np.tanh(fx / .62) * .62          # sanft gesättigt, damit einzelne Spitzen den Begrenzer nicht auf die Stimme drücken
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht
u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO, SBT = sb(u), sb(m), sb(o), sb(bett); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = E('morgen') + .1; VQ = np.where(WA < EIN, VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ)
SOLL = np.where(WA < 1.2, 5.3, np.where(WA < EIN, 7., 10.5)); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, E('morgen'), E('morgen') + .4, L - .3, L), (1, 1, 0, 0, 1))[:, None]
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
fxn = u * ku + m * km + o * ko_ + bett; del u, m, o, z, zq, ku, km, ko_, SU, SM, SO, SBT
msh = mus - .6 * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
m_hi = np.sqrt(np.mean((hoch(msh) * duck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck * v_hi / m_hi * 10 ** (-22 / 20)
G = 8.7; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/zugewandert_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{D}/mix_zugewandert_{kind}.flac'
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={VL}:end_sample={VL + N},asetpts=PTS-STARTPTS'
    for _ in range(6):                                      # Lautheit −14 LUFS einmessen (nur der Umlauf selbst)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rund(lambda q: rms(band(q, *SP), .05)[:, None], x)[::480, 0]; a, f_, mu_ = sp(vo), sp(fxn), sp(mus); ref = np.percentile(a, 90); breit = rund(lambda q: rms(band(q, 200, 8000), .05)[:, None], fxn)[::480, 0] / VREF
    fertig = {k: s(f'{D}/mix_zugewandert_{k}.flac') for k in ('music', 'nomusic')}; print(sum(not e['plan'] for e in EV), 'Ereignisse aus dem Bild,', sum(e['plan'] for e in EV), 'aus dem Plan,', len(STUECKE), 'gleitende Stücke in', len(GR), 'Bewegungen; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N); print('Schnelle Fahrten:', ', '.join(f'{KL(t)} s ({v:.1f})' for t, _, _, v in FAHRT))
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
    for _ in range(12): j = int(np.argmax(b2)); top.append((j / 100, dB(breit[j]))); b2[max(0, j - 40):j + 40] = 0
    print('Lauteste Stellen der Geräusche (dB gegen das laute Zehntel der Stimme):', ', '.join(f'{KL(t)} s {v:+.1f}' for t, v in top)); print('Geräusche je Sekunde (lautestes 50-ms-Stück):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); print('Stärkste Ausweichbewegung im Sprachband:', round(float(g.min()), 1), 'dB; Raumton allein (Median, 200–8000 Hz):', round(float(np.median(dB(rms(band(bett, 200, 8000), .05)[::480] / VREF))), 1), 'dB')
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB; je Takt:', ' '.join(f'{m}:{20 * np.log10(np.sqrt(np.mean(hoch(mus)[tk(i):tk(i + 1)] ** 2)) / v_hi):.0f}' for i, m in enumerate(FOLGE))); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % 28]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % 28] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; print('\n'.join(zeilen)); f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/zugewandert_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), bett=bett.astype(np.float32))
