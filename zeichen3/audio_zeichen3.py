# Ton „Kennst du alle 6 Zeichen?“, zweite Nachtfahrt (Regen, Nebel, Wald, Baustelle, Hubschrauber): nahtlose Schleife in Stereo (26 Takte bei 110 BPM = 56,727 s)
#   python audio_zeichen3.py [-v] [--ereignisse datei.json]   → mix_zeichen3_music.flac (mit Musik) und mix_zeichen3_nomusic.flac (nur Stimme und Geräusche)
#   --musik=<name> nimmt statt „Displaced“ das Stück aus der Tabelle musik/<name>.py und schreibt nur mix_zeichen3_music_<name>.flac; mix_zeichen3_music.flac, mix_zeichen3_nomusic.flac und SOUNDS.md bleiben dabei unberührt. Ohne den Schalter kommt bitgleich die alte Mischung heraus.
#   --ziel <ordner> legt die Mischungen woanders ab (Probelauf, SOUNDS.md bleibt dann unberührt)
#   --liste zeigt nur, welche Bewegung welchen Klang bekommt (wenige Sekunden, mischt nichts)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Alle Zeiten kommen aus dem Film: ereignisse.json = window.EREIGNISSE von video.html ([{station, t, bis, nah, art, x, staerke}], station = Nummer ab 1), nah = Augenblick größter Nähe. Fehlt die Datei, bricht das Skript ab, statt alte Zeiten zu spielen.
# WOERTER ordnet jeder Meldung eine Klangart zu. „stumm“ = bewusst ohne eigenen Klang (liegt im Bett oder steckt schon in einem anderen Klang). Unbekanntes bleibt stumm und wird gemeldet. ZUSATZ = das Wenige, was der Film nicht meldet. AUS = {…} schaltet einzelne Klangarten ab.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau, Ausweichen und Lautheit wie in ../autozeichen/audio_autozeichen.py. Quellen: SOUNDS.md.
import sys, os, re, json, runpy, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{D}/ereignisse.json'; ZIEL = sys.argv[sys.argv.index('--ziel') + 1] if '--ziel' in sys.argv else D
MUSIK = next((a[8:] for a in sys.argv if a.startswith('--musik=')), None); ANDERE = sorted(os.path.basename(f)[:-3] for f in glob.glob(f'{D}/musik/*.py'))          # anderes Stück, siehe andere_musik()
if MUSIK is not None and MUSIK not in ANDERE or '--musik' in sys.argv: sys.exit(f'--musik=<name>: Tabelle musik/<name>.py fehlt, vorhanden sind {", ".join(ANDERE) or "keine"}')
SPUR = {'music': f'music_{MUSIK}' if MUSIK else 'music', 'nomusic': 'nomusic'}          # Dateinamen der beiden Mischungen
Q = {os.path.basename(f)[:-8]: f for o in ('nato', 'ohnesteuern', 'autozeichen', 'zeichen', 'zeichen3') for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')}          # eigene Aufnahmen gehen vor
Q['beben1'] = f'{W}/nato/sfx/beben1.48k.wav'          # gibt es zweimal: gemeint ist das lange Grollen aus nato, nicht der kurze Riss aus ohnesteuern
AUS = set()          # z. B. {'blinker', 'folgen'}: diese Klangarten bleiben stumm

# ==== Zeiten ====
_z = open(f'{D}/src/zeit.js', encoding='utf-8').read(); SATZ = json.loads(re.search(r'SATZ = (\{.*?\});', _z, re.S)[1]); WORTE = json.loads(re.search(r'WORTE = (\[\[.*?\]\]);', _z, re.S)[1])
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]; TAKT = 240 / 110; SR = 48000; TAKTE = 26; N = round(TAKTE * TAKT * SR); L = N / SR
_f = re.search(r"FOLGEN = \[([BE])\('(\w+)'\) *([-+]) *([\d.]+)", _z); FOLGEN = {'B': B, 'E': E}[_f[1]](_f[2]) + float(_f[3] + _f[4])          # Beginn der Folgen-Blase, wie in zeit.js
STATION = ['bruecke', 'nebel', 'laster', 'wald', 'baustelle', 'dach', 'bucht', 'auto']
VON = [(54.0, 'bruecke'), (49.0, 'bucht'), (43.2, 'dach'), (36.4, 'baustelle'), (27.0, 'wald'), (19.3, 'laster'), (12.0, 'nebel'), (0, 'bruecke')]; AB = {n: a for a, n in VON if a}          # wem die Kamera wann gehört: feste Übergaben aus UMBAU.md, Teil 5
BAKEN = 40.89, 41.14, 41.31, 41.48, 41.64, 41.79, 41.95, 42.12, 42.28, 42.47, 42.63, 42.82, 43.04          # so oft zieht im Tiefflug eine Bake rechts vorbei (UMBAU.md, Station 5)
BLINK = .68, .354, 3          # Blinker des roten Autos wie in strecke.js: Periode, davon an; höchstens drei Takte, dann ist das Bild woanders
LUPE = 33.65, 34.34          # Zeitlupe beim Rehsprung: Regen, Reifen und Bett werden kurz dumpf

# ==== Was der Film nicht meldet: (Station, Klangart, Beginn, Ende, nächster Punkt, Seite −1 … 1, Stärke) ====
ZUSATZ = [('bruecke', 'auftakt', .04, None, None, -.1, 1), ('ov', 'folgen', FOLGEN + .06, None, None, .35, 1)]          # der Panzer rollt im ersten Bild über die Stahlbrücke; Blase aus der Textebene

# ==== Wörter der Stationen → Klangart (Umlaute aufgelöst, erste passende Zeile zählt; Station None = alle) ====
WOERTER = [(('bruecke',), r'wasserschwall', 'schwall'), (('laster',), r'wasserwand', 'wasserwand'), (('dach',), r'abwind', 'abwind'), (('dach',), r'hebt ab', 'aufstieg'), (('dach',), r'stuerzt', 'sturz'), (('bruecke',), r'oeffnet sich', 'steigen'), (('bucht',), r'wasser$', 'wasserstoss'), (('bucht',), r'ringe', 'ringe'),
           (None, r'(kamera|wir) (gleit|schwenk|folgt|faehrt|zieht)|losfahren|regen|tropf|pulst', 'stumm'),          # trägt das Bett: Regen und Reifen folgen dem Tempo der Kamera
           (('bruecke',), r'luftschlag', 'luftschlag'), (('bruecke',), r'zweiter panzer', 'panzer2'), (('bruecke',), r'panzer|ketten|motor', 'panzer'), (('bruecke',), r'rumpel', 'stahl'), (('bruecke',), r'licht an', 'lichtpunkt'), (('bruecke',), r'fleck', 'schild'), (('bruecke',), r'nebel', 'nebelbank'), (('bruecke',), r'jagt', 'kamerazug'),
           (('nebel',), r'gegenverkehr', 'gegenverkehr'), (('nebel',), r'ueberholer', 'ueberholer'), (('nebel',), r'reflektor', 'pfosten'), (('nebel',), r'gischt', 'stumm'),          # die Gischt steckt in den beiden Vorbeifahrten
           (('laster',), r'laster ueberholt', 'ueberholen'), (('laster',), r'gischt', 'stumm'), (('laster',), r'laster fahrt', 'gischt'), (('laster',), r'laster vorbei', 'raeder'), (('laster', 'bucht'), r'^rad$', 'achse'), (('bucht',), r'laster vorbei', 'passieren'), (('bucht',), r'rollt aus|bremse', 'rolltaus'), (('bucht',), r'druckluft', 'druckluft'),
           (('wald',), r'reflektor', 'blau'), (('wald',), r'kopf', 'rehkopf'), (('wald',), r'wasser spritzt', 'platsch'), (('wald',), r'laub|unterholz', 'rascheln'), (('wald',), r'huf', 'huf'), (('wald',), r'auto zieht vorbei', 'autovorbei'), (('wald',), r'brems', 'bremsen'), (('wald',), r'auto faehrt an', 'anfahren'),
           (('baustelle',), r'blinker', 'blinker'), (('baustelle',), r'rotes auto', 'langsam'), (('baustelle',), r'dieselmotor|rieselt', 'stumm'), (('baustelle',), r'glanz', 'streifen'), (('baustelle',), r'bagger', 'bagger'), (('baustelle',), r'prasselt', 'schotter'), (('baustelle',), r'lauflicht', 'bake'), (('baustelle',), r'luftzug', 'luftzug'),          # Diesel liegt im Bett, das feine Rieseln geht im Fahrtwind unter
           (('dach',), r'hubschrauber', 'hubschrauber'), (('dach',), r'suchlicht', 'suchlicht'), (('dach',), r'springt', 'springt')]
