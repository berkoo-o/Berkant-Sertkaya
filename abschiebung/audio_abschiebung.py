# Ton für „Warum scheitern so viele Abschiebungen?“ (19.12.2026): python3 audio_abschiebung.py [displaced|coast|journalists|aero|fragment] [-v]  (im Ordner abschiebung/)
# → mix_abschiebung_music.flac und mix_abschiebung_fx.flac. Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
# Das Klappern der Fallblatt-Tafel wird aus flaps.json gebaut (jeder Klappenfall der Tafel, aus window.FLAPS der Seite, Videozeit): ein kurzer Klick je Klappe.
# Musik und Geräusche liegen in israel/sfx/epidemic/ und wirecard/sfx/epidemic/ (nicht im Repository), IDs in SOUNDS.md. Weniger ist mehr.
import sys, os, json, re, subprocess, tempfile
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, hp, lp, SR
E, E2 = 'israel/sfx/epidemic/', 'wirecard/sfx/epidemic/'
WORDS = [w for w in json.load(open('voice/words.json', encoding='utf-8'))['words'] if w['type'] == 'word' and not w['text'].startswith('[') and not w['text'].endswith(']')]
clean = lambda s: re.sub(r'[.,:;?!„“"]', '', s)
def at(word, n=0, end=False):
    m = [w for w in WORDS if clean(w['text']) == word]
    return m[n]['end' if end else 'start']
TM = {k: at(*v) if isinstance(v, tuple) else at(v) for k, v in dict(j2025='Zweitausendfünfundzwanzig', fast2=('Fast', 1), mehr='Mehr', in21='In', n21='einundzwanzigtausend',
      warum='warum', andere='Andere', papiere='ungültigen', medi='medizinischen', flug='Fluggesellschaft', ausreise='Ausreisepflichtig', mehr2=('Mehr', 1), pass_='Pass',
      abgeschoben='Abgeschoben', im='Im', fuenftel='Fünftel', folg='folg', billig='Billig', an='An', n33='dreiunddreißig', n75='fünfundsiebzig').items()}
TM['ende'] = at('Kommentare', 0, True)
VO = 0.15; vid = lambda t: t - VO          # Zeiten aus src/video.js (Videozeit) → Stimm-Zeit
OUT = TM['ende'] + 0.5; END_V = OUT + 3.0
MUSIC = {'displaced': E2 + 'music_displaced.48k.wav', 'coast': E2 + 'music_coast_phase.48k.wav', 'journalists': E + 'music_journalists_dream.48k.wav',
         'aero': E + 'music_aero.48k.wav', 'fragment': E + 'music_fragment.48k.wav'}
CHOSEN = 'displaced'   # Vorschau; die Auswahl trifft der Nutzer
PICK = next((a for a in sys.argv[1:] if a in MUSIC), CHOSEN)
NAME = 'abschiebung' if PICK == CHOSEN else 'abschiebung_' + PICK
m = Mix(OUT, END_V, files={'whoosh': E + 'whoosh.48k.wav', 'clicks': E + 'clicks.48k.wav', 'pop': E + 'pop.48k.wav', 'glock': E + 'glock.48k.wav', 'music': MUSIC[PICK]})

# ---------- Fallblatt-Tafel: ein kurzer, heller Klick je Klappe ----------
ck = snd(E + 'clicks.48k.wav')
TICKS = []
for a in (0.0, 0.55, 1.12):
    i0 = int(a * SR) + int(np.argmax(np.abs(ck[int(a * SR):int((a + 0.1) * SR)])))
    y = ck[max(0, i0 - 24):i0 + int(0.018 * SR)]; y = y * np.minimum(1, np.linspace(1.4, 0, len(y)) ** 2); TICKS.append(hp(y, 900))
FL = json.load(open('flaps.json'))['flaps']
rng = np.random.default_rng(5); rat = np.zeros(int(SR * 16))
for t in FL:
    if rng.random() > 0.55: continue                      # nicht jede Klappe einzeln, sonst wird es Rauschen
    tk = rate(TICKS[rng.integers(3)], 0.85 + rng.random() * 0.4); i = int((t - VO) * SR)
    if 0 <= i < len(rat) - len(tk): rat[i:i + len(tk)] += tk * (0.55 + 0.45 * rng.random())
rat = lp(rat, 9000); rat /= np.percentile(np.abs(rat[rat != 0]), 99.5) + 1e-9
tt = np.arange(len(rat)) / SR
rat *= np.where(tt < 3.0, 1.0, 0.36)                      # Einstieg kräftiger, die beiden Zahlenwechsel leiser
m.add(np.clip(rat, -1.4, 1.4), 0.0, 0.36)

# ---------- Einstellungen und Match-Cuts ----------
m.whoosh(vid(15.6), 0.026, 0)                              # Kranfahrt Tafel → Spielsteine (schnellste Stelle der Fahrt)
m.click(TM['n21'] - 0.05, 0.03, 2)                         # gestrichelter Umriss beginnt
STAMP_V = 45.85                                            # Videozeit, in der der Stempel auf die Duldung trifft (src/video.js)
m.add(snd('abschiebung/sfx/stamp.48k.wav'), vid(STAMP_V) - 0.108, 0.14)  # Stempel (Soundza „Traditional Rubber Stamp“, Aufprall 108 ms nach Dateibeginn)
m.whoosh(vid(50.4), 0.018, 1)                              # Kamera hebt sich über den Schreibtisch zu den Säulen
m.whoosh(TM['billig'], 0.04, 0)                            # Fenster → Vorfeld
m.whoosh(TM['an'] - 1.0, 0.022, 1)                         # Dach der Kabine hebt ab
# ---------- Etiketten und Zahlen (nur leise) ----------
m.pop(TM['warum'] + 0.05, 0.03, 1.0)
m.pop(TM['papiere'] + 0.1, 0.03, 1.05); m.pop(TM['medi'] + 0.1, 0.03, 1.1); m.pop(TM['flug'] + 0.1, 0.03, 1.0)
m.pop(TM['mehr2'] + 0.95, 0.03, 0.95)                      # „Duldung“
m.pop(TM['pass_'] + 0.1, 0.035, 1.0)                       # „Pass fehlt“
m.pop(TM['abgeschoben'] + 1.0 + 4 * 0.32 + 0.6, 0.04, 0.9) # Säule 2025 steht
m.pop(TM['im'] + 0.9 + 0.45 + 0.6, 0.035, 1.0)              # Halbjahr 2026 steht
m.pop(TM['fuenftel'] + 0.05, 0.03, 1.1)                     # −18 %
m.pop(TM['folg'] - 0.05, 0.045, 0.9); m.click(TM['folg'] + 0.1, 0.035, 1)
m.pop(TM['n33'] + 0.05, 0.03, 1.0); m.pop(TM['n75'] + 0.05, 0.03, 1.05)
m.outro()
m.write(NAME, voice='voice/voice.mp3')
_TMP = os.path.join(tempfile.gettempdir(), f'_{NAME}.flac')
for k in ('music', 'fx'):
    f = f'mix_{NAME}_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.6dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=false,aresample=48000', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', _TMP], check=True); os.replace(_TMP, f)
