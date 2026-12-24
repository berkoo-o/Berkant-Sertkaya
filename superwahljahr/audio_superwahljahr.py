# Ton „Superwahljahr 2027: Wohnst du in einem dieser fünf Länder?“ als nahtlose Schleife in Stereo (36 Takte bei 110 BPM = plan.L = 78,54 s):
#   python3 audio_superwahljahr.py [-v]       → mix_superwahljahr_music.flac (mit Musik) und mix_superwahljahr_nomusic.flac (nur Stimme und Geräusche); -v druckt Prüfwerte und Ablaufplan
# Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter. Zeiten kommen aus blender/plan.py; was dort nicht steht, steht hier unter ANNAHMEN. Quellen und Ablauf: SOUNDS.md.
import sys, os, re, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); sys.dont_write_bytecode = True; sys.path.insert(0, f'{D}/blender'); import plan as P
SR = 48000; N = round(P.L * SR); L = N / SR; TMP = tempfile.gettempdir(); fx = np.zeros((N, 2)); PLAN = []
E = f'{R}/wirecard/sfx/epidemic/'; I = f'{R}/israel/sfx/epidemic/'; KE = f'{R}/kennzeichen/sfx/'; KO = f'{R}/konto/sfx/'
Q = {k: f'{E}{k}.48k.wav' for k in ('boom', 'whoosh', 'safe_close', 'pop')} | {'musik': E + 'music_displaced.48k.wav', 'stamp': I + 'stamp.48k.wav'}
Q |= {k: f'{KE}{k}.48k.wav' for k in ('paper', 'cloth', 'rev_cymbal', 'press')} | {k: f'{KO}{k}.48k.wav' for k in ('cabinet', 'door', 'roll')} | {k: f'{R}/krieg/sfx/{k}.wav' for k in ('gully', 'steine', 'ball')} | {k: f'{R}/boeller/sfx/soundza/{k}.wav' for k in ('stiefel', 'vantuer')}
Q |= {'stempel': f'{R}/abschiebung/sfx/soundza-traditional-rubber-stamp.wav', 'papier': f'{D}/sfx/soundza/papier.wav', 'zaehler': f'{R}/nichtwaehlen/sfx/soundza/zaehler.wav', 'holzfall': f'{R}/nichtwaehlen/sfx/soundza/holzfall.wav'}

# ==== Zeiten aus den Bildmodulen: Kamerafahrten aus sz.py, Bundesrat aus rat.py, Zählwerk und Rennen aus saeulen.py werden gelesen; Kalender und Wappen wie wappen.py, Nadeln und Faden wie faden.py ====
def aus(datei, *namen):
    """liest Zeitkonstanten aus einem Blender-Modul, ohne es zu laden (bpy fehlt hier)"""
    v = {'plan': P} | {k: getattr(P, k) for k in dir(P) if k.isupper()}
    for z in open(f'{D}/blender/{datei}.py', encoding='utf-8'):
        if re.match(r'[A-Z]', z):
            for q in z.split('#')[0].split(';'):
                m = re.match(r'\s*([A-Z][A-Z0-9_]*(?:\s*,\s*[A-Z][A-Z0-9_]*)*)\s*=', q)
                if m and set(re.split(r'\s*,\s*', m[1])) & set(namen): exec(q.strip(), v)
    return [v[k] for k in namen]
