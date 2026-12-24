# Geräusche „Superwahljahr 2027: Welcher Chefsessel wackelt?“

Mischung mit `python3 superwahljahr/audio_superwahljahr.py` (mit `-v` samt Prüfwerten und Ablaufplan), Zeiten aus `blender/plan.py`. Ausgabe `mix_superwahljahr_music.flac` und `mix_superwahljahr_fx.flac`: Stereo, 48 kHz, 24 Bit, 3.351.273 Samples (69,818 s = 32 Takte bei 110 BPM), −14 LUFS, Spitzen −1,7 dBTP. Alles liegt auf einem Ringpuffer für die nahtlose Schleife.

**Musik:** „Displaced“ (Robert Ruth, Epidemic Sound, ID 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9), Takte 24 bis 55 der Aufnahme. Der erste Takt ist noch zurückhaltend und lässt dem Bruch Platz, der Beat setzt bei 2,18 s mit der auffahrenden Kamera ein. Die Naht liegt genau auf der Eins; überblendet wird nur in den letzten 50 ms. Über 250 Hz liegt die Musik 22 dB unter der Stimme, Sub-Bass abgesenkt, sanftes Ducking.

**Alle Geräusche sind als Aufnahmen geführt, keines ist mit KI erzeugt oder selbst synthetisiert** (nur `boom` ist ein gestalteter tiefer Schlag von Epidemic). Die Dateien kommen nicht ins Repository.

## Quellen