EINMAL = {'panzer', 'panzer2', 'gischt', 'rolltaus', 'hubschrauber', 'kamerazug', 'steigen', 'nebelbank', 'autovorbei', 'bremsen', 'gegenverkehr', 'ueberholer', 'anfahren', 'ueberholen', 'wasserwand', 'wasserstoss', 'langsam', 'luftzug', 'bagger', 'schotter', 'abwind', 'aufstieg', 'sturz', 'passieren', 'raeder', 'suchlicht', 'rehkopf', 'folgen', 'blau', 'streifen', 'auftakt', 'ringe', 'druckluft'}
glattwort = lambda s: re.sub(r'\s+', ' ', s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss').replace('_', ' ')).strip()
def ort(e, t):
    s = e.get('station')
    if isinstance(s, (int, float)) and 1 <= s <= len(STATION): return STATION[int(s) - 1]
    s = glattwort(str(s or '')); return next((k for k in STATION if k in s), None) or next(n for a, n in VON if t % L >= a)
def lesen():
    if not os.path.exists(EDAT): sys.exit(f'{EDAT} fehlt: erst window.EREIGNISSE aus video.html dorthin schreiben, ohne die Zeiten aus dem Film wird nicht gemischt')
    out = []; roh = json.load(open(EDAT, encoding='utf-8')); roh = roh if isinstance(roh, list) else roh.get('ereignisse', [])
    for e in roh:
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        z = lambda k, v: float(e[k]) if isinstance(e.get(k), (int, float)) and np.isfinite(e[k]) else v
        bis = z('bis', None); bis = bis + L if bis is not None and bis < t - L / 2 else bis; bis = bis if bis is not None and bis > t + .02 else None; w = glattwort(f"{e.get('art', '')} {e.get('was', '')}"); st = ort(e, t)
        art = next((k for s, r, k in WOERTER if (s is None or st in s) and re.search(r, w)), w if w in PEGEL else None)
        if art == 'pfosten' and z('x', 0.) < -.1: art = 'punkte'          # rechts das Rechteck, links die zwei Punkte
        if art == 'stahl' and t > 50: art = 'stahlfern'          # Panzer 1 ist noch weit weg
        if art == 'stumm': continue
        if art is None: print(f"kein Klang für „{e.get('art')}“ ({st}, {t:.2f} s), bleibt stumm"); continue
        out.append(dict(st=st, art=art, t=t, bis=bis, nah=z('nah', None), x=float(np.clip(z('x', 0.), -1, 1)), k=float(np.clip(z('staerke', 1.), .1, 1.5)), wort=str(e.get('art', '')), zusatz=False))
    return out
def abgleich(roh):
    """Mehrere Meldungen zum selben Fahrzeug werden ein Vorgang, dazu kommt ZUSATZ"""
    ev = [dict(e) for e in roh if e['art'] not in AUS]; nah = {e['art'] for e in ev if e['nah'] is not None and e['art'] in EINMAL and e['art'] != 'rolltaus'}; ev = [e for e in ev if e['art'] not in nah or e['nah'] is not None]          # Die Meldung mit dem nächsten Punkt zählt
    g = [e for e in ev if e['art'] == 'rolltaus']
    if len(g) > 1: a = g[0]; a.update(t=min(e['t'] for e in g), bis=max(e['bis'] or e['t'] for e in g), k=max(e['k'] for e in g)); ev = [e for e in ev if e['art'] != 'rolltaus' or e is a]          # Rollen und Bremsen des Lasters
    ev += [dict(st=st, art=art, t=t, bis=bis, nah=n, x=x, k=k, wort=art, zusatz=True) for st, art, t, bis, n, x, k in ZUSATZ if art not in AUS and not any(e['art'] == art for e in ev)]
    for e in ev: e['bis'] = e['bis'] and e['t'] % L + e['bis'] - e['t']; e['nah'] = None if e['nah'] is None else e['t'] % L + e['nah'] - e['t']; e['t'] %= L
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
fx = np.zeros((N, 2)); fw = np.zeros((N, 2)); PLAN = []; SITZ = []; EINZELN = []; WELT = False          # fw: Fahrzeuge, die mit der Zeitlupe dumpf werden; EINZELN: jeder Klang für sich, zum Messen
def anschlag(x, bis=.6):
    """Beginn des Anschlags: erste Stelle, an der der Pegel (3 ms) 45 % des Höchstwerts erreicht"""
    e = rms(x, .003)[:int(bis * SR)]; return int(np.argmax(e > .45 * e.max())) / SR
class Klang:
    """Klang(t, pegel, was, x): Lagen mit lage(…) und flug(…) hinzufügen, beim Verlassen kommt alles auf den Ring. pegel = lautestes 50-ms-Stück (200–14000 Hz) gegen die Stimme; die Tiefe darunter höchstens tief dB lauter. sitz = dort muss der Anschlag sitzen, gipfel = dort muss der lauteste Augenblick sitzen (Sekunden neben t, nur zum Messen)"""
    def __init__(k, t, pegel, was, x=0., sitz=None, tief=4., nach=6., vor=3.5, gipfel=None): k.t, k.t0, k.p, k.was, k.x, k.sitz, k.tief, k.v, k.gipfel = t, t, pegel, was, x, sitz, tief, vor, gipfel; k.b = np.zeros((int((vor + nach) * SR), 2)); k.n = []
    def __enter__(k): return k
    def dazu(k, name, x, at, db, tief=False): pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 14000), .05).max() + 1e-9); i = int(round((k.v + at) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name)
    def lage(k, name, at, db, a=0., d=.5, fi=.004, fo=.12, r=1., f=None, h=None, zu=None, auf=False, satt=0., tief=False, p=0., vor=.02, weg=None, puls=None):
        """Ausschnitt a … a + d der Aufnahme ab at (Sekunden neben k.t); r = Tonhöhe und Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf, auf = der Anschlag sitzt genau auf at, satt = Obertöne der Tiefe für kleine Lautsprecher, p = zusätzliche Seitenlage, weg = (Zeit, Seite)-Verlauf statt fester Seite, puls = (Schläge je Sekunde, Tiefe): an- und abschwellend wie ein drehendes Rad"""
        x = s(name)[int(max(0, a) * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (38 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        q = np.arange(len(x)) / SR; x = fade(pan(x, np.clip(np.interp(q, *zip(*weg)), -.75, .75) if weg else float(np.clip(.42 * k.x + p, -.6, .6))), fi, fo)
        if zu is not None: x = x * np.interp(q, *zip(*zu))[:, None]
        if puls: x = x * (1 - puls[1] + puls[1] * (.5 + .5 * np.cos(2 * np.pi * puls[0] * q)) ** 2)[:, None]
        k.dazu(name, x, at - v, db, tief)
    def flug(k, name, at, db, mitte, zu, r=(1.08, .92), w=.18, zug=(-.5, .5), breit=.35, f=None, h=None, satt=0., weg=None, eben=.12):
        """Etwas zieht vorbei: Die Stelle „mitte“ der Aufnahme sitzt auf at; davor läuft sie r[0]-mal, danach r[1]-mal so schnell (Dopplereffekt, Übergang w Sekunden), zu = [(Zeit neben at, Pegel)], zug = Seite vorher und nachher oder weg = [(Zeit neben at, Seite)]. eben glättet das eigene Auf und Ab der Aufnahme (Fenster in Sekunden), damit der lauteste Augenblick dort sitzt, wo zu ihn vorgibt"""
        vor, nach = -zu[0][0], zu[-1][0]; t = np.arange(int((vor + nach) * SR)) / SR - vor; P = np.cumsum(r[1] + (r[0] - r[1]) * .5 * (1 - np.tanh(t / w))) / SR; P -= P[min(len(P) - 1, int(vor * SR))]
        q = s(name); i = (mitte + P) * SR; assert i[0] >= 0 and i[-1] < len(q), f'{name}: Aufnahme zu kurz für diesen Vorbeiflug ({i[0] / SR:.1f} bis {i[-1] / SR:.1f} s)'; i0 = int(i[0]); q = q[i0:int(i[-1]) + 2]; x = np.stack([np.interp(i - i0, np.arange(len(q)), q[:, c]) for c in (0, 1)], -1); x = lp(x, f) if f else x; x = hp(x, h or 36)
        if satt: m = lp(x, 180); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3. * m / g) * g, 110, 600)
        if eben: e = rms(band(x, 200, 14000), eben); x = x * np.clip(np.percentile(e, 80) / np.maximum(e, 1e-9), .2, 5.)[:, None]
        x = pan(x, np.clip(np.interp(t, *zip(*weg)) if weg else zug[0] + (zug[1] - zug[0]) * .5 * (1 + np.tanh(t / breit)), -.75, .75)) * PchipInterpolator(*zip(*zu))(t)[:, None]; k.dazu(name, fade(x, .01, .01), at - vor, db)
    def __exit__(k, *a):
        if not k.n or a[0]: return
        i = np.where(np.abs(k.b).max(1) > 0)[0]; v = max(0, i[0] - 4800); k.b = k.b[v:i[-1] + 4800]          # nur der benutzte Teil
        if k.gipfel is not None: k.t -= float(np.clip((v + int(np.argmax(rms(band(k.b, 200, 14000), .04 if len(k.b) < 1.6 * SR else .15)))) / SR - k.v - k.gipfel, -.2, .2))          # Der lauteste Augenblick rückt genau auf das Bild
        g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fw if WELT else fx, y, k.t - k.v + v / SR)
        PLAN.append((k.t0 % L, '`' + '` `'.join(dict.fromkeys(q for n in k.n for q in n.split('|')[0].split('+'))) + '`', k.p, k.was)); k.sitz is not None and SITZ.append(((k.t + k.sitz) % L, k.was)); k.was and EINZELN.append((k.t0, k.t - k.v + v / SR, y.astype(np.float32), k.was, k.gipfel, k.sitz))
def lang(name, a, d, n, X=.12):
    """Ausschnitt so oft überblendet aneinandersetzen, bis n Sekunden voll sind; legt ihn als eigene Aufnahme ab"""
    k = f'{name}|{a}|{d}|{n:.2f}'
    if k not in CA:
        x = s(name)[int(a * SR):int((a + d) * SR)]; j = int(X * SR); b = np.linspace(0, 1, j)[:, None] ** .5; y = x
        while len(y) < n * SR: y = np.concatenate([y[:-j], y[-j:] * b[::-1] + x[:j] * b, x[j:]])
        CA[k] = y[:int(n * SR)]
    return k

# Vorrat je Geräusch: (Aufnahme, Beginn, Dauer); wechselt reihum, damit sich nichts hörbar wiederholt
V = {'huf': [('huf1', a, d) for a, d in ((5.08, .12), (5.28, .16), (5.51, .11), (5.71, .16), (2.55, .11), (2.73, .14), (4.64, .11), (4.84, .16))], 'tritt': [('huf4', a, .24) for a in (.90, 1.62, 2.64, 3.98, 4.60)], 'stahl': [('schlag1', 2.84, .6), ('schlag2', 1.88, .5), ('schlag1', 6.93, .6)], 'blinkan': [('blinker2', .29 + .322 * i, .16) for i in range(0, 12, 2)], 'blinkaus': [('blinker2', .61 + .322 * i, .16) for i in range(0, 12, 2)]}
IDX = {}
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
glocke_ = lambda n: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** .45) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Bewegung: in der Mitte am schnellsten, dort am lautesten
def bogen(vor, nach, hoch=1.6): return [(-vor + vor * u, np.sin(np.pi / 2 * u) ** hoch) for u in np.linspace(0, 1, 9)] + [(nach * u, np.cos(np.pi / 2 * u) ** hoch) for u in np.linspace(0, 1, 9)[1:]]          # weicher Bogen mit dem Höchstpunkt bei 0