_f = re.findall(r'^    \((-?[\d.]+), (-?[\d.]+), orb', open(f'{D}/blender/sz.py', encoding='utf-8').read(), re.M); FAHRT = [tuple(map(float, q)) for q in _f] + [(P.L - .60, P.L + .06)]
FLUG = [(a[1], b[0]) for a, b in zip(FAHRT, FAHRT[1:])]; assert len(FLUG) == 12, 'FAHRT in sz.py hat sich geändert: Zuordnung der Flüge prüfen'      # 0 Steigen, 1 hinten, 2 Rangliste, 3–7 zu den Ländern, 8 Bundesrat, 9 Prämie, 10 zurück, 11 Anfang
ANLAUF = .13                                                # so lange vor dem Anschlag schießt ein Block los (AUF in sz.py)
WAPPEN = (.45, -.55, .43)                                   # Wappen fährt nach dem Anschlag aus dem Schlitz; vor dem Versinken des Blocks wieder hinein, Dauer
NADEL = {'SH': P.RANGLISTE, 'NW': 23.69, 'SL': 31.95, 'NI': 41.77, 'HB': 49.29, 'RAT': 62.67}; FUEHR = 23.43      # Einschlag der Stecknadeln und der kleinen Führungsnadel (faden.Bahn().ein, ausgerechnet am 24.12.2026)
FADEN = {'NW': (P.WEG['SH'] - .25, P.LAND['NW'] - .12), 'SL': (P.WEG['NW'] - .25, P.LAND['SL'] - .12), 'NI': (P.WEG['SL'] - .25, P.LAND['NI'] - .12), 'HB': (P.WEG['NI'] - .25, P.LAND['HB'] - .12)}; FADEN_EIN = (P.FRAGE + .6, P.SINK['HB'] - .75)      # LEG und ZUR in faden.py
OBEN = .44                                                  # eine Säule fährt aus dem Schacht und ist nach .44 s oben (feder() in saeulen.py), die nächste folgt .12 s später
PARTNER = (.92, 1.46)                                       # graue Säule: steht im Schacht auf, gleitet dann an die SPD-Säule
ZAEHLER, ZAUF, (ZAB, _), RENN = aus('saeulen', 'LAUF', 'ZAUF', 'ZAB', 'RENN'); RENN = RENN[1] - RENN[0]      # Zählwerk: Lauf 1945 … 2026, Auf- und Abfahrt; Bremen: Dauer des Rennens der zwei Säulen
SCHLAG = P.WERT['HB'][1] + .15                              # Bremen: die CDU-Säule ist einen Punkt höher
a, b, AB0, AB1, TAKT, G0, G1, B0, B1, FL = aus('rat', 'AUF0', 'AUF1', 'AB0', 'AB1', 'TAKT', 'GELD0', 'GELD1', 'BLATT0', 'BLATT1', 'FLUG'); BUEHNE, AB, GELD, BLATT = (a, b), (AB0, AB1), (G0, G1), (B0, B1)      # Klappen und Bühne auf / ab, Geld aus dem Schacht, Dokument aus dem Schlitz
KUGELN = P.RAT + FL + TAKT * np.arange(22)                  # 22 Kugeln landen
BLAETTER = {'SH': 3, 'NW': 3, 'SL': 3, 'NI': 5, 'HB': 4}    # umfallende Blätter je Kalender (seiten() in wappen.py)
PAN = {'SH': .10, 'NW': -.30, 'SL': -.35, 'NI': .15, 'HB': 0., 'RAT': .2}; TON = {'NW': .84, 'NI': .92, 'SH': 1.01, 'SL': 1.12}

CA = {}
def s(k):
    if k not in CA: CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, 2)
    return CA[k]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
band = lambda x, a, b: sosfiltfilt(butter(2, (a, b), 'band', fs=SR, output='sos'), x, axis=0)
def ring(buf, x, at): np.add.at(buf, (int(round(at * SR)) + np.arange(len(x))) % N, x)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None]; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; return x
def pan(x, p):                                              # −1 links … 1 rechts; 0 lässt die Aufnahme, wie sie ist
    if p == 0: return x
    m = x.mean(1); w = (p + 1) * np.pi / 4; return np.stack([m * np.cos(w), m * np.sin(w)], 1) * 1.414
rms = lambda x, w: np.sqrt(np.convolve((x ** 2).mean(1), np.ones(int(w * SR)) / int(w * SR), 'same').clip(0))

# ==== Stimme (schon als Schleife geschnitten, Beginn bei t = 0) ====
vo = s(f'{D}/voice/stimme.flac').copy(); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]; vo *= .9 / np.abs(vo).max()
VREF = np.percentile(rms(band(vo, 200, 8000), .05)[::480], 90)          # lautes Zehntel der Stimme: alle Pegel unten sind dB gegen diesen Wert

