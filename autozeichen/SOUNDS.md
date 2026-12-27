# Ton „6 Geheimzeichen an deinem Auto“

Stand 27.12.2026. Erzeugt mit `python autozeichen/audio_autozeichen.py -v`; Ergebnis sind `mix_autozeichen_music.flac` (mit Musik) und `mix_autozeichen_nomusic.flac` (nur Stimme und Geräusche), beide 61,091 s lang, 48 kHz, Stereo, −14 LUFS. Der Ton wurde gemessen und als Spektrogramm geprüft, aber noch von niemandem angehört.

## Zeiten

- Ohne weitere Dateien gilt der eigene Plan aus den Wortzeiten in `src/zeit.js` und den Übergängen in `src/fahrt.js` (`PLANUNG` im Skript).
- Sobald der Film steht oder sich eine Bewegung ändert: `node autozeichen/ereignisse.mjs` holt die gemeldeten Bewegungen (`ereignisse.json`) und das Tempo der Kamera (`fahrt.json`). Danach zeigt `python autozeichen/audio_autozeichen.py --liste`, welche Bewegung welchen Klang bekommt, und `-v` mischt neu.
- Meldet ein Modul eine Klangart, ersetzen seine Zeiten den Plan. Meldungen dürfen frei formuliert sein („Münze kratzt“, „balken_rastet“); am sichersten sind die Klangarten selbst: heck `folie`, `code_an`, `scan`, `kratzen`, `erlischt`, `lichtpunkt`, `zifferblatt`, `rasten`, `neun`; rad `schnee`, `ms_aus`, `rollt`, `berg`, `ziffer`; eis `eis`, `lichtschwall`; cockpit `warnton`, `luft`, `zeigerlauf`, `puls`, `fragezeichen`, `tipp`.
- Einzelne Klänge abschalten: `AUS = {'puls'}` im Skript. Lautstärken stehen in `PEGEL` (dB gegen das laute Zehntel der Stimme).

## Klangwelt

Stille Winternacht an der Tankstelle: leiser Wind, darunter das Summen der Röhren und das Brummen der Zapfsäule, in der Totalen etwas näher, im Auto dumpf und leiser. Der Einstieg gehört der knisternden Folie, die auf „Geheimcode“ abreißt. Danach bekommt jede Schlüsselbewegung höchstens ein Geräusch. Die Klänge zu Zeichen 6 (Pulsieren, Fragezeichen, Tipp-Klick) liegen genau in der Mitte und sind bei jedem Puls gleich, damit nichts die Lösung verrät.

## Musik

„Displaced“ (Robert Ruth, 110 BPM, Epidemic 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9). Taktfolge 24–37, 39, 40–47, 39, 20–23 (Teil 1 lief 20–30, 39, 39, 40–55). Der Bassschlag setzt mit dem ersten Bild ein, macht auf „nicht (mehr)“ einen Takt Pause, kehrt vor dem Berg zurück und schweigt ab dem Pfeil bis zum Ende. Von Takt 23 zu 24 läuft die Naht wie im Original weiter. Sub-Bass 8 dB abgesenkt, Anteil über 250 Hz 22 dB unter der Stimme, bis 5 dB geduckt.

## Stimme und Mischung

`voice/stimme.flac` bleibt in Zeit und Schnitt unverändert, nur leicht entzerrt wie in Teil 1. Die Geräusche weichen im Sprachband (500–4000 Hz) Wort für Wort aus: mindestens 11 dB Abstand, im Einstieg 7 dB. Alles liegt auf einem Ringpuffer, deshalb klingt das Ende im Anfang weiter.

## Quellen

Alle Geräusche sind Aufnahmen aus der Bibliothek von Epidemic Sound oder vom Nutzer geliefert, keines ist selbst synthetisiert. Laden: `node kit/epidemic.mjs get <ID> autozeichen/sfx`, danach als `<Datei>.48k.wav` ablegen (`sfx/` kommt nicht ins Repository).

