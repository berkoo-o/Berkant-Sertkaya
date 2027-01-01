# Ton – „Was wäre, wenn die Grünen allein regieren würden?“ (20.12.2026)

Gemischt wird im Ordner `gruene/` mit `python audio_gruene.py` (Stimme Take 2, Musik „Displaced“). Ergebnis sind `mix_gruene_music.flac` und `mix_gruene_fx.flac`, beide −14 LUFS und 97,6 s lang. Die Dateien in `gruene/sfx/` liegen nicht im Repository; sie lassen sich mit `node kit/epidemic.mjs get <id> gruene/sfx` (Geräusche) und `node kit/epidemic.mjs music <id> gruene/sfx` (Musik) neu laden und werden dann mit ffmpeg in 48 kHz Mono umgewandelt (`<name>.48k.wav`). Nichts ist KI-erzeugt.

| Datei | Quelle | ID | Einsatz (Sprechzeit) |
|---|---|---|---|
| `music_displaced.48k.wav` | Epidemic Sound, „Displaced“ (Robert Ruth, 110 BPM) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | durchgehend, leise unter der Stimme |
| `flap.48k.wav` | Epidemic Sound, „Toys, Misc, Plastic Flap, Close“ | dd202bc8-362b-45df-bbf5-87834fc00e10 | Klapptafel rastet auf „130“ ein (≈ 2,9 s) |
| `sign.48k.wav` | Epidemic Sound, „Objects, Misc, Road Sign, Construction, Plastic, Movement On Road“ | d4630927-bb4d-4972-9616-68b0b8cb20db | drei Siegel auf den blockierten Vorhaben (≈ 58,6 s, 59,9 s, 66,4 s) |
| `pop.48k.wav` | Epidemic Sound, „User Interface, Alert, Pops, Wobble, Bloop, Pops“ | ae397789-f558-4e6f-975b-d9aed7258bee | 110 Sitze, Schilder „15 €“, „2030“, „49 €“, zwei grüne Haken, Folgen-Knopf, 31 Stimmen, „EU“, Baden-Württemberg, Outro |
| `glock.48k.wav` | Epidemic Sound, „Musical, Percussion Tuned, Mallet Percussion, Glockenspiel, Single Tone“ | 700be676-3afc-49be-a16c-1fe3638df445 | Outro (roter Punkt) |
| `whoosh.48k.wav` | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | Rückfahrt von der Tafel, Fahrt zurück zur Autobahn, Fahrt zur Länderkarte, Schlussfahrt, Outro; alle sehr leise |
| `clicks.48k.wav` | vom Nutzer geliefert (`paket-test/sfx_epidemic/clicks.mp3`) | – | rote Schnur bei 316, Anhänger „umstritten“, Folgen-Knopf |

Weniger ist mehr: Jeder Effekt gehört zu einer sichtbaren Bewegung und liegt mindestens 16 dB unter der Stimme; nur der Klack der Tafel im Hook ist etwas kräftiger. Verschieben sich Bewegungen in `src/land.js`, werden die Zeiten über `events.json` (Schlüssel wie in `audio_gruene.py`) nachgezogen.
