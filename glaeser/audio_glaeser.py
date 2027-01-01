# Ton für „Welches Glas ist zuerst voll?“ (Rätsel-Kurzvideo): python3 audio_glaeser.py  (im Ordner glaeser/)  → mix_glaeser_music.flac, mix_glaeser_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository).
# Zeiten aus der Simulation (src/glaeser.js, LOG): Hahn auf 7,2–7,55 s, weiter auf 18,0–18,7 s, zu 21,04–21,34 s, Wasser in Glas 5 ab 20,32 s, Glas 5 voll 23,17 s.
import sys, os, subprocess, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, SR
OUT, END_V = 28.3, 31.6
m = Mix(OUT, END_V)
g = lambda n: snd('glaeser/sfx/' + n + '.48k.wav')
# Countdown: ein leiser Klick auf „Drei“, „Zwei“, „Eins“
for i, t in enumerate([5.24, 6.16, 7.04]): m.click(t, 0.12, i)
# Hahn: Quietschen beim Aufdrehen, kürzer beim Weiterdrehen und beim Zudrehen
sq = g('squeak'); m.add(cut(sq, 0.0, 0.34, 0.003, 0.08), 7.2, 0.07); m.add(cut(sq, 1.68, 0.45, 0.003, 0.1), 18.0, 0.05); m.add(cut(sq, 0.0, 0.34, 0.003, 0.08), 21.04, 0.05)
# Wasser: Plätschern, solange Wasser fällt (lauter, wenn der Hahn weiter auf ist), am Anfang das Einschenken in Glas 1
tr = cut(g('trickle'), 0.0, 15.2, 0.15, 0.6); env = np.interp(np.arange(len(tr)) / SR + 7.6, [18.2, 18.9], [1.0, 1.45]); m.add(tr * env, 7.6, 0.34)
po = g('pour'); m.add(cut(po, 0.82, 3.9, 0.03, 0.8), 7.6, 0.2)
# Glas 5 läuft voll (das Einschenken wird höher, bis das Glas voll ist), dann ein heller Glasklang
m.add(cut(po, 8.05, 2.85, 0.15, 0.08), 20.32, 0.32)
m.add(cut(g('clink'), 0.0, 0.4, 0.001, 0.15), 23.17, 0.24)
m.add(cut(g('chime'), 0.25, 1.33, 0.004, 0.6), 23.2, 0.07)
# Kamera: nah an Glas 5 und zurück aufs ganze Regal
m.whoosh(22.0, 0.06, 0); m.whoosh(24.45, 0.05, 1)
m.outro()
m.write('glaeser')
for k in ('music', 'fx'):
    f = f'mix_glaeser_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=2.4dB,alimiter=limit=0.8:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_glaeser.flac'], check=True); os.replace('/tmp/_glaeser.flac', f)
