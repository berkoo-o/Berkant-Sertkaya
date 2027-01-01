# Ton der Silvester-Bilanz: python3 ton.py <ausgabe.flac> [--nur-effekte] [--ohne-musik] [--liste]
# Stimme Take 1 mit drei zusätzlichen Pausen (plan.PAUSEN), Musik „Displaced“ in 24 Takten, die genau die Länge der Schleife ergeben, echte Geräusche auf jeder sichtbaren Bewegung.
# Alles liegt auf einem Ring: Was über das Ende hinausklingt, läuft am Anfang weiter, deshalb ist die Naht nicht zu hören. Alle Zeiten kommen aus blender/plan.py.
import os, re, subprocess, sys; import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, resample, sosfilt, sosfiltfilt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/blender'); import plan as P
SR = 48000; N = round(P.DUR * SR); AUS = sys.argv[1]; NUR_FX = '--nur-effekte' in sys.argv
QU = {'displaced': '../wirecard/sfx/epidemic/music_displaced.48k.wav', 'klotz': '../kennzeichen/sfx/wood.48k.wav', 'papier': '../kennzeichen/sfx/paper.48k.wav', 'stimme': 'voice/take1.mp3',
      **{n: f'../rueckblick2026/sfx/{n}.wav' for n in ('weichzug', 'tief', 'luftzug', 'windstoss')}}

# ==== Werkzeug (wie im Jahresrückblick) ====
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
v = lade('stimme', af='highpass=f=65,acompressor=threshold=-21dB:ratio=2:attack=8:release=140:knee=4'); teile, a0 = [], 0
for s, p in P.PAUSEN: b0 = round(s * SR); teile += [rand(v[a0:b0], .004, .02), np.zeros((round(p * SR), 2))]; a0 = b0
v = np.concatenate([*teile, rand(v[a0:], .004, .02)]); vo = np.zeros((N, 2)); vo[:min(N, len(v))] = v[:N]; print('Stimme endet', round(len(v) / SR, 2), 'von', round(N / SR, 2))
an = np.abs(lp(np.abs(vo[:, 0]), 12)) > .02; V = 10 * np.log10((k_(vo) ** 2).sum(1)[an].mean()); fx = np.zeros((N, 2)); LISTE = []; Z = np.random.default_rng(7)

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
def sausen(mitte, db, hell=True, r=1., d=.62, pan=0.):
    """kurzer Luftzug, dessen lautester Augenblick genau auf mitte liegt"""
    x = lade('weichzug', 2.62 - d * .72, d * r + .05, r)[:int(d * SR)] if hell else lade('tief', 2.50 - d * .72, d * r + .05, r)[:int(d * SR)]; e = np.abs(x).max(1); m = int(np.argmax(np.convolve(e, np.ones(960) / 960, 'same'))); setz(rand(lp(hp(x, 70), 7000 if hell else 1600), d * .45, d * .22), mitte - m / SR, db, pan, .12, 'sausen')

# ==== Neujahrsmorgen: leise Stadt, ferne Vögel, durchgehend ====
x = lade('morgen', 8, P.DUR + 3); x = hp(x, 120); n_ = 3 * SR; k = np.linspace(0, np.pi / 2, n_)[:, None]; y = x[:N].copy(); y[:n_] = y[:n_] * np.sin(k) + x[N:N + n_] * np.cos(k); setz(y, 0, -25, name='morgen')

# ==== Einstieg: 77 Böller schlagen auf, in den ersten zwei Sekunden kräftig, danach leiser und dünner; je höher der Stapel, desto heller ====
H_ = sorted((P.landung(k, i), k, i) for k, (_, z) in enumerate(P.ORTE) for i in range(z))
for a, k, i in H_:
    db = float(np.interp(a, [-.4, .9, 2.0, 3.2, 4.4], [-1, -4, -9, -12, -14])); pan = (k - 2) * .22
    if a > 1.6 and k == 3 and i % 2: continue
    schlag('karton', a, db, d=.22, r=.92 + .018 * i + Z.uniform(-.03, .03), pan=pan, hoch=70, aus=.12)
    if a < 1.4 or (i % 2 == 0 and k == 4): schlag('klotz', a, db - 5, d=.12, r=1.1 + .02 * i, pan=pan, hoch=200, aus=.06)

