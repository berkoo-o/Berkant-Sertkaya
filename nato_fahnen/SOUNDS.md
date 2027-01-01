# Geräusche „Was wäre, wenn Deutschland aus der NATO austritt?“, Film 1 „32 Fahnen im Morgenlicht“

Stand: 26.12.2026. Mischung mit `python nato_fahnen/audio_nato_fahnen.py` (mit `-v` samt Prüfwerten und Ablaufplan, rund eine Minute Rechenzeit). Ausgabe `mix_nato_fahnen_music.flac` (mit Musik) und `mix_nato_fahnen_nomusic.flac` (nur Stimme und Geräusche): Stereo, 48 kHz, 24 Bit, 3.037.091 Samples (63,2727 s = 29 Takte bei 110 BPM), −14 LUFS, echter Spitzenpegel −1,9 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife.

**Zeiten:** Das Skript liest beim Start alle Bewegungen aus `src/zeit.js` (`T`) und die Satzzeiten aus `../nato/src/zeit.js` (`L`, `S`). Wird dort etwas verschoben, genügt ein neuer Lauf. Reibende und rollende Geräusche sind immer so laut, wie die Bewegung gerade schnell ist, Schläge sitzen auf dem Bild selbst. Die Flaggenschläge im Einstieg liegen dort, wo die freie Kante des gerechneten Stoffs (`stoff.bin`) am schnellsten ausschlägt (0,32 s und 1,27 s).

**Lautstärken (Wunsch des Nutzers: „nicht allzu laut“):** Im Einstieg liegen die Geräusche im Mittel gut 9 dB unter Tom, danach je Satz 16 bis 36 dB. Im Sprachband (500 bis 4000 Hz) weichen sie Wort für Wort aus (nach dem Einstieg mindestens 12,5 dB Abstand) und kommen in jeder Pause sofort zurück. Zum Nachstellen genügt eine Zahl: `DANACH` hebt oder senkt alle Geräusche nach dem Einstieg.

**Neutral:** „Dafür“ und „Dagegen“ benutzen dieselben Aufnahmen mit denselben Pegeln, ebenso „Drinbleiben“ und „Rausgehen“ (nur links und rechts gespiegelt). Es gibt keine militärischen und keine bedrohlichen Klänge.

**Sparsam:** Von den zwanzig Beitritten sind nur vier Ankünfte einzeln zu hören, von den zwölf Marken der Sonnenuhr jede dritte, von den dreißig Lampen jede sechste. Die 31. Lampe bekommt auf „Ja“ den deutlichsten Klang.

**Raumton:** Wind über einem weiten Feld und fernes Flaggentuch, 37 bis 38 dB unter der Stimme, in Kamerafahrten bis zu 9 dB lauter. Beim Reichstagsgebäude und bei den Münzen verschwindet das Flaggentuch, weil dort keine Flaggen im Bild sind.

**Stimme:** Tom Magic (ElevenLabs), `../nato/voice/stimme.flac` ab t = 0 unverändert, nur Pegel und Mischkette.

