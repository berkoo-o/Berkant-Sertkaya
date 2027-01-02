# Geräusche „Dein Führerschein verpetzt dich“

## Film (2D-Motion)

Stand 02.01.2027. Der ganze Film ist gemischt: `mix_fuehrerschein_music.flac` (mit Musik) und `mix_fuehrerschein_nomusic.flac` (nur Stimme und Geräusche). **Der Ton ist nur gemessen und vom Hörmodell beurteilt, angehört hat ihn niemand.** Der Nutzer sollte die Vorschau mit Ton hören, bevor gerendert wird.

### Neu mischen

Nach jeder Änderung an einer Szene (`src/s1_hook.js` bis `src/s6_offen.js`) beide Befehle nacheinander aus dem Projektordner starten. Der erste holt die Ereignisse aus dem Film (Server auf Port 8780 muss laufen), der zweite legt die Geräusche auf die neuen Zeiten und schreibt beide Fassungen. Von Hand ist nichts nachzutragen.

```
node fuehrerschein/ereignisse.mjs
"$LOCALAPPDATA/Programs/Python/Python313/python.exe" -X utf8 fuehrerschein/audio_fuehrerschein.py -v
```

Mit `-v` druckt das Skript alle Prüfwerte und schreibt den Ablaufplan nach `mix_plan.tsv` (Zeit, Bild, Dateien, Pegel). Steht am Ende „OHNE TON“ oder „ÜBER EIN STICHWORT ZUGEORDNET“, kennt es einen neuen Ereignisnamen noch nicht; dann gehört ein Rezept `@zu('name')` dazu. Erprobt mit Zeiten, die um bis zu 0,12 s verschoben und in der Dauer um bis zu ein Viertel verändert waren, dazu mit einem unbekannten und einem fehlenden Ereignis.

### Messwerte der Mischung

| Größe | Wert |
|---|---|
| Lautheit und Spitze (beide Fassungen) | −14,0 LUFS, −1,7 dBTP |
| Länge | 2.513.280 Samples, 52,36 s |
| Musik unter der Stimme im Sprachband | 20 dB in jedem Abschnitt, in der Atempause (44,15 bis 46,15 s) noch einmal rund 10 dB leiser |
| Geräusche unter der Stimme | im Mittel 13 dB, im Einstieg 8 dB, unter „Die verrate ich dir nicht“ 7 dB |
| Knappste Wörter (Stimme über allem anderen) | „ungültig“ 4 dB, „Bus“ und „dich“ 5 dB, „verrate“, „fünfte“ und „verpetzt“ 6 dB |
| Sitz der Schläge | auf dem Bild genau, gegen die Bewegung im gerenderten Film verglichen |
| Naht | kein Sprung, kein Knacken |

Kräftig sind der Aufprall der 5 (1,19 s), der Stempel (25,69 s) und der Balken über der Antwort auf die 174 (46,72 s). Ohne Ton bleiben mit Absicht das Glanzlicht (`lichtzug`) und die Folgen-Blase. Die Motoren des Busses liegen auf einer eigenen Spur, die der Stimme langsam ausweicht, damit sie nicht im Takt der Wörter pumpen.

**Urteil des Hörmodells in der fertigen Mischung** (ab 2 passt deutlich, 1 bis 2 plausibel): Aufprall 3,9, Balken über der 174 4,8, Kalenderblatt reißt ab 4,5, Brille zischt weg 4,1, Kommentarfeld 3,9, Buchstaben als Schreibmaschine 3,9, Stempel 2,7, Bus an der Haltestelle 2,4, Brille aufgesetzt 2,3 („kleiner Gegenstand aus Plastik“, als Brille nur 0,9). Schwach bleiben sehr kurze Klänge: das Kreuz mit dem Stift (1,5), das Abnehmen der Brille (1,0) und die schnellen Balken bei 44,3 s (1,0). Diese drei zuerst anhören.

Die 67 Dateien der ersten Auswahl liegen als `fuehrerschein/sfx/fs_<name>.48k.wav` (48 kHz, stereo, Spitze bei −3 dBFS), die ungeschnittenen Aufnahmen in `fuehrerschein/sfx/roh/`. Beides kommt nicht ins Repository. Nachladen: `node kit/epidemic.mjs get <id> fuehrerschein/sfx/roh`.

**Weniger ist mehr:** Jedes Geräusch braucht eine sichtbare Bewegung, und die Folgen-Blase (24,3 bis 27,0) bleibt ohne Ton. Kräftig sind nur der Einstieg, der Stempel und der Balken über der 174.