# ==== Klangarten ====
PEGEL = dict(panzer=0., auftakt=-7., schwall=-2.5, stahl=-6., stahlfern=-11., schild=-13., panzer2=-10., luftschlag=-6., kamerazug=-12.5, steigen=-17., lichtpunkt=-11., nebelbank=-12.5, gegenverkehr=-4.5, pfosten=-11., punkte=-12., ueberholer=-7., ueberholen=-5., gischt=-13., raeder=-10., wasserwand=-1., blau=-20., folgen=-18., rehkopf=-13., autovorbei=-5.5, bremsen=-10., rascheln=-7.5, huf=-8., platsch=-6., anfahren=-7.5,
             blinker=-15., langsam=-19., streifen=-16., bagger=-8., schotter=-4.5, luftzug=-11.5, bake=-6.5, hubschrauber=-3.5, abwind=-10., aufstieg=-9., suchlicht=-8.5, springt=-8., sturz=-6.5, rolltaus=-9.5, druckluft=-7., passieren=-7., wasserstoss=-7., ringe=-13.)
NAME = dict(panzer='Panzer rollt auf uns zu und dicht links vorbei (Motor, Ketten, Beben), beginnt schon vor der Naht', auftakt='Panzer donnert über einen Querträger der Stahlbrücke', schwall='Wasserschwall von der Kette', stahl='Ketten schlagen auf den Fahrbahnübergang', stahlfern='… ferner Schlag: Panzer rollt auf die Brücke', schild='Lichtfleck wandert auf dem Schild', panzer2='Zweiter Panzer dicht links, dumpfer und leiser', luftschlag='Brückenriegel schießt über uns weg: Luftschlag', kamerazug='Wir jagen durch die Brücke: Fahrtwind', steigen='Brücke öffnet sich, wir steigen: Wind', lichtpunkt='Das letzte der fünf Lichter geht an: ein Glaston', nebelbank='Sturzflug in die Nebelbank', gegenverkehr='Gegenverkehr schießt links vorbei', pfosten='Leitpfosten mit Rechteck strahlt auf: ein Glaston', punkte='Zwei Punkte strahlen auf: zwei Glastöne', ueberholer='Überholer zischt von links nach rechts vor uns davon',
            ueberholen='Laster überholt uns rechts: Druckwelle, Gischt und Diesel', gischt='… Laster fährt vor uns her (leise unter dem Lesen)', wasserwand='Wasserwand vom Hinterrad schlägt quer durchs Bild', raeder='Dicht an drei drehenden Rädern vorbei', blau='Blauer Reflektor schimmert', folgen='Blase „Folgen“ erscheint (sehr leise)', rehkopf='Reh hebt den Kopf: Laub raschelt', autovorbei='Rotes Auto zieht links vorbei', bremsen='Reifen bremsen auf nasser Straße, kein Quietschen', rascheln='Reh im Laub', huf='Huf', platsch='Reh stößt sich ab und landet, Wasser spritzt', anfahren='Rotes Auto fährt an und zieht links vorbei',
            blinker='Blinker des roten Autos (drei Takte)', langsam='Rotes Auto rollt vor uns nach links hinüber', streifen='Streifen fließen nach links unten', bagger='Bagger schwenkt: Diesel und Hydraulik', schotter='Schotter prasselt auf den Haufen', luftzug='Tiefflug an 13 Baken: Luftzug je Bake', bake='… betonter Schlag, Bake dicht rechts', hubschrauber='Hubschrauber donnert über uns weg', abwind='Abwind: Böe, Laub und Regen', aufstieg='Kamera hebt ab: Wind', suchlicht='Suchlicht geht an', springt='Licht springt zum Pfahl', sturz='Sturz zurück zur Straße', rolltaus='Laster rollt in die Haltebucht aus und bremst', druckluft='Druckluft zischt', passieren='Dicht am stehenden Laster entlang', wasserstoss='Ventil bläst Luft und Wasser vor die Linse', ringe='Ringe in der Pfütze, der Boden bebt')
STAERKE = lambda k: float(np.clip(6 * np.log10(max(k, .1)), -5, 1.))
def dichte(EV):
    """Weniger ist mehr: höchstens so viele gleiche Klänge, wie man einzeln wahrnimmt"""
    MIN = dict(schild=.5, huf=.10, stahl=.3, rascheln=.5, springt=.7, platsch=.3, achse=0.); HOECHSTENS = dict({k: 1 for k in EINMAL}, luftschlag=3, huf=3, stahl=4, stahlfern=2, rascheln=2, springt=2, platsch=2, schwall=2, bake=3, blinker=1, pfosten=1, punkte=1); gut = []
    for e in EV:
        g = [q for q in gut if q['art'] == e['art']]
        if e['art'] == 'springt' and any(q['art'] == 'suchlicht' and abs(q['t'] - e['t']) < .5 for q in EV): SCH and print(f"weggelassen (gehört zum Einschalten): {e['t']:.2f} {e['wort']}"); continue
        if e['art'] == 'lichtpunkt' and any(q['art'] == 'lichtpunkt' and q['t'] > e['t'] for q in EV): SCH and print(f"weggelassen (unter Luftschlag und Stimme nicht zu hören, nur das letzte Licht klingt): {e['t']:.2f} {e['wort']}"); continue
        if len(g) >= HOECHSTENS.get(e['art'], 99) or g and e['t'] - g[-1]['t'] < MIN.get(e['art'], 0): SCH and print(f"weggelassen (Doppelmeldung oder zu dicht): {e['t']:.2f} {e['wort']}"); continue
        e['nr'] = len(g); e['db'] = PEGEL.get(e['art'], 0.) + STAERKE(e['k']); gut.append(e)
    return gut
