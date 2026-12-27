# Ton „6 Geheimzeichen an deinem Auto“ (Winternacht an der Tankstelle): nahtlose Schleife in Stereo (28 Takte bei 110 BPM = 61,091 s)
#   python audio_autozeichen.py [-v] [--ereignisse datei.json]   → mix_autozeichen_music.flac (mit Musik) und mix_autozeichen_nomusic.flac (nur Stimme und Geräusche)
#   --liste zeigt nur, welche Bewegung welchen Klang bekommt (wenige Sekunden, mischt nichts)
#   -v druckt Prüfwerte und Ablaufplan und schreibt den Ablaufplan in SOUNDS.md (zwischen die beiden Plan-Marken)
# Vorher, sobald der Film steht: node ereignisse.mjs (Bewegungen der Module → ereignisse.json, Tempo der Kamera → fahrt.json). Fehlt beides, gilt der eigene Plan aus den Wortzeiten (PLANUNG).
# Abgleich: Meldet ein Modul eine Klangart, gelten seine Zeiten, sonst der Plan; was weder Plan noch Wörterliste kennt, bleibt stumm und wird gemeldet. AUS = {…} schaltet einzelne Klänge ab.
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Werkzeuge, Ausweichen und Lautheit wie in ../zeichen/audio_zeichen.py. Quellen: SOUNDS.md.
import sys, os, re, json, glob, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
from scipy.ndimage import minimum_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); TMP = tempfile.gettempdir(); SCH = '-v' in sys.argv; EDAT = sys.argv[sys.argv.index('--ereignisse') + 1] if '--ereignisse' in sys.argv else f'{D}/ereignisse.json'
Q = {os.path.basename(f)[:-8]: f for o in (f'{W}/ohnesteuern', f'{W}/zeichen', D) for f in glob.glob(f'{o}/sfx/*.48k.wav')}          # eigene Aufnahmen gehen vor
AUS = {'tipp'}          # z. B. {'puls', 'folgen'}: diese Klangarten bleiben stumm

# ==== Zeiten ====
_z = open(f'{D}/src/zeit.js', encoding='utf-8').read(); SATZ = json.loads(re.search(r'SATZ = (\{.*?\});', _z, re.S)[1]); WORTE = json.loads(re.search(r'WORTE = (\[\[.*?\]\]);', _z, re.S)[1])
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]; TAKT = 240 / 110; SR = 48000; TAKTE = 28; N = round(TAKTE * TAKT * SR); L = N / SR
def im(satz, s, nr=0): return [a for w, a, b in WORTE if re.sub('[.,?!:]', '', w) == s and B(satz) - .02 <= a <= E(satz) + .02][nr]
def _js(name, datei, a, b):          # {voll: E('dot') + .28, …} bzw. [im(…) + .2, …] aus den JS-Dateien lesen, damit eine Änderung dort auch hier gilt
    t = re.search(rf'{name} = \{a}(.*?)\{b}[;,]', open(f'{D}/src/{datei}', encoding='utf-8').read())[1]; r = lambda x: eval(x, {'__builtins__': {}}, dict(im=im, B=B, E=E, L=L))
    return {k: r(v) for k, v in re.findall(r'(\w+): (.*?)(?=, \w+: |$)', t)} if a == '{' else list(r(f'[{t}]'))
EIS = _js('EIS', 'fahrt.js', '{', '}'); LICHT = _js('LICHT', 'fahrt.js', '{', '}'); FOLGEN = _js('FOLGEN', 'zeit.js', '[', ']')

# ==== Eigener Plan: (Modul, Klangart, Beginn, Ende oder None, Seite −1 … 1, Stärke) ====
W5 = [im('fuenf', 'Fünf') + i * (im('fuenf', 'noch') + .1 - im('fuenf', 'Fünf')) / 4 for i in range(5)]
PLANUNG = [('heck', 'folie', im('siegel', 'Siegel') - .3, im('siegel', 'Geheimcode') + .12, 0, 1), ('heck', 'code_an', im('siegel', 'Geheimcode'), None, 0, 1), ('heck', 'scan', im('code', 'Online-Abmeldung'), im('code', 'Online-Abmeldung') + .75, 0, 1),
           ('heck', 'kratzen', im('code', 'freikratzt'), im('code', 'freikratzt') + 1.3, 0, 1), ('heck', 'erlischt', im('code', 'ungestempelt'), None, 0, 1), *[('heck', 'lichtpunkt', t, None, -.3 + .15 * i, 1) for i, t in enumerate(W5)],
           ('heck', 'zifferblatt', im('balken', 'Stundenzeiger'), im('balken', 'Stundenzeiger') + .95, 0, 1), ('heck', 'rasten', im('balken', 'neun'), None, 0, 1), ('heck', 'neun', im('balken', 'September'), None, 0, 1),
           ('rad', 'schnee', im('ms', 'Schnee'), im('ms', 'Schnee') + 1.2, 0, 1), ('rad', 'ms_aus', im('reicht', 'nicht'), None, 0, 1), ('rad', 'rollt', B('alpine') - .35, im('alpine', 'Berg') - .05, 0, 1), ('rad', 'berg', im('alpine', 'Berg'), None, 0, 1),
           ('rad', 'rollt', E('alpine') + .1, im('dot', 'D-O-T-Nummer') + .1, 0, .9), ('rad', 'ziffer', im('dot', 'Zehn'), None, -.12, 1), ('rad', 'ziffer', im('dot', 'vierundzwanzig'), None, .12, 1),
           ('eis', 'eis', EIS['voll'], EIS['frei'], 0, 1), ('cockpit', 'warnton', im('hufeisen', 'gelbe'), None, 0, 1), ('cockpit', 'luft', E('hufeisen') - .04, E('hufeisen') + .62, 0, .7), ('cockpit', 'zeigerlauf', im('umfrage', 'kannte'), im('umfrage', 'dritte') + .24, 0, 1),
           ('cockpit', 'puls', im('pfeil', 'Pfeil'), None, 0, .8), ('cockpit', 'fragezeichen', im('pfeil', 'verrate'), None, 0, 1), ('cockpit', 'tipp', im('frage', 'Kommentare'), None, 0, 1),
           ('cockpit', 'lichtschwall', LICHT['an'], LICHT['aus'], 0, 1), ('ov', 'folgen', FOLGEN[0] + .06, None, .35, 1)]
