# Ton der drei Stiltests „Böllerverbot“ (6,6 s): python audio_stiltest.py → mix_stiltest_1.flac, _2, _3
# Stimme: Take 2 ab 68,48 s (der wiederholte erste Satz am Ende der Aufnahme = Anfang des Videos).
import os, subprocess, tempfile, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt, sosfilt, resample
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D); SR = 48000; T = 6.6; N = round(T * SR); TMP = tempfile.gettempdir(); VS = 68.48
Q = {k: f'{D}/sfx/soundza/{k}.wav' for k in ('berlin', 'burst', 'whistle', 'fuse', 'kristall', 'schnee', 'schritt', 'stiefel', 'wind')} | {k: f'{R}/kennzeichen/sfx/{k}.48k.wav' for k in ('cloth', 'flaps', 'flicker', 'paper', 'power_up', 'press', 'race_pass', 'rev_cymbal')} | {k: f'{R}/wirecard/sfx/epidemic/{k}.48k.wav' for k in ('boom', 'whoosh', 'pop', 'music_displaced')} | {k: f'{R}/krieg/sfx/{k}.wav' for k in ('explosion_tief', 'klank')} | {'switch': f'{R}/konto/sfx/switch.48k.wav'}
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
BU = lambda b, t, g, i, p=.35, r=1.: (hit(b, 'burst', t, g, .02, .85, r * (1., .92, 1.08, .97)[i % 4], .5, n=i % 3, p=p), hit(b, 'explosion_tief', t, g * .55, .01, .7, 1.25, .5, p=p * .5))

