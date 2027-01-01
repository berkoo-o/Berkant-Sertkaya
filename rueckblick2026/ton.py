# Ton des ganzen Rückblicks 2026 als nahtlose Schleife in Stereo: python3 ton.py <ausgabe.flac> [--musik=bone|fragment|displaced2|aero|displaced] [--nur-effekte] [--liste] [--spuren]
# Stimme Take 2 ungeschnitten ab 0 s, Musik „Aero“ in 38 Takten passend zur Fahrt (oder „Displaced“, 39 Takte am Stück), je Monat ein echtes Geräusch. Alle Zeiten kommen aus blender/filmplan.py.
# Alles liegt auf einem Ring von 85,10 s: Was über das Ende hinausklingt, kommt am Anfang wieder heraus. Pegel der Geräusche in dB zur Stimme (K-bewertet wie bei LUFS).
import sys, os, re, subprocess, numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve, resample
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/blender']; import filmplan as P, zeiten as Z
SR = 48000; N = round(P.DUR * SR); AUS = [a for a in sys.argv[1:] if not a.startswith('--')][0]; NUR_FX = '--nur-effekte' in sys.argv
TIMMY = next((a[8:] for a in sys.argv if a.startswith('--timmy=')), None)      # Aufnahme der gesungenen Zeile: fügt nach „Ostsee.“ eine Pause von einem Takt ein (109 Bilder)
MUSIK = next((a[8:] for a in sys.argv if a.startswith('--musik=')), 'aero')
SCHNITT, PAUSE = 24.755, (2.18 if TIMMY else 0)
QU = {'krieg_schalter': '../krieg/sfx/schalter.wav', 'klank': '../krieg/sfx/klank.wav', 'gate': '../konto/sfx/gate.48k.wav', 'displaced': '../wirecard/sfx/epidemic/music_displaced.48k.wav', 'displaced2': '../wirecard/sfx/epidemic/music_displaced.48k.wav', 'aero': '../israel/sfx/epidemic/music_aero.48k.wav', 'bone': '../wirecard/sfx/epidemic/music_bone_shaker.48k.wav', 'fragment': '../israel/sfx/epidemic/music_fragment.48k.wav', 'stimme': 'voice/take2.mp3'}

# ==== Werkzeug ====
def lade(n, a=0., d=None, r=1., af=''):
    """Datei als Stereo 48 kHz ab a Sekunden, d Sekunden lang, r = Tempo und Tonhöhe"""
    p = f'{H}/{QU[n]}' if n in QU else f'{H}/sfx/{n}.wav'; f = ([af] if af else []) + ([f'aresample=48000,asetrate={48000 * r:.0f}'] if r != 1 else []) + ['aresample=48000']
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', p, '-af', ','.join(f), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, np.float32).reshape(-1, 2).astype(float)
def fi(x, art, f, o=2): return sosfilt(butter(o, f, art, fs=SR, output='sos'), x, axis=0)
def lp(x, f, o=2): return fi(x, 'low', f, o)
def hp(x, f, o=2): return fi(x, 'high', f, o)
def rand(x, ein=.005, aus=.05):
    x = x.copy(); a, b = max(1, int(ein * SR)), min(len(x), max(1, int(aus * SR))); x[:a] *= (.5 - .5 * np.cos(np.pi * np.arange(a) / a))[:, None]; x[-b:] *= (.5 + .5 * np.cos(np.pi * np.arange(b) / b))[:, None]; return x
def k_(x): return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0), axis=0)
def laut(x, fen=None):
    """K-bewertete Lautheit in dB: im Mittel oder als lautestes Fenster (s)"""
    q = (k_(x) ** 2).sum(1)
    if fen: c = np.cumsum(np.concatenate([[0], q])); w = min(int(fen * SR), len(q)); q = (c[w:] - c[:-w]) / w; return 10 * np.log10(q.max() + 1e-12)
    return 10 * np.log10(q.mean() + 1e-12)
_r = np.random.default_rng(26); _n = _r.normal(size=(int(2.4 * SR), 2))
def fern(x, tief, hall=1., nass=.5):
    """rückt ein Geräusch in die Ferne: Höhen weg, Nachhall dazu (hall = Sekunden bis −60 dB)"""
    x = lp(x, tief); m = int(hall * SR); i = _n[:m] * np.exp(-6.9 * np.arange(m) / m)[:, None]; i = lp(i, min(tief, 3000)); i[:int(.012 * SR)] = 0; i /= np.sqrt((i ** 2).sum(0)); w = np.stack([fftconvolve(x[:, c], i[:, c]) for c in (0, 1)], 1); w[:len(x)] = w[:len(x)] * nass + x * (1 - nass); w[len(x):] *= nass; return w
def ring(f, x): return f(np.concatenate([x, x, x]))[len(x):2 * len(x)]          # Filter und Regler mit Vor- und Nachlauf, damit die Naht nichts merkt
def rampe(t, p): """weicher Verlauf durch Punkte (s, dB)"""; return 10 ** (np.interp(t, *zip(*p)) / 20)
def anschlag(x, s=.25): return x[max(0, int(np.argmax(np.abs(x).max(1) > s * np.abs(x).max())) - int(.003 * SR)):]     # beginnt 3 ms vor dem Anschlag

