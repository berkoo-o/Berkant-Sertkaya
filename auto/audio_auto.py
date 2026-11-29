# Ton für „Was kostet dein Auto wirklich im Monat?“ (Straße, Looks 1 und 3): python3 audio_auto.py  (im Ordner auto/)  → mix_auto_music.flac, mix_auto_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, SR, VO
OUT, END_V = 46.15, 49.9
m = Mix(OUT, END_V)
ep = lambda n: snd('auto/sfx/epidemic/' + n + '.48k.wav'); rf = lambda n: snd('rundfunk/sfx/epidemic/' + n + '.48k.wav')
# the car drives from station to station (a soft pass-by under each drive)
for a, b in ((1.0, 6.6), (9.4, 11.4), (12.95, 15.0), (18.45, 21.0)): m.add(cut(ep('car_pass'), 2.2, b - a + 0.5, 0.35, 0.6), a - 0.1, 0.05)
# petrol station: the pump runs while the display counts up
m.add(cut(ep('filling'), 0.2, 2.5, 0.05, 0.5), 7.0, 0.06)
# insurance: the tax letter drops into the mailbox
m.add(cut(ep('mailbox'), 0.35, 1.0, 0.004, 0.3), 12.3, 0.1)
# workshop: a little workshop noise, the lift goes up and down
m.add(cut(ep('workshop'), 11.0, 3.4, 0.3, 0.6), 15.0, 0.045)
m.add(cut(ep('lift'), 1.0, 0.85, 0.05, 0.25), 15.35, 0.045); m.add(cut(ep('lift'), 8.5, 0.85, 0.05, 0.25), 17.45, 0.04)
# the amounts (one click each), the red price sign pops in, the sum lands with a coin
for k, at in enumerate((4.45, 8.05, 11.8, 15.15, 21.55, 29.55, 33.8)): m.click(at, 0.06, k)
m.pop(21.05, 0.07, 1.0); m.add(cut(rf('coin_single'), 0.0, 0.8, 0.002, 0.3), 27.3, 0.06)
# camera pulls back to the whole street, the four labels pop in, the check mark for the petrol costs
m.whoosh(26.1, 0.06, 0); m.whoosh(19.6, 0.05, 1)
for at, r in ((26.45, 0.95), (26.85, 1.0), (27.25, 1.05), (27.65, 1.1)): m.pop(at, 0.05, r)
m.pop(38.35, 0.06, 1.3)
m.outro()
m.write('auto')
# a little louder, like the last videos: +1.4 dB into a limiter (true peak about -1.4 dBFS)
for k in ('music', 'fx'):
    f = f'mix_auto_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.78:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_auto.flac'], check=True); os.replace('/tmp/_auto.flac', f)
