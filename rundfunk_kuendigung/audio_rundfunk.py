# Ton für „Rundfunkverträge kündigen?“ (Plenarsaal-Modell): python3 audio_rundfunk.py  (im Ordner rundfunk_kuendigung/)
# → mix_rundfunk_music.flac und mix_rundfunk_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json: neuer Einstieg aus hook_take2.mp3, ab „Der Landtag“ Take 1 um D = 2,475 s früher); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
# Der Stempel landet nie, deshalb gibt es bewusst kein Stempel-Geräusch.
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix
D = 2.475                         # Take 1 beginnt ab „Der Landtag“ um D früher als in der alten Fassung
OUT, END_V = 64.3 - D, 67.3 - D   # wie OUT0 - D und END_V - D in src/saal.js
E = 'israel/sfx/epidemic/'
MUSIC = {'fragment': 'music_fragment', 'radar': 'music_radar_focus', 'aero': 'music_aero'}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'fragment')   # „Fragment“ wie bei Israel und Dexit
name = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('name=')), 'rundfunk')
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + MUSIC[pick] + '.48k.wav'})
# Zeiten wie in src/saal.js (TM = Wortanfänge der Stimme)
TM = {k: t - D for k, t in dict(ja=12.04, nein=13.04, afd=20.47, gegen=28.64, offen=52.56, mdr2=53.4, lsa=56.44, richtig=60.16, fehler=61.48).items()}
m.whoosh(0.34, 0.075, 0)                       # der Stempel „GEKÜNDIGT“ fällt und stoppt knapp über den Mappen (Stopp bei 0,46 s)
m.whoosh(3.42, 0.085, 1)                       # „kündigen“: der Stempel holt aus und schlägt herunter, stoppt bei 3,54 s knapp über den Mappen, die Mappen blitzen
m.click(5.48, 0.04, 2)                         # die Mappe „Beitrag“ leuchtet auf („achtzehn Euro“ bei 5,6 s)
m.whoosh(8.225, 0.05, 1)                       # Fahrt vom Mappentisch auf den ganzen Saal (7,2–9,2 s)
m.click(TM['ja'] - 0.03, 0.06, 1)              # 43 Plätze werden gold, die Tafel zählt hoch
m.click(TM['nein'] - 0.03, 0.06, 1)            # 39 Plätze werden dunkelblau
m.whoosh(32.5 - D, 0.05, 0)                        # Fahrt zurück zum Mappentisch, der Stempel sinkt fast bis auf die Mappen und hebt wieder ab
m.whoosh(44.8 - D, 0.05, 1)                        # Fahrt auf den ganzen Saal, darunter die Datentafeln
m.pop(45.85 - D, 0.04, 1.0)                        # Zeitleiste „weiterzahlen“ erscheint
m.click(49.53 - D, 0.045, 1)                       # roter gestrichelter Abschnitt „offen · ab 2030“
m.pop(TM['mdr2'] + 0.15, 0.04, 1.0)            # drei Länder-Kacheln (ein Ton für alle drei)
m.click(TM['lsa'] + 0.75, 0.045, 0)            # Sachsen-Anhalt: roter Umriss, „Auftrag fiele weg“
m.pop(59.2 - D, 0.045, 1.0)                         # Frage-Kacheln
m.click(TM['richtig'] + 0.12, 0.05, 1); m.click(TM['fehler'] + 0.17, 0.05, 2)   # „Richtiger Schritt“, „Fehler“
m.outro()
m.write(name, voice='voice/voice.mp3')
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
_TMP = os.path.join(tempfile.gettempdir(), '_rundfunk.flac')
for k in ('music', 'fx'):
    f = f'mix_{name}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
