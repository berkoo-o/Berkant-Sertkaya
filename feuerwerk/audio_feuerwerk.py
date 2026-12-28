# Ton „Kennst du alle 6 Zeichen auf deinem Feuerwerk?“: nahtlose Schleife in Stereo (27 Takte bei 110 BPM = 58,909 s)
#   python feuerwerk/audio_feuerwerk.py [-v] [--ereignisse datei.json]   → mix_feuerwerk_music.flac (mit Musik) und mix_feuerwerk_nomusic.flac (nur Stimme und Geräusche)
#   --ziel <ordner> legt die Mischungen woanders ab (Probelauf, SOUNDS.md bleibt dann unberührt)
#   --liste zeigt nur, welche Bewegung welchen Klang bekommt (wenige Sekunden, mischt nichts)
#   --streng bricht ab, sobald eine Ersatzzeit gebraucht würde (für die Fassung zum Rendern)
#   --musik=<name> nimmt statt „Displaced“ das Stück aus der Tabelle musik/<name>.py und schreibt nur mix_feuerwerk_music_<name>.flac; mix_feuerwerk_music.flac, mix_feuerwerk_nomusic.flac und SOUNDS.md bleiben dabei unberührt. Ohne den Schalter kommt bitgleich die alte Mischung heraus.
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Zeiten: ereignisse.json = window.EREIGNISSE des Films ([{modul, t, bis, art, x, staerke}], erzeugt mit werkzeug/kamera.mjs --ereignisse). WOERTER ordnet jeder Meldung eine Klangart zu, „stumm“ = bewusst ohne eigenen Klang. Was der Film (noch) nicht meldet, kommt aus ERSATZ: Zeiten aus BAUEN.md, abgeleitet aus Toms Wörtern in src/zeit.js; das Skript nennt jede Ersatzzeit beim Namen.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Aufbau, Ausweichen und Lautheit wie in ../zeichen3/audio_zeichen3.py. Quellen: SOUNDS.md.
import sys, os, re, json, runpy, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.interpolate import PchipInterpolator
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{D}/ereignisse.json'; ZIEL = sys.argv[sys.argv.index('--ziel') + 1] if '--ziel' in sys.argv else D; STRENG = '--streng' in sys.argv
Q = {os.path.basename(f)[:-8]: f for o in ('nato', 'ohnesteuern', 'autozeichen', 'zeichen', 'zeichen3', 'feuerwerk') for f in glob.glob(f'{W}/{o}/sfx/*.48k.wav')}          # eigene Aufnahmen gehen vor
MUSIK = next((a[8:] for a in sys.argv if a.startswith('--musik=')), None); ANDERE = sorted(os.path.basename(f)[:-3] for f in glob.glob(f'{D}/musik/*.py'))          # anderes Stück, siehe andere_musik()
if MUSIK is not None and MUSIK not in ANDERE or '--musik' in sys.argv: sys.exit(f'--musik=<name>: Tabelle musik/<name>.py fehlt, vorhanden sind {", ".join(ANDERE) or "keine"}')
SPUR = {'music': f'music_{MUSIK}' if MUSIK else 'music', 'nomusic': 'nomusic'}          # Dateinamen der beiden Mischungen
AUS = set()          # z. B. {'pruefton', 'folgen'}: diese Klangarten bleiben stumm

# ==== Zeiten ====
_z = open(f'{D}/src/zeit.js', encoding='utf-8').read(); SATZ = json.loads(re.search(r'SATZ = (\{.*?\});', _z, re.S)[1]); WORTE = json.loads(re.search(r'WORTE = (\[\[.*?\]\]);', _z, re.S)[1])
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]; TAKT = 240 / 110; SR = 48000; TAKTE = 27; N = round(TAKTE * TAKT * SR); L = N / SR
def im(satz, w): return next(a for x, a, b in WORTE if re.sub(r'[.,:?!]', '', x) == w and B(satz) - .02 <= a <= E(satz) + .02)
FOLGEN = eval(re.search(r'export const FOLGEN = (\[.*?\]);', _z)[1], {'__builtins__': {}}, {'E': E, 'B': B})[0]          # Beginn der Blase, dieselbe Zeile wie im Bild
T_START, T_PLATZ, T_ACHT = im('rakete', 'zwei') + .14, B('fuenf') - .02, im('abstand', 'acht'); Z4 = [im('ziffern', w) for w in ('Null', 'fünf', 'acht', 'neun')]
VON = [(55.9, 's1_rakete'), (47.7, 's6_vulkan'), (39.3, 's5_karton'), (32.2, 's4_airbag'), (26.3, 's3_kreisel'), (10.9, 's2_batterie'), (0, 's1_rakete')]          # wem die Kamera wann gehört (VORRANG in strecke.js)
def SPITZE(a, b):
    """Augenblick, in dem die Kamera zwischen a und b am schnellsten ist (Mitte des Stücks über 85 % des Höchstwerts, fahrt.json)"""
    f = json.load(open(f'{D}/fahrt.json', encoding='utf-8')); v = np.array(f['v'], float); i = np.arange(int(a / f['dt']), int(b / f['dt'])); w = v[i % len(v)]; return float(i[w > .85 * w.max()].mean() * f['dt'])
LUPE = im('karton', 'hoch') + .06, im('karton', 'Paket') - .30          # Zeitlupe im Karton: Bett und Ferne werden dumpf

# ==== Ersatzzeiten nach BAUEN.md, nur solange der Film die Klangart nicht selbst meldet: (Modul, Klangart, Beginn, Ende, Seite −1 … 1, Stärke) ====
_k, _p, _f = B('komm'), B('p1'), im('fehlt', 'lass')
ERSATZ = [('s1_rakete', 'start0', 0., .9, .3, 1.2), ('s1_rakete', 'bombe1', 1.5, None, .4, .6), ('s1_rakete', 'schnur', im('rakete', 'drei') - .2, T_START - .05, .3, .5), ('s1_rakete', 'flug', T_START, 7.4, 0., 1.5), ('s1_rakete', 'gross', T_PLATZ, None, 0., 1.5), ('s1_rakete', 'glitzer', T_PLATZ + .7, 10.4, 0., .5), ('s1_rakete', 'sturz', 8.7, 11.3, 0., .9),
          *[('s1_rakete', 'funke', t, None, x, .5) for t, x in ((9.25, .7), (9.62, .9), (9.98, .1), (10.34, .1), (11.30, -.6))], ('s1_rakete', 'schnurnaht', L - 2.3, L, .3, .5),
          *[('s2_batterie', 'schuss', t, None, (i - 1.5) * .25, 1.1) for i, t in enumerate(Z4)], *[('s2_batterie', 'faecher', im('andere', 'EU') + .13 * i, None, (i - 1) * .4, .9) for i in range(3)], ('s2_batterie', 'aus', im('fehlt', 'Registriernummer'), None, 0., .35), ('s2_batterie', 'aus', im('fehlt', 'C-E-Zeichen'), None, .2, .35), ('s2_batterie', 'bandschwung', _f - .16, _f, -.4, .5), ('s2_batterie', 'bandklatsch', _f, None, 0., .8), ('s2_batterie', 'bandstraff', _f + .17, None, 0., .7),
          ('s3_kreisel', 'kreisel', B('nem') - .66, _k + 2.94, 0., .8), ('s3_kreisel', 'sprung', im('komm', 'schreib'), None, -.1, 1.2),
          ('s4_airbag', 'kette', im('p1', 'böllern'), im('p1', 'böllern') + 1.2, .4, .8), ('s4_airbag', 'stecker', im('p1', 'Pyrotechnik'), None, .2, .8), *[('s4_airbag', 'pruefton', t, None, .1 * i, .4) for i, t in enumerate((36.25, 36.95, 37.65))], ('s4_airbag', 'airbag', im('p1', 'Airbags'), None, 0., 1.5), ('s4_airbag', 'entfalten', im('p1', 'Airbags') + .08, 39.5, 0., .8), ('s4_airbag', 'tuch', 39.45, 39.95, 0., .6),
          ('s5_karton', 'rollbahn', 39.3, 40.42, -.1, .5), ('s5_karton', 'anschlag', im('karton', 'vier') + .24, None, 0., .7), ('s5_karton', 'schlaginnen', im('karton', 'hoch'), None, 0., 1.4), ('s5_karton', 'landung', im('karton', 'Paket') - .05, None, 0., 1.), ('s5_karton', 'kringel', im('karton', 'beschränkt') + .01, None, -.3, .3),
          ('s6_vulkan', 'schnur', im('abstand', 'Zünden'), T_ACHT - .06, .1, .6), ('s6_vulkan', 'ausbruch', T_ACHT, None, 0., 1.4), ('s6_vulkan', 'fontaene', T_ACHT, B('naht') - .52, .1, .9), ('s6_vulkan', 'zurueck', T_ACHT + .02, T_ACHT + 1., 0., 1.), ('s6_vulkan', 'schieben', B('frage') - .3, B('frage') + .4, 0., .4)]
