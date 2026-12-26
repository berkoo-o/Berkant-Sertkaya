# Schätzt Wortzeiten für den Sprechertext, solange Toms Aufnahme fehlt. Tempo aus Teil 1 (zeichen/voice/worte.json) gelernt.
# python autozeichen/zeit_schaetzen.py → autozeichen/voice/saetze.json, worte.json (gleiches Format wie kit/stimme_schleife.py). Danach node/py zeit_schreiben.
# Sobald die echte Aufnahme da ist: python kit/stimme_schleife.py autozeichen <take>, dann python autozeichen/zeit_schreiben.py
import json, re, math, numpy as np
D = 'autozeichen/voice'; TAKT = 240 / 110
V = json.load(open('zeichen/voice/worte.json', encoding='utf-8')); S = json.load(open(f'{D}/saetze_text.json', encoding='utf-8'))
n = lambda w: len(re.sub(r'\W', '', w))
# Abstand Wortbeginn zu Wortbeginn gegen Buchstabenzahl, nur ohne Pause dahinter
P = [(n(a['text']), b['a'] - a['a']) for a, b in zip(V, V[1:]) if not re.search(r'[.,:?!]$', a['text']) and .05 < b['a'] - a['a'] < 1.2]
k, c = np.polyfit(*zip(*P), 1); print(f'{len(P)} Wörter, je Wort {c:.3f} s + {k:.3f} s je Buchstabe')
komma = np.median([b['a'] - a['a'] - (c + k * n(a['text'])) for a, b in zip(V, V[1:]) if a['text'].endswith(',')]); print('Pause am Komma', round(float(komma), 2))
lang = {'D-O-T-Nummer': 11, 'M': 3, 'S': 3, 'zweitausendvierundzwanzig.': 21, 'zweitausendvierundzwanzig': 21}
def satz(t, a):
    W = []
    for w in t.split():
        d = c + k * lang.get(w, n(w)); W.append(dict(text=w, a=round(a, 3), b=round(a + d * .9, 3))); a += d + (max(.08, float(komma)) if w[-1] in ',' else .30 if w[-1] in ':.?!' else 0)
    return W, W[-1]['b']
T = []; t = .14
for key, text, g in S: W, e = satz(text, t); T.append([key, W, e, g]); t = e + .34
nat = t; takte = math.ceil((nat + 2.2) / TAKT); L = takte * TAKT; f = (L - nat) / sum(x[3] for x in T[:-1]); print(f'natürlich {nat:.1f} s, {takte} Takte = {L:.2f} s, Ruhe je Gewicht {f:.2f}')
v = 0.; WO, SA = [], {}
for key, W, e, g in T:
    for w in W: WO.append(dict(text=w['text'], a=round(w['a'] + v, 3), b=round(w['b'] + v, 3)))
    SA[key] = [round(W[0]['a'] + v, 3), round(e + v, 3)]; v += f * g
json.dump(dict(takte=takte, satz=SA, geschaetzt=True), open(f'{D}/saetze.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); json.dump(WO, open(f'{D}/worte.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for q, (a, b) in SA.items(): print(f'{a:6.2f} {b:6.2f}  {q}')
