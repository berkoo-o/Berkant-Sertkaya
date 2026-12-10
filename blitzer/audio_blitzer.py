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

# Innenraum: leises, gedämpftes Fahrgeräusch eines Elektroautos über die ganze Fahrt; leiser, solange die Kamera draußen ist (Hook, Blick von oben, Polizei und Ende)
# Schläge und Rumpler werden geglättet (schnelle Hüllkurve höchstens 3 dB über der langsamen), damit nur ein gleichmäßiges Rauschen bleibt
def smooth_bed(x):
    def rms(w):
        n = int(w * SR); c = np.concatenate([[0], np.cumsum(x ** 2)]); i = np.arange(len(x)); lo, hi = np.clip(i - n // 2, 0, len(x)), np.clip(i + n // 2, 0, len(x))
        return np.sqrt((c[hi] - c[lo]) / np.maximum(hi - lo, 1)) + 1e-9
    fast, slow = rms(0.04), rms(1.5); return x * np.minimum(1.0, 1.41 * slow / fast)
d = END_V + 0.4; bed = smooth_bed(lp(cut(g('interior'), 117.0, d, 0.3, 0.8), 1600)); bed /= np.max(np.abs(bed)); t = np.arange(len(bed)) / SR
m.add(bed * env(t, [(0, 0), (0.4, 0.5), (5.4, 0.5), (6.2, 1), (13.1, 1), (13.9, 0.5), (28.2, 0.5), (29.0, 1), (52.8, 1), (53.8, 0.5), (55.3, 0.3), (58.7, 0.3), (61.7, 0.5), (66.4, 0.5), (67.4, 0.62), (72.4, 0.62), (73.6, 0.42), (d, 0.35)]), -0.15, 0.09)   # beim Halt an der Polizei am leisesten, im Rathaus-Durchgang etwas voller
# Handy: Warnton der Blitzer-App, wenn die Warnung erscheint, und beim Bußgeld-Bildschirm (im Hook nicht, da ist die Kamera draußen und das Handy nicht zu sehen)
nt = g('notify')
for tt, gg, r in [(30.5, 0.08, 1.0), (46.4, 0.09, 1.0), (49.95, 0.1, 0.89)]: m.add(rate(nt, r), tt, gg)
# Blitze: kurzer Blitz-Knall mit Verschluss-Klick; die Säule im Hook deutlich, die entfernten leiser
fl, sh = g('flash'), cut(g('flash2'), 0.27, 0.35, 0.002, 0.15)
for tt, gg in [(2.62, 0.2), (10.5, 0.1), (11.5, 0.11), (34.42, 0.09), (36.52, 0.12), (39.58, 0.15)]:
    m.add(cut(fl, 0.0, 1.6, 0.001, 0.5), tt - 0.02, gg); m.add(sh, tt - 0.05, gg * 0.45)
# Blitzerfoto springt ins Bild (kleiner Pop); ein leiser Whoosh trägt das Foto hinaus und die Kamera durchs Fenster ins Auto; HUD-Karte erscheint (heller Klick)
m.pop(2.8, 0.05, 0.85); m.whoosh(5.2, 0.045, 0); m.click(6.6, 0.05, 1)
# Kamera schwebt durchs offene Fahrerfenster hinaus und wieder hinein: jeweils ein sehr leiser Whoosh
for tt, i in [(13.3, 1), (28.5, 0), (53.0, 1)]: m.whoosh(tt, 0.032, i)
# Bußgeldbescheid (nur beim dritten Blitz mit Punkt): Papier gleitet ins Auto
m.add(g('letter'), 39.72 - 0.12, 0.08)
# Einfahrt unter das Rathaus
m.whoosh(66.3, 0.03, 0)
# Gegenverkehr: Vorbeifahren mit der Spitze genau dann, wenn das Auto die Kamera passiert (Zeiten wie der Plan in src/fahrt.js);
# drinnen gedämpft durch die Scheiben, draußen (Transporter, Bus) offener; der Bus tiefer
pb, pbo = lp(g('passby'), 2400), lp(g('passby'), 5500)
for tt, gg, r, x in [(8.5, 0.07, 1.0, pb), (18.8, 0.05, 1.05, pbo), (24.0, 0.06, 0.82, pbo), (31.0, 0.06, 1.0, pb), (37.5, 0.055, 0.95, pb), (44.0, 0.05, 1.02, pb)]:
    m.add(rate(x, r), tt - 1.55 / r, gg)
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