### Zuordnung in der Mischung

Die Zeiten gelten für den Stand vom 02.01.2027 und verschieben sich mit dem Film. Maßgeblich ist immer `mix_plan.tsv`.

| Zeit | Action | Dateien |
|---|---|---|
| 0,04 bis 0,88; 52,12 bis 52,31 | Schwarze Balken schießen über die Zeilen | `balken1` bis `balken5`, `balken7`, `balken8`, `faust3`, `anschlag1`, `anschlag2`, `magnet1`; die schweren dazu `wucht2`, `karton1`, `wisch1` |
| 1,00 | Die 5 reißt sich los | `abriss1`, `abriss2`, `etikett1`, `swisch1` |
| 1,19 | Die 5 knallt dem Zuschauer entgegen | `wucht1`, `wucht2`, `wucht3`, `faust3`, `tief1` |
| 1,66 | Die 5 pocht | `dumpf1`, `faust3`, `zupf2` |
| 2,00 / 15,90 / 27,97 / 40,82 | Die Ansicht fährt in die Karte hinein | `swisch1`, `zug2`, im Einstieg dazu `tiefluft2` |
| 3,50 / 18,34 / 29,30 / 43,60 | Die Ansicht geht auf | `swisch1`, `zug1`, `zug2` |
| 2,30 | Der Balken über der Nummer zieht sich auf | `klebe2`, `balken3` |
| 2,72 / 22,52 | Eine Zahl sitzt wieder in ihrer Lücke | `puzzle`, `anschlag3`, `faust3`, `zupf2` |
| 3,31 / 18,28 / 29,08 / 36,18 / 39,20 | Die gelbe Zahl hebt sich ab | `loesen1`, `loesen2`, `etikett1`, `sticker1`, `zug1`, `zug2` |
| 2,86 / 6,56 | Die Ziffer leuchtet | `dumpf1`, `zug1`, `zug2` |
| 4,22 bis 5,20 | Karten 1 bis 4 schnellen hervor | `karte1` bis `karte4`, `wisch1`, `faust3` |
| 4,41 bis 5,39 | Die gelben Reiter klappen auf | `ablage1`, sehr leise |
| 5,80 bis 6,31 | Die Reiter 1 bis 4 zählen mit | `kloetze1`, `zupf2`, leise |
| 7,52 / 7,82 | Die 5 holt Schwung und setzt sich auf die Treppe | `wisch1`, `zug2` / `anschlag3`, `ablage2`, `faust3`, `karton1`, `tief1` |
| 8,95 | „Verloren“: Karte trudelt weg | `trudel1`, `schub1`, `swisch1` |
| 9,64 | „Geklaut“: Karte wird weggerissen | `klau1`, `klau2`, `wisch1`, `swisch1`, `schub1` |
| 10,38 / 27,28 / 48,34 / 50,70 | Karte dreht sich um | `swisch1`, `wisch1`, `karte5` |
| 11,14 / 15,60 / 28,03 / 36,25 / 39,06 / 51,50 | Karte liegt auf | `ablage1` bis `ablage3`, `karte4`, `faust3`; nach den großen Drehungen dazu `anschlag3`, `wucht1` |
| 11,63 bis 12,45 | Fünf Kacheln rücken zur Zählreihe | `kloetze1`, `zupf2`, von Kachel zu Kachel etwas höher |
| 13,66 bis 14,50 | Die Kacheln klappen zu Fragezeichen um | `karte2`, `karte3`, `karte5`, `wisch1` |
| 14,99 / 26,86 / 35,83 / 38,67 / 50,38 | Die nächste Karte schiebt sich herein | `schub1`, `swisch1` |
| 16,78 / 17,69 / 23,19 / 28,64 / 39,02 / 51,56 | Textmarker | `marker1`, `marker2`, `balken8`, so lang wie der Strich |
| 19,02 bis 21,23 | 2002, 2003, 2004 rollen weiter und rasten ein | `walze1` / `rast1` bis `rast3`, `puzzle`, `zupf2`, `faust3` |
| 22,02 | Die Jahreszahlen schieben sich zusammen | `karteschub1`, `zug2` |
| 22,80 / 24,84 | Kalenderblatt landet und wird abgerissen | `kalender2`, `brief1`, `karton1`, `faust3`, `swisch1` / `riss1`, `kalender1`, `swisch1` |
| 25,69 / 25,86 | Stempel UNGÜLTIG knallt auf und hebt ab | `stempel1`, `wucht1`, `wucht3`, `faust3`, `tief1`, `swisch1` / `stempel1`, `loesen1`, `zug1` |
| 30,84 / 32,54 / 33,26 | Unscharf, scharf, wieder unscharf | `fokus2` / `fokus1`, `kamera1`, `zug1` / `fokus2` |
| 31,08 / 31,70 | Brille kommt und sitzt | `brille3`, `buegel1`, `zug2` / `brille3`, `brille1` |
| 33,21 / 33,57 | Brille hebt ab und zischt weg | `brille4`, `buegel3` / `swisch1`, `wisch1` |
| 34,15 / 34,83 | Der Zettel über 25 Euro klatscht auf, ein Kreuz | `wucht2`, `kalender2`, `brief1`, `faust3`, `wisch1` / `kreuz1` |
| 36,79 | Die Schaltkulisse schlägt auf | `wucht3`, `faust3`, `anschlag3`, `hebel3`, `swisch1` |
| 37,04 / 37,62 / 37,92 | Gassen, Wählhebel, Raste auf D | `gasse1`, `platteschub2`, `hebel1` / `hebel2` / `hebel2`, `hebel3`, `faust3` |
| 41,02 | Der Bus kommt und bremst | `busnah1`, läuft beim Bremsen langsamer, dazu `swisch1` |
| 41,35 | Die 171 fällt in die Anzeige | `puzzle`, `anschlag3`, `faust3`, `swisch1` |
| 41,90 / 42,20 | Druckluft, LEERFAHRT | `luft2` / `anzeige1`, `walze2` |
| 42,80 | Der leere Bus gibt Gas und fährt vorbei | `busgas1`, `busnah1` |
| 44,34 bis 44,80 | Balken über die Rückseite, die 174 reißt sich los | wie im Einstieg, rund 7 dB leiser |
| 44,97 / 45,27 | Der Raum zieht sich zusammen, die 174 steht groß da | `tiefluft2`, `swisch1` / `tief1`, `wucht1`, `karton1`, `faust3` |
| 45,90 / 46,33 bis 46,63 | Die Antwortzeile fährt heraus, vier Buchstaben | `lade3`, `zug1` / `schreib1` |
| 46,72 | Der schwarze Balken knallt über die Antwort | `wucht1`, `wucht2`, `faust3`, `karton1`, `anschlag2`, `anschlag3`, `tief1`, `wisch1`, `balken7` |
| 47,35 | Die Zeile schüttelt den Kopf | `zug1`, `zug2`, `ablage1` |
| 48,70 / 49,01 bis 49,51 / 49,60 | Kommentarfeld, sechs Zeichen, Senden | `kommentar2`, `kommentar1`, `zug1` / `tippen1` / `hebel3`, `faust3` |

