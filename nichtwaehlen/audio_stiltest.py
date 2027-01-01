# Ton der drei Stiltests „Nichtwählen“ (9,4 s): python audio_stiltest.py [1|2|3] → mix_stiltest_1.flac, _2, _3
# Stimme: Take 2 ab 0,0 s (dieselben Zeiten wie voice/words_take2.json). Geräusche siehe SOUNDS.md.
import os, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); SR = 48000; T = 9.4; N = round(T * SR); TMP = tempfile.gettempdir(); VS = 0.
Q = {k: f'{D}/sfx/soundza/{k}.wav' for k in ('holzfall', 'kasse_auf', 'kasse_ding', 'kugeln', 'laufen_holz', 'rollen', 'seil', 'wueste', 'zaehler')} | {k: f'{R}/kennzeichen/sfx/{k}.48k.wav' for k in ('cloth', 'flaps', 'paper', 'press', 'wood', 'power_up', 'rev_cymbal')} | {k: f'{R}/wirecard/sfx/epidemic/{k}.48k.wav' for k in ('boom', 'whoosh', 'pop', 'clicks', 'music_displaced')} | {k: f'{R}/israel/sfx/epidemic/{k}.48k.wav' for k in ('coins_stack', 'coin_drop', 'creak', 'stamp')} | {k: f'{R}/krieg/sfx/{k}.wav' for k in ('explosion_tief', 'klank', 'steine')} | {k: f'{R}/boeller/sfx/soundza/{k}.wav' for k in ('wind', 'stiefel')} | {'switch': f'{R}/konto/sfx/switch.48k.wav', 'coins': f'{R}/konto/sfx/coins.48k.wav'}
CA = {}
def s(k, a=0., d=40.):
    if (k, a, d) not in CA: r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', Q[k], '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); CA[k, a, d] = np.frombuffer(r.stdout, np.float32).astype(float).reshape(-1, 2)
    return CA[k, a, d]
lp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'low', fs=SR, output='sos'), x, axis=0); hp = lambda x, f, n=2: sosfiltfilt(butter(n, f, 'high', fs=SR, output='sos'), x, axis=0)
def fade(x, fi, fo): x = x.copy(); a, b = min(len(x), max(1, int(fi * SR))), min(len(x), max(1, int(fo * SR))); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; return x
def pan(x, p):
    if p == 0: return x
    m = x.mean(1); w = (p + 1) * np.pi / 4; return np.stack([m * np.cos(w), m * np.sin(w)], 1) * 1.2
tempo = lambda x, r: x if r == 1 else resample(x, int(len(x) / r), axis=0)
def add(b, x, t):
    i = round(t * SR); a = max(0, -i); x = x[a:]; i += a; x = x[:max(0, N - i)]; b[i:i + len(x)] += x
def hit(b, k, t, g, vor=.03, nach=.5, r=1., fo=.15, a=0., n=0, f=None, h=None, p=0., d=40.):
    """lauteste Stelle der Aufnahme (n = nächstlautere) genau auf t; g = Spitzenpegel, r = Tonhöhe, f/h = Tief-/Hochpass, p = Seite"""
    x = s(k, a, d); e = np.convolve(np.abs(x).mean(1), np.ones(240) / 240, 'same')
    for _ in range(n): i = int(np.argmax(e)); e[max(0, i - int(.35 * SR)):i + int(.35 * SR)] = 0
    i = int(np.argmax(e)); j = max(0, i - int(vor * SR)); y = tempo(x[j:i + int(nach * SR)], r); y = lp(y, f) if f else y; y = hp(y, h) if h else y; y = fade(pan(y, p), .003, fo); y *= g / (np.abs(y).max() + 1e-9); add(b, y, t - (i - j) / SR / r)
def lauf(b, k, t, d, g, a=0., fi=.15, fo=.25, f=None, h=None, r=1., p=0., env=None):
    x = tempo(s(k, a, d * r + 1), r)[:int(d * SR)]; x = lp(x, f) if f else x; x = hp(x, h) if h else x; x = pan(x, p); x = fade(x / (np.sqrt((x ** 2).mean()) + 1e-9) * g, fi, fo)
    if env: x *= np.interp(np.arange(len(x)) / SR, [q[0] for q in env], [q[1] for q in env])[:, None]
    add(b, x, t)
def dumpf(x, t0, t1, f, g):
    """ab t0 bis t1 wird der Klang dumpf und leise (jenseits der Grenze, hinter dem Glas)"""
    k = np.clip((np.arange(len(x)) / SR - t0) / (t1 - t0), 0, 1)[:, None]; return x * (1 - k) + lp(x, f) * k * g

