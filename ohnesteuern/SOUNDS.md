# Geräusche „Deutschland ohne Steuern“

Stand: 24.12.2026. Mischung mit `python ohnesteuern/audio_ohnesteuern.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund 75 Sekunden Rechenzeit). Ausgabe `mix_ohnesteuern_music.flac` (mit Musik) und `mix_ohnesteuern_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.246.545 Samples (67,636 s), −14 LUFS, Spitzen −1,5 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife.

**Zeiten:** Satzzeiten und Ereignisse kommen aus `blender/zeit.py`, einzelne Konstanten aus `lohn.py` und `leitungen.py`. Die Aufschläge der fünf Einstürze und der Kreuzung liest das Skript aus den gerechneten Lagen in `pc-out/ohnesteuern/`; daraus entsteht `aufschlaege.json` (Stärke der Stöße je Bild), damit der Ton auch ohne die großen Dateien gebaut werden kann. Ändert sich ein Einsturz oder ein Satz, wandern die Geräusche beim nächsten Aufruf mit. Das durchlaufende Trümmergeräusch jedes Hauses folgt in der Lautstärke den Stößen der Physik, im Rückwärtslauf mit umgedrehtem Material.

**Musik:** „Displaced“ (Robert Ruth, Epidemic Sound), Takte 20 bis 50 der Aufnahme. Die ersten fünf Takte sind ruhig und lassen dem Einstieg Platz, der volle Beat setzt bei 10,91 s ein („Dafür schrumpft die Staatskasse“), die Atempause der Musik liegt von 43,6 bis 45,8 s unter der fallenden Schulwand. Über 250 Hz liegt die Musik 22 dB unter der Stimme, der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ducking von 5 dB.

**Stimme und Geräusche:** Die Geräusche weichen der Stimme nur im Sprachband (500 bis 4000 Hz) Wort für Wort aus und kommen in jeder Pause sofort zurück. Tiefe und Glanz bleiben weitgehend stehen. Einzelne sehr laute tiefe Schläge erreichen den Verdichter der Summe nicht, damit sie die Stimme nicht wegdrücken. Die Stimme liegt im Ring 55 ms später als in `voice/stimme.flac` und `voice/worte.json`, weil die Schnittstelle dort mitten im A von „Ab“ liegt; so beginnt das Video mit dem ganzen Wort. „mehr“ ist um 3 dB angehoben.