def add(k, t, db, a=0., d=.5, fi=.003, fo=.12, r=1., p=0., f=None, h=None, was=None, tief=False, zu=None, auf=False, rueck=False):
    """Ausschnitt a … a + d der Aufnahme k ab t; db = lautestes 50-ms-Stück gegen die Stimme (tief: über das ganze Band statt 200–8000 Hz gemessen); r = Tonhöhe/Tempo, f/h = Tief-/Hochpass, zu = (Zeit, Pegel)-Verlauf,
    auf = der Anschlag im Ausschnitt sitzt genau auf t, rueck = rückwärts"""
    x = s(k)[int(a * SR):int((a + d) * SR)]; x = x[::-1] if rueck else x; x = x if r == 1 else resample(x, int(len(x) / r), axis=0); x = lp(x, f) if f else x; x = hp(x, h, 4 if h and h > 150 else 2) if h else (x if tief else hp(x, 70)); x = fade(pan(x, p), fi, fo)
    if zu: x = x * np.interp(np.arange(len(x)) / SR, *zip(*zu))[:, None]
    v = 0.
    if auf: e = rms(x, .003); v = int(np.argmax(e > .5 * e.max())) / SR
    pad = np.zeros((2400, 2)); y = np.concatenate([pad, x, pad]); x = x * VREF * 10 ** (db / 20) / (rms(y if tief else band(y, 200, 8000), .05).max() + 1e-9); ring(fx, x, t - v)
    if was: PLAN.append((t % L, k, db, was))
def whoosh(mitte, db, dauer, was):                          # die zwei Schwünge der Aufnahme haben ihre Spitze bei 0,293 und 1,713 s
    r = .85 / dauer; add('whoosh', mitte - .293 / r, db, 0., .85, .02, .10, r, f=4500, h=180, was=was)
def gleit(t, d, db, r=1., p=0., f=1800, a=3.62, was=None):
    """sanftes Gleiten: Schiebetür in der Schiene, läuft weich an und bremst weich"""
    add('vantuer', t, db, a, min(d * r, 1.22), .10, .16, min(d * r, 1.22) / d, p, f=f, h=110, zu=((0, .35), (.25 * d, 1.), (.6 * d, .85), (d, .25)), was=was)
def dumpf(t, db, r=1., p=0., f=1500, was=None): add('stiefel', t, db, .0, .20, .002, .10, r, p, f=f, auf=True, was=was)      # weicher, satter Anschlag
def klick(t, db, r=1., p=0., h=700, was=None): add('safe_close', t, db, .645, .085, .001, .04, r, p, h=h, auf=True, was=was)      # feines Einrasten aus Metall
def tiefschlag(t, db, r=1., d=.7, f=240, was=None): add('boom', t, db, 0., d * r, .002, d * .65, r, f=f, tief=True, auf=True, was=was)

# ==== Einstieg: vier Blöcke schlagen an, Bremen macht „Plopp“; danach rasten die Wappen ein, die Kamera steigt ====
STEIN = {'NW': ('gully', .275, .20, 0.), 'NI': ('steine', 7.53, .16, -1.), 'SH': ('gully', .575, .15, -1.), 'SL': ('steine', 1.99, .16, -2.)}      # heller Stein- und Mechanik-Anteil je Block
KOERPER = {'NW': ('cabinet', .33, .22), 'NI': ('door', .28, .15), 'SH': ('cabinet', .33, .20), 'SL': ('holzfall', 1.70, .18)}
for i, (k, t) in enumerate(sorted(P.STOSS.items(), key=lambda q: q[1])):
    p = PAN[k]
    if k == 'HB': add('pop', t, -1.5, 0., .075, .001, .010, .86, p, auf=True, was='Bremen springt heraus: kleines frisches Plopp'); add('ball', t + .004, -4., .0, .10, .002, .05, 1.7, f=700, tief=True, auf=True); continue
    r = TON[k]; add('cloth', t - ANLAUF, -12., .055, .13, .03, .006, .13 / ANLAUF, p, h=250, rueck=True); add('gully', t - ANLAUF, -14., .055, .12 * r, .02, .01, r, p, f=3500)      # Luftzug und Schaben im Schacht
    q, a, d = KOERPER[k]; add(q, t, -4., a, d, .001, .09, r, p, f=1500, auf=True, was=f'Block {P.NAME[k]} schlägt oben an (Anlauf mit Luftzug und Schaben {ANLAUF:.2f} s davor)'.replace('.', ','))
    q, a, d, g = STEIN[k]; add(q, t, -8.5 + g, a, d, .001, .07, r * 1.05, p, h=1600, auf=True, was='… Stein und Mechanik'); tiefschlag(t, 3.5 - .5 * i, r * 1.05, .32, 260 + 25 * i, '… tiefer Schlag'); add('steine', t + .16, -19, (2.06, 7.62, 9.30, 11.50)[i], .30, .03, .18, 1.25 + .05 * i, p, h=900, was='… feine Bröckchen rieseln'); add('ball', t, 3. - .5 * i, .015, .09, .001, .04, r, f=500, tief=True, auf=True)
