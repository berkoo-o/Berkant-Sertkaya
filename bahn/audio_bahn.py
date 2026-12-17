# Ton für „Warum ist die Bahn so oft zu spät?“ (Papier-Panorama): python3 audio_bahn.py  (im Ordner bahn/)
# → mix_bahn_music.flac und mix_bahn_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut
E = 'israel/sfx/epidemic/'
OUT, END_V = 55.49, 58.49            # wie OUT0 und END_V in src/bahn.js (TM.end + 0.45, + 3 s)
# Musik wählbar: python3 audio_bahn.py [displaced|fragment|radar|aero|coast] (Standard „Displaced“); eine andere als die gewählte schreibt mix_bahn_<name>_*.flac als Hörprobe
MUSIC = {'fragment': (E + 'music_fragment.48k.wav', 0.0), 'radar': (E + 'music_radar_focus.48k.wav', 0.0),
         'aero': (E + 'music_aero.48k.wav', 0.0), 'coast': ('wirecard/sfx/epidemic/music_coast_phase.48k.wav', 20.0),
         'displaced': ('wirecard/sfx/epidemic/music_displaced.48k.wav', 0.0)}
CHOSEN = 'displaced'   # vom Nutzer am 17.12.2026 gewählt (Nr. 5 der Musikauswahl)
PICK = next((a for a in sys.argv[1:] if a in MUSIC), CHOSEN)
NAME = 'bahn' if PICK == CHOSEN else 'bahn_' + PICK
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav', 'pop': E + 'pop.48k.wav',
                           'glock': E + 'glock.48k.wav', 'music': MUSIC[PICK][0]})
one = lambda f, at, g, d=0.6: m.add(cut(snd(E + f + '.48k.wav'), 0.0, d, 0.002, 0.08), at, g)
# Zeiten wie in src/bahn.js (TM = Wortanfänge, PANS = Kamerafahrten)
TM = dict(fuenf=0.96, punkt1=4.04, ausfall=10.12, novem=13.44, netz=22.2, kritik=26.08, hebeln=34.8, bau=37.92, verspaeteter=45.28, naechsten=46.4, y2029=49.6, frage=51.49)
PANS = [(18.31, 19.91), (28.82, 30.32), (36.43, 37.93), (39.02, 40.58)]
m.whoosh(0.25, 0.06, 0)                          # der Papier-ICE gleitet in den Bahnhof (hält bei 1,35 s)
m.click(TM['fuenf'] + 0.08, 0.07, 0)             # das Schild „+5“ klappt herunter
m.pop(TM['punkt1'], 0.08, 1.0)                   # „pünktlich ✓“ ploppt auf
m.click(TM['ausfall'], 0.055, 1)                 # der ausgefallene Zug auf der Tafel wird rot umrandet
m.whoosh(TM['novem'] - 0.62, 0.045, 1)           # die Karte „55 %“ fällt an ihren Fäden herunter
for i, (a, b) in enumerate(PANS): m.whoosh((a + b) / 2, 0.045, i)   # die vier Kamerafahrten von Station zu Station
m.click(TM['netz'] - 0.42, 0.065, 2)             # „Störung“ klappt am Fahrdraht herunter
m.click(TM['kritik'] + 1.05, 0.05, 0)            # die Weichenlampe springt auf Grün
one('stamp', TM['hebeln'] + 0.4, 0.045, 0.35)    # der Stellwerkshebel rastet ein
one('creak', TM['hebeln'] + 0.27, 0.04, 0.6)     # der Signalarm geht hoch
m.pop(TM['bau'] + 0.17, 0.06, 1.0)               # die Baustellenschilder ploppen auf den Hügeln auf (ein Ton für alle)
m.click(TM['verspaeteter'] - 0.07, 0.055, 0); m.click(TM['verspaeteter'] + 0.48, 0.05, 1); m.click(TM['naechsten'] + 0.13, 0.05, 2)   # „+5“, „+12“, „+19“
m.add(cut(snd(E + 'glock.48k.wav'), 0.0, 1.6, 0.002, 0.6), TM['y2029'], 0.045)   # die Sonne „2029“ steht über den Bergen
m.click(TM['frage'] + 0.23, 0.065, 1)            # „+ ?“ klappt am Signal herunter
m.outro()
m.write(NAME, voice='voice/voice.mp3', music_start=MUSIC[PICK][1])
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
_TMP = os.path.join(tempfile.gettempdir(), f'_{NAME}.flac')
for k in ('music', 'fx'):
    f = f'mix_{NAME}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
