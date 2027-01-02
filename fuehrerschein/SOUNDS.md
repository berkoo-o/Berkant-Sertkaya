# Geräusche „Dein Führerschein verpetzt dich“

## Film (2D-Motion)

Stand 02.01.2027. Die Geräusche sind ausgesucht, geschnitten und gemessen, aber noch nicht gemischt. **Niemand hat sie bisher angehört.** Die Zeiten stammen aus der Tabelle in `BAUEN.md`; gemischt wird mit den echten Ereigniszeiten des fertigen Films.

Alle 67 Dateien liegen als `fuehrerschein/sfx/fs_<name>.48k.wav` (48 kHz, stereo, Spitze bei −3 dBFS), die ungeschnittenen Aufnahmen in `fuehrerschein/sfx/roh/`. Beides kommt nicht ins Repository. Nachladen: `node kit/epidemic.mjs get <id> fuehrerschein/sfx/roh`.

**Weniger ist mehr:** Die Tabelle ist eine Auswahl, kein Plan, alles zu spielen. Jedes Geräusch braucht eine sichtbare Bewegung, und die Folgen-Blase (24,3 bis 27,0) bleibt ohne Ton. Kräftig sind nur der Einstieg, der Stempel und der Balken über der 174.

**Mit dem Hörmodell von „earshot“ geprüft** (`kit/ton_hoeren.py`, 02.01.2027): Fast alle Geräusche passen zu ihrer Beschreibung, in den drei Musikstücken ist kein Gesang zu erkennen.

### Zuordnung

| Zeit | Action | Dateien | Hinweis |
|---|---|---|---|
| 0,05 bis 0,95 | Acht schwarze Balken schießen über die Karte | `balken1`, `balken2`, `balken3`, `balken4`, `balken5`, `balken6`, `balken7`, `balken8` | Je Balken eine andere Datei, 1 bis 4 Klebeband, 5 bis 8 Filzstift, abwechselnd. Auf 0,10 bis 0,15 s kürzen. |
| 0,05 bis 0,95 | Der Balken schlägt am Ende an | `anschlag1`, `anschlag2` | Trockener Klack auf dem Nachfedern, nicht bei jedem Balken. |
| 0,95 | Die 5 reißt sich los | `abriss1`, `abriss2` | Endet genau auf dem Aufprall. |
| 1,02 | Die 5 knallt dem Zuschauer entgegen | `wucht1`, `wucht2`, `tief1` | `wucht1` ist der Schlag, `tief1` leise darunter. Lautestes Geräusch des Films. |
| 4,20 / 4,55 / 4,90 / 5,20 | Karten 1 bis 4 schnellen hervor | `karte1`, `karte2`, `karte3`, `karte4` (Reserve `karte5`) | Echte Spielkarten, geschnippt und aufgelegt. Die erste Auswahl (laminierte Blätter) klang laut Hörmodell nach nassem Schmatzen und wurde am 02.01.2027 ersetzt. |
| 5,20 / 15,63 / 35,83 | Karte liegt auf oder kommt zur Ruhe | `ablage1`, `ablage2`, `ablage3` | Echte Plastikkarte auf dem Tisch. |
| 7,80 | Die 5 setzt sich auf die Treppe | `anschlag3` | Mit `ablage1` leise darunter. |
| 8,98 | „Verloren“: Karte trudelt weg | `trudel1`, `trudel2` | Wackelndes Foto, am Ende ausblenden. |
| 9,54 | „Geklaut“: blitzschnell weggezogen | `klau1`, `klau2` | Beide zusammen: Griff, dann Luftzug. |
| 10,34 / 27,26 / 50,35 | Karte dreht sich um | `wenden1`, `wenden2` | `wenden1` für die kurze Drehung, `wenden2` für die großen. |
| 11,20 bis 12,30 | Reiter rücken zur Zählreihe | `rast1`, `rast2`, `rast3` | Nur auf drei der fünf Reiter, sonst klappert es. |
| 12,89 bis 15,63 | Reiter klappen zu Fragezeichen um | `walze2` | Vier Klicks in 0,3 s, einmal. |
| 16,80 / 28,60 | Textmarker zieht über Datum und 01.06 | `marker1`, `marker2` | Nach der Länge des Strichs kürzen. |
| 17,80 / 30,10 / 36,00 / 38,90 / 44,28 | Kachel oder Zahl hebt sich ab | `loesen1`, `loesen2` | Leise, nicht bei jeder Zahl. |
| 19,20 / 20,35 / 21,00 | Walze 2002, 2003, 2004 | `walze1`, `rast1`, `rast2`, `rast3` | `walze1` ist ein altes Rechenwerk, das langsamer wird. Je Jahreszahl ein Stück davon und zum Stehenbleiben ein `rast`. |
| 22,60 | Kalenderblatt fällt auf die Karte | `kalender1`, `kalender2` | Abreißen, dann Auffallen. |
| 25,70 | Roter Stempel UNGÜLTIG | `stempel1`, `stempel2`, `wucht3` | `stempel1` mit `wucht3` auf demselben Schlag, das macht ihn schwer. |
| 30,90 | Brille klappt auf und setzt sich auf | `buegel1`, `buegel2`, `brille1`, `brille2` | Bügel beim Heranfahren, `brille1` beim Aufsetzen. |
| 30,90 / 32,56 | Unscharf, dann scharf | `fokus1`, `fokus2` | Kameramotor, `fokus1` auf „fahren“. |
| 34,20 | Brille hebt ab, 25 Euro | `buegel3`, `muenzen1`, `muenzen2` | `muenzen2` auf die Zahl, `muenzen1` ist heller und fällt länger. |
| 35,90 bis 37,03 | Schaltkulisse, der Knauf rastet auf D ein | `gasse1`, `hebel1`, `hebel2`, `hebel3` | `gasse1` für die Handschaltung, `hebel2` ist ein echter Automatikhebel (zweiter Schlag auf 37,03). |
| 41,35 / 42,23 | Bus fährt ins Bild und leer vorbei | `bus1`, `bus2`, `bus3` | `bus3` für die Vorbeifahrt, `bus2` ist das Anfahren. Lauteste Stelle auf die größte Nähe legen. |
| 41,90 | Türen und Druckluft | `tuer1`, `luft1` | Nur eines von beiden. |
| 42,23 | Anzeige springt auf LEERFAHRT | `anzeige1` | Klappanzeige, zwölf Klicks in 0,8 s. |
| 46,66 bis 47,30 | Schwarzer Balken über die 174 | `balken7`, `anschlag3` | Derselbe Klang wie im Einstieg, langsamer. |
| 48,70 | Kommentarfeld springt auf | `kommentar1`, `kommentar2` | Einzelne Wasserblase beziehungsweise Plopp mit dem Mund, keiner App nachempfunden. |
| 48,90 bis 50,20 | „174 = “ wird getippt | `tippen1` | Finger auf einem Tablet, zehn Anschläge. Nach der Zahl der Zeichen schneiden. |
| 2,70 / 50,35 | Ansicht fährt auf, Schluss läuft in den Anfang | `zug1`, `zug2` | Luftzug von Stoff, leise. `zug1` darf über die Naht laufen. |

