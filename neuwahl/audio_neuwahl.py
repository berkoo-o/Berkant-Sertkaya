# Ton „Wenn heute Bundestagswahl wäre“ für beide Fassungen: nahtlose Schleife in Stereo (29 Takte bei 110 BPM = 63,273 s)
#   python audio_neuwahl.py [saal | studio] [-v] [--ereignisse datei.json]
#     saal   (Plenarsaal, ../neuwahl/)                → mix_neuwahl_music.flac und mix_neuwahl_nomusic.flac
#     studio (schwarzes Studio, ../neuwahl_studio/)   → mix_neuwahl_studio_music.flac und mix_neuwahl_studio_nomusic.flac
#   ohne Fassung laufen beide nacheinander · -v druckt Prüfwerte und schreibt den Ablaufplan in SOUNDS.md (zwischen die Plan-Marken der Fassung)
# Vorher: node neuwahl/ereignisse.mjs und node neuwahl_studio/ereignisse.mjs (sichtbare Bewegungen → ereignisse.json). Fehlt die Liste, gilt der eigene Plan aus den Wortzeiten (PLANUNG).
# Abgleich: Meldet eine Station eine Klangart, gelten ihre Zeiten, sonst der Plan; was die Wörterliste nicht kennt, bleibt stumm und wird gemeldet. AUS = {…} schaltet einzelne Klänge ab.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau, Ausweichen und Lautheit wie in ../zeichen/audio_zeichen.py. Quellen: SOUNDS.md.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
FA = next((a for a in sys.argv[1:] if a in ('saal', 'studio')), None)
if FA is None: sys.exit(max(subprocess.run([sys.executable, os.path.abspath(__file__), f, *sys.argv[1:]]).returncode for f in ('saal', 'studio')))
SAAL = FA == 'saal'; D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); ZO = D if SAAL else f'{W}/neuwahl_studio'; ZN = 'mix_neuwahl' if SAAL else 'mix_neuwahl_studio'; TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{ZO}/ereignisse.json'
Q = {os.path.basename(f)[:-8]: f for o in (f'{W}/ohnesteuern', f'{W}/zeichen', D) for f in glob.glob(f'{o}/sfx/*.48k.wav')}          # eigene Aufnahmen gehen vor
AUS = set()          # z. B. {(5, 'block'), (0, 'folgen')}: (Station, Klangart) bleibt stumm, für beide Fassungen
print(f'== {"Plenarsaal" if SAAL else "Schwarzes Studio"} ==')

# ==== Zeiten ====
_z = open(f'{D}/src/zeit.js', encoding='utf-8').read(); SATZ = json.loads(re.search(r'SATZ = (\{.*?\});', _z, re.S)[1]); WORTE = json.loads(re.search(r'WORTE = (\[\[.*?\]\]);', _z, re.S)[1]); FOLGEN = json.loads(re.search(r'FOLGEN = (\[.*?\]);', _z)[1])
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]; TAKT = 240 / 110; SR = 48000; N = round(29 * TAKT * SR); L = N / SR
def wort(s, nr=0): return [a for w, a, b in WORTE if re.sub('[.,?!:]', '', w) == s][nr]
GRENZEN = [(1, -2., B('spiel') - .9), (2, B('spiel') - .9, B('afd') + .2), (3, B('afd') + .2, B('huerde') - .8), (4, B('huerde') - .8, B('mehrheit') - .3), (5, B('mehrheit') - .3, B('keine') - .3), (6, B('keine') - .3, B('termin') - .5), (7, B('termin') - .5, B('vertrauen') - .2), (8, B('vertrauen') - .2, B('schluss') - .3), (9, B('schluss') - .3, L - 2.)]
def station(t): t %= L; return next((n for n, a, b in GRENZEN if a <= t < b), 1)

# ==== Eigener Plan: (Station, Klangart, Beginn, Ende oder None, Seite −1 … 1, Stärke, Zahl der Plätze) ====
M0, M1 = wort('Mehrheit'), wort('dreihundertsechzehn') + .85; BLOECKE = [wort('Zu') + .15, wort('das'), wort('Umfrageschnitt') + .12, wort('AfD', 1), wort('Union', 1), wort('CDU'), wort('Linken'), wort('Union', 2), wort('SPD', 1), wort('Grüne', 1)]
P_ = lambda st, art, t, d=None, x=0., k=1., z=0: (st, art, t, None if d is None else t + d, x, k, z)
PLANUNG = [P_(1, 'sitze_ab', wort('Union'), 1.9, .25, 1, 62), P_(1, 'sitze_ab', wort('SPD'), 1.45, -.4, .8, 21), P_(3, 'sitze_auf', wort('AfD') - .1, 1.85, .4, 1, 49), P_(3, 'sitze_auf', wort('Grüne'), 1.15, -.1, .8, 26), P_(3, 'sitze_auf', wort('Linke'), 1., -.5, .6, 8), P_(8, 'alle_ab', wort('auflöst') - .1, 1.2, 0, 1, 630), P_(9, 'alle_auf', wort('Welches') + .1, 2.4, 0, 1, 630),
           P_(5, 'zaehlen', M0, M1 - M0, 0, .8), P_(5, 'marke', M1), *[P_(5, 'block', t, k=.7) for t in BLOECKE], (0, 'folgen', FOLGEN[0] + .06, None, .35, 1, 0)]
PLANUNG += [P_(1, 'lichtwelle', .05, 1.65, k=.6), *[P_(2, 'blatt', 5.55 + i * .2, .5, -.1, .5) for i in range(8)], P_(2, 'schieben', wort('mit') - .04, 1.0), P_(2, 'stapel', wort('mit') + .96), P_(3, 'licht', 13.86, x=.4, k=.6), P_(3, 'lichtwechsel', wort('hundertzweiundfünfzig'), x=.4, k=.4),
            P_(4, 'huerde', 19.95, .8, 0, .7), P_(4, 'saeule', wort('FDP'), 1.2, -.2, .8), P_(4, 'saeule', wort('BSW'), 1.2, .2, .8), P_(4, 'saeule_stopp', wort('hängen')), P_(4, 'strahler', 24.4, x=.5, k=.6), P_(4, 'sessel', 24.7, 2.3, .5, .6), P_(6, 'glaswand', wort('keine', 1) - .1, 1.5, .4), P_(6, 'glaswand', wort('Linken') - .25, 1.5, -.5), P_(6, 'glaswand_ab', 47., 1.2, 0, .5),
            P_(7, 'schwanken', wort('danebenliegen') - .05, 1.48, 0, .5), P_(7, 'zeitraffer', 49.35, 2.6), *[P_(8, 'karte', 52.85 + i * .27, x=-.2 + .4 * (i % 2), k=.5) for i in range(8)], *[P_(8, 'karte', wort('verliert') - .12 + i * .06, x=.2, k=.5) for i in range(9)], P_(8, 'kippen', wort('verliert'), x=.2), P_(8, 'feder', wort('Bundespräsident') - .02, .95, .3, .8)] if SAAL else [
            P_(1, 'lichtwelle', .02, 1.28, k=.6), P_(1, 'ziffern', 1.62, k=.5), P_(1, 'ziffern_ab', 4.55, .5), P_(2, 'platten_auf', 4.95, .75, 0, .5), P_(2, 'platten_zu', wort('Umfragen') - .16, .64), P_(2, 'platten_ab', 10.42, .5, 0, .4), P_(3, 'ziffern', 13.42, k=.5), P_(3, 'ziffern_ab', 17.25, .5),
            P_(4, 'huerde', 19.75, .75, 0, .7), P_(4, 'saeule', wort('FDP') - .1, 1., -.3, .8), P_(4, 'saeule', wort('BSW') - .1, 1., .3, .8), P_(4, 'saeule_stopp', wort('hängen'), k=.7), P_(4, 'sessel', 24.45, 2.2, 0, .6), P_(4, 'strahler', 25.42, k=.9), P_(5, 'ziffern', M0 - .45, k=.5), P_(5, 'ziffern_ab', 33.5, .5),
            P_(6, 'glaswand', wort('keine', 1) - .22, .7), P_(6, 'glaswand', wort('ab') - .06, .7), P_(6, 'glaswand_ab', 38.12, .55, 0, .5), P_(6, 'glaswand_ab', 41.85, .55, 0, .5), P_(6, 'ziffern', wort('Union', 2) - .52, k=.5), P_(6, 'ziffern_ab', 46.85, .5), P_(7, 'schwanken', 48.22, 1.05, 0, .5), P_(7, 'ring', wort('erst') - .75, 1.57), P_(7, 'klack', 50.56, k=.7), P_(7, 'klack', wort('Jahren') - .05, k=.8),
            P_(8, 'urne', 52.1, .9), *[P_(8, 'karte', 53.7 + i * .165, x=-.3 + .6 * (i % 2), k=.4) for i in range(12)], P_(8, 'pult', 54.6, .9), P_(8, 'kippen', wort('verliert') - .02, x=.2), P_(8, 'feder', 56.18, 1.06, .2, .6), P_(9, 'ziffern', 59.75, k=.5), P_(9, 'ziffern_ab', 61.8, .5)]

