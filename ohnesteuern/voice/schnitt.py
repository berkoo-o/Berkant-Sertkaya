# schneidet Toms Take 2 zur nahtlosen Schleife: der letzte gesprochene Satz („… ab morgen zahlst du …“) kommt an den Anfang, an den Einstürzen wird Ruhe eingefügt
#   python schnitt.py → stimme.flac (Beginn bei t = 0, genau L lang), saetze.json (Zeiten der Sätze für ../blender/zeit.py), worte.json (jedes Wort in Videozeit)
import json, re, subprocess, os, numpy as np
from scipy.io import wavfile
D = os.path.dirname(os.path.abspath(__file__)); SR = 48000; TAKTE = 31; L = TAKTE * 240 / 110; N = round(L * SR)
W = [w for w in json.load(open(f'{D}/words_take2.json', encoding='utf-8'))['words'] if w['text'].strip() and not re.match(r'^\[|\]$', w['text']) and not w['text'].endswith(']')]
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/take2.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
NAHT = next(w['start'] for w in W if w['text'] == 'ab') - .04; ENDE = len(x) / SR                      # „denn | ab“: Hier schließt sich die Schleife ohne jede Lücke
# (Beginn in der Aufnahme, Ende, Ruhe danach); Ruhe wird so verteilt, dass genau 31 Takte herauskommen
S = [(NAHT, ENDE, 0.), (3.44, 22.42, .85), (22.42, 39.08, .62), (39.08, 49.42, .70), (49.42, 53.86, .95), (53.86, 58.98, .15), (58.98, NAHT, 0.)]
fest = sum(b - a for a, b, _ in S); ruhe = sum(r for *_, r in S); f = (L - fest) / ruhe; print('Stimme', round(fest, 2), 's, Ruhe', round(L - fest, 2), 's, Faktor', round(f, 2)); assert .5 < f < 1.6
y = np.zeros(N + SR); t = 0.; ab = []
for a, b, r in S:
    q = x[round(a * SR):round(b * SR)].copy(); n = round(.006 * SR); weich = a not in (NAHT,), b not in (NAHT,)
    if weich[0]: q[:n] *= np.linspace(0, 1, n)
    if weich[1]: q[-n:] *= np.linspace(1, 0, n)
    i = round(t * SR); y[i:i + len(q)] += q; ab.append((a, b, t)); t += b - a + r * f
y = y[:N]; print('Länge', len(y) / SR, L); y *= 10 ** (-3 / 20) / np.abs(y).max(); wavfile.write(f'{D}/_s.wav', SR, (y * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/_s.wav', f'{D}/stimme.flac'], check=True); os.remove(f'{D}/_s.wav')
def um(z): return next((t + z - a for a, b, t in ab if a - 1e-6 <= z < b), None)
# wirkliches Ende eines Wortes: wo der Pegel unter −38 dB fällt
e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); leise = e < 10 ** (-40 / 20)
def aus(w):
    i, j = round(w['start'] * SR) + 1500, min(len(x) - 1, round((w['end'] + .15) * SR))
    k = np.where(np.convolve(leise[i:j], np.ones(3400), 'valid') > 3399)[0]; return min(w['end'], (i + k[0]) / SR) if len(k) else w['end']
V = [dict(text=w['text'], a=um(w['start']), b=um(w['start']) + aus(w) - w['start']) for w in W if um(w['start']) is not None]; V.sort(key=lambda v: v['a'])
i0 = next(i for i, v in enumerate(V) if v['text'].lower() == 'ab'); V[0]['text'] = 'Ab'
import sys; sys.path.insert(0, f'{D}/../blender'); import zeit
SA = {}; k = 0
for n, s, _ in zeit.TEXT: m = len(s.split()); SA[n] = (round(V[k]['a'], 3), round(V[k + m - 1]['b'], 3)); assert V[k]['text'].lower().strip('.,?') == s.split()[0].lower().strip('.,?'), (n, V[k], s); k += m
assert k == len(V), (k, len(V)); json.dump(dict(takte=TAKTE, satz=SA), open(f'{D}/saetze.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(V, open(f'{D}/worte.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for n, (a, b) in SA.items(): print(f'{a:6.2f} {b:6.2f} {n}')
print('Naht: letzter und erster Wert', y[-1].round(4), y[0].round(4), '| Sprung', abs(y[0] - y[-1]).round(4))
