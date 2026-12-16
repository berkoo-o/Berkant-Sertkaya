# Ton für „Dein Gutschein läuft ab“ (Knolling auf Mint-Papier, Kurzvideo): python3 audio_gutschein.py  (im Ordner gutschein/)  → mix_gutschein_music.flac, mix_gutschein_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository).
# Weniger ist mehr: Whooshes nur bei den drei großen Fahrten und der letzten Rückfahrt, Papier und Stift nur dort, wo man sie sieht.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
OUT, END_V = 26.55, 29.85
m = Mix(OUT, END_V)
g = lambda n: snd('gutschein/sfx/' + n + '.48k.wav')
card = lambda k: cut(g('cards_deal'), [0.27, 1.47, 3.02, 4.32][k], 0.3, 0.002, 0.08)   # einzelne Karte, die auf dem Tisch landet
# Einstieg: der Gutschein rutscht aus dem Umschlag (0,0–0,85 s), die Kalenderblätter fliegen weg (ab 1,1 s, zweiter Schwung ab 2,2 s)
m.add(cut(g('envelope_slide'), 0.1, 0.75, 0.01, 0.12), -0.07, 0.09)
m.add(cut(g('pages_flip'), 0.0, 1.75, 0.002, 0.2), 1.08, 0.12)
# Kamerafahrten: zu den Monatsblättern, zu Station C, zurück zum Umschlag, Rückfahrt auf die vielen Gutscheine
for i, c in enumerate([3.8, 15.65, 21.35]): m.whoosh(c, 0.09, i)
m.whoosh(23.95, 0.06, 1)
# Monatsblätter: Dezember 2026 ploppt auf, dann landen die Jahre 2027, 2028, 2029
m.pop(3.53, 0.05, 1.05)
for k, t in enumerate([3.8, 4.23, 4.66]): m.add(card(k), t, 0.08)
# roter Stift: Kreis um den 31.12.2026, Aufkleber auf dem 24., Welle über 35 Monate, Kreis um den 31.12.2029
m.add(cut(g('marker_circle'), 0.05, 0.68, 0.01, 0.12), 7.55, 0.1)
m.pop(9.62, 0.05, 1.25)
m.add(cut(g('pages_flip'), 0.0, 1.75, 0.002, 0.25), 11.93, 0.1)
m.add(cut(g('marker_circle'), 0.9, 0.68, 0.01, 0.12), 13.9, 0.1)
# Station C: der Gutschein mit „1 Jahr“ ploppt auf, der Richterhammer schlägt zu (19,1 s), Strich durch „1 Jahr“
m.pop(15.97, 0.06, 1.0)
m.add(cut(g('gavel'), 0.0, 0.5, 0.001, 0.15), 19.1 - 0.039, 0.11)
m.add(cut(g('marker_line'), 0.02, 0.45, 0.005, 0.1), 19.62, 0.09)
# der Stempel setzt auf (22,93 s)
m.add(cut(g('stamp'), 0.0, 0.22, 0.001, 0.06), 22.93 - 0.017, 0.12)
# die vergessenen Gutscheine landen rund um den Umschlag (24,15–25,2 s)
for k, t in enumerate([24.17, 24.6, 25.05]): m.add(card(k + 1), t, 0.07)
m.outro()
m.write('gutschein')
for k in ('music', 'fx'):
    f = f'mix_gutschein_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=2.4dB,alimiter=limit=0.8:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_gutschein.flac'], check=True); os.replace('/tmp/_gutschein.flac', f)
