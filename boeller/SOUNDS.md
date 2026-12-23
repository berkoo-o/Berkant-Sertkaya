# Böllerverbot – Stimme, Musik und Geräusche

Die Klangdateien selbst liegen nicht im Repository (`sfx/` ist ausgeschlossen). Alle Soundza-Geräusche sind echte Aufnahmen, keine KI-Klänge.

## Stimme

- ElevenLabs „Tom Magic“, Modell eleven_v4, zwei Takes: `voice/take1.mp3` (75,68 s) und `voice/take2.mp3` (74,96 s), Wortzeiten in `voice/words_take1.json` und `voice/words_take2.json`.
- Genommen wird **Take 2**. Der erste Satz steht am Ende der Aufnahme noch einmal, damit der Satz „… an der Grenze genügt ein einziger Schritt“ ohne Bruch in den Anfang führt: Das Video beginnt mit der Aufnahme ab 68,48 s, bei „Denn hier beginnen die Niederlande“ geht es mit der Aufnahme ab 7,06 s weiter.

## Musik

- „Displaced“ (Robert Ruth, Epidemic Sound, 110 BPM), Datei `wirecard/sfx/epidemic/music_displaced.48k.wav`.

## Geräusche

| Datei | Quelle | Einsatz |
|---|---|---|
| `sfx/soundza/burst.wav` | Soundza, ID cmvcknlzwgo3i3pqzgpf1iipi | Feuerwerk platzt am Himmel |
| `sfx/soundza/whistle.wav` | Soundza, ID cmvcko5pd1sisr5b0odu4dum8 | Rakete steigt auf (Stil 1) |
| `sfx/soundza/berlin.wav` | Soundza, ID cmvcl3u1n7mga59s79qnbej78 | Silvesternacht im Hintergrund |
| `sfx/soundza/fuse.wav` | Soundza, ID cmvl5q3q1r3ehas2o7uqy44ql | bisher nicht benutzt, denn der Böller bleibt unangezündet |
| `sfx/soundza/stiefel.wav` | Soundza, ID cmv5mxljc00go06l495su9pit | Stiefel setzt auf |
| `sfx/soundza/schritt.wav` | Soundza, ID cmvgun4up20vassu2uy1nijln | Schritt auf Asphalt |
| `sfx/soundza/schnee.wav` | Soundza, ID cmwy6ef5w00fv07lecu439kip | Schritt im Schnee (Stil 2) |
| `sfx/soundza/kristall.wav` | Soundza, ID cmx5hwkcfd4nyp5o52zcopog5 | Kamera kommt durch das Glas der Schneekugel (Stil 2) |
| `sfx/soundza/wind.wav` | Soundza, ID cmwe464fn0tstgtkltvykzksh | Stille auf der niederländischen Seite (Stil 1) |
| `sfx/soundza/wunderkerze.wav` | Soundza, „Sparkler Crackle Short“, ID cmw7hwlwv29dvw74jqr7njjsr | Wunderkerzen vor dem niederländischen Laden |
| `sfx/soundza/rollladen.wav` | Soundza, „Shutter Chain Opening“, ID cmvr3pr7arakshpqadi93bhoh | Rollläden rattern herunter |
| `sfx/soundza/deckel.wav` | Soundza, „Dustbin Lid Slam“, ID cmx89ft67pv8w2vzp4bxd2bdu | Rollläden schlagen auf (zusammen mit `konto/sfx/gate`) |
| `sfx/soundza/vantuer.wav` | Soundza, „Van Sliding Door“, ID cmwe8yu1dg1h7n7yrrwp7f1er | Schiebetür des Lieferwagens |
| `krieg/sfx/explosion_tief.wav`, `klank.wav` | siehe `krieg/SOUNDS.md` | Tiefe unter den Feuerwerksschlägen, Aufprall in Stil 3 |
| `kennzeichen/sfx/cloth`, `flaps`, `paper`, `flicker`, `power_up`, `race_pass` | siehe `kennzeichen/SOUNDS.md` | Jacke, Anhänger, Lichtvorhang, Kamerafahrt |
| `wirecard/sfx/epidemic/boom`, `whoosh`, `stamp`, `konto/sfx/switch`, `gate` | Epidemic Sound | Aufsetzen, Sprung, Zahl erscheint, Stempel, Rollläden |
| `krieg/sfx/projektor.wav`, `schalter.wav` | siehe `krieg/SOUNDS.md` | Sehtafel läuft weiter, Lichtschalter am Haus |

Der Ton des ganzen Videos entsteht mit `boeller/audio_boeller.py <Stil>` (69,82 s, 32 Takte, nahtlos; alle Zeiten hängen an `voice/words_video.json`), der Ton der Stiltests mit `boeller/audio_stiltest.py`. Hinter der Grenze werden alle Böller dumpf und leise: So hört man, dass es dort still ist.
