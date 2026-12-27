# Ton „Kennst du alle 6 Zeichen?“, zweite Nachtfahrt (Regen, Nebel, Wald, Baustelle, Hubschrauber): nahtlose Schleife in Stereo (26 Takte bei 110 BPM = 56,727 s)
#   python audio_zeichen3.py [-v] [--ereignisse datei.json]   → mix_zeichen3_music.flac (mit Musik) und mix_zeichen3_nomusic.flac (nur Stimme und Geräusche)
#   --ziel <ordner> legt die Mischungen woanders ab (Probelauf, SOUNDS.md bleibt dann unberührt)
#   --liste zeigt nur, welche Bewegung welchen Klang bekommt (wenige Sekunden, mischt nichts)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Bewegungen aus dem Film: ereignisse.json = window.EREIGNISSE von video.html ([{station, t, bis, art, x, staerke}], station = Nummer ab 1 oder Name). Fehlt die Datei, gilt der eigene Plan aus Wortzeiten und strecke.js (PLANUNG).
# Abgleich: Meldet eine Station eine Klangart, gelten ihre Zeiten, sonst der Plan. Was weder Plan noch Wörterliste kennt, bleibt stumm und wird gemeldet. AUS = {…} schaltet einzelne Klänge ab.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau, Ausweichen und Lautheit wie in ../autozeichen/audio_autozeichen.py. Quellen: SOUNDS.md.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{D}/ereignisse.json'; ZIEL = sys.argv[sys.argv.index('--ziel') + 1] if '--ziel' in sys.argv else D
Q = {os.path.basename(f)[:-8]: f for o in ('nato', 'ohnesteuern', 'autozeichen', 'zeichen', 'zeichen3') for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')}          # eigene Aufnahmen gehen vor
AUS = set()          # z. B. {'blinker', 'folgen'}: diese Klangarten bleiben stumm

# ==== Zeiten ====
_z = open(f'{D}/src/zeit.js', encoding='utf-8').read(); SATZ = json.loads(re.search(r'SATZ = (\{.*?\});', _z, re.S)[1]); WORTE = json.loads(re.search(r'WORTE = (\[\[.*?\]\]);', _z, re.S)[1])
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]; TAKT = 240 / 110; SR = 48000; TAKTE = 26; N = round(TAKTE * TAKT * SR); L = N / SR
def im(satz, s, nr=0): return [a for w, a, b in WORTE if re.sub('[.,?!:]', '', w) == s and B(satz) - .02 <= a <= E(satz) + .02][nr]
FOLGEN = B('blau') + .4
STATION = ['bruecke', 'nebel', 'laster', 'wald', 'baustelle', 'dach', 'bucht', 'auto']
VON = [(53.85, 'bruecke'), (49.25, 'bucht'), (43.05, 'dach'), (36.55, 'baustelle'), (27.55, 'wald'), (19.95, 'laster'), (12.1, 'nebel'), (0, 'bruecke')]          # wem die Kamera wann gehört

# ==== Eigener Plan: (Station, Klangart, Beginn, Ende oder None, Seite −1 … 1, Stärke) ====
W5 = [im('fuenf', w) + d for w, d in (('Fünf', .02), ('Zeichen', .02), ('kommen', .02), ('noch', .02), ('noch', .30))]; BLINK = 37.9, .68, .354          # Blinker des roten Autos wie in strecke.js: Beginn, Periode, an
LAUF = im('bake', 'Fallen') + .03; _l = LAUF - TAKT / 2 * int((LAUF - 36.6) / (TAKT / 2)); GLANZ = LAUF, im('bake', 'links') + .57          # Lauflicht und fließender Streifen wie in s5_baustelle.js
HUFE = [(33.30, .8, .5), (33.42, .7, .5), (33.85, .3, .8), (34.02, .1, 1), (34.45, -.25, 1), (34.62, -.45, .9), (35.05, -.8, .5)]          # erster Bodenkontakt je Laufpaar (rehLauf in reh_modell.js), außen Gras, innen Asphalt
PLANUNG = [('bruecke', 'panzer', 2.94, 4.16, -.7, 1), ('bruecke', 'stahl', 54.62, None, 0, .35), ('bruecke', 'auftakt', .04, None, 0, 1), ('bruecke', 'stahl', 1.59, None, -.2, .9), ('bruecke', 'stahl', 2.42, None, -.3, .6), ('bruecke', 'schild', im('klasse', 'Lastenklasse') - .1, None, -.1, .5),
           ('bruecke', 'kamerazug', 6.7, 9.2, 0, 1), *[('bruecke', 'lichtpunkt', t, None, -.3 + .15 * i, 1) for i, t in enumerate(W5)], ('bruecke', 'nebelbank', 10.9, 12.2, 0, 1),
           ('nebel', 'gegenverkehr', 13.4, 15.2, -.7, 1), ('nebel', 'pfosten', im('pfosten', 'Rechteck'), None, .35, 1), ('nebel', 'punkte', im('pfosten', 'zwei'), None, -.35, 1),
           ('laster', 'gischt', 20.0, 27.0, .2, 1), ('laster', 'schild', im('laster', 'A'), None, 0, .9), ('laster', 'fragezeichen', im('laster', 'verrate'), None, 0, 1), ('laster', 'ueberholen', 24.75, 25.5, .3, 1), ('laster', 'raeder', 24.3, 27.2, .7, 1),
           ('wald', 'blau', 28.05, 29.4, .3, 1), ('ov', 'folgen', FOLGEN + .06, None, .35, 1), ('wald', 'rehkopf', 29.83, 30.23, .4, 1), ('wald', 'autovorbei', 30.6, 32.6, -.4, 1), ('wald', 'bremsen', 32.75, 34.15, 0, 1), ('wald', 'rascheln', 32.72, 33.0, .6, 1),
           *[('wald', 'huf', h[0], None, *h[1:]) for h in HUFE], ('wald', 'rascheln', 35.0, 35.6, -.8, .7), ('auto', 'anfahren', 35.25, 37.0, 0, .8),
           *[('baustelle', 'leuchte', _l + .132 * i, None, .6 - .3 * i, 1 - .15 * i) for i in range(4)], ('baustelle', 'langsam', 36.9, 39.3, 0, .8), ('baustelle', 'streifen', *GLANZ, .1, 1), ('baustelle', 'luftzug', 40.75, 42.6, .3, .8), ('auto', 'blinker', BLINK[0], 42.3, -.4, 1), ('auto', 'davon', 41.9, 44.4, -.1, 1),
           ('dach', 'gras', 43.6, 45.0, .4, 1), ('dach', 'schild', im('dach', 'Dach'), None, .3, .9), ('dach', 'hubschrauber', 44.6, 49.6, 0, 1), ('dach', 'suchlicht', im('dach', 'Kontrolle'), None, .3, 1), *[('dach', 'springt', t, None, -.2 - .15 * i, 1 - .1 * i) for i, t in enumerate((im('dach', 'Hier') - .04, im('dach', 'verläuft') + .27, im('dach', 'Gasleitung') - .04, im('dach', 'Gasleitung') + .42))],
           ('bucht', 'rolltaus', 48.2, 51.3, .4, 1), *[('bucht', 'tick', 48.70 + .68 * i, None, .4, 1 - .2 * i) for i in range(3)], ('bucht', 'schild', im('frage', 'A'), None, .2, .8), ('bucht', 'druckluft', 51.42, 52.0, .3, .8), ('bucht', 'druckluft', 52.02, 52.45, .3, 1), ('bucht', 'passieren', 52.4, 53.7, .5, .8)]
NAH = dict(panzer=3.55, gegenverkehr=14.3, autovorbei=31.6, hubschrauber=45.38); ACHSEN = 24.24, 24.96, 25.94          # nächster Punkt und Achsen in Bildmitte, aus den Kamerastützen gerechnet: gilt, wenn ein langes Ereignis keinen Punkt nennt
MITTIG = {'fragezeichen'}