# ==== Stimme ====
v = lade('stimme', af='highpass=f=65,acompressor=threshold=-21dB:ratio=2:attack=8:release=140:knee=4'); vo = np.zeros((N, 2)); vo[:min(N, len(v))] = v[:N]
an = np.abs(lp(np.abs(vo[:, 0]), 12)) > .02; V = 10 * np.log10((k_(vo) ** 2).sum(1)[an].mean()); fx = np.zeros((N, 2)); LISTE = []

def setz(x, at, db, pan=0., fen=None, name=''):
    """legt x ab at auf den Ring; db = Lautheit zur Stimme, fen = Fenster in s (Schläge .03) oder None (Klangteppich im Mittel)"""
    x = x * 10 ** ((V + db - laut(x, fen)) / 20) * np.array([1 - max(0, pan), 1 + min(0, pan)]); i = (round(at * SR) + np.arange(len(x))) % N; np.add.at(fx, i, x); LISTE.append((at, len(x) / SR, db, name))
def schlag(n, at, db, a=0., d=.4, r=1., pan=0., tief=None, hoch=None, hall=0., nass=.35, s=.25, aus=None):
    x = anschlag(lade(n, a, d * r + .35, r), s)[:int(d * SR)]; x = hp(x, hoch) if hoch else x; x = rand(x, .001, aus or min(.12, len(x) / SR * .5)); x = fern(x, tief or 16000, hall, nass) if hall else lp(x, tief) if tief else x; setz(x, at - .003, db, pan, .03, n)
def teppich(n, t0, t1, db, a=0., r=1., ein=.5, aus=.6, tief=None, hoch=90, hall=0., nass=.5, verlauf=None):
    x = lade(n, a, (t1 - t0) * r + .05, r)[:int((t1 - t0) * SR)]; x = hp(x, hoch, 4); x = fern(x, tief or 12000, hall, nass)[:len(x)] if hall else lp(x, tief) if tief else x
    if verlauf: x = x * rampe(t0 + np.arange(len(x)) / SR, verlauf)[:, None]
    setz(rand(x, ein, aus), t0, db, name=n)
def zug(mitte, db, d=1.5, a=7., r=.55, tief=420):
    """sehr weicher tiefer Luftzug, an- und abschwellend"""
    x = lade('luftzug', a, d * r + .05, r)[:int(d * SR)]; x = hp(lp(x, tief, 3), 70); w = np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2; setz(x * w[:, None], mitte - d / 2, db, name='zug', fen=.4)
KASTEN = [.04, 2.04, 4.73, 6.62, 9.10, 10.92, 13.33]                             # sieben einzelne Schläge in schaltkasten.wav

# ==== Übergänge: Jeder Monat geht direkt in den nächsten über; auf jeder Öffnung sitzt ein Luftzug und das echte Geräusch des neuen Monats ====
def sausen(mitte, db, hell=True, r=1., d=.62, pan=0.):
    """kurzer Luftzug, dessen lautester Augenblick genau auf mitte liegt"""
    x = lade('weichzug', 2.62 - d * .72, d * r + .05, r)[:int(d * SR)] if hell else lade('tief', 2.50 - d * .72, d * r + .05, r)[:int(d * SR)]; e = np.abs(x).max(1); m = int(np.argmax(np.convolve(e, np.ones(960) / 960, 'same'))); setz(rand(lp(hp(x, 70), 7000 if hell else 1600), d * .45, d * .22), mitte - m / SR, db, pan, .12, 'sausen')
def jahr(Z, db, paare):
    """Flug durch das Jahr: Z = {Monat: Mitte der Öffnung}, db = Lautheit gegenüber dem Einstieg"""
    K = dict(feb=lambda a: setz(rand(hp(lp(lade('schiffshorn', 5.95, .62), 2600), 110), .03, .25), a - .05, db - 7, -.15, .2, 'schiffshorn'),
        mrz=lambda a: schlag('platsch', a - .02, db - 3, d=.42, hoch=90, aus=.25), apr=lambda a: (schlag('tief', a, db - 5, a=2.2, d=.5, tief=900, aus=.3), setz(rand(hp(lp(lade('funkrauschen', 5.85, .3), 3200, 3), 450, 3), .02, .1), a + .06, db - 9, 0, .1, 'funkrauschen')),
        mai=lambda a: setz(rand(lp(hp(lade('bucht_boot', 31, .5), 140), 6000), .05, .2), a - .06, db - 6, -.2, .15, 'bucht_boot'), jun=lambda a: schlag('eisriss', a - .02, db - 3, a=3.72, d=.34, r=.72, hoch=90, aus=.15),
        jul=lambda a: (schlag('konfetti_knall', a, db - 2, d=.34, r=.95, hoch=60, tief=8000, aus=.2), setz(rand(hp(lade('stadion', 4.3, .62), 130), .05, .3), a - .08, db - 4, 0, .2, 'stadion')),
        aug=lambda a: setz(rand(hp(lade('propeller', 21.2, .5), 150), .06, .22), a - .1, db - 6, .2, .15, 'propeller'), sep=lambda a: schlag('umschlag', a, db - 3, a=1.735, d=.3, tief=7000, aus=.15),
        nov=lambda a: schlag('gate', a, db - 1, d=.42, hoch=60, tief=7000, aus=.3), dez=lambda a: setz(rand(hp(lp(lade('nebelhorn', .25, .7), 1500), 70), .05, .35), a - .08, db - 5, .2, .2, 'nebelhorn'),
        okt=lambda a: setz(rand(hp(lade('menge', 22.0, .95), 160), .08, .3), a - .1, db - 6, 0, .2, 'menge'))
    for i, (n, a) in enumerate(Z.items()): sausen(a - .03, db - 4 - paare * (i % 2), hell=i % 2 == 0, r=[1., .92, 1.08, .96][i % 4]); K[n](a)
