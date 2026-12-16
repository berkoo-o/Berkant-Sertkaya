# Ton für „Rundfunkverträge kündigen?“ (Plenarsaal-Modell): python3 audio_rundfunk.py  (im Ordner rundfunk_kuendigung/)
# → mix_rundfunk_music.flac und mix_rundfunk_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
# Der Stempel landet nie, deshalb gibt es bewusst kein Stempel-Geräusch.
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix
OUT, END_V = 64.3, 67.3          # wie OUT0 und END_V in src/saal.js
E = 'israel/sfx/epidemic/'
MUSIC = {'fragment': 'music_fragment', 'radar': 'music_radar_focus', 'aero': 'music_aero'}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'fragment')   # „Fragment“ wie bei Israel und Dexit
name = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('name=')), 'rundfunk')
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + MUSIC[pick] + '.48k.wav'})
# Zeiten wie in src/saal.js (TM = Wortanfänge der Stimme)
TM = dict(ja=12.04, nein=13.04, afd=20.47, gegen=28.64, offen=52.56, mdr2=53.4, lsa=56.44, richtig=60.16, fehler=61.48)
m.whoosh(0.42, 0.075, 0)                       # der Stempel „GEKÜNDIGT“ fällt und stoppt knapp über den Mappen (erstes Bild)
m.click(8.08, 0.04, 2)                         # die Mappe „Beitrag“ leuchtet auf („18,36 Euro“)
m.whoosh(10.7, 0.05, 1)                        # Fahrt vom Mappentisch auf den ganzen Saal (9,7–11,7 s)
m.click(TM['ja'] + 0.02, 0.05, 0)              # 43 Plätze werden gold, die Tafel zählt hoch
m.click(TM['nein'] + 0.02, 0.05, 1)            # 39 Plätze werden dunkelblau
m.click(TM['afd'] + 0.05, 0.035, 2)            # die Ja-Seite leuchtet (AfD, BSW)
m.click(TM['gegen'] + 0.05, 0.035, 2)          # die Nein-Seite leuchtet (CDU, SPD, Grüne, Linke)
m.whoosh(32.5, 0.05, 0)                        # Fahrt zurück zum Mappentisch, der Stempel sinkt fast bis auf die Mappen und hebt wieder ab
m.whoosh(44.8, 0.05, 1)                        # Fahrt auf den ganzen Saal, darunter die Datentafeln
m.pop(45.85, 0.04, 1.0)                        # Zeitleiste „weiterzahlen“ erscheint
m.click(49.75, 0.045, 1)                       # roter gestrichelter Abschnitt „offen · ab 2030“
m.pop(TM['mdr2'] + 0.15, 0.04, 1.0)            # drei Länder-Kacheln (ein Ton für alle drei)
m.click(TM['lsa'] + 0.75, 0.045, 0)            # Sachsen-Anhalt: roter Umriss, „Auftrag fiele weg“
m.pop(59.4, 0.045, 1.0)                        # Frage-Kacheln
m.click(TM['richtig'] + 0.12, 0.05, 1); m.click(TM['fehler'] + 0.17, 0.05, 2)   # „Richtiger Schritt“, „Fehler“
m.outro()
m.write(name, voice='voice/voice.mp3')
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
_TMP = os.path.join(tempfile.gettempdir(), '_rundfunk.flac')
for k in ('music', 'fx'):
    f = f'mix_{name}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.85:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