MITTIG = {'puls', 'fragezeichen', 'tipp', 'lichtschwall'}          # Zeichen 6 bleibt offen: Diese Klänge liegen immer genau in der Mitte, damit keine Seite herauszuhören ist

# ==== Wörter der Module → Klangart (Umlaute aufgelöst, erste passende Zeile zählt; Module None = alle) ====
WOERTER = [(('tankstelle',), r'punkt|zeichen', 'lichtpunkt'), (('tankstelle',), r'^(?!.*schwill)', 'stumm'), (None, r'kamera|schwenk|gleit|^fahrt|kehrt zurueck|zeiger steht|klingt ab', 'stumm'), (None, r'kruemel|spaen|staub|perle|atem|flocken treib', 'stumm'),
           (('heck',), r'scan|handy|abtast|tastet|strahl|laser|liest', 'scan'), (('heck',), r'kratz|muenz|rubbel', 'kratzen'), (('heck',), r'folie|aufkleber|deckschicht|abzieh|loest|rollt|roll|knister', 'folie'), (('heck',), r'erlisch|erloesch|verblass|entwert|ungestemp|\baus\b|grau', 'erlischt'),
           (('heck',), r'code|pixel|geheim', 'code_an'), (('heck',), r'rast|schnapp|neun uhr', 'rasten'), (('heck',), r'zifferblatt|uhrwerk|zeiger|tick', 'zifferblatt'), (('heck',), r'\b9\b|neun|september', 'neun'), (None, r'lichtpunkt|punkt', 'lichtpunkt'),
           (('rad',), r'roll|dreh', 'rollt'), (('rad',), r'flacker|halb', 'stumm'), (('rad',), r'\baus\b|erlisch|erloesch|verlier|dunkel', 'ms_aus'), (('rad',), r'berg|alpine|schneeflocke', 'berg'), (('rad',), r'zehn|vierund|\b10\b|\b24\b|ziffer|klick', 'ziffer'), (('rad',), r'schnee|pulver|knirsch|riesel', 'schnee'),
           (('eis', 'tankstelle'), r'licht|schwill', 'lichtschwall'), (('eis',), r'.', 'eis'), (None, r'\beis|frost|tau(t|en)', 'eis'), (('cockpit',), r'warn|hufeisen|gong|leuchte an', 'warnton'), (('cockpit',), r'sackt|platt|luft|zisch', 'luft'), (('cockpit',), r'spiegel|scheinwerfer|blend|schwillt|schwall', 'lichtschwall'), (('cockpit',), r'zeiger|nadel|teilstrich|rundinstr|hochlauf', 'zeigerlauf'),
           (('cockpit',), r'frage', 'fragezeichen'), (('cockpit',), r'tipp|kommentar|blase', 'tipp'), (('cockpit',), r'puls|pfeil|dreieck', 'puls'), (None, r'licht|leucht|glimm|glanz|schein|impuls', 'lichtakzent'), (None, r'klick|schalt|relais', 'klick')]
LICHTARTEN = {'code_an', 'erlischt', 'neun', 'ms_aus', 'berg', 'warnton', 'ziffer', 'lichtpunkt'}          # „Licht an“ ohne nähere Angabe bekommt den geplanten Klang, wenn dort (±0,45 s) einer vorgesehen ist
glattwort = lambda s: s.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss').replace('_', ' ')
def lesen():
    if not os.path.exists(EDAT): print('Noch keine ereignisse.json, es gilt der eigene Plan aus den Wortzeiten (später: node autozeichen/ereignisse.mjs)'); return []
    out = []
    for e in json.load(open(EDAT, encoding='utf-8')):
        try: t = float(e['t']); assert np.isfinite(t)
        except Exception: print('übersprungen (keine Zeit):', e); continue
        z = lambda k, v: float(e[k]) if isinstance(e.get(k), (int, float)) and np.isfinite(e[k]) else v
        bis = z('bis', None); bis = (bis + L if bis is not None and bis < t - L / 2 else bis); bis = bis if bis is not None and bis > t + .02 else None; w = glattwort(f"{e.get('art', '')} {e.get('was', '')}").strip(); st = str(e.get('station') or 'heck')
        art = w if w in PEGEL else next((k for s, r, k in WOERTER if (s is None or st in s) and re.search(r, w)), None)
        if art in ('lichtakzent', 'klick'): art = next((p[1] for p in PLANUNG if p[1] in LICHTARTEN and p[0] == st and abs(p[2] - t % L) < .45), art)
        if art == 'stumm': continue          # Wind und Summen liegen als Bett darunter, Kleines bleibt bewusst ohne Klang
        if art is None: print(f"kein Klang für „{e.get('art')}“ (Modul {st}, {t:.2f} s), bleibt stumm"); continue
        out.append(dict(st=st, art=art, t=t, bis=bis, x=float(np.clip(z('x', 0.), -1, 1)), k=float(np.clip(z('staerke', 1.), .1, 1.5)), wort=str(e.get('art', '')), plan=False))
    return out
def abgleich(roh):
    """Meldet ein Modul eine Klangart, ersetzt sie die geplanten Einträge dieser Art; sonst bleibt der Plan"""
    gemeldet = {e['art'] for e in roh}; module = {e['st'] for e in roh}; ev = [dict(e) for e in roh if e['art'] not in AUS]
    for st, art, t, bis, x, k in PLANUNG:
        if art in gemeldet or art in AUS: continue
        if st in module: print(f'nur aus dem Plan (Modul {st} meldet es nicht, bitte im Bild prüfen): {art} bei {t:.2f} s')
        ev.append(dict(st=st, art=art, t=t, bis=bis, x=x, k=k, wort=art, plan=True))
    p = [e for e in ev if e['art'] == 'puls']
    if len(p) == 1:          # das Cockpit meldet nur den Beginn: Der Pfeil leuchtet je Periode einmal auf, der Klang schwillt mit ihm an
        m = re.search(r'\bpu = ([\d.]+)', open(f'{D}/src/cockpit.js', encoding='utf-8').read()) if os.path.exists(f'{D}/src/cockpit.js') else None; pu = float(m[1]) if m else 1.15; ev.remove(p[0]); ev += [dict(p[0], t=p[0]['t'] + (.35 + i) * pu, bis=None) for i in range(4)]
    for e in ev: e['t'], e['bis'] = e['t'] % L, e['bis'] and e['t'] % L + e['bis'] - e['t']; e['x'] = 0. if e['art'] in MITTIG else e['x']
    return sorted(ev, key=lambda e: e['t'])