| Datei | Aufnahme | ID | Herkunft | Einsatz |
|---|---|---|---|---|
| `folie7` | Objects, Tape, Label, Peel From Table | 0cf7582b-5bf9-4dfc-a7ec-ec661fe77e33 | neu | erste Knackser unter dem Fingernagel (0,25 s) und ein kräftiger bei 1,2 s |
| `folie3` | Plastic, Friction, Plastic, Texture, Pulling Film Off | 0dc483f6-9012-49f7-b4af-36279456707c | neu | Folie zieht sich ab, wird dichter |
| `folie4` | Objects, Misc, Easter Egg, Foil, Unwrap 01 | 322ba838-d0a5-43c8-a8a3-a0b3e942baab | neu | metallisches Knistern der silbernen Schicht |
| `folie8` | New, Shorts, Size Sticker Peel Off 02 | d8765326-266e-4930-b4ab-9dd28e63e293 | neu | letztes Stück reißt los |
| `folie2` | Objects, Tape, Label, Peel From Suface, Slight Rip | cf21a99e-555b-437a-aa09-7257dc853528 | neu | Abriss genau auf „Geheimcode“ |
| `licht1` | Mechanical, Switch, Designed, Spotlight, Dramatic, Switch On 01 | f882ab80-c5f3-4f1a-8c9c-8cae036f20d7 | aus Teil 1 oder `ohnesteuern/` | Geheimcode leuchtet auf; weiche Lichtschläge bei Zifferblatt, 9, Berg, Pfeil; rückwärts im Lichtschwall |
| `glas3` | Glass, Tonal, Finger Rub Around Wine Glass, Creating Whine Tone 01 | 74fb7164-76e9-44e8-866a-c45b1edb1d0c | aus Teil 1 oder `ohnesteuern/` | Glasklang auf D hinter dem Geheimcode, auf G im Lichtschwall |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | aus Teil 1 oder `ohnesteuern/` | kleine Glasspitzen auf Lichtpunkten, 9, Berg, Ziffern, Fragezeichen |
| `glas2` | Glasses, Wine, Crystal, Hit Together 05 | 478019f4-5fa1-4256-9400-ae4d165438d7 | aus Teil 1 oder `ohnesteuern/` | Fragezeichen |
| `scan2` | Beeps, General, Checkout Counter, Scanner, Scanning Labels | d0fe3002-b789-4122-a367-b3841ba88b76 | neu | Lesepiep des Handys |
| `fahrt3` | Vehicles, Interior, Car, SUV, Driving, Internal, Motorway, 100 Kmh, Windows Open, Wet | 3c6025e4-f357-42a8-9633-0d3688b9430e | aus Teil 1 oder `ohnesteuern/` | Luft unter Lichtstrahl und Lichtschwall |
| `kratz1` | Objects, Misc, Scratching Lottery Ticket, Scratches, Scraping | 76e8f584-a6cc-4c13-b597-5bf66831cc75 | neu | Münze kratzt (Hauptgeräusch) |
| `kratz2` | Objects, Misc, Scratchcard, Scratching Off Covering, Short | 2552ed1c-fa2c-467a-9ffe-286cee52beb2 | neu | Rubbelschicht unter der Münze |
| `muenzhand1` | Objects, Coin, Money, Coins, Drop 01 | 8e7e3f28-f5cc-4f6c-9342-7e762b5b98a6 | aus Teil 1 oder `ohnesteuern/` | Münze setzt an |
| `schalt5` | Mechanical, Switch, Light Switch, Old, Rotary | 42f7f2be-2ee9-48d6-a4cf-f95a9ea0d227 | aus Teil 1 oder `ohnesteuern/` | Relais: Wappen und M+S erlöschen |
| `spotaus` | Mechanical, Switch, Designed, Spotlight, Dramatic, Lever Pull, Switch On 01 | 23aea9e9-eb93-4d09-a79d-4d1f73e0be8b | aus Teil 1 oder `ohnesteuern/` | Licht fällt dumpf in sich zusammen |
| `schalt4` | Mechanical, Switch, Light Switch, Warehouse, Flick, Reverb | e1f7e5f9-8123-4a33-bd62-f05c587c7d2d | aus Teil 1 oder `ohnesteuern/` | Körper des Relais |
| `schalt6` | Mechanical, Switch, Light Switch, Flick, Slight Distance x4 | 7da6e97a-bde4-43f3-beb3-648a29b65b07 | aus Teil 1 oder `ohnesteuern/` | Lichtpunkte 1 und 2 |
| `schalt2` | Mechanical, Switch, Light Switch, On, Off | 2b2e2214-2f82-4614-a840-75eb7bff59b7 | aus Teil 1 oder `ohnesteuern/` | Lichtpunkt 3 |
| `schalt1` | Mechanical, Switch, Light Switch, Turn On, Off, Apartment 13 | 5285a5df-aa6f-490b-b2bc-2bf87ea70253 | aus Teil 1 oder `ohnesteuern/` | Lichtpunkte 4 und 5 |
| `uhr3` | Clocks, Mechanics, Old Pocket Watch, Winding Mechanism 02 | 99a484fd-ccbc-40d0-8af5-55eff7f79e54 | neu | Zifferblatt, Zähne des Zeigerlaufs |
| `rast1` | Mechanical, Ratchet, Click, Spin, Slow | 29743776-fe21-4a85-9176-73c8db4ad034 | neu | Zahn beim Einrasten auf neun Uhr |
| `uhr1` | Clocks, Mechanics, Wall Clock, Winding Mechanism 02 | 28c79b3d-5e9a-437d-9b8e-1f5110f2bb4b | neu | Körper des Einrastens, Ziffern 10 und 24, Anschlag des Zeigers |
| `schlag2` | Metal, Impact, Heavy Metal Object, Drop On Trailer Floor Repeatedly, Wooden Surface, Bouncing, Deep Thud, Sanken | 12d0b47e-5a95-4c69-b8af-86afaf59b94e | aus Teil 1 oder `ohnesteuern/` | Gewicht des Einrastens |
| `schnee2` | Snow, Crash & Debris, Small Amounts Falling 02 | 10adcc1e-a316-48e7-bb7e-e5ece2150937 | neu | Schwall Pulverschnee |
| `schnee3` | Snow, Crash & Debris, Rain Of Snow | 7a9b002f-eca9-49fc-b3a4-28d886a80ebf | neu | rieselnder Schnee |
| `knirsch1` | Footsteps, Human, Walking, On Snow & Ice, Hard, Crunch, Close | 14d26730-ddc1-4b0c-be93-a4ec463fbf6b | neu | Knirschen auf dem Profil |
| `rollt3` | Vehicles, Tire, Ice, Snow, Wheel POV, Crunchy 01 | 3bbc70cb-78c7-49a9-9c9f-6bfc9a06c0a4 | neu | Reifen rollt im Schnee |
| `rollt2` | Vehicles, Tire, Car Wheel, Snow, Rolling Downhill, Snow, No Engine, Slow Stop | 0ae23eaa-29f8-465c-bc41-4d1e8e8d502d | neu | Reifen rollt, ohne Motor |
| `schale1` | Bells, Gong, Metal Singing Bowl G3, Hit Soft Mallet | 6c884747-6c43-4bec-9221-b4a0ee393a97 | neu | Berg mit Schneeflocke (auf G gestimmt); Lichtschwall rückwärts und vorwärts |
| `taste1` | Mechanical, Click, Button, Press, Analog, Plastic | ac43ef87-82ec-4f19-a6b9-fb8eacae70f3 | aus Teil 1 oder `ohnesteuern/` | Taste unter den Ziffern |
| `eis4` | Ice, Movement, Freeze Transition, Debris 03 | a75a2683-6a9c-483e-8195-b974243d9e8f | neu | Eisblumen wachsen |
| `eis1` | Ice, Movement, Ice Crackle, Squeeze, Whoosh 03 | 45b07b03-ddeb-47f3-a622-57f0749a9258 | neu | Knistern beim vollen Bild und beim Tauen |
| `eis2` | Ice, Break, Thin Ice Layer Cracking 03 | 07ea6dca-1978-414e-8f42-be77eecdf426 | neu | einzelne Risse |
| `tau1` | Snow, Misc, Ice, Melting 02 | 2ecaff3d-c46f-46b8-a4d1-38debd774c3c | neu | Tauen |
| `tau2` | Water, Drip, Melting Ice, Trickle, Quiet, Huyana Potosi 01 | 79903af6-2d0a-4a69-ba70-d6d05a53d4dd | neu | Rinnsal, sehr leise |
| `warn1` | Vehicles, Interior, Beeps, Tesla, Model 3, Warning Chime, Type 3 | 3a05412e-ded6-437d-9271-23d4e8cf94e1 | neu | Warnton des Autos, einmal, auf D gestimmt |
| `luft2` | Air, Burst, Bus, Air Brake, Switch, Compressor 01 | 562704cc-d445-40ff-bb57-69f2363a4cf3 | aus Teil 1 oder `ohnesteuern/` | Luft entweicht aus dem Reifen im Schnitt, hoch gefiltert und kurz |
| `puls1` | User Interface, Alert, Select, Soft Warm Tone, Delay 01 | 42c67788-5c6f-4778-84cc-69a25f7359df | neu | Pfeil pulsiert |
| `pop` | User Interface, Alert, Pops, Wobble, Bloop, Pops | ae397789-f558-4e6f-975b-d9aed7258bee | aus Teil 1 oder `ohnesteuern/` | Blase „Folgen“ |
| `clicks` | vom Nutzer geliefert (`paket-test/sfx_epidemic/clicks.mp3`) | – | aus Teil 1 oder `ohnesteuern/` | Tipp-Klick „Kommentare“ |
| `whoosh` | vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | aus Teil 1 oder `ohnesteuern/` | tiefer Anteil im Wind der Kamerawege |
| `wind1` | Wind, General, Winter Wind 02 | 1985abed-40f8-4e79-b20b-f50b85d96469 | neu | Bett: leiser Winterwind |
| `wind2` | Wind, General, Winter Wind 05 | 7677b927-0887-4e13-9ce7-e6753113c399 | neu | Kamerawege |
| `neon1` | Electricity, Buzz & Hum, Fluorescent Bulb, Tube Light | 4fb3584a-05b8-42dd-9877-de0daa99346d | neu | Bett: Summen der Leuchtstoffröhren |
| `pumpe1` | Machines, Appliance, Refrigerator, Low Hum | bd7578ba-722c-4b57-9e8b-ab15bb6a1e51 | neu | Bett: Brummen der Zapfsäule (Aufnahme eines Kühlgeräts) |