# ==== Wörter der Stationen → Klangart (Umlaute aufgelöst, erste passende Zeile zählt) ====
WOERTER = [(r'stumm|kamera|schwenk', 'stumm'), (r'lichtwelle', 'lichtwelle'), (r'alle_(ab|sink|versink)', 'alle_ab'), (r'alle_(auf|steig)', 'alle_auf'), (r'(sitz|platz|plaetz|stuehl)\w*_(ab|sink|versink|runter)', 'sitze_ab'), (r'(sitz|platz|plaetz|stuehl)\w*_(auf|steig|hoch)', 'sitze_auf'), (r'ziffer\w*_(ab|weg|runter|sink)', 'ziffern_ab'), (r'ziffer|zahl_hoch', 'ziffern'),
           (r'(papier|bogen|blatt|boegen)\w*_(schieb|zusammen)', 'schieben'), (r'stapel', 'stapel'), (r'papier|blatt|bogen|boegen', 'blatt'), (r'glaswand_(ab|weg|runter|sink)|wand_ab', 'glaswand_ab'), (r'glaswand|wand_auf', 'glaswand')]
WOERTER += [(r'glas_ab', 'glaswand_ab'), (r'glas_auf', 'glaswand')] if SAAL else [(r'(glas|platte\w*)_zu', 'platten_zu'), (r'(glas|platte\w*)_(ab|weg)', 'platten_ab'), (r'(glas|platte\w*)_auf', 'platten_auf')]
WOERTER += [(r'saeule\w*_stopp|anschlag', 'saeule_stopp'), (r'saeule|kolben', 'saeule'), (r'huerde|pfosten|laser', 'huerde'), (r'strahler|spot', 'strahler'), (r'sessel', 'sessel'), (r'zaehl|skala', 'zaehlen'), (r'marke', 'marke'), (r'block|buendnis', 'block'), (r'schwank|grenze', 'schwanken'), (r'zeitraffer|wolke|wind', 'zeitraffer'), (r'karte', 'karte'), (r'kipp|waage', 'kippen'), (r'schreib|fueller|unterschr|feder', 'feder'), (r'jahr|klack|rast', 'klack'), (r'ring', 'ring'), (r'urne', 'urne'), (r'pult', 'pult'), (r'blase|folgen', 'folgen'), (r'licht_(wechsel|aus)', 'lichtwechsel'), (r'licht|leucht|glimm|puls', 'licht'), (r'klick|schalt|anzeige|tafel|tick', 'schalt')]
glattwort = lambda s: s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss').replace(' ', '_')
def lesen():
    try: roh = json.load(open(EDAT, encoding='utf-8'))
    except Exception as f: print('Ereignisse noch nicht lesbar, es gilt der eigene Plan:', EDAT, '–', type(f).__name__); return []
    out = []
    for e in roh:
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        z = lambda k, v: float(e[k]) if isinstance(e.get(k), (int, float)) and np.isfinite(e[k]) else v
        bis = z('bis', None); bis = (bis + L if bis is not None and bis < t - L / 2 else bis); bis = bis if bis is not None and bis > t + .02 else None; w = glattwort(str(e.get('art', ''))); m = re.match(r'st(\d)', str(e.get('station', ''))); st = int(m[1]) if m else station(t); art = next((k for r, k in WOERTER if re.search(r, w)), None)
        if art == 'stumm': continue
        if art is None: print(f"kein Klang für „{e.get('art')}“ (Station {st}, {t:.2f} s), bleibt stumm"); continue
        k = float(np.clip(z('staerke', 1.), .1, 1.5)); zahl = z('zahl', 630 if art[:5] == 'alle_' else round(60 * k * k)); art = art.replace('sitze_', 'alle_') if zahl > 300 else art; out.append(dict(st=st, art=art, t=t, bis=bis, x=float(np.clip(z('x', 0.), -1, 1)), k=k, zahl=zahl, wort=str(e.get('art', '')), plan=False))
    return out
AUFLIEGEN = .065 if SAAL else .30          # gemeldet wird die Karte am Schlitz, zu hören ist sie, wenn sie auf dem Stapel aufliegt (Fallzeit aus st8_abstimmung.js)
def abgleich(roh):
    """Meldet die Station eine Klangart, ersetzt sie die geplanten Einträge dieser Art; sonst bleibt der Plan"""
    gemeldet = {(e['st'], e['art']) for e in roh}; ev = [e for e in roh if (e['st'], e['art']) not in AUS]
    for st, art, t, bis, x, k, z in PLANUNG:
        if (st, art) in gemeldet or (st, art) in AUS: continue
        if roh and SCH: print(f'nur aus dem Plan (Station {st} meldet es nicht): {art} bei {t:.2f} s')
        ev.append(dict(st=st, art=art, t=t, bis=bis, x=x, k=k, zahl=z, wort=art, plan=True))
    for e in ev:
        if e['art'] == 'karte': e['t'] += AUFLIEGEN
        e['t'], e['bis'] = e['t'] % L, e['bis'] and e['t'] % L + e['bis'] - e['t']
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
T3 = lambda x: np.concatenate([x, x, x]); RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): nur Pegel und eine leichte Entzerrung ====
vo = s(f'{D}/voice/stimme.flac').copy(); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = rund(lambda q: hp(q, 65), vo); vo = vo - .16 * rund(lambda q: band(q, 180, 380), vo) + .13 * rund(lambda q: band(q, 2600, 5200), vo)
ev_ = rund(lambda q: rms(q, .006)[:, None], vo)[:, 0]; dg = 4.5 + dB(np.percentile(ev_[::480], 90)) - dB(ev_); dg = rund(lambda q: glatt(minimum_filter1d(q[:, 0], int(.008 * SR)), .008)[:, None], np.minimum(dg, 0)[:, None])          # einzelne sehr harte Anlaute („Auch“, „FDP“) sanft auf 4,5 dB über die lauten Stellen begrenzen, sonst drückt der Begrenzer am Ende dort alles weg
vo = vo * lin(dg); vo *= .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); hallweg = np.zeros((N, 2)); PLAN = []; SITZ = []; VOR = 3.5
def anschlag(x, bis=.6):
    """Beginn des Anschlags: erste Stelle, an der der Pegel (3 ms) 45 % des Höchstwerts erreicht"""
    e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens tief dB lauter; raum = Anteil am Nachhall"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=6., raum=1.): k.t, k.p, k.was, k.x, k.sitz, k.tief, k.raum = t, pegel, was, x, sitz, tief, raum; k.b = np.zeros((int((VOR + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, satt=0., tief=False, p=0., vor=.02):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf, auf = der Anschlag sitzt genau auf at (vor = so viel bleibt davor stehen), satt = Obertöne der Tiefe für kleine Lautsprecher, p = zusätzliche Seitenlage"""
        x = name if isinstance(name, np.ndarray) else s(name)[int(max(0, a) * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (38 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        x = fade(pan(x, float(np.clip(.42 * k.x + p, -.6, .6))), fi, fo)
        if zu is not None: x = x * (np.interp(np.arange(len(x)) / SR, *zip(*zu)) if isinstance(zu, list) else zu[:len(x)])[:, None]
        pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 14000), .05).max() + 1e-9); i = int(round((VOR + at - v) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name if isinstance(name, str) else getattr(k, 'quelle', '…'))
    def __exit__(k, *a):
        if not k.n or a[0]: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]          # nur der benutzte Teil
        g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - VOR + v / SR); ring(hallweg, y * k.raum, k.t - VOR + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(q for n in k.n for q in n.split('|')[0].split('+'))) + '`', k.p, k.was)); k.sitz is not None and SITZ.append(((k.t + k.sitz) % L, k.was))