G5 = (1.146, 1.363, 1.530, 1.819, 2.292)          # g-Moll-Pentatonik auf dem Weinglas (D F G B D), wie in Teil 1
KLINGT = {'achse'}          # Achsen sind kein eigener Klang, sie formen „raeder“ und „passieren“
def spiel(e):
    global WELT
    t, bis, nah, x, art, db, nr = (e[q] for q in ('t', 'bis', 'nah', 'x', 'art', 'db', 'nr')); d = bis - t if bis else None; c = nah if nah is not None else (t + bis) / 2 if bis else t; WELT = art in ('autovorbei', 'bremsen'); q = -1 if x <= 0 else 1
    S = lambda sitz=None, tief=4., pl=0., nach=6., vor=3.5, at=None, gipfel=None: Klang(t if at is None else at, db + pl, NAME[art], x, sitz, tief, nach, vor, gipfel); film = lambda *p: [(a - c, w) for a, w in p]; assert art in KLINGT, 'Klangart ohne Klang'          # film: Verlauf in Filmzeit statt neben dem nächsten Punkt
    if art == 'panzer':          # Motor schon unter dem letzten Satz, Ketten ab 55,2 s (= −1,5), Höhepunkt am nächsten Punkt, hinter uns schnell weg
        zu = film((-2.55, 0), (-1.5, .10), (-.6, .26), (0, .46), (.5, .52), (1., .60), (1.5, .68), (2., .80), (c, 1), (2.8, .82), (3.3, .42), (3.8, .24), (4.6, .09), (5.5, 0))
        with S(None, 6.5, nach=5., vor=c + 3.2, at=c, gipfel=0.) as k:
            k.flug('pzvorbei1', 0., 0., 42.2, zu, (1.05, .93), .3, (-.04, -.66), .5, h=34, satt=.7); k.flug('pzkette2', 0., -4., 22., film((-1.5, 0), (-.6, .25), (0, .45), (1., .62), (2., .93), (c, 1), (2.9, .85), (3.4, .35), (4.4, 0)), (1.12, 1.0), .3, (-.02, -.68), .5, h=260, f=9000)
            k.lage('bruecke1', -c - .25, -6., 18.75, 2.3, .12, .5, .9, h=130, f=7000, zu=[(0, .5), (.3, 1.), (1.7, .9), (2.5, 0)], weg=[(0, 0.), (2.4, -.35)]); k.lage('stahlbeben1', -c - 2.2, -4., 12., 4.4, .5, .5, 1., f=420, satt=.7, tief=True, zu=[(0, .15), (1.6, .5), (2.4, .9), (3.3, 1.), (3.8, .5), (4.2, .1), (4.4, 0)])
            k.flug('beben1', 0., 1., 5.9, [(-1.1, 0), (-.6, .3), (-.25, .7), (0, 1), (.3, .7), (.8, .25), (1.6, 0)], (1., .95), .3, (-.05, -.5), .5, f=260, h=30, satt=.6, eben=.2)
    elif art == 'panzer2':          # andere Aufnahme, tiefer gestimmt, ohne Glanz; in den Lesesekunden davor nur ein Grollen
        with S(None, 7., nach=4., vor=4., at=c, gipfel=0.) as k:
            k.flug('pzvorbei2', 0., 0., 39.6, [(-2.9, 0), (-1.9, .10), (-1.1, .22), (-.5, .42), (-.2, .74), (0, 1), (.2, .74), (.45, .32), (.8, .10), (1.6, 0)], (.98, .84), .22, (-.12, -.7), .4, f=2600, h=34, satt=.4); k.flug('pzkette1', 0., -5., 22., [(-1.6, 0), (-.5, .4), (-.2, .72), (0, 1), (.2, .7), (.5, .22), (1., 0)], (1.0, .88), .22, (-.12, -.7), .4, h=200, f=3200); k.flug('beben1', 0., 1., 5.9, [(-.8, 0), (-.25, .55), (0, 1), (.25, .6), (.7, 0)], (.92, .9), .3, (-.1, -.5), .5, f=220, h=30, satt=.6, eben=.2)
    elif art in ('schwall', 'wasserwand'):          # Schwall: Pfütze, die ein Reifen wegdrückt, und ein scharfer Wasserstoß. Die Wand schlägt schnell zu und fliegt nach links aus dem Bild
        w = art == 'wasserwand'; dumpf = art == 'schwall' and nr; zu = [(-.32, 0), (-.10, .2), (0, 1), (.08, .92), (.30, .62), (.65, .28), (1.3, 0)] if w else [(-.65, 0), (-.30, .3), (0, 1), (.18, .82), (.45, .42), (.85, .15), (1.4, 0)]; s_ = [(-.2, .45), (0, .1), (.35, -.5)] if w else [(-.4, .42 * x), (.6, .42 * x - .2)]
        with S(None, 5., pl=-5. * dumpf, nach=3., vor=2., at=c, gipfel=0.) as k:
            k.flug('wasser2', 0., 0., 1.5, zu, (1., .9) if w else (.86, .8), .3, weg=s_, h=90, f=3800 if dumpf else None, satt=.6 if w else .4, eben=.06); k.flug('wasser1', 0., -2., 4.45, zu, (1., 1.), .3, weg=s_, h=160, f=3000 if dumpf else 9000, satt=.4, eben=.08); k.flug('gischt2', .03, -3. if w else -7., 6., [(a * 1.15, b) for a, b in zu], (.9, .9), .3, weg=s_, h=2500, f=5000 if dumpf else 12000, eben=.08)
            if w: k.lage('schlag2', -.02, -8., 7.80, .3, .001, .2, .8, auf=True, h=45, f=900, satt=.6)          # dumpfer Druck
    elif art in ('stahl', 'auftakt', 'stahlfern'):          # schwere Fahrbahnplatte: dumpfer Schlag, langer Nachhall des Tragwerks, etwas helles Metall
        v = nimm('stahl'); fern = art == 'stahlfern'; f = 1100 if fern else 2600 if t > 4 else 5000
        with S(0., 6., nach=6.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .3, .85, auf=True, satt=.7, f=f); k.lage('stahlgross', 0., -1., .02, 2.6, .002, 1.8, (.92, 1.05, .98, 1.1)[nr % 4], auf=True, h=70, f=min(f, 3200), zu=[(0, 1.), (.5, .5), (2.8, 0)]); fern or k.lage('balken4', .012, -8., (4.18, 1.22, 2.74)[nr % 3], .5, .002, .35, .62, auf=True, h=280, f=f)
    elif art == 'luftschlag':          # kurz und weich: Luft, die ein Riegel wegdrückt, darunter ein Hauch Stahl; jeder etwas tiefer als der vorige
        zu = [(-.15, 0), (-.06, .4), (0, 1), (.05, .62), (.13, .22), (.26, 0)]; r = 1.12 - .09 * nr
        with S(None, 4., nach=2., vor=1., at=c, gipfel=0.) as k: k.flug('laster6', 0., 0., 3.65, zu, (r, r * .8), .05, (0., 0.), .2, h=120, f=5000, eben=.04); k.flug('fahrt3', 0., -5., 31., zu, (r, r * .85), .05, (0., 0.), .2, h=900, f=9000, eben=.04); k.lage('stahlgross', -.01, -7., .02, 1.2, .01, 1., .8 - .05 * nr, h=80, f=700, auf=True)
    elif art == 'schild':
        with S(None, 2.) as k: k.lage('licht1', -.02, 0., 6.42, 1.3, .03, 1.0, 1.12, h=140, f=3500, auf=True); k.lage('fahrt3', -.22, -6., 30., .6, .18, .35, 1., h=1800, f=9000); k.lage('glas1', .02, -8., 1.19, .9, .01, .6, G5[(nr * 2) % 5], h=700, f=7000, auf=True)
    elif art == 'kamerazug':          # Fahrtwind folgt dem Tempo: am schnellsten mitten im Tragwerk
        zu = bogen(c - t, bis - c + .3)
        with S(None, 4., nach=4., vor=3., at=c, gipfel=0.) as k: k.flug('fahrt3', 0., 0., 34., zu, (1.05, .95), .5, (0., 0.), .3, h=500, f=7000, eben=.25); k.flug('wind2', 0., -2., 26., zu, (1.1, .95), .5, (0., 0.), .3, h=120, f=2500, eben=.25); k.lage('whoosh', -.35, -5., 0., .85, .05, .3, .72, h=50, satt=.5)
    elif art == 'steigen':          # Hall des Tunnels fällt weg (siehe BRUECKE), offene Luft bleibt
        with S(None, 3., nach=3.) as k: k.lage('hoehenwind1', 0., 0., 57., 1.9, .4, 1.1, 1., h=260, f=8000)
    elif art == 'lichtpunkt':          # nur ein Glasglanz, ohne Klick
        with S(0., 0.) as k: k.lage('glas1', 0., 0., 1.19, .9, .002, .55, G5[4], h=600, f=8000, auf=True)
    elif art == 'nebelbank':          # Sturz in die Bank: Luft, die unterwegs dumpf wird
        n = min(max(d or 1.3, .8), 2.4)
        with S(None, 5., nach=n + 4) as k: k.lage(lang('fahrt3', 40., 8., n + .6), -.1, -1., 0., n * .75 + .2, .2, .5, 1., h=600, f=6000, zu=glocke_(n * .75 + .2)); k.lage(lang('wind2', 40., 9., n + 1.2), 0., 0., 0., n + 1.2, .4, .8, .8, h=90, f=800, zu=glocke_((n + 1.2) / .8)); k.lage('whoosh', .45 * n - .3, -2., 1.5, .9, .05, .4, .7, h=45, f=900, satt=.6)
    elif art == 'gegenverkehr':          # schnell und nah: erst dumpf im Nebel, ein scharfer Zug, dann verschluckt ihn der Nebel
        zu = [(-1.42, 0), (-.8, .12), (-.35, .38), (-.12, .85), (0, 1), (.12, .78), (.35, .36), (.8, .12), (1.6, 0)]
        with S(None, 5., nach=3., vor=3., at=c, gipfel=0.) as k: k.flug('autonass1', 0., 0., 10.2, zu, (1.18, .92), .10, (-.1, -.75), .16, h=70, f=9000, satt=.6); k.flug('autonass3', .05, -4., 18.5, [(-.6, 0), (-.2, .5), (0, 1), (.25, .5), (.9, 0)], (1.1, .9), .12, (-.1, -.75), .16, h=1500, f=11000); k.lage('whoosh', -.24, -5., 0., .8, .05, .3, 1., h=50, satt=.5, p=-.2)
    elif art == 'ueberholer':          # andere Aufnahme, höher gestimmt; kommt von links hinten, zieht vor uns nach rechts und bleibt bis 17 s zu hören
        with S(None, 5., nach=3., vor=3., at=c, gipfel=0.) as k: k.flug('autonass3', 0., 0., 18.5, [(-1.1, 0), (-.6, .15), (-.25, .5), (0, 1), (.12, .7), (.3, .42), (.9, .22), (1.6, 0)], (1.36, 1.18), .16, weg=[(-.6, -.6), (0, -.35), (.45, .1), (.9, .55)], h=250, f=11000); k.flug('autonass4', 0., -4., 54., [(-1.1, 0), (-.4, .35), (0, 1), (.25, .62), (.7, .36), (1.5, 0)], (1.5, 1.35), .16, weg=[(-.6, -.6), (0, -.35), (.45, .1), (.9, .55)], h=60, f=2500, satt=.5)
    elif art in ('pfosten', 'punkte'):          # eine Form, ein Ton; zwei Punkte, zwei Töne
        for i in range(1 + (art == 'punkte')):
            with Klang(t + .17 * i, db - 1.5 * i, NAME[art] if not i else '… zweiter Punkt', x, 0., 1.) as k: k.lage('glas1', 0., 0., 1.19, 1.3, .002, 1., (1.146, 1.530)[i], auf=True, h=400, f=9000); k.lage('licht1', 0., -4., (3.40, 6.42)[i], 1.2, .002, .9, 1.15, auf=True, h=120, f=3000)
    elif art == 'ueberholen':          # von hinten rechts: Druckwelle, nasse Zwillingsreifen, Diesel, danach die Gischt hinter dem Heck
        zu = [(-1.6, 0), (-1., .16), (-.5, .45), (-.16, .88), (0, 1), (.25, .9), (.6, .6), (1.1, .34), (1.9, .12), (2.6, 0)]; s_ = [(-1., .65), (0, .62), (.8, .35), (1.6, .12)]
        with S(None, 6., nach=4., vor=3., at=c, gipfel=0.) as k: k.flug('laster6', 0., 0., 3.65, [(-1.3, 0)] + zu[1:], (1.06, .9), .25, weg=s_, h=45, f=9000, satt=.4, eben=.2); k.flug('laster3', 0., -5., 8.6, zu, (1.1, .95), .25, weg=s_, h=40, f=1800, satt=.5, eben=.2); k.flug('gischt2', .25, -7., 8., [(-.9, 0), (-.3, .5), (0, 1), (.6, .6), (1.6, 0)], (.9, .85), .2, weg=s_, h=1500, f=10000); k.lage('whoosh', -.45, -4., 0., .85, .05, .3, .7, h=40, satt=.6, p=.1)
    elif art == 'gischt':          # hinter dem Laster: nasse Reifen, Sprühnebel und tiefer Diesel, leise, weil das A gelesen wird
        n = d + .9; zu = [(0, 0.), (.5, .75), (1., .85), (n - 1.1, .8), (n - .4, .5), (n, 0.)]
        with S(None, 5., nach=n + 2, at=t - .3) as k: k.lage(lang('laster6', 13.6, 4.6, n), 0., 0., 0., n, .3, .3, .92, h=60, f=8000, satt=.35, zu=[(q_ / .92, w) for q_, w in zu], puls=(3.9, .15)); k.lage(lang('gischt2', 3., 9., n), 0., -8., 0., n, .3, .3, .8, h=900, f=8000, zu=[(q_ / .8, w) for q_, w in zu]); k.lage(lang('laster3', 7.2, 6., n * 1.07), 0., -6., 0., n * 1.07, .3, .3, 1.06, h=45, f=1600, satt=.4, zu=zu)
    elif art in ('raeder', 'passieren'):          # jede Achse drückt einmal. Am fahrenden Laster rauschen die Reifen, am stehenden drückt nur die Luft und sein Leerlauf kommt ganz nah
        faehrt = art == 'raeder'; A_ = [q_['nah'] for q_ in GUT if q_['art'] == 'achse' and t - .1 <= q_['nah'] <= bis + .1]; m = A_[1] if faehrt else A_[0]; g = np.array(sorted({round(t + .01 * i, 3) for i in range(int((bis - t + .35) * 100))})); sockel = np.interp(g, *zip(*([(t, 0), (24.3, .26), (A_[-1], .42), (25.80, .30), (bis + .3, 0)] if faehrt else [(t, 0), (52.95, .35), (A_[-1], .45), (53.72, .30), (bis + .3, 0)]))); y = np.maximum(sockel, np.max([((.8, 1., .9) if faehrt else (1., .95))[i] * np.exp(-.5 * ((g - a) / np.where(g < a, .055, .075)) ** 2) for i, a in enumerate(A_)], axis=0)); y[0] = y[-1] = 0; zu = list(zip(g - m, y)); s_ = [(-1., .3), (0, .62), (.9, .6), (1.4, .2)]
        with S(None, 6., nach=4., vor=3., at=m, gipfel=0.) as k:
            k.flug('laster4' if faehrt else 'laster6', 0., 0., 47.6 if faehrt else 3.3, zu, (1.03, .97), .4, weg=s_, h=60, f=9000, satt=.4, eben=.06); k.flug('vorbei7', 0., -3., 5.6, zu, (1., .95), .4, weg=s_, h=900, f=11000, eben=.06)
            if faehrt: k.lage('aufbau1', 0., -11., 5.3, 1.2, .05, .4, .85, h=150, f=4000, p=.2)
            else: k.lage(lang('laster4', 57., 7., 1.9), t - m, -7., 0., 1.7, .4, .5, 1., h=50, f=2500, satt=.4)
    elif art == 'blau':          # kein Neon: nur ein angeriebenes Glas, hoch und sehr leise, das sofort wieder vergeht
        with S(None, 0.) as k: k.lage('glas3', -.10, 0., .95, 1.1, .2, .8, 1.747, h=500, f=6000, zu=[(0, .2), (.3, 1.), (.63, .2)]); k.lage('glas1', .05, -4., 2.37, 1.1, .003, .9, 1.819, h=900, f=9000, auf=True)
    elif art == 'rehkopf':
        with S(None, 0.) as k: k.lage('busch2', 0., 0., 1.55, .55, .05, .3, 1.05, h=900, f=11000)
    elif art == 'autovorbei':          # dicht und schnell auf nasser Straße, von hinten links nach vorn; bremst gleich, deshalb fällt es nach dem nächsten Punkt rasch ab
        with S(None, 5., nach=3., vor=3., at=c, gipfel=0.) as k: k.flug('autonass1', 0., 0., 10.2, [(-1.4, 0), (-.9, .12), (-.45, .28), (-.14, .7), (0, 1), (.2, .7), (.55, .36), (1., .2), (1.5, 0)], (1.12, .96), .18, (-.6, -.15), .4, h=90, f=9000, satt=.35); k.flug('autonass3', 0., -4., 18.5, [(-.9, 0), (-.35, .18), (0, 1), (.3, .5), (1.2, 0)], (1.2, 1.), .18, (-.6, -.15), .4, h=900, f=11000); k.lage('whoosh', -.24, -5., 0., .85, .05, .3, .95, h=50, satt=.5)
    elif art == 'bremsen':          # breitbandiges Rubbeln der Reifen auf Wasser, kein Pfeifen; der Wagen nickt am Ende in die Federn
        n = min(max(d or 1.4, .7), 2.2)
        with S(None, 4., nach=n + 2) as k: k.lage('brems3', 0., 0., 21.7, n + .1, .06, .1, 1., h=260, f=5200, zu=[(0, .25), (.12, 1.), (.45 * n, .8), (.85 * n, .45), (n + .1, 0)]); k.lage('brems3', .02, -5., 3.0, n, .05, .15, .92, h=500, f=4200, zu=[(0, .4), (.2, 1.), (n, .1)]); k.lage('feder2', n - .06, -9., .3, .6, .02, .3, .8, h=90, f=1800)
    elif art == 'rascheln':          # erst der Absprung im Laub, dann das Unterholz, in dem es verschwindet
        a, m = ((8.6, .5), (3.24, .9))[nr % 2]
        with S(None, 1., pl=-2.5 * nr) as k: k.lage('busch1', 0., 0., a, m, .01, .35, 1., h=350, f=9000, auf=True); k.lage('huf4', .02, -4., .5, .3, .01, .15, 1.2, h=60, f=1500)
    elif art in ('huf', 'platsch'):          # Reh statt Pferd: kleine, harte Schalen, höher gestimmt und ohne das Klingen der Eisen; im Kies und Gras weich. Absprung und Landung auf der Straße schlagen Wasser hoch
        p = art == 'platsch'; weich = 'kies' in e['wort'].lower()
        with S(0., 4.) as k:
            v = nimm('tritt'); k.lage(v[0], 0., 0. if weich else -3., v[1], v[2], .002, .12, 1.4, auf=True, h=60, f=1800, satt=.7)
            if weich: k.lage('busch2', -.01, -5., 1.6, .3, .01, .15, 1.2, h=600, f=9000)
            else: v = nimm('huf'); k.lage(v[0], 0., -1. if p else 0., v[1], v[2], .001, .07, 1.32 + .05 * (nr % 3), auf=True, h=170, f=3300, satt=.2)
            if p: k.lage(('pfuetze2', 'pfuetze1')[nr % 2], 0., 0., 0., (1., .8)[nr % 2], .002, .3, .95, auf=True, h=200, f=11000); k.lage('wasser1', .0, -5., 4.45, .7, .03, .5, 1.25, h=700, f=11000, zu=[(0, .5), (.08, 1.), (.5, 0)])
    elif art == 'anfahren':          # Reifen drücken Wasser weg, der Wagen zieht noch einmal dicht links vorbei
        with S(None, 5., nach=4., vor=3., at=c, gipfel=0.) as k: k.flug('pfuetze3', 0., 0., 6.4, [(t - c - .1, 0), (-.45, .32), (-.15, .8), (0, 1), (.25, .78), (.6, .5), (1.1, .25), (2.2, 0)], (1.12, 1.02), .2, (-.35, -.1), .35, h=55, f=8000, satt=.5); k.flug('autonass1', 0., -4., 10.2, [(-.5, 0), (-.18, .6), (0, 1), (.3, .55), (1.2, 0)], (1.05, .95), .15, (-.55, -.1), .35, h=500, f=10000)
    elif art == 'folgen':
        with S(None, 0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)
    elif art == 'streifen':          # Wischen von rechts nach links, nach unten hin tiefer
        n = min(max(d or 1.1, .6), 1.6)
        with S(None, 3., nach=n + 2) as k: k.lage(lang('fahrt3', 50., 6., n + .1), -.03, 0., 0., n + .1, .1, .1, 1., h=700, f=6500, zu=glocke_(n + .1), weg=[(0, .45), (n, -.55)]); k.lage('whoosh', .45 * n - .3, -3., 1.5, .9, .05, .3, .85, h=50, satt=.4, p=-.1); k.lage('decke1', .1 * n, -8., .1, min(n, .9), .1, .3, .9, h=300, f=5000, weg=[(0, .4), (n, -.5)])
    elif art == 'blinker':          # Relais an und aus im Takt des Lichts, drei Takte, jeder leiser
        per, an, mal = BLINK
        for i in range(mal):
            for j, (q_, art_) in enumerate(((0., 'blinkan'), (an, 'blinkaus'))):
                v = nimm(art_)
                with Klang(t + i * per + q_, db - 2. * i - 2.5 * j, NAME[art] if i == 1 and not j else '', x, 0. if i == 1 and not j else None, 0., 1., .5) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .08, 1., auf=True, h=300, f=7000)
    elif art == 'langsam':          # Schritttempo: nur Reifen im Wasser und etwas Motor
        n = min(max(d or 1.8, 1.2), 3.)
        with S(None, 4., nach=n + 2) as k: k.lage('autonass4', 0., 0., 29.5 - n / 2, n, .4 * n, .45 * n, 1., h=70, f=5000, satt=.3)
    elif art == 'bagger':          # Motor unter Last und Hydraulik, am kräftigsten kurz bevor die Schaufel steht
        with S(None, 5., nach=3., vor=3., at=c, gipfel=0.) as k: k.flug('bagger1', 0., 0., 10.6, [(t - c, 0), (-1.1, .35), (-.5, .75), (0, 1), (.15, .7), (.5, .2), (.9, 0)], (1., 1.), .3, weg=[(-1.5, .2), (0, .45)], h=70, f=6000, satt=.4, eben=.15)
    elif art == 'schotter':          # viele kleine Steine prasseln, dazu ein dumpfer Körper; der kräftigste Klang der Baustelle
        zu = [(t - c, 0), (-.28, .4), (-.08, .9), (0, 1), (.07, .62), (.2, .36), (.5, .16), (1.2, 0)]; s_ = [(-.5, .3), (.3, .45), (1., .6)]
        with S(None, 4., nach=3., vor=2., at=c, gipfel=0.) as k: k.flug('schutt', 0., 0., 26.02, zu, (1., 1.), .3, weg=s_, h=130, f=11000, eben=.05); k.flug('kies1', 0., -6., .34, [(-.3, 0), (-.12, .6), (0, 1), (.08, .6), (.3, .25), (.8, 0)], (1., 1.), .3, weg=s_, h=1500, eben=.05)
    elif art in ('luftzug', 'bake'):          # sanftes Pulsieren: jede Bake schiebt kurz Luft vorbei, drei davon sind betont
        if art == 'bake':
            with S(None, 4., nach=2., vor=1., at=c, gipfel=0.) as k: zu = [(-.13, 0), (-.05, .45), (0, 1), (.06, .6), (.15, .2), (.3, 0)]; k.flug('laster6', 0., 0., 3.65, zu, (1.25, 1.), .05, (.35, .72), .08, h=140, f=7000, eben=.04); k.flug('decke1', 0., -7., .55, [(-.13, 0), (0, 1), (.2, .3), (.3, 0)], (1., 1.), .1, (.35, .72), .08, h=250, f=6000)
        else:
            m = BAKEN[6]; g = np.arange(t - .1, bis + .2, .01); huelle = np.interp(g, (t - .1, t + .3, 41.7, 42.6, bis, bis + .19), (0, .7, 1, 1, .7, 0)); y = huelle * (.30 + .70 * np.max([(.5 if a in (BAKEN[0], BAKEN[6], BAKEN[12]) else 1.) * np.exp(-.5 * ((g - a) / .035) ** 2) for a in BAKEN], axis=0)); y[0] = y[-1] = 0
            with S(None, 3., nach=3., vor=3., at=m) as k: k.flug('fahrt3', 0., 0., 47., list(zip(g - m, y)), (1.05, 1.05), .3, weg=[(-1., .25), (0, .5), (1.1, .55)], h=300, f=8000, eben=.05)
    elif art == 'hubschrauber':          # von fern nur Grollen, am nächsten Punkt da, bis 45,8 s breit über uns, dann hinter ihm her und fort
        zu = film((43.95, 0), (44.3, .12), (44.7, .38), (45., .82), (c, 1), (45.5, .97), (45.8, .88), (46.2, .52), (47., .25), (48.2, .16), (49.2, .07), (50.2, 0)); s_ = film((44.2, .3), (45.2, 0.), (46.2, -.25), (48., -.35))
        with S(None, 5.5, nach=6., vor=3., at=c, gipfel=0.) as k: k.flug('heli9', 0., 0., 41.6, zu, (1.16, .98), .5, weg=s_, h=34, f=7000, satt=.55, eben=.35); k.flug('heli5', 0., -3., 4.4, zu, (1.06, .96), .5, weg=s_, h=60, f=5500, satt=.3, eben=.35)
    elif art == 'abwind':          # die Böe drückt Gras und Laub weg und zieht den Regen schräg
        zu = [(t - c, 0), (-.25, .5), (0, 1), (.35, .8), (.8, .4), (1.5, 0)]
        with S(None, 4., nach=3., vor=2., at=c, gipfel=0.) as k: k.flug('hoehenwind1', 0., 0., 57., zu, (1.2, 1.), .4, (.1, -.1), .4, h=300, f=9000, eben=.1); k.flug('busch1', 0., -3., 9.7, zu, (1.05, 1.), .4, (.3, -.3), .5, h=1200, eben=.08); k.flug('gischt3', 0., -6., 8., zu, (1., 1.), .4, (.2, -.2), .5, h=2500, eben=.1)
    elif art == 'aufstieg':          # Wind, der beim Abheben zunimmt und oben offen ausläuft
        zu = bogen(c - t, bis - c + .7, 2.2)
        with S(None, 5., nach=4., vor=2., at=c, gipfel=0.) as k: k.flug('wind2', 0., 0., 45., zu, (.95, 1.15), .4, (0., 0.), .4, h=150, f=5000, eben=.15); k.lage('whoosh', -.29, -4., 1.5, .95, .05, .4, .8, h=45, f=1800, satt=.5)
    elif art == 'suchlicht':          # weit oben, also kein lauter Hebel: ein weicher Lichtschlag mit leisem Relais
        with S(0., 4.) as k: k.lage('licht1', 0., 0., 3.40, 1.3, .002, 1., 1.06, auf=True, h=90, f=4000); k.lage('schein4', 0., -4., .06, 1.2, .001, .8, 1.1, auf=True, h=60, satt=.5, f=3000); k.lage('schalt5', 0., -5., 2.78, .3, .001, .2, .8, auf=True, h=140, f=5000)
    elif art == 'springt':
        with S(0., 2.) as k: k.lage('licht1', 0., 0., 6.42, .9, .002, .7, 1.12 + .08 * nr, auf=True, h=110, f=3500); k.lage('schalt5', 0., -6., (1.00, 4.75)[nr % 2], .22, .001, .14, .9, auf=True, h=160, f=5000); k.lage('glas1', 0., -7., 1.19, .8, .004, .5, G5[3 - nr % 4], h=700, f=7000, auf=True)
    elif art == 'sturz':          # der gelieferte Übergang, darunter Wind, der bis zur stärksten Stelle zieht und dann abreißt
        zu = [(t - c, 0), (-.5, .35), (-.2, .75), (0, 1), (.15, .75), (.4, .3), (.8, 0)]
        with S(None, 5., nach=3., vor=2., at=c, gipfel=0.) as k: k.flug('fahrt3', 0., 0., 36., zu, (.85, 1.2), .3, (-.1, .25), .4, h=350, f=8000, eben=.1); k.flug('wind2', 0., -2., 48., zu, (.9, 1.25), .3, (-.1, .25), .4, h=110, f=3000, eben=.1); k.lage('whoosh', -.26, -2., 0., .85, .05, .3, .9, h=42, satt=.6)
    elif art == 'rolltaus':          # Reifen und Diesel fallen in den Leerlauf, Bremsen reiben leise, der Aufbau setzt sich; der Leerlauf bleibt, bis der Panzer ihn überdeckt
        n = d; st = t + n
        with S(None, 5., nach=n + 5, vor=1.) as k: k.lage(lang('laster6', 14., 4., n + .3), 0., 0., 0., n + .3, .1, .3, .9, h=60, f=7000, satt=.3, zu=[(0, 0), (.5, 1.), (1.1, .55), (1.8, .28), (n, .06), (n + .4, 0)]); k.lage('luftbremse2', n - 1.08, -8., .82, 1.05, .25, .15, .85, h=300, f=3600, zu=[(0, .2), (.7, 1.), (1.24, .3)]); k.lage(lang('laster4', 57., 7., n + 3.), .3, -7., 0., n + 2.6, .8, 1.2, .95, h=45, f=2600, satt=.4, zu=[(0, .3), (n, 1.), (n + 1.4, .9), (n + 2.8, 0)]); k.lage('aufbau1', n - .05, -9., 9.05, .5, .005, .3, .7, h=70, f=2500)
        PLAN.append((st % L, '`laster4`', db - 7, '… steht, Leerlauf'))
    elif art == 'druckluft':          # Feststellbremse mit vollem Zischen, das bis in die Pause nach der Frage reicht
        with S(0., 4.) as k: k.lage('luft1', 0., 0., .0, 1.5, .001, .8, .92, auf=True, h=60, satt=.4, f=9000); k.lage('schlag2', 0., -7., 7.80, .25, .001, .15, 1.1, auf=True, satt=.5); k.lage('luft2', .12, -8., 9.4, 1.2, .01, .8, .85, h=400, f=7000)
    elif art == 'wasserstoss':          # Ventil am Luftkessel: kurzer Stoß aus Luft und Wasser von rechts quer vor die Linse
        zu = [(t - c - .04, 0), (-.09, .55), (0, 1), (.12, .75), (.32, .32), (.8, 0)]; s_ = [(-.15, .6), (.3, .1), (.8, -.2)]
        with S(None, 4., nach=2., vor=1., at=c, gipfel=0.) as k: k.flug('luft1', 0., 0., .45, zu, (1., 1.), .2, weg=s_, h=250, f=8000, eben=.05); k.flug('wasser2', 0., -1., 1.5, zu, (1.15, 1.05), .2, weg=s_, h=120, eben=.05)
    elif art == 'ringe':          # auf „Schweres“: ein tiefer Stoß im Boden und ein kleiner Wasserklang, das Beben wächst bis zur Naht weiter (Panzer)
        with S(0., 9., nach=4.) as k: k.lage('pfuetze1', 0., -2., 0., .8, .002, .4, .8, auf=True, h=250, f=6000); k.lage('schlag1', 0., 0., 2.84, .6, .002, .4, .62, auf=True, h=36, f=500, satt=.6); k.lage('beben1', .0, 4., 4.8, 1.9, .3, 1., .9, f=240, satt=.7, tief=True, zu=[(0, .5), (1., 1.), (1.9, 0)])