Soundza: kommerziell nutzbar, ohne Namensnennung ([Lizenz](https://soundza.com/license)). Eigene Dateien in `superwahljahr/sfx/soundza/`.

| Datei | Aufnahme | ID | Lizenz | Einsatz |
|---|---|---|---|---|
| `saege_c.wav` | Soundza, [Handsaw](https://soundza.com/sound/handsaw) | cmv5o1bxk02gv06l4fwivj3ou | Soundza Standard | Sägezüge (Grundklang), einzeln geschnitten, ein Zug je 0,30 s |
| `saege_a.wav` | Soundza, [Hand Saw Cutting Wood](https://soundza.com/sound/hand-saw-cutting-wood) | cmukdgurwovup0pf0db8ko9pc | Soundza Standard | hohler Holzton unter jedem Hinzug |
| `krach.wav` | Soundza, [Break Crack Door](https://soundza.com/sound/break-crack-door) | cmsf4rge3001004jlkunwstcy | Soundza Standard | Bein bricht (0,62 s), Knacken in Bremen (54,26 s) |
| `bruch.wav` | Soundza, [Breaking 3](https://soundza.com/sound/breaking-3) | cmv5o3mqs02ly06l4l5x8ufyv | Soundza Standard | helles Splittern zu beiden Brüchen |
| `kiste.wav` | Soundza, [Wooden Crate Breaking](https://soundza.com/sound/wooden-crate-breaking) | cmx89rsdrztacax3ujetm5x1n | Soundza Standard | Fasern reißen nach |
| `einsturz.wav` | Soundza, [Wood Collapse](https://soundza.com/sound/wood-collapse) | cmvou5h3yg55w6ppejz8q7277 | Soundza Standard | Sessel schlägt auf, Holz poltert (Original-Aufnahme, nicht die KI-Varianten) |
| `stuhl_knarzt.wav` | Soundza, [Chair Creak Tension](https://soundza.com/sound/chair-creak-tension) | cmx5oecv7hkcq4l18y4pbd57i | Soundza Standard | Knarzen beim Schaukeln, NW, SL, NI |
| `diele.wav` | Soundza, [Floor Creak 3](https://soundza.com/sound/floor-creak-3) | cmwx9eplk00ee08jpgiz2fhnk | Soundza Standard | Knarzen SL, Ächzen in Bremen |
| `stuhl_schieben.wav` | Soundza, [Chair Scrape Drag 5](https://soundza.com/sound/chair-scrape-drag-5) | cmv5swogr00qm06l6pes9o1jw | Soundza Standard | grauer Sessel rückt heran |
| `papier.wav` | Soundza, [Paper Rustle Slide](https://soundza.com/sound/paper-rustle-slide) | cmukby4jej1z2td8905bzxb8b | Soundza Standard | Geldbündel gleitet heran |
| `nichtwaehlen/sfx/soundza/holzfall.wav` | Soundza, [Wooden Impact Fall](https://soundza.com/sound/wooden-impact-fall) | cmx89m18tb6y6nb4cfq27ui6l | Soundza Standard | Aufprall, Schaukeln, Säulen, Tritt (SH), Wackeln (NI), 22 Kugeln im Bundesrat, Klappern bei der Frage |
| `abschiebung/sfx/soundza-traditional-rubber-stamp.wav` | Soundza, [Traditional Rubber Stamp](https://soundza.com/sound/traditional-rubber-stamp) | cmx5g971ltoy19fj3co7f20kf | Soundza Standard | Stempel „gestoppt“ |
| `wirecard/sfx/epidemic/boom.48k.wav` | Epidemic Sound, Designed Boom | 2f0a40ab-f23a-4927-a911-1d70459d52e7 | Epidemic Sound (Abo des Nutzers) | tiefer Schlag unter Bruch, Aufprall, Tritt, Stempel |
| `wirecard/sfx/epidemic/whoosh.48k.wav` | Epidemic Sound, vom Nutzer geliefert (`paket-test/sfx_epidemic/whoosh.mp3`) | – | Epidemic Sound (Abo des Nutzers) | Kamerafahrten |
| `wirecard/sfx/epidemic/music_displaced.48k.wav` | Epidemic Sound, Displaced – Robert Ruth | 4eaa39c5-a9ed-3474-9d32-8a614fa5ecf9 | Epidemic Sound (Abo des Nutzers) | Musik |

## Ablaufplan

Pegel in dB gegen das laute Zehntel der Stimme (lautestes 50-ms-Stück). Der Ausschnitt beginnt je nach Aufnahme kurz vor dem Schlag, damit die lauteste Stelle genau auf dem Bild sitzt.

| Beginn (s) | Bild | Datei | Pegel (dB) |
|---|---|---|---|
| 0.00 | die letzten zwei Sägezüge (0,00 und 0,30 s) | saege_c + saege_a | -4.0 |
| 0.61 | Bein bricht: trockener Holzkrach | krach | +2.0 |
| 0.62 | … dazu helles Splittern | bruch | -1.0 |
| 0.62 | … tiefer Schlag | boom | +1.5 |
| 0.68 | … Fasern reißen nach | kiste | -8.0 |
| 0.82 | Sessel schlägt auf, Holz poltert | einsturz | -5.0 |
| 0.89 | … harter Aufprall | holzfall | +0.0 |
| 0.90 | … tiefer Schlag | boom | +2.5 |
| 1.41 | Sessel springt nach und schlägt wieder auf | holzfall | -5.0 |
| 1.50 | leises Knarzen beim Schaukeln | stuhl_knarzt | -13.0 |
| 1.68 | Kamera fährt auf (1,6 bis 3,2 s) | whoosh | -8.5 |
| 1.79 | Sessel springt nach und schlägt wieder auf | holzfall | -9.0 |
| 2.04 | Sessel springt nach und schlägt wieder auf | holzfall | -13.5 |
| 2.22 | … zweiter, hellerer Schwung | whoosh | -13.0 |
| 11.95 | Fahrt zu Schleswig-Holstein | whoosh | -17.0 |
| 16.52 | Säulen SH haben ihre Höhe (leiser Vorschlag 0,22 s davor) | holzfall | -13.5 |
| 18.41 | SH: Sessel steht, fester dumpfer Tritt | holzfall | -5.0 |
| 19.95 | Fahrt zu Nordrhein-Westfalen | whoosh | -17.0 |
| 24.72 | Säulen NW haben ihre Höhe (leiser Vorschlag 0,22 s davor) | holzfall | -13.5 |
| 25.68 | NW: kurzes Knarzen | stuhl_knarzt | -9.0 |
| 28.25 | Fahrt zu Saarland | whoosh | -17.0 |
| 32.82 | Säulen SL haben ihre Höhe (leiser Vorschlag 0,22 s davor) | holzfall | -13.5 |
| 34.20 | SL: Knarzen | diele | -8.0 |
| 36.20 | grauer Sessel wird herangeschoben | stuhl_schieben | -9.0 |
| 37.25 | … steht | holzfall | -13.0 |
| 38.15 | Fahrt zu Niedersachsen | whoosh | -17.0 |
| 42.74 | Säulen NI haben ihre Höhe (leiser Vorschlag 0,22 s davor) | holzfall | -13.5 |
| 43.85 | NI: Sessel wackelt | holzfall | -6.0 |
| 44.16 | NI: Sessel wackelt | holzfall | -9.0 |
| 45.74 | Fahrt zu Bremen | whoosh | -17.0 |
| 52.30 | Säge am Bremer Sessel, blendet bis 55,5 s aus | saege_c + saege_a | -8.5 |
| 53.05 | Säulen HB haben ihre Höhe (leiser Vorschlag 0,35 s davor) | holzfall | -13.5 |
| 54.21 | HB: kräftiges Knacken im Bein | krach | -6.0 |
| 54.73 | HB: Bein ächzt | diele | -10.0 |
| 55.85 | Fahrt zum Bundesrat | whoosh | -17.0 |
| 58.40 | 22 Kugeln landen nacheinander, von links nach rechts, bis 59,24 s | holzfall | -19.5 |
| 60.90 | Pult mit dem Geldbündel gleitet von rechts heran | papier | -14.0 |
| 64.71 | Stempel „gestoppt“ | stempel | +1.5 |
| 64.72 | … tiefer Schlag | boom | +1.5 |
| 65.27 | Kamera fährt zurück zur Karte | whoosh | -18.0 |
| 65.70 | alle fünf Sessel wackeln, leises Klappern bis 67,1 s | holzfall | -11.0 |
| 67.50 | Säge kommt zurück und steigt bis über die Naht an | saege_c + saege_a | -10.0 |
| 68.38 | Kamera fährt zurück zum Bein | whoosh | -17.0 |

**Raster der Säge:** Die Züge beginnen bei t = L − 0,3 · k, also am Ende der Schleife genau auf der Naht und dann bei 0,00 und 0,30 s (Hinzug bei geradem k, Herzug bei ungeradem k). Der erste Zug in Bremen liegt dadurch bei 52,418 s.

**Abgleich mit dem Bild:** Aufschläge des Sessels aus `plan.STOSS`, Takt und Flugzeit der 22 Kugeln aus `blender/rat.py`, Anschlag der Säulen 0,43 und 0,65 s nach Beginn, in Bremen 0,41 und 0,76 s (`SAEULE`), wie `hub()` in `blender/sz.py`, Fahrten mittig zwischen den Stationen wie `FAHRT` in `sz.py`. Ändert sich dort etwas, das Skript neu laufen lassen oder `SAEULE` und die `whoosh`-Zeiten anpassen.