def lang(name, a, d, n, X=.12):
    """Ausschnitt so oft überblendet aneinandersetzen, bis n Sekunden voll sind; legt ihn als eigene Aufnahme ab"""
    k = f'{name}|{a}|{d}|{n:.2f}'
    if k not in CA:
        x = s(name)[int(a * SR):int((a + d) * SR)]; j = int(X * SR); b = np.linspace(0, 1, j)[:, None] ** .5; y = x
        while len(y) < n * SR: y = np.concatenate([y[:-j], y[-j:] * b[::-1] + x[:j] * b, x[j:]])
        CA[k] = y[:int(n * SR)]
    return k
def gleit(name, a, d, n, r0, r1):
    """Ausschnitt a … a + d als Schleife n Sekunden lang mit gleitender Tonhöhe r0 → r1 abspielen (Antriebe, die anlaufen oder auslaufen); legt ihn als eigene Aufnahme ab"""
    k = f'{name}|{a}|{d}|{n:.2f}|{r0}|{r1}'
    if k not in CA: q = s(lang(name, a, d, n * max(r0, r1) + .3)); p = np.cumsum(r0 + (r1 - r0) * ss(0, n, np.arange(int(n * SR)) / SR)); i = np.arange(len(q)); CA[k] = np.stack([np.interp(p, i, q[:, c]) for c in (0, 1)], 1)
    return k
def eben(x, w=.4): m = np.sqrt(glatt((x ** 2).mean(1), w) + 1e-12); return x / (m + .05 * m.max())[:, None]          # Pegelverlauf der Aufnahme herausrechnen, damit nur der eigene Verlauf gilt
bogen = lambda n, e=.45: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** e) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Bewegung: in der Mitte am schnellsten, dort am lautesten

# Vorrat kleiner Schläge für die Sitzwellen: (Aufnahme, Beginn, Dauer). Saal: Polster, Klappsitz, Sesselmechanik · Studio: Rasten aus gefrästem Metall
KORN = [('sitz1', 4.95, .20), ('sitz8', .30, .16), ('sitz1', 15.19, .16), ('polster2', .22, .30), ('sitz3', 8.18, .24), ('sitz1', 5.18, .22), ('polster3', 4.72, .14), ('sitz1', 11.04, .14), ('sitz8', .47, .24), ('sitz3', 16.24, .20), ('polster2', .52, .25), ('sitz1', 15.52, .24), ('polster3', 9.44, .16), ('sitz3', 19.60, .22)] if SAAL else [('raste2', .27, .12), ('raste3', 8.93, .12), ('raste2', 1.07, .12), ('raste5', .76, .12), ('raste3', 10.02, .12), ('raste2', 1.96, .12), ('raste4', 2.89, .20), ('raste3', 3.14, .12), ('raste2', 2.83, .12), ('raste5', 3.69, .14), ('raste3', 7.64, .12)]
V = {'relais': [('schalt6', 1.20, .20), ('schalt6', 2.39, .22), ('schalt6', 3.49, .20), ('schalt1', 1.68, .24)] if SAAL else [('raste2', .27, .12), ('raste2', 1.96, .12), ('raste2', 1.07, .12), ('raste2', 2.83, .12)], 'karte': [('umschlag2', .04, .24), ('brief1', .14, .24), ('umschlag2', 6.75, .26), ('umschlag2', 4.58, .20), ('umschlag2', 2.32, .26), ('umschlag2', 9.43, .22)], 'blatt': [('blatt1', .03, .66), ('blatt3', .06, .60), ('blatt5', .05, .75), ('blatt2', .10, .70), ('blatt6', .84, .42), ('blatt4', .50, .75)]}; IDX = {}
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]

# ==== Klänge ====
STAERKE = lambda k: float(np.clip(6 * np.log10(max(k, .1)), -6, 1))
PEGEL = dict(lichtwelle=-3., sitze_ab=-1., sitze_auf=-10.5, alle_ab=-3.5, alle_auf=-9., blatt=-15., schieben=-14., stapel=-10., licht=-17., lichtwechsel=-19., huerde=-15., saeule=-11., saeule_stopp=-12., strahler=-11., sessel=-16., zaehlen=-18.5, marke=-10., block=-16., glaswand=-11., glaswand_ab=-18., schwanken=-19., zeitraffer=-12., karte=-15., kippen=-12., feder=-13., ring=-13., klack=-11., urne=-19., pult=-21., ziffern=-13., ziffern_ab=-23., platten_auf=-13., platten_zu=-10., platten_ab=-20., schalt=-21., folgen=-20.)
NAME = dict(lichtwelle='Lichtwelle läuft durch die Reihen: Lichtbänke schalten nacheinander', sitze_ab='Plätze versinken', sitze_auf='Plätze steigen auf und rasten ein', alle_ab='„auflöst“: alle Plätze versinken', alle_auf='Der Saal füllt sich: alle Plätze steigen', blatt='Umfragebogen gleitet über den Tisch', schieben='Bögen schieben sich zusammen', stapel='… zum Stapel „Durchschnitt“', licht='Block leuchtet auf', lichtwechsel='Licht wechselt', huerde='Hürde „5 %“ fährt hoch, Linie leuchtet auf', saeule='Säule wächst aus dem Boden', saeule_stopp='„hängen“: Säulen bleiben unter der Linie stehen', strahler='Strahler auf den Kanzlersessel', sessel='Kanzlersessel dreht sich', zaehlen='Zählen bis 316', marke='… 316 erreicht', block='Bündnis leuchtet auf', glaswand='Glaswand gleitet hoch', glaswand_ab='Glaswand fährt zurück', schwanken='Grenzen schwanken', zeitraffer='Zeitraffer am Himmel: zwei Windböen', karte='Stimmkarte fällt in die Urne', kippen='„verliert“: NEIN überwiegt', feder='Füller unterschreibt', ring='Lichtring läuft durch zwei Jahre', klack='Jahreszahl rastet um', urne='Urne und Waage fahren hoch', pult='Pult fährt hoch', ziffern='Große Ziffern fahren hoch', ziffern_ab='Ziffern fahren zurück', platten_auf='Glasplatten der Umfragen fahren hoch', platten_zu='Glasplatten schieben sich zum „Durchschnitt“ zusammen', platten_ab='Glasplatte fährt zurück', schalt='Anzeige schaltet um', folgen='Blase „Folgen“ erscheint (sehr leise)')
G49 = .98          # Netzbrummen (50 Hz und Obertöne) eine Spur tiefer: 49 Hz ist das G der Musik
def dichte(EV):
    """Weniger ist mehr: Gleichzeitiges zählt einmal, dichte Folgen werden ausgedünnt; sehr schnelle Karten werden zu einem einzigen Blättern"""
    MIN = dict(karte=.10 if SAAL else .30, block=.15, licht=.3, schalt=.25, klack=.2, blatt=.15); gut = []
    for e in EV:
        g = [q for q in gut if q['art'] == e['art'] and q['st'] == e['st']]
        if e['art'] == 'karte' and SAAL:
            lauf = [q for q in EV if q['art'] == 'karte' and any(p is not q and p['art'] == 'karte' and abs(p['t'] - q['t']) < .068 for p in EV) and q['t'] > wort('verliert') - .25]
            if len(lauf) > 4 and e['t'] >= lauf[0]['t'] - .16:
                if e is lauf[0]: gut.append(dict(e, art='kartenlauf', bis=lauf[-1]['t'], nr=0, letzter=True, db=-13.))
                continue
        if g and e['t'] - g[-1]['t'] < MIN.get(e['art'], 0): continue
        gut.append(dict(e, nr=len(g), letzter=not any(q['art'] == e['art'] and q['st'] == e['st'] and q['t'] > e['t'] for q in EV), db=PEGEL.get(e['art'], -20.) + STAERKE(e['k']) - (2. if SAAL and e['art'] == 'karte' and g and e['t'] - g[-1]['t'] < .17 else 0.)))
    return gut