# Kommt immer dazu, weil es kein Modul meldet: Blase aus der Textebene, Kameraflug vom Karton in die Gasse, Kameraschwünge zum Kreisel und zum Lenkrad
ZUSATZ = [('ov', 'folgen', FOLGEN + .06, None, .35, 1.), ('fahrt', 'rueckflug', E('karton') - .45, B('abstand') + .15, 0., 1.), ('fahrt', 'schwung', E('fehlt') - .3, E('fehlt') + .8, 0., 1.), ('fahrt', 'schwung', im('komm', 'schreib') + .2, E('komm') + .75, 0., .7)]

# ==== Wörter der Module → Klangart (Umlaute aufgelöst, erste passende Zeile zählt; Modul None = alle) ====
WOERTER = [('himmel_film', r'.', 'stumm'),          # die fernen Bomben liegen als Silvesternacht im Bett
           ('skyline', r'krone', 'krone'), ('skyline', r'.', 'turm'), ('platz', r'.', 'stumm'),
           ('s1_rakete', r'raketenstart hinten|fauchen', 'start0'), ('s1_rakete', r'zerlegung ueber der gasse', 'bombe1'), ('s1_rakete', r'lichtwisch', 'wisch'), ('s1_rakete', r'raketenstart|heulen', 'flug'), ('s1_rakete', r'gross.*zerlegung', 'gross'), ('s1_rakete', r'glitzer|knister', 'glitzer'), ('s1_rakete', r'sturz', 'sturz'), ('s1_rakete', r'schutzkappe', 'kappe'), ('s1_rakete', r'funke landet', 'funke'),
           ('s2_batterie', r'faecherschuss', 'faecher'), ('s2_batterie', r'batterieschuss', 'schuss'), ('s2_batterie', r'zerlegung', 'zerlegung'), ('s2_batterie', r'platzhalter|erlischt', 'aus'), ('s2_batterie', r'band.*schwing', 'bandschwung'), ('s2_batterie', r'band.*klatsch', 'bandklatsch'), ('s2_batterie', r'band.*straff', 'bandstraff'),
           ('s3_kreisel', r'huepft', 'stumm'), ('s3_kreisel', r'springt', 'sprung'), ('s3_kreisel', r'schlaegt auf|landet', 'aufschlag'), ('s3_kreisel', r'verglueh', 'verglueht'), ('s3_kreisel', r'vorbei', 'kreiselnah'), ('s3_kreisel', r'zischt|kreisel', 'kreisel'),
           ('s4_airbag', r'boeller|knaller|kette', 'kette'), ('s4_airbag', r'gleitet|tuch|faellt|rutscht', 'tuch'), ('s4_airbag', r'entfalt|blaeht|fuellt|stoff', 'entfalten'), ('s4_airbag', r'staub|schein', 'stumm'), ('s4_airbag', r'drehteller surrt', 'drehteller'), ('s4_airbag', r'drehteller', 'stumm'), ('s4_airbag', r'kabel|stecker|rastet', 'stecker'), ('s4_airbag', r'lampe|pruef', 'pruefton'), ('s4_airbag', r'airbag|abdeckung|zuendung|knall', 'airbag'),
           ('s5_karton', r'rollt|rollenbahn', 'rollbahn'), ('s5_karton', r'anschlag', 'anschlag'), ('s5_karton', r'lichtwisch', 'wisch'), ('s5_karton', r'zischen und knistern', 'glimm'), ('s5_karton', r'gedaempfter schlag', 'gedaempft'), ('s5_karton', r'dumpfer schlag', 'schlaginnen'), ('s5_karton', r'zeitlupe', 'zeitlupe'), ('s5_karton', r'landet|setzt sich', 'landung'), ('s5_karton', r'kringel|pufft', 'kringel'),
           ('s6_vulkan', r'funke fliegt|prasseln', 'stumm'), ('s6_vulkan', r'geht aus', 'fontaeneaus'), ('s6_vulkan', r'ausbruch', 'ausbruch'), ('s6_vulkan', r'fontaene', 'fontaene'), ('s6_vulkan', r'rueckwaerts', 'zurueck'), ('s6_vulkan', r'marke 8', 'marke'), ('s6_vulkan', r'marke', 'stumm'), ('s6_vulkan', r'packung', 'schieben'),          # das Prasseln steckt in der Fontäne, nur die Marke an der Acht klingt
           (None, r'zuendschnur', 'schnur')]
