# Ton für „Dein Gutschein läuft ab“ (Knete, Kurzvideo): python3 audio_gutschein.py  (im Ordner gutschein/)  → mix_gutschein_music.flac, mix_gutschein_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository).
# Weniger ist mehr: Whooshes bei den Kamerafahrten, kleine Pops, wenn Dinge auftauchen, der Richterhammer, die Klapptafel und der Stempel.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
OUT, END_V = 26.6, 30.3
m = Mix(OUT, END_V)
g = lambda n: snd('gutschein/sfx/' + n + '.48k.wav')
# Kamerafahrten: zum Zeitstrahl, zum Podest, zurück zum Stempel, auf die ganze Platte
for i, c in enumerate([3.45, 15.75, 21.5]): m.whoosh(c, 0.09, i)
m.whoosh(24.05, 0.07, 1)
# die Jahre 2027 bis 2029 tauchen auf, der rote Pin am Jahresende, das kleine Geschenk, das Kalenderblatt am 31.12.2029
for k in range(3): m.pop(4.57 + k * 0.28, 0.05, 0.95 + 0.1 * k)
m.pop(7.47, 0.07, 1.15); m.pop(9.47, 0.045, 1.3); m.pop(12.33, 0.08, 0.9)
# der Richterhammer schlägt auf (19,2 s), die Tafel kippt auf „zu kurz“ und steht (19,85 s)
m.add(cut(g('gavel'), 0.0, 0.5, 0.001, 0.15), 19.2 - 0.039, 0.11)
m.add(cut(snd('gluehwein/sfx/wood_tap.48k.wav'), 0.04, 0.4, 0.002, 0.15), 19.84, 0.05)
# der alte Gutschein taucht auf, der Stempel setzt auf (22,2 s)
m.pop(21.37, 0.05, 1.1)
m.add(cut(g('stamp'), 0.0, 0.22, 0.001, 0.06), 22.2 - 0.017, 0.12)
m.outro()
m.write('gutschein')
for k in ('music', 'fx'):
    f = f'mix_gutschein_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.78:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_gutschein.flac'], check=True); os.replace('/tmp/_gutschein.flac', f)