_q = open(__file__, encoding='utf-8').read(); KLINGT |= {w for m in re.findall(r"^    (?:el)?if art (?:==|in) (.*?):", _q, re.M) for w in re.findall(r"'(\w+)'", m)}; assert not (set(PEGEL) | {a[2] for a in WOERTER} - {'stumm'}) - KLINGT, f'Klangart ohne Klang: {(set(PEGEL) | {a[2] for a in WOERTER}) - KLINGT}'          # nichts darf still unter den Tisch fallen
EV = abgleich(lesen()); GUT = dichte(EV)
if '--liste' in sys.argv:          # nur zeigen, welche Bewegung welchen Klang bekommt, ohne zu mischen
    for e in GUT: print(f"{e['t']:6.2f} s  {e['bis'] and round(e['bis'], 2) or '':>6}  nah {e['nah'] and round(e['nah'], 2) or '':>6}  {e['st']:10s} {e['art']:13s} {e['db']:+6.1f} dB  {'(Zusatz)' if e['zusatz'] else '„' + e['wort'] + '“'}")
    sys.exit()
for e in GUT:
    try: spiel(e)
    except Exception as f: sys.exit(f"ABBRUCH: {e['t']:.2f} {e['art']} ließ sich nicht vertonen: {f!r}. Ohne diesen Klang wird nicht gemischt.")

