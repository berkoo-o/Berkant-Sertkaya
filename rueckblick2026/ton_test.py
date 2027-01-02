# Ton der Stiltests: python ton_test.py <ausgabe.flac>  (Stimme Take 2, je Fach ein „Klack“, flackernder Oktober, Flug, Displaced)
import sys, os, subprocess, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../kit', H + '/blender']
from mix import load, lp, hp, cut, rate, SR; from scipy.io import wavfile; import zeiten as Z
L = 11.35; N = int(L * SR); t = np.arange(N) / SR; fx = np.zeros(N)
def wav(p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_f32le', '/tmp/claude-0/s/292135342584/scratchpad/rb/x.wav'], check=True); return load('/tmp/claude-0/s/292135342584/scratchpad/rb/x.wav')
def add(z, sig, at, g):
    i = int(at * SR); sig = sig[max(0, -i):]; i = max(0, i); j = min(N, i + len(sig)); z[i:j] += g * sig[:j - i]
v = wav(H + '/voice/take2.mp3'); vo = np.zeros(N); add(vo, cut(v, 0, 5.80, .004, .05), 0, .9); add(vo, cut(v, 28.27, 5.42, .01, .08), 5.80, .9)
S = {n: wav(f'{H}/sfx/{n}.wav') for n in ('schalter_schwer', 'klack', 'flackern', 'tief_ki')}
on = lambda x: x[max(0, int(np.argmax(np.abs(x) > .25)) - int(.004 * SR)):]          # bis kurz vor den Anschlag abschneiden
add(fx, on(S['schalter_schwer']), .02, .50)
for i, (nr, a) in enumerate(sorted(Z.AN.items(), key=lambda q: q[1])):
    if a >= 0: add(fx, rate(on(S['klack']), [1., .93, 1.07, .97, 1.04][i % 5]), a, .24 if nr != 10 else .36)
fl = S['flackern']; e = np.convolve(np.abs(fl), np.ones(2400) / 2400, 'same'); k = int(np.argmax(e[:int(8 * SR)])); add(fx, cut(fl, max(0, k / SR - .15), .75, .01, .12), Z.OKT_AUS - .02, .15); add(fx, rate(on(S['schalter_schwer']), .72), Z.OKT_AUS + .36, .20)
s = S['tief_ki']; p = np.argmax(np.convolve(np.abs(s), np.ones(4800) / 4800, 'same')) / SR; add(fx, s, Z.FLUG[0] + .72 - p, .30); add(fx, rate(s, .8), Z.APRIL0 + 2.25 - p / .8, .20)
mu = load(H + '/../wirecard/sfx/epidemic/music_displaced.48k.wav')[:N]; mu = mu - .6 * lp(mu, 120, 2); ve = lp(np.abs(vo), 4); duck = lp(1 - .42 * np.clip(ve / ve.max() * 6, 0, 1), 3)
rms = lambda x: np.sqrt(np.mean(x ** 2)); mu = mu * rms(hp(vo, 250, 4)[np.abs(vo) > 1e-4]) / rms(hp(mu, 250, 4)) * 10 ** (-18.5 / 20) * duck * np.clip(t / .25, 0, 1) * np.clip((L - t) / .5, 0, 1)
y = vo + fx * np.clip((L - t) / .5, 0, 1) + mu; y /= np.abs(y).max() / .9; w = '/tmp/claude-0/s/292135342584/scratchpad/rb/mix.wav'; wavfile.write(w, SR, y.astype(np.float32))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-af', 'volume=' + os.environ.get('DB', '0') + 'dB,alimiter=limit=0.87:level=false:attack=2:release=60', '-ar', '48000', sys.argv[1]], check=True)
q = lambda a, b: 20 * np.log10(rms((fx)[int(a * SR):int(b * SR)]) / rms(vo[int(a * SR):int(b * SR)]) + 1e-9); print('Effekte zu Stimme dB: 0-1.3', round(q(0, 1.3), 1), '4.4-5.2', round(q(4.4, 5.2), 1), '5.8-7', round(q(5.8, 7), 1), 'Musik', round(20 * np.log10(rms(mu) / rms(vo)), 1))
