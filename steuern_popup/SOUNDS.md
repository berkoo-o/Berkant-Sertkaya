# Geräusche „Deutschland ohne Steuern“ als Pop-up-Buch

Stand: 24.12.2026. Mischung mit `python steuern_popup/audio_popup.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund eine Minute Rechenzeit; vorher `node steuern_popup/ereignisse.mjs`). Ausgabe `mix_popup_music.flac` (mit Musik) und `mix_popup_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.246.545 Samples (67,636 s = 31 Takte), −14 LUFS, Spitzen höchstens −1,3 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife.

**Zeiten:** Die Bewegungen liest das Skript beim Start aus `ereignisse.json`, das Umblättern und Zurückblättern aus `src/buch.js`, die Sätze aus `src/zeit.js`. Verschiebt sich etwas, wandert der Ton mit. Unbekannte Arten werden zu leisem Rascheln, Einträge ohne Zeit übersprungen. Bei `klapp`, `klapp_gross`, `stempel`, `glocke`, `klick` und `muenze` ist `t` der Augenblick des Aufschlags (bei `klapp` mit `bis` sitzt der Schlag am Ende), bei `zug`, `auf`, `faehrt`, `rad`, `riss` und den übrigen der Beginn der Bewegung. Der Text (`was`) verfeinert die Art: „Kalender“ (oder „Blatt … Monat“) wird zum Kalenderblatt, „Ziehharmonika“ oder „Leporello“ zu Falten, eine Glocke am Laden oder Schild zum Ladenglöckchen, und nur Fahrzeuge (Wagen, Fahrzeug, Auto, Bus) bekommen unter dem Rollen einen leisen Motor.

**Umblättern** ist das Leitgeräusch: stehende Teile legen sich (sehr leise), die Seite streicht hoch, Luftzug, dicker Bogen, satte Landung bei 91 % der Drehung, danach richten sich die Papierteile auf (nur wenn die Doppelseite dafür kein eigenes Ereignis `auf` meldet). Acht Aufnahmen und acht Landungen wechseln sich ab.

**Weniger ist mehr:** Gleiche Geräusche kurz hintereinander werden leiser, bei Gedränge fällt das Unwichtigste weg (steht in der Ausgabe als „weggelassen“), jede Art wechselt reihum durch ihre Aufnahmen. In den ersten 2,6 s gilt das nicht, dort sind die Pegel 6 bis 9 dB höher.

**Stimme, Musik und Mischung** wie in `../ohnesteuern/SOUNDS.md`: dieselbe Aufnahme (um 55 ms gedreht), „Displaced“ mit den Takten 20 bis 50, über 250 Hz 22 dB unter der Stimme, Ausweichen der Geräusche nur im Sprachband Wort für Wort. Neu ist ein Hauch Raum (0,35 s, 17 dB leiser), weil die Papiere sehr trocken aufgenommen sind.