EINMAL = {'kappe', 'start0', 'bombe1', 'flug', 'gross', 'glitzer', 'sturz', 'schnurnaht', 'bandschwung', 'bandklatsch', 'bandstraff', 'kreisel', 'sprung', 'aufschlag', 'verglueht', 'kette', 'stecker', 'drehteller', 'airbag', 'entfalten', 'tuch', 'rollbahn', 'anschlag', 'glimm', 'schlaginnen', 'zeitlupe', 'landung', 'kringel', 'ausbruch', 'fontaene', 'fontaeneaus', 'zurueck', 'marke', 'schieben', 'folgen', 'rueckflug'}
glattwort = lambda s: re.sub(r'\s+', ' ', s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss').replace('_', ' ')).strip()
def lesen():
    if not os.path.exists(EDAT): print(f'{os.path.basename(EDAT)} fehlt: alle Zeiten kommen aus der Ersatzliste (BAUEN.md)'); return []
    out = []; roh = json.load(open(EDAT, encoding='utf-8'))
    for e in roh:
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        z = lambda k, v: float(e[k]) if isinstance(e.get(k), (int, float)) and np.isfinite(e[k]) else v
        bis = z('bis', None); bis = bis + L if bis is not None and bis < t - L / 2 else bis; bis = bis if bis is not None and bis > t + .02 else None; w = glattwort(str(e.get('art', ''))); mo = str(e.get('modul') or next(n for a, n in VON if t % L >= a))
        art = next((k for s, r, k in WOERTER if (s is None or s == mo) and re.search(r, w)), None)
        if art == 'schnur' and t > L - 4: art = 'schnurnaht'
        if art == 'stumm': continue
        if art is None: print(f"kein Klang für „{e.get('art')}“ ({mo}, {t:.2f} s), bleibt stumm"); continue
        out.append(dict(st=mo, art=art, t=t, bis=bis, x=float(np.clip(z('x', 0.), -1, 1)), k=float(np.clip(z('staerke', 1.), .1, 1.5)), wort=str(e.get('art', '')), zusatz=False, ersatz=False))
    return out
def abgleich(roh):
    """Meldungen des Films, dazu ERSATZ für fehlende Klangarten (je Modul) und ZUSATZ"""
    ev = [dict(e) for e in roh if e['art'] not in AUS]; da = {(e['st'], e['art']) for e in ev}; neu = lambda q, **w: [dict(st=st, art=art, t=t, bis=bis, x=x, k=k, wort=art, **w) for st, art, t, bis, x, k in q if art not in AUS]
    fehlt = [e for e in neu(ERSATZ, zusatz=False, ersatz=True) if (e['st'], e['art']) not in da]
    if fehlt and roh: print('ERSATZZEITEN (der Film meldet sie nicht):', ', '.join(f"{e['art']} {e['t']:.2f}" for e in fehlt)); STRENG and sys.exit('ABBRUCH wegen --streng')
    ev += fehlt + neu(ZUSATZ, zusatz=True, ersatz=False)
    for e in ev: e['bis'] = e['bis'] and e['t'] % L + e['bis'] - e['t']; e['t'] %= L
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

# ==== Stimme (fertige Schleife ab t = 0): Zeiten unverändert, nur Pegel und dieselbe leichte Entzerrung wie in Teil 1 und 2 ====
vo = s(f'{D}/voice/stimme.flac').copy(); assert abs(len(vo) - N) < 5, 'stimme.flac hat nicht 27 Takte'; vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = rund(lambda q: hp(q, 65), vo); vo = vo - .16 * rund(lambda q: band(q, 180, 380), vo) + .13 * rund(lambda q: band(q, 2600, 5200), vo); vo *= .9 / np.abs(vo).max()
_p = np.abs(vo).max(1); _m = _p[:N // 480 * 480].reshape(-1, 480).max(1); _t = np.percentile(_m[_m > .02], 98.5); _g = np.minimum(1, (_t / np.maximum(_p, 1e-9)) ** .7); _g = glatt(minimum_filter1d(np.r_[_g[-SR:], _g, _g[:SR]], 960), .012)[SR:SR + N]; TEIL = np.abs(vo).max(1) > .02; ZAHM = float(dB(_g.min())), float((_g[TEIL] < .891).mean()); vo *= _g[:, None]; vo *= .9 / np.abs(vo).max()          # nur die lautesten 1,5 % der Spitzen sind sanft zurückgenommen, damit der Begrenzer dort nicht pumpt; -v zeigt, wie stark
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert
HEBEN = [('fuenf', 'Fünf', 1.5), ('p1', 'Airbags', 1.5), ('abstand', 'acht', 1.), ('abstand', 'Meter', 4.)]          # (Satz, Wort, dB): Hier fällt das Wort genau auf den großen Knall („Meter“ spricht Tom dazu rund 8 dB leiser als „acht“). Die Stimme kommt weich ein wenig näher, den Rest des Abstands macht das Ausweichen (AKTION)
_x = np.arange(N) / SR; _h = np.zeros(N)
for _s, _w, _d in HEBEN: _a = im(_s, _w); _b = next(b for x, a, b in WORTE if a == _a); _h = np.maximum(_h, _d * ss(_a - .10, _a - .02, _x) * (1 - ss(_b, _b + .12, _x)))
vo *= lin(_h)[:, None]

# ==== Ein Klang = mehrere Lagen, die zusammen auf einen Höchstpegel gebracht werden ====
fx = np.zeros((N, 2)); PLAN = []; SITZ = []; EINZELN = []          # EINZELN: jeder Klang für sich, zum Messen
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
        g = VREF * 10 ** (k.p / 20) / (rms(band(k.b, 200, 14000), .05).max() + 1e-9); y = k.b * g; u = lp(y, 200); m = rms(u, .05).max(); z = VREF * 10 ** ((k.p + k.tief) / 20); y = y - u * max(0, 1 - z / m) if m > z else y; ring(fx, y, k.t - k.v + v / SR)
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
V = {'schuss': [('batterie3', 17.12, .92), ('batterie2', .90, .86), ('batterie3', 37.97, .92), ('batterie1', 5.83, 1.), ('batterie2', 24.99 + .6, .9), ('batterie3', 8.53, .95), ('batterie1', 38.48, 1.)], 'fern': [('fernknall2', 4.58, 3., 1.), ('gross2', 0., 3., 1.1), ('fernknall1', 0., 3., 1.), ('fernknall2', 9.2, 3., 1.05), ('fernknall3', 0., 3., 1.05), ('gross1', 5.28, 3., 1.12), ('fernknall2', 0., 2.6, .95)]}
IDX = {}
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
glocke_ = lambda n: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** .45) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Bewegung: in der Mitte am schnellsten, dort am lautesten
def bogen(vor, nach, hoch=1.6): return [(-vor + vor * u, np.sin(np.pi / 2 * u) ** hoch) for u in np.linspace(0, 1, 9)] + [(nach * u, np.cos(np.pi / 2 * u) ** hoch) for u in np.linspace(0, 1, 9)[1:]]          # weicher Bogen mit dem Höchstpunkt bei 0
# ==== Klangarten ====
PEGEL = dict(start0=.5, bombe1=-4.5, wisch=-17., schnur=-14.5, schnurnaht=-9.5, flug=-4., gross=1., glitzer=-10.5, sturz=-7., kappe=-9., funke=-12., schuss=-1., faecher=-2.5, zerlegung=-10.5, aus=-14., bandschwung=-12., bandklatsch=-7., bandstraff=-8., kreisel=-10., kreiselnah=-6., sprung=-4., aufschlag=-9., verglueht=-15.,
             kette=-8., stecker=-8., drehteller=-15., pruefton=-16., airbag=1., entfalten=-5., tuch=-9., rollbahn=-10.5, anschlag=-6., glimm=-14., schlaginnen=0., gedaempft=-8., zeitlupe=-13., landung=-5., kringel=-12., rueckflug=-10., schwung=-13., ausbruch=1., fontaene=-4.5, zurueck=-6., marke=-13., schieben=-15., fontaeneaus=-14., turm=-14., krone=-10., folgen=-18.)
NAME = dict(start0='F2-Rakete zündet hinten und faucht aus dem Bild', bombe1='… zerlegt sich über der Gasse', wisch='Lichtwisch über das Zeichen', schnur='Zündschnur sprüht', schnurnaht='Zündschnur der hinteren Rakete glimmt bis zur Naht', flug='Rakete zündet und reißt die Kamera mit: Treibsatz, Heulen, Fahrtwind', gross='Große goldene Zerlegung', glitzer='… Glitzern und Knistern', sturz='Sturz zum Platz: Fahrtwind', kappe='Glühendes Flöckchen trifft die Schutzkappe und zerstiebt', funke='Funke setzt auf, Lichtkreis',
            schuss='Batterieschuss auf die Ziffer', faecher='Fächerschuss auf „EU“', zerlegung='… Bombette zerlegt sich über dem Platz', aus='Platzhalter erlischt', bandschwung='Absperrband schwingt heran', bandklatsch='Absperrband klatscht an', bandstraff='Absperrband strafft sich', kreisel='Bodenkreisel zischt um die Packung', kreiselnah='Kreisel dicht vor der Linse', sprung='Kreisel springt über die Kamera', aufschlag='Kreisel schlägt auf', verglueht='Kreisel verglüht',
            kette='Knallerkette hinten auf dem Platz', stecker='Zündkabel rastet ein', drehteller='Drehteller surrt und rastet ein', pruefton='Prüflampe mit leisem Ton', airbag='Airbag reißt die Abdeckung auf', entfalten='Airbag entfaltet sich auf uns zu', tuch='Stoff gleitet nach unten weg', rollbahn='Karton rollt auf der Rollenbahn', anschlag='Karton stößt an den Anschlag', glimm='… es glimmt im Karton', schlaginnen='Dumpfer Schlag im Karton, er springt hoch', gedaempft='… gedämpfter Schlag in Zeitlupe', zeitlupe='Zeitlupe: Pappe ächzt', landung='Karton landet auf den Rollen', kringel='Rauchkringel pufft aus dem Griffloch',
            rueckflug='Kamera fliegt zurück in die Gasse', schwung='Kamera schwingt zur nächsten Station (dezent)', ausbruch='Vulkan bricht aus', fontaene='Fontäne rauscht und knistert', zurueck='Druck wirft uns acht Meter zurück', marke='Marke 8 m leuchtet auf', schieben='Packung schiebt sich ins Bild', fontaeneaus='Fontäne geht aus', turm='Schau am Skyline Tower, fern', krone='Krone am Skyline Tower, fern', folgen='Blase „Folgen“ erscheint (sehr leise)')
STAERKE = lambda k: float(np.clip(5 * np.log10(max(k, .1)), -4, 1.))
def dichte(EV):
    """Weniger ist mehr: höchstens so viele gleiche Klänge, wie man einzeln wahrnimmt"""
    MIN = dict(turm=.55, krone=1., zerlegung=.3, wisch=.5, gedaempft=.25, kreiselnah=.6, faecher=.08, funke=.2); HOECHSTENS = dict({k: 1 for k in EINMAL}, turm=7, krone=3, zerlegung=5, wisch=3, funke=5, schuss=4, faecher=3, aus=2, pruefton=3, gedaempft=3, kreiselnah=2); gut = []
    for e in EV:
        g = [q for q in gut if q['art'] == e['art']]
        if len(g) >= HOECHSTENS.get(e['art'], 99) or g and e['t'] - g[-1]['t'] < MIN.get(e['art'], 0): SCH and print(f"weggelassen (zu dicht oder zu viele): {e['t']:.2f} {e['wort']}"); continue
        e['nr'] = len(g); e['db'] = PEGEL[e['art']] + (0. if e['ersatz'] or e['art'] in EINMAL else STAERKE(e['k'])); gut.append(e)
    return gut
G5 = (1.146, 1.363, 1.530, 1.819, 2.292)          # g-Moll-Pentatonik auf dem Weinglas (D F G B D), wie in den ersten beiden Teilen
def spiel(e):
    t, bis, x, art, db, nr = (e[q] for q in ('t', 'bis', 'x', 'art', 'db', 'nr')); d = bis - t if bis else None
    S = lambda sitz=None, tief=4., pl=0., nach=6., vor=3.5, at=None, gipfel=None: Klang(t if at is None else at, db + pl, NAME[art], x, sitz, tief, nach, vor, gipfel)
    if art == 'start0':          # Bild 0: Zündung schlägt, der Treibsatz faucht, sie zieht mit fallendem Heulen nach oben weg. Glanz über 9 kHz bleibt draußen, das wäre auf dem Handy schrill
        with S(0., 7., nach=5.) as k:
            k.lage('batterie3', 0., -2., 17.12, .7, .001, .45, .82, auf=True, h=38, f=3200, satt=.8); k.lage('flamme1', 0., -4., .12, .42, .002, .25, .85, auf=True, h=60, f=6000, satt=.5); k.lage('rstart2', -.06, 0., .14, 1., .03, .4, .92, h=80, f=8500, satt=.4, weg=[(0, .12), (.5, .2), (1., .3)])
            k.flug('rflug1', .30, -1., 1.79, [(-.3, 0), (-.13, .55), (0, 1), (.35, .78), (.8, .42), (1.4, .17), (2.2, 0)], (1.02, .88), .35, weg=[(-.3, .1), (.6, .2), (2., .35)], h=170, f=7500, satt=.3); k.lage('fontaene4', 0., -6., 1.02, 1.5, .01, .8, 1., h=900, f=8000, zu=[(0, 1.), (.3, .8), (.8, .3), (1.5, 0)]); k.lage('rflug3', -.1, -3., 6.6, 1.7, .08, .7, .9, h=45, f=900, satt=.6)
    elif art == 'bombe1':          # klein, weit oben: nur der dumpfe Schlag und ein Hauch Knistern
        with S(0., 6., nach=5.) as k: k.lage('fernknall2', 0., 0., 4.58, 3., .001, 1.5, 1., auf=True, h=45, f=3400, satt=.6); k.lage('fizz1', .12, -9., .9, 1.1, .1, .6, .9, h=1200, f=6500, p=.1)
    elif art == 'wisch':          # nie ein deutlicher Ton: nur ein Hauch Glas und Luft
        with S(None, 1., nach=3.) as k: k.lage('licht1', 0., 0., (3.40, 6.42)[nr % 2], .9, .02, .7, 1.2, h=200, f=3500); k.lage('glas1', .04, -5., 1.19, .9, .01, .7, G5[(0, 2, 1)[nr % 3]], h=500, f=6500)
    elif art == 'schnur':          # sprüht erst klein und wird bis zur Zündung lauter
        n = max(d or 1., .4)
        with S(None, 0., nach=n + 1) as k: k.lage(lang('schnur2', (6., 21., 33.)[nr % 3], 9., n + .05), 0., 0., 0., n + .05, .05, .04, 1., h=900, f=7500, zu=[(0, .5), (.6 * n, .6), (n, 1.)]); k.lage('flackern1', 0., -5., .04, .5, .01, .3, 1.15, h=500, f=6500)
    elif art == 'schnurnaht':          # wächst unter dem letzten Satz an und mündet genau an der Naht in die Zündung
        n = d or 2.3
        with S(None, 0., nach=n + 1) as k: k.lage(lang('schnur2', 12., 9., n + .02), 0., 0., 0., n + .02, .3, .02, .95, h=700, f=5800, zu=[(0, .15), (.5 * n, .35), (.85 * n, .7), (n, 1.)]); k.lage('schnur1', n - .62, -5., .2, .62, .3, .02, 1., h=600, f=4800)
    elif art == 'flug':          # der zweite, größere Start: Schlag, Treibsatz direkt neben uns, steigendes Heulen, Wind; kurz vor der Zerlegung reißt alles ab, dann ist Platz für den Knall
        n = T_PLATZ - t; CA.setdefault('heul', s('rflug1')[int(2.05 * SR):int(6.2 * SR)][::-1].copy()); a = [(0, 0), (.04, 1.), (.4, .72), (.9, .46), (1.5, .52), (2.1, .42), (2.7, .24), (n - .22, .07), (n - .02, 0)]
        with S(0., 7., nach=n + 2.) as k:
            k.lage('moerser1', 0., -2., 8.24, 1.6, .001, 1., .86, auf=True, h=38, f=2800, satt=.8); k.lage('flamme1', 0., -5., .12, .42, .002, .25, .75, auf=True, h=60, f=5500, satt=.5); k.lage('rstart2', -.04, 0., .16, 1., .03, .45, .82, h=70, f=5000, satt=.5); k.lage('rstart1', .02, -4., 1.36, .62, .04, .3, .85, h=200, f=5000)
            k.lage(lang('fontaene4', 2.2, 11., n + .1), 0., -4., 0., n, .01, .05, .85, h=300, f=4800, zu=[(p_ / .9 * .9, w) for p_, w in a]); k.lage('rflug3', .1, -2., 6.5, 2.2, .1, .6, .62, h=40, f=1200, satt=.7, zu=[(0, .6), (.5, 1.), (2., .7), (3.3, 0)])
            k.lage('heul', .15, -8., .25, n - .35, .5, .25, 1.1, h=350, f=4500, zu=[(0, 0), (.8, .6), (1.9, 1.), (2.6, .5), (3., 0)], weg=[(0, 0.), (1., -.2), (2., .3), (3., 0.)]); k.lage('hoehenwind1', .3, -5., 40., n - .4, .5, .3, 1.1, h=200, f=4000, zu=[(0, 0), (.7, .8), (1.4, 1.), (2.3, .5), (2.9, 0)])
    elif art == 'gross':          # Höhepunkt: trockener Schlag, tiefer Druck, langer Nachhall über der Stadt
        with S(0., 8., nach=7.) as k: k.lage('gross1', 0., 0., 5.28, 4.8, .001, 2.5, .94, auf=True, h=34, f=7500, satt=.7, zu=[(0, 1.), (.5, .8), (1.6, .45), (5., 0)]); k.lage('moerser1', 0., -2., 10.98, 1.7, .001, 1.2, .72, auf=True, h=34, f=2500, satt=.8); k.lage('gross4', .02, -5., 6.75, 3.8, .002, 2., 1., auf=True, h=300, f=6500, p=.15)
    elif art == 'glitzer':
        n = min(d or 2.6, 2.8)
        with S(None, 0., nach=n + 2) as k: k.lage('gross3', 0., 0., 2.35, n, .35, 1.1, 1., h=1300, f=7000); k.lage('fizz1', .15, -2., .86, 1.25, .1, .5, .92, h=1000, f=7000, p=-.3); k.lage('fizz1', .85, -5., .86, 1.25, .1, .5, 1.1, h=1000, f=7000, p=.35); k.lage('rstart4', .5, -7., 5.1, 1.7, .3, .8, .95, h=900, f=6500, p=.1)
    elif art in ('sturz', 'rueckflug', 'schwung'):          # reiner Wind, am schnellsten Punkt der Fahrt am lautesten, dann bremst er weich ab
        n = d or 2.; m = SPITZE(t, t + n); zu = [(t - m - .15, 0), (.45 * (t - m), .4), (0, 1), (.5 * (t + n - m), .5), (t + n - m + .2, 0)]
        with S(None, 5., nach=4., vor=3.5, at=m) as k: k.flug('hoehenwind1', 0., 0., 60., zu, (.9, 1.05), .5, (.2, -.25) if art == 'sturz' else (-.25, .25), .6, h=140, f=4500, eben=.2); k.flug('fahrt3', 0., -4., 36., zu, (.9, 1.1), .4, (.2, -.25) if art == 'sturz' else (-.25, .25), .6, h=500, f=6500, eben=.15); k.lage('whoosh', -.28, -4., 0., .85, .06, .35, .8, h=42, f=3500, satt=.5)
    elif art == 'kappe':          # winzig: Tick auf Kunststoff, dann ein kurzes Sprühen; kein Glaston, der gehört den fünf Funken
        with S(0., 1., nach=2.) as k: k.lage('klick2', 0., -4., 0., .09, .001, .05, .8, auf=True, h=300, f=5000); k.lage('flackern1', 0., 0., .05, .7, .002, .5, 1.25, h=700, f=7000)
    elif art == 'funke':          # fünf Funken, fünf leise Glastöne aufwärts, jeder mit kurzem Fauchen
        with S(0., 3., nach=4.) as k: k.lage('licht1', 0., 0., (3.40, 6.42, 9.72)[nr % 3], 1.1, .002, .8, .95, auf=True, h=70, f=2200, satt=.3); k.lage('flackern1', 0., -4., .05, .7, .004, .5, 1.1, h=500, f=6500); k.lage('glas1', .0, -3., 1.19, 1.3, .002, 1., G5[nr % 5], auf=True, h=500, f=7500)
    elif art in ('schuss', 'faecher'):          # Abschuss aus dem Rohr: kurzer, tiefer Schlag im Bauch, dahinter steigt der Effekt; vier verschiedene echte Schüsse
        v = nimm('schuss'); f = art == 'faecher'
        with S(0., 8., nach=4.) as k: k.lage(v[0], 0., 0., v[1], .85, .001, .5, v[2] * (1.12 if f else 1.), auf=True, h=38, f=7000, satt=.7); k.lage('moerser1', 0., -5., (2.70, 5.44, 8.22, 10.98)[nr % 4], 1.4, .001, .9, 1.05, auf=True, h=45, f=2200, satt=.5); k.lage('rstart2', .03, -8., .2, .75, .03, .3, (1.25, 1.4, 1.15, 1.32)[nr % 4], h=500, f=6000)
    elif art == 'zerlegung':          # hoch über uns, dumpf, damit die Schüsse vorn bleiben
        v = nimm('fern')
        with S(0., 6., nach=5.) as k: k.lage(v[0], 0., 0., v[1], v[2], .001, 1.4, v[3], auf=True, h=45, f=2800, satt=.4); k.lage('fizz1', .1, -9., .9, 1., .1, .5, 1. + .08 * nr, h=1200, f=6000)
    elif art == 'aus':          # etwas geht aus: kleiner Schalter, das Licht fällt nach unten weg
        with S(0., 3., nach=3.) as k: k.lage('klick2', 0., -3., 0., .1, .001, .05, .7, auf=True, h=200, f=4000); k.lage('spotaus', 0., 0., 4.60, 1.1, .002, .8, .8, auf=True, h=70, f=1500, satt=.4)
    elif art == 'bandschwung':          # Band fliegt von beiden Seiten heran
        n = d or .16
        with S(None, 1., nach=2.) as k:
            for i, q in enumerate((-.5, .5)): k.lage('stoff1', -.02 + .03 * i, -2. * i, .56, n + .12, .04, .06, 1.2 - .1 * i, h=250, f=6000, p=q); k.lage('band1', -.02 + .03 * i, -5., .55, n + .1, .06, .05, 1.35, h=600, f=5500, p=q)
    elif art == 'bandklatsch':          # Folie schlägt auf Pappe, zwei Bahnen kurz nacheinander
        with S(0., 3., nach=3.) as k: k.lage('karton3', 0., 0., .04, .35, .001, .2, 1.25, auf=True, h=90, f=5500, satt=.3); k.lage('stoff2', 0., -2., 24., .5, .001, .25, 1.5, auf=True, h=300, f=7000, p=-.3); k.lage('stoff2', .055, -4., 8.2, .5, .001, .25, 1.6, auf=True, h=300, f=7000, p=.3)
    elif art == 'bandstraff':          # zieht sich mit einem Ruck fest: gedehnte Folie, dann ein kurzer trockener Schlag
        with S(0., 2., nach=3.) as k: k.lage('stoff2', 0., 0., 12.3, .4, .001, .2, 1.8, auf=True, h=250, f=6500); k.lage('band2', -.13, -5., 1.1, .3, .04, .05, 1.3, h=400, f=5000, zu=[(0, .3), (.13, 1.), (.23, 0)]); k.lage('karton4', 0., -4., .05, .3, .001, .2, 1.4, auf=True, h=100, f=3500)
    elif art == 'kreisel':          # dichtes Sprühen, das mit jeder Umrundung von Seite zu Seite zieht; auf „N-E-M“ ist er hinter der Packung und deshalb leiser und dumpfer. Kein Ton, der die offene Frage andeutet
        n = d or 5.; m = im('nem', 'N-E-M') - t; k_ = B('komm') - t; q = np.arange(0, n + .05, .05); bahn = .42 * np.sin(2 * np.pi * (q - .3) / .62) * np.interp(q, (0, .5, k_ + .5, n), (.4, 1., 1., .3))
        with S(None, 2., nach=n + 1) as k: k.lage(lang('kreisel1', 8., 24., n), 0., 0., 0., n, .1, .5, 1., h=450, f=7000, puls=(8.2, .3), zu=[(0, 0), (.18, .9), (m - .35, .85), (m, .45), (m + .55, .5), (k_ - .1, .8), (k_ + 1.2, .75), (n - .5, .5), (n, 0)], weg=list(zip(q, bahn))); k.lage(lang('fontaene4', 3., 9., n), 0., -7., 0., n, .1, .5, .8, h=200, f=1600, puls=(8.2, .5), zu=[(0, 0), (.2, 1.), (m, .5), (k_, .9), (n, 0)])
    elif art == 'kreiselnah':          # ein Wischen dicht an der Linse vorbei
        m = t + (d or .2) / 2; q = (-.6, .6) if nr % 2 else (.6, -.6)
        with S(None, 4., nach=2., vor=2., at=m, gipfel=0.) as k: k.flug('kreisel1', 0., 0., 20., [(-.4, 0), (-.12, .4), (0, 1), (.1, .5), (.35, 0)], (1.25, .9), .06, q, .1, h=300, f=7500, eben=.03); k.flug('rflug2', 0., -3., 3.55, [(-.3, 0), (-.1, .5), (0, 1), (.12, .4), (.35, 0)], (1.3, 1.), .06, q, .1, h=70, f=3000, satt=.4, eben=.05)
    elif art == 'sprung':          # Funkenstoß nach unten, dann über uns weg
        with S(0., 6., nach=3.) as k: k.lage('batterie2', 0., -4., 24.99 + .62, .5, .001, .3, 1.35, auf=True, h=60, f=4000, satt=.5); k.lage('rstart2', -.06, 0., .2, .9, .02, .35, 1.1, h=90, f=7500, satt=.4, weg=[(0, 0.), (.3, 0.), (.8, -.3)]); k.flug('kreisel1', .22, -3., 30., [(-.24, 0), (-.1, .5), (0, 1), (.15, .5), (.5, 0)], (1.2, .85), .08, (.1, -.35), .2, h=400, f=7500, eben=.05); k.flug('rflug2', .25, -3., 6.3, [(-.25, 0), (0, 1), (.2, .5), (.6, 0)], (1.2, .9), .1, (.1, -.35), .2, h=50, f=1500, satt=.5)
    elif art == 'aufschlag':
        with S(0., 3., nach=3.) as k: k.lage('karton3', 0., 0., .04, .3, .001, .2, 1.5, auf=True, h=100, f=4000, satt=.4); k.lage('flackern1', 0., -2., .05, .6, .003, .4, 1.2, h=600, f=6500)
    elif art == 'verglueht':
        with S(None, 0., nach=3.) as k: k.lage('schnuraus1', 0., 0., .85, 1.35, .08, .4, 1., h=700, f=6500)
    elif art == 'kette':          # weit hinten: dumpf und mit Echo, damit „böllern“ verständlich bleibt
        n = min(max(d or 1.2, .8), 1.8)
        with S(0., 4., nach=n + 2) as k: k.lage('kette1', 0., 0., 15.46, n + .1, .002, .25, .9, auf=True, h=110, f=3200, satt=.4); k.lage('kette2', .14, -7., 15.46, n + .3, .01, .5, .85, h=150, f=1600)
    elif art == 'stecker':          # zweistufig: anlegen, einrasten
        with S(0., 3., nach=2.) as k: k.lage('stecker1', 0., 0., 2.93, .22, .001, .12, .82, auf=True, h=110, f=7000, satt=.5); k.lage('stecker1', -.12, -9., 2.79, .1, .004, .05, .9, h=250, f=6000); k.lage('klick2', 0., -4., 0., .09, .001, .05, .8, auf=True, h=300, f=6000); k.lage('karton3', 0., -8., .04, .2, .001, .12, 1.6, auf=True, h=120, f=900)
    elif art == 'drehteller':          # leises Laufen auf Rollen, am Ende rastet er ein (eine Bewegung, ein Klang)
        n = d or 1.1
        with S(None, 2., nach=n + 1) as k: k.lage('rollen2', 0., 0., 2., n + .02, .2, .08, 1.5, h=250, f=3000, zu=[(0, .2), (.3 * n, 1.), (.75 * n, .8), (n, .15)]); k.lage('stecker1', n, -1., 2.93, .2, .002, .12, 1.15, h=200, f=5000)
    elif art == 'pruefton':          # zwei gleiche, der dritte zweistufig: bereit. Tief gelegt und weich, kein Piepsen
        with S(0., 0., nach=2.) as k: k.lage('pruef1', 0., 0., 1.08, .14 if nr < 2 else .24, .004, .06, .62 if nr < 2 else .78, h=250, f=3200); k.lage('klick2', 0., -6., 0., .08, .001, .05, .9, auf=True, h=300, f=4500)
    elif art == 'airbag':          # Zündung und Druckluft, die Abdeckung reißt, der Stoff schießt heraus
        with S(0., 8., nach=4.) as k: k.lage('batterie1', 0., -1., 24.99, .8, .001, .5, .8, auf=True, h=36, f=4500, satt=.8); k.lage('luftstoss2', 0., 0., .03, 1.0, .001, .55, .9, auf=True, h=55, f=7500, satt=.5, zu=[(0, 1.), (.15, .8), (.5, .4), (1.1, 0)]); k.lage('bumm2', 0., -2., 0., 1.6, .001, 1., .85, auf=True, h=36, f=1500, satt=.6); k.lage('schirm1', .02, -3., .03, .9, .01, .3, 1.05, h=100, f=6500); k.lage('karton2', 0., -7., .70, .35, .001, .2, 1.1, auf=True, h=250, f=6000)
    elif art == 'entfalten':          # Zeitlupe: schwere Bahnen schlagen auf, bis der Stoff das Bild füllt; dann wird es für einen Augenblick dumpf und still
        n = max(d or 1.4, .8)
        with S(None, 6., nach=n + 2) as k:
            k.lage('segel1', 0., 0., .02, n * .72, .15, .2, .72, h=60, f=4500, satt=.4, zu=[(0, .3), (.55 * n, .8), (.78 * n, 1.), (.95 * n, .25), (n, 0)]); k.lage('hoehenwind1', 0., -4., 80., n, .2, .2, .8, h=60, f=1500, satt=.4, zu=[(0, .2), (.75 * n, 1.), (n, .2)])
            for q, a_, p_, r_ in ((.24, 4.9, -.4, .75), (.5, 8.3, .45, .7), (.74, 16.5, 0., .62)): k.lage('stoff2', q * n, -4. + 3 * q, a_ - .4, 1., .01, .45, r_, auf=True, h=70, f=5000, satt=.4, p=p_)
    elif art == 'tuch':          # der Stoff rutscht am Bild herunter
        n = max(d or .45, .35)
        with S(None, 2., nach=2.) as k: k.lage('tuchgriff1', 0., 0., 2.0, n + .15, .1, .15, 1., h=250, f=6500, zu=[(0, .4), (.5 * n, 1.), (n + .15, 0)]); k.lage('decke1', .05, -3., .62, n + .1, .1, .2, .9, h=120, f=4500)
    elif art == 'rollbahn':          # Rollen laufen an und werden kurz vor dem Anschlag am schnellsten
        n = d or 1.1
        with S(None, 4., nach=n + 1) as k: k.lage('rollen3', 0., 0., 9.4, n + .06, .2, .04, 1.08, h=130, f=6000, satt=.3, puls=(9., .25), zu=[(0, .3), (.4, .8), (n, 1.)]); k.lage('rollen1', 0., -3., 3., n + .04, .25, .04, .95, h=90, f=3500, satt=.4)
    elif art == 'anschlag':
        with S(0., 5., nach=3.) as k: k.lage('karton1', 0., 0., .05, .7, .001, .4, .95, auf=True, h=60, f=5500, satt=.5); k.lage('schlag2', 0., -7., 1.88, .5, .001, .3, 1.25, auf=True, h=90, f=2500); k.lage('aufbau1', .03, -10., 9.05, .5, .004, .3, 1.1, h=200, f=4500)
    elif art == 'glimm':          # nur durch die Pappe zu hören
        n = d or .5
        with S(None, 2., nach=n + 1) as k: k.lage(lang('schnur2', 40., 6., n), 0., 0., 0., n, .15, .03, .8, h=250, f=1900, zu=[(0, .2), (n / .8, 1.)]); k.lage('kette1', .1, -3., 5.5, n - .1, .1, .03, .7, h=100, f=700, satt=.3)
    elif art == 'schlaginnen':          # alles dumpf: Knall im Bauch des Kartons, die Pappe schlägt auf, Rauch zischt aus den Nähten
        with S(0., 9., nach=4.) as k: k.lage('batterie1', 0., 0., 5.83, .8, .001, .5, .68, auf=True, h=34, f=900, satt=.9); k.lage('bumm1', 0., -2., 0., 1.4, .001, .8, .7, auf=True, h=36, f=700, satt=.7); k.lage('karton1', 0., -2., .05, .6, .001, .3, .8, auf=True, h=80, f=4500, satt=.4); k.lage('karton4', .03, -5., .04, .5, .001, .3, .9, auf=True, h=150, f=4500); k.lage('gasstoss1', .04, -8., 1.02, .95, .03, .6, .9, h=350, f=4500, zu=[(0, 1.), (.35, .5), (1.05, 0)])
    elif art == 'gedaempft':          # Zeitlupe: tiefer, langsamer, ohne Glanz
        with S(0., 9., nach=4.) as k: k.lage('batterie3', 0., 0., (37.99, 7.02, 44.8)[nr % 3], .7, .001, .4, .5, auf=True, h=32, f=500, satt=.9); k.lage('karton3', 0., -3., .04, .4, .001, .25, .5, auf=True, h=60, f=1500)
    elif art == 'zeitlupe':          # Pappe und Klebeband werden langsam gedehnt
        n = d or 1.9
        with S(None, 3., nach=n + 2) as k: k.lage('karton2', .15, 0., .22, min(.8, n * .45), .08, .3, .45, h=90, f=2600, satt=.3); k.lage('band2', .35, -4., 1.2, (n - .5) * .55, .3, .3, .55, h=250, f=2600); k.lage(lang('rauch1', 4., 8., n), .1, -4., 0., n - .1, .3, .6, .8, h=300, f=2800, zu=[(0, 1.), (n, .3)])
    elif art == 'landung':          # setzt sich: Pappe dumpf, die Rollen klappern kurz nach
        with S(0., 6., nach=3.) as k: k.lage('karton1', 0., 0., .05, .8, .001, .4, .85, auf=True, h=50, f=4500, satt=.6); k.lage('aufbau1', .02, -5., 9.05, .55, .004, .35, .95, h=120, f=4500); k.lage('schlag1', 0., -5., 2.84, .5, .001, .3, .95, auf=True, h=40, f=900, satt=.5); k.lage('karton4', .13, -9., .04, .35, .001, .2, 1.1, auf=True, h=120, f=4000)
    elif art == 'kringel':
        with S(None, 2., nach=3.) as k: k.lage('gasstoss1', 0., 0., 1.03, .5, .05, .35, 1.1, h=200, f=3800, zu=[(0, .5), (.08, 1.), (.45, 0)]); k.lage('rauch2', .02, -4., 1.2, 1.2, .1, .8, 1., h=500, f=5000)
    elif art == 'ausbruch':          # stärkster Schlag der zweiten Hälfte: Druck, Flamme, die Fontäne reißt auf
        with S(0., 8., nach=5.) as k: k.lage('batterie1', 0., 0., 24.99, .9, .001, .5, .74, auf=True, h=34, f=5000, satt=.8); k.lage('gross1', 0., -4., 5.28, 3., .001, 2., .85, auf=True, h=34, f=2200, satt=.6); k.lage('flamme1', 0., -5., .12, .42, .002, .25, .7, auf=True, h=60, f=5000, satt=.5); k.lage('fontaene4', 0., -2., .97, 1.4, .001, .9, .92, auf=True, h=200, f=7500, zu=[(0, 1.), (.4, .7), (1.4, 0)])
    elif art == 'fontaene':          # dichtes Rauschen mit Knistern, folgt der Höhe der Fontäne und wird unter der Schlussfrage klein
        n = d or 4.8; fr = B('frage') - .25 - t; nm = im('frage', 'N-E-M') - .15 - t; zu = [(0, .4), (.25, 1.), (.9, .9), (fr, .8), (nm, .42), (nm + .8, .36), (n - .2, .16), (n, 0)]
        with S(None, 5., nach=n + 1) as k: k.lage(lang('fontaene4', 2.2, 13., n + .1), 0., 0., 0., n, .04, .1, .92, h=180, f=6800, satt=.3, zu=[(q / 1., w) for q, w in zu]); k.lage(lang('fontaene3', 6., 9., n + .1), 0., -4., 0., n, .1, .1, 1., h=1200, f=7500, zu=zu, p=.2); k.lage(lang('rflug3', 6.9, 1.1, n + .1, .3), 0., -4., 0., n, .05, .2, .8, h=40, f=500, satt=.6, zu=zu)
    elif art == 'zurueck':
        m = t + .36
        with S(None, 6., nach=2., vor=1.5, at=m) as k: zu = [(-.36, 0), (-.12, .6), (0, 1), (.25, .6), (.8, 0)]; k.flug('hoehenwind1', 0., 0., 100., zu, (1.2, .9), .2, (0., 0.), .3, h=110, f=4000, eben=.08); k.lage('whoosh', -.29, -2., 0., .85, .03, .4, .8, h=40, f=3000, satt=.6)
    elif art == 'marke':
        with S(0., 3., nach=3.) as k: k.lage('licht1', 0., 0., 3.40, 1.2, .002, .9, .9, auf=True, h=70, f=2500, satt=.4); k.lage('glas1', 0., -5., 1.19, 1., .003, .8, G5[0], auf=True, h=500, f=6000)
    elif art == 'schieben':
        with S(None, 1., nach=2.) as k: k.lage('kuvert1', 0., 0., .05, .5, .08, .25, .75, h=180, f=4500); k.lage('decke1', .05, -4., .25, .5, .15, .25, .8, h=150, f=2500)
    elif art == 'fontaeneaus':
        with S(None, 0., nach=3.) as k: k.lage('schnuraus1', 0., 0., .95, 1.2, .05, .4, .9, h=600, f=6000)
    elif art in ('turm', 'krone'):          # rund 300 m entfernt: nur der dumpfe Rest
        v = nimm('fern')
        with S(None, 7., nach=6.) as k: k.lage(v[0], 0., 0., v[1], v[2], .004, 1.5, v[3] * .9, auf=True, h=38, f=2400 if art == 'krone' else 1500, satt=.5); art == 'krone' and k.lage('fernknall3', .22, -3., 4.78, 3., .01, 2., .95, h=38, f=1800, satt=.4)
    elif art == 'folgen':
        with S(None, 0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)
    else: raise ValueError('Klangart ohne Klang')
_q = open(__file__, encoding='utf-8').read(); KLINGT = {w for m in re.findall(r"^    (?:el)?if art (?:==|in) (.*?):", _q, re.M) for w in re.findall(r"'(\w+)'", m)}; assert not ({a[2] for a in WOERTER} - {'stumm'} | {a[1] for a in ERSATZ + ZUSATZ} | set(PEGEL)) - KLINGT and set(PEGEL) == set(NAME), 'Klangart ohne Klang, Pegel oder Namen'          # nichts darf still unter den Tisch fallen
EV = abgleich(lesen()); GUT = dichte(EV)
if '--liste' in sys.argv:          # nur zeigen, welche Bewegung welchen Klang bekommt, ohne zu mischen
    for e in GUT: print(f"{e['t']:6.2f} s  {e['bis'] and round(e['bis'], 2) or '':>6}  {e['st']:12s} {e['art']:12s} {e['db']:+6.1f} dB  {'(Zusatz)' if e['zusatz'] else '(Ersatzzeit)' if e['ersatz'] else '„' + e['wort'] + '“'}")
    sys.exit()
for e in GUT:
    try: spiel(e)
    except Exception as f: sys.exit(f"ABBRUCH: {e['t']:.2f} {e['art']} ließ sich nicht vertonen: {f!r}. Ohne diesen Klang wird nicht gemischt.")

# ==== Raum: kurzer, dumpfer Nachhall überall, in der Gasse, auf dem Platz und hoch über der Stadt je ein eigener längerer (Faltung im Ring, bleibt nahtlos) ====
tt = np.arange(N) / SR; ringfenster = lambda a, b, ein, aus: (ss(a - ein / 2, a + ein / 2, tt) * (1 - ss(b - aus / 2, b + aus / 2, tt)) if a < b else np.maximum(ss(a - ein / 2, a + ein / 2, tt), 1 - ss(b - aus / 2, b + aus / 2, tt)))[:, None]
GASSE = ringfenster(47.9, 4.75, 1.2, .5); PLATZ = ringfenster(10.6, 47.7, 1.4, 1.2); HOCH = ringfenster(4.9, 10.6, .8, 1.2); LANGSAM = ringfenster(*LUPE, .16, .3)          # Räume: enge Gasse, offener Platz vor dem Glasturm, hoch über der Stadt
def hall(x, laenge, tau, a, b, vor):
    n = int(laenge * SR); h = np.random.default_rng(7).standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / tau)[:, None]; h[:int(vor * SR)] = 0; h = band(h, a, b); h /= np.sqrt((h ** 2).sum(0)); return np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)
