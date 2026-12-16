# Ton für „So viel Geld verballert Deutschland an Silvester“ (Knolling auf dunkelblauem Papier): python3 audio_silvester.py  (im Ordner silvester/)
# → mix_silvester_music.flac und mix_silvester_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
# Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository). Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
TL = dict(s2=5.63, s3=12.5, s4=17.66, s5=22.68, s6=26.6, s7=33.1, s8=38.1, O=43.85)   # wie in src/knolling.js
OUT, END_V = TL['O'], TL['O'] + 3.3
m = Mix(OUT, END_V)
g = lambda n: snd('silvester/sfx/' + n + '.48k.wav')
G = lambda n: snd('gutschein/sfx/' + n + '.48k.wav')
# Einstieg: die Zündschnur sprüht ab dem ersten Bild, die rote Rakete startet (0,45 s) und explodiert über dem Tisch (1,2 s)
m.add(cut(g('fuse'), 1.75, 0.6, 0.01, 0.25), 0.0, 0.1)
m.add(cut(g('launch'), 0.2, 1.1, 0.01, 0.2), 0.45 - 0.33, 0.32)
m.add(cut(g('burst'), 0.0, 4.2, 0.001, 1.6), 1.2 - 0.006, 0.3)
# der Kassenbon druckt aus (3,3–5,5 s), der Stempel des Branchenverbands setzt auf (10,2 s)
m.add(cut(g('receipt'), 0.0, 2.2, 0.02, 0.4), 3.3, 0.1)
m.add(cut(G('stamp'), 0.0, 0.215, 0.001, 0.08), 10.2 - 0.01, 0.07)
# Kamerafahrten zu B, C, D und E (der Weg zum Bon und die große Rückfahrt bekommen keinen Whoosh, dort laufen Bon und Rauch)
for i, c in enumerate([TL['s3'] + 0.05, TL['s4'] + 0.1, TL['s5'] + 0.1, 33.0]): m.whoosh(c, 0.08, i)
# Station B: die fünf Figuren ploppen auf, die Wimpelkette erscheint, je Figur klimpert einmal das Kleingeld
for i in range(5): m.pop(TL['s3'] + 0.05 + i * 0.16, 0.045, 0.95 + i * 0.06)
m.pop(TL['s3'] + 0.9, 0.03, 1.3)
for i in range(5): m.add(cut(g('coin'), 0.0, 0.45, 0.001, 0.15), TL['s3'] + 1.6 + i * 0.22 - 0.023, 0.05)
# Station C: drei Balken-Raketen, dann der Rekordstern
for k, t in enumerate([TL['s4'] + 0.35, TL['s4'] + 1.3, TL['s4'] + 2.3]): m.pop(t, 0.05, 0.9 + k * 0.08)
m.add(cut(g('shimmer'), 0.0, 1.6, 0.005, 0.6), TL['s4'] + 3.3 - 0.02, 0.07)
# Station D: der Karton erscheint, 99 Böller füllen ihn, der hundertste liegt daneben, das Etikett „Herkunft: China“, das Containerschiff
m.pop(TL['s5'] + 0.05, 0.05, 0.8)
m.add(cut(g('box_rummage'), 1.9, 0.95, 0.02, 0.3), TL['s5'] + 0.3, 0.07)
m.pop(TL['s5'] + 1.9, 0.045, 1.15)
m.add(cut(g('paper_slide'), 0.0, 0.7, 0.005, 0.2), TL['s5'] + 2.3 - 0.05, 0.06)
m.add(cut(g('horn'), 0.0, 1.7, 0.12, 0.9), 25.3, 0.035)
# Feinstaub: die Geldscheine lösen sich in Rauch auf (27,7 s), der Rauch zieht über den ganzen Tisch
m.add(cut(g('wind'), 0.0, 5.0, 0.3, 1.8), 27.7 - 0.28, 0.13)
# der Wecker erscheint (29,3 s), tickt auf Mitternacht zu (29,8–32,4 s) und schlägt leise zwölf
m.pop(29.3, 0.045, 0.9)
m.add(cut(g('tick'), 0.0, 2.6, 0.03, 0.25), 29.8, 0.05)
m.add(rate(cut(snd('jahr2027/sfx/soundza/glock.48k.wav'), 0.0, 1.4, 0.002, 0.6), 2 ** (2 / 12)), 32.4, 0.05)
# Station E: Umfragebogen, drei Tortenstücke, Abstimmungskarte, Stift, Glücksbringer, zwei gelbe Striche unter A und B
m.add(cut(g('paper_slide'), 0.0, 0.7, 0.005, 0.2), TL['s7'] + 0.2 - 0.05, 0.06)
for k, t in enumerate([33.95, 34.3, 34.6]): m.pop(t, 0.05, 1.0 + k * 0.1)
m.add(cut(g('paper_slide'), 0.0, 0.7, 0.005, 0.2), TL['s8'] + 0.35 - 0.05, 0.065)
m.add(cut(g('pen'), 0.0, 0.3, 0.001, 0.1), TL['s8'] + 0.6 + 0.12, 0.07)
m.pop(38.9, 0.03, 1.2)
for t in (39.55, 42.25): m.add(cut(G('marker_line'), 0.0, 0.42, 0.005, 0.12), t - 0.04, 0.06)
m.outro()
m.write('silvester')
for k in ('music', 'fx'):
    f = f'mix_silvester_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=2.4dB,alimiter=limit=0.8:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_silvester.flac'], check=True); os.replace('/tmp/_silvester.flac', f)