# Einstieg: Schiffshorn und Motor des Tankers stehen in Bild 0 (sie kommen aus dem Schluss herüber), dann Monat für Monat; bei „vergessen“ fallen die Lichter aus, im Dunkeln schaltet der Hubschrauber seinen Scheinwerfer ein
schlag('krieg_schalter', .0, -5, a=.60, d=.24, r=.72, tief=1800, aus=.18); setz(rand(hp(lp(lade('schiffshorn', 5.95, .75), 3000), 100), .02, .3), -.02, -5, -.1, .2, 'schiffshorn')
jahr(dict(mrz=.52, apr=.92, mai=1.32, jun=1.70, jul=2.10, aug=2.50, sep=2.90, nov=3.36, dez=3.98, okt=4.46), -2, 2)
f = lade('flackern', 0, 8); e = np.convolve(np.abs(f).max(1), np.ones(2400) / 2400, 'same'); k = max(0, int(np.argmax(e)) / SR - .15); setz(rand(lp(hp(lade('flackern', k, .45), 140), 8500), .01, .12), 5.00, -10, 0, .1, 'flackern'); schlag('schalter_schwer', 5.22, -3, d=.9, r=.72, aus=.4)
schlag('krieg_schalter', 5.60, 0, a=.60, d=.34, r=.85, tief=6000, aus=.22); schlag('relais', 5.72, -8, tief=6000)
# Januar → Februar: Die Kerze wird zur Sonne
sausen(16.37, -8, d=.8); x = lade('feuerzug', .05, 1.0); setz(rand(lp(hp(x, 90), 5000), .12, .6), 16.37 - .28, -10, .15, .15, 'feuerzug')
# Februar → März: Das Wasser steigt, die Kamera taucht unter und wieder auf
setz(rand(lp(hp(lade('giessen', .06, .55, .8), 120), 3500), .2, .2), 21.80, -14, 0, .2, 'giessen'); schlag('platsch', 22.18, -4, d=.5, r=.9, hoch=70, tief=6000, aus=.3); setz(rand(lp(lade('unterwasser', 1.35, .62, .8), 900), .05, .2), 22.24, -7, 0, .2, 'unterwasser'); schlag('platsch', 22.52, -9, d=.6, r=1.15, hoch=300, tief=8000, aus=.4)
# März → April: Der Blick hebt sich in den Himmel, oben wird es still
sausen(28.36, -12, d=.9, r=.85)
# April → Mai: Sturz durch die Wolken
x = lade('planet', .2, 1.15); setz(rand(lp(hp(x, 70), 5200), .3, .45), 33.38, -8, 0, .2, 'planet')
# Mai → Juni: Das Meer trocknet aus, der Boden reißt auf
for a, q, r, db, pan in ((38.20, 1.02, 1.05, -12, -.2), (38.30, 3.72, .95, -7, .1), (38.37, 2.20, 1.1, -11, -.35), (38.42, 4.28, .85, -7, .3), (38.50, 2.60, 1., -12, -.1), (38.58, 4.55, .9, -10, .2)): schlag('eisriss', a, db, a=q, d=.26, r=r, pan=pan, hoch=110, aus=.14)
sausen(38.78, -14, d=.7)
# Juni → Juli: Sonne wird zum Pokal; der Jubel schwillt schon an
sausen(42.55, -8, d=.8)
# Juli → August: Die Kerzen werden zu Lichtern; nur ein Hauch
sausen(51.02, -20, hell=False, d=1.1, r=.7)
# August → September: durch den Lichtkranz der Finsternis
sausen(58.02, -12, hell=False, d=1.0)
# September → Oktober: Der Stimmzettel gleitet in den Schlitz, es wird dunkel
schlag('umschlag', 65.16, -7, a=2.94, d=.3, tief=5000); sausen(65.30, -12, hell=False, d=.7)
# Oktober → November: Der Rollladen fährt hoch, dahinter steht das Kapitol
x = lade('rolltor', 2.25, .78, 1.15)[:int(.68 * SR)]; x = hp(lp(x, 5200), 110); setz(rand(x, .12, .10), 74.60, -11, 0, .15, 'rolltor auf'); schlag('klank', 75.20, -13, d=.3, r=.9, tief=4500, aus=.2); sausen(74.92, -13, d=.8)
# November → Dezember: Kuppel wird Kuppel
sausen(78.07, -10, d=.9, r=.9)
# Schluss: derselbe Flug rückwärts, unter der Frage leiser, zum Schluss lauter; er führt ohne Naht in Bild 0
jahr(dict(nov=81.55, okt=82.25, sep=82.85), -9, 2); jahr(dict(aug=83.33, jul=83.73, jun=84.08, mai=84.42, feb=84.80), -6, 2)