dumpf = lambda x: x * (1 - LANGSAM) + .8 * rund(lambda q: lp(q, 420), x) * LANGSAM          # Zeitlupe: nur das Bett, der Karton bleibt klar
fx = fx + lin(-21) * hall(fx, .5, .085, 160, 2600, .014) + lin(-17) * hall(fx * GASSE, .9, .20, 150, 2400, .022) + lin(-16) * hall(fx * PLATZ, 2.2, .46, 120, 1700, .075) + lin(-17) * hall(fx * HOCH, 3., .75, 90, 1200, .16)          # in der Gasse kurz, vom Glasturm kommt das Echo nach 75 ms zurück, oben rollt es lange über die Stadt

# ==== Bett: Silvesternacht in der Ferne, Wind, Fahrtwind nach dem Tempo der Kamera ====
def schleife(name, a, d, X=1.5):
    j = int(X * SR); q = s(lang(name, a, d, L + X + .1, 1.)); y = q[j:j + N].copy(); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); return y          # das Ende läuft in den Vorlauf des Anfangs über
PB = lambda x, d: x * VREF * lin(d) / np.sqrt((band(x, 200, 14000) ** 2).mean()); FI = lambda x, a, b: rund(lambda q: lp(hp(q, a), b), x)
def ruhig(x, n=.4):          # nimmt einzelnen nahen Knallern der Aufnahme die Spitze, damit im Bett nichts hervorsticht, was man nicht sieht
    e = rms(T3(x), n)[N:2 * N]; m = np.median(e); return x * np.minimum(1, 1.25 * m / np.maximum(e, 1e-9))[:, None]
