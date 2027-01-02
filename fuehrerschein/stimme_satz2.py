# Tauscht in voice/stimme.flac nur den zweiten Satz („Die letzte Ziffer verrät, …“) gegen take5.mp3 aus. Grund (Nutzer, 02.01.2027): In Take 4 sprang die Stimme hoch und runter und ging am Ende hoch wie bei einer Frage.
# take5 = Hook ohne Audio-Tags gesprochen. „wie viele“ liegt danach auf dem alten Platz, deshalb passen Bild und Untertitel weiter. Aufruf nur einmal, direkt nach kit/stimme_schleife.py: python fuehrerschein/stimme_satz2.py
import json, subprocess, os, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import welch
D = 'fuehrerschein/voice'; SR = 48000
lade = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
NEU = [('Die', 2.04, 2.08), ('letzte', 2.16, 2.4), ('Ziffer', 2.48, 2.8), ('verrät,', 2.92, 3.36), ('wie', 3.48, 3.6), ('viele', 3.64, 3.84), ('du', 3.92, 4.), ('schon', 4.04, 4.16), ('hattest.', 4.24, 4.78)]
VERSATZ = .738; VON, BIS = 1.93, 4.97          # Ausschnitt aus take5, Lage im Film = Zeit + VERSATZ
alt = lade(f'{D}/stimme.flac'); n = lade(f'{D}/take5.mp3'); W = json.load(open(f'{D}/worte.json', encoding='utf-8')); i = next(k for k, w in enumerate(W) if w['text'] == 'Die'); assert [w['text'] for w in W[i:i + 9]] == [w for w, *_ in NEU]
if abs(W[i]['a'] - 2.778) < .001: sys.exit('Satz 2 ist schon getauscht')
laut = lambda x, a, b: np.percentile(np.sqrt(np.convolve(x[round(a * SR):round(b * SR)] ** 2, np.ones(2400) / 2400, 'valid')), 90)
ziel = (laut(alt, .0, 1.9) * laut(alt, 5.96, 8.5)) ** .5          # Pegel zwischen dem Satz davor und dem danach
q = n[round(VON * SR):round(BIS * SR)] * ziel / laut(n, 2.04, 4.8); m = round(.03 * SR); q[:m] *= np.linspace(0, 1, m); q[-m:] *= np.linspace(1, 0, m)
y = alt.copy(); a, b = round(2.5 * SR), round(5.86 * SR); leer = np.ones(b - a) * 0; leer[:m] = np.linspace(1, 0, m); leer[-m:] = np.linspace(0, 1, m); y[a:b] *= leer; p = round((VON + VERSATZ) * SR); y[p:p + len(q)] += q
db = lambda v: 20 * np.log10(v + 1e-12); print('Pegel davor/alt/neu/danach', *(round(db(v), 1) for v in (laut(alt, 0, 1.9), laut(alt, 2.7, 5.55), laut(y, 2.7, 5.55), laut(alt, 5.96, 8.5))), '| an den Schnitten', round(db(np.abs(alt[a - 480:a + 480]).max()), 1), round(db(np.abs(alt[b - 480:b + 480]).max()), 1), '| Spitze', round(db(np.abs(y).max()), 1))
f, P = welch(np.concatenate([alt[:round(1.9 * SR)], alt[round(5.96 * SR):round(12.3 * SR)]]), SR, nperseg=4096); _, Q = welch(q, SR, nperseg=4096); B = [(80, 200), (200, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 14000)]; k = lambda R, u, v: 10 * np.log10(R[(f >= u) & (f < v)].sum()); G = np.array([k(Q, *z) - k(P, *z) for z in B]); print('Klangfarbe neu gegen Nachbarsätze je Band (dB):', *np.round(G - np.median(G), 1))
for j, (w, c, d) in enumerate(NEU): print(f'{w} {c + VERSATZ - W[i + j]["a"]:+.3f}', end=' '); W[i + j].update(a=round(c + VERSATZ, 3), b=round(d + VERSATZ, 3))
S = json.load(open(f'{D}/saetze.json', encoding='utf-8')); S['satz']['ziffer'] = [W[i]['a'], W[i + 8]['b']]; assert len(y) == len(alt)
wavfile.write(f'{D}/_s.wav', SR, (y * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/_s.wav', f'{D}/stimme.flac'], check=True); os.remove(f'{D}/_s.wav')
json.dump(S, open(f'{D}/saetze.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(W, open(f'{D}/worte.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