# ==== Werkzeuge (aus Teil 1) ====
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

# ==== Stimme (fertige Schleife, beginnt genau bei t = 0): Zeiten unverändert, nur Pegel und dieselbe leichte Entzerrung wie in Teil 1 ====
vo = s(f'{D}/voice/stimme.flac').copy(); assert abs(len(vo) - N) < 3, 'stimme.flac hat nicht 28 Takte'; vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo = rund(lambda q: hp(q, 65), vo); vo = vo - .16 * rund(lambda q: band(q, 180, 380), vo) + .13 * rund(lambda q: band(q, 2600, 5200), vo); vo *= .9 / np.abs(vo).max()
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
        x = s(name)[int(max(0, a) * SR):int((a + d) * SR)]; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h or (38 if tief else 60), 2)
        if satt: m = lp(x, 220); g = np.abs(m).max() + 1e-9; x = x + satt * band(np.tanh(3.2 * m / g) * g, 110, 700)
        v = anschlag(x) if auf else 0.
        if v > vor: x = x[int((v - vor) * SR):]; v = vor
        if rueck: x = x[::-1]; v = len(x) / SR - v if auf else 0.
        x = fade(pan(x, float(np.clip(.42 * k.x + p, -.6, .6))), fi, fo)
        if zu is not None: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
        pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 14000), .05).max() + 1e-9); i = int(round((VOR + at - v) * SR)); j = max(0, -i); x = x[j:]; i += j; x = x[:max(0, len(k.b) - i)]; k.b[i:i + len(x)] += x; k.n.append(name)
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

# Vorrat je Geräusch: (Aufnahme, Beginn, Dauer); wechselt reihum, damit sich nichts hörbar wiederholt
V = {'lichtpunkt': [('schalt6', 2.36, .22), ('schalt6', 3.46, .24), ('schalt2', 1.03, .18), ('schalt1', .39, .26), ('schalt1', 1.66, .26)], 'ziffer': [('uhr1', 11.27, .16), ('uhr1', 13.40, .16)], 'zahn': [('uhr3', a - .03, .09) for a in (8.30, 8.46, 8.79, 11.67, 7.03, 7.40)]}
IDX = {}
def nimm(k): IDX[k] = IDX.get(k, -1) + 1; return V[k][IDX[k] % len(V[k])]
glocke_ = lambda n: [(u * n, max(.0, 16 * u * u * (1 - u) ** 2) ** .45) for u in np.linspace(0, 1, 25)]          # Tempo einer weichen Bewegung: in der Mitte am schnellsten, dort am lautesten

# ==== Klangarten ====
PEGEL = dict(folie=-4., code_an=-9., scan=-17., kratzen=-12.5, erlischt=-15., lichtpunkt=-18., zifferblatt=-20., rasten=-11., neun=-21., schnee=-13., rollt=-17., ms_aus=-12., berg=-15., ziffer=-13., eis=-7.5, warnton=-16., zeigerlauf=-22., puls=-20., fragezeichen=-18., tipp=-18., lichtschwall=-10., luft=-19., folgen=-22., lichtakzent=-22., klick=-20.)
NAME = dict(folie='Deckschicht löst sich: Folie knistert, das letzte Stück reißt los', code_an='Geheimcode leuchtet auf: weicher Lichtschlag', scan='Handy tastet den Code ab, kurzer Lesepiep', kratzen='Münze kratzt den Code frei', erlischt='Wappen erlischt (ungestempelt)', lichtpunkt='Lichtklick, Punkt am Auto', zifferblatt='Zifferblatt legt sich darüber: feines Uhrwerk', rasten='Balken rastet auf neun Uhr ein',
            neun='Die 9 leuchtet auf', schnee='Pulverschnee fällt auf den Reifen, knirscht', rollt='Reifen rollt langsam im Schnee', ms_aus='M+S verliert sein Licht', berg='Berg mit Schneeflocke: warme Klangschale', ziffer='Zahl klickt ein', eis='Eisblumen wachsen über das Bild und tauen auf', warnton='Warnton des Autos, einmal', zeigerlauf='Zeiger läuft hoch: feine Rasten', puls='Pfeil pulsiert (immer genau in der Mitte)', fragezeichen='Fragezeichen: Glasklingen', tipp='Tipp-Klick „Kommentare“',
            lichtschwall='Scheinwerfer im Spiegel schwellen an, klingt über die Naht aus', folgen='Blase „Folgen“ erscheint (sehr leise)', luft='Reifen im Schnitt sackt zusammen: Luft entweicht leise', lichtakzent='Licht geht an', klick='Klick')
STAERKE = lambda k: float(np.clip(6 * np.log10(max(k, .1)), -4, 1.))
def dichte(EV):
    """Weniger ist mehr: höchstens so viele gleiche Klänge, wie man einzeln wahrnimmt; Wiederholungen werden leiser"""
    MIN = dict(lichtpunkt=.12, lichtakzent=.6, klick=.25, puls=.85, ziffer=.2, rollt=.6, schnee=1., tipp=.12); HOECHSTENS = dict(eis=1, lichtschwall=1, luft=1, folie=2, puls=4, lichtpunkt=6, tipp=3, warnton=1, code_an=1, ziffer=3); LEISER = dict(puls=1.5, lichtakzent=1., klick=1., rollt=1.); gut = []
    for e in EV:
        g = [q for q in gut if q['art'] == e['art']]
        if e['art'] in ('klick', 'lichtakzent') and any(abs(q['t'] - e['t']) < .3 for q in EV if q['art'] not in ('klick', 'lichtakzent')): continue          # das kräftigere Geräusch gehört schon zu dieser Bewegung
        if len(g) >= HOECHSTENS.get(e['art'], 99) or g and e['t'] - g[-1]['t'] < MIN.get(e['art'], 0): SCH and print(f"weggelassen (zu dicht): {e['t']:.2f} {e['wort']}"); continue
        e['nr'] = len(g); e['letzter'] = not any(q['art'] == e['art'] and q['t'] > e['t'] for q in EV); e['db'] = PEGEL[e['art']] + STAERKE(e['k']) - LEISER.get(e['art'], 0) * min(4, len(g)); gut.append(e)
    return gut
