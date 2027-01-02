# Ton der drei Stil-Vorschauen (8,6 s): Tom, leise Musik, Geräusche auf sichtbare Bewegungen. python fuehrerschein/karte_vorschau_ton.py <stil 1|2|3> <stummer clip.mp4> <aus.mp4> <ereignisse.json>
# ereignisse.json = [[sekunde, geräusch, pegel in dB unter der Stimme], …]; Geräusche: schub, leg, schnell, hand, klick, funk (Anfang genau auf der Sekunde), bett: regen, auto (laufen durch)
import sys, json, subprocess, glob, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; D = 'fuehrerschein'; stil, clip, aus, ev = sys.argv[1], sys.argv[2], sys.argv[3], json.load(open(sys.argv[4], encoding='utf-8')); L = 8.6; N = int(L * SR)
def lade(p, a=0, d=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
def f(x, hz, art): return sosfilt(butter(2, hz, art, fs=SR, output='sos'), x, axis=0)
db = lambda v: 10 ** (v / 20); rms = lambda x: np.sqrt(np.mean(x ** 2)) + 1e-9
def laut(x): h = np.sqrt(np.convolve(x.mean(1) ** 2, np.ones(2400) / 2400, 'same')); return np.percentile(h, 95) + 1e-9
DAT = {'schub': 'Games, Misc, Playing Cards, Hand, Slide On Table', 'leg': 'Playing Card, Slide On Table 02', 'schnell': 'Games, Misc, Playing Card, Slide On Table', 'hand': 'Playing Cards, Hand, Slide On Table 02', 'setz': 'Playing Card, Single, Place In Hand', 'klick': 'Flashlight, Torch', 'funk': 'Voices, Futzed', 'regen': 'Rain, Metal, Rain, Car', 'auto': 'Vehicles, Generic By'}
dat = lambda k: 'zeichen3/sfx/regenstahl1.48k.wav' if k == 'regen' else [p for p in glob.glob(f'{D}/sfx/ES_*.wav') if DAT[k] in p][0]
v = np.zeros((N, 2)); s = f(lade(f'{D}/voice/probe_take2.mp3'), 70, 'high'); v[:min(N, len(s))] = s[:N]; lv = laut(v)
huell = np.sqrt(np.convolve(v.mean(1) ** 2, np.ones(4800) / 4800, 'same')); duck = 1 - .42 * np.clip(huell / (lv * .25), 0, 1); duck = np.convolve(duck, np.ones(7200) / 7200, 'same')[:, None]
fx = np.zeros((N, 2))
for t, k, p in ev:
    if k in ('regen', 'auto'): y = lade(dat(k), 3 if k == 'regen' else t, L); y = np.resize(y, (N, 2)); r = np.minimum(1, np.arange(N) / (SR * .25))[:, None]; fx += f(y, 120, 'high') * (lv * db(p) / laut(y)) * r * np.minimum(1, (N - np.arange(N)) / (SR * .3))[:, None]; continue
    y = lade(dat(k)); e = np.abs(y).max(1); i0 = max(0, int(np.argmax(e > e.max() * .08)) - 96); y = y[i0:i0 + int(1.6 * SR)]; y *= lv * db(p) / laut(y); i = int(t * SR); m = min(len(y), N - i)
    if m > 0: fx[i:i + m] += y[:m]
mix = v + fx * duck
mu = glob.glob('zeichen3/sfx/kandidaten/elektro/ES_Last Level*.wav')   # Quizmusik des Kanals (115 BPM), ab Takt 28
if mu: m = lade(mu[0], 28 * 240 / 115, L)[:N]; m = np.resize(m, (N, 2)); m = m - f(m, 90, 'low') * .6; mix += m * (lv * db(-21 if stil != '3' else -20) / laut(m)) * duck * np.minimum(1, (N - np.arange(N)) / (SR * .35))[:, None]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-i', clip, '-map', '1:v', '-map', '0:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-t', str(L), '-movflags', '+faststart', aus], input=(mix / max(1, np.abs(mix).max())).astype(np.float32).tobytes(), check=True)
print(aus, 'Musik' if mu else 'ohne Musik', len(ev), 'Geräusche')
