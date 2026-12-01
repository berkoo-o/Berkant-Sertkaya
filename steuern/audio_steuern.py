# Ton für „Wohin geht eigentlich dein Steuergeld?“ (Miniatur-Stadt, Look Morgen): python3 audio_steuern.py  (im Ordner steuern/)  → mix_steuern_music.flac, mix_steuern_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md.
# Weniger ist mehr: ein leises Stadt-Klangbett (man sieht Verkehr und Leute), Münzgeräusche nur, wo Münzen sichtbar fallen, keine Klickserien.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, SR, VO
OUT, END_V = 48.75, 52.4
m = Mix(OUT, END_V)
rf = lambda n: snd('rundfunk/sfx/epidemic/' + n + '.48k.wav'); br = lambda n: snd('bankrun/sfx/epidemic/' + n + '.48k.wav'); st = lambda n: snd('steuern/sfx/epidemic/' + n + '.48k.wav')
# the town: a quiet city bed under everything (traffic and people are always in the picture)
amb = br('ambience_city'); m.add(cut(amb, 2.0, min(len(amb) / SR - 2.0, OUT + 0.6), 1.0, 1.2), -0.15, 0.045)
# the big numbers that open the story and the twist get one click each
m.click(5.45, 0.06, 0); m.click(41.0, 0.06, 1)
# the 100 coins hop on „hundert Euro“, then fly up out of the picture
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 11.1, 0.05); m.whoosh(12.45, 0.06, 0)
# the coins rain onto the stacks: soft stacking sounds where many coins fall, a single coin where only a few fall
m.add(cut(rf('coins_stack_slow'), 0.2, 1.6, 0.01, 0.4), 13.3, 0.07)      # Rente, 23
m.add(cut(rf('coins_stack'), 0.0, 1.4, 0.01, 0.4), 17.8, 0.055)          # Bundeswehr, 20
m.add(cut(rf('coins_drop'), 0.0, 1.2, 0.005, 0.4), 20.2, 0.05)           # Bürgergeld, 13
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 24.95, 0.045)       # Zinsen, 7 (only the last coin)
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 30.95, 0.045)       # Bildung, 7
m.add(cut(rf('coin_single'), 0.0, 0.6, 0.002, 0.25), 34.4, 0.045)        # Verkehr, 5
m.add(cut(rf('coins_stack_slow'), 0.2, 1.6, 0.01, 0.4), 35.9, 0.06)      # alles andere, 25
# the IOU pops up, the red stamp comes down on „geliehen“ (it touches the sheet at 43.70)
m.pop(41.6, 0.055, 0.95); m.add(cut(st('stamp'), 0.0, 0.22, 0.001, 0.08), 43.69, 0.16)
# the camera pulls back over the whole street, the cards come back (one soft pop)
m.whoosh(44.7, 0.05, 1); m.pop(46.4, 0.04, 1.05)
m.outro()
m.write('steuern')
# a little louder, like the last videos: +1.4 dB into a limiter (true peak about -1.4 dBFS)
for k in ('music', 'fx'):
    f = f'mix_steuern_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.78:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_steuern.flac'], check=True); os.replace('/tmp/_steuern.flac', f)