**Musik:** „Giza“ (Ebb & Flod, Epidemic Sound, 106 BPM, ID 5cc54773-3693-3044-b8ad-d18d876d21f0) als fertige Schleife `../nato/sfx/schleife_fahnen.48k.wav` (28 Takte, Einzelheiten in `../nato/musik.md`). Über 250 Hz liegt sie 22,5 dB unter der Stimme, der Sub-Bass ist um 8 dB abgesenkt, dazu sanftes Ausweichen um bis zu 5 dB. Zwischen 14,3 und 17,6 s, wo das Zupfmuster aussetzt, ist sie um 3 dB angehoben. Die Glastöne der Lichter sind auf G und C gestimmt, die in der Musik fast durchgehend liegen. Fehlt die Schleife, schneidet das Skript sie aus der Aufnahme neu. Ersatz als Hörprobe: `--musik=king` („King of Forest Green“, Isobel O'Connor, ID 34c504ec-c161-3220-bc96-692d09588005) schreibt `mix_nato_fahnen_music_king.flac`.

**Alle Geräusche sind Aufnahmen aus der Bibliothek von Epidemic Sound (Abo des Nutzers), keines ist mit KI erzeugt oder selbst synthetisiert.** Ausgewählt und eingepasst wurden sie nach Spektrum und Pegelverlauf, angehört hat sie noch niemand. Die Dateien liegen nur lokal (`<ordner>/sfx/<name>.48k.wav`) und kommen nicht ins Repository. Neu laden: `node kit/epidemic.mjs get <ID> <ordner>`, dann mit ffmpeg nach 48 kHz Stereo wandeln.

## Quellen

| Datei | Aufnahme (Epidemic Sound) | ID | Ordner | Einsatz |
|---|---|---|---|---|
| `mastseil1` | Wind, General Flagpole, Flag Mast, Wind Gust, Rope Rattle On Pole | feea8ad6-5701-4f05-860a-f317bb1a59dc | `nato` | Leine schlägt an den Mast: Einstieg, Flagge unten, vier Beitritte |
| `karabiner1` | Objects, Misc, Carabiner, Open, Close, Click | b3b2c25d-24d2-4809-8a3b-697a26a062d7 | `nato` | Einstieg: Karabiner löst sich |
| `mastton1` | Metal, Tonal, Impact, Metal Pole, Hit, Ping | 7d0873e5-ddf5-4aee-92cb-f2baf18a1ad2 | `nato` | Einstieg: leiser Nachklang des Masts (auf C gestimmt) |
| `segelseil3` | Rope, Handle, Movement, Sail, Pull, Scraping 02 | 795cc99f-b496-4061-b852-abaa303ee8c1 | `nato` | Leine läuft, wenn die deutsche Flagge sinkt und steigt |
| `rolle2` | Mechanical, Pulley, Winch, Pull, Spinning | f0fcba6b-afeb-4aec-a84f-8ec02ea67df5 | `nato` | Rolle am Mast, zweite Lage |
| `flagge6` | Cloth, Flap, Flag, Sail, Flutter, Heavy, Hard | ec46098e-b3a9-4a7a-8802-e7388c911da8 | `nato` | schweres Tuch schlägt um |
| `decke1` | Cloth, Flap, Flap, Blanket, Whoosh | abbebdeb-4c88-494f-93cc-f8af838a84b6 | `nato` | Körper des ersten Flaggenschlags, Europaflagge entrollt sich |
| `flagge1` | Cloth, Flap, Flag, Flapping In Light Wind | a4f698a5-aaac-4e87-b931-b6da9270d36e | `nato` | zwanzig Flaggen gehen hoch |
| `flagge5` | Cloth, Flap, Flag, Sail, Flutter, Light, Soft | ab676fd8-abf7-4bdb-9eb1-3f5aedbb87e6 | `nato` | Raumton: fernes Flaggentuch |
| `feldwind1` | Wind, General, Open Field, Wide Noise 02 | 2e81cea6-8894-4fbd-9960-957e16cd0ee4 | `nato` | Raumton: Wind auf dem Platz |
| `kuvert2` | Paper, Handle, Envelope, Pick Up, Fall On Table, Slide, Small, Empty | 4bd34559-027b-4b74-83ba-ac10fd281c25 | `nato` | Schreiben löst sich vom Sockel |
| `kuvert3` | Paper, Flutter, Sheet, Shake, Wobble | b822036d-2014-4a81-8a13-370463499c94 | `nato` | Schreiben fliegt |
| `papierluft` | Swooshes, Swish, Whoosh, Multiple, Paper | 7e438faa-017d-4790-b173-4e12848c5154 | `steuern_popup` | Schreiben fliegt, Luftzug |
| `umschlag2` | Paper, Handle, Envelope, Fall On Table, Small, Empty | 8931b2ec-f666-4028-8747-6a987ab49091 | `neuwahl` | Schreiben landet in Washington |
| `uhrwerk1` | Clocks, Mechanics, Old Wooden Clock, Wall Hanging, Inside Mechanism, Clicks, Ticks 11 | b6e42650-96a9-431c-887c-bc7ec27c1789 | `nato` | Schatten erreicht Marke 3, 6, 9 und 12 |
| `lampe1` | Mechanical, Switch, Light Switch, On, Off, Perspective, Soft, Hard | cd61795e-5df9-481d-8a74-40d20a7411ca | `nato` | alle Lichter: fünf verschiedene weiche Schalter |
| `glas1` | Food & Drink, Glassware, Glass, Wine Glass, Soft Taps, Ring Out | 361425a0-6fe4-4939-ae74-a3bc26ba34a1 | `zeichen` | leiser Glaston auf einzelnen Lichtern, beide Fristen, „Ja“ |
| `glas3` | Glass, Tonal, Finger Rub Around Wine Glass, Creating Whine Tone 01 | 74fb7164-76e9-44e8-866a-c45b1edb1d0c | `zeichen` | Licht breitet sich aus: Bänder, „auf alle“, Lampenwelle |
| `schiene1` | Metal, Movement, Scrape, Pole, Slide, Smooth x3 | 3285dfbc-a4d0-4a5b-946c-223673ac19e4 | `neuwahl` | Europamast und Messingtafeln fahren hoch |
| `stein7` | Rocks, Movement, Stone, Concrete Block, Heavy, Drag On Ground 03 | 0bef54e7-b977-40f0-88f5-cbd44ea7fde7 | `neuwahl` | Tafeln und Europamast gleiten durch den Stein |
| `metallauf1` | Metal, Impact, Pole, Small, Place Down On Metal Surface | cdb5efc1-a3c8-4aac-94ca-d416e8f3045f | `neuwahl` | Tafeln und Europamast stehen |
| `dumpf1` | Cloth, Impact, Cotton T Shirt, Touch, Hit, Body, Chest, Deep, Tap | 592c2c17-b7b9-4352-9a26-e3cc3e89e9e7 | `maenner45` | gepolsterte Tiefe: Einstieg, Schreiben, Tafeln |
| `euro2` | Objects, Coin, Money, Coins, Stack, Slow | e600d5bc-881e-4559-85d5-382533817807 | `nato` | zehn Münzen setzen auf |
| `muenzstapel` | Objects, Coin, Coins, Stacking In Hand 02 | a19dbf24-ca54-47bf-9752-b62df84e508d | `ohnesteuern` | zehn Münzen, zweite Lage |
| `euro1` | Objects, Coin, Money, Single, Down On Table | d0431dfc-a3d9-439a-96fb-205dc5a03369 | `nato` | erste Münze auf dem Stein |
| `muenzpapier` | Objects, Coin, Money, Set Down On Paper | c8d7e220-d474-46b0-b84c-9035ca55b472 | `steuern_popup` | Körper der zehnten Münze |
| `stoff8` | Swooshes, Whoosh, Airy, Cloth, Movement 01 | 748830dc-0209-40a9-a005-118c5b10a1ae | `zugewandert` | Flaggen ziehen an der Kamera vorbei |
| `stoff9` | Swooshes, Whoosh, Airy, Cloth, Movement 02 | e8991406-c5c6-4c43-8e79-db1dc451a94b | `zugewandert` | Flaggen ziehen an der Kamera vorbei |
| `swisch1` | Swooshes, Swish, Fast, Clothy | 0b66a972-0aa7-4886-a1ae-f06cf284d626 | `urlaub2027` | Luftzug bei der Fahrt zu den 1.700 und zum Schreiben |

Geladen, aber im Film nicht verwendet (alle in `nato/sfx/`): `fallding1` e7adb1ab-e049-4bd8-8a8f-448c915f6e67, `flagge2` af1cd4d8-402d-42ba-86f7-74b55a8dead8, `flagge3` 9d1c5465-1388-4fd4-a7bf-b1058f5ffd00, `flagge4` 39bec9d8-3b1a-45db-85f9-b2d82b9203f8, `rolle1` 9ba57ab7-b844-4749-ba00-1b5bc4969ea0, `segelseil1` 85044359-2061-47a5-8136-516deb1b1611, `segelseil2` 58641b2c-b431-4c0a-a44f-33946302f2b9, `karabiner2` ce3eb91d-65a8-4c14-a8a0-7c6b6f1f1191, `mastton2` c3a0cf22-28bb-405c-80db-67c6b968ebf1, `feldwind2` 1fa91c00-1e65-4b9e-9042-7d5137a720d4, `euro3` d10d2c07-77a2-425c-adab-97e3718c5605, `euro4` 54de9752-7c7a-4a98-9e0d-9ea8b0be1f91, `kuvert1` b74f1b12-94b0-4244-b49d-d0388e47dca8, `lampe2` e1a8159b-c679-48f9-a24e-00c390560b88, `platteschub1` b7597737-2083-492a-b153-328e87ece7e1, `platteschub2` 297b7435-938f-4dee-a9ee-5f39cf00d7df, `metallschub1` 3719a006-c471-4c68-8933-2bcd89c98cc5.

## Ablaufplan (schreibt `audio_nato_fahnen.py -v`)

Pegel = lautestes 50-ms-Stück gegen das laute Zehntel der Stimme, bevor die Geräusche der Stimme ausweichen.

<!-- Plan Anfang -->
| Zeit (s) | Bild | Dateien | Pegel (dB) |
|---|---|---|---|
| 0,00 | Raumton über den ganzen Film: Wind und fernes Flaggentuch, in Kamerafahrten bis zu 9 dB lauter | `feldwind1` `flagge5` | -37.0 |
| 0,03 | Einstieg: Der Karabiner löst sich und schlägt an den Mast | `karabiner1` `mastseil1` `mastton1` `dumpf1` | -4.5 |
| 0,05 | Die Leine läuft durch die Rolle, die Flagge gleitet hinab | `segelseil3` `rolle2` | -7.0 |
| 0,32 | Das schwere Tuch schlägt um | `decke1` `flagge6` | -2.5 |
| 0,64 | Die Flagge flattert im Sinken | `flagge6` | -7.0 |
| 1,27 | Die Flagge schlägt noch einmal um | `flagge6` | -4.0 |
| 1,82 | Die Flagge schwingt aus | `flagge6` | -7.5 |
| 2,42 | Die Flagge kommt unten an, die Leine schlägt noch einmal an | `mastseil1` | -10.0 |
| 3,52 | Die Kamera fährt dicht an die Flagge heran | `stoff8` | -12.5 |
| 3,72 | Das Schreiben löst sich vom Sockel | `kuvert2` | -13.5 |
| 4,07 | Das Schreiben fliegt | `papierluft` `kuvert3` | -16.5 |
| 6,48 | Das Schreiben landet in Washington | `umschlag2` `dumpf1` | -9.5 |
| 9,99 | Schwenk vom Reichstagsgebäude zu den Flaggen | `stoff8` | -16.5 |
| 10,36 | Zwanzig Flaggen gehen hoch | `flagge1` | -17.5 |
| 11,00 | 1955: Die deutsche Flagge entrollt sich | `flagge6` | -12.5 |
| 11,17 | 1955: Die deutsche Flagge ist oben | `mastseil1` | -13.0 |
| 11,69 | 1999: Drei Flaggen sind oben | `mastseil1` | -13.0 |
| 11,89 | 2004: Sieben Flaggen sind oben | `mastseil1` | -13.0 |
| 12,58 | 2024: Die letzte Flagge ist oben | `mastseil1` | -13.0 |
| 14,48 | Die Kamera zieht seitlich an den Flaggen entlang | `stoff9` | -15.5 |
| 15,49 | Der Schatten erreicht Marke 3 | `uhrwerk1` | -15.0 |
| 15,82 | Der Schatten erreicht Marke 6 | `uhrwerk1` | -15.0 |
| 16,16 | Der Schatten erreicht Marke 9 | `uhrwerk1` | -15.0 |
| 16,77 | Der Schatten erreicht Marke 12 | `uhrwerk1` | -11.0 |
| 17,55 | Das Licht läuft über alle Masten | `glas3` | -21.5 |
| 17,57 | Das Lichtband der NATO geht an | `lampe1` | -13.5 |
| 18,88 | Am deutschen Mast geht das Licht aus („weg“) | `lampe1` | -10.5 |
| 20,05 | Ein Mast leuchtet auf („auf einen“) | `lampe1` `glas1` | -11.5 |
| 21,20 | Das Licht läuft zu allen Masten („auf alle“) | `glas3` | -19.5 |
| 21,45 | Masten leuchten der Reihe nach auf | `lampe1` | -14.5 |
| 21,65 | Masten leuchten der Reihe nach auf | `lampe1` | -14.5 |
| 21,94 | Masten leuchten der Reihe nach auf | `lampe1` | -14.5 |
| 22,47 | Das Lichtband geht aus | `lampe1` | -13.5 |
| 22,75 | Der Europamast fährt aus dem Boden | `schiene1` `stein7` | -13.0 |
| 23,05 | Das blaue Band läuft über den Platz | `glas3` | -20.5 |
| 23,60 | Der Europamast steht | `metallauf1` | -12.5 |
| 23,95 | Die Europaflagge entrollt sich | `decke1` | -11.5 |
| 25,50 | Fahrt an den Flaggen entlang zur US-Flagge | `stoff9` | -15.5 |
| 29,37 | Der US-Mast leuchtet auf („nicht automatisch weg“) | `lampe1` | -13.0 |
| 30,75 | Tafel „Eigener Vertrag“ (steigt) | `stein7` `schiene1` | -13.5 |
| 30,95 | Die Kamera senkt sich, Flaggen ziehen vorbei | `stoff8` | -14.5 |
| 31,43 | Tafel „Eigener Vertrag“ (steht) | `metallauf1` `dumpf1` | -11.5 |
| 31,75 | Die Vertragstafel leuchtet auf | `lampe1` | -15.0 |
| 32,60 | Die Frist der NATO ist abgelaufen: ein Jahr | `lampe1` `glas1` | -13.0 |
| 33,75 | Die Frist der Stützpunkte ist abgelaufen: zwei Jahre | `lampe1` `glas1` | -13.0 |
| 34,10 | Die Vertragstafel sinkt zurück | `stein7` `dumpf1` | -16.5 |
| 35,72 | Münze 1 setzt auf | `euro2` `muenzstapel` `euro1` | -12.0 |
| 35,98 | Münze 2 setzt auf | `euro2` `muenzstapel` | -11.8 |
| 36,25 | Münze 3 setzt auf | `euro2` `muenzstapel` | -11.7 |
| 36,51 | Münze 4 setzt auf | `euro2` `muenzstapel` | -11.6 |
| 36,78 | Münze 5 setzt auf | `euro2` `muenzstapel` | -11.4 |
| 37,04 | Münze 6 setzt auf | `euro2` `muenzstapel` | -11.2 |
| 37,31 | Münze 7 setzt auf | `euro2` `muenzstapel` | -11.1 |
| 37,57 | Münze 8 setzt auf | `euro2` `muenzstapel` | -10.9 |
| 37,84 | Münze 9 setzt auf | `euro2` `muenzstapel` | -10.8 |
| 38,10 | Münze 10 setzt auf | `euro2` `muenzstapel` `muenzpapier` | -9.0 |
| 40,53 | Die Kamera fährt an den Stapeln zurück, 1.700 Münzen kommen ins Bild | `swisch1` | -15.5 |
| 43,35 | Die Kamera fährt zum Schreiben | `swisch1` | -17.5 |
| 45,85 | Die Kamera steigt auf, Flaggen ziehen vorbei | `stoff8` | -15.5 |
| 46,40 | Dreißig Lampen gehen an, einmal um den Platz | `glas3` | -20.5 |
| 46,40 | Lampe 1 von 31 | `lampe1` | -17.5 |
| 46,74 | Lampe 7 von 31 | `lampe1` | -16.7 |
| 47,09 | Lampe 13 von 31 | `lampe1` | -15.9 |
| 47,44 | Lampe 19 von 31 | `lampe1` | -15.1 |
| 47,78 | Lampe 25 von 31 | `lampe1` | -14.3 |
| 48,07 | Lampe 30 von 31 | `lampe1` | -13.5 |
| 48,77 | Die 31. Lampe geht an („Ja“) | `lampe1` `glas1` | -8.0 |
| 49,65 | Die Lampen gehen aus | `lampe1` | -15.5 |
| 50,30 | Tafel „Dafür“ (steigt) | `stein7` `schiene1` | -13.5 |
| 50,93 | Tafel „Dafür“ (steht) | `metallauf1` `dumpf1` | -11.5 |
| 50,95 | „Dafür“ leuchtet auf | `lampe1` `glas1` | -13.0 |
| 52,15 | Dafür: Drei Lichtlinien laufen in offene Richtungen („freier“) | `glas3` | -20.5 |
| 52,95 | Tafel „Dafür“ sinkt zurück | `stein7` `dumpf1` | -16.5 |
| 54,20 | Tafel „Dagegen“ (steigt) | `stein7` `schiene1` | -13.5 |
| 54,83 | Tafel „Dagegen“ (steht) | `metallauf1` `dumpf1` | -11.5 |
| 54,85 | „Dagegen“ leuchtet auf | `lampe1` `glas1` | -13.0 |
| 55,80 | Dagegen: Das Licht der 31 schließt sich am deutschen Mast vorbei („Schutz“) | `glas3` | -20.5 |
| 56,75 | Tafel „Dagegen“ sinkt zurück | `stein7` `dumpf1` | -16.5 |
| 57,00 | Tafeln „Drinbleiben“ und „Rausgehen“ (steigt) | `stein7` `schiene1` | -13.5 |
| 57,50 | „Drinbleiben“ leuchtet auf | `lampe1` `glas1` | -11.0 |
| 57,58 | Tafeln „Drinbleiben“ und „Rausgehen“ (steht) | `metallauf1` `dumpf1` | -11.5 |
| 58,27 | „Rausgehen“ leuchtet auf | `lampe1` `glas1` | -11.0 |
| 59,50 | Beide Tafeln sinken zurück | `stein7` `dumpf1` | -16.5 |
| 60,40 | Die Kamera steigt am Mast hoch, dicht an der Flagge vorbei | `stoff8` | -13.0 |
| 60,40 | Die Leine läuft, die deutsche Flagge steigt | `segelseil3` `rolle2` | -12.0 |
| 62,17 | Die Flagge kommt ins Bild und schlägt um | `flagge6` | -9.5 |
| 62,82 | Die Flagge fängt oben den Wind | `flagge6` | -8.0 |
<!-- Plan Ende -->
