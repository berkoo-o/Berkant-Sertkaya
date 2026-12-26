# Ton der drei Stiltests: Stimme + „Displaced“ + echte Geräusche auf die Bewegungen. python nato/ton_test.py [3_karte …] → stiltests/bilder/nato_<n>_ton.mp4
import json, os, sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); SR = 48000; L = 7.6; N = round(L * SR)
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
def ruck(t, g=1.): return [(N_ + 'steinauf1', t, .62 * g), (N_ + 'raste3', t, .50 * g), (N_ + 'tief2', t, .80 * g)]
E = {
 '1_fahnen': [(G + 'rolle1', .30, .30, 0, 2.0), (G + 'stoff3', .25, .55, 0, 1.2), (G + 'stoff7', .95, .42, 0, 1.2), (G + 'kette1', .10, .34, 0, .8), (N_ + 'tief2', .10, .6), (Z + 'whoosh', .55, .22, 0, 1.2), (G + 'haken1', 2.42, .40), (N_ + 'tief2', 2.42, .5), (O_ + 'wind_fahnen', .2, .0) if os.path.exists(O_ + 'wind_fahnen.48k.wav') else (N_ + 'wind2', 1.2, .16, 0, 3.0), (Z + 'whoosh', 3.35, .22, 0, 1.2), (G + 'papier1', 3.95, .42, 0, .8), (G + 'papier3', 5.2, .24, 0, .8), (G + 'papier4', 6.80, .46, 0, .8), (N_ + 'tief2', 6.84, .55)],
 '2_orbit': ruck(.22, 1.0) + [(N_ + 'scheibe3', .55, .24, 0, 1.2), (Z + 'whoosh', .60, .24, 0, 1.2), (N_ + 'glasring', .35, .20, 0, 1.4)] + ruck(1.75, .45) + [(G + 'papier1', 3.50, .36, 0, .8), (Z + 'whoosh', 4.8, .24, 0, 1.5), (G + 'papier3', 5.0, .20, 0, .8), (N_ + 'tief2', 6.72, .6), (Z + 'relais1', 6.72, .30), (N_ + 'glasring', 6.72, .20, 0, 1.2)],
 '3_karte': ruck(.10, 1.1) + [(N_ + 'schiene1', .42, .26, 0, 1.0), (Z + 'whoosh', .45, .22, 0, 1.1)] + ruck(.80, .55) + [(N_ + 'raste1', 1.65, .55), (N_ + 'tief2', 1.65, .5)] + [(G + 'papier1', 3.50, .42, 0, .8), (Z + 'whoosh', 4.7, .20, 0, 1.4), (G + 'papier3', 4.5, .20, 0, .8)] + [(N_ + 'tief2', 6.12, .6), (Z + 'relais1', 6.25, .35), (N_ + 'glasring', 6.30, .16, 0, 1.2)],
}
_v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'nato/voice/take1.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def stueck(a, b):
    x = _v[round(a * SR):round(b * SR)].copy(); k = 480; x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x
v = np.zeros(N)
for ziel, a, b in ((0., 0., 6.72),):      # „Was wäre, wenn Deutschland aus der NATO austritt? Rechtlich würde ein einziges Schreiben nach Washington genügen.“
    x = stueck(a, b); i = round(ziel * SR); x = x[:N - i]; v[i:i + len(x)] += x
hoch = lambda x: filt(x, 250, 'high', 4); an = np.sqrt(np.convolve(v ** 2, np.ones(960) / 960, 'same')); an_ = an > np.percentile(an, 95) * .1; v *= .2 / np.sqrt(np.mean(v[an_] ** 2)); vh = np.sqrt(np.mean(hoch(v)[an_] ** 2))
du = filt(an_.astype(float), 6); r, m = wavfile.read('ohnesteuern/sfx/musik.48k.wav'); m = m.astype(float); m = m.mean(1) if m.ndim > 1 else m; a = round(24 * 240 / 110 * SR); m = m[a:a + N]; m = m - .6 * filt(m, 120); m *= vh * 10 ** (-20 / 20) / np.sqrt(np.mean(hoch(m) ** 2)) * (1 - .35 * du)
t = np.arange(N) / SR; m *= np.clip((L - t) / .35, 0, 1) * np.clip(t / .02, 0, 1)
os.makedirs('nato/sfx', exist_ok=True)
for n, ev in E.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    fx = np.zeros(N + 4 * SR)
    for e in ev:
        f, at, g = e[:3]; x, p = lade(f, e[3] if len(e) > 3 else 0., e[4] if len(e) > 4 else None)
        if len(e) > 5: q = e[5]; x = np.interp(np.arange(int(len(x) / q)) * q, np.arange(len(x)), x); p = int(p / q)
        i = round(at * SR) - p; x = x[-i:] if i < 0 else x; i = max(0, i); x = x[:len(fx) - i]; fx[i:i + len(x)] += g * x
    fx = fx[:N] * np.clip((L - t) / .15, 0, 1); band = filt(filt(fx, 500, 'high'), 4000); fx = fx - .55 * du * band; fx = fx * 1.4; y = v + m + 1.12 * fx
    y = np.tanh(y / y.std() * .16 * 1.0); w = f'nato/sfx/_{n}.wav'; wavfile.write(w, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    j = subprocess.run(['ffmpeg', '-hide_banner', '-i', w, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; j = json.JSONDecoder().raw_decode(j[j.rindex('{'):])[0]; k = -14 - float(j['input_i'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'stiltests/bilder/nato_{n}.mp4', '-i', w, '-filter_complex', '[0:v]tpad=stop_mode=clone:stop_duration=3,scale=1080:1920:flags=lanczos[v]', '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-af', f'volume={k}dB,alimiter=limit=0.87:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(L), f'stiltests/bilder/nato_{n}_ton.mp4'], check=True); os.remove(w)
    # Prüfwert: Abstand Stimme zu Geräuschen im Sprachband, während Tom spricht
    b = lambda x: filt(filt(x, 500, 'high'), 4000); print(n, 'roh', j['input_i'], 'LUFS | Stimme über Geräuschen', round(20 * np.log10(np.sqrt(np.mean(b(v)[an_] ** 2)) / np.sqrt(np.mean(b(1.12 * fx)[an_] ** 2))), 1), 'dB | über Musik', round(20 * np.log10(vh / np.sqrt(np.mean(hoch(m)[an_] ** 2))), 1), 'dB')
