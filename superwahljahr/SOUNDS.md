# Geräusche „Superwahljahr 2027: Wohnst du in einem dieser fünf Länder?“

Stand: 24.12.2026. Mischung mit `python3 superwahljahr/audio_superwahljahr.py` (mit `-v` samt Prüfwerten und Ablaufplan). Ausgabe `mix_superwahljahr_music.flac` (mit Musik) und `mix_superwahljahr_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.769.920 Samples (78,54 s), −14 LUFS, Spitzen −1,5 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife. `mix_superwahljahr_fx.flac` gehört noch zur verworfenen Fassung mit Säge und Stuhl.

**Musik:** „Displaced“ (Robert Ruth, Epidemic Sound, ID 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9), Takte 20 bis 55 der Aufnahme. Die ersten fünf Takte sind ruhig und lassen den Einschlägen Platz, der volle Beat setzt genau bei 10,91 s ein („Hier ist das Superwahljahr als Rangliste“). Die Naht liegt auf der Eins; überblendet wird nur in den letzten 50 ms, die 36 Takte sind um 0,007 % gestaucht. Über 250 Hz liegt die Musik 22 dB unter der Stimme, Sub-Bass abgesenkt, sanftes Ducking.

**Alle Geräusche sind als Aufnahmen geführt, keines ist mit KI erzeugt oder selbst synthetisiert** (`boom`, `pop` und `whoosh` sind gestaltete Klänge von Epidemic). Die Dateien liegen nur lokal in den `sfx/`-Ordnern und kommen nicht ins Repository.

## Quellen

Soundza: kommerziell nutzbar, ohne Namensnennung ([Lizenz](https://soundza.com/license)). Epidemic Sound: Abo des Nutzers. Wo keine ID steht, ist sie in den älteren SOUNDS.md nicht vermerkt.

| Datei | Aufnahme | ID | Einsatz |
|---|---|---|---|
| `konto/sfx/cabinet` | Soundza, [Cabinet Door Close](https://soundza.com/sound/cabinet-door-close) | – | Einschlag Nordrhein-Westfalen und Schleswig-Holstein, Schlag in Bremen |
| `konto/sfx/door` | Soundza, [Door Closing](https://soundza.com/sound/door-closing) | – | Einschlag Niedersachsen, Säule sackt ab |
| `konto/sfx/roll` | Soundza, [Glass Bottle Rolling on Wood](https://soundza.com/sound/glass-bottle-rolling-on-wood) | cmvr5jgjnss782qqmd8u45xrd | 22 Kugeln, roter Bogen |
| `nichtwaehlen/sfx/soundza/holzfall.wav` | Soundza, [Wooden Impact Fall](https://soundza.com/sound/wooden-impact-fall) | cmx89m18tb6y6nb4cfq27ui6l | Einschlag Saarland |
| `nichtwaehlen/sfx/soundza/zaehler.wav` | Soundza, [Tally Counter Clicks](https://soundza.com/sound/tally-counter-clicks) | cmx5gtunaxz8dj8bmdfzwyid5 | Rollenzähler |
| `krieg/sfx/gully.wav` | Soundza, [Manhole Open](https://soundza.com/sound/manhole-open) | – | Schaben im Schacht, Stein- und Mechanik-Anteil, graue Säule |
| `krieg/sfx/steine.wav` | Soundza, [Rock Debris Crash](https://soundza.com/sound/rock-debris-crash) | – | Stein-Anteil, rieselnde Bröckchen |
| `krieg/sfx/ball.wav` | Soundza, [Basketball Bounce Short](https://soundza.com/sound/basketball-bounce-short) | – | trockener tiefer Kern der Einschläge und des Plopps, Landung der roten Kugel |
| `boeller/sfx/soundza/stiefel.wav` | Soundza | cmv5mxljc00go06l495su9pit | weiche Anschläge (Säulen, Zählwerk, Bühne, Blöcke am Schluss) |
| `boeller/sfx/soundza/vantuer.wav` | Soundza, Van Sliding Door | cmwe8yu1dg1h7n7yrrwp7f1er | sanftes Gleiten (Säulen, Zählwerk, Bühne, Geld, Blöcke am Schluss) |
| `kennzeichen/sfx/paper` | Soundza, [Rustling Paper](https://soundza.com/sound/rustling-paper) | – | Kalenderblätter |
| `kennzeichen/sfx/cloth` | Soundza, [Fast Cloth Whoosh](https://soundza.com/sound/fast-cloth-whoosh) | – | Luftzug vor den Einschlägen und dem Stempel (rückwärts) |
| `kennzeichen/sfx/rev_cymbal` | Soundza, [High Reversed Crash Cymbal](https://soundza.com/sound/high-reversed-crash-cymbal) | – | Spannung in Bremen |
| `kennzeichen/sfx/press` | Soundza, [Mechanical Hydraulic Loop](https://soundza.com/sound/mechanical-hydraulic-loop) | – | tiefes Brummen unter Säulen und Bühne |
| `superwahljahr/sfx/soundza/papier.wav` | Soundza, [Paper Rustle Slide](https://soundza.com/sound/paper-rustle-slide) | cmukby4jej1z2td8905bzxb8b | Dokument gleitet aus dem Schlitz |
| `abschiebung/sfx/soundza-traditional-rubber-stamp.wav` | Soundza, [Traditional Rubber Stamp](https://soundza.com/sound/traditional-rubber-stamp) | cmx5g971ltoy19fj3co7f20kf | Stempel „GESTOPPT“ |
| `israel/sfx/epidemic/stamp` | Epidemic Sound, Stempel | – | Stempel |
| `wirecard/sfx/epidemic/safe_close` | Epidemic Sound, Safe, Small, Desktop, Close Then Lock | ddb3d876-dd6b-4473-b226-f202eb2b4d3e | Wappen, Kalender, Maßpfeil, Zähler (feine Metallklicks) |
| `wirecard/sfx/epidemic/boom` | Epidemic Sound, Designed Boom | 2f0a40ab-f23a-4927-a911-1d70459d52e7 | tiefer Schlag unter Einschlägen, Bremen, Stempel |
| `wirecard/sfx/epidemic/pop` | Epidemic Sound, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | Bremen springt heraus, Blase „Folgen“ |
| `wirecard/sfx/epidemic/whoosh` | Epidemic Sound, vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | Kamerafahrten |
| `wirecard/sfx/epidemic/music_displaced` | Epidemic Sound, Displaced – Robert Ruth | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | Musik |

## Ablaufplan

Pegel in dB gegen das laute Zehntel der Stimme (lautestes 50-ms-Stück; bei `boom` über das ganze Band, sonst 200 bis 8.000 Hz).

| Zeit (s) | Bild | Datei | Pegel (dB) |
|---|---|---|---|
| 0.16 | … tiefer Schlag | boom | +3.5 |
| 0.16 | Block Nordrhein-Westfalen schlägt oben an (Anlauf mit Luftzug und Schaben 0,13 s davor) | cabinet | -4.0 |
| 0.16 | … Stein und Mechanik | gully | -8.5 |
| 0.32 | … feine Bröckchen rieseln | steine | -19.0 |
| 0.50 | … tiefer Schlag | boom | +3.0 |
| 0.50 | Block Niedersachsen schlägt oben an (Anlauf mit Luftzug und Schaben 0,13 s davor) | door | -4.0 |
| 0.50 | … Stein und Mechanik | steine | -9.5 |
| 0.66 | … feine Bröckchen rieseln | steine | -19.0 |
| 0.71 | Wappen NW springt auf: leises Klicken | safe_close | -14.5 |
| 0.82 | … tiefer Schlag | boom | +2.5 |
| 0.82 | Block Schleswig-Holstein schlägt oben an (Anlauf mit Luftzug und Schaben 0,13 s davor) | cabinet | -4.0 |
| 0.82 | … Stein und Mechanik | gully | -9.5 |
| 0.95 | Kamera steigt, bis alle fünf Länder zu sehen sind | whoosh | -10.5 |
| 0.98 | … feine Bröckchen rieseln | steine | -19.0 |
| 1.05 | Wappen NI springt auf: leises Klicken | safe_close | -14.5 |
| 1.12 | … tiefer Schlag | boom | +2.0 |
| 1.12 | Block Saarland schlägt oben an (Anlauf mit Luftzug und Schaben 0,13 s davor) | holzfall | -4.0 |
| 1.12 | … Stein und Mechanik | steine | -10.5 |
| 1.28 | … feine Bröckchen rieseln | steine | -19.0 |
| 1.37 | Wappen SH springt auf: leises Klicken | safe_close | -14.5 |
| 1.46 | Bremen springt heraus: kleines frisches Plopp | pop | -1.5 |
| 1.67 | Wappen SL springt auf: leises Klicken | safe_close | -14.5 |
| 2.01 | Wappen HB springt auf: leises Klicken | safe_close | -14.5 |
| 4.61 | Kamera sinkt näher an die Karte | whoosh | -20.0 |
| 5.55 | zwei Säulen mit Fragezeichen wachsen | vantuer | -18.0 |
| 7.69 | Säule sackt ab: tiefer weicher Stoß | door | -8.0 |
| 10.45 | Kamera weicht zurück | whoosh | -20.0 |
| 13.75 | roter Bogen fliegt zu SH | roll | -22.0 |
| 14.11 | Fahrt zu Schleswig-Holstein | whoosh | -17.5 |
| 16.00 | … rote Kugel landet | ball | -7.0 |
| 16.92 | Kalender SH springt auf | safe_close | -15.0 |
| 17.25 | Kalender SH: 3 Blätter fallen nacheinander um | paper | -17.5 |
| 17.90 | … 18. April steht | safe_close | -13.5 |
| 19.15 | 2 Säulen SH wachsen | vantuer | -16.5 |
| 19.35 | … stehen nacheinander | stiefel | -12.5 |
| 21.84 | roter Maßpfeil SH springt auf | safe_close | -11.0 |
| 23.14 | Fahrt zu Nordrhein-Westfalen | whoosh | -17.5 |
| 23.32 | roter Bogen fliegt zu NW | roll | -22.0 |
| 24.18 | … rote Kugel landet | ball | -7.0 |
| 24.48 | Wappen NW springt auf | safe_close | -14.0 |
| 24.92 | Kalender NW springt auf | safe_close | -15.0 |
| 25.25 | Kalender NW: 3 Blätter fallen nacheinander um | paper | -17.5 |
| 25.90 | … 25. April steht | safe_close | -13.5 |
| 27.40 | 2 Säulen NW wachsen | vantuer | -16.5 |
| 27.60 | … stehen nacheinander | stiefel | -12.5 |
| 29.28 | roter Maßpfeil NW springt auf | safe_close | -11.0 |
| 31.37 | Fahrt zu Saarland | whoosh | -17.5 |
| 31.52 | roter Bogen fliegt zu SL | roll | -22.0 |
| 32.66 | … rote Kugel landet | ball | -7.0 |
| 32.96 | Wappen SL springt auf | safe_close | -14.0 |
| 33.48 | Kalender SL springt auf | safe_close | -15.0 |
| 33.81 | Kalender SL: 3 Blätter fallen nacheinander um | paper | -17.5 |
| 34.46 | … 18. April steht | safe_close | -13.5 |
| 34.76 | Blase „Folgen“ erscheint (sehr leise) | pop | -19.0 |
| 35.55 | 2 Säulen SL wachsen | vantuer | -16.5 |
| 35.75 | … stehen nacheinander | stiefel | -12.5 |
| 37.76 | roter Maßpfeil SL springt auf | safe_close | -11.0 |
| 39.26 | graue Säule wächst | vantuer | -17.5 |
| 40.11 | … rückt an die SPD-Säule heran | vantuer | -16.0 |
| 40.56 | … Stein an Stein | stiefel | -12.0 |
| 41.27 | Fahrt zu Niedersachsen | whoosh | -17.5 |
| 41.32 | roter Bogen fliegt zu NI | roll | -22.0 |
| 42.31 | … rote Kugel landet | ball | -7.0 |
| 42.61 | Wappen NI springt auf | safe_close | -14.0 |
| 42.76 | Kalender NI springt auf | safe_close | -15.0 |
| 43.09 | Kalender NI: 5 Blätter fallen nacheinander um | paper | -17.5 |
| 43.74 | … 26. September steht | safe_close | -13.5 |
| 45.40 | 3 Säulen NI wachsen | vantuer | -16.5 |
| 45.60 | … stehen nacheinander | stiefel | -12.5 |
| 47.36 | roter Maßpfeil NI springt auf | safe_close | -11.0 |
| 48.70 | Fahrt zu Bremen | whoosh | -17.5 |
| 48.82 | roter Bogen fliegt zu HB | roll | -22.0 |
| 50.34 | … rote Kugel landet | ball | -7.0 |
| 50.64 | Wappen HB springt auf | safe_close | -14.0 |
| 51.80 | Kalender HB springt auf | safe_close | -15.0 |
| 52.13 | Kalender HB: 4 Blätter fallen nacheinander um | paper | -17.5 |
| 52.78 | … 30. Mai steht | safe_close | -13.5 |
| 53.70 | Zählwerk springt auf | vantuer | -18.0 |
| 54.04 | … steht | stiefel | -13.0 |
| 55.30 | Rollenzähler rattert von 1945 bis 2026 (23 Ticks), läuft an und aus | zaehler | -16.0 |
| 56.50 | Zähler rastet bei 2026 ein | safe_close | -9.5 |
| 57.26 | 2 Säulen HB wachsen | vantuer | -16.5 |
| 57.48 | Kopf an Kopf: leiser Spannungsaufbau | rev_cymbal | -14.5 |
| 59.50 | CDU einen Punkt vorn: klarer Schlag | cabinet | -4.5 |
| 60.75 | roter Bogen fliegt zu RAT | roll | -22.0 |
| 61.10 | Fahrt zum Bundesrat | whoosh | -17.0 |
| 61.13 | Klappen im Boden gehen auf | vantuer | -18.0 |
| 61.69 | Bühne des Bundesrats fährt hoch | vantuer | -17.0 |
| 62.87 | … rote Kugel landet | ball | -7.0 |
| 63.40 | … rastet oben ein | stiefel | -12.0 |
| 64.88 | 22 Kugeln landen nacheinander, bis 65,64 s | roll | -22.0 |
| 67.63 | Kamera fährt an das Geld heran | whoosh | -20.0 |
| 68.24 | Geldbündel fährt aus dem Schacht | vantuer | -17.0 |
| 69.10 | … steht | stiefel | -14.0 |
| 69.14 | Dokument gleitet aus dem Schlitz | papier | -15.5 |
| 71.42 | … tiefer Schlag | boom | +2.0 |
| 71.42 | Stempel „GESTOPPT“ schlägt auf | stempel | -1.5 |
| 72.74 | Bühne sinkt wieder ein | vantuer | -20.0 |
| 72.76 | Kamera fährt zurück zur ganzen Karte | whoosh | -17.0 |
| 76.58 | Kamera sinkt an den Anfang zurück | whoosh | -19.0 |
| 77.37 | Block HB liegt bündig in der Karte | stiefel | -15.0 |
| 77.62 | Block SL liegt bündig in der Karte | stiefel | -12.5 |
| 77.84 | Block SH liegt bündig in der Karte | stiefel | -12.5 |
| 78.06 | Block NI liegt bündig in der Karte | stiefel | -12.5 |
| 78.28 | Block NW liegt bündig in der Karte | stiefel | -12.5 |

**Abgleich mit dem Bild:** Anschläge, Daten und Werte kommen aus `blender/plan.py`. Kamerafahrten (`FAHRT` in `sz.py`), Bundesrat (`rat.py`) sowie Zählwerk und Rennen (`saeulen.py`) liest das Skript bei jedem Lauf direkt aus den Modulen. Fest eingetragen und bei Änderungen nachzuziehen sind die Einschläge der Nadeln (`NADEL`, `FUEHR`, aus `faden.py` ausgerechnet), die Kalenderblätter und Wappen (`wappen.py`), die Fahrzeit der Säulen (`OBEN`) und die graue Säule (`PARTNER`).
