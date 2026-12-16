# Ton für „Israels neuer Regierungschef“: python3 audio_israel.py [radar|fragment|aero|bulletin|daily|dream]  (im Ordner israel/)
# → mix_israel_music.flac und mix_israel_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json); im Video beginnt die Stimme bei 0,15 s.
# Musik: zuerst Nachrichten-Stil („Bulletin World“), dann Wunsch vom 11.12.2026: andere Musik, muss nicht nach Nachrichten klingen. Zur Auswahl Radar Focus, Fragment, Aero. Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository).
# Weniger ist mehr: Effekte nur an Schlüsselstellen mit sichtbarer Bewegung.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
OUT, END_V = 84.6, 87.6          # wie OUT0 und END_V in src/video.js
E = 'israel/sfx/epidemic/'
MUSIC = {'radar': ('music_radar_focus', 0.0), 'fragment': ('music_fragment', 0.0), 'aero': ('music_aero', 0.0),
         'bulletin': ('music_bulletin_world', 0.0), 'daily': ('music_daily_coverage', 60.0), 'dream': ('music_journalists_dream', 0.0)}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'fragment'); mfile, mstart = MUSIC[pick]   # „Fragment“ gewählt am 11.12.2026
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav', 'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + mfile + '.48k.wav'})

# Schnitte mit großer Bewegung: vom Pult in die Gesamtansicht, in den Saal von oben, am Ende zurück zum ganzen Modell
for i, c in enumerate([14.4, 32.88, 78.24]): m.whoosh(c, 0.06, i)
# Liste Rabin, Barak, Eisenkot: je ein leiser Klick, wenn eine Zeile erscheint
for i, tt in enumerate([14.6, 15.68, 17.07]): m.click(tt, 0.055, i)
# Abstimmung: Balken Ja und Nein
m.click(23.24, 0.06, 0); m.click(24.24, 0.055, 1)
# Amtszeiten: Summe 19,2 und 13,3 erscheint
m.click(29.3, 0.06, 2); m.click(31.9, 0.055, 2)
# Sitzbalken: Koalition beginnt sich zu füllen, Ra'am wird sandfarben, die Enthaltungen grau
m.click(39.72, 0.05, 0); m.pop(44.24, 0.04, 1.0); m.click(49.16, 0.05, 1)
# Zähler landet bei 10.000
m.click(65.5, 0.06, 2)
# Karte mit den Versprechen, zweite Zeile
m.pop(69.75, 0.04, 1.0); m.click(72.8, 0.05, 0)
# Frage-Karte und „Schreibt es in die Kommentare“
m.pop(79.65, 0.045, 1.0); m.click(82.75, 0.05, 1)
m.outro()
m.write('israel', voice='voice/voice.mp3', music_start=mstart)
# auf −14 LUFS anheben (der Kompressor in mix.py landet hier etwa 1 dB darunter)
import subprocess
for k in ('music', 'fx'):
    f = f'mix_israel_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.85:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_israel.flac'], check=True); os.replace('/tmp/_israel.flac', f)