# ==== Zahlkarten setzen auf; Umfärben als Hauch ====
for n, a in P.KARTE.items(): schlag('klotz', a, -8, d=.25, r=.85, hoch=120, aus=.1); schlag('karton', a, -11, d=.3, r=1.1, hoch=90)
sausen(P.BLAU + .55, -13, d=.9, r=.9); sausen(P.GELB + .30, -16, d=.6, r=1.1); sausen(P.WEISS + .20, -17, d=.5, r=1.25)

# ==== Löschfahrzeug: deutsches Martinshorn und Motor aus dem Nebel; lautester Augenblick, wenn der Wagen an der Kamera vorbeifährt ====
VORBEI = P.WAGEN[0] + (P.WAGEN[1] - 4.3) / P.WAGEN[2]
x = lade('martinshorn', 0, 3.5, 1.); x = hp(x, 300); t_ = VORBEI - 2.75 + np.arange(len(x)) / SR; x *= rampe(t_, [(VORBEI - 2.75, -15), (VORBEI - 1.2, -8), (VORBEI - .25, 0), (VORBEI + .1, 0), (VORBEI + .75, -13)])[:, None]; setz(fern(rand(x, .5, .45), 6500, 1.1, .3), VORBEI - 2.75, -13, -.12, name='martinshorn')
x = lade('lkw', 8.0 - 2.4, 4.2); x *= rampe(np.arange(len(x)) / SR, [(0, -14), (1.6, -5), (2.4, 0), (3.0, -5), (4.2, -16)])[:, None]; setz(rand(hp(x, 70), .8, .9), VORBEI - 2.4, -12, -.1, name='lkw')

# ==== Uhr aus 60 Böllern; der Zeiger läuft auf 25, alle fünf Sekunden ein Ticken ====
for i in range(0, 60, 2): a = P.RING0 + .0085 * i + .02; schlag('karton', a, -12, d=.16, r=1.25 + Z.uniform(-.06, .06), pan=.3 * np.cos(np.pi / 2 - 2 * np.pi * i / 60), hoch=140, aus=.08)
schlag('klotz', P.RING0 + .68, -10, d=.2, r=1.2)
for j in range(6): schlag('tick', P.ZEIGER[0] + (P.ZEIGER[1] - P.ZEIGER[0]) * j / 5, -7 if j < 5 else -4, d=.12, r=.9 if j % 2 else 1., hoch=200, aus=.06)

# ==== 409 Handschellen fallen reihenweise ====
for re_ in range(25):
    a = P.CUFF[0] + P.CUFF[1] * (re_ / 24) ** .9 + .05; schlag('schelle', a, -8 - 6 * re_ / 24, a=.14, d=.20, r=[1., 1.12, .92, 1.06, .97][re_ % 5], pan=[-.3, .2, 0, .35, -.15][re_ % 5], tief=9000 - 200 * re_, aus=.1, hall=.35, nass=.2)
x = lade('ketten', 16.4, 2.6); setz(rand(lp(hp(x, 250), 7500), .1, .9), P.CUFF[0], -15, name='ketten')

# ==== Vergleich mit dem Vorjahr: zwei Stapel wachsen ====
for i in range(18):
    for k in (0, 1):
        if k and i >= 16: continue
        schlag('karton', P.VGL + P.VGL_TAKT * i + .04 * k, -10 - 5 * i / 18, d=.18, r=.95 + .025 * i, pan=(-.25, .25)[k], hoch=90, aus=.1)
for k, n in enumerate((18, 16)): schlag('klotz', P.VGL + P.VGL_TAKT * n + .18 + .1 * k, -9, d=.25, r=.85, pan=(-.25, .25)[k], hoch=120, aus=.1)

# ==== Kamerafahrten zwischen den Stationen: sehr weiche Züge; am Schluss zieht es in den Anfang hinein ====
for a, db, d in ((19.75, -15, 1.4), (28.55, -17, 1.6), (34.2, -19, 1.5), (39.95, -20, 1.0), (43.35, -18, 1.1)): zug(a, db, d)
sausen(51.25, -10, hell=False, d=1.0, r=.9); sausen(51.75, -12, d=.9, r=.85)