def welle(k, t, n, zahl, runter, x, seed, wucht=1., breit=.3, spaet=.6):
    """Eine Welle aus kleinen Schlägen über einem weichen Antrieb: Man hört die Bewegung des ganzen Blocks und nur einzelne Sitze daraus. Die ersten Schläge kommen, wenn der erste Sitz ankommt (spaet), die letzten mit dem letzten"""
    R = np.random.default_rng(seed); m = int(np.clip(5 + 1.35 * zahl ** .5, 7, 34)); w = np.linspace(min(spaet, n * .45), n - .04, m) + R.uniform(-.028, .028, m); w[-1] = n - .04; o = R.permutation(max(len(KORN), m)) % len(KORN)
    for j, a in enumerate(w):
        q = KORN[o[j]]; u = j / (m - 1); v = -3.5 - 3.5 * R.random() - 2.5 * abs(2 * u - .9) + (1.5 if j == m - 1 else 0); r = (R.uniform(.74, .92) if SAAL else R.uniform(.52, .68)) * (1 - .10 * u if runter else .98 + .14 * u); k.lage(q[0], a, v * wucht, q[1], q[2], .003, .08, r, f=R.uniform(2300, 3800) if SAAL else R.uniform(3000, 5200), h=90, auf=True, p=float(R.uniform(-breit, breit)))
    zu = bogen(n + .25, .35)
    if SAAL: k.lage(gleit('sitz1', 3.36, 1.0, n + .25, 1.0, .82 if runter else 1.12), -.03, -9., 0., n + .25, .04, .12, 1., f=2600, h=90, zu=zu); k.lage(gleit('sitz5', 3.45, 1.25, n + .25, *((.95, .78) if runter else (.78, .98))), -.03, -13., 0., n + .25, .05, .15, 1., f=2000, h=140, zu=zu); k.lage(lang('stein4', .4, 4., n + .4, .3), -.05, -7., 0., n + .4, .08, .25, 1., f=240, tief=True, satt=.6, zu=bogen(n + .4, .4))
    else: k.lage(gleit('servo2', 2.12, .72, n + .25, *((.92, .60) if runter else (.60, .95))), -.03, -8., 0., n + .25, .04, .12, 1., f=4200, h=120, zu=zu); k.lage(gleit('hub3', 1.6, 2.2, n + .25, *((1.0, .72) if runter else (.72, 1.05))), -.03, -9., 0., n + .25, .05, .15, 1., f=700, h=50, satt=.5, zu=zu); k.lage(lang('schiene2', 8.3, 1.4, n + .2, .2), 0., -15., 0., n + .2, .06, .2, .8, f=6000, h=500, zu=bogen(n + .2, .5))
