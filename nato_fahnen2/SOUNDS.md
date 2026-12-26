# Geräusche „Was wäre, wenn Deutschland aus der NATO austritt?“, Film „32 Fahnen“, zweite Fassung

Stand: 26.12.2026, Endmischung nach der Überarbeitung aller drei Teile. Mischung mit `python nato_fahnen2/audio_nato_fahnen2.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund eine Minute Rechenzeit). Ausgabe `mix_nato_fahnen2_music.flac` (mit Musik) und `mix_nato_fahnen2_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.037.091 Samples (63,2727 s), −14,0 LUFS, echter Spitzenpegel −1,9 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife: Die Jets des ersten Bilds nähern sich schon in den letzten Sekunden des Films.

**Angehört hat die Mischung noch niemand.** Ausgewählt, geschnitten und gemischt wurde nach Spektrogramm, Pegelverlauf, Einzelbildern und Messwerten. Vor dem Rendern sollte sie einmal jemand mit Kopfhörern und einmal am Handy hören, vor allem den Einstieg (Überflug, Wolke, Jet an der Linse bei 3,1 s), den Alarmstart (21,2 s), die Münzen, den fünften Jet (53,4 s) und den Rücklauf.

**Zeiten:** Das Skript liest beim Start alle Bewegungen aus `src/zeit.js` (Teile a, b, c und das Gerüst g). Welche Namen es erwartet und was sie bedeuten, steht in der Tabelle `ZEITEN` am Anfang des Skripts, `--zeiten` druckt sie mit den gerade gültigen Werten. Fehlt ein Name, gilt der vorläufige Wert, und das Skript nennt ihn in der ersten Zeile seiner Ausgabe. Heißt eine Bewegung im Film anders, genügt ein Eintrag in `ANDERS`. Wo ein Name nur den Beginn einer weichen Bewegung nennt, steht unter `AUGE`, wann man den Schlag wirklich sieht. Diese Abstände sind an Einzelbildern und am Abstand der Modelle zur Kamera gemessen: Die Hand öffnet sich 0,08 s nach `schreibenLos`, die Jets des Alarmstarts sind 0,34 s vor `alarmJetsNah` am dichtesten, die Bremsklötze stehen 0,18 s vor `kloetze_sitzen`.

**Lautstärken (Wunsch des Nutzers: Musik treibend und gut hörbar, Geräusche nicht allzu laut, nie über der Stimme):** Im ersten Satz liegen die Geräusche im Mittel 8 dB unter Tom, danach je Satz 14 bis 20 dB. Im Sprachband (500 bis 4000 Hz) weichen sie Wort für Wort aus (erster Satz 6 dB Abstand, danach 12,5 dB, beim Münzsturz 11 dB) und kommen in den Pausen zurück. Die kräftigsten Treffer liegen in den Pausen: Jet an der Linse (3,1 s), Jets über dem Europaplatz (22,1 s), Hubschrauber (27,0 s), Panzer an der Kamera (45,5 s), fünfter Jet (53,4 s), Rücklauf (60,9 s). Stellschrauben am Anfang des Skripts: `EINSTIEG`, `DANACH`, `ABSTAND`, `AUSGLEICH`, `MUSIK_DB`, `SCHUTZ`.

**Gleichwertig:** „Dafür“ und „Dagegen“ benutzen dieselben Aufnahmen auf zwei eigenen Spuren, die auf gleiche Energie gebracht werden. Gemessen: Geräusche −16,0 und −16,3 dB gegen die Stimme, fertiger Ton beide Male −13,9 LUFS. Der fünfte Jet, der dazwischen durchs Bild wischt, gehört zu keiner Seite. „Drinbleiben“ und „Rausgehen“ sind derselbe Klang, nur links und rechts gespiegelt, und weichen der Stimme gleich weit aus (Geräusche −18,5 und −18,8 dB). Tom selbst spricht „Drinbleiben“ am Satzanfang rund 2,5 dB lauter als „rausgehen“; die Stimme bleibt unverändert.

**Sparsam:** Von zwölf Jahren im Zeitraffer sind sieben zu hören, von 24 Monaten jeder dritte, von dreißig Lampen jede fünfte, von zehn Hüpfern der Münzen drei, von acht Scheinwerfern zwei. Kehrtwende und Hackenschlag des US-Soldaten sind gestrichen, weil man sie nicht mehr sieht. Steht der Panzer, schweigen die Ketten, und nur der Motor läuft leise weiter. Im Plenarsaal und beim Schreiben gibt es kein Militär, auch nicht im Ton. Es gibt keine Schüsse, Explosionen, Sirenen und Raketen.

**Vorbeiflug:** Jets, Panzer, Hubschrauber und Transportflugzeug sind echte Aufnahmen. Der Dopplereffekt am nächsten Punkt ist durch eine gleitende Tonhöhe verstärkt (Methode `flug`), damit er zu der sehr schnellen Kamera passt. Mehrere Stiefel zugleich entstehen aus mehreren echten Tritten, um wenige Millisekunden versetzt.

**Raumton:** Wind auf dem Platz und fernes Flaggentuch 36 bis 37 dB unter der Stimme, über den Wolken (1,0 bis 3,1 s und 49,9 bis 61,1 s) Fahrtwind und Triebwerk 32 bis 33 dB darunter.

**Stimme:** Tom Magic (ElevenLabs), `../nato/voice/stimme.flac` ab t = 0 unverändert, nur Pegel und Mischkette.