Geladen, aber nicht verwendet: `eis3` (17904e61-18b7-4bc0-b987-23ef9210a136), `folie1` (5e2b6896-0ec9-4f36-bd09-56bb935f8800), `folie5` (04eea65c-ee69-432a-a181-50a5c068c223), `folie6` (207d6423-8b21-4d45-9227-19b6c60eee05), `knirsch2` (b7dcb896-815b-49bc-9c17-bb70d24a55cc), `licht2` (7e920b03-3f1f-4121-9a35-437d5b2b218e), `neon2` (db72319a-e0ff-4582-a0fb-e4b6c5fc4cb5), `rast2` (020ad5f4-da68-44a7-a666-5ffeb28fb7ea), `rast3` (08db002d-121a-4dd2-b4de-29527d72a21e), `rollt1` (2eca51dc-d760-4ece-a9d3-52d543de1df4), `scan1` (defcbcf9-21b2-46c7-82fc-90bda716a1f9), `scan3` (902bc44f-0f6c-4650-8368-7f291edcf979), `schnee1` (9e02bc84-fbd7-4e21-8da5-68288b7a5c06), `schnee4` (9bc6eff4-10b3-4ab5-a2ae-9186f4ad4661), `schnee5` (d325cc38-0ecf-49c0-a4e7-75d7afe4c4ff), `schwell1` (c6948fcf-8acc-4b5e-958f-06ee0b29b247), `schwell2` (6487bf93-fb5f-4a47-b29c-7beabd26cb13), `servo1` (e4ca812a-3df8-4626-8c61-07397e46a3c5), `servo2` (0709e0d2-a954-4d39-aabe-64dd9adb7093), `uhr2` (d40611e3-5ca9-4cbe-8040-9e3b1e93d317), `warn2` (cb8efbd6-d71a-4f80-9770-33da95ea9016), `warn3` (ee9deb3b-7fa9-41ff-b67e-482f28657282), `warn4` (fb79f42d-5190-4110-81ad-240d56b6a547).

