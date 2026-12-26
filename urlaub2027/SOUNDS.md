# Geräusche „Urlaub 2027: 2027 klaut dir vier Feiertage“ (Kalender-App)

Stand: 25.12.2026. Mischung mit `python urlaub2027/audio_urlaub.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund 35 Sekunden Rechenzeit). Ausgabe `mix_urlaub_music.flac` (mit Musik) und `mix_urlaub_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.037.091 Samples (63,273 s = 29 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1,5 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife. Die Stiltests mischt weiter `ton_test.py`.

**Zeiten:** Das Skript liest beim Start alle Zeitpunkte aus `src/zeit.js` (`T`, `L`), die Flugdauer `LOS` aus `src/lagen.js` und die Folgen-Blase aus `src/ov.js`. Wird dort etwas verschoben, genügt ein neuer Lauf. Schläge sitzen auf dem Zeitpunkt selbst, ein Luftzug hat seine lauteste Stelle dort, wo die Bewegung nach ihrer Kurve (`eIO`, `eWeg`) am schnellsten ist, und die elf Glastöne liegen auf dem Monatsersten, den das laufende Licht gerade erreicht.

**Stimme:** Tom Magic (ElevenLabs, eleven_v4), `voice/stimme.flac` ab t = 0 unverändert, nur Pegel und Mischkette.

**Musik (vom Nutzer gewählt am 26.12.2026, „Nimm B“):** „Midnight Specials“ (Ash Niño, Epidemic Sound, Nu-Disco-Funk, 105 BPM, ID 550f7568-7b1a-31f5-aa52-59526abe9c9b, Datei `sfx/ES_Midnight Specials - Ash Nino.wav`, laden mit `node kit/epidemic.mjs music <ID> urlaub2027/sfx`). „Displaced“ passte ihm hier nicht („Das passt nicht rein“): zu dunkel und kühl für Urlaub. 28 Takte je Schleife, das Tempo ist um 1,15 Prozent auf 106,2 BPM gezogen, zwei Halbtöne tiefer (g-Moll, passt zu Glastönen und Marimba). Taktfolge und Pegel stehen in der Tabelle `MUSIK` in `audio_urlaub.py`.

**Andere Musik:** `python urlaub2027/audio_urlaub.py --musik=<name>` schreibt `mix_urlaub_music_<name>.flac`, das Bild wird dafür nicht neu gerendert.

| Name | Stück | ID | Im Film |
|---|---|---|---|
| `lucid` | Lucid, Ballpoint, 105 BPM | 9ec8511a-42e2-43ae-a1ef-a28c872157bd | 28 Takte, sonnig und warm |
| `midnight` (Vorgabe) | Midnight Specials, Ash Niño, 105 BPM | 550f7568-7b1a-31f5-aa52-59526abe9c9b | 28 Takte, zwei Halbtöne tiefer, Nu-Disco-Funk |
| `solidago` | Solidago, Dye O, 120 BPM | b4e644c2-0cdd-4329-8117-bce1dd5064bd | 32 Takte, sonnig mit mehr Schwung |
| `displaced` (bis 26.12.2026) | Displaced, Robert Ruth, 110 BPM | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | 29 Takte |

Geprüft und nicht genommen: „näckros“ und „påallasättochvis“ (bomull), „Gatwick Parking“ (Aiolos Rue).

**Weniger ist mehr:** Nur Schlüsselstellen haben einen Schlag, Ansichtswechsel einen weichen Wisch. Im Sprachband (500 bis 4000 Hz) weichen die Geräusche Wort für Wort so weit aus, dass sie mindestens 10 dB unter Tom liegen, und kommen in jeder Pause sofort zurück. Tiefe und Glanz weichen weniger, deshalb bleibt der Einstieg kräftig.

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Gestaltete Klänge der Bibliothek sind nur `pop`, `abgelehnt`, `tief2` und `tief3`, der Rest sind Aufnahmen echter Gegenstände und Bewegungen. Die Dateien liegen nur lokal (`<ordner>/sfx/<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `tippen1` | Communications, Cellphone, Stylus Pen, Tap On Phone Or Tablet Screen | b5c1325c-1b54-42a2-bc61-b6e13be0f83f | `urlaub2027` | Fingertipp auf Glas, jeder Tipper |
| `taste1` | Mechanical, Click, Button, Press, Analog, Plastic | ac43ef87-82ec-4f19-a6b9-fb8eacae70f3 | `zeichen` | Körper unter jedem Tipper, Klack |
| `zupf2` | Stretched, Tight, Long, Pull, Release, Twang 02 | 3286266d-0c20-443a-a04a-915f05af30b2 | `neuwahl` | kurzer tiefer Körper unter Tippern, Klacks und Landungen |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | `ohnesteuern` | Tag springt auf, Blase „Folgen“ (sehr leise) |
| `raste1` | Mechanical, Click, Click, Metal, Tiny, High | d06f47c7-7d7c-42cf-9336-0ba36b14a076 | `neuwahl` | Einrasten der Feiertage |
| `raste2` | Mechanical, Click, Metalic Selector, Safe | 0a410370-6326-4052-a0ca-14eea5b515a8 | `neuwahl` | roter Rahmen schließt sich |
| `platte2` | Rocks, Impact, Concrete Slab, Drop On Rubble Pile 02 | b63266f0-3a34-42ff-ad47-6433722e18f5 | `ohnesteuern` | Körper der Landungen |
| `reissen1` | Paper, Rip, Sheets, Tear 02 | 37811ec6-786d-45e6-9fd0-3a6f35809394 | `urlaub2027` | „klaut“: Reißen |
| `reissen2` | Paper, Rip, Paper Bag, Tear 04 | db807c00-5135-402d-b2fe-46cbcba1f11b | `urlaub2027` | „klaut“: Anriss |
| `reissen3` | Paper, Rip, Paper Sheets, Single 01 | 336e466e-c4b2-492c-b77f-2b50776db71f | `urlaub2027` | „klaut“: heller Riss |
| `riss3` | Cardboard, Rip 12 | 4c069f2e-2a6a-48d0-a492-105af09ca0e8 | `steuern_popup` | Spannung kurz vor dem Reißen |
| `kalender1` | Notepad, Small, Binded Page, Tear Out 05 | 5c48bd2e-b2d6-4935-81f9-4c5f8682af9f | `steuern_popup` | „klaut“: Kalenderblatt |
| `karton1` | Objects, Packaging, Cardboard Sheet, Drop Down On Cardboard Box 02 | d68ab8e5-502c-4871-a7c5-f01bcc554e2d | `steuern_popup` | „klaut“: satter Ruck |
| `karton2` | Objects, Packaging, Cardboard Sheet, Drop Down On Cardboard Box 01 | 9d27560f-aaad-44e3-88eb-426a085d8bed | `steuern_popup` | „Rückgängig nicht möglich“, Stempel, Arbeitstage |
| `swisch1` | Swooshes, Swish, Fast, Clothy | 0b66a972-0aa7-4886-a1ae-f06cf284d626 | `urlaub2027` | Tage fliegen weg, Ansichtswechsel (leise) |
| `swisch3` | Swooshes, Swish, Swoosh, Short, Fast, Multiple 02 | 1254e51e-8c20-4c63-bc8e-16ecc9c3bd65 | `urlaub2027` | Flug der vier Tage |
| `wisch1` | Swooshes, Swish, Cane, Whoosh Through Air, Whip, Fast | 3f1dd139-e30d-4d23-b7af-446f763a33f4 | `urlaub2027` | Ansichtswechsel, Meldungen |
| `abgelehnt` | User Interface, Alert, Denied | 5c55206c-d783-4ff2-8ca0-d1ec7fd4c34f | `urlaub2027` | „Rückgängig nicht möglich“, Arbeitstage (sehr leise) |
| `flip1` | Games, Misc, Playing Card, Single, Turn Over On Table, Flip | 8ee5e5a9-ad54-454e-a792-a639196b560f | `urlaub2027` | Klacks, Urlaubstage klappen um |
| `flip2` | Games, Misc, Playing Card, Dealing Table, Flip, Singles | 77f9e407-393a-45a3-b170-ab1a0761c68e | `urlaub2027` | wie `flip1` |
| `flip3` | Playing Card, Single, Place Down On Table 04 | df71d4c4-a0a3-4237-a591-79ec392ad1af | `urlaub2027` | wie `flip1` |
| `flip4` | Playing Card, Single, Place In Hand 02 | 43416e09-8086-4eed-b3ef-5f44f3dbf697 | `urlaub2027` | wie `flip1` |
| `karten1` | Games, Misc, Playing Cards, Card Deck, Cards Shuffling, Riffeling On Cardboard | 7ba11c28-0aeb-49cf-ba7f-856a3eae3733 | `neuwahl` | Karte teilt sich in zehn Tage |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | `zeichen` | elf Monate, je ein leiser Glaston (g-Moll-Pentatonik) |
| `glas2` | Glasses, Wine, Crystal, Hit Together 05 | 478019f4-5fa1-4256-9400-ae4d165438d7 | `zeichen` | Karfreitag, „22 Tage frei“, Haken „genehmigt“ |
| `klirr1` | Glass, Impact, Glass Jar, Hit, Clink 02 | 3fd6ee42-1d8a-43df-a11e-7c69e6f39daa | `neuwahl` | alle vier Tage pulsen am Wochenende |
| `rieseln1` | Dirt & Sand, Dust, Settling, Tumbling, Multiple Stones, Debris | 0e90e09e-49e5-414c-8bee-81916a39ac49 | `ohnesteuern` | feines Rieseln, solange das Licht läuft (nur über 2,2 kHz) |
| `filzstift1` | Objects, Writing, Marker Pen, Long Strokes On Cardboard Sheet | c47f0472-23ae-46b4-be16-06571a0136e2 | `ohnesteuern` | roter Rahmen, Haken auf dem Knopf |
| `stempel1` | Office Supplies, Rubber Stamp, Document 01 (nach Länge zugeordnet) | d530c5b9-3047-42fe-a06a-7c479d637b60 | `steuern_popup` | „Eingereicht“ |
| `stempel2` | Objects, Office, Stamp, Press, Marking Document, Variations | 87fddb71-8128-45ce-bd48-2809b5486f1d | `steuern_popup` | „Eingereicht“ |
| `blatt2` | Sheet, Laminated, Slide On Wooden Table 04 | 4b1eeb52-0176-4c79-b2e3-4d78d8127903 | `neuwahl` | Ersatztage gleiten weiter |
| `blatt4` | Sheet, Laminated, Slide On Wooden Table 03 | 4c2863f5-d2a8-4a41-9c57-4bbfcc06759a | `neuwahl` | Ersatztage gleiten weiter |
| `marimba2` | Musical, Percussion Tuned, Short Phrase, Musical Accent, Notification, Attention, Marimba 07 | 751c44ab-8d9f-44ca-9027-e3cd99f72422 | `urlaub2027` | Meldung „Urlaub genehmigt“ (sieben Halbtöne höher, passt zu G) |
| `flick3` | Objects, Book, Magazine, Thick, Pages, Flip, Fast | 627d8298-4e1b-4618-a6a4-01cf891b4559 | `steuern_popup` | das Jahr füllt sich zum Schluss (sehr leise) |
| `tief2` | Designed, Boom, Big, Deep Impact, Sub 02 | 1bf0eb02-aba3-413c-8442-3b6e306db0cb | `neuwahl` | Tiefe unter Landungen und Stempel |
| `tief3` | Designed, Boom, Big, Deep Impact, Sub 01 | 93651508-d567-4cbc-b9e1-6a68550965ba | `neuwahl` | Wochenende leuchtet, große Zahl |

Geladen, aber im Film nicht verwendet: `tippen2` 15722e6b-5840-4813-8b58-db234c1a6f6a, `swisch2` 0777d9b6-0728-4c50-ba5f-a2eb8028a9ae, `marimba1` 5bfabe13-bfaf-42f2-ade9-0ffc645e887e; nur in den Stiltests: schere1 `c9f2aa87-915a-4eb4-8861-1df642219bf4`, schere2 `e5c4b173-5f14-4bcd-bf6c-4e8e0b0fdf32`, schere3 `77984d38-fcf2-4f11-a018-3e234b8f91a7`, wisch2 `533f6b04-a7b5-445a-8cd2-8557412daa2e`, wisch3 `e336aa25-1545-4d05-a72c-71706694b981`, ordner `c966287b-936b-4108-9b47-01c3ae8f9921`, platsch `d293a9fa-b16e-4094-a1f1-a3c2e45aaae2`, tauchen `4a8c023d-2133-409b-859b-a7c954a3de4d`, unterwasser1 bis 3 `d6582b8e-b5c7-49fb-8a85-0565e899f974`, `9f8f4aea-e56c-47f9-9374-2644553b9e92`, `060ce227-47f7-4fa8-995d-f9ac256d3043`.

## Ablaufplan (schreibt `audio_urlaub.py -v`)

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, bevor die Geräusche der Stimme ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,28 | Tipp 1: der Feiertag springt auf | `tippen1` `taste1` `zupf2` `pop` `raste1` | +1.0 |
| 0,66 | Tipp 2: der Feiertag springt auf | `tippen1` `taste1` `zupf2` `pop` `raste1` | +1.0 |
| 1,02 | Tipp 3: der Feiertag springt auf | `tippen1` `taste1` `zupf2` `pop` `raste1` | +1.0 |
| 1,30 | Tipp 4: der Feiertag springt auf | `tippen1` `taste1` `zupf2` `pop` `raste1` | +1.0 |
| 1,72 | „klaut“: vier Tage reißen aus dem Kalender | `riss3` `reissen2` `karton1` `reissen1` `kalender1` `reissen3` | +2.5 |
| 1,72 | Tag 1 fliegt weg | `swisch1` `swisch3` | -1.5 |
| 1,77 | Tag 2 fliegt weg | `swisch1` `swisch3` | -2.2 |
| 1,82 | Tag 3 fliegt weg | `swisch1` `swisch3` | -2.9 |
| 1,87 | Tag 4 fliegt weg | `swisch1` `swisch3` | -3.6 |
| 2,36 | Klack 1 in die Meldung | `flip1` `zupf2` `taste1` `platte2` | +0.5 |
| 2,46 | Klack 2 in die Meldung | `flip3` `zupf2` `taste1` `platte2` | +0.5 |
| 2,56 | Klack 3 in die Meldung | `flip1` `zupf2` `taste1` `platte2` | +0.5 |
| 2,66 | Klack 4 in die Meldung | `flip2` `zupf2` `taste1` `platte2` | +0.5 |
| 3,40 | Tipp auf „Rückgängig“ | `tippen1` `taste1` `zupf2` | -2.0 |
| 3,46 | Abgelehnt: die Meldung schüttelt sich | `abgelehnt` `karton2` | -1.5 |
| 4,28 | Der Kalender klappt zu drei Wochen auf | `wisch1` `swisch1` | -7.0 |
| 4,56 | Feiertag 1 gleitet in seine Woche | `swisch3` | -15.0 |
| 5,08 | Feiertag 2 gleitet in seine Woche | `swisch3` | -15.0 |
| 5,20 | Feiertag 1 rastet am Wochenende ein | `raste1` `platte2` `zupf2` `tief2` | -6.0 |
| 5,94 | Feiertag 2 rastet am Wochenende ein | `raste1` `platte2` `zupf2` `tief2` | -6.0 |
| 6,26 | Feiertag 3 gleitet in seine Woche | `swisch3` | -15.0 |
| 6,62 | Feiertag 4 gleitet in seine Woche | `swisch3` | -15.0 |
| 7,12 | Feiertag 3 rastet am Wochenende ein | `raste1` `platte2` `zupf2` `tief2` | -7.0 |
| 7,48 | Feiertag 4 rastet am Wochenende ein | `raste1` `platte2` `zupf2` `tief2` | -6.0 |
| 8,38 | SA und SO leuchten, alle vier Tage pulsen | `tief3` `klirr1` | -9.0 |
| 9,86 | Zwölf Monate von Pfingsten an | `wisch1` `swisch1` | -8.5 |
| 11,05 | feines Rieseln, solange das Licht läuft | `rieseln1` | -27.0 |
| 11,18 | Licht erreicht Monat 1 | `glas1` | -18.5 |
| 11,44 | Licht erreicht Monat 2 | `glas1` | -19.6 |
| 11,71 | Licht erreicht Monat 3 | `glas1` | -19.7 |
| 11,98 | Licht erreicht Monat 4 | `glas1` | -18.9 |
| 12,24 | Licht erreicht Monat 5 | `glas1` | -20.0 |
| 12,51 | Licht erreicht Monat 6 | `glas1` | -20.1 |
| 12,77 | Licht erreicht Monat 7 | `glas1` | -19.2 |
| 13,04 | Licht erreicht Monat 8 | `glas1` | -20.3 |
| 13,31 | Licht erreicht Monat 9 | `glas1` | -20.5 |
| 13,57 | Licht erreicht Monat 10 | `glas1` | -19.6 |
| 13,84 | Licht erreicht Monat 11 | `glas1` | -20.7 |
| 14,05 | Karfreitag 2028 springt auf | `glas2` `raste1` `zupf2` `tief2` | -5.0 |
| 16,40 | Die Meldung steigt wieder auf | `wisch1` `swisch1` | -11.0 |
| 18,02 | Tipp: die Tage werden zurückgeklaut | `tippen1` `taste1` `zupf2` `pop` | -5.0 |
| 20,75 | Die Karte teilt sich in zehn Urlaubstage | `karten1` `swisch1` `flip4` `flip1` `flip3` `flip2` | -6.0 |
| 22,37 | Aus zehn Tagen werden 22 | `wisch1` `swisch1` | -10.0 |
| 22,62 | „zweiundzwanzig“: Glasklang zur großen Zahl | `glas2` `tief3` | -10.0 |
| 23,51 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -21.0 |
| 25,42 | Fahrt zu Ostern | `wisch1` `swisch1` | -8.5 |
| 28,22 | Urlaubstag 1 klappt um | `tippen1` `taste1` `flip1` `zupf2` | -8.0 |
| 28,72 | Urlaubstag 2 klappt um | `tippen1` `taste1` `flip2` `zupf2` | -8.0 |
| 29,22 | Urlaubstag 3 klappt um | `tippen1` `taste1` `flip4` `zupf2` | -8.0 |
| 29,72 | Urlaubstag 4 klappt um | `tippen1` `taste1` `flip1` `zupf2` | -8.0 |
| 31,55 | Roter Rahmen um zehn freie Tage | `filzstift1` `raste2` `platte2` | -11.0 |
| 34,02 | Fahrt zum Mai | `wisch1` `swisch1` | -8.5 |
| 36,02 | Urlaubstag 5 klappt um | `tippen1` `taste1` `flip1` `zupf2` | -8.0 |
| 36,90 | Urlaubstag 6 klappt um | `tippen1` `taste1` `flip3` `zupf2` | -8.0 |
| 37,10 | Urlaubstag 7 klappt um | `flip1` `zupf2` | -10.0 |
| 37,30 | Urlaubstag 8 klappt um | `flip2` `zupf2` | -10.5 |
| 37,50 | Urlaubstag 9 klappt um | `flip4` `zupf2` | -10.5 |
| 37,70 | Urlaubstag 10 klappt um | `flip1` `zupf2` | -9.0 |
| 38,80 | Roter Rahmen um zwölf freie Tage | `filzstift1` `raste2` `platte2` | -11.0 |
| 41,40 | Alle zehn Tage im Überblick | `wisch1` `swisch1` | -8.5 |
| 43,20 | Stempel: „Eingereicht“ | `stempel1` `stempel2` `karton2` `tief2` | -2.5 |
| 43,50 | Haken auf dem Knopf | `filzstift1` | -15.0 |
| 45,62 | Zwei Länder im Dezember | `wisch1` `swisch1` | -8.5 |
| 49,70 | 1. Ersatztag gleitet weiter | `blatt4` `wisch1` | -12.0 |
| 50,12 | 2. Ersatztag gleitet weiter | `blatt2` `wisch1` | -12.0 |
| 50,65 | 1. Ersatztag rastet am Dienstag ein | `raste1` `platte2` `zupf2` | -8.0 |
| 51,07 | 2. Ersatztag rastet am Montag ein | `raste1` `platte2` `zupf2` | -7.0 |
| 52,65 | Arbeitstage bleiben stehen und schütteln sich | `karton2` `abgelehnt` | -13.0 |
| 55,07 | Zwei Antworten gleiten herein | `wisch1` `swisch1` | -9.5 |
| 56,17 | Tipper bei der Abstimmung: „Nachholen“ | `tippen1` `taste1` `zupf2` `pop` | -5.0 |
| 57,61 | Tipper bei der Abstimmung: „So lassen“ | `tippen1` `taste1` `zupf2` `pop` | -5.0 |
| 59,72 | Neue Meldung (Marimba) | `marimba2` `wisch1` | -8.0 |
| 60,05 | Das Jahr füllt sich Monat für Monat | `flick3` | -21.0 |
| 60,85 | Haken: „Urlaub genehmigt“ | `raste1` `zupf2` `glas2` | -4.5 |
| 61,62 | Die Meldung gleitet weg | `wisch1` | -15.0 |
<!-- Plan Ende -->