def spiel(e):
    t, bis, x, art, db, nr, zahl = (e[q] for q in ('t', 'bis', 'x', 'art', 'db', 'nr', 'zahl')); d = bis - t if bis else None; sd = int(t * 100); K = lambda sitz=None, tief=4., pl=0., was=None, nach=6., t_=None, raum=1.: Klang(t if t_ is None else t_, db + pl, was or NAME.get(art, art), x, sitz, tief, nach, raum); nd = lambda a, b, c: min(max(d or a, b), c)
    summ = lambda k, at, v, n, zu, f=2600: k.lage(lang('rohre1', 8., 20., n * G49 + .05, .5), at, v, 0., n * G49 + .05, .02, .08, G49, f=f, h=70, satt=.3, zu=zu)          # Lichtsumme
    if art == 'lichtwelle':          # sechs Lichtbänke im Sechzehntelraster der Musik, jede etwas weiter hinten im Raum, darunter Luft und Lichtsumme
        n = nd(1.6, .9, 1.9)
        if SAAL:
            with K(0., 7., nach=8, raum=1.2) as k:
                for j in range(6): q = j * .2727 * n / 1.65; c = j * 1.4; k.lage('licht1', q, -c, (6.42, 3.40, 9.72)[j % 3], 1.3, .001, .9, 1.02 - .02 * j, f=9000 - 1100 * j, h=60, auf=True, satt=.5, p=(-1) ** j * .28); k.lage('schalt4', q, -1.5 - 1.2 * c, .04, .9, .001, .6, .82 - .02 * j, f=7500 - 900 * j, h=110, auf=True, p=(-1) ** j * .28)
                k.lage('schlag1', 0., 0., 4.83, .75, .001, .4, .80, tief=True, auf=True, satt=.8); k.lage('whoosh', .0, -6., 1.48, .95, .05, .4, .62, h=50, satt=.5); summ(k, 0., -13., n + .6, [(0, .3), (.3 * n, 1.), (n, .5), (n + .6, 0)])
        else:
            with K(-t, 7., nach=8) as k:          # die Welle läuft hier schon über die Naht: 0,3 s Anlauf vor dem ersten Bild
                k.lage('raste3', -t, 0., 8.93, .16, .001, .08, .50, f=6000, h=90, auf=True); k.lage('licht1', -t, 0., 3.40, 1.6, .001, 1.1, .90, h=60, auf=True, satt=.6); k.lage('tief3', -t, 1., .05, 1.2, .002, .8, 1.25, tief=True, auf=True, satt=.9); summ(k, -.34, -7., n + .9, [(0, 0), (.30, 1.), (.8, .75), (n + .3, .25), (n + .9, 0)]); k.lage('whoosh', -.32, -5., 1.48, .95, .10, .4, .75, h=50, satt=.5)
                for j in range(1, 7): k.lage(KORN[j][0], .1364 * j - t, -2. - 1.6 * j, KORN[j][1], KORN[j][2], .002, .06, .62 - .015 * j, f=6000 - 500 * j, h=120, auf=True, p=(-1) ** j * .25); k.lage('licht1', .1364 * j - t, -5. - 1.8 * j, 9.72, .5, .002, .35, 1.1, f=3000, h=90, auf=True, p=(-1) ** j * .25)
    elif art == 'sitze_ab':          # auf dem Wort lösen sich die Sitze mit einem satten Schlag, danach die Welle
        n = nd(1.7, .7, 3.); db -= 4. * nr
        with K(0., 7., was=f'{NAME[art]} ({zahl:.0f}): Verriegelung löst sich mit sattem Schlag') as k:
            if SAAL: k.lage('sitz3', 0., 0., 8.18, .35, .001, .2, (.78, .86)[nr % 2], h=60, auf=True, satt=.4); k.lage('sitz8', 0., -1., .47, .30, .001, .2, .72, auf=True, h=80, satt=.4); k.lage('riegel1', 0., -6., .34, .16, .001, .08, .66, auf=True, h=150, f=4500); k.lage('schlag1', 0., 2., (4.83, 2.85)[nr % 2], .8, .001, .45, .78, tief=True, auf=True, satt=.9); k.lage('tief3', 0., -2., .05, 1.1, .002, .8, 1.15, tief=True, auf=True, satt=.8)
            else: k.lage('raste3', 0., 0., (8.93, 10.02)[nr % 2], .16, .001, .08, .46, f=7000, h=80, auf=True); k.lage('gatter', 0., 0., .04, .7, .001, .4, .92, h=70, auf=True, satt=.3); k.lage('schlag2', 0., -2., 5.05, .45, .001, .25, .80, auf=True, tief=True, satt=.6); k.lage('tief2', 0., 1., .06, 1.3, .002, .9, 1.2, tief=True, auf=True, satt=.9)
        with K(n - .04, 5., pl=-5.5, was='… und sinken als Welle in den Boden') as k:
            welle(k, t, n, zahl, True, x, sd)
            if not SAAL and nr == 0: z_ = max(.3, n - .8) * .8; k.lage(lang('zaehl3', 1.4, 1.2, z_, .02), .42, -14., 0., z_, .05, .25, .8, f=3600, h=250)          # die große Zahl zählt mit und steht rund 0,4 s vor dem Ende der Bewegung (letzter Sitz halb versunken)
    elif art == 'sitze_auf':
        n = nd(1.4, .7, 3.)
        with K(n - .04, 4., was=f'{NAME[art]} ({zahl:.0f})') as k: q = KORN[4 if SAAL else 1]; k.lage(q[0], 0., -3., q[1], q[2], .001, .1, .74 if SAAL else .52, f=4000, h=80, auf=True, satt=.4); welle(k, t, n, zahl, False, x, sd)
    elif art == 'alle_ab':
        n = nd(1.2, .8, 2.5)
        with K(0., 7., nach=9, raum=1.3) as k:
            if SAAL: k.lage('sitz3', 0., 0., 8.18, .35, .001, .2, .70, h=55, auf=True, satt=.4); k.lage('sitz8', 0., -2., .30, .4, .001, .25, .66, auf=True, h=80, satt=.4)
            else: k.lage('raste3', 0., -1., 8.93, .16, .001, .08, .42, f=6000, h=80, auf=True); k.lage('gatter', 0., 0., .04, .7, .001, .4, .82, h=70, auf=True, satt=.3)
            k.lage('schlag1', 0., 2., 4.83, .8, .001, .45, .72, tief=True, auf=True, satt=.9); k.lage('tief1', 0., 1., .02, 2.6, .01, 1.8, 1.1, tief=True, satt=.8)
        with K(n - .04, 6., pl=-5., was='… als eine große Welle von vorn nach hinten', nach=9, raum=1.3) as k: welle(k, t, n, zahl, True, 0., sd, .8, .55, .45)
    elif art == 'alle_auf':
        n = nd(2.4, 1.2, 4.)
        with K(n - .04, 4., nach=9, raum=1.2) as k:
            welle(k, t, n, zahl, False, 0., sd, .9, .55, .55)
            if SAAL: k.lage(lang('saal1', 40., 12., n + 1.6, 1.), -.1, -9., 0., n + 1.6, .5, .9, 1., f=5000, h=160, zu=[(0, .2), (.6 * n, 1.), (n, .8), (n + 1.6, 0)])          # leises Rücken und Rascheln eines Saals, der Platz nimmt; keine Stimmen im Vordergrund
            else: summ(k, 0., -13., n + .8, [(0, 0), (.7 * n, 1.), (n, .8), (n + .8, 0)])
    elif art == 'blatt':
        v = nimm('blatt'); n = nd(.5, .3, .8); db -= (0., 2.5, 3.5, 2.5, 4., 3., 4., 1.)[nr % 8]
        with K(None, 2., raum=.35) as k: k.lage(v[0], 0., 0., v[1], v[2], .03, .16, max(.8, min(1.3, v[2] / (n + .06))), f=8500, h=130, zu=[(0, .6), (.4 * n, 1.), (n + .1, .15)], p=-.15 + .1 * (nr % 4)); nr in (0, 7) and k.lage('stapel2', n - .03, -7., .54, .14, .002, .08, .62, f=2200, h=80, auf=True)
    elif art == 'schieben':
        n = nd(1., .5, 1.6)
        with K(None, 3., raum=.35) as k: k.lage(lang('blatt4', .1, 1.1, n + .1, .15), 0., 0., 0., n + .1, .06, .12, .92, f=8000, h=110, zu=bogen(n + .1, .3)); k.lage('stapel4', .10, -3., 33.35, n, .05, .15, 1., f=7000, h=200, zu=bogen(n, .3)); k.lage('blatt6', .3 * n, -4., .84, 1.1, .05, .2, 1.05, f=8000, h=150, p=.12)
    elif art == 'stapel':
        with K(0., 5., raum=.4) as k: k.lage('stapel2', 0., 0., .15, .20, .001, .1, .72, f=6000, h=70, auf=True, satt=.4); k.lage('stapel3', 0., -5., 3.82, .14, .001, .06, .85, f=7000, h=150, auf=True); k.lage('schlag2', 0., -6., 7.80, .25, .001, .15, 1.2, f=1500, auf=True, satt=.4)
    elif art in ('licht', 'lichtwechsel'):          # weiches Licht, ohne Klicken im Vordergrund
        with K(None, 3.) as k: k.lage('licht1', -.01, 0., 9.72, 1.1, .012, .8, 1.02 if art == 'licht' else .86, f=2800, h=80, auf=True, satt=.4); summ(k, -.05, -7., .9, [(0, 0), (.14, 1.), (.4, .5), (.9, 0)])
    elif art == 'huerde':
        n = nd(.8, .5, 1.5)
        with K(n, 4., nach=n + 4) as k:
            if SAAL: k.lage('schiene1', 0., -3., 3.0, n * .82, .06, .1, .82, f=4500, h=140, zu=bogen(n, .4)); k.lage(lang('stein5', .4, 2.8, n), 0., -5., 0., n, .08, .1, 1., f=500, tief=True, satt=.5, zu=bogen(n, .4)); k.lage('metallauf1', n, 0., .04, .6, .002, .4, .72, f=3500, h=90, auf=True)
            else: k.lage(gleit('servo2', 2.12, .72, n + .05, .6, .9), 0., -2., 0., n + .05, .04, .08, 1., f=5000, h=130, zu=bogen(n, .4)); k.lage('raste3', n, 0., 10.02, .14, .001, .07, .55, f=5500, h=90, auf=True); k.lage('metallauf1', n, -6., 1.57, .6, .002, .4, .66, f=3000, h=90, auf=True)
            summ(k, n - .05, -5., 1.4, [(0, 0), (.10, 1.), (.5, .5), (1.4, 0)], 3500)          # die Linie leuchtet auf
    elif art == 'saeule':
        n = nd(1.1, .6, 2.)
        with K(None, 6., nach=n + 4) as k:
            if SAAL: k.lage(gleit('stein7', .25, 1.9, n + .05, .72, .62), 0., 0., 0., n + .05, .06, .10, 1., f=2200, h=60, satt=.4, zu=bogen(n + .05, .28)); k.lage(lang('stein3', .3, 3.8, n + .1), 0., 0., 0., n + .1, .08, .12, .9, f=300, tief=True, satt=.7, zu=bogen(n + .1, .28)); k.lage('steinauf1', n * .80, -4., .0, .34, .002, .2, (.74, .80)[nr % 2], f=2600, h=60, auf=True, satt=.4)          # Bewegung endet weich
            else: k.lage(gleit('servo2', 2.12, .72, n, .52, .78), 0., 0., 0., n, .04, .10, 1., f=4200, h=100, zu=bogen(n, .3)); k.lage(gleit('hub3', 1.6, 2.2, n, .8, 1.1), 0., -2., 0., n, .05, .10, 1., f=800, h=50, satt=.6, zu=bogen(n, .3)); k.lage('raste3', n * .86, -1., (8.93, 10.02)[nr % 2], .16, .001, .08, .48, f=5000, h=80, auf=True); k.lage('schlag2', n * .86, -4., 5.05, .4, .001, .2, .95, auf=True, satt=.5)
    elif art == 'saeule_stopp':
        with K(0., 5.) as k:
            if SAAL: k.lage('steinauf2', 0., 0., .17, .34, .001, .2, .72, f=3000, h=60, auf=True, satt=.5); k.lage('schlag1', 0., -3., 2.85, .5, .001, .3, .95, tief=True, auf=True, satt=.6); k.lage('klirr1', .01, -13., 0., .4, .002, .3, .55, f=2500, h=250, auf=True)
            else: k.lage('metallauf1', 0., 0., .04, .7, .001, .5, .58, f=3000, h=70, auf=True, satt=.3); k.lage('raste3', 0., -4., 3.14, .14, .001, .07, .5, f=4500, h=90, auf=True); k.lage('tief4', 0., -1., .05, .9, .003, .6, 1.4, tief=True, satt=.7)
            summ(k, 0., -8., 1.0, [(0, 0), (.06, 1.), (.3, .5), (1., 0)], 3500)
    elif art == 'strahler':
        with K(0., 6., nach=8, raum=1.3) as k:
            k.lage('licht1', 0., 0., 3.40, 1.9, .001, 1.4, .92, h=60, auf=True, satt=.5); k.lage('schalt4', 0., -5., .04, 1.2, .001, .8, .80, f=5500, h=110, auf=True)
            if not SAAL: k.lage('raste3', 0., -4., 8.93, .16, .001, .08, .5, f=5500, h=90, auf=True); summ(k, 0., -8., 1.6, [(0, 0), (.05, 1.), (.6, .5), (1.6, 0)], 3500)
    elif art == 'sessel':
        n = nd(2., .8, 3.)
        with K(None, 4., nach=n + 3, raum=.8) as k:
            if SAAL: k.lage(lang('dreh2', 5.3, 1.95, n + .1, .25), 0., 0., 0., n + .1, .15, .3, 1., f=2200, h=70, zu=bogen(n + .1, .6)); k.lage('leder1', .30 * n, -5., 6.75, .55, .05, .2, .85, f=3000, h=120); k.lage('sitz1', .62 * n, -7., 4.30, .22, .02, .1, .8, f=2500, h=100)
            else: k.lage(gleit('servo2', 2.12, .72, .9, .45, .7), 0., 0., 0., .9, .06, .15, 1., f=3000, h=100, zu=bogen(.9, .35)); k.lage('raste3', .82, -3., 10.02, .14, .001, .07, .48, f=4000, h=90, auf=True); k.lage(lang('ringlauf2', .3, 2.4, n), 0., -5., 0., n, .3, .4, 1.2, f=1500, h=90, zu=bogen(n / 1.2, .5))
    elif art == 'zaehlen':          # Zählwerk aus echten Relais, gleichmäßig, weil auch die Zahl gleichmäßig läuft
        n = nd(1.9, .6, 4.)
        with K(None, 2., nach=n + 2) as k: k.lage(lang('zaehl1' if SAAL else 'zaehl3', 1.05 if SAAL else 1.2, 1.15, n * .8, .012), 0., -1., 0., n * .8, .03, .06, .8, f=2400 if SAAL else 3000, h=180, zu=[(0, .45), (.8 * n, .85), (n, 1.)]); summ(k, 0., -4., n + .15, [(0, .1), (.6 * n, .5), (n, 1.), (n + .15, 0)], 2200)
    elif art == 'marke':
        with K(0., 6.) as k:
            if SAAL: k.lage('sitz8', 0., 0., .47, .3, .001, .2, .70, f=4500, h=80, auf=True, satt=.4); k.lage('licht1', 0., -1., 6.42, 1.5, .001, 1.1, .96, f=5000, h=60, auf=True, satt=.5); k.lage('schlag1', 0., 0., 4.83, .6, .001, .35, .85, tief=True, auf=True, satt=.7)
            else: k.lage('raste3', 0., 0., 8.93, .16, .001, .08, .46, f=6000, h=80, auf=True); k.lage('licht1', 0., -2., 6.42, 1.4, .001, 1.0, .92, f=5000, h=60, auf=True, satt=.5); k.lage('tief3', 0., 0., .05, 1., .002, .7, 1.3, tief=True, auf=True, satt=.8)
    elif art == 'block':          # für jede Partei derselbe Klang
        v = nimm('relais'); db -= .6 * min(nr, 5)
        with K(0., 4.) as k: k.lage(v[0], 0., -1., v[1], v[2], .001, .10, .74 if SAAL else .55, f=4500, h=130, auf=True); k.lage('licht1', 0., 0., 9.72, .9, .003, .65, .98, f=3000, h=70, auf=True, satt=.5); summ(k, -.03, -7. if SAAL else -4., .7, [(0, 0), (.10, 1.), (.3, .5), (.7, 0)])
    elif art == 'glaswand':
        n = nd(1.2 if SAAL else .7, .5, 2.); e_ = n * (.88 if SAAL else .9)
        with K(e_, 5., nach=n + 4) as k:
            if SAAL: k.lage(lang('scheibe4', .35, 1.3, e_ + .05), 0., -3., 0., e_ + .05, .10, .05, .92, f=5000, h=90, zu=bogen(e_ * 1.06, .3)); k.lage('scheibe1', .1, -6., .25, e_ * .95, .10, .1, .9, f=6000, h=200, zu=bogen(e_, .3)); k.lage(gleit('hub3', 1.6, 2.2, e_, .7, .95), 0., -9., 0., e_, .08, .10, 1., f=600, h=50, satt=.5, zu=bogen(e_, .3)); k.lage('scheibe4', e_, 0., 1.68, .50, .002, .3, .80, f=4500, h=70, auf=True, satt=.4); k.lage('klirr1', e_ + .004, -7., 0., .44, .001, .3, .52, f=4000, h=200, auf=True)
            else: k.lage(gleit('servo2', 2.12, .72, e_, .7, 1.05), 0., -3., 0., e_, .03, .05, 1., f=5500, h=120, zu=bogen(e_ * 1.05, .3)); k.lage('scheibe2', 0., -5., .50, e_, .06, .08, 1., f=6000, h=200, zu=bogen(e_, .3)); k.lage('raste3', e_, 0., 8.93, .16, .001, .08, .5, f=6000, h=80, auf=True); k.lage('klirr1', e_, -3., 0., .44, .001, .32, .48, f=4000, h=180, auf=True); k.lage('schlag2', e_, -2., 5.05, .45, .001, .25, .9, tief=True, auf=True, satt=.6)
    elif art == 'glaswand_ab':
        n = nd(.8, .4, 1.6)
        with K(None, 4., nach=n + 3) as k:
            if SAAL: k.lage(lang('scheibe4', 6.75, 1.1, n + .05), 0., 0., 0., n + .05, .10, .15, .82, f=3500, h=90, zu=bogen(n + .05, .3)); k.lage('scheibe4', n * .9, -4., 8.0, .4, .01, .25, .75, f=2500, h=70, auf=True)
            else: k.lage(gleit('servo2', 2.12, .72, n, .95, .6), 0., 0., 0., n, .03, .06, 1., f=4000, h=110, zu=bogen(n, .3)); k.lage('raste3', n * .9, -4., 10.02, .14, .001, .07, .45, f=4000, h=80, auf=True)
    elif art == 'schwanken':          # Licht wandert hin und her: Lichtsumme schwillt im selben Takt
        n = nd(1.2, .5, 2.5); f_ = 1.25 if SAAL else 1.6; u = np.linspace(0, n, 60)
        with K(None, 3., nach=n + 2) as k: summ(k, 0., 0., n, [(a, abs(np.sin(2 * np.pi * f_ * a)) ** .8 * np.sin(np.pi * a / n) ** .5) for a in u], 2400); k.lage(lang('fahrt3', 40., 6., n), 0., -5., 0., n, .15, .2, 1., f=2500, h=300, zu=[(a, abs(np.sin(2 * np.pi * f_ * a)) * np.sin(np.pi * a / n) ** .5) for a in u])
    elif art == 'zeitraffer':          # Tag und Nacht ziehen zweimal vorüber: je Nacht eine Windböe; die Anzeige schaltet auf 2028 und 2029 um
        n = nd(2.6, 1., 4.); a = np.arange(int((n + .5) * SR)) / SR; u = ss(0, n, a); g = (.28 + .72 * np.sin(2 * np.pi * u) ** 2) * ss(0, .35, a) * (1 - ss(n - .3, n + .5, a))
        with K(None, 7., nach=n + 4) as k:
            k.quelle = 'wind3+wind2'; k.lage(eben(s('wind3')[int(41. * SR):][:len(a)]), 0., 0., fi=.05, fo=.2, f=3200, h=120, zu=g); k.lage(eben(s('wind2')[int(88. * SR):][:len(a)], .8), 0., 0., fi=.05, fo=.2, f=700, h=45, zu=g, tief=True, satt=.6)
            for q in (.25, .75): b = n * float(np.interp(q, ss(0, 1, np.linspace(0, 1, 400)), np.linspace(0, 1, 400))); k.lage('whoosh', b - .42, -4., 1.48, .95, .08, .4, .8, h=50, satt=.5, p=.3 if q > .5 else -.3)
        for j, q in ((1, 1.03 / 2.6), (2, 2.03 / 2.6)):
            b = n * float(np.interp(q, ss(0, 1, np.linspace(0, 1, 400)), np.linspace(0, 1, 400)))
            with Klang(t + b, -18., f'Anzeige schaltet auf {2027 + j} um', x, 0., 2.) as k: v = nimm('relais'); k.lage(v[0], 0., 0., v[1], v[2], .001, .1, .72, f=4500, h=130, auf=True); k.lage('schalt4', 0., -7., .04, .6, .001, .4, .9, f=3500, h=150, auf=True)
    elif art == 'karte':
        with K(0., 3., raum=.5) as k:
            if SAAL: v = nimm('karte'); k.lage(v[0], 0., 0., v[1], v[2], .002, .12, .92 + .05 * (nr % 3), f=6500, h=120, auf=True); k.lage('klirr2', .003, -15., 0., .3, .002, .2, .62, f=2800, h=300, auf=True)          # Karte auf Karte, der Glaskasten schwingt leise mit
            else: k.lage(('klirr1', 'klirr2')[nr % 2], 0., 0., 0., .4, .001, .25, (.58, .52, .55, .50)[nr % 4], f=2600, h=200, auf=True); k.lage('brief1', 0., -3., .14, .2, .002, .1, .8, f=3500, h=120, auf=True)          # Glaskarte, gedämpft
    elif art == 'kartenlauf':          # der NEIN-Stapel wächst schnell: Karten blättern
        n = nd(.5, .25, 1.)
        with K(None, 3., was='NEIN-Karten blättern schnell auf den Stapel', raum=.5) as k: k.lage(lang('karten2', .19, .62, n + .1, .04), 0., 0., 0., n + .1, .02, .06, 1., f=6000, h=120, zu=[(0, .6), (.5 * n, 1.), (n + .1, .7)]); k.lage('brief1', n + .06, -1., .14, .24, .002, .12, .85, f=5000, h=100, auf=True)
    elif art == 'kippen':
        with K(0., 6.) as k:
            if SAAL: v = nimm('relais'); k.lage(v[0], 0., -1., v[1], v[2], .001, .1, .68, f=4500, h=110, auf=True); k.lage('licht1', 0., 0., 3.40, 1.4, .001, 1.0, .88, f=4000, h=60, auf=True, satt=.5); k.lage('tief4', 0., -2., .05, .9, .004, .6, 1.4, tief=True, satt=.6)
            else: k.lage('raste3', 0., -2., 3.14, .14, .001, .07, .5, f=4500, h=80, auf=True); k.lage('ringlauf2', .02, -5., .35, .9, .06, .3, .95, f=1600, h=70, zu=bogen(.95, .4)); k.lage('metallauf1', .24, 0., .04, .7, .002, .5, .56, f=2600, h=70, auf=True, satt=.3); k.lage('tief4', .24, -1., .05, .9, .004, .6, 1.4, tief=True, satt=.6)          # Balken kippt und schlägt weich an
    elif art == 'feder':
        n = nd(1., .4, 2.); a = (21.62, 2.62)[SAAL]
        with K(None, 2., nach=n + 2, raum=.3) as k: k.lage('feder1', 0., 0., a, n, .01, .06, 1., f=8500, h=160); k.lage('feder2', 0., -5., 1.12, min(n, .62), .02, .08, .9, f=5000, h=160); k.lage('stapel2', n, -4., .54, .10, .001, .05, .9, f=3000, h=150, auf=True)
    elif art == 'ring':          # Lagerlauf mit feinen Monatsrasten, folgt dem weichen An- und Auslaufen
        n = nd(1.6, .6, 3.); u = np.linspace(0, 1, 600); s5 = u ** 3 * (u * (6 * u - 15) + 10); w = np.interp((np.arange(12) + .5) / 12, s5, u) * n
        with K(None, 5., nach=n + 3) as k:
            k.lage(lang('ringlauf2', .3, 2.4, n + .1), 0., 0., 0., n + .1, .10, .15, 1., f=2200, h=60, satt=.4, zu=bogen(n + .1, .3)); k.lage(gleit('servo2', 2.12, .72, n, .55, .85), 0., -5., 0., n, .08, .12, 1., f=3500, h=120, zu=bogen(n, .4)); k.lage('whoosh', .5 * n - .45, -4., 1.48, .95, .08, .4, .85, h=50, satt=.4)
            for j, q in enumerate(w): v = KORN[(0, 2, 5, 8)[j % 4]]; k.lage(v[0], float(q), -6., v[1], v[2], .001, .05, .62 + .02 * (j % 3), f=4500, h=150, auf=True, p=.3 * np.sin(j))
    elif art == 'klack':
        with K(0., 5.) as k: k.lage('raste3', 0., 0., (8.93, 10.02)[nr % 2], .16, .001, .08, .44, f=5500, h=80, auf=True); k.lage('schlag2', 0., -1., 5.05, .4, .001, .25, .95, auf=True, satt=.5); k.lage('tief4', 0., -4., .05, .6, .003, .4, 1.5, tief=True, satt=.6)
    elif art in ('ziffern', 'urne', 'pult'):          # Antrieb fährt an, am Ende rastet es ein
        n = {'ziffern': .72, 'urne': d or .9, 'pult': d or .9}[art]; start = art == 'ziffern' and e['st'] == 1; pl = 5. if start else 0.
        with K(n, 6., pl=pl, was=NAME[art]) as k:
            k.lage(gleit('servo2', 2.12, .72, n + .03, .50, .82), 0., -3., 0., n + .03, .03, .05, 1., f=4500, h=110, zu=bogen(n * 1.08, .3)); k.lage(gleit('hub3', 1.6, 2.2, n + .03, .75, 1.05), 0., -4., 0., n + .03, .04, .06, 1., f=700, h=50, satt=.6, zu=bogen(n * 1.08, .3)); k.lage('raste3', n, 0., 8.93, .16, .001, .08, .48, f=6000, h=80, auf=True); k.lage('schlag2', n, -1., 5.05, .45, .001, .25, .88, auf=True, tief=True, satt=.6)
            if start: k.lage('tief3', n, -1., .05, .9, .002, .6, 1.4, tief=True, auf=True, satt=.8)
    elif art in ('ziffern_ab', 'platten_ab'):
        n = nd(.5, .3, 1.)
        with K(None, 4.) as k: k.lage(gleit('servo2', 2.12, .72, n, .85, .52), 0., 0., 0., n, .03, .06, 1., f=3500, h=110, zu=bogen(n, .3)); k.lage('schlag2', n * .92, -4., 7.80, .25, .002, .15, .9, f=2500, auf=True, satt=.4)
    elif art == 'platten_auf':          # acht Platten kurz nacheinander: ein Antrieb, vier gedämpfte Glasrasten
        n = nd(.75, .4, 1.5)
        with K(None, 5., nach=n + 4) as k:
            k.lage(gleit('servo2', 2.12, .72, n + .3, .55, .9), 0., -2., 0., n + .3, .04, .10, 1., f=5000, h=120, zu=bogen(n + .3, .3)); k.lage('scheibe2', 0., -4., .5, n + .2, .08, .15, 1., f=6000, h=180, zu=bogen(n + .2, .3))
            for j in range(4): k.lage(('klirr1', 'klirr2')[j % 2], .45 + j * .2 * n / .75, -3. - 1.2 * j, 0., .4, .001, .28, .50 + .03 * j, f=3200, h=180, auf=True, p=.15 * (-1) ** j); k.lage('raste2', .45 + j * .2 * n / .75, -5. - j, (.27, 1.07)[j % 2], .12, .001, .06, .6, f=4500, h=120, auf=True, p=.15 * (-1) ** j)
    elif art == 'platten_zu':          # Platte auf Platte: sieben schnelle Glasschläge, der letzte satt
        n = nd(.64, .4, 1.5); a = .55 * n
        with K(n, 6., nach=n + 4) as k:
            k.lage('scheibe1', 0., -7., .9, n, .05, .06, 1., f=5000, h=120, zu=bogen(n, .3))
            for j, q in enumerate(np.linspace(a, n, 7)): o = -8. + 1. * j if j < 6 else 0.; k.lage(('klirr1', 'klirr2')[j % 2], float(q), o - 2., 0., .4, .001, .28, .46 + .015 * j, f=4500, h=170, auf=True); k.lage('raste2', float(q), o - 3., (.27, 1.07, 1.96)[j % 3], .12, .001, .06, .55, f=5000, h=120, auf=True)
            k.lage('scheibe4', n, -1., 1.68, .5, .001, .3, .78, f=4000, h=70, auf=True, satt=.4); k.lage('schlag2', n, -2., 5.05, .45, .001, .25, .85, tief=True, auf=True, satt=.6)
    elif art == 'folgen':
        with K(None, 0., raum=0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)
    else:
        v = nimm('relais')
        with K(0., 1.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .1, .8, f=5000, h=150, auf=True)
