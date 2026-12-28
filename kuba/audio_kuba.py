# Ton „Die USA haben Kuba bombardiert“: nahtlose Schleife, 21 Takte bei 110 BPM = 45,818 s → mix_kuba_music.flac und mix_kuba_nomusic.flac
#   python kuba/audio_kuba.py     Zeiten wie in src/zeit.js. Alles liegt auf einem Ring: Was am Ende ausklingt, klingt am Anfang weiter. Aufnahmen: Epidemic Sound (siehe SOUNDS.md), schon in anderen Projekten geladen.
import os, sys, glob, subprocess, tempfile, numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import minimum_filter1d, uniform_filter1d
D = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(D); SR = 48000; TAKT = 240 / 110; N = round(21 * TAKT * SR); L = N / SR
Q = {os.path.basename(f)[:-8]: f for f in sorted(glob.glob(f'{W}/*/sfx/**/*.48k.wav', recursive=True))}; Q['whoosh'] = f'{W}/paket-test/sfx_epidemic/whoosh.mp3'; CA = {}; WEG = []
def s(k):
    if k not in CA: CA[k] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', Q.get(k, k), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    return CA[k]
flt = lambda x, f, art, n=2: sosfiltfilt(butter(n, f, art, fs=SR, output='sos'), x, axis=0)
def rund(f, x): R = 2 * SR; return f(np.concatenate([x[-R:], x, x[:R]]))[R:R + N]
rms = lambda x, w: np.sqrt(np.maximum(uniform_filter1d((x ** 2).mean(1), int(w * SR), mode='wrap'), 0)); db = lambda v: 10 ** (v / 20)
vo = s(f'{D}/voice/stimme.flac'); vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N].copy(); vo *= .9 / np.abs(vo).max(); VREF = np.percentile(rms(rund(lambda q: flt(q, (200, 8000), 'band'), vo), .05), 90)
fx = np.zeros((N, 2))
def klang(k, t, pegel, d=1.6, ab=0., spitze=False, x=0., tief=None, hoch=None, fi=.004, fo=.4, tempo=1.):
    """k = Aufnahme, t = Zeit des Anschlags (spitze: der lautesten Stelle), pegel = lautestes 50-ms-Stück in dB gegen die Stimme"""
    y = s(k)[int(ab * SR):]; e = rms(y, .02); i = int(np.argmax(e)) if spitze else int(np.argmax(e > .4 * e.max())); a = max(0, i - int((d * .45 if spitze else .02) * SR)); y = y[a:a + int(d * SR)].copy(); vor = (i - a) / SR
    if tempo != 1: j = np.arange(0, len(y) - 1, tempo); y = np.stack([np.interp(j, np.arange(len(y)), y[:, c]) for c in (0, 1)], 1); vor /= tempo
    if tief: y = flt(y, tief, 'low')
    if hoch: y = flt(y, hoch, 'high')
    n = len(y); a, b = int(fi * SR), min(n, int(fo * SR)); y[:a] *= np.linspace(0, 1, a)[:, None]; y[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None]; w = (x + 1) * np.pi / 4; y *= np.array([np.cos(w), np.sin(w)]) * 1.414
    y *= VREF * db(pegel) / max(rms(np.pad(y, ((SR // 10, SR // 10), (0, 0))), .05).max(), 1e-9); np.add.at(fx, (int(round((t - vor) * SR)) + np.arange(n)) % N, y); WEG.append((t % L, k, pegel))
# 1 Karte: Einschläge in Havanna, der große auf „bombardiert“
for t, k, p, d in ((-.16, 'fernknall1', -10, 2.2), (.2, 'knall2', -5, 1.8), (.58, 'fernknall2', -8, 2.0), (1.46, 'knall1', -3, 2.6), (1.8, 'fernknall3', -9, 2.0), (2.2, 'fernknall1', -11, 2.0)): klang(k, t, p, d)
klang('tief1', 1.46, -4, 1.8); klang('swisch1', 2.9, -17, 1.2, spitze=True)
# Kamerafahrten
for t, p in ((5.55, -11), (23.9, -11), (29.6, -12), (37.95, -15), (44.7, -14)): klang('whoosh', t, p, 1.9, spitze=True, fi=.25, fo=.7)
# 2 Hafen: zwei Jets, dann die Bomben
klang('jetnah2', 8.05, -5, 3.6, spitze=True, fi=.6, fo=1.4, x=.15); klang('jetnah5', 8.45, -8, 3.2, spitze=True, fi=.6, fo=1.3, x=-.2)
for t, k, p, x in ((8.9, 'knall2', -9, .1), (9.35, 'knall3', -9, .3), (9.8, 'knall4', -9, .2)): klang(k, t, p, 1.7, x=x)
for i in range(9): klang(('fernknall1', 'knall3', 'fernknall2', 'knall4', 'fernknall3', 'knall2')[i % 6], 11.2 + i * .186, -10 - (i % 3) * 1.5, 1.6, x=.1 + .05 * (i % 5), tempo=1 + .06 * (i % 4))
klang('tief2', 12.72, -7, 1.8)
# 3 und 4 Tafeln
klang('karteschub1', 13.5, -13, .9); klang('klick1', 14.52, -17, .3); klang('klick2', 15.12, -17, .3); klang('karteschub1', 18.35, -13, .9, tempo=.93); klang('stempel1', 19.6, -10, .8); klang('klick1', 21.17, -16, .3); klang('klick2', 22.32, -16, .3)
# 5 Europa, 6 Schalter und Pfeile, 7 Armee
klang('dumpf1', 24.97, -11, .9); klang('dumpf1', 27.57, -11, .9, tempo=.94); klang('karteschub1', 30.05, -16, .8); klang('schalter1', 31.23, -11, .5); klang('swisch2', 34.35, -14, 1.1, spitze=True)
for i, t in enumerate((35.85, 35.98, 36.05, 36.11, 36.19)): klang('swisch3', t + .3, -15, .8, spitze=True, x=(-.3, 0, .1, .3, -.1)[i])
for t, k, p in ((36.40, 'fernknall2', -13), (36.53, 'knall3', -12), (36.66, 'fernknall1', -13), (37.02, 'knall2', -10)): klang(k, t, p, 1.8)
klang('tief1', 36.5, -6, 1.8); klang('dumpf1', 38.02, -12, .9, tempo=.88)
w_ = s('hoehenwind1'); w_ = w_[:N + SR] if len(w_) > N + SR else np.tile(w_, (int(np.ceil((N + SR) / len(w_))), 1))[:N + SR]; b = w_[:N].copy(); r = np.linspace(0, np.pi / 2, SR)[:, None]; b[:SR] = b[:SR] * np.sin(r) + w_[N:N + SR] * np.cos(r); fx += b * VREF * db(-31) / rms(b, .4).mean()
# Musik „Displaced“ (Robert Ruth): Takte der Aufnahme, 23 läuft über die Naht ungeschnitten in 24
mu = s(f'{W}/ohnesteuern/sfx/musik.48k.wav'); F = [24, 25, 26, 27, 28, 29, 20, 21, 22, 23, 40, 21, 42, 43, 44, 47, 48, 49, 21, 22, 23]; X = int(.045 * SR); r = np.linspace(0, np.pi / 2, X)[:, None]; mus = np.zeros((N, 2)); tk = lambda i: round(i * TAKT * SR)
for i, f in enumerate(F):
    a = tk(f); n = tk(i + 1) - tk(i); y = mu[a - X:a + n].copy(); ganz = F[i - 1] == f - 1
    if ganz: y = y[X:]; o = 0
    else: y[:X] *= np.sin(r); o = X
    if F[(i + 1) % 21] != f + 1: z = mu[a + n - X:a + n] * 0; y[-X:] *= np.cos(r)
    np.add.at(mus, (tk(i) - o + np.arange(len(y))) % N, y)
mus = mus + (db(-8) - 1) * rund(lambda q: flt(q, 75, 'low'), mus); ve = np.clip(rms(vo, .12) / VREF / .5, 0, 1); ve = rund(lambda q: flt(q, 3, 'low', 1), ve[:, None]); fe = np.clip(rms(fx, .1) / VREF / .8, 0, 1)[:, None]
h = lambda x: rund(lambda q: flt(q, 250, 'high'), x); mus *= np.sqrt((h(vo)[ve[:, 0] > .5] ** 2).mean()) * db(-20) / np.sqrt((h(mus) ** 2).mean()); mus *= (1 - .42 * ve) * (1 - .25 * fe)
fx_ = fx - rund(lambda q: flt(q, (700, 3200), 'band'), fx) * ve * .45; fx_ *= 1 - .22 * ve          # Platz für die Stimme
def fertig(x, name):
    for _ in range(3):
        p = f'{tempfile.gettempdir()}/kuba_m.wav'; schreib(x, p); o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8').stderr; x = x * db(-14 - float(o.rsplit('I:', 1)[1].split('LUFS')[0])); g = np.minimum(1, .8 / np.maximum(np.abs(x).max(1), 1e-9)); g = uniform_filter1d(minimum_filter1d(g, 481, mode='wrap'), 481, mode='wrap'); x = x * g[:, None]
    schreib(x, f'{D}/{name}'); return x
def schreib(x, p): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *(['-c:a', 'flac', '-sample_fmt', 's32'] if p.endswith('flac') else []), p], input=x.astype(np.float32).tobytes(), check=True)
M = fertig(vo + fx_ + mus, 'mix_kuba_music.flac'); fertig(vo + fx_, 'mix_kuba_nomusic.flac')
band = lambda x: rms(rund(lambda q: flt(q, (500, 4000), 'band'), x), .08); import json; bv, br = band(vo), band(fx_ + mus); eng = sorted((round(20 * np.log10(np.sqrt((bv[int(w['a'] * SR):int(w['b'] * SR)] ** 2).mean()) / np.sqrt((br[int(w['a'] * SR):int(w['b'] * SR)] ** 2).mean())), 1), w['text'], round(w['a'], 1)) for w in json.load(open(f'{D}/voice/worte.json', encoding='utf-8')))
print('engste Wörter (Stimme gegen alles andere, 500–4000 Hz):', eng[:8]); print(f'{N} Samples, Sprung an der Naht {np.abs(M[0] - M[-1]).max():.4f}, üblicher Schritt {np.abs(np.diff(M, axis=0)).mean():.4f}')
