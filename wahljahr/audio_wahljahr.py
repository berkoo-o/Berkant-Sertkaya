# Ton für „Superwahljahr 2027: Fünf Länder wählen neu“ (Papierkarte): python3 audio_wahljahr.py [displaced|radar|fragment|coast]  (im Ordner wahljahr/)
# → mix_wahljahr_music.flac und mix_wahljahr_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ und wirecard/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
import sys, os, json, re, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut
E, E2 = 'israel/sfx/epidemic/', 'wirecard/sfx/epidemic/'
# Wortzeiten wie in src/video.js (TM)
WORDS = [w for w in json.load(open('voice/words.json', encoding='utf-8'))['words'] if not re.match(r'^\[|\]$', w['text'])]
norm = lambda s: re.sub(r'[^a-zäöüß0-9]', '', s.lower())
def at(word, n=0):
    k = -1
    for w in WORDS:
        if norm(w['text']).startswith(word):
            k += 1
            if k == n: return w['start']
    raise SystemExit('Wort nicht gefunden: ' + word)
TM = {k: at(*v) if isinstance(v, tuple) else at(v) for k, v in dict(sh='schleswig', guenther='günther', selben='selben', saarland='saarland', f25='fünfundzwanzigsten', nrw='nordrhein', dreizehn='dreizehn', anderen='anderen',
      umfragen='umfragen', platz='platz', afd='afd', mai='dreißigsten', bremen='bremen', herbst='herbst', nds='niedersachsen', lies='lies', spd=('spd', 1), cduafd=('cdu', 2), warum='warum', diese='diese',
      z22='zweiundzwanzig', welche='welche').items()}
OUT = WORDS[-1]['end'] + 0.45; END_V = OUT + 3.0        # wie OUT0 und END_V in src/video.js
MUSIC = {'displaced': (E2 + 'music_displaced.48k.wav', 0.0), 'radar': (E + 'music_radar_focus.48k.wav', 0.0), 'fragment': (E + 'music_fragment.48k.wav', 0.0),
         'coast': (E2 + 'music_coast_phase.48k.wav', 20.0)}
CHOSEN = 'displaced'   # Vorschlag (zuletzt vom Nutzer gewählt, Bahn-Video); Hörproben der anderen mit „python3 audio_wahljahr.py radar“ usw.
PICK = next((a for a in sys.argv[1:] if a in MUSIC), CHOSEN)
NAME = 'wahljahr' if PICK == CHOSEN else 'wahljahr_' + PICK
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav', 'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': MUSIC[PICK][0]})
# Einstieg: farbige Papierlagen fallen auf die fünf Länder (ein weicher Whoosh für alle), der rote Faden spannt sich
m.whoosh(0.0, 0.05, 0)
m.whoosh(2.4, 0.05, 1)
# Pop-ups: je Land ein leiser Plopp beim ersten Teil, das hochklappt (in der kurzen Sprechpause davor, damit man ihn hört)
for t in [TM['sh'] - 0.15, TM['saarland'] - 0.15, TM['f25'] + 0.7, TM['bremen'] - 0.15, TM['nds'] - 0.2]: m.pop(t + 0.08, 0.05, 1.0)
# die langen Kamerafahrten (Whoosh in der Mitte der Fahrt)
m.whoosh((TM['selben'] - 0.6 + TM['saarland'] + 0.35) / 2, 0.045, 0)     # Schleswig-Holstein → Saarland
m.whoosh((TM['afd'] + 0.55 + TM['bremen'] + 0.1) / 2, 0.035, 1)          # NRW → Bremen
m.whoosh(TM['warum'] + 0.6, 0.04, 0)                                      # Niedersachsen → ganz Deutschland
# Säulen wachsen: ein Klick je Säulengruppe, in beiden Umfragen gleich
m.click(TM['dreizehn'] - 0.1, 0.05, 0); m.click(TM['anderen'] - 0.13, 0.05, 0)
m.click(TM['umfragen'], 0.05, 0); m.click(TM['platz'] - 0.1, 0.045, 2)
m.click(TM['spd'] - 0.15, 0.05, 0); m.click(TM['cduafd'] - 0.1, 0.045, 0)
# warme Welle über alle Länder (Etiketten und Wappen kommen zurück), Bundesrat: die Scheiben legen sich hin, 22 drehen sich auf Farbe
m.add(cut(snd(E + 'glock.48k.wav'), 0.0, 1.6, 0.002, 0.6), TM['warum'] + 0.95, 0.035)
m.click(TM['diese'] + 0.1, 0.045, 2)
m.pop(TM['z22'] - 0.05, 0.05, 1.1)
m.outro()
m.write(NAME, voice='voice/voice.mp3', music_start=MUSIC[PICK][1])
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
_TMP = os.path.join(tempfile.gettempdir(), f'_{NAME}.flac')
for k in ('music', 'fx'):
    f = f'mix_{NAME}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
