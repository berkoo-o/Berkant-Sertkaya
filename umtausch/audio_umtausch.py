# Ton für „Umtausch ist kein Recht“ (Knete): python3 audio_umtausch.py  (im Ordner umtausch/)  → mix_umtausch_music.flac und mix_umtausch_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musik „Fragment“ und Geräusche liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
import sys, os, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix
OUT, END_V = 43.75, 46.75          # wie OUT0 und END_V in src/umtausch.js
E = 'israel/sfx/epidemic/'
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + 'music_fragment.48k.wav'})
m.whoosh(0.3, 0.045, 0)                  # das Geschenk rutscht über die Theke
m.pop(2.05, 0.05, 0.75)                  # „nicht zurücknehmen“: das Geschenk kommt zurück und federt nach
m.pop(3.15, 0.045, 1.05)                 # der Kassenbon erscheint
m.pop(4.15, 0.05, 0.9)                   # Klapptafel „RECHT?“
m.whoosh(6.55, 0.045, 1); m.click(6.95, 0.05, 0)   # die Tafel kippt auf „KULANZ“
m.click(12.75, 0.07, 2)                  # grüner Stempel „Umtausch bis 15.01.“
m.whoosh(15.55, 0.06, 0)                 # Fahrt zur Haustür
m.pop(17.15, 0.045, 1.0)                 # Tafel „14 TAGE“
m.pop(20.42, 0.06, 0.7)                  # das Paket landet auf der Fußmatte
m.whoosh(24.0, 0.045, 1); m.click(24.45, 0.05, 0)  # die Tafel kippt auf „31. JAN.“
m.pop(25.3, 0.04, 1.2)                   # Pfeilspitze „zurück“
m.whoosh(25.8, 0.06, 1)                  # Fahrt zum Spielzeugauto
m.click(26.35, 0.06, 1); m.pop(27.65, 0.035, 0.8)  # das Rad fällt ab und kippt um
m.pop(27.9, 0.05, 1.0)                   # Schild „2 JAHRE“
m.whoosh(31.6, 0.06, 0)                  # Fahrt zur Kommode
m.click(32.2, 0.045, 2)                  # die Schublade geht auf
m.pop(33.1, 0.05, 1.1)                   # der Gutschein steigt heraus
m.pop(37.9, 0.05, 0.95)                  # Kalender „31.12.“
m.whoosh(39.9, 0.06, 1)                  # Fahrt auf die ganze Platte
m.outro()
m.write('umtausch', voice='voice/voice.mp3')
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
_TMP = os.path.join(tempfile.gettempdir(), '_umtausch.flac')
for k in ('music', 'fx'):
    f = f'mix_umtausch_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