for k, t in P.STOSS.items(): add('safe_close', t + WAPPEN[0], -14.5, .125, .10, .001, .05, {'NW': 1., 'NI': 1.06, 'SH': 1.12, 'SL': 1.19, 'HB': 1.34}[k], PAN[k], h=500, auf=True, was=f'Wappen {k} springt aus dem Schlitz: leises Klicken')
whoosh(np.mean(FLUG[0]) + .35, -10.5, 1.9, 'Kamera steigt, bis alle fünf Länder zu sehen sind')

# ==== Säule sackt ab, Rangliste ====
gleit(6.2, .65, -20, 1.1, was='zwei weiße Säulen fahren aus'); dumpf(6.2 + OBEN, -17, 1.1); dumpf(6.32 + OBEN, -17, 1.2)
v = P.HINTEN + .24; gleit(P.HINTEN - .05, .32, -16, 1.3); add('door', v, -8., .28, .24, .002, .14, .80, f=900, auf=True, was='Säule sackt ab: tiefer weicher Stoß'); tiefschlag(v, -2., .95, .7)
whoosh(np.mean(FLUG[1]), -20, 1.7, 'Kamera sinkt näher an die Karte'); whoosh(np.mean(FLUG[2]), -20, 1.3, 'Kamera weicht zurück')
def nadel(k, t, db=-11.): add('stamp', t, db, 0., .07, .001, .04, 1.45, PAN[k], h=160, auf=True, was=f'Stecknadel {k} sticht ein'); klick(t + .012, db - 7, 1.7, PAN[k], 1500)
for k in NADEL: nadel(k, NADEL[k], -11. if k == 'SH' else -13.)
add('stamp', FUEHR, -20, 0., .06, .001, .04, 1.9, 0, h=300, auf=True)

# ==== je Land: Fahrt mit dem Faden, Kalender, Säulen, Maßklammer ====
SEITE = ((.24, .17), (3.28, .17), (.40, .17), (4.68, .17), (3.42, .18)); RF = np.random.default_rng(27)      # einzelne Raschler für die Blätter
for i, k in enumerate(P.REIHE):
    a, b = FLUG[3 + i]; whoosh((a + b) / 2, -17.5, 1.15 * (b - a), f'Fahrt zu {P.NAME[k]}')
    if k in FADEN: a, b = FADEN[k]; add('roll', a, -25, 1.6, 2.4, .25, .35, 2.4 / (b - a), h=500, f=5000, was='… roter Faden fliegt mit')
    D0 = P.DATUM[k]; e = D0 + .12; m = BLAETTER[k]; v = np.linspace(D0 - .63, D0 - .24, m)      # Beginn jedes Blatts, es fällt in .36 s (kalender_lage in wappen.py)
    klick(D0 - .80, -20, 1.1, PAN[k] * .5, 500)
    for j in range(m): a, d = SEITE[(j + i) % 5]; add('paper', v[j] + .10, -17.5, a, d, .03, .06, .95 + .05 * j, PAN[k] * .5 + .12 * (-1) ** j, h=450); add('stamp', v[j] + .34, -22, 0., .06, .001, .04, 1.9, PAN[k] * .5, h=500, auf=True)
    PLAN.append((v[0] + .10, 'paper', -17.5, f'Kalender {k}: {m} Blätter fallen nacheinander um')); klick(e, -13.5, .92, PAN[k] * .5, 400, f'… {P.TERMIN[k][0]}. {P.TERMIN[k][1]} steht')
    t0, t1 = P.WERT[k]; n = len(P.UMFRAGE[k]); w = OBEN + .12 * (n - 1) if k != 'HB' else RENN; gleit(t0, w + .1, -16.5, 1.1 if k != 'HB' else .8, .1, was=f'{n} Säulen {k} fahren aus den Schächten'); add('press', t0, -13, .25, min(w, .95), .1, .2, min(w, .95) / w, f=220, tief=True)
    if k != 'HB':
        for j in range(n): dumpf(t0 + OBEN + .12 * j, -13.5 - .8 * j, 1. + .12 * j, .1 + .1 * j, was='… stehen nacheinander' if j == 0 else None)
        gleit(t1 - .06, .30, -21, 1.6, .15, 3000); klick(t1 + .22, -12, 1.25, .15, 900, f'Maßlehre {k} ist ausgefahren und rastet ein')
