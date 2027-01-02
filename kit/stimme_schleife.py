# Schneidet eine Aufnahme zur nahtlosen Schleife: python kit/stimme_schleife.py <ordner> <take> [mindestruhe in s] [takte]
# Aufnahme = alle Sätze der Reihe nach, am Ende der erste Satz noch einmal („… stell dir vor, | morgen fehlt …“). Diese letzte Fassung kommt an den Anfang, damit die Betonung über die Naht passt.
# Braucht <ordner>/voice/take<n>.mp3, words_take<n>.json (Wortzeiten von ElevenLabs) und saetze_text.json = [[schlüssel, text, gewicht der Ruhe danach], …].
# Schreibt stimme.flac (genau ganze Takte bei 110 BPM, Beginn t = 0), saetze.json {"takte", "satz": {schlüssel: [von, bis]}} und worte.json [{text, a, b}] in Videozeit.
import json, re, subprocess, os, sys, math, numpy as np
from scipy.io import wavfile
D = f'{sys.argv[1]}/voice'; T = sys.argv[2]; RMIN = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5; SR = 48000; TAKT = 240 / float(os.environ.get('BPM', 110))   # Tempo der Musik: BPM=105 python kit/stimme_schleife.py …
S = json.load(open(f'{D}/saetze_text.json', encoding='utf-8')); roh = json.load(open(f'{D}/words_take{T}.json', encoding='utf-8')); roh = roh['words'] if isinstance(roh, dict) else roh
W = [w for w in roh if w.get('type', 'word') == 'word' and re.search(r'\w', w['text']) and not re.match(r'^\[', w['text']) and not w['text'].endswith(']')]
nm = lambda s: re.sub(r'[^a-zäöüß0-9]', '', s.lower())
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/take{T}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
soll = [(k, w) for k, t, *_ in S + [['_naht', S[0][1]]] for w in t.split() if re.search(r'\w', w)]
if len(soll) != len(W): print('ACHTUNG Wortzahl', len(soll), len(W)); [print(a[1], '|', b['text']) for a, b in zip(soll, W) if nm(a[1]) != nm(b['text'])][:12]; sys.exit(1)
ab = [(a[1], b['text']) for a, b in zip(soll, W) if nm(a[1]) != nm(b['text'])]; print('abweichende Wörter:', ab)
gr = {}
for (k, t), w in zip(soll, W): gr.setdefault(k, []).append((t, w))
e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')) + 1e-9; pk = np.percentile(e, 99)
def leise(a, b): i, j = max(0, round(a * SR)), min(len(x) - 1, round(b * SR)); return (i + int(np.argmin(e[i:j]))) / SR      # ruhigste Stelle zwischen a und b
def aus(w):      # wirkliches Ende: wo der Pegel unter −34 dB gegen laut fällt
    i, j = round(w['start'] * SR) + 1500, min(len(x) - 1, round((w['end'] + .2) * SR)); q = np.where(np.convolve(e[i:j] < pk * 10 ** (-34 / 20), np.ones(2400), 'valid') > 2399)[0]; return min(w['end'] + .06, (i + q[0]) / SR) if len(q) else w['end']
keys = [k for k, *_ in S]; erst = gr['_naht']; NAHT = leise(erst[0][1]['start'] - .12, erst[0][1]['start'] + .01)
anf = {k: leise(gr[keys[i - 1]][-1][1]['end'] - .02 if aus(gr[keys[i - 1]][-1][1]) < gr[k][0][1]['start'] - .1 else gr[k][0][1]['start'] - .06, gr[k][0][1]['start'] + .005) if i else NAHT for i, k in enumerate(keys)}
for i, k in enumerate(keys):
    if i: anf[k] = max(anf[k], min(gr[k][0][1]['start'] - .02, aus(gr[keys[i - 1]][-1][1]) + .03))
ende1 = min(len(x) / SR, aus(erst[-1][1]) + .12); luecke1 = max(.12, gr[keys[1]][0][1]['start'] - aus(gr[keys[0]][-1][1]) - .12)      # natürliche Pause nach dem ersten Satz
stueck = [(NAHT, ende1, luecke1 + anf[keys[1]] - gr[keys[1]][0][1]['start'] if False else luecke1)] + [(anf[k], anf[keys[i + 2]] if i + 2 < len(keys) else NAHT, 0.) for i, k in enumerate(keys[1:])]
gew = [s[2] if len(s) > 2 else 0. for s in S]; gew[-1] = 0.; nat = sum(b - a + r for a, b, r in stueck); TAKTE = int(sys.argv[4]) if len(sys.argv) > 4 else math.ceil((nat + RMIN) / TAKT); L = TAKTE * TAKT; N = round(L * SR); f = (L - nat) / sum(gew)
print(f'Sprache mit natürlichen Pausen {nat:.2f} s, {TAKTE} Takte = {L:.2f} s, zusätzliche Ruhe {L - nat:.2f} s, je Gewicht {f:.2f} s')
y = np.zeros(N + 2 * SR); t = 0.; lage = {}
for i, (k, (a, b, r)) in enumerate(zip(keys, stueck)):
    q = x[round(a * SR):round(b * SR)].copy(); n = round(.006 * SR); q[:n] *= np.linspace(0, 1, n) if i else 1; q[-n:] *= np.linspace(1, 0, n) if i < len(keys) - 1 else 1
    p = round(t * SR); y[p:p + len(q)] += q; lage[k] = (a, t); t += b - a + r + gew[i] * f
y = y[:N]; y *= 10 ** (-3 / 20) / np.abs(y).max(); wavfile.write(f'{D}/_s.wav', SR, (y * 32767).astype(np.int16)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{D}/_s.wav', f'{D}/stimme.flac'], check=True); os.remove(f'{D}/_s.wav')
V, SA = [], {}
for i, k in enumerate(keys):
    g = erst if i == 0 else gr[k]; a0, t0 = lage[k]; l = [dict(text=(gr[k][j][0]), a=round(t0 + w['start'] - a0, 3), b=round(t0 + aus(w) - a0, 3)) for j, (_, w) in enumerate(g)]; V += l; SA[k] = (max(0, l[0]['a']), l[-1]['b'])
json.dump(dict(takte=TAKTE, satz=SA), open(f'{D}/saetze.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(V, open(f'{D}/worte.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for (k, (a, b)), n in zip(SA.items(), list(SA.values())[1:] + [(L, L)]): print(f'{a:6.2f} {b:6.2f}  Pause {n[0] - b:4.2f}  {k}')
print('Sprung an der Naht', abs(y[0] - y[-1]).round(4))
