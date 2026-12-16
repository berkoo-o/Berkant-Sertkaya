# Ton für „Siegmunds 100-Tage-Plan“ (weißes Architekturmodell): python3 audio_hunderttage.py  (im Ordner hunderttage/)
# → mix_hunderttage_music.flac und mix_hunderttage_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json); im Video beginnt die Stimme bei 0,15 s.
# Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository). Weniger ist mehr: Effekte nur an Schlüsselstellen mit sichtbarer Bewegung.
import sys, os, subprocess
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, lp, hp, SR
OUT, END_V = 90.45, 93.45        # wie OUT0 und END_V in src/plan.js
m = Mix(OUT, END_V)
g = lambda n: snd('hunderttage/sfx/epidemic/' + n + '.48k.wav')

def hits(x, n, thr=0.25):
    """Die n lautesten einzelnen Chip-Klacker (je 0,12 s) aus der Aufnahme."""
    e = np.abs(x); h = int(0.02 * SR); env = np.array([e[i:i + h].max() for i in range(0, len(e) - h, h)])
    idx = [i for i in range(1, len(env) - 1) if env[i] >= env[i - 1] and env[i] > env[i + 1] and env[i] > thr * env.max()]
    idx = sorted(sorted(idx, key=lambda i: -env[i])[:n])
    return [cut(x, max(0, i * 0.02 - 0.01), 0.12, 0.002, 0.05) / (env[i] + 1e-9) for i in idx]

# Einstieg: Programmtafel baut sich auf (ein Klick), die 39 Sitze werden blau (ein weicher Klick)
m.click(4.62, 0.06, 2); m.click(7.2, 0.07, 1)   # Einstieg seit 11.12.2026: Frage zuerst, Tafel bei „Zehn Punkte“, Sitze bei „neununddreißig“
# Kamerafahrten zwischen den Stationen (Mitte der Fahrt)
for i, c in enumerate([10.0, 17.85, 38.55, 40.75, 46.65, 55.05, 65.75, 75.9, 81.95]): m.whoosh(c, 0.07, i)
# Regierungsbank: die acht Figuren erscheinen
m.pop(10.88, 0.04, 1.1)
# Roter Stift hakt ab (Ministerium, Corona-Ausschuss)
mk = cut(g('marker_line'), 0.0, 0.62, 0.003, 0.12)
for tt in (37.36, 42.9): m.add(mk, tt + 0.02, 0.16)
# Ein Ministerium verschwindet
m.pop(39.2, 0.06, 0.8)
# Waage: Spielsteine fallen in die Schalen (nur ein paar Klacker), das Holz knarzt, wenn sie kippt
ch = hits(g('chips'), 8)
for k, tt in enumerate(np.linspace(47.0, 48.45, 6)): m.add(ch[k % len(ch)], tt, 0.05)
for k, tt in enumerate(np.linspace(49.75, 51.35, 6)): m.add(ch[(k + 3) % len(ch)], tt, 0.05)
cr = cut(g('creak'), 0.0, 0.5, 0.005, 0.15)
m.add(cr, 47.55, 0.07); m.add(rate(cr, 0.92), 50.6, 0.08)
# Haushaltskoffer: Schloss „2027“ rüttelt
m.add(cut(g('padlock'), 0.0, 0.6, 0.002, 0.2), 56.35, 0.12)
# Sanduhr erscheint
m.pop(63.5, 0.045, 1.0)
# Jahreskalender klappt um: 2026 → 2027 → 2028
fl = cut(g('cards_deal'), 0.3, 0.32, 0.002, 0.08)
for tt in (69.95, 70.55): m.add(fl, tt - 0.03, 0.12)
# Wegweiser „Bundesgesetz“: zwei Schilder werden angehängt
wt = cut(g('wood_tap'), 0.05, 0.4, 0.002, 0.12)
for tt in (75.76, 76.72): m.add(wt, tt + 0.05, 0.1)
# Modellflugzeug fliegt bei „Abschiebungen“ hinter dem Wegweiser vorbei (76,45–80,1 s, Mitte des Bildes bei etwa 78,3 s): leiser, weich ein- und ausgeblendeter Überflug
m.add(lp(cut(g('plane'), 5.0, 5.8, 1.4, 1.8), 5000), 76.2, 0.14)
# Frage-Karte mit A und B
m.pop(83.95, 0.045, 1.0); m.click(88.08, 0.08, 2); m.click(89.2, 0.08, 0)
m.outro()
m.write('hunderttage', voice='voice/voice_v3.wav')
for k in ('music', 'fx'):
    f = f'mix_hunderttage_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=2.4dB,alimiter=limit=0.8:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_hunderttage.flac'], check=True); os.replace('/tmp/_hunderttage.flac', f)