### Dateien

„Schlag“ ist die lauteste Stelle nach dem Dateianfang. Diese Stelle gehört auf das Bild, der Dateianfang liegt also um so viel früher. „Ausschnitt“ nennt die Sekunden in der Aufnahme.

| Datei | Länge | Schlag | Ausschnitt | Aufnahme (Epidemic Sound) | ID | Herkunft |
|---|---|---|---|---|---|---|
| `balken1` | 0,31 s | 0,215 s | 0,03 bis 0,34 | Sticky Tape, Rip 05 | 3c2b8286-0e30-4656-9bec-27b08d5f2a09 | neu geladen |
| `balken2` | 0,43 s | 0,140 s | 0,05 bis 0,48 | Sticky Tape, Rip 02 | 87cda736-55bf-45ce-990d-c9f6b5858f21 | neu geladen |
| `balken3` | 0,36 s | 0,270 s | 0,00 bis 0,36 | Parcel Tape, Rip 03 | 91777211-3ac9-47ee-b19e-7403a82a5c3f | neu geladen |
| `balken4` | 0,26 s | 0,065 s | 0,79 bis 1,05 | Objects, Tape, Parcel Tape, Rip | 1d45893a-3028-45c1-9921-0a419bd9fbb4 | neu geladen |
| `balken5` | 0,35 s | 0,125 s | 0,03 bis 0,38 | Objects, Writing, Marker Pen, Scribble On Cardboard Sheet, Short | e55a339f-f8dd-4143-b7c5-110aeb7a4cf7 | neu geladen |
| `balken6` | 0,30 s | 0,010 s | 0,00 bis 0,30 | Marker Pen, Scribble On Empty Cardboard Box 02 | 27ab1ab9-f045-4344-b06e-a0515914aa4a | neu geladen |
| `balken7` | 0,42 s | 0,035 s | 1,92 bis 2,34 | Objects, Writing, Marker Pen, Long Strokes On Cardboard Sheet | c47f0472-23ae-46b4-be16-06571a0136e2 | vorhanden: `ohnesteuern/sfx/filzstift1` |
| `balken8` | 0,34 s | 0,025 s | 0,02 bis 0,36 | Marker Pen, Draw Line On Cardboard Sheet 03 | 6795270a-9313-4856-8aef-da788ce2780b | vorhanden: `resturlaub/sfx/marker3` |
| `anschlag1` | 0,16 s | 0,020 s | 0,04 bis 0,20 | Objects, Household, Magnet, Stick On Refrigerator Door 02 | 9cfff36c-b1e2-4fe8-b160-5b452037b39d | neu geladen |
| `anschlag2` | 0,26 s | 0,055 s | 0,08 bis 0,34 | Objects, Household, Magnet, Stick On Refrigerator Door 04 | 775f26c8-2be6-4114-beac-fab2d47c8d7b | neu geladen |
| `anschlag3` | 0,50 s | 0,040 s | 0,10 bis 0,60 | Objects, Household, Magnet, Magnetic Picture, Stick To Fridge Door | 422b3267-c2d1-4204-8b0e-d85f5ceadb2e | neu geladen |
| `abriss1` | 0,35 s | 0,130 s | 0,77 bis 1,12 | Pull, Stretch, Release 02 | 6f753bc5-dc12-4572-a881-6eeee68acd27 | neu geladen |
| `abriss2` | 0,35 s | 0,105 s | 0,39 bis 0,74 | Objects, Tape, Duct Tape, Peel From Metal | b5d6fd60-e087-4059-821f-7f9780aca31b | neu geladen |
| `wucht1` | 1,00 s | 0,010 s | 1,35 bis 2,35 | Wood, Impact, Hit, Table, Hard | 9ba60a8b-d49c-46e2-931a-539872e870aa | neu geladen |
| `wucht2` | 0,98 s | 0,055 s | 0,32 bis 1,30 | Objects, Book, Slam On Table, Pages Flap, Paperback, Heavy, Hard | f587a71a-296b-4f12-b0ef-b7708f2112a2 | neu geladen |
| `wucht3` | 0,96 s | 0,015 s | 0,08 bis 1,04 | Objects, Furniture, Impact, Wood Table, Desk, Hit, Items On Top Rattle 02 | d0ce3794-1abb-4eb3-b061-e495d8782b21 | neu geladen |
| `tief1` | 1,83 s | 0,030 s | 0,07 bis 1,90 | Designed, Boom, Big, Deep Impact, Sub 01 | 93651508-d567-4cbc-b9e1-6a68550965ba | vorhanden: `neuwahl/sfx/tief3` |
| `karte1` | 0,31 s | 0,032 s | 0,04 bis 0,35 | Games, Misc, Playing Card, Flick With Finger | 5b12ff9d-1298-4581-82f8-3045dac7e0b6 | neu geladen |
| `karte2` | 0,34 s | 0,030 s | 0,16 bis 0,50 | Games, Misc, Playing Card, Flick x3 | 4ba9cd29-955d-4e2b-8f75-082d09aa20b8 | neu geladen |
| `karte3` | 0,34 s | 0,028 s | 0,92 bis 1,26 | Games, Misc, Playing Card, Flick x3 | 4ba9cd29-955d-4e2b-8f75-082d09aa20b8 | neu geladen |
| `karte4` | 0,30 s | 0,038 s | 0,10 bis 0,40 | Playing Card, Single, Place Down On Table 04 | df71d4c4-a0a3-4237-a591-79ec392ad1af | neu geladen |
| `karte5` | 0,34 s | 0,027 s | 0,00 bis 0,34 | Playing Card, Turn Over On Table 03 | 75851aab-5f8b-457d-88fe-86d65ad62676 | neu geladen |
| `ablage1` | 0,34 s | 0,020 s | 0,01 bis 0,35 | Objects, Misc, Credit Card, Drop On Table | fe4f062e-463b-40cc-b882-b8379eb61cd8 | neu geladen |
| `ablage2` | 0,52 s | 0,060 s | 0,01 bis 0,53 | Credit Card, Drop On Table 03 | d52640b2-72b2-49fc-a5e5-c08b47003944 | neu geladen |
| `ablage3` | 0,23 s | 0,010 s | 0,01 bis 0,24 | Credit Card, Drop On Table 02 | 200b6784-4a91-4c76-aab2-457f6372b5c6 | neu geladen |
| `trudel1` | 1,09 s | 0,485 s | 0,03 bis 1,12 | Paper, Flutter, Photograph, Wobble 02 | db5167d2-aa46-4cc9-a8c5-741ed372c71c | neu geladen |
| `trudel2` | 1,01 s | 0,320 s | 0,10 bis 1,11 | Paper, Flutter, Sheet, Laminated, Shake, Wobble 01 | 5e68c935-0e3b-4010-97a0-cb16eb4028e7 | neu geladen |
| `klau1` | 0,30 s | 0,055 s | 0,11 bis 0,41 | Paper, Handle, Money, Five Dollar Note, Grab, Snatch | 069e0379-1d4f-46fd-873f-591c691f1533 | neu geladen |
| `klau2` | 0,22 s | 0,035 s | 0,02 bis 0,24 | Swooshes, Swish, Stick, Fast Swipe Through Air 02 | 66d23571-4b85-49e4-a0e0-4966a6d60034 | neu geladen |
| `wenden1` | 0,40 s | 0,135 s | 0,11 bis 0,51 | Paper, Handle, Sheet, Laminated, Turn Over, Flip On Wooden Table | 6d7b63ae-bdf6-43f4-a358-4383064d34bf | neu geladen |
| `wenden2` | 0,71 s | 0,405 s | 0,04 bis 0,75 | Games, Misc, Playing Card, Single, Turn Over On Table, Flip | 8ee5e5a9-ad54-454e-a792-a639196b560f | vorhanden: `urlaub2027/sfx/flip1` |
| `marker1` | 1,11 s | 0,865 s | 7,39 bis 8,50 | Objects, Writing, Text, Highlight Drag, Marker Highlighter | f26907ce-119c-4de5-b8c1-4c8171f800e2 | vorhanden: `resturlaub/sfx/marker1` |
| `marker2` | 1,18 s | 0,200 s | 9,62 bis 10,80 | Objects, Writing, Text, Highlight Drag, Marker Highlighter | f26907ce-119c-4de5-b8c1-4c8171f800e2 | vorhanden: `resturlaub/sfx/marker1` |
| `loesen1` | 0,22 s | 0,020 s | 0,04 bis 0,26 | Blu Tack, Adhesive Putty, Pull, Remove From Surface 02 | 22350008-8360-4f69-87fa-b3889cb6db8d | neu geladen |
| `loesen2` | 0,14 s | 0,045 s | 0,05 bis 0,19 | Blu Tack, Adhesive Putty, Pull, Remove From Surface 03 | 14ae501f-f786-4e54-a982-df25858269e7 | neu geladen |
| `walze1` | 1,51 s | 0,735 s | 5,44 bis 6,95 | Machines, Mechanism, Odhner Arithmometer, Antique Calculator, Cumulative Counter Reset, Mechanism, Clicks, Antique, Wheel, Turning, Gear | f2f43980-4de1-465e-ac86-f220a968cd61 | neu geladen |
| `walze2` | 0,37 s | 0,165 s | 0,01 bis 0,38 | Mechanical, Click, Dial Turn, Plastic | c26e6c25-4d0c-481c-a7ae-4b8320f25e4e | vorhanden: `steuern_popup/sfx/dreh` |
| `rast1` | 0,33 s | 0,015 s | 0,27 bis 0,60 | Mechanical, Click, Metalic Selector, Safe | 0a410370-6326-4052-a0ca-14eea5b515a8 | vorhanden: `neuwahl/sfx/raste2` |
| `rast2` | 0,33 s | 0,015 s | 1,07 bis 1,40 | Mechanical, Click, Metalic Selector, Safe | 0a410370-6326-4052-a0ca-14eea5b515a8 | vorhanden: `neuwahl/sfx/raste2` |
| `rast3` | 0,34 s | 0,020 s | 1,96 bis 2,30 | Mechanical, Click, Metalic Selector, Safe | 0a410370-6326-4052-a0ca-14eea5b515a8 | vorhanden: `neuwahl/sfx/raste2` |
| `kalender1` | 0,71 s | 0,310 s | 0,25 bis 0,96 | Notepad, Small, Binded Page, Tear Out 05 | 5c48bd2e-b2d6-4935-81f9-4c5f8682af9f | vorhanden: `steuern_popup/sfx/kalender1` |
| `kalender2` | 0,94 s | 0,105 s | 0,06 bis 1,00 | Paper, Flutter, Laminated, Large Sheet, Drop 02 | d5fa8ed8-58dc-49fa-ae69-dcab9d0b8333 | neu geladen |
| `stempel1` | 0,55 s | 0,080 s | 0,90 bis 1,45 | Objects, Office, Stamp, Press, Marking Document, Variations | 87fddb71-8128-45ce-bd48-2809b5486f1d | vorhanden: `steuern_popup/sfx/stempel2` |
| `stempel2` | 0,62 s | 0,055 s | 2,08 bis 2,70 | Objects, Office, Stamp, Press, Marking Document, Variations | 87fddb71-8128-45ce-bd48-2809b5486f1d | vorhanden: `steuern_popup/sfx/stempel2` |
| `buegel1` | 0,48 s | 0,110 s | 0,01 bis 0,49 | Sunglasses, Temple Movement 02 | 76b7500a-e581-4e72-8306-5e554911180c | neu geladen |
| `buegel2` | 0,23 s | 0,140 s | 0,04 bis 0,27 | Sunglasses, Temple Movement 03 | a1e356ec-a339-4bc9-8369-0482fa4c4c9f | neu geladen |
| `buegel3` | 0,18 s | 0,020 s | 0,04 bis 0,22 | Sunglasses, Temple Movement 04 | e23dc4dc-8a93-4846-8aa5-172ea1e2a63e | neu geladen |
| `brille1` | 0,50 s | 0,055 s | 0,03 bis 0,53 | Objects, Fashion, Glasses, Reading Glasses, Put Down On Table | 73cbcbd6-6428-4c1c-9ca7-b9e44bf66900 | neu geladen |
| `brille2` | 0,31 s | 0,030 s | 0,09 bis 0,39 | Objects, Fashion, Glasses, Spectacles, Down On Table | 0992b3b2-93a7-40e7-8130-f52948422924 | neu geladen |
| `fokus1` | 0,78 s | 0,285 s | 0,00 bis 0,78 | Communications, Camera, Lens, Auto Focus, Nikon F4 03 | ab83f8a5-02b6-4a57-824a-a69ce1190585 | neu geladen |
| `fokus2` | 0,55 s | 0,065 s | 0,00 bis 0,55 | Communications, Camera, Lens, Auto Focus, Nikon F4 01 | 0a960941-eb3d-42b6-95c1-4c21a1fd1db1 | vorhanden: `resturlaub/sfx/fokus1` |
| `muenzen1` | 1,81 s | 0,260 s | 0,09 bis 1,90 | Objects, Coin, Money, Coins, Handful, Drop Onto Wood | 528e259c-0839-4835-8fc8-f829cbbe1c0b | neu geladen |
| `muenzen2` | 0,82 s | 0,100 s | 0,00 bis 0,82 | Objects, Coin, Money, Coins, Handful, Down On Table | 19be2031-509f-4a6d-bf85-d90faa1f97a3 | neu geladen |
| `gasse1` | 0,80 s | 0,450 s | 0,55 bis 1,35 | Vehicles, Mechanism, Car, Interior, Gear Stick, Shift, Hand Break, Handling | 02769f30-904a-4873-996a-28d69d00c49a | neu geladen |
| `hebel1` | 1,48 s | 0,475 s | 0,03 bis 1,51 | Vehicles, Mechanism, Car, Interior, Gear Shift | 26ca4523-aa7e-4de6-9114-7814d4637e1c | neu geladen |
| `hebel2` | 0,87 s | 0,470 s | 0,28 bis 1,15 | Vehicles, Mechanism, Porsche Macan S, Interior, Automatic Gear Lever | 634ea4d8-ffcb-4985-9948-008d812bf1cf | neu geladen |
| `hebel3` | 0,58 s | 0,045 s | 0,03 bis 0,61 | Vehicles, Mechanism, Car, Automatic Transmission, Lever Release, Button Press 01 | 30b59958-ee45-4aff-afef-cf2b8ab18a35 | neu geladen |
| `bus1` | 8,00 s | 4,090 s | 7,00 bis 15,00 | Vehicles, Generic By, Bus, Pass By, Medium Speed, Asphalt | dea42f3a-2c94-4e14-97d2-e7dde9e178df | neu geladen |
| `bus2` | 8,00 s | 5,365 s | 1,20 bis 9,20 | Vehicles, Bus, Engine, Start, Drive Away, Fade Out | 1d2a910c-11ae-4bb6-b7a1-72519ee4cdc5 | neu geladen |
| `bus3` | 5,84 s | 3,855 s | 0,04 bis 5,88 | Vehicles, Generic By, Bus, Pass By, Fast, Asphalt 01 | b3f38935-f8f1-40cd-946a-d6785f1191e6 | neu geladen |
| `tuer1` | 1,02 s | 0,045 s | 0,13 bis 1,15 | Air, Burst, Bus, Door, Open, Close, Compressor Air | b354e2c2-6dbd-4585-8372-f1c155534a91 | neu geladen |
| `luft1` | 1,56 s | 0,020 s | 0,04 bis 1,60 | Air, Burst, Bus, Air Brake, Compressor, No Engine | fdc50c55-dd99-40c2-ba8d-5c496c61c265 | vorhanden: `zeichen/sfx/luft1` |
| `anzeige1` | 0,80 s | 0,500 s | 0,00 bis 0,80 | Mechanical, Relay, Plastic Clicking Mechanism, Flip Dot Display, Counting Board Flipping, Designed, Loop 01 | 2f2f5420-d526-4409-8492-5fb259bb6c24 | neu geladen |
| `tippen1` | 2,52 s | 0,555 s | 0,88 bis 3,40 | Communications, Cellphone, Smartphone, Tablet, iPad, Typing, Touch Screen, Tap, Close Perspective | 3a010c6a-a9c8-45af-a8e6-6491d59e808d | neu geladen |
| `kommentar1` | 0,41 s | 0,005 s | 0,05 bis 0,46 | Water, Bubbles, Bubble, Single Pop 02 | b359f164-2fc5-4d46-9442-6b155977b8ac | neu geladen |
| `kommentar2` | 0,40 s | 0,005 s | 0,00 bis 0,40 | Cartoon, Pop, Mouth, Finger | e46407b9-b805-4673-ae8f-f6b01c00ac04 | neu geladen |
| `zug1` | 0,74 s | 0,055 s | 0,11 bis 0,85 | Fight, Cloth, Arm Whoosh, Slower | d13a370d-1f9f-48d2-bea1-cda59ad5f166 | neu geladen |
| `zug2` | 0,82 s | 0,120 s | 0,08 bis 0,90 | Swooshes, Whoosh, Airy, Cloth, Movement 02 | e8991406-c5c6-4c43-8e79-db1dc451a94b | neu geladen |

