# Geräusche „Kennst du alle 6 Zeichen?“, zweite Nachtfahrt

Stand: 27.12.2026, neu gemischt für die umgebaute Kamera und Action (`UMBAU.md`). Mischung mit `python zeichen3/audio_zeichen3.py -v` (rund eine Minute, mit Prüfwerten und Ablaufplan). Ausgabe `mix_zeichen3_music.flac` (mit Musik) und `mix_zeichen3_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 2.722.909 Samples (56,727 s = 26 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1 dBTP. Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter.

**Nur gemessen, noch nicht angehört:** Ausgewählt, eingepasst und geprüft wurden die Aufnahmen allein nach Spektrum, Pegel und Zeit. Vor dem Rendern muss jemand die Mischung mit dem Bild zusammen anhören, am besten auf dem Handy.

**Zeiten aus dem Film:** Alle Zeiten kommen aus `ereignisse.json` (`window.EREIGNISSE` aus `video.html`, Form `[{station, t, bis, nah, art, x, staerke}]`, `nah` = Augenblick größter Nähe). Einen eigenen Zeitplan gibt es nicht mehr: Fehlt die Datei oder lässt sich ein Klang nicht bauen, bricht das Skript ab. `ZUSATZ` enthält nur das Wenige, was der Film nicht meldet: den Querträgerschlag im ersten Bild und die Blase „Folgen“ (Zeit aus `zeit.js`). Welche Wörter zu welchem Klang gehören, steht in `WOERTER`; „stumm“ heißt bewusst ohne eigenen Klang, Unbekanntes wird gemeldet. `fahrt.json` (`{dt, v}` in m/s) steuert die Lautstärke der Reifen im Bett, ohne die Datei rechnet das Skript das Tempo aus den Kameratabellen in `src/fahrt/`. `--liste` zeigt nur die Zuordnung, `--ereignisse <datei> --ziel <ordner>` macht einen Probelauf, `AUS` schaltet einzelne Klänge ab.

**Klangwelt:** Regen, nasse Straße und Wind liegen leise unter dem ganzen Video. An der Brücke kommen Regen auf Stahl und der Fluss dazu, im Nebel wird alles dumpf, an der Baustelle laufen ein Aggregat und eine Rundumleuchte. Der Einstieg ist der kräftigste Teil: Der Panzer wächst ab 54,2 s unter dem letzten Satz, läuft ohne Schnitt über die Naht und zieht bei 2,45 s dicht links vorbei, davor schlägt sein Wasserschwall hoch (2,10 s). Danach wird es ruhig, solange gelesen wird. Der zweite Panzer (7,43 s) ist dumpfer und leiser, gleich darauf folgen drei Luftschläge der Brückenriegel. Weitere Höhepunkte sind das Überholen des Lasters (19,35 s), die Wasserwand mit den drei Rädern (24,5 bis 25,6 s), der Rehsprung (33,56 und 34,34 s), der prasselnde Schotter (42,3 s), der Hubschrauber (45,2 bis 45,8 s), der Sturz zur Straße (48,9 s) und der Wasserstoß am stehenden Laster (53,18 s). In der Zeitlupe (33,65 bis 34,34 s) werden Regen, Reifen und Bett kurz dumpf, das Reh bleibt klar.

**Das A bleibt unbeantwortet:** Beim A erklingen weder ein Ton noch ein Lichtschlag, nur der Laster selbst ist zu hören. Nichts deutet auf die Ladung hin. Kein Aufprall und kein Reifenquietschen beim Reh.

**Musik seit dem 28.12.2026: „Last Level Pt. 2“ (Heyson)**, vom Nutzer gewählt (Wunsch „mehr Action“, Fassung A), Mischung `mix_zeichen3_music_lastlevel.flac`, Einzelheiten im Abschnitt mit den drei Stücken. **Vorher:** „Displaced“ (Robert Ruth, 110 BPM), benutzt wird die Stereo-Fassung `ohnesteuern/sfx/musik.48k.wav`, inhaltsgleich mit `gruene/sfx/music_displaced.48k.wav` (Mono). Takte ab 0 gezählt: 24 bis 29 mit Bassschlag ab dem ersten Bild, 20 bis 23 ohne Schlag im Nebel (13,09 s), 40 auf „das A“ (21,82 s), 21 als Atempause (24,0 s), 42 bis 44 ab 26,18 s, 21 und 22 ohne Schlag beim Reh (32,73 s), 47 bis 52 mit Schlag ab der Baustelle (37,09 s), 21 bis 23 ohne Schlag ab der Schlussfrage (50,18 s). 23 auf 24 läuft im Original genauso weiter. Sub-Bass 8 dB abgesenkt, über 250 Hz 22 dB unter der Stimme, Ausweichen bis 5 dB.

**Stimme und Mischung:** Tempo und Pausen der Stimme sind unverändert. Bearbeitet ist nur der Klang: dieselbe leichte Entzerrung wie in Teil 1, und die lautesten 1,5 % der Spitzen (vor allem „An der Baustelle“) sind um bis zu 3,2 dB zurückgenommen, damit der Begrenzer dort nicht pumpt. Die Geräusche weichen der Stimme im Sprachband (500 bis 4000 Hz) Wort für Wort aus: im ersten Satz auf 7 dB Abstand, solange der Panzer nah ist auf 8,5 dB, in den kurzen Augenblicken aus `AKTION` auf 6 bis 9,5 dB (bei der Wasserwand auf 4,5 dB), sonst auf 11 dB. Vor einer Pause endet das Ausweichen mit dem letzten hörbaren Laut des Wortes, damit Wasserwand, Schotter und Schwall sofort voll da sind. Lässt das Ausweichen nach einem Wort nach, wird ein Klang erst dann voll hörbar; sein Höhepunkt kann dadurch in der Summe etwas nach dem Bild liegen, die Aufnahme selbst sitzt genau. Das misst `-v` unter „Klang für Klang“.

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Eine Angabe zu KI-Klängen liefert die Schnittstelle nicht. Gestaltete Klänge der Bibliothek sind `licht1`, `schein4`, `pop` und `whoosh`, vermutlich auch `wasser2`, `beben1` und `stahlbeben1`. Die Dateien liegen nur lokal in `<ordner>/sfx/<name>.48k.wav` und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Musik mit mehr Action (28.12.2026, drei Fassungen zur Auswahl)

Auf den Wunsch „mehr Action“ gibt es das Video zusätzlich mit drei anderen Stücken von Epidemic Sound, alle dort als „NO_VOCALS“ geführt. Stimme und Geräusche sind gleich geblieben, die Takte zählen ab 0 der Aufnahme. Ausgewählt und geprüft wurde nur nach Messwerten, **gehört hat die Mischungen noch niemand**. Die bisherige Fassung mit „Displaced“ bleibt in `mix_zeichen3_music.flac`.

| Name | Stück | ID | Takte im Film | Mischbefehl (aus dem Projektordner) |
|---|---|---|---|---|
| `lastlevel` | „Last Level Pt. 2“, Heyson, 115 BPM, schwerer Electro | c7e81fe9-d904-47e4-8433-cc55798a29ec | 27: 28–33, 52–53, 76–82, 56, 73–74, 44–49, 25–27 | `python zeichen3/audio_zeichen3.py --musik=lastlevel` |
| `padlock` | „Padlock“, Taelimb, 175 BPM (laut Epidemic 176), Drum and Bass | 0f2b5a94-e729-4df4-aefb-3aff8333cf20 | 41: 48–55, 112–115, 142–143, 80–86, 124–127, 46–47, 96–99, 104–108, 43–47 | `python zeichen3/audio_zeichen3.py --musik=padlock` |
| `taint` | „Taint“, Hampus Naeselius, 140 BPM, Action-Trailer | be59f33e-84cf-4dc9-a856-598c7db4dd6c | 33: 80–86, 64–67, 88–92, 40–42, 72–73, 47, 104–108, 110–113, 78–79 | `python zeichen3/audio_zeichen3.py --musik=taint` |

Ausgabe ist jeweils `mix_zeichen3_music_<name>.flac` (2.722.909 Samples, −14 LUFS, −1,9 dBTP), die Tabellen stehen in `musik/<name>.py`. Die Aufnahmen liegen nur lokal in `sfx/kandidaten/elektro/` und `sfx/kandidaten/trailer/`; neu laden mit `node kit/epidemic.mjs music <ID> <ordner>`, für „Taint“ zusätzlich die Einzelspur mit `… music <ID> zeichen3/sfx/kandidaten/trailer/schlagzeug DRUMS`.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `aufbau1` | Suspension, Utility Trailer, Bouncing, Rattling, Sanken 02 | 5b41e16d-94a0-4251-9ccd-884b377b5a16 | `zeichen3` | Aufbau klappert an den Rädern, setzt sich beim Halten |
| `autonass1` | Generic By, Car Pass, Volvo, Diesel, Fast Speed, Wet Road | 1b5acbfc-6a1d-42c3-8ed8-a6a75dbafbaa | `zeichen3` | Gegenverkehr im Nebel, rotes Auto zieht vorbei und fährt an |
| `autonass3` | Car Passing By, Wet, Wide | 47fd9802-72a8-4552-8052-01fef94f6f1c | `zeichen3` | Überholer (höher gestimmt), Zischen bei Gegenverkehr und rotem Auto |
| `autonass4` | Car Pass, Slow, Wet Road, Tire Grit | 315f8187-27c1-4b73-94f4-1d412746f84e | `zeichen3` | Motor des Überholers, rotes Auto rollt hinüber |
| `bagger1` | Vehicles, Construction, Excavator, Bucket Move 02 | c2feaa05-8c3f-48ef-9960-632222f1a46a | `zeichen3` | Bagger schwenkt: Diesel und Hydraulik (neu) |
| `balken4` | Metal, Impact, Heavy, Metal Pole | 9792b210-2223-4770-b17c-60868b1475bb | `nato` | helles Metall im Stahlschlag |
| `bau1` | Construction Site, Generator | c4d0bec4-d5f1-4009-8cdd-777e2d693fa0 | `zeichen3` | Bett: Aggregat der Baustelle |
| `beben1` | Natural Disaster, Earthquake, Tremor, Rumble | 7963f0f3-77fc-4cea-b89b-5bbe8e0ccf33 | `nato` | Boden bebt neben beiden Panzern und unter den Ringen (nicht die gleichnamige kurze Datei in `ohnesteuern`) |
| `blinker2` | BMW 530i, Turn Signal, Indicator, Interior 02 | 75b3442a-62a1-4a02-a86d-d07e48083298 | `zeichen3` | Relais des roten Autos, drei leise Takte |
| `brems3` | Skid, Car Drifting, Skids, On Concrete, Wet Circuit, Exterior Perspective, Engines 01 | 50f92607-8301-43f2-b025-78dc487aabe3 | `zeichen3` | Reifen bremsen auf Wasser, ohne Pfeifen |
| `bruecke1` | Vehicles, Car, Cars Clacking Over Bridge 01 | 95b626b5-674b-4492-bc6f-d2f626615524 | `zeichen3` | Klacken der Brückentafeln, solange er auf dem Stahl ist |
| `busch1` | Animal, Foley Stage, Running Past Bush | 4ee8f348-9adb-4505-826c-fbf56ac826d3 | `zeichen3` | Reh springt aus dem Laub und verschwindet im Unterholz, Laub im Abwind |
| `busch2` | Rattling In A Bush 03 | 9a7a3127-42ac-44ea-b754-64b28d098aea | `zeichen3` | Reh hebt den Kopf, Huf im Kies |
| `decke1` | Cloth, Flap, Flap, Blanket, Whoosh | abbebdeb-4c88-494f-93cc-f8af838a84b6 | `nato` | Streifen fließen, betonte Baken |
| `fahrt1` | Vehicles, Interior, Car, SUV, Driving, Internal, Road, 60 Kmh, Windows Open, Wet | e6c9213f-6f45-409b-aa68-56a1a14f33f1 | `zeichen` | Bett: Reifen auf nasser Straße, folgt dem Tempo der Kamera |
| `fahrt3` | Vehicles, Interior, Car, SUV, Driving, Internal, Motorway, 100 Kmh, Windows Open, Wet | 3c6025e4-f357-42a8-9633-0d3688b9430e | `zeichen` | Luft bei Kamerawegen, Luftschlägen, Baken und Sturz |
| `feder2` | Vehicles, Suspension, Car, Spring, Movement, Bounce, Metal, Creak | 12aa217e-7b22-471a-b45c-7de46270de94 | `nato` | Wagen nickt in die Federn |
| `fluss1` | Water, Flow, Small Stream, Under Bridge, Gurgling | a7c327c4-d117-415f-921c-c64b03878ab4 | `zeichen3` | Bett: Fluss unter der Kamera |
| `gischt2` | Water, Spray, Hose, Spray, High, Pressure, On surface | 4e4362ea-2ab3-4cbc-9e2b-68a57f79dac0 | `nato` | feine Gischt in Schwall und Wasserwand, hinter dem Laster |
| `gischt3` | Water, Spray, Garden Sprinkler, Moving, Leafs, Stone Surface | fb0c65ed-0bf4-4881-88d1-72e54ce88caf | `nato` | Regen im Abwind |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | `zeichen` | Glastöne (g-Moll-Pentatonik) an Leitpfosten, Licht und Schild |
| `glas3` | Glass, Tonal, Finger Rub Around Wine Glass, Creating Whine Tone 01 | 74fb7164-76e9-44e8-866a-c45b1edb1d0c | `zeichen` | blauer Reflektor schimmert |
| `heli5` | Aircraft, Helicopter, Chopper. Standing Still, Close, Loop | cf93bd14-0ad1-4e13-82d4-adeeb02c2d5c | `nato` | Rotorschlag |
| `heli9` | Helicopter, Pass Overhead | 066924f7-7ee6-487d-a7b8-e18a916421cb | `zeichen3` | Hubschrauber zieht über uns (Stelle 41,6 s) |
| `hoehenwind1` | Wind, General, Paragliding, Flight, Wing POV, Wind Blowing, Constant, Soft 01 | 01549fb1-f3bb-425d-bd9a-28af7421666b | `nato` | offene Luft nach der Brücke, Abwind des Rotors |
| `huf1` | Horse, Run, Gallop, Concrete 01 | e7a5b08d-b866-4b49-bc8d-b516a3ac38af | `zeichen3` | Hufe auf Asphalt, höher gestimmt |
| `huf4` | Heavy Animals Running On Grass And Mud | 662f8aaf-9cd7-438a-af09-f4c994134614 | `zeichen3` | Tritte im Laub und Kies, Körper der Hufe |
| `kies1` | Dirt & Sand, Dust, Stones, Small, Debris, Grit, Gravel, Pour, Fall | 11059aa5-ab57-4f38-b368-0b1aad021de7 | `zeichen3` | feine Steinchen im Schotter (neu) |
| `laster3` | Vehicles, Truck Van & Suv, Diesel Truck, Arrive, Pass By 02 | 63f07299-51a7-4daf-9c09-bfc0bb26fd9b | `zeichen` | Diesel des Lasters beim Überholen und vor uns |
| `laster4` | Vehicles, Freight, Truck, Semi, Volvo, Drive By, Stop, Back Up, Idle, Wet Road | 1d710404-0799-4139-a85d-a95b984e848b | `zeichen` | Laster nah an den Rädern, Leerlauf in der Bucht |
| `laster6` | Vehicles, Generic By, Truck, Pass By, Fast Speed, Wet Road | 53f1f003-24f2-4c9b-ace4-fb573f708a0c | `zeichen` | Laster überholt, Luftschläge, betonte Baken, Fahrt am stehenden Laster |
| `licht1` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | `zeichen` | weicher Lichtschlag an Schild, Leitpfosten und Suchlicht |
| `luft1` | Air, Burst, Bus, Air Brake, Compressor, No Engine | fdc50c55-dd99-40c2-ba8d-5c496c61c265 | `zeichen` | Druckluftbremse, Wasserstoß am Ventil |
| `luft2` | Air, Burst, Bus, Air Brake, Switch, Compressor 01 | 562704cc-d445-40ff-bb57-69f2363a4cf3 | `zeichen` | Druckluft, Nachzischen |
| `luftbremse2` | Vehicles, Emergency, FAP 13 1962, Fire Truck, Air Brake | a1a8c449-e500-4144-af9d-04bc84f105a9 | `ohnesteuern` | Bremsen reiben beim Ausrollen |
| `nacht1` | Ambience, Suburban, Night, Distant Traffic, Wash 04 | 66e1f6ae-eb35-4269-96e7-ff45eabdec79 | `zeichen3` | Bett: dumpfe Ferne im Nebel |
| `pfuetze1` | Water, Splash, Drop Stone Into Puddle | 8767698f-80d4-479b-ad30-c531edbe72be | `nato` | Reh landet, Ringe in der Pfütze |
| `pfuetze2` | Water, Splash, Rock Thrown In Puddle | d9ab78f4-bbf6-4514-887a-309430a4ba73 | `nato` | Reh stößt sich ab |
| `pfuetze3` | Audi Q5, Exterior, Slow Driving Away Through Water Puddle | 3d51e2a5-0a04-44e4-897e-4ea5a8861f2c | `zeichen3` | rotes Auto fährt an und davon |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | `ohnesteuern` | Blase „Folgen“ |
| `pzkette1` | Vehicles, Military, Tank, BMP 1, 37, Exterior, Normal Movement, Stop, Tracks | e46aca33-20d9-4acf-b7dc-d916b968591c | `nato` | Ketten des zweiten Panzers |
| `pzkette2` | Vehicles, Military, Tank, BMP 1, 35, Exterior, Slow Movement, Stop, Tracks | 97954329-1538-45c9-926d-e08332add5e3 | `nato` | Ketten des ersten Panzers |
| `pzvorbei1` | Vehicles, Military, Tank, MTLB, 02 Movement, Exterior, Pass By Static 01 | 234f6eee-9980-4ae1-ab33-9e16996b8fe9 | `nato` | erster Panzer rollt heran und dicht vorbei (Stelle 42,2 s) |
| `pzvorbei2` | Vehicles, Military, Tank, MTLB, 04 Movement, Exterior, Pass By Static 01 | a10ecb29-d228-4da0-832d-b9ee41290e0c | `nato` | zweiter Panzer, tiefer gestimmt und dumpf |
| `regen1` | Rain, Concrete, Light Rain, On Cement, Light Wind | 0e00ba89-843d-40d7-b014-00cb41f02e9b | `zeichen` | Bett: Regen, ganzes Video |
| `regenstahl1` | Rain, Metal, Rain, On Metal, Isolated | 506c7aab-84d2-410a-9800-08ebfcb37703 | `zeichen3` | Bett: Regen auf Stahl, nur an der Brücke |
| `rundum2` | John Deere 1065 1981 Combine Harvester Rotating Light | 56351a04-556c-44d9-9954-95684380a962 | `zeichen3` | Bett: Rundumleuchte, dreht hörbar |
| `schalt5` | Mechanical, Switch, Light Switch, Old, Rotary | 42f7f2be-2ee9-48d6-a4cf-f95a9ea0d227 | `zeichen` | Suchlicht: Relais, Sprung von Pfahl zu Pfahl |
| `schein4` | Switch, Designed, Big Metal Switch, Lever, Spotlight, Reverberant | 0287b3d1-94cd-4bf1-a8db-cecc45c899d8 | `zeichen3` | Suchlicht geht an: Hebel |
| `schlag1` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Deep Thud, Sanken 02 | 0e98f18f-de53-4029-b188-163575817bc7 | `zeichen` | tiefer Schlag der Ketten auf den Stahl |
| `schlag2` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Bouncing, Deep Thud, Sanken | 12d0b47e-5a95-4c69-b8af-86afaf59b94e | `zeichen` | zweiter Stahlschlag, dumpfer Schlag der Feststellbremse |
| `schutt` | Destruction, Crash & Debris, Rubble, Mixed | 4d734d94-a9a0-4215-883f-0b131b09dda5 | `ohnesteuern` | Schotter prasselt auf den Haufen |
| `stahlbeben1` | Natural Disaster, Earthquake, Metal Rattle, Resonation, Low Bass, Deep, Vibration, Rumble 02 | e4f37dcb-3b89-4124-91f9-c1f1783ae839 | `zeichen3` | Dröhnen der Brücke |
| `stahlgross` | Metal, Impact, Large, Loud, Heavy | 43187c64-9296-460c-92da-548b6fcd4015 | `ohnesteuern` | Nachhall des Tragwerks, Hauch Stahl in den Luftschlägen |
| `vorbei7` | Ambience, Traffic, Motorway, Passing, Wet Roads, Spray | 686edb5b-78bb-475c-a8c2-15aa3891d6bc | `zeichen` | Gischt an den Rädern |
| `wasser1` | Vehicles, Car, Audi Q5, Exterior, Fast Pass Through Water Puddle | 470465e0-f601-4c9e-bd29-2307c92a9bbf | `zeichen3` | Reifen drücken Wasser weg: Schwall, Wasserwand, Rehsprung (neu) |
| `wasser2` | Swooshes, Whoosh, Big Water Whoosh, Sharp Splash, Wave | 6bdd6c4f-31f7-4ee4-8f72-083cbc4121e9 | `zeichen3` | Wucht in Schwall, Wasserwand und Wasserstoß (neu) |
| `whoosh` | vom Nutzer gelieferter Epidemic-Übergang (`paket-test/sfx_epidemic/whoosh.mp3`) | – | `zeichen` | Druck bei Vorbeifahrten, Kamerawegen, Streifen und Sturz |
| `wind1` | Wind, General, Winter Wind 02 | 1985abed-40f8-4e79-b20b-f50b85d96469 | `autozeichen` | Bett: Wind |
| `wind2` | Wind, General, Winter Wind 05 | 7677b927-0887-4e13-9ce7-e6753113c399 | `autozeichen` | Fahrtwind in der Brücke, Nebelbank, Abheben, Sturz |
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
| `busch3` | Leaves, Dried, Rustle, Movement, Hand | 5744fdc0-79f6-4824-9644-df12b59391a9 | zu kurz für den Abwind |
| `flagge6` | Cloth, Flap, Flag, Sail, Flutter, Heavy, Hard | ec46098e-b3a9-4a7a-8802-e7388c911da8 | keine Station meldet eine Plane |
| `heli10` | Helicopter, Hover Overhead 01 | 06a019d4-9fea-4f83-92f1-49197773d8f1 | nicht gebraucht |
| `heli7` | Helicopter, Pass By, Approaching Very Close | 75487da8-0fee-4d22-8252-13628629da40 | Pfeifton bei 9 kHz |
| `heli8` | dieselbe Aufnahme wie heli7 | 20ad6bc3-3b43-4af0-8374-1685da165824 | doppelt |
| `huf2` | Horse, Foley, Hooves, Sand, Run | 899e605b-36b8-4975-ab60-51679bcc823c | nicht gebraucht |
| `klick1` | Mechanical, Switch, Tiny, Toggle | b3e1b844-0ce9-469f-b4a7-26be3c830845 | Warnleuchten klicken nicht mehr |
| `lkwnass1` | Truck Van & Suv, Pass By, Slow Speed, Wet Road | e6ac3ba1-fd17-4c0b-bbbe-7f6278c9dab2 | nicht gebraucht |
| `plane1` | Tarpaulin, Flapping, Rolling, Heavy Wind | c9afc0fb-0a68-4df4-961d-3d7ee7c2676e | keine Station meldet eine Plane |
| `regenstahl2` | Rain, Metal, Light, On Metal Roof | 8a65610b-450b-4cb3-af67-399cc47169d6 | nicht gebraucht |
| `rundum1` | Telescopic Handler, John Deere 3400 2000, Rotating Light, Outside | b3654aa5-9186-4a28-bce8-051362a02ded | gleichbleibender Heulton |
| `schalt1` | Mechanical, Switch, Light Switch, Turn On, Off, Apartment 13 | 5285a5df-aa6f-490b-b2bc-2bf87ea70253 | Lichter klingen nur noch als Glaston |
| `schalt2` | Mechanical, Switch, Light Switch, On, Off | 2b2e2214-2f82-4614-a840-75eb7bff59b7 | Lichter klingen nur noch als Glaston |
| `schalt6` | Mechanical, Switch, Light Switch, Flick, Slight Distance x4 | 7da6e97a-bde4-43f3-beb3-648a29b65b07 | Lichter klingen nur noch als Glaston |
| `stahlbeben2` | Natural Disaster, Earthquake, Metal Rattle, Resonation, Low Bass, Deep, Vibration, Rumble 03 | 72a5af88-47d7-4c3f-a757-20e1883d3e32 | nicht gebraucht |
| `stahlrumpel1` | Metal, Movement, Rumble, Rattle, Continuously, Wobbly, Low | 3b46c335-064c-444e-b27e-41e4acb36a7f | nicht gebraucht |

## Ablaufplan der letzten Mischung

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, vor dem Ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,04 | Panzer donnert über einen Querträger der Stahlbrücke | `schlag1` `stahlgross` `balken4` | -7.0 |
| 0,93 | Ketten schlagen auf den Fahrbahnübergang | `schlag2` `stahlgross` `balken4` | -6.3 |
| 1,57 | Ketten schlagen auf den Fahrbahnübergang | `schlag1` `stahlgross` `balken4` | -7.6 |
| 2,10 | Wasserschwall von der Kette | `wasser2` `wasser1` `gischt2` | -2.8 |
| 2,45 | Panzer rollt auf uns zu und dicht links vorbei (Motor, Ketten, Beben), beginnt schon vor der Naht | `pzvorbei1` `pzkette2` `bruecke1` `stahlbeben1` `beben1` | +0.0 |
| 5,07 | Lichtfleck wandert auf dem Schild | `licht1` `fahrt3` `glas1` | -16.1 |
| 5,81 | Lichtfleck wandert auf dem Schild | `licht1` `fahrt3` `glas1` | -16.1 |
| 6,22 | Ketten schlagen auf den Fahrbahnübergang | `schlag1` `stahlgross` `balken4` | -7.8 |
| 6,86 | Ketten schlagen auf den Fahrbahnübergang | `schlag2` `stahlgross` `balken4` | -9.1 |
| 7,15 | Wasserschwall von der Kette | `wasser2` `wasser1` `gischt2` | -9.3 |
| 7,43 | Zweiter Panzer dicht links, dumpfer und leiser | `pzvorbei2` `pzkette1` `beben1` | -10.6 |
| 8,02 | Brückenriegel schießt über uns weg: Luftschlag | `laster6` `fahrt3` `stahlgross` | -6.6 |
| 8,25 | Wir jagen durch die Brücke: Fahrtwind | `fahrt3` `wind2` `whoosh` | -13.1 |
| 8,36 | Brückenriegel schießt über uns weg: Luftschlag | `laster6` `fahrt3` `stahlgross` | -6.9 |
| 8,68 | Brückenriegel schießt über uns weg: Luftschlag | `laster6` `fahrt3` `stahlgross` | -7.2 |
| 9,10 | Brücke öffnet sich, wir steigen: Wind | `hoehenwind1` | -18.8 |
| 9,47 | Das letzte der fünf Lichter geht an: ein Glaston | `glas1` | -13.7 |
| 11,10 | Sturzflug in die Nebelbank | `fahrt3` `wind2` `whoosh` | -14.6 |
| 13,12 | Gegenverkehr schießt links vorbei | `autonass1` `autonass3` `whoosh` | -4.8 |
| 15,04 | Leitpfosten mit Rechteck strahlt auf: ein Glaston | `glas1` `licht1` | -14.1 |
| 16,10 | Überholer zischt von links nach rechts vor uns davon | `autonass3` `autonass4` | -7.3 |
| 17,28 | Zwei Punkte strahlen auf: zwei Glastöne | `glas1` `licht1` | -15.1 |
| 17,45 | … zweiter Punkt | `glas1` `licht1` | -16.6 |
| 19,35 | Laster überholt uns rechts: Druckwelle, Gischt und Diesel | `laster6` `laster3` `gischt2` `whoosh` | -5.0 |
| 19,90 | … Laster fährt vor uns her (leise unter dem Lesen) | `laster6` `gischt2` `laster3` | -15.4 |
| 24,50 | Wasserwand vom Hinterrad schlägt quer durchs Bild | `wasser2` `wasser1` `gischt2` `schlag2` | -1.0 |
| 24,93 | Dicht an drei drehenden Rädern vorbei | `laster4` `vorbei7` `aufbau1` | -10.6 |
| 26,31 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -18.0 |
| 28,05 | Blauer Reflektor schimmert | `glas3` `glas1` | -23.6 |
| 30,60 | Reh hebt den Kopf: Laub raschelt | `busch2` | -16.1 |
| 32,40 | Rotes Auto zieht links vorbei | `autonass1` `autonass3` `whoosh` | -6.2 |
| 32,50 | Reifen bremsen auf nasser Straße, kein Quietschen | `brems3` `feder2` | -11.3 |
| 32,95 | Reh im Laub | `busch1` `huf4` | -9.9 |
| 33,31 | Huf | `huf4` `busch2` | -12.2 |
| 33,56 | Reh stößt sich ab und landet, Wasser spritzt | `huf4` `huf1` `pfuetze2` `wasser1` | -7.3 |
| 34,34 | Reh stößt sich ab und landet, Wasser spritzt | `huf4` `huf1` `pfuetze1` `wasser1` | -7.3 |
| 34,75 | Huf | `huf4` `huf1` | -12.2 |
| 34,87 | Huf | `huf4` `huf1` | -12.2 |
| 35,08 | Reh im Laub | `busch1` `huf4` | -12.4 |
| 35,75 | Rotes Auto fährt an und zieht links vorbei | `pfuetze3` `autonass1` | -8.4 |
| 36,30 | Rotes Auto rollt vor uns nach links hinüber | `autonass4` | -20.8 |
| 36,67 | Blinker des roten Autos (drei Takte) | `blinker2` | -21.2 |
| 39,80 | Streifen fließen nach links unten | `fahrt3` `whoosh` `decke1` | -17.8 |
| 40,89 | … betonter Schlag, Bake dicht rechts | `laster6` `decke1` | -9.6 |
| 41,95 | Tiefflug an 13 Baken: Luftzug je Bake | `fahrt3` | -12.8 |
| 41,95 | … betonter Schlag, Bake dicht rechts | `laster6` `decke1` | -8.9 |
| 42,10 | Bagger schwenkt: Diesel und Hydraulik | `bagger1` | -9.6 |
| 42,30 | Schotter prasselt auf den Haufen | `schutt` `kies1` | -5.2 |
| 43,04 | … betonter Schlag, Bake dicht rechts | `laster6` `decke1` | -8.3 |
| 45,17 | Hubschrauber donnert über uns weg | `heli9` `heli5` | -3.5 |
| 45,60 | Abwind: Böe, Laub und Regen | `hoehenwind1` `busch1` `gischt3` | -11.6 |
| 46,20 | Suchlicht geht an | `licht1` `schein4` `schalt5` | -11.6 |
| 46,30 | Kamera hebt ab: Wind | `wind2` `whoosh` | -11.4 |
| 47,09 | Licht springt zum Pfahl | `licht1` `schalt5` `glas1` | -10.7 |
| 47,97 | Licht springt zum Pfahl | `licht1` `schalt5` `glas1` | -11.6 |
| 48,90 | Sturz zurück zur Straße | `fahrt3` `wind2` `whoosh` | -8.3 |
| 48,90 | Laster rollt in die Haltebucht aus und bremst | `laster6` `luftbremse2` `laster4` `aufbau1` | -10.8 |
| 51,28 | … steht, Leerlauf | `laster4` | -17.8 |
| 51,35 | Druckluft zischt | `luft1` `schlag2` `luft2` | -7.9 |
| 53,05 | Dicht am stehenden Laster entlang | `laster6` `vorbei7` `laster4` | -8.3 |
| 53,18 | Ventil bläst Luft und Wasser vor die Linse | `luft1` `wasser2` | -7.6 |
| 54,50 | … ferner Schlag: Panzer rollt auf die Brücke | `schlag1` `stahlgross` | -13.7 |
| 55,13 | … ferner Schlag: Panzer rollt auf die Brücke | `schlag1` `stahlgross` | -15.1 |
| 55,23 | Ringe in der Pfütze, der Boden bebt | `pfuetze1` `schlag1` `beben1` | -14.8 |
<!-- Plan Ende -->
