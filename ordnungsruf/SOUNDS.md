# Ordnungsruf – Sounds

Alle Zeiten sind Stimm-Zeiten der ersten Fassung (im Video + 0,15 s). Seit Fassung 2 (neuer Einstieg) liegt alles ab „Wer im Bundestag beleidigt …“ 1,72 s später; `audio_ordnungsruf.py` rechnet das mit `N()` um. Neu in Fassung 2: leiser Klick, wenn die Nadel nach dem Geld-Abschnitt verschwindet. Gemischt mit `audio_ordnungsruf.py`, Dateien in `ordnungsruf/sfx/epidemic/` (nicht im Repository).

| Datei | Quelle | ID | Einsatz |
|---|---|---|---|
| handbell | Epidemic Sound, „Bells, Handbell, Small, Ring, Multiple“ | 0c800fea-8ee4-49d5-b84e-545d28bc5df4 | Glocke des Präsidiums bei 11,95 s und dreimal beim Zählen (17,92 / 18,47 / 19,02 s) |
| pile_drop | Epidemic Sound, „Objects, Book, Books, Pile Of School Homework, Drop Down On Table“ | 42c2a242-c964-43b2-b677-a7a4210a53c2 | erstes Scheinbündel landet (28,62 und 30,79 s) |
| paper_drop | Epidemic Sound, „Paper, Impact, Letter, Drop On Table 01“ | 2fb983f3-0a80-461a-9f65-0ea66186e570 | letztes Scheinbündel landet (28,95 und 31,12 s) |
| pages_flip | Epidemic Sound (aus `gutschein/sfx/`) | siehe gutschein/SOUNDS.md | Protokollblatt (13,45 s), wachsende Papierstapel (41,7 / 45,55 / 52,95 / 70,75 s) |
| whoosh, clicks | vom Nutzer geliefert (`rundfunk/sfx/`, über `kit/mix.py`) | – | Kamerafahrten, Nadel, Mikrofon, Ausschluss-Leiste, Sitzfarben |
| pop | Epidemic Sound (`vermoegen/sfx/epidemic/pop`) | – | Sprechblasen, Zahlen über den Säulen, Zitat- und Frage-Karte, Outro |
| glock | Soundza (`jahr2027/sfx/soundza/glock`) | – | Outro-Punkt |
| Piepton | selbst erzeugt (1 kHz Sinus) | – | ersetzt das Schimpfwort im Fischer-Zitat (84,66–85,30 s), passend zum schwarzen Balken |
| Musik | Epidemic Sound, „Radar Focus“ (Blue Saga) | – | durchgehend, wie in `kit/mix.py` |

Lautheit: beide Fassungen −14,2 LUFS, True Peak −0,8 dBFS. Der Piepton liegt etwa 12 dB unter der Stimme, alle anderen Effekte mindestens 16 dB darunter.
