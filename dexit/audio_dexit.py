# Ton für „Was wäre, wenn Deutschland aus der EU austritt?“: python3 audio_dexit.py [radar|fragment|aero]  (im Ordner dexit/)
# → mix_dexit_music.flac und mix_dexit_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musikdateien liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Effekte folgen, sobald die Animation steht (nur an Schlüsselstellen).
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
OUT, END_V = 91.3, 94.3          # Outro beginnt kurz nach „Kommentare“ (Stimme endet bei 90,9 s)
E = 'israel/sfx/epidemic/'
MUSIC = {'radar': 'music_radar_focus', 'fragment': 'music_fragment', 'aero': 'music_aero'}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'fragment')
name = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('name=')), 'dexit')
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + MUSIC[pick] + '.48k.wav'})
# Deutschland hebt sich bei „austritt“ aus der Karte
m.whoosh(2.45, 0.07, 0)
m.outro()
m.write(name, voice='voice/voice.mp3')