## Ablaufplan

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 1,15 | Deckschicht löst sich: Folie knistert, das letzte Stück reißt los | `folie7` `folie3` `folie4` `folie8` `folie2` | -4.0 |
| 2,59 | Geheimcode leuchtet auf: weicher Lichtschlag | `licht1` `glas3` `glas1` | -9.0 |
| 5,18 | Handy tastet den Code ab, kurzer Lesepiep | `fahrt3` `scan2` | -17.0 |
| 6,88 | Münze kratzt den Code frei | `kratz1` `kratz2` `muenzhand1` | -12.5 |
| 8,72 | Wappen erlischt (ungestempelt) | `schalt5` `spotaus` `schalt4` | -15.0 |
| 10,12 | Lichtklick, Punkt am Auto | `schalt6` `glas1` | -18.0 |
| 10,50 | Lichtklick, Punkt am Auto | `schalt6` `glas1` | -18.0 |
| 10,56 | Kamera gleitet: Hauch Wind (7.3 m/s) | `wind2` `whoosh` | -19.0 |
| 10,84 | Lichtklick, Punkt am Auto | `schalt2` `glas1` | -18.0 |
| 11,20 | Lichtklick, Punkt am Auto | `schalt1` `glas1` | -18.0 |
| 11,50 | Lichtklick, Punkt am Auto | `schalt1` `glas1` | -16.5 |
| 13,38 | Kamera gleitet: Hauch Wind (9.8 m/s) | `wind2` `whoosh` | -19.0 |
| 17,05 | Zifferblatt legt sich darüber: feines Uhrwerk | `uhr3` `licht1` | -20.0 |
| 18,71 | Balken rastet auf neun Uhr ein | `rast1` `uhr1` `schlag2` `glas1` | -11.0 |
| 20,15 | Die 9 leuchtet auf | `glas1` `licht1` | -21.0 |
| 22,10 | Kamera gleitet: Hauch Wind (5.9 m/s) | `wind2` `whoosh` | -19.3 |
| 23,13 | Licht geht an („lichtakzent“) | `licht1` `fahrt3` | -22.9 |
| 25,45 | Pulverschnee fällt auf den Reifen, knirscht | `schnee2` `schnee3` `knirsch1` | -13.0 |
| 30,55 | M+S verliert sein Licht | `schalt5` `spotaus` `schalt4` | -12.0 |
| 31,13 | Reifen rollt langsam im Schnee | `rollt3` `rollt2` | -17.0 |
| 33,02 | Berg mit Schneeflocke: warme Klangschale | `schale1` `glas1` `licht1` | -15.0 |
| 33,28 | Blase „Folgen“ erscheint (sehr leise) | `pop` | -22.0 |
| 34,46 | Reifen rollt langsam im Schnee | `rollt3` `rollt2` | -18.6 |
| 36,48 | Reifen rollt langsam im Schnee | `rollt3` `rollt2` | -19.3 |
| 37,57 | Zahl klickt ein | `uhr1` `taste1` `glas1` | -13.0 |
| 37,85 | Zahl klickt ein | `uhr1` `taste1` `glas1` | -13.0 |
| 39,53 | Zahl klickt ein | `uhr1` `taste1` `glas1` | -13.9 |
| 41,47 | Eisblumen wachsen über das Bild und tauen auf | `eis4` `eis1` `eis2` `tau1` `tau2` | -8.4 |
| 42,60 | Warnton des Autos, einmal | `warn1` | -16.6 |
| 44,58 | Licht geht an („leuchte_waechst“) | `licht1` `fahrt3` | -24.3 |
| 45,22 | Reifen im Schnitt sackt zusammen: Luft entweicht leise | `luft2` | -19.9 |
| 46,89 | Zeiger läuft hoch: feine Rasten | `uhr3` `uhr1` | -23.3 |
| 51,49 | Pfeil pulsiert (immer genau in der Mitte) | `puls1` `licht1` | -21.3 |
| 52,64 | Pfeil pulsiert (immer genau in der Mitte) | `puls1` `licht1` | -22.8 |
| 53,79 | Pfeil pulsiert (immer genau in der Mitte) | `puls1` `licht1` | -24.3 |
| 54,04 | Fragezeichen: Glasklingen | `glas1` `glas2` | -19.8 |
| 54,94 | Pfeil pulsiert (immer genau in der Mitte) | `puls1` `licht1` | -25.8 |
| 59,67 | Scheinwerfer im Spiegel schwellen an, klingt über die Naht aus | `schale1` `licht1` `fahrt3` `glas3` | -10.9 |
<!-- Plan Ende -->
