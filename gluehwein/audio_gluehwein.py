# Ton für „Wo landen deine 5 € für den Glühwein?“ (Nachtmarkt in der Schneekugel): python3 audio_gluehwein.py  (im Ordner gluehwein/)  → mix_gluehwein_music.flac, mix_gluehwein_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository).
# Weniger ist mehr: leises Markt-Gemurmel nur in den Nahaufnahmen, sanfte Whooshes bei den Kamerafahrten, ein Glas-Ding beim Heranfahren an die Kugel,
# ein Holzklick, wenn die Tafeln „19 %“ und „7 %“ hochklappen, ein Klick beim ersten Stück, das vom roten Balken abbricht, und Münzen beim roten Rest.
import sys, os, subprocess, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, SR, VO
OUT, END_V = 54.6, 58.3
m = Mix(OUT, END_V)
g = lambda n: snd('gluehwein/sfx/' + n + '.48k.wav')
# Kamerafahrten (Mitte jeder Fahrt): in die Kugel, zu beiden Buden, zum Topf, über den Markt, zu den Verkäufern und zurück auf die ganze Kugel
for i, c in enumerate([1.9, 8.35, 16.5, 23.9, 36.1]): m.whoosh(c, 0.045, i)
m.whoosh(49.15, 0.055, 1)
# die Kamera kommt dicht an das Glas: ein einzelnes, leises Glas-Ding
m.add(cut(g('glass_ding'), 0.2, 1.4, 0.003, 0.8), 2.95, 0.03)
# Klapptafeln: „19 %“ steht bei 11,55 s, „7 %“ bei 15,45 s
m.add(cut(g('wood_tap'), 0.04, 0.4, 0.002, 0.15), 11.53, 0.07); m.add(rate(cut(g('wood_tap'), 0.04, 0.4, 0.002, 0.15), 1.08), 15.43, 0.06)
# das erste Stück (Steuer) bricht vom roten Balken ab
m.click(8.32, 0.055, 1)
# der rote Rest (≈ 1 €) pulsiert: eine Handvoll Münzen
m.add(cut(g('coins_handful'), 0.0, 1.4, 0.004, 0.5), 47.5, 0.045)
# leises Gemurmel vom Weihnachtsmarkt, solange die Kamera nah an den Buden ist (3,0–49,5 s), sanft ein- und ausgeblendet
mk = g('market'); a, b = 2.6, 49.6; seg_ = mk[int(20 * SR):int((20 + b - a) * SR)]; tt = np.arange(len(seg_)) / SR
m.add(seg_ * np.clip(tt / 1.2, 0, 1) * np.clip((b - a - tt) / 1.8, 0, 1), a, 0.022)
m.outro()
m.write('gluehwein')
# etwas lauter wie bei den letzten Videos: +1,4 dB in einen Limiter (True Peak etwa −1,4 dBFS)
for k in ('music', 'fx'):
    f = f'mix_gluehwein_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.78:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_gluehwein.flac'], check=True); os.replace('/tmp/_gluehwein.flac', f)