def tempo():          # m/s der Kamera aus fahrt.json ({dt, v}, werkzeug/kamera.mjs und kamera.py)
    f = json.load(open(f'{D}/fahrt.json', encoding='utf-8')); v = np.array(f['v'], float); assert np.isfinite(v).all(); return np.interp(tt, np.arange(len(v)) * f['dt'], v, period=L)
v = tempo(); ve_ = glatt(np.r_[v, v, v], .4)[N:2 * N]; FAHRT = np.clip(ve_ / 30, 0, 1.2)[:, None] ** 1.15; boe = (1 + .22 * np.sin(2 * np.pi * (3 * tt / L + .12)) + .14 * np.sin(2 * np.pi * (7 * tt / L + .55)))[:, None]          # der Wind atmet in ganzen Wellen je Umlauf
NACHT = PB(ruhig(FI(schleife('fern3', 90., 75.), 70, 4500)), -29.) * (1 + .5 * HOCH); KNALLE = PB(ruhig(FI(schleife('fern1', 64., 34.), 45, 1800), .15), -31.) * (1 + .6 * HOCH); WIND = PB(FI(schleife('wind1', 6., 80.), 130, 4500), -40.) * boe; LUFT = PB(FI(schleife('hoehenwind1', 20., 80.), 110, 4500), -15.) * FAHRT
bett = dumpf(NACHT + KNALLE + WIND + LUFT)
ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]; bett = bett * duck          # Bett und Musik weichen der Stimme sanft um bis zu 5 dB

