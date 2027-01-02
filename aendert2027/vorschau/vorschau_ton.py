# Ton der beiden Vorschau-Clips: python3 vorschau_ton.py <1|2> <ausgabe.wav>   (Aufruf aus dem Projektordner)
import subprocess, sys; import numpy as np; from scipy.signal import butter, sosfilt, lfilter
SR = 48000; W = sys.argv[1]; DUR = {'1': 272 / 25, '2': 245 / 25}[W]; N = round(DUR * SR); rg = np.random.default_rng(5)
A, B, K, C = 'aendert2027/', 'fuehrerschein/', 'kennzeichen/sfx/', 'rueckblick2026/sfx/'
def lade(p, a=0., d=None, r=1., af=''):
    f = ([af] if af else []) + ['aresample=48000'] + ([f'asetrate={48000 * r:.0f}', 'aresample=48000'] if r != 1 else [])
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), *(['-t', str(d)] if d else []), '-i', p, '-af', ','.join(f), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, np.float32).reshape(-1, 2).astype(float)
def fi(x, art, f, o=2): return sosfilt(butter(o, f, art, fs=SR, output='sos'), x, axis=0)
def rand(x, e=.002, a=.08): x = x.copy(); n, m = max(1, int(e * SR)), max(1, min(len(x), int(a * SR))); x[:n] *= np.linspace(0, 1, n)[:len(x), None]; x[-m:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, m)))[:, None]; return x
def kw(x): return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0), axis=0)
def laut(x, fen=.05): q = (kw(x) ** 2).sum(1); w = max(1, min(int(fen * SR), len(q) - 1)); c = np.cumsum(np.r_[0, q]); return 10 * np.log10(((c[w:] - c[:-w]) / w).max() + 1e-12)
TO = {'1': .20, '2': .35}[W]; v = lade((A if W == '1' else B) + 'voice/take1.mp3', 0, DUR - TO - .02 if W == '1' else 9.42, af='highpass=f=65,acompressor=threshold=-21dB:ratio=2:attack=8:release=140:knee=4'); v = rand(v, .004, .06); vo = np.zeros((N, 2)); i = round(TO * SR); vo[i:i + len(v)] = v[:N - i]
an = np.abs(vo[:, 0]) > .02; V = 10 * np.log10((kw(vo) ** 2).sum(1)[np.convolve(an, np.ones(2400), 'same') > 0].mean()); fx = np.zeros((N + SR * 4, 2)); AN = []
def setz(x, at, db, pan=0., fen=.05): x = x * 10 ** ((V + db - laut(x, fen)) / 20) * np.array([1 - max(0, pan), 1 + min(0, pan)]); j = round(at * SR); k = max(0, -j); fx[j + k:j + len(x)] += x[k:]; AN.append((round(at, 2), db))
def schlag(p, at, db, d=.5, r=1., pan=0., tief=None, hoch=None, s=.3, a=0., aus=None):
    """der Anschlag der Aufnahme liegt genau auf at"""
    x = lade(p, a, None, r); m = np.abs(x).max(1); i = max(0, int(np.argmax(m > s * m.max())) - 140); x = x[i:i + int(d * SR)]; x = fi(x, 'low', tief) if tief else x; x = fi(x, 'high', hoch) if hoch else x; setz(rand(x, .001, aus or min(.25, len(x) / SR * .6)), at, db, pan, .03)
def zug(mitte, db, d=1.6, tief=900, r=.8):
    x = lade(C + 'weichzug.wav', .4, d * r + .1, r)[:int(d * SR)]; x = fi(fi(x, 'low', tief), 'high', 70); setz(x * (np.sin(np.pi * np.arange(len(x)) / len(x)) ** 2)[:, None], mitte - d / 2, db, 0, .3)