**Musik:** Vorgabe ist B, „Flammable Compound“ (Jon Sumner, Epidemic Sound, ID 285fe3d3-1b9b-3156-92fd-43dc925f25ea), als fertige Schleife `../nato/sfx/schleife2_b.48k.wav`. Über 250 Hz liegt sie 14,5 dB unter der Stimme (erste Fassung des Films: 22,5 dB), der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ausweichen um bis zu 5 dB. Ein Schutz je Wort senkt sie nur dort weiter ab, wo sie einem Wort zu nahe kommt, Trommeltiefe und Glanz bleiben dabei stehen. Gemessen, während Tom spricht: zwischen 200 und 4000 Hz im Mittel 17,2 dB unter der Stimme, beim knappsten der 145 Wörter 10,8 dB; zwischen 500 und 4000 Hz im Mittel 15,1 dB, beim knappsten Wort 9,5 dB. Die anderen Stücke: `--musik=a` („This Is Not It“, Philip Ayers, 3450fe9a-c47f-36d1-b3d6-18c42a0c8517) und `--musik=c` („Cache“, Craft Case, 98a7c06b-9814-3ae0-9389-68eaa8d9a8f5) schreiben `mix_nato_fahnen2_music_a.flac` bzw. `_c.flac`. Einzelheiten in `../nato/musik2.md`. Die Schläge von B laufen mit 102,4 BPM, die zehn Münzen im Bild auf Achteln bei 110 BPM (passend zu A und C): Bei B liegen die Münzen also neben dem Takt der Musik.

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist als KI-Klang ausgewiesen oder selbst synthetisiert.** Die meisten sind Feldaufnahmen. Von Epidemic gestaltet („Designed“ oder Übergangsklang) sind nur `boe1`, `zisch1`, `schein2` und `ruecksog1`; ob `beben1` eine Aufnahme ist, verrät der Titel nicht. Die Dateien liegen nur lokal (`<ordner>/sfx/<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln (`-ac 2 -ar 48000 -c:a pcm_s24le`).

## Quellen

87 Dateien, davon drei (`stoff8`, `stoff9`, `uniform1`) zurzeit ohne Einsatz.

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `jetnah1` | Aircraft, Military, F16, Falcon, Fly By 01 | 36e38b96-3ea3-42e0-918d-6c3a8597fe3e | `nato` | Hook: Überflug (Hauptlage); fünfter Jet vor „Dagegen“; Rücklauf: Jets rückwärts über der Kamera |
| `jetnah3` | Aircraft, Military, F22, Raptor, Fly By 05 | e7484fab-e4fe-4bc6-b42b-0d56a9aff973 | `nato` | Hook: Überflug, dritte Lage; „austritt“: Jet an der Linse, helle Lage; fünfter Jet vor „Dagegen“ |
| `jetnah7` | Aircraft, Military, F18, Super Hornet, Fly By 02 | 7ff7440c-5085-42d1-8ee3-e03a97c3fa92 | `nato` | Hook: Überflug, zweite Lage mit Anflug über die Naht |
| `jetnah9` | Aircraft, Military, F22, Raptor, Fly By 06 | 1c8b255d-1627-4c90-8873-e74418b0e17f | `nato` | „austritt“: Jet fegt an der Linse vorbei (Hauptlage); Alarmstart; Rücklauf (rückwärts) |
| `jetnah5` | Aircraft, Military, F16, Falcon, Fly By 02 | 2963353b-b2f3-41ea-a48c-7d687543a975 | `nato` | Raute über dem Wolkenmeer; Alarmstart; Rolle, freie Kurve und abdrehende Begleiter; Neigen nach links und rechts |
| `jetnah8` | Aircraft, Military, F22, Raptor, Fly By 02 | d2746d03-9fd8-4719-96c3-df8b7b78adcf | `nato` | Jets ziehen über dem Europaplatz davon; Formation mit der Lücke zieht vorbei |
| `jetzug2` | Aircraft, Military, Aircraft, Combat Jet, FA18 Hornet, Takeoff, Two Jets | 56b15249-6e46-469f-b269-9796eb0b79d5 | `nato` | Der deutsche Jet kippt aus der Raute |
| `jetinnen3` | Aircraft, Interior, Jet, Commercial, Cabin Cockpit 01 | d0e873a7-8f89-4254-80a5-541eefd3ed79 | `nato` | Raumton über den Wolken: Triebwerk |
| `hoehenwind1` | Wind, General, Paragliding, Flight, Wing POV, Wind Blowing, Constant, Soft 01 | 01549fb1-f3bb-425d-bd9a-28af7421666b | `nato` | Raumton über den Wolken; Flug des Schreibens; Flug um die Kuppel |
| `boe1` | Wind, Gust, Designed Wind Gust, Short | 25e63608-4273-4923-ac0e-285e911069b0 | `nato` | Druck im Überflug und an der Linse; Kamera fällt; Wolken |
| `gischt2` | Water, Spray, Hose, Spray, High, Pressure, On surface | 4e4362ea-2ab3-4cbc-9e2b-68a57f79dac0 | `nato` | Gischt im Sog; Rotorwind auf dem nassen Stein |
| `gischt3` | Water, Spray, Garden Sprinkler, Moving, Leafs, Stone Surface | fb0c65ed-0bf4-4881-88d1-72e54ce88caf | `nato` | Gischt im Sog, helle Lage |
| `decke1` | Cloth, Flap, Flap, Blanket, Whoosh | abbebdeb-4c88-494f-93cc-f8af838a84b6 | `nato` | Flaggenschlag im Sog und hinter dem deutschen Jet; Flaggen klappen auf |
| `flagge6` | Cloth, Flap, Flag, Sail, Flutter, Heavy, Hard | ec46098e-b3a9-4a7a-8802-e7388c911da8 | `nato` | schweres Flaggentuch schlägt um |
| `flagge1` | Cloth, Flap, Flag, Flapping In Light Wind | a4f698a5-aaac-4e87-b931-b6da9270d36e | `nato` | zwanzig Flaggen gehen hoch |
| `flagge5` | Cloth, Flap, Flag, Sail, Flutter, Light, Soft | ab676fd8-abf7-4bdb-9eb1-3f5aedbb87e6 | `nato` | Raumton: fernes Flaggentuch |
| `feldwind1` | Wind, General, Open Field, Wide Noise 02 | 2e81cea6-8894-4fbd-9960-957e16cd0ee4 | `nato` | Raumton: Wind auf dem Platz |
| `papierflug1` | Paper, Flutter, Flapping, Thin | 8bb08e39-6213-4ef1-a19b-7ed93abb77c7 | `nato` | Schreiben flattert |
| `papiergriff1` | Paper, Handle, Money, Five Dollar Note, Grab, Snatch | 069e0379-1d4f-46fd-873f-591c691f1533 | `nato` | Hand greift das Schreiben (dreimal) |
| `papiergriff2` | Paper, Handle, Paper Airplane, Pick Up 03 | a9768940-e6ec-4322-b65f-edcc06e572ab | `nato` | Hand lässt das Schreiben los |
| `papiergriff3` | Paper, Handle, Map, Sheet, Grab, Crease, Movement, Rustle | be44dd4a-b85e-419f-a241-2be11c0917a7 | `nato` | Griff ins Papier, zweite Lage |
| `papierluft` | Swooshes, Swish, Whoosh, Multiple, Paper | 7e438faa-017d-4790-b173-4e12848c5154 | `steuern_popup` | Wischer mit dem Schreiben |
| `schalter1` | Mechanical, Switch, Light Switch, On, Large, Empty Warehouse, Reverberant 01 | 202b9eb7-1024-4ea6-9e66-da367dfac414 | `nato` | Plenarsaal: Hall der ersten Reihe |
| `schalter2` | Mechanical, Switch, Light Switch, On, Large, Empty Warehouse, Reverberant 02 | 62532484-3046-4882-967f-adad3dd119b8 | `nato` | Plenarsaal: Hall der zweiten Reihe |
| `schalter3` | Mechanical, Switch, Light Switch, Warehouse, Flick, Reverb | e1f7e5f9-8123-4a33-bd62-f05c587c7d2d | `nato` | Plenarsaal: Lichtschalter |
| `schalter4` | Mechanical, Switch, Toggle, Big | 2c724d76-8861-42d8-bef4-50284877c552 | `nato` | Fahrzeuglichter, roter Mast, Scheinwerfer, kaltes Licht auf dem leeren Mast, Fristen, 31. Lampe |
| `schein2` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | `nato` | Körper des roten Masts |
| `stiefel1` | Footsteps, Human, Boot, Soldier, Single Stamp | deab93ea-2e35-4e4b-96f3-3bc061d141bb | `nato` | Tiefe der Stiefeltritte und der Münzen |
| `stiefel2` | Footsteps, Human, Boots, Concrete, Jump, Land, Close | 61d82ff9-25db-4bbb-9506-3346eda272d8 | `nato` | Figuren treten an, Hacken zusammen |
| `stiefel3` | Footsteps, Human, Boots, Cobblestone, Jump, Land, Close | 705bd71b-32a8-4264-8fca-1ca286e47d0c | `nato` | Figuren treten an, Hacken zusammen |
| `stiefelgang1` | Footsteps, Human, Concrete, Boots | 952fa8a0-874e-457f-9d92-09fb0bf9d923 | `nato` | Schritte des Soldaten mit der deutschen Flagge |
| `stiefelnass1` | Footsteps, Human, Boots, Wet Dirt Ground, Steps, Walking | 31ebd6fd-4a9c-4d83-8231-c2be76ad606d | `nato` | nasser Anteil dieser Schritte |
| `uniform1` | Cloth, Handle, Vest, High Visibility, Shake | 36547f4a-6b00-4c10-ab78-eac3f302506c | `nato` | zurzeit nicht im Film (war Stoff der Kehrtwende) |
| `uniform2` | Cloth, Movement, Jacket, Polyester, Foley, Movement | 4f75839e-d3eb-4650-b8be-b7060dc280d0 | `nato` | Hände heben: Stoff |
| `armwurf1` | Fight, Cloth, Arm Whoosh, Clean | f7461a2e-821a-48b7-b6b8-1abeebc0c5c0 | `nato` | Salut |
| `armwurf2` | Fight, Cloth, Arm Whoosh, Little Fabric Noise 04 | 51d6bb99-d3db-4e13-b668-709b000f892d | `nato` | Salut; der Letzte hebt die Hand |
| `tuchgriff1` | Cloth, Handle, Foley Set Fabric, Jacket, Grab | 7c01e560-9757-4f23-886b-6d0d99a4b94e | `nato` | Salut; Stoff in die Arme nehmen; Griffe |
| `tuchgriff2` | Cloth, Movement, Fast 01 | 0f2f107c-9dbf-4a2e-a649-c5141b0e37c9 | `nato` | Stoff in die Arme nehmen; blaues Band läuft durch die Hände; Hände heben |
| `mastseil1` | Wind, General Flagpole, Flag Mast, Wind Gust, Rope Rattle On Pole | feea8ad6-5701-4f05-860a-f317bb1a59dc | `nato` | Leine und Karabiner schlagen an den Mast |
| `segelseil3` | Rope, Handle, Movement, Sail, Pull, Scraping 02 | 795cc99f-b496-4061-b852-abaa303ee8c1 | `nato` | Leine läuft |
| `segelseil4` | Rope, Handle, Movement, Sail, Pull, Scraping, Light Cloth Movement | 2e2546fa-a93f-4e60-a823-dde19351fbc5 | `nato` | Leine läuft, zweite Lage |
| `rolle2` | Mechanical, Pulley, Winch, Pull, Spinning | f0fcba6b-afeb-4aec-a84f-8ec02ea67df5 | `nato` | Rolle am Mast |
| `karabiner1` | Objects, Misc, Carabiner, Open, Close, Click | b3b2c25d-24d2-4809-8a3b-697a26a062d7 | `nato` | blaues Band wird zugehakt |
| `karabiner3` | Equipment, Sport, Climbing Gear, Carabiner, Metal, Handling 01 | 1d5fb68d-e99b-406b-bed9-82875008dadf | `nato` | goldenes Band reißt auf |
| `rast1` | Mechanical, Latch, Metal Latch, Heavy, Lock, Unlock, MKH 50 | 9bc4f1f1-3aa6-4392-adde-12fa55eda438 | `nato` | Turm rastet ein; Bänder; Schlagbaum oben |
| `rast2` | Doors, Appliance, Appliance, Security Lock, Open, Closing, Heavy Lock | 7f161f60-ac24-402c-8d5c-a20587061610 | `nato` | Turm rastet ein; Tür des Hubschraubers fällt zu; Beginn des Rücklaufs |
| `pzvorbei1` | Vehicles, Military, Tank, MTLB, 02 Movement, Exterior, Pass By Static 01 | 234f6eee-9980-4ae1-ab33-9e16996b8fe9 | `nato` | Panzer rollt heran und vorbei (viermal) |
| `pzvorbei2` | Vehicles, Military, Tank, MTLB, 04 Movement, Exterior, Pass By Static 01 | a10ecb29-d228-4da0-832d-b9ee41290e0c | `nato` | Panzer fährt an |
| `pzkette1` | Vehicles, Military, Tank, BMP 1, 37, Exterior, Normal Movement, Stop, Tracks | e46aca33-20d9-4acf-b7dc-d916b968591c | `nato` | Quietschen beim Bremsen |
| `pzkette2` | Vehicles, Military, Tank, BMP 1, 35, Exterior, Slow Movement, Stop, Tracks | 97954329-1538-45c9-926d-e08332add5e3 | `nato` | Kettenrasseln unter jeder Fahrt |
| `pzleer1` | Vehicles, Military, Tank, T-72, Exterior, Engine Idle, 1200 Rpm, Close | 10b6dfca-75c8-4fac-a65b-75afbf566f48 | `nato` | Leerlauf auf dem Zifferblatt, neben den Münzen und vor dem Schlagbaum |
| `feder2` | Vehicles, Suspension, Car, Spring, Movement, Bounce, Metal, Creak | 12aa217e-7b22-471a-b45c-7de46270de94 | `nato` | Federung von Panzer und Flugzeug |
| `servo1` | Motors, Servo, Big Servos, Robot Movements, Indsutrial Machines, Factory | ffb425be-de20-44b3-b393-867fc4c929ec | `nato` | Turm dreht; Türme im Außenring |
| `turm1` | Vehicles, Military, Tank, BMP 1, 18, Interior, Turret Rotate, Mechanical, Close 01 | c5340682-70ee-460f-b27e-e7bc395acd5d | `nato` | Turm dreht: Mechanik |
| `hydr1` | Mechanical, Hydraulic & Pneumatic, Electronic Shelf, Adjustable, Move Up, Move Down, Fast, Long | a28af7a8-98d3-433a-8ba9-83c170183284 | `nato` | Schlagbaum: Antrieb; Startbehälter |
| `hydr2` | Machines, Elevator, Truck Arm, Raising 01 | 1e40d662-5c4a-4c34-a359-bb2c0011dffe | `nato` | Startbehälter richten sich auf |
| `heli3` | Aircraft, Helicopter, Idle, Hover, Take Off, Fly Away, Eurocopter AS350 B2 Squirrel 02 | 6e1e19e4-3e18-4154-89ab-b36cd7a4f64c | `nato` | Hubschrauber (Hauptlage) |
| `heli5` | Aircraft, Helicopter, Chopper. Standing Still, Close, Loop | cf93bd14-0ad1-4e13-82d4-adeeb02c2d5c | `nato` | Hubschrauber: Rotorschlag |
| `frachter2` | Aircraft, Jet, Exterior, Passby, Takes Off At Runway, Close | d47bee57-0d37-426d-aaaa-25651ea4fc3d | `nato` | Transportflugzeug rollt, bremst, Triebwerke laufen aus |
| `frachter4` | Motors, Turbine, Jet Engine, Runway | 428213df-2718-4a99-8a06-202db2d9cb94 | `nato` | Transportflugzeug: Triebwerk, zweite Lage |
| `luftbremse2` | Air, Burst, Bus, Air Brake, Compressor, No Engine | fdc50c55-dd99-40c2-ba8d-5c496c61c265 | `nato` | Transportflugzeug steht |
| `bremsquietsch1` | Vehicles, Brake, Car, Hearse V8, Approach To Stop, Tire Squeal, Idle | 8b91d98b-59c3-4a60-8cb2-6d6ad427043a | `nato` | Transportflugzeug bremst |
| `klotz2` | Wood, Impact, Wooden Post, Drop On Concrete Ground 03 | 2daa0601-2308-4a9f-ae39-36be4d0ae47c | `nato` | Bremsklotz |
| `klotz3` | Wood, Impact, Wooden Post, Drop On Concrete Ground 02 | 8c93693e-90c0-41e5-8c1a-f497f434c788 | `nato` | zweiter Bremsklotz |
| `platteschub1` | Stone, Slab, Scrape 05 | b7597737-2083-492a-b153-328e87ece7e1 | `nato` | Bremsklötze rutschen über den Beton |
| `klick1` | Mechanical, Switch, Tiny, Toggle | b3e1b844-0ce9-469f-b4a7-26be3c830845 | `nato` | Randlichter und grüne Lampen: Relais |
| `lampe1` | Mechanical, Switch, Light Switch, On, Off, Perspective, Soft, Hard | cd61795e-5df9-481d-8a74-40d20a7411ca | `nato` | Randlichter und grüne Lampen: Körper |
| `muenzstein1` | Objects, Coin, Money, Single, Drop On Concrete 01 | 25ad8abb-cc16-4d8f-b811-537e2697beb2 | `nato` | Münze wird hochgeschnippt (tiefer gestimmt) |
| `muenzstein3` | Objects, Coin, Money, Australian Coin, Down On Hard Surface 02 | 60de0372-4154-4c50-9b40-75999e79b694 | `nato` | zehn Münzen: Aufschlag (tiefer gestimmt) |
| `muenzstein2` | Objects, Coin, Money, Australian Coin, Down On Hard Surface 01 | 2248ab91-c616-40ad-8134-11d86757f61b | `nato` | zehn Münzen: Nachdrehen; letzte Münzen rollen aus |
| `pfuetze1` | Water, Splash, Drop Stone Into Puddle | 8767698f-80d4-479b-ad30-c531edbe72be | `nato` | Spritzwasser der Münzen |
| `pfuetze2` | Water, Splash, Rock Thrown In Puddle | d9ab78f4-bbf6-4514-887a-309430a4ba73 | `nato` | Spritzwasser der Münzen |
| `muenzfall1` | Objects, Coin, Falling Coins | 3d901da6-d83f-4c76-bb8b-2c163e633e1a | `nato` | Münzsturz (Hauptlage) |
| `muenzfall3` | Money, Coins, Drop On Concrete 03 | dd565b07-6689-42d5-a0b0-2802b51ed853 | `nato` | Münzsturz |
| `muenzhaufen1` | Objects, Coin, Gathering Piles Of Coins | a9c72434-83d8-4878-8b20-f437c92e498e | `nato` | Münzsturz: Haufen setzt sich |
| `muenzhaufen2` | Objects, Coin, Ceramic, Box, Pour, Movement | 52683831-2d9c-4f02-ad53-a42c4b532faa | `nato` | Münzsturz (erste Welle und Schüttung); hüpfende Münzen |
| `muenzreihe1` | Objects, Coin, Money, Coins, Stack, Slow | e600d5bc-881e-4559-85d5-382533817807 | `nato` | letzte Münze (dieselbe Aufnahme wie `euro2`) |
| `beben1` | Natural Disaster, Earthquake, Tremor, Rumble | 7963f0f3-77fc-4cea-b89b-5bbe8e0ccf33 | `nato` | Boden bebt |
| `dumpf1` | Cloth, Impact, Cotton T Shirt, Touch, Hit, Body, Chest, Deep, Tap | 592c2c17-b7b9-4352-9a26-e3cc3e89e9e7 | `maenner45` | gepolsterte Tiefe schwerer Treffer |
| `balken1` | Metal, Impact, Metal Bar, Hit, Place Down, Heavy | 96b397b6-413d-46de-a070-b60a6153e55e | `nato` | Schlagbaum schlägt auf |
| `balken3` | Doors, Gate, Metal, Big, Outdoor, Close | 05e4cf31-dbd1-455e-884e-5eae51212cbf | `nato` | Schlagbaum: Nachklappern |
| `balken4` | Metal, Impact, Heavy, Metal Pole | 9792b210-2223-4770-b17c-60868b1475bb | `nato` | Schlagbaum schlägt auf (Hauptlage) |
| `zisch1` | Designed, Whoosh, Air, Passby, Fast | 558b9994-34c0-4026-8e1f-20914ff21106 | `nato` | Luftzug: Posten huschen vorbei, Münze an der Linse, Tragfläche, Rolle, Neigen, Wolkenfetzen |
| `ruecksog1` | Swooshes, Whoosh, Transitions, Reversed, Low Swoop 02 | c2184872-843f-4d39-a750-9ac5e4a6f927 | `nato` | Rücklauf |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | `zeichen` | leiser Glaston der 31. Lampe, passend zur Musik gestimmt |
| `stoff8` | Swooshes, Whoosh, Airy, Cloth, Movement 01 | 748830dc-0209-40a9-a005-118c5b10a1ae | `zugewandert` | steht im Skript als Wischer bereit, zurzeit nicht im Film |
| `stoff9` | Swooshes, Whoosh, Airy, Cloth, Movement 02 | e8991406-c5c6-4c43-8e79-db1dc451a94b | `zugewandert` | steht im Skript als Wischer bereit, zurzeit nicht im Film |

Geprüft und als Reserve notiert, im Film nicht verwendet: `balken2` f317ecc2-5aec-4447-bd23-f240b98d153b, `beben2` fac77adb-2edf-4e8c-8430-7f0fe3c05817, `beben3` 75a712eb-48d7-44fe-9abd-4b10397365b8, `boe2` ee48e010-2321-4e14-8f4f-532eaf57fcd7, `feder1` 51fd1095-c8b6-49a6-9abb-2f73c4393888, `flaggensturm1` 112eea04-b0fd-4411-bdb9-a4801c5b8614, `flaggensturm2` 3760f75e-8199-4281-b249-324d517fc749, `flaggensturm3` f2e146b5-c24c-40fa-b8bf-4c9b76cd1fcb, `frachter1` ee71eea0-f068-43c4-92e3-e2b9185169a8, `frachter3` 3f19841c-61c3-470c-82e4-4f5d3ce2f76d, `gischt1` d412d5e2-8af3-4e28-b71b-99232ce6f3fc, `heli1` 439643e9-fdce-4746-8fae-3f36e550be23, `heli2` 4ca2248f-5e44-40ef-b63a-9c7eca1ac1ba, `heli4` 89c548f4-eeb5-4dff-95b1-90769a5d97af, `heli6` 32dd92f5-91ea-40b0-96ad-0f3bd4aa8a5d, `hoehenwind2` 2e839fcf-3e84-4c92-8cd3-b3fb62fdfe13, `hydr3` 0306364a-829f-4d3e-9ca6-0f87dc66fb42, `jetfern1` 1385b9ab-aa87-4219-8f00-78ee0c496524, `jetfern2` f167b6ab-d0f4-462c-a4ac-efe98d4750e5, `jetfern3` bd05c439-2902-4b7b-859d-e56e749ddd56, `jetinnen1` f2f67419-b2c4-4ab9-9f52-bb2d84d90a00, `jetinnen2` c30fdad3-3b8e-4ecc-9aee-40a9dc26ca36, `jetnah2` b940a956-08e6-42e1-96e6-1aea92ff2a57, `jetnah4` afe6145e-dc22-4191-855e-c648004c4a93, `jetnah6` da6a1527-fa97-469b-a1d8-cf04446bc29f, `jetzug1` 0c3e56aa-58eb-47ce-bd82-2297abe001cb, `jetzug3` dbcb500d-ebbd-4fcd-9435-c732ff9f3392, `jetzug4` d6ad2849-d7f3-4502-b51c-68f32fce86b4, `klick2` ab33e364-877b-4add-bcef-7ae44f0b6aea, `klotz1` f1fd2dde-743f-48af-8617-c766aab63666, `luftbremse1` 5ff9a63c-6a8d-4bcb-bae2-45fedceb367e, `muenzdreh1` f551d27c-e5f1-4849-b895-6c50c1fcd32a, `muenzfall2` 9f796a72-6f22-4b08-bb31-59d7c5e8be29, `papierflug2` b19024d3-0cbe-4cff-b584-4cf186569443, `pzan1` caf32324-d4b7-45d3-bee4-36c83bfbc7b8, `pzan2` 740ea78c-6043-4ee4-a387-90c5b0ecc36c, `pzbremse1` 3976620d-08db-42d7-8060-15c24634ff79, `pzbremse2` 46bc2212-9194-4c72-9248-5d6c587cb111, `pzleer2` 81ee610c-0f0e-4c01-a3bf-f7ef294771aa, `pzquietsch1` a5ad49fa-ff70-4e7a-b09d-ba57b18d253b, `relais1` f3c2426d-3b02-4132-8d88-e43326f8fc64, `relais2` 3e2cc8f6-1b42-4e3d-896a-c143a10d12a0, `ruecksog2` 14f0f3a4-cc2b-4d8b-b453-49fd070c591d, `schein1` 7e920b03-3f1f-4121-9a35-437d5b2b218e, `schein3` 72d083cc-5576-44f5-818d-8df37e74f7e3, `segel1` 0b5b79f6-0a1d-4ad2-bcd5-ad08607a82b2, `stiefelgang2` b8c0531b-c9b6-48fd-9e85-2efe40f66883, `stiefelsprung1` 8ed31500-7c5e-4318-ac6d-bd37d8e6aca6, `tor1` 31e31ee7-7461-4b4f-bded-e69d36b788d0, `tor2` 5a08ffa4-4843-472f-921d-e841d559940d, `tor3` b2889c78-ee91-48f3-b3a3-03b56481cec1, `trupp1` 60b227e2-39ef-45ce-af41-7e62e75def6a, `trupp2` 24d4105f-e8e5-4bea-abf2-4955a48a4d4f, `turm2` 3f05c6ae-a59a-48e2-8378-e82b2979d059, `turm3` 317ea53f-8d4f-4df3-9aa9-7e9ea6ebfd1f, `uhr1` f77648c3-b7cb-4bb0-b288-993d8156485c, `uhr2` d7122fbb-bfcf-45bc-be99-16a5e95288f1, `zisch2` 2ff73d0e-7230-4c47-95db-f59092a18a8a, `zisch3` 4f742697-024b-4902-b7c1-d90563376156.

Davon liegen fertig gewandelt in `nato/sfx/`: `balken2`, `beben3`, `feder1`, `hydr3`, `jetfern1`, `jetfern2`, `jetnah2`, `jetnah6`, `jetzug4`, `klick2`, `klotz1`, `luftbremse1`, `muenzdreh1`, `muenzfall2`, `papierflug2`, `pzbremse1`, `pzbremse2`, `relais1`, `relais2`, `ruecksog2`, `schein1`, `schein3`, `segel1`, `stiefelsprung1`, `tor2`, `tor3`, `uhr1`, `zisch2`, `zisch3`.

Was bei der Prüfung auffiel: `jetfern2` rauscht und hat eine Lücke, `jetfern3` hat tiefe Störtöne, `frachter4` und `jetinnen2` pfeifen gleichmäßig bei etwa 1 bis 2,5 kHz (`frachter4` ist deshalb nur als leise zweite Lage dabei), `trupp1` ist verrauscht, `gischt1` enthält Motorbrummen, `heli6` ist zu fern. Hörbare Sprache war in den verwendeten Ausschnitten im Spektrogramm nicht zu erkennen.

## Ablaufplan (schreibt `audio_nato_fahnen2.py -v`)

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, bevor die Geräusche der Stimme ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,00 | Raumton auf dem Platz: Wind und fernes Flaggentuch | `feldwind1` `flagge5` | -36.0 |
| 0,25 | Gischt fegt über den nassen Stein | `gischt2` `gischt3` | -7.0 |
| 0,37 | Die deutsche Flagge schlägt im Sog um | `decke1` | -4.5 |
| 0,52 | Vier Jets donnern über Masten und Kamera hinweg (schon am Ende des Films zu hören) | `jetnah1` `jetnah7` `jetnah3` `boe1` | -1.5 |
| 0,52 | Alle Flaggen schlagen um | `flagge6` | -4.0 |
| 0,93 | Die Kamera reißt durch die Wolke | `boe1` | -9.0 |
| 1,57 | Vier Jets ziehen in der Raute über das Wolkenmeer | `jetnah5` | -13.0 |
| 2,14 | Der deutsche Jet kippt aus der Raute | `jetzug2` `dumpf1` | -6.5 |
| 3,11 | „austritt“: Er fegt dicht an der Linse vorbei, dahinter steht der deutsche Mast | `jetnah9` `jetnah3` `boe1` | -2.5 |
| 3,19 | Die deutsche Flagge schlägt hinter ihm um | `decke1` | -6.0 |
| 3,92 | Die Hand lässt das Schreiben los, der Sog reißt es mit | `papiergriff2` `papierflug1` | -9.0 |
| 3,98 | Das Schreiben flattert dicht vor der Kamera | `papierflug1` `hoehenwind1` | -13.0 |
| 4,55 | Ein Posten huscht dicht am Schreiben vorbei | `zisch1` | -14.5 |
| 5,38 | Ein Posten huscht dicht am Schreiben vorbei | `zisch1` | -14.5 |
| 6,29 | Die zweite Hand greift das Schreiben aus der Luft („genügen“) | `papiergriff1` `papiergriff3` `tuchgriff1` | -6.5 |
| 6,91 | Das Schreiben streicht dicht an der Linse vorbei | `papierluft` | -12.0 |
| 7,20 | Die Kamera zieht um die Kuppel | `hoehenwind1` | -19.0 |
| 9,30 | Im Plenarsaal gehen die Lichter aus („abstimmen“) | `schalter3` `schalter1` | -8.5 |
| 9,38 | Die zweite Reihe geht aus | `schalter3` `schalter2` | -10.5 |
| 9,93 | Das Schreiben streicht wieder vorbei | `papierluft` | -13.0 |
| 10,35 | Die Flaggen gehen hoch | `flagge1` | -18.5 |
| 10,44 | 1949: Zwölf Gründer stehen an ihren Masten | `stiefel3` `stiefel2` `stiefel1` | -10.0 |
| 10,86 | 1952: Neue Mitglieder treten an ihre Masten | `stiefel2` `stiefel1` | -14.0 |
| 11,08 | 1955: Deutschland tritt an | `stiefel2` `stiefel1` | -13.0 |
| 11,38 | 1982: Neue Mitglieder treten an ihre Masten | `stiefel3` `stiefel1` | -14.0 |
| 11,60 | 1999: Neue Mitglieder treten an ihre Masten | `stiefel3` `stiefel2` `stiefel1` | -13.0 |
| 11,80 | 2004: Neue Mitglieder treten an ihre Masten | `stiefel2` `stiefel3` `stiefel1` | -11.5 |
| 12,49 | 2024: Neue Mitglieder treten an ihre Masten | `stiefel3` `stiefel2` `stiefel1` | -12.0 |
| 13,71 | Die Fahrzeuge im Außenring schalten ihre Lichter ein | `schalter4` | -12.5 |
| 13,80 | Alle 32 salutieren gleichzeitig („ausgetreten“) | `armwurf1` `armwurf2` `tuchgriff1` | -7.5 |
| 14,92 | Der deutsche Panzer rollt auf das Zifferblatt | `pzvorbei1` `pzkette2` | -12.0 |
| 14,92 | Er bremst und nickt | `pzkette1` `feder2` `dumpf1` | -11.5 |
| 14,92 | Der Motor läuft im Leerlauf | `pzleer1` | -20.0 |
| 15,10 | Der Turm dreht einmal ganz herum | `servo1` `turm1` | -14.0 |
| 16,62 | Der Turm rastet auf der 12 ein („Mitglied“) | `rast1` `rast2` `dumpf1` | -6.5 |
| 17,34 | Die Kamera fällt zum deutschen Mast | `boe1` | -13.0 |
| 17,55 | Zug 1 an der Leine | `segelseil3` `segelseil4` | -12.0 |
| 17,57 | Die Leine löst sich | `mastseil1` | -11.0 |
| 17,84 | Zug 2 an der Leine | `segelseil3` `segelseil4` | -12.3 |
| 18,13 | Zug 3 an der Leine | `segelseil3` `segelseil4` | -12.6 |
| 18,43 | Zug 4 an der Leine | `segelseil3` `segelseil4` | -12.9 |
| 18,45 | Der Karabiner schlägt an den Mast | `mastseil1` | -14.0 |
| 18,72 | Zug 5 an der Leine | `segelseil3` `segelseil4` | -13.2 |
| 18,88 | Das goldene Band reißt bei Deutschland auf („weg“) | `karabiner3` `rast1` `dumpf1` | -9.0 |
| 19,09 | Zug 6 an der Leine | `segelseil3` `segelseil4` | -13.5 |
| 19,20 | Die Soldaten nehmen den Stoff in die Arme | `tuchgriff1` `tuchgriff2` | -11.0 |
| 20,24 | Ein Mast glüht rot auf („einen“) | `schalter4` `schein2` | -8.0 |
| 20,66 | Reihum richten sich alle Türme aus | `servo1` `turm1` | -13.5 |
| 20,68 | Scheinwerfer im Außenring flammen auf | `schalter4` | -12.0 |
| 20,84 | Die Startbehälter richten sich auf | `hydr2` `hydr1` | -14.5 |
| 20,86 | Scheinwerfer im Außenring flammen auf | `schalter4` | -12.0 |
| 21,12 | Kaltes Licht fällt auf den leeren deutschen Mast | `schalter4` | -8.5 |
| 21,21 | Alarmstart: Zwei Jets steigen dicht über die Kamera („alle“) | `jetnah9` `jetnah5` | -2.5 |
| 21,62 | Es schließt sich an Deutschland vorbei | `klick1` `lampe1` | -14.0 |
| 21,86 | Eine Flagge schlägt durchs Bild | `flagge6` | -7.0 |
| 22,08 | Die zwei Jets ziehen über dem Europaplatz davon | `jetnah8` | -6.5 |
| 22,11 | Ein Soldat trägt die deutsche Flagge zum Europaplatz | `stiefelgang1` `stiefelnass1` | -12.0 |
| 22,39 | Ein Soldat trägt die deutsche Flagge zum Europaplatz | `stiefelgang1` `stiefelnass1` | -12.5 |
| 22,67 | Ein Soldat trägt die deutsche Flagge zum Europaplatz | `stiefelgang1` `stiefelnass1` | -13.0 |
| 22,95 | Ein Soldat trägt die deutsche Flagge zum Europaplatz | `stiefelgang1` `stiefelnass1` | -13.5 |
| 23,34 | Europaflagge und deutsche Flagge werden gehisst | `segelseil3` `rolle2` | -14.0 |
| 23,76 | Beide Flaggen klappen auf | `decke1` | -11.0 |
| 23,95 | Das blaue Band läuft durch die Hände | `tuchgriff2` | -17.0 |
| 24,07 | Sechs Soldaten treten vor und schließen die Hacken | `stiefel3` `stiefel2` `stiefel1` | -14.0 |
| 24,39 | Sechs Soldaten treten vor und schließen die Hacken | `stiefel2` `stiefel1` | -13.0 |
| 24,71 | Sechs Soldaten treten vor und schließen die Hacken | `stiefel2` `stiefel3` `stiefel1` | -12.0 |
| 24,80 | Das blaue Band wird zugehakt („EU“) | `karabiner1` `rast1` | -8.5 |
| 25,40 | Der Rotorwind peitscht das Wasser auf | `gischt2` | -16.0 |
| 25,91 | Die Schiebetür fällt hinter dem US-Soldaten zu | `rast2` `dumpf1` | -9.0 |
| 26,86 | Der Hubschrauber kommt ins Bild, hebt ab und fliegt über den Flugplatz davon | `heli3` `heli5` | -7.0 |
| 29,98 | Die Bremsklötze rutschen über den nassen Beton | `platteschub1` | -13.0 |
| 30,02 | Das Transportflugzeug rollt auf die Kamera zu, dann laufen die Triebwerke aus | `frachter2` `frachter4` | -11.0 |
| 30,02 | Es steht, die Federung nickt | `luftbremse2` `feder2` `bremsquietsch1` `dumpf1` | -7.5 |
| 30,24 | Die Bremsklötze sitzen vor den Rädern | `klotz2` `klotz3` | -7.0 |
| 31,15 | Die Kamera taucht unter der Tragfläche durch | `zisch1` | -13.0 |
| 31,78 | Randlichter: Monat 3 | `klick1` `lampe1` | -17.0 |
| 32,02 | Randlichter: Monat 6 | `klick1` `lampe1` | -17.0 |
| 32,25 | Randlichter: Monat 9 | `klick1` `lampe1` | -17.0 |
| 32,50 | NATO: Nach einem Jahr bleibt die linke Reihe stehen | `schalter4` | -10.0 |
| 32,72 | Randlichter: Monat 15 | `klick1` `lampe1` | -17.0 |
| 32,95 | Randlichter: Monat 18 | `klick1` `lampe1` | -17.0 |
| 33,19 | Randlichter: Monat 21 | `klick1` `lampe1` | -17.0 |
| 33,42 | Stützpunkte: Nach zwei Jahren ist die rechte am Ziel | `schalter4` | -10.0 |
| 34,46 | Eine Münze wird hochgeschnippt | `muenzstein1` | -12.5 |
| 34,99 | Sie zieht so dicht an der Linse vorbei, dass sie das Bild füllt | `zisch1` | -8.0 |
| 36,00 | Münze 1 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze1` | -8.5 |
| 36,27 | Münze 2 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze2` | -8.3 |
| 36,55 | Münze 3 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze1` | -8.2 |
| 36,82 | Münze 4 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze2` | -8.1 |
| 37,09 | Münze 5 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze1` | -7.9 |
| 37,36 | Münze 6 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze2` | -7.8 |
| 37,64 | Münze 7 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze1` | -7.6 |
| 37,91 | Münze 8 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze2` | -7.5 |
| 38,18 | Münze 9 schlägt auf den nassen Stein | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze1` | -7.3 |
| 38,45 | Münze 10 schlägt auf den nassen Stein und taumelt aus („Euro“) | `muenzstein3` `muenzstein2` `stiefel1` `pfuetze2` | -5.5 |
| 39,85 | Der Boden bebt | `beben1` | -12.0 |
| 40,36 | Die zehn Münzen hüpfen und klirren | `muenzhaufen2` | -15.0 |
| 40,72 | Die zehn Münzen hüpfen und klirren | `muenzhaufen2` | -13.5 |
| 41,10 | Die zehn Münzen hüpfen und klirren | `muenzhaufen2` | -13.0 |
| 41,20 | 1.690 Münzen stürzen herab und häufen sich | `muenzhaufen2` `muenzfall1` `muenzfall3` `muenzhaufen1` | -5.5 |
| 41,42 | Der deutsche Panzer rollt ins Bild | `pzvorbei1` `pzkette2` | -6.5 |
| 41,42 | Der Motor läuft im Leerlauf | `pzleer1` | -20.0 |
| 41,42 | Er bremst neben den Münzen und nickt | `pzkette1` `feder2` `dumpf1` | -8.0 |
| 42,44 | Die letzten Münzen rollen aus | `muenzstein2` `muenzreihe1` | -13.0 |
| 44,16 | Das Schreiben fliegt zum Posten | `papierluft` `papierflug1` | -14.0 |
| 44,26 | Der Schlagbaum schwingt auf | `hydr1` `rast1` | -11.0 |
| 44,28 | Er greift es | `papiergriff1` `tuchgriff1` | -9.0 |
| 45,50 | Der Panzer rollt so dicht vorbei, dass er das Bild füllt | `pzvorbei1` `pzkette2` | -5.0 |
| 46,14 | Der Schlagbaum schlägt in die Gabel | `zisch1` `balken4` `balken1` `dumpf1` `balken3` | -6.0 |
| 46,52 | Der gewendete Panzer rollt heran | `pzvorbei1` `pzkette2` | -11.0 |
| 46,60 | Reihum heben dreißig Soldaten die Hand | `tuchgriff2` `uniform2` | -19.0 |
| 46,62 | Der Motor läuft im Leerlauf | `pzleer1` | -21.0 |
| 46,62 | Er bremst vor dem Schlagbaum und nickt | `pzkette1` `feder2` `dumpf1` | -9.5 |
| 46,70 | Lampe 1 von 31 | `klick1` `lampe1` | -15.5 |
| 47,00 | Lampe 6 von 31 | `klick1` `lampe1` | -14.9 |
| 47,26 | Lampe 11 von 31 | `klick1` `lampe1` | -14.4 |
| 47,51 | Lampe 16 von 31 | `klick1` `lampe1` | -13.8 |
| 47,74 | Lampe 21 von 31 | `klick1` `lampe1` | -13.3 |
| 47,98 | Lampe 26 von 31 | `klick1` `lampe1` | -12.8 |
| 48,16 | Lampe 30 von 31 | `klick1` `lampe1` | -12.2 |
| 48,76 | Der letzte hebt die Hand („Ja“) | `armwurf2` | -11.0 |
| 48,80 | Die 31. Lampe geht an | `schalter4` `lampe1` `glas1` | -6.0 |
| 49,18 | Der Schlagbaum geht auf | `hydr1` `rast1` | -10.0 |
| 49,40 | Der Panzer fährt an | `pzvorbei2` `pzkette2` | -9.0 |
| 49,87 | Die Kamera stößt durch die Wolken | `boe1` | -8.0 |
| 49,90 | Raumton über den Wolken: Fahrtwind und Triebwerk | `hoehenwind1` `jetinnen3` | -32.0 |
| 50,04 | Dafür: Wolkenfetzen rasen vorbei | `zisch1` | -12.0 |
| 51,20 | Dafür: Er rollt einmal um die Längsachse | `zisch1` `jetnah5` | -13.0 |
| 52,31 | Dafür: Er zieht eine weite, freie Kurve („freier“) | `jetnah5` | -11.0 |
| 53,40 | Ein fünfter Jet wischt von rechts nach links dicht an der Linse vorbei | `jetnah3` `jetnah1` `boe1` | -5.0 |
| 53,58 | Dagegen: Wolkenfetzen rasen vorbei | `zisch1` | -12.0 |
| 54,57 | Dagegen: Begleiter 1 dreht nach rechts ab | `jetnah5` `zisch1` | -12.0 |
| 55,17 | Dagegen: Begleiter 2 dreht nach rechts ab | `jetnah5` `zisch1` | -12.0 |
| 56,45 | Dagegen: Begleiter 3 taucht unter dem Jet hindurch nach links weg | `jetnah5` `zisch1` | -12.0 |
| 57,32 | Die Formation mit der Lücke zieht vorbei | `jetnah8` | -8.0 |
| 57,66 | Der Jet neigt sich zur Formation („Drinbleiben“) | `zisch1` `jetnah5` | -10.5 |
| 58,47 | Der Jet neigt sich zum freien Himmel („Rausgehen“) | `zisch1` `jetnah5` | -10.5 |
| 60,26 | Alles hält an und läuft rückwärts | `rast2` `dumpf1` | -10.0 |
| 60,92 | Rücklauf: Der Jet zieht zurück in die Lücke, alle vier schießen rückwärts an der Kamera vorbei | `jetnah9` `ruecksog1` | -5.5 |
| 61,14 | Die Kamera stürzt durch die Wolken zurück zum Platz | `boe1` | -8.0 |
| 61,34 | Die Flaggen fallen zurück in den Wind | `flagge6` | -10.0 |
| 61,36 | Die deutsche Flagge steigt wieder an ihren Platz | `segelseil3` `rolle2` | -15.0 |
| 62,05 | Das Schreiben ist wieder in der Hand | `papierflug1` `papiergriff1` | -9.0 |
| 62,15 | Rücklauf: Vier Jets fliegen rückwärts über die Kamera davon | `jetnah1` `jetnah9` | -6.5 |
| 62,55 | Die Flagge ist oben, die Leine schlägt an | `mastseil1` | -11.0 |
<!-- Plan Ende -->