# ==== Platz für die Stimme: solange gesprochen wird, treten die Geräusche zwischen 1 und 4 kHz zurück (im Einstieg nur halb so viel) ====
t = np.arange(N) / SR; ve = ring(lambda q: lp(q, 4), np.abs(vo[:, 0])); da = np.clip(ve / ve.max() * 6, 0, 1) * np.interp(t, [0, 1.3, 1.8, P.DUR], [.5, .5, 1, 1]); fx -= (.45 * da)[:, None] * ring(lambda q: sosfiltfilt(butter(1, [1000, 4000], 'band', fs=SR, output='sos'), q, axis=0), fx)

# ==== Musik „Displaced“, Takt 24 bis 47: 24 Takte bei 110 BPM = 52,36 s; bei den Toten und den Kindern tritt sie weit zurück ====
BAR = 240 / 110 * SR; roh = lade('displaced', 24 * 240 / 110 - .06, N / SR + .2); X = int(.06 * SR); mu = np.zeros((N, 2)); q_ = np.linspace(0, np.pi / 2, X)[:, None]; mu[:] = roh[X:X + N]; mu[-X:] = mu[-X:] * np.cos(q_) + roh[:X] * np.sin(q_)
mu = ring(lambda q: q - .6 * sosfiltfilt(butter(1, 120, fs=SR, output='sos'), q, axis=0), mu); mu *= ring(lambda q: lp(q, 3), 1 - .44 * np.clip(ve / ve.max() * 6, 0, 1))[:, None]
eff = lambda x: np.sqrt(np.mean(hp(x, 250, 4)[an] ** 2)); mu *= eff(vo) / eff(mu) * 10 ** (-19.5 / 20)
mu *= rampe(t, [(0, 1.5), (4.6, 1.5), (5.2, 0), (27.9, 0), (28.9, -8), (42.9, -8), (43.6, 0), (47.3, 0), (47.7, 1), (P.DUR, 1.5)])[:, None]

# ==== Summe, Lautheit −14 LUFS, Spitze unter −1 dBTP; Begrenzer auf drei Umläufen, der mittlere zählt ====
def ff(y, af):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-f', 'f32le', '-'], input=y.astype(np.float32).tobytes(), capture_output=True, check=True); return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).astype(float), p.stderr.decode()
def lufs(y): s = ff(y, 'ebur128=peak=true')[1].split('Summary:')[1]; return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])
def begrenzt(y, db): return ff(np.concatenate([y, y, y]), f'volume={db}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=70:latency=true,aresample=48000')[0][N:2 * N]
y = vo + fx + mu; db = -14 - lufs(y)[0]
for _ in range(4): m = begrenzt(y, db); I, TP = lufs(m); db += -14 - I
aus = fx * 10 ** (db / 20) if NUR_FX else begrenzt(vo + fx, db) if '--ohne-musik' in sys.argv else begrenzt(y, db); I, TP = lufs(aus); assert len(aus) == N
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'flac', '-sample_fmt', 's32', '-bits_per_raw_sample', '24', AUS], input=aus.astype(np.float32).tobytes(), check=True)
def pe(x, a, b): q = (k_(x) ** 2).sum(1)[int(a * SR):int(b * SR)]; return 10 * np.log10(q.mean() + 1e-12)
print(f'{len(aus) / SR:.3f} s  {I:.1f} LUFS  {TP:.1f} dBTP  Verstärkung {db:.1f} dB')
for n, a, b in (('Einstieg', .1, 1.3), ('Böller', 1.3, 4.3), ('77', 5.4, 7.3), ('Orte', 7.4, 14.4), ('Polizei', 14.5, 19.1), ('Feuerwehr', 19.4, 22.7), ('25 Sekunden', 22.8, 25.3), ('409', 25.4, 28.0), ('Tote', 28.9, 33.4), ('Lübeck', 34.2, 39.5), ('Unna', 39.8, 42.8), ('Vergleich', 43.6, 47.1), ('Frage', 47.7, 52.2)):
    s, e, m = pe(vo, a, b), pe(fx, a, b), pe(mu, a, b); print(f'{n:12s} Stimme {s + db:6.1f}  Effekte {e - s:6.1f}  Musik {m - s:6.1f}')
if '--liste' in sys.argv: [print(f'{a % P.DUR:6.2f}  {d:5.2f} s  {q:6.1f} dB  {n}') for a, d, q, n in sorted(LISTE, key=lambda z: z[0] % P.DUR)]
