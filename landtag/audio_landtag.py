# Ton für „Feueralarm beim Amtseid“ (Architekturmodell des Plenarsaals): python3 audio_landtag.py  (im Ordner landtag/)
# → mix_landtag_music.flac und mix_landtag_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json); im Video beginnt die Stimme bei 0,15 s.
# Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository). Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
# Die Aufnahme aus dem Koffer ist nur ein leises Lautsprecher-Knistern, die echte Stimme von Margot Friedländer wird bewusst nicht verwendet.
import sys, os, subprocess
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, lp, hp, SR
OUT, END_V = 63.4, 66.4          # wie OUT0 und END_V in src/saal.js
AL0, AL1 = 41.55, 49.7           # Feueralarm (Story-Zeit = Stimm-Zeit nach dem Rückspulen)
m = Mix(OUT, END_V)
g = lambda n: snd('landtag/sfx/epidemic/' + n + '.48k.wav')

def bell(dur):
    """Durchgehendes Klingeln aus dem lauten Teil der Alarmglocke (9,3–12,9 s), weich überblendet geloopt."""
    seg, xf = g('alarm')[int(9.3 * SR):int(12.9 * SR)], int(0.25 * SR)
    out = seg.copy()
    while len(out) < dur * SR:
        r = np.linspace(0, 1, xf); out = np.concatenate([out[:-xf], out[-xf:] * (1 - r) + seg[:xf] * r, seg[xf:]])
    return out[:int(dur * SR)]

def env(t, pts):
    """Lautstärkekurve aus (Zeit, Pegel)-Punkten, linear dazwischen."""
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])

# Alarm am 09.12.2026 auf Wunsch des Nutzers um rund 4 dB leiser („etwas zu laut“)
# Einstieg: der Alarm läuft schon im ersten Bild (Warnlicht pulsiert), kurz deutlich, dann leise unter der Stimme bis zum Rückspulen
d = 6.62; t = np.arange(int(d * SR)) / SR
m.add(bell(d) * env(t, [(0, 0.23), (0.12, 0.23), (0.5, 0.1), (6.3, 0.1), (6.62, 0)]), 0.0, 1.0)
# Rückspulen (6,55–7,9 s): Taste, schnelles Spulen, Stopp-Klick
rw = g('rewind')
m.add(cut(rw, 0.05, 0.25, 0.002, 0.08), 6.55 - 0.03, 0.22)
m.add(rate(cut(rw, 0.3, 1.9, 0.05, 0.25), 1.45), 6.62, 1.3)
m.add(cut(rw, 2.25, 0.3, 0.002, 0.1), 7.9 - 0.05, 0.25)
# Kamerafahrten zum Koffer, zur Auszählung, zum Rednerpult und zur Schlussansicht
for i, c in enumerate([10.7, 25.0, 37.75, 53.7]): m.whoosh(c, 0.08, i)
# Der Koffer: Lautsprecher-Knistern, sobald die blauen Wellen erscheinen, danach ganz leise, bis der Saaldiener ihn nimmt
cr = cut(g('crackle'), 0.5, 9.6, 0.15, 0.6); cr = lp(hp(cr, 700), 3200)
t = np.arange(len(cr)) / SR
m.add(cr * env(t, [(0, 0.0), (0.15, 0.2), (1.6, 0.2), (2.6, 0.06), (8.6, 0.06), (9.4, 0.0)]), 14.55, 1.0)
# Saaldiener kommt durch die Seitentür und geht wieder hinaus (Tür öffnet 18,0 und 27,7 s), Notausgang beim Alarm (44,0 s)
door = cut(g('door'), 0.25, 0.85, 0.005, 0.3)
for tt, gg in [(18.0, 0.09), (27.7, 0.07), (44.0, 0.1)]: m.add(door, tt - 0.12, gg)
# Stimmzettel fallen in die Urne (nur die zwei, die man im Bild sieht)
for tt in (25.95, 28.54): m.add(cut(g('ballot'), 0.03, 0.25, 0.002, 0.1), tt - 0.03, 0.12)
# Anzeigetafel: 41 Stimmen stehen, 44 Stimmen stehen, „+5“ erscheint
m.click(26.35, 0.08, 0); m.click(30.95, 0.08, 1); m.pop(34.3, 0.05, 1.0)
# Wahlkabine: Vorhang geht zu
m.add(cut(g('curtain'), 1.9, 0.85, 0.01, 0.25), 37.45, 0.08)
# Feueralarm beim Amtseid: kurz deutlich auf „Feueralarm schrillt“, dann leise unter der Stimme, aus mit dem Warnlicht
d = AL1 - AL0 + 0.5; t = np.arange(int(d * SR)) / SR
m.add(bell(d) * env(t, [(0, 0.0), (0.04, 0.21), (0.6, 0.21), (1.3, 0.14), (1.45, 0.1), (d - 0.6, 0.09), (d, 0.0)]), AL0, 1.0)
# Lupe (Auswertung mit dem LKA), Frage-Karte mit A und B
m.pop(49.85, 0.04, 0.9); m.pop(56.95, 0.045, 1.0); m.click(57.94, 0.08, 2); m.click(60.10, 0.08, 0)
m.outro()
m.write('landtag')
for k in ('music', 'fx'):
    f = f'mix_landtag_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=2.4dB,alimiter=limit=0.8:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_landtag.flac'], check=True); os.replace('/tmp/_landtag.flac', f)
