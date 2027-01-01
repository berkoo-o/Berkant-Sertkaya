# Ton für „Was wäre, wenn Deutschland aus der EU austritt?“, Fassung 4 (eigene Szenen): python3 audio_dexit4.py  (im Ordner dexit/)
# → mix_dexit4_music.flac und mix_dexit4_fx.flac. Alle Zeiten sind Stimm-Zeiten und hängen an den Wörtern in voice/words.json (Fassung 2, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in israel/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Effekte nur an Schlüsselstellen mit sichtbarer Bewegung.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate
import json
# Anker an den Wörtern der Stimme, genau wie in src/video4.js (Stimme der Fassung 2, Take 1)
_W = [w for w in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice', 'words.json')))['words'] if not w['text'].startswith('[') and not w['text'].endswith(']')]
def ts(txt, k=0): return [w for w in _W if w['text'] == txt][k]['start']
def te(txt, k=0): return [w for w in _W if w['text'] == txt][k]['end']
A = dict(es=ts('Es'), n13=ts('13'), sparen1=te('sparen'), gut1=ts('gut'), erlaubt=ts('Erlaubt'), inD=ts('in'), zweiD=ts('Zweidrittelmehrheit.'), das1=ts('Das'), zoll=ts('Zollkontrollen'), teurer=ts('teurer'),
         roam=ts('Kostenloses'), nicht=ts('nicht'), wer=ts('und', 2), geneh=ts('Genehmigung.'), am=ts('Am'), haelfte=ts('Hälfte'), inst=ts('Das', 1), n56=ts('5,6'), zus=ts('Zusammengerechnet'), n690E=te('690'),
         zweiein=ts('zweieinhalb'), sparen=ts('Sparen'), n2024=ts('2024'), n131=ts('13,1'), etwa157=ts('etwa', 1), ueber=ts('Über'), n65=ts('65'), der=ts('Der'), gut2=ts('gut', 1), was2=ts('Was', 1), stuende=ts('Stünde'),
         besser=ts('besser'), schlechter=ts('schlechter'), end=_W[-1]['end'])
OUT = A['end'] + 0.4; END_V = OUT + 3.0   # Outro beginnt kurz nach „Kommentare“
# Schnitte wie in src/video4.js (C.c2 … C.c14)
C = dict(c2=A['es'] - 0.15, c3=A['erlaubt'] - 0.12, c4=A['inD'] - 0.12, c5=A['das1'] - 0.1, c6=A['roam'] - 0.1, c7=A['wer'] - 0.1, c8=A['am'] - 0.1, c9=A['inst'] - 0.1, c10=A['zus'] - 0.1,
         c11=A['sparen'] - 0.08, c12=A['etwa157'] - 0.1, c13=A['ueber'] - 0.1, c14=A['was2'] - 0.15)
E = 'israel/sfx/epidemic/'
MUSIC = {'radar': 'music_radar_focus', 'fragment': 'music_fragment', 'aero': 'music_aero'}
pick = next((a for a in sys.argv[1:] if a in MUSIC), 'fragment')   # „Fragment“ gewählt am 12.12.2026, Stimme Take 1
name = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('name=')), 'dexit4')
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav',
                           'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': E + MUSIC[pick] + '.48k.wav'})
one = lambda f, at, g, d=0.7: m.add(cut(snd(E + f + '.48k.wav'), 0.0, d, 0.002, 0.05), at, g)
# Zeiten wie in src/video4.js. Weniger ist mehr: nur Schlüsselstellen mit sichtbarer Bewegung, Whooshes nur an fünf wichtigen Schnitten.
m.whoosh(0.75, 0.07, 0)                          # Deutschlands Teil fährt aus der Scheibe (ab dem ersten Bild)
m.click(A['sparen1'] + 0.15, 0.05, 0); m.click(A['gut1'] + 1.3, 0.06, 2)   # Waage: Gold liegt, dann kippt sie zum Schaden
m.whoosh(C['c3'] + 0.3, 0.06, 1)                 # Schnitt, der Vertrag klappt hoch
m.pop(C['c4'] + 0.05, 0.04, 1.0); m.click(A['zweiD'] - 0.05, 0.05, 0); m.click(A['zweiD'] + 0.3, 0.05, 1)   # zwei Scheiben, je zwei Drittel werden gold
m.whoosh(C['c5'], 0.05, 0); m.click(A['zoll'] + 0.37, 0.05, 0); m.pop(A['teurer'] - 0.28, 0.035, 1.0)   # Schnitt zur Grenze, Schranke unten, Preisschild
m.click(A['nicht'] + 0.05, 0.05, 1)              # Roaming: „0 €“ wird zur Lücke
m.pop(A['geneh'] - 1.08, 0.04, 1.0); one('stamp', A['geneh'] + 0.15, 0.11, 0.25)   # Antrag, Stempel „in Prüfung“
m.whoosh(A['haelfte'] + 0.6, 0.04, 1)            # fünf Container fahren zur EU
m.click(A['n56'] + 0.05, 0.05, 2)                # die Würfel werden rot
m.whoosh(C['c10'] + 0.1, 0.05, 0); m.click(A['n690E'] + 0.25, 0.045, 0); m.pop(A['zweiein'] + 0.1, 0.035, 1.0)   # Schnitt, der Stapel steht bei 690, die Figuren werden rot (nur ein Ton am Anfang)
one('coin_drop', C['c11'] + 2.07, 0.09, 0.3); one('coins_stack', A['n131'] + 0.15, 0.05, 0.65)   # erste Münze landet bei der EU, 13 Barren fallen
m.pop(C['c12'] + 0.12, 0.04, 1.0)                # Figur mit „157 €“
one('coins_stack', A['ueber'] + 0.35, 0.045, 0.65); m.whoosh(A['der'] + 0.55, 0.04, 0); m.pop(A['gut2'] + 0.7, 0.045, 1.0)   # der Goldstapel wächst auf 65, der rote Stapel wächst auf 690 und steht
m.whoosh(C['c14'], 0.05, 1); m.pop(A['stuende'] - 0.07, 0.045, 1.0); m.click(A['besser'], 0.05, 1); m.click(A['schlechter'], 0.05, 2)   # Schnitt zur Scheibe, Frage-Karte, Kacheln
m.outro()
m.write(name, voice='voice/voice.mp3')
# auf −14 LUFS anheben (der Kompressor in mix.py landet etwa 1 dB darunter)
import subprocess, tempfile
_TMP = os.path.join(tempfile.gettempdir(), '_dexit.flac')
for k in ('music', 'fx'):
    f = f'mix_{name}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.85:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