**Alle Geräusche sind Aufnahmen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist dort als KI-Klang geführt und keines selbst synthetisiert.** Gestaltete Klänge der Bibliothek sind `spotaus`, `becken1`, `pop` und `whoosh`, vermutlich auch `beben1` und `bebenriss`. Die Dateien liegen nur lokal in `ohnesteuern/sfx/` (`<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Einsatz |
|---|---|---|---|
| `abriss` | Destruction, Crash & Debris, Wrecking Ball Hitting Wall, Heavy Impact, Breaking Wall, Stone Debris | e59ce0b0-6fa0-4cc9-a968-8864b68bb223 | Haupteinschläge aller Einstürze (Theaterfront, Feuerwehr, Kreuzung, Schule, Rathaus), umgedreht im Rückwärtslauf |
| `asphaltbloecke` | Rocks, Impact, Stones, Asphalt Blocks, Big, Drop On Pile Of Rocks, Building Block Pieces, Debris | c977ecfa-41c3-4b22-8dd0-b78db77a3aa7 | erste und schwere Platten der Kreuzung |
| `beben1` | Natural Disaster, Earthquake, Impact, Crack 01 | 74acab9a-9e1b-45e0-91f4-13be88dbc991 | tiefer Körper unter der Theaterfront |
| `bebenriss` | Natural Disaster, Earthquake, Impact, Small Crack 01 | 27bd196a-0753-4f6b-bd91-62e1fc1b4dd2 | tiefer Riss: Theaterfront löst sich, Fahrbahn reißt |
| `becken1` | Designed, Riser, Cymbal, Reverse, Crescendo, Suspense, Climax 01 | d827ad40-aa6e-42d1-ae01-926228319a4a | Beckenschwung in den Anfang, klingt dort vorwärts aus |
| `blech1` | Metal, Impact, Large Sheet, Clang | 896e3aba-6078-4652-bf55-b212cb56a2ad | große Kupfertafel im Theater |
| `blechklapper` | Metal, Impact, Sheet, Rattle, Loose 01 | 7addf8fa-252d-4fd0-8ac2-4c13e2995637 | Kupferblech im Theater |
| `blockasphalt` | Rocks, Impact, Building Block, Big, Throw On Asphalt, Concrete | db8ca977-47ba-4570-9b76-842ffc60205e | tiefer Schlag unter allen Haupteinschlägen und auf der Naht |
| `blockbruch` | Rocks, Break, Building Block, Big, Throw On Asphalt, Concrete, Smash | 134ea95b-8248-444d-bfc8-fdc80fc6fcf4 | trockener Bruch: Theaterfront, Fahrbahn, Mauerbrocken |
| `bloecke` | Rocks, Crash & Debris, Big Blocks Structure Collapse, Impact, Bricks, Asphalt, Concrete | 9bbb439b-85ad-47de-8ddb-a87203408a51 | Säulentrommeln, Dachkante der Polizei, Nachbrüche |
| `bohlenfall` | Wood, Crash & Debris, Big Planks Falling, Pile, Bounce 01 | a91c1fac-e6d2-4d7e-b719-851536b741dd | Dachstuhl des Theaters, Holz in Feuerwehr und Schule |
| `dachziegel` | Ceramics, Movement, Ceramic Roof Tile, Movement With Debris | f194ed2a-d465-4f56-9fe6-decf2122773b | Dachziegel der Schule (Pegel aus der Physik) |
| `einsturz3` | Destruction, Collapse, Building Collapsing, Rumble, Heavy Debris, Cracking, Glass Breaking 01 | 03fff129-f5dc-4220-9b20-ce3554670c62 | Rathaus: Grundgeräusch (Pegel aus der Physik), umgedreht im Rückwärtslauf |
| `fensterglas` | Glass, Break, Window, Large, Smash | 0c9ff9cb-e7fe-401d-85dd-cfa8c7579a9e | Glas: Theatertüren, Hallentore, Klassenfenster |
| `filzstift1` | Objects, Writing, Marker Pen, Long Strokes On Cardboard Sheet | c47f0472-23ae-46b4-be16-06571a0136e2 | roter Strich durch die Lohnsteuer |
| `glasscherben` | Glass, Crash & Debris, Multiple Glass Shards Drop, Debris | da90c68a-51c2-41fb-92c3-40d06a37b8e2 | Kronleuchter, Nachsplittern der Schule |
| `glocke1` | Bells, Large, Large Church Bell, Church, One Hit, Small Village, Birds Chirping, Camino Frances | 7308e2f0-2dff-4df4-8c5f-53538c1f4214 | Turmglocke des Rathauses |
| `holzbohle` | Wood, Break, Plank, Timber | 8dfd7398-3a63-4d34-b50b-48252c3b42bc | brechende Holzbalken im Theater |
| `ketten` | Chains, Movement, Big, Interior, Rattle, High Activity | 06d6da72-108c-4768-a536-f8de3c054e71 | Kronleuchter |
| `kristall` | Glass, Break, Wine Glass Smash | 52bbbb22-84c6-4f3f-8f96-743d6899893b | Kristall des Kronleuchters |
| `ladenglocke1` | Bells, Misc, Door, Shop Open, Ring | 8df0ecdb-2614-423e-81e1-a8ce66b8585e | Ladenglöckchen am heilen Kassenhäuschen |
| `luftbremse2` | Vehicles, Emergency, FAP 13 1962, Fire Truck, Air Brake | a1a8c449-e500-4144-af9d-04bc84f105a9 | Vollbremsung des Müllwagens |
| `massivwand` | Destruction, Collapse, Massive Wall Collapsing, Rumble, Heavy Debris, Cracking, Stones Rolling | c1d40f90-ff58-4cea-a7a3-1dcec6366ddc | Schule und Feuerwehr: Grundgeräusch (Pegel aus der Physik) |
| `muellheber` | Vehicles, Freight, Truck, Garbage, Cargo, Lift, Machine, Hydraulic, Medium Distance 01 | 981c6ced-d769-41fb-bc1a-a4736bda7b1c | Hydraulik am Müllwagen |
| `muellwagen1` | Vehicles, Freight, Garbage Truck | 87b09038-d4db-46d0-a58e-7d6e3ae82dcd | Dieselmotor des Müllwagens |
| `muenzglasroll2` | Objects, Coin, Money, Coins, Multiple In Jar, Roll, Concrete 01 | bb37e715-9752-4d82-b6cd-e2dc67aab3a2 | Münzen im Schauglas, Rauschen der Staatskasse |
| `muenzhand1` | Objects, Coin, Money, Coins, Drop 01 | 8e7e3f28-f5cc-4f6c-9342-7e762b5b98a6 | Münzschwall aus dem Rohr |
| `muenzhand2` | Objects, Coin, Money, Coins, Drop 02 | 6002100f-09d7-4b52-a72a-85a7f9c75b44 | Münzschwall, Nachrutschen in der Kasse |
| `muenzhaufen` | Objects, Coin, Gathering Piles Of Coins | a9c72434-83d8-4878-8b20-f437c92e498e | Rauschen der Staatskasse, heller Anteil |
| `muenzkasten` | Objects, Coin, Money Box, Plastic, With Coins, Rattling | 95a33507-be8a-4fb1-9bfb-efc6999ab7d7 | Rauschen der Staatskasse, Körper |
| `muenzkreisel1` | Objects, Coin, Spin And Stop | 7fab9386-e674-4a11-a41f-44f577375612 | letzte Münzen kreiseln aus |
| `muenzstapel` | Objects, Coin, Coins, Stacking In Hand 02 | a19dbf24-ca54-47bf-9752-b62df84e508d | drei Münzsäulen, letzte Münze legt sich hin |
| `musik` | Displaced – Robert Ruth (Stereo-Original aus `gruene/sfx/`) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | Musik |
| `neonan` | Electricity, Buzz & Hum, Fluorescent Light, Buzz & Short, Power Up, Light Switch, On, Off | b4487c26-cbe0-4cdc-8131-8816103e9822 | Summen läuft hoch: helles Netz, Rückkehr des Rots |
| `neonaus` | Electricity, Buzz & Hum, Fluorescent Light, Buzz & Medium, Light Switch Off, Background | 15d333bb-28c7-41f9-9944-1bc8141f66f1 | Netzbrummen sackt ab, wenn das Rot erlischt |
| `platte1` | Rocks, Impact, Concrete Slab, Drop On Ground | c611c7fa-2357-4bae-bc43-ec29999ce5f8 | Räder rollen vom Bordstein |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | Blase „Folgen“ |
| `reifen1` | Car, Brake, Tire, Skid 04 | d59a2ad0-f91d-44b8-abae-4a38eda66250 | Reifen blockieren |
| `riegel` | Mechanical, Latch, Metal Latch, Heavy, Lock, Unlock, Sanken | bafe7c08-6628-421c-ba36-f7e5f0220e75 | Schelle springt ab und sitzt wieder, Netto-Rollen rasten ein |
| `rieseln1` | Dirt & Sand, Dust, Settling, Tumbling, Multiple Stones, Debris | 0e90e09e-49e5-414c-8bee-81916a39ac49 | Bröckchen rieseln nach |
| `schutt` | Destruction, Crash & Debris, Rubble, Mixed | 4d734d94-a9a0-4215-883f-0b131b09dda5 | Schutt kommt zur Ruhe, Schotter der Kreuzung (Pegel aus der Physik) |
| `schwersteine` | Rocks, Impact, Dropping Heavy Rocks Onto Stones | 72a4a68a-e96a-44f5-ab58-7fcc1b6babdf | letzte Brocken der Feuerwehr |
| `spotaus` | Mechanical, Switch, Designed, Spotlight, Dramatic, Lever Pull, Switch On 01 | 23aea9e9-eb93-4d09-a79d-4d1f73e0be8b | schwerer Schalter: Rot erlischt, helles Netz geht an |
| `stadtsummen` | Ambience, Birdsong, City Hum, Light Traffic, Early Morning, Birds Chirping 01 | 0ed08a81-52cd-4fc3-8339-cee668e2d862 | leise Stadt am Morgen, durchgehend |
| `stahlgross` | Metal, Impact, Large, Loud, Heavy | 43187c64-9296-460c-92da-548b6fcd4015 | Mast schlägt aufs Dach, Schelle |
| `stahlknarz` | Metal, Movement, Shipping Container, Drag, Creak, Squeak 01 | c1fbc703-c249-43f1-aa28-99b6f37eb150 | Funkmast knickt |
| `stahlplatte` | Metal, Crash & Debris, Plate, Piece, Drop | 3e0085c6-0235-4376-9b7b-eaa4efbdefae | Zifferblatt klirrt, Funkmast |
| `stammfall` | Wood, Impact, Logs, Drop, Wooden Pieces Dropping, Heavy Impact, Rattling 03 | 24f57c43-a3cb-4e67-8602-cd8e8ab93e0b | Holzbalken: Theater, Schule, Turmhelm |
| `steinschieben` | Rocks, Movement, Moving, Grinding, Size Large | e300b975-6ada-4875-a29b-e57a7f1fa95c | Stein mahlt auf Stein, bevor etwas fällt |
| `steinwand1` | Destruction, Collapse, Stone Wall Collapsing, Rumble, Heavy Debris, Cracking, Stones Rolling 01 | 6358c177-1c13-45d5-89fb-1c10baad8244 | Grundgeräusch Theater und Feuerwehr (Pegel aus der Physik) |
| `steinwand2` | Destruction, Collapse, Stone Wall Collapsing, Rumble, Heavy Debris, Cracking, Stones Rolling 02 | bf0a658b-de45-44b9-b23c-d40a0d2a70d8 | Grundgeräusch Schulwand und Polizei (Pegel aus der Physik) |
| `tauben1` | Wings, Bird, Pigeon, Wing Flaps, Fly Away | d2f66209-2248-4b73-b681-4c7f63d5d195 | Tauben flattern weg |
| `transporter3` | Vehicles, Truck Van & Suv, Van, Renault Master IV 2.3 DCI 165 Exterior, Stopping, Quick Drive Away | a94cd0a0-9901-4081-8a44-c17acaf32f5d | Dieselmotor des Rettungswagens |
| `wasserdruck` | Water, Spray, Hose, Spray, High, Pressure, On surface | 4e4362ea-2ab3-4cbc-9e2b-68a57f79dac0 | Wasserrohr spritzt |
| `whoosh` | Whoosh, vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | zwei sehr leise Kamerafahrten, Luft vor der Theaterfront |
| `zaehler2` | Mechanical, Relay, Long, Slow Stop, Number Counter 02 | 65a79474-409f-4f70-ac12-393055c34029 | Zählwerk der Lohnabrechnung |
| `ziegelfall` | Rocks, Impact, Bricks Falling On Concrete Ground | 9d321846-ec0a-4e8d-b3fd-614a49c62be7 | Mauern rasten am Ende des Rückwärtslaufs ein |
| `ziegelrollen` | Rocks, Crash & Debris, Stones, Brick, Flakes, Many Rolling Down | e8931190-99b3-41b4-b9c5-089f19def9d0 | Ziegel lösen sich |
| `ziegelwand` | Rocks, Crash & Debris, Bricks Wall, Small, Fall On Stone Wall, Impact, Paving Bricks | 05299c39-83ad-48c3-a235-2f5c7a2b7a83 | Ziegel brechen: Feuerwehr, Schule |
| `ziegelwurf` | Rocks, Crash & Debris, Bricks, Medium, Throw On Building Block Structure | a8b0fc1a-d1c3-4e51-845a-e9b5d8112867 | Ziegel prasseln: Schule |

Ebenfalls in `sfx/`, seit der Nachprüfung nicht mehr in der Mischung, weil sie in anderen Klängen untergingen: `brunnen`, `druckluft`, `mast1`, `mast2`, `mast3`, `muenzdose`, `platte2`, `stahlstoehnen`.

## Ablaufplan

Pegel in dB gegen das laute Zehntel der Stimme (lautestes 50-ms-Stück, 200 bis 14.000 Hz; bei `blockasphalt` und `beben1` über das ganze Band). Die Geräusche eines Einsturzes werden danach noch als Gruppe auf einen gemeinsamen Höchstpegel gebracht (Theaterfront +2 dB, damit keine Sprechpause lauter knallt als der Einstieg, Feuerwehr 0 dB, Schule und Rathaus −0,5 dB, Kreuzung und Rückwärtslauf −2 dB, Schulwand und Funkmast −3 dB, Theatersaal −3,5 dB). Während der Sprache liegt alles entsprechend tiefer.

| Zeit (s) | Bild | Datei | Pegel (dB) |
|---|---|---|---|
| 0,00 | … und klingt dort vorwärts leise aus | becken1 | -16.5 |
| 0,00 | Naht: Der Rückwärtslauf landet, tiefer weicher Schlag | blockasphalt | -3 |
| 0,00 | Münzen laufen durch das Schauglas, bis die Schelle abspringt | muenzglasroll2 | -21 |
| 0,00 | leise Stadt am Morgen mit Vögeln, durchgehend | stadtsummen | -29 |
| 0,79 | Schelle springt ab: harter Metallknall | riegel | -3 |
| 0,81 | … Netzbrummen sackt ab | neonaus | -9 |
| 0,81 | Das Rot erlischt: schwerer Schalter fällt | spotaus | -8 |
| 0,84 | Münzschwall schießt aus dem Rohr, nach rechts aus dem Bild | muenzhand1 | -7 |
| 1,27 | Säulenfront reißt ab: trockener Bruch | blockbruch | -9 |
| 1,30 | … Stein mahlt auf Stein, immer schneller | steinschieben | -7.5 |
| 2,60 | … Luft wird verdrängt | whoosh | -13 |
| 3,00 | Säulenfront schlägt auf (größter Aufschlag des Videos) | abriss | +0 |
| 3,03 | … Glas der Türen | fensterglas | -13 |
| 3,14 | … Säulentrommeln prallen nach | bloecke | -5 |
| 3,15 | … Schutt kommt zur Ruhe | schutt | -6.5 |
| 3,43 | Das heile Kassenhäuschen: winziges Ladenglöckchen, vom Luftzug angestoßen | ladenglocke1 | -10 |
| 5,33 | Kamera taucht zur Lohnabrechnung | whoosh | -21 |
| 7,93 | roter Strich durch die Lohnsteuer | filzstift1 | -12 |
| 8,34 | Zählwerk rollt (sehr leise) | zaehler2 | -23 |
| 8,36 | Tauben flattern weg | tauben1 | -18 |
| 9,05 | drei Münzsäulen setzen sich | muenzstapel | -17 |
| 9,27 | Netto-Rollen rasten ein: Hunderter, Zehner, Einer (3.796 steht) | riegel | -17 |
| 10,46 | Münzstand der Staatskasse rauscht ab, am schnellsten bei „die Staatskasse“ | muenzglasroll2 | -7 |
| 11,93 | … Münzen rutschen nach | muenzhand2 | -13 |
| 13,22 | Theatersaal bricht: Schutt folgt den Aufschlägen der Physik | steinwand1 | -7 |
| 13,36 | Kronleuchter schlägt auf | kristall | -6 |
| 13,58 | Holzbalken brechen | holzbohle | -8 |
| 14,48 | … Kupferblech scheppert | blechklapper | -8 |
| 14,48 | Balken fallen | stammfall | -4 |
| 15,36 | Dachstuhl stürzt in den Saal | bohlenfall | -6 |
| 15,90 | große Kupfertafel | blech1 | -6 |
| 16,88 | letzte Mauer des Bühnenturms | abriss | -5 |
| 19,18 | Schlauchturm löst sich: Ziegel reißen | ziegelwand | -13 |
| 19,23 | … neigt sich und mahlt | steinschieben | -11 |
| 20,45 | Trümmer der Halle folgen der Physik, tragen die Pause nach „Gemeinde“ | steinwand1 | -2 |
| 20,46 | Turm schlägt auf das Hallendach | abriss | +0 |
| 20,82 | Dach und Wände geben nach | abriss | -2 |
| 20,87 | … Hallentore: Glas | fensterglas | -11 |
| 21,28 | Mauerbrocken | blockbruch | -4 |
| 22,16 | Decke bricht in der Pause durch | abriss | -1 |
| 22,86 | letzte Brocken | schwersteine | -5 |
| 22,90 | Rettungswagen rollt aus dem Staub (Dieselmotor, leise) | transporter3 | -17.5 |
| 22,95 | … Schutt rieselt nach | schutt | -11 |
| 24,05 | … Räder rollen vom Bordstein | platte1 | -17 |
| 26,30 | … nächster Gang, am schnellsten auf der Querstraße | transporter3 | -20 |
| 28,02 | helles Netz leuchtet auf: weicher Schalter | spotaus | -15 |
| 28,04 | … Summen läuft hoch | neonan | -20 |
| 30,26 | … und am Krankenhaus über den Bordstein | platte1 | -17 |
| 31,90 | Müllwagen kippt die Tonne (Hydraulik) | muellheber | -21 |
| 34,20 | Blase „Folgen“ erscheint (sehr leise) | pop | -20 |
| 34,50 | Müllwagen fährt an und rollt auf die Kreuzung zu | muellwagen1 | -16.5 |
| 39,54 | Fahrbahn reißt | blockbruch | -6 |
| 39,60 | Schotter und Platten rutschen in den Schacht | schutt | -6 |
| 39,65 | Müllwagen: Vollbremsung, Druckluft | luftbremse2 | -11 |
| 39,67 | … Reifen blockieren | reifen1 | -17 |
| 39,94 | erste Platten brechen los | asphaltbloecke | -2 |
| 40,19 | Wasserrohr spritzt, wird schwächer | wasserdruck | -10 |
| 40,40 | Hauptsturz: Platten schlagen am Grund auf | abriss | +0 |
| 40,68 | Asphalt bricht nach | bloecke | -4 |
| 41,04 | schwere Platten | asphaltbloecke | -5 |
| 44,48 | Ziegel und Fenster fallen (Physik) | steinwand2 | -5 |
| 44,48 | Vorderwand löst sich | ziegelrollen | -12 |
| 45,36 | untere Reihen prallen auf | ziegelwand | -5 |
| 45,57 | … Klassenfenster splittern | fensterglas | -7 |
| 45,60 | Vorderwand schlägt auf den Schulhof | abriss | +0 |
| 46,30 | … Krümel, dann Ruhe in der Zeitlupe | rieseln1 | -16 |
| 49,44 | Mitte bricht ein, trägt die Pause nach „bezahlen“ (Physik) | massivwand | -4 |
| 49,74 | … Dachziegel | dachziegel | -7 |
| 50,25 | Decken brechen durch | stammfall | -5 |
| 50,75 | Mittelteil stürzt ein | abriss | +0 |
| 50,94 | Funkmast knickt ächzend | stahlknarz | -9 |
| 51,21 | Dachstuhl folgt | abriss | -2.5 |
| 51,79 | letzte Dachziegel | ziegelwurf | -4 |
| 52,01 | Front reißt auf (Physik) | steinwand2 | -8 |
| 52,06 | Mast schlägt aufs Dach der Polizei | stahlgross | +0 |
| 52,46 | Dachkante bricht | bloecke | -7 |
| 53,59 | Uhrturm sackt weg: Stein mahlt | steinschieben | -12 |
| 54,17 | Rathaus bricht, trägt die Pause nach „zusammen“ (Physik) | einsturz3 | -4 |
| 54,67 | Balkon und Arkaden brechen | abriss | -4 |
| 54,74 | hinten links bricht die Polizei nach | steinwand2 | -9 |
| 55,35 | Zifferblatt schlägt auf den Platz, der Turm trifft auf | abriss | +0 |
| 55,35 | … Zifferblatt klirrt | stahlplatte | -12 |
| 55,91 | Glockengeschoss schlägt in der Pause auf | abriss | -4 |
| 55,97 | Turmglocke schlägt beim Aufprall an | glocke1 | +2 |
| 56,11 | Turmhelm: Balken | stammfall | -5 |
| 56,57 | … Schutt kommt zur Ruhe | schutt | -11 |
| 57,20 | Kamera fährt zurück zur Staatskasse | whoosh | -21 |
| 58,79 | die letzten Münzen laufen ab, das Rauschen wird dünner | muenzglasroll2 | -11 |
| 60,96 | letzte Münzen kreiseln aus und liegen still, bevor der Rücklauf beginnt | muenzkreisel1 | -7 |
| 63,39 | Rathaus setzt sich zusammen (umgedrehte Trümmer, Physik rückwärts) | einsturz3 | -6 |
| 63,63 | Münzen strömen zurück in den Glaszylinder | muenzglasroll2 | -13 |
| 63,71 | Polizei setzt sich zusammen (umgedrehte Trümmer, Physik rückwärts) | steinwand2 | -8 |
| 63,87 | Schule setzt sich zusammen (umgedrehte Trümmer, Physik rückwärts) | massivwand | -6 |
| 63,89 | Das Rot kehrt zurück: Summen läuft hoch | neonan | -17 |
| 65,39 | … Säulenfront richtet sich auf | abriss | -3 |
| 65,45 | … Uhrturm steigt | abriss | -4 |
| 65,64 | Beckenschwung, mündet genau in den Anfang | becken1 | -7.5 |
| 65,82 | … Schlauchturm richtet sich auf | abriss | -5 |
| 66,05 | … Funkmast schnellt hoch | stahlgross | -8 |
| 66,21 | … Ziegelwand klappt zurück | abriss | -4 |
| 66,26 | Schelle sitzt wieder am Rohr | riegel | -14 |
| 66,57 | Mauern rasten ein | ziegelfall | -15 |
