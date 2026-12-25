# Ton der 2D-Stiltests: Stimme + „Displaced“ + echte Geräusche auf die gemeldeten Bewegungen. python urlaub2027/ton_test.py → stiltests/bilder/urlaub_<n>_ton.mp4
import json, os, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); SR = 48000; L = 9.2; N = round(L * SR)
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
U, P, O_, W, Z, V = 'urlaub2027/sfx/', 'steuern_popup/sfx/', 'ohnesteuern/sfx/', 'neuwahl/sfx/', 'zeichen/sfx/', 'zugewandert/sfx/'
def schlag(t, g=1., h='karton1'): return [(P + h, t, .5 * g), (W + 'tief2', t, .55 * g), (O_ + 'platte1', t, .22 * g)]
def klack(t, g=1.): return [(Z + 'clicks', t, .30 * g, 0, .3)]
def wisch(t, g=1., n=1): return [(U + f'wisch{n}', t, .34 * g), (Z + 'whoosh', t, .20 * g, 0, 1.0)]
E = {
 '4_plakat': [(U + 'schere2', .10, .34), (U + 'schere3', .22, .30), (U + 'schere1', .38, .30)] + [e for t, h in ((.80, 'karton1'), (.85, 'karton4'), (.89, 'karton2'), (.94, 'karton1')) for e in [(P + h, t, .52), (O_ + 'platte2', t, .20)]] + [(W + 'tief2', .80, .75), (P + 'riss2', .92, .34, 0, 1.2)]
    + wisch(2.66, .9, 1) + schlag(3.34, 1.1, 'zu1') + wisch(3.86, .8, 2) + schlag(4.24, 1.1, 'zu3') + wisch(4.90, .8, 1) + schlag(5.19, 1.1) + schlag(5.56, 1., 'karton4') + schlag(6.48, .5) + schlag(6.86, .9) + klack(6.88) + schlag(7.18, .9, 'karton4') + klack(7.20) + schlag(8.21, 1.2, 'zu1') + [(W + 'riegel2', 8.36, .5, 0, .9), (P + 'karton1', 8.68, .18), (P + 'karton2', 8.84, .16)],
 '5_app': [e for t in (.12, .25, .37, .45) for e in klack(t, .8)] + [(O_ + 'pop', .74 + i * .04, .5, 0, None, 1 + .12 * i) for i in range(4)] + [(W + 'tief2', .76, .5), (U + 'wisch2', .80, .3)] + [e for t in (1.15, 1.21, 1.26, 1.32) for e in klack(t, 1.)] + [(P + 'karton4', 1.33, .28), (U + 'abgelehnt', 1.86, .26)]
    + wisch(2.72, .9, 1) + [(W + 'raste1', 3.30, .42), (W + 'tief2', 3.30, .55), (O_ + 'platte2', 3.30, .2)] + wisch(4.04, .8, 2) + [(W + 'raste1', 4.28, .42), (W + 'tief2', 4.28, .55), (O_ + 'platte2', 4.28, .2)] + wisch(5.12, .8, 1) + [(W + 'raste1', 5.46, .42), (W + 'tief2', 5.46, .55), (O_ + 'platte2', 5.46, .2), (W + 'raste1', 5.80, .40, 0, None, 1.12), (W + 'tief2', 5.80, .4)]
    + wisch(6.55, .7, 1) + [(O_ + 'rieseln1', 7.2, .20, 35.6, 36.7)] + schlag(8.16, 1.15) + klack(8.18),
 '6_panorama': [(Z + 'whoosh', .12, .20, 0, 1.), (U + 'schere1', .30, .30), (U + 'schere3', .52, .30), (P + 'riss2', .76, .42, 0, 1.2), (U + 'wisch2', .84, .34)] + schlag(.99, 1.) + schlag(1.10, .7, 'karton4') + [(O_ + 'tauben1', 1.35, .20, 0, 1.4)] + [e for t in (1.28, 1.35, 1.42, 1.49) for e in klack(t, .5)]
    + wisch(2.78, 1.1, 1) + schlag(3.56, .6) + wisch(3.94, .9, 2) + schlag(4.68, .6) + wisch(5.10, .8, 1) + wisch(6.32, .9, 2) + [(U + 'platsch', 6.78, .42), (U + 'tauchen', 7.1, .26), (U + 'unterwasser1', 7.00, .42), (U + 'unterwasser3', 7.26, .38), (U + 'unterwasser1', 7.52, .38, 0, None, 1.08), (U + 'unterwasser3', 7.78, .36)] + schlag(8.20, 1., 'zu1') + klack(8.22),
}
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'urlaub2027/voice/test_stimme.flac', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)[:N]; v = np.pad(v, (0, N - len(v)))
hoch = lambda x: filt(x, 250, 'high', 4); an = np.sqrt(np.convolve(v ** 2, np.ones(960) / 960, 'same')); an_ = an > np.percentile(an, 95) * .1; v *= .2 / np.sqrt(np.mean(v[an_] ** 2)); vh = np.sqrt(np.mean(hoch(v)[an_] ** 2))
du = filt(an_.astype(float), 6); r, m = wavfile.read('ohnesteuern/sfx/musik.48k.wav'); m = m.astype(float); m = m.mean(1) if m.ndim > 1 else m; a = round(24 * 240 / 110 * SR); m = m[a:a + N]; m = m - .6 * filt(m, 120); m *= vh * 10 ** (-20 / 20) / np.sqrt(np.mean(hoch(m) ** 2)) * (1 - .35 * du)
t = np.arange(N) / SR; m *= np.clip((L - t) / .35, 0, 1) * np.clip(t / .02, 0, 1)
for n, ev in E.items():
    fx = np.zeros(N + 4 * SR)
    for e in ev:
        f, at, g = e[:3]; x, p = lade(f, e[3] if len(e) > 3 else 0., e[4] if len(e) > 4 else None)
        if len(e) > 5: q = e[5]; x = np.interp(np.arange(int(len(x) / q)) * q, np.arange(len(x)), x); p = int(p / q)
        i = round(at * SR) - p; x = x[-i:] if i < 0 else x; i = max(0, i); x = x[:len(fx) - i]; fx[i:i + len(x)] += g * x
    fx = fx[:N] * np.clip((L - t) / .15, 0, 1); band = filt(filt(fx, 500, 'high'), 4000); fx = fx - .55 * du * band; y = v + m + 1.12 * fx
    y = np.tanh(y / y.std() * .16 * 1.0); w = f'urlaub2027/sfx/_{n}.wav'; wavfile.write(w, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    j = subprocess.run(['ffmpeg', '-hide_banner', '-i', w, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr; j = json.JSONDecoder().raw_decode(j[j.rindex('{'):])[0]; k = -14 - float(j['input_i'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'stiltests/bilder/urlaub_{n}.mp4', '-i', w, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-af', f'volume={k}dB,alimiter=limit=0.87:level=false', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(L), f'stiltests/bilder/urlaub_{n}_ton.mp4'], check=True); os.remove(w)
    # Prüfwert: Abstand Stimme zu Geräuschen im Sprachband, während Tom spricht
    b = lambda x: filt(filt(x, 500, 'high'), 4000); print(n, 'roh', j['input_i'], 'LUFS | Stimme über Geräuschen', round(20 * np.log10(np.sqrt(np.mean(b(v)[an_] ** 2)) / np.sqrt(np.mean(b(1.12 * fx)[an_] ** 2))), 1), 'dB | über Musik', round(20 * np.log10(vh / np.sqrt(np.mean(hoch(m)[an_] ** 2))), 1), 'dB')