gleit(P.ALLEIN, OBEN + .1, -17.5, 1., .3, was='graue Säule fährt aus dem Schacht'); dumpf(P.ALLEIN + OBEN, -15, 1.1, .3)
a, b = (P.ALLEIN + q for q in PARTNER); gleit(a, b - a, -16., .85, .3, 2200, was='… rückt an die SPD-Säule heran'); add('gully', a + .04, -19, .05, .21, .05, .08, .5, .3, f=1800); dumpf(b, -12, .95, .25, 1800, '… Stein an Stein')
add('pop', P.CTA[0] + .06, -19, 0., .075, .001, .01, 1.3, .5, auf=True, was='Blase „Folgen“ erscheint (sehr leise)')

# ==== Bremen: Rollenzähler 1945 … 2026, dann Kopf an Kopf ====
gleit(ZAUF, .5, -18, 1.1, 0, was='Zählwerk fährt aus dem Schacht'); dumpf(ZAUF + .40, -13, .95, 0, 1600, '… steht')
a, b = ZAEHLER; T = np.linspace(a, b, 4001); u = np.linspace(0, 1, 4001); J = 81 * (lambda q: q ** 3 * (q * (6 * q - 15) + 10))(u); zuletzt = -9.; n = 0
for j in range(1, 82):                                      # ein Tick je Jahr, aber nie dichter als 38 ms, sonst brummt es
    t = float(np.interp(j, J, T))
    if j < 81 and t - zuletzt < .038: continue
    zuletzt = t; n += 1
    if j < 81: g = np.interp(t, (a, a + .4, b - .5, b), (-19, -16, -17, -14)); add('zaehler', t, g, (.012, 2.852)[n % 2], .045, .001, .03, 1.25 + .05 * (n % 3), .05 * (-1) ** n, h=450, auf=True)
PLAN.append((a, 'zaehler', -16., f'Rollenzähler rattert von 1945 bis 2026 ({n} Ticks), läuft an und aus')); klick(b, -9.5, .85, 0, 300, 'Zähler rastet bei 2026 ein'); gleit(ZAB, .44, -20, 1.1, 0)
add('rev_cymbal', SCHLAG - 2.02, -14.5, .60, 2.03, .5, .012, 1., h=900, was='Kopf an Kopf: leiser Spannungsaufbau')
add('cabinet', SCHLAG, -4.5, .33, .22, .001, .12, 1.05, f=3000, auf=True, was='CDU einen Punkt vorn: klarer Schlag'); klick(SCHLAG, -7., .8, 0, 500); tiefschlag(SCHLAG, .5, 1.1, .6); klick(SCHLAG + .48, -12, 1.25, .15, 900, 'Maßlehre HB rastet ein')