GUT = dichte(EV)
for e in GUT:
    try: spiel(e)
    except Exception as f: print(f"ACHTUNG: {e['t']:.2f} {e['art']} ließ sich nicht vertonen: {f!r}")

# ==== Schnelle Kamerafahrten: nur ein Hauch Luft, Lage und Stärke aus den Stützen in src/kamera.js ====
def fahrten():
    try: K = [list(map(float, m.split(','))) for m in re.findall(r'\[\s*(-?[\d.]+(?:\s*,\s*-?[\d.]+){8})\s*\]', open(f'{ZO}/src/kamera.js', encoding='utf-8').read())]
    except Exception as f: print('kamera.js nicht lesbar, keine Luft bei Kamerafahrten:', f); return []
    K = [k for i, k in enumerate(K) if 0 <= k[0] < L and all(k[0] > q[0] for q in K[:i])]; out = []
    for a, b in zip(K, K[1:]):
        n = b[0] - a[0]; w = (a[6] * b[6]) ** .5; m = float(np.linalg.norm(np.subtract(b[1:4], a[1:4])) / w + abs(np.log(b[6] / a[6])) + np.hypot(b[4] - a[4], b[5] - a[5]) / 35)
        if m / n > 1.5 and a[0] > 3.5: out.append(((a[0] + b[0]) / 2, n, m / n, float(np.sign(a[4] - b[4]))))
    return out
