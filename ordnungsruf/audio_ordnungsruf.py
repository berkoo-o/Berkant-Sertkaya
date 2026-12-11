# Ton für „Ordnungsruf im Bundestag“ (Reichstag als Architekturmodell): python3 audio_ordnungsruf.py  (im Ordner ordnungsruf/)
# → mix_ordnungsruf_music.flac und mix_ordnungsruf_fx.flac. Im Video beginnt die Stimme bei 0,15 s.
# Seit dem neuen Einstieg (11.12.2026) ist voice/voice.flac 1,72 s länger. Die Zeiten unten stehen wie in src/video.js in der alten Stimm-Zeit
# und werden mit N() in die neue Zeit umgerechnet (Umkehrung von R in src/video.js); Einstieg-Sounds stehen direkt in neuer Zeit.
# Liste der Sounds in SOUNDS.md, die Dateien liegen in sfx/ (nicht im Repository). Weniger ist mehr: Effekte nur an Schlüsselstellen mit sichtbarer Bewegung.
import sys, os, subprocess
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, lp, hp, SR
D0, D1 = 2.32, 1.72
def R(vn): u = min(max((vn - 7.55) / 1.75, 0.0), 1.0); return vn - (D0 + (D1 - D0) * u * u * (3 - 2 * u))
def N(vo):
    lo, hi = vo + 1.0, vo + 3.0
    for _ in range(60):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if R(mid) < vo else (lo, mid)
    return (lo + hi) / 2
OUT, END_V = 92.55 + D1, 95.55 + D1        # OUT0 und END_V aus src/video.js, in neuer Zeit
m = Mix(OUT, END_V)
add = lambda s_, t_, g_=1.0: m.add(s_, N(t_), g_); click = lambda t_, *a: m.click(N(t_), *a); pop = lambda t_, *a: m.pop(N(t_), *a); whoosh = lambda t_, *a: m.whoosh(N(t_), *a)
g = lambda n: snd('ordnungsruf/sfx/epidemic/' + n + '.48k.wav')

# Schimpfwort im Fischer-Zitat (84,68–85,28 s) stumm schalten und durch einen leisen Piepton ersetzen, passend zum schwarzen Balken im Bild
CEN0, CEN1 = N(84.66), N(85.30)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'voice/voice.flac', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '/tmp/_ord_voice.raw'], check=True)
v = np.fromfile('/tmp/_ord_voice.raw', dtype=np.float32).astype(np.float64); t = np.arange(len(v)) / SR
v *= 1 - np.clip(np.minimum((t - CEN0) / 0.012, (CEN1 - t) / 0.012), 0, 1)
wavfile.write('/tmp/_ord_voice_cens.wav', SR, v.astype(np.float32))
bt = np.arange(int((CEN1 - CEN0 - 0.04) * SR)) / SR
beep = np.sin(2 * np.pi * 1000 * bt) * np.clip(np.minimum(bt / 0.008, (bt[-1] - bt) / 0.012), 0, 1)
m.add(beep, CEN0 + 0.02, 0.12)

# Einstieg (neue Zeit): Nadel fällt in den Platz (zwei kleine Aufsetzer), zwei Sprechblasen ploppen bei „Zwischenrufe“ auf
m.click(1.04 + D0, 0.07, 2); m.click(1.33 + D0, 0.025, 2)
m.pop(6.72, 0.035, 1.2); m.pop(7.02, 0.035, 1.35)
# Nadel hebt sich nach dem Geld-Abschnitt heraus (leiser Klick)
click(32.1, 0.03, 2)
# Zwischenrufe aus drei Fraktionen (8,35 / 8,85 / 9,35 s), ganz leise
for k, tt in enumerate((8.35, 8.85, 9.35)): pop(tt, 0.022, 1.15 + 0.08 * k)
# Kamerafahrten zwischen den Stationen (Mitte der Fahrt)
for i, c in enumerate([3.6, 10.7, 21.3, 32.05, 37.35, 55.2, 69.35, 75.3, 86.05]): whoosh(c, 0.065, i)
# Glocke des Präsidiums: einmal beim Ordnungsruf, dreimal beim Zählen
bell = cut(g('handbell'), 0.0, 0.62, 0.002, 0.25)
add(bell, 11.95, 0.13)
for k, tt in enumerate((17.92, 18.47, 19.02)): add(rate(bell, 1 + 0.02 * k), tt, 0.11)
# Protokollblatt steigt auf, Mikrofon geht aus
add(cut(g('pages_flip'), 0.05, 0.45, 0.004, 0.15), 13.45, 0.1)
click(19.88, 0.05, 0)
# Zähler 1–2–3 über der Saalmitte bei „drei Ordnungsrufe“ (ganz leise)
for k, tt in enumerate((26.12, 26.45, 26.78)): pop(tt, 0.025, 1.0 + 0.1 * k)
# Scheinbündel landen auf dem Stapel (je zwei hörbare Aufsetzer pro 2.000 €)
pile, drop = cut(g('pile_drop'), 0.0, 0.35, 0.002, 0.1), cut(g('paper_drop'), 0.0, 0.25, 0.002, 0.08)
for t0 in (28.45, 30.62): add(pile, t0 + 0.17, 0.14); add(drop, t0 + 0.5, 0.1)
# Ausschluss-Leiste erscheint
click(31.8, 0.06, 1)
# Papierstapel wachsen, Zahl ploppt oben auf
flip = cut(g('pages_flip'), 0.0, 0.9, 0.01, 0.3)
for a, lab in ((39.0, 42.16), (45.55, 45.64), (52.95, 53.12), (70.75, 72.8)): add(flip, a, 0.06); pop(lab, 0.035, 1.1)
# Sitze werden grau (nur AfD bleibt), Linke kommt dazu
click(56.25, 0.05, 1); click(65.3, 0.05, 1)
# Zitat-Karte, Frage-Karte
pop(82.2, 0.045, 1.0); pop(85.95, 0.045, 1.0)
m.outro()
m.write('ordnungsruf', voice='/tmp/_ord_voice_cens.wav')
LU = lambda f: float([l.split()[1] for l in subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines() if l.strip().startswith('I:')][-1])
for k in ('music', 'fx'):   # nach dem Limiter fehlt etwa 1 dB: nachziehen auf −14 LUFS
    f = f'mix_ordnungsruf_{k}.flac'
    for _ in range(2):
        d = -14.0 - LU(f)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', f'volume={d + 0.1:.2f}dB,alimiter=limit=0.8:attack=2:release=60:level=false,alimiter=limit=0.8:attack=1:release=40:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_ord.flac'], check=True)
        os.replace('/tmp/_ord.flac', f)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print(f, [l.strip() for l in r.splitlines() if l.strip().startswith('I:')][-1])