def spiel(e):
    t, bis, x, art, db, nr = (e[q] for q in ('t', 'bis', 'x', 'art', 'db', 'nr')); d = bis - t if bis else None; S = lambda sitz=None, tief=4., pl=0., nach=6.: Klang(t, db + pl, NAME[art] + (f' („{e["wort"]}“)' if not e['plan'] and art in ('lichtakzent', 'klick') else ''), x, sitz, tief, nach)
    if art == 'folie':          # beginnt mit einzelnem Knistern wie unter dem Fingernagel, wird dichter und reißt am Ende der Bewegung los
        n = min(max(d or 2.2, .5), 3.2); h0 = min(.95, .8 * n)
        with S(0., 3., nach=n + 2) as k:
            k.lage('folie7', 0., -1., .06, .62, .002, .1, 1., auf=True, h=130, f=14000, satt=.4, zu=[(0, 1.), (.32, .9), (.44, .45), (.62, .4)]); k.lage('folie7', .92, -4., .98, .34, .002, .1, 1., auf=True, h=130, f=14000, satt=.4); k.lage(lang('folie3', .55, 3.4, n + .08), .02, -3., 0., n + .08, .01, .06, 1., h=250, zu=[(0, .6), (.35 * n, .7), (.85 * n, 1.), (n + .08, .2)])
            k.lage(lang('folie4', .05, 2.8, n + .1), 0., -9., 0., n + .1, .02, .08, 1., h=1400, f=13000, zu=[(0, .35), (.5 * n, .55), (.92 * n, 1.), (n + .1, 0)], p=.1); k.lage('folie8', n - h0, -3., 1.04 - h0, h0, .12, .03, 1., h=90, f=10000, satt=.5); k.lage('folie2', n, 0., .80, .32, .002, .2, 1., auf=True, h=110, satt=.4)
    elif art == 'code_an':          # Lichtschlag, dahinter ein angeriebenes Glas (D), das in die Pause steht
        with S(0., 4.) as k: k.lage('licht1', 0., 0., 3.40, 1.7, .002, 1.1, 1.06, h=70, auf=True, satt=.5); k.lage('glas3', -.10, -6., .95, 1.5, .22, 1.0, 1.307, h=300, zu=[(0, .3), (.35, 1.), (1.15, .25)]); k.lage('glas1', .02, -7., 1.19, 1.1, .002, .8, 1.146, h=600, f=9000, auf=True); k.lage('glas1', .14, -10., 2.37, 1., .002, .8, 1.530, h=700, f=9000, auf=True, p=.2)
    elif art == 'scan':          # Lichtstrahl als Hauch Luft, am Ende liest das Handy den Code
        n = min(max(d or .75, .35), 1.6)
        with S(None, 1., nach=n + 2) as k: k.lage(lang('fahrt3', 40., 6., n + .2), -.05, -5., 0., n + .2, .1, .15, 1., h=1300, f=8000, zu=glocke_(n + .2)); k.lage('scan2', n, 0., 1.93, .34, .002, .2, 1.056, auf=True, h=500, f=9000)
    elif art == 'kratzen':
        n = min(max(d or 1.3, .5), 2.6); a, m = (.12, 1.28) if n < 1.7 else (2.95, 1.44)
        with S(0., 2., nach=n + 2) as k: k.lage(lang('kratz1', a, m, n, .03), 0., 0., 0., n, .002, .05, .92, auf=True, h=160, f=11000, satt=.3); k.lage(lang('kratz2', .04, .98, n, .05), .01, -6., 0., n, .01, .08, .95, h=140, f=6000); k.lage('muenzhand1', 0., -13., .06, .2, .002, .1, 1.1, h=1500, f=9000, auf=True)
    elif art in ('erlischt', 'ms_aus'):          # Relais, dahinter fällt ein Lichtschlag dumpf in sich zusammen
        g = art == 'ms_aus'
        with S(0., 4.) as k: k.lage('schalt5', 0., -1., (.20, 5.70)[g], .18, .001, .1, (.92, .80)[g], auf=True, h=150, f=(6000, 5000)[g]); k.lage('spotaus', .005, 0., (9.33, 4.60)[g], .95, .003, .5, (.95, .84)[g], auf=True, h=60, f=(1500, 1300)[g], satt=.6, zu=[(0, 1.), (.16, .8), (.4, .3), (1.1, 0)]); k.lage('schalt4', .0, -8., .05, .8, .002, .6, .85, auf=True, h=150, f=3500)
    elif art == 'lichtpunkt':          # wie in Teil 1: Lichtklick mit Glasglanz, in g-Moll-Pentatonik aufsteigend (D F G B D)
        v = nimm('lichtpunkt')
        with S(0., 0., pl=1.5 * e['letzter']) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .12, 1. + .06 * min(nr, 4), auf=True, h=250, f=9000); k.lage('glas1', 0., -7., 1.19, .8, .004, .45, (1.146, 1.363, 1.530, 1.819, 2.292)[nr % 5], h=700, f=7000, auf=True)
    elif art == 'zifferblatt':
        n = min(max(d or .95, .5), 1.4)
        with S(0., 1., nach=n + 2) as k: k.lage('uhr3', 0., 0., 7.94, n, .002, .08, 1., auf=True, h=300, f=9000, zu=[(0, 1.), (.6 * n, .7), (n, .4)]); k.lage('licht1', 0., -4., 9.72, .9, .02, .7, 1.25, h=160, f=3500, auf=True)
    elif art == 'rasten':          # der Balken rastet als Stundenzeiger ein: metallischer Zahn, Körper, kleiner Nachklang
        with S(0., 4.) as k: k.lage('rast1', 0., -2., 4.50, .20, .001, .12, .86, auf=True, h=200, f=9000); k.lage('uhr1', 0., 0., 1.64, .24, .001, .14, .85, auf=True, h=120, satt=.4); k.lage('schlag2', 0., -4., 7.80, .22, .001, .13, 1.35, auf=True, satt=.5); k.lage('glas1', .01, -12., 1.19, 1., .003, .7, .765, h=400, f=6000, auf=True)
    elif art == 'neun':
        with S(None, 1.) as k: k.lage('glas1', 0., 0., 1.19, 1., .003, .7, 1.530, h=500, f=8000, auf=True); k.lage('licht1', -.02, -3., 6.42, 1., .03, .7, 1.2, h=150, f=3000, auf=True)
    elif art == 'schnee':          # weicher Schwall Pulverschnee, danach rieselt es, darunter ein Knirschen
        n = min(max(d or 1.2, .7), 2.2)
        with S(None, 3., nach=n + 3) as k: k.lage('schnee2', -.12, -2., .02, .75, .05, .35, 1., h=250, f=12000); k.lage('schnee3', .02, 0., 2.40, n + .5, .03, .6, 1., auf=True, h=180, f=11000); k.lage('knirsch1', .04, -3., 1.18, .42, .01, .15, .9, h=120, f=8000, auf=True, satt=.3); k.lage('knirsch1', .34, -8., 1.55, .30, .02, .12, .95, h=150, f=7000, auf=True, p=.12)
    elif art == 'rollt':          # Lautstärke folgt dem weichen Anfahren und Stehenbleiben
        n = min(max(d or 1.5, .6), 5.)
        with S(None, 4., nach=n + 2) as k: k.lage(lang('rollt3', 11. + 9 * (nr % 3), 7., n + .3), -.05, 0., 0., n + .3, .05, .1, .85, h=90, f=9000, satt=.4, zu=glocke_(n + .3)); k.lage(lang('rollt2', 8. + 6 * (nr % 3), 5., n + .3), -.05, -5., 0., n + .3, .05, .1, .9, h=120, f=6000, zu=glocke_(n + .3))
    elif art == 'berg':          # der einzige warme Ton des Films vor der Naht: Klangschale auf G, Glas darüber
        with S(None, 2.) as k: k.lage('schale1', 0., 0., 0., 2.6, .004, 1.6, .903, h=90, f=4000, auf=True, zu=[(0, 1.), (.7, .55), (1.6, .2), (2.9, 0)]); k.lage('glas1', .02, -5., 1.19, 1.2, .003, .9, 1.146, h=500, f=8000, auf=True); k.lage('glas1', .16, -8., 2.37, 1.1, .003, .9, 1.530, h=600, f=8000, auf=True, p=.2); k.lage('licht1', -.02, -4., 6.42, 1.2, .03, 1., 1.12, h=120, f=2500, auf=True)
    elif art == 'ziffer':
        v = nimm('ziffer')
        with S(0., 3.) as k: k.lage(v[0], 0., 0., v[1], v[2], .001, .09, (.95, 1.07)[nr % 2], auf=True, h=150, f=9000, satt=.3); k.lage('taste1', 0., -3., (.06, 3.03)[nr % 2], .24, .001, .12, (.95, 1.05)[nr % 2], auf=True, h=100, satt=.4); k.lage('glas1', .0, -11., 1.19, .8, .004, .5, (1.146, 1.530)[nr % 2], h=700, f=7000, auf=True)
    elif art == 'eis':          # wächst knisternd zu, solange es das Bild deckt, und taut dann von der Mitte her auf
        if nr: return
        g = [q for q in EV if q['art'] == 'eis']; a, z = min(q['t'] for q in g), max(q['bis'] or 0 for q in g); db = PEGEL['eis'] + STAERKE(max(q['k'] for q in g)); voll = EIS['voll']; z = max(z, EIS['frei']); n = z - voll; v0 = min(max(voll - a, .5), .9)
        with Klang(voll, db, NAME[art], x, 0., 2., n + 4) as k:
            k.lage('eis4', -v0, -5., 1.25 - v0 - .05, v0 + .35, .12, .25, 1., h=500, f=12000, zu=[(0, .15), (v0, 1.), (v0 + .35, .4)]); k.lage('eis1', 0., 0., 4.12, 1.75, .002, .6, .95, auf=True, h=180, f=13000, satt=.3); k.lage('eis2', .22, -4., .82, .95, .005, .1, .95, h=200, f=12000); k.lage('eis2', .22 + .55 * n, -9., 2.10, 1.2, .01, .3, 1.05, h=250, f=11000, p=.15)
            k.lage('tau1', .35, -9., 6.75, n + 1.4, .3, .9, 1., h=350, f=9000, p=-.1); k.lage('tau2', .2, -13., 20., n + 1.5, .3, 1., 1., h=300, f=7000)
    elif art == 'warnton':          # ein einzelner weicher Gong, auf D gestimmt
        with S(0., 0.) as k: k.lage('warn1', 0., 0., .12, .80, .003, .35, 1.334, auf=True, h=250, f=6000)
    elif art == 'zeigerlauf':          # Zähne im Tempo des Zeigers: erst dichter, dann wieder weiter, am Ende ein kleiner Anschlag
        n = min(max(d or 1.4, .5), 2.5); u = np.linspace(0, 1, 400); w = u ** 3 * (u * (6 * u - 15) + 10); m = int(np.clip(round(9 * n), 7, 16))
        with S(None, 0., nach=n + 1) as k:
            for j, q in enumerate(np.interp((np.arange(m) + .5) / m, w, u) * n): v = nimm('zahn'); k.lage(v[0], q, -2. - 2. * (j % 2), v[1], v[2], .001, .04, 1.05 + .02 * j, auf=True, h=500, f=9000)
            k.lage('uhr1', n, 0., 11.27, .16, .001, .1, 1.15, auf=True, h=250, f=7000)
    elif art == 'puls':          # weicher Zweiklang D und G, sehr leise; genau mittig und bei jedem Puls gleich
        with S(None, 2.) as k: k.lage('puls1', 0., 0., 2.91, 1.1, .03, .8, 1.012, h=120, f=2500, auf=True, vor=.03); k.lage('licht1', -.02, -7., 6.42, .8, .04, .6, 1.12, h=120, f=1800, auf=True)
    elif art == 'fragezeichen':
        with S(0., 0.) as k: k.lage('glas1', 0., 0., 1.19, 1.15, .001, .9, 1.146, auf=True, h=500, f=9000); k.lage('glas2', 0., -5., .01, 1.5, .002, 1.2, 1.163, auf=True, h=400, f=8000, p=-.12); k.lage('glas1', .17, -4., 2.37, 1.1, .001, .85, 1.53, auf=True, h=600, f=10000, p=.12)
    elif art == 'tipp':
        with S(0., 0.) as k: k.lage('clicks', 0., 0., (0., .57)[nr % 2], .055, .001, .02, .9 + .05 * (nr % 3), auf=True, h=200, f=8000)
    elif art == 'lichtschwall':          # schwillt bis zum Umschalten an (Klangschale und Lichtschlag rückwärts, Luft), klingt vorwärts aus und trägt über die Naht in den Anfang
        t, um, aus = (LICHT['an'], LICHT['um'] - LICHT['an'], LICHT['aus'] - LICHT['um']) if abs(t - LICHT['an']) < .9 else (t, .6 * (d or 1.8), .4 * (d or 1.8))
        with Klang(t + um, db, NAME[art], 0., None, 4., 6.) as k:
            k.lage('schale1', .0, -2., 0., um + .15, .25, .02, .903, h=100, f=4500, rueck=True, auf=True, zu=[(0, 0.), (.5 * um, .35), (um, 1.), (um + .3, 1.)]); k.lage('licht1', 0., -4., 3.40, um + .1, .3, .01, .95, h=70, f=3500, rueck=True, auf=True, satt=.4); k.lage(lang('fahrt3', 50., 6., um + aus + .5), -um, -3., 0., um + aus + .5, .2, .3, 1., h=600, f=9000, zu=[(0, 0.), (.5 * um, .25), (um, 1.), (um + .5 * aus, .45), (um + aus + .5, 0)])
            k.lage('schale1', 0., -1., 0., 2.2, .004, 1.2, .903, h=90, f=4000, auf=True, zu=[(0, 1.), (.5, .6), (1.1, .2), (1.6, .08), (2.4, 0)]); k.lage('glas3', -.35, -7., .95, 1.7, .45, .9, .872, h=300, zu=[(0, .2), (.45, 1.), (1.2, .4), (1.9, 0)])
    elif art == 'luft':          # kurzes, weiches Entweichen, kein Zischen der Bremse wie in Teil 1
        n = min(max(d or .66, .4), 1.2)
        with S(None, 0., nach=n + 2) as k: k.lage(lang('luft2', 3.3, .9, n + .15, .1), 0., 0., 0., n + .15, .05, .2, .85, h=500, f=6500, zu=[(0, .4), (.25 * n, 1.), (n, .25), (n + .15, 0)])
    elif art == 'folgen':
        with S(None, 0.) as k: k.lage('pop', 0., 0., 0., .075, .001, .01, 1.2, auf=True)
    elif art == 'lichtakzent':
        with S(None, 2.) as k: k.lage('licht1', -.02, 0., 6.42, 1.3, .03, 1.0, 1.12, h=140, f=3500, auf=True); k.lage('fahrt3', -.22, -6., 30., .6, .18, .35, 1., h=1800, f=9000)
    else:
        v = nimm('lichtpunkt')
        with S(0., 0.) as k: k.lage(v[0], 0., 0., v[1], v[2], .002, .1, .95, auf=True, h=200, f=8000)