# ==== Bundesrat: Bühne, 22 Kugeln, Geld, Stempel ====
a, b = BUEHNE; whoosh(np.mean(FLUG[8]), -17, 2.4, 'Fahrt zum Bundesrat'); gleit(a, .74, -18, 1.3, .25, 2500, was='Klappen im Boden gehen auf'); gleit(a + .56, b - a - .62, -17, .75, .25, 1500, was='Bühne des Bundesrats fährt hoch'); add('press', a + .5, -10, .25, .95, .3, .4, .95 / (b - a - .5), f=200, tief=True); dumpf(b, -12, .85, .2, 1100, '… rastet oben ein'); tiefschlag(b, -6, 1.2, .4)
GLAS = ((.615, .10), (.735, .10), (.875, .10))               # Glas auf Holz: drei einzelne Kontakte
for i, t in enumerate(KUGELN): a, d = GLAS[i % 3]; add('roll', t, -22 + 1. * RF.normal() + 1.5 * (i == 21), a, d, .001, .06, 1.75 + .10 * RF.normal() + .012 * i, -.45 + .9 * i / 21, f=5200, h=350, auf=True)
PLAN.append((KUGELN[0], 'roll', -22., f'22 Kugeln landen nacheinander, bis {KUGELN[-1]:.2f} s'.replace('.', ',')))
gleit(GELD[0], GELD[1] - GELD[0], -17, 1.1, .2, 1800, was='Geldbündel fährt aus dem Schacht'); dumpf(GELD[1] - .16, -14, 1.1, .2, 1600, '… steht'); whoosh(np.mean(FLUG[9]), -20, 1.5, 'Kamera fährt an das Geld heran')
add('papier', BLATT[0], -15.5, .27, .72, .08, .30, .80, 0, h=300, was='Dokument gleitet aus dem Schlitz')
add('cloth', P.STOPP - .14, -10, .055, .14, .04, .006, 1., 0, h=250, rueck=True); add('stempel', P.STOPP, -1.5, .20, .45, .002, .25, .88, f=5000, auf=True, was='Stempel „GESTOPPT“ schlägt auf'); add('stamp', P.STOPP, -6, 0., .16, .001, .08, .8, auf=True); tiefschlag(P.STOPP, 2., 1., .8, was='… tiefer Schlag')

# ==== Schluss: Kamera zurück, Faden ein, Blöcke fahren bündig in die Karte ====
whoosh(np.mean(FLUG[10]), -17, 2.0, 'Kamera fährt zurück zur ganzen Karte'); gleit(AB[0], .85, -20, .9, .25, 1200, was='Bühne sinkt wieder ein'); dumpf(AB[1] - .05, -17, .9, .25, 1000); a, b = FADEN_EIN; add('roll', a, -23, 1.6, 2.4, .50, .40, 2.4 / (b - a), h=500, f=6000, was='roter Faden wird eingezogen')
for i, (k, t) in enumerate(sorted(P.SINK.items(), key=lambda q: q[1])): r = {'HB': 1.35, 'SL': 1.12, 'SH': 1.04, 'NI': .96, 'NW': .88}[k]; add('safe_close', t + WAPPEN[1] + WAPPEN[2], -20, .125, .10, .001, .05, r, PAN[k], h=500, auf=True); gleit(t, .55, -18.5, r, PAN[k], 1600); dumpf(t + .52, -12.5 if k != 'HB' else -15, r, PAN[k], 1000, f'Block {k} liegt bündig in der Karte'); tiefschlag(t + .52, -7 if k != 'HB' else -13, r * 1.1, .30)
whoosh(np.mean(FLUG[11]), -19, 1.7, 'Kamera sinkt an den Anfang zurück')

# ==== Musik „Displaced“ ab Takt 20 der Aufnahme: fünf ruhige Takte, der volle Beat setzt bei 10,91 s ein (= „Hier ist das Superwahljahr als Rangliste“) ====
mu = s('musik'); BAR = 240 / 110; i0 = round(19 * BAR * SR); M = round(36 * BAR * SR); X = int(.05 * SR); mus = resample(mu[i0 - SR:i0 + M + SR], round((M + 2 * SR) * N / M), axis=0); o = round(SR * N / M)      # 36 Takte sind 5 ms länger als das Video: um 0,007 % gestaucht
k = np.linspace(0, np.pi / 2, X)[:, None]; vor = mus[o - X:o]; mus = mus[o:o + N].copy(); mus[-X:] = mus[-X:] * np.cos(k) + vor * np.sin(k)      # Überblendung in den letzten 50 ms auf den Anlauf vor Takt 20

