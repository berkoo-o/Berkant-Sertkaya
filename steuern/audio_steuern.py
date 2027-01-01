# Ton für „Wohin geht eigentlich dein Steuergeld?“ (Miniatur-Stadt, Look Morgen): python3 audio_steuern.py  (im Ordner steuern/)  → mix_steuern_music.flac, mix_steuern_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md.
# Weniger ist mehr: ein leises Stadt-Klangbett (man sieht Verkehr und Leute), Münzgeräusche nur, wo Münzen sichtbar fallen, keine Klickserien.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, SR, VO
OUT, END_V = 58.59, 62.24   # +9.84 s for the Ukraine sentence (inserted at voice 40.64 s)
m = Mix(OUT, END_V)
rf = lambda n: snd('rundfunk/sfx/epidemic/' + n + '.48k.wav'); br = lambda n: snd('bankrun/sfx/epidemic/' + n + '.48k.wav'); st = lambda n: snd('steuern/sfx/epidemic/' + n + '.48k.wav')
# the town: a quiet city bed under everything (traffic and people are always in the picture)
amb = br('ambience_city'); m.add(cut(amb, 2.0, min(len(amb) / SR - 2.0, OUT + 0.6), 1.0, 1.2), -0.15, 0.045)
# the big numbers that open the story and the twist get one click each
m.click(5.45, 0.06, 0); m.click(43.6, 0.055, 2); m.click(50.84, 0.06, 1)   # 560 Mrd., 101 Mrd. (Ukraine), 21 € geliehen
# the 100 coins hop on „hundert Euro“, then fly up out of the picture
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 11.1, 0.05); m.whoosh(12.45, 0.06, 0)
# the coins rain onto the stacks (first coin lands at RAIN + 0.42 s, see stadt.js): each sound starts so that its first hit sits on the first coin
# that lands; the dense middle part of „coins_stack_slow“ for the long rains, a handful for the Bundeswehr, a drop for Bürgergeld
m.add(cut(rf('coins_stack_slow'), 1.40, 2.55, 0.005, 0.3), 13.58, 0.065)   # Rente, 23 coins land 13.67–14.66
m.add(cut(rf('coins_handful'), 0.0, 1.3, 0.005, 0.45), 17.77, 0.055)       # Bundeswehr, 20 coins land 18.02–18.69
m.add(cut(rf('coins_drop'), 0.0, 1.0, 0.003, 0.4), 20.56, 0.05)            # Bürgergeld, 13 coins land 20.57–21.23
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 24.86, 0.045)       # Zinsen, last coin lands 24.89
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 30.81, 0.045)       # Bildung, last coin 30.84
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 34.26, 0.045)       # Verkehr, last coin 34.29
m.add(cut(rf('coins_stack_slow'), 2.10, 3.30, 0.005, 0.3), 36.22, 0.06)    # alles andere, 25 coins land 36.27–37.35
# two of them fly over the road to the Ukraine depot: one soft clink each where they land (42.70 and 42.92)
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 42.67, 0.045); m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 42.89, 0.04)
# the IOU pops up, the red stamp comes down on „geliehen“ (it touches the sheet at 53.54)
m.pop(51.44, 0.055, 0.95); m.add(cut(st('stamp'), 0.0, 0.22, 0.001, 0.08), 53.53, 0.16)
# the camera pulls back over the whole street, the cards come back (one soft pop)
m.whoosh(54.54, 0.05, 1); m.pop(56.24, 0.04, 1.05)
m.outro()
m.write('steuern')
# a little louder, like the last videos: +1.4 dB into a limiter (true peak about -1.4 dBFS)
for k in ('music', 'fx'):
    f = f'mix_steuern_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.78:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_steuern.flac'], check=True); os.replace('/tmp/_steuern.flac', f)