EV = abgleich(lesen()); GUT = dichte(EV)
if '--liste' in sys.argv:          # nur zeigen, welche Bewegung welchen Klang bekommt, ohne zu mischen
    for e in GUT: print(f"{e['t']:6.2f} s  {e['bis'] and round(e['bis'], 2) or '':>6}  {e['st']:10s} {e['art']:13s} {e['db']:+6.1f} dB  {'(Plan)' if e['plan'] else '„' + e['wort'] + '“'}")
    sys.exit()
for e in GUT:
    try: spiel(e)
    except Exception as f: print(f"ACHTUNG: {e['t']:.2f} {e['art']} ließ sich nicht vertonen: {f!r}")

# ==== Größere Kamerawege: ein Hauch Wind, Lage und Stärke aus fahrt.json (node ereignisse.mjs), sonst aus den Satzlücken ====
try:
    _f = json.load(open(f'{D}/fahrt.json', encoding='utf-8')); v = np.array(_f['v'], float); assert np.isfinite(v).all() and v.max() < 25; q = np.convolve(np.r_[v[-15:], v, v[:15]], np.hanning(31) / 15, 'valid')[:len(v)]; WEGE = []
    while len(WEGE) < 7:
        i = int(np.argmax(q)); t = i * _f['dt']
        if q[i] < 1.1: break
        g = q > .4 * q[i]; l = r = i
        while l > 0 and g[l - 1]: l -= 1
        while r < len(g) - 1 and g[r + 1]: r += 1
        WEGE.append((t, (r - l) * _f['dt'], float(q[i]))); q[max(0, i - 110):i + 110] = 0
