# Geräusche „Wenn heute Bundestagswahl wäre“ (Plenarsaal und schwarzes Studio)

Stand: 25.12.2026. Ein gemeinsames Skript mischt beide Fassungen:

```
node neuwahl/ereignisse.mjs                     (Tonliste Plenarsaal, Server auf Port 8780)
node neuwahl_studio/ereignisse.mjs              (Tonliste Studio)
python neuwahl/audio_neuwahl.py saal -v         → neuwahl/mix_neuwahl_music.flac, mix_neuwahl_nomusic.flac
python neuwahl/audio_neuwahl.py studio -v       → neuwahl_studio/mix_neuwahl_studio_music.flac, mix_neuwahl_studio_nomusic.flac
```

Ohne Fassung laufen beide nacheinander, `-v` druckt Prüfwerte und schreibt die Ablaufpläne unten neu. Stereo, 48 kHz, 24 Bit, 3.037.091 Samples (63,273 s = 29 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1,5 dBTP. Alles liegt auf einem Ringpuffer, was am Ende ausklingt, klingt am Anfang weiter.

**Zeiten:** Das Skript hat einen eigenen Plan aus den Wortzeiten (`PLANUNG`). Meldet eine Station in `ereignisse.json` dieselbe Klangart, gelten ihre Zeiten, Seiten und Stärken. Welche Wörter zu welchem Klang gehören, steht in `WOERTER`; Unbekanntes bleibt stumm und wird gemeldet. Einzelne Klänge schaltet `AUS` ab, zum Beispiel `{(5, 'block')}`. Stimmkarten sind gemeldet, wenn sie in den Schlitz gleiten, und klingen, wenn sie aufliegen (`AUFLIEGEN`: Saal 0,065 s, Studio 0,30 s später, aus `st8_abstimmung.js`).

**Klangwelt Plenarsaal:** Großer ruhiger Raum (Nachhall 1,6 s, leiser Raumton). Sitze klingen als Welle aus Polster, Klappsitz und Sesselmechanik über tiefem Rollen im Boden, nur einzelne Sitze sind herauszuhören. Dazu Papier auf Holz, Stein, Glas, Relais der Anzeige, zwei Windböen im Zeitraffer, Karten in der Glasurne, Füller auf Papier.

**Klangwelt Studio:** Dieselben Stellen als präzise Technik (Nachhall 0,5 s, Lichtsumme als Bett). Ein einziger Servo ist das Leitgeräusch, je Bewegung anders gestimmt, dazu Rasten aus gefrästem Metall, Glas und tiefe weiche Impulse.

**Einstieg:** Bis 3,2 s liegen die Geräusche nur rund 7 dB je Wort unter der Stimme, danach mindestens 10,5 dB: Lichtwelle ab dem ersten Bild, satte Schläge genau auf „Union“ (2,21 s) und „SPD“ (2,65 s). Im Studio beginnt die Lichtwelle schon 0,3 s vor der Naht. Nichts wertet: keine Rufe, kein Beifall, keine Warntöne; alle Bündnisse und Parteien bekommen denselben Klang.

**Musik:** „Displaced“ (Robert Ruth, Epidemic Sound, 110 BPM, ID 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9, Datei `ohnesteuern/sfx/musik.48k.wav`), taktgenau gesetzt (Takte ab 0): 23 ohne Bassschlag unter „Wäre heute Bundestagswahl“, der Schlag setzt mit Takt 24 bei 2,18 s ein, wenn die Plätze versinken, dann bis 33; 22, 23 und 39 als Atempause von 24,0 bis 30,5 s („Aber wer könnte dann regieren?“ bis zur 316); 40 bis 52 mit Schlag; 21 und 22 ohne Schlag zur Schlussfrage, sie laufen über die Naht natürlich in 23 weiter. Über 250 Hz liegt die Musik 22 dB unter der Stimme, der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ausweichen.

**Stimme und Mischung:** Die Stimme liegt unverändert ab t = 0. Einzelne sehr harte Anlaute („Auch“ 17,99 s, „FDP“ 20,59 s) sind sanft begrenzt, damit der Begrenzer am Ende nicht alles wegdrückt. Geräusche weichen der Stimme im Sprachband (500 bis 4000 Hz) Wort für Wort aus und kommen in jeder Pause sofort zurück.

**Alle Geräusche sind Aufnahmen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert**; `whoosh` hat der Nutzer geliefert. Gestaltete Klänge der Bibliothek sind laut Titel `licht1`, `tief1` bis `tief4`, `wind2`, `wind3` und `pop`. Eine Angabe zu KI-Klängen liefert die Schnittstelle nicht. Die Dateien liegen nur lokal (`<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Liegt in | Fassung | Einsatz |
|---|---|---|---|---|---|
| `blatt1` | Paper, Friction, Sheet, Laminated, Slide On Wooden Table | 6a2298cb-c05a-44c7-9bc2-8759eba61d89 | `neuwahl/sfx/` | Saal | Umfragebögen gleiten über den Tisch |
| `blatt2` | Sheet, Laminated, Slide On Wooden Table 04 | 4b1eeb52-0176-4c79-b2e3-4d78d8127903 | `neuwahl/sfx/` | Saal | Umfragebögen |
| `blatt3` | Sheet, Laminated, Slide On Wooden Table 02 | 388ab893-64ee-4516-a83e-8005bc7536d5 | `neuwahl/sfx/` | Saal | Umfragebögen |
| `blatt4` | Sheet, Laminated, Slide On Wooden Table 03 | 4c2863f5-d2a8-4a41-9c57-4bbfcc06759a | `neuwahl/sfx/` | Saal | Umfragebögen, Zusammenschieben |
| `blatt5` | Paper, Friction, Sheet, Large, Laminated, Movement, Slide 01 | 91b5b50b-eab1-4a4e-95d8-db867c779cf5 | `neuwahl/sfx/` | Saal | Umfragebögen |
| `blatt6` | Paper, Friction, Sheet, Large, Laminated, Movement, Slide 02 | e3c6ec99-e59c-4c02-9882-e250c5f333ea | `neuwahl/sfx/` | Saal | Umfragebögen, Zusammenschieben |
| `brief1` | Paper, Impact, Letter, Drop On Table 02 | cda39aae-673d-4bae-a99c-d47d84d646fe | `neuwahl/sfx/` | beide | Stimmkarte, letzte Karte des NEIN-Stapels |
| `dreh2` | Objects, Furniture, Office Chair, Movement | 01754894-7bb6-4466-a531-66164778b46b | `neuwahl/sfx/` | Saal | Kanzlersessel dreht sich |
| `fahrt3` | Vehicles, Interior, Car, SUV, Driving, Internal, Motorway, 100 Kmh, Windows Open, Wet | 3c6025e4-f357-42a8-9633-0d3688b9430e | `zeichen/sfx/` | beide | Hauch Luft bei schnellen Kamerafahrten, schwankende Grenzen |
| `feder1` | Objects, Writing, Signing, Pen 02 | 5a1cb1d9-2eaa-4aa0-89e5-ca6049f4e8cd | `neuwahl/sfx/` | beide | Füller unterschreibt |
| `feder2` | Objects, Writing, Writing Letters, Pen 01 | 69f86fbd-dc19-477b-8664-de3d409268aa | `neuwahl/sfx/` | beide | Füller, zweite Lage |
| `gatter` | Doors, Dungeon, Gate, Metal Latch, Close, Hard | 09931921-93e5-4b28-ac81-562220be64ec | `zeichen/sfx/` | Studio | Sitze lösen sich: Metall mit Körper |
| `hub3` | Mechanical, Hydraulic & Pneumatic, Electric Adjustable Desk Movement 02 | f6babba2-ce8e-4ae3-94bd-1a60284cbf4d | `neuwahl/sfx/` | beide | Hubantrieb unter Sitzwellen, Säulen, Ziffern, Glaswand |
| `karten2` | Games, Misc, Playing Deck, Flick Through Cards | bd39a501-5a6e-4385-8262-bb741ad25d82 | `neuwahl/sfx/` | Saal | NEIN-Karten blättern auf den Stapel (nur wenn sie dichter als 0,07 s fallen, derzeit ungenutzt) |
| `klirr1` | Glass, Impact, Glass Jar, Hit, Clink 02 | 3fd6ee42-1d8a-43df-a11e-7c69e6f39daa | `neuwahl/sfx/` | beide | Glas: Glaswand rastet, Glasplatten, Glaskarte, Säulenlinie |
| `klirr2` | Glass, Impact, Glass Jar, Hit, Clink 01 | 4a33fb61-b074-4fcb-8b97-e98e51299777 | `neuwahl/sfx/` | beide | Glas: Urne schwingt mit, Glasplatten, Glaskarte |
| `leder1` | Leather, Creak, Seat, Couch, Chair, Movement, Friction, Various, Squeak | 35f740a4-9f85-4b87-b754-f6c65af22da3 | `neuwahl/sfx/` | Saal | Leder des Kanzlersessels |
| `licht1` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | `zeichen/sfx/` | beide | Lichtwelle, Block leuchtet auf, Strahler, Marke 316 |
| `metallauf1` | Metal, Impact, Pole, Small, Place Down On Metal Surface | cdb5efc1-a3c8-4aac-94ca-d416e8f3045f | `neuwahl/sfx/` | beide | Metall setzt auf: Hürde, Säulenstopp, Waage |
| `polster2` | Chair, Dining, Person Sit Down, Wooden, Cushioned, Recorded Underneath 03 | db48558f-e39a-4c2b-9a68-4367306cf108 | `neuwahl/sfx/` | Saal | Sitzwelle: Polster |
| `polster3` | Objects, Furniture, Couch, Chair, Seat, Leather, Sit, Down, Movement | 1fcb9fd2-86a5-4c3f-a1d7-aa0040da1576 | `neuwahl/sfx/` | Saal | Sitzwelle: Polster, Leder |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | `ohnesteuern/sfx/` | beide | Blase „Folgen“, sehr leise |
| `raste2` | Mechanical, Click, Metalic Selector, Safe | 0a410370-6326-4052-a0ca-14eea5b515a8 | `neuwahl/sfx/` | Studio | kleine Rasten aus Metall: Sitzwelle, Bündnis, Glasplatten, Monate |
| `raste3` | Objects, Container, Metal Case Latch Unlatch | a3485786-3194-424d-be09-a0875c7fd21a | `neuwahl/sfx/` | Studio | satte Rasten: Sitze lösen sich, Ziffern, Säulen, Glaswand, Jahreszahl |
| `raste4` | Mechanical, Latch, Briefcase, Handle, Slide Open, Close | 66455d02-cf27-443d-9355-9f45d95a1cc8 | `neuwahl/sfx/` | Studio | Sitzwelle |
| `raste5` | Mechanical, Latch, Spur, Latch 05 | 0e31511f-b4ae-467e-9861-211dc40cc34e | `neuwahl/sfx/` | Studio | Sitzwelle |
| `raum1` | Ambience, Room Tone, Empty Hall, Deep 02 | c96c249f-f3bf-44ef-90c8-0c624537a7a3 | `neuwahl/sfx/` | Studio | Bett: Luft des Studios |
| `raum2` | Ambience, Room Tone, Empty Hall, Deep 01 | cf056827-47df-4465-816d-dbc6d766b714 | `neuwahl/sfx/` | Saal | Bett: Raumton des großen Saals |
| `riegel1` | Mechanical, Lock, Bolt, Lock, On, Wood, Locking, Unlocking, Takes | b42b2e96-d7a8-42e5-8428-7f2661391b7e | `neuwahl/sfx/` | Saal | Verriegelung löst sich auf „Union“ und „SPD“ |
| `ringlauf2` | Metal, Movement, Metal Object, Spin, Drum, Medium | 8a4d9f6f-bfdc-451d-a2fb-97a16f59b305 | `neuwahl/sfx/` | Studio | Lichtring läuft, Sessel und Waage drehen |
| `rohre1` | Electricity, Buzz & Hum, Fluorescent Light, Buzz & Long, Soft, Power Up, Light Switch, On, Off | 5a57cbea-d1f0-4615-91f7-ced24c5dbd2a | `neuwahl/sfx/` | beide | Lichtsumme (auf 49 Hz gestimmt, das G der Musik), im Studio auch im Bett |
| `saal1` | Crowds, Quiet, Concert Hall, Settling Down, Classical Music, Movement, Seats, Activity 02 | 7d624613-a5db-4e4e-b3e4-10988eea8158 | `neuwahl/sfx/` | Saal | Der Saal füllt sich: leises Rücken und Rascheln, keine Stimmen im Vordergrund |
| `saal2` | Crowds, Quiet, Concert Hall, Settling Down, Classical Music, Movement, Seats, Activity 01 | 28f4bcd0-be0b-44b6-8839-a17aee7faeff | `neuwahl/sfx/` | Saal | Bett: ferner, ruhiger Saal, kaum hörbar |
| `schalt1` | Mechanical, Switch, Light Switch, Turn On, Off, Apartment 13 | 5285a5df-aa6f-490b-b2bc-2bf87ea70253 | `zeichen/sfx/` | Saal | Umschalten der Leuchtanzeige |
| `schalt4` | Mechanical, Switch, Light Switch, Warehouse, Flick, Reverb | e1f7e5f9-8123-4a33-bd62-f05c587c7d2d | `zeichen/sfx/` | beide | Raumanteil der Lichtbänke und des Strahlers |
| `schalt6` | Mechanical, Switch, Light Switch, Flick, Slight Distance x4 | 7da6e97a-bde4-43f3-beb3-648a29b65b07 | `zeichen/sfx/` | Saal | Umschalten der Leuchtanzeige |
| `scheibe1` | Glass, Movement, Large, Loose Panel, Scrape, Movement On Glass 01 | 5323b437-a12f-4351-ac6f-ad0ee0656fd9 | `neuwahl/sfx/` | beide | Glasscheiben gleiten |
| `scheibe2` | Glass, Movement, Large, Loose Panel, Scrape, Movement On Glass 02 | f43dc7c3-f812-4c9e-bfc5-7a0141e377ac | `neuwahl/sfx/` | Studio | Glasplatten und Glaswand fahren |
| `scheibe4` | Doors, Sliding, Cabinet, Sliding Glass, Open And Close | 0e04915e-001d-446d-91ad-d729e68bcb42 | `neuwahl/sfx/` | beide | Glaswand gleitet und rastet ein, Glasplatten „Durchschnitt“ |
| `schiene1` | Metal, Movement, Scrape, Pole, Slide, Smooth x3 | 3285dfbc-a4d0-4a5b-946c-223673ac19e4 | `neuwahl/sfx/` | Saal | Hürde fährt hoch |
| `schiene2` | Metal, Movement, Pole, Slide, Smooth x6 | d440a28e-ce8f-4c35-9b6f-a85c3e28eee8 | `neuwahl/sfx/` | Studio | Sitzwelle: Metall gleitet |
| `schlag1` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Deep Thud, Sanken 02 | 0e98f18f-de53-4029-b188-163575817bc7 | `zeichen/sfx/` | beide | tiefer Schlag: Einstieg, „Union“, „SPD“, „auflöst“ |
| `schlag2` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Bouncing, Deep Thud, Sanken | 12d0b47e-5a95-4c69-b8af-86afaf59b94e | `zeichen/sfx/` | beide | kleiner dumpfer Schlag: Rasten, Stapel, Füller |
| `servo2` | Motors, Servo, Robot Movement, Medium, Electric | f8b205fd-66ef-4193-ac12-de5b15729041 | `neuwahl/sfx/` | Studio | Leitgeräusch: ein einziger Servo für alle Antriebe, je Bewegung anders gestimmt |
| `sitz1` | Vehicles, Mechanism, Bus, Passenger Seat, Fold | 2a26c65e-e2ea-4219-8195-a2198a9c5221 | `neuwahl/sfx/` | Saal | Sitzwelle: Klappsitz, weiche Mechanik |
| `sitz3` | Objects, Furniture, Office Chair, Seat Adjustment, Short Rise, Low | cb73c4b1-84da-4249-890d-45cef79d09b6 | `neuwahl/sfx/` | Saal | Sitze lösen sich, Sitzwelle |
| `sitz5` | Objects, Furniture, Office Chair, Herman Miller, Adjust, Lowering Mechanism, Air Release | 432930b3-f2f0-483b-96e4-d0639b7aeec4 | `neuwahl/sfx/` | Saal | Sitzwelle: Luft der Gasfeder |
| `sitz8` | Objects, Furniture, Office Chair, Height Adjust Down With Pneumatic Lever | d30d1c18-6b9c-43af-906e-134a59da8c45 | `neuwahl/sfx/` | Saal | Sitze lösen sich, Sitzwelle, Marke 316 |
| `stapel2` | Paper, Impact, Money, Notes, Bills, Wad, Bang Table, Straighten, Tidy | bc6116c7-c818-4bfe-bef1-634018d40eba | `neuwahl/sfx/` | beide | Stapel „Durchschnitt“, Füller abgesetzt |
| `stapel3` | Games, Misc, Playing Cards, Deck, Tap On Table, Straighten, Shuffle | 3e45955b-7777-4437-8813-34e12afa5350 | `neuwahl/sfx/` | Saal | Stapel wird gerade gestoßen |
| `stapel4` | Paper, Handle, Thick Paper, Movement, Taps, Various | 7f47f8e9-a6b7-40f6-9d27-286cda9bf550 | `neuwahl/sfx/` | Saal | Bögen schieben sich zusammen |
| `stein3` | Rocks, Friction, Sliding Stone, Heavy, Big 01 | ffb1504d-9e97-4f10-a6f8-e7a5f12bb21c | `neuwahl/sfx/` | Saal | Säulen wachsen: tiefes Rollen |
| `stein4` | Rocks, Friction, Sliding Stone, Heavy, Big 02 | cd0e89db-c92c-4071-bb7d-9aacc531cdd3 | `neuwahl/sfx/` | Saal | Sitzwelle: tiefes Rollen im Boden |
| `stein5` | Rocks, Friction, Sliding Stone, Heavy, Big Mid | 5e7a5f95-ac25-4cfd-bf78-6ec40f356b53 | `neuwahl/sfx/` | Saal | Hürde: tiefes Rollen |
| `stein7` | Rocks, Movement, Stone, Concrete Block, Heavy, Drag On Ground 03 | 0bef54e7-b977-40f0-88f5-cbd44ea7fde7 | `neuwahl/sfx/` | Saal | Säulen wachsen: Stein schleift |
| `steinauf1` | Rocks, Impact, Concrete Block, Set Down On Ground 01 | 3aa6f1e7-4fec-4b6a-9f0d-5114ee65d28e | `neuwahl/sfx/` | Saal | Säule sitzt |
| `steinauf2` | Rocks, Impact, Concrete Block, Heavy, Down On Concrete Ground | 70338fd6-c245-4dde-a6b7-6cafbee550c9 | `neuwahl/sfx/` | Saal | „hängen“: Säulen bleiben stehen |
| `tief1` | Designed, Impact, Bass, Boom, Long, Reverberant Tail, Soft Impact | 841af8c0-4098-4bb0-a26f-8d7851c0a4e2 | `neuwahl/sfx/` | beide | „auflöst“: langer tiefer Impuls |
| `tief2` | Designed, Boom, Big, Deep Impact, Sub 02 | 1bf0eb02-aba3-413c-8442-3b6e306db0cb | `neuwahl/sfx/` | Studio | „Union“ und „SPD“: tiefer weicher Impuls |
| `tief3` | Designed, Boom, Big, Deep Impact, Sub 01 | 93651508-d567-4cbc-b9e1-6a68550965ba | `neuwahl/sfx/` | beide | Einstieg, „Union“, Marke 316 |
| `tief4` | Designed, Rumble, Bass Hit | e4fbcd25-b76c-4f5a-b599-2d130163c415 | `neuwahl/sfx/` | beide | „verliert“, Jahreszahl, Säulenstopp |
| `umschlag2` | Paper, Handle, Envelope, Fall On Table, Small, Empty | 8931b2ec-f666-4028-8747-6a987ab49091 | `neuwahl/sfx/` | Saal | Stimmkarten fallen in die Urne |
| `whoosh` | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | `zeichen/sfx/` | beide | vom Nutzer geliefert: Luft bei Lichtwelle, Zeitraffer, Kamerafahrten |
| `wind2` | Wind, Designed, Paragliding, Flight, Action Camera POV, Wind Blowing, Gusts, Soft, Muffled | 93e1b9c3-d0e2-4dd9-acf2-f5486a681765 | `neuwahl/sfx/` | Saal | Zeitraffer: tiefe Lage der Böe |
| `wind3` | Wind, Designed, Mountain Wind Gusts | 1fdfcb5f-07bc-4ccb-af6a-cd92a47a2908 | `neuwahl/sfx/` | Saal | Zeitraffer: zwei Windböen |
| `zaehl1` | Mechanical, Relay, Medium, Ramp Up, Number Counter 01 | e42366f8-b858-4864-843d-bd5f2062f807 | `neuwahl/sfx/` | Saal | Zählen bis 316: Relais-Zählwerk |
| `zaehl3` | Mechanical, Relay, Long, Slow Stop, Number Counter 02 | 65a79474-409f-4f70-ac12-393055c34029 | `neuwahl/sfx/` | Studio | Zählen bis 316, die große Zahl zählt mit |

Geladen, aber nicht verwendet: `domino1`, `domino2`, `domino3`, `domino4`, `dreh1`, `drehknopf`, `druckwerk`, `energie1`, `feder3`, `feder4`, `feld1`, `glasring`, `holzklotz1`, `holzklotz2`, `holzklotz3`, `hub1`, `hub2`, `karten1`, `karten3`, `knarz1`, `knarz2`, `laschen1`, `laschen2`, `linse1`, `polster1`, `raste1`, `rechner1`, `rechner2`, `rechner3`, `rechner4`, `riegel2`, `ringlauf1`, `ringlauf3`, `ringlauf4`, `rohre2`, `rohre3`, `rohre4`, `saal3`, `scheibe3`, `scheibe5`, `scheibe6`, `schloss1`, `seil1`, `seil2`, `seil3`, `servo1`, `servo3`, `servo4`, `servo5`, `sitz2`, `sitz4`, `sitz6`, `sitz7`, `stapel1`, `steig1`, `stein1`, `stein2`, `stein6`, `stuhl1`, `stuhl2`, `stuhl3`, `stuhl4`, `summ4`, `umschlag1`, `wind1`, `zaehl2`, `zaehlwerk`, `zahlrad`, `zupf1`, `zupf2`.

## Ablaufplan Plenarsaal

Pegel in dB gegen das laute Zehntel der Stimme (lautestes 50-ms-Stück, vor dem Ausweichen im Sprachband).

<!-- Plan Saal Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,05 | Lichtwelle läuft durch die Reihen: Lichtbänke schalten nacheinander | `licht1` `schalt4` `schlag1` `whoosh` `rohre1` | -4.3 |
| 0,14 | Plätze steigen auf und rasten ein (83) | `sitz3` `polster3` `polster2` `sitz8` `sitz1` `sitz5` `stein4` | -11.8 |
| 2,21 | Plätze versinken (62): Verriegelung löst sich mit sattem Schlag | `sitz3` `sitz8` `riegel1` `schlag1` `tief3` | -1.0 |
| 2,21 | … und sinken als Welle in den Boden | `sitz1` `sitz3` `sitz8` `polster3` `polster2` `sitz5` `stein4` | -6.5 |
| 2,65 | Plätze versinken (21): Verriegelung löst sich mit sattem Schlag | `sitz3` `sitz8` `riegel1` `schlag1` `tief3` | -5.6 |
| 2,65 | … und sinken als Welle in den Boden | `polster2` `sitz1` `sitz3` `polster3` `sitz8` `sitz5` `stein4` | -11.1 |
| 5,56 | Umfragebogen gleitet über den Tisch | `blatt1` `stapel2` | -16.8 |
| 5,72 | Umfragebogen gleitet über den Tisch | `blatt3` | -19.3 |
| 5,89 | Umfragebogen gleitet über den Tisch | `blatt5` | -20.3 |
| 6,05 | Umfragebogen gleitet über den Tisch | `blatt2` | -19.3 |
| 6,08 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -19.0 |
| 6,22 | Umfragebogen gleitet über den Tisch | `blatt6` | -20.8 |
| 6,38 | Umfragebogen gleitet über den Tisch | `blatt4` | -19.8 |
| 6,65 | Umfragebogen gleitet über den Tisch | `blatt1` | -20.8 |
| 6,92 | Umfragebogen gleitet über den Tisch | `blatt3` `stapel2` | -17.8 |
| 8,52 | Bögen schieben sich zusammen | `blatt4` `stapel4` `blatt6` | -14.0 |
| 9,46 | … zum Stapel „Durchschnitt“ | `stapel2` `stapel3` `schlag2` | -10.0 |
| 10,53 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -17.3 |
| 11,30 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -18.8 |
| 12,06 | Plätze steigen auf und rasten ein (49) | `sitz3` `sitz1` `polster3` `polster2` `sitz8` `sitz5` `stein4` | -10.5 |
| 13,86 | Block leuchtet auf | `licht1` `rohre1` | -18.3 |
| 16,44 | Licht wechselt | `licht1` `rohre1` | -21.4 |
| 18,28 | Plätze steigen auf und rasten ein (26) | `sitz3` `polster3` `sitz1` `polster2` `sitz8` `sitz5` `stein4` | -11.1 |
| 18,28 | Block leuchtet auf | `licht1` `rohre1` | -18.8 |
| 18,76 | Plätze steigen auf und rasten ein (8) | `sitz3` `sitz8` `polster2` `sitz1` `polster3` `sitz5` `stein4` | -11.8 |
| 18,76 | Block leuchtet auf | `licht1` `rohre1` | -18.8 |
| 19,95 | Hürde „5 %“ fährt hoch, Linie leuchtet auf | `schiene1` `stein5` `metallauf1` `rohre1` | -15.9 |
| 20,50 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -20.3 |
| 20,64 | Säule wächst aus dem Boden | `stein7` `stein3` `steinauf1` | -11.6 |
| 21,52 | Säule wächst aus dem Boden | `stein7` `stein3` `steinauf1` | -11.6 |
| 23,82 | „hängen“: Säulen bleiben unter der Linie stehen | `steinauf2` `schlag1` `klirr1` `rohre1` | -12.0 |
| 24,77 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -19.7 |
| 24,80 | Kanzlersessel dreht sich | `dreh2` `leder1` `sitz1` | -17.3 |
| 25,12 | Strahler auf den Kanzlersessel | `licht1` `schalt4` | -12.3 |
| 27,57 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -18.8 |
| 27,86 | Zählen bis 316 | `zaehl1` `rohre1` | -19.1 |
| 29,75 | … 316 erreicht | `sitz8` `licht1` `schlag1` | -10.0 |
| 30,77 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -16.9 |
| 31,45 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -17.5 |
| 31,89 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -18.1 |
| 32,73 | Bündnis leuchtet auf | `schalt1` `licht1` `rohre1` | -18.7 |
| 33,53 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -19.3 |
| 36,26 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -20.0 |
| 36,51 | Glaswand gleitet hoch | `scheibe4` `scheibe1` `hub3` `klirr1` | -11.0 |
| 38,77 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -19.9 |
| 40,65 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -19.9 |
| 42,10 | Bündnis leuchtet auf | `schalt1` `licht1` `rohre1` | -19.9 |
| 42,90 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -19.9 |
| 44,39 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -19.9 |
| 44,87 | Bündnis leuchtet auf | `schalt6` `licht1` `rohre1` | -19.9 |
| 45,67 | Bündnis leuchtet auf | `schalt1` `licht1` `rohre1` | -19.9 |
| 47,00 | Glaswand fährt zurück | `scheibe4` | -19.8 |
| 48,24 | Grenzen schwanken | `rohre1` `fahrt3` | -20.8 |
| 49,35 | Zeitraffer am Himmel: zwei Windböen | `wind3` `wind2` `whoosh` | -12.0 |
| 50,47 | Anzeige schaltet auf 2028 um | `schalt6` `schalt4` | -18.0 |
| 51,16 | Anzeige schaltet auf 2029 um | `schalt6` `schalt4` | -18.0 |
| 52,52 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -17.8 |
| 53,99 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -16.8 |
| 54,20 | Stimmkarte fällt in die Urne | `brief1` `klirr2` | -16.8 |
| 54,42 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -16.8 |
| 54,62 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -16.8 |
| 54,82 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -16.8 |
| 54,98 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -18.8 |
| 55,13 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -18.8 |
| 55,25 | Stimmkarte fällt in die Urne | `brief1` `klirr2` | -18.8 |
| 55,25 | „verliert“: NEIN überwiegt | `schalt6` `licht1` `tief4` | -12.0 |
| 55,37 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -18.8 |
| 55,49 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -18.8 |
| 55,61 | Stimmkarte fällt in die Urne | `umschlag2` `klirr2` | -18.8 |
| 55,83 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -18.7 |
| 56,05 | Füller unterschreibt | `feder1` `feder2` `stapel2` | -13.6 |
| 57,57 | „auflöst“: alle Plätze versinken | `sitz3` `sitz8` `schlag1` `tief1` | -2.8 |
| 57,57 | … als eine große Welle von vorn nach hinten | `polster2` `sitz1` `sitz3` `sitz8` `polster3` `sitz5` `stein4` | -7.8 |
| 57,62 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -17.2 |
| 59,31 | Der Saal füllt sich: alle Plätze steigen | `sitz8` `sitz1` `sitz3` `polster2` `polster3` `sitz5` `stein4` `saal1` | -8.5 |
<!-- Plan Saal Ende -->

## Ablaufplan Studio

<!-- Plan Studio Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,02 | Lichtwelle läuft durch die Reihen: Lichtbänke schalten nacheinander | `raste3` `licht1` `tief3` `rohre1` `whoosh` `raste2` `raste5` `raste4` | -3.0 |
| 1,12 | Lichtwelle läuft durch die Reihen: Lichtbänke schalten nacheinander | `raste3` `licht1` `tief3` `rohre1` `whoosh` `raste2` `raste5` `raste4` | -4.3 |
| 1,22 | Große Ziffern fahren hoch | `servo2` `hub3` `raste3` `schlag2` `tief3` | -9.8 |
| 2,21 | Plätze versinken (60): Verriegelung löst sich mit sattem Schlag | `raste3` `gatter` `schlag2` `tief2` | -1.0 |
| 2,21 | … und sinken als Welle in den Boden | `raste2` `raste3` `raste4` `raste5` `servo2` `hub3` `schiene2` `zaehl3` | -6.5 |
| 2,22 | Große Ziffern fahren hoch | `servo2` `hub3` `raste3` `schlag2` `tief3` | -9.8 |
| 2,65 | Plätze versinken (29): Verriegelung löst sich mit sattem Schlag | `raste3` `gatter` `schlag2` `tief2` | -5.9 |
| 2,65 | … und sinken als Welle in den Boden | `raste3` `raste2` `raste5` `raste4` `servo2` `hub3` `schiene2` | -11.4 |
| 4,80 | Ziffern fahren zurück | `servo2` `schlag2` | -25.4 |
| 5,03 | Glasplatten der Umfragen fahren hoch | `servo2` `scheibe2` `klirr1` `raste2` `klirr2` | -14.8 |
| 5,50 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -20.4 |
| 6,35 | Glasplatten der Umfragen fahren hoch | `servo2` `scheibe2` `klirr1` `raste2` `klirr2` | -14.8 |
| 8,53 | Glasplatten schieben sich zum „Durchschnitt“ zusammen | `scheibe1` `klirr1` `raste2` `klirr2` `scheibe4` `schlag2` | -10.0 |
| 10,03 | Glasplatte fährt zurück | `servo2` `schlag2` | -22.4 |
| 11,05 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -19.7 |
| 12,06 | Plätze steigen auf und rasten ein (60) | `raste3` `raste2` `raste5` `raste4` `servo2` `hub3` `schiene2` | -10.5 |
| 13,38 | Große Ziffern fahren hoch | `servo2` `hub3` `raste3` `schlag2` | -14.8 |
| 13,56 | Große Ziffern fahren hoch | `servo2` `hub3` `raste3` `schlag2` | -14.8 |
| 17,40 | Ziffern fahren zurück | `servo2` `schlag2` | -25.4 |
| 18,28 | Plätze steigen auf und rasten ein (29) | `raste3` `raste2` `raste5` `raste4` `servo2` `hub3` `schiene2` | -11.4 |
| 18,76 | Plätze steigen auf und rasten ein (22) | `raste3` `raste2` `raste5` `raste4` `servo2` `hub3` `schiene2` | -11.8 |
| 19,75 | Hürde „5 %“ fährt hoch, Linie leuchtet auf | `servo2` `raste3` `metallauf1` `rohre1` | -15.9 |
| 20,40 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -20.2 |
| 20,54 | Säule wächst aus dem Boden | `servo2` `hub3` `raste3` `schlag2` | -11.6 |
| 21,42 | Säule wächst aus dem Boden | `servo2` `hub3` `raste3` `schlag2` | -11.6 |
| 23,82 | „hängen“: Säulen bleiben unter der Linie stehen | `metallauf1` `raste3` `tief4` `rohre1` | -12.9 |
| 24,45 | Kanzlersessel dreht sich | `servo2` `raste3` `ringlauf2` | -17.3 |
| 24,77 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -20.6 |
| 25,42 | Strahler auf den Kanzlersessel | `licht1` `schalt4` `raste3` `rohre1` | -11.3 |
| 27,41 | Große Ziffern fahren hoch | `servo2` `hub3` `raste3` `schlag2` | -14.8 |
| 27,86 | Zählen bis 316 | `zaehl3` `rohre1` | -19.1 |
| 29,75 | … 316 erreicht | `raste3` `licht1` `tief3` | -10.0 |
| 30,77 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -17.3 |
| 31,45 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -17.9 |
| 31,89 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -18.5 |
| 32,73 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -19.1 |
| 33,53 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -19.7 |
| 34,38 | Ziffern fahren zurück | `servo2` `schlag2` | -25.4 |
| 36,26 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -20.0 |
| 36,39 | Glaswand gleitet hoch | `servo2` `scheibe2` `raste3` `klirr1` `schlag2` | -11.3 |
| 38,12 | Glaswand fährt zurück | `servo2` `raste3` | -19.8 |
| 38,48 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -20.3 |
| 39,97 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -20.3 |
| 40,87 | Glaswand gleitet hoch | `servo2` `scheibe2` `raste3` `klirr1` `schlag2` | -11.3 |
| 41,85 | Glaswand fährt zurück | `servo2` `raste3` | -19.8 |
| 42,32 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -21.7 |
| 42,62 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -21.7 |
| 42,92 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -21.7 |
| 43,87 | Große Ziffern fahren hoch | `servo2` `hub3` `raste3` `schlag2` | -14.8 |
| 44,39 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -20.3 |
| 44,87 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -20.3 |
| 45,67 | Bündnis leuchtet auf | `raste2` `licht1` `rohre1` | -20.3 |
| 46,88 | Ziffern fahren zurück | `servo2` `schlag2` | -25.4 |
| 48,22 | Grenzen schwanken | `rohre1` `fahrt3` | -20.8 |
| 49,30 | Lichtring läuft durch zwei Jahre | `ringlauf2` `servo2` `whoosh` `raste2` | -13.0 |
| 49,67 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -20.3 |
| 50,25 | Jahreszahl rastet um | `raste3` `schlag2` `tief4` | -11.9 |
| 50,92 | Jahreszahl rastet um | `raste3` `schlag2` `tief4` | -11.6 |
| 52,10 | Urne und Waage fahren hoch | `servo2` `hub3` `raste3` `schlag2` | -19.0 |
| 52,50 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -20.8 |
| 53,66 | Stimmkarte fällt in die Urne | `klirr1` `brief1` | -17.4 |
| 54,14 | Stimmkarte fällt in die Urne | `klirr2` `brief1` | -17.4 |
| 54,60 | Pult fährt hoch | `servo2` `hub3` `raste3` `schlag2` | -21.0 |
| 54,61 | Stimmkarte fällt in die Urne | `klirr1` `brief1` | -17.4 |
| 55,09 | Stimmkarte fällt in die Urne | `klirr2` `brief1` | -17.4 |
| 55,15 | „verliert“: NEIN überwiegt | `raste3` `ringlauf2` `metallauf1` `tief4` | -12.0 |
| 55,98 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -19.2 |
| 56,08 | Füller unterschreibt | `feder1` `feder2` `stapel2` | -14.3 |
| 57,35 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -18.9 |
| 57,57 | „auflöst“: alle Plätze versinken | `raste3` `gatter` `schlag1` `tief1` | -3.5 |
| 57,57 | … als eine große Welle von vorn nach hinten | `raste5` `raste2` `raste3` `raste4` `servo2` `hub3` `schiene2` | -8.5 |
| 57,85 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -19.1 |
| 58,98 | Große Ziffern fahren hoch | `servo2` `hub3` `raste3` `schlag2` | -14.8 |
| 59,31 | Der Saal füllt sich: alle Plätze steigen | `raste2` `raste3` `raste4` `raste5` `servo2` `hub3` `schiene2` `rohre1` | -9.3 |
| 61,00 | Ziffern fahren zurück | `servo2` `schlag2` | -25.4 |
| 61,62 | Lichtwelle läuft durch die Reihen: Lichtbänke schalten nacheinander | `raste3` `licht1` `tief3` `rohre1` `whoosh` `raste2` `raste5` `raste4` | -3.6 |
| 61,92 | Schnelle Kamerafahrt: Hauch Luft | `whoosh` `fahrt3` | -20.7 |
<!-- Plan Studio Ende -->
