# Geräusche „Geheime Zeichen auf der Straße“ (Nachtfahrt im Regen)

Stand: 25.12.2026. Mischung mit `python zeichen/audio_zeichen.py` (mit `-v` samt Prüfwerten und Ablaufplan). Vorher `node zeichen/ereignisse.mjs` (Bewegungen der Stationen) und `node zeichen/fahrt.mjs` (Tempo der Kamera) starten. Ausgabe `mix_zeichen_music.flac` (mit Musik) und `mix_zeichen_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.037.091 Samples (63,273 s = 29 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1,5 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife.

**Zeiten:** Das Skript hat einen eigenen Plan aus den Wortzeiten in `src/zeit.js` (`PLANUNG`). Meldet eine Station in `ereignisse.json` dieselbe Klangart, gelten ihre Zeiten, Seiten und Stärken statt des Plans. Welche Wörter der Stationen zu welchem Klang gehören, steht in `WOERTER`. Unbekannte Wörter bleiben stumm und werden gemeldet, Einträge ohne Zeit übersprungen. Einzelne Klänge lassen sich mit `AUS` abschalten, zum Beispiel `{(5, 'ticken')}`. Bei Schranke und Eisendeckel sitzt der Schlag am Ende der Bewegung (`bis`), sonst gilt `t`.

**Klangwelt:** Leiser Regen und Reifen auf nasser Straße liegen als Bett unter dem ganzen Video, auch über der Naht. Das Leitgeräusch ist das Vorbeifahr-Rauschen auf jedem schnellen Stück zwischen den Stationen; Lage und Stärke folgen dem wirklichen Tempo der Kamera aus `fahrt.json`. Der Einstieg ist kräftig (Diesel, Druckluftbremse, Klacken und tiefer Schlag beim X), danach wird es ruhiger. Der Diesel schwillt am Schluss an und läuft ohne Lücke über die Naht.

**Der Ring bleibt unbeantwortet** (Wunsch des Nutzers): Es gibt kein Geräusch, das die Lösung verrät, also auch kein Ausschalten der Laterne. Zu hören sind nur ein angeriebenes Weinglas, wenn der Scheinwerfer trifft, ein leises Glasklingen beim Fragezeichen und ein Tipp-Klick auf „Kommentare“. Beim zweiten Ring kehrt derselbe Klang wieder, und in „Das verrate ich dir nicht“ setzt der Bassschlag der Musik aus.

**Musik:** „Displaced“ (Robert Ruth, Epidemic Sound, 110 BPM, ID 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9, Datei `ohnesteuern/sfx/musik.48k.wav`), taktgenau gesetzt (Takte ab 0 gezählt): 20 bis 23 ohne Bassschlag unter dem Laster, 24 bis 30 mit Schlag ab 8,73 s („Fünf Zeichen kommen noch“), Takt 39 zweimal als Atempause von 24,0 bis 28,4 s (Ring), danach 40 bis 55. Über 250 Hz liegt die Musik 22 dB unter der Stimme, der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ausweichen um bis zu 5 dB.

**Stimme und Mischung:** Die Geräusche weichen der Stimme nur im Sprachband (500 bis 4000 Hz) Wort für Wort aus und kommen in jeder Pause sofort zurück. Ein Hauch Raum (0,5 s, 19 dB leiser) verbindet die trocken aufgenommenen Geräusche. Die Stimme wird unverändert ab t = 0 übernommen. In `voice/stimme.flac` beginnt das erste Wort „Diesen“ allerdings schon rund 90 ms vor der Naht. In der Schleife ist es vollständig, beim allerersten Abspielen fehlt das „D“. `python zeichen/audio_zeichen.py --anlaut 0.1` rückt nur den ersten Satz um 0,1 s nach hinten und behebt das; Voreinstellung ist aus.

**Alle Geräusche sind Aufnahmen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Eine Angabe zu KI-Klängen liefert die Schnittstelle nicht. Gestaltete Klänge der Bibliothek sind `licht1`, `pop`, `whoosh` und nach dem Titel vermutlich auch `knall2` und `knall4`. Die Dateien liegen nur lokal in `zeichen/sfx/` und `ohnesteuern/sfx/` (`<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Einsatz |
|---|---|---|---|
| `ampel1` | Metal, Misc, Traffic Lights, Pedestrian Crossing, Isolated Clicks, Distant Traffic, Rhythmical 01 Contact Mic | 5f0f62a3-f385-4705-a8db-cead6c5f47f1 | Ampel tickt: langsam bei Rot, schnell bei Grün |
| `blink2` | Vehicles, Mechanism, Ford Mondeo 2014, Large, Family Car, Hazard Lights | e743a5b0-2977-4e69-a648-9d1941c1b2e1 | Warnblinker |
| `bogen4` | Electricity, Arc, Heavy Power, Impact, Movement 02 | bacb573b-1ca6-4f1c-be33-3a3ab16b785a | Körper des Lichtbogens |
| `bogen5` | Electricity, Sparks, Small Electric Sparks 02 | e53b9593-0d91-426e-a89f-22e6d804c70e | Knistern an der Oberleitung, Funken danach |
| `deckel2` | Metal, Movement, Manhole Cover, Close 01 | 771a17b1-c2c0-4146-a16d-fbb55200edc9 | Eisendeckel schlägt auf und schleift im Rahmen, Tankwand öffnet sich |
| `deckel3` | Metal, Movement, Manhole Cover, Close 02 | a38f7927-b110-4941-88f7-850e84877376 | Eisendeckel: Klang des Aufschlags |
| `deckel4` | Metal, Movement, Manhole Cover, Close 03 | e87d7930-fa3f-4ca0-8966-d1eacc5de2f4 | Eisendeckel löst sich aus dem Rahmen |
| `fahrt1` | Vehicles, Interior, Car, SUV, Driving, Internal, Road, 60 Kmh, Windows Open, Wet | e6c9213f-6f45-409b-aa68-56a1a14f33f1 | Bett: Reifen auf nasser Straße, folgt dem Tempo der Kamera |
| `fahrt3` | Vehicles, Interior, Car, SUV, Driving, Internal, Motorway, 100 Kmh, Windows Open, Wet | 3c6025e4-f357-42a8-9633-0d3688b9430e | Vorbeifahr-Rauschen, Luft bei Lichtstreifen und Kamerabewegungen |
| `flack1` | Electricity, Buzz & Hum, Flickering Neon Light | 41f45a4d-ae2c-4260-842b-f6338714ae0d | Säulenlichter flackern |
| `frei1` | Communications, Telephone, Telephone Ringback Tone | 4e1ad1fe-9348-4b06-8db8-592d3e566e50 | Freizeichen der Notrufsäule (425 Hz, wie in Deutschland) |
| `gatter` | Doors, Dungeon, Gate, Metal Latch, Close, Hard | 09931921-93e5-4b28-ac81-562220be64ec | metallisches Klacken des X |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | Fragezeichen am Ring, Glanz auf den Lichtklicks (g-Moll-Pentatonik aufsteigend) |
| `glas2` | Glasses, Wine, Crystal, Hit Together 05 | 478019f4-5fa1-4256-9400-ae4d165438d7 | Fragezeichen am Ring |
| `glas3` | Glass, Tonal, Finger Rub Around Wine Glass, Creating Whine Tone 01 | 74fb7164-76e9-44e8-866a-c45b1edb1d0c | angeriebenes Weinglas: Scheinwerfer trifft den Ring, bleibt offen stehen |
| `klappe1` | Doors, Cabinet, Mailbox, Metal, Close, Locking | c85cedb4-3d9e-40ed-be74-243dd3a744f5 | Klappe der Notrufsäule, Kupplung am Strahlrohr |
| `klappe2` | Objects, Household, Metal Garbage Can, Lid Open 02 | f5ddf478-78e5-405f-a2f7-367803197c4b | Klappe der Notrufsäule, Strahlrohr, Metall |
| `knall2` | Shock, Impact, Short 02 | bc433feb-4fc8-4816-8467-2654676f6930 | Lichtbogen: der Knall |
| `knall4` | Shock, Impact, Short 03 | 9cd4d4b4-2919-41ea-bcc5-80b0695952dc | Lichtbogen: zweiter Überschlag |
| `laeut5` | Trains, Diesel, Railway, Crossing Bell, Alarm, Barrier, Passby 02 | f925d7bc-4b70-461d-89a2-e6a2a8fa43ff | Läutewerk am Bahnübergang (nur der ruhige Anfang) |
| `laster2` | Vehicles, Truck Van & Suv, Diesel Truck, Exterior, Arrival, High Rpm | 354013ad-2ef1-40b1-a664-d4df27d72c7b | Diesel des Tanklasters, helle Lage |
| `laster3` | Vehicles, Truck Van & Suv, Diesel Truck, Arrive, Pass By 02 | 63f07299-51a7-4daf-9c09-bfc0bb26fd9b | Diesel des Tanklasters, tiefe Lage |
| `laster4` | Vehicles, Freight, Truck, Semi, Volvo, Drive By, Stop, Back Up, Idle, Wet Road | 1d710404-0799-4139-a85d-a95b984e848b | Leerlauf des stehenden Lasters |
| `laster6` | Vehicles, Generic By, Truck, Pass By, Fast Speed, Wet Road | 53f1f003-24f2-4c9b-ace4-fb573f708a0c | Reifen und Gischt des Lasters |
| `licht1` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | Schild oder Ring leuchtet auf (tiefer, weicher Lichtschlag) |
| `luft1` | Air, Burst, Bus, Air Brake, Compressor, No Engine | fdc50c55-dd99-40c2-ba8d-5c496c61c265 | Druckluftbremse beim Bremsen und Ablüften |
| `luft2` | Air, Burst, Bus, Air Brake, Switch, Compressor 01 | 562704cc-d445-40ff-bb57-69f2363a4cf3 | Bremse lüftet im Stand ab |
| `mass1` | Tools, Hand, Tape Meter, Retractable, Pull Out, Measure | 2817220f-f414-4b9a-9495-e2d85d3e8ac0 | Maßband rattert |
| `mass5` | Tools, Hand, Tape Measure, Metal, Pull | 0ae7e093-7b02-4a6d-8c79-dec04bf1ecd0 | Maßband läuft aus |
| `mass6` | Tape Measure, Pull Short Length Out 03 | 4def7362-9063-4d53-bade-d0f78d70e715 | Maßband rastet ein |
| `motor1` | Motors, Servo, Electrical Servo, Spin 21 | a0875f42-4152-42b0-8309-1e4268edadfa | Schrankenantrieb (stark tiefer gestimmt, sehr leise) |
| `regen1` | Rain, Concrete, Light Rain, On Cement, Light Wind | 0e00ba89-843d-40d7-b014-00cb41f02e9b | Bett: leiser Regen über das ganze Video |
| `schalt1` | Mechanical, Switch, Light Switch, Turn On, Off, Apartment 13 | 5285a5df-aa6f-490b-b2bc-2bf87ea70253 | Lichtklick |
| `schalt2` | Mechanical, Switch, Light Switch, On, Off | 2b2e2214-2f82-4614-a840-75eb7bff59b7 | Lichtklick |
| `schalt3` | Mechanical, Switch, Light Switch, Garage, Reverb | 37db4c84-43d9-4a14-bdf6-217d8525be97 | Klacken des X |
| `schalt4` | Mechanical, Switch, Light Switch, Warehouse, Flick, Reverb | e1f7e5f9-8123-4a33-bd62-f05c587c7d2d | Raum hinter dem ersten und letzten Säulen-Relais |
| `schalt5` | Mechanical, Switch, Light Switch, Old, Rotary | 42f7f2be-2ee9-48d6-a4cf-f95a9ea0d227 | Relais der ausgehenden Säulenlichter, Lichthupe |
| `schalt6` | Mechanical, Switch, Light Switch, Flick, Slight Distance x4 | 7da6e97a-bde4-43f3-beb3-648a29b65b07 | Lichtklick |
| `schlag1` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Deep Thud, Sanken 02 | 0e98f18f-de53-4029-b188-163575817bc7 | tiefer Schlag unter X, Lichtbogen und Eisendeckel |
| `schlag2` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Bouncing, Deep Thud, Sanken | 12d0b47e-5a95-4c69-b8af-86afaf59b94e | kleiner Metallschlag: Bremse, Schranke, Taste, Schritte |
| `stock1` | Footsteps, Human, Walking With Sticks | 166ab5ec-8c32-4905-82ce-a935ede6d882 | Langstock, Schlauch am Strahlrohr |
| `summ2` | Electricity, Buzz & Hum, Power Tower 02 | 65463ef0-a005-4c9a-b82f-4cac9ec87878 | Oberleitung summt (50 Hz und Obertöne) |
| `taste1` | Mechanical, Click, Button, Press, Analog, Plastic | ac43ef87-82ec-4f19-a6b9-fb8eacae70f3 | Tastendruck an Ampel und Notrufsäule |
| `taste2` | Mechanical, Click, Button, Press, Old, Metallic | 68d882b0-6281-48ea-941e-ef45c3272e9d | Tropfen trifft auf Metall |
| `tor1` | Doors, Gate, Metal, Large, Soft, Rattle | 9194141f-4034-4792-b8bd-8a7023c545c5 | Schranke liegt auf, Schranke öffnet, Tankwand |
| `vib2` | Communications, Cellphone, Apple IPhone XR Mobile Cell Phone Vibration | 5db5c14f-a2e1-4bb9-a7c6-5190bf9ec144 | Vibration des Pfeils (tief) |
| `vib3` | Communications, Cellphone, Xiaomi Redmi 9C Mobile Cell Phone Vibration | 87aa8f9c-d548-4a7f-a304-01ea20cb2857 | Vibration des Pfeils (rau) |
| `vorbei5` | Ambience, Traffic, Wet Road, Pass, 60 Kmh, Main Road, Not Busy | 3913efca-a135-4e5a-8556-1888fddfafce | Vorbeifahr-Rauschen (vier Aufnahmestellen) |
| `vorbei7` | Ambience, Traffic, Motorway, Passing, Wet Roads, Spray | 686edb5b-78bb-475c-a8c2-15aa3891d6bc | Vorbeifahr-Rauschen (vier Aufnahmestellen) |
| `zisch5` | Water, Steam, Sizzle, Drip On Hot Iron 03 | d187801b-2b30-4485-908e-2267d884ec25 | Wasserdampf nach dem Tropfen |
| `zisch7` | Water, Steam, Sizzle, Drip On Hot Iron 04 | 60b749dc-7a47-4a94-ad38-9200ac37bb52 | Tropfen zischt auf |
| `zug1` | Trains, High Speed, Exterior, Pass By, Intercity Passenger, Fast, Close Distance 02 | d2c9ea1c-c661-4bc9-bd04-63cc691a8b81 | Zug fährt durch |
| `zug3` | Trains, Misc, Pass By, Fast | 52bfa096-c80f-4055-85b4-9a8b483c8dfb | Zug, tiefes Grollen |
| `clicks` | vom Nutzer geliefert (`paket-test/sfx_epidemic/clicks.mp3`) | – | Tipp-Klick auf „Kommentare“ |
| `whoosh` | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | Luft im Vorbeifahren, kurzer Anlauf vor dem X, Kamerabewegungen |
| `kristall` | Glass, Break, Wine Glass Smash | 52bbbb22-84c6-4f3f-8f96-743d6899893b | heller Anriss des Lichtbogens (aus `ohnesteuern/sfx/`) |
| `luftbremse2` | Vehicles, Emergency, FAP 13 1962, Fire Truck, Air Brake | a1a8c449-e500-4144-af9d-04bc84f105a9 | Bremsen reiben, bis der Laster steht (aus `ohnesteuern/sfx/`) |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | Blase „Folgen“, sehr leise (aus `ohnesteuern/sfx/`) |
| `wasserdruck` | Water, Spray, Hose, Spray, High, Pressure, On surface | 4e4362ea-2ab3-4cbc-9e2b-68a57f79dac0 | Wasser rauscht im Rohr zum Hydranten (aus `ohnesteuern/sfx/`) |

