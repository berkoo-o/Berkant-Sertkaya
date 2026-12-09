# Ton für „Blitzer“ (Cockpit-Fahrt): python3 audio_blitzer.py [-v]  (im Ordner blitzer/)
# → mix_blitzer_music.flac und mix_blitzer_fx.flac. Alle Zeiten sind Stimm-Zeiten (voice/words.json); im Video beginnt die Stimme bei 0,15 s.
# Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository). Weniger ist mehr: Effekte nur dort, wo man die Bewegung sieht.
import sys, os, subprocess
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, lp, hp, SR
OUT, END_V = 75.3, 78.3          # wie OUT0 und END_V in src/fahrt.js
m = Mix(OUT, END_V)
g = lambda n: snd('blitzer/sfx/epidemic/' + n + '.48k.wav')
env = lambda t, pts: np.interp(t, [p[0] for p in pts], [p[1] for p in pts])

# Innenraum: leises, gedämpftes Fahrgeräusch eines Elektroautos über die ganze Fahrt; wird am Ende mit dem Auto langsamer und leiser
# Schläge und Rumpler werden geglättet (schnelle Hüllkurve höchstens 3 dB über der langsamen), damit nur ein gleichmäßiges Rauschen bleibt
def smooth_bed(x):
    def rms(w):
        n = int(w * SR); c = np.concatenate([[0], np.cumsum(x ** 2)]); i = np.arange(len(x)); lo, hi = np.clip(i - n // 2, 0, len(x)), np.clip(i + n // 2, 0, len(x))
        return np.sqrt((c[hi] - c[lo]) / np.maximum(hi - lo, 1)) + 1e-9
    fast, slow = rms(0.04), rms(1.5); return x * np.minimum(1.0, 1.41 * slow / fast)
d = END_V + 0.4; bed = smooth_bed(lp(cut(g('interior'), 117.0, d, 0.3, 0.8), 1600)); bed /= np.max(np.abs(bed)); t = np.arange(len(bed)) / SR
m.add(bed * env(t, [(0, 0), (0.4, 1), (51.3, 1), (55.3, 0.42), (58.7, 0.42), (61.7, 0.95), (66.4, 0.95), (67.4, 1.15), (72.4, 1.15), (73.6, 0.66), (d, 0.5)]), -0.15, 0.09)   # leiser beim Halt an der Polizei, im Rathaus-Durchgang etwas voller
# Handy: Warnton der Blitzer-App, wenn die Warnung erscheint, und beim Bußgeld-Bildschirm
nt = g('notify')
for tt, gg, r in [(0.45, 0.13, 1.0), (30.5, 0.08, 1.0), (46.4, 0.09, 1.0), (49.95, 0.1, 0.89)]: m.add(rate(nt, r), tt, gg)
# Blitze: kurzer Blitz-Knall mit Verschluss-Klick; die Säule im Hook deutlich, die entfernten leiser
fl, sh = g('flash'), cut(g('flash2'), 0.27, 0.35, 0.002, 0.15)
for tt, gg in [(2.62, 0.2), (10.5, 0.1), (11.5, 0.11), (12.95, 0.09), (34.42, 0.09), (36.52, 0.12), (39.58, 0.15)]:
    m.add(cut(fl, 0.0, 1.6, 0.001, 0.5), tt - 0.02, gg); m.add(sh, tt - 0.05, gg * 0.45)
# Blitzerfoto springt ins Bild (kleiner Pop) und gleitet wieder hinaus (leiser Whoosh); HUD-Karte erscheint (heller Klick)
m.pop(2.8, 0.05, 0.85); m.whoosh(4.95, 0.05, 0); m.click(6.6, 0.05, 1)
# Blinker im HUD: Ticken des Blinkerrelais (Klickabstand auf 1/3 s angepasst, wie die Pfeile im HUD)
bk = rate(g('blinker'), 0.3214 / 0.3333)
for a_, b_ in [(16.5, 19.8), (22.9, 26.2), (50.6, 54.2), (59.2, 61.8)]: m.add(cut(bk, 0.156 - 0.01, b_ - a_ + 0.05, 0.002, 0.05), a_ - 0.01, 0.07)
# Bußgeldbescheide: Papier gleitet ins Auto
lt = g('letter')
for tt in (34.55, 36.65, 39.72): m.add(lt, tt - 0.12, 0.08)
# Polizei: ein kurzer, gedämpfter Sirenen-Stoß, wenn wir rechts ranfahren (Blaulicht blinkt die ganze Zeit)
m.add(lp(cut(g('siren'), 0.08, 0.7, 0.004, 0.12), 3000), 50.7, 0.05)
# Einfahrt unter das Rathaus
m.whoosh(66.3, 0.04, 1)
# Gegenverkehr: gedämpftes Vorbeifahren (durch die Scheiben), Spitze genau beim Vorbeifahren; der Bus tiefer
pb = lp(g('passby'), 2400)
for tt, gg, r in [(6.0, 0.07, 1.0), (16.2, 0.06, 1.05), (27.6, 0.08, 0.82), (31.0, 0.06, 1.0), (37.5, 0.055, 0.95), (44.0, 0.05, 1.02)]:
    m.add(rate(pb, r), tt - 1.55 / r, gg)
# Frage-Karte mit A und B
m.pop(67.5, 0.045, 1.0); m.click(72.05, 0.08, 2); m.click(73.65, 0.08, 0)
m.outro()
m.write('blitzer')
# Lautheit genau auf −14 LUFS nachziehen (loudnorm bleibt wegen des leisen Outros knapp darunter), Spitzen mit dem Limiter abfangen
for k in ('music', 'fx'):
    f = f'mix_blitzer_{k}.flac'; r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(r[r.rindex("I:"):].split()[1]); gain = -14.0 - I + 0.3   # +0,3 dB gleicht den Limiter aus
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', f'volume={gain:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_blitzer.flac'], check=True); os.replace('/tmp/_blitzer.flac', f)
    print(k, f'{I:.1f} LUFS → +{gain:.1f} dB')
