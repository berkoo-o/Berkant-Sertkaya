# Ton für „Was wäre, wenn Deutschland aus der EU austritt?“: python3 audio_dexit.py [radar|fragment|aero]  (im Ordner dexit/)
# → mix_dexit_music.flac und mix_dexit_fx.flac. Alle Zeiten sind Stimm-Zeiten und hängen an den Wörtern in voice/words.json (Fassung 2, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Effekte nur an Schlüsselstellen mit sichtbarer Bewegung.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
import json
# Anker an den Wörtern der Stimme, genau wie in src/video.js (Fassung 2, 15.12.2026)
_W = [w for w in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice', 'words.json')))['words'] if not w['text'].startswith('[') and not w['text'].endswith(']')]
def ts(txt, k=0): return [w for w in _W if w['text'] == txt][k]['start']
def te(txt, k=0): return [w for w in _W if w['text'] == txt][k]['end']
A = dict(inD=ts('in'), zweiE=te('Zweidrittelmehrheit.'), an=ts('An'), zoll=ts('Zollkontrollen'), roam=ts('Kostenloses'), nicht=ts('nicht'), wer=ts('und', 2), geneh=ts('Genehmigung.'), am=ts('Am'),
         denn=ts('denn'), um=ts('um'), n690E=te('690'), jobs=ts('und', 3), n2024=ts('2024'), als_=ts('als'), ueber=ts('Über'), der=ts('Der'), gut2=ts('gut', 1), stuende=ts('Stünde'),
         besser=ts('besser'), schlechter=ts('schlechter'), end=_W[-1]['end'])
OUT = A['end'] + 0.4; END_V = OUT + 3.0   # Outro beginnt kurz nach „Kommentare“
DOWN0, DOWN1, TZ, T_OUT, T_BACK = A['zweiE'] + 0.1, A['an'] - 0.08, A['zoll'] - 0.3, A['n2024'] + 0.05, A['als_'] - 0.1
E = 'israel/sfx/epidemic/'
MUSIC = {'radar': 'music_radar_focus', 'fragment': 'music_fragment', 'aero': 'music_aero'}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'fragment')   # „Fragment“ gewählt am 12.12.2026, Stimme Take 1
name = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('name=')), 'dexit')
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + MUSIC[pick] + '.48k.wav'})
one = lambda f, at, g, d=0.7: m.add(cut(snd(E + f + '.48k.wav'), 0.0, d, 0.002, 0.05), at, g)
# Zeiten wie in src/video.js. Weniger ist mehr: nur Schlüsselstellen mit sichtbarer Bewegung.
m.whoosh(1.2, 0.07, 0)                           # Deutschland hebt sich heraus (ab dem ersten Bild)
m.pop(A['inD'] + 0.12, 0.04, 1.0); m.click(A['inD'] + 0.9, 0.05, 0); m.click(A['inD'] + 1.75, 0.05, 1)   # Karte Zweidrittelmehrheit, die zwei 2/3-Marken
m.whoosh((DOWN0 + DOWN1) / 2, 0.06, 0); m.click(DOWN1 - 0.03, 0.06, 2)   # Deutschland setzt sich wieder auf seinen Platz
m.click(TZ + 0.67, 0.05, 0)                      # die Schranken sind unten
m.pop(A['roam'] + 0.07, 0.04, 1.0); m.click(A['nicht'] + 0.02, 0.05, 1)   # Roaming-Karte, zweite Zeile
m.pop(A['wer'] + 0.07, 0.04, 1.0); one('stamp', A['geneh'] + 0.15, 0.11, 0.25)   # Antrag, Stempel „in Prüfung“
m.whoosh(A['am'] - 0.1, 0.05, 1)                 # Schnitt auf ganz Europa
m.whoosh(A['denn'] + 0.75, 0.04, 0)              # Exportbögen
m.click(A['um'] + 0.25, 0.05, 2); m.click(A['n690E'] - 0.05, 0.045, 0)   # Lücke −5,6 %, Fläche 690 Mrd. €
m.pop(A['jobs'] + 0.35, 0.035, 1.0)              # die Figuren färben sich (nur ein Ton am Anfang)
one('coin_drop', T_OUT + 0.76, 0.09, 0.3); one('coins_stack', T_OUT + 2.25, 0.045, 0.65); one('coin_drop', T_BACK + 0.76, 0.07, 0.3)   # Münzen nach Brüssel und zurück
m.click(A['ueber'] + 0.3, 0.05, 0); m.click(A['der'] + 0.1, 0.05, 1); m.pop(A['gut2'], 0.045, 1.0)   # Vergleichsbalken, „gut 10-mal“
m.pop(A['stuende'] - 0.07, 0.045, 1.0); m.click(A['besser'], 0.05, 1); m.click(A['schlechter'], 0.05, 2)   # Frage-Karte, Kacheln „Besser“ und „Schlechter“
m.outro()
m.write(name, voice='voice/voice.mp3')
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
import subprocess, tempfile
_TMP = os.path.join(tempfile.gettempdir(), '_dexit.flac')
for k in ('music', 'fx'):
    f = f'mix_{name}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.85:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