# ==== Musik „Displaced“, taktgenau aus der Aufnahme gesetzt (Takte ab 0, Viertaktgruppen bleiben möglichst erhalten) ====
# 24–28 mit Bassschlag ab dem ersten Bild · 20–21 ohne Schlag beim Sturz und beim Lesen der Nummer (10,91 s) · 40–43 setzt mit dem ersten Schuss auf „Null“ ein (15,27 s) · 20–23 ohne Schlag ab „Finger davon“ und beim NEM (24,0 s)
# 47–49 mit Schlag ab „Mit P eins“ (32,73 s) · 21–22 ohne Schlag, während die Raute gelesen wird (39,27 s) · 50–54 ab 43,64 s, kurz bevor der Karton hochgeht, bis in die Fontäne · 22–23 ohne Schlag ab der Schlussfrage (54,55 s) · 23 → 24 läuft im Original genauso weiter: Der Schlag setzt an der Naht mit dem ersten Bild ein
def andere_musik():
    """Setzt das Stück aus musik/<name>.py (STUECK) auf den Ring. Folge = Takte der Aufnahme ab 0, sie füllen die 58,909 s genau; dafür läuft die Aufnahme minimal schneller oder langsamer.
    Aufeinanderfolgende Takte bleiben ungeschnitten, auch über die Naht. An jedem Schnitt wird kurz vor der Eins überblendet, damit der erste Schlag ganz bleibt."""
    d = dict(titel='', stimme_db=-22., tief=.6, mitten_db=0., ausweichen=.42, blende=.045, vorlauf=.006, weich={}, verlauf=[], mitten_verlauf=[]); neu = runpy.run_path(f'{D}/musik/{MUSIK}.py')['STUECK']; d.update(neu); F = d['folge']; n = len(F); P = d['pegel']
    fremd = set(neu) - set('titel kuenstler id datei bpm eins folge pegel stimme_db tief mitten_db ausweichen blende vorlauf weich verlauf mitten_verlauf'.split())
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
    if d['mitten_verlauf']: a_, b_ = zip(*sorted(d['mitten_verlauf'])); aus += (lin(np.interp(tt, a_, b_, period=L)) - 1)[:, None] * rund(lambda q: band(q, 500, 4000), aus)          # freie Punkte nur im Sprachband: einzelne Wörter freihalten, Bass und Becken laufen durch, damit nichts pumpt
    print(f"Musik „{d['titel']}“: {n} Takte zu {film:.4f} s, {dehnung:+.2f} % Dauer, Schnitte vor den Filmtakten {neu_}"); return aus, F, tf, d