if W == '1':
    JA, LI, R0, R1 = .50, (2.28, 2.60, 2.92), 7.85, 9.50
    x = lade(A + 'sfx/ratsche.wav', 1.2, .5, .62); setz(rand(fi(x, 'low', 5000), .01, .05)[:int(.5 * SR)], 0., -3, 0, .1)                      # die schwere Trommel läuft an
    schlag(A + 'sfx/tor.wav', JA, 5, 1.5, .8, tief=5000, s=.6); schlag('krieg/sfx/klank.wav', JA, 1, .6, .7); schlag('wirecard/sfx/boom.wav', JA, 1, 1.3, 1., tief=400); schlag(C + 'schalter_schwer.wav', JA + .01, -1, .5, .8)
    zug(2.35, -13, 2.0, 700, .7); zug(4.55, -14, 1.9, 900, .8)
    for i, t in enumerate(LI): schlag(C + 'schalter_schwer.wav', t, -5 - i * .5, .6, 1.05 - .05 * i, (i - 1) * .25); schlag(C + 'relais.wav', t + .01, -8, .18, .9, (i - 1) * .25)
    q = lambda u: u * u * (3 - 2 * u); g = np.linspace(0, 1, 4000); Kl = np.interp(np.arange(1, 26) / 25, q(g), g) * (R1 - R0) + R0                # alle zehn Cent ein Klacken, im Takt des Zählers
    for j, t in enumerate(Kl): schlag(C + 'klack.wav', t, -10 if j < 24 else -4, .10, 1.15 + rg.uniform(-.05, .05) + (.1 if j % 10 == 9 else 0), .2 + rg.uniform(-.1, .1), hoch=250, aus=.05)
    x = lade(A + 'sfx/ratsche.wav', 1.4, 1.55, 1.1); w = np.sin(np.pi * np.linspace(0, 1, len(x))) ** .8; setz(x * w[:, None], R0 + .1, -13, .1, .2); schlag('krieg/sfx/klank.wav', R1, -5, .6, 1.); schlag(C + 'schalter_schwer.wav', R1, -5, .5, 1.)
    DB = -17.
else:
    AU = .32
    x = lade(C + 'weichzug.wav', 2.0, .7, 1.)[:int(.42 * SR)]; setz(rand(x * np.linspace(.3, 1, len(x))[:, None] ** 2, .01, .03), -.08, -3, 0, .1)               # Fall der roten 5
    schlag(A + 'sfx/tor.wav', AU, 4, 1.3, .55, tief=1800, s=.6); schlag('wirecard/sfx/boom.wav', AU, 5, 1.6, 1., tief=700); schlag(K + 'wood.48k.wav', AU, -2, .3, .6)
    x = lade(B + 'sfx/verkehr.wav', 14.5, DUR + .6); t = np.arange(len(x)) / SR; x *= 10 ** (np.interp(t, [0, 1.3, 3.9, 5., 7.1, 10], [0, 0, -7, -7, -4, -4]) / 20)[:, None]; setz(rand(fi(x, 'high', 110), .15, .5), 0, -13, 0, .4)
    schlag(K + 'horn.48k.wav', .95, -13, .34, 1.15, .45, tief=5000, aus=.1)                                                                            # ein Auto hupt nach dem Stoß
    zug(2.5, -12, 2.6, 700, .6); zug(6.1, -14, 2.0, 900, .8)
    schlag('wirecard/sfx/boom.wav', 7.12, -7, .5, 1.5, tief=900); schlag(K + 'wood.48k.wav', 7.12, -8, .25, .8)
    for i in range(8): schlag(K + 'wood.48k.wav', 8.35 + .07 * i + .34, -11, .16, 1.0 + .05 * i, (i - 3.5) * .08, hoch=150, aus=.08)
    DB = -17.
m = lade('wirecard/sfx/epidemic/music_displaced.48k.wav', 17.454, DUR + .1)[:N]; m -= fi(m, 'low', 110) * .6; m *= 10 ** ((V + DB - 10 * np.log10((kw(m) ** 2).sum(1).mean())) / 20); m = rand(m, .05, .35)
y = vo + m + fx[:N]; y = rand(y, .002, .12); L = lambda x: -.691 + 10 * np.log10((kw(x) ** 2).sum(1).mean() + 1e-12); y *= 10 ** ((-14 - L(y)) / 20); s = np.abs(y).max()
for _ in range(3): pk = np.abs(y).max(1); g = np.minimum(1, .86 / np.maximum(pk, 1e-9)); w = 480; g = np.array([g[max(0, a - w):a + w].min() for a in range(0, N, 48)]); g = np.interp(np.arange(N), np.arange(0, N, 48), np.convolve(np.pad(g, 10, 'edge'), np.hanning(21) / np.hanning(21).sum(), 'valid')); y *= g[:, None]; y *= 10 ** (min(1.5, -14 - L(y)) / 20)
y = np.clip(y, -.95, .95); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', '48000', '-ac', '2', '-i', '-', sys.argv[2]], input=y.astype(np.float32).tobytes(), check=True)
e = lambda x, a, b: L(x[int(a * SR):int(b * SR)]); print('Lautheit', round(L(y), 1), 'Spitze', round(20 * np.log10(np.abs(y).max()), 1), 'Stimme', round(V, 1)); print('Effekte gegen Stimme je Sekunde', [(round(e(fx[:N], a, a + 1) - (V - .691), 1)) for a in range(int(DUR))]); print('Musik', round(L(m) - V + .691, 1))
