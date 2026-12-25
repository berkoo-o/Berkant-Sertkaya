# Ton für „Kann die AfD verboten werden?“ (Bundesrat, 18.12.2026): python3 audio_afd.py [displaced|fragment|radar]  (im Ordner afdverbot/)
# → mix_afd_music.flac und mix_afd_fx.flac. Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ und wirecard/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
import sys, os, json, re, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut
E, E2 = 'israel/sfx/epidemic/', 'wirecard/sfx/epidemic/'
WORDS = [w for w in json.load(open('voice/words.json', encoding='utf-8'))['words'] if w['type'] == 'word' and not re.match(r'^\[', w['text'])]
clean = lambda s: re.sub(r'[.,:;?!„“"]', '', s)
def at(word, n=0, end=False):
    m = [w for w in WORDS if clean(w['text']) == word]
    return m[n]['end' if end else 'start']
TM = {k: at(*v) if isinstance(v, tuple) else at(v) for k, v in dict(verboten='verboten', zwoelf='Zwölf', fuenfzig='fünfzig', nichts='nichts', ag='Arbeitsgruppe', vs='Verfassungsschützern',
      jur='Juristen', bis='bis', nov='November', antrag='Verbotsantrag', ulrich='Ulrich', bremens='Bremens', wir='Wir', folg='folg', btag='Bundestag', breg='Bundesregierung',
      brat=('Bundesrat', 2), bverfg='Bundesverfassungsgericht', sechs='sechs', zwei='zwei', parteien='Parteien', npd='NPD', j2017='zweitausendsiebzehn', verbot='Verbot', findest='Findest').items()}
TM['ende'] = at('Kommentare', 0, True)
VO = 0.15; vid = lambda t: t - VO          # Zeiten aus src/video.js (Videozeit) → Stimm-Zeit
OUT = TM['ende'] + 0.45; END_V = OUT + 3.0
# Zeitpunkt, an dem die 35. Ja-Stimme gezählt wird (wie crossT in src/video.js)
V0 = TM['zwoelf'] + VO - 0.25; VD = (TM['fuenfzig'] + VO - 0.03 - (V0 + 0.55 * 0.6)) / 15; CROSS = vid(V0 + 9 * VD + 0.33)
MUSIC = {'displaced': (E2 + 'music_displaced.48k.wav', 0.0), 'fragment': (E + 'music_fragment.48k.wav', 0.0), 'radar': (E + 'music_radar_focus.48k.wav', 0.0)}
CHOSEN = 'displaced'   # zuletzt vom Nutzer gewählt (Superwahljahr); Hörproben der anderen mit „python3 audio_afd.py fragment“
PICK = next((a for a in sys.argv[1:] if a in MUSIC), CHOSEN)
NAME = 'afd' if PICK == CHOSEN else 'afd_' + PICK
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav', 'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': MUSIC[PICK][0]})
# Einstieg: Rückfahrt vom Rednerpult, die Karte wächst bei „verboten“
m.whoosh(TM['verboten'] - 0.1, 0.035, 0)
# Abstimmung: ein Klick, wenn die Mehrheit erreicht ist, ein leiser zweiter bei „fünfzig“
m.click(CROSS, 0.05, 0); m.click(TM['fuenfzig'] + 0.05, 0.035, 2)
# Szene 3: Kamera zur Akte, Akte landet, Deckel, Lupe, Paragraf, Kalender, Stempel
m.whoosh(vid(23.35), 0.035, 1)
m.pop(TM['nichts'] + 0.6, 0.05, 0.8)
m.whoosh(TM['ag'] + 0.25, 0.02, 0)
m.pop(TM['vs'] + 0.25, 0.04, 1.0); m.pop(TM['jur'] + 0.25, 0.04, 1.1)
m.pop(TM['bis'] + 0.1, 0.04, 0.9)
FS = TM['nov'] + 0.1
for k in range(3): m.click(FS + 0.12 + k * 0.5, 0.03, k)
m.add(cut(snd(E + 'stamp.48k.wav'), 0.0, 0.5, 0.002, 0.15), TM['antrag'] + 0.04, 0.09)
# zurück zur Totale (Debatte), Karten der beiden Redner
m.whoosh(vid(34.5), 0.035, 0)
m.pop(TM['ulrich'] + 0.1, 0.03, 1.0); m.pop(TM['bremens'] + 0.1, 0.03, 1.05)
# Folgen-Platz
m.pop(TM['wir'] + 0.35, 0.045, 0.9); m.click(TM['folg'] + 0.05, 0.04, 2)
# Szene 6: Kamera auf Deutschland, drei Antragsteller, roter Faden, Gericht, Richter
m.whoosh(vid(51.5), 0.035, 1)
for k, w in enumerate(['btag', 'breg', 'brat']): m.pop(TM[w] + 0.1, 0.045, 1.0 + 0.05 * k)
m.whoosh(TM['brat'] + 1.0, 0.022, 0)
m.pop(TM['bverfg'] + 0.2, 0.05, 0.85)
m.click(TM['sechs'] + 0.05, 0.05, 0)
# Szene 7: Kamera zum Zeitstrahl, Tafeln klappen hoch
m.whoosh(vid(62.3), 0.035, 0)
for k, t in enumerate([TM['zwei'] - 0.05, TM['parteien'] - 0.05, TM['npd'] - 0.05, TM['j2017'] + 0.1, TM['verbot'] - 0.1]): m.pop(t + 0.3, 0.04, 0.95 + 0.04 * k)
# Schluss: Kamera fährt auf die Totale zurück, Frage
m.whoosh(vid(74.6), 0.04, 1)
m.outro()
m.write(NAME, voice='voice/voice.mp3', music_start=MUSIC[PICK][1])
_TMP = os.path.join(tempfile.gettempdir(), f'_{NAME}.flac')
for k in ('music', 'fx'):
    f = f'mix_{NAME}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
