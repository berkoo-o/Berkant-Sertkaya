# Ton für „1,9 Milliarden Euro, die es nie gab“ (Wirecard): python3 audio_wirecard.py [displaced|bone|coast]  (im Ordner wirecard/)
# → mix_wirecard_music.flac und mix_wirecard_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in wirecard/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Effekte nur an Schlüsselstellen mit sichtbarer Bewegung,
# Whoosh nur bei fünf wichtigen Schnitten (Tresor, Asien, Insolvenz, Moskau, Outro), die übrigen harten Schnitte trägt die Musik.
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
OUT, END_V = 83.2, 86.6          # wie OUT0 und END_V in src/video.js (Stimme endet bei 82,9 s)
E = 'wirecard/sfx/epidemic/'
MUSIC = {'displaced': ('music_displaced', 0), 'bone': ('music_bone_shaker', 0), 'coast': ('music_coast_phase', 20)}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'bone')
name = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('name=')), 'wirecard')
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + MUSIC[pick][0] + '.48k.wav'})
one = lambda f, at, g, a=0.0, d=0.8: m.add(cut(snd(E + f + '.48k.wav'), a, d, 0.002, 0.06), at, g)

# 0 Hook: Zähler erreicht 1,9 Mrd. €, die Spur kommt in Manila an
m.click(2.2, 0.06, 0); m.pop(4.32, 0.04, 0.9)
# 1 harter Schnitt auf den Tresor, die Tür geht auf, „Gab es nie.“
m.whoosh(5.22, 0.06, 0); one('door_open', 5.25, 0.16, 0.0, 1.6); one('boom', 5.9, 0.07, 0.0, 1.6)
# 2 Fallblattanzeige: jedes Blatt klackt einmal, wenn es fällt (wie in src/video.js: Reihe 1 ab 7,25 s, Reihe 2 ab 7,45 s, 0,085 s je Blatt)
random.seed(7)
for r, word in enumerate(['URTEIL', '14 JAN']):
    for c in range(6):
        t0, n = 7.25 + r * 0.2 + c * 0.075, 5 + ((c + r) % 3)
        for k in range(n): m.click(t0 + (k + 1) * 0.085 - 0.012, 0.018 * random.uniform(0.6, 1.0), random.randrange(3))
# 3 Terminal: Piepton, wenn „Bezahlt“ erscheint
one('beep', 13.32, 0.05, 0.0, 0.25)
# 4 Balken Börsenwert, Wirecard überholt die Deutsche Bank
m.click(15.0, 0.045, 1); m.click(15.35, 0.045, 2); m.pop(17.1, 0.035, 1.1)
# 5 der rote Block setzt sich ins DAX-Raster
one('boom', 19.28, 0.06, 0.0, 0.7)
# 6 Asien: Schnitt, Partnerfirmen erscheinen, Manila pulsiert
m.whoosh(20.28, 0.05, 1); m.pop(21.55, 0.03, 1.0); m.pop(23.32, 0.03, 0.9)
# 7 Leerverkaufsverbot: die rote Schranke fällt
m.click(31.88, 0.06, 0)
# 8 Stempel „Anzeige“
one('stamp', 35.25, 0.11, 0.0, 0.3)
# 9 Testat: rotes Kreuz, Rahmen um 1,9 Mrd. €
m.pop(40.62, 0.04, 0.85); m.click(42.0, 0.045, 1)
# 10 ein Viertel der Bilanz
m.click(44.74, 0.04, 2); m.pop(45.25, 0.04, 1.0)
# 11 Stempel „Gefälscht“
one('stamp', 50.28, 0.13, 0.0, 0.3); one('boom', 50.3, 0.04, 0.0, 0.9)
# 12 Kurssturz: Beschriftungen
m.click(53.25, 0.04, 0); m.pop(54.5, 0.04, 0.9)
# 13 Insolvenz: Schnitt, der rote Block sinkt (Schleifen)
m.whoosh(56.04, 0.05, 0); one('boom', 60.0, 0.08, 0.0, 1.0)   # Kachel schlägt im Schacht auf
# 14 Moskau: Schnitt, Fragezeichen
m.whoosh(71.16, 0.05, 1); m.pop(75.1, 0.04, 0.85)
# 15 Frage: die Schichten werden rot
m.click(76.25, 0.045, 0); m.click(76.78, 0.045, 1); m.click(79.55, 0.05, 2)
# Outro: Schnitt auf den offenen Tresor, die Tür fällt schwer zu, Riegel, der rote Spalt wird zum Punkt, Glocke beim Logo
O = OUT
m.whoosh(O, 0.05, 0); one('door_close_heavy', O + 1.04 - 0.06, 0.15, 0.0, 1.6); one('safe_close', O + 1.28, 0.08, 0.55, 0.44)
m.pop(O + 1.62, 0.09, 0.9); m.add(rate(cut(snd(E + 'glock.48k.wav'), 0.0, 1.8, 0.002, 0.7), 2 ** (-3 / 12)), O + 1.66, 0.07)
m.write(name, voice='voice/voice.mp3', music_start=MUSIC[pick][1])
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
import subprocess
for k in ('music', 'fx'):
    f = f'mix_{name}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.85:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_wirecard.flac'], check=True); os.replace('/tmp/_wirecard.flac', f)