# ==== Raum: kurzer, dumpfer Nachhall überall, im Stahlfachwerk und im Nebel zusätzlich ein längerer (Faltung im Ring, bleibt nahtlos) ====
tt = np.arange(N) / SR; ringfenster = lambda a, b, ein, aus: (ss(a - ein / 2, a + ein / 2, tt) * (1 - ss(b - aus / 2, b + aus / 2, tt)) if a < b else np.maximum(ss(a - ein / 2, a + ein / 2, tt), 1 - ss(b - aus / 2, b + aus / 2, tt)))[:, None]
BRUECKE = ringfenster(AB['bruecke'] - .2, 9.4, 1.4, .8); TUNNEL = ringfenster(7.2, 9.3, .5, .5); NEBEL = ringfenster(AB['nebel'] - .1, AB['laster'] + .2, 1.2, 1.6); BAU = ringfenster(AB['baustelle'], AB['dach'], 1.6, 1.6); WALD = ringfenster(AB['wald'], AB['baustelle'], 1.4, 1.4); LANGSAM = ringfenster(*LUPE, .16, .16)          # TUNNEL: Mit der offenen Luft bei 9,3 s fällt der Hall weg
def hall(x, laenge, tau, a, b, vor):
    n = int(laenge * SR); h = np.random.default_rng(7).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / tau)[:, None]; h[:int(vor * SR)] = 0; h = band(h, a, b); h /= np.sqrt((h ** 2).sum(0)); return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)
