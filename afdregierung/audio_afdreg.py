# Ton für „Was wäre, wenn die AfD regiert?“ (20.12.2026): python3 audio_afdreg.py [-v]  (im Ordner afdregierung/)
# → mix_afdreg_music.flac und mix_afdreg_fx.flac. Zeiten sind Stimm-Zeiten (voice/words_neu_take1_ohnefolgen.json); im Video beginnt die Stimme bei 0,15 s.
# Stimme: Take 1 ohne den Folgen-Satz (Schnitt 49,50–52,56 s, Wunsch des Nutzers vom 20.12.2026). Musik „Displaced“ (Standard seit 17.12.2026).
# Die Ereigniszeiten kommen direkt aus EVENTS in src/land.js, damit Bild und Ton nicht auseinanderlaufen. Weniger ist mehr: Effekte nur an Schlüsselstellen.
import sys, os, json, re, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut
E1, E2 = 'israel/sfx/epidemic/', 'wirecard/sfx/epidemic/'
WORDS = [w for w in json.load(open('voice/words_neu_take1_ohnefolgen.json', encoding='utf-8'))['words'] if w['type'] == 'word' and not re.match(r'^\[', w['text']) and not w['text'].endswith(']')]
src = open('src/land.js', encoding='utf-8').read()
EV = {k: float(v) for k, v in re.findall(r'(\w+): (\d+(?:\.\d+)?)', src[src.index('export const EVENTS'):src.index('};', src.index('export const EVENTS'))])}
VJ = open('src/video.js', encoding='utf-8').read()
CTA = {k: float(v) for k, v in re.findall(r'(from|tap|to): (\d+(?:\.\d+)?)', VJ[VJ.index('cta: {'):VJ.index('}', VJ.index('cta: {'))])}
LAST = WORDS[-1]['end']
OUT = LAST + 0.5; END_V = OUT + 3.0          # wie OUT0/END_V in src/video.js, hier in Stimm-Zeit
m = Mix(OUT, END_V, files={'whoosh': E1 + 'whoosh.48k.wav', 'clicks': E1 + 'clicks.48k.wav', 'pop': E1 + 'pop.48k.wav', 'glock': E1 + 'glock.48k.wav', 'music': E2 + 'music_displaced.48k.wav'})
stamp = cut(snd(E1 + 'stamp.48k.wav'), 0.0, 0.5, 0.002, 0.15)
# Einstieg und Überblendung ins Modellland
m.whoosh(EV['blende0'] + 0.25, 0.03, 0)
# Plenarsaal: 200 Sitze hüpfen, Schnur bei 316
m.click(EV['n200'] + 0.08, 0.04, 0); m.click(EV['n316'] + 0.05, 0.05, 2)
# Fahrt ins Land, Schilder des Programms (nur das erste und die EU leise)
m.whoosh(22.9, 0.03, 1)
m.pop(EV['asyl'] + 0.05, 0.04, 1.0); m.pop(EV['eu'] + 0.05, 0.035, 1.08)
# Ginge sofort: Schild, Schranke, Haken; Ring der 27, Nein, Signal
m.pop(EV['waffen'] + 0.05, 0.04, 0.95)
m.click(EV['stopp'] + 0.45, 0.05, 1); m.pop(EV['haken1'] + 0.12, 0.03, 1.2)
m.pop(EV['nein'] + 0.08, 0.05, 0.9); m.click(EV['frei'] + 0.02, 0.035, 0)
# „Folgen“-Blase über dem Profilbild: leises Pop beim Erscheinen, Klick beim Antippen
m.pop(CTA['from'] + 0.06, 0.04, 1.15); m.click(CTA['tap'], 0.035, 2)
# Vieles wäre blockiert: Fahrt zu den Häusern, Stempel nur beim ersten und letzten Siegel
m.whoosh(50.9, 0.032, 0)
m.add(stamp, EV['siegel1'] + 0.12, 0.08)
m.pop(EV['siegel2'] + 0.1, 0.04, 0.95); m.click(EV['st4'] + 0.05, 0.035, 1)
m.pop(EV['siegel3'] + 0.1, 0.035, 1.0); m.pop(EV['siegel4'] + 0.1, 0.03, 1.05)
m.add(stamp, EV['siegel5'] + 0.12, 0.07)
# Sachsen-Anhalt: Platte hebt sich, Mehrheitsschnur, Stelle mit Haken, BSW
m.click(EV['st'] + 0.1, 0.04, 0); m.click(EV['mehrheit'] + 0.05, 0.045, 2)
m.pop(EV['stelle'] + 0.08, 0.04, 1.0); m.pop(EV['haken3'] + 0.12, 0.03, 1.2)
m.click(EV['bsw'] + 0.05, 0.04, 1)
# Totale und Outro
m.whoosh(84.6, 0.035, 1)
m.outro()
m.write('afdreg', voice='voice/neu_take1_ohnefolgen.flac')
_TMP = os.path.join(tempfile.gettempdir(), '_afdreg.flac')
for k in ('music', 'fx'):
    f = f'mix_afdreg_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
