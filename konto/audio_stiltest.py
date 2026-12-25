# Ton der drei Stiltests: python3 audio_stiltest.py   (im Ordner konto/) → mix_stiltest_A|B|C_music.flac
import sys, subprocess, os, numpy as np; sys.path.insert(0, '../kit'); import mix; from mix import *; mix.VO = 0.0
E = 'wirecard/sfx/epidemic/'; K = 'konto/sfx/'; Z = 'kennzeichen/sfx/'
F = {'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav', 'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + 'music_displaced.48k.wav'}
s = lambda n: snd(K + n + '.48k.wav'); e = lambda n: snd(E + n + '.48k.wav'); k_ = lambda n: snd(Z + n + '.48k.wav')
SEG = {'A': (0.0, 6.2, 6.02), 'B': (6.84, 5.6, 5.45), 'C': (13.0, 6.4, 6.04)}      # Beginn im Take, Länge des Clips, Länge der Stimme
def voice(k):
    a, d, L = SEG[k]; p = os.path.join(mix.TMP, f'ko_{k}.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(L), '-i', 'voice/stiltest_take1.mp3', '-af', f'afade=t=in:d=0.006,afade=t=out:st={L - .08}:d=0.08', p], check=True); return p
def mk(k): m = Mix(SEG[k][1] - 1.0, SEG[k][1], F); m.END = SEG[k][1]; return m
beat = lambda: cut(s('monitor'), .735, .42, .003, .10); muenze = lambda a, d=.30: cut(s('coins'), a, d, .003, .12)
# A: zwei Herzschläge (0,10 / 0,52 s) · Nulllinie 0,80–1,86 s · Konto schlägt weiter (1,95 / 2,62 / 4,45 / 5,95 s) · Miete 3,70 s · Abo 5,12 s
m = mk('A')
for t, g in ((.10, .52), (.52, .52), (1.95, .40), (2.62, .34), (4.45, .20), (5.95, .24)): m.add(beat(), t - .10, g)
m.add(lp(cut(e('boom'), 0, .7, .002, .4), 170), .08, .30); m.add(lp(cut(e('boom'), 0, .7, .002, .4), 170), .50, .30); m.add(cut(s('monitor'), 7.2, 1.06, .02, .05), .80, .15); m.add(lp(cut(e('boom'), 0, 1.2, .002, .7), 200), 1.93, .34)
for t, r in ((3.70, .84), (5.12, 1.0)): m.add(rate(cut(e('glock'), 0, 1.6, .002, .8), r), t, .085); m.add(muenze(1.72), t, .16)
m.click(3.62, .05); m.whoosh(3.0, .10, 0); m.write('stiltest_A', voice=voice('A'), music_start=0.0)
# B: Figur gleitet hinein 0,1–1,2 s · Tür fällt bei 1,60 s zu · Münzen landen alle 0,72 s · Klappe kippt (4,0 / 4,7 / 5,4 s)
m = mk('B'); m.add(cut(s('roll'), 1.3, 1.0, .1, .3), .15, .40); m.add(cut(k_('wood'), .16, .34, .002, .12), .02, .34); m.add(cut(s('door'), 0, 1.0, .002, .4), 1.60 - .195, .62); m.add(lp(cut(e('boom'), 0, .8, .002, .5), 180), 1.60, .30)
for i, t in enumerate(np.arange(.31, 5.5, .72)): m.add(rate(cut(k_('wood'), .16, .30, .002, .12), 1.10 + .05 * (i % 3)), t - .02, (.24, .20, .17)[i % 3]); m.add(muenze((.66, 1.05, 1.70, 2.38)[i % 4], .34), t, (.24, .18)[i % 2])
for t in (4.01, 4.73, 5.45): m.add(rate(cut(k_('wood'), .16, .34, .002, .12), .86), t - .02, .16)
m.whoosh(2.75, .12, 1); m.write('stiltest_B', voice=voice('B'), music_start=0.0)
# C: Fächer springen alle 0,21 s auf (erst laut, dann leiser) · Goldfach öffnet sich bei 2,95 s · Münzen rieseln
m = mk('C')
for i in range(13): m.add(rate(cut(s('cabinet'), .19, .40, .002, .18), (1.0, 1.10, .93, 1.05)[i % 4]), .12 + .21 * i, .62 * (.90 ** i)); 
m.add(cut(s('vault'), .10, 1.3, .01, .5), .02, .26); m.add(cut(s('vault'), .12, 1.6, .004, .6), 2.93, .30); m.add(cut(s('coins'), .55, 2.2, .05, .9), 3.30, .20); m.add(rate(cut(e('glock'), 0, 2.0, .002, .9), .84), 3.62, .085); m.whoosh(3.9, .12, 0)
m.write('stiltest_C', voice=voice('C'), music_start=0.0)