dumpf = lambda x: x * (1 - LANGSAM) + .8 * rund(lambda q: lp(q, 420), x) * LANGSAM          # Zeitlupe: nur Fahrzeug und Bett, das Reh bleibt klar
fx = fx + dumpf(fw); fx = fx + lin(-20) * hall(fx, .5, .085, 160, 2600, .014) + lin(-15) * hall(fx * np.clip(.5 * BRUECKE + .5 * TUNNEL + .7 * NEBEL, 0, 1), 1.6, .34, 140, 1700, .03)

# ==== Bett: Regen, nasse Fahrbahn, Wind; auf der Brücke Regen auf Stahl und der Fluss, im Nebel alles dumpf, an der Baustelle ein Aggregat ====
def schleife(name, a, d, X=1.5):
    j = int(X * SR); q = s(lang(name, a, d, L + X + .1, 1.)); y = q[j:j + N].copy(); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); return y          # das Ende läuft in den Vorlauf des Anfangs über
PB = lambda x, d: x * VREF * lin(d) / np.sqrt((band(x, 200, 14000) ** 2).mean()); PV = lambda x, d: x * VREF * lin(d) / np.sqrt((x ** 2).mean()); FI = lambda x, a, b: rund(lambda q: lp(hp(q, a), b), x)
def tempo():          # m/s der Kamera: fahrt.json ({dt, v}), sonst aus den Kameratabellen F1 bis F7 in src/fahrt/ gerechnet (Zeilen mit L1/L2 zählen ab dem Heck des Lasters)
    try: f = json.load(open(f'{D}/fahrt.json', encoding='utf-8')); v = np.array(f['v'], float); assert np.isfinite(v).all(); return np.interp(tt, np.arange(len(v)) * f['dt'], v, period=L)
    except Exception:
        print('fahrt.json fehlt oder ist kaputt, Tempo aus den Kameratabellen'); z = open(f'{D}/src/strecke.js', encoding='utf-8').read(); heck = {}
        for k in ('l1', 'l2'): m = re.search(k + r' = fahrweg\(([\d.]+), ([\d.]+), (\[\[.*?\]\])\)', z); q = json.loads(m[3]); g = np.arange(15, 60, .01); w = np.full(len(g), float(q[0][1])); [w.__setitem__(slice(None), np.where(g > a[0], a[1] + (b[1] - a[1]) * ss(a[0], b[0], g), w)) for a, b in zip(q, q[1:])]; y = np.cumsum(w) * .01; heck[k] = g, y - np.interp(float(m[2]), g, y) + float(m[1])
        K = [[*map(float, a.split(',')[:4]), b] for i in range(1, 8) for a, b in re.findall(r"^  \[([\d., -]+?)(?:, 'L([12])')?\],", re.search(r'export const F\d = \[(.*?)\n\];', open(f'{D}/src/fahrt/f{i}.js', encoding='utf-8').read(), re.S)[1], re.M)]; K = np.array(sorted([a, x, y + (np.interp(a, *heck['l' + b]) if b else 0.), h] for a, x, y, h, b in K))
        P_ = PchipInterpolator(np.r_[K[:, 0] - L, K[:, 0], K[:, 0] + L], np.concatenate([K[:, 1:] - [0, 240, 0], K[:, 1:], K[:, 1:] + [0, 240, 0]]))(np.r_[tt, L]); return glatt(np.sqrt((np.diff(P_, axis=0) ** 2).sum(1)) * SR, .2)
v = tempo(); ve_ = glatt(np.r_[v, v, v], .5)[N:2 * N]; FAHRT_DB = np.clip(20 * np.log10(np.maximum(ve_, .4) / 5.) * .8, -8, 8)[:, None]; boe = (1 + .22 * np.sin(2 * np.pi * (3 * tt / L + .12)) + .14 * np.sin(2 * np.pi * (7 * tt / L + .55)))[:, None]          # der Wind atmet in ganzen Wellen je Umlauf
REGEN = PB(FI(schleife('regen1', 24., 70.), 220, 11000), -31.); NASS = PB(FI(schleife('fahrt1', 25., 30.), 110, 7000), -33.) * lin(FAHRT_DB); WIND = PB(FI(schleife('wind1', 6., 80.), 130, 5000), -39.) * boe * (1 + .5 * WALD)
STAHLREGEN = PB(FI(schleife('regenstahl1', 8., 48.), 350, 11000), -33.) * BRUECKE; FLUSS = PB(FI(schleife('fluss1', 60., 60.), 150, 5000), -38.) * ringfenster(6.9, 11.5, 1.2, 1.4); FERN = PB(FI(schleife('nacht1', 26., 60.), 70, 900), -30.) * NEBEL
rot = (.55 + .45 * np.sin(2 * np.pi * round(L * 1.15) / L * tt))[:, None]; AGGREGAT = PB(FI(schleife('bau1', 5., 50.), 60, 2400), -29.) * BAU * lin(np.interp(tt, (37.2, 40.6, 42.2, 43.4), (-2., 0., 4., 2.)))[:, None] + PB(FI(schleife('rundum2', .4, 7.), 300, 5000), -38.) * BAU * rot          # Rundumleuchte: leises Getriebe, schwillt mit jeder Umdrehung an; der Diesel des Baggers wird lauter, je näher wir ihm kommen
b0 = REGEN + NASS + WIND; bett = b0 * (1 - NEBEL) + rund(lambda q: lp(q, 750), b0) * 1.15 * NEBEL + STAHLREGEN + FLUSS + FERN + AGGREGAT; bett = dumpf(bett)
ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]; bett = bett * duck          # Bett und Musik weichen der Stimme sanft um bis zu 5 dB

# ==== Musik „Displaced“, taktgenau aus der Aufnahme gesetzt (Takte ab 0, Viertaktgruppen bleiben erhalten) ====
# 24–29 mit Bassschlag ab dem ersten Bild · 20–23 ohne Schlag im Nebel (13,09 s) · 40 setzt genau auf „das A“ ein (21,82 s) · 21 ohne Schlag bei „Das verrate ich dir nicht“ (24,0 s) · 42–44 ab 26,18 s, sobald die Räder hinter uns sind · 21–22 ohne Schlag ab dem Bremsen vor dem Reh (32,73 s)
# 47–52 wieder mit Schlag ab „An der Baustelle“ (37,09 s) · 21–23 ohne Schlag ab der Schlussfrage (50,18 s) · 23 → 24 läuft im Original genauso weiter: Der Schlag setzt an der Naht mit dem ersten Bild ein
def andere_musik():
    """Setzt das Stück aus musik/<name>.py (STUECK) auf den Ring. Folge = Takte der Aufnahme ab 0, sie füllen die 56,727 s genau; dafür läuft die Aufnahme minimal schneller oder langsamer.
    Aufeinanderfolgende Takte bleiben ungeschnitten, auch über die Naht. An jedem Schnitt wird kurz vor der Eins überblendet, damit der erste Schlag ganz bleibt."""
    d = dict(titel='', stimme_db=-22., tief=.6, mitten_db=0., ausweichen=.42, blende=.045, vorlauf=.006, weich={}, verlauf=[]); neu = runpy.run_path(f'{D}/musik/{MUSIK}.py')['STUECK']; d.update(neu); F = d['folge']; n = len(F); P = d['pegel']
    fremd = set(neu) - set('titel kuenstler id datei bpm eins folge pegel stimme_db tief mitten_db ausweichen blende vorlauf weich verlauf'.split())
    if fremd or len(P) != n: sys.exit(f'musik/{MUSIK}.py: unbekannt {sorted(fremd)}' if fremd else f'musik/{MUSIK}.py: {n} Takte, aber {len(P)} Pegel')
    quelle = 240 / d['bpm']; film = L / n; R = round(SR * quelle / film); dehnung = (film / quelle - 1) * 100
    if abs(dehnung) > 2: sys.exit(f'musik/{MUSIK}.py: {n} Takte bräuchten {dehnung:+.1f} % Dehnung, höchstens 2 % sind unauffällig')
    p = f"{W}/{d['datei']}"
    if not os.path.exists(p): sys.exit(f"Musik fehlt: {d['datei']} (laden mit node kit/epidemic.mjs music {d['id']} <ordner>)")
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-af', f'aresample={SR}:resampler=soxr:precision=28,asetrate={R},aresample={SR}:resampler=soxr:precision=28', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
    ort = lambda m: int(round((d['eins'] + m * quelle) * SR * SR / R)); tf = lambda i: round(i * film * SR); V_ = int(d['vorlauf'] * SR); aus = np.zeros((N, 2)); neu_ = [i for i in range(n) if F[i] != F[i - 1] + 1]          # neu_: Filmtakte, vor denen geschnitten wird
    if not neu_: sys.exit(f'musik/{MUSIK}.py: Die Folge braucht mindestens einen Schnitt')
    blende = lambda i: int(d['weich'].get(i, d['blende']) * SR)
    for j, i in enumerate(neu_):          # ein ungeschnittenes Stück je Durchlauf, es darf über die Naht reichen
        e = neu_[(j + 1) % len(neu_)]; l_ = (tf(e) - tf(i)) % N or N; h, h2 = blende(i), blende(e); a = ort(F[i]) - V_ - h; g = np.arange(a, a + h + l_); q = np.zeros((len(g), 2)); da = (g >= 0) & (g < len(x)); q[da] = x[g[da]]
        q[:h] *= np.sin(np.linspace(0, np.pi / 2, h))[:, None]; q[-h2:] *= np.cos(np.linspace(0, np.pi / 2, h2))[:, None]; ring(aus, q, (tf(i) - V_ - h) / SR)
    zt, zp = np.array([v for i in range(n) for v in (i * film + .02, (i + 1) * film - .12)]), np.repeat(np.array(P, float), 2); kurve_ = np.interp(tt, zt, zp, period=L)          # Pegel je Filmtakt, Wechsel in den letzten 0,12 s vor der Eins
    if d['verlauf']: a_, b_ = zip(*sorted(d['verlauf'])); kurve_ = kurve_ + np.interp(tt, a_, b_, period=L)          # zusätzlich freie Punkte (Sekunde im Film, dB)
    aus *= lin(kurve_)[:, None]
    if d['mitten_db']: aus += (lin(d['mitten_db']) - 1) * rund(lambda q: band(q, 700, 3200), aus)          # Platz für die Stimme
    print(f"Musik „{d['titel']}“: {n} Takte zu {film:.4f} s, {dehnung:+.2f} % Dauer, Schnitte vor den Filmtakten {neu_}"); return aus, F, tf, d
