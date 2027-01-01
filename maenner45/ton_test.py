# Ton der drei Stiltests: Stimme + „Displaced“ + echte Geräusche auf die Bewegungen. python maenner45/ton_test.py → stiltests/bilder/maenner_<n>_ton.mp4
import json, os, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); SR = 48000; L = 7.9; N = round(L * SR)
filt = lambda x, f, a='low', o=2: sosfilt(butter(o, f, a, fs=SR, output='sos'), x)
C = {}
def lade(n, von=0., bis=None):      # Datei, optional Ausschnitt; zurück: Klang (Spitze 1) und Lage der lautesten Stelle in Samples
    k = (n, von, bis)
    if k not in C:
        r, x = wavfile.read(n + '.48k.wav'); x = x.astype(float); x = x.mean(1) if x.ndim > 1 else x
        x = x[round(von * r):round(bis * r) if bis else None]
        if r != SR: x = np.interp(np.arange(int(len(x) * SR / r)) * r / SR, np.arange(len(x)), x)
        f = min(200, len(x) // 8); x[:f] *= np.linspace(0, 1, f); g = min(len(x) // 3, 3000); x[-g:] *= np.linspace(1, 0, g); x /= abs(x).max() + 1e-9
        C[k] = (x, int(np.argmax(np.convolve(x ** 2, np.ones(480) / 480, 'same'))))
    return C[k]
N_, Z, G, O_, U, P = 'neuwahl/sfx/', 'zeichen/sfx/', 'zugewandert/sfx/', 'ohnesteuern/sfx/', 'urlaub2027/sfx/', 'steuern_popup/sfx/'
def rast(t, g=1.): return [(N_ + 'raste3', t, .62 * g), (N_ + 'raste1', t, .42 * g), (N_ + 'tief2', t, .55 * g)]
E = {
 '1_hifi': rast(.27, 1.1) + [(N_ + 'drehknopf', .16, .30, 0, .8), (N_ + 'ringlauf2', .55, .16, 0, .7)] + rast(1.24, .75) + rast(1.68, .75) + rast(2.12, 1.05) + [(N_ + 'zahlrad', 2.95, .40, 0, 1.0), (N_ + 'servo1', 3.0, .22, 0, 1.2)] + [e for i, t in enumerate((3.30, 3.38, 3.46, 3.54, 3.62)) for e in [(N_ + 'raste1', t, .30, 0, None, 1 + .06 * i)]] + [(N_ + 'tief2', 3.46, .5), (Z + 'relais1', 4.05, .22)],
 '2_menschen': [(Z + 'licht1', .07, .75), (N_ + 'tief2', .07, .75), (Z + 'whoosh', .30, .24, 0, 1.2)] + [(Z + 'schalt4', t, .34 - .02 * i) for i, t in enumerate((.10, .24, .38, .52, .67, .83, 1.00, 1.17, 1.32))] + [(Z + 'whoosh', 2.0, .10, 0, 1.2)] + [e for i, t in enumerate((2.78, 2.96, 3.11, 3.24, 3.36)) for e in [(Z + 'licht1', t, .42 - .05 * i, 0, None, 1 + .05 * i), (N_ + 'tief2', t, .55 - .07 * i)]] + [(N_ + 'servo1', 3.3, .14, 0, 1.4), (N_ + 'raste1', 4.35, .24)],
 '3_wahlabend': [(U + 'wisch1', .28, .40), (Z + 'whoosh', .35, .22, 0, 1.1)] + [(Z + 'clicks', t, .16, 0, .3) for t in (.12, .26, .42, .60, .80)] + rast(1.08, .95) + [(U + 'wisch2', 1.62, .34)] + rast(2.14, .95) + [(Z + 'whoosh', 2.75, .26, 0, 1.1)] + [e for i, t in enumerate((3.35, 3.47, 3.59, 3.71, 3.83)) for e in [(O_ + 'pop', t, .40, 0, None, 1 + .08 * i), (P + 'karton1', t, .26)]] + [(N_ + 'tief2', 3.42, .6)],
}
_v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'maenner45/voice/take2.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def stueck(a, b):
    x = _v[round(a * SR):round(b * SR)].copy(); k = 480; x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x
v = np.zeros(N)
for ziel, a, b in ((0., .0, 3.40), (3.45, 9.62, 13.89)):      # „Was wäre, wenn …“ und „Die Union käme auf 34 Prozent, die AfD auf 23“
    x = stueck(a, b); i = round(ziel * SR); x = x[:N - i]; v[i:i + len(x)] += x
hoch = lambda x: filt(x, 250, 'high', 4); an = np.sqrt(np.convolve(v ** 2, np.ones(960) / 960, 'same')); an_ = an > np.percentile(an, 95) * .1; v *= .2 / np.sqrt(np.mean(v[an_] ** 2)); vh = np.sqrt(np.mean(hoch(v)[an_] ** 2))
du = filt(an_.astype(float), 6); r, m = wavfile.read('ohnesteuern/sfx/musik.48k.wav'); m = m.astype(float); m = m.mean(1) if m.ndim > 1 else m; a = round(24 * 240 / 110 * SR); m = m[a:a + N]; m = m - .6 * filt(m, 120); m *= vh * 10 ** (-20 / 20) / np.sqrt(np.mean(hoch(m) ** 2)) * (1 - .35 * du)
t = np.arange(N) / SR; m *= np.clip((L - t) / .35, 0, 1) * np.clip(t / .02, 0, 1)
for n, ev in E.items():
    fx = np.zeros(N + 4 * SR)
    for e in ev:
        f, at, g = e[:3]; x, p = lade(f, e[3] if len(e) > 3 else 0., e[4] if len(e) > 4 else None)
        if len(e) > 5: q = e[5]; x = np.interp(np.arange(int(len(x) / q)) * q, np.arange(len(x)), x); p = int(p / q)
        i = round(at * SR) - p; x = x[-i:] if i < 0 else x; i = max(0, i); x = x[:len(fx) - i]; fx[i:i + len(x)] += g * x
    fx = fx[:N] * np.clip((L - t) / .15, 0, 1); band = filt(filt(fx, 500, 'high'), 4000); fx = fx - .55 * du * band; fx = fx * {'1_hifi': 1.75, '2_menschen': 1.5}.get(n, 1.); y = v + m + 1.12 * fx
    y = np.tanh(y / y.std() * .16 * 1.0); w = f'maenner45/sfx/_{n}.wav'; wavfile.write(w, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    j = subprocess.run(['ffmpeg', '-hide_banner', '-i', w, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; j = json.JSONDecoder().raw_decode(j[j.rindex('{'):])[0]; k = -14 - float(j['input_i'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'stiltests/bilder/maenner_{n}.mp4', '-i', w, '-filter_complex', '[0:v]tpad=stop_mode=clone:stop_duration=3,scale=1080:1920:flags=lanczos[v]', '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-af', f'volume={k}dB,alimiter=limit=0.87:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(L), f'stiltests/bilder/maenner_{n}_ton.mp4'], check=True); os.remove(w)
    # Prüfwert: Abstand Stimme zu Geräuschen im Sprachband, während Tom spricht
    b = lambda x: filt(filt(x, 500, 'high'), 4000); print(n, 'roh', j['input_i'], 'LUFS | Stimme über Geräuschen', round(20 * np.log10(np.sqrt(np.mean(b(v)[an_] ** 2)) / np.sqrt(np.mean(b(1.12 * fx)[an_] ** 2))), 1), 'dB | über Musik', round(20 * np.log10(vh / np.sqrt(np.mean(hoch(m)[an_] ** 2))), 1), 'dB')