# ==== Wörter der Stationen → Klangart (Umlaute aufgelöst, erste passende Zeile zählt; Station None = alle) ====
WOERTER = [(None, r'(kamera|wir) (gleit|schwenk|folgt|faehrt)|^schwenk|regen|tropf|dunst|wabert|staub|zittern|bebt|federt|leitwerk|schatten|atem', 'stumm'), (None, r'folgen|blase', 'folgen'), (None, r'fragezeichen', 'fragezeichen'),
           (('bruecke',), r'pulst|fleck', 'schild'), (('bruecke',), r'fuenf|lichtpunkt|lichter|licht an|laterne', 'lichtpunkt'), (('bruecke',), r'rumpel|kante|fuge|stoss|schlag|stahl|traeger|uebergang|platte', 'stahl'), (('bruecke',), r'panzer|kette|motor|vorbei', 'panzer'), (('bruecke',), r'nebel|taucht|sink', 'nebelbank'), (('bruecke',), r'steig|flug|fliegt|portal|zug|kamera', 'kamerazug'), (('bruecke',), r'schild|leucht|strahl|50|90|pfeil|licht', 'schild'),
           (('nebel',), r'fahrzeug|gegen|auto|wagen|vorbei|entgegen', 'gegenverkehr'), (('nebel',), r'punkt', 'punkte'), (('nebel',), r'rechteck|pfosten|leucht|strahl|reflekt|licht', 'pfosten'), (('nebel',), r'nebel|laster', 'stumm'),
           (('bucht',), r'panzer', 'stumm'), (('laster', 'bucht'), r'druckluft|zisch|feststell|luft', 'druckluft'), (('bucht',), r'roll|brems|laster|motor|steht', 'rolltaus'), (('bucht',), r'blink', 'tick'), (('bucht',), r'vorbei', 'passieren'), (('laster',), r'vorbei|vorueber', 'raeder'), (('laster',), r'ueberhol|schwenk|zieht|heraus|raus', 'ueberholen'), (('laster',), r'rad|raed|achse', 'raeder'), (('laster',), r'plane|flatter|spanngurt|gurt', 'plane'), (('laster',), r'gischt|motor|laster|fahrt|rauscht|spray', 'gischt'), (('laster', 'bucht'), r'tafel|schild|\ba\b|leucht|strahl|licht', 'schild'),
           (('wald',), r'kopf|lauscht|ohr', 'rehkopf'), (('wald',), r'raschel|busch|unterholz|laub|gebuesch', 'rascheln'), (('wald',), r'huf|sprung|spring|tritt|landet|galopp|setzt auf|reh', 'huf'), (('wald',), r'blau|reflekt|pfosten|schimmer|leucht|licht', 'blau'),
           (('wald', 'auto', 'baustelle'), r'anfahr|faehrt an|faehrt weiter|losfahr', 'anfahren'), (('wald', 'auto'), r'brems', 'bremsen'), (('auto', 'baustelle', 'wald'), r'blink', 'blinker'), (('auto', 'baustelle'), r'davon|weg\b|beschleun', 'davon'), (('auto', 'baustelle'), r'spur|hinueber|wechsel', 'langsam'), (('wald', 'auto'), r'auto|vorbei', 'autovorbei'),
           (('baustelle',), r'luftzug|fahrt an', 'luftzug'), (('baustelle',), r'streifen|fliess|pfeil', 'streifen'), (('baustelle',), r'leuchte|lauflicht|lampe|licht', 'leuchte'), (('baustelle',), r'bagger|motor|aggregat|rundum|baustelle|hydraulik', 'stumm'), (('baustelle',), r'auto|reifen', 'langsam'), (('baustelle',), r'bake|schild', 'schild'),
           (('dach',), r'gras|halme', 'gras'), (('dach',), r'spring|pfahl|naechste|leitung|linie', 'springt'), (('dach',), r'suchlicht|kegel|scheinwerfer|lichtkegel|streift', 'suchlicht'), (('dach',), r'hub|heli|rotor|fliegt', 'hubschrauber'), (('dach',), r'dach|haube|schild|leucht|licht', 'schild'), (None, r'licht|leucht|strahl|schein|glanz', 'schild')]
EINMAL = {'panzer', 'gischt', 'rolltaus', 'hubschrauber', 'kamerazug', 'nebelbank', 'autovorbei', 'bremsen', 'gegenverkehr', 'davon', 'anfahren', 'ueberholen', 'langsam', 'luftzug', 'gras', 'passieren', 'raeder', 'suchlicht', 'rehkopf', 'folgen', 'blau', 'streifen', 'auftakt'}
glattwort = lambda s: s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss').replace('_', ' ')
def ort(e, t):
    s = e.get('station')
    if isinstance(s, (int, float)) and 1 <= s <= len(STATION): return STATION[int(s) - 1]
    s = glattwort(str(s or '')); return next((k for k in STATION if k in s), None) or next(n for a, n in VON if t % L >= a)
def lesen():
    if not os.path.exists(EDAT): print('Noch keine ereignisse.json, es gilt der eigene Plan aus den Wortzeiten und strecke.js'); return []
    out = []; roh = json.load(open(EDAT, encoding='utf-8')); roh = roh if isinstance(roh, list) else roh.get('ereignisse', [])
    for e in roh:
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        z = lambda k, v: float(e[k]) if isinstance(e.get(k), (int, float)) and np.isfinite(e[k]) else v
        bis = z('bis', None); bis = bis + L if bis is not None and bis < t - L / 2 else bis; bis = bis if bis is not None and bis > t + .02 else None; w = glattwort(f"{e.get('art', '')} {e.get('was', '')}").strip(); st = ort(e, t)
        art = w if w in PEGEL else next((k for s, r, k in WOERTER if (s is None or st in s) and re.search(r, w)), None)
        if art == 'pfosten' and st == 'nebel' and z('x', 0.) < -.1: art = 'punkte'          # rechts das Rechteck, links die zwei Punkte
        if art == 'stumm': continue          # Regen, Nebel und Motoren liegen als Bett darunter, Kleines bleibt bewusst ohne Klang
        if art is None: print(f"kein Klang für „{e.get('art')}“ ({st}, {t:.2f} s), bleibt stumm"); continue
        m = re.search(r'(?:dicht|nah|neben uns) (?:bei|um) (\d+)[,.](\d+)', w); nah = float(f'{m[1]}.{m[2]}') if m else z('nah', None); nah = (t + bis) / 2 if nah is None and art == 'panzer' and 'vorbei' in w and bis else nah
        out.append(dict(st=st, art=art, t=t, bis=bis, nah=nah, x=float(np.clip(z('x', 0.), -1, 1)), k=float(np.clip(z('staerke', 1.), .1, 1.5)), wort=str(e.get('art', '')), plan=False))
    return out
