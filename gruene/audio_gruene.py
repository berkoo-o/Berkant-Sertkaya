# Ton für „Was wäre, wenn die Grünen allein regieren würden?“ (20.12.2026): python audio_gruene.py [-v]  (im Ordner gruene/)
# → mix_gruene_music.flac und mix_gruene_fx.flac (−14 LUFS). Zeiten sind Stimm-Zeiten (voice/words.json, Take 2); im Video beginnt die Stimme bei 0,15 s.
# Musik und Geräusche liegen in gruene/sfx/ (nicht im Repository), IDs und Einsatz in SOUNDS.md. Weniger ist mehr: jeder Effekt gehört zu einer sichtbaren Bewegung.
import sys, os, json, re, subprocess, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, hp, lp, SR
S = 'gruene/sfx/'
WORDS = [w for w in json.load(open('voice/words.json', encoding='utf-8'))['words'] if w['type'] == 'word' and not w['text'].startswith('[') and not w['text'].endswith(']')]
clean = lambda s: re.sub(r'[.,:;?!„“"]', '', s)
def at(word, n=0, end=False):
    m = [w for w in WORDS if clean(w['text']) == word]
    return m[n]['end' if end else 'start']
ENDE = at('Kommentare', 0, True)
OUT = ENDE + 0.5; END_V = OUT + 3.0
m = Mix(OUT, END_V, files={'whoosh': S + 'whoosh.48k.wav', 'clicks': S + 'clicks.48k.wav', 'pop': S + 'pop.48k.wav', 'glock': S + 'glock.48k.wav', 'music': S + 'music_displaced.48k.wav'})

# Zeitpunkte der sichtbaren Bewegungen (Stimm-Zeit, aus src/land.js übernommen; bei Änderungen dort hier nachziehen)
EV = json.load(open('events.json', encoding='utf-8')) if os.path.exists('events.json') else {}
ev = lambda k, d: EV.get(k, d)

# ---------- Klapptafel: ein Klack, wenn die „130“ einrastet ----------
flap = cut(snd(S + 'flap.48k.wav'), 0.17, 0.24, 0.002, 0.05)          # Epidemic „Plastic Flap, Close“, Aufprall ≈ 0,19 s
m.add(flap, ev('tafel', 2.95) - 0.02, 0.30)
m.whoosh(ev('rueckfahrt', 4.6), 0.030, 0)                              # Rückfahrt von der Tafel zur Totale

# ---------- Mehrheit ----------
m.pop(ev('n110', at('hundertzehn')) + 0.25, 0.035, 1.0)                # 110 Sitzstifte sind grün
m.click(ev('n316', at('dreihundertsechzehn')) + 0.1, 0.035, 2)         # rote Schnur bei 316

# ---------- Was sie wollen: vier Orte ----------
m.whoosh(ev('programm', at('Nehmen')) + 0.6, 0.022, 1)                 # Fahrt zurück zur Autobahn
m.pop(ev('lohn', at('fünfzehn', 1)) + 0.1, 0.03, 1.05)                 # Schild „15 €“
m.pop(ev('kohle', at('zweitausenddreißig')) + 0.1, 0.03, 0.95)         # Schild „2030“
m.pop(ev('ticket', at('neunundvierzig')) + 0.1, 0.03, 1.1)             # Schild „49 €“

# ---------- Ginge sofort ----------
m.pop(ev('haken1', at('Mindestlohn', 1)) + 0.25, 0.035, 1.15)          # grünes Haken-Fähnchen am Betrieb
m.pop(ev('haken2', at('Kohle')) + 0.25, 0.035, 1.25)                   # … am Kraftwerk
m.click(ev('umstritten', at('Ob')) + 0.25, 0.03, 1)                    # Anhänger „umstritten“

# ---------- Folgen ----------
m.pop(at('folg') - 0.05, 0.045, 0.9); m.click(at('folg') + 0.1, 0.035, 1)

# ---------- Blockiert: Absperrband und Siegel ----------
seal = cut(snd(S + 'sign.48k.wav'), 0.09, 0.26, 0.002, 0.06)           # Epidemic „Road Sign, Plastic, Movement On Road“
m.add(seal, ev('siegel1', at('Schuldenbremse')) + 0.35, 0.16)
m.add(rate(seal, 1.06), ev('siegel2', at('Wahlalter')) + 0.35, 0.14)
m.add(rate(seal, 0.94), ev('siegel3', at('Vermögensteuer')) + 0.35, 0.16)

# ---------- Bundesrat, EU, Baden-Württemberg ----------
m.pop(ev('n31', at('einunddreißig')) + 0.2, 0.035, 1.0)                # 31 Stifte grün
m.pop(ev('eu', at('EU')) + 0.05, 0.03, 0.9)                            # Schild „EU“
m.whoosh(ev('bw_fahrt', at('Im')) + 0.5, 0.02, 1)                      # Fahrt zur Länderkarte
m.pop(ev('bw', at('Baden-Württemberg')) + 0.3, 0.035, 1.1)             # Baden-Württemberg hebt sich
m.whoosh(ev('totale', at('Welche')) + 0.3, 0.022, 0)                   # Schlussfahrt zur Totale
for k, v in sorted(EV.items()):                                         # Schnitte zwischen den Modellen: nur ein sehr leiser Whoosh
    if k.startswith('cut_'): m.whoosh(v, 0.018, int(k[4:] or 0) % 2)
m.outro()
m.write('gruene', voice='voice/voice.mp3')
_TMP = os.path.join(tempfile.gettempdir(), '_gruene.flac')
for k in ('music', 'fx'):
    f = f'mix_gruene_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