**Alle Geräusche sind Aufnahmen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Eine Angabe zu KI-Klängen liefert die Schnittstelle nicht; die Titel nennen durchweg echte Gegenstände und Handgriffe, gestaltet ist nur `pop`. Die Dateien liegen nur lokal in `steuern_popup/sfx/` und `ohnesteuern/sfx/` (`<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Einsatz |
|---|---|---|---|
| `auf1` | Objects, Packaging, Cardboard Sheet, Unfold | a155eee3-8400-4e95-a042-36cd5df7ded1 | Papier richtet sich auf |
| `auf2` | Objects, Packaging, Cardboard Sheet, Fold Up | 28bc0d49-9309-4b8e-9891-2c18c1564030 | Papier richtet sich auf |
| `auf3` | Objects, Packaging, Cardboard, Movement, Fold Paper | 4a7b8d09-d754-44e5-b0a4-e6e1a4378e35 | Papier richtet sich auf |
| `auf4` | Paper, Handle, Paper Sheet, Thick, Fold 01 | e79678b6-6638-4f5a-81e1-d8dfe36a3409 | Papier richtet sich auf |
| `auf5` | Paper, Handle, Paper Sheet, Thick, Fold 02 | 1c3dfeb9-a943-4928-9518-7da923fb8f69 | Papier richtet sich auf |
| `deckel2` | Objects, Container, Cardboard Box, Flap Push Down Inside Box | 96768f4b-a0d1-49fa-9343-c26aa3e3b979 | Karton knickt, bevor ein großes Haus zuklappt |
| `dreh` | Mechanical, Click, Dial Turn, Plastic | c26e6c25-4d0c-481c-a7ae-4b8320f25e4e | Klick: Scheibe rastet ein, kleine Klicks |
| `falten` | Paper, Handle, Sheet, Folding, Multiple | 6ae0a208-2df6-41a5-ab9f-d82e83d48fd3 | Ziehharmonika-Falten |
| `flatter1` | Paper, Flutter, Pack, Wobble 02 | 1e55752c-dd99-41e2-ab55-c6e3fe0fe1b0 | Papier flattert |
| `flatter2` | Paper, Flutter, Paper Sheets, Many, Wobble | 71e0d2bd-e82a-4a72-961d-5058e8d12f1f | Papier flattert |
| `flick3` | Objects, Book, Magazine, Thick, Pages, Flip, Fast | 627d8298-4e1b-4618-a6a4-01cf891b4559 | Fächer aus vielen Seiten unter dem Zurückblättern |
| `kalender1` | Notepad, Small, Binded Page, Tear Out 05 | 5c48bd2e-b2d6-4935-81f9-4c5f8682af9f | Kalenderblatt |
| `kalender2` | Paper, Rip, Magazine Page | b5fefcc5-7eeb-4e54-96cd-a6b46381e20f | Kalenderblatt |
| `karton1` | Objects, Packaging, Cardboard Sheet, Drop Down On Cardboard Box 02 | d68ab8e5-502c-4871-a7c5-f01bcc554e2d | tiefer Körper unter jedem Zuklappen und jeder Landung |
| `karton2` | Objects, Packaging, Cardboard Sheet, Drop Down On Cardboard Box 01 | 9d27560f-aaad-44e3-88eb-426a085d8bed | Ruck an der Lasche, Stempel |
| `karton3` | Objects, Container, Cardboard Box, Large, Drop Or Impact | 7604bf2b-beba-4625-ad3e-d7d5cb6b2943 | Haus klappt zu |
| `karton5` | Cardboard Box, Large, Drop Or Impact 04 | 4e20d747-a8eb-4b97-b98b-8ae23ac942f0 | Haus klappt zu |
| `karton7` | Objects, Packaging, Cardboard, Drop On Floor | f31ed9c4-9920-4dab-af08-41287513d2c2 | kleine Kartonkanten: Falz, Bremsen, kleine Klappen |
| `kartonmuenze1` | Games, Board, Playing Pieces, Cardboard Coins, Play, Drop On Cardboard | 8a221fa6-9829-4bb1-9411-a32fa37b5ff2 | einzelne Pappmünze |
| `kartonmuenze2` | Games, Board, Playing Pieces, Cardboard Coins, Play, Drop On Wooden Board | 2c02a70b-7aef-4ae9-aca6-e58e3f7c7f4e | viele Pappmünzen |
| `klappen` | Objects, Packaging, Cardboard, Movement, Flaps 02 | 69c559c9-dcdd-4345-bc1d-9985a1a16ac4 | stehende Teile legen sich vor dem Umblättern (sehr leise) |
| `martinshorn` | Alarms, Siren, Fire, Departement, Siren, Holland, Netherlands, Truck, Arrival | 4f0103a1-b564-45b9-871b-044af0b182ac | kurzes, fernes Martinshorn (sehr leise); niederländische Aufnahme mit derselben Quarte wie in Deutschland |
| `muenzkarton2` | Objects, Coin, Coins, Box, Cardboard, Coins Dropping 02 | fbb4cc9c-74a9-4aef-9ad5-e68e98b534d4 | Münzen im Karton, Beimischung |
| `muenzpapier` | Objects, Coin, Money, Set Down On Paper | c8d7e220-d474-46b0-b84c-9035ca55b472 | einzelne Münze auf Papier |
| `muenzrollt` | Objects, Coin, Money, Set Down On Paper, Spin | 0b647a2e-3892-4cff-a559-10c131a2b7ee | Münze rollt auf Papier |
| `papierluft` | Swooshes, Swish, Whoosh, Multiple, Paper | 7e438faa-017d-4790-b173-4e12848c5154 | Luftzug: Umblättern, Zuklappen, Aufrichten (mehrere Takes) |
| `rascheln1` | Paper, Handle, Paper Sheet, Thick, Movements, Short | 43449373-b5f6-4600-880a-949cec93620c | Rascheln |
| `rascheln2` | Paper, Handle, Sheet, Thick, Grab, Movement, Rustle 02 | 5f1c6da0-54c5-4c33-8d4f-8f2d2adddce9 | Rascheln |
| `rascheln3` | Paper, Handle, Thick, Rustling | 0f240d37-e2b4-4929-ba4b-b52a1b1233f2 | Rascheln |
| `ratsche4` | Mechanical, Ratchet, Plastic, Turning 04 | cb9f14e7-37d2-43cc-aa7a-b03cc64cac55 | Drehscheibe rattert (tiefer gestimmt) |
| `riss1` | Paper, Rip, Cardboard, Box, Rips, Short | d84ada27-a08f-4f9a-bc00-771f04c1f142 | Papier reißt, Kalenderblatt |
| `riss3` | Cardboard, Rip 12 | 4c069f2e-2a6a-48d0-a492-105af09ca0e8 | Karton reißt |
| `rollen1` | Toys, Misc, Toy Train, Wooden, Roll On Wooden Surface 01 | d3e1f1ff-447f-40ed-8417-add5b7e0a0bb | Papierfahrzeug rollt |
| `rollen2` | Toys, Misc, Toy Car, Plastic, Roll On Wood Floor 05 | c9184444-d4af-4e74-8602-30af3e7c26f3 | Papierfahrzeug rollt |
| `rollen4` | Toys, Misc, Toy Car, Large, Plastic, Push, Roll On Carpet | f2c5790e-c1b8-4b46-ae8d-1511c86da2fd | Papierfahrzeug rollt |
| `schulglocke2` | Bells, Handbell, Hand Bell, Government School | 85e9eb1b-0ffa-44eb-a654-e3c85d0041f3 | kurze Schulglocke |
| `seite1` | Objects, Book, Book Page Turn | 1f102216-9c1e-4036-a692-60d57cd8fc03 | Umblättern, eine Karton-Seite (mehrere Takes) |
| `seite2` | Objects, Book, Colouring Book, Page Turn | 1d178558-0b5c-4184-b44a-51f2e02a8ba3 | Umblättern |
| `seite3` | Colouring Book, Page Turn 02 | 86af77d5-b2d3-4285-a347-2017ed1c9578 | Umblättern |
| `seite4` | Colouring Book, Page Turn 03 | baf35344-d838-4191-9501-d9cd256075d6 | Umblättern |
| `seite5` | Colouring Book, Page Turn 04 | adf34725-94f6-4bd1-8017-b139f272ed6b | Umblättern |
| `seite6` | Page Turn, Large Binder 02 | fab85a91-7fe4-426b-9c95-8418d68c6d93 | Seite legt sich ab |
| `seite7` | Objects, Book, Page Turn, Large Binder | 487eae9b-cca6-49ba-a234-fa8904a16eea | Zurückblättern, einzelne Seite |
| `seite9` | Objects, Book, Thick, Paperback, Page Turn | 9f62b96a-ca2d-4247-88b6-6628fdb0ccc5 | Zurückblättern, einzelne Seite |
| `seite10` | Objects, Book, Thick, Paperback, Cover Page, Turn | f42eb53f-2e9b-45a3-a2d2-8cb83d75b345 | Zurückblättern, einzelne Seite |
| `seite11` | Objects, Book, Page Turn, Paper, Rustle, Flip, Movement, Soft | 8658d2ec-5400-4ded-b54b-34b551fab94d | Zurückblättern, einzelne Seite |
| `seite13` | Page Turn, Large Binder 03 | bf7ca8a2-3b2b-47ce-8d22-f167ef0003d9 | Zurückblättern, einzelne Seite |
| `seite14` | Page Turn, Large Binder 04 | 3f14698b-a708-41c6-bc8d-12973ed7294c | Zurückblättern, einzelne Seite |
| `stempel2` | Objects, Office, Stamp, Press, Marking Document, Variations | 87fddb71-8128-45ce-bd48-2809b5486f1d | Stempel |
| `wackel2` | Paper, Flutter, Thick Sheet, Wobble 02 | 96c5101c-3634-4f55-8ef2-49a991ec4d69 | dicker Bogen biegt sich: Umblättern, Nachfedern |
| `wackel3` | Paper, Flutter, Thick Sheet, Wobble 04 | 06c9619a-040c-40ec-aa54-955c3c0c2872 | großer Bogen zittert nach dem Zuklappen |
| `zeitungsluft` | Swooshes, Swish, Whoosh, Multiple, Newspaper | a35100ed-11e0-410f-adfb-3f89295b91b8 | Luftzug, weitere Takes |
| `zu1` | Objects, Book, Hardback, Close | 19b40fa8-c1fc-4236-9885-ba8de2597ac5 | tiefer Körper unter dem großen Zuklappen |
| `zu2` | Objects, Book, Close 02 | ec73b485-d5ff-45ab-973a-533d5d65c7d9 | kleiner Schlag: Haus klappt zu, Seite liegt, Teil steht |
| `zu3` | Objects, Book, Close 01 | 4957826e-35ea-4580-85a6-e96d7520f40c | kleiner Schlag: Haus klappt zu, Seite liegt, Teil steht |
| `zu4` | Objects, Book, Close, Various | f8cfdc15-d236-4d72-804f-e22355199d30 | kleiner Schlag: Haus klappt zu, Seite liegt, Teil steht |
| `zu5` | Objects, Book, Slam On Table, Big Slam, Pages Flap, Thick Book, Heavy | e820e9a7-5997-4c52-8ebb-6d4e90db4e05 | großes Zuklappen (Theater, Schule, Wache, Rathaus), letzte Seite des Rücklaufs |
| `zug1` | Objects, Packaging, Cardboard Sheet, Large, Slide On Ground 02 | 3dee3cef-31c4-4776-b3ab-7334f304bad3 | große Lasche |
| `zug2` | Objects, Packaging, Cardboard Sheet, Large, Slide On Ground 03 | cea2d387-7085-41d5-b56c-bf7f4ab5a4f2 | große Lasche |
| `zug3` | Paper, Friction, Envelope, Slide | a5da9fbb-5b96-4968-8ac5-f7c76c9dfc0a | Lasche gleitet (Umschlag) |
| `zug4` | Paper, Friction, Sheet, Large, Laminated, Movement, Slide 01 | 91b5b50b-eab1-4a4e-95d8-db867c779cf5 | Lasche gleitet |
| `zug5` | Paper, Friction, Sheet, Large, Laminated, Movement, Slide 02 | e3c6ec99-e59c-4c02-9882-e250c5f333ea | große Lasche, heller Anteil |
| `zug6` | Paper, Friction, Sheet, Laminated, Slide On Wooden Table | 6a2298cb-c05a-44c7-9bc2-8759eba61d89 | Lasche gleitet |
| `zug7` | Paper, Handle, Paper Slide, Movement | 048c294d-7178-494b-bdf0-33a8d5f48924 | Lasche gleitet (fünf Takes) |
| `zug8` | Cardboard Box, Package, Slide On Top Of Others 01 | 159ac084-5116-439c-8a28-3b744102722b | Karton auf Karton, Körper aller Laschen |
| `zug9` | Paper, Friction, Poster, Slide Into Tube | 428442a4-8a1d-4c79-9f41-ffd62ce3052c | kurzer Zug an der Lasche |
| `zug10` | Cardboard Box, Large, Slide 03 | f17067ff-c877-4d67-b722-1d0ef9754359 | erster Ruck an der roten Lasche (0,10 s) |
| `zug11` | Cardboard Box, Large, Slide 02 | 7bbf211a-0e53-4eeb-aa53-b8b66cb7be1e | Papierfahrzeug bremst |

Aus dem ersten Video mitbenutzt (`../ohnesteuern/sfx/`):

| Datei | Aufnahme (Epidemic Sound) | ID | Einsatz |
|---|---|---|---|
| `glocke1` | Bells, Large, Large Church Bell, Church, One Hit, Small Village, Birds Chirping, Camino Frances | 7308e2f0-2dff-4df4-8c5f-53538c1f4214 | Turmglocke (`glocke`) |
| `ladenglocke1` | Bells, Misc, Door, Shop Open, Ring | 8df0ecdb-2614-423e-81e1-a8ce66b8585e | Ladenglöckchen (`glocke`, wenn der Text „offen“, „Laden“, „Tür“ oder „Schild“ nennt) |
| `muellwagen1` | Vehicles, Freight, Garbage Truck | 87b09038-d4db-46d0-a58e-7d6e3ae82dcd | Motor des Müllwagens, kaum hörbar |
| `muenzhaufen` | Objects, Coin, Gathering Piles Of Coins | a9c72434-83d8-4878-8b20-f437c92e498e | echte Münzen, leiser Glanz unter vielen Pappmünzen |
| `musik` | Displaced – Robert Ruth | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | Musik |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | Blase „Folgen“ |
| `reifen1` | Car, Brake, Tire, Skid 04 | d59a2ad0-f91d-44b8-abae-4a38eda66250 | Bremsen, leise Beimischung |
| `transporter3` | Vehicles, Truck Van & Suv, Van, Renault Master IV 2.3 DCI 165 Exterior, Stopping, Quick Drive Away | a94cd0a0-9901-4081-8a44-c17acaf32f5d | Motor der übrigen Fahrzeuge, kaum hörbar |

Als Ausweichmaterial geladen, nicht in der Mischung: `seite8`, `seite12`, `flick1`, `flick2`, `flick4`, `deckel1`, `karton4`, `karton6`, `zug12`, `zug13`, `wackel1`, `flieger1`, `flieger2`, `riss2`, `muenzkarton1`, `ratsche1`, `ratsche2`, `ratsche3`, `stempel1`, `rollen3`, `schulglocke1`, `sirene`.

## Ablaufplan

Pegel in dB gegen das laute Zehntel der Stimme (lautestes 50-ms-Stück, 200 bis 14.000 Hz) vor dem Ausweichen; während der Sprache liegt alles entsprechend tiefer. Der Plan wird bei jedem Aufruf mit `-v` neu geschrieben.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,02 | Lasche ruckt | `zug10` `karton2` `zug9` | -5.0 |
| 0,08 | Rote Lasche wird herausgezogen | `zug2` `zug1` `zug8` `zug5` `papierluft` | +0.0 |
| 1,80 | Lasche schule | `zug3` `zug8` | -8.0 |
| 1,94 | Theater klappt zu | `zu5` `karton1` `zu1` `karton5` `karton3` `papierluft` `deckel2` `wackel3` | +3.0 |
| 1,98 | Lasche feuerwehr | `zug6` `zug8` | -8.0 |
| 2,20 | Lasche polizei | `zug4` `zug8` | -8.0 |
| 3,00 | schule klappt zu | `zu4` `karton1` `papierluft` `wackel2` | -8.5 |
| 3,18 | feuerwehr klappt zu | `karton3` `karton1` `papierluft` `wackel2` | -10.3 |
| 3,40 | polizei klappt zu | `zu2` `karton1` `papierluft` `wackel2` | -12.1 |
| 4,56 | rathaus klappt zu | `karton7` `karton1` `papierluft` `wackel2` | -10.3 |
| 5,30 | Umblättern auf Doppelseite 2 | `seite4` `papierluft` `klappen` `wackel2` `zu3` `karton1` | -4.5 |
| 5,85 | Lohnabrechnung klappt auf | `auf1` `zu3` `zeitungsluft` `karton1` `wackel2` `zu5` | -8.0 |
| 7,90 | Lohnsteuer-Streifen wird herausgezogen | `zug2` `zug1` `zug8` `zug5` `papierluft` | -8.0 |
| 8,82 | Nettolohn rollt hoch | `ratsche4` `dreh` | -17.0 |
| 8,96 | Fächer aus Geldscheinen | `auf5` `zu2` `papierluft` | -13.0 |
| 9,20 | Figur jubelt | `rascheln3` | -18.0 |
| 10,65 | Lohnabrechnung legt sich hin | `zu3` `karton1` `papierluft` `wackel2` | -8.5 |
| 10,76 | Rote Lasche der Staatskasse | `zug7` `zug8` | -14.0 |
| 10,96 | Münzstand sinkt | `kartonmuenze2` `muenzhaufen` | -12.0 |
| 11,92 | Umblättern auf Doppelseite 3 | `seite3` `papierluft` `klappen` `wackel2` `zu2` `karton1` | -4.5 |
| 12,47 | Saal richtet sich auf | `auf2` `karton7` `papierluft` `auf1` `karton1` `wackel2` `zu5` | -8.0 |
| 12,87 | Kulissen richten sich auf | `auf4` `zu4` `papierluft` | -13.0 |
| 13,76 | Karte ruckt | `zug9` `karton7` | -14.0 |
| 14,12 | Rote Eintrittskarte wird herausgezogen | `zug2` `zug1` `zug8` `zug5` `papierluft` | -8.0 |
| 14,56 | Licht im Saal geht aus | `dreh` | -15.0 |
| 14,88 | Nachthimmel klappt um | `zu4` `karton1` `zeitungsluft` `wackel2` | -8.5 |
| 15,11 | Schloss klappt um | `zu5` `karton1` `papierluft` `wackel2` | -10.3 |
| 15,33 | Ritter und Prinzessin klappen um | `karton5` `karton1` `papierluft` `wackel2` | -12.1 |
| 15,46 | Sitzreihen klappen um | `flatter1` | -17.0 |
| 15,91 | Portal legt sich hin | `zu5` `karton1` `zu1` `karton5` `karton3` `papierluft` `deckel2` `wackel3` | -4.0 |
| 16,07 | Umblättern auf Doppelseite 4 | `seite1` `papierluft` `klappen` `wackel2` `karton7` `karton1` | -4.5 |
| 16,57 | Feuerwache und Rettungswache richten sich auf | `auf5` `seite6` `papierluft` `auf1` `karton1` `wackel2` `zu5` | -8.0 |
| 17,36 | Feuerwehrleute schieben sich nacheinander hoch | `auf3` `karton7` `auf2` | -13.0 |
| 19,60 | Löschfahrzeug rollt aus dem Tor | `rollen2` `transporter3` | -19.0 |
| 20,58 | Lasche des Löschfahrzeugs | `zug7` `zug8` | -14.0 |
| 21,34 | Lasche der Wache | `zug2` `zug1` `zug8` `zug5` `papierluft` | -8.0 |
| 21,48 | Löschfahrzeug klappt zu | `zu4` `karton1` `papierluft` `wackel2` | -8.5 |
| 22,07 | Feuerwehrleute gleiten in den Schlitz | `rascheln2` | -18.0 |
| 22,66 | Feuerwache klappt zu | `zu5` `karton1` `zu1` `karton5` `karton3` `papierluft` `deckel2` `wackel3` | -4.0 |
| 23,10 | Rettungswagen fährt | `rollen2` `transporter3` | -19.0 |
| 23,20 | Martinshorn kurz | `martinshorn` | -20.0 |
| 26,35 | Rettungswagen bremst | `zug11` `reifen1` `karton7` | -14.0 |
| 26,46 | Fragezeichen klappt auf | `auf4` `zu4` `zeitungsluft` | -13.0 |
| 27,44 | Umblättern auf Doppelseite 5 | `seite5` `zeitungsluft` `klappen` `wackel2` `zu4` `karton1` | -4.5 |
| 27,94 | Krankenkasse richtet sich auf | `auf1` `karton3` `papierluft` `karton1` `wackel2` `zu5` | -8.0 |
| 28,84 | Münzen gleiten zur Kasse | `kartonmuenze2` `muenzkarton2` `muenzhaufen` | -12.0 |
| 29,36 | Münzen gleiten zum Rettungswagen | `kartonmuenze2` `muenzkarton2` `muenzhaufen` | -13.8 |
| 30,02 | BEITRÄGE klappt auf | `auf5` `zu3` `papierluft` | -13.0 |
| 30,37 | Rettungswagen rollt an | `rollen1` `transporter3` | -19.0 |
| 30,74 | STEUERN klappt auf | `auf2` `zu3` `papierluft` | -14.8 |
| 31,18 | Ungleichzeichen klappt auf | `auf4` `zu2` `papierluft` `auf1` `karton1` `wackel2` `zu5` | -8.0 |
| 32,22 | Münzen gleiten zum Krankenhaus | `muenzkarton2` `kartonmuenze2` `muenzhaufen` | -12.0 |
| 32,50 | Zeichen klappt zu | `zu4` `karton1` `zeitungsluft` `wackel2` | -8.5 |
| 32,68 | Krankenhaus klappt auf | `auf5` `karton7` `papierluft` `auf1` `karton1` `wackel2` `zu5` | -8.0 |
| 32,80 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -20.0 |
| 33,34 | Fenster gehen nacheinander an | `kartonmuenze1` `karton7` `dreh` | -15.0 |
| 33,52 | Schild dreht sich auf OFFEN | `flatter2` | -17.0 |
| 33,90 | Schild steht auf OFFEN | `ladenglocke1` | -16.0 |
| 34,34 | Umblättern auf Doppelseite 6 | `seite2` `papierluft` `klappen` `wackel2` `seite6` `karton1` | -4.5 |
| 34,44 | Krankenhaus klappt mit dem Umblättern zu | `karton3` `karton1` `papierluft` `wackel2` | -8.5 |
| 34,93 | … Papierteile der Doppelseite 6 richten sich auf | `auf2` | -15.0 |
| 35,01 | Müllwagen kommt | `rollen2` `muellwagen1` | -19.0 |
| 36,08 | Müllwagen hält | `zug11` `reifen1` `karton7` | -14.0 |
| 36,32 | Greifer fasst die Tonne | `kartonmuenze1` | -15.0 |
| 36,40 | Hebearm schwenkt die Tonne | `auf3` `zu4` `papierluft` | -13.0 |
| 37,20 | Müll rutscht heraus | `rascheln1` | -18.0 |
| 37,22 | türkise Lasche wippt | `zug3` `zug8` | -14.0 |
| 38,37 | Müllwagen rollt weiter | `rollen2` `muellwagen1` | -19.0 |
| 39,50 | rote Lasche ruckt leicht | `zug9` `karton7` | -14.0 |
| 40,10 | rote Lasche ruckt stärker | `zug9` `karton7` | -15.8 |
| 40,72 | rote Lasche ruckt kräftig | `zug9` `karton7` | -17.6 |
| 41,71 | rote Lasche nimmt den Asphalt mit | `zug2` `zug1` `zug8` `zug5` `papierluft` | -8.0 |
| 42,29 | Müllwagen bremst | `zug11` `reifen1` `karton7` | -14.0 |
| 42,65 | Vorderrad kippt ins Schlagloch | `zu2` `karton1` `papierluft` `wackel2` | -8.5 |
| 43,07 | Leitkegel fällt um | `karton7` | -15.0 |
| 43,79 | Umblättern auf Doppelseite 7 | `seite1` `zeitungsluft` `klappen` `wackel2` `zu4` `karton1` | -4.5 |
| 44,17 | Schule richtet sich auf | `auf3` `seite6` `zeitungsluft` `auf1` `karton1` `wackel2` `zu5` | -8.0 |
| 44,41 | Schulglocke läutet | `schulglocke2` | -14.0 |
| 45,11 | Vorderwand öffnet sich wie zwei Flügeltüren | `auf2` `zu4` `papierluft` `auf1` `karton1` `wackel2` `zu5` | -9.8 |
| 45,77 | Kinder melden sich | `rascheln1` | -18.0 |
| 46,09 | Lasche Länder zuckt | `zug9` `karton7` | -14.0 |
| 46,57 | Lasche Gemeinden zuckt | `zug9` `karton7` | -15.8 |
| 49,77 | beide Laschen werden herausgezogen, erst Länder, dann Gemeinden | `zug2` `zug1` `zug8` `zug5` `papierluft` | -8.0 |
| 49,99 | Kinder ducken sich | `rascheln3` | -18.0 |
| 50,35 | Flügel schlagen zu | `karton7` `karton1` `papierluft` `wackel2` | -8.5 |
| 50,92 | Schule klappt flach | `zu5` `karton1` `zu1` `karton5` `karton3` `zeitungsluft` `deckel2` `wackel3` | -4.0 |
| 51,01 | Umblättern auf Doppelseite 8 | `seite3` `papierluft` `klappen` `wackel2` `karton3` `karton1` | -4.5 |
| 51,61 | … Papierteile der Doppelseite 8 richten sich auf | `auf4` | -15.0 |
| 52,30 | Lasche der Polizei wird gezogen | `zug6` `zug8` | -14.0 |
| 53,06 | Polizeiwache klappt zu | `zu3` `karton1` `papierluft` `wackel2` | -8.5 |
| 53,10 | Rathaus und Markt richten sich auf | `auf4` `karton3` `papierluft` `auf1` `karton1` `wackel2` `zu5` | -8.0 |
| 53,78 | Lasche des Rathauses wird gezogen | `zug2` `zug1` `zug8` `zug5` `papierluft` | -8.0 |
| 54,45 | Zifferblatt springt heraus | `glocke1` | -9.0 |
| 54,57 | Turm faltet sich, Stockwerk 1 | `zu4` `karton1` `zeitungsluft` `wackel2` | -8.5 |
| 54,73 | Turm faltet sich, Stockwerk 2 | `zu5` `karton1` `papierluft` `wackel2` | -10.3 |
| 54,90 | Turm faltet sich, Stockwerk 3 | `karton5` `karton1` `papierluft` `wackel2` | -12.1 |
| 55,06 | Turm faltet sich, Stockwerk 4 | `zu4` `karton1` `papierluft` `wackel2` | -15.1 |
| 55,23 | Turm faltet sich, Stockwerk 5 | `zu4` `karton1` `papierluft` `wackel2` | -16.3 |
| 55,88 | Rathaus klappt zu | `zu5` `karton1` `zu1` `karton5` `karton3` `papierluft` `deckel2` `wackel3` | -4.0 |
| 55,90 | Zifferblatt fällt um | `karton3` `karton1` `zeitungsluft` `wackel2` | -17.5 |
| 56,19 | Umblättern auf Doppelseite 9 | `seite4` `zeitungsluft` `klappen` `wackel2` `zu3` `karton1` | -4.5 |
| 56,74 | Staatskasse klappt auf | `auf1` `zu3` `papierluft` `karton1` `wackel2` `zu5` | -8.0 |
| 57,30 | Münzstand sinkt | `kartonmuenze2` `muenzkarton2` `muenzhaufen` | -12.0 |
| 59,66 | Tresortür geht auf | `dreh` | -15.0 |
| 60,04 | Letzte Münze rollt | `muenzrollt` | -15.0 |
| 60,21 | Blatt 1. Monat | `kalender1` `seite7` | -11.0 |
| 60,61 | Blatt 2. Monat | `kalender2` `seite1` | -12.8 |
| 61,58 | Münze fällt um | `kartonmuenze1` | -15.0 |
| 61,91 | … Fächer aus vielen Seiten darunter | `flick3` | -13.0 |
| 62,07 | Das Buch blättert zurück, Seite für Seite | `seite7` `papierluft` | -9.0 |
| 63,41 | krankenhaus richtet sich auf | `auf5` `zu3` `papierluft` | -13.0 |
| 63,41 | … die letzte Seite liegt: satter Schlag | `zu5` `karton1` `zu3` | -4.0 |
| 63,80 | schule richtet sich auf | `auf2` `zu2` `papierluft` | -13.0 |
| 64,02 | feuerwehr richtet sich auf | `auf4` `karton7` `papierluft` | -13.0 |
| 64,24 | polizei richtet sich auf | `auf5` `zu4` `zeitungsluft` | -13.0 |
| 64,46 | rathaus richtet sich auf | `auf3` `seite6` `papierluft` | -13.0 |
| 64,81 | Die große rote Lasche gleitet zurück ins Buch | `zug2` `zug5` | -15.0 |
| 65,55 | Rote Lasche wird ganz hineingeschoben | `zug9` `zug8` | -14.0 |
| 65,81 | theater richtet sich auf | `auf3` `zu4` `papierluft` `auf1` `karton1` `wackel2` `zu5` | -8.0 |
| 67,30 | Lasche ruckt kurz vor der Nahtstelle | `zug9` `karton7` | -14.0 |
<!-- Plan Ende -->