if MUSIK: mus, FOLGE, tk, STUECK = andere_musik(); X = int(STUECK['blende'] * SR); TIEF, MDB = STUECK['tief'], STUECK['stimme_db']; mduck = rund(lambda q: lp(q, 3), 1 - STUECK['ausweichen'] * ve)[:, None]
else:
    TIEF, MDB, mduck = .6, -22, duck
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
for k in range(len(WA)):          # Vor einer Pause zählt der letzte hörbare Laut: Bei „nicht.“ meldet die Umschrift das Ende 0,1 s zu spät, so lange blieb sonst die Wasserwand weggedrückt
    if (WA[k + 1] if k + 1 < len(WA) else WA[0] + L) - WB[k] > .15: i = np.where(vq[int(WA[k] * SR):int(WB[k] * SR)] > laut * 10 ** -2)[0]; WB[k] = WA[k] + i[-1] / SR if len(i) else WB[k]
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = E('panzer') + .1; NAHE = E('panzer') + .8; VQ = np.where(WA < NAHE, VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ)
AKTION = [(6.9, 7.1, 8.), (7.85, 8.9, 8.), (12.95, 13.45, 7.), (15.8, 16.25, 7.), (16.25, 17.2, 9.5), (24.3, 24.8, 4.5), (25.35, 25.75, 9.), (30.4, 31.2, 9.5), (32.3, 32.8, 7.), (32.8, 33.5, 8.), (33.5, 34.95, 8.), (40.8, 41.6, 9.), (41.6, 42.3, 6.5), (44.9, 46.4, 7.5), (47., 48.1, 9.5), (51.3, 51.6, 8.5), (55.2, 56.6, 9.)]          # (von, bis, dB): hier trägt das Geräusch das Bild und darf näher an die Stimme
SOLL = np.where(WA < EIN, 7., np.where(WA < NAHE, 8.5, 11.)); SOLL = np.array([min([s_] + [d for p, q, d in AKTION if p < (a + b) / 2 < q]) for s_, a, b in zip(SOLL, WA, WB)]); GW = np.zeros(len(WA)); VORL = np.where(WA < NAHE, .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, NAHE - .4, NAHE + .2, L - .3, L), (1, 1, 0, 0, 1)); an = np.maximum(an, np.max([.6 * np.interp(tm, (p - .15, p, q, q + .2), (0, 1, 1, 0)) for p, q, _ in AKTION], axis=0))[:, None]          # gewünschter Abstand in dB (500–4000 Hz): im Einstieg 7, solange der Panzer neben uns ist 8,5, in den Augenblicken aus AKTION 4,5 (Wasserwand) bis 9,5, sonst 11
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
msh = mus - TIEF * rund(lambda q: lp(q, 120), mus); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)          # Sub-Bass 8 dB abgesenkt
m_hi = np.sqrt(np.mean((hoch(msh) * mduck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * mduck * v_hi / m_hi * 10 ** (MDB / 20)          # Anteil über 250 Hz 22 dB unter der Stimme
G = 8.7; VL = 5 * SR          # Vor- und Nachlauf, bis Verdichter und Begrenzer eingeschwungen sind
NOM = next((f for f in (f'{ZIEL}/mix_zeichen3_nomusic.flac', f'{D}/mix_zeichen3_nomusic.flac') if os.path.exists(f)), None)          # mit --musik bleibt die Fassung ohne Musik, wie sie ist
for kind, y in (('music', vo + mus + fxn), *(() if MUSIK else (('nomusic', vo + fxn),))):
    tmp = f'{TMP}/zeichen3_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{ZIEL}/mix_zeichen3_{SPUR[kind]}.flac'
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
    fertig = {'music': s(f"{ZIEL}/mix_zeichen3_{SPUR['music']}.flac"), 'nomusic': s(NOM if MUSIK and NOM else f'{ZIEL}/mix_zeichen3_nomusic.flac')}; print(sum(not e['zusatz'] for e in EV), 'Ereignisse aus dem Film,', sum(e['zusatz'] for e in EV), 'Zusatz,', len(GUT), 'gespielt; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N)
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(18 * SR), int(20 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    if FEHL: print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 1b. Höchstpunkt der Vorbeifahrten in der Summe aller Geräusche nach dem Ausweichen (in dem Bereich, in dem der Klang am stärksten heraussticht; dahinter, wie viel dB der Augenblick selbst unter diesem Höchstpunkt liegt) und Hörbarkeit: jeder Klang nach dem Ausweichen gegen alles andere, lauteste 100 ms, bestes Terzband; das Ohr hört ihn heraus, solange er dort höchstens etwa 4 dB unter dem Rest liegt
    TERZ = [100 * 2 ** (i / 3) for i in range(22)]; FQ = np.fft.rfftfreq(9600, 1 / SR); HF = np.hanning(4800)[:, None]; terz = lambda x: (lambda p: np.array([p[(FQ >= f / 1.1225) & (FQ < f * 1.1225)].sum() for f in TERZ]))((np.abs(np.fft.rfft(x[7200:12000] * HF, 9600, axis=0)) ** 2).sum(1)); alles = vo + mus + fxn; HU = {(b_, w_): rund(lambda q: rms(band(q, *b_), w_)[:, None], fxn)[:, 0] for b_ in ((60, 440), (200, 8000), (2000, 12000)) for w_ in (.04, .12)}; MESS = []; print('Klang für Klang: Höchstpunkt neben dem Bild (dB, die der Augenblick darunter liegt) | Pegel in der Mischung gegen die Stimme (200–8000 Hz) | hebt sich in diesem Band ab um')
    for t, ab_, y, was, gip, sitz in EINZELN:
        y = y.astype(float); ab_ = int(round(ab_ * SR)); kurz = len(y) < 1.6 * SR; z_ = ab_ + int(np.argmax(rms(band(y, 200, 14000), .08))); lo, hi = z_ - 9600, z_ + 9600; i = np.arange(lo, hi) % N; seg = np.zeros((19200, 2)); a_, b_ = max(lo, ab_), min(hi, ab_ + len(y)); seg[a_ - lo:b_ - lo] = y[a_ - ab_:b_ - ab_]; su, so = lp(seg, 440), hp(seg, 4600); seg = su * ku[i] + (seg - su - so) * km[i] + so * ko_[i]; p_ = float(dB(np.sqrt((band(seg, 200, 8000)[7200:12000] ** 2).mean()) / VREF)); h_ = 10 * np.log10(terz(seg) / (terz(alles[i] - seg) + 1e-12) + 1e-9); f0 = TERZ[int(np.argmax(h_))]; hu = HU[(60, 440) if f0 < 420 else (200, 8000) if f0 < 2100 else (2000, 12000), .04 if kurz else .12]; g_ = np.arange(-.2 if not kurz else -.1, .2 if not kurz else .1, .001); r_ = hu[np.round((t + (gip or 0) + g_) * SR).astype(int) % N]; abw = None if gip is None else float(g_[int(np.argmax(r_))]); unter = float(dB(hu[int(round((t + (gip or 0)) * SR)) % N] / r_.max())); MESS.append(dict(t=round((t + (gip or 0)) % L, 3), was=was, abweichung_ms=None if abw is None else round(abw * 1000), darunter_db=None if abw is None else round(unter, 1), pegel_db=round(p_, 1), hebt_ab_db=round(max(h_), 1), band=round(TERZ[int(np.argmax(h_))])))
    for m_ in sorted(MESS, key=lambda q: q['t']): print(f"  {KL(m_['t']):>6} s  {'' if m_['abweichung_ms'] is None else format(m_['abweichung_ms'], '+d') + ' ms (' + format(m_['darunter_db'], '.1f') + ')':>15}  {m_['pegel_db']:+6.1f} dB  {m_['hebt_ab_db']:+6.1f} dB um {m_['band']} Hz{'  LEISE' if m_['hebt_ab_db'] < -4 else ''}  {m_['was']}")
    json.dump(MESS, open(f'{TMP}/zeichen3_messung.json', 'w', encoding='utf-8'), ensure_ascii=False)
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
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % len(FOLGE)]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % len(FOLGE)] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('Bett', bett), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; f = f'{D}/SOUNDS.md'
    if ZIEL == D and not MUSIK and os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f"{TMP}/zeichen3_spuren{'_' + MUSIK if MUSIK else ''}.npz", vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), bett=bett.astype(np.float32))
    json.dump([[z[0], z[3], z[2]] for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/zeichen3_plan.json', 'w', encoding='utf-8'), ensure_ascii=False)