def stil(nr):
    fx = np.zeros((N, 2)); H = lambda *a, **k: hit(fx, *a, **k); W = lambda *a, **k: lauf(fx, *a, **k)
    if nr == 1:                                                       # Das Sofa
        H('whoosh', .20, .34, .20, .12, 1.25, .08); H('explosion_tief', .30, .62, .004, .55, 1.05, .45); H('wood', .30, .66, .01, .30, .70, .2); H('paper', .33, .40, .02, .40, .85, .2); H('cloth', .42, .22, .05, .35, 1., .2); H('klank', .52, .07, .004, .5, 1.5, .3, h=600)
        H('creak', 3.62, .24, .20, .5, .8, .2)
        for k, (t, p) in enumerate(((4.22, 0.), (4.30, -.6), (4.36, .6))): H('holzfall', t, .52 if k == 0 else .36, .01, .55, .8 + .08 * k, .3, n=k, p=p); H('explosion_tief', t, .30, .004, .7, 1.2, .4, p=p * .5)
        W('wueste', 4.0, T - 4.0, .040, 20., .5, .3); H('whoosh', 5.45, .22, .45, .7, .72, .4)
        for k in range(9): H('flaps', 5.55 + .15 * k, .10 - .006 * k, .03, .2, 1.2 + .05 * (k % 4), .1, p=(-1) ** k * .5)
        H('flaps', 8.28, .34, .04, .3, .9, .12); H('kasse_ding', 8.31, .30, .01, 1.0, 1., .6)
    if nr == 2:                                                       # Die Kugelbahn
        W('rollen', 0., 2.2, .13, .5, .02, .06, r=1.25); H('klank', .02, .20, .004, .3, 1.6, .2); H('switch', 1.30, .55, .01, .25, .9, .1); H('klank', 1.31, .16, .004, .4, 1.9, .25, h=500)
        H('wood', 2.02, .30, .01, .2, 1.4, .1); H('coin_drop', 2.26, .30, .02, .5, 1., .2); H('kasse_ding', 2.55, .60, .01, 1.6, 1., .8); H('kasse_auf', 2.55, .45, .05, .7, 1., .25); H('coins', 2.66, .30, .02, .8, 1., .3); H('explosion_tief', 2.56, .30, .004, .5, 1.4, .3)
        W('rollen', 3.7, 3.6, .060, .5, .5, .5, r=.8); W('kugeln', 4.2, 3.0, .050, 1.6, .5, .5, h=300); W('zaehler', 5.38, 1.25, .10, 2., .02, .05, r=1.6); H('switch', 6.62, .30, .01, .25, 1.1, .1)
        H('switch', 8.29, .32, .01, .2, 1., .1); H('kasse_ding', 8.32, .42, .01, 1.0, 1.12, .6)
    if nr == 3:                                                       # Die Hängebrücke
        W('laufen_holz', 0., .85, .17, .35, .01, .05); H('stiefel', .95, .55, .01, .45, .8, .2); H('creak', 1.02, .34, .03, .9, .7, .3); H('seil', 1.15, .30, .10, 1.2, .8, .4); H('wood', 1.05, .24, .01, .25, 1.6, .15); W('wind', 0., 4.2, .030, 6., .1, .6, h=120)
        H('cloth', 2.05, .22, .1, .25, 1.2, .1); H('flaps', 2.18, .42, .03, .35, .8, .15); H('explosion_tief', 2.18, .28, .004, .6, 1.4, .4); H('seil', 2.35, .18, .05, .7, 1.1, .3)
        H('whoosh', 3.95, .40, .55, .55, .75, .35); W('wueste', 4.2, T - 4.2, .040, 30., .7, .3); W('wind', 4.0, T - 4.0, .018, 12., .5, .4, h=120)
        for k in range(8): H('flaps', 5.6 + .17 * k, .08, .03, .2, 1.3 + .06 * (k % 3), .1, p=(-1) ** k * .6)
        H('whoosh', 8.22, .24, .12, .25, 1.2, .15); H('flaps', 8.32, .30, .04, .3, .9, .12); H('kasse_ding', 8.34, .28, .01, 1.0, 1., .6)
    vo = np.zeros((N, 2)); r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(VS), '-i', f'{D}/voice/take2.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); add(vo, fade(np.frombuffer(r.stdout, np.float32).astype(float).reshape(-1, 2)[:int(9.36 * SR)], .012, .08), 0); vo = vo / np.abs(vo).max() * .9
    mu = fade(s('music_displaced', 17.4545, 11.)[:N], .01, .45); ve = lp(np.abs(vo).mean(1), 4); ve /= ve.max(); duck = lp(1 - .42 * np.clip(ve * 6, 0, 1), 3)[:, None]; fd = lp(1 - .34 * np.clip(ve * 6, 0, 1), 5)[:, None]; fd[:int(.35 * SR)] = np.maximum(fd[:int(.35 * SR)], .9); mu = mu - .6 * lp(mu, 120); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
    v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mu = mu * v_hi / np.sqrt(np.mean(hoch(mu) ** 2)) * 10 ** (-20 / 20) * duck; g_ = fx * .74 * fd; y = vo + mu + g_
    tmp = f'{TMP}/st{nr}.wav'; wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.
    for _ in range(4):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); G += -14 - lu
        if abs(lu + 14) < .1: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,afade=t=out:st={T - .35:.2f}:d=0.35', '-c:a', 'flac', '-sample_fmt', 's32', f'{D}/mix_stiltest_{nr}.flac'], check=True); os.remove(tmp)
    W = SR // 5; q = lambda x: 20 * np.log10(np.sqrt((x[:N // W * W].mean(1).reshape(-1, W) ** 2).mean(1)) / np.sqrt(np.mean(vo[np.abs(vo).max(1) > .02] ** 2)) + 1e-6); print(nr, round(lu, 1), 'LUFS, Geräusche gegen Stimme je 0,2 s:', ' '.join(f'{v:.0f}' for v in q(g_)))
if __name__ == '__main__': import sys; [stil(int(n)) for n in (sys.argv[1:] or (1, 2, 3))]
