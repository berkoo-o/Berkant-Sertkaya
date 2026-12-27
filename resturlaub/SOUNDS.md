# Geräusche „Silvester will dir deinen Resturlaub klauen“ (Kalender-App)

Stand: 27.12.2026. Mischung mit `python resturlaub/audio_resturlaub.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund 40 Sekunden Rechenzeit). Ausgabe `mix_resturlaub_music.flac` (mit Musik) und `mix_resturlaub_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 2.304.000 Samples (48,00 s), −14 LUFS, echter Spitzenpegel höchstens −1,5 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife: Musik, Nachhall und das Ziehen der Zeile laufen über die Naht weiter.

**Zeiten:** Das Skript liest beim Start `ereignisse.json`. Nur die einzelnen Markerstriche und das Öffnen der Mustermail kommen aus `src/zeit.js`. Nach einer Änderung am Film zuerst `node resturlaub/ereignisse.mjs`, dann dieses Skript neu starten. Fehlt ein Ereignis oder kommt ein neues dazu, meldet das Skript es.

**Stimme:** Tom Magic (ElevenLabs), `voice/stimme.flac` ab t = 0 unverändert, nur Pegel und Mischkette.

**Musik:** „It's Voodoo“ (Ash Niño, Epidemic Sound, 105 BPM, ID b5ca6b0f-de9f-3b48-a73d-a2cf05b610b7, Datei `sfx/ES_It's Voodoo - Ash Nino.wav`, laden mit `node kit/epidemic.mjs music <ID> resturlaub/sfx`). Begründung, Taktfolge und Ausweichstücke stehen in `musik.md`.

**Weniger ist mehr:** Jedes Geräusch gehört zu einer sichtbaren Bewegung. Zwischen den Schlüsselstellen ist es still, und die Folgen-Blase hat bewusst keinen Ton. Im Sprachband (500 bis 4000 Hz) weichen die Geräusche Wort für Wort aus und kommen in jeder Pause zurück. Aufnahmen mit Piepsern sind aussortiert (Canon EOS 5D mit Fokuston, `linse1` mit Pfeifton). Aus dem Mausrad und dem Isolierband nimmt das Skript pfeifende Linien heraus (`eben`).

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Ein gestalteter Klang der Bibliothek ist nur `tief2`, der Rest ist nach den Titeln der Bibliothek aufgenommen. Den kurzen Raum darum rechnet das Skript selbst. Die Dateien liegen nur lokal (`<ordner>/sfx/<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann in 48 kHz als `<name>.48k.wav` ablegen.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `klebe3` | Objects, Tape, Electrical Tape Strip, Long Pull, Stretch, Creak | 14f27834-4ba9-49cb-ac1f-e8b0caf00904 | `resturlaub` | Einstieg: Die Zeile wird gezogen, immer dichter und höher |
| `klebe2` | Objects, Tape, Sticky Tape, Rip From Roll, Long Strip | 38dd5a21-3b1f-4214-9329-30929084331c | `resturlaub` | Fülle unter dem Ziehen |
| `lade1` | Drawers, Wood, File Cabinet, Slide Open | d334917b-daa1-47de-aa8b-581d10eaa8ac | `resturlaub` | leiser Körper unter dem Ziehen |
| `gurt1` | Vehicles, Mechanism, Car, Seat Belt, Click Into Lock | 983026da-f5de-4ff9-98e2-8f968a9662c4 | `resturlaub` | „klauen“: Einrasten |
| `falle1` | Doors, Hardware, Lock, Latch, Click | 96f1a283-0047-4997-b7eb-37f101695509 | `resturlaub` | „klauen“: Einrasten |
| `gummi1` | Rubber, Friction, Pull, Stretch, Release | 0599592e-f821-455e-b59a-dbd8662c69f9 | `resturlaub` | „klauen“ und der zweite Versuch bei 2,80 s: Zurückschnellen |
| `domino1` | Games, Misc, Dominoes, Domino Piece, Plastic, Play On Felt 03 | b95c5f09-d169-4307-9326-2edbff27f3b8 | `resturlaub` | Die Kacheln federn nach |
| `schiebe1` | Doors, Sliding, Wood, Slide, Thin | 77f3adf0-31c7-4def-9684-eecd0a958015 | `resturlaub` | Die Zeile gleitet zurück |
| `kuvert1` | Paper, Friction, Envelope, Slide | a5da9fbb-5b96-4968-8ac5-f7c76c9dfc0a | `resturlaub` | Zurückgleiten, Mail schrumpft |
| `dose1` | Objects, Container, Jewellery Box, Small, Lid Close 02 | c3c8c712-4e42-448d-af3e-b210443d542b | `resturlaub` | Zeile und Karte legen sich hin |
| `dose2` | Objects, Container, Jewellery Box, Small, Lid Close 01 | a492fbb4-c129-442e-acaa-688d807e8f99 | `resturlaub` | Liste und Datumsrad halten |
| `seite2` | Objects, Book, Diary, Small, Page Turn | bc53ff40-85ca-4a1e-82f1-0bca0a91e6bf | `resturlaub` | Die Mustermail klappt auf |
| `marker1` | Objects, Writing, Text, Highlight Drag, Marker Highlighter | f26907ce-119c-4de5-b8c1-4c8171f800e2 | `resturlaub` | sechs Markerstriche |
| `marker3` | Marker Pen, Draw Line On Cardboard Sheet 03 | 6795270a-9313-4856-8aef-da788ce2780b | `resturlaub` | roter Markerstrich |
| `rad1` | Computers, Keyboard & Mouse, Mouse, Logitech MX Master, Scroll Wheel, Open Long 02 | a11f0c92-823d-491c-8820-bcf9373237a7 | `resturlaub` | Rollen der Mailliste |
| `karteschub1` | Objects, Misc, Credit Card, Slide On Table | 604c921e-5e19-429e-88a7-6319719f8423 | `resturlaub` | Der Namenschip gleitet |
| `magnet2` | Objects, Household, Magnet, Stick On Refrigerator Door 04 | 775f26c8-2be6-4114-beac-fab2d47c8d7b | `resturlaub` | Der Namenschip rastet ein |
| `seite1` | Magazine, Page Turn 03 | 6006c21e-9aef-44c9-bd5a-4370894fd713 | `resturlaub` | Das Urlaubskonto geht auf |
| `kloetze1` | Wood, Movement, Wooden Blocks, Small, Slide Together 03 | 48629ad9-2a10-49a0-ac52-cdf724b4a8b6 | `resturlaub` | Die Extratage liegen an |
| `blende1` | Communications, Camera, Lens, Aperture, Settings, Rotate | 3482457a-f468-4b65-ba6a-9d514c4a3fe0 | `resturlaub` | Der Kamerarahmen zieht sich zu |
| `kamera1` | Communications, Camera, Nikon D7200, Digital Camera, Shutter, Without Flash | a34c1033-3997-4d96-a5db-e3c36e4f8c3c | `resturlaub` | Auslöser |
| `kamera3` | Communications, Camera, KMZ Zenit 12XP Camera, Shutter 01 | 075b129e-49ec-4155-b840-1f167fefa6c8 | `resturlaub` | mechanischer Körper unter dem Auslöser |
| `uhrwerk1` | Clocks, Mechanics, Old Wooden Clock, Wall Hanging, Inside Mechanism, Clicks, Ticks 11 | b6e42650-96a9-431c-887c-bc7ec27c1789 | `nato` | Die Sekundenuhr springt auf 58 und 59 |
| `raste1` | Mechanical, Click, Click, Metal, Tiny, High | d06f47c7-7d7c-42cf-9336-0ba36b14a076 | `neuwahl` | feiner Klick beim Einrasten und Halten |
| `zupf2` | Stretched, Tight, Long, Pull, Release, Twang 02 | 3286266d-0c20-443a-a04a-915f05af30b2 | `neuwahl` | kurzer tiefer Körper der Schläge |
| `tief2` | Designed, Boom, Big, Deep Impact, Sub 02 | 1bf0eb02-aba3-413c-8442-3b6e306db0cb | `neuwahl` | Tiefe unter „klauen“ und dem Chip |
| `karten1` | Games, Misc, Playing Cards, Card Deck, Cards Shuffling, Riffeling On Cardboard | 7ba11c28-0aeb-49cf-ba7f-856a3eae3733 | `neuwahl` | Zehn Extratage schieben sich heraus |
| `blatt4` | Sheet, Laminated, Slide On Wooden Table 03 | 4c2863f5-d2a8-4a41-9c57-4bbfcc06759a | `neuwahl` | Zehn Extratage schieben sich heraus |
| `blatt6` | Paper, Friction, Sheet, Large, Laminated, Movement, Slide 02 | e3c6ec99-e59c-4c02-9882-e250c5f333ea | `neuwahl` | Der Urlaubs-Check fährt herein |
| `platte2` | Rocks, Impact, Concrete Slab, Drop On Rubble Pile 02 | b63266f0-3a34-42ff-ad47-6433722e18f5 | `ohnesteuern` | leiser Körper der Schläge |
| `taste1` | Mechanical, Click, Button, Press, Analog, Plastic | ac43ef87-82ec-4f19-a6b9-fb8eacae70f3 | `zeichen` | „0 Treffer“ |
| `karton1` | Objects, Packaging, Cardboard Sheet, Drop Down On Cardboard Box 02 | d68ab8e5-502c-4871-a7c5-f01bcc554e2d | `steuern_popup` | Körper unter „klauen“ |
| `karton2` | Objects, Packaging, Cardboard Sheet, Drop Down On Cardboard Box 01 | 9d27560f-aaad-44e3-88eb-426a085d8bed | `steuern_popup` | weiche Landungen, „0 Treffer“, Foto |
| `wisch1` | Swooshes, Swish, Cane, Whoosh Through Air, Whip, Fast | 3f1dd139-e30d-4d23-b7af-446f763a33f4 | `urlaub2027` | weicher Luftzug bei Ansichtswechseln |
| `swisch1` | Swooshes, Swish, Fast, Clothy | 0b66a972-0aa7-4886-a1ae-f06cf284d626 | `urlaub2027` | Ruck vor dem Einrasten, Fülle der Wechsel |
| `flip1` | Games, Misc, Playing Card, Single, Turn Over On Table, Flip | 8ee5e5a9-ad54-454e-a792-a639196b560f | `urlaub2027` | Monatswechsel in Liste und Datumsrad |
| `flip2` | Games, Misc, Playing Card, Dealing Table, Flip, Singles | 77f9e407-393a-45a3-b170-ab1a0761c68e | `urlaub2027` | wie `flip1` |
| `flip3` | Playing Card, Single, Place Down On Table 04 | df71d4c4-a0a3-4237-a591-79ec392ad1af | `urlaub2027` | wie `flip1` |
| `flip4` | Playing Card, Single, Place In Hand 02 | 43416e09-8086-4eed-b3ef-5f44f3dbf697 | `urlaub2027` | wie `flip1` |