# ==== Mischung auf dem Ring (dreimal hintereinander filtern, die Mitte nehmen) ====
T3 = lambda x: np.concatenate([x, x, x]); mid = lambda x: x[N:2 * N]; ve = lp(np.abs(T3(vo)).mean(1), 4); ve = np.clip(ve / ve.max() * 6, 0, 1); duck = mid(lp(1 - .42 * ve, 3))[:, None]; fduck = mid(lp(1 - .18 * ve, 5))[:, None]
msh = mid(T3(mus) - .6 * lp(T3(mus), 120)); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
m_hi = np.sqrt(np.mean((hoch(msh) * duck) ** 2)); v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mus = msh * duck * v_hi / m_hi * 10 ** (-22 / 20); fxn = fx * fduck
for kind, y in (('music', vo + mus + fxn), ('nomusic', vo + fxn)):
    tmp = f'{TMP}/swj_{os.getpid()}_{kind}.wav'; y = T3(y); wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.; ziel = f'{D}/mix_superwahljahr_{kind}.flac'
    kette = lambda: f'{pre},volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=60:latency=1,aresample={SR},atrim=start_sample={N}:end_sample={2 * N},asetpts=PTS-STARTPTS'
    for _ in range(5):                                      # Lautheit −14 LUFS einmessen (nur der mittlere Umlauf)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', kette() + ',ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0])
        if abs(lu + 14) < .06: break
        G += -14 - lu
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', kette(), '-c:a', 'flac', '-sample_fmt', 's32', ziel], check=True); os.remove(tmp); print(kind, round(lu, 2), 'LUFS, Verstärkung', round(G, 1), 'dB')

# ==== Prüfung ====
if '-v' in sys.argv:
    sp = lambda x: rms(band(x, 300, 4000), .05)[::480]; a, f_, u = sp(vo), sp(fxn), sp(mus); ref = np.percentile(a, 90); on = a > ref * 10 ** (-20 / 20); idx = np.arange(len(a))
    print('Fenster: Geräusche / Musik gegen Stimme im Sprachband, lautestes Geräusch gegen das laute Zehntel der Stimme (dB)')
    G_ = (0, 1.5, 3, 7.3, 10.9, 15, *P.WEG.values(), 63.8, 67.3, 71.3, 72.4, 75.5, L)
    for q0, q1 in zip(G_, G_[1:]): w = (idx / 100 >= q0) & (idx / 100 < q1); i = idx[w & on]; dB = lambda x: 10 * np.log10((x[i] ** 2).mean() / (a[i] ** 2).mean()); j = idx[w][np.argmax(f_[w])]; print(f'  {q0:5.1f}–{q1:5.1f} s  {dB(f_):6.1f} / {dB(u):6.1f}   Spitze {20 * np.log10(f_[j] / ref):5.1f} bei {j / 100:.2f} s')
    import json; W = [(f"{w['text']} {w['start']:.1f}", 10 * np.log10((a[i] ** 2).mean() / ((f_[i] ** 2).mean() + 1e-15))) for w in json.load(open(f'{D}/voice/words_video.json', encoding='utf-8'))['woerter'] for i in [slice(int(w['start'] * 100), max(int(w['start'] * 100) + 1, int(w['end'] * 100)))]]
    print('Abstand Stimme zu Geräuschen je Wort, Anfang:', ', '.join(f'{w} {d:.0f}' for w, d in W[:7]), '| sonst knappste:', ', '.join(f'{w} {d:.0f}' for w, d in sorted(W[7:], key=lambda q: q[1])[:14]), '(dB)')
    print('Musik über 250 Hz gegen Stimme:', round(20 * np.log10(np.sqrt(np.mean(hoch(mus) ** 2)) / v_hi), 1), 'dB')
    for z in sorted(PLAN): print(f'| {z[0]:.2f} | {z[3]} | {z[1]} | {z[2]:+.1f} |')
    np.savez(f'{TMP}/swj_spuren.npz', vo=vo.astype(np.float32), mus=mus.astype(np.float32), fx=fxn.astype(np.float32))
