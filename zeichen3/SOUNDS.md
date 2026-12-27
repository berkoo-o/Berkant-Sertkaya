# Geräusche „Kennst du alle 6 Zeichen?“, zweite Nachtfahrt

Stand: 27.12.2026. Mischung mit `python zeichen3/audio_zeichen3.py -v` (rund eine Minute, mit Prüfwerten und Ablaufplan). Ausgabe `mix_zeichen3_music.flac` (mit Musik) und `mix_zeichen3_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 2.722.909 Samples (56,727 s = 26 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1 dBTP. Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter.

**Noch nicht angehört:** Ausgewählt und eingepasst wurden die Aufnahmen nach Spektrum und Pegelverlauf. Vor dem Rendern muss sie jemand mit dem Bild zusammen anhören, am besten auf dem Handy.

**Zeiten aus dem Film:** Liegt `ereignisse.json` im Ordner (`window.EREIGNISSE` aus `video.html`, Form `[{station, t, bis, art, x, staerke}]`, Station als Nummer ab 1 oder als Name), gelten diese Zeiten. Meldet eine Station eine Klangart, ersetzt sie die geplanten Einträge dieser Art, sonst bleibt der eigene Plan aus Wortzeiten, `strecke.js` und den Modulen (`PLANUNG`, Stand 27.12.2026). Welche Wörter zu welchem Klang gehören, steht in `WOERTER`; Unbekanntes bleibt stumm und wird gemeldet. Bei Vorbeifahrten zählt der nächste Punkt: aus „dicht bei 14,3“ im Wort, aus dem Feld `nah`, bei langen Ereignissen aus `NAH` (von Hand aus den Kamerastützen gerechnet), sonst aus der Mitte des Ereignisses. `fahrt.json` (`{dt, v}` in m/s) steuert, wenn vorhanden, die Lautstärke der Reifen im Bett. `--liste` zeigt nur die Zuordnung, `--ereignisse <datei> --ziel <ordner>` macht einen Probelauf, `AUS` schaltet einzelne Klänge ab.

**Klangwelt:** Regen, nasse Straße und Wind liegen leise unter dem ganzen Video. An der Brücke kommen Regen auf Stahl und der Fluss dazu, im Nebel wird alles dumpf, an der Baustelle laufen ein Aggregat und eine Rundumleuchte. Der Einstieg ist der kräftigste Teil: Der Panzer ist schon unter dem letzten Satz zu hören, schwillt über die Naht an und zieht bei 3,55 s in der Sprechpause an uns vorbei. Danach wird es ruhiger. Weitere Höhepunkte liegen in den Pausen: Überholen (25,1 s), rotes Auto (31,6 s) und Druckluft samt Schwung am Laster vorbei nach der Schlussfrage (52,0 bis 53,5 s).

**Das A bleibt unbeantwortet:** Beim A erklingen nur derselbe weiche Lichtschlag wie bei jedem Zeichen und ein leises Glasklingen zum Fragezeichen. Nichts deutet auf die Ladung hin. Kein Aufprall und kein Reifenquietschen beim Reh.

**Musik:** „Displaced“ (Robert Ruth, 110 BPM), benutzt wird die Stereo-Fassung `ohnesteuern/sfx/musik.48k.wav`, inhaltsgleich mit `gruene/sfx/music_displaced.48k.wav` (Mono). Takte ab 0 gezählt: 24 bis 29 mit Bassschlag ab dem ersten Bild, 20 bis 23 ohne Schlag im Nebel (13,09 s), 40 auf „das A“ (21,82 s), 21 als Atempause (24,0 s), 42 bis 44, 21 und 22 ohne Schlag beim Reh (32,73 s), 47 bis 52 mit Schlag ab der Baustelle (37,09 s), 21 bis 23 ohne Schlag ab der Schlussfrage (50,18 s). 23 auf 24 läuft im Original genauso weiter. Sub-Bass 8 dB abgesenkt, über 250 Hz 22 dB unter der Stimme, Ausweichen bis 5 dB.

**Stimme und Mischung:** Tempo und Pausen der Stimme sind unverändert. Bearbeitet ist nur der Klang: dieselbe leichte Entzerrung wie in Teil 1, und die lautesten 1,5 % der Spitzen (vor allem „An der Baustelle“) sind um bis zu 3,2 dB zurückgenommen, damit der Begrenzer dort nicht pumpt. Die Geräusche weichen der Stimme im Sprachband (500 bis 4000 Hz) Wort für Wort aus: im ersten Satz auf 7 dB Abstand, solange der Panzer nah ist auf 8,5 dB, sonst auf 11 dB.

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Eine Angabe zu KI-Klängen liefert die Schnittstelle nicht. Gestaltete Klänge der Bibliothek sind `licht1`, `schein4`, `pop` und `whoosh`, vermutlich auch `beben1` und `stahlbeben1`. Die Dateien liegen nur lokal in `<ordner>/sfx/<name>.48k.wav` und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `aufbau1` | Suspension, Utility Trailer, Bouncing, Rattling, Sanken 02 | 5b41e16d-94a0-4251-9ccd-884b377b5a16 | `zeichen3` | Aufbau klappert, setzt sich beim Halten |
| `autonass1` | Generic By, Car Pass, Volvo, Diesel, Fast Speed, Wet Road | 1b5acbfc-6a1d-42c3-8ed8-a6a75dbafbaa | `zeichen3` | rotes Auto zieht vorbei, beschleunigt davon |
| `autonass3` | Car Passing By, Wet, Wide | 47fd9802-72a8-4552-8052-01fef94f6f1c | `zeichen3` | Wagen im Nebel, Zischen beim roten Auto |
| `autonass4` | Car Pass, Slow, Wet Road, Tire Grit | 315f8187-27c1-4b73-94f4-1d412746f84e | `zeichen3` | Motor des Wagens im Nebel, rotes Auto rollt langsam vorbei |
| `balken4` | Metal, Impact, Heavy, Metal Pole | 9792b210-2223-4770-b17c-60868b1475bb | `nato` | helles Metall im Stahlschlag |
| `bau1` | Construction Site, Generator | c4d0bec4-d5f1-4009-8cdd-777e2d693fa0 | `zeichen3` | Bett: Aggregat der Baustelle |
| `beben1` | Natural Disaster, Earthquake, Impact, Crack 01 | 74acab9a-9e1b-45e0-91f4-13be88dbc991 | `ohnesteuern` | Boden bebt, wenn er neben uns ist |
| `blinker2` | BMW 530i, Turn Signal, Indicator, Interior 02 | 75b3442a-62a1-4a02-a86d-d07e48083298 | `zeichen3` | Relais der Blinker (rotes Auto, Laster), einzelne Ticks |
| `brems3` | Skid, Car Drifting, Skids, On Concrete, Wet Circuit, Exterior Perspective, Engines 01 | 50f92607-8301-43f2-b025-78dc487aabe3 | `zeichen3` | Reifen bremsen auf Wasser, ohne Pfeifen |
| `bruecke1` | Vehicles, Car, Cars Clacking Over Bridge 01 | 95b626b5-674b-4492-bc6f-d2f626615524 | `zeichen3` | Klacken der Brückentafeln, solange er auf dem Stahl ist |
| `busch1` | Animal, Foley Stage, Running Past Bush | 4ee8f348-9adb-4505-826c-fbf56ac826d3 | `zeichen3` | Reh bricht durchs Gebüsch |
| `busch2` | Rattling In A Bush 03 | 9a7a3127-42ac-44ea-b754-64b28d098aea | `zeichen3` | Reh hebt den Kopf, Gras |
| `busch3` | Leaves, Dried, Rustle, Movement, Hand | 5744fdc0-79f6-4824-9644-df12b59391a9 | `zeichen3` | Kamera streift durchs Gras |
| `decke1` | Cloth, Flap, Flap, Blanket, Whoosh | abbebdeb-4c88-494f-93cc-f8af838a84b6 | `nato` | Streifen fließen, Luftzug an den Baken |
| `fahrt1` | Vehicles, Interior, Car, SUV, Driving, Internal, Road, 60 Kmh, Windows Open, Wet | e6c9213f-6f45-409b-aa68-56a1a14f33f1 | `zeichen` | Bett: Reifen auf nasser Straße, folgt dem Tempo der Kamera |
| `fahrt3` | Vehicles, Interior, Car, SUV, Driving, Internal, Motorway, 100 Kmh, Windows Open, Wet | 3c6025e4-f357-42a8-9633-0d3688b9430e | `zeichen` | Luft bei Kamerawegen, Streifen und Nebelbank |
| `feder2` | Vehicles, Suspension, Car, Spring, Movement, Bounce, Metal, Creak | 12aa217e-7b22-471a-b45c-7de46270de94 | `nato` | Wagen nickt in die Federn |
| `flagge6` | Cloth, Flap, Flag, Sail, Flutter, Heavy, Hard | ec46098e-b3a9-4a7a-8802-e7388c911da8 | `nato` | Plane (nur wenn eine Station sie meldet) |
| `fluss1` | Water, Flow, Small Stream, Under Bridge, Gurgling | a7c327c4-d117-415f-921c-c64b03878ab4 | `zeichen3` | Bett: Fluss unter der Kamera |
| `gischt2` | Water, Spray, Hose, Spray, High, Pressure, On surface | 4e4362ea-2ab3-4cbc-9e2b-68a57f79dac0 | `nato` | Sprühnebel hinter dem Laster |
| `gischt3` | Water, Spray, Garden Sprinkler, Moving, Leafs, Stone Surface | fb0c65ed-0bf4-4881-88d1-72e54ce88caf | `nato` | feine Gischt an den Rädern |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | `zeichen` | Glastöne (g-Moll-Pentatonik) an den Zeichen, Fragezeichen |
| `glas3` | Glass, Tonal, Finger Rub Around Wine Glass, Creating Whine Tone 01 | 74fb7164-76e9-44e8-866a-c45b1edb1d0c | `zeichen` | blauer Reflektor schimmert |
| `heli5` | Aircraft, Helicopter, Chopper. Standing Still, Close, Loop | cf93bd14-0ad1-4e13-82d4-adeeb02c2d5c | `nato` | Rotorschlag |
| `heli9` | Helicopter, Pass Overhead | 066924f7-7ee6-487d-a7b8-e18a916421cb | `zeichen3` | Hubschrauber zieht über uns (Stelle 41,7 s) |
| `hoehenwind1` | Wind, General, Paragliding, Flight, Wing POV, Wind Blowing, Constant, Soft 01 | 01549fb1-f3bb-425d-bd9a-28af7421666b | `nato` | Abwind des Rotors |
| `huf1` | Horse, Run, Gallop, Concrete 01 | e7a5b08d-b866-4b49-bc8d-b516a3ac38af | `zeichen3` | Hufe auf Asphalt, höher gestimmt |
| `huf4` | Heavy Animals Running On Grass And Mud | 662f8aaf-9cd7-438a-af09-f4c994134614 | `zeichen3` | Tritte auf Gras, Körper der Hufe |
| `klick1` | Mechanical, Switch, Tiny, Toggle | b3e1b844-0ce9-469f-b4a7-26be3c830845 | `nato` | Warnleuchten |
| `laster3` | Vehicles, Truck Van & Suv, Diesel Truck, Arrive, Pass By 02 | 63f07299-51a7-4daf-9c09-bfc0bb26fd9b | `zeichen` | Diesel des Lasters |
| `laster4` | Vehicles, Freight, Truck, Semi, Volvo, Drive By, Stop, Back Up, Idle, Wet Road | 1d710404-0799-4139-a85d-a95b984e848b | `zeichen` | Laster nah an den Rädern, Leerlauf in der Bucht, Vorbeifahrt am stehenden Laster |
| `laster6` | Vehicles, Generic By, Truck, Pass By, Fast Speed, Wet Road | 53f1f003-24f2-4c9b-ace4-fb573f708a0c | `zeichen` | Reifen und Gischt des Lasters, Überholrauschen |
| `licht1` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | `zeichen` | weicher Lichtschlag, wenn ein Zeichen aufleuchtet |
| `luft1` | Air, Burst, Bus, Air Brake, Compressor, No Engine | fdc50c55-dd99-40c2-ba8d-5c496c61c265 | `zeichen` | Druckluftbremse |
| `luft2` | Air, Burst, Bus, Air Brake, Switch, Compressor 01 | 562704cc-d445-40ff-bb57-69f2363a4cf3 | `zeichen` | Druckluft, Nachzischen |
| `luftbremse2` | Vehicles, Emergency, FAP 13 1962, Fire Truck, Air Brake | a1a8c449-e500-4144-af9d-04bc84f105a9 | `ohnesteuern` | Bremsen reiben beim Ausrollen |
| `nacht1` | Ambience, Suburban, Night, Distant Traffic, Wash 04 | 66e1f6ae-eb35-4269-96e7-ff45eabdec79 | `zeichen3` | Bett: dumpfe Ferne im Nebel |
| `pfuetze1` | Water, Splash, Drop Stone Into Puddle | 8767698f-80d4-479b-ad30-c531edbe72be | `nato` | Spritzer unter den Hufen |
| `pfuetze3` | Audi Q5, Exterior, Slow Driving Away Through Water Puddle | 3d51e2a5-0a04-44e4-897e-4ea5a8861f2c | `zeichen3` | rotes Auto fährt an und davon |
| `plane1` | Tarpaulin, Flapping, Rolling, Heavy Wind | c9afc0fb-0a68-4df4-961d-3d7ee7c2676e | `zeichen3` | Plane, feine Lage (nur wenn eine Station sie meldet) |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | `ohnesteuern` | Blase „Folgen“ |
| `pzkette2` | Vehicles, Military, Tank, BMP 1, 35, Exterior, Slow Movement, Stop, Tracks | 97954329-1538-45c9-926d-e08332add5e3 | `nato` | Kettenrasseln unter dem Panzer |
| `pzvorbei1` | Vehicles, Military, Tank, MTLB, 02 Movement, Exterior, Pass By Static 01 | 234f6eee-9980-4ae1-ab33-9e16996b8fe9 | `nato` | Panzer rollt heran und vorbei (Stelle 42,2 s) |
| `regen1` | Rain, Concrete, Light Rain, On Cement, Light Wind | 0e00ba89-843d-40d7-b014-00cb41f02e9b | `zeichen` | Bett: Regen, ganzes Video |
| `regenstahl1` | Rain, Metal, Rain, On Metal, Isolated | 506c7aab-84d2-410a-9800-08ebfcb37703 | `zeichen3` | Bett: Regen auf Stahl, nur an der Brücke |
| `rundum2` | John Deere 1065 1981 Combine Harvester Rotating Light | 56351a04-556c-44d9-9954-95684380a962 | `zeichen3` | Bett: Rundumleuchte, dreht hörbar |
| `schalt1` | Mechanical, Switch, Light Switch, Turn On, Off, Apartment 13 | 5285a5df-aa6f-490b-b2bc-2bf87ea70253 | `zeichen` | Lichtpunkte |
| `schalt2` | Mechanical, Switch, Light Switch, On, Off | 2b2e2214-2f82-4614-a840-75eb7bff59b7 | `zeichen` | Lichtpunkte |
| `schalt5` | Mechanical, Switch, Light Switch, Old, Rotary | 42f7f2be-2ee9-48d6-a4cf-f95a9ea0d227 | `zeichen` | Suchlicht: Relais, Sprung von Pfahl zu Pfahl |
| `schalt6` | Mechanical, Switch, Light Switch, Flick, Slight Distance x4 | 7da6e97a-bde4-43f3-beb3-648a29b65b07 | `zeichen` | Lichtpunkte, Leitpfosten |
| `schein4` | Switch, Designed, Big Metal Switch, Lever, Spotlight, Reverberant | 0287b3d1-94cd-4bf1-a8db-cecc45c899d8 | `zeichen3` | Suchlicht geht an: Hebel |
| `schlag1` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Deep Thud, Sanken 02 | 0e98f18f-de53-4029-b188-163575817bc7 | `zeichen` | tiefer Schlag der Ketten auf den Stahl |
| `schlag2` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Bouncing, Deep Thud, Sanken | 12d0b47e-5a95-4c69-b8af-86afaf59b94e | `zeichen` | zweiter Stahlschlag, dumpfer Schlag der Feststellbremse |
| `stahlbeben1` | Natural Disaster, Earthquake, Metal Rattle, Resonation, Low Bass, Deep, Vibration, Rumble 02 | e4f37dcb-3b89-4124-91f9-c1f1783ae839 | `zeichen3` | Dröhnen der Brücke |
| `stahlgross` | Metal, Impact, Large, Loud, Heavy | 43187c64-9296-460c-92da-548b6fcd4015 | `ohnesteuern` | langer Nachhall des Tragwerks |
| `vorbei7` | Ambience, Traffic, Motorway, Passing, Wet Roads, Spray | 686edb5b-78bb-475c-a8c2-15aa3891d6bc | `zeichen` | Gischt an den Rädern |
| `wind1` | Wind, General, Winter Wind 02 | 1985abed-40f8-4e79-b20b-f50b85d96469 | `autozeichen` | Bett: Wind |
| `wind2` | Wind, General, Winter Wind 05 | 7677b927-0887-4e13-9ce7-e6753113c399 | `autozeichen` | Kamera steigt, Nebelbank |
| `whoosh` | vom Nutzer gelieferter Epidemic-Übergang (`paket-test/sfx_epidemic/whoosh.mp3`) | – | `zeichen` | Druck bei Vorbeifahrten, Kamerawegen und Streifen |
| `musik` | Displaced – Robert Ruth (Stereo-Fassung) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | `ohnesteuern` | Musik |

## Geladen, aber nicht verwendet

| Datei | Aufnahme | ID | Grund |
|---|---|---|---|
| `autonass2` | Car Pass By, Wet Pavement, Medium Speed | 65268d2a-01a1-40fa-b175-e5ee4a5ae2e0 | nicht gebraucht |
| `bau2` | Construction Site, Distant Truck Idling | e8d9fa2b-843a-4fd7-82e1-c97313225770 | nicht gebraucht |
| `blinker1` | Nissan Qashqai I 1.6, Turn Signal | b7aa7e74-8dde-402d-a683-c536c8541432 | nicht gebraucht |
| `brems1` | Tire Squeal, Brake Skid 01 | 4b208695-6295-4bf5-b833-ee86a349eaa0 | pfeift wie im Film |
| `brems2` | Brake Skid 02 | 46bf6fed-2948-41fa-878d-3354031c7d9a | pfeift wie im Film |
| `brems4` | Car, Brake, Tire, Skid 05 | 5f5efdfc-9d2a-455f-9abe-cc6c7dcc7bea | pfeift wie im Film |
| `bruecke2` | Vehicles, Misc, Traffic Under Bridge, Metallic, Sci Fi | ff01bea6-24cc-487b-9174-a177a444128e | nicht gebraucht |
| `bruecke3` | Vehicles, Tire, Metropolitan Ave Bridge Passes | da1877a1-f70f-436e-a23a-c2477e56bc3e | nicht gebraucht |
| `heli10` | Helicopter, Hover Overhead 01 | 06a019d4-9fea-4f83-92f1-49197773d8f1 | nicht gebraucht |
| `heli7` | Helicopter, Pass By, Approaching Very Close | 75487da8-0fee-4d22-8252-13628629da40 | Pfeifton bei 9 kHz |
| `heli8` | dieselbe Aufnahme wie heli7 | 20ad6bc3-3b43-4af0-8374-1685da165824 | doppelt |
| `huf2` | Horse, Foley, Hooves, Sand, Run | 899e605b-36b8-4975-ab60-51679bcc823c | nicht gebraucht |
| `lkwnass1` | Truck Van & Suv, Pass By, Slow Speed, Wet Road | e6ac3ba1-fd17-4c0b-bbbe-7f6278c9dab2 | nicht gebraucht |
| `regenstahl2` | Rain, Metal, Light, On Metal Roof | 8a65610b-450b-4cb3-af67-399cc47169d6 | nicht gebraucht |
| `rundum1` | Telescopic Handler, John Deere 3400 2000, Rotating Light, Outside | b3654aa5-9186-4a28-bce8-051362a02ded | gleichbleibender Heulton |
| `stahlbeben2` | Natural Disaster, Earthquake, Metal Rattle, Resonation, Low Bass, Deep, Vibration, Rumble 03 | 72a5af88-47d7-4c3f-a757-20e1883d3e32 | nicht gebraucht |
| `stahlrumpel1` | Metal, Movement, Rumble, Rattle, Continuously, Wobbly, Low | 3b46c335-064c-444e-b27e-41e4acb36a7f | nicht gebraucht |

## Ablaufplan der letzten Mischung

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, vor dem Ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,04 | Panzer donnert über einen Querträger der Stahlbrücke | `schlag1` `stahlgross` `balken4` | -6.0 |
| 1,83 | Ketten schlagen auf den Brückenrand | `schlag2` `stahlgross` `balken4` | -6.3 |
| 2,67 | Ketten schlagen auf den Brückenrand | `schlag1` `stahlgross` `balken4` | -7.3 |
| 3,79 | Panzer rollt heran und an uns vorbei (Motor und Ketten, Boden bebt), beginnt schon vor der Naht | `pzvorbei1` `pzkette2` `bruecke1` `stahlbeben1` `beben1` | -1.5 |
| 5,07 | Zeichen leuchtet auf: weicher Lichtschlag („Lichtfleck“) | `licht1` `fahrt3` `glas1` | -22.1 |
| 5,81 | Zeichen leuchtet auf: weicher Lichtschlag („Lichtfleck“) | `licht1` `fahrt3` `glas1` | -22.1 |
| 6,70 | Kamera steigt über das Portal: Wind | `wind2` `whoosh` `fahrt3` | -17.8 |
| 8,11 | Lichtpunkt an der Straße | `schalt6` `glas1` | -19.6 |
| 8,43 | Lichtpunkt an der Straße | `schalt6` `glas1` | -19.8 |
| 8,83 | Lichtpunkt an der Straße | `schalt2` `glas1` | -20.1 |
| 9,19 | Lichtpunkt an der Straße | `schalt1` `glas1` | -20.4 |
| 9,47 | Lichtpunkt an der Straße | `schalt1` `glas1` | -19.2 |
| 9,85 | Zeichen leuchtet auf: weicher Lichtschlag („Licht pulst“) | `licht1` `fahrt3` `glas1` | -21.4 |
| 10,90 | Wir tauchen in die Nebelbank | `fahrt3` `wind2` `whoosh` | -17.4 |
| 14,35 | Fahrzeug kommt im Nebel entgegen, zieht links vorbei | `autonass3` `autonass4` | -12.3 |
| 15,04 | Leitpfosten mit Rechteck strahlt auf: ein Glaston | `glas1` `licht1` `schalt6` | -17.7 |
| 17,28 | Zwei Punkte strahlen auf: zwei Glastöne | `glas1` `licht1` `schalt6` | -17.7 |
| 17,45 | … zweiter Punkt | `glas1` `licht1` `schalt6` | -19.2 |
| 20,00 | Laster vor uns: Reifen, Gischt und Diesel | `laster6` `gischt2` `laster3` | -14.3 |
| 22,00 | Zeichen leuchtet auf: weicher Lichtschlag | `licht1` `fahrt3` `glas1` | -19.3 |
| 23,84 | Glasklingen zur offenen Frage | `glas1` | -18.0 |
| 24,30 | An den drehenden Rädern vorbei: Gischt im Takt der Räder | `vorbei7` `gischt3` `laster4` `aufbau1` | -9.3 |
| 25,12 | Wir ziehen links heraus: Überholrauschen | `laster6` `whoosh` | -8.5 |
| 28,05 | Blauer Reflektor schimmert | `glas3` `glas1` | -23.6 |
| 28,73 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -22.0 |
| 29,83 | Reh hebt den Kopf: Gras raschelt | `busch2` | -26.1 |
| 31,60 | Rotes Auto zieht auf nasser Straße an uns vorbei | `autonass1` `autonass3` `whoosh` | -7.9 |
| 32,72 | Reh bricht durchs Gebüsch | `busch1` `huf4` | -15.1 |
| 32,75 | Reifen bremsen auf nasser Straße | `brems3` `feder2` | -11.3 |
| 33,30 | Reh setzt auf (innen Asphalt, außen Gras) | `huf1` `huf4` `pfuetze1` | -12.2 |
| 33,42 | Reh setzt auf (innen Asphalt, außen Gras) | `huf1` `huf4` `pfuetze1` | -12.2 |
| 33,85 | Reh setzt auf (innen Asphalt, außen Gras) | `huf1` `huf4` `pfuetze1` | -12.2 |
| 34,02 | Reh setzt auf (innen Asphalt, außen Gras) | `huf1` `huf4` `pfuetze1` | -12.2 |
| 34,45 | Reh setzt auf (innen Asphalt, außen Gras) | `huf1` `huf4` `pfuetze1` | -12.2 |
| 34,62 | Reh setzt auf (innen Asphalt, außen Gras) | `huf1` `huf4` `pfuetze1` | -12.2 |
| 35,00 | Reh bricht durchs Gebüsch | `busch1` `huf4` | -15.4 |
| 35,25 | Rotes Auto fährt wieder an | `pfuetze3` | -17.6 |
| 36,90 | Rotes Auto rollt langsam an uns vorbei | `autonass4` | -20.6 |
| 37,62 | Warnleuchte klickt | `klick1` | -24.0 |
| 37,75 | Warnleuchte klickt | `klick1` | -24.9 |
| 37,88 | Warnleuchte klickt | `klick1` | -25.9 |
| 37,90 | Blinker des roten Autos | `blinker2` | -27.2 |
| 38,01 | Warnleuchte klickt | `klick1` | -27.1 |
| 39,80 | Streifen fließen nach links unten | `fahrt3` `whoosh` `decke1` | -18.8 |
| 40,75 | An den Baken vorbei: Luftzug im Takt der Baken | `fahrt3` `decke1` | -18.8 |
| 41,90 | Rotes Auto beschleunigt davon | `pfuetze3` `autonass1` | -13.0 |
| 43,60 | Kamera streift durchs Gras | `busch3` `busch2` | -23.6 |
| 44,61 | Zeichen leuchtet auf: weicher Lichtschlag | `licht1` `fahrt3` `glas1` | -19.3 |
| 45,38 | Hubschrauber kommt näher und zieht über uns | `heli9` `heli5` `hoehenwind1` | -6.3 |
| 45,38 | Suchlicht geht an | `schein4` `schalt5` `licht1` | -12.8 |
| 47,09 | Suchlicht springt zum nächsten Pfahl | `schalt5` `licht1` `glas1` | -17.7 |
| 47,60 | Suchlicht springt zum nächsten Pfahl | `schalt5` `licht1` `glas1` | -18.7 |
| 47,97 | Suchlicht springt zum nächsten Pfahl | `schalt5` `licht1` `glas1` | -19.8 |
| 48,20 | Laster rollt in die Haltebucht und bremst | `laster6` `luftbremse2` `laster4` `aufbau1` | -11.9 |
| 48,43 | Suchlicht springt zum nächsten Pfahl | `schalt5` `licht1` `glas1` | -21.0 |
| 48,70 | Blinker des Lasters | `blinker2` | -32.9 |
| 49,38 | Blinker des Lasters | `blinker2` | -32.9 |
| 50,06 | Blinker des Lasters | `blinker2` | -32.9 |
| 51,30 | … steht, Leerlauf | `laster4` | -16.9 |
| 51,42 | Druckluft zischt | `luft1` | -7.6 |
| 51,65 | Zeichen leuchtet auf: weicher Lichtschlag | `licht1` `fahrt3` `glas1` | -19.6 |
| 52,02 | Druckluft zischt | `luft1` `schlag2` `luft2` | -8.8 |
| 52,62 | Wir fahren am stehenden Laster vorbei | `laster6` `whoosh` `laster4` | -12.8 |
| 54,87 | Ketten schlagen auf den Brückenrand | `schlag1` `stahlgross` `balken4` | -8.4 |
<!-- Plan Ende -->