# ==== Übergänge vom Modell zum Original als sehr weicher tiefer Zug ====
for n, (a, b, *_) in P.FOTOS.items(): zug((a + b) / 2, {'apr': -13}.get(n, -17))

# ==== Januar: Hubschrauber über den Hängen; Berlin: Haus für Haus fällt der Strom aus ====
x = lade('hubschrauber', 16.2, 4.35); x = hp(x, 95) + 1.8 * hp(lp(x, 2600), 330); x *= rampe(5.85 + np.arange(len(x)) / SR, [(5.85, -4), (6.6, 0), (8.4, 0), (8.95, -7), (10.2, -12)])[:, None]; setz(rand(x, 1.0, 1.4), 5.85, -14, name='hubschrauber')      # Mitten anheben, damit das Knattern auch am Handy zu hören ist
B0 = P.M['m01b_berlin'][1]; HAEUSER = [B0 + 1.16 + 1.94 * (k / 14) ** .92 for k in range(15)]
for k, a in enumerate(HAEUSER): schlag('relais' if k % 3 else 'klack', a, -10 - 9 * k / 14, r=(.98 - .22 * k / 14) * [1, .95, 1.05, .9][k % 4], pan=[-.4, .1, .35, -.15, .45, -.3, .2, -.05][k % 8], tief=6500 - 230 * k, hall=.5, nass=.25)

# ==== Februar: Tanker mit Schiffshorn in der Ferne; das Zählwerk der Zapfsäule rast los und wird langsamer ====
teppich('bucht_boot', 16.1, 19.8, -24, a=2, ein=.8, aus=.6, tief=2500)
x = fern(rand(lade('schiffshorn', 5.95, 1.55), .08, .35), 1100, 1.8, .6); setz(x, 17.15, -14, -.25, .4, 'schiffshorn')
Z0 = P.M['m02b_zapfsaeule'][1]; u = np.linspace(0, 1, 4001); preis = 1 - (1 - u) ** 4 * (1 + 4 * u); TICKS = 15; ZT = [Z0 + .30 + 1.60 * float(np.interp((j + .4) / TICKS, preis, u)) for j in range(TICKS)]
teppich('regen', 19.5, 22.2, -28, a=30, ein=.4, aus=.6)
for j, a in enumerate(ZT): schlag('zaehler', a, -11 if j < TICKS - 1 else -9, a=[8.595, 32.55, 28.875][j % 3], d=.075, r=[1., .97, 1.03, .99][j % 4], hoch=300, tief=7500, aus=.03, s=.4)

# ==== März: flaches Wasser, Möwen weit weg, Wasser aus dem Eimer (Miniaturzeit 1,0 bis 3,0) ====
M3 = P.M['m03_maerz'][1]; wasser = lambda g=0: teppich('strand', 22.3, 28.4 + g, -20, a=6, ein=.8, aus=.9, tief=4200, verlauf=[(22.3, 0), (26.3 + g, 0), (26.9 + g, -5), (28.4 + g, -7)]); TIMMY or wasser()
MOEWEN = [(22.75, -.4), (25.55, .35)]
for i, (a, pan) in enumerate(MOEWEN): x = rand(hp(lade('moewen', [7.0, 16.9][i], 1.9), 1400, 4), .25, .5); setz(fern(x, 4500, 1.2, .4), a, -15, pan, .2, 'moewen')
x = lade('giessen', .06, 1.75, .9); setz(rand(lp(x, 5000), .12, .7), M3 + 1.12, -16, .15, .2, 'giessen')

# ==== April: fast Stille, ein kurzes Funkrauschen ====
for a, q, d, db in ((28.62, 5.85, 1.25, -16), (30.02, 10.2, .7, -20)): setz(rand(hp(lp(lade('funkrauschen', q, d), 3200, 3), 450, 3), .03, .18), a, db, 0, .2, 'funkrauschen')

# ==== Mai: Wellen und Boot in stiller Bucht, einmal die Ankerkette ====
teppich('bucht_boot', 33.6, 38.3, -19, a=30, ein=.7, aus=.8, hoch=110, tief=5000)
setz(fern(rand(hp(lade('ankerkette', 5.1, 1.25), 180), .1, .5), 2400, .9, .4), 34.35, -16, -.3, .2, 'ankerkette')

