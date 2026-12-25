# Setzt eine neue Gesamtaufnahme (alle Sätze in einem Stück, am Ende der erste Satz noch einmal) auf die Zeiten des fertigen Bildes, ohne Tempo zu ändern.
#   python zeichen/stimme_neu.py <take>   → voice/stimme.flac, voice/saetze.json. Jede Sprechgruppe beginnt genau dort, wo sie bisher begann (Untertitel und Bewegungen passen weiter); nur die Pausen dazwischen ändern sich.
import sys, os, json, subprocess, numpy as np
from scipy.io import wavfile
D = os.path.dirname(os.path.abspath(__file__)) + '/voice'; T = sys.argv[1]; SR = 48000; N = round(29 * 240 / 110 * SR); L = N / SR
lade = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
ALT = f'{D}/stimme_alt.flac'
if not os.path.exists(ALT): os.rename(f'{D}/stimme.flac', ALT)
x = lade(f'{D}/take{T}.mp3'); alt = lade(ALT)[:N]
# Sprechgruppen: (Satz, Beginn bisher laut Wortzeiten); eine Gruppe endet an jeder Pause ab 0,28 s, die auch bisher eine war
G = [('laster', .144), ('x', 4.198), ('x2', 5.92), ('fuenf', 8.608), ('blitz', 12.711), ('volt', 16.122), ('ring', 22.12), ('ring2', 24.92), ('ring3', 26.328), ('karte', 29.18), ('karte2', 32.14), ('knopf', 35.376), ('fuehlen', 39.707), ('pfeil', 44.827), ('saeule', 48.649), ('seltener', 52.978), ('frage', 58.46), ('brennt', 61.59)]
def huelle(y): return np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, 'same')) + 1e-9
def laute(y, ruhe, db=-34):   # [(von, bis)] der Sprechgruppen
    e = huelle(y); an = e > np.percentile(e, 98) * 10 ** (db / 20); p = np.flatnonzero(np.diff(np.concatenate([[0], an.astype(int), [0]]))).reshape(-1, 2).tolist(); r = [p[0]]
    for a, b in p[1:]:
        if a - r[-1][1] < ruhe * SR: r[-1][1] = b
        elif b - a > .05 * SR: r.append([a, b])
    return r
neu = laute(x, .20); print(len(neu), 'Gruppen im Take:', ' '.join(f'{a / SR:.2f}–{b / SR:.2f}' for a, b in neu))
for q in (float(v) for v in sys.argv[2:]):      # weitere Argumente: Sekunden im Take, an denen eine Gruppe an einer kurzen Pause geteilt wird (ruhigste Stelle in ±0,15 s)
    i = next(i for i, (a, b) in enumerate(neu) if a < q * SR < b); e = huelle(x); m = round((q - .15) * SR) + int(np.argmin(e[round((q - .15) * SR):round((q + .15) * SR)])); sw0 = np.percentile(e, 98) * 10 ** (-34 / 20)
    a, b = neu[i]; l = m - int(np.argmax(e[m:a:-1] > sw0)); r = m + int(np.argmax(e[m:b] > sw0)); neu[i:i + 1] = [[a, l], [r, b]]
assert len(neu) == len(G) + 1, f'{len(neu)} Gruppen statt {len(G) + 1}'
quelle = [neu[-1]] + neu[1:-1]; pegel = lambda a, b: 20 * np.log10(np.percentile(huelle(x[a:b]), 85)); mitte = np.median([pegel(a, b) for a, b in quelle]);      # Sätze behutsam auf gleiche Lautheit bringen
ea = huelle(np.concatenate([alt, alt])); sw = np.percentile(ea, 98) * 10 ** (-34 / 20); y = np.zeros(2 * N); lage = {}
for i, ((k, t), (a, b)) in enumerate(zip(G, quelle)):
    j = round((t + L) * SR); q = j - round(.10 * SR); s = q + int(np.argmax(ea[q:q + round(.4 * SR)] > sw)) if k != 'x2' else j      # wirklicher Einsatz in der bisherigen Aufnahme
    vor = round(.05 * SR); nach = round(.16 * SR); a0 = max(0, a - vor); b0 = min(len(x), b + nach); z = x[a0:b0] * 10 ** (np.clip(.75 * (mitte - pegel(a, b)), -3, 2) / 20); r = round(.012 * SR); z[:r] *= np.linspace(0, 1, r); z[-r * 4:] *= np.linspace(1, 0, r * 4) ** 2
    s = max(s, N + round(.055 * SR)) if i == 0 else s; p = (s - (a - a0)) % N; y[p:p + len(z)] += z; lage[k] = (s / SR - L, s / SR - L + (b - a) / SR)
y = y[:N] + y[N:]; y *= 10 ** (-3 / 20) / np.abs(y).max(); wavfile.write(f'{D}/_s.wav', SR, (y * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/_s.wav', f'{D}/stimme.flac'], check=True); os.remove(f'{D}/_s.wav')
K = list(lage); print('\n'.join(f'{k:9s} {a:6.2f}–{b:6.2f}  Pause danach {(lage[K[i + 1]][0] if i + 1 < len(K) else L + lage[K[0]][0]) - b:5.2f}' for i, (k, (a, b)) in enumerate(lage.items())))
S = {}; [S.__setitem__(k.rstrip('23'), [S.get(k.rstrip('23'), [a, b])[0], b]) for k, (a, b) in lage.items()]; json.dump({'takte': 29, 'satz': {k: [round(max(0, a), 3), round(b, 3)] for k, (a, b) in S.items()}}, open(f'{D}/saetze_neu.json', 'w', encoding='utf-8'), ensure_ascii=False)