FAHRT = fahrten()
for i, (t, n, v, x) in enumerate(FAHRT):
    if (0, 'fahrt') in AUS: break
    n = float(np.clip(n, .7, 1.8)); r = float(np.clip(.95 / n, .6, 1.2))
    with Klang(t, -19.5 + float(np.clip(6 * np.log10(v / 2.5), -2, 2.5)), 'Schnelle Kamerafahrt: Hauch Luft', .3 * x, None, 4., 3., .6) as k: k.lage('whoosh', -.42 / r, 0., 1.48, .95, .10, .4, r, h=55, satt=.5); k.lage(lang('fahrt3', 8. + 5 * i, 4.5, n + .2), -n / 2 - .1, -3., 0., n + .2, .1, .1, 1., f=3200, h=250, zu=bogen(n + .2, .8))

# ==== Nachhall (Faltung im Ring, bleibt damit nahtlos): großer ruhiger Saal mit 1,6 s oder trockenes Studio mit 0,5 s ====
R = np.random.default_rng(7); T60, WEG, HV, HF = (1.6, -13.5, .026, 2800) if SAAL else (.5, -20., .012, 4200); n = int(T60 * 1.1 * SR); h = R.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / SR / T60)[:, None]; h[:int(HV * SR)] = 0; dumpf = lp(h, 1100); u = np.exp(-3.5 * np.arange(n) / SR / T60)[:, None]; h = band(h * u + dumpf * (1 - u), 150, HF); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (WEG / 20) * np.fft.irfft(np.fft.rfft(hallweg, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Bett, durchgehend und über die Naht hinweg: Saal = leerer großer Raum · Studio = Luft und Lichtsumme, die der Helligkeit des Saals (HELL in kamera.js) folgt ====
def schleife(name, a, X=1.5): q = s(name)[int(a * SR):int((a + X) * SR) + N]; j = int(X * SR); y = q[j:j + N].copy(); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); return y          # das Ende läuft in den Vorlauf des Anfangs über
PB = lambda x, d: x * VREF * lin(d) / np.sqrt((band(x, 200, 14000) ** 2).mean()); tt = np.arange(N) / SR
if SAAL: bett = PB(rund(lambda q: hp(q, 120), schleife('raum2', 20.)), -32.) + PB(rund(lambda q: band(q, 200, 5000), schleife('saal2', 20.)), -44.)
else:
    try: he = [list(map(float, q)) for q in re.findall(r'\[([\d.]+),\s*([\d.]+)\]', re.search(r'HELL = \[(.*?)\];', open(f'{ZO}/src/kamera.js', encoding='utf-8').read(), re.S)[1])]; hell = np.interp(tt, *zip(*(he + [[L, he[0][1]]])))
    except Exception: hell = np.ones(N)
    q = s(lang('rohre1', 7., 28., (L + 1.6) * G49 + .1, 1.)); q = resample(q, int(len(q) / G49), axis=0); j = int(1.5 * SR); y = q[j:j + N].copy(); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); bett = PB(rund(lambda q: hp(q, 120), schleife('raum1', 20.)), -35.) + PB(rund(lambda q: lp(hp(q, 60), 1500), y), -36.) * (.35 + .65 * hell)[:, None]
ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]; bett = bett * duck          # Bett und Musik weichen der Stimme sanft um bis zu 5 dB

