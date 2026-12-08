# Ton für „So viel Geld verballert Deutschland an Silvester“ (Knolling auf dunkelblauem Papier): python3 audio_silvester.py  (im Ordner silvester/)
# → mix_silvester_music.flac und mix_silvester_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
# Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository). Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
TL = dict(s2=5.63, s3=12.5, s4=17.66, s5=22.68, s6=26.6, s7=33.1, s8=38.1, O=43.85)   # wie in src/knolling.js
OUT, END_V = TL['O'], TL['O'] + 3.3
m = Mix(OUT, END_V)
g = lambda n: snd('silvester/sfx/' + n + '.48k.wav')
# Einstieg: die rote Rakete startet (0,9 s) und explodiert über dem Tisch (1,7 s)
m.add(cut(g('launch'), 0.2, 1.1, 0.01, 0.2), 0.9 - 0.33, 0.32)
m.add(cut(g('burst'), 0.0, 4.2, 0.001, 1.6), 1.7 - 0.006, 0.3)
# der Kassenbon rollt aus (5,93–9,23 s)
m.add(cut(g('receipt'), 0.0, 3.3, 0.02, 0.4), TL['s2'] + 0.3, 0.1)
# Kamerafahrten zu B, C, D und E (der Weg zum Bon und die große Rückfahrt bekommen keinen Whoosh, dort laufen Bon und Rauch)
for i, c in enumerate([TL['s3'] + 0.05, TL['s4'] + 0.1, TL['s5'] + 0.1, TL['s7'] + 0.45]): m.whoosh(c, 0.08, i)
# Station B: die fünf Figuren ploppen auf, je Figur klimpert einmal das Kleingeld
for i in range(5): m.pop(TL['s3'] + 0.05 + i * 0.16, 0.045, 0.95 + i * 0.06)
for i in range(5): m.add(cut(g('coin'), 0.0, 0.45, 0.001, 0.15), TL['s3'] + 1.6 + i * 0.22 - 0.023, 0.05)
# Station C: drei Balken-Raketen, dann der Rekordstern
for k, t in enumerate([TL['s4'] + 0.35, TL['s4'] + 1.3, TL['s4'] + 2.3]): m.pop(t, 0.05, 0.9 + k * 0.08)
m.add(cut(g('shimmer'), 0.0, 1.6, 0.005, 0.6), TL['s4'] + 3.3 - 0.02, 0.07)
# Station D: der Karton erscheint, 99 Böller füllen ihn, der hundertste liegt daneben, das Etikett „Herkunft: China“
m.pop(TL['s5'] + 0.05, 0.05, 0.8)
m.add(cut(g('box_rummage'), 1.9, 0.95, 0.02, 0.3), TL['s5'] + 0.3, 0.07)
m.pop(TL['s5'] + 1.9, 0.045, 1.15)
m.add(cut(g('paper_slide'), 0.0, 0.7, 0.005, 0.2), TL['s5'] + 2.3 - 0.05, 0.06)
# Feinstaub: der Rauch zieht über den ganzen Tisch (ab 27,2 s)
m.add(cut(g('wind'), 0.0, 5.0, 0.3, 1.8), TL['s6'] + 0.35, 0.13)
# Station E: Klemmbrett mit der Petition, drei Tortenstücke, Abstimmungskarte und Stift
m.add(cut(g('paper_slide'), 0.0, 0.7, 0.005, 0.2), TL['s7'] + 0.75 - 0.05, 0.06)
for k, t in enumerate([34.45, 34.95, 35.3]): m.pop(t, 0.05, 1.0 + k * 0.1)
m.add(cut(g('paper_slide'), 0.0, 0.7, 0.005, 0.2), TL['s8'] + 0.35 - 0.05, 0.065)
m.add(cut(g('pen'), 0.0, 0.3, 0.001, 0.1), TL['s8'] + 0.6 + 0.12, 0.07)
m.outro()
m.write('silvester')
for k in ('music', 'fx'):
    f = f'mix_silvester_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=2.4dB,alimiter=limit=0.8:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_silvester.flac'], check=True); os.replace('/tmp/_silvester.flac', f)