Geladen, aber nicht verwendet: `ampel2`, `ampel3`, `blink1`, `blink3`, `bogen1`, `bogen2`, `bogen3`, `deckel1`, `fahrt2`, `flack2`, `glas4`, `knall1`, `knall3`, `laeut1`, `laeut2`, `laeut3`, `laeut4`, `laster1`, `laster5`, `laster7`, `luft3`, `mass2`, `mass3`, `mass4`, `mass7`, `regen2`, `regen3`, `relais1`, `relais2`, `summ1`, `summ3`, `taste3`, `taste4`, `tor2`, `vib1`, `vorbei1`, `vorbei2`, `vorbei3`, `vorbei4`, `vorbei6`, `zisch1`, `zisch2`, `zisch3`, `zisch4`, `zisch6`, `zug2`, `zug4`.

## Ablaufplan

Pegel in dB gegen das laute Zehntel der Stimme (lautestes 50-ms-Stück, vor dem Ausweichen im Sprachband). Der Plan wird bei `audio_zeichen.py -v` neu geschrieben.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,00 | Schwerer Diesel rollt heran und bremst, über die Naht hinweg | `laster3` `laster2` `laster6` | -3.5 |
| 0,06 | Druckluftbremse zischt: Der Laster bremst | `luft1` `luftbremse2` `schlag2` | -8.0 |
| 0,10 | Lichthupe: zweimal Relais | `schalt5` `licht1` | -13.2 |
| 0,16 | Schild leuchtet auf („leuchtet im Scheinwerfer auf“) | `licht1` `fahrt3` | -23.0 |
| 0,98 | Feuerwehrfigur hebt das Strahlrohr | `klappe2` `stock1` `klappe1` | -11.0 |
| 1,35 | … Bremsen reiben, bis er steht | `luftbremse2` | -11.0 |
| 1,90 | … Leerlauf, solange der Laster im Bild steht | `laster4` | -22.0 |
| 2,40 | Wasser rauscht im Rohr | `wasserdruck` | -19.2 |
| 2,41 | … steht: Bremse lüftet ab | `luft2` `luft1` `schlag2` | -9.5 |
| 2,46 | Das X springt vor: Klacken und tiefer Schlag | `gatter` `schlag1` `schalt3` `licht1` `whoosh` | +0.0 |
| 2,75 | Feuerwehrfigur hebt das Strahlrohr | `klappe2` `stock1` `klappe1` | -13.2 |
| 3,12 | Schritte | `schlag2` | -30.0 |
| 5,87 | Tankwand öffnet sich | `deckel2` `tor1` | -15.5 |
| 7,56 | Tropfen zischt auf dem Metall | `zisch7` `zisch5` `taste2` | -12.5 |
| 8,31 | Kamera gleitet: Hauch Luft („Kamera steigt“) | `fahrt3` `whoosh` | -22.0 |
| 9,03 | Lichtklick, Zeichen der Leiste | `schalt6` `glas1` | -21.0 |
| 9,21 | Lichtklick, Zeichen der Leiste | `schalt6` `glas1` | -21.0 |
| 9,44 | Lichtklick, Zeichen der Leiste | `schalt2` `glas1` | -21.0 |
| 9,63 | Lichtklick, Zeichen der Leiste | `schalt1` `glas1` | -21.0 |
| 10,31 | Lichtklick, Zeichen der Leiste | `schalt1` `glas1` | -16.5 |
| 11,78 | Schnelles Stück zur nächsten Station: Reifen rauschen vorbei (42 m/s) | `vorbei5` `fahrt3` `whoosh` | -9.8 |
| 12,40 | Läutewerk | `laeut5` | -18.0 |
| 12,82 | Schranke senkt sich und liegt auf | `motor1` `tor1` `schlag2` | -15.0 |
| 14,31 | Schild leuchtet auf („aufleuchten“) | `licht1` `fahrt3` | -20.0 |
| 14,95 | Oberleitung summt | `summ2` `bogen5` | -22.6 |
| 17,31 | Oberleitung summt | `summ2` `bogen5` | -19.5 |
| 19,50 | Lichtbogen springt über: Knall | `knall2` `kristall` `schlag1` `bogen4` `knall4` | -1.5 |
| 20,06 | Funken knistern nach | `bogen5` | -23.0 |
| 20,20 | Zug fährt durch | `zug1` `zug3` | -7.0 |
| 21,34 | Schranke öffnet | `tor1` `motor1` | -24.0 |
| 21,76 | Schnelles Stück zur nächsten Station: Reifen rauschen vorbei (86 m/s) | `vorbei7` `fahrt3` `whoosh` | -8.5 |
| 24,01 | Scheinwerfer trifft den Ring (Klang bleibt offen) | `licht1` `fahrt3` `glas3` | -18.0 |
| 25,05 | Fragezeichen: Glasklingen | `glas1` `glas2` | -18.0 |
| 26,33 | Tipp-Klick „Kommentare“ | `clicks` | -19.5 |
| 26,89 | Tipp-Klick „Kommentare“ | `clicks` | -22.6 |
| 27,45 | Tipp-Klick „Kommentare“ | `clicks` | -20.6 |
| 29,08 | Schnelles Stück zur nächsten Station: Reifen rauschen vorbei (15 m/s) | `vorbei5` `fahrt3` `whoosh` | -14.3 |
| 30,22 | Schild leuchtet auf („Schild strahlt auf“) | `licht1` `fahrt3` | -21.0 |
| 31,06 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -20.0 |
| 32,20 | Schild leuchtet auf („T und Zahlen leuchten nacheinander auf“) | `licht1` `fahrt3` | -24.0 |
| 33,36 | Maßband rattert | `mass1` `mass5` `mass6` | -12.5 |
| 34,24 | Wasser rauscht im Rohr | `wasserdruck` | -24.0 |
| 34,49 | Schwerer Eisendeckel | `deckel3` `deckel2` `schlag1` `deckel4` | -6.0 |
| 35,09 | Schnelles Stück zur nächsten Station: Reifen rauschen vorbei (48 m/s) | `vorbei7` `fahrt3` `whoosh` | -9.2 |
| 35,88 | Ampel tickt langsam (Rot) | `ampel1` | -24.0 |
| 37,64 | Tastendruck | `taste1` `schlag2` | -12.0 |
| 37,84 | … Taste springt zurück | `taste1` | -23.0 |
| 38,34 | Tastendruck | `taste1` `schlag2` | -12.0 |
| 38,54 | … Taste springt zurück | `taste1` | -23.0 |
| 39,45 | Langstock („langstock_schritte“) | `stock1` `schlag2` | -23.2 |
| 40,68 | Kamera gleitet: Hauch Luft („kamera_taucht“) | `fahrt3` `whoosh` | -21.2 |
| 42,41 | Licht läuft entlang („lichtstreifen“) | `licht1` `fahrt3` `whoosh` | -18.5 |
| 43,17 | Ampel tickt schnell (Grün) | `ampel1` | -20.0 |
| 43,17 | Pfeil vibriert | `vib2` `vib3` | -13.0 |
| 43,50 | Langstock („schritte_langstock“) | `stock1` `schlag2` | -23.5 |
| 44,47 | Schnelles Stück zur nächsten Station: Reifen rauschen vorbei (57 m/s) | `vorbei5` `fahrt3` `whoosh` | -8.5 |
| 46,53 | Schild leuchtet auf („aufleuchten“) | `licht1` `fahrt3` | -21.0 |
| 46,95 | Licht läuft entlang („lichtimpuls“) | `licht1` `fahrt3` `whoosh` | -18.0 |
| 47,52 | Klick („tick“) | `schalt6` | -24.6 |
| 47,72 | Warnblinker | `blink2` | -29.2 |
| 47,98 | Klick („tick“) | `schalt6` | -25.6 |
| 48,95 | Schild leuchtet auf („aufleuchten“) | `licht1` `fahrt3` | -22.5 |
| 50,72 | Klappe | `klappe2` `klappe1` | -19.2 |
| 50,88 | Auto fährt vorbei („auto vorbei“) | `vorbei7` | -26.0 |
| 51,73 | Tastendruck | `taste1` `schlag2` | -12.5 |
| 51,91 | Freizeichen (425 Hz wie in Deutschland) | `frei1` | -21.0 |
| 52,51 | Schnelles Stück zur nächsten Station: Reifen rauschen vorbei (53 m/s) | `vorbei7` `fahrt3` `whoosh` | -8.8 |
| 54,48 | Säulenlicht geht aus: Relais | `schalt5` `schalt4` | -24.0 |
| 54,64 | Säulenlicht geht aus: Relais | `schalt5` | -25.3 |
| 54,95 | Säulenlicht geht aus: Relais | `schalt5` `schalt4` | -21.0 |
| 56,34 | Lichter flackern | `flack1` | -22.0 |
| 57,16 | Lichter flackern | `flack1` | -21.0 |
| 57,72 | Kamera gleitet: Hauch Luft („fahrt“) | `fahrt3` `whoosh` | -23.0 |
| 59,48 | Scheinwerfer trifft den Ring (Klang bleibt offen) | `licht1` `fahrt3` `glas3` | -17.0 |
| 59,53 | Fragezeichen: Glasklingen | `glas1` `glas2` | -18.0 |
| 61,01 | Schnelles Stück zur nächsten Station: Reifen rauschen vorbei (12 m/s) | `vorbei5` `fahrt3` `whoosh` | -15.4 |
<!-- Plan Ende -->