# ==== Musik „Displaced“, taktgenau aus der Aufnahme gesetzt (Takte ab 0): 23 ohne Bassschlag unter „Wäre heute Bundestagswahl“, der Schlag setzt mit Takt 24 bei 2,18 s ein, genau wenn die Plätze der Union versinken;
#      24,0 bis 30,5 s wieder ohne Schlag (22, 23, 39: „Aber wer könnte dann regieren?“ bis zur 316), mit „Zu zweit …“ zurück (40–52); zur Schlussfrage 21 und 22 ohne Schlag, die über die Naht natürlich in 23 und 24 weiterlaufen ====
mu = s('musik'); FOLGE = [23, *range(24, 34), 22, 23, 39, *range(40, 53), 21, 22]; assert len(FOLGE) == 29; X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * TAKT * SR); mus = np.zeros((N, 2))
for i, m in enumerate(FOLGE):
    a, b = tk(i), tk(i + 1) if i < 28 else N; mus[a:b] = mu[tk(m):tk(m) + b - a]; nx = FOLGE[(i + 1) % 29]
    if nx != m + 1: mus[b - X:b] = mus[b - X:b] * np.cos(ko) + mu[tk(nx) - X:tk(nx)] * np.sin(ko)          # Schnitt genau auf der Eins, 45 ms davor überblendet

# ==== Mischung auf dem Ring ====
SP = (500, 4000); fx = np.tanh(fx / .62) * .62          # sanft gesättigt, damit einzelne Spitzen den Begrenzer nicht auf die Stimme drücken
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg fast gar nicht
u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO, SBT = sb(u), sb(m), sb(o), sb(bett); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
EIN = wort('SPD') + .55; WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); VQ = np.where(WA < EIN, VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ); SOLL = np.where(WA < EIN, 6.5, 10.5); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, EIN - .3, EIN + .2, L - .3, L), (1, 1, 0, 0, 1))[:, None]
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
    tmp = f'{TMP}/{ZN}_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{ZO}/{ZN}_{kind}.flac'
    pre = 'asplit[a][b];[b]highpass=f=200:p=2[c];[a][c]sidechaincompress=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'          # der Verdichter hört nur über 200 Hz zu, damit tiefe Schläge die Stimme nicht wegdrücken
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.80:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={VL}:end_sample={VL + N},asetpts=PTS-STARTPTS'
    for _ in range(6):                                      # Lautheit −14 LUFS einmessen (nur der Umlauf selbst)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-filter_complex', kette() + ',ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); tp = float(r[r.rindex('Peak:') + 5:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter_complex', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(os.path.basename(ziel), round(lu, 2), 'LUFS,', tp, 'dBTP, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if SCH:
    KL = lambda t: f'{t:.2f}'.replace('.', ','); sp = lambda x: rund(lambda q: rms(band(q, *SP), .05)[:, None], x)[::480, 0]; a, f_, u = sp(vo), sp(fxn), sp(mus); ref = np.percentile(a, 90); breit = rund(lambda q: rms(band(q, 200, 8000), .05)[:, None], fxn)[::480, 0] / VREF
    fertig = {k: s(f'{ZO}/{ZN}_{k}.flac') for k in ('music', 'nomusic')}; print(sum(not e['plan'] for e in EV), 'Ereignisse aus dem Bild,', sum(e['plan'] for e in EV), 'aus dem Plan,', len(GUT), 'gespielt; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N); print('Schnelle Kamerafahrten:', ', '.join(f'{KL(t)} s ({v:.1f})' for t, _, v, _ in FAHRT))
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(28 * SR), int(30 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    if FEHL: print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz)
    fq = (sb(fxn) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]
    i = np.concatenate([IX[k] for k in np.where(WA < EIN)[0]]); i = i[vq[i] > laut * .01]; print('Einstieg bis', KL(EIN), 's: Geräusche', round(float(10 * np.log10(vq[i].mean() / fq[i].mean())), 1), 'dB unter der Stimme (500–4000 Hz, nur gesprochene Stellen)'); print('Abstand Stimme zu Geräuschen je Wort (dB), Einstieg:', ', '.join(f'{w} {d:.0f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:12]), '| unter 9 dB:', sum(d < 9 for _, d, t in WL if t >= EIN), '| unter 5 dB am Anfang:', sum(d < 5 for _, d, t in WL if t < EIN))
    # 3. Verlauf
    top = []; b2 = breit.copy()
    for _ in range(9): j = int(np.argmax(b2)); top.append((j / 100, dB(breit[j]))); b2[max(0, j - 40):j + 40] = 0
    print('Lauteste Stellen der Geräusche (dB gegen das laute Zehntel der Stimme):', ', '.join(f'{KL(t)} s {v:+.1f}' for t, v in top)); print('Geräusche je Sekunde (lautestes 50-ms-Stück):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); print('Stärkste Ausweichbewegung im Sprachband:', round(float(g.min()), 1), 'dB; Bett allein (Median, 200–8000 Hz):', round(float(np.median(dB(rms(band(bett, 200, 8000), .05)[::480] / VREF))), 1), 'dB')
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB'); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Harte Stimmanlaute um höchstens {-dg.min():.1f} dB begrenzt; Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % 29]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % 29] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'; FN = 'Saal' if SAAL else 'Studio'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(rf'(<!-- Plan {FN} Anfang -->\n).*?(<!-- Plan {FN} Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    print('Benutzte Aufnahmen:', ' '.join(sorted({n for z in PLAN for n in re.findall(r'`(\w+)`', z[1])} | {'musik'} | ({'raum2', 'saal2'} if SAAL else {'raum1', 'rohre1'}))))
    np.savez(f'{TMP}/{ZN}_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), bett=bett.astype(np.float32))