if MUSIK: mus, FOLGE, tk, STUECK = andere_musik(); X = int(STUECK['blende'] * SR); TIEF, MDB = STUECK['tief'], STUECK['stimme_db']; mduck = rund(lambda q: lp(q, 3), 1 - STUECK['ausweichen'] * ve)[:, None]
else:
    TIEF, MDB, mduck = .6, -22, duck
    mu = s('musik'); FOLGE = [24, 25, 26, 27, 28, 20, 21, 40, 41, 42, 43, 20, 21, 22, 23, 47, 48, 49, 21, 22, 50, 51, 52, 53, 54, 22, 23]; assert len(FOLGE) == TAKTE; X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * TAKT * SR); mus = np.zeros((N, 2))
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
for k in range(len(WA)):          # Vor einer Pause zählt der letzte hörbare Laut: sonst bleibt der Knall danach zu lange weggedrückt
    if (WA[k + 1] if k + 1 < len(WA) else WA[0] + L) - WB[k] > .15: i = np.where(vq[int(WA[k] * SR):int(WB[k] * SR)] > laut * 10 ** -2)[0]; WB[k] = WA[k] + i[-1] / SR if len(i) else WB[k]
for s_, w_, _ in HEBEN: k = next(k for k, w in enumerate(WORTE) if w[1] == im(s_, w_)); WB[k] = min(WB[k], WORTE[k][2])          # diese Wörter für sich messen: sonst zählt bei „Meter“ schon das laute A von „Abstand“ mit
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = E('rakete') + .1; NAHE = E('erlaubnis') + .1; VQ = np.where(WA < NAHE, VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ)
AKTION = [(7.7, 8.05, 8.8), (8.05, 9.2, 8.8), (15.2, 16.7, 7.), (20.5, 21.1, 7.5), (24.9, 25.7, 8.5), (30.7, 31.4, 8.), (34.2, 34.7, 9.), (38., 38.6, 8.8), (44.6, 45.4, 6.), (45.4, 46.6, 8.5), (51.1, 51.36, 7.), (51.36, 51.7, 8.8), (51.7, 52.4, 8.), (56.9, 58.95, 8.5)]          # (von, bis, dB): hier trägt das Geräusch das Bild und darf näher an die Stimme
SOLL = np.where(WA < EIN, 7., np.where(WA < NAHE, 8.5, 11.)); SOLL = np.array([min([s_] + [d for p, q, d in AKTION if p < (a + b) / 2 < q]) for s_, a, b in zip(SOLL, WA, WB)]); GW = np.zeros(len(WA)); VORL = np.where(WA < NAHE, .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, NAHE - .4, NAHE + .2, L - .3, L), (1, 1, 0, 0, 1)); an = np.maximum(an, np.max([.6 * np.interp(tm, (p - .15, p, q, q + .2), (0, 1, 1, 0)) for p, q, _ in AKTION], axis=0))[:, None]          # gewünschter Abstand in dB (500–4000 Hz): im Einstieg 7, im Flug 8,5, in den Augenblicken aus AKTION 6 bis 9 (Zerlegung, Airbag und „Meter“ 8,8, damit gemessen mindestens 8 bleiben), sonst 11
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
NOM = next((f for f in (f'{ZIEL}/mix_feuerwerk_nomusic.flac', f'{D}/mix_feuerwerk_nomusic.flac') if os.path.exists(f)), None)          # mit --musik bleibt die Fassung ohne Musik, wie sie ist
for kind, y in (('music', vo + mus + fxn), *(() if MUSIK else (('nomusic', vo + fxn),))):
    tmp = f'{TMP}/feuerwerk_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{ZIEL}/mix_feuerwerk_{SPUR[kind]}.flac'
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
    fertig = {'music': s(f"{ZIEL}/mix_feuerwerk_{SPUR['music']}.flac"), 'nomusic': s(NOM if MUSIK and NOM else f'{ZIEL}/mix_feuerwerk_nomusic.flac')}; print(sum(not e['zusatz'] and not e['ersatz'] for e in EV), 'Ereignisse aus dem Film,', sum(e['ersatz'] for e in EV), 'Ersatzzeiten,', sum(e['zusatz'] for e in EV), 'Zusatz,', len(GUT), 'gespielt; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N)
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
    json.dump(MESS, open(f'{TMP}/feuerwerk_messung.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'Stimme: härtester Einsatz um {-ZAHM[0]:.1f} dB zurückgenommen, mehr als 1 dB nur in {ZAHM[1] * 100:.1f} % der gesprochenen Zeit')
    # 2. Abstand der Stimme je Satz und je Wort (500–4000 Hz, nur gesprochene Stellen); „Rest“ = Geräusche und Musik zusammen
    fq = (sb(fxn) ** 2).mean(1); rq = (sb(fxn + mus) ** 2).mean(1); b8 = lambda x: (rund(lambda q: band(q, 200, 8000), x) ** 2).mean(1); V8, F8, R8 = b8(vo), b8(fxn), b8(fxn + mus); print('Abstand Stimme zu Geräuschen | zu Geräuschen und Musik je Satz (500–4000 Hz) | Geräusche und Musik über 200–8000 Hz | knappstes Wort')
    for n_ in SATZ:
        w = [k for k, q in enumerate(WORTE) if B(n_) - .05 <= q[1] <= E(n_)]; i = np.concatenate([IX[k] for k in w]); i = i[vq[i] > laut * .01]; q = lambda x, y: 10 * np.log10(x[i].mean() / y[i].mean()); mi = min(w, key=lambda k: VQ[k] / rq[IX[k]].mean()); print(f'  {n_:8s} {q(vq[:N], fq):5.1f} | {q(vq[:N], rq):5.1f} | {q(V8, R8):5.1f} | {WORTE[mi][0]} {10 * np.log10(VQ[mi] / rq[IX[mi]].mean()):.1f}')
    WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]; print('Wörter auf dem Knall (500–4000 Hz, Soll mindestens 8 dB):', ', '.join(f'{w} {d:.1f}' for w, d, t in WL if any(abs(t - im(a, b)) < .001 for a, b, _ in HEBEN))); print('Wörter unter 10 dB nach dem Einstieg:', sum(d < 10 for _, d, t in WL if t >= NAHE), '| unter 6 dB im Einstieg:', sum(d < 6 for _, d, t in WL if t < NAHE))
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
    np.savez(f"{TMP}/feuerwerk_spuren{'_' + MUSIK if MUSIK else ''}.npz", vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), bett=bett.astype(np.float32))
    json.dump([[z[0], z[3], z[2]] for z in sorted(PLAN, key=lambda z: z[0])], open(f'{TMP}/feuerwerk_plan.json', 'w', encoding='utf-8'), ensure_ascii=False)