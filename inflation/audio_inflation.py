# Ton für „So viel ist dein Geld in 10 Jahren noch wert“ (Knolling, Einkauf von oben): python3 audio_inflation.py  (im Ordner inflation/)  → mix_inflation_music.flac, mix_inflation_fx.flac
# Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s. Liste der Sounds in SOUNDS.md.
# Weniger ist mehr: kein Klangbett (stiller Tisch von oben), je Station nur die Karte, die rote Münzwelle und das Ergebnis, sanfte Whooshes bei den fünf Kamerafahrten.
import sys, os, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from mix import Mix, snd, cut, rate, SR, VO
OUT, END_V = 57.2, 60.85
m = Mix(OUT, END_V)
rf = lambda n: snd('rundfunk/sfx/epidemic/' + n + '.48k.wav'); jr = lambda n: snd('jahr2027/sfx/epidemic/' + n + '.48k.wav'); sc = lambda n: snd('schatten/sfx/epidemic/' + n + '.48k.wav')
# „nur noch das hier“: Wein, Kaffee und Käse werden nacheinander nach rechts aus dem Bild gezogen (Rutschen ab 5.65 / 5.77 / 5.89)
m.add(cut(sc('swipe'), 0.0, 0.5, 0.003, 0.2), 5.66, 0.05); m.add(cut(sc('swipe'), 0.0, 0.5, 0.003, 0.2), 5.9, 0.035)
# Kamerafahrten (Mitte jeder Fahrt): zum Kassenbon, zu Station 1, 2, 3 und zurück auf den ganzen Tisch
for i, c in enumerate([8.0, 19.9, 25.7, 38.8]): m.whoosh(c, 0.045, i)
m.whoosh(49.9, 0.055, 0)
# der Kassenbon: ein Klick, wenn bei „zwei Prozent pro Jahr“ das Jahr 2027 mit 102,00 € erscheint (11.75); dann zählt er 2028 bis 2036 hoch (15.00–17.64)
# mit leisem Drucken darunter und einem Klick, wenn 121,90 € stehen
m.click(11.75, 0.05, 2); m.add(cut(jr('receipt_print'), 0.1, 2.65, 0.05, 0.35), 15.0, 0.035); m.click(17.64, 0.06, 0)
# drei Stationen: Karte ploppt auf, die verlorenen Münzen werden in einer Welle rot (Rasseln), dann steht das Ergebnis auf der Karte
# Station 1: eine Welle (22.2); Station 2: Jahr für Jahr, Rasseln nur beim Sprung 2022 (31.5, sechs Münzen); Station 3: zehn schnelle Schritte ab 43.0
for card, rattles, res, i in [(20.75, [(22.2, 0.05)], 23.65, 0), (26.75, [(31.5, 0.05)], 36.0, 1), (39.75, [(43.0, 0.05), (44.5, 0.035)], 46.45, 2)]:
    m.pop(card, 0.05, 1.0 + 0.05 * i)
    for tr, g in rattles: m.add(cut(rf('coins_handful'), 0.0, 1.2, 0.004, 0.4), tr - 0.12, g)
    m.click(res + 0.15, 0.055, 1 + i % 2)
m.outro()
m.write('inflation')
# etwas lauter wie bei den letzten Videos: +1,4 dB in einen Limiter (True Peak etwa −1,4 dBFS)
for k in ('music', 'fx'):
    f = f'mix_inflation_{k}.flac'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f, '-af', 'volume=1.4dB,alimiter=limit=0.78:attack=3:release=60:level=false', '-ar', '48000', '-c:a', 'flac', '-sample_fmt', 's32', '/tmp/_inflation.flac'], check=True); os.replace('/tmp/_inflation.flac', f)
