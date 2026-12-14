# Ton für „Was wäre, wenn Deutschland aus der EU austritt?“: python3 audio_dexit.py [radar|fragment|aero]  (im Ordner dexit/)
# → mix_dexit_music.flac und mix_dexit_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Effekte nur an Schlüsselstellen mit sichtbarer Bewegung.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
OUT, END_V = 91.3, 94.3          # Outro beginnt kurz nach „Kommentare“ (Stimme endet bei 90,9 s)
E = 'israel/sfx/epidemic/'
MUSIC = {'radar': 'music_radar_focus', 'fragment': 'music_fragment', 'aero': 'music_aero'}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'fragment')   # „Fragment“ gewählt am 12.12.2026, Stimme Take 1
name = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('name=')), 'dexit')
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + MUSIC[pick] + '.48k.wav'})
one = lambda f, at, g, d=0.7: m.add(cut(snd(E + f + '.48k.wav'), 0.0, d, 0.002, 0.05), at, g)
# Zeiten wie in src/video.js (Stimm-Zeit). Weniger ist mehr: nur Schlüsselstellen mit sichtbarer Bewegung.
m.whoosh(1.2, 0.07, 0)                           # Deutschland hebt sich heraus (ab dem ersten Bild, schnellste Stelle der Bewegung)
m.pop(14.72, 0.04, 1.0); m.click(14.95, 0.05, 0); m.click(16.6, 0.05, 1)   # Karte Zweidrittelmehrheit, die zwei Balken
m.whoosh(23.5, 0.045, 1)                         # der Bogen Berlin–Brüssel zeichnet sich
m.whoosh(28.2, 0.06, 0); m.click(29.03, 0.06, 2)  # Deutschland setzt sich wieder auf seinen Platz
m.click(30.72, 0.05, 0)                          # die Schranken sind unten
m.pop(35.3, 0.04, 1.0); m.click(38.25, 0.05, 1)  # Roaming-Karte, zweite Zeile
m.pop(41.95, 0.04, 1.0); one('stamp', 44.83, 0.11, 0.25)   # Antrag, Stempel „in Prüfung“
m.whoosh(45.62, 0.05, 1)                         # Schnitt auf ganz Europa
m.whoosh(50.4, 0.04, 0)                          # Exportbögen
m.click(56.65, 0.05, 2); m.click(59.3, 0.045, 0) # Lücke −5,6 %, Fläche 690 Mrd. €
one('coin_drop', 66.86, 0.09, 0.3); one('coins_stack', 68.35, 0.045, 0.65); one('coin_drop', 71.31, 0.07, 0.3)   # Münzen nach Brüssel und zurück
m.click(79.05, 0.05, 0); m.click(79.55, 0.05, 1); m.pop(80.55, 0.045, 1.0)       # Vergleichsbalken, „gut 10-mal so viel“
m.pop(85.9, 0.045, 1.0); m.click(87.68, 0.05, 1); m.click(88.4, 0.05, 2)   # Frage-Karte, Kacheln „Besser“ und „Schlechter“
m.outro()
m.write(name, voice='voice/voice.mp3')
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
import subprocess
for k in ('music', 'fx'):
    f = f'mix_{name}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.85:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_dexit.flac'], check=True); os.replace('/tmp/_dexit.flac', f)