def abgleich(roh):
    """Meldet eine Station eine Klangart, ersetzt sie die geplanten Einträge dieser Art an dieser Station; sonst bleibt der Plan"""
    gemeldet = {(e['st'], e['art']) for e in roh} | {('auto' if e['st'] in ('wald', 'baustelle') else e['st'], e['art']) for e in roh}; stationen = {e['st'] for e in roh}; ev = [dict(e) for e in roh if e['art'] not in AUS]; nah = {e['art'] for e in ev if e['nah'] is not None and e['art'] in EINMAL}; ev = [e for e in ev if e['art'] not in nah or e['nah'] is not None]          # mehrere Meldungen zum selben Fahrzeug: Die mit dem nächsten Punkt zählt
    for art in ('gischt', 'rolltaus', 'davon', 'hubschrauber'):          # Fahrt, Motor und Bremse desselben Fahrzeugs werden ein Vorgang
        g = [e for e in ev if e['art'] == art]
        if len(g) > 1: a = g[0]; a.update(t=min(e['t'] for e in g), bis=max(e['bis'] or e['t'] for e in g), k=max(e['k'] for e in g)); ev = [e for e in ev if e['art'] != art or e is a]
    for e in ev:
        if e['nah'] is None and e['art'] in NAH and (e['bis'] or 0) - e['t'] > 2.5 and e['t'] <= NAH[e['art']] <= e['bis']: e['nah'] = NAH[e['art']]
    for st, art, t, bis, x, k in PLANUNG:
        if (st, art) in gemeldet or art in EINMAL and any(e['art'] == art for e in roh) or art in AUS: continue
        if st in stationen: print(f'nur aus dem Plan (Station {st} meldet es nicht, bitte im Bild prüfen): {art} bei {t:.2f} s')
        ev.append(dict(st=st, art=art, t=t, bis=bis, nah=NAH.get(art) if bis and bis - t > 2.5 else None, x=x, k=k, wort=art, plan=True))
    for e in ev: e['bis'] = e['bis'] and e['t'] % L + e['bis'] - e['t']; e['t'] %= L; e['x'] = 0. if e['art'] in MITTIG else e['x']
    return sorted(ev, key=lambda e: e['t'])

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
def pan(x, p): w = (np.asarray(p) + 1) * np.pi / 4; return x * np.stack([np.cos(w), np.sin(w)], -1) * 1.414          # Balance, die Breite der Aufnahme bleibt; p darf ein Verlauf sein
def glatt(y, w):                                              # gleitendes Mittel über w Sekunden
    n = int(w * SR); c = np.cumsum(np.concatenate([[0], y, np.zeros(n)])); a = np.clip(np.arange(len(y)) - (n - 1) // 2, 0, None); return (c[np.arange(len(y)) + n - (n - 1) // 2] - c[a]) / n
rms = lambda x, w: np.sqrt(glatt((x ** 2).mean(1), w).clip(0)); dB = lambda x: 20 * np.log10(np.maximum(x, 1e-9)); lin = lambda d: 10 ** (np.asarray(d) / 20); ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
T3 = lambda x: np.concatenate([x, x, x]); RAND = 3 * SR; rund = lambda f, x: f(np.concatenate([x[-RAND:], x, x[:RAND]]))[RAND:RAND + N]          # Filter auf dem Ring: 3 s Überstand genügen

# ==== Stimme (fertige Schleife ab t = 0): Zeiten unverändert, nur Pegel und dieselbe leichte Entzerrung wie in Teil 1 ====
vo = s(f'{D}/voice/stimme.flac').copy(); assert abs(len(vo) - N) < 5, 'stimme.flac hat nicht 26 Takte'; vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = rund(lambda q: hp(q, 65), vo); vo = vo - .16 * rund(lambda q: band(q, 180, 380), vo) + .13 * rund(lambda q: band(q, 2600, 5200), vo); vo *= .9 / np.abs(vo).max()
_p = np.abs(vo).max(1); _m = _p[:N // 480 * 480].reshape(-1, 480).max(1); _t = np.percentile(_m[_m > .02], 98.5); _g = np.minimum(1, (_t / np.maximum(_p, 1e-9)) ** .7); _g = glatt(minimum_filter1d(np.r_[_g[-SR:], _g, _g[:SR]], 960), .012)[SR:SR + N]; TEIL = np.abs(vo).max(1) > .02; ZAHM = float(dB(_g.min())), float((_g[TEIL] < .891).mean()); vo *= _g[:, None]; vo *= .9 / np.abs(vo).max()          # nur die lautesten 1,5 % der Spitzen („An der …“, „nicht“) sind sanft zurückgenommen, damit der Begrenzer dort nicht pumpt; -v zeigt, wie stark
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []
def anschlag(x, bis=.6):
    """Beginn des Anschlags: erste Stelle, an der der Pegel (3 ms) 45 % des Höchstwerts erreicht"""
    e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) und flug(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens tief dB lauter"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=6., vor=3.5): k.t, k.p, k.was, k.x, k.sitz, k.tief, k.v = t, pegel, was, x, sitz, tief, vor; k.b = np.zeros((int((vor + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def dazu(k, name, x, at, db, tief=False): pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 14000), .05).max() + 1e-9); i = int(round((k.v + at) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name)
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, rueck=False, satt=0., tief=False, p=0., vor=.02, weg=None, puls=None):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf, auf = der Anschlag sitzt genau auf at, rueck = rückwärts, satt = Obertöne der Tiefe für kleine Lautsprecher, p = zusätzliche Seitenlage, weg = (Zeit, Seite)-Verlauf statt fester Seite, puls = (Schläge je Sekunde, Tiefe): an- und abschwellend wie ein drehendes Rad"""
        x = s(name)[int(max(0, a) * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (38 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        if rueck: x = x[::-1]; v = len(x) / SR - v if auf else 0.
        q = np.arange(len(x)) / SR; x = fade(pan(x, np.clip(np.interp(q, *zip(*weg)), -.75, .75) if weg else float(np.clip(.42 * k.x + p, -.6, .6))), fi, fo)
        if zu is not None: x = x * np.interp(q, *zip(*zu))[:, None]
        if puls: x = x * (1 - puls[1] + puls[1] * (.5 + .5 * np.cos(2 * np.pi * puls[0] * q)) ** 2)[:, None]
        k.dazu(name, x, at - v, db, tief)
    def flug(k, name, at, db, mitte, zu, r=(1.08, .92), w=.18, zug=(-.5, .5), breit=.35, f=None, h=None, satt=0.):
        """Etwas zieht vorbei: Die Stelle „mitte“ der Aufnahme sitzt auf at; davor läuft sie r[0]-mal, danach r[1]-mal so schnell (Dopplereffekt, Übergang w Sekunden), zu = [(Zeit neben at, Pegel)], zug = Seite vorher und nachher"""
        vor, nach = -zu[0][0], zu[-1][0]; t = np.arange(int((vor + nach) * SR)) / SR - vor; P = np.cumsum(r[1] + (r[0] - r[1]) * .5 * (1 - np.tanh(t / w))) / SR; P -= P[min(len(P) - 1, int(vor * SR))]
        q = s(name); i = (mitte + P) * SR; assert i[0] >= 0 and i[-1] < len(q), f'{name}: Aufnahme zu kurz für diesen Vorbeiflug'; i0 = int(i[0]); q = q[i0:int(i[-1]) + 2]; x = np.stack([np.interp(i - i0, np.arange(len(q)), q[:, c]) for c in (0, 1)], -1); x = lp(x, f) if f else x; x = hp(x, h or 36)
        if satt: m = lp(x, 180); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3. * m / g) * g, 110, 600)
        x = pan(x, np.clip(zug[0] + (zug[1] - zug[0]) * .5 * (1 + np.tanh(t / breit)), -.75, .75)) * np.interp(t, *zip(*zu))[:, None]; k.dazu(name, fade(x, .02, .02), at - vor, db)
    def __exit__(k, *a):
        global fx
        if not k.n or a[0]: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]          # nur der benutzte Teil
        g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - k.v + v / SR)
        PLAN.append((k.t % L, '`' + '` `'.join(dict.fromkeys(q for n in k.n for q in n.split('|')[0].split('+'))) + '`', k.p, k.was)); k.sitz is not None and SITZ.append(((k.t + k.sitz) % L, k.was))
def lang(name, a, d, n, X=.12):
    """Ausschnitt so oft überblendet aneinandersetzen, bis n Sekunden voll sind; legt ihn als eigene Aufnahme ab"""
    k = f'{name}|{a}|{d}|{n:.2f}'
    if k not in CA:
        x = s(name)[int(a * SR):int((a + d) * SR)]; j = int(X * SR); b = np.linspace(0, 1, j)[:, None] ** .5; y = x
        while len(y) < n * SR: y = np.concatenate([y[:-j], y[-j:] * b[::-1] + x[:j] * b, x[j:]])
        CA[k] = y[:int(n * SR)]
    return k

# Vorrat je Geräusch: (Aufnahme, Beginn, Dauer); wechselt reihum, damit sich nichts hörbar wiederholt
V = {'lichtpunkt': [('schalt6', 2.36, .22), ('schalt6', 3.46, .24), ('schalt2', 1.03, .18), ('schalt1', .39, .26), ('schalt1', 1.66, .26)], 'leuchte': [('klick1', a, .1) for a in (2.83, 3.05, 3.84, 4.07, 4.90, 5.38)],
     'huf': [('huf1', a, d) for a, d in ((5.08, .12), (5.28, .16), (5.51, .11), (5.71, .16), (2.55, .11), (2.73, .14), (4.64, .11), (4.84, .16))], 'tritt': [('huf4', a, .24) for a in (.90, 1.62, 2.64, 3.98, 4.60)], 'stahl': [('schlag1', 2.84, .6), ('schlag2', 1.88, .5), ('schlag1', 6.93, .6)], 'blinkan': [('blinker2', .29 + .322 * i, .16) for i in range(0, 12, 2)], 'blinkaus': [('blinker2', .61 + .322 * i, .16) for i in range(0, 12, 2)]}
IDX = {}
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
glocke_ = lambda n: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** .45) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Bewegung: in der Mitte am schnellsten, dort am lautesten

# ==== Klangarten ====
PEGEL = dict(panzer=-1.5, auftakt=-6., stahl=-6., schild=-19., kamerazug=-16., lichtpunkt=-18., nebelbank=-15., gegenverkehr=-11., pfosten=-15., punkte=-15., gischt=-13., fragezeichen=-18., ueberholen=-8.5, raeder=-9., plane=-17., blau=-20., rehkopf=-23., autovorbei=-7., bremsen=-10., rascheln=-13., huf=-9.5, anfahren=-17., folgen=-22., leuchte=-24., streifen=-17., blinker=-23., langsam=-19., luftzug=-17., gras=-20., passieren=-11., tick=-28., davon=-13.,
             hubschrauber=-6., suchlicht=-11., springt=-15., rolltaus=-11., druckluft=-7.)
NAME = dict(panzer='Panzer rollt heran und an uns vorbei (Motor und Ketten, Boden bebt), beginnt schon vor der Naht', auftakt='Panzer donnert über einen Querträger der Stahlbrücke', stahl='Ketten schlagen auf den Brückenrand', schild='Zeichen leuchtet auf: weicher Lichtschlag', kamerazug='Kamera steigt über das Portal: Wind', lichtpunkt='Lichtpunkt an der Straße', nebelbank='Wir tauchen in die Nebelbank', gegenverkehr='Fahrzeug kommt im Nebel entgegen, zieht links vorbei', pfosten='Leitpfosten mit Rechteck strahlt auf: ein Glaston', punkte='Zwei Punkte strahlen auf: zwei Glastöne',
            gischt='Laster vor uns: Reifen, Gischt und Diesel', fragezeichen='Glasklingen zur offenen Frage', ueberholen='Wir ziehen links heraus: Überholrauschen', raeder='An den drehenden Rädern vorbei: Gischt im Takt der Räder', plane='Plane flattert im Fahrtwind', blau='Blauer Reflektor schimmert', rehkopf='Reh hebt den Kopf: Gras raschelt', autovorbei='Rotes Auto zieht auf nasser Straße an uns vorbei', bremsen='Reifen bremsen auf nasser Straße', rascheln='Reh bricht durchs Gebüsch', huf='Reh setzt auf (innen Asphalt, außen Gras)', anfahren='Rotes Auto fährt wieder an',
            folgen='Blase „Folgen“ erscheint (sehr leise)', leuchte='Warnleuchte klickt', streifen='Streifen fließen nach links unten', blinker='Blinker des roten Autos', langsam='Rotes Auto rollt langsam an uns vorbei', luftzug='An den Baken vorbei: Luftzug im Takt der Baken', gras='Kamera streift durchs Gras', passieren='Wir fahren am stehenden Laster vorbei', tick='Blinker des Lasters', davon='Rotes Auto beschleunigt davon', hubschrauber='Hubschrauber kommt näher und zieht über uns', suchlicht='Suchlicht geht an', springt='Suchlicht springt zum nächsten Pfahl', rolltaus='Laster rollt in die Haltebucht und bremst', druckluft='Druckluft zischt')
STAERKE = lambda k: float(np.clip(6 * np.log10(max(k, .1)), -5, 1.))
def dichte(EV):
    """Weniger ist mehr: höchstens so viele gleiche Klänge, wie man einzeln wahrnimmt; Wiederholungen werden leiser"""
    MIN = dict(lichtpunkt=.12, schild=.5, leuchte=.12, huf=.11, stahl=.3, rascheln=.5, springt=.2, druckluft=.5, tick=.5, pfosten=.8, punkte=.8, raeder=1.2); HOECHSTENS = dict({k: 1 for k in EINMAL}, lichtpunkt=5, leuchte=4, huf=8, stahl=4, rascheln=3, springt=4, druckluft=2, tick=3, blinker=1, pfosten=2, punkte=2, raeder=1, fragezeichen=1, plane=1); LEISER = dict(leuchte=.5, springt=.6, pfosten=4.); gut = []
    for e in EV:
        g = [q for q in gut if q['art'] == e['art']]
        if e['art'] == 'schild' and any(abs(q['t'] - e['t']) < .25 for q in EV if q['art'] in ('suchlicht', 'pfosten', 'punkte', 'springt')): continue          # das kräftigere Geräusch gehört schon zu dieser Bewegung
        if len(g) >= HOECHSTENS.get(e['art'], 99) or g and e['t'] - g[-1]['t'] < MIN.get(e['art'], 0): SCH and print(f"weggelassen (zu dicht): {e['t']:.2f} {e['wort']}"); continue
        e['nr'] = len(g); e['letzter'] = not any(q['art'] == e['art'] and q['t'] > e['t'] for q in EV); e['db'] = PEGEL[e['art']] + STAERKE(e['k']) - LEISER.get(e['art'], 0) * min(4, len(g)); gut.append(e)
    return gut
G5 = (1.146, 1.363, 1.530, 1.819, 2.292)          # g-Moll-Pentatonik auf dem Weinglas (D F G B D), wie in Teil 1
KLINGT = set()
def spiel(e):
    t, bis, x, art, db, nr = (e[q] for q in ('t', 'bis', 'x', 'art', 'db', 'nr')); d = bis - t if bis else None; S = lambda sitz=None, tief=4., pl=0., nach=6., vor=3.5, at=None: Klang(t if at is None else at, db + pl, NAME[art] + (f' („{e["wort"]}“)' if not e['plan'] and art == 'schild' else ''), x, sitz, tief, nach, vor)
    assert art in KLINGT, 'Klangart ohne Klang'
    if art == 'panzer':          # nächster Punkt: Feld „nah“, sonst die Mitte eines kurzen Ereignisses, sonst 3,55 s; der Motor ist schon unter dem letzten Satz zu hören und schwillt über die Naht an
        c = e['nah'] if e['nah'] is not None else (t + bis) / 2 if bis and d < 2.5 else 3.55; c = c % L; v = c + 3.6; s0 = -.62 if x <= 0 else .62; runter = 1.59 - c          # runter: Die Kette verlässt den Stahl
        zu = [(-v, 0), (-c - 2.2, .10), (-c - .5, .20), (-c - .05, .52), (-c + .25, .74), (-1.6, .72), (-.6, .88), (0, 1), (.55, .82), (1.3, .42), (2.6, .15), (4.6, 0)]
        with S(None, 6.5, nach=6., vor=v + .5, at=c) as k:
            k.flug('pzvorbei1', 0., 0., 42.2, zu, (1.05, .94), .5, (-.06, s0), .55, h=34, satt=.35); k.flug('pzkette2', 0., -4., 22., zu, (1.12, 1.0), .5, (-.02, s0), .5, h=260, f=9000)
            k.lage('bruecke1', -c - .25, -6., 18.75, c + 2.9 + .25 - 2.4 if c > 2 else 1., .12, .9, .9, h=130, f=7000, zu=[(0, .5), (.3, 1.), (c + runter + .2, .9), (c + runter + 1.6, .25), (c + 1, 0)], weg=[(0, 0.), (c + 1., -.3 if s0 < 0 else .3)]); k.lage('stahlbeben1', -c - .4, 1., 12., c + .4, .3, 1.2, 1., f=420, satt=.7, tief=True, zu=[(0, .5), (.5, 1.), (c + runter + .4, .8), (c + .4, .2)])
            k.lage('beben1', -1.5, 1., 4.8, 3.4, .5, 1.4, 1., f=260, satt=.6, tief=True, zu=[(0, .3), (1.4, 1.), (2.2, .7), (3.4, 0)])
    elif art in ('stahl', 'auftakt'):          # schwere Fahrbahnplatte: dumpfer Schlag, langer Nachhall des Tragwerks, etwas helles Metall
        v = nimm('stahl')
        with S(0., 6., nach=6.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .3, .85, auf=True, satt=.7, f=5000); k.lage('stahlgross', 0., -1., .02, 2.6, .002, 1.8, (.92, 1.05, .98, 1.1)[nr % 4], auf=True, h=70, f=3200, zu=[(0, 1.), (.5, .5), (2.8, 0)]); k.lage('balken4', .012, -8., (4.18, 1.22, 2.74)[nr % 3], .5, .002, .35, .62, auf=True, h=280, f=5000)
    elif art == 'schild':
        with S(None, 2.) as k: k.lage('licht1', -.02, 0., 6.42, 1.3, .03, 1.0, 1.12, h=140, f=3500, auf=True); k.lage('fahrt3', -.22, -6., 30., .6, .18, .35, 1., h=1800, f=9000); k.lage('glas1', .02, -8., 1.19, .9, .01, .6, G5[(nr * 2) % 5], h=700, f=7000, auf=True)
    elif art == 'kamerazug':
        n = min(max(d or 2.3, 1.2), 3.6)
        with S(None, 4., nach=n + 2) as k: k.lage(lang('wind2', 22., 9., n + .4), -.2, 0., 0., n + .4, .1, .1, 1., h=160, f=4500, zu=glocke_(n + .4)); k.lage('whoosh', n * .42 - .3, -3., 0., .85, .05, .3, .72, h=50, satt=.5); k.lage(lang('fahrt3', 30., 8., n + .4), -.2, -5., 0., n + .4, .1, .1, 1., h=900, f=7000, zu=glocke_(n + .4))
    elif art == 'lichtpunkt':          # wie in Teil 1: Lichtklick mit Glasglanz, aufsteigend
        v = nimm('lichtpunkt')
        with S(0., 0., pl=1.5 * e['letzter']) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .12, 1. + .06 * min(nr, 4), auf=True, h=250, f=9000); k.lage('glas1', 0., -6., 1.19, .8, .004, .45, G5[nr % 5], h=700, f=7000, auf=True)
    elif art == 'nebelbank':          # Luft, die unterwegs dumpf wird: heller Anteil weicht dem tiefen
        n = min(max(d or 1.3, .8), 2.4)
        with S(None, 5., nach=n + 4) as k: k.lage(lang('fahrt3', 40., 8., n + .6), -.2, -2., 0., n * .7 + .2, .2, .5, 1., h=700, f=6000, zu=glocke_(n * .7 + .2)); k.lage(lang('wind2', 40., 9., n + 1.2), 0., 0., 0., n + 1.2, .5, .8, .8, h=90, f=700, zu=glocke_((n + 1.2) / .8)); k.lage('whoosh', .5 * n - .3, -2., 1.5, .9, .05, .4, .7, h=45, f=900, satt=.6)
    elif art == 'gegenverkehr':          # langsam, vom Nebel gedämpft: dumpf aus der Ferne, hell nur dicht neben uns, danach verschluckt ihn der Nebel
        c = e['nah'] if e['nah'] is not None else (t + bis) / 2 if bis and d < 3.5 else (bis - .6 if bis else t); q = -1 if x <= .05 else 1
        with S(None, 4., nach=5., vor=5., at=c) as k:
            k.flug('autonass3', 0., 0., 18.45, [(-3.2, 0), (-2., .12), (-1., .35), (-.35, .8), (0, 1), (.35, .75), (.9, .3), (2., .08), (3., 0)], (.86, .80), .3, (.12 * q, .7 * q), .3, h=180, f=3800); k.flug('autonass4', 0., -5., 54.2, [(-4.4, 0), (-3., .25), (-1., .7), (0, 1), (.6, .7), (1.6, .3), (3.6, 0)], (1.05, .97), .3, (.05 * q, .65 * q), .35, h=60, f=1100, satt=.4)
    elif art in ('pfosten', 'punkte'):          # eine Form, ein Ton; zwei Punkte, zwei Töne
        for i in range(1 + (art == 'punkte')):
            with Klang(t + .17 * i, db - 1.5 * i, NAME[art] if not i else f'… zweiter Punkt', x, 0., 1.) as k: k.lage('glas1', 0., 0., 1.19, 1.3, .002, 1., (1.146, 1.530)[i], auf=True, h=400, f=9000); k.lage('licht1', 0., -4., (3.40, 6.42)[i], 1.2, .002, .9, 1.15, auf=True, h=120, f=3000); k.lage('schalt6', 0., -7., (2.36, 3.46)[i], .2, .002, .12, .9, auf=True, h=300, f=7000)
    elif art == 'gischt':          # hinter dem Laster: nasse Reifen, Sprühnebel und tiefer Diesel, solange er vor uns fährt; Stärke folgt dem Abstand
        n = min(max(d or 7.8, 2.), 10.); a = t; e1 = next((q['t'] for q in GUT if q['art'] == 'ueberholen'), a + .65 * n) - a
        zu = [(0, 0.), (min(1.4, .3 * n), .55), (.45 * n, .75), (max(e1, .5 * n), .8), (max(e1 + .5, .6 * n), .7), (.9 * n, .4), (n, 0.)]
        with S(None, 5., nach=n + 2) as k:
            k.lage(lang('laster6', 13.6, 4.6, n), 0., 0., 0., n, .3, .3, .92, h=60, f=9000, satt=.35, zu=[(q / .92, w) for q, w in zu], puls=(3.9, .22)); k.lage(lang('gischt2', 3., 9., n), 0., -7., 0., n, .3, .3, .8, h=900, f=8000, zu=[(q / .8, w) for q, w in zu], puls=(3.9, .3)); k.lage(lang('laster3', 7.2, 6., n * 1.07), 0., -6., 0., n * 1.07, .3, .3, 1.06, h=45, f=1600, satt=.4, zu=zu)
    elif art == 'ueberholen':          # wir scheren aus: Rauschen schwillt an, Luft vom Laster drückt von rechts
        c = t + .5 * (d or .75); q = .5 if x >= 0 else -.5
        with S(None, 4., nach=4., at=c) as k: k.flug('laster6', 0., 0., 3.6, [(-1.3, 0), (-.7, .3), (-.25, .85), (0, 1), (.4, .7), (1.1, .3), (2.2, 0)], (1.06, .98), .25, (.1 * q, q), .3, h=140, f=9000); k.lage('whoosh', -.32, -3., 0., .85, .04, .3, .8, h=45, satt=.5)
    elif art == 'raeder':          # Kamera fährt an drei Achsen entlang: Jede drückt einmal, dazwischen dreht sich das Wasser im Takt der Räder
        n = min(max(d or 1.6, .8), 3.5); u_ = [(a - t) / n for a in ACHSEN if t <= a + .15 and a <= t + n]; u_ = [max(.1, u) for u in u_] if len(u_) > 1 else (.20, .38, .78); q = [(0, .1)] + sum(([((u - .09) * n, .45), (u * n, 1. - .1 * i), ((u + .09) * n, .45)] for i, u in enumerate(u_)), []) + [(n + .3, 0)]
        with S(None, 6., nach=n + 2) as k: k.lage(lang('vorbei7', 5.2, 1.4, n + .3), 0., 0., 0., n + .3, .05, .1, .95, h=120, f=10000, satt=.3, zu=q, puls=(3.9, .35)); k.lage(lang('gischt3', 4., 6., n + .3), 0., -6., 0., n + .3, .05, .1, .8, h=1200, f=9000, zu=q, puls=(3.9, .5)); k.lage(lang('laster4', 47., 3.6, n + .3), .25 * n, -4., 0., n * .75 + .3, .3, .3, 1., h=55, f=3000, satt=.4, zu=[(0, .1), (.5 * n, 1.), (.75 * n + .3, .2)]); k.lage('aufbau1', .15 * n, -9., 5.3, n, .05, .2, .85, h=150, f=4000)
    elif art == 'plane':
        n = min(max(d or .85, .5), 2.)
        with S(None, 2., nach=n + 2) as k: k.lage('flagge6', 0., 0., 4., n, .08, .3, .85, h=120, f=5000, zu=glocke_(n / .85)); k.lage('plane1', 0., -4., 95., n, .1, .3, 1., h=200, f=6000)
    elif art == 'blau':          # kein Neon: nur ein angeriebenes Glas, hoch und sehr leise, das sofort wieder vergeht
        with S(None, 0.) as k: k.lage('glas3', -.10, 0., .95, 1.1, .2, .8, 1.747, h=500, f=6000, zu=[(0, .2), (.3, 1.), (.63, .2)]); k.lage('glas1', .05, -4., 2.37, 1.1, .003, .9, 1.819, h=900, f=9000, auf=True)
    elif art == 'rehkopf':
        with S(None, 0.) as k: k.lage('busch2', 0., 0., 1.55, .55, .05, .3, 1.05, h=500, f=8000)
    elif art == 'autovorbei':          # dichter, schneller Zug auf nasser Straße: von hinten links nach vorn
        c = (t + bis) / 2 if bis and d < 3. else t; q = -.62 if x <= 0 else .62
        with S(None, 5., nach=5., vor=4., at=c) as k: k.flug('autonass1', 0., 0., 10.25, [(-2.4, 0), (-1.3, .10), (-.6, .4), (-.15, .95), (.05, 1), (.4, .75), (1., .4), (1.8, .18), (3.2, 0)], (1.12, 1.0), .22, (q, .15 * q), .45, h=110, f=9000, satt=.3); k.flug('autonass3', 0., -3., 18.45, [(-1.6, 0), (-.6, .3), (0, 1), (.5, .5), (1.8, 0)], (1.2, 1.05), .2, (q, .15 * q), .45, h=700, f=11000); k.lage('whoosh', -.33, -4., 0., .85, .05, .3, .9, h=50, satt=.5)
    elif art == 'bremsen':          # breitbandiges Rubbeln der Reifen auf Wasser, kein Pfeifen; der Wagen nickt am Ende in die Federn
        n = min(max(d or 1.4, .7), 2.2)
        with S(None, 4., nach=n + 2) as k: k.lage('brems3', 0., 0., 21.7, n + .1, .06, .1, 1., h=260, f=5200, zu=[(0, .25), (.12, 1.), (.45 * n, .8), (.85 * n, .45), (n + .1, 0)]); k.lage('brems3', .02, -5., 3.0, n, .05, .15, .92, h=500, f=4200, zu=[(0, .4), (.2, 1.), (n, .1)]); k.lage('feder2', n - .06, -9., .3, .6, .02, .3, .8, h=90, f=1800)
    elif art == 'rascheln':
        a, m = ((3.24, .9), (8.6, .8), (10.72, .8))[nr % 3]
        with S(None, 1.) as k: k.lage('busch1', 0., 0., a, m, .02, .5, 1., h=350, f=9000, zu=[(0, .6), (.15, 1.), (.5, .4), (.9, 0)]); k.lage('huf4', .1, -4., .5, .3, .01, .15, 1.2, h=60, f=1500)
    elif art == 'huf':          # Reh statt Pferd: kleine, harte Schalen, höher gestimmt und ohne das Klingen der Eisen; zwei kurze Tritte je Sprung
        with S(0., 3.) as k:
            if abs(x) > .55 and 'asphalt' not in e['wort'].lower(): v = nimm('tritt'); k.lage(v[0], 0., 0., v[1], v[2], .002, .12, 1.4, auf=True, h=60, f=1800, satt=.7); v = nimm('tritt'); k.lage(v[0], .055, -3., v[1], v[2], .002, .12, 1.5, auf=True, h=60, f=1800, satt=.7); k.lage('busch2', -.02, -7., 1.6, .3, .02, .15, 1.2, h=600, f=8000); return
            for i, (q, p_) in enumerate(((0., 0.), (.053, -3.))): v = nimm('huf'); k.lage(v[0], q, p_, v[1], v[2], .001, .07, 1.32 + .05 * (nr % 3), auf=True, h=170, f=3300, satt=.2)
            v = nimm('tritt'); k.lage(v[0], 0., -3., v[1], v[2], .002, .12, 1.5, auf=True, h=60, f=1500, satt=.6); k.lage('pfuetze1', .01, -11., .0, .4, .002, .2, 1.2, h=900, f=8000, auf=True)
    elif art == 'anfahren':
        n = min(max(d or 1.75, 1.), 3.)
        with S(None, 5., nach=n + 2) as k: k.lage('pfuetze3', 0., 0., 3.9, n + .8, .15, .8, 1., h=55, f=4500, satt=.5, zu=[(0, .5), (.5, 1.), (n, .5), (n + .8, 0)])
    elif art == 'folgen':
        with S(None, 0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)
    elif art == 'leuchte':
        v = nimm('leuchte')
        with S(0., 0.) as k: k.lage(v[0], 0., 0., v[1], v[2], .001, .06, .8 + .03 * nr, auf=True, h=350, f=6000)
    elif art == 'streifen':          # Wischen von rechts nach links, nach unten hin tiefer
        n = min(max(d or 1.1, .6), 1.6)
        with S(None, 3., nach=n + 2) as k: k.lage(lang('fahrt3', 50., 6., n + .1), -.03, 0., 0., n + .1, .1, .1, 1., h=700, f=6500, zu=glocke_(n + .1), weg=[(0, .45), (n, -.55)]); k.lage('whoosh', .45 * n - .3, -3., 1.5, .9, .05, .3, .85, h=50, satt=.4, p=-.1); k.lage('decke1', .1 * n, -8., .1, min(n, .9), .1, .3, .9, h=300, f=5000, weg=[(0, .4), (n, -.5)])
    elif art == 'blinker':          # Relais an und aus im Takt des Lichts; wird leiser, wenn der Wagen vorausfährt
        a0, per, an = BLINK; ende = bis or a0 + 4.4; i = 0; wo = t
        while wo + i * per < ende - .1:
            fern = -5. * i * per / max(1., ende - wo)
            for j, (q, art_) in enumerate(((0., 'blinkan'), (an, 'blinkaus'))):
                v = nimm(art_)
                with Klang(wo + i * per + q, db + fern - 2.5 * j, NAME[art] if not i and not j else '', x, None, 0., 1., .5) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .08, 1., auf=True, h=300, f=7000)
            i += 1
    elif art == 'langsam':          # Schritttempo: nur Reifen im Wasser und etwas Motor, Mitte des Ereignisses = neben uns
        n = min(max(d or 1.8, 1.2), 3.)
        with S(None, 4., nach=n + 2) as k: k.lage('autonass4', 0., 0., 29.5 - n / 2, n, .4 * n, .45 * n, 1., h=70, f=5000, satt=.3)
    elif art == 'luftzug':          # jede Bake schiebt kurz Luft vorbei
        n = min(max(d or 1.8, .8), 2.6)
        with S(None, 2., nach=n + 2) as k: k.lage(lang('fahrt3', 44., 7., n), 0., 0., 0., n, .1, .2, 1., h=300, f=6500, zu=glocke_(n), puls=(3.3, .75)); k.lage('decke1', .3 * n, -7., .1, min(.6 * n, .9), .1, .3, .8, h=200, f=3500)
    elif art == 'gras':
        n = min(max(d or 1.3, .6), 1.8)
        with S(None, 1., nach=n + 2) as k: k.lage(lang('busch3', .3, 3., n), 0., 0., 0., n, .15, .4, .9, h=500, f=8000, zu=glocke_(n / .9)); k.lage('busch2', .35 * n, -5., 1.55, .5, .05, .3, .95, h=500, f=7000)
    elif art == 'passieren':          # Schwung der Kamera am Laster entlang: Luft, dann sein Leerlauf ganz nah
        c = t + .22; q = .5 if x >= 0 else -.5
        with S(None, 4., nach=4., at=c) as k: k.flug('laster6', 0., 0., 3.6, [(-.7, 0), (-.25, .5), (0, 1), (.35, .7), (.9, .25), (1.6, 0)], (1.0, .92), .2, (.2 * q, q), .3, h=150, f=6000); k.lage('whoosh', -.33, -4., 0., .85, .05, .3, .75, h=45, satt=.5); k.lage(lang('laster4', 57., 7., 1.9), -.5, -4., 0., 1.9, .4, .9, 1., h=50, f=3000, satt=.4)
    elif art == 'tick':
        v = nimm('blinkan')
        with S(0., 0.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .08, .92, auf=True, h=300, f=6000)
    elif art == 'fragezeichen':          # drei leise Glastöne, der letzte bleibt offen stehen: eine Frage, keine Antwort
        with S(None, 0.) as k:
            for i, (g_, p_) in enumerate(((1.146, 0.), (1.530, -2.), (1.819, -3.))): k.lage('glas1', .13 * i, p_, 1.19, 1.4, .002, 1.1, g_, auf=True, h=500, f=9000)
    elif art == 'davon':          # zieht aus der Baustelle davon: Motor zieht hoch, Reifen rauschen aus
        n = min(max(d or 2.5, 1.2), 3.4)
        with S(None, 5., nach=n + 3) as k: k.lage('pfuetze3', 0., 0., 4.6, n + 1.2, .3, 1.2, 1.12, h=60, f=6000, satt=.4, zu=[(0, .3), (.45 * n, 1.), (n, .4), (n + 1.1, 0)], weg=[(0, .4 * x), (n, 0.)]); k.lage('autonass1', .1, -4., 10.1, n + .8, .4, 1.2, 1.05, h=250, f=8000, zu=[(0, .3), (.4 * n, 1.), (n + .7, 0)])
    elif art == 'hubschrauber':          # von fern nur tiefes Schlagen, über uns hell und breit, bleibt über den Pfählen stehen und verliert sich dahinter
        c = e['nah'] if e['nah'] is not None else (t + bis) / 2 if bis and d < 3. else t + min(2.4, .5 * (d or 2.4)); zu = [(-3.6, 0), (-2.6, .10), (-1.5, .30), (-.7, .62), (-.1, 1), (.4, .92), (1.2, .55), (2.4, .38), (3.4, .16), (4.6, 0)]
        with S(None, 5., nach=6., vor=5., at=c) as k: k.flug('heli9', 0., 0., 41.7, zu, (1.18, 1.0), .6, (-.25, .2), .8, h=36, f=7000, satt=.5); k.flug('heli5', 0., -2., 5.6, zu, (1.06, .96), .6, (-.2, .2), .8, h=60, f=5000, satt=.3); k.lage('hoehenwind1', -.9, -10., 5., 2.6, .8, 1.2, 1., h=700, f=8000)
    elif art == 'suchlicht':
        with S(0., 4.) as k: k.lage('schein4', 0., -2., .06, 1.6, .001, 1., 1.1, auf=True, h=60, satt=.5, f=5000); k.lage('schalt5', 0., 0., 2.78, .3, .001, .2, .8, auf=True, h=140, f=6000); k.lage('licht1', .0, -4., 3.40, 1.3, .002, 1., 1.06, auf=True, h=90, f=4000)
    elif art == 'springt':
        with S(0., 2.) as k: k.lage('schalt5', 0., 0., (1.00, 4.75, 5.75, 3.76)[nr % 4], .22, .001, .14, .9, auf=True, h=160, f=6000); k.lage('licht1', 0., -3., 6.42, .9, .002, .7, 1.12 + .08 * nr, auf=True, h=110, f=3500); k.lage('glas1', 0., -9., 1.19, .8, .004, .5, G5[3 - nr % 4], h=700, f=7000, auf=True)
    elif art == 'rolltaus':          # Diesel fällt in den Leerlauf, Bremsen reiben, zum Schluss setzt sich der Aufbau; der Leerlauf bleibt, bis der Panzer ihn überdeckt
        n = min(max(d or 3.9, 1.5), 4.5); st = t + n
        with S(None, 5., nach=n + 7) as k:
            k.lage(lang('laster6', 14., 4., n + .3), 0., -2., 0., n + .3, .5, .3, .9, h=60, f=7000, satt=.3, zu=[(0, .15), (.4 * n, .8), (.7 * n, .7), (n, .1), (n + .4, 0)]); k.lage('luftbremse2', n - 1.25, 0., .82, 1.05, .25, .15, .85, h=300, f=4200, zu=[(0, .2), (.7, 1.), (1.24, .3)]); k.lage(lang('laster4', 57., 7., n + 5.), 0., -5., 0., n + 4.6, .8, 1.6, .95, h=45, f=2600, satt=.4, zu=[(0, .3), (n, 1.), (n + 2.2, .9), (n + 4.8, 0)]); k.lage('aufbau1', n - .05, -7., 9.05, .5, .005, .3, .7, h=70, f=2500)
        PLAN.append((st % L, '`laster4`', db - 5, '… steht, Leerlauf'))
    elif art == 'druckluft':          # erst ein kurzer Stoß, dann die Feststellbremse mit vollem Zischen, das in die Pause nach der Frage reicht
        g = e['letzter']
        with S(0., 4.) as k:
            if g: k.lage('luft1', 0., 0., .0, 1.5, .001, .8, .92, auf=True, h=60, satt=.4, f=9000); k.lage('schlag2', 0., -7., 7.80, .25, .001, .15, 1.1, auf=True, satt=.5); k.lage('luft2', .12, -8., 9.4, 1.2, .01, .8, .85, h=400, f=7000)
            else: k.lage('luft1', 0., 0., 4.80, .6, .001, .3, .95, auf=True, h=90, f=8000)
_q = open(__file__, encoding='utf-8').read(); KLINGT |= {w for m in re.findall(r"^    (?:el)?if art (?:==|in) (.*?):", _q, re.M) for w in re.findall(r"'(\w+)'", m)}; assert not set(PEGEL) - KLINGT, f'Klangart ohne Klang: {set(PEGEL) - KLINGT}'          # nichts darf still unter den Tisch fallen
EV = abgleich(lesen()); GUT = dichte(EV)
if '--liste' in sys.argv:          # nur zeigen, welche Bewegung welchen Klang bekommt, ohne zu mischen
    for e in GUT: print(f"{e['t']:6.2f} s  {e['bis'] and round(e['bis'], 2) or '':>6}  {e['st']:10s} {e['art']:13s} {e['db']:+6.1f} dB  {'(Plan)' if e['plan'] else '„' + e['wort'] + '“'}")
    sys.exit()
for e in GUT:
    try: spiel(e)
    except Exception as f: print(f"ACHTUNG: {e['t']:.2f} {e['art']} ließ sich nicht vertonen: {f!r}")

# ==== Raum: kurzer, dumpfer Nachhall überall, im Stahlfachwerk und im Nebel zusätzlich ein längerer (Faltung im Ring, bleibt nahtlos) ====
tt = np.arange(N) / SR; ringfenster = lambda a, b, ein, aus: (ss(a - ein / 2, a + ein / 2, tt) * (1 - ss(b - aus / 2, b + aus / 2, tt)) if a < b else np.maximum(ss(a - ein / 2, a + ein / 2, tt), 1 - ss(b - aus / 2, b + aus / 2, tt)))[:, None]
BRUECKE = ringfenster(53.6, 10.6, 1.6, 2.2); NEBEL = ringfenster(12.2, 19.8, 1.6, 1.8); BAU = ringfenster(36.6, 43.4, 1.6, 2.); WALD = ringfenster(27.4, 36.4, 1.4, 1.6)
def hall(x, laenge, tau, a, b, vor):
    n = int(laenge * SR); h = np.random.default_rng(7).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / tau)[:, None]; h[:int(vor * SR)] = 0; h = band(h, a, b); h /= np.sqrt((h ** 2).sum(0)); return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)
fx = fx + lin(-20) * hall(fx, .5, .085, 160, 2600, .014) + lin(-15) * hall(fx * np.clip(BRUECKE + NEBEL, 0, 1), 1.6, .34, 140, 1700, .03)

# ==== Bett: Regen, nasse Fahrbahn, Wind; auf der Brücke Regen auf Stahl und der Fluss, im Nebel alles dumpf, an der Baustelle ein Aggregat ====
def schleife(name, a, d, X=1.5):
    j = int(X * SR); q = s(lang(name, a, d, L + X + .1, 1.)); y = q[j:j + N].copy(); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); return y          # das Ende läuft in den Vorlauf des Anfangs über
PB = lambda x, d: x * VREF * lin(d) / np.sqrt((band(x, 200, 14000) ** 2).mean()); PV = lambda x, d: x * VREF * lin(d) / np.sqrt((x ** 2).mean()); FI = lambda x, a, b: rund(lambda q: lp(hp(q, a), b), x)
def tempo():          # m/s der Kamera: fahrt.json ({dt, v}), sonst aus den Übergabestützen in strecke.js (Kamera = Blickpunkt minus Abstand)
    try: f = json.load(open(f'{D}/fahrt.json', encoding='utf-8')); v = np.array(f['v'], float); assert np.isfinite(v).all(); return np.interp(tt, np.arange(len(v)) * f['dt'], v, period=L)
    except Exception:
        u = [[float(q) for q in z.split(',')[:8]] for z in re.findall(r'^\s*\[([\d., -]+)\][,\]]', re.search(r'UEBERGABE = \[(.*?)\];', open(f'{D}/src/strecke.js', encoding='utf-8').read() , re.S)[1] + ',', re.M)]; T = np.array([q[0] for q in u]); y = np.array([q[2] - q[7] for q in u]); v = np.diff(np.r_[y, y[0] + 240]) / np.diff(np.r_[T, T[0] + L]); m = (T + np.r_[T[1:], T[0] + L]) / 2; return np.interp(tt, m, np.abs(v), period=L)
v = tempo(); ve_ = glatt(np.r_[v, v, v], 1.2)[N:2 * N]; FAHRT_DB = np.clip(20 * np.log10(np.maximum(ve_, .4) / 5.) * .8, -8, 5)[:, None]; boe = (1 + .22 * np.sin(2 * np.pi * (3 * tt / L + .12)) + .14 * np.sin(2 * np.pi * (7 * tt / L + .55)))[:, None]          # der Wind atmet in ganzen Wellen je Umlauf
REGEN = PB(FI(schleife('regen1', 24., 70.), 220, 11000), -31.); NASS = PB(FI(schleife('fahrt1', 25., 30.), 110, 7000), -33.) * lin(FAHRT_DB); WIND = PB(FI(schleife('wind1', 6., 80.), 130, 5000), -39.) * boe * (1 + .5 * WALD)
STAHLREGEN = PB(FI(schleife('regenstahl1', 8., 48.), 350, 11000), -33.) * BRUECKE; FLUSS = PB(FI(schleife('fluss1', 60., 60.), 150, 5000), -38.) * ringfenster(6.8, 11.4, 1.6, 1.4); FERN = PB(FI(schleife('nacht1', 26., 60.), 70, 900), -30.) * NEBEL
rot = (.55 + .45 * np.sin(2 * np.pi * round(L * 1.15) / L * tt))[:, None]; AGGREGAT = PB(FI(schleife('bau1', 5., 50.), 60, 2400), -29.) * BAU + PB(FI(schleife('rundum2', .4, 7.), 300, 5000), -38.) * BAU * rot          # Rundumleuchte: leises Getriebe, schwillt mit jeder Umdrehung an
b0 = REGEN + NASS + WIND; bett = b0 * (1 - NEBEL) + rund(lambda q: lp(q, 750), b0) * 1.15 * NEBEL + STAHLREGEN + FLUSS + FERN + AGGREGAT
ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]; bett = bett * duck          # Bett und Musik weichen der Stimme sanft um bis zu 5 dB

# ==== Musik „Displaced“, taktgenau aus der Aufnahme gesetzt (Takte ab 0, Viertaktgruppen bleiben erhalten) ====
# 24–29 mit Bassschlag ab dem ersten Bild · 20–23 ohne Schlag im Nebel (13,09 s) · 40 setzt genau auf „das A“ ein (21,82 s) · 21 ohne Schlag bei „Das verrate ich dir nicht“ (24,0 s) · 42–44 ab dem Überholen · 21–22 ohne Schlag ab dem Bremsen vor dem Reh (32,73 s)
# 47–52 wieder mit Schlag ab „An der Baustelle“ (37,09 s) · 21–23 ohne Schlag ab der Schlussfrage (50,18 s) · 23 → 24 läuft im Original genauso weiter: Der Schlag setzt an der Naht mit dem ersten Bild ein
mu = s('musik'); FOLGE = [24, 25, 26, 27, 28, 29, 20, 21, 22, 23, 40, 21, 42, 43, 44, 21, 22, 47, 48, 49, 50, 51, 52, 21, 22, 23]; assert len(FOLGE) == TAKTE; X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * TAKT * SR); mus = np.zeros((N, 2))
for i, m in enumerate(FOLGE):
    a, b = tk(i), tk(i + 1) if i < TAKTE - 1 else N; mus[a:b] = mu[tk(m):tk(m) + b - a]; nx = FOLGE[(i + 1) % TAKTE]
    if nx != m + 1: mus[b - X:b] = mus[b - X:b] * np.cos(ko) + mu[tk(nx) - X:tk(nx)] * np.sin(ko)          # Schnitt genau auf der Eins, 45 ms davor überblendet

# ==== Mischung auf dem Ring ====
SP = (500, 4000); fx = np.tanh(fx / .62) * .62          # sanft gesättigt, damit einzelne Spitzen den Begrenzer nicht auf die Stimme drücken
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg am wenigsten
u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO, SBT = sb(u), sb(m), sb(o), sb(bett); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for k in range(len(WA)):          # Satzanfänge setzen hörbar bis 0,2 s früher ein, als die Umschrift sagt
    if WA[k] - (WORTE[k - 1][2] if k else -1.) > .15:
        j = int((WA[k] + .04) * SR)
        while j > max(0, int((WA[k] - .25) * SR)) and vq[max(0, j - 1440):j + 1].max() > laut * 10 ** -2.6: j -= 240
        WA[k] = max(0., min(WA[k], j / SR))
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = E('panzer') + .1; NAHE = E('panzer') + 2.2; VQ = np.where(WA < NAHE, VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ)
SOLL = np.where(WA < EIN, 7., np.where(WA < NAHE, 8.5, 11.)); GW = np.zeros(len(WA)); VORL = np.where(WA < NAHE, .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, NAHE - .4, NAHE + .2, L - .3, L), (1, 1, 0, 0, 1))[:, None]          # gewünschter Abstand in dB (500–4000 Hz): im Einstieg 7, solange der Panzer neben uns ist 8,5, sonst 11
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
msh = mus - .6 * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)          # Sub-Bass 8 dB abgesenkt
m_hi = np.sqrt(np.mean((hoch(msh) * duck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck * v_hi / m_hi * 10 ** (-22 / 20)          # Anteil über 250 Hz 22 dB unter der Stimme
G = 8.7; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/zeichen3_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{ZIEL}/mix_zeichen3_{kind}.flac'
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
    fertig = {k: s(f'{ZIEL}/mix_zeichen3_{k}.flac') for k in ('music', 'nomusic')}; print(sum(not e['plan'] for e in EV), 'Ereignisse aus dem Bild,', sum(e['plan'] for e in EV), 'aus dem Plan,', len(GUT), 'gespielt; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N)
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(18 * SR), int(20 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    if FEHL: print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    print(f'Stimme: härtester Einsatz um {-ZAHM[0]:.1f} dB zurückgenommen, mehr als 1 dB nur in {ZAHM[1] * 100:.1f} % der gesprochenen Zeit')
    # 2. Abstand der Stimme je Satz und je Wort (500–4000 Hz, nur gesprochene Stellen); „Rest“ = Geräusche und Musik zusammen
    fq = (sb(fxn) ** 2).mean(1); rq = (sb(fxn + mus) ** 2).mean(1); b8 = lambda x: (rund(lambda q: band(q, 200, 8000), x) ** 2).mean(1); V8, F8, R8 = b8(vo), b8(fxn), b8(fxn + mus); print('Abstand Stimme zu Geräuschen | zu Geräuschen und Musik je Satz (500–4000 Hz) | Geräusche und Musik über 200–8000 Hz | knappstes Wort')
    for n_ in SATZ:
        w = [k for k, q in enumerate(WORTE) if B(n_) - .05 <= q[1] <= E(n_)]; i = np.concatenate([IX[k] for k in w]); i = i[vq[i] > laut * .01]; q = lambda x, y: 10 * np.log10(x[i].mean() / y[i].mean()); mi = min(w, key=lambda k: VQ[k] / rq[IX[k]].mean()); print(f'  {n_:8s} {q(vq[:N], fq):5.1f} | {q(vq[:N], rq):5.1f} | {q(V8, R8):5.1f} | {WORTE[mi][0]} {10 * np.log10(VQ[mi] / rq[IX[mi]].mean()):.1f}')
    WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; print('Wörter unter 10 dB nach dem Einstieg:', sum(d < 10 for _, d, t in WL if t >= NAHE), '| unter 6 dB im Einstieg:', sum(d < 6 for _, d, t in WL if t < NAHE))
    # 3. Verlauf
    top = []; b2 = breit.copy()
    for _ in range(10): j = int(np.argmax(b2)); top.append((j / 100, dB(breit[j]))); b2[max(0, j - 60):j + 60] = 0
    print('Lauteste Stellen der Geräusche (dB gegen das laute Zehntel der Stimme):', ', '.join(f'{KL(t)} s {v:+.1f}' for t, v in top)); print('Geräusche je Sekunde (lautestes 50-ms-Stück):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); print('Stärkste Ausweichbewegung im Sprachband:', round(float(g.min()), 1), 'dB; Bett allein (Median, 200–8000 Hz):', round(float(np.median(dB(rms(band(bett, 200, 8000), .05)[::480] / VREF))), 1), 'dB')
    q = np.where(breit > lin(-14))[0]; print('Erstes deutliches Geräusch (über −14 dB) bei', KL(q[0] / 100), 's; Geräusche in den ersten zwei Sekunden im Mittel', round(float(dB(np.sqrt((breit[:200] ** 2).mean()))), 1), 'dB')
    print('Fahrt der Kamera (m/s je 4 s):', ' '.join(f'{ve_[int(i * 4 * SR)]:.1f}' for i in range(15))); print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB'); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % TAKTE]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % TAKTE] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('Bett', bett), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'
    if ZIEL == D and os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/zeichen3_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), bett=bett.astype(np.float32))
    json.dump([[z[0], z[3], z[2]] for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/zeichen3_plan.json', 'w', encoding='utf-8'), ensure_ascii=False)