def stil(nr):
    fx, fw = np.zeros((N, 2)), np.zeros((N, 2))           # fw = Feuerwerk, wird gemeinsam dumpf
    if nr == 1:
        for i, (t, g) in enumerate(((.02, .85), (.64, .55), (1.37, .55), (2.27, .55), (3.32, .42), (4.12, .42), (5.02, .42), (5.9, .38))): BU(fw, t, g, i)
        hit(fw, 'whistle', .60, .16, .5, .25, 1., .1, p=.4); lauf(fw, 'berlin', 0, T, .055, 42., .02, .6, h=180); fw = dumpf(fw, .70, 1.05, 850, .62)
        hit(fx, 'cloth', .48, .30, .30, .35, 1., .2); lauf(fx, 'flicker', .30, .62, .075, .2, .22, .22, h=300); hit(fx, 'power_up', .64, .26, .30, .30, 1.3, .2)
        hit(fx, 'stiefel', .95, .80, .01, .45, .86, .2); hit(fx, 'schritt', .955, .45, .01, .5, .9, .2); hit(fx, 'boom', .95, .42, .004, .6, 1.2, .4)
        hit(fx, 'flaps', 1.09, .30, .05, .30, 1.2, .15); hit(fx, 'paper', 1.20, .22, .10, .35, 1.1, .2); lauf(fx, 'wind', .4, T - .4, .020, 6., .9, .6, h=120)
    if nr == 2:
        for i, (t, g) in enumerate(((.02, .85), (.64, .50), (1.32, .55), (2.64, .60), (3.47, .50), (4.22, .50), (5.07, .50), (5.87, .45))): BU(fw, t, g, i)
        lauf(fw, 'berlin', 0, 2.8, .050, 42., .02, .7, h=180); fw = dumpf(fw, 1.95, 2.35, 620, .40)
        for t, g in ((.45, .42), (.95, .85), (1.32, .30)): hit(fx, 'schnee', t, g, .005, .4, .9, .15, p=-.05); hit(fx, 'schritt', t, g * .5, .005, .4, .85, .2)
        hit(fx, 'boom', .95, .40, .004, .6, 1.2, .4); hit(fx, 'flaps', 1.09, .28, .05, .30, 1.1, .15); hit(fx, 'cloth', .60, .16, .25, .3, 1., .2)
        hit(fx, 'whoosh', 2.18, .46, .60, .40, .80, .25); hit(fx, 'race_pass', 2.20, .12, .5, .4, .7, .3, f=1800); hit(fx, 'kristall', 2.33, .40, .004, 1.7, 1.0, 1.1); hit(fx, 'kristall', 2.34, .16, .004, 1.7, .5, 1.1)
    if nr == 3:
        lauf(fw, 'berlin', 0, T, .11, 42., .02, .6, h=260)
        for i, (t, g) in enumerate(((.02, .55), (.42, .34), (1.45, .30), (2.1, .28), (3.0, .22), (4.0, .22), (5.0, .20), (5.8, .20))): BU(fw, t, g, i, .45, 1.25)
        fw = dumpf(fw, 1.0, 1.5, 1500, .60); hit(fx, 'cloth', .24, .30, .08, .3, 1.2, .15); hit(fx, 'whoosh', .55, .50, .30, .30, 1.15, .2, p=.2); hit(fx, 'flaps', .72, .26, .05, .28, 1.3, .12)
        hit(fx, 'explosion_tief', .95, .95, .004, 1.3, .92, .9); hit(fx, 'boom', .95, .70, .004, 1.1, .80, .7); hit(fx, 'stiefel', .95, .50, .006, .4, .72, .2); hit(fx, 'klank', .955, .10, .004, .4, .7, .3); hit(fx, 'power_up', 1.12, .20, .10, .8, .8, .6)
    hit(fx, 'switch', 2.68, .13, .01, .2, 1.15, .12)          # die Zahl springt an
    vo = np.zeros((N, 2)); r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(VS), '-i', f'{D}/voice/take2.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True); add(vo, fade(np.frombuffer(r.stdout, np.float32).astype(float).reshape(-1, 2)[:int(6.5 * SR)], .012, .08), 0); vo = vo / np.abs(vo).max() * .9
    mu = fade(s('music_displaced', 17.4545, 8.)[:N], .01, .45); ve = lp(np.abs(vo).mean(1), 4); ve /= ve.max(); duck = lp(1 - .42 * np.clip(ve * 6, 0, 1), 3)[:, None]; fd = lp(1 - .34 * np.clip(ve * 6, 0, 1), 5)[:, None]; fd[:int(.35 * SR)] = np.maximum(fd[:int(.35 * SR)], .9); mu = mu - .6 * lp(mu, 120); h4 = butter(4, 250, 'high', fs=SR, output='sos'); hoch = lambda x: sosfilt(h4, x, axis=0)
    v_hi = np.sqrt(np.mean(hoch(vo)[np.abs(vo).max(1) > .004] ** 2)); mu = mu * v_hi / np.sqrt(np.mean(hoch(mu) ** 2)) * 10 ** (-20 / 20) * duck; g_ = (fx + fw * .8) * .74 * fd; y = vo + mu + g_
    tmp = f'{TMP}/st{nr}.wav'; wavfile.write(tmp, SR, (y / max(1, np.abs(y).max() / .97)).astype(np.float32)); pre = 'acompressor=threshold=-20dB:ratio=2.2:attack=8:release=150:makeup=1'; G = 0.
    for _ in range(4):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lu = float(r[r.rindex('I:') + 2:].split()[0]); G += -14 - lu
        if abs(lu + 14) < .1: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'{pre},volume={G:.2f}dB,alimiter=limit=0.82:level=false,afade=t=out:st={T - .35:.2f}:d=0.35', '-c:a', 'flac', '-sample_fmt', 's32', f'{D}/mix_stiltest_{nr}.flac'], check=True); os.remove(tmp)
    W = SR // 5; q = lambda x: 20 * np.log10(np.sqrt((x[:N // W * W].mean(1).reshape(-1, W) ** 2).mean(1)) / np.sqrt(np.mean(vo[np.abs(vo).max(1) > .02] ** 2)) + 1e-6); print(nr, round(lu, 1), 'LUFS, Geräusche gegen Stimme je 0,2 s:', ' '.join(f'{v:.0f}' for v in q(g_)))
if __name__ == '__main__': [stil(n) for n in (1, 2, 3)]