# ==== Juni: Grillen in der Hitze ====
teppich('grillen', 38.2, 42.6, -25, a=4, ein=.8, aus=.7, hoch=1500, tief=7500)

# ==== Juli: Stadionjubel bricht beim Einflug los, Konfettikanone; danach Stille mit einem Hauch Wind an den Kerzen ====
J = P.FLUEGE[6][1] - .10; teppich('stadion', J - 1.6, 46.75, -14, a=4.25 - 1.6, ein=.5, aus=1.0, hoch=120, tief=6000, verlauf=[(J - 1.6, 0), (J + .5, 0), (J + 1.3, -4), (46.7, -8)])
schlag('konfetti_knall', J + .06, -4, d=.6, r=.9, hoch=60, tief=7000, hall=.9, nass=.3)
teppich('windstoss', 47.0, 50.4, -29, a=.4, ein=.9, aus=.9, hoch=110, tief=900)

# ==== August: der Propeller der Drohne läuft aus, dann nur Regen; bei der Finsternis staunt weit weg eine Menge ====
x = lade('propeller', 6.0, 2.6); n_ = int(1.9 * SR); tempo = 1.75 - 1.15 * np.linspace(0, 1, n_) ** 1.4; w = np.cumsum(tempo); w = w[w < len(x) - 2]; x = np.stack([np.interp(w, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1); x *= (np.linspace(1, 0, len(x)) ** 1.3)[:, None]; setz(rand(lp(hp(x, 180), 4500), .25, .3), 50.85, -13, .1, .2, 'propeller')
teppich('regen', 50.7, 54.95, -20, a=34, ein=.8, aus=.7, tief=9000)
x = rand(lade('staunen', .85, 2.3), .1, .8); setz(fern(x, 1700, 1.8, .6), 54.75, -16, 0, .3, 'staunen')

# ==== September: drei Stimmzettel gleiten durch den Schlitz und fallen auf den Stapel ====
M9 = P.M['m09_september'][1]
for i, a in enumerate((.65, 2.25, 3.85)): setz(rand(lade('umschlag', [1.42, .03, 2.58][i], .28), .03, .06), M9 + a, -15 - (i == 2) * 3, .05, .06, 'umschlag'); schlag('umschlag', M9 + a + .80, -12 - (i == 2) * 6, a=[1.735, .34, 2.94][i], d=.22, tief=4500)

# ==== Oktober: schwerer Schalter, das dunkle Fach geht an; Menge ohne Worte (drei Stellen übereinander, gedämpft und verhallt); der Rollladen kracht herunter ====
A = P.OKT_AN; schlag('schalter_schwer', A, 1, d=1.6, r=.86, aus=.6); schlag('krieg_schalter', A, -2, a=.60, d=.45, r=.78, tief=5000); schlag('schaltkasten', A, -5, a=KASTEN[2], d=.3, r=.8, tief=6000)
x = sum(lade('menge', a, 5.7) * g for a, g in ((22.0, 1.), (13.2, .8), (31.0, .8))); x = fern(hp(x, 160), 1500, 1.4, .65)[:int(5.7 * SR)]; setz(rand(x, .7, .9), 66.55, -18, name='menge')
L10 = P.M['m10b_laden'][1]; AUF = L10 + 1.95; FALL = .42                                                          # Aufsetzen des Rollladens, Dauer des Falls
x = lade('rolltor', 2.62, .6, 1.12)[:int(FALL * SR)]; x = hp(lp(x, 6500), 100) * (np.linspace(.35, 1, len(x)) ** 1.3)[:, None]; setz(rand(x, .03, .012), AUF - FALL, -7, 0, .1, 'rolltor')
x = hp(lade('gate', 0, 1.1), 60); i = int(np.argmax(np.convolve((x ** 2).sum(1), np.ones(192), 'same'))); x = rand(x[max(0, i - 96):], .002, .05); y = anschlag(lade('klank', 0, .6, .85), .3); m = min(len(x), len(y)); x = x[:m] / np.abs(x).max() + .45 * lp(y[:m], 6000) / np.abs(y).max()      # lautester Augenblick des Schlags genau auf dem Aufsetzen
setz(rand(x * rampe(np.arange(m) / SR, [(0, 0), (.045, 0), (.10, -9), (.5, -18)])[:, None], .001, .3), AUF - .003, 0, 0, .03, 'gate + klank')    # harter Schlag, danach schnell zurück, damit „geplündert“ verständlich bleibt

# ==== November: Fenstergruppe für Fenstergruppe leise umgelegt, von rechts nach links ====
M11 = P.M['m11_november'][1]
for j, q in enumerate(np.linspace(0, 1, 9)): schlag('relais' if j % 2 else 'schaltkasten', M11 + .62 + 1.72 * q, -14, a=0 if j % 2 else KASTEN[j % 7], d=.18, r=[.80, .86, .76, .83][j % 4], pan=.45 - .9 * q, tief=3800, hall=.6, nass=.3)

# ==== Dezember: fernes Horn über dem Hafen ====
teppich('bucht_boot', 77.7, 81.2, -26, a=44, ein=.7, aus=.8, hoch=110, tief=2500)
setz(fern(rand(lade('nebelhorn', .02, 2.1), .12, .7), 650, 2.2, .65), 78.35, -15, .25, .4, 'nebelhorn')

# ==== Platz für die Stimme: solange gesprochen wird, treten alle Geräusche zwischen 1 und 4 kHz um rund 5 dB zurück (im Einstieg nur halb so viel) ====
t = np.arange(N) / SR; ve = ring(lambda q: lp(q, 4), np.abs(vo[:, 0])); da = np.clip(ve / ve.max() * 6, 0, 1) * np.interp(t, [0, 1.15, 1.4, P.DUR], [.5, .5, 1, 1]); fx -= (.45 * da)[:, None] * ring(lambda q: sosfiltfilt(butter(1, [1000, 4000], 'band', fs=SR, output='sos'), q, axis=0), fx)

# ==== Musik ====
# Tempo, Beginn von Takt 0 in der Aufnahme (s), Taktfolge auf dem Ring, Ausgleich einzelner Takte (dB), Anteil über 250 Hz zur Stimme (dB), Verlauf (s im Film ohne Pause, dB)
# „Aero“: Die Schnitte liegen auf der Eins. Der volle Einsatz (Takt 34) fällt auf den WM-Pokal, das Finale (ab 55) beginnt erst mit „Und der Oktober?“ und läuft über die Naht in den Einstieg.
# Nie auf den AfD-Wahlsieg im September legen (Neutralität); Kerzen und der Angriff auf Kuba bekommen keinen Akzent, dort kommt die Musik erst mit der Kamerabewegung zurück.
def hebung(*L):
    """Punkte für rampe(): (von, bis, dB) mit 0,3 s An- und Abstieg"""
    p = [(0, 0)] if L[0][0] > 0 else []
    for a, b, d in L: p += [(a, 0), (a + .3, d), (b - .3, d), (b, 0)]
    return p
# lautere und leisere Stellen, für jedes Stück gleich: Einstieg, Flüge, WM-Pokal (steht auch im Stand vorn), Schluss; Kerzen und Kuba bleiben ohne Akzent
STELLEN = [hebung((-.6, .75, 3), (5.3, 6.75, 4), (15.75, 17.0, 4), (21.8, 22.9, 2.5), (33.3, 34.4, 3.5), (37.95, 38.9, 2.5)), [(41.3, 0), (41.6, 5), (43.2, 5), (43.8, 2.5), (45.5, 2.5), (46.1, 0)], hebung((57.3, 58.7, -4), (65.6, 66.5, 1.5), (74.3, 75.4, 4), (77.5, 78.6, 1), (81.2, 82.5, 3), (84.2, 86.0, 3)),
           [(46.0, 0), (46.4, -2), (50.0, -2), (50.3, -8), (50.9, -8), (51.6, 0), (80.1, 0), (80.4, -5), (80.9, -5), (81.4, 0)]]
STUECK = {
    'aero': (107.0, .186, [*range(64, 70), *range(41, 48), *range(28, 36), *range(47, 64)], {45: 4, 46: 3, 47: 3, 28: 1, 29: 1, 50: 2}, -20.3, STELLEN),
    # „Bone Shaker“: treibende Elektronik; leiser Teil (29 bis 31) beim Wal, Vorspiel (2, 3) bei den Kerzen, stärkster Teil ab „Und der Oktober?“ über die Naht
    'bone': (117.0, .294, [*range(50, 56), *range(24, 32), *range(9, 18), *range(2, 11), *range(40, 50)], {29: 3, 30: 3, 31: 3, 2: 3, 3: 3}, -20.3, [*STELLEN, [(64.6, 0), (64.8, -9), (65.13, -9), (65.35, 0)]]),
    # „Fragment“: ruhiger, moderner Puls; ohne Schlagzeug (60 bis 62) beim Wal, zurückgenommen (36, 37) bei den Kerzen, der Beat setzt bei „Und der Oktober?“ ein
    'fragment': (105.0, .02, [*range(29, 36), *range(44, 47), *range(60, 63), *range(47, 54), 36, 37, *range(14, 29)], {60: 5, 61: 5, 62: 5, 37: 1, **{b: 2 for b in range(14, 20)}, **{b: 1.5 for b in range(44, 54)}}, -20.3, STELLEN),
    # „Displaced“ am Stück, aber mit denselben lauteren Stellen und einem kräftigeren Finale
    'displaced2': (110.0, 0., list(range(16, 55)), {}, -20.8, [*STELLEN, [(0, 2), (5.2, 2), (6.8, 0), (22.0, 0), (22.8, -4), (28.0, -4), (29.0, -2), (32.9, -2), (33.7, 0), (46.3, 0), (47.0, -4), (50.4, -4), (51.6, 0), (65.6, 0), (66.3, 2), (85.1, 2)]]),
    'displaced': (110.0, 0., list(range(16, 55)), {}, -19.5, [[(28.2, 0), (29.0, -2.5), (32.9, -2.5), (33.7, 0), (46.35, 0), (46.95, -5.5), (50.45, -5.5), (51.1, 0)]])}
BPM, EINS, TAKTE, AUSGLEICH, PEGEL, VERLAUF = STUECK[MUSIK]; BAR = 240 / BPM; roh = lade(MUSIK); TN = N / len(TAKTE); X = int(.06 * SR); mu = np.zeros((N + X, 2)); VERSATZ = lambda b: -.062 if MUSIK == 'aero' and b >= 45 else 0; f = N / (len(TAKTE) * BAR * SR)      # f = Dehnung, höchstens 0,2 %
lauf = [(q, b) for q, b in enumerate(TAKTE) if q == 0 or b != TAKTE[q - 1] + 1 or VERSATZ(b) != VERSATZ(b - 1)] + [(len(TAKTE), None)]
for (q, b), (q2, _) in zip(lauf, lauf[1:]):                              # jedes zusammenhängende Stück mit 60 ms Anlauf vor der Eins, gleich laut übergeblendet
    n = round(q2 * TN) - round(q * TN); a = round((EINS + VERSATZ(b) + b * BAR) * SR); m = round(X / f); x = np.pad(roh, ((SR, SR), (0, 0)))[a + SR - m:a + SR + round(n / f)]; x = resample(x, n + X, axis=0)
    w = [10 ** (AUSGLEICH.get(TAKTE[c], 0) / 20) for c in range(q, q2)]; x *= np.interp(np.arange(len(x)) - X, (np.arange(q2 - q) + .5) * TN, w)[:, None]
    k = np.linspace(0, np.pi / 2, X)[:, None]; e = 2 if TAKTE[-1] + 1 == TAKTE[0] else 1      # läuft die Aufnahme über die Naht einfach weiter, addieren sich beide Blenden genau zu 1
    x[:X] *= np.sin(k) ** (e if q == 0 else 1); x[-X:] *= np.cos(k) ** (e if q2 == len(TAKTE) else 1); s0 = round(q * TN); mu[s0:s0 + n + X] += x
    if TAKTE[q2 - 1] == 69: h = round(1.4 * SR); e = a + round(n / f); mu[s0 + n + X:s0 + n + X + h] += roh[e:e + h] * (.7 * np.cos(np.linspace(0, np.pi / 2, h)) ** 2)[:, None]; mu[s0 + n:s0 + n + X] += roh[e - X:e] * .7 * np.sin(k) ** 2      # nach Takt 69 klingt der Schlussakkord der Aufnahme aus
vor = mu[:X].copy(); mu = mu[X:].copy()        # Zeit 0 = die Eins des ersten Takts; der Anlauf davor gehört ans Ende des Rings
mu[-X:] += vor; t = np.arange(N) / SR
mu = ring(lambda q: q - .6 * sosfiltfilt(butter(1, 120, fs=SR, output='sos'), q, axis=0), mu)
g = ring(lambda q: lp(q, 3), 1 - .44 * np.clip(ve / ve.max() * 6, 0, 1)); mu *= g[:, None]                    # sanft ducken, rund 5 dB
if MUSIK != 'displaced': da = np.clip(ring(lambda q: lp(q, 3), ve) / ve.max() * 7, 0, 1); mu -= (.62 * da)[:, None] * ring(lambda q: sosfiltfilt(butter(1, [700, 4200], 'band', fs=SR, output='sos'), q, axis=0), mu)      # solange Tom spricht, treten die Mitten der Musik um bis zu 8 dB zurück
eff = lambda x: np.sqrt(np.mean(hp(x, 250, 4)[an] ** 2)); mu *= eff(vo) / eff(mu) * 10 ** (PEGEL / 20)
for p in VERLAUF: mu *= rampe(t, p)[:, None]
if '--roh' in sys.argv: np.save(os.path.dirname(os.path.abspath(AUS)) + '/musik_roh.npy', mu)

# ==== Pause für die gesungene Zeile: Stimme, Geräusche und Musik rücken ab dem Schnitt um einen Takt nach hinten, die Musik schweigt so lange und kommt auf dem Schlag wieder ====
if TIMMY:
    A = round(SCHNITT * SR); GN = round(PAUSE * SR); u = np.linspace(0, 1, round(.03 * SR))[:, None]
    def luecke(x, ein=.03, aus=.03, A=A):
        a, b = x[:A].copy(), x[A:].copy(); n, m = round(aus * SR), round(ein * SR); a[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None]; b[:m] *= np.sin(np.linspace(0, np.pi / 2, m))[:, None]; return np.concatenate([a, np.zeros((GN, 2)), b])
    # die Musik setzt auf dem Schlag wieder ein, der dem Schnitt am nächsten liegt
    vo, mu = luecke(vo, .004, .02), luecke(mu, .05, .7, A if MUSIK.startswith('displaced') else round(np.ceil(24.6 * SR / (TN / 4)) * TN / 4) - round(.02 * SR)); fx = luecke(fx); N += GN; an = np.concatenate([an[:A], np.zeros(GN, bool), an[A:]]); LISTE = [(a + PAUSE * (a >= SCHNITT), *q) for a, *q in LISTE]
    vorher = fx.copy(); wasser(PAUSE); fx[:] = vorher + (fx - vorher) * (1 - .35 * np.interp(np.arange(N) / SR, [22, 22.6, 27.8, 30.6], [0, 1, 1, 0]))[:, None]
    P.SAETZE = [(a + PAUSE * (a >= SCHNITT - .2), b + PAUSE * (b > SCHNITT + .3)) for a, b in P.SAETZE]
    q = subprocess.run(['ffmpeg', '-v', 'error', '-i', TIMMY, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; lied = np.frombuffer(q, np.float32).reshape(-1, 2).astype(float)
    L0, L1, EINSATZ, AT, LDB = 1.52, 5.3, 2.68, 24.66, 1.0           # Ausschnitt der Aufnahme, erste Silbe in der Aufnahme und im Film (letzte endet 2,20 s später, „Halb“ beginnt bei 26,98), Pegel zur Stimme
    x = lied[int(L0 * SR):int(L1 * SR)]; t0 = AT - (EINSATZ - L0); x = x * rampe(t0 + np.arange(len(x)) / SR, [(t0, -26), (t0 + .5, -10), (AT - .1, 0), (AT, 3), (AT + .92, 3), (AT + 1.08, 0), (AT + 2.17, 0), (AT + 2.34, -13), (AT + 2.7, -30), (t0 + len(x) / SR, -40)])[:, None]
    setz(rand(x, .3, .3), t0, LDB, name='Timmy-Zeile', fen=.4)

# ==== Summe, Lautheit −14 LUFS, Spitze unter −1 dBTP; Begrenzer auf drei Umläufen, der mittlere zählt ====
def ff(y, af):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-f', 'f32le', '-'], input=y.astype(np.float32).tobytes(), capture_output=True, check=True); return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).astype(float), p.stderr.decode()
def lufs(y): s = ff(y, 'ebur128=peak=true')[1].split('Summary:')[1]; return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])
def begrenzt(y, db): return ff(np.concatenate([y, y, y]), f'volume={db}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=70:latency=true,aresample=48000')[0][N:2 * N]
y = vo + fx + mu; db = -14 - lufs(y)[0]
for _ in range(4): m = begrenzt(y, db); I, TP = lufs(m); db += -14 - I
aus = fx * 10 ** (db / 20) if NUR_FX else begrenzt(vo + fx, db) if '--ohne-musik' in sys.argv else begrenzt(y, db); I, TP = lufs(aus); assert len(aus) == N
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'flac', '-sample_fmt', 's32', '-bits_per_raw_sample', '24', AUS], input=aus.astype(np.float32).tobytes(), check=True)