### Zusätzliche Aufnahmen der Mischung

Alle von Epidemic Sound. Die neu geladenen liegen als `sfx/roh/mix/<name>.48k.wav`; dieselben Nummern stehen in `audio_fuehrerschein.py` unter `NR`. Ob eine Aufnahme mit KI entstanden ist, gibt Epidemic in der Suche nicht an; den Titeln nach sind es echte Aufnahmen. `magnet1` ist dieselbe Aufnahme wie `anschlag1`.

| Datei | Aufnahme | ID | Herkunft |
|---|---|---|---|
| `puzzle` | Toys, Puzzle, Toddlers, Wooden Piece, Place Onto Board | f3daaf58-b521-43fb-82c0-75bf0da9565f | neu geladen |
| `sticker1` | Sticker, Security, Rip Fast From Cardboard Box | 5760653e-e043-4d8f-b840-9ad73379a1c3 | neu geladen |
| `etikett1` | Tape, Label, Peel Quickly, Hard, From Surface | 4c829109-caed-4ba8-9e0e-b55d9b71b87b | neu geladen |
| `faust3` | Wood Floor, Fist Hit, Thud 03 | 97809131-7892-415d-be3f-cb5d98cc9d08 | neu geladen |
| `schub1` | Playing Card, Single, Slide, Pass On Table | 4a018eba-b422-4bc8-891d-5a32b290e17c | neu geladen |
| `busnah1` | Vehicles, Bus, Exterior, Copenhagen City Bus, Door, Open, Close, Drive Away, Beep | 82bc1d72-46cd-48d1-a990-250b93cc5030 | neu geladen, nur ab 10,3 s, davor piept die Tür |
| `busgas1` | Vehicles, Bus, Arrive, Pass, By, Brake, Screech, Creak, Medium Distance | a19b863a-e09e-4f35-b099-15a60cc056c4 | neu geladen, nur ab 29,1 s, davor quietscht die Bremse |
| `luft2` | Air, Burst, Bus, Air Burst, Exterior, Slapback | cf788a9b-9f7e-40f2-8cc9-227f9008b149 | neu geladen |
| `brille3` | Objects, Fashion, Glasses, Put On Table | d068b66c-1f4e-413d-8728-c9dc67edb65a | neu geladen |
| `brille4` | Glasses, Put On Table 02 | 2822e25c-149e-4524-b05f-2cb750387c45 | neu geladen |
| `lade3` | Office Supplies, Paper Drawer Tray, Plastic, Slide Open 01 | a3fd6b82-2df7-464a-bea1-a8481ce6b84d | neu geladen |
| `riss1` | Paper, Rip, Paper Sheets, Single 01 | 336e466e-c4b2-492c-b77f-2b50776db71f | neu geladen |
| `schreib1` | Communications, Typewriter, Olympia, Single Key | e2448814-bcdd-4c95-a2ee-776cbd2e18b4 | neu geladen |
| `kreuz1` | Objects, Writing, Pen On Paper, Letter X | 8092a233-8b9e-47ed-829c-b06f39ff0aca | neu geladen |
| `magnet1` | Objects, Household, Magnet, Stick On Refrigerator Door 02 | 9cfff36c-b1e2-4fe8-b160-5b452037b39d | vorhanden: `resturlaub/sfx/magnet1` |
| `brief1` | siehe `neuwahl/SOUNDS.md` | cda39aae-673d-4bae-a99c-d47d84d646fe | vorhanden: `neuwahl/sfx/brief1` |
| `zupf2` | siehe `neuwahl/SOUNDS.md` | 3286266d-0c20-443a-a04a-915f05af30b2 | vorhanden: `neuwahl/sfx/zupf2` |
| `dumpf1` | siehe `maenner45/SOUNDS.md` | 592c2c17-b7b9-4352-9a26-e3cc3e89e9e7 | vorhanden: `maenner45/sfx/dumpf1` |
| `kamera1` | siehe `resturlaub/SOUNDS.md` | a34c1033-3997-4d96-a5db-e3c36e4f8c3c | vorhanden: `resturlaub/sfx/kamera1` |
| `karteschub1` | siehe `resturlaub/SOUNDS.md` | 604c921e-5e19-429e-88a7-6319719f8423 | vorhanden: `resturlaub/sfx/karteschub1` |
| `klebe2` | siehe `resturlaub/SOUNDS.md` | 38dd5a21-3b1f-4214-9329-30929084331c | vorhanden: `resturlaub/sfx/klebe2` |
| `kloetze1` | siehe `resturlaub/SOUNDS.md` | 48629ad9-2a10-49a0-ac52-cdf724b4a8b6 | vorhanden: `resturlaub/sfx/kloetze1` |
| `karton1` | siehe `steuern_popup/SOUNDS.md` | d68ab8e5-502c-4871-a7c5-f01bcc554e2d | vorhanden: `steuern_popup/sfx/karton1` |
| `platteschub2` | Stone, Slab, Scrape 07 | 297b7435-938f-4dee-a9ee-5f39cf00d7df | vorhanden: `nato/sfx/platteschub2` |
| `tiefluft2` | Swooshes, Whoosh, Deep, Movement Slow, Low | 6343510c-8ce2-404b-b499-31785f8e9b21 | vorhanden: `nato/sfx/tiefluft2` |
| `swisch1` | siehe `urlaub2027/SOUNDS.md` | 0b66a972-0aa7-4886-a1ae-f06cf284d626 | vorhanden: `urlaub2027/sfx/swisch1` |
| `wisch1` | siehe `urlaub2027/SOUNDS.md` | 3f1dd139-e30d-4d23-b7af-446f763a33f4 | vorhanden: `urlaub2027/sfx/wisch1` |

### Dateien der ersten Auswahl

Nicht gebraucht wurden am Ende `balken6`, `brille2`, `buegel2`, `bus1`, `bus2`, `bus3`, `luft1`, `muenzen1`, `muenzen2`, `stempel2`, `trudel2`, `tuer1`, `wenden1` und `wenden2`.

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
