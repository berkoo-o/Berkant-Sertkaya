# Ton „Aus dem Orbit“ (NATO-Austritt, Film 2)

Stand: 26.12.2026. Mischung mit `python nato_orbit/audio_nato_orbit.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund eine Minute Rechenzeit). Ausgabe `mix_nato_orbit_music.flac` (mit Musik) und `mix_nato_orbit_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.037.091 Samples (63,273 s = 29 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel −1,9 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife.

Ausgesucht und gemischt wurde nach Messwerten, Spektrogrammen und den Titeln der Aufnahmen. Angehört hat den Ton noch niemand.

**Zeiten:** Das Skript liest beim Start alle Zeitpunkte aus `src/zeit.js` (`T`, `FAHRT`, dazu `L` und `S` aus `../nato/src/zeit.js`) und den Beginn der Folgen-Blase aus `../nato/src/ov.js`. Wird dort etwas verschoben, genügt ein neuer Lauf. Die Luft bei den Kamerafahrten entsteht selbsttätig aus `FAHRT`: Sie folgt dem Verlauf der Bewegung und ist umso stärker, je größer der Höhenwechsel ist; kleine Schwenks bleiben still.

**Klangwelt:** weite, ruhige Luft für die Kamera, sehr weich gefilterter schwerer Stein für die Platte, angeschlagene und angeriebene Weingläser für alles Leuchtende, Papier für das Schreiben, echte Münzen für das Geld. Es gibt keinen Raketenklang und nichts Militärisches. Die Glastöne sind auf As-Dur gestimmt und richten sich nach der Harmonie der Musik (As, Es, Des).

**Gleich behandelt:** „Dafür“ und „Dagegen“ haben dieselben Aufnahmen, dieselben Ausschnitte, dieselbe Dauer und denselben Pegel, nur die Seiten sind gespiegelt. Dasselbe gilt für „Drinbleiben“ und „Rausgehen“.

**Sparsam:** Bei den elf Beitritten klingen nur 1949, 1955, 1999, 2004 und 2024, von den dreißig Hauptstädten nur sechs, dazu das einunddreißigste Ja. Zu „Die wären nicht automatisch weg“ und nach „was wäre dir lieber?“ ist außer Musik und Raumton nichts zu hören.

**Stimme:** Tom Magic (ElevenLabs, eleven_v4), `../nato/voice/stimme.flac` ab t = 0 unverändert, nur Pegel und Mischkette.

**Musik:** „Soaring“ (Brendon Moeller, Epidemic Sound, ID 45e8caa4-585b-3c62-ab98-fae1df9cd207) als fertige Schleife `../nato/sfx/schleife_orbit.48k.wav`, ab t = 0 unverändert. Über 250 Hz liegt sie 20,5 dB unter der Stimme, im Sprachband 26,4 dB, der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ausweichen um bis zu 5 dB. Auswahl, Taktfolge und Messwerte stehen in `../nato/musik.md`. Das Ersatzstück „Life Underseas“ (Ecobel, ID 8c4fb57a-925f-3be9-b174-1c9ec9d618ad) mischt `python nato_orbit/audio_nato_orbit.py --musik=ersatz` als Hörprobe nach `mix_nato_orbit_music_ersatz.flac`; die Glastöne sind darauf nicht abgestimmt.

**Lautstärken (Wunsch des Nutzers: Geräusche nicht allzu laut):** Im Einstieg (bis 2,96 s) bleibt das lauteste Geräusch rund 10 dB unter Tom, danach mindestens 15 dB. Je Satz liegen die Geräusche nach dem Einstieg im Mittel mindestens 17 dB unter der Stimme, je Wort im Sprachband (500 bis 4000 Hz) mindestens 12 dB. Dafür weichen sie Wort für Wort aus und kommen in jeder Pause zurück. Über den ganzen Film sind die Geräusche nach dem Einstieg etwa so laut wie die Musik (beide rund 19 LU unter der Stimme). Der Regler für alles nach dem Einstieg ist `LEISER` im Skript.

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert, KI-Generatoren wurden nicht benutzt.** Gestaltete Klänge der Bibliothek sind `tief2`, `glasflirren1`, `glasflirren2`, `tiefluft1`, `tiefluft2` und `pop`, der Rest sind Aufnahmen echter Gegenstände, Instrumente und Orte. Die Dateien liegen nur lokal (`<ordner>/sfx/<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `bergluft1` | Ambience, Alpine, High Mountain Silence, Mountain Top, Calm Wind, Deep | 9e682f3c-da0f-403a-96b4-ebe9e8a2d582 | `nato` | Raumton, durchgehend, 35 dB unter der Stimme (Ausschnitt 62 bis 128 s, in sich nahtlos) |
| `tiefluft1` | Swooshes, Whoosh, Air, Soft Deep Wavey | 2e40fd2e-bd1e-416a-86d3-7ddc40cc26a9 | `nato` | Kamerafahrten, Flug des Schreibens, Schnee, Lichtwelle |
| `tiefluft2` | Swooshes, Whoosh, Deep, Movement Slow, Low | 6343510c-8ce2-404b-b499-31785f8e9b21 | `nato` | tiefe Lage der Kamerafahrten |
| `reibglas1` | Glass, Tonal, Singing Crystal Glass 01 | 74217b02-0309-435a-9b71-10c570f52266 | `nato` | laufende Lichtlinien: Gold im Einstieg, Jahresring, EU-Linie, Fristen, Kompassring, Lichtwelle im Netz, Rahmen |
| `glasding1` | Food & Drink, Glassware, Glass, Wine, Ding, Small | 4b8cab65-4369-479e-8bf8-c1ae8d6efa11 | `nato` | hohe Lichttöne |
| `glasding2` | Food & Drink, Glassware, Glass, Wine, Ding, Big | fe1120f6-f126-4c08-936f-ac914e975f39 | `nato` | tiefe Lichttöne |
| `klangschale1` | Bells, Gong, Crystal Singing Bowl E4, Hit Soft Mallet | 0054f444-2a65-4666-a0e3-b0fc667966da | `nato` | ruhiger Grundton: Platte schwebt, Reichstag steht, USA, 1.700, einunddreißigstes Ja |
| `glasflirren1` | Glass, Tonal, Glass Shimmering Texture | 0e854415-f21b-46c9-b22e-2d633967f666 | `nato` | feiner Glanz im Einstieg und bei „auf alle“ |
| `glasflirren2` | Glass, Tonal, Glass Shimmering Transition 02 | 79f0d03d-39e8-43ab-a4ac-7eef4b7d229f | `nato` | dreißig Hauptstädte leuchten auf |
| `muenzreihe1` | Objects, Coin, Money, Coins, Stack, Slow | e600d5bc-881e-4559-85d5-382533817807 | `nato` | Münzen 2 bis 10, der Stapel wächst |
| `muenzleg1` | Objects, Coin, Money, Single, Down On Table | d0431dfc-a3d9-439a-96fb-205dc5a03369 | `nato` | erste Münze |
| `staub1` | Dirt & Sand, Dust, Settling, Falling, Light, Dust, Settlingy | 9b821f08-33f9-42ba-ab0f-e3147cc78371 | `nato` | feiner Staub am Reichstag |
| `steinplatte1` | Stone, Slab, Scrape 07 | 297b7435-938f-4dee-a9ee-5f39cf00d7df | `nato` | die Platte löst sich, zweite Lage |
| `stein4` | Rocks, Friction, Sliding Stone, Heavy, Big 02 | cd0e89db-c92c-4071-bb7d-9aacc531cdd3 | `neuwahl` | Platte und Reichstag bewegen sich |
| `steinauf1` | Rocks, Impact, Concrete Block, Set Down On Ground 01 | 3aa6f1e7-4fec-4b6a-9f0d-5114ee65d28e | `neuwahl` | Reichstag steht |
| `dumpf1` | Cloth, Impact, Cotton T Shirt, Touch, Hit, Body, Chest, Deep, Tap | 592c2c17-b7b9-4352-9a26-e3cc3e89e9e7 | `maenner45` | weiches Aufsetzen, Körper unter den Münzen |
| `tief2` | Designed, Boom, Big, Deep Impact, Sub 02 | 1bf0eb02-aba3-413c-8442-3b6e306db0cb | `neuwahl` | leise Tiefe nur im ersten Bild |
| `zupf2` | Stretched, Tight, Long, Pull, Release, Twang 02 | 3286266d-0c20-443a-a04a-915f05af30b2 | `neuwahl` | kurzer Körper unter den Lichtfäden |
| `rascheln1` | Paper, Handle, Paper Sheet, Thick, Movements, Short | 43449373-b5f6-4600-880a-949cec93620c | `steuern_popup` | das Schreiben erscheint |
| `papierluft` | Swooshes, Swish, Whoosh, Multiple, Paper | 7e438faa-017d-4790-b173-4e12848c5154 | `steuern_popup` | das Schreiben fliegt |
| `umschlag2` | Paper, Handle, Envelope, Fall On Table, Small, Empty | 8931b2ec-f666-4028-8747-6a987ab49091 | `neuwahl` | das Schreiben kommt an |
| `muenzhand1` | Objects, Coin, Money, Coins, Drop 01 | 8e7e3f28-f5cc-4f6c-9342-7e762b5b98a6 | `ohnesteuern` | der Stapel wächst auf 1.700 |
| `muenzhaufen` | Objects, Coin, Gathering Piles Of Coins | a9c72434-83d8-4878-8b20-f437c92e498e | `ohnesteuern` | die Münzen sinken ein |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | `ohnesteuern` | Blase „Folgen“, sehr leise |

Geladen, aber im Film nicht verwendet (liegen in `nato/sfx/`): `sanftluft1` 393ee980-2c49-45f0-8ed8-025c0efa81ff, `sanftluft2` f8576ec3-e1ec-4d36-992e-06f8e5574837, `sanftluft3` f040a2a4-0570-4a43-bcdb-d0afee3ccdc5, `reibglas2` a27bbeb7-5cbc-4515-8852-ec5215165130, `reibglas3` ae8431d1-9dbd-45b4-bb8d-e51bd722d3d6, `muenzschnell1` c302cf34-ba93-402e-9f44-8e675bffa3e8, `muenzwechsler1` 40b28cd2-0eb2-4ff5-aff4-b5f1aef0f16a, `muenzglas1` 1b65b90e-f346-4fac-b78e-2f5f7dffc9c6, `papierflieger1` 73d71649-3fae-4462-9f73-21d706b6ab13.

## Ablaufplan (schreibt `audio_nato_orbit.py -v`)

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, bevor die Geräusche der Stimme ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,00 | Hook: Deutschland löst sich aus der Fläche und steigt | `stein4` `steinplatte1` `tiefluft1` `dumpf1` `tief2` | -8,50 |
| 0,06 | Hook: goldenes Licht läuft über die Platte | `reibglas1` `glasflirren1` | -12,50 |
| 0,65 | Hook: Lichtfäden reißen einzeln ab (1 von 5) | `glasding2` `zupf2` | -10,00 |
| 1,23 | Hook: Lichtfäden reißen einzeln ab (2 von 5) | `glasding2` `zupf2` | -10,00 |
| 1,65 | Hook: Die Platte schwebt ruhig | `klangschale1` `dumpf1` | -12,00 |
| 1,81 | Hook: Lichtfäden reißen einzeln ab (3 von 5) | `glasding2` `zupf2` | -10,00 |
| 2,38 | Hook: Lichtfäden reißen einzeln ab (4 von 5) | `glasding2` `zupf2` | -10,00 |
| 2,56 | Hook: Lichtfäden reißen einzeln ab (5 von 5) | `glasding1` `zupf2` | -10,00 |
| 2,70 | Kamera steigt von 1000 auf 15000 km Höhe | `tiefluft1` `tiefluft2` | -17,29 |
| 3,42 | Das Schreiben erscheint über Berlin | `rascheln1` | -17,00 |
| 3,90 | Das Schreiben fliegt nach Washington | `tiefluft1` `papierluft` | -20,50 |
| 6,09 | Das Schreiben kommt in Washington an | `umschlag2` `glasding2` `glasding1` | -19,50 |
| 6,36 | Kamera sinkt von 15300 auf 425 km Höhe | `tiefluft1` `tiefluft2` | -17,80 |
| 7,30 | Der Reichstag wächst aus der Platte | `stein4` `staub1` | -19,00 |
| 8,16 | Der Reichstag steht | `dumpf1` `steinauf1` `klangschale1` | -18,00 |
| 9,32 | Kamera steigt von 385 auf 14400 km Höhe | `tiefluft1` `tiefluft2` | -17,80 |
| 9,32 | Reichstag und Platte sinken zurück | `stein4` `tiefluft2` | -18,00 |
| 10,30 | Die Platte liegt wieder | `dumpf1` | -20,50 |
| 10,72 | Länder leuchten auf: 1949 | `glasding2` `klangschale1` | -19,00 |
| 11,54 | Länder leuchten auf: 1955 | `glasding2` | -19,00 |
| 12,10 | Länder leuchten auf: 1999 | `glasding1` | -19,00 |
| 12,38 | Länder leuchten auf: 2004 | `glasding1` | -19,00 |
| 13,72 | Länder leuchten auf: 2024 | `glasding1` `klangschale1` | -19,00 |
| 14,50 | Kamera sinkt von 8600 auf 1850 km Höhe | `tiefluft1` `tiefluft2` | -19,46 |
| 15,10 | Der Jahresring läuft einmal herum | `reibglas1` | -20,50 |
| 15,25 | Schnee legt sich über Europa und taut | `tiefluft1` | -21,00 |
| 17,20 | Das Jahr ist um | `glasding2` `glasding1` | -19,50 |
| 17,40 | Kamera steigt von 1700 auf 5700 km Höhe | `tiefluft1` `tiefluft2` | -19,79 |
| 18,69 | Artikel 5: Lichtfäden lösen sich (1 von 4) | `glasding2` `zupf2` | -18,00 |
| 18,70 | Deutschland hebt sich wieder heraus | `stein4` `steinplatte1` `tiefluft1` | -17,50 |
| 18,80 | Artikel 5: Lichtfäden lösen sich (2 von 4) | `glasding2` `zupf2` | -18,00 |
| 18,90 | Artikel 5: Lichtfäden lösen sich (3 von 4) | `glasding2` `zupf2` | -18,00 |
| 19,00 | Artikel 5: Lichtfäden lösen sich (4 von 4) | `glasding2` `zupf2` | -18,00 |
| 20,13 | Ein Mitglied leuchtet auf | `glasding2` | -18,00 |
| 21,42 | Alle Mitglieder leuchten auf, von West nach Ost | `tiefluft1` `glasflirren1` `glasding2` `glasding1` | -17,50 |
| 22,70 | Die goldene Linie läuft um die EU | `reibglas1` | -19,50 |
| 24,30 | Die goldene Linie schließt sich | `glasding1` `glasding2` | -18,50 |
| 24,92 | Kamera schwenkt über den Atlantik | `tiefluft1` `tiefluft2` | -20,50 |
| 26,10 | Die USA liegen weit entfernt | `klangschale1` `glasding2` | -19,50 |
| 26,86 | Kamera sinkt von 15200 auf 800 km Höhe | `tiefluft1` `tiefluft2` | -18,06 |
| 27,95 | Fünf Stützpunkte leuchten auf | `glasding2` `glasding1` | -19,00 |
| 31,74 | Blase „Folgen“ | `pop` | -22,00 |
| 32,05 | Zwei Fristen laufen | `reibglas1` | -22,50 |
| 33,05 | Ein Jahr NATO ist um | `glasding2` | -18,50 |
| 34,05 | Zwei Jahre Stützpunkte sind um | `glasding2` `glasding1` | -18,50 |
| 34,75 | Kamera sinkt von 740 auf 245 km Höhe | `tiefluft1` `tiefluft2` | -19,89 |
| 35,75 | Münze 1 von 10 legt sich auf den Stapel | `muenzleg1` `dumpf1` | -17,00 |
| 36,00 | Münze 2 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 36,26 | Münze 3 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 36,51 | Münze 4 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 36,77 | Münze 5 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 37,02 | Münze 6 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 37,28 | Münze 7 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 37,53 | Münze 8 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 37,79 | Münze 9 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` | -18,00 |
| 38,05 | Münze 10 von 10 legt sich auf den Stapel | `muenzreihe1` `dumpf1` `glasding2` | -16,00 |
| 39,75 | Kamera steigt von 232 auf 23600 km Höhe | `tiefluft1` `tiefluft2` | -17,80 |
| 40,25 | Der Stapel wächst auf 1.700 Münzen | `muenzreihe1` `muenzhand1` `tiefluft1` | -17,00 |
| 42,05 | Der Stapel ist 170-mal so hoch | `glasding1` `glasding2` `klangschale1` | -18,50 |
| 43,20 | Die Münzen sinken ein | `muenzhaufen` | -20,50 |
| 43,40 | Das Schreiben erscheint über Berlin | `rascheln1` | -18,50 |
| 43,75 | Das Schreiben fliegt nach Washington | `tiefluft1` `papierluft` | -22,00 |
| 45,07 | Das Schreiben kommt in Washington an | `umschlag2` `glasding2` `glasding1` | -21,00 |
| 46,05 | Dreißig Hauptstädte sagen nacheinander Ja | `glasflirren2` | -22,50 |
| 46,10 | Ja Nummer 1 | `glasding2` | -20,00 |
| 46,44 | Ja Nummer 6 | `glasding2` | -20,00 |
| 46,93 | Ja Nummer 13 | `glasding1` | -20,00 |
| 47,34 | Ja Nummer 19 | `glasding1` | -20,00 |
| 47,69 | Ja Nummer 24 | `glasding1` | -20,00 |
| 48,10 | Ja Nummer 30 | `glasding1` | -20,00 |
| 48,77 | Das einunddreißigste Ja | `glasding1` `glasding2` `klangschale1` | -17,00 |
| 49,31 | Alle Fäden kommen in Deutschland an | `klangschale1` `dumpf1` `glasding1` | -20,00 |
| 49,60 | Dafür: Die Kamera gleitet an die Platte | `tiefluft1` `tiefluft2` | -17,00 |
| 51,30 | Dafür: Der Kompassring legt sich um Deutschland | `reibglas1` | -19,50 |
| 52,38 | Dafür: Der Kompassring legt sich um Deutschland (vollständig) | `glasding2` `glasding1` | -20,50 |
| 53,03 | Dagegen: Die Kamera gleitet an die Platte | `tiefluft1` `tiefluft2` | -17,00 |
| 54,95 | Dagegen: Der blaue Ring um Deutschland öffnet sich | `reibglas1` | -19,50 |
| 56,03 | Dagegen: Der blaue Ring um Deutschland öffnet sich (vollständig) | `glasding2` `glasding1` | -20,50 |
| 56,85 | Zwei gleich große Rahmen öffnen sich | `tiefluft1` `reibglas1` | -20,50 |
| 57,43 | „Drinbleiben“ leuchtet auf | `glasding2` `dumpf1` | -18,50 |
| 58,26 | „Rausgehen“ leuchtet auf | `glasding2` `dumpf1` | -18,50 |
| 60,70 | Deutschland sinkt in die Fläche zurück | `stein4` `tiefluft1` | -18,00 |
| 61,87 | Lichtfäden kommen zurück (1 von 4) | `glasding2` `zupf2` | -17,50 |
| 62,03 | Lichtfäden kommen zurück (2 von 4) | `glasding2` `zupf2` | -17,50 |
| 62,12 | Deutschland liegt wieder in der Fläche | `dumpf1` `klangschale1` | -18,00 |
| 62,17 | Lichtfäden kommen zurück (3 von 4) | `glasding1` `zupf2` | -17,50 |
| 62,32 | Lichtfäden kommen zurück (4 von 4) | `glasding1` `zupf2` | -17,50 |
<!-- Plan Ende -->