### Geprüft

- Jede Datei beginnt höchstens 3 ms vor ihrem ersten Laut und endet ausgeblendet. Keine übersteuert.
- Kein Piepsen: Kein schmaler Ton über 700 Hz steht länger als 53 ms. Die Registrierkasse (6caad476-d3e4-44ad-afa1-1e9187c46bd0) ist deshalb ausgeschieden, ihre Glocke steht rund 0,6 s lang bei 1477 Hz. Für die 25 Euro gibt es nur Münzen.
- Alle Dateien bleiben in Mono erhalten (höchstens 2 dB Verlust).
- Laut Titel bearbeitet und keine reinen Aufnahmen sind nur `tief1` („Designed, Boom“) und `anzeige1` („Designed, Loop“). `kommentar2` stammt aus der Reihe „Cartoon“. Mit KI erzeugt ist nach den Angaben von Epidemic keine Datei gekennzeichnet; das ist nicht unabhängig geprüft.

# Geräusche „Die Zahlen auf deinem Führerschein“

Vorschau-Clip (02.01.2027), Mischung mit `aendert2027/vorschau/vorschau_ton.py 2 <ausgabe>`.

| Datei | Quelle | Einsatz |
|---|---|---|
| `fuehrerschein/sfx/verkehr.wav` | Soundza „Almaty Bus Stop Ambience“ (cmvdz8n5jclftff53pkhvzb0w) | Verkehr auf der Karte |
| `aendert2027/sfx/tor.wav`, `wirecard/sfx/boom.wav` | Soundza „Heavy Gate Slam with Courtyard Echo“, vorhanden | Aufschlag der roten 5 |
| `kennzeichen/sfx/horn.48k.wav`, `wood.48k.wav`, `rueckblick2026/sfx/weichzug.wav` | vorhanden | Hupe, hüpfende Ziffern, Kamerafahrt |
| `wirecard/sfx/epidemic/music_displaced.48k.wav` | Epidemic „Displaced“ | Musik |