# ==== Messung ====
def pe(x, a, b, w=None): q = (k_(x) ** 2).sum(1)[int(a * SR):int(b * SR)]; return 10 * np.log10(q.mean() + 1e-12)
print(f'{len(aus) / SR:.3f} s  {I:.1f} LUFS  {TP:.1f} dBTP  Verstärkung {db:.1f} dB'); print('Einstieg 0–1,3 s: Effekte', round(pe(fx, 0, 1.3) - pe(vo, 0, 1.3), 1), 'dB zur Stimme'); Q = []
for i, (a, b) in enumerate(P.SAETZE): s, e, m = pe(vo, a, b), pe(fx, a, b), pe(mu, a, b); Q.append(e - s); print(f'Satz {i + 1:2d} {a:6.2f}–{b:5.2f}  Stimme {s + db:6.1f}  Effekte {e - s:6.1f}  Musik {m - s:6.1f}  zusammen {10 * np.log10(10 ** (e / 10) + 10 ** (m / 10)) - s:6.1f}')
print('Effekte im Mittel', round(10 * np.log10((k_(fx) ** 2).sum(1)[an].mean()) - V, 1), 'dB zur Stimme, ab 1,3 s', round(10 * np.log10((k_(fx) ** 2).sum(1)[int(1.3 * SR):][an[int(1.3 * SR):]].mean()) - V, 1), '; Musik über 250 Hz', round(20 * np.log10(eff(mu) / eff(vo)), 1), 'dB')
if '--liste' in sys.argv: [print(f'{a % P.DUR:6.2f}  {d:5.2f} s  {q:6.1f} dB  {n}') for a, d, q, n in sorted(LISTE, key=lambda z: z[0] % P.DUR)]
if '--spuren' in sys.argv: np.savez(os.path.dirname(os.path.abspath(AUS)) + '/spuren.npz', vo=vo * 10 ** (db / 20), fx=fx * 10 ** (db / 20), mu=mu * 10 ** (db / 20), aus=aus)