except Exception: print('fahrt.json fehlt oder ist unvollständig, der Wind der Kamerawege richtet sich nach den Satzlücken'); WEGE = [((E(a) + B(b)) / 2, n, v) for a, b, n, v in (('code', 'fuenf', 1.4, 3.), ('fuenf', 'balken', 1.2, 3.), ('balken', 'ms', 1.2, 2.5))]
for i, (t, n, v) in enumerate(sorted(WEGE)):
    if 'wind' in AUS or EIS['voll'] - .8 < t < EIS['frei'] + .3 or abs(t - LICHT['um']) < 1.2: continue          # dort spielen schon Eis und Lichtschwall
    n = float(np.clip(n + .5, .9, 2.4)); q = lang('wind2', 20. + 9 * i, 6., n)
    with Klang(t, -23. + float(np.clip(10 * np.log10(v / 2.5), -3, 4)), f'Kamera gleitet: Hauch Wind ({v:.1f} m/s)', 0., None, 3., n + 2) as k: k.lage(q, -n / 2, 0., 0., n, .05, .05, 1., h=200, f=5000, zu=glocke_(n)); k.lage('whoosh', -.30, -5., 0., .85, .05, .3, .85, h=60, satt=.4)
# ein Hauch Raum um alle Geräusche (Faltung im Ring, bleibt damit nahtlos): kurz und dumpf, Schnee schluckt die Höhen
R = np.random.default_rng(7); n = int(.5 * SR); h = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR / .085)[:, None]; h[:int(.014 * SR)] = 0; h = band(h, 160, 2600); h /= np.sqrt((h ** 2).sum(0)); fx = fx + 10 ** (-20 / 20) * np.fft.irfft(np.fft.rfft(fx, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)

# ==== Bett: leiser Wind, Summen der Leuchtstoffröhren und der Zapfsäule, durchgehend über die Naht; im Auto dumpf und leiser ====
def schleife(name, a, d, X=1.5):
    j = int(X * SR); q = s(lang(name, a, d, L + X + .1, 1.)); y = q[j:j + N].copy(); w = np.linspace(0, np.pi / 2, j)[:, None]; y[-j:] = y[-j:] * np.cos(w) + q[:j] * np.sin(w); return y          # das Ende läuft in den Vorlauf des Anfangs über
tt = np.arange(N) / SR; PB = lambda x, d: x * VREF * lin(d) / np.sqrt((band(x, 200, 14000) ** 2).mean()); PV = lambda x, d: x * VREF * lin(d) / np.sqrt((x ** 2).mean())
totale = (ss(E('code'), B('fuenf') + .3, tt) * (1 - ss(E('fuenf') - .1, B('balken') + .2, tt)))[:, None]; boe = (1 + .28 * np.sin(2 * np.pi * (3 * tt / L + .12)) + .16 * np.sin(2 * np.pi * (7 * tt / L + .55)))[:, None]          # Röhren sind in der Totale der Tankstelle am nächsten; der Wind atmet in ganzen Wellen je Umlauf
WIND = PB(rund(lambda q: lp(hp(q, 130), 7000), schleife('wind1', 6., 90.)), -31.) * boe; NEON = PB(rund(lambda q: lp(hp(q, 90), 5000), schleife('neon1', 1., 46.)), -39.) * lin(5 * totale); PUMPE = PV(rund(lambda q: lp(hp(q, 70), 1200), schleife('pumpe1', 1., 23.)), -34.) * lin(3 * totale)
drin = (ss(EIS['um'] - .05, EIS['frei'] + .2, tt) * (1 - ss(LICHT['um'] - .15, LICHT['aus'], tt)))[:, None]; b0 = WIND + NEON + PUMPE; bett = b0 * (1 - drin) + rund(lambda q: lp(q, 420), b0) * .75 * drin
ve = rund(lambda q: lp(np.abs(q).mean(1), 4), vo); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = rund(lambda q: lp(q, 3), 1 - .42 * ve)[:, None]; bett = bett * duck          # Bett und Musik weichen der Stimme sanft um bis zu 5 dB

# ==== Musik „Displaced“, taktgenau aus der Aufnahme gesetzt (Takte ab 0) ====
# 24–37 mit Bassschlag ab der ersten Sekunde · Atempause 39 genau ab „nicht“ (30,55 s, M+S verliert sein Licht) · 40–47 wieder mit Schlag ab dem Berg, 44 = Eis (41,45 s) · 39 und 20–23 ohne Schlag ab „Bleibt noch der kleine Pfeil“ (50,18 s) · 23 → 24 läuft im Original genauso weiter: Der Schlag setzt an der Naht mit dem ersten Bild ein
mu = s('musik'); FOLGE = [*range(24, 38), 39, *range(40, 48), 39, 20, 21, 22, 23]; assert len(FOLGE) == TAKTE; X = int(.045 * SR); ko = np.linspace(0, np.pi / 2, X)[:, None]; tk = lambda i: round(i * TAKT * SR); mus = np.zeros((N, 2))
for i, m in enumerate(FOLGE):
    a, b = tk(i), tk(i + 1) if i < TAKTE - 1 else N; mus[a:b] = mu[tk(m):tk(m) + b - a]; nx = FOLGE[(i + 1) % TAKTE]
    if nx != m + 1: mus[b - X:b] = mus[b - X:b] * np.cos(ko) + mu[tk(nx) - X:tk(nx)] * np.sin(ko)          # Schnitt genau auf der Eins, 45 ms davor überblendet

# ==== Mischung auf dem Ring ====
SP = (500, 4000); fx = np.tanh(fx / .62) * .62          # sanft gesättigt, damit einzelne Spitzen den Begrenzer nicht auf die Stimme drücken
# Ausweichen: Im Sprachband weichen die Geräusche der Stimme Wort für Wort so weit aus, dass der Abstand stimmt, und kommen in jeder Pause sofort zurück; Tiefe und Glanz weichen weniger, im Einstieg am wenigsten
u, o = rund(lambda q: lp(q, 440), fx), rund(lambda q: hp(q, 4600), fx); m = fx - u - o; sb = lambda x: rund(lambda q: band(q, *SP), x); SU, SM, SO, SBT = sb(u), sb(m), sb(o), sb(bett); vq = glatt(np.concatenate([sb(vo)] * 2)[:, 0] ** 2, .03); laut = np.percentile(vq[:N:480], 90)
WA = [w[1] for w in WORTE]; WB = []
for w, n in zip(WORTE, WA[1:] + [WA[0] + L]): i = np.r_[-1, np.where(vq[int(w[2] * SR):int(n * SR)] > laut * 10 ** -2)[0]]; j = np.where(np.diff(np.r_[i, 10 ** 9]) > .07 * SR)[0][0]; WB.append(w[2] + max(0, i[j]) / SR)          # wirkliches Wortende: bis 70 ms Ruhe herrscht
WA, WB = np.array(WA), np.array(WB); c, h = (WA + WB) / 2, np.maximum(.1, (WB - WA) / 2); WA, WB = c - h, c + h; IX = [np.arange(int(a * SR), int(b * SR)) % N for a, b in zip(WA, WB)]; VQ = np.array([vq[i].mean() for i in IX]); EIN = E('siegel') + .1; VQ = np.where(WA < EIN, VQ ** .35 * ((np.roll(VQ, 1) + VQ + np.roll(VQ, -1)) / 3) ** .65, VQ)
SOLL = np.where(WA < EIN, 7., 11.); GW = np.zeros(len(WA)); VORL = np.where(WA < EIN, .02, .045); tm = np.arange(0, N, 48) / SR; an = np.interp(tm, (0, E('siegel'), E('siegel') + .4, L - .3, L), (1, 1, 0, 0, 1))[:, None]          # gewünschter Abstand in dB (500–4000 Hz): im Einstieg 7, sonst 11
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
    tmp = f'{TMP}/autozeichen_{os.getpid()}_{kind}.wav'; y = np.concatenate([y[-VL:], y, y[:VL]]); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); ziel = f'{D}/mix_autozeichen_{kind}.flac'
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
    fertig = {k: s(f'{D}/mix_autozeichen_{k}.flac') for k in ('music', 'nomusic')}; print(sum(not e['plan'] for e in EV), 'Ereignisse aus dem Bild,', sum(e['plan'] for e in EV), 'aus dem Plan,', len(GUT), 'gespielt; Länge', {k: len(v) for k, v in fertig.items()}, 'Soll', N)
    # 1. Sitz der Schläge: steilster Anstieg der Geräuschspur im Umkreis von 90 ms, dazu die Laufzeit der Mischkette
    q = lp(vo + fxn, 6000).mean(1); c = lp(fertig['nomusic'], 6000).mean(1); i = np.arange(int(18 * SR), int(20 * SR)); vers = max(range(-480, 481, 4), key=lambda k: float(q[i] @ c[i + k])); print('Mischkette verschiebt um', round(vers / SR * 1000, 2), 'ms')
    e = np.log(rms(T3(hp(fx, 90)), .004)[N - SR:2 * N + SR] + 1e-4); FEHL = []; print('Sitz der Schläge (ms neben dem Bild, Sprung in dB je 10 ms):')
    for t, w in sorted(SITZ, key=lambda q: q[0]): k = np.arange(int((t - .09) * SR), int((t + .09) * SR), 12) + SR; st = e[k + 240] - e[k - 240]; gut = np.where(st > max(.5 * st.max(), .2))[0]; j = gut[np.argmin(np.abs(k[gut] - SR - t * SR))] if len(gut) else int(np.argmax(st)); FEHL.append((k[j] / SR - 1 - t) * 1000 + vers / SR * 1000); print(f'  {KL(t):>6} s  {FEHL[-1]:+5.0f} ms  {st[j] * 8.69:4.1f} dB  {w}')
    if FEHL: print('  größte Abweichung', round(max(map(abs, FEHL))), 'ms')
    # 2. Sprachverständlichkeit je Wort (500–4000 Hz)
    fq = (sb(fxn) ** 2).mean(1); WL = [(f'{w[0]} {KL(w[1])}', 10 * np.log10(v / fq[i].mean()), w[1]) for w, v, i in zip(WORTE, VQ, IX)]
    i = np.concatenate([IX[k] for k in np.where(WA < EIN)[0]]); i = i[vq[i] > laut * .01]; print('Einstieg: Geräusche', round(float(10 * np.log10(vq[i].mean() / fq[i].mean())), 1), 'dB unter der Stimme (500–4000 Hz, nur gesprochene Stellen)'); print('Abstand Stimme zu Geräuschen je Wort (dB), Einstieg:', ', '.join(f'{w} {d:.0f}' for w, d, t in WL if t < EIN), '\n  sonst knappste:', ', '.join(f'{w} {d:.1f}' for w, d, t in sorted((q for q in WL if q[2] >= EIN), key=lambda q: q[1])[:12]), '| unter 10 dB:', sum(d < 10 for _, d, t in WL if t >= EIN), '| unter 6 dB im Einstieg:', sum(d < 6 for _, d, t in WL if t < EIN))
    # 3. Verlauf
    top = []; b2 = breit.copy()
    for _ in range(9): j = int(np.argmax(b2)); top.append((j / 100, dB(breit[j]))); b2[max(0, j - 40):j + 40] = 0
    print('Lauteste Stellen der Geräusche (dB gegen das laute Zehntel der Stimme):', ', '.join(f'{KL(t)} s {v:+.1f}' for t, v in top)); print('Geräusche je Sekunde (lautestes 50-ms-Stück):', ' '.join(f'{j}:{dB(breit[j * 100:(j + 1) * 100].max()):.0f}' for j in range(int(L)))); print('Stärkste Ausweichbewegung im Sprachband:', round(float(g.min()), 1), 'dB; Bett allein (Median, 200–8000 Hz):', round(float(np.median(dB(rms(band(bett, 200, 8000), .05)[::480] / VREF))), 1), 'dB')
    q = np.where(breit > lin(-14))[0]; print('Erstes deutliches Geräusch (über −14 dB) bei', KL(q[0] / 100), 's' + ('' if q[0] < 60 else ' → ACHTUNG: Der Einstieg braucht früher ein Geräusch, bitte die gemeldete Zeit der Folie prüfen'))
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB'); v = lambda x: rms(band(x, 200, 8000), .05)[::480]; q = dB(v(fertig['music']) / v(vo + mus + fxn)); on = a > ref * .3; print(f'Mischkette senkt laute Stellen höchstens um {np.percentile(q[on], 50) - q[on].min():.1f} dB ab, bei {KL(np.where(on)[0][np.argmin(q[on])] / 100)} s')
    print('Musik an den Schnitten (Glanz über 5 kHz um den Schnitt gegen sonst, dB):', ' '.join(f'{m}>{FOLGE[(i + 1) % TAKTE]}: {dB(y_[max(0, k - 480):k + 480].max() / np.percentile(y_, 99)):.0f}' for y_ in (rms(hp(T3(mus), 5000), .002),) for i, m in enumerate(FOLGE) if FOLGE[(i + 1) % TAKTE] != m + 1 for k in (N + tk(i + 1) - X // 2,)))
    # 4. Naht: Sprung zwischen letztem und erstem Wert gegen die üblichen Schritte, Glanz an der Naht, Pegel der letzten und ersten halben Sekunde je Spur
    for k, x in fertig.items(): st = np.abs(np.diff(np.concatenate([x[-4800:], x[:4800]]), axis=0)).max(1); y = rms(hp(np.concatenate([x[-9600:], x[:9600]]), 9000), .002); print(f'Naht {k}: Sprung {st[4799]:.5f}, üblich im Umkreis von 0,1 s Mittel {st.mean():.5f}, Höchstwert {st.max():.5f}; Glanz über 9 kHz an der Naht {dB(y[9500:9700].max()):.1f} dB, sonst höchstens {dB(np.r_[y[480:9400], y[9800:-480]].max()):.1f} dB')
    P = lambda x: ' '.join(f'{dB(np.sqrt((x[i:i + 4800] ** 2).mean()) / VREF):.0f}' for i in range(0, 24000, 4800))
    for n, x in (('Stimme', vo), ('Musik', mus), ('Geräusche', fxn), ('Bett', bett), ('fertig', fertig['music'])): print(f'  {n:10s} letzte 0,5 s: {P(x[-24000:])}  |  erste 0,5 s: {P(x[:24000])}  (dB je 0,1 s)')
    zeilen = [f'| {KL(z[0])} | {z[3]} | {z[1]} | {z[2]:+.1f} |' for z in sorted(PLAN, key=lambda z: z[0]) if z[3]]; print('\n'.join(zeilen)); f = f'{D}/SOUNDS.md'
    if os.path.exists(f): q = open(f, encoding='utf-8').read(); m = re.search(r'(<!-- Plan Anfang -->\n).*?(<!-- Plan Ende -->)', q, re.S); m and open(f, 'w', encoding='utf-8', newline='\n').write(q[:m.end(1)] + '| Zeit (s) | Bild | Dateien | Pegel (dB) |\n|---|---|---|---|\n' + '\n'.join(zeilen) + '\n' + q[m.start(2):])
    np.savez(f'{TMP}/autozeichen_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32), roh=fx.astype(np.float32), bett=bett.astype(np.float32))
