# Ton der drei Stiltests: python3 audio_stiltest.py   (im Ordner kennzeichen/) → mix_stiltest_A|B|C_music.flac
import sys, subprocess, os, numpy as np; sys.path.insert(0, '../kit'); import mix; from mix import *; mix.VO = 0.0
E = 'wirecard/sfx/epidemic/'; K = 'kennzeichen/sfx/'
F = {'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav', 'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + 'music_displaced.48k.wav'}
s = lambda n: snd(K + n + '.48k.wav'); e = lambda n: snd(E + n + '.48k.wav')
SEG = {'A': (0.0, 6.4), 'B': (6.84, 5.9), 'C': (12.86, 6.4)}
def voice(k):
    a, d = SEG[k]; p = os.path.join(mix.TMP, f'st_{k}.wav'); L = {'A': 6.1, 'B': 5.12, 'C': 5.2}[k]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(L), '-i', 'voice/stiltest_take1.mp3', '-af', f'afade=t=in:d=0.006,afade=t=out:st={L - .08}:d=0.08', p], check=True); return p
def mk(k):
    m = Mix(SEG[k][1] - 1.0, SEG[k][1], F); m.END = SEG[k][1]; return m
# A: Presse schlägt bei 0,26 s auf · hebt ab 0,4 s · Walze 1,22–3,05 s · Schild richtet sich 3,1–4,3 s auf · Lichtstreif
m = mk('A'); m.add(cut(e('boom'), 0, 1.5, .002, .8), .255, .55); m.add(cut(e('safe_close'), .08, .5, .002, .2), .25, .5); m.add(cut(s('press'), .10, .8, .05, .35), .42, .10)
m.add(rate(cut(s('press'), 1.52, 1.35, .25, .5), .72), 1.22, .085); m.whoosh(3.55, .16, 1); m.add(rate(cut(e('glock'), 0, 1.8, .002, .8), .84), 4.3, .07); m.click(1.72, .05); m.pop(2.45, .05, 1.1)
m.write('stiltest_A', voice=voice('A'), music_start=0.0)
# B: Vorhang fällt ab 2,28 s, liegt bei etwa 3,1 s · Licht geht an
m = mk('B'); m.add(cut(s('cloth'), 0, .55, .002, .25), 2.27, .30); m.add(cut(s('flaps'), 3.58, .5, .01, .2), 2.36, .30); m.add(cut(s('flaps'), 1.68, .45, .01, .2), 2.72, .24)
m.add(lp(cut(e('boom'), 0, .9, .002, .5), 160), 3.02, .20); m.add(rate(cut(e('glock'), 0, 2.0, .002, .9), .84), 2.80, .085)
m.write('stiltest_B', voice=voice('B'), music_start=0.0)
# C: Auto stößt an (0,47 s) · Steine treffen aufeinander · Kamera steigt 2,7–4,3 s · Strafzettel rieseln
m = mk('C')
for i, t in enumerate([.47, .55, .87, 1.13, 1.43, 1.73, 2.07, 2.53]): m.add(rate(cut(s('wood'), .16, .34, .002, .12), .86 + .05 * i), t - .02, [.30, .26, .28, .28, .28, .30, .32, .26][i])
m.whoosh(3.35, .12, 0)
for t, a, d, g in [(3.05, 1.40, .60, .12), (3.65, 3.10, .65, .14), (4.25, 5.65, .55, .14), (4.85, 3.85, .75, .15), (5.45, 1.45, .55, .17), (5.85, 5.65, .55, .17)]: m.add(cut(s('paper'), a, d, .05, .2), t, g)
m.pop(1.44, .05, 1.0); m.pop(2.25, .05, 1.15)
m.write('stiltest_C', voice=voice('C'), music_start=0.0)
