# Geräusche „Kennst du alle 6 Zeichen auf deinem Feuerwerk?“

Stand: 28.12.2026, Mischung zum fertig umgebauten Film. Mischung mit `python feuerwerk/audio_feuerwerk.py -v` (rund anderthalb Minuten, mit Prüfwerten und Ablaufplan). Ausgabe `mix_feuerwerk_music.flac` (mit Musik) und `mix_feuerwerk_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 2.827.636 Samples (58,909 s = 27 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel höchstens −1 dBTP. Alles liegt auf einem Ringpuffer: Was am Ende ausklingt, klingt am Anfang weiter.

**Nur gemessen, noch nicht angehört:** Ausgewählt, eingepasst und geprüft wurden die Aufnahmen allein nach Titel, Spektrum, Pegel und Zeit. Vor dem Rendern muss jemand die Mischung mit dem Bild zusammen anhören, am besten auf dem Handy.

**Zeiten aus dem Film:** Sie kommen aus `ereignisse.json` (`window.EREIGNISSE`, Form `[{modul, t, bis, art, x, staerke}]`) und dem Kameratempo in `fahrt.json`. Nach jeder Änderung an einer Station im Hauptordner neu erzeugen und mischen:

```
node feuerwerk/werkzeug/kamera.mjs <kam.json> --ereignisse
python feuerwerk/werkzeug/kamera.py <kam.json>
python feuerwerk/audio_feuerwerk.py -v --streng
```

`kamera.mjs --ereignisse` baut die Module in Node auf, ohne Browser und ohne Grafikkarte. `--bilddienst` holt dieselbe Liste zur Gegenprobe aus dem echten Film, läuft aber nur, wenn der Bilddienst frei ist. Meldet der Film eine Klangart nicht, springt `ERSATZ` mit den Zeiten aus `BAUEN.md` ein und nennt sie beim Namen; `--streng` bricht dann ab. `ZUSATZ` enthält, was kein Modul meldet: die Blase „Folgen“ (Beginn direkt aus `FOLGEN` in `src/zeit.js`), den Rückflug in die Gasse und zwei Kameraschwünge. Fahrtwind und Schwünge sind dort am lautesten, wo die Kamera laut `fahrt.json` am schnellsten ist (`SPITZE`). `WOERTER` ordnet jeder Meldung eine Klangart zu („stumm“ = bewusst ohne eigenen Klang), `--liste` zeigt die Zuordnung, `AUS` schaltet einzelne Klänge ab.

**Klangwelt:** Unter allem liegt leise eine ferne Silvesternacht mit Winterwind, darüber folgt der Fahrtwind dem Tempo der Kamera. Der Einstieg ist sofort da: Die Zündschnur wächst unter dem letzten Satz an und mündet im ersten Bild in die Zündung, die Rakete faucht weg und zerlegt sich auf „zünden“, sodass ihr Nachhall Toms erste Pause füllt. Beim zweiten Start reißt der Treibsatz die Kamera mit und wird vor der großen Zerlegung kurz leise, damit der Knall Platz hat. Danach hat jede Station einen großen Klang, in den Lesefenstern bleibt es ruhig. Im Karton ist alles dumpf, in der Zeitlupe auch das Bett. Der Nachhall wechselt mit dem Ort: kurz in der Gasse, Echo vom Glasturm auf dem Platz, langes Rollen über der Stadt.

**NEM bleibt unbeantwortet:** Beim NEM erklingen weder ein Ton noch ein Lichtschlag, der Kreisel wird dort sogar leiser. Nichts deutet auf die Lösung hin.

**Musik:** „Displaced“ (Robert Ruth, 110 BPM), Takte ab 0 gezählt: 24 bis 28 mit Bassschlag ab dem ersten Bild, 20 und 21 ohne Schlag beim Sturz und Lesen (10,91 s), 40 bis 43 ab dem ersten Schuss (15,27 s), 20 bis 23 ohne Schlag ab „Finger davon“ und beim NEM (24,0 s), 47 bis 49 ab „Mit P eins“ (32,73 s), 21 und 22 ohne Schlag bei der Raute (39,27 s), 50 bis 54 vom Knall im Karton bis in die Fontäne (43,64 s), 22 und 23 ohne Schlag ab der Schlussfrage (54,55 s). 23 auf 24 läuft im Original genauso weiter. Sub-Bass 8 dB abgesenkt, über 250 Hz 22 dB unter der Stimme.

**Stimme und Mischung:** Tempo und Pausen der Stimme sind unverändert. Die Geräusche weichen ihr im Sprachband (500 bis 4000 Hz) Wort für Wort aus: im ersten Satz auf 7 dB Abstand, im Flug auf 8,5 dB, in den kurzen Augenblicken aus `AKTION` auf 6 bis 9 dB, sonst auf 11 dB. Wo ein Wort genau auf einen Knall fällt („Fünf“, „Airbags“, „acht“, „Meter“), rückt die Stimme etwas näher (`HEBEN`), sodass sie dort mindestens 8 dB über den Geräuschen liegt. In Pausen kommen sie sofort zurück. Höhen der Starts und Zündschnüre sind ab etwa 5 bis 8 kHz gekappt, damit auf dem Handy nichts schrill wird.

**Alle Geräusche stammen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist selbst synthetisiert.** Eine Angabe zu KI-Klängen liefert die Schnittstelle nicht. Gestaltete Klänge der Bibliothek sind `rflug2`, `rflug3`, `licht1`, `spotaus`, `pop`, `pruef1` und `whoosh`. Einen Airbag gibt es dort nicht als eigene Aufnahme, er ist aus Druckluft, Fallschirmstoff und dumpfem Knall gebaut; der Bodenkreisel aus einer nahen, lange brennenden Wunderkerze. Die Dateien liegen nur lokal in `<ordner>/sfx/<name>.48k.wav` und kommen nicht ins Repository. Neu laden: `bash feuerwerk/werkzeug/klaenge.sh` (Liste in `klaenge.txt`), die Aufnahmen anderer Ordner mit `node kit/epidemic.mjs get <ID> <ordner>`.

## Musik mit mehr Action (28.12.2026)

Wie das Zeichen-Quiz Teil 2 (`zeichen3/`), für das der Nutzer „mehr Action“ wollte und dieses Stück gewählt hat, gibt es auch dieses Video zusätzlich mit „Last Level Pt. 2“ von Epidemic Sound. Stimme und Geräusche sind gleich geblieben, die Takte zählen ab 0 der Aufnahme. Gebaut und geprüft wurde nur nach Messwerten, **gehört hat die Mischung noch niemand**. Die bisherige Fassung mit „Displaced“ bleibt in `mix_feuerwerk_music.flac`.

| Name | Stück | ID | Takte im Film | Mischbefehl (aus dem Projektordner) |
|---|---|---|---|---|
| `lastlevel` | „Last Level Pt. 2“, Heyson, 115 BPM, schwerer Electro | c7e81fe9-d904-47e4-8433-cc55798a29ec | 28: 28–29, 98–102, 44–45, 48–52, 59, 72–74, 101–102, 59, 94–95, 74, 90–91, 26–27 | `python feuerwerk/audio_feuerwerk.py --musik=lastlevel` |

Ausgabe ist `mix_feuerwerk_music_lastlevel.flac` (2.827.636 Samples, −14 LUFS, −1,9 dBTP), die Tabelle mit Abschnitten, Hebungen und den Wörtern, für die die Musik kurz Platz macht, steht in `musik/lastlevel.py`. Der Ablaufplan unten gilt für beide Fassungen und wird mit `--musik` nicht neu geschrieben. Die Aufnahme liegt nur lokal in `zeichen3/sfx/kandidaten/elektro/`; neu laden mit `node kit/epidemic.mjs music c7e81fe9-d904-47e4-8433-cc55798a29ec zeichen3/sfx/kandidaten/elektro`.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `band1` | Objects, Tape, Electrical Tape, Pull From Roll | 9590ee7d-64ec-46a3-ab3d-fcdaa82b1840 | `feuerwerk` | Absperrband fliegt heran |
| `band2` | Objects, Tape, Electrical Tape Strip, Long Pull, Stretch, Creak | 14f27834-4ba9-49cb-ac1f-e8b0caf00904 | `feuerwerk` | Band strafft sich, Klebeband zerrt |
| `batterie1` | Fireworks, Commercial, Cake, Battery, Sequence, Long Intervals Between Shots, Shooting Spot | e6df5c8b-eaea-4723-b28c-558911c035f2 | `feuerwerk` | Schüsse, Airbag, Schlag im Karton, Ausbruch |
| `batterie2` | Fireworks, Commercial, Cake, Battery, Sequence, Longer Intervals, Shooting Spot | 4e917b2a-7314-4e2c-9616-265efb065743 | `feuerwerk` | Schüsse, Stoß beim Kreiselsprung |
| `batterie3` | Fireworks, Commercial, Cake, Battery, Sequence, Long Intervals, Shooting Spot | d3eaa882-6c93-4ab8-ba6d-8146d679fa7b | `feuerwerk` | Schüsse, Zündung im ersten Bild, gedämpfte Schläge |
| `bumm1` | Explosions, Misc, Bomb, Explosion, Small, Bang, Detonation 03 | 0f59bf72-207b-4520-b726-ff9fdd819406 | `feuerwerk` | Knall im Karton |
| `bumm2` | Explosions, Misc, Bomb, Explosion, Small, Bang, Detonation 02 | d855f778-e584-4b1d-8201-ab31dcea9700 | `feuerwerk` | Knall des Airbags |
| `fern1` | Fireworks, Commercial, Busy Fireworks Ambience, Distant And Close Explosions, New Years Eve, Berlin 01 | 74df737d-40ac-4cc7-bfc4-1f7245262957 | `feuerwerk` | Bett: einzelne Knalle der Silvesternacht |
| `fern3` | Fireworks, Commercial, New Year Fireworks, Open Window | dc946d56-6e3b-4134-832b-4634ffb2eac9 | `feuerwerk` | Bett: Silvesternacht durch ein offenes Fenster |
| `fernknall1` | Fireworks, Commercial, Explosion, Single Hit, Very Distant 03 | 609a57f0-f05a-4cfa-8ed0-a24cf50330dc | `feuerwerk` | ferne Zerlegungen |
| `fernknall2` | Fireworks, Commercial, Explosion, Single, Distant 02 | 4ec36e91-40e7-479d-bffd-ba9dc15e69b2 | `feuerwerk` | erste Rakete zerlegt sich über der Gasse, ferne Zerlegungen |
| `fernknall3` | Fireworks, Commercial, Explosion, Muffled, Low Sub Hit, Big, Very Distant 02 | b589082f-0f44-45d9-9e8a-645302cef15d | `feuerwerk` | Kronen am Skyline Tower |
| `fizz1` | Fireworks, Commercial, Explosion, Fizz | 9acb27a7-a3a6-46e5-9721-69bbed1f6735 | `feuerwerk` | Knistern nach den Zerlegungen |
| `flackern1` | Fire, Ignite, Flare, Burn | 172537a2-8cba-4253-96bb-eea5bb879150 | `feuerwerk` | Funken setzen auf, Flöckchen zerstiebt an der Schutzkappe, Anzünden |
| `flamme1` | Fire, Ignite, Gas, Large Flame 02 | 6575ea44-67a8-421b-a0c2-6a7d20906698 | `feuerwerk` | Aufflammen bei Start und Ausbruch |
| `fontaene3` | Fireworks, Commercial, Fountain, Sparks Only 03 | 1f635ce1-0b94-436a-9d34-6a88250f6415 | `feuerwerk` | Knistern der Fontäne |
| `fontaene4` | Fireworks, Recreational, Firecrackers, Silver Fountain, Long Burn, Close | 7118a20a-affb-4df1-a0fc-b1b76bc52a16 | `feuerwerk` | Vulkan, Treibsatz des Fluges, Körper des Kreisels |
| `gasstoss1` | Fire, Burst, Gas Leak, Medium Burst 02 | 25e7063a-70be-4075-b871-59892178fdb4 | `feuerwerk` | Rauchstoß aus dem Karton |
| `gross1` | Fireworks, Commercial, Explosion, Big, Single, Close 01 | d17ae25b-9ebe-4c21-828a-2b56db0d34a7 | `feuerwerk` | große goldene Zerlegung, Druck des Vulkans |
| `gross2` | Fireworks, Commercial, Explosion, Big, Single, Close 02 | 83a95f27-a5ef-4817-b8e2-8fb8c64c56bb | `feuerwerk` | ferne Zerlegungen |
| `gross3` | Fireworks, Commercial, Explosion, Big, Single, Sparks, Close 01 | cfbc6eec-b419-4dcf-b0b2-18ab29d64a60 | `feuerwerk` | Glitzern und Knistern |
| `gross4` | Fireworks, Commercial, Explosion, Big, Single, Sparks, Close 02 | e7ca79d2-3639-45aa-8df6-0f528ad5f4f9 | `feuerwerk` | heller Anteil der großen Zerlegung |
| `karton1` | Objects, Container, Cardboard Box, Large, Drop Or Impact | 7604bf2b-beba-4625-ad3e-d7d5cb6b2943 | `feuerwerk` | Karton stößt an, schlägt auf, landet |
| `karton2` | Cardboard Box, Large, Drop Or Impact 04 | 4e20d747-a8eb-4b97-b98b-8ae23ac942f0 | `feuerwerk` | Pappe ächzt, Abdeckung reißt |
| `karton3` | Cardboard Box, Large, Drop Or Impact 03 | 7cbb0592-8427-46b6-ac49-311d788857f1 | `feuerwerk` | Band klatscht, Kreisel schlägt auf, Karton in Zeitlupe |
| `karton4` | Objects, Container, Cardboard Box, Drop Onto Pile Of Others 02 | ba5ec224-af75-4893-abb7-7c95439fe4b7 | `feuerwerk` | Pappe, kurzer Nachschlag |
| `kette1` | Fireworks, Recreational, Firecrackers, Long Burn, Close | 51eac6b0-5dd4-4321-b6b2-6a576386cfd7 | `feuerwerk` | Knallerkette |
| `kette2` | Fireworks, Recreational, Firecrackers, Long Burn, Reverberant | 6bbf0770-3e29-4668-b6ea-8947946cc605 | `feuerwerk` | Echo der Knallerkette |
| `kreisel1` | Fireworks, Recreational, Firecrackers, Sparklers, Long Burn, Very Close | 26d98dfa-f146-4c26-8da5-fc906fbeef80 | `feuerwerk` | Bodenkreisel: dichtes, nahes Sprühen |
| `luftstoss2` | Potato Cannon, Air Burst, Perspective 2 02 | a7c2e0e4-4645-4d49-8746-b1671dfe3aa8 | `feuerwerk` | Druckluft des Airbags |
| `moerser1` | Fireworks, Commercial, Mortar, Launches, Sub Hit, Smack, Top End, Semi-Distant | 6bf44668-7f30-4160-acf3-a841ae781373 | `feuerwerk` | tiefer Druck unter Start, Zerlegung und Schüssen |
| `pruef1` | User Interface, Beep, Computer, Digital Beep, Short | d7890ee7-5d23-4af6-9de5-3ff571f38536 | `feuerwerk` | Prüflampen, tief gestimmt und weich |
| `rauch1` | Air, Hiss, Steam, Mist, Smoke, Gas, Release, Close | 2be5430e-bee9-4ff4-885d-1f202a78f6b8 | `feuerwerk` | Rauch aus den Nähten |
| `rauch2` | Air, Hiss, Steam, Mist, Smoke, Gas, Release, Fast, Medium 01 | 3054852d-ca34-4159-9a67-f98c4245f706 | `feuerwerk` | Rauchkringel |
| `rflug1` | Aircraft, Rocket, Small, Pass By, Fast 01 | 0957ce28-e709-4023-91b7-899209d6e5de | `feuerwerk` | Heulen beider Raketen (beim Flug rückwärts, also steigend) |
| `rflug2` | Swooshes, Whoosh, Rocket, Launch, Pass By, Fast 01 | dc84e7d0-243e-45bc-956d-ad456a7f2d5f | `feuerwerk` | Kreisel dicht vor der Linse und beim Sprung |
| `rflug3` | Swooshes, Whoosh, Rocket, Launch, Pass By, Fast 02 | be87f58d-e34f-44ea-aa0c-d500236a7d50 | `feuerwerk` | tiefes Grollen des Treibsatzes und der Fontäne |
| `rollen1` | Mechanical, Roller, Conveyor Belt, Rolling, Screws | 0d110159-d912-4463-b6ea-872fdb9592e3 | `feuerwerk` | Rollenbahn, tiefer Anteil |
| `rollen2` | Mechanical, Roller, Conveyor Belt, Chugging, Screws 01 | 260dc33c-0f3f-4de5-b758-812b505cdc76 | `feuerwerk` | Drehteller |
| `rollen3` | Mechanical, Roller, Clicking, Conveyor Belt | 3235a45c-6d57-465f-b4d3-a6fe9f4b18c8 | `feuerwerk` | Rollenbahn |
| `rstart1` | Fireworks, Misc, Rocket, Small Launch 01 | 23031f09-498f-4021-ad73-817960f70b66 | `feuerwerk` | Zischen beim zweiten Start |
| `rstart2` | Fireworks, Misc, Rocket, Small Launch 02 | 1f7d632a-0cb6-4251-9d2c-c93b1ab8c0fc | `feuerwerk` | Fauchen beider Raketenstarts, Abschüsse, Kreiselsprung |
| `rstart4` | Fireworks, Recreational, Small, Cracker, Launch, Crackling Explode | d077efbe-e7fe-4251-a8da-9edca1f4af7f | `feuerwerk` | feines Knistern nach der Zerlegung |
| `schirm1` | Cloth, Flap, Parachute, Deploy, Open | fc7e657c-faef-40d7-8900-dbd3c6f86e17 | `feuerwerk` | Stoff schießt aus dem Lenkrad |
| `schnur1` | Fire, Sizzle, Bickford Fuse Middle | 503e71d1-ad12-4617-af5b-ac61550a375f | `feuerwerk` | letztes Aufsprühen vor der Naht |
| `schnur2` | Fire, Sizzle, Sparkler, Dynamite Fuse | 4f059949-3aea-4cbd-ad3f-a8c7c8310220 | `feuerwerk` | alle Zündschnüre, Glimmen im Karton |
| `schnuraus1` | Fire, Misc, Fuse, Stop, Burn Out, Bomb, Dynamite 03 | 8370f7a5-9ccb-4952-9a61-07a36d190e9a | `feuerwerk` | Kreisel verglüht, Fontäne geht aus |
| `stecker1` | Mechanical, Click, XLR Cable Plug In Recorder | f422b8e6-f02a-49cb-baa8-8ad03fc39d7b | `feuerwerk` | Zündkabel rastet ein, Drehteller rastet |
| `stoff1` | Cloth, Flap, Whoosh 01 | 24379804-d97a-43e9-b111-a76f1bb1448f | `feuerwerk` | Absperrband fliegt heran |
| `stoff2` | Cloth, Flap, Cloth Flap, Big | e1308354-b595-4d4f-bc16-f574aa3e56c9 | `feuerwerk` | Stoffbahnen des Airbags, Folie des Absperrbands |
| `aufbau1` | Suspension, Utility Trailer, Bouncing, Rattling, Sanken 02 | 5b41e16d-94a0-4251-9ccd-884b377b5a16 | `zeichen3` | Rollen klappern nach |
| `decke1` | Cloth, Flap, Flap, Blanket, Whoosh | abbebdeb-4c88-494f-93cc-f8af838a84b6 | `nato` | Stoff gleitet nach unten, Packung schiebt sich |
| `fahrt3` | Vehicles, Interior, Car, SUV, Driving, Internal, Motorway, 100 Kmh, Windows Open, Wet | 3c6025e4-f357-42a8-9633-0d3688b9430e | `zeichen` | Luft bei Sturz und Kameraschwüngen |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | `zeichen` | fünf leise Glastöne der Funken, Lichtwisch |
| `hoehenwind1` | Wind, General, Paragliding, Flight, Wing POV, Wind Blowing, Constant, Soft 01 | 01549fb1-f3bb-425d-bd9a-28af7421666b | `nato` | Fahrtwind im Flug, Sturz, Schwünge, Bett nach dem Tempo der Kamera |
| `klick2` | Mechanical, Click, LED Light, Plastic, Button Press, Single | ab33e364-877b-4add-bcef-7ae44f0b6aea | `nato` | kleiner Klick bei Schutzkappe, Platzhaltern, Stecker und Prüflampen |
| `kuvert1` | Paper, Friction, Envelope, Slide | a5da9fbb-5b96-4968-8ac5-f7c76c9dfc0a | `nato` | Packung schiebt sich ins Bild |
| `licht1` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | `zeichen` | weicher Lichtschlag bei Funken, Lichtwisch und Marke 8 m |
| `musik` | Displaced – Robert Ruth (Stereo-Fassung, dieselbe Aufnahme wie `wirecard/sfx/epidemic/music_displaced.48k.wav`) | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | `ohnesteuern` | Musik |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | `ohnesteuern` | Blase „Folgen“ |
| `schlag1` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Deep Thud, Sanken 02 | 0e98f18f-de53-4029-b188-163575817bc7 | `zeichen` | Gewicht bei der Landung des Kartons |
| `schlag2` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Bouncing, Deep Thud, Sanken | 12d0b47e-5a95-4c69-b8af-86afaf59b94e | `zeichen` | Anschlag der Rollenbahn |
| `segel1` | Cloth, Flap, Sail, Front Sail Waving Violently | 0b5b79f6-0a1d-4ad2-bcd5-ad08607a82b2 | `nato` | Airbag entfaltet sich |
| `spotaus` | Mechanical, Switch, Designed, Spotlight, Dramatic, Lever Pull, Switch On 01 | 23aea9e9-eb93-4d09-a79d-4d1f73e0be8b | `ohnesteuern` | Platzhalter erlischt |
| `tuchgriff1` | Cloth, Handle, Foley Set Fabric, Jacket, Grab | 7c01e560-9757-4f23-886b-6d0d99a4b94e | `nato` | Stoff gleitet nach unten |
| `whoosh` | vom Nutzer gelieferter Epidemic-Übergang (`paket-test/sfx_epidemic/whoosh.mp3`) | – | `zeichen` | Druck bei Sturz, Rückflug und Kameraschwüngen |
| `wind1` | Wind, General, Winter Wind 02 | 1985abed-40f8-4e79-b20b-f50b85d96469 | `autozeichen` | Bett: leiser Winterwind |

## Geladen, aber nicht verwendet

| Datei | Aufnahme | ID |
|---|---|---|
| `band3` | Objects, Tape, Gaffa, Ripping, Stretching | a7f9a01b-e04d-494d-834c-506058b72e38 |
| `fern2` | Fireworks, Recreational, New Year 2022, Distant, Reverberant, Distant Voices, Letovice 01 | e922906a-15d9-4b70-9d9c-59f55655a3c2 |
| `fontaene1` | Fireworks, Commercial, Fountain, Sparks Only 01 | 8c29c7fe-a9d1-4749-a697-b75ec00a3ba4 |
| `fontaene2` | Fireworks, Commercial, Fountain, Sparks Only 02 | 69ce7510-b9da-4104-aa27-beaa088e447b |
| `kreisel2` | Fireworks, Commercial, Cake, Battery, Sequence, Only Squeals & Sparks, Shooting Spot | 0becb160-a713-4974-8091-68096ecc1ada |
| `luftstoss1` | Tools, Pneumatic, Potato Cannon, Air Burst, Perspective 2 | 415bd61e-0a34-49ad-b08c-848702c4d963 |
| `moerser2` | Fireworks, Commercial, Mortar, Launches, Sub Hit, Distant | c9809638-6eb8-45fc-81a0-57de9d608431 |
| `pruef2` | User Interface, Beep, Computer, Classic, Working, Button, Beep, Chirps 01 | 192eacdf-0c7e-48a6-9ecb-1ded69245f03 |
| `rakete1` | Fireworks, Commercial, Distant, Rocket, Single, Medium Big 02 | 9a94ffa3-ef20-4f41-b94e-c2e959294d78 |
| `rakete2` | Fireworks, Commercial, Distant, Rocket, Single, Medium Big 01 | e70a2752-72b4-4c34-91c0-c3eeb272e8c7 |
| `rstart3` | Fireworks, Recreational, Shoot Up Spot, Take Off | 65419e5f-c8aa-4045-8acc-5cdd19a1044f |
| `schau1` | Fireworks, Commercial, Display, Multiple, Distance Varies, Busy Firework Ambience, Dynamic 05 | a05a1755-25cb-40aa-90cf-51621caafd36 |
| `stecker2` | Objects, Misc, Mains, Plug Into Expander Socket | a6ebd7f6-77bc-4c68-86cc-ef79ae7e6458 |

## Ablaufplan der letzten Mischung

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, vor dem Ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,00 | F2-Rakete zündet hinten und faucht aus dem Bild | `batterie3` `flamme1` `rstart2` `rflug1` `fontaene4` `rflug3` | +0.5 |
| 1,40 | Glühendes Flöckchen trifft die Schutzkappe und zerstiebt | `klick2` `flackern1` | -9.0 |
| 1,66 | … zerlegt sich über der Gasse | `fernknall2` `fizz1` | -4.5 |
| 3,04 | Lichtwisch über das Zeichen | `licht1` `glas1` | -19.6 |
| 3,12 | Zündschnur sprüht | `schnur2` `flackern1` | -16.0 |
| 4,12 | Lichtwisch über das Zeichen | `licht1` `glas1` | -19.6 |
| 4,42 | Rakete zündet und reißt die Kamera mit: Treibsatz, Heulen, Fahrtwind | `moerser1` `flamme1` `rstart2` `rstart1` `fontaene4` `rflug3` `heul` `hoehenwind1` | -4.0 |
| 7,74 | Große goldene Zerlegung | `gross1` `moerser1` `gross4` | +1.0 |
| 7,87 | Schau am Skyline Tower, fern | `fernknall2` | -15.7 |
| 8,15 | Krone am Skyline Tower, fern | `gross2` `fernknall3` | -10.0 |
| 8,44 | … Glitzern und Knistern | `gross3` `fizz1` `rstart4` | -10.5 |
| 8,72 | Schau am Skyline Tower, fern | `fernknall1` | -16.8 |
| 9,27 | Schau am Skyline Tower, fern | `fernknall2` | -16.8 |
| 9,55 | Funke setzt auf, Lichtkreis | `licht1` `flackern1` `glas1` | -13.5 |
| 9,86 | Funke setzt auf, Lichtkreis | `licht1` `flackern1` `glas1` | -13.5 |
| 10,16 | Funke setzt auf, Lichtkreis | `licht1` `flackern1` `glas1` | -13.5 |
| 10,46 | Funke setzt auf, Lichtkreis | `licht1` `flackern1` `glas1` | -13.5 |
| 10,63 | Sturz zum Platz: Fahrtwind | `hoehenwind1` `fahrt3` `whoosh` | -7.0 |
| 11,30 | Funke setzt auf, Lichtkreis | `licht1` `flackern1` `glas1` | -13.5 |
| 11,32 | Zündschnur sprüht | `schnur2` `flackern1` | -16.5 |
| 15,26 | Batterieschuss auf die Ziffer | `batterie3` `moerser1` `rstart2` | -0.8 |
| 15,67 | Batterieschuss auf die Ziffer | `batterie2` `moerser1` `rstart2` | -0.8 |
| 15,76 | … Bombette zerlegt sich über dem Platz | `fernknall3` `fizz1` | -12.0 |
| 16,10 | Batterieschuss auf die Ziffer | `batterie3` `moerser1` `rstart2` | -0.8 |
| 16,17 | … Bombette zerlegt sich über dem Platz | `gross1` `fizz1` | -12.0 |
| 16,46 | Batterieschuss auf die Ziffer | `batterie1` `moerser1` `rstart2` | -0.8 |
| 16,60 | … Bombette zerlegt sich über dem Platz | `fernknall2` `fizz1` | -12.0 |
| 16,96 | … Bombette zerlegt sich über dem Platz | `fernknall2` `fizz1` | -12.0 |
| 17,27 | Zündschnur sprüht | `schnur2` `flackern1` | -17.1 |
| 20,54 | Fächerschuss auf „EU“ | `batterie2` `moerser1` `rstart2` | -2.7 |
| 20,67 | Fächerschuss auf „EU“ | `batterie3` `moerser1` `rstart2` | -2.7 |
| 20,80 | Fächerschuss auf „EU“ | `batterie1` `moerser1` `rstart2` | -2.7 |
| 21,04 | … Bombette zerlegt sich über dem Platz | `gross2` `fizz1` | -12.0 |
| 22,50 | Platzhalter erlischt | `klick2` `spotaus` | -16.3 |
| 23,86 | Platzhalter erlischt | `klick2` `spotaus` | -16.3 |
| 24,82 | Absperrband schwingt heran | `stoff1` `band1` | -12.0 |
| 24,98 | Absperrband klatscht an | `karton3` `stoff2` | -7.0 |
| 25,15 | Absperrband strafft sich | `stoff2` `band2` `karton4` | -8.0 |
| 26,38 | Bodenkreisel zischt um die Packung | `kreisel1` `fontaene4` | -10.0 |
| 26,39 | Kamera schwingt zur nächsten Station (dezent) | `hoehenwind1` `fahrt3` `whoosh` | -13.0 |
| 27,26 | Kreisel dicht vor der Linse | `kreisel1` `rflug2` | -6.0 |
| 29,80 | Kreisel dicht vor der Linse | `kreisel1` `rflug2` | -6.2 |
| 30,71 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -18.0 |
| 30,79 | Kreisel springt über die Kamera | `batterie2` `rstart2` `kreisel1` `rflug2` | -4.0 |
| 31,63 | Kreisel schlägt auf | `karton3` `flackern1` | -9.0 |
| 31,66 | Kamera schwingt zur nächsten Station (dezent) | `hoehenwind1` `fahrt3` `whoosh` | -13.8 |
| 32,05 | Kreisel verglüht | `schnuraus1` | -15.0 |
| 34,23 | Knallerkette hinten auf dem Platz | `kette1` `kette2` | -8.0 |
| 35,39 | Zündkabel rastet ein | `stecker1` `klick2` `karton3` | -8.0 |
| 35,55 | Drehteller surrt und rastet ein | `rollen2` `stecker1` | -15.0 |
| 36,31 | Prüflampe mit leisem Ton | `pruef1` `klick2` | -18.0 |
| 36,75 | Prüflampe mit leisem Ton | `pruef1` `klick2` | -18.0 |
| 37,51 | Prüflampe mit leisem Ton | `pruef1` `klick2` | -17.5 |
| 38,05 | Airbag reißt die Abdeckung auf | `batterie1` `luftstoss2` `bumm2` `schirm1` `karton2` | +1.0 |
| 38,10 | Airbag entfaltet sich auf uns zu | `segel1` `hoehenwind1` `stoff2` | -5.0 |
| 39,29 | Karton rollt auf der Rollenbahn | `rollen3` `rollen1` | -10.5 |
| 39,48 | Stoff gleitet nach unten weg | `tuchgriff1` `decke1` | -9.0 |
| 40,42 | Karton stößt an den Anschlag | `karton1` `schlag2` `aufbau1` | -6.0 |
| 42,00 | Lichtwisch über das Zeichen | `licht1` `glas1` | -21.0 |
| 43,22 | … es glimmt im Karton | `schnur2` `kette1` | -14.0 |
| 44,70 | Dumpfer Schlag im Karton, er springt hoch | `batterie1` `bumm1` `karton1` `karton4` `gasstoss1` | +0.0 |
| 44,70 | Zeitlupe: Pappe ächzt | `karton2` `band2` `rauch1` | -13.0 |
| 45,10 | … gedämpfter Schlag in Zeitlupe | `batterie3` `karton3` | -10.3 |
| 45,48 | … gedämpfter Schlag in Zeitlupe | `batterie3` `karton3` | -9.8 |
| 45,88 | … gedämpfter Schlag in Zeitlupe | `batterie3` `karton3` | -10.8 |
| 46,61 | Karton landet auf den Rollen | `karton1` `aufbau1` `schlag1` `karton4` | -5.0 |
| 46,74 | Rauchkringel pufft aus dem Griffloch | `gasstoss1` `rauch2` | -12.0 |
| 47,92 | Kamera fliegt zurück in die Gasse | `hoehenwind1` `fahrt3` `whoosh` | -10.0 |
| 48,75 | Zündschnur sprüht | `schnur2` `flackern1` | -15.6 |
| 51,15 | Vulkan bricht aus | `batterie1` `gross1` `flamme1` `fontaene4` | +1.0 |
| 51,15 | Fontäne rauscht und knistert | `fontaene4` `fontaene3` `rflug3` | -4.5 |
| 51,53 | Druck wirft uns acht Meter zurück | `hoehenwind1` `whoosh` | -6.0 |
| 51,55 | Schau am Skyline Tower, fern | `fernknall1` | -15.7 |
| 52,06 | Marke 8 m leuchtet auf | `licht1` `glas1` | -13.0 |
| 52,23 | Schau am Skyline Tower, fern | `fernknall2` | -15.7 |
| 52,64 | Krone am Skyline Tower, fern | `fernknall3` | -10.0 |
| 52,86 | Schau am Skyline Tower, fern | `gross1` | -15.3 |
| 53,15 | Packung schiebt sich ins Bild | `kuvert1` `decke1` | -15.0 |
| 54,00 | Schau am Skyline Tower, fern | `fernknall2` | -16.8 |
| 55,97 | Fontäne geht aus | `schnuraus1` | -14.0 |
| 56,06 | Zündschnur der hinteren Rakete glimmt bis zur Naht | `schnur2` `schnur1` | -9.5 |
<!-- Plan Ende -->