## Ablauf

Diese Tabelle schreibt `audio_resturlaub.py -v` bei jedem Lauf neu. Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, bevor die Geräusche der Stimme ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 1,72 | „klauen“: Die Zeile rastet vor dem roten Feld ein | `gurt1` `falle1` `karton1` `zupf2` `raste1` `gummi1` `tief2` `domino1` | +4,5 |
| 2,04 | Die Uhr springt auf 23:59:58 | `uhrwerk1` `zupf2` | -5,0 |
| 2,36 | Die Zeile spannt sich noch einmal und federt zurück | `klebe3` `lade1` `gummi1` `falle1` | -4,0 |
| 3,04 | Die Uhr springt auf 23:59:59 | `uhrwerk1` `zupf2` | -5,0 |
| 4,82 | Die Zeile gleitet zurück | `schiebe1` `kuvert1` | -9,0 |
| 5,68 | und deckt das rote Feld zu | `dose1` `zupf2` `karton2` | -9,5 |
| 8,32 | Die Mustermail klappt auf | `seite2` `wisch1` | -11,0 |
| 10,35 | Markerstrich 1, Zeile 1 | `marker1` | -15,0 |
| 11,02 | Markerstrich 1, Zeile 2 | `marker1` | -15,5 |
| 11,80 | Markerstrich 2, Zeile 1 | `marker1` | -15,0 |
| 12,40 | Markerstrich 2, Zeile 2 | `marker1` | -15,5 |
| 13,98 | Markerstrich 3, Zeile 1 (rot) | `marker1` `marker3` | -12,0 |
| 14,62 | Markerstrich 3, Zeile 2 (rot) | `marker1` `marker3` | -12,5 |
| 15,72 | Die Mail schrumpft zu einer Zeile im Postfach | `kuvert1` `wisch1` `swisch1` | -10,5 |
| 16,85 | Die Liste rollt von Dezember zurück | `rad1` `flip1` `flip3` `flip2` `flip4` | -13,0 |
| 19,00 | „Januar“: Die Liste steht | `raste1` `dose2` `zupf2` `platte2` | -8,0 |
| 22,80 | „0 Treffer“ steht da | `karton2` `taste1` | -13,0 |
| 24,56 | Der Namenschip gleitet zu „Arbeitgeber“ | `karteschub1` `wisch1` | -12,5 |
| 25,16 | Der Namenschip rastet ein | `magnet2` `zupf2` `platte2` `tief2` | -5,5 |
| 26,92 | Das Urlaubskonto geht auf | `wisch1` `swisch1` `seite1` | -9,5 |
| 33,10 | „Weitere“: Zehn blasse Extratage schieben sich heraus | `karten1` `blatt4` | -10,0 |
| 33,87 | und liegen an | `kloetze1` `zupf2` | -12,0 |
| 35,70 | Der Kamerarahmen zieht sich zusammen | `blende1` `wisch1` | -15,0 |
| 36,48 | Die Kamera löst aus | `kamera1` `kamera3` `karton2` | -3,0 |
| 40,38 | Die Karte „Urlaubs-Check“ fährt herein | `blatt6` `wisch1` | -10,0 |
| 41,27 | und liegt still | `dose1` `karton2` | -12,0 |
| 45,46 | Das Datumsrad klappt viermal weiter bis Ende 2027 | `flip1` `flip3` | -10,5 |
| 47,00 | „wieder“: Das Rad steht auf dem 31. Dezember | `raste1` `dose2` `zupf2` `platte2` | -8,0 |
| 47,34 | Die Zeile wird zur Seite gezogen, zäh und immer straffer | `klebe3` `klebe2` `lade1` `swisch1` | +2,5 |
<!-- Plan Ende -->
